"""Geometry and access checks, run before writing a survey."""
import json
import struct
from math import hypot
from functools import lru_cache
from land03 import local, edges, inside, OUT
from land03_green import layout, mask, zones, segment


def box(x,z,w,d,a=0.):
    return [local(x,z,a,u*w/2,v*d/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]


def overlaps(p,q,gap=0.):
    """Separating axes for two convex, clockwise-in-screen-space polygons."""
    for a,b in ((p,q),(q,p)):
        for u,v in edges(a):
            l=hypot(v[0]-u[0],v[1]-u[1])
            if max(inside(u,v,t) for t in b)<=gap*l+1e-5:return False
    return True


@lru_cache(None)
def bounds(name):
    path=OUT/f'{name}.glb'
    with path.open('rb') as f:
        n=struct.unpack_from('<I',f.read(20),12)[0]
        info=json.loads(f.read(n))
    return {m['name']:info['accessors'][m['primitives'][0]['attributes']['POSITION']] for m in info['meshes']}


def reservations(city):
    data=layout(city)
    if city=='F':
        from elm_base import PLOTS
        for key,(x,_,z,a,w,d,_) in PLOTS.items():
            if key.startswith('block') and key!='block0':continue
            yield key,box(x,z,w,d,a)
    else:
        for key,x,y,z in data['points']:
            if key.startswith('block') or key not in data['props']['boxes']:continue
            w,h,d=data['props']['boxes'][key]
            yield key,box(x,z,w,d)
    meshes=dict(bounds('works'))
    for lib in ('annex','frontier','region_'+city):
        meshes.update(bounds(lib))
    names=('row0','valley_barn','valley_stall','station','dome','plant','mill','pit_portal',
           'valley_halt','valley_elevator','valley_mill','valley_stokehouse','valley_tower')
    for key,poses in data['instances'][''].items():
        if not key.startswith(names):continue
        b=meshes[key]
        u,_,v=b['min']
        r,_,t=b['max']
        for x,_,z,a,s in poses:
            corners=[local(x,z,a,i*s,j*s) for i,j in ((u,v),(r,v),(r,t),(u,t))]
            yield f'{key}@{round(x,1)},{round(z,1)}',corners
    # Protect the actual field margins including unplanted grass fallow, not
    # only cereal instances. Suppress the dressing while recording boundaries.
    if city=='B':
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
        for i,poly in enumerate(polygons):
            yield 'field'+str(i),poly
    if city in 'ABC':
        z=5.5 if city=='B' else 4.
        yield 'railway',box(0,z,116.,2.54)


def audit(plan,land=None):
    errors=[]
    key=plan.city
    lots=plan.lots
    reserved=list(reservations(key))
    walk=[]
    for a,l in lots.items():
        poly=l['polygon']
        if l['road']:walk.append(a)
        if l['quay']!=(key=='F' and a=='R01'):errors.append((a,'reserved quay'))
        for i,j in edges(poly):
            if not all(inside(i,j,q)>=-1e-5 for q in poly):errors.append((a,'concave'))
            for u in box(l['x'],l['z'],l['w']*.94,l['d']*.94,l['rot']):
                if inside(i,j,u)<-1e-6:errors.append((a,'inner rectangle'))
        if not 4.2<=l['w']<=6.41 or not 3.19<=l['d']<=5.11:
            errors.append((a,'size',l['w'],l['d']))
        for b,g in lots.items():
            if b==a:continue
            if a<b and overlaps(poly,g['polygon']):errors.append((a,b,'overlapping'))
            common=any(i==t and j==s for i,j in edges(poly) for s,t in edges(g['polygon']))
            if common!=(b in l['adj']):errors.append((a,b,'boundary'))
        for name,g in reserved:
            if overlaps(poly,g):errors.append((a,'protected',name))
        if land:
            h=[]
            for i,j in edges(poly):
                for n in range(9):
                    x,z=[(i[k]*(8-n)+j[k]*n)/8 for k in (0,1)]
                    for t in (0.,.25,.5,.75,1.):
                        u=x+(l['x']-x)*t
                        v=z+(l['z']-z)*t
                        h.append(land(u,v))
            delta=max(abs(y-l['y']) for y in h)
            if delta>.065:errors.append((a,'grade',round(delta,4)))
            l['heights']=[round(land(x,z),4) for x,z in poly]
    for a in walk:
        walk.extend(b for b in lots[a]['adj'] if b not in walk)
    if set(walk)!=set(lots):errors.append(('no road',set(lots)-set(walk)))
    return errors
