"""Civil goods yards, the state grain depot annex and coal-fired workshops."""
from quarter_fittings import *


def _freight(m,w,d,ht,c,paint):
    """Bonded warehouse with an overhanging hoist house."""
    with m.at(rot=pi/2):
        gable(m,d,w,ht+.023,1.064,c,SLATE_BLUE,DEEP,.127)
        for side in EDGES:
            with m.at(rot=0 if side>0 else pi):
                vents(m,0,ht+.401,w/2+.069,.723,.304,4)
    with m.at(0,ht-.017,d/2+.078,size=.91):
        annex._cathead(m,0,0,0,paint)
    for s in EDGES:
        h._row_lights(m,1.416*s,(ht+.326,.956),(ht+.879,.254),1.111,4)


def _crossdock(m,w,d,ht,c,paint):
    """Twin gables and a small high-level jib on each forward truss."""
    for s in EDGES:
        with m.at(s*w*.25):
            gable(m,w*.497,d,ht+.054,.884,c,SLAG,paint,.079)
            for q in EDGES:
                with m.at(rot=pi if q<0 else 0):
                    vents(m,0,ht+.332,d/2+.058,.733,.266,4)
            annex._goods_jib(m,0,ht+.061,d/2+.053,.736)
    for j in (-1,0,1):
        x=j*w*.5
        m.box(x,ht+.222,0,.103,.576,d+.218,c,MASONRY)
        m.box(x,ht+.533,0,.161,.089,d+.313,STONECAP,PLASTER)


def _cart_shed(m,w,d,ht,c,paint):
    """High hipped store with ridge ventilation and a corrugated porch."""
    h._rect_hip(m,ht+.025,ht+.907,w+.271,d+.328,w-1.078,.711,SLAG_DARK,SLATES,8)
    with m.at(0,ht+.801,0,size=.801):
        annex._lantern(m,0,0,0,3.337,.916,paint)
    with m.at(z=d/2):
        for j in range(17):
            x=w*(j/17-.5)
            b=x+w/17
            p,q=(x,1.982,.018),(x,1.847,.762)
            m.face([p,(b,1.982,.018),(b,1.847,.762),q],
                   tint(LOW_GREEN,.918+.082*(j%3)),ROOF,Y)
            m.beam(p,q,.035,PEWTER,METAL)
        m.box(0,1.826,.762,w+.123,.073,.066,FERRO,IRONWORK)
        for x in (-2.283,-.777,.777,2.283):
            m.beam((x,1.42,.063),(x,1.827,.741),.049,paint,METAL)


def store(style):
    if style==3:return _bonded_house()
    m=Parcel('store_%d'%style)
    w,d,z=4.679,2.206,-.518
    c,paint,ht,roof=[
        ('8b4732',BOTTLE,2.943,_freight),
        ('895a3d',WINE,2.341,_crossdock),
        ('784532',BLUE,3.061,_cart_shed),
    ][style]
    with m.at(z=z):
        m.box(0,ht*.49,0,w-.133,ht*.98,d-.161,c,MASONRY,.63,False)
        cornice(m,w,d,ht,c,STONECAP)
        for s in EDGES:
            with m.at(w/2*s,0,0,s*pi/2):
                h._panel(m,0,ht/2,0,d,ht,c,MASONRY)
                for q in EDGES:
                    x=q*.497
                    h._sash(m,x,ht*.599,.019,.592,ht*.384,q==s,LIME,1,1,1)
                    vents(m,x,.522,.019,.546,.226,3)
                    m.box(q*(d/2-.067),ht/2,.032,.143,ht-.198,.108,tint(c,1.17),MASONRY)
                downspout(m,0,.093,.131,ht-.081)
        with m.at(z=-d/2,rot=pi):
            for i in range(2):
                rows(m,0,i*ht*.491,.022,w,ht*.508,4,c,False,bool(i))
            for x in (-1.918,-1.384):
                cask(m,x,.007,.214)
            crate(m,1.627,0,.213,.446,.385,.412,-.046)
        with m.at(z=d/2):
            h._panel(m,0,ht/2,0,w,ht,c,MASONRY)
            for j in (-1,0,1):
                x=w*j/3
                with m.at(x,.293,.021):
                    h._sliding_door(m,1.088,1.213,paint if j==0 else OAK)
                if style==1:vents(m,x,1.942,.006,.832,.296,3)
                else:h._sash(m,x,2.259,.009,.992,.666,j>0,LIME,2,1,1)
            for j in range(4):
                x=(j-1.5)*(w-.091)/3
                m.box(x,ht/2,.033,.141,ht,.118,tint(c,1.148),MASONRY)
                for u in (.291,1.651,ht-.191):
                    m.box(x,u,.053,.181,.126,.146,STONECAP,PLASTER)
            m.box(0,.135,.376,w+.098,.276,.721,ASPHALT,STONE)
            m.box(0,.257,.381,w+.141,.077,.789,OAK,TIMBER)
            for j in range(10):m.box((j-4.5)*.456,.203,.727,.087,.174,.123,FERRO,IRONWORK)
            if style==0:
                cargo(m,-1.838,.298,.481,0)
                cargo(m,1.91,.298,.444,1)
                trough(m,0,ht-.037,.133,w+.152)
            elif style==1:
                cask(m,-1.994,.298,.532,.162)
                cask(m,-1.669,.298,.493,.151)
                grain(m,1.617,.298,.463,style)
                shop_badge(m,-.758,1.494,.117,1,paint)
            else:
                handcart(m,-1.713,.298,.42,angle=.021,size=.851)
                cargo(m,1.877,.298,.413,1)
                trough(m,0,ht-.029,.121,w+.114)
            utility(m,.773,1.274,.038,size=.853)
        roof(m,w,d,ht,c,paint)
    return m


