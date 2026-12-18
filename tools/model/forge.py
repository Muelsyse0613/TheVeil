"""Small offline mesh workshop. Metres, right handed, Y up. No Python packages needed.
The secondary UV set stores a paint code (window, stone, earth, etc.) for the
seasonal material in Godot. Models still have vertex colours in any glTF viewer.
"""
import math, random, json, struct, array
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from math import pi, sin, cos, sqrt, atan2, hypot

OUT = Path(__file__).resolve().parents[2]/'art'/'models'
TAU = 2*pi
Y = (0,1,0)
X = (1,0,0)
Z = (0,0,1)
WOOD='694735'; IRON='303e43'; STEEL='536064'; BRASS='c39851'; BRICK='9d5543'
COPPER='507d73'; TRIM='ceb593'; TILE='465761'; GLASS='9fbdba'; INK='19262b'
BASALT='686761'; SLATE='41474a'; BROWN='784b31'; LIT='ffc06a'; WALL='b79a75'
# Paint codes
PLAIN=0; WINDOW=1; BEACON=2; GRASS=3; PINE=4; ROOF=5; BRASSWORK=6
MASONRY=7; TARMAC=8; METAL=9; LAMP=10; ICE=11; FIELD=12; MARK=13; LEAF=14; MORTAR=15
TIMBER=16; STONE=17; SLATES=18; GRAVEL=19; ROCK=20; BARK=21; PLASTER=22; ALLOY=23; PAINTED=24; ENAMEL=25; DARK_GLASS=26; SOIL=27; SHINGLE=28; IRONWORK=29

def add(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def scale(a,k): return (a[0]*k,a[1]*k,a[2]*k)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a): return scale(a,1/max(1e-9,sqrt(dot(a,a))))
def mix(a,b,k): return add(scale(a,1-k),scale(b,k))
@lru_cache(None)
def rgb(c):
    if isinstance(c,tuple): return c
    return tuple(((int(c[i:i+2],16)/255+0.055)/1.055)**2.4 for i in (0,2,4))
def tint(c,s): return scale(rgb(c),s)
def blend(c,d,k): return mix(rgb(c),rgb(d),k)

