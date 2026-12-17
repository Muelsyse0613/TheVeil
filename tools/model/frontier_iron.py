"""K · Redrock Shelf. A deep seam cut behind the borough.

This is an industrial town seen at two different scales. Far away the red
bands, white mortar, paired girder towers, slim stacks and glass roofs tell the
story. At street level the two sheds are equipped with belt drives, capstans,
inclined trams, sprung buffers, cable guards and loose stock.
"""
from frontier_civil import *
from frontier_ward import BLOCKS,housing,starter_homes

WATER=-2.416
CUT=3.883
ROAD=.203
CLAY='884730'
CHALK='be9d73'
BLUE='384c50'

def channel(z):
    return -23.664+1.653*sin(.158*z)+1.016*cos(.274*z)+ramp(abs(z),21.,54.)*3.72*sin(.116*z)
def outer(z):
    return 3.016+.716*cos(z*.119)+.39*sin(z*.282)+1.177*ramp(abs(z),11.,37.)

def shelf(p,x,z):
    k=p.folded(x,z)
    b=p.rocky(x,z)
    dist=abs(x-channel(z))-outer(z)
    step=-z+1.569*k+.714*b+1.338*sin(x*.248)
    step2=abs(x-2.047)-17.813+1.373*k
    # Warm oxidised cliffs along the fault rising above a wet, pale meadow.
    y=.013+.48*k+.41*b+.873*sin(.114*x-.249*z)
    y+=(3.5+.411*b)*ramp(step,9.384,14.169)
    for j,(u,h) in enumerate([(18.6,3.12),(20.6,2.111),(22.21,2.316),(24.796,2.082),(27.52,2.428)]):
        y+=ramp(step-.926*sin(x*.216+j*.307),u-.734,u+.436)*(h+.527*b+.25*k)
    y+=ramp(step,22.13,44.67)*(5.63*k+1.03*b+1.793*sin(.266*x))
    y+=ramp(step2,.09,13.621)*(5.447+2.348*k+1.891*b)
    y+=ramp(z,14.17,31.61)*(4.07+3.172*k+.741*b)
    y-=ramp(z,4.95,7.523)*.743
    if x<-18.1:
        y+=ramp(-x,25,39)*(2.991+1.47*k)
        y+=(WATER-1.073+.224*b-y)*ramp(dist+.39*k,4.275,-.53)
        y+=.944*ramp(dist,2.936,.727)*ramp(dist,-1.241,.293)
        # A shallow cut reveals the carriage road on the approach to the
        # bridge. The cliff resumes downstream of the western abutment.
        cut=ramp(x,-36.417,-30.117)*ramp(x,-26.128,-28.618)*ramp(z,-5.573,-2.631)*ramp(z,5.283,.371)
        y+=(min(y,.963-.39*(x+29.011)+.417*k+.39*b)-y)*cut
    # Accessible mine shelf to the right. A broad escarpment remains behind
    # it, but the ore line and carriage turntable have level foundations.
    r=ramp(x,-1.118,4.66)*ramp(x,22.388,18.826)*ramp(-z,8.92,11.56)*ramp(-z,21.261,18.05)
    y+=(CUT-y)*r
    toe=.208+(CUT-.208)*ramp(-z,10.5,11.186)
    y+=(toe-y)*ramp(x,2.6,4.18)*ramp(x,19.6,18.2)*ramp(-z,9.146,9.96)*ramp(-z,11.982,11.24)
    # Continue the ore band directly up to the mouth of the underground gallery.
    adit=CUT+(5.463+.34*k)*ramp(-z,17.426,18.921)
    y+=(max(y,adit)-y)*ramp(x,10.8,13.907)*ramp(x,20.,16.62)*ramp(-z,17.327,18.125)*ramp(-z,23.161,19.356)
    return y

def building_lots(p):
    for j,(x,y,z,r) in enumerate(BLOCKS):
        p.flat(x,y,z,8.271,5.987,r,1.461,tag='block%d'%j)
    p.flat(-4.624,.164,1.859,8.261,5.967,0,1.614,tag='town')
    p.flat(4.636,.266,-6.171,7.946,6.23,0,1.451)
    p.flat(-9.614,.235,-14.37,14.804,7.687,0,2.638,tag='mill')
    p.flat(11.415,CUT,-14.376,15.683,6.36,0,.621,tag='mine')
    p.clear(11.415,-17.652,15.683,1.814,0,'mine')
    p.flat(-29.23,.53,-2.11,2.59,3.086,0,1.71)
    p.flat(-18.237,.281,-2.11,1.763,2.973,0,1.25)
    p.flat(13.648,.222,-5.92,8.55,6.33,0,1.51,tag='depot')
    supply(p,'camp',13.502,.164,1.882,.047,.945)
    supply(p,'bunker',-13.601,.232,-6.129,.038,.984)
    # The central hoist projects above the two bins. Use their cornice for
    # picking, or empty air beside the hoist hides the coal yard behind it.
    supply(p,'granary',-13.654,.164,1.806,-.041,.953,eaves=6.621)
    # Two inherited routes and the grade for the future transverse streets.
    p.road([(-18.937,.252,-2.111),(-15.81,.217,-2.105),(-2.35,ROAD,-2.025),
            (12.138,ROAD,-2.094),(17.867,.245,-2.0),(22.817,1.828,-1.353),
            (28.611,3.145,-3.59),(33.891,4.576,-7.461),(42.453,5.878,-6.897),(62.316,6.581,3.251)],
           1.858,True,'976447')
    p.road([(-28.761,.395,-2.11),(-30.693,.86,-2.432),(-36.673,3.656,-5.814),
            (-41.82,5.106,-11.747),(-52.12,5.579,-13.921),(-71.334,7.69,-9.983)],1.928,True,'95664c')
    p.road([(-.111,-1.49,22.107),(-.121,-.461,13.012),(-.08,-.462,9.42),
            (-.078,-.168,5.891),(-.109,.165,2.628),(-.108,.205,-2.023),
            (.172,.247,-8.851),(1.359,1.031,-11.079),(2.123,3.768,-15.033),(4.876,CUT,-15.583)],
           1.42,True,'896047')
    for x in (-9.171,9.102):
        p.road([(x,-.46,13.52),(x,-.461,8.883),(x,-.186,5.88),(x,.156,3.106),
                (x,.196,-1.999),(x,.215,-7.572),(x,.221,-9.57)],1.406,paint=False)
    p.road([(-17.22,-.193,5.961),(-9.166,-.191,5.942),(-.11,-.183,5.921),
            (8.871,-.187,5.881),(17.409,-.172,5.953)],1.67,paint=False)
    p.road([(-16.93,.214,-9.944),(-9.8,.22,-9.818),(.097,.214,-9.852)],1.47,paint=False)

