"""Urban blocks around the railway, and the path to the hilltop observatory."""
from forge import *

def road_works(p):
    m=p.m
    # Retaining stair on the observatory axis: 4.23 m rise from road to terrace.
    with m.at(15,0,-16,-.38):
        for j in range(28):
            z=4.34+j*.229
            h=4.21-(j*.1485)
            m.box(0,h-.43,z,1.64,.85,.256,'8d8372',MORTAR)
            for s in (-1,1):
                m.box(s*.83,h-.36,z,.17,1.03,.246,'716c65',STONE)
                if j%4==0:m.cyl(s*.83,h+.09,z,.033,.59,IRON,IRONWORK,7)
        for s in [-1,1]:
            m.beam((s*.83,4.89,4.34),(s*.83,.88,10.523),.062,IRON,IRONWORK)
            for j in (0,12,25):p.lamp(*_stair_at(s*1.07,j))
    # A deliberately dense working district on the far side of the foundry.
    p.road(-15.4,-16.4,17.9,1.54)
    p.road(-15.4,-21.33,19.7,1.66)
    p.road(-7.34,-23.7,2.34,11.3)
    p.road(-21.64,-21.8,1.91,11.86)
    p.row(-20,-23.66,4,0,.89)
    p.row(-20.22,-26.97,4,0,.88)
    p.row(-9.42,-17.87,3,pi/2,.84)
    p.row(-23.94,-18.62,4,pi/2,.77)
    p.row(-31.9,-5.72,3,0,.85)
    p.row(-32,-9.66,2,0,.96)
    p.row(-30.54,-13.74,2,0,.92)
    p.row(23.7,-15.14,4,0,.87)
    p.row(24.17,-19.85,4,0,.83)
    p.row(28.44,-2.2,2,-pi/2,.8)
    p.row(9.84,18.5,4,0,.94)
    p.row(-22.4,17.96,4,0,.95)
    p.road(17.4,16.4,21.18,1.41)
    p.road(-17.4,16.4,21.21,1.42)
    p.road(28.84,-12.83,15.48,1.71)
    p.road(21.79,-14.37,2.1,11.4)
    for x,z in [(-9,-20.8),(-17.46,-20.88),(-22.26,-16.3),(-8.53,-26.5),
                (21.43,-12.62),(29.53,-12.58),(-21.36,16.66),(17.27,15.72)]:
        p.lamp(x,z)
    # Secondary chimneys on the tenements. Local wood and coal stoves.
    for name,instances in p.inst[''].items():
        if not name.startswith('row'):continue
        for x,h,z,a,sz in instances:
            if p.rng.random()>.32:continue
            i=int(name[-2:])
            dx,dz=(1.28 if i%2==0 else -1.28),-.224
            cap=5.73 if i==1 else (5.56 if i in (3,6) else 4.54)
            p.steam.append([x+(dx*cos(a)+dz*sin(a))*sz,h+cap*sz,
                            z+(-dx*sin(a)+dz*cos(a))*sz,p.rng.uniform(.114,.22),.43])
    # Three grain silos share an overhead conveyor and a lifting tower.
    for x in (17.17,18.66,20.15):
        for j in range(13):
            a=TAU*j/13
            m.box(x+.848*cos(a),1.94,-1+.848*sin(a),.061,3.78,.063,STEEL,METAL)
        m.cyl(x,4.54,-1,.19,.57,IRON,IRONWORK,12)
        for a in (-.36,.36):
            m.beam((x,4.65,-1+a),(x,5.14,-1+a),.044,STEEL)
    m.box(18.36,4.76,-1,5.45,.18,.79,'475350',METAL)
    for z in (-.64,-1.36):
        for j in range(14):m.box(15.78+j*.402,4.95,z,.038,.52,.038,IRON,IRONWORK)
        m.box(18.36,5.19,z,5.45,.043,.046,IRON,IRONWORK)
    m.box(16.32,2.68,-2.7,1.19,5.36,1.25,BRICK,MASONRY)
    m.roof(16.32,5.39,-2.7,1.52,.56,1.58,SLATE,k=SLATES)
    m.box(16.32,4.64,-1.87,.78,.63,.73,STEEL,METAL)
    for z in [-3.26,-2.17]:
        for y in range(4):m.box(16.32,1.03+y*1.03,z,.53,.41,.21,IRON,DARK_GLASS)
    # Timber stocks and ties at the near and far approach.
    for x,z in [(24.7,5.94),(26.77,5.84),(19.6,5.89),(-24.81,5.87),(-28.67,5.88)]:
        for j in range(4):
            for n in range(4):
                m.box(x+p.rng.uniform(-.053,.053),.091+j*.174,z+.17*n,1.84,.161,.169,tint(WOOD,p.rng.uniform(.67,1.09)),TIMBER)
        for s in [-1,1]:m.box(x+.62*s,.35,z+.25,.045,.71,.74,IRON)
    # Fine hanging telegraph lines follow the rails, clear of the loading gauge.
    for s in [-1,1]:
        for i in range(4):
            x=(14.4+i*6.78)*s
            m.cyl(x,0,5.57,.071,3.68,'573e2b',TIMBER,7,.051)
            for j in (3.14,3.53):
                m.box(x,j,5.57,.082,.092,1.15,'54483d',TIMBER)
                for t in [-1,1]:
                    z=5.57+t*.454
                    m.cyl(x,j+.015,z,.061,.138,'aaa687',0,7)
                    if not i: continue
                    for k in range(5):
                        a=k*.2;b=(k+1)*.2
                        m.beam((x-a*6.78*s,j+.148-.24*sin(a*pi),z),(x-b*6.78*s,j+.148-.24*sin(b*pi),z),.018,IRON)