def _kiln(m,x,z,height,colour):
    """Tapered brick stack with iron bands, a corbelled head and soot-dark throat."""
    with m.at(x,0,z):
        m.box(0,.552,0,.616,1.201,.618,colour,MASONRY,.578)
        m.box(0,1.11,0,.703,.171,.712,STONECAP,STONE)
        m.cyl(0,1.166,0,.313,height-1.328,colour,MASONRY,14,.172,False,.72)
        for j in range(4):
            y=1.265+(height-1.675)*j/3
            radius=.324-(y-1.166)*.141/(height-1.328)
            m.cyl(0,y,0,radius,.061,FERRO,IRONWORK,14,caps=False)
        m.lathe(0,height,0,[(-.302,.172),(-.249,.212),(-.191,.229),(-.051,.227),(0,.253)],tint(colour,.71),MASONRY,14)
        m.cyl(0,height-.027,0,.253,.086,STONECAP,STONE,14,.241)
        m.cyl(0,height+.058,0,.166,.006,CAULK,METAL,14)
        m.flue(0,height+.077,0,.216,.637)


def _sawtooth(m,w,d,ht,c,paint):
    """North-light production floor. Each strip has a steep glazed pitch."""
    n=3
    for j in range(n):
        a=d*(j/n-.5)
        b=a+d/n
        v=b-.149
        peak=ht+.626
        half=w/2+.018
        for s in EDGES:
            m.face([(s*half,ht,a),(s*half,ht,b),(s*half,peak,v)],c,MASONRY,(s,0,0))
            m.beam((s*half,ht,a),(s*half,peak,v),.055,PEWTER,METAL)
            m.beam((s*half,ht,b),(s*half,peak,v),.048,DEEP,METAL)
        m.face([(-half,ht,a),(half,ht,a),(half,peak,v),(-half,peak,v)],SLAG,SLATES,Y,(.581,.581,1.,1.))
        h._row_lights(m,0,(ht,b),(peak,v),w+.025,12)
        m.box(0,peak+.009,v,w+.16,.065,.101,paint,METAL)
        m.box(0,ht+.035,a,w+.114,.068,.088,paint,METAL)


def _longroof(m,w,d,ht,c,paint):
    with m.at(rot=pi/2):
        gable(m,d,w,ht+.012,.992,c,SLATE_BLUE,paint,.093)
        for s in EDGES:vents(m,0,ht+.327,s*(w/2+.046),.874,.417,4)
    for s in EDGES:
        with m.at(rot=pi if s<0 else 0):
            h._row_lights(m,0,(ht+.208,d/2-.138),(ht+.819,.236),w-.701,11)
    m.box(0,ht+1.023,0,w-.841,.189,.467,FERRO,IRONWORK)
    m.box(0,ht+1.161,0,w-.611,.109,.621,SLATE_BLUE,ROOF)
    for s in EDGES:
        for j in range(3):m.box(0,ht+.972+j*.048,s*.23,w-.841,.024,.051,STEEL,METAL)


