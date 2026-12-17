"""Four linked stores registers for Tianmu's brass dispatch desk, 716 x 95.

The enamel nameplates, icon wells and curved drums are intentionally blank.
The HUD supplies living type over the rendered, stationary mechanism.
"""
from math import asin, cos, sin, pi, tau

PITCH = 170
HEADS = [18+i*PITCH for i in range(4)]


def _turn(t, x, y, z, profile, mat, angle=0., n=20):
    """Solid turned part about an axis in the dial plane, axial distance/radius."""
    a,b = cos(angle),sin(angle)
    verts, faces = [],[]
    for station, r in profile:
        for i in range(n):
            h = tau*i/n
            u = r*cos(h)
            verts.append((x+station*a-u*b,y+station*b+u*a,z+r*sin(h)))
    for row in range(len(profile)-1):
        base = row*n
        for i in range(n):
            j = base+(i+1)%n
            faces.append((base+i,j,j+n,base+n+i))
    end = len(verts)-n
    faces.extend((tuple(reversed(range(n))),tuple(range(end,end+n))))
    t.raw(verts, faces, mat, smooth=True)


def _bezel_sector(t, x, y, profile, a0, a1, mat, n=84):
    """Open C collar, including both cut ends where it abuts the roller case."""
    verts, faces = [],[]
    m = len(profile)
    for k in range(n+1):
        a = a0+(a1-a0)*k/n
        for i,(r,z) in enumerate(profile):
            verts.append((x+r*cos(a),y+r*sin(a),z))
            if k<n:
                j = k*m+(i+1)%m
                faces.append((k*m+i,j,j+m,k*m+i+m))
    faces.extend((tuple(reversed(range(m))),tuple(range(m*n,m*(n+1)))))
    t.raw(verts, faces, mat, smooth=True)


def _corners(cx, cy, w, h, radius, n=6):
    """Clockwise outline, starting at the top of the upper right corner."""
    for i,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        for j in range(n+1):
            a = (i-1+j/n)*pi*.5
            yield (cx+sx*(w*.5-radius)+radius*cos(a),
                   cy+sy*(h*.5-radius)+radius*sin(a))


def _window_lip(t, x, y, w, h, r, profile, mat):
    """A continuous hollow milled surround. Widths are measured from the sight."""
    verts,faces = [],[]
    for offset,z in profile:
        pts = list(_corners(x,y,w+2*offset,h+2*offset,r+offset))
        verts.extend((a,b,z) for a,b in pts)
    n = len(pts)
    for k in range(len(profile)):
        a = k*n
        b = ((k+1)%len(profile))*n
        for i in range(n):
            j = (i+1)%n
            faces.append((a+i,b+i,b+j,a+j))
    t.raw(verts,faces,mat)


def _pinstripe(t, x, y, z, w, h, r, d, mat):
    t.wire([(a,b,z) for a,b in _corners(x,y,w,h,r)],d,mat,True)


def _casting(t):
    # The body is cast in one piece, the scallops sheltering the takeoff gears.
    cheek = [(8,-4),(8,3),(3,8),(3,22),(.9,26),(.9,53),(4,57),
             (4,65),(11,73),(17,77)]
    skirt = []
    for x in HEADS:
        skirt.extend((x+u,v) for u,v in [
            (3,77),(12,82),(22,85),(43,85),(53,82),(64,82),(71,84),
            (102,84),(110,82),(117,82),(124,88),(130,91),(138,91),
            (145,88),(153,84),(162,82),(168,77)])
    t.polygon(cheek+skirt+[(716-u,v) for u,v in reversed(cheek)],2.4,4.8,"black",.9)
    t.wire([(x,y-1.6,4.7) for x,y in skirt],.74,"bronze")
    t.plate(358,36.4,5.1,701,78.8,3.3,"wood",9,.85)
    t.plate(358,37.8,6.15,694,67,3.7,"iron",9,1.3)
    # Paired continuous supply lines behind the four independently removable heads.
    t.box(358,.3,7.7,691,5.9,4.5,"black",1.14)
    t.wire([(11,2,8.7),(705,2,8.7)],1.5,"bronze")
    t.wire([(10,4.6,8.2),(706,4.6,8.2)],.72,"bright")
    t.wire([(12,74,7.2),(704,74,7.2)],1.44,"copper")
    _turn(t,358,78.3,9.4,[(-337,1.35),(-336.5,1.8),(336.5,1.8),(337,1.35)],"steel")
    for x in (16,184.3,354.3,524.3,700):
        t.plate(x,2.8,9.3,8.6,11,4,"brass",2,.74)
        t.screw(x,2.25,11.3,1.8,"steel",-.4)


