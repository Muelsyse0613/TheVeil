"""Mechanical stores, granary, frontier camp and contractor's staging.

Yards are deliberately compact, with the loading apron facing +Z. Each has a
different roof silhouette and a separate lighting/walk layer. They can be
reached from the mountain roads even before a settlement is chartered.
"""
from frontier_land import *
import railway as rail
import colliery as pit
import harbour as dock
import valley
import heritage as victorian
import passland as post

def panel(m,x,y,z,w,h,c,k=PLAIN):
    victorian._panel(m,x,y,z,w,h,c,k)

def sash(m,x,y,z,w,h,lit=True,trim=LIME,shutters=False,glazing=2):
    """Bottom centre coordinates, deep timber sash and stone header."""
    y+=h*.5
    panel(m,x,y,z+.006,w+.15,h+.16,'282723',TIMBER)
    for s in (-1,1):
        xx=x+s*(w*.5+.036)
        m.box(xx,y,z+.036,.071,h+.074,.107,trim,PLASTER)
        if shutters:
            xx+=s*(.089+w*.235)
            m.box(xx,y,z+.022,w*.448,h,.062,FERRO,TIMBER)
            for u in (-.37,.35):
                m.box(xx,y+h*u,z+.068,w*.451,.043,.052,'496659',PAINTED)
            for u in range(5):
                panel(m,xx,y+(u-2)*h*.108,z+.058,w*.345,.042,'2b3c32',ENAMEL)
    m.box(x,y+h*.5+.052,z+.049,w+.23,.102,.158,trim,PLASTER)
    m.box(x,y-h*.5-.029,z+.07,w+.211,.083,.174,trim,STONE)
    panel(m,x,y,z+.021,w,h,LANTERN if lit else '384449',WINDOW if lit else DARK_GLASS)
    for t in range(1,glazing):
        panel(m,x+w*(t/glazing-.5),y,z+.039,.025,h,FERRO,IRONWORK)
    for t in (.02,.56,.982):
        panel(m,x,y+h*(t-.5),z+.042,w,.029,FERRO,IRONWORK)

def freight_door(m,x,y,z,w,h,c=OAK):
    """Double boarded gate, iron straps, latch and wall-mounted stop."""
    with m.at(x,y,z):
        panel(m,0,h/2,.007,w+.085,h+.029,INK,IRONWORK)
        for j in range(14):
            s=-1 if j<=6 else 1
            panel(m,(j-6.5)*w/14+.006*s,h*.49,.031,w/15.2,h*.963,tint(c,1.+.129*cos(4.45*j)),TIMBER)
        for s in (-1,1):
            for t in (.134,.769):
                m.box(w*.25*s,h*t,.049,w*.478,.072,.035,IRON,IRONWORK)
                for r in (.11,.425):
                    m.rod((s*w*r,h*t,.069),(s*w*r,h*t,.096),.016,ASH,METAL,5)
            m.beam((w*.443*s,h*.144,.059),(.04*s,h*.754,.059),.041,tint(c,1.216),TIMBER,.087)
            m.box(.049*s,.44*h,.089,.041,.142,.056,GILT,BRASSWORK)
            m.box(s*(w*.5+.061),h*.497,.055,.123,h,.181,TAR,TIMBER)
        m.box(0,h+.016,.063,w+.336,.149,.196,ASH,STONE)
        m.box(0,h-.017,.169,w+.202,.047,.082,STEEL,IRONWORK)

def chimney(m,x,y,z,h=5.4,r=.29,c=BRICK,hoops=True):
    m.box(x,y+h*.103,z,2.75*r,h*.206,2.75*r,tint(c,.73),MASONRY)
    m.box(x,y+h*.207,z,3.14*r,.156,3.14*r,ASH,STONE)
    m.cyl(x,y+h*.209,z,r*1.242,h*.79,c,MASONRY,15,.777*r)
    if hoops:
        for j in range(5):
            t=.357+j*.142
            m.cyl(x,y+t*h,z,r*(1.307-(t-.209)*.59),.054,IRON,IRONWORK,15,caps=False)
    m.cyl(x,y+h-.27,z,r*.998,.099,tint(c,.88),MASONRY,15)
    m.cyl(x,y+h-.104,z,r*1.09,.158,'655347',STONE,15)
    m.cyl(x,y+h+.051,z,r*.745,.012,COKE,IRONWORK,15)

