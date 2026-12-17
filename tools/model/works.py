"""Architecture and railway rolling stock. Front facades face local +Z."""
from forge import *

def window(m,x,y,z,w,h,lit=False,arch=False,framed=False):
    k=WINDOW if lit else PLAIN
    c=LIT if lit else '31474e'
    if not arch:m.box(x,y,z,w+.09,h+.12,.046,INK)
    if arch:
        mid=y+h*.5-w*.33
        r=w*.5
        pts=[(x+r*cos(pi*i/8),mid+r*sin(pi*i/8),z+.04) for i in range(9)]
        m.face(pts,c,k,Z)
        m.face([(x-r,y-h*.5,z+.04),(x+r,y-h*.5,z+.04),pts[0],pts[-1]],c,k,Z)
        for i in range(8):
            a,b=pts[i:i+2]
            m.beam(a,b,.07,TRIM)
        m.box(x,mid,z+.059,w,.045,.04,IRON)
    else:
        m.face([(x-w/2,y-h/2,z+.041),(x+w/2,y-h/2,z+.041),(x+w/2,y+h/2,z+.041),(x-w/2,y+h/2,z+.041)],c,k,Z)
    m.box(x,y-h*.5-.046,z+.045,w+.18,.074,.13,TRIM if framed else '967f66')
    if framed:
        m.box(x,y,z+.064,.045,h,.042,IRON)
        m.box(x,y-h*.08,z+.064,w,.043,.042,IRON)
        for s in (-1,1):
            m.box(x+s*(w*.5+.048),y-.04,z+.03,.084,h-.06,.086,TRIM)

def chimney(m,x,y,z,r=.36,h=3.6):
    m.cyl(x,y,z,r*1.12,h,BRICK,MASONRY,12,r*.8)
    for t in (.14,.58,.85,.94,1.0):
        m.cyl(x,y+t*h-.08,z,r*(1.27-.31*t),.1,IRON if t<.94 else WALL,PLAIN,12)
    m.cyl(x,y+h+.021,z,r*.72,.02,INK)

def house(i):
    rng=random.Random(50+i)
    m=Mesh('row%02d'%i)
    w=3.2+(.25 if i%2 else 0); d=2.4
    floors=2+(i%3==1)
    h=1.18*floors+.33
    color=['974d39','ad6d4a','865344','ac8c6f','b77559','8b5746','c0a781','7d4941'][i%8]
    roof=['42535a','515a5e','38545a','745143','4c6a68'][i%5]
    m.box(0,h/2,0,w,h,d,color,MASONRY,.61,False)
    m.box(0,.15,0,w+.12,.33,d+.09,'565351')
    m.box(0,h-.07,0,w+.09,.18,d+.09,'b29b7d')
    m.roof(0,h+.03,0,w+.34,.96,d+.32,roof,.45 if i%4==0 else 0,k=SLATES)
    for s in (0,pi):
        with m.at(rot=s):
            for f in range(floors):
                for j in range(3):
                    x=(j-1)*1.00
                    if j==i%3 and f==0:
                        m.box(x,.595,d*.5,.6,1.16,.12,IRON)
                        m.box(x,.1,d*.5+.19,.8,.2,.34,BASALT)
                        m.box(x,1.22,d*.5+.07,.76,.12,.26,TRIM)
                        m.box(x,1.00,d*.5+.065,.42,.21,.02,LIT,WINDOW)
                    else:
                        window(m,x,.81+f*1.15,d*.5,.46,.68,rng.random()<.55)
            if i%3!=0:
                for x in (-.8,.8):
                    m.box(x,h+.43,.72,.62,.66,.52,color,MASONRY)
                    m.box(x,h+.49,.99,.33,.4,.04,INK)
                    with m.at(x,h+.77,.74,pi*.5):
                        m.roof(0,0,0,.72,.26,.74,roof)
    for s in [-1,1]:
        m.box(s*1.15,h+.49,-.26,.38,1.55,.46,color,MASONRY)
        m.box(s*1.15,h+1.28,-.26,.49,.16,.57,IRON)
        for j in [-1,1]:m.cyl(s*1.15,h+1.35,-.26+j*.12,.075,.19,BRICK,0,7)
    return m

