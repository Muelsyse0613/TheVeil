"""Paper, plotting lamps, plate holders, and survey records at human scale."""
from math import pi, radians, sin, tau
from random import Random
from forge import O, V, X, Y, Z, az, rz


def lamp(g,p,k=1.):
    # An opal chimney rests inside a bent copper safety cage.
    v=V(p)
    with g.frame(v):
        def turn(z,h,r,m,r2=None):
            g.post(Z*z*k,Z,h*k,r*k,m,.004*k,n=40,r2=None if r2 is None else r2*k)
        def stem(z,r,d,m):g.torus(Z*z*k,Z,r*k,d*k,m,40)
        turn(.018,.034,.154,'frame')
        turn(.042,.024,.144,'bronze',.125)
        turn(.092,.079,.119,'brass',.082)
        turn(.141,.052,.056,'black')
        stem(.123,.072,.006,'gold')
        turn(.169,.036,.081,'bronze',.103)
        stem(.184,.103,.008,'brass')
        light=[(.069,.184),(.081,.21),(.088,.252),(.085,.297),
               (.071,.338),(.054,.373),(.047,.421)]
        g.turn(O,Z,[(r*k,z*k) for r,z in light],'light',48)
        for z,r in [(.178,.121),(.224,.127),(.331,.121),(.404,.092)]:
            stem(z,r,.005,'bronze')
        for i in range(8):
            n=az(tau*i/8)
            g.pipe([(Z*z+n*r)*k for z,r in [(.151,.072),(.188,.123),(.245,.128),(.306,.126),(.416,.096)]],.0047*k,'frame',7)
        turn(.413,.025,.121,'brass',.132)
        turn(.439,.042,.196,'frame',.084)
        turn(.479,.058,.079,'black')
        turn(.516,.021,.098,'bronze',.071)
        stem(.481,.084,.007,'brass')
        turn(.549,.058,.039,'black',.029)
        g.globe(Z*.59*k,.024*k,'brass',n=12)
        for j in range(14):
            n=az(tau*j/14)
            g.post(Z*.465*k+.079*k*n,n,.011*k,.007*k,'light',n=8)
        g.post((.118*k,0,.109*k),X,.064*k,.018*k,'black',.002,n=12)
        g.post((.154*k,0,.109*k),X,.024*k,.026*k,'brass',.003,n=16)


def binder(g,p,dx=.38,dy=.263,h=.066,m='wine',a=0):
    with g.frame(p,rz(a)):
        g.box((0,.002,h*.497),(dx-.024,dy-.018,h-.015),'pages',.005)
        for z in [.006,h-.006]:
            g.box((0,0,z),(dx,dy,.011),m,.004)
        g.box((0,.005-dy*.5,h*.5),(dx,.027,h),m,.011)
        for x in [-.432,-.327,.301,.411]:
            g.box((dx*x,.003-dy*.5,h*.5),(.007,.03,h+.002),'bronze',.002)
        g.box((-.022,-dy*.5-.009,h*.55),(dx*.25,.011,h*.42),'paper',.001)


def chest(g,p,r=0,width=1.66,rows=4):
    with g.frame(p,rz(r)):
        z=.241*rows+.13
        g.box((0,0,z*.486),(width-.046,.613,z-.042),'wood',.016)
        g.box((0,0,z),(width,.667,.082),'floor',.016)
        for i in range(rows):
            for sign in (-1,1):
                c=V((width*.24*sign,-.32,.214+.241*i))
                g.box(c,(width*.453,.087,.213),'oak' if i%2 else 'floor',.008)
                g.box(c-Y*.047,(width*.411,.009,.169),'wood',.004)
                g.box(c-Y*.066+Z*.036,(.195,.023,.079),'brass',.004)
                g.box(c-Y*.079+Z*.036,(.166,.008,.054),'pages',.002)
                g.rod(c-Y*.126-X*.072-Z*.022,c-Y*.126+X*.072-Z*.022,.012,'bronze')
                for j in (-1,1):
                    g.post(c-Y*.097+X*.071*j-Z*.022,Y,.073,.012,'bronze',n=10)


