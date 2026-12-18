"""The worn post track, later stone streets, and independent building works."""
from elm_land import *

def linear_floor(z):
    spacing=.647
    i=math.floor(z/spacing)
    def knot(j):
        t=j*spacing
        return next((u for u in (-.61,-3.12,-11.28,-14.52,-24.65) if abs(t-u)<spacing*.5),t)
    while knot(i)>z:i-=1
    while knot(i+1)<z:i+=1
    left,right=knot(i),knot(i+1)
    return terrace(left)+(terrace(right)-terrace(left))*clamp((z-left)/(right-left))

def trail(m,path,width,seed=30,cobbled=False):
    """Widened dirt and darker wheel beds, following each terrace in profile."""
    rng=random.Random(seed)
    last=None
    centre=[]
    for i,(x,z) in enumerate(path):
        A=path[max(0,i-1)]
        B=path[min(len(path)-1,i+1)]
        run=hypot(B[0]-A[0],B[1]-A[1])
        u=(A[1]-B[1])/run
        v=(B[0]-A[0])/run
        radius=width*.5*(1. if cobbled else 1.+.071*sin(i*.47))
        def point(d):
            a=x+d*u*radius
            b=z+d*v*radius
            y=linear_floor(b)
            if a<-29 or a>30 or b<-24.2:y=terrain_height(a,b)
            return a,y+(.062 if cobbled else .029)+.0018*(seed%4),b
        wobble=0. if cobbled else rng.uniform(-.151,.15)
        mid=0. if cobbled else sin(i*.47)*.04
        section=[(-1.,-.82),(-.82,.82),(.82,1.)] if cobbled else [
            (-1.-wobble,-.78),(-.78,-.61+mid),(-.61+mid,-.49+mid),(-.49+mid,.49+mid),(.49+mid,.61+mid),(.61+mid,.78),(.78,1.-wobble)]
        colors=[('9c9078',STONE),('827666',TARMAC),('9c9078',STONE)] if cobbled else [
            ('746844',GRAVEL),('907b5e',SOIL),('594630',SOIL),('887552',GRAVEL),
            ('5d4b38',SOIL),('8d7a59',SOIL),('766849',GRAVEL)]
        row=[(point(a),point(b)) for a,b in section]
        if last:
            for j,((a,b),(q,t)) in enumerate(zip(last,row)):
                c,k=colors[j]
                shading=tint(c,rng.uniform(.91,1.09))
                if cobbled:m.face([a,b,t,q],shading,k,Y)
                else:m.cart_strip([a,b,t,q],shading,k,j)
            if not cobbled and i%2:
                q=point(rng.choice((-1,1))*rng.uniform(.64,1.16))
                s=rng.uniform(.027,.073)
                m.cyl(q[0],q[1]-.022,q[2],s,.021+s*.4,tint('8e806d',rng.uniform(.77,1.2)),STONE,5,s*.69)
        last=row
        centre.append(point(0.))
    return centre

def log(p,tag,centre,width,main=0):
    """Cart route along a trail, for scenes/regions/traffic.gd."""
    line=[round(width,3),main]
    for x,y,z in centre[::2]+([centre[-1]] if len(centre)%2==0 else []):
        line.extend((round(x,3),round(y,3),round(z,3)))
    p.props.setdefault('roads',{}).setdefault(tag,[]).append(line)

def steps(m,x,y,z,w,rise,depth,count,lower=False):
    # Start at bottom of flight and climb towards -Z.
    for j in range(count):
        u=(j+.5)*depth/count
        v=max((j+1)*rise/count,linear_floor(z-(j+1)*depth/count)-y+.056)
        m.box(x,y+v*.5-.096,z-u,w,v+.192,depth/count+.006,
              tint('9a8a73',.89+.053*(j%4)),STONE,bottom=False)
        m.box(x,y+v-.031,z-u+depth/count*.5,w+.014,.052,.067,'b6a688',STONE,bottom=False)
    if not lower:
        for s in [-1,1]:
            x0=x+s*(w/2+.146)
            for j in range(4):
                u=(j+.5)*depth/4
                v=(j+1)*rise/4+.241
                m.box(x0,y+v*.5-.107,z-u,.296,v+.214,depth/4+.02,'736557',STONE,bottom=False)
                m.box(x0,y+v,z-u,.356,.116,depth/4,'ae9d81',STONE)
            fence(m,(x0,y+.514,z-.176),(x0,y+rise+.328,z-depth+.085),4,.43)

