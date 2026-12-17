"""The Sui valley: three farm courts between a watermill and the North Line.

All dimensions and pivots use the same half-scale units as the rolling stock.
The changed parts of each building site are separate groups of instances. The
river, paths, mills, domestic boiler house and old passenger halt persist through
all six states. There is deliberately no game state, randomness from the
simulation or file I/O here.
"""
from forge import *
from places import Place, ramp, hill, sat
from bisect import bisect_right
import heritage as trim
import harbour as goods

# Local clays and stone. Bright zinc trim distinguishes the horticultural works.
CHALK = 'e0d4af'
IVORY = 'd3c79c'
SAND = 'b09a75'
ASH = '807966'
STONEWALL = '958972'
QUARRY = '736c5c'
OX = '8e452e'
RED = 'af6041'
MAROON = '6b352b'
BARK_BROWN = '664735'
OAK = '895635'
ASHWOOD = 'ad774a'
RYE = 'c09555'
TAR = '35352e'
PITCH = '2b312f'
ELM = '355147'
JADE = '36655b'
FIR = '223f3b'
GREEN = '416b5e'
VERDIGRIS = '62897b'
GREY = '424e52'
PEWTER = '606e6c'
SOOT = '252f32'
DUSK = '384856'
COPPERWIRE = 'ba844c'
HONEY = 'f8bb67'
BLUE_PANE = '4c706e'

FARM = (4.49,.602,-12.215)
HUB = (8.525,.30,1.061)
STATION = (-.542,.30,1.028)
GRAIN = (17.274,.30,1.143)
MILL = (-8.617,.023,.092)
WIND = (-6.98,2.372,-14.375)
WIND_YAW = -.365
BRIDGE_X = -14.245
RAIL_Z = 5.5
# x, radius, sill-to-spring height, rise. The two aisles share columns with
# the higher central palm house. The ridge ventilators are on the middle nave.
NAVES = ((0.,2.024,1.967,1.688),(-3.369,1.345,1.313,1.071),(3.369,1.345,1.313,1.071))
GLASS_LENGTH = 7.644


def _gable(m,w,d,y,rise,wall,c=GREY,k=SLATES,over=.174,frame=IVORY,kind=MASONRY):
    """Deep bargeboards and ridge tiles over a pitched roof, ridge along X."""
    slope=rise*2/d
    for s in (-1,1):
        pts=[(s*w*.5,y,-d*.5),(s*w*.5,y,d*.5),(s*w*.5,y+rise,0)]
        m.face(pts,wall,kind,(s,0,0))
        a,b=d*.5+over,w*.5+over
        h=y-slope*over+.095
        top=(0,y+rise+.095,0)
        m.face([(-b,h,a*s),(b,h,a*s),(b,top[1],0),(-b,top[1],0)],c,k,Y,(.84,.84,1,1))
        m.box(0,h-.046,a*s,b*2+.025,.119,.092,frame,TIMBER)
        m.box(0,h-.072,(a+.055)*s,b*2+.07,.088,.082,FIR,IRONWORK)
        for end in (-1,1):
            m.beam((s*b,h-.013,a*end),(s*b,top[1]-.013,0),.096,frame,TIMBER,.154)
            m.beam((s*(b+.046),h+.036,a*end),(s*(b+.046),top[1]+.032,0),.038,c,k,.068)
        for j in range(round(w/.36)+1):
            x=(j/round(w/.36)-.5)*(w-.09)
            m.beam((x,y-.124,d*.48*s),(x,h-.088,(a-.042)*s),.055,OAK,TIMBER,.093)
    m.box(0,y+rise+.108,0,w+over*2+.168,.094,.164,tint(c,1.22),METAL)


def _pole(m,x,z,foot,head,paint=JADE):
    """Cast standard with a decorated foot and impost."""
    h=head-foot
    goods._profile(m,x,foot,z,[(0,.082),(.067,.093),(.091,.072),(.239,.066),
                       (.273,.05),(h-.209,.043),(h-.169,.063),(h-.092,.055),
                       (h-.041,.097),(h,.097)],paint,IRONWORK,8)
    for dh in (.237,h-.192):m.cyl(x,foot+dh,z,.071,.038,COPPERWIRE,BRASSWORK,8,caps=False)


def _drain(m,x,z,h):
    m.cyl(x,.084,z,.044,h-.079,FIR,IRONWORK,7)
    m.cyl(x,h-.155,z,.062,.164,VERDIGRIS,METAL,7,.089)
    for t in (.357,.79*h):m.cyl(x,t,z,.052,.063,ASH,METAL,7)


def _roof_arc(m,centre,z,metal,heavy=False,depth=.039):
    """A rib made from flanged iron flats, tracing an elliptical glass bay."""
    x,r,h,rise=centre
    n=16 if x==0 else 12
    def at(a,off=0):return (x+(r+off)*cos(a),h+(rise+off)*sin(a),z)
    for j in range(n):
        a,b=pi*j/n,pi*(j+1)/n
        m.beam(at(a),at(b),depth,metal,PAINTED,.068 if heavy else .035)
        if heavy:
            m.beam(at(a,-.113),at(b,-.113),depth*.48,FIR,IRONWORK,.035)
            m.beam(at(a),at(b,-.113),.021,VERDIGRIS,METAL,.021)
    if heavy:
        for side in (-1,1):
            sx=x+side*r
            m.beam((sx,h-.387,z),(sx-side*.497,h+.117,z),.034,JADE,PAINTED)
            m.beam((sx,h-.24,z),(sx-side*.313,h+.11,z),.025,VERDIGRIS,METAL)
        m.box(x,h+.114,z,r*2,.036,.039,JADE,PAINTED)


def _knee_wall(m,centre):
    x,r,_,_=centre
    z=GLASS_LENGTH*.5
    for side in (-1,1):
        if x*side>=0:
            xx=x+side*r
            m.box(xx,.187,0,.216,.374,GLASS_LENGTH,RED,MASONRY)
            m.box(xx,.39,0,.236,.07,GLASS_LENGTH,SAND,PLASTER)
        with m.at(x,0,side*z,0 if side>0 else pi):
            if not x:
                for sign in (-1,1):
                    w=r-.721
                    m.box(sign*(.721+w*.5),.183,0,w,.37,.215,RED,MASONRY)
                    m.box(sign*(.721+w*.5),.391,0,w,.081,.268,IVORY,PLASTER)
            else:
                m.box(0,.183,0,2*r,.366,.203,RED,MASONRY)
                m.box(0,.383,0,2*r+.05,.081,.247,IVORY,PLASTER)


def _glass_bay(m,g,centre):
    x,r,h,rise=centre
    z=GLASS_LENGTH*.5
    n=16 if not x else 12
    def a(j,v):
        angle=pi*j/n
        return (x+r*cos(angle),h+rise*sin(angle),v)
    for j in range(n):
        v=(j+.5)*pi/n
        g.face([a(j,-z),a(j,z),a(j+1,z),a(j+1,-z)],'acdfdc',PLAIN,(cos(v),sin(v),0))
        if j%2==0:
            q=a(j,0)
            m.box(*q,.031,.037,2*z+.104,IVORY,PAINTED)
    # The outside fillets are heavy, the intermediate bow bars deliberately fine.
    for j in range(13):
        v=z*(1-j/6)
        _roof_arc(m,centre,v,IVORY if j%3 else VERDIGRIS,j%6==0,.074 if j%3==0 else .032)
    for s in (-1,1):
        xx=x+s*r
        if not x or s*x>0:
            lower=1.305 if not x else .396
            g.face([(xx,lower,-z),(xx,lower,z),(xx,h,z),(xx,h,-z)],'a6dcd9',PLAIN,(s,0,0))
            m.box(xx,h+.013,0,.147,.104,2*z+.223,FIR,IRONWORK)
            m.box(xx,h+.061,0,.122,.029,2*z+.233,IVORY,PAINTED)
            for j in range(13):
                zz=z*(1-j/6)
                if j%3==0:
                    _pole(m,xx,zz,.155,h)
                    m.box(xx,.31,zz,.235,.433,.201,RED,MASONRY)
                    m.box(xx,.53,zz,.256,.075,.242,CHALK,PLASTER)
                    m.box(xx,h-.143,zz,.157,.069,.156,COPPERWIRE,BRASSWORK)
                else:m.box(xx,(lower+h)*.5,zz,.034,h-lower,.034,IVORY,PAINTED)
            m.box(xx,(h+lower)*.5,0,.032,.041,2*z,IVORY,PAINTED)
            if x:
                _drain(m,xx+s*.114,-z+.114,h)
                _drain(m,xx+s*.114,z-.104,h)
        # Separate front and back fanlights. No glass cuts across the door.
        with m.at(x,0,z*s,0 if s>0 else pi),g.at(x,0,z*s,0 if s>0 else pi):
            fan=[(r*cos(pi*j/n),h+rise*sin(pi*j/n),0) for j in range(n+1)]
            g.face(fan,'abdcdb',PLAIN,Z)
            m.box(0,h,.037,2*r+.045,.078,.093,FIR,IRONWORK)
            m.box(0,h-.033,.097,2*r,.034,.042,IVORY,ENAMEL)
            for j in range(1,n):
                if j%2 and x:continue
                end=add(fan[j],(0,0,.046))
                m.beam((0,h,.046),end,.031,IVORY,PAINTED,.036)
            trim._arc_band(m,0,h,.04,.246 if x else .414,.048,.078,JADE,METAL,12)
            trim._profile(m,0,h,.056,.094 if x else .184,.081,14,COPPERWIRE,BRASSWORK)
            trim._profile(m,0,h,.134,.051 if x else .11,.031,14,IVORY,ENAMEL)
            if x:
                g.face([(-r,.397,0),(r,.397,0),(r,h,0),(-r,h,0)],'a4dcd7',PLAIN,Z)
                for j in (-2,-1,0,1,2):
                    m.box(j*r/3,(h+.391)*.5,.037,.046,h-.391,.041,IVORY,PAINTED)
                m.box(0,.811,.039,r*2,.046,.047,IVORY,PAINTED)
            else:
                for side in (-1,1):
                    w=r-.725
                    xx=side*(r-w*.5)
                    g.face([(xx-.5*w,.41,0),(xx+.5*w,.41,0),(xx+.5*w,h,0),(xx-.5*w,h,0)],'abdfdd',PLAIN,Z)
                    for j in (-1,1):m.box(xx+j*w/6,(h+.41)/2,.036,.038,h-.41,.043,CHALK,PAINTED)
                    for y in (.928,1.474):m.box(xx,y,.037,w,.051,.045,IVORY,PAINTED)
                    m.box(side*.712,1.01,.064,.132,2.026,.19,JADE,PAINTED)
                    m.box(side*.715,.284,.089,.209,.577,.214,RED,MASONRY)
                    m.box(side*.715,.559,.094,.235,.079,.224,IVORY,PLASTER)
                    m.box(.316*side,.873,.095,.625,1.667,.066,ELM,PAINTED)
                    trim._panel(m,.316*side,1.133,.136,.521,.961,LIT,WINDOW)
                    trim._panel(m,.316*side,.378,.144,.48,.329,JADE,PAINTED)
                    m.box(.316*side,1.13,.149,.034,.964,.029,IVORY,PAINTED)
                    for y in (.83,1.27):m.box(.316*side,y,.162,.513,.027,.024,IVORY,PAINTED)
                    m.box(.111*side,.604,.174,.048,.173,.05,BRASS,BRASSWORK)
                m.box(0,1.804,.095,1.467,.186,.124,FIR,IRONWORK)
                m.box(0,1.809,.166,1.291,.109,.026,JADE,PAINTED)
                for side in (-1,1):
                    m.box(side*.584,1.806,.193,.029,.087,.021,BRASS,BRASSWORK)
                m.box(0,.053,.243,1.61,.104,.518,ASH,STONE)
                m.box(0,.027,.474,1.772,.054,.247,SAND,STONE)
                # Engraved ear of barley above the entry.
                for side in (-1,1):
                    for j in range(4):
                        y=2.412+.149*j
                        m.beam((0,y,.175),(side*(.247-j*.024),y+.169,.175),.068,BRASS,BRASSWORK,.036)
                m.box(0,2.746,.171,.053,.914,.047,BRASS,BRASSWORK)
            trim._pinnacle(m,0,h+rise,.024,.91 if x else 1.16)


def _ridge_vent(m):
    # Clerestory with a row of open ventilating louvres and cast cresting.
    for s in (-1,1):
        m.box(s*.29,3.653,0,.086,.077,6.896,JADE,PAINTED)
        m.box(s*.29,3.789,0,.061,.183,6.88,PEWTER,DARK_GLASS)
        for j in range(23):
            z=(j-11)*.306
            m.box(s*.315,3.789,z,.046,.217,.039,CHALK,PAINTED)
        m.box(s*.311,3.882,0,.093,.068,6.951,JADE,PAINTED)
        m.face([(s*.419,3.917,-3.541),(s*.419,3.917,3.541),(0,4.072,3.541),(0,4.072,-3.541)],GREEN,ROOF,Y)
        m.box(s*.41,3.893,0,.067,.06,7.106,JADE,METAL)
        m.box(0,3.742,s*3.417,.613,.274,.067,ELM,METAL)
        m.face([(-.42,3.917,3.542*s),(.42,3.917,3.542*s),(0,4.072,3.542*s)],JADE,ROOF,(0,0,s))
    m.box(0,4.073,0,.109,.091,7.173,VERDIGRIS,METAL)
    for j in range(-11,12):
        z=j*.297
        m.cyl(0,4.115,z,.027,.166 if j%2 else .224,COPPERWIRE,BRASSWORK,5,.008)


