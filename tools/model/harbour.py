"""Denggang's bonded quay. Original geometry for the North Line scenario.

Coordinates are those of places.harbor: the line is at Z=4, the old port is
upstream (negative Z), and the east granary fronts the industrial pier. Vessels
face local +X with their draught below Y=0. The shore kit has its foot at Y=0.
Everything is decoration; no cargo is credited when these meshes are shown.
"""
from forge import *

# Painted steel, weathered cast iron, waxed oak, and tarred hemp.
NAVY = '233944'
BLACK = '212a2b'
DARK = '1b2123'
OXIDE = '854637'
RUSSET = 'a65938'
BUFF = 'd3b789'
DULL = 'a78351'
OAK = '916345'
LIGHT_OAK = 'ad825b'
HEMP = 'ae9169'
CORD = '645443'
IVORY = 'e5d6b3'
JADE = '395d56'
TEAL = '46736c'
RED = 'b2432d'
RUST_RED = '712921'
GLAZE = '36545b'
GRANITE = '8b8377'


def _cable(m, a, b, drop, r=.014, color=CORD, count=7, material=PLAIN):
    """Relaxed line with parabolic sag; both ends are fixed to their fittings."""
    prev = a
    for i in range(1, count+1):
        t = i/count
        q = add(mix(a, b, t), (0, -4*t*(1-t)*drop, 0))
        m.rod(prev, q, r, color, material, 5, caps=False)
        prev = q


def _tube(m, pts, r, c, kind=IRONWORK, n=7):
    for a, b in zip(pts, pts[1:]):
        m.rod(a, b, r, c, kind, n, caps=False)


def _profile(m,x,y,z,levels,c,k=METAL,n=12):
    """Closed turner's profile: bottom to top list of (height, radius)."""
    m.lathe(x,y,z,levels,c,k,n)
    for j,normal in ((0,(0,-1,0)),(-1,Y)):
        dh,r=levels[j]
        m.face([(x+r*cos(i*TAU/n),y+dh,z+r*sin(i*TAU/n)) for i in range(n)],c,k,normal)


def _loft(m, rings, c, k=0, top=True, bottom=False):
    """Stitch counter-clockwise XZ sections; the hull may have sheer and tumblehome."""
    for low, high in zip(rings,rings[1:]):
        for i in range(len(low)):
            a,b=low[i-1],low[i]
            m.face([a,b,high[i],high[i-1]],c,k,cross(Y,sub(b,a)),(.79,.79,1,1))
    if top:m.face(rings[-1],c,k,Y)
    if bottom:m.face(rings[0],tint(c,.64),k,(0,-1,0))


def _rounded(m, x,y,z,w,h,d,bevel,c,k=0,top=True,bottom=True):
    xx,zz=w*.5,d*.5
    b=min(bevel, xx*.97, zz*.97)
    outline=[(-xx+b,-zz),(xx-b,-zz),(xx,-zz+b),(xx,zz-b),
             (xx-b,zz),(-xx+b,zz),(-xx,zz-b),(-xx,-zz+b)]
    _loft(m,[[(x+u,y+v,z+t) for u,t in outline] for v in (0,h)],c,k,top,bottom)


def _disk(m,x,y,z,r,d,c,k=METAL,n=12):
    m.rod((x,y,z),(x,y,z+d),r,c,k,n)


def _buoy(m,x,y,z,r):
    """A striped cork lifebuoy, with four becket lanyards around the outside."""
    for i in range(24):
        a,b=i*TAU/24,(i+1)*TAU/24
        c=IVORY if i%6 in (0,1) else RED
        for j in range(6):
            pts=[]
            for u,v in ((a,j),(b,j),(b,j+1),(a,j+1)):
                radial=r*(.78+.22*cos(v*TAU/6))
                pts.append((x+radial*cos(u),y+radial*sin(u),z+r*.21*sin(v*TAU/6)))
            s=(j+.5)*TAU/6
            m.face(pts,c,PLAIN,(cos(a)*cos(s),sin(a)*cos(s),sin(s)))
        if i%3==0:
            m.rod((x+r*cos(a),y+r*sin(a),z),(x+r*cos(a+pi/4),y+r*sin(a+pi/4),z),r*.034,HEMP,0,5,caps=False)


def _porthole(m,x,y,z,r=.095):
    for d,q,c,k in ((0,1.22,BLACK,IRONWORK),(.013,1.09,BRASS,BRASSWORK),(.03,.80,GLAZE,DARK_GLASS)):
        _disk(m,x,y,z+d,q*r,.021,c,k,16)


def _hull(sections, scale_z, scale_x, offset):
    """A cross-section ordinate table. Each station also gives the rise of the bulwark."""
    side=[(u*scale_x,offset+s,w*scale_z) for u,w,s in sections]
    return [(u,v,-w) for u,v,w in side]+list(reversed(side))


