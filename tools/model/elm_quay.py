"""Ruined toll house, navigation mark, surveying bivouac and passenger landing."""
from elm_land import *
from elm_street import steps

def canvas(m,w,d,hgt,cloth,lean=.0):
    # Sun-bleached ridge tent with a double apron, button loops and guys.
    for s in [-1,1]:
        for j in range(7):
            a,b=d*(j/7-.5),d*((j+1)/7-.5)
            edge=lambda z: (s*w*(.47+.017*sin(z*14)),hgt*.233,z)
            fold=lambda z: (s*w*(.26+.012*sin(z*12)),hgt*.58,z)
            ridge=lambda z: (lean,hgt*(.94+.044*(z*2/d)**2),z)
            k=tint(cloth,(1.04,.98,.91,1.)[j%4])
            for low,high in [(edge,fold),(fold,ridge)]:
                for sign in [-1,1]:
                    m.face([low(a),low(b),high(b),high(a)],k,PLAIN,(sign*s,.72*sign,0),(.79,.81,.99,1.))
            m.face([edge(a),edge(b),(s*w*.501,.027,b),(s*w*.501,.034,a)],
                   tint(k,.72),PLAIN,(s,0,0))
            if j in (0,3,6):
                u=a if j==0 else b
                m.rod(edge(u),(w*.59*s,.01,u+.08*s),.01,CORD,TIMBER,5,caps=False)
                m.cyl(w*.59*s,0,u+.081*s,.024,.136,WOOD,TIMBER,5)
        m.cyl(0,.002,s*d*.5,.046,hgt+.081,'654835',TIMBER,7)
        m.box(0,.043,s*d*.5,w*.973,.083,.061,OLD,TIMBER)
        if s<0:
            m.face([(-w*.487,.046,-d*.5),(w*.487,.046,-d*.5),(lean,hgt*.985,-d*.5)],cloth,PLAIN,(0,0,-1))
        else:
            for t in [-1,1]:
                m.face([(w*.226*t,.046,d*.5),(w*.49*t,.046,d*.5),(lean,hgt*.986,d*.5)],
                        tint(cloth,.81),PLAIN,Z)
                m.rod((w*.226*t,.046,d*.5),(lean,hgt*.986,d*.5),.029,FLAX,TIMBER,6)
                m.box(.163*t,.353,d*.27,.316,.596,.034,'352d22',PLAIN)
            m.box(0,.618,d*.272,.463,.364,.043,LIT,WINDOW)
    m.rod((lean,hgt*.974,-d*.53),(lean,hgt*.974,d*.53),.027,WOOD,TIMBER,6)

def theodolite(m):
    for j in range(3):
        a=TAU*j/3
        base=(.32*cos(a),0,.32*sin(a))
        tip=(.066*cos(a),.702,.066*sin(a))
        m.beam(base,tip,.039,WOOD,TIMBER)
        m.rod(mix(base,tip,.093),mix(base,tip,.156),.036,GILT,BRASSWORK,8)
    for y,r,c in ((.69,.117,IRON),(.722,.124,GILT),(.757,.109,BRASS),(.793,.051,FERRO)):
        m.cyl(0,y,0,r,.036,c,BRASSWORK,16)
    for z in [-.046,.046]:
        m.box(0,.858,z,.051,.145,.035,BRASS,BRASSWORK)
    m.rod((-.126,.86,0),(.168,.934,0),.055,BRASS,BRASSWORK,12)
    m.rod((.159,.93,0),(.205,.945,0),.064,FERRO,IRONWORK,12)
    m.rod((-.159,.849,0),(-.112,.864,0),.038,SOOT,IRONWORK,12)

