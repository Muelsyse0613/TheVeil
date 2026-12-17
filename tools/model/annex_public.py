"""The state reserves. Brass emblems recur across sites but their plant differs:
bucket elevators and paired stave bins, versus a gantry with a coal hopper.
"""
from annex_kit import *
from annex_blocks import scaffold, _goods_jib
from colliery import _spoil


def warrant(m,x,y,z,kind='food',size=1):
    """An enamel warrant with ears of barley or the crossed picks of the pits."""
    with m.at(x,y,z,size=size):
        for radius,depth,colour,material in [(.472,.037,FERRO,IRONWORK),(.436,.061,RIM,BRASSWORK),
                (.396,.079,LACQUER if kind=='food' else MULBERRY,ENAMEL)]:
            h._profile(m,0,0,depth-.045,radius,.063,28,colour,material)
        h._hoop(m,0,0,.101,.363,.014,GOLD,BRASSWORK,24)
        for s in EDGES:
            if kind=='food':
                a,b=(s*.12,-.247),(-s*.109,.246)
                h._stroke(m,a,b,.116,.025,GOLD,BRASSWORK)
                for j in range(5):
                    t=j*.042
                    u=-s*(.018+.46*t)
                    for q in EDGES:
                        k=(u+.048*q,.071+t)
                        h._stroke(m,(u,.004+t),k,.121,.024,RIM,BRASSWORK)
                        h._stroke(m,k,(k[0]-.021*s,k[1]+.053),.124,.009,GOLD,BRASSWORK)
            else:
                h._stroke(m,(-s*.19,-.214),(s*.179,.233),.116,.035,GOLD,BRASSWORK)
                h._stroke(m,(s*.251,.089),(s*.14,.227),.121,.058,GOLD,BRASSWORK)
                h._stroke(m,(s*.14,.227),(0,.274),.121,.031,GOLD,BRASSWORK)
            h._profile(m,s*.421,0,.099,.023,.02,8,HONEY,PLASTER)


def _rack(m,w,d):
    foundation(m,w,d,-.019,.309)
    for side in EDGES:
        m.box(0,-.017,d*.49*side,w+.018,.087,.092,LIME,STONE)
        for j in range(5):
            m.box(2.906*side,.037,(j-2)*.926,.114,.113,.911,SAND,STONE)
    m.walk((-2.446,.033,2.071),(2.517,.033,2.071))


def _slat_bin(m,x,z,index):
    with m.at(x,0,z):
        n=20
        r=.803
        y=3.706+.343*index
        m.cyl(0,.014,0,.897,.395,SAND,STONE,n)
        m.cyl(0,.351,0,.904,.074,LIME,PLASTER,n)
        for i in range(n):
            a,b=i*TAU/n,(i+1)*TAU/n
            u,v=(r*sin(a),r*cos(a)),(r*sin(b),r*cos(b))
            m.face([(u[0],.424,u[1]),(v[0],.424,v[1]),(v[0],y,v[1]),(u[0],y,u[1])],
                   tint('a97647',.946+.136*sin(i*8.226)),TIMBER,(u[0],0,u[1]),(.649,.629,.95,.98))
            m.beam((u[0],.424,u[1]),(u[0],y,u[1]),.031,OAK,TIMBER)
            top=(.053*sin(a),y+.739,.053*cos(a))
            m.beam((u[0]*1.097,y+.089,u[1]*1.097),top,.024,MOSS,METAL)
        for j in range(6):
            dy=.451+j*(y-.536)/5
            m.cyl(0,dy,0,r+.058,.081 if j%5 else .136,FERRO,IRONWORK,n,caps=False)
            if j%5:
                h._profile(m,0,dy+.042,r+.036,.026,.044,7,RIM,BRASSWORK)
        m.cyl(0,y,0,.927,.104,SEA,METAL,n)
        m.cyl(0,y+.098,0,.927,.647,GREEN if index else PEWTER,ROOF,n,.131)
        m.cyl(0,y+.707,0,.146,.164,FERRO,METAL,12)
        m.cyl(0,y+.869,0,.19,.087,RIM,BRASSWORK,12,.055)
        h._pipe(m,[(0,y+.797,0),(-.104,y+.981,0),(-math.copysign(1.031,x),5.344,0)],
                .094,'92714d',METAL,9,collars=True)


