"""Ironpine and Mirror Pass.

The new headstock is the secondary shaft, behind the first winch. The mountain
refractor keeps the exact optical axis of the older plate instrument. Its shell
and shutters replace only the ruin mesh, leaving all recovery states intact.
"""
from annex_kit import *
from annex_blocks import scaffold, _lantern
from annex_service import _stack, _collars
from annex_public import warrant
import passland as old
import railway as railworks


def _garden_plinth(m,w,d):
    m.box(0,-.408,0,w,.797,d,'756a5b',STONE,bottom=False)
    m.box(0,-.028,0,w+.022,.091,d+.024,'796d5a',TARMAC)
    for s in EDGES:
        m.box(0,-.127,d*.489*s,w+.019,.168,.157,LIME,STONE)
        for j in range(4):
            x=(j-1.5)*w*.249
            m.box(x,-.381,d*.491*s,.173,.673,.221,SAND,STONE)


def pitshop(work=False):
    """A casting shop with wheel and belt behind the original boiler rows."""
    m=Pattern('smithstage' if work else 'smithy')
    _garden_plinth(m,4.864,4.102)
    steps(m,(2.443,.017,-.741),pi/2,.418,.532,.876)
    with m.at(2.932,-.434,-.716):
        m.box(.176,-.014,0,.844,.217,1.267,'756659',GRAVEL,bottom=False)
        lamp_standard(m,.193,.074,-.562,.775)
    if work:
        m.box(0,1.067,-.291,4.251,2.119,2.903,MAHOGANY,MASONRY)
        with m.at(z=1.248):scaffold(m,4.574,.467,3)
        for i in range(4):
            x=(i-1.5)*1.314
            m.box(x,2.574,-.29,.097,.946,2.705,OAK,TIMBER)
            for s in EDGES:m.beam((x,2.924,-.29+s*1.591),(x,3.941,-.29),.131,ASH,TIMBER)
        return m
    w,d=4.191,2.853
    with m.at(z=-.279):
        m.box(0,1.758,0,w-.172,3.438,d-.197,MAHOGANY,MASONRY,.566)
        for q in EDGES:
            with m.at(x=w*.5*q,rot=q*pi/2):
                rows(m,0,0,0,d,3.411,2,'924430',True)
                downspout(m,-.347*d,.069,.137,3.313)
            with m.at(z=d/2*q,rot=pi if q<0 else 0):
                if q>0:
                    h._panel(m,0,1.691,0,w,3.401,'874432',MASONRY)
                    with m.at(-1.081,.042,.034):h._sliding_door(m,1.348,1.687,SEA)
                    h._sash(m,-1.077,2.502,.007,1.271,.852,True,LIME,3,2,1)
                    m.box(.889,1.644,.064,1.929,2.762,.167,SOOT,IRONWORK)
                    for j in range(15):
                        h._panel(m,.876,1.571+(j-7)*.156,.156,1.657,.052,LEAD,METAL)
                    m.rod((.897,1.671,.144),(.897,1.671,.468),.164,FERRO,IRONWORK,10)
                    m.rotor('annex_capstan',.897,1.671,.423,.742,0,1.086)
                    for side in EDGES:
                        m.beam((.918,1.626,.219),(.891+side*.619,.119,.337),.144,IRON,IRONWORK)
                    utility(m,-.177,2.491,.061)
                    for s in EDGES:m.box(s*1.978,1.637,.034,.232,3.255,.271,RUSSET,MASONRY)
                else:rows(m,0,0,0,w,3.39,3,'804431',True)
                for a,t,c in [(.207,.396,SAND),(3.191,.069,HONEY),(3.369,.131,LIME)]:
                    m.box(0,a,.057,w+.17,t,.163,c,PLASTER)
                h._frieze(m,0,3.272,.053,w,.217,.166)
        with m.at(rot=pi/2):gable(m,d,w,3.428,.884,'854435',SLAG,SEA,.172)
        m.box(0,4.145,0,2.634,.204,.915,LACQUER,PAINTED)
        _lantern(m,0,4.156,0,2.664,.923,PEWTER)
        _stack(m,-1.454,-.628,3.154,3.263,.301)
        for i in range(2):
            x=1.146+i*.346
            m.cyl(x,3.267,.838,.119,1.336,FERRO,IRONWORK,9)
            m.cyl(x,4.462,.838,.181,.09,OXIDE,METAL,9)
            m.cyl(x,4.557,.838,.161,.103,PEWTER,ROOF,9,.042)
            m.flue(x,4.597,.84,.114,.369)
    return m