def camp(p):
    g='done_camp'
    with p.plot(g) as m:
        rng=random.Random(509)
        for i in range(34):
            x,z=rng.uniform(-3.1,3.1),rng.uniform(-1.72,1.69)
            m.cyl(x,-.034,z,rng.uniform(.12,.54),rng.uniform(.035,.046),tint('79694a',rng.uniform(.78,1.13)),SOIL,7)
    g='bay_canvas'
    p.at(g,'bay_tents')
    with p.new('bay_tents').at() as m:
        # Survey cabin with guyed fly. The far cot carries the signal pennant.
        with m.at(-1.61,.018,-.21,2.842):
            canvas(m,2.08,2.03,1.614,'c0ad8c')
        with m.at(.87,.029,.99,2.997):
            canvas(m,1.86,1.48,1.446,'927b54',.051)
        for x in [-2.13,-1.26,-.396]:
            m.beam((x-.436,.059,-1.631),(x+.412,.059,-1.621),.128,'746049',TIMBER,.087)
    with p.plot('done_camp') as m:
        for hgt,r,c in [(0.,.112,'62513f'),(.164,.052,WOOD),(.731,.036,IRON),(2.12,.027,BRASS)]:
            m.cyl(-2.81,hgt,1.183,r,.213 if hgt==0 else 1.17,c,0,7,r*.91)
        m.cyl(-2.81,.32,1.183,.035,2.381,WOOD,TIMBER,7,.022)
        for y,ht,c in [(2.73,.176,'994631'),(2.905,.061,IVORY),(2.966,.134,'994631')]:
            for s in [-1,1]:
                m.face([(-2.81,y,1.183),(-2.138,y-.071,1.087),(-2.138,y+ht-.071,1.087),(-2.81,y+ht,1.183)],
                       c,PLAIN,(0,0,s))
    with p.frame('bay_tents').at() as m:
        # Partly open folding map on trestles.
        with m.at(1.41,.04,-.973,-.19):
            for x in [-.46,.46]:
                for z in [-1.,1.]:
                    m.beam((x,0,.263*z),(x,.443,-.146*z),.048,'6c4b30',TIMBER)
            m.box(0,.426,0,1.33,.068,.631,OAK,TIMBER)
            m.box(.034,.466,.017,.803,.018,.508,'d2c19b')
            for i in range(5):
                m.beam((-.31+i*.116,.478,.06+.103*sin(i)),(-.31+(i+1)*.116,.478,.06+.103*sin(i+1)),.013,'816d56')
            for x in [-.397,.457]:
                m.rod((x,.497,-.241),(x,.497,.287),.047,'cebe9b',PLAIN,7)
            m.cyl(-.56,.44,-.116,.058,.097,INK)
        with m.at(2.573,.063,.178,-.941):
            theodolite(m)
        # Coal stove and suspended kettle.
        with m.at(-.011,.023,-.674):
            for i in range(8):
                a=i*pi/4
                m.cyl(.269*cos(a),-.021,.269*sin(a),.11,.143,'656057',STONE,5,.083)
                m.cyl(.125*cos(a),.026,.125*sin(a),.094,.123,LIT,LAMP,5,.026)
            for i in range(3):
                a=i*TAU/3
                m.rod((.416*cos(a),0,.416*sin(a)),(-.062*cos(a),.866,-.062*sin(a)),.024,'53402c',TIMBER,5)
            m.rod((0,.743,0),(0,.42,0),.011,IRON,IRONWORK,5)
            m.lathe(0,.176,0,[(0,.066),(.052,.138),(.172,.146),(.224,.114),(.251,.132)],SOOT,IRONWORK,12)
            m.cyl(0,.42,0,.131,.028,FERRO,IRONWORK,12,.025)
        for x,z in [(-.546,1.524),(2.93,-1.546)]:
            m.cyl(x,0,z,.024,.83,'775d37',TIMBER,6)
            m.cyl(x,.801,z,.098,.067,FERRO,IRONWORK,8)
            m.cyl(x,.865,z,.064,.147,LIT,LAMP,6,.082)
            m.cyl(x,1.01,z,.107,.068,FERRO,IRONWORK,8,.019)
            p.glow(g,x,.939,z,1.91,.88)
    for typ,x,z,a in [('harbor_crate',-1.642,1.67,.133),('harbor_grain',-2.41,1.62,.092),
                      ('harbor_cases',-.854,1.285,.371),('harbor_cask',2.83,1.53,.057),('harbor_crate',2.63,.86,.123)]:
        p.at(g,typ,x,.061,z,a,.899)
    p.glow(g,-.011,.216,-.674,1.687,.81)
    p.smoke(g,-.011,.412,-.674,.174,.461)
    p.walk(g,(-1.81,.033,-1.823),(2.414,.033,-1.813))

