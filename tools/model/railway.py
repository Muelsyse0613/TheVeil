"""Northern Railway 17 and the river crossing. Y up, local +X toward the head.

The two rails are at z = +/-0.49. Vehicles sit on their wheel treads, y = 0.
All geometry is original and can be rebuilt using the Python standard library.
The real-time renderer can turn the wheels by reading the motion tag in UV2.x.
"""
from forge import *

# Livery palette. Separate steel, oil-black iron, warm brass and lacquered parts
# let the metal rims and fillets carry highlights in the oblique light.
BLACK='192427'
BLACKER='131c20'
SEAL='243337'
EDGE='808986'
BUFF='d3ac63'
BRONZE='936536'
GILT='d7b363'
OLIVE='204b42'
TEAL='396353'
DEEP='183a35'
OCHRE='a7432b'
RED='8d3026'
DARKRED='592928'
PIVOT='a2967c'
CHROME='bbc2b9'
GUNMETAL='465358'
PEWTER='788787'
PATINA='53685e'
LAMPGLASS='fff0c1'
IRONBLACK='243138'
BOLT='79776b'
SILL='41322a'
OXIDE='704235'
SHINE='c6b38e'
PIT='1c2024'
GREEN_GLASS='303f3c'

# IDs 1..10 rotate whole wheelsets; 11 translates the side rod; 12 is the
# connecting rod; 13 the crosshead. Z>0 leads by a quarter revolution.
DRIVERS=(-1.12,-.12,.88)
AXLES=[*( (x,.45) for x in DRIVERS ),(1.76,.218),(2.4,.218),(-2.19,.276),
       (-1.24,.213),(-.73,.213),(.73,.213),(1.24,.213)]
THROW=.194
ROD=1.68
STACK=(1.92,2.66,0)
HEADLIGHT=(2.541,1.981,0)
# Locomotive centre, tender centre and 1st coal wagon centre. Further wagons
# follow at intervals of 3.77 along -X. The two couplers meet tip-to-tip.
OFFSETS=(0.,-4.885,-8.655)

def _crank(side):
    angle=-.79+(pi/2 if side>0 else 0)
    return (THROW*cos(angle), THROW*sin(angle))

# Add these definitions before vertex() in a dedicated material for the train.
# Inside vertex() call roll_train(VERTEX,NORMAL,TANGENT,BINORMAL,UV2.x).
# rail_distance is signed accumulated travel in local metres, not a per-frame step.
ROLLING_GLSL = """
uniform float rail_distance = 0.0;
const vec2 axle_centres[10] = vec2[10](
    vec2(-1.12,.45), vec2(-.12,.45), vec2(.88,.45), vec2(1.76,.218),
    vec2(2.4,.218), vec2(-2.19,.276), vec2(-1.24,.213), vec2(-.73,.213),
    vec2(.73,.213), vec2(1.24,.213));
void roll_train(inout vec3 v, inout vec3 n, inout vec3 t, inout vec3 b, float marker) {
    int tag=int(round(marker));
    if(marker<.98 || tag<=0 || tag>13 || abs(rail_distance)<.00001){return;}
    float a = 0.;
    vec2 pivot = vec2(0.);
    vec2 move = vec2(0.);
    if(tag<=10) {
        pivot=axle_centres[tag-1];
        a=-rail_distance/pivot.y;
    } else {
        float initial = -.79 + (v.z>0. ? 1.570796327 : 0.);
        float angle = initial-rail_distance/.45;
        vec2 q0=.194*vec2(cos(initial),sin(initial));
        vec2 q=.194*vec2(cos(angle),sin(angle));
        move=q-q0;
        if(tag==12){
            pivot=axle_centres[1]+q0;
            a=asin(q0.y/1.68)-asin(q.y/1.68);
        }
        if(tag==13){
            move=vec2(move.x+sqrt(1.68*1.68-q.y*q.y)-sqrt(1.68*1.68-q0.y*q0.y),0.);
        }
    }
    mat2 rot=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
    v.xy=pivot+rot*(v.xy-pivot)+move;
    n.xy=rot*n.xy;
    t.xy=rot*t.xy;
    b.xy=rot*b.xy;
}
"""

# ---------------------------------------------------------------------------
# Castings, edging and fittings

def _turn(m,o,axis,profile,c,k=METAL,n=20,arc=(0.,TAU),smooth=True):
    """Turn a stepped profile around any positive axis. Profile follows the
    outside from back to front, then the hollow inside back to the start.
    Cylinder normals are smooth, but shoulders retain their sharp boundaries."""
    u,v={X:(Y,Z),Y:(Z,X),Z:(X,Y)}[axis]
    az=[arc[0]+(arc[1]-arc[0])*i/n for i in range(n+1)]
    directions=[add(scale(u,cos(a)),scale(v,sin(a))) for a in az]
    rings=[[add(add(o,scale(axis,d)),scale(radial,r)) for radial in directions]
           for d,r in profile]
    for j,(a,b) in enumerate(zip(profile,profile[1:])):
        d=b[0]-a[0]
        dr=b[1]-a[1]
        if d==0 and dr==0:continue
        radius=(a[1]+b[1])*.5
        for i in range(n):
            corners=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if not a[1]:corners.pop(0)
            if not b[1]:corners.pop(-1)
            if len(corners)<3:continue
            norm=add(scale(directions[i],d),scale(axis,-dr))
            start=len(m.p)
            m.face([rings[r][s] for s,r in corners],c,k,norm)
            if len(m.p)==start:continue
            if not d or not smooth: continue
            for q,(s,r) in enumerate(corners):
                normal=m.vec(unit(add(scale(directions[s],d),scale(axis,-dr))))
                ix=start+3*q
                m.n[ix],m.n[ix+1],m.n[ix+2]=normal
                iu=ix//3*2
                m.uv[iu]=az[s]*radius*m.sz
                m.uv[iu+1]=-profile[r][0]*m.sz

def _disc(m,o,axis,a,b,r,c,k=METAL,n=20,lip=0):
    if lip>0:
        pr=[(a,0),(a,r-lip),(a+lip,r),(b-lip,r),(b,r-lip),(b,0)]
    else:pr=[(a,0),(a,r),(b,r),(b,0)]
    _turn(m,o,axis,pr,c,k,n)

def _strip(m,coords,r,c,k=METAL,n=7):
    for a,b in zip(coords,coords[1:]):
        m.rod(a,b,r,c,k,n,caps=False)

def _stud(m,x,y,z,r,c,axis=Z,side=1,k=METAL,n=6):
    # Cheap shallow domed rivet. Rear face rests against a plate, so no cap.
    a=(x,y,z)
    d=scale(axis,side)
    b=add(a,scale(d,r*.56))
    u=Y if axis==Z else Z if axis==X else X
    v=cross(d,u)
    rim=[add(a,add(scale(u,r*cos(i*TAU/n)),scale(v,r*sin(i*TAU/n)))) for i in range(n)]
    for i in range(n):m.face([rim[i-1],rim[i],b],c,k,d)

def _ring_xy(m,x,y,z,r,gauge,c,k=METAL,n=18):
    _turn(m,(x,y,z),Z,[(-gauge/2,r-gauge),(-gauge/2,r),(gauge/2,r),
                       (gauge/2,r-gauge),(-gauge/2,r-gauge)],c,k,n)

def _flange(m,x,y,z,axis,r,c=BRONZE,n=12):
    _disc(m,(x,y,z),axis,-.013,.013,r,c,BRASSWORK,n,.005)

def _rectangle(m,x,y,z,w,h,d,r,c,k=METAL):
    """Octagonal fillet on raised brass number plates, tool doors etc."""
    corners=[]
    for px,py in ((-w/2+r,h/2),(w/2-r,h/2),(w/2,h/2-r),(w/2,-h/2+r),
                  (w/2-r,-h/2),(-w/2+r,-h/2),(-w/2,-h/2+r),(-w/2,h/2-r)):
        corners.append((x+px,y+py,z-d*.5))
    back=[add(pt,(0,0,d)) for pt in corners]
    m.face(corners,c,k,(0,0,-1))
    m.face(back,c,k,Z)
    for i in range(8):
        m.face([corners[i-1],corners[i],back[i],back[i-1]],tint(c,.75),k,
               sub(mix(corners[i-1],back[i],.5),(x,y,z)))

def _number17(m,x,y,z,side,size=1):
    # Locally mirrored for an upright "17" on both sides of the cab.
    with m.at(x,y,z,0 if side==1 else pi,size):
        _rectangle(m,0,0,0,.408,.20,.026,.037,BUFF,BRASSWORK)
        _rectangle(m,0,0,.014,.379,.173,.012,.033,DARKRED,ENAMEL)
        for cx in (-.159,.159):_stud(m,cx,0,.021,.011,BUFF,Z,1,BRASSWORK)
        for a,b in (((-.115,.027),(-.064,.061)),((-.064,.061),(-.064,-.058)),
                    ((-.107,-.058),(-.029,-.058)),((.021,.057),(.119,.057)),
                    ((.119,.057),(.050,-.062)),((.021,.057),(.021,.029))):
            m.beam((*a,.026),(*b,.026),.013,'edd39b',BRASSWORK,.014)

def _buffer(m,x,y,z,s,small=False):
    mul=.82 if small else 1.
    m.rod((x,y,z),(x+s*.083,y,z),.086*mul,BLACKER,IRONWORK,10,.078*mul)
    m.rod((x+s*.08,y,z),(x+s*.158,y,z),.044*mul,EDGE,METAL,10)
    m.rod((x+s*.154,y,z),(x+s*.188,y,z),.097*mul,BLACK,IRONWORK,12,.105*mul)

def _coupling(m,x,side,compact=False):
    y=.47
    m.box(x,y,0,.102,.224 if not compact else .192,1.333,RED if not compact else SILL,METAL)
    m.box(x,y+.081,0,.133,.03,1.35,OCHRE if not compact else GUNMETAL,METAL)
    for s in (-1,1):
        _buffer(m,x+.047*side,y,s*.441,side,compact)
        for j in (-1,1):
            _stud(m,x+.052*side,y-.03,s*.441+j*.117,.018,BOLT,X,side)
    m.box(x+side*.097,y,0,.124,.118,.138,BLACKER,IRONWORK)
    m.beam((x+side*.145,y,0),(x+side*.261,y,0),.061,EDGE,METAL,.082)
    m.box(x+side*.261,y,0,.035,.09,.133,BLACK,IRONWORK)
    _strip(m,[(x+side*.102,y-.014,.093),(x+side*.109,y-.159,.093),
              (x+side*.215,y-.183,.045),(x+side*.251,y-.157,0)],.016,BLACKER,IRONWORK,6)

# ---------------------------------------------------------------------------
# Running gear

