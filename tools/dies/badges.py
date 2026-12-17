"""Original heraldic instruments for the eight Academy advances."""
from math import cos, sin, pi, tau, radians as deg
from metalwork import xy

IDS=('ephemeris','joint','clock','block','gauge','lathe','vent','insulate')

TILTS={
    'ephemeris':dict(rx=deg(6),ry=deg(-7),size=(1,1,1.84)),
    'joint':dict(rx=deg(7),ry=deg(-10)),
    'clock':dict(rx=deg(9),ry=deg(15),rz=deg(-12)),
    'block':dict(rx=deg(5),ry=deg(-12)),
    'gauge':dict(rx=deg(14),ry=deg(-12),rz=deg(3)),
    'lathe':dict(rx=deg(7),ry=deg(-8),size=(1,1,1.35)),
    'vent':dict(rx=deg(18),ry=deg(-17),size=(1,1,1.2)),
    'insulate':dict(rx=deg(7),ry=deg(-9),size=(1,1,1.2)),
}


def setting(d):
    # A blued iron body. Milled edges, small screw heads, inset fluting,
    # a rolled gold inner moulding and a lower, darker chased ground.
    d.disk(0,0,-6,100,14,'iron',1.63,240)
    d.bead(0,0,1.,98.1,1.11,'bronze',200)
    d.lip(0,0,2,96.5,3.62,3.64,'gold',.79,180)
    d.bead(0,0,3.2,97.41,.44,'pale',200)
    d.lip(0,0,1.47,91,8.55,2,'black',.55,180)
    d.bead(0,0,2.49,93.7,.44,'cast',160)
    d.lip(0,0,2.13,86.7,3.76,3.8,'cast',.79,180)
    d.bead(0,0,3.33,86.33,1.01,'gold',156)
    d.bead(0,0,1.88,83.64,.39,'bronze',160)
    d.disk(0,0,1.29,84.6,.96,'enamel',.32,200)
    for i in range(120):
        a=tau*i/120
        x,y=xy(91,a)
        if i%15==0:
            d.bolt(x,y,2.47,2.39,'pale',a+.39)
        else:
            d.bar(x,y,2.79,4.32,1.71,.94,'steel',.31,a+.362)
    for i in range(96):
        a=tau*i/96
        r=81
        w=7.13 if not i%2 else 4.7
        d.bar(*xy(r-w/2,a),1.83,w,.74,.34,'rib',.09,a)
    d.bead(0,0,1.78,81.8,.35,'cast',156)


def ephemeris(d):
    # Turned support, globe axis, armillary rings, lapis and garnet planets.
    with d.frame(0,-59.,9.,rx=-deg(76),size=(1,.58,1)):
        d.turn(0,0,[(0,-11),(26,-11),(28,-10),(29,-9),(28,-6),(25,-5),
                     (22,-4),(16,-2),(13,1),(11,4),(11,6),(10,10),(15,12),
                     (16,14),(16,16),(12,17),(0,17)],'gold')
        for z,r in [(-9,29),(-6,27),(-3,18),(4,11),(8,11),(13,16)]:
            d.bead(0,0,z,r,.92,'pale')
        d.lip(0,0,7,11,1.25,2.6,'iron')
    with d.frame(0,12.,26.,size=(1,1,.37)):
        # Upright half of the mounting ring and its pivot.
        d.arc(0,0,0,57.7,deg(199),deg(367),3.34,'cast')
        d.arc(0,0,1,57.7,deg(202),deg(361),1.,'pale')
        for x,y in [xy(57.7,deg(199)),xy(57.7,deg(367))]:
            d.ball(x,y,0,5.8,'gold')
        with d.frame(rz=deg(-23)):
            d.cord([(0,-56,0),(0,64,0)],1.67,'pale')
            for side in [-1,1]:
                with d.frame(0,55*side,0,rx=-side*pi*.5):
                    d.turn(0,0,[(0,-5),(6,-5),(6,-2),(3.4,-1),(3,4),(4.1,5),
                              (4.2,6),(2.5,7),(0,11)],'gold',56)
                    d.bead(0,0,3,3.71,.71,'pale')
            d.lip(0,0,0,51.6,5.7,8.36,'gold',.78,144)
            d.bead(0,0,3.6,54.,.68,'pale',144)
            d.ticks(0,0,4.21,53.25,144,1.74,4.07,.54,.32,'bronze',6)
            with d.frame(ry=deg(61)):
                d.lip(0,0,0,47.3,4.48,4.47,'cast',.65)
                d.bead(0,0,2.07,48.3,.99,'pale')
            with d.frame(rx=deg(71)):
                d.lip(0,0,0,48.4,4.93,6.78,'pale',.89)
                d.bead(0,0,2.82,49.6,.77,'gold')
        with d.frame(rx=deg(62),rz=deg(29)):
            d.lip(0,0,0,54.83,4.87,10.4,'gold',1.01,132)
            d.bead(0,0,4.18,56.9,1.32,'pale',132)
            d.bead(0,0,-4.18,56.9,1.14,'cast',132)
            for i in range(72):
                with d.frame(rz=tau*i/72):
                    d.bar(57.39,0,1.34,.25,.75,5.1 if i%6 else 7.04,'bronze',.061)
            for a,r,m in [(deg(248),6.53,'jade'),(deg(40),5.51,'wine')]:
                x,y=xy(55,a)
                d.ball(x,y,0,r,m)
                d.bead(x,y,0,r,.61,'gold')
        d.star(0,0,-12,26,'pale',12,.491,.67,.736)
        d.ball(0,0,0,12.6,'gold',1,56)
        d.bead(0,0,-1,13.5,1.11,'pale')
    if d.solo:return
    for x,y,r in [(-46,49,7.1),(55,-24,4.84),(-52,-32,4.25),(20,69,3.25)]:
        d.star(x,y,2.05,r,'pale',4,.258,.41)
    for x,y,r in [(-61,31,1.36),(-59,39,1.04),(45,41,1.66),(59,25,.84),
                    (33,-47,1.42),(-40,-45,1.44),(-26,66,1.04)]:
        d.ball(x,y,2.,r,'gold',.78,16)


