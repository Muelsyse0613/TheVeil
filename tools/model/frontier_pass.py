"""I · Pinewind and J · Black Fir.

At Pinewind the road climbs back across itself. Half its length is behind a
vaulted retaining bank, and a snow slide crosses the roof of the gallery.
Black Fir sits in a glacial cirque beyond the dark tree line.
"""
from frontier_post import *

HIGH=3.284
LOW=-1.663
SHED=4.284
BASIN=-1.692
SHORTCUTS=[((-12.824,-2.346,9.525),(-12.811,-4.322,10.73)),((1.426,-1.447,9.212),(.616,-5.161,11.747))]

def upper(x):
    return HIGH-.037*x
def lower(x):
    return LOW+.068*x

def passland(p,x,z):
    n=p.folded(x,z)
    q=p.rocky(x,z)
    shoulder=.91*sin(.28*x+.341*n)-z
    erosion=.411*q+.742*n
    # Fractures run NE/SW on the ridge; a broad talus fan slopes down from it.
    y=.611-.29*z+erosion
    y+=ramp(shoulder+1.731*n,8.546,16.847)*(5.847+1.617*q)
    y+=ramp(shoulder+3.483*n,14.516,29.814)*(8.038+2.741*q+3.777*n)
    y+=ramp(abs(x)+n*2.17+.213*z,15.428,29.223)*(8.031+2.181*q+3.824*n)
    y+=ramp(shoulder,24.,55.)*(4.517+4.588*n)
    y+=ramp(abs(x)+n,26.,48.)*(3.121+3.461*n)
    y+=ramp(z,14.,28.)*(5.791+5.883*n+3.44*q)
    y+=ramp(z,18.,71.)*(10.332+.197*(z-18.))
    y-=near(x,z,-18.321,4.514,8.561,5.297)*4.145
    y-=near(x,z,-20.017,11.882,8.291,7.547)*3.873
    y-=near(x,z,-6.316,16.512,16.216,4.932)*1.831
    y-=near(x,z,10.121,17.263,14.112,6.198)*1.84
    y-=near(x,z,17.119,-1.079,5.34,6.136)*1.903
    y+=near(x,z,-13.713,-11.322,5.174,5.972)*5.237
    y+=near(x,z,14.833,-9.241,7.281,8.154)*4.664
    # Face of the old retaining wall, 3.5 to 6 metres tall. The strip
    # immediately in front of the voussoirs is deliberately left in shade.
    v=ramp(abs(x),12.411,9.531)*ramp(abs(z-.38),4.414,2.226)
    shelf=lower(x)+(upper(x)-lower(x))*ramp(z,-.308,-.722)
    y+=(shelf-y)*v
    return max(-10.26,y)

def mountains(p):
    inn(p,-4.711,3.468,-6.856,-.042,1.037,1.543)
    supply(p,'camp',5.462,3.051,-6.12,.071,.94,1.432)
    supply(p,'bunker',-10.216,-2.293,6.804,-.11,.937,1.747)
    supply(p,'granary',6.331,-1.249,6.475,.084,.936,1.372)
    # Most hairpins are on undisturbed slopes. The two central lengths have
    # set grades and sufficient room between their railing and the wheels.
    p.road([(-65.1,11.58,-8.98),(-54.45,11.017,-15.373),(-44.286,9.812,-17.799),
            (-33.6,8.159,-11.237),(-29.62,6.447,-5.186),(-24.314,SHED,-2.917),
            (-22.317,SHED,-2.916),(-14.776,SHED,-2.915),(-12.882,4.062,-2.473),
            (-10.55,upper(-10.55),-1.631),(-7.851,upper(-7.851),-1.375),
            (-1.536,upper(-1.536),-1.31),(8.452,upper(8.452),-1.353),
            (13.23,2.432,-2.866),(16.468,1.627,-2.974),(18.313,.911,-1.494),
            (18.631,.377,.213),(17.551,-.04,1.697),(14.415,-.46,2.617),
            (10.218,lower(10.218),2.396),(3.217,lower(3.217),2.079),
            (-9.686,lower(-9.686),2.048),(-14.62,-2.679,2.413),(-17.546,-3.012,3.117),
            (-19.215,-3.383,4.723),(-19.257,-3.681,6.986),(-17.567,-3.932,8.77),
            (-12.861,-4.323,10.993),(-6.433,-4.891,12.442),(-1.917,-5.121,12.382),
            (6.842,-5.373,12.827),(14.66,-5.981,14.119),(17.971,-6.117,18.769),
            (16.936,-6.213,23.773),(11.337,-6.384,28.83),(7.932,-6.423,35.613),
            (10.367,-6.55,44.831),(7.112,-6.914,59.834)],1.578,True,'927852',GRAVEL,True,1.109)
    p.flat(-18.686,SHED,-2.922,9.85,3.21,0,.489)
    p.road([(-10.05,lower(-10.05),2.083),(10.05,lower(10.05),2.083)],4.309,paint=False,apron=.62)
    p.road([(-14.716,-2.643,3.149),(-14.607,-2.444,5.68),(-14.543,-2.41,8.377),
            (-13.923,-2.374,9.056),(-12.501,-2.346,9.441)],.859,False,'8a734e',GRAVEL,True,.863)
    for a,b in SHORTCUTS:p.incline(a,b,1.328)
    p.road([(1.517,-1.492,3.061),(1.428,-1.521,5.436),(1.464,-1.416,8.918),
            (2.471,-1.277,9.547),(4.128,-1.256,9.761)],.853,False,'887148',GRAVEL,True,.908)
    p.clear(-18.731,-2.886,10.866,4.864)
    p.clear(-.34,-.168,20.911,2.157)
    p.flat(-1.117,-1.871,5.165,4.516,3.413,-.081,1.347)
    # Wind tell-tale on an outlying spur.
    p.flat(12.879,8.194,-9.71,3.986,3.578,-.266,2.437)
    p.clear(11.921,-7.415,3.591,4.209)
    p.clear(-17.313,7.304,7.496,8.527)
    p.clear(14.337,-.317,8.67,4.517)
    p.clear(.003,12.608,32.311,4.711)
    p.clear(-14.003,5.922,1.45,4.836)
    p.clear(1.219,5.485,1.941,4.825)
    p.road([(9.137,2.993,-2.071),(10.851,3.764,-4.148),(10.759,5.006,-6.234),
            (11.849,7.125,-7.77),(12.684,8.194,-9.183)],.544,False,'937956',GRAVEL,False,1.0)

