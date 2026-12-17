"""Long-focus photographic refractor on a German equatorial mounting."""
from math import cos, pi, sin, tau
from forge import O, V, X, Y, Z, az, basis, ry, rz

AXIS=V((.785,.377,.497)).normalized()
POLE=V((-.48,.366,.793)).normalized()
DEC=AXIS.cross(POLE).normalized()
HEAD=V((1.01,.42,3.327))
PIVOT=HEAD+DEC*.987
BASE=HEAD-POLE*1.084


def wheel(g,p,z,h,m='brass'):
    g.post(p,z,.084,h*.26,'iron',.007,32)
    g.torus(p,z,h,.016,m,42,9)
    q=basis(z)
    for i in range(5):
        v=q@az(tau*i/5)
        g.rod(p+v*h*.2,p+v*h,h*.044,m,n=9,r2=h*.027)
    g.post(p+v*(h*.86)+z*.072,z,.17,.022,'wood',.009,20)


def column(g):
    at=V((BASE.x,BASE.y,0))
    g.post(at+Z*.24,Z,.49,1.05,'stone',.035,12)
    g.turn(at,Z,[(.956,.474),(.956,.54),(.878,.594),(.845,.62),(.84,.69),
            (.685,.72),(.603,.78),(.481,1.88),(.492,1.96),(.579,2.025),(.592,2.127)],'iron',80)
    for z,h,r,m in [(.559,.084,.918,'black'),(.7,.043,.831,'bronze'),
                   (1.926,.056,.545,'steel'),(2.06,.12,.621,'girder'),
                   (2.162,.062,.665,'brass'),(2.235,.11,.621,'frame')]:
        g.post(at+Z*z,Z,h,r,m,.011,80)
    for i in range(12):
        a=i*tau/12
        g.beam(at+az(a)*.594+Z*.72,at+az(a)*.478+Z*1.948,
               .078,.075,'frame',.012,az(a+pi/2))
    g.bolts(at+Z*.615,Z,.886,16,.038,'steel')
    g.globe(BASE,(.55,.53,.475),'iron',n=48)
    for side in (-1,1):
        g.post(BASE+Y*.404*side,Y,.192,.368,'frame',.017,40)
        g.post(BASE+Y*.523*side,Y,.084,.188,'brass',.013,36)
        g.bolts(BASE+Y*.536*side,side*Y,.295,8,.022)


def circles(g):
    p=HEAD
    # Polar axle, clamp rings and the clock drive.
    g.rod(p-POLE*1.263,p+POLE*.605,.216,'steel',.012,48)
    for z,h,r,m in [(-1.18,.124,.395,'iron'),(-.927,.39,.359,'frame'),
        (-.648,.19,.333,'iron'),(-.562,.102,.526,'bronze'),(-.478,.093,.534,'brass'),
        (-.355,.132,.41,'frame'),(.344,.112,.357,'brass'),(.44,.104,.317,'iron')]:
        g.post(p+z*POLE,POLE,h,r,m,.011,56)
    g.globe(p,(.471,.478,.469),'iron',n=48)
    g.rod(p-DEC*2.34,p+DEC*1.089,.087,'steel',.006,44)
    for z,h,r,m in [(-2.27,.112,.128,'brass'),(-2.118,.152,.193,'iron'),
        (-1.93,.22,.413,'frame'),(-1.787,.045,.425,'bronze'),(-1.62,.259,.409,'frame'),
        (-1.426,.096,.151,'brass'),(-.824,.225,.164,'black'),(-.557,.312,.294,'iron'),
        (-.41,.09,.357,'bronze'),(.317,.116,.403,'black'),(.405,.095,.379,'brass'),
        (.531,.178,.314,'frame'),(.686,.195,.346,'iron')]:
        g.post(p+z*DEC,DEC,h,r,m,.016,56)
    # Divided declination ring with an open radial web.
    with g.frame(p+DEC*.441,basis(DEC,AXIS)):
        for z,r,w,h,m in [(0,.797,.127,.114,'bronze'),(.064,.803,.108,.045,'brass'),
                           (.074,.681,.039,.047,'steel'),(-.056,.832,.048,.071,'frame')]:
            g.loop(Z*z,Z,r,w,h,m,.008,112)
        for j in range(12):
            x=az(tau*j/12)
            g.beam(x*.257,x*.692,.085,.065,'iron',.01,Z)
        for i in range(144):
            a=i*tau/144
            x=az(a)
            l=.063 if i%6==0 else .029
            g.box(x*(.791-l*.5)+Z*.088,(l,.006,.006),'black',q=rz(a))
    drive(g)


