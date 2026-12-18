"""Rebuild a graded site using the existing district artisans.

Only the height field and its verge are touched. Roads, vehicles and public
works retain the old reference geometry. The old JSON remains the source for
all existing placements (including Annex's indexed pruning).
"""
from contextlib import contextmanager
import json
from math import floor, sqrt, hypot, sin, cos, pi
from pathlib import Path

import forge


@contextmanager
def override(owner, key, fn):
    previous = getattr(owner, key)
    try:
        setattr(owner, key, fn)
        yield
    finally:
        setattr(owner, key, previous)


def source(city):
    """Re-run the hand-composed source. Record exactly which faces are relief."""
    import places
    if city == 'F':
        import elm, elm_land
        module, method, generate = elm_land, 'ground', elm.build
    elif city == 'A':
        # places.harbor() normally writes straight through to disk.
        captured = []
        def generate():
            with override(places.Place,'save',lambda obj: captured.append(obj)):
                places.harbor()
            return captured[0]
        module, method = places, 'terrain'
    elif city == 'B':
        import valley
        module, method, generate = valley, '_terrain', valley.valley
    elif city == 'C':
        import colliery
        module, method, generate = colliery, '_terrain', colliery.colliery
    elif city == 'K':
        import frontier_iron
        module, method, generate = frontier_iron.Frontier, 'make_ground', frontier_iron.redrock
    else:
        raise ValueError(city)
    ground = getattr(module, method)

    def remember(item,*args,**kwargs):
        m = item if isinstance(item,forge.Mesh) else item.m
        assert not m.idx
        ground(item,*args,**kwargs)
        m.relief_end = len(m.idx)
        m.relief_vertices = len(m.p)//3

    with override(module,method,remember):
        p = generate()
    if city == 'K' and p.bg.idx:
        p.meshes.append(p.bg)
        p.put(p.bg.name,0,0,0)
    return p


def save(p, target):
    with override(forge,'OUT',Path(target)):
        forge.glb('region_'+p.id,p.meshes)


class Surface:
    """Exact triangle samples, including the old nonuniform grid at the skirts."""
    def __init__(self):
        self.cells = {}

    def record(self, a, b, c):
        x,y,z = a
        bx, by, bz = b[0]-x,b[1]-y,b[2]-z
        cx, cy, cz = c[0]-x,c[1]-y,c[2]-z
        det = bx*cz - bz*cx
        if abs(det)<1e-9: return
        data = (x,y,z,bx/det,by,bz/det,cx/det,cy,cz/det)
        for i in range(floor(min(x,b[0],c[0])),floor(max(x,b[0],c[0]))+1):
            for j in range(floor(min(z,b[2],c[2])),floor(max(z,b[2],c[2]))+1):
                self.cells.setdefault((i,j),[]).append(data)

    def __call__(self,u,v):
        for x,y,z,bx,by,bz,cx,cy,cz in self.cells.get((floor(u),floor(v)),()):
            dx,dz = u-x,v-z
            q = dx*cz-dz*cx
            r = dz*bx-dx*bz
            if min(q,r)>-1e-6 and q+r<1.000001:
                return y + by*q + cy*r
        raise ValueError(('off terrain',u,v))


def ramp(x, a=0., b=1.):
    t = min(1., max((x-a)/(b-a), 0.))
    return t*t*(3.-2.*t)


def height(plan,x,y,z):
    """Blend selected benches into local relief. Margins are west, north, east, south."""
    for a,b,w,d,c,s,h,(left,top,right,bottom) in plan.benches:
        u=(x-a)*c-(z-b)*s
        if u<-w-left or u>w+right:continue
        v=(x-a)*s+(z-b)*c
        if v<-d-top or v>d+bottom:continue
        dx=max(0.,(-w-u)/left,(u-w)/right)
        dz=max(0.,(-d-v)/top,(v-d)/bottom)
        t=1.-ramp(hypot(dx,dz))
        if t>0:
            y += (h-y)*t
    return y


