"""Road traffic: handcarts pulled by a carter, and horse carts led on foot.

Each vehicle faces +X. The figure or horse in front stands at the origin so
that the stride pivots in carts.gdshader match the walkers (crowd.py) and the
draught horse (frontier_post.py). Motion tags: 1-4 legs and 5-6 arms of a
walking figure, 7 a wheel, 9-12 horse legs. A wheel's vertices carry its axle
(x, y) in UV so the shader can roll it about that point; the axle height is
also the wheel radius.
"""
from forge import *
import random
import crowd
from frontier_post import horse

TYRE='2b2927'
FELLOE='5b4433'
BED='6a5240'
BOARD='7b6450'
SACK='9c8f74'
COAL='232221'

def wheel(m,x,r,z,spokes=10,c=FELLOE):
    """Wooden cart wheel with iron tyre, spokes and a turned hub."""
    first=len(m.p)//3
    n=12 if r>.3 else 10
    width=.048
    with m.motion(7):
        for j in range(n):
            a,b=TAU*j/n,TAU*(j+1)/n
            pa=(x+(r-.028)*cos(a),r+(r-.028)*sin(a),z)
            pb=(x+(r-.028)*cos(b),r+(r-.028)*sin(b),z)
            m.beam(pa,pb,.042,c,TIMBER,width)
            ta=(x+(r-.004)*cos(a),r+(r-.004)*sin(a),z)
            tb=(x+(r-.004)*cos(b),r+(r-.004)*sin(b),z)
            m.beam(ta,tb,.012,TYRE,IRONWORK,width+.006)
        for j in range(spokes):
            a=TAU*(j+.25)/spokes
            m.beam((x+.045*cos(a),r+.045*sin(a),z),(x+(r-.045)*cos(a),r+(r-.045)*sin(a),z),.021,c,TIMBER,.026)
        m.rod((x,r,z-.07),(x,r,z+.07),.05,tint(c,.86),TIMBER,7,.042)
        m.rod((x,r,z-.082),(x,r,z+.082),.019,TYRE,IRONWORK,6)
    for i in range(first,len(m.p)//3):
        m.uv[2*i]=x
        m.uv[2*i+1]=r

def tray(m,x0,x1,y,w,h,c=BED,boards=3):
    """Open bed with plank sides, cross bearers and iron corner straps."""
    mid=(x0+x1)*.5
    length=x1-x0
    m.box(mid,y,0,length,.04,w,c,TIMBER)
    for s in (-1,1):
        for j in range(boards):
            yy=y+.035+(j+.5)*h/boards
            m.box(mid,yy,s*(w*.5-.012),length,h/boards-.008,.022,tint(BOARD,.93+.05*j),TIMBER)
        for xx in (x0+.03,x1-.03):
            m.box(xx,y+h*.5+.02,s*(w*.5-.01),.035,h+.03,.03,TYRE,IRONWORK)
    for xx in (x0,x1):
        m.box(xx,y+h*.5+.02,0,.022,h,w-.02,tint(BOARD,.88),TIMBER)
    for j in range(3):
        m.box(x0+(j+.5)*length/3,y-.035,0,.05,.035,w+.03,tint(c,.8),TIMBER)

def sacks(m,x0,x1,y,w,rng,rows=2):
    for i in range(4):
        for j in range(rows):
            x=x0+(i+.5)*(x1-x0)/4+rng.uniform(-.02,.02)
            z=(j-(rows-1)*.5)*w/rows*1.02
            c=tint(SACK,rng.uniform(.86,1.07))
            m.lathe(x,y,z,[(0,.05),(.05,.097),(.15,.092),(.2,.04)],c,0,7)
            m.cyl(x,y+.2,z,.03,.035,tint(c,.8),0,5)

def barrels(m,x0,x1,y,w):
    for i in range(3):
        for j in (-1,1):
            x=x0+(i+.5)*(x1-x0)/3
            z=j*w*.24
            m.lathe(x,y,z,[(0,.085),(.06,.1),(.14,.105),(.22,.1),(.28,.085)],'6a4a33',TIMBER,10)
            for h in (.04,.24):m.cyl(x,y+h,z,.101,.018,TYRE,IRONWORK,10)
            m.cyl(x,y+.28,z,.082,.006,'54402f',TIMBER,10)

def heap(m,x0,x1,y,w,rng,c=COAL,k=ROCK):
    """Rounded load of lumps. Coal, or ore when given a colour."""
    mid=(x0+x1)*.5
    r=min(x1-x0,w)*.47
    m.lathe(mid,y,0,[(0,r),(.06,r*.92),(.13,r*.6),(.17,.06)],c,k,10)
    for i in range(14):
        x=rng.uniform(x0+.06,x1-.06)
        z=rng.uniform(-w*.36,w*.36)
        top=.15*(1-abs(x-mid)/((x1-x0)*.5))
        s=rng.uniform(.03,.055)
        m.box(x,y+top+.02,z,s*1.4,s,s*1.2,tint(c,rng.uniform(.8,1.3)),k)

def lantern(m,x,y,z):
    m.rod((x,y+.09,z),(x,y+.13,z),.006,TYRE,IRONWORK,4)
    m.box(x,y,z,.05,.08,.05,LIT,LAMP)
    m.cyl(x,y+.04,z,.036,.02,TYRE,IRONWORK,6,.01)

def handcart(i):
    """A carter between the shafts of a two-wheeled cart."""
    m=Mesh('cart%d'%i)
    rng=random.Random(4410+i)
    crowd.person((3,1,5,7)[i],m,pulling=True)
    for s in (-1,1):
        m.rod((.06,.322,s*.152),(-.47,.385,s*.2),.016,tint(WOOD,.95),TIMBER,6)
    tray(m,-1.22,-.44,.4,.46,.14)
    for s in (-1,1):wheel(m,-.86,.25,s*.275,8)
    m.rod((-.86,.25,-.29),(-.86,.25,.29),.022,TYRE,IRONWORK,6)
    m.rod((-1.18,.38,0),(-1.2,.08,0),.018,tint(WOOD,.85),TIMBER,5)
    if i==0:sacks(m,-1.2,-.46,.43,.4,rng)
    elif i==1:barrels(m,-1.2,-.46,.43,.42)
    else:
        for j in range(3):
            x=-1.08+j*.27
            m.box(x,.5+.03*(j%2),0,.22,.14+.04*(j%2),.34,tint('8a6d4b',rng.uniform(.9,1.08)),TIMBER)
            m.box(x,.5+.03*(j%2),0,.225,.02,.345,TYRE,IRONWORK)
    return m

def horsecart(i):
    """A draught horse led by a carter. Tip cart for coal, a dray for goods,
    a pole wagon for timber."""
    m=Mesh('wagon%d'%i)
    rng=random.Random(7712+i)
    horse(m,301+i,('5a3a27','3e2a20','6b4a31')[i],gait=True)
    # The carter walks at the horse's near side, level with its shoulder.
    with m.at(0,0,.42):crowd.person((0,4,2)[i],m)
    # Collar, hames and traces to the shafts.
    m.lathe(.24,.62,0,[(0,.16),(.07,.18),(.16,.16)],'2c231d',0,10)
    for s in (-1,1):
        m.rod((.3,.78,s*.13),(.18,.6,s*.17),.014,'b08a4e',BRASSWORK,5)
        m.rod((.2,.63,s*.25),(-.72,.5,s*.27),.019,tint(WOOD,.92),TIMBER,6)
        m.rod((.12,.63,s*.19),(-.3,.6,s*.21),.008,'241d19',0,4)
    if i==0:
        tray(m,-1.5,-.68,.52,.66,.22,'4e3f33')
        for s in (-1,1):wheel(m,-1.08,.36,s*.38,10,'4d3a2c')
        m.rod((-1.08,.36,-.4),(-1.08,.36,.4),.026,TYRE,IRONWORK,6)
        heap(m,-1.46,-.72,.6,.6,rng)
        lantern(m,-.66,.86,.3)
    elif i==1:
        tray(m,-2.12,-.64,.62,.72,.12,'5c4a3b',2)
        for s in (-1,1):
            wheel(m,-.88,.27,s*.33,8)
            wheel(m,-1.84,.35,s*.4,8)
        for x,r in ((-.88,.27),(-1.84,.35)):
            m.rod((x,r,-.42),(x,r,.42),.024,TYRE,IRONWORK,6)
            m.box(x,(r+.6)*.5,0,.07,.6-r,.18,tint(BED,.8),TIMBER)
        sacks(m,-2.06,-1.36,.65,.6,rng,3)
        for j in range(3):
            x=-1.25+j*.2
            m.box(x,.73,(j-1)*.18,.18,.18,.2,tint('8a6d4b',rng.uniform(.9,1.08)),TIMBER)
        m.box(-.72,.84,0,.14,.04,.6,BED,TIMBER)
        lantern(m,-.68,.98,.33)
    else:
        for s in (-1,1):
            wheel(m,-.95,.3,s*.36,8)
            wheel(m,-2.25,.3,s*.36,8)
        for x in (-.95,-2.25):
            m.rod((x,.3,-.38),(x,.3,.38),.024,TYRE,IRONWORK,6)
            m.box(x,.45,0,.1,.12,.78,tint(BED,.85),TIMBER)
            for s in (-1,1):m.box(x,.62,s*.37,.05,.28,.05,TYRE,IRONWORK)
        m.rod((-.7,.42,0),(-2.4,.42,0),.03,tint(WOOD,.9),TIMBER,6)
        for j,(y,z) in enumerate([(.56,-.2),(.56,0),(.56,.2),(.7,-.1),(.7,.1)]):
            r=rng.uniform(.065,.08)
            m.rod((-.6-rng.uniform(0,.08),y,z),(-2.7+rng.uniform(0,.1),y,z),r,tint('5e4634',rng.uniform(.88,1.1)),BARK,7,r*.86)
        lantern(m,-.72,.82,.32)
    return m

def library():
    return [handcart(i) for i in range(3)]+[horsecart(i) for i in range(3)]
