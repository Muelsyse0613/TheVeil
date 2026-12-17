"""Upgrades composed to the existing central heating, foundry and pit geometry.

The goods platform is resized by changing bay count and depth. Industrial steam
lines cross in a high rack, clear of the railway and the three old silo tops.
"""
from annex_kit import *
from annex_blocks import _goods_jib, _lantern, scaffold


def _collars(m,a,b,r,c=SEA,step=.93):
    v=unit(sub(b,a))
    n=max(2,round(math.dist(a,b)/step))
    for i in range(n):
        p=mix(a,b,(i+.5)/n)
        m.rod(p,add(p,scale(v,r*.557)),r*1.256,c,METAL,11)


def _stack(m,x,z,base,height,rad=.526):
    with m.at(x,base,z,size=rad/.526):
        amber='a45135'
        t=height*.526/rad
        m.cyl(0,0,0,.687,.842,'7d4332',MASONRY,15,.618)
        m.cyl(0,.814,0,.682,.142,LIME,PLASTER,15)
        m.cyl(0,.947,0,.543,t-1.413,amber,MASONRY,18,.391)
        for i in range(7):
            f=i/6
            r=.561-.146*f
            y=.984+(t-1.573)*f
            m.cyl(0,y,0,r,.081,FERRO,IRONWORK,18)
            if i in [1,4]:
                m.cyl(0,y+.132,0,r-.014,.081,LIME,PLASTER,18)
        for r,y,s,c,k in [(.426,t-.493,.126,MAHOGANY,MASONRY),(.456,t-.373,.138,'653e33',MASONRY),
                           (.479,t-.241,.061,SAND,STONE),(.427,t-.181,.113,CINDER,IRONWORK),
                           (.478,t-.068,.078,FERRO,METAL),(.339,t+.014,.017,'151e24',PLAIN)]:
            m.cyl(0,y,0,r,s,c,k,18)
        for i in range(9):
            a=TAU*i/9
            m.box(.428*sin(a),t-.32,.428*cos(a),.072,.136,.072,OXIDE,MASONRY)
        m.flue(0,t+.039,0,.433,.614)


def _accumulator(m,side):
    colour='4b6b68' if side<0 else '536361'
    top=5.246 if side<0 else 4.839
    base=.742
    m.cyl(0,.009,0,.879,.235,SHADE,STONE,16)
    m.cyl(0,.203,0,.78,.417,RUSSET,MASONRY,14)
    m.cyl(0,.589,0,.86,.141,SAND,STONE,16)
    m.cyl(0,.718,0,.799,.146,FERRO,IRONWORK,18)
    # Driven stainless piston, riveted lower vessel and banded copper jacketing.
    m.lathe(0,0,0,[(base,.566),(.911,.673),(1.019,.727),(top-.106,.727),
                    (top,.674),(top+.144,.492),(top+.208,.197)],colour,METAL,20)
    m.cyl(0,top+.187,0,.21,.123,FERRO,METAL,12)
    m.cyl(0,top+.308,0,.171,.163,RIM,BRASSWORK,12,.094)
    for n in range(6):
        y=1.028+(top-1.221)*n/5
        r=.754
        m.cyl(0,y,0,r,.097,'937041' if n not in (1,4) else FERRO,BRASSWORK if n%3 else IRONWORK,20,caps=False)
        for j in range(12):
            a=TAU*j/12
            if n in (0,2,5):
                m.box(.749*sin(a),y+.043,.749*cos(a),.054,.052,.055,SAND,METAL)
    for i in range(8):
        a=TAU*(i+.5)/8
        m.cyl(.729*sin(a),1.154,.729*cos(a),.016,top-1.443,'8d784e',BRASSWORK,6)
    # Contained sight glass with two armoured cocks.
    for y in [1.53,2.849]:
        m.rod((-.338,y,.599),(-.338,y,.787),.057,RIM,METAL,8)
        m.cyl(-.338,y-.099,.787,.077,.21,FERRO,IRONWORK,8)
    m.cyl(-.338,1.593,.787,.037,1.227,'729593',ICE,8)
    gauge(m,.136,2.276,.724,.247)
    m.rod((.136,1.571,.653),(.136,1.571,.969),.085,BRASS,BRASSWORK,9)
    handwheel(m,.137,1.571,1.018,.199)
    h._pipe(m,[(0,top+.358,0),(0,top+.789,0),(-side*.554,top+.789,0),
               (-side*.554,top+.971,0)],.068,PEWTER,METAL,9,collars=True)
    m.cyl(-side*.554,top+.899,0,.093,.074,FERRO,IRONWORK,10)
    m.flue(-side*.554,top+.978,0,.211,.417)


