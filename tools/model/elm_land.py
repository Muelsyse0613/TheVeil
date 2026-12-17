"""Hand graded terraces, eroded bank, skerries and the elms of White Elm Bend.

Every world-space attachment takes its height from the same continuous ground
function. Vegetation is given a stable seed per region, terrace and plot.
"""
from elm_base import *
from botany import card

def north(x):
    shelf=7.23-8.35*ramp(-12.8,-30,x)+4.84*ramp(9.,20.3,x)-12.6*ramp(27,52,x)
    far=ramp(33,64,abs(x))
    lace=.29*sin(.85*x)+.19*sin(1.89*x)+.16*sin(.23*x)
    return shelf+lace*(.57+.68*ramp(9,20,abs(x)))+far*(6.8*sin(x*.128)-2.6*cos(.31*x))

def south(x):
    width=15.86+1.92*cos(x*.185-1.2)+1.32*sin(x*.28)+2.46*sin(x*.082)
    return north(x)+width+.98*sin(.7*x)+.47*sin(x*1.32)

def course(x):
    # Navigable centreline. Keep the steering scale much larger than the hull
    # so a long side-wheeler does not follow the little ripples in the bank.
    return 13.77-8.89*ramp(-10,-33,x)+5.16*ramp(7.,25.,x)-13.5*ramp(27,54,x)+ramp(29,66,abs(x))*4.73*sin(.12*x)

def terrace(z):
    return MID*ramp(-.61,-3.12,z)+(HIGH-MID)*ramp(-11.28,-14.52,z)

def terrain_height(x,z):
    a=north(x)-z
    b=z-south(x)
    d=max(a,b)
    if d<-1.8:return -2.13
    if a>b:
        # Old glacial steps close to the shore, with a northern scree headwall.
        q=max(ramp(29.94,42,abs(x)),ramp(-24.65,-35,z))
        highland=6.7+2.82*sin(.126*x-.31*z)+1.31*sin(.21*x+.36*z)+2.68*cos(.079*x+.087*z)
        knoll=5.84*math.exp(-((z+31.5+.16*x)**2/59+(x+24)**2/51))
        tors=1.24*sin(.73*x+.221*z)+.66*sin(.799*z-.24*x)+.57*cos(1.223*x+.73*z)
        rise=terrace(z)
        rise+=q*max(-rise+.12,(highland+tors*1.21)*ramp(1.3,12.,d)+knoll)
        # The unoccupied western terrace carries a little stream bed.
        rise-=ramp(30.3,34.,abs(x))*max(0.,1.-abs(x+z*.29+44.)/4.8)*(3.2+q)
    else:
        flank=ramp(2.55,15,d)
        scree=1.31*sin(.46*x+.42*z)+1.7*cos(.2*x-.285*z)+.52*cos(.77*z+x*.65)
        rise=(1.5+flank*(2.46+2.33*sin(.16*x+.41*z)+1.9*sin(z*.18)+scree))
        rise+=(6.36+1.42*cos(x*.844)+.72*sin(z*.65))*ramp(0.,6.,d)*ramp(9,25,abs(x-4))
        rise-=2.7*math.exp(-((x-1+.16*d)**2/66+(d-6.)**2/24))
        rise=max(-.07,rise)
    if d<1.2:
        water_edge=clamp((d+1.55)/2.75)
        bank=ramp(0,1,water_edge)
        rise=rise*bank-(1.-bank)*(1.68+.245*sin(z*.88+x*1.82))
    return rise

def terrain_color(x,y,z,s):
    # The alpine canopy blends into warm alluvial silts through a belt of
    # cooler willow meadow. Wet stones and recesses share a tide mark.
    q=.5+.22*sin(.7*x+.43*z)+.18*sin(.2*x-.31*z)+.11*cos(x*1.618+z*.57)
    if y<-.13:
        f=ramp(-.89,-.16,y)
        return tint(blend('514d43','a59373',f),.82+.33*q),GRAVEL if s>.8 else ROCK
    if s<.74 or (s<.83 and y>3.7):
        return blend('625d55','8f897e',q),ROCK
    vivid=clamp(.32+.33*sin(x*.23-z*.18)+.14*cos(.67*z-.23*x)+.4*q)
    base=blend('526348','888455',vivid)
    if y>3.:base=blend(base,'56664a',clamp(y*.07))
    return tint(base,.82+.21*q),GRASS