def broken_arch(m,w,d,hgt,brick,front=True):
    rng=random.Random(192)
    if front:
        r=(w-.69)*.5
        y=hgt-r-.248
        for s in [-1,1]:
            x=(w*.5-.186)*s
            m.box(x,y*.5,0,.381,y,.44,brick,MASONRY)
            m.box(x,.179,0,.461,.358,.502,'776958',STONE)
            m.box(x,y,0,.468,.135,.544,STONECAP,STONE)
        for j in range(13):
            a,b=pi*(j+.007)/13.,pi*(j+.994)/13.
            ro=r+.237+(.117 if j==6 else 0.)
            co=tint('aa8771' if j%2 else 'ab937c',rng.uniform(.84,1.16))
            for s in [-1,1]:
                m.face([(t*cos(k),y+t*sin(k),s*.221) for k,t in [(a,r),(a,ro),(b,ro),(b,r)]],co,STONE,(0,0,s))
            for t,n in [(r,-1),(ro,1)]:
                m.face([(t*cos(k),y+t*sin(k),s*.221) for k,s in [(a,1),(b,1),(b,-1),(a,-1)]],
                       co,STONE,(n*cos(a),n*sin(a),0))
            if j in [0,1,2,3,9,10,11,12]:
                t=ro+.037
                m.box(t*cos(a),y+t*sin(a),0,.234,.207,.403,brick,MASONRY)
        for x in [-.63,-.38,-.13,.12,.37,.62]:
            f=.47+.13*sin(x*15)
            m.box(x,f*.5,0,.107,f,.058,'614433',TIMBER)
        m.beam((-.81,.172,.031),(.73,.352,.031),.071,WOOD,TIMBER)
    else:
        for j in range(9):
            t=w*((j+.5)/9-.5)
            height=.12+hgt*(.485+.415*sin(j*.744))
            m.box(t,height/2,0,w/9-.0015,height,d,tint(brick,rng.uniform(.76,1.09)),MASONRY,bottom=False)
            m.box(t+.044,height+.057,0,w/9-.048,.137,d*.81,'927355',MASONRY)

