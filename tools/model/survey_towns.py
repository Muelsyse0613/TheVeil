"""Continental survey. Each town has a surveyed street plan and a few public
landmarks. Small roofscape meshes share repeated instances within the sheet.
No neighbourhood carries a single raised plinth or floats above its contour.
"""
from forge import *
from math import floor

ROOF_COLOURS=('364854','4b5256','6a4937','50524b','33564f','414b4b','7b4d37','48535b')
HOUSE_COLOURS=('914c37','86523e','a06a51','b7a27e','9d7659','946651','b9aa8f','ac9c82')
MAP_ROAD='b6a181'
MAP_EDGE='8d7a61'
MAP_SOIL='806548'
MAP_WALL='837367'


def _facade(m,x,y,z,w,h,c,k=PLAIN):
    m.face([(x-w*.5,y-h*.5,z),(x+w*.5,y-h*.5,z),(x+w*.5,y+h*.5,z),(x-w*.5,y+h*.5,z)],c,k,Z)


def _roofscape(i):
    """Short terraced houses, workshops and cottages. The eaves, party walls,
    gutters, flues and sash rhythm survive the scale of a continental view."""
    m=Mesh('survey_house%02d'%i)
    c=HOUSE_COLOURS[i%8]
    roof=ROOF_COLOURS[(i*3+1)%8]
    levels=(2,2,3,2,1,1,2,3,1,2,2,1)[i]
    w,d=3.03,2.526
    top=levels*.972+.306
    relief=1.06 if i in (1,4,6,9) else .729
    m.box(0,.113,0,w+.122,.226,d+.089,'72665a',STONE,bottom=False)
    m.box(0,top*.5+.068,0,w,top-.136,d,c,MASONRY if i%8<5 else PLASTER,.61,False)
    m.box(0,top-.053,0,w+.094,.103,d+.154,'b89e74',PLASTER,bottom=False)
    for s in (-1,1):
        with m.at(0,0,d*.5*s,0 if s>0 else pi):
            for row in range(levels):
                y=.722+.938*row
                for j in (-1,0,1):
                    if not row and not j and s>0:
                        _facade(m,0,.554,.026,.432,.856,'3d4035',TIMBER)
                        _facade(m,0,1.02,.029,.546,.076,'bfa47d',PLASTER)
                        continue
                    _facade(m,.926*j,y,.018,.424,.516,'354446',DARK_GLASS)
                    _facade(m,.926*j,y-.278,.038,.512,.071,'b6a584',PLASTER)
            if s>0 and i in (0,2,6,7):
                m.prism((0,1.029,.184),(1.406,0,0),(0,.043,0),(0,-.094,.199),('365d58' if i%2 else '714435'),TIMBER)
    if i in (1,4,6,9):
        with m.at(rot=pi/2):m.roof(0,top,0,d+.18,relief,w+.212,roof,k=SLATES)
        for s in (-1,1):
            m.face([(-1.542,top,1.369*s),(1.542,top,1.369*s),(0,top+relief,1.369*s)],c,MASONRY,(0,0,s))
            with m.at(0,0,1.385*s,0 if s>0 else pi):
                _facade(m,0,top+.357,.001,.339,.385,'37474b',DARK_GLASS)
    else:
        m.roof(0,top,0,w+.163,relief,d+.186,roof,.431 if i in (3,5,7) else 0,k=SLATES)
    x=(-1 if i%2 else 1)*.981
    if i in (1,4,6,9):x*=.721
    m.box(x,top+relief*.667,-.289,.302,relief+.39,.309,'6c4135',MASONRY)
    m.box(x,top+relief*1.161+.169,-.289,.371,.084,.347,'413b35',STONE)
    if i in (2,3,7,8):
        m.box(-x,top+.491,.179,.24,.985,.28,'6b3e2e',MASONRY)
    return m


def _corners(cx,cz,w,d,angle):
    co,si=cos(angle),sin(angle)
    return [(cx+i*w*.5*co+j*d*.5*si,cz-i*w*.5*si+j*d*.5*co)
            for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]


def _overlap(a,b,gap=.038):
    # Oriented plot rectangles. Separating axes are evaluated in ground space.
    dx,dz=b[0]-a[0],b[1]-a[1]
    if dx*dx+dz*dz>(a[5]+b[5]+gap)**2:return False
    for plot in (a,b):
        for u,v in ((plot[3],-plot[4]),(plot[4],plot[3])):
            extent=lambda p:p[2][0]*abs(p[3]*u-p[4]*v)+p[2][1]*abs(p[4]*u+p[3]*v)
            if abs(dx*u+dz*v)>extent(a)+extent(b)+gap:return False
    return True


def _parcel(x,z,w,d,a):
    return x,z,(w*.5,d*.5),cos(a),sin(a),hypot(w,d)*.5


