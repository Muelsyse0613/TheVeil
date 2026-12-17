"""Small metric mesh workshop. The room is built from dimensioned solid parts."""
from math import cos, sin, tau, pi
from collections import defaultdict
from contextlib import contextmanager
import bpy
from mathutils import Vector as V, Matrix as M

X,Y,Z=[V(p) for p in [(1,0,0),(0,1,0),(0,0,1)]]
O=V((0,0,0))
I=M.Identity(3)


def az(a):
    return V((cos(a),sin(a),0))


def basis(z,x=None):
    u=V(z).normalized()
    if x is None:
        x=Z if abs(u.z)<.94 else X
    v=(V(x)-u*V(x).dot(u)).normalized()
    return M((v,u.cross(v),u)).transposed()


def rz(a):return M.Rotation(a,3,'Z')
def ry(a):return M.Rotation(a,3,'Y')
def rx(a):return M.Rotation(a,3,'X')


class Forge:
    def __init__(self):
        self.groups=defaultdict(lambda:([],[],[]))
        self.p=O
        self.rot=I

    def at(self,t):
        return self.p+self.rot@V(t)

    @contextmanager
    def frame(self,p=O,rot=I):
        before=self.p,self.rot
        self.p=self.at(p)
        self.rot=self.rot@rot
        yield
        self.p,self.rot=before

    def mesh(self,verts,faces,m,bevel=0,smooth=False):
        vs,fs,sm=self.groups[m,round(bevel,4)]
        base=len(vs)
        vs.extend(tuple(self.at(v)) for v in verts)
        fs.extend(tuple(base+i for i in poly) for poly in faces)
        if type(smooth)==bool:sm.extend([smooth]*len(faces))
        else:sm.extend(smooth)

    def box(self,p,size,m,b=0,q=I):
        x,y,z=(i*.5 for i in size)
        a=V(p)
        vs=[a+q@V((i*x,j*y,k*z)) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,b)

    def beam(self,p,t,w,d,m,b=0,side=None):
        a,b1=V(p),V(t)
        self.box((a+b1)*.5,(w,d,(b1-a).length),m,b,basis(b1-a,side))

    def plate(self,points,z,depth,m,b=0):
        pts=[(x,y,z+v*depth*.5) for v in (-1,1) for x,y in points]
        n=len(points)
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.mesh(pts,fs,m,b)

    def turn(self,p,z,profile,m,n=48,closed=False):
        # Radius, station along axis. Duplicate a cross section at every station,
        # keeping the silhouette smooth but finishing each shoulder with a crisp edge.
        a=V(p)
        r=basis(z)
        up=r@Z
        circle=[r@az(tau*i/n) for i in range(n)]
        vs,fs,sm=[],[],[]
        for radius,s in profile:
            center=a+up*s
            vs.extend(center+v*radius for v in circle)
        for j in range(len(profile) if closed else len(profile)-1):
            c=n*j
            k=(j+1)%len(profile)
            d=n*k
            face=abs(profile[k][1]-profile[j][1])<.0000001 or n<13
            for i in range(n):
                h=(i+1)%n
                fs.append((c+i,c+h,d+h,d+i))
                sm.append(not face)
        if not closed:
            b=n*(len(profile)-1)
            fs.extend([tuple(reversed(range(n))),tuple(range(b,b+n))])
            sm.extend([False,False])
        self.mesh(vs,fs,m,0,sm)

    def post(self,p,z,h,r,m,b=0,n=32,r2=None):
        h*=.5
        t=r if r2 is None else r2
        b=min(b,h*.95,r*.91,t*.91)
        profile=[(r-b,-h),(r,-h+b),(t,h-b),(t-b,h)] if b else [(r,-h),(t,h)]
        self.turn(p,z,profile,m,n)

    def rod(self,p,t,r,m,b=0,n=16,r2=None):
        a=V(p)
        u=V(t)-a
        self.post(a+u*.5,u,u.length,r,m,b,n,r2)

    def loop(self,p,z,r,w,h,m,b=0,n=64):
        d=h*.5
        a=max(.001,r-w)
        b=min(b,d*.9,w*.47)
        if b:
            profile=[(a+b,-d),(r-b,-d),(r,-d+b),(r,d-b),(r-b,d),(a+b,d),(a,d-b),(a,-d+b)]
        else:
            profile=[(a,-d),(r,-d),(r,d),(a,d)]
        self.turn(p,z,profile,m,n,True)

    def torus(self,p,z,r,w,m,n=48,k=8):
        profile=[(r+w*cos(tau*i/k),w*sin(tau*i/k)) for i in range(k)]
        self.turn(p,z,profile,m,n,True)

    def globe(self,p,r,m,q=I,n=20):
        sx,sy,sz=(r,r,r) if type(r) in (float,int) else r
        pts=[]
        faces=[]
        for j in range(n//2+1):
            a=(j/(n//2)-.5)*pi
            for i in range(n):
                t=tau*i/n
                pts.append(V(p)+q@V((sx*cos(a)*cos(t),sy*cos(a)*sin(t),sz*sin(a))))
        for j in range(n//2):
            for i in range(n):
                c=j*n+i
                h=j*n+(i+1)%n
                faces.append((c,h,h+n,c+n))
        self.mesh(pts,faces,m,0,True)

    def pipe(self,points,r,m,n=10):
        pts=[V(p) for p in points]
        vs,fs=[],[]
        x=None
        for i,p in enumerate(pts):
            u=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]
            u.normalize()
            q=basis(u,x)
            x=q@X
            for j in range(n):
                vs.append(p+q@az(tau*j/n)*r)
                if i:
                    a=(i-1)*n+j
                    b=(i-1)*n+(j+1)%n
                    fs.append((a,b,b+n,a+n))
        fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
        self.mesh(vs,fs,m,0,True)

    def bolts(self,p,z,r,count,s,m='brass',ang=0):
        q=basis(z)
        for i in range(count):
            t=V(p)+q@az(ang+tau*i/count)*r
            self.post(t,z,s*.52,s*1.25,'steel',s*.12,n=14)
            self.post(t+V(z)*(s*.43),z,s*.72,s,m,s*.12,n=6)

    def build(self,palette):
        print('MESHES',len(self.groups),'FACES',sum(len(v[1]) for v in self.groups.values()),flush=True)
        for (m,b),(vs,fs,sm) in self.groups.items():
            data=bpy.data.meshes.new(m)
            data.from_pydata(vs,[],fs)
            data.polygons.foreach_set('use_smooth',sm)
            data.update()
            ob=bpy.data.objects.new(m,data)
            bpy.context.scene.collection.objects.link(ob)
            data.materials.append(palette[m])
            if b:
                mod=ob.modifiers.new('Dressed corners','BEVEL')
                mod.width=b
                mod.segments=3
                mod.use_clamp_overlap=False
                mod.limit_method='ANGLE'
                mod.angle_limit=.51
                mod.harden_normals=True
                mod=ob.modifiers.new('Flat boards','WEIGHTED_NORMAL')
                mod.keep_sharp=True
