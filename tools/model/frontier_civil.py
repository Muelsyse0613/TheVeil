"""Stone courses, scarps, paths and installations built on survey contours."""
from frontier_yard import *

def cliff(m,x,y,z,w,h,d,seed,c='908778',dip=.28,angle=.0,courses=4,blocky=.5):
    """Fractured sandstone or granite buttress. Tilt is a bedding direction
    common to the valley. Each wedge has independent fractures at the top."""
    rng=random.Random(seed)
    r=rng.uniform
    n=11
    verts=[]
    for i in range(n):
        a=(i+r(-.194,.194))*TAU/n
        u,v=cos(a),sin(a)
        radius=r(.79,1.079)/max(abs(u),abs(v))**blocky
        verts.append((u*radius*.5,v*radius*.5,r(-.08,.09),r(-.033,.033)))
    rings=[]
    for j in range(courses+1):
        t=j/courses
        steps=[(0.,1.)] if j in (0,courses) else [(-.026,1.04),(.0,.924),(.022,1.026)]
        for e,k in steps:
            rad=(1.-.118*t-.143*t**7)*k*r(.92,1.06)
            tx,tz=.091*t,-.16*t
            ring=[]
            for u,v,sh,off in verts:
                dx=w*(u*rad+tx+r(-.032,.032))
                dz=d*(v*rad+tz+r(-.024,.034))
                dy=h*(t+off*t+sh*t**6+e)+dip*dx+.069*dz
                ring.append((dx,dy,dz))
            rings.append(ring)
    rings.insert(0,[(u*.89,v-max(3.21,h*1.45),a*.89) for u,v,a in rings[0]])
    with m.at(x,y,z,angle):
        for j,(low,high) in enumerate(zip(rings,rings[1:])):
            layer=.73 if j%3==2 else r(.84,1.19)
            if j==0:layer*=.83
            for i in range(n):
                a,b,c1,d1=low[i-1],low[i],high[i],high[i-1]
                col=tint(c,r(.87,1.11)*layer)
                dr=unit((a[0]+b[0],0,a[2]+b[2]))
                m.face([a,b,c1],col,ROCK,dr,(.886,.86,1.0))
                m.face([a,c1,d1],col,ROCK,dr,(.886,1.,1.0))
        for i in range(n):
            m.face([rings[-1][i-1],rings[-1][i],(.076*w,h,-.146*d)],tint(c,r(.84,1.13)),ROCK,Y)

def chipped_wall(m,a,b,h=.58,w=.38,c='8c7b67',seed=46,depth=.39):
    rng=random.Random(seed)
    length=hypot(b[0]-a[0],b[2]-a[2])
    angle=-atan2(b[2]-a[2],b[0]-a[0])
    count=max(1,round(length/1.43))
    for j in range(count):
        p=mix(a,b,(j+.5)/count)
        size=length/count
        with m.at(*p,angle):
            m.box(0,(h-depth)*.5,0,size+.01,h+depth,w,tint(c,rng.uniform(.84,1.14)),STONE,bottom=False)
            for i in range(3):
                hh=rng.uniform(.084,.159)
                m.box((i-1)*size/3,h+hh*.5,0,size*.33,hh,w+.064,tint(c,rng.uniform(.93,1.29)),STONE)
    for pt in (a,b):
        with m.at(*pt,angle):
            m.box(0,(h-depth+.124)*.5,0,w+.188,h+depth+.138,w+.162,ASH,STONE,bottom=False)
            m.box(0,h+.206,0,w+.256,.131,w+.233,SAND,PLASTER)

