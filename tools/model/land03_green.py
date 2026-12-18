"""Meadow species, seasonal regrowth and surveyed clearances.

The original forest remains a single batch per species. Different stands in
that batch can overlap a parcel border; their visibility follows every touched
parcel, not simply the location of the stem.
"""
import json
import struct
from math import cos, sin, hypot, pi
from random import Random
from functools import lru_cache
from collections import defaultdict

import forge
from botany import card
from land03 import OUT, edges

RADII = {'elm_bay':3.15,'elm':2.31,'fir':2.04,'pine':2.00,
         'bush_bent':.49,'bush':.69,'crag':1.52,'bay_bloom':.38,
         'bay_shingle':.76,'bay_reed':.72,'fr_shale':1.68,'valley_reeds':.74}
CROPS = ('valley_oats','valley_roots','valley_fodder','valley_wheat')


def bent_grass(city):
    """A tussock of creeping bent with arching panicles and dry seed heads."""
    rng = Random(122+ord(city))
    m = forge.Mesh('bush_bent')
    ground, tips = {'F':('889361','b3a06f'),'A':('7c8556','ad996d'),
                    'B':('8b9553','c4ab64'),'C':('63774d','a99563'),
                    'K':('907e47','c1a06b')}[city]
    for j in range(5):
        a = j*2.36+rng.random()*.12
        x,z = cos(a),sin(a)
        r = rng.uniform(.07,.23)
        foot=(x*r,-.035,z*r)
        h = rng.uniform(.163,.285)
        col = forge.tint(ground,rng.uniform(.82,1.14))
        card(m,foot,(x*(r+.097),h,z*(r+.097)),(-z,0,x),.24,col,2,.073,.53)
        if j>=3:continue
        elbow=(x*(r+.013),h*.81,z*(r+.013))
        ear=(x*(r+.071),h+.114,z*(r+.071))
        end=(x*(r+.136),h+.164,z*(r+.136))
        for start,tip,width,c in [(elbow,ear,.006,ground),(ear,end,.013,tips)]:
            m.face([forge.add(start,(-z*width,0,x*width)),
                    forge.add(start,(z*width,0,-x*width)),tip],c,forge.BARK)
    return m


def layout(city):
    """Reproduce District's Annex pruning order; indices are stable per mesh."""
    data=json.loads((OUT/f'region_{city}.json').read_text())
    for prefix in ('annex_','yards_'):
        path=OUT/(prefix+city+'.json')
        if not path.exists():continue
        extra=json.loads(path.read_text())
        for group,keys in extra.get('prune',{}).items():
            for key,ids in keys.items():
                rows=data['instances'][group][key]
                skip=set(ids)
                data['instances'][group][key]=[v for j,v in enumerate(rows) if j not in skip]
        for group,keys in extra.get('instances',{}).items():
            for key,rows in keys.items():
                data['instances'].setdefault(group,{}).setdefault(key,[]).extend(rows)
        data['points'].extend(extra.get('points',[]))
        data['props'].setdefault('boxes',{}).update(extra.get('props',{}).get('boxes',{}))
    return data


def segment(x,z,p,q):
    dx,dz=q[0]-p[0],q[1]-p[1]
    u,v=x-p[0],z-p[1]
    d=min(1.,max(0.,(u*dx+v*dz)/(dx*dx+dz*dz)))
    return hypot(u-d*dx,v-d*dz)


@lru_cache(None)
def fields():
    """All original tenancies, including grass fallow and uncropped margins."""
    import valley
    import land03_ground
    from contextlib import ExitStack
    polygons=[]
    with ExitStack() as context:
        for name in ('_fence_row','_wall','_path'):
            context.enter_context(land03_ground.override(valley,name,lambda *a,**opts:None))
        context.enter_context(land03_ground.override(valley,'_cornfield',
            lambda m,c,*a,**opts:polygons.append(c)))
        valley._fields(type('Site',(),{'m':None,'put':lambda *args:None})())
    return polygons


def zones(plan):
    result=[]
    for key,lot in plan.lots.items():
        border=[]
        bound=0.
        for p,q in edges(lot['polygon']):
            length=hypot(q[0]-p[0],q[1]-p[1])
            border.append((p[0],p[1],(q[1]-p[1])/length,(p[0]-q[0])/length))
            bound=max(bound,hypot(p[0]-lot['x'],p[1]-lot['z']))
        result.append((key,lot['x'],lot['z'],bound,border))
    return result


