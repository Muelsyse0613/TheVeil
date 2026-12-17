"""Ironpine. A working hillside colliery and a surveyed township in the cut below.

Coordinates are in the same metre scale as the lights and railway stock. The
winding sheaves are separate objects, so their axle stays put during animation.
All stochastic dressing has fixed local seeds. No external data is required.
"""
from forge import *
from places import Place, ramp, hill
import heritage as h

COAL='21282b'
JET='172125'
PITCH='313638'
RUST='894836'
CINNABAR='a84f35'
STEEL_BLUE='46595c'
BOLT='959184'
PINE='785038'
OAK='906848'
ASH='b08b65'
GREEN='33554e'
MOSS='525646'
SAND='d0b990'
BUFF='b0a082'
SHALE='50524d'
HEATHER='8d805f'
FLOOR=5.15
WINDS=(-8.90,FLOOR,-8.80)
SHEAVES=tuple((WINDS[0],FLOOR+10.4,WINDS[2]+z) for z in (-.67,.67))


def _guard(m,a,b,high=.494,spacing=.893,col=STEEL_BLUE,skip=0):
    n=max(1,round(math.dist(a,b)/spacing))
    for i in range(skip,n+1):
        pt=mix(a,b,i/n)
        m.beam(pt,add(pt,(0,high+.021,0)),.033,col,IRONWORK)
    for off in (high*.51,high):
        y=(0,off,0)
        m.beam(add(a,y),add(b,y),.028,col,IRONWORK)


def _rungs(m,x,z,y0,y1,w=.367,c=IRON):
    for s in (-1,1):
        m.box(x+s*w/2,(y0+y1)*.5,z,.035,y1-y0+.061,.047,c,IRONWORK)
    count=round((y1-y0)/.179)
    for j in range(count):
        y=y0+(y1-y0)*(j+.5)/count
        m.box(x,y,z,w+.022,.023,.037,STEEL_BLUE,METAL)


def _girder(m,a,b,width,depth,web=RUST):
    """Rolled I-section with parallel flanges, for planar and raking members."""
    v=unit(sub(b,a))
    u=unit(cross(Z,v))
    mid=scale(sub(b,a),.5)
    center=mix(a,b,.5)
    m.prism(center,scale(u,depth*.49),mid,(0,0,width*.112),tint(web,.75),IRONWORK)
    for s in (-1,1):
        m.prism(add(center,scale(u,s*depth*.475)),scale(u,.053*depth),mid,(0,0,width*.5),web,METAL)


def _cog(m,a,b,r,thickness,c,n=40):
    """Turned rim about local Z with a hollow web."""
    a,b=sorted((a,b))
    for j in range(n):
        u,v=TAU*j/n,TAU*(j+1)/n
        def P(angle,r,z):return (r*cos(angle),r*sin(angle),z)
        for z,s in ((a,-1),(b,1)):
            m.face([P(u,r,z),P(v,r,z),P(v,r-thickness,z),P(u,r-thickness,z)],c,METAL,(0,0,s))
        normal=(cos((u+v)/2),sin((u+v)/2),0)
        for radius,s in ((r,1),(r-thickness,-1)):
            m.face([P(u,radius,a),P(v,radius,a),P(v,radius,b),P(u,radius,b)],tint(c,.83),METAL,scale(normal,s))


def sheave():
    m=Mesh('pit_sheave')
    # Twin lips leave a real groove for the winding rope. The spoke ends
    # fork into the inner rim, with bronze caps at the journal boxes.
    _cog(m,-.095,.095,1.238,.124,CINNABAR,56)
    for s in (-1,1):
        _cog(m,.051*s,.101*s,1.282,.061,PITCH,56)
        _cog(m,.095*s,.113*s,1.164,.053,RUST,48)
        m.rod((0,0,.083*s),(0,0,.159*s),.221,RUST,METAL,20,.173)
        m.rod((0,0,.158*s),(0,0,.217*s),.149,'ae874b',BRASSWORK,18,.121)
    h._profile(m,0,0,-.11,.235,.22,22,CINNABAR,METAL)
    for j in range(12):
        a=TAU*j/12
        pt=lambda r,t=0,z=0:(r*cos(a)-t*sin(a),r*sin(a)+t*cos(a),z)
        m.beam(pt(.208),pt(.858),.072,CINNABAR,METAL,.074)
        for s in (-1,1):
            m.beam(pt(.706),pt(1.117,.131*s),.044,CINNABAR,METAL,.066)
            for t in (-1,1):
                m.rod(pt(1.147,.134*t,.111*s),pt(1.147,.134*t,.132*s),.023,BOLT,METAL,6)
    return m


def _headframe():
    m=Mesh('pit_frame')
    # The cage slides vertically on the eastern pair of legs. The two raking
    # stays take tension from the winding house to the west.
    def brace(y,z):
        return (-4.69+(y-.34)*.403,y,z)
    for s in (-1,1):
        z=1.194*s
        for x in (-4.69,-.81,1.889):
            m.box(x,.207,z,.688,.414,.638,'706658',STONE)
            m.box(x,.401,z,.582,.123,.533,BUFF,PLASTER)
            m.box(x,.486,z,.539,.071,.458,JET,IRONWORK)
            for i in (-1,1):
                for j in (-1,1):
                    m.cyl(x+i*.199,.499,z+j*.173,.038,.062,BOLT,METAL,6)
        _girder(m,brace(.475,z),brace(10.13,z),.262,.313,CINNABAR)
        for x in (-.81,1.889):
            _girder(m,(x,.49,z),(x,10.133,z),.213,.235,RUST)
        # Horizontal rails and diagonals between the three major chords.
        floors=(.636,2.733,4.562,6.359,8.145,9.909)
        for j,y in enumerate(floors):
            m.box(.539,y,z,2.761,.156,.171,RUST,IRONWORK)
            if j<5:m.beam(brace(y,z),(-.81,y,z),.141,RUST,IRONWORK)
            for x in (-.81,1.889):
                m.box(x,y,z+s*.116,.317,.313,.044,CINNABAR,METAL)
                for i in (-1,1):
                    for t in (-1,1):
                        m.box(x+i*.093,y+t*.088,z+s*.144,.037,.037,.031,BOLT,METAL)
            if j<1:continue
            y0=floors[j-1]
            if j>1:
                m.beam((-.81,y0,z-.044),(1.889,y,z-.044),.093,'784137',IRONWORK)
                m.beam((-.81,y,z+.044),(1.889,y0,z+.044),.093,RUST,IRONWORK)
            if j<=4:
                m.beam(brace(y0,z),(-.81,y,z),.115,RUST,IRONWORK)
                if j<4:m.beam(brace(y,z+.076),(-.81,y0,z+.076),.08,STEEL_BLUE,IRONWORK)
        # Open cages and a safety rail on the landing galleries.
        for j,y in enumerate((2.745,6.382,9.885)):
            z0=s*(1.49 if j<2 else 1.611)
            m.box(.442,y,z0,3.611,.093,.583 if j<2 else .787,STEEL_BLUE,IRONWORK)
            a=s*(1.752 if j<2 else 1.97)
            _guard(m,(-1.34,y+.036,a),(2.2,y+.036,a))
            for x in (-1.18,-.164,.852,1.91):
                m.beam((x,y-.49,z),(x,y-.046,a),.073,RUST,IRONWORK)
            for x in (-1.322,2.211):
                m.box(x,y,s*.637,.267,.093,1.275,STEEL_BLUE,IRONWORK)
        # Open lattice between headstock and cage.
        for x in (-.81,1.889):
            for y,y1 in zip(floors[1:],floors[2:]):
                m.beam((x+s*.038,y,-z),(x+s*.038,y1,z),.068,PITCH,IRONWORK)
        if s==1:
            for i in range(3):m.box(-.828,2.703+i*2.21,0,.14,.12,2.572,RUST,IRONWORK)
        # Carrying beams and axle bearing seats.
        m.box(0,10.012,z,3.143,.311,.221,STEEL_BLUE,IRONWORK)
        m.box(0,10.163,z,.741,.112,.371,JET,METAL)
        m.box(0,10.263,z,.436,.215,.334,RUST,METAL)
        m.rod((0,10.4,z-.15),(0,10.4,z+.15),.183,'96794e',BRASSWORK,16)
        m.rod((0,10.4,z+.144*s),(0,10.4,z+.211*s),.146,JET,METAL,16,.102)
        for x in (-.243,.243):m.cyl(x,10.212,z,.048,.09,BOLT,METAL,6)
        for x in (-1.327,2.211):
            m.box(x,10.055,z*.5,.18,.162,1.184,STEEL_BLUE,IRONWORK)
        # Winding ropes tangent to the rotating wheels and hanging down the shaft.
        z=.67*s
        v=unit((-5.9,-6.8,0))
        u=1.248/hypot(5.9,6.8)
        radial=add(scale(v,u),scale((v[1],-v[0],0),sqrt(1-u*u)))
        end=add((0,10.4,z),scale(radial,1.248))
        m.rod((-5.993,3.483,z),end,.029,JET,IRONWORK,7)
        m.rod((1.248,.393,z),(1.248,10.4,z),.031,PITCH,IRONWORK,7)
        m.rod((.827,.663,z),(1.659,.663,z),.054,IRON,METAL,7)
        m.box(1.248,2.357,1.026*s,.133,4.697,.139,JET,IRONWORK)
    _rungs(m,-.81,1.881,.237,10.349)
    _rungs(m,.106,-1.838,2.781,9.932)
    m.rod((0,10.4,-1.419),(0,10.4,1.419),.085,BOLT,METAL,16)
    # Half-closed balustrade around shaft mouth, timber cage guides, pit bell.
    m.box(.617,.105,0,2.651,.21,2.429,'57534a',STONE)
    m.box(.791,.213,0,1.958,.046,2.071,'111a1c',PLAIN)
    for z in (-1.12,1.12):
        m.box(.638,.631,z,2.566,.748,.103,PINE,TIMBER)
        for x in (-.563,.264,1.092,1.849):m.box(x,.729,z,.09,1.043,.157,STEEL_BLUE,METAL)
        m.box(.644,1.23,z,2.61,.083,.16,'936d42',BRASSWORK)
    for x in (-.844,1.887):
        m.box(x,2.749,0,.186,.221,2.529,STEEL_BLUE,METAL)
    for x in (-.46,1.47):
        h._gaslight(m,x,2.683,1.616,1.04)
    m.cyl(1.875,10.08,-1.236,.042,2.47,BRASS,BRASSWORK,8,.025)
    m.cyl(1.875,12.378,-1.236,.126,.232,'e78041',BEACON,8,.102)
    m.cyl(1.875,12.609,-1.236,.152,.085,STEEL_BLUE,METAL,8,.025)
    return m