def pithead(work=False):
    """Lighter raking headgear and caged winding drum on the high bench."""
    m=Pattern('shaftstage' if work else 'sisterpit')
    _garden_plinth(m,4.329,4.109)
    steps(m,(-2.166,.017,.051),-pi/2,.659,.833,.83,True)
    m.box(-3.067,-.663,.027,.876,.164,1.178,'786555',GRAVEL,bottom=False)
    m.box(.516,.123,-.069,2.031,.199,2.169,SAND,STONE)
    m.box(.516,.228,-.069,1.676,.042,1.918,'172124',PLAIN)
    if work:
        for q in EDGES:
            with m.at(z=q*1.283,rot=pi if q<0 else 0):
                scaffold(m,3.993,.502,3,.92)
                for x in (-1.542,.691,1.528):
                    m.cyl(x,0,-.146,.182,4.174,RUST,IRONWORK,7)
        m.add_prop('pit_tub',.253,.261,.178,0,.966)
        return m
    # A corrugated landing shed and valve chest on the west side.
    with m.at(-1.341,0,-.073):
        m.box(0,.754,0,1.409,1.483,2.208,'804534',MASONRY)
        m.box(0,1.479,0,1.519,.081,2.271,LIME,PLASTER)
        for q in EDGES:
            with m.at(z=1.117*q,rot=pi if q<0 else 0):
                h._sash(m,0,.839,.012,.812,.766,q>0,SAND,2,1,1)
                utility(m,.59,1.118,.04)
            with m.at(x=.713*q,rot=pi/2*q):
                h._door(m,0,.013,SEA)
        for i in range(2):
            x=-.391+i*.739
            m.rod((x,1.934,-1.124),(x,1.934,1.121),.329,PEWTER,METAL,14)
            for z in [-1.056,-.357,.434,1.043]:
                m.rod((x,1.934,z),(x,1.934,z+.052),.352,FERRO,IRONWORK,14)
            gauge(m,x,1.936,1.119,.193)
            h._pipe(m,[(x,2.247,-.424),(x,2.488,-.424),(.914,2.489,-.424)],.068,RIM,METAL,9,collars=True)
            for z in (-.689,.689):
                m.box(x,1.572,z,.539,.156,.127,FERRO,METAL)
    for q in EDGES:
        z=q*.993
        for x in (-.514,1.513):
            m.box(x,.209,z,.412,.416,.446,SAND,STONE)
            m.box(x,.423,z,.366,.102,.338,FERRO,IRONWORK)
            m.box(x,3.716,z,.172,6.569,.167,OXIDE,IRONWORK)
        for i in range(4):
            y=.567+i*1.591
            m.box(.504,y,z,2.126,.159,.162,RUST,IRONWORK)
            if i:
                m.beam((-.482,y,z-.034),(1.501,y+1.548,z-.034),.083,FERRO,IRONWORK)
                m.beam((1.467,y,z+.038),(-.476,y+1.548,z+.038),.088,RUST,IRONWORK)
            for x in (-.496,1.502):
                m.box(x,y,z+q*.083,.251,.242,.048,OXIDE,IRONWORK)
                for u in EDGES:
                    m.cyl(x+.061*u,y+.093,z+.073*q,.028,.056,RIM,METAL,6)
        m.beam((-1.941,.19,q*1.351),(.101,6.917,q*1.031),.179,OXIDE,IRONWORK)
        m.beam((1.973,.211,q*1.367),(1.488,6.926,q*1.04),.153,FERRO,IRONWORK)
        for j,y in enumerate((2.168,5.394,6.897)):
            m.box(.461,y,q*1.299,2.704,.107,.512,LEAD,METAL)
            if j<2:rail(m,(-.881,y+.052,q*1.542),(1.78,y+.052,q*1.542),.406)
            for x in (-.587,.749,1.53):
                m.beam((x,y-.384,z),(x,y-.063,q*1.417),.055,FERRO,IRONWORK)
        # Axle bearings, two synchronized sheaves, cage and return ropes.
        m.box(.499,6.919,z,2.413,.237,.193,RUST,IRONWORK)
        m.box(.469,7.111,z,.589,.328,.264,FERRO,IRONWORK)
        m.rod((.469,7.313,z-.147),(.469,7.313,z+.148),.137,RIM,METAL,13)
        m.rotor('annex_capstan',.469,7.313,.584*q,.451,0,1.178)
        for x in (-.51,1.443):rodline(m,(x,2.669,.584*q),(x,7.343,.584*q),.021,SOOT)
        for y in (2.162,5.337,6.933):
            m.box((q*1.011)+.49,y,0,.131,.141,2.391,RUST,IRONWORK)
    m.rod((.469,7.313,-1.211),(.469,7.313,1.211),.096,FERRO,METAL,12)
    m.box(.466,2.648,0,2.093,.118,1.446,FERRO,METAL)
    m.add_prop('pit_tub',.491,2.706,0,0,.947)
    rungs(m,1.902,.601,.07,6.982,.312)
    for q in EDGES:
        m.box(.517,.649,1.114*q,1.912,.772,.108,OAK,TIMBER)
        warrant(m,.496,.693,1.127*q,'coal',.71)
        utility(m,1.468,1.716,q,0 if q>0 else pi,.733)
    # Caged anti-spark lantern on a weather vane.
    m.cyl(-.557,6.929,-1.112,.031,1.418,FERRO,METAL,6)
    m.cyl(-.557,8.274,-1.112,.102,.201,'ee963d',BEACON,8)
    m.cyl(-.557,8.477,-1.112,.15,.127,FERRO,METAL,8,.031)
    m.glow(-.557,8.378,-1.111,1.388,.627)
    return m