def ironbridge(p):
    m=p.bg
    # The ruined works was served from the west by a two-arch turnpike.
    with m.at(-23.817,.417,-2.113,-.001):
        for sign in (-1,1):
            with m.at(sign*2.354,-1.869,0):
                vault(m,2.143,1.461,-1.132,1.132,1.714,'8f6248',CHALK,.223,13)
            for x,w in ((0.,.639),(sign*4.879,.89)):
                if sign<0 and x==0:continue
                dock._rounded(m,x,-3.263,0,w,3.089,2.69,.124,'815b43',STONE)
                m.box(x,-2.161,0,w+.109,.151,2.707,CHALK,STONE)
                if x==0:
                    for s in (-1,1):
                        m.box(x,.109,s*1.047,w*.594,.672,.321,CLAY,MASONRY)
                        m.box(x,.448,s*1.047,w*.684,.081,.39,SAND,STONE)
            m.box(.0,-.139,sign*1.102,10.237,.179,.184,SAND,STONE)
            m.box(.0,.139,sign*1.087,10.31,.259,.179,'88654d',STONE)
            m.box(0,.299,sign*1.088,10.318,.103,.228,LIME,PLASTER)
        m.box(.0,-.071,0,10.39,.138,2.219,'856b54',TARMAC)
        for s in (-1,1):
            for t in (-1,1):
                m.box(4.803*s,.199,1.094*t,.411,.541,.398,'765c43',STONE)
                m.box(4.803*s,.496,1.094*t,.509,.103,.483,SAND,PLASTER)
                rail._lamp(m,4.803*s,.549,1.094*t,.673,True)
    p.marker('turnpike',(-23.817,.793,-2.113),[10.516,3.711,2.433],'赤岩双孔驿桥')
    for x in (-28.918,-18.637):
        end=x+(2.163 if x>-23 else -1.692)
        dy=-.069 if x>-23 else .174
        m.prism(((x+end)*.5,.301+dy,-2.108),((end-x)*.5,dy,0),(0,.126,0),(0,0,1.098),'8c7259',TARMAC)
    rail_edge(p,[(-29.224,-1.047),(-30.474,-1.217),(-31.61,-1.605),(-32.72,-2.227)])
    rail_edge(p,[(-29.193,-3.259),(-30.277,-3.501),(-31.217,-3.981),(-32.79,-4.748)])

def abandoned(p):
    m=p.bg
    # Old bottle kiln, lower chamber still intact but the bell is open.
    with m.at(4.34,.273,-5.687,-.151):
        m.cyl(0,.014,0,1.793,.441,'7c6553',STONE,25,1.746)
        m.cyl(0,.411,0,1.629,1.814,'703c2e',MASONRY,24,1.496)
        for i in range(7):
            with m.at(rot=i*TAU/7):
                victorian._panel(m,0,.751,1.639,.536,.552,INK,IRONWORK)
                victorian._arc_band(m,0,1.031,1.592,.263,.094,.117,'bd946b',STONE,9,True)
                for s in (-1,1):m.box(s*.311,.72,1.648,.088,.643,.098,SAND,STONE)
        rng=random.Random(721)
        tops=[rng.uniform(3.722,4.385) if not i in (3,4,5) else 3.248 for i in range(24)]
        for i in range(24):
            t0,t1=TAU*i/24,TAU*(i+1)/24
            h0,h1=tops[i],tops[(i+1)%24]
            def pt(t,h,r=0):
                radius=1.486-.379*(h-2.216)+r
                return (radius*cos(t),h,radius*sin(t))
            mid=t0+.112
            normal=(cos(mid),.38,sin(mid))
            for r,c in ((0,'884331'),(-.143,'382a21')):
                m.face([pt(t0,2.216,r),pt(t1,2.216,r),pt(t1,h1,r),pt(t0,h0,r)],c,MASONRY,normal if not r else scale(normal,-1))
            m.face([pt(t0,h0),pt(t1,h1),pt(t1,h1,-.143),pt(t0,h0,-.143)],'96644a',STONE,Y)
        for y,r in ((1.263,1.611),(2.014,1.555),(2.721,1.337),(3.134,1.185)):
            m.cyl(0,y,0,r,.077,'504436',IRONWORK,24,r-.027,caps=False)
        for angle in (.012,2.391,4.221,5.102):
            with m.at(rot=angle):
                m.box(0,1.036,1.768,.198,1.944,.191,'603725',TIMBER)
                m.beam((0,.016,2.31),(0,2.236,1.642),.129,'785036',TIMBER)
        chipped_wall(m,(-3.028,.031,-2.118),(-2.979,.015,1.611),.742,.415,'816345',seed=83)
        chipped_wall(m,(-2.612,.025,-2.188),(.376,.015,-2.172),.892,.396,'794c39',seed=471)
        strewn(m,2.179,.051,.076,619,1.08,37,'9a5d41')
        strewn(m,-2.337,.046,.018,32,.632,21,'694536')
    for j in range(14):
        u=p.seed.uniform(4.215,5.729)
        v=p.seed.uniform(-4.524,-3.266)
        p.put('bush2',u,.257,v,p.seed.uniform(0,pi),p.seed.uniform(.546,1.21))
    p.marker('kiln',(4.34,3.957,-5.687),[4.115,4.574,4.225],'旧焙烧窑')

