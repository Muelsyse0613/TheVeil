"""State stores on the low strand. The mill, depot and market farm can each
be built without any other visual project. All moving parts pivot on a shaft
in their workshop so stopped industry can park the same mechanisms in place.
"""
from elm_base import *
import valley, colliery

def wharf(p,g,x,edge,half,bottom=3.018):
    """Piled pier to the navigable edge. The finger quays leave a full beam
    of clearance between the coal lighter and a passing paddle packet.
    """
    rng=random.Random(616+round(edge*10))
    span=edge-bottom
    with p.plot(g) as m:
        # Timber piles, interlocked braces, fenders above and below tidal line.
        for s in [-1,1]:
            u=x+s*half
            for j in range(6):
                z=bottom+span*j/5
                m.cyl(u,-1.916,z,.143,2.286,'4c3829',TIMBER,10,.122)
                m.cyl(u,.192,z,.141,.085,'483f35',IRONWORK,10)
                m.cyl(u,.366,z,.129,.036,'987655',TIMBER,10)
                if j:
                    m.beam((u,-.113,z),(u,-1.067,z-span/5),.126,'694530',TIMBER)
                    m.beam((u,-1.082,z),(u,-.122,z-span/5),.092,'634731',TIMBER)
            for y in [-.156,-.528]:
                m.box(u,y,(edge+bottom)/2,.204,.186,span+.191,'534131',TIMBER)
            m.box(u,.031,(edge+bottom)/2,.26,.186,span+.168,'937657',TIMBER)
            fence(m,(u,.124,bottom+.29),(u,.124,edge-2.341),4,.53,False)
        for j in range(5):
            u=x+(j-2)*half/2
            m.box(u,-.14,(edge+bottom)/2,.146,.22,span+.144,'573927',TIMBER)
            if j in [1,2,3]:
                m.cyl(u,-1.388,edge,.173,1.706,'514331',TIMBER,8)
                m.cyl(u,.193,edge,.18,.081,FERRO,IRONWORK,8)
            if j!=4:
                m.beam((u,-.082,edge),(u+half/2,-1.26,edge),.127,'62442d',TIMBER)
        for j in range(3):
            m.box(x,-.127-.237*j,edge+.044,2*half+.222,.167,.152,'5b422f',TIMBER)
        n=round(span/.183)
        for i in range(n):
            m.box(x,.036,bottom+(i+.5)*span/n,2*half-.167,.126,span/n-.009,
                  tint('926c46',rng.uniform(.829,1.184)),TIMBER,bottom=False)
        for s in [-1,1]:
            for i in range(2):
                u=x+(half-.352)*s
                v=edge-.37-1.331*i
                p.at(g,'harbor_bollard',u,.109,v,.086*s,.945)
            p.lamp_at(g,x+(half-.149)*s,.097,bottom+.189,.878)
        dock._coil(m,x+half-.89,.127,edge-.821,.217)
    owner=g.split('_')[1]
    p.touch_area(g,owner,(x,.489,(bottom+edge)*.5),(2*half,2.55,span+.063))
    if g=='done_bunker':
        p.touch_area(g,owner,(.328,SEA+.416,10.614),(4.13,.954,1.876))
        p.touch_area(g,owner,(-1.108,2.802,8.19),(2.19,3.211,2.326))
    passage=x+.735 if g=='done_bunker' else x
    p.walk(g,(passage,.134,bottom+.047),(passage,.134,edge-.718))

def barley(m):
    """Bronze sheaf set on a stone medallion."""
    h._profile(m,0,0,0,.597,.076,22,'5b5045',METAL)
    h._profile(m,0,0,.081,.562,.022,22,'293e43',PAINTED)
    h._hoop(m,0,0,.119,.557,.028,'d6ac64',BRASSWORK,32)
    for side in [-1,0,1]:
        def point(y,t):
            return side*(y*.4+.097)+t,y,.143+.021*side
        m.beam(point(-.372,0),point(.264,0),.027,BRASS,BRASSWORK)
        for i in range(4):
            for s in [-1,1]:
                y=.103*i-.059
                m.rod(point(y,0),point(y+.098,.063*s),.039,GILT,BRASSWORK,5,.021)
        m.rod(point(.286,0),point(.418,0),.046,GILT,BRASSWORK,5,.009)
    m.box(0,-.162,.193,.297,.067,.054,'e2c284',BRASSWORK)

def bin_kit(p):
    m=p.new('bay_silo')
    m.cyl(0,.023,0,1.017,.729,'786454',STONE,22,.961)
    m.cyl(0,.708,0,.969,.162,'ab9477',STONE,22)
    m.cyl(0,.826,0,.89,3.713,'b29b70',PLASTER,22)
    for j in range(22):
        a=TAU*j/22
        with m.at(rot=a):
            x=.895
            m.box(0,2.625,x,.047,3.612,.041,'786748',TIMBER)
            if j%3==0:
                m.box(0,.461,x+.091,.151,.496,.087,'685548',STONE)
                for i in range(4):
                    m.box(0,.348+i*.069,x+.148,.133,.039,.032,FERRO,IRONWORK)
    for j in range(7):
        y=.856+j*.602
        m.cyl(0,y,0,.934,.042 if j not in [0,6] else .1,'525047',IRONWORK,22)
        if j%2==0:m.cyl(0,y+.082,0,.922,.034,'6e634d',IRONWORK,22)
    m.cyl(0,4.528,0,.984,.131,LIME,STONE,22)
    m.cyl(0,4.641,0,1.047,.088,FERRO,IRONWORK,22)
    m.cyl(0,4.728,0,1.028,.578,'5e7266',ROOF,22,.294)
    for j in range(11):
        a=TAU*j/11
        m.beam((cos(a)*1.013,4.73,sin(a)*1.013),(.29*cos(a),5.316,.29*sin(a)),.037,OXIDE,ROOF)
    m.cyl(0,5.271,0,.364,.223,'495852',METAL,12)
    m.cyl(0,5.495,0,.384,.091,'947b4e',BRASSWORK,12,.279)