def _boathouse(m,w,d,ht,c,paint):
    for j in EDGES:
        with m.at(w*.25*j):
            gable(m,.497*w,d,ht+.027,.791,c,'424748',paint,.074)
            for s in EDGES:
                with m.at(rot=pi if s<0 else 0):
                    h._porthole(m,0,ht+.294,d*.5+.031,.169,False)
            m.cyl(0,ht+.748,-.246,.153,.372,IRON,IRONWORK,10)
            m.cyl(0,ht+1.107,-.246,.209,.1,paint,METAL,10,.079)
    m.box(0,ht+.073,0,.123,.211,d+.257,FERRO,IRONWORK)


def _drive_bay(m,ht,c,paint,style):
    """Open machine recess, load-bearing cast bracket and driven countershaft."""
    # The shaft ends in iron cheek blocks, not in the adjacent glazed sash.
    h._panel(m,0,ht/2,0,1.37,ht,c,MASONRY)
    m.box(0,.973,.024,.916,1.154,.051,SOOT,IRONWORK)
    for j in range(8):
        u=(j-3.5)*.108
        h._panel(m,u,.968,.054,.093,1.126,tint(paint,.276+.124*(j%2)),PAINTED)
    for s in EDGES:
        x=s*.482
        m.box(x,1.021,.082,.106,1.221,.169,'6e6355',STONE)
        m.box(x,1.506,.088,.131,.121,.192,STONECAP,PLASTER)
        m.box(s*.321,.921,.119,.067,1.039,.097,FERRO,METAL)
        m.box(s*.316,.6,.107,.123,.183,.152,LEAD,METAL)
        m.box(s*.373,1.098,.124,.057,.535,.091,BRONZE,METAL)
    m.box(0,.447,.104,1.103,.117,.233,ASPHALT,STONE)
    m.box(0,1.633,.071,1.171,.139,.204,STONECAP,PLASTER)
    m.box(0,.61,.124,.704,.122,.169,FERRO,METAL)
    m.box(0,.874,.143,.256,.407,.146,paint,PAINTED)
    m.box(0,1.435,.122,.663,.127,.126,FERRO,METAL)
    for u in (-.219,.219):m.box(u,1.483,.171,.102,.197,.109,LEAD,METAL)
    m.rod((0,1.051,.112),(0,1.051,.383),.069,BRONZE,METAL,9)
    h._profile(m,0,1.051,.162,.132,.059,9,LEAD,METAL)
    m.rotor('qm_flywheel',0,1.051,.299,[2.416,1.846,2.124][style],size=.576)
    for s in EDGES:
        m.beam((s*.244,1.051,.305),(s*.087,1.473,.305),.038,UMBER,TIMBER,.021)
    m.rod((0,1.473,.108),(0,1.473,.364),.089,FERRO,IRONWORK,9)
    h._profile(m,0,1.473,.366,.058,.021,8,BRONZE,BRASSWORK)
    if ht>2.14:vents(m,0,1.835,.011,.911,.163,3)


