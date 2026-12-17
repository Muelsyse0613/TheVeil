"""Redrock's borough hall, builders' lots and six mixed-use street fronts."""
from frontier_civil import *

# The near street falls gently towards the flood plain. The northern row faces
# south, the wharf and the near houses face the other side of the same street.
BLOCKS=[
    (4.442,.164,1.87,.006),
    (-4.579,-.463,10.026,pi-.014),
    (4.476,-.463,9.957,pi+.017),
    (-4.581,.232,-6.09,.009),
    (-13.464,-.463,10.22,pi-.037),
    (13.454,-.463,10.128,pi+.034),
]

def pennant(m,x,y,z,height=1.47):
    m.cyl(x,y,z,.029,height,FERRO,IRONWORK,7,.019)
    m.cyl(x,y+height,z,.059,.076,GILT,BRASSWORK,9,.026)
    for i in range(6):
        def q(j,dy):
            return x+.119*j,y+height-.223-dy*(1-j/7)-.053*sin(j*.73),z+.106*sin(j*1.239)
        for s in (-1,1):
            m.face([q(i,-.166),q(i,.211),q(i+1,.211),q(i+1,-.166)],'a7452f',PAINTED,(0.,0.,s))

def town_hall(p):
    """Arcaded fire office and assembly room with a four-face clock and bell."""
    m=p.mesh('fr_assembly')
    w,d=7.354,3.744
    m.box(0,.148,0,w+.387,.291,d+.368,'6d645a',STONE)
    m.box(0,2.123,0,w-.274,4.04,d-.307,'884631',MASONRY)
    for a in (0.,pi):
        with m.at(rot=a):
            for s in (-1,1):
                for j in range(2):
                    x=s*(1.894+j*1.14)
                    with m.at(x,.188,d*.5):
                        victorian._opening(m,1.194,1.982,.368,.254,1.313,'9a5337',True,trim='d2b281',t=.085,count=9)
                    sash(m,x,2.645,1.84,.594,.934,j==0,LIME)
                for j in range(3):
                    x=s*(1.336+j*1.141)
                    m.box(x,2.178,1.874,.178,4.127,.256,'874533',MASONRY)
                    for y in (.446,2.048,2.359,3.863):
                        m.box(x,y,1.924,.281,.113,.238,LIME,PLASTER)
            m.box(0,3.116,1.787,w,1.958,.114,'985135',MASONRY)
            for y,h in ((2.176,.153),(2.319,.093),(3.973,.071),(4.103,.151)):
                m.box(0,y,1.848,w+.18,h,.282,SAND if y==2.176 else LIME,PLASTER)
            victorian._frieze(m,0,3.846,1.893,7.413,.226,.151)
            for x in (-3.437,3.437):victorian._stack(m,x,3.571,-.953,1.622,.423,.546,'803e2e',2)
            with m.at(0,.076,2.106):
                m.box(0,2.352,-.253,2.571,4.46,.277,'854836',MASONRY)
                victorian._opening(m,2.574,2.662,.731,.097,1.585,'955439',True,True,LIME,.129,12,True)
                for x in (-.777,0,.777):
                    with m.at(x,2.593,0):
                        victorian._opening(m,.779,1.714,.221,.244,1.076,'8f472e',True,trim=LIME,t=.058,count=6)
                for s in (-1,1):
                    m.box(1.226*s,2.397,0,.194,4.44,.231,SAND,PLASTER)
                    victorian._gaslight(m,s*1.065,1.763,.188,.871)
                    m.box(s*1.213,4.475,.071,.31,.253,.341,LIME,PLASTER)
                m.box(0,2.571,.142,2.765,.177,.33,LIME,PLASTER)
                m.box(0,4.277,.135,2.706,.12,.316,LIME,PLASTER)
                m.box(0,4.476,.069,2.839,.198,.343,BONE,PLASTER)
                for s in (-1.,1.):
                    m.beam((1.501*s,4.481,.254),(0,5.325,.254),.102,SAND,PLASTER,.143)
                m.face([(-1.395,4.498,.158),(1.395,4.498,.158),(0,5.323,.158)],'974c36',MASONRY,Z)
                victorian._porthole(m,0,4.802,.178,.227,True)
    for s in (-1,1):
        with m.at(rot=s*pi/2):
            for j in (-1,0,1):
                with m.at(j*1.175,.219,w*.5):
                    victorian._opening(m,1.193,1.956,.318,.218,1.335,'a15439',True,trim=LIME)
                sash(m,j*1.175,2.646,w*.5,.693,.91,j==0,SAND)
            m.box(0,3.151,w*.5-.051,3.749,2.022,.107,'994e37',MASONRY)
            m.box(0,2.232,w*.5,3.668,.206,.211,SAND,PLASTER)
            for sign in (-1,1):
                victorian._quoin(m,sign*1.784,w*.5,.319,4.116,.177,.169,14)
            m.box(0,4.046,w*.5,3.941,.213,.311,LIME,PLASTER)
    victorian._rect_hip(m,4.201,5.437,7.946,4.04,5.917,1.011,'334c4b',SLATES,11)
    m.box(0,5.454,0,6.084,.099,1.094,FERRO,ROOF)
    with m.at(0,0,-.097):
        m.box(0,6.157,0,2.443,3.543,2.436,'914834',MASONRY)
        for y,h,w in [(5.518,.214,2.712),(5.756,.117,2.532),(7.594,.133,2.611),(7.749,.207,2.732),(7.91,.149,2.834)]:
            m.box(0,y,0,w,h,w,LIME if y!=7.91 else FERRO,PLASTER if y!=7.91 else IRONWORK)
        for i in range(4):
            with m.at(rot=i*pi*.5):
                with m.at(0,6.642,1.194,size=.742):victorian._dial(m)
                m.box(1.17,6.628,1.174,.216,1.9,.222,SAND,STONE)
                m.box(1.167,7.433,1.169,.33,.171,.332,LIME,PLASTER)
                victorian._pinnacle(m,1.179,7.968,1.184,.826)
        victorian._rect_hip(m,7.988,8.528,2.689,2.689,1.29,1.29,'345e57',ROOF,4)
        m.box(0,8.551,0,1.415,.149,1.416,GLAZE,ROOF)
        for s in (-1,1):
            for t in (-1,1):
                m.cyl(s*.586,8.627,t*.586,.078,.791,FERRO,IRONWORK,8)
                m.cyl(s*.586,9.211,t*.586,.121,.171,SAND,BRASSWORK,8)
        dock._profile(m,0.,8.7,0.,[(.0,.449),(.074,.454),(.127,.353),(.393,.259),(.52,.217),(.552,.061)],'a47738',BRASSWORK,18)
        m.cyl(0,8.615,0,.067,.736,IRON,METAL,7)
        m.box(0,9.379,0,1.593,.137,1.593,FERRO,IRONWORK)
        victorian._rect_hip(m,9.417,9.838,1.676,1.676,.573,.573,'396b61',ROOF,4)
        victorian._rect_hip(m,9.837,10.216,.578,.578,.148,.148,PATINA,ROOF,2)
        m.cyl(0,10.182,0,.173,.227,GILT,BRASSWORK,9,.095)
        pennant(m,0,10.397,0,1.149)
    return m