def _winder():
    """Steam winding house. Open inspection bay at the flywheel, louvred
    ridge vent, cables through paired fairleads in the eastern gable."""
    m=Mesh('pit_winder')
    m.box(0,.132,0,6.744,.264,4.745,'776954',STONE)
    m.box(0,2.336,-.543,6.327,4.376,3.057,'8f4933',MASONRY)
    m.box(0,4.137,1.464,6.327,.832,1.422,'874534',MASONRY)
    m.box(0,2.082,1.371,4.056,3.541,.69,'443e36',STONE)
    for s in (-1,1):
        # Deep bays to the main elevation and exposed stone piers.
        with m.at(0,0,s*2.247,0 if s==1 else pi):
            for j in (-2,-1,0,1,2):
                x=1.28*j
                if s>0 and abs(j)<2:continue
                with m.at(x,0,0):
                    h._opening(m,1.28,4.529,.414,.619,3.37,'904737',j not in (-1,2),trim='ad8c66',count=10,large=True)
            for j in (-2.5,-1.5,1.5,2.5):
                x=j*1.28
                m.box(x,2.248,-.123,.303,4.485,.434,BRICK,MASONRY)
                for y,dy in ((.38,.388),(.605,.082),(3.321,.143),(4.19,.104)):
                    m.box(x,y,-.111,.371,dy,.496,BUFF,PLASTER)
            if s>0:
                m.box(0,4.112,-.031,3.943,.786,.066,BRICK,MASONRY)
                m.box(0,3.716,0,4.183,.218,.223,JET,IRONWORK)
                for j in range(4):
                    h._sash(m,(j-1.5)*.877,4.059,.019,.699,.317,True,BUFF,2,0,0)
                for x in (-1.787,1.787):
                    m.box(x,2.046,.024,.154,3.467,.163,STEEL_BLUE,IRONWORK)
                    m.beam((x,2.985,.036),(.626*x,3.631,.036),.092,RUST,METAL)
            m.box(0,4.371,.012,6.724,.094,.275,BUFF,STONE)
            m.box(0,4.483,.028,6.843,.122,.368,'d1a675',PLASTER)
            h._frieze(m,0,4.249,.129,6.513,.198,.184)
        with m.at(3.272*s,0,0,s*pi/2):
            m.box(0,2.251,-.091,4.437,4.524,.178,'974c38',MASONRY)
            m.face([(-2.239,4.496,0),(2.239,4.496,0),(0,5.775,0)],BRICK,MASONRY,Z)
            if s==1:
                with m.at(0,.241,.019):h._sliding_door(m,1.492,1.967,GREEN)
                for x in (-.67,.67):
                    m.box(x,3.636,.027,.693,.728,.067,STEEL_BLUE,IRONWORK)
                    h._profile(m,x,3.635,.041,.284,.079,14,PITCH,IRONWORK)
                    h._profile(m,x,3.635,.122,.211,.015,14,'141918')
                    for t in (-1,1):
                        m.rod((x+t*.195,3.458,.159),(x+t*.195,3.821,.159),.059,BOLT,METAL,8)
                        m.rod((x-.189,3.632+t*.189,.158),(x+.189,3.632+t*.189,.158),.057,BOLT,METAL,8)
            for x in (-1.606,1.606):
                h._sash(m,x,1.642,.015,.525,1.786,True,'aa8b61',1,2,1)
                h._sash(m,x,3.626,.015,.508,.829,True,BUFF,1,1,0)
            m.box(0,4.379,.044,4.64,.143,.149,BUFF,PLASTER)
            for t in (-1,1):m.beam((t*2.313,4.513,.074),(0,5.83,.074),.126,BUFF,PLASTER)
            h._porthole(m,0,4.915,.051,.295,True)
    m.roof(0,4.533,0,6.954,1.374,4.915,'3c494f',0,.119,SLATES)
    for t in (-1,1):
        for s in (-1,1):
            m.beam((s*3.44,4.556,t*2.427),(s*3.44,5.957,0),.119,PITCH,METAL)
        for j in range(11):
            x=(j-5)*.619
            m.beam((x,4.551,2.452*t),(x,5.916,0),.032,'5e6a69',METAL)
        h._pipe(m,[(3.21*t,.193,2.429),(3.21*t,4.393,2.429),(3.21*t,4.448,2.491)],.049,GREEN,METAL,7)
    m.box(0,5.886,0,3.861,.568,.811,OAK,TIMBER)
    for s in (-1,1):
        for j in range(4):
            m.box(0,5.843+.081*j,.43*s,3.777,.044,.119,STEEL_BLUE,METAL)
        for x in (-1.814,-.622,.622,1.814):m.box(x,5.942,.475*s,.054,.432,.061,IRON,IRONWORK)
    m.roof(0,6.118,0,4.097,.31,1.105,'53776b',.271,.092,ROOF)
    # Corliss steam engine and flywheel in the inspection bay.
    m.box(0,.453,1.979,3.582,.432,.882,'5f574c',STONE)
    m.box(0,.682,1.982,3.592,.119,.943,STEEL_BLUE,IRONWORK)
    with m.at(.418,1.955,2.073):
        _cog(m,-.151,.142,1.154,.121,RUST,42)
        _cog(m,.141,.159,1.161,.061,BOLT,42)
        for j in range(12):
            a=TAU*j/12
            m.rod((.089*cos(a),.089*sin(a),0),(1.059*cos(a),1.059*sin(a),0),.061,CINNABAR,METAL,7,.033)
        for r,z,c in ((.251,.22,RUST),(.153,.312,BRASS),(.075,.343,JET)):
            h._profile(m,0,0,-.35,r,z+.35,16,c,METAL)
        m.box(.074,-.937,.223,.303,.673,.183,RUST,METAL)
        m.rod((.095,-.161,.371),(-1.891,-.411,.371),.047,BOLT,METAL,9)
        for x,y in ((.095,-.161),(-1.891,-.411)):h._profile(m,x,y,.31,.112,.143,10,BRASS,METAL)
    for z in (1.99,2.28):
        m.rod((-1.644,1.458,z),(-.974,1.458,z),.286,RUST,METAL,14)
        for x in (-1.644,-1.335,-.974):
            m.rod((x-.021,1.458,z),(x+.021,1.458,z),.294,BRASS,BRASSWORK,12)
        for x in (-1.602,-1.016):m.box(x,1.015,z,.169,.569,.234,PITCH,METAL)
    for x in (-1.501,-1.191):
        h._pipe(m,[(x,1.714,2.231),(x,3.239,2.231),(x,3.239,1.552)],.071,'ad7844',BRASSWORK,9,collars=True)
    _guard(m,(-1.837,.239,2.576),(1.837,.239,2.576),.632)
    h._gaslight(m,-.843,3.619,2.406)
    h._gaslight(m,.946,3.619,2.406)
    return m


def _engine_plant(m,p):
    p.put('pit_frame',*WINDS)
    p.put('pit_winder',-18.067,FLOOR,-8.8)
    with m.at(-18.99,FLOOR,-12.918):h._chimney(m,10.327,True)
    m.box(-18.99,5.829,-11.901,1.097,1.417,2.214,'733a2e',MASONRY)
    p.steam.extend([[-18.99,15.477,-12.918,.913,.31],[-15.887,9.748,-11.624,.243,.12]])
    p.lights.extend([[-7.025,17.633,-10.036,1.632,.56],[-18.91,8.432,-6.394,1.399,.68],
                     [-17.121,8.432,-6.394,1.39,.62],[-9.36,7.481,-7.184,1.223,.59],[-7.43,7.481,-7.184,1.223,.59]])
    # Service boiler with an exposed steam drum mounted on brick piers.
    with m.at(-23.58,FLOOR,-8.96):
        m.box(0,.557,0,3.373,1.12,3.443,'814331',MASONRY)
        m.box(0,1.117,0,3.481,.134,3.552,'a59876',STONE)
        for s in (-1,1):
            x=.817*s
            m.rod((x,1.73,-1.812),(x,1.73,1.869),.688,STEEL_BLUE,IRONWORK,22)
            for z in (-1.776,-.942,-.102,.726,1.598,1.819):
                m.rod((x,1.73,z),(x,1.73,z+.09),.712,'836442',METAL,22)
            h._profile(m,x,1.73,1.891,.648,.073,22,JET,METAL)
            h._profile(m,x,1.73,1.963,.493,.063,20,GREEN,METAL)
            h._profile(m,x,1.73,2.029,.147,.093,14,BRASS,BRASSWORK)
            for j in range(10):
                a=TAU*j/10
                h._profile(m,x+.565*cos(a),1.73+.565*sin(a),1.966,.046,.038,6,BOLT,METAL)
            m.cyl(x,2.34,-.187,.254,.38,RUST,METAL,12,.198)
            m.cyl(x,2.699,-.187,.236,.111,BOLT,METAL,12)
            h._pipe(m,[(x,2.718,-.187),(x,3.284,-.187),(x,3.284,-1.907),
                       (2.323,3.284,-1.907)],.117,'a27e49' if s>0 else GREEN,METAL,10,collars=True)
            h._profile(m,x,.567,1.726,.419,.103,14,JET,IRONWORK)
            for j in range(5):
                h._panel(m,x,.43+j*.061,1.834,.541,.028,'d86d2f',BEACON)
                m.box(x,.43+j*.061,1.867,.544,.023,.05,'6d4931',METAL)
        m.roof(0,3.602,0,3.888,.413,4.329,'5e6459',0,.091,SLATES)
        for s in (-1,1):
            for t in (-1,1):
                m.box(s*1.784,1.817,t*1.974,.145,3.636,.148,PINE,TIMBER)
                m.beam((s*1.797,2.831,t*1.985),(s*1.102,3.585,t*1.985),.1,OAK,TIMBER)
    h._pipe(m,[(-15.887,9.748,-11.624),(-15.887,6.736,-11.624),(-15.887,6.736,-10.472)],.089,'877451',BRASSWORK,9,collars=True)


def _stream(x):
    return 13.77+1.74*sin(.195*x+.59)+.862*cos(.417*x-.735)


def _height(x,z):
    """Two excavated benches separated by a folded band of exposed shale."""
    creek=abs(z-_stream(x))
    rough=.361*sin(.746*x+1.41*z)+.272*sin(1.373*x-.737*z)+.135*sin(3*x+2.113*z)
    high=10.7+3.6*cos(.22*x-.167*z)+2.1*sin(.473*x+.441*z)+rough*1.847
    foot=-15.841+1.214*sin(x*.49)+.342*cos(x)
    back=ramp(z,foot,foot-12.9)*high
    shoulders=ramp(abs(x-.59),24.727,38.)*(8.+3.8*cos(.23*z)+rough)
    # The old roadstone bed is flat and the valley is levelled prior to building.
    bench=ramp(x,-2.506+.287*sin(z),-6.01)*ramp(z,-1.137+.493*sin(.477*x),-5.221)
    old=5.148*bench
    outcrop=8.84*hill(x,z,-1.462,-19.53,13.759)*ramp(x,4.174,-2.374)*ramp(z,-3.467,-12.335)
    rim=max(back,shoulders,outcrop)*max(ramp(z,-11.4,-13.8),ramp(x,-6.528,-4.677),ramp(x,-25.1,-28.21))
    ground=old+rim+rough*.17*ramp(rim,0,.59)
    # Tracks cut through both mountain spurs. The bunker doors conceal the
    # line from the point at which the ground climbs over the railway.
    portals=max(ramp(x,-31.063,-32.025),ramp(x,36.641,37.534))
    ground*=max(portals,ramp(abs(z-4),2.42,10.73),ramp(z,1.17,-4.29))
    ground=max(ground,portals*(7.4+rough*1.85))
    # Scrub-covered plateau below the railway drops to a wandering tailrace.
    if z>5.4:
        foreground=ramp(z,14.36,30.56)*(4.2+1.621*sin(.31*x+.29*z)+rough)
        ground=max(ground,foreground)
        fall=ramp(creek,3.682+.24*sin(x),1.67+.289*sin(x*.591-.822))
        ground=ground*(1-fall)-fall*(2.023+rough*.345)
    # The footway to the boiler room is cut into the top of the scarp.
    ground-=.693*ramp(abs(x+21.285),1.269,.566)*ramp(z,-5.463,-4.923)*ramp(z,-3.67,-4.133)
    return ground-.03


def _terrain(p):
    m=p.m
    rng=random.Random(1837)
    # A fine grid is used at the bench, river and portal mouths only.
    def bands(a,b):
        return sorted(set([*range(-85,a,2),*[j*.625 for j in range(round(a*1.6),round(b*1.6)+1)],*range(b+2,86,2)]))
    xs=bands(-40,40)
    last=[]
    for z in bands(-28,23):
        row=[]
        for x in xs:
            xx=x+rng.uniform(-.124,.124)
            zz=z+rng.uniform(-.124,.124)
            row.append((xx,_height(xx,zz),zz))
        if last:
            for j in range(1,len(row)):
                a,b,c,d=last[j-1],row[j-1],row[j],last[j]
                # Choose the shorter 3-D diagonal for smooth stream banks.
                tris=((a,b,c),(a,c,d)) if math.dist(a,c)<math.dist(b,d) else ((a,b,d),(b,c,d))
                for tri in tris:
                    x,y,zz=scale(add(add(tri[0],tri[1]),tri[2]),1/3)
                    n=unit(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])))
                    q=.5+.25*sin(.647*x+.973*zz)+.25*cos(.73*x-.274*zz)
                    if n[1]<.779:
                        k=ROCK
                        col=blend('555352','968a75',q*.86)
                        if -29<x<2 and -6.03<zz<.5:
                            col=blend('393d3c','80786b',q)
                    elif y<-.168:
                        col,k='6a7164',GRAVEL
                    elif -27<x<2.739 and -14.99<zz<7.91 and y<5.63:
                        col,k=blend('504d45','756552',q),GRAVEL
                    elif abs(zz-4)<2.271:
                        col,k='676053',GRAVEL
                    elif 2.92<x<23.53 and -13.695<zz<-2.92:
                        col,k=blend('676b48','99905d',q),GRASS
                    elif n[1]<.91 and q>.8:
                        col,k='695f50',SOIL
                    else:
                        col,k=blend('46553f','918a5b',q),GRASS
                    m.face(tri,tint(col,rng.uniform(.933,1.049)),k,Y)
        last=row
    # A connected cut, with bedrock layers continuous across facets. The
    # seam dips towards the drainage adit; the upper lip is not a row of rocks.
    layers=((.062,-1.209),(.747,-1.712),(1.148,-1.941),(1.573,-2.097),
            (1.854,-2.186),(2.66,-2.431),(2.824,-2.609),(3.433,-3.011),
            (3.582,-3.216),(4.474,-3.759),(4.697,-4.241),(5.12,-5.102))
    stone=('463f37','5c554b','766956','363a38','716351','514c41','645b50',
           '3c403f','786b5c','827a61','60594e')
    last=[]
    x=-29.642
    while x<-5.741:
        size=rng.uniform(.561,1.236)
        x+=size
        row=[]
        dip=.34*cos(x*.44)+.119*sin(x*.98)
        crack=rng.uniform(-.182,.195)
        for i,(y,z) in enumerate(layers):
            xx=x+rng.uniform(-.111,.111)
            w=ramp(y,0,1.11)*ramp(y,5.119,4.271)
            xx+=w*.276*sin(.313*y+.554*x)
            yy=y+w*(dip+rng.uniform(-.041,.043))
            zz=z+w*(crack+.181*sin(x*.693)+rng.uniform(-.093,.163))
            zz-=1.483*ramp(abs(x+21.221),1.914,.66)
            zz-=.76*ramp(abs(x+12.129),2.383,1.351)*ramp(y,3.927,2.366)
            zz-=1.196*ramp(x,-7.618,-5.911)
            row.append((xx,yy,zz))
        if last:
            for i,col in enumerate(stone):
                for tri in ((last[i],row[i],row[i+1]),(last[i],row[i+1],last[i+1])):
                    m.face(tri,tint(col,rng.uniform(.86,1.109)),ROCK,(0,.53,1))
        last=row
    # Keep the walkway clear where it crosses exposed strata.
    for x in (-25.327,-22.693,-18.974,-16.268,-14.451,-9.826,-7.253):
        m.box(x,4.392,-5.123,.349,1.471,.241,'755f4a',STONE)
        m.beam((x,4.044,-4.863),(x,5.091,-5.416),.203,'806849',STONE)
    for j in range(124):
        x=rng.uniform(-28.86,-5.267)
        if abs(x+12.112)<2.463 or abs(x+17.044)<.848:continue
        z=rng.uniform(-1.206,-.711)
        if j%4==0:p.put('bush%d'%rng.randrange(4),x,-.027,z,rng.random()*pi,rng.uniform(.389,.878))
        else:p.put('crag%d'%rng.randrange(4),x,-.088,z,rng.random()*pi,rng.uniform(.129,.517))
    # Road and bench paving are separate from the rough cut.
    m.box(-16.482,5.064,-9.935,20.648,.172,9.307,'6c5f4f',GRAVEL,bottom=False)
    m.box(-16.453,5.139,-5.933,20.529,.082,1.123,'8f8370',TARMAC,bottom=False)
    m.box(-16.453,5.134,-5.321,20.779,.174,.14,BUFF,STONE)
    m.box(13.426,-.033,-1.78,22.268,.194,1.801,'968672',TARMAC,bottom=False)
    for s in (-1,1):m.box(13.426,.023,-1.78+.893*s,22.272,.142,.102,BUFF,STONE)
    # Lower pit access road, joining lower railway apron with township road.
    m.box(-10.64,-.157,.321,25.794,.38,1.532,'726654',TARMAC,bottom=False)
    m.box(2.628,-.094,-.749,1.502,.26,3.92,'716956',TARMAC,bottom=False)