def heating(work=False):
    """Twin pressure vessels flank, and feed, the 0.1 district supply line."""
    m=Pattern('boilerstage' if work else 'pressure')
    for s in EDGES:
        with m.at(2.368*s,0,4.18):
            if work:
                m.cyl(0,.018,0,.818,.373,RUSSET,MASONRY,14)
                m.cyl(0,.392,0,.819,.091,LIME,STONE,14)
                m.cyl(0,.47,0,.659,1.733,LEAD,IRONWORK,16)
                for y in (.512,1.734,2.144):m.cyl(0,y,0,.703,.098,OAK,TIMBER,16)
                m.cyl(0,2.228,0,.509,.064,'172026',IRONWORK,16)
            else:_accumulator(m,s)
    if work:return m
    # Feed chest, walk bridge, and lagged superheated returns. The two
    # different offsets coincide with lamps and pipes already beneath them.
    m.box(0,3.639,4.181,3.518,.13,.623,FERRO,IRONWORK)
    for i in range(14):
        m.box((i-6.5)*.239,3.716,4.177,.218,.058,.711,OAK,TIMBER)
    for s in EDGES:
        z=4.186+s*.337
        rail(m,(-1.783,3.742,z),(1.781,3.742,z),.437)
        m.box(0,3.271,z,3.481,.097,.062,OXIDE,IRONWORK)
        for j in range(8):
            x0=(j-4)*.423
            m.beam((x0,3.274,z),(x0+.416,3.637,z),.049,FERRO,METAL)
            m.beam((x0,3.636,z),(x0+.416,3.274,z),.039,OXIDE,METAL)
        x=2.369*s
        steam=[(x,2.719,3.641),(x,2.719,2.192),(1.712*s,2.719,2.192),
               (1.712*s,2.487,2.192),(1.712*s,2.487,.939)]
        h._pipe(m,steam,.134,'a5754a',BRASSWORK,10,collars=True)
        _collars(m,steam[0],steam[1],.137)
        xx=-.382+.196*s
        tail=[(x*.748,2.916,4.171),(xx,2.916,4.171),
              (xx,1.706,4.171),(xx,1.706,4.421)]
        h._pipe(m,tail,.145,'6b8881',METAL,11,collars=True)
        _collars(m,*tail[:2],.145)
        handwheel(m,1.267*s,2.899,4.388,.16)
        utility(m,s*1.532,3.398,4.504,0,.871)
    return m


def _boiler_cabin(m):
    m.box(0,.138,0,2.224,.249,1.997,SAND,STONE)
    m.box(0,1.672,0,1.971,3.044,1.783,'874936',MASONRY,.67)
    for s in EDGES:
        with m.at(rot=s*pi/2):
            h._sash(m,0,1.629,1.004,.992,1.571,s>0,HONEY,3,2,1)
            vents(m,0,.554,1.013,.907,.241,3)
        with m.at(z=s*.898,rot=pi if s<0 else 0):
            with m.at(y=.243):h._sliding_door(m,1.241,1.431,SEA)
            h._sash(m,0,2.374,.013,1.216,.561,s<0,SAND,3,1,1)
            for t in EDGES:
                m.box(.896*t,1.519,.048,.197,3.038,.113,RUSSET,MASONRY)
    for y,b,c in [(2.911,.093,LIME),(3.028,.154,RUSSET),(3.164,.123,LIME),(3.243,.081,PEWTER)]:
        m.box(0,y,0,2.161,b,2.058,c,ROOF if c==PEWTER else PLASTER)
    _stack(m,.166,-.037,3.281,4.594,.48)
    for z in (-.742,.742):
        rail(m,(-.997,3.251,z),(.977,3.251,z),.436)


