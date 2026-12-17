"""Continental relief, borders, old post road, railway alignments."""
from places import *
from math import floor
TOWNS={'A':(-2,25),'B':(-40,7),'C':(39,12),'D':(3,-11),'E':(18,-34)}
RAILS={
 'ab':[(-40,7),(-34,13),(-21,13),(-15,17),(-12,23),(-2,25)],
 'ac':[(39,12),(32,8),(25,11),(22,19),(11,20),(3,24),(-2,25)],
 'ad':[(-2,25),(-4,17),(1,9),(0,1),(4,-4),(3,-11)],
 'de':[(3,-11),(3,-16),(10,-21),(13,-28),(18,-34)]}
BORDERS=[
 [(-108,-25),(-73,-21),(-63,-13),(-50,-11),(-39,-14),(-32,-8),(-21,-9),(-16,-1)],
 [(-16,-1),(-19,5),(-24,9),(-23,17),(-26,24),(-35,28),(-37,44),(-39,94)],
 [(-16,-1),(-9,-2),(-3,2),(4,2),(13,5),(16,2)],
 [(16,2),(23,-3),(30,-5),(33,-11),(45,-11),(52,-14),(65,-12),(108,-21)],
 [(16,2),(18,12),(15,18),(19,26),(16,33),(17,48),(18,94)],
 [(-73,-92),(-55,-66),(-48,-47),(-38,-37),(-26,-36),(-18,-29),(-10,-27),(-5,-21),(6,-24),(12,-19),(26,-19),(33,-11)]]
RIVERS=[[(-80,-6),(-60,1),(-47,4),(-34,6),(-24,3),(-12,8),(-6,17),(-7,25),(-4.9,29.6),(-4.6,32.8),(-5.4,36.6)],
        [(-7,-74),(-9,-41),(-3,-25),(-8,-16),(-5,-8),(0,-7),(13,-7),(21,-2),(32,-4),(46,1),(60,-4),(72,-1)],
        [(71,9),(55,13),(43,18),(27,21),(19,27),(12,30),(8,44)]]
def spline(points,d=.8):
    r=[]
    seq=points[:1]+points+points[-1:]
    for a,b,c,e in zip(seq,seq[1:],seq[2:],seq[3:]):
        n=1+int(hypot(c[0]-b[0],c[1]-b[1])/d)
        for j in range(n):
            t=j/n
            r.append(tuple(b[l]+.5*t*((c[l]-a[l])+t*(2*a[l]-5*b[l]+4*c[l]-e[l]+t*(-a[l]+3*b[l]-3*c[l]+e[l]))) for l in range(2)))
    return r+[points[-1]]
from relief import Relief,noise,shore,Profile
import survey_towns, survey_land, survey_lines, post_road

def river(m,path,index):
    last=None
    dist=0.
    for j,(x,z) in enumerate(path):
        a=path[max(0,j-1)]; b=path[min(j+1,len(path)-1)]
        dx=b[0]-a[0];dz=b[1]-a[1]
        l=max(.0001,hypot(dx,dz))
        depth=shore(x,z)
        width=.357+.148*j/len(path)+.039*sin(x*.88+z*.42)+.046*noise(x*1.4,z*.8)+.405*(1-ramp(depth,-.6,3.5))
        y=-.094+.311*ramp(depth,-.32,2.13)
        if j:dist+=hypot(x-path[j-1][0],z-path[j-1][1])
        section=[(x+dz/l*s*width,y,z-dx/l*s*width) for s in [-1,1]]
        if last is not None and depth>-1.22:
            m.face([last[0],last[1],section[1],section[0]],'385b60',31,Y)
            for t,coord in enumerate([prev,0.,prev,1.,dist,1.,dist,0.]):
                m.uv[-8+t]=coord
        prev=dist;last=section