def _nursery(m):
    """Hot-water tables, service valves and tiered seedlings seen through glazing."""
    rng=random.Random(35496)
    for side in (-1,1):
        for i in (1,2,3):
            x=(1.227,2.754,3.964)[i-1]*side
            w=(.83,.614,.639)[i-1]
            y=.436 if i==1 else .318
            for z in (-2.696,-.919,.919,2.696):
                m.box(x,y-.057,z,w,.127,1.614,TAR,TIMBER)
                m.box(x,y+.03,z,w-.037,.046,1.58,'593b2a',SOIL)
                for end in (-1,1):
                    m.box(x+end*w*.485,y,z,.036,.139,1.65,ASHWOOD,TIMBER)
                    m.box(x,y/2-.043,z+end*.663,w-.05,y-.059,.081,OAK,TIMBER)
                for j in range(10):
                    t=(j//2-2)*.288
                    u=x+(j%2-.5)*w*.429+rng.uniform(-.055,.055)
                    root=(u,y+.047,z+t)
                    a=rng.uniform(-pi,pi)
                    c=rng.choice(('769352','8d9851','729456','526932','4a783f','809c41'))
                    h=rng.uniform(.14,.324)
                    for r in range(4):
                        angle=a+r*1.569
                        d=(cos(angle)*h,.71*h,sin(angle)*h)
                        b=(-.104*sin(angle),0,.104*cos(angle))
                        mid=add(root,add(scale(d,.57),(0,.073,0)))
                        m.face([root,add(mid,b),add(root,d),sub(mid,b)],c,FIELD,Y,(.31,.83,1.19,.99))
        for i,xx in enumerate((1.754,2.225,4.464)):
            x=xx*side
            trim._pipe(m,[(x,.094,-3.295),(x,.519,-3.295),(x,.519,3.246),(x,.101,3.246)],.044,COPPERWIRE,BRASSWORK,6,2.16,True)
        for z in (-2.556,0,2.556):
            trim._gaslight(m,side*.997,2.841,z,.857)
            m.cyl(side*.997,2.84,z,.018,.609,FIR,IRONWORK,6)
            trim._gaslight(m,side*3.37,2.297,z,.732)
    for x in (-2.059,2.059):m.cyl(x,.022,3.305,.107,.729,COPPERWIRE,BRASSWORK,8)


def _winter_garden():
    """Paxton-style wrought iron, three linked elliptical spans, glass separate."""
    m=Mesh('valley_hothouse')
    g=Mesh('valley_glass')
    m.box(0,.003,0,9.683,.115,7.892,'868270',TARMAC)
    for centre in NAVES:
        _knee_wall(m,centre)
        _glass_bay(m,g,centre)
    _ridge_vent(m)
    _nursery(m)
    for z in (-2.738,-2.333):
        trim._pipe(m,[(4.456,.433,z),(4.456,.89,z),(5.068,.89,z),(5.068,.165,z)],.071,COPPERWIRE,BRASSWORK,9,1.74,True)
    return [m,g]


def _sails():
    """Sail stock centred on the windshaft. Local Z is the *only* rotation axis."""
    m=Mesh('valley_sails')
    for j in range(4):
        angle=.708+j*pi/2
        def pt(u,v,h=0):
            # Each sail has weather: a gentle helical twist along its length.
            d=h+.119*v*(1.32-u*.181)
            return (cos(angle)*u-sin(angle)*v,sin(angle)*u+cos(angle)*v,d)
        m.beam(pt(.02,0),pt(4.287,0),.113,ASHWOOD,TIMBER,.101)
        m.beam(pt(.085,-.028),pt(1.465,-.028),.139,OAK,TIMBER,.126)
        for t in (.315,.719,1.292):
            m.beam(pt(t-.033,0),pt(t+.033,0),.156,FIR,IRONWORK,.143)
        for b in (-.166,.233,.496,.731):
            m.beam(pt(1.206,b*.658),pt(4.217,b),.037,CHALK,TIMBER,.047)
        for i in range(14):
            u=1.225+i*.228
            v=.654+i*.0264
            m.beam(pt(u,-.177*v,.027),pt(u,.762*v,.027),.038,IVORY,TIMBER,.031)
            if i<13:
                # Shutter boards on the weather side, stitched linen in the centre.
                c=CHALK if (i+j)%4 else IVORY
                if (j%2==0 and i<5) or i<2:continue
                v1=v+.0264
                a,b=(.035,.698) if i>3 else (.044,.471)
                p=[pt(u,a*v,.018),pt(u+.213,a*v1,.018),
                   pt(u+.213,b*v1,.011),pt(u,b*v,.011)]
                for s in (-1,1):m.face(p,c,PLAIN,(0,0,s),(.87,.98,1.07,1.04))
        for t in (.029,.731):
            for i in (1,4,7,10):
                u=1.225+i*.228
                v=.654+i*.0264
                m.rod(pt(u,t*v,.01),pt(u,t*v,.063),.019,TAR,METAL,6)
        m.rod(pt(.296,0,.086),pt(.296,0,.132),.052,BRASS,BRASSWORK,8)
    for z,r,d,c in [(-.21,.286,.204,TAR),(-.061,.259,.169,OX),(.104,.212,.032,BRASS),(.139,.135,.131,FIR)]:
        goods._disk(m,0,0,z,r,d,c,METAL,16)
    goods._disk(m,0,0,.253,.075,.052,BRASS,BRASSWORK,8)
    return m


def _windmill():
    """Battered limewashed tower with a stage, a copper cap and tail fan."""
    m=Mesh('valley_tower')
    m.lathe(0,0,0,[(0,1.687),(.191,1.683),(.239,1.556),(1.461,1.426),
                    (1.629,1.454)],'9b8060',STONE,32)
    m.lathe(0,0,0,[(1.539,1.427),(4.699,.967),(4.921,.983)],CHALK,PLASTER,32)
    for y,r,h,c,k in [(1.405,1.517,.197,OX,MASONRY),(1.863,1.419,.079,ASHWOOD,TIMBER),
                      (3.152,1.227,.063,JADE,METAL),(3.196,1.219,.036,IVORY,PLASTER),
                      (4.512,1.035,.059,FIR,METAL),(4.634,1.058,.085,OAK,TIMBER),
                      (4.86,1.115,.141,OX,MASONRY)]:
        m.cyl(0,y,0,r,h,c,k,32)
    for j in range(8):
        a=j*pi/4
        with m.at(rot=a):
            if j==0:
                with m.at(0,0,1.536):trim._sliding_door(m,1.0,1.146,JADE)
            elif j in (2,4,6):
                m.box(0,.837,1.442,.571,.635,.131,ASH,TIMBER)
                trim._sash(m,0,.837,1.49,.527,.612,True,IVORY,1,1,1)
            if j==6:
                with m.at(0,1.579,1.392,size=.898):trim._door(m,0,0,MAROON)
            elif j in (0,2,4):
                m.box(0,2.448,1.263,.622,.678,.196,JADE,TIMBER)
                trim._sash(m,0,2.448,1.343,.506,.633,j==2,JADE,1,1,2)
                m.box(0,2.763,1.301,.574,.096,.196,JADE,TIMBER)
            elif j in (1,3,5,7):
                m.box(0,3.912,1.031,.503,.622,.224,OX,TIMBER)
                trim._sash(m,0,3.912,1.134,.383,.592,j==1,OX,1,1,2)
                m.box(0,4.216,1.117,.484,.092,.206,OX,TIMBER)
    # Walkable plank gallery. Each beam is tucked into the tower behind its strut.
    for j in range(24):
        a=j*TAU/24
        with m.at(rot=a):
            m.beam((0,1.463,1.275),(0,1.463,2.067),.105,WOOD,TIMBER,.118)
            if not j%2:
                m.beam((0,.674,1.465),(0,1.465,1.962),.094,OAK,TIMBER)
            if j not in (11,13):
                m.box(0,1.854,1.99,.051,.717,.058,JADE,PAINTED)
                m.box(0,2.197,1.99,.072,.046,.073,CHALK,PAINTED)
        def pt(t,r,h):return (r*sin(t*TAU/24),h,r*cos(t*TAU/24))
        for i in range(3):
            u=j+i/3+.004
            v=j+(i+1)/3-.004
            m.face([pt(u,1.317,1.571),pt(u,2.034,1.571),pt(v,2.034,1.571),pt(v,1.317,1.571)],
                   tint(ASHWOOD,1.-.105*(i%2)),TIMBER,Y)
        m.beam(pt(j,2.024,1.53),pt(j+1,2.024,1.53),.1,WOOD,TIMBER,.098)
        for height in (1.848,2.18):
            m.beam(pt(j,1.99,height),pt(j+1,1.99,height),.038,JADE,PAINTED,.041)
    # Curved standing seams distinguish the cap from a conical barn roof.
    cap=[(4.878,1.199),(4.962,1.267),(5.135,1.205),(5.421,1.054),
         (5.684,.823),(5.921,.389),(6.111,.19),(6.353,.08)]
    m.lathe(0,0,0,cap,GREEN,ROOF,24)
    m.cyl(0,4.851,0,1.217,.085,FIR,METAL,24)
    for j in range(12):
        a=j*pi/6
        pts=[(cos(a)*r,h,sin(a)*r) for h,r in cap]
        goods._tube(m,pts,.019,'78a18e',METAL,5)
    trim._pinnacle(m,0,6.303,0,1.114)
    goods._disk(m,0,5.332,.633,.286,.621,FIR,IRONWORK)
    goods._disk(m,0,5.332,1.241,.201,.164,BRASS,BRASSWORK)
    goods._disk(m,0,5.332,1.386,.136,.936,TAR,IRONWORK)
    for z in (1.46,2.171):goods._disk(m,0,5.332,z,.182,.089,BRASS,BRASSWORK)
    # Tail carriage and the little fan that turns the cap into the wind.
    for s in (-1,1):
        m.beam((.44*s,4.972,-.909),(.14*s,5.77,-2.29),.064,OAK,TIMBER)
        m.beam((.306*s,5.61,-.657),(.14*s,5.77,-2.29),.048,ELM,PAINTED)
    m.rod((-.351,5.77,-2.29),(.35,5.77,-2.29),.061,IRON,IRONWORK,9)
    with m.at(-.326,5.77,-2.293,-pi/2):
        for j in range(8):
            a=j*pi/4+.122
            def f(u,v):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),v*.33)
            m.beam(f(.037,0),f(.73,0),.026,OAK,TIMBER)
            pts=[f(.254,.02),f(.723,.01),f(.664,.218),f(.234,.107)]
            for s in (-1,1):m.face(pts,IVORY,PAINTED,(0,0,s))
        goods._disk(m,0,0,-.09,.093,.192,BRASS,BRASSWORK)
    return m


def _wheel():
    """Braced oak buckets with steel hoops. Axis along local +Z."""
    m=Mesh('valley_waterwheel')
    for s in (-1,1):
        z=.497*s
        for i in range(24):
            a=TAU*i/24
            b=TAU*(i+1)/24
            def p(t,r,offset=0):return (r*cos(t),r*sin(t),z+offset)
            m.beam(p(a,1.686),p(b,1.686),.114,OAK,TIMBER,.197)
            m.beam(p(a,1.723,.064*s),p(b,1.723,.064*s),.041,IRON,IRONWORK,.039)
            m.beam(p(a,.596),p(b,.596),.085,OX,TIMBER,.087)
            if i%2==0:
                m.beam(p(a,.081),p(a,1.703),.101,ASHWOOD,TIMBER,.114)
                m.beam(p(a,.627),p(b,1.56),.039,TAR,IRONWORK,.046)
                goods._disk(m,*p(a,1.695,-.078),.061,.151,TAR,IRONWORK,8)
                goods._disk(m,*p(a,1.695,.072*s),.033,.039*s,BRASS,BRASSWORK,7)
            if s==1:
                m.beam(p(a,1.751,-1.027),p(a,1.751,.032),.081,WOOD,TIMBER,.349)
                # Three-dimensional scoops with a short turned lip.
                axis=(0,0,.553)
                u=scale(sub(p(a,1.928),p(a-.101,1.56)),.5)
                v=scale(unit(cross(u,axis)),.041)
                center=mix(p(a,1.928,-z),p(a-.101,1.56,-z),.5)
                m.prism(center,axis,u,v,'8e613f',TIMBER)
                m.beam(p(a,1.952,-1.061),p(a,1.952,.065),.037,FIR,IRONWORK,.064)
        goods._disk(m,0,0,s*.471,.308,.11*s,OX,METAL,18)
        goods._disk(m,0,0,s*.573,.176,.092*s,BRASS,BRASSWORK,14)
    goods._disk(m,0,0,-1.055,.112,1.991,TAR,IRONWORK)
    return m


