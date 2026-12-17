"""The continental permanent way, surveyed in the same space as the relief.

A distance along a route is the common reference for the rail heads, engine
path, ties, civil engineering and telegraph. The short river crossings are
level, straight chords, with the railway easing into them on either bank.
"""
from bisect import bisect_right
import random
from forge import *
from places import ramp, sat

# A .4-scale engine runs on tread centres +/- .196. The map's convoy adds
# .211 to the published datum. Keep the metal surface and wheel contact equal.
VEHICLE=.4
GAUGE=.98*VEHICLE
HALF=GAUGE*.5
LIFT=.128
CURVE_OFFSET=.211
SLEEPER=.178
SHOULDER=.395
THROAT=.572

STONE_GREY='766f62'
QUOIN='a89b80'
GRANITE='595954'
OXIDE='754234'
PAINT='894633'
LIP='a66147'
BRONZE='a37b4e'
RIVET='bea27a'
IRON_DARK='343938'
HANDRAIL='484943'
TIMBER_DARK='584330'
TIMBER_FRESH='936943'
WIRE='be8955'

def _length(a,b):
    return hypot(a[0]-b[0],a[1]-b[1])

def _chain(points):
    distances=[0.]
    for a,b in zip(points,points[1:]):
        distances.append(distances[-1]+_length(a,b))
    return distances

def _interval(distances,d):
    i=max(0,min(len(distances)-2,bisect_right(distances,d)-1))
    return i,sat((d-distances[i])/(distances[i+1]-distances[i]))

def _point2(points,distances,d):
    i,q=_interval(distances,d)
    a,b=points[i],points[i+1]
    return a[0]+q*(b[0]-a[0]),a[1]+q*(b[1]-a[1])

def _offset(o,n,r,h=0):
    return o[0]+r*n[0],o[1]+h,o[2]+r*n[2]

def _yaw(forward):
    return atan2(-forward[2],forward[0])

def _subdivide(a,b,pitch):
    n=max(1,round((b-a)/pitch))
    return [a+(b-a)*i/n for i in range(n+1)]

def _stamp(d):
    return round(d,6)

class _Route:
    def __init__(self,key,path,h):
        self.key=key
        self.h=h
        # Skip any duplicate vertices from adjacent splines.
        xy=[]
        for x,z in path:
            if not xy or _length(xy[-1],(x,z))>1.e-5:xy.append((x,z))
        dist=_chain(xy)
        crossing=None
        if key in ('ab','ad'):
            # Select the river centre from the current hydrography so a moved
            # bend in the river cannot leave a pier standing on a hillside.
            middle=min(range(len(xy)),key=lambda i:h.hydro.dist(*xy[i]))
            if h.hydro.dist(*xy[middle])<.72:
                a=dist[max(0,middle-2)]
                b=dist[min(len(dist)-1,middle+2)]
                for _ in range(19):
                    u=(2*a+b)/3
                    v=(2*b+a)/3
                    if h.hydro.dist(*_point2(xy,dist,u))<h.hydro.dist(*_point2(xy,dist,v)):b=v
                    else:a=u
                c=(a+b)*.5
                radius=min(1.634 if key=='ab' else 1.989,c-.39,dist[-1]-c-.39)
                if radius>1.13:crossing=(c-radius,c+radius)
        stations=[d for d in dist if not crossing or min(abs(d-t) for t in crossing)>.081]
        if crossing:
            stations=sorted(stations+list(crossing))
            a,b=crossing
            u=_point2(xy,dist,a)
            v=_point2(xy,dist,b)
        centres=[]
        for d in stations:
            x,z=_point2(xy,dist,d)
            if crossing:
                q=(d-a)/(b-a)
                f=1-ramp(max(0.,a-d,d-b),0.,1.08)
                x+=(u[0]+(v[0]-u[0])*q-x)*f
                z+=(u[1]+(v[1]-u[1])*q-z)*f
            centres.append((x,z))
        # A vertically eased profile bridges small changes in the survey and
        # prevents the ends of the long rigid wheelbase from riding in the bed.
        self.d=_chain(centres)
        self.length=self.d[-1]
        self.span=None
        grade=[h.grade(x,z) for x,z in centres]
        levels=[]
        for i,y in enumerate(grade):
            smooth=sum(grade[max(0,min(len(grade)-1,i+k))]*w
                       for k,w in [(-3,1),(-2,2),(-1,3),(0,4),(1,3),(2,2),(3,1)])/16
            levels.append(max(y-.012,smooth))
        if crossing:
            left=stations.index(crossing[0])
            right=stations.index(crossing[1])
            self.span=(self.d[left],self.d[right])
            crest=max(levels[left:right+1])+.027
            for i in range(left,right+1):levels[i]=crest
        # Build up the approaches rather than following the bottom of the
        # incised channel. A final short kernel rounds the two changes of grade.
        for order,prev in [(range(1,len(levels)),-1),(range(len(levels)-2,-1,-1),1)]:
            for i in order:
                j=i+prev
                levels[i]=max(levels[i],levels[j]-.069*abs(self.d[i]-self.d[j]))
        refined=levels[:]
        for i in range(1,len(levels)-1):
            if self.span and self.span[0]<=self.d[i]<=self.span[1]:continue
            refined[i]=(levels[i-1]+2*levels[i]+levels[i+1])*.25
        self.pts=[(x,y+LIFT,z) for (x,z),y in zip(centres,refined)]
        self.right=[]
        for i,q in enumerate(self.pts):
            if self.span and self.span[0]<=self.d[i]<=self.span[1]:
                tangent=sub(self.pts[right],self.pts[left])
            else:
                tangent=sub(self.pts[min(i+1,len(self.pts)-1)],self.pts[max(0,i-1)])
            self.right.append(unit(cross(tangent,Y)))
        if self.span:
            l,r=self.span
            self.centre=mix(self.pts[left],self.pts[right],.5)
            self.yaw=_yaw(sub(self.pts[right],self.pts[left]))
            self.radius=(r-l)*.5
    def head(self,d):
        i,q=_interval(self.d,d)
        return mix(self.pts[i],self.pts[i+1],q)
    def frame(self,d):
        i,q=_interval(self.d,d)
        right=unit(mix(self.right[i],self.right[i+1],q))
        return mix(self.pts[i],self.pts[i+1],q),right
    def sections(self,a,b):
        return [a]+[d for d in self.d if a+.0001<d<b-.0001]+[b]
    def terrain(self,d,side=0):
        o,n=self.frame(d)
        return self.h.at(o[0]+n[0]*side,o[2]+n[2]*side)
    def dry(self):
        return [(0.,self.span[0]),(self.span[1],self.length)] if self.span else [(0.,self.length)]