class Town:
    def __init__(self,p,h,key,origin):
        self.p=p
        self.h=h
        self.key=key
        self.x,self.z=origin
        self.tag='contact' if key=='E' else ''
        self.rng=random.Random(1851+ord(key)*281)
        self.cells={}
        self.plots=[]
        self.lanes=[]
        self.layers={}
        self.m=self.layer()
        self.houses=0

    def layer(self,group=''):
        tag=group or self.tag
        if not tag:return self.p.m
        if tag not in self.layers:
            m=Mesh('survey_'+self.key+'_'+tag)
            self.layers[tag]=m
            self.p.meshes.append(m)
            self.p.put(m.name,0,0,0,group=tag)
        return self.layers[tag]

    def height(self,x,z):
        # Sample the two actual ground triangles. This also keeps small
        # foundations seated on a sloping bank at maximum map zoom.
        step=.46
        u,v=(x+self.x)/step,(z+self.z)/step
        i,j=floor(u),floor(v)
        u-=i;v-=j
        a,b,c,d=self._cell(i,j)
        if (i+j)%2==0:
            if v>u:return a+(d-a)*v+(c-d)*u
            return a+(b-a)*u+(c-b)*v
        if u+v<1:return a+(b-a)*u+(d-a)*v
        return c+(b-c)*(1.-v)+(d-c)*(1.-u)

    def _cell(self,i,j):
        if (i,j) not in self.cells:
            self.cells[i,j]=tuple(self.h.at(.46*x,.46*z) for x,z in ((i,j),(i+1,j),(i+1,j+1),(i,j+1)))
        return self.cells[i,j]

    def rail(self,x,z):
        return self.h.rails.dist(x+self.x,z+self.z)

    def river(self,x,z):
        return self.h.hydro.dist(x+self.x,z+self.z)

    def put(self,name,x,y,z,a=0,size=1,group=''):
        self.p.put(name,self.x+x,y,self.z+z,a,size,group or self.tag)

    def surface(self,x,z,w,d,a,level,low,c='847463',group=''):
        """Only a thin footing under its own building, following the grade."""
        m=self.layer(group)
        with m.at(self.x+x,0,self.z+z,a):
            depth=max(.034,level-low+.068)
            m.box(0,level-.5*depth,0,w,depth,d,c,STONE,bottom=False)

    def available(self,x,z,w,d,a,house=False,bank=.79):
        box=_parcel(x,z,w,d,a)
        if any(_overlap(box,other,.028 if house else .018) for other in self.plots):return
        if house and any(_overlap(box,lane,.002) for lane in self.lanes):return
        pts=_corners(x,z,w,d,a)
        pts.extend([((u[0]+v[0])*.5,(u[1]+v[1])*.5) for u,v in zip(pts,pts[1:]+pts[:1])])
        pts.append((x,z))
        if min(self.rail(xx,zz) for xx,zz in pts)<.72:return
        if min(self.river(xx,zz) for xx,zz in pts)<bank:return
        heights=[self.height(xx,zz) for xx,zz in pts]
        if min(heights)<.248 or max(heights)-min(heights)>(.165 if house else .347):return
        return box,max(heights)+.024,min(heights)

    def site(self,name,x,z,a,size,w,d,group='',off=(0,0),move=.81,bank=.79,extra=()):
        """Offset is the actual centre of a landmark's footprint, not its pivot."""
        co,si=cos(a),sin(a)
        ox,oz=((co*off[0]+si*off[1])*size,(-si*off[0]+co*off[1])*size)
        w,d=w*size,d*size
        points=[(x,z)]
        for q in range(1,int(move/.144)+1):
            points.extend((x+.144*q*cos(t*TAU/16),z+.144*q*sin(t*TAU/16)) for t in range(16))
        for px,pz in points:
            cx,cz=px+ox,pz+oz
            ok=self.available(cx,cz,w,d,a,bank=bank)
            if not ok:continue
            allotment,level,low=ok
            self.plots.append(allotment)
            # Survey pegs and scaffolding stand on the same prepared soil as
            # the future glasshouse or goods shed.
            self.surface(cx,cz,w,d,a,level,low,group='' if group and extra else group)
            self.put(name,px,level,pz,a,size,group)
            for label,tag in extra:self.put(label,px,level,pz,a,size,tag)
            return px,level,pz
        return None

    def street(self,pts,width=.178,c=MAP_ROAD,group='',block=True):
        """Drape the road surface at quarter-metre intervals. Stop at rivers;
        the few real crossings receive their own bridge decks and supports."""
        m=self.layer(group)
        for (x,z),(xx,zz) in zip(pts,pts[1:]):
            dx,dz=xx-x,zz-z
            length=hypot(dx,dz)
            if length<.046:continue
            if block:
                self.lanes.append(_parcel((x+xx)*.5,(z+zz)*.5,length+.062,width+.015,-atan2(dz,dx)))
            fx,fz=dx/length,dz/length
            def sample(d):
                a=x+fx*d;b=z+fz*d
                if self.height(a,b)<.254 or self.river(a,b)<.568:return None
                out=[]
                for t in (-.691,-.5,.5,.691):
                    vx=a-fz*width*t
                    vz=b+fx*width*t
                    y=self.height(vx,vz)
                    out.append((self.x+vx,y+(.021 if abs(t)<.6 else .014),self.z+vz))
                return out
            n=math.ceil(length/.255)
            p0=sample(-.041)
            for i in range(n):
                p1=sample((i+1)*length/n+.033)
                if p0 and p1:
                    for j in range(3):
                        m.face([p0[j],p0[j+1],p1[j+1],p1[j]],c if j==1 else MAP_EDGE,TARMAC,Y)
                p0=p1

    def block(self,a,b,side=0,gap=.023,scale0=.134,group='',kinds=None,odds=1.,offset=.0):
        """Consecutive doors share an alignment. Corner plots are checked against
        both intersecting streets, with rear courts between neighbouring rows."""
        dx,dz=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dz)
        if length<.53:return
        fx,fz=dx/length,dz/length
        rng=self.rng
        kinds=kinds or (0,1,2,3,6,7,8,9,10,11)
        for s in (-1,1) if side==0 else (side,):
            d=.051+rng.random()*.107
            while d<length:
                size=scale0*rng.uniform(.91,1.09)
                w,depth=3.252*size,2.977*size
                x,z=a[0]+fx*(d+w*.5),a[1]+fz*(d+w*.5)
                margin=depth*.5+.158+offset+rng.uniform(-.019,.019)
                x-=fz*margin*s;z+=fx*margin*s
                rot=-atan2(dz,dx)+(pi if s>0 else 0)
                if d+w>length+.061:break
                if rng.random()>odds:
                    d+=w+gap
                    continue
                ok=self.available(x,z,w,depth,rot,True)
                if not ok:
                    d+=.139
                    continue
                allotment,level,low=ok
                idx=rng.choice(kinds)
                self.plots.append(allotment)
                self.surface(x,z,w+.025,depth+.031,rot,level,low,'857460',group)
                self.put('survey_house%02d'%idx,x,level,z,rot,size,group)
                self.houses+=1
                d+=w+gap+rng.uniform(0,.047)

    def plan(self,roads,rows,group='',kinds=None):
        for points,width in roads:self.street(points,width,group=group)
        for a,b,s,size,odds in rows:
            self.block(a,b,s,scale0=size,group=group,kinds=kinds,odds=odds)

    def verge(self,points,density=.118):
        for x,z in points:
            if self.rail(x,z)<1.079 or self.river(x,z)<.646:continue
            if self.height(x,z)<.135:continue
            if any(_overlap(_parcel(x,z,.198,.198,0),lot) for lot in self.plots):continue
            size=density*self.rng.uniform(.79,1.27)
            self.put(('pine' if self.key in 'CD' else 'elm')+str(self.rng.randrange(4)),x,self.height(x,z)-.028,z,self.rng.random()*pi,size)