def grain_house(p):
    bin_kit(p)
    m=p.new('bay_elevator')
    w,d=2.361,3.941
    m.box(0,.243,0,w+.113,.471,d+.152,'7d7061',STONE,bottom=False)
    m.box(0,3.102,0,w,5.712,d,'894e37',MASONRY,.674,False)
    m.box(0,5.871,0,w+.167,.184,d+.212,LIME,PLASTER)
    m.box(0,6.582,0,w+.273,1.296,d+.343,'965437',MASONRY)
    m.box(0,7.193,0,w+.364,.165,d+.398,IVORY,PLASTER)
    with m.at(rot=pi/2):
        valley._gable(m,d+.281,w+.376,7.226,.728,'914f39','364f53',frame=LIME)
    for j in range(4):
        with m.at(rot=pi*.5*j):
            width,depth=(w,d) if j%2==0 else (d,w)
            z=depth/2
            for s in [-1,1]:
                x=(width*.5-.089)*s
                m.box(x,3.284,z,.197,5.178,.163,'773a29',MASONRY)
                for k in range(4):
                    y=.63+k*1.618
                    m.box(x,y,z+.031,.246,.126,.213,'bca177',STONE)
                m.box(x,6.614,z+.131,.226,1.034,.19,'7f3925',MASONRY)
            n=2 if j%2==0 else 3
            for k in range(n):
                x=(k+.5-n/2)*(width-.231)/n
                h._sash(m,x,6.561,z+(.168 if j%2==0 else .136),.723,.743,(k+j)%2==0,LIME,2,1)
            if j%2==0:
                m.box(0,2.731,z+.021,2.185,.146,.174,TRIM,PLASTER)
                with m.at(0,.142,z+.032):
                    h._sliding_door(m,1.731,2.369,'5d432e')
                with m.at(0,3.888,z+.054):barley(m)
                for k in range(3):
                    x=(k-1)*.512
                    m.box(x,5.206,z+.029,.319,.521,.123,'392e26',TIMBER)
                    for t in range(4):
                        m.box(x,5.068+.098*t,z+.097,.323,.033,.062,OAK,TIMBER)
                awning(m,0,2.712,z+.147,2.122,.834,'73653c',.24)
            else:
                for k in [-1,1]:
                    h._sash(m,1.162*k,3.943,z,.738,1.044,j==1,LIME,1,1)
            h._frieze(m,0,5.709,z+.065,width-.172,.234,.097)
            if j%2==0:
                h._porthole(m,0,7.493,z+.162,.183,True)
                for s in [-1,1]:
                    for i in range(3):
                        m.box(s*(.516+i*.173),7.422,z+.176,.051,.196,.039,GILT,BRASSWORK)
    for i in range(2):
        x=(-1 if i==0 else 1)*1.572
        gutter(m,(x,7.186,-2.361),(x,7.186,2.351),.053)
        for s in [-1,1]:
            m.beam((x,7.23,2.258*s),(0,8.044,2.258*s),.119,LIME,STONE)
    # Roof ventilator extends over the central truss line.
    m.box(0,8.01,0,.68,.438,2.061,'564335',TIMBER)
    for i in range(7):
        for s in [-1,1]:
            m.box(.358*s,8.095,(i-3)*.26,.036,.189,.197,'222e2e',IRONWORK)
    h._rect_hip(m,8.197,8.421,.928,2.25,.282,1.934,OXIDE,ROOF)
    m.box(0,8.414,0,.267,.073,2.003,GILT,BRASSWORK)

def grain(p):
    grain_house(p)
    g='done_granary'
    p.at(g,'bay_elevator',-1.922,.113,-.807)
    for i in range(2):
        for j in range(2):
            p.at(g,'bay_silo',.466+i*2.078,.097,-1.848+2.142*j,.237*i+.189*j)
    with p.plot(g) as m:
        apron(m,7.717,6.516,.091,'716456','897863')
        # An elevated gallery feeds four independently strapped grain bins.
        for z in [-1.843,.287]:
            m.box(1.128,5.809,z,4.242,.152,.707,'5c4a37',TIMBER)
            m.box(1.143,5.926,z,4.688,.242,.349,'695541',TIMBER)
            m.box(1.128,6.092,z,4.612,.064,.528,ZINC,ROOF)
            for s in [-1,1]:
                fence(m,(-.763,5.894,z+.371*s),(2.968,5.894,z+.371*s),5,.494,False)
            for x in [.467,2.544]:
                m.cyl(x,5.433,z,.229,.418,FERRO,METAL,8)
                m.box(x,6.031,z,.473,.313,.527,WOOD,TIMBER)
        x=-3.258
        for z in [-1.914,-1.489]:
            m.box(x,3.029,z,.044,5.897,.053,FERRO,IRONWORK)
        for j in range(31):m.box(x, .256+j*.181,-1.696,.054,.038,.473,'695743',IRONWORK)
        for j in range(7):
            y=.889+j*.791
            m.box(x+.074,y,-1.691,.22,.055,.037,FERRO,IRONWORK)
        m.box(-1.864,.183,1.636,2.47,.214,.91,'815835',TIMBER)
        for i in [-1,1]:
            m.box(-1.914+1.078*i,.259,1.874,.111,.316,.167,FERRO,IRONWORK)
        # Short-gauge chain tramway, its turnout and track ties touch the pier.
        for i in range(23):
            z=2.448+i*.238
            m.box(-1.832,.134,z,1.044,.072,.128,'5e452e',TIMBER)
        for s in [-1,1]:m.box(-1.832+.329*s,.192,5.04,.057,.078,5.57,FERRO,METAL)
    wharf(p,g,-.879,8.291,2.367)
    for i in range(3):
        for j in range(3-i):
            p.at(g,'harbor_grain',.642+.883*j+.439*i,.121+.458*i,2.462,-.11+.071*(i+j),.877)
    for i in range(3):
        p.at(g,'harbor_crate',.343,.114,4.731+.683*i,.147*cos(i),1.029)
        p.at(g,'harbor_grain',.887,.111,6.127+.674*i,.017*i,.923)
    p.at(g,'harbor_dray',-1.863,.223,4.937,-pi/2,.867)
    p.at(g,'pass_derrick',.478,.108,7.618,-.45,.69)
    p.lamp_at(g,-3.409,.103,2.287,.856)
    p.glow(g,-1.821,2.131,1.825,2.14,.77)
    p.glow(g,-1.913,6.739,1.618,1.39,.57)
    p.walk(g,(-3.462,.109,-2.711),(-3.462,.109,2.118))
    p.walk(g,(-2.987,.119,2.949),(2.913,.119,2.949))


def hoist(m,x,start,end,low,high):
    """A sloping coaling stage on trestles, with trough and paired roller
    wheels at either end. Upper and lower runs use the same inclination.
    """
    rust='814535'
    def point(t,step=0.,side=0.):
        return x+side*.419,(1.-t)*low+t*high+step,(1.-t)*start+t*end
    n=round(abs(end-start)*1.47)
    for s in [-1,1]:
        for k in [-.375,.032,.492]:
            m.beam(point(0,k,s),point(1,k,s),.087 if k<.41 else .043,rust,IRONWORK)
        for i in range(n):
            a,b=i/n,(i+1)/n
            m.beam(point(a,-.381,s),point(a,.53,s),.067,FERRO,IRONWORK)
            m.beam(point(a,.038,s),point(b,-.387,s),.057,rust,IRONWORK)
            if s<0:m.beam(point(a,-.233,s),point(a,-.233,-s),.073,FERRO,IRONWORK)
        for t in [0.,1.]:
            m.beam(point(t,-.39,s),point(t,.526,s),.087,FERRO,IRONWORK)
        m.beam(point(0,-.071,s),point(1,-.071,s),.128,FERRO,IRONWORK,.147)
    m.beam(point(0.),point(1.),.749,'312e26',TIMBER,.091)
    m.beam(point(0.,-.275),point(1.,-.275),.731,'423428',TIMBER,.058)
    for j in range(n*3):
        a=j/(n*3)
        m.beam(point(a,.057,-.89),point(a,.057,.89),.052,'936e45',TIMBER)
        if j%4:
            u,v,q=point(a,.082,.316*sin(j*.63))
            m.cyl(u,v,q,.136,.093,'272d31',IRONWORK,6,.068)
    for t in [0.,1.]:
        m.rod(point(t,-.137,-1.318),point(t,-.137,1.318),.184,FERRO,IRONWORK,14)
        for s in [-1,1]:
            u,v,q=point(t,-.137,s*1.31)
            m.rod((u,v,q),(u+.097*s,v,q),.067,BRASS,BRASSWORK,9)
    for t in [.079,.393,.731,.989]:
        for s in [-1,1]:
            u,v,q=point(t,-.29,s*1.03)
            m.box(u,.206,q,.426,.267,.457,'726452',STONE)
            m.box(u,v*.5+.181,q,.162,v-.331,.161,'75553b',TIMBER)
            for k in [-1,1]:
                if 0.<=t+.091*k<=1.:
                    m.beam((u,v-.787,q),point(t+.081*k,-.329,s),.093,OAK,TIMBER)
            m.beam((u,.314,q),point(t,-.328,-s),.103,'604029',TIMBER)
        m.beam(point(t,-.402,-1.439),point(t,-.402,1.439),.167,'573721',TIMBER)
    # Gravity chute from the high roller to the storage bunkers.
    for s in [-1,1]:
        m.beam(point(.999,.031,s),point(1.183,-1.666,s),.219,'6a4733',TIMBER,.089)
    m.beam(point(.993,-.06),point(1.176,-1.727),.792,'5b4631',TIMBER,.087)