def _ribbon(m,p,q,n,t,profile,codes):
    """Stationary cross-sections meet across the whole mitre at each bend."""
    a=[_offset(p,n,d,h) for d,h in profile]
    b=[_offset(q,t,d,h) for d,h in profile]
    for j,(c,k) in enumerate(codes):
        side=profile[j][1]-profile[j+1][1]
        height=profile[j+1][0]-profile[j][0]
        normal=add(scale(n,side),(0,height,0))
        m.face([a[j],b[j],b[j+1],a[j+1]],c,k,normal)

def _formation(m,line,a,b,dead,rng):
    # Suppress sub-centimetre shoulder wedges where a branch is clipped exactly
    # at an existing station. The running rails retain every measured station.
    samples=[a]+[d for d in line.d if a+.045<d<b-.045]+[b]
    first=None
    for d in samples:
        p,n=line.frame(d)
        # Vary the ballast shoulder, retaining a fixed crown and gauge.
        crown=.299+rng.uniform(-.009,.008)
        aa,bb=[SHOULDER+rng.uniform(-.016,.014) for _ in range(2)]
        profile=[]
        for sign,width in [(-1,aa),(1,bb)]:
            toe=_offset(p,n,sign*width)
            y=line.h.at(toe[0],toe[2])
            foot=max(-.208,min(-.146,y-p[1]-.038))
            profile.append([_offset(p,n,sign*(width+.02),foot),
                            _offset(p,n,sign*width,-.115),
                            _offset(p,n,sign*crown,-.074),
                            _offset(p,n,sign*.119,-.072)])
        rim=profile[0]+list(reversed(profile[1]))
        tone=blend('756a5c','676456',rng.random()) if not dead else blend('77715a','706e54',rng.random())
        if first is not None:
            old,old_tone=first
            cross_tones=[.81,.92,1.,.862,.862,1.,.92,.81]
            for j in range(len(rim)-1):
                up=Y if j not in (0,6) else scale(n,1 if j>0 else -1)
                top=[old[j],rim[j],rim[j+1],old[j+1]]
                m.face(top,blend(tone,old_tone,.5),GRAVEL,up,
                       [cross_tones[j],cross_tones[j],cross_tones[j+1],cross_tones[j+1]])
        first=(rim,tone)
    # Whenever the formation rises above a bank, a stone breast wall stands
    # on real ground. Above low embankments only the weathered coping shows.
    for side in [-1,1]:
        samples=_subdivide(a,b,.397)
        last=None
        for d in samples:
            p,n=line.frame(d)
            off=_offset(p,n,side*.39)
            y=line.h.at(off[0],off[2])
            stream=line.h.hydro.dist(off[0],off[2])
            floor=min(y-.093,p[1]-.154)
            fill=p[1]-y
            rank=fill>.158 or (stream<1.951 and fill>.126)
            curb=_offset(p,n,side*.403,-.099)
            base=(off[0]+side*.053*n[0],floor,off[2]+side*.053*n[2])
            low=_offset(p,n,side*.405,-.162)
            if last is not None and (rank or last[-1]):
                c0,b0,l0,k0=last
                normal=scale(n,side)
                m.face([c0,b0,base,curb],STONE_GREY,STONE,normal,[1.,.53,.53,1.])
                m.beam(c0,curb,.078,QUOIN,STONE,.033)
                if fill>.268:m.beam(low,base,.093,GRANITE,STONE,.084)
            last=(curb,base,low,rank)

