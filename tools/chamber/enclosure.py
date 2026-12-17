"""Curved masonry, arch windows, rotating dome and gallery of the observatory."""
from math import sin,cos,tau,pi,sqrt,radians
from forge import O, Y, Z, az, rx, rz

R=8.16
DRUM=5.34
# The near guide is clear of the full plane of parallel rays at the objective.
# The shutter angle and the metal gore pitch are independent dimensions.
SLIT=radians(25.125)
HALF_OPEN=radians(13.125)
WING=(tau-2*HALF_OPEN)/30
BAYS=18


def masonry(g,window):
    half=R*sin(pi/BAYS)
    radius=1.093
    spring=3.43
    sill=.84
    if window:
        g.box((0,-.12,sill*.5),(2*half,.49,sill),'wall',.014)
        gap=half-radius
        for sign in (-1,1):
            g.box((sign*(radius+gap*.5),-.12,(sill+DRUM)*.5),(gap,.49,DRUM-sill),'wall',.014)
        cap=[]
        for i in range(41):
            ang=pi*(1-i/40)
            cap.append((cos(ang)*radius,spring+sin(ang)*radius))
        cap+= [(radius,DRUM),(-radius,DRUM)]
        with g.frame((0,-.12,0),rx(pi/2)):
            g.plate(cap,0,.49,'wall',.013)
        g.box((0,.04,sill),(2*radius+.49,.59,.18),'ledge',.012)
        g.box((0,.10,sill-.17),(2*radius+.23,.36,.18),'ledge',.012)
        for i in range(17):
            a0=pi*i/17+.006
            a1=pi*(i+1)/17-.006
            rim=.261 if i==8 else .201
            shape=[(cos(a)*r,spring+sin(a)*r) for a,r in
                   [(a0,radius),(a0,radius+rim),(a1,radius+rim),(a1,radius)]]
            with g.frame((0,.128,0),rx(pi/2)):
                g.plate(shape,0,.18 if i!=8 else .26,'ledge' if i%4 else 'stone',.009)
        for side in (-1,1):
            g.box((side*(radius+.075),.092,(sill+spring)*.5),(.161,.195,spring-sill),'ledge',.012)
            g.box((side*(radius+.075),.13,spring),(.38,.274,.122),'stone',.01)
        # Recessed, blackened steel frames and the sunburst of radial bars.
        g.pipe([(cos(pi*i/64)*radius,0,spring+sin(pi*i/64)*radius) for i in range(65)],.076,'frame',12)
        for x in range(-4,5):
            xx=x*radius/4
            g.box((xx,-.035,(sill+spring)*.5),(.043 if x%2 else .066,.127,spring-sill),'frame',.004)
        for j in range(5):
            g.box((0,-.028,sill+(spring-sill)*j/4),(2*radius,.127,.048 if j%2 else .078),'frame',.004)
        for j in range(1,8):
            t=pi*j/8
            g.beam((.24*cos(t),0,spring+.24*sin(t)),(radius*cos(t),0,spring+radius*sin(t)),.041,.074,'frame',.003,Y)
        for c in [.25,.71]:
            g.pipe([(cos(pi*i/40)*c,0,spring+sin(pi*i/40)*c) for i in range(41)],.031,'frame',8)
    else:
        g.box((0,-.12,DRUM*.5),(2*half,.49,DRUM),'wall',.011)
        g.box((0,.15,1.15),(2*half,.18,2.3),'wainscot',.007)
        g.box((0,.218,2.29),(2*half,.23,.11),'wood',.012)
        for i in range(5):
            xx=half*(i-2)*.395
            g.box((xx,.255,1.16),(.067,.09,2.16),'wood',.006)
    g.box((0,.122,DRUM-.12),(half*2,.27,.219),'stone',.019)