def _driver(m,x,r,s):
    # Open spokes, flanged steel tread, counterweight opposite the crank pin.
    o=(x,r,0)
    def side_turn(pr,c,k=METAL,n=32):
        _turn(m,o,Z,[(s*a,b) for a,b in (pr if s==1 else reversed(pr))],c,k,n)
    side_turn([(.432,r-.065),(.432,r-.008),(.44,r),(.526,r),(.537,r-.01),
               (.537,r-.04),(.523,r-.053),(.432,r-.065)],'858782')
    side_turn([(.444,r-.086),(.444,r-.042),(.537,r-.042),(.548,r-.051),
               (.548,r-.083),(.444,r-.086)],RED,ENAMEL)
    side_turn([(.549,r-.063),(.549,r-.053)],BUFF,BRASSWORK)
    for j in range(14):
        a=j*TAU/14
        axis=(cos(a),sin(a),0)
        m.beam(add((x,r,s*.494),scale(axis,.061)),add((x,r,s*.494),scale(axis,r-.078)),
               .053,RED,ENAMEL,.029)
    phase=atan2(_crank(s)[1],_crank(s)[0])
    arc_start=phase+pi-.774
    arc_end=phase+pi+.774
    section=[(.458,r-.175),(.458,r-.076),(.549,r-.076),(.549,r-.175),(.458,r-.175)]
    _turn(m,o,Z,[(s*a,b) for a,b in (section if s==1 else reversed(section))],DARKRED,ENAMEL,11,(arc_start,arc_end))
    for a,direction in ((arc_start,1),(arc_end,-1)):
        m.face([(x+rad*cos(a),r+rad*sin(a),s*z) for z,rad in section[:4]],DARKRED,ENAMEL,(sin(a)*direction,-cos(a)*direction,0))
    for j in range(5):
        angle=arc_start+.17+j*.299
        _stud(m,x+(r-.101)*cos(angle),r+(r-.101)*sin(angle),s*.55,.0105,BOLT,Z,s)
    dx,dy=_crank(s)
    m.beam((x,r,.509*s),(x+dx,r+dy,.509*s),.072,RED,ENAMEL,.098)
    for a,b,rad,c in ((.42,.555,.107,RED),(.555,.571,.071,BLACK),(.571,.578,.057,PIVOT)):
        m.rod((x,r,s*a),(x,r,s*b),rad,c,METAL,16)
    m.rod((x+dx,r+dy,s*.467),(x+dx,r+dy,s*.594),.063,RED,METAL,12)

def _small_wheel(m,x,r,s,detail):
    # Cast monobloc wheels for stock and bogies, with a dished face.
    side=1 if s>0 else -1
    coords=[(.431,0),(.431,r-.018),(.448,r-.002),(.521,r-.002),(.535,r-.013),
            (.535,r-.039),(.515,r-.052),(.509,.05),(.533,.043),(.533,0)]
    _turn(m,(x,r,0),Z,[(z*s,v) for z,v in (coords if side>0 else reversed(coords))],
          BLACK if not detail else DARKRED,IRONWORK,16 if detail else 12)
    m.rod((x,r,s*.452),(x,r,s*.518),r,PEWTER,METAL,16 if detail else 12,caps=False)
    if detail:
        _ring_xy(m,x,r,s*.543,r-.028,.022,RED,ENAMEL,16)
        for i in range(8):
            a=TAU*i/8
            m.beam((x+.05*cos(a),r+.05*sin(a),s*.529),(x+(r-.048)*cos(a),r+(r-.048)*sin(a),s*.529),.017,RED)
        m.rod((x,r,s*.522),(x,r,s*.565),.05,BRONZE,BRASSWORK,10)

def _wheelsets(m,stock=False):
    for j,(x,r) in enumerate(AXLES):
        if stock!=(j>=6):continue
        m.rod((x,r,-.44),(x,r,.44),.051,BLACK,IRONWORK,8,caps=False)
        with m.motion(j+1):
            for s in (-1,1):
                if j<3:_driver(m,x,r,s)
                else:_small_wheel(m,x,r,s,not stock)

def _valvegear(m,s):
    dx,dy=_crank(s)
    end_x=DRIVERS[1]+dx+sqrt(ROD*ROD-dy*dy)
    # The coupling rod joins all three cranks at the same angle.
    with m.motion(11):
        for a,b in zip(DRIVERS,DRIVERS[1:]):
            m.beam((a+dx,.45+dy,s*.59),(b+dx,.45+dy,s*.59),.052,'abb3b0',METAL,.062)
            m.box((a+b)*.5+dx,.45+dy,s*.616,.727,.021,.006,RED,ENAMEL)
        for x in DRIVERS:
            for a,b,r,c in ((.554,.637,.072,'a8aaa3'),(.637,.652,.049,BRONZE),(.652,.665,.03,BLACKER)):
                m.rod((x+dx,.45+dy,s*a),(x+dx,.45+dy,s*b),r,c,METAL,12)
    with m.motion(12):
        a=(DRIVERS[1]+dx,.45+dy,s*.682)
        b=(end_x,.45,s*.682)
        m.beam(a,b,.048,CHROME,METAL,.071)
        m.beam(add(mix(a,b,.09),(0,0,.026*s)),add(mix(a,b,.92),(0,0,.026*s)),.007,GUNMETAL,METAL,.022)
        for x,y,z in (a,b):
            m.rod((x,y,s*.646),(x,y,s*.727),.079,BOLT,METAL,16)
            m.rod((x,y,s*.727),(x,y,s*.74),.051,BUFF,BRASSWORK,12)
            m.rod((x,y,s*.74),(x,y,s*.752),.032,BLACK,METAL,8)
    # Fixed crosshead slides and the moving piston.
    with m.motion(13):
        m.box(end_x,.45,s*.634,.157,.162,.052,IRONBLACK,METAL)
        for j in [-1,1]:m.box(end_x,.45+.081*j,s*.643,.192,.025,.078,EDGE,METAL)
        m.rod((end_x,.45,s*.631),(end_x+.614,.45,s*.631),.034,CHROME,METAL,9)
    for j in [-1,1]:
        m.box(1.595,.45+.11*j,s*.643,.707,.032,.072,PEWTER,METAL)
    m.box(1.265,.699,s*.596,.068,.511,.061,BLACKER,IRONWORK)
    for j in range(3):
        x=DRIVERS[j]
        a=(x-.367,.782,s*.427)
        b=(x-.413,.665,s*.427)
        m.beam(a,b,.076,BLACKER)
        m.rod((x,.748,s*.355),(x,.882,s*.355),.083,BLACK,METAL,8)
    # Twin cylinders, relief drain, steam chest and bent supply pipe.
    axis=(0,.45,s*.632)
    _turn(m,axis,X,[(1.871,0),(1.871,.091),(1.921,.121),(1.936,.177),(1.993,.182),
                    (2.37,.182),(2.411,.155),(2.424,0)],IRONBLACK,IRONWORK,20)
    for x in [1.965,2.34]:
        _disc(m,axis,X,x-.024,x+.024,.19,'8c7560',METAL,20,.006)
    _disc(m,axis,X,2.419,2.439,.156,BLACK,METAL,18,.004)
    for j in range(8):
        a=j*pi/4
        _stud(m,2.44,.45+.129*cos(a),s*.632+.129*sin(a),.014,BRONZE,X)
    m.box(2.17,.671,s*.615,.49,.161,.256,DEEP,METAL)
    m.box(2.17,.743,s*.62,.545,.043,.317,BRONZE,BRASSWORK)
    _strip(m,[(2.19,.725,s*.621),(2.19,.817,s*.621),(2.19,.876,s*.555),
              (2.19,.885,s*.286),(2.19,1.182,s*.242)],.043,BLACKER,IRONWORK,10)
    _strip(m,[(2.11,.329,s*.743),(2.11,.232,s*.743),(2.245,.182,s*.743)],
           .018,BRONZE,BRASSWORK,7)
    _flange(m,2.11,.26,.743*s,Y,.043)

def _underframe(m):
    m.box(0,.769,0,5.429,.258,.657,BLACKER,IRONWORK)
    for side in (-1,1):
        _coupling(m,side*2.7215,side)
        m.box(0,.637,side*.325,5.36,.296,.052,DARKRED,METAL)
        m.box(0,.872,side*.426,5.38,.152,.063,BLACK,IRONWORK)
        for x,l,ht in ((1.93,1.278,.302),(-2.127,1.066,.379)):
            m.box(x,ht,side*.389,l,.159,.081,BLACK,IRONWORK)
            m.beam((x-l*.48,ht+.013,side*.389),(x-l*.17,.729,side*.389),.073,DARKRED,METAL)
            m.beam((x+l*.48,ht+.013,side*.389),(x+l*.17,.729,side*.389),.073,DARKRED,METAL)
        for x in (-2.478,-1.573,-.603,.384,1.433,2.418):
            m.beam((x,.724,side*.306),(x,.929,side*.678),.081,IRONBLACK,METAL)
        # Cab steps have positive tread thickness and a small brass nosing.
        for x in (-2.622,-2.302):
            m.beam((x,.849,side*.642),(x,.193,side*.701),.041,BLACK,METAL)
        for j in range(4):
            x=-2.46
            z=side*(.717-j*.015)
            y=.216+.18*j
            m.box(x,y,z,.401,.041,.166,BLACK,IRONWORK)
            m.box(x,y+.012,z+side*.08,.404,.024,.017,BRONZE,BRASSWORK)
    # Running plate is raised over the main wheels; a step in the footboard
    # leaves the front of the smokebox clear for inspection.
    for center,w,y in ((-.588,4.317,.967),(2.238,1.011,.888)):
        m.box(center,y,0,w,.064,1.411,BLACKER,IRONWORK)
        for s in (-1,1):
            m.box(center,y-.024,s*.708,w,.062,.027,DARKRED,METAL)
            m.box(center,y+.026,s*.708,w,.013,.026,BUFF,BRASSWORK)
    for s in (-1,1):
        m.beam((1.52,.96,s*.349),(1.77,.884,s*.349),.714,BLACKER,IRONWORK,.068)
        m.beam((1.52,.957,s*.712),(1.77,.881,s*.712),.026,DARKRED,METAL,.075)
        m.beam((1.52,.997,s*.715),(1.77,.921,s*.715),.021,BUFF,BRASSWORK,.013)
        for j in range(26):
            _stud(m,-2.652+j*.167,.94,s*.725,.0101,BOLT,Z,s,n=5)
        for j in range(42):
            m.box(-1.373+.07*j,1.001,s*.586,.012,.006,.184,'4d5756',METAL)
        m.box(2.51,.731,s*.576,.13,.258,.098,BLACK,IRONWORK)
        m.beam((2.51,.638,s*.578),(2.707,.481,s*.531),.073,EDGE,IRONWORK)
    for x in (-2.641,-1.349,-.43,.57,1.595,2.613):
        m.box(x,.706,0,.121,.134,1.152,IRONBLACK,METAL)
    # Short whaleback pilot with individually raked ribs.
    for s in (-1,1):
        m.beam((2.971,.102,0),(2.805,.102,.714*s),.046,DARKRED,METAL)
        m.beam((2.971,.148,0),(2.805,.148,.714*s),.037,RED,ENAMEL)
    for j in range(-8,9):
        z=j*.0865
        m.beam((2.761,.381,z*.839),(2.964-.235*abs(z),.117,z),.033,RED,METAL,.038)