def ground(p):
    m=p.m
    # A non-uniform skirt conserves triangles beyond the camera's closest
    # approach. Place extra rows exactly along the stone terrace arrises.
    def axis(r):
        t=42.
        outer=[]
        while t<88:
            outer.append(t)
            t+=min(3.8,1.1+(t-42)*.137)
        outer.append(88.)
        return [-u for u in reversed(outer)]+[u*r for u in range(-int(41.6/r),int(41.6/r)+1)]+outer
    xs,zs=axis(.754),axis(.647)
    for z in (-.61,-3.12,-11.28,-14.52,-24.65):
        zs[min(range(len(zs)),key=lambda i:abs(zs[i]-z))]=z
    rng=random.Random(2108)
    prev=[]
    for j,z in enumerate(zs):
        row=[]
        for i,x in enumerate(xs):
            dx=0 if i in [0,len(xs)-1] else rng.uniform(-.145,.145)
            dz=0 if abs(z)<24.8 or j in [0,len(zs)-1] else rng.uniform(-.127,.127)
            if abs(z)<24.8 and z>5.98:dz=rng.uniform(-.15,.15)
            u,v=x+dx,z+dz
            y=terrain_height(u,v)
            e=.34
            norm=unit((terrain_height(u-e,v)-terrain_height(u+e,v),2*e,
                       terrain_height(u,v-e)-terrain_height(u,v+e)))
            row.append(((u,y,v),norm))
        if j:
            for i in range(1,len(row)):
                a,b,c,d=prev[i-1],row[i-1],row[i],prev[i]
                for tri in (((a,b,d),(d,b,c)) if (j+i)%2 else ((a,b,c),(a,c,d))):
                    points=[k[0] for k in tri]
                    x,u,v=scale(add(points[0],add(points[1],points[2])),1./3.)
                    n=unit(cross(sub(points[1],points[0]),sub(points[2],points[0])))
                    col,k=terrain_color(x,u,v,n[1])
                    shades=[.94+.062*sin(.73*q[0][0]-.31*q[0][2])+.04*cos(1.32*q[0][2]+.6*q[0][0]) for q in tri]
                    m.face(points,col,k,Y,shades)
                    if n[1]>.34:
                        for idx,(_,normal) in enumerate(tri):
                            q=unit(mix(n,normal,.79 if k!=ROCK else .31))
                            for ax in range(3):m.n[-9+idx*3+ax]=q[ax]
        prev=row

def white_elm(p,i):
    """A vaulted flaring crown. Bare twigs and lichened bark persist in winter."""
    rng=random.Random(19004+i)
    m=p.new('elm_bay'+str(i))
    bark=['978a72','897862','8e806e'][i]
    c=['798445','607247','8b8e51'][i]
    trunk=[(0,-.2,0),(-.064,.55,.03),(.04,1.19,.1),(.038,1.72,.014),(-.055,2.2,.074)]
    for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
        m.rod(a,b,.226-.029*j,bark,BARK,8,.196-.028*j,caps=False)
        for g in range(6):
            u=TAU*g/6+.22*j
            x,y,z=mix(a,b,rng.uniform(.15,.75))
            v=unit((cos(u),.092,sin(u)))
            start=add((x,y,z),scale(v,.206-.029*j))
            m.rod(start,add(start,(-.07*sin(u),.153,.07*cos(u))),.019,'665f53',0,4,.004)
    for j in range(8):
        u=TAU*j/8+.41
        m.rod((-.03,.46,.03),(.52*cos(u),-.09,.49*sin(u)),.101,tint(bark,.72),BARK,6,.049)
    for j in range(9):
        u=j*2.4+.69*i+rng.uniform(-.21,.21)
        idx=2+j//3
        base=trunk[idx]
        spread=1.42*(1.-j*.052)*rng.uniform(.82,1.33)
        elbow=add(base,(.57*spread*cos(u),.76,.57*spread*sin(u)))
        tip=add(base,(spread*cos(u),1.28+.137*j+.41*rng.random(),spread*sin(u)))
        m.rod(base,elbow,.096,tint(bark,.78),BARK,6,.061,caps=False)
        m.rod(elbow,tip,.061,tint(bark,.71),BARK,6,.033,caps=False)
        for k in range(3):
            a=u+.76*(k-1)+rng.uniform(-.27,.27)
            foot=mix(elbow,tip,rng.uniform(.54,.99))
            reach=rng.uniform(.61,1.1)
            twig=add(foot,(reach*cos(a),rng.uniform(.16,.89),reach*sin(a)))
            m.rod(foot,twig,.036,'574637',BARK,5,.015,caps=False)
            for t in range(4):
                angle=a+(t-1.5)*.77
                end=add(twig,(.48*cos(angle),rng.uniform(-.29,.54),.48*sin(angle)))
                m.rod(mix(foot,twig,.83),end,.015,'504638',BARK,4,.006,caps=False)
                card(m,mix(foot,twig,.43),end,(-sin(angle),.35*sin(2*a),cos(angle)),rng.uniform(.82,1.41),
                     tint(c,rng.uniform(.61,1.18)*(.72+.064*j)),1,rng.uniform(.19,.42))
        if j<5:
            for t in [-1,1]:
                a=u+.54*t
                top=add(elbow,(.91*cos(a),.48,.91*sin(a)))
                m.rod(elbow,top,.041,'635141',BARK,5,.011,caps=False)
                card(m,add(elbow,(0,.17,0)),top,(-sin(a),0,cos(a)),1.14,tint(c,.73),1,.25)