def handrail(m,a,b,h=.516,gap=.94,col=FERRO,boards=False,skip=0):
    if not boards:
        pit._guard(m,a,b,h,gap,col,skip)
        return
    n=max(1,round(math.dist(a,b)/gap))
    for i in range(skip,n+1):
        p=mix(a,b,i/n)
        m.box(p[0],p[1]+h*.48,p[2],.077,h+.105,.077,col,TIMBER)
        m.box(p[0],p[1]+h+.038,p[2],.086,.036,.09,'77644d',TIMBER)
    for t in (.43,.925):
        m.beam(add(a,scale(Y,t*h)),add(b,scale(Y,t*h)),.042,tint(col,1.3),TIMBER,.086)

def yardsurface(m,w,d,c='887861',kind=GRAVEL,y=.088):
    # Thin, keyed apron on aggregate. Kerb stones around three sides only.
    m.box(0,y-.148,0,w,.253,d,tint(c,.87),STONE,bottom=False)
    m.box(0,y-.039,0,w-.056,.081,d-.056,c,kind,bottom=False)
    for s in (-1,1):
        m.box(s*(w*.5-.061),y-.021,-.071,.126,.096,d-.073,ASH,STONE,bottom=False)
        m.box(s*(w*.5-1.03),y-.015,d*.5-.068,2.019,.096,.128,SAND,STONE,bottom=False)
    m.prism((0,y-.061,d*.5+.049),((w-4.)*.5,0,0),(0,.044,0),(0,-.051,.193),c,kind,bottom=False)

def siding(m,x,y,z,w,d,h,c,boards=13):
    m.box(x,y+h*.5,z,w,h,d,tint(c,.582),TIMBER)
    for j in range(boards):
        s=1-(j%2)*.07
        for face in (-1,1):
            m.box(x,y+(j+.5)*h/boards,z+face*(.5*d+.022),w+.024,.933*h/boards,.048,tint(c,s),TIMBER,bottom=False)
            m.box(x+face*(.5*w+.022),y+(j+.5)*h/boards,z,.04,.933*h/boards,d,tint(c,s),TIMBER,bottom=False)

def small_lodge(m,colour='7c6143',roof='495a54',lit=True):
    # Tool shed and bunkroom, with a stove flue and a felt porch.
    siding(m,0,.162,0,3.24,2.19,1.593,colour,11)
    m.box(0,.096,0,3.477,.216,2.415,ASH,STONE)
    valley._gable(m,3.32,2.281,1.761,.81,colour,roof,SHINGLE,.189,'8a7357',TIMBER)
    for r in (-pi/2,pi/2):
        with m.at(rot=r):
            sash(m,0,.671,1.68,.611,.621,lit,'b7a083',True)
            panel(m,0,1.935,1.678,.429,.29,INK,IRONWORK)
            for j in range(4):panel(m,0,1.823+j*.065,1.69,.437,.031,FIR,TIMBER)
    for r in (0,pi):
        with m.at(rot=r):
            for x in (-1.074,1.074):sash(m,x,.68,1.144,.517,.583,lit,'b8a585')
            if r:
                sash(m,0,.68,1.144,.517,.583,lit,'b8a585')
            else:
                freight_door(m,0,.19,1.14,.715,1.16,FERRO)
                panel(m,0,1.048,1.247,.452,.278,'ffcd85',WINDOW if lit else DARK_GLASS)
                m.box(0,.134,1.48,1.072,.137,.637,OAK,TIMBER)
                m.box(0,.062,1.829,1.129,.127,.218,FIR,TIMBER)
                m.prism((0,1.573,1.581),(.923,0,0),(0,.038,0),(0,-.141,.437),roof,ROOF)
                for x in (-.723,.723):
                    m.box(x,.755,1.909,.084,1.469,.084,FIR,TIMBER)
                    m.beam((x,1.11,1.91),(x,1.571,1.39),.057,OAK,TIMBER)
            for x in (-1.61,1.61):
                m.box(x,.969,1.111,.12,1.581,.119,FIR,TIMBER)
    m.cyl(-1.074,1.895,-.42,.122,1.128,IRON,IRONWORK,9)
    m.cyl(-1.074,2.97,-.42,.162,.099,STEEL,METAL,9)
    m.cyl(-1.074,3.054,-.42,.097,.072,INK,IRONWORK,9)