def _deck(m,lower,upper,color):
    """Run planks across the hull, following the sheer at each station."""
    _loft(m,[lower,upper],color,TIMBER,False)
    for i in range(len(upper)//2-1):
        m.face([upper[i],upper[-1-i],upper[-2-i],upper[i+1]],color,TIMBER,Y)


def _tug():
    m=Mesh('harbor_tug')
    # Riveted shell. A cream boot stripe separates red oxide from the dark rubbing strake.
    stations=[(-3.12,.16,.077),(-3.06,.42,.068),(-2.95,.64,.055),(-2.69,.87,.032),
              (-2.27,.98,.017),(-1.88,1.022,.009),(-1.46,1.04,0),(-.36,1.055,0),
              (.61,1.046,.013),(1.40,1.00,.033),(1.91,.936,.05),(2.36,.802,.083),
              (2.73,.597,.126),(3.01,.336,.18),(3.22,.048,.245)]
    def hull(sz,sx,y):return _hull(stations,sz,sx,y)
    _loft(m,[hull(.47,.81,-.44),hull(.86,.924,-.19),hull(.96,.96,.055)],OXIDE,METAL,False,True)
    _loft(m,[hull(.96,.96,.055),hull(1,1,.399),hull(.98,1,.573)],NAVY,IRONWORK,False)
    _loft(m,[hull(1.01,1.003,.365),hull(1.01,1.003,.405)],IVORY,ENAMEL,False)
    _loft(m,[hull(1.042,1.01,.218),hull(1.046,1.009,.299)],BLACK,IRONWORK,False,True)
    _deck(m,hull(.977,.994,.475),hull(.98,.999,.584),OAK)
    # Plank deck level behind the raised stem, with a continuous rolled gunwale.
    g=hull(.996,1,.59)
    _tube(m,g+g[:1],.041,LIGHT_OAK,TIMBER)
    for s in (-1,1):
        with m.at(rot=0 if s==1 else pi):
            for i in range(5):
                _porthole(m,(i-2)*.614,.48,1.047-.016*abs(i-2),.055)
            # Coir rope fenders hang clear of the water.
            for x in (-1.78,-.9,.94,1.86):
                z=1.04 if abs(x)<1 else .99
                m.rod((x,.71,z-.016),(x,.245,z+.11),.016,CORD,0,6)
                _profile(m,x,.031,z+.102,[(0,.045),(.043,.091),(.25,.109),(.34,.08),(.37,.04)],'715339',TIMBER,9)
                for v in (.101,.286):m.cyl(x,v,z+.102,.108,.026,HEMP,0,9)
            # Handrail with breaks for the gangway.
            for xs in [(-1.96,-1.51,-1.06,-.61),(.06,.55,1.04,1.53,2.02)]:
                rail=[]
                for x in xs:
                    z=.98-max(0,abs(x)-1.34)*.18
                    foot=.585+max(0,x*s-1)*.052
                    m.cyl(x,foot,z,.017,.362,IVORY,ENAMEL,6)
                    rail.append((x,foot+.36,z))
                _tube(m,rail,.022,IVORY,ENAMEL,6)
                _tube(m,[add(p,(0,-.167,0)) for p in rail],.01,IRON,IRONWORK,5)
    # Towing bitts and fairleads.
    for x,h in ((-2.53,.625),(2.46,.69)):
        for side in (-1,1):
            m.box(x,h+.014,side*.46,.313,.05,.136,BLACK,IRONWORK)
            for dx in (-.084,.084):
                m.cyl(x+dx,h+.036,side*.46,.04,.119,BLACK,IRONWORK,7)
                m.cyl(x+dx,h+.148,side*.46,.061,.032,DULL,BRASSWORK,8)
    _rounded(m,-.41,.57,0,3.36,.624,1.398,.192,JADE,PAINTED)
    _rounded(m,-.41,1.16,0,3.51,.087,1.512,.22,'77523a',TIMBER)
    # Engine casing with brass ventilator ports and lifting louvre.
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            m.box(-.41*side,.676,.697,2.995,.052,.036,BUFF,ENAMEL)
            for j in (1,2):_porthole(m,(-1.657+.574*j)*side,.96,.696,.107)
            m.box(-1.026*side,1.16,.747,1.57,.029,.044,BRASS,BRASSWORK)
    _rounded(m,-1.62,1.24,0,.66,.138,1.06,.074,NAVY,IRONWORK)
    for side in (-1,1):
        m.box(-1.62,1.386,side*.24,.49,.023,.40,GLAZE,DARK_GLASS)
        for j in range(4):m.box(-1.86+j*.16,1.407,side*.24,.029,.024,.45,BUFF,TIMBER)
    # Wheelhouse with raked, chamfered corners, glazed clerestory, and a flared cap.
    _rounded(m,.683,1.18,0,1.585,.44,1.347,.151,'e3c996',TIMBER)
    _rounded(m,.683,1.586,0,1.699,.065,1.442,.161,'714126',TIMBER)
    _rounded(m,.683,1.628,0,1.584,.488,1.355,.151,'533826',TIMBER)
    for s in (-1,1):
        with m.at(.683,0,0,0 if s==1 else pi):
            for j in range(4):
                m.box(-.483+.322*j,1.867,.687,.27,.395,.027,LIT if j%3 else GLAZE,WINDOW if j%3 else DARK_GLASS)
            for x in (-.632,.63):
                m.box(x,1.861,.697,.035,.51,.042,IVORY,ENAMEL)
            m.box(0,1.93,.71,1.28,.022,.029,LIGHT_OAK,TIMBER)
            if s==1:_buoy(m,.25,1.443,.791,.224)
            else:_buoy(m,-.23,1.444,.791,.224)
        with m.at(.683,0,0,s*pi/2):
            for j in (-1,0,1):m.box(j*.348,1.867,.805,.29,.39,.016,LIT if j<1 else GLAZE,WINDOW if j<1 else DARK_GLASS)
            m.box(0,1.935,.82,1.13,.023,.032,BUFF)
    _rounded(m,.69,2.106,0,1.854,.09,1.61,.196,IVORY,ENAMEL)
    _rounded(m,.681,2.195,0,1.914,.081,1.722,.182,TEAL,ROOF)
    for i in range(-2,3):m.box(.681,2.274,i*.292,1.79,.022,.027,'66958a',METAL)
    # Navigation lamps with their red and green shades.
    for side, color in ((1,'873724'),(-1,'275c47')):
        m.box(.951,2.345,.706*side,.29,.16,.06,color,PAINTED)
        m.cyl(1.023,2.274,.651*side,.071,.127,'ffb569',BEACON,8)
        m.cyl(1.023,2.4,.651*side,.086,.035,BLACK,METAL,8)
    # Sloped stack, hollow cap, rivet hoops, steam whistle and copper downcomer.
    def stk(t):return (-.684-.178*t,1.238+t,0)
    m.cyl(-.688,1.217,0,.331,.101,BLACK,IRONWORK,18)
    m.rod(stk(.04),stk(1.98),.269,'b3793d',METAL,24,.222)
    m.rod(stk(1.441),stk(1.98),.251,BLACK,IRONWORK,24,.244)
    for e,r,c in [(.129,.278,BRASS),(.85,.262,'703e2c'),(1.346,.25,IVORY),(1.434,.253,OXIDE),(1.938,.266,BRASS)]:
        m.rod(stk(e),stk(e+.043),r,c,METAL,24,caps=False)
    m.rod(stk(1.981),stk(1.995),.196,'111719',PLAIN,22)
    for s in (-1,1):
        _tube(m,[(-.67,1.254,s*.505),(-.695,1.466,s*.32),(-.915,2.765,s*.255),(-.95,2.826,s*.191)],.029,DULL,BRASSWORK,8)
        _cable(m,(-1.989,1.23,s*.641),add(stk(1.28),(-.158,0,s*.175)),.02,.009,BLACK)
    m.cyl(-.245,1.211,.449,.022,1.275,BRASS,BRASSWORK,8)
    m.cyl(-.245,2.463,.449,.069,.166,BRASS,BRASSWORK,11,.087)
    for x in (-1.28,-2.415):
        for side in (-1,1):
            y=1.211 if x>-2.0 else .577
            z=side*(.49 if x>-2 else .294)
            m.cyl(x,y,z,.073,.527,BUFF,ENAMEL,10)
            m.rod((x,y+.504,z),(x-.157,y+.548,z),.093,BUFF,ENAMEL,12,.133)
            m.rod((x-.157,y+.548,z),(x-.165,y+.551,z),.106,RUST_RED,PLAIN,12)
    # Signal mast and halyards.
    m.cyl(1.93,.61,0,.04,2.543,LIGHT_OAK,TIMBER,9,.021)
    m.cyl(1.93,3.09,0,.062,.13,IVORY,BEACON,9)
    m.rod((1.93,2.71,-.467),(1.93,2.71,.467),.025,DULL,BRASSWORK,8)
    for s in (-1,1):
        _cable(m,(1.93,2.712,s*.448),(2.08,.68,s*.772),.022,.009)
    _cable(m,(1.93,3.132,0),(3.15,.874,0),.076,.012)
    # Ensign sewn to a tapered pole; both faces carry the same embroidered stripe.
    m.cyl(-2.889,.624,0,.022,1.22,BRASS,BRASSWORK,7,.014)
    for j in range(7):
        a,b=j/7,(j+1)/7
        for upper,lower,color in ((0,.115,OXIDE),(.115,.153,IVORY),(.153,.291,OXIDE)):
            def cloth(t,h):return (-2.89-.51*t,1.805-h-.119*t+.05*sin(6*t),.095*sin(t*7))
            pts=[cloth(a,upper),cloth(b,upper),cloth(b,lower),cloth(a,lower)]
            for side in (-1,1):m.face(pts,color,PLAIN,(0,0,side))
    # Towing hook and circular reel on the short afterdeck.
    m.box(-2.538,.724,0,.248,.21,.32,BLACK,IRONWORK)
    m.rod((-2.538,.846,-.226),(-2.538,.846,.226),.102,HEMP,0,12)
    for z in (-.226,.226):_disk(m,-2.538,.848,z,.138,.021,BLACK)
    _tug_fittings(m)
    return m


def _coil(m,x,y,z,r,turns=4):
    pts=[]
    for i in range(10*turns+1):
        a=i*pi/5
        v=r*(.37+.63*i/(turns*10))
        pts.append((x+1.19*v*cos(a),y+.018+.003*sin(a*3),z+v*sin(a)))
    _tube(m,pts,r*.097,HEMP,0,4)


def _tug_fittings(m):
    # A small capstan and chain locker on the foredeck.
    _rounded(m,2.44,.662,0,.45,.049,.446,.032,BLACK,IRONWORK)
    _profile(m,2.463,.711,0,[(0,.148),(.042,.134),(.066,.09),(.197,.076),(.218,.13),(.26,.138),(.277,.087)],DULL,BRASSWORK,13)
    for z in (-.05,.05):
        _tube(m,[(2.60,.757,z),(2.94,.808,z),(3.18,.844,z)],.019,BLACK,IRONWORK)
    _coil(m,1.718,.628,.411,.196,3)
    _coil(m,-2.23,.606,-.084,.176,3)
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            # Carvel cabin with hinged doors and narrow ladders.
            x=.214*side
            m.box(x,1.676,.725,.366,.872,.04,'704422',TIMBER)
            m.box(x,1.832,.748,.288,.43,.023,'344847',DARK_GLASS)
            m.box(x,1.398,.749,.265,.221,.019,OAK,TIMBER)
            m.box(x,1.378,.76,.217,.151,.02,'75502d',TIMBER)
            m.box(x-.121,1.585,.782,.083,.024,.036,BRASS,BRASSWORK)
            for step in range(4):
                m.box(x,.759+step*.142,.852-step*.029,.324,.033,.164,OAK,TIMBER)
            for s in (-1,1):
                r=x+s*.172
                m.beam((r,.602,.925),(r,1.27,.754),.024,BUFF)
                m.box(r,1.675,.759,.026,.866,.042,BUFF)
            m.box(.833*side,2.106,.822,1.292,.051,.049,'ab874b',BRASSWORK)
            # Hatch, vent slats and stanchions.
            m.box(-1.446*side,.985,.711,.46,.311,.024,BLACK)
            for j in range(5):
                m.box(-1.446*side,.843+j*.059,.739,.466,.029,.052,'6c8275',METAL)
            m.box(.94*side,.937,.734,.559,.202,.036,BRASS,BRASSWORK)
            m.box(.94*side,.937,.756,.533,.174,.018,BLACK,IRONWORK)
            for j in range(3):
                m.box(.94*side-.108+j*.094,.943,.771,.036,.132,.014,IVORY)
            for i in range(18):
                xx=-2.31+i*.272
                zz=1.043-max(0,abs(xx)-1.4)*.122
                _disk(m,xx,.328,zz,.016,.024,'997b57',METAL,6)
    # Adjustable searchlight and bridge compass.
    m.cyl(1.331,2.255,.354,.084,.132,BLACK,IRONWORK,9)
    m.rod((1.245,2.422,.354),(1.509,2.422,.354),.095,DULL,BRASSWORK,13,.135)
    m.rod((1.502,2.422,.354),(1.55,2.422,.354),.128,BLACK,IRONWORK,14)
    m.rod((1.55,2.422,.354),(1.565,2.422,.354),.102,'fff0c8',WINDOW,14)
    _profile(m,.442,2.286,-.125,[(0,.163),(.061,.162),(.13,.115),(.151,.084)],NAVY,METAL,11)
    m.cyl(.442,2.427,-.125,.086,.043,BRASS,BRASSWORK,10)


def _wheel(m,x,y,z,r,teeth=0,accent=BRASS,spokes=8):
    """Open spoked wheel, axle parallel to Z. Also used for the dock winch."""
    count=max(16,2*spokes)
    rim=r*.114
    def p(i,ring=1):return (x+r*ring*cos(i*TAU/count),y+r*ring*sin(i*TAU/count),z)
    for i in range(count):m.beam(p(i),p(i+1),rim,BLACK,IRONWORK,rim*1.29)
    for i in range(spokes):m.beam((x,y,z),p(i*count/spokes),rim*.55,accent,IRONWORK,rim*.6)
    for i in range(teeth):
        with m.at(*p(i*count/teeth,1.044)):
            m.box(0,0,0,rim*1.21,rim*1.14,rim*1.26,STEEL,IRONWORK)
    _disk(m,x,y,z-.4*rim,r*.183,rim*1.7,BLACK,IRONWORK)
    _disk(m,x,y,z+.95*rim,r*.105,rim*.63,accent,BRASSWORK,8)


def _crane():
    m=Mesh('harbor_derrick')
    # Concrete pier pad, conical cast pedestal and the teeth of the slewing ring.
    _rounded(m,0,0,0,1.66,.185,1.76,.19,'776f62',STONE)
    _profile(m,0,.171,0,[(0,.739),(.142,.715),(.19,.633),(.704,.427),(.80,.43),(.87,.769),(.97,.796)],NAVY,IRONWORK,22)
    for i in range(10):
        with m.at(rot=i*TAU/10):
            m.beam((.659,.333,0),(.452,.94,0),.062,'52635c',METAL,.096)
            m.cyl(.743,.18,0,.038,.093,DULL,BRASSWORK,6)
    for i in range(40):
        with m.at(rot=i*pi/20):
            m.box(.805,1.092,0,.072,.088,.059,STEEL,METAL)
    m.cyl(0,1.14,0,.819,.069,DULL,BRASSWORK,24)
    _rounded(m,-.116,1.205,0,2.178,.157,1.536,.083,'3b514c',METAL)
    _rounded(m,-.116,1.369,0,2.203,.057,1.56,.082,RUSSET,METAL)
    # Cab with oak muntins, brass latches, ventilating side panels and a lead roof.
    _rounded(m,-.557,1.419,0,1.133,1.064,1.251,.061,JADE,PAINTED)
    _rounded(m,-.557,2.482,0,1.289,.092,1.458,.062,'3f4c49',METAL)
    _rounded(m,-.547,2.577,0,1.175,.062,1.333,.032,TEAL,ROOF)
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            for x in (-.946,-.568,-.191):
                m.box(x*side,2.154,.632,.35,.551,.04,BLACK,IRONWORK)
                m.box(x*side,2.154,.662,.294,.491,.025,LIT if x==-.191 else GLAZE,WINDOW if x==-.191 else DARK_GLASS)
                m.box(x*side,2.222,.684,.323,.034,.022,OAK,TIMBER)
            for j in range(4):m.box((-.025-.366*j)*side,2.084,.673,.037,.767,.044,IVORY,ENAMEL)
            m.box(-.553*side,1.863,.673,1.157,.039,.064,BUFF)
            for i in range(4):
                m.box(-.771*side,1.533+i*.076,.656,.538,.043,.084,'253b3d',IRONWORK)
            m.box(-.205*side,1.614,.637,.265,.276,.043,'29413f',METAL)
            m.box(-.198*side,1.696,.676,.083,.049,.021,BRASS,BRASSWORK)
            # Jib hinge and wheel train. Machine feet sit on the traversing bed.
            m.box(.434*side,1.59,.605,.703,.309,.085,NAVY,METAL)
            m.beam((.103*side,1.604,.603),(.445*side,1.976,.606),.115,OXIDE,METAL)
            m.beam((.785*side,1.597,.608),(.481*side,1.979,.602),.115,OXIDE,METAL)
            _wheel(m,.452*side,1.896,.708,.296,20,'b88148')
            _wheel(m,.056*side,1.666,.701,.132,10,'a08759',5)
            m.box(.034,1.31,.782,2.029,.029,.034,BUFF)
            # Folding iron ladder and rail behind the jib.
            for x in (-.856,-.554):
                m.beam((x*side,.004,.889),(x*side,1.514,.742),.028,IRON,METAL)
            for h in range(8):
                y=.151+h*.171
                m.box(-.708*side,y,.884-.1*y,.335,.027,.035,DULL,METAL)
    for i in range(-1,2):
        m.box(.017,2.159,i*.357,.043,.579,.326,BLACK)
        m.box(.043,2.159,i*.357,.021,.501,.282,'bd925e',WINDOW)
    # Boiler chimney with brass collar, counterweight stack, and hauling drum.
    _profile(m,-.792,2.62,.279,[(0,.141),(.1,.128),(.12,.097),(.657,.106),(.718,.165),(.77,.161)],BLACK,IRONWORK,14)
    m.cyl(-.792,3.282,.279,.131,.043,DULL,BRASSWORK,14)
    m.cyl(-.792,3.387,.279,.104,.018,'13181a',PLAIN,14)
    for i in range(3):_rounded(m,-1.097,1.431+.114*i,0,.478,.104,1.129,.046,'4c5150',METAL)
    for z in (-.361,.361):m.box(-1.294,1.624,z,.097,.417,.049,OXIDE,METAL)
    _disk(m,.422,1.764,-.55,.235,1.10,'4e4036',IRONWORK,17)
    for j in range(14):
        _disk(m,.422,1.764,-.391+.057*j,.241,.045,'917658',METAL,14)
    for z in (-.467,.421):_disk(m,.424,1.764,z,.275,.046,BLACK,METAL,18)
    # The two tapered booms are built from steel angles, not a solid silhouette.
    def spar(t,level,side):
        h=.141+.081*sin(t*pi)-.097*t
        return (.487+2.289*t-.85*level*h,1.923+2.711*t+.54*level*h,side*(.496-.374*t))
    for side in (-1,1):
        for l in (-1,1):
            for i in range(7):
                a,b=i/7,(i+1)/7
                m.beam(spar(a,l,side),spar(b,l,side),.059,RUSSET,METAL,.092)
                m.beam(spar(a,l,side),spar(b,-l,side),.033,BLACK,METAL,.046)
                m.beam(spar(a,l,side),spar(b,l,-side),.021,'916445',METAL)
                point=spar(a,l,side)
                m.box(*point,.12,.118,.097,'914532',METAL)
                m.rod(point,add(point,(0,0,side*.068)),.025,BRASS,BRASSWORK,7)
        for i in range(8):
            a=i/7
            m.beam(spar(a,1,side),spar(a,-1,side),.055,OXIDE,METAL)
            m.beam(spar(a,1,side),spar(a,1,-side),.028,BLACK,METAL)
        # Tall A-frame behind the cab and tension stays supporting the fixed derrick.
        top=(-.449,3.709,.346*side)
        for foot in ((-1.117,1.412,.741*side),(.401,1.401,.744*side)):
            knee=(foot[0]*.54-.207,2.682,.783*side)
            m.beam(foot,knee,.072,NAVY,METAL,.104)
            m.beam(knee,top,.073,NAVY,METAL,.104)
            m.box(*knee,.16,.152,.091,OXIDE,METAL)
            m.rod(knee,add(knee,(0,0,side*.072)),.028,DULL,BRASSWORK,8)
        m.rod(top,add(spar(.96,1,side),(0,.061,0)),.026,BLACK,IRONWORK,7)
        m.rod(top,spar(.493,1,side),.015,STEEL,IRONWORK,6)
        _disk(m,-.449,3.711,.346*side-.04,.125,.08,DULL,BRASSWORK)
    m.box(-.449,3.714,0,.094,.112,.731,BLACK,METAL)
    # Paired sheaves, a suspended lifting block and four legs of the sling.
    _disk(m,2.776,4.647,-.168,.154,.34,BLACK,METAL,18)
    for side in (-1,1):
        m.rod((.593,1.985,.12*side),(2.787,4.762,.081*side),.014,DARK,IRONWORK,6)
        _disk(m,2.776,4.647,side*.19-.021,.12,.049,BRASS,BRASSWORK,16)
        _disk(m,2.776,4.647,side*.225-.029,.055,.062,OXIDE,METAL,10)
        m.rod((2.88,4.642,.083*side),(2.88,1.287,.064*side),.014,BLACK,IRONWORK,6)
    _disk(m,2.88,1.246,-.111,.136,.222,RUSSET,METAL)
    _disk(m,2.88,1.246,-.124,.06,.251,BLACK,METAL)
    _tube(m,[(2.88,1.179,0),(2.90,1.103,0),(2.858,1.046,0),(2.812,1.092,0)],.024,DULL,BRASSWORK)
    for x in (-1,1):
        for z in (-1,1):
            m.rod((2.859,1.062,0),(2.865+x*.369,.034,z*.311),.021,HEMP,0,6)
    _crate_at(m,2.865,.035,0,.73,.618,.627)
    return m


def _crate_at(m,x,y,z,w,h,d):
    """Cross-braced export crate. Faded ownership slash on the lid."""
    with m.at(x,y,z):
        m.box(0,h*.5,0,w,h,d,OAK,TIMBER)
        for s in (-1,1):
            for j in (0,1):
                m.box(s*(w/2-.027),j*h,0,.064,.041,d+.038,LIGHT_OAK,TIMBER)
                m.box(0,j*h-.006,s*(d/2-.022),w-.082,.041,.063,LIGHT_OAK,TIMBER)
            for t in (-1,1):
                m.box(s*(w/2-.014),h*.5,t*(d/2-.015),.069,h,.069,'b79567',TIMBER)
            m.beam((-w*.46,.045,s*(d/2+.018)),(w*.46,h-.045,s*(d/2+.018)),.033,'bd9365',TIMBER,.057)
        for s in (-1,1):m.box(0,h+.017,s*d*.31,w+.01,.027,.024,'473d34',METAL)
        m.box(w*.21,h+.006,d*.043,w*.192,.014,d*.261,'ceb58a')


def _crate():
    m=Mesh('harbor_crate')
    _crate_at(m,0,.022,0,.619,.488,.531)
    return m


def _barrel():
    m=Mesh('harbor_cask')
    _profile(m,0,0,0,[(0,.191),(.089,.207),(.291,.229),(.482,.217),(.591,.191)],OAK,TIMBER,12)
    for y,r in ((.029,.203),(.151,.224),(.424,.232),(.554,.211)):
        m.cyl(0,y,0,r,.035,'46433e',IRONWORK,12,caps=False)
    m.cyl(0,.59,0,.191,.014,DARK,IRONWORK,12)
    m.cyl(0,.604,0,.169,.008,LIGHT_OAK,TIMBER,12)
    m.cyl(.079,.612,0,.033,.018,DULL,BRASSWORK,7)
    return m


def _grain_sacks():
    """Three flour bags on a plank skid; curved cloth seams and a folded neck."""
    m=Mesh('harbor_grain')
    for x in (-.314,.314):m.box(x,.029,0,.076,.058,.696,WOOD,TIMBER)
    for i in (-1,0,1):m.box(0,.073,.221*i,.831,.061,.216,OAK,TIMBER)
    for x,y,z,turn,color in [(-.22,.102,.005,-.098,'ba9965'),(.207,.102,0,.056,'cfb17a'),(0,.316,0,pi*.5+.051,'d9c293')]:
        with m.at(x,y,z,turn):
            rings=[]
            for v,d in ((0,.67),(.045,.947),(.109,1),(.189,.98),(.235,.57)):
                arr=[]
                for i in range(12):
                    a=TAU*i/12
                    def soft(t):return math.copysign(abs(t)**.62,t)
                    arr.append((.196*d*soft(cos(a)),v+.008*sin(a*3.0),.31*d*soft(sin(a))))
                rings.append(arr)
            _loft(m,rings,color,0,True,False)
            _tube(m,rings[2]+rings[2][:1],.007,HEMP,0,4)
            m.rod((0,.145,.263),(0,.144,.336),.057,'c3a671',0,6,.026)
            m.rod((0,.147,.33),(0,.145,.368),.024,'c3a671',0,6,.049)
            m.box(0,.239,0,.167,.009,.032,'9e7448')
    return m


def _lighter():
    """A flat-bottomed grain lighter, sides pitched with coal tar and red oxide."""
    m=Mesh('harbor_lighter')
    stations=[(-2.036,.58,.039),(-1.916,.833,.027),(-1.484,.926,0),
              (1.417,.926,0),(1.869,.863,.021),(2.033,.581,.049)]
    def hull(sz,sx,y):return _hull(stations,sz,sx,y)
    _loft(m,[hull(.8,.88,-.23),hull(.967,.99,.126),hull(1,1,.412)],'45392e',TIMBER,False,True)
    _loft(m,[hull(1,1,.412),hull(1,1,.489)],OXIDE,METAL,False)
    _deck(m,hull(.933,.969,.289),hull(.977,.999,.406),'876244')
    for h,r,c in ((.191,.036,BLACK),(.481,.054,LIGHT_OAK)):
        g=hull(1,1,h)
        _tube(m,g+g[:1],r,c,0,5)
    for side in (-1,1):
        m.box(0,.526,side*.704,3.367,.278,.094,WOOD,TIMBER)
        m.box(side*1.661,.526,0,.091,.278,1.411,WOOD,TIMBER)
        for i in range(-2,3):
            m.box(.689*i,.344,.92*side,.058,.38,.049,BLACK,IRONWORK)
        for i in (-1,1):
            m.cyl(side*1.803,.434,i*.416,.071,.196,BLACK,IRONWORK,7)
            m.cyl(side*1.803,.621,i*.416,.094,.042,DULL,BRASSWORK,8)
    # Kedge and a folded tarpaulin cover the stern half.
    _rounded(m,-.959,.44,0,1.26,.395,1.301,.093,'865530',TIMBER)
    for i in range(8):
        x=-1.656+i*.174
        for side in (-1,1):
            a=(x,.646,side*.722)
            b=(x,.911,side*.621)
            c=(x,1.019,0)
            for u,v in ((a,b),(b,c)):
                m.face([u,add(u,(.184,.014,0)),add(v,(.184,.014,0)),v],
                       '526159',PLAIN,(0,.6,side))
        if i in (1,4,7):
            _tube(m,[(x,.467,-.746),(x,.934,-.652),(x,1.045,0),(x,.934,.652),(x,.467,.746)],.018,HEMP,0,6)
    for side in (-1,1):
        x=-1.656 if side<0 else -.246
        m.face([(x,.623,-.722),(x,.91,-.624),(x,1.022,0),(x,.91,.624),(x,.623,.722)],
               '47524b',0,(side,0,0))
    return m


def _lamp():
    """Gas standard, luminous centre 1.99 above the paving."""
    m=Mesh('lamp')
    _profile(m,0,0,0,[(0,.148),(.063,.14),(.081,.114),(.345,.102),(.432,.061),(.488,.076),
                        (.534,.049),(1.515,.034),(1.612,.064),(1.678,.045),(1.773,.126)],
             '2a4141',IRONWORK,8)
    for y,r in ((.079,.119),(.427,.076),(1.516,.057),(1.751,.125)):
        m.cyl(0,y,0,r,.027,DULL,BRASSWORK,8,caps=False)
    m.cyl(0,1.776,0,.148,.057,BLACK,IRONWORK,6)
    m.cyl(0,1.834,0,.111,.315,'fff1c9',LAMP,6,.162)
    for j in range(6):
        a=pi*j/3
        m.beam((.112*cos(a),1.826,.112*sin(a)),(.165*cos(a),2.16,.165*sin(a)),.018,BLACK,IRONWORK)
    _profile(m,0,2.146,0,[(0,.179),(.043,.204),(.156,.07),(.183,.064)],'2c4343',IRONWORK,6)
    m.cyl(0,2.325,0,.034,.091,DULL,BRASSWORK,6,.006)
    return m


def _bollard():
    m=Mesh('harbor_bollard')
    m.box(0,.027,0,.232,.054,.232,BLACK,IRONWORK)
    _profile(m,0,.052,0,[(0,.101),(.048,.086),(.216,.066),(.242,.107),(.28,.096)],
             '2e3735',IRONWORK,10)
    m.cyl(0,.299,0,.099,.035,BUFF,ENAMEL,10,.089)
    return m


def _jetty(m,river_x,wall_x,start,end,deck,n,handrail=False):
    """Trestles follow the piling locations, supporting separate transverse planks."""
    rng=random.Random(712+int(start*10))
    width=abs(wall_x-river_x)
    center=(wall_x+river_x)*.5
    s=1 if wall_x>river_x else -1
    length=end-start
    for t in (.136,width*.5,width-.155):
        m.box(river_x+s*t,deck-.147,start+length*.5,.145,.21,length+.08,WOOD,TIMBER)
    planks=round(length/.216)
    for i in range(planks):
        h=length/planks
        m.box(center,deck-.046,start+(i+.5)*h,width+rng.uniform(-.018,.022),.092,
              h-.007,tint('8c704f',rng.uniform(.81,1.21)),TIMBER)
    posts=[]
    for i in range(n+1):
        z=start+.09+(length-.18)*i/n
        x=river_x-.027*s
        m.cyl(x,-1.768,z,.124,deck+1.912,WOOD,TIMBER,8,.111)
        m.cyl(x,deck+.126,z,.121,.044,BLACK,IRONWORK,8)
        for y in (deck-.436,deck-.039):m.cyl(x,y,z,.131,.059,BLACK,IRONWORK,8)
        m.box(center,deck-.275,z,width+.093,.117,.195,'563d2b',TIMBER)
        m.beam((x,-.944,z),(center,deck-.336,z),.102,WOOD,TIMBER,.124)
        m.rod((x-.119*s,deck-.297,z),(x-.153*s,deck-.297,z),.032,BRASS,BRASSWORK,7)
        if handrail:
            m.cyl(x,deck+.134,z,.029,.407,BLACK,IRONWORK,7)
            m.cyl(x,deck+.486,z,.058,.068,BRASS,BRASSWORK,7)
            posts.append((x,deck+.488,z))
    for a,b in zip(posts,posts[1:]):_cable(m,a,b,.109,.017,'524337',6,PLAIN)
    # Low timber rubbing strake. Leave the river-side faces dark and wet.
    m.box(river_x-s*.123,deck-.219,start+length*.5,.119,.154,length,'4f3f31',TIMBER)


def _pier(p):
    m=p.m
    deck=.168
    _jetty(m,3.632,5.643,-13.414,1.358,deck,8)
    _jetty(m,-4.175,-5.685,7.606,15.564,deck,4,True)
    # Stone hatch covers at the step down to the old pier.
    for x in (-5.688,5.688):
        for z in ((8.884,14.082) if x<0 else (-10.916,-4.316,.304)):
            m.box(x*.947,.269,z,.41,.112,1.32,GRANITE,MORTAR)
    p.put('harbor_tug',2.11,p.water,-6.55,pi/2)
    p.put('harbor_lighter',2.102,p.water,-.728,pi/2)
    p.put('harbor_derrick',4.614,deck,-1.537,pi+.201)
    p.steam.append([2.11,p.water+3.239,-5.51,.256])
    p.lights.append([2.464,p.water+2.422,-8.114,1.48,.69])
    # Eyes of the mooring lines stop exactly at the bollard throats.
    for z in (-11.748,-9.822,-3.236,1.003):
        p.put('harbor_bollard',3.911,deck,z)
    for a,b in [((2.57,p.water+.786,-9.056),(3.911,.365,-9.822)),
                ((2.57,p.water+.771,-4.016),(3.911,.365,-3.236)),
                ((2.52,p.water+.611,-2.531),(3.911,.365,-3.236)),
                ((2.52,p.water+.611,1.072),(3.911,.365,1.003))]:
        _cable(m,a,b,.096,.026,HEMP,9)
    for s in (-1,1):
        stern=(2.11+s*.431,p.water+.706,-3.494)
        bow=(2.102+s*.418,p.water+.607,-2.762)
        _cable(m,(2.11+s*.46,p.water+.741,-4.021),stern,.011,.022,'967652',3)
        _cable(m,stern,bow,.142,.022,'967652')
        _cable(m,bow,(2.102+s*.416,p.water+.614,-2.53),.008,.022,'967652',2)
    # Cargo in the uncovered forward bay of the lighter.
    for x,z in [(1.784,-1.283),(2.415,-1.283),(1.784,-2.018),(2.415,-2.018)]:
        p.put('harbor_grain',x,p.water+.446,z,pi/2,.852)
    p.put('harbor_grain',2.129,p.water+.861,-1.969,pi*.49,.77)
    _coil(m,3.959,deck,-10.414,.192,4)
    _coil(m,4.372,deck,-3.166,.263,4)
    # Nonuniform stacking and a clear route for the porter on the quay.
    stack=[(5.104,-12.828,.034,2),(4.436,-12.882,-.014,1),(5.065,-12.249,.108,1),
           (5.123,-7.264,.023,2),(5.059,-6.662,-.03,1),(4.402,-7.213,-.043,1),
           (4.998,-4.887,.057,1),(4.946,.588,-.128,2)]
    for x,z,angle,rows in stack:
        for i in range(rows):p.put('harbor_crate',x,deck+i*.554,z,angle+i*.072)
    for x,z in ((4.129,-12.208),(4.629,-11.754),(4.162,-11.493),(4.901,-8.033),
                (4.355,-6.613),(4.424,-4.809),(4.647,-4.358),(4.091,.624)):
        p.put('harbor_cask',x,deck,z)
    for x,z,a in ((4.951,-9.062,.082),(5.139,-9.851,-.024),(4.117,-8.883,pi/2),
                  (4.051,-5.667,-.121),(4.967,-5.617,-.074),(4.977,-3.318,.004)):
        p.put('harbor_grain',x,deck,z,a,.93)
    p.put('harbor_grain',5.119,deck+.508,-9.552,.041,.859)
    for x,z in [(3.84,-13.144),(3.863,-7.74),(3.858,-.246),(-4.432,7.817),(-4.414,15.369)]:
        p.lamp(x,z,deck)




def _culvert():
    """Dressed stone arch. Feet in the water, local +Z faces out from the wall."""
    m=Mesh('harbor_culvert')
    spring=.492
    def pt(i,r,z):
        a=i*pi/13
        return (r*cos(a),spring+r*sin(a),z)
    opening=[(-.493,-.115,.019),(.493,-.115,.019)]+[pt(i,.493,.019) for i in range(14)]
    m.face(opening,'151b1a',PLAIN,Z)
    for i in range(13):
        r=.737 if i==6 else .681
        h=.193 if i==6 else .154
        c=['877d69','908570','9f927c','918570'][i%4]
        if i==6:c='c5a982'
        front=[pt(i+.027,.486,h),pt(i+.972,.486,h),pt(i+.972,r,h),pt(i+.027,r,h)]
        back=[(x,y,-.026) for x,y,z in front]
        m.face(front,c,PLASTER,Z)
        for j in range(4):
            v=mix(front[j-1],front[j],.5)
            m.face([front[j-1],front[j],back[j],back[j-1]],tint(c,.78),PLASTER,
                   sub(v,average(front)))
    for sign in (-1,1):
        m.box(sign*.578,.156,.086,.186,.658,.168,GRANITE,STONE)
        m.box(sign*.578,.473,.095,.231,.086,.192,'ab9881',PLASTER)
    for i in range(-4,5):
        h=spring+sqrt(.495**2-(i*.106)**2)
        m.cyl(i*.106,-.02,.101,.021,h+.035,BLACK,IRONWORK,6)
    m.box(0,.319,.105,1.017,.049,.065,IRON,IRONWORK)
    return m


def average(pts):
    return tuple(sum(v[j] for v in pts)/len(pts) for j in range(3))


def _fence():
    """A 1.88 unit bay of railings, with the midpoint deliberately left open."""
    m=Mesh('harbor_fence')
    for x in (-.909,.909):
        m.box(x,.243,0,.062,.483,.064,IRON,IRONWORK)
        m.box(x,.062,0,.105,.124,.107,NAVY,IRONWORK)
        m.cyl(x,.471,0,.049,.081,DULL,BRASSWORK,6,.009)
    for y in (.134,.432):
        m.box(0,y,0,1.835,.026,.031,BLACK,IRONWORK)
    for x in (-.675,-.449,-.224,0,.224,.449,.675):
        m.box(x,.271,0,.019,.316,.021,IRON,METAL)
    for x in (-.678,.678):
        m.beam((x,.136,.01),(x*.656,.289,.01),.017,DULL,METAL)
        m.beam((x,.431,.01),(x*.656,.289,.01),.017,DULL,METAL)
    return m


def _jetty_bench():
    m=Mesh('harbor_bench')
    for x in (-.38,.38):
        m.box(x,.234,0,.048,.054,.323,BLACK,IRONWORK)
        m.beam((x,.015,.134),(x,.249,-.046),.039,IRON,METAL)
        m.beam((x,.02,-.14),(x,.243,.081),.042,IRON,METAL)
        m.beam((x,.233,-.107),(x,.531,-.184),.037,IRON,METAL)
        m.box(x,.367,.017,.049,.022,.291,'304842',METAL)
        m.box(x,.298,.14,.033,.149,.036,IRON,IRONWORK)
    for i in (-1,0,1):m.box(0,.266,i*.082,.969,.027,.073,'94512d',TIMBER)
    for i in (0,1):m.box(0,.406+i*.078,-.129-i*.016,.968,.068,.029,'a0633a',TIMBER)
    return m


def _rescue_post():
    m=Mesh('harbor_rescue')
    m.box(0,.506,0,.072,1.027,.067,OXIDE,METAL)
    m.box(0,.963,0,.472,.059,.084,IVORY,ENAMEL)
    m.box(0,.287,0,.337,.08,.086,IVORY,ENAMEL)
    m.box(0,.042,0,.173,.084,.171,BLACK,IRONWORK)
    _buoy(m,0,.631,.104,.288)
    _tube(m,[(-.096,.852,.107),(-.024,.98,.062),(.024,.98,.062),(.094,.852,.107)],.012,HEMP,0,5)
    return m


def _mailbox():
    m=Mesh('harbor_pillarbox')
    _profile(m,0,0,0,[(0,.166),(.081,.167),(.126,.139),(.242,.133),(.271,.15)],BLACK,IRONWORK,10)
    _profile(m,0,.245,0,[(0,.145),(.506,.138),(.541,.151),(.577,.158)],'ac3224',PAINTED,14)
    m.cyl(0,.811,0,.183,.045,BLACK,IRONWORK,14)
    m.cyl(0,.851,0,.161,.069,'9d3521',PAINTED,14,.071)
    m.box(0,.708,.142,.192,.056,.018,BLACK,IRONWORK)
    m.box(0,.738,.164,.224,.015,.063,'983528',METAL)
    m.box(0,.563,.147,.119,.155,.021,DULL,BRASSWORK)
    m.box(0,.572,.161,.094,.119,.015,IVORY,ENAMEL)
    for i in range(3):m.box(0,.587-.024*i,.173,.067,.008,.008,OXIDE)
    return m


def _luggage():
    """A pair of leather cases, with corner protectors, handle and straps."""
    m=Mesh('harbor_cases')
    for y,w,h,d,angle,c in [(0,.535,.212,.323,.053,'774e30'),(.22,.418,.167,.287,-.093,'4f3a2f')]:
        with m.at(0,y,0,angle):
            _rounded(m,0,.001,0,w,h,d,.024,c,TIMBER)
            _rounded(m,0,h*.715,0,w+.011,.019,d+.012,.029,'412c24',PLAIN)
            for s in (-1,1):
                m.box(w*.31*s,.51*h,0,.024,h+.018,d+.012,'ac7741',PLAIN)
                m.box(w*.31*s,.62*h,d*.5+.013,.055,.053,.018,DULL,BRASSWORK)
                m.box(w*.11*s,h*.569,d*.5+.018,.017,.021,.046,BLACK,IRONWORK)
            m.box(0,h*.579,.5*d+.041,w*.231,.018,.016,BLACK,IRONWORK)
    return m


def _dray():
    """Two tanged shafts, heavy spoked wheels and sprung bed for goods porters."""
    m=Mesh('harbor_dray')
    m.box(0,.284,0,.081,.089,.976,BLACK,IRONWORK)
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            _wheel(m,0,.284,.426,.267,0,'a57546',10)
            m.box(-.111*side,.349,.278,1.209,.069,.063,WOOD,TIMBER)
            for j in range(3):
                m.box(-.105*side,.463+.096*j,.315,1.031,.085,.046,'955c36',TIMBER)
            for x in (-.564,-.11,.35):
                m.box(x*side,.537,.354,.044,.355,.041,'554739',IRONWORK)
            m.beam((-.53*side,.365,.22),(.981*side,.547,.291),.052,LIGHT_OAK,TIMBER)
            m.beam((.781*side,.521,.289),(1.081*side,.56,.303),.061,BLACK,IRONWORK)
            m.box(-.495*side,.183,.226,.043,.362,.054,IRON,METAL)
    m.box(-.117,.396,0,1.124,.048,.619,LIGHT_OAK,TIMBER)
    m.box(-.622,.535,0,.062,.249,.649,WOOD,TIMBER)
    return m


def _quay(p):
    m=p.m
    # Wet marks and granite coping joints following the old abutments.
    for side in (-1,1):
        for j in range(-17,20):
            if abs(j-4)<2:continue
            m.box(5.858*side,.294,j,.72,.007,.018,'6a5f52',PLAIN)
            if j%2:
                m.box(5.528*side,.22,j,.361,.167,.61,'988570',PLASTER)
        for z in ((-14,-8,-2,0,16) if side==-1 else (-16,6,10,14)):
            p.put('harbor_culvert',side*5.546,-1.112,z,-side*pi/2)
        centres=(-16,-14,-12,-10,-8,-4,-2,0,1.88,6.4,16.6,18.47) if side==-1 else (-16,-14,1.864,6.4,8.27,10.14,13.45,15.32,17.19)
        for z in centres:p.put('harbor_fence',5.765*side,.296,z,pi/2)
        for z in ((-5.977,) if side==-1 else (11.762,)):
            xx=5.293*side
            for s in (-1,1):
                _tube(m,[(xx,-1.314,z+.179*s),(xx,.459,z+.179*s),
                         (5.414*side,.586,z+.179*s),(5.578*side,.584,z+.179*s),(5.746*side,.305,z+.179*s)],
                      .021,IRON,IRONWORK,6)
            for j in range(10):m.box(xx,.408-j*.168,z,.039,.032,.378,STEEL,METAL)
    # Rope-railed gangboard from wharf to the tug's side gate.
    gang_top=(3.648,.21,-6.326)
    gang_low=(2.991,-.489,-6.326)
    m.beam(gang_top,gang_low,.331,OAK,TIMBER,.039)
    for i in range(8):m.box(*mix(gang_top,gang_low,(i+.38)/8),.11,.031,.397,LIGHT_OAK,TIMBER)
    for side in (-1,1):
        for point in (gang_top,gang_low):m.cyl(*add(point,(0,0,.172*side)),.013,.306,IRON,IRONWORK,6)
        _cable(m,add(gang_top,(0,.302,.172*side)),add(gang_low,(0,.302,.172*side)),.053,.013,HEMP)
    # South promenade for the night shift and river safety equipment.
    for z in (9.76,12.733):p.put('harbor_bench',-5.096,.168,z,pi/2)
    for x,y,z,a in [(-4.228,.168,10.941,pi/2),(-5.805,.297,-5.359,.11),
                    (5.764,.297,12.682,-pi/2),(3.846,.168,-8.364,-pi/2)]:
        p.put('harbor_rescue',x,y,z,a)
    for x,z in [(-5.128,8.196),(-5.163,8.742),(-5.061,14.969)]:p.put('harbor_cask',x,.168,z)
    _coil(m,-4.819,.168,14.506,.268)
    p.put('harbor_crate',-4.528,.168,14.979,-.082,.739)


def _streets(p):
    # A few clusters, not a regular scatter. Keep both rails and the platform edge free.
    for x,z,turn,sc in [(-19.645,1.427,-.035,.689),(-19.132,1.426,.046,.664),
                        (-10.154,1.704,.196,.83),(-9.561,1.758,-.058,1.021)]:
        p.put('harbor_cases',x,.275,z,turn,sc)
    p.put('harbor_dray',-11.953,.275,1.858,.012,.733)
    p.put('harbor_cases',-12.066,.583,1.858,pi,.902)
    p.put('harbor_pillarbox',-8.702,.275,1.691,pi*.495)
    p.put('harbor_pillarbox',-13.021,.033,-4.752,pi)
    p.put('harbor_pillarbox',9.026,.031,8.016,pi)
    # The first dispatch of flour for the station. Both wheels stand at street height.
    for x,y,z,t in [(8.082,.032,-2.533,-pi/2),(-7.892,.033,-7.822,pi/2),
                    (17.943,.031,7.877,.025),(-17.965,.031,-5.313,pi+.019)]:
        sz=.937 if abs(x)<9 else .691
        p.put('harbor_dray',x,y,z,t,sz)
        p.put('harbor_grain',x-sz*.118*cos(t),y+.42*sz,z+sz*.118*sin(t),t,sz*.804)
    for x,z,a in [(8.956,-3.934,pi/2),(8.959,-3.254,pi/2),(8.996,-2.546,pi/2),
                  (8.975,-1.00,pi/2),(8.956,-.316,pi/2),(8.921,.386,pi/2)]:
        p.put('harbor_grain',x,.015,z,a,.758)
    for x,z in [(9.043,1.126),(9.071,1.709),(16.637,1.201),(17.136,1.35),
                (-8.913,-4.423),(-9.486,-4.346),(-10.861,-8.939)]:
        p.put('harbor_cask',x,0,z)
    for x,z,t in [(-10.102,-4.308,.083),(-10.129,-8.973,-.08),
                  (-10.114,-9.557,.036),(17.747,1.098,.286)]:
        p.put('harbor_crate',x,0,z,t)
    for x,z in ((-20.852,-4.906),(-8.884,-5.042),(19.818,8.112),(-19.031,8.101)):
        p.lamp(x,z,.028)

def library():
    """One entry per model; lamp replaces the simple kit's lamp."""
    return [_lamp(),_tug(),_lighter(),_crane(),_bollard(),_barrel(),_crate(),
            _grain_sacks(),_culvert(),_fence(),_jetty_bench(),_rescue_post(),
            _mailbox(),_luggage(),_dray()]


def dress(p):
    """Place the bonded pier, promenade and station baggage. No RNG side effects."""
    _pier(p)
    _quay(p)
    _streets(p)