def streets(p):
    m=p.m
    # A path from the old ferry to the inland road predates the settlement.
    log(p,'',trail(m,[(i*.36,-.12+.14*sin(i*.21)) for i in range(-57,100)],1.07,17),1.07,1)
    log(p,'',trail(m,[(-16.83-.14*sin(i*.361),.03-i*.266) for i in range(101)],1.07,21),1.07)
    trail(m,[(-.68-.22*sin(i*.38),5.5-i*.251) for i in range(47)],1.18,19)
    log(p,'',trail(m,[(i*.389,-12.42+.31*sin(i*.221)) for i in range(-91,3)],.89,25),.89)
    log(p,'',trail(m,[(16.96+.157*sin(i*.324),.15-i*.289) for i in range(94)],.84,28),.84)
    for x,z,a,hh in [(-17.52,-1.06,.19,1.3),(-16.25,-11.6,-.17,.76),(-1.69,-2.08,.8,.86),
                     (1.32,.45,.2,1.24),(16.24,-1.13,.91,.74),(26.,-.94,0.,.68),(-10.1,-12.,1.1,1.2)]:
        y=terrain_height(x,z)
        # The central pre-settlement stone disappears under the civic steps.
        body=p.frame('lot_town') if x==-1.69 else p.m
        with body.at(x,y,z,a) as m:
            m.box(0,hh*.35,0,.227,hh*.8,.201,'6a5947',STONE)
            m.box(0,hh*.72,0,.264,.138,.265,'a0957c',STONE)
            for j in range(3):
                h._panel(m,0,hh*.61-.09*j,.104,.117-.022*j,.032,'423a30',PLAIN)
    m=p.m
    # Silted masonry weir. The stone walls belong to the disaster landscape,
    # not to a new project, and survive every ownership state.
    for x0,x1 in [(-26.85,-18.34),(-15.86,-7.08),(6.45,15.87),(17.88,27.91)]:
        for j in range(int((x1-x0)/.68)):
            x=x0+.68*j
            if sin(x*.61)>.87:continue
            y=.86+.15*cos(1.76*x)
            m.box(x,y-.41,-2.33,.674,1.,.55,'766451',STONE,bottom=False)
            if j%5:m.box(x,y+.109,-2.31,.673,.11,.627,'a4927c',STONE,bottom=False)
    # Stone contractor's ramp, walkways and gas lamps are delivered with town.
    g='done_town'
    m=p.frame(g)
    trail(m,[(i*.361,-.132) for i in range(-61,82)],1.26,33,True)
    log(p,g,trail(m,[(i*.341,-3.281) for i in range(-82,85)],.96,30,True),.96)
    for x in [-16.98,-5.93,5.09,16.97]:
        trail(m,[(x,.26-i*.226) for i in range(51)],.84,35,True)
    uphill='bay_upper_lane'
    lane=p.new('bay_hill')
    p.put('bay_hill',0.,0.,0.,0.,1.,uphill)
    trail(lane,[(i*.328,-11.16) for i in range(-85,89)],.91,31,True)
    log(p,uphill,trail(lane,[(i*.335,-14.614) for i in range(-83,85)],1.18,38,True),1.18)
    for x in [-16.98,16.97]:
        trail(lane,[(x,.26-i*.226) for i in range(50,69)],.93,35,True)
    for x in [.036,11.984,-10.947]:
        trail(lane,[(x,-14.41-i*.27) for i in range(36)],.83,39,True)
    steps(m,-.684,.027,-.61,3.27,MID+.037,2.58,10)
    for x in (-22.82,-11.23,10.91,22.85):
        steps(m,x,.039,-.56,1.32,MID+.03,2.58,10)
    for x in (-5.36,6.5):
        steps(lane,x,MID+.034,-11.18,1.49,HIGH-MID+.036,3.34,12)
    # The orchard walk follows the head of the old weir. Hawthorn and young
    # trees replace the wild flowers under the two new stairways.
    rng=random.Random(8183)
    stretches=[(-25.47,-17.97),(-15.78,-6.64),(-4.09,5.25),(7.8,15.29),(18.43,25.97)]
    for j,(a,b) in enumerate(stretches):
        mid=(a+b)*.5
        lane.box(mid,HIGH-1.01,-13.697,b-a,1.99,.603,'766355',STONE,bottom=False)
        n=round((b-a)/.677)
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            lane.box(x,HIGH-.009,-13.704,(b-a)/n-.005,.116,.673,
                     tint('b3a183',rng.uniform(.868,1.11)),STONE)
        for i in range(n*2):
            x=rng.uniform(a,b)
            z=rng.uniform(-13.23,-11.777)
            y=linear_floor(z)
            key='bush'+str(i%4) if i%5 else 'bay_bloom'+str(j%2)
            p.put(key,x,y-.068,z,rng.uniform(-pi,pi),rng.uniform(.861,1.52),uphill)
        for i,x in enumerate([a+.791,b-.72]):
            if i and j in [2,4]:continue
            z=-12.571+.232*sin(j*2)
            y=linear_floor(z)
            p.put('elm_bay'+str((i+j)%3),x,y-.171,z,rng.uniform(-pi,pi),
                  rng.uniform(.536,.827),uphill)
        fence(lane,(mid-1.967,HIGH+.047,-13.706),(mid+1.967,HIGH+.047,-13.706),5,.534)
    # Low promenade parapet. Split at every cross street so the lamps and
    # railings cannot be walked through even from an oblique camera.
    for x0,x1 in [(-28.,-24.01),(-21.66,-17.76),(-16.19,-12.38),(-10.06,-6.63),
                  (-5.24,-2.92),(1.63,4.51),(5.58,9.68),(12.08,16.29),(17.72,21.65),(24.1,28.2)]:
        n=round((x1-x0)/.7)
        m.box((x0+x1)/2,.64,-2.68,x1-x0,1.132,1.159,'877b69',STONE,bottom=False)
        for i in range(n):
            m.box(x0+(i+.5)*(x1-x0)/n,1.222,-2.614,(x1-x0)/n-.009,.085,1.16,LIME,STONE)
        fence(m,(x0,1.243,-2.126),(x1,1.243,-2.126),max(2,n//2),.563)
    for x in [-17.58,-6.44,-2.73,1.46,5.68,16.27,25.7]:
        p.put('lamp',x,.048,-.655,0,.942,g)
        p.glow(g,x,1.918,-.655,2.57,1.01,True)
    for x in [-24.06,-12.27,-6.58,4.06,12.06,17.77,23.96]:
        p.put('lamp',x,1.255,-2.41,0,.87,g)
        p.glow(g,x,3.007,-2.41,2.11,.94,True)
    for x in [-16.16,-6.72,.42,8.26,16.08,24.51]:
        p.put('lamp',x,HIGH+.044,-14.94,0,.85,uphill)
        p.glow(uphill,x,HIGH+1.71,-14.94,2.1,.93,True)
    for x in (-18.31,-15.01,-7.88,-4.33,2.86,6.93,13.37,18.33):
        p.put('harbor_bench',x,MID+.072,-2.48,pi,1.,g)
    for x in (-2.28,1.82,11.86,-7.78):
        p.put('harbor_pillarbox',x,.068,.391,0,1.,g)
    p.walk(g,(-15.71,.059,-.223),(22.67,.059,-.223),True)
    p.walk(g,(-21.53,1.238,-3.214),(-7.51,1.238,-3.214),True)
    p.walk(g,(1.24,1.238,-3.214),(16.79,1.238,-3.214),True)
    p.walk(g,(-.676,.069,-.502),(-.676,MID+.164,-3.253),True)
    p.walk(uphill,(-8.7,HIGH+.061,-14.515),(15.,HIGH+.061,-14.515),True)

def builders(p):
    # All works are composed from reusable contractors' props. Rigging is
    # fitted to its actual beam height even when the full town is still absent.
    m=p.new('bay_hoard')
    for i in range(8):
        x=(i-3.5)*.26
        hgt=.87+.054*sin(i*.773)
        m.box(x,hgt*.5,0,.251,hgt,.063,tint('7f624b',.82+.29*(i%3)/2),TIMBER)
    for x in [-.87,.87]:m.box(x,.482,.058,.087,1.087,.074,'624b36',TIMBER)
    for y in [.242,.692]:m.box(0,y,.047,2.11,.078,.077,'685039',TIMBER)
    m.beam((-.867,.195,.093),(.867,.764,.093),.069,'967351',TIMBER,.059)
    m=p.new('bay_frame')
    for x in [-1.,1.]:
        for z in [-.49,.49]:
            m.cyl(x,0,z,.041,3.4,'947250',TIMBER,7)
            for y in [.37,1.47,2.87]:
                m.cyl(x,y,z,.053,.076,'453b34',IRONWORK,7)
        for y in [1.4,2.8]:
            m.box(x,y,0,.084,.09,1.26,WOOD,TIMBER)
    for y in [1.48,2.88]:
        for i in range(5):
            m.box(.038*sin(i),y,(i-2)*.192,2.27,.058,.185,
                  tint('a4835e',1-.083*(i%3)),TIMBER)
        for z in [-.533,.533]:
            m.box(0,y+.436,z,2.17,.047,.053,'806043',TIMBER)
    for i in range(2):
        for z in [-.534,.534]:
            m.beam((-1.,1.4*i+.084,z),(1.,1.4*i+1.36,z),.056,'986f48',TIMBER)
    m=p.new('bay_cloth')
    for i in range(8):
        def drape(j,t):
            sag=sin(pi*j/8)
            return (-1+j*.25,.865-t*(.934-.16*sag)-.111*sag,.16*t+.084*cos(j*1.36)*t)
        for s in [-1,1]:
            m.face([drape(i,0.),drape(i+1,0.),drape(i+1,1.),drape(i,1.)],
                   tint('beae8c',.98+.08*sin(i)),PLAIN,(0,.14*s,s),(.86,.86,1.,1.))
    m=p.new('bay_ladder')
    for x in [-.167,.167]:m.beam((x,0,.41),(x,2.91,0),.047,'ac865e',TIMBER)
    for j in range(15):m.box(0,.15+.18*j,.412*(1.-(.15+.18*j)/2.91),.414,.046,.043,'735338',TIMBER)
    m=p.new('bay_planks')
    for i in range(4):
        for j in range(5):
            m.box(.068*sin(i+j),i*.095+.05,(j-2)*.142,2.46,.088,.137,
                  tint('ab845c',1-.092*((i+j)%3)),TIMBER)
    for x in [-.88,.88]:
        m.box(x,.39,0,.041,.031,.767,'55483c',IRONWORK)
        for z in [-.36,.36]:m.box(x,.199,z,.041,.39,.045,'55483c',IRONWORK)
    m=p.new('bay_board')
    for x in [-.381,.381]:m.box(x,.581,0,.061,1.162,.065,'76593c',TIMBER)
    m.box(0,.889,0,.962,.514,.104,'604d3e',TIMBER)
    for y in [.676,1.085]:m.box(0,y,.062,.906,.024,.018,'a98b58',BRASSWORK)
    for i in range(8):
        m.box((i-3.5)*.098,.879,.064,.053,.142 if i%3 else .092,.026,IVORY,PLAIN)

def construction(p):
    builders(p)
    for idx,(key,f) in enumerate(PLOTS.items()):
        _,_,_,_,w,d,ht=f
        g='work_'+key
        k=.79 if key=='camp' else (1.15 if key=='town' else 1.)
        rng=random.Random(707+idx)
        with p.plot(g) as m:
            if key=='ferry':
                m.box(0,-.096,.34,w-.121,.214,d+.364,'81664b',SOIL,bottom=False)
                m.box(.61,-.42,3.48,7.38,.917,2.41,'63513b',STONE,bottom=False)
            else:
                m.box(0,-.047,0,w-.129,.147,d-.132,'836644',SOIL,bottom=False)
            for j in range(int(w*d*.71)):
                x=rng.uniform(-.451,.451)*w
                z=rng.uniform(-.437,.437)*d
                m.cyl(x,.002,z,rng.uniform(.048,.143),rng.uniform(.034,.123),
                      tint(['8d6e56','9d7750','68513b'][j%3],rng.uniform(.76,1.11)),SOIL,5,.049)
            # A masonry shell and temporary timber roof bows.
            a=w*.28
            b=d*.236
            for x in [-a,a]:
                m.box(x,.654,-.056,.242,1.272,2*b+.18,'87503d',MASONRY,bottom=False)
                m.box(x,.84,-b,.418,1.621,.45,'93523b',MASONRY,bottom=False)
            for z in [-b,b]:
                m.box(0,.273,z,2*a,.511,.238,'794132',MASONRY,bottom=False)
                for s in [-1,1]:
                    m.box((.46*a+.42)*s,.731,z,.92*a,1.413,.197,'874832',MASONRY,bottom=False)
                if z<0:m.box(0,1.412,z,2*a,.136,.287,'a4805b',TIMBER)
            for x in [-a,0.,a]:
                m.box(x,1.49,0,.144,.13,2*b+.32,WOOD,TIMBER)
                for s in [-1,1]:
                    m.beam((x,1.52,(b+.174)*s),(x,2.49,0),.131,'99754e',TIMBER)
                m.box(x,1.965,0,.089,.99,.091,WOOD,TIMBER)
            m.box(0,2.48,0,2*a+.17,.114,.124,'a98257',TIMBER)
            for j in range(6):
                u=-a+(j+.5)*a/3
                m.box(u,.69,0,.052,1.379,.064,'7b5f3d',TIMBER)
        n=3 if w>7.8 else 2
        if key=='camp':n=1
        for i in range(n):
            x=(i-(n-1)/2)*2.05*k
            z=b+.504*k
            p.at(g,'bay_frame',x,.029,z,s=k)
            if i==idx%n:
                p.at(g,'bay_cloth',x,.029+1.04*k,z+.56*k,s=k)
                p.at(g,'bay_ladder',x+.31,.035,z+.65*k,s=k)
            if key in ('town','granary','mill') and i<2:
                p.at(g,'bay_frame',x,.03+2.89*k,z,s=k)
                p.at(g,'bay_cloth',x,.03+3.84*k,z+.56*k,s=k)
        p.at(g,'bay_planks',-w*.247,.049,-.39*d,-.09,.86)
        p.at(g,'bay_board',w*.292,.046,d*.44,-.09,.9)
        p.at(g,'harbor_crate',-w*.41,.067,.061,.29,.96)
        p.at(g,'harbor_cask',-.42*w,.043,.94,-.18,.9)
        p.at(g,'pass_derrick',w*.393,.032,-d*.148,pi*.87,.76*k)
        p.glow(g,-w*.38,.91,.791,1.34,.51)
        p.walk(g,(-.26*w,.04,-.37*d),(.25*w,.04,-.37*d))

def make(p):
    streets(p)
    banks(p)
    construction(p)
    enabling_works(p)


def banks(p):
    """The old road has an overgrown uphill path and a cut-stone well. Once
    chartered the same slopes carry clipped shrubs, flowerbeds and benches.
    """
    rng=random.Random(66911)
    g='lot_town'
    m=p.frame(g)
    trail(m,[(-.68-.22*sin(i*.38),5.5-i*.251) for i in range(45,73)],1.117,58)
    with m.at(.689,MID+.045,-5.461,-.293):
        for j in range(16):
            a=j*pi/8
            with m.at(.748*cos(a),.0,.748*sin(a),-a):
                m.box(0,.233,0,.177,.526,.317,tint('8a775d',.91+.053*(j%5)),STONE)
                if j not in (4,7,8):
                    m.box(0,.538,0,.253,.117,.321,tint('af997c',.846+.037*(j%5)),STONE)
        m.cyl(0,.046,0,.688,.077,'222d28',DARK_GLASS,16)
        for s in [-1,1]:
            m.beam((.851*s,0.,0.),(.797*s,1.988,-.116),.146,'5c3f2c',TIMBER)
            m.beam((.797*s,1.814,-.116),(.498*s,2.026,-.116),.087,'62432f',TIMBER)
            m.box(.794*s,1.267,-.086,.169,.171,.187,'453630',IRONWORK)
        m.box(0.,2.013,-.116,1.877,.156,.19,'6b5035',TIMBER)
        m.rod((-.997,1.313,-.071),(1.124,1.313,-.071),.087,'654a32',TIMBER,9)
        for j in range(9):
            m.rod((-.296+j*.068,1.313,-.071),(-.239+j*.068,1.313,-.071),.112,'82633c',TIMBER,7)
        rope(m,(.216,1.313,.024),(.207,.161,.062),.058,.019,'674334')
        m.beam((1.114,1.313,-.071),(1.143,1.068,.042),.051,FERRO,IRONWORK)
        m.box(1.217,1.068,.042,.196,.048,.047,OAK,TIMBER)
        for j in range(6):
            x=(j-2.5)*.316
            for s in [-1,1]:
                if j in (0,1) and s>0:continue
                m.beam((x,2.186,-.116),(x+.016*sin(j),1.941,-.116+s*(.682+.096*cos(j))),
                       .302,tint('776149',.86+.054*(j%4)),TIMBER,.084)
        m.box(0,2.211,-.116,2.147,.086,.116,'7f7153',TIMBER)
    for i in range(168):
        x=rng.uniform(-28.629,27.792)
        z=rng.uniform(-3.079,-.782)
        if min(abs(x+.616),abs(x+16.908),abs(x-16.911))<1.147:continue
        for j in range(1+i%4):
            u=x+rng.uniform(-.44,.44)
            v=z+rng.uniform(-.133,.133)
            if i%9==0 and j==1:
                key='bay_bloom'+str(i%2)
            elif i%5==2 and j==0:key='bay_shingle'+str(i%3)
            else:key='bush'+str((j+i)%4)
            p.put(key,u,linear_floor(v)-.074,v,rng.uniform(-pi,pi),rng.uniform(.718,1.511),g)
    g='done_town'
    m=p.frame(g)
    for a,b in [(-26.851,-24.368),(-21.167,-18.106),(-15.674,-12.871),(-9.781,-6.968),
                (-5.153,-3.261),(1.723,4.107),(5.893,9.439),(12.306,16.197),(18.057,21.113),(24.239,27.567)]:
        # Visually enclose the otherwise empty slope behind the towpath.
        z=-1.362
        n=round((b-a)/.536)
        for j in range(n):
            x=a+(j+.5)*(b-a)/n
            m.box(x,.203,z,(b-a)/n-.009,.393,.193,'866e53',STONE,bottom=False)
            m.box(x,.433,z,(b-a)/n,.092,.252,'b69f7a',STONE)
        for j in range(2*n+1):
            x=a+.074+(j+.5)*(b-a-.096)/(2*n+1)
            v=-1.693+.033*rng.random()
            m.cyl(x,.386,v,.148,.196,'59382d',MASONRY,7,.181)
            p.put('bush'+str(j%3),x,.534,v,rng.uniform(-pi,pi),rng.uniform(.772,1.058),g)
            if j%3==1:p.put('bay_bloom'+str(j%2),x,.571,v,rng.uniform(-pi,pi),1.118,g)
    # Existing pilings remain in front of the eastern warehouses. A path from
    # the public tow road runs to their landing steps.
    trail(m,[(21.353+.112*sin(i*.267),.407+i*.282) for i in range(33)],.819,36)
    for x in [20.848,21.935]:
        m.cyl(x,-.13,9.767,.121,.928,'6b4931',TIMBER,8)
        m.cyl(x,.689,9.767,.142,.097,FERRO,IRONWORK,8)
    for i in range(21):
        m.box(21.411,.013,9.796+i*.134,1.28,.114,.126,tint('916e46',.791+.074*(i%5)),TIMBER)
    for i in range(3):
        for s in [-1,1]:
            x=21.406+s*.564
            z=10.114+i*1.034
            m.cyl(x,-1.413,z,.093,1.723,'67513b',TIMBER,8)
            m.cyl(x,.183,z,.106,.078,'423934',IRONWORK,8)
    for i in range(18):
        x=rng.uniform(19.219,20.565)
        z=rng.uniform(8.224,10.676)
        p.put('bay_reed'+str(i%3),x,terrain_height(x,z)-.058,z,rng.uniform(-pi,pi),rng.uniform(.481,.801),g)
    p.put('harbor_cask',20.573,.029,9.574,-.11,.911,g)
    p.put('harbor_crate',20.514,.03,8.867,.173,.946,g)
    p.put('lamp',22.074,.072,9.456,.0,.86,g)
    p.glow(g,22.074,1.734,9.456,2.113,.882,True)
    p.walk(g,(21.481,.071,.811),(21.481,.073,12.212),True)


def enabling_works(p):
    """Distinct early engineering at the river, uphill town and farm."""
    for key,x,edge,half in [('ferry',.428,5.339,4.188),('granary',-.879,8.291,2.367),
                             ('bunker',.313,9.431,2.926)]:
        g='work_'+key
        with p.plot(g) as m:
            for side in [-1,1]:
                x0=x+half*side
                start=3.364
                for j in range(5):
                    z=start+j*(edge-start)*.25
                    rise=.417+.286*sin(1.879*j+.317*side)
                    m.cyl(x0,-1.657,z,.149,1.657+rise,'65432d',TIMBER,8,.128)
                    m.cyl(x0,rise-.066,z,.144,.048,FERRO,IRONWORK,8)
                    if j in (0,2,4):m.box(x,.053,z,half*2+.529,.176,.211,'82583a',TIMBER)
                    if j:m.beam((x0,-.059,z),(x0,-1.06,z-(edge-start)*.25),.148,WOOD,TIMBER)
                m.box(x0-side*.178,.162,(edge+start)/2,.179,.173,edge-start+.388,'936c45',TIMBER)
            for j in range(7):
                u=x-half+.189+.159*j
                length=(edge-start)*(.94+.072*cos(j*1.37))
                m.box(u,.289,start+length*.5,.153,.11,length,'a97c4d',TIMBER)
            rope(m,(x+half,.446,start),(x+half,.363,edge),.138,.019,'a48763')
            for k in range(5):
                z=start+.476+.311*k
                m.box(x,.238,z,half*1.673,.107,.267,'856447',TIMBER)
    with p.plot('work_mill') as m:
        # Mason's courses around the unfinished flue. A starter ring and a
        # loose pallet of refractory brick mark out the chimney footprint.
        x,z=3.467,-2.833
        m.box(x,.294,z,1.613,.53,1.557,'6f5541',STONE)
        m.cyl(x,.54,z,.631,2.583,'8b402c',MASONRY,16,.531)
        m.cyl(x,3.122,z,.476,.021,'372a21',TIMBER,16)
        for j in range(13):
            u=TAU*j/16
            with m.at(x+.504*sin(u),3.149,z+.504*cos(u),u):
                m.box(0,0,0,.186,.147,.171,'a75533',MASONRY)
        for i in range(4):
            for j in range(5):
                for k in range(3):
                    m.box(-4.598+j*.207,.139+.131*i,-2.777+k*.129,.199,.122,.111,
                          tint('9c4231',.923+.066*((i+j+k)%3)),MASONRY)
    p.at('work_mill','bay_ladder',3.956,.037,-2.364,.785,1.092)
    with p.plot('work_farm') as m:
        for j in range(5):
            x=-6.718+j*.448
            m.box(x,.029,-.121,.427,.114,6.796,'77522f',SOIL)
            m.box(x,.082,-.121,.318,.091,6.677,tint('5b4428',1+.07*(j%3)),SOIL)
            for i in range(16):
                if not (i+j)%3:continue
                m.cyl(x+.041*cos(i),.119,-3.187+i*.403,.111,.058,'6d5334',SOIL,5,.077)
        for j in range(9):
            m.box(-6.974,.373,-3.373+j*.823,.094,.725,.097,'896849',TIMBER)
        m.box(-6.974,.526,-1.713,.087,.101,3.332,'966b43',TIMBER)
    with p.plot('work_town') as m:
        x,z=-3.671,1.398
        m.box(x,.219,z,2.284,.423,2.254,'715d47',STONE)
        for side in [-1,1]:
            m.box(x+.858*side,1.587,z,.361,2.616,1.852,'92432f',MASONRY)
            m.box(x+.858*side,2.856,z,.404,.187,1.916,'baa280',STONE)
        with m.at(x,.401,z+.859):
            h._arc_band(m,0,1.177,.037,.783,.201,.147,'b49b72',PLASTER,11,True)
        m.box(x,3.091,z,2.236,.117,2.016,'875e3f',TIMBER)
        m.beam((x-.852,.523,z+.76),(x+.846,3.031,z+.736),.079,'ba8d58',TIMBER)
    p.at('work_town','bay_frame',-3.479,3.138,1.162,.0,.888)
