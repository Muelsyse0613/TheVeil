"""Northport corn exchange. Y up, stone landing at y=.344, front faces +Z.
The central market hall is top-lit by an iron and glass barrel vault. The
ground-floor arcade continues along both sides to the rear delivery doors.
"""
from forge import *
import heritage as h

LIMESTONE='b3aa96'
MARL='a39a88'
SHELL='d4c6aa'
ASHLAR='8e8a7e'
BASALT_DARK='615f57'
PORTLAND='c4bba7'
STEEL_BLUE='475358'
SLATE_BLUE='344754'
INDIGO='2a3b48'
PITCH='1d292b'
BOTTLE='254f4f'
OXIDE='477067'
VERDIGRIS='739686'
BRONZE='906337'
GOLD='cf9e53'
WHEAT='d7ad61'
LIGHT='e3b471'
NORTH_SIGN=((0.,2.855,3.134),0.,3.21,.329)


def _sill(m,w,y,z,profile):
    for height,depth,extension,color in profile:
        m.box(0,y+.5*height,z,w+extension,height,depth,color,PLASTER)
        y+=height


def _urn(m,x,y,z,size=1.):
    """Carved stone urn with a weathered gold pinecone."""
    with m.at(x,y,z,size=size):
        m.box(0,.053,0,.306,.106,.306,PORTLAND,PLASTER)
        m.lathe(0,.105,0,[(0,.154),(.073,.14),(.126,.081),(.171,.092),
                          (.246,.152),(.332,.127),(.366,.148),(.398,.114),(.421,.056)],SHELL,PLASTER,10)
        m.cyl(0,.521,0,.043,.101,BRONZE,BRASSWORK,7,.081)
        m.cyl(0,.619,0,.084,.164,GOLD,BRASSWORK,7,.016)


def _column(m,x,y,z,height,diameter=.293,order=1):
    """A column and independent plinth. Entasis and carved bands catch light
    at street scale. Only the main order receives individual recessed flutes."""
    r=diameter/2
    plinth=.147*height
    capital=.151*height
    top=y+height
    m.box(x,y+plinth*.5,z,diameter*1.218,plinth,diameter*1.218,MARL,STONE)
    m.box(x,y+plinth*.136,z,diameter*1.454,plinth*.282,diameter*1.454,PORTLAND,PLASTER)
    m.box(x,y+plinth*.873,z,diameter*1.329,plinth*.203,diameter*1.329,SHELL,PLASTER)
    m.lathe(x,y+plinth*.969,z,[(0,r*1.16),(.045,r*1.25),(.073,r*1.08),(.102,r*1.115),(.121,r*.936)],
            PORTLAND,PLASTER,12)
    low=y+plinth+.11
    high=top-capital
    if order>1:
        for j in range(15):
            a=j*TAU/15
            b=(j+1)*TAU/15
            def at(t,h0,q):
                return (x+r*cos(t)*q,h0,z+r*sin(t)*q)
            corners=((a,1.),(.82*a+.18*b,.976),(.5*(a+b),.894),(.18*a+.82*b,.976),(b,1.))
            for idx,((u,p),(v,q)) in enumerate(zip(corners,corners[1:])):
                m.face([at(u,low,p),at(v,low,q),at(v,high,.91*q),at(u,high,.91*p)],
                       SHELL if idx in (0,3) else LIMESTONE,PLASTER,(cos((u+v)*.5),.01,sin((u+v)*.5)))
    else:
        m.cyl(x,low,z,r,high-low,PORTLAND,PLASTER,10,.879*r,False)
    m.lathe(x,high-.011,z,[(0,r*.859),(.021,r*1.046),(.043,r*.872),(.078,r*.872),
                             (capital*.643,r*1.203),(capital*.759,r*1.246)],
            SHELL,PLASTER,12)
    if order:
        for s in (-1,1):
            h._profile(m,x+s*r*.878,top-.103,z+r*.848,.046,.09,8,PORTLAND,PLASTER)
            h._profile(m,x+s*r*.878,top-.103,z+r*.939,.021,.014,7,MARL,PLASTER)
    m.box(x,top-.039,z,diameter*1.336,.081,diameter*1.312,SHELL,PLASTER)