def optics(g):
    # The tube is tapered where the camera plate and the visual back attach.
    with g.frame(PIVOT,basis(AXIS,DEC)):
        g.turn(O,Z,[(.19,-3.88),(.205,-3.79),(.308,-3.48),(.329,-3.164),(.382,-2.04),
            (.415,-1.23),(.436,-.56),(.44,.43),(.445,1.47),(.448,2.7),(.447,3.201),(.457,3.392)],'tube',92)
        g.turn(O,Z,[(.129,-4.351),(.169,-4.144),(.159,-4.09),(.161,-3.932),
                    (.232,-3.929),(.241,-3.814)],'brass',64)
        for z,r,h,m in [(-4.48,.091,.298,'black'),(-4.373,.171,.176,'iron'),
            (-4.258,.158,.108,'steel'),(-4.127,.186,.042,'gold'),(-3.979,.197,.17,'frame'),
            (-3.85,.244,.168,'bronze'),(-3.754,.255,.058,'gold'),
            (-3.407,.331,.096,'brass'),(-3.341,.344,.023,'black'),(-3.177,.349,.042,'brass'),
            (-2.103,.404,.045,'bronze'),(-2.06,.412,.031,'gold'),
            (-1.298,.431,.039,'brass'),(-.325,.451,.056,'brass'),
            (.327,.462,.072,'brass'),(1.324,.463,.037,'bronze'),
            (1.387,.467,.034,'gold'),(2.671,.466,.047,'brass'),(3.131,.469,.04,'bronze'),
            (3.21,.48,.077,'gold'),(3.392,.519,.222,'frame'),(3.53,.491,.134,'brass')]:
            g.post(Z*z,Z,h,r,m,.008,80)
        # Hood, lens cell and interior baffles.
        g.loop(Z*3.86,Z,.512,.031,.622,'brass',.009,96)
        g.loop(Z*4.162,Z,.535,.062,.064,'gold',.008,96)
        g.post(Z*3.577,Z,.039,.469,'lens',.01,96)
        g.bolts(Z*3.265,-Z,.482,16,.021,'steel')
        for s in (-1,1):
            for z,h,r,m in [(.754,.31,.484,'frame'),(.633,.039,.499,'brass'),
                            (.885,.039,.497,'brass'),(.758,.085,.496,'iron')]:
                g.loop(Z*z*s,Z,r,.09,h,m,.008,80)
            g.box((-.454,0,.752*s),(.216,.641,.369),'frame',.026)
            g.box((.47,0,.748*s),(.116,.251,.224),'iron',.021)
            for y in (-.08,.08):g.post((.548,y,.748*s),X,.044,.045,'brass',.005,6)
        g.box((-.577,0,0),(.219,.611,1.983),'iron',.027)
        for y in (-.29,.29):g.box((-.492,y,0),(.157,.069,1.937),'bronze',.009)
        for t in (0.,.43,1.3,2.,2.8,3.6,5.45):
            v=az(t)
            g.rod(v*.412-Z*2.096,v*.477-Z*.861,.013,'bronze')
            g.rod(v*.478+Z*.884,v*.473+Z*3.273,.014,'bronze')
        # Guide telescope.
        x=V((.365,.498,0))
        for z in [-2.631,-1.001]:
            g.rod(x*.45+Z*z,x+Z*z,.044,'bronze')
            g.post(x+Z*z,Z,.073,.145,'black',.009,40)
        g.rod(x-Z*3.337,x+Z*.47,.083,'brass',.004,36,.118)
        for z,r,h,m in [(-3.352,.083,.135,'black'),(-3.166,.099,.065,'steel'),
                         (.35,.137,.194,'bronze'),(.516,.143,.131,'gold')]:
            g.post(x+Z*z,Z,h,r,m,.008,32)


def scope(g):
    column(g)
    circles(g)
    optics(g)
    with g.frame(PIVOT,basis(AXIS,DEC)):instruments(g)



def dial(g,p,z,r,m='brass',ticks=48,needle=False):
    with g.frame(p,basis(z)):
        g.post(O,Z,.183*r,r,'black',.019*r,n=56)
        g.post(Z*.082*r,Z,.128*r,.943*r,m,.021*r,n=64)
        g.loop(Z*.17*r,Z,.935*r,.095*r,.091*r,'gold',.013*r,64)
        g.post(Z*.149*r,Z,.062*r,.816*r,'paper' if needle else 'steel',.009*r,64)
        for j in range(ticks):
            a=tau*j/ticks
            l=(.207 if j%4==0 else .094)*r
            g.box(az(a)*(.789*r-l*.5)+Z*.183*r,(l,.021*r,.012*r),'black',q=rz(a))
        if needle:
            g.beam(Z*.226*r+az(2.17)*.708*r,Z*.226*r-az(2.17)*.321*r,.042*r,.034*r,'black')
        else:
            g.post(Z*.174*r,Z,.12*r,.572*r,'frame',.012*r,n=40)
            g.bolts(Z*.23*r,Z,.429*r,6,r*.048,'brass')
        g.post(Z*.268*r,Z,.162*r,.124*r,'bronze',.024*r,12)


