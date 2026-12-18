"""Terrain and placement utilities for the seven outer districts.

This kit follows the scale of the existing railway. Ground is exported as an
indexed, shaded mesh. Embankments are part of the land and plot surfaces are
surveyed separately, so houses sit on the same ground during and after a build.
"""
import bisect
from collections import defaultdict
import forge
from places import Place, sat, ramp, hill
from forge import *

ASH = '827767'
LIME = 'cbb68f'
BONE = 'dfc99e'
FERRO = '294344'
PATINA = '548576'
GLAZE = '476a68'
CORD = '474035'
GILT = 'cf9d53'
OAK = '93613b'
RUST = '8a3b2a'
SIGNAL = 'a4472d'
FIR = '61503d'
COKE = '2e3235'
SAND = 'ad997c'
LANTERN = 'ffd887'
TAR = '37362e'

# Soil, grasses, cliff, scree and storm strand colours. Each district uses
# local stone to relate the outcrops, architecture and the road metalling.
PALETTE = {
    'G': ('786550','707e4c','99905a','7a756c','928975','827964'),
    'H': ('564831','4d6137','82814e','635740','756342','5f5936'),
    'I': ('5e5245','53633e','747248','575d5e','707170','786b5c'),
    'J': ('65503a','4f6842','798452','6d7270','888d82','817768'),
    'K': ('74533e','5c6544','82734d','804836','946349','87604a'),
    'L': ('76634a','5a6935','86774a','867962','a19277','958569'),
    'M': ('6a513e','58603d','806f48','56554f','746854','83745d')
}

def smooth(t):
    return t*t*(3-2*t)

def near(x,z,cx,cz,rx,rz):
    return ramp(((x-cx)/rx)**2+((z-cz)/rz)**2,1.0,.0)

def coords(x,y,z,rot,dx=0,dy=0,dz=0):
    return x+dx*cos(rot)+dz*sin(rot),y+dy,z-dx*sin(rot)+dz*cos(rot)

def spine(points, step=.65):
    """Tensioned Hermite centre line, including the two correct end tangents."""
    line=[]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        aa=points[i-1] if i else sub(a,sub(b,a))
        bb=points[i+2] if i+2<len(points) else add(b,sub(b,a))
        d=math.dist(a,b)
        ma=scale(sub(b,aa),.87*d/(math.dist(aa,a)+d))
        mb=scale(sub(bb,a),.87*d/(math.dist(bb,b)+d))
        n=max(1,round(d/step))
        for j in range(n):
            t=j/n
            p=mix(a,b,smooth(t))
            line.append(add(p,add(scale(ma,t*(1-t)**2),scale(mb,t*t*(t-1)))))
    return line+[points[-1]]