def _docks(t):
    """A tidal landing built from individual driven piles and two unequal
    jetties. The timbers start at the bank, not at a fabricated town base."""
    h=t.h
    water=t.p.water
    bank=-1.762
    # Track an irregular shoreline if the coast is resurveyed.
    coast=next((j*.067 for j in range(17,106) if t.height(bank,j*.067)<water),None)
    if coast is None:return
    y=max(.39,min(.693,t.height(bank,coast-.668)+.037))
    m=t.m
    with m.at(t.x+bank,0,t.z+coast):
        m.box(0,y-.141,-.279,2.329,.25,.666,'8c795c',STONE)
        for j in range(9):m.box((j-4)*.273,y-.577,-.044,.082,1.162,.123,'665443',TIMBER)
        for sx,end in ((-.903,1.784),(.779,1.267)):
            m.box(sx,y-.069,end*.5-.143,.368,.124,end+.329,'745537',TIMBER)
            for j in range(5):
                for s in (-1,1):
                    m.cyl(sx+s*.151,water-.321,end*j/4,.041,y-water+.393,'4e4033',TIMBER,6)
        m.box(.856,y-.307,.193,.714,.534,.601,'74674f',STONE)
        for j in range(16):
            m.box(-1.06+j*.143,y-.014,-.285,.132,.049,.583,'9c8061',TIMBER)
    t.put('harbor_derrick',bank+.794,y-.021,coast+.138,-1.027,.224)
    for x,z,s in ((-.379,-.344,.269),(.253,-.263,.335),(-.859,.641,.228)):
        t.put('harbor_crate',bank+x,y,coast+z,.239,s)
    for model,x,z,angle,size in (('harbor_lighter',-.39,.832,pi*.5,.236),
                                 ('harbor_tug',-1.584,1.743,1.238,.218),
                                 ('harbor_lighter',.39,1.432,1.734,.185)):
        if t.height(bank+x,coast+z)<water-.065:
            t.put(model,bank+x,water+.014,coast+z,angle,size)
    # Broad timber landing follows the existing bank down from the town road.
    m.beam((t.x+bank,.831,t.z+1.074),(t.x+bank,y-.049,t.z+coast-.405),.447,'977960',TIMBER,.103)