def furnace_hall(m):
    """Three sawtooth bays with glazed north lights and brick lintels."""
    # Facade has front and back arches, and the side roof slopes are closed.
    m.box(0,.146,0,6.084,.289,4.917,'6c6158',STONE)
    m.box(0,1.574,0,5.719,2.768,4.259,'79422e',MASONRY)
    for side in (-1,1):
        with m.at(rot=pi if side<0 else 0):
            for j in range(5):
                x=(j-2)*1.169
                with m.at(x,.179,2.367):
                    victorian._opening(m,1.172,2.864,.399,.334,1.819,'904b36',j%2==0,False,'b39571',.085,9,True)
            for j in range(6):
                x=(j-2.5)*1.169
                m.box(x,1.591,2.341,.181,2.946,.224,CLAY,MASONRY)
                m.box(x,.431,2.377,.287,.357,.295,ASH,STONE)
                m.box(x,2.515,2.419,.216,.14,.231,'d2a876',PLASTER)
            m.box(0,2.923,2.332,6.096,.238,.291,CLAY,MASONRY)
            m.box(0,3.044,2.353,6.133,.122,.32,LIME,PLASTER)
        with m.at(rot=side*pi/2):
            m.box(0,1.604,2.899,4.851,2.956,.19,'8a4935',MASONRY)
            for x in (-1.539,1.539):sash(m,x,.839,3.007,.619,1.131,True,SAND)
            freight_door(m,0,.276,3.007,1.62,1.916,'415044')
            m.box(0,3.041,2.924,4.984,.131,.342,LIME,PLASTER)
    for j in range(3):
        with m.at(-2.008+j*2.008,3.035,0):
            for s in (-1,1):
                m.face([(-1.025,0,s*2.421),(.627,1.227,s*2.421),(1.025,0,s*2.421)],
                       '904b33',MASONRY,(0,0,s))
                m.beam((-1.032,.059,2.438*s),(.633,1.309,2.438*s),.085,LIME,PLASTER)
                m.beam((1.006,.062,2.438*s),(.633,1.309,2.438*s),.086,LIME,PLASTER)
            m.prism((-.209,.718,0),(.837,.609,0),(0,.062,0),(0,0,2.587),'405356',SLATES)
            m.box(.626,1.358,0,.132,.094,5.294,'67786b',METAL)
            for i in range(13):
                z=-2.414+.402*i
                m.beam((-1.049,.173,z),(.644,1.377,z),.029,'597170',IRONWORK)
                m.beam((.997,.049,z),(.624,1.367,z),.041,IRON,IRONWORK)
                if i==12:break
                pts=[(1.009,.056,z),(.608,1.337,z),(.608,1.337,z+.4),(1.009,.056,z+.4)]
                m.face(pts,'c58a48',WINDOW if i%3 else DARK_GLASS,Y)
            for h in (.381,.712,1.007):m.box(1.017-.3*h,h,0,.038,.041,4.912,IRON,IRONWORK)
    # Forge smoke cowls emerge from the non-glazed side of the roof.
    for j in (-1,1):
        x=-.171+2.008*j
        dock._profile(m,x,3.33,-1.727,[(0,.319),(.944,.291),(1.164,.23),(1.476,.236),(1.531,.268)],BLUE,METAL,12)
        m.cyl(x,4.806,-1.727,.351,.238,'536664',METAL,12,.094)
        for ro in (0.,1.57):
            with m.at(x,4.765,-1.727,ro):m.box(0,0,0,.039,.163,.527,IRON,IRONWORK)

def engine(m):
    """Cornish-influenced ironworks power house, with a clear flywheel bay."""
    for x in (-1.716,1.716):
        m.box(x,2.442,0,.664,4.579,3.72,'8f4936',MASONRY)
        m.box(x,.361,0,.864,.736,4.083,'736252',STONE)
        m.box(x,4.765,0,.894,.227,3.814,CHALK,PLASTER)
        for z in (-1.869,1.869):
            m.box(x,2.493,z,.317,4.767,.197,'a2533e',MASONRY)
            for y in (1.255,3.47,4.492):
                m.box(x,y,z,.48,.119,.287,LIME,PLASTER)
        with m.at(rot=math.copysign(pi/2,x)):
            for j in (-1,0,1):
                with m.at(j*1.247,.206,2.209):
                    victorian._opening(m,1.246,4.478,.338,1.196,3.433,'8b4733',True,trim=CHALK,count=9,large=True)
                sash(m,j*1.247,.397,2.206,.462,.594,False,SAND)
    m.box(0,1.963,-.479,3.381,3.841,2.787,'6a3c2b',MASONRY)
    m.box(0,3.986,0,3.566,1.741,3.763,'874632',MASONRY)
    m.box(0,.141,0,4.422,.267,4.092,ASH,STONE)
    for r in (0.,pi):
        with m.at(rot=r):
            if r==0:
                with m.at(0,1.643,-.0):
                    vault(m,1.381,1.539,1.749,1.984,2.786,'8b4931',CHALK,.149,13)
                m.box(0,1.665,.924,2.78,2.963,.317,'292d29',IRONWORK)
                for s in (-1,1):
                    m.box(s*1.281,1.817,1.062,.139,2.77,.151,'4c5f57',IRONWORK)
                    m.box(s*1.279,1.431,1.277,.279,.519,.559,IRON,IRONWORK)
                m.rod((0,1.659,.703),(0,1.659,2.016),.144,GILT,METAL,13)
                pit._guard(m,(-1.446,.261,2.013),(1.444,.261,2.013),.477,.639)
            else:
                for x in (-.914,0,.914):sash(m,x,.734,1.879,.61,1.56,True,SAND)
            for x in (-.879,0,.879):sash(m,x,3.567,1.989,.589,.802,True,LIME)
            m.box(0,4.51,1.942,3.397,.174,.232,CLAY,MASONRY)
            victorian._frieze(m,0,4.652,1.956,4.275,.229,.178)
            m.box(0,4.764,1.945,4.437,.166,.344,SAND,PLASTER)
    valley._gable(m,4.352,3.918,4.857,1.423,CLAY,'39484a',SLATES,.127,CHALK)
    with m.at(0,6.018,0):
        m.box(0,.343,0,3.936,.61,.861,'384747',TIMBER)
        for s in (-1,1):
            for i in range(11):
                x=(i-5)*.351
                m.box(x,.411,s*.438,.291,.314,.034,'e2a362',WINDOW)
        m.roof(0,.639,0,4.234,.434,1.112,'46554c',.18,.068,SLATES)

