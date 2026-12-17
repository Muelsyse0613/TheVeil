"""The treasurer's purse and a merchant's open sample sack."""
import studio as st
from studio import *


def currency():
    previous=st.collection
    st.collection=c=bpy.data.collections.new("Sovereign tooling")
    root=obj("Die")
    face=material("Guinea", "F6C967","B56B20", .88,.31, 8.,.12)
    lathe(root,[(.966,-.071),(.987,-.067),(1.,-.052),(1.,.05),(.986,.065),(.966,.071),(.91,.071),(.881,.044),(.866,.04)],face,80)
    for radius,height,width,metal in [(.967,.068,.021,P.gold),(.88,.048,.013,P.gold),(.73,.045,.013,P.bronze),(.68,.041,.016,P.gold)]:
        ring(root,(0,0,height),radius,width,metal,n=72,steps=7)
    for i in range(48):
        a=tau*i/48
        ball(root,(.814*cos(a),.814*sin(a),.049),(.039,.039,.028),P.gold,n=8)
    verts=[]
    faces=[]
    for i in range(88):
        theta=tau*i/88
        j=len(verts)
        for z,r,f in [(-.051,.998,-.021),(-.051,1.014,0),(-.051,.998,.021),(.051,.998,-.021),(.051,1.014,0),(.051,.998,.021)]:
            verts.append((r*cos(theta+f),r*sin(theta+f),z))
        faces.extend([(j,j+1,j+4,j+3),(j+1,j+2,j+5,j+4)])
    mesh("Reeded edge",verts,faces,P.gold,root)
    verts=[(0.,0.,.138)]
    faces=[]
    for i in range(32):
        a=tau*i/32
        r=.235 if i%2 else (.61 if not i%4 else .417)
        verts.append((r*cos(a),r*sin(a),.053 if i%2 else .065))
        faces.append((0,1+i,1+(i+1)%32))
    mesh("Polar star",verts,faces,P.gold,root)
    ring(root,(0,0,.127),.126,.021,P.bronze,n=36,steps=8)
    ball(root,(0,0,.125),(.11,.11,.036),P.gold,n=24)
    for i in range(8):
        a=tau*(i+.5)/8
        ball(root,(.555*cos(a),.555*sin(a),.058),(.05,.05,.024),P.gold,n=12)
    st.collection=previous
    return c