def drape(m,x,y,z,w,depth,col,striped=True):
    """Tensioned cotton shop awning. A shallow belly catches the evening sun."""
    count=max(7,round(w/.177))
    width=w/count
    for j in range(count):
        a=x-w*.5+j*width
        b=a+width
        c=col if not striped or j%2 else 'd5bf97'
        m.face([(a,y,z),(b,y,z),(b,y-.299,z+depth),(a,y-.299,z+depth)],c,PLASTER,Y)
        m.face([(a,y-.299,z+depth),(b,y-.299,z+depth),(b,y-.402,z+depth),
                ((a+b)*.5,y-.449,z+depth),(a,y-.402,z+depth)],tint(c,.832),PAINTED,Z)
    m.box(x,y-.314,z+depth,w+.122,.049,.053,FERRO,IRONWORK)
    for s in (-1,1):
        xx=x+s*(w*.5-.082)
        m.beam((xx,y-.815,z),(xx,y-.311,z+depth),.043,IRON,IRONWORK,.032)

def smallshop(p,choice):
    m=p.mesh('fr_arcade_%d'%choice)
    brick,coat,cloth,roof=[('a66345','32534b','47715c','465451'),('914533','6c3026','8e4436','535353'),
                            ('aa875e','2b4750','4c6370','3d5d59')][choice]
    h=3.492 if choice!=2 else 4.884
    w,d=3.488,3.197
    m.box(0,h*.5,0,w,h,d,brick,MASONRY,.678)
    m.box(0,.139,0,w+.089,.272,d+.091,ASH,STONE)
    for r in (0.,pi):
        with m.at(rot=r):
            for j in range(1+(choice==2)):
                for i in (-1,0,1):
                    x=1.057*i
                    sash(m,x,2.111+j*1.398,1.603,.575,.932,i!=(1 if j==0 else -1),LIME)
                m.box(0,3.329+j*1.398,1.617,w+.131,.114,.131,SAND,PLASTER)
            if not r:
                m.box(0,.912,1.652,w,1.687,.107,coat,PAINTED)
                for x in (-1.072,1.072):
                    m.box(x,.863,1.721,1.117,1.239,.063,'c49556',BRASSWORK)
                    panel(m,x,.894,1.764,1.044,1.087,'de9d54',WINDOW)
                    for t in (-.317,0,.317):
                        m.box(x+t,.885,1.782,.027,1.146,.047,coat,IRONWORK)
                    for t in (.491,1.147):
                        m.box(x,t,1.787,1.067,.035,.037,coat,IRONWORK)
                    for t in (-.618,.618):
                        m.box(x+t,.936,1.757,.09,1.726,.188,coat,PAINTED)
                        m.box(x+t,.263,1.761,.139,.398,.234,coat,PAINTED)
                        m.box(x+t,1.522,1.761,.157,.101,.232,LIME,TIMBER)
                freight_door(m,0,.104,1.756,.653,1.232,coat)
                m.box(0,1.703,1.726,w,.343,.133,coat,ENAMEL)
                for t in (1.531,1.868):panel(m,0,t,1.812,w,.027,GILT,BRASSWORK)
                victorian._hoop(m,0,1.7,1.814,.126,.025,GILT,BRASSWORK,18)
                for s in (-1,1):
                    panel(m,s*.804,1.699,1.816,1.091,.029,GILT,BRASSWORK)
                    panel(m,s*1.486,1.703,1.819,.081,.071,GILT,BRASSWORK)
                for x in (-1.,1.):drape(m,x,1.511,1.8,1.32,.631,cloth,choice!=1)
            else:
                freight_door(m,-.574,.142,1.601,1.247,1.234,coat)
                sash(m,.889,.642,1.611,.706,.73,False,LIME,True)
            m.box(0,1.921,1.652,w+.116,.117,.233,SAND,PLASTER)
    for s in (-1,1):
        with m.at(rot=s*pi/2):
            for j in range(2+(choice==2)):
                for x in (-.636,.636):
                    sash(m,x,.566+j*1.446,1.747,.514,.843,x>0,LIME)
            m.box(0,h-.071,1.751,d+.121,.137,.163,LIME,PLASTER)
    if choice==1:
        with m.at(rot=pi/2):
            valley._gable(m,d+.084,w+.049,h,1.184,brick,roof,SLATES,.136,SAND)
        post._timber_gable(m,0,h,1.731,3.512,1.191,True)
    else:
        valley._gable(m,w+.024,d+.052,h,.98,brick,roof,SLATES,.123,LIME)
        for x in (-.771,.771):
            victorian._loft(m,x,h+.103,1.356,brick,choice==2)
        if choice==2:
            m.box(0,3.416,1.916,2.996,.108,.657,SAND,STONE)
            for x in (-1.384,0,1.384):
                m.beam((x,3.053,1.618),(x,3.388,2.222),.081,IRON,IRONWORK)
            handrail(m,(-1.404,3.458,2.173),(1.404,3.458,2.173),.513,.388)
            for t in (-1,1):
                handrail(m,(t*1.404,3.458,1.633),(t*1.404,3.458,2.173),.513,.71)
    victorian._stack(m,-1.262,h+.455,-.328,.927,.491,.474,brick,2)
    return m