def _loft(m):
    w,d=2.417,3.064
    m.box(0,2.614,0,w-.166,5.219,d-.198,'884b37',MASONRY,.627)
    for q in EDGES:
        with m.at(z=q*d/2,rot=pi if q<0 else 0):
            h._opening(m,w,2.81,.761,.337,1.868,RUSSET,True,False,LIME,.117,12,True)
            with m.at(y=.324,z=.017):h._sliding_door(m,1.449,1.469,SEA)
            for side in EDGES:
                utility(m,side*.989,1.736,.065,.0,.887)
                with m.at(x=side*1.108):
                    m.box(0,2.633,.014,.19,5.234,.287,OXIDE,MASONRY)
                    for v,c,b in [(.32,SAND,.498),(.643,HONEY,.082),(2.842,LIME,.139),(4.416,LIME,.109),(5.02,HONEY,.154)]:
                        m.box(0,v,.097,.253,b,.213,c,PLASTER)
            for j in (-1,0,1):
                with m.at(j*.672,2.844,0):
                    h._opening(m,.684,1.549,.21,.197,1.056,'974c38',j!=1,False,HONEY,.059,7)
            h._panel(m,0,4.86,.002,w,1.026,RUSSET,MASONRY)
            vents(m,0,4.843,.012,1.678,.567,6)
            for v,t,c in [(2.811,.09,HONEY),(4.399,.063,HONEY),(4.518,.076,LIME),(5.213,.14,HONEY)]:
                m.box(0,v,.068,w+.131,t,.148,c,PLASTER)
            h._frieze(m,0,5.12,.119,2.011,.168,.179)
            warrant(m,0,5.729,.091,'food',.779)
            for j in range(2):
                m.box(0,.166-.074*j,.269+.328*j,1.926+.082*j,.343-.146*j,.396,SAND,STONE)
        with m.at(x=q*w*.5,rot=q*pi/2):
            h._panel(m,0,2.633,.009,d,5.272,RUSSET,MASONRY)
            for y in (.508,2.806,4.422,5.171):
                m.box(0,y,.029,d+.074,.121,.116,LIME,PLASTER)
            for x in (-1.21,0,1.21):
                h._sash(m,x,4.806,.038,.434,.544,x==0,SAND,1,1)
    gable(m,w,d,5.276,1.081,RUSSET,SLAG,GREEN,.108)
    for side in EDGES:
        h._pinnacle(m,0,6.321,side*1.586,.893)
    # Light vents above the elevator head.
    m.box(0,6.244,0,.428,.326,2.05,LACQUER,METAL)
    m.box(0,6.433,0,.559,.071,2.17,PEWTER,METAL)
    for i in range(8):m.box(0,6.353,(i-3.5)*.244,.472,.117,.04,SEA,PAINTED)