def relic(p):
    g='lot_ferry'
    rng=random.Random(352413)
    with p.plot(g) as m:
        # The old fee arch is the first recognizable shape in the clearing.
        m.box(-2.4,.071,-.21,4.25,.184,3.44,'837761',STONE,bottom=False)
        with m.at(-2.338,.159,1.273):
            broken_arch(m,2.49,.298,3.641,'7a4a3e')
        for x in [-4.17,-.49]:
            with m.at(x,.123,-.26,pi/2 if x< -1 else -pi/2):
                broken_arch(m,3.16,.269,2.81,'754736',False)
        with m.at(-2.31,.143,-1.835,pi):
            broken_arch(m,3.8,.271,2.637,'804a36',False)
        with m.at(-4.03,.117,1.16):
            m.box(0,1.353,0,.714,2.758,.782,'7f4935',MASONRY)
            m.box(0,2.721,0,.84,.181,.896,'ac967e',STONE)
            m.box(0,3.511,0,.543,1.536,.572,'894937',MASONRY)
            m.box(0,4.311,0,.617,.166,.657,'9f8370',STONE)
            m.cyl(.11,4.39,0,.121,.296,'714333',MASONRY,8,.101)
        for k in range(14):
            a=(-4.1+rng.uniform(-.17,.18),rng.uniform(1.19,2.673),rng.uniform(-1.529,.938))
            b=(rng.uniform(-3.04,-.341),.306,rng.uniform(-1.422,.876))
            m.beam(a,b,.113,'5f4935',TIMBER,.16)
        for j in range(51):
            x=-2.3+rng.uniform(-1.651,1.641)
            z=rng.uniform(-1.42,1.046)
            with m.at(x,rng.uniform(.174,.342),z,rng.uniform(-pi,pi)):
                m.box(0,0,0,.273,.129,.183,tint(RUSSET,.64+.5*rng.random()),MASONRY)
        # Two capstans and the remains of a semaphore landing signal.
        with m.at(3.4,.027,.68):
            m.cyl(0,.014,0,.84,.406,'776b54',STONE,14,.762)
            m.cyl(0,.412,0,.67,.122,'564736',IRONWORK,12)
            m.cyl(0,.52,0,.312,.998,'493632',IRONWORK,12,.227)
            for y in [.86,.916,.97,1.024]:
                m.cyl(0,y,0,.336,.045,'977953',TIMBER,12)
            m.cyl(0,1.509,0,.351,.117,'70432c',IRONWORK,12)
            m.beam((-.12,1.581,.014),(-1.342,.136,1.211),.092,'664b38',TIMBER)
            rope(m,(.133,.96,.25),(.31,.071,1.286),.21,.047)
        for i in range(13):
            x=-4.7+i*.682
            y=rng.uniform(-.21,.37)
            z=3.961+rng.uniform(-.093,.054)
            m.box(x,-.812+y/2,z,.24,1.726+y,.25,tint('584b3c',rng.uniform(.69,1.02)),TIMBER)
            if i<5 or i>7:
                m.box(x,-.264,z-.53,.64,.206,1.316,'695847',TIMBER)
        for x in [-3.632,-.847,2.04]:
            m.beam((x,-1.338,5.18),(x+.181,.119,5.18),.19,'554838',TIMBER)
            m.cyl(x+.18,.034,5.18,.152,.083,'493a2d',IRONWORK,8)
        for i in range(16):
            x=-2.75+i*.213
            if i in [3,4,9,13,14]:continue
            m.beam((x,.019,2.83),(x+.089,-.56+.21*cos(i),4.81+.391*sin(i*1.38)),.204,'7a6043',TIMBER,.116)
        for j in range(5):
            a=(4.68-j*.063,0,-.41)
            b=(3.74-j*.102,1.43+.26*j,-1.46)
            m.beam(a,b,.071,'633e32',TIMBER)
        for i in range(21):
            u,v=rng.uniform(.4,2.15),rng.uniform(-2.18,2.06)
            with m.at(u,.016,v,rng.uniform(-.12,.109)):
                m.box(0,0,0,.44,.059,.372,'81725d',STONE,bottom=False)
    for j in range(103):
        x,z=rng.uniform(-4.81,4.85),rng.uniform(-2.38,3.34)
        if -.45<x<2.326:continue
        y=terrain_height(x-1.85,z+3.85)
        p.at(g,'bush'+str(j%4),x,y-.069,z,rng.uniform(0,TAU),rng.uniform(.61,1.46))
    for j in range(92):
        x,z=rng.uniform(-4.8,4.77),rng.uniform(2.58,4.16)
        y=terrain_height(x-1.85,z+3.85)
        p.at(g,'crag'+str(j%3),x,y-.187,z,rng.uniform(0,TAU),rng.uniform(.198,.61))
    p.at(g,'elm_bay1',3.193,-.096,-1.334,.631,.86)