def terrace(m,w,d,h,c='8c7664'):
    m.box(0,-h/2,0,w,h,d,c,STONE,bottom=False)
    m.box(0,-.089,0,w+.176,.184,d+.161,tint(c,1.23),TARMAC)
    for s in (-1,1):
        for r in (0,pi/2):
            length,extent=(w,d) if r==0 else (d,w)
            with m.at(rot=r):
                m.box(0,-.225,s*extent*.5,length+.13,.153,.114,'a39780',STONE)
                n=round(length/2.973)
                for j in range(n):
                    x=length*((j+.5)/n-.5)
                    m.box(x,-h*.5,s*(extent*.5+.11),.457,h-.23,.291,tint(c,.826),STONE,bottom=False)
                    m.box(x,-.319,s*(extent*.5+.098),.569,.158,.38,SAND,STONE)

def vault(m,r,rise,z0,z1,h,wall='7b695a',trim='b19c7e',width=.33,n=23):
    """Clear arch opening up to h. Surface deck and pier stubs are separate."""
    def q(t,z,dr=0):
        a=t*pi/n
        return cos(a)*(r+dr),sin(a)*(rise+dr),z
    for j in range(n):
        a=(j+.5)*pi/n
        m.face([q(j,z0),q(j+1,z0),q(j+1,z1),q(j,z1)],tint(wall,.59),STONE,(-cos(a),-sin(a),0))
        for z,s in ((z0,-1),(z1,1)):
            front=(0,0,s)
            p,b=q(j,z),q(j+1,z)
            m.face([p,b,(b[0],h,z),(p[0],h,z)],wall,STONE,front)
            # Voussoirs protrude individually and have an underside.
            key=j==n//2
            dr=width*(1.39 if key else 1.)
            face=z+s*(.184 if key else .114)
            u,v=q(j+.019,face,-.042),q(j+.981,face,-.042)
            w,x=q(j+.981,face,dr),q(j+.019,face,dr)
            col=tint(trim,1.+.14*cos(j*2.4))
            m.face([u,v,w,x],col,STONE,front)
            m.face([u,v,b,p],tint(col,.71),STONE,(-cos(a),-sin(a),0))
            m.face([w,x,q(j,z,dr),q(j+1,z,dr)],col,STONE,(cos(a),sin(a),0))

def steps(m,a,b,w=1.34,rise=.119,low=.29,c='948673',railings=True):
    """Cut stairs with both rails following the pitch, including landings."""
    n=max(1,round(abs(b[1]-a[1])/rise))
    n=max(n,round(hypot(b[0]-a[0],b[2]-a[2])/.361))
    direction=unit((b[0]-a[0],0,b[2]-a[2]))
    norm=unit(cross(direction,Y))
    run=hypot(b[0]-a[0],b[2]-a[2])/n
    for i in range(n):
        p=mix(a,b,(i+.5)/n)
        m.prism(add(p,(0,-low*.5,0)),scale(norm,w*.5),(0,low*.5,0),scale(direction,run*.51),tint(c,.94+(i%3)*.049),STONE,bottom=False)
    if railings:
        for j in (-1,1):
            off=scale(norm,j*(w*.5-.074))
            handrail(m,add(a,off),add(b,off),.59,.96)

def telegraph(p,points,h=3.59,drop=.286,group='',damage=-1):
    """Single crossarm and twin braided wires. Heads follow the road tangent."""
    m=p.bg if not group else p.mesh(group)
    pairs=[]
    for j,(x,z) in enumerate(points):
        y=p.sample(x,z)
        p.clear(x,z,.42,.42)
        a=points[max(0,j-1)];b=points[min(len(points)-1,j+1)]
        dx,dz=b[0]-a[0],b[1]-a[1]
        yaw=atan2(dx,dz)
        h0=h*(.54 if j==damage else 1.)
        with m.at(x,y,z,yaw):
            m.cyl(0,-.26,0,.106,h0+.32,FIR,BARK,7,.069)
            for level in (.127,.629,h0-.341):
                m.cyl(0,level,0,.106 if level<1. else .084,.063,'323734',IRONWORK,8)
            m.box(0,h0-.221,0,1.146,.089,.092,'614d32',TIMBER)
            for s in (-1,1):
                m.beam((0,h0-.584,.052),(s*.422,h0-.229,.049),.042,STEEL,IRONWORK)
                m.cyl(s*.458,h0-.183,0,.027,.168,COKE,IRONWORK,5)
                m.cyl(s*.458,h0-.137,0,.048,.111,'72948e',ENAMEL,7)
                m.cyl(s*.458,h0-.099,0,.069,.029,'97b9b0',ENAMEL,7)
            current=[(x+s*.458*cos(yaw),y+h0-.074,z-s*.458*sin(yaw)) for s in (-1,1)]
        if pairs:
            for i,(a,b) in enumerate(zip(pairs,current)):
                if damage not in (j,j-1):
                    dock._cable(m,a,b,drop,.012,INK,7)
                else:
                    tip=add(a if j==damage else b,(-.187+i*.421,-2.461-i*.54,.53))
                    dock._cable(m,a if j==damage else b,tip,.25,.014,CORD,7)
        pairs=current

