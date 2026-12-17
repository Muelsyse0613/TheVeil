"""Mirror Pass, the cut on the former northern mail route.

All dimensions in metres. The survey, plate recovery, river bridge and rockfall
are independent layers. The unchanging landscape and idle town can be inspected
without a running simulation. Nothing in this file awards a project or a trip.
"""
from bisect import bisect_right
from forge import *
from places import Place, sat, ramp
import railway as rail

# Same rail profile as Place.track, including both sleepers and rail heads.
LINE_Z=2.
TIE=1.56
TRACK_Y=TIE+.186
VIADUCT_X=-6.2
VIADUCT_Y=TIE-.045
WATER=-2.54
PORTAL=14.2
CUT=7.84
RIM=1.43
POST=(-18.06,1.728,-3.58)
EYE=(6.84,5.32,-10.65)
ANGLE=-.325
PATH_Z=11.5
FERRY=1.13
LIME='bfae90'
SAND='b29a78'
ASHLAR='79766b'
CINDER='474945'
RUBBLE='817b70'
BLOOD='8c4834'
HAZEL='86593d'
PINEWOOD='aa7948'
LOAM='785b3b'
CHAR='403632'
CLOUD='aaa99a'
CORD='565447'
OXIDE='874937'
JADE='4f7d70'
LACQUER='2c4d4a'
TARNISH='5b756b'
BRASS_RIM='ceaa66'
GOLD='e2bf72'
BRASS_OLD='9d783f'
SHADE='1e292a'
INK_BLUE='2b3b3f'
WARM='f5d399'
CANVAS='bca074'
FLAG='aa4229'
DARK='192224'
GLACIER='547879'

def _xz(x,z,a,dx,dz):
    return x+dx*cos(a)+dz*sin(a),z-dx*sin(a)+dz*cos(a)

def _polar(r,a,y=0):
    return (r*sin(a),y,r*cos(a))

def _channel(z):
    t=z-LINE_Z
    return VIADUCT_X+ramp(abs(t),1.6,14.2)*(3.26*sin(t*.158)+2.26*sin(t*.077)+.82*cos(t*.442))

PATH_X=_channel(PATH_Z)

def _route(x,z):
    """Squared distance to each reach is sampled once per terrain vertex."""
    best=1e8
    result=RIM
    width=1.
    for a,b,ux,uz,inv,delta_y,w in _ROAD:
        dx=x-a[0];dz=z-a[1]
        if abs(dx)>abs(ux)+3. or abs(dz)>abs(uz)+3.:continue
        t=sat((dx*ux+dz*uz)*inv)
        d=(dx-ux*t)**2+(dz-uz*t)**2
        if d<best:
            best=d
            result=a[2]+t*delta_y
            width=w
    return sqrt(best),result,width

def _mail_road():
    # The horse road crosses by an older and lower timber bridge in front of
    # the failed railway. These two alignments remain visibly independent.
    roads=[]
    def path(w,*nodes):
        for a,b in zip(nodes,nodes[1:]):
            ux=b[0]-a[0];uz=b[1]-a[1]
            roads.append((a,b,ux,uz,1/(ux*ux+uz*uz),b[2]-a[2],w))
    path(.91,(-65.,21.,6.),(-48.,19.,5.7),(-36.,14.,4.6),(-29.,10.6,3.02),
         (-24.,9.2,2.24),(-20.5,8.5,1.66),(-17.,8.6,RIM),
         (-13.1,10.3,1.32),(PATH_X-8.,PATH_Z,FERRY),(PATH_X-6.7,PATH_Z,FERRY))
    path(.88,(PATH_X+6.7,PATH_Z,FERRY),(PATH_X+8.1,PATH_Z,FERRY),
         (9.,11.7,1.39),(12.5,10.25,1.99),(16.,10.,2.73),(19.,11.2,3.88),
         (22.,14.1,5.1),(27.,16.,6.46),(35.,16.5,6.94),(55.,22.,7.53))
    path(.78,(-20.5,8.5,1.66),(-18.8,6.7,RIM),(-18.25,4.,RIM),
         (-18.25,2.,RIM),(-18.25,.21,RIM))
    path(.63,(11.9,10.54,1.92),(9.6,8.75,1.67),(6.5,7.3,1.54),
         (4.15,5.3,RIM),(3.61,3,RIM),(3.61,.2,RIM))
    return roads

_ROAD=_mail_road()

def _relief(x,z):
    # Multiple scales of folded rock. The rail shelf and two engineered
    # clearings are cut after the folds so no peak can enter a moving train.
    bend=sin(.177*x+.096*z)+.7*sin(.103*x-.18*z)+.36*cos(.59*x+.317*z)
    b=.38*sin(.64*x+.33*z)+.24*cos(.41*x-.64*z)+.14*cos(1.27*x+.22*z)+.073*sin(.81*x-1.31*z)
    r=hypot(x*.88,z)
    alpine=ramp(r,18,43)
    y=RIM+(.84*bend+b)*(.39+.61*ramp(abs(z-LINE_Z),2,10))
    y+=alpine*(6.8+2.74*bend+1.88*sin(z*.31))
    y+=ramp(-z,11,31)*(8.3+3.8*bend+3.3*sin(.48*x-.19*z))
    y+=ramp(z,14,37)*(3.81+2.3*bend)
    y+=ramp(-x,19,34)*ramp(-z,1,14)*(5.8+1.5*bend)
    # West-side buttress, eroded on two faces.
    y+=ramp(hypot(x+19,.78*(z+18)),10.2,3.1)*(7.74+1.3*bend+1.4*b)
    y+=ramp(hypot(x+29,z-5.2),6,1)*(2.83+b)
    y+=ramp(hypot(x+16,z-15),8.11,2.03)*(2.74+bend)
    # Eastern upland beneath the instrument terrace.
    dx=x-EYE[0]
    dz=z-EYE[2]
    d=hypot(dx,dz)
    y+=(EYE[1]-.35+.33*b-y)*ramp(d,10.76,4.72)
    y+=(EYE[1]-.21-y)*ramp(d,5.83,4.17)
    # Local stair coordinates. The last riser sits clear of the rail cut.
    u=dx*cos(ANGLE)-dz*sin(ANGLE)
    v=dz*cos(ANGLE)+dx*sin(ANGLE)
    if v>3.2:
        stair=RIM+(EYE[1]-RIM)*(1-sat((v-4.14)/6.33))-.19
        y=min(y,stair+6.1*ramp(abs(u),1.05,2.57)+ramp(v,11.,14.)*3.1)
    # A deep saddle behind the tunnel crown gives the bore a readable profile.
    mountain=ramp(x,10.09,23.94)*(10.19+2.13*bend+1.17*b)
    y+=mountain
    y+=ramp(hypot(x-15.4,.93*(z+6.4)),7.72,2.5)*(3.66+.66*bend)
    y+=ramp(hypot(x-12.86,z-10.2),7.93,1.8)*(1.76+b)
    dist,ry,w=_route(x,z)
    y+=(ry-y)*ramp(dist,w+2.08,w*.79)
    station=ramp(-x,10.63,13.21)*ramp(x,-31.22,-27.3)*ramp(z,-11.8,-7.)*ramp(z,9.1,4.37)
    y+=(RIM-y)*station
    # Old staging benches above the gorge. The three canvas shelters and the
    # portable crane use these level clearings only while teams are at work.
    y+=(5.06-y)*ramp(abs(x-1.17),3.46,1.86)*ramp(abs(z+9.54),2.73,1.56)
    y+=(RIM-y)*ramp(abs(x+14.512),2.83,1.96)*ramp(abs(z-5.48),3.02,2.2)
    y+=(RIM-y)*ramp(abs(x-6.68),4.81,3.35)*ramp(abs(z-5.22),3.32,2.41)
    # Running line and clearances. The eastern tunnel face is a deliberate
    # retaining cut hidden just behind the voussoirs of the portal.
    flat=ramp(abs(z-LINE_Z),4.73,1.52)
    if x>8.:flat=max(flat,ramp(abs(z-LINE_Z),5.69,2.78))
    if x<=PORTAL+.19:y+=(RIM-y)*flat
    else:
        crown=RIM+6.36+1.18*bend+.42*b
        y+=(max(y,crown)-y)*ramp(abs(z-LINE_Z),5.8,2.47)
        floor=RIM+sat((x-PORTAL-.19)/.81)*min(13.,max(6.17,y-RIM))
        y+=(floor-y)*flat
    if x>PORTAL+3.4:y=max(y,RIM+6.08*ramp(abs(z-LINE_Z),4.,1.63))
    # Variable-section gorge and dry rock shelves. Keep a continuous stream
    # even in winter; the water plane is supplied by the renderer.
    bank=abs(x-_channel(z))
    mouth=ramp(abs(z-LINE_Z),1.88,5.2)
    toe=2.69+(.76*sin(.69*z)-.29*cos(.47*x)+.26*b)*mouth
    lip=5.63+mouth*(.564*bend+.37*cos(.41*z)+.64*sin(z*.268)+.426*b)
    lip=min(lip,6.32)
    if bank<lip:
        y=WATER-.97+(y-WATER+.97)*ramp(bank,toe,lip)
    return y,dist,w

def _vertices():
    # A close survey around the four occupations, progressing to the distant
    # mountains without T junctions under a camera orbit.
    h=[i*.5 for i in range(57)]+list(range(29,44))+list(range(44,73,2))+list(range(76,101,4))
    return [-t for t in reversed(h[1:])]+h

