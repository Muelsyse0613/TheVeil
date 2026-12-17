"""Cultivated valleys on the continental relief. All lengths are chart units.

The long boundaries follow the bends of the low rivers. The shorter divisions
are individual tenancies, with narrower holdings where the river turns. The
plough lines and gravel surfaces are cut at the same edges as the ground mesh.
No renderer, network resources or simulation state are needed by this module.
"""
from forge import *
from math import floor, ceil, dist
from relief import Profile


# Each holding is a four-sided strip, from the headland at its upper left,
# around the two ends and back. Subdivision counts run across the long side.
# Rows on a neighbouring strip need not begin at the same fence line.
_HOLDINGS = (
    # Sui, upper river meadows
    ('B',((-49.612,-7.193),(-38.213,-6.160),(-37.719,.118),(-46.931,1.965)), (2,3,1,2)),
    ('B',((-37.787,-6.104),(-30.774,-5.473),(-27.626,1.004),(-36.194,1.103)), (1,2,2)),
    ('B',((-43.663,-12.753),(-31.766,-10.962),(-33.276,-6.313),(-45.112,-7.794)), (1,2,1,1)),
    ('B',((-29.783,-4.910),(-20.236,-3.103),(-17.681,2.498),(-26.845,1.132)), (2,2,1)),
    # The opposite bank, in the wedge above the line to the port
    ('B',((-32.582,7.641),(-24.321,5.163),(-25.412,11.582),(-33.056,11.458)), (1,2,2)),
    ('B',((-23.831,5.221),(-16.620,7.891),(-17.212,13.572),(-24.914,11.482)), (2,1,2)),
    # The larger open fields south of the line
    ('B',((-46.468,12.566),(-38.659,14.114),(-40.565,21.128),(-47.061,19.193)), (2,1,2)),
    ('B',((-38.012,14.226),(-29.728,15.002),(-29.471,22.213),(-40.032,21.247)), (2,3,2)),
    ('B',((-29.184,15.191),(-21.271,14.762),(-17.428,21.612),(-28.958,22.321)), (2,1,3,2)),
    ('B',((-46.671,20.742),(-36.634,23.107),(-38.327,27.761),(-48.362,24.578)), (1,2,1)),
    # Port allotments: short narrow fields between the foothills and tracks
    ('A',((3.271,11.514),(11.031,11.794),(11.372,18.237),(2.438,19.591)), (2,2,3)),
    ('A',((11.708,11.665),(20.876,9.553),(20.122,16.524),(12.337,18.086)), (1,2,2)),
    ('A',((4.862,3.121),(12.082,1.114),(10.396,9.821),(3.623,10.438)), (1,3,2)),
    ('A',((5.303,24.389),(12.871,21.829),(13.784,26.708),(6.194,28.667)), (2,1,2)),
    # The eastern tributary and isolated northern infields
    ('C',((26.753,13.486),(31.132,10.488),(31.363,15.978),(25.879,18.234)), (2,2)),
    ('E',((2.041,-32.666),(9.910,-31.469),(8.417,-27.317),(3.824,-26.503)), (1,1,2)),
    ('E',((25.943,-39.487),(32.742,-41.592),(33.424,-36.713),(25.091,-35.416)), (1,2,1)),
    ('E',((25.527,-34.881),(30.679,-35.622),(29.998,-30.461),(25.037,-29.774)), (1,2)),
)

# Greens, stubble and exposed loam. Luminance differences remain visible after
# haze and night grading but no one crop competes with the region markers.
_ROTATION = (
    ('7c804e','8a885a',FIELD,.318,.029),
    ('666e48','767e52',FIELD,.353,.035),
    ('9e8b58','ad9763',FIELD,.294,.032),
    ('8b754d','9b8458',FIELD,.312,.028),
    ('715b44','7a654d',SOIL,.243,.022),
    ('6f7954','7a8059',GRASS,.594,.017),
    ('847c57','90865f',FIELD,.331,.025),
)
_STONE='948268'
_HEATH='5d6743'


def _lerp(a,b,t):
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)


def _point(quad,u,v):
    a,b,c,d=quad
    return _lerp(_lerp(a,b,u),_lerp(d,c,u),v)