def purse():
    red=material("Oxblood calf", "AF3A26","4B0D0F",.01,.43,3.8,.36,"leather")
    fold=material("Dark cordovan", "8E3220","481419",0.,.53,5.,.28,"leather")
    lace=material("Gilt silk", "E7B55F","9A622E",.22,.48,13.,.28)
    root=obj("Port treasury")
    bag=obj("Draw purse",parent=root,pos=(-.34,.17,0),rot=(0,-.035,-.20))
    # Smooth fullness changes into angular creases where the mouth gathers.
    rows=[
        (.08,.07,.012,.00),(.72,.53,.028,.04),(1.05,.76,.135,.089),
        (1.16,.80,.33,.09),(1.14,.78,.65,.064),(1.03,.749,.94,.048),
        (.87,.64,1.22,.058),(.65,.50,1.47,.090),(.46,.37,1.682,.098),
        (.353,.312,1.854,.067),(.343,.286,1.986,.056),(.428,.35,2.13,.094),
        (.56,.462,2.32,.144),(.693,.50,2.51,.181)]
    def body(u,t,offset=0.):
        a=u*tau
        v=t*(len(rows)-1)
        x,y,h,g=spline(rows,v)
        A=a+.16*sin(h*2.35)+.1*cos(5*a+h)
        w=.56*cos(8*A+.1)+.57*sin(11*A+1.3)+.15*sin(19*A-.8)
        shoulder=max(0.,min(1.,(h-1.14)*1.5))
        lf=(max(0.,sin(2.35*h+1.6*a))**5)*.035
        dist=offset+g*(w-.52*max(0.,-.5-w)**2)+.034*sin(a*4+.4)+lf
        s=max(0.,min(1.,(v-10.5)/2.5))
        z=h+.045*sin(3*a+.45)*min(1.,v/3)+.14*s*(.55*sin(3*a+1.5)+.48*sin(6*a)+.46*cos(10*a+.9))
        return V(((x+dist)*cos(a)-.06*h+.017*sin(6*a+5*h),(y+dist*.81)*sin(a)+.04*sin(3*h+1.2),z))
    cloth(bag,"Gathered leather",lambda u,t:body(u,t),210,92,red)
    cloth(bag,"Suede lining",lambda u,t:body(u,t,-.027),180,28,fold,start=.72,reverse=True)
    wire(bag,[body(i/210,1.) for i in range(210)],.022,P.edge,True)
    wire(bag,[body(i/210,.976,.002) for i in range(210)],.008,P.bronze,True)
    for i in range(66):
        wire(bag,[body((i+t)/66,.98,.007) for t in [.04,.27,.54,.74]],.006,P.thread)
    for a in [.565,.90]:
        edge=lambda t:body(a+.013*sin(3*t+1.7),t,.009)
        wire(bag,[edge(i/105) for i in range(6,77)],.014,P.edge)
        for i in range(30):
            wire(bag,[edge(.115+(i+t)*.020)+V((0,-.011,0)) for t in [0.,.31,.62]],.006,P.thread)
    for j in range(3):
        z=1.825+j*.075
        points=[]
        for i in range(180):
            a=tau*i/180
            points.append((-.118+(.44+.012*sin(9*a))*cos(a),.04+(.372+.014*sin(8*a))*sin(a),z+.024*sin(a*2+j*.33)))
        wire(bag,points,.054,P.string,True,n=4)
        for phase in (0.,pi):
            wire(bag,[(p[0]+.044*cos(tau*i/180)*cos(tau*i/5+phase),p[1]+.044*sin(tau*i/180)*cos(tau*i/5+phase),p[2]+.044*sin(tau*i/5+phase)) for i,p in enumerate(points)],.013,lace,True)
    knot=V((.043,-.367,1.89))
    for j in range(4):
        ball(bag,knot+V(((j-1.5)*.054,-.012,.009*sin(j))),(.061,.084,.136),P.string if j!=1 else lace,(.12,.3,.03))
    for sign in [-1,1]:
        u=sign
        path=[knot,(.18*u,-.49,1.99),(.51*u,-.46,2.07),(.66*u,-.425,2.019),(.676*u,-.431,1.90),(.47*u,-.448,1.828),(.23*u,-.439,1.843),knot]
        wire(bag,path,.035,lace,smooth=True,n=3)
        tip=V((u*(.36 if u<0 else .55),-.693 if u<0 else -.576,1.17 if u<0 else 1.355))
        path=[knot,(.13*u,-.473,1.81),(.185*u,-.523,1.66),(.347*u,-.579,1.53),tip]
        wire(bag,path,.04,P.string,smooth=True,n=4)
        wire(bag,[V(p)+V((-.018,-.032,0)) for p in path],.011,lace,smooth=True,n=2)
        down=(V(tip)-V(path[-2])).normalized()
        rod(bag,tip-.067*down,tip+.102*down,.054,P.brass,.045,28,.008)
        rod(bag,tip-.009*down,tip+.024*down,.058,P.bronze)
        ball(bag,tip+.109*down,.042,P.gold)
    coin=currency()
    def stack(x,y,r,count):
        for j in range(count):
            pos=V((x+r*rng.uniform(-.057,.057),y+r*rng.uniform(-.053,.053),r*(.086+j*.172)))
            instanced(root,coin,"Guinea",pos,(0,0,rng.random()*tau),r)
    stack(.97,.038,.488,9)
    stack(1.19,-.699,.492,4)
    stack(.214,-.966,.465,2)
    stack(-.733,-1.051,.44,1)
    stack(.824,-1.39,.407,1)
    instanced(root,coin,"Leaning sovereign",(-.482,-.938,.579),(radians(67),-.24,.16),.563)
    instanced(root,coin,"Leaning sovereign",(.443,-.967,.713),(radians(62),.22,.60),.511)
    return dict(azimuth=12,elevation=21,coverage=.93,exposure=-.44)