class _Topography:
    def __init__(self):
        self.x=_vertices()
        self.z=_vertices()
        self.v=[[_relief(x,z) for x in self.x] for z in self.z]
    def sample(self,x,z):
        i=max(0,min(len(self.x)-2,bisect_right(self.x,x)-1))
        j=max(0,min(len(self.z)-2,bisect_right(self.z,z)-1))
        a=(x-self.x[i])/(self.x[i+1]-self.x[i])
        b=(z-self.z[j])/(self.z[j+1]-self.z[j])
        h00=self.v[j][i][0];h11=self.v[j+1][i+1][0]
        if b>=a:return h00*(1-b)+h11*a+self.v[j+1][i][0]*(b-a)
        return h00*(1-a)+h11*b+self.v[j][i+1][0]*(a-b)
    def normal(self,i,j):
        i0=max(0,i-1);i1=min(len(self.x)-1,i+1)
        j0=max(0,j-1);j1=min(len(self.z)-1,j+1)
        dx=(self.v[j][i1][0]-self.v[j][i0][0])/(self.x[i1]-self.x[i0])
        dz=(self.v[j1][i][0]-self.v[j0][i][0])/(self.z[j1]-self.z[j0])
        return unit((-dx,1,-dz))
    def build(self,m):
        # Continuous vertex normals on the meadows, sharper sedimentary bands
        # on the cliffs. UVs stay metric through every change in sampling rate.
        nx=len(self.x);nz=len(self.z)
        normal=[[self.normal(i,j) for i in range(nx)] for j in range(nz)]
        tones=[]
        for j,z in enumerate(self.z):
            line=[]
            for i,x in enumerate(self.x):
                y,d,w=self.v[j][i]
                g=sat(.49+.25*sin(.62*x-.45*z)+.21*sin(1.73*z-.07*x)+.1*cos(.73*x))
                h=sat(.44+.33*cos(y*1.92+.29*z+.042*x)+.19*sin(1.07*x-.73*z))
                cliff=blend('585f5f','938879',h)
                soil=blend('5e6244','9b9461',g)
                soil=blend(soil,'393f2c',ramp(y,-.41,WATER)*.62)
                path=blend('6f5743','a48a61',g)
                grass=blend(soil,cliff,max(ramp(normal[j][i][1],.94,.57),ramp(y,-1.1,WATER)))
                grass=blend(grass,path,(1-ramp(d/w,.65,1.46))*.91)
                moor=.88+.14*g+.046*sin(z*3.5+x*4.2)
                line.append(tint(grass,moor))
            tones.append(line)
        for j in range(nz-1):
            for i in range(nx-1):
                # The retaining arch, vaulted bore and parapet close this cut.
                if 14<=self.x[i]<15.5 and 0<=self.z[j]<4:continue
                a=(i,j); b=(i,j+1); c=(i+1,j+1); e=(i+1,j)
                for coords in ((a,b,c),(a,c,e)):
                    tri=[(self.x[u],self.v[v][u][0],self.z[v]) for u,v in coords]
                    n=unit(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])))
                    mid=scale(add(add(tri[0],tri[1]),tri[2]),1/3)
                    x,y,z=mid
                    k=GRASS
                    if n[1]<.73 or y<WATER+.72:k=ROCK
                    elif sum(self.v[v][u][1]/self.v[v][u][2] for u,v in coords)<3.62:k=SOIL
                    m.face(tri,'ffffff',k,Y)
                    for l,(u,v) in enumerate(coords):
                        col=tones[v][u]
                        smooth=.2 if k==ROCK else .92
                        nn=unit(mix(n,normal[v][u],smooth))
                        for t in range(3):
                            m.n[-9+3*l+t]=nn[t]
                            m.c[-12+4*l+t]=max(0,min(255,round(255*col[t])))


# ---------------------------------------------------------------------------
# Kit used by the old post, the astronomers and the engineering camps.
def _course(m,r0,r1,bottom,top,c,k=STONE,n=28,a=0.,b=TAU):
    """Annular course with returns, metric UVs on the outside and the reveal."""
    for j in range(n):
        u=a+(b-a)*j/n
        v=a+(b-a)*(j+1)/n
        for r,s in [(r0,-1),(r1,1)]:
            if r>0:
                m.face([_polar(r,u,bottom),_polar(r,u,top),_polar(r,v,top),_polar(r,v,bottom)],
                       c if s>0 else tint(c,.69),k,_polar(s,(u+v)/2),(.78,1,1,.78))
        for y,s in [(bottom,-1),(top,1)]:
            vs=[_polar(r0,u,y),_polar(r1,u,y),_polar(r1,v,y)]
            if r0>0:vs.append(_polar(r0,v,y))
            m.face(vs,tint(c,1.08 if s>0 else .64),k,(0,s,0))
    if b-a<TAU-1e-5:
        for t,s in [(a,-1),(b,1)]:
            m.face([_polar(r0,t,bottom),_polar(r0,t,top),_polar(r1,t,top),_polar(r1,t,bottom)],
                   tint(c,.82),k,_polar(s,t+pi/2))

def _arch_stones(m,x,y,z,r,w,d,n,c=LIME,k=PLASTER):
    """Fan of independent voussoirs on the positive Z face of a masonry wall."""
    for i in range(n):
        a=(i+.019)*pi/n
        b=(i+.981)*pi/n
        key=abs(i-(n-1)*.5)<.3
        r1=r+w*(1.28 if key else 1.)
        depth=d*(1.3 if key else 1.)
        vv=[(x+cos(t)*rad,y+sin(t)*rad,z) for rad,t in ((r,a),(r1,a),(r1,b),(r,b))]
        back=[add(p,(0,0,-depth*.42)) for p in vv]
        front=[add(p,(0,0,depth*.58)) for p in vv]
        col=tint(c,1.17 if key else .84+.063*(i%4))
        m.face(front,col,k,Z)
        m.face(back,tint(col,.76),k,(0,0,-1))
        for j in range(4):
            m.face([back[j-1],back[j],front[j],front[j-1]],tint(col,.82),k)

def _vault(m,x,y,z0,z1,r,c,k,n=18):
    for j in range(n):
        a=j*pi/n;b=(j+1)*pi/n
        m.face([(x+r*cos(t),y+r*sin(t),z) for t,z in [(a,z0),(a,z1),(b,z1),(b,z0)]],
               c,k,(-cos((a+b)/2),-sin((a+b)/2),0))

def _wreath(m,x,y,z,r,petals=8):
    rail._disc(m,(x,y,z),Z,-.05,.016,r,SHADE,IRONWORK,16)
    rail._ring_xy(m,x,y,z+.029,r,.082*r,BRASS_RIM,BRASSWORK,18)
    rail._ring_xy(m,x,y,z+.047,r*.48,.048*r,BRASS_OLD,BRASSWORK,12)
    for j in range(petals):
        t=TAU*j/petals
        s=t+pi/petals
        a=(x+r*.74*cos(t),y+r*.74*sin(t),z+.054)
        m.beam((x,y,z+.054),a,r*.075,GOLD,BRASSWORK)
        m.beam(a,(x+r*.574*cos(s),y+r*.574*sin(s),z+.054),r*.065,BRASS_RIM,BRASSWORK)
    rail._disc(m,(x,y,z),Z,.06,.092,r*.205,GOLD,BRASSWORK,9)

def _case(m,x,y,z,rot=0,size=1,metal=False):
    with m.at(x,y,z,rot,size):
        m.box(0,.278,0,.856,.529,.548,HAZEL,TIMBER)
        for j in [-1,1]:
            m.box(.321*j,.281,0,.065,.591,.606,INK_BLUE if metal else PINEWOOD,IRONWORK if metal else TIMBER)
            m.box(0,.282,.286*j,.861,.048,.031,'80583d',TIMBER)
            if not metal:m.beam((-.307,.058,j*.297),(.307,.51,j*.297),.025,PINEWOOD,TIMBER,.064)
            m.box(.432*j,.302,0,.042,.077,.202,BRASS_OLD if metal else CHAR,IRONWORK)
        if metal:
            m.box(0,.373,.292,.154,.133,.047,GOLD,BRASSWORK)
            m.box(0,.376,.321,.057,.047,.014,SHADE,METAL)

def _barrel(m,x,y,z,s=1):
    with m.at(x,y,z,size=s):
        m.cyl(0,0,0,.246,.393,HAZEL,TIMBER,12,.311)
        m.cyl(0,.393,0,.311,.393,'92613c',TIMBER,12,.246)
        for y,r in [(.051,.276),(.201,.3),(.561,.31),(.709,.278)]:m.cyl(0,y,0,r,.047,INK_BLUE,IRONWORK,12)
        m.cyl(.084,.771,0,.042,.037,CHAR,TIMBER,8)

def _flag(m,x,y,z,h,c=FLAG):
    m.cyl(x,y,z,.037,h,CHAR,TIMBER,6,.024)
    m.cyl(x,y+h,z,.054,.09,GOLD,BRASSWORK,7,.028)
    for i in range(6):
        def q(j,k):return x+j*.163,y+h-.088-.52*k-.037*j+.069*sin(j*1.71),z+.119*sin(j*1.21+k*.31)
        for a,b,col in [(0,.45,c),(.45,.6,'ead5a8'),(.6,1,c)]:
            vs=[q(i,a),q(i+1,a),q(i+1,b),q(i,b)]
            m.face(vs,col,PAINTED)
            m.face(list(reversed(vs)),col,PAINTED)

def _ladder(m,a,b,w=.475,count=10):
    d=unit(sub(b,a))
    r=unit(cross(d,Y)) if abs(d[1])<.9999 else X
    for s in [-1,1]:
        t=scale(r,w*s*.5)
        m.beam(add(a,t),add(b,t),.055,PINEWOOD,TIMBER,.071)
    for i in range(1,count+1):
        q=mix(a,b,i/(count+1))
        m.beam(add(q,scale(r,-w*.5)),add(q,scale(r,w*.5)),.046,HAZEL,TIMBER)

def _staging(m,x,y,z,rot=0,run=3.6,h=3.7,bays=3,tiers=2):
    with m.at(x,y,z,rot):
        for j in range(bays+1):
            u=run*(j/bays-.5)
            for s in [-1,1]:
                m.box(u,.5*h,s*.403,.093,h,.088,HAZEL,TIMBER)
                m.box(u,.061,s*.403,.271,.103,.189,CHAR,TIMBER)
        for t in range(tiers):
            a=.125+t*(h-.846)/tiers
            b=.125+(t+1)*(h-.846)/tiers
            for j in range(bays):
                s=1 if (j+t)%2 else -1
                u=run*((j+.5)/bays-.5)
                width=run*.5/bays
                m.beam((u-width*s,a,.442),(u+width*s,b,.442),.057,HAZEL,TIMBER,.081)
                if j in [0,bays-1]:m.beam((u+width*s,a,.491),(u-width*s,b,.491),.043,PINEWOOD,TIMBER,.061)
            for j in range(bays+1):m.box(run*(j/bays-.5),b-.08,0,.081,.097,1.071,HAZEL,TIMBER)
            for j in range(4):m.box(0,b,(j-1.5)*.197,run+.21,.068,.19,tint(PINEWOOD,1-.062*j),TIMBER)
            for j in [-1,1]:m.box(0,b+.491,j*.438,run+.193,.067,.057,HAZEL,TIMBER)
        _ladder(m,(.11-run*.5,0,1.176),(.11-run*.5,h-.331,.484),.448,max(5,int(h*3.21)))
        _flag(m,run*.5,h-.36,.4,1.29)
        rail._lamp(m,-run*.5,h,.4,.7)

