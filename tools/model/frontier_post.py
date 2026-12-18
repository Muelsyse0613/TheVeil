"""Coaching inns for the unchartered roads.

Each stop has a different shell, but freight was moved between them in the
same double-horse coach. Origin is the inn yard, facing the road (+Z).
"""
from frontier_civil import *

LIVERY='6e2720'
SILL='bda580'
SHADE='424746'

def horse(m,seed,c,gait=False):
    """Resting draught horse. Sections sampled on the spine give a full barrel,
    divided flank, withers and narrower poll/jaw. A standing leg is not the
    same silhouette at hip, hock, fetlock and shoe.
    With gait, each leg carries its own motion tag (9, 10 fore; 11, 12 hind)
    for the walking stride in carts.gdshader.
    """
    rng=random.Random(seed)
    def loft(sections,base):
        rings=[]
        n=11
        for x,y,z,major,minor,tilt in sections:
            ring=[]
            for i in range(n):
                a=TAU*i/n
                v=major*cos(a)
                ring.append((x-v*sin(tilt),y+v*cos(tilt),z+minor*sin(a)))
            rings.append(ring)
        for j,(left,right) in enumerate(zip(rings,rings[1:])):
            for i in range(n):
                middle=mix(sections[j][:3],sections[j+1][:3],.5)
                quad=[left[i-1],left[i],right[i],right[i-1]]
                normal=unit(sub(scale(add(add(quad[0],quad[1]),add(quad[2],quad[3])),.25),middle))
                val=.69+.338*ramp(normal[1],-.394,.641)
                m.face(quad,tint(base,val),PLAIN,normal,(.949,1.,1.028,1.))
        for points,a,b in ((rings[0],0,1),(rings[-1],-1,-2)):
            m.face(points,base,PLAIN,sub(sections[a][:3],sections[b][:3]))
    dark='302421'
    coat=c
    loft([(-.493,.611,.0,.073,.084,.0),(-.431,.613,.0,.169,.149,.0),
          (-.353,.601,.0,.209,.173,.0),(-.272,.615,.0,.191,.151,.0),
          (-.126,.609,.0,.181,.178,.0),(.013,.603,.0,.203,.191,.0),
          (.142,.622,.0,.216,.187,.0),(.219,.643,.0,.233,.165,.0),
          (.283,.634,.0,.186,.138,.14),(.338,.646,.0,.116,.089,.27)],coat)
    loft([(.136,.693,.0,.137,.128,.37),(.208,.742,.0,.166,.148,.763),
          (.309,.796,.0,.179,.121,.939),(.349,.904,.0,.122,.091,.831),
          (.431,.962,.0,.103,.078,.571),(.501,.991,.0,.065,.06,.26)],coat)
    loft([(.381,.926,.0,.052,.051,-.042),(.443,.942,.0,.103,.084,-.214),
          (.521,.922,.0,.107,.083,-.459),(.593,.871,.0,.068,.067,-.64),
          (.634,.807,.0,.061,.061,-.727)],coat)
    loft([(.62,.819,.0,.061,.062,-.729),(.654,.79,.0,.057,.059,-.677),
          (.675,.777,.0,.041,.049,-.674)],'4b382b')
    for side in (-1,1):
        # Scapula, arm and foreleg, followed by stifle and hock on hind leg.
        for fore in (True,False):
            lean=rng.uniform(-.093,.097)
            if fore:
                pts=[(.178,.637,.117,.073),(.233,.48,.124,.064),(.216,.326,.127,.034),
                     (.24,.283,.126,.039),(.247+lean,.116,.131,.023),(.254+lean,.081,.131,.029),
                     (.288+lean,.043,.133,.023)]
            else:
                pts=[(-.348,.655,.11,.077),(-.306,.491,.112,.099),(-.292,.411,.117,.063),
                     (-.411,.282,.126,.036),(-.399+lean,.124,.139,.024),(-.391+lean,.088,.136,.031),
                     (-.353+lean,.043,.132,.024)]
            skin=coat
            tag=(9 if fore else 11)+(side>0) if gait else 0
            with m.motion(tag):
                for j,(a,b) in enumerate(zip(pts,pts[1:])):
                    if j==2:skin=dark
                    if j==4 and (seed+side)%3==0:skin='b69574'
                    m.rod((a[0],a[1],a[2]*side),(b[0],b[1],b[2]*side),a[-1],skin,PLAIN,6,b[-1])
                x,y,z,r=pts[-1]
                m.cyl(x+.009,0,side*z,.046,.041,dark,PLAIN,7,.033)
                m.cyl(x+.009,.0,side*z,.047,.01,'272422',IRONWORK,7)
        # Leather reins, blinkers and the small brass bridle boss.
        m.rod((.427,.991,.039*side),(.415,1.123,.069*side),.033,dark,PLAIN,6,.004)
        m.rod((.482,.958,.067*side),(.482,.958,.094*side),.016,'120f0e',PLAIN,7)
        m.rod((.634,.815,.049*side),(.646,.813,.065*side),.013,dark,PLAIN,5)
        m.beam((.419,1.003,.076*side),(.609,.797,.073*side),.013,'28211e',TIMBER,.021)
        m.box(.454,.938,.084*side,.064,.079,.012,dark,TIMBER)
        m.rod((.444,.924,.086*side),(.444,.924,.096*side),.011,GILT,BRASSWORK,6)
        dock._cable(m,(.575,.812,.077*side),(.037,.714,side*.229),.039,.008,TAR)
    m.rod((-.468,.707,.043),(-.582,.577,-.002),.054,dark,PLAIN,6,.041)
    m.rod((-.582,.577,-.002),(-.565,.209,.116),.043,dark,PLAIN,7,.021)
    m.rod((-.565,.209,.116),(-.519,.106,.077),.029,dark,PLAIN,6,.009)
    for j in range(10):
        u=j/10
        t=.139+.273*u
        h=.857+.195*u
        m.rod((t,h,0),(t-.103,h-.091,.101),.038,'362723',PLAIN,6,.009)
    loops=8 if gait else 14
    for x,ry,rz,h in ((-.194,.18,.172,.608),(.133,.231,.198,.63),(.573,.076,.074,.852)):
        for j in range(loops):
            t=j*TAU/loops
            b=t+TAU/loops
            def pt(a):
                return (x+(.037*cos(a) if x>.5 else -.038*cos(a)),h+ry*cos(a),rz*sin(a))
            m.beam(pt(t),pt(b),.017,'362b23',TIMBER,.027)
    m.box(-.064,.778,.0,.154,.067,.278,'694c38',TIMBER)
    for s in (-1,1):
        m.cyl(-.066,.795,.107*s,.023,.048,GILT,BRASSWORK,7)