def _smokebox(m):
    o=(0,1.431,0)
    _turn(m,o,X,[(1.372,0),(1.372,.538),(1.439,.548),(2.23,.548),(2.27,.529),
                   (2.27,0)],SEAL,IRONWORK,36)
    # Overlapping rolled bands at the chimney seam and the boiler face.
    _disc(m,o,X,1.421,1.467,.558,BLACKER,METAL,36,.006)
    _disc(m,o,X,2.192,2.25,.559,BLACKER,METAL,36,.005)
    _disc(m,o,X,2.267,2.291,.509,'635742',BRASSWORK,36,.006)
    _disc(m,o,X,2.291,2.304,.484,BLACKER,IRONWORK,36,.004)
    _turn(m,o,X,[(2.304,.459),(2.329,.441),(2.345,.405),(2.359,.335),
                 (2.374,.22),(2.376,0)],BLACK,METAL,32)
    for i in range(26):
        a=i*TAU/26
        p=(2.305,1.431+.477*cos(a),.477*sin(a))
        _stud(m,*p,.0114,PIVOT,X)
    for i in range(10):
        a=i*TAU/10+.21
        p=(2.331,1.431+.418*cos(a),.418*sin(a))
        q=(2.373,1.431+.357*cos(a),.357*sin(a))
        m.beam(p,q,.03,'8e8880',METAL)
        m.rod(sub(p,(.034,0,0)),add(p,(.018,0,0)),.029,GUNMETAL,METAL,8)
        _stud(m,p[0]+.019,*p[1:],.02,SHINE,X)
    for x in [1.404,2.16]:
        for i in range(21):
            a=-pi*.58+i*pi*1.16/20
            p=(x,1.431+.545*cos(a),.545*sin(a))
            m.rod(p,add(p,(0,.015*cos(a),.015*sin(a))),.0123,GUNMETAL,METAL,6)
    _disc(m,o,X,2.369,2.428,.086,BRONZE,BRASSWORK,24,.012)
    _disc(m,o,X,2.426,2.452,.042,BUFF,BRASSWORK,14)
    for j in range(3):
        a=j*TAU/3-1.12
        p=(2.406,1.431+.191*cos(a),.191*sin(a))
        m.rod((2.402,1.431,0),p,.0141,BUFF,BRASSWORK,7)
        m.rod(p,add(p,(.018,0,0)),.024,GILT,BRASSWORK,8)
    # Front door hinge knuckles.
    for dy in (-.128,.128):
        m.beam((2.342,1.431+dy,.296),(2.342,1.431+dy,.499),.04,EDGE,METAL,.055)
        m.cyl(2.335,1.393+dy,.478,.032,.091,GUNMETAL,METAL,8)
    # Headboard lantern, cast brass cowl and registration number.
    m.box(2.377,1.797,0,.138,.162,.223,BLACKER,METAL)
    m.box(2.373,1.842,0,.254,.037,.314,BRONZE,BRASSWORK)
    a=(0,HEADLIGHT[1],0)
    _disc(m,a,X,2.222,2.456,.136,BLACKER,IRONWORK,24,.014)
    _turn(m,a,X,[(2.408,.143),(2.48,.149),(2.513,.156),(2.53,.142),
                 (2.53,.125),(2.477,.121)],GILT,BRASSWORK,24)
    _turn(m,a,X,[(2.512,.125),(HEADLIGHT[0],.078),(HEADLIGHT[0],0)],
          LAMPGLASS,BEACON,24)
    _turn(m,a,X,[(2.473,.156),(2.572,.163),(2.575,.154),(2.473,.151)],
          DARKRED,METAL,12,(-1.2,1.2))
    for s in (-1,1):
        m.cyl(2.617,.917,.51*s,.061,.104,BRONZE,BRASSWORK,10)
        m.cyl(2.617,1.021,.51*s,.052,.083,LAMPGLASS,LAMP,10)
        m.cyl(2.617,1.102,.51*s,.074,.046,BLACK,IRONWORK,10,.036)
        _strip(m,[(2.51,.949,s*.66),(2.51,1.265,s*.66),(2.476,1.307,s*.659),
                  (2.3,1.328,s*.614),(2.211,1.346,s*.549)],.019,BRONZE,BRASSWORK,7)
    # Tapered chimney with a hollow flared cap and copper coping.
    x=STACK[0]
    m.cyl(x,1.908,0,.246,.09,BLACK,METAL,28,.231)
    _turn(m,(x,0,0),Y,[(1.941,.237),(2.001,.216),(2.043,.166),(2.112,.149),
             (2.402,.173),(2.534,.224),(2.584,.246),(2.65,.251),
             (2.66,.226),(2.624,.193),(2.479,.142),(2.023,.126),(2.023,0)],BLACKER,IRONWORK,32)
    _turn(m,(x,0,0),Y,[(2.49,.207),(2.518,.231),(2.556,.245),(2.561,.235)],
          BRONZE,BRASSWORK,32)
    _turn(m,(x,0,0),Y,[(2.583,.25),(2.594,.263),(2.635,.268),(2.653,.256),(2.662,.227)],
          BUFF,BRASSWORK,32)
    _turn(m,(x,0,0),Y,[(1.989,.222),(2.036,.184),(2.053,.162)],EDGE,METAL,28)

def _boiler(m):
    o=(0,1.431,0)
    # Jacket seams and bands are circumferential rather than painted stripes.
    _turn(m,o,X,[(-1.63,0),(-1.63,.552),(-1.302,.552),(-.993,.51),
                 (1.364,.51),(1.426,.537),(1.426,0)],OLIVE,ENAMEL,36)
    for x,r in [(-1.27,.556),(-.972,.519),(-.374,.519),(.212,.519),(.83,.519),(1.355,.524)]:
        _turn(m,o,X,[(x-.032,r-.015),(x-.021,r+.003),(x+.021,r+.003),(x+.032,r-.017)],
              DEEP,IRONWORK,32)
        _turn(m,o,X,[(x-.012,r+.002),(x-.008,r+.01),(x+.008,r+.01),(x+.012,r+.002)],
              GILT,BRASSWORK,32)
    # Main steam dome and the smaller sand dome have different silhouettes.
    for x,sz in ((-.70,1.),(.52,.835)):
        with m.at(x,1.917,0,size=sz):
            _turn(m,(0,0,0),Y,[(-.055,.25),(.025,.269),(.051,.242),(.069,.183),
                       (.115,.171),(.301,.171),(.346,.161),(.375,.139),(.407,.093),(.418,0)],
                  TEAL if sz==1 else BRONZE,ENAMEL if sz==1 else BRASSWORK,24)
            _turn(m,(0,0,0),Y,[(.245,.17),(.257,.184),(.281,.185),(.292,.171)],
                  BUFF,BRASSWORK,24)
            _turn(m,(0,0,0),Y,[(.035,.258),(.048,.256),(.06,.22)],BRONZE,BRASSWORK,24)
            m.cyl(0,.413,0,.046,.035,BUFF,BRASSWORK,12,.039)
    for s in (-1,1):
        # Whistle and safety valves next to the cab.
        x=-1.167
        z=s*.13
        m.cyl(x,1.909,z,.064,.214,BRONZE,BRASSWORK,12,.044)
        m.cyl(x,2.069,z,.074,.045,EDGE,METAL,12)
        h=.126 if s<0 else .197
        m.cyl(x,2.128,z,.05,h,GILT,BRASSWORK,14,.062)
        m.cyl(x,2.128+h,z,.036,.024,BUFF,BRASSWORK,10)
        m.cyl(x,2.108,z,.022,.039,BLACKER,METAL,8)
        # Handrail stanchions, washout covers, feed pumps and lagged steam line.
        for x in (-1.306,-.927,-.36,.152,.745,1.335,1.787,2.102):
            m.rod((x,1.548,s*.476),(x,1.592,s*.602),.0135,GUNMETAL,METAL,8)
            m.rod((x-.021,1.592,s*.602),(x+.021,1.592,s*.602),.026,BUFF,BRASSWORK,8)
        m.rod((-1.447,1.592,s*.602),(2.133,1.592,s*.602),.0147,SHINE,BRASSWORK,9)
        _strip(m,[(2.133,1.592,s*.602),(2.182,1.579,s*.591),(2.216,1.543,s*.543)],
               .0147,SHINE,BRASSWORK,9)
        coords=[(-1.49,1.16,s*.582),(-.30,1.16,s*.582),(-.033,1.231,s*.566),
                (1.421,1.231,s*.566),(1.537,1.185,s*.57),(1.641,1.053,s*.556),(1.725,.83,s*.46)]
        _strip(m,coords,.042,'474c48',METAL,12)
        for x in (.026,.257,.91,1.33):_flange(m,x,1.231,s*.566,X,.055)
        for x in (-1.34,-.77,-.453):
            _flange(m,x,1.16,.582*s,X,.059,GUNMETAL)
        _strip(m,[(-1.55,1.101,s*.619),(.386,1.101,s*.619),(.592,1.144,s*.603),
                  (1.429,1.144,s*.603),(1.467,.953,s*.603)],.0193,GILT,BRASSWORK,9)
        for x,d in ((-.702,.32),(.533,-.274)):
            _strip(m,[(x,2.049,s*.124),(x,2.049,s*.214),(x,1.873,s*.333),
                      (x+d,1.624,s*.518),(x+d,1.048,s*.54),
                      (x+d,.869,.501*s)],.0213,BRONZE,BRASSWORK,9)
            _flange(m,x+d,1.464,.525*s,Y,.029)
            _flange(m,x,1.866,.338*s,Y,.032)
        # Air pump with cooling fins and curved return pipe, single sided.
        if s<0:
            for j in range(2):
                x=1.008+j*.188
                y=1.048
                m.cyl(x,y,-.631,.084,.445,BLACKER,IRONWORK,12)
                for t in range(6):m.cyl(x,y+.023+.061*t,-.631,.092,.019,PEWTER,METAL,12)
                m.cyl(x,y+.41,-.631,.091,.058,BRONZE,BRASSWORK,12,.066)
                m.cyl(x,y+.458,-.631,.022,.124,BUFF,BRASSWORK,8)
                m.rod((x,1.626,-.63),(x,1.626,-.448),.019,BUFF,BRASSWORK,8)
            m.box(1.101,1.649,-.63,.274,.036,.061,BRONZE,BRASSWORK)
    # Cast brass bell under its yoke.
    x=1.094
    m.cyl(x,1.88,0,.128,.121,BLACK,IRONWORK,12,.096)
    for s in (-1,1):
        m.beam((x,1.938,s*.168),(x,2.197,s*.136),.036,IRONBLACK,IRONWORK)
    m.rod((x,2.184,-.18),(x,2.184,.18),.024,BRONZE,BRASSWORK,10)
    _turn(m,(x,0,0),Y,[(2.016,.107),(2.007,.122),(2.028,.127),(2.069,.088),
                       (2.16,.067),(2.179,.034),(2.179,0)],GILT,BRASSWORK,20)
    m.cyl(x,1.994,0,.025,.082,BRONZE,BRASSWORK,9)
    _smokebox(m)

