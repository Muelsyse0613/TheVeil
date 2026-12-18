"""Bake short aprons from district streets to the actual edge of each lot.

This reads the same source GLBs as the game. The points are measurements only;
Godot does not put down paving, cut vegetation or reserve roads until work starts.
A regular, small spatial index avoids scanning the district on every mouse move.
"""
from collections import defaultdict
from math import floor, sin, cos
import json, struct

from forge import OUT, TARMAC, GRAVEL, GRASS, SOIL, ROCK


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
        # F's high street and C's mine streets have their own visibility
        # groups. Both are placed at the origin when their town opens.
        if mesh['name'] not in ('site','done_town','bay_hill','pit_streets'):continue
        for prim in mesh['primitives']:
            positions=column(prim['attributes']['POSITION'],'f')
            surface=column(prim['attributes']['TEXCOORD_1'],'f')
            indices=column(prim['indices'],'I')
            for i in range(0,len(indices),3):
                a,b,c=indices[i:i+3]
                k=round(surface[2*a+1]*32)
                if k not in (TARMAC,GRAVEL,GRASS,SOIL,ROCK):continue
                u,y,v=positions[3*a:3*a+3]
                j,h,l=positions[3*b:3*b+3]
                x,r,z=positions[3*c:3*c+3]
                yield (u,v,y,j,l,h,x,z,r,k,mesh['name']=='bay_hill')


def bake(path):
    grid=defaultdict(list)
    for a,b,h,x,z,y,i,j,v,k,hill in triangles(path):
        u0,u1=x-a,i-a
        w0,w1=z-b,j-b
        area=u0*w1-u1*w0
        if area>-.0001:continue
        row=(k,a,b,h,w1/area,-u1/area,-w0/area,u0/area,y-h,v-h,hill)
        for u in range(floor(min(a,x,i)),floor(max(a,x,i))+1):
            for w in range(floor(min(b,z,j)),floor(max(b,z,j))+1):
                grid[u,w].append(row)
    return grid


def surface(grid,x,z,base,access=True,include_dirt=False):
    road=None
    ground=None
    for k,a,b,h,c,d,e,f,i,j,hill in grid.get((floor(x),floor(z)),()):
        # At the foot of the hill stop at the closest curb. Continuing up
        # the slope reaches an old cart rut beyond a strip of hawthorn.
        # The back courts on the ridge itself have no new road connection.
        if not access and (k==ROCK or (hill and base>2.0)):continue
        dx=x-a
        dz=z-b
        u=dx*c+dz*d
        v=dx*e+dz*f
        if u<-.000001 or v<-.000001 or u+v>1.000001:continue
        y=h+u*i+v*j
        if abs(base-y)>.79:continue
        if k in (TARMAC,GRAVEL) or (include_dirt and k==SOIL):
            if road is None or y>road:road=y
        if ground is None or y>ground:ground=y
    return road,ground


# At the end of a street, the road sometimes meets the corner of a lot.
# Survey a curved approach through the available shoulder, clear of the next
# plot, trees, field margins and ditch. Sections are in the local street frame:
# x, depth past the frontage, width, optional skew in z and the two cut/fill
# elevations relative to the lot. The last cross-section always lands on the
# measured road mesh. Nine columns and four courses also fit a shared verge.
CORNERS = {
    ('A','E17'): [(-.94,.12,1.54), (-1.07,.27,1.16),
                  (-1.27,.43,.96), (-1.35,.67,.91)],
    # Take the high side of the hollow below the western threshing terrace.
    ('B','W10'): [(2.38,.059,1.06,0,.02,.02), (3.155,.198,.635,-.025,-.026,-.025),
                  (3.50,.552,.65,-.057,-.19,-.027), (3.54,.924,.66,-.06)],
    ('B','E05'): [(-.58,.09,1.08,0,.02,.02), (-.79,.26,.89,0,-.074,-.03),
                  (-.94,.54,.79,-.044,-.171,-.075), (-1.05,.866,.71,-.07)],
    ('B','E11'): [(1.17,.11,1.39), (1.39,.46,1.10),
                  (1.71,.87,.97,-.13), (1.92,1.34,.98,-.23)],
    ('B','R01'): [(1.69,.17,1.03,0,.02,.02), (2.22,.53,.677,-.09,-.064,-.049),
                  (2.53,.909,.601,-.084,-.304,-.218), (2.62,1.51,.594,-.19)],
    ('B','R05'): [(-.07,.17,1.58), (-.11,.43,1.12),
                  (-.15,.71,.84), (-.085,1.17,.51,.04)],
    # The two spurs around the pines are paired with a narrower opposite
    # shoulder at W01 and W17 so they join without crossing through each other.
    ('C','W02'): [(-1.89,.14,1.06,0,.02,.02), (-2.54,.357,.828,.116,-.037,.024),
                  (-2.91,.628,.643,.155,-.049,-.131), (-3.179,1.066,.585,.214)],
    ('C','W18'): [(-1.77,.17,1.112,0,.018,.018), (-2.82,.77,.56,.347,.027,.023),
                  (-3.269,1.14,.55,.372,-.095,-.161), (-3.64,1.931,.629,.36)],
    # Keep the corner behind the miners' terrace free of lamp beds.
    ('C','E02'): [(.26,.22,2.69), (.57,.45,2.13),
                  (.93,.785,1.55), (1.12,1.068,1.19)],
    ('K','W11'): [(1.95,.085,1.12,0,.018,.018), (2.419,.245,.77,-.039,-.005,.009),
                  (2.56,.556,.67,-.07,-.124,-.026), (2.686,1.02,.73,-.08)],
    ('K','R10'): [(-1.,-.031,1.17,0,.018,.018), (-.978,.178,.661,0,-.038,-.007),
                  (-.896,.434,.591,.03,-.042,-.18), (-.836,.74,.486,.016)]
}
# Pull in one side near other approaches and the old quay hedges.
EDGES = {('C','W01'):(1.,.74), ('C','W17'):(1.,.42),
         ('C','E04'):(.56,1.), ('A','R10'):(1.,.43)}