def wheel(d,x,y,z,r,w=1,m='gold',spokes=6,handle=False):
    with d.frame(x,y,z):
        d.lip(0,0,0,r*.91,r*.175,4*w,m,.49*w,88)
        d.bead(0,0,2*w,r*.921,.85*w,'pale')
        d.bead(0,0,1.92*w,r*.804,.67*w,'cast')
        for j in range(spokes):
            with d.frame(rz=(j+.18)*tau/spokes):
                d.prism([(0,-.092*r),(.64*r,-.052*r),(.89*r,-.089*r),
                         (.89*r,.089*r),(.64*r,.052*r),(0,.092*r)],0,2.4*w,m,.37*w)
                d.cord([(.22*r,0,1.31*w),(.82*r,0,1.31*w)],.44*w,'pale')
        d.disk(0,0,1.2*w,.274*r,5.2*w,m,.46*w)
        d.bolt(0,0,3.8*w,.179*r,'steel',.38)
        if handle:
            u,v=xy(.9*r,.18*tau/spokes)
            d.disk(u,v,4.43*w,1.53*w,5.07*w,'steel',.41*w,24)
            d.ball(u,v,8*w,2.43*w,'cast',.84,24)


def shaft(d,x,y,z,r,length,m,b=.39):
    with d.frame(x,y,z,ry=pi/2):
        d.disk(0,0,0,r,length,m,b)


