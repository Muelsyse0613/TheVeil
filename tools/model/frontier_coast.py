"""The two capes. No active sea trade: West Cape's road light is relit when
the coaching inn reopens. At East Cape all freight still passes by road under
the derelict toll house, overlooking the disused tide quay.
"""
from frontier_post import *
import botany

WEST=-5.164
EAST=-2.118
LIGHT=(-12.294,1.039,2.947)
CHALK='a4947c'
LANTERN_BODY='3c534d'

def west_cliff(z):
    return -6.337+1.571*sin(z*.414)+2.781*sin(.17*z)+.628*z

def chalk(p,x,z):
    n=p.folded(x,z)
    b=p.rocky(x,z)
    d=west_cliff(z)-x+1.527*n+.744*b
    e=z-10.04-2.131*sin(.258*x)-.118*x+.827*n+.612*b
    dist=max(d,e)
    h=1.04+.84*n+.327*b-.082*z
    h+=ramp(-z,11.114,30.)*(4.613+3.551*n+1.981*b)
    h+=ramp(x,14.,36.)*(4.218+3.146*n)
    # Marine terraces are stepped rather than a single bank to the tide line.
    h-=ramp(dist,-.281,1.528)*2.2
    h-=ramp(dist,1.118,2.183)*2.166
    h+=(WEST-2.69+.47*b-h)*ramp(dist,1.943,4.412)
    # A softer bed has eroded on either side of the old lighthouse rock.
    u=(x-LIGHT[0])/4.496
    v=(z-LIGHT[2])/4.113
    r=hypot(u,v)+.026*n+.137*b
    h+=(max(h,1.02+.814*b+.743*n)-h)*ramp(r,1.348,.821)
    for xx,zz,w,t,top in [(-19.736,-10.351,3.94,3.137,1.956),(-17.892,-5.633,2.671,1.84,-1.46),
                          (-19.921,8.186,1.81,2.176,-1.147),(-10.571,16.497,2.87,1.76,-2.921),
                          (-4.197,11.635,1.646,1.571,-2.231),(17.718,19.65,3.92,1.767,-2.881)]:
        if abs(x-xx)>w*1.9 or abs(z-zz)>t*1.9:continue
        r=hypot((x-xx)/w,(z-zz)/t)+b*.356
        rock=top+n+b-ramp(r,.523,1.183)*1.382
        h+=(max(h,rock)-h)*ramp(r,1.517,.593)
    return h

def west_roads(p):
    inn(p,1.886,1.929,-7.984,-.082,1.043,1.517)
    supply(p,'camp',1.733,.871,1.528,.044,.894,1.268)
    supply(p,'granary',11.158,1.093,2.068,-.061,.932,1.334)
    supply(p,'bunker',12.281,2.183,-6.89,-.014,.917,1.373)
    p.flat(*LIGHT,6.551,6.056,-.344,1.167)
    p.clear(-7.986,2.116,5.451,3.839,-.07)
    p.incline((-7.435,WEST-.816,-2.661),(-7.568,WEST-.877,7.166),2.682,.802)
    p.flat(-4.065,1.118,2.033,3.236,2.361,.0,.594)
    p.road([(-27.892,7.197,-52.182),(-21.343,6.348,-36.117),(-16.166,5.514,-30.649),
            (-11.286,4.672,-26.824),(-7.971,3.782,-20.764),(-7.733,3.316,-15.429),
            (-6.331,2.55,-9.541),(-5.826,1.818,-5.749),(-4.391,1.593,-3.714),
            (-1.951,1.438,-2.826),(4.917,1.412,-2.321),(11.676,1.536,-2.226),
            (18.282,1.771,-1.998),(24.672,2.366,-4.783),(30.491,3.822,-6.157),
            (41.137,4.722,-6.284),(52.574,6.011,-.228)],1.626,True,'91734e')
    p.road([(-5.684,1.117,2.231),(-3.998,1.129,1.946),(-3.081,1.337,.642),
            (-2.723,1.46,-2.784)],.971,False,'a07a50')
    p.road([(-3.679,1.142,1.942),(-3.164,.829,4.116),(-.831,.746,5.357),
            (4.308,.841,5.933),(8.69,.938,6.129),(15.111,1.103,6.121),
            (17.895,1.333,4.178),(18.093,1.806,-1.246)],1.083,False,'8e734a')
    p.clear(-6.061,-3.228,3.196,7.944)
    p.clear(-7.129,-8.671,2.911,3.141)
    p.flat(-5.388,1.599,-1.163,1.919,2.221,.126,.663)
    p.clear(-4.995,-.83,4.416,4.251)
    p.clear(-4.169,11.63,3.397,3.796)