def _split(poly,a,b,c):
    """Divide a convex XZ polygon by ax + bz = c, carrying rise and colour."""
    lo,hi=[],[]
    if not poly:return lo,hi
    u=poly[-1]
    fu=a*u[0]+b*u[1]-c
    for v in poly:
        fv=a*v[0]+b*v[1]-c
        if (fu>1e-8 and fv< -1e-8) or (fu< -1e-8 and fv>1e-8):
            t=fu/(fu-fv)
            q=tuple(x+t*(y-x) for x,y in zip(u,v))
            lo.append(q)
            hi.append(q)
        if fv<=1e-8:lo.append(v)
        if fv>=-1e-8:hi.append(v)
        u=v
        fu=fv
    return lo,hi


class _Ground:
    """Read the actual regular relief lattice, including its diagonal choices.

    The detached generator also works from h.at alone during layout tests.
    Each cell caches two affine height functions. A field edge split on a
    terrain triangle can therefore meet the surrounding grass at both ends.
    """
    def __init__(self,m,h):
        self.m=m
        self.h=h
        self.base=None
        self.step=.46
        self.cells={}
        n=len(m.p)//3
        if n>1000 and m.p[3]>m.p[0] and m.p[2]==m.p[5]:
            nx=1
            while nx<n and m.p[3*nx+2]==m.p[2]:nx+=1
            if 100<nx<n and m.p[nx*3]==m.p[0] and m.p[nx*3+2]>m.p[2]:
                self.step=round((m.p[(nx-1)*3]-m.p[0])/(nx-1),6)
                self.base=round(-m.p[0]/self.step),round(-m.p[2]/self.step),nx

    def cell(self,i,j):
        cache=self.cells
        if (i,j) in cache:return cache[i,j]
        step=self.step
        x,z=i*step,j*step
        if self.base:
            xx,zz,nx=self.base
            top=(zz+j)*nx+xx+i
            p=self.m.p
            a,b,c,d=(p[k*3+1] for k in (top,top+1,top+nx+1,top+nx))
            start=6*((zz+j)*(nx-1)+xx+i)
            # The diagonal connects either opposite pair of vertices.
            tri=self.m.idx[start:start+3]
            diag=top in tri and top+nx+1 in tri
        else:
            a,b,c,d=(self.h.at(ii*step,jj*step) for ii,jj in
                      ((i,j),(i+1,j),(i+1,j+1),(i,j+1)))
            diag=bool((i+j+1)&1)
        if diag:
            split=(1,-1,x-z)
            f=(a,(c-d)/step,(d-a)/step)
            g=(a,(b-a)/step,(c-b)/step)
        else:
            split=(1,1,x+z+step)
            f=(a,(b-a)/step,(d-a)/step)
            g=(b+d-c,(c-d)/step,(c-b)/step)
        cache[i,j]=(x,z,split,f,g)
        return cache[i,j]

    def y(self,x,z):
        ox,oz,(u,v,k),lo,hi=self.cell(floor(x/self.step),floor(z/self.step))
        a,b,c=lo if u*x+v*z<k else hi
        return a+b*(x-ox)+c*(z-oz)

    def fill(self,pts,col,material):
        """Lay a quadrilateral on every terrain triangle it actually touches."""
        step=self.step
        left=floor(min(v[0] for v in pts)/step)
        right=ceil(max(v[0] for v in pts)/step)
        for i in range(left,right):
            column,pts=_split(pts,1,0,(i+1)*step)
            if len(column)<3:continue
            near=floor(min(v[1] for v in column)/step)
            far=ceil(max(v[1] for v in column)/step)
            for j in range(near,far):
                box,column=_split(column,0,1,(j+1)*step)
                if len(box)<3:continue
                ox,oz,line,f,g=self.cell(i,j)
                for poly,(a,b,c) in zip(_split(box,*line),(f,g)):
                    if len(poly)<3:continue
                    # Reject slivers at grid corners before float32 conversion.
                    q=[]
                    for t in poly:
                        if not q or abs(t[0]-q[-1][0])+abs(t[1]-q[-1][1])>1e-5:q.append(t)
                    if len(q)>2 and abs(q[-1][0]-q[0][0])+abs(q[-1][1]-q[0][1])<1e-5:q.pop()
                    if len(q)<3:continue
                    p0,p1,p2=q[:3]
                    area=(p1[0]-p0[0])*(p2[1]-p0[1])-(p2[0]-p0[0])*(p1[1]-p0[1])
                    if abs(area)<1.3e-8:continue
                    world=[(x,a+b*(x-ox)+c*(z-oz)+h,z) for x,z,h,_ in q]
                    self.m.face(world,col,material,Y,[v[3] for v in q])