def lathe(d):
    # A horizontal engine lathe with a line-shaft drive, faceplate, turned
    # work, tailstock, worm and two hand wheels on the carriage.
    with d.frame(0,-1.5,17.7,size=(1,1,.58)):
        with d.frame(rx=deg(15),ry=-deg(9)):
            for x in [-40,40]:
                with d.frame(x):
                    d.prism([(-11,-44),(-9,-30),(-11,-25),(11,-25),
                             (9,-30),(11,-44)],0,21,'cast',1.09)
                    d.prism([(-6,-41),(-5,-32),(5,-32),(6,-41)],10.67,1.34,'bronze',.56)
                    d.bar(0,-45,0,25,5,26,'gold',1.14)
                    d.bar(0,-48,0,27,2.8,27,'iron',.74)
                    d.bar(0,-28.3,0,23,3.5,24,'gold',.94)
            d.bar(0,-19.,0,132,14.,21,'gold',1.13)
            d.bar(0,-19.,10.8,125,8.,2,'bronze',.74,r=2)
            d.bar(0,-26.3,0,128,2.25,24,'pale',.51)
            for z in [-9.6,9.6]:
                d.bar(0,-10.,z,135,4.8,6.3,'pale',.69)
                d.bar(0,-13.,z,132,2.25,6.72,'iron',.47)
            shaft(d,0,-19.,12.4,1.91,124,'silver')
            for i in range(61):
                with d.frame(-60.+2*i,-19.,12.4,ry=deg(74)):
                    d.bead(0,0,0,2.02,.38,'bronze',24)
            for x in [-59.,58.]:
                d.bar(x,-19.,13.45,10,13,6,'gold',1.,r=2)
                d.bolt(x,-19.,16.48,2.83,'steel',.21)

            # The drive housing, graduated boss and cast bronze belt pulleys.
            d.bar(-41,-5.6,0,44,6,27,'gold',1.21)
            d.prism([(-59.,-3),(-58,24),(-53,32),(-29,32),(-25,25),(-23,-3)],0,20,'cast',1.35)
            d.bar(-41,15.,10.8,28,24,2,'iron',.68,r=5.)
            d.bar(-41,27.,0,38,10,22,'gold',.98,r=3.7)
            d.bar(-41,32.,0,41,3,24,'pale',.61,r=1.2)
            for x in [-54,-28]:
                d.bar(x,36,0,5.1,7,7.7,'cast',.67)
                d.bar(x,40,0,6.5,2,9,'pale',.53)
            for k,r in enumerate([9.5,7.84,6.2]):
                shaft(d,-46.3+6*k,39.,0,r,5.62,'gold' if k!=1 else 'cast')
                shaft(d,-48.28+6*k,39.,0,r+.56,1.4,'pale')
            shaft(d,-41,39.,0,2.19,38,'silver')
            wheel(d,-42.,13.,15.,17.9,1.25,'pale',6)
            for x,r,w,m in [(-22,10,6,'bronze'),(-19.,9,5,'pale'),
                            (-14.7,13.,5.6,'steel'),(-12.,13.55,2.78,'silver'),
                            (-9.4,11,3.9,'pale')]:
                shaft(d,x,15.,0,r,w,m)
            for y in [7,23]:
                d.bar(-6.7,y,0,5.8,4.76,5.67,'gold',.74)
            # Chuck, work and a taper reaching the live centre.
            shaft(d,10.,15.,0,4.16,39,'pale')
            shaft(d,1.,15.,0,6.14,12.6,'gold')
            for x in [-3,3,12.,16.]:shaft(d,x,15.,0,5.04,1.23,'silver',.34)
            with d.frame(31.,15.,0,ry=pi/2):
                d.turn(0,0,[(0,-5),(4.,0),(4.,7),(0,7)],'silver')
            d.prism([(30,-7),(35,6),(36,19),(53,19),(55,4),(61,-7)],0,16,'gold',1.04)
            d.bar(45,-5,0,34,5.45,24,'pale',.9)
            shaft(d,45.,15.,0,8.42,20,'cast')
            for x in [34,54]:shaft(d,x,15.,0,8.86,2.76,'pale')
            shaft(d,59.,15.,0,2.41,16,'silver')
            with d.frame(63,15.,0,ry=deg(64)):
                wheel(d,0,0,0,9.79,.74,'gold',4,True)
            d.bolt(45,1.2,8.24,3.,'steel',-.63)

            # Saddle, screw feed and toolpost.
            d.bar(8,-8.1,2.89,27,7.33,27,'cast',.91)
            d.bar(8,-14,16.36,24,17,5.16,'gold',1.01,r=3.34)
            d.bar(8,-4,3.,20,3.42,21,'pale',.61)
            d.bar(9,1.,6.7,12,9,11,'gold',.77)
            d.bar(9,6.,7.,15,3.36,12,'steel',.67)
            d.bar(9,9.,7.,7.,4.2,9,'pale',.43)
            d.bolt(9,1.,12.31,2.05,'cast',.12)
            wheel(d,7,-16.,20.1,10.5,.894,'pale',4,True)
            d.bolt(17,-11.,18.9,1.65,'iron',.7)
            d.bolt(-1.4,-11.,18.9,1.65,'iron',-.3)
    if d.solo:return
    d.star(4,42,2.14,10,'pale',4,.253,.43)
    d.star(16,54,2.11,4.6,'gold',4,.28,.39)
    d.star(25,36,2.1,6.1,'gold',4,.274,.39)



def hand(d,a,z,length,width,m,counter=8.):
    with d.frame(rz=a):
        w=width
        d.prism([(-counter,-w*.51),(.61*length,-w*.69),(.81*length,-w),
                 (length,0),(.81*length,w),(.61*length,w*.69),
                 (-counter,w*.51)],z,1.05,m,.18)
        if counter>8:
            d.bead(-counter,0,z,2.34,.77,m,32)