def bank_kit(p):
    for i in range(3):white_elm(p,i)
    rng=random.Random(470042)
    for i in range(3):
        m=p.new('bay_shingle'+str(i))
        for j in range(12):
            x,z=rng.uniform(-.54,.54),rng.uniform(-.32,.32)
            r=rng.uniform(.046,.167)
            u=rng.uniform(-.06,.027)
            col=tint(['756f64','9d8c79','6c695d','7e786e'][j%4],rng.uniform(.71,1.05))
            m.cyl(x,u-.074,z,r,.085+r*.48,col,ROCK,5,r*.68)
        m=p.new('bay_reed'+str(i))
        for j in range(24):
            a=j*2.37
            x,z=.31*rng.random()*cos(a),.31*rng.random()*sin(a)
            y=rng.uniform(.23,.72)
            v=(cos(a),0,sin(a))
            edge=(-sin(a)*.029,0,cos(a)*.029)
            root=(x,-.17,z)
            shoulder=add((x,y*.64,z),scale(v,.147))
            tip=add((x,y,z),scale(v,.331))
            c=tint(['7c8046','918350','676f43'][i],rng.uniform(.67,1.19))
            for s in [-1,1]:
                m.face([add(root,edge),sub(root,edge),sub(shoulder,scale(edge,.62)),add(shoulder,scale(edge,.62))],
                       c,FIELD,scale(v,s),(.41,.41,.87,.87))
                m.face([add(shoulder,scale(edge,.62)),sub(shoulder,scale(edge,.62)),tip],c,FIELD,scale(v,s),(.83,.83,1.16))
            if j%5==0:
                m.cyl(x,.07,z,.009,y*.92,'97885b',FIELD,4)
                m.cyl(x,.07+y*.92,z,.023,.126,'62472b',0,5,.017)
    for i in range(2):
        m=p.new('bay_bloom'+str(i))
        for j in range(7):
            x,z=rng.uniform(-.26,.26),rng.uniform(-.18,.18)
            ht=rng.uniform(.166,.38)
            m.cyl(x,-.03,z,.009,ht,'827b44',FIELD,4,caps=False)
            m.cyl(x,ht-.036,z,.049,.036,'d3c888' if i==0 else 'b39262',PLAIN,5,.033)

def near_path(x,z):
    a=x+.43+.62*sin(z*.236)
    return min(abs(z+.052-.18*sin(.36*x)),abs(z+11.73-.294*cos(.354*x)) if z<-9 else 99,
               abs(a) if -10.9<z<6 else 99,abs(x+5.98) if -24<z<0.2 else 99,
               abs(x-5.03) if -19<z<0 else 99)