def camp(work=False):
    """Canvas survey office with a sheet-iron field stove and chart table."""
    m=Pattern('surveystage' if work else 'fieldoffice')
    m.box(0,-.094,0,4.458,.215,3.697,'887252',GRAVEL,bottom=False)
    for j in range(18):
        z=-1.423+.164*j
        m.box(-.418,.092,z,3.146,.101,.156,tint(ASH,.739+.087*(j%4)),TIMBER)
    with m.at(-.417,.142,-.26):
        for q in EDGES:
            z=q*1.028
            m.cyl(0,0,z,.056,2.288,OAK,TIMBER,7,.047)
            for s in EDGES:
                m.beam((0,2.071,z),(s*1.193,1.218,z),.08,OAK,TIMBER)
                m.box(1.199*s,.617,z,.071,1.235,.079,OAK,TIMBER)
                h._pipe(m,[(1.202*s,1.216,z),(1.589*s,.131,z+.276*q),(1.538*s,-.043,z+.31*q)],.016,CORD,TIMBER,5)
                m.cyl(1.576*s,-.128,z+.277*q,.039,.323,WOOD,TIMBER,6)
            if not work:
                m.face([(-1.161,1.186,z),(0,2.038,z),(1.161,1.186,z)],'bdb498',PLASTER,(0,0,q))
                if q<0:
                    m.box(0,.601,z,2.282,1.231,.053,'a9997a',PLASTER)
                else:
                    for s in EDGES:
                        m.face([(s*.613,.019,z),(s*.294,1.201,z),(s*1.161,1.201,z),
                                (s*1.161,.018,z)],'b6a17a',PLASTER,Z)
                        m.face([(s*.627,.047,z+.022),(s*.283,1.196,z+.025),
                                (s*.732,.906,z+.152)],'ab8e65',PLASTER,Z)
        m.box(0,2.061,0,.083,.079,2.416,ASH,TIMBER)
        for s in EDGES:
            if not work:
                m.box(s*1.164,.599,0,.054,1.183,2.021,'b19e77',PLASTER)
                with m.at(x=s*1.177,rot=s*pi/2):
                    h._sash(m,0,.731,.036,.817,.533,True,OAK,2,0,2)
            for j in range(7):
                if work and j>2:continue
                a,b=-1.141+j*.329,-1.141+(j+1)*.329
                for k in range(3):
                    def pt(t,z):return (1.303*s*t,2.101-.916*t-.051*sin(t*pi),z)
                    v=[pt(k/3,a),pt((k+1)/3,a),pt((k+1)/3,b),pt(k/3,b)]
                    m.face(v,tint('b7ac8e',.932+.069*(j%2)),PLASTER,Y)
                    m.face(v,'846c53',PLASTER,(0,-1,0))
                    m.beam(v[0],v[1],.024,'8c7b57',TIMBER)
        if not work:
            # Writing table and instrument atop a brass tripod.
            m.box(0,.481,.297,1.146,.097,.583,ASH,TIMBER)
            for x in (-.463,.463):
                m.box(x,.226,.298,.094,.45,.484,OAK,TIMBER)
            m.box(-.171,.543,.321,.514,.021,.347,HONEY,PLASTER)
            m.box(.777,.608,-.452,.462,1.196,.761,'534b3b',TIMBER)
            h._gaslight(m,0,1.921,.586,.909)
            m.glow(0,1.664,.587,2.039,.877)
            m.cyl(-.869,.048,-.411,.234,.619,FERRO,IRONWORK,11)
            m.cyl(-.869,.658,-.411,.066,2.091,LEAD,METAL,10)
            for i in (1.533,2.519,2.701):m.cyl(-.869,i,-.411,.092,.057,RIM,METAL,9)
            m.flue(-.869,2.741,-.411,.121,.441)
    for j in range(3):crate(m,1.68,.025,-1.243+.438*j,.423,.377,.374,.154*j)
    if not work:
        with m.at(1.377,.024,1.043,.536):
            for i in range(3):
                a=TAU*i/3
                m.beam((.359*cos(a),0,.359*sin(a)),(0,.998,0),.051,ASH,TIMBER)
            m.cyl(0,.972,0,.187,.066,RIM,METAL,12)
            m.box(0,1.149,0,.187,.213,.073,FERRO,METAL)
            m.rod((0,1.182,-.311),(0,1.337,.392),.069,BRASS,BRASSWORK,12,.088)
            m.rod((0,1.336,.391),(0,1.347,.443),.113,FERRO,IRONWORK,12)
            m.rod((0,1.347,.443),(0,1.351,.458),.093,SASH,ICE,12)
        old._flag(m,-1.842,.13,1.313,3.698,OXIDE)
        m.add_prop('harbor_cases',-.969,.164,1.057,-.138,.864)
        m.add_prop('harbor_cask',-1.457,.154,1.049,.109,.784)
    else:
        for i in range(4):
            m.box(.227,.182+i*.096,1.153,1.249,.083,.303,ASH,TIMBER)
        m.add_prop('harbor_cask',-.118,.146,-.271)
    lamp_standard(m,.678,.058,1.487,.742)
    return m