def beacon(p):
    # Surviving far-bank gauging tower. Land and river levels are deliberately
    # independent so the pile ends remain embedded in the rocky spit.
    x,z=-10.71,20.941
    y=max(terrain_height(x+dx,z+dz) for dx in [-1.1,0,1.1] for dz in [-1.1,0,1.1])+.18
    m=p.new('bay_light','白榆湾水尺塔')
    body=[(-2.9,1.816),(-.3,1.616),(-.09,1.694),(.16,1.661),(.189,1.54)]
    m.lathe(0,0,0,body,'696555',STONE,12)
    m.cyl(0,.164,0,1.617,.11,'997e68',STONE,12)
    m.cyl(0,.276,0,.98,2.34,'835342',MASONRY,12,.735)
    for u,r in [(.33,1.018),(.461,.989),(1.664,.878),(2.531,.807),(2.676,.913)]:
        m.cyl(0,u,0,r,.128,'aa9274',STONE,12)
    m.cyl(0,2.806,0,.982,.115,IRON,IRONWORK,16)
    for j in range(8):
        with m.at(rot=j*pi/4):
            m.box(0,3.361,.594,.053,.892,.063,FERRO,IRONWORK)
            if j%2:
                h._sash(m,0,1.83,.847,.279,.491,False,LIME,0,0)
            if j==4:
                h._door(m,0,.957,'3c534b',False)
            m.beam((0,2.92,.944),(0,3.337,.944),.039,FERRO,IRONWORK)
            m.beam((0,3.324,.944),(.666,3.324,.666),.038,FERRO,IRONWORK)
    m.cyl(0,3.774,0,.861,.071,'4b5e55',METAL,12)
    m.lathe(0,3.81,0,[(0,.866),(.151,.613),(.409,.346),(.674,.124)],BLUEGREEN,ROOF,12)
    m.cyl(0,4.44,0,.107,.174,GILT,BRASSWORK,8,.068)
    m.cyl(0,4.61,0,.028,.626,FERRO,IRONWORK,6)
    m.box(.133,5.11,0,.267,.143,.026,RUST,PLAIN)
    m.cyl(0,3.015,0,.131,.336,FERRO,IRONWORK,8)
    m.cyl(0,3.306,0,.236,.081,GILT,BRASSWORK,9)
    p.put('bay_light',x,y,z,-.29,1.)
    g='done_ferry'
    m=p.frame(g)
    m.cyl(x,y+3.391,z,.254,.176,'ffd67d',BEACON,12)
    m.cyl(x,y+3.546,z,.292,.098,GILT,BRASSWORK,12,.139)
    p.glow(g,x,y+3.455,z,2.56,1.41,True)
    # Heavy timber tide ruler and brace at the waterline.
    m=p.m
    with m.at(x-.436,0,18.43,-.184):
        m.box(0,-.22,0,.209,3.141,.139,WOOD,TIMBER)
        m.beam((0,-1.056,1.436),(0,1.006,.053),.116,'67523c',TIMBER)
        for j in range(14):
            m.box(-.039,.919-j*.116,-.08,.104 if j%4 else .213,.032,.027,'c9bfa6')
        m.box(0,1.256,0,.271,.161,.213,'8f5342',PAINTED)
    p.spot('bay_light',x,y+4.03,z)
    p.props['boxes']['bay_light']=[2.87,5.12,2.87]

def ticket(m):
    # Facing the landing: buff arch keys, dark bottle-green doors,
    # cast-iron brackets, an octagonal lantern and a fish-scale roof.
    m.box(0,.153,0,3.994,.307,3.29,'807362',STONE,bottom=False)
    for a,w,d,n in [(0.,3.72,3.05,3),(pi,3.72,3.05,3),(pi/2,3.05,3.72,2),(-pi/2,3.05,3.72,2)]:
        with m.at(0,.293,0,a):
            for j in range(n):
                with m.at(w*((j+.5)/n-.5),0,d*.5):
                    door=(a==0 and j==1) or (a==pi/2 and j==1)
                    h._opening(m,w/n,1.994,.407 if door else .337,.062 if door else .546,
                               1.311,brick=RUSSET,lit=(j==0 or a==0),door=door,trim=LIME,t=.081,count=8)
                    if door:
                        m.box(0,-.09,.349,1.067,.196,.616,'a49275',STONE)
                        m.box(0,-.171,.721,1.207,.114,.226,'a1896a',STONE)
            m.box(0,1.864,d/2+.015,w+.078,.115,.165,'b3997a',PLASTER)
            m.box(0,1.984,d/2+.038,w+.178,.145,.179,STONECAP,STONE)
            for s in [-1,1]:m.box(w*.466*s,.945,d*.5,.217,1.88,.151,'ac876c',PLASTER)
            h._frieze(m,0,1.942,d/2+.116,w,.184,.123)
            gutter(m,(-w/2-.148,2.073,d/2+.167),(w/2+.148,2.073,d/2+.167),.035,(.083,))
    h._rect_hip(m,2.365,3.203,4.143,3.494,2.769,1.161,SLATE,SLATES,0)
    h._rect_hip(m,3.205,3.346,2.798,1.178,2.398,.817,'486253',ROOF,7)
    m.box(0,3.354,0,2.41,.096,.851,BLUEGREEN,ROOF)
    for j in [-1,1]:
        h._loft(m,j*1.061,2.499,1.459,RUSSET,True)
    h._stack(m,-1.387,2.691,-.499,1.211,.409,.361,RUSSET)
    with m.at(.169,3.271,0,pi/8):
        m.cyl(0,.032,0,.615,.202,RUST,MASONRY,8)
        m.cyl(0,.231,0,.647,.091,LIME,PLASTER,8)
        for j in range(8):
            with m.at(rot=j*pi/4):
                m.box(.181,.648,.446,.054,.683,.071,'354442',METAL)
                h._panel(m,0,.624,.443,.358,.59,LIT,WINDOW)
                m.box(0,.639,.481,.021,.591,.024,IRON,IRONWORK)
        m.cyl(0,.937,0,.627,.063,GILT,BRASSWORK,8)
        m.lathe(0,.99,0,[(0,.693),(.131,.481),(.267,.286),(.481,.114),(.531,.077)],BLUEGREEN,ROOF,8)
        m.cyl(0,1.502,0,.081,.442,GILT,BRASSWORK,7,.015)
    awning(m,0,1.987,1.591,3.251,.78,BOTTLE,.239)
    for s in [-1,1]:
        m.cyl(s*1.457,.064,2.336,.043,1.738,FERRO,IRONWORK,8)
        m.cyl(s*1.457,.064,2.336,.097,.219,BOTTLE,METAL,8,.063)
        m.beam((s*1.457,1.39,2.336),(s*1.053,1.692,2.336),.047,BOTTLE,METAL)