def granary():
    m=Pattern('reservegrain')
    _rack(m,6.141,4.769)
    with m.at(z=-.363):
        _loft(m)
        for side in EDGES:
            for j in (0,1):
                _slat_bin(m,side*2.064,.641-1.653*j,j)
            # A narrow work deck ties the drying bins to the headhouse.
            m.box(side*2.601,4.594,-.068,.373,.092,2.967,LEAD,METAL)
            rail(m,(side*2.781,4.633,-1.53),(side*2.781,4.633,1.401),.361)
            m.box(side*1.802,4.593,1.264,1.321,.091,.381,LEAD,METAL)
            for j in (-1.113,1.281):
                m.beam((side*2.638,3.584,j),(side*2.637,4.567,j),.061,FERRO,IRONWORK)
                m.beam((side*2.713,3.681,j),(side*2.426,4.584,j),.054,FERRO,IRONWORK)
            rail(m,(side*1.243,4.641,1.432),(side*1.871,4.641,1.432),.351)
            rail(m,(side*2.259,4.641,1.432),(side*2.781,4.641,1.432),.351)
            rungs(m,side*2.063,1.547,.384,4.947,.31)
            for y in (1.021,2.381,3.651):
                m.box(side*2.063,y,1.466,.346,.061,.211,FERRO,METAL)
    for side in EDGES:
        for i in range(2):
            x=side*(1.774+.637*i)
            m.add_prop('harbor_grain',x,.027,1.504,-.111+.057*i,.692)
            if i==0:m.add_prop('harbor_grain',x,.412,1.496,.094,.564)
        m.add_prop('harbor_crate',side*1.973,.019,-1.997,.107,.54)
    return m


def _hopper(m):
    """Flanged funnel, fire doors and cable guide on the loading face."""
    for j in range(4):
        x=(j-1.5)*1.133
        for s in EDGES:
            a,b=(x+s*.497,1.311,1.081),(x+s*.312,.805,1.424)
            m.beam(a,b,.065,RUST,IRONWORK)
            m.box(x+.291*s,.484,1.411,.082,.62,.086,FERRO,IRONWORK)
        m.face([(x-.491,1.321,1.079),(x+.491,1.321,1.079),
                (x+.344,.783,1.438),(x-.344,.783,1.438)],'575451',IRONWORK,(0,.3,1))
        m.box(x,.589,1.399,.661,.554,.067,FERRO,IRONWORK)
        for k in range(4):m.box(x,.401+k*.115,1.448,.599,.072,.054,LEAD,METAL)
        m.box(x,.303,1.477,.746,.062,.121,RUST,IRONWORK)
        handwheel(m,x,.739,1.606,.129)
        for s in EDGES:
            m.box(x+.442*s,.679,1.229,.105,1.189,.152,FERRO,IRONWORK)
    m.box(0,.609,.851,4.68,1.211,.726,'504138',STONE)
    m.box(0,1.336,1.119,4.932,.231,.23,'634435',TIMBER)
    m.box(0,1.529,1.156,4.977,.119,.101,FERRO,METAL)
    for i in range(15):
        h._profile(m,(i-7)*.333,1.334,1.238,.031,.03,6,SAND,METAL)


def _bunker_bin(m):
    m.box(.512,.824,-.202,4.004,1.621,2.512,'553f33',TIMBER)
    for s in EDGES:
        m.box(.473,1.391,-.196+1.242*s,4.061,1.033,.114,WOOD,TIMBER)
        for n in range(4):
            m.box(.473,1.068+n*.227,-.196+1.25*s,4.064,.179,.139,tint(OAK,.73+.081*n),TIMBER)
        for i in range(6):
            x=-1.587+i*.822
            m.box(x,1.414,-.196+1.337*s,.087,1.123,.088,FERRO,IRONWORK)
            for y in (.943,1.841):
                h._profile(m,x,y,(-.196+1.399*s),.025,.023,7,RIM,METAL)
        m.box(.473,1.973,-.196+1.26*s,4.114,.144,.176,RUST,METAL)
        m.box(.473+1.991*s,1.681,-.196,.117,.489,2.467,WOOD,TIMBER)
        m.box(.473+1.991*s,1.99,-.196,.151,.143,2.638,RUST,METAL)
    m.box(.48,1.8,-.193,3.986,.29,2.361,'2b2e32',METAL)
    for i in range(2):
        _spoil(m,-.413+1.814*i,1.956,-.186,2.096,2.182,.834 if i==0 else .604,9168+317*i,19)
    for i in range(6):
        m.box(.473+(i-2.5)*.726,.474,-1.472,.167,1.063,.171,FERRO,IRONWORK)