def _forest(p):
    rng=random.Random(3421)
    trees=set()
    for j in range(10537):
        x=rng.uniform(-67,67)
        z=rng.uniform(-54,52)
        y=_height(x,z)
        if y<p.water+.157:continue
        if -32.177<x<36.937 and abs(z-4)<4.355:continue
        if -26.851<x<26.672 and -15.113<z<6.134:continue
        if -31.638<x<-23.846 and -13.44<z<.257:continue
        if -10.718<x<18.875 and z<11.918 and z>6.113:continue
        if -2.88<x<4.1 and 9.114<z<15.165:continue
        if -21.742<x<15.239 and 16.68<z<24.431 and j%4:continue
        if abs(x+14.16)<2.41 and 7.15<z<22.319:continue
        steep=max(abs(y-_height(x+.544,z)),abs(y-_height(x,z+.544)))
        dist=hypot(x,z*.85)
        bank=abs(z-_stream(x))
        if steep>.499 or bank<3.62:
            if dist<42 and rng.random()<.758:
                p.put('crag%d'%rng.randrange(4),x,y-.22,z,rng.random()*pi,rng.uniform(.253,1.283))
            if steep>.861 or bank<2.944:continue
        if rng.random()<.262+.177*sin(x*.581+z*.449):
            if dist<38:p.put('bush%d'%rng.randrange(4),x,y-.046,z,rng.random()*pi,rng.uniform(.713,1.993))
            continue
        key=round(x*.759),round(z*.759)
        if key in trees:continue
        trees.add(key)
        prefix='pine' if dist<34 else 'fir'
        if bank<4.968 and dist<32 and rng.random()<.33:prefix='elm'
        size=rng.uniform(.57,1.38)*(.763 if 8.32<z<20.73 else 1.)
        p.put(prefix+str(rng.randrange(4)),x,y-.133,z,rng.random()*TAU,size)
    for j in range(562):
        x=rng.uniform(-39,39)
        z=_stream(x)+rng.choice((-1,1))*rng.uniform(2.098,3.861)
        y=_height(x,z)
        if y<p.water-.211 or (abs(x+14.16)<1.017) or (-2.938<x<4.112 and 10.124<z<15.78):continue
        if y<-.64 or j%4==0:
            p.put('crag%d'%rng.randrange(4),x,y-.188,z,rng.random()*pi,rng.uniform(.174,.741))
        else:p.put('bush%d'%rng.randrange(4),x,y-.06,z,rng.random()*pi,rng.uniform(.651,1.987))
    for x,z in ((2.12,-11.24),(1.55,-8.61),(1.75,-6.59),(26.942,-9.903),(26.997,-13.85),
                (27.187,-6.061),(27.233,-8.014),(3.275,-13.587),(-5.768,-9.751),(-5.438,-12.917),
                (-1.717,-9.73),(-2.357,-13.769),(-1.464,-14.043),(2.001,-14.98)):
        p.put(('pine' if x<.998 or z<-10.199 else 'elm')+str(rng.randrange(4)),x,_height(x,z)-.12,z,.61*x,rng.uniform(.724,1.093))


def _hopper_car():
    """Counterbalanced side-dumping mine tub on the elevated narrow gauge."""
    m=Mesh('pit_tub')
    m.box(0,.179,0,.996,.127,.646,OAK,TIMBER)
    for s in (-1,1):
        m.rod((s*.315,.114,-.404),(s*.315,.114,.404),.036,BOLT,METAL,7)
        for t in (-1,1):
            x,z=s*.315,t*.319
            m.rod((x,.114,z-.048),(x,.114,z+.048),.119,JET,METAL,10)
            m.rod((x,.114,z),(x,.114,z+.076*t),.075,STEEL_BLUE,METAL,9)
        m.face([(-.451,.261,s*.222),(.451,.261,s*.222),(.526,.693,s*.402),(-.526,.693,s*.402)],
               STEEL_BLUE,IRONWORK,(0,-.4,s),(.57,.57,1.,1.))
        m.face([(s*.451,.261,-.222),(s*.451,.261,.222),(s*.526,.693,.402),(s*.526,.693,-.402)],
               RUST,METAL,(s,-.3,0))
        m.box(0,.693,s*.398,1.087,.044,.052,RUST,IRONWORK)
        m.box(s*.527,.694,0,.049,.046,.784,RUST,IRONWORK)
        for x in (-.4,0,.4):m.beam((x,.253,s*.238),(x,.699,s*.408),.035,RUST,METAL)
        m.beam((s*.421,.165,0),(s*.526,.554,0),.079,RUST,IRONWORK)
        m.rod((s*.487,.514,0),(s*.57,.514,0),.091,BOLT,METAL,9)
    m.box(0,.242,0,.937,.082,.466,JET,IRONWORK)
    _spoil(m,0,.674,0,1.105,.87,.195,471,6)
    return m


def _spoil(m,x,y,z,w,d,height,seed,n=29):
    """A broken, unsorted stack, with scattered coal catching the skylight."""
    rng=random.Random(seed)
    def point(u,r):
        f=r*(.509+.036*sin(u*4+.271)+.061*cos(7*u-.841))
        h0=(1-r**1.353)*(.899+.094*sin(3*u)+.045*sin(6*u))
        return (x+w*f*cos(u),y+height*(h0+rng.uniform(-.067,.079)),z+d*f*sin(u))
    rows=6 if n>10 else 2
    for j in range(rows+1):
        ring=[point(TAU*(i+rng.uniform(-.291,.291))/n,1.-(j*.87/rows)) for i in range(n)]
        for i in range(n):
            if j:
                for tri in ((old[i],old[i-1],ring[i-1]),(old[i],ring[i-1],ring[i])):
                    m.face(tri,tint('272e32',rng.uniform(.714,1.442)),IRONWORK,Y)
            if j==rows:m.face([ring[i],ring[i-1],(x,y+height*.983,z)],COAL,METAL,Y)
        old=ring
    for j in range(round(8*w*d)):
        ux,uy,uz=point(rng.random()*TAU,rng.uniform(.1,1.083 if n>10 else .89))
        r=rng.uniform(.036,.169 if n>10 else .072)
        top=(ux,uy+.588*r,uz)
        a=rng.random()*TAU
        ring=[(ux+r*cos(a+i*1.571),uy-.217*r,uz+r*.835*sin(a+i*1.571)) for i in range(4)]
        for i in range(4):m.face([ring[i],ring[i-1],top],tint('293139',rng.uniform(.677,1.601)),METAL,Y)


def _viaduct(m,p):
    start=(-7.544,7.012,-7.235)
    end=(-1.51,5.934,2.348)
    dx,dy,dz=sub(end,start)
    span=hypot(dx,dz)
    angle=-atan2(dz,dx)
    def height(x):return dy*x/span
    with m.at(*start,angle):
        for s in (-1,1):
            # Twin trusses tied by floor crossbeams and diagonal wind bracing.
            z=s*.759
            for off in (-.408,.023,.692):
                _girder(m,(0,off,z),(span,dy+off,z),.129 if off<.3 else .079,.149 if off<.3 else .089,RUST)
            for j in range(13):
                x=j*span/12
                y=height(x)
                m.box(x,y+.112,z,.08,1.187,.089,CINNABAR,METAL)
                if j:
                    x0=x-span/12
                    y0=height(x0)
                    m.beam((x0,y0+(.681 if j%2 else -.411),z),(x,y+(-.411 if j%2 else .681),z),.076,'804332',IRONWORK)
                for off in (-.401,.618):
                    m.box(x,y+off,z+s*.052,.174,.154,.033,CINNABAR,IRONWORK)
                    for t in (-1,1):m.box(x+t*.053,y+off,z+s*.075,.032,.032,.021,BOLT,METAL)
            m.beam((0,.127,.313*s),(span,dy+.127,.313*s),.049,STEEL,METAL,.071)
            m.beam((0,.163,.313*s),(span,dy+.163,.313*s),.068,BOLT,METAL,.018)
        for j in range(38):
            x=(j+.5)*span/38
            m.box(x,height(x)+.043,0,.239,.105,1.586,tint(OAK,.78+.11*(j%4)),TIMBER)
        for j in range(13):
            x=j*span/12
            y=height(x)
            m.box(x,y-.073,0,.123,.14,1.673,STEEL_BLUE,IRONWORK)
            if j%3:continue
            if j==12:
                x-=.226
                y=height(x)
            verts=[]
            for s in (-1,1):
                xx,yy,zz=m.point((x,0,s*.844))
                ground=_height(xx,zz)-start[1]-.229
                if abs(zz+.2)<1.2:ground=-start[1]-.148
                verts.append((x,ground,s*.854))
                m.box(x,(ground+y-.369)*.5,.853*s,.224,y-.369-ground,.225,RUST,IRONWORK)
                m.box(x,ground+.243,.853*s,.471,.603,.478,'8b7962',STONE)
                m.box(x,ground+.552,.853*s,.526,.134,.522,'a99b7c',STONE)
                m.beam((x,y-1.017,.853*s),(x+.548 if x<span*.7 else x-.548,y-.409,s*.761),.113,RUST,IRONWORK)
            high=y-.481
            low=max(v[1] for v in verts)+.624
            if high-low<.246:continue
            steps=max(1,round((high-low)/1.479))
            for t in range(steps):
                ya=low+(high-low)*t/steps
                yb=low+(high-low)*(t+1)/steps
                m.box(x,ya,0,.105,.117,1.697,STEEL_BLUE,IRONWORK)
                for s in (-1,1):m.beam((x+s*.046,ya,.81*s),(x+s*.046,yb,-.81*s),.081,STEEL_BLUE,IRONWORK)
        for k in (1.02,2.238,7.133,8.369,9.598):
            pos=m.point((k,height(k)+.174,0))
            p.put('pit_tub',*pos,angle)
        m.beam((0,.3,0),(span,dy+.3,0),.032,JET,IRONWORK)
    # The discharge cage terminates level with the approach.
    m.box(-7.657,7.034,-7.866,2.029,.166,1.577,RUST,IRONWORK)
    for x in (-8.502,-6.754):
        m.box(x,6.117,-7.423,.19,1.932,.18,STEEL_BLUE,IRONWORK)
        m.beam((x,6.411,-7.424),(x,6.934,-7.121),.117,RUST,IRONWORK)