def wheat(parent, base, end, size, mat1, mat2, straw, awns=True, lean=.12):
    """Alternating, keeled spikelets around a bent rachis, each with a tapered awn."""
    axis=V(end)-V(base)
    group=obj("Ear of ripe wheat",parent=parent,pos=base,rot=axis.to_track_quat("Z","Y"))
    length=axis.length
    height=size*1.08
    def p(t):
        return V((size*lean*t*t, .021*size*sin(t*4), length-height+height*t))
    stalk=[V((0,0,0)),V((.04,-.042,length*.22)),V((-.008,.015,length*.52)),p(0.)]+[p(t*.25) for t in range(1,5)]
    wire(group,stalk,.024*size,straw,smooth=True,n=3)
    for i in range(10):
        t=i/10
        f=.84+.24*sin(pi*t)-.29*t*t
        for h in range(3):
            a=tau*(h/3.+.157*(i%2))+.13*sin(i*.61)
            direction=V((cos(a),sin(a),0.))
            tangent=V((-sin(a),cos(a),0.))
            root=p(t)
            outer=root+(direction*(.141*f)+Z*.226)*size
            v=outer-root
            b=obj("Spikelet",parent=group,pos=root,rot=v.to_track_quat('Z','Y'))
            profile=[(.013,0.),(.063,.077),(.071,.137),(.057,.195),(.024,.252),(.002,.302)]
            o=lathe(b,profile,mat1 if (h+i)%3 else mat2,12)
            o.scale=(1.06*size*f,.81*size*f,size)
            wire(group,[root+direction*.016*size,root+size*(direction*(.137*f)+Z*.095),outer,outer+direction*.021*size+Z*.046*size],.007*size,mat1,smooth=True,n=1)
            if awns and (i>1 or h==0):
                end_awn=outer+size*((.37+(.15 if i<7 else .0))*Z+direction*(.098+.071*sin(i*3.0+h))+.029*tangent)
                rod(group,outer,end_awn,.008*size,straw,.0011,n=6)
    if awns:
        for sign in (-1,1):
            start=V((0,0,length-height*1.37))
            def blade(u,t):
                return V((sign*(.48*t+.14*t*t),.12*sin(t*pi)+.13*(u-.5)*sin(pi*t),1.16*t-.37*t*t+.03*u))*size+start
            cloth(group,"Flag leaf",blade,4,12,mat2)