def lamp_house(p):
    """Chance-style lantern above a battered masonry shaft. A wire cage and
    nested annular lenses leave the flame visible from the sea and the road.
    """
    m=p.bg
    x,y,z=LIGHT
    with m.at(x,y,z,-.308):
        m.cyl(0,-1.738,0,3.091,1.872,'766958',STONE,35,2.921)
        m.cyl(0,.092,0,2.973,.129,CHALK,STONE,35)
        for h,r,col in [(.217,2.341,'7c6d59'),(.347,2.121,'a88f71'),(.471,2.016,ASH)]:
            m.cyl(0,h,0,r,.142,col,STONE,28)
        # Broken limewashed field over a buff sandstone battered plinth.
        shaft=[(.587,1.833,'7b6c59',STONE),(1.151,1.764,'897960',STONE),
               (1.327,1.671,'baad8d',PLASTER),(3.457,1.488,'a99076',PLASTER),
               (3.622,1.448,'813a2b',MASONRY),(4.899,1.354,'79362c',MASONRY),
               (5.037,1.342,'c6b999',PLASTER),(7.441,1.229,'b09e82',PLASTER),
               (7.731,1.273,'6b5a46',STONE),(7.884,1.412,'ac9d82',PLASTER),
               (8.063,1.683,'6c6757',STONE)]
        for (h,r,c,k),(u,v,d,t) in zip(shaft,shaft[1:]):
            m.cyl(0,h,0,r,u-h,c,k,31,v)
        for h,r in ((.721,1.889),(1.279,1.751),(3.525,1.493),(4.953,1.381),(7.57,1.322)):
            m.cyl(0,h,0,r,.071,'86765e',STONE,32,r-.011)
        for i in range(13):
            with m.at(rot=i*TAU/13):
                m.box(0,7.884,1.393,.129,.287,.373,ASH,STONE)
                m.beam((0,7.349,1.227),(0,7.97,1.786),.093,FERRO,IRONWORK,.077)
        # Turned cast iron door, short stairs and a rain head.
        m.box(0,1.503,1.619,1.216,1.986,.421,'8a7661',STONE)
        freight_door(m,0,.677,1.854,.827,1.535,'3f5446')
        post._arch_stones(m,0,2.219,1.847,.529,.153,.193,9,SAND,STONE)
        dock._disk(m,.0,2.219,1.65,.514,.181,'3c4842',IRONWORK,15)
        for j in range(7):
            a=j*pi/6.
            m.beam((0,2.219,1.844),(.476*cos(a),2.219+.476*sin(a),1.849),.027,'9f8d70',PLASTER)
        steps(m,(0,.651,1.928),(0,.231,2.788),1.224,.108,.334)
        # Individual deep sashes, staggered with the inner spiral stair.
        for h,r,yaw in [(1.944,1.587,pi),(2.661,1.523,1.41),(3.076,1.498,-1.713),
                        (5.704,1.298,.076),(6.116,1.256,-1.381),(6.939,1.227,2.917)]:
            with m.at(rot=yaw):
                m.box(.0,h,r-.048,.557,.858,.151,'866e56',STONE)
                sash(m,0,h-.309,r+.045,.327,.628,False,'cebb93')
        with m.at(rot=-1.7):
            for t in (-1,1):
                m.beam((t*.199,1.03,1.824),(t*.199,7.961,1.302),.036,FERRO,IRONWORK)
            for j in range(29):
                h=1.091+j*.238
                m.box(0,h,1.895-h*.074,.416,.036,.049,FERRO,IRONWORK)
        with m.at(rot=.713):
            a,b=(.0,.837,1.856),(.0,7.879,1.287)
            m.rod(a,b,.033,'88663d',METAL,7)
            for j in range(7):
                pt=mix(a,b,(j+.6)/7.)
                m.cyl(*pt,.057,.083,'6f684e',IRONWORK,7)
        for j in range(20):
            a=TAU*j/20.;b=a+TAU/20.
            u=cos(a)*1.832;v=sin(a)*1.832
            m.cyl(u,8.227,v,.029,.831,FERRO,IRONWORK,6)
            m.cyl(u,8.998,v,.053,.091,GILT,BRASSWORK,8)
            for h in (8.413,8.688,8.992):
                m.beam((u,h,v),(cos(b)*1.832,h,sin(b)*1.832),.038,FERRO,IRONWORK)
            with m.at(rot=a):m.box(0.,8.197,1.734,.598,.118,.347,'46534d',IRONWORK)
        m.cyl(0,8.051,0,1.96,.167,'394d49',IRONWORK,33)
        m.cyl(0,8.212,0,1.279,.362,LANTERN_BODY,IRONWORK,22,1.234)
        for h,r in ((8.223,1.296),(8.511,1.309),(8.641,1.163),(10.251,1.159)):
            m.cyl(0,h,0,r,.073,FERRO,METAL,27)
        for j in range(14):
            a=j*TAU/14;b=a+TAU/14
            with m.at(rot=a):
                m.cyl(.0,8.556,1.138,.039,1.847,'374340',IRONWORK,6)
                m.box(.0,10.302,1.166,.112,.166,.137,FERRO,IRONWORK)
            for h in (8.934,9.677,10.174):
                m.beam((sin(a)*1.137,h,cos(a)*1.137),(sin(b)*1.137,h,cos(b)*1.137),.025,'404a48',METAL)
        for t in (-1,1):
            m.cyl(.204*t,8.556,-.518,.057,1.694,'7a5638',METAL,7)
            m.box(.438*t,9.395,-.614,.462,1.393,.073,'775232',BRASSWORK)
        dock._profile(m,0,10.25,0,[(0.,1.219),(.08,1.417),(.168,1.429),(.206,1.201),
                        (.416,1.111),(.636,.951),(.81,.776),(.966,.533),(1.014,.293)],
                      '436c60',ROOF,24)
        # Seams rise over the dome to the exhaust cowl.
        for j in range(12):
            with m.at(rot=TAU*j/12.):
                for a,b in [((0.,10.433,1.284),(0.,10.961,.961)),((0.,10.961,.961),(.0,11.262,.354))]:
                    m.beam(a,b,.027,'73927d',METAL)
        m.cyl(0,11.192,0,.294,.463,FERRO,METAL,12,.179)
        m.cyl(0,11.611,0,.294,.138,PATINA,ROOF,12,.039)
        m.cyl(.0,11.717,.0,.033,.899,'735e3d',BRASSWORK,8)
        m.rod((-.514,12.319,.0),(.621,12.319,.0),.021,GILT,BRASSWORK,7)
        m.face([(.689,12.314,0.),(.373,12.449,0.),(.382,12.213,0.)],GILT,BRASSWORK,Z)
        m.box(-.388,12.32,.0,.269,.183,.039,FERRO,IRONWORK)
        for j in range(15):
            if j in (0,3,4,12,14):continue
            a=j*TAU/15.;b=a+TAU/15.
            handrail(m,(2.794*sin(a),.216,2.794*cos(a)),(2.794*sin(b),.216,2.794*cos(b)),.568,1.218,FERRO)
    for phase in ('old_station','done_station'):
        active=phase=='done_station'
        with p.mesh(phase).at(x,y,z,-.308):
            m=p.mesh(phase)
            m.cyl(0,8.491,0,.537,1.768,'ffd699' if active else '46656b',BEACON if active else DARK_GLASS,18,.472)
            for j in range(11):
                r=.737-.026*abs(j-5)
                m.cyl(0,8.614+j*.126,0,r,.067,'ffc978' if active else '766443',WINDOW if active else METAL,22,r-.049)
                if j%5==0:m.cyl(0,8.634+j*.126,0,r+.031,.067,'997444',BRASSWORK,22)
            if not active:
                for j in range(4):
                    with m.at(rot=j*.432-.698):
                        m.box(.0,9.417,.987,.419,1.734,.057,tint('473929',.871+.118*cos(j)),TIMBER)
                m.beam((-.731,8.787,1.079),(.621,10.094,1.115),.073,IRON,METAL)
    p.lamp_source(x-.204,y+9.473,z+.716,'done_station',1.729)
    p.marker('lighthouse',(x,y+10.085,z),[4.723,12.28,4.71],'守灯人石塔')