def landing(p):
    g='done_ferry'
    p.touch_area(g,'ferry',(.418,.24,4.21),(8.65,2.013,2.471))
    with p.plot(g) as m:
        apron(m,10.48,5.625,.069,'786f63','8d816f',-.131)
        # Cast-iron passenger canopy at the head of the slip.
        m.box(1.171,.124,.126,1.997,.127,4.7,'ae9b7f',STONE)
        for z in [-1.683,-.34,.977,2.292]:
            for s in [-1,1]:
                x=1.17+s*.881
                m.cyl(x,.194,z,.069,1.937,BOTTLE,IRONWORK,8,.056)
                for y,r in [(.212,.109),(.398,.091),(1.818,.084),(1.98,.096)]:
                    m.cyl(x,y,z,r,.079,GILT if y>1 else FERRO,BRASSWORK,8,.082)
                m.beam((x,1.637,z),(x-s*.367,2.087,z),.051,BLUEGREEN,IRONWORK)
                m.beam((x,2.127,z),(1.17,2.537,z),.068,BOTTLE,METAL)
            m.box(1.17,2.117,z,2.079,.087,.057,FERRO,METAL)
        for side in [-1,1]:
            x=1.17+1.144*side
            for j in range(10):
                v=-1.85+.44*j
                m.face([(x,2.071,v),(x,2.071,v+.437),(1.17,2.548,v+.437),(1.17,2.548,v)],
                       '577773',DARK_GLASS,Y)
                m.beam((x,2.071,v),(1.17,2.548,v),.041,OXIDE,METAL)
            m.box(x,2.051,.342,.073,.159,4.47,BOTTLE,METAL)
        m.box(1.17,2.563,.342,.136,.137,4.497,BLUEGREEN,ROOF)
        for z in [-1.873,2.559]:
            h._profile(m,1.17,2.198,z-.071,.232,.138,16,GILT,BRASSWORK)
            h._profile(m,1.17,2.198,z+.056,.201,.034,16,LIT,WINDOW)
        # The masonry abutment and stone-faced approach disappear below water.
        m.box(.219,-.61,2.874,10.09,1.472,1.12,'716957',STONE,bottom=False)
        for i in range(13):
            x=-4.397+i*.763
            m.box(x,-.45,3.448,.747,1.118,.172,tint('80705d',1.-.085*(i%3)),STONE,bottom=False)
            m.box(x,.127,3.397,.755,.13,.37,'a49886',STONE,bottom=False)
        for x in [-3.661,-1.521,.643,2.761,4.653]:
            for z in [3.552,5.343]:
                m.cyl(x,-1.647,z,.112,1.81,'5e493c',TIMBER,10)
                m.cyl(x,.104,z,.126,.128,'493a2b',IRONWORK,9)
                m.cyl(x,-.572,z,.119,.171,'312f27',TIMBER,9)
            m.box(x,-.058,4.371,.214,.27,2.249,'5d4436',TIMBER)
        for j in range(32):
            x=-3.795+j*.272
            m.box(x,.119,4.404,.267,.118,2.174,tint('89694c',.82+.061*(j%5)),TIMBER)
            if j%2:
                for z in [3.701,5.18]:
                    m.cyl(x,.175,z,.018,.014,SLAG,IRONWORK,6)
        for x in [-3.811,4.79]:
            fence(m,(x,.181,3.526),(x,.181,5.365),2,.59)
        for x in [-2.69,-.62,1.499,3.631]:
            m.beam((x-.94,-.745,5.283),(x+.98,-.056,5.283),.127,'674539',TIMBER)
            m.beam((x-.94,-.056,5.327),(x+.98,-.745,5.327),.107,'674539',TIMBER)
        m.box(.42,.029,5.385,8.741,.191,.129,'4a382a',TIMBER)
        m.box(.42,-.424,5.381,8.741,.152,.116,'4c3d33',TIMBER)
        for x in [-3.61,-1.514,.588,2.731,4.641]:
            m.box(x,-.359,5.461,.167,1.122,.167,'654d34',TIMBER)
            m.box(x,.186,5.461,.196,.075,.195,SLAG,IRONWORK)
    m=p.new('bay_booking')
    ticket(m)
    p.at(g,'bay_booking',-2.594,.069,-.21)
    p.smoke(g,-3.981,4.369,-.709,.185,.416)
    p.glow(g,-2.385,4.001,-.21,2.077,.74)
    for u,v in [(-4.934,2.371),(-3.714,3.188),(4.69,3.088),(-.07,2.081)]:
        p.lamp_at(g,u,.13,v,.851)
    for key,x,y,z,a,s in [
        ('harbor_bollard',-2.86,.177,5.191,0,1),('harbor_bollard',3.823,.177,5.143,0.,1.),
        ('harbor_rescue',-3.604,.182,4.44,pi*.5,.98),('harbor_cask',-2.306,.188,3.939,.173,.91),
        ('harbor_crate',-2.961,.195,3.999,.32,.86),('harbor_cases',-1.697,.186,3.924,-.271,1.11),
        ('harbor_bench',2.854,.091,-.921,-pi*.5,.92),('harbor_bench',2.854,.091,.382,-pi*.5,.92),
        ('harbor_derrick',3.802,.16,2.301,-pi/2-.29,.821),
        ('harbor_crate',4.388,.1,-1.687,.273,.881),('harbor_dray',4.086,.111,-.517,-1.415,.82)]:
        p.at(g,key,x,y,z,a,s)
    p.walk(g,(1.167,.192,-2.31),(1.167,.192,4.949))
    p.walk(g,(-2.771,.19,4.686),(3.792,.19,4.686))