def engine_wheel(p):
    m=p.mesh('fr_flywheel')
    for s in (-1,1):
        pit._cog(m,.108*s,.163*s,1.314,.067,'7f3526',36)
        pit._cog(m,.05*s,.114*s,1.289,.112,'8f452f',36)
        m.rod((0,0,.072*s),(0,0,.219*s),.265,CLAY,METAL,18,.213)
    pit._cog(m,-.13,.13,1.177,.057,'49362b',36)
    m.rod((0,0,-.266),(0,0,.293),.149,GILT,BRASSWORK,16)
    for j in range(10):
        a=TAU*j/10
        def pt(r,t,z=0):return (r*cos(a)-t*sin(a),r*sin(a)+t*cos(a),z)
        m.beam(pt(.17,0),pt(1.188,0),.091,'a34f39',METAL,.133)
        for s in (-1,1):
            m.beam(pt(.883,0),pt(1.157,.122*s),.053,'b16340',METAL,.071)
            for q in (-1,1):
                m.rod(pt(1.221,.063*s,.096*q),pt(1.221,.063*s,.128*q),.028,'b58d59',BRASSWORK,6)
    m.box(.232,.0,.179,.413,.137,.119,CLAY,METAL)
    m.rod((.481,.0,.116),(.481,.0,.237),.078,GILT,BRASSWORK,9)

def ironworks(p):
    engine_wheel(p)
    key='done_mill'
    m=p.mesh('fr_mill')
    a,b,c=-9.613,.235,-14.331
    f=p.pin('mill',a,b,c,0,1.,key)
    f.add('fr_mill')
    p.marker('mill',(a,b+6.32,c),[14.264,7.713,6.981])
    yardsurface(m,14.337,7.157,'6d5b4f',GRAVEL)
    with m.at(-2.981,.091,.117):engine(m)
    with m.at(2.857,.091,-.249):furnace_hall(m)
    p.rotor(key,'fr_flywheel',a-2.981,b+1.75,c+1.623,0,1.,-.743)
    for x,h,r in ((-6.113,11.93,.519),(-4.819,9.365,.371)):
        z=-2.278
        chimney(m,x,.078,z,h,r,CLAY)
        for y,d in ((h-1.036,.224),(h-.516,.151)):
            m.cyl(x,y,z,r*1.019,d,'b99a73',PLASTER,15,caps=False)
        f.smoke(x,h+.179,z,.792,.287)
    for x in (.674,4.694):f.smoke(x,5.097,-1.972,.331,.156)
    for x in (-6.591,-5.921):
        dock._profile(m,x,.109,.469,[(.0,.302),(.279,.282),(1.909,.271),(2.235,.251),(2.332,.084)],FERRO,METAL,13)
        for y in (.32,.773,1.631,2.116):m.cyl(x,y,.469,.311,.077,'917c55',BRASSWORK,12,caps=False)
        dock._tube(m,[(x,2.393,.469),(x,2.548,.469),(x+.182,2.7,.469),(-5.046,2.7,.469)],.051,GILT,BRASSWORK)
    with m.at(-.524,.103,.481):pit._coal_bin(m,635)
    with m.at(6.484,.097,-.415,pi/2):pit._coal_bin(m,721)
    for j in range(9):
        m.box(2.499+j*.296,.213,2.748,.124,.224,.734,'524b3d',IRONWORK)
    for s in (-1,1):
        m.box(3.687,.346,2.749+s*.261,2.864,.061,.061,IRON,IRONWORK)
    f.add('pit_tub',3.483,.389,2.738,-.027,.72)
    for x in (-5.33,-.708,5.986):f.lamp(x,.089,2.769,.98)
    f.walk((-5.24,.104,3.133),(1.908,.104,3.107))
    f.add('harbor_cask',-4.287,.098,2.512,.109,.799)
    f.add('harbor_crate',-.487,.099,2.21,-.071,.861)
    w=p.pin('mill',a,b,c,0,1.,'work_mill')
    w.add('fr_stage1',-3.487,0,.649,0,.883)
    w.add('fr_stage0',3.309,0,-.648,pi,.922)
    w.add('pass_derrick',1.99,.037,2.904,.061,.712)
    w.lamp(-6.715,.061,-2.511)
    w.walk((-3.031,.041,-2.216),(3.638,.041,-2.216))


def cable_station(m):
    """A pair of compound timber bents. Ropeways run in the local XY plane,
    the inboard cheek carries an inclined frame and an open service balcony.
    """
    for z in (-1.104,1.104):
        # Splayed legs and plated connections at every full cross tie.
        def foot(sign,t):
            return (sign*(1.926-1.5*t),.311+t*7.302,z)
        for s in (-1,1):
            x=s*1.923
            m.box(x,.285,z,.678,.491,.631,'7b6c5b',STONE)
            m.box(x,.563,z,.753,.12,.738,SAND,PLASTER)
            m.beam(foot(s,0),foot(s,1),.216,FIR,TIMBER,.237)
            m.beam(add(foot(s,.015),(0,0,.146)),add(foot(s,1),(0,0,.146)),.041,'664139',IRONWORK,.147)
        for i in range(5):
            a=i*.2
            b=(i+1)*.2
            for s in (-1,1):
                m.beam(foot(s,a),foot(-s,b),.094,'986141',TIMBER,.121)
                t=foot(s,b)
                m.box(*t,.289,.296,.282,'773b2b',IRONWORK)
                for sx in (-.104,.104):
                    m.box(t[0]+sx,t[1],t[2]+.152,.041,.081,.045,'ca9a5c',BRASSWORK)
            m.beam(foot(-1,b),foot(1,b),.128,'77472e',TIMBER,.123)
        m.box(0,7.672,z,3.319,.267,.221,RUST,IRONWORK)
        for x in (-1.459,1.459):
            m.beam((x,7.513,z),(x*.485,6.188,z),.115,FIR,TIMBER)
        for y in (3.287,6.276):
            m.box(0,y,1.302*z,3.322,.126,.614,'624b39',TIMBER)
            handrail(m,(-1.574,y+.072,1.515*z),(1.577,y+.072,1.515*z),.536,.812,FERRO)
        m.box(0,7.934,z,.577,.284,.277,'403735',IRONWORK)
        m.rod((0,8.081,z-.213),(0,8.081,z+.213),.134,'946932',BRASSWORK,13)
    m.rod((0,8.081,-1.508),(0,8.081,1.508),.087,IRON,IRONWORK,12)
    for s in (-1,1):
        def point(t,z0):return (s*(1.926-1.5*t),.311+t*7.302,z0)
        for j in range(4):
            a,b=.25*j,.25*(j+1)
            m.beam(point(a,-1.107),point(a,1.107),.106,'856445',TIMBER)
            m.beam(point(a,-1.107),point(b,1.107),.078,'9b6d44',TIMBER,.127)
            m.beam(point(a,1.107),point(b,-1.107),.076,'744632',TIMBER,.077)
        m.beam(point(1,-1.107),point(1,1.107),.103,OAK,TIMBER)
    # Shaft cage and roof over the dog clutch.
    pit._rungs(m,.324,1.739,.246,7.061,.427,RUST)
    for x in (-1.376,1.376):
        for z in (-1.111,1.111):m.box(x,8.451,z,.102,1.726,.111,'80553d',TIMBER)
    valley._gable(m,2.947,2.435,9.361,.541,'70543d',BLUE,ROOF,.181,SAND,TIMBER)
    for s in (-1,1):
        m.box(.795,2.109,s*.922,.154,4.131,.151,IRON,IRONWORK)
        m.box(1.479,2.104,s*.922,.122,4.061,.137,IRON,IRONWORK)
        for i in range(5):m.box(1.132,.733+i*.226,s*.872,.739,.173,.076,OAK,TIMBER)
    m.box(1.146,.58,0,.889,.181,1.862,STEEL,IRONWORK)
    post._flag(m,.994,9.659,-.185,1.436)

