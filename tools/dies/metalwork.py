"""Low-relief metal casting tools. All coordinates are in the die's own space."""
import bpy, bmesh
from math import pi, tau, cos, sin, atan2, hypot
from mathutils import Vector, Matrix, Euler
from contextlib import contextmanager
from collections import defaultdict

def xy(r,a):
    return r*cos(a),r*sin(a)


class Die:
    def __init__(self):
        self.batches=defaultdict(lambda: ([],[]))
        self.t=Matrix.Identity(4)

    @contextmanager
    def frame(self,x=0,y=0,z=0,rx=0,ry=0,rz=0,size=(1,1,1)):
        prev=self.t
        self.t=prev @ Matrix.Translation((x,y,z)) @ Euler((rx,ry,rz)).to_matrix().to_4x4() @ Matrix.Diagonal((*size,1))
        try:
            yield self
        finally:
            self.t=prev

    def mesh(self,pts,faces,m,bevel=0,smooth=False):
        vs,fs=self.batches[m,round(bevel,3),smooth]
        first=len(vs)
        vs.extend(tuple(self.t @ Vector(v)) for v in pts)
        fs.extend(tuple(i+first for i in f) for f in faces)

    def prism(self,p,z,d,m,b=.23):
        pts=[v for i,v in enumerate(p) if not i or v!=p[i-1]]
        if pts[0]==pts[-1]:pts.pop()
        n=len(pts)
        vs=[(x,y,z+j*d/2) for j in (-1,1) for x,y in pts]
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n+n))]
        fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.mesh(vs,fs,m,b)

    def bar(self,x,y,z,w,h,d,m,b=.23,a=0,r=0):
        c,s=cos(a),sin(a)
        r=min(r,.49*w,.49*h)
        p=[]
        for j,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for i in range(6 if r else 1):
                theta=(j+i/5)*pi/2
                px=(w*.5-r)*u+r*cos(theta)
                py=(h*.5-r)*v+r*sin(theta)
                p.append((x+c*px-s*py,y+s*px+c*py))
        self.prism(p,z,d,m,b)

    def line(self,x0,y0,x1,y1,z,w,d,m,b=.21):
        self.bar((x0+x1)/2,(y0+y1)/2,z,hypot(x0-x1,y0-y1),w,d,m,b,atan2(y1-y0,x1-x0))

    def disk(self,x,y,z,r,d,m,b=.21,n=72):
        self.prism([(x+r*cos(i*tau/n),y+r*sin(i*tau/n)) for i in range(n)],z,d,m,b)

    def turn(self,x,y,p,m,n=80,smooth=True,b=0):
        vs=[(x+max(.002,r)*cos(tau*i/n),y+max(.002,r)*sin(tau*i/n),z)
            for r,z in p for i in range(n)]
        fs=[]
        for j in range(len(p)):
            a=j*n
            c=((j+1)%len(p))*n
            for i in range(n):
                k=(i+1)%n
                fs.append((a+i,a+k,c+k,c+i))
        self.mesh(vs,fs,m,b,smooth)

    def lip(self,x,y,z,r,w,d,m,b=.23,n=108):
        lo=r-w/2
        hi=r+w/2
        self.turn(x,y,[(lo,z-d/2),(hi,z-d/2),(hi,z+d/2),(lo,z+d/2)],m,n,False,b)

    def bead(self,x,y,z,r,w,m,n=88):
        self.turn(x,y,[(r+w*cos(tau*j/14),z+w*sin(tau*j/14)) for j in range(14)],m,n)

    def ball(self,x,y,z,r,m,d=1,n=32):
        # A single vertex at each pole avoids the tiny axial dimple that
        # otherwise mars the specular highlights on an enamel lens.
        rings=18
        vs=[(x,y,z+r*d)]
        for j in range(1,rings):
            a=j*pi/rings
            rr=r*sin(a)
            vs.extend((x+rr*cos(tau*i/n),y+rr*sin(tau*i/n),z+d*r*cos(a)) for i in range(n))
        end=len(vs)
        vs.append((x,y,z-r*d))
        fs=[]
        for i in range(n):
            k=(i+1)%n
            fs.append((0,1+i,1+k))
            for j in range(rings-2):
                a=1+j*n
                fs.append((a+i,a+n+i,a+n+k,a+k))
            fs.append((end,end-n+k,end-n+i))
        self.mesh(vs,fs,m,0,True)

    def cord(self,points,r,m,n=12):
        vs,fs=[],[]
        points=[Vector(v) for v in points]
        up=Vector((0,0,1))
        u=up
        for i,p in enumerate(points):
            u0=points[min(i+1,len(points)-1)]-points[max(i-1,0)]
            axis=u0.normalized()
            u=u-axis*axis.dot(u)
            if u.length<.001:u=axis.cross(Vector((1,0,0)))
            u.normalize()
            v=axis.cross(u)
            vs.extend(tuple(p+r*(u*cos(j*tau/n)+v*sin(j*tau/n))) for j in range(n))
            if i:
                a=(i-1)*n
                fs.extend((a+j,a+(j+1)%n,a+(j+1)%n+n,a+j+n) for j in range(n))
        fs.extend([tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))])
        self.mesh(vs,fs,m,0,True)

    def arc(self,x,y,z,r,a,b,t,m,n=64):
        self.cord([(x+r*cos(a+(b-a)*i/n),y+r*sin(a+(b-a)*i/n),z) for i in range(n+1)],t,m)

    def bolt(self,x,y,z,r=2,m='gold',a=0):
        self.disk(x,y,z+.028*r,r*1.15,.31*r,'pitch',.098*r,32)
        self.disk(x,y,z+.24*r,r,.53*r,m,.151*r,36)
        self.bar(x,y,z+.513*r,r*1.68,r*.268,.038*r,'black',0,a)
        self.bar(x-.151*r*sin(a),y+.151*r*cos(a),z+.519*r,r*1.64,r*.044,.03*r,'pale',0,a)

    def star(self,x,y,z,r,m='pale',n=8,ray=.31,depth=.365,notch=.75):
        pts=[]
        for j in range(n*2):
            a=tau*j/(2*n)+pi*.5
            k=r*(ray if j%2 else (notch if j%4 else 1))
            pts.append((x+k*cos(a),y+k*sin(a),z))
        faces=[tuple(reversed(range(2*n)))]
        faces.extend((j,(j+1)%(n*2),n*2) for j in range(2*n))
        self.mesh(pts+[(x,y,z+r*depth)],faces,m,.09)

    def ticks(self,x,y,z,r,n,length,major,thick,tall,m,every=5):
        for i in range(n):
            a=i*tau/n
            length_i=major if i%every==0 else length
            w=thick*1.77 if i%every==0 else thick
            self.bar(x+(r-length_i/2)*cos(a),y+(r-length_i/2)*sin(a),z,length_i,w,tall,m,0,a)

    def build(self,palette):
        for (m,b,smooth),(vs,fs) in self.batches.items():
            data=bpy.data.meshes.new(m)
            data.from_pydata(vs,[],fs)
            bm=bmesh.new()
            bm.from_mesh(data)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(data)
            bm.free()
            data.update()
            obj=bpy.data.objects.new(m,data)
            bpy.context.scene.collection.objects.link(obj)
            obj.data.materials.append(palette[m])
            if smooth:data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
            if b>0:
                mod=obj.modifiers.new('Filed edges','BEVEL')
                mod.width=b
                mod.segments=4
                mod.use_clamp_overlap=False
                mod.limit_method='ANGLE'
                mod.angle_limit=.69
                mod.harden_normals=True
                mod=obj.modifiers.new('Flat stock','WEIGHTED_NORMAL')
                mod.keep_sharp=True