def _running_rails(m,line,a,b,dead=False):
    samples=line.sections(a,b)
    for side in [-1,1]:
        # Low black web under a brighter steel head. This is continuous
        # geometry so the steel does not open up at the outside of a curve.
        w=HALF*side
        profile=[(w-.026,-.047),(w-.017,-.036),(w-.019,-.003),
                 (w+.019,-.003),(w+.017,-.036),(w+.026,-.047)]
        web='5a4335' if dead else '42403b'
        lip='87654d' if dead else 'a19d8d'
        color=[(web,IRONWORK),(web,IRONWORK),(lip,METAL),(web,IRONWORK),(web,IRONWORK)]
        profile=[(z,y+.003) for z,y in profile]
        p,n=line.frame(samples[0])
        for d in samples[1:]:
            q,t=line.frame(d)
            _ribbon(m,p,q,n,t,profile,color)
            p,n=q,t
        for d,sgn in [(a,-1),(b,1)]:
            q,n=line.frame(d)
            up=scale(cross(Y,n),sgn)
            m.face([_offset(q,n,u,h) for u,h in (profile[0],profile[2],profile[3],profile[-1])],web,METAL,up)

def _sleepers(m,line,a,b,dead,rng,deck=False):
    points=_subdivide(a,b,.162 if deck else SLEEPER)
    for l,r in zip(points,points[1:]):
        d=(l+r)*.5
        p,n=line.frame(d)
        forward=cross(Y,n)
        if dead and not deck:
            if rng.random()<.19:continue
            n=unit(add(n,scale(forward,rng.uniform(-.182,.182))))
        c=tint('665040' if dead else '604632',rng.uniform(.8,1.19))
        dh=-.058-rng.uniform(0,.011) if dead else -.059
        w=.308+rng.uniform(-.009,.009)
        m.prism(add(p,(0,dh,0)),scale(forward,.036),scale(Y,.017),scale(n,w),c,TIMBER,.81,False)
        # Occasional bearing plates, paired on both rails.
        if deck or (not dead and rng.random()<.23):
            for s in [-1,1]:
                m.prism(_offset(p,n,s*HALF,-.042),scale(forward,.032),scale(Y,.004),
                        scale(n,.048),IRON_DARK,IRONWORK,.87,False)


# Civil works are modelled in their own level frames. Both bridge decks accept
# the same ties and rails as the ordinary route; neither contains a duplicate
# set of running rails that could disagree with a changing vehicle scale.
def _marker(m,x,y,z,lit):
    m.cyl(x,y,z,.049,.092,IRON_DARK,IRONWORK,6,.03)
    m.cyl(x,y+.085,z,.045,.094,'edc47b' if lit else '554636',LAMP if lit else METAL,6,.052)
    m.cyl(x,y+.178,z,.063,.049,IRON_DARK,METAL,6,.011)