def _fish_quay(t):
    """A curved row of low chandlers' houses fronts the return of the quay.
    Each plot retains its own bank, with the timber walk on the water side."""
    line=[]
    for i in range(8):
        x=-.628+i*.315
        z=2.376+.272*i+.0081*i*i
        a=-atan2(.272+.0162*i,.315)
        level=.673+.021*sin(.641*i)
        size=(.117,.119,.115,.126,.132,.122,.118,.113)[i]
        corners=_corners(x,z,3.264*size,2.981*size,a)
        edge=max(t.height(u,v) for u,v in corners)
        level=max(level,edge+.008)
        line.append((x,z,a,level))
        d=.267
        ux,uz=x+sin(a)*d,z+cos(a)*d
        with t.m.at(t.x+ux,0,t.z+uz,a):
            t.m.box(0,level-.044,.091,.491,.066,.25,'a37f58',TIMBER)
            t.m.box(0,(level-.264)*.5,-.076,.472,level+.173,.178,'817464',STONE)
            t.m.cyl(.163,-.386,.166,.029,level+.428,'5c4232',TIMBER,7)
            t.m.cyl(.163,level+.013,.166,.031,.042,'b2a184',METAL,7)
        if i in (1,6):continue
        site=_parcel(x,z,3.247*size,2.911*size,a)
        if any(_overlap(site,b,.015) for b in t.plots):continue
        t.plots.append(site)
        t.surface(x,z,size*3.334,size*3.418,a,level,min(-.124,min(t.height(*v) for v in corners)))
        t.put('survey_house%02d'%((8,1,0,4,6,3,5,9)[i]),x,level,z,a,size)
        t.houses+=1
    for j in (1,6):
        x,z,a,y=line[j]
        t.m.beam((t.x+x+sin(a)*.397,y-.053,t.z+z+cos(a)*.397),
                 (t.x+x-sin(a)*.61,y+.099,t.z+z-cos(a)*.61),.227,'927657',TIMBER,.072)
    # Barges lie parallel to the diagonal working frontage.
    x,z,a,y=line[-2]
    t.put('harbor_lighter',x+sin(a)*.836,t.p.water+.017,z+cos(a)*.836,a,.164)