def loading_tower(p,m,key):
    # The bearing axis of both rotating sheaves follows the diagonal slope
    # between the upper shoulder and the lower transfer shed.
    x0,z0=9.468,-14.379
    x1,z1=1.853,-8.912
    dx,dz=x0-x1,z0-z1
    span=hypot(dx,dz)
    rot=-atan2(dz,dx)
    upper=CUT+.104
    with m.at(x0,upper,z0,rot):
        cable_station(m)
    for s in (-1,1):
        x,y,z=coords(x0,upper,z0,rot,0,8.081,s*.623)
        p.rotor(key,'pit_sheave',x,y,z,rot,.653,s*.582)
    low=2.917
    with m.at(x0,0,z0,rot):
        # Two independent running ropes, a stretched guard and a set of dampers.
        for s in (-1,1):
            b=s*.623
            start=(-.542,upper+8.698,b)
            end=(-span,low,b)
            dock._cable(m,start,end,.213,.034,'242929',12,IRONWORK)
            dock._cable(m,(-.887,upper+8.002,b),(-span,low-.575,b),.178,.027,IRON,10,IRONWORK)
            m.rod((.815,upper+.997,b),(.815,upper+8.117,b),.025,'322d24',IRONWORK,6)
            t=.371 if s<0 else .612
            u,v,w=add(mix(start,end,t),(0,-4*t*(1-t)*.213,0))
            m.rod((u,v,w-.122),(u,v,w+.115),.107,'3a3831',IRONWORK,10)
            m.beam((u,v,w+.097),(u,v-.923,w+.097),.063,'4a392c',IRONWORK)
            for q in (-1,1):
                m.beam((u,v-.774,w+.085),(u+q*.458,v-1.228,w+.085),.038,'775039',IRONWORK)
            m.box(u,v-1.437,w+.083,.959,.492,.614,'6d4937',TIMBER)
            m.box(u,v-1.199,w+.083,1.026,.056,.671,'463b2e',IRONWORK)
            if s>0:pit._spoil(m,u,v-1.162,w+.083,.948,.602,.183,872,7)
        with m.at(-span,.222,0):
            m.box(0,.256,0,1.491,.539,1.781,'806853',STONE)
            for z in (-.784,.818):
                for x in (-.537,.537):m.box(x,1.457,z,.133,2.781,.121,FIR,TIMBER)
                m.box(0,2.647,z,1.617,.186,.176,OAK,TIMBER)
                m.beam((-.52,.33,z),(.535,2.558,z),.093,'976940',TIMBER)
                dock._wheel(m,0,2.384,z,.341,0,'6c4933',7)
            m.box(0,1.226,0,1.279,.744,1.47,CLAY,TIMBER)
            pit._spoil(m,0,1.611,0,1.282,1.518,.427,889,13)
            handrail(m,(-.692,.091,1.155),(.892,.091,1.158),.512,.782,FIR,True)

def headwall(p,m,key):
    # The pit portal is cut in front of the ridge, with three successive
    # brick rings around the dark opening and a stepped retaining parapet.
    x,y,z=15.04,CUT+.081,-16.211
    with m.at(x,y,z):
        for side in (-1,1):
            m.box(2.003*side,2.048,-.723,1.938,4.018,2.319,'7f583e',STONE)
            m.box(1.203*side,1.362,.463,.367,2.831,.397,'95482f',MASONRY)
            for j in range(7):
                m.box(1.265*side,.176+j*.236,.651,.559,.205,.231,tint(CHALK,.816+.097*(j%3)),STONE)
            m.box(1.254*side,1.729,.622,.704,.208,.346,LIME,PLASTER)
            for i in range(2):
                sx=side*(1.951+i*.746)
                m.prism((sx,1.713,.579),(.215,0,0),(0.,1.716,-.263),(0.,0.,.312),'715640',STONE)
                m.box(sx,3.423,.317,.542,.144,.726,'aca183',STONE)
        with m.at(0,1.74,0):
            vault(m,1.041,1.162,-1.263,.463,2.267,'894b35',SAND,.423,15)
        m.box(0,4.079,-.752,6.42,.316,2.623,'b49570',STONE)
        handrail(m,(-3.023,4.251,.429),(3.09,4.251,.426),.626,1.09,FIR,True)
        m.box(0,1.854,-1.315,2.941,3.691,.16,'171e1c',IRONWORK)
        panel(m,.0,3.619,.497,1.994,.412,'293c38',ENAMEL)
        for x0 in (-.713,.0,.713):
            victorian._stroke(m,(x0-.113,3.511),(x0+.116,3.737),.516,.024,GILT,BRASSWORK)
            victorian._stroke(m,(x0+.113,3.511),(x0-.116,3.737),.516,.024,GILT,BRASSWORK)
        for t in (-1.,1.):
            m.box(.329*t,.103,1.781,.068,.112,5.588,'5b5143',IRONWORK)
            m.box(.329*t,.169,1.781,.103,.029,5.59,'8b826f',METAL)
            rail._lamp(m,1.927*t,3.548,.331,.71)
            p.lamp_source(x+1.927*t,y+3.83,z+.331,key,.641)
        for i in range(15):
            m.box(0,.049,-.94+.377*i,1.107,.076,.164,'5a412f',TIMBER)
        m.box(0,.208,4.523,1.12,.231,.16,'6e442d',TIMBER)
    for s in (-1,1):
        p.put('pit_tub',x,y+.186,z+2.091+s*.868,pi*.5,.923,key)