def _viaduct(m,line):
    r=line.radius
    with m.at(*line.centre,line.yaw):
        # Mortared intrados and the individual sandstone voussoirs of a low
        # elliptical arch. The actual water plane is .215, under the opening.
        radius=r*.616
        def arc(t,outer=0):
            return ((radius+outer)*cos(t),-.698+(.436+outer)*sin(t))
        for i in range(19):
            u=i*pi/19;v=(i+1)*pi/19
            x,y=arc(u);a,b=arc(v)
            m.face([(x,y,-.412),(x,y,.412),(a,b,.412),(a,b,-.412)],'595952',STONE,
                   (-cos((u+v)/2),-sin((u+v)/2),0))
            for s in [-1,1]:
                z=s*.409
                m.face([(x,y,z),(a,b,z),(a,-.089,z),(x,-.089,z)],
                       tint(STONE_GREY,.914+.041*(i%4)),STONE,scale(Z,s))
                w=.14 if i==9 else .116
                pts=[(*arc(t,k),z) for t,k in [(u+.002,0),(v-.002,0),(v-.002,w),(u+.002,w)]]
                cap=[add(pt,(0,0,.036*s)) for pt in pts]
                m.face(cap,tint(QUOIN,.84+.06*(i%5)),PLASTER,scale(Z,s))
                for j in range(4):
                    m.face([pts[j-1],pts[j],cap[j],cap[j-1]],'756a58',STONE,
                           sub(mix(pts[j-1],cap[j],.5),(*arc((u+v)/2,w*.5),z)))
        m.box(0,-.115,0,r*2,.073,.912,'756c59',GRAVEL)
        for s in [-1,1]:
            x=(r+radius)*.5*s
            m.box(x,-.637,0,r-radius,1.068,.834,'756c5e',STONE)
            m.box(x,-.821,0,r-radius+.097,.142,.947,'635f56',STONE)
            m.box(x,-.291,0,r-radius+.067,.084,.961,'968770',STONE)
            # Low parapet and two access refuges. No narrow side projects into
            # the .66-wide locomotive's swept path.
            m.box(0,-.094,.427*s,r*2+.03,.086,.087,QUOIN,STONE)
            m.box(0,.129,.443*s,r*2-.177,.026,.033,HANDRAIL,IRONWORK)
            m.box(0,.052,.443*s,r*2-.177,.019,.021,IRON_DARK,METAL)
            for i in range(11):
                u=(i*.2-1)*(r-.09)
                m.box(u,.039,s*.443,.029,.201,.033,HANDRAIL,IRONWORK)
                if i:
                    m.beam((u-(r-.09)*.2,.125,s*.441),(u,-.037,s*.441),.015,HANDRAIL,METAL)
            for t in [-1,1]:
                xx=s*(r-.136);zz=t*.464
                m.box(xx,-.185,zz,.171,.708,.149,'7c756a',STONE)
                m.box(xx,.154,zz,.201,.067,.186,QUOIN,PLASTER)
                m.box(xx,.207,zz,.152,.049,.155,HANDRAIL,METAL)
                _marker(m,xx,.226,zz,True)
    lo,hi=line.span
    _sleepers(m,line,lo,hi,False,random.Random(281),True)
    _running_rails(m,line,lo,hi)

def _catenary(m,a,b,dip,w,c,k,n=8):
    prev=a
    for i in range(1,n+1):
        t=i/n
        p=add(mix(a,b,t),(0,-4*dip*t*(1-t),0))
        m.beam(prev,p,w,c,k,w*.83)
        prev=p

def _girder(m,p,q,width=.08,depth=.081,old=False):
    direction=unit(sub(q,p))
    v=scale((-direction[1],direction[0],0),depth*.49)
    m.beam(p,q,width*.41,OXIDE,IRONWORK,depth)
    for side in [-1,1]:
        a=add(p,scale(v,side))
        b=add(q,scale(v,side))
        m.beam(a,b,width,OXIDE if old else PAINT,IRONWORK,.017)
        if not old and side>0:
            m.beam(add(a,scale(v,.22)),add(b,scale(v,.22)),width*1.03,LIP,METAL,.008)

def _pin(m,x,y,z,side):
    m.rod((x,y,z),(x,y,z+.016*side),.025,'b37b52',METAL,6)

def _towers(m,r,dead):
    for side in [-1,1]:
        x=side*(r-.12)
        m.box(x,-.714,0,.438,1.004,1.226,'797366',STONE)
        m.box(x,-.238,0,.49,.103,1.247,QUOIN,STONE)
        m.box(x,-.184,0,.367,.051,1.077,GRANITE,METAL)
        for sign in [-1,1]:
            z=.515*sign
            m.box(x,-.325,z,.251,1.067,.237,'8e6046',MASONRY)
            for y,w,h,c in [(-.417,.288,.05,STONE_GREY),(-.126,.275,.061,QUOIN),
                            (.114,.258,.048,'826752'),(.211,.303,.068,QUOIN)]:
                m.box(x,y,z,w,h,w*.92,c,STONE)
            m.box(x,.041,z+.121*sign,.124,.11,.017,IRON_DARK,METAL)
            if dead:
                m.cyl(x,.244,z,.063,.041,IRON_DARK,IRONWORK,8)
            else:
                _marker(m,x,.246,z,True)