def arches(p):
    m=p.bg
    # The lower road has a rhythm of deep blind arches and a projecting
    # granite footing with wet scuppers, followed by the graded parapet.
    for i in range(7):
        x=(i-3)*2.881
        h=upper(x)-lower(x)
        rise=lower(x)+.638
        with m.at(x,rise,0.):
            m.box(0,1.141,-.002,2.896,4.116,.356,'554b40',STONE)
            with m.at(0,.793,0):
                vault(m,1.276,1.493,-.461,.453,h-1.541,'796e60','9e8f7e',.187,15)
            m.box(0,-.51,-.041,2.897,1.221,.647,'7f7059',STONE)
            for j in (-1,1):
                xx=j*1.423
                if j<0 and i>0:continue
                m.prism((xx,(h-1.161)*.5+.016,.306),(.212,0,0),(0.,(h+.688)*.5,-.218),(0.,0.,.357),'796454',STONE)
                m.box(xx,-.183,.49,.612,.596,.78,'6d6552',STONE)
                m.box(xx,.154,.463,.627,.107,.808,'af9d7e',PLASTER)
                m.box(xx,.793,.393,.557,.147,.686,'ae9a81',STONE)
                m.box(xx,h-.886,.244,.555,.269,.657,'a19380',STONE)
            if i in (1,4,6):
                dock._disk(m,.0,.483,.173,.247,.154,'302f28',IRONWORK,9)
                dock._disk(m,.0,.483,.309,.163,.033,'141c1e',IRONWORK,8)
                for j in (-1,0,1):m.box(.071*j,.478,.349,.026,.316,.037,FERRO,METAL)
                post._arch_stones(m,0.,.472,.322,.247,.087,.134,9,'8a775e',STONE)
            else:
                m.box(.0,.011,.162,2.467,.144,.299,'6c6355',STONE)
                m.box(.0,.414,.196,1.442,.569,.083,'675a4a',MASONRY)
                for j in range(8):m.box(.162*(j-3.5),.459,.248,.073,.372,.066,'4e4539',TIMBER)
        pt=(x,upper(x),-.095)
        m.prism(add(pt,(0,-.176,.0)),(1.464,-.054,0),(0,.246,0),(0,0,.667),'71664e',STONE)
        m.prism(add(pt,(0,.017,.0)),(1.454,-.054,0),(0,.07,0),(0,0,.746),'ad9e87',STONE)
        m.prism(add(pt,(0,.221,.154)),(1.457,-.054,0),(0,.181,0),(0,0,.203),'897e67',STONE)
        m.prism(add(pt,(0,.437,.154)),(1.457,-.054,0),(0,.047,0),(0,0,.266),SAND,STONE)
        for t in (-1,1):
            if t<0 and i>0:continue
            xx=x+1.441*t
            m.box(xx,upper(xx)+.319,.141,.418,.605,.482,'816d59',STONE)
            m.box(xx,upper(xx)+.655,.141,.476,.101,.559,'ab9b7f',STONE)
    # Rail and telegraph line follow the outer verge of the shelf.
    rail_edge(p,[(10.101,-.497),(11.907,-1.428),(13.867,-1.884),(15.943,-1.847),(16.86,-1.22)],False,height=.437)
    rail_edge(p,[(-10.186,-.518),(-11.754,-.751),(-13.016,-1.523),(-14.294,-1.869)],True,height=.507)
    p.marker('rampart',(.369,2.85,.011),[20.651,5.651,1.283],'七拱挡雪墙')

def gallery(p):
    m=p.bg
    x,y,z=(-18.671,SHED,-2.916)
    with m.at(x,y,z):
        m.box(0,1.972,-1.462,9.861,4.82,.463,'6d6658',STONE)
        m.box(0,.117,-1.083,9.873,.412,.331,ASH,STONE)
        for j in range(8):
            x0=(j-3.5)*1.351
            for sign in (-1,1):
                m.box(x0,1.136,1.257*sign,.289,3.413,.284,'654c32',TIMBER)
                m.box(x0,.128,1.227*sign,.451,.621,.553,'615a50',STONE)
                m.box(x0,.481,1.218*sign,.506,.119,.599,'9b8977',STONE)
                for h in (.626,2.356):m.box(x0,h,1.257*sign,.346,.112,.337,'543f2b',IRONWORK)
                m.beam((x0,2.068,1.247*sign),(x0,2.799,.544*sign),.121,FIR,TIMBER)
                if not sign>0:continue
                for t in (-1,1):
                    if (j==0 and t==-1) or (j==7 and t==1):continue
                    m.beam((x0,1.933,1.256),(x0+t*.535,2.628,1.257),.127,'82603e',TIMBER)
                    m.box(x0,2.781,1.257,.451,.112,.378,FIR,TIMBER)
            m.box(x0,2.869,0,.252,.201,3.627,'654830',TIMBER)
            m.beam((x0,3.682,-1.833),(x0,2.916,1.814),.183,'5a412d',TIMBER,.171)
            for q in (-1,1):
                m.box(x0,3.021-q*.119,q*1.236,.141,.567-.511*q,.17,'785633',TIMBER)
        m.box(0,2.647,1.256,10.157,.276,.184,'754d32',TIMBER)
        m.box(0,2.931,1.529,10.296,.152,.087,IRON,IRONWORK)
        for j in range(46):
            u=(j-22.5)*.222
            m.prism((u,3.404,0),(.105,0,0),(0,.066,0),(0,-.412,1.964),
                    tint('625642',1+.13*cos(j*1.377)),TIMBER)
        # Deep eaves with a stone apron and overlapping cedar weather boards.
        for t in (-1,1):
            m.box(0,3.451-t*.413,1.93*t,10.406,.246,.168,'544131',TIMBER)
            m.box(0,3.56-t*.413,1.93*t,10.502,.083,.184,'8c7451',TIMBER)
            m.box(t*4.969,.94,1.281,.546,3.617,.559,'796952',STONE)
            m.box(t*4.97,2.802,1.278,.697,.126,.726,SAND,STONE)
            dock._wheel(m,t*4.773,2.647,1.68,.179,0,GILT,6)
    p.marker('gallery',(x,y+3.09,z),[10.56,3.86,3.831],'落雪廊道')
    for sign in (-1,1):
        p.put('harbor_bollard',x+sign*5.548,y+.109,z+1.097,.0,1.116)