def colour(plan,x,y,z,up):
    """New meadow uses each district's soil and sediment colours."""
    k = plan.city
    if k=='F':
        import elm_land
        return elm_land.terrain_color(x,y,z,up)
    wave=.5+.19*sin(x*.47+z*.866)+.23*sin(x*.251-z*.235)+.08*cos(z*1.37+x*.61)
    if up<.75:
        tones=('784832','97634e') if k=='K' else ('56504a','988c79')
        return forge.blend(*tones,wave),forge.ROCK
    tones={"A":('626f52','8b8965'),"B":('536644','8e8c51'),
           "C":('46553f','918a5b'),"K":('5c6544','88734d')}
    return forge.blend(*tones[k],wave),forge.GRASS


def rises(plan):
    """Profile the approach cuts on both sides of a road's centre line."""
    from frontier_land import spine
    ramps={}
    for index,profile in plan.profiles.items():
        width,poly=plan.paths[index]
        assert len(profile)==len(poly),(plan.city,index)
        route=spine([(x,y,z) for (x,z),y in zip(poly,profile)],.29)
        r=.50*width+.084
        for (x,y,z),(a,b,c) in zip(route,route[1:]):
            u,v=a-x,c-z
            segment=(x,y,z,u,b-y,v,1./(u*u+v*v),r)
            for i in range(floor(x-1.73),floor(x+1.73)+1):
                for j in range(floor(z-1.73),floor(z+1.73)+1):
                    ramps.setdefault((i,j),[]).append(segment)
    return ramps


def road_level(x,y,z,ramps):
    reach=1.28
    best=y
    for a,b,c,dx,dy,dz,inv,r in ramps.get((floor(x),floor(z)),()):
        u,v=x-a,z-c
        t=min(1.,max(0.,(u*dx+v*dz)*inv))
        distance=hypot(u-dx*t,v-dz*t)
        if distance<reach:
            best=y+(b+dy*t-y)*(1.-ramp(distance,r,r+.68))
            reach=distance
    return best