def _mill():
    """Riverside flour mill, oak storey over a stone-built turbine floor."""
    m=Mesh('valley_mill')
    w,d=4.94,4.09
    m.box(0,.668,0,w,1.736,d,'a39880',STONE,.66)
    m.box(0,1.438,0,w+.187,.184,d+.189,TAR,TIMBER)
    m.box(0,2.342,0,w+.12,1.673,d+.099,'d3c296',PLASTER)
    m.box(0,3.202,0,w+.259,.105,d+.259,OAK,TIMBER)
    _gable(m,w+.101,d+.13,3.203,1.537,OAK,'54483c',SHINGLE,.221,IVORY,TIMBER)
    for i in range(4):
        a=pi*i/2
        depth=(d if i%2==0 else w)*.5
        length=w if i%2==0 else d
        with m.at(sin(a)*depth,0,cos(a)*depth,a):
            m.box(0,1.598,.098,length+.141,.089,.089,BARK_BROWN,TIMBER)
            for j in range(5):
                x=length*(j/4-.5)
                m.box(x,2.387,.119,.088,1.526,.108,WOOD,TIMBER)
                if j%4==0:
                    m.beam((x,1.69,.122),(.588*x,3.209,.122),.085,BARK_BROWN,TIMBER)
            for x in (-length*.26,length*.26):
                if i!=3:trim._sash(m,x,.812,.005,.571,.787,(i+int(x>0))%2==0,IVORY,1,2,1)
                trim._sash(m,x*.595,2.366,.088,.632,.898,i<2,WOOD,1,1,2)
            if i==0 or i==2:
                with m.at():trim._door(m,0,0,OX,False,IVORY)
                for x in (-length*.452,length*.452):_drain(m,x,.232,3.086)
            else:
                for j in range(-2,3):
                    h=1.38-.438*abs(j)
                    m.box(.605*j,3.218+h/2,.067,.068,h,.073,ASHWOOD,TIMBER)
                trim._porthole(m,0,3.889,.128,.243,True)
    # Hoist out over the front wagon entrance, with stayed beam, pulley and rope.
    with m.at(0,2.944,1.998,-pi/2):
        m.box(0,.415,0,1.214,.847,1.19,'734f38',TIMBER)
        _gable(m,1.214,1.19,.838,.557,WOOD,GREY,SLATES,.119,OAK,TIMBER)
    with m.at(0,2.964,2.604,size=.701):trim._sliding_door(m,1.251,1.219,OX)
    m.box(0,4.001,2.703,.088,.114,1.043,OAK,TIMBER)
    m.rod((-.154,3.918,3.118),(.154,3.918,3.118),.097,TAR,IRONWORK,10)
    goods._cable(m,(0,3.909,3.199),(0,1.529,3.192),.012,.014,'ad925e')
    m.box(0,1.509,3.184,.08,.119,.083,IRON,IRONWORK)
    trim._stack(m,1.868,4.011,-.31,1.221,.426,.512,OX,2)
    # Axle bearing at the left wall. The wheel lives in a separate animated mesh.
    m.box(-2.459,.259,0,.126,.479,.666,OAK,TIMBER)
    m.rod((-2.382,.198,0),(-2.826,.198,0),.187,TAR,IRONWORK,14)
    return m


def _railclock(m,x,y,z,r=.276):
    """Small two-faced clock hung from the gable post of the passenger halt."""
    with m.at(x,y,z):
        for s in (-1,1):
            with m.at(rot=0 if s>0 else pi):
                goods._disk(m,0,0,0,r*1.11,.073,TAR,IRONWORK,28)
                goods._disk(m,0,0,.071,r*1.035,.024,BRASS,BRASSWORK,28)
                goods._disk(m,0,0,.095,r,.012,'ebddb3',ENAMEL,28)
                for j in range(12):
                    t=j*pi/6
                    trim._stroke(m,(.8*r*cos(t),.8*r*sin(t)),(.959*r*cos(t),.959*r*sin(t)),.111,.017,TAR,METAL)
                for t,l in ((1.11,.79),(-2.2,.561)):
                    trim._stroke(m,(0,0),(l*r*cos(t),l*r*sin(t)),.114,.017,SOOT,IRONWORK)
                goods._disk(m,0,0,.114,.023,.024,OX,METAL,7)


def _halt():
    m=Mesh('valley_halt')
    # The old halt has a one-storey booking office and a stationmaster's house.
    w,d=7.694,3.091
    honey_stone='b19872'
    m.box(0,.971,0,w,1.942,d,honey_stone,STONE)
    m.box(0,.113,0,w+.094,.226,d+.094,QUARRY,STONE)
    m.box(0,1.767,0,w+.069,.091,d+.081,RED,MASONRY)
    _gable(m,w,d,1.945,1.129,honey_stone,'435056',SLATES,.192,IVORY,STONE)
    for side in (-1,1):
        with m.at(0,0,side*d*.5,0 if side==1 else pi):
            for j in (-3,-2,2,3):
                x=j*1.038
                trim._sash(m,x,.882,.025,.618,.936,j!=-2,IVORY,1,2,1)
                trim._arc_band(m,x,1.322,.046,.347,.076,.061,OX,MASONRY,9,True)
                for a in (1,2,3):
                    t=pi*a/4
                    trim._stroke(m,(x,1.349),(x+.307*cos(t),1.341+.299*sin(t)),.049,.021,OAK,TIMBER)
            for x in (-3.731,-1.618,1.618,3.731):
                trim._quoin(m,x,.06,.158,1.83,.184,.112,7)
                _drain(m,x+.087,.179,1.845)
        with m.at(side*w/2,0,0,side*pi/2):
            for x in (-.769,.769):trim._sash(m,x,.928,.018,.687,.881,True,IVORY,1,2,1)
            for j in (-1,0,1):m.box(j*.538,2.238-.133*abs(j),.025,.071,.606-.268*abs(j),.127,OAK,TIMBER)
            trim._porthole(m,0,2.424,.073,.226,True)
        trim._stack(m,side*3.166,2.266,-.198,1.529,.519,.443,OX,2)
        m.box(side*3.166,3.504,-.198,.612,.067,.497,SAND,PLASTER)
    # A projecting cross gable with half timber panels, stained glass, and clock.
    with m.at(0,0,-.001,-pi/2):
        m.box(0,1.656,0,3.666,3.312,2.689,'b66746',MASONRY)
        m.box(0,1.955,0,3.819,.134,2.784,CHALK,PLASTER)
        m.box(0,2.674,0,3.711,1.307,2.707,'dcc49c',PLASTER)
        _gable(m,3.711,2.719,3.319,1.077,CHALK,GREY,SLATES,.189,'813e31',PLASTER)
    for s in (-1,1):
        with m.at(0,0,1.851*s,0 if s==1 else pi):
            trim._door(m,0,.006,JADE,False,IVORY)
            for x in (-.869,.869):
                trim._sash(m,x,.931,.003,.574,.856,True,IVORY,1,2,1)
                trim._sash(m,x*.621,2.686,.034,.707,.795,True,OAK,1,1,2)
            for x in (-1.257,0,1.257):m.box(x,2.686,.058,.103,1.303,.105,OAK,TIMBER)
            for y in (2.061,3.246):m.box(0,y,.066,2.784,.101,.132,'72452f',TIMBER)
            for sign in (-1,1):
                m.beam((sign*1.091,3.282,.053),(sign*.583,3.86,.053),.073,OAK,TIMBER)
                m.beam((sign*1.467,3.23,.19),(0,4.403,.19),.067,OAK,TIMBER,.103)
                m.box(sign*.541,3.655,.057,.078,.701,.088,OAK,TIMBER)
                m.box(sign*1.258,.877,.024,.136,1.734,.096,IVORY,PLASTER)
            m.box(0,3.911,.062,.074,1.043,.079,OAK,TIMBER)
            _railclock(m,0,3.683,.144,.306)
            trim._pinnacle(m,0,4.523,.065,.944)
    # Trailed ironwork, pendent lamps and pieced timber fascia. The rail edge
    # is free of columns so the passenger path stays clear of the luggage.
    for x in (-3.726,-2.535,-1.294,1.294,2.535,3.726):
        _pole(m,x,2.558,.005,1.754,JADE)
        for s in (-1,1):
            if abs(x+s*.592)>3.994:continue
            m.beam((x,1.307,2.558),(x+s*.542,1.738,2.558),.048,GREEN,IRONWORK)
            trim._hoop(m,x+s*.175,1.654,2.591,.077,.022,GREEN,METAL,12)
        m.beam((x,1.477,2.558),(x,1.833,1.654),.057,JADE,IRONWORK)
        m.beam((x,1.879,1.414),(x,1.736,2.845),.049,ELM,IRONWORK)
    m.box(0,1.771,2.568,8.046,.094,.085,ELM,METAL)
    m.box(0,1.739,2.841,8.142,.151,.124,GREEN,PAINTED)
    m.box(0,1.677,2.903,8.171,.047,.052,CHALK,ENAMEL)
    for j in range(57):
        x=-3.97+j*.142
        m.box(x,1.632,2.849,.103,.128 if j%2 else .191,.061,JADE,PAINTED)
    for j in range(16):
        x=-4.027+j*.504
        m.face([(x,1.804,2.876),(x+.507,1.804,2.876),(x+.507,1.971,1.389),(x,1.971,1.389)],
               GREEN if j%3 else VERDIGRIS,ROOF,Y)
        m.beam((x,1.819,2.881),(x,1.987,1.402),.027,FIR,METAL,.042)
    for x in (-3.117,-1.916,0,1.916,3.117):trim._gaslight(m,x,1.816,2.286,.827)
    # Nameplate. The runtime can typeset the station name in its UI font.
    m.box(0,2.029,2.733,1.792,.315,.057,IVORY,ENAMEL)
    m.box(0,2.029,2.769,1.73,.268,.039,FIR,PAINTED)
    for x in (-.819,.819):
        m.box(x,1.906,2.746,.059,.269,.049,FIR,METAL)
        goods._disk(m,x,2.031,2.791,.026,.019,BRASS,BRASSWORK,8)
    return m


def _bin(m,x,z,y,r,h):
    """Riveted granary bins with tapered delivery chutes on an iron stool."""
    for i in range(6):
        a=i*pi/3
        xa=x+.891*r*cos(a)
        za=z+.891*r*sin(a)
        m.box(xa,y+.607,za,.093,1.213,.092,SOOT,IRONWORK)
        m.box(xa,y+.075,za,.18,.15,.186,ASH,STONE)
        m.beam((xa,y+.213,za),(x+.891*r*cos(a+pi/3),y+1.075,z+.891*r*sin(a+pi/3)),.067,GREY,IRONWORK)
    m.cyl(x,y+.273,z,.176,.656,'816347',METAL,18,r*.879)
    m.cyl(x,y+.906,z,r,h,'b29b78',METAL,18)
    for j in range(5):
        a=y+.907+h*j*.247
        m.cyl(x,a,z,r+.028,.057,'645944',IRONWORK,18,caps=False)
    for j in range(9):
        a=j*TAU/9
        m.box(x+r*cos(a),y+.891+h*.5,z+r*sin(a),.04,h,.051,COPPERWIRE,METAL)
    m.cyl(x,y+.169,z,.162,.217,FIR,METAL,9)
    m.cyl(x,y+.859+h,z,r*1.112,.116,FIR,METAL,18)
    m.cyl(x,y+.965+h,z,r*1.093,.511,VERDIGRIS,ROOF,18,.136)
    m.cyl(x,y+1.464+h,z,.136,.314,IRON,IRONWORK,9)
    for i in range(6):
        angle=i*TAU/6
        m.beam((x+cos(angle)*r*1.093,y+.974+h,z+sin(angle)*r*1.093),
               (x+cos(angle)*.109,y+1.498+h,z+sin(angle)*.109),.025,GREEN,METAL)


def _elevator():
    m=Mesh('valley_elevator')
    # Planked elevator head house between older malt bins.
    w,d=2.756,3.176
    m.box(0,1.931,0,w,3.862,d,'97553b',MASONRY)
    m.box(0,.123,0,w+.131,.246,d+.141,SAND,STONE)
    m.box(0,3.805,0,w+.266,.204,d+.251,TAR,TIMBER)
    m.box(0,4.895,0,w+.152,2.145,d+.128,'9d7351',TIMBER)
    m.box(0,5.848,0,w+.31,.132,d+.261,BARK_BROWN,TIMBER)
    with m.at(rot=pi/2):
        _gable(m,d+.136,w+.141,5.944,.992,'785538','54483b',SHINGLE,.231,IVORY,TIMBER)
    for side in (-1,1):
        with m.at(0,0,side*d*.5,0 if side>0 else pi):
            for s in (-1,1):
                x=s*(w/2-.134)
                m.box(x,1.932,.073,.218,3.857,.184,'814331',MASONRY)
                trim._quoin(m,x,.145,.079,3.821,.189,.085,14)
                trim._sash(m,s*.579,2.867,.044,.471,.725,True,IVORY,1,1,1)
            with m.at(0,.037,0):
                trim._sliding_door(m,1.831,1.738,JADE)
            for j in range(17):
                x=(j-8)*.169
                m.box(x,4.909,.088,.039,1.949,.041,'7a4d34',TIMBER)
            for x in (-.764,0,.764):
                trim._sash(m,x,5.151,.104,.532,.754,x!=.764,IVORY,1,1,2)
                for j in range(3):m.box(x,4.161+j*.102,.102,.558,.067,.065,FIR,METAL)
            trim._porthole(m,0,6.397,.114,.227)
            m.box(0,5.929,.108,3.095,.127,.077,'4a3928',TIMBER)
            for s in (-1,1):
                m.beam((s*1.426,5.971,.155),(s*.408,6.637,.155),.053,IVORY,PAINTED)
        with m.at(side*(w*.5),0,0,side*pi/2):
            for z in (-1.194,1.194):
                trim._sash(m,z,5.318,.092,.458,.651,True,IVORY,1,1,2)
                trim._sash(m,z,2.833,.015,.469,.617,False,IVORY,1,1,1)
            m.box(0,5.362,.079,.649,.743,.123,FIR,IRONWORK)
        x=2.442*side
        _bin(m,x,-.045,0,.868,3.096)
        m.box(x*.84,4.891,-.045,1.858,.126,.774,ASH,IRONWORK)
        m.box(x*.791,5.151,-.045,1.501,.216,.31,'836148',TIMBER)
        for z in (-.391,.304):
            m.box(x*.873,5.349,z,1.546,.041,.039,SOOT,IRONWORK)
            for j in range(4):
                m.box((1.44+j*.473)*side,5.127,z,.044,.474,.049,SOOT,IRONWORK)
        for z in (.911,1.312):
            m.box(side*2.449,1.506,z,1.816,.086,.099,OAK,TIMBER)
        m.box(side*2.982,.822,1.061,.093,1.663,.123,ELM,PAINTED)
        goods._cable(m,(2.986*side,1.531,1.067),(1.329*side,2.426,1.064),.034,.021,TAR)
        m.face([(side*1.371,1.574,.657),(side*3.296,1.574,.657),(side*3.296,1.428,1.746),(side*1.371,1.428,1.746)],GREEN,ROOF,Y)
    # Roof monitor, lift rail and sack awning.
    m.box(0,6.912,0,.737,.484,2.132,GREEN,TIMBER)
    with m.at(rot=pi*.5):_gable(m,2.132,.734,7.15,.214,GREEN,VERDIGRIS,ROOF,.097,ELM,TIMBER)
    for side in (-1,1):
        for j in range(4):m.box(side*.384,6.918,-.77+.512*j,.031,.23,.392,BLUE_PANE,DARK_GLASS)
    for s in (-1,1):
        m.beam((s*.97,1.837,1.641),(s*.97,2.103,2.293),.069,FIR,METAL)
        m.beam((s*.97,2.319,1.653),(s*.97,2.07,2.543),.041,FIR,METAL)
    m.face([(-1.227,2.071,2.642),(1.227,2.071,2.642),(1.227,2.326,1.598),(-1.227,2.326,1.598)],VERDIGRIS,ROOF,Y)
    m.box(0,2.058,2.639,2.481,.084,.129,GREEN,METAL)
    m.box(0,2.227,2.313,.116,.144,1.384,SOOT,IRONWORK)
    trim._gaslight(m,0,2.212,2.865,.79)
    return m


