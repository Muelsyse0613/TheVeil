"""Back yards behind terraced houses. Local frame: the house back wall runs along
z=0, the yard extends to +z, x spans the plot width (3.2 m at size 1). The
door of a heritage row house opens at x=+0.98 on this side. Only the +x party
wall is built, the neighbour's yard supplies the other one. Mirrored variants
(suffix m) serve the bay houses of Baiyu Bay, whose back door is on -x.
"""
from forge import *

W=3.2
SX=1  # +1 normal, -1 mirrored about x=0 while one yard is built
DEEP=2.6
SHALLOW=1.3
BRICKS=('8e4f3b','7a4636','9a6a52')
CLOTH=('e6e0d0','d9d2bf','8fa3ad','b9a27c','c8c4b6','7f6a5a')
EARTH='5e5040'


def _plot(m,depth,brick,rng):
    m.box(0,.012,depth*.5,W-.04,.024,depth-.04,EARTH,SOIL,bottom=False)
    # Flagstone path from the back door to the gate.
    z=.14
    while z<depth-.25:
        s=rng.uniform(.26,.34)
        m.box(SX*(.98+rng.uniform(-.03,.03)),.03,z+s*.5,.5,.036,s-.035,tint('8f887a',rng.uniform(.86,1.1)),STONE,bottom=False)
        z+=s
    # Back wall with coping and a timber gate on the path.
    h=.92
    for x0,x1 in ((-W*.5,.62),(1.34,W*.5)):
        m.box(SX*(x0+x1)*.5,h*.5,depth-.055,x1-x0,h,.11,brick,MASONRY)
        m.box(SX*(x0+x1)*.5,h+.03,depth-.055,x1-x0+.02,.06,.16,'8a8173',STONE)
    m.box(SX*.98,.46,depth-.05,.7,.86,.05,'4a3b2c',TIMBER)
    for y in (.2,.72):m.box(SX*.98,y,depth-.02,.68,.07,.03,'3d3125',TIMBER)
    # Party wall on +x, stepping down towards the house.
    m.box(SX*(W*.5-.05),.36,depth*.5,.1,.72,depth-.02,brick,MASONRY)
    m.box(SX*(W*.5-.05),.74,depth*.5,.14,.05,depth,'8a8173',STONE)


def _bed(m,x,z,w,d,rng):
    m.box(x,.06,z,w,.12,d,'4d3a29',TIMBER)
    m.box(x,.125,z,w-.08,.03,d-.08,'4f3f2d',FIELD,bottom=False)
    rows=max(2,int(d/.22))
    for j in range(rows):
        zz=z-d*.5+.11+j*(d-.22)/(rows-1)
        for k in range(int(w/.2)):
            xx=x-w*.5+.12+k*(w-.24)/max(1,int(w/.2)-1)
            m.box(xx,.17,zz,.11,rng.uniform(.06,.13),.11,tint('5d6b3a',rng.uniform(.78,1.15)),GRASS)


def _butt(m,x,z):
    m.cyl(x,0,z,.24,.62,'5a4330',TIMBER,10)
    for y in (.1,.5):m.cyl(x,y,z,.255,.04,IRON,METAL,10)
    m.cyl(x,.62,z,.22,.02,'2a3a3d',PLAIN,10)


def _line(m,x0,x1,z,rng,count):
    for x in (x0,x1):
        m.cyl(x,0,z,.035,1.75,'5a4a38',TIMBER,6)
        m.box(x,1.7,z,.04,.04,.5,'5a4a38',TIMBER)
    m.beam((x0,1.66,z),(x1,1.66,z),.012,'cfc8b8')
    step=(x1-x0)/(count+1)
    for j in range(count):
        x=x0+step*(j+1)
        w=rng.uniform(.3,.55);h=rng.uniform(.4,.75)
        m.box(x,1.66-h*.5,z+rng.uniform(-.02,.02),w,h,.015,rng.choice(CLOTH),PLAIN)