def clockface(m,x,y,z,r):
    def disk(extra,r,c,k=0):
        m.rod((x,y,z+extra),(x,y,z+extra+.052),r,c,k,32)
    disk(0,r*1.23,IRON)
    disk(.052,r*1.12,BRASS,BRASSWORK)
    disk(.105,r*1.02,INK)
    disk(.158,r*.94,'ffe6ac',BEACON)
    for j in range(12):
        a=j*pi/6
        t=r*(.61 if j%3==0 else .69)
        m.beam((x+sin(a)*t,y+cos(a)*t,z+.215),(x+sin(a)*r*.875,y+cos(a)*r*.875,z+.215),r*.074,INK)
    for a,b in ((-.88,.53),(1.06,.77)):
        m.beam((x-sin(a)*r*.13,y-cos(a)*r*.13,z+.24),(x+sin(a)*r*b,y+cos(a)*r*b,z+.24),r*.105,INK)
    m.rod((x,y,z+.22),(x,y,z+.30),r*.1,BRICK,0,10)

def station():
    m=Mesh('station')
    m.box(0,.2,0,12,.4,4.1,BASALT)
    m.box(0,1.93,0,11.6,3.35,3.5,BRICK,MASONRY,.53)
    for y in (.43,1.95,3.54):
        m.box(0,y,0,11.86,.18,3.76,TRIM)
    m.roof(0,3.72,0,12,1.32,4.02,'4c736e',1.21)
    for x in [-5,-4,-3,3,4,5]:
        for z,s in [(1.76,0),(-1.76,pi)]:
            with m.at(x,0,z,s):
                window(m,0,1.19,0,.58,1.15,True,True,True)
                window(m,0,2.72,0,.55,.87,x%2!=0,True,True)
    for s in [-1,1]:
        with m.at(s*5.1,0,0):
            m.box(0,2.05,0,1.86,3.81,3.97,'8d4c3c',MASONRY)
            m.box(0,3.92,0,2.08,.19,4.17,TRIM)
            with m.at(rot=pi*.5):
                m.roof(0,4.07,0,4.34,1.12,2.3,COPPER,.54)
            for rot in (0,pi):
                with m.at(rot=rot):
                    window(m,0,2.8,2,.97,1.25,True,True,True)
                    m.box(0,1.03,2,1.01,1.75,.1,IRON)
            with m.at(rot=pi*.5*s):
                for j in [-1,0,1]:
                    window(m,j*1.1,2.73,.94,.63,1,True,True,True)
                    window(m,j*1.1,1.2,.94,.58,1.23,j!=0,True,True)
    for i in range(-7,8):
        if abs(i)<=2: continue
        x=i*.58
        for s in [-1,1]:
            m.beam((x,3.74,s*1.98),(x,5.08,0),.048,'839787',METAL)
    # Masonry tower, chamfered courses, four independently modelled dials.
    m.box(0,3.66,.36,2.78,7.32,3.73,'9b523a',MASONRY,.6)
    for x in (-1.36,1.36):
        for z in (-1.41,2.14):
            m.box(x,3.66,z,.27,7.32,.28,TRIM)
            m.cyl(x,7.44,z,.183,.68,BRASS,BRASSWORK,8,.028)
    for y,w,h,c in ((.35,.35,.25,BASALT),(2.7,.25,.21,TRIM),(4.72,.2,.22,TRIM),(5.0,.45,.14,IRON),
                    (7.32,.3,.2,TRIM),(7.52,.52,.22,IRON),(7.64,.63,.12,BRASS)):
        m.box(0,y,.36,2.78+w,h,3.73+w,c)
    for rot in (0,pi/2,pi,pi*1.5):
        with m.at(0,0,.36,rot):
            z=1.88 if rot in (0,pi) else 1.4
            clockface(m,0,6.14,z,.814)
            for j in [-1,0,1]:
                window(m,j*.67,3.68,z,.43,1.16,True,True,True)
            if rot in (0,pi):
                window(m,0,1.38,z,1.71,2.37,True,True,True)
                m.box(0,.8,z+.1,1.65,1.54,.18,'354748')
                for x in [-.39,.39]:m.box(x,1.17,z+.2,.54,.58,.045,LIT,WINDOW)
    # Copper-patinated mansard and finial
    for s in [-1,1]:
        for q in [-1,1]:m.beam((s*1.7,7.76,.36+q*2.18),(s*.59,9.45,.36+q*.85),.09,BRASS,BRASSWORK)
    m.roof(0,7.72,.36,3.46,2.72,4.38,'427368',1.63)
    m.cyl(0,9.9,.36,.31,1.04,BRASS,BRASSWORK,8,.06)
    m.cyl(0,10.9,.36,.046,.53,IRON)
    m.box(.23,11.28,.36,.51,.18,.07,'a14b36')
    # Wrought iron platform canopy
    for x in (-5.8,-3.5,-1.5,1.5,3.5,5.8):
        m.cyl(x,.1,3.26,.066,2.12,IRON,0,8)
        m.cyl(x,.1,3.26,.135,.35,IRON,0,8)
        for s in (-1,1):m.beam((x,1.48,3.26),(x+s*.63,2.13,3.26),.062,IRON)
    m.box(0,2.12,3.23,12.8,.19,.17,IRON)
    m.box(0,2.26,2.54,12.8,.14,1.94,COPPER,ROOF)
    for i in range(21):m.box(i*.62-6.2,2.33,2.54,.047,.068,1.89,'859d92')
    return m

