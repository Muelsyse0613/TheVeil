"""Hand-composed districts. All ornamental draws use their own isolated RNG."""
from works import *

def sat(x): return min(1,max(0,x))
def ramp(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def hill(x,z,xx,zz,r):return 1-ramp(hypot(x-xx,z-zz),r*.44,r)
def terrain(m,fun,bounds=(-88,88,-88,88),step=2,paint=None):
    rng=random.Random(41)
    def row(z):
        res=[]
        for x in range(bounds[0],bounds[1]+1,step):
            a=x+step*rng.uniform(-.26,.26); b=z+step*rng.uniform(-.26,.26)
            res.append((a,fun(a,b),b))
        return res
    r=row(bounds[2])
    for z in range(bounds[2]+step,bounds[3]+1,step):
        t=row(z)
        for j in range(1,len(r)):
            for tri in ((r[j-1],t[j-1],t[j]),(r[j-1],t[j],r[j])):
                a,b,c=tri
                n=unit(cross(sub(b,a),sub(c,a)))
                x,y,z0=scale(add(a,add(b,c)),1/3)
                color,k=paint(x,y,z0,n) if paint else (('7e8061',GRASS) if n[1]>.78 else ('777569',ROCK))
                m.face(tri,tint(color,rng.uniform(.93,1.07)),k,Y)
        r=t

class Place:
    def __init__(self,region):
        self.id=region
        self.m=Mesh('site')
        self.meshes=[self.m]
        self.rng=random.Random(97+ord(region))
        self.inst={}
        self.lights=[]; self.steam=[]; self.tracks=[]
        self.points=[]; self.water=-1.1
        self.props={}
    def put(self,name,x,y,z,rot=0,size=1,group=''):
        self.inst.setdefault(group,{}).setdefault(name,[]).append([round(v,4) for v in (x,y,z,rot,size)])
    def spot(self,id,x,y,z):
        self.points.append([id,x,y,z])
    def track(self,x1,x2,z,y=.12):
        m=self.m
        self.tracks.append([x1,x2,z,y])
        for s in (-1,1):
            m.box((x1+x2)/2,y+.11,z+.49*s,x2-x1,.105,.075,'585352',METAL)
            m.box((x1+x2)/2,y+.169,z+.49*s,x2-x1,.034,.1,'95886f',METAL)
        for j in range(int((x2-x1)/.43)):
            self.put('sleeper',x1+.43*j,y,z)
    def forest(self,n,fun,test,bounds=(-66,66,-66,66),density=.82):
        for j in range(n):
            x=self.rng.uniform(*bounds[:2]); z=self.rng.uniform(*bounds[2:])
            y=fun(x,z)
            if not test(x,y,z) or y<self.water+.03:continue
            self.put('pine%d'%self.rng.randrange(4),x,y-.22,z,self.rng.random()*pi,self.rng.uniform(.47,1.33)*density)
    def road(self,x,z,w,d,y=.03):
        self.m.box(x,y-.06,z,w,.12,d,'8c8475',TARMAC,bottom=False)
        # Centre line for carts (scenes/regions/traffic.gd), along the long side.
        a,b=((x-w*.5,z),(x+w*.5,z)) if w>d else ((x,z-d*.5),(x,z+d*.5))
        self.props.setdefault('roads',{}).setdefault('',[]).append(
            [round(min(w,d),3),1,round(a[0],3),round(y,3),round(a[1],3),round(b[0],3),round(y,3),round(b[1],3)])
        for s in (-1,1):
            if w>d:self.m.box(x,y,z+s*d*.5,w,.12,.18,'b3a389',MORTAR)
            else:self.m.box(x+s*w*.5,y,z,.18,.12,d,'b3a389',MORTAR)
    def save(self):
        glb('region_'+self.id,self.meshes)
        data=dict(instances=self.inst,lights=self.lights,steam=self.steam,tracks=self.tracks,points=self.points,water=self.water,props=self.props)
        (OUT/('region_'+self.id+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
    def row(self,x,z,n,rot=0,size=1):
        for j in range(n):
            t=j*size*3.72
            self.put('row%02d'%self.rng.randrange(8),x+t*cos(rot),.04,z-t*sin(rot),rot,self.rng.uniform(.96,1.03)*size)
    def lamp(self,x,z,y=0):
        self.put('lamp',x,y,z)
        self.lights.append([x,y+1.99,z])

def harbor():
    p=Place('A');m=p.m
    def height(x,z):
        rad=max(abs(x)*.71,abs(z)*.86)
        hills=ramp(rad,26,59)*(5.4+3*sin(x*.19+z*.11)+2*sin(x*.36-z*.27)+1.4*cos(z*.63))
        bank=abs(x-5*sin(z*.11)*ramp(abs(z),18,45))
        bump=4.2*hill(x,z,15,-16,11)*ramp(x,8.65,10.74)*ramp(x,21.6,19.4)
        dx,dz=x-15,z+16
        step_x=dx*cos(.38)+dz*sin(.38)
        step_z=dz*cos(.38)-dx*sin(.38)
        if step_z>3.31:
            path_y=max(0.,4.0-(step_z-4.17)*.66)
            bump=min(bump,path_y+ramp(abs(step_x),1.02,1.93)*6.8)
        valley=ramp(abs(z-4),2,8)
        return -2.2+(2.2+(hills+bump)*valley)*ramp(bank,5.49,5.95)
    terrain(m,height,(-76,76,-76,76),1)
    for s in (-1,1):
        m.box(s*16,-.59,1,20,1.18,38,'93916f',GRASS,bottom=False)
        m.box(s*5.87,-.89,1,.6,2.01,38,'787365',STONE)
        m.box(s*5.86,.18,1,.73,.23,38,'b7aa8b',MORTAR)
        for j in range(19):
            m.box(5.54*s,-.68,-17+j*2,.36,1.83,.48,'736c5b',MORTAR)
        p.road(7.32*s,1,2.47,38)
        p.road(19*s,7,24,1.99)
        p.road(19*s,-6,24,2.08)
        p.road(22*s,.4,2.17,30)
        for z in (-14,-9,-4,.65,7.1,11.9,16.7):
            p.lamp(6.26*s,z,.2)
        m.box(s*25,.023,4,38,.19,2.28,'625e54',GRAVEL)
    # Rail apron
    p.track(-45,45,4,.13)
    p.put('bridge',0,.085,4)
    p.put('station',-14.74,.19,-.89)
    m.box(-15,.09,.18,13.7,.37,6.2,'8b8377',TARMAC)
    m.box(-15,.25,3.30,14.1,.21,.33,TRIM,MORTAR)
    p.put('dome',15,4.23,-16,-.38,1.16)
    m.cyl(15,3.29,-16,4.39,.95,'87806f',MORTAR,32)
    p.put('plant',-20,0,-13,0,1.07)
    p.put('mill',-13.18,0,-11)
    for x,h in ((-21.6,12.1),(-18.4,10.64)):
        p.steam.append([x,h,-13,.75])
    p.put('mill',12.25,0,-1.07,pi/2)
    for j in range(3):
        x=17.17+j*1.49
        m.cyl(x,0,-1,.87,3.73,'bc9463',MASONRY,16)
        for y in [.27,1.5,2.67,3.67]:m.cyl(x,y,-1,.91,.114,IRON,0,16)
        m.cyl(x,3.78,-1,.98,.85,COPPER,ROOF,16,.18)
    for s in (-1,1):
        p.row(9.84*s,10.2,3,pi if s==-1 else 0)
        p.row(9.84*s,14.2,4,pi if s==-1 else 0,.82)
        p.row(24.68*s,-3.81,3,-s*pi/2,.79)
    p.row(-25.44,-8.95,3,pi/2,.79)
    p.row(-20,-18.82,3,0,.92)
    p.row(23.36,-10.23,4,0,.77)
    p.row(-27,8.96,4,-pi/2,.9)
    p.row(22.42,9.29,3,0,.88)
    p.forest(6000,height,lambda x,y,z:abs(z-4)>3.8 and (abs(z)>20 or abs(x)>30 or
        (x>4 and z<-6.62 and hypot(x-15,z+16)>5.29 and x<21)),density=.86)
    p.forest(530,height,lambda x,y,z: abs(x-15)+abs(z+16)>7, (7,21,-23,-7),.71)
    for j in range(16):
        p.put('pine%d'%(j%4),p.rng.choice([-1,1])*p.rng.uniform(8.6,20),.04,p.rng.uniform(16,19),p.rng.random()*pi,.69)
    from botany import dress_hills
    def cleared(x,z):
        if abs(z-4)<2.65 or abs(x)<5.6:return True
        if -35<x<-6 and -29<z<-6:return True
        if 20.6<x<36 and -22<z<10:return True
        if abs(x)<26 and 16<z<20:return True
        if 9<x<15 and -18<z<-5.05 and abs(x-(15-(z+16)*.402))<1.36:return True
        if abs(x)<27 and -19.5<z<16.7:
            return not (x>8.8 and x<20.7 and z<-7.7 and hypot(x-15,z+16)>5.5)
        return False
    dress_hills(p,height,cleared)
    for x,z in [(-8.64,10),(-22.1,4+2.8),(-23.8,-5.33),(-8.5,-9.46),(-9.17,-15.41),
                (21.72,-7.43),(24,7.52),(22,13.3),(23,-13)]:
        p.put('elm%d'%p.rng.randrange(4),x,0,z,p.rng.uniform(0,pi),p.rng.uniform(.67,1.1))
    p.spot('home',-20,6,-13)
    p.spot('station',-14.7,7.6,-.7)
    p.spot('observatory',15,9,-16)
    p.spot('grain',18.47,4.45,-1)
    p.spot('train',10,2.3,4)
    import harbour,oldcity
    oldcity.road_works(p)
    oldcity.elevated(p)
    oldcity.pipe_work(p)
    oldcity.floes(p)
    harbour.dress(p)
    p.save()

def basics():
    sleeper=Mesh('sleeper');sleeper.box(0,.04,0,.18,.092,1.57,'543e32',TIMBER)
    lamp=Mesh('lamp')
    lamp.cyl(0,0,0,.078,.4,IRON,0,8,.106)
    lamp.cyl(0,.31,0,.066,1.49,IRON,0,8,.042)
    lamp.cyl(0,1.77,0,.14,.08,BRASS,0,8)
    lamp.cyl(0,1.84,0,.096,.29,LIT,LAMP,6,.147)
    lamp.cyl(0,2.13,0,.2,.19,IRON,0,6,.036)
    return [sleeper,lamp]

if __name__=='__main__':
    glb('works',library()+basics())
    harbor()