def woods(p):
    rng=random.Random(3149647)
    chosen={}
    def free(x,z,r):
        i,k=math.floor(x/2), math.floor(z/2)
        for u in range(i-1,i+2):
            for v in range(k-1,k+2):
                for a,b,w in chosen.get((u,v),[]):
                    if (x-a)**2+(z-b)**2<(r+w)**2:return False
        chosen.setdefault((i,k),[]).append((x,z,r))
        return True
    # Edge of the glen. Shorter trees in front allow the ferry to remain in view.
    trees=0
    for i in range(32700):
        x,z=rng.uniform(-69,69),rng.uniform(-65,68)
        y=terrain_height(x,z)
        if y<-.06:continue
        if -30.7<x<31.4 and -31<z<north(x)+.51:continue
        if -15<x<14.5 and z>south(x) and z<south(x)+4.:continue
        if z>south(x) and abs(x+12.)<6 and z<28:continue
        if abs(z)<1.16 and x>30 and x<40:continue
        if -40<x<-32 and abs(z+12)<2.5:continue
        n=abs(y-terrain_height(x+.49,z))+abs(y-terrain_height(x,z+.48))
        if n>1.07:continue
        open_space=.5+.21*sin(.23*x-.39*z)+.25*cos(.32*x+.16*z)
        if open_space<rng.uniform(-.3,.47):continue
        scale=rng.uniform(.56,1.35)*(.78+open_space*.28)
        if z>south(x):scale*=.644+.283*ramp(18,33,abs(x))
        if x>29 and z>-8:scale*=.52+.48*ramp(32.,37.,x)
        if not free(x,z,.68*scale):continue
        dist=hypot(x,z)
        kind='fir' if dist>40 else 'pine'
        if rng.random()<.28 and dist<=40:
            kind='elm' if i%4 else 'elm_bay'
        variant=rng.randrange(3 if kind=='elm_bay' else 4)
        p.put(kind+str(variant),x,y-.117-n*.15,z,rng.uniform(0,TAU),scale)
        trees+=1
        if trees>4470:break
    # Channel boulders, erosion along the strand, marsh grasses.
    for i in range(2550):
        x=rng.uniform(-51,51)
        side=(i%2==0)
        u=rng.uniform(-.28,1.37)
        z=north(x)-u if side else south(x)+u
        y=terrain_height(x,z)
        if -6.5<x<4.4 and side:continue
        if (sin(x*.61+int(side))>.39 and i%4):continue
        if not side and -13.4<x<-8.2:continue
        n=abs(y-terrain_height(x+.38,z))+abs(y-terrain_height(x,z+.22))
        if y<SEA-.37:continue
        if abs(x)<29 and side and -14.7<x and z<6.02:continue
        v=rng.random()
        berth='lot_granary' if side and 12.7<x<19.27 else ('lot_bunker' if side and 22.44<x<29.93 else '')
        if side and 20.293<x<22.44:berth='lot_town'
        if (v<.265 and y>=SEA-.19) or (v<.67 and n>.87):
            scale=rng.uniform(.13,.5)+.27*n
            if abs(x)<32 and side:scale*=.67
            p.put('crag%d'%rng.randrange(4),x,y-scale*.16,z,rng.uniform(0,TAU),scale,berth)
        elif v<.53 and n<.69:
            p.put('bay_shingle%d'%rng.randrange(3),x,y,z,rng.uniform(0,TAU),rng.uniform(.63,1.3),berth)
        elif v<.82 and SEA-.117<y<.14 and not(11.8<x<26.3 and side and i%3):
            p.put('bay_reed%d'%rng.randrange(3),x,y-.035,z,rng.uniform(0,TAU),rng.uniform(.71,1.26),berth)
    for j in range(7400):
        x,z=rng.uniform(-41,43),rng.uniform(-45,38)
        if -30.3<x<30.2 and -25<z<north(x)-.14:continue
        if -26<x<-8.9 and -31.3<z<-25:continue
        if -14.1<x<-8 and south(x)<z<south(x)+5.35:continue
        y=terrain_height(x,z)
        if y<SEA-.17:continue
        if (12.7<x<19.27 or 20.293<x<29.93) and z<15:continue
        n=abs(y-terrain_height(x+.76,z))+abs(y-terrain_height(x,z+.56))
        if n>.66:
            size=rng.uniform(.28,.94)+n*.31
            p.put('crag%d'%rng.randrange(4),x,y-.38*size,z,rng.uniform(0,TAU),size)
        elif n<.23 and j%8==0 and y>=0:
            p.put('elm_bay%d'%rng.randrange(3),x,y-.11,z,rng.uniform(0,TAU),rng.uniform(.47,.93))
        else:
            p.put('bush%d'%rng.randrange(4),x,y-.071,z,rng.uniform(0,TAU),rng.uniform(.71,1.73))
    for j in range(1450):
        x,z=rng.uniform(-30.,30.),rng.uniform(-26.,5.3)
        if -26<x<-8.9 and -25.8<z<-23.:continue
        if any(abs(local(f,x,z)[0])<f[4]/2+.18 and abs(local(f,x,z)[1])<f[5]/2+.18 for f in PLOTS.values()):continue
        if near_path(x,z)<.81 or terrain_height(x,z)<.025:continue
        if -5.67<x<5.02 and z>-4.2:continue
        if abs(x-17.08)<1.44 and z>-14 or abs(x+16.64)<1.2 and z>-12.5:continue
        if -3.84<z<.84 or -15.3<z<-10.27:continue
        if any(abs(x-u)<.69 for u in (-16.98,-5.93,5.09,16.97,-10.947,.036,11.984)):continue
        y=terrain_height(x,z)
        p.put('bush%d'%rng.randrange(4),x,y-.071,z,rng.uniform(0,TAU),rng.uniform(.57,1.4))
    for x,z,s in [(-7.02,2.974,.669),(3.63,4.98,.89),(-16.49,1.44,1.34),
                  (-17.62,2.72,.91),(-19.11,1.01,1.21),(13.03,7.19,.86),
                  (-5.51,-3.12,.63),(5.13,-3.47,.524),(16.81,-3.12,.91),(-16.63,-3.52,.78),
                  (-27.97,-4.64,1.11),(29.18,-4.35,.86),(-15.32,4.08,.77),
                  (-27.69,-21.43,1.14),(-28.91,-18.48,.93),(-13.71,-24.38,.88),
                  (-9.3,-24.51,1.01),(-1.38,-23.67,.88),(1.12,-23.73,1.07),
                  (7.12,-24.27,.91),(12.03,-24.88,.78),(19.84,-25.97,.82),(24.73,-24.54,.83)]:
        p.put('elm_bay%d'%rng.randrange(3),x,terrain_height(x,z)-.14,z,rng.uniform(0,TAU),s,
              'lot_granary' if x==13.03 else '')