def foundry(work=False):
    """A: steam rack suspended over the existing east-bank sawtooth lights."""
    m=Pattern('enginework' if work else 'eastengine')
    if work:
        with m.at(6.417,0,-2.62):
            m.box(0,.753,0,1.911,1.506,1.892,RUSSET,MASONRY)
            with m.at(rot=pi/2,z=.03,x=.986):scaffold(m,2.143,.562,2)
        with m.at(0,4.229,-2.152):
            for j in range(3):
                m.box(0,-.005,.159*j,5.714,.126,.147,ASH,TIMBER)
            with m.at(z=.353):scaffold(m,5.436,.417,1)
        return m
    with m.at(6.481,0,-2.612):_boiler_cabin(m)
    # The combined flue is above the eaves of the original grain lift.
    p,q=(-2.659,5.251,-2.376),(6.478,5.251,-2.376)
    h._pipe(m,[(-2.713,3.619,-2.376),p,(3.312,5.251,-2.376),
               (3.312,6.373,-2.376),(5.298,6.373,-2.376),
               (5.298,5.515,-2.376),(6.447,5.515,-2.376)],.176,'8c6542',METAL,12,collars=True)
    _collars(m,p,(3.254,5.251,-2.376),.176)
    for x in (-1.029,1.058,2.406):
        h._pipe(m,[(x,3.251,-2.369),(x,4.679,-2.369),(x,4.679,-1.959),(x,5.251,-1.959),
                   (x,5.251,-2.312)],.099,PEWTER,METAL,11,collars=True)
        handwheel(m,x,4.901,-1.767,.153)
    for side in EDGES:
        z=-2.346+side*.414
        m.box(0,4.474,z,6.334,.122,.119,FERRO,METAL)
        for i in range(7):
            x=(i-3)*1.002
            m.box(x,3.821,z,.067,1.342,.089,RUST,IRONWORK)
            if i<6:
                m.beam((x,3.746,z),(x+.743,4.426,z),.068,FERRO,IRONWORK)
        rail(m,(-3.016,4.552,z),(3.016,4.552,z),.429)
    for j in range(23):m.box((j-11)*.267,4.525,-2.329,.246,.069,.966,OAK,TIMBER)
    # Extraction cowls at the unglazed sides of the monitor roofs.
    for i in (-1,0,1):
        with m.at(i*2.12-.289,0,.428):
            m.cyl(0,3.417,0,.252,.941,PEWTER,METAL,12)
            m.cyl(0,4.241,0,.327,.299,FERRO,IRONWORK,12)
            for n in range(4):m.cyl(0,4.232+n*.113,0,.351,.044,GREEN,METAL,12)
            m.cyl(0,4.596,0,.414,.222,PEWTER,ROOF,12,.077)
            if i!=0:m.flue(0,4.776,0,.126,.364)
    return m


def _cargo(m):
    # The cast-iron traveller straddles the warehouse apron. Its wheel sits
    # on the trunnion of the short chain drum.
    for s in EDGES:
        x=.971*s
        m.box(x,1.049,0,.1,2.097,.12,FERRO,IRONWORK)
        m.box(x,.158,0,.179,.321,.17,SEA,PAINTED)
        m.box(x,2.036,0,.166,.107,.168,RIM,METAL)
        m.beam((x,1.637,0),(x*.526,2.041,0),.056,FERRO,IRONWORK)
    m.box(0,2.091,0,2.193,.163,.113,OXIDE,IRONWORK)
    for s in EDGES:m.box(0,2.091+.089*s,0,2.233,.036,.212,FERRO,IRONWORK)
    for s in EDGES:
        m.box(s*.216-.142,1.942,0,.066,.374,.318,SEA,PAINTED)
        h._profile(m,s*.216-.142,2.075,.133,.061,.043,9,RIM,METAL)
    m.rod((-.477,1.851,0),(.201,1.851,0),.101,OAK,TIMBER,12)
    for i in range(9):
        x=-.296+.0391*i
        m.rod((x,1.851,0),(x+.022,1.851,0),.119,CORD,TIMBER,8,caps=False)
    for x in (-.281,-.035):
        rodline(m,(x,1.851,.104),(x,.756,.104),.014,FERRO)
    m.box(-.166,.761,.093,.337,.106,.109,FERRO,IRONWORK)
    for s in EDGES:
        m.beam((-.163+s*.136,.771,.117),(-.153+s*.353,.524,.119),.027,FERRO,IRONWORK)
    crate(m,-.154,0,.089,.676,.456,.539)
    m.rotor('annex_capstan',.187,1.851,0,.557,pi/2,.332)


def _platform(m,small):
    w,d=(5.643,3.177) if small else (8.868,5.061)
    m.box(0,-.037,0,w,.841,d,'877662',STONE,.738,bottom=False)
    m.box(0,.382,0,w+.038,.097,d+.028,'887f72',TARMAC)
    for j in range(15):
        x=w*((j+.5)/15-.5)
        m.box(x,.408,d/2,w/15-.027,.061,.129,HONEY,STONE)
        m.box(x,.173,d/2,.218,.296,.097,'796955',STONE)
        if j%3==0:
            m.box(x,.253,d/2+.033,.111,.153,.105,FERRO,IRONWORK)
    if small:
        # The uphill end sits against the cut. The western flight comes
        # down to the cobbled market and its last tread bears on the street.
        steps(m,(-w/2,.433,-1.124),-pi/2,.735,.732,.882,True)
    else:
        for q in EDGES:steps(m,(q*w/2,.433,-d*.261),q*pi/2,.466,.531,1.074)
    m.walk((-w*.439,.439,d/2-.258),(w*.42,.439,d/2-.258))