def causeway(p):
    m=p.bg
    x,y,z=-7.509,1.21,2.424
    with m.at(x,y,z,.141):
        with m.at(0,-2.481,0):
            vault(m,2.017,1.965,-.924,.924,2.406,'736450','b39f80',.271,19)
        for s in (-1,1):
            u=2.287*s
            dock._rounded(m,u,-7.221,0,.776,7.282,2.031,.117,'756353',STONE)
            m.box(u,-2.373,0,.968,.204,2.119,CHALK,STONE)
            for q in (-1,1):
                m.box(u,.317,.899*q,.536,.636,.364,'817157',STONE)
            for k in range(6):
                m.box(u,-2.88-.709*k,0,.851,.196,2.088,'76624e',STONE)
            m.box(.0,.018,.916*s,5.513,.181,.168,CHALK,STONE)
            handrail(m,(-2.411,.122,.913*s),(2.396,.116,.911*s),.614,.567,'34473f')
        m.box(.0,.036,.0,5.593,.167,1.969,'837766',TARMAC)
        # Maintain the walk through each abutment.
        for s in (-1,1):
            m.box(2.317*s,.167,.0,.841,.114,1.544,'948369',TARMAC)
    for sign in (-1,1):
        p.lantern(x+2.223*sign+.126,y+.652,z+.892-.322*sign,'done_station',.0,.74)
    p.walk((-9.617,1.431,2.725),(-5.624,1.424,2.163),'done_station')
    p.marker('causeway',(x,y+.497,z),[5.694,6.701,2.067],'潮门石拱')
    # A little steam-driven reed horn is set back from the cliff. The
    # boiler is below the plate; paired trumpets carry above the breakers.
    with m.at(-5.388,1.633,-1.163,-.271):
        m.box(.0,.211,0,1.786,.433,1.739,'817359',STONE)
        m.box(.0,.466,0,1.924,.144,1.851,SAND,STONE)
        m.cyl(.0,.542,.0,.579,1.093,'78432e',MASONRY,13,.507)
        m.cyl(.0,1.61,.0,.696,.152,FERRO,IRONWORK,13)
        dock._wheel(m,.0,1.139,.59,.349,0,GILT,6)
        for s in (-1,1):
            m.cyl(s*.321,1.747,.0,.096,.732,'866136',METAL,10)
            with m.at(rot=-1.228-s*.204):
                z=s*.249
                a=(.012,2.436,z)
                b=(1.713,2.836,z)
                m.rod((.0,2.164,.0),a,.11,'856b42',BRASSWORK,11)
                if s>0:m.rod((.0,1.721,.0),(.0,2.197,.0),.121,FERRO,IRONWORK,9)
                for u,v,r,q,c in [(-.128,.376,.134,.181,'93612e'),(.373,.644,.181,.206,'825934'),
                                    (.642,.77,.206,.291,'936537'),(.77,.921,.291,.467,'947044'),
                                    (.918,.97,.467,.481,'bd9860')]:
                    m.rod(mix(a,b,u),mix(a,b,v),r,c,BRASSWORK,14,q)
                m.rod(mix(a,b,.967),mix(a,b,.979),.431,'39302a',IRONWORK,14)
    rail_edge(p,[(-4.569,.321),(-4.287,1.169)],False)
    p.marker('foghorn',(-5.388,3.977,-1.163),[2.963,2.859,2.336],'岸台雾笛')
    rail_edge(p,[(-7.962,-11.886),(-7.817,-9.678),(-7.138,-7.047),(-7.061,-5.742),
                 (-6.024,-4.052),(-5.628,-2.467)],True)
    rail_edge(p,[(-4.18,3.977),(-2.421,5.577),(.118,6.567),(2.131,6.906),
                 (4.383,7.128),(7.091,7.262),(10.63,7.382),(13.196,7.19)],False)
    p.clear(.511,6.368,11.115,2.376)

def wreck(p,x,z,yaw,scale_):
    """A stranded trawler. Only transverse ribs and the remains of a mast
    protrude at this tide. The water shader masks her submerged keel."""
    y=p.water
    m=p.bg
    with m.at(x,y,z,yaw,scale_):
        m.beam((-3.631,-.528,0.),(3.926,.132,0.),.129,'4e4031',TIMBER,.182)
        rng=random.Random(2774)
        prev={}
        for j in range(16):
            t=j/15
            u=7.38*(t-.5)
            w=(.147+sin(t*pi)**.68)*.951
            h=-.47+.487*t+.337*cos(t*TAU)
            for side in (-1,1):
                p0=(u,h-.36,0.)
                p1=(u,h-.039,.696*side*w)
                p2=(u,h+.54+.117*side,w*side)
                p3=(u,h+.947+.381*side+rng.uniform(-.154,.137),1.049*w*side)
                m.beam(p0,p1,.081,'443429',TIMBER,.119)
                m.beam(p1,p2,.077,'584331',TIMBER,.127)
                if (j+side)%5!=1:
                    m.beam(p2,p3,.071,'69543e',TIMBER,.154)
                if side in prev:
                    a,b,c=prev[side]
                    m.face([p1,a,b,p2],'654c39',TIMBER,(0,0,side))
                    if j>=9 or side<0:
                        m.beam(p2,b,.101,'6e4b2f',TIMBER,.164)
                        if j%4:m.beam(p3,c,.109,'845735',TIMBER,.112)
                prev[side]=(p1,p2,p3)
        mast=(.492,2.274,-.716)
        m.rod((.729,-.76,.0),mast,.126,'69513e',TIMBER,7,.077)
        m.beam((-.281,1.504,-.613),(1.253,1.301,-.433),.084,'53402b',TIMBER)
        dock._cable(m,mast,(3.429,1.112,.443),.6,.024,'3c3023')
        dock._cable(m,mast,(-2.711,.277,-.822),.9,.019,'3c3023')
    p.clear(x,z,8.41*scale_,3.511*scale_,yaw)