def mask(cells,x,z,radius):
    result=[]
    for key,u,v,bound,border in cells:
        if abs(x-u)>bound+radius or abs(z-v)>bound+radius:continue
        if all((x-a)*nx+(z-b)*nz<radius for a,b,nx,nz in border):result.append(key)
    return tuple(sorted(result))


def size(key):
    for prefix,r in RADII.items():
        if key.startswith(prefix):return r
    return 0.


@lru_cache(None)
def common_foliage(name):
    """Source geometry of the shared tree and talus variants, in local XZ."""
    result={}
    with (OUT/(name+'.glb')).open('rb') as source:
        n=struct.unpack_from('<I',source.read(20),12)[0]
        gltf=json.loads(source.read(n))
        for mesh in gltf['meshes']:
            key=mesh['name']
            if not size(key):continue
            points=set()
            for primitive in mesh['primitives']:
                data=gltf['accessors'][primitive['attributes']['POSITION']]
                view=gltf['bufferViews'][data['bufferView']]
                assert data['type']=='VEC3' and data['componentType']==5126
                start=28+n+view.get('byteOffset',0)+data.get('byteOffset',0)
                stride=view.get('byteStride',12)
                source.seek(start)
                blob=source.read(stride*data['count'])
                for i in range(data['count']):
                    points.add(struct.unpack_from('<f4xf',blob,i*stride))
            result[key]=points
    return result


def canopies(p):
    points=dict(common_foliage('works'))
    if p.id=='K':points.update(common_foliage('frontier'))
    for mesh in p.meshes:
        if size(mesh.name):
            points[mesh.name]=set(zip(mesh.p[::3],mesh.p[2::3]))
    # The original designer's clearance is a minimum. Individual asymmetric
    # crowns occasionally reach a little farther than the species average.
    reach={name:max(size(name),max(hypot(x,z) for x,z in shape)+.007)
           for name,shape in points.items()}
    return points,reach


def pollard(data,cells,points,reach):
    """Old public works have independent visibility. Keep their trees in the
    same group, turning or shortening overhanging branches at the plot edge.
    A crown may stay if it is wholly outside any one supporting line per lot.
    """
    changes={}
    for group,items in data['instances'].items():
        if not group or 'block' in group or group.startswith('bay_pioneers'):continue
        for key,poses in items.items():
            if key not in points:continue
            for i,(x,_,z,yaw,s) in enumerate(poses):
                touched=mask(cells,x,z,s*reach[key]+.02)
                if not touched:continue
                def fit(angle):
                    ratio=1.
                    c,t=cos(angle),sin(angle)
                    for name,_,_,_,border in cells:
                        if name not in touched:continue
                        legal=0.
                        for u,v,nx,nz in border:
                            gap=(x-u)*nx+(z-v)*nz-.02
                            if gap<=0:continue
                            dx,dz=-nx*c+nz*t,-nx*t-nz*c
                            extent=max(a*dx+b*dz for a,b in points[key])*s
                            legal=max(legal,gap/max(extent,1e-5))
                        ratio=min(ratio,legal)
                    return ratio
                if fit(yaw)>=1.:continue
                candidates=(j*pi/16*sign for j in range(17) for sign in (1,-1))
                ratio,_,angle=max((fit(yaw+r),-abs(r),r) for r in candidates)
                assert ratio>.60,(group,key,i,'trunk in plot')
                changes.setdefault(group,[]).append([key,i,round(yaw+angle,5),round(s*ratio,5)])
    return changes


