"""G · Longbridge Flats. Stone approaches always stand. A snapped wrought-
iron tie is replaced in its entirety, independently of the army trestle."""
from frontier_civil import *

WATER=-3.85
DECK=2.18
POST=9.533
EDGE=1.673
OXBLOOD='85372a'
COPPER_RED='ac5035'
GUNMETAL='454a46'
ASHLAR='8f806c'
SPAN=9.226
N=14
B=2*SPAN/N

def channel(z):
    return ramp(abs(z),2.4,18)*(3.44*sin(z*.212)+2.49*sin(z*.097)+.52*cos(z*.49))
def bank_x(z):
    return 6.31+1.02*sin(z*.221)+.42*cos(z*.609)+1.21*sin(z*.065)
def relief(p,x,z):
    k=p.folded(x,z)
    b=p.rocky(x,z)
    depth=abs(x-channel(z))
    a=depth-bank_x(z)+.449*k+.37*b
    t=ramp(a,-.3,9.1)
    face=.35*t+.31*ramp(a,1.,3.61)+.34*ramp(a,4.67,7.96)
    y=WATER-1.07+.44*b+.52*k+face*(DECK-WATER+.92+.83*k+.4*b)
    y+=ramp(a,-1.63,.498)*ramp(a,4.95,1.45)*.982
    y+=t*(ramp(-z,5.84,32.26)*(10.2+3.64*k+2.003*sin(x*.211-z*.145)+1.147*b)+
          ramp(z,7.54,37.186)*(4.82+2.21*k)+ramp(abs(x),27,54)*(4.72+2.842*k))
    y+=near(x,z,-30,-11,11,14)*(4.66+1.31*k)
    y+=near(x,z,16,-21,9,11)*(4.94+1.54*k)
    y+=near(x,z,24,17,10,8)*(4.97+.73*k)
    if abs(z)<3.26 and abs(x)<16.89:
        # Both approach vaults span the drop from rim to the river terrace.
        y=min(y,1.037+4.2*ramp(abs(x),14.734,16.29)-1.782*ramp(abs(x),14.34,11.823)+5*ramp(abs(z),1.98,3.284))
    return y

def coat(m,z=0):
    """Small sunburst and rising arch cast into the pier tablet."""
    m.box(0,0,z,.543,.599,.071,FERRO,ENAMEL)
    for y in (-.29,.295):m.box(0,y,z+.042,.573,.039,.055,GILT,BRASSWORK)
    for a in range(9):
        theta=pi*a/8
        victorian._stroke(m,(.107*cos(theta),-.033+.107*sin(theta)),
                          (.199*cos(theta),-.033+.199*sin(theta)),z+.059,.019,GILT,BRASSWORK)
    victorian._hoop(m,0,-.039,z+.061,.085,.024,GILT,BRASSWORK,16,0,pi)
    panel(m,0,-.089,z+.057,.454,.032,GILT,BRASSWORK)
    for i in (-1,1):panel(m,.136*i,-.151,z+.056,.04,.094,GILT,BRASSWORK)