def _stair_at(x,j):
    angle=-.38
    z=4.34+j*.229
    return (15+x*cos(angle)+z*sin(angle),-16-x*sin(angle)+z*cos(angle),4.19-j*.1485)

def pipe(m,a,b,r):
    m.rod(a,b,r,'876347',METAL,12)
    length=sqrt(dot(sub(b,a),sub(b,a)))
    for i in range(max(2,round(length/1.59))+1):
        t=.02+i*.96/max(2,round(length/1.59))
        m.rod(mix(a,b,t),mix(a,b,t+.074/length),r*1.29,'5c5550',IRONWORK,10)

def elevated(p):
    for fixed in (True,False):
        tag='done_home' if fixed else 'old_home'
        m=Mesh(tag)
        p.meshes.append(m)
        for s in (-1,1):
            pts=[(-20.38+(.191*s),1.68,-10.15),(-20.38+(.191*s),1.68,-8.42),
                 (-20.38+(.191*s),2.56,-7.21),(-20.38+(.191*s),2.56,-4.15),
                 (-22.08+.19*s,2.56,-3.44),(-22.08+.19*s,2.56,1.68),(-22.08+.19*s,.35,2.37)]
            for a,b in zip(pts,pts[1:]):
                pipe(m,a,b,.154 if fixed else .114)
                if fixed:
                    m.rod(mix(a,b,.112),mix(a,b,.80),.172,'6e8980',METAL,10)
        for x,z in [(-20.38,-7.19),(-20.38,-4.2),(-22.08,-3.14),(-22.08,1.03)]:
            for s in [-1,1]:
                m.box(x+.46*s,1.2,z,.087,2.39,.15,IRON)
                m.beam((x+.46*s,1.92,z),(x,2.34,z),.066,STEEL)
            m.box(x,2.35,z,1.12,.092,.186,IRON)
        if fixed:
            for x,z in [(-19.11,-8.42),(-22.41,2.46)]:
                m.cyl(x,0,z,.51,1.52,STEEL,METAL)
                for y in (.34,1.36):m.cyl(x,y,z,.547,.089,BRASS,BRASSWORK)
                m.cyl(x,1.52,z,.54,.39,COPPER,ROOF,16,.15)

def pipe_work(p):
    scaffold=Mesh('work_home')
    p.meshes.append(scaffold)
    m=scaffold
    for x,y,z in [(-22.64,0,-11.67),(-20.37,0,-9.28),(-17.71,0,-10.11)]:
        with m.at(x,y,z):
            for i in range(4):
                x0=-1.19+.8*i
                for side in [-1,1]:
                    m.cyl(x0,0,.46*side,.042,4.38,'895b37',TIMBER,6)
                    for j in range(3):
                        if i<3:m.beam((x0,j*1.28+.21,.46*side),(x0+.8,(j+1)*1.28+.21,.46*side),.059,'916f48',TIMBER)
                for j in range(3):
                    m.box(x0,1.24+1.28*j,0,.804,.077,.77,tint('94724a',p.rng.uniform(.81,1.22)),TIMBER)
            m.box(0,3.81,0,2.97,.071,.76,'a98155',TIMBER)
            m.box(.58,3.84,0,.55,.79,.63,WOOD,TIMBER)
            m.box(0,4.11,.46,2.56,.07,.055,'e1b666')
            m.box(0,3.38,.5,.62,.3,.021,'c88334')
    for j in range(6):m.rod((-21.4,.21,-7.1+j*.26),(-18.6,.21,-7.1+j*.26),.129,'836849',METAL,12)

def floes(p):
    rng=random.Random(4571)
    for j in range(3):
        m=Mesh('floes'+str(j))
        p.meshes.append(m)
        for i in range((110,183,252)[j]):
            z=rng.uniform(-37,36)
            if -14<z<2:x=rng.uniform(-4.89,.34)
            else:x=rng.uniform(-4.92,4.92)
            if -16<z<-14 or 7.12<z<16.2 and x<-3.79:continue
            if j==0 and abs(x)<2.65 and rng.random()<.69:continue
            sz=rng.uniform(.035,.256 if j==0 else .54)*rng.uniform(.32,1.4)
            scale_z=rng.uniform(.47,1.28)
            with m.at(x,p.water+rng.uniform(.016,.04),z,rng.random()*pi):
                points=[]
                n=rng.randint(4,8)
                for k in range(n):
                    r=sz*rng.uniform(.74,1.04)
                    points.append((cos(k*TAU/n)*r,rng.uniform(.001,.024),sin(k*TAU/n)*r*scale_z))
                m.face(points, tint('abc5c9',rng.uniform(.78,1.14)),ICE,Y)
                for a,b in zip(points,points[1:]+points[:1]):
                    m.face([a,b,add(b,(0,-.061,0)),add(a,(0,-.061,0))],'7597a3',ICE,a)
