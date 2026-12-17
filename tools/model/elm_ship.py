"""Side-paddle packet, machined paddle boxes and freeze-up.

The river packet has a rudder at either end. She can leave the landing in
either direction without turning across the shipping channel. Transom curves
use offsets measured from each perpendicular, in the hull's own X/Z plane.
"""
from elm_land import *
import crowd

BEAM=1.118
WHEEL_CENTRE=(.104,.467,1.456)
RADIUS=.822
FIREBOX=(-.433,3.946,-.082)
MOOR=(-1.481,11.582)

def hull(p):
    m=p.new('bay_packet','白榆湾客货轮')
    sections=[(-4.881,.024,.172),(-4.473,.483,.092),(-3.784,.862,.034),(-3.071,1.021,.012),(-2.404,1.098,.004),
              (-1.353,BEAM,.0),(.0,BEAM,.0),(1.453,BEAM,.0),(2.591,1.082,.004),(3.287,.948,.023),
              (3.932,.773,.071),(4.543,.427,.147),(4.981,.022,.243)]
    levels=[(-.561,.382,.83),(-.339,.831,.956),(-.059,.957,.989),(.061,.971,.999),
            (.103,.993,1.),(.516,1.,1.),(.555,1.032,1.007),(.626,1.03,1.007),(.667,1.,1.)]
    rings=[dock._hull(sections,q,r,y) for y,q,r in levels]
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        c,k=[('362b25',IRONWORK),('7b3f2c',PAINTED),(RUSSET,PAINTED),('a58348',BRASSWORK),
             ('1e343c',ENAMEL),('9f7d43',BRASSWORK),('263a3d',IRONWORK),('634932',TIMBER)][j]
        dock._loft(m,[a,b],c,k,False)
    # The main deck is built in strips rather than one large convex face.
    for j in range(1,len(sections)):
        a,b=sections[j-1:j+1]
        for k in range(12):
            pts=[]
            for (x,z,u),v in [(a,k),(b,k),(b,k+1),(a,k+1)]:
                pts.append((x,u+.667,z*(v/6-1)))
            m.face(pts,tint('997452',.84+.063*(k%4)),TIMBER,Y)
        for s in [-1,1]:
            x,y,z=a[0],a[2]+.667,a[1]*s
            u,v,w=b[0],b[2]+.667,b[1]*s
            m.rod((x,y,z),(u,v,w),.044,OLD,TIMBER,7,caps=False)
            if abs(x)<3.8 and abs(x)>1.33:
                with m.at(x,y-.33,z*.992,-atan2(w-z,u-x)+(pi if s<0 else 0.)):
                    dock._porthole(m,0,0,0,.104)
            if abs((x+u)*.5)>2.8:
                fence(m,(x,y,z),(u,v,w),1,.324,False)
                if j%2:
                    m.cyl(x,y,z,.046,.437,FERRO,IRONWORK,7)
    for x,s in [(-4.58,-1),(4.68,1)]:
        y=.751 if s<0 else .812
        m.box(x,y-.439,0,.081,.779,.069,RUST,PAINTED)
        m.box(x-.611*s,y+.047,0,.138,.122,.849,BOTTLE,IRONWORK)
        for z in [-.308,.308]:
            m.cyl(x-.611*s,y,z,.079,.187,FERRO,IRONWORK,8)
            m.cyl(x-.611*s,y+.157,z,.099,.051,GILT,BRASSWORK,8)
        m.box(x-.97*s,y+.119,0,.423,.24,.681,OAK,TIMBER)
        for v in [-.119,.119]:m.box(x-.97*s+v,y+.242,0,.044,.031,.69,FERRO,IRONWORK)
    # Steam launch wheelhouse and promenade saloon.
    m.box(-.241,1.152,0,4.186,.991,1.494,'d0bd91',PAINTED)
    for s in [-1,1]:
        with m.at(rot=pi if s<0 else 0.):
            for j in range(8):
                x=-.241*s+(j-3.5)*.491
                h._sash(m,x,1.287,.75,.369,.414,j%3!=1,IVORY,1,0)
                m.box(x,.796,.76,.392,.119,.021,BOTTLE,PAINTED)
                m.box(x,.796,.774,.348,.086,.019,'9d7547',TIMBER)
            for y,c in [(.727,FERRO),(.942,BLUEGREEN),(1.611,GILT)]:
                m.box(-.241*s,y,.773,4.173,.063,.061,c,PAINTED)
            for x in [-2.317,-1.324,-.344,.661,1.66,1.829]:
                m.cyl(x*s,.688,1.008,.027,1.023,BOTTLE,PAINTED,6)
                m.cyl(x*s,.688,1.008,.044,.111,FERRO,IRONWORK,7)
            with m.at(2.092-.241*s,0.,0.,pi/2):
                m.box(0,1.14,.019,.464,.896,.07,'56351e',TIMBER)
                h._sash(m,0,1.301,.064,.314,.414,True,IVORY,1,0)
                m.box(0,.914,.063,.38,.211,.032,'305049',PAINTED)
                for q in [-1,1]:h._sash(m,q*.516,1.248,.032,.28,.484,False,IVORY,0,0)
    # Promenade with awning posts and aft companionway.
    dock._rounded(m,-.206,1.658,0,5.268,.101,2.357,.209,IVORY,PLASTER)
    dock._rounded(m,-.206,1.759,0,5.298,.066,2.381,.209,BOTTLE,PAINTED)
    dock._rounded(m,-.206,1.831,0,5.248,.036,2.291,.188,'9b7553',TIMBER)
    for s in [-1,1]:
        m.box(-.217,1.76,s*1.18,4.84,.043,.057,GILT,BRASSWORK)
        for j in range(9):
            x=(-2.503+j*.574)
            m.cyl(x,1.863,1.063*s,.017,.382,FERRO,IRONWORK,6)
        for y in [2.041,2.235]:
            m.rod((-2.521,y,1.063*s),(2.107,y,1.063*s),.021,'8f6e48' if y>2.1 else FERRO,
                  TIMBER if y>2.1 else IRONWORK,6)
        fence(m,(2.108,1.866,.998*s),(2.108,1.866,.467*s),1,.357,False)
        m.box(-2.289,1.979,.646*s,.711,.21,.336,OLD,TIMBER)
        for j in [-.126,0,.126]:m.box(-2.289,2.102,.646*s+j,.742,.046,.107,'9d7048',TIMBER)
        for j in range(3):
            m.box(-2.289,2.226,s*(.87+j*.016),.75,.059,.047,'895737',TIMBER)
        m.beam((-2.734,1.829,.29*s),(-3.364,.722,.29*s),.059,IVORY,TIMBER)
    for j in range(9):
        u=j/8
        m.box(-2.734-.63*u,1.829-1.107*u,0,.127,.061,.622,'976444',TIMBER)
    dock._rounded(m,1.296,1.869,0,1.324,.914,1.331,.147,'976439',TIMBER)
    for x,z,a in [(1.296,.676,0.),(1.296,-.676,pi),(1.96,0.,pi/2),(.631,0.,-pi/2)]:
        with m.at(x,1.869,z,a):
            for j in [-1,0,1]:
                h._sash(m,j*.336,.556,.008,.265,.429,j==0,IVORY,0,0)
                h._panel(m,j*.336,.163,.018,.284,.188,BOTTLE,PAINTED)
            m.box(0,.291,.046,1.178,.049,.095,GILT,BRASSWORK)
            m.box(0,.824,.044,1.186,.051,.071,IVORY,PAINTED)
    dock._rounded(m,1.296,2.75,0,1.539,.101,1.519,.116,'31514e',ROOF)
    with m.at(1.296,2.836,0):
        h._rect_hip(m,0,.143,1.493,1.463,.987,.855,'426059',ROOF,3)
    m.box(1.296,2.988,0,1.001,.061,.876,'45635e',ROOF)
    m.cyl(1.292,3.011,0,.115,.062,GILT,BRASSWORK,10)
    m.cyl(1.292,3.071,0,.091,.17,LIT,LAMP,8)
    m.cyl(1.292,3.23,0,.136,.088,FERRO,IRONWORK,8,.029)
    # Funnel, two cowl vents, whistle, handrails, breeching and stays.
    x0,y0,z0=FIREBOX
    for r,y,ht,c,k in [(.447,1.831,.335,FERRO,IRONWORK),(.351,2.138,.187,GILT,BRASSWORK),
                       (.303,2.297,1.561,'b97b34',PAINTED),(.32,2.453,.094,SOOT,IRONWORK),
                       (.302,3.199,.217,'994329',PAINTED),(.31,3.399,.124,IVORY,PAINTED),
                       (.32,3.553,.377,'283436',IRONWORK),(.347,3.873,.08,'303331',IRONWORK)]:
        m.cyl(x0,y,z0,r,ht,c,k,18,caps=False)
    ring(m,x0,y0+.01,z0,.349,.079,'46413a',IRONWORK,18)
    m.cyl(x0,y0-.071,z0,.294,.03,'121d1e',PLAIN,14)
    for s in [-1,1]:
        x=-1.446
        z=.513*s
        m.cyl(x,1.868,z,.12,.584,'b69668',BRASSWORK,12)
        dock._tube(m,[(x,2.41,z),(x+.057,2.528,z),(x+.171,2.59,z)],.118,'bc9d73',BRASSWORK,10)
        m.rod((x+.109,2.569,z),(x+.28,2.582,z),.117,'ccad71',BRASSWORK,12,.163)
        m.rod((x+.28,2.582,z),(x+.299,2.582,z),.128,'803522',PAINTED,12)
        for t in [-1,1]:m.rod((x0,3.511,z0+.253*s),(x0+1.039*t,1.901,.868*s),.013,FERRO,IRONWORK,5)
    pipe(m,[(x0+.288,1.914,z0+.358),(x0+.288,3.098,z0+.358),(x0+.246,3.15,z0+.358),
            (x0+.246,3.33,z0+.358)],.033,GILT,BRASSWORK,7)
    m.cyl(x0+.246,3.293,z0+.358,.067,.176,BRASS,BRASSWORK,8)
    for j in range(9):
        m.box(x0-.379,2.349+.168*j,z0,.057,.026,.218,'363932',IRONWORK)
    for s in [-1,1]:
        m.cyl(x0-.361,2.283,z0+.117*s,.018,1.481,FERRO,IRONWORK,6)
        with m.at(0,0,0,0 if s>0 else pi):
            dock._buoy(m,-1.927*s,1.233,1.033,.218)
            dock._buoy(m,1.636*s,1.233,1.033,.218)
    # Tapered bow jackstaff, pilot's bell and striped stern ensign.
    m.cyl(3.031,.688,0,.056,2.88,'77533b',TIMBER,8,.022)
    m.cyl(3.031,3.568,0,.047,.078,'d9b071',BRASSWORK,8)
    m.box(3.036,2.88,0,.062,.052,1.25,OAK,TIMBER)
    for s in [-1,1]:
        rope(m,(3.031,2.87,s*.586),(2.226,1.84,s*.943),.047,.01,FERRO)
        rope(m,(3.031,3.36,0),(4.177,.816,.494*s),.036,.011,FERRO)
    m.cyl(3.051,2.114,0,.137,.156,BRASS,BRASSWORK,12,.08)
    m.cyl(-4.063,.732,0,.034,1.728,IVORY,PAINTED,7,.02)
    for j in range(7):
        def flag(i,z):
            return (-4.063-.112*i,2.371-z-.048*sin(i*.42),.077*sin(i*1.11))
        for a,b,c in [(0.,.153,VANE),(.153,.228,LIME),(.228,.381,VANE)]:
            for s in [-1,1]:m.face([flag(j,a),flag(j+1,a),flag(j+1,b),flag(j,b)],c,PLAIN,(0,0,s))
    # A traveller's trunk and a compact mail bag on the forward platform.
    for s in [-1,1]:
        with m.at(2.873,.703,.458*s,.116*s):
            m.box(0,.093,0,.356,.196,.291,'744632',TIMBER)
            m.box(0,.207,0,.377,.053,.311,'98673a',TIMBER)
            for x in [-.118,.118]:
                m.box(x,.24,0,.028,.021,.319,'48402d',METAL)
                m.box(x,.123,.159*s,.028,.231,.021,'544430',METAL)
            m.box(0,.167,.178*s,.071,.047,.023,GILT,BRASSWORK)
    housings(m)