def coal(p):
    g='done_bunker'
    wharf(p,g,.313,9.431,2.926,3.162)
    with p.plot(g) as m:
        apron(m,7.406,6.811,.071,'686154','574e41')
        # One heavy retaining wall at the rear and transverse plank bunkers.
        m.box(0,.754,-3.02,7.012,1.351,.437,'6e5645',STONE,bottom=False)
        for j in range(19):
            m.box((j-9)*.371,1.443,-3.014,.367,.107,.482,'938570',STONE)
        for x in [-3.3,0.,3.3]:
            for j in range(7):
                m.box(x,.194+.194*j,-.422,.173,.177,5.072,
                      tint('78543c',.79+.109*(j%4)),TIMBER)
            for j in range(5):
                z=-2.847+j*1.224
                m.box(x,.853,z,.243,1.586,.189,'48392e',TIMBER)
                for y in [.422,1.324]:
                    m.box(x,y,z,.278,.098,.235,FERRO,METAL)
        for x in [-1.641,1.641]:
            for j in range(3):
                m.box(x,.207+.173*j,2.01,3.21,.158,.154,
                      tint('704730',.789+.089*j),TIMBER)
            for s in [-1,0,1]:
                u=x+1.017*s
                m.box(u,.516,2.077,.14,.892,.17,RUST,IRONWORK)
                m.beam((u,.729,2.091),(u,.134,2.399),.078,FERRO,IRONWORK)
            m.box(x,.278,-.412,3.067,.453,4.577,'2d2a25',ROCK)
        colliery._spoil(m,-1.743,.473,-1.021,3.223,3.927,2.133,522)
        colliery._spoil(m,-1.659,.432,.685,2.881,2.072,1.028,822)
        colliery._spoil(m,1.421,.48,-.542,3.099,4.514,1.716,322)
        colliery._spoil(m,1.977,.446,.766,2.127,2.131,.988,722)
        colliery._spoil(m,2.742,.106,2.631,1.127,.729,.223,721,8)
        colliery._spoil(m,-3.136,.094,2.942,.683,.472,.164,611,8)
        # Service shed and bracing under the coaling stage.
        hoist(m,-.034,7.542,.176,1.932,4.939)
        m.box(-.046,4.911,.259,1.162,.331,1.591,'6b4331',TIMBER)
        m.box(-.046,5.251,.238,1.051,.451,1.514,'8b573c',TIMBER)
        h._sash(m,-.047,5.256,1.014,.734,.279,True,TRIM,2,1)
        m.roof(-.051,5.486,.241,1.421,.349,1.983,'42494b',.131,k=SHINGLE)
        for x in [-.71,.66]:
            for z in [-.451,.892]:
                m.box(x,3.236,z,.099,4.656,.112,WOOD,TIMBER)
                m.box(x,4.411,z,.137,.09,.137,FERRO,IRONWORK)
        with m.at(-1.599,.099,4.778,-.023):
            m.box(0,.906,0,1.561,1.803,1.623,'70412e',MASONRY)
            h._door(m,0,.813,BOTTLE,False,TRIM)
            for side in [-1,1]:
                with m.at(rot=side*pi/2):
                    h._sash(m,0,1.072,.798,.797,.728,side==1,LIME,2,1)
            valley._gable(m,1.599,1.711,1.794,.633,'874e3c',SLATE)
            m.cyl(.553,2.109,-.344,.119,.906,'453735',IRONWORK,8)
            m.cyl(.553,2.946,-.344,.162,.083,'5a4536',IRONWORK,8)
        # Incoming wagons use a broad iron weighplate beside the loader.
        m.box(1.758,.126,5.258,1.059,.082,2.147,FERRO,IRONWORK)
        for j in range(11):
            m.box(1.752,.189,4.299+j*.192,1.013,.1,.168,'665342',TIMBER)
        for s in [-1,1]:
            m.box(1.758+s*.312,.218,5.253,.074,.12,2.147,'534d43',IRONWORK)
        colliery._spoil(m,1.974,.117,6.783,1.184,.919,.342,285,9)
        # Line and mooring ropes tie the waiting lighter against the pier.
        for x in [-1.477,2.131]:
            rope(m,(x,.19,9.011),(x,SEA+.637,10.292),.18,.019,CORD)
        # Coal on the uncovered half of the lighter.
        colliery._spoil(m,1.18,SEA+.567,10.661,1.534,1.289,.481,809,11)
    p.at(g,'harbor_lighter',.328,SEA,10.644,0.)
    p.at(g,'harbor_derrick',-1.023,.098,8.231,-1.281,.989)
    p.at(g,'pit_tub',1.74,.268,4.684,pi/2,.949)
    p.at(g,'pit_tub',1.758,.269,5.721,pi/2,.935)
    p.at(g,'harbor_crate',2.688,.095,7.689,.083,.932)
    p.at(g,'harbor_cask',2.572,.096,8.417,.139,.922)
    p.glow(g,-1.414,1.614,5.767,1.744,.714)
    p.glow(g,.057,5.136,1.023,1.463,.57)
    p.lamp_at(g,2.884,.073,-2.341,.79)
    p.lamp_at(g,-2.164,.109,8.091,.936)
    p.walk(g,(.849,.121,2.778),(2.346,.121,2.778))