def _keystone(m,x,y,z,scale0):
    with m.at(x,y,z,size=scale0):
        m.face([(-.092,-.136,.066),(.092,-.136,.066),(.128,.127,.097),(-.128,.127,.097)],
               PORTLAND,PLASTER,Z)
        for s in (-1,1):
            m.face([(.092*s,-.136,.066),(.128*s,.127,.097),(.128*s,.127,-.036),(.092*s,-.136,-.036)],
                   MARL,PLASTER,(s,0,0))
        m.box(0,.141,.053,.299,.063,.141,SHELL,PLASTER)
        m.box(0,.083,.095,.229,.043,.081,LIMESTONE,PLASTER)
        m.box(0,-.113,.057,.186,.037,.084,PORTLAND,PLASTER)


def _arch(m,width,r,spring,top,depth,blocks=11):
    """One hollow bay including its intrados, rear face and jointed voussoirs.
    Open to the covered walk underneath. Columns and spandrels are independent."""
    hw=width/2
    for j in range(blocks+1):
        a,b=j*pi/(blocks+1),(j+1)*pi/(blocks+1)
        u=(r*cos(a),spring+r*sin(a),0)
        v=(r*cos(b),spring+r*sin(b),0)
        face=[u,v,(v[0],top,0),(u[0],top,0)]
        m.face(face,LIMESTONE,STONE,Z)
        m.face([add(t,(0,0,-depth)) for t in face],MARL,STONE,(0,0,-1))
        m.face([u,v,add(v,(0,0,-depth)),add(u,(0,0,-depth))],PORTLAND,PLASTER,
               (-cos((a+b)/2),-sin((a+b)/2),0),[1.,1.,.587,.587])
    for s in (-1,1):
        x=(hw+r)*.5*s
        h._panel(m,x,.5*(top+spring),0,hw-r,top-spring,LIMESTONE,STONE)
        m.face([(s*r,spring,0),(s*hw,spring,0),(s*hw,spring,-depth),(s*r,spring,-depth)],
               MARL,PLASTER,(0,-1,0))
        m.face([(s*r,spring,-depth),(s*hw,spring,-depth),(s*hw,top,-depth),(s*r,top,-depth)],
               MARL,PLASTER,(0,0,-1))
    h._arc_band(m,0,spring,.001,r,.113,.093,PORTLAND,PLASTER,blocks,True)
    h._hoop(m,0,spring,.098,r+.122,.021,MARL,PLASTER,18,0,pi)
    _keystone(m,0,spring+r+.095,.108,.754 if r>.604 else .61)


def _bronze_doors(m,size=1.):
    with m.at(size=size):
        m.box(0,.67,.053,1.148,1.341,.129,BASALT_DARK,PLASTER)
        for s in (-1,1):
            x=.255*s
            m.box(x,.68,.126,.498,1.333,.087,BOTTLE,PAINTED)
            for dy,hh in ((.272,.349),(.889,.737)):
                h._panel(m,x,dy,.174,.43,hh,BRONZE,BRASSWORK)
                h._panel(m,x,dy,.182,.38,hh-.046,INDIGO,ENAMEL)
            h._panel(m,x,.912,.19,.332,.624,LIGHT,WINDOW)
            for i in range(2):
                h._panel(m,x,.779+i*.258,.207,.339,.033,PITCH,IRONWORK)
            h._panel(m,x,.911,.201,.018,.639,PITCH,IRONWORK)
            m.box(.066*s,.601,.213,.032,.234,.061,GOLD,BRASSWORK)
            m.box(.548*s,.727,.079,.116,1.459,.176,LIMESTONE,PLASTER)
        m.box(0,1.372,.087,1.281,.117,.246,PORTLAND,PLASTER)
        m.box(0,1.593,.048,1.133,.326,.124,INDIGO,PAINTED)
        for j in range(5):h._panel(m,.207*(j-2),1.588,.114,.178,.223,LIGHT,WINDOW)
        m.box(0,1.774,.079,1.253,.073,.192,SHELL,PLASTER)
        m.box(0,.037,.183,1.215,.074,.274,MARL,STONE)