def camp():
    m=Mesh('fr_survey_house')
    yardsurface(m,7.48,5.49,'836f55',SOIL)
    with m.at(-1.379,.094,-.713,-.019):
        small_lodge(m)
    for i in range(11):
        z=1.213+.089*i
        m.box(-1.214,.122,z,1.31,.062,.083,tint(OAK,.67+.21*sin(i)),TIMBER)
    for side in (-1,1):
        if side<0:
            handrail(m,(-3.59,.08,-2.52),(-3.59,.08,2.01),.512,1.,FIR,True)
        handrail(m,(side*.74,.09,-2.597),(side*3.41,.09,-2.597),.58,1.3,FIR,True)
    post._flag(m,.535,.084,1.29,3.63,SIGNAL)
    for a in (0,2.3,4.2):
        pt=(.535+.63*cos(a),.082,1.29+.63*sin(a))
        dock._cable(m,(.535,2.713,1.29),pt,.061,.012,CORD,4)
        m.cyl(*pt,.049,.14,FIR,TIMBER,5)
    for i in range(5):
        m.cyl(3.312,.069,1.12+i*.191,.079,.37+(i%2)*.04,FIR,TIMBER,6)
    for z in (1.15,1.748):
        m.box(3.08,.293,z,.689,.083,.072,OAK,TIMBER)
    for j in range(6):
        z=.951+.221*j
        m.rod((2.881,.402,z),(3.393,.402,z),.095,'a1855b',BARK,7)
    post._case(m,-2.741,.104,1.079,.06,.753,True)
    return m

def grain_bin(m,x,z):
    """Riveted grain cistern with ventilating crown and access cage."""
    m.cyl(x,.088,z,1.136,.578,ASH,STONE,24)
    m.cyl(x,.631,z,1.16,.168,LIME,PLASTER,24)
    m.cyl(x,.775,z,1.031,3.718,'998567',ALLOY,24)
    for j in range(8):
        m.cyl(x,.815+j*.519,z,1.064,.056,'655544',IRONWORK,24,caps=False)
    for j in range(12):
        with m.at(x,0,z,TAU*j/12):
            m.box(0,2.636,1.026,.044,3.698,.048,'736954',METAL)
            for q in (1.456,3.517):
                m.box(0,q,1.061,.061,.052,.023,SAND,METAL)
    m.cyl(x,4.491,z,1.17,.676,GLAZE,ROOF,24,.223)
    m.cyl(x,5.113,z,.273,.208,FERRO,IRONWORK,12)
    m.cyl(x,5.266,z,.362,.227,PATINA,ROOF,12,.048)
    for j in range(10):
        a=TAU*j/10
        m.beam((x+1.154*cos(a),4.516,z+1.154*sin(a)),(x+.263*cos(a),5.151,z+.263*sin(a)),.022,'829581',METAL)
    with m.at(x,0,z+1.159):
        pit._rungs(m,0,0,.407,4.651,.389)
        for y in (.621,1.963,3.315,4.256):
            for s in (-.191,.191):
                m.box(s,y,-.108,.031,.031,.233,IRON,IRONWORK)
        panel(m,.514,1.829,-.199,.344,.22,BRASS,BRASSWORK)