def _hub():
    """Two-bay goods shed, steel roof ties and a line of grain hoists."""
    m=Mesh('valley_shed')
    w,d=8.119,3.971
    m.box(0,.072,0,w+.067,.144,d+.176,QUARRY,STONE)
    m.box(0,1.316,-1.945,w,2.631,.126,'925349',MASONRY)
    for s in (-1,1):
        with m.at(s*2.022,0,0,pi/2):
            _gable(m,d,4.029,2.662,.886,RED,'435356',SLATES,.079,'6a4a36',MASONRY)
        # Enclosed end bays, sliding cargo doors and iron side braces.
        with m.at(s*w/2,0,0,s*pi/2):
            m.box(0,1.361,0,d,2.62,.083,RED,MASONRY)
            for j in (-1,0,1):
                trim._sash(m,j*1.219,1.64,.083,.682,1.072,j!=1,SAND,2,2,1)
                m.box(j*1.219,.353,.077,.841,.087,.089,SAND,PLASTER)
            m.box(0,2.563,.091,d+.115,.102,.125,CHALK,PLASTER)
        for a in (0,pi):
            with m.at(s*2.022,0,(d*.5)*(1 if a==0 else -1),a):
                trim._porthole(m,0,2.996,.019,.202,False)
                for end in (-1,1):
                    m.beam((end*1.807,2.653,.097),(end*.476,3.346,.097),.083,OAK,TIMBER)
                    m.box(end*1.055,2.84,.096,.079,.421,.085,IVORY,TIMBER)
                m.box(0,2.603,.058,4.048,.183,.169,FIR,METAL)
                if a:
                    trim._sliding_door(m,2.446,1.835,FIR)
                else:
                    # The opening is real. Its contents have depth in grazing views.
                    m.box(0,2.241,-.046,3.891,.61,.176,'a45b3f',MASONRY)
                    for i in range(-4,5):
                        trim._panel(m,i*.38,2.258,.057,.341,.364,HONEY,WINDOW)
                        m.box(i*.38,2.258,.073,.021,.376,.025,FIR,METAL)
                    for sign in (-1,1):
                        m.box(sign*1.703,1.043,.055,.379,1.809,.109,JADE,PAINTED)
                        for h in (.234,.966,1.79):m.box(sign*1.703,h,.124,.39,.044,.047,FIR,METAL)
                        m.box(sign*1.703,1.042,.119,.039,1.817,.03,ASHWOOD,TIMBER)
                    trim._gaslight(m,0,1.889,.117,.855)
        # Raised weather strip on the ridgeline with glazed cheeks.
        m.box(s*2.022,3.498,0,.781,.416,3.03,GREEN,TIMBER)
        m.box(s*2.022,3.754,0,.978,.096,3.321,VERDIGRIS,ROOF)
        for end in (-1,1):
            for j in range(-3,4):
                m.box(s*2.022+.398*end,3.557,.423*j,.027,.209,.351,BLUE_PANE,DARK_GLASS)
        m.box(s*2.022,2.096,0,.137,.112,3.809,TAR,IRONWORK)
        m.box(s*2.022,1.943,-.934,.361,.21,.883,OAK,TIMBER)
        trim._gaslight(m,s*2.022,2.073,-.369,1.)
        for z in (-1.758,-.542,.531,1.574):
            for sign in (-1,1):
                m.beam((s*2.022,3.489,z),(s*2.022+sign*1.868,2.537,z),.068,OAK,TIMBER)
            m.box(s*2.022,2.53,z,3.95,.084,.079,'493d2b',TIMBER)
    for x in (-3.991,0,3.991):
        m.box(x,1.309,1.985,.266,2.618,.281,RED,MASONRY)
        for y in (.148,1.767,2.524):m.box(x,y,2.011,.337,.132,.305,IVORY,PLASTER)
        _drain(m,x,2.173,2.614)
    for j in range(21):
        z=-1.876+.184*j
        m.box(0,.155,z,w-.185,.018,.17,tint('906f4c',.9+.074*sin(j*3.7)),TIMBER)
    return m


def _scaffold(m,x,z,w,h,levels):
    count=max(2,round(w/1.447))
    with m.at(x,0,z):
        for j in range(count+1):
            xx=-w*.5+j*w/count
            for zz in (-.217,.217):
                m.cyl(xx,0,zz,.032,h,'7e542d',TIMBER,6,.027)
            for level in range(levels):
                y=.808+.841*level
                m.box(xx,y,-.008,.057,.046,.563,OAK,TIMBER)
                m.box(xx,y+.021,.219,.089,.083,.079,'baa37d',PLAIN)
                if j<count:
                    m.beam((xx,y-.748,.213),(xx+w/count,y+.011,.213),.043,ASHWOOD,TIMBER)
        for level in range(levels):
            y=.808+.841*level
            m.box(0,y+.407,.216,w+.111,.04,.04,BARK_BROWN,TIMBER)
            for end in (-1,1):m.box(-.073*end,y+.052,.111*end,w+.105,.049,.209,ASHWOOD,TIMBER)
        xx=w*.5-.453
        for s in (-1,1):m.beam((xx+.127*s,.019,.592),(xx+.127*s,h,.276),.036,WOOD,TIMBER)
        for j in range(1,round(h/.17)):
            y=j*.168
            m.box(xx,y,.596-.316*y/h,.291,.027,.037,ASHWOOD,TIMBER)


def _stake(m,x,z,y=.568):
    m.box(x,y*.5,z,.08,y,.086,OAK,TIMBER)
    m.box(x,y-.056,z,.091,.11,.096,IVORY,PAINTED)
    m.box(x,y-.146,z,.089,.064,.093,OX,PAINTED)


def _plot_border(m,w,d,open_to=1.226):
    """Survey stakes, a double plank rail and the gap where a cart can enter."""
    for s in (-1,1):
        for j in range(4):
            z=d*(-.5+j/3)
            _stake(m,s*w*.5,z)
        for y in (.182,.382):m.box(s*w*.5,y,0,.035,.067,d,ASHWOOD,TIMBER)
        _stake(m,s*open_to,d*.5)
        m.box(s*(w*.25+open_to*.5),.333,d*.5,w*.5-open_to,.092,.054,OAK,TIMBER)
        _stake(m,s*w*.184,-d*.5)
    m.box(0,.341,-d*.5,w,.073,.051,OAK,TIMBER)


def _plot(farm,work):
    m=Mesh('valley_' + ('building_' if work else 'vacant_') + ('farm' if farm else 'hub'))
    if farm:
        w,d=10.464,8.238
        m.box(0,.017,0,w,.044,d,'795c43',SOIL)
        _plot_border(m,w,d)
        if work:
            for centre in NAVES:_knee_wall(m,centre)
            for x,r,h,rise in NAVES:
                if x>0:continue
                for j in range(6 if not x else 3):
                    z=-GLASS_LENGTH*.5+j*GLASS_LENGTH/6
                    _roof_arc(m,(x,r,h,rise),z,JADE,j==0,.062)
                    for side in (-1,1):
                        if side==1 and x<0:continue
                        _pole(m,x+side*r,z,.22,h)
                for side in (-1,1):
                    m.box(x+side*r,h,-.625 if not x else -2.538,.106,.108,6.433 if not x else 2.59,GREEN,METAL)
            _scaffold(m,-3.332,-.425,2.927,2.194,2)
            _scaffold(m,0,2.979,4.159,3.144,3)
        else:
            # Thin frost on the cold frames. Local market gardening predates steam.
            for j in range(8):
                x=(j-3.5)*1.101+(.356 if j>=4 else -.356)
                for s in (-1,1):
                    z=1.841*s
                    m.box(x,.081,z,.927,.103,3.103,'5d4736',SOIL)
                    for edge in (-1,1):
                        m.box(x+.482*edge,.091,z,.042,.141,3.201,ASHWOOD,TIMBER)
                        m.box(x,.091,z+edge*1.567,.942,.141,.044,OAK,TIMBER)
                    if j in (0,1,2) and s==-1:
                        for t in (-1,1):
                            m.face([(x+.468*t,.174,z-1.542),(x+.468*t,.174,z+1.542),
                                    (x,.365,z+1.542),(x,.365,z-1.542)],BLUE_PANE,DARK_GLASS,Y)
                            for a in range(6):
                                zz=z-1.537+.615*a
                                m.beam((x+.482*t,.166,zz),(x,.379,zz),.034,IVORY,PAINTED)
                        m.box(x,.358,z,.047,.051,3.101,IVORY,PAINTED)
                    else:
                        for t in (-1,1):m.box(x+.211*t,.131,z,.232,.046,3.023,'86744b' if j%3 else '90844c',FIELD)
    else:
        w,d=8.278,4.36
        _plot_border(m,w,d)
        if work:
            m.box(0,.066,0,w,.131,4.19,ASH,STONE)
            m.box(0,.735,-1.939,8.02,1.466,.183,OX,MASONRY)
            for s in (-1,1):
                m.box(s*3.984,.712,0,.236,1.424,4.117,RED,MASONRY)
                for z in (-1.962,-1.012,.002,1.967):
                    m.box(3.982*s,1.306,z,.15,2.613,.154,OAK,TIMBER)
                for z in (-1.962,-1.012):
                    m.box(2.004*s,2.573,z,3.982,.132,.116,ELM,IRONWORK)
                    for t in (-1,1):
                        m.beam((s*2.004,3.539,z),(s*2.004+t*1.985,2.583,z),.112,JADE,IRONWORK)
                    m.box(0,1.326,z,.144,2.65,.137,OAK,TIMBER)
            _scaffold(m,-2.128,1.898,3.575,2.207,2)
        else:
            # Painted loading marks, bundles of axle-length sleepers.
            for j in range(-3,4):
                m.box(1.017*j,.014,.212,.039,.026,3.156,'c7ad7c',PLAIN)
            for end in (-1,1):
                m.box(0,.013,end*1.676,w-.448,.026,.044,'c5ab83',PLAIN)
    if work:
        for j in range(4):
            for s in (-1,0,1):
                m.box((3.397 if farm else 2.166)+sin(j*1.243)*.046,.233+j*.131,1.225+s*.162,2.259,.122,.149,tint(ASHWOOD,.82+.109*j),TIMBER)
        for i in range(8):
            m.box(3.312 if farm else 2.856,.23+i*.144,-.626,.186,.127,1.076,OX if i%3 else RED,MASONRY)
    return m


# The old road and rail crossings share a straight reach. Upstream the river
# turns around the mill hill; downstream it winds through the near meadows.
ROAD_Z = -3.848
WATER = -1.475


def _river(z):
    return (BRIDGE_X-9.926*ramp(-z,5.57,21.88)+12.61*ramp(z,6.77,24.987)
            +ramp(abs(z),23,48)*(4.23*sin(z*.176)+2.864*cos(z*.227)))


def _bank(x,z):
    width=3.02+(.59*sin(z*.477)+.275*cos(z*.831))*ramp(abs(z),6.5,22.41)
    return abs(x-_river(z))-width


def _height(x,z):
    # Broad benches on the eastern slope, a steeper shoulder in the north.
    radius=hypot(x*.927,z)
    flank=(3.31+3.863*sin(x*.136+z*.121)+1.48*cos(z*.336-x*.189))
    hills=(3.941+abs(flank))*ramp(radius,34,55)
    hills+=2.911*hill(x,z,34,-29,17)+2.036*hill(x,z,-28,25,16)
    ridge=(1.117*ramp(-z,17.899,19.163)+1.526*ramp(-z,26.238,27.848)
           +.97*ramp(-z,32.777,34.165))*ramp(x,-15,-5)
    ridge+=ramp(z,17.087,18.919)*1.211+ramp(z,24.841,26.168)*1.018
    wind=2.321*hill(x,z,WIND[0],WIND[2],7.839)*ramp(x,-.86,-3.373)
    y=(hills+ridge)*ramp(abs(z-RAIL_Z),2.363,9.35)+wind
    cut=_bank(x,z)
    edge=ramp(abs(z),5.31,9.726)
    return -2.436+(2.436+y)*ramp(cut,-.09-.622*edge,.469+1.028*edge)


_LEFT = [-86,-80,-74,-68,-62,-57,-53,-49,-46,-43,-41,-39,-37,-35,-34]
GRID = _LEFT+[-.5*j for j in range(66,-67,-1)]+[-x for x in reversed(_LEFT)]
_sample = lru_cache(None)(_height)


