"""Bake short aprons from district streets to the actual edge of each lot.

This reads the same source GLBs as the game. The points are measurements only;
Godot does not put down paving, cut vegetation or reserve roads until work starts.
A regular, small spatial index avoids scanning the district on every mouse move.
"""
from collections import defaultdict
from math import floor, sin, cos
import json, struct

from forge import OUT, TARMAC, GRAVEL, GRASS, SOIL


def triangles(path):
    """The source forge writes separate, tightly packed vertex attributes."""
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    binary=memoryview(data)[28+n:]

    def column(id,kind):
        view=doc['bufferViews'][doc['accessors'][id]['bufferView']]
        start=view['byteOffset']
        return binary[start:start+view['byteLength']].cast(kind)

    for mesh in doc['meshes']:
        if mesh['name'] not in ('site','done_town'):continue
        for prim in mesh['primitives']:
            positions=column(prim['attributes']['POSITION'],'f')
            surface=column(prim['attributes']['TEXCOORD_1'],'f')
            indices=column(prim['indices'],'I')
            for i in range(0,len(indices),3):
                a,b,c=indices[i:i+3]
                k=round(surface[2*a+1]*32)
                if k not in (TARMAC,GRAVEL,GRASS,SOIL):continue
                u,y,v=positions[3*a:3*a+3]
                j,h,l=positions[3*b:3*b+3]
                x,r,z=positions[3*c:3*c+3]
                yield (u,v,y,j,l,h,x,z,r,k)


def bake(path):
    grid=defaultdict(list)
    for a,b,h,x,z,y,i,j,v,k in triangles(path):
        u0,u1=x-a,i-a
        w0,w1=z-b,j-b
        area=u0*w1-u1*w0
        if area>-.0001:continue
        row=(k,a,b,h,w1/area,-u1/area,-w0/area,u0/area,y-h,v-h)
        for u in range(floor(min(a,x,i)),floor(max(a,x,i))+1):
            for w in range(floor(min(b,z,j)),floor(max(b,z,j))+1):
                grid[u,w].append(row)
    return grid


def surface(grid,x,z,base):
    road=None
    ground=None
    for k,a,b,h,c,d,e,f,i,j in grid.get((floor(x),floor(z)),()):
        dx=x-a
        dz=z-b
        u=dx*c+dz*d
        v=dx*e+dz*f
        if u<-.000001 or v<-.000001 or u+v>1.000001:continue
        y=h+u*i+v*j
        if abs(base-y)>.79:continue
        if k in (TARMAC,GRAVEL):
            if road is None or y>road:road=y
        if ground is None or y>ground:ground=y
    return road,ground


def probe(grid,lot):
    a=lot['rot']
    c,s=cos(a),sin(a)
    w,d=lot['w'],lot['d']
    base=lot['y']
    def level(u,v):
        return surface(grid,lot['x']+c*u+s*v,lot['z']-s*u+c*v,base)

    contacts=[]
    for i in range(9):
        x=w*(i-4)*.097
        point=None
        for j in range(38):
            distance=.06*j
            z=d*.5+distance
            road,soil=level(x,z)
            if soil is None or abs(base-soil)>.094+.37*distance:break
            if road is None or distance<.06:continue
            point=(distance,road)
            break
        contacts.append(point)
    if sum(1 for t in contacts if t)<4:return []
    middle=[p for p in contacts[2:7] if p]
    if len(middle)<2:return []
    reach=sorted(d for d,_ in middle)[len(middle)//2]

    # Shortest shoulders run all the way to the existing flags. At a distant
    # verge they narrow gently, as a compacted path instead of a terrace slab.
    points=[]
    for i,p in enumerate(contacts):
        dx=w*(i-4)*.097
        width=1.-min(.38,max(0.,reach-.506)*.373)
        length=reach if p is None else min(reach+.372,p[0])
        if p is None and (i==0 or i==8):length=min(.176,reach)
        row=[]
        for j in range(1,5):
            f=j/4.
            z=d*.5+f*(length+.087)
            x=dx*(1.-f*(1.-width))
            road,y=level(x,z)
            if y is None:y=base
            height=y-base+(.014 if road is None else .007)
            # Project the last centimetres under the existing road surfacing.
            if j==4:height-=.021 if road is not None else .062
            row.append([round(x,4),round(height,4),round(z,4)])
        points.append(row)
    return points


def paths():
    data=OUT.parents[1]/'data'/'parcels.json'
    plots=json.loads(data.read_text(encoding='utf-8'))
    results={}
    for city,survey in plots.items():
        grid=bake(OUT/('region_'+city+'.glb'))
        roads={}
        for id,lot in survey.items():
            profile=probe(grid,lot)
            if profile:roads[id]=profile
        results[city]=roads
        print(city,len(roads),'frontages measured')
    return results