def harvest():
    cloth1=material("Hessian", "DBC091","91683B",0.,.78,7.,.73,"textile")
    roll=material("Folded flax", "ECD097","A07746",0.,.69,8.,.67,"textile")
    grainshadow=material("Hull shadow", "CF8D2C","794317",0.,.68,11.,.51,"textile")
    sateen=material("Woven indigo", "387475","0D393B",0.,.7,8.,.53,"textile")
    stripe=material("Prussian blue", "1F464A","10262B",0.,.7,7.,.52,"textile")
    wheat1=material("Gilt wheat","FFCF5B","BC6D18",.03,.52,9.,.24,"wool")
    wheat2=material("Ochre wheat","E8A32C","985013",.03,.5,6.,.29,"wool")
    wheat3=material("Pearl wheat","FFE59B","D19C42",.08,.51,9.,.22,"wool")
    straw=material("Straw","EFC566","A66B22",.04,.61,6.,.26)
    root=obj("Grain merchant")
    bag=obj("Open grain sack",parent=root,pos=(.36,.025,.015),rot=(0.,.055,.06))
    rows=[(.12,.1,.005,.018),(.67,.46,.025,.044),(.91,.57,.094,.045),
          (1.02,.67,.32,.038),(1.03,.72,.51,.041),(1.01,.754,.77,.04),
          (.922,.716,1.016,.026),(.867,.675,1.29,.033),(.826,.645,1.485,.045),
          (.868,.653,1.71,.048),(.809,.611,1.835,.044)]
    def skin(u,t,off=0.):
        a=tau*u
        x,y,z,w=spline(rows,t*10)
        b=a+.23*sin(3*z+a)+.046*sin(8*a-.3)
        wrinkles=w*(sin(8*b+2)+.41*sin(15*b+.1)+.45*cos(3*a+1))
        crease=max(0.,1.-abs(z-.52+.18*sin(3.2*a-.21))*5.3)**2
        d=wrinkles-.073*crease+off
        return V(((x+d)*cos(a)+.04*sin(z*2.1),(y+d*.82)*sin(a)-.064*z,
                  z+.039*sin(4*a+1.9)*min(1.,t*3)+.062*sin(2*a+.5)*t*t))
    cloth(bag,"Twilled sack",skin,160,75,cloth1)
    cloth(bag,"Folded inner hem",lambda u,t:skin(u,t,-.026),160,24,cloth1,.71,1.,True)
    # Double woven stripe curves around the actual folds of the bag.
    for m,a,b in [(stripe,.335,.351),(sateen,.375,.455),(stripe,.478,.493)]:
        cloth(bag,"Dyed tow",lambda u,t:skin(u,t,.008),160,13,m,a,b)
    for u in (.562,.896):
        def hem(t):
            return skin(u+.005*cos(t*7.),t,.008)
        wire(bag,[hem(i/76) for i in range(4,70)],.017,P.string)
        for i in range(32):
            wire(bag,[hem(.127+(i+x)*.023)+V((-.006,-.015,0.)) for x in [0.,.31,.65]],.007,P.thread)
    # Soft rolled lip, with a small lifted corner.
    def lip(u,t):
        a=tau*u
        b=tau*t
        center=skin(u,.963,.026)
        lift=.015*sin(a*6+b*2)+.008*cos(13*a)
        r=.10+lift+.023*sin(a*4)
        return center+V((r*cos(b)*cos(a),r*cos(b)*sin(a),(.134+lift)*sin(b)+.009))
    cloth(bag,"Turned-down mouth",lip,165,32,roll)
    for t in [0.,.9]:
        wire(bag,[lip(i/165,t) for i in range(165)],.011,P.string,True,name="Lip seam")
    for i in range(70):
        wire(bag,[lip((i+j)/70,.88)+V((0,-.005,.015)) for j in [0,.30,.58]],.007,P.thread)
    for t,r in [(.85,.065),(.82,.052)]:
        wire(bag,[skin(i/145,t,.009) for i in range(145)],r,cloth1,True)
    # Hundreds of freshly threshed grains, distributed on a heaped surface.
    def heap(x,y):
        return 2.094-.297*(x*x+y*y)+.033*cos(5*x+1.6)*sin(3*y)
    def mound(u,t):
        return V((.787*t*cos(tau*u),-.092+.596*t*sin(tau*u),heap(t*cos(tau*u),t*sin(tau*u))-.036))
    cloth(bag,"Harvest",mound,72,22,grainshadow,reverse=True)
    def grain(parent,x,y,z,size):
        m=rng.choice([wheat3,wheat1,wheat3,wheat1,wheat2])
        theta=rng.random()*pi
        o=ball(parent,(x,y,z),(.042*size,.082*size,.035*size),m,
               (rng.uniform(-.42,.42),rng.uniform(-.43,.43),theta),n=12,name="Wheat berry")
    for i in range(274):
        a=i*2.39996322+rng.uniform(-.09,.09)
        r=.977*sqrt(i/274)
        x,y=r*cos(a),r*sin(a)
        grain(bag,.775*x,-.086+.577*y,heap(x,y)+rng.uniform(-.018,.03),rng.uniform(.82,1.2))
    for i in range(31):
        a=rng.uniform(.077*pi,.73*pi)
        s=rng.uniform(.89,1.15)
        grain(root,.37+1.023*s*cos(a),-.09-.926*s*sin(a),rng.uniform(.038,.055),rng.uniform(.78,1.13))
    # The outer sheaf leans against the bag rather than sprouting from the grain.
    for x,y,z,tx,ty,tz,size in [
       (-.28,-.566,.062,-1.47,-.176,1.895,1.00),
       (-.345,-.485,.069,-1.098,-.062,2.46,1.05),
       (-.385,-.456,.049,-.774,-.007,2.73,1.00),
       (-.249,-.612,.065,-.463,-.328,2.374,.91)]:
        wheat(root,(x,y,z),(tx,ty,tz),size,wheat1,wheat2,straw,lean=-.068)
    for i in range(4):
        circle(root,(-.521,-.486,.530+i*.033),.23,.127,.031,P.string,(.18,-.37,.1))
    wheat(root,(.81,-.948,.047),(-1.131,-.943,.452),.88,wheat3,wheat2,straw,False,-.036)
    return dict(azimuth=-6.,elevation=20.,coverage=.94,exposure=-.39)