def ground(h,x,z):
    # Use exact piecewise planar heights, including at the foot of a steep escarpment.
    i=x/.46+223;j=z/.46+190
    a=int(i);b=int(j);u=i-a;v=j-b
    r,s=h.grid[b:b+2]; y1,y2=r[a:a+2];y3,y4=s[a:a+2]
    if (a+b)%2:
        return y1+(y3-y1)*v+(y4-y3)*u if v>u else y1+(y4-y2)*v+(y2-y1)*u
    if u+v<1:return y1+(y2-y1)*u+(y3-y1)*v
    return y4+(y3-y4)*(1-u)+(y2-y4)*(1-v)

def conifer(index):
    from botany import card
    # A small foliated silhouette for distant woodland. Branches have individually
    # varied widths; several generations of needles contribute independent whorls.
    rng=random.Random(796+index)
    m=Mesh("firwood%d"%index)
    col=['334739','435638','3d523c','5b6337','3d574c','59623a'][index]
    broad=index>3
    for j in range(4):
        t=j/4
        w=(.269 if broad else .205)*(1.-t**(2.63 if broad else 1.37))
        y=.137+.685*t
        for i in range(4):
            a=i*1.571+j*2.14+rng.uniform(-.32,.32)
            tip=add((0,y,0),(cos(a)*w,.023+rng.uniform(-.023,.048),sin(a)*w))
            card(m,(0,y+.085,0),tip,(-sin(a),.039,cos(a)),w*1.731,tint(col,(.52+t*.94)*rng.uniform(.78,1.26)),1 if broad else 0,.05,.71)
    for i in range(3):
        a=i*2.09
        card(m,(0,.627,0),(.02*cos(a),.861,.02*sin(a)),(-sin(a),0,cos(a)),.173,tint(col,1.32),1 if broad else 0,.035,.67)
    return m

def forests(p,h,occupied,post):
    p.meshes.extend(conifer(i) for i in range(6))
    rng=random.Random(57163)
    n=0
    for j in range(223992):
        x=rng.uniform(-80,68);z=rng.uniform(-72,51)
        f=noise(x*.102,z*.122)+.54*noise(x*.265,z*.313)+.265*noise(x*.752,z*.639)
        if f<-.13:continue
        y=ground(h,x,z)
        if y<.339 or y>5.4:continue
        if f<rng.random()*1.29+.087-.52*ramp(y,1.,2.32)+.73*ramp(y,3.01,5.51):continue
        if min((x-a)**2+(z-b)**2 for a,b in TOWNS.values())<26.3:continue
        if h.rails.dist(x,z)<1.06 or h.hydro.dist(x,z)<.61 or occupied(x,z) or post.dist(x,z)<.364:continue
        if abs(ground(h,x+.25,z+.23)-y)>.38:continue
        size=rng.uniform(.604,1.467)*(1.-.40*ramp(y,2.05,5.13))
        i=rng.randrange(4) if y>2.1 or f>.65 or rng.random()>.35 else rng.randrange(4,6)
        p.put('firwood%d'%i,x,y-.098,z,rng.random()*pi,size)
        n+=1
    print('trees',n)

def atlas():
    p=Place('W');m=p.m
    p.water=-.045
    paths={k:spline(path,.283) for k,path in RAILS.items()}
    rivers=[spline(path,.276) for path in RIVERS]
    frontier=spline(BORDERS[-1]+BORDERS[3][4:],.29)
    h=Relief(TOWNS,rivers,list(paths.values()),frontier)
    h.surface(m)
    for i,path in enumerate(rivers):river(m,path,i)
    route=spline([TOWNS['A'],(-12,15),(-10,4),(-5,0),(-3,-7),TOWNS['D']],.152)
    post_road.dress(p,h,route)
    occupied=survey_land.dress(p,h)
    survey_lines.railway(p,h,paths)
    survey_towns.dress(p,h)
    forests(p,h,occupied,Profile([route],1.12))
    p.save()

if __name__=='__main__':atlas()