def clock(d):
    # A telegraph chronometer. Crown, suspension bow and side contacts.
    d.bead(0,61.1,9,10.86,2.71,'gold')
    d.bead(0,61.1,10.31,10.93,.92,'pale')
    with d.frame(0,47,10,rx=-pi/2):
        d.turn(0,0,[(0,-7),(7,-7),(7,-1),(5,2),(5,8),(4.3,10),(0,10)],'cast')
        d.bead(0,0,1.2,6.56,1.01,'gold')
        d.disk(0,0,7,7.19,6,'gold',.83)
        for i in range(24):
            with d.frame(rz=i*tau/24):
                d.bar(7.,0.,7.,1.33,.94,4.76,'pale',.31)
    for side in (-1,1):
        with d.frame(0,-9,9.,rz=side*deg(35)):
            with d.frame(0,53,0,rx=-pi/2):
                d.disk(0,0,1.25,4.83,8.21,'cast',.75)
                d.disk(0,0,5.7,3.17,4.22,'silver',.73)
                d.disk(0,0,8.4,5.94,3.74,'gold',.89)
                d.disk(0,0,10.25,4.8,1.26,'black',.36)
    with d.frame(0,-9):
        d.disk(0,0,9,55.4,13,'cast',3.12,144)
        d.lip(0,0,14,52,8.7,9,'gold',2.04,144)
        d.bead(0,0,17.03,53.51,1.84,'pale',144)
        d.lip(0,0,16.24,49.7,3.45,4.21,'bronze',.73,128)
        d.bead(0,0,18.57,50.14,.92,'gold',144)
        d.bead(0,0,18.16,47.9,1.1,'iron',132)
        # A narrow silver leaf separates bezel and warm ivory dial.
        d.disk(0,0,16.67,47.26,2.14,'ivory',.67,148)
        d.bead(0,0,17.8,46.72,.68,'pale',132)
        d.ticks(0,0,17.79,44.8,60,3.35,8.67,1.09,.21,'black',5)
        d.bead(0,0,17.77,40.35,.21,'bronze',124)
        d.bead(0,0,17.7,31.84,.39,'cast',124)
        for i in range(12):
            a=i*tau/12
            d.disk(*xy(34.1,a),17.91,1.18,.53,'cast',.19,24)
        # Stepped seconds register and the thumb adjustment.
        d.disk(0,-20.81,17.93,10.31,1.03,'cast',.41)
        d.bead(0,-20.81,18.59,9.74,.69,'pale')
        d.disk(0,-20.81,18.57,8.28,1.31,'night',.41)
        d.ticks(0,-20.81,19.38,7.61,20,.84,2.88,.36,.36,'ivory',5)
        d.line(-1.52,-21.5,5.1,-17.3,19.62,1.02,.45,'gold',.13)
        d.ball(0,-20.81,19.83,1.48,'pale',.72)
        for x in [-14,14]:
            d.bolt(x,-21.56,17.85,1.2,'cast',x*.013)
        # Blued steel at 10:09, with a contrasting sweep hand.
        hand(d,deg(148),19.41,27.08,3.7,'black')
        hand(d,deg(35),20.9,37.28,2.34,'black')
        hand(d,deg(79),22.11,41.1,.91,'wine',9.96)
        d.disk(0,0,22.93,4.35,2.,'gold',.49)
        d.bolt(0,0,24.,2.48,'iron',.74)


def gauge(d):
    # Vernier with stationary and sliding double jaws. The graduations are
    # machined geometry, including a separate scale on the moving jaw.
    with d.frame(-.5,-.5,14.,rz=deg(34.5)):
        d.bar(1.,.56,0.,144,17.54,5.37,'gold',.93,r=1.21)
        d.bar(2.,2.03,2.83,141.,11.99,1.18,'pale',.44,r=.65)
        d.bar(1.,-5.77,2.87,143.,1.22,.84,'bronze',.22)
        d.bar(1.,-7.32,2.84,141.5,.49,.39,'pale',.09)
        for j in range(41):
            u=-61.5+j*3.25
            h=9.11 if j%5==0 else (5.68 if j%2==0 else 4.11)
            d.bar(u,7.08-h/2,3.47,1.16 if j%5==0 else .68,h,.23,'black',.06)
            if j%5==0:d.disk(u,-2.73,3.54,.79,.28,'bronze',.09,20)
        d.disk(68.32,-2.1,3.45,2.28,.77,'bronze',.29,32)
        d.bead(68.32,-2.1,3.91,1.68,.47,'pale',36)

        for sign,x in [(1,-46.),(-1,13.)]:
            with d.frame(x,0,0,size=(sign,1,1)):
                outline=[(-15.,8.58),(-14.12,39.2),(-13.02,43.2),(-5.44,37.24),
                         (-2.48,32.49),(-1.04,9.2),(1.62,6.35),(1.62,-6.83),
                         (-1.,-8.44),(-1.,-23.8),(3.12,-38.8),(3.12,-48.8),
                         (-2.34,-48.8),(-12.2,-34.4),(-16.17,-17.61),(-17.51,-9.23)]
                d.prism(outline,0,10.4,'gold',1.06)
                d.prism([(-13.,42.1),(-11.2,40.9),(-10.11,15.9),(-13.4,13.29)],
                        5.32,.68,'silver',.19)
                d.prism([(-12.1,-15.),(-6.,-13.),(-5.18,-27.),
                         (-2.38,-42.66),(-8.94,-32.36)],5.38,.83,'cast',.28)
                d.prism([(3.17,-39.3),(3.17,-48.83),(-1.2,-48.83),
                         (.02,-38.96),(-3.91,-24.1),(-1.,-24.1)],
                        5.48,.95,'silver',.23)
                d.line(-10.77,12.49,-6.13,31.1,5.61,.81,.67,'pale',.21)
        d.bar(-54.31,-.05,5.34,19.28,15.69,2.1,'cast',.62,r=1.71)
        for x in [-59.3,-50.2]:d.bolt(x,.6,6.52,2.,'pale',.3)
        d.bar(21.1,.6,2.,38.35,27.01,11.5,'cast',1.34,r=2.2)
        d.bar(21.1,.76,7.84,36.2,23.26,1.59,'gold',.52,r=1.11)
        d.bar(21.1,7.3,8.91,32.01,6.62,1.31,'silver',.47)
        for j in range(15):
            k=1.85 if j%5 else 3.9
            d.bar(7.+j*2.,9.34-k/2,9.71,.71,k,.39,'black',.073)
        d.bar(21.,-3.79,9.,31.7,11.1,1.42,'iron',.62,r=1.39)
        for x in [9.,33.3]:d.bolt(x,-3.76,9.82,1.81,'gold',-.7)
        d.disk(21.,-3.71,10.48,8.62,3.25,'gold',.87)
        d.bead(21.,-3.71,12.24,7.36,.87,'pale')
        d.disk(21.,-3.71,12.02,5.8,1.31,'night',.29)
        d.bolt(21.,-3.71,12.85,3.71,'pale',-.8)
        with d.frame(25.,15.3,2.,rx=-pi/2):
            d.disk(0,0,.36,5.25,6.54,'steel',.81)
            d.disk(0,0,4.,8.11,5.27,'gold',.72)
            for i in range(28):
                with d.frame(rz=i*tau/28):
                    d.bar(8.2,0.,4.,.91,.93,4.18,'pale',.23)


