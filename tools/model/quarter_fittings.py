"""Cast-iron fittings and objects visible from the working streets.

All details are forged into the parent mesh except the common kerb. At street
height the world scale is close to 0.5 scene units per metre: a 0.05 gutter is
a four-inch pipe. Profiles have a physical lip to catch the light.
"""
from quarter_kit import *


def court(m,built):
    """Tread and footway of a single lot. Common, instanced, season-aware.

    A court stops at its own walls. The last course and the sloping irregular
    verge disappear below the actual ground. Runtime connects occupied edges.
    """
    rng=random.Random(74091 if built else 82259)
    widths=[-2.451,-2.241,2.238,2.451]
    rows=[-2.054,-1.819,.794,1.019,1.453]
    c='796e5b' if built else '6e533f'
    kind=TARMAC if built else SOIL
    for j,(z,t) in enumerate(zip(rows,rows[1:])):
        for i,(x,u) in enumerate(zip(widths,widths[1:])):
            light=[.839,.72,.81,1.][j] if i==1 else .899
            m.face([(x,0,z),(u,0,z),(u,0,t),(x,0,t)],tint(c,light),kind,Y)
    corners=[(-2.451,0,-2.054),(2.451,0,-2.054),(2.451,0,1.453),(-2.451,0,1.453)]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        p=a
        end=(a[0]*1.089,-.133,a[2]*1.076)
        for i in range(12):
            q=mix(a,b,(i+1)/12)
            edge=(q[0]*1.089,-.133,q[2]*1.076)
            if i!=11:
                edge=(edge[0]*rng.uniform(.991,1.012),rng.uniform(-.139,-.054),edge[2]*rng.uniform(.99,1.019))
            m.face([p,q,edge,end],tint('705f49' if built else '68543f',rng.uniform(.83,1.078)),GRAVEL,Y)
            p,end=q,edge
    # Raised central crown, paired wheel tracks, outer courses and shoulder.
    c='827666' if built else '7c6349'
    z=[-1.18,-1.,-.84,-.61,-.466,.466,.61,.84,1.,1.18]
    y=[-.12,-.012,-.004,0.,.001,.001,0.,-.004,-.012,-.12]
    tones=[.749,.923,.84,1.,.828,.927,.79] if built else [.719,.977,.528,.92,.556,.942,.751]
    def pt(side,i):
        return side*2.281,-.015+y[i],1.894+.4185*z[i]
    for i in range(9):
        k=(STONE if i in (1,7) else TARMAC) if built else GRAVEL
        col=tint(c,tones[i-1]) if 0<i<8 else '655442'
        m.face([pt(-1,i),pt(1,i),pt(1,i+1),pt(-1,i+1)],col,GRAVEL if i in (0,8) else k,Y)


def yard_ground():
    m=Parcel('soil')
    court(m,False)
    return m


def kerb():
    """Reclaimed granite edging, gullies and a dark cast-iron slotted grate."""
    m=Parcel('curb')
    court(m,True)
    rng=random.Random(1857)
    for j in range(9):
        x=(j-4)*.501
        col=tint('96866c',rng.uniform(.77,.947))
        m.box(x,.007,1.443,.491,.063,.098,col,STONE,.71,False)
        m.face([(x-.246,.039,1.491),(x+.246,.039,1.491),
                (x+.246,.02,1.516),(x-.246,.02,1.516)],tint(col,1.21),STONE,Y)
    for s in EDGES:
        x=s*2.09
        m.box(x,-.001,1.554,.262,.025,.143,CAULK,IRONWORK,.52,False)
        for j in range(5):
            m.box(x+.054*(j-2),.014,1.554,.023,.022,.134,LEAD,METAL,bottom=False)
        for j in EDGES:
            m.box(x,.011,1.554+j*.068,.262,.023,.023,ASPHALT,IRONWORK,bottom=False)
    return m


def trough(m,x,y,z,run,paint=DEEP):
    """Half-round eaves gutter. Thin-section copper joints in a darker channel."""
    with m.at(x,y,z):
        bands=[(-.071,.033),(-.067,-.014),(-.036,-.047),
               (.016,-.052),(.054,-.029),(.068,.022)]
        for (a,b),(c,d) in zip(bands,bands[1:]):
            p=[(-run/2,b,a),(run/2,b,a),(run/2,d,c),(-run/2,d,c)]
            m.face(p,paint,METAL,(0,-1,a+c))
            m.face(p,tint(paint,.47),METAL,(0,1,-a-c))
        m.box(0,.023,.066,run+.035,.026,.024,tint(paint,1.36),METAL)
        for j in range(5):
            u=run*(j/4-.5)*.986
            m.box(u,-.029,.003,.032,.051,.133,FERRO,IRONWORK)
            m.box(u,.001,.066,.035,.077,.024,BRONZE,METAL)