def housings(m):
    for s in [-1,1]:
        with m.at(WHEEL_CENTRE[0],WHEEL_CENTRE[1],WHEEL_CENTRE[2]*s,
                  0 if s>0 else pi):
            # The outer quadrants remain open so the blade tips and moving
            # connecting rods are visible both from the shore and in broadside.
            for j in range(20):
                a,b=pi*j/20,pi*(j+1)/20
                def pt(v,r,d):return (r*cos(v),r*sin(v),d)
                n=(cos((a+b)*.5),sin((a+b)*.5),0.)
                m.face([pt(u,.964,t) for u,t in [(a,-.4),(a,.386),(b,.386),(b,-.4)]],BLUEGREEN,ROOF,n)
                for r1,r2,c in [(.971,.904,IVORY),(.901,.839,BOTTLE),(.839,.814,GILT)]:
                    m.face([pt(u,r,.39) for u,r in [(a,r1),(b,r1),(b,r2),(a,r2)]],c,PAINTED,Z)
                if j%4==0:
                    m.beam(pt(a,.952,-.4),pt(a,.952,.389),.041,OXIDE,METAL)
            for j in range(11):
                u=j*pi/10
                m.beam((0,0,.376),(.878*cos(u),.878*sin(u),.376),.046,BOTTLE,PAINTED)
            m.box(0,.021,.392,2.046,.096,.079,BLUEGREEN,METAL)
            h._profile(m,0,.033,.422,.202,.057,20,'998456',BRASSWORK)
            h._profile(m,0,.033,.481,.147,.033,16,'265448',PAINTED)
            h._profile(m,0,.033,.511,.073,.023,12,'d9ac6a',BRASSWORK)
            for j in [-1,1]:
                m.box(.994*j,.234,.01,.19,.143,.834,FERRO,IRONWORK)
                m.beam((1.72*j,.19,-.417),(.983*j,.215,.361),.076,BOTTLE,METAL)
            m.box(0,.996,.01,.966,.07,.771,'4e5f5a',ROOF)
            m.box(0,1.089,.011,.764,.102,.513,GILT,BRASSWORK)
            m.box(0,1.15,.011,.728,.066,.442,'3a4746',IRONWORK)