class _Footprint:
    """Coarse bins of oriented edges for the forest pass. Distances include crowns."""
    def __init__(self):
        self.grid={}

    def add(self,quad,pad=.296):
        edges=[]
        for a,b in zip(quad,quad[1:]+quad[:1]):
            dx,dz=b[0]-a[0],b[1]-a[1]
            edges.append((-dz,dx,dx*a[1]-dz*a[0]-pad*hypot(dx,dz)))
        x,z=zip(*quad)
        for i in range(floor((min(x)-pad)/2),floor((max(x)+pad)/2)+1):
            for j in range(floor((min(z)-pad)/2),floor((max(z)+pad)/2)+1):
                self.grid.setdefault((i,j),[]).append(edges)

    def __call__(self,x,z):
        return any(all(a*x+b*z>c for a,b,c in shape)
                   for shape in self.grid.get((floor(x/2),floor(z/2)),()))


def _plough(ground,quad,crop,rng):
    """Parallel curved furrows. Each long boundary follows the previous pass."""
    c0,c1,kind,spacing,relief=_ROTATION[crop]
    a,b,c,d=quad
    width=.5*(dist(a,b)+dist(c,d))
    length=.5*(dist(a,d)+dist(b,c))
    n=max(4,round(width/spacing))
    bend=rng.uniform(-.27,.27)/width
    rows=max(2,round(length/1.421))
    dull=rng.uniform(.912,1.048)
    def node(u,v,dy,lum):
        s=u+bend*sin(pi*v)*sin(pi*u)
        # A taper at the ends of the outermost passes leaves room for a
        # horse to turn. The remaining furrows have a small irregular margin.
        e=max(0.,(abs(u-.5)-.346)/.154)**1.89
        start=(.174*e+.023*(1+sin(u*18.7+length)))/length
        end=(.246*e+.027*(1+sin(u*15.34+width)))/length
        run=start+(1-start-end)*v
        shade=lum*(.944+.065*sin(u*12.4+width+3.53*v)+.038*cos(v*12.791+length+u))
        return (*_point(quad,s,run),dy,shade)
    previous=None
    for i in range(n*2+1):
        t=i/(n*2)
        crest=i%2
        lum=(1.048 if crest else .809)*rng.uniform(.969,1.032)
        dy=.012+crest*relief
        line=[node(t,j/rows,dy,lum) for j in range(rows+1)]
        if previous:
            c=tint(blend(c0,c1,.277+.24*sin(i*1.046)+.153*crest),dull)
            for j in range(rows):
                ground.fill([previous[j],line[j],line[j+1],previous[j+1]],c,kind)
        previous=line


def _crop_margin(q,u0,u1,v0,v1):
    return tuple(_point(q,u,v) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1)))


def _parcel(q,clearance):
    a,b,c,d=q
    x=clearance*2/(dist(a,b)+dist(c,d))
    z=clearance*2/(dist(a,d)+dist(b,c))
    return _crop_margin(q,x,1-x,z,1-z)


def _divisions(q,counts,rng):
    """Staggered end cuts bounded by the historic long field boundaries."""
    a,b,c,d=q
    count=len(counts)
    prev=(a,d)
    for k,total in enumerate(counts):
        u=(k+1)/count
        left,right=[u+rng.uniform(-.227,.227)/count for _ in range(2)]
        end=(_lerp(a,b,left),_lerp(d,c,right)) if k<count-1 else (b,c)
        row,other=prev[0],end[0]
        for j in range(total):
            v=(j+1)/total
            t0,t1=[v+rng.uniform(-.172,.172)/total for _ in range(2)]
            below=_lerp(*prev,t0) if j<total-1 else prev[1]
            opposite=_lerp(*end,t1) if j<total-1 else end[1]
            yield (row,other,opposite,below),k,j
            row,other=below,opposite
        prev=end


def _lane(ground,avoid,a,b,width=.153):
    """A low gravel lane with dark grass verges."""
    dx,dz=b[0]-a[0],b[1]-a[1]
    half=width*.5/hypot(dx,dz)
    nx,nz=dz*half,-dx*half
    q=((a[0]+nx,a[1]+nz),(b[0]+nx,b[1]+nz),
       (b[0]-nx,b[1]-nz),(a[0]-nx,a[1]-nz))
    avoid.add(q,.238)
    for n0,n1,rise,lum in ((0,.23,.012,.649),(.23,.77,.019,1.018),(.77,1,.012,.641)):
        a0,b0,b1,a1=_crop_margin(q,0,1,n0,n1)
        ground.fill([(*a0,rise,lum),(*b0,rise,lum),(*b1,rise,lum),(*a1,rise,lum)],
                    'a7936c',GRAVEL)