def dome():
    m=Mesh('dome')
    m.cyl(0,0,0,3.38,.38,BASALT,0,32)
    m.cyl(0,.38,0,3.02,2.39,'ac8462',MASONRY,32)
    for y in (.5,2.51,2.73,2.98):m.cyl(0,y,0,3.18,.14,TRIM if y<2.7 else IRON,0,32)
    for i in range(16):
        with m.at(rot=i*pi/8):
            m.box(.585,1.47,2.98,.135,2.22,.18,TRIM)
            window(m,0,1.56,3.015,.45,1.1,i%3!=1,True,True)
    # Slit along the meridian, rings and raised standing seams.
    def mer(a,t,r=3.04):return (r*sin(t)*cos(a),3.08+r*cos(t),r*sin(t)*sin(a))
    for half in [-1,1]:
        with m.at(half*.32,0,0):
            a=0 if half==1 else pi
            m.lathe(0,3.08,0,[(3.04*cos(j*pi/24),3.04*sin(j*pi/24)) for j in range(12,-1,-1)],COPPER,ROOF,24,a-pi/2,a+pi/2)
            for i in range(9):
                theta=a-pi/2+pi*i/8
                for t in range(12):
                    m.beam(mer(theta,t*pi/24,3.07),mer(theta,(t+1)*pi/24,3.07),.087 if i in [0,8] else .055,BRASS if i in [0,8] else '78988a',METAL)
            for i in (0,8):
                theta=a-pi/2+pi*i/8
                for t in range(12):
                    p=mer(theta,t*pi/24);q=mer(theta,(t+1)*pi/24)
                    m.face([p,q,(0,3.08,0)],IRON,0,(-half,0,0))
    m.cyl(0,3,0,1.3,.22,INK)
    for t,r,c in ((0,.24,IRON),(.48,.22,BRASS),(.87,.26,IRON),(.94,.31,BRASS)):
        m.rod((0,3.72+t*2.12,t*3.26),(0,3.72+(t+.46)*2.12,(t+.46)*3.26),r,c,METAL,16)
    m.rod((0,6.69,4.57),(0,6.76,4.66),.26,'203c48',METAL)
    m.box(0,1.05,3.1,1.21,2.12,.26,IRON)
    return m