def workshop(style):
    if style==3:return _engine_house()
    m=Parcel('workshop_%d'%style)
    c,paint,ht,roof=[
        ('89442f',DEEP,1.961,_sawtooth),
        ('80533c',LOW_GREEN,2.196,_longroof),
        ('854431',BLUE,2.047,_boathouse),
    ][style]
    w,d=3.963,2.339
    with m.at(-.317,0,-.44):
        m.box(0,.467*ht,0,w-.191,.921*ht,d-.251,c,MASONRY,.56,False)
        cornice(m,w,d,ht,c,STONECAP)
        for s in EDGES:
            with m.at(w/2*s,0,0,s*pi/2):
                rows(m,0,0,0,d,ht,2,c,True,s<0)
                if s<0:downspout(m,-.931,.079,.017,ht-.126)
        with m.at(z=-d/2,rot=pi):
            rows(m,0,0,0,w,ht,4,c,True)
            lean_shed(m,.267,.224,1.206,.358,.971,UMBER)
            crate(m,-1.33,.017,.236,.454,.37,.418,.039)
            cask(m,1.627,.018,.196)
        with m.at(z=d/2):
            for s in EDGES:
                with m.at(s*1.297):
                    if s<0:_drive_bay(m,ht,c,paint,style)
                    else:h._opening(m,1.37,ht,.403,.422,ht-.719,c,True,False,STONECAP,.071,7)
            h._panel(m,0,ht*.5,.001,1.233,ht,c,MASONRY)
            with m.at(y=.074,z=.013):h._sliding_door(m,.912,1.162,paint)
            vents(m,0,1.621,.011,.924,.231,4)
            m.box(0,.046,.16,1.197,.119,.61,ASPHALT,STONE)
            utility(m,-.629,1.372,.031,size=.841)
            for j in range(4):
                x=w*(j/3-.5)
                m.box(x,.487*ht,.041,.127,ht,.138,tint(c,1.1),MASONRY)
            for i in range(3):
                for j in range(3-i):
                    p=(.853,.128+.163*i,.255+j*.192+i*.093)
                    q=add(p,(.719+.047*(j%2),0,0))
                    m.rod(p,q,.089,'53483e',IRONWORK,8)
                    m.rod(q,add(q,(.008,0,0)),.064,CAULK,METAL,8)
            if style==0:
                crate(m,-1.411,.004,.319,.426,.428,.408,.126)
                cask(m,-1.853,.014,.401,.166)
            elif style==1:
                handcart(m,-1.41,.016,.346,.041,.688)
                trough(m,0,ht-.039,.117,w+.163)
                sloped_panel(m,0,1.632,.081,1.361,.159,.642,UMBER)
            else:
                crate(m,-1.271,.014,.271,.597,.417,.496,.061)
                crate(m,-1.335,.511,.224,.414,.338,.219,-.061)
                m.box(0,1.792,.289,w+.158,.099,.614,LOW_GREEN,ROOF)
                brackets(m,0,1.736,.147,w-.159,5)
        roof(m,w,d,ht,c,paint)
    _kiln(m,2.121,-1.212,4.12+.21*style,c)
    # Upright receiver with cast supports, a relief pipe and inspection hatches.
    with m.at(2.102,0,-.079):
        for s in EDGES:
            m.box(s*.219,.236,0,.146,.516,.406,FERRO,IRONWORK)
            m.box(s*.219,.071,0,.253,.139,.517,STONECAP,STONE)
        m.lathe(0,0,0,[(.248,.129),(.303,.251),(.453,.341),(1.703,.341),
                       (1.851,.281),(1.937,.142),(1.968,.019)],paint,ALLOY,14)
        for y in (.447,1.103,1.701):
            m.cyl(0,y,0,.356,.062,FERRO,IRONWORK,14,caps=False)
        h._pipe(m,[(0,1.933,0),(0,2.257,0),(-.65,2.257,0),(-.65,1.82,0)],.055,BRONZE,METAL,8,1.31,True)
        h._pipe(m,[(0,.74,.238),(0,.74,.497),(-.679,.74,.497)],.047,LARCH,METAL)
        with m.at(0,1.354,.314,size=.8):gauge(m,0,0,0)
        handwheel(m,0,.742,.638,.146)
    if style==1:
        # The boiler of the double-bay works stands to the left of the gate.
        for i in range(0,len(m.p),3):
            m.p[i]*=-1.
            m.n[i]*=-1.
        for j in range(0,len(m.idx),3):m.idx[j+1],m.idx[j+2]=m.idx[j+2],m.idx[j+1]
        for anchor in m.smoke+m.lamps:anchor[0]*=-1.
        for rotor in m.gear:
            rotor[1]*=-1.
            rotor[6]*=-1.
    return m