def coach():
    m=Mesh('fr_post_coach')
    dark='283131'
    truss='483630'
    with m.at(-.084,.0,.0):
        for x,r in ((-.731,.363),(.641,.299)):
            m.rod((x,r,-.544),(x,r,.544),.047,dark,IRONWORK,7)
            for s in (-1,1):
                with m.at(x,r,.498*s,0 if s==1 else pi):
                    dock._wheel(m,0,0,0,r,0,'9f6b3d',11)
                    dock._disk(m,0.,0.,-.059,.098,.142,LIVERY,PAINTED,9)
                    dock._disk(m,0.,0.,.083,.047,.029,GILT,BRASSWORK,9)
                    m.beam((-.347,.154,-.217),(.011,.073,-.216),.039,dark,IRONWORK)
                    m.beam((.341,.149,-.218),(.011,.074,-.216),.039,dark,IRONWORK)
        m.box(-.061,.468,0,1.923,.091,.669,truss,TIMBER)
        # The canted red wooden body is painted on a separate black chassis.
        dock._rounded(m,-.194,.502,0,1.381,.473,.81,.063,LIVERY,PAINTED)
        dock._rounded(m,-.197,.952,0,1.496,.544,.879,.059,'652b25',PAINTED)
        for y,t in ((.518,.789),(.963,.87),(1.413,.916)):
            m.box(-.197,y,0,1.479,.039,t+.037,GILT,BRASSWORK)
        for s in (-1,1):
            with m.at(0,0,0,0 if s>0 else pi):
                for x in (-.638*s,-.194*s,.253*s):
                    panel(m,x,1.187,.446,.369,.391,'252c2e',DARK_GLASS)
                    for u in (-.17,.179):
                        m.box(x+u,1.189,.457,.027,.407,.029,'936742',TIMBER)
                    panel(m,x,1.31,.453,.336,.019,'976e48',TIMBER)
                panel(m,-.194*s,.761,.409,.441,.374,'8a3426',PAINTED)
                post._wreath(m,-.194*s,.771,.43,.093,6)
                m.box(-.193*s,.394,.503,.53,.047,.187,OAK,TIMBER)
                for x in (-.437*s,.027*s):m.box(x,.462,.475,.039,.114,.076,dark,IRONWORK)
        dock._rounded(m,-.19,1.468,0,1.621,.13,.988,.09,'303833',TIMBER)
        with m.at(-.212,1.608,0):post._case(m,-.224,0,.047,.14,.578,True)
        post._case(m,.091,1.602,-.016,-.372,.476,False)
        for s in (-1,1):
            handrail(m,(-.793,1.59,s*.396),(.384,1.591,s*.395),.181,.411,dark)
            rail._lamp(m,.573,1.038,s*.412,.423,True)
        m.box(.72,.822,0,.436,.087,.743,'40291d',TIMBER)
        m.box(.581,.953,0,.084,.281,.718,LIVERY,PAINTED)
        m.box(.985,.638,0,.219,.069,.798,FIR,TIMBER)
        m.box(-1.041,.621,0,.286,.274,.756,'634630',TIMBER)
        m.box(-1.063,.766,0,.339,.049,.77,dark,IRONWORK)
    for s in (-1,1):
        with m.at(2.187,0,s*.304,.037*s):
            horse(m,164+s,'784127' if s<0 else '54352a')
        dock._cable(m,(.851,.845,.186*s),(2.246,.818,.312*s),.084,.011,'362a22',8)
        m.beam((.763,.443,s*.331),(2.319,.608,s*.537),.043,'775035',TIMBER,.031)
        dock._cable(m,(.719,.483,s*.341),(2.331,.557,s*.512),.133,.012,dark,7)
    m.beam((.866,.423,.0),(2.517,.471,.0),.067,FIR,TIMBER)
    m.box(2.507,.489,0,.103,.081,1.094,'624732',TIMBER)
    return m