def _iron_span(m,a,b,r,dead=False):
    length=b-a
    # A plank shelf under the sleepers, rail bearers and wrought iron knees.
    m.box((a+b)*.5,-.106,0,length,.061,.841,'69503e',TIMBER)
    for s in [-1,1]:
        m.box((a+b)*.5,-.158,s*HALF,length,.081,.137,TIMBER_DARK,TIMBER)
        z=.474*s
        _girder(m,(a,-.086,z),(b,-.086,z),.117,.133,dead)
        m.box((a+b)*.5,-.033,s*.401,length,.053,.061,IRON_DARK,METAL)
        count=max(2,int(round(length/.454)))
        def cap(x):return .16+.617*(1.-(x/r)**2)
        positions=_subdivide(a,b,length/count)
        for i,x in enumerate(positions):
            h=cap(x)
            m.box(x,(h-.094)*.5,z,.033,h+.094,.049,OXIDE if dead else PAINT,IRONWORK)
            m.box(x,h,z,.119,.097,.081,OXIDE,METAL)
            m.box(x,-.046,z,.141,.092,.137,OXIDE,IRONWORK)
            _pin(m,x,h,z+s*.036,s)
            _pin(m,x,-.048,z+s*.066,s)
            if i:
                u=positions[i-1]
                v=cap(u)
                _girder(m,(u,v,z),(x,h,z),.078,.073,dead)
                start,stop=((u,v,z),(x,.021,z)) if x<.001 else ((x,h,z),(u,.021,z))
                m.beam(start,stop,.037,OXIDE,IRONWORK,.042)
                m.beam((stop[0],cap(stop[0]),z-s*.024),(start[0],.001,z-s*.024),.016,
                       IRON_DARK,IRONWORK)
                m.box((x+u)*.5,.112,z,x-u,.017,.027,OXIDE,METAL)
                if s==1:
                    m.box(u,-.184,0,.063,.091,1.136,HANDRAIL,IRONWORK)
                    m.beam((u,-.198,-.416),(x,-.198,.416),.031,IRON_DARK,IRONWORK)

def _fallen(m,x,s,r):
    y=.16+.617*(1.-(x/r)**2)
    for t in [-1,1]:
        z=.474*t
        across=(.27 if t==s else .392)*s
        # Distinct kinks on all four hanging rail ends and fractured chords.
        knee=(x+across*.63,.04,z+.027*t)
        broken=(x+across,-.354+.082*s*t,z+.048*t)
        _girder(m,(x,y,z),knee,.066,.063,True)
        _girder(m,knee,broken,.066,.063,True)
        end=(x+across,-.557-.053*s*t,z+.067*t)
        _girder(m,(x,-.088,z),end,.091,.096,True)
        _catenary(m,(x,y,z),add(end,(.076*s,-.166,.052*t)),.128,.013,IRON_DARK,METAL)
        p=(x,-.023,t*HALF)
        points=[p,(x+across*.313,-.056,t*.207),(x+across*.733,-.168,t*.243),
                (x+across+.096*s,-.399,t*.285)]
        for a,b in zip(points,points[1:]):m.beam(a,b,.041,'80583e',IRONWORK,.049)
    for i in range(3):
        u=(i+.5)/3.
        m.beam((x+.289*s*u,-.092-.272*u,-.416),
               (x+.31*s*u,-.094-.599*u,.411),.066,TIMBER_DARK,TIMBER,.051)

def _iron_bridge(m,line,dead):
    r=line.radius
    lo,hi=line.span
    mid=.5*(lo+hi)
    ranges=[(-r,-r*.382),(r*.459,r)] if dead else [(-r,r)]
    with m.at(*line.centre,line.yaw):
        _towers(m,r,dead)
        for a,b in ranges:_iron_span(m,a,b,r,dead)
        if dead:
            _fallen(m,ranges[0][1],1,r)
            _fallen(m,ranges[1][0],-1,r)
            # A torn centre panel has washed downstream. A single chord is
            # still visible above the river, mostly submerged at one end.
            with m.at(.118,.215-line.centre[1],-.652,.326):
                _girder(m,(-.411,-.134,0),(.428,.093,0),.063,.073,True)
                m.beam((.363,.071,0),(.013,-.18,-.502),.043,OXIDE,METAL)
                m.beam((-.211,-.071,0),(.123,.059,-.442),.053,TIMBER_DARK,TIMBER)
    for a,b in ranges:
        _sleepers(m,line,mid+a,mid+b,dead,random.Random(463),True)
        _running_rails(m,line,mid+a,mid+b,dead)