def _arcade(m,w,count,spring,top,deep,front=False):
    step=w/count
    r=step*(.385 if front else .37)
    for j in range(count):
        with m.at((j+.5-count/2)*step,0,0):
            _arch(m,step,r,spring,top,.254,13 if front else 9)
            # Shadowed ceiling and the back wall, set behind the gas lamps.
            m.box(0,top-.086,-deep*.5,step,.144,deep,MARL,PLASTER)
            h._panel(m,0,top*.5,-deep,step,top,'797367',STONE,[.51,.55,.84,.83])
            if front or j==1:
                with m.at(0,.344,-deep+.002):_bronze_doors(m,.917 if front else .843)
            else:
                h._sash(m,0,1.155,-deep+.006,.746,1.067,j%2==0,LIMESTONE,2,2,1)
            if front or j%2==0:h._gaslight(m,0,top-.135,-deep*.488,.993 if front else .816)
    for j in range(count+1):
        x=(j-count/2)*step
        outer=j in (0,count)
        wd=.384 if front else .301
        m.box(x,(spring+.34)*.5,-.141,wd,spring-.312,.259,ASHLAR,STONE)
        m.box(x,spring-.071,-.087,wd+.104,.162,.364,SHELL,PLASTER)
        m.box(x,.548,-.103,wd+.119,.411,.372,MARL,STONE)
        if outer or front:
            _column(m,x,.352,.04,spring-.352,.278 if front else .261,1)
        else:
            for k in range(5):
                m.box(x,.481+k*.239,.04,wd+.058-k*.009,.222,.184,
                      (SHELL,PORTLAND,LIMESTONE)[k%3],PLASTER)
        if not outer:
            h._profile(m,x,top-.264,.008,.131,.068,14,SHELL,PLASTER)
            h._profile(m,x,top-.264,.077,.087,.018,12,MARL,PLASTER)
    m.box(0,.352,-deep*.49,w,.062,deep+.32,'8b8475',TARMAC)


def _wheat(m,z):
    """Relief of a tied sheaf in the tympanum. Each kernel is a small
    pointed, folded lozenge. The recessed background separates the stalks."""
    def grain(a,b,width,col):
        axis=unit(sub(b,a))
        u=scale((-axis[1],axis[0],0),width)
        mid=mix(a,b,.441)
        shoulder=[a,add(mid,u),b,sub(mid,u)]
        ridge=add(mid,(0,0,width*.691))
        for i in range(4):m.face([shoulder[i-1],shoulder[i],ridge],col,PLASTER,Z)
    h._profile(m,0,0,z,.444,.036,32,ASHLAR,PLASTER)
    h._profile(m,0,0,z+.035,.392,.026,32,BOTTLE,PAINTED)
    h._hoop(m,0,0,z+.069,.427,.031,GOLD,BRASSWORK,32)
    for j in range(-2,3):
        a=j*.315
        def point(x,y):
            return (x*cos(a)+y*sin(a),x*-sin(a)+y*cos(a)-.07,z+.082+.01*abs(j))
        m.beam(point(0,-.186),point(0,.328),.013,GOLD,BRASSWORK)
        for i in range(3):
            for s in (-1,1):grain(point(0,.13+i*.056),point(.042*s,.208+i*.056),.015,WHEAT)
        grain(point(0,.287),point(0,.389),.021,GOLD)
    h._panel(m,0,-.113,z+.121,.184,.041,GOLD,BRASSWORK)
    for s in (-1,1):
        for i in range(12):
            u,v=i/12,(i+1)/12
            def pt(t):return (s*(.431+1.477*t),-.164+.115*sin(t*pi)-.078*t,z+.021)
            a,b=pt(u),pt(v)
            m.beam(a,b,.024,LIMESTONE,PLASTER)
            for t in (-1,1):
                reach=(.202-.101*u)*t
                grain(a,add(b,(s*.131,reach,.025)),.053-.021*u,PORTLAND)
        for t in (-1,1):
            grain((.411*s,-.132,z+.061),(.814*s,.269*t,z+.098),.064,SHELL)