def windbreak(p):
    """Maritime trees: exposed crowns trimmed and drifted by the prevailing wind."""
    rng=random.Random(17773)
    r=rng.uniform
    m=p.mesh('pine_windbreak')
    last=(0,-.411,.0)
    for j in range(8):
        h=.453*j
        t=j/7
        pt=(.489*t*t+.141*sin(t*4.77),h,.119*sin(t*6.18))
        m.rod(last,pt,.139-.013*j,'5e4e3a',BARK,8,.122-.013*j)
        last=pt
        if j<3:continue
        for i in range(4):
            a=TAU*i/4+r(-.731,.54)
            spread=r(1.112,2.049)*(1.397-t)
            dx=cos(a)*spread+.718
            dz=sin(a)*spread*.857
            tip=add(pt,(dx,r(.073,.566),dz))
            m.rod(pt,tip,.058,'564735',BARK,5,.017)
            for k in range(6):
                b=a+k*1.131
                leaf=add(tip,(.619*cos(b)+.289,r(-.151,.242),.616*sin(b)))
                botany.card(m,mix(pt,tip,.318),leaf,(-sin(b),.193,cos(b)),r(.93,1.361),tint('425f44',r(.773,1.31)),0,.139,.32)
    for j in range(287):
        x=r(-14.188,34.67)
        z=r(-22.914,16.737)
        if p.cleared(x,z,1.852) or p.kerb(x,z)[0]<2.031:continue
        h=p.sample(x,z)
        if h<p.water+2.879 or abs(p.sample(x+.684,z)-h)>.59:continue
        if -12. < x < 16. and z>2.:continue
        p.put('pine_windbreak',x,h-.144,z,r(-.643,.851),r(.561,1.139))

def sea_ledge(p):
    rng=random.Random(4388)
    r=rng.uniform
    m=p.bg
    for j in range(178):
        x,z=r(-32.,35.),r(-31.,24.114)
        if j<73:
            x=r(-3.,33.)
            z=10.454+2.113*sin(.258*x)+.118*x+r(-.437,1.294)
        if p.cleared(x,z,1.496) or p.kerb(x,z)[0]<1.643:continue
        h=p.sample(x,z)
        if h<p.water-.537 or abs(p.sample(x+.641,z-.493)-h)<.71:continue
        w=r(1.558,4.762)
        ht=r(1.885,4.937)
        c=blend('817965','9f927b',r(.091,.87))
        cliff(m,x,h-ht*.837,z,w,ht,r(1.882,3.927),j*771,c,.166,.271,3,.747)
    # Exposed sea stacks have a distinct grey wave-cut band at high tide.
    for j in range(13):
        a=TAU*j/13.
        x,z=LIGHT[0]+3.983*sin(a),LIGHT[2]+3.867*cos(a)
        if x>-9.647 and abs(z-2.418)<3.447:continue
        c=blend('86795e','a39176',r(.093,.873))
        cliff(m,x,-4.741,z,r(1.879,3.211),r(3.832,5.172),r(1.339,2.417),j+573,c,.237,.233,5,.73)
    windbreak(p)
    p.vegetation=lambda x,y,z,a,b:(a*(.773 if z<0 else .373),.618,.636+.347*ramp(y,2.137,5.347))
    p.scatter(.871,.499,.531,1.461,1.277)
    for j in range(441):
        x,z=r(-26.,28.),r(-19.,22.)
        if p.cleared(x,z,.073) or p.kerb(x,z)[0]<.147:continue
        h=p.sample(x,z)
        if h<-.024 or abs(p.sample(x+.361,z)-h)>.146:continue
        p.put('bush0',x,h-.051,z,r(-pi,pi),r(.77,1.637))

def west():
    p=Frontier('L',WEST,[-.093,1.106,-1.374,34.31,.268],chalk)
    west_roads(p)
    p.make_ground()
    lamp_house(p)
    causeway(p)
    wreck(p,-7.647,9.694,.492,.883)
    telegraph(p,[(-7.316,-11.42),(-4.722,-5.781),(-2.126,-4.071),(6.293,-3.479),
                 (14.29,-3.311),(21.527,-4.194)],3.317,.317,'done_station')
    sea_ledge(p)
    return p



# East Cape was a tidal weigh station. Two back roads meet at a narrow
# inspection gate, angled relative to both the former quay and its tower.
TOLL=(-8.583,.331,-2.276)
PIER=(-15.879,.354,4.143)
PALE='bcaa87'
BROWNSTONE='7a4933'

def beach(x):
    return 8.03+1.071*sin(x*.298)+.331*sin(.507*x)+.081*x+4.738*ramp(x,19.,28.)
def tideplain(p,x,z):
    n=p.folded(x,z)
    b=p.rocky(x,z)
    # Sheltered grey shingle in the east opens to broad salt water in the west.
    shore=beach(x)+.777*n+.672*b
    y=.173+.47*n+.581*b-.073*z
    y+=ramp(-z,9.581,26.851)*(4.821+2.171*n+1.783*b)
    y+=ramp(x,18.41,37.919)*(6.011+2.342*n+.742*b)
    y+=ramp(-x,23.33,41.23)*(3.783+2.78*n+.933*b)
    y+=near(x,z,1.267,-13.271,13.43,8.61)*3.266
    y+=near(x,z,-18.514,-8.224,8.586,7.687)*1.566
    y-=ramp(z,shore-2.3,shore+1.437)*1.374
    y+=(EAST+.119+n*.261+b*.278-y)*ramp(z,shore-.264,shore+2.33)
    y+=(EAST-2.214+b*.529-y)*ramp(z,shore+2.37,shore+6.471)
    # Telegraph wharf reclaimed above the flood line, the outer wall is cut
    # more sharply than the natural beach to the right.
    y+=(.28-y)*ramp(x,-25.216,-22.677)*ramp(x,1.349,-2.486)*ramp(z,-3.979,-1.109)*ramp(z,6.968,5.024)
    y+=(EAST-.783-y)*ramp(x,-26.778,-22.121)*ramp(x,2.974,-2.627)*ramp(z,5.419,5.973)*ramp(z,11.,7.)
    y+=(EAST-.989-y)*ramp(x,-23.118,-19.11)*ramp(x,.761,-4.014)*ramp(z,8.896,9.619)*ramp(z,15.34,12.849)
    y+=near(x,z,-23.717,7.59,2.124,3.554)*1.06
    y+=near(x,z,-.733,9.031,2.337,4.773)*2.341
    for s,t,w,d,peak in [(-27.,20.181,6.171,6.653,6.34),(-19.441,17.686,2.211,3.946,4.44),
                         (20.112,18.341,4.89,3.561,6.32),(18.527,14.941,3.861,4.931,4.47),
                         (24.013,19.471,4.317,6.211,5.967)]:
        if abs(x-s)<w and abs(z-t)<d:y+=near(x,z,s,t,w,d)*(peak+1.461*n+.513*b)
    return y

