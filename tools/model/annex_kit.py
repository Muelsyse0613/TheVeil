"""Metalwork, fittings, small goods and masonry shared by South Shore extensions.

Coordinates match forge.py. A building faces local +Z. Its light, movement and
steam anchors live beside their geometry so placement, rotation and scale stay
in sync when the same design is built on different terraces.
"""
from forge import *
import heritage as h

LIME='bda887'
HONEY='d7bf97'
SAND='9e8e76'
SHADE='735e4c'
CHALK='dac6a1'
CINDER='383634'
FERRO='28383b'
SEA='335b57'
PEWTER='56706e'
GREEN='558073'
MOSS='718c7e'
LACQUER='22413f'
BLUE='405367'
MULBERRY='713d34'
OXIDE='9d4b34'
RUSSET='a5583e'
MAHOGANY='71382b'
OAK='845734'
ASH='ae8052'
RIM='c4a05f'
GOLD='e5c485'
CAULK='272827'
SOOT='1e262b'
SASH='4a676c'
RUST='7b4834'
LEAD='4b5352'
SLAG='3f494d'
CORD='65523e'
MIST='ced0ad'
EDGES=(-1,1)


class Pattern(Mesh):
    def __init__(self, title):
        super().__init__('annex_'+title)
        self.lamps=[]
        self.smoke=[]
        self.routes=[]
        self.gear=[]
        self.loose=[]

    def glow(self,x,y,z,r=2.06,amount=.73):
        self.lamps.append([*self.point((x,y,z)),r*self.sz,amount])

    def flue(self,x,y,z,width=.136,density=.43):
        self.smoke.append([*self.point((x,y,z)),width*self.sz,density])

    def walk(self,start,end):
        self.routes.append([*self.point(start),*self.point(end)])

    def rotor(self,name,x,y,z,speed,angle=0,size=1):
        self.gear.append([name,*self.point((x,y,z)),atan2(self.b,self.a)+angle,self.sz*size,speed])

    def add_prop(self,name,x,y,z,angle=0,size=1):
        self.loose.append([name,*self.point((x,y,z)),atan2(self.b,self.a)+angle,self.sz*size])


def rodline(m,p,q,r,c=IRON,kind=IRONWORK,n=6):
    m.rod(p,q,r,c,kind,n,caps=False)


def loop(m,x,y,z,r,wire,c=RIM,k=BRASSWORK,n=22):
    for j in range(n):
        pts=[(x+r*cos(i*TAU/n),y+r*sin(i*TAU/n),z) for i in (j,j+1)]
        m.beam(*pts,wire,c,k)


def wheel(m,x,y,z,r,spokes=8,face=RUST,edge=FERRO):
    """Cast flywheel with a recessed flanged rim and split brass hub."""
    with m.at(x,y,z,size=r):
        n=32 if r>.55 else 16
        for j in range(n):
            a,b=TAU*j/n,TAU*(j+1)/n
            q=[(cos(t),sin(t),0) for t in (a,b)]
            m.beam(*q,.162,edge,IRONWORK,.107)
            for s in EDGES:
                m.beam(*[(u,v,s*.083) for u,v,_ in q],.031,face,PAINTED,.137)
        for j in range(spokes):
            a=TAU*j/spokes
            v=(cos(a),sin(a),0)
            m.beam(scale(v,.12),scale(v,.96),.093,face,PAINTED,.068)
        for r0,w,c in [(.235,.124,face),(.165,.184,FERRO),(.069,.214,RIM)]:
            m.rod((0,0,-w),(0,0,w),r0,c,METAL,12)
        for j in range(6):
            a=TAU*j/6
            m.rod((.114*cos(a),.114*sin(a),.177),(.114*cos(a),.114*sin(a),.196),.022,BRASS,BRASSWORK,5)


def handwheel(m,x,y,z,r=.162):
    m.rod((x,y,z-.17),(x,y,z+.03),r*.213,BRASS,BRASSWORK,8)
    loop(m,x,y,z,r,.029,'982e24',PAINTED,12)
    for a in [0,pi/3,pi*2/3]:
        q=(r*cos(a),r*sin(a),0)
        m.beam(sub((x,y,z),q),add((x,y,z),q),.024,OXIDE,PAINTED)