def _ground(x,z):
    """Interpolate the exact terrain triangle beneath a crop, tree or fence."""
    i,j=bisect_right(GRID,x),bisect_right(GRID,z)
    a,b=GRID[i-1],GRID[i]
    c,d=GRID[j-1],GRID[j]
    u,v=(x-a)/(b-a),(z-c)/(d-c)
    p,q,r,s=_sample(a,c),_sample(b,c),_sample(b,d),_sample(a,d)
    if abs(p-r)<abs(s-q):
        if v>u:return p*(1-v)+s*(v-u)+r*u
        return p*(1-u)+q*(u-v)+r*v
    if u+v<=1:return p*(1-u-v)+q*u+s*v
    return r*(u+v-1)+s*(1-u)+q*(1-v)


def _terrain(m):
    """Triangular heightfield with finer spacing at waterwheel and walls."""
    ax=GRID
    # These surveyed heights are also used when bedding the fields and roads.
    rng=random.Random(51313)
    def row(z):
        return [(x,_sample(x,z),z) for x in ax]
    last=row(ax[0])
    for z in ax[1:]:
        here=row(z)
        for j in range(1,len(ax)):
            a,b,c,d=last[j-1],last[j],here[j],here[j-1]
            x,z0=(a[0]+c[0])*.5,(a[2]+c[2])*.5
            y=(a[1]+b[1]+c[1]+d[1])*.25
            slope=max(abs(a[1]-c[1]),abs(b[1]-d[1]))/(b[0]-a[0])
            if y<-.649:c0,k='6f6753',SOIL
            elif slope>.803:c0,k='817768',ROCK
            elif slope>.422:c0,k='786d54',SOIL
            else:
                hue=.52+.16*sin(.433*x-.34*z0)+.184*cos(.567*z0+.19*x)
                c0,k=blend('74744a','93945f',hue),GRASS
            color=tint(c0,rng.uniform(.936,1.056))
            if abs(a[1]-c[1])<abs(d[1]-b[1]):
                m.face([a,d,c],color,k,Y)
                m.face([a,c,b],color,k,Y)
            else:
                m.face([a,d,b],color,k,Y)
                m.face([b,d,c],color,k,Y)
        last=here


def _viaduct(m,rail):
    """Three elliptical vaults with actual open soffits, ashlar cutwaters and piers."""
    span=2.918 if rail else 2.807
    thick=1.115 if rail else 1.219
    h=.104 if rail else .049
    spring=-1.347
    r=span*.436
    rise=.965
    q=13
    for j in (-1,0,1):
        with m.at(j*span):
            def arc(i,z,off=0):
                a=pi*i/q
                return ((r+off)*cos(a),spring+(rise+off)*sin(a),z)
            for i in range(q):
                a=(i+.5)*pi/q
                m.face([arc(i,-thick),arc(i+1,-thick),arc(i+1,thick),arc(i,thick)],
                       '625c4f',STONE,(-cos(a),-sin(a),0))
                for s in (-1,1):
                    z=s*thick
                    u,v=arc(i,z),arc(i+1,z)
                    m.face([u,v,(v[0],h,z),(u[0],h,z)],'866d5a' if rail else ASH,MASONRY if rail else STONE,(0,0,s))
                    depth=.235 if i==6 else .168
                    width=.224 if i==6 else .165
                    zz=z+s*depth*.5
                    pts=[arc(i+.023,zz),arc(i+.977,zz),arc(i+.977,zz,width),arc(i+.023,zz,width)]
                    m.face(pts,'b09e83' if rail else SAND,PLASTER,(0,0,s))
                    m.face([pts[0],pts[1],arc(i+1,z),arc(i,z)],QUARRY,PLASTER,(-cos(a),-sin(a),0))
                    m.face([pts[2],pts[3],arc(i,z,width),arc(i+1,z,width)],SAND,PLASTER,(cos(a),sin(a),0))
    for j in range(4):
        x=(j-1.5)*span
        m.box(x,h-1.206,0,span-2*r,2.419,thick*2+.012,'7d7466',STONE)
        for s in (-1,1):
            m.box(x,h-.792,thick*s,.274,1.743,.294,'8e8068',STONE)
            m.box(x,-1.342,thick*s,.416,.201,.419,SAND,PLASTER)
            m.box(x,h-.081,thick*s,.433,.154,.491,ASH,PLASTER)
    for s in (-1,1):
        m.box(s*span*1.572,-1.049,0,.69,2.171,thick*2,'756c5a',STONE)
        m.box(0,h-.05,s*thick,span*3+.942,.182,.192,IVORY,PLASTER)
        if rail:
            for j in range(19):
                x=(j-9)*.514
                m.box(x,h+.216,thick*s,.038,.451,.043,FIR,IRONWORK)
            for y in (.147,.407):m.box(0,h+y,s*thick,9.328,.039,.059,JADE,IRONWORK)
        else:
            m.box(0,h+.143,thick*s,9.239,.311,.259,STONEWALL,STONE)
            m.box(0,h+.315,thick*s,9.267,.069,.322,SAND,PLASTER)
            for j in (-1.5,-.5,.5,1.5):
                m.box(j*span,h+.257,thick*s,.325,.484,.348,ASH,STONE)
                m.box(j*span,h+.492,thick*s,.38,.089,.401,IVORY,PLASTER)
    m.box(0,h-.088,0,span*3+.824,.175,thick*2,QUARRY,STONE)


def _path(m,points,width,kind=GRAVEL,color='947f63',level=.054,tracks=False):
    """Soft shoulder, compacted middle, occasional paired wheel ruts."""
    pts=[]
    for a,b in zip(points,points[1:]):
        count=max(1,round(math.dist(a,b)/.612))
        for j in range(count):
            pts.append((a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count))
    pts.append(points[-1])
    edges=(-.55,-.401,-.29,-.221,.221,.29,.401,.55) if tracks else (-.55,-.417,.417,.55)
    hues=(.716,.94,.755,1,.755,.94,.716) if tracks else (.741,1,.741)
    rows=[]
    for j,(x,z) in enumerate(pts):
        a=pts[max(j-1,0)]
        b=pts[min(len(pts)-1,j+1)]
        norm=unit((b[1]-a[1],0,a[0]-b[0]))
        row=[]
        for t in edges:
            dx=t*width*(1+.04*sin(j*1.29)+.023*cos(j*2.581))
            px=x+dx*norm[0]
            pz=z+dx*norm[2]
            y=_ground(px,pz)+level-.075*max(0,abs(t)-.35)
            row.append((px,y,pz))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for i,c in enumerate(hues):
            m.face([a[i],a[i+1],b[i+1],b[i]],tint(color,c),kind,Y)


def _transport(p):
    m=p.m
    with m.at(BRIDGE_X,0,RAIL_Z):_viaduct(m,True)
    with m.at(BRIDGE_X,0,ROAD_Z):_viaduct(m,False)
    m.box(0,-.045,RAIL_Z,130,.333,2.03,'635a49',GRAVEL)
    p.track(-65,65,RAIL_Z,.13)
    # Station and adjoining goods platform. Raised edge above the ballast.
    m.box(8.628,.048,1.494,26.586,.503,6.009,'7f7060',STONE)
    m.box(8.628,.243,1.496,26.61,.114,6.016,'a09078',TARMAC)
    m.box(8.628,.278,4.512,26.65,.076,.189,SAND,PLASTER)
    m.box(8.628,.302,4.307,26.63,.009,.047,'ded0ad',ENAMEL)
    for j in range(36):m.box(-4.423+j*.734,.317,4.518,.018,.008,.177,TAR,PLAIN)
    for x in (-2.716,.541,4.898,11.532,17.485):
        for j in range(3):m.box(x,.248-.088*j,-1.585-.225*j,1.834,.101,.246,STONEWALL,STONE)
    # One long covered rail journey and the day road on its own stone bridge.
    m.box(1.394,.005,ROAD_Z,55.6,.111,2.218,'99856d',TARMAC)
    for s in (-1,1):
        m.box(1.394,.046,ROAD_Z+s*1.086,55.62,.097,.146,'b3a284',PLASTER)
        for x in (-19.024,-9.49):p.lamp(x,ROAD_Z+s*1.036,.086)
    for x,z in [(-23.182,-2.909),(-5.165,-4.808),(-.839,-2.944),(2.899,-4.789),
                (6.174,-4.774),(11.525,-2.942),(16.731,-4.749),(21.998,-2.899),(26.717,-4.749)]:
        p.lamp(x,z,.062)
    p.put('signal_go',-6.435,.002,6.781)
    p.put('signal_stop',22.486,.004,3.826,pi)
    p.put('water_tower',24.712,.013,1.013,-.046,.851)
    p.put('water_column',-5.782,0,3.518,pi,.86)
    for a,b in [(-40,-20),(24,40)]:
        for j in range(4):
            x=a+(b-a)*j/3
            z=7.049
            m.cyl(x,0,z,.078,3.421,OAK,TIMBER,7,.046)
            m.box(x,3.031,z,.095,.094,1.119,OAK,TIMBER)
            for side in (-1,1):
                zz=z+.43*side
                m.cyl(x,3.069,zz,.049,.108,IVORY,ENAMEL,7)
                if j:goods._cable(m,(x-(b-a)/3,3.166,zz),(x,3.166,zz),.194,.016,SOOT,7,IRONWORK)
    _path(m,[(-26.129,ROAD_Z),(-30.16,-4.193),(-34.89,-6.45),(-40.82,-6.746)],1.952,tracks=True)
    _path(m,[(29.125,ROAD_Z),(31.418,-4.61),(35.038,-7.792),(42.679,-10.648)],1.873,tracks=True)
    _path(m,[(4.464,-2.263),(4.464,-7.228)],2.084,TARMAC,level=.045)
    _path(m,[(20.997,-4.661),(21.33,-9.136),(20.618,-13.742),(21.887,-22.24)],1.789,tracks=True)
    _path(m,[(-6.126,-4.601),(-6.542,-7.159),(-8.331,-9.29),(-8.106,-12.571)],1.368,tracks=True,level=.077)
    _path(m,[(-4.872,-3.188),(-4.981,1.758),(-5.642,3.027)],1.354,level=.05)


def _stokehouse():
    """Municipal hot-water plant serving the stockyard and the new cold frames."""
    m=Mesh('valley_stokehouse')
    w,d=3.618,3.406
    m.box(0,1.143,0,w,2.286,d,RED,MASONRY)
    m.box(0,.153,0,w+.151,.306,d+.162,ASH,STONE)
    m.box(0,2.182,0,w+.092,.179,d+.118,OX,MASONRY)
    with m.at(rot=pi/2):
        _gable(m,d,w,2.268,1.069,RED,GREY,SLATES,.177,OAK,MASONRY)
    for side in (-1,1):
        with m.at(0,0,side*d*.5,0 if side==1 else pi):
            trim._sliding_door(m,1.227,1.509,GREEN)
            for sign in (-1,1):
                trim._sash(m,sign*1.195,1.173,.019,.416,1.148,sign==1,IVORY,1,2,1)
                _drain(m,sign*1.683,.078,2.201)
                trim._quoin(m,sign*1.691,.056,.233,2.195,.139,.114,11)
                m.beam((sign*1.544,2.319,.186),(0,3.363,.186),.061,IVORY,TIMBER,.116)
            trim._porthole(m,0,2.686,.052,.251,True)
            trim._gaslight(m,0,1.964,.296,.701)
            m.box(0,1.968,.197,.044,.042,.397,IRON,METAL)
        with m.at(side*w*.5,0,0,side*pi/2):
            for x in (-1.078,0,1.078):trim._sash(m,x,1.402,.033,.604,.878,True,IVORY,2,2,1)
    x,z=.73,-.531
    m.lathe(x,2.51,z,[(0,.401),(1.101,.348),(3.21,.255),
                      (3.33,.313),(3.455,.351),(3.514,.282)],'a45438',MASONRY,18)
    for h,r in ((3.787,.364),(4.427,.338),(5.118,.309),(5.741,.294)):
        m.cyl(x,h,z,r,.064,IRON,IRONWORK,18,caps=False)
    m.cyl(x,5.883,z,.387,.122,TAR,METAL,18)
    m.cyl(x,6.003,z,.272,.017,'101511',PLAIN,18)
    # Externally lagged copper accumulator with level indicator and gauge.
    goods._profile(m,-1.245,.028,2.339,[(0,.391),(.128,.444),(.194,.481),(1.646,.481),
                  (1.773,.406),(1.852,.291),(1.894,.115)],'8f7558',METAL,18)
    for h in (.344,.964,1.676):m.cyl(-1.245,h,2.339,.492,.067,FIR,IRONWORK,18,caps=False)
    m.box(-1.244,.941,2.823,.059,1.104,.026,IVORY,ENAMEL)
    m.box(-1.244,1.109,2.84,.047,.609,.016,OX,PAINTED)
    trim._pipe(m,[(-1.246,1.923,2.339),(-1.246,2.256,2.339),(-1.246,2.256,1.375)],.082,COPPERWIRE,BRASSWORK,9,1.695,True)
    goods._disk(m,-1.247,1.701,2.767,.112,.101,FIR,IRONWORK)
    goods._disk(m,-1.247,1.701,2.867,.096,.021,IVORY,ENAMEL)
    trim._stroke(m,(-1.247,1.701),(-1.182,1.744),2.892,.013,PITCH,IRONWORK)
    return m