def drive(g):
    # Slow-motion gear, tangent arm, and the weight-driven governor at the foot.
    p=HEAD
    with g.frame(p+DEC*.221,basis(DEC,AXIS)):
        g.loop(O,Z,1.019,.107,.136,'frame',.011,128)
        g.loop(Z*.048,Z,1.044,.084,.086,'bronze',.007,128)
        g.loop(Z*.101,Z,1.014,.083,.028,'gold',.004,128)
        for j in range(16):
            r=az(tau*j/16)
            g.beam(r*.371,r*.954,.084,.049,'girder',.007,Z)
        for j in range(176):
            a=tau*j/176
            g.box(az(a)*1.048+Z*.053,(.053,.022,.069),'brass',q=rz(a))
            l=.041 if j%4==0 else .019
            g.box(az(a)*(1.008-l*.5)+Z*.118,(l,.008,.009),'black',q=rz(a))
        g.post(Y*1.12+Z*.053,X,.469,.089,'bronze',.008)
        for j in range(-8,9):
            g.torus(Y*1.12+Z*.053+X*(j*.022),X,.083,.009,'gold',28,6)
        for s in (-1,1):
            g.post(Y*1.12+X*.244*s+Z*.053,X,.061,.133,'steel',.008,24)
            g.beam(Y*1.132+X*.233*s-Z*.02,Y*.345+X*.13*s-Z*.16,.096,.116,'frame',.008)
        g.post(Y*1.12+X*.509+Z*.053,X,.641,.036,'brass',.005,20)
        wheel(g,Y*1.12+X*.838+Z*.053,X,.169)
    dial(g,BASE-Y*.594,-Y,.24,'brass',44,True)
    g.rod(BASE+V((.194,-.479,-.079)),BASE+V((.48,-.67,-.169)),.048,'bronze',.004)
    wheel(g,BASE+V((.48,-.682,-.169)),-Y,.157)
    for off in [-.13,.11]:
        g.torus(p+DEC*(-1.868+off),DEC,.405,.012,'steel',48)
    g.bolts(p-DEC*2.056,-DEC,.285,8,.023)
    # Sidereal time drive in a narrow cast housing on the pier.
    a=V((BASE.x-.17,BASE.y-.61,1.33))
    g.box(a,(.449,.244,.927),'frame',.031)
    for z in (-.421,.421):
        g.box(a+Z*z,(.482,.278,.081),'brass',.009)
        g.box(a+Z*z*1.12,(.465,.269,.061),'black',.007)
    g.box(a-Y*.124,(.382,.026,.74),'black',.007)
    for x in [-.186,.186]:g.post(a+X*x-Y*.159,Z,.793,.021,'bronze',.006)
    for x,z,d,teeth in [(-.046,.229,.112,32),(.069,.086,.071,20),
                       (-.035,-.07,.116,34),(.071,-.232,.077,22)]:
        c=a+X*x+Z*z-Y*.167
        g.loop(c,Y,d,.014,.034,'bronze',.003,48)
        g.post(c,Y,.046,.028,'steel',.003,16)
        g.post(c-Y*.031,Y,.031,.013,'brass',.002,12)
        for i in range(5):
            r=V((sin(i*tau/5),0,cos(i*tau/5)))*d*.916
            g.rod(c,c+r,.006,'bronze',n=8)
        for j in range(teeth):
            t=tau*j/teeth
            r=V((sin(t),0,cos(t)))
            g.box(c+r*d,(.012,.023,.014),'brass',q=ry(t))
    g.box(a-Y*.205-X*.123,(.017,.025,.701),'bronze',.003)
    for z in [-.312,.31]:
        g.box(a-Y*.21+Z*z,(.381,.031,.027),'frame',.004)
        for x in [-.151,.151]:
            g.post(a-Y*.235+Z*z+X*x,Y,.035,.018,'bronze',.003,8)
    g.rod(a+Y*.011+Z*.47,BASE-Y*.454-X*.157-Z*.177,.024,'steel',.004,16)