def _lunette(m,detailed):
    """Fan-shaped iron glazing in a deep ashlar reveal."""
    r=2.082
    spring=3.346
    top=5.795
    for s in (-1,1):
        h._panel(m,s*(2.649+r)/2,(top+spring)/2,0,2.649-r,top-spring,LIMESTONE,STONE)
    h._panel(m,0,3.233,0,5.293,.228,LIMESTONE,STONE)
    for j in range(32):
        a,b=j*pi/32,(j+1)*pi/32
        def pt(theta,radius,z):return (radius*cos(theta),spring+radius*sin(theta),z)
        u,v=pt(a,r,0),pt(b,r,0)
        m.face([u,v,(v[0],top,0),(u[0],top,0)],LIMESTONE,STONE,Z)
        m.face([u,v,pt(b,r,-.169),pt(a,r,-.169)],MARL,PLASTER,(-cos(a),-sin(a),0))
        if j%2==0:
            a1,b1=a,(j+2)*pi/32
            for k,(r0,r1) in enumerate(((.504,1.122),(1.122,1.675),(1.675,r))):
                # One trading floor behind the glass. Lamps illuminate the
                # lower panes together, with a dark reflecting band above.
                warm=k==0 or j in (0,30)
                c=('cc995f','c89f66','d9b783')[k] if warm else STEEL_BLUE
                p=[pt(a1,r0,-.15),pt(a1,r1,-.15),pt(b1,r1,-.15),pt(b1,r0,-.15)]
                m.face(p,c,WINDOW if warm else DARK_GLASS,Z,(1.,.716,.818,1.),variation=.258)
            m.beam(pt(a,.471,-.107),pt(a,r+.005,-.107),.052 if j%4==0 else .031,BOTTLE,IRONWORK)
            if j>0 and j%4==0:
                m.beam(pt(a,.561,-.077),pt(a,r-.012,-.077),.016,BRONZE,METAL)
        m.face([pt(a,.548,-.141),pt(b,.548,-.141),(0,spring,-.141)],'d5ab71',WINDOW,Z,variation=.258)
    for radius,dz,wt in ((.547,-.085,.052),(1.14,-.088,.052),(1.674,-.092,.041),(2.073,-.09,.066)):
        h._hoop(m,0,spring,dz,radius,wt,BOTTLE,IRONWORK,32,0,pi)
        if radius<.6 or radius>2.:h._hoop(m,0,spring,dz+.009,radius-.016,.019,GOLD,BRASSWORK,32,0,pi)
    for j in range(1,8):
        a=j*pi/8
        h._stroke(m,(0,spring),(.517*cos(a),spring+.517*sin(a)),-.087,.019,PITCH,IRONWORK)
    h._arc_band(m,0,spring,0,r,.153,.086,PORTLAND,PLASTER,25,True)
    h._hoop(m,0,spring,.099,r+.167,.026,SHELL,PLASTER,36,0,pi)
    h._hoop(m,0,spring,.101,r+.204,.021,MARL,PLASTER,36,0,pi)
    _keystone(m,0,spring+r+.128,.11,1.097)
    m.box(0,spring,-.023,4.366,.071,.286,BOTTLE,IRONWORK)
    m.box(0,3.251,.025,4.739,.126,.238,PORTLAND,PLASTER)
    for s in (-1,1):
        x=s*2.449
        m.box(x,4.473,.074,.405,2.543,.191,MARL,PLASTER)
        _column(m,x,3.114,.217,2.589,.315,2 if detailed else 1)
        if detailed:
            for y in (3.219,5.474):m.box(x,y,.2,.537,.091,.473,PORTLAND,PLASTER)
            m.box(x,5.372,.364,.042,.047,.274,BRONZE,BRASSWORK)
            m.beam((x,5.491,.304),(x,5.384,.472),.027,BOTTLE,IRONWORK)
            with m.at(x,0,.326):h._gaslight(m,0,5.351,.139,.758)