def _tipple():
    m=Mesh('pit_tipple')
    # Two linked screens, one discharging through the central drop chute.
    # Inner edges of columns lie well outside the locomotive loading gauge.
    for s in (-1,1):
        for t in (-1,1):
            x,z=1.907*s,1.58*t
            m.box(x,.231,z,.707,.622,.694,'79695b',STONE)
            m.box(x,.512,z,.727,.125,.747,BUFF,STONE)
            m.box(x,.638,z,.573,.103,.544,STEEL_BLUE,METAL)
            _girder(m,(x,.618,z),(x,6.314,z),.232,.269,RUST)
            for dy in (.756,1.937,3.421,5.039):
                m.box(x,dy,z,.286,.124,.292,CINNABAR,METAL)
            for j in range(2):
                m.beam((x,.691+j*1.361,z+.044*s),(-x,2.04+j*1.361,z+.044*s),.105,RUST,IRONWORK)
            m.box(x,4.212,z,.174,1.76,.173,GREEN,PAINTED)
            m.beam((x,2.47,z),(x,3.867,z*.574),.171,STEEL_BLUE,IRONWORK)
            m.beam((x,3.62,z),(x,4.76,z*1.346),.127,STEEL_BLUE,IRONWORK)
        for y in (2.026,3.512,4.107,5.014):
            _girder(m,(-1.997,y,1.579*s),(1.997,y,1.579*s),.171,.183,RUST)
        m.box(s*1.881,3.966,0,.213,.198,3.92,STEEL_BLUE,IRONWORK)
        m.box(s*1.847,4.731,0,.426,.188,4.374,RUST,IRONWORK)
        # Faceted sloping bins, box stiffeners, paired outlet gates.
        for t in (-1,1):
            with m.at(t*.874,0,0):
                m.face([(-.723,4.962,1.316*s),(.723,4.962,1.316*s),(.406,3.526,.497*s),(-.406,3.526,.497*s)],
                       '4a4841',IRONWORK,(0,-1,s))
                m.face([(.723*s,4.96,-1.316),(.723*s,4.96,1.316),(.406*s,3.526,.497),(.406*s,3.526,-.497)],
                       '514944',IRONWORK,(s,-1,0))
                for d in (-1,0,1):m.beam((d*.723,4.94,1.314*s),(d*.406,3.526,.497*s),.064,RUST,METAL)
                m.box(0,3.492,.493*s,.856,.157,.089,'6a4433',IRONWORK)
                m.box(.397*s,3.492,0,.087,.156,.975,'704631',IRONWORK)
                if s==1:m.box(0,3.427,0,.805,.087,.957,'13191a',PLAIN)
        with m.at(0,0,1.635*s,0 if s==1 else pi):
            m.box(0,5.237,.002,4.022,.824,.072,'79533d',TIMBER)
            for j in range(13):
                m.box((j-6)*.314,5.242,.046,.029,.84,.057,'a2764f',TIMBER)
            m.box(0,5.694,.022,4.27,.11,.169,PITCH,METAL)
            if s<0:
                for x in (-1.545,1.545):m.box(x,6.254,.004,.956,1.254,.108,OAK,TIMBER)
            else:
                m.box(0,6.252,-.022,4.051,1.178,.097,'744b32',TIMBER)
                for j in range(4):
                    h._sash(m,(j-1.5)*.932,6.253,.026,.718,.68,j!=2,ASH,2,1,2)
                m.box(0,4.804,.281,4.635,.129,.856,ASH,TIMBER)
                _guard(m,(-2.234,4.846,.662),(2.228,4.846,.662))
                for x in (-1.825,.0,1.825):h._gaslight(m,x,4.751,.533)
            m.box(0,6.845,.022,4.318,.111,.215,GREEN,PAINTED)
            m.box(0,5.866,0,4.349,.093,.183,GREEN,PAINTED)
        with m.at(s*2.034,0,0,pi*s*.5):
            m.box(0,5.858,-.031,3.383,2.063,.095,'764c32',TIMBER)
            h._sash(m,0,6.169,.026,1.897,.745,True,ASH,3,1,2)
            m.face([(-1.702,6.855,0),(1.702,6.855,0),(0,7.865,0)],OAK,TIMBER,Z)
            for t in (-1,1):
                m.beam((1.797*t,6.858,.067),(0,7.864,.067),.131,ASH,TIMBER)
                m.box(1.574*t,5.834,.029,.121,2.063,.204,'9f7149',TIMBER)
                m.beam((1.52*t,5.809,.073),(.794*t,4.868,.073),.087,ASH,TIMBER)
            for i in range(4):m.box(0,7.01+.091*i,.067,1.237-i*.173,.054,.079,PITCH,IRONWORK)
        m.box(s*2.13,4.795,0,.755,.128,3.662,OAK,TIMBER)
        _guard(m,(s*2.438,4.849,-1.721),(s*2.438,4.849,1.729))
    _rungs(m,-1.823,2.389,.243,5.202)
    for y in (.434,1.668,3.281,4.657):
        for x in (-2.006,-1.639):m.box(x,y,1.982,.063,.052,.836,RUST,IRONWORK)
    m.roof(0,6.897,0,4.565,1.063,3.897,'405155',0,.113,SLATES)
    for s in (-1,1):
        for j in range(14):
            x=(j-6.5)*.334
            m.beam((x,6.909,1.947*s),(x,7.981,0),.031,STEEL_BLUE,METAL)
    m.box(0,7.931,0,2.017,.515,.668,PITCH,IRONWORK)
    for s in (-1,1):
        for y in (7.842,7.944,8.041):m.box(0,y,.357*s,2.116,.032,.182,'75664c',TIMBER)
    m.roof(0,8.132,0,2.362,.251,.998,GREEN,.251,.062,ROOF)
    h._pipe(m,[(2.143,6.047,-1.296),(2.735,6.047,-1.296),(2.735,.142,-1.296)],.133,'947049',METAL,10,collars=True)
    return m


def _tunnel():
    """Soot-blackened sandstone portal at the end of the cutting."""
    m=Mesh('pit_portal')
    spring=2.331
    r=1.598
    for s in (-1,1):
        m.box(2.35*s,2.287,-.45,1.51,4.656,.91,'79684e',STONE)
        for i in range(10):
            m.box(1.763*s,.137+.23*i,.056,.37,.211,.214,BUFF if i%3 else '877965',STONE)
        m.box(2.778*s,2.293,.167,.377,4.646,.543,'847457',MASONRY)
        m.box(2.777*s,.28,.217,.556,.609,.578,'9c8d75',STONE)
        m.box(2.777*s,4.28,.15,.494,.297,.676,BUFF,STONE)
        m.box(2.343*s,spring,.131,1.438,.137,.212,SAND,STONE)
        with m.at(3.053*s,0,0,-s*.744):
            m.box(1.677*s,1.873,-.537,3.398,3.876,.931,'75634e',STONE)
            m.box(1.677*s,3.812,-.527,3.561,.196,1.027,BUFF,STONE)
    for j in range(24):
        a,b=pi*j/24,pi*(j+1)/24
        pa=(r*cos(a),spring+r*sin(a),0)
        pb=(r*cos(b),spring+r*sin(b),0)
        m.face([pa,pb,(pb[0],4.62,0),(pa[0],4.62,0)],'77654d',STONE,Z)
        m.face([pa,pb,(pb[0],pb[1],-1.372),(pa[0],pa[1],-1.372)],'413e39',STONE,(-cos(a),-sin(a),0),[1,1,.2,.2])
    h._arc_band(m,0,spring,.001,r,.354,.131,'ae9d80',STONE,23,True)
    m.box(0,4.503,.137,6.236,.173,.254,BUFF,STONE)
    m.box(0,4.672,-.177,6.379,.212,.954,SAND,STONE)
    m.box(0,1.989,-1.37,3.357,4.031,.079,'111519',PLAIN)
    for s in (-1,1):h._gaslight(m,s*1.701,2.382,.288,1.119)
    return m


def _siding_wagon():
    """Parked wooden mineral wagon. Distinct from the moving steel hoppers."""
    m=Mesh('pit_wagon')
    m.box(0,.382,0,3.25,.224,1.283,JET,IRONWORK)
    m.box(0,.523,0,3.276,.102,1.382,'754237',TIMBER)
    for s in (-1,1):
        x=s*1.006
        m.rod((x,.253,-.686),(x,.253,.686),.064,BOLT,METAL,9)
        for t in (-1,1):
            z=t*.502
            m.rod((x,.253,z-.068),(x,.253,z+.068),.237,JET,METAL,14)
            m.rod((x,.253,z-.012),(x,.253,z+.012),.249,BOLT,METAL,14)
            m.box(x,.262,.648*t,.174,.135,.135,'696354',IRONWORK)
            for j in range(3):m.box(x,.32+j*.041,.634*t,.539-.068*j,.033,.049,STEEL_BLUE,METAL)
            m.rod((1.608*s,.44,z),(1.766*s,.44,z),.071,IRON,METAL,7)
            m.rod((1.766*s,.44,z),(1.811*s,.44,z),.114,PITCH,METAL,9)
        for j in range(5):
            color=('704630','845135','785435','8e623f','845437')[j]
            m.box(0,.659+.151*j,s*.648,3.176,.145,.08,color,TIMBER)
            m.box(1.574*s,.659+.151*j,0,.071,.146,1.323,color,TIMBER)
        for x in (-1.542,-.549,.544,1.542):
            m.box(x,.958,.693*s,.081,.836,.072,'524c43',IRONWORK)
            for y in (.662,1.249):m.box(x,y,.743*s,.039,.039,.022,BOLT,METAL)
        m.box(0,1.353,.667*s,3.249,.068,.092,RUST,METAL)
        m.box(s*1.592,1.354,0,.068,.068,1.404,RUST,METAL)
        m.beam((1.506,.598,.731*s),(.587,1.327,.731*s),.048,STEEL_BLUE,IRONWORK)
        m.beam((-1.506,.598,.731*s),(-.586,1.327,.731*s),.048,STEEL_BLUE,IRONWORK)
    for y in (1.198,1.053):
        for j in range(6):
            h._panel(m,(j-2.5)*.131,y,.693,.092,.031,'dcc69e',PAINTED)
    m.box(0,1.286,0,3.142,.086,1.299,COAL,METAL)
    _spoil(m,0,1.304,0,3.151,1.296,.408,121,17)
    return m


def _turnout(m,x0,side):
    z0=4.
    z1=7.121
    x1=x0+10.552*side
    def line(x,t):return (x0+x*side,.13,z0+t*(z1-z0))
    a0,b0=0,0
    for j in range(1,27):
        t=j/26
        a1=10.552*t
        b1=ramp(t,0,1)
        p,q=line(a0,b0),line(a1,b1)
        along=unit(sub(q,p))
        across=scale(cross(along,Y),side)
        if j>5:
            m.prism(mix(p,q,.5),scale(along,.088),(0,.044,0),scale(across,.775),PINE,TIMBER)
        for s in (-1,1):
            # Swept rail profile with open ends at shared cross sections.
            for high,w,d,c in ((.117,.073,.09,PITCH),(.174,.101,.032,BOLT)):
                def edge(step,position,lateral,vertical):
                    frac=step/26
                    tangent=unit((10.552*side,0,6.*frac*(1-frac)*(z1-z0)))
                    direction=scale(cross(tangent,Y),side)
                    return add(add(position,scale(direction,s*.491+lateral*w/2)),(0,high+vertical*d/2,0))
                for sign in (-1,1):
                    m.face([edge(j-1,p,sign,-1),edge(j,q,sign,-1),edge(j,q,sign,1),edge(j-1,p,sign,1)],c,METAL,scale(across,sign))
                m.face([edge(j-1,p,-1,1),edge(j,q,-1,1),edge(j,q,1,1),edge(j-1,p,1,1)],c,METAL,Y)
        a0,b0=a1,b1
    # Gravel bed beneath the turnout and dead-end sidings.
    m.box(x0+side*11.412,.021,6.623,22.766,.165,3.096,'736c60',GRAVEL,bottom=False)
    for s in (-1,1):
        m.box(x1+side*5.475,.248,z1+s*.489,10.957,.106,.076,STEEL_BLUE,METAL)
        m.box(x1+side*5.475,.302,z1+s*.489,10.957,.034,.098,BOLT,METAL)
        m.beam((x1+side*10.6,.214,z1+s*.449),(x1+side*10.17,.949,z1+s*.411),.141,RUST,METAL)
        m.beam((x1+side*9.63,.182,z1+s*.449),(x1+side*10.17,.923,z1+s*.411),.137,RUST,METAL)
    for j in range(25):m.box(x1+side*(.134+.43*j),.164,z1,.187,.091,1.569,'523b2f',TIMBER)
    m.box(x1+side*10.174,.916,z1,.219,.205,1.412,CINNABAR,PAINTED)
    for s in (-1,1):
        m.box(x1+side*10.17,.921,z1+s*.527,.234,.223,.201,SAND,PAINTED)
    # Weighted points lever with enamel disc.
    with m.at(x0+side*3.44,.093,6.731):
        m.box(0,.058,0,.445,.118,.237,JET,IRONWORK)
        m.box(0,.301,0,.098,.53,.091,IRON,METAL)
        m.beam((.235,.067,0),(-.389,1.041,0),.046,RUST,METAL)
        h._profile(m,-.323,.922,-.034,.13,.081,12,'b64630',PAINTED)
        h._panel(m,-.323,.923,.051,.239,.034,SAND,PAINTED)


def _pit_rail(p):
    m=p.m
    p.track(-64,64,4,.13)
    m.box(2.427,.038,4,73.49,.164,2.334,'695f54',GRAVEL,bottom=False)
    for s in (-1,1):
        p.put('pit_portal',-30.746 if s<0 else 35.98,0,4,-s*pi/2)
    _turnout(m,-4.379,-1)
    for x in (-22.514,-18.891):p.put('pit_wagon',x,.317,7.121)
    _viaduct(m,p)
    p.put('pit_tipple',-1.496,.0,4.)
    p.lights.extend([[x,4.401,6.168,1.776,.733] for x in (-3.321,-1.496,.329)])
    # Small old coal bunkers built into the foot of the bank.
    for i in range(4):
        x=-20.624+i*3.376
        _spoil(m,x,-.004,1.887,3.58,1.969,1.19+.27*sin(i*4.),674+i,18)
        m.box(x,.351,2.792,3.382,.768,.112,PINE,TIMBER)
        m.box(x-1.648,.41,1.997,.103,.91,1.64,'795637',TIMBER)
        for j in (-1.5,-.5,.5,1.5):
            m.box(x+j*.913,.402,2.856,.106,.913,.117,'764d36',TIMBER)
            m.box(x+j*.913,.519,2.923,.11,.099,.038,IRON,IRONWORK)
    m.box(-8.872,.41,1.997,.103,.91,1.64,PINE,TIMBER)
    # High and low lamp lines follow the actual roads.
    for x in (-24.485,-18.27,-14.591,-9.728):p.lamp(x,-5.375,5.186)
    for x in (-22.63,-17.348,-10.408,-6.542,2.245):p.lamp(x,1.002,.031)
    for x in (3.712,7.05,11.442,15.967,20.121,23.421):p.lamp(x,-.906,.088)
    # Telegraph wire following the main line.
    pole_x=(-28.519,-20.03,-11.77,-4.462,4.131,12.938,21.731,30.667)
    for i,x in enumerate(pole_x):
        z=8.48
        y=_height(x,z)
        m.cyl(x,y-.182,z,.067,3.618-y,PINE,TIMBER,8,.049)
        m.box(x,3.094,z,.108,.093,1.218,OAK,TIMBER)
        m.box(x,2.682,z,.097,.087,.758,OAK,TIMBER)
        for s in (-1,1):
            m.beam((x,2.697,z),(x,3.065,z+.48*s),.049,JET,METAL)
            for off,high in ((.517,3.14),(.301,2.714)):
                m.cyl(x,high,z+s*off,.049,.129,'b0aa8f',ENAMEL,7,.037)
                if not i:continue
                for j in range(6):
                    def pt(t):
                        return (x+(pole_x[i-1]-x)*t,high+.117-.683*t*(1-t),z+s*off)
                    m.rod(pt(j/6),pt((j+1)/6),.009,PITCH,IRONWORK,4,caps=False)