def roof_bay(m,i):
    """North-light roof, glazed across its short facet, with one raised
    exhaust louvre per bay. The wall openings carry a real recessed reveal.
    """
    five=5.651
    a=(-1.164,3.434)
    b=(.691,4.611)
    c=(1.164,3.434)
    for sign in [-1,1]:
        with m.at(0,0,five*.5*sign,0 if sign>0 else pi):
            if sign>0 and i==0:
                m.box(0,1.722,-.026,2.319,3.432,.109,'87452f',MASONRY)
                with m.at(0,.109,.032):h._sliding_door(m,1.53,1.892,'5b3c2b')
                h._sash(m,0,2.714,.043,1.373,.481,True,TRIM,3,1)
            elif sign>0 and i==2:
                m.box(0,1.721,-.026,2.319,3.432,.109,'87452f',MASONRY)
                h._sash(m,-.422,1.814,.066,.794,1.944,True,TRIM,2,2)
                m.box(.574,1.898,.072,.763,2.896,.172,'49382f',IRONWORK)
                for s in [-1,1]:
                    m.box(.579+.367*s,1.893,.153,.073,2.933,.137,RUST,IRONWORK)
                m.box(.568,2.654,.161,.846,.638,.209,'39484a',METAL)
                for s in [-1,1]:
                    for t in [-1,1]:
                        h._profile(m,.565+s*.341,2.661+t*.227,.267,.036,.039,7,BRASS,BRASSWORK)
                for j in range(8):
                    m.box(.526,.691+j*.176,.209,.587,.082,.147,FERRO,IRONWORK)
                m.box(.533,2.021,.277,.817,.127,.219,BLUEGREEN,METAL)
            else:
                h._opening(m,2.328,3.438,.779,.741,2.289,'87432e',(i+sign)%3>0,
                           trim='c0a076',t=.119,count=12,large=True)
                for j in range(5):
                    m.box((j-2)*.188,.444,.067,.081,.173,.049,FERRO,IRONWORK)
            end=[(u*sign,y,0.) for u,y in [a,b,c]]
            m.face(end,'9a5437',MASONRY,Z)
            for j in range(2):
                m.beam(end[j],end[j+1],.134,TRIM,STONE,.151)
                m.beam(add(end[j],(0,.067,.011)),add(end[j+1],(0,.067,.011)),
                       .072,FERRO,IRONWORK,.161)
            h._porthole(m,.276*sign,3.892,.018,.236,i%2==0)
            m.box(-sign*1.089,1.773,.044,.168,3.494,.214,'743626',MASONRY)
            m.box(0,3.351,.058,2.327,.137,.182,'c1a278',STONE)
            h._frieze(m,0,3.249,.086,1.914,.217,.109)
            m.box(0,.186,.081,2.331,.27,.161,'756659',STONE)
    def line(t,z):
        return (b[0]*(1-t)+c[0]*t,b[1]*(1-t)+c[1]*t,z)
    m.face([(a[0],a[1],-five*.5),(a[0],a[1],five*.5),(b[0],b[1],five*.5),(b[0],b[1],-five*.5)],
           ['405560','364749','435754'][i],ROOF,Y,(.712,.721,1.,1.))
    for j in range(15):
        z=five*(j/14-.5)
        m.beam((a[0],a[1]+.013,z),(b[0],b[1]+.013,z),.037,OXIDE,METAL)
        m.beam(line(0.,z),line(1.,z),.056,FERRO,IRONWORK)
        if j:
            m.face([line(0,z),line(1.,z),line(1.,z-five/14),line(0,z-five/14)],
                   tint('6a8583',.892+.051*(j%4)),DARK_GLASS,Y)
    for t in [0.,.358,.67,1.]:
        m.beam(line(t,-five*.5),line(t,five*.5),.042,FERRO,IRONWORK)
    m.box(.688,4.639,0,.171,.077,5.819,'62806d',ROOF)
    for z in [-1.442,1.298]:
        if (z<0 and i==2) or (z>0 and i==0):continue
        m.cyl(-.164,3.89,z,.184,.619,'786750',METAL,10)
        m.cyl(-.164,4.499,z,.217,.311,'323636',IRONWORK,10)
        for j in range(3):
            m.cyl(-.164,4.515+j*.107,z,.244,.053,'71786d',METAL,10)
        m.cyl(-.164,4.814,z,.302,.167,'507068',ROOF,12,.059)

def mill_stack(p):
    m=p.new('bay_stack')
    m.box(0,.671,0,1.272,1.332,1.331,'6c5440',STONE)
    m.box(0,1.39,0,1.368,.167,1.392,'9f8b6e',STONE)
    m.box(0,1.519,0,1.184,.181,1.211,'914733',MASONRY)
    m.cyl(0,1.534,0,.586,6.314,'873929',MASONRY,18,.386)
    for j in range(8):
        y=1.764+j*.769
        r=.597-j*.0251
        m.cyl(0,y,0,r,.056,'3e3430',IRONWORK,18)
        if j in (0,6):m.cyl(0,y+.141,0,r+.022,.184,'b98552',PLASTER,18)
    m.lathe(0,0,0,[(7.238,.429),(7.361,.461),(7.463,.463),(7.517,.416),(7.898,.427),
                     (7.961,.514),(8.139,.514),(8.139,.34),(7.974,.34)],'673528',MASONRY,18)
    m.cyl(0,7.99,0,.326,.027,'1e2528',IRONWORK,18)
    m.cyl(0,7.742,0,.443,.138,'b68d66',STONE,18)
    for j in range(23):
        y=1.574+j*.261
        z=.704-j*.008
        m.box(0,y,z,.297,.029,.029,FERRO,METAL)
        for s in [-1,1]:
            m.box(s*.147,y,z-.069,.027,.029,.157,FERRO,METAL)
    for j in range(5):
        a=j*TAU/5
        m.box(.539*cos(a),1.577,.539*sin(a),.147,.253,.143,'9b6d47',PLASTER)
    m.cyl(.349,7.989,0,.022,.761,FERRO,IRONWORK,6)

def drive(p):
    # Riveted twin-rim iron flywheel with split cast hub, crank and a working
    # spur gear, both turning around the Z axis in the open engine bay.
    for i in [0,1]:
        m=p.new('bay_governor'+str(i))
        n=9 if i==0 else 6
        r=1.18
        for s in [-1,1]:
            with m.at(rot=pi if s<0 else 0):
                h._hoop(m,0,0,.133,r,.153,GILT if i else RUST,IRONWORK,48)
                h._hoop(m,0,0,.136,r-.028,.027,'d19a4d',BRASSWORK,48)
                h._profile(m,0,0,.043,.253,.139,18,'863423',PAINTED)
                h._profile(m,0,0,.186,.137,.084,16,'a88b5e',BRASSWORK)
                for j in range(n):
                    a=j*TAU/n
                    x,y=cos(a),sin(a)
                    h._profile(m,x*.184,y*.184,.183,.031,.052,6,BRASS,BRASSWORK)
                    h._profile(m,x*1.092,y*1.092,.135,.037,.04,6,FERRO,IRONWORK)
        for j in range(n):
            a=j*TAU/n
            m.beam((cos(a)*.129,sin(a)*.129,.0),(cos(a)*1.097,sin(a)*1.097,.0),
                   .105,'9d4b31',PAINTED,.151)
        count=42 if i==0 else 21
        for j in range(count):
            a=j*TAU/count
            b=(j+1)*TAU/count
            for rr,s in [(r,1.),(r-.15,-1.)]:
                m.face([(rr*cos(t),rr*sin(t),z) for t,z in [(a,-.134),(b,-.134),(b,.134),(a,.134)]],
                       '524637',IRONWORK,(cos(a)*s,sin(a)*s,0.))
            angle=a+pi/count*i
            m.prism((1.21*cos(angle),1.21*sin(angle),0.),(.059*cos(angle),.059*sin(angle),0.),
                    (-.036*(1+i)*sin(angle),.036*(1+i)*cos(angle),0.),(0.,0.,.087),FERRO,IRONWORK)
        if not i:
            m.rod((.524,.179,.121),(.524,.179,.263),.117,'9a7648',BRASSWORK,10)
            m.beam((.524,.179,.213),(.027,.01,.213),.147,'706353',METAL)
    # Only the engine's luminous furnace and its smoke are extinguished when
    # production runs short of fuel. The stationary replacement is unlit.
    m=p.new('bay_hearth')
    m.box(0,0,0,.568,.34,.084,'ec9b40',LAMP)
    p.at('bay_engine','bay_hearth',2.192,.711,2.636)
    p.glow('bay_engine',2.194,.714,2.712,1.521,.684)
    for i,(x,y,z,size) in enumerate([(3.337,2.198,2.803,1.),(1.589,2.752,2.803,.5)]):
        key='bay_governor'+str(i)
        p.rotor('bay_engine',key,x,y,z,.779 if not i else -1.558,size)
        p.at('bay_idle',key,x,y,z,0.,size)