def inn_roof(m,style,open_):
    slate=('36494d','485951','414b50')[style] if open_ else '50453b'
    trim=LIME if open_ else '928168'
    if style==0:
        # Alpine inn. Steep dormers, bargeboards, paired brick flues and a
        # cast bell under its own projecting timber weather cap.
        valley._gable(m,6.041,3.802,3.719,1.714,'815b40',slate,SHINGLE,.273,trim,TIMBER)
        for side in (-1,1):
            with m.at(rot=side*pi/2):
                post._timber_gable(m,0,3.722,3.034,3.714,1.654,True)
                victorian._porthole(m,0,4.315,3.218,.286,open_)
            for sign in (-1,1):
                with m.at(side*1.675,3.902,sign*1.807,0 if sign>0 else pi):
                    siding(m,0,-.228,-.47,.924,1.136,.862,'845838',5)
                    with m.at(0,0,-.54,pi*.5):
                        valley._gable(m,1.262,1.071,.586,.466,'8d6548',slate,SHINGLE,.07,trim,TIMBER)
                    post._window(m,0,.018,.124,.413,.423,False,open_,not open_)
        m.box(0,5.207,0,1.196,1.051,1.128,'624834',TIMBER)
        m.box(0,5.744,0,1.377,.139,1.316,trim,TIMBER)
        for s in (-1,1):
            for t in (-1,1):
                m.box(.492*s,6.183,.467*t,.109,.921,.119,FIR,TIMBER)
            m.box(0,6.618,.474*s,1.33,.119,.134,FIR,TIMBER)
        if open_:
            dock._profile(m,0.,5.953,0.,[(0.,.344),(.061,.326),(.134,.285),(.311,.217),(.435,.168),(.498,.061)],'b17f36',BRASSWORK,15)
            m.rod((-.575,6.475,0),(.576,6.475,0),.053,FERRO,METAL,8)
            m.cyl(.0,5.882,.0,.046,.395,INK,IRONWORK,7)
            m.cyl(.0,5.838,.0,.082,.081,GILT,BRASSWORK,8)
            dock._cable(m,(.417,6.401,.0),(.407,5.578,.439),.03,.013,'83512f')
        m.box(0,6.688,0,1.475,.179,1.399,'453b32',TIMBER)
        victorian._rect_hip(m,6.764,7.349,1.592,1.551,.584,.573,slate,ROOF,4)
        victorian._rect_hip(m,7.336,7.788,.59,.581,.186,.171,PATINA if open_ else SHADE,ROOF,3)
        m.cyl(0.,7.777,.0,.097,.118,GILT if open_ else IRON,METAL,9)
        m.cyl(0.,7.879,.0,.067,.337,FERRO,METAL,7,.02)
    elif style==1:
        # West Cape. Salt-washed lime wall, dark hipped roof and a lookout
        # over the open water where the road vanishes along the cliffs.
        m.box(0,3.738,0,6.427,.166,4.146,trim,PLASTER)
        victorian._rect_hip(m,3.826,5.163,6.631,4.391,4.219,2.14,slate,SLATES,15)
        m.box(0,5.139,0,4.258,.168,2.188,'514433',TIMBER)
        for i in range(17):
            m.box(-2.04+.255*i,5.248,0,.247,.059,2.17,tint('825f40',1+.131*sin(i*4.239)),TIMBER)
        for s in (-1,1):
            handrail(m,(-2.073,5.281,s*.992),(2.073,5.281,s*.992),.546,.697,FIR,True)
            handrail(m,(s*2.074,5.281,-.996),(s*2.074,5.281,.997),.546,.709,FIR,True,skip=1)
        m.box(.881,5.681,-.212,1.186,.839,1.096,FERRO,TIMBER)
        sash(m,.892,5.585,.33,.918,.36,open_,trim,False,4)
        with m.at(.872,6.038,-.212):
            victorian._rect_hip(m,.0,.487,1.529,1.466,.649,.368,slate,ROOF,7)
            m.box(0,.45,0,.686,.126,.397,PATINA,METAL)
        if open_:
            crossbeacon(m,-1.431,5.278,-.418,.911,2.916,FERRO,True,-.342)
            post._flag(m,-1.453,7.811,-.414,1.047)
        else:m.beam((-1.437,5.281,-.418),(.03,6.119,.593),.084,FIR,TIMBER)
    else:
        # East Cape toll house. The portico has an inset clock and fanlight.
        for s in (-1,1):
            m.box(0,3.658,s*1.936,6.299,.139,.211,trim,PLASTER)
            victorian._frieze(m,0,3.754,s*1.947,6.271,.262,.227)
        m.box(0,3.852,0,6.397,.104,4.107,trim,STONE)
        victorian._rect_hip(m,3.921,5.462,6.514,4.167,4.891,1.487,slate,SLATES,14)
        m.box(0,5.447,0,4.926,.159,1.524,'3b4540',TIMBER)
        with m.at(0,0,1.594):
            m.box(0,4.388,0,2.093,1.688,1.153,'79402f',MASONRY)
            m.box(0,5.183,0,2.289,.124,1.273,trim,PLASTER)
            with m.at(rot=pi/2):valley._gable(m,1.276,2.174,5.23,.998,'844232',slate,SLATES,.104,trim)
            for s in (-1,1):
                m.beam((s*1.123,5.278,.703),(0,6.275,.703),.119,trim,PLASTER)
                m.box(s*.923,4.388,.628,.182,1.484,.167,trim,PLASTER)
            if open_:valley._railclock(m,0,4.413,.644,.563)
            else:
                dock._disk(m,0,4.413,.537,.563,.092,'43372e',TIMBER,18)
                for j in range(4):
                    m.box(0,4.041+j*.247,.674,1.123-.042*abs(j-1),.178,.126,'715239',TIMBER)
            post._wreath(m,.0,5.537,.675,.189)
        for u in (-1.963,1.963):victorian._loft(m,u,4.06,1.724,'7b4734')
    for x in (-2.537,2.537):
        h=1.643 if style==0 else 1.861
        victorian._stack(m,x,4.288,-.496,h,.441,.546,'864330' if open_ else '704534',2)