def eastroads(p):
    inn(p,2.314,.879,-8.267,-.02,1.041,1.183)
    supply(p,'bunker',13.227,1.111,-7.497,.051,.951,1.181)
    supply(p,'camp',3.613,.216,1.977,-.068,.898,1.234)
    supply(p,'granary',13.414,.447,2.226,-.042,.981,1.481)
    p.flat(*TOLL,4.817,10.982,.0,1.194)
    p.flat(*PIER,4.618,3.036,0,.416)
    p.flat(-11.683,.297,2.565,19.73,5.741,.0,.816)
    p.clear(-12.46,5.018,24.772,3.611)
    p.clear(-10.042,7.318,10.713,3.739)
    p.road([(-62.211,5.771,-6.568),(-48.34,5.714,-7.138),(-37.229,4.131,-4.733),
            (-32.311,2.861,-1.117),(-27.637,1.466,.378),(-23.137,.731,-.81),
            (-18.248,.427,-2.033),(-12.474,.331,-2.247),(-4.612,.331,-2.259),
            (.731,.436,-2.432),(7.964,.56,-2.583),(16.757,.741,-2.412),
            (20.923,.957,-2.984),(26.583,2.831,-1.377),(32.129,4.683,-3.108),
            (38.243,5.976,-8.476),(44.072,7.461,-11.944),(52.679,8.211,-11.144)],
           1.708,True,'856745')
    p.road([(16.636,.743,-2.422),(18.941,1.057,-4.819),(19.692,1.46,-10.614),
            (18.691,2.752,-17.286),(14.011,4.516,-21.436),(12.147,6.271,-29.274),
            (13.329,6.772,-39.862),(18.941,7.23,-51.898)],1.388,True,'8f7352')
    p.road([(-3.044,.354,-2.256),(-2.848,.318,1.123),(-4.191,.309,3.434),
            (-8.409,.303,3.726),(-11.861,.321,3.459),(-13.811,.331,3.163)],1.221,False,'806044')
    p.road([(-18.377,.437,-2.173),(-17.383,.312,-.054),(-14.227,.302,1.632),
            (-12.113,.307,3.378)],1.051,False,'806649')
    p.road([(8.038,.549,-2.437),(8.39,.487,2.418),(8.759,.218,5.702),
            (12.342,.177,6.419),(17.263,.146,6.153),(20.125,.179,4.892),
            (21.271,.864,1.319),(21.544,1.16,-2.636)],1.027,False,'887051')
    p.clear(-7.481,-1.622,2.78,6.18)
    p.clear(-7.091,-7.411,4.361,2.53)
    p.flat(-16.241,.628,-6.677,4.811,4.236,-.011,1.193)