def hopper(m,x,z,y0,y1,side=1):
    """Flared head, elbows, cast pipe, keeper straps and low stone splash block."""
    hgt=y1-y0
    with m.at(x,y0,z):
        m.cyl(0,hgt-.148,0,.049,.146,LOW_GREEN,METAL,8,.114,caps=False)
        m.cyl(0,hgt-.034,0,.121,.039,PEWTER,METAL,8,.132)
        m.cyl(0,hgt+.005,0,.102,.005,SOOT,IRONWORK,8)
        p=(0,hgt-.147,0)
        q=(side*.08,hgt-.29,-.037)
        r=(side*.08,.097,-.037)
        s=(side*.08,.021,.091)
        for a,b in ((p,q),(q,r),(r,s)):m.rod(a,b,.038,DEEP,METAL,8,caps=False)
        for t in (.024,.562,.945):
            a=mix(r,q,t)
            m.cyl(*a,.048,.074,FERRO,IRONWORK,8)
            m.box(a[0],a[1]+.024,-.084,.129,.041,.063,BRONZE,METAL)
        m.box(s[0],.01,.142,.174,.047,.194,ASPHALT,STONE)
        m.rod(add(s,(0,.006,-.008)),add(s,(0,-.002,.013)),.051,FERRO,IRONWORK,8)


def brackets(m,x,y,z,run,n=6,paint=DEEP):
    """Washers and pierced cast-iron braces supporting an oriel or shop arcade."""
    with m.at(x,y,z):
        for j in range(n):
            u=run*(j/(n-1)-.5)
            m.beam((u,-.201,.031),(u,0,.284),.039,paint,IRONWORK)
            m.box(u,-.039,.121,.047,.051,.298,paint,METAL)
            m.box(u,-.094,.009,.059,.271,.054,paint,METAL)
            h._profile(m,u,-.179,.026,.023,.029,6,BRONZE,BRASSWORK)


def shop_badge(m,x,y,z,shape,paint=BOTTLE):
    """A pictorial hanging sign. An ear of wheat or a cooper's cask, no words."""
    with m.at(x,y,z):
        m.box(0,0,.033,.079,.348,.063,FERRO,METAL)
        m.box(0,.129,.302,.044,.042,.669,FERRO,IRONWORK)
        m.beam((0,-.089,.073),(0,.118,.314),.032,paint,METAL)
        for d in (.254,.535):rodline(m,(0,.125,d),(0,-.019,d),.012,BRONZE)
        with m.at(0,-.191,.397,-pi*.5+.079):
            h._profile(m,0,0,-.026,.226,.052,12,BRONZE,BRASSWORK)
            for s in EDGES:
                with m.at(rot=pi if s<0 else 0):
                    h._profile(m,0,0,.026,.195,.019,12,paint,ENAMEL)
                    if not shape:
                        h._panel(m,0,0,.05,.017,.257,PALE,BRASSWORK)
                        for side in EDGES:
                            for i in range(3):
                                h._stroke(m,(0,-.069+.059*i),(side*.088,.013+.059*i),.052,.027,PALE,BRASSWORK)
                    else:
                        h._panel(m,0,0,.05,.169,.206,PALE,BRASSWORK)
                        for j in EDGES:h._panel(m,0,j*.051,.054,.183,.021,paint,ENAMEL)


def basket(m,x,y,z,seed=0):
    """Wicker baskets of apples, wound straw rim, individual fruits."""
    rng=random.Random(seed*59+11)
    with m.at(x,y,z):
        m.cyl(0,0,0,.129,.196,OAK,TIMBER,9,.161)
        for j in (0,1):
            m.cyl(0,.046+.109*j,0,.146+.021*j,.025,ASH,TIMBER,9,caps=False)
        for j in range(8):
            a=TAU*j/8
            col=['975037','8e703a','8e8547'][seed%3]
            m.cyl(.092*cos(a),.188,.092*sin(a),.05,.071,tint(col,rng.uniform(.68,1.36)),LEAF,5,.034)
        m.cyl(0,.209,0,.086,.099,'888047',LEAF,6,.061)


def handcart(m,x,y,z,angle=0,size=1):
    """An empty costermonger's cart resting on its handles."""
    with m.at(x,y,z,angle,size):
        m.box(0,.206,0,.853,.063,.348,UMBER,TIMBER)
        m.box(-.091,.201,0,.063,.071,.591,FERRO,METAL)
        for s in EDGES:
            m.box(s*.411,.351,0,.036,.216,.416,OAK,TIMBER)
            m.beam((.376,.178,s*.133),(.966,.043,s*.094),.041,OAK,TIMBER)
            for j in range(2):
                m.box(0,.292+j*.106,s*.184,.853,.073,.036,LARCH,TIMBER)
            for xx in (-.352,.061,.357):
                m.box(xx,.341,s*.197,.029,.269,.038,UMBER,TIMBER)
            with m.at(-.086,.19,s*.246,pi if s<0 else 0):
                for j in range(10):
                    p,q=[(.181*cos(t*TAU/10),.181*sin(t*TAU/10),0) for t in (j,j+1)]
                    m.beam(p,q,.029,FERRO,IRONWORK,.043)
                for j in range(4):
                    p=(.179*cos(j*pi/4),.179*sin(j*pi/4),0)
                    m.beam(p,scale(p,-1),.023,LARCH,TIMBER)
                h._profile(m,0,0,-.022,.055,.071,7,BRONZE,METAL)