def warehouse(p,variant=0):
    """Two-storey dry store with a real roller, winch and projecting gable."""
    m=p.mesh('fr_warehouse_%d'%variant)
    c=('844c38','a26045')[variant]
    d=3.614
    w=5.939
    h=3.827
    m.box(0,h*.5,0,w,h,d,c,MASONRY,.58)
    for face in (0.,pi):
        with m.at(rot=face):
            for s in (-1,1):
                for j in range(2):
                    x=s*(1.366+j*.937)
                    sash(m,x,.796,d*.5,.569,.694,False,SAND)
                    sash(m,x,2.478,d*.5,.57,.729,x<0,LIME)
                m.box(2.858*s,h*.5,1.851,.219,h,.189,tint(c,.743),MASONRY)
                m.box(2.868*s,.279,1.884,.329,.556,.252,ASH,STONE)
            m.box(0,1.923,d*.5,w+.091,.154,.191,SAND,PLASTER)
            m.box(0,h-.141,d*.5,w+.166,.249,.294,'744733',MASONRY)
            m.box(0,h-.081,d*.5,w+.195,.135,.322,LIME,PLASTER)
            freight_door(m,0,.127,d*.5,1.361,1.461,FIR)
            freight_door(m,0,2.069,d*.5,1.345,1.328,'425652')
            if face:continue
            m.box(0,1.958,2.121,1.861,.134,.717,FIR,TIMBER)
            for s in (-1,1):
                m.beam((s*.751,1.486,1.862),(s*.751,1.91,2.462),.089,IRON,IRONWORK)
            handrail(m,(-.793,2.055,2.417),(.793,2.055,2.417),.43,.538)
            m.box(0,3.914,1.744,1.724,.981,1.159,'805d3f',TIMBER)
            m.box(0,3.783,2.347,1.526,.223,.158,FERRO,IRONWORK)
            with m.at(0,0,1.613,pi/2):
                valley._gable(m,1.53,1.808,4.332,.902,'886144','53483d',SLATES,.122,SAND,TIMBER)
            m.box(0,4.226,2.493,.119,.144,1.522,STEEL,IRONWORK)
            m.rod((-.123,4.118,3.077),(.126,4.118,3.077),.145,'987546',BRASSWORK,12)
            m.cyl(0,2.588,3.206,.017,1.56,INK,IRONWORK,6)
            m.cyl(0,2.426,3.206,.069,.191,GILT,BRASSWORK,6)
    for side in (-1,1):
        with m.at(rot=pi*side*.5):
            for s in (-1,1):
                for y in (.701,2.411):sash(m,s*.72,y,w*.5,.752,.911,y>1,LIME)
            m.box(0,1.918,w*.5,d+.103,.214,.18,SAND,PLASTER)
            victorian._porthole(m,0,4.207,w*.5+.058,.216,False)
    valley._gable(m,w,d,h,1.179,c,'3a454c' if not variant else '485e57',SLATES,.138,SAND)
    for x in (-1.721,1.721):
        if variant:
            m.box(x,5.071,0,.939,.57,.638,FERRO,TIMBER)
            for v in range(4):
                m.box(x,5.053+v*.092,0,1.053,.049,.719,'577a72',PAINTED)
            victorian._rect_hip(m,5.388,5.716,1.197,.881,.49,.062,'426661',ROOF,2)
        else:
            m.cyl(x,4.961,0,.186,.199,FERRO,IRONWORK,9)
            m.cyl(x,5.147,0,.267,.183,'465552',ROOF,9,.053)
            for sign in (-1,1):
                with m.at(rot=pi if sign<0 else 0):
                    m.prism((x,4.498,.959),(.474,0,0),(0,.027,0),(0,-.291,.446),'495c5a',DARK_GLASS)
                    for dx in (-.444,0,.444):
                        m.beam((x+dx,4.821,.512),(x+dx,4.245,1.421),.061,FERRO,IRONWORK)
                    for v in (-1,0,1):
                        m.box(x,4.543-.288*v,.968+.451*v,.996,.062,.053,IRON,IRONWORK)
    return m