def archhouse(p):
    """Both elevations of the inspection gate are modelled. A customs lodge
    to the north and an octagonal stair lantern face one another across the
    coach arch. The west aperture remains passable even before repairs.
    """
    m=p.bg
    ox,y,oz=TOLL
    with m.at(ox,y,oz,pi/2):
        for sign in (-1,1):
            u=sign*3.204
            dock._rounded(m,u,-.069,.0,3.813,.622,4.353,.196,'605c50',STONE)
            m.box(u,.604,.0,3.763,.204,4.331,ASH,STONE)
            m.box(u,2.873,.0,3.421,4.456,3.84,BROWNSTONE,MASONRY)
            for t in (-1,1):
                for level in (.913,2.193,3.483,4.916):
                    m.box(u,level,1.926*t,3.471,.087,.171,'9e8167',STONE)
                for z in (-1.893,1.893):
                    xx=u+t*1.594
                    m.box(xx,2.788,z,.264,4.441,.259,'723c2e',MASONRY)
                    for j in range(12):
                        m.box(xx,.828+.359*j,z,.379 if j%2 else .328,.326,
                              .307 if j%2 else .371,tint('988268',.93+.089*cos(j*3.721)),STONE)
            # Office openings, sealed against salt and drifting sand.
            for a in (0,pi):
                with m.at(u,0,0,a):
                    for i in (-1,1):
                        post._window(m,.657*i,1.131,1.927,.724,.721,True,False,True)
                        post._window(m,.657*i,2.647,1.93,.706,.867,True,False,i==1)
                    for x in (-.928,.0,.928):
                        sash(m,x,4.234,1.936,.399,.391,False,PALE)
            with m.at(u,0,0,sign*pi/2):
                for i in (-1,0,1):
                    x=i*1.144
                    if i==0:
                        freight_door(m,.0,.319,1.729,.894,1.637,'4b4839')
                        m.box(.0,.116,2.007,1.337,.262,.694,'847056',STONE)
                        m.beam((-.507,.644,1.851),(.521,1.56,1.863),.084,'75523b',TIMBER)
                    else:post._window(m,x,1.043,1.694,.613,.797,True,False,True)
                    post._window(m,x,2.656,1.716,.603,.981,True,False,False)
                    sash(m,x,4.216,1.713,.437,.361,False,SAND)
                m.box(.0,2.237,1.751,4.141,.183,.28,ASH,STONE)
                m.box(.0,4.112,1.779,4.078,.13,.297,'967d60',PLASTER)
            m.box(u,5.018,.0,3.911,.237,4.319,'74604e',STONE)
            m.box(u,5.191,.0,4.089,.177,4.559,SAND,STONE)
            for z in (-1.942,1.942):victorian._frieze(m,u,4.891,z,3.671,.289,.259)
            with m.at(u,5.238,.0):
                if sign>0:
                    victorian._rect_hip(m,0,1.504,4.209,4.624,1.992,2.391,'46504d',SLATES,7)
                    m.box(0,1.474,0,2.053,.142,2.413,FERRO,IRONWORK)
                    victorian._stack(m,.746,.836,-.747,1.679,.6,.614,'7f4133',2)
                    for s in (-1,1):
                        with m.at(rot=s*pi*.5):victorian._loft(m,0,.237,1.739,'704338')
                else:
                    victorian._rect_hip(m,.0,.692,4.146,4.582,2.418,2.703,'3c4548',SLATES,8)
                    m.cyl(0,.552,0,1.251,1.156,'84513b',MASONRY,8)
                    for j in range(8):
                        with m.at(rot=j*TAU/8+pi/8):
                            m.box(0,1.168,1.146,.624,.739,.127,INK,TIMBER)
                            for i in range(5):m.box(0,.907+i*.13,1.229,.619,.067,.107,'52645b',TIMBER)
                            m.box(.424,1.218,1.063,.099,.971,.128,CHALK,STONE)
                    m.cyl(0,1.657,0,1.374,.18,'927359',STONE,8)
                    m.cyl(0,1.784,0,1.469,.113,FERRO,IRONWORK,8)
                    cap=[(.0,1.427),(.116,1.309),(.231,1.239),(.397,1.161),(.641,1.039),
                         (.862,.887),(1.262,.517),(1.599,.349),(1.84,.241),(2.131,.131)]
                    dock._profile(m,0,1.824,0,cap,'42605b',ROOF,24)
                    for j in range(16):
                        with m.at(rot=j*TAU/16.):
                            for (h,r),(t,q) in zip(cap,cap[1:]):
                                m.beam((.0,1.831+h,r),(.0,1.831+t,q),.024,'668375',METAL)
                    m.cyl(0,2.24,0,1.194,.061,'887349',METAL,25,1.173)
                    m.cyl(0,3.126,0,.556,.079,'997441',METAL,22,.478)
                    for j in range(8):
                        with m.at(rot=TAU*j/8):
                            m.box(.0,1.637,1.259,.166,.246,.241,FERRO,IRONWORK)
                            m.cyl(.0,1.786,1.343,.064,.243,PATINA,METAL,7,.036)
                    # The old pilot's globe and a weather vane.
                    rail._turn(m,(.0,4.061,.0),Y,[(-.167,0.),(-.133,.093),
                               (-.046,.161),(.041,.164),(.127,.106),(.157,.0)],'a37c43',BRASSWORK,12)
                    m.cyl(.0,3.887,.0,.111,.313,GILT,BRASSWORK,8,.049)
                    m.cyl(.0,4.198,.0,.047,.883,FERRO,METAL,6)
                    m.beam((-.376,4.849,0.),(.418,4.819,.0),.042,'7c6237',BRASSWORK)
                    m.box(-.273,4.849,.0,.186,.147,.029,'718572',PAINTED)
                    m.face([(.294,4.724,0.),(.582,4.849,0.),(.301,4.931,0.)],GILT,BRASSWORK,Z)
        # Brick road vault and two counterweighted inspection chains.
        with m.at(.0,2.211,.0):
            vault(m,1.531,1.491,-1.789,1.789,2.636,'76533b','b89c74',.281,19)
        for sign in (-1,1):
            m.box(1.559*sign,1.312,.0,.327,2.432,3.716,'795235',STONE)
            m.box(1.58*sign,2.168,.0,.529,.241,3.791,PALE,STONE)
            for j in range(5):m.box(1.471*sign,.722+j*.317,.0,.229,.134,3.676,'977d61',STONE)
            m.box(0,4.346,1.863*sign,3.347,.143,.266,PALE,STONE)
            m.box(0,4.862,1.847*sign,3.278,.17,.387,'8a7356',STONE)
            m.box(0,4.986,1.884*sign,3.347,.147,.436,PALE,STONE)
        m.box(0,4.777,0,3.52,.152,3.615,'424338',TIMBER)
        for a in (0.,pi):
            with m.at(rot=a):
                for sign in (-1,1):
                    m.box(sign*1.333,1.324,1.999,.287,1.873,.27,'71412d',MASONRY)
                    m.box(sign*1.351,.558,1.981,.419,.274,.366,ASH,STONE)
                    m.box(sign*1.352,2.127,1.969,.416,.243,.417,SAND,STONE)
                    dock._wheel(m,1.337*sign,1.229,2.196,.19,0,GILT)
                    m.cyl(1.356*sign,1.139,2.194,.024,2.183,FIR,TIMBER,5)
                m.box(.0,4.427,1.921,2.008,.489,.153,'3f4840',ENAMEL)
                m.box(.0,4.417,2.013,1.883,.367,.052,'34423d',ENAMEL)
                post._wreath(m,0,4.419,2.053,.238,8)
                for t in (-1,1):
                    panel(m,.561*t,4.406,2.057,.488,.031,'a58851',BRASSWORK)
                    for q in (-1,1):m.box(.676*t,4.421+.163*q,2.044,.484,.023,.027,'a38555',BRASSWORK)
    p.marker('customs',(ox,y+7.731,oz),[4.379,9.421,10.673],'旧海关拱门')
    for t in (-1,1):
        for q in (-1,1):
            p.lantern(ox+2.598*t,.409,oz+1.367*q,'done_station',0,.901)
    p.walk((ox-2.391,.435,oz-.497),(ox+3.975,.431,oz-.495),'done_station')