def _stone_steps(m,a,b,width,steps):
    d=sub(b,a)
    f=unit((d[0],0,d[2]))
    perp=scale(cross(f,Y),width*.5)
    half=scale(f,.511*hypot(d[0],d[2])/steps)
    for i in range(steps):
        center=add(mix(a,b,(i+.5)/steps),(0,-.094,0))
        m.prism(center,perp,(0,.089,0),half,'99856a',STONE)
        m.prism(add(center,add(scale(half,1.01),(0,.056,0))),scale(perp,1.011),(0,.039,0),scale(half,.131),BUFF,STONE)
    for s in (-1,1):
        edge=scale(perp,s*.945)
        start=add(edge,a)
        end=add(edge,b)
        _guard(m,start,end,.529,.85,GREEN)
        m.beam(add(start,(0,-.131,0)),add(end,(0,-.131,0)),.103,OAK,TIMBER,.231)


def _pit_access(p):
    m=p.m
    with m.at(-12.13,0,-.909):
        m.box(0,1.449,-1.919,3.981,3.021,1.766,'685d4d',STONE)
        m.box(0,1.28,-1.061,1.989,2.659,.179,'131a1c')
        for s in (-1,1):
            m.box(1.424*s,1.405,-.79,.991,2.927,1.631,'77462f',MASONRY)
            m.box(1.583*s,1.466,.024,.283,3.012,.214,'9d593d',MASONRY)
            for i in range(6):m.box(1.034*s,.103+.235*i,.09,.234,.219,.201,'938469',STONE)
            m.box(1.373*s,.16,.093,.842,.304,.222,BUFF,STONE)
            m.box(1.395*s,1.392,.096,.83,.148,.25,BUFF,PLASTER)
            h._gaslight(m,s*1.551,2.521,.264,.957)
            m.box(.321*s,.112,-.509,.043,.081,1.701,BOLT,METAL)
            m.box(.819*s,.691,-.342,.102,1.421,.135,OAK,TIMBER)
            m.beam((.819*s,1.383,-.342),(.373*s,1.938,-.342),.117,OAK,TIMBER)
            m.beam((.371*s,1.938,-.342),(0,1.937,-.342),.105,OAK,TIMBER)
        for i in range(14):
            a,b=pi*i/14,pi*(i+1)/14
            u,v=(.928*cos(a),1.39+.928*sin(a),0),(.928*cos(b),1.39+.928*sin(b),0)
            m.face([u,v,(v[0],2.917,0),(u[0],2.917,0)],'77442f',MASONRY,Z)
            m.face([u,v,(v[0],v[1],-1.071),(u[0],u[1],-1.071)],'55473a',STONE,(-cos(a),-sin(a),0),[1,1,.32,.32])
        h._arc_band(m,0,1.39,.044,.928,.235,.18,BUFF,STONE,15,True)
        m.box(0,2.84,-.719,4.016,.186,1.98,'aa9877',STONE)
        m.box(0,3.007,-.754,4.184,.132,2.072,'988463',STONE)
        for t in (-1,0,1):
            m.box(1.757*t,3.29,-.031,.177,.547,.121,IRON,IRONWORK)
        m.box(0,3.472,-.031,3.641,.061,.114,RUST,METAL)
        for i in range(5):m.box(0,.037,-1.14+i*.353,.953,.083,.113,PINE,TIMBER)
        p.put('pit_tub',-12.13,.156,-1.049,pi/2)
        p.lights.extend([[-13.68,2.212,-.641,1.832,.761],[-10.58,2.212,-.641,1.832,.761]])
    for a,b in ((-26.669,-21.875),(-20.644,-9.41),(-8.997,-6.273)):
        _guard(m,(a,5.171,-5.351),(b,5.171,-5.351),.582,.995,IRON)
    _stone_steps(m,(-21.287,5.221,-5.311),(-21.287,3.118,-2.237),1.132,13)
    _stone_steps(m,(-20.709,3.078,-1.662),(-17.659,1.193,-1.662),1.132,12)
    _stone_steps(m,(-17.092,1.134,-1.124),(-17.092,.036,.651),1.132,7)
    for x,y in ((-21.283,3.078),(-17.09,1.153)):
        m.box(x,y-.116,-1.668,1.169,.229,1.174,BUFF,STONE)
        for s in (-1,1):
            for t in (-1,1):m.box(x+.448*s,(y-.183)/2,-1.668+.461*t,.156,y,.146,OAK,TIMBER)
            m.beam((x+s*.433,.213,-1.216),(x-s*.436,y-.14,-1.216),.091,PINE,TIMBER)
    for x,z,s in ((-23.94,.213,1.),(-24.66,.161,.8),(-24.031,-.536,1.),(-23.38,-.53,.641),
                  (1.622,-.974,.842),(1.533,-1.531,.762),(-14.61,-6.552,.573)):
        y=_height(x,z)+.01
        p.put('harbor_crate',x,y,z,x*.048,s)
    for x,z in ((-13.853,-.625),(-14.248,-.534),(-9.666,-.57),(-9.258,-.731),(-7.481,-1.038)):
        p.put('harbor_cask',x,_height(x,z),z,x*.981,1.)
    # Iron water crane by the locomotive's service stop.
    with m.at(-7.468,.01,2.231):
        m.box(0,.097,0,.869,.241,.874,'95856f',STONE)
        m.cyl(0,.181,0,.274,.497,GREEN,IRONWORK,14,.201)
        m.cyl(0,.657,0,.144,2.684,STEEL_BLUE,IRONWORK,12,.113)
        for y in (.618,.738,2.944,3.294):
            m.cyl(0,y,0,.174,.077,'b18b55',BRASSWORK,12)
        h._pipe(m,[(0,3.278,0),(0,3.606,0),(1.903,3.606,0),(1.903,3.211,0)],.112,GREEN,IRONWORK,12,collars=True)
        m.beam((0,2.669,0),(1.247,3.563,0),.069,RUST,METAL)
        m.cyl(1.903,2.358,0,.112,.866,'4a4438',TIMBER,10,.127)
        with m.at(0,.984,.332):
            _cog(m,-.025,.027,.205,.035,CINNABAR,16)
            for a in (0,pi/3,2*pi/3):
                m.beam((-.194*cos(a),-.194*sin(a),0),(.194*cos(a),.194*sin(a),0),.022,CINNABAR,METAL)
            h._profile(m,0,0,-.274,.049,.322,9,BRASS,BRASSWORK)


def _terrace(choice):
    """Four miners' households behind a common parapet, each with its own
    front door. Paired hearths, sash windows, rainwater heads and coal stores."""
    m=Mesh('pit_terrace%d'%choice)
    brick=('974f39','845143')[choice]
    stone=('b39877','ad9270')[choice]
    roof=('36444b','524d46')[choice]
    height=3.131 if choice else 4.396
    m.box(0,.147,0,7.54,.294,3.064,'786c5d',STONE)
    m.box(0,height*.5,0,7.407,height,2.965,brick,MASONRY)
    for s in (-1,1):
        with m.at(0,0,s*1.481,0 if s>0 else pi):
            for j in range(4):
                x=(j-1.5)*1.842
                sign=1 if j%2==1 else -1
                with m.at(x,0,.017):
                    paint=(GREEN,'62342b','244343','6c4532')[(j+choice)%4]
                    if s>0:
                        h._door(m,.433*sign,0,paint,choice and j%2,stone)
                        h._sash(m,-.413*sign,.829,0,.573,.861,j!=choice,stone,1,2)
                    else:
                        h._sash(m,.319*sign,.851,0,.719,.715,True,stone,1,1)
                        m.box(-.427*sign,.387,.054,.521,.437,.101,'67412f',TIMBER)
                    for level in range(2-choice):
                        y=2.221+level*1.313
                        for t in (-1,1):
                            h._sash(m,.423*t,y,0,.524,.737,(j+level+t+choice)%3>0,stone,1,1,choice)
                    if s>0:
                        m.box(.44*sign,1.508,.109,.694,.079,.313,GREEN,PAINTED)
                        for t in (-1,1):
                            m.beam((.44*sign+t*.259,1.379,.094),(.44*sign+t*.259,1.481,.232),.031,OAK,TIMBER)
                        m.box(.016,.337,.088,.141,.18,.067,'754132',PAINTED)
                        h._panel(m,.016,.374,.129,.082,.025,BUFF,PAINTED)
                if j%2==1:
                    z=.104
                    m.cyl(x-.914,.149,z,.034,height-.223,GREEN,IRONWORK,8)
                    m.cyl(x-.914,height-.199,z,.047,.147,GREEN,IRONWORK,8,.083)
                    for y in (.263,1.618,height-.486):
                        m.box(x-.914,y,z,.117,.036,.095,BOLT,METAL)
            for i in range(2-choice):
                m.box(0,1.587+i*1.306,.026,7.518,.073,.061,'916344',MASONRY)
            m.box(0,height-.163,.042,7.576,.094,.143,stone,PLASTER)
            m.box(0,height-.054,.078,7.581,.133,.168,'554739',TIMBER)
        with m.at(3.704*s,0,0,pi*s*.5):
            m.face([(-1.51,height,.038),(1.51,height,.038),(0,height+1.24,.038)],brick,MASONRY,Z)
            m.box(0,height*.5,.014,2.996,height,.057,brick,MASONRY)
            for j in range(3-choice):
                for x in (-.774,.774):h._sash(m,x,.888+j*1.324,.053,.681,.816,j%2,stone,1,1)
            h._porthole(m,0,height+.413,.05,.241,False)
            for t in (-1,1):
                m.beam((t*1.577,height,.074),(0,height+1.261,.074),.121,stone,PLASTER)
                m.box(t*1.422,height*.5,.065,.127,height,.121,'733f31',MASONRY)
    m.roof(0,height,0,7.559,1.241,3.261,roof,0,.119,SLATES)
    for i in range(4):
        x=(i-1.5)*1.842
        if choice or i in (1,2):h._loft(m,x,height+.158,1.455,brick,not choice)
    for x in (-3.552,0,3.55):
        h._stack(m,x,height+.731,-.156,1.22,.563,.438,brick,2)
    if choice:
        for x in (-1.843,1.843):h._stack(m,x,height+.734,-.321,1.064,.583,.418,'894536',2)
    return m


def _institute():
    """Miner's institute. Lantern belfry, painted fretwork, arched reading
    room and a one-storey side wing on each side of the central vestibule."""
    m=Mesh('pit_institute')
    m.box(0,.158,0,7.666,.316,3.573,'827466',STONE)
    m.box(0,1.583,0,7.491,3.012,3.223,'905638',MASONRY)
    for s in (-1,1):
        with m.at(rot=0 if s>0 else pi):
            for x in (-3.134,-1.977,1.977,3.134):
                with m.at(x,.214,1.722):
                    h._opening(m,1.179,2.899,.382,.412,2.076,'a6603e',x!=-1.977,trim='b9a07b',large=True)
                m.box(x,2.908,1.774,1.184,.081,.144,SAND,PLASTER)
            for x in (-3.671,-2.539,-1.403,1.403,2.539,3.671):
                m.box(x,1.693,1.722,.213,2.926,.214,'96472e',MASONRY)
                m.box(x,.471,1.746,.306,.466,.307,BUFF,STONE)
                for y in (1.036,2.248,2.761):m.box(x,y,1.744,.271,.104,.251,BUFF,PLASTER)
            m.box(0,3.12,1.691,7.587,.176,.311,'c1a578',PLASTER)
            with m.at(0,.184,2.073):
                m.box(0,1.879,-.382,2.798,3.754,.531,'a56740',MASONRY)
                h._opening(m,2.713,2.491,.621,.037,1.561,'98543a',True,True,SAND,.12,12,True)
                m.box(0,3.103,-.031,2.701,1.382,.072,'bc8c5f',PLASTER)
                for x in (-.759,0,.759):
                    h._sash(m,x,3.08,.019,.502,.777,True,SAND,1,1,1)
                m.box(0,2.518,.048,2.797,.139,.243,SAND,PLASTER)
                m.box(0,3.674,.067,2.827,.102,.182,BUFF,PLASTER)
                for t in (-1,1):
                    m.box(t*1.234,2.016,.067,.191,4.032,.216,'9b5837',MASONRY)
                    for y in (.318,1.544,2.367,3.675):
                        m.box(t*1.234,y,.081,.247,.129,.281,SAND,PLASTER)
                    h._gaslight(m,t*.952,2.02,.23,.84)
                    m.beam((t*1.431,3.816,.113),(0,5.363,.113),.132,SAND,PLASTER)
                    m.beam((t*1.372,3.763,.158),(0,5.231,.158),.051,OAK,TIMBER)
                m.face([(-1.363,3.781,.046),(1.363,3.781,.046),(0,5.323,.046)],'8e4c39',MASONRY,Z)
                h._porthole(m,0,4.262,.103,.381,True)
                h._pinnacle(m,0,5.366,.112,.752)
        with m.at(3.783*s,.206,0,s*pi/2):
            for x in (-.764,.764):
                with m.at(x,0,.081):
                    h._opening(m,1.563,2.829,.427,.427,1.979,'98583b',True,trim=BUFF,count=8)
            m.box(0,2.892,.076,3.411,.114,.185,SAND,PLASTER)
    m.roof(0,3.201,0,7.911,1.302,3.939,'444a4d',.773,.091,SLATES)
    with m.at(rot=pi/2):m.roof(0,3.953,0,4.348,1.497,2.928,'46665e',0,.104,ROOF)
    for s in (-1,1):
        h._stack(m,2.815*s,3.798,-.259,1.122,.481,.447,'914b32',2)
        m.box(s*1.33,3.429,0,.092,1.047,4.159,'aa6d42',MASONRY)
    for i in range(3):
        m.box(0,.043+i*.088,2.636-.127*i,2.051-i*.13,.087,.41,'af9777',STONE)
    with m.at(0,4.682,-.667):
        m.box(0,.533,0,1.232,1.071,1.221,'9e643e',MASONRY)
        for y,c in ((1.039,SAND),(1.133,BUFF),(2.044,SAND)):
            m.box(0,y,0,1.397,.128,1.397,c,PLASTER)
        for j in range(4):
            with m.at(rot=pi*.5*j):
                m.box(.536,1.575,.534,.154,.857,.153,GREEN,TIMBER)
                m.beam((.511,1.563,.536),(.182,1.957,.537),.068,OAK,TIMBER)
                m.beam((-.511,1.563,.536),(-.182,1.957,.537),.068,OAK,TIMBER)
                m.box(0,1.951,.542,1.159,.115,.172,GREEN,PAINTED)
        m.lathe(0,1.353,0,[(0,.329),(.074,.236),(.326,.164),(.411,.109)],'a67a41',BRASSWORK,16)
        m.cyl(0,1.32,0,.054,.723,BRASS,BRASSWORK,8)
        h._rect_hip(m,2.084,2.388,1.531,1.531,.946,.946,GREEN,ROOF,2)
        h._rect_hip(m,2.386,3.474,.948,.948,.131,.131,'40615b',ROOF,2)
        h._pinnacle(m,0,3.479,0,.823)
    return m