def _steam_heat(p):
    x,y,z=FARM
    m=p.m
    m.box(4.478,.187,-12.221,11.019,.669,8.973,QUARRY,STONE)
    m.box(4.478,.524,-12.221,11.094,.156,9.037,'a69373',PLASTER)
    for j in range(6):
        zz=-7.685+j*.232
        h=.581-j*.104
        m.box(x,h-.071,zz,2.136,.146,.265,STONEWALL,STONE)
        for s in (-1,1):
            m.box(x+1.084*s,h*.5+.007,zz,.153,h+.136,.248,ASH,STONE)
        if j in (0,5):
            for s in (-1,1):m.cyl(x+s*1.081,h+.059,zz,.025,.447,FIR,IRONWORK,7)
    for s in (-1,1):
        m.beam((x+1.082*s,1.104,-7.676),(x+1.082*s,.572,-6.463),.048,GREEN,IRONWORK)
        p.lamp(x+1.406*s,-7.916,.601)
        p.lamp(x+5.215*s,-16.528,.597)
    # An always-present boiler and service court. The capped taps coincide with
    # the inner pipe elbows on completion, with no smoke on a vacant building lot.
    p.put('valley_stokehouse',12.634,.059,-13.122)
    p.steam.append([13.364,6.085,-13.653,.319,.46])
    m.box(12.627,-.084,-12.557,4.952,.286,5.96,'706452',GRAVEL)
    for dz in (-2.738,-2.333):
        xx=x+5.068
        zz=z+dz
        trim._pipe(m,[(xx,.734,zz),(xx,.974,zz),(10.456,.974,zz),
                      (10.456,.489,zz),(11.164,.489,zz)],.073,COPPERWIRE,BRASSWORK,9,1.43,True)
        m.cyl(xx,.729,zz,.092,.083,IRON,IRONWORK,9)
        m.cyl(10.196,.02,zz,.041,.912,FIR,IRONWORK,7)
    p.lamp(14.851,-9.937,.06)
    for i in range(3):p.put('harbor_cask',13.258+i*.546,.059,-10.938)
    p.put('harbor_crate',14.216,.059,-10.283,.093,.813)
    p.put('harbor_crate',13.628,.059,-10.287,-.027,.895)
    p.put('harbor_dray',11.151,.032,-8.777,pi*.914,.869)
    _path(m,[(12.416,-4.847),(12.456,-7.603),(12.806,-10.574)],1.64,level=.046)


def _works(p):
    """Visible group names match the UI project ids, including the two work sites."""
    p.put('valley_vacant_farm',*FARM,group='lot_farm')
    p.put('valley_building_farm',*FARM,group='work_farm')
    p.put('valley_hothouse',*FARM,group='done_farm')
    p.put('valley_glass',*FARM,group='done_farm')
    p.put('valley_vacant_hub',*HUB,group='lot_hub')
    p.put('valley_building_hub',*HUB,group='work_hub')
    p.put('valley_shed',*HUB,group='done_hub')
    p.put('valley_halt',*STATION)
    p.put('valley_elevator',*GRAIN)
    p.spot('farm',FARM[0],2.838,FARM[2])
    p.spot('hub',HUB[0],2.863,HUB[2])
    p.spot('grain',GRAIN[0],6.212,GRAIN[2])
    # Low timber fences, waiting stock and partially loaded baggage.
    for x in (-3.796,-2.338,1.065,2.473):
        p.put('harbor_bench',x,.3,3.038,0,.809)
    for x in (-3.115,1.765,3.149):p.put('harbor_cases',x,.3,3.039,.042,.763)
    p.put('harbor_pillarbox',3.687,.3,2.618,pi*.395)
    p.put('harbor_bench',-1.769,.3,-1.193,pi,.782)
    for s in (-1,1):
        p.steam.append([STATION[0]+s*3.166,4.421,.83,.153,.419])
    for x in (-3.117,-1.916,0,1.916,3.117):
        p.lights.append([STATION[0]+x,1.848,3.314,1.749,.762])
    p.lights.append([17.274,2.26,4.008,2.141,.79])
    # Cargo moves into the shed when its floor becomes available.
    rng=random.Random(7169)
    for s in (-1,1):
        x=HUB[0]+s*2.022
        for j in range(3):
            for i in range(3):
                xx=x+(i-1)*.849
                zz=-.227+j*.766
                name='harbor_grain' if (j+s)%3 else 'harbor_crate'
                p.put(name,xx,.465,zz,rng.uniform(-.053,.053),.954,'done_hub')
                if j==0 or (j==1 and i==0):
                    p.put(name,xx,.988,zz,rng.uniform(-.061,.061),.952,'done_hub')
        for j in range(3):
            p.put('harbor_cask',x+.684,.465,1.903+j*.469,0,.854,'done_hub')
        p.put('harbor_dray',x-.526,.465,2.258,-pi/2,.787,'done_hub')
        p.put('harbor_grain',x-.526,.793,2.17,-pi/2,.619,'done_hub')
    for x,z,a,n in [(5.272,.045,-.048,2),(6.181,.075,.065,2),(7.091,.048,-.022,1),
                     (5.268,.881,.019,1),(6.209,.893,-.005,1),(5.316,1.74,.036,1),
                     (10.949,.199,-.085,2),(11.781,.162,.011,1),(11.817,1.016,.033,2)]:
        for j in range(n):p.put('harbor_grain',x,.3+.524*j,z,a,.949,'lot_hub')
    p.put('harbor_dray',10.311,.301,1.94,pi-.053,.883,'lot_hub')
    p.put('harbor_grain',10.413,.673,1.934,pi-.053,.725,'lot_hub')
    p.put('harbor_dray',8.671,.435,1.726,-pi/2,.83,'work_hub')
    p.put('harbor_crate',8.593,.434,.083,-.061,.786,'work_hub')
    p.put('harbor_cask',8.767,.434,-.473,0,.891,'work_hub')
    for i in range(3):p.put('harbor_cask',7.117+i*.518,.642,-15.286,0,.857,'work_farm')
    p.put('harbor_dray',7.413,.642,-9.301,-.115,.861,'work_farm')
    for x,z in [(4.295,-9.641),(4.298,-10.185)]:p.put('harbor_cask',x,.64,z,0,.887,'lot_farm')
    for x in (3.894,13.156,21.485):
        p.lamp(x,-1.149,.301)
        p.lamp(x,3.573 if x<20 else 2.176,.301)
    for x,z,turn in [(14.286,3.333,.021),(15.174,3.346,.065),(15.981,3.337,-.082),
                     (14.371,2.631,.045),(15.207,2.61,-.022),(18.572,3.314,.031),(19.434,3.295,.073)]:
        p.put('harbor_grain',x,.301,z,turn,.918)
    for x in (18.946,19.606,20.296):
        p.put('harbor_crate',x,.301,2.557,rng.uniform(-.079,.049))
        if x<20:p.put('harbor_crate',x,.851,2.557,rng.uniform(-.067,.064))
    p.put('harbor_grain',14.74,.808,2.992,.016,.84)
    p.put('harbor_dray',20.639,.3,3.312,0,.871)


def _mills(p):
    m=p.m
    p.put('valley_mill',*MILL)
    p.put('valley_tower',*WIND,WIND_YAW)
    p.props['rotors']=[
        ['valley_sails',WIND[0]+sin(WIND_YAW)*2.407,WIND[1]+5.332,
         WIND[2]+cos(WIND_YAW)*2.407,WIND_YAW,1,-.449],
        ['valley_waterwheel',MILL[0]-3.279,MILL[1]+.198,MILL[2],-pi/2,1,-.716],
    ]
    p.steam.append([MILL[0]+1.868,MILL[1]+5.549,MILL[2]-.31,.186,.51])
    # Head race. A low retaining wall shapes the bank at the wheel.
    m.box(-10.854,-1.093,.068,.716,2.234,6.381,'736f63',STONE)
    m.box(-11.138,.019,.068,.219,.123,6.409,'a6967e',PLASTER)
    m.box(-8.043,-.216,.218,5.883,.471,5.857,'8b7f68',GRAVEL)
    m.box(-12.788,-.634,.092,.397,1.618,.591,ASH,STONE)
    m.box(-12.786,.179,.089,.391,.111,.449,OAK,TIMBER)
    m.rod((-12.764,.226,.092),(-12.948,.226,.092),.188,TAR,IRONWORK,11)
    m.box(-12.276,-.931,-2.333,2.172,.853,.237,ASH,STONE)
    for x in (-11.312,-12.176,-13.042):
        m.box(x,-.347,-2.332,.126,1.302,.161,WOOD,TIMBER)
        m.box(x,.294,-2.329,.148,.089,.176,IRON,IRONWORK)
    m.box(-12.178,.102,-2.332,1.912,.106,.156,OAK,TIMBER)
    for j in range(6):m.box(-12.179,-.127-j*.138,-2.337,1.816,.103,.042,OAK,TIMBER)
    m.cyl(WIND[0],2.109,WIND[2],2.144,.263,STONEWALL,STONE,32)
    for x,z,a,sc in [(-9.924,2.679,-.037,.734),(-10.506,2.748,1.548,.657),
                     (-7.391,2.668,.024,.681),(-6.778,2.702,-.083,.623),
                     (-6.559,-2.321,.061,.736),(-7.264,-2.318,-.038,.741)]:
        p.put('harbor_grain',x,.023,z,a,sc)
    p.put('harbor_dray',-8.639,.013,3.311,-.142,.838)
    p.put('harbor_grain',-8.734,.364,3.29,-.142,.674)
    p.put('harbor_cask',-6.736,.017,3.891,0,.824)
    p.put('harbor_crate',-4.909,2.318,-13.24,.193,.786)
    p.put('harbor_grain',-5.507,2.319,-12.29,-.316,.897)
    p.lamp(-10.982,3.193,.051)
    p.lamp(-5.446,2.031,.009)


# Agricultural details. These local patches are instanced along the headlands,
# never spread across tracks, water, buildings or the adjacent field boundary.
CROPS=(
    ('wheat','765837','c09b50','d7b560',.412,.223),
    ('fodder','654832','71804a','a59745',.39,.179),
    ('tilled','63432d','7b593b','886342',.331,.067),
    ('oats','876239','ae854a','c3a663',.353,.152),
    ('roots','635039','50643b','627d41',.431,.128),
)


def _corn(i):
    name,_,c0,c1,_,rise=CROPS[i]
    m=Mesh('valley_'+name)
    rng=random.Random(1683+i)
    for j in range(10 if i in (0,3) else 4):
        x=rng.uniform(-.132,.132)
        z=(j%5-2)*.107+rng.uniform(-.043,.043)
        height=rng.uniform(.768,1.271)*rise
        root=(x,-.032,z)
        tip=(x+rng.uniform(-.104,.013),height,z+rng.uniform(-.035,.052))
        if i in (0,3):
            # Two-sided, bent standing ears with a pale ripe tip.
            d=(.026,0,.022)
            bulge=add(mix(root,tip,.788),(-.021,.026,0))
            end=add(tip,(-.041,.093,.009))
            for a in (1,-1):
                m.face([sub(root,d),add(root,d),tip],c0,FIELD,(0,0,a),(.59,.634,1.01))
                m.face([sub(bulge,scale(d,.846)),add(bulge,scale(d,.846)),
                        add(end,scale(d,.389)),sub(end,scale(d,.389))],
                        tint(c1,rng.uniform(1.04,1.284)),FIELD,(0,0,a),(.79,.85,1.17,1.19))
            m.face([root,add(tip,(-.018,-.02,.068)),add(tip,(.068,-.031,-.051))],c0,FIELD,Y)
        else:
            for s in (-1,1):
                mid=add(mix(root,tip,.549),(.076*s,.051,0))
                m.face([root,add(mid,(.021,0,.066)),add(tip,(.126*s,.008,.042)),
                        add(mid,(-.01,0,-.079))],c1 if j%2 else c0,FIELD,Y,(.38,.749,1.103,.826))
    # A tuft catches diffuse skylight as a group. Biasing the individual card
    # normals upwards avoids black front-facing strips at low solar elevation.
    for j in range(0,len(m.n),3):
        n=unit(add(scale(m.n[j:j+3],max(.437,.155-m.n[j+1])),Y))
        for k in range(3):m.n[j+k]=n[k]
    return m


def _rick():
    """Bound sheaf stack capped with a shaggy straw cone and tied around a pole."""
    m=Mesh('valley_rick')
    rng=random.Random(26831)
    m.cyl(0,0,0,.037,1.704,WOOD,TIMBER,6,.029)
    rows=[]
    for h,r in ((0,.516),(.126,.583),(.654,.712),(.724,.69),(.794,.817),
                (.897,.748),(1.165,.57),(1.471,.219),(1.617,.064)):
        ring=[]
        for j in range(17):
            a=TAU*j/17
            radius=r*rng.uniform(.949,1.053)
            ring.append((radius*cos(a),h+rng.uniform(-.023,.023),radius*.863*sin(a)))
        rows.append(ring)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        c=['866031','a57d44','98713e','906131','b38c49','c99d52','c2964f','d2b061'][i]
        goods._loft(m,[a,b],c,FIELD,False)
    for y,r in ((.284,.632),(.653,.72),(.847,.798)):
        points=[(r*cos(a*TAU/17),y+.018*sin(a*1.3),r*.863*sin(a*TAU/17)) for a in range(18)]
        goods._tube(m,points,.017,'85673b',PLAIN,4)
    for j in range(17):
        a,b=rows[4][j-1],rows[4][j]
        v=mix(a,b,.57)
        m.face([a,b,add(v,(.022,-.116,.037))],RYE,FIELD,v)
    return m


def _fence_row(m,a,b,end_gate=False):
    ax,az=a
    bx,bz=b
    count=max(2,round(hypot(ax-bx,az-bz)/1.257))
    previous=None
    for j in range(count+1):
        f=j/count
        x,z=ax+(bx-ax)*f,az+(bz-az)*f
        h=_ground(x,z)
        base=(x,h,z)
        m.box(x,h+.239,z,.068,.532,.077,WOOD,TIMBER)
        m.box(x,h+.495,z,.076,.034,.084,ASHWOOD,TIMBER)
        if previous is not None:
            for y in (.173,.38):
                m.beam(add(base,(0,y,0)),add(previous,(0,y,0)),.047,OAK,TIMBER,.056)
            if j==count and end_gate:
                m.beam(add(base,(0,.157,0)),add(previous,(0,.4,0)),.049,OAK,TIMBER)
                m.beam(add(base,(0,.408,0)),add(previous,(0,.157,0)),.049,ASHWOOD,TIMBER)
        previous=base