def _front(m):
    with m.at(0,0,2.884):
        _arcade(m,5.238,3,1.714,2.625,1.019,True)
        _sill(m,5.584,2.584,.005,[(.067,.272,0,MARL),(.065,.311,.079,SHELL),
                                      (.294,.216,.016,LIMESTONE),(.067,.374,.12,PORTLAND),
                                      (.071,.447,.187,SHELL),(.059,.305,.024,ASHLAR)])
        m.box(0,2.855,.146,4.319,.423,.137,INDIGO,ENAMEL)
        for s in (-1,1):
            m.box(0,2.855+s*.178,.218,4.237,.026,.025,GOLD,BRASSWORK)
            m.box(s*2.097,2.855,.217,.023,.373,.024,GOLD,BRASSWORK)
            h._profile(m,s*1.976,2.855,.208,.067,.027,12,GOLD,BRASSWORK)
            h._profile(m,s*1.976,2.855,.229,.041,.009,12,BRONZE,METAL)
            m.box(s*2.455,2.846,.116,.366,.391,.126,PORTLAND,PLASTER)
            h._profile(m,s*2.455,2.855,.177,.136,.039,10,ASHLAR,PLASTER)
            h._profile(m,s*2.455,2.855,.212,.097,.041,10,SHELL,PLASTER)
    with m.at(0,0,2.703):
        _lunette(m,True)
        # Stepped horizontal corona with alternating triglyph and dentil rows.
        _sill(m,5.426,5.687,.069,[(.052,.371,.02,SHELL),(.069,.399,.109,PORTLAND),
                                    (.135,.344,.091,MARL),(.085,.423,.215,PORTLAND),
                                    (.088,.532,.35,SHELL)])
        for i in range(23):
            x=(i-11)*.243
            m.box(x,5.882,.272,.124,.138,.122,PORTLAND,PLASTER)
            for j in (-1,1):m.box(x+j*.031,5.882,.337,.011,.104,.026,MARL,PLASTER)
        # Broad pediment, wheat cartouche and palmette sprays.
        m.face([(-2.842,6.064,.129),(2.842,6.064,.129),(0,7.417,.129)],LIMESTONE,STONE,Z)
        m.face([(-2.749,6.065,-.852),(2.749,6.065,-.852),(0,7.368,-.852)],MARL,STONE,(0,0,-1))
        m.face([(-2.749,6.065,-.852),(2.749,6.065,-.852),(2.842,6.064,.129),(-2.842,6.064,.129)],
               ASHLAR,PLASTER,(0,-1,0))
        for s in (-1,1):
            m.face([(2.842*s,6.064,.129),(0,7.417,.129),(0,7.368,-.852),(2.749*s,6.065,-.852)],
                   SLATE_BLUE,SLATES,Y)
            for y,z,w,c in ((6.07,.233,.142,SHELL),(6.006,.187,.052,MARL),(6.135,.176,.095,PORTLAND)):
                m.beam((2.921*s,y,z),(0,y+1.424,z),w,c,PLASTER,.106)
            for j in range(14):
                t=(j+.586)/14
                x=2.68*s*t
                y=7.336-1.301*t
                m.box(x,y,.219,.074,.069,.137,PORTLAND,PLASTER)
            _urn(m,2.764*s,6.174,.221,.826)
        with m.at(0,6.535,.197):_wheat(m,0)
        _urn(m,0,7.497,.197,.991)


def _vault(m):
    """Double-curvature profile of the iron-and-glass hall. Each roof pane
    sits between continuous wrought ribs, with opaque slate along the eaves."""
    radius=2.581
    rise=2.33
    y0=4.303
    z0,z1=-2.691,2.487
    steps,bays=28,10
    def pt(i,j,r=.0):
        t=i*pi/steps
        return ((radius+r)*cos(t),y0+(rise+r)*sin(t),z0+(z1-z0)*j/bays)
    for i in range(steps):
        for j in range(bays):
            opaque=i<5 or i>22 or j in (0,9)
            k=SLATES if opaque else (WINDOW if i in (11,16) else DARK_GLASS)
            c=SLATE_BLUE if opaque else ('c3b89a' if k==WINDOW else STEEL_BLUE)
            m.face([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],c,k,Y,variation=.647 if k==WINDOW else 0.)
        for j in range(bays+1):
            width=.073 if j in (0,1,5,9,10) else .043
            m.beam(pt(i,j,.011),pt(i+1,j,.011),width,BOTTLE,IRONWORK,.071)
        if 4<i<24:
            m.beam(pt(i,.941,.015),pt(i,9.058,.015),.028,STEEL_BLUE,METAL)
    for s,i in ((-1,0),(1,bays)):
        for j in range(steps):
            a,b=pt(j,i,-.004),pt(j+1,i,-.004)
            m.face([a,b,(0,y0-.164,a[2])],SLATE_BLUE,SLATES,(0,0,s))
        for side in (-1,1):
            m.box(side*2.532,4.031,pt(0,i)[2]-.163*s,.168,.982,.433,LIMESTONE,STONE)
    # Raised ridge lantern with cast iron cresting and small bronze spikes.
    m.box(0,6.666,-.182,.607,.257,4.594,INDIGO,IRONWORK)
    for s in (-1,1):
        for j in range(3):m.box(s*.329,6.615+.071*j,-.181,.057,.026,4.566,VERDIGRIS,METAL)
        for j in range(10):m.box(s*.339,6.704,-2.371+j*.478,.043,.212,.037,PITCH,IRONWORK)
    with m.at(0,0,-.182,pi/2):m.roof(0,6.806,0,4.783,.182,.818,BOTTLE,.211,.061,ROOF)
    for j in range(20):
        z=j*.213-2.213
        m.cyl(0,6.997,z,.015,.196,BOTTLE,METAL,5,.021)
        m.cyl(0,7.181,z,.04,.066,GOLD,BRASSWORK,6,.009)
        if j:
            for a,b in ((7.09,7.177),(7.177,7.09)):m.beam((0,a,z-.213),(0,b,z),.015,BOTTLE,METAL)