def wing():
    """River reserve. Rendered malt tower, sack chutes and a state seal."""
    m=Parcel('wing_0')
    c='9f8967'
    w,d,ht=4.651,2.246,2.863
    with m.at(z=-.478):
        m.box(0,ht*.5,0,w,ht,d,c,PLASTER,.63,False)
        cornice(m,w,d,ht,c,PALE)
        for s in EDGES:
            with m.at(w/2*s,0,0,s*pi/2):
                for i in EDGES:
                    vents(m,i*.501,1.984,.013,.615,.488,6)
                    h._sash(m,i*.501,.966,.009,.491,.678,i>0,STONECAP,1,1)
                    m.box(i*.96,ht/2,.039,.181,ht,.201,CHERRY,MASONRY)
            with m.at(z=s*d/2,rot=pi if s<0 else 0):
                for side in EDGES:
                    x=side*1.509
                    vents(m,x,2.085,.012,.961,.464,5)
                    h._sash(m,x,1.082,.019,.915,.847,side>0,STONECAP,2,1)
                for j in range(4):
                    m.box((j-1.5)*1.476,ht/2,.053,.192,ht,.179,CHERRY,MASONRY)
                with m.at(y=.237,z=.009):h._sliding_door(m,1.013,1.329,DEEP)
                m.box(0,.117,.272,1.342,.232,.569,STONECAP,STONE)
                utility(m,.752,1.567,.096,size=.871)
        h._rect_hip(m,ht,ht+.963,w+.294,d+.314,w-1.54,.343,SLATE_BLUE,SLATES,7)
        m.box(0,ht+.963,0,w-1.479,.114,.406,DEEP,METAL)
        m.box(0,ht+.891,.098,1.336,2.368,1.842,c,PLASTER)
        with m.at(z=.098):
            gable(m,1.375,1.952,ht+2.021,.632,CHERRY,DEEP,PEWTER,.092)
            for s in EDGES:
                with m.at(rot=s*pi/2):
                    vents(m,0,ht+1.514,.703,1.156,.563,6)
                with m.at(rot=pi if s<0 else 0):
                    with m.at(y=ht+.372,z=.937,size=.782):
                        h._sliding_door(m,1.072,1.392,LOW_GREEN)
                    annex._goods_jib(m,0,ht+1.811,1.061,.747 if s>0 else .562)
                    h._porthole(m,0,ht+2.202,1.011,.168,False)
                    m.box(0,ht+.266,.903,1.531,.142,.342,STONECAP,STONE)
            h._pinnacle(m,0,ht+2.651,.983,.668)
        for side in EDGES:
            with m.at(rot=pi if side<0 else 0):
                trough(m,0,ht-.018,d/2+.124,w+.192)
                hopper(m,2.266,d/2+.146,.018,ht-.019,-1)
        grain(m,-1.413,.01,1.542,3)
        grain(m,-1.511,.01,-1.426,5)
        cargo(m,1.929,.013,1.563,1)
        cask(m,1.462,.012,-1.388,.173)
        # Anchor medallion in relief, above the receiving doors.
        for a in (0,pi):
            with m.at(rot=a):
                h._profile(m,0,2.237,d/2+.009,.303,.062,14,STONECAP,PLASTER)
                h._profile(m,0,2.237,d/2+.071,.237,.035,14,DEEP,ENAMEL)
                for s in EDGES:
                    for j in range(3):
                        h._stroke(m,(0,2.121+j*.073),(.125*s,2.205+j*.069),d/2+.109,.029,BRASS,BRASSWORK)
                m.box(0,2.224,d/2+.107,.021,.339,.022,BRASS,BRASSWORK)
    return m


def _bonded_house():
    """Warehouse with a projecting gantry, staggered ridges and loft shutters."""
    m=Parcel('store_3')
    c='8f553d'
    for side in EDGES:
        w,d,y=(2.466,2.286,3.471) if side<0 else (1.957,2.149,2.315)
        x=-1.077 if side<0 else 1.297
        z=-.521 if side<0 else -.612
        with m.at(x,0,z):
            m.box(0,y*.5,0,w,y,d,c,MASONRY,.517,False)
            cornice(m,w,d,y,c)
            if side<0:
                gable(m,w,d,y+.026,1.072,c,PLUMBAGO,DEEP,.092)
                with m.at(z=d/2):
                    with m.at(y=.223,z=.014):h._sliding_door(m,1.247,1.319,UMBER)
                    with m.at(y=1.931,z=.011):h._sliding_door(m,1.068,1.131,LOW_GREEN)
                    h._porthole(m,0,y+.373,.056,.196,False)
                    for q in EDGES:
                        m.box(q*.922,y/2,.018,.163,y,.154,CHERRY,MASONRY)
                        vents(m,q*.821,2.582,.087,.211,.456)
                    m.box(0,.123,.326,w,.257,.658,ASPHALT,STONE)
                    m.box(0,1.888,.151,1.559,.117,.354,LARCH,TIMBER)
                    brackets(m,0,1.851,.039,1.134,3)
                    annex._goods_jib(m,0,3.616,.115,.912)
                    utility(m,-.871,1.419,.088,size=.866)
                    cask(m,-.976,.256,.385,.159)
            else:
                with m.at(rot=pi/2):gable(m,d,w,y+.039,.803,c,SLAG,PEWTER,.088)
                with m.at(z=d/2):
                    with m.at(y=.118,z=.023):h._sliding_door(m,1.307,1.294,BLUE)
                    h._sash(m,0,1.811,.021,1.259,.317,True,STONECAP,4,1)
                    sloped_panel(m,0,1.782,.017,w+.19,.131,.739,LOW_GREEN)
                    grain(m,.374,.017,.564,5)
                    hopper(m,.879,.112,.017,y-.077,-1)
                    trough(m,0,y-.049,.136,w+.131)
            with m.at(w*side/2,0,0,side*pi/2):
                for j in EDGES:
                    h._sash(m,j*.524,y*.613,.013,.631,y*.38,j>0,STONECAP,1,1)
                    vents(m,j*.524,.518,.014,.452,.216,3)
            with m.at(z=-d/2,rot=pi):
                for s in EDGES:
                    h._sash(m,s*.442,.93,.019,.538,.976,s>0,LIME,1,1,1)
                    if side<0:h._sash(m,s*.483,2.454,.019,.598,1.108,True,LIME,1,1,1)
                hopper(m,.833,.103,.014,y-.119,-1)
                if side>0:crate(m,-.392,.007,.214,.411,.354,.302,-.111)
                else:lean_shed(m,.013,.191,1.477,.332,.751,UMBER)
    return m