def _halt():
    """Branch railway station and covered goods dock. The platform cap is
    separate from the buildings so the same block can be staged under repair."""
    m=Mesh('pit_halt')
    m.box(0,.134,0,5.588,.268,2.571,'8d7b65',STONE)
    m.box(0,1.413,0,5.368,2.659,2.208,'934c36',MASONRY)
    for s in (-1,1):
        with m.at(0,0,1.203*s,0 if s>0 else pi):
            for j in (-2,-1,0,1,2):
                with m.at(1.049*j,.068,0):
                    h._opening(m,1.052,2.527,.314 if j else .401,.441 if j else .022,
                               1.317,'944a36',j!=-2,j==0,BUFF,.072,8,False)
            for j in (-2.5,-.5,.5,2.5):
                m.box(j*1.051,1.352,.001,.148,2.569,.219,'a45b42',MASONRY)
                for y in (.234,1.284,1.831,2.499):
                    m.box(j*1.051,y,.013,.187,.092,.244,BUFF,PLASTER)
            m.box(0,2.517,.02,5.551,.123,.174,SAND,PLASTER)
            for x in (-1.555,1.555):
                m.box(x,2.261,.039,1.61,.173,.074,GREEN,TIMBER)
                for i in range(9):m.box(x+(i-4)*.162,2.261,.083,.034,.166,.021,ASH,TIMBER)
            m.box(0,2.659,.033,5.632,.149,.243,GREEN,TIMBER)
            for j in range(21):
                m.box((j-10)*.261,2.576,.103,.068,.111,.16,OAK,TIMBER)
        with m.at(s*2.702,0,0,s*pi/2):
            m.box(0,1.41,-.027,2.49,2.616,.117,'924b31',MASONRY)
            for x in (-.551,.551):h._sash(m,x,1.091,.039,.604,1.063,True,BUFF,1,2,1)
            m.face([(-1.278,2.668,.029),(1.278,2.668,.029),(0,3.792,.029)],BRICK,MASONRY,Z)
            h._porthole(m,0,2.986,.052,.312,True)
            for t in (-1,1):m.beam((t*1.352,2.657,.095),(0,3.812,.095),.093,BUFF,PLASTER)
    m.roof(0,2.722,0,5.769,1.106,2.798,'3f494e',0,.091,SLATES)
    for x in (-2.25,2.25):h._stack(m,x,3.224,-.121,1.103,.48,.383,BRICK,2)
    with m.at(0,0,.635,pi/2):m.roof(0,2.821,0,2.317,1.107,2.504,GREEN,0,.087,ROOF)
    m.box(0,2.659,1.491,2.331,.453,.547,'99563e',MASONRY)
    m.face([(-1.185,2.782,1.796),(1.185,2.782,1.796),(0,3.929,1.796)],'9a553c',MASONRY,Z)
    for s in (-1,1):
        m.beam((s*1.251,2.798,1.839),(0,3.982,1.839),.115,SAND,PLASTER)
        m.beam((s*1.113,2.821,1.871),(0,3.879,1.871),.048,GREEN,TIMBER)
    h._porthole(m,0,3.214,1.877,.31,True)
    h._pinnacle(m,0,3.928,1.81,.689)
    # Front fascia receives the local station name in the runtime typeface.
    m.box(0,2.474,1.689,2.441,.467,.135,'205044',ENAMEL)
    for s in (-1,1):
        m.box(0,2.474+s*.197,1.759,2.372,.029,.035,'b48b4e',BRASSWORK)
        m.box(s*1.173,2.474,1.759,.029,.395,.036,'b48b4e',BRASSWORK)
        m.box(s*.93,2.744,1.68,.037,.203,.069,IRON,METAL)
        h._profile(m,s*1.104,2.474,1.748,.035,.034,7,BRASS,BRASSWORK)
    # Weatherboard freight shed and elevated signal cabin.
    with m.at(-4.61,0,-.026):
        m.box(0,.097,0,3.539,.194,2.547,'817766',STONE)
        m.box(0,1.126,0,3.424,2.023,2.281,'785437',TIMBER)
        for s in (-1,1):
            with m.at(0,0,s*1.141,0 if s>0 else pi):
                with m.at(-.39,.166,.02):h._sliding_door(m,1.546,1.439,GREEN)
                h._sash(m,1.034,1.104,.017,.696,.61,s>0,ASH,2,1,2)
                for j in (-1.612,.551,1.609):m.box(j,1.105,.049,.09,2.041,.12,OAK,TIMBER)
                m.box(0,1.973,.077,3.472,.111,.177,'434b43',METAL)
        m.roof(0,2.121,0,3.704,.917,2.609,'584f46',0,.105,SHINGLE)
        for x in (-1.769,1.769):
            for t in (-1,1):m.beam((x,2.123,1.327*t),(x,3.041,0),.079,ASH,TIMBER)
    with m.at(5.977,0,-.038):
        m.box(0,.127,0,2.121,.253,2.128,'836e54',STONE)
        m.box(0,.777,0,1.863,1.408,1.879,'8e4833',MASONRY)
        m.box(0,1.599,0,2.354,.317,2.112,GREEN,TIMBER)
        m.box(0,2.278,0,2.179,1.061,1.98,'693d2c',TIMBER)
        for j in range(4):
            with m.at(rot=j*pi/2):
                z=1.089 if j%2 else .992
                h._sash(m,0,2.316,z,1.721,.727,True,ASH,4,0,2)
                m.box(0,1.844,z+.054,2.064,.115,.128,ASH,TIMBER)
                m.box(0,2.734,z+.054,2.126,.115,.128,GREEN,TIMBER)
                if j==0:h._door(m,0,.938,GREEN,False,BUFF)
                else:h._sash(m,0,.907,.939,.703,.583,j==3,BUFF,1,1,1)
        m.roof(0,2.791,0,2.676,.899,2.543,GREEN,.873,.083,ROOF)
        h._stack(m,-.581,3.136,-.339,.897,.374,.329,BRICK,1)
    # Cast-iron lean-to sections end flush with the front edge of the platform.
    for lo,hi in ((-6.473,-1.264),(1.264,4.452)):
        mid=(lo+hi)/2
        count=3 if lo<0 else 2
        for i in range(count+1):
            x=lo+(hi-lo)*i/count
            m.cyl(x,0,2.354,.043,1.955,GREEN,IRONWORK,8,.037)
            m.cyl(x,.021,2.354,.087,.329,GREEN,IRONWORK,8,.068)
            for y in (.356,1.622,1.872):m.cyl(x,y,2.354,.061,.054,BRASS,METAL,7)
            m.beam((x,1.399,2.354),(x,1.986,1.664),.064,GREEN,METAL)
            m.beam((x,2.219,.946),(x,1.936,2.431),.081,'456663',METAL)
            for s in (-1,1):
                if (i==0 and s<0) or (i==count and s>0):continue
                m.beam((x,1.503,2.353),(x+.376*s,1.903,2.353),.046,GREEN,METAL)
            if i<count:h._gaslight(m,x+(hi-lo)/count*.5,1.93,2.179,.767)
        m.prism((mid,2.085,1.69),((hi-lo)*.5+.084,0,0),(0,.036,0),(0,-.156,.765),GREEN,ROOF)
        m.box(mid,1.891,2.435,hi-lo+.21,.129,.104,GREEN,PAINTED)
        for j in range(round((hi-lo)/.13)):
            x=lo+(j+.5)*.13
            m.face([(x-.063,1.842,2.49),(x,1.774,2.49),(x+.063,1.842,2.49)],BUFF,PLASTER,Z)
    return m