def bridge(length=12.4,name='bridge'):
    m=Mesh(name)
    n=8; w=length/n
    m.box(0,-.24,0,length,.46,1.82,IRON,METAL)
    for s in (-1,1):
        z=1.12*s
        m.box(0,-.06,z,length,.43,.22,'443735',METAL)
        m.box(0,.14,z,length+.18,.075,.37,'a36847',METAL)
        for j in range(n):
            x=w*j-length*.5
            h=1.19+sin(j*pi/n)*1.23
            t=1.19+sin((j+1)*pi/n)*1.23
            m.beam((x,h,z),(x+w,t,z),.16,'803f30',METAL)
            m.beam((x,h+.10,z),(x+w,t+.10,z),.082,'c68a60',METAL,.2)
            for v in (0,1):
                m.beam((x+w*v,.1,z),(x+w*(1-v),h if v else t,z),.083,'713e31',METAL)
            m.box(x,h/2,z,.14,h,.18,IRON,METAL)
            m.box(x,h-.08,z,.34,.31,.235,'894633',METAL)
            m.box(x,.19,z,.31,.3,.26,'874e3e',METAL)
            for y in (h-.12,.21):m.box(x,y,z+s*.14,.083,.078,.05,'c7a477')
        m.box(length/2,.62,z,.17,1.32,.17,IRON)
        for j in (-1,1):
            m.box(j*(length*.5-.28),-.95,z*.69,.9,1.65,1.58,'857f70',MORTAR)
            m.box(j*(length*.5-.28),-.39,z*.69,1.11,.23,1.9,'b09b7f')
            m.box(j*(length*.5-.28),.51,z,.54,1.56,.58,'917e6b',MASONRY)
            m.box(j*(length*.5-.28),1.34,z,.66,.17,.7,TRIM)
            m.cyl(j*(length*.5-.28),1.41,z,.116,.47,LIT,LAMP,8)
            m.cyl(j*(length*.5-.28),1.84,z,.19,.26,IRON,0,8,.026)
    for j in range(n+1):
        m.box(j*w-length*.5,-.28,0,.16,.25,2.54,STEEL,METAL)
    return m

def train(engine):
    m=Mesh('loco' if engine else 'coal')
    l=4.3 if engine else 3.4
    m.box(0,.55,0,l,.26,1.07,'39322c',METAL)
    m.box(0,.69,0,l+.1,.12,1.26,'932f1e',METAL)
    m.box(0,.41,0,l+.47,.14,.26,INK)
    for s in (-1,1):
        for x in ([-1.76,-1.06,-.22,.61,1.52,1.92] if engine else [-1.19,-.74,.74,1.19]):
            r=.39 if engine and -1.32<x<1.4 else .215
            for i,(c,f) in enumerate(((IRON,1),('aa4631',.84),(INK,.67),(BRASS,.27))):
                m.rod((x,r,s*(.47+i*.035)),(x,r,s*(.50+i*.035)),r*f,c,METAL,14)
            if r>.3:
                for a in (0,pi/3,2*pi/3):
                    p=(x+cos(a)*r*.7,r+sin(a)*r*.7,s*.59)
                    m.beam(p,(2*x-p[0],2*r-p[1],s*.59),.041,'a34a2e')
        if engine:
            m.beam((-1.06,.34,s*.64),(1.4,.34,s*.64),.073,'c6b298',METAL)
            m.beam((-.22,.32,s*.65),(1.4,.58,s*.65),.084,BRASS,METAL)
    if engine:
        m.rod((-.96,1.25,0),(1.78,1.25,0),.526,'243738',METAL,22)
        for x in [-.85,-.15,.57,1.31,1.72]:
            m.rod((x,1.25,0),(x+.069,1.25,0),.552,BRASS if x<1.5 else IRON,BRASSWORK,22)
        for i,(r,c) in enumerate(((.48,INK),(.39,STEEL),(.33,IRON),(.115,BRASS))):
            m.rod((1.76+.04*i,1.25,0),(1.8+.04*i,1.25,0),r,c,METAL,20)
        m.cyl(1.27,1.72,0,.16,.66,INK,METAL,14,.226)
        m.cyl(1.27,2.34,0,.31,.12,BRASS,BRASSWORK,14)
        m.cyl(1.27,2.46,0,.27,.071,INK,METAL)
        for x in [-.55,.38]:
            m.cyl(x,1.73,0,.22,.26,BRASS,BRASSWORK,12,.17)
            m.cyl(x,1.99,0,.18,.11,BRASS,BRASSWORK,12,.037)
        m.box(-1.49,1.40,0,1.15,1.34,1.26,'305349',METAL)
        m.box(-1.51,2.14,0,1.49,.17,1.52,'202d2d',ROOF)
        for s in (-1,1):
            m.box(-1.48,1.68,.642*s,.78,.61,.04,BRASS,METAL)
            for x in [-1.68,-1.28]:
                m.box(x,1.68,.674*s,.315,.53,.04,LIT,BEACON)
            m.box(-1.49,1.04,.65*s,.46,.23,.05,BRASS,BRASSWORK)
            m.rod((-.94,1.33,s*.54),(1.61,1.33,s*.54),.038,BRASS,BRASSWORK,8)
            m.box(1.49,.61,s*.61,.59,.39,.22,IRON)
        m.rod((1.76,1.83,0),(2.0,1.83,0),.182,BRASS,BRASSWORK,12)
        m.rod((2.0,1.83,0),(2.06,1.83,0),.13,'ffe7a5',BEACON,12)
        for i in range(-4,5):
            m.beam((2.08,.71,i*.16),(2.4-abs(i)*.05,.18,i*.16),.065,'943e26')
    else:
        m.box(0,1.00,0,3.26,.71,1.18,'6b4936')
        for s in (-1,1):
            for i in range(5):m.box(i*.78-1.56,1.04,.605*s,.074,.76,.057,IRON)
            for i in range(4):m.box(0,.79+i*.18,.6*s,3.27,.035,.05,'422e26')
        rng=random.Random(72)
        for j in range(16):
            m.cyl(rng.uniform(-1.29,1.29),1.31,rng.uniform(-.29,.29),rng.uniform(.18,.34),rng.uniform(.07,.27),tint('252a2b',rng.uniform(.55,1.5)),0,6,.08)
    return m