def _upper_window(m,x,y,z,w,r,hgt,bright,ornate=False):
    """Recessed arched sash in grey sandstone with a projecting archivolt."""
    with m.at(x,y,z):
        spring=hgt-r
        c=LIGHT if bright else INDIGO
        glass=WINDOW if bright else DARK_GLASS
        q=m.point((0,spring,0))
        light=(.523*q[0]+.291*q[2]+.181)%1
        h._panel(m,0,spring*.5,.025,r*2,spring,c,glass,[1.,.927,.644,.712],light)
        for s in (-1,1):
            m.box(s*(r+.049),spring*.5,.087,.094,spring+.033,.127,PORTLAND,PLASTER)
            m.box(s*(r+.042),spring,.113,.137,.089,.149,SHELL,PLASTER)
            h._panel(m,s*(r-.012),.5*spring,.036,.031,spring,BOTTLE,IRONWORK)
        for j in range(10):
            a,b=j*pi/10,(j+1)*pi/10
            m.face([(r*cos(a),spring+r*sin(a),.025),(r*cos(b),spring+r*sin(b),.025),
                    (0,spring,.025)],c,glass,Z,[.68,.711,1.],variation=light)
        for a in (pi/4,pi/2,3*pi/4):
            h._stroke(m,(0,spring),(r*cos(a),spring+r*sin(a)),.04,.021,BOTTLE,IRONWORK)
        h._arc_band(m,0,spring,.022,r,.079,.116,SHELL,PLASTER,9,True)
        h._hoop(m,0,spring,.036,r,.022,BOTTLE,IRONWORK,12,0,pi)
        h._panel(m,0,.5*spring,.047,.031,spring,BOTTLE,IRONWORK)
        for t in (.48,1.):m.box(0,spring*t,.053,2*r,.032,.038,BOTTLE,IRONWORK)
        m.box(0,-.039,.082,w,.087,.243,SHELL,PLASTER)
        if ornate:
            m.box(0,-.109,.064,w-.092,.053,.182,MARL,STONE)
            for s in (-1,1):
                m.box(s*(r-.017),-.143,.076,.089,.104,.16,PORTLAND,PLASTER)


def _balustrade(m,w):
    m.box(0,.049,0,w,.1,.249,PORTLAND,PLASTER)
    m.box(0,.432,0,w,.085,.204,SHELL,PLASTER)
    for s in (-1,1):
        m.box(s*(w*.5-.074),.242,0,.156,.355,.153,LIMESTONE,PLASTER)
        m.box(s*(w*.5-.074),.445,0,.189,.106,.204,SHELL,PLASTER)
    n=round((w-.272)/.203)
    for i in range(n):
        x=(w-.286)*((i+.5)/n-.5)
        m.lathe(x,.093,0,[(0,.061),(.064,.043),(.129,.067),(.206,.048),(.251,.031),(.31,.051)],
                PORTLAND,PLASTER,7)


