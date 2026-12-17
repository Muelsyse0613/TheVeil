"""Dome maintenance gallery, wall pilasters, travelling ladder and messenger line."""
from math import cos, pi, radians, sin, tau
from forge import V, Z, az, basis, rz
from enclosure import R,DRUM,SLIT,WING,HALF_OPEN


def stanchion(g,p,h=1.,r=.029,paint='frame',accent='bronze'):
    g.post(p+Z*h*.5,Z,h,r,paint,.003,12)
    g.post(p+Z*.13,Z,.26,r*1.61,paint,.006,16,r*1.32)
    for z,s in [(.046,2.35),(.263,1.63),(.598*h,1.31),(h-.043,1.72)]:
        g.post(p+Z*z,Z,.046,r*s,accent if s<2 else paint,.003,16)
    g.globe(p+Z*h,r*1.79,accent,n=12)


def gallery(g):
    # Two curved stringers support the stair. Its landing is just below
    # the upper roller race, clear of the open aperture and wall windows.
    start=radians(120.8)
    end=radians(172.5)
    steps=25
    width=1.14
    inner=6.327
    mid=inner+width*.5
    level=4.796
    pitch=level/steps

    def path(r,h,t0,t1):
        return [az(t0+(t1-t0)*i/64)*r+Z*(h[0]+(h[1]-h[0])*i/64) for i in range(65)]

    for j in range(steps):
        a=end-(end-start)*(j+.5)/steps
        z=(j+1)*pitch
        with g.frame(az(a)*mid+Z*z,rz(a)):
            g.box((0,0,-.039),(width,.326,.078),'wood',.006)
            g.box((0,.131,-.03),(width+.04,.065,.053),'bronze',.004)
            g.box((0,.117,-.139),(width,.043,.189),'girder',.004)
        for s in [-1,1]:
            p=az(a)*(mid+s*width*.46)+Z*z
            if j%2==0:stanchion(g,p,.933,.026)
            else:g.post(p+Z*.321,Z,.679,.016,'frame',n=10)
            if j>0:g.beam(p-Z*.176,prev[s]-Z*.176,.195,.076,'frame',.011,Z)
        prev={s:az(a)*(mid+s*width*.46)+Z*z for s in [-1,1]}

    for s in [-1,1]:
        r=mid+s*width*.46
        g.pipe(path(r,[1.013,level+.872],end,start),.047,'wood',12)
        g.pipe(path(r,[.642,level+.483],end,start),.018,'bronze',8)
        g.pipe(path(r,[-.081,level-.261],end,start),.039,'frame',10)
    # Curved catwalk is supported by triangles between every other pilaster.
    for i in range(28):
        a=start-(i+.5)*radians(4.)
        with g.frame(az(a)*mid+Z*level,rz(a)):
            g.box((.145,0,-.07),(1.416,.518,.14),'iron',.003)
            g.box((-.586,0,-.163),(.103,.493,.291),'frame',.011)
            if i%2==0:
                stanchion(g,V((-.555,0,0)),.934,.025)
                g.beam((-.546,0,-.137),(.884,0,-.722),.071,.064,'frame',.004)
            else:g.post((-.556,0,.305),Z,.624,.017,'frame',n=10)
    for r,z,d,m in [(inner-.091,level-.251,.03,'steel'),(inner-.091,level-.058,.039,'bronze'),
                    (inner+.015,level+.546,.018,'bronze'),(inner+.015,level+.932,.034,'iron')]:
        g.pipe(path(r,[z,z],start-radians(112.),start),d,m)
    for j in range(8):
        a=radians(j*20)
        with g.frame(az(a)*7.38,rz(a)):
            g.box((0,0,4.539),(.782,.233,.146),'frame',.018)
            g.beam((-.404,0,4.553),(.144,0,3.7),.107,.204,'iron',.012)
    # Pairs of steam-heating service pipes, with narrow stepped collars.
    for a in [0,20,80,100,140,160]:
        with g.frame(az(radians(a))*7.551,rz(radians(a)+pi/2)):
            for x,d in [(-.355,.048),(-.238,.032)]:
                g.post((x,0,2.415),Z,4.781,d,'bronze',.006,17)
                for z in [.24,1.53,3.35,4.52]:
                    g.post((x,0,z),Z,.098,d+.026,'steel',.006,16)