def _hoist(m):
    # Brick hoist-house, plate girder supports and drive shaft.
    with m.at(-2.091,0,-.23):
        m.box(0,1.67,0,1.426,3.326,2.75,'874532',MASONRY,.581)
        for q in EDGES:
            with m.at(z=q*1.379,rot=pi if q<0 else 0):
                h._door(m,0,.031,SEA,False,HONEY)
                h._sash(m,0,2.518,.024,.823,.739,True,SAND,2,2,1)
                for side in EDGES:
                    m.box(side*.668,1.567,.04,.143,3.065,.146,RUSSET,MASONRY)
                    for y in [.255,1.473,2.985]:
                        m.box(side*.666,y,.058,.209,.139,.21,SAND,PLASTER)
            with m.at(x=q*.718,rot=q*pi/2):
                for s in EDGES:
                    h._sash(m,s*.617,1.628,.02,.709,1.483,True,SAND,2,1)
                    vents(m,s*.631,.38,.04,.486,.261,3)
        for y,w,t in [(0.107,1.602,.183),(3.079,1.567,.12),(3.191,1.653,.09)]:
            m.box(0,y,0,w,t,2.885,LIME,PLASTER)
        for s in EDGES:
            with m.at(x=s*.638):
                for t in EDGES:
                    m.box(0,4.266,1.013*t,.139,2.183,.148,OXIDE,IRONWORK)
                    m.beam((0,3.296,t*1.004),(0,4.998,-t*.984),.077,LEAD,IRONWORK)
                m.box(0,4.792,0,.214,.128,2.227,FERRO,IRONWORK)
                m.box(0,5.358,0,.207,.109,2.377,SEA,PAINTED)
        m.box(0,3.347,0,1.621,.108,2.791,LEAD,METAL)
        m.rod((0,4.194,-1.31),(0,4.194,1.351),.092,FERRO,METAL,12)
        for s in EDGES:
            m.box(0,4.148,1.003*s,1.374,.121,.133,RUST,IRONWORK)
            m.box(0,5.222,1.003*s,1.514,.147,.164,RUST,IRONWORK)
        m.rotor('annex_capstan',0,4.194,1.289,.31,size=.873)
        m.rotor('annex_capstan',0,4.194,-1.207,.31,pi,.861)
        with m.at(rot=pi/2):gable(m,2.108,1.613,5.361,.442,'523c2e','4d5353',SEA,.129)
        for s in EDGES:utility(m,s*.563,1.332,1.417,0,.78)
        warrant(m,-.037,1.723,1.478,'coal',.548)


def _gantry(m):
    for s in EDGES:
        # Inclined belt on open lattice trestles.
        z=-.764+.433*s
        for y in (3.246,3.963):
            m.beam((-1.551,y+.478,z),(2.829,y,z),.129,RUST,IRONWORK,.084)
        for n in range(8):
            t=n/8
            x=-1.563+4.394*t
            y=3.723-.478*t
            u=1 if n%2 else 0
            m.beam((x,y+.716*u,z),(x+.548,y-.06+.716*(1-u),z),.074,FERRO,IRONWORK)
            if n%2==0:
                m.box(x,y+.361,z,.087,.737,.074,OXIDE,IRONWORK)
        m.beam((2.517,3.246,z),(2.808,.137,z),.133,RUST,IRONWORK)
        m.beam((2.687,2.083,z),(1.634,3.361,z),.087,FERRO,METAL)
        m.box(2.812,.162,z,.342,.323,.394,SAND,STONE)
    m.beam((-1.551,3.958,-.764),(2.759,3.489,-.764),.713,SOOT,IRONWORK,.083)
    for j in range(14):
        x=-1.329+.292*j
        m.box(x,3.985-j*.032,-.764,.048,.108,.674,LEAD,IRONWORK)
    for s in EDGES:
        rodline(m,(-1.597,3.957,-.763+s*.271),(2.746,3.482,-.763+s*.271),.036,FERRO)
    m.rod((2.752,3.495,-1.216),(2.752,3.495,-.305),.19,FERRO,IRONWORK,12)
    m.box(2.628,3.584,-.763,.548,.26,.834,RUST,IRONWORK)
    for x in (.43,1.278):
        rodline(m,(x,3.615,-.348),(x,2.573,-.33),.017,FERRO)
        m.box(x,3.555,-.348,.193,.121,.163,LEAD,METAL)
    m.box(.851,2.598,-.344,.953,.089,.166,RUST,METAL)
    for i in EDGES:
        m.beam((.851,2.606,-.344),(.851+i*.392,2.211,-.344),.067,FERRO,IRONWORK)
    m.box(2.813,3.624,-.764,.106,.788,.993,OXIDE,IRONWORK)
    for s in EDGES:m.beam((2.638,3.506,-.312),(2.649,3.566,-.05+.149*s),.062,LEAD,METAL)
    utility(m,2.646,3.189,-.308,0,.871)