def ward_meshes(p):
    town_hall(p)
    for j in range(3):smallshop(p,j)
    for j in range(2):warehouse(p,j)
    for j in range(2):
        m=p.mesh('fr_walk_%d'%j)
        yardsurface(m,8.062,5.563,'8e8271' if j else 'a18c73',TARMAC)
        for sign in (-1,1):
            m.box(0,.123,sign*2.718,7.897,.116,.214,ASH,STONE)
            for i in range(13):
                x=(i-6)*.612
                m.box(x,.184,sign*2.718,.603,.021,.197,tint('aa9b84',1+.088*cos(i*2.09)),STONE,bottom=False)
        for x in (-3.893,3.893):m.box(x,.121,0,.207,.131,5.389,SAND,STONE)
        for x in (-3.713,3.713):
            for z in (-2.495,2.495):
                m.cyl(x,.093,z,.094,.387,'373f3e',IRONWORK,8,.069)
                m.cyl(x,.419,z,.081,.044,GILT,METAL,8)
    m=p.mesh('fr_backcourt')
    for side in (-1,1):
        handrail(m,(side*3.199,.109,-2.532),(side*3.195,.109,-1.381),.51,1.2,FIR,True)
        handrail(m,(side*.137,.109,-2.514),(side*3.194,.109,-2.514),.53,.968,FIR,True)
        with m.at(1.928*side,.094,-2.097,size=.861):
            pit._coal_bin(m,326+side)
    with m.at(-3.214,.088,-1.856):
        pit._laundry(m,2.776,92)
    m=p.mesh('fr_stall')
    pit._market_stall(m,631,'813a37')