def _port(t):
    t.site('station',2.265,-2.12,.18,.247,12.89,6.48,off=(0,.344))
    t.site('dome',1.321,-4.354,-.411,.24,7.37,8.075,off=(0,.362),move=1.)
    t.site('plant',-2.55,-2.476,-.22,.254,5.69,4.707,off=(0,.812))
    t.site('mill',-2.903,-3.531,-.157,.154,7.297,7.327,off=(0,.217))
    _docks(t)
    # The old triangular island between three rail throats, with a waterfront
    # lane, curved streets behind the station and an uphill observatory walk.
    t.plan([
        ([(-3.911,-1.639),(-2.061,-1.246),(-.128,-1.004),(.771,-.944),(3.98,-1.525),(5.413,-2.03)],.195),
        ([(.488,-.921),(.372,-2.08),(.041,-3.329),(.444,-4.532),(1.032,-5.732)],.15),
        ([(.047,-3.338),(2.471,-3.218),(4.809,-3.544)],.172),
        ([(-2.074,-5.161),(-1.782,-3.509),(-1.496,-1.203),(-1.407,1.024),(-1.418,1.968)],.176),
        ([(-2.766,.917),(1.213,1.091),(3.781,.756),(5.762,.196)],.216),
        ([(.204,.918),(.686,2.62),(1.452,3.689),(2.141,4.996)],.173),
        ([(2.767,.843),(2.981,2.676),(3.612,4.449)],.168),
        ([(4.153,-3.49),(4.26,-.809),(4.724,1.391),(4.219,3.216),(2.805,3.351),(1.295,3.552)],.152),
        ([(.463,2.233),(2.797,2.074),(4.487,1.802)],.179),
        ([(-4.137,-1.806),(-3.862,-2.852),(-2.632,-3.098),(-1.863,-3.322)],.133)
    ],[
        ((-.01,-3.33),(5.336,-3.679),-1,.144,.978),
        ((4.153,-3.481),(4.271,-.746),0,.143,.99),
        ((-3.893,-2.861),(-1.69,-3.306),1,.119,.92),
        ((.465,-1.136),(.118,-3.326),-1,.123,1.),
        ((-2.126,-4.956),(-1.554,-1.414),0,.12,.98),
        ((-2.792,.899),(1.176,1.083),1,.124,1.),
        ((1.174,1.068),(5.516,.447),0,.157,.993),
        ((.468,2.232),(4.482,1.809),0,.139,1.),
        ((1.388,3.564),(4.193,3.209),0,.138,.974),
        ((.214,1.007),(1.484,3.624),0,.118,.894),
        ((4.679,1.428),(4.238,3.22),0,.114,.934),
        ((1.338,3.625),(2.141,5.057),0,.119,.883),
        ((.164,-3.312),(.468,-5.436),-1,.117,.878),
        ((2.443,-3.469),(4.153,-4.30),-1,.116,.904),
    ],kinds=(0,1,2,2,3,6,7,9,10))
    # Terraces climb towards the upper walk behind the main station.
    t.plan([
        ([(2.494,-3.252),(2.628,-4.939),(2.571,-5.725)],.139),
        ([(2.601,-4.481),(3.367,-4.593),(4.697,-4.513),(5.413,-3.825),(5.602,-2.434)],.146),
        ([(4.444,-3.469),(5.286,-3.026),(5.473,-1.901)],.128),
        ([(4.789,1.417),(5.568,1.706),(6.012,2.235)],.126),
        ([(1.731,4.191),(2.983,4.279),(3.957,4.034),(4.403,3.309)],.129),
    ],[
        ((2.625,-4.506),(4.714,-4.513),0,.128,.962),
        ((4.701,-4.511),(5.502,-3.335),0,.123,.944),
        ((4.517,-3.412),(5.417,-3.003),0,.121,.912),
        ((5.416,-3.693),(5.602,-2.03),0,.124,.965),
        ((2.476,-3.304),(2.589,-5.551),1,.117,.982),
        ((4.802,1.438),(5.927,2.093),0,.124,.943),
        ((1.723,4.194),(3.964,4.024),0,.122,.941),
        ((3.96,4.055),(4.555,3.254),1,.117,.93)
    ],kinds=(0,1,3,5,6,8,9,10))
    _fish_quay(t)
    t.verge([(-3.638,-2.792),(-3.827,-1.534),(-1.434,-3.15),(.06,-2.053),
             (.681,-3.436),(1.973,-3.736),(2.454,-4.003),(3.851,-3.244),
             (4.617,-2.871),(3.857,.674),(4.122,1.682),(2.013,3.514),(1.474,3.28),
             (.244,2.579),(.64,1.713),(-.842,1.346)],.13)


def _crossing(t,x,z,half):
    p,q=(x,z-half),(x,z+half)
    y=max(t.height(*p),t.height(*q))+.089
    with t.m.at(t.x+x,0,t.z+z):
        for s in (-1,1):
            for dz in (.861*half*s,.472*half*s):
                low=min(y-.11,t.height(x,z+dz)-.217)
                t.m.box(0,(low+y)/2,dz,.391,y-low,.147,'796a57',STONE)
            t.m.box(s*.157,y+.075,0,.023,.048,half*2.187,'7e5943',TIMBER)
            for i in range(7):t.m.box(.157*s,y+.043,(i-3)*half*.346,.029,.135,.031,'674a32',TIMBER)
        t.m.box(0,y-.057,0,.327,.088,half*2.193,'977453',TIMBER)