def joint(d):
    # Two transit houses, their narrow roof slots aligned on the same star.
    with d.frame(0,-2.7,14.9,rx=deg(8),size=(1,1,.59)):
        d.bar(0,-41.,0,119.,5.,34.,'cast',.86,r=2.62)
        d.bar(0,-38.61,0,122.,2.14,35.,'pale',.44,r=2.14)
        for side in [-1,1]:
            with d.frame(side*31.,-4.4):
                # The hemispherical roof and circular brick drum are turned on
                # the vertical axis. The slit, lens cradle and stairs face us.
                with d.frame(rx=-pi/2):
                    d.disk(0,0,-18.,23.96,31.22,'cast',1.21,88)
                    for z,r,w,m in [(-32.3,26.,4.52,'gold'),(-29.37,25.,1.91,'pale'),
                                    (-9.7,24.27,.94,'bronze'),(-5.,25.,3.,'bronze'),
                                    (-2.2,27.,3.99,'gold'),(.1,27.41,2.11,'pale')]:
                        d.disk(0,0,z,r,w,m,min(.69,w*.25),96)
                    for i in range(12):
                        a=(i+.5)*tau/12
                        with d.frame(rz=a):
                            d.bar(24.,0,-16.82,2.56,2.22,23.31,'gold',.37)
                            d.bar(24.41,0,-18.63,1.24,.81,17.,'pale',.21)
                            d.bar(24.42,0,-7.3,2.14,3.9,3.22,'pale',.4)
                        if not i%3:continue
                        with d.frame(rz=i*tau/12):
                            d.bar(24.,0,-17.5,1.17,6.81,11.1,'black',.37)
                            d.bar(24.47,0,-17.5,1.04,4.25,8.6,'night',.25)
                            d.bar(25.,0,-17.5,.31,.61,8.69,'gold',.081)
                            d.bar(24.29,0,-23.71,1.9,7.63,1.68,'pale',.29)
                    dome=[(0,-.3),(24.96,-.3)]+[(25*cos(a*pi/58),25*sin(a*pi/58)) for a in range(30)]
                    d.turn(0,0,dome,'gold',112)
                    for j in range(12):
                        a=(j+.5)*tau/12
                        rib=[(25.13*cos(a)*cos(k*pi/46),25.13*sin(a)*cos(k*pi/46),25.13*sin(k*pi/46)) for k in range(23)]
                        d.cord(rib,.91,'cast')
                    d.disk(0,0,24.91,5.57,2.28,'pale',.48)
                d.bar(0,-21.23,24.28,13.72,18.96,4.19,'pale',.67,r=2.76)
                d.bar(0,-22.45,26.41,10.,16.02,1.03,'iron',.28,r=1.7)
                d.bar(0,-23.46,27.09,.71,13.8,.49,'gold',.15)
                for j in range(3):
                    d.bar(0,-30.79-j*1.78,26.72+j*2.,14.91+j*1.19,1.87,4.95,'pale',.29)
                with d.frame(rz=side*deg(23)):
                    d.cord([(0.,25*sin(i*pi/42),25*cos(i*pi/42)) for i in range(20)],4.64,'iron')
                    for u in [-4.27,4.27]:
                        d.cord([(u,24.6*sin(i*pi/42),24.6*cos(i*pi/42)) for i in range(20)],.92,'pale')
                    with d.frame(0,21.,18.,rx=-deg(79)):
                        d.turn(0,0,[(0,-7.),(3.57,-7.),(4.46,4.),(4.7,16.7),
                                      (6.29,21.41),(6.64,25.),(0,25.)],'gold',56)
                        for z,r,w,m in [(-5,5.44,3.5,'bronze'),(4,4.74,1.5,'pale'),
                                          (14.3,5.16,1.79,'cast'),(18.5,6.41,1.5,'pale'),
                                          (22,6.89,3.6,'iron'),(24.57,7.02,1.61,'pale')]:
                            d.disk(0,0,z,r,w,m,.31,56)
                        d.disk(0,0,25.61,5.1,.74,'jade',.22,64)
    if d.solo:return
    d.star(0,55.,2.48,15.6,'pale',8,.316,.211,.571)
    d.ball(0,55.,5.76,3.41,'gold',.64)
    for x,y,r in [(-42.85,39.44,4.63),(36.,49.,4.12),(50.,29.,3.84),(-24.81,58.,2.6)]:
        d.star(x,y,2.34,r,'pale',4,.29,.21)
    for s in (-1,1):
        d.cord([(s*14.,33.,2.92),(s*5.3,49.12,2.92)],.64,'gold')