def mill(p):
    g='done_mill'
    mill_stack(p)
    drive(p)
    p.at(g,'bay_stack',3.447,.083,-2.773)
    p.smoke('bay_engine',3.446,8.177,-2.786,.453,.213)
    for i in range(3):
        name='bay_foundry'+str(i)
        roof_bay(p.new(name),i)
        p.at(g,name,-3.925+2.328*i,.093,-.364)
    with p.plot(g) as m:
        apron(m,10.723,8.382,.087,'695c4b','776c59')
        # Inset masonry hides the backs of the openings.
        m.box(-1.594,1.719,-.364,6.799,3.192,5.229,'452f28',MASONRY,bottom=False)
        m.box(-1.597,3.451,-.364,6.959,.146,5.621,'583226',MASONRY,bottom=False)
        for s in [-1,1]:
            with m.at(-1.596+s*3.489,.098,-.364,s*pi/2):
                for j in range(3):
                    with m.at((j-1)*1.883,0.,0.):
                        h._opening(m,1.884,3.411,.61,.793,2.361,'94472d',j!=0,
                                   trim='aa8a61',t=.105,count=9)
                m.box(0,3.391,.046,5.839,.148,.147,'ba915c',STONE)
                m.box(0,.249,.063,5.682,.257,.169,'7e6b5b',STONE)
                gutter(m,(-2.864,3.483,.083),(2.864,3.483,.083),.059,(.057,.948))
        # Engine bay in dark brick, a stair tower and copper steam pipes.
        m.box(3.482,1.988,.683,2.998,3.832,3.539,'663829',MASONRY,bottom=False)
        m.box(3.49,3.919,.683,3.061,.161,3.669,LIME,STONE)
        m.box(3.49,4.104,.683,3.223,.256,3.771,'454443',METAL)
        with m.at(3.49,.0,.683):h._rect_hip(m,4.178,4.866,3.373,3.882,2.408,2.648,'485951',ROOF,7)
        m.box(3.49,4.943,.683,2.536,.133,2.678,FERRO,METAL)
        for j in range(3):
            x=2.813+.623*j
            m.cyl(x,4.946,-.033,.145,.418,SLAG,METAL,10)
            m.cyl(x,5.271,-.033,.214,.104,BRASS,BRASSWORK,10)
            m.cyl(x,5.366,-.033,.226,.274,IRON,IRONWORK,10,.343)
        for j in [0,1,2]:
            with m.at(3.484,.083,.691,pi*.5*j):
                dep=1.782 if j%2==0 else 1.504
                if j!=0:
                    for x in [-.737,.737]:h._sash(m,x,2.289,dep,.768,1.622,j==2,TRIM,2,2)
                    m.box(0,.562,dep,2.896,.232,.273,STONECAP,STONE)
                else:
                    m.box(0,2.021,dep,2.519,2.893,.173,'322e29',IRONWORK)
                    for s in [-1,1]:
                        m.box(s*1.262,1.867,dep+.114,.184,3.247,.246,'80402a',MASONRY)
                    m.rod((-.147,2.118,dep),(-.147,2.118,dep+.696),.116,'483e2e',METAL,12)
                    m.rod((-1.895,2.67,dep),(-1.895,2.67,dep+.636),.083,BRASS,BRASSWORK,12)
                    m.box(-1.295,.618,dep+.079,.771,.584,.221,'352d26',IRONWORK)
                    for j in range(5):
                        m.box(-1.504+j*.104,.621,dep+.211,.039,.361,.031,FERRO,IRONWORK)
                    m.box(0,3.618,dep+.236,3.146,.121,.571,NAVY,METAL)
                    m.box(0,3.788,dep+.239,3.272,.154,.699,'587268',ROOF)
        # Fixed steel stanchions and a hand guard at the belt line.
        fence(m,(.877,.107,3.283),(4.856,.107,3.283),5,.741,False)
        for x,y in [(1.589,2.752),(3.337,2.198)]:
            # Engine bed, pedestal, outrigger and plummer block.
            m.box(x,.314,3.179,.722,.373,.376,'685440',STONE)
            for s in [-1,1]:
                m.beam((x+s*.279,.443,3.178),(x+s*.078,y,3.176),.089,'244040',IRONWORK)
            m.box(x,y-.098,3.137,.518,.103,.214,'7b6242',BRASSWORK)
            h._profile(m,x,y,3.014,.142,.239,10,FERRO,METAL)
            h._profile(m,x,y,3.249,.087,.045,10,'a8834c',BRASSWORK)
            m.box(x,y*.523,3.182,.064,y*.791,.098,'40514c',IRONWORK)
        for v,r in [(.0,.137),(.366,.078)]:
            pipe(m,[(4.678-v,.559,-2.746),(4.731-v,3.736-v,-2.746),
                    (4.731-v,4.123-v,-2.412),(4.731-v,4.12-v,-1.212),
                    (4.731-v,3.52-v,-.872)],r,'987047',BRASSWORK,9,True)
        m.cyl(2.374,.127,-2.166,.372,3.839,'59483c',IRONWORK,12)
        for y in [.314,2.622,3.764]:
            m.cyl(2.374,y,-2.166,.394,.089,'937549',BRASSWORK,12)
        ring(m,2.374,3.966,-2.166,.388,.344,'a18254',BRASSWORK,16)
        m.box(2.377,2.059,-1.628,.225,.238,1.327,'725032',METAL)
        # Day office entrance, rain chains and overhead axle.
        for x in [-4.954,-2.849,-.473]:
            pipe(m,[(x,3.608,2.519),(x,3.447,2.676),(x,.387,2.676),(x,.184,2.891)],
                 .038,'423d32',IRONWORK,7,True)
    p.at(g,'bay_planks',-1.846,.103,3.236,.023,.824)
    p.at(g,'harbor_crate',-.069,.116,3.114,.237,1.003)
    p.at(g,'harbor_cask',.482,.107,3.037,-.093,.978)
    p.at(g,'harbor_cases',-4.743,.104,3.161,-.339,.947)
    p.at(g,'pit_tub',3.121,.109,-3.767,.076,.921)
    p.lamp_at(g,-3.005,.094,2.918,.816)
    p.lamp_at(g,4.797,.089,3.758,.863)
    p.glow(g,-3.941,1.427,2.772,1.576,.774)
    p.walk(g,(-4.851,.109,3.833),(4.654,.109,3.833))
    p.walk(g,(-4.467,.116,-3.772),(1.712,.116,-3.772))