def gatepost():
    """A limestone gate standard in four orders, with a ventilated lantern."""
    m=Mesh('fr_gatepost')
    for y,h,w,c,k in [
        (-.067,.229,1.346,'816955',STONE),(.142,.43,1.189,'9e957d',STONE),
        (.571,.146,1.269,LIME,PLASTER),(.714,1.928,1.018,'b39471',STONE),
        (2.603,.176,1.207,SAND,PLASTER),(2.777,.076,1.283,LIME,PLASTER),
        (2.843,.169,1.136,'756d58',STONE),(3.012,.163,1.296,ASH,PLASTER),
        (3.168,.139,1.447,LIME,PLASTER),(3.307,.089,1.512,FERRO,IRONWORK)]:
        dock._rounded(m,0,y,0,w,h,w,.102,c,k,top=True,bottom=True)
    for r in (0.,pi/2,pi,3*pi/2):
        with m.at(rot=r):
            m.box(0,1.691,.527,.614,1.569,.047,'706452',STONE)
            m.box(0,1.629,.556,.55,1.337,.037,'ac9274',PLASTER)
            with m.at(0,1.764,.588):coat(m)
            for x in (-.386,.386):
                m.cyl(x,.773,.513,.068,1.73,'978468',PLASTER,8)
                for y in (.746,2.43):m.cyl(x,y,.518,.089,.134,LIME,PLASTER,8)
            victorian._frieze(m,0,3.006,.627,.868,.164,.092)
    m.cyl(0,3.365,0,.562,.203,FERRO,IRONWORK,8)
    m.cyl(0,3.542,0,.574,.056,'9d824c',BRASSWORK,8)
    m.cyl(0,3.59,0,.498,.812,'384d4a',DARK_GLASS,8)
    for j in range(8):
        a=TAU*j/8
        m.cyl(.517*cos(a),3.475,.517*sin(a),.035,.97,INK,IRONWORK,6)
    for y in (3.693,4.063,4.331):
        m.cyl(0,y,0,.523,.03,FERRO,IRONWORK,8)
    dock._profile(m,0,4.397,0,[(0,.687),(.085,.704),(.198,.41),(.39,.215),(.619,.11)],GLAZE,ROOF,8)
    for j in range(8):
        a=j*TAU/8
        pts=[(r*cos(a),4.397+y,r*sin(a)) for y,r in [(.093,.704),(.205,.426),(.398,.229),(.626,.113)]]
        for u,v in zip(pts,pts[1:]):m.beam(u,v,.029,'849278',METAL)
    dock._profile(m,0,5.017,0,[(0,.142),(.077,.126),(.091,.077),(.177,.099),(.264,.046),(.49,.012)],GILT,BRASSWORK,9)
    return m

def approaches(p):
    m=p.bg
    for side in (-1,1):
        with m.at(0,DECK,0,pi if side<0 else 0):
            # Rounded breakwater noses and yellow sandstone cutwaters.
            for y,h,w,d,c in [(-7.327,.997,2.886,5.73,'5c594e'),(-6.33,2.332,2.346,5.294,'726352'),
                              (-4.01,.201,2.448,5.372,'8d805f'),(-3.817,3.292,2.051,5.117,'8d7961'),
                              (-.59,.241,2.296,5.307,'978369'),(-.349,.192,2.471,5.463,'c1ac86')]:
                dock._rounded(m,POST,y,0,w,h,d,.397,c,STONE)
            for s in (-1,1):
                for j in range(7):
                    t=.471*j
                    m.box(POST,-3.539+t,2.528*s,.913,.463,.284,tint('958164',.77+.09*(j%3)),STONE)
                m.box(POST,-.573,2.65*s,1.039,.239,.312,LIME,PLASTER)
                m.box(POST,-.306,2.688*s,1.31,.296,.362,ASH,STONE)
                p.put('fr_gatepost',side*POST,DECK,side*2.023*s,pi if side<0 else 0)
                p.lamp_source(side*POST,DECK+3.913,side*2.023*s,'done_bridge',1.343)
            x0=12.771
            spring=-2.591
            with m.at(x0,spring,0):
                vault(m,2.317,1.817,-1.993,1.993,-spring-.203,'776953','b29975',.299,15)
                for j in (-1,1):
                    m.box(2.57*j,-.97,0,.553,5.499,4.01,ASHLAR,STONE)
            m.box(15.869,-1.878,0,1.684,3.411,4.09,ASHLAR,STONE)
            m.box(12.951,-.168,0,7.763,.235,4.271,'766750',STONE)
            m.box(12.934,-.018,0,7.734,.118,3.528,'8e8069',TARMAC)
            for s in (-1,1):
                z=1.894*s
                m.box(12.97,.161,z,7.744,.449,.329,'958a74',STONE)
                m.box(12.969,.432,z,7.823,.107,.454,'c1ad89',PLASTER)
                m.box(12.93,-.151,z*1.101,7.768,.129,.18,LIME,PLASTER)
                for j in range(4):
                    x=10.71+j*1.983
                    m.box(x,.286,z,.393,.643,.464,'a99977',STONE)
                    m.box(x,.657,z,.452,.121,.537,LIME,PLASTER)
                for j in range(13):
                    x=10.587+.431*j
                    m.box(x,.221,z+s*.168,.243,.144,.063,'605249',STONE)
                m.box(12.863,.042,s*1.428,7.806,.167,.553,'ab9c7c',TARMAC)
                m.box(12.867,.139,s*1.174,7.812,.041,.063,SAND,STONE)
        p.flat(17.61*side,DECK,.0,2.438,4.412,0,.935)

