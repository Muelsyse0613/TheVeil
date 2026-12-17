"""Thirty-day chapter ring, the port name and a shuttered station calendar."""
from math import sin,cos,pi
TAU=2.*pi

def acanthus(t,x,y,z,d):
    for i in range(2):
        points=[]
        for j in range(33):
            f=j/32
            a=(.52+f*1.46)*TAU;r=(1.-.91*f)*(5.1-i)
            points.append((x+d*(5+i*17+cos(a)*r),y+sin(a)*r,z))
        t.wire(points,.71,'brass')
    t.wire([(x+d*(3+j*.84),y+3.-5.*sin(j*pi/25),z+.2) for j in range(37)],.66,'bright')
    for i in range(4):
        q=x+d*(31.2-i*3.38)
        t.plate(q,y+i*.85+2,z,5.2,1.83,.96,'brass',.79,.23,d*(.51-i*.19))

def bed(t,mirror=False):
    # Both housings share a rolled edge but the finish on the escutcheons differs.
    def X(x):return 326.-x if mirror else x
    def side(pts):return [(X(x),y) for x,y in pts]
    shape=[(-4,-4),(300,-4),(300,4),(310,15),(313,24),(314,56),(303,69),(284,72),(275,81),(256,82),(234,77),(197,78),(187,82),(163,82),(151,79),(101,79),(85,87),(53,93),(21,86),(14,78),(-4,75)]
    t.polygon(side(shape),3,6,'wood',1.84)
    t.polygon(side([(x-1,y-3.2) for x,y in shape]),7.25,3.2,'bronze',1.12)
    t.plate(X(154),32.5,8.32,266,81,6.4,'iron',16.,2.4)
    t.plate(X(152),32.5,11.3,265,78,3.2,'brass',15.3,1.16)
    t.plate(X(152),32.7,12.4,260,74,4.3,'black',14.,1.71)
    for j in [0,1]:
        y=18.5 if not j else 48.3
        h=29.5 if not j else 28.5
        t.plate(X(180.),y,14.75,162.,h+1.48,3.1,'bronze',4.,1.2)
        t.plate(X(180.),y+.23,15.4,159.1,h,.98,'bright',3.67,.39)
        t.plate(X(180.),y+.46,15.86,157.2,h-1.72,1.18,'teal' if not j else 'black',3.,.52)
    for j in range(4):
        t.screw(X(103.+j%2*154.),8.4+49.32*(j//2),16.1,1.97,'brass',j*1.64)
    # Domestic inlay and scalloped bottom lip.
    t.wire([(X(68),71,6),(X(242),71,6),(X(297),65,6)],2.6,'copper')
    for x in [115.,135.,211.,245.]:
        t.plate(X(x),72,8,6,7.7,5.,'bright',1.1,.72)
        t.screw(X(x),72,10.26,1.53,'black')
    acanthus(t,X(168),70,15.17,1. if mirror else -1.)
    acanthus(t,X(192),70,15.17,-1. if mirror else 1.)
    # A skeletonised winding train, exposed on the inner end of the cabinet.
    for x,y,r in [(266.,53.,19.2),(284.,61.,14.3),(297.,26.,21.2)]:
        t.gear(X(x),y,8,r,3.75,'bronze',21)
        t.round(X(x),y,10,r*.713,3.4,'black',.76)
        for j in range(6):
            u=j*pi/3.
            t.box(X(x+r*.42*cos(u)),y+r*.42*sin(u),12.,r*.75,2.,1.9,'brass',.48,-u if mirror else u)
        t.ring(X(x),y,11.1,r*.77,1.48,'brass')
    s=X(287);v=36
    t.round(s,v,12.1,27.,5.,'black',1.77)
    t.round(s,v,15.2,26.,4.,'bronze',1.33)
    t.round(s,v,17.15,23.,2.3,'teal',.71)
    t.ring(s,v,18.63,21.8,1.3,'bright')
    t.round(s,v,18.,19.,2.,'black',.71)
    t.ring(s,v,19.,15.8,.43,'bronze')
    for j in range(20):
        a=j*TAU/20
        t.box(s+24.1*cos(a),v+24.1*sin(a),17.2,2.1,.84,.81,'bright',.19,a)

def dial(t,x,y,atmosphere=False):
    t.round(x,y,8.6,49.,14.,'black',2.6,112)
    t.gear(x,y,14.23,47.7,8.,'bronze',104)
    t.round(x,y,16.2,44.2,9.9,'brass',2.5,112)
    t.round(x,y,21.1,41.4,2.6,'black',1.16,112)
    t.ring(x,y,21.53,42.7,.92,'bright',116)
    for j in range(8):
        a=(j+.5)*pi*.25
        t.screw(x+39.67*cos(a),y+39.67*sin(a),22.3,1.83,'steel',a+.31)
    t.ring(x,y,22.25,36.23,1.74,'brass',114)
    t.ring(x,y,22.53,34.51,.52,'bright',114)
    t.round(x,y,22.48,34.35,1.38,'ivory',.43,128)
    if atmosphere:return
    for j in range(60):
        a=j*TAU/60
        r=29.7 if j%5 else 28.47
        t.box(x+r*cos(a),y+r*sin(a),23.27,2.79 if j%5 else 5.7,.71 if j%5 else 1.5,.19,'black',.024,a)
    for r,b,m in [(32.,.45,'black'),(26.,.26,'bronze'),(14.01,.31,'brass'),(12.52,.417,'bronze')]:
        t.ring(x,y,23.31,r,b,m)
    t.gear(x,y,23.7,11.4,.87,'brass',26)
    t.round(x,y,24.41,8.,.81,'teal',.39)
    t.ring(x,y,24.98,7.14,.52,'bright')
    t.round(x,y,25.1,2.,1.22,'bronze',.44,32)

def build(t):
    bed(t)
    dial(t,53.,49.)