def _corner(m,front):
    # Paired shop openings on the lower arcade and a triple-light window at
    # the merchant offices. Water tables mark each of the floor transitions.
    if front:
        with m.at(0,0,2.812):
            _arcade(m,2.434,2,1.684,2.479,.897)
            for s in (-1,1):
                m.box(s*1.299,1.481,-.069,.156,2.29,.33,ASHLAR,STONE)
    else:
        m.box(0,1.448,2.33,2.681,2.218,.846,MARL,STONE)
        with m.at(0,.338,2.763):h._sliding_door(m,1.577,1.577,BOTTLE)
        for x in (-1.141,1.141):
            for i in range(6):m.box(x,.573+.31*i,2.786,.313,.291,.177,LIMESTONE,PLASTER)
        m.box(0,2.107,2.772,1.972,.21,.256,PORTLAND,PLASTER)
        m.box(0,2.236,2.822,2.146,.103,.311,SHELL,PLASTER)
    # The office projects clear of the older side arcade.
    m.box(0,3.389,1.809,2.699,2.074,2.077,'afa690',STONE)
    for y,w,d,hgt,c in ((2.423,2.872,2.262,.124,MARL),(2.498,2.976,2.305,.091,SHELL),
                         (2.567,2.843,2.238,.074,PORTLAND),(4.208,2.814,2.161,.102,LIMESTONE),
                         (4.301,2.912,2.237,.102,SHELL),(4.413,3.021,2.337,.152,PORTLAND)):
        m.box(0,y,1.814,w,hgt,d,c,PLASTER)
    for s in (-1,1):
        for i in range(7):
            m.box(s*1.235,2.711+i*.219,2.866,.256,.203,.189,PORTLAND if i%2 else LIMESTONE,PLASTER)
    for i in (-1,0,1):
        _upper_window(m,.715*i,2.916,2.837,.657,.224 if i else .302,1.033 if i else 1.159,
                      i!=1 or front,True)
    if front:
        with m.at(0,2.557,3.116):_balustrade(m,2.592)
        m.box(0,2.518,2.963,2.73,.132,.559,PORTLAND,PLASTER)
        for x in (-1.043,-.336,.336,1.043):
            m.beam((x,2.328,2.871),(x,2.473,3.19),.087,ASHLAR,PLASTER)
    else:
        m.box(0,2.727,2.891,2.588,.219,.101,PORTLAND,PLASTER)
        for i in range(11):m.box((i-5)*.207,2.736,2.952,.133,.111,.044,MARL,PLASTER)
    if front:
        # Flared French pavilion roofs with cast ridge caps, urns and a small
        # vent front. The two towers frame the actual grain hall.
        with m.at(0,0,1.831):
            h._rect_hip(m,4.461,4.734,3.052,2.43,2.551,1.983,SLATE_BLUE,SLATES,3)
            h._rect_hip(m,4.729,5.771,2.55,1.978,1.514,.923,INDIGO,SLATES,4)
            m.box(0,5.782,0,1.612,.083,1.011,OXIDE,METAL)
            m.box(0,5.836,0,1.51,.054,.927,INDIGO,SLATES)
            for s in (-1,1):
                for t in (-1,1):
                    m.box(s*.621,5.945,t*.341,.027,.21,.028,BOTTLE,IRONWORK)
                    m.cyl(s*.621,6.029,t*.341,.035,.082,GOLD,BRASSWORK,6,.014)
                m.box(0,6.016,.344*s,1.267,.022,.025,BOTTLE,IRONWORK)
                m.box(s*.623,6.016,0,.024,.023,.701,BOTTLE,IRONWORK)
            for i in range(7):
                for s in (-1,1):m.box(.148*(i-3),5.936,.344*s,.019,.168,.022,BOTTLE,IRONWORK)
            for s in (-1,1):
                _urn(m,s*1.304,4.486,1.129,.688)
            h._loft(m,0,4.694,1.018,'9f8664',True)
    else:
        with m.at(0,0,1.823):
            m.roof(0,4.497,0,3.034,1.068,2.376,SLATE_BLUE,.93,.074,SLATES)
            h._loft(m,0,4.579,1.076,'9f8866',False)


def _sides(m):
    for s in (-1,1):
        with m.at(5.504*s,0,-.088,s*pi/2):
            _arcade(m,5.403,4,1.667,2.489,.951)
            m.box(0,3.324,-.637,5.531,1.798,1.206,LIMESTONE,STONE)
            for j in range(4):
                x=(j-1.5)*1.349
                _upper_window(m,x,2.878,-.032,.962,.335,1.014,j%3!=1,True)
            for i in range(5):
                x=(i-2)*1.348
                m.box(x,3.362,.038,.246,1.741,.189,PORTLAND,PLASTER)
                for dy in (2.807,3.575,4.062):
                    m.box(x,dy,.058,.291,.087,.215,SHELL,PLASTER)
                if i in (1,3):
                    m.cyl(x,.147,.192,.047,3.976,'52766e',IRONWORK,8)
                    m.cyl(x,4.113,.192,.059,.263,OXIDE,METAL,8,.109)
                    for y in (.514,2.142,3.021,4.037):m.cyl(x,y,.192,.067,.038,BRONZE,METAL,7)
            m.box(0,2.457,-.042,5.705,.147,.422,SHELL,PLASTER)
            m.box(0,2.633,-.021,5.696,.206,.28,MARL,STONE)
            m.box(0,2.78,-.031,5.684,.095,.334,SHELL,PLASTER)
            m.box(0,4.174,-.05,5.802,.112,.289,PORTLAND,PLASTER)
            h._frieze(m,0,4.244,.088,5.552,.188,.128)
            m.box(0,4.353,-.004,5.931,.111,.379,SHELL,PLASTER)
            m.box(0,4.432,.073,5.913,.055,.389,OXIDE,METAL)
        # Shallow slate pitches cover the side aisles, divided from the main
        # iron vault by a slate-lined valley gutter.
        with m.at(4.087*s,0,-.127,pi/2):
            m.roof(0,4.41,0,3.944,.966,3.139,SLATE_BLUE,.431,.051,SLATES)
            for j in range(2):
                for t in (-1,1):
                    x=(j-.5)*.912
                    m.beam((x,4.427,t*1.514),(x,5.401,0),.031,'58697a',METAL)
        for z in (-2.219,.262):
            x=s*3.319
            m.box(x,4.876,z,.51,1.141,.404,LIMESTONE,STONE)
            m.box(x,5.364,z,.561,.089,.456,PORTLAND,PLASTER)
            m.box(x,5.478,z,.613,.152,.478,MARL,STONE)
            for side in (-1,1):
                m.cyl(x+.128*side,5.552,z,.092,.212,BRONZE,MASONRY,8,.072)
                m.cyl(x+.128*side,5.747,z,.096,.069,BASALT_DARK,MASONRY,8)
                m.cyl(x+.128*side,5.814,z,.072,.012,PITCH,IRONWORK,8)
        with m.at(4.152*s):_corner(m,True)
        with m.at(4.152*s,0,-.266,pi):_corner(m,False)