def windsock(p):
    m=p.bg
    x,y,z=12.879,8.194,-9.71
    with m.at(x,y,z,-.266):
        terrace(m,3.974,3.509,1.89,'837763')
        m.box(0,.138,-.239,1.917,.276,1.977,'7d6956',STONE)
        m.cyl(0,.198,-.232,.757,.811,'826246',MASONRY,8,.561)
        m.cyl(0,.942,-.232,.639,.136,SAND,STONE,8)
        m.cyl(0,1.086,-.232,.176,5.73,'674a32',TIMBER,9,.106)
        for j in range(6):
            m.cyl(0,1.337+j*.812,-.232,.19-.013*j,.138,FERRO,METAL,8)
        for s in (-1,1):
            handrail(m,(s*1.837,.0,-1.628),(s*1.841,.0,1.546),.689,.819,FIR,True)
            for t in (-1,1):
                m.box(1.524*s,.139,1.214*t,.233,.278,.219,'654e35',TIMBER)
                dock._cable(m,(1.524*s,.232,1.211*t),(.0,4.231,-.238),.121,.016,IRON)
        handrail(m,(-1.814,.0,-1.62),(1.813,.0,-1.62),.684,.788,FIR,True)
        m.box(0,4.767,-.226,2.694,.166,.168,FIR,TIMBER)
        for s in (-1,1):
            m.beam((.0,3.896,-.238),(s*1.051,4.754,-.239),.087,FIR,TIMBER)
            with m.at(1.071*s,4.748,-.232):
                m.cyl(0,.0,0,.067,.571,IRON,IRONWORK,7)
                m.cyl(0,.25,0,.269,.249,'943623',ENAMEL,8)
                m.cyl(0,.498,0,.291,.178,'665a42',METAL,9,.097)
                m.cyl(0,.207,0,.274,.071,FERRO,IRONWORK,8)
            m.cyl(.871*s,2.19,-.212,.013,2.541,IRON,IRONWORK,6)
        m.cyl(0,6.787,-.232,.167,.287,GILT,BRASSWORK,9,.044)
        # Linen sleeve on a hinged ring. Fixed in the prevailing gust.
        with m.at(.127,6.218,-.259,.421):
            m.box(.442,.07,0,.927,.066,.074,IRON,METAL)
            def sleeve(t,a):
                radius=.349-.205*t
                return (.742+2.316*t,radius*cos(a)-.081*t-.46*t*t,radius*sin(a)+.191*sin(4.671*t))
            for j in range(7):
                for q in range(11):
                    a=TAU*q/11.;b=TAU*(q+1)/11.
                    m.face([sleeve(j/7,a),sleeve(j/7,b),sleeve((j+1)/7,b),sleeve((j+1)/7,a)],
                           '943e2e' if j%2==0 else 'c1ae82',PAINTED,(0,cos(a),sin(a)))
            for q in range(12):m.beam(sleeve(0.,TAU*q/12),sleeve(0.,TAU*(q+1)/12),.038,FERRO,IRONWORK)
    steps(m,(10.703,5.133,-6.204),(11.912,7.483,-7.838),.834,.141,.562)
    steps(m,(11.912,7.483,-7.838),(12.508,8.201,-8.215),.846,.131,.521)
    p.marker('beacon',(x,y+5.83,z),[3.962,7.113,3.456],'风向标与路况灯')

def springhouse(p):
    """Old spring and stone drinking trough south of the lower switchback."""
    m=p.bg
    with m.at(-1.361,-1.847,4.863,pi-.081):
        m.box(0,.075,0,3.266,.196,1.94,'7c7562',STONE)
        m.box(0,.918,.553,2.591,1.784,.409,'796047',MASONRY)
        m.box(0,1.836,.537,2.923,.17,.66,SAND,STONE)
        for sign in (-1,1):
            m.box(1.343*sign,.944,.519,.369,1.78,.542,'856d52',STONE)
            m.box(1.351*sign,1.789,.542,.448,.29,.771,SAND,STONE)
        m.box(0,1.197,.006,.847,1.951,.69,'73614d',STONE)
        m.box(0,2.158,.0,1.079,.121,.863,SAND,STONE)
        for side in (-1,1):dock._disk(m,0,1.619,.349*side,.208,.169*side,GILT,BRASSWORK,13)
        for side in (-1,1):
            m.box(0,.427,.712*side,2.673,.392,.147,'a28f75',STONE)
            m.box(1.299*side,.427,0,.161,.384,1.561,'9b8b77',STONE)
        m.box(0,.444,-.263,2.379,.011,.737,'365453',DARK_GLASS)
        m.cyl(0,2.223,.013,.081,.267,FERRO,METAL,6,.021)
        post._wreath(m,0,1.423,.404,.261)
    rail_edge(p,[(-4.253,6.968),(-4.286,5.387),(-4.336,3.706)],True,height=.548)
    # Inclined stair linking both roads; the main freight route uses the hairpin.
    for x in (11.316,-11.713):
        za=-.899 if x>0 else -1.077
        zb=1.731 if x>0 else 1.436
        a=(x,p.sample(x,za)+.097,za)
        b=(x,p.sample(x,zb)+.084,zb)
        p.clear(x,.18,1.826,3.115)
        steps(m,a,b,1.073,.157,.513,railings=True)
    for x in (-14.63,-7.213,.423,8.731,13.272):
        z=2.806 if abs(x)<11. else 3.426
        with m.at(x,p.sample(x,z),z):
            m.box(.0,.226,0,.306,.662,.258,'78644d',STONE)
            m.cyl(.0,.534,0,.186,.107,SAND,STONE,6,.128)
            panel(m,0,.356,.148,.217,.129,FERRO,ENAMEL)
    p.clear(-2.914,5.701,4.54,3.363)