def _engine_house():
    """Brick joinery, belt wheels and the lean-to enclosing its timber yard."""
    m=Parcel('workshop_3')
    c='895038'
    w,d,y=3.496,2.267,2.539
    with m.at(.474,0,-.464):
        m.box(0,y/2,0,w,y,d,c,MASONRY,.597,False)
        cornice(m,w,d,y,c)
        with m.at(rot=pi*.5):
            gable(m,d,w,y+.037,1.162,c,SLAG_DARK,LOW_GREEN,.112)
        h._row_lights(m,0,(y+.313,.969),(y+.991,.257),w-.568,9)
        for s in EDGES:
            with m.at(s*w/2,0,0,s*pi/2):
                h._porthole(m,0,y+.477,.014,.234,False)
                for j in EDGES:
                    h._sash(m,.52*j,1.237,.011,.67,1.218,s>0,STONECAP,1,1,1)
                    m.box(j*1.031,1.169,.011,.139,2.237,.17,CHERRY,MASONRY)
            with m.at(z=-d/2,rot=pi):
                h._sash(m,.915*s,1.346,.019,1.086,1.332,s>0,STONECAP,2,1,1)
        with m.at(z=-d/2,rot=pi):
            lean_shed(m,.31,.208,1.177,.351,.694,UMBER)
            cask(m,-1.054,.022,.198,.151)
            hopper(m,1.598,.157,.021,y-.118,-1)
        with m.at(z=d/2):
            with m.at(.675,.057,.012):h._sliding_door(m,1.327,1.415,UMBER)
            h._sash(m,.681,1.939,.013,1.356,.498,True,LIME,3,1)
            h._sash(m,-.763,1.645,.019,1.092,1.167,True,STONECAP,2,1,1)
            vents(m,-.761,.475,.023,1.181,.261,4)
            m.box(-.14,1.17,.067,.117,2.269,.146,CHERRY,MASONRY)
            trough(m,0,y-.023,.134,w+.21)
            hopper(m,1.653,.139,.017,y-.023,-1)
            utility(m,-.141,1.496,.108,size=.874)
            for n in range(3):
                for j in range(3):
                    m.box(-.833,.07+n*.094,.266+j*.123,1.118+.073*n,.092,.119,
                          tint(LARCH,.73+.102*((n+j)%4)),TIMBER)
    _kiln(m,-1.989,-1.11,4.852,'7a3d2d')
    # The large diameter of the flywheel must be legible in an aerial view.
    with m.at(-1.892,0,.49):
        m.box(0,.126,0,.973,.27,.661,'70645b',STONE)
        m.box(0,.451,-.042,.759,.5,.529,FERRO,IRONWORK)
        m.rod((0,.716,-.331),(0,.716,.438),.069,BRONZE,ALLOY,10)
        m.rotor('qm_flywheel',0,.714,.365,1.947)
        m.box(0,1.427,0,1.087,.089,.961,LOW_GREEN,METAL)
        for s in EDGES:
            m.box(s*.479,.746,-.373,.069,1.407,.074,DEEP,METAL)
            m.beam((s*.479,1.002,-.359),(s*.479,1.395,.314),.053,FERRO,METAL)
        h._pipe(m,[(0,.993,-.17),(0,.993,-.764),(0,1.347,-.764),(0,1.347,-1.319)],.074,BRONZE,METAL,9,1.481,True)
    return m


def flywheel():
    m=Parcel('flywheel')
    wheel(m,0,0,0,.434,8,WINE,FERRO)
    return m