def _arched_roof(m,x0,x1,y,rise,r,thick,c,k,n=12):
    """Elliptical rolled rain roof, including its dark underside and gutters."""
    points=[(y+rise*cos(i*pi/n),r*sin(i*pi/n)) for i in range(-n//2,n//2+1)]
    for (a,z),(b,w) in zip(points,points[1:]):
        top=[(x0,a,z),(x1,a,z),(x1,b,w),(x0,b,w)]
        bot=[add(p,(0,-thick,0)) for p in top]
        m.face(top,c,k,Y)
        m.face(bot,BLACKER,IRONWORK,(0,-1,0))
        for j,q,s in [(0,3,-1),(1,2,1)]:
            m.face([top[j],bot[j],bot[q],top[q]],EDGE,METAL,(s,0,0))
    for s in [-1,1]:
        m.box((x1+x0)*.5,y-thick*.5,s*r,x1-x0,.072,.052,BLACK,METAL)
        m.box((x1+x0)*.5,y-.011,s*(r+.029),x1-x0,.012,.009,BUFF,BRASSWORK)

def _cab(m):
    # Tall open-backed cab. The actual driver and fireman can be added by an
    # instance, so all controls and handrails stay accessible from the footplate.
    m.box(-2.086,1.017,0,1.284,.057,1.38,'4f3a2e',TIMBER)
    m.box(-1.479,1.626,0,.078,1.217,1.367,OLIVE,ENAMEL)
    for s in (-1,1):
        z=.666*s
        m.box(-1.955,1.257,z,.994,.466,.053,OLIVE,ENAMEL)
        for j in (-1,1):m.box(-1.958+j*.452,1.242,z+.032*s,.012,.34,.011,BUFF,BRASSWORK)
        for y in (1.076,1.415):m.box(-1.957,y,z+.032*s,.911,.012,.011,BUFF,BRASSWORK)
        _number17(m,-1.944,1.253,s*.704,s)
        m.box(-1.951,1.487,z,.993,.049,.086,'836344',TIMBER)
        m.box(-1.953,1.531,z,.998,.038,.062,DEEP,ENAMEL)
        # Bevelled window corners and fine brass beads around the rebates.
        for j in range(2):
            x=-1.734-.456*j
            _rectangle(m,x,1.818,z,.449,.606,.049,.081,BLACK,IRONWORK)
            _rectangle(m,x,1.818,z+s*.017,.428,.571,.031,.061,BUFF,BRASSWORK)
            for side in (-1,1):
                _rectangle(m,x,1.818,z+s*.043*side,.361,.509,.009,.054,'d38f4e' if j else GREEN_GLASS,
                           WINDOW if j else DARK_GLASS)
                m.box(x,1.912,z+s*.055*side,.371,.022,.012,BRONZE,BRASSWORK)
                m.box(x,1.819,z+s*.055*side,.019,.508,.012,BRONZE,BRASSWORK)
        for x in (-1.5,-1.963,-2.418):
            m.box(x,1.844,z,.053,.683,.093,TEAL,ENAMEL)
        m.box(-2.081,2.167,z,1.277,.097,.099,TEAL,ENAMEL)
        m.box(-2.674,1.619,z,.058,1.185,.067,DEEP,METAL)
        for y in (1.046,1.271,1.451,1.753,1.924,2.157):
            _stud(m,-2.674,y,.701*s,.0099,BUFF,Z,s,BRASSWORK)
        _strip(m,[(-2.675,1.026,s*.68),(-2.675,1.036,s*.761),(-2.675,1.883,s*.761),
                  (-2.675,1.913,s*.681)],.017,BUFF,BRASSWORK,7)
        _strip(m,[(-2.417,1.005,s*.676),(-2.417,1.028,s*.757),(-2.417,1.963,s*.757),
                  (-2.417,1.987,s*.67)],.0157,SHINE,BRASSWORK,7)
        m.beam((-2.659,1.055,z),(-2.424,1.239,z),.044,DEEP,METAL)
        # Round spectacles above the shoulder of the boiler.
        o=(-1.438,1.978,.46*s)
        _disc(m,o,X,0,.027,.164,DARKRED,METAL,20,.005)
        _disc(m,o,X,.023,.041,.152,GILT,BRASSWORK,20,.004)
        _disc(m,o,X,.041,.047,.127,GREEN_GLASS,DARK_GLASS,20)
        m.rod(add(o,(.053,-.125,0)),add(o,(.053,.125,0)),.01,BUFF,BRASSWORK,7)
        for x in [-1.558,-1.664,-1.776,-2.144,-2.278,-2.349]:
            for y in (1.045,1.447):
                _stud(m,x,y,s*.691,.0104,PEWTER,Z,s)
        m.beam((-2.675,2.136,z),(-2.675,2.238,z*.61),.051,DEEP,ENAMEL)
    m.box(-2.668,2.182,0,.092,.134,1.318,DEEP,ENAMEL)
    m.box(-2.72,2.172,0,.008,.019,1.17,GILT,BRASSWORK)
    # Backhead, firedoor, pressure gauges and regulator.
    m.box(-1.59,1.371,0,.195,.651,.973,IRONBLACK,IRONWORK)
    _disc(m,(0,1.292,0),X,-1.703,-1.68,.208,GUNMETAL,METAL,20)
    _disc(m,(0,1.292,0),X,-1.714,-1.702,.174,BLACKER,METAL,20)
    for j in range(5):
        m.box(-1.723,1.253,.055*(j-2),.019,.084,.023,'ed8042',WINDOW)
    for s in (-1,1):
        o=(0,1.914,s*.253)
        _disc(m,o,X,-1.613,-1.515,.108,BRONZE,BRASSWORK,16)
        _disc(m,o,X,-1.62,-1.613,.084,'d5cfac',PLAIN,16)
        m.beam((-1.624,1.914,s*.253),(-1.625,1.954,s*.218),.012,BLACKER)
        _strip(m,[(-1.584,1.819,s*.253),(-1.584,1.757,s*.253),
                  (-1.584,1.73,s*.421),(-1.604,1.371,s*.421)],.016,BUFF,BRASSWORK,7)
        _disc(m,(0,1.568,s*.335),X,-1.774,-1.683,.039,RED,ENAMEL,8)
    m.beam((-1.685,1.662,0),(-1.951,1.891,-.068),.03,GUNMETAL,METAL)
    m.rod((-1.953,1.884,-.112),(-1.953,1.908,-.024),.029,RED,ENAMEL,8)
    m.box(-2.159,1.239,.446,.079,.409,.075,BLACK,METAL)
    m.box(-2.159,1.438,.446,.306,.074,.304,'56362b',TIMBER)
    _arched_roof(m,-2.845,-1.327,2.208,.179,.789,.053,'253537',IRONWORK,16)
    for x in [-2.735,-2.39,-1.81,-1.459]:
        _arched_roof(m,x-.017,x+.017,2.222,.182,.784,.019,PEWTER,METAL,12)
    m.box(-2.098,2.401,0,.53,.131,.464,DEEP,METAL)
    for s in (-1,1):
        for j in range(4):
            m.box(-2.098,2.358+j*.028,s*.234,.472,.014,.023,BLACK,IRONWORK)
    _arched_roof(m,-2.416,-1.78,2.464,.044,.281,.025,'3b4848',METAL,8)

def locomotive():
    m=Mesh('loco')
    _wheelsets(m)
    for s in (-1,1):_valvegear(m,s)
    _underframe(m)
    _boiler(m)
    _cab(m)
    return m

def train(engine):
    return locomotive() if engine else _wagon(False)

# ---------------------------------------------------------------------------
# Coal and water

def _coal_heap(m,x,y,length,width,height,seed):
    """Fill the bunker to its rim with an irregular continuous coal bank.
    Overlapping broken facets then pick up the highlights of individual lumps."""
    rng=random.Random(seed)
    def base(a,b):
        return y+height*(1-abs(a)**1.5)*(1-abs(b)**1.8)*(.87+.16*sin(a*6+.5*b)+.08*cos(a*11-b))
    nx,nz=int(length*7),8
    last=[]
    for j in range(nz+1):
        row=[]
        for i in range(nx+1):
            a=2*(i+(rng.uniform(-.28,.28) if 0<i<nx else 0))/nx-1
            b=2*(j+(rng.uniform(-.28,.28) if 0<j<nz else 0))/nz-1
            row.append((x+a*length*.5,base(a,b)+rng.uniform(-.027,.031),b*width*.5))
        if j:
            for i in range(nx):
                for v in [[row[i],last[i],row[i+1]],[last[i],last[i+1],row[i+1]]]:
                    m.face(v,tint('24292c',rng.uniform(.56,1.23)),METAL,Y)
        last=row
    # Angular graphite and milky slate flecks on the broken top.
    for _ in range(int(length*width*30)):
        a=rng.uniform(-.937,.937)
        b=rng.uniform(-.87,.87)
        xx=x+a*length*.5
        zz=b*width*.5
        yy=base(a,b)
        # Keep all corners inside the rim, including on the tapered bunker.
        r=min(rng.uniform(.052,.154),(1.-abs(a))*length*.41,(1.-abs(b))*width*.41)
        angle=rng.random()*TAU
        top=(xx+r*.23,yy+r*rng.uniform(.28,.71),zz-r*.18)
        corners=[]
        for j in range(5):
            th=angle+j*TAU/5
            rr=r*rng.uniform(.69,1.2)
            px=xx+rr*cos(th)
            pz=zz+rr*sin(th)
            py=base(2*(px-x)/length,2*pz/width)-rng.uniform(.016,.059)
            corners.append((px,py,pz))
        for i in range(5):
            m.face([corners[i-1],corners[i],top],tint('232a2e',rng.uniform(.5,1.95)),METAL,Y)

def _trucks(m):
    _wheelsets(m,True)
    m.box(0,.511,0,3.312,.163,1.206,BLACK,IRONWORK)
    m.box(0,.603,0,3.365,.063,1.324,SILL,TIMBER)
    for s in (-1,1):
        _coupling(m,s*1.6065,s,True)
        m.box(0,.501,s*.596,3.3,.119,.071,BLACK,METAL)
        m.box(0,.564,s*.625,3.327,.029,.051,GUNMETAL,METAL)
        for f in (-1,1):
            x=f*.985
            m.box(x,.291,s*.555,.846,.079,.078,GUNMETAL,IRONWORK)
            for j in (-1,1):
                m.box(x+j*.255,.216,s*.561,.118,.143,.082,SEAL,IRONWORK)
                m.box(x+j*.255,.224,s*.606,.091,.078,.017,EDGE,METAL)
                m.beam((x,.136,s*.578),(x+j*.26,.214,s*.578),.04,BLACKER,METAL)
                m.beam((x,.18,s*.578),(x+j*.26,.241,s*.578),.025,PEWTER,METAL)
            m.box(x,.28,s*.573,.098,.299,.079,BLACKER,METAL)
            m.box(x,.327,s*.56,.288,.084,.084,EDGE,METAL)
        m.beam((-1.31,.439,s*.469),(-.37,.213,s*.469),.027,PEWTER,METAL)
        m.box(0,.213,s*.469,.748,.027,.027,PEWTER,METAL)
        m.beam((.37,.213,s*.469),(1.31,.439,s*.469),.027,PEWTER,METAL)
        m.box(0,.319,s*.469,.036,.218,.036,BLACKER,METAL)

def _boxcar(m):
    rng=random.Random(607)
    _coal_heap(m,0,1.304,3.182,1.141,.268,178)
    for s in (-1,1):
        m.box(0,.984,.58*s,3.24,.729,.072,'473725',TIMBER)
        m.box(1.588*s,.984,0,.058,.729,1.247,'362e29',TIMBER)
        for i in range(5):
            y=.709+i*.143
            color=tint('865334',rng.uniform(.73,1.15))
            m.box(0,y,.628*s,3.265,.134,.039,color,TIMBER)
            m.box(1.639*s,y,0,.04,.134,1.248,tint('775232',rng.uniform(.7,1.14)),TIMBER)
        m.box(0,1.364,s*.612,3.356,.043,.153,GUNMETAL,METAL)
        m.box(1.639*s,1.364,0,.089,.042,1.241,GUNMETAL,METAL)
        for j in range(5):
            x=-1.60+.8*j
            m.box(x,.976,.662*s,.088,.777,.047,'424538',IRONWORK)
            for y in (.664,.998,1.29):
                _stud(m,x,y,.688*s,.0169,BOLT,Z,s,n=5)
            m.box(x,.589,.674*s,.103,.088,.044,'343a3c',METAL)
        for j in (-1,1):
            m.box(1.666*s,.976,j*.489,.04,.755,.077,BLACK,IRONWORK)
            m.beam((1.576*j,1.299,s*.648),(.856*j,.661,s*.648),.027,'4d4439',IRONWORK,.055)
            m.beam((1.674*s,.676,j*.483),(1.674*s,1.27,0),.022,GUNMETAL,METAL,.043)
            m.box(j*.478,.665,s*.676,.203,.058,.07,OXIDE,METAL)
        m.box(.399*s,1.072,s*.663,.563,.232,.012,'303937',ENAMEL)
        for j,width in enumerate([.42,.34,.183]):
            m.box(.399*s-(.42-width)*s*.5,1.127-j*.057,s*.675,width,.015,.006,'b6a683',PLAIN)

def _water_tank(m):
    m.box(0,.995,0,3.232,.74,1.231,OLIVE,ENAMEL)
    m.box(0,1.359,0,3.295,.068,1.325,BLACK,METAL)
    for s in (-1,1):
        for y in (.671,1.293):
            m.box(0,y,s*.626,3.213,.052,.036,DEEP,ENAMEL)
            m.box(0,y,s*.649,3.19,.01,.014,BUFF,BRASSWORK)
        m.box(-1.632,.974,s*.507,.055,.747,.094,BLACK,IRONWORK)
        for j in range(5):
            x=j*.785-1.57
            m.box(x,.979,.631*s,.047,.706,.032,DEEP,METAL)
            for y in (.732,.846,.962,1.078,1.193):
                _stud(m,x,y,.648*s,.011,PEWTER,Z,s)
        for i in range(18):
            for y in (.677,1.309):_stud(m,-1.486+.175*i,y,.652*s,.0116,BOLT,Z,s)
        for x in (-1.52,1.52):m.box(x,.979,.655*s,.014,.616,.013,BUFF,BRASSWORK)
        _number17(m,0,1.009,.657*s,s,1.26)
        # Coal bunker plate slopes down at the cab end.
        profile=[(-.949,1.385),(1.432,1.385),(1.432,1.523),
                 (1.13,1.822),(-.653,1.822),(-.949,1.561)]
        for dz in [-1,1]:
            m.face([(x,y,(.543+dz*.035)*s) for x,y in profile],
                   TEAL if dz>0 else BLACK,ENAMEL,(0,0,s*dz))
        for (a,b),(u,v) in zip(profile,profile[1:]+profile[:1]):
            m.beam((a,b,s*.543),(u,v,s*.543),.094,BLACKER,IRONWORK,.041)
            if min(b,v)>1.49:m.beam((a,b,s*.591),(u,v,s*.591),.015,BRONZE,BRASSWORK)
        for x in (-.541,.966):
            m.box(x,1.604,.588*s,.043,.42,.026,BLACK,IRONWORK)
            for y in [1.452,1.605,1.757]:_stud(m,x,y,.602*s,.0139,BOLT,Z,s)
        m.box(1.355,1.591,.576*s,.06,.391,.055,DEEP,IRONWORK)
        # Quarter rails on the rear deck, grab irons and steps.
        _strip(m,[(-1.56,1.383,s*.525),(-1.56,1.63,s*.525),(-1.51,1.68,s*.525),
                  (-1.055,1.68,s*.525),(-1.023,1.647,s*.525),(-1.023,1.393,s*.525)],
               .021,BRONZE,BRASSWORK,7)
        _strip(m,[(1.469,.69,s*.618),(1.469,.69,s*.71),(1.469,1.584,s*.71),
                  (1.438,1.616,s*.708),(1.398,1.616,s*.533)],.017,BUFF,BRASSWORK,7)
        m.box(1.435,.315,.651*s,.33,.043,.153,BLACK,METAL)
        for x in (1.291,1.574):m.box(x,.413,.629*s,.035,.192,.032,GUNMETAL,METAL)
        m.box(-1.709,1.025,s*.185,.044,.803,.027,BLACK,IRONWORK)
        for y in (.727,1.296):m.box(-1.648,y,s*.185,.131,.038,.038,GUNMETAL,METAL)
    for j in range(6):m.box(-1.711,.657+j*.141,0,.031,.028,.382,PEWTER,METAL)
    m.box(1.35,1.459,0,.188,.182,1.02,BLACKER,IRONWORK)
    m.beam((-.914,1.409,0),(-.627,1.812,0),1.041,BLACK,IRONWORK,.057)
    _coal_heap(m,.287,1.641,2.06,1.045,.373,177)
    for y,h,r,c in [(1.392,.059,.242,BLACKER),(1.444,.051,.209,OLIVE),
                    (1.486,.032,.224,BRONZE),(1.515,.021,.191,TEAL)]:
        m.cyl(-1.266,y,0,r,h,c,METAL,18)
    for s in [-1,1]:m.box(-1.248,1.553,.069*s,.032,.052,.031,BRONZE,BRASSWORK)
    m.box(-1.248,1.581,0,.035,.024,.169,BUFF,BRASSWORK)

def _wagon(is_tender):
    m=Mesh('tender' if is_tender else 'coal')
    _trucks(m)
    if is_tender:_water_tank(m)
    else:_boxcar(m)
    return m

def tender():
    return _wagon(True)

# ---------------------------------------------------------------------------
# River bridge and permanent way
RUSSET='914534'
WEB='74382c'
LIP='ad6645'
CAST='52463e'
PATINATED='7c614a'
RIVET='bd8e66'

def sleeper():
    """Seat for the existing 75/100 mm web/head rails centred on z = +/-0.49."""
    m=Mesh('sleeper')
    m.box(0,.041,0,.202,.086,1.612,'523c31',TIMBER,bottom=False)
    for s in (-1,1):
        m.box(0,.086,.49*s,.181,.016,.32,'614c3d',IRONWORK,bottom=False)
        for j in (-1,1):
            m.box(0,.103,s*.49+j*.073,.136,.023,.049,BLACK,METAL,bottom=False)
            m.box(0,.112,s*.49+j*.123,.046,.031,.044,BOLT,METAL,bottom=False)
    return m

def _lamp(m,x,y,z,scale_factor=1,broken=False):
    """Pier lantern on a stepped fluted cast-iron base."""
    with m.at(x,y,z,size=scale_factor):
        _turn(m,(0,0,0),Y,[(0,.152),(.047,.153),(.073,.119),(.084,.073),(.182,.063),
                    (.207,.104),(.227,.154),(.263,.155),(.263,0)],BLACK,IRONWORK,10)
        if broken:return
        m.cyl(0,.249,0,.123,.341,LAMPGLASS,LAMP,8,.161)
        for j in range(4):
            a=j*pi*.5
            m.beam((.118*cos(a),.255,.118*sin(a)),(.166*cos(a),.59,.166*sin(a)),.024,BLACKER,METAL)
        m.cyl(0,.576,0,.179,.031,BRONZE,BRASSWORK,8)
        m.cyl(0,.607,0,.204,.047,BLACKER,IRONWORK,8,.211)
        m.cyl(0,.654,0,.21,.158,TEAL,ROOF,8,.065)
        m.cyl(0,.812,0,.051,.047,BUFF,BRASSWORK,8,.042)
        m.cyl(0,.857,0,.04,.104,BLACKER,IRONWORK,8,.006)

def _abutment(m,x,sgn,ruin):
    # Broad pier below the waterline. A small void under the span leaves
    # space for bearings, transverse girders and the river reflection.
    y0=-2.34 if not ruin else -6.0
    m.box(x+sgn*.099,(y0-.396)/2,0,.856,-.396-y0,3.262,'777469',STONE)
    for y,w,d,h,c in ((-1.135,1.116,3.541,.186,'535855'),(-.585,1.014,3.423,.126,'9b917c'),
                       (-.458,1.157,3.531,.124,'b1a389')):
        m.box(x+sgn*.053,y,0,w,h,d,c,MORTAR)
    for s in (-1,1):
        z=1.236*s
        m.box(x,-.960,z,.918,1.16,.694,'77736a',STONE)
        # Rocker bearing under the outer girder.
        m.box(x-sgn*.444,-.348,1.11*s,.391,.107,.419,'444543',METAL)
        for i in (-1,0,1):
            m.rod((x-sgn*.426+i*.089,-.291,1.11*s-.166),
                  (x-sgn*.426+i*.089,-.291,1.11*s+.166),.043,EDGE,METAL,8)
        m.box(x-sgn*.396,-.245,1.11*s,.478,.058,.41,'4f4a42',METAL)
        m.box(x,.348,z,.529,1.281,.505,'8e7057',MASONRY)
        for y,w,h,c in ((-.238,.711,.131,'ada08c'),(.027,.631,.188,'938879'),
                         (.129,.597,.045,'baa987'),(.767,.558,.091,'b8a785'),
                         (.93,.63,.133,'887966'),(1.039,.704,.091,'c4b295')):
            # Keep every stone return outside the 1.77 m clear deck.
            m.box(x,y,z+.03*s,w,h,w*.934,c,PLASTER)
        for j in range(3):
            for d in (-1,1):
                m.box(x+d*.218,.244+.194*j,z+s*.242,.11,.148,.065,'ae9675',PLASTER)
        m.box(x,.501,z+s*.278,.295,.398,.063,SEAL,IRONWORK)
        _ring_xy(m,x,.501,z+.313*s,.102,.021,BUFF,BRASSWORK,14)
        for dy in (-.148,.148):
            _stud(m,x,.501+dy,z+s*.31,.016,BUFF,Z,s,BRASSWORK)
        _lamp(m,x,1.085,z,.964,ruin)
    for side in (-1,1):
        m.box(x+sgn*.078,-.124,side*.481,.791,.303,.423,'736558',STONE)

def _deck(m,a,b):
    # Top of the decking y=.043. Place.track seats the ties at y=.045 here.
    mid=(a+b)*.5
    run=b-a
    m.box(mid,-.185,0,.117,.291,2.874,BLACK,IRONWORK)
    for j in (-1,1):
        m.beam((a,-.164,.98*j),(b,-.164,-.98*j),.067,STEEL,IRONWORK,.047)
        m.box(mid,-.061,.49*j,run,.168,.307,SILL,TIMBER)
        m.box(mid,-.086,.78*j,run,.103,.131,BLACK,IRONWORK)
        m.box(mid,-.184,1.151*j,run,.087,.189,BLACK,IRONWORK)
        m.box(mid,-.017,1.12*j,run,.372,.123,WEB,METAL)
        m.box(mid,-.208,1.12*j,run,.059,.257,'694035',IRONWORK)
        m.box(mid,.148,1.12*j,run,.063,.241,RUSSET,METAL)
        m.box(mid,.181,1.12*j,run,.023,.26,LIP,METAL)
        for k in range(5):
            _stud(m,a+run*(k+.5)/5,-.061,j*1.183,.0189,RIVET,Z,j,n=5)
        m.box(mid,.174,j*.314,run,.069,.044,'5c5148',METAL)
        m.box(mid,.201,j*.314,run,.016,.064,'968873',METAL)
    # Staggered expansion joints in the footway and thin longitudinal strips.
    for j in range(6):
        x=a+(j+.5)*run/6
        m.box(x,.012,0,run/6-.014,.061,2.145,tint('684939',.83+(j%4)*.107),TIMBER)

def _top_chord(m,a,b,s):
    m.beam(a,b,.078,WEB,METAL,.158)
    v=unit(sub(b,a))
    h=scale((-v[1],v[0],0),.093)
    for j in (-1,1):
        m.beam(add(a,scale(h,j)),add(b,scale(h,j)),.217,RUSSET,METAL,.035)
        if j>0:
            m.beam(add(a,scale(h,1.23)),add(b,scale(h,1.23)),.226,LIP,METAL,.018)
        for i in range(4):
            q=add(mix(a,b,(i+.5)/4),scale(h,.31*j))
            _stud(m,q[0],q[1],s*1.161,.0154,RIVET,Z,s,n=5)
    for k in (0,1,2,3):
        q=add(mix(a,b,(k+.5)/4),scale(h,1.305))
        _stud(m,q[0],q[1],s*1.188,.015,CAST,Y,n=5)

def _node(m,x,h,s,foot=False,crest=False):
    z=s*1.12
    if foot:
        # Tapered gusset bolted through bottom chord and vertical plate.
        y=.082
        outline=[(-.219,-.218),(.219,-.218),(.219,.089),(.094,.249),(-.094,.249),(-.219,.089)]
        bolts=[(-.154,-.148),(.154,-.148),(-.154,.018),(.154,.018),(-.051,.18),(.051,.18)]
    else:
        y=h
        outline=[(-.177,-.104),(-.118,-.187),(.118,-.187),(.177,-.104),(.177,.089),(-.177,.089)]
        bolts=[(-.114,.045),(.114,.045),(-.114,-.079),(.114,-.079),(-.054,-.126),(.054,-.126)]
    for d in [-1,1]:
        v=[(x+dx,y+dy,z+d*.083) for dx,dy in outline]
        m.face(v,WEB if foot else RUSSET,METAL,(0,0,d))
        for dx,dy in bolts:
            _stud(m,x+dx,y+dy,z+d*.084,.021,RIVET if s==d else PATINATED,Z,d,n=5)
    if crest:
        m.rod((x,y,z+s*.076),(x,y,z+s*.129),.225,BLACK,IRONWORK,16)
        m.rod((x,y,z+s*.13),(x,y,z+s*.157),.184,RED,METAL,16)
        _ring_xy(m,x,y,z+s*.158,.199,.024,BUFF,BRASSWORK,20)
        for i in range(8):
            a=i*pi/4
            m.beam((x,y,z+s*.181),(x+.143*cos(a),y+.143*sin(a),z+s*.181),.017,BUFF,BRASSWORK,.018)
        _stud(m,x,y,z+s*.192,.059,BUFF,Z,s,BRASSWORK,8)

def _column(m,x,h,s,crest=False):
    z=s*1.12
    m.box(x,h*.5,z,.075,h,.093,'522f29',IRONWORK)
    for j in (-1,1):m.box(x+j*.047,h*.5,z,.021,h,.145,RUSSET,METAL)
    # External knee and tie connection to the transverse beam.
    m.beam((x,-.174,s*1.484),(x,min(.90,h*.59),s*1.15),.063,WEB,METAL)
    m.box(x,-.149,s*1.293,.123,.123,.445,BLACK,IRONWORK)
    _node(m,x,h,s,True)
    _node(m,x,h,s,False,crest)

def _bay(m,a,b,s,half):
    _top_chord(m,a,b,s)
    up=a if half<0 else b
    foot=b if half<0 else a
    foot=(foot[0],.196,foot[2])
    # A tension member and its slender counterbrace, with an individual
    # sleeve in the middle. Keep the shadows on the train's windows open.
    m.beam(up,foot,.053,'473c34',IRONWORK,.059)
    m.beam(add(up,(0,0,s*.031)),add(foot,(0,0,s*.031)),.012,'9c6241',METAL,.024)
    alt=b if half<0 else a
    end=(up[0],.178,up[2]-s*.033)
    start=(alt[0],alt[1],alt[2]-s*.033)
    m.rod(start,end,.014,'393a37',METAL,6,caps=False)
    m.rod(mix(start,end,.402),mix(start,end,.499),.03,BRONZE,METAL,6)
    # The small catwalk stays clear of the couplings at the centre of mass.
    m.box((a[0]+b[0])*.5,.402,s*1.091,b[0]-a[0],.036,.039,WEB,METAL)

def _bridge_points(length):
    radius=length*.5-.318
    bays=10
    return [(radius*(j*2./bays-1),.622+1.587*(1-(j*2./bays-1)**2)) for j in range(bays+1)]

def bridge(length=12.4,name='bridge'):
    m=Mesh(name)
    pts=_bridge_points(length)
    for j in (-1,1):_abutment(m,j*pts[-1][0],j,False)
    for (x,h),(u,v) in zip(pts,pts[1:]):_deck(m,x,u)
    for s in (-1,1):
        for j,(x,h) in enumerate(pts):
            if j>0:
                a,b=pts[j-1]
                _bay(m,(a,b,s*1.12),(x,h,s*1.12),s,-1 if x<=0 else 1)
            if j not in (0,len(pts)-1):
                _column(m,x,h,s,j==5)
    return m


def _rail_segment(m,a,b,z=0.,base=.045,ruined=False):
    """A section of rail integral to a structure that changes as one piece."""
    n=max(1,round((b-a)/.43))
    for j in range(n):
        x=a+(b-a)*(j+.5)/n
        m.box(x,base+.041,z,.202,.086,1.612,
              tint('523c31',1-.063*(j%4)),TIMBER,bottom=False)
        for side in [-1,1]:
            m.box(x,base+.089,z+side*.49,.181,.026,.32,'614c3d',IRONWORK,bottom=False)
    for side in (-1,1):
        m.box((a+b)/2,base+.11,z+.49*side,b-a,.105,.075,'585352',IRONWORK)
        m.box((a+b)/2,base+.169,z+.49*side,b-a,.034,.1,'895a40' if ruined else '95886f',METAL)

def _cable(m,p,q,sag,r=.014,c=BLACK,n=9):
    path=[add(mix(p,q,t/n),(0,-4*sag*t*(n-t)/n**2,0)) for t in range(n+1)]
    _strip(m,path,r,c,IRONWORK,5)

def _bent_beam(m,path):
    for a,b in zip(path,path[1:]):
        m.beam(a,b,.073,WEB,IRONWORK,.213)
        u=unit(sub(b,a))
        r=scale((-u[1],u[0],0),.103)
        for j in [-1,1]:
            m.beam(add(a,scale(r,j)),add(b,scale(r,j)),.197,OXIDE,IRONWORK,.033)

def broken_bridge(length=12.4,name='bridge_break'):
    """The same bridge after a washout, including the derailed running rails.
    Drop-in for the deep gorge, without a continuous track placed over it.
    """
    m=Mesh(name)
    pts=_bridge_points(length)
    for side in [-1,1]:
        _abutment(m,side*pts[-1][0],side,True)
        survivors=3 if side<0 else 2
        for j in range(survivors):
            i=j if side<0 else len(pts)-2-j
            (x,h),(u,v)=pts[i:i+2]
            _deck(m,x,u)
            for s in [-1,1]:
                _bay(m,(x,h,1.12*s),(u,v,1.12*s),s,side)
                if side<0:_column(m,u,v,s)
                else:_column(m,x,h,s)
        x,h=pts[survivors if side<0 else -1-survivors]
        _rail_segment(m,*sorted((side*length*.5,x)),ruined=True)
        broken=[]
        for s in [-1,1]:
            z=1.12*s
            # Slumping girder, some wooden deck left between its flanges.
            reach=.88 if side==s else 1.41
            u=x-side*reach
            v=-.83 if side*s<0 else -.41
            _bent_beam(m,[(x,-.04,z),(u,v,z+.027*s),
                          (u-.21*side,v-.35,z+.07*s)])
            broken.append((u,v,z))
            # The broken upper chords have buckled differently; one truss
            # hangs by its diagonal with its original riveted gusset attached.
            if s==1 and side<0:
                top=(x+.532,-.82,z+.08)
                _bent_beam(m,[(x,h,z),(x+.42,h-.55,z),top,(x+.37,-1.15,z+.12)])
                m.beam((x,.22,z),top,.063,OXIDE,IRONWORK)
                _cable(m,(x,h,z),top,.28)
            else:
                top=(x-side*reach,h+(.16 if side==1 else -.71),z+s*.19)
                _bent_beam(m,[(x,h,z),(x-side*.287,h+.057,z),top])
                m.beam((x,.12,z),mix((x,h,z),top,.96),.053,CAST,IRONWORK)
                p=(u,v-.33,z+.07*s)
                _cable(m,(x,h,z),p,.18)
                m.beam(top,add(top,(-side*.214,-.088,.12*s)),.094,OXIDE,IRONWORK,.038)
            bend=[(x,.155,s*.49),(x-side*.319,.064,s*.49),
                  (x-side*.687,-.27,s*.58),(u-.41*side,v-.65,s*.64)]
            for a,b in zip(bend,bend[1:]):
                m.beam(a,b,.077,CAST,METAL,.108)
                m.beam(add(a,(0,.055,0)),add(b,(0,.055,0)),.112,PATINATED,METAL,.029)
            # A cross member and cable have torn out at just one end.
            a=(u,v,z)
            b=(u-.24*side,-2.68-.327*side*s,z+.23*s)
            if side==s:m.beam(a,b,.082,WEB,IRONWORK,.136)
            _cable(m,a,add(b,(.21*side,-.231,-.15*s)),.29,.019)
        for i in range(5):
            t=(i+.3)/5
            p,q=[mix((x,0.,s*1.12),point,t) for s,point in zip((-1,1),broken)]
            if i==3:continue
            if i==4:p=add(p,(.21*side,-1.18,.263))
            m.beam(p,q,.161,tint('614534',.78+.15*i),TIMBER,.079)
        # Severed stays still tied around both abutments.
        for s in [-1,1]:
            _cable(m,(x,.42,s*1.13),(x-side*.69,-1.894,s*1.43),.306,.012)
    return m

# ---------------------------------------------------------------------------
# Signal and locomotive servicing. +X follows the track, service spouts stowed.
def _semaphore(clear):
    m=Mesh('signal_go' if clear else 'signal_stop')
    m.box(0,.094,0,.646,.257,.573,'837b69',STONE)
    for y,h,r,u,c in [(.192,.088,.317,.311,BLACK),(.28,.066,.278,.249,GUNMETAL),
                      (.346,.402,.192,.155,BLACK),(.748,.059,.178,.178,BRONZE),
                      (.807,2.553,.1,.076,'d9c6a3'),(3.36,.164,.083,.083,SEAL)]:
        m.cyl(0,y,0,r,h,c,IRONWORK,12,u)
    for y in [1.066,1.422,2.49,2.951,3.298]:
        m.cyl(0,y,0,.111,.06,BLACKER,METAL,10)
    for sign in (-1,1):
        for s in (-1,1):_stud(m,.175*sign,.222,.17*s,.034,EDGE,Y)
        m.beam((-.17,.247,.212*sign),(-.17,2.989,.212*sign),.033,BLACK,METAL)
        for y in [1.1,2.514]:
            m.beam((-.174,y,.213*sign),(0,y,0),.031,SEAL,IRONWORK)
    for i in range(12):m.box(-.173,.396+.211*i,0,.028,.028,.421,PEWTER,METAL)
    m.cyl(0,3.517,0,.118,.04,BLACKER,METAL,10)
    m.cyl(0,3.557,0,.091,.149,BUFF,BRASSWORK,10,.014)
    # Counterweight, pull-wire and crank at the foot of the mast.
    m.box(.146,.731,0,.115,.223,.432,BLACK,METAL)
    m.beam((.169,.717,-.292),(.169,.827,.564),.043,PEWTER,METAL,.061)
    _disc(m,(.14,.822,.526),X,0,.101,.137,BLACK,IRONWORK,12)
    m.box(.144,2.947,-.267,.183,.321,.203,BLACK,IRONWORK)
    m.box(.128,2.838,-.131,.113,.038,.326,SEAL,IRONWORK)
    a=.7 if clear else 0.
    o=(.252,3.085,0)
    def local(x,y,z):
        return add(o,(x,y*cos(a)+z*sin(a),z*cos(a)-y*sin(a)))
    m.rod(local(-.375,0,0),local(.116,0,0),.073,BLACK,METAL,10)
    m.beam(local(0,0,-.297),local(0,0,1.28),.066,RED,ENAMEL,.248)
    for s in [-1,1]:m.beam(local(.039*s,0,.949),local(.039*s,0,1.135),.014,'f1dcad',PAINTED,.247)
    for y in [-.09,.09]:
        for z in [.179,.379,1.192]:_stud(m,*local(.043,y,z),.018,BRONZE,X,n=5)
    m.prism(local(0,-.13,-.287),(.042,0,0),
            (0,.167*cos(a),-.167*sin(a)),(0,.142*sin(a),.142*cos(a)),SEAL,METAL)
    _disc(m,o,X,.092,.134,.076,BRONZE,BRASSWORK,10,.01)
    for j in range(2):
        q=local(0,-.239*j,-.284)
        _disc(m,q,X,-.111,.096,.14,BLACKER,METAL,12,.014)
        _disc(m,q,X,.096,.118,.115,BRONZE,BRASSWORK,12)
        _disc(m,q,X,.115,.136,.096,['db3422','57936b'][j],BEACON if j==int(clear) else DARK_GLASS,12,.009)
    m.rod((.17,.693,-.291),local(-.034,0,-.296),.016,BLACKER,METAL,6)
    return m

def _water_tower():
    m=Mesh('water_tower')
    # Riveted shoe plates and splayed timber braces carry the annular tank.
    for j in range(8):
        with m.at(rot=j*pi/4):
            m.box(0,.082,1.28,.437,.248,.437,'9b8d78',STONE)
            m.box(0,.214,1.28,.338,.066,.324,BLACK,METAL)
            m.beam((0,.213,1.28),(0,2.635,1.072),.188,'77503a',TIMBER)
            m.beam((0,.386,1.273),(.76,2.443,.76),.094,'543b2e',TIMBER)
            m.beam((.889,.364,.889),(0,2.441,1.09),.094,'684934',TIMBER)
            for y,r in [(.409,1.253),(2.46,1.076)]:
                m.beam((0,y,r),(r*.707,y,r*.707),.142,'62452e',TIMBER,.156)
                m.box(0,y,r+.071,.263,.204,.098,CAST,IRONWORK)
                for i in [-1,1]:_stud(m,i*.066,y,r+.126,.025,EDGE,Z)
    m.cyl(0,0,0,.242,2.751,SEAL,IRONWORK,12)
    for y in [.104,1.566,2.414]:m.cyl(0,y,0,.295,.069,OXIDE,IRONWORK,12)
    m.cyl(0,2.587,0,1.538,.152,'593929',TIMBER,24)
    m.cyl(0,2.746,0,1.724,.067,'996a40',TIMBER,24)
    rng=random.Random(711)
    for j in range(40):
        with m.at(rot=j*TAU/40):
            m.box(0,3.758,1.327,.209,1.978,.117,tint('926443',rng.uniform(.74,1.18)),TIMBER)
            if j%5==0:
                m.box(0,3.097,1.644,.038,.636,.038,SEAL,IRONWORK)
                m.beam((0,3.404,1.644),(1.1625,3.404,1.1625),.031,SEAL,IRONWORK)
                m.beam((0,2.792,1.645),(0,2.503,1.067),.054,CAST,IRONWORK)
    for i in range(6):
        y=2.843+.343*i
        m.cyl(0,y,0,1.421,.073 if i in [0,5] else .044,BLACK,IRONWORK,40)
        m.box(.317,y+.036,1.383,.226,.115,.059,CAST,IRONWORK)
        for x in [.258,.367]:_stud(m,x,y+.036,1.413,.019,PIVOT,Z)
    # Standing seams and a vent with copper cowl.
    m.cyl(0,4.687,0,1.577,.086,'554334',TIMBER,24)
    m.cyl(0,4.767,0,1.613,.823,'345a56',ROOF,24,.251)
    for i in range(24):
        with m.at(rot=i*TAU/24):m.beam((0,4.771,1.61),(0,5.59,.251),.026,'68857b',METAL)
    m.cyl(0,5.556,0,.272,.337,BLACK,IRONWORK,12)
    for i in range(3):m.cyl(0,5.534+i*.09,0,.308,.029,PATINA,METAL,12)
    m.cyl(0,5.846,0,.397,.227,TEAL,ROOF,12,.042)
    m.cyl(0,6.042,0,.044,.181,BUFF,BRASSWORK,8,.011)
    for i in [-1,1]:
        m.box(i*.211,1.656,1.706,.046,3.412,.053,SEAL,METAL)
        for y in [.317,2.719]:m.box(i*.211,y,1.464,.047,.054,.52,SEAL,METAL)
    for i in range(14):m.box(0,.229+.214*i,1.728,.422,.04,.034,PEWTER,METAL)
    return m

def _water_column():
    m=Mesh('water_column')
    m.box(0,.077,0,.746,.184,.676,'938676',STONE)
    _turn(m,(0,0,0),Y,[(.144,.324),(.236,.324),(.257,.231),(.529,.177),(.564,.179),
                          (.594,.122),(2.891,.122),(2.919,.148),(3.177,.148),(3.22,.098),
                          (3.251,0)],TEAL,ENAMEL,16)
    for y,r in [(.58,.192),(.928,.169),(1.211,.157),(2.872,.178),(3.17,.174)]:
        m.cyl(0,y,0,r,.055,BRONZE,BRASSWORK,12)
    _strip(m,[(0,3.028,0),(1.484,3.028,0),(1.565,3.002,0),(1.63,2.948,0),
              (1.66,2.821,0)],.104,TEAL,ENAMEL,12)
    m.cyl(1.66,2.778,0,.138,.071,BRONZE,BRASSWORK,12)
    m.cyl(1.66,2.092,0,.112,.704,BLACKER,IRONWORK,12,.105)
    for y in [2.123,2.216,2.56,2.71]:m.cyl(1.66,y,0,.119,.038,GUNMETAL,METAL,12)
    m.beam((0,1.792,0),(1.245,2.955,0),.066,BLACK,IRONWORK)
    m.beam((0,2.399,0),(.652,2.448,0),.053,BLACK,IRONWORK)
    for x in [.21,1.28]:_disc(m,(x,3.028,0),X,-.022,.022,.145,BRONZE,BRASSWORK,12)
    m.rod((0,.984,0),(0,.984,.275),.067,SEAL,IRONWORK,10)
    _ring_xy(m,0,.984,.275,.175,.022,RED,ENAMEL,12)
    for j in range(4):
        a=TAU*j/4
        m.beam((0,.984,.275),(.166*cos(a),.984+.166*sin(a),.275),.025,RED,ENAMEL)
    m.box(-.176,.033,.753,.732,.144,.521,BLACKER,IRONWORK)
    for i in range(8):m.box(-.463+.079*i,.105,.753,.029,.046,.465,PEWTER,METAL)
    return m

def extras():
    return [broken_bridge(),_semaphore(False),_semaphore(True),_water_tower(),_water_column()]


# ---------------------------------------------------------------------------
# Return freight on the northern line. Both vehicles reuse the bogie centres,
# clearances and drawgear of the coal wagons, including shader wheelsets 7..10.
def _wheat_brand(m,x,y,z,size=1.):
    """Small, faded sheaf stencil used by the granary on both sides of a van."""
    with m.at(x,y,z,size=size):
        c='d5bc82'
        m.box(0,0,0,.013,.234,.012,c,PAINTED)
        for side in [-1,1]:
            m.beam((0,-.116,0),(.066*side,-.046,0),.012,c,PAINTED,.019)
            for i in range(3):
                a=-.057+i*.050
                m.face([(0,a,.008),(.052*side,a+.027,.008),(.065*side,a+.076,.008),
                        (.019*side,a+.046,.008)],c,PAINTED,Z)

def _roof_curve(z):
    return 2.182-.196*(z/.737)**2

def _van_roof(m):
    # A black, tarred barrel roof over curved end boards. Each standing seam
    # follows the crown and projects slightly past the drip edge.
    points=[(j*.737/6,_roof_curve(j*.737/6)) for j in range(-6,7)]
    for (z,y),(v,h) in zip(points,points[1:]):
        for j in range(6):
            a=-1.717+j*.572
            b=a+.572
            m.face([(a,y,z),(a,h,v),(b,h,v),(b,y,z)],
                   tint('293435',.76+.079*((j+2)%4)),IRONWORK,Y)
        for s in [-1,1]:
            xx=1.714*s
            m.face([(xx,y,z),(xx,h,v),(xx,h-.052,v),(xx,y-.052,z)],'4d514c',METAL,(s,0,0))
            m.face([(s*1.65,1.938,z),(s*1.65,1.938,v),(s*1.65,h-.027,v),(s*1.65,y-.027,z)],
                   '62432f',TIMBER,(s,0,0))
        for j in range(7):
            x=(j-3)*.566
            m.beam((x,y+.007,z),(x,h+.007,v),.028,'484d49',IRONWORK,.017)
    for s in [-1,1]:
        m.box(0,1.966,.728*s,3.441,.058,.048,'3a4242',METAL)
        m.box(0,1.932,.684*s,3.378,.049,.14,BLACKER,IRONWORK)
        # Low ventilator hoods and their retaining rings.
        x=s*.871
        m.cyl(x,2.151,0,.151,.058,SEAL,IRONWORK,12)
        m.cyl(x,2.196,0,.112,.079,BLACKER,METAL,12)
        m.cyl(x,2.242,0,.179,.037,'515752',IRONWORK,12,.138)
        m.cyl(x,2.279,0,.139,.042,'313c40',IRONWORK,12,.031)

def _covered_freight():
    m=Mesh('boxcar')
    _trucks(m)
    rng=random.Random(731)
    # Bulkhead and boarded walls. The gap between the door and its frame is
    # deliberately left in shadow so the sliding leaf is legible at map scale.
    m.box(0,1.301,0,3.207,1.366,1.211,'4e3429',TIMBER)
    for side in [-1,1]:
        with m.at(rot=0 if side==1 else pi):
            for j in range(9):
                y=.717+.141*j
                m.box(0,y,.622,3.212,.136,.043,tint('88513b',rng.uniform(.73,1.17)),TIMBER)
                m.box(1.626,y,0,.059,.136,1.248,tint('83533c',rng.uniform(.68,1.12)),TIMBER)
            for x in [-1.58,-.612,.612,1.58]:
                m.box(x,1.281,.654,.087,1.306,.052,'333635',IRONWORK)
                for h in [.673,1.259,1.866]:_stud(m,x,h,.681,.016,BOLT,Z,n=5)
            for s in [-1,1]:
                m.beam((s*.637,.69,.655),(s*1.567,1.873,.655),.036,'323936',IRONWORK,.072)
                m.box(1.663,1.28,.537*s,.04,1.316,.071,SEAL,IRONWORK)
                m.beam((1.669,.703,.529*s),(1.669,1.883,.019*s),.032,SEAL,IRONWORK,.063)
                for y in [.728,1.829]:
                    m.box(1.674,y,.529*s,.05,.114,.155,INK,IRONWORK)
                    _stud(m,1.7,y,.529*s,.018,BOLT,X,n=5)
            for y in [.671,1.897]:
                m.box(0,y,.658,3.287,.067,.064,BLACK,IRONWORK)
                m.box(1.665,y,0,.061,.067,1.299,BLACK,IRONWORK)
            # Eight pine boards held by a sliding frame. A bar, hasp and two
            # rolling hangers sit proud of the diagonal tie.
            m.box(.084,1.264,.674,1.172,1.222,.037,'442f29',TIMBER)
            for j in range(8):
                m.box(-.416+j*.143,1.267,.703,.138,1.157,.038,
                      tint('9b6041',rng.uniform(.72,1.11)),TIMBER)
            for x in [-.462,.598]:
                m.box(x,1.262,.734,.068,1.187,.033,SEAL,IRONWORK)
                for y in [.755,1.229,1.758]:_stud(m,x,y,.757,.014,PEWTER,Z,n=5)
            for y in [.722,1.794]:m.box(.072,y,.736,1.141,.069,.044,BLACK,IRONWORK)
            m.beam((-.431,.749,.744),(.562,1.765,.744),.024,'3a423d',IRONWORK,.064)
            m.box(.401,1.862,.734,2.356,.051,.077,'686759',METAL)
            m.box(.401,.644,.707,2.344,.047,.051,SEAL,METAL)
            for x in [-.302,.452]:
                m.box(x,1.794,.768,.038,.152,.033,SEAL,METAL)
                m.rod((x,1.846,.731),(x,1.846,.789),.046,BLACKER,METAL,7)
                _stud(m,x,1.846,.791,.019,BOLT,Z,n=5)
            m.box(-.523,1.147,.751,.223,.106,.033,BLACKER,METAL)
            m.box(-.494,1.116,.774,.042,.133,.026,BRONZE,BRASSWORK)
            m.box(-.317,1.261,.754,.039,.262,.049,BLACK,METAL)
            for j in range(4):
                m.box(-1.274,.805+j*.053,.66,.309-.032*(j%3),.015,.018,'baa783',PAINTED)
            m.box(1.286,1.319,.677,.314,.392,.033,'45352d',ENAMEL)
            _wheat_brand(m,1.286,1.322,.696,1.16)
            # A small slatted end vent protects the grain from condensation.
            m.box(1.69,1.681,0,.041,.267,.524,BLACKER,IRONWORK)
            for i in range(4):m.box(1.724,1.584+.058*i,0,.059,.036,.562,'816344',TIMBER)
            for i in range(4):m.box(1.726,.779+.187*i,.385,.049,.031,.312,PEWTER,METAL)
            for s in [.229,.541]:m.box(1.704,1.059,s,.038,.67,.034,BLACK,METAL)
    _van_roof(m)
    return m

def _sack(m,x,y,z,rot,ratio,cloth,phase,stripe=False):
    """A packed jute sack with a slack belly, compressed base and bound neck."""
    with m.at(x,y,z,rot,ratio):
        profile=[(-.329,.52),(-.282,.906),(-.088,1.),(.129,.962),(.249,.719),(.311,.23),(.368,.491)]
        if stripe:profile[3:3]=[(-.013,.993),(.024,.989)]
        def point(u,r,i):
            a=i*pi/4
            f=r*(.981+.063*sin(18*u+phase+2.81*i))
            return (u,.14*f*sin(a)-.029*u+.015*cos(6*u+phase),.217*f*cos(a)+.026*u)
        for j,((u,r),(v,q)) in enumerate(zip(profile,profile[1:])):
            for i in range(8):
                direction=(0,sin((i+.5)*pi/4),cos((i+.5)*pi/4))
                band=stripe and j==3
                m.face([point(u,r,i),point(v,q,i),point(v,q,i+1),point(u,r,i+1)],
                       '975032' if band else tint(cloth,.78+.22*(v!=.311)+.044*cos(phase+i)),
                       PAINTED if band else PLASTER,direction)
        for end,s in [(profile[0],-1),(profile[-1],1)]:
            m.face([point(*end,i) for i in range(8)],cloth,PLASTER,(s,0,0))
        m.rod((.304,-.012,.01),(.328,-.013,.01),.059,'6b4a2d',TIMBER,7,caps=False)

def _tarpaulin(m):
    # A tied, waterproof sheet covers part of the load. Loose sacks and the
    # rolled-back edge remain visible from both oblique approaches.
    section=[(-.659,1.071),(-.651,1.326),(-.499,1.582),(-.231,1.686),(0.,1.706),
             (.231,1.682),(.499,1.58),(.651,1.318),(.665,1.071)]
    def point(i,j):
        t=i/14.
        u=-1.571+1.918*t
        z,y=section[j]
        sag=.5-.5*cos(t*TAU*3)
        q=.027*sin(i*2.81+j*1.037)
        return (u+.034*sin(.86*j+t),y+.025*sag+q,z*(1+.033*sag+.013*sin(i*.87+j)))
    for i in range(14):
        for j in range(len(section)-1):
            a,b,c,d=point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)
            color=tint('61634c',.84+.091*(i%4))
            n=(0,1,section[j][0]*1.7)
            m.face([a,b,c],color,PLASTER,n)
            m.face([a,c,d],tint(color,1.021),PLASTER,n)
    for i in [0,14]:
        q=[point(i,j) for j in range(len(section))]
        m.face(q,'4f5447',PLASTER,(-1 if not i else 1,0,0))
    for i in [1,5,9,13]:
        pts=[]
        for j in range(len(section)):
            x,y,z=point(i,j)
            pts.append((x,y+.024,z*1.031))
        for p,q in zip(pts,pts[1:]):m.beam(p,q,.028,'b8a675',TIMBER,.021)
        for side,end in [(-1,pts[0]),(1,pts[-1])]:
            x=end[0]
            m.box(x,end[1],end[2],.064,.066,.034,'70604a',IRONWORK)
            _stud(m,x,end[1],end[2]+side*.018,.017,BUFF,Z,side,BRASSWORK,6)
            for d in [-1,1]:
                toe=(x+d*.113,.781,side*.666)
                m.box(*toe,.062,.077,.088,BLACKER,METAL)
                m.beam(toe,end,.018,'a79564',TIMBER)
    # Folded canvas at the open end of the load.
    pts=[add(point(14,j),(.011,.014,0)) for j in range(1,8)]
    _strip(m,pts,.05,'797662',PLASTER,7)

def _grain_freight():
    m=Mesh('graincar')
    _trucks(m)
    rng=random.Random(6831)
    m.box(0,.849,0,3.198,.427,1.11,'594736',TIMBER)
    for side in [-1,1]:
        with m.at(rot=0 if side==1 else pi):
            for j in range(4):
                y=.705+.138*j
                m.box(0,y,.588,3.219,.132,.073,tint('997142',rng.uniform(.77,1.19)),TIMBER)
                m.box(1.608,y,0,.078,.132,1.261,tint('957145',rng.uniform(.76,1.2)),TIMBER)
            m.box(0,1.201,.592,3.294,.043,.116,'494940',IRONWORK)
            m.box(1.619,1.201,0,.097,.042,1.216,'3e413e',IRONWORK)
            for j in range(6):
                x=-1.585+.634*j
                m.box(x,.926,.634,.071,.606,.042,'393d3b',IRONWORK)
                for y in [.684,1.131]:_stud(m,x,y,.655,.016,BOLT,Z,n=5)
            for s in [-1,1]:
                m.box(1.652,.917,s*.446,.043,.566,.068,BLACK,METAL)
                m.beam((1.651,.682,.497*s),(1.651,1.153,.063*s),.031,SEAL,IRONWORK,.049)
                m.beam((1.567*s,1.14,.632),(.977*s,.681,.632),.025,'47453e',IRONWORK,.056)
                m.box(.376*s,.673,.648,.144,.066,.057,'51483b',METAL)
            m.box(.617*side,.884,.672,.421,.261,.023,DEEP,ENAMEL)
            _wheat_brand(m,.617*side,.891,.687,.853)
    # An open bay with two interlocked tiers of sacks at the end of the sheet.
    for i,(xx,yy,zz,a,size) in enumerate([
            (.602,1.183,-.334,.081,.947),(.628,1.177,.052,.163,.942),
            (.613,1.185,.369,.038,.889),(1.243,1.183,-.346,3.104,.94),
            (1.231,1.17,.051,3.28,.967),(1.237,1.178,.374,3.14,.908),
            (.58,1.405,-.287,1.426,1.),(.601,1.42,.281,1.656,.929),
            (1.048,1.417,-.145,1.671,1.063),(1.356,1.427,.057,-1.72,.954),
            (.868,1.647,.019,.297,.984)]):
        _sack(m,xx,yy,zz,a,size,tint('b79e70',rng.uniform(.76,1.21)),i*.921,i%2==0)
    _tarpaulin(m)
    return m

def freight():
    """Covered van and sheeted sack wagon, in the same 3.77 m pitch as coal."""
    return [_covered_freight(),_grain_freight()]