class Mesh:
    def __init__(self,name):
        self.name=name
        self.p=array.array('f'); self.n=array.array('f'); self.c=array.array('B')
        self.uv=array.array('f'); self.mat=array.array('f'); self.idx=array.array('I')
        self.o=(0,0,0); self.a=1; self.b=0; self.sz=1; self.motion_tag=0.0
        self.panes=[]
        self.cart_edges=[]
    def vec(self,p):
        x,y,z=p
        return self.a*x+self.b*z,y,-self.b*x+self.a*z
    def point(self,p): return add(self.o,scale(self.vec(p),self.sz))
    @contextmanager
    def at(self,x=0,y=0,z=0,rot=0,size=1):
        old=self.o,self.a,self.b,self.sz
        self.o=self.point((x,y,z))
        self.a,self.b=self.a*cos(rot)-self.b*sin(rot),self.b*cos(rot)+self.a*sin(rot)
        self.sz*=size
        yield self
        self.o,self.a,self.b,self.sz=old

    @contextmanager
    def motion(self,tag):
        prev=self.motion_tag
        self.motion_tag=tag
        try:yield self
        finally:self.motion_tag=prev

    def face(self,v,c,k=0,up=None,shades=None,variation=0):
        if variation==0:variation=self.motion_tag
        if k==WINDOW and variation==0:
            # Per-pane value; all triangles of the same window share one lighting state.
            center=tuple(sum(p[j] for p in v)/len(v) for j in range(3))
            variation=(.031*round(center[0]*2.1)+.529*round(center[1]*.9)+.271*round(center[2]*1.1))%1.0
        n=unit(cross(sub(v[1],v[0]),sub(v[2],v[0])))
        flip=up is not None and dot(n,up)<0
        if flip: n=scale(n,-1)
        if dot(n,n)<0.5: return
        # Each planar face gets metric UVs. Vertical axis follows the course of
        # bricks or the roof slope. Keep UV islands stable when placing instances.
        tangent=unit(cross(Y,n)) if abs(n[1])<.985 else X
        down=unit(cross(tangent,n))
        if k==GRASS or k==FIELD or k==SOIL: tangent,down=X,Z
        n=self.vec(n)
        if k==PLAIN and c in [WOOD,BROWN]:k=TIMBER
        if k==PLAIN and c in [IRON,STEEL,INK]:k=IRONWORK
        if k==PLAIN and c in [BASALT,TRIM,WALL]:k=PLASTER
        base=len(self.p)//3
        col=rgb(c)
        for i,p in enumerate(v):
            self.p.extend(self.point(p))
            self.n.extend(n)
            val=shades[i] if shades else 1.0
            self.c.extend([max(0,min(255,round(t*255*val))) for t in col]+[255])
            self.uv.extend((dot(p,tangent)*self.sz,dot(p,down)*self.sz))
            self.mat.extend((variation,k/32))
        if k in (WINDOW,DARK_GLASS):self.panes.append((base,len(v)))
        for j in range(2,len(v)):
            if flip:self.idx.extend((base,base+j,base+j-1))
            else:self.idx.extend((base,base+j-1,base+j))
    def cart_strip(self,v,col,k,segment):
        """One of seven strips on the existing cart roadway. Store distance
        across the road in UV2.x, clear of train movements (.98 and up).
        Geometric grade, material IDs and all surface pick tests are unchanged.
        """
        lines=(-1.,-.78,-.652,-.452,.452,.652,.78,1.)
        base=len(self.mat)
        self.face(v,col,k,Y)
        if base==len(self.mat):return
        if segment==0:self.cart_edges.append((v[0],v[3],v[1]))
        if segment==6:self.cart_edges.append((v[1],v[2],v[0]))
        a,b=lines[segment],lines[segment+1]
        for i,x in enumerate((a,b,b,a)):
            self.mat[base+2*i]=.48+.41*x

    def box(self,x,y,z,w,h,d,c,k=0,ao=0.91,bottom=True):
        self.prism((x,y,z),(w*.5,0,0),(0,h*.5,0),(0,0,d*.5),c,k,ao,bottom)
    def prism(self,o,x,y,z,c,k=0,ao=.88,bottom=True):
        rings=[]
        for side in (-1,1):
            v=add(o,scale(y,side))
            rings.append([add(v,add(scale(x,i),scale(z,j))) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))])
        p,q=rings
        self.face(q,c,k,y)
        if bottom:self.face(p,tint(c,.68),k,scale(y,-1))
        for i in range(4):
            j=(i+1)%4
            self.face([p[i],p[j],q[j],q[i]],c,k,sub(mix(p[i],q[j],.5),o),(ao,ao,1,1))
    def beam(self,a,b,w,c,k=0,d=None):
        v=sub(b,a)
        r=unit(cross(v,Y if abs(unit(v)[1])<.99 else X))
        t=unit(cross(r,v))
        self.prism(mix(a,b,.5),scale(r,w*.5),scale(v,.5),scale(t,(w if d is None else d)*.5),c,k)
    def rod(self,a,b,r,c,k=0,n=10,r2=None,caps=True,ao=.88):
        v=unit(sub(b,a))
        u=unit(cross(v,Y if abs(v[1])<.99 else Z))
        w=cross(v,u)
        if r2 is None:r2=r
        ring=[add(scale(u,cos(i*TAU/n)),scale(w,sin(i*TAU/n))) for i in range(n)]
        p=[add(a,scale(pt,r)) for pt in ring]
        q=[add(b,scale(pt,r2)) for pt in ring]
        for i in range(n):
            j=(i+1)%n
            self.face([p[i],p[j],q[j],q[i]],c,k,ring[i],(ao,ao,1,1))
        if caps:
            self.face(p,c,k,scale(v,-1))
            self.face(q,c,k,v)
    def cyl(self,x,y,z,r,h,c,k=0,n=12,r2=None,caps=True,ao=.84):
        self.rod((x,y,z),(x,y+h,z),r,c,k,n,r2,caps,ao)
    def lathe(self,x,y,z,profile,c,k=0,n=24,a=0,b=TAU):
        rings=[[(x+r*cos(a+(b-a)*i/n),y+h,z+r*sin(a+(b-a)*i/n)) for i in range(n+1)] for h,r in profile]
        for row,(low,high) in enumerate(zip(rings,rings[1:])):
            for i in range(n):
                theta=a+(b-a)*(i+.5)/n
                dh=profile[row+1][0]-profile[row][0]; dr=profile[row+1][1]-profile[row][1]
                self.face([low[i],low[i+1],high[i+1],high[i]],c,k,(dh*cos(theta),-dr,dh*sin(theta)))
    def shadow(self,x,y,z,w,d,strength=.55):
        # Soft baked contact area fades to zero in the shader.
        for i in range(12):
            a=i*TAU/12;b=(i+1)*TAU/12
            self.face([(x,y,z),(x+w*cos(a),y,z+d*sin(a)),(x+w*cos(b),y,z+d*sin(b))],'111617',MARK,Y,variation=strength)
    def roof(self,x,y,z,w,h,d,c=COPPER,hip=0,lip=.09,k=ROOF):
        for s in [-1,1]:
            p=[(x-w/2,y,z+s*d/2),(x+w/2,y,z+s*d/2),(x+w/2-hip,y+h,z),(x-w/2+hip,y+h,z)]
            self.face(p,c,k,Y,(.89,.89,1,1))
            self.box(x,y-lip*.5,z+s*d/2,w,lip,.09,tint(c,.68),METAL)
            side=[(x+s*w/2,y,z-d/2),(x+s*w/2,y,z+d/2),(x+s*(w/2-hip),y+h,z)]
            if hip>0:self.face(side,c,k,Y)
            else:self.face(side,tint(c,.64),PLAIN,(s,0,0))
        self.box(x,y+h,z,w-hip*2+.13,.09,.1,tint(c,1.23),METAL)