def bend_markers(p):
    # The downhill shoulders carry picket rails, with taller survey staffs
    # placed where the path is likely to disappear under snow.
    for path in [
        [(13.731,-3.913),(15.417,-4.149),(16.923,-3.938),(18.239,-3.172),
         (19.322,-1.777),(19.611,-.112),(19.199,1.148),(18.431,2.122),(17.21,2.936),
         (15.394,3.431),(13.33,3.756),(11.247,3.512)],
        [(-14.161,1.267),(-16.426,1.518),(-18.392,2.303),(-19.958,3.678),
         (-20.347,5.356),(-20.087,7.675),(-18.739,9.067),(-16.692,10.446),
         (-14.427,11.558),(-12.535,12.267),(-10.713,12.739)],
        [(-7.361,13.482),(-4.532,13.656),(-2.13,13.494),(.174,13.469),
         (2.531,13.549),(4.29,13.626),(6.161,13.815)],
        [(-11.863,10.126),(-10.911,10.146),(-8.123,10.171),(-6.884,10.126)],
        [(3.617,9.872),(5.769,9.689),(8.045,9.446),(9.876,9.321)]]:
        rail_edge(p,path,True,height=.589)
        for x,z in path[::4]:
            y=p.sample(x,z)
            p.bg.cyl(x,y-.13,z,.058,1.48,FIR,TIMBER,7)
            for j in range(4):
                p.bg.cyl(x,y+.825+j*.126,z,.062,.118,SIGNAL if j%2 else LIME,PAINTED,7)
    for a,b in SHORTCUTS:
        steps(p.bg,add(a,(0,.104,0)),add(b,(0,.053,0)),.931,.151,.853)
    for x,z in [(-21.197,-2.11),(-16.316,-2.101),(-10.106,.232),(-1.452,.239),
                (7.161,.251),(18.156,-3.293),(-17.137,2.034),(4.176,13.59)]:
        y=p.sample(x,z)
        if abs(z)<.6:y=upper(x)+.407
        if z<-.5 and x<0:y=SHED+.089
        p.lantern(x,y,z,'done_station',.0,.728)

def pine_ridge(p):
    rng=random.Random(18893)
    r=rng.uniform
    for j in range(142):
        x,z=r(-37.,36.),r(-36.,-10.913)
        if p.cleared(x,z,2.134) or p.kerb(x,z)[0]<1.472:continue
        h=p.sample(x,z)
        if h<4.421:continue
        w,a=r(2.017,6.691),r(2.48,6.271)
        c=blend('4c5250','85847c',ramp(h,6.,18.)*r(.419,.838))
        cliff(p.bg,x,h-a*.613,z,w,a,r(2.471,5.971),j*71,c,-.232,.36,4,.457)
    for j in range(64):
        x,z=r(-24.,23.),r(7.,18.)
        if p.cleared(x,z,1.476) or p.kerb(x,z)[0]<1.683:continue
        h=p.sample(x,z)
        cliff(p.bg,x,h-.453,z,r(1.247,3.118),r(.718,1.618),r(1.043,2.577),j*39,'54574e',-.171,.301,2,.351)
    p.vegetation=lambda x,y,z,a,b:(a*(.96+.89*ramp(y,10.,3.))*ramp(y,14.783,11.62),
                                   .019 if y>2. else .084,.984-.35*ramp(y,6.,14.)-.214*ramp(z,9.,13.))
    p.scatter(1.947,.059,.938,1.36,.0)
    for j in range(218):
        x=r(-23.,24.)
        z=r(-16.387,-9.294)
        if p.kerb(x,z)[0]<1.261 or p.cleared(x,z,.67):continue
        h=p.sample(x,z)
        if h>12.589:continue
        p.put('pine%d'%(j%4),x,h-.517,z,r(-pi,pi),r(.631,1.164))
    for j in range(622):
        x,z=r(-32.,31.),r(-24.716,13.671)
        if p.cleared(x,z,.915) or p.kerb(x,z)[0]<.671 or z<2.513 and abs(x)<11.:continue
        h=p.sample(x,z)
        if h>9.477 or abs(p.sample(x+.411,z)-h)>.493:continue
        p.put('pine%d'%(j%4),x,h-.238,z,r(-pi,pi),r(.397,.844))

def saddle():
    p=Frontier('I',-14.01,[.0,1.996,-1.387,38.11,.289],passland)
    mountains(p)
    p.make_ground()
    arches(p)
    gallery(p)
    windsock(p)
    springhouse(p)
    bend_markers(p)
    telegraph(p,[(-25.68,-4.079),(-13.392,-3.801),(-10.311,-2.996),(-.287,-2.562),
                 (9.53,-2.997),(14.638,-4.142),(19.124,-2.35),(19.716,1.169),
                 (14.825,3.651),(8.217,3.216)],3.786,.268,'done_station')
    pine_ridge(p)
    return p



# The basin forms a second, very different mountain landscape. Water flows out
# to the south through a narrow Gap crossed by the old survey footbridge.
OBS=(.018,2.116,-6.932)
MOUNT=(-15.064,.914,4.087)
HOUSE=(8.713,1.144,-7.86)

def runoff(z):
    return -10.512+.92*sin(.219*z+.17)+2.412*sin(.117*z-.627)

def circle_lake(p,x,z):
    n=p.folded(x,z)
    q=p.rocky(x,z)
    y=.359+1.062*n+.44*q+.426*cos(.39*x+.2*z)
    esc=-z+1.721*sin(x*.246)+1.467*n
    flank=abs(x+1.663)+.341*z+2.147*n
    y+=ramp(esc,8.667,19.762)*(4.769+1.83*q+1.43*n)
    y+=ramp(esc,19.,35.)*(7.071+1.273*q+3.371*n)
    y+=ramp(flank,19.231,37.517)*(7.511+4.511*n)
    y+=ramp(z,8.,22.)*(1.841+1.361*n+.861*q)
    y+=ramp(z,18.576,41.)*(4.631+2.461*n)
    y+=near(x,z,-2.821,-9.271,8.713,9.849)*2.461
    y+=near(x,z,7.166,-16.212,12.593,12.801)*1.461
    # Water is cut in two stages: a tarn and a narrow stream through moraine.
    lake=hypot((x+14.879)/9.133,(z+7.497)/10.271)+.094*n+.069*q
    y+=(BASIN-1.492+.247*q-y)*ramp(lake,1.223,.841)
    dist=abs(x-runoff(z))+.272*n+.66*q
    y+=(BASIN-1.077+.241*q-y)*ramp(dist,5.496,1.834)*ramp(z,-6.775,-1.882)
    y+=near(x,z,-20.247,4.268,5.134,4.777)*2.711
    return y