def postoffice(m,style,open_):
    country=('865537','af9d78','80432f')[style]
    body=country if open_ else tint(country,.682)
    upper=('744931','c4b48e','8f4d36')[style] if open_ else ('67513c','887a62','6d4838')[style]
    trim=LIME if open_ else '89735e'
    wood=('4c372a','415845','334347')[style] if open_ else '554434'
    main_mat=PLASTER if style==1 else MASONRY
    m.box(0,.228,0,6.328,.472,4.057,'695943',STONE)
    m.box(0,1.15,0,6.021,1.771,3.781,body,main_mat)
    if style==0:siding(m,0,2.,0,5.957,3.728,1.712,upper,15)
    else:m.box(0,2.833,0,6.021,1.804,3.781,upper,main_mat)
    for x in (-2.947,2.947):
        with m.at(rot=pi*.5 if x>0 else -pi*.5):
            for u in (-.673,.673):
                sash(m,u,.678,3.016,.628,.796,open_,trim,style==1)
                sash(m,u,2.388,3.016,.6,.943,open_ and u>0,trim,style==1)
            m.box(0,1.965,3.057,3.927,.162,.184,wood if not style else trim,PLASTER)
        for z in (-1.862,1.862):
            if style==0:
                m.box(x,2.819,z,.199,1.741,.212,wood,TIMBER)
                m.box(x,1.216,z,.22,1.51,.194,trim,STONE)
            else:
                for i in range(11):
                    m.box(x, .641+.278*i,z,.384 if i%2 else .291,.24,.274 if i%2 else .38,trim,STONE)
    for side in (0.,pi):
        with m.at(rot=side):
            for j in (-2,-1,0,1,2):
                x=j*1.15
                if not j and not side:
                    freight_door(m,0,.24,1.93,.832,1.443,wood)
                    m.box(0,.047,2.326,1.567,.114,.833,'746450',STONE)
                    m.box(0,.137,2.169,1.37,.106,.681,ASH,STONE)
                    m.box(0,.219,2.089,1.197,.082,.494,SAND,STONE)
                else:post._window(m,x,.626,1.882,.576,.783,style==2,open_ and j!=2,not open_ and j!=1)
                if style==2:
                    post._window(m,x,2.292,1.886,.629,.743,True,open_,False)
                else:sash(m,x,2.24,1.898,.537,.918,open_ and j!=1,trim,True)
            m.box(0,1.965,1.917,6.203,.133,.232,trim if style else wood,PLASTER if style else TIMBER)
            if style==0:
                for x in (-2.878,-1.732,-.571,.571,1.732,2.878):
                    m.box(x,2.823,1.909,.084,1.641,.12,wood,TIMBER)
                    m.box(x,2.04,1.962,.142,.109,.223,'735335',TIMBER)
                    m.beam((x,1.711,1.881),(x,1.966,2.112),.081,FIR,TIMBER)
                    m.cyl(x,2.117,2.116,.023,.139,GILT,METAL,6)
                m.box(0,3.531,1.937,5.943,.135,.174,wood,TIMBER)
            if side:continue
            if not open_:
                m.beam((-.538,.554,2.039),(.54,1.436,2.061),.136,'705138',TIMBER)
                m.beam((-.533,1.237,2.082),(.598,.774,2.076),.083,'87684e',TIMBER)
                continue
            # Passenger shelter over a row of decorative iron columns.
            a=2.692 if style==1 else (1.634 if style==2 else 2.173)
            for x in (-a,a):
                valley._pole(m,x,2.733,.0,1.728,wood)
                for s in (-1,1):m.beam((x,1.216,2.748),(x+s*.367,1.697,2.748),.039,wood,METAL)
            m.prism((0,1.853,2.418),(a+.289,0,0),(0,.067,0),(0,-.117,.527),'3e5755',ROOF)
            m.box(0,1.666,2.957,2*a+.67,.137,.091,wood,TIMBER)
            m.box(0,1.745,2.976,2*a+.71,.033,.134,SILL,TIMBER)
            for j in range(round(a*8)):
                x=-a-.166+.255*j
                m.beam((x,1.996,1.922),(x,1.769,2.959),.027,'638172',METAL)
            if style==0:
                m.box(0,2.,2.346,2*a+.4,.084,.855,'61482e',TIMBER)
                handrail(m,(-a-.08,2.062,2.703),(a+.084,2.062,2.703),.492,.329,wood,True)
                for sign in (-1,1):handrail(m,((a+.074)*sign,2.028,1.926),((a+.087)*sign,2.043,2.688),.51,.397,wood,True)
            panel(m,.0,1.652,3.023,1.193,.227,wood,ENAMEL)
            for s in (-1,1):
                panel(m,.368*s,1.664,3.025,.351,.029,GILT,BRASSWORK)
                rail._lamp(m,.634*s,1.197,2.173,.571,True)
                m.beam((.631*s,1.224,1.893),(.632*s,1.237,2.182),.041,FERRO,IRONWORK)
            post._wreath(m,0,1.66,3.05,.118,5)
    inn_roof(m,style,open_)