def _hedgerow(p,ground,a,b,rng,stone=False):
    """A broken line of mixed thorn, or a low wall on a steeper headland."""
    m=p.m
    length=dist(a,b)
    count=max(3,round(length/.349))
    nx,nz=(b[1]-a[1])/length,(a[0]-b[0])/length
    gap=rng.randrange(1,count-1)
    previous=None
    for j in range(count+1):
        t=j/count
        x,z=_lerp(a,b,t)
        u=rng.uniform(-.017,.017)
        x,z=x+nx*u,z+nz*u
        y=ground.y(x,z)
        h=rng.uniform(.082,.101) if stone else rng.uniform(.078,.193)
        r=.048 if stone else rng.uniform(.048,.097)
        ring=[(x+nx*dx,y+dy,z+nz*dx) for dx,dy in
              ((-r,-.059),(-.68*r,h*.86),(r*.16,h),(.79*r,.84*h),(r,-.059))]
        if previous and j!=gap and rng.random()>.129:
            col=tint(_STONE if stone else _HEATH,rng.uniform(.698,.98))
            for k in range(4):
                up=((k-1.5)*nx,.173 if k in (0,3) else 1,(k-1.5)*nz)
                shades=(.43,.43,.721,.704) if k==0 else ((.83,.82,.463,.478) if k==3 else (.857,.79,1,1.088))
                m.face([previous[k],ring[k],ring[k+1],previous[k+1]],col,STONE if stone else GRASS,up,shades)
        if not stone and j!=gap and rng.random()<.086:
            p.put('elm%d'%rng.randrange(4),x,y-.024,z,rng.random()*pi,rng.uniform(.059,.129))
        previous=ring


def _house(m,x,z,w,d,h,tone,roof,chute):
    """Stone-footed byre or croft, chimney pots and a single front cart door."""
    m.box(x,-.085,z,w+.024,.231,d+.018,'746858',STONE,bottom=False)
    m.box(x,h*.51,z,w,h,d,tone,PLASTER,bottom=False)
    m.roof(x,h,z,w+.063,d*.321,d+.056,roof,lip=.029,k=SLATES)
    m.box(x-.14*w,h*.371,z+d*.497,.155,.742*h,.022,'534735',TIMBER)
    m.box(x+.27*w,h*.617,z+d*.503,.116,.283*h,.02,'3c4441',PLAIN)
    m.box(x+.27*w,h*.437,z+d*.517,.142,.031,.038,'ac9d7e',PLAIN)
    if chute:
        m.box(x-.361*w,h+.117,z-.069,.126,.412,.116,'824c36',MASONRY)
        m.box(x-.361*w,h+.33,z-.069,.144,.051,.144,'695447',STONE)


def _farmstead(p,ground,quad,rng):
    """The cottage faces its own yard; the byre turns to shut out the wind."""
    m=p.m
    a,b,c,d=quad
    x,z=_point(quad,.502,.517)
    yaw=atan2(a[1]-b[1],b[0]-a[0])
    # The byre and house are bedded separately, to follow sloping fields.
    def cottage(u,v,angle,w,d,h,wall,tiles,pot):
        xx=x+u*cos(yaw)+v*sin(yaw)
        zz=z-u*sin(yaw)+v*cos(yaw)
        y=ground.y(xx,zz)
        with m.at(xx,y+.011,zz,yaw+angle):
            _house(m,0,0,w,d,h,wall,tiles,pot)
    ground.fill([(*v,.013,rng.uniform(.861,.973)) for v in quad],'827452',SOIL)
    side=x+z>0 or sin(x*2.1)<0
    if side:
        cottage(-.293,-.348,.041,.833,.459,.316,'ab8f6b','564943',True)
        cottage(.439,-.109,pi*.5-.16,.937,.352,.245,'8f6949','4b534e',False)
        cottage(-.103,.396,-.08,.356,.224,.179,'967e5c','67483f',False)
    else:
        cottage(.104,-.366,-.11,.938,.414,.272,'826144','604839',False)
        cottage(-.546,-.014,pi*.5,.606,.359,.3,'b39978','434749',True)
        cottage(.563,.244,pi*.5+.086,.471,.308,.191,'93684a','594e43',False)
    for u,v in (((-.618,.221),(-.456,.452)) if side else ((-.162,.282),(.111,.363))):
        xx=x+u*cos(yaw)+v*sin(yaw)
        zz=z-u*sin(yaw)+v*cos(yaw)
        y=ground.y(xx,zz)
        m.cyl(xx,y-.052,zz,.104,.204,'99804e',PLAIN,7,.126)
        m.cyl(xx,y+.142,zz,.138,.155,'b29a65',PLAIN,7,.032)
    for u,v in ((.72,.797),(.832,.739),(.852,.926)):
        xx,zz=_point(quad,u,v)
        p.put('elm%d'%rng.randrange(4),xx,ground.y(xx,zz)-.027,zz,rng.uniform(0,pi),rng.uniform(.087,.167))