def civic(p):
    x,y,z=(-4.624,.164,1.859)
    # The clock face is the target. A full-width box up to the flagpole
    # would block the street behind the narrow open belfry.
    p.marker('town',(x,y+7.534*.82,z-.097),[7.847,7.534,4.421])
    p.pin('town',x,y,z,0,1.,'work_town').add('fr_stage1')
    f=p.pin('town',x,y,z,0,1.,'done_town')
    f.add('fr_walk_1')
    f.add('fr_assembly',0,.089,-.107,0,.922)
    for side in (-1,1):
        f.lamp(side*3.31,.089,2.31,.96)
        f.add('harbor_bench',side*2.107,.089,2.291,pi,.85)
        f.glow(side*.977,1.962,2.11,.682)
        f.smoke(side*3.134,5.349,-.966,.304,.095)
    f.add('harbor_pillarbox',.966,.099,2.257,0,.771)
    f.walk((-3.331,.104,-2.556),(3.115,.104,-2.556))

def starter_homes(p):
    """First residents move into the pair above the eastern road. The six
    private plots stay available for subsequent decisions by the borough."""
    x,y,z=21.372,1.728,-6.845
    # Clear only when a charter takes effect. Preserve earlier scatter on
    # the timber yard and the terrace of the first tenements.
    for name,items in p.inst[''].items():
        if not name.startswith(('pine','elm','fir','fr_shale','bush')):continue
        old=[]
        keep=[]
        for row in items:
            u,_,v,_,s=row
            r=.58*s if not name.startswith('bush') else .14*s
            remove=abs(x-u)<3.35+r and -9.573-r<v<-2.906+r
            (old if remove else keep).append(row)
        if old:
            p.inst[''][name]=keep
            p.inst['lot_town'].setdefault(name,[]).extend(old)
    # A stone raft carries the cottages over the old sludge drain.
    landing_x=-1.007
    sill=p.sample(x+landing_x,-2.794)
    for phase in ('work_town','done_town'):
        m=p.mesh(phase)
        with m.at(x,y,z):
            terrace(m,6.137,4.785,2.562,'87624a')
            for a,b in [(-3.011,-1.609),(-.387,3.015)]:
                handrail(m,(a,.015,2.38),(b,.015,2.38),.587,.87)
            steps(m,(landing_x,.029,2.416),(landing_x,sill-y+.064,4.051),
                  1.243,.127,.881,'9a7b60')
            for s in (-1,1):
                handrail(m,(s*3.013,.011,2.298),(s*3.013,.011,-2.364),.508,1.051)
    work=p.pin('town',x,y,z,0,1.,'work_town')
    work.add('fr_stage0',0.,.014,-.039,0,.727)
    work.glow(-2.073,1.338,1.42,.481)
    f=p.pin('town',x,y,z,0,1.,'done_town')
    for name,u,s,h in [('row02',-1.462,.812,4.496),('row01',1.449,.807,5.623)]:
        f.add(name,u,.016,-.632,0,s)
        f.smoke(u-.992,.015+s*h,-.825,.277,.089)
    f.add('harbor_cask',2.572,.009,1.158,-.177,.671)
    f.add('harbor_bench',.89,.019,2.116,.012,.68)
    f.lamp(-2.698,.022,2.132,.836)
    f.walk((1.927,.014,1.435),(-1.879,.014,1.459))