def _wall(m,a,b,h=.331,w=.245):
    """Raised field edge in local rubble with irregular limestone tops."""
    ax,az=a
    bx,bz=b
    count=max(2,round(hypot(ax-bx,az-bz)/.733))
    for i in range(count):
        def point(t):
            x,z=ax+(bx-ax)*t/count,az+(bz-az)*t/count
            return x,_ground(x,z),z
        u,v=point(i),point(i+1)
        m.beam(add(u,(0,h*.424,0)),add(v,(0,h*.424,0)),w,STONEWALL,STONE,h*1.103)
        y=h+.02+.018*sin(i*1.6)
        m.beam(add(u,(0,y,0)),add(v,(0,y,0)),w*1.134,tint(SAND,1-.056*(i%3)),PLASTER,.078)


def _cornfield(p,corners,index,turn=0,near=True):
    # Bilinear patches put converging rows into tapered fields. Curvature in
    # the interior fades to zero at both ends of a row, as from a real plough.
    m=p.m
    a,b,c,d=corners[turn:]+corners[:turn]
    tag,earth,leaf,tip,width,h=CROPS[index]
    count=max(4,round((math.dist(a,b)+math.dist(c,d))*.5/width))
    runs=max(3,round((math.dist(a,d)+math.dist(b,c))*.5/(.617 if near else 1.029)))
    rng=random.Random(round(a[0]*1000+a[1]*527+index*3))
    def coord(t,u,dy=0):
        x=(1-t)*(a[0]+(d[0]-a[0])*u)+t*(b[0]+(c[0]-b[0])*u)
        z=(1-t)*(a[1]+(d[1]-a[1])*u)+t*(b[1]+(c[1]-b[1])*u)
        oc=sin(t*pi)*sin(u*pi)
        x+=oc*.313*sin(u*4.928+z*.042)
        z+=oc*.258*cos(t*3.873+z*.198)
        return (x,_ground(x,z)+dy,z)
    # Sculpted shoulders and a dark soil trench between every pair of rows.
    for i in range(count):
        col=tint(leaf,rng.uniform(.79,1.097))
        amplitude=rng.uniform(.848,1.062)*h
        prev=None
        for j in range(runs+1):
            u=j/runs
            hp=amplitude*(.79+.16*cos((j+1)*.583+i*1.77))*(.43 if j in (0,runs) else 1.)
            row=[coord((i+t)/count,u,dy) for t,dy in
                 ((0,.019),(.166,.024),(.318,.024+hp*.73),(.669,.024+hp),(.892,.025),(1,.019))]
            if prev:
                for k,c0 in enumerate((earth,col,tip,col,earth)):
                    surface=SOIL if k in (0,4) or index==2 else FIELD
                    shades=(.54,.86,1,.73) if k in (1,3) else (.897,1,1,.907)
                    m.face([prev[k],prev[k+1],row[k+1],row[k]],c0,surface,Y,shades)
                if near and index!=2 and rng.random()>.047:
                    u0=(j-.5+rng.uniform(-.129,.117))/runs
                    x,y,z=coord((i+.494)/count,u0,.016+.615*hp)
                    u1=coord((i+.494)/count,min(1,u0+.082))
                    angle=atan2(u1[0]-x,u1[2]-z)+rng.uniform(-.39,.39)
                    p.put('valley_'+tag,x,y,z,angle,rng.uniform(.812,1.168))
            prev=row


def _fields(p):
    m=p.m
    # Four tenancies above the railway. A second flight of contour beds sits
    # behind the windmill. Angles and crop colours change across the valley.
    fields=[
      (4,0,True,[(-7.933,7.718),(-.282,7.913),(.733,15.248),(-3.406,14.329)]),
      (0,1,True,[(.495,7.944),(9.04,7.736),(10.596,15.883),(1.545,15.557)]),
      (2,0,True,[(10.148,7.682),(19.013,8.116),(18.933,14.453),(11.629,15.991)]),
      (1,0,True,[(-28.879,8.465),(-20.692,7.898),(-19.048,14.417),(-28.016,16.478)]),
      (0,1,True,[(-19.818,7.876),(-18.383,7.798),(-14.436,14.939),(-17.911,14.183)]),
      (3,0,True,[(-26.552,.654),(-19.167,-.627),(-18.818,3.823),(-26.344,4.061)]),
      (0,0,True,[(-8.781,-25.371),(.603,-25.773),(-.365,-19.912),(-7.796,-20.123)]),
      (4,1,True,[(1.684,-25.761),(9.889,-25.395),(11.921,-19.476),(.615,-19.884)]),
      (3,0,True,[(10.975,-25.486),(19.419,-24.129),(19.637,-20.084),(12.888,-19.361)]),
      (2,0,False,[(-16.843,-27.041),(-12.002,-26.322),(-13.515,-19.491),(-17.614,-19.742)]),
      (1,1,False,[(23.293,-23.638),(30.879,-23.717),(32.132,-19.882),(22.666,-20.376)]),
      (0,0,True,[(27.126,-16.827),(33.107,-16.353),(31.418,-9.281),(27.993,-10.592)]),
      (1,0,True,[(28.728,8.060),(35.207,8.284),(34.604,15.869),(29.147,15.697)]),
      (3,1,False,[(4.382,19.412),(12.882,20.222),(11.207,24.635),(4.396,23.761)]),
      (1,0,False,[(14.253,19.749),(22.456,19.512),(25.097,23.849),(14.487,24.413)]),
      (4,0,False,[(-24.462,19.378),(-12.967,20.073),(-12.419,23.917),(-21.489,24.368)]),
      (3,0,False,[(-14.116,-32.485),(-3.276,-32.071),(-3.863,-28.155),(-13.719,-28.566)]),
      (2,1,False,[(-2.246,-32.524),(7.762,-31.793),(8.171,-28.198),(-2.756,-28.229)]),
      (0,0,False,[(8.884,-31.769),(19.761,-31.514),(17.796,-28.141),(9.439,-28.192)]),
    ]
    for field,(crop,turn,near,corners) in enumerate(fields):
        _cornfield(p,corners,crop,turn,near)
        if field in (0,3,5,7,9,11,13,16,18):_fence_row(m,corners[0],corners[1],True)
        elif field in (1,2,4,6,8,10,14,15,17):_wall(m,corners[2],corners[3],.29,.182)
        if field in (0,2,3,4,6,8,9,11):_fence_row(m,corners[1],corners[2],True)
    _path(m,[(-8.514,7.092),(-.443,7.26),(10.06,7.03),(18.89,7.24),(24.711,7.925)],.839,level=.051)
    _path(m,[(.09,7.383),(.731,12.771),(1.119,15.97),(5.13,18.114)],.623,level=.063)
    _path(m,[(9.667,7.313),(10.857,14.197),(11.234,16.717),(19.393,15.356)],.689,level=.065)
    _path(m,[(-14.828,-18.687),(-5.857,-19.013),(4.602,-18.813),(13.727,-18.237),(20.491,-18.716)],.956,level=.072)
    for x,z,a,sz in [(19.916,10.565,.107,.92),(20.294,12.243,.197,1.16),
                     (-22.611,-.783,.59,.853),(-23.932,-.719,.229,.742),
                     (11.439,-23.267,.523,.667),(-9.415,-22.716,.083,1.041),
                     (7.256,16.836,.048,.616),(-26.51,7.523,.089,.779)]:
        p.put('valley_rick',x,_ground(x,z)-.03,z,a,sz)
    return [field[3] for field in fields]