def block(d):
    # A ladder behind a fluted signal column, the enamelled spectacle plate
    # on its working pivot and a counterpoise linked by the long signal rod.
    with d.frame(-7.,0.,10.):
        d.bar(0,-60.74,0,59.1,6.07,16.,'cast',1.24,r=1.13)
        d.bar(0,-57.5,0,55.1,2.7,18.88,'pale',.61)
        d.bar(-.4,-52.36,0,35.2,8.36,13.44,'gold',.81)
        for x in [-12.,11.]:d.bolt(x,-52.1,6.76,2.,'steel',x*.12)
        for x in [9.,25.16]:
            d.bar(x,-19.31,-3.67,2.53,76.91,3.18,'gold',.51)
        for j in range(8):
            d.bar(17.08,-51.67+j*9.1,-3.3,16.4,1.96,2.11,'pale',.46)
        with d.frame(rx=-pi/2):
            d.turn(0,0,[(0,-52),(11.,-52),(11.,-45),(9.,-42),(8.61,-35.57),
                          (6.81,-31.42),(5.8,42),(6.72,47.),(6.72,50.),(4.,53.),(0,53.)],'gold',80)
            for j in range(12):
                a=j*tau/12
                d.cord([(*xy(6.7,a),-31.),(*xy(5.91,a),39.)],.51,'pale',8)
            for z,r,w,m in [(-47,11,3.7,'iron'),(-42.,10.,3.1,'pale'),
                             (-34,9.71,3.,'cast'),(-29.,8.,2.27,'pale'),
                             (32.,7.71,3.61,'cast'),(41.,8.51,3.91,'iron'),
                             (44.,9.11,2.34,'pale'),(48.78,9.31,3.97,'gold'),
                             (51,8.7,1.9,'pale')]:
                d.disk(0,0,z,r,w,m,.59)
            d.ball(0,0,58.,7.1,'gold',1.1,48)
            d.ball(0,0,66.,2.37,'pale',1.09,32)
        d.cord([(-20.,4.,6.),(-20.,-34.,6.),(-12.,-46.,6.)],.91,'silver')
        d.line(-21.,-34.,-1.,-38.,6.44,5.4,4.11,'cast',.91)
        d.bolt(-20.,-34.,8.53,2.47,'pale',.56)
        d.bar(0,8.,7.2,20.,28.,13.,'bronze',1.6,r=4.94)
        with d.frame(0,9.,14.,rz=deg(22.)):
            # A weighted tail and two coloured lenses on one hinged blade.
            d.prism([(-40,12.5),(-11.,12.5),(7.,9.),(70.,9.),(70.,-9.),
                     (6.,-9.),(-6.,-9.),(-21.,-28.),(-31.,-27.),
                     (-40.,-13.)],0,4.91,'cast',1.01)
            d.bar(35.,0,1.78,69.,20.77,4.11,'pale',.83,r=1.62)
            d.bar(35.,0,4.04,67.,17.18,1.79,'wine',.68,r=1.21)
            d.bar(52.,0,5.02,9.13,17.2,1.01,'ivory',.42)
            for x in [13.,65.]:
                for y in [-6.33,6.33]:d.ball(x,y,5.01,.87,'pale',.6,16)
            for x,y,r,m in [(-25.23,0.,12.8,'jade'),(-24.,-18.14,8.76,'wine')]:
                d.disk(x,y,3.,r,3.34,'iron',.74)
                d.bead(x,y,4.91,r-1.,1.24,'pale',72)
                d.ball(x,y,4.63,r-2.,m,.4,48)
            d.disk(0,0,5.,9.14,5.41,'gold',1.01)
            d.bead(0,0,7.4,7.12,.98,'pale')
            d.disk(0,0,7.7,5.43,3.16,'iron',.68)
            d.bolt(0,0,9.32,3.91,'pale',.417)