def granary():
    m=Mesh('fr_granary')
    yardsurface(m,7.78,5.74,'918575',TARMAC)
    for x in (-2.229,2.229):grain_bin(m,x,-.813)
    # Ribbed hoist shaft between two ventilated bins.
    m.box(0,2.833,-.853,2.056,5.527,2.48,'9e6147',MASONRY,.54)
    m.box(0,.247,-.853,2.266,.322,2.654,ASH,STONE)
    m.box(0,5.477,-.853,2.329,.19,2.71,LIME,PLASTER)
    for r in (0,pi):
        with m.at(0,0,-.853,r):
            for side in (-1,1):
                m.box(side*.963,2.983,1.267,.18,4.993,.21,'c2a07b',PLASTER)
            freight_door(m,0,.583 if not r else .117,1.239,1.253,1.391,'456353')
            for y in (2.439,3.998):
                for x in (-.339,.339):sash(m,x,y,1.243,.335,.873,True,LIME,False,1)
            m.box(0,3.651,1.263,2.187,.15,.192,LIME,PLASTER)
            m.box(0,4.718,1.457,.119,.167,.553,FERRO,IRONWORK)
            m.rod((0,4.7,1.714),(0,3.878,1.714),.012,INK,IRONWORK,5)
            m.box(0,3.901,1.719,.105,.115,.057,BRASS,BRASSWORK)
    for side in (-1,1):
        with m.at(0,0,-.853,side*pi*.5):
            m.box(0,5.498,1.718,1.111,.232,2.134,'72573b',TIMBER)
            for x in (-.382,.382):
                m.beam((x,4.358,1.04),(x,5.516,2.565),.092,FIR,TIMBER)
            for side in (-1,1):
                handrail(m,(side*.48,5.59,1.122),(side*.48,5.59,2.768),.48,.842)
                m.box(side*.508,5.514,1.918,.042,.159,1.676,IRON,IRONWORK)
            for t in range(7):
                m.box(0,5.617,1.195+t*.242,1.109,.027,.039,'766442',TIMBER)
            handrail(m,(-.48,5.593,2.761),(.48,5.593,2.761),.48,.84,skip=1)
            panel(m,0,5.94,1.116,.748,.669,'2b3935',TIMBER)
            panel(m,0,5.966,1.124,.327,.344,'936546',TIMBER)
            m.box(.417,5.953,1.146,.064,.656,.093,LIME,PLASTER)
    with m.at(0,0,-.853):
        m.box(0,5.918,0,2.187,.737,2.592,'71523f',TIMBER)
        for r in (0,pi):
            with m.at(rot=r):
                for j in range(10):
                    panel(m,(j-4.5)*.204,5.917,1.298,.18,.53,INK,IRONWORK)
                for y in (5.747,5.941,6.073):
                    m.box(0,y,1.308,2.094,.042,.084,OAK,TIMBER)
        valley._gable(m,2.184,2.596,6.23,.83,'765644',FERRO,ROOF,.122,FIR,TIMBER)
        for x in (-1.014,-.492,0,.492,1.014):
            for a in (-1,1):
                m.beam((x,6.262,a*1.418),(x,7.177,0),.032,'6c7769',METAL)
        m.box(0,7.342,0,.712,.447,.49,TAR,TIMBER)
        for j in range(4):m.box(0,7.203+j*.096,0,.759,.048,.553,OAK,TIMBER)
        m.roof(0,7.581,0,.891,.23,.736,PATINA,.142)
    m.box(0,.322,1.112,3.164,.497,1.374,'897454',STONE)
    for j in range(6):
        m.box(0,.575,.557+.226*j,3.255,.083,.212,tint(OAK,.855+.119*(j%2)),TIMBER)
    for j in range(4):
        m.box(0,.538-j*.132,1.902+.213*j,1.172,.156,.224,ASH,STONE)
    m.prism((0,2.256,1.119),(1.642,0,0),(0,.036,0),(0,-.184,.714),GLAZE,ROOF)
    for j in range(7):
        x=(j-3)*.538
        m.beam((x,2.112,1.842),(x,2.483,.394),.028,'708171',METAL)
    m.box(0,2.056,1.846,3.423,.091,.086,'626f62',IRONWORK)
    for s in (-1,1):
        m.box(s*1.478,1.326,1.66,.073,1.503,.073,FERRO,IRONWORK)
        m.beam((s*1.479,1.767,1.659),(s*1.479,2.279,1.16),.058,STEEL,IRONWORK)
        m.box(s*.698,.294,2.194,.051,.431,.061,IRON,IRONWORK)
        m.beam((s*.698,1.169,1.748),(s*.698,.644,2.639),.046,FERRO,IRONWORK)
        m.box(s*.698,.439,2.612,.052,.442,.056,IRON,IRONWORK)
    return m