def mine(p):
    m=p.mesh('done_mine')
    base='done_mine'
    p.marker('mine',(10.456,CUT+8.558,-14.259),[15.017,10.431,8.16])
    with m.at(11.352,CUT,-14.706):yardsurface(m,15.297,7.301,'745645',GRAVEL)
    loading_tower(p,m,base)
    headwall(p,m,base)
    with m.at(5.279,CUT+.088,-16.39,-.41,.834):
        small_lodge(m,'735038','3f5151',True)
    for x,z,r in ((7.426,-11.951,.72),(5.329,-12.026,.889),(12.393,-11.966,.921)):
        pit._spoil(m,x,CUT+.11,z,1.953,1.503,r,round(x*711),13)
    for s in (-1,1):
        p.lantern(10.993+s*7.29,CUT+.105,-11.419,base,0,.891)
    p.fume(*coords(5.279,CUT+.088,-16.39,-.41,-.896,2.614,-.35),base,.404,.132)
    p.walk((13.183,CUT+.104,-12.226),(13.189,CUT+.104,-15.281),base)
    p.walk((18.311,CUT+.104,-11.668),(18.244,CUT+.104,-14.831),base)
    p.put('harbor_crate',17.193,CUT+.099,-13.654,.28,.774,base)
    p.put('harbor_dray',16.733,CUT+.107,-12.577,-.154,.821,base)
    # Posts, caps and a warning line are part of the excavation.
    m.box(11.328,1.887,-10.851,15.692,4.173,.834,'7d503b',STONE,bottom=False)
    for x in (3.731,18.91):
        m.box(x,1.891,-11.476,.463,4.159,2.047,'8c5a42',STONE)
    for j in range(11):
        x=3.891+1.467*j
        m.prism((x,1.911,-10.264),(.174,0,0),(0,1.944,-.138),(0,0,.244),'814732',MASONRY)
        m.box(x,3.949,-10.378,.534,.267,.551,CHALK,STONE)
        if j<10:m.box(x+.734,3.957,-10.799,1.477,.161,1.026,SAND,STONE)
    m.box(11.33,.467,-10.366,15.74,.538,.297,'86664e',STONE)
    m.box(11.33,.787,-10.303,15.838,.104,.434,CHALK,STONE)
    handrail(m,(3.934,4.064,-10.423),(18.498,4.064,-10.423),.511,.913)
    for i in range(4):
        xx=12.894+i*1.39
        cliff(m,xx,6.391,-18.707,2.686,2.549+.17*cos(i*1.6),2.526,i*142,'744331',-.157,.03,2,.72)
    p.put('fr_stage1',14.783,CUT,-14.348,0,1.032,'work_mine')
    p.put('pass_derrick',7.669,CUT,-14.17,-.174,1.,'work_mine')
    p.put('harbor_crate',5.117,CUT,-15.618,.071,.799,'work_mine')
    p.lantern(10.317,CUT,-11.766,'work_mine',0,.874)
    p.walk((8.544,CUT+.044,-11.836),(12.161,CUT+.045,-11.852),'work_mine')
    # Idle mineral vein at the toe of the mine, always on the same shelf.
    old=p.mesh('lot_mine')
    with old.at(14.78,CUT,-15.853,-.12):
        m0=old
        m0.box(0,.986,-.237,2.988,1.839,.622,'654c39',STONE)
        m0.box(0,.821,.098,1.896,1.587,.064,INK,IRONWORK)
        for x in (-1.12,1.12):m0.box(x,.932,.174,.231,1.918,.309,'574133',TIMBER)
        m0.box(0,1.893,.193,2.841,.226,.382,'654531',TIMBER)
        for j in range(6):m0.box(.0,.169+.231*j,.177,2.216,.175,.093,'704d36',TIMBER)
        m0.beam((-.926,.146,.269),(.929,1.392,.263),.115,'4d3525',TIMBER)
        cliff(m0,0,-.88,-1.68,5.116,3.647,3.011,816,'79503e',.074,.01,2,.84)
        strewn(m0,0,.027,.424,661,1.441,25,'382c29')
    rng=random.Random(171)
    for j in range(16):
        x=rng.uniform(4.612,11.713)
        z=rng.uniform(-17.626,-12.731)
        p.put('fr_shale'+str(j%4),x,CUT-.141,z,rng.uniform(-.27,.071),rng.uniform(.297,1.449),'lot_mine')

def depot(p):
    x,y,z=13.558,.222,-6.128
    p.marker('depot',(x,y+3.453,z),[8.564,4.232,5.871])
    m=p.mesh('fr_freight')
    yardsurface(m,8.514,5.949,'816a56',TARMAC)
    m.box(0,.273,-.927,7.964,.367,3.957,'80644e',STONE)
    for j in range(35):
        m.box((j-17)*.226,.442,1.061,.217,.047,.584,tint(OAK,.93+.11*sin(3.747*j)),TIMBER)
    for s in (-1,1):
        m.box(0,.206,2.121+s*.359,8.013,.109,.087,IRON,IRONWORK)
        m.box(0,.264,2.121+s*.359,8.141,.046,.126,'938765',METAL)
        for u in (-3.861,3.861):
            m.box(u,.447,2.121+s*.428,.159,.527,.233,'693f30',TIMBER)
    for j in range(18):
        m.box((j-8.5)*.452,.151,2.121,.189,.114,1.284,'65442f',TIMBER)
    f=p.pin('depot',x,y,z,0,1.,'done_depot')
    f.add('fr_freight')
    f.add('valley_shed',0,.457,-.956,0,.887)
    f.add('pit_wagon',1.903,.281,2.097,0,.741)
    f.add('harbor_crate',-2.716,.459,.764,0,.681)
    f.add('harbor_crate',-.868,.457,.574,-.22,.771)
    f.lamp(-3.713,.431,.676,.866)
    f.walk((-2.319,.477,1.181),(2.492,.477,1.194))
    g=p.pin('depot',x,y,z,0,1.,'work_depot')
    g.add('fr_stage1')
    g.add('harbor_cases',3.676,.096,-.617,.214,.946)
    g.lamp(-3.661,.054,2.297,.747)


def razed_lane(p,m,x,z,length,rot=0,w=1.69,c='816a53'):
    pts=[]
    n=round(length/.365)
    for j in range(n+1):
        dx=(j/n-.5)*length
        xx=x+dx*cos(rot)
        zz=z-dx*sin(rot)
        pts.append((xx,p.sample(xx,zz),zz))
    p.lane(m,pts,w,True,c,TARMAC,.054)