def bracing(m,broken):
    """The fractured ironwork is bent with its pins, deck, hangers and
    longitudinal tie. Full new spans are level at both bearing blocks."""
    rng=random.Random(6641 if broken else 301)
    sides=((-1,6),(1,5)) if broken else ((-1,N),)
    for side,bays in sides:
        def point(u,y,z):
            x=side*(SPAN-u*B)
            t=(u/bays)**3.56 if broken else 0.
            vertical=t*(2.402 if side<0 else 3.875)+.266*z*t
            return (x+.159*t*y*side,y-vertical,z+t*(.279*y+.061*u+.392*side))
        def crown(u):
            return .647+4.147*sin(pi*u/N)**.861
        for i in range(bays):
            start=i
            end=i+1
            cap=broken and i==bays-1
            for s in (-1,1):
                z=s*EDGE
                x1=point(start,crown(start),z)
                x2=point(end,crown(end),z)
                lower=point(start,-.254,z)
                finish=point(end,-.254,z)
                pit._girder(m,x1,x2,.255,.28,OXBLOOD)
                pit._girder(m,lower,finish,.222,.484,GUNMETAL)
                m.beam(point(start,crown(start)+.134,z),point(end,crown(end)+.134,z),.266,COPPER_RED,METAL,.057)
                for q in (.186,.653):
                    m.beam(point(start,q,z),point(end,q,z),.063,IRON,IRONWORK)
                for j in (0,1,2):
                    t=i+(j+.47)/3
                    m.beam(point(t,.184,z),point(t,.649,z),.031,'5a5247',IRONWORK,.037)
                if not cap:
                    a,b=(start,end) if (i<(N/2))== (side<0) else (end,start)
                    m.beam(point(a,.063,z),point(b,crown(b)-.043,z),.087,COPPER_RED,IRONWORK,.104)
                    m.beam(point(b,.136,z),point(a,crown(a)-.083,z),.047,OXBLOOD,IRONWORK,.065)
                else:
                    m.beam(x2,point(end+.529,crown(end)-1.469,z-s*.316),.121,STEEL,IRONWORK)
                    m.beam(finish,point(end+.182,-1.052,z+s*.297),.174,RUST,METAL,.097)
                    dock._cable(m,x2,point(end+.176,.539,z+.489*s),.168,.022,INK,8)
                    dock._cable(m,point(end,.72,z),point(end+.165,-1.344,z-.17),.182,.026,INK,7)
                for foot in (-.255,crown(start)):
                    xyz=point(start,foot,z+s*.117)
                    m.box(*xyz,.327,.399,.086,OXBLOOD,METAL)
                    for dx in (-.103,.103):
                        for dy in (-.117,.117):
                            a=add(xyz,(dx,dy,s*.043))
                            m.rod(a,add(a,(0,0,s*.022)),.027,'c98a55',METAL,6)
            for j in range(6):
                if cap and j>=4:continue
                t=i+(j+.5)/6.
                end1=point(t,.042,-1.563)
                end2=point(t,.042,1.563)
                if cap:
                    end2=add(end2,(rng.uniform(-.166,.213),-.239*j,.077*j))
                    if j==2:end1=point(t,.037,-.124)
                m.beam(end1,end2,B*.161,tint('866446',rng.uniform(.75,1.13)),TIMBER,.129)
            for s in (-1,1):
                for z in (.861,1.399):
                    m.beam(point(start,-.091,z*s),point(end,-.091,z*s),.147,IRON,IRONWORK,.169)
                m.beam(point(start,-.327,1.57*s),point(end,-.327,-1.57*s),.085,'65534b',IRONWORK)
                m.beam(point(start,.116,.744*s),point(end,.116,.744*s),.087,'554338',TIMBER,.037)
            if crown(start)>3.36 and crown(end)>3.36:
                for s in (-1,1):
                    m.beam(point(start,crown(start),EDGE*s),point(end,crown(end),-EDGE*s),.077,OXBLOOD,METAL)
        for i in range(bays+1):
            h=crown(i)
            for s in (-1,1):
                z=EDGE*s
                pit._girder(m,point(i,-.093,z),point(i,h,z),.137,.149,OXBLOOD)
                if h>2.97:
                    m.beam(point(i,h-.853,z),point(i,h,z-s*.913),.111,RUST,METAL,.087)
                    m.beam(point(i,h-.453,z),point(i,h,z-s*.407),.05,STEEL,IRONWORK)
                if i in (3,6,8,11) and not broken:
                    a=point(i,.679,z+s*.105)
                    rail._lamp(m,*a,.799)
            m.beam(point(i,-.263,-1.739),point(i,-.263,1.739),.206,IRON,IRONWORK,.279)
            if h>2.981:m.beam(point(i,h,-1.803),point(i,h,1.803),.161,GUNMETAL,METAL,.128)
        if broken:
            for s in (-1,1):
                x=point(.377,0,s*1.375)
                m.box(*add(x,(0,.379,0)),.117,.827,.169,OAK,TIMBER)
            for y in (.294,.624):
                for i in range(9):
                    t=i/9.
                    m.box(*point(.378,y,t*2.841-1.315),.109,.18,.312,LIME if i%2 else SIGNAL,PAINTED)
            # The buckled tie and fragments remain caught on the sill rather
            # than floating as a repeated scatter across the moving water.
            a=point(bays,-.386,1.473)
            p1=add(a,(-.656*side,-1.017,.228))
            q=add(a,(.384*side,-2.409,-.517))
            m.beam(a,p1,.168,OXBLOOD,METAL,.128)
            m.beam(p1,q,.132,OXBLOOD,METAL,.147)
            m.box(*a,.324,.317,.201,'673f32',METAL)
            dock._cable(m,add(a,(0.,.514,0)),q,.287,.018,INK,9)
            if side>0:
                a0=(.78,-6.553,-1.773)
                b0=(3.101,-5.186,.351)
                c0=(2.761,-6.396,1.489)
                for u,v in ((a0,b0),(b0,c0),(c0,a0)):m.beam(u,v,.117,'554338',IRONWORK,.151)
                for i in range(5):
                    t=i*.115+.357
                    u=mix(a0,b0,t);v=mix(c0,b0,t)
                    m.beam(u,v,.149,'7a553b',TIMBER,.081)