def bunker():
    m=Pattern('reservecoal')
    _rack(m,6.141,4.769)
    _bunker_bin(m)
    with m.at(x=.294,size=.897):_hopper(m)
    _hoist(m)
    _gantry(m)
    for i in range(2):crate(m,2.014+.497*i,.013,1.681,.372,.347,.309,.081+.226*i)
    rungs(m,2.667,-.051,.241,3.847,.294)
    return m


def stage(coal):
    """Reserve construction. Build partial bins or the masonry elevator first."""
    m=Pattern('coalwork' if coal else 'grainwork')
    _rack(m,6.141,4.769)
    if coal:
        m.box(-2.072,.908,-.334,1.522,1.801,2.682,OXIDE,MASONRY)
        with m.at(-2.068,0,1.127):scaffold(m,1.702,.526,2,.709)
        for s in EDGES:
            for j in range(4):
                m.box(-1.071+j*1.174,.886,s*1.114-.31,.152,1.747,.166,WOOD,TIMBER)
            m.box(.664,.344,s*1.114-.31,3.831,.479,.129,OAK,TIMBER)
        for j in range(6):
            m.box(.651,.071+j*.126,-.37,3.262,.12,.937,tint(RUST,.717+.094*j),IRONWORK)
        for s in EDGES:
            with m.at(2.471,0,-.324,s*.227):scaffold(m,1.004,.366,1,.659)
    else:
        for s in EDGES:
            for j in range(2):
                x=2.01*s
                z=.441-j*1.627
                m.cyl(x,0,z,.854,.341,SAND,STONE,14)
                for i in range(8):
                    u=i*TAU/8
                    height=1.327+.288*s+.673*j+.071*sin(i*1.201)
                    m.cyl(x+sin(u)*.656,.331,z+cos(u)*.656,.056,height,OAK,TIMBER,6)
                m.cyl(x,.313,z,.773,.787,OAK,TIMBER,15)
                m.cyl(x,1.111,z,.789,.09,FERRO,METAL,15)
        m.box(0,.749,-.359,2.186,1.471,2.608,RUSSET,MASONRY)
        for s in EDGES:
            m.box(s*.918,2.122,-.361,.354,1.352,2.608,OXIDE,MASONRY)
        with m.at(z=1.149):scaffold(m,2.389,.633,3,.812)
    for j in range(4):
        m.box(-.347,.083+.122*j,1.511,1.786,.114,.423,tint(ASH,.71+.087*j),TIMBER)
    crate(m,1.874,.012,1.553,.489,.42,.452,-.09)
    m.add_prop('harbor_cask',2.379,.019,1.581,.12,.808)
    lamp_standard(m,-2.792,.021,1.872,.737)
    return m


def capstan():
    m=Pattern('capstan')
    wheel(m,0,0,0,.847,9,OXIDE,FERRO)
    return m


def library():
    return [granary(),bunker(),stage(False),stage(True),capstan()]