def _derrick():
    """A portable, guyed timber derrick. The lifting tackle reaches local +X."""
    m=Mesh('pass_derrick')
    for s in [-1,1]:
        m.box(0,.087,s*.539,2.63,.169,.174,HAZEL,TIMBER)
        for u in [-.79,.566]:
            m.box(u,.249,0,.151,.171,1.412,PINEWOOD,TIMBER)
        m.beam((-.252,.235,s*.572),(-.252,4.019,s*.088),.171,HAZEL,TIMBER)
        m.beam((-1.193,.153,s*.537),(-.252,3.652,.091*s),.126,CHAR,TIMBER)
        m.beam((-.251,.483,s*.414),(2.982,3.413,s*.06),.119,PINEWOOD,TIMBER,.151)
        rail._cable(m,(-1.13,.223,s*.541),(-.252,4.11,s*.068),.021,.019)
        rail._cable(m,(-.252,4.11,s*.068),(2.948,3.438,s*.045),.091,.018)
        m.box(-.247,.539,s*.493,.423,.242,.094,INK_BLUE,IRONWORK)
    for i in range(6):
        t=(i+.45)/6
        m.box(-.252,.99+t*2.77,0,.071,.081,.89-.49*t,PINEWOOD,TIMBER)
    m.box(-.252,4.015,0,.244,.258,.471,CHAR,TIMBER)
    rail._disc(m,(2.917,3.407,0),Z,-.13,.13,.147,INK_BLUE,IRONWORK,12)
    rail._disc(m,(-.259,.931,0),Z,-.638,.638,.134,CORD,IRONWORK,12)
    for s in [-1,1]:
        rail._disc(m,(-.259,.931,0),Z,s*.422-.038,s*.422+.038,.206,BRASS_OLD,METAL,12)
        m.rod((2.871+s*.058,3.401,0),(2.88+s*.058,1.417,0),.017,CHAR,IRONWORK,6)
    rail._cable(m,(-.257,3.872,0),(2.912,3.37,0),.106,.016)
    m.box(2.88,1.413,0,.239,.24,.129,BRASS_OLD,METAL)
    rail._strip(m,[(2.88,1.355,0),(2.88,1.189,0),(2.81,1.15,0),
                    (2.788,1.071,0),(2.865,1.018,0),(2.944,1.058,0)],.027,SHADE,IRONWORK,6)
    _case(m,-.926,.337,0,size=.73,metal=True)
    _flag(m,-.24,3.993,0,1.15)
    return m

def _camp():
    m=Mesh('pass_camp')
    # Canvas field darkroom with a maker's red stripe and open fly.
    for s in [-1,1]:
        for j in range(5):
            u0=-1.255+.502*j
            vs=[(u0,1.714,.0),(u0+.502,1.714,.0),(u0+.502,.665,1.053*s),(u0,.665,1.053*s)]
            for offset in [0.,-.024]:
                m.face([add(v,(0,offset,0)) for v in vs],tint(CANVAS,.87+.04*j),PLASTER,Y if offset==0 else scale(Y,-1))
            m.beam((u0,.666,1.053*s),(u0,1.718,0),.023,CORD,TIMBER)
        m.box(0,.332,.985*s,2.423,.653,.032,'917555',PLASTER)
        m.box(0,.571,1.014*s,2.454,.096,.043,FLAG,PAINTED)
        for x in [-1.13,1.13]:
            m.beam((x,.673,1.022*s),(x,0,1.511*s),.017,CHAR,TIMBER)
            m.box(x,.069,1.508*s,.052,.192,.058,HAZEL,TIMBER)
        m.box(1.179*s,.876,0,.06,1.82,.064,PINEWOOD,TIMBER)
        m.face([(s*1.19,0,-.98),(s*1.19,0,.98),(s*1.19,.662,.98),
                (s*1.19,1.674,0),(s*1.19,.662,-.98)],'614f3c',PLASTER,(s,0,0))
        m.face([(s*1.201,0,-.472),(s*1.201,0,.472),(s*1.201,1.411,0)],SHADE,PLAIN,(s,0,0))
    m.box(0,1.706,0,2.653,.046,.057,HAZEL,TIMBER)
    _case(m,.446,0,1.482,.22,.852,True)
    _barrel(m,-.157,0,1.368,.78)
    rail._lamp(m,.431,.505,1.444,.68)
    return m