def _drum(m):
    """Repairs follow the original fourteen-bay masonry and floor radii."""
    for a,b,y,t,c,k in [(0,3.266,-.281,.381,'817464',STONE),(0,3.432,.319,.569,LIME,PLASTER),
                        (.472,3.106,.572,.624,'877967',TARMAC),(.464,.588,.617,.661,BRASS,BRASSWORK)]:
        old._course(m,a,b,y,t,c,k,42)
    for n,r in enumerate((.982,1.21,1.765,2.257)):
        old._course(m,r-.024,r,.624,.638,RIM if n%2 else GREEN,BRASSWORK,42)
    for j in range(24):
        a=TAU*j/24
        m.beam(old._polar(1.763,a,.638),old._polar(2.229,a,.638),.026,RIM,BRASSWORK,.019)
    w=2*2.947*math.tan(pi/14)
    for i in range(14):
        a=i*TAU/14
        with m.at(rot=a):
            brick=tint('934f39',(.907,.945,.991,.831)[i%4])
            if i:
                # Keep the core strictly between the two recessed glazing planes.
                m.box(0,1.866,2.817,w-.021,2.529,.085,brick,MASONRY,.711)
                with m.at(0,.612,2.957):
                    h._opening(m,w,2.491,.352,.666,1.691,brick,i%3!=1,False,LIME,.089,10)
                with m.at(0,.612,2.681,pi):
                    h._opening(m,w,2.479,.352,.666,1.691,brick,i%3!=1,False,LIME,.083,8)
                # Dressed piers and shallow limestone bands.
                for y,t,z,d,c in [(.753,.237,2.841,.431,SAND),(1.187,.14,2.844,.404,HONEY),
                                  (2.912,.113,2.861,.424,LIME)]:
                    m.box(0,y,z,w+.046,t,d,c,PLASTER)
            else:
                with m.at(0,.616,2.972):
                    h._opening(m,w,2.519,.512,.031,1.666,'80402f',True,True,HONEY,.102,11,True)
                m.box(0,.472,3.276,1.597,.206,.447,LIME,STONE)
                for j in range(4):
                    m.box(0,.569-j*.139,3.123+j*.252,1.657+j*.073,.14,.364,LIME,STONE)
            with m.at(rot=pi/14):
                m.box(0,1.784,2.97,.208,2.528,.263,tint(brick,1.237),MASONRY)
                for y,t,b,c in [(.768,.274,.281,SAND),(.966,.098,.249,LIME),(2.602,.131,.246,LIME),
                                (2.876,.114,.293,HONEY),(2.968,.103,.359,LIME)]:
                    m.box(0,y,3.007,b,t,.307,c,PLASTER)
                if i in (0,3,6,9,11,13):utility(m,0,2.319,3.119,0,.957)
                if i in (1,4,8,12):downspout(m,.149,3.097,.52,2.91)
        for j in range(6):
            with m.at(rot=a+(j-2.5)*TAU/84):
                m.box(0,3.058,3.093,.114,.113,.149,HONEY,PLASTER)
    for r,y,t,c,k in [(3.136,3.004,.074,SAND,STONE),(3.196,3.126,.122,HONEY,PLASTER),
                      (3.226,3.237,.091,GREEN,ROOF),(3.143,3.317,.108,FERRO,IRONWORK),
                      (3.071,3.407,.049,RIM,BRASSWORK)]:
        old._course(m,2.393,r,y,y+t,c,k,56)
    # Open toothed ring on which the new shutters ride.
    for j in range(78):
        with m.at(rot=TAU*j/78):
            m.box(0,3.359,3.161,.087,.064,.099,'a47e43',BRASSWORK)


