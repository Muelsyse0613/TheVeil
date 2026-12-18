"""Meadow species, seasonal regrowth and surveyed clearances.

The original forest remains a single batch per species. Different stands in
that batch can overlap a parcel border; their visibility follows every touched
parcel, not simply the location of the stem.
"""
import json
from math import cos, sin, hypot, pi
from random import Random
from collections import defaultdict

import forge
from botany import card
from land03 import OUT, edges, inside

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


def forest(p,plan,old,land):
    data=layout(p.id)
    p.meshes.append(bent_grass(p.id))
    cells=zones(plan)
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
        cut=mask(cells,x,z,s*size(key))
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
                if not retired and not (touch or abs(dy)>.013 or trimmed):
                    if key.startswith(('elm','pine','fir')):trunks.append((x,z,s))
                    continue
                if not retired:removed[key].append(i)
                if trimmed or (touch and mask(cells,x,z,.03)):continue
                if stone and abs(dy)>.36:continue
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

    result={}
    for key in sorted(set(additions)|set(stands)|set(removed)):
        obj={}
        if removed[key]:obj['remove']=removed[key]
        if additions[key]:obj['add']=additions[key]
        if stands[key]:obj['stands']=[[list(ids),v] for ids,v in sorted(stands[key].items())]
        result[key]=obj
    return result