def make(p):
    camp(p)
    survey_office(p)
    relic(p)
    beacon(p)
    landing(p)


def survey_office(p):
    """The settlers keep the camp's mast as their survey datum. A tiled
    drafting room, public map table and open instrument terrace follow later.
    """
    g='bay_survey'
    m=p.new('bay_chartroom')
    p.at(g,'bay_chartroom')
    apron(m,6.306,4.023,.097,'786752','8c7c66')
    # Lime and ochre survey office, deep casement lights over a sandstone base.
    with m.at(-.729,.114,-.456):
        w,d=3.821,2.514
        m.box(0,.285,0,w+.092,.553,d+.121,'806950',STONE)
        m.box(0,1.341,0,w,1.818,d,'b89975',PLASTER)
        m.box(0,2.22,0,w+.141,.137,d+.117,'35494a',PAINTED)
        for i in range(4):
            with m.at(rot=i*pi/2):
                width,dep=(w,d) if i%2==0 else (d,w)
                z=dep/2
                m.box(0,.586,z,width+.094,.122,.149,'845238',TIMBER)
                m.box(0,2.051,z,width+.108,.108,.123,BOTTLE,TIMBER)
                if i==0:
                    h._door(m,1.137,z,BOTTLE,True,LIME)
                    h._oriel(m,-.451,.644,z,1.957,1.121,'29504d',True)
                else:
                    count=2 if i%2 else 3
                    for j in range(count):
                        x=(j+.5-count*.5)*1.126
                        h._sash(m,x,1.319,z,.688,.968,(i+j)%2,LIME,2,1,1)
                for s in [-1,1]:
                    x=s*(width/2-.122)
                    m.box(x,1.346,z,.117,1.837,.144,'4d4434',TIMBER)
                    m.beam((x,1.716,z+.113),(x-.31*s,2.119,z+.116),.086,'674830',TIMBER)
                for k in range(round(width/.231)):
                    x=-width*.5+.111+k*.231
                    m.beam((x,2.152,z),(x,2.261,z+.168),.062,'704d32',TIMBER)
        h._rect_hip(m,2.269,3.338,w+.346,d+.437,w-1.379,.756,'395458',SLATES)
        m.box(0,3.394,0,w-1.336,.13,.809,'555a56',METAL)
        for i in [-1,1]:
            h._loft(m,i*.891,2.446,1.162,'a9754f',i==1)
        h._row_lights(m,-.23,(2.542,-1.252),(3.119,-.711),1.606,6)
        h._stack(m,-1.31,2.646,-.481,1.073,.401,.43,'8f4536',2)
        gutter(m,(-2.092,2.249,1.469),(2.084,2.249,1.469),.047,(.054,.91))
        # High narrow lantern for the map tables.
        m.box(.173,3.672,0,1.303,.451,.668,'4a4636',TIMBER)
        for s in [-1,1]:
            for j in range(5):
                m.box(-.306+.239*j,3.679,.343*s,.19,.337,.029,LIT if j%3 else '688687',
                      WINDOW if j%3 else DARK_GLASS)
        with m.at(.172,.0,.0):
            h._rect_hip(m,3.892,4.153,1.597,.922,1.075,.167,'517569',ROOF,4)
        m.box(.173,4.138,0,1.141,.069,.193,'5e5b41',BRASSWORK)
    # Open theodolite deck with timber steps. Survey tripod marks the same
    # datum as the folding table and portable scope in the original camp.
    with m.at(2.112,.109,-.56):
        m.box(0,.192,0,1.543,.367,2.228,'85684e',STONE)
        for j in range(10):
            m.box(0,.418,-.989+.221*j,1.572,.086,.212,tint('96704f',.796+.071*(j%4)),TIMBER)
        for x in [-.714,.714]:
            fence(m,(x,.463,-1.061),(x,.463,.964),3,.471,False)
        fence(m,(-.721,.463,-1.084),(.716,.463,-1.083),3,.487,False)
        for j in range(3):
            m.box(0,.362-.121*j,1.204+.194*j,1.427,.131,.225,'976d48',TIMBER)
        with m.at(0,.463,.129,.911,1.173):theodolite(m)
    m.box(-2.356,.838,1.562,.651,.807,.279,'6d4732',TIMBER)
    m.box(-2.356,1.281,1.562,.762,.106,.357,'425850',ROOF)
    m.box(-2.356,.934,1.704,.56,.523,.026,'c7b68a',PLASTER)
    for i in range(4):
        m.box(-2.376,.794+i*.103,1.726,.372+.062*sin(i*1.36),.026,.028,'684f35',PAINTED)
    p.at(g,'harbor_bench',-1.167,.129,1.256,-.096,.887)
    p.at(g,'harbor_cases',1.393,.122,1.286,.036,.838)
    p.lamp_at(g,2.841,.143,1.548,.751)
    p.glow(g,.237,1.421,1.294,1.956,.76)
    p.smoke(g,-2.041,4.151,-.922,.134,.382)
    p.walk(g,(-1.951,.109,1.816),(2.444,.109,1.816))