def instruments(g):
    # Secondary finder, adjustable brass spiders and a sliding shutter rod.
    off=V((.235,-.632,0))
    for z in [-2.491,-1.272]:
        at=off+Z*z
        for k in [-1,1]:
            g.beam(V((.155+.163*k,-.314,z)),at+X*(k*.096),.039,.076,'frame',.004,Z)
        g.loop(at,Z,.179,.024,.083,'brass',.005,44)
        for i in range(3):
            v=az(i*tau/3)
            g.post(at+v*.157,v,.116,.012,'steel',.002,12)
            g.post(at+v*.218,v,.021,.028,'gold',.002,12)
    g.rod(off-Z*2.94,off-Z*.819,.092,'frame',.006,48,.114)
    for z,h,r,m in [(-3.128,.173,.046,'black'),(-3.019,.071,.059,'gold'),
                   (-2.947,.084,.091,'brass'),(-2.703,.042,.098,'brass'),
                   (-1.025,.041,.129,'brass'),(-.884,.171,.146,'bronze'),
                   (-.785,.039,.158,'gold')]:
        g.post(off+Z*z,Z,h,r,m,.006,32)
    # Graduation rings and riveted panel seams.
    for z,r in [(-3.38,.336),(-2.15,.392),(1.419,.452),(3.047,.458)]:
        g.loop(Z*z,Z,r+.009,.019,.026,'black',.003,72)
        for j in range(27):
            v=az(j*tau/27)
            g.post(v*(r+.012)+Z*(z+.038),v,.016,.014,'gold',.003,10)
    for z,r in [(-1.251,.416),(2.622,.451),(3.514,.502)]:
        for k in (-1,1):
            g.torus(Z*(z+k*.017),Z,r,.009,'gold',72,6)
    for s in (-1,1):
        z=.752*s
        for k in [-1,1]:
            g.loop(Z*(z+k*.087),Z,.489,.019,.019,'bronze',.003,72)
        for i in range(14):
            v=az(i*tau/14)
            g.post(Z*z+v*.493,v,.024,.023,'steel',.003,6)
    # Upper spine supporting the exposure drum and a pair of control handles.
    g.box((.48,-.022,0),(.096,.192,1.624),'frame',.005)
    g.box((.548,-.022,0),(.049,.141,1.387),'bronze',.007)
    g.post(X*.549,X,.213,.293,'black',.016,n=72)
    dial(g,X*.678,X,.264,'brass',48)
    g.post(X*.789,X,.187,.057,'bronze',.008,24)
    g.rod(X*.893,X*.893-Z*.103+Y*.102,.023,'steel',.003)
    g.post(X*.96-Z*.103+Y*.102,X,.152,.031,'wood',.012,n=24)
    # Rack and pinion under the visual back.
    g.box((.181,.058,-3.873),(.094,.151,.537),'iron',.011)
    g.post((.206,.014,-3.966),Y,.522,.048,'steel',.007,n=24)
    for side in (-1,1):
        c=V((.206,.249*side,-3.966))
        g.post(c,Y,.085,.112,'brass',.008,n=44)
        for j in range(24):
            v=V((sin(tau*j/24),0,cos(tau*j/24)))
            g.post(c+v*.112,Y,.068,.008,'gold',.002,8)
    # Long fine-motion rods held clear of the tube.
    for y in (-.192,-.089):
        r=V((.535,y,0))
        g.rod(r-Z*3.714,r+Z*.677,.019,'brass',n=16)
        g.post(r-Z*3.724,Z,.059,.065,'black',.004)
        g.post(r-Z*3.779,Z,.061,.057,'brass',.003)
        for z in [-3.08,-1.619,-.754,.478]:
            g.rod(r+Z*z,r*.55+Z*z,.023,'frame',n=12)
            g.post(r+Z*z,Z,.058,.042,'bronze',.006,n=16)
    g.pipe([(.252,-.022,-3.994),(.399,-.01,-4.028),(.564,.015,-3.969),
            (.613,.027,-3.731),(.614,.089,-2.867),(.653,.067,-2.247),
            (.547,.013,-1.461),(.47,.001,-.761)],.015,'black')

    # The locking collar has a circumferential rule. Narrow wire straps keep
    # the shutter cable off the sliding sections of the focusing assembly.
    for z,r in [(-1.821,.403),(1.616,.461)]:
        g.loop(Z*z,Z,r,.032,.124,'bronze',.008,88)
        for s in (-1,1):
            g.loop(Z*(z+.061*s),Z,r+.005,.024,.014,'gold',.003,88)
        for i in range(84):
            a=tau*i/84
            t=.079 if i%4==0 else .031
            g.box(az(a)*r+Z*(z+.052-t*.5),(.005,.007,t),'black',q=rz(a))
    for y in [-.264,-.072]:
        for z in [-.773,.783]:
            g.box((.543,y,z),(.083,.063,.198),'black',.008)
            g.post((.594,y,z),X,.037,.031,'brass',.005,6)
    for i in range(3):
        g.post((.076,.419,-2.611+i*.053),Y,.161,.019,'brass',.006,n=16)