def _orchard(ground,q,seed):
    """Dwarf apple rows at the kitchen gardens, leaving a cart lane on one side."""
    m=ground.m
    rng=random.Random(seed)
    a,b,c,d=q
    count=max(2,round(.5*(dist(a,b)+dist(c,d))/.53))
    rows=max(2,round(.5*(dist(a,d)+dist(b,c))/.581))
    for j in range(count):
        dark=.767 if j%2 else .947
        bed=_crop_margin(q,(j+.052)/count,(j+.959)/count,0,1)
        ground.fill([(*v,.012,dark) for v in bed],'747346',GRASS)
        for k in range(rows):
            if rng.random()<.094:continue
            u=(j+rng.uniform(.397,.603))/count
            v=(k+rng.uniform(.391,.602))/rows
            x,z=_point(q,u,v)
            y=ground.y(x,z)
            r=rng.uniform(.127,.208)
            m.box(x,y+.079,z,.042,.241,.043,'5a4632',TIMBER,bottom=False)
            a=rng.random()*pi
            col=tint(rng.choice(('52603c','5e6539','435839')),rng.uniform(.891,1.162))
            pts=[]
            for i in range(6):
                t=a+TAU*i/6
                scale0=r*rng.uniform(.892,1.18)
                pts.append((x+cos(t)*scale0,y+r*rng.uniform(.911,1.432),z+sin(t)*scale0))
            tip=(x+.028,y+r*2.299,z-.017)
            for i in range(6):
                n=(pts[i][0]-x,.103,pts[i][2]-z)
                m.face([pts[i-1],pts[i],tip],col,GRASS,n,(.768,.874,1.266))
                m.face([pts[i-1],pts[i],(x,y+r*.513,z)],col,GRASS,(n[0],-.089,n[2]),(.764,.851,.272))


def _droves(h,ground,avoid,post):
    """Footpaths linking individual gateways along the unploughed headlands."""
    routes=(
        ((-46.334,2.284),(-45.004,1.962),(-42.644,1.226),(-42.799,-1.732),
         (-43.124,-4.255),(-42.649,-6.911),(-40.314,-6.731),(-38.281,-6.361)),
        ((-45.921,-7.286),(-43.095,-6.945),(-42.277,-7.394),(-41.482,-10.205)),
        ((-37.192,-5.931),(-36.727,-3.723),(-36.436,-1.379),(-36.932,.509)),
        ((-32.121,1.365),(-30.317,1.433),(-27.914,1.627),(-26.557,1.378),(-25.029,1.583)),
        ((-33.612,10.105),(-33.553,11.643),(-32.095,11.787),(-30.172,11.813),
         (-27.535,11.896),(-25.326,11.878),(-23.683,11.183),(-22.522,10.083),(-21.424,9.704)),
        ((-38.408,14.041),(-38.977,16.377),(-39.887,19.507),(-40.375,21.463),
         (-38.737,21.969),(-36.017,22.157),(-32.562,22.677),(-29.803,22.744)),
        ((-48.341,19.273),(-46.491,19.946),(-44.488,20.701),(-42.118,21.288),(-40.375,21.463)),
        ((-29.317,22.581),(-29.492,20.416),(-29.378,17.295),(-29.488,15.281),(-28.505,14.882)),
        ((3.599,10.919),(5.866,10.829),(8.412,10.791),(10.739,10.342),
         (11.662,11.308),(13.541,10.818),(16.863,9.983),(18.971,9.564)),
        ((11.662,11.308),(11.544,13.469),(11.832,15.988),(11.819,18.322),
         (10.958,18.662),(8.047,19.032),(5.617,19.512),(2.125,19.952)),
        ((12.213,18.434),(15.093,17.943),(17.528,17.556),(19.016,17.331)),
        ((25.327,-35.087),(27.919,-35.566),(30.071,-36.052),(31.003,-35.672)),
    )
    for points in routes:
        for a,b in zip(points,points[1:]):
            dx,dz=b[0]-a[0],b[1]-a[1]
            norm=.116/hypot(dx,dz)
            q=((a[0]+dz*norm,a[1]-dx*norm),(b[0]+dz*norm,b[1]-dx*norm),
               (b[0]-dz*norm,b[1]+dx*norm),(a[0]-dz*norm,a[1]+dx*norm))
            if _allowed(h,ground,post,q,.992):_lane(ground,avoid,a,b,.147)