def _column(t, x, side):
    # Turned end cheeks. Grooves pick up alternating silver and copper glints.
    t.plate(x,38.5,8.2,14.4,62,8.4,"bronze",6,1.5)
    t.plate(x,38.5,11.7,12.5,57,6.2,"iron",4,1.18)
    _turn(t,x,37,14.8,[(-20,4),(-19,4.4),(-17.5,4.5),(-17,3.9),
                            (-14,3.3),(13,3.3),(17,3.9),(17.5,4.6),(20,4.6)],"wood",pi*.5)
    for a in (-1,1):
        _turn(t,x,37+17*a,14.8,[(-3.3,3.4),(-3.1,4.8),(-2.1,4.8),(-1.5,4.4),
                                   (.9,4.4),(1.3,4.7),(2.1,4.7),(2.4,3.6)],"brass",pi*.5)
        t.round(x,37+25*a,14.6,6.25,5.2,"black",.94,40)
        t.ring(x,37+25*a,17.15,4.8,1.1,"brass",40)
        t.screw(x,37+25*a,17,3.1,"steel",.5+side*a*.44)
    for dx in (-2.3,0,2.3):
        t.wire([(x+dx,24.5,17.6-.19*dx*dx),(x+dx,49.5,17.6-.19*dx*dx)],.49,"bright")
    # A rolled lower horn projects into the cutaway in the base.
    x0 = x+side*3.2
    t.wire([(x0,62,12),(x0,66,11),(x0+side*3,70,10),
            (x0+side*8,72.5,9),(x0+side*15,74,8)],1.55,"brass")
    # Bearing housing overlaps the turned shoulder of the drive shaft.
    x1 = x+side*12.36
    t.polygon([(x1+side*u,v) for u,v in [(-9,63),(2,66),(8,74),(7,82),
                (0,83),(-6,80),(-8,72)]],7.34,5.94,"black",1.18)
    t.plate(x1,75.23,10.54,10.7,13.8,6.28,"bronze",4.19,.96)
    t.plate(x1,75.6,13.97,8.1,10.2,2.22,"brass",3.25,.86)
    t.screw(x1,76.54,15.02,2.59,"steel",side*.68)
    _turn(t,x1+side*6.82,78.3,9.4,[(-2.28,2.1),(-1.91,2.73),(-1.2,3.02),
                                    (1.3,3.02),(1.86,2.57),(2.34,2.14)],"brass")