# The closed route still has an earthwork. Short stretches of wrought iron and
# out-of-line timbers replace the map's former floating dashed symbol.
def _remains(m,line,a,b,rng):
    if b-a<.12:return
    _formation(m,line,a,b,True,rng)
    count=max(1,round((b-a)/2.483))
    points=_subdivide(a,b,(b-a)/count)
    for j,(start,end) in enumerate(zip(points,points[1:])):
        intact=end-start
        begin=start if j==0 else start+min(.381*intact,rng.uniform(.312,.535))
        finish=end if j==count-1 else end-min(.35*intact,rng.uniform(.29,.468))
        if finish-begin>.09:
            _running_rails(m,line,begin,finish,True)
            _sleepers(m,line,begin,finish,True,rng)
        if j:
            # The line is broken here. Fractured timber and ballast mounds
            # break up the formation without adopting a regular painted dash.
            p,z=line.frame(start)
            f=cross(Y,z)
            for i in range(4):
                side=rng.choice((-1,1))
                q=add(_offset(p,z,rng.uniform(.026,.269)*side,-.065),scale(f,rng.uniform(-.267,.253)))
                v=unit(add(f,scale(z,rng.uniform(-1.2,1.2))))
                m.prism(q,scale(v,rng.uniform(.043,.133)),scale(Y,.026),scale(cross(v,Y),.051),
                        rng.choice(['74684e','64644b','787456','565740']),GRASS,bottom=False)
            if j%2:
                m.beam(add(_offset(p,z,-.263,-.069),scale(f,-.176)),
                       add(_offset(p,z,.218,-.053),scale(f,.153)),.067,'54483b',TIMBER,.028)
            if j%3:
                for side in [-1,1]:
                    root,n=line.frame(finish)
                    m.beam(_offset(root,n,side*HALF,-.021),
                           add(_offset(root,n,side*.241,-.045),scale(cross(Y,n),.134)),
                           .033,OXIDE,IRONWORK,.032)

def _barrier(m,line,d):
    q,n=line.frame(d)
    with m.at(*q,_yaw(cross(Y,n))):
        for s in [-1,1]:
            m.beam((-.149,-.082,s*.243),(.049,.314,s*.243),.042,TIMBER_DARK,TIMBER)
            m.beam((.147,-.074,s*.243),(-.027,.314,s*.243),.046,TIMBER_DARK,TIMBER)
        m.box(0,.205,0,.053,.123,.765,'9b4431',PAINTED)
        for s in [-1,0,1]:m.box(0,.206,.247*s,.058,.126,.092,'c4b38e',PAINTED)

def _slide(m,line,d):
    rng=random.Random(438)
    lo=max(0.,d-1.529);hi=min(line.length,d+1.462)
    _barrier(m,line,lo+.154)
    _barrier(m,line,hi-.11)
    for i in range(47):
        u=rng.uniform(-1,1)
        p,n=line.frame(d+u*1.091)
        v=rng.uniform(-.471,.423)
        r=rng.uniform(.053,.214)*(1.41-abs(u)*.56)
        color=tint(rng.choice(['716d61','7c756a','837963','635e52']),rng.uniform(.77,1.13))
        y=-.141+rng.uniform(.073,.242)*(1-u*u)
        q=_offset(p,n,v,y)
        rim=[]
        for j in range(6):
            a=j*TAU/6+rng.uniform(-.23,.23)
            rim.append(add(q,(cos(a)*r,r*rng.uniform(-.09,.35),sin(a)*r*.87)))
        peak=add(q,(rng.uniform(-.6,.6)*r,r*rng.uniform(.69,1.27),rng.uniform(-.34,.42)*r))
        for j in range(6):
            m.face([rim[j-1],rim[j],peak],tint(color,rng.uniform(.81,1.08)),ROCK,Y)
            b0=(rim[j-1][0],p[1]-.19,rim[j-1][2])
            b1=(rim[j][0],p[1]-.19,rim[j][2])
            m.face([rim[j-1],rim[j],b1,b0],tint(color,.67),ROCK,sub(mix(rim[j-1],rim[j],.5),q))
    for i in range(6):
        p,n=line.frame(d-.767+i*.29)
        f=cross(Y,n)
        m.beam(add(_offset(p,n,-.423,-.111),scale(f,-.317)),_offset(p,n,.193,.183),.077,
               OXIDE if i%2 else TIMBER_DARK,IRONWORK if i%2 else TIMBER,.051)
    return lo,hi