def driftwall(p):
    m=p.bg
    # Curved wave breakers at the ends. The quay itself is keyed in iron.
    m.box(-12.173,-1.957,5.914,22.391,4.721,.828,'666052',STONE)
    m.box(-12.172,.298,5.962,22.476,.281,1.071,'958168',STONE)
    m.box(-12.173,-1.655,6.344,22.472,.293,.276,'554d42',STONE)
    m.box(-12.174,-.122,6.234,22.427,.186,.374,'866444',TIMBER)
    for j in range(16):
        x=-22.761+j*1.417
        m.prism((x,-1.288,6.47),(.193,0,0),(0.,1.548,-.191),(0.,0.,.187),
                '4d4032',TIMBER)
        m.box(x,-.141,6.411,.464,.167,.526,'463f36',METAL)
        m.box(x,-1.074,6.483,.464,.129,.536,'443e36',METAL)
        m.box(x,.253,6.371,.392,.129,.327,'716149',TIMBER)
        if j in (0,2,6,10,13,15):
            p.put('harbor_bollard',x,.434,5.911,0.,1.23)
        for i in range(2):
            x0=x+(i-.5)*.71
            m.box(x0,.482,5.976,.688,.119,1.021,tint(SAND,.792+.167*cos(1.612*x0)),STONE)
    sounding(m,-12.797,-2.676,6.418,3.221,-.178)
    for x0 in (-19.186,-6.031):
        with m.at(x0,-1.834,6.368):post._arch_stones(m,0.,.419,.0,.397,.147,.133,11,'968770',STONE)
        dock._disk(m,x0,-1.413,6.271,.392,.099,'352e2a',IRONWORK,13)
        m.box(x0,-1.791,6.352,.779,.711,.041,'352e2a',IRONWORK)
        for j in range(7):m.box(x0+.104*(j-3),-1.59,6.393,.037,.866,.041,'645343',IRONWORK)
    # A decommissioned landing runs beneath the gauge. Several missing planks
    # and the dropped outer section distinguish it from an operational ferry.
    for j in range(10):
        x=-12.011+.83*j
        for t in (-1,1):
            z=7.662+t*.701
            m.cyl(x,EAST-.671,z,.136,1.817+.219*sin(x),'483e31',TIMBER,8,.104)
            m.cyl(x,EAST+.93+.218*sin(x),z,.131,.079,IRON,IRONWORK,8)
            if j in (0,4,8):m.beam((x,EAST+.751,z),(x+.937,EAST-.217,z),.113,FIR,TIMBER)
        if j in (4,6):continue
        for q in range(5):
            if q==4 and j%2==0:continue
            m.prism((x+(q-2)*.154,EAST+.728+.11*sin(x),7.687),(.073,.0,.0),(0,.053,.0),
                    (0.,.114*sin(x),.779+.079*sin(j*q)),tint('675441',.928+.122*sin(q+j*3)),TIMBER)
    for x0,x1 in [(-12.363,-9.132),(-7.819,-3.979)]:
        for s in (-1,1):m.beam((x0,EAST+.543,7.651+s*.475),(x1,EAST+.594,7.683+s*.479),.128,FIR,TIMBER)
    post._ladder(m,(-11.324,EAST+.738,7.232),(-11.319,.773,6.314),.497,9)
    # One old slewing pedestal remains at the edge of the inspection berth.
    with m.at(-3.711,.372,4.919):
        dock._rounded(m,.0,.0,.0,1.607,.211,1.614,.159,'746b58',STONE)
        m.cyl(.0,.196,.0,.658,.317,'5e523d',IRONWORK,19,.516)
        m.cyl(.0,.441,.0,.455,.768,'7a422c',IRONWORK,19,.426)
        for i in range(10):
            with m.at(rot=i*TAU/10):
                m.beam((0,.273,.611),(.0,.744,.352),.077,FIR,IRONWORK)
                m.cyl(.0,1.077,.513,.033,.286,'845f39',IRONWORK,6)
        m.cyl(0,1.077,0,.617,.177,'594a3b',METAL,21)
        for i in range(27):
            with m.at(rot=i*TAU/27):m.box(0,1.176,.622,.111,.122,.118,'704630',IRONWORK)
        m.cyl(0,1.243,0,.365,.044,'372e26',IRONWORK,21)
        m.box(.0,1.431,.0,.202,.344,.224,'6a4c31',IRONWORK)
    # Blackened survey cleats keep their tensioned shore lines.
    for x0 in (-22.652,-18.871,-10.414,-2.339):
        post._barrel(m,x0,.34,4.83,.737)
    p.marker('quay',(-8.432,1.119,6.171),[8.486,3.573,3.664],'废潮汐栈桥')

def semaphore(p):
    """Mechanical tide board on cast-iron crossheads. Its two coloured arms
    face inland along the mail road. The lower watch room houses the winch.
    """
    m=p.bg
    x,y,z=PIER
    with m.at(x,y,z):
        # Tidal keeper's plinth and octagonal weatherboard lantern house.
        dock._rounded(m,0,-.221,0,3.519,.592,2.681,.281,'675d4c',STONE)
        dock._rounded(m,0,.371,0,3.411,.191,2.571,.242,SAND,STONE)
        m.box(.0,1.616,.0,2.86,2.126,2.273,'804935',MASONRY)
        for s in (-1,1):
            for t in (-1,1):
                m.box(s*1.369,1.636,1.063*t,.207,2.194,.226,'735135',STONE)
                for i in range(5):
                    m.box(1.364*s,.766+.419*i,1.073*t,.268,.168,.261,'967d59',STONE)
            with m.at(rot=pi/2*s):
                freight_door(m,0,.597,1.441,.843,1.426,'46544e')
                m.box(0,.183,1.946,1.161,.416,.709,'716750',STONE)
                m.box(0,.456,1.742,1.156,.18,.537,CHALK,STONE)
        for d in (0.,pi):
            with m.at(rot=d):
                for xx in (-.607,.607):
                    post._window(m,xx,.946,1.14,.68,.827,True,False,True)
        m.box(0,2.704,.0,3.203,.257,2.548,SAND,STONE)
        m.box(0,2.867,.0,3.569,.143,2.867,FERRO,IRONWORK)
        for j in range(23):
            m.box((j-11)*.151,2.988,0,.146,.116,2.879,tint('71563d',.877+.152*cos(j*4.207)),TIMBER)
        for s in (-1,1):
            handrail(m,(-1.708,3.049,1.362*s),(1.708,3.049,1.362*s),.658,.557)
            handrail(m,(1.702*s,3.05,-1.342),(1.702*s,3.05,1.347),.654,.57,skip=1)
        # Cast pylon, pivot discs and chain runs.
        for s in (-1,1):
            m.box(.0,5.981,.231*s,.306,5.838,.191,'4c5245',IRONWORK)
            for t in (-1,1):m.beam((1.223*t,3.093,.391*s),(.0,5.172,.231*s),.101,FERRO,IRONWORK)
            for k in range(13):
                m.box(.019,4.37+k*.283,s*.261,.422,.056,.113,'70563d',TIMBER)
            m.rod((.0,3.053,s*.815),(.0,6.213,s*.206),.049,'734b35',IRONWORK,6)
        for v in (3.227,4.229,5.349,6.519,7.106,8.036,8.927):
            m.box(.0,v,0.,.497,.123,.679,'624b34',IRONWORK)
        m.box(0,8.911,.0,2.841,.177,.294,'51412f',TIMBER)
        for s in (-1,1):
            m.beam((0,8.201,0),(1.242*s,8.893,0),.087,FIR,TIMBER)
            m.cyl(s*1.213,8.951,0,.073,.497,FERRO,IRONWORK,7)
            m.cyl(s*1.213,9.221,0,.189,.253,'7b402d' if s<0 else '416047',ENAMEL,8)
            m.cyl(s*1.213,9.46,0,.231,.139,'4a5f57',ROOF,8,.071)
        for i,(a,h,c) in enumerate([(.431,7.991,'843727'),(-2.861,6.573,'a48848')]):
            d=(cos(a),sin(a),0.)
            n=(-sin(a),cos(a),0.)
            o=(.0,h,.409)
            def pt(t,q=.0,v=.0):return add(add(add(o,scale(d,t)),scale(n,q)),(0,0,v))
            m.prism(pt(.712),scale(d,1.427),scale(n,.047),(0,0,.062),'4a4135',IRONWORK)
            m.prism(pt(1.641),scale(d,1.092),scale(n,.236),(0,0,.064),c,PAINTED)
            m.prism(pt(2.279),scale(d,.124),scale(n,.243),(0,0,.073),PALE,PAINTED)
            m.prism(pt(.0),scale(d,.129),scale(n,.273),(0,0,.082),FERRO,IRONWORK)
            dock._disk(m,.0,h,.217,.242,.362,'384942',IRONWORK,11)
            dock._disk(m,.0,h,.566,.129,.073,'895c34',BRASSWORK,9)
            m.rod(pt(-.559,0,-.091),pt(-.559,0,.114),.151,'805637',IRONWORK,9)
            m.rod(pt(-.559),(-.55 if not i else .55,3.817,.538),.029,'42362b',IRONWORK,6)
            dock._wheel(m,-.57 if not i else .57,3.761,.55,.398,9,'946331',7)
            m.box(-.57 if not i else .57,3.362,.369,.13,.642,.149,FERRO,IRONWORK)
        m.cyl(.0,8.837,.0,.069,.916,FERRO,METAL,7)
        m.cyl(.0,9.702,.0,.116,.118,GILT,BRASSWORK,8,.031)
        post._ladder(m,(.0,.57,-1.914),(-.004,3.294,-1.413),.484,8)
    p.marker('semaphore',(x,y+8.066,z),[4.838,9.84,3.115],'旧港潮汐信号楼')