def repair_site(p):
    m=p.mesh('work_bridge')
    with m.at(0,DECK,0):
        for s in (-1,1):
            x=s*4.184
            z=2.887 if s<0 else -2.775
            for u in (-2.17,0,2.17):
                for t in (-.747,.747):
                    m.cyl(x+u,-6.394,z+t,.121,5.864,FIR,BARK,8,.102)
                    m.box(x+u,-.744,z+t,.238,.193,.238,'555647',IRONWORK)
                for y in (-5.614,-3.517,-1.399):
                    m.box(x+u,y,z,.119,.147,1.921,OAK,TIMBER)
            for j in (-1,1):
                for y in (-5.614,-3.517):
                    for t in (-.747,.747):
                        m.beam((x,y,z+t),(x+j*2.17,y+2.108,z+t),.088,OAK,TIMBER,.129)
            for j in range(10):m.box(x,-.585,z+(j-4.5)*.18,5.041,.121,.169,tint(OAK,.883+.147*(j%2)),TIMBER)
            handrail(m,(x-2.412,-.513,z+.816),(x+2.413,-.513,z+.816),.616,.88,FIR,True)
            post._ladder(m,(x+s*1.812,-.565,z-.162),(x+s*1.982,.85,z-.517),.51,7)
            p.put('pass_derrick',x,-.532+DECK,z,0 if s<0 else pi,.831,'work_bridge')
            post._case(m,x+s*1.75,-.526,z,.171,.671,True)
            post._flag(m,x+s*2.344,-.521,z+.819,1.734)
            rail._lamp(m,x+s*2.339,.114,z+.821,.702)
            p.lamp_source(x+s*2.344,DECK+.414,z+.819,'work_bridge',.71)
        m.box(.171,-3.917,-1.411,1.533,.094,2.124,IRON,METAL)
        for x in (-.581,.93):
            for z in (-2.418,-.37):
                m.cyl(x,-6.294,z,.091,2.43,FIR,BARK,7)
        pit._girder(m,(-.559,-2.534,-.891),(1.241,-2.51,-.897),.229,.281,COPPER_RED)
        for x in (-.548,1.198):dock._cable(m,(1.749,2.211,-2.786),(x,-2.461,-.897),.027,.023,CORD,7)