def _lot(p):
    """A freshly marked clearing with survey rods, stumps and stripped timber."""
    m=Mesh('pit_survey')
    rng=random.Random(967)
    x0,x1,z0,z1=3.976,22.394,-14.297,-3.087
    for i,x in enumerate((x0,8,12.85,17.33,x1)):
        for z in (z0,z1):
            m.cyl(x,-.119,z,.052,1.123,OAK,TIMBER,7,.042)
            for j in range(4):m.cyl(x,.601+j*.099,z,.046,.093,SAND if j%2 else CINNABAR,PAINTED,7)
            if i in (0,2,4):
                m.box(x,.54,z,.561,.079,.076,'916e49',TIMBER)
                m.face([(x,.978,z),(x+.229,.946,z+.057),(x+.251,.814,z+.042),(x,.757,z)],'bf633e',PAINTED,Z)
                m.face([(x+.229,.946,z+.057),(x+.533,.909,z+.036),(x+.251,.814,z+.042)],'b55837',PAINTED,Z)
    for s in (-1,1):
        x=x0 if s<0 else x1
        for j in range(4):
            z=z0+(z1-z0)*(j+.5)/4
            m.box(x,.214,z,.094,.531,.094,PINE,TIMBER)
    for i in range(273):
        x,z=rng.uniform(x0,x1),rng.uniform(z0,z1)
        if abs(x-12.85)<.721 or abs(z+8.987)<.773:continue
        if i<23:
            m.cyl(x,-.081,z,.17,.236,'6b553b',BARK,8,.119)
            m.cyl(x,.154,z,.111,.012,ASH,TIMBER,8)
            for a in (0,2.09,4.19):m.beam((x,.108,z),(x+.233*cos(a),-.047,z+.233*sin(a)),.099,PINE,BARK)
        p.put('bush%d'%rng.randrange(4),x,-.054,z,rng.random()*pi,rng.uniform(.461,1.454),'lot_town')
    for k in range(7):
        z=-4.17-.268*(k%4)
        y=.091+.199*(k//4)
        a=(4.38+rng.uniform(-.133,.179),y,z)
        b=(7.46+rng.uniform(-.159,.252),y,z)
        m.rod(a,b,.122,PINE,BARK,9,.116)
        m.rod(b,add(b,(.013,0,0)),.111,'c59966',TIMBER,8)
    with m.at(13.681,0,-4.175):
        for t in range(3):
            a=t*TAU/3
            m.beam((.415*cos(a),-.1,.415*sin(a)),(0,.872,0),.062,OAK,TIMBER)
        m.cyl(0,.828,0,.149,.111,BRASS,BRASSWORK,9)
        m.cyl(0,.936,0,.053,.199,IRON,METAL,8)
        m.rod((-.234,1.113,-.086),(.291,1.113,.089),.057,'ad8347',BRASSWORK,10,.093)
    p.meshes.append(m)
    p.put(m.name,0,0,0,group='lot_town')
    p.put('harbor_dray',18.738,.019,-4.658,.23,.996,'lot_town')


def _scaffold(m,x,z,w,tall):
    n=max(1,round(w/1.15))
    floors=3 if tall else 2
    for j in range(n+1):
        xx=x+w*(j/n-.5)
        for k in (-1,1):
            m.cyl(xx,-.068,z+.381*k,.043,floors*1.314+.447,'916842',TIMBER,7,.038)
        for i in range(floors):
            yy=.413+i*1.316
            m.box(xx,yy,z,.077,.082,1.012,OAK,TIMBER)
            if j>0:
                m.beam((xx-w/n,yy,z+.398),(xx,yy+1.197,z+.398),.057,ASH,TIMBER)
                if j%2==1:m.beam((xx-w/n,yy+1.186,z+.426),(xx,yy,z+.426),.063,OAK,TIMBER)
    for i in range(floors):
        y=.449+i*1.316
        for j in (-1,0,1):m.box(x,y,z+j*.212,w+.227,.077,.193,'a57e51',TIMBER)
        m.box(x,y+.551,z+.383,w+.107,.059,.068,ASH,TIMBER)
    for i in range(floors):
        _rungs(m,x+w*(.29 if i%2 else -.321),z+.556,i*1.316+.069,(i+1)*1.316+.185)


def _works(p):
    m=Mesh('pit_yard')
    rng=random.Random(721)
    m.face([(3.993,.026,-14.006),(22.287,.026,-14.006),(22.287,.026,-3.18),(3.993,.026,-3.18)],'8e704b',SOIL,Y)
    for j,(x,z,w,d) in enumerate(((7.899,-12.061,7.501,3.07),(18.088,-12.066,7.801,3.071),
                                 (7.899,-5.879,7.33,3.48),(18.088,-5.878,7.709,3.46),
                                 (13.35,.432,14.633,2.837))):
        with m.at(x,.042,z):
            m.box(0,.146,0,w,.286,d,'978469',STONE)
            for s in (-1,1):
                m.box(s*(w*.5-.107),.376,0,.237,.336,d,'794030',MASONRY)
                m.box(0,.376,s*(d*.5-.106),w,.342,.226,'844a34',MASONRY)
            if j in (0,1,4):
                height=(2.707,3.648,0,0,1.717)[j]
                for s in (-1,1):
                    m.box(s*(w*.5-.101),height/2,0,.211,height,d,'8e4731',MASONRY)
                m.box(0,height/2,-d*.5,w,height,.222,'8d4a33',MASONRY)
                m.box(0,height-.177,d*.5,w,.379,.224,'a7583c',MASONRY)
                count=round(w/1.266)
                for k in range(count+1):
                    xx=w*((k/count)-.5)
                    m.box(xx,height*.5,d*.5,.326,height,.222,'954331',MASONRY)
                    if j==1:
                        m.beam((xx,height,-d*.5),(xx,height+1.032,0),.088,OAK,TIMBER)
                        m.beam((xx,height,d*.5),(xx,height+1.032,0),.088,OAK,TIMBER)
                        m.box(xx,height-.027,0,.121,.131,d+.483,ASH,TIMBER)
                if j==1:m.box(0,height+1.034,0,w+.07,.097,.132,PINE,TIMBER)
                _scaffold(m,0,d*.5+.509,w+.343,j==1)
            else:
                for s in (-1,1):
                    for i in range(6):
                        xx=(i-2.5)*w/5.284
                        ht=rng.uniform(1.032,2.742) if j==2 else .884
                        m.box(xx,.296+ht/2,s*d*.441,.139,ht,.134,OAK,TIMBER)
                        m.beam((xx,.337,s*d*.22),(xx,.87*ht,s*d*.441),.073,'a67e4f',TIMBER)
                if j==2:_scaffold(m,0,d*.5+.411,w+.144,False)
    # Sheerlegs and an iron chain block over a small pallet of masonry.
    with m.at(20.077,0,-5.744):
        for x,z in ((-1.477,.33),(1.473,.46),(.07,-1.207)):
            m.rod((x,.011,z),(0,4.61,0),.111,PINE,TIMBER,8,.083)
        m.box(.227,4.64,.356,.166,.177,1.686,OAK,TIMBER)
        for z in (.941,.098):
            h._profile(m,.219,4.446,z,.201,.122,12,RUST,METAL)
        m.cyl(.228,1.858,1.022,.017,2.61,PITCH,IRONWORK,6)
        for s in (-1,1):
            m.beam((.23,1.871,1.014),(.231+s*.566,1.099,1.017),.026,PITCH,IRONWORK)
        m.box(.231,1.032,1.017,1.221,.099,.83,OAK,TIMBER)
        m.box(.231,1.276,1.017,1.16,.402,.743,'93432e',MASONRY)
    for x,z in ((14.326,-3.423),(4.3,-3.268),(19.441,-8.714),(9.511,-8.803)):
        for j in range(4):m.box(x+.031*sin(j),.126+.119*j,z,1.87,.077,.509,OAK,TIMBER)
        for s in (-1,1):m.box(x+s*.618,.279,z,.063,.474,.521,STEEL_BLUE,IRONWORK)
    for i in range(21):
        x,z=rng.uniform(4.842,11.046),rng.uniform(-9.57,-8.012)
        m.box(x,.184,z,.744,.268,.453,'974f33',MASONRY)
    p.meshes.append(m)
    p.put(m.name,0,0,0,group='work_town')
    p.put('harbor_dray',15.306,.031,-9.483,.17,1.,'work_town')
    for x,z in ((22.795,-3.82),(23.034,-5.408),(13.971,-12.615),(3.691,-12.733)):
        p.put('harbor_crate',x,.035,z,.33*x,1.,'work_town')


def _town(p):
    m=Mesh('pit_streets')
    g='done_town'
    m.box(13.216,-.038,-8.526,18.792,.128,11.575,'8b8068',GRAVEL,bottom=False)
    for x in (7.864,18.161):
        for z,d in ((-12.372,3.808),(-5.825,4.635)):
            m.box(x,.043,z,8.046,.067,d,'837767',TARMAC,bottom=False)
            m.box(x,.087,z+d*.5,8.156,.083,.104,BUFF,STONE)
    m.box(12.849,-.017,-8.513,1.671,.17,11.761,'907e68',TARMAC,bottom=False)
    for s in (-1,1):m.box(12.849+s*.863,.064,-8.513,.138,.094,11.864,BUFF,STONE)
    for x in (7.832,18.167):
        m.box(x,.009,-9.306,8.138,.105,1.582,'968671',TARMAC,bottom=False)
        for s in (-1,1):m.box(x,.021,-9.306+s*.841,8.151,.163,.122,BUFF,STONE)
    p.put('pit_terrace0',7.837,.076,-12.342,0,.995,g)
    p.put('pit_terrace1',18.126,.076,-12.342,0,1.024,g)
    p.put('pit_institute',18.145,.076,-6.171,0,.992,g)
    p.put('row01',5.932,.076,-5.866,0,.993,g)
    p.put('row06',9.772,.076,-5.871,0,1.027,g)
    p.put('pit_halt',13.35,.43,.556,0,1,g)
    # Freight platform with a flagged edge and cart ramp.
    m.box(13.433,.153,1.067,16.386,.482,3.736,'856d51',STONE)
    m.box(13.433,.386,1.072,16.561,.088,3.816,'8c8274',TARMAC)
    m.box(13.433,.365,2.954,16.71,.129,.183,BUFF,STONE)
    for j in range(26):m.box(5.276+.639*j,.432,2.936,.613,.018,.169,'b7a58a',STONE)
    for x in (5.326,21.543):
        for j in range(4):
            s=-1 if x<12 else 1
            m.box(x+s*(.249+.164*j),.178-.04*j,1.074,.212,.393-.089*j,3.517,'97866c',STONE)
    for x in (5.648,10.616,16.169,21.11):
        p.put('lamp',x,.432,2.111,0,.81,g)
    for x,z in ((11.85,-4.162),(13.786,-7.785),(13.807,-10.539),(11.898,-13.923),
                (4.473,-8.463),(21.795,-8.472),(4.083,-3.671),(21.912,-3.574)):
        p.put('lamp',x,.083,z,0,.826,g)
    for x,z,k in ((14.154,-8.313,'elm2'),(21.973,-10.274,'elm3'),(11.36,-10.648,'elm1'),
                  (4.287,-7.958,'elm0'),(16.049,-3.252,'elm1'),(20.94,-3.236,'elm2')):
        p.put(k,x,.031,z,x*.713,.648,g)
    for x,z,rot in ((15.733,-3.163,0),(10.776,-3.047,0),(17.654,1.915,0),(12.208,-.392,pi)):
        p.put('harbor_bench',x,.077 if z<-.9 else .43,z,rot,.776,g)
    for i,(x,z) in enumerate(((5.719,.273),(6.012,.673),(5.698,1.101),(7.187,1.937),(7.792,1.958),
                              (8.34,1.942),(20.743,1.187),(20.714,.583),(20.678,.014))):
        p.put('harbor_crate',x,.43,z,i*.132,.711,g)
    p.put('harbor_cases',15.413,.43,1.996,-.069,.874,g)
    p.put('harbor_pillarbox',14.184,.076,-3.644,-.9,.863,g)
    p.put('harbor_dray',7.814,.062,-9.178,0,.78,g)
    # Second coal siding is commissioned together with the freight office.
    _street_life(m,p,g)
    _turnout(m,3.537,1)
    for x in (17.349,20.98):p.put('pit_wagon',x,.317,7.121,pi,1.,g)
    p.meshes.append(m)
    p.put(m.name,0,0,0,group=g)


def library():
    """Custom meshes needed by C, including the externally animated sheave."""
    return [sheave(),_headframe(),_winder(),_hopper_car(),_tipple(),_tunnel(),
            _siding_wagon(),_terrace(0),_terrace(1),_institute(),_halt()]


def colliery():
    p=Place('C')
    p.water=-1.108
    _terrain(p)
    _forest(p)
    _engine_plant(p.m,p)
    _pit_rail(p)
    _pit_access(p)
    _pumping_station(p)
    _lot(p)
    _works(p)
    _town(p)
    p.spot('slope',-8.92,11.75,-8.83)
    p.spot('town',12.85,2.262,-8.914)
    p.spot('train',-10.13,2.651,4)
    return p


def _laundry(m,length,seed):
    """Pegs follow the sag of the rope. Dark work trousers, aprons and
    linen have different lower contours and a little wind in each fold."""
    rnd=random.Random(seed)
    def at(t):
        return (length*t,1.963-.886*t*(1-t),.103*sin(pi*t))
    for x in (0,length):
        m.cyl(x,-.094,0,.047,2.218,OAK,TIMBER,7,.031)
        m.box(x,1.944,0,.077,.093,.119,PINE,TIMBER)
        m.beam((x,.087,.38),(x,.527,.027),.041,PINE,TIMBER)
    for i in range(15):m.rod(at(i/15),at((i+1)/15),.011,'5e5341',0,4,caps=False)
    n=int(length/.699)
    for j in range(n):
        garment=(j+seed)%5
        t=(j+.496)/n
        h0=rnd.uniform(.519,.881)
        w=(.713,.53,.491,.786,.582)[garment]/n
        col=('bdb6a3','405055','aa9878','d9ccb0','775440')[garment]
        def corner(u,v):
            x,y,z=at(t+(u-.5)*w)
            drift=.119*v+.036*sin(8*u+3*v+j)
            return (x+drift*v,y-h0*v-.031*sin(5*u)*v,z+.21*v+.043*sin(11*u+.872*v))
        for step in range(6):
            u0,u1=step/6,(step+1)/6
            drop=.456 if garment==1 and step==3 else 1.
            if garment==2 and step in (0,5):drop=.403
            for lo,hi in ((0,.278),(.278,drop)):
                q=[corner(u0,lo),corner(u1,lo),corner(u1,hi),corner(u0,hi)]
                c=tint(col,.86+.14*sin(step*4.3))
                m.face(q,c,PLAIN,Z,[1.,.95,.79,.84])
                m.face([add(p,(0,0,-.008)) for p in q],c,PLAIN,(0,0,-1))
        for u in (.139,.813):
            x,y,z=corner(u,0)
            m.box(x,y,z,.031,.091,.037,'ad8150',TIMBER)


def _coal_bin(m,seed):
    m.box(0,.054,0,1.474,.111,.659,'705341',TIMBER)
    for s in (-1,1):
        m.box(.689*s,.324,0,.077,.584,.664,'784b34',TIMBER)
        for i in range(4 if s<0 else 2):
            m.box(0,.156+.123*i,.306*s,1.452,.113,.049,'94643f',TIMBER)
        for t in (-1,1):m.box(.626*s,.326,.334*t,.068,.634,.054,IRON,IRONWORK)
    m.box(0,.223,0,1.341,.251,.565,COAL,ROCK)
    _spoil(m,0,.349,0,1.263,.617,.254,seed,12)
    m.prism((0,.753,-.144),(.791,0,0),(0,.037,0),(0,-.168,.166),GREEN,TIMBER)
    m.beam((.571,.177,.381),(.296,.913,.312),.031,ASH,TIMBER)
    h._panel(m,.543,.17,.404,.146,.182,IRON,METAL)


def _market_stall(m,seed,cloth):
    rng=random.Random(seed)
    for x in (-.948,.948):
        for z in (-.492,.492):
            m.box(x,.729,z,.069,1.477,.063,PINE,TIMBER)
        m.beam((x,1.264,.492),(x,1.43,.138),.054,OAK,TIMBER)
        m.beam((x,1.455,.654),(x,1.752,0),.062,OAK,TIMBER)
        m.beam((x,1.455,-.654),(x,1.752,0),.062,OAK,TIMBER)
    m.box(0,1.746,0,2.147,.081,.074,PINE,TIMBER)
    for j in range(10):
        x=-1.164+j*.232
        c=cloth if j%2 else 'c7b38c'
        for s in (-1,1):
            points=[(x,1.799,.0),(x+.232,1.799,0),(x+.232,1.475,.727*s),(x,1.475,.727*s)]
            m.face(points,c,PLAIN,Y)
            m.face([add(v,(0,-.013,0)) for v in points],tint(c,.77),PLAIN,(0,-1,0))
            m.face([(x,1.475,.727*s),(x+.232,1.475,.727*s),(x+.232,1.351,.737*s),
                    (x+.126,1.313,.739*s),(x,1.353,.737*s)],c,PLAIN,(0,0,s))
    m.box(0,.355,.294,1.904,.493,.541,OAK,TIMBER)
    for i in range(3):
        x=(i-1)*.591
        m.box(x,.629,.297,.561,.112,.509,'a68258',TIMBER)
        for s in (-1,1):
            m.box(x+s*.253,.706,.292,.036,.122,.526,ASH,TIMBER)
            m.box(x,.706,.296+.241*s,.519,.129,.034,ASH,TIMBER)
        for u in range(4):
            for v in range(3):
                px=x+(u-1.5)*.109
                pz=.295+(v-1)*.113
                m.cyl(px,.668,pz,.039,rng.uniform(.113,.179),('b5683f','94854d','c6af72')[i],PLAIN,6,.072)
    m.box(0,.199,.582,1.824,.094,.034,PINE,TIMBER)
    for j in range(13):m.box((j-6)*.147,.414,.571,.119,.423,.046,'966538',TIMBER)


def _wash_house(m):
    """Communal hot washhouse at the wash yard, steam pipes on the back wall."""
    m.box(0,.106,0,3.133,.253,3.638,'7e6c5b',STONE)
    m.box(0,1.267,0,2.879,2.326,3.482,'98553c',MASONRY)
    for j in range(4):
        with m.at(rot=j*pi/2):
            z=1.442 if j%2 else 1.741
            if not j:
                h._door(m,0,z,GREEN,True)
                for x in (-.947,.947):h._sash(m,x,1.256,z,.518,.931,True,BUFF,1,1,1)
            else:
                for x in (-.714,.714):h._sash(m,x,1.301,z,1.025,1.063,j!=1,BUFF,2,1,1)
            w=3.644 if j%2 else 3.063
            m.box(0,2.25,z,w,.154,.217,SAND,PLASTER)
            m.box(0,2.388,z,w+.125,.149,.29,GREEN,TIMBER)
    with m.at(rot=pi/2):
        m.roof(0,2.461,0,3.929,.908,3.374,'435159',.541,.087,SLATES)
        m.box(0,3.299,0,1.926,.389,.723,'413d39',TIMBER)
        for s in (-1,1):
            for i in range(3):m.box(0,3.279+i*.084,.383*s,2.027,.033,.113,'94704b',TIMBER)
        m.roof(0,3.537,0,2.143,.191,.964,GREEN,.135,.062,ROOF)
    h._stack(m,1.092,1.817,-1.037,2.879,.65,.621,'8f4332',2)
    for i in range(2):
        x=-1.576-.164*i
        h._pipe(m,[(x,.037,1.337),(x,1.942,1.337),(x,1.942,-1.362),(-1.262,1.942,-1.362)],
                .053,'956b42' if i else GREEN,METAL,8,collars=True)
    for z in (.484,-.256,-.986):m.box(-1.609,1.961,z,.426,.146,.059,PITCH,IRONWORK)


def _street_life(m,p,g):
    # Tradesmen's yards, with ash bins, laundry and one working hand cart.
    rng=random.Random(8023)
    for z,x,angle in ((-10.452,5.934,0),(-10.447,9.731,0),(-10.361,16.069,0),(-10.382,20.079,0),
                      (-7.279,22.617,pi/2),(-4.997,3.914,-pi/2)):
        with m.at(x,.097,z,angle):_coal_bin(m,int(x*317))
    for x in (4.39,14.683):
        with m.at(x,.088,-9.994):_laundry(m,6.617,int(x))
    for x in (5.874,9.718,16.15,20.076):
        for i in range(8):
            m.box(x+(i-3.5)*.134,.125,-9.946,.072,.14,.079,OAK,TIMBER)
        m.box(x,.181,-9.946,1.112,.048,.047,ASH,TIMBER)
    with m.at(24.348,.073,-12.086):_wash_house(m)
    m.box(24.187,.009,-9.073,3.967,.122,10.177,'837666',GRAVEL,bottom=False)
    m.box(24.334,.092,-9.747,3.315,.085,1.081,'9d9077',TARMAC,bottom=False)
    for j in range(2):
        with m.at(22.927,.044,-8.959+1.491*j,.017*j):_laundry(m,2.797,j+1)
    # Boiler feed cistern and the fence around the drying yard.
    m.cyl(25.558,.081,-6.303,.432,.679,'785234',TIMBER,14,.465)
    m.cyl(25.558,.754,-6.303,.453,.015,'354c50',ENAMEL,14)
    for dy in (.238,.559,.744):m.cyl(25.558,dy,-6.303,.47,.039,IRON,METAL,14)
    for i in range(7):
        z=-13.781+1.263*i
        m.box(26.123,.398,z,.097,.731,.097,PINE,TIMBER)
        if i:
            for dy in (.29,.597):m.box(26.123,dy,z-.632,.047,.098,1.274,ASH,TIMBER)
    for x,y,z,w in ((22.964,.071,-5.112,.703),(24.962,.069,-4.281,.79),(23.263,.07,-6.817,.642)):
        p.put('harbor_cask',x,y,z,x*.326,w,g)
    # Street traders at the railway approach, keeping the pedestrian lane free.
    m.box(24.268,.003,.464,4.968,.115,3.757,'948472',TARMAC,bottom=False)
    with m.at(23.478,.061,-.184,-.183):_market_stall(m,7,'9e5138')
    with m.at(25.867,.061,.563,-1.06,.802):_market_stall(m,8,'49645a')
    p.put('harbor_dray',23.565,.063,1.812,.129,.849,g)
    for i,(x,z) in enumerate(((22.417,.994),(25.513,-.654),(25.897,1.622),(24.122,-.998),(22.336,.443))):
        p.put('harbor_grain' if i%2==0 else 'harbor_crate',x,.063,z,x*.17,.695,g)
    for x,z in ((26.013,-1.245),(23.837,-6.094),(25.697,-10.31)):
        p.put('lamp',x,.07,z,0,.87,g)
    # Grocers display deliveries next to the shop steps, leaving the storm
    # drains and the central walking lane clear.
    for x,z in ((4.667,-3.715),(7.692,-3.732),(8.381,-3.491),(11.318,-3.821)):
        p.put('harbor_crate',x,.094,z,x*.257,.699,g)
    for x in (5.661,9.916):p.put('harbor_grain',x,.078,-3.666,.029*x,.613,g)
    for x in (4.391,7.316,8.87,11.221,14.719,17.04,19.73,21.858):
        m.box(x,.087,-2.999,.572,.032,.248,'323b39',IRONWORK)
        for j in range(7):m.box(x+(j-3)*.071,.109,-2.999,.027,.032,.24,'7b8076',METAL)
    for x in (11.955,13.744):
        for j in range(9):
            z=-13.879+1.243*j
            m.box(x,.101,z,.092,.039,1.218,'564e41',STONE)
    for x,z in ((4.18,-12.343),(11.569,-11.034),(14.391,-11.049),(21.796,-12.431)):
        p.put('harbor_cask',x,.093,z,.661*x,.797,g)
    for x,z,l,angle in ((4.139,-8.054,2.139,0),(7.96,-7.847,3.687,0),(15.176,-8.267,2.814,0),
                        (19.693,-8.287,3.596,0),(21.966,-11.71,2.817,pi/2),(4.006,-11.68,3.074,pi/2)):
        with m.at(x,.069,z,angle):
            m.box(0,.143,0,l,.269,.149,'734d36',TIMBER)
            m.box(0,.281,0,l+.059,.051,.165,ASH,TIMBER)
            for j in (-1,1):m.box(l*.442*j,.171,0,.083,.365,.231,IRON,IRONWORK)
    for x,z in ((4.129,-4.21),(5.161,-7.996),(7.547,-4.748),(8.164,-7.26),(10.756,-7.815),(11.682,-4.33),
                (14.05,-4.83),(15.276,-4.378),(16.68,-4.377),(19.96,-4.188),(21.637,-4.149),(21.861,-7.225),
                (22.719,-9.717),(23.172,-7.059),(24.936,-5.976),(25.734,-9.696),(21.211,-13.904),
                (14.034,-12.177),(11.778,-13.923),(4.138,-13.021),(10.363,-10.348),(14.69,-10.314)):
        for i in range(6):
            p.put('bush%d'%rng.randrange(4),x+rng.uniform(-.393,.393),.047,z+rng.uniform(-.297,.297),
                  rng.random()*TAU,rng.uniform(.279,.886),g)


def _pumping_station(p):
    """The tailrace, low-pressure intake and service footbridge are one system.
    A low roof keeps the pumping station clear of the screen house silhouette."""
    m=p.m
    with m.at(.413,0,11.071):
        m.box(0,-.382,0,3.916,1.127,2.674,'6a6457',STONE)
        m.box(0,.188,0,4.083,.143,2.803,BUFF,STONE)
        m.box(0,1.046,0,3.633,1.81,2.357,'77422f',MASONRY)
        for s in (-1,1):
            with m.at(0,.216,1.255*s,0 if s>0 else pi):
                for j in (-1,0,1):
                    x=1.141*j
                    if j==0 and s<0:
                        with m.at(x,0,0):h._sliding_door(m,.873,1.237,GREEN)
                    else:h._sash(m,x,.911,0,.687,.931,j!=1,'a58c6e',2,1,1)
                    m.box(x,.833,-.035,1.153,1.666,.087,'834734',MASONRY)
                for j in (-1.5,-.5,.5,1.5):
                    m.box(1.146*j,.822,.036,.151,1.644,.162,'834334',MASONRY)
                    m.box(1.146*j,.142,.038,.194,.247,.203,'a19076',STONE)
                m.box(0,1.612,.051,3.717,.117,.189,BUFF,PLASTER)
                m.box(0,1.714,.053,3.823,.094,.203,GREEN,TIMBER)
            with m.at(1.819*s,.202,0,pi*.5*s):
                for x in (-.519,.519):h._sash(m,x,.893,0,.672,.879,True,'a38c68',1,1,0)
                m.face([(-1.271,1.716,.013),(1.271,1.716,.013),(0,2.581,.013)],'794837',MASONRY,Z)
                h._porthole(m,0,1.985,.025,.187,False)
                for t in (-1,1):m.beam((t*1.317,1.705,.09),(0,2.593,.09),.084,BUFF,PLASTER)
        m.roof(0,1.943,0,4.023,.868,2.849,'444e51',0,.094,SLATES)
        h._stack(m,-1.272,2.219,-.446,.926,.441,.432,'854b37',1)
        m.box(0,2.754,0,1.224,.313,.554,PITCH,IRONWORK)
        for s in (-1,1):
            for y in (2.684,2.769,2.854):m.box(0,y,s*.278,1.292,.039,.087,ASH,TIMBER)
        m.roof(0,2.887,0,1.536,.212,.834,GREEN,.166,.072,ROOF)
        # Timber deck driven into the river bed and pairs of intake elbows.
        for i in range(11):m.box(.399,.082,1.534+.17*i,4.268,.076,.151,tint(OAK,.824+.074*(i%4)),TIMBER)
        for x in (-1.647,.443,2.458):
            m.box(x,-.026,2.397,.158,.149,2.033,PINE,TIMBER)
            for z in (1.563,3.142):
                m.cyl(x,-2.324,z,.104,2.649,PINE,TIMBER,8,.097)
                m.cyl(x,.203,z,.112,.063,IRON,METAL,8)
                m.beam((x,-.681,z),(x,-.066,2.356),.104,OAK,TIMBER)
        for i,x in enumerate((-.119,.629)):
            h._pipe(m,[(x,.701,1.201),(x,.701,2.469),(x,.471,2.866),(x,-1.508,2.866)],
                    .118,'42675c' if i else '89603d',METAL,10,collars=True)
            for z in (1.649,2.204):
                m.box(x,.376,z,.081,.543,.112,IRON,IRONWORK)
                m.box(x,.161,z,.193,.063,.181,IRON,IRONWORK)
                h._profile(m,x,.701,z,.183,.044,11,'ae8056',METAL)
        _guard(m,(-1.633,.121,3.223),(-.336,.121,3.223),.471,.726,GREEN)
        _guard(m,(.963,.121,3.223),(2.441,.121,3.223),.471,.748,GREEN)
        _guard(m,(2.458,.118,1.511),(2.458,.118,3.216),.467,.883,GREEN)
        for j in range(8):
            x=1.857+.086*j
            m.box(x,.132,1.34,.079,.091,.465,ASH,TIMBER)
        # Auxiliary filter vessel with bronze unions.
        m.cyl(2.571,-.016,.331,.566,.284,'786656',STONE,12)
        m.cyl(2.571,.256,.331,.457,1.163,GREEN,IRONWORK,16)
        m.cyl(2.571,1.411,.331,.456,.207,STEEL_BLUE,METAL,16,.263)
        for y in (.298,.736,1.152,1.431):
            m.cyl(2.571,y,.331,.473,.047,'aa7a47',METAL,16)
        h._pipe(m,[(2.571,1.59,.331),(2.571,1.811,.331),(2.571,1.811,-.621),
                   (2.571,1.472,-.621),(1.692,1.472,-.621)],.067,'a47e4c',BRASSWORK,8,collars=True)
        h._gaslight(m,-1.643,1.946,1.518,.806)
    p.lights.append([-1.231,1.657,12.583,1.923,.733])
    p.steam.append([-.859,3.459,10.625,.196,.104])
    for x,z in ((-2.213,10.984),(-2.214,11.429),(-2.677,10.898),(3.789,11.377)):
        p.put('harbor_cask',x,-.022,z,x*.34,.917)
    # Low timber crossing back to the charcoal road.
    with m.at(-14.16,0,13.211):
        for i in range(39):
            m.box(0,.314,(i-19)*.201,1.416,.087,.182,tint('8c6037',.86+(i%4)*.084),TIMBER)
        for s in (-1,1):
            m.box(s*.483,.185,0,.121,.179,7.918,'704933',TIMBER)
            for j in range(6):
                z=(j-2.5)*1.507
                m.cyl(s*.596,-2.44,z,.087,3.282,'704731',TIMBER,7)
                m.cyl(s*.596,.798,z,.102,.043,PITCH,IRONWORK,7)
                if s>0:m.box(0,.121,z,1.409,.131,.22,PINE,TIMBER)
                if j:
                    m.beam((s*.57,.129,z),(s*.57,-.931,z-1.507),.089,PINE,TIMBER)
            m.box(s*.593,.752,0,.071,.073,7.821,ASH,TIMBER)
            m.box(s*.594,.511,0,.051,.059,7.798,OAK,TIMBER)
            m.prism((0,.158,s*4.461),(.718,0,0),(0,.083,0),(0,-.187,.582*s),OAK,TIMBER)
    p.lamp(-14.796,9.481,.337)
    p.lamp(-13.567,16.944,.336)