def residential(f,j):
    buildings=[
        [('pit_terrace0',0,.277,.839)],
        [('row01',-1.759,.148,.921),('row00',1.491,.188,.876)],
        [('row04',-1.854,.142,.918),('row07',1.625,.331,.939)],
        [('pit_terrace1',0,.194,.921)],
        [('row02',-1.628,.192,.879),('row06',1.854,.19,.948)],
        [('row03',-1.833,.149,.924),('row05',1.641,.185,.88)]]
    f.add('fr_backcourt')
    for k,x,z,s in buildings[j]:
        f.add(k,x,.089,z,0,s)
        if k.startswith('pit_'):
            f.smoke(x,.089+s*(6.701 if k.endswith('0') else 5.42),z-.18,.286,.093)
        else:
            f.smoke(x-.992,.089+s*(5.63 if k in ('row01','row03','row04') else 4.49),z-.193,.289,.088)
    f.add('harbor_bench',1.306,.092,2.27,.035,.82)
    f.add('harbor_cask',-2.813,.095,2.194,0,.76)
    f.walk((-2.482,.089,2.496),(.256,.089,2.496))

def market(f,j):
    a,b=[(0,1),(1,2),(1,0),(2,0),(2,1),(0,2)][j]
    for t,q in ((-1,a),(1,b)):
        x=t*1.776
        f.add('fr_arcade_%d'%q,x,.089,-.669,0,.884)
        s=6.313 if q==2 else 4.89
        f.smoke(x-1.116,.091+s*.884,-.979,.27,.078)
    f.add('fr_stall' if j%2 else 'valley_stall',-1.871,.091,2.051,0,.761)
    f.add('harbor_grain',2.419,.096,1.914,.106,.883)
    f.add('harbor_cask',3.144,.094,1.389,0,.79)
    f.walk((-.677,.093,2.178),(1.793,.092,2.157))

def ordinary_store(f,j):
    f.add('fr_warehouse_%d'%(j%2),.0,.089,-.627,0,.881 if j in (1,2) else .94)
    f.add('harbor_dray',1.917,.092,1.699,.097,.751)
    for i in range(3):
        f.add('harbor_crate',-2.619+i*.759,.095,1.659,.09*cos(2.72*i),.925)
    f.add('harbor_crate',-2.516,.579,1.66,-.068,.783)
    f.add('harbor_cask',-3.083,.095,1.316,.0,.809)
    f.walk((-.782,.092,2.307),(2.777,.092,2.325))

def housing(p):
    ward_meshes(p)
    civic(p)
    for j,(x,y,z,r) in enumerate(BLOCKS):
        key='block%d'%j
        p.marker(key,(x,y+4.719,z),[7.853,5.752,5.48])
        f=p.pin(key,x,y,z,r,1.,'work_'+key)
        f.add('fr_stage%d'%(j%2))
        f.add('harbor_crate',3.407,.073,-1.556,.119,.764)
        f.add('harbor_dray',3.568,.067,.961,1.57,.68)
        f.lamp(-3.19,.049,2.381,.839)
        for kind,func in [('house',residential),('market',market),('store',ordinary_store)]:
            f=p.pin(key,x,y,z,r,1.,'done_'+key+'_'+kind)
            f.add('fr_walk_%d'%(j%2))
            f.lamp(-3.374,.09,2.234,.918)
            func(f,j)