def improvised(p):
    """A separate low plank road resting on lashed army bents."""
    m=p.mesh('done_temp')
    z0=7.17
    h=.247
    length=26.124
    count=11
    with m.at(0,h,z0):
        interval=length/count
        for i in range(count+1):
            x=(i-count*.5)*interval
            for s in (-1,1):
                m.rod((x,-5.731,1.167*s),(x,.721,.923*s),.121,'754a30',BARK,8,.069)
                m.beam((x,-3.713,1.074*s),(x,-.452,-1.032*s),.093,'815735',TIMBER,.12)
                for y in (-.513,.22,.503):
                    m.cyl(x,y,.95*s,.101,.046,'c0975e',TIMBER,8)
                if i<count:
                    m.beam((x,-1.871,1.049*s),(x+interval,-.426,.952*s),.103,FIR,TIMBER,.121)
                    dock._cable(m,(x,.562,.926*s),(x+interval,.562,.926*s),.056,.027,'a4804e',5,TIMBER)
                    m.beam((x,-.184,.741*s),(x+interval,-.184,.741*s),.158,FIR,TIMBER,.183)
            m.box(x,-.354,0,.251,.164,2.375,OAK,TIMBER)
        rng=random.Random(4217)
        for j in range(109):
            x=length*((j+.5)/109-.5)
            m.box(x,-.079+rng.uniform(-.015,.009),.0,.228,.113,rng.uniform(1.813,2.012),tint(OAK,rng.uniform(.764,1.206)),TIMBER)
        for s in (-1,1):
            m.box(0,-.014,.516*s,length+.591,.068,.245,'95704a',TIMBER)
            post._flag(m,s*12.958,-.063,.974*s,1.896,'b77231')
            rail._lamp(m,12.961*s,.702,-.921*s,.713)
            p.lamp_source(12.961*s,h+.99,z0-.921*s,'done_temp',.724)
        p.walk((-12.837,h+.025,z0+.424),(12.833,h+.025,z0+.424),'done_temp')
    for side in (-1,1):
        p.lane(m,spine([(side*12.926,.215,z0),(side*14.283,.337,6.787),(side*15.046,1.009,5.125),
                          (side*15.929,1.821,3.176),(side*17.17,DECK,1.339)]),1.85,True,'90714b',GRAVEL,.081)