def _head_case(t, x):
    mx = x+81
    t.plate(mx,39.6,8.95,161,70.8,5.3,"black",8.2,1.3)
    t.plate(mx,39.5,10.58,158.9,68.2,4.2,"bronze",7.4,1.13)
    t.plate(mx,39.45,11.73,156.4,65.9,3.36,"teal",6.2,1.18)
    _pinstripe(t,mx,39.6,13.35,153.1,62.8,4.6,.43,"brass")
    # A dark, softly dished cartouche. No engraving enters the live text box.
    t.plate(x+104,22.9,13.41,89.9,21.1,2.8,"black",5.3,.9)
    t.plate(x+104,22.9,14.43,87.7,19.25,1.8,"teal",4.8,.7)
    _pinstripe(t,x+104,22.9,15.2,88.6,19.8,4.6,.46,"brass")
    for k in (-1,1):
        px = x+104+48.7*k
        t.round(px,22.8,13.62,3.7,1.68,"bronze",.41,28)
        t.screw(px,22.8,14.38,2.32,"steel",.22+k*.79+x*.04)
    # Two sweeps of fine damascening over the name, finished with a centre stud.
    for s in (-1,1):
        t.wire([(x+104+s*u,v,13.58) for u,v in [
            (5,10.8),(11,10.15),(28,10.15),(34,9.4),(48,9.4)]],.52,"brass")
        t.polygon([(x+104+s*u,v) for u,v in [(3,11.1),(12,8.78),(17,9.1),(10,11.26)]],
                  13.84,.79,"bright",.18)
    t.knob(x+104,10.4,13.39,1.42,"bright",.45)
    # Corner studs on the cast body, deliberately staggered screw slots.
    for u,v in [(8.9,11.6),(9.5,66.4),(154.2,10.9),(154.6,70.5)]:
        t.screw(x+u,v,13.39,1.75,"brass",.73*(u+v+x))


def _well(t, x, index):
    cx,cy = x+33,40
    # Clear aperture diameter 45.3. A turned brass collar is split on the
    # right, where the two registration windows come almost tangent to it.
    t.round(cx,cy,14.12,24.5,2.1,"black",.68)
    t.round(cx,cy,15.05,23.1,1.2,"ebony",.46)
    t.lathe(cx,cy,[(22.65,14.9),(25.03,14.9),(25.03,18.1),(24.82,18.71),
                   (24.36,19.1),(23.2,19.1),(22.86,18.6),(22.65,17.95)],"brass")
    t.ring(cx,cy,18.6,23.24,.55,"bright")
    t.ring(cx,cy,15.79,22.94,.37,"bronze")
    lo,hi = .697,tau-.697
    _bezel_sector(t,cx,cy,[(24.78,12.9),(30.9,12.9),(30.9,14.75),(30.52,15.7),
                           (29.86,16.31),(28.2,16.31),(27.41,15.85),
                           (25.8,15.85),(25,17),(24.78,17)],lo,hi,"bronze")
    t.arc(cx,cy,16.26,29.85,lo,hi,1.48,"brass",80)
    t.arc(cx,cy,16.47,27.62,lo,hi,2.46,"black",80)
    t.arc(cx,cy,16.62,25.61,lo,hi,1.02,"bright",80)
    for i in range(49):
        a = lo+.05+(hi-lo-.1)*i/48
        if i%12==0:
            px,py = cx+27.7*cos(a),cy+27.7*sin(a)
            t.round(px,py,17.48,2.6,1.79,"black",.37,24)
            t.screw(px,py,18.33,1.87,"steel",a+index*.45-.7)
        else:
            t.box(cx+27.7*cos(a),cy+27.7*sin(a),17.27,
                  3.08,1.15,1.80,"brass" if i%3 else "bright",.31,a+.16)


def _drum(t, x):
    # The flat rear of the single black-lacquered barrel sits inside the
    # casting. Two support loops preserve the turned edges of the visible arc.
    radius = 21.2
    extent = asin(15.21/radius)
    cy = 51
    steps = 32
    def barrel(a, b, lift, mat):
        profile = []
        for j in range(steps+1):
            phi = extent*(2*j/steps-1)
            profile.append((cy+radius*sin(phi),21.94+lift-radius*(1-cos(phi))))
        profile.extend([(profile[-1][0],12.7+lift),(profile[0][0],12.7+lift)])
        axes = (x+a,x+a+.085,x+b-.085,x+b)
        verts = [(v,y,z) for v in axes for y,z in profile]
        stride = len(profile)
        faces = [tuple(range(stride)),tuple(reversed(range(3*stride,4*stride)))]
        for k in range(3):
            for i in range(stride):
                v = k*stride+i
                u = k*stride+(i+1)%stride
                faces.append((v,v+stride,u+stride,u))
        t.raw(verts,faces,mat,smooth=True)
    barrel(58.44,111.56,0.,"black")
    for a,b in ((58,58.45),(111.55,112)):
        barrel(a,b,.16,"steel")