## Auto-smooth. Faces stay unwelded in the buffers, but coincident corners of one
## paint code share an averaged normal when their faces meet below the crease
## angle. Ground also blends its per-face colour jitter into soft gradients.
## Box corners (90 degrees) and roof pitches keep hard edges. Round lathes and
## cylinders of twelve or more sides read as curved surfaces.
CREASE={GRASS:58,FIELD:58,SOIL:58,ROCK:46,STONE:24,BARK:50}
# Foliage cards carry hand-set canopy normals from botany.py.
KEEP={LEAF,PINE}
CREASE_DEFAULT=31
SOFT_COLOUR={GRASS,FIELD,SOIL,ROCK}

def smooth(m):
    count=len(m.p)//3
    if count==0 or getattr(m,'flat',False):return
    p,n,c,mat=m.p,m.n,m.c,m.mat
    groups={}
    for i in range(count):
        k=int(round(mat[2*i+1]*32))
        key=(round(p[3*i]*2000),round(p[3*i+1]*2000),round(p[3*i+2]*2000),k)
        groups.setdefault(key,[]).append(i)
    out=array.array('f',n)
    for key,members in groups.items():
        if len(members)<2 or key[3] in KEEP:continue
        limit=cos(math.radians(CREASE.get(key[3],CREASE_DEFAULT)))
        normals=[(n[3*i],n[3*i+1],n[3*i+2]) for i in members]
        for a,i in enumerate(members):
            na=normals[a]
            sx=sy=sz=0.
            for nb in normals:
                if na[0]*nb[0]+na[1]*nb[1]+na[2]*nb[2]>=limit:
                    sx+=nb[0];sy+=nb[1];sz+=nb[2]
            length=sqrt(sx*sx+sy*sy+sz*sz)
            if length>1e-6:out[3*i:3*i+3]=array.array('f',(sx/length,sy/length,sz/length))
        if key[3] in SOFT_COLOUR:
            for ch in range(3):
                mean=round(sum(c[4*i+ch] for i in members)/len(members))
                for i in members:c[4*i+ch]=mean
    m.n=out

def panes(m):
    """Panes carry their own 0-1 coordinates (u right, v down) for the interior,
    curtains and glazing bead drawn by the paint shader. Arch fans and other
    non-rectangles get one interior point."""
    for base,n in getattr(m,'panes',[]):
        us=[m.uv[2*(base+i)] for i in range(n)];vs=[m.uv[2*(base+i)+1] for i in range(n)]
        if n==4 and max(us)-min(us)>1e-5 and max(vs)-min(vs)>1e-5:
            lo_u,hi_u,lo_v,hi_v=min(us),max(us),min(vs),max(vs)
            for i in range(n):
                m.uv[2*(base+i)]=(us[i]-lo_u)/(hi_u-lo_u)
                m.uv[2*(base+i)+1]=(vs[i]-lo_v)/(hi_v-lo_v)
        else:
            for i in range(n):m.uv[2*(base+i)]=.5;m.uv[2*(base+i)+1]=.35
    m.panes=[]

def glb(path,meshes):
    # The national chart is an engraved relief with its own shading rules.
    if path!='region_W':
        for m in meshes:
            smooth(m)
            panes(m)
    data=bytearray()
    g={'asset':{'version':'2.0','generator':'Tianmu / Forge'},'scene':0,'scenes':[{'nodes':[]}],
       'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'buffers':[]}
    def buf(a,n,kind):
        start=len(data)
        data.extend(a.tobytes())
        g['bufferViews'].append({'buffer':0,'byteLength':len(data)-start,'byteOffset':start})
        acc={'bufferView':len(g['bufferViews'])-1,'componentType':{'f':5126,'B':5121,'I':5125}[a.typecode],
             'count':len(a)//n,'type':'VEC'+str(n) if n>1 else 'SCALAR'}
        if a.typecode=='B':acc['normalized']=True
        if kind=='pos':
            acc['min']=[min(a[i::3]) for i in range(3)]
            acc['max']=[max(a[i::3]) for i in range(3)]
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    for m in meshes:
        if not m.idx: continue
        i=len(g['meshes'])
        g['nodes'].append({'name':m.name,'mesh':i})
        g['scenes'][0]['nodes'].append(i)
        prim={'attributes':{'POSITION':buf(m.p,3,'pos'),'NORMAL':buf(m.n,3,'norm'),
              'COLOR_0':buf(m.c,4,'color'),'TEXCOORD_0':buf(m.uv,2,'uv'),'TEXCOORD_1':buf(m.mat,2,'paint')},'indices':buf(m.idx,1,'idx')}
        g['meshes'].append({'primitives':[prim],'name':m.name})
    g['buffers'].append({'byteLength':len(data)})
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    out=OUT/(path+'.glb')
    out.write_bytes(struct.pack('<4sIIII',b'glTF',2,12+8+len(j)+8+len(data),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(path, len(g['nodes']), 'meshes', sum(len(m.idx)//3 for m in meshes),'triangles', len(data)//1024,'KiB')