def _farms(t):
    t.site('valley_halt',-.422,1.954,-.812,.244,8.295,5.239,off=(0,.329))
    mill=t.site('valley_mill',-3.54,-.71,-pi/2,.209,5.718,5.77,off=(0,.371),bank=.707)
    if mill:
        x,y,z=mill
        t.put('valley_waterwheel',x,y+.209*.198,z-.209*3.279,-pi,.209)
    a,size=-.301,.217
    wind=t.site('valley_tower',3.846,1.051,a,size,4.239,5.443,off=(0,-.349))
    if wind:
        x,y,z=wind
        t.put('valley_sails',x+size*2.407*sin(a),y+size*5.332,z+size*2.407*cos(a),a,size)
    t.site('valley_hothouse',-.943,-4.429,-.146,.19,10.58,8.845,'done_farm',
           extra=(('valley_glass','done_farm'),('valley_building_farm','work_farm'),('valley_vacant_farm','lot_farm')))
    t.site('valley_shed',1.452,3.982,-.724,.19,8.621,4.798,'done_hub',
           extra=(('valley_building_hub','work_hub'),('valley_vacant_hub','lot_hub')))
    t.site('valley_elevator',4.809,2.524,-.687,.174,6.837,5.021,off=(0,.519))
    t.site('valley_barn',-4.412,2.428,-.244,.179,5.623,4.051)
    _crossing(t,-2.343,-1.946,1.326)
    t.plan([
        ([(-5.192,.359),(-3.683,.657),(-2.021,.694),(-.842,.887),(.945,2.655),(2.233,4.147)],.187),
        ([(-2.343,-.697),(-2.318,.899),(-2.736,2.102),(-1.534,3.464),(-.287,4.864)],.174),
        ([(-4.936,1.739),(-2.736,2.102),(-1.267,1.603)],.149),
        ([(-4.009,3.358),(-1.772,3.14),(.786,3.654)],.146),
        ([(-4.809,-4.161),(-2.334,-3.43),(.363,-3.112),(3.844,-2.93)],.178),
        ([(-2.343,-3.301),(-2.464,-4.528),(-3.143,-5.717)],.153),
        ([(1.139,.176),(2.132,1.081),(3.423,2.315),(4.467,3.53)],.182),
        ([(2.202,1.174),(3.718,1.927),(5.388,1.392)],.126)
    ],[
        ((-5.156,.367),(-.829,.935),0,.133,.946),
        ((-4.926,1.755),(-2.758,2.122),0,.135,.938),
        ((-2.645,2.139),(-.328,4.823),0,.139,.934),
        ((-4.196,3.373),(-1.843,3.116),0,.131,.837),
        ((-1.691,3.121),(.77,3.641),0,.119,.893),
        ((-4.888,-4.12),(-2.31,-3.431),-1,.126,.872),
        ((-2.319,-3.432),(3.811,-2.911),-1,.129,.878),
        ((1.116,.173),(4.453,3.531),0,.131,.979),
        ((3.746,1.942),(5.184,1.481),0,.118,.801),
        ((-2.434,-4.601),(-3.041,-5.521),0,.116,.813)
    ],kinds=(0,1,3,4,4,5,8,9,11))
    for x,z in ((-4.573,2.976),(-3.773,2.849),(-4.167,2.946),(-2.996,-4.671),(1.459,-3.638)):
        t.site('valley_rick',x,z,.32,.137,1.69,1.423,move=.27)
    t.verge([(-4.81,-.049),(-3.214,-.868),(-1.989,-.657),(-3.041,2.132),(-4.31,1.672),
             (-1.216,3.674),(.417,3.948),(2.179,.371),(3.334,1.913),(4.751,.855),
             (-3.149,-3.951),(-1.58,-3.21),(.991,-3.331),(1.453,-3.183)],.137)