def blade(d):
    """A stamped vane with a swept root, varying attack and a rolled edge."""
    def skin(t,q,h=0):
        root=8.1-q
        tip=59.7-5.74*q*q-2.71*q
        radius=root+(tip-root)*t
        sweep=.43-.904*t+.147*sin(pi*t)
        spread=.211+.241*sin(pi*.77*t)+.049*t
        a=sweep+spread*q
        z=14.01+q*(3.4+3.14*t)+1.47*sin(t*pi)-1.84*q*q+.75*t+h
        return radius*cos(a),radius*sin(a),z
    u,v=18,36
    points=[skin(j/v,2*i/u-1,h) for h in [-2.12,0] for j in range(v+1) for i in range(u+1)]
    row=u+1
    half=row*(v+1)
    faces=[]
    for i in range(u):
        for j in range(v):
            a=j*row+i
            faces.extend([(a,a+row,a+row+1,a+1),
                          (a+half,a+half+1,a+half+row+1,a+half+row)])
    rim=list(range(row))+[i*row+u for i in range(1,v+1)]
    rim.extend(v*row+j for j in range(u-1,-1,-1))
    rim.extend(j*row for j in range(v-1,0,-1))
    for a,b in zip(rim,rim[1:]+rim[:1]):
        faces.append((a,b,b+half,a+half))
    d.mesh(points,faces,'gold',0,True)
    for side,m in [(-.978,'cast'),(.966,'pale')]:
        d.cord([skin(j/40,side) for j in range(41)],.78,m)
    d.cord([skin(1,j/20-1) for j in range(41)],.68,'pale')
    d.cord([skin(j/40,.59-.023*j,.18) for j in range(2,37)],.57,'cast')
    d.cord([skin(j/40,.645-.023*j,.19) for j in range(2,37)],.37,'pale')
    for t in [.28,.43,.58,.73,.88]:
        d.ball(*skin(t,.823,.26),.72,'pale',.78,16)


def vent(d):
    if not d.solo:
        # Bolted shroud on the badge. The loose rotor is shown on its own.
        for j in range(4):
            with d.frame(rz=(j+.5)*pi*.5):
                d.disk(65.,0,5.3,10.46,6.3,'cast',1.41)
                d.bolt(69.88,0,8.31,3.45,'pale',.81)
                d.bar(31.,0.,4.1,55.,8.46,3.,'iron',1.36)
        d.disk(0,0,2.81,63.1,2.,'pitch',.67,144)
        d.lip(0,0,7.56,62.44,6.61,9.24,'cast',1.11,144)
        d.bead(0,0,11.89,62.,1.67,'pale',144)
        d.bead(0,0,9.49,59.92,.86,'steel',144)
    d.disk(0,0,9.11,21.71,7.13,'iron',1.21,96)
    for i in range(5):
        with d.frame(rz=tau*(i+.37)/5):
            blade(d)
    d.disk(0,0,16.6,18.47,10.28,'cast',1.18,92)
    d.bead(0,0,21.56,17.14,1.25,'pale')
    d.disk(0,0,21.36,15.82,2.24,'iron',.51)
    for i in range(6):
        d.bolt(*xy(12.42,i*tau/6),22.57,1.61,'gold',i*.64)
    d.disk(0,0,23.17,8.89,5.64,'gold',1.03,8)
    d.ball(0,0,24.03,7.24,'pale',.527,40)
    d.disk(0,0,27.93,2.81,.96,'steel',.24,6)


def frost(d,r):
    # A cast sixfold snow rosette, fixed to the keystone.
    for i in range(6):
        with d.frame(rz=i*tau/6):
            d.line(.67,0,r,0,0,4.94,2.28,'iron',.45)
            d.line(.56,0,r+.12,0,1.36,3.48,2.82,'silver',.82)
            d.line(.82,.11,r-.12,.11,2.82,.55,.83,'ivory',.21)
            for sign in [-1,1]:
                d.line(.49*r,0.,.765*r,.27*r*sign,0.,3.94,1.67,'iron',.43)
                d.line(.49*r,0.,.765*r,.27*r*sign,1.28,2.88,2.72,'silver',.79)
            d.ball(r,0,1.57,2.11,'silver',.89,22)
    d.disk(0,0,2.11,.255*r,4.12,'silver',.61,6)
    d.disk(0,0,4.56,.14*r,1.26,'night',.37,6)