def _register(t, x):
    # The wide left sight wraps a drum, the right one is a smaller recessed
    # figure plate. Both are milled out of a single continuous bronze casting.
    xc = x+107.5
    t.plate(xc,51,13.86,104.2,35.65,2.1,"black",4.65,.65)
    _window_lip(t,xc,51,99,30,1.7,
                [(0,13.4),(2.41,13.4),(2.41,17.8),(1.98,18.57),
                 (1.28,18.88),(.66,18.82),(0,17.97)],"bronze")
    _pinstripe(t,xc,51,18.68,101.7,32.7,3.06,.52,"bright")
    # Deep black return interrupts the reflection from the brass arris.
    t.plate(x+85,51,13.85,54.4,30.38,1.6,"ebony",1.52,.42)
    _drum(t,x)
    t.plate(x+136,51,14.58,42.17,30.18,1.23,"iron",1.66,.43)
    t.plate(x+136,51,15.25,41.95,27.68,1.1,"ebony",1.04,.36)
    t.box(x+113.5,51,16.42,3.18,30.16,5.63,"bronze",.62)
    t.box(x+113.38,51,19.06,1.41,29.6,.74,"brass",.28)
    for y in (36.87,65.13):
        t.box(x+135.98,y,16.02,41.28,1.25,1.90,"bronze",.49)
    for y in (38.32,63.68):
        t.knob(x+113.48,y,19.54,.76,"steel",.52)
    for y in (35.14,66.86):
        t.box(x+85,y,18.5,51.85,.59,.93,"brass",.21)


def _shutter_pin(t, x, index):
    # Narrow journal between neighbouring cases. A pin can be withdrawn from
    # the top without disturbing the next head.
    y = 38.8
    t.plate(x,y,8.6,10.5,65.8,6.4,"black",4.6,.9)
    _turn(t,x,y,11.8,[(-29,2.3),(-26,3),(-24,3),(-22,1.85),
                         (22,1.85),(24,3),(26,3),(29,2.3)],"brass",pi*.5)
    _turn(t,x,y,12.3,[(-14.5,1.65),(-13,2.5),(-10,2.52),(-9.3,2.1),
                         (9.3,2.1),(10,2.52),(13,2.5),(14.5,1.65)],"iron",pi*.5)
    for i in (-1,1):
        _turn(t,x,y+16*i,12.25,[(-2.1,2.31),(-1.8,3),(-.8,3),(-.4,2.5),
                                   (.8,2.5),(1.4,3),(2.1,3)],"copper",pi*.5)
        t.round(x,y+28*i,11.82,4.38,3.6,"bronze",.64,32)
        t.screw(x,y+28*i,13.5,2.6,"steel",.74+i*.31*index)
    for u in (-1.1,0,1.1):
        t.wire([(x+u,30.3,14.41-.25*u*u),(x+u,47.3,14.41-.25*u*u)],.24,"brass")