def stable(m,style,active):
    """Side wings vary with the trade, from hayloft to packet office."""
    mat=(TIMBER,PLASTER,MASONRY)[style]
    coat=('71503a','bca781','803e2e')[style] if active else ('634a36','8e795c','6a4030')[style]
    roof=('514438','475352','485555')[style] if active else '4a3d34'
    trim=LIME if active else '958370'
    w,h,d=3.471,2.493,3.401
    m.box(0,.233,0,w+.22,.446,d+.29,'6e5846',STONE)
    if style:m.box(0,1.317,0,w,2.385,d,coat,mat)
    else:siding(m,0,.273,0,w-.074,d-.066,2.191,coat,16)
    for face in (0.,pi):
        with m.at(rot=face):
            if not style:
                freight_door(m,0,.089,1.701,1.993,1.986,'5b4030')
                for x in (-1.366,1.366):
                    m.box(x,1.33,1.735,.376,2.337,.162,FIR,TIMBER)
                    m.box(x,1.326,1.857,.45,.17,.27,trim,STONE)
            elif style==1:
                sash(m,-.841,.62,1.717,.774,.891,active,trim,True)
                freight_door(m,.697,.182,1.717,.793,1.379,'445347')
            else:
                with m.at(0,.188,1.737):
                    post._arch_stones(m,0,1.091,0,.929,.147,.193,11,trim)
                    dock._disk(m,0,1.096,-.082,.92,.116,'432f20',TIMBER,20)
                    freight_door(m,0,.0,.043,1.779,1.077,'424e4b')
                    for j in range(8):
                        a=j*pi/7
                        m.beam((0,1.11,.096),(.909*cos(a),1.105+.846*sin(a),.096),.036,trim,METAL)
                for side in (-1,1):
                    m.box(side*1.447,1.331,1.759,.195,2.331,.244,'774432',MASONRY)
                    m.box(side*1.437,1.281,1.776,.323,.144,.294,trim,STONE)
            m.box(0,2.484,1.738,w+.224,.157,.191,FIR if not style else trim,mat)
    with m.at(rot=pi*.5):
        for x in (-.737,.737):sash(m,x,.813,1.749,.708,.794,active,trim)
        valley._gable(m,d+.041,w+.046,h,1.316,coat,roof,SHINGLE if not style else SLATES,.172,trim,mat)
    if style==0:
        post._timber_gable(m,0,h,1.719,w,1.316,True)
        m.box(0,2.877,1.852,.857,.739,.133,'41352a',TIMBER)
        m.box(0,2.917,2.041,.093,.133,1.117,FIR,TIMBER)
        dock._disk(m,0.,2.846,2.437,.096,.107,GILT,BRASSWORK,9)
        m.cyl(0,2.161,2.527,.011,.682,'433325',TIMBER,5)
    elif style==1:victorian._porthole(m,0,3.021,1.794,.237,active)
    else:
        for s in (-1,1):m.beam((s*1.883,h-.053,1.984),(.0,h+1.433,1.984),.14,trim,STONE)
        post._wreath(m,0.,h+.444,1.847,.29)
    if not active:
        m.beam((-1.311,.48,1.994),(1.296,1.389,1.967),.133,FIR,TIMBER)
        m.beam((-.789,1.73,1.979),(.836,.521,1.996),.111,'836247',TIMBER)

