"""Five-detent controller for the Northern Railway's dispatcher.

The flywheel centre, brass quadrant and claret plunger remain free for the
animated and localised parts of the controls. Units are logical screen pixels.
"""

from math import acos, copysign, cos, pi, sin, tau

STOPS = (133., 184., 235., 286., 337.)


def _circle(x, y, r, a):
    return x+r*cos(a), y+r*sin(a)


def _bend(a, b, c, d, n=14):
    """Cubic bend running from a to d."""
    def at(t):
        u=1.-t
        return tuple(u*u*u*v+3.*u*u*t*w+3.*u*t*t*x+t*t*t*y
                     for v,w,x,y in zip(a,b,c,d))
    return [at(i/n) for i in range(n+1)]


def _loop(x,y,w,h,r,n=9):
    pts=[]
    for k,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        p=x+sx*(w*.5-r)
        q=y+sy*(h*.5-r)
        pts.extend(_circle(p,q,r,(k-1+i/n)*pi*.5) for i in range(n+1))
    return pts


def _loft(t,rows,mat,solid=False,smooth=True):
    """Continuous sections for shaped mouldings, drawbars and turned sleeves."""
    n=len(rows[0])
    size=n*len(rows)
    faces=[]
    for k in range(len(rows)-int(solid)):
        a=k*n
        b=((k+1)*n)%size
        faces.extend((a+j,a+(j+1)%n,b+(j+1)%n,b+j) for j in range(n))
    if solid:
        faces.extend((tuple(reversed(range(n))),tuple(range(size-n,size))))
    t.raw([p for row in rows for p in row],faces,mat,smooth=smooth)


def _moulding(t,x,y,w,h,r,sections,mat):
    _loft(t,[[(u,v,z) for u,v in _loop(x,y,w-d*2,h-d*2,r-d)]
             for d,z in sections],mat)