def _works(t):
    m=t.m
    # The hoist, rope run and winding house use the actual district offsets.
    size=.241
    anchor=t.site('pit_frame',1.883,-2.513,0,size,15.154,5.22,off=(-5.187,0))
    if anchor:
        x,y,z=anchor
        t.put('pit_winder',x-9.167*size,y,z,0,size)
        for dz in (-.67,.67):t.put('pit_sheave',x,y+10.4*size,z+dz*size,0,size)
        with m.at(t.x+x,y,t.z+z,0,size):
            m.cyl(-11.049,0,-2.084,.588,8.226,'994c36',MASONRY,10,.344)
            m.cyl(-11.049,7.886,-2.084,.424,.466,'504036',MASONRY,10)
            for yy in (2.25,5.353,7.476):m.cyl(-11.049,yy,-2.084,.642-yy*.029,.096,IRON,IRONWORK,10)
    tip=t.site('pit_tipple',1.584,-.307,.082,.18,5.442,4.677,off=(.21,.113))
    if anchor and tip:
        x,y,z=anchor
        qx,qy,qz=tip
        for s in (-1,1):
            a=(t.x+x+.149*s,y+.445,t.z+z+.364)
            b=(t.x+qx+.149*s,qy+1.082,t.z+qz-.31)
            m.beam(a,b,.083,'804e34',TIMBER,.103)
            m.beam(add(a,(0,.193,0)),add(b,(0,.193,0)),.027,IRON,IRONWORK)
            for i in range(4):
                high=mix(a,b,i/4)
                m.beam(add(high,(0,.193,0)),(high[0],t.height(high[0]-t.x,high[2]-t.z)-.05,high[2]),.046,IRON,METAL)
                m.beam(high,add(mix(a,b,(i+1)/4),(0,.193,0)),.031,'9a583a',IRONWORK)
    # Old washery, waste banks and the stone wall of the lower engine road.
    t.site('valley_stokehouse',2.923,-1.329,-.423,.165,4.237,5.083,off=(0,.395))
    t.site('valley_barn',-2.873,-.394,.518,.159,5.59,4.031)
    rng=t.rng
    for i in range(8):
        x=-3.464+.327*i
        z=-.011+rng.uniform(-.237,.25)
        if t.rail(x,z)<.939:continue
        m.cyl(t.x+x,t.height(x,z)-.063,t.z+z,rng.uniform(.187,.338),
              rng.uniform(.201,.437),'343b40',ROCK,7,.058)
    t.site('pit_halt',-1.56,1.266,-.143,.187,13.941,4.295,'done_town',(.371,.367))
    t.site('pit_institute',1.417,1.459,-.153,.192,8.039,5.49,'done_town',(0,.114))
    t.site('pit_terrace1',-1.226,2.893,-.097,.183,7.848,3.848,'done_town',(0,.213))
    t.site('pit_terrace0',.601,3.038,-.097,.179,7.848,3.846,'done_town',(0,.154))
    # The haul road and adit settlement predate the township.
    t.plan([
        ([(-3.876,-.134),(-2.021,.41),(.152,.598),(2.492,.43),(3.789,-.048)],.196),
        ([(2.516,.425),(2.275,-1.787),(-.404,-1.657)],.16),
        ([(-3.854,.021),(-4.093,1.431),(-3.791,2.767)],.142)
    ],[
        ((-4.1,1.403),(-3.791,2.767),1,.119,.938),
        ((2.516,.425),(2.275,-1.787),1,.114,.699)
    ],kinds=(1,4,5,11))
    t.plan([
        ([(-3.929,1.746),(-2.749,1.951),(.025,2.153),(2.531,2.34),(3.694,2.127)],.191),
        ([(-.129,.571),(.183,1.903),(-.092,3.938)],.165),
        ([(2.596,.509),(2.532,2.357),(1.958,4.207)],.159),
        ([(-3.672,3.377),(-1.403,3.682),(1.901,3.847)],.137)
    ],[
        ((-3.995,1.759),(-2.736,1.962),0,.127,.947),
        ((.141,2.186),(3.697,2.142),1,.13,.963),
        ((2.619,.622),(2.416,2.337),-1,.117,.983),
        ((-3.421,3.332),(1.896,3.844),0,.126,.945),
        ((-4.12,1.403),(-3.791,2.767),-1,.122,.871),
    ],'done_town',(0,1,2,4,5,7,9,10))
    scaffold=t.layer('work_town')
    for x,z,span in ((-1.478,1.322,2.417),(1.449,1.482,1.356),(-.477,2.949,2.812)):
        with scaffold.at(t.x+x,t.height(x,z)+.034,t.z+z,-.096):
            scaffold.box(0,.058,0,span,.115,.626,'935641',MASONRY)
            for s in (-1,1):
                for k in range(6):
                    u=(k/5-.5)*span
                    scaffold.box(u,.363,.286*s,.04,.693,.04,'865731',TIMBER)
                    if k:scaffold.beam((u-span/5,.121,.292*s),(u,.589,.292*s),.031,'a58059',TIMBER)
                scaffold.box(0,.534,.283*s,span,.057,.106,'9c714c',TIMBER)
    t.verge([(-4.788,.379),(-4.612,1.185),(-4.353,2.836),(-2.555,3.932),
             (2.461,-2.659),(3.527,-1.961),(3.436,.761),(3.591,1.76)],.116)


def _pass(t):
    t.site('pass_dispatch',-2.027,-.237,1.45,.244,7.722,5.843,off=(-.137,.618),
           extra=(('pass_post_silent','lot_survey'),('pass_post_repair','work_survey'),('pass_post_clear','done_survey')))
    t.site('pass_observatory',2.197,-1.957,-.411,.273,6.935,7.531,off=(0,.293))
    t.site('pass_camp',-2.829,-2.107,.217,.184,2.731,3.418,off=(0,.144))
    t.site('pass_derrick',-1.775,-2.724,.042,.177,4.407,1.477,off=(.873,0))
    t.plan([
        ([(-1.412,-4.347),(-1.53,-2.134),(-2.735,-1.53),(-2.736,1.269),(-3.631,2.194)],.151),
        ([(-2.811,1.302),(-.909,1.33),(.726,1.215),(2.22,.622),(2.749,-.574),(3.717,-2.565)],.171),
        ([(1.017,1.121),(1.197,-.497),(1.748,-1.239)],.135)
    ],[
        ((-2.72,-1.53),(-2.738,1.245),1,.119,.764),
        ((-2.72,1.331),(-.961,1.288),1,.129,.838),
        ((1.109,1.136),(2.475,.435),1,.124,.776),
        ((1.067,1.173),(1.226,-.491),1,.119,.777),
    ],kinds=(1,4,4,5,8,11))
    t.verge([(-3.441,-2.461),(-2.664,-2.927),(-2.05,-3.532),(-3.09,.375),(-3.813,-.504),
             (-3.72,1.174),(1.821,.379),(2.728,-.436),(3.293,-.879),(3.271,-2.154),
             (3.743,-2.122),(3.019,-3.69),(2.466,-3.366),(1.04,-2.663)],.169)