def _rear(m):
    with m.at(0,0,-2.921,pi):
        _arcade(m,5.218,3,1.711,2.601,1.04)
        _sill(m,5.571,2.522,-.061,[(.096,.393,.103,PORTLAND),(.39,.261,.016,MARL),
                                    (.082,.429,.105,SHELL),(.089,.354,.062,PORTLAND)])
        for i in range(11):
            x=(i-5)*.441
            m.box(x,2.809,.086,.319,.177,.074,LIMESTONE,PLASTER)
    with m.at(0,0,-2.887,pi):
        _lunette(m,False)
        m.box(0,5.747,.041,5.43,.227,.357,PORTLAND,PLASTER)
        for j in range(18):
            m.box((j-8.5)*.292,5.918,.035,.199,.139,.262,SHELL,PLASTER)
        m.box(0,6.018,.025,5.563,.098,.343,PORTLAND,PLASTER)
        for s in (-1,1):
            m.box(s*2.511,6.064,.024,.32,.37,.359,SHELL,PLASTER)
            _urn(m,2.511*s,6.253,.03,.821)
        m.box(0,6.212,.023,2.195,.386,.412,MARL,PLASTER)
        m.box(0,6.439,.038,2.334,.107,.456,SHELL,PLASTER)


def north_exchange() -> Mesh:
    m=Mesh('north_exchange')
    # The whole building fits one 12 by 7 plot, including returned steps.
    m.box(0,.158,-.092,11.563,.316,6.278,ASHLAR,STONE)
    m.box(0,.328,-.095,11.648,.052,6.301,PORTLAND,PLASTER)
    for i in range(4):
        z=3.374-.134*i
        m.box(0,.043+i*.082,z,5.831-.064*i,.086,.202,LIMESTONE,STONE)
    for s in (-1,1):
        m.box(s*2.92,.16,3.172,.282,.32,.528,MARL,STONE)
        m.box(s*2.92,.328,3.172,.319,.056,.549,SHELL,PLASTER)
    m.box(0,1.478,-.06,9.034,2.236,3.469,'686358',STONE)
    m.box(0,3.286,-.051,8.904,1.727,5.069,ASHLAR,STONE)
    # Two end diaphragms support the fanlights without clipping the curved
    # vault from below. The office block stops at its actual eaves.
    m.box(0,3.751,-.073,5.552,1.322,5.036,'887f70',STONE)
    for s in (-1,1):
        z=2.391 if s==1 else -2.564
        m.box(0,4.354,z,5.379,2.732,.261,MARL,STONE)
        for t in (-1,1):
            x=t*2.637
            m.box(x,4.398,z+.143*s,.206,2.686,.345,LIMESTONE,STONE)
            m.box(x,2.093,z+.026*s,.341,3.472,.619,MARL,STONE)
            m.box(x,5.69,z+.165*s,.253,.134,.423,PORTLAND,PLASTER)
            m.box(x,3.209,z+.183*s,.259,.108,.39,PORTLAND,PLASTER)
    for x in (-2.759,2.759):
        m.box(x,3.179,-.101,.136,2.112,4.904,MARL,STONE)
    _front(m)
    _rear(m)
    _sides(m)
    _vault(m)
    return m


def library() -> list[Mesh]:
    return [north_exchange()]