def clearing(p):
    x,h,z=OBS
    p.flat(x,h,z,9.626,9.781,.027,1.638,tag='observatory')
    p.flat(*HOUSE,7.836,7.436,-.037,1.476,tag='observatory')
    p.flat(*MOUNT,5.916,5.811,-.084,1.213)
    p.flat(-3.747,.217,4.134,3.621,2.784,.0,1.111)
    p.clear(-9.306,4.108,9.793,3.148)
    supply(p,'camp',6.692,.317,4.893,.09,.938,1.341)
    supply(p,'granary',16.583,.799,4.485,.024,.957,1.397)
    supply(p,'bunker',18.237,1.443,-5.889,-.103,.924,1.434)
    p.road([(-65.866,8.826,13.771),(-53.622,8.117,15.278),(-46.731,6.679,12.204),
            (-38.038,4.94,7.687),(-31.153,3.309,6.683),(-26.727,1.89,7.131),
            (-22.257,1.557,9.085),(-17.674,1.018,8.876),(-14.978,.924,7.613)],1.329,True,'746242')
    p.road([(-5.123,.238,4.139),(-2.214,.241,4.068),(.691,.369,2.042),
            (3.163,.411,.399),(7.741,.459,.16),(13.697,.714,.069),(18.477,1.126,-.21),
            (24.289,1.883,-.961),(29.426,3.414,-4.238),(36.388,5.451,-7.428),
            (43.816,6.362,-4.175),(52.18,6.691,1.716)],1.461,True,'80694e')
    p.road([(12.713,.663,.671),(11.141,.493,2.563),(11.121,.534,5.118),
            (11.248,.623,9.118),(10.824,1.871,15.109),(7.857,3.321,19.274),
            (8.732,3.799,28.613),(15.271,4.682,33.977),(18.841,5.319,48.766)],1.162,False,'785838')
    p.road([(7.663,.394,-.013),(7.318,.871,-2.816),(8.892,1.112,-4.345)],
           .899,False,'826748')
    p.road([(-2.171,.24,4.297),(-.529,.273,1.813),(.078,.401,.266),
            (.124,1.751,-1.946)],.764,False,'7d6651')
    p.incline((.06,.352,.151),(.011,2.097,-2.421),1.873,.689)
    p.clear(0.,-.942,2.561,3.179)
    p.clear(7.806,-3.423,10.668,2.383)
    p.incline((4.309,2.117,-6.434),(5.692,1.147,-6.447),1.471,.81)

def circle(m,center,n,r,w,metal='b08346',count=56,marks=0):
    """Bronze meridian ring in a specified plane with engraved divisions."""
    n=unit(n)
    u=unit(cross(n,X if abs(n[0])<.27 else Z))
    v=unit(cross(n,u))
    def q(t,a=1.):return add(center,add(scale(u,r*a*cos(t)),scale(v,r*a*sin(t))))
    for j in range(count):
        a=TAU*j/count;b=a+TAU/count
        m.beam(q(a),q(b),w,metal,BRASSWORK,w*.861)
        if marks and j%marks==0:
            radius=.924 if j%6==0 else .954
            m.beam(q(a,.986),q(a,radius),w*.658,GILT,BRASSWORK,w*.387)

def azimuth(p):
    m=p.bg
    x,h,z=MOUNT
    with m.at(x,h,z):
        # A brass armillary, weathered on one side; declination and hour
        # circles have independent axes instead of merely enlarged spheres.
        m.cyl(0,-1.117,0,2.911,1.194,'686756',STONE,27,2.851)
        for y,r,c in ((.083,2.831,SAND),(.184,2.173,'827967'),(.269,1.724,'9d9279')):
            m.cyl(0,y-.089,0,r,.159,c,STONE,28)
        post._course(m,1.247,1.356,.336,.37,'48554b',IRONWORK,56)
        post._course(m,1.56,1.644,.336,.361,'a67941',METAL,56)
        for j in range(48):
            with m.at(rot=TAU*j/48):
                m.box(0,.358,1.453,.026,.027,.21 if j%6==0 else .117,
                      'b28d4c' if j%6==0 else '6e593d',BRASSWORK)
                if j%6==0:
                    m.face([(-.176,.264,1.76),(.0,.266,2.064),(.176,.264,1.76)],
                           'b4985e',BRASSWORK,Y)
        m.cyl(.0,.357,.0,.976,.222,'615347',STONE,12,.861)
        dock._profile(m,0,.563,0,[(0.,.728),(.081,.747),(.166,.558),(.397,.416),
                        (.593,.357),(.767,.346),(.877,.499),(.934,.581)],'4a655e',METAL,14)
        m.cyl(0.,1.463,0.,.606,.124,'826846',BRASSWORK,19)
        centre=(0.,3.217,0.)
        axis=unit((.276,.764,.478))
        ortho=unit(cross(axis,Z))
        nodal=unit(cross(ortho,axis))
        circle(m,centre,X,1.748,.127,'456f66',72,2)
        circle(m,centre,Y,1.623,.099,'777151',72,1)
        circle(m,centre,axis,1.484,.133,'936335',72,1)
        circle(m,centre,ortho,1.391,.069,'86754e',56)
        circle(m,centre,nodal,1.274,.062,'507265',56)
        circle(m,centre,unit(add(axis,scale(ortho,.477))),1.082,.067,'826341',56)
        m.rod(add(centre,scale(axis,-1.961)),add(centre,scale(axis,1.961)),.054,'a17535',BRASSWORK,12)
        rail._turn(m,centre,Y,[(-.348,.0),(-.262,.227),(-.123,.325),(.0,.346),(.127,.319),(.258,.227),(.346,.0)],'916f3d',BRASSWORK,16)
        for s in (-1,1):
            m.rod(add(centre,scale(axis,1.919*s)),add(centre,scale(axis,2.031*s)),.107,GILT,BRASSWORK,8)
            with m.at(rot=pi*(s+1)*.5):
                m.beam((0.,1.459,.297),(0.,2.206,1.485),.164,'3d564b',IRONWORK)
                m.beam((.0,2.164,1.477),(.0,3.215,1.62),.131,'4f6350',IRONWORK)
                dock._disk(m,0,2.449,1.467,.139,.124,'a67c42',BRASSWORK,10)
        for s in (-1,1):
            m.box(s*2.211,.334,.0,.444,.532,.452,ASH,STONE)
            m.box(s*2.211,.631,.0,.512,.139,.541,SAND,STONE)
            m.cyl(s*2.211,.709,.0,.132,.221,PATINA,METAL,9,.029)
        for j in range(14):
            if 6<=j<=9:continue
            a=TAU*j/18+.291
            b=a+TAU/18
            if cos(a)>.63 or sin(a)>.59:continue
            handrail(m,(2.703*cos(a),.065,2.703*sin(a)),(2.703*cos(b),.064,2.703*sin(b)),.544,1.,FERRO)
    p.marker('armillary',(x,h+4.176,z),[5.789,5.091,5.851],'浑仪与旧星盘')