def gauge(m,x,y,z,r=.197):
    for off,radius,c,k in [(0,r,FERRO,METAL),(.036,r*.963,RIM,BRASSWORK),(.055,r*.822,CHALK,ENAMEL)]:
        h._profile(m,x,y,z+off,radius,.039,14,c,k)
    for j in range(11):
        a=pi*(j*.13-.15)
        h._stroke(m,(x+.52*r*cos(a),y+.52*r*sin(a)),(x+.724*r*cos(a),y+.724*r*sin(a)),z+.096,.012,SOOT)
    h._stroke(m,(x+.23*r,y-.06*r),(x-.578*r,y+.277*r),z+.101,.021,MULBERRY)


def rail(m,p,q,height=.473,c=FERRO,count=None):
    if count is None:count=max(1,round(math.dist(p,q)/.809))
    for i in range(count+1):
        a=mix(p,q,i/count)
        m.box(a[0],a[1]+height*.5,a[2],.041,height,.041,c,IRONWORK)
    for s in [.44,1.]:
        offset=(0,height*s,0)
        m.beam(add(p,offset),add(q,offset),.036,c,IRONWORK)


def steps(m,top,angle,drop,run,width,guard=False):
    """Masonry steps from a landing to grade, facing local +Z."""
    with m.at(*top,rot=angle):
        n=max(2,round(drop/.15))
        t=drop/(n+1)
        for i in range(n):
            y=-t*(i+1)
            z=run*(i+.5)/n
            m.box(0,(y-drop)*.5-.113,z,width,drop+y+.139,run/n+.018,'8a7962',STONE)
            m.box(0,y-.026,z,width+.042,.076,run/n+.014,tint(LIME,.938+.05*(i%3)),STONE)
        if guard:
            for side in EDGES:
                x=(width*.5-.074)*side
                rail(m,(x,-t,run*.5/n),(x,t-drop,run*(1.-.5/n)),.489,FERRO,2)
                for i in (0,n-1):
                    m.cyl(x,.464-t*(i+1),run*(i+.5)/n,.045,.053,RIM,BRASSWORK,8,.031)


def rungs(m,x,z,foot,head,w=.411,metal=FERRO):
    for s in EDGES:
        m.box(x+w*.5*s,(foot+head)*.5,z,.042,head-foot,.06,metal,IRONWORK)
    rows=max(2,round((head-foot)/.226))
    for i in range(rows):m.box(x,foot+(i+.47)/rows*(head-foot),z,w,.033,.044,PEWTER,METAL)


def utility(m,x,y,z,angle=0,size=1):
    """Wall-mounted gas sconce, glass centre serves as a night pool anchor."""
    with m.at(x,y,z,angle,size):
        m.box(0,0,.044,.093,.347,.081,FERRO,IRONWORK)
        m.box(0,.143,.205,.047,.056,.399,FERRO,IRONWORK)
        m.beam((0,-.06,.047),(0,.143,.247),.031,FERRO,IRONWORK)
        h._gaslight(m,0,.174,.37,.81)
        m.glow(0,-.096,.37,1.86,.749)


def roof_edge(m,x,y,z,w,slope,height,c=SEA):
    """Cross gable, barges and folded lead flashing on its ridge."""
    for s in EDGES:
        m.beam((x,y+height+.023,z),(x+s*w/2,y+.029,z),.076,c,ROOF,.099)
        m.beam((x,y+height-.04,z+.024),(x+s*w/2,y-.034,z+.024),.029,LIME,PLASTER)
    if slope:m.box(x,y+height+.017,z-slope*.5,.097,.094,slope+.087,c,ROOF)