def _train(t, x, index):
    # Common drive shaft, roller clutch and two exposed transfer gears.
    y = 78.3
    for u in (59.5,110.1):
        t.plate(x+u,76.3,10.06,9,10.6,5.9,"black",2.5,.93)
        t.plate(x+u,75.9,12.45,6.22,9.5,2.6,"brass",1.72,.61)
        t.screw(x+u,76.55,13.75,1.92,"steel",u+index*.84)
    for u in (68.2,101.8):
        _turn(t,x+u,y,9.4,[(-3.85,2.15),(-3.3,2.8),(-2.5,2.82),(-2.1,2.5),
                              (1.7,2.5),(2.2,2.99),(3.1,2.97),(3.71,2.13)],"brass")
    _turn(t,x+85,y,9.42,[(-11.8,1.85),(-11.3,2.9),(-10.2,3.27),(-9.6,2.62),
                            (9.6,2.62),(10.2,3.27),(11.3,2.9),(11.8,1.85)],"bronze")
    # A helical thread is wound onto the clutch shaft.
    t.wire([(x+76+i*.18,y+2.58*cos(i*tau/16),9.42+2.58*sin(i*tau/16))
            for i in range(101)],.56,"steel")
    # Rounded lobe on the lower edge of the transmission housing.
    cx = x+133.5
    cy = 79.8
    t.round(cx,cy,6,10.7,3.7,"iron",.96,48)
    t.ring(cx,cy,7.42,9.76,.78,"bronze",48)
    t.gear(cx,cy,12.05,8.93,1.96,"brass",15)
    t.round(cx,cy,12.96,6.21,.59,"black",.23,32)
    t.ring(cx,cy,13.55,5.9,.64,"bright",32)
    for i in range(3):
        t.box(cx,cy,13.53,11.15,1.37,1.17,"brass",.36,i*pi/3+index*.24)
    t.round(cx,cy,14.12,2.95,2.2,"bronze",.42,24)
    t.screw(cx,cy,15.2,1.88,"steel",.6+index)
    t.gear(cx+11.89,cy-2.15,12.05,5.1,1.76,"copper",9)
    t.round(cx+11.89,cy-2.15,13.07,2.74,1.63,"black",.41,24)
    t.screw(cx+11.89,cy-2.15,13.78,1.59,"steel",.82-index*.61)
    t.wire([(cx-15,74,11),(cx-12.7,74,12.4),(cx-8.8,75.2,13.6),
            (cx-6.8,77.1,14.2)],.96,"steel")
    t.round(cx-14.1,73.25,11.72,2.4,3.9,"bronze",.42,24)
    t.screw(cx-14.1,73.25,13.67,1.56,"brass",.79+index*.66)


def _scroll(t, x):
    # Pierced apron on the foot of each icon casting. Alternating leaves and a
    # single round boss keep this small flourish subordinate to the dial above.
    cx = x+33
    apron = [(cx+u,y) for u,y in [(-25,70),(-21,70.2),(-12,68),(-6,69.8),
                                    (0,70.2),(6,69.8),(12,68),(21,70.2),(25,70),
                                    (22,75),(13,79.4),(9,79.4),(4,82.9),(-4,82.9),
                                    (-9,79.4),(-13,79.4),(-22,75)]]
    t.polygon(apron,12.33,4.1,"bronze",.78)
    t.plate(cx,75.25,14.37,36.9,7.7,1.57,"teal",3.83,.56)
    for s in (-1,1):
        t.wire([(cx+s*u,v,15.14) for u,v in [(3,78),(7,77.4),(10,75.6),
            (11.2,73.8),(13,73.18),(15.8,73.8),(16.1,75.3),(15,76.5),(13.6,76.2)]],
            .54,"bright")
        t.polygon([(cx+s*u,v) for u,v in [(3,76.4),(6.2,72.43),(10.1,72.24),
                   (8,74.5),(5.1,75.6)]],15.34,.78,"brass",.14)
        t.wire([(cx+s*u,v,14.39) for u,v in [(2.9,80.8),(8,78.85),(12.7,78.32),
                (18.2,76.65),(20.8,74.8)]],.5,"brass")
    t.round(cx,76.45,15.72,4.43,2.73,"brass",.66,36)
    t.round(cx,76.45,17.21,2.92,1.35,"black",.38,32)
    t.knob(cx,76.45,17.97,2.25,"copper",.73)


def build(t):
    _casting(t)
    _column(t,9.52,1)
    _column(t,706.48,-1)
    for i,x in enumerate(HEADS):
        _head_case(t,x)
        _well(t,x,i)
        _register(t,x)
        _train(t,x,i)
        _scroll(t,x)
        if i<3:
            _shutter_pin(t,x+166.3,i)