# ---------------------------------------------------------------------------
# The old plate camera. A gash runs across the rotunda, leaving one half of
# the copper cap, a crown ring and a few of the curved iron ribs. The engineers
# recover the plate and re-seat the tube; the lost masonry always stays lost.
def _dome(m):
    rng=random.Random(557)
    radius=2.945; spring=3.437
    def point(i,j,r=radius):
        angle=i*TAU/28
        elev=j*.159
        return _polar(r*cos(elev),angle,spring+r*sin(elev))
    heights=[0,0,1,1,2,4,6,8,9,9,9,9,6,5,7,9,9,9,9,9,8,7,2,1,0,0,0,0]
    ribs=[0,1,1,2,5,7,9,9,9,9,9,9,9,8,7,9,9,9,9,9,9,9,9,7,5,2,1,0]
    for i,height in enumerate(heights):
        for j in range(height):
            # A missing sheet reveals the battered frame from above.
            if (i,j) in [(7,3),(11,5),(16,7),(17,3),(20,5),(19,1)]:continue
            for side,r in [(1,radius),(-1,radius-.054)]:
                verts=[point(a,b,r) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                n=scale(sub(point(i+.5,j+.5),(0,spring,0)),side)
                color=blend('345652','5b8879',.22+.66*rng.random()) if side>0 else '3b4946'
                m.face(verts,tint(color,.69+.039*j),ROOF,n)
        for j in range(ribs[i]):
            m.beam(point(i,j,radius+.015),point(i,j+1,radius+.015),
                   .057 if i%4 else .086,BRASS_OLD if i in (6,22) else INK_BLUE,METAL,.073)
        if height<9 and height>0:
            a=point(i,height)
            b=point(i+1,height)
            c=add(mix(a,b,.56),(.103,.073,-.234))
            m.face([a,b,c],JADE,ROOF,Y)
            m.face([a,b,c],TARNISH,ROOF,scale(Y,-1))
        if i in (2,3,23,24):
            lo=point(i,ribs[i])
            hi=point(i,ribs[i]+.65)
            m.beam(lo,add(hi,(.11,.073,.18)),.047,BRASS_OLD,METAL)
    for j in [1.9,4.8,7.8]:
        for i in range(28):
            if ribs[i]>=j and ribs[(i+1)%28]>=j:
                m.beam(point(i,j,radius-.087),point(i+1,j,radius-.087),.054,CHAR,IRONWORK)
    with m.at(y=spring+radius*.989):
        _course(m,.325,.527,-.094,.092,INK_BLUE,METAL,22)
        _course(m,.344,.538,.073,.121,BRASS_RIM,BRASSWORK,22)

def _eye_building():
    m=Mesh('pass_observatory')
    rng=random.Random(781)
    _course(m,0.,3.266,-.279,.377,'817464',STONE,32)
    _course(m,0.,3.431,.318,.57,LIME,PLASTER,32)
    _course(m,.472,3.101,.573,.624,'887c66',TARMAC,36)
    # Old meridian and the four brass calibration circles in the observing floor.
    for i,r in enumerate([.982,1.21,1.765,2.257]):
        _course(m,r-.024,r,.624,.638,BRASS_OLD if i%2 else GOLD,BRASSWORK,32)
    for j in range(24):
        a=j*TAU/24
        r0=.93 if j%3==0 else 1.79
        m.beam(_polar(r0,a,.638),_polar(2.23,a,.638),.028,BRASS_OLD,BRASSWORK,.013)
    for j in range(14):
        angle=j*TAU/14
        da=pi/14
        a,b=angle-da,angle+da
        surviving=j not in [0,1,2,12,13]
        if surviving:
            _course(m,2.587,2.987,.59,3.13,tint('955944',.85+.124*(j%3)),MASONRY,3,a,b)
            _course(m,2.514,3.044,.592,.83,ASHLAR,STONE,3,a,b)
            _course(m,2.569,3.085,1.117,1.257,LIME,PLASTER,3,a,b)
            _course(m,2.524,3.09,2.984,3.108,'9f866a',STONE,3,a,b)
            _course(m,2.42,3.142,3.104,3.271,LIME,PLASTER,3,a,b)
            _course(m,2.385,3.21,3.268,3.334,JADE,ROOF,3,a,b)
            with m.at(rot=angle):
                for s in [-1,1]:
                    z=2.993 if s>0 else 2.561
                    m.box(0,1.766,z,.677,1.02,.059,INK_BLUE,DARK_GLASS)
                    m.rod((0,2.257,z-.03),(0,2.257,z+.03),.353,INK_BLUE,DARK_GLASS,12)
                    for dx in [-.346,.346]:
                        m.box(dx,1.756,z,.082,1.028,.129,SAND,PLASTER)
                    _arch_stones(m,0,2.257,z,.321,.092,.15,7,SAND)
                    for u in [-.139,.142]:
                        m.box(u,1.852,z+s*.039,.036,1.164,.049,INK_BLUE,METAL)
                    for y in [1.699,2.257]:m.box(0,y,z+s*.038,.663,.034,.039,INK_BLUE,METAL)
                    if j%3==0:
                        m.beam((-.242,1.338,z+s*.072),(.311,2.372,z+s*.072),.049,HAZEL,TIMBER,.096)
            with m.at(rot=b):
                m.box(0,1.833,2.969,.246,2.398,.229,'a3896b',STONE)
                for y,w,h in [(.832,.332,.146),(2.763,.297,.138),(2.957,.376,.154)]:
                    m.box(0,y,3.003,w,h,.263,LIME,PLASTER)
        elif j!=0:
            # Individual courses give the break a rough, stepped silhouette.
            for k in range(4):
                h=round((abs((j if j<7 else j-14)-.399+k*.207)**1.66)*1.21)+rng.randrange(2)
                for row in range(min(h,8)):
                    _course(m,2.61,2.977,.631+.193*row,.82+.193*row,
                            tint(BLOOD,.74+rng.random()*.5),MASONRY,1,
                            a+(k+.017)*da*.5,a+(k+.983)*da*.5)
    _course(m,2.61,3.104,3.298,3.456,INK_BLUE,IRONWORK,30,.978,TAU-.983)
    _course(m,2.59,3.129,3.374,3.45,BRASS_OLD,BRASSWORK,30,.978,TAU-.983)
    # Exposed drive pinions and battered entry piers.
    for s in [-1,1]:
        with m.at(rot=s*2.5*TAU/14):
            m.box(0,1.852,2.845,.374,2.446,.524,SAND,STONE)
            m.box(0,3.026,2.849,.543,.288,.683,LIME,PLASTER)
            for y in [.874,2.751,3.206]:
                m.box(0,y,2.86,.467,.11,.634,'85705a',STONE)
            rail._ring_xy(m,0,3.036,3.191,.193,.039,BRASS_OLD,BRASSWORK,12)
        for j in range(16):
            a=s*rng.uniform(.54,1.106)
            v=_polar(rng.uniform(2.168,3.17),a,.661)
            with m.at(*v,rng.uniform(0,pi)):
                m.box(0,.048,0,rng.uniform(.16,.343),rng.uniform(.097,.217),.158,
                      tint(BLOOD if j%4 else SAND,rng.uniform(.66,1.08)),MASONRY)
    for i in range(4):
        m.box(0,.567-.14*i,3.081+.25*i,1.58+.065*i,.139,.36,LIME,STONE)
    _dome(m)
    return m

def _camera(m,upright):
    m.cyl(0,.574,0,.629,.183,'5b594f',STONE,20)
    for y,h,r,r1,c in [(.751,.122,.516,.515,SHADE),(.868,.073,.469,.457,BRASS_OLD),
                        (.941,.514,.397,.304,INK_BLUE),(1.453,.112,.431,.431,BRASS_OLD),
                        (1.51,.156,.372,.376,SHADE)]:
        m.cyl(0,y,0,r,h,c,METAL,16,r1)
    with m.at(y=1.664,rot=-.49):
        for s in [-1,1]:
            m.beam((s*.249,0,0),(s*.425,.693,0),.157,INK_BLUE,METAL,.139)
            m.beam((s*.236,.051,.07),(s*.433,.647,.07),.051,BRASS_OLD,BRASSWORK)
            rail._disc(m,(s*.414,.676,0),X,-.103,.103,.268,BRASS_OLD,BRASSWORK,16,.025)
            rail._disc(m,(s*.525,.676,0),X,-.032,.032,.144,INK_BLUE,METAL,16)
        rail._disc(m,(0,.677,0),X,-.416,.416,.096,SHADE,IRONWORK,14)
        elev=.626 if upright else -.094
        origin=(0,.68,0)
        def point(t,l=0,u=0):return add(origin,(l,t*sin(elev)+u*cos(elev),t*cos(elev)-u*sin(elev)))
        col=BRASS_RIM if upright else '907047'
        for a,b,r,r1,c,k in [(-1.486,-.953,.239,.246,INK_BLUE,IRONWORK),(-.944,1.06,.244,.294,col,BRASSWORK),
                              (1.036,1.532,.303,.354,LACQUER,ENAMEL),(1.481,1.714,.383,.383,INK_BLUE,METAL),
                              (1.694,1.76,.403,.396,col,BRASSWORK),(1.76,1.779,.325,.307,GLACIER,ICE if upright else DARK_GLASS)]:
            m.rod(point(a),point(b),r,c,k,20,r1)
        for t,r in [(-1.313,.264),(-.977,.287),(-.421,.305),(.319,.327),(1.009,.334),(1.491,.379)]:
            m.rod(point(t-.048),point(t+.048),r,GOLD if upright else BRASS_OLD,BRASSWORK,18)
        for s in [-1,1]:
            m.rod(point(-1.01,.194*s,.366),point(.409,.194*s,.366),.046,INK_BLUE,METAL,8)
            for t in [-.837,.286]:m.beam(point(t,.191*s,.361),point(t,.129*s,.163),.049,BRASS_OLD,METAL)
        m.prism(point(-1.48),(.347,0,0),(0,.356*cos(elev),-.356*sin(elev)),(0,.109*sin(elev),.109*cos(elev)),CHAR,TIMBER)
        if upright:
            m.rod(point(-1.639),point(-1.572),.208,GLACIER,ICE,12)
        else:
            m.beam(point(.253,.028,.339),point(.859,.055,.439),.664,LOAM,PLASTER,.078)
            m.rod(point(1.781),point(1.824),.314,CHAR,TIMBER,12)
    for s in (-1,1):m.box(.336*s,1.16,.057,.071,.49,.085,BRASS_OLD,BRASSWORK)

def _plates(stage):
    m=Mesh('pass_plate_'+stage)
    _camera(m,stage=='found')
    if stage!='found':
        _case(m,1.556,.645,.839,-.23,.984,True)
        _case(m,-1.383,.644,1.09,.64,.821)
        _barrel(m,-1.979,.649,.377,.88)
        for j in range(4):
            with m.at(-.431+j*.193,.639,1.928,.49+j*.054):
                m.box(0,.02+.029*j,0,.147,.062,1.109,tint(HAZEL,.61+.11*j),TIMBER)
    if stage=='lifting':
        _staging(m,-2.96,.014,.5,-1.19,2.834,3.717,2)
        _ladder(m,(1.069,.649,1.856),(2.542,3.295,1.364))
        _flag(m,1.644,.636,1.375,2.408)
    elif stage=='found':
        # Clean objective, inventoried negative carriers and practical lamps.
        _case(m,1.76,.646,1.232,-.29,.91,True)
        with m.at(1.69,1.174,1.236,-.29):
            for i in range(4):
                m.box(.099*i-.197,.158,0,.052,.299,.354,BRASS_OLD,BRASSWORK)
                m.box(.099*i-.196,.171,0,.061,.239,.291,GLACIER,ICE)
        rail._lamp(m,-1.276,.646,1.087,.886)
        rail._lamp(m,1.524,.639,-.198,.973)
        _flag(m,-2.296,.531,1.512,3.134,LACQUER)
    return m


# ---------------------------------------------------------------------------
# Alpine sorting office and signal loft on the western platform.
def _window(m,x,y,z,w,h,arched=False,light=False,boarded=False):
    with m.at(x,y,z):
        glass=WINDOW if light else DARK_GLASS
        if arched:
            m.rod((0,h,-.028),(0,h,.026),w*.497,GLACIER,glass,16)
            _arch_stones(m,0,h,.035,w*.5,.098,.131,7)
        m.box(0,h*.5,.014,w,h,.065,WARM,glass)
        for s in [-1,1]:
            m.box(s*(w*.5+.043),h*.5,.046,.091,h+.041,.132,SAND,PLASTER)
            if arched:m.box(s*(w*.5+.035),h,.06,.141,.084,.157,LIME,PLASTER)
        m.box(0,-.041,.061,w+.303,.095,.197,LIME,PLASTER)
        if not arched:m.box(0,h+.04,.074,w+.281,.093,.162,LIME,PLASTER)
        m.box(0,h*.5,.058,.044,h,.04,INK_BLUE,ENAMEL)
        for t in [-.017,.61,1.]:m.box(0,h*t,.06,w,.044,.051,INK_BLUE,ENAMEL)
        if arched:
            for j in [1,2,3]:
                a=j*pi/4
                m.beam((0,h,.064),(.483*w*cos(a),h+.483*w*sin(a),.064),.034,INK_BLUE,ENAMEL)
        if boarded:
            for t in [0,1]:
                m.beam((-.5*w-.096,.244+h*.521*t,.142),
                       (.5*w+.094,.583+h*.178*t,.137),.053,HAZEL,TIMBER,.153)

def _timber_gable(m,x,y,z,w,h,reach):
    with m.at(x,y,z):
        k=TIMBER
        m.face([(-w*.5,0,0),(w*.5,0,0),(0,h,0)],'937054',k,Z)
        for i in range(13):
            a=(i-6)/7.
            height=h*(1-abs(a))
            m.box(a*w*.5,height*.5,.019,w/14.8,height,.042,
                  tint('89603c',.77+(i%4)*.109),TIMBER)
        for s in [-1,1]:
            m.beam((s*(w*.5+.19),-.06,.101),(0,h+.079,.101),.119,CHAR,TIMBER,.143)
            m.beam((s*(w*.5+.15),.068,.172),(0,h+.188,.172),.037,SAND,PAINTED,.046)
            m.beam((s*w*.355,.045,.063),(0,h*.47,.063),.081,CHAR,TIMBER,.103)
        for j in [-1,0,1]:
            u=w*.21*j
            high=h*(1-abs(.42*j))
            m.box(u,high*.5,.067,.101,high,.089,CHAR,TIMBER)
            m.box(u,-.021,.085,.161,.162,.128,SAND,TIMBER)
        m.box(0,.008,.066,w+.164,.103,.114,CHAR,TIMBER)
        m.box(0,.437*h,.085,w*.546,.088,.101,CHAR,TIMBER)
        if reach:
            m.cyl(0,h+.091,.11,.067,.417,BRASS_OLD,BRASSWORK,8,.016)
            m.rod((0,h-.056,.022),(0,h-.056,.177),.118,SAND,PLASTER,12)

def _main_post():
    m=Mesh('pass_dispatch')
    # The lower floor is brick, the upper storey an old timber-frame loft.
    m.box(-.139,.866,-.173,6.743,1.732,3.337,'955942',MASONRY)
    m.box(-.139,2.632,-.173,6.723,1.73,3.299,'b59a73',PLASTER)
    for y,h,w,d,c,k in [(.061,.217,6.91,3.51,ASHLAR,STONE),(.284,.117,6.856,3.436,SAND,PLASTER),
                         (1.735,.178,6.878,3.429,'6b4934',TIMBER),(1.898,.081,6.884,3.43,LIME,PLASTER),
                         (3.379,.155,6.953,3.468,CHAR,TIMBER)]:
        m.box(-.139,y,-.173,w,h,d,c,k)
    # Vertical half-timber framing with chevron infill and stone corner blocks.
    for side in [-1,1]:
        z=-.173+1.678*side
        for j in range(7):
            x=-3.429+1.097*j
            m.box(x,2.629,z,.114,1.427,.112,CHAR,TIMBER)
            if j in [0,6]:
                for u in range(6):m.box(x,.421+.223*u,z,.245,.201,.165,tint(SAND,.81+.12*(u%3)),STONE)
            if j<6 and j%2==0:
                for s in [-1,1]:
                    m.beam((x+.552,2.46,z),(x+.552+s*.509,3.306,z),.069,'654832',TIMBER,.084)
                    m.beam((x+.552,2.533,z),(x+.552+s*.509,1.959,z),.069,CHAR,TIMBER,.084)
            elif j<6:
                with m.at(x+.553,2.105,z,0 if side>0 else pi):
                    _window(m,0,0,.054,.557,.913)
        for x in [-2.461,.522,2.243]:
            if side>0 and x>1:continue
            with m.at(x,.411,z,0 if side>0 else pi):_window(m,0,0,.035,.707,.807,True)
        if side<0:
            with m.at(-1.104,.387,z,pi):_window(m,0,0,.036,.685,.812,True)
        with m.at(-.139+3.379*side,0,-.173,side*pi/2):
            _timber_gable(m,0,3.433,.007,3.524,1.847,True)
            for x in [-1.574,0,1.574]:m.box(x,2.623,.056,.107,1.452,.107,CHAR,TIMBER)
            for x in [-.785,.785]:
                _window(m,x,.416,.014,.661,.828,True)
                _window(m,x,2.111,.017,.615,.926)
            for u in [-1,1]:
                for i in range(6):m.box(1.574*u,.431+i*.218,.062,.234,.19,.143,SAND,PLASTER)
            _wreath(m,0,4.11,.136,.281)
    # Pine freight door and sliding iron hanger.
    m.box(-1.073,.869,1.542,1.493,1.721,.112,CHAR,TIMBER)
    for i in range(9):
        m.box(-1.652+.146*i,.817,1.614,.139,1.574,.067,tint(HAZEL,.74+.09*(i%5)),TIMBER)
    for s in [-1,1]:
        m.box(-1.074+.666*s,.861,1.657,.102,1.636,.119,CHAR,TIMBER)
        m.beam((-1.074+.647*s,.149,1.682),(-1.074,1.495,1.682),.054,'ab7952',TIMBER,.102)
        for y in [.225,1.387]:m.box(-1.074+.506*s,y,1.704,.369,.059,.034,INK_BLUE,IRONWORK)
        m.box(-1.074+.098*s,.746,1.707,.067,.169,.049,BRASS_OLD,BRASSWORK)
    m.box(-1.074,1.683,1.686,1.682,.116,.114,SAND,PLASTER)
    # Gable, shingle verge, dormers and a pair of smoke pots.
    for s in [-1,1]:
        m.beam((-.139,3.408,-.173+1.98*s),(-.139,5.278,-.173),7.358,'435259',SLATES,.086)
        m.box(-.139,3.393,-.173+s*1.976,7.411,.094,.104,JADE,ROOF)
        m.box(-.139,3.223,-.173+s*1.731,7.296,.136,.143,CHAR,TIMBER)
        with m.at(-.139+3.699*s,0,-.173,s*pi/2):
            for d in [-1,1]:
                m.beam((0,5.323,0),(d*2.052,3.384,0),.119,CHAR,TIMBER,.14)
                m.beam((0,5.366,.04),(d*2.052,3.428,.04),.087,JADE,ROOF,.047)
            # Triangular brackets below the eave.
            for u in [-1,1]:
                m.beam((u*1.53,2.842,-.218),(u*1.997,3.351,-.043),.106,CHAR,TIMBER)
    for x in [-2.36,-.31]:
        with m.at(x,3.813,1.377):
            m.box(0,.291,-.383,.791,.596,.837,'92734b',TIMBER)
            m.roof(0,.561,-.424,1.219,.436,1.068,TARNISH,0,.067)
            _window(m,0,.078,.056,.536,.412)
            _timber_gable(m,0,.565,.125,1.076,.446,False)
    m.box(-.138,5.312,-.173,7.443,.119,.173,TARNISH,ROOF)
    m.box(-2.738,4.837,-.638,.536,2.144,.643,'814235',MASONRY)
    for y in [5.262,5.499,5.858]:m.box(-2.738,y,-.638,.667,.131,.747,SAND,PLASTER)
    for s in [-1,1]:
        m.cyl(-2.738,5.899,-.638+.163*s,.136,.387,'653927',MASONRY,9,.119)
        m.cyl(-2.738,6.227,-.638+.163*s,.167,.096,'8b4e3b',MASONRY,9)
        m.cyl(-2.738,6.319,-.638+.163*s,.107,.011,SHADE,PLAIN,9)
    # Cast iron canopy over the luggage counter.
    for j in range(4):
        x=-3.182+1.319*j
        m.cyl(x,.03,3.084,.068,2.091,INK_BLUE,IRONWORK,8)
        m.cyl(x,.025,3.084,.132,.172,INK_BLUE,IRONWORK,8,.113)
        m.cyl(x,.195,3.084,.102,.243,JADE,ENAMEL,8,.081)
        m.cyl(x,1.938,3.084,.096,.153,JADE,ENAMEL,8,.145)
        for s in [-1,1]:
            m.beam((x,1.584,3.084),(x+s*.374,2.064,3.084),.051,INK_BLUE,IRONWORK)
            rail._ring_xy(m,x+s*.124,1.942,3.094,.093,.023,BRASS_OLD,BRASSWORK,10)
    m.box(-1.157,2.087,3.079,5.28,.083,.124,CHAR,TIMBER)
    m.beam((-1.153,2.414,1.471),(-1.153,2.093,3.484),5.193,JADE,ROOF,.077)
    for j in range(12):
        x=-3.718+.463*j
        m.beam((x,2.471,1.485),(x,2.154,3.479),.033,'769283',METAL,.037)
    m.box(-1.153,2.054,3.465,5.264,.131,.093,INK_BLUE,METAL)
    for i in range(15):m.box(-3.561+i*.348,1.951,3.417,.067,.139,.072,SAND,TIMBER)
    # The projecting relay tower carries the relay clocks and cable gantry.
    with m.at(2.065,0,1.273):
        m.box(0,1.979,0,2.12,3.974,2.164,'965643',MASONRY)
        for y,w,h,c in [(.119,2.334,.268,ASHLAR),(.419,2.287,.126,SAND),
                         (2.271,2.384,.131,LIME),(3.777,2.296,.201,LIME),
                         (3.966,2.557,.168,CHAR),(5.117,2.579,.189,CHAR)]:
            m.box(0,y,0,w,h,w,c,STONE if c!=CHAR else TIMBER)
        for i in range(4):
            with m.at(rot=i*pi/2):
                if i==0:
                    m.box(0,.884,1.119,1.069,1.868,.114,INK_BLUE,TIMBER)
                    for s in [-1,1]:m.box(.536*s,.86,1.165,.13,1.736,.146,SAND,PLASTER)
                    _arch_stones(m,0,1.642,1.142,.491,.154,.169,9)
                    m.rod((0,1.648,1.076),(0,1.648,1.153),.483,SHADE,DARK_GLASS,14)
                    for s in [-1,1]:
                        for y in [.493,1.178]:m.box(s*.214,y,1.202,.324,.491,.061,'526756',ENAMEL)
                    m.box(.352,.839,1.252,.063,.163,.061,BRASS_RIM,BRASSWORK)
                elif i!=2:_window(m,0,.649,1.086,.668,.886,True)
                if i==0:_wreath(m,0,3.019,1.14,.561,12)
                for j in range(8):
                    m.box(.987,.543+j*.419,1.055,.237,.337,.173,'b49974',STONE)
                m.box(0,4.509,1.113,2.263,.996,.147,GLACIER,DARK_GLASS)
                for j in range(5):
                    u=-1.156+.577*j
                    m.box(u,4.541,1.223,.127 if j in [0,4] else .059,1.013,.127,CHAR,TIMBER)
                    m.box(u,4.897,1.229,.116,.097,.146,SAND,PLASTER)
                for y in [4.119,4.804,5.04]:m.box(0,y,1.219,2.491,.061,.071,'58432e',TIMBER)
                for s in [-1,1]:
                    m.beam((.849*s,3.42,1.119),(1.194*s,3.927,1.221),.084,CHAR,TIMBER)
                    m.beam((.843*s,4.758,1.25),(1.257*s,5.108,1.254),.079,CHAR,TIMBER)
        for i in range(4):
            with m.at(rot=i*pi/2):
                m.face([(-1.446,5.133,1.446),(1.446,5.133,1.446),
                        (.918,5.652,.918),(-.918,5.652,.918)],'396860',ROOF,Y)
                m.face([(-.918,5.652,.918),(.918,5.652,.918),
                        (.142,6.769,.142),(-.142,6.769,.142)],'355e59',ROOF,Y)
                for j in range(6):
                    t=-1+j/3
                    m.beam((t*1.441,5.163,1.441),(t*.918,5.68,.918),.041,TARNISH,METAL)
                    m.beam((t*.918,5.68,.918),(t*.142,6.782,.142),.041,TARNISH,METAL)
                m.box(0,5.142,1.447,2.937,.094,.064,TARNISH,ENAMEL)
        m.box(0,6.794,0,.354,.133,.354,BRASS_OLD,METAL)
        m.cyl(0,6.851,0,.161,.142,BRASS_RIM,BRASSWORK,8,.086)
        m.cyl(0,6.981,0,.057,.439,CHAR,IRONWORK,8,.034)
    return m

def _post_state(stage):
    m=Mesh('pass_post_'+stage)
    if stage=='clear':
        with m.at(2.065,0,1.273):
            for i in range(4):
                with m.at(rot=i*pi/2):
                    for j in range(4):m.box(-.86+.575*j,4.541,1.196,.495,.941,.017,WARM,WINDOW)
            _flag(m,0,7.157,0,.911)
            for s in [-1,1]:
                rail._lamp(m,.803*s,1.249,1.374,.8)
                m.box(.803*s,1.206,1.244,.175,.099,.387,CHAR,METAL)
        _case(m,-2.744,.025,2.586,size=.866,metal=True)
        _barrel(m,-2.144,0,2.49,.828)
        rail._lamp(m,-2.774,.528,2.615,.69)
        # A box for telegrams and a lamp on the repaired platform.
        m.box(2.996,.629,3.052,.398,1.143,.424,'9d4329',ENAMEL)
        m.box(2.996,1.236,3.052,.477,.089,.514,CHAR,METAL)
        m.box(2.996,.956,3.273,.289,.086,.024,SHADE,PLAIN)
        m.box(2.996,.701,3.279,.217,.191,.023,LIME,PLASTER)
    else:
        for x,y,z,w in [(-2.458,.548,1.703,.92),(.528,.452,1.703,.918),
                        (2.064,.769,2.542,1.273),(2.064,4.262,2.591,1.731)]:
            for i in [-1,1]:
                m.beam((x-w*.5,y+.171*i,z),(x+w*.5,y-.091*i+.19,z+i*.023),.076,HAZEL,TIMBER,.158)
        for i in range(3):
            with m.at(-2.644+.161*i,.094+i*.034,2.543,.8+i*.119):
                m.box(0,0,0,.252,.071,1.131,CHAR,TIMBER)
        if stage=='repair':
            _staging(m,2.099,.012,3.045,0,2.553,5.276,2,3)
            _ladder(m,(-2.08,.02,4.056),(-1.976,2.269,3.374),.479,7)
            _case(m,.141,.02,2.679,.17,.86,True)
            rail._lamp(m,.153,.54,2.674,.68)
        else:
            m.beam((1.23,6.125,2.496),(2.069,7.34,1.269),.053,CHAR,TIMBER)
            rail._cable(m,(1.23,6.125,2.496),(-.232,3.783,1.795),.863,.019)
    return m


# ---------------------------------------------------------------------------
# North bore, brick-lined with quoins and a rock-catching parapet.
def _mouth():
    m=Mesh('pass_portal')
    r=1.585; spring=2.021
    for s in [-1,1]:
        m.box(s*(3.15+r)*.5,.927,-.71,3.15-r,2.201,1.689,'9b624b',MASONRY)
        m.box(s*(3.15+r)*.5,3.24,-.71,3.15-r,2.443,1.689,'9e5c41',MASONRY)
        m.box(s*1.693,.891,-2.91,.234,2.277,6.011,'51443b',STONE)
        m.box(s*2.734,2.127,.062,.732,4.476,.743,'855038',MASONRY)
        for j in range(10):
            y=.329+j*.386
            m.box(s*(2.983-.058*(j%2)),y,.296,.301+.116*(j%2),.351,.36,
                  tint('afa181',.83+.071*(j%4)),STONE)
            m.box(s*2.469,y,.324,.242,.338,.285,SAND,STONE)
        for y,w,h,c in [(.082,1.043,.339,'6d655b'),(.342,.95,.123,ASHLAR),
                        (3.937,.923,.124,LIME),(4.193,.884,.389,ASHLAR),
                        (4.449,1.055,.143,LIME),(4.606,.971,.171,'897d6b')]:
            m.box(s*2.737,y,.132,w,h,w,c,STONE)
        for i in range(5):
            m.box(s*1.794,.21+.399*i,.213,.411,.379,.343,tint(SAND,1-.093*(i%3)),PLASTER)
        for y,w,h,c in [(.251,.491,.271,ASHLAR),(.601,.473,.117,LIME),
                        (1.927,.493,.134,ASHLAR),(2.062,.535,.096,LIME)]:
            m.box(s*1.816,y,.196,w,h,.461,c,STONE)
        # Abutments with splayed ends, weather caps and battered side wall.
        with m.at(2.778*s,0,.269,s*.442):
            m.box(0,.716,1.379,.651,1.754,2.792,ASHLAR,STONE)
            m.box(0,1.618,1.379,.734,.147,2.89,LIME,PLASTER)
            for u in range(4):
                m.box(0,1.809+u*.364,1.09-u*.307,.618,.368,2.176-.616*u,'92816a',STONE)
                m.box(0,1.977+u*.364,1.836-u*.614,.718,.119,.722,LIME,PLASTER)
            for u in [1.39,2.584]:
                m.box(.143*s,.859,u,.688,1.996,.491,'8f7960',STONE)
                m.box(.143*s,1.896,u,.793,.144,.55,LIME,PLASTER)
    # The fan-shaped front face leaves the bore entirely open.
    for j in range(22):
        a=j*pi/22;b=(j+1)*pi/22
        xa=r*cos(a);xb=r*cos(b)
        ya=spring+r*sin(a);yb=spring+r*sin(b)
        m.face([(xa,ya,.133),(xb,yb,.133),(xb,4.459,.133),(xa,4.459,.133)],
               tint('97583e',.93+.021*(j%5)),MASONRY,Z)
    _vault(m,0,spring,-6.51,.142,r,'433d3a',MASONRY,22)
    _arch_stones(m,0,spring,.208,r,.397,.307,21,'bba88c',STONE)
    _arch_stones(m,0,spring,.153,r+.426,.118,.173,27,ASHLAR,PLASTER)
    for z in [-.32,-1.43,-2.72,-4.08,-5.421]:
        _vault(m,0,spring,z-.062,z+.062,r-.086,INK_BLUE,IRONWORK,16)
        for s in [-1,1]:m.box(s*(r-.024),1.008,z,.114,2.035,.127,INK_BLUE,IRONWORK)
    # Dark throat set well behind the opening. Above it a second wall retains
    # the embankment where the surface joins the portal.
    m.box(0,1.934,-6.521,3.421,4.002,.041,'0b1215',PLAIN)
    m.box(0,4.293,-.749,6.086,.374,1.769,'9b624b',MASONRY)
    m.box(0,5.063,-1.039,5.953,1.48,1.239,'686659',STONE)
    m.box(0,5.907,-1.223,6.213,.268,1.133,'877966',STONE)
    m.box(0,4.538,-.253,5.394,.153,1.433,LIME,PLASTER)
    m.box(0,4.724,-.319,5.472,.239,1.207,'844c38',MASONRY)
    m.box(0,4.879,-.292,5.623,.124,1.301,LIME,PLASTER)
    for i in range(13):
        m.box((i-6)*.397,4.344,.166,.192,.207,.229,LIME,PLASTER)
        m.box((i-6)*.397,5.175,.076,.057,.557,.063,INK_BLUE,METAL)
    for y in [5.161,5.422]:m.box(0,y,.079,4.852,.053,.059,INK_BLUE,METAL)
    m.box(0,4.578,.298,1.328,.629,.273,'776350',STONE)
    m.box(0,4.631,.461,1.181,.562,.081,INK_BLUE,ENAMEL)
    _wreath(m,0,4.629,.523,.232)
    for s in [-1,1]:
        for y in [4.543,4.694]:m.box(s*.393,y,.514,.222,.037,.036,BRASS_RIM,BRASSWORK)
    return m

def _slide(stage):
    m=Mesh('pass_bore_'+stage)
    # Local origin is CUT, at the beginning of the damaged section.
    total=PORTAL+4.2-CUT
    if stage=='open':
        rail._rail_segment(m,0,total,base=TIE-RIM)
        for s in [-1,1]:
            rail._lamp(m,PORTAL-CUT-.193,4.701,s*2.737,.94)
            m.box(PORTAL-CUT-.53,2.497,s*2.728,.49,.103,.256,INK_BLUE,IRONWORK)
            rail._lamp(m,PORTAL-CUT-.682,2.547,s*2.728,.781)
            for j in range(5):
                m.box(1.077+j*.74,.336,1.597*s,.131,.691,.13,'c2b299',PLASTER)
                m.box(1.077+j*.74,.555,1.597*s,.143,.109,.143,OXIDE,PAINTED)
        return m
    progress=stage=='digging'
    rng=random.Random(617)
    for i in range(6 if not progress else 10):
        with m.at(.218+.422*i,.128,rng.uniform(-.192,.223) if not progress else 0.,
                  rng.uniform(-.532,.518) if not progress else 0.):
            m.box(0,.046,0,.199,.104,1.651,tint(CHAR,.83+rng.random()*.48),TIMBER)
    for s in [-1,1]:
        pts=[(0,.27,.49*s),(.852,.27,.49*s),(1.714,.319,.55*s),
             (2.543,.19+.329*s,.817*s),(3.419,.413,1.05*s)]
        if progress:pts=[(0,.249,.49*s),(3.976,.249,.49*s)]
        for a,b in zip(pts,pts[1:]):
            m.beam(a,b,.079,CHAR,IRONWORK,.102)
            m.beam(add(a,(0,.063,0)),add(b,(0,.063,0)),.093,OXIDE,IRONWORK,.032)
        # Trestle supporting a painted stop board.
        x=.618;z=s*.667
        m.beam((x-.269,.168,z),(x+.089,1.099,z),.083,HAZEL,TIMBER)
        m.beam((x+.404,.157,z),(x-.043,1.09,z),.082,HAZEL,TIMBER)
    m.box(.624,.838,0,.091,.276,2.02,FLAG,ENAMEL)
    for j in [-2,-1,0,1,2]:
        for s in [-1,1]:
            m.beam((.624+s*.059,.719,j*.405-.099),(.624+s*.059,.953,j*.405+.09),.022,LIME,PAINTED,.096)
    for i in range(3 if progress else 9):
        u=rng.uniform(3.321,5.337)
        v=rng.uniform(.53,2.27)+(.07 if progress else .896)
        if progress:v*=.588
        m.beam((u-1.083,.209,-1.079),(u+.591,v,1.439),.167,HAZEL,TIMBER)
        m.beam((u-1.014,.231,1.739),(u+.498,v,-.271),.113,CHAR,IRONWORK)
    if progress:
        _staging(m,5.74,0.,0.,-pi/2,4.579,4.856,4,3)
        for j in range(6):m.box(1.593,.104+(j//3)*.171,-1.78+(j%3)*.249,2.706,.169,.224,PINEWOOD,TIMBER)
        _case(m,.998,.329,-1.429,.117,.795,True)
    return m


# ---------------------------------------------------------------------------
# Original packhorse bridge. A narrow suspended deck dips at mid-span; its
# stringers, hangers, back-stays and approach blocks all use the same stationing.
def _footbridge():
    m=Mesh('pass_horse_bridge')
    rng=random.Random(152)
    run=5.773
    def deck(u):return -.037-.29*(1-u*u)
    def top(u):return 1.173+1.327*u*u
    for s in [-1,1]:
        x=s*run
        m.box(x+s*.203,-2.485,0,1.036,4.823,2.168,'696459',STONE)
        m.box(x+s*.21,-.255,0,1.108,.318,2.332,LIME,STONE)
        m.box(x+s*.668,-.079,0,1.23,.139,1.877,'867963',TARMAC)
        for j in [-1,1]:
            z=j*.826
            m.box(x,1.145,z,.184,2.931,.196,HAZEL,TIMBER)
            m.beam((x+s*1.214,-.033,j*.942),(x,1.918,z),.13,CHAR,TIMBER)
            m.box(x+s*1.338,.133,j*.97,.26,.517,.23,HAZEL,TIMBER)
            for y in [.131,.858,2.364,2.564]:
                m.box(x,y,z,.221,.113,.247,INK_BLUE,IRONWORK)
            m.beam((x,2.481,z),(x+s*1.413,.209,j*.971),.051,CORD,IRONWORK)
            m.beam((x,1.081,z),(x+s*1.355,.176,j*.972),.033,CORD,IRONWORK)
            m.beam((x,1.663,z),(x,2.31,j*.236),.092,HAZEL,TIMBER)
        m.box(x,2.392,0,.173,.208,2.218,HAZEL,TIMBER)
        for j in [-1,1]:
            m.beam((x,2.342,j*1.24),(x,2.818,0),.497,'5c4938',SHINGLE,.115)
        m.box(x,2.849,0,.524,.079,.084,INK_BLUE,METAL)
        # Hooded brass reflectors, unlit until a patrol arrives.
        m.cyl(x,2.109,0,.083,.243,BRASS_OLD,BRASSWORK,8)
        m.cyl(x,2.054,0,.149,.167,'78694e',DARK_GLASS,8,.109)
    for j in range(48):
        a=j/24-1;b=(j+1)/24-1
        y=deck((a+b)*.5)
        with m.at((a+b)*.5*run,y-.052,0,rng.uniform(-.023,.023)):
            m.box(0,0,0,.218,.103,rng.uniform(1.601,1.834),
                  tint('906544',rng.uniform(.65,1.18)),TIMBER)
            if j%4==0:m.box(0,-.091,0,.164,.141,2.071,CHAR,TIMBER)
    for s in [-1,1]:
        for j in range(16):
            a=j/8-1;b=(j+1)/8-1
            m.beam((a*run,deck(a)-.154,s*.564),(b*run,deck(b)-.154,s*.564),.142,CHAR,TIMBER,.149)
            m.beam((a*run,deck(a)+.664,s*.821),(b*run,deck(b)+.664,s*.821),.067,HAZEL,TIMBER)
            m.beam((a*run,deck(a)+.347,s*.821),(b*run,deck(b)+.347,s*.821),.033,CORD,TIMBER)
            m.rod((a*run,top(a),s*.834),(b*run,top(b),s*.834),.039,INK_BLUE,IRONWORK,6,caps=False)
            if j>0:
                m.rod((a*run,deck(a)-.147,s*.834),(a*run,top(a),s*.834),.024,INK_BLUE,IRONWORK,6,caps=False)
                m.box(a*run,top(a),s*.834,.087,.097,.112,BRASS_OLD,IRONWORK)
                if j%2==0:m.box(a*run,deck(a)+.267,s*.818,.077,.882,.079,HAZEL,TIMBER)
    return m

def _repair_span():
    m=Mesh('pass_span_stage')
    # Piles in the water supporting a separate assembly platform on each side.
    for side in [-1,1]:
        z=side*1.851
        for i in range(6):
            x=-4.162+i*1.665
            for w in [-1,1]:
                m.cyl(x,-5.068,z+w*.325,.116,4.866,HAZEL,TIMBER,8)
                m.cyl(x,-.547,z+w*.325,.133,.107,CHAR,IRONWORK,8)
                if i:
                    m.beam((x,-.397,z+w*.355),(x-1.665,-3.492,z+w*.355),.121,HAZEL,TIMBER,.133)
                    m.beam((x,-3.725,z+w*.296),(x-1.665,-.556,z+w*.296),.092,CHAR,TIMBER,.107)
            m.box(x,-.211,z,.198,.196,1.093,CHAR,TIMBER)
            m.box(x,.231,z+side*.468,.085,.883,.082,HAZEL,TIMBER)
        for i in range(4):m.box(0,-.134,z+(i-1.5)*.219,8.831,.132,.207,PINEWOOD,TIMBER)
        m.box(0,.618,z+side*.462,8.599,.082,.067,HAZEL,TIMBER)
        m.box(0,-.189,z-side*.402,8.818,.184,.181,HAZEL,TIMBER)
        _staging(m,-.218,-.061,z,0,3.236,2.952,3,2)
        _ladder(m,(4.418,-.042,z),(2.763,.746,z),.462,6)
        m.beam((4.276,-.032,z),(5.346,.103,1.343*side),.679,HAZEL,TIMBER,.078)
        m.beam((-4.276,-.032,z),(-5.346,.103,1.343*side),.679,HAZEL,TIMBER,.078)
    for j in [-1,1]:
        for i in range(4):m.box(-.328,-.218+i*.119,j*.504,4.49,.108,.104,OXIDE,METAL)
    for j in range(11):
        m.box(-2.117+.406*j,-.288,0,.113,.137,3.57,CHAR,TIMBER)
    return m

def _restored_deck():
    m=Mesh('pass_span_rails')
    rail._rail_segment(m,-6.2,6.2)
    return m

def _pole(m,x,y,z,h=4.379,stub=False):
    with m.at(x,y,z):
        m.cyl(0,-.29,0,.132,h+.29,'674536',TIMBER,8,.077)
        m.cyl(0,-.07,0,.16,.617,CHAR,TIMBER,8,.139)
        m.cyl(0,.463,0,.161,.087,INK_BLUE,IRONWORK,8)
        if stub:return
        m.cyl(0,h-.106,0,.097,.169,INK_BLUE,IRONWORK,8,.106)
        m.cyl(0,h+.059,0,.139,.136,JADE,ROOF,8,.015)
        for j in range(2):
            level=h-.224-.489*j
            m.box(0,level,0,.115,.119,1.895,HAZEL,TIMBER)
            m.box(0,level,0,.186,.167,.241,INK_BLUE,METAL)
            for s in [-1,1]:
                m.beam((0,level-.285,0),(0,level,s*.703),.04,INK_BLUE,IRONWORK)
                for k in [.413,.809]:
                    m.cyl(0,level,s*k,.03,.173,INK_BLUE,METAL,6)
                    m.cyl(0,level+.126,s*k,.071,.119,'84a598',PAINTED,8,.046)
                    m.cyl(0,level+.166,s*k,.084,.036,GLACIER,ENAMEL,8,.072)

def _wires(m,poles,stage):
    fixed=stage=='fixed'
    for index,(x,y,z,h) in enumerate(poles):
        fault=stage!='clear' and index==3
        if fixed==(index!=3):_pole(m,x,y,z,h*.31 if fault else h,fault)
        if not index or fixed!=(index not in [3,4]):continue
        u,v,w,k=poles[index-1]
        for side in [-1,1]:
            for tier in [0,1]:
                a=(u,v+k-.018-tier*.489,w+side*(.809-.396*tier))
                b=(x,y+h-.018-tier*.489,z+side*(.809-.396*tier))
                sag=(x-u)*.048
                if stage!='clear' and index in [3,4]:
                    if index==4:
                        rail._cable(m,b,add(b,(-.983,1.263-h,.324*side)),.511,.016)
                    elif stage=='repair':
                        target=(x+side*.066,y+1.314,z+.079*tier)
                        rail._cable(m,a,target,.371,.017)
                    else:
                        rail._cable(m,a,add(a,(1.248,1.014-k,.517*side)),.866,.016)
                else:rail._cable(m,a,b,sag,.014 if not tier else .012,n=max(7,int(x-u)))
    if fixed:return
    x,y,z,h=poles[3]
    if stage=='clear':
        # Ivory insulators on the revived line and a four-strand office lead.
        for side in [-1,1]:
            m.beam((x,y+.619,z+.204*side),(x,y+2.968,z),.092,HAZEL,TIMBER)
            for j in [0,1]:
                start=(x,y+h-.018-j*.489,z+.413*side)
                end=add(POST,(2.065+side*.598,5.076,2.748))
                rail._cable(m,start,end,.423,.016)
        rail._lamp(m,x,y+.494,z+.482,.717)
        m.box(x,y+.454,z+.28,.249,.091,.634,CHAR,IRONWORK)
    else:
        m.beam((x,y+1.299,z),(x-1.613,y+.033,z-.239),.143,CHAR,TIMBER)
        m.box(x-.978,y+.559,z-.147,.097,.122,1.577,HAZEL,TIMBER)
        if stage=='repair':
            _ladder(m,(x-1.277,y+.13,z+.414),(x,y+1.947,z))
            _flag(m,x,y+1.274,z,1.528)


# ---------------------------------------------------------------------------
# Fixed retaining works and safe approaches.
def _ballast(m,a,b):
    z=LINE_Z
    for side in [-1,1]:
        m.face([(x,y,z+side*d) for x,y,d in [(a,TIE,.91),(b,TIE,.91),(b,RIM-.11,1.264),(a,RIM-.11,1.264)]],
               '756957',GRAVEL,Y,(1,1,.69,.69))
    m.face([(a,TIE,z-.916),(b,TIE,z-.916),(b,TIE,z+.916),(a,TIE,z+.916)],'827260',GRAVEL,Y)

def _platform(p):
    m=p.m
    y=POST[1]
    m.box(-20.097,y-.248,-2.926,14.724,.49,7.329,'746c60',TARMAC)
    for i in range(19):
        m.box(-27.013+i*.779,y-.119,.746,.769,.247,.263,tint(LIME,.795+.052*(i%4)),STONE)
    for i in range(15):
        x=-26.833+i*.98
        m.box(x,y+.004,.526,.663,.012,.112,'ae935f',PAINTED)
    for x in [-26.672,-13.773]:
        m.box(x,RIM+.053,1.031,1.74,.156,.36,ASHLAR,STONE)
        m.box(x,RIM+.17,.871,1.683,.135,.284,LIME,PLASTER)
    # Railings across the rear of the parcel apron and covered storage.
    for i in range(15):
        x=-27.15+.994*i
        if i in [5,6]:continue
        m.box(x,y+.419,-6.391,.143,.869,.153,HAZEL,TIMBER)
        m.box(x,y+.853,-6.391,.187,.059,.184,CHAR,TIMBER)
        if i<14 and i!=4:
            for h in [.326,.719]:m.box(x+.497,y+h,-6.393,1.008,.085,.071,HAZEL,TIMBER)
    _case(m,-22.293,y,-1.574,.237,.816)
    _case(m,-22.607,y,-2.374,-.235,.783,True)
    _barrel(m,-21.912,y,-2.325,.87)
    for i in range(4):
        _barrel(m,-26.797,y,-4.388+.541*i,.871)
    # Dispatch office, water point and the adjacent coal shed floor.
    p.put('pass_dispatch',*POST)
    p.put('water_tower',-24.432,y,-3.457,.18)
    p.put('water_column',-24.981,y,-.344)
    for i in range(2):
        m.box(-23.144,y+.096+i*.181,-5.894,2.739,.172,.254,HAZEL,TIMBER)
    # Past the road crossing, a cast-iron milepost with a white return.
    for x in [-34.78,-27.882,-19.96,-15.642,2.44,6.74]:
        m.box(x,RIM+.331,3.363,.153,.761,.181,LIME,PLASTER)
        m.box(x,RIM+.514,3.37,.174,.102,.204,CHAR,IRONWORK)

def _rise(p):
    m=p.m
    with m.at(*EYE,ANGLE):
        # The stair runs seven metres down the side of the observatory bench.
        _course(m,0.,4.084,-2.582,-.165,'706c60',STONE,36)
        _course(m,0.,4.187,-.291,-.053,SAND,STONE,36)
        _course(m,0.,4.218,-.064,.001,'847769',TARMAC,36)
        for i in range(26):
            if i in (0,1,25):continue
            a=i*TAU/26
            with m.at(rot=a):
                m.box(0,.254,4.002,.279,.575,.311,ASHLAR,STONE)
                m.box(0,.536,4.002,.367,.088,.358,LIME,PLASTER)
                if i%7 not in [2,3]:m.box(0,.731,4.001,.067,.339,.069,INK_BLUE,IRONWORK)
            if i not in [2,3,8,9,16,17,23,24]:
                b=a+TAU/26
                m.beam(_polar(4.,a,.373),_polar(4.,b,.373),.063,INK_BLUE,IRONWORK)
                m.beam(_polar(4.,a,.852),_polar(4.,b,.852),.051,INK_BLUE,IRONWORK)
        steps=23
        drop=EYE[1]-RIM
        for i in range(steps):
            z=4.184+6.334*(i+.5)/steps
            h=-drop*(i+1)/(steps+1)
            m.box(0,h-.31,z,1.741,.619,.289,tint('92836c',.909+.069*(i%4)),STONE)
            m.box(0,h-.037,z+.072,1.817,.071,.179,tint(LIME,.894+.032*(i%4)),PLASTER)
            for s in [-1,1]:
                m.box(.958*s,h-.213,z,.237,.634,.301,ASHLAR,STONE)
                if i%4==1:
                    m.box(.961*s,h+.391,z,.146,.793,.147,ASHLAR,STONE)
                    m.box(.962*s,h+.817,z,.219,.099,.222,SAND,PLASTER)
        for s in [-1,1]:
            m.beam((.964*s,.171,4.113),(.964*s,-drop+.243,10.682),.294,LIME,STONE,.123)
            m.beam((.964*s,.991,4.112),(.964*s,-drop+.957,10.68),.053,INK_BLUE,IRONWORK)
            m.beam((.964*s,.618,4.112),(.964*s,-drop+.581,10.68),.033,INK_BLUE,IRONWORK)
            m.box(.992*s,.27,4.07,.271,.652,.317,LIME,PLASTER)
            # The lamp standards remain. Their broken lenses are now dark.
            m.box(.991*s,.607,4.071,.334,.107,.379,'a29373',STONE)
            rail._lamp(m,.991*s,.665,4.067,.81,True)
        # Girders salvaged from a collapsed portion of the roof.
        for j in range(4):
            a=1.714+j*.268
            v=_polar(3.61,a,.047)
            with m.at(*v,a-.77):
                m.box(0,.008,.02,.417,.073,.93,tint(JADE,.77+.055*j),ROOF)
                m.box(0,.069,-.089,.066,.074,1.258,INK_BLUE,METAL)
    p.put('pass_observatory',*EYE,ANGLE)

def _railway(p):
    m=p.m
    _ballast(m,-82.,VIADUCT_X-6.2)
    _ballast(m,0.,PORTAL+6.7)
    p.track(-82.,VIADUCT_X-6.2,LINE_Z,TIE)
    p.track(0.,CUT,LINE_Z,TIE)
    # The stone foundation continues down to the cold-water line in every state.
    for s in [-1,1]:
        x=VIADUCT_X+s*5.981
        m.box(x,-1.941,LINE_Z,1.029,3.562,3.409,'595b55',STONE)
        for y in [-2.271,-1.348,-.739]:
            m.box(x,y,LINE_Z,1.207,.196,3.651,'747263',STONE)
        for d in [-1,1]:
            m.box(x,-1.348,LINE_Z+1.492*d,.85,3.624,.731,'716c5e',STONE)
    p.put('pass_portal',PORTAL,RIM,LINE_Z,-pi/2)
    m.box(PORTAL+3.575,RIM-.154,LINE_Z,7.698,.307,4.184,'393838',GRAVEL)
    for s in [-1,1]:
        # The rail cutting is interrupted at the old road only at x=3.61.
        for a,b in [(-43.,-28.23),(-16.374,-13.11),(1.117,2.429),(4.946,6.973)]:
            n=max(2,round((b-a)/1.776))
            for j in range(n+1):
                x=a+(b-a)*j/n
                z=LINE_Z+s*2.019
                if s<0 and x>0:continue
                m.box(x,RIM+.318,z,.11,.872,.106,HAZEL,TIMBER)
                m.box(x,RIM+.756,z,.124,.083,.126,CHAR,IRONWORK)
                if j:
                    for h in [.261,.613]:
                        m.box(x-(b-a)*.5/n,RIM+h,z,(b-a)/n,.078,.067,'705034',TIMBER)
    p.put('pass_horse_bridge',PATH_X,FERRY,PATH_Z)
    # Recessed crossing boards preserve the two wheel flangeways. The spur
    # sign points at the horse bridge, a visible alternative to the washout.
    for x in [-18.25,3.61]:
        with m.at(x,TRACK_Y,LINE_Z):
            for i in range(9):
                u=(i-4)*.205
                c=tint('946e4b',.72+.07*(i%5))
                m.box(u,-.053,0,.191,.081,.709,c,TIMBER)
                for s in [-1,1]:
                    m.box(u,-.057,s*.792,.19,.089,.461,c,TIMBER)
                    m.beam((u,-.02,s*1.019),(u,-.313,s*1.611),.188,c,TIMBER,.063)
    for x,rot in [(-11.41,.22),(5.262,-2.764)]:
        z=PATH_Z-.993
        y=_relief(x,z)[0]
        with m.at(x,y,z,rot):
            m.box(0,.618,0,.114,1.568,.119,CHAR,TIMBER)
            m.box(.149,1.127,0,.991,.271,.093,HAZEL,TIMBER)
            m.face([(.631,1.286,.047),(.857,1.127,.047),(.631,.969,.047)],PINEWOOD,TIMBER,Z)
            m.box(.139,1.141,.052,.496,.029,.015,LIME,PAINTED)
            m.box(.311,1.067,.052,.317,.019,.015,LIME,PAINTED)
            m.cyl(0,1.376,0,.086,.172,INK_BLUE,IRONWORK,8,.013)

def _lineside(p,g):
    poles=[]
    for x,z in [(-39.5,-.359),(-29.21,-.479),(-22.158,-.281),(-13.753,-.613),
                (1.262,-.469),(8.948,-.302),(15.36,-3.257),(20.221,-2.779),(27.361,-2.663),
                (37.77,-2.297),(46.32,-2.601)]:
        y=POST[1] if -27.4<x<-12.75 else g.sample(x,z)
        poles.append((x,y,z,4.42 if x<10 else 5.36))
    _wires(p.m,poles,'fixed')
    for job,status in [('lot_survey','silent'),('work_survey','repair'),('done_survey','clear')]:
        m=Mesh('pass_wire_'+status)
        _wires(m,poles,status)
        p.meshes.append(m)
        p.put(m.name,0,0,0,group=job)
        p.put('pass_post_'+status,*POST,group=job)
    p.put('pass_camp',-14.512,RIM,5.481,-.119,.949,'work_survey')
    for job,status in [('lot_plate','sleeping'),('work_plate','lifting'),('done_plate','found')]:
        p.put('pass_plate_'+status,*EYE,ANGLE,group=job)
    p.put('pass_camp',1.17,5.059,-9.54,1.771,.743,'work_plate')
    p.spot('survey',POST[0]+.241,POST[1]+5.412,POST[2]+.26)
    p.spot('plate',EYE[0],EYE[1]+4.712,EYE[2])

def _repair_states(p,g):
    # Southern section: a gap, then full timber falsework under the old span,
    # finally the replacement ironwork. The signal moves with this section.
    for stage in ['lot_ad','work_ad','done_ad']:
        done=stage=='done_ad'
        p.put('bridge' if done else 'bridge_break',VIADUCT_X,VIADUCT_Y,LINE_Z,group=stage)
        p.put('signal_go' if done else 'signal_stop',-14.566,RIM,3.624,group=stage)
    p.put('pass_span_rails',VIADUCT_X,VIADUCT_Y,LINE_Z,group='done_ad')
    p.put('pass_span_stage',VIADUCT_X,VIADUCT_Y,LINE_Z,group='work_ad')
    p.put('pass_derrick',-12.624,TRACK_Y-.005,LINE_Z,-.104,.923,'work_ad')
    p.put('pass_derrick',.519,TRACK_Y-.005,LINE_Z,pi+.05,.812,'work_ad')
    # Northern section is an independent rockfall: the dispatch office remains
    # reachable from the west while the arch is still obstructed.
    for stage,state in [('lot_de','blocked'),('work_de','digging'),('done_de','open')]:
        p.put('pass_bore_'+state,CUT,RIM,LINE_Z,group=stage)
        p.put('signal_go' if stage=='done_de' else 'signal_stop',6.346,RIM,3.751,group=stage)
        count=51 if stage=='lot_de' else 23 if stage=='work_de' else 0
        rng=random.Random(1934)
        for i in range(count):
            v=rng.uniform(-1.86,1.88)
            u=rng.uniform(-1.48,1.03)
            rad=rng.uniform(.213,1.211)
            y=.074+ramp(hypot(u,v),1.983,.27)*rng.uniform(.22,2.483)
            if i in (0,1,2,3,4):
                rad=1.424-.046*i
                u=.13+.35*(i%2)
                v=[.93,-.79,-.972,.481,.029][i]
                y=.136+.552*i
            if stage=='work_de':
                v=v*.61-.994
                y*=.42
                rad*=.817
            p.put('crag'+str(i%4),PORTAL-1.315+u,RIM+y,LINE_Z+v,rng.random()*TAU,rad,stage)
    p.put('pass_derrick',8.51,RIM,4.351,.376,.853,'work_de')
    p.put('pass_camp',5.851,RIM-.002,5.423,-.54,.77,'work_de')
    p.spot('ad',VIADUCT_X,VIADUCT_Y+2.31,LINE_Z)
    p.spot('de',PORTAL-1.937,RIM+4.064,LINE_Z)

def library():
    return [_main_post(),_eye_building(),_mouth(),_footbridge(),
            _camp(),_derrick(),_repair_span(),_restored_deck(),
            *(_post_state(stage) for stage in ('silent','repair','clear')),
            *(_plates(stage) for stage in ('sleeping','lifting','found')),
            *(_slide(stage) for stage in ('blocked','digging','open'))]

def passland():
    p=Place('D')
    p.water=WATER
    g=_Topography()
    g.build(p.m)
    _railway(p)
    _platform(p)
    _rise(p)
    _lineside(p,g)
    _repair_states(p,g)
    _wilderness(p,g)
    return p


def _wilderness(p,g):
    rng=random.Random(87519)
    def clear(x,z,margin):
        if x<=16.18+margin and abs(z-LINE_Z)<2.106+margin:return False
        if 6.85-margin<x<16.187+margin and -2.05-margin<z<6.361+margin:return False
        if -27.527-margin<x<-12.41+margin and -6.649-margin<z<1.019+margin:return False
        if abs(z-PATH_Z)<1.106+margin and abs(x-PATH_X)<7.875+margin:return False
        if abs(z-LINE_Z)<2.72+margin and abs(x-VIADUCT_X)<7.871+margin:return False
        if -16.58-margin<x<-12.63+margin and 3.652-margin<z<7.964+margin:return False
        dx=x-EYE[0];dz=z-EYE[2]
        if hypot(dx,dz)<4.298+margin:return False
        u=dx*cos(ANGLE)-dz*sin(ANGLE)
        v=dz*cos(ANGLE)+dx*sin(ANGLE)
        if abs(u)<1.297+margin and 3.<v<11.91+margin:return False
        if abs(x-1.17)<1.541+margin and abs(z+9.54)<1.532+margin:return False
        d,_,w=_route(x,z)
        return d>w*.911+margin
    def grade(x,z):
        return hypot(g.sample(x+.333,z)-g.sample(x-.333,z),g.sample(x,z+.333)-g.sample(x,z-.333))*1.5
    # Colonies and clearings follow soil exposure, with fewer tall trunks in
    # the sightline from the first camera position.
    thicket={}
    for i in range(4300):
        x=rng.uniform(-53,53);z=rng.uniform(-47,46)
        if not clear(x,z,.601):continue
        y=g.sample(x,z)
        if y<-.32 or grade(x,z)>1.24:continue
        density=.521+.195*sin(.263*x+.293*z)+.109*sin(.611*x-z*.338)+.115*cos(.619*z)
        if 3.46<z<14.65 and -25.46<x<12.447:density*=.46
        if z<-8.1 and x<-13.7:density*=1.29
        if y>13.:density*=.78
        if rng.random()>density:continue
        size=rng.uniform(.46,1.15)
        if z>6 and -25<x<14:size*=.77
        if 13.47<z<17.23 and -11.86<x<-5.122:size*=.53
        if y>15:size*=.75
        cell=(round(x/1.84),round(z/1.84))
        occupied=False
        for j in range(-1,2):
            for k in range(-1,2):
                for u,v,w in thicket.get((cell[0]+j,cell[1]+k),[]):
                    if (u-x)**2+(v-z)**2<(.688*(size+w))**2:occupied=True
        if occupied:continue
        thicket.setdefault(cell,[]).append((x,z,size))
        kind='pine' if hypot(x,z)<32.47 else 'fir'
        if -1.33<y<5.49 and rng.random()<.149:kind='elm'
        p.put(kind+str(rng.randrange(4)),x,y-.054,z,rng.random()*TAU,size)
    # Rock shelves give the bank depth without covering its narrowest water.
    for i in range(2500):
        if i<840:
            z=rng.uniform(-31.,31.)
            x=_channel(z)+(-1 if i%2 else 1)*rng.uniform(2.73,6.68)
        else:x=rng.uniform(-40,39);z=rng.uniform(-31,33)
        if not clear(x,z,.142):continue
        y=g.sample(x,z)
        slope=grade(x,z)
        if y<WATER-1.1:continue
        scale=rng.uniform(.24,1.38)
        if y<WATER+.5:
            if i%3:continue
            scale*=.83
        elif slope<.69 and y<8.42:
            if i%5:continue
            scale*=.44
        if rng.random()<.08 and y>4.32:scale*=1.82
        if not clear(x,z,scale*.531):continue
        p.put('crag'+str(rng.randrange(4)),x,y-.251*scale,z,rng.random()*TAU,scale)
    for i in range(974):
        x=rng.uniform(-31,29);z=rng.uniform(-23,23)
        if not clear(x,z,.04):continue
        y=g.sample(x,z)
        if y<WATER+.469 or y>10.4 or grade(x,z)>.911:continue
        n=1+rng.randint(0,2)
        for j in range(n):
            u=x+rng.uniform(-.431,.431);v=z+rng.uniform(-.337,.337)
            if j and not clear(u,v,.12):continue
            p.put('bush'+str(rng.randrange(4)),u,g.sample(u,v)-.048,v,rng.random()*TAU,rng.uniform(.619,1.673))