def footbridge(p):
    """An original king-post suspension footbridge over the outlet."""
    m=p.bg
    a=(-12.431,1.007,4.164)
    b=(-4.761,.341,4.129)
    trestle(m,a,b,1.517,1.715,'725035',4.165,guard=0,foundation=False)
    for t in (0.,1.):
        x,y,z=mix(a,b,t)
        with m.at(x,y,z):
            dock._rounded(m,0,-3.044,0,.856,2.874,2.237,.167,'6c6557',STONE)
            m.box(0,-.116,0,.992,.183,2.443,SAND,STONE)
            for side in (-1,1):
                m.box(0,1.291,.917*side,.206,2.661,.193,'60462f',TIMBER)
                for u in (.212,1.271,2.338):
                    m.box(0,u,.914*side,.247,.094,.244,FERRO,IRONWORK)
                m.beam((0,1.688,.901*side),(0,2.279,.342*side),.111,FIR,TIMBER)
                m.cyl(0,2.551,.914*side,.18,.106,IRON,IRONWORK,8,.068)
            m.box(0,2.317,0,.186,.193,2.318,OAK,TIMBER)
    for side in (-1,1):
        start=add(a,(0,2.419,side*.923));end=add(b,(0,2.419,side*.924))
        dock._cable(m,start,end,1.398,.042,'414335',20,IRONWORK)
        for i in range(1,10):
            t=i/10
            top=add(mix(start,end,t),(0,-4*t*(1-t)*1.398,.0))
            low=add(mix(a,b,t),(0,-.151,side*.694))
            m.beam(top,low,.034,FERRO,IRONWORK)
            m.box(*low,.146,.189,.374,FIR,TIMBER)
        for t in (.409,.824):
            m.beam(add(a,(0,t,.736*side)),add(b,(0,t,.731*side)),.061,'73563a',TIMBER)
        dock._cable(m,start,add(a,(-1.427,-.046,1.91*side)),.113,.032,IRON)
        dock._cable(m,end,add(b,(1.328,-.013,1.354*side)),.144,.032,IRON)
    for t in (0.,1.):
        x,y,z=mix(a,b,t)
        with p.mesh('done_observatory').at(x,y,z):
            rail._lamp(p.mesh('done_observatory'),0,2.638,.917,.658,True)
        p.lamp_source(x,y+2.963,z+.917,'done_observatory',.811)
    p.lantern(-16.794,1.071,5.716,'done_observatory',.0,.774)
    p.marker('span',(-8.536,2.688,4.13),[7.984,2.683,2.336],'外测台吊桥')


def meridian_tube(m):
    """Transit instrument, with a circle and microscope on each pier. The
    telescope can point through the full open slit without clipping the roof.
    """
    centre=(0.,2.794,.0)
    axis=unit((0.,.824,.689))
    norm=cross(X,axis)
    def at(t,u=0.,v=0.):
        return add(add(add(centre,scale(axis,t)),scale(X,u)),scale(norm,v))
    def barrel(start,end,r1,r2,c,k=BRASSWORK):
        m.rod(at(start),at(end),r1,c,k,22,r2)
    m.rod((-1.176,2.791,.0),(1.176,2.791,.0),.168,'496353',METAL,12)
    barrel(-1.719,-.327,.088,.231,'80542f')
    barrel(-1.917,-1.616,.067,.083,'332b22',IRONWORK)
    barrel(-.447,.382,.279,.273,'3f655e',METAL)
    barrel(.372,2.354,.196,.235,'a16a36')
    barrel(2.35,2.826,.263,.316,'324b49',IRONWORK)
    barrel(2.815,2.878,.339,.336,'b38850')
    for j in range(6):
        t=2.874+.004*j
        rr=.297-j*.047
        barrel(t,t+.006,rr,rr,blend('16262b','719286',j/6.),ALLOY)
    for t,r,c in [(-1.834,.111,GILT),(-1.613,.134,PATINA),(-1.023,.183,GILT),(-.47,.266,GILT),
                  (-.386,.311,'866d4a'),(.0,.319,'9a6d34'),(.296,.308,'997744'),(.441,.243,PATINA),
                  (1.32,.257,GILT),(1.831,.267,PATINA),(2.097,.266,GILT),(2.321,.306,'94613c')]:
        barrel(t,t+.067,r,r,c)
    for q in (-1,1):
        x=q*.947
        m.box(x,.202,0,.846,.433,1.341,'968066',STONE)
        m.prism((x,1.392,.0),(.303,0,0),(0.,1.031,0.),(0,0,.483),'7a705c',STONE)
        m.box(x,2.432,.0,.717,.159,1.216,SAND,STONE)
        m.box(x,2.631,.0,.441,.327,.517,'566461',IRONWORK)
        m.rod((x-.156,2.794,0),(x+.156,2.794,0),.245,'8c5e33',BRASSWORK,16)
        point=(q*.476,2.791,.0)
        circle(m,point,X,.771,.073,'a37640',64,1)
        for j in range(12):
            a=j*TAU/12
            m.beam(point,add(point,(0,.736*cos(a),.736*sin(a))),.032,'ab7c3f',BRASSWORK)
        with m.at(x,2.231,.601):
            dock._wheel(m,.0,.0,.0,.217,0,GILT)
        m.rod(at(-.087,q*.492,.0),at(.457,q*.378,.117),.041,FERRO,IRONWORK,8)
    for t in (.714,1.765):
        m.beam(at(t,.119,-.114),at(t,.267,-.346),.044,PATINA,BRASSWORK)
    m.rod(at(.613,.263,-.341),at(1.991,.263,-.343),.044,'755638',BRASSWORK,10,.06)
    m.rod(at(1.938,.263,-.343),at(2.074,.263,-.343),.079,'374b40',IRONWORK,10)