def shell(g):
    # Riveted angle irons over the drum. The ribs follow the spherical roof.
    origin=Z*DRUM
    def spot(a,b,r):
        return origin+r*(az(a)*cos(b)+Z*sin(b))
    for i in range(3,18):
        a=SLIT+HALF_OPEN+(i-2)*WING
        v=az(a)
        side=az(a+pi*.5)
        for j in range(16):
            b=.065+j*.055
            n=v*cos(b)+Z*sin(b)
            g.post(spot(a,b,R-.263),n,.034,.026,'steel',.003,9)
            g.post(spot(a+WING*.5,b,R-.014),n,.017,.019,'iron',.002,10)
        # Thin battens divide each run of zinc lining into rolled sheets.
        pts=[spot(a+WING*.5,.04+j*.94/30,R-.019) for j in range(31)]
        g.pipe(pts,.018,'girder',7)
        for k in range(3):
            b=.209+.204*k
            q=spot(a,b,R-.238)
            g.box(q,(.386,.087,.251),'iron',.007,basis(v*sin(b)-Z*cos(b),side))
            g.beam(spot(a,b-.154,R-.268),spot(a+WING*.35,b,R-.107),.057,.044,'frame',.005)
            g.beam(spot(a,b+.154,R-.268),spot(a-WING*.35,b,R-.107),.057,.044,'frame',.005)
    for i in range(3,17):
        a=SLIT+HALF_OPEN+(i-2)*WING
        v=az(a)
        for s in (-1,1):
            g.beam(spot(a,.193,R-.295),spot(a+s*WING*.377,.049,R-.315),.086,.071,'frame',.008)
    for h,d,m in [(.611,.047,'girder'),(.719,.026,'bronze'),(2.41,.032,'girder')]:
        b=h/R
        pts=[spot(SLIT+HALF_OPEN+(tau-2*HALF_OPEN)*j/148,b,R-.38) for j in range(149)]
        g.pipe(pts,d,m)
    # Slit drive with its own toothed rack and moving shutters.
    for sign in [-1,1]:
        a=SLIT+sign*HALF_OPEN
        for j in range(55):
            b=.063+j*.0157
            u=az(a)
            t=u*cos(b)+Z*sin(b)
            w=az(a+pi*.5)
            g.box(spot(a,b,R-.391)+w*(sign*.226),(.189,.065,.076),'iron',.003,basis(t,w))
        for j in range(3):
            b=.281+j*.29
            p=spot(a,b,R-.473)
            g.post(p,az(a+pi*.5),.405,.137,'frame',.016,32)
            g.post(p+az(a+pi*.5)*sign*.194,az(a+pi*.5),.167,.097,'bronze',.008,24)
        for f in [1.57,1.86]:
            pts=[spot(SLIT+sign*HALF_OPEN*f,.041+j*.887/44,R-.341) for j in range(45)]
            g.pipe(pts,.054,'frame',10)


def chains(g):
    for a,h,lower in [(2.256,5.942,1.141),(.757,5.643,1.062)]:
        p=az(a)*5.485
        w=az(a+pi*.5)
        v=az(a)
        g.beam(p+Z*(h+.169),v*7.721+Z*(h-.3),.123,.155,'frame',.008)
        g.beam(p+Z*(h+.169),v*7.504+Z*(h+.944),.089,.105,'girder',.007)
        g.post(p+Z*h,v,.098,.171,'bronze',.008)
        g.post(p+Z*h-v*.052,v,.106,.094,'black',.005)
        g.post(p+Z*h-v*.095,v,.117,.044,'steel',.004)
        for s in (-1,1):
            g.rod(p+Z*h+w*s*.155,p+Z*lower+w*s*.155,.009,'black',n=8)
            for j in range(int((h-lower)/.078)):
                q=p+Z*(lower+j*.078)+w*s*.155
                g.pipe([q+w*(.019*sin(tau*k/12))+Z*(.05*cos(tau*k/12)) for k in range(13)],.006,'iron',5)
        g.pipe([p+Z*lower+(w*cos(pi*k/18)-Z*sin(pi*k/18))*.155 for k in range(19)],.015,'iron')


def handrail(g):
    # A freestanding keeper rail, its near end out of focus.
    pts=[V((-.102,-6.51,-.201)),V((.817,-4.567,-.172)),V((2.41,-2.413,-.083)),V((3.521,-.829,0)),V((4.474,.219,0))]
    for i,p in enumerate(pts):
        g.post(p+Z*.147,Z,.287,.139,'frame',.015,22)
        stanchion(g,p,1.32,.047)
        g.globe(p+Z*1.364,.085,'brass',n=16)
        if not i:continue
        for z,r,m in [(1.325,.043,'bronze'),(.745,.023,'iron'),(.298,.024,'frame')]:
            g.rod(pts[i-1]+Z*z,p+Z*z,r,m,n=18)
        for j in range(4):
            v=p.lerp(pts[i-1],(j+1)/5)
            g.post(v+Z*.719,Z,1.157,.018,'frame',n=12)
            g.post(v+Z*1.203,Z,.151,.028,'iron',.006,16)


def fit(g):
    gallery(g)
    shell(g)
    chains(g)
    handrail(g)