def tollhouse(m):
    m.box(0,.124,0,4.422,.302,3.628,'78634b',STONE)
    m.box(0,1.156,0,4.076,1.879,3.184,'977052',MASONRY,.621)
    for j in range(4):
        w,d=(4.074,3.184) if not j%2 else (3.184,4.074)
        with m.at(rot=pi*j/2):
            for s in (-1,1):
                victorian._quoin(m,s*(w*.5-.078),d*.5,.304,2.116,.151,.173,7)
            for i in range(3):
                x=(i-1)*w*.281
                if i==1 and not j:
                    freight_door(m,0,.235,d*.5,.819,1.39,FIR)
                    m.box(0,.169,d*.5+.262,1.281,.187,.582,'a08a69',STONE)
                    m.box(0,.077,d*.5+.559,1.362,.147,.287,'8d7961',STONE)
                else:
                    post._window(m,x,.716,d*.5,.437,.798,True,False,(i+j)%2==1)
            m.box(0,2.102,d*.5,w+.334,.107,.32,LIME,PLASTER)
            victorian._frieze(m,0,1.974,d*.5+.076,w,.211,.103)
    victorian._rect_hip(m,2.176,3.24,4.62,3.779,2.707,1.598,'55625b',SLATES,8)
    m.box(0,3.238,0,2.784,.116,1.647,IRON,IRONWORK)
    m.box(0,3.684,0,2.557,.829,1.469,'827653',TIMBER)
    for r in (0,pi):
        with m.at(rot=r):
            for i in range(4):sash(m,-.875+i*.583,3.43,.739,.357,.427,False,SAND,False,1)
            m.box(0,4.094,.742,2.687,.093,.119,LIME,TIMBER)
    with m.at(0,0,0):
        valley._gable(m,2.622,1.49,4.131,.716,'795438','455958',SLATES,.13,LIME,TIMBER)
    for x in (-1.7,1.7):
        victorian._stack(m,x,1.748,-.682,2.078,.392,.392,'95503b',1)
    m.box(0,1.813,1.636,1.09,.243,.15,'354840',ENAMEL)
    for j in (-1,1):m.box(.458*j,1.827,1.716,.052,.127,.023,GILT,BRASSWORK)
    for x in (-1.881,1.881):
        m.box(x,.914,2.669,.104,1.857,.104,'746349',TIMBER)
        m.beam((x,1.436,2.69),(x,1.911,1.871),.091,FIR,TIMBER)
        m.beam((x,1.419,2.68),(x*.761,1.786,2.68),.089,FIR,TIMBER)
    m.prism((0,1.917,2.178),(2.073,0,0),(0,.045,0),(0,-.14,.621),'4e6359',ROOF)
    m.box(0,1.749,2.802,4.204,.101,.116,'705e45',TIMBER)