def transit_room(m):
    # Separate masonry piers and double travelling roof. The rails run the
    # full length so both halves can part over the instrument in the centre.
    m.box(0.,.136,.0,6.722,.271,5.274,'6e6051',STONE)
    m.box(0.,.258,.0,6.833,.097,5.324,'907f68',TARMAC)
    for x in (-3.212,3.212):
        m.box(x,1.319,0,.174,2.198,4.728,'7f4b32',MASONRY)
        with m.at(rot=pi/2 if x>0 else -pi/2):
            for t in (-1.,0.,1.):
                post._window(m,1.457*t,.621,3.299,.688,.937,True,t==1.,False)
            m.box(.0,.474,3.297,4.912,.19,.201,'a6937a',STONE)
            m.box(.0,2.318,3.296,4.911,.187,.215,SAND,PLASTER)
    for side in (0.,pi):
        with m.at(rot=side):
            for t in (-1,1):
                x=1.997*t
                m.box(x,1.282,2.369,2.693,2.147,.166,'804a32',MASONRY)
                for j in (-1,1):post._window(m,x+j*.549,.628,2.457,.537,1.016,True,j<0,False)
                for u in (.803,3.212):
                    m.box(u*t,1.271,2.469,.242,2.348,.227,'6d422d',MASONRY)
                    m.box(u*t,.457,2.477,.334,.529,.291,'695946',STONE)
                    m.box(u*t,2.244,2.478,.306,.17,.281,SAND,STONE)
                m.box(x,2.384,2.406,2.764,.181,.419,LIME,PLASTER)
                m.box(x,2.489,2.441,3.667,.061,.141,FERRO,IRONWORK)
                m.box(x,2.537,2.44,3.702,.043,.04,'a38a58',METAL)
                # Wheel treads and roof girder on the split rolling track.
                for dx in (-1.064,1.064):
                    xx=(2.291+dx)*t
                    dock._disk(m,xx,2.624,2.393,.119,.123,FERRO,IRONWORK,9)
                    dock._disk(m,xx,2.624,2.515,.067,.026,GILT,BRASSWORK,8)
                m.box(2.26*t,2.791,2.401,2.773,.186,.188,FERRO,IRONWORK)
                m.face([(.836*t,2.854,2.379),(.836*t,3.77,2.379),(3.702*t,2.854,2.379)],'5a6653',TIMBER,Z)
                for j in range(7):
                    h=(7-j)*.102
                    m.box((1.029+j*.353)*t,2.861+h*.5,2.395,.118,h,.109,'95734e',TIMBER)
                m.beam((.836*t,3.769,2.43),(3.702*t,2.869,2.43),.119,'536d61',IRONWORK)
                m.box(t*.66,1.313,2.358,.079,2.191,.171,IRON,IRONWORK)
            if side:
                handrail(m,(-.647,.294,2.271),(.647,.294,2.271),.666,.381)
            else:
                m.box(.0,.084,2.864,1.376,.181,.579,SAND,STONE)
                m.box(.0,.229,2.736,1.329,.128,.346,ASH,STONE)
    for sign in (-1,1):
        m.prism((2.269*sign,3.376,.0),(1.451*sign,-.452,0.),(0,.048,0.),(0.,0.,2.583),'3c615d',ROOF)
        m.box(sign*.819,3.846,0,.108,.098,5.194,'709082',METAL)
        for j in range(13):
            z=(j-6)*.419
            m.beam((.819*sign,3.88,z),(3.709*sign,2.969,z),.042,'4c786e',METAL)
        m.box(.0+sign*3.69,2.914,.0,.119,.168,5.119,FIR,IRONWORK)
    with m.at(.0,.312,.0):meridian_tube(m)
    valley._railclock(m,-1.995,1.788,2.632,.263)
    m.box(-1.995,1.999,2.532,.048,.317,.292,FERRO,IRONWORK)

def new_observation(p):
    x,y,z=OBS
    key='done_observatory'
    m=p.mesh(key)
    with m.at(x,y,z):
        m.cyl(.0,-.262,.0,4.603,.434,'705f4d',STONE,34,4.56)
        m.cyl(.0,.136,.0,4.573,.157,'a8906b',STONE,34)
        m.cyl(.0,.275,.0,3.81,1.184,'824632',MASONRY,32,3.799)
        for h,r in ((.311,3.99),(.529,3.899),(1.38,3.867),(1.511,4.028)):
            m.cyl(.0,h,.0,r,.148,SAND if h>.716 else ASH,STONE,32)
        for j in range(16):
            yaw=TAU*j/16
            with m.at(rot=yaw):
                m.box(0,.936,3.803,.24,.958,.231,'754329',MASONRY)
                m.box(0,1.331,3.804,.351,.091,.304,'ba9767',STONE)
                if j not in (0,15,3,4):
                    post._window(m,.658,.78,3.714,.428,.25,True,False)
            if j not in (0,15,3,4):
                a=TAU*j/16.;b=a+TAU/16.
                handrail(m,(3.891*sin(a),1.646,3.891*cos(a)),(3.891*sin(b),1.646,3.891*cos(b)),.577,.461,FERRO)
                m.cyl(3.891*sin(a),2.212,3.891*cos(a),.047,.061,GILT,BRASSWORK,7)
        steps(m,(0,1.696,3.791),(0,.232,4.863),1.654,.142,.471)
        with m.at(rot=pi/2):steps(m,(0,1.694,3.786),(0,.321,4.651),1.492,.114,.404)
    p.put('dome',x,y+1.649,z,0.,.963,key)
    with m.at(*HOUSE,-.037):
        terrace(m,7.799,7.136,.911,'7e6753')
        transit_room(m)
    steps(m,(4.539,2.451,-6.553),(5.738,1.187,-6.457),1.129,.143,.291)
    for xx,zz,h in ((-3.191,-4.271,y+.324),(2.718,-3.716,y+.283),(5.924,-4.744,1.161),(11.482,-4.916,1.16)):
        p.lantern(xx,h,zz,key,0,.718)
    p.walk((5.642,1.201,-4.701),(7.756,1.203,-4.621),key)
    p.walk((9.989,1.197,-4.61),(11.733,1.188,-4.476),key)
    p.walk((-.938,2.437,-2.791),(-2.536,2.431,-3.63),key)
    p.lamp_source(-1.937,y+3.889,-4.117,key,.853)
    for a,b in [((6.12,1.178,-10.933),(10.691,1.181,-10.891)),
                ((12.47,1.172,-9.621),(12.31,1.181,-5.827))]:
        handrail(m,a,b,.611,.72)