def shutters(m,x,y,z,height,w,c):
    """Partially opened timber shutters including braces and black iron hinges."""
    for s in EDGES:
        with m.at(x+s*w*.53,y,z,.39 if s<0 else -.577):
            m.box(s*.094,0,0,.19,height,.052,c,PAINTED)
            for i in range(3):
                h._panel(m,s*(.033+i*.059),0,.032,.045,height-.038,tint(c,.699+.217*(i%2)),TIMBER)
            for q in EDGES:
                m.box(s*.088,q*(height*.5-.092),.043,.21,.039,.021,FERRO,IRONWORK)


def roof_fence(m,x,y,z,w):
    """A short cast crest. A few points, not a roof full of individual spikes."""
    with m.at(x,y,z):
        n=round(w/.229)
        m.box(0,.081,0,w+.067,.024,.028,DEEP,METAL)
        for j in range(n+1):
            u=(j/n-.5)*w
            height=.171 if j%3 else .247
            m.cyl(u,.024,0,.028,height,FERRO,IRONWORK,5,.011)
            if j%3==0:m.cyl(u,height+.021,0,.027,.056,BRONZE,BRASSWORK,5,.007)


def drying_pole(m,x,y,z,w):
    """Line pulley bracket and removable triangular stay."""
    for s in EDGES:
        u=x+s*w/2
        m.beam((u,y,z),(u,y+.407,z+.414),.036,OAK,TIMBER)
        m.beam((u,y+.397,z),(u,y+.407,z+.414),.031,FERRO,IRONWORK)
        h._profile(m,u,y+.414,z+.416,.047,.043,7,BRONZE,METAL)


def alley(style):
    """A short length of wall-side furnishing. Its open side faces local +X."""
    m=Parcel('alley_%d'%style)
    if style==0:
        # Short firewood under a folded tarred sheet.
        for j in range(4):
            for i in range(5-j//2):
                z=(i-2+j*.155)*.194
                m.rod((-.124,.097+j*.154,z),(.148,.097+j*.154,z),
                      .081,tint(UMBER,.964+.131*((i+j)%3)),BARK,7)
                m.rod((.147,.097+j*.154,z),(.154,.097+j*.154,z),.059,'ac8661',TIMBER,7)
        m.box(0,.683,0,.379,.064,1.113,'504b41',TIMBER)
        for s in EDGES:
            m.box(-.138,.331,s*.489,.051,.674,.049,OAK,TIMBER)
            m.box(.124,.342,s*.487,.042,.673,.047,FERRO,METAL)
    elif style==1:
        # Miniature raised bed behind cast posts. Foliage is geometric, with
        # separate little yellow and rust flower heads rather than a texture.
        m.box(0,.133,0,.312,.261,1.376,UMBER,TIMBER)
        for s in EDGES:
            m.box(s*.149,.253,0,.048,.067,1.483,LARCH,TIMBER)
        for j in range(5):
            crock(m,.029*cos(5*j),.191,(j-2)*.267,.113)
        for j in range(9):
            u=.078*sin(j*7)
            y=.582+.057*cos(j*5)
            z=(j-4)*.146
            m.beam((0,.362,z),(u,y,z+.027),.027,'526047',LEAF)
            m.cyl(u,y,z+.027,.032,.046,'965033' if j%2 else 'b1914c',LEAF,6,.063)
    elif style==2:
        # A covered ash bin, two refuse cans and the coalman's measuring scuttle.
        m.box(0,.228,-.283,.342,.456,.59,'624638',TIMBER)
        m.box(0,.466,-.295,.385,.067,.659,'48504d',METAL)
        for z in (.271,.614):
            m.cyl(0,.007,z,.128,.354,'626861',ALLOY,9,.152)
            for y in (.032,.317):
                m.cyl(0,y,z,.158,.033,FERRO,IRONWORK,9)
            m.cyl(0,.351,z,.166,.039,LEAD,METAL,9,.149)
            m.box(0,.412,z,.121,.043,.041,FERRO,IRONWORK)
    else:
        cask(m,.023,.009,.254,.148)
        cask(m,.019,.009,.612,.136)
        crate(m,0,.016,-.261,.289,.547,.344,.013)
        crate(m,.017,.362,-.296,.25,.414,.247,-.063)
    return m