def ledgers(g):
    rng=Random(544)
    for a in [128,147,167]:
        # Backs face the wall, drawers and spines face inward.
        with g.frame(az(radians(a))*7.134,rz(radians(a)-pi/2)):
            chest(g,O,0,2.184,4)
            for i in range(4):
                g.box((0,0,1.12+i*.511),(2.13,.493,.061),'wood',.01)
            for x in [-1.041,0,1.041]:
                g.box((x,0,1.86),(.084,.49,1.593),'wood',.009)
            g.box((0,.234,1.85),(2.112,.037,1.581),'black')
            for i in range(3):
                for x in [-.956,.072]:
                    for k in range(10):
                        w=rng.uniform(.052,.103)
                        h=rng.uniform(.235,.445)
                        style=rng.choice(('wine','frame','ochre','wood','wood','archive'))
                        v=V((x+w*.5,rng.uniform(-.064,.043),1.161+i*.511+h*.5))
                        g.box(v,(w-.009,.314,h),style,.007)
                        for z in [.286,-.312]:
                            g.box(v+Z*(z*h)-Y*.157,(w-.008,.012,.014),'bronze',.002)
                        if k%3:g.box(v+Z*.037-Y*.158,(w-.025,.009,.055),'pages')
                        x+=w
    for ang in [43,62,81,101]:
        with g.frame(az(radians(ang))*7.134,rz(radians(ang)-pi/2)):
            chest(g,O,.003,2.41,3)
            for s in [-1,1]:
                m=rng.randint(1,4)
                for j in range(m):
                    binder(g,(s*.631,.01,.907+j*.074),.476,.325,.075,'wood',rng.uniform(-.16,.16))
            for j in range(rng.randint(2,4)):
                g.post((-.221+j*.112,.025,1.115),Z,.427,.051,'pages',.004,n=14)
                g.post((-.221+j*.112,.025,.998),Z,.019,.053,'bronze',.002,n=14)


def paper(g,p,a):
    with g.frame(p,rz(a)):
        g.box(O,(.631,.462,.004),'paper',.001)
        for i in range(10):
            g.box((0,-.174+i*.039,.0022),(.537,.0013,.001),'ink')
        for j in range(10):
            g.box((-.25+j*.056,0,.0022),(.0011,.374,.001),'ink')
        for r in [.037,.116,.169]:
            g.torus((.076,.019,.0025),Z,r,.001,'ink',60,5)
        for i in range(11):
            g.rod((.076,.019,.003),V((.076,.019,.003))+az(tau*i/11)*.167,.0009,'ink',n=6)
        g.box((-.177,.138,.0026),(.091,.019,.001),'ink')


def writing_table(g):
    with g.frame((-2.075,-4.478,1.014),rz(radians(-9))):
        g.box((0,0,-.06),(2.694,1.043,.119),'wood',.017)
        g.box((0,0,-.022),(2.71,1.07,.043),'oak',.009)
        g.box((0,0,-.077),(2.705,1.055,.015),'bronze',.003)
        for s in [-1,1]:
            for a in [-1,1]:
                g.post((s*1.174,a*.393,-.53),Z,.954,.059,'wood',.006,n=18,r2=.117)
        g.box((.36,.06,.005),(1.486,.785,.011),'archive',.004)
        paper(g,(.372,.072,.016),-.182)
        paper(g,(.413,.023,.021),.076)
        paper(g,(.438,.006,.027),.018)
        for i in range(3):
            q=V((.929,.143+i*.119,.067))
            g.post(q,X,.524,.051,'pages',.003,n=34)
            for x in [-.182,.171]:
                g.post(q+X*x,X,.023,.054,'wine',.002,n=32)
        for i in range(5):
            binder(g,(-.769,-.145,.004+i*.063),.551,.363,.063,['wine','wood','archive'][i%3],.25*sin(i))
        for j in range(2):
            binder(g,(1.11,-.296,.013+j*.073),.395,.273,.073,['wine','archive','wine'][j],-.33+.081*j)
        # Dividers lie on a plate sketch. The inkwell catches the flame.
        for i in [-1,1]:
            g.rod((.232,.126,.041),(.439,.064+i*.05,.049),.009,'gold',n=10,r2=.002)
        g.post((.234,.126,.046),Z,.026,.017,'brass',.003,n=18)
        g.post((.052,.091,.048),Z,.074,.052,'lens',.009,n=8)
        g.post((.052,.091,.091),Z,.029,.043,'brass',.006,n=20)
        g.rod((.052,.091,.097),(-.033,.112,.373),.008,'wood',n=10,r2=.002)
        lamp(g,(-.272,.264,.006),1.101)
        return g.at((-.272,.264,.323))


def furnish(g):
    ledgers(g)
    lamp(g,(-4.328,5.697,2.709),.866)
    wick=writing_table(g)
    stand=V((3.52,-.829,1.573))
    g.post(stand-Z*.123,Z,.35,.065,'frame',.012,22)
    g.post(stand-Z*.036,Z,.069,.163,'brass',.008,24)
    lamp(g,stand,.947)
    return wick,stand+Z*.31