def streets(p):
    m=p.mesh('done_town')
    # Gravel street grid becomes stone. Every transverse path respects the
    # gradual fall in ground down to the mill stream.
    razed_lane(p,m,.074,-2.033,36.231,0,2.104,'7c6652')
    razed_lane(p,m,.003,5.939,35.479,0,1.893,'806d57')
    for j in (-1,0,1):
        x=j*9.055-.087
        razed_lane(p,m,x,1.838,22.747,pi*.5,1.431,'83715b')
    for x in (-9.076,9.023):
        for z in (5.282,-2.819,-8.891):
            xx=x-.503 if x>0 else x+.492
            p.lantern(xx,p.sample(xx,z)+.064,z,'done_town',0,.997)
    for x0,x1,z in [(-17.387,-1.787,-2.443),(1.27,17.329,-2.487),(-16.84,-.43,-1.554),
                    (-8.124,8.172,5.561),(10.061,17.151,5.649),(-15.124,-9.739,6.252)]:
        p.walk((x0,p.sample(x0,z)+.097,z),(x1,p.sample(x1,z)+.097,z),'done_town')
    p.walk((-8.874,.298,-8.924),(-8.869,.244,2.058),'done_town')
    telegraph(p,[(-17.842,-3.193),(-9.182,-3.202),(-.713,-3.23),(8.561,-3.261),
                 (17.753,-3.214)],3.519,.311,'done_town')
    for i,(x,z) in enumerate([(-18.6,.39),(-18.9,2.687),(-18.983,5.483),
                              (18.651,.217),(18.024,3.633),(18.631,8.832),
                              (-17.97,-6.589),(-17.886,-8.74)]):
        p.clear(x,z,1.383,1.08)
        p.put('elm2',x,p.sample(x,z)-.08,z,3.024*i,.792+.131*sin(i*.87),'done_town')

def hills(p):
    # Sandstone escarpment, pockets of surface coal and a broken talus fan.
    rng=random.Random(8223)
    for j in range(63):
        x=rng.uniform(-37.716,32.821)
        z=rng.uniform(-31.4,-20.327)
        if x<0 and x>-18:z-=.716
        h=p.sample(x,z)
        if h<=2.481 or p.cleared(x,z,2.08):continue
        height=rng.uniform(2.79,5.23)
        w=rng.uniform(2.96,6.84)
        c=rng.choice(('774936','82523c','7d4836','875943','91553d'))
        cliff(p.bg,x,h-height*.813,z,w,height*1.054,rng.uniform(1.922,4.865),j*32,c,-.171+.062*sin(j),.265*cos(x*.126),4,.71)
    for j in range(38):
        x=rng.uniform(-18.551,25.218)
        z=rng.uniform(-21.68,-18.329)
        if p.cleared(x,z,.467):continue
        h=p.sample(x,z)
        if h<=1.625:continue
        r=rng.uniform(.76,2.8)
        c=rng.choice(('4b3931','664535','372e28','72503d','634233'))
        cliff(p.bg,x,h-.73,z,r*2.21,r*.586,1.713,j*126,c,-.207,.073+sin(x*.6)*.091,2,.63)
    for s in (-1,1):
        bank(p,lambda z:(channel(z)+outer(z)*s,z),340,'77553c',32,.413)
    p.vegetation=lambda x,y,z,a,b:(a*(.794 if z>4 else 1.476),.367 if y<1.7 else .083,
                                     .954-.37*near(x,z,.4,15.51,28.63,7.94))
    p.scatter(1.29,.23,.49,1.457,.69,True)
    # Keep the western bridge head visible above the near bank.
    for mesh,trees in p.inst[''].items():
        if mesh.startswith(('pine','elm','fir')):
            trees[:]=[row for row in trees if not (-33.83<row[0]<-26.11 and -1.444<row[2]<4.238)]
    for j in range(251):
        x=rng.uniform(-18.7,18.833)
        z=rng.uniform(-18.129,14.885)
        key=p.cleared(x,z,-.357)
        if not key or key=='-' or p.kerb(x,z)[0]<.091:continue
        y=p.sample(x,z)
        if j%7==1 and key!='mine':
            p.put('elm1',x,y-.033,z,rng.random()*TAU,rng.uniform(.275,.628),'lot_'+key)
        else:
            p.put('bush1',x,y-.025,z,rng.random()*TAU,rng.uniform(.476,1.43),'lot_'+key)
    for j in range(49):
        x=rng.uniform(-19.,20.)
        z=rng.uniform(15.824,24.313)
        if p.kerb(x,z)[0]<.641:continue
        y=p.sample(x,z)
        p.put('elm%d'%(j%4),x,y-.211,z,rng.random()*TAU,rng.uniform(.541,.88))

def old_settling_beds(p):
    """Vestiges of the first workings become building material for the borough."""
    for j,(key,x,y,z,r) in enumerate([
            ('mill',-10.916,.235,-14.377,.133),
            ('block4',-13.727,-.463,10.495,.24),
            ('block3',-4.173,.232,-6.461,2.811),
            ('granary',-13.769,.164,1.219,.251),
            ('depot',13.283,.222,-6.485,-.116)]):
        m=p.mesh('lot_'+key)
        with m.at(x,y,z,r,(1.32,.783,.865,.913,1.117)[j]):
            if j!=3:chipped_wall(m,(-2.611,0.,-1.041),(.536,0.,-1.041),.498,.317,'785442',seed=21+j)
            if j not in (1,4):chipped_wall(m,(-2.647,0.,-.839),(-2.648,0.,1.631),.637,.349,'86583c',seed=422-j)
            for u in (-.546,.194,1.303):
                h=.143+.134*sin(1.352*u+j)
                m.box(u,h,1.445,.356,.241+h,.403,'835039',STONE)
            if j in (0,2):
                m.cyl(-1.447,-.035,-.283,.441,1.114,'523a2a',MASONRY,9)
                for q in (.284,.875,1.103):
                    m.cyl(-1.447,q,-.283,.511,.094,'583d2b',METAL,12)
                m.cyl(-1.447,1.191,-.283,.368,.025,'2e2824',IRONWORK,13)
            strewn(m,1.366,.026,-.252,774+j,1.026,31,'86442d')
    for j in (0,1,2,5):
        m=p.mesh('lot_block%d'%j)
        x,y,z,a=BLOCKS[j]
        with m.at(x,y,z,a):
            for s in (-1,1):
                handrail(m,(2.84*s,0.,-1.976),((.93+.29*cos(j*3))*s,.015,-1.973),.466,.789,FIR,True)