def _allowed(h,ground,post,quad,edge=1.188):
    """Check sampled edges and interior, not just the parcel's centroid."""
    a,b,c,d=quad
    def good(x,z):
        if min((x-u)**2+(z-v)**2 for u,v in h.towns.values())<6.318**2:return False
        if h.rails.dist(x,z)<edge or h.hydro.dist(x,z)<1.366 or post.dist(x,z)<.719:return False
        return .182<ground.y(x,z)<2.564
    if not good(*_point(quad,.5,.5)):return False
    for p,q in zip(quad,quad[1:]+quad[:1]):
        n=ceil(dist(p,q)/.514)
        for j in range(n):
            if not good(*_lerp(p,q,j/n)):return False
    heights=[ground.y(*_point(quad,u*.5,v*.5)) for u in range(3) for v in range(3)]
    return max(heights)-min(heights)<1.449


def _post(h):
    # Same interpolated route as the atlas. Reproduce the short spline here to
    # avoid importing atlas while launching an independent regional rebuild.
    points=[h.towns['A'],(-12,15),(-10,4),(-5,0),(-3,-7),h.towns['D']]
    series=points[:1]+points+points[-1:]
    path=[]
    for a,b,c,d in zip(series,series[1:],series[2:],series[3:]):
        n=1+int(dist(b,c)/.32)
        for i in range(n):
            t=i/n
            path.append(tuple(b[j]+.5*t*((c[j]-a[j])+t*(2*a[j]-5*b[j]+4*c[j]-d[j]
                         +t*(-a[j]+3*b[j]-3*c[j]+d[j]))) for j in (0,1)))
    return Profile([path+points[-1:]],1.67)


def dress(p,h):
    """Add agricultural lowlands to Place('W') and return a tree exclusion test."""
    ground=_Ground(p.m,h)
    avoid=_Footprint()
    post=_post(h)
    for k,(district,holding,counts) in enumerate(_HOLDINGS):
        rng=random.Random(70514+37*k)
        cottage=k in (0,2,4,6,7,9,10,12,14)
        last=-1
        for q,i,j in _divisions(holding,counts,rng):
            edge=1.657 if district=='E' else 1.179
            if not _allowed(h,ground,post,q,edge):continue
            a,b,c,d=q
            size=min(dist(a,b),dist(b,c),dist(c,d),dist(d,a))
            if size<.803:continue
            lane=(i==1 and k%3!=2)
            gate=j==0 and k%2==0
            avoid.add(q)
            inner=_parcel(q,.127 if lane or gate else .089)
            crop=rng.choice((0,0,1,1,2,2,3,4,4,5,6,6) if district=='B' else (0,1,3,4,4,5,5,6))
            if last==crop:crop=(crop+3)%len(_ROTATION)
            if cottage and size>2.012 and (i>0 or j>0):
                a0,b0,c0,d0=inner
                hs=[ground.y(*pt) for pt in (a0,b0,c0,d0)]
                if max(hs)-min(hs)<.499:
                    cottage=False
                    crop=-1
            if crop==-1:
                _farmstead(p,ground,inner,rng)
            elif (k,i,j) in ((0,1,2),(1,2,1),(4,2,1),(7,2,0),(10,2,1),(12,2,1),(13,0,1)):
                _orchard(ground,inner,k*109+i*7+j)
            else:
                shift=1 if rng.random()<.453 else 0
                _plough(ground,inner[shift:]+inner[:shift],crop,rng)
            last=crop
            if lane:_lane(ground,avoid,a,d,.197)
            elif rng.random()<.727:_hedgerow(p,ground,a,d,rng,k%4==2)
            if gate:_lane(ground,avoid,a,b,.168)
            elif rng.random()<.574:_hedgerow(p,ground,a,b,rng,k%3==0)
            if i==len(counts)-1 and rng.random()<.547:_hedgerow(p,ground,b,c,rng)
    _droves(h,ground,avoid,post)
    return avoid