def counting_room(p):
    m=p.new('bay_post')
    w,d=3.017,3.877
    ht=3.482
    m.box(0,.312,0,w+.087,.607,d+.147,'716250',STONE,bottom=False)
    m.box(0,1.932,0,w,3.114,d,'985133',MASONRY,bottom=False)
    for j in range(4):
        with m.at(rot=pi*.5*j):
            width,dep=(w,d) if j%2==0 else (d,w)
            z=dep/2
            if j==0:
                h._door(m,-.893,z,BOTTLE,True,TRIM)
                h._oriel(m,.493,.436,z,1.62,1.218,NAVY,True)
            else:
                for k in [-1,1]:
                    h._sash(m,.263*k*width,1.069,z,.867,1.028,j==3,TRIM,2,2)
            n=3 if j%2==0 else 4
            for k in range(n):
                x=(k+.5-n/2)*.856
                h._sash(m,x,2.529,z,.58,.895,(k+j)%3==1,LIME,1,1)
            for s in [-1,1]:
                h._quoin(m,(width/2-.097)*s,z,.352,3.255,.178,.124,12)
            for y,dy,c in [(1.817,.119,TRIM),(3.338,.149,IVORY),(3.484,.097,BOTTLE)]:
                m.box(0,y,z,width+.161,dy,.157,c,PLASTER)
            h._frieze(m,0,3.22,z+.046,width-.144,.212,.104)
            gutter(m,(-width/2,ht+.042,z+.117),(width/2,ht+.042,z+.117),.053,(.97,))
    h._rect_hip(m,ht+.093,4.631,w+.332,d+.338,1.635,2.486,'42565b',SLATES)
    h._rect_hip(m,4.62,4.852,1.685,2.517,.972,1.821,'61736b',ROOF,6)
    m.box(0,4.824,0,1.006,.137,1.826,'535c56',ROOF)
    h._loft(m,-.062,ht+.126,1.838,'854632',True)
    for s in [-1,1]:
        with m.at(rot=s*pi/2):h._loft(m,.049,ht+.217,1.311,'954731')
    h._stack(m,-.943,3.983,-1.233,1.078,.544,.53,'8b4735',3)
    # Parcel scales, sliding manuscript box and a postal horn escutcheon.
    m.box(.617,.282,2.543,1.087,.571,.338,'735137',TIMBER)
    m.box(.638,.585,2.534,1.131,.093,.476,OAK,TIMBER)
    m.cyl(.314,.652,2.568,.12,.134,BRASS,BRASSWORK,8,.064)
    m.cyl(.314,.811,2.555,.234,.067,'624831',BRASSWORK,10)
    h._hoop(m,.196,1.846,2.194,.157,.039,GILT,BRASSWORK,18)
    m.beam((.071,1.764,2.179),(.431,1.951,2.179),.071,GILT,BRASSWORK)
    m.rod((.409,1.948,2.176),(.561,2.016,2.178),.044,GILT,BRASSWORK,8,.092)
    m.box(.189,1.877,2.021,.064,.068,.328,'654d2c',BRASSWORK)

def telegraph(m,x,y,z,ht):
    m.cyl(x,y,z,.127,ht,'775238',TIMBER,9,.069)
    m.cyl(x,y,z,.194,.566,'4c4741',IRONWORK,10,.151)
    for j in range(3):
        v=y+ht-.147-.292*j
        m.box(x,v,z,.988,.062,.121,'584534',TIMBER)
        for s in [-1,1]:
            u=x+.379*s
            m.cyl(u,v,z,.027,.189,FERRO,METAL,7)
            m.cyl(u,v+.129,z,.062,.048,IVORY,ENAMEL,7,.038)
            m.cyl(u,v+.084,z,.069,.036,'878a7f',ENAMEL,7,.051)
        if j==2:
            for s in [-1,1]:
                m.beam((x+.423*s,v,z),(x,v-.379,z),.055,FERRO,IRONWORK)

def canopy(m):
    """A covered freight yard. Laminated glass roof, wrought-iron columns,
    travelling manual hoists and an upper ventilation lantern.
    """
    w=5.663
    for s in [-1,1]:
        z=s*1.781
        for i in range(4):
            x=(i-1.5)*w/3
            m.box(x,.592,z,.319,1.164,.341,'82462d',MASONRY)
            m.box(x,1.157,z,.377,.131,.394,LIME,STONE)
            m.cyl(x,1.212,z,.116,1.409,'345149',PAINTED,10,.096)
            m.cyl(x,1.224,z,.17,.169,'3a3e38',IRONWORK,10,.144)
            m.cyl(x,2.59,z,.108,.103,'b5995e',BRASSWORK,10,.157)
            m.box(x,2.742,z,.343,.117,.318,BLUEGREEN,METAL)
            for k in [-1,1]:
                if -1<i+k<4:
                    m.beam((x,2.217,z),(x+k*.534,2.794,z),.072,BOTTLE,IRONWORK)
                    m.beam((x,2.481,z),(x+k*.283,2.48,z),.034,OAK,METAL)
            m.beam((x,2.161,z),(x,2.814,z-.631*s),.083,BLUEGREEN,METAL)
        m.box(0,2.842,z,w+.357,.137,.207,BOTTLE,PAINTED)
        gutter(m,(-w*.54,2.881,z+.127*s),(w*.54,2.881,z+.127*s),.053)
        m.box(0,2.786,z-.213*s,w+.433,.083,.071,'bca37b',ENAMEL)
        # Pitch changes at the daylight strip. Downward-facing back skins
        # make the soffit read correctly from a low oblique view.
        for i in range(19):
            x=(i-9.5)*.312
            u=x+.313
            for a,b,t,q,c,k in [(2.927,3.339,1.982,1.101,'455854',ROOF),
                                (3.347,3.639,1.1,.449,'618588',DARK_GLASS)]:
                pts=[(x,a,t*s),(u,a,t*s),(u,b,q*s),(x,b,q*s)]
                m.face(pts,tint(c,.819+.076*(i%4)),k,Y)
                m.face(pts,'374643',METAL,(0,-1,0))
                m.beam((x,a,t*s),(x,b,q*s),.047,'344641',IRONWORK)
        m.box(0,3.652,.433*s,5.886,.113,.169,BOTTLE,IRONWORK)
        m.box(0,3.789,.407*s,5.677,.31,.091,'212e33',IRONWORK)
        for i in range(18):
            m.box((i-8.5)*.313,3.791,.462*s,.059,.311,.057,LIME,PLASTER)
        m.box(0,3.867,.469*s,5.728,.039,.076,FERRO,IRONWORK)
        m.box(0,3.354,1.079*s,6.017,.062,.084,FERRO,IRONWORK)
    valley._gable(m,5.672,.946,3.943,.263,BOTTLE,'486056',ROOF,.093,LIME,TIMBER)
    for i in range(4):
        x=(i-1.5)*w/3
        m.box(x,2.887,0,.096,.112,3.672,FERRO,METAL)
        m.box(x,3.412,0,.081,.956,.09,FERRO,METAL)
        for s in [-1,1]:
            m.beam((x,2.863,1.782*s),(x,3.752,0.),.077,BLUEGREEN,IRONWORK)
            m.beam((x,2.863,.587*s),(x,3.473,.565*s),.047,GILT,BRASSWORK)
            m.beam((x,2.918,.068*s),(x,3.361,.726*s),.041,'96663e',IRONWORK)
    for x in [-1.684,1.451]:
        m.box(x,2.821,.321,.184,.212,4.914,'674631',TIMBER)
        m.box(x,2.695,.321,.317,.061,4.927,RUST,IRONWORK)
        m.beam((x,2.291,1.79),(x,2.673,2.491),.069,FERRO,IRONWORK)
        m.box(x,2.612,2.264,.366,.147,.226,'524c39',METAL)
        h._profile(m,x,2.493,2.219,.132,.138,11,GILT,BRASSWORK)
        m.rod((x,2.477,2.421),(x,1.423,2.421),.013,CORD,IRONWORK,5)
        m.rod((x+.091,2.477,2.412),(x+.031,1.423,2.412),.013,CORD,IRONWORK,5)
        h._profile(m,x,1.379,2.411,.097,.088,10,'a26333',BRASSWORK)
        m.rod((x,1.371,2.422),(x,1.147,2.422),.026,FERRO,IRONWORK,6)
        m.rod((x,1.147,2.422),(x+.114,1.231,2.422),.026,FERRO,IRONWORK,6)
    for i in [0,1,2]:
        x=(i-1)*w/3
        m.cyl(x,2.401,.054,.016,.437,FERRO,IRONWORK,6)
        m.cyl(x,2.351,.054,.199,.113,'427268',METAL,8,.053)
        m.cyl(x,2.242,.054,.099,.106,LIT,LAMP,8,.128)
    for i in [-1,1]:
        m.box(0,.395,1.747*i,w+.161,.808,.166,'5d4636',TIMBER)
        for j in range(23):
            x=(j-11)*.237
            m.box(x,.399,1.862*i,.228,.787,.081,tint('845638',1.+.078*(j%3)),TIMBER)
    m.box(0,.436,0,5.684,.811,3.551,'71563e',TIMBER)
    m.box(0,.877,0,5.743,.102,3.591,'9e7249',TIMBER)
    for j in range(5):
        m.box(-.108,.122+j*.158,2.506-.129*j,1.393,.239,.244,'796555',STONE)