def bunker():
    """Dark open bins, skip hoist and a bonded weigh office."""
    m=Mesh('fr_bunker')
    yardsurface(m,7.78,5.73,'61594e',GRAVEL)
    x0=-.931
    for x in (-2.033,.172):
        m.box(x,.411,-.611,2.123,.641,3.416,'373230',TIMBER)
        pit._spoil(m,x,.756,-.654,2.221,3.209,1.534,613+int(x*133),21)
    for z,cnt in [(-2.334,7),(1.115,5)]:
        for j in range(cnt):
            m.box(x0,.211+j*.197,z,4.651,.184,.138,tint('5e4630',1.05+.136*sin(j)),TIMBER)
        for j in range(7):
            m.box(x0+(j-3)*.746,cnt*.101+.118,z+math.copysign(.11,z),.096,.2*cnt+.12,.117,IRON,IRONWORK)
    for j in (-1,0,1):
        x=x0+j*2.276
        m.box(x,.761,-.593,.18,1.343,3.587,'71634e',STONE)
        m.box(x,1.459,-.593,.231,.125,3.616,ASH,STONE)
    # Three overhead I-rails and a little traversing timber winch.
    for x in (-3.252,1.372):
        for z in (-2.498,1.411):
            m.box(x,.207,z,.388,.277,.393,ASH,STONE)
            pit._girder(m,(x,.211,z),(x,3.364,z),.179,.183,'544946')
            m.beam((x,2.605,z),(x,3.269,z+math.copysign(-.617,-z)),.086,STEEL,IRONWORK,.117)
        m.box(x,3.347,-.536,.153,.227,4.101,IRON,IRONWORK)
    for z in (-2.421,-.341,1.421):
        pit._girder(m,(-3.34,3.47,z),(1.467,3.47,z),.172,.235,RUST)
    m.box(-1.659,3.617,.206,.72,.118,2.76,'675343',TIMBER)
    m.box(-1.657,3.738,.211,.601,.223,.773,FERRO,IRONWORK)
    m.rod((-2.006,3.944,.247),(-1.301,3.944,.247),.158,'6d5538',BRASSWORK,11)
    for j in range(7):
        x=-1.943+.092*j
        m.rod((x,3.944,.247),(x+.027,3.944,.247),.187,COKE,IRONWORK,10,caps=False)
    for x in (-1.979,-1.353):
        m.box(x,3.827,.249,.073,.438,.457,'794c36',IRONWORK)
        for z in (-1.098,1.346):
            m.rod((x-.02,3.663,z),(x+.071,3.663,z),.102,'454443',IRONWORK,10)
    for s in (-1,1):
        x=-.934+2.31*s
        for z in (-2.498,1.411):
            m.box(x,3.351,z,.227,.292,.339,'69443b',IRONWORK)
            m.beam((x,2.535,z),(x-.912*s,3.293,z),.079,STEEL,IRONWORK,.104)
            for u in (-1,1):
                m.rod((x+u*.078,3.364,z+.165),(x+u*.078,3.364,z+.198),.026,GILT,METAL,6)
    pit._rungs(m,-3.419,.92,.116,3.694,.394,'724834')
    for y in (.298,1.775,3.201):
        m.box(-3.335,y,1.138,.182,.054,.534,IRON,IRONWORK)
    for s in (-1,1):
        m.rod((-1.677+s*.153,3.652,.219),(-1.677+s*.153,2.59,.219),.023,INK,IRONWORK,5)
        m.beam((-1.677,2.582,.219),(-1.677+s*.298,2.299,.219),.052,RUST,IRONWORK)
        m.prism((-1.677+s*.24,2.224,.212),(.221,-.131*s,0),(0,.044,0),(0,0,.276),IRON,IRONWORK)
        m.box(-1.677+s*.164,2.294,.222,.092,.073,.581,'6f6252',METAL)
    with m.at(2.605,.088,-.486):
        m.box(0,1.063,0,1.782,2.093,2.692,'874432',MASONRY)
        m.box(0,.168,0,1.903,.321,2.767,'665e52',STONE)
        for a in (0,pi):
            with m.at(rot=a):
                freight_door(m,-.258,.128,1.342,.686,1.225,FERRO)
                sash(m,.541,.752,1.342,.339,.621,True,LIME,False,1)
                panel(m,0,1.718,1.356,1.513,.252,INK,IRONWORK)
                for i in range(5):panel(m,0,1.614+i*.051,1.377,1.416,.025,OAK,TIMBER)
        for s in (-1,1):
            with m.at(rot=s*pi/2):
                for i in (-.634,.634):sash(m,i,.682,.894,.653,.773)
        with m.at(rot=pi/2):
            valley._gable(m,2.696,1.779,2.15,.942,BRICK,'3c4f54')
        chimney(m,.451,1.345,-.961,2.451,.164)
    m.box(.039,.129,2.09,6.312,.073,1.21,'484a46',IRONWORK)
    for j in range(4):
        m.box(.037,.169,1.57+j*.338,6.279,.041,.052,'8b7a5f',METAL)
    return m

