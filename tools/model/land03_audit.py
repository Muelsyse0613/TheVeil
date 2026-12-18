"""Geometry and access checks, run before writing a survey."""
import json
import struct
from math import hypot
from functools import lru_cache
from land03 import local, edges, inside, OUT
from land03_green import layout, mask, zones, fields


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
        for i,poly in enumerate(fields()):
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


def original_buildings(p,plan):
    """Catch fixed walls, overhead wires, lamps and trim beyond pick boxes."""
    cells=zones(plan)
    clipped=set()
    for m in p.meshes:
        if m.name=='site':
            faces=m.idx[p.m.relief_end:]
        elif 'block' not in m.name and m.name.startswith(('done_','fr_bank_','bay_hill','old_')):
            faces=m.idx
        else:
            continue
        for n in range(0,len(faces),3):
            a,b,c=faces[n:n+3]
            x,y,z=[(m.p[a*3+i]+m.p[b*3+i]+m.p[c*3+i])/3. for i in range(3)]
            for key in mask(cells,x,z,-.02):
                if y>plan.lots[key]['y']+.044:clipped.add((key,m.name))
    assert not clipped,(plan.city,'existing structures',sorted(clipped))


def gradients(plan,old,land):
    from frontier_land import spine
    cells=zones(plan)
    for n,(width,path) in enumerate(plan.paths):
        prev=None
        for x,_,z in spine([(u,0.,v) for u,v in path],.17):
            y=land(x,z)
            hits=mask(cells,x,z,width*.42)
            assert not hits,(plan.city,n,'link crosses parcel',hits)
            if prev:
                slope=abs(y-prev[1])/hypot(x-prev[0],z-prev[2])
                assert slope<.62,(plan.city,n,'approach grade',slope,x,z)
            prev=x,y,z
    if plan.city=='B':
        for idx,poly in enumerate(fields()):
            for i in range(20):
                for j in range(20):
                    u,v=i/19,j/19
                    x,z=[(1-v)*((1-u)*poly[0][a]+u*poly[1][a])+v*((1-u)*poly[3][a]+u*poly[2][a]) for a in range(2)]
                    assert abs(land(x,z)-old(x,z))<.004,(idx,'cultivated ground',x,z)


def overhangs(p,plan,forest):
    """Verify the final, rounded poses, including groups before/after works."""
    from land03_green import canopies
    points,_=canopies(p)
    radii={k:max(hypot(x,z) for x,z in xy) for k,xy in points.items()}
    groups=layout(p.id)['instances']
    for group,patch in forest.get('@pruning',{}).items():
        for key,index,yaw,scale in patch:
            groups[group][key][index][3:5]=[yaw,scale]
    cells=zones(plan)
    for group,items in groups.items():
        if 'block' in group and not (p.id=='F' and group=='lot_block0'):continue
        if group.startswith('bay_pioneers') and group!='bay_pioneers0':continue
        for key,shape in points.items():
            data=forest.get(key,{}) if not group else {}
            remove=set(data.get('remove',[]))
            poses=[a for i,a in enumerate(items.get(key,[])) if i not in remove]
            poses.extend(data.get('add',[]))
            for owners,rows in [([],poses)]+data.get('stands',[]):
                for x,_,z,rot,scale in rows:
                    # A broad circle rejects distant titles. Sample actual
                    # branch tips for the few crowns that reach a boundary.
                    possible=set(mask(cells,x,z,radii[key]*scale))-set(owners)
                    if not possible:continue
                    for a,b in shape:
                        u,v=local(x,z,rot,a*scale,b*scale)
                        missed=possible.intersection(mask(cells,u,v,0))
                        assert not missed,(p.id,group,key,'overhang',x,z,missed)