def forest(p,plan,old,land):
    data=layout(p.id)
    p.meshes.append(bent_grass(p.id))
    cells=zones(plan)
    points,reach=canopies(p)
    removed=defaultdict(list)
    additions=defaultdict(list)
    stands=defaultdict(lambda:defaultdict(list))
    trunks=[]
    roads=[]
    for width,path in plan.paths:
        for a,b in zip(path,path[1:]):
            roads.append((a,b,width/2))
    def verge(x,z,s):
        return any(segment(x,z,a,b)<r+s for a,b,r in roads
                   if min(a[0],b[0])-r-s<x<max(a[0],b[0])+r+s and
                      min(a[1],b[1])-r-s<z<max(a[1],b[1])+r+s)

    def plant(key,pose,guard=None):
        x,y,z,a,s=pose
        cut=mask(cells,x,z,s*reach[key])
        if guard:cut=(*cut,guard)
        target=stands[key][cut] if cut else additions[key]
        target.append([round(n,4) for n in pose])
        if key.startswith(('elm','pine','fir')):
            trunks.append((x,z,s))

    # Re-seat edge trees and remove old talus where a slope became meadow.
    # Old trees outside the survey stay byte-for-byte the same.
    for group,items in data['instances'].items():
        retired=group.startswith('lot_block') and not (p.id=='F' and group=='lot_block0')
        if group and not retired:continue
        for key,poses in items.items():
            radius=size(key)
            if key in CROPS:
                for pose in poses:
                    assert not mask(cells,pose[0],pose[2],.12),('field occupied',pose)
                if retired:additions[key].extend(poses)
            if not radius:continue
            for i,pose in enumerate(poses):
                x,y,z,a,s=pose
                if abs(x)>57 or abs(z)>52:continue
                if retired and p.id in ('F','K'):continue
                touch=mask(cells,x,z,radius*s)
                dy=land(x,z)-old(x,z)
                stone=key.startswith(('crag','fr_shale'))
                trimmed=verge(x,z,min(radius*.52,.44)*s)
                if p.id=='B' and key.startswith('bush') and 30.<x<36.:
                    # Keep both ruts of the old valley road clear through
                    # the junction with the new eastern farm crossing.
                    if segment(x,z,(31.418,-4.61),(35.038,-7.792))<.56:
                        trimmed=True
                if not retired and not (touch or abs(dy)>.013 or trimmed):
                    if reach[key]>radius and mask(cells,x,z,s*reach[key]):
                        removed[key].append(i)
                        plant(key,pose)
                    elif key.startswith(('elm','pine','fir')):
                        trunks.append((x,z,s))
                    continue
                if not retired:removed[key].append(i)
                if trimmed or (touch and mask(cells,x,z,.03)):continue
                if stone and abs(dy)>.36:continue
                if touch and p.id!='F' and key.startswith(('pine','elm','fir')):
                    # Feather thickets into the town. A uniform ring around
                    # every clearing would disclose the land plan in winter.
                    keep=(sin(x*12.9898+z*78.233)*43758.5453)%1.
                    edge=mask(cells,x,z,.85)
                    if keep<(.68 if edge else .29):continue
                    if p.id=='C' and z>13 and keep<.79:continue
                    if p.id=='C' and z>13:s*=.82
                if abs(dy)>.014:
                    sink=.09
                    if stone:sink=.23*s
                    if key.startswith(('bush','bay_bloom')):sink=.05
                    y=land(x,z)-sink
                plant(key,(x,y,z,a,s))

    # A single scatter field over the full town avoids a repeated garden in
    # every lot. Interlocking clumps of grasses shade into clearings and scrub.
    rng=Random(62071+ord(p.id)*937)
    weights={'F':1.03,'A':.75,'B':.93,'C':.77,'K':.61}
    minimum_x=min(x for _,x,_,_,_ in cells)-5
    minimum_z=min(z for _,_,z,_,_ in cells)-5
    maximum_x=max(x for _,x,_,_,_ in cells)+5
    maximum_z=max(z for _,_,z,_,_ in cells)+5
    area=(maximum_x-minimum_x)*(maximum_z-minimum_z)
    def sample():
        return rng.uniform(minimum_x,maximum_x),rng.uniform(minimum_z,maximum_z)
    def density(x,z):
        return .51+.23*sin(.667*x+.52*z)+.13*cos(.382*x-.839*z)+.11*sin(1.73*x+.614*z)

    if p.id=='F':
        # An old moor at the western end, from open grass to heather and
        # saplings. The windbreak straddles the survey line, never its centre.
        for x,z,key,sc in [
                (-29.86,-9.62,'pine2',.79),(-28.59,-9.24,'pine0',.52),
                (-27.02,-7.46,'elm_bay1',.66),(-25.73,-7.84,'pine1',.42),
                (-22.77,-9.64,'pine3',.63),(-21.04,-8.26,'elm1',.64),
                (-18.44,-6.08,'pine2',.48),(-26.10,-5.18,'elm2',.39),
                (-29.52,-4.90,'pine1',.37),(-20.51,-4.84,'bush2',1.56)]:
            plant(key,(x,land(x,z)-.074,z,rng.random()*pi,sc))
        # The future high street does not exist at first. Native vegetation
        # fills its verge until there is a charter and a reason to go uphill.
        for j in range(347):
            x=rng.uniform(-32.,30.)
            if abs(abs(x)-16.96)<1.17:continue
            z=rng.uniform(-15.35,-13.52) if j%2 else rng.uniform(-11.75,-10.48)
            if z>-12 and abs(z+12.42-.31*sin(x*.568))<.69:continue
            key='bush'+str(j%4)
            sc=rng.uniform(.61,1.23)
            if j%17==0:
                key='pine'+str((j//17)%4)
                sc=rng.uniform(.37,.64)
            if j%7==3:key='bush_bent'
            plant(key,(x,land(x,z)-.091,z,rng.random()*pi,sc),'@hill')
    for i in range(int(area*.175)):
        x,z=sample()
        lush=density(x,z)
        owners=mask(cells,x,z,-.54)
        if not owners or verge(x,z,.51):continue
        if rng.random()>(.16+lush*.79)*weights[p.id]:continue
        if any(hypot(x-u,z-v)<1.54+s*1.18 for u,v,s in trunks):continue
        near_water=plan.lots[owners[0]]['zone']=='river'
        r=rng.random()
        variant=rng.randrange(4)
        if p.id=='F' and (near_water or r<.46):key='elm_bay'+str(variant%3)
        elif r<(.32 if p.id in ('C','K') else .75):key='elm'+str(variant)
        else:key='pine'+str(variant)
        s=rng.uniform(.39,.72)+.18*max(0.,lush-.52)
        if p.id=='K':s*=.89
        if p.id=='F' and 'R01' in owners:s*=.65
        plant(key,(x,land(x,z)-.09,z,rng.uniform(-pi,pi),s))

    for i in range(int(area*.76)):
        x,z=sample()
        if not mask(cells,x,z,-.08):continue
        lush=density(x,z)
        if rng.random()>.46+lush*.71:continue
        for j in range(rng.randrange(2,6)):
            u,v=x+rng.gauss(0,.44),z+rng.gauss(0,.417)
            if not mask(cells,u,v,-.03) or verge(u,v,.13):continue
            shade=density(u,v)
            r=rng.random()
            variant=rng.randrange(4)
            depth=.035
            if r<(.18 if p.id in ('K','C') else .085):
                key=('fr_shale' if p.id=='K' else 'crag')+str(variant)
                sc=rng.uniform(.16,.54)
                depth=.19*sc
            elif r<.49:
                key='bush_bent'
                sc=rng.uniform(.79,1.51)
            elif r<.582 and p.id=='F':
                key='bay_bloom'+str(variant%2)
                sc=rng.uniform(.57,1.16)
            else:
                key='bush'+str((variant if shade>.61 else variant%2))
                sc=rng.uniform(.64,1.24)*(.78+.42*shade)
            plant(key,(u,land(u,v)-depth,v,rng.uniform(-pi,pi),sc))

    # Dwarf bent in the undisturbed verge between stone flags and grassland.
    # Reuse the meadow batch and clearance masks. Leave the old cart-way
    # entrance bare wherever a stone street will be superimposed at charter.
    fringe=Random(236198+ord(p.id))
    for a,b,inner in p.m.cart_edges:
        x,z=a[0],a[2]
        if p.id=='F' and not (x<-18.33 and -13.9<z<-11.25):continue
        patch=.5+.24*sin(x*1.45+z*2.1)+.18*cos(x*4.2-z*.64)
        if fringe.random()>patch*.82:continue
        u,v=x-inner[0],z-inner[2]
        length=max(.0001,hypot(u,v))
        if length<.038:continue
        for i in range(fringe.randint(2,5)):
            scale=fringe.uniform(.20,.50)
            t=fringe.uniform(-.18,1.11)
            d=fringe.uniform(.002,.083)+(scale-.2)*.13
            px=x+(b[0]-x)*t+d*u/length
            pz=z+(b[2]-z)*t+d*v/length
            y=land(px,pz)
            if y<p.water+.22 or abs(y-a[1])>.21:continue
            # The cart's tyre runs at .55 of the half-width. The outermost
            # blade must stay beyond .65 on the narrowest frontage.
            scale=min(scale,(d+.105)/reach["bush_bent"])
            plant("bush_bent",(px,y-.037*scale,pz,fringe.uniform(-pi,pi),scale))

    result={}
    pruning=pollard(data,cells,points,reach)
    if pruning:result['@pruning']=pruning
    for key in sorted(set(additions)|set(stands)|set(removed)):
        obj={}
        if removed[key]:obj['remove']=removed[key]
        if additions[key]:obj['add']=additions[key]
        if stands[key]:obj['stands']=[[list(ids),v] for ids,v in sorted(stands[key].items())]
        result[key]=obj
    return result