def mill():
    m=Mesh('mill')
    for i in [-1,0,1]:
        with m.at(0,0,i*2.17):
            m.box(0,1.47,0,6.08,2.94,2.16,'934936',MASONRY,.59)
            m.roof(0,2.97,0,6.32,.9,2.26,'505b5f')
            for s in [-1,1]:
                with m.at(s*3.04,0,0,s*pi/2):
                    window(m,0,1.62,0,1.33,1.69,i!=0,True,True)
                    m.box(0,3.06,0,2.21,.15,.2,TRIM)
                    m.box(-1.04,1.54,0,.23,3.08,.28,'b48662')
    for s in [-1,1]:
        with m.at(0,0,s*3.25,0 if s==1 else pi):
            for i in range(5):
                window(m,i*1.2-2.4,1.63,0,.74,1.68,i%2==0,True,True)
            m.box(0,2.89,0,6.32,.16,.31,TRIM)
    return m

def plant():
    m=Mesh('plant')
    for x,h in ((-1.5,8.8),(1.5,7.4)):
        m.box(x,1.16,0,2.34,2.32,2.58,'784334',MASONRY)
        m.box(x,2.37,0,2.45,.2,2.69,TRIM)
        chimney(m,x,2.47,0,.58,h)
        for s in (-1,1):
            m.rod((x-.71,1.56,1.21*s),(x-.71,1.56,2.36*s),.18,BRASS,BRASSWORK)
    for x in (-.7,.7):
        m.cyl(x,0,2.52,.68,2.82,STEEL,METAL,14)
        for j in range(4):m.cyl(x,.12+.85*j,2.52,.718,.119,BRASS,BRASSWORK,14)
        m.cyl(x,2.82,2.52,.68,.42,STEEL,METAL,14,.26)
    return m

def pine(i):
    rng=random.Random(i+928)
    m=Mesh('pine%d'%i)
    m.cyl(0,0,0,.13,1.1,WOOD,0,5,.086)
    for j in range(4):
        r=(1-j*.18)*rng.uniform(.87,1.1)
        c=tint(['2d5349','304f44','436455','4e6652'][i],1+j*.06)
        with m.at(rot=rng.random()):
            m.cyl(0,.43+j*.67,0,r,1.62-j*.14,c,PINE,7,.028,ao=.52)
    return m

def library():
    return [station(),dome(),mill(),plant(),bridge(),train(True),train(False)]+[house(i) for i in range(8)]+[pine(i) for i in range(4)]