def bridge():
    view=[.16,1.874,-.738,34.9,-.397]
    p=Frontier('G',WATER,view,relief)
    p.meshes.append(gatepost())
    glass=p.mesh('fr_post_glass')
    glass.cyl(0,3.59,0,.504,.812,'f9cf7e',WINDOW,8)
    for a in (-1,1):
        for b in (-1,1):
            p.put('fr_post_glass',a*POST,DECK,b*2.023,group='done_bridge')
    approaches(p)
    p.clear(0,0,33.84,5.621)
    p.clear(0,7.17,26.339,2.85)
    p.flat(20.114,DECK,5.542,5.92,6.413,.132,1.98)
    p.flat(-26.158,2.309,-5.844,5.822,5.83,.071,1.728)
    supply(p,'camp',20.399,DECK,-6.452,-.177,.91)
    supply(p,'granary',-20.857,DECK,6.584,pi-.106,.88)
    supply(p,'bunker',-18.964,2.221,-6.703,-.131,.914)
    p.road([(-16.232,DECK,0),(-20.185,DECK,0),(-24.17,2.261,.326),(-28.52,2.37,2.751),
            (-33.244,3.501,2.061),(-37.622,4.43,-2.928),(-38.71,5.701,-11.485),(-47.55,6.936,-17.582),
            (-59.,9.928,-28.188),(-79.,10.417,-29.719)],2.364,True)
    p.road([(16.239,DECK,0),(20.591,DECK,0),(25.143,2.45,-.041),(28.673,2.572,1.943),
            (30.628,3.632,8.181),(34.731,3.741,12.654),(42.214,4.552,11.168),
            (49.145,5.34,5.914),(61.201,6.927,2.892),(76.345,10.863,7.862)],2.364,True)
    for side in (-1,1):
        p.road([(side*12.926,.215,7.17),(side*14.283,.337,6.787),(side*15.046,1.009,5.125),
                (side*15.929,1.821,3.176),(side*17.17,DECK,1.339)],1.85,True,paint=False,apron=1.234)
    p.road([(19.692,DECK,2.61),(19.362,DECK,1.681),(19.554,DECK,1.08)],1.351)
    p.road([(-25.392,2.319,.124),(-25.712,2.292,-3.053),(-25.741,2.31,-6.24)],1.27)
    p.make_ground()
    for key,x,z in (('granary',-20.811,3.898),('bunker',-19.242,-3.919),('camp',19.926,-3.722)):
        lane=p.mesh('fr_entry_'+key)
        pts=spine([(x,DECK,z),(x-.33,DECK,z*.611),(x-.138,DECK,math.copysign(1.08,z))])
        p.lane(lane,pts,1.351,False,'886c4f',GRAVEL,.041)
        for g in ('work_','done_'):p.put(lane.name,0,0,0,group=g+key)
    p.marker('bridge',(0,5.911,0),[18.443,8.907,3.842])
    p.marker('temp',(0,.893,7.164),[24.861,1.121,2.531])
    p.marker('tollhouse',(20.114,DECK+4.242,5.542),[4.802,5.283,4.676],'旧征费所')
    m=p.bg
    with m.at(20.114,DECK,5.542,pi+.132):
        tollhouse(m)
    for key in ('old','done'):
        part=p.mesh(key+'_bridge')
        with part.at(0,DECK,0):
            bracing(part,key=='old')
    p.walk((-16.419,DECK+.112,.936),(16.517,DECK+.112,.936),'done_bridge')
    p.walk((16.939,DECK+.068,.458),(24.546,DECK+.068,.458),'done_camp')
    p.walk((-22.62,DECK+.068,.533),(-16.741,DECK+.067,.533),'done_granary')
    repair_site(p)
    improvised(p)
    for s in (-1,1):
        for z in (1.878,-1.878):
            p.put('lamp',s*16.64,DECK+.699,z,0,.793,'done_bridge')
            p.lamp_source(s*16.64,DECK+2.279,z,'done_bridge',.83)
    # The signal's abandoned telegraph line pulls away toward the gorge.
    telegraph(p,[(-42.019,-14.716),(-36.166,-7.503),(-34.261,-.596),(-27.522,-.108),(-22.961,-1.898),(-17.727,-1.965)],3.996,.416,damage=4)
    telegraph(p,[(17.456,-1.942),(24.412,-1.786),(30.576,.882),(33.801,7.928),(38.373,10.061)],3.837,.345,damage=0)
    for side in (-1,1):
        rail_edge(p,[(side*16.882,-1.965),(side*15.992,-3.403),(side*14.122,-4.294)],True)
        rail_edge(p,[(side*14.479,8.16),(side*16.042,6.411),(side*16.843,4.348)],True)
    with m.at(-26.115,2.307,-6.012,-.174):
        chipped_wall(m,(-1.991,0,-1.367),(2.108,0,-1.367),1.618,.432)
        chipped_wall(m,(-1.918,0,-1.279),(-1.918,0,1.392),1.073,.368)
        strewn(m,.108,.059,.12,6237,1.441,31)
        m.beam((-1.84,1.663,-1.315),(.243,.021,1.681),.151,'644e3a',TIMBER)
        post._ladder(m,(-1.721,.032,1.522),(-1.694,.688,-1.149))
    p.marker('wayhouse',(-26.137,3.874,-6.),[4.719,2.082,3.193],'驿道巡守房遗址')
    # Contradip limestone and scattered broken spalls in the cut.
    rng=random.Random(1974)
    for s in (-1,1):
        for j in range(41):
            z=rng.uniform(-28,31)
            x=channel(z)+s*(bank_x(z)+rng.uniform(1.578,5.987))
            if p.cleared(x,z,1.819) or p.kerb(x,z)[0]<1.633:continue
            y=p.sample(x,z)
            r=rng.uniform(.541,1.815)
            cliff(m,x,y-r*1.629,z,r*2.223,r*2.072,r*2.693,6511+j,'88847b',.207,1.35*s,3,.37)
        bank(p,lambda z:(channel(z)+s*bank_x(z),z),470,'807872',42,.29)
    p.vegetation=lambda x,y,z,a,b:(a*(1.02 if abs(z)>8 else .647),.31 if y<4 else .13,.87+.157*ramp(y,1.,9.))
    p.scatter(1.18,.253,1.03,1.17,.73)
    return p