def salt_marsh(p):
    rng=random.Random(42758)
    r=rng.uniform
    m=p.bg
    # Stone and board remains of the weigh house are visible even in summer.
    with m.at(-16.241,.624,-6.677,-.011):
        m.box(.0,.061,.0,4.427,.129,3.972,'655640',TARMAC)
        chipped_wall(m,(-1.956,.117,-1.827),(-1.984,.112,1.486),1.184,.368,'784733',seed=758)
        chipped_wall(m,(-1.613,.093,-1.774),(1.914,.132,-1.778),1.34,.361,'86482e',seed=142)
        m.box(-1.627,1.493,-1.287,.561,2.877,.616,'73412d',MASONRY)
        for h in (.436,2.457,2.812):m.box(-1.637,h,-1.291,.663,.139,.717,ASH,STONE)
        m.box(.0,.168,.0,2.414,.156,1.773,'51483c',IRONWORK)
        for i in range(11):m.box((i-5)*.207,.261,.0,.194,.098,1.686,'63442f',TIMBER)
        dock._wheel(m,.891,.683,.116,.522,13,'72462f',9)
        strewn(m,.763,.144,.128,461,1.186,28,'704231')
    for j in range(119):
        x,z=r(-36.,37.),r(-31.,-15.)
        h=p.sample(x,z)
        if h<2.916 or p.kerb(x,z)[0]<2.118 or p.cleared(x,z,1.849):continue
        c=blend('414745','706557',r(.163,.794))
        cliff(m,x,h-1.813,z,r(1.716,5.878),r(1.777,4.971),r(1.941,4.112),j*166,c,.154,-.413,3,.844)
    for i in range(51):
        x,z=(r(-31.,-21.),r(13.287,25.793)) if i<22 else (r(15.,28.),r(11.873,23.643))
        h=p.sample(x,z)
        if h<p.water-.563:continue
        cliff(m,x,h-1.64,z,r(1.523,3.496),r(2.09,4.151),r(1.847,2.972),i*151,'535a56',.223,-.192,3,.65)
    for j in range(1191):
        x=r(-40.,36.)
        z=beach(x)+r(.816,4.083)
        h=p.sample(x,z)
        if h<p.water-.166 or h>p.water+.354 or p.cleared(x,z,.394):continue
        if -22<x<-2.237:continue
        s=r(.38,1.328)
        p.put('valley_reeds',x,h-.07,z,r(.0,TAU),s)
        if j%2:
            p.put('crag%d'%(j%4),x,h-.097,z,r(.0,TAU),r(.119,.418))
    p.vegetation=lambda x,y,z,a,b:(a*ramp(z,6.31,-1.87)*.896,.247 if y<2.219 else .137,.717+ramp(y,1.47,3.668)*.341)
    p.scatter(1.061,.431,.691,1.614,.663)

def east():
    p=Frontier('M',EAST,[-1.411,1.194,-.947,35.41,.493],tideplain)
    eastroads(p)
    p.make_ground()
    archhouse(p)
    driftwall(p)
    semaphore(p)
    rail_edge(p,[(-22.117,2.651),(-22.114,4.981),(-20.17,5.27),(-18.192,5.289)],True)
    rail_edge(p,[(-.186,4.851),(2.312,5.38),(4.941,5.539),(7.724,5.621)],False)
    for x,z in ((-21.879,5.037),(-12.017,5.313),(-5.931,5.263),(-1.962,4.871),(7.473,5.509)):
        p.lantern(x,p.sample(x,z),z,'done_station',.0,.861)
    telegraph(p,[(-31.713,-2.838),(-25.617,-.85),(-19.997,-.475),(-13.471,-.961),
                 (-11.882,-.994)],3.338,.267,'done_station')
    telegraph(p,[(-5.162,-1.119),(1.661,-1.318),(8.296,-1.379),(15.712,-1.308),
                 (21.947,-1.174),(28.991,-.431)],3.391,.291,'done_station')
    salt_marsh(p)
    return p