def rail_edge(p,points,timber=True,group='',height=.67):
    m=p.bg if not group else p.mesh(group)
    prev=None
    for x,z in points:
        y=p.sample(x,z)
        pt=(x,y,z)
        if prev:
            handrail(m,prev,pt,height,1.24,FIR if timber else FERRO,timber,skip=1)
        else:
            m.box(x,y+height*.45,z,.079,height+.151,.079,FIR if timber else FERRO,TIMBER if timber else IRONWORK)
        prev=pt

def strewn(m,x,y,z,seed,rad=2.1,n=13,c='6b6859'):
    rng=random.Random(seed)
    for j in range(n):
        u=x+rng.uniform(-rad,rad)
        v=z+rng.uniform(-rad,rad)
        with m.at(u,y,v,rng.uniform(-pi,pi)):
            r=rng.uniform(.12,.347)
            m.prism((0,.006,0),(r*.7,.052*r,0),(.037*r,r*.47,0),(0,.19*r,r*.46),tint(c,rng.uniform(.76,1.27)),STONE,bottom=False)

def bank(p,src,count=580,c=ASH,radius=44,sedges=.31):
    """Set cobbles and reeds on the actual waterline."""
    rng=p.seed
    for i in range(count):
        t=rng.uniform(-radius,radius)
        x,z=src(t)
        sign=rng.choice([-1,1])
        offset=rng.uniform(-.803,1.735)*sign
        x+=offset
        z+=rng.uniform(-.38,.38)
        y=p.sample(x,z)
        if y<p.water-.401 or y>p.water+.497:continue
        if p.cleared(x,z,.13):continue
        if rng.random()<sedges:
            s=rng.uniform(.636,1.414)
            for j in range(rng.randint(2,5)):
                u=x+rng.uniform(-.247,.247)
                v=z+rng.uniform(-.185,.185)
                b=p.sample(u,v)
                if b>=p.water-.116:
                    p.put('valley_reeds',u,b-.033,v,rng.random()*TAU,s*rng.uniform(.753,1.193))
        else:
            size=rng.uniform(.051,.417)
            p.put('crag%d'%rng.randrange(4),x,y-.33*size,z,rng.random()*TAU,size)