def remesh(p, plan):
    """Regrade the outlying land without moving any inner courtyard or facade.

    Subdivision uses an edge's own length and two endpoints. Adjacent faces
    always split a shared edge in exactly the same places, even where B and C
    change grid resolution. Existing relief beyond these small patches is
    copied with its original normals, colours and material coordinates.
    """
    m = p.m
    end = m.relief_end
    if p.id=='K':
        end = (len(p.grid)-1)**2*6   # lanes follow the height field
    if p.id=='C':
        def bands(a,b):
            return set([*range(-85,a,2),*[j*.625 for j in range(round(a*1.6),round(b*1.6)+1)],*range(b+2,86,2)])
        end = (len(bands(-40,40))-1)*(len(bands(-28,23))-1)*6
    old = Surface()
    land = Surface()
    patch = forge.Mesh('cut')
    terrain = []
    pts = list(zip(m.p[::3],m.p[1::3],m.p[2::3]))
    revised = {}
    ramps=rises(plan)
    from land03_green import zones,mask,fields
    protected=zones(plan)
    farms=[]
    if p.id=='B':
        for poly in fields():
            border=[]
            for (x,z),(u,v) in zip(poly,poly[1:]+poly[:1]):
                d=hypot(x-u,z-v)
                border.append((x,z,(v-z)/d,(x-u)/d))
            farms.append(border)

    def project(pt):
        if pt in revised:return revised[pt]
        x,y,z = pt
        h=height(plan,x,y,z)
        if ramps and (floor(x),floor(z)) in ramps:
            if not mask(protected,x,z,.178):
                h=road_level(x,h,z,ramps)
        if p.id=='K' and abs(h-y)>.0001:
            margin=p.kerb(x,z)[0]
            h=y+(h-y)*ramp(margin,.055,.245)
        if farms and abs(h-y)>.0001:
            if any(all((x-a)*nx+(z-b)*nz<.34 for a,b,nx,nz in q) for q in farms):
                h=y
        if y<p.water+.03:h=y
        if abs(h-y)<.0005:h=y
        new=(x,h,z)
        revised[pt]=new
        return new

    def refine(a,b,c):
        # Split the longest affected edge. The midpoint comes from the old
        # triangle, never from an already graded neighbouring vertex.
        longest=.99**2
        if ramps and any((floor(t[0]),floor(t[2])) in ramps for t in (a,b,c)):
            longest=.395**2
        split=None
        for l,r,w in ((a,b,c),(b,c,a),(c,a,b)):
            span=(l[0]-r[0])**2+(l[2]-r[2])**2
            if span<=longest:continue
            mid=((l[0]+r[0])*.5,(l[1]+r[1])*.5,(l[2]+r[2])*.5)
            longest=span
            split=(l,r,mid,w)
        if split:
            l,r,mid,w=split
            # No new curvature where the adjoining face is ungraded.
            if project(l)==l and project(r)==r:
                revised[mid]=mid
            refine(l,mid,w)
            refine(mid,r,w)
            return
        u,v,w=project(a),project(b),project(c)
        land.record(u,v,w)
        n=forge.unit(forge.cross(forge.sub(v,u),forge.sub(w,u)))
        x,y,z=[(u[j]+v[j]+w[j])/3. for j in range(3)]
        col,mat=colour(plan,x,y,z,abs(n[1]))
        patch.face([u,v,w],col,mat,forge.Y,
                   [.964+.061*sin(t[0]*.47-t[2]*.91)+.036*cos(t[0]*1.453+t[2]*.337) for t in (u,v,w)])

    for t in range(0,end,3):
        i,j,k=m.idx[t:t+3]
        a,b,c=pts[i],pts[j],pts[k]
        old.record(a,b,c)
        if project(a)==a and project(b)==b and project(c)==c:
            land.record(a,b,c)
            terrain.extend((i,j,k))
        else:
            refine(a,b,c)
    # Drop replaced triangles and unused vertices, preserving original indices
    # for the non-terrain section (notably interior-mapped window panes).
    first=max(m.idx[:end])+1
    keep=sorted(set(terrain))
    new_index={old:i for i,old in enumerate(keep)}
    shift=len(keep)-first
    tail=m.idx[end:]
    assert not tail or min(tail)>=first
    for field, stride in [('p',3),('c',4),('n',3),('uv',2),('mat',2)]:
        src=getattr(m,field)
        dst=src[:0]
        for i in keep:dst.extend(src[i*stride:i*stride+stride])
        dst.extend(src[first*stride:])
        dst.extend(getattr(patch,field))
        setattr(m,field,dst)
    m.panes=[(i+shift,n) for i,n in m.panes]
    m.idx=m.idx[:0]
    m.idx.extend(new_index[i] for i in terrain)
    m.idx.extend(i+shift for i in tail)
    base=len(pts)+shift
    m.idx.extend(i+base for i in patch.idx)
    if p.id=='F':
        # The old dirt road extends beyond the original terrace by five units.
        # Its centre line and wheel ruts must stay seated on the new ground.
        for i in range(len(keep),base):
            x,y,z=m.p[3*i:3*i+3]
            if (x>29 and -.94<z<.84) or (abs(x)>15 and -27.4<z<-24.32):
                m.p[3*i+1]=land(x,z)+max(.02,min(.107,y-old(x,z)))
    return old, land


def trails(p,plan,land):
    """Twinned cart ruts laid on the actual relief. No lots are marked here."""
    from random import Random
    from frontier_land import spine
    m=p.m
    for j,(width,path) in enumerate(plan.paths):
        if p.id=='F':
            # Approach roads stand or fall together with their connecting street.
            group = 'done_town' if path[0][1]>-10. else 'bay_hill'
            m=next(obj for obj in p.meshes if obj.name==group)
        rng=Random(837+j+ord(p.id)*631)
        nodes=spine([(x,0.,z) for x,z in path],.293)
        prev=None
        for i,(x,_,z) in enumerate(nodes):
            a=nodes[max(0,i-1)]
            b=nodes[min(len(nodes)-1,i+1)]
            dx,dz=b[0]-a[0],b[2]-a[2]
            d=hypot(dx,dz)
            bend=.05*sin(i*.84+j)
            scale=width*.5*(1.+.046*sin(i*.79+j))
            # Cart marks fade in a ragged grass edge beyond the last frontage.
            if j or p.id!='F':
                scale*=.26+.74*ramp(len(nodes)-1-i,0.,4.)
            row=[]
            sides=[-1.-rng.random()*.091,-.78,-.66+bend,-.437+bend,
                   .414+bend,.621+bend,.78,1.+rng.random()*.113]
            for s in sides:
                u,v=x-s*dz*scale/d,z+s*dx*scale/d
                row.append((u,land(u,v)+.029+.0032*(j%4),v))
            if prev:
                for l,col in enumerate(('736944','8a7956','624c36','907956','634f39','8c7959','776a48')):
                    mat=forge.GRAVEL if l in (1,3,5) else forge.SOIL
                    tint=forge.tint(col,rng.uniform(.914,1.066))
                    m.cart_strip([prev[l],prev[l+1],row[l+1],row[l]],tint,mat,l)
            prev=row