class Frontier(Place):
    def __init__(self,key,water,view,contour):
        super().__init__(key)
        self.water=water
        self.contour=contour
        self.props.update(view=view,group_lights={},group_steam={},group_walks={},
                          landmarks={},boxes={})
        self.paths=[]
        self.road_index=defaultdict(list)
        self.verges=defaultdict(list)
        self.clearings=[]
        self.pads=[]
        self.slopes=[]
        self.grid=[]
        self.vegetation=None
        self.paint=None
        self.palette=PALETTE[key]
        self.grain=random.Random(ord(key)*19441)
        self.seed=random.Random(ord(key)*38452)
        self.index_noise=tuple(self.seed.uniform(-1,1) for _ in range(128*128))
        self.bg=Mesh('fr_bank_'+key)

    def noise(self,x,z):
        # Different prime steps on both axes keep long drainage features
        # from repeating. Period is much longer than the visible landscape.
        i=math.floor(x)
        j=math.floor(z)
        s=smooth(x-i)
        t=smooth(z-j)
        h=i*173+j*1621
        table=self.index_noise
        return ((1-s)*table[h&16383]+s*table[(h+173)&16383])*(1-t)+(
                (1-s)*table[(h+1621)&16383]+s*table[(h+1794)&16383])*t

    def folded(self,x,z):
        n=self.noise
        u=.046*x+.069*z
        v=.085*x-.055*z
        return n(u,v)+.47*n(2.26*u,2.26*v)+.238*n(4.77*u,4.77*v)+.105*n(9.41*u,9.41*v)+.046*n(20.23*u,20.23*v)

    def rocky(self,x,z):
        return self.noise(.27*x,.23*z)*.42+self.noise(.49*x,.63*z)*.23+self.noise(x*1.29,z*1.11)*.094

    def marker(self,key,loc,dims,label=''):
        assert not any(a[0]==key for a in self.points), (self.id,key)
        self.spot(key,*loc)
        self.props['boxes'][key]=list(dims)
        if label:self.props['landmarks'][key]=label

    def batch(self,what,group,data):
        if group:
            self.props['group_'+what].setdefault(group,[]).append(data)
        elif what=='walks':
            self.props.setdefault('walks',[]).append(data)
        else:getattr(self,what).append(data)

    def lantern(self,x,y,z,group='',rot=0,size=1):
        self.put('lamp',x,y,z,rot,size,group)
        self.batch('lights',group,[x,y+1.99*size,z,2.32*size,1.08*size])

    def lamp_source(self,x,y,z,group='',size=1):
        self.batch('lights',group,[x,y,z,2.54*size,1.06*size])

    def rotor(self,group,name,x,y,z,rot=0,size=1.,speed=.72):
        self.props.setdefault('group_rotors',{}).setdefault(group,[]).append([name,x,y,z,rot,size,speed])

    def fume(self,x,y,z,group='',spread=.56,billow=.18):
        self.batch('steam',group,[x,y,z,spread,billow])

    def walk(self,a,b,group=''):
        self.batch('walks',group,[*a,*b])

    def mesh(self,name):
        for part in self.meshes:
            if part.name==name:return part
        m=Mesh(name)
        self.meshes.append(m)
        return m

    def pin(self,key,x,y,z,rot=0,size=1,group=''):
        """Local frame for grouped instancing and props such as lamps."""
        return Frame(self,key,(x,y,z,rot),size,group)

    def clear(self,x,z,w,d,rot=0,tag=''):
        self.clearings.append((x,z,w*.5,d*.5,cos(rot),sin(rot),tag))

    def flat(self,x,y,z,w,d,rot=0,apron=1.7,clear=True,tag=''):
        if clear:self.clear(x,z,w,d,rot,tag)
        self.pads.append((x,z,w*.5,d*.5,cos(rot),sin(rot),y,apron))

    def incline(self,a,b,width=1.46,apron=.57):
        """A final graded cut for steep paths and flights of stairs."""
        dx,dy,dz=sub(b,a)
        d=hypot(dx,dz)
        self.slopes.append((a,dx/d,dz/d,d,dy/d,width*.5,apron))

    def road(self,pts,w=1.72,main=False,col='',mat=GRAVEL,paint=True,apron=1.45):
        points=spine(pts)
        col=col or ('977e62' if main else '876b4c')
        if paint:self.paths.append((points,w,main,col,mat))
        r=.5*w
        for a,b in zip(points,points[1:]):
            dx,dy,dz=sub(b,a)
            record=(a[0],a[1],a[2],dx,dy,dz,1/max(1e-8,dx**2+dz**2),r,apron)
            m=r+apron+.69
            for i in range(math.floor((min(a[0],b[0])-m)/4),math.floor((max(a[0],b[0])+m)/4)+1):
                for j in range(math.floor((min(a[2],b[2])-m)/4),math.floor((max(a[2],b[2])+m)/4)+1):
                    self.road_index[(i,j)].append(record)
                    if paint:self.verges[(i,j)].append(record)
        return points

    def kerb(self,x,z,verge=False):
        best=(1e4,0.,1.,1.)
        for a,b,c,dx,dy,dz,k,r,m in (self.verges if verge else self.road_index).get((math.floor(x*.25),math.floor(z*.25)),()):
            u=x-a
            v=z-c
            t=sat((u*dx+v*dz)*k)
            dist=hypot(u-dx*t,v-dz*t)-r
            if dist<best[0]:best=(dist,b+dy*t,r,m)
        return best

    def cleared(self,x,z,gap=0.):
        for a,b,r,t,c,s,name in self.clearings:
            u=x-a
            v=z-b
            if abs(u*c-v*s)<r+gap and abs(u*s+v*c)<t+gap:return name or '-'
        return ''

    def height(self,x,z):
        y=self.contour(self,x,z)
        for a,b,r,t,c,s,alt,m in self.pads:
            u=x-a
            v=z-b
            dx=abs(u*c-v*s)-r
            if dx>m:continue
            dz=abs(u*s+v*c)-t
            if dz>m:continue
            q=hypot(max(0.,dx),max(0.,dz))
            if q<m:y+=(alt-y)*ramp(q,m,.13)
        dist,ry,r,m=self.kerb(x,z)
        if dist<m:y+=(ry-y)*ramp(dist,m,.086)
        for (xx,alt,zz),c,s,d,pitch,r,m in self.slopes:
            u=(x-xx)*c+(z-zz)*s
            v=abs((z-zz)*c-(x-xx)*s)
            if u<-.36 or u>d+.36 or v>r+m:continue
            y+=(alt+pitch*min(d,max(.0,u))-y)*ramp(max(-u,u-d),.36,.02)*ramp(v,r+m,r)
        return y

    def make_ground(self):
        """Keep a close mesh around the town, then ease out towards the fog.

        Per-vertex contacts, light trapping and damp bands are baked here.
        Folds steeper than 40 degrees get a vertical rock UV projection.
        """
        rng=self.grain
        g=[0.]
        for end,steps in [(25.,50),(37.,15),(55.,11),(74.,7),(98.,7)]:
            origin=g[-1]
            g.extend(origin+(end-origin)*(i+1)/steps for i in range(steps))
        g=[-q for q in reversed(g[1:])]+g
        self.grid=g
        n=len(g)
        pts=[]
        for j,z in enumerate(g):
            hz=min(g[min(j+1,n-1)]-z,z-g[j-1])*.133
            for i,x in enumerate(g):
                hx=min(g[min(i+1,n-1)]-x,x-g[i-1])*.133
                xx=x+rng.uniform(-hx,hx)
                zz=z+rng.uniform(-hz,hz)
                pts.append((xx,self.height(xx,zz),zz))
        self.pts=pts
        normals=[]
        colors=[]
        for a,(x,y,z) in enumerate(pts):
            i=a%n
            j=a//n
            west=pts[a-1] if i else pts[a]
            east=pts[a+1] if i<n-1 else pts[a]
            north=pts[a-n] if j else pts[a]
            south=pts[a+n] if j<n-1 else pts[a]
            u=unit(cross(sub(south,north),sub(east,west)))
            normals.append(u)
            relief=0.
            if 5<=i<n-5 and 5<=j<n-5:
                for v in [-n,n,1,-1]:
                    az=.0
                    for d in (1,3,5):
                        ox,oy,oz=pts[a+d*v]
                        if oy>y:
                            az=max(az,(oy-y)/max(.05,hypot(ox-x,oz-z)))
                    relief+=min(1.,az)*.102
            colors.append(self.shade(x,y,z,u,relief))
        m=self.m
        lut={}
        self.winding=set()
        for j in range(1,n):
            for i in range(1,n):
                r=j*n+i
                a,b,c,d=r-n-1,r-1,r,r-n
                # Short diagonal avoids long needle triangles on cliffs.
                if math.dist(pts[a],pts[c])<math.dist(pts[b],pts[d]):
                    faces=((a,b,c),(a,c,d))
                    self.winding.add(a)
                else:faces=((a,b,d),(b,c,d))
                for tri in faces:
                    normal=unit(cross(sub(pts[tri[1]],pts[tri[0]]),sub(pts[tri[2]],pts[tri[0]])))
                    if normal[1]<.762:
                        mat=ROCK
                        plane=1 if abs(normal[0])>abs(normal[2]) else 2
                    else:
                        mats=[colors[idx][0] for idx in tri]
                        mat=mats[0] if mats[0]==mats[1] else mats[2]
                        plane=0
                    for idx in tri:
                        key=(idx,mat,plane)
                        if key not in lut:
                            pos=pts[idx]
                            normal_i=normals[idx]
                            uv=(pos[0],pos[2]) if not plane else (pos[2 if plane==1 else 0],-pos[1])
                            col=colors[idx][2 if mat==ROCK else 1]
                            lut[key]=len(m.p)//3
                            m.p.extend(pos)
                            m.n.extend(normal_i)
                            m.c.extend([min(255,max(1,round(q*255))) for q in col]+[255])
                            m.uv.extend(uv)
                            m.mat.extend((.0,mat/32))
                        m.idx.append(lut[key])
        roads=self.props.setdefault('roads',{}).setdefault('',[])
        for path_id,(pts,width,main,col,mat) in enumerate(self.paths):
            level=.029+.006*(path_id%4)
            self.lane(self.m,pts,width,main,col,mat,level)
            line=[round(width,3),int(main)]
            for x,y,z in pts:line.extend((round(x,3),round(self.sample(x,z)+level+.034,3),round(z,3)))
            roads.append(line)

    def sample(self,x,z):
        """Ground triangle ray intersection. The exact baked surface, not a
        second sample of the continuous function, is the base of every prop.
        """
        g=self.grid
        n=len(g)
        i=max(0,min(n-2,bisect.bisect_right(g,x)-1))
        j=max(0,min(n-2,bisect.bisect_right(g,z)-1))
        start=n*j+i
        for base in (start,start+1,start-1,start+n,start-n,start+n+1,start+n-1,start-n+1,start-n-1):
            if base<0 or base>=n*(n-1) or base%n==n-1:continue
            a,b,c,d=base,base+n,base+n+1,base+1
            faces=((a,b,c),(a,c,d)) if a in self.winding else ((a,b,d),(b,c,d))
            for i,j,k in faces:
                ox,oy,oz=self.pts[i]
                ux,uy,uz=self.pts[j]
                vx,vy,vz=self.pts[k]
                dx=x-ox;dz=z-oz
                ux-=ox;uz-=oz;vx-=ox;vz-=oz
                det=ux*vz-uz*vx
                t=(dx*vz-dz*vx)/det
                u=(dz*ux-dx*uz)/det
                if t>=-1e-6 and u>=-1e-6 and t+u<=1.000001:
                    return oy+(uy-oy)*t+(vy-oy)*u
        return self.height(x,z)

    def shade(self,x,y,z,normal,relief):
        soil,leaf,dry,rock,chip,beach=self.palette
        climate=self.noise(x*.17+11,z*.14)
        specks=self.noise(.47*x,.58*z)*.5+self.noise(1.47*x,.96*z)*.17
        stain=climate*.7+specks
        top=normal[1]
        light=(.955+stain*.29)*(1.-relief)
        h=y-self.water
        stripe=.5+.5*sin(4.26*y-.51*x+.66*z+stain)
        stone=blend(rock,chip,.27+stripe*.45)
        stone=tint(stone,light*(.74+.26*ramp(h,.05,.85)))
        dist,ry,hw,apron=self.kerb(x,z,True)
        terrain=GRASS
        c=blend(leaf,dry,sat(.34+climate*.31+.35*self.noise(.043*x,.05*z)+.21*specks))
        # Keep one projection on flat ground. A hard material transition
        # would put a one-triangle sawtooth fringe on every man-made cut.
        loose=blend(soil,beach,ramp(h,-.06,.46))
        worn=.83*ramp(dist+.071*stain,.56,-.17)
        c=blend(c,loose,ramp(h+specks*.287,.92,.14))
        c=blend(c,soil,worn)
        moss=ramp(top,.915,.658)
        if self.id=='I':moss=max(moss,ramp(y+stain*.59,8.1,10.1))
        c=blend(c,stone,moss)
        if self.paint:
            c,terrain=self.paint(x,y,z,normal,stain,c,terrain)
        c=tint(c,light*(.56+.44*ramp(h,-.08,.74)))
        return terrain,c,blend(c,stone,ramp(top,.96,.61))

    def lane(self,m,points,width,main,col,mat=GRAVEL,level=.037):
        rng=self.grain
        prev=None
        for j,(x,y,z) in enumerate(points):
            a=points[max(j-1,0)]
            b=points[min(j+1,len(points)-1)]
            u=unit((b[2]-a[2],0,a[0]-b[0]))
            if main:
                edges=(-.556,-.466,-.306,-.247,-.142,.09,.236,.31,.453,.558)
                shades=(.658,.892,.62,.83,.985,.83,.62,.892,.658)
            else:
                edges=(-.54,-.391,.04,.39,.54)
                shades=(.72,1.,.89,.67)
            row=[]
            for i,t in enumerate(edges):
                e=abs(t)
                drift=.023*sin(j*.32+i*.12)+rng.uniform(-.012,.012)
                pos=add((x,y,z),scale(u,(t+drift)*width))
                dy=level+.034*(1.-2*e)-.051*ramp(e,.41,.57)
                row.append((pos[0],self.sample(pos[0],pos[2])+dy,pos[2]))
            if prev is not None:
                for a,h in enumerate(shades):
                    m.face([prev[a],prev[a+1],row[a+1],row[a]],tint(col,h*rng.uniform(.943,1.048)),mat,Y)
            prev=row

    def scatter(self,forest=1.,broadleaf=.17,crags=1.,bushes=1.,beach=1.,red=False):
        rng=self.seed
        r=rng.uniform
        n=self.noise
        filled={}
        for j in range(round(6800*forest)):
            x,z=r(-71,71),r(-71,71)
            dist=max(abs(x),abs(z))
            if dist>42 and rng.random()>.66:continue
            s=r(.59,1.13)*(.893+.26*n(x*.09,z*.12))
            y=self.sample(x,z)
            if y<self.water+.29:continue
            if self.cleared(x,z,s*.87) or self.kerb(x,z)[0]<s*.77:continue
            d=abs(self.sample(x+.68,z)-y)+abs(self.sample(x,z-.57)-y)
            if d>.92:continue
            growth=.74+n(.087*x,.091*z)*.58+n(.21*x,.17*z)*.31
            if self.vegetation:
                growth,h,sf=self.vegetation(x,y,z,growth,broadleaf)
                s*=sf
            else:h=broadleaf
            if rng.random()>growth:continue
            cell=(int((x+78)*.6),int((z+78)*.6))
            if cell in filled:continue
            filled[cell]=True
            if rng.random()<h and dist<42:
                name='elm'
                s*=.87
            else:name='pine' if dist<28 else 'fir'
            self.put(name+str(rng.randrange(4)),x,y-.17-.19*d,z,r(-pi,pi),s)
        for j in range(round(3700*crags)):
            if j<1840:x,z=r(-48,48),r(-48,48)
            else:x,z=r(-26,26),r(-26,26)
            y=self.sample(x,z)
            if y<self.water-.81:continue
            d=max(abs(self.sample(x+.59,z)-y),abs(self.sample(x,z+.59)-y))
            margin=r(.12,.73)
            if self.cleared(x,z,margin) or self.kerb(x,z)[0]<margin:continue
            nearwater=y<self.water+.47
            b=1.08 if d>.31 else (.53*beach if nearwater else .123)
            if rng.random()>b:continue
            s=r(.12,.31)+min(1.73,d*1.6)*r(.18,.96)
            if nearwater:s*=r(.6,1.61)
            if self.cleared(x,z,s*.86) or self.kerb(x,z)[0]<s*.87:continue
            v='fr_shale' if red else 'crag'
            self.put(v+str(rng.randrange(4)),x,y-s*r(.17,.67),z,r(-pi,pi),s)
        for j in range(round(bushes*4350)):
            x,z=r(-38,38),r(-38,38)
            gap=self.kerb(x,z)[0]
            if gap<.035:continue
            y=self.sample(x,z)
            if y<self.water+.036:continue
            d=max(abs(self.sample(x+.31,z)-y),abs(self.sample(x,z+.31)-y))
            if d>.23:continue
            if n(x*.43,z*.41)+rng.random()*.82<.073:continue
            tag=self.cleared(x,z,.01)
            if tag=='-':continue
            s=r(.52,1.47)
            if gap<.29:s*=.65
            name='bush'+str(rng.randrange(4)) if not tag else 'bush1'
            self.put(name,x,y-.036,z,r(-pi,pi),s,('lot_'+tag) if tag else '')

    def save(self):
        assert self.m.idx and self.pts
        if self.bg.idx:
            self.meshes.append(self.bg)
            self.put(self.bg.name,0,0,0)
        for k in ('group_lights','group_walks','group_steam'):
            assert set(self.props[k]).issubset({m.name for m in self.meshes}|set(self.inst)), (self.id,k)
        glb('region_'+self.id,self.meshes)
        data=dict(instances=self.inst,lights=self.lights,steam=self.steam,tracks=self.tracks,points=self.points,water=self.water,props=self.props)
        (forge.OUT/('region_'+self.id+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))

class Frame:
    def __init__(self,land,key,pose,size,group):
        self.land=land
        self.key=key
        self.pose=pose
        self.size=size
        self.group=group

    def pos(self,x,y,z):
        return coords(*self.pose,x*self.size,y*self.size,z*self.size)

    def add(self,name,x=0,y=0,z=0,rot=0,size=1):
        self.land.put(name,*self.pos(x,y,z),rot+self.pose[-1],size*self.size,self.group)

    def lamp(self,x,y,z,size=1):
        self.land.lantern(*self.pos(x,y,z),self.group,self.pose[-1],self.size*size)

    def glow(self,x,y,z,size=1):
        self.land.lamp_source(*self.pos(x,y,z),self.group,self.size*size)

    def smoke(self,x,y,z,s=.5,h=.17):
        self.land.fume(*self.pos(x,y,z),self.group,s*self.size,h*self.size)

    def walk(self,a,b):
        self.land.walk(self.pos(*a),self.pos(*b),self.group)