def cupola(g):
    # 30 movable gores and two guide rails around the open observing slit.
    foot=Z*DRUM
    def polar(t,b,r=R):
        return foot+(az(t)*cos(b)+Z*sin(b))*r
    def band(t0,t1,b0,b1,m,rad=R):
        vs,fs=[],[]
        nx,ny=5,9
        for j in range(ny+1):
            for i in range(nx+1):
                vs.append(polar(t0+(t1-t0)*i/nx,b0+(b1-b0)*j/ny,rad))
                if i and j:
                    k=(nx+1)*j+i
                    fs.append((k-nx-2,k-1,k,k-nx-1))
        g.mesh(vs,fs,m,0,True)
    def rib(t,b0,b1,r,w,h,m):
        pts=[]
        for i in range(33):
            a=b0+(b1-b0)*i/32
            c=polar(t,a,r)
            side=az(t+pi/2)*w*.5
            normal=(c-foot).normalized()*h*.5
            pts.extend([c-side-normal,c+side-normal,c+side+normal,c-side+normal])
        fs=[]
        for j in range(32):
            for i in range(4):
                a=j*4+i
                b=j*4+(i+1)%4
                fs.append((a,b,b+4,a+4))
        g.mesh(pts,fs,m,.004)
    b=[0,.209,.419,.624,.828,1.03,1.228,1.438,pi/2]
    for i in range(30):
        t0=SLIT+HALF_OPEN+WING*i
        t1=t0+WING
        for j in range(len(b)-1):
            skin=['skin','skin','skinB','skin','skin','skinB'][(i*3+j)%6]
            band(t0,t1,b[j],b[j+1],skin)
        rib(t0,0,1.481,R-.114,.063,.23,'frame')
        rib(t0,0,1.481,R-.238,.145,.043,'girder')
        rib(t0,0,1.481,R-.024,.16,.053,'girder')
    for i in (-1,1):
        t=SLIT+i*HALF_OPEN
        rib(t,0,1.495,R-.14,.288,.374,'girder')
        rib(t,0,1.495,R-.36,.395,.071,'frame')
        rib(t+i*.039,0,1.495,R-.38,.058,.096,'steel')
        for j in range(35):
            a=.036+j*.042
            at=polar(t,a,R-.429)
            g.post(at,(at-foot).normalized(),.066,.049,'steel',.009,8)
    for beta in b[1:-1]:
        path=[polar(SLIT+HALF_OPEN+(tau-2*HALF_OPEN)*i/178,beta,R-.054) for i in range(179)]
        g.pipe(path,.053,'frame',8)
    for z,r,w,h,m in [(-.34,-.25,.24,.25,'stone'),(-.19,-.34,.28,.13,'girder'),
        (-.043,-.36,.19,.16,'black'),(.112,-.277,.29,.247,'frame'),
        (.245,-.393,.15,.097,'steel'),(.376,-.335,.39,.154,'girder')]:
        g.loop(foot+Z*z,Z,R+r,w,h,m,.014,224)
    for i in range(104):
        a=tau*i/104
        p=az(a)
        g.post(foot+p*(R-.49)+Z*.115,p,.142,.115,'iron',.009,16)
        g.post(foot+p*(R-.57)+Z*.115,p,.067,.042,'steel',.006,8)


def interior(g):
    cupola(g)
    for j in range(BAYS):
        ang=radians(10)+j*tau/BAYS
        with g.frame(az(ang)*R*cos(pi/BAYS),rz(ang+pi/2)):
            masonry(g, j in (1,2,3,4,5))
        t=ang+pi/BAYS
        with g.frame(az(t)*R,rz(t+pi/2)):
            g.box((0,.19,2.58),(.355,.538,5.16),'girder',.023)
            g.box((0,.433,2.62),(.445,.109,5.1),'frame',.009)
            g.box((0,.511,.433),(.67,.36,.866),'girder',.026)
            for z,w,h in [(.102,.841,.186),(.875,.693,.122),(.978,.599,.087),
                           (4.44,.55,.125),(4.59,.682,.143),(4.84,.82,.361)]:
                g.box((0,.33,z),(w,.61,h),'iron',.018)
    g.post(O-Z*.122,Z,.21,R,'wood',.008,n=112)
    for i in range(-30,31):
        y=i*.266
        w=sqrt(R*R-y*y)*2
        g.box((0,y,-.049),(w,.261,.092),'floor' if i%4 else 'oak',.004)