def insulate(d):
    # A pitched insulated roof, stepped ashlar courses, insulated doors,
    # loft vent and a silver ridge ornament.
    with d.frame(0,0,17.2,rx=deg(8.51),ry=-deg(6.),size=(1,1,.65)):
        d.prism([(-54.,-43.),(-54.,1.),(0,34.),(54.,1.),(54.,-43.)],
                0,37.49,'bronze',.64)
        for j in range(14):
            y=-38.4+j*4.94
            stop=min(53.8,(33.8-y)*1.68)
            if stop<2:continue
            start=-stop
            while start<stop-1.71:
                width=min((6.51 if j%2 else 12.67) if start==-stop else 12.67,stop-start)
                col='cast' if round(start/10.+j)%4 else 'copper'
                d.bar(start+width*.5,y,18.93,width-.32,4.59,1.27,col,.35)
                start+=width
        for x in [-53.,53.]:
            for j in range(8):
                y=-36.81+j*4.94
                start=-18.45
                while start<17.:
                    width=min((7.41 if j%2 else 13.11) if start==-18.45 else 13.11,18.45-start)
                    d.bar(x*1.031,y,start+width*.5,1.48,4.26,width-.39,'cast',.34)
                    start+=width
            d.bar(x,-21,0,4.12,44.98,39.12,'gold',.43)
            for j in range(7):
                d.bar(x,-38.1+j*6.15,20.12,7.02 if j%2 else 5.48,5.69,3.87,'gold',.53)
        for y,w,h,m in [(-43.,116,5.88,'cast'),(-39.6,112,2.76,'pale'),
                        (1.37,116,6.13,'gold'),(3.89,119,2.41,'pale')]:
            d.bar(0,y,0,w,h,42.1,m,.64)
        for s in [-1.,1.]:
            x=s*35.97
            d.bar(x,-20.,19.93,20.,21.,2.16,'gold',.67)
            d.bar(x,-20.,21.13,16.83,18.3,1.71,'iron',.43)
            for col in [-1,1]:
                d.bar(x+col*3.72,-20.,22.14,5.91,15.8,1.,'night',.27)
            d.bar(x,-20.1,22.89,1.18,16.62,1.59,'pale',.31)
            d.bar(x,-19.3,22.89,15.31,1.42,1.44,'cast',.22)
            d.bar(x,-31.2,21.38,21.94,3.,5.,'pale',.36)
            d.bar(x,-9.39,21.43,21.54,3.7,4.27,'pale',.46)
            with d.frame(0,35,0,rz=-s*deg(30.)):
                d.bar(35.2*s,0.,0,73.77,5.45,47.08,'iron',.74)
                d.bar(35.2*s,.01,24.,74.59,5.18,4.29,'gold',.64)
                d.bar(35.2*s,3.06,24.31,74.77,2.48,4.61,'pale',.44)
                d.bar(35.2*s,-3.74,22.26,72.31,1.63,3.64,'cast',.44)
                for j in range(8):
                    d.bar(s*(8*j+8.),3.19,0,.97,1.94,45.3,'steel',.34)
        d.bar(0,-24.,21.41,31.49,34.64,4.76,'iron',.67)
        d.bar(0,-23.31,23.7,27.63,32.79,2.17,'night',.64)
        for s in (-1,1):
            x=s*7.12
            d.bar(x,-23.29,25.01,12.17,31.41,1.93,'cast',.61)
            for j in range(4):
                d.bar(x+(j-1.5)*2.82,-23.18,26.1,2.51,29.98,1.21,'bronze',.2)
            d.line(s*1.48,-9.28,s*12.21,-36.74,26.93,2.,1.76,'gold',.37)
            d.bar(s*16.1,-22.,23.8,4.8,36.65,6.8,'pale',.6)
            d.bolt(s*3.,-22.41,26.9,1.15,'silver',s*.8)
        d.bar(0,-4.7,23.77,39.4,5.91,7.12,'gold',.84)
        d.bar(0,-42.2,25.,39.,4.21,13.74,'pale',.67)
        d.disk(0,10.71,20.78,8.73,2.91,'iron',.63)
        d.bead(0,10.71,22.47,8.41,1.39,'pale')
        for y in [-4.,-.13,3.74]:
            d.bar(0,10.71+y,22.46,12.91,1.41,1.62,'gold',.35)
        d.bar(0,35.12,21.24,7.,13.,7.,'cast',.61)
        with d.frame(0,46.17,26.29):
            frost(d,23.56)