def turn(level,lot,sections):
    out=[]
    for i in range(9):
        row=[]
        f=i/8.-.5
        for j,section in enumerate(sections):
            x=section[0]+f*section[2]
            z=lot['d']*.5+section[1]+(f*section[3] if len(section)>3 else 0.)
            _,ground=level(x,z)
            if ground is None:raise ValueError(('missing approach',lot['x'],x,z))
            if len(section)==6:
                h=section[4]+(section[5]-section[4])*i/8.
            else:
                # End just beneath the old lane, even on its dirt shoulder.
                h=ground-lot['y']+(.021 if j<3 else -.009)
            row.append([round(x,4),round(h,4),round(z,4)])
        out.append(row)
    return out


def probe(grid,lot,key=None):
    a=lot['rot']
    c,s=cos(a),sin(a)
    w,d=lot['w'],lot['d']
    base=lot['y']
    def level(u,v):
        return surface(grid,lot['x']+c*u+s*v,lot['z']-s*u+c*v,base,lot['road'])

    if key in CORNERS:return turn(level,lot,CORNERS[key])
    left,right=EDGES.get(key,(1.,1.))
    contacts=[]
    for i in range(9):
        x=w*(i-4)*.097*(right if i>4 else left)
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
        width*=right if i>4 else left
        length=reach if p is None else min(reach+.372,p[0])
        if p is None and (i==0 or i==8):length=min(.176,reach)
        row=[]
        for j in range(1,5):
            f=j/4.
            z=d*.5+f*(length+.087)
            # Taper by distance rather than vertex index. A short outside
            # course at a bend must not turn back through its longer neighbour.
            taper=f*min(1.,(length+.087)/(reach+.087))
            x=dx*(1.-taper*(1.-width))
            road,y=level(x,z)
            if y is None:y=base
            height=y-base+(.014 if road is None else .007)
            # Project the last centimetres under the existing road surfacing.
            if j==4:height-=.021 if road is not None else .062
            row.append([round(x,4),round(height,4),round(z,4)])
        points.append(row)
    return points


def validate(grid,lot,rows,key):
    """Check the serialized ribbon against the actual lane, including ruts."""
    a=lot['rot']
    c,s=cos(a),sin(a)
    hits=0
    last=None
    for i,row in enumerate(rows):
        u,h,v=row[-1]
        x=lot['x']+c*u+s*v
        z=lot['z']-s*u+c*v
        road,_=surface(grid,x,z,lot['y'],lot['road'],True)
        if road is not None and abs(road-lot['y']-h)<.066:hits+=1
        line=[[(i-4)*.5626*lot['w']/5.8,.035,2.219*lot['d']/4.65]]+row
        if last:
            for j in range(1,5):
                for p,q,r in ((last[j-1],last[j],line[j]),(line[j],line[j-1],last[j-1])):
                    area=(q[2]-p[2])*(r[0]-p[0])-(q[0]-p[0])*(r[2]-p[2])
                    if area<1e-5:raise ValueError((key,'folded approach',i,j))
        last=line
    if hits<3:raise ValueError((key,'no measured road contact',hits))


def paths():
    data=OUT.parents[1]/'data'/'parcels.json'
    plots=json.loads(data.read_text(encoding='utf-8'))
    results={}
    for city,survey in plots.items():
        grid=bake(OUT/('region_'+city+'.glb'))
        roads={}
        for id,lot in survey.items():
            profile=probe(grid,lot,(city,id))
            if lot['road'] and not profile:raise ValueError((city,id,'no approach'))
            if profile:
                validate(grid,lot,profile,(city,id))
                roads[id]=profile
        results[city]=roads
        print(city,len(roads),'frontages measured')
    return results