def _works(m,line,d,bridge=False):
    p,n=line.frame(d)
    with m.at(*p,_yaw(cross(Y,n))):
        if bridge:
            # A work gang reaches the wreck on independent piled staging.
            for s in [-1,1]:
                for i in range(5):
                    x=(i-2)*.613
                    m.cyl(x,-1.069,s*.703,.044,1.316,TIMBER_DARK,TIMBER,6)
                    if i:m.beam((x-.613,-.022,s*.702),(x,-.703,s*.702),.044,TIMBER_FRESH,TIMBER)
                    m.box(x,-.081,0,.097,.077,1.66,TIMBER_DARK,TIMBER)
                m.box(0,.172,s*.699,2.67,.039,.049,TIMBER_DARK,TIMBER)
                m.box(0,-.019,s*.669,2.813,.051,.263,TIMBER_FRESH,TIMBER)
        # Hand crane, pulley and the block and fall. Its lift hangs over the
        # fault, leaving the remnants of the bridge visible from both banks.
        x=-1.368
        for s in [-1,1]:
            m.box(x,-.031,s*.224,.656,.09,.093,TIMBER_FRESH,TIMBER)
            m.beam((x-.03,-.03,s*.219),(x-.016,1.411,s*.036),.064,TIMBER_DARK,TIMBER)
            m.beam((x-.303,-.023,s*.213),(x,1.208,s*.041),.046,TIMBER_DARK,TIMBER)
            m.beam((x,.01,s*.203),(x+1.107,1.074,s*.022),.053,TIMBER_FRESH,TIMBER)
        _catenary(m,(x,1.378,0),(x+1.064,1.071,0),.017,.018,IRON_DARK,IRONWORK,5)
        m.box(x+1.074,.68,0,.021,.782,.021,IRON_DARK,IRONWORK)
        m.box(x+1.074,.274,0,.094,.083,.071,BRONZE,METAL)
        m.cyl(x,1.371,0,.021,.297,IRON_DARK,IRONWORK,6)
        for side in [Z,scale(Z,-1)]:
            m.face([(x,1.637,0),(x+.163,1.648,-.014),(x+.311,1.602,.008),
                    (x+.168,1.51,-.008),(x,1.503,0)],'b15132',PAINTED,side)
        for j in range(3):
            m.box(x-.22,-.052+.073*j,.341,.647,.073,.114,TIMBER_FRESH,TIMBER)

def _active(m,line):
    rng=random.Random(173+ord(line.key[1]))
    for a,b in line.dry():
        if line.key=='ad' and a==0:a=.147
        _formation(m,line,a,b,False,rng)
        _running_rails(m,line,a,b)
        _sleepers(m,line,a,b,False,rng)
    if line.key=='ab' and line.span:_viaduct(m,line)

def _damaged(m,line):
    rng=random.Random(927+ord(line.key[1]))
    for a,b in line.dry():
        if line.key=='ad' and a==0:a=.233
        if line.key=='de':
            lo,hi=_slide(m,line,line.length*.514)
            _remains(m,line,a,lo,rng)
            _remains(m,line,hi,b,rng)
        else:_remains(m,line,a,b,rng)
    if line.span:
        lo,hi=line.span
        _barrier(m,line,lo-.323)
        _barrier(m,line,hi+.293)


# Telegraph follows its own right of way. There is one continuous run from the
# southern receiving office to the northern one, sharing the relay mast at D.
_OFFICES=((-1.56,22.9),(1.8,-10.2),(17.72,-32.802))

def _pole_route(h,ad,de):
    points=[]
    def add_mast(x,z,height,office=False):
        y=h.at(x,z)
        points.append([(x,y,z),max(y+height,h.grade(x,z)+height-.05),office])
    def flank(line,d,height=1.19):
        p,v=line.frame(d)
        x,y,z=_offset(p,v,-1.188)
        if h.hydro.dist(x,z)<.971:return
        add_mast(x,z,height)
    add_mast(*_OFFICES[0],1.916,True)
    # Enter from the east side of the approach, crossing well over the train.
    stop=ad.span[0]-.226 if ad.span else ad.length-4.78
    ds=_subdivide(4.09,stop,2.428)
    for i,d in enumerate(ds):
        flank(ad,d,1.874 if i==0 else 1.497 if i==len(ds)-1 else 1.213)
    add_mast(*_OFFICES[1],2.176,True)
    ds=_subdivide(4.368,de.length-4.132,2.438)
    for i,d in enumerate(ds):
        flank(de,d,1.993 if i==0 else 1.842 if i==len(ds)-1 else 1.192)
    add_mast(*_OFFICES[2],2.032,True)
    # Account for intervening rock outcrops and rail crossings in both directions.
    for a,b in zip(points,points[1:]):
        length=hypot(a[0][0]-b[0][0],a[0][2]-b[0][2])
        dip=length*.051
        lift=0.
        for j in range(17):
            t=j/16
            x,_,z=mix(a[0],b[0],t)
            y=a[1]*(1-t)+b[1]*t-4*dip*t*(1-t)
            need=h.at(x,z)+.328
            if h.rails.dist(x,z)<.582:
                need=max(need,h.grade(x,z)+LIFT+2.662*VEHICLE+.155)
            lift=max(lift,need-y)
        a[1]+=lift
        b[1]+=lift
    return points