def metal(name,rgb,m,rough,wear):
    mat=bpy.data.materials.new(name)
    graph=mat.node_tree
    node=lambda key:graph.nodes.new('ShaderNode'+key)
    link=graph.links.new
    surface=graph.nodes.get('Principled BSDF')
    pos=node('NewGeometry').outputs['Position']

    def noise(scale,detail=2.):
        tex=node('TexNoise')
        tex.inputs["Scale"].default_value=scale
        tex.inputs["Roughness"].default_value=.617
        tex.inputs['Detail'].default_value=detail
        link(pos,tex.inputs['Vector'])
        return tex.outputs['Fac']

    pool=noise(.169,5)
    pits=noise(1.42,4)
    color=node('ValToRGB')
    ramp=color.color_ramp
    ramp.elements[0].position=.24
    ramp.elements[1].position=.79
    ramp.elements[0].color=tuple(x*(1-wear)*(1+i*.2) for i,x in enumerate(rgb))+(1.,)
    ramp.elements[1].color=tuple(min(1,x*1.29) for x in rgb)+(1.,)
    mid=ramp.elements.new(.499)
    mid.color=tuple(.89*x for x in rgb)+(1.,)
    link(pool,color.inputs[0])
    link(color.outputs[0],surface.inputs['Base Color'])
    surface.inputs['Metallic'].default_value=m
    grade=node('MapRange')
    grade.inputs['To Min'].default_value=rough+.152
    grade.inputs['To Max'].default_value=rough-.111
    link(pits,grade.inputs['Value'])
    link(grade.outputs['Result'],surface.inputs['Roughness'])
    bump=node('Bump')
    bump.inputs['Strength'].default_value=.192*wear
    bump.inputs['Distance'].default_value=.228
    link(pits,bump.inputs['Height'])
    link(bump.outputs[0],surface.inputs['Normal'])
    if name in ('wine','jade','ivory','night','enamel'):
        surface.inputs['Coat Weight'].default_value=.42
        surface.inputs['Coat Roughness'].default_value=.213
    return mat


def palette():
    # Linear reflectance and surface finish. All colours and relief are procedural.
    paints={
        'gold':((.799,.466,.143),.913,.249,.62),
        'pale':((.965,.732,.396),.899,.226,.442),
        'cast':((.599,.312,.116),.872,.293,.602),
        'copper':((.692,.252,.104),.899,.296,.68),
        'bronze':((.241,.102,.048),.912,.361,.789),
        'silver':((.542,.586,.571),.871,.253,.47),
        'black':((.008,.010,.012),.543,.41,.66),
        'pitch':((.004,.004,.004),.29,.54,.44),
        'iron':((.053,.064,.064),.828,.375,.661),
        'steel':((.116,.14,.143),.862,.373,.705),
        'enamel':((.009,.029,.037),.476,.471,.72),
        'rib':((.015,.042,.043),.75,.485,.679),
        'ivory':((.773,.648,.404),.177,.46,.31),
        'wine':((.298,.021,.008),.314,.277,.718),
        'jade':((.024,.234,.194),.387,.261,.57),
        'night':((.016,.076,.097),.349,.327,.624),
    }
    return {k:metal(k,*v) for k,v in paints.items()}