def _northern(t):
    # All ground works, even the square and alleys, belong to contact.
    t.site('north_terminus',1.252,1.33,.87,.241,14.656,6.377,off=(-.43,.739))
    t.site('north_exchange',-1.095,-2.367,0,.256,11.671,6.895,off=(0,.055))
    t.site('north_bond',-3.293,.454,-.086,.195,5.147,7.492,off=(0,.77))
    t.site('north_bond',-4.581,.553,-.103,.19,5.147,7.492,off=(0,.77))
    t.site('valley_elevator',3.694,1.417,.721,.192,6.87,5.017,off=(0,.517))
    t.site('valley_stokehouse',-3.811,-1.996,-.053,.183,4.245,5.06,off=(0,.432))
    with t.m.at(t.x-1.713,.849,t.z-1.167):
        t.m.box(0,-.048,0,2.519,.127,.666,'b5a081',TARMAC,bottom=False)
        for s in (-1,1):
            t.m.box(.876*s,.045,0,.431,.071,.271,'ad8861',TIMBER)
            for i in (-1,1):t.m.box(.876*s+.157*i,.132,0,.026,.226,.034,'775131',TIMBER)
            t.m.roof(.876*s,.212,0,.509,.092,.361,'934f36',k=TIMBER)
    t.plan([
        ([(-5.397,-.78),(-3.048,-.913),(-.776,-1.139),(.483,-1.259),(2.184,-1.102),(4.569,-.941)],.208),
        ([(-2.732,-4.348),(-2.662,-2.317),(-2.474,-.97),(-2.286,.537),(-2.43,1.62),(-3.273,3.136)],.156),
        ([(.663,-4.768),(.761,-3.265),(.847,-1.183),(.966,-.122)],.183),
        ([(-4.419,-3.743),(-2.893,-3.622),(.715,-3.54),(3.841,-3.661)],.153),
        ([(2.389,-4.601),(2.235,-2.145),(2.441,-.675),(3.641,.358),(4.907,.233)],.152),
        ([(-5.32,1.63),(-2.399,1.513),(-1.323,2.467),(.141,3.458),(1.604,4.609)],.179),
        ([(.231,3.469),(1.423,2.706),(2.514,1.677),(3.243,.687)],.154),
        ([(1.597,4.553),(3.033,3.249),(4.059,2.259),(4.757,1.627)],.166)
    ],[
        ((-4.427,-3.723),(.728,-3.556),-1,.133,.954),
        ((.693,-3.57),(3.939,-3.651),0,.139,.983),
        ((.805,-3.321),(.883,-1.215),-1,.145,.998),
        ((2.33,-4.263),(2.414,-.666),-1,.153,.998),
        ((-2.777,-3.701),(-2.48,-.942),1,.125,.963),
        ((-5.24,-.815),(-3.033,-.909),-1,.131,.884),
        ((-5.349,1.575),(-2.491,1.555),1,.134,.969),
        ((-2.282,.623),(-2.43,1.61),-1,.12,.838),
        ((.031,3.484),(3.22,.684),1,.137,.975),
        ((1.583,4.528),(4.736,1.581),0,.139,.884),
        ((-.229,3.198),(1.534,4.644),1,.143,.987),
        ((3.772,.343),(4.973,.247),-1,.138,.934),
        ((3.532,-3.577),(3.881,-1.011),-1,.127,.982),
        ((-5.021,-3.879),(-4.789,-1.11),0,.124,.834)
    ],kinds=(2,3,6,6,7,7,10,11))
    t.verge([(-5.009,-1.772),(-2.468,-1.344),(-2.681,-3.269),(-1.249,-3.417),(.64,-1.157),
             (1.953,-1.203),(2.596,-2.973),(-2.671,1.613),(.007,3.652),(2.09,3.493),
             (2.573,1.751),(3.454,2.316),(4.147,-.711)],.123)


def dress(p,h):
    """Add only the five settlements and their selectable centres to W."""
    from atlas import TOWNS
    p.meshes.extend(_roofscape(i) for i in range(12))
    for key,fn in (('A',_port),('B',_farms),('C',_works),('D',_pass),('E',_northern)):
        x,z=TOWNS[key]
        t=Town(p,h,key,(x,z))
        fn(t)
        p.spot(key,x,h.grade(x,z)+2.047,z)