def wheel(p):
    m=p.new('bay_paddle')
    m.rod((0,0,-.377),(0,0,.369),.115,FERRO,IRONWORK,16)
    for s in [-1,1]:
        with m.at(rot=pi if s<0 else 0):
            h._profile(m,0,0,.214,.18,.11,14,RUST,PAINTED)
            for j in range(14):
                u=j*TAU/14
                m.beam((0,0,.237),(.807*cos(u),.807*sin(u),.236),.048,'813222',PAINTED,.063)
                a=add((0,0,.254),(.684*cos(u),.684*sin(u),0))
                b=add((0,0,.254),(.684*cos(u+TAU/14),.684*sin(u+TAU/14),0))
                m.beam(a,b,.041,VANE,PAINTED)
                m.rod((a[0],a[1],.266),(a[0],a[1],.294),.029,'c6a670',BRASSWORK,7)
    for j in range(14):
        u=TAU*j/14
        m.prism((.747*cos(u),.747*sin(u),0.),(.087*cos(u),.087*sin(u),0.),
                (-.021*sin(u),.021*cos(u),0.),(0,0,.278),tint('9b4d2f',.83+(j%4)*.054),TIMBER)

def freeze(p):
    """A tessellated ice sheet with slabs shrinking at the waterline.

    Every floe is clipped against its neighbours' perpendicular bisectors,
    producing irregular leads rather than a grid of blue plates.
    """
    rng=random.Random(8120)
    def point(x,t):return x,north(x)+(south(x)-north(x))*t
    def inset(poly,x0,z0):
        # Kink every ridge at the same point in both neighbouring plates.
        # Triangulation through the seed keeps each asymmetric edge intact.
        amount=.963 if rng.random()<.093 else rng.uniform(.982,.999)
        def pt(v):
            x,z=v
            dx=x0+(x-x0)*amount
            dz=z0+(z-z0)*amount
            return dx+.071*sin(dx*7.6+dz*3.9),dz+.059*cos(dx*4.1-dz*7.6)
        pts=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            pts.append(pt(a))
            length=hypot(b[0]-a[0],b[1]-a[1])
            if length>.437:
                pts.append(pt(((a[0]+b[0])/2,(a[1]+b[1])/2)))
        return pts
    def cut(poly,mid,dir):
        if not poly:return []
        after=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            da=(a[0]-mid[0])*dir[0]+(a[1]-mid[1])*dir[1]
            db=(b[0]-mid[0])*dir[0]+(b[1]-mid[1])*dir[1]
            if da<0:after.append(a)
            if (da<0)!=(db<0):
                t=da/(da-db)
                after.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
        return after
    # Ribbon under the plates catches reflections in the darker pressure cracks.
    m=p.new('bay_freeze')
    for i in range(240):
        a=(i-120)*.741
        b=a+.741
        m.face([(x,SEA+.021,z) for x,z in (point(a,-.128),point(a,1.122),point(b,1.122),point(b,-.128))],
               '5d7273',ICE,Y)
    sites=[point(-86+i*1.793+rng.uniform(-.826,.826),j/9+rng.uniform(-.052,.052))
           for i in range(99) for j in range(-1,11) if rng.random()>.176]
    for x,z in sites:
        if 7.9<z<13.47 and -6.54<x<4.2 and rng.random()<.71:continue
        poly=[(x-2.5,z-2.5),(x+2.5,z-2.5),(x+2.5,z+2.5),(x-2.5,z+2.5)]
        for u,v in sites:
            if (u-x)**2+(v-z)**2>25 or (u==x and v==z):continue
            poly=cut(poly,((x+u)/2,(z+v)/2),(u-x,v-z))
        hgt=SEA+rng.uniform(.033,.074)
        col=tint(blend('738989','9fadaf',rng.random()),rng.uniform(.87,1.01))
        pts=inset(poly,x,z)
        for (u,q),(v,w) in zip(pts,pts[1:]+pts[:1]):
            m.face([(x,hgt,z),(u,hgt,q),(v,hgt,w)],col,ICE,Y)
        if rng.random()<.16:
            for i in range(4):
                u=x+rng.uniform(-.38,.26)
                q=z+rng.uniform(-.24,.35)
                r=rng.uniform(.046,.19)
                m.cyl(u,hgt-.021,q,r,r*.48,'9aabad',ICE,5,r*.39)

def make(p):
    hull(p)
    wheel(p)
    freeze(p)
    p.props['boxes']['bay_packet']=[9.48,3.36,3.49]
    travellers=[]
    for index,x,y,z,a in [(2,2.37,.687,.593,-.67),(5,-2.754,.686,.575,-1.92),
                           (0,-1.968,1.868,-.109,.901),(4,.071,1.868,.673,-1.981)]:
        # Lock walking animation tags to the standing pose on a moving deck.
        model=crowd.person(index)
        model.name='bay_crew'+str(index)
        for j in range(0,len(model.mat),2):model.mat[j]=0.
        p.meshes.append(model)
        p.library[model.name]=model
        travellers.append([model.name,x,y,z,a])
    p.props['packet']={
        'crew':travellers,'funnel':list(FIREBOX),'paddle':list(WHEEL_CENTRE),'radius':RADIUS,
        'moor':list(MOOR),'path':[[i*.5,round(course(i*.5),5)] for i in range(-99,100)]}