def _telegraph(m,h,ad,de):
    points=_pole_route(h,ad,de)
    last=None
    for i,(p,tip,office) in enumerate(points):
        axis=sub(points[min(len(points)-1,i+1)][0],points[max(0,i-1)][0])
        n=unit(cross(axis,Y))
        anchor=(p[0],tip,p[2])
        high=tip-p[1]
        # Crossarms and pale ceramic spools. Each copper strand is taken from
        # the exact centre of one spool to the matching spool on the next mast.
        with m.at(*p,_yaw(axis)):
            m.cyl(0,-.128,0,.039,high+.163,'533f31',TIMBER,6,.026)
            m.cyl(0,-.033,0,.046,.184,IRON_DARK,IRONWORK,6,.043)
            m.box(0,high-.087,0,.066,.056,.429,TIMBER_DARK,TIMBER)
            for s in [-1,1]:
                m.beam((0,high-.238,0),(0,high-.091,s*.154),.022,HANDRAIL,METAL)
                m.cyl(0,high-.06,s*.146,.027,.082,'bac0a0',PLASTER,6,.019)
                m.cyl(0,high-.022,s*.146,.034,.023,'d8b070',BRASSWORK,6)
            if office:
                m.cyl(0,high+.046,0,.034,.241,IRON_DARK,METAL,6,.026)
                m.box(0,high+.092,0,.079,.061,.528,TIMBER_DARK,TIMBER)
                for s in [-1,1]:m.cyl(0,high+.103,s*.201,.044,.096,'b9bc9e',PLASTER,6,.031)
                m.cyl(0,high+.287,0,.049,.076,'ffc864',BEACON,6)
                m.cyl(0,high+.363,0,.069,.042,IRON_DARK,METAL,7,.007)
                m.box(0,.476,.071,.147,.22,.118,'3a4b42',ENAMEL)
                m.box(0,.597,.072,.186,.039,.17,IRON_DARK,IRONWORK)
            else:
                m.cyl(0,high+.031,0,.041,.042,'e4ad63',BEACON,6)
        pair=(_offset(anchor,n,-.146),_offset(anchor,n,.146))
        if last is not None:
            for j,(a,b) in enumerate(zip(last,pair)):
                length=hypot(a[0]-b[0],a[2]-b[2])
                _catenary(m,a,b,length*.051,.022 if j==0 else .014,
                          WIRE if j else 'df9c59',BRASSWORK if j else BEACON,max(5,round(length/.401)))
        last=pair
    return [(v[0],top,v[2]) for v,top,_ in points]

def railway(p,h,paths):
    """Attach the four surveyed lines, the unrestored states and wire to W.

    Mesh names and curve datums are consumed by district.gd and convoy.gd.
    The main atlas builder retains ownership of the relief and the export.
    """
    lines={key:_Route(key,path,h) for key,path in paths.items()}
    ab,ac,ad,de=(lines[k] for k in ('ab','ac','ad','de'))
    # Shared cross-sections keep the two through routes joined across the
    # station throats, even where their splines end at slightly different angles.
    across=unit(sub(ab.right[-1],ac.right[-1]))
    ab.right[-1]=across
    ac.right[-1]=scale(across,-1)
    ad.right[-1]=de.right[0]=unit(add(ad.right[-1],de.right[0]))
    def mesh(name):
        q=Mesh(name)
        p.meshes.append(q)
        return q
    p.props['poles']=_telegraph(mesh('wire'),h,ad,de)
    for key,line in lines.items():
        p.props[key]=[(x,y-CURVE_OFFSET,z) for x,y,z in line.pts]
        _active(mesh(key),line)
        if key in ('ad','de'):
            _damaged(mesh('ruin'+key),line)
        if key=='ad' and line.span:
            _iron_bridge(mesh('old_ad'),line,True)
            _iron_bridge(mesh('done_ad'),line,False)
            _works(mesh('work_ad'),line,sum(line.span)*.5,True)
        if key=='de':_works(mesh('work_de'),line,line.length*.514)
        p.spot(key,*{'ad':(0,2.14,5),'de':(10.6,2.13,-22.2),
                     'ab':(-23,1.85,13),'ac':(22,1.85,19)}[key])
    p.spot('corps',-10.3,1.67,25.)