def inn(p,x,y,z,rot=0.,size=1.,apron=1.67):
    style={'I':0,'L':1,'M':2}[p.id]
    w,d,h=10.737,7.436,(8.339,8.947,6.84)[style]
    p.flat(x,y,z,(w+.487)*size,(d+.377)*size,rot,apron,tag='station')
    coords=abs(cos(rot)),abs(sin(rot))
    p.marker('station',(x,y+.82*size*h,z),[size*(w*coords[0]+d*coords[1]),h*size,size*(w*coords[1]+d*coords[0])])
    for phase in ('old_station','done_station'):
        active=phase=='done_station'
        m=p.mesh(phase)
        with m.at(x,y,z,rot,size):
            if active:yardsurface(m,w,d,'887961',TARMAC)
            else:
                m.box(-.136,.013,-1.11,9.889,.168,4.523,'75634c',STONE)
                m.box(0,.014,1.072,10.412,.128,.327,SAND,STONE)
            with m.at(-1.689,.097,-1.091):postoffice(m,style,active)
            with m.at(3.321,.094,-.804):stable(m,style,active)
            if active:
                post._flag(m,4.587,.109,2.722,3.894)
                post._barrel(m,2.414,.088,1.474,.97)
                post._barrel(m,2.907,.092,1.632,.816)
                rail._lamp(m,-4.634,.137,1.317,.841,True)
                post._case(m,-4.641,.094,2.079,.241,.883,True)
                post._case(m,-4.231,.093,2.701,-.096,.71)
            else:
                m.beam((1.494,.086,1.214),(1.547,2.126,.773),.136,FIR,TIMBER)
                m.box(-.172,.864,-.969,.426,1.716,4.159,'665444',TIMBER)
    lot=p.mesh('lot_station')
    with lot.at(x,y,z,rot,size):
        strewn(lot,3.776,.057,2.431,481,.879,18,'714433')
        for j in range(5):
            with lot.at(-4.28+.157*j,.018,1.773+.214*j,.16*j):
                lot.box(.0,.063,.0,1.214,.094,.161,'765035',TIMBER)
        handrail(lot,(-4.618,0.,3.114),(-1.812,.0,3.091),.582,1.231,FIR,True)
        lot.beam((-2.127,.59,3.087),(.13,.028,3.027),.083,'7a593a',TIMBER)
    f=p.pin('station',x,y,z,rot,size,'done_station')
    f.add('fr_post_coach',-.827,.113,2.799,0,.996)
    f.add('harbor_pillarbox',-2.836,.094,1.437,-.038,.867)
    f.add('harbor_cask',3.967,.092,1.446,0,.926)
    f.lamp(4.767,.093,3.381,.818)
    for s in (-1,1):
        f.glow(-1.699+s*.626,1.584,1.126,.757)
        f.smoke(-1.69+s*2.537,6.234 if style==0 else 6.436,-1.594,.312,.111)
    f.glow(-4.676,.823,1.408,.692)
    f.walk((4.941,.095,1.973),(2.699,.099,3.092))
    f.walk((-4.752,.088,-2.402),(-4.773,.085,.738))
    m=p.mesh('work_station')
    with m.at(x,y,z,rot,size):
        post._staging(m,-1.735,.08,1.714,0,5.787,4.866,4,3)
        post._staging(m,3.372,.077,1.837,0.,2.895,3.816,2,2)
        for j in range(6):m.box(2.547,.114+.089*j,2.971,2.651,.086,.43,'97633b',TIMBER)
        post._case(m,-.76,.014,3.148,.052,.873)
    g=p.pin('station',x,y,z,rot,size,'work_station')
    g.glow(-4.623,5.473,2.119,.641)
    g.lamp(4.902,.019,2.864,.769)
    g.walk((-3.996,.043,2.899),(-1.631,.043,3.061))