def landing(p,land):
    """Old ferry-bank mooring marks the easement without a sign or border."""
    if p.id!='F':return
    m=p.m
    for i,x in enumerate([4.17,5.31,6.44,7.68]):
        z=6.15+.083*sin(3.44*x)
        sill=land(x,z)
        h=.489+.067*sin(x*3.77)
        m.cyl(x,sill-.221,z,.093,h+.221,'5c4833',forge.BARK,9,.083)
        for t in (.02,.12):m.cyl(x,sill+h-t,z,.097,.044,'423d33',forge.IRONWORK,9)
        if i in (0,2):
            m.rod((x-.172,sill+h-.078,z),(x+.183,sill+h-.078,z),.036,
                  '443d34',forge.IRONWORK,7,caps=True)
        if i==2:continue
        a=(x,sill+h-.144,z)
        if i==1:
            for j in range(8):
                u=forge.mix(prev,a,j/8)
                v=forge.mix(prev,a,(j+1)/8)
                m.rod((u[0],u[1]-.161*sin(pi*j/8),u[2]),
                      (v[0],v[1]-.161*sin(pi*(j+1)/8),v[2]),
                      .018,'756145',forge.TIMBER,5,caps=False)
        prev=a


def crossings(p,land):
    """Two timber occupation crossings used by farm carts, under the rail head."""
    if p.id!='B':return
    m=p.m
    for x in (-41.05,36.02):
        z=5.5
        for j in range(6):
            m.box(x,.219,z+(j-2.5)*.133,1.27,.139,.127,
                  ('826448','8b7051','77634a')[j%3],forge.TIMBER,bottom=False)
        for sign in (-1,1):
            for j in range(3):
                m.box(x,.205,z+sign*(.666+.155*j),1.27,.151,.149,
                      ('73583f','826850','8d7758')[j],forge.TIMBER,bottom=False)
            for side in (-1,1):
                for j in range(3):
                    m.cyl(x+.511*side,.287,z+sign*(.057+.133*j),.023,.018,
                          '574e40',forge.IRONWORK,6)
            v=z+1.71*sign
            h=land(x,v)+.041
            m.face([(x-.64,.279,z+sign*1.055),(x+.64,.279,z+sign*1.055),
                    (x+.53,h,v),(x-.53,h,v)],'7f694b',forge.GRAVEL,forge.Y)
            for side in (-1,1):
                u=x+side*.731
                y=land(u,v)
                m.box(u,y+.296,v,.101,.783,.112,'644d37',forge.TIMBER)
                m.box(u,y+.611,v,.112,.081,.121,'c8b799',forge.PAINTED)

def cart_levels(p,old,land):
    """The courier's route must meet its two outer ruts after F is graded."""
    if p.id!='F':return {}
    from land03 import OUT
    routes={'roads':p.props['roads'],
            'cart_roads':json.loads((OUT/'yards_F.json').read_text())['roads']}
    moves={}
    for table,roads in routes.items():
        for group,paths in roads.items():
            for i,row in enumerate(paths):
                for j in range(3,len(row),3):
                    x,y,z=row[j-1:j+2]
                    if abs(land(x,z)-old(x,z))<.012:continue
                    h=land(x,z)+min(.107,max(.021,y-old(x,z)))
                    moves.setdefault(table,[]).append([group,i,j,round(h,4)])
    return moves