def old_observation(p):
    x,y,z=OBS
    # The two instruments belong to one commission. The pick box covers both
    # the lower split-shed and the upper dome, including their entrance stairs.
    p.marker('observatory',(3.891,8.636,-7.173),[17.244,9.127,9.713])
    m=p.mesh('lot_observatory')
    with m.at(x,y,z):
        m.cyl(0,.0,0,2.571,.109,'685d4f',TARMAC,23)
        for j in range(12):
            a=TAU*j/12.
            if j in (1,3,4,8):continue
            post._course(m,2.357,2.681,.072,.409+.183*cos(j*.981),'837364',STONE,3,a+.01,a+TAU/12)
        m.box(0,.497,.0,.775,.883,.718,'615442',STONE)
        m.cyl(.0,.941,.0,.563,.124,'826335',BRASSWORK,14)
        m.cyl(.0,.999,.0,.342,.346,'4a614c',IRONWORK,13,.184)
        m.rod((-.711,1.191,.0),(.686,1.191,.0),.101,'79643d',IRONWORK,10)
        circle(m,(.512,1.194,0),X,.492,.056,'637157',24)
        for j in range(7):
            pt=(.512,1.197+.487*cos(j*TAU/7),.487*sin(j*TAU/7))
            m.beam((.513,1.192,0),pt,.034,FIR,IRONWORK)
        strewn(m,.616,.123,.176,1942,1.472,21,'837766')
    with m.at(*HOUSE,-.037):
        chipped_wall(m,(-2.939,.011,-2.139),(2.58,.044,-2.166),.729,.397,'7b634d',seed=366)
        chipped_wall(m,(-2.929,.0,-1.685),(-2.964,.042,.919),.467,.299,'765941',seed=295)
        for t in (-1,1):m.box(1.43*t,.754,-.712,.481,1.471,.738,'756554',STONE)
        strewn(m,-.946,.052,.793,351,1.283,24,'875744')
    w=p.mesh('work_observatory')
    with w.at(x,y,z):
        m=w
        m.cyl(.0,-.124,0,4.514,.358,'746354',STONE,29)
        m.cyl(.0,.221,0,3.843,1.149,'78402f',MASONRY,29)
        m.cyl(.0,1.346,0,3.881,.127,SAND,STONE,29)
        post._course(m,3.117,3.421,1.428,2.496,'824835',MASONRY)
        for j in range(18):
            a=TAU*j/18.
            with m.at(rot=a):
                m.box(0,3.378,3.267,.137,2.281,.164,'3e5e57',IRONWORK)
                if j>=5:
                    for i in range(8):
                        t=i*pi/16.;u=t+pi/16.
                        m.beam((0,4.41+3.061*sin(t),3.271*cos(t)),
                               (0,4.41+3.061*sin(u),3.271*cos(u)),.087,'54756b',IRONWORK)
        post._course(m,3.161,3.337,4.373,4.551,'456355',IRONWORK)
        post._staging(m,-1.697,.241,3.972,-.368,3.761,4.817,3,3)
        post._staging(m,2.538,.242,3.11,.624,3.746,4.617,3,3)
    p.put('fr_stage0',*HOUSE,-.041,.932,'work_observatory')
    p.lantern(11.981,1.217,-5.224,'work_observatory',0,.873)
    p.walk((6.437,1.236,-5.361),(10.683,1.24,-5.162),'work_observatory')


def fir_tarn(p):
    rng=random.Random(218)
    r=rng.uniform
    for j in range(87):
        x,z=r(-34.,32.),r(-28.,-8.)
        if p.cleared(x,z,2.141) or p.kerb(x,z)[0]<1.373:continue
        h=p.sample(x,z)
        if h<1.08:continue
        c=blend('414b4b','75776a',r(.063,.729))
        cliff(p.bg,x,h-1.84,z,r(2.04,6.71),r(2.281,4.511),r(1.291,4.071),j*87,c,.274,-.281,3,.791)
    for j in range(262):
        a=TAU*rng.random()
        x=-14.879+9.231*cos(a)+r(-.84,.793)
        z=-7.497+10.321*sin(a)+r(-.915,.91)
        if p.cleared(x,z,.547) or p.kerb(x,z)[0]<.572:continue
        h=p.sample(x,z)
        if h<BASIN-.314:continue
        s=r(.244,.762)
        p.put('crag%d'%(j%4),x,h-.361*s,z,r(.0,TAU),s)
    for side in (-1,1):
        bank(p,lambda z:(runoff(z)+side*3.04,z),362,'615c50',28,.353)
    def conifers(x,y,z,a,b):
        t=ramp(x,-2.9,1.489)*ramp(z,6.591,8.131)*ramp(z,16.687,12.311)
        return ((a*.513+1.232)*ramp(y,14.23,10.141)*(1.-.79*t),.009 if y>3. else .093,
                (.932+.23*ramp(z,7.,-17.))*(1.-.677*t))
    p.vegetation=conifers
    p.scatter(1.743,.018,.769,1.428,.884)
    # Distinctive groups of old straight firs in the first glade.
    for j in range(413):
        x,z=r(-25.,31.),r(-19.516,19.138)
        if p.cleared(x,z,1.098) or p.kerb(x,z)[0]<.981:continue
        h=p.sample(x,z)
        if h<BASIN+.142 or abs(h-p.sample(x+.37,z))>.631:continue
        if z>2.941 and z<12.788:continue
        p.put('pine%d'%((j*2)%3),x,h-.237,z,r(.0,TAU),r(.631,1.184))

def spruce():
    p=Frontier('J',BASIN,[.317,1.781,-2.336,33.48,.358],circle_lake)
    p.palette=('67533a','435636','687548','4f5953','69736c','665d4f')
    clearing(p)
    p.make_ground()
    azimuth(p)
    footbridge(p)
    old_observation(p)
    new_observation(p)
    steps(p.bg,(.081,.424,.191),(.011,2.223,-2.436),1.58,.147,.424)
    telegraph(p,[(-.94,.163),(3.236,-.742),(9.752,-.869),(14.138,-.981),
                 (20.684,-1.611),(26.603,-3.547)],3.318,.273,'done_observatory')
    fir_tarn(p)
    return p
