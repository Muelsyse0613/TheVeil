"""Offline manufacture of the brass instrument plates.
Blender 5, no add-ons, local assets or external HDR environments required.
"""
import bpy,bmesh,sys,math,importlib
from mathutils import Vector
from math import pi,sin,cos,hypot,sqrt
from collections import defaultdict
from pathlib import Path

LIB=Path(__file__).resolve().parent
ROOT=LIB.parents[1]
sys.path.insert(0,str(LIB))
DIMS={'counters':(716,95),'dispatch':(608,110),'regulator':(570,111),'calendar_case':(326,104),'weather_case':(326,104)}
TAU=2*pi

class Machinist:
    def __init__(self):
        self.parts=defaultdict(lambda:[[],[]])
    def raw(self,verts,faces,mat,b=0.,smooth=False):
        vs,fs=self.parts[(mat,round(b,3),smooth)]
        offset=len(vs)
        vs.extend((x,-y,z) for x,y,z in verts)
        for f in faces:fs.append(tuple(i+offset for i in f))
    def polygon(self,points,z,d,mat,b=0.):
        pts=[v for i,v in enumerate(points) if i==0 or v!=points[i-1]]
        if pts[0]==pts[-1]:pts.pop()
        n=len(pts)
        verts=[(x,y,z+i*d*.5) for i in (-1,1) for x,y in pts]
        faces=[list(reversed(range(n))),list(range(n,2*n))]
        faces+=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.raw(verts,faces,mat,b)
    @staticmethod
    def _on(x,y,u,v,a):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
    def box(self,x,y,z,w,h,d,mat,b=0.,a=0.):
        pts=[self._on(x,y,i*w*.5,j*h*.5,a) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.polygon(pts,z,d,mat,b)
    def plate(self,x,y,z,w,h,d,mat,r=4.,b=.6,a=0.):
        r=min(r,w*.4999,h*.4999)
        if r<.01:return self.box(x,y,z,w,h,d,mat,b,a)
        pts=[]
        n=max(4,min(16,int(r*.8+3)))
        for k,(u,v) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
            for i in range(n+1):
                t=(k-1+i/n)*pi/2
                px=(w*.5-r)*u+r*cos(t)
                py=(h*.5-r)*v+r*sin(t)
                pts.append(self._on(x,y,px,py,a))
        self.polygon(pts,z,d,mat,b)
    def round(self,x,y,z,r,d,mat,b=0.,n=64):
        self.polygon([(x+r*cos(i*TAU/n),y+r*sin(i*TAU/n)) for i in range(n)],z,d,mat,b)
    def lathe(self,x,y,profile,mat,n=80):
        seq=list(profile)
        if seq[0]==seq[-1]:seq.pop()
        pts=[(x+max(r,.001)*cos(i*TAU/n),y+max(r,.001)*sin(i*TAU/n),z) for r,z in seq for i in range(n)]
        faces=[]
        for j in range(len(seq)):
            a=j*n;c=(j+1)%len(seq)*n
            for i in range(n):faces.append((a+i,c+i,c+(i+1)%n,a+(i+1)%n))
        self.raw(pts,faces,mat,0.,True)
    def ring(self,x,y,z,r,tube,mat,n=72):
        self.lathe(x,y,[(r+tube*cos(i*TAU/12),z+tube*sin(i*TAU/12)) for i in range(12)],mat,n)
    def wire(self,points,r,mat,closed=False):
        rows=[]
        for pt in points:
            if not rows or (Vector(pt)-rows[-1]).length>1.e-6:rows.append(Vector(pt))
        if len(rows)<2:return
        if (rows[0]-rows[-1]).length<1.e-6:
            rows.pop()
            closed=True
        k=len(rows)
        if k<2:return
        n=8 if r<.84 else 12
        verts=[]; faces=[]
        up=Vector((0,0,1))
        for i,p in enumerate(rows):
            j=(i+1)%k if closed else min(k-1,i+1)
            h=(i-1)%k if closed else max(0,i-1)
            axis=(rows[j]-rows[h]).normalized()
            u=axis.cross(up)
            if u.length<.001:u=axis.cross(Vector((0,1,0)))
            u.normalize()
            v=axis.cross(u).normalized()
            for s in range(n):
                t=s*TAU/n
                verts.append(p+(u*cos(t)+v*sin(t))*r)
                if closed or i<k-1:
                    a=i*n;b=j*n
                    faces.append((a+s,b+s,b+(s+1)%n,a+(s+1)%n))
        if not closed:faces.extend([list(reversed(range(n))),list(range((k-1)*n,k*n))])
        self.raw(verts,faces,mat,0.,True)
    def arc(self,x,y,z,r,lo,hi,width,mat,n=48):
        self.wire([(x+r*cos(lo+(hi-lo)*i/n),y+r*sin(lo+(hi-lo)*i/n),z) for i in range(n+1)],width*.5,mat)
    def knob(self,x,y,z,r,mat='brass',depth=1.):
        self.lathe(x,y,[(r*sin(i*pi/16),z+r*depth*cos(i*pi/16)) for i in range(17)],mat,32 if r<6 else 60)
    def screw(self,x,y,z,r=2.5,mat='steel',a=.55):
        self.round(x,y,z+.07*r,r*1.06,r*.18,'ebony',r*.06,20)
        self.round(x,y,z+.234*r,r*.883,r*.34,mat,r*.128,24)
        self.box(x,y,z+.414*r,r*1.48,r*.252,r*.04,'black',r*.012,a)
        self.box(x-sin(a)*r*.131,y+cos(a)*r*.131,z+.425*r,r*1.47,r*.058,r*.023,'bright',.0,a)
    def gear(self,x,y,z,r,d,mat='bronze',teeth=24):
        pts=[]
        size=min(r*.22,pi*r/teeth*.87)
        for j in range(teeth):
            for f,u in [(0,-size),(.23,-size),(.35,0.),(.69,0.),(.81,-size)]:
                t=(j+f)*TAU/teeth
                pts.append((x+(r+u)*cos(t),y+(r+u)*sin(t)))
        self.polygon(pts,z,d,mat,min(d*.22,size*.068))
    def mount(self,materials,quality):
        for (mat,b,smooth),(verts,faces) in self.parts.items():
            mesh=bpy.data.meshes.new(mat)
            mesh.from_pydata(verts,[],faces)
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
            obj=bpy.data.objects.new(mat,mesh)
            bpy.context.scene.collection.objects.link(obj)
            obj.data.materials.append(materials[mat])
            if smooth:mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
            if b>0.:
                mod=obj.modifiers.new('milled edges','BEVEL')
                mod.width=b
                mod.segments=4 if quality else 2
                mod.limit_method='ANGLE'
                mod.angle_limit=.61
                mod.harden_normals=True
                mod.use_clamp_overlap=True
                mod=obj.modifiers.new('turned finish','WEIGHTED_NORMAL')
                mod.keep_sharp=True


def material(name,rgb,metal,roughness):
    v=bpy.data.materials.new(name=name)
    v.use_nodes=True
    nodes=v.node_tree.nodes;link=v.node_tree.links.new
    def node(tag):return nodes.new('ShaderNode'+tag)
    base=nodes.get('Principled BSDF')
    world=node("NewGeometry")
    def tex(rate,detail):
        noise=node("TexNoise")
        noise.inputs['Scale'].default_value=rate
        noise.inputs['Detail'].default_value=detail
        noise.inputs['Roughness'].default_value=.667
        link(world.outputs['Position'],noise.inputs['Vector'])
        return noise.outputs['Fac']
    patina=tex(.083 if name!='wood' else .38,5.)
    grain=tex(1.9,2.)
    tint=node("ValToRGB")
    ramp=tint.color_ramp
    ramp.elements[0].position=.264
    ramp.elements[1].position=.776
    cold=(.33,.41,.37) if metal>.5 else (.44,.45,.44)
    ramp.elements[0].color=tuple(a*b for a,b in zip(rgb,cold))+(1.,)
    ramp.elements[1].color=tuple(min(1.,a*1.24) for a in rgb)+(1.,)
    mid=ramp.elements.new(.453)
    mid.color=tuple(a*.83 for a in rgb)+(1.,)
    link(patina,tint.inputs[0])
    link(tint.outputs[0],base.inputs['Base Color'])
    base.inputs['Metallic'].default_value=metal
    polish=node("MapRange")
    polish.inputs["To Min"].default_value=roughness+.167
    polish.inputs["To Max"].default_value=max(.091,roughness-.123)
    link(grain,polish.inputs['Value'])
    link(polish.outputs['Result'],base.inputs['Roughness'])
    bump=node("Bump")
    bump.inputs["Strength"].default_value=.176 if name in ['red','ivory','ebony','teal'] else .325
    bump.inputs["Distance"].default_value=.175
    link(grain,bump.inputs["Height"])
    link(bump.outputs[0],base.inputs['Normal'])
    if name in ['teal','red','wood','black']:
        base.inputs['Coat Weight'].default_value=.23
        base.inputs['Coat Roughness'].default_value=.29
    return v

def style():
    swatches={'black':((.041,.05,.048),.83,.343),'iron':((.119,.137,.133),.86,.41),
              'steel':((.591,.627,.656),.9,.242),'brass':((.725,.421,.141),.908,.328),
              'bright':((.914,.613,.311),.924,.231),'bronze':((.386,.192,.079),.863,.395),
              'copper':((.675,.263,.141),.928,.294),'red':((.149,.021,.016),.13,.334),
              'teal':((.015,.046,.047),.376,.345),'ebony':((.009,.012,.012),.27,.51),
              'wood':((.124,.043,.017),.129,.395),'ivory':((.821,.726,.526),.098,.441),
              'leather':((.082,.021,.013),.073,.56)}
    return {name:material(name,*args) for name,args in swatches.items()}

def scene_for(w,h,factor,samples,sink):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=samples
    scene.cycles.max_bounces=4
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.041
    scene.cycles.use_denoising=True
    scene.cycles.use_preview_denoising=False
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_x=w*factor
    scene.render.resolution_y=h*factor
    scene.render.resolution_percentage=100
    scene.render.filepath=str(sink)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=.06
    cam=bpy.data.cameras.new("Document camera")
    cam.type="ORTHO";cam.ortho_scale=w
    cam.clip_start=.1;cam.clip_end=1600.
    eye=bpy.data.objects.new("Camera",cam)
    scene.collection.objects.link(eye)
    eye.location=(w/2.,-h/2.,690.)
    eye.rotation_euler=(0.,0.,0.)
    scene.camera=eye
    env=bpy.data.worlds.new("Enamel studio")
    env.use_nodes=True
    bg=env.node_tree.nodes.get("Background")
    bg.inputs['Color'].default_value=(.488,.589,.716,1.)
    bg.inputs['Strength'].default_value=.419
    scene.world=env
    def softbox(pos,wh,power,rgb,label):
        s=bpy.data.lights.new(label,'AREA')
        s.shape='RECTANGLE'
        s.size=wh[0];s.size_y=wh[1]
        s.energy=power;s.color=rgb
        o=bpy.data.objects.new(label,s)
        o.location=(w*.5+pos[0],pos[1]-h*.5,pos[2])
        o.rotation_euler=Vector([-n for n in pos]).to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(o)
    softbox((-191,224,265),(851,79),741000,(1.,.874,.709),'High window')
    softbox((298,-160,200),(322,181),269000,(.665,.789,1.),'Lower glass')
    softbox((0,31,327),(917,134),162000,(1.,.918,.821),'Ceiling bounce')
    softbox((-307,-56,57),(111,273),117000,(.967,.708,.411),'Rim')

def draw(name,draft,quality,scale=None,*,build=None,dimensions=None):
    w,h=dimensions or DIMS[name]
    sink=ROOT/'.work'/name/'proof.png' if draft else ROOT/'art'/'instruments'/(name+'.png')
    sink.parent.mkdir(parents=True,exist_ok=True)
    scene_for(w,h,scale or (2 if draft else 3),6 if draft else quality,sink)
    tool=Machinist()
    (build or importlib.import_module(name).build)(tool)
    tool.mount(style(),not draft)
    bpy.ops.render.render(write_still=True)
    print("MODEL",name,sink)

if __name__=='__main__':
    arguments=sys.argv[sys.argv.index("--")+1:]
    for name in arguments:
        if name in DIMS:draw(name,'--draft' in arguments,40)