def gable(m,w,d,y,rise,base=RUSSET,roof=SLAG,edge=GREEN,over=.12,kind=SLATES):
    for s in EDGES:
        m.face([(-w/2,y-.035,s*d/2),(w/2,y-.035,s*d/2),(0,y+rise,s*d/2)],base,MASONRY,(0,0,s))
        m.face([(s*(w*.5+over),y,-d*.5-over),(s*(w*.5+over),y,d*.5+over),
                (0,y+rise,d*.5+over),(0,y+rise,-d*.5-over)],roof,kind,Y,(.77,.77,1.,1.))
        m.box(s*(w*.5+over),y-.04,0,.074,.09,d+2.23*over,edge,METAL)
        with m.at(0,0,s*(d*.5+over),0 if s>0 else pi):
            roof_edge(m,0,y,0,w+2*over,0,rise,edge)
    m.box(0,y+rise+.025,0,.094,.094,d+2*over,edge,ROOF)


def lamp_standard(m,x,y,z,size=1):
    m.add_prop('lamp',x,y,z,size=size)
    m.glow(x,y+1.99*size,z,2.57*size,.936)


def vents(m,x,y,z,w,t,slats=5):
    h._panel(m,x,y,z+.014,w,t,SOOT)
    for i in range(slats):
        h._panel(m,x,y+t*((i+.5)/slats-.5),z+.023,w*.957,t*.455/slats,PEWTER,METAL)
    for s in EDGES:
        m.box(x,y+s*t*.52,z+.044,w+.084,.057,.122,LIME,PLASTER)
        h._panel(m,x+s*w*.51,y,z+.032,.046,t,SEA,PAINTED)


def dormer(m,x,y,z,width=.804,size=1,arched=False):
    with m.at(x,y,z,size=size):
        w=width
        m.box(0,.298,-.378,w,.581,.764,SEA,TIMBER)
        h._sash(m,0,.309,.021,w-.142,.413,True,LIME,1,0)
        if arched:
            h._arc_band(m,0,.535,.04,w*.35,.065,.087,LIME,PLASTER,7,True)
            h._panel(m,0,.578,.022,.589,.164,PEWTER,PAINTED)
        with m.at(z=-.357):gable(m,w,.799,.58,.267,SEA,PEWTER,GREEN,.052,ROOF)


def downspout(m,x,z,y0,y1):
    m.cyl(x,y0,z,.034,y1-y0,GREEN,METAL,7)
    m.cyl(x,y1-.201,z,.041,.201,SEA,METAL,7,.103)
    for dy in (.19,.57,.86):m.cyl(x,y0+(y1-y0)*dy,z,.058,.051,FERRO,IRONWORK,7)


def crate(m,x,y,z,w=.511,d=.453,t=.469,angle=0):
    with m.at(x,y,z,angle):
        m.box(0,t*.5,0,w-.031,t-.018,d-.031,OAK,TIMBER,.707)
        for s in EDGES:
            m.beam((-s*w*.44,.037,s*d/2),(s*w*.44,t-.027,s*d/2),.053,ASH,TIMBER,.032)
            for xx in EDGES:m.box(xx*w*.436,t/2,s*d*.483,.064,t,.053,ASH,TIMBER)
            for yy in (.04,t-.023):m.box(0,yy,s*d*.484,w,.052,.047,ASH,TIMBER)
            m.box(s*w*.276,t,0,.041,.029,d-.016,FERRO,IRONWORK)


def rows(m,x,y,z,w,hgt,spans=4,colour=RUSSET,arched=False,illuminated=True):
    """An old masonry side wall, composed around its openings."""
    with m.at(x,y,z):
        dx=w/spans
        for j in range(spans):
            with m.at(dx*(j+.5-spans/2),0,0):
                if arched:
                    h._opening(m,dx,hgt,dx*.273,hgt*.205,hgt*.683,colour,
                               illuminated and j%3!=1,trim=LIME,t=.087,count=7)
                else:
                    h._panel(m,0,hgt*.5,0,dx,hgt,colour,MASONRY)
                    h._sash(m,0,hgt*.509,.003,dx*.561,hgt*.618,j%3!=1 and illuminated,LIME,1,1,1)


def foundation(m,w,d,y=-.019,hgt=.237):
    """Raised plinth. The top paving is deliberately continuous at street level."""
    m.box(0,y-hgt*.5,0,w,hgt,d,SAND,STONE,.71,bottom=False)
    m.box(0,y-.013,0,w+.045,.063,d+.053,'8c8071',TARMAC,bottom=False)