def _shutters(m):
    """Hemisphere parameterised about X, so the opening is a true parallel slot."""
    radius=2.979
    sill=3.458
    edge=math.asin(.719/radius)
    rng=random.Random(79411)
    def dome(a,b,s=1,r=radius):
        return (s*r*sin(a),sill+r*cos(a)*sin(b),r*cos(a)*cos(b))
    def arch(a0,a1,b0,b1,s,colour,inside=False):
        r=radius-(.063 if inside else 0.)
        corners=[dome(a,b,s,r) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
        n=sub(dome((a0+a1)/2,(b0+b1)/2,s),(0,sill,0))
        m.face(corners,colour if not inside else '445554',ROOF,scale(n,-1 if inside else 1))
    for s in EDGES:
        n=10
        for i in range(n):
            a=edge+(pi/2-edge)*i/n
            u=edge+(pi/2-edge)*(i+1)/n
            for j in range(24):
                b,v=pi*j/24,pi*(j+1)/24
                col=blend('34554f','668b7d',.32+.188*sin(j*1.819)+.117*rng.random())
                col=tint(col,.823+.079*rng.random()+.138*cos(a))
                arch(a,u,b,v,s,col)
                arch(a,u,b,v,s,col,True)
                p,q=dome(a,b,s,radius+.012),dome(a,v,s,radius+.012)
                m.beam(p,q,.033 if i else .076,RIM if not i else MOSS,METAL,.031)
                if not j%4:
                    m.beam(p,dome(u,b,s,radius+.015),.037,GREEN,METAL)
                if i==0:
                    m.face([p,q,dome(a,v,s,radius-.064),dome(a,b,s,radius-.064)],RIM,BRASSWORK,(-s,0,0))
                    m.beam(dome(a,b,s,radius+.068),dome(a,v,s,radius+.068),.064,FERRO,IRONWORK)
                    if j<13:
                        # Raised shutter margins, bronze cap, exposed carriage wheels.
                        m.beam(dome(a+.043,b,s,radius+.029),dome(a+.043,v,s,radius+.029),
                               .116,'587b73',ROOF,.074)
                        if j%3==1:
                            p=dome(a+.057,b,s,radius+.082)
                            m.rod(add(p,(-.037,0,0)),add(p,(.037,0,0)),.073,RIM,BRASSWORK,9)
        # Rear infill stops just beyond the zenith.
        for i in range(3):
            for j in range(13,24):
                a,u=edge*i/3,edge*(i+1)/3
                b,v=pi*j/24,pi*(j+1)/24
                arch(a,u,b,v,s,'4e7067')
                arch(a,u,b,v,s,'414b46',True)
                if j==13:
                    m.beam(dome(a,b,s),dome(u,b,s),.087,RIM,BRASSWORK)
    for j in range(24):
        a=pi*j/24
        for s in EDGES:
            p,q=dome(edge,a,s),dome(edge,a+pi/24,s)
            m.beam(sub(p,(0,.031,0)),sub(q,(0,.031,0)),.061,SEA,METAL)
    # Small external brass polars cap the two trunnions.
    for s in EDGES:
        with m.at(rot=s*pi/2):
            h._profile(m,0,sill,2.916,.196,.131,16,FERRO,IRONWORK)
            h._profile(m,0,sill,3.029,.113,.073,14,BRASS,BRASSWORK)


def _refractor(m):
    """Extension to pass_plate_found. Its back end sits on the old lens cell."""
    elev=.626
    def pt(t,x=0,y=0):return (x,2.344+t*sin(elev)+y*cos(elev),t*cos(elev)-y*sin(elev))
    for a,b,r,r1,c,k in [(1.736,1.873,.396,.417,FERRO,IRONWORK),(1.854,2.256,.387,.349,RIM,BRASSWORK),
                         (2.239,3.741,.357,.401,'b98b40',BRASSWORK),(3.706,4.499,.428,.448,SEA,ENAMEL),
                         (4.463,4.736,.483,.492,FERRO,IRONWORK),(4.712,4.808,.513,.513,GOLD,BRASSWORK),
                         (4.796,4.832,.438,.437,CAULK,PLAIN),(4.815,4.859,.38,.331,'274b56',ICE)]:
        m.rod(pt(a),pt(b),r,c,k,26,r1)
    for j in range(28):
        def glass(idx,f):
            t=TAU*idx/28
            return pt(4.866+.038*(1-f*f),.348*f*sin(t),.348*f*cos(t))
        a=TAU*(j+.5)/28
        m.face([glass(j,1),glass(j+1,1),glass(j,0)],
               tint('375f68',1+.33*cos(a)),ICE,(0,sin(elev),cos(elev)),(.66,.66,1.001))
        if j in (1,2,3,4,17,18):
            m.face([glass(j,.81),glass(j+1,.81),glass(j+1,.692),glass(j,.692)],'95b7b5',ICE,
                   (0,sin(elev),cos(elev)))
    for j,t in enumerate((1.92,2.327,2.401,2.986,3.511,3.691,4.03,4.472,4.582)):
        m.rod(pt(t),pt(t+.051),.406+.011*j,RIM if j in (1,4,6) else FERRO,BRASSWORK,22)
    for s in EDGES:
        m.rod(pt(1.792,s*.326,.314),pt(4.368,s*.326,.314),.032,'a27841',BRASSWORK,8)
        for t in (2.096,4.287):
            m.beam(pt(t,s*.326,.308),pt(t,s*.196,.211),.063,FERRO,METAL)
    # Finder, focusing rack and exposed knurled knob.
    m.rod(pt(2.052,.213,.491),pt(4.103,.213,.491),.076,SEA,ENAMEL,10,.107)
    for t in (2.111,3.916):
        m.beam(pt(t,.168,.226),pt(t,.213,.499),.068,FERRO,METAL)
        m.rod(pt(t,.213,.491),pt(t+.062,.213,.491),.125,RIM,BRASSWORK,11)
    m.rod(pt(3.988,.211,.491),pt(4.13,.211,.491),.139,FERRO,METAL,10)


def observatory(work=False):
    m=Pattern('domestage' if work else 'meridian')
    if work:
        for i in [-3,-2,-1,1,2,3]:
            with m.at(rot=i*.456):
                with m.at(z=3.209):scaffold(m,1.535,.419,3,.833,1.261)
                m.beam((0,3.793,3.318),(0,4.523,2.689),.087,ASH,TIMBER)
        for side in EDGES:
            with m.at(rot=side*.773):
                m.cyl(0,0,3.68,.087,6.819,OAK,TIMBER,8,.063)
                m.box(0,6.688,3.114,.116,.136,1.794,ASH,TIMBER)
                rodline(m,(0,6.689,2.316),(0,3.389,2.316),.017,FERRO)
        return m
    _drum(m)
    with m.at(rot=-.49):
        _shutters(m)
        _refractor(m)
    for side in EDGES:
        railworks._lamp(m,.991*side,.665,4.067,.822)
        m.glow(.991*side,1.057,4.067,1.567,.612)
        with m.at(rot=side*1.614):
            m.box(0,.634,3.509,.541,1.174,.433,SEA,PAINTED)
            m.box(0,1.247,3.475,.68,.09,.581,SAND,STONE)
            handwheel(m,0,.853,3.826,.186)
            m.cyl(0,1.243,3.49,.103,1.532,FERRO,IRONWORK,9)
            m.beam((0,2.769,3.491),(0,3.347,3.128),.124,LEAD,IRONWORK)
            wheel(m,0,2.812,3.496,.312,6,'9d7a3e',FERRO)
    return m


def bridge_to_rotunda():
    """A braced timber landing curving between the two existing gate piers."""
    m=Pattern('transit')
    # Ground falls away sharply beneath the records room. Short masonry
    # corbels are continued by stone-capped pairs of timber piles.
    m.box(.91,5.151,-7.886,.903,.354,.91,'887862',STONE)
    for j in range(6):
        m.box(.917,5.36,-8.19+j*.141,.943,.104,.134,tint(ASH,.72+.057*(j%3)),TIMBER)
    rail(m,(.493,5.407,-8.127),(.493,5.407,-7.638),.587)
    corners=[((.492,-7.374),(1.331,-8.099)),
             ((1.367,-7.098),(1.564,-7.927)),
             ((2.292,-6.914),(2.488,-7.723)),
             ((3.568,-6.656),(3.464,-7.518)),
             ((4.412,-7.232),(3.997,-7.729)),
             ((4.816,-7.409),(4.323,-7.971))]
    def pt(i,s,y=5.402):
        a,b=corners[i][s]
        return (a,y,b)
    for j in range(1,len(corners)):
        # Triangle fans and independent planks follow the timber stringers.
        p,q=pt(j-1,0),pt(j-1,1)
        r,t=pt(j,0),pt(j,1)
        n=max(2,round(max(math.dist(p,r),math.dist(q,t))/.156))
        for k in range(n):
            a,b=(k+.028)/n,(k+.967)/n
            top=[mix(p,r,a),mix(p,r,b),mix(q,t,b),mix(q,t,a)]
            m.face(top,tint(ASH,.702+.068*((j+k)%4)),TIMBER,Y)
            m.beam(add(top[0],(0,-.042,0)),add(top[-1],(0,-.042,0)),.032,OAK,TIMBER,.084)
        for s in [0,1]:
            m.beam(pt(j-1,s,5.303),pt(j,s,5.303),.086,OAK,TIMBER,.184)
            if j==len(corners)-1:continue
            rail(m,pt(j-1,s),pt(j,s),.518,FERRO,1)
            x,y,z=pt(j,s)
            m.cyl(x,y+.493,z,.045,.071,RIM,BRASSWORK,8,.022)
            if j<4:
                m.box(x,4.519,z,.113,1.669,.107,WOOD,TIMBER)
                m.box(x,5.194,z,.135,.086,.12,FERRO,IRONWORK)
                m.beam(pt(j,s,4.636),pt(j,1-s,5.249),.067,WOOD,TIMBER)
                if j>1:m.beam(pt(j,s,4.797),pt(j-1,s,5.252),.069,OAK,TIMBER)
    lamp_standard(m,.57,5.414,-7.492,.677)
    m.walk((1.146,5.409,-7.616),(3.374,5.409,-7.169))
    return m


def records(work=False):
    """Separate recording room in the old crew clearing beside the instrument."""
    m=Pattern('paperstage' if work else 'recordroom')
    _garden_plinth(m,3.381,3.037)
    if work:
        m.box(0,.544,-.133,2.816,1.088,2.376,RUSSET,MASONRY)
        with m.at(z=.981):scaffold(m,3.004,.461,2)
        return m
    w,d=2.796,2.329
    with m.at(z=-.176):
        m.box(0,1.036,0,w-.166,2.033,d-.138,'87513c',MASONRY)
        for s in EDGES:
            with m.at(x=w*.5*s,rot=s*pi/2):
                rows(m,0,0,0,d,2.163,2,'934939',True)
                downspout(m,.921,.116,.14,2.129)
            with m.at(z=s*d*.5,rot=pi if s<0 else 0):
                if s>0:
                    for j in (-1,0,1):
                        with m.at(j*.93,0,0):
                            h._opening(m,.932,2.16,.283 if j else .352,.368 if j else .116,
                                       1.398,'954e36',j!=1,j==0,LIME,.069,8)
                    utility(m,-.492,1.587,.007,0,.743)
                    utility(m,.492,1.587,.007,0,.743)
                else:rows(m,0,0,0,w,2.163,3,'934939')
                m.box(0,2.011,.064,w+.18,.094,.168,LIME,PLASTER)
                h._frieze(m,0,1.932,.117,w-.22,.17,.144)
        h._rect_hip(m,2.079,2.863,3.091,2.608,1.702,1.106,GREEN,ROOF,8)
        m.box(0,2.833,0,1.786,.141,1.13,SEA,PAINTED)
        m.cyl(0,2.922,0,.447,.179,RIM,METAL,14,.269)
        m.cyl(0,3.087,0,.125,.57,FERRO,METAL,9)
        # Armillary meridians and an oblique ecliptic over the transcription desk.
        with m.at(y=3.687):
            for angle in [0,1.21]:
                with m.at(rot=angle):loop(m,0,0,0,.514,.034,GOLD,BRASSWORK,26)
            for j in range(26):
                def pt(i):
                    a=TAU*i/26
                    return (.59*cos(a),.21*sin(a),.556*sin(a))
                m.beam(pt(j),pt(j+1),.046,SEA,ENAMEL)
            m.cyl(0,-.153,0,.127,.283,RIM,BRASSWORK,10)
            m.cyl(0,-.523,0,.021,1.226,GOLD,BRASSWORK,7)
        h._stack(m,-.987,2.186,-.446,.998,.389,.348,OXIDE,1)
        m.flue(-.987,3.489,-.446,.103,.374)
    return m


def library():
    return [fn(stage) for fn in (pitshop,pithead,camp,observatory,records) for stage in (True,False)]