def depot(p):
    counting_room(p)
    g='done_depot'
    p.at(g,'bay_post',-3.202,.097,-.472)
    with p.plot(g) as m:
        apron(m,9.996,7.152,.091,'786959','867765')
        with m.at(1.661,.096,-.665):canopy(m)
        for x in [-4.576,4.53]:
            telegraph(m,x,.076,-2.874,5.549)
            rope(m,(x,5.636,-2.867),(-3.02,3.802,-2.381),.157,.011,FERRO)
        for t in range(3):
            for side in [-1,1]:
                d=.379*side
                rope(m,(-4.576+d,5.617-.292*t,-2.874),(4.53+d,5.617-.292*t,-2.874),
                     .416+.054*t,.012,FERRO,12)
        # Flush weighbridge with removable slats and stone curb.
        m.box(-.213,.122,2.439,1.368,.048,1.787,FERRO,METAL)
        for j in range(9):
            m.box(-.213,.154,1.691+.183*j,1.153,.076,.176,'73604f',TIMBER)
    for i in [-1,1]:
        for k in range(4):
            x=1.657+i*1.921+.633*(k%2-.5)
            z=-1.343+.791*(k//2)
            p.at(g,'harbor_crate',x,1.034,z,.013*k,1.)
            if (k+i)%3:
                p.at(g,'harbor_cask',x,1.586,z,.116*k,.814)
            if k in [2,3]:p.at(g,'harbor_grain',x,1.021,z+.773,.231*k,.812)
        p.at(g,'harbor_cases',1.657+i*1.427,1.049,.664,.088,.871)
    p.at(g,'harbor_dray',-.193,.198,2.532,.076,.827)
    p.at(g,'harbor_dray',3.474,.106,2.447,.086,.912)
    p.at(g,'harbor_grain',3.807,.497,2.47,.099,.753)
    p.at(g,'harbor_crate',4.634,.097,1.636,.263,.807)
    p.at(g,'harbor_pillarbox',-1.998,.104,2.726,-.073,1.)
    p.lamp_at(g,-4.469,.091,2.966,.786)
    p.lamp_at(g,4.607,.091,2.788,.822)
    p.glow(g,-3.793,1.756,1.926,1.849,.704)
    p.glow(g,1.738,2.391,.269,2.127,.721)
    p.smoke(g,-4.142,5.411,-1.701,.137,.45)
    p.walk(g,(-3.924,.111,3.336),(3.963,.111,3.336))
    p.walk(g,(.976,1.042,-1.931),(.976,1.042,.77))


def wind_pump(p):
    """Galvanised wind pump on a braced timber tower. Each sail is pitched
    from the inner hoop to the rim. The vane and barrel stay on their spindle.
    """
    m=p.new('bay_rotor')
    for i in range(18):
        a=i*TAU/18
        def blade(ang,r,offset):
            return r*cos(ang),r*sin(ang),offset
        span=[blade(a-.142,.617,.057),blade(a+.068,.687,-.051),
              blade(a+.121,1.367,-.042),blade(a-.178,1.349,.064)]
        for s in [-1,1]:
            m.face(span,tint('859189',.857+.097*(i%3)),PLASTER,(0.,0.,s))
            edge=[span[-1],span[-2],blade(a+.113,1.243,-.041),blade(a-.174,1.234,.065)]
            m.face([add(t,(0,0,.007*s)) for t in edge],RUST,PAINTED,(0.,0.,s))
        if i%3==0:
            m.beam((0.,0.,.064),blade(a-.136,1.386,.131),.047,'744232',METAL)
            m.beam((0.,0.,-.169),blade(a+.067,1.267,-.121),.036,FERRO,IRONWORK)
    for s in [-1,1]:
        with m.at(rot=pi if s<0 else 0):
            for r in [.581,1.277]:
                h._hoop(m,0,0,.131,r,.036,'77412f',METAL,36)
            h._profile(m,0,0,.032,.211,.137,12,RUST,IRONWORK)
            h._profile(m,0,0,.174,.133,.047,12,BRASS,BRASSWORK)
    m=p.new('bay_pump')
    def frame(i,y):
        w=.697-.108*y
        return cos(i*pi/2+pi/4)*w,y,sin(i*pi/2+pi/4)*w
    for i in range(4):
        m.beam(frame(i,0.),frame(i,4.139),.096,'74462f',TIMBER)
        u,v,q=frame(i,.089)
        m.box(u,v,q,.283,.229,.297,'7c6e55',STONE)
        for j in range(4):
            a=.329+j*.89
            b=a+.891
            m.beam(frame(i,a),frame(i+1,b),.038,'644a2e',TIMBER)
            m.beam(frame(i+1,a),frame(i,b),.034,FERRO,IRONWORK)
            m.beam(frame(i,a),frame(i+1,a),.073,OAK,TIMBER)
    m.box(0,4.089,0,.812,.133,.811,'674632',TIMBER)
    m.box(0,4.319,0,.363,.421,.646,'345147',PAINTED)
    m.box(0,4.558,0,.406,.077,.692,FERRO,METAL)
    m.rod((0,4.381,-.429),(0,4.381,.926),.066,FERRO,IRONWORK,10)
    m.beam((0,4.428,-.186),(.073,4.729,-1.81),.037,FERRO,IRONWORK)
    m.beam((0,4.217,-.202),(.073,4.267,-1.811),.043,FERRO,IRONWORK)
    for s in [-1,1]:
        m.face([(.012,4.266,-.848),(.036,4.627,-.914),(.133,4.905,-1.891),
                (.161,4.131,-1.821)],RUST,PAINTED,(s,0,0))
        m.face([(.022+.011*s,4.329,-.856),(.031+.012*s,4.47,-.932),
                (.147+.016*s,4.547,-1.844),(.15+.016*s,4.384,-1.832)],LIME,PLASTER,(s,0,0))
    m.cyl(0,.049,0,.049,4.043,'503e2e',METAL,7)
    m.cyl(0,.177,0,.136,1.135,'355447',IRONWORK,10)
    m.cyl(0,1.317,0,.179,.099,BRASS,BRASSWORK,10)
    pipe(m,[(0,.774,0),(.76,.769,0),(.879,.67,0),(.879,.433,0)],.059,'416257',IRONWORK,8,True)
    for j in range(13):
        y=.319+j*.279
        a,b=frame(0,y),frame(1,y)
        m.beam(a,b,.034,'976344',TIMBER)
    m.box(.953,.143,.017,.504,.187,1.964,'62513e',TIMBER)
    for s in [-1,1]:
        m.box(.953+s*.26,.297,.017,.093,.289,2.101,'7f5942',TIMBER)
        m.box(.953,.297,s*.998,.481,.263,.113,'7d5b3e',TIMBER)
    m.box(.953,.314,0,.453,.118,1.923,'6a8588',DARK_GLASS)

def crop(p,g,m,x,z,w,d,seed,crop_type):
    rng=random.Random(seed)
    name,soil,c0,c1,gap,ht=valley.CROPS[crop_type]
    rows=max(4,round(w/gap))
    pitch=w/rows
    n=round(d/.358)
    m.box(x,.018,z,w+.219,.086,d+.169,soil,SOIL,bottom=False)
    for i in range(rows):
        u=x+(i+.5-rows*.5)*pitch
        m.box(u,.066,z,pitch*.896,.081,d,tint(soil,.879+rng.random()*.275),SOIL,bottom=False)
        if crop_type in (0,3):
            m.box(u,.119,z,pitch*.786,.089,d-.058,tint(c0,.711),FIELD,bottom=False)
        for j in range(n):
            if rng.random()<.056:continue
            q=z+((j+.5)/n-.5)*d
            p.at(g,'valley_'+name,u+rng.uniform(-.044,.044),.119,q,
                 rng.uniform(-.326,.323),rng.uniform(.771,1.358))
    for s in [-1,1]:
        m.box(x+s*(w/2+.142),.061,z,.057,.098,d+.214,'745a32',SOIL)
        m.box(x,.057,z+s*(d/2+.154),w+.287,.084,.097,'776547',SOIL)

def cold_frame(m):
    w=3.445
    d=1.738
    m.box(0,.183,0,w,.366,d,'78503e',MASONRY,bottom=False)
    m.box(0,.578,0,w-.071,.438,d-.113,'497069',DARK_GLASS)
    for s in [-1,1]:
        z=d*.5*s
        m.box(0,.811,z,w+.166,.066,.109,'416456',PAINTED)
        m.box(0,.338,z,w+.144,.084,.087,'3c4f42',PAINTED)
        for j in range(10):
            x=(j-4.5)*w/9
            m.box(x,.564,z,.052,.471,.066,'456456',METAL)
            m.beam((x,.846,z),(x,1.258,.0),.043,'617163',METAL)
            if j==9:continue
            v=x+w/9
            m.face([(x,.823,z),(v,.823,z),(v,1.244,0),(x,1.244,0)],
                   tint('6b8882',.856+.091*(j%3)),DARK_GLASS,Y)
        x=s*w*.5
        m.face([(x,.799,-d/2),(x,.799,d/2),(x,1.246,0)],'6f8f87',DARK_GLASS,(s,0.,0.))
        for u in [-.556,0,.556]:m.box(x,.741,u,.067,.906-.823*abs(u),.073,BOTTLE,METAL)
    m.box(0,1.268,0,w+.162,.066,.123,'40544e',IRONWORK)

def farm(p):
    wind_pump(p)
    g='done_farm'
    with p.plot(g) as m:
        # Graded orchard apron. The old trail is still visible between the
        # barn and the wind pump, with a narrow path to the fields and trough.
        m.box(.258,-.081,-.544,1.263,.249,7.944,'87744e',GRAVEL,bottom=False)
        m.box(3.431,.029,-.146,5.923,.066,7.046,'88734c',SOIL,bottom=False)
        rng=random.Random(4436)
        for i in range(54):
            x=(.69+5.75*rng.random()) if i%2 else (-6.128+5.879*rng.random())
            z=3.075+rng.uniform(-.013,.193)
            m.cyl(x,-.036,z,rng.uniform(.139,.32),rng.uniform(.058,.101),
                  tint('827247',rng.uniform(.874,1.124)),GRAVEL,7)
        for i in range(53):
            x=rng.uniform(-6.687,6.467)
            if -.122<x<1.019:continue
            p.at(g,'bush'+str(i%3),x,-.061,3.355+rng.uniform(.057,.21),rng.uniform(-pi,pi),rng.uniform(.464,.989))
        for j in range(41):
            x=-6.842+rng.uniform(-.301,.016)
            z=rng.uniform(-4.672,3.238)
            p.at(g,'bush'+str(j%3),x,-.063,z,rng.uniform(-pi,pi),rng.uniform(.693,1.247))
        for i in [-1,1]:
            m.box(.127+i*.211,.063,.426,.117,.027,5.922,'695236',SOIL,bottom=False)
        m.box(3.899,.071,.791,6.268,.039,.818,'a08a5f',GRAVEL,bottom=False)
        for j,(x,z,w,d,idx) in enumerate([
            (-5.437,-.732,2.343,7.392,0),(-3.247,-.812,1.382,7.376,4),
            (-1.367,-.849,1.354,7.441,0),(3.987,-4.069,4.342,1.021,3),
        ]):
            crop(p,g,m,x,z,w,d,231+j,idx)
        with m.at(4.614,.089,2.381,-.031):cold_frame(m)
        for x in [-6.752,-.236,6.649]:
            for j in range(9):
                z=-4.371+j*.933
                m.box(x,.38,z,.069,.697,.071,OAK,TIMBER)
                if j<8:
                    for y in [.299,.593]:m.box(x,y,z+.469,.059,.071,.961,'907251',TIMBER)
        for start,end in [(-6.771,-.261),(.927,6.712)]:
            span=end-start
            n=round(span/.69)
            for j in range(n):
                u=start+j*span/n
                m.box(u,.381,3.311,.069,.669,.069,'8d6a40',TIMBER)
                for y in [.311,.634]:
                    m.box(u+.5*span/n,y,3.311,span/n+.019,.058,.068,OAK,TIMBER)
        for j in range(5):
            x=-5.911+j*1.278
            m.box(x,.669,-4.571,.084,1.299,.078,'6a4c2e',TIMBER)
            if j:rope(m,(x-1.279,1.291,-4.571),(x,1.291,-4.571),.174,.012,'463b29')
        # Compact cistern and distribution pipe running into the crop beds.
        m.cyl(-.859,.068,-3.614,.543,1.172,'845b3c',TIMBER,12)
        for y in [.177,.547,1.041]:
            m.cyl(-.859,y,-3.614,.56,.067,'443e35',IRONWORK,12)
        m.cyl(-.859,1.228,-3.614,.578,.234,'555147',METAL,12,.141)
        pipe(m,[(-.858,1.301,-3.642),(-.858,1.662,-3.642),(.616,1.662,-3.642),
                (.849,1.349,-3.447),(.849,.744,-2.743)],.059,'62583f',IRONWORK,8,True)
    p.at(g,'valley_barn',3.991,.071,-1.331,-.034,.977)
    p.at(g,'bay_pump',.791,.067,-2.379,.191)
    p.rotor(g,'bay_rotor',.791+.913*sin(.191),4.448,-2.379+.913*cos(.191),.627,1.,.191)
    p.at(g,'valley_rick',1.751,.081,2.137,.074,.944)
    p.at(g,'harbor_dray',1.843,.092,1.081,-.086,.731)
    p.at(g,'harbor_grain',2.687,.087,.796,.391,.817)
    p.at(g,'harbor_grain',5.199,.083,.864,-.119,.821)
    p.at(g,'harbor_cask',5.902,.083,.726,.119,.832)
    p.at(g,'harbor_crate',6.163,.083,1.213,-.186,.827)
    p.glow(g,4.051,1.871,.682,1.924,.714)
    p.walk(g,(.163,.093,3.178),(.161,.088,-1.437))
    p.walk(g,(.619,.129,.747),(2.183,.133,.753))

def make(p):
    grain(p)
    coal(p)
    mill(p)
    depot(p)
    farm(p)