def meadow(p):
    # A plot remains natural until its contractor actually breaks ground.
    for idx,(key,f) in enumerate(PLOTS.items()):
        x,y,z,a,w,d,_=f
        group='lot_'+key
        rng=random.Random(611+idx)
        if key=='ferry':continue
        count=8 if key=='town' else (12 if key=='farm' else 4+idx%5)
        for j in range(count):
            u,v=rng.uniform(-w*.42,w*.42),rng.uniform(-d*.4,d*.4)
            if key=='camp' and j%3:continue
            if key=='town' and ((abs(u)<1.82 and v>-.243) or abs(u+.29)<.926):continue
            typ='elm_bay%d'%(idx%3) if j%4 else 'pine%d'%(idx%4)
            p.at(group,typ,u,-.091,v,rng.uniform(-pi,pi),rng.uniform(.51,1.07))
        for j in range(round(w*d*1.95)):
            u,v=rng.uniform(-w*.48,w*.48),rng.uniform(-d*.47,d*.47)
            if key=='town' and ((abs(u)<1.82 and v>-.243) or abs(u+.29)<.926):continue
            typ='bush'+str((j+idx)%3)
            if j%6==0:typ='bay_bloom'+str(idx%2)
            if j%9==0:typ='crag'+str(idx%4)
            p.at(group,typ,u,-.035,v,rng.uniform(-pi,pi),rng.uniform(.11,.37) if j%9==0 else rng.uniform(.61,1.37))
        if idx%2:
            with p.plot(group) as m:
                # Timber palings, a survey mark and a gate long out of use.
                gap=min(.73,.18*w)
                X=-w*.43
                z0=d*.437
                q=.53
                for i in range(7):
                    b=(X+i*gap,0,z0+.072*sin(i*1.54))
                    c=(b[0]+.067*sin(i),q+rng.uniform(-.08,.09),b[2])
                    m.beam(b,c,.068,'887254',TIMBER)
                    if i>0 and i%4:
                        m.beam(mix(prev,t,.87),mix(b,c,.87),.069,'8e7154',TIMBER,.092)
                        if i%2:m.beam(mix(prev,t,.42),mix(b,c,.37),.046,'796347',TIMBER,.07)
                    prev,t=b,c

def make(p):
    ground(p)
    bank_kit(p)
    woods(p)
    meadow(p)