def depot(small=False,work=False):
    """Concrete loading stage, covered parcels gangway, hydraulic chain traveller."""
    m=Pattern(('gully' if small else 'harbour')+('stage' if work else 'goods'))
    _platform(m,small)
    n=2 if small else 3
    w=2.242*n
    d=1.981 if small else 3.107
    z=-.404 if small else -.677
    if work:
        with m.at(0,.429,z):
            for i in range(n+1):
                x=2.242*(i-n/2)
                for side in EDGES:
                    m.box(x,1.176,d/2*side,.244,2.354,.228,RUSSET,MASONRY)
                    m.box(x,2.409,d/2*side,.327,.133,.329,LIME,STONE)
                    m.beam((x,2.458,d*.5*side),(x,3.068,0),.121,ASH,TIMBER)
                m.box(x,2.506,0,.122,.107,d+.368,OAK,TIMBER)
            with m.at(z=d*.5+.174):scaffold(m,w-.093,.381 if small else .596,2,1.161)
            with m.at(z=-d*.5+.166):scaffold(m,w,.284,1)
            for j in range(4):
                m.box(-.61,j*.109+.076,0,2.766,.086,.669,tint(ASH,.744+.077*j),TIMBER)
        m.add_prop('harbor_crate',-1.026,.431,1.211 if small else 1.686,.028,.724)
        return m
    with m.at(0,.434,z):
        m.box(0,1.36,0,w-.193,2.71,d-.13,'874632',MASONRY)
        for i in range(n):
            x=(i+.5-n/2)*2.242
            for side in EDGES:
                with m.at(x,0,side*d/2,rot=pi if side<0 else 0):
                    if i==0 and side<0:
                        h._opening(m,2.235,2.719,.697,.315,1.765,RUSSET,True,False,LIME,.095,11,True)
                    else:
                        h._panel(m,0,1.367,.018,2.261,2.731,RUSSET,MASONRY)
                        with m.at(y=.029,z=.049):h._sliding_door(m,1.494,1.504,SEA if i%2 else OAK)
                        h._sash(m,0,2.177,.029,1.367,.536,i!=2,LIME,3,1)
        for s in EDGES:
            with m.at(x=w/2*s,rot=pi/2*s):
                if small:
                    h._opening(m,d,2.748,.613,.394,1.777,OXIDE,True,False,LIME,.093,10,True)
                else:rows(m,0,0,0,d,2.755,2,RUSSET,True)
                downspout(m,d*.399,.113,.045,2.591)
                h._porthole(m,0,3.051,.044,.182,True)
            with m.at(z=d*.5*s,rot=pi if s<0 else 0):
                for j in range(n+1):
                    x=(j-n*.5)*2.242
                    m.box(x,1.369,.052,.241,2.733,.192,OXIDE,MASONRY)
                    m.box(x,.236,.087,.307,.464,.277,SAND,STONE)
                    for y in (1.441,2.569):m.box(x,y,.092,.277,.117,.256,LIME,PLASTER)
                    if s==1:
                        utility(m,x,1.581,.18,0,.743)
                        m.beam((x,1.79,.136),(x,2.496,.84 if small else 1.325),.069,FERRO,IRONWORK)
                m.box(0,2.727,.081,w+.204,.102,.183,HONEY,PLASTER)
                h._frieze(m,0,2.622,.084,w,.211,.187)
        with m.at(rot=pi/2):gable(m,d,w+.102,2.758,.889,'8c4a35',SLAG,SEA,.123)
        m.box(0,3.404,0,w*.573,.288,.593,PEWTER,METAL)
        _lantern(m,0,3.539,0,w*.58,.636,GREEN)
        # The hood extends only over the raised platform, never over the train.
        extent=d*.5+(.877 if small else 1.833)
        for j in range(14):
            x=(j-7)*(w+.324)/14
            p,q=(x,2.737,d*.5+.12),(x,2.431,extent)
            dx=((w+.324)/14,0,0)
            m.face([p,add(p,dx),add(q,dx),q],PEWTER if j%5 else '74928e',ROOF if j%5 else ICE,Y)
            m.face([p,add(p,dx),add(q,dx),q],LEAD,METAL,(0,-1,0))
            m.beam(p,q,.053,SEA,PAINTED)
        m.box(0,2.421,extent,w+.407,.123,.109,LACQUER,PAINTED)
        m.box(0,2.477,extent,w+.452,.046,.146,GREEN,METAL)
        if not small:
            with m.at(-.277,0,extent-.576):_cargo(m)
            for i in (0,1,2):
                m.add_prop('harbor_crate',2.062+i*.543,.006,1.993,.077,.736)
                m.add_prop('harbor_grain',-2.974+i*.648,.006,1.974,.065,.751)
            m.add_prop('harbor_dray',3.798,.015,-.261,pi/2,.743)
        else:
            for i in range(3):
                m.add_prop('harbor_crate',-1.674+i*.584,.016,1.347,.038,.748)
        for s in EDGES:m.add_prop('harbor_cask',s*(w*.5+.313),0,d*.261,.671,.714)
    return m


def library():
    return ([heating(),heating(True),foundry(),foundry(True)]+
            [depot(s,w) for s in (False,True) for w in (False,True)])