def _market():
    """Stripe canvas, stocked produce trugs and the stallholder's weighing scale."""
    m=Mesh('valley_stall')
    for side in (-1,1):
        for z,y in ((-.47,1.664),(.481,1.392)):
            m.box(.942*side,y*.5,z,.058,y,.063,WOOD,TIMBER)
        m.beam((.943*side,1.601,-.545),(.943*side,1.369,.601),.061,OAK,TIMBER)
        m.beam((.944*side,.975,.467),(.944*side,1.534,-.216),.047,OAK,TIMBER)
    for z,y in ((-.553,1.631),(.607,1.376)):m.box(0,y,z,2.234,.064,.065,WOOD,TIMBER)
    for j in range(11):
        x=-1.144+j*.208
        c='d4bf94' if j%2 else '92422f'
        def q(t,zz):
            return (x+t*.208,1.668-.251*zz-.076*sin(zz*pi)-.024*sin(t*pi),-.55+zz*1.161)
        for i in range(4):
            for k in range(2):
                pts=[q(k*.5,i/4),q((k+1)*.5,i/4),q((k+1)*.5,(i+1)/4),q(k*.5,(i+1)/4)]
                for s in (1,-1):m.face(pts,c,PLAIN,(0,s,0))
        flap=[q(0,1),q(.5,1),q(1,1),(x+.208,1.299,.627),(x+.105,1.232,.628),(x,1.299,.627)]
        for i in range(2):
            q1,q2=flap[i:i+2]
            m.face([q1,q2,flap[4-i],flap[5-i]],c,PLAIN,Z)
    m.box(0,.278,.165,1.856,.464,.612,OAK,TIMBER)
    for j in range(15):m.box(-.866+.124*j,.272,.479,.095,.451,.022,'ad7245',TIMBER)
    m.box(0,.491,.167,2.075,.084,.774,ASHWOOD,TIMBER)
    rng=random.Random(86)
    for i,c in enumerate(('a44422','729249','c79137')):
        x=(i-1.242)*.513
        m.box(x,.553,.174,.449,.085,.553,WOOD,TIMBER)
        for s in (-1,1):
            m.box(x,.612,.179+s*.271,.46,.109,.034,ASHWOOD,TIMBER)
            m.box(x+s*.217,.608,.179,.037,.102,.532,OAK,TIMBER)
        for j in range(9):
            u=x+(j//3-1)*.128+rng.uniform(-.024,.021)
            z=.177+(j%3-1)*.15+rng.uniform(-.023,.022)
            m.cyl(u,.588,z,.046,.057,tint(c,rng.uniform(.83,1.187)),PLAIN,5,.067,caps=False)
            m.cyl(u,.645,z,.067,.048,c,PLAIN,5,.033)
    m.cyl(.792,.533,.237,.072,.339,BRASS,BRASSWORK,7,.023)
    m.cyl(.792,.862,.237,.084,.063,BRASS,BRASSWORK,7,.172)
    return m


def _barn():
    """A small limewashed threshing barn. Open eaves, owl hole and hayloft."""
    m=Mesh('valley_barn')
    w,d=4.911,3.238
    m.box(0,.071,0,w+.039,.249,d+.062,'8e8169',STONE)
    m.box(0,.691,0,w,1.141,d,'b5a383',PLASTER)
    m.box(0,1.577,0,w+.071,.675,d+.085,'7f5033',TIMBER)
    for s in (-1,1):
        with m.at(s*w/2,0,0,s*pi/2):
            for x in (-.833,0,.833):
                m.box(x,.942,.075,.074,1.849,.092,'583e2a',TIMBER)
                m.beam((x,.241,.079),(x+.697,1.215,.079),.069,OAK,TIMBER)
                m.box(x+.315,1.543,.058,.356,.221,.042,SOOT,PLAIN)
            trim._porthole(m,0,2.361,.051,.174,False)
        with m.at(0,0,s*d/2,0 if s==1 else pi):
            for x in (-2.311,2.311,-1.12,1.12):m.box(x,.977,.069,.114,1.879,.112,WOOD,TIMBER)
            for x in (-1.711,1.711):trim._sash(m,x,.833,.013,.52,.516,False,OAK,1,1,2)
            with m.at(0,0,.027):trim._sliding_door(m,1.846,1.501,OX)
            for j in (-2,-1,1,2):
                m.box(j*.992,1.611,.068,.051,.604,.061,WOOD,TIMBER)
        m.box(0,1.211,1.692*s,4.876,.081,.052,OAK,TIMBER)
    _gable(m,w+.069,d+.089,1.908,1.089,'845438','5d493d',SHINGLE,.206,OAK,TIMBER)
    trim._gaslight(m,0,1.861,1.948,.73)
    return m


def _hamlets(p):
    m=p.m
    # Region-specific streets turn to face their own road. A walled orchard at
    # the back of each yard breaks the distances between chimney groups.
    homes=[
        (-21.154,-6.824,-.129,2,.875),(-24.389,-6.993,-.018,0,.879),
        (-27.778,-6.971,.014,5,.932),(-31.201,-6.871,.131,7,.871),
        (-23.465,-10.341,.158,4,.807),(-26.597,-10.492,-.025,7,.804),
        (-30.155,-10.649,.013,3,.861),
        (-28.336,-.896,pi-.105,2,.853),(-31.562,-.791,pi-.022,4,.831),
        (-3.085,-6.332,.058,0,.78),
        (15.924,-6.953,-.039,5,.868),(19.068,-6.945,-.047,2,.816),
        (17.514,-10.903,pi*.514,4,.879),(17.814,-14.159,pi*.515,0,.865),
        (23.856,-6.824,.081,1,.859),(27.151,-6.978,.059,5,.884),
        (30.441,-7.36,.192,2,.84),(23.616,-10.592,-pi*.482,4,.909),
        (23.606,-14.196,-pi*.53,3,.852),
        (23.673,10.484,-2.969,0,.788),(26.779,10.773,-3.029,7,.841),
        (-29.739,2.251,.012,0,.859)
    ]
    rng=random.Random(190)
    for x,z,yaw,index,sz in homes:
        y=_ground(x,z)
        p.put('row%02d'%index,x,y+.009,z,yaw,sz)
        with m.at(x,y,z,yaw,sz):
            m.box(0,-.169,0,3.207,.36,2.426,'716756',STONE)
            m.box(0,-.041,1.669,2.849,.098,1.093,'918473',GRAVEL)
        if rng.random()<.51:
            side=1 if index%2==0 else -1
            dx=(1.581-.299)*side*sz
            dz=-.224*sz
            h=(5.567 if index in (1,3,6) else 4.533)*sz
            p.steam.append([x+dx*cos(yaw)+dz*sin(yaw),y+h,z-dx*sin(yaw)+dz*cos(yaw),rng.uniform(.104,.164),.497])
    for x,z,a,sz in [(-31.677,-15.782,-.053,.94),(24.831,14.621,pi+.16,1.024),
                      (-31.267,12.026,pi/2,.806)]:
        p.put('valley_barn',x,_ground(x,z),z,a,sz)
    # The corn exchange and a yard where threshers stop for refreshments.
    for x,z,a in [(.163,-6.164,.128),(7.496,-6.164,-.038),(10.162,-6.249,-.043),
                  (-20.932,-1.883,pi-.091),(-23.472,-1.877,pi+.061)]:
        p.put('valley_stall',x,.02,z,a,.914)
    for x,z in ((8.832,-6.511),(-22.233,-1.639)):
        m.box(x,-.089,z,5.194,.199,2.074,'8e7856',GRAVEL)
    for x,z in ((-19.04,-6.351),(-25.981,-5.263),(1.978,-5.939),(17.428,-5.484),
                (21.967,-7.994),(-26.931,-2.273),(25.706,-5.271),(21.314,10.817)):
        p.put('harbor_cask',x,.014,z,rng.random(),.888)
    for x,z,a in ((-26.084,-8.827,.016),(-20.252,-1.076,.186),(6.961,-6.979,.046),
                  (18.858,-8.61,-.046),(22.226,-16.175,.045),(23.107,12.228,.172)):
        p.put('harbor_crate',x,_ground(x,z)+.013,z,a,.778)
    for x,z,yaw in [(-24.421,-4.591,-.016),(23.073,-4.591,.021),(10.158,-2.152,-.106),
                    (21.433,13.816,.381),(-31.273,-13.446,-.036)]:
        h=_ground(x,z)+(.062 if abs(z-ROAD_Z)<1.102 else .021)
        sz=.739 if abs(z-ROAD_Z)<1.102 else .867
        p.put('harbor_dray',x,h,z,yaw,sz)
        p.put('harbor_grain',x-sz*.112*cos(yaw),h+sz*.42,z+sz*.112*sin(yaw),yaw,sz*.798)
    p.put('harbor_pillarbox',-22.848,.013,-5.492,-.307,.929)
    p.put('harbor_pillarbox',22.151,.017,-5.539,-.518,.904)
    p.lamp(-27.932,-8.811)
    p.lamp(21.909,-11.937)
    _path(m,[(-19.666,-4.784),(-19.718,-7.418),(-22.948,-8.714),(-28.744,-8.912),(-32.506,-8.894)],1.131,tracks=True)
    _path(m,[(20.086,7.317),(21.568,9.017),(22.636,12.302),(28.218,13.036)],1.077,tracks=True)
    _fence_row(m,(15.115,-16.193),(19.117,-16.086),True)
    _fence_row(m,(15.204,-9.142),(15.115,-16.193))
    _fence_row(m,(25.763,-15.991),(25.911,-8.929))
    _fence_row(m,(-29.792,-12.671),(-23.153,-12.214),True)
    _wall(m,(21.117,16.572),(27.461,16.012))
    _wall(m,(27.891,13.769),(27.732,15.959))
    _wall(m,(-29.398,3.851),(-27.506,3.693))
    return [(x,z) for x,z,*_ in homes]


def _reeds():
    """Bent reeds and brown seed heads at the high-water mark."""
    m=Mesh('valley_reeds')
    rng=random.Random(2302)
    for i in range(11):
        x,z=rng.uniform(-.19,.19),rng.uniform(-.13,.13)
        origin=(x,-.068,z)
        a=i*2.4
        height=rng.uniform(.194,.479)
        tip=(x+.247*cos(a)-.064,height,z+.185*sin(a))
        b=(-.04*sin(a),0,.039*cos(a))
        mid=add(mix(origin,tip,.413),(0,.119,0))
        for s in (-1,1):
            m.face([sub(origin,b),add(origin,b),tip],rng.choice(('79673c','9a8445','536231')),
                   PLAIN,(cos(a)*s,0,s*sin(a)),(.49,.614,1.163))
        if i%4==0:
            m.rod(origin,mid,.014,'b0864c',PLAIN,4,caps=False)
            m.cyl(mid[0],mid[1],mid[2],.027,.157,'705236',PLAIN,5,.017)
    return m


def _in_field(x,z,fields):
    for quad in fields:
        if all((a[0]-x)*(b[1]-z)-(a[1]-z)*(b[0]-x)>-.082
               for a,b in zip(quad,quad[1:]+quad[:1])):return True
    return False


def _riverbank(p,rng,fields):
    # Pair stone toes with a higher vegetation line. Tangents approximate the
    # slope of the river so the outcrops do not all face in one direction.
    for j in range(317):
        z=-42.266+j*.265
        c=_river(z)
        for s in (-1,1):
            if abs(z-RAIL_Z)<1.336 or abs(z-ROAD_Z)<1.557:continue
            if s>0 and -3.318<z<3.465:continue
            tangent=atan2(_river(z+.167)-_river(z-.167),.334)
            x=c+s*(3.02-_bank(c+s*3.02,z))
            dz=rng.uniform(-.086,.092)
            if rng.random()<.79:
                u=x+s*rng.uniform(-.466,.543)
                y=max(WATER-.187,min(-.168,_ground(u,z+dz)*.731))
                sz=rng.uniform(.274,.952)
                p.put('crag%d'%rng.randrange(4),u,y-.312*sz,z+dz,tangent+rng.uniform(-.649,.557),sz)
            if rng.random()<.332:
                p.put('valley_reeds',x-s*rng.uniform(.018,.37),WATER-.041,z+dz,tangent,rng.uniform(.583,1.256))
            x+=s*rng.uniform(.454,1.544)
            y=_ground(x,z)
            if _in_field(x,z,fields):continue
            if y>WATER+.131 and rng.random()<.778:
                p.put('bush%d'%rng.randrange(4),x,y-.044,z+dz,tangent+rng.random(),rng.uniform(.56,1.614))
            if y>-.46 and rng.random()<.082 and abs(z)>8.932 and not (s>0 and -17.0<z<3.8):
                p.put('elm%d'%rng.randrange(4),x,y-.225,z+dz,tangent,rng.uniform(.399,.784))
    for x,z,sz in [(-18.713,-5.669,.879),(-19.445,-7.841,.771),(-18.556,1.31,.619),
                   (-9.811,-6.587,.671),(-11.976,-8.427,.742),(-8.914,8.476,.569),
                   (-17.292,10.626,.557)]:
        p.put('elm%d'%rng.randrange(4),x,_ground(x,z)-.111,z,rng.uniform(0,pi),sz)


def _greenery(p,fields,homes):
    rng=random.Random(17042)
    def wild(name,x,z,size):
        p.put(name+str(rng.randrange(4)),x,_ground(x,z)-(.178 if name in ('elm','pine','fir') else .043)*size,
              z,rng.uniform(-pi,pi),size)
    _riverbank(p,rng,fields)
    # Small species vary along the hedgerows. Broken hedge lines give gates,
    # crossings and the field walls space enough to remain readable.
    for i,corners in enumerate(fields):
        for side in ((2,3) if i%2 else (0,3)):
            a,b=corners[side],corners[(side+1)%4]
            length=math.dist(a,b)
            dx,dz=(b[1]-a[1])/length,-(b[0]-a[0])/length
            for j in range(round(length/.27)):
                if rng.random()<.337 or abs(j-length*.394)<1:continue
                t=j*.27/length
                d=rng.uniform(.148,.579)
                x=a[0]+(b[0]-a[0])*t+d*dx
                z=a[1]+(b[1]-a[1])*t+d*dz
                if abs(z-7.22)<.489 or abs(z-RAIL_Z)<1.57 or _in_field(x,z,fields):continue
                wild('bush',x,z,rng.uniform(.42,1.16))
    # Sowing terraces retain ribbons of mature hedge and exposed dry stone.
    for x1,x2,z in ((-15.39,30.68,-26.666),(-14.19,28.649,-33.331),(-12.583,33.283,-18.079),
                    (3.493,31.437,17.283),(-36.115,-11.728,17.234)):
        for j in range(round((x2-x1)/.214)):
            x=x1+j*.214
            zz=z+rng.uniform(-.553,.502)
            if abs(x-21.32)<1.221:continue
            if rng.random()<.37:wild('crag',x,zz,rng.uniform(.183,.772))
            else:wild('bush',x,zz,rng.uniform(.573,1.724))
    # Hill woods in small stands, leaving the fields legible from the camera.
    for i in range(4220):
        x,z=rng.uniform(-72,72),rng.uniform(-68,69)
        slope=abs(z-RAIL_Z)
        if slope<2.627 or _bank(x,z)<1.096:continue
        if abs(x)<34.301 and -34.788<z<25.067:continue
        if abs(z+6.576)<1.1 and x>32.8:continue
        if abs(z+8.095)<2 and x< -32.768:continue
        y=_ground(x,z)
        if y<-.153 or rng.random()<.19+.219*sin(.44*x)*cos(.377*z):continue
        kind='pine' if hypot(x,z)<39.68 else 'fir'
        wild(kind,x,z,rng.uniform(.444,1.189))
    for i in range(2173):
        x,z=rng.uniform(-40,41),rng.uniform(-36,35)
        if abs(z-RAIL_Z)<1.424 or abs(z-ROAD_Z)<1.213 or _bank(x,z)<1.155:continue
        if _in_field(x,z,fields):continue
        if -11.637<x<27.24 and -17.683<z<16.873:continue
        if -34<x<-18 and -13.355<z<7.133:continue
        if -34.98<x<-27.939 and -18<z<15.71:continue
        if 18.353<x<24.863 and -24.456<z<-16.33:continue
        if abs(x-11.052)<1.352 and z< -19:continue
        if min((x-xx)**2+(z-zz)**2 for xx,zz in homes)<4.314:continue
        if abs(z+18.699)<.917 and x>-14.64:continue
        q=rng.random()
        if q<.136 and abs(z-RAIL_Z)>4.16:wild('pine',x,z,rng.uniform(.412,.937))
        elif q<.264 and abs(z-RAIL_Z)>2.62:wild('elm',x,z,rng.uniform(.479,.863))
        elif q<.442:wild('crag',x,z,rng.uniform(.218,.926))
        else:wild('bush',x,z,rng.uniform(.71,1.647))
    for x,z,sz in [(-23.151,-13.537,.91),(-25.45,-13.74,1.016),(-23.386,-15.775,.687),
                   (-28.937,-13.334,.969),(-25.284,-16.562,.914),(-14.683,-14.552,.789),
                   (-13.996,-11.832,.966),(-12.711,-12.457,.771),(-11.997,-14.635,.639),
                   (-10.22,-16.536,.864),(-3.711,-16.188,.799),(-2.118,-13.273,.685),
                   (-1.828,-9.831,.668),(-4.456,-9.735,.592),(10.068,-10.024,.481),
                   (13.857,-7.443,.618),(11.651,-16.279,.639),(16.172,-15.56,.563),
                   (20.135,-13.991,.603),(19.489,-16.867,.837),(21.783,-15.531,.621),
                   (25.997,-15.727,.885),(25.863,-12.726,.818),(27.865,-1.099,.759),
                   (22.642,.74,.651),(28.977,2.317,.586),(30.591,1.481,.859),
                   (21.072,15.717,.73),(27.448,8.62,.483),(-26.857,2.676,.664),
                   (-25.496,17.247,.634),(-29.627,16.726,.721),(-17.734,15.931,.572)]:
        wild('elm',x,z,sz)
    for i in range(326):
        a=i*.631
        r=rng.uniform(2.55,6.662)
        x,z=WIND[0]+cos(a)*r,WIND[2]+sin(a)*r
        if x> -1.114 or z< -18.395 or _bank(x,z)<1.447:continue
        if -9.255<x< -6.492 and z>-13.857:continue
        if -6.195<x< -4.863 and -14.994<z<-11.938:continue
        if rng.random()<.275:wild('crag',x,z,rng.uniform(.106,.512))
        else:wild('bush',x,z,rng.uniform(.473,1.159))
    for i in range(541):
        s=rng.choice((-1,1))
        x=rng.uniform(-30.477,31.377)
        z=rng.choice([RAIL_Z+1.224*s,ROAD_Z+1.348*s])+rng.uniform(-.128,.184)
        if _bank(x,z)<1.599:continue
        if abs(z-RAIL_Z)<2 and s<0 and -10.942<x<22.751:continue
        if abs(z-ROAD_Z)<2 and abs(x-4.45)<1.167:continue
        if any(abs(x-a)<1.687 and abs(z-b)<1.414 for a,b in homes):continue
        if abs(z-ROAD_Z)<2 and -10.474<x<15.739 and s>0:continue
        wild('bush',x,z,rng.uniform(.319,.768))


def library() -> list[Mesh]:
    return [*_winter_garden(),_sails(),_windmill(),_wheel(),_mill(),_halt(),
            _elevator(),_hub(),_stokehouse(),_rick(),_market(),_barn(),_reeds(),
            *[_corn(i) for i in (0,1,3,4)],
            *[_plot(farm,work) for farm in (True,False) for work in (False,True)]]


def valley() -> Place:
    """Build but do not save the agricultural region."""
    p=Place('B')
    p.water=WATER
    _terrain(p.m)
    _transport(p)
    _steam_heat(p)
    _works(p)
    _mills(p)
    fields=_fields(p)
    homes=_hamlets(p)
    _greenery(p,fields,homes)
    return p