def trestle(m,a,b,w=1.406,interval=1.731,deck='896643',depth=2.847,
            guard=3,foundation=True,bolts=True):
    """Sloping timber deck, coordinates measured at the tops of boards.

    Two guard bits choose the left and right sides relative to the span. End
    caps and stringers follow the incline while each pile remains vertical.
    """
    d=sub(b,a)
    length=hypot(d[0],d[2])
    s=unit((d[0],0,d[2]))
    t=unit(cross(s,Y))
    n=max(1,round(length/.208))
    def pos(u,v=0,h=0):
        return add(add(a,scale(d,u)),add(scale(t,v),scale(Y,h)))
    for sign in (-1,1):
        off=(w*.5-.173)*sign
        m.beam(pos(0,off,-.167),pos(1,off,-.167),.171,'543f2d',TIMBER,.146)
    for i in range(n):
        u=(i+.5)/n
        center=pos(u,0,-.042)
        m.prism(center,scale(d,.483/n),(0,.039,0),scale(t,.5*w+.013*cos(i*7.58)),
                tint(deck,1+.127*sin(i*1.631)+.024*sin(i*5.218)),TIMBER)
        if bolts and i%2==1:
            for sign in (-1,1):m.cyl(*pos(u,(w*.5-.16)*sign,-.017),.021,.033,FERRO,IRONWORK,5)
    if foundation:
        k=max(1,round(length/interval))
        for i in range(k+1):
            u=.055+.89*i/k
            m.beam(pos(u,-.5*w-.063,-.26),pos(u,.5*w+.063,-.26),.143,FIR,TIMBER)
            for sign in (-1,1):
                off=(w*.5-.126)*sign
                m.cyl(*pos(u,off,-depth),.122,depth-.286,'5d412f',TIMBER,8,.104)
                m.cyl(*pos(u,off,-.577),.129,.094,'4e463c',IRONWORK,8)
                if i<k:
                    m.beam(pos(u,off,-.475),pos(.055+.89*(i+1)/k,off,min(-.602,-depth*.64)),.089,FIR,TIMBER,.147)
    for j,side in enumerate((-1,1)):
        if guard & (1<<j):
            offset=side*(w*.5-.108)
            handrail(m,pos(0,offset),pos(1,offset),.603,.974,FIR,True)

def sounding(m,x,y,z,h=2.317,rot=0):
    """Enamelled gauge backboard. The base is set below the local water line."""
    with m.at(x,y,z,rot):
        m.box(0,h*.5,0,.244,h,.141,'4c4331',TIMBER)
        m.box(0,h*.5,.087,.206,h-.087,.057,LIME,ENAMEL)
        for i in range(1,int((h-.04)/.063)):
            side=1 if i//5%2 else -1
            w=.202 if i%5==0 else .091 if i%2 else .04
            panel(m,(.099-w*.5)*side,i*.063,.117,w,.037,'733323' if i%5==0 else INK,PAINTED)
        m.box(0,h,.043,.296,.093,.259,SAND,STONE)

def crossbeacon(m,x,y,z,length=1.26,height=3.556,col=FERRO,lit=False,rotation=0.):
    """Oil mast with hoisting gear, fixed signal and spoked lower sheave."""
    with m.at(x,y,z,rotation):
        m.cyl(0,0,0,.099,height,col,IRONWORK,9,.049)
        m.cyl(0,0,0,.166,.351,FIR,TIMBER,9,.139)
        m.cyl(0,.326,0,.179,.106,FERRO,IRONWORK,9)
        m.box(.115,height-.623,0,length+.47,.105,.124,col,IRONWORK)
        m.beam((0,height-1.34,0),(length*.503,height-.628,0),.049,col,IRONWORK)
        dock._wheel(m,0,.727,.125,.164,0,GILT,6)
        m.cyl(0,.775,.147,.013,height-1.278,CORD,IRONWORK,5)
        m.cyl(length*.416,height-1.013,0,.026,.371,IRON,IRONWORK,6)
        with m.at(length*.416,height-1.509,0):
            for v in (.0,.384):
                m.cyl(0,v,0,.2,.063,IRON,IRONWORK,9)
            m.cyl(0,.067,0,.157,.316,'fac56c' if lit else '974431',LAMP if lit else ENAMEL,10)
            m.cyl(0,.441,0,.219,.139,col,METAL,9,.051)
            for j in range(6):
                m.cyl(.162*cos(j*pi/3),.049,.162*sin(j*pi/3),.02,.362,col,IRONWORK,5)
        m.cyl(0,height-.109,0,.07,.091,GILT,BRASSWORK,8)
        m.cyl(0,height-.03,0,.092,.119,GILT,BRASSWORK,8,.04)