def exposed_seam(p):
    """Fractured ore ledge visible until work starts on the retaining wall.
    The natural face stops short of the hoist road and the freight yard.
    """
    m=p.mesh('lot_mine')
    rng=random.Random(17541)
    r=rng.uniform
    for j in range(10):
        x=4.076+j*1.489
        h=r(2.721,4.098)
        z=-10.641+.15*sin(j*2.19)
        cliff(m,x,.013,z,r(1.944,3.716),h,1.984,3928+j,'74412e',-.16,-.094+.089*cos(j),2,.512)
    # Inclined black band, exposed rusty fragments and spalled sandstone.
    for j in range(23):
        x=4.112+j*.641
        h=2.473-.093*j+.294*sin(j*.694)+.189*sin(j*2.113)
        with m.at(x,h,-9.944-.169*cos(.731*j),r(-.232,.274)):
            u=0
            for i in range(3):
                thick=r(.079,.23)
                m.prism((.002,u,.129-.041*i),(.463+r(-.03,.32),-.111+.111*sin(i*j*.727),.067),
                        (.036,thick,-.03),(.0,.044,.317),rng.choice(('412e25','362925','52362a','2c2924')),ROCK)
                u-=thick+.046
        for _ in range(rng.randrange(1,5)):
            h=r(.178,.865)
            with m.at(x+r(-.388,.286),.206,-9.396+r(-.164,.018),r(-.21,.22)):
                m.prism((.037,h*.174,0),(.67*h,-.083,.054),(.054,.523*h,-.183*h),
                        (.0,-.103*h,.46*h),rng.choice(('593a2c','79523f','4e3225','6f402f')),ROCK)
    for j,x in enumerate([5.751,8.798,9.724,12.516,16.673]):
        cliff(m,x,.032,-9.829,2.296,.837+.686*sin(.714+j*2.48)**2,1.127,
              4681+j,'733f2e',-.21,-.17+sin(j*2.93)*.238,2,.314)
    # Rusted rails peter out below a barred timber adit.
    with m.at(14.78,CUT,-15.853,-.12):
        for i in range(11):
            z=.481+i*.349
            if i in [3,8]:continue
            with m.at(.047,.026,z,.25*sin(i*3.291)):
                m.box(0.,.003,.017,1.171,.122,.167,'5f432d',TIMBER)
        for s in (-1,1):
            m.beam((.363*s,.124,.331),(.361*s,.113,3.221+.541*s),.077,'614031',IRONWORK,.091)
        for x in (-1.119,1.147):
            m.beam((x,.014,1.255),(x,1.432,.269),.126,'795031',TIMBER)
            m.box(x,.516,.297,.307,.109,.125,'3e3026',IRONWORK)
        pit._spoil(m,-.871,.031,3.483,1.229,1.419,.493,4436,11)

def calciner_ruins(p):
    """The stripped shell of a boiler shed on the future engine-house lot."""
    m=p.mesh('lot_mill')
    with m.at(-7.594,.235,-16.329,.128):
        for i in range(2):
            x=1.729*i-.874
            with m.at(x,1.421,0):
                vault(m,.663,.745,-.247,.247,.921,'784331','ae7d5b',.122,11)
        for i in range(3):
            x=(i-1)*1.729
            m.box(x,1.137,0,.427,2.354,.543,'7c432f',MASONRY)
            m.box(x,.193,0,.68,.442,.777,'715445',STONE)
            m.box(x,1.351,.022,.529,.135,.735,SAND,STONE)
            m.box(x,2.163,0,.481,.299,.643,'693b30',MASONRY)
            for j in range([5,2,0][i]):
                m.box(x+.018*cos(j*4.17),2.406+j*.164,.0,.383,.158,.485,'60392d',MASONRY)
        for j in range(8):
            x=-1.716+.427*j
            m.box(x,2.403,.025,.399,.117,.559,'85533e',MASONRY)
            if j<4:m.box(x,2.546,.012,.398,.126,.481,'704032',MASONRY)
        m.beam((-1.694,3.073,0),(-1.772,1.979,2.826),.149,'59402d',TIMBER)
        m.beam((.011,2.598,0),(.172,.076,2.514),.127,'684631',TIMBER)
        m.beam((-1.794,.037,2.812),(-1.791,2.056,2.805),.164,'563b28',TIMBER)
        m.beam((-.419,.136,2.749),(-1.79,2.031,2.861),.096,'6c4530',TIMBER)
        for j in range(4):
            m.rod((-1.17+j*.74,.096,3.707),(-1.331+j*.74,.313,1.218),.081,'6b412e',IRONWORK,7)
        strewn(m,2.321,.029,.632,5832,1.223,34,'934f37')
    for j,(tag,x,z,s) in enumerate([
            ('mill',-14.673,-16.012,.832),('mill',-15.572,-14.358,.729),
            ('block1',-4.36,9.972,.936),('block1',-2.732,10.137,.599),
            ('block0',7.237,3.081,.828),('block0',5.868,3.349,.634),
            ('block2',1.674,9.127,.694),('block5',12.619,9.328,.881),
            ('block5',13.818,9.271,.797),('block5',15.721,8.794,.694),
            ('bunker',-16.034,-5.677,.887),('bunker',-15.38,-6.686,.663),
            ('depot',10.971,-7.493,.698),('depot',11.651,-7.747,.584),
            ('camp',15.416,2.856,.783),('town',-4.193,1.213,.867)]):
        p.put(('elm2','elm0','pine0','elm3','pine2')[j%5],x,p.sample(x,z)-.095,z,
              sin(j*2.075)*pi,s,'lot_'+tag)

def redrock():
    p=Frontier('K',WATER,[-.512,2.517,-3.121,41.27,.248],shelf)
    building_lots(p)
    p.clear(-23.751,-2.136,14.0,5.19)
    p.make_ground()
    ironbridge(p)
    abandoned(p)
    mine(p)
    ironworks(p)
    depot(p)
    housing(p)
    old_settling_beds(p)
    streets(p)
    hills(p)
    exposed_seam(p)
    calciner_ruins(p)
    starter_homes(p)
    return p