def staging(style=0):
    """Contractors arrive with reusable scaffold and local masonry."""
    m=Mesh('fr_stage%d'%style)
    rng=random.Random(style+301)
    yardsurface(m,7.485,5.277,'80684d',SOIL,.052)
    # Open end at the door, stepped coursing under the active platform.
    for s in (-1,1):
        m.box(s*2.786,.13,-.335,.372,.273,3.28,ASH,STONE)
        m.box(0,.135,s*1.478-.344,5.645,.286,.369,'695e50',STONE)
        if style:
            m.box(s*2.755,.658,-.593,.275,.948,2.669,BRICK,MASONRY)
    if style:
        for j in range(5):
            m.box((j-2)*1.074,.581+(2-j)*.072,-1.806,1.074,.676+(2-j)*.147,.264,'99553c',MASONRY)
            m.box((j-2)*1.074,1.051+(2-j)*.141,-1.807,1.075,.131,.264,'b56d49',MASONRY)
        post._staging(m,.117,.051,1.51,run=5.462,h=2.91,bays=4,tiers=2)
        for j in range(4):
            m.box(-2.71+j*1.79,1.893,-1.72,.104,3.589,.113,FIR,TIMBER)
        for x in (-2.72,.916):m.beam((x,1.371,-1.746),(x+1.76,3.587,-1.746),.069,OAK,TIMBER)
    else:
        for i in range(5):
            x=-2.32+i*1.111
            for z in (-1.372,.942):
                m.box(x,.931,z,.102,1.754,.109,OAK,TIMBER)
                m.beam((x,1.795,z),(x,2.496,-.205),.091,'886147',TIMBER)
        for z in (-1.372,.942):m.box(-.09,1.724,z,4.613,.105,.11,FIR,TIMBER)
        m.box(-.09,2.512,-.205,4.614,.125,.139,FIR,TIMBER)
        for j in range(5):m.box(-1.586,.284+j*.164,-1.378,1.62,.139,.111,OAK,TIMBER)
        post._ladder(m,(-2.256,.059,1.551),(-2.256,2.244,.21))
    for j in range(4):
        x=-1.553+j*.847
        if j==1:continue
        for t in range(rng.randint(2,5)):
            m.box(x,.17+t*.218,-.394,.779,.192,.346,'9a5239' if style else OAK,MASONRY if style else TIMBER)
    for j in range(3):
        for k in range(4-j):
            z=1.589+.213*k+.09*j
            m.rod((.06,.154+j*.189,z),(2.744-rng.random()*.391,.154+j*.189,z),.092,'694d32',BARK,8)
    post._case(m,-2.892,.082,.209,rot=.12,size=.773)
    post._barrel(m,-3.249,.053,-1.21,.69)
    return m