def _shaft(t,x,y,z,sections,mat,n=28):
    rows=[[(x+u,y+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]
          for u,r in sections]
    _loft(t,rows,mat,True)


def _sleeve(t,x,y,z,w,r,mat='brass',b=.54,n=28):
    h=w*.5
    _shaft(t,x,y,z,[(-h,r-b),(-h+.3*b,r-.3*b),(-h+b,r),
                     (h-b,r),(h-.3*b,r-.3*b),(h,r-b)],mat,n)


def _casting(t):
    # The upper arris blends into the pump on the left. A cast ogee shoulder
    # rises around the push button. The deeper lower foot continues offscreen.
    crown=_bend((345,17),(368,17),(365,7),(393,7))
    crown+=_bend((393,7),(404,7),(413,12),(419,12))[1:]
    crown+=_bend((419,12),(442,12),(439,2.8),(459,2.8))[1:]
    crown+=[(918-x,y) for x,y in reversed(crown[:-1])]
    pts=_bend((49,8),(90,3),(89,17),(119,17))+crown[:-3]
    pts+=[(570,17),(570,114.5),(54,114.5)]
    pts+=_bend((54,114.5),(26,114),(3,91),(3,61))[1:]
    pts+=_bend((3,61),(3,33),(24,10),(49,8))[1:-1]
    t.polygon(pts,3.67,7.34,'black',1.91)
    t.wire([(x,y,5.6) for x,y in crown[1:-4]],1.64,'bronze')
    t.wire([(x,y+1.38,7.38) for x,y in crown[4:-4]],.63,'bright')
    t.box(226,23,7.14,283,6,2.1,'bronze',.98)
    t.box(232,25,8.2,263,1.32,.96,'bright',.37)
    t.box(326,106.81,7.37,488,15.65,3.89,'wood',1.7)
    t.box(322,100.12,8.73,496,2.76,2.6,'bronze',.93)
    t.box(322,101.,10.02,496,.81,.76,'bright',.31)
    t.box(322,109.45,9.61,496,3.42,2.21,'black',.9)
    t.box(322,108.23,10.46,496,.83,.93,'brass',.37)
    for x in (107,361,554):
        t.plate(x,101,9.63,11.9,23.,3.5,'iron',2.4,1.14)
        t.screw(x,104.7,11.38,2.65,'brass',x*.151)


def _wheel(t):
    x,y=56.,59.
    # Fixed iron bolster and its two bright bearing seats.
    t.round(x,y,4.31,53.91,8.62,'black',2.15,128)
    t.lathe(x,y,[(53.35,5.9),(53.35,7.9),(52.98,9.2),(51.91,10.27),
                 (50.15,10.71),(49.81,10.3),(49.65,8.1),(48.5,6.2)],'bronze',128)
    t.ring(x,y,10.62,51.03,.74,'bright',116)
    t.lathe(x,y,[(50,7.8),(49.88,9.6),(49.21,10.22),(47.96,10.56),
                 (43.04,10.56),(41.91,10.05),(40.93,7.8)],'teal',116)
    t.ring(x,y,10.13,42.56,.86,'brass',116)
    t.ring(x,y,9.4,40.71,1.02,'black',116)
    for j in range(4):
        a=(j+.5)*pi/2
        u,v=_circle(x,y,46.28,a)
        t.round(u,v,10.42,3.73,.97,'bronze',.39,28)
        t.screw(u,v,10.85,3.06,'steel',a*.44+.25)
        for zone in (-1,1):
            c=a+zone*.182
            d=a+zone*.56
            t.arc(x,y,10.53,46.3,min(c,d),max(c,d),.71,'brass',16)
            u,v=_circle(x,y,46.3,c)
            t.knob(u,v,10.55,.86,'bright',.61)

    # The grip's shallow diagonal cut runs over the shoulder of the spinning
    # bell. Separate lands catch the light even in a small orthographic bake.
    t.lathe(x,y,[(39.8,7.9),(39.9,10.8),(39.46,12.4),(38.83,13.12),
                 (37.51,14.39),(31.83,19.22),(30.59,20.08),(28.8,19.16),
                 (25.,17.),(25.,7.9)],'bronze',128)
    t.ring(x,y,12.47,39.13,.85,'bright',114)
    t.ring(x,y,13.35,38.21,.49,'black',114)
    slope=[(38.25,13.45,.0),(38.13,14.8,.004),(37.5,15.81,.012),
           (33.29,20.15,.055),(32.37,20.51,.06),(31.7,19.36,.061),
           (31.65,17.61,.061),(37.7,12.41,0.)]
    for j in range(50):
        a=j*tau/50
        rows=[]
        for offset,h in [(-.047,-.83),(-.033,.0),(.027,.0),(.048,-.83)]:
            rows.append([(*_circle(x,y,r,a+skew+offset),z+h) for r,z,skew in slope])
        _loft(t,rows,'brass',True,False)
    t.lathe(x,y,[(32.2,16),(32.28,19.43),(31.89,20.6),(31.,21.35),
                 (30.1,21.52),(29.71,21.21),(29.37,19.8),(29.1,16.)],'bright',122)
    t.round(x,y,17.81,30.1,5.86,'black',1.36,112)
    t.ring(x,y,20.91,28.41,.57,'bronze',112)
    t.lathe(x,y,[(27.43,20.02),(27.26,21.6),(26.91,22.39),(25.,23.36),
                 (23.24,23.58),(22.81,23.29),(22.45,20.11)],'brass',112)
    t.ring(x,y,23.36,23.71,.59,'bright',112)
    t.round(x,y,21.13,22.76,2.63,'black',.97,104)
    rows=[]
    for r,z in [(22.52,21.97),(22.51,22.46),(22.12,22.97),(20.3,23.44),
                (17.9,23.88),(14.15,24.32),(10.6,24.59),(7.,24.76),(4.1,24.82)]:
        rows.append([(*_circle(x,y,r,tau*i/96),z) for i in range(96)])
    _loft(t,rows,'black',True)


def _copper_feed(t):
    # The curved oil feed sits in two shoulder castings. Its retaining clips
    # show the nickel washers against a darker brazed seam.
    path=_bend((95,31.5,4.),(97,17,11),(102,13.8,11),(115,13.8,11))
    path+=_bend((355,13.8,11),(365,13.8,11),(369,20,7),(376,33,4))
    t.wire(path,3.56,'copper')
    for x,y,angle in [(100.,19.,.5),(365.98,16.76,-.66)]:
        t.plate(x,y+1.27,9.2,11.64,10.84,7.74,'iron',2.96,1.32,angle)
        t.plate(x,y+.2,12.1,11.83,6.9,4.1,'bronze',2.32,.82,angle)
        t.screw(x,y,14.17,2.07,'bright',-angle)
    for x in (120,350):
        t.plate(x,20,8.44,13.,20.,4.4,'black',3.6,1.5)
        _sleeve(t,x,13.8,11,13,5.72,'bronze')
        _sleeve(t,x,13.8,11,8.46,6.03,'brass',.83,8)
        for side in (-1,1):
            _sleeve(t,x+side*7.9,13.8,11,2.5,4.3,'bright')
            _sleeve(t,x+side*10.6,13.8,11,1.12,3.84,'black',.26)
    for x in (173.,297.):
        t.plate(x,16,8.04,8.4,16.3,6.5,'iron',2.8,1.14)
        t.plate(x,15.6,13.4,5.2,15.6,4.3,'brass',1.8,.91)
        t.screw(x,20.5,15.55,1.92,'steel',.47)
    # Small inspection plug with a slotted brass oil filler.
    t.plate(235,19,9.4,27,11.7,4.8,'bronze',3.71,1.28)
    _sleeve(t,235,13.8,11,35.1,4.95,'bronze')
    for s in (-1,1):
        _sleeve(t,235+15*s,13.8,11,2.4,5.66,'bright')
        _sleeve(t,235+11*s,13.8,11,2.8,6.28,'brass')
    t.round(235,13.8,11.21,10.96,7.31,'black',1.67)
    t.ring(235,13.8,14.55,9.23,1.24,'bronze')
    t.round(235,13.8,15.23,7.88,2.96,'brass',.72,8)
    t.screw(235,13.8,16.71,5.08,'steel',.91)


def _gate_edge(h,r):
    points=[(119.,66-h)]
    a=acos(h/r)
    for x in STOPS:
        points.extend(_circle(x,66.,r,-pi*.5+a*(i/6.-1.)) for i in range(13))
    points.append((351.,66-h))
    return points


def _gate(h,r):
    """Five circular clearances milled into the sides of a straight keyway."""
    points=_gate_edge(h,r)
    right=[_circle(351.,66,h,pi*(j/16.-.5)) for j in range(1,16)]
    return (points+right+[(x,132.-y) for x,y in reversed(points)]
            +[(470.-x,132.-y) for x,y in right])


def _surround(rx,ry):
    # Mill the outer casting and the internal gate on matching sections. The
    # screw pockets have squarer ends than the through slot they protect.
    points=[(x,66.-ry) for x,y in _gate_edge(5.,7.)]
    def power(v):
        return copysign(abs(v)**.695,v)
    right=[(351.+rx*power(sin(pi*j/16)),66.-ry*power(cos(pi*j/16))) for j in range(1,16)]
    return (points+right+[(x,132.-y) for x,y in reversed(points)]
            +[(470.-x,132.-y) for x,y in right])


def _selector(t):
    t.plate(235,57.45,8.63,265.7,69.3,4.35,'iron',9.51,1.64)
    t.plate(235,41.,10.28,259.,31.4,2.72,'teal',6.68,1.02)
    _moulding(t,235,40.1,259.1,28.2,7.4,
              [(0,9.77),(0,11.25),(.39,12.31),(1.57,12.55),
               (2.04,12.19),(2.32,11.4),(2.35,9.92)],'brass')
    for x in (158.5,209.5,260.5,311.5):
        t.polygon([(x,31.6),(x+1.04,39.8),(x,48.21),(x-1.04,39.8)],11.82,.73,'bronze',.193)
        t.knob(x,39.8,12.01,1.36,'brass',.43)
    # A stepped cast surround, dark lining, machined slot and burnished lip.
    t.plate(235,65.87,11.11,262.1,32.21,3.11,'black',9.21,1.31)
    t.polygon(_gate(6.19,8.95),12.65,.29,'ebony')
    def outer(rx,ry,z):
        return [(x,y,z) for x,y in _surround(rx,ry)]
    def inner(h,r,z):
        return [(x,y,z) for x,y in _gate(h,r)]
    _loft(t,[outer(13.82,14.99,11.61),outer(13.82,14.99,14.82),
             outer(13.28,14.52,15.66),outer(12.6,13.88,16.07),
             outer(11.2,12.68,16.12),inner(5.16,7.93,15.92),
             inner(5.01,7.69,15.1),inner(5.01,7.69,12.31)],'bronze')
    _loft(t,[outer(12.17,13.52,15.64),outer(12.14,13.44,16.55),
             outer(11.83,13.13,17.06),outer(11.22,12.84,17.35),
             outer(10.55,12.59,17.39),inner(6.54,8.94,17.39),
             inner(5.96,8.49,17.2),inner(5.21,7.82,15.57)],'brass')
    _loft(t,[[(x,y,z) for x,y in _gate(h,r)] for h,r,z in
             [(6.44,8.81,17.),(6.44,8.81,17.54),(6.07,8.52,18.07),
              (5.53,8.11,18.14),(4.64,7.22,17.81),(4.19,6.85,17.11)]],'steel')
    _loft(t,[[(x,y,z) for x,y in _gate(h,r)] for h,r,z in
             [(5.16,7.66,12.48),(5.16,7.66,16.41),(4.55,7.04,17.91),
              (3.74,6.21,17.08),(3.61,6.14,15.93),(3.61,6.14,12.54)]],'black')
    for x in (109.98,360.02):
        t.screw(x,66.,17.39,2.13,'steel',x*.89)
    # Enamel-filled major divisions and narrow registration cuts.
    for i in range(-1,22):
        x=133.+i*10.2
        if i%5==0:
            t.polygon([(x-2.31,53.63),(x+2.31,53.63),(x,57.03)],17.47,.4,'black',.096)
            t.polygon([(x-1.84,78.31),(x+1.84,78.31),(x,75.6)],17.47,.4,'black',.096)
        else:
            t.box(x,55.33,17.46,.98,3.31,.33,'black',.09)
            t.box(x+.68,55.33,17.51,.32,3.18,.26,'bright')
            t.box(x,76.8,17.44,.86,2.58,.28,'black')


def _leadscrew(t):
    t.plate(235,90.03,8.6,253.7,21.8,3.2,'iron',6.5,1.34)
    t.plate(235,90.,10.21,239.3,15.86,2.1,'ebony',5.,.88)
    _moulding(t,235,90.,242.5,17.71,6.,
              [(0,9.7),(0,11.07),(.5,11.65),(1.92,11.83),(2.6,10.6),(2.6,9.7)],'bronze')
    _sleeve(t,235,90.,13.3,223.,2.72,'iron')
    # One continuous trapezoidal thread, sitting just below the gate.
    pitch=5.37
    turns=39
    rows=[]
    for k in range(turns*20+1):
        a=tau*k/20
        x=235+pitch*(k/20-turns*.5)
        rows.append([(x+u,90.+r*cos(a),13.3+r*sin(a)) for u,r in
                     [(-1.97,2.41),(-1.11,3.99),(-.69,4.21),(.81,4.21),
                      (1.23,3.88),(1.87,2.41)]])
    _loft(t,rows,'steel',True,False)
    for side in (-1,1):
        x=235+side*110
        t.plate(x,90,12.11,22.8,16.2,7.1,'black',3.2,1.29)
        _sleeve(t,x,90,13.3,14.85,6.36,'brass',.82)
        _sleeve(t,x-side*9.4,90,13.3,4.48,5.42,'bronze',.77)
        _sleeve(t,x-side*12.4,90,13.3,1.63,4.69,'bright',.39)
        _sleeve(t,x+side*8.4,90,13.3,2.69,6.77,'bronze',.51)
        _sleeve(t,x+side*9.72,90,13.3,1.12,6.32,'bright',.33)
        t.screw(x,90,19.52,2.24,'steel',side*.36)
        t.screw(x+side*13.7,90,10.39,2.16,'brass',side*.86)


def _plunger(t):
    x,y=459.,59.
    # Heavy stepped escutcheon for a wide, separately sliding enamel cap.
    t.plate(x,y,8.29,195.,89.4,6.4,'black',17.26,2.41)
    _moulding(t,x,y,193.57,85.7,17.11,
              [(0.,9.),(0.,11.71),(.68,12.68),(1.95,13.15),(4.11,13.58),
               (5.9,12.14),(6.3,9.9)],'bronze')
    _moulding(t,x,y,188.65,80.86,14.66,
              [(0.,12.62),(.29,13.55),(1.1,14.32),(2.86,14.73),
               (3.5,13.59),(3.81,11.7)],'bright')
    t.plate(x,y,12.83,183.,75.41,6.3,'ebony',12.81,2.3)
    t.plate(x,y,15.87,177.7,68.9,4.28,'leather',11.6,1.52)
    _moulding(t,x,y,175.9,68.,12.25,
              [(0.,15.53),(0.,18.62),(.63,19.68),(2.41,20.56),
               (4.92,21.12),(5.35,19.86),(5.51,16.5)],'bronze')
    # The last sections make a very shallow convex crown. This catches a long
    # window reflection at the shoulder and leaves the title area unbroken.
    cap=[]
    for w,h,r,z in [(171.2,63.2,10.1,17.2),(171.2,63.2,10.1,20.19),
                    (170.45,62.45,9.91,21.75),(168.9,60.9,9.46,22.79),
                    (166.33,58.33,8.94,23.62),(162.7,54.7,7.11,24.11),
                    (156.18,48.31,6.,24.46),(140.,42.,5.,24.78),
                    (108.,31.,3.,25.14),(68.,19.,2.,25.36),(35.,8.,1.,25.42)]:
        cap.append([(u,v,z) for u,v in _loop(x,y,w,h,r,10)])
    _loft(t,cap,'red',True)
    for w,h,r,z,d in [(161.,52.9,7.,24.23,.57),(158.42,50.32,5.71,24.29,.26)]:
        t.wire([(u,v,z) for u,v in _loop(x,y,w,h,r)],d,'brass',True)
    # Side clamps carry the two hinge bolts. The dynamic label fits inside
    # x=383..535, y=40..78 even at the rounded corners.
    for s in (-1,1):
        for j in (-1,1):
            u=x+s*87.5
            v=y+j*34.86
            t.round(u,v,13.22,4.81,3.43,'bronze',.89,36)
            t.screw(u,v,14.94,3.48,'steel',s*j*.73-.17)
        t.plate(x+s*91.6,y,13.17,7.91,36.23,6.51,'iron',3.16,1.46)
        t.box(x+s*91.6,y,16.29,3.11,23.9,.95,'brass',.4)
        for j in (-1,1):
            t.screw(x+s*91.6,y+j*11.95,16.46,2.01,'bright',.81)
    # Swept leaf volutes and the fluted boss of the cast crown.
    for s in (-1,1):
        t.wire([(459+s*u,v,7.88) for u,v in
                _bend((8,11.4),(29,17.9),(49,11.7),(65.8,12.14))],.93,'brass')
        t.wire([(459+s*u,v,7.81) for u,v in
                _bend((26,13.9),(42,17.2),(58,14.3),(69.,14.91))],.47,'bright')
        t.plate(459+s*66,14.76,8.35,16.65,10.21,5.51,'iron',4.,1.38)
        t.screw(459+s*66,14.11,11.13,3.22,'brass',s*.73)
    t.round(459.,11.48,8.38,8.01,4.2,'bronze',1.53,52)
    t.ring(459.,11.48,10.58,6.38,1.,'bright')
    t.round(459.,11.48,10.51,5.42,2.21,'teal',.75)
    t.polygon([(459.,7.23),(461.53,11.48),(459.,15.73),(456.47,11.48)],
              11.98,1.57,'bright',.53)
    # Edge ferrule and the narrow copper return on the cabinet seam.
    t.box(563.08,61.,7.8,12.80,81.,7.5,'iron',1.91)
    t.wire([(563.08,21.,11.2),(563.08,106.,11.2)],3.1,'copper')
    for v in (25.,95.):
        t.plate(563.08,v,12.5,12.1,9.1,6.1,'bronze',2.4,1.24)
        t.screw(563.08,v,15.61,2.41,'bright',.43)


def build(t):
    _casting(t)
    _copper_feed(t)
    _wheel(t)
    _selector(t)
    _leadscrew(t)
    _plunger(t)