def _bunker(m,x,z,rng):
    m.box(x,.3,z,.8,.6,.6,rng.choice(BRICKS),MASONRY)
    m.face([(x-.42,.62,z-.32),(x+.42,.62,z-.32),(x+.42,.5,z+.32),(x-.42,.5,z+.32)],'3e3a35',METAL,Y)
    m.box(x,.36,z+.31,.5,.3,.02,'2a2522',IRONWORK)
    for j in range(5):
        m.box(x+rng.uniform(-.3,.3),.02,z+.42+rng.uniform(0,.12),.08,.05,.07,'1c1b1a',PLAIN)


def _privy(m,x,z):
    m.box(x,.6,z,.9,1.2,.85,'6b5642',TIMBER)
    for j in range(6):m.box(x-.375+j*.15,.6,z-.43,.03,1.16,.02,'54432f',TIMBER)
    m.box(x,.55,z-.435,.5,1.0,.02,'3a5045',PAINTED)
    m.roof(x,1.2,z,1.06,.28,1.0,'4a4440',k=SHINGLE)


def _woodpile(m,x,z,rng,n=3):
    for layer in range(n):
        for j in range(5-layer):
            xx=x-.4+j*.18+layer*.09
            m.rod((xx,.08+layer*.15,z-.45),(xx,.08+layer*.15,z+.45),.075,tint('7a5a3c',rng.uniform(.8,1.15)),TIMBER,6)
    m.cyl(x+.75,0,z+.1,.18,.32,'6b4e34',TIMBER,8)


def _bin(m,x,z):
    m.cyl(x,0,z,.2,.5,'4a5052',METAL,10,.22)
    m.cyl(x,.5,z,.23,.04,'3c4244',METAL,10)


def _coop(m,x,z,rng):
    m.box(x,.4,z,.9,.5,.6,'5e4a35',TIMBER)
    m.roof(x,.65,z,1.0,.2,.7,'524b42',k=SHINGLE)
    m.box(x+.2,.2,z+.32,.3,.3,.02,'2b2622',PLAIN)
    for j in range(3):
        m.box(x+rng.uniform(-.5,.5),.08,z+.5+rng.uniform(0,.3),.1,.12,.14,'d8cfbd',PLAIN)


def yard(kind,i,mirror=False):
    deep=kind=='d'
    depth=DEEP if deep else SHALLOW
    global SX
    SX=-1 if mirror else 1
    m=Mesh('yard_%s%s%d'%(kind,'m' if mirror else '',i))
    rng=random.Random(6100+i*31+(7 if deep else 0))
    brick=BRICKS[i%3]
    _plot(m,depth,brick,rng)
    if deep:
        if i==0:
            _bed(m,SX*-.7,1.45,1.3,1.4,rng)
            _butt(m,SX*-1.32,.32)
            _bin(m,SX*.45,.3)
        elif i==1:
            _line(m,SX*-1.4,SX*.42,1.35,rng,4)
            _bunker(m,SX*-1.05,2.05,rng)
            _butt(m,SX*.48,.32)
        elif i==2:
            _privy(m,SX*-1.05,2.0)
            _woodpile(m,SX*-1.0,.75,rng)
            _bin(m,SX*.45,.3)
        else:
            _bed(m,SX*-.95,.95,1.0,1.0,rng)
            _coop(m,SX*-.95,2.05,rng)
            _line(m,SX*-1.45,SX*.4,1.55,rng,3)
    else:
        if i==0:
            _bin(m,SX*-1.2,.35);_butt(m,SX*.45,.32)
        elif i==1:
            _bunker(m,SX*-.95,.6,rng)
        else:
            _woodpile(m,SX*-.9,.6,rng,2)
            _bin(m,SX*.45,.3)
    SX=1
    return m


def library():
    return [yard(k,i,mirror) for mirror in (False,True) for k,n in (('d',4),('s',3)) for i in range(n)]