def supply(p,key,x,y,z,rot=0,s=1.,apron=1.8,eaves=None):
    """One square contains every mutually exclusive state of a store."""
    w,d,h={'camp':(7.49,5.48,3.91),'bunker':(7.78,5.71,4.034),'granary':(7.78,5.74,7.95)}[key]
    p.flat(x,y,z,(w+.6)*s,(d+.69)*s,rot,apron,tag=key)
    if eaves is not None:h=eaves
    dims=(s*(abs(cos(rot))*w+abs(sin(rot))*d),s*h,s*(abs(cos(rot))*d+abs(sin(rot))*w))
    p.marker(key,(x,y+.82*h*s,z),dims)
    co=p.pin(key,x,y,z,rot,s,'done_'+key)
    wr=p.pin(key,x,y,z,rot,s,'work_'+key)
    wr.add('fr_stage'+str(int(key!='camp')))
    wr.add('harbor_crate',3.129,.059,.793,.14,.779)
    wr.smoke(-2.951,.841,-1.198,.213,.086)
    wr.glow(-2.669,1.786,1.961,.64)
    wr.walk((-2.317,.08,2.435),(-.297,.08,2.435))
    if key=='camp':
        co.add('fr_survey_house')
        co.add('pass_camp',1.894,.095,-.828,.051,.936)
        co.add('harbor_cask',-3.149,.086,1.934,-.386,.69)
        co.add('harbor_bench',1.921,.091,1.308,-.071,.936)
        co.add('harbor_cases',-2.181,.093,1.352,-.379,.863)
        co.smoke(-2.44,3.18,-1.164,.327,.105)
        co.lamp(-3.349,.082,2.225,.923)
        co.walk((-.397,.101,2.212),(2.687,.101,2.212))
    elif key=='granary':
        co.add('fr_granary')
        for i in (-1,1):
            co.add('harbor_grain',1.102*i,.616,1.062,.034*i,.89)
            co.add('harbor_cask',3.073*i,.093,1.326,0,.832)
        co.add('harbor_dray',-2.223,.098,2.081,.16,.836)
        co.lamp(3.325,.087,2.393,.99)
        co.walk((1.833,.094,.818),(3.283,.094,.863))
    else:
        co.add('fr_bunker')
        co.add('pit_tub',-1.816,.162,2.096,-.078,.962)
        co.add('harbor_cases',2.946,.174,1.686,-.23,.754)
        co.lamp(3.539,.078,2.356,.886)
        co.smoke(3.044,3.93,-1.459,.273,.083)
        co.walk((.133,.176,2.221),(2.285,.176,2.221))

def red_crag(i):
    import botany
    m=botany.crag(i,True)
    m.name='fr_shale'+str(i)
    for j in range(len(m.c)//4):
        m.c[j*4]=min(255,int(m.c[j*4]*1.33))
        m.c[j*4+1]=max(0,int(m.c[j*4+1]*.675))
        m.c[j*4+2]=max(0,int(m.c[j*4+2]*.526))
    return m

def library():
    return [camp(),granary(),bunker(),staging(),staging(1)]+[red_crag(i) for i in range(4)]
