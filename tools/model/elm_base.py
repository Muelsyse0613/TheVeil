"""White Elm Bend. Site conventions and reusable drawing tools.

A game unit is about two real metres. Public frontages face the river
(local +Z), high ground is to the north and the towpath leads east to the
granaries. World transforms are identical for lighting, actors and meshes.
"""
from places import Place
from forge import *
import heritage as h
import harbour as dock

SEA = -.76
LOW = 0.
MID = 1.18
HIGH = 2.61
LIME = 'caba98'
STONECAP = '9b9079'
RUSSET = '8f4636'
RED = 'ac5036'
BUFF = 'bf996b'
OLD = '735f4f'
IVORY = 'e0cfa7'
RUST = '854632'
FERRO = '25363b'
BOTTLE = '25554f'
BLUEGREEN = '3a655e'
OXIDE = '608077'
SOOT = '302d29'
NAVY = '213c45'
SLAG = '353a37'
ZINC = '53636b'
LEAD = '474d54'
GILT = 'd0a35e'
FLAX = 'b6a07c'
OAK = '805935'
CORD = '675339'
INKBLUE = '182b32'
VANE = 'ac4030'

def ramp(a,b,x):
    y=min(1.,max(0.,(x-a)/(b-a)))
    return y*y*(3.-2.*y)

def clamp(a,lo=0.,hi=1.):return min(hi,max(lo,a))

# Center, elevation, rotation, usable footprint, bounds height.
# The galleries on the second and third terraces face the river and follow
# the stone ramp between the original toll lodge and the granary.
PLOTS = {
    'camp':(-10.72,LOW,2.42,-.06,6.55,4.15,2.4),
    'ferry':(-1.85,LOW,3.85,0.,10.5,5.4,4.8),
    'town':(-.45,MID,-7.14,0.,10.,7.62,7.3),
    'granary':(17.12,LOW,4.06,-.064,7.72,6.54,7.7),
    'bunker':(25.85,LOW,4.22,.031,7.45,6.86,5.48),
    'depot':(22.78,MID,-7.24,-.041,10.,7.16,4.9),
    'mill':(18.44,HIGH,-19.54,-.042,10.76,8.42,7.1),
    'farm':(-17.73,HIGH,-18.89,-.043,13.94,7.48,5.6),
    'block0':(-11.48,MID,-7.1,.03,10.02,7.14,5.55),
    'block1':(10.93,MID,-7.16,.014,10.38,7.24,5.55),
    'block2':(8.11,LOW,3.25,-.013,8.91,5.34,5.15),
    'block3':(-5.57,HIGH,-18.91,-.016,9.95,7.45,6.05),
    'block4':(6.06,HIGH,-18.91,.019,10.08,7.41,5.55),
    'block5':(-22.74,MID,-7.29,-.057,9.52,6.81,5.4)
}

def coords(frame,x,y,z):
    u,v,w,a=frame[:4]
    return u+x*cos(a)+z*sin(a),v+y,w-x*sin(a)+z*cos(a)

def local(frame,x,z):
    u,v,w,a=frame[:4]
    return (x-u)*cos(a)-(z-w)*sin(a),(z-w)*cos(a)+(x-u)*sin(a)

class Bend(Place):
    def __init__(self):
        super().__init__('F')
        self.water=SEA
        self.props.update(view=[-.6,2.45,-1.53,39.,.31],
                          group_steam={},group_lights={},group_walks={},
                          boxes={},landmarks={})
        self.library={'site':self.m}
        for key,frame in PLOTS.items():
            x,y,z,a,w,d,h=frame
            if key=='town':h=6.2
            self.spot(key,x,y+.82*h,z)
            self.props['boxes'][key]=[round(w*.94,3),h,round(d*.93,3)]

    def new(self,key,title=''):
        if key in self.library:raise RuntimeError('Duplicate mesh '+key)
        m=Mesh(key)
        self.library[key]=m
        self.meshes.append(m)
        if title:self.props['landmarks'][key]=title
        return m

    def frame(self,key):
        # A group is drawn once in world coordinates. Dense repeated details
        # such as shop fronts and dormers are separately instanced under it.
        if key not in self.library:return self.new(key)
        return self.library[key]

    @staticmethod
    def anchor(group):
        if group in ('bay_canvas','bay_survey'):return PLOTS['camp']
        if group in ('bay_engine','bay_idle'):return PLOTS['mill']
        if group.startswith('bay_pioneers'):return PLOTS['block'+group[-1]]
        return PLOTS[group.split('_')[1]]

    def touch_area(self,group,kind,origin,dimensions):
        """A separate pick volume for a projecting jetty or secondary building."""
        frame=self.anchor(group)
        x,y,z=coords(frame,*origin)
        w,h,d=dimensions
        a,b=abs(cos(frame[3])),abs(sin(frame[3]))
        box=[x,y,z,w*a+d*b,h,w*b+d*a]
        self.props.setdefault('annexes',[]).append([group,kind,*[round(v,4) for v in box]])

    def at(self,group,key,x=0.,y=0.,z=0.,a=0.,s=1.):
        if group:
            frame=self.anchor(group)
            x,y,z=coords(frame,x,y,z)
            a+=frame[3]
        self.put(key,x,y,z,a,s,group)

    def effect(self,key,group,values,world=False):
        if world or not group:row=list(values)
        else:
            frame=self.anchor(group)
            row=list(coords(frame,*values[:3]))
            if key=='walks':row+=list(coords(frame,*values[3:6]))
            else:row+=list(values[3:])
        row=[round(f,4) for f in row]
        if group:self.props['group_'+key].setdefault(group,[]).append(row)
        elif key=='walks':self.props.setdefault('walks',[]).append(row)
        else:getattr(self,key).append(row)

    def glow(self,group,x,y,z,r=2.17,b=.94,world=False):
        self.effect('lights',group,(x,y,z,r,b),world)

    def lamp_at(self,group,x,y,z,size=.94):
        self.at(group,'lamp',x,y,z,s=size)
        self.glow(group,x,y+size*1.98,z,size*2.3,1.04)

    def smoke(self,group,x,y,z,width=.23,pale=.27,world=False):
        self.effect('steam',group,(x,y,z,width,pale),world)

    def walk(self,group,p,q,world=False):
        self.effect('walks',group,list(p)+list(q),world)

    def rotor(self,group,key,x,y,z,rate,size=1.,angle=0.):
        frame=self.anchor(group)
        pose=(*coords(frame,x,y,z),angle+frame[3],size,rate)
        rotors=self.props.setdefault('group_rotors',{})
        rotors.setdefault(group,[]).append([key,*[round(num,4) for num in pose]])

    def plot(self,group):
        return self.frame(group).at(*PLOTS[group.split('_')[1]][:4])

    def save(self):
        # Fail before changing either output if the district and its metadata
        # disagree. Godot tests also check all references to shared works.glb.
        self.meshes=[m for m in self.meshes if len(m.idx)]
        local_meshes={m.name for m in self.meshes}
        groups=set(self.inst)|{k for k in local_meshes if k.startswith(('old_','done_','work_','lot_'))}
        for typ in ('lights','walks','steam','rotors'):
            for tag in self.props['group_'+typ]:
                if tag not in groups:raise ValueError('Missing effect parent '+tag)
        for key in PLOTS:
            finished=['done_'+key]
            if key.startswith('block'):
                finished=['done_'+key+'_'+style for style in ('house','market','store')]
            for tag in ['lot_'+key,'work_'+key]+finished:
                if tag not in groups:raise ValueError('Missing stage '+tag)
        for group,items in self.inst.items():
            for key in items:
                if key.startswith(('bay_','elm_bay')) and key not in local_meshes:
                    raise ValueError('Empty district mesh '+key+' in '+group)
        for m in self.meshes:
            if not len(m.p)==len(m.n)==len(m.c)*.75:raise ValueError('Missing normals on '+m.name)
            if not all(math.isfinite(v) for v in m.p):raise ValueError('Invalid geometry on '+m.name)
        super().save()

def ring(m,x,y,z,r,t,c,k=IRONWORK,n=24,a=0.,b=TAU):
    """Flat circular trim on the XZ plane."""
    for i in range(n):
        p=a+(b-a)*i/n
        q=a+(b-a)*(i+1)/n
        m.face([(x+rr*cos(u),y,z+rr*sin(u)) for u,rr in ((p,r),(q,r),(q,r-t),(p,r-t))],c,k,Y)

def pipe(m,pts,r,c=IRON,k=IRONWORK,n=7,couplings=False):
    for a,b in zip(pts,pts[1:]):
        m.rod(a,b,r,c,k,n,caps=False)
        if couplings:
            axis=unit(sub(b,a))
            m.rod(add(a,scale(axis,.012)),add(a,scale(axis,.067)),r*1.32,BRASS,BRASSWORK,n)

def fence(m,a,b,n=4,hgt=.64,ornate=True):
    """Railing with a brass rub rail, urn-ended posts and slender balusters."""
    for j in range(n+1):
        x,y,z=mix(a,b,j/n)
        m.box(x,y+.5*hgt,z,.067,hgt,.067,FERRO,IRONWORK)
        m.cyl(x,y+hgt,z,.057,.067,GILT if ornate else FERRO,METAL,6,.032)
        if j<n and ornate:
            span=hypot(a[0]-b[0],a[2]-b[2])/n
            count=max(2,round(span/.16))
            for t in range(1,count):
                u,v,w=mix(a,b,(j+t/count)/n)
                m.box(u,v+hgt*.53,w,.021,.84*hgt,.021,FERRO,METAL)
    for v,w,c in ((.19,.032,FERRO),(.972,.051,'775e42' if ornate else FERRO)):
        m.beam(add(a,(0,v*hgt,0)),add(b,(0,v*hgt,0)),w,c,METAL)

def bollard_wall(m,a,b,w=.22,h=.56,col=STONECAP):
    span=hypot(a[0]-b[0],a[2]-b[2])
    n=max(2,round(span/.71))
    for i in range(n):
        u,v=mix(a,b,i/n),mix(a,b,(i+1)/n)
        m.beam(add(u,(0,.5*h,0)),add(v,(0,.5*h,0)),w,'837461',STONE,h)
        m.beam(add(u,(0,h,0)),add(v,(0,h,0)),w+.063,tint(col,.92+(i%4)*.059),STONE,.11)
    for i in range(0,n+1,max(1,n//3)):
        x,y,z=mix(a,b,i/n)
        m.box(x,y+h*.56,z,w+.115,h*1.19,w+.12,col,STONE)
        m.box(x,y+h*1.2,z,w+.18,.093,w+.18,LIME,PLASTER)

def gutter(m,a,b,r=.046,down=()):
    m.rod(a,b,r,FERRO,IRONWORK,6)
    for foot in down:
        pt=mix(a,b,foot)
        p=add(pt,(0,-.194,0))
        pipe(m,[pt,p,add(p,(0,-.09,-.11)),(p[0],.13,p[2]-.11)],r*.74,SLAG,IRONWORK,6,True)

def rope(m,a,b,drop=.1,r=.013,c=CORD,n=6):
    dock._cable(m,a,b,drop,r,c,n)

def festoon(m,a,b,color=RED,drop=.21):
    rope(m,a,b,drop,.009,FERRO)
    for i in range(1,13):
        t=i/13
        p=add(mix(a,b,t),(0,-4*t*(1-t)*drop,0))
        side=scale(unit(sub(a,b)),.069)
        points=[add(p,side),sub(p,side),add(p,(-.042,-.183,.032))]
        for s in (1,-1):m.face(points,IVORY if i%3==0 else color,PLAIN,scale(cross(side,Y),s))

def awning(m,x,y,z,w,d,c,tilt=.27):
    count=max(3,round(w/.204))
    for j in range(count):
        u=x+w*(j/count-.5)
        v=u+w/count
        k=c if j%2==0 else 'cfb889'
        m.face([(u,y,z),(v,y,z),(v,y-tilt,z+d),(u,y-tilt,z+d)],k,PLAIN,Y,(.76,.76,1.,1.))
        m.face([(u,y-tilt,z+d),(v,y-tilt,z+d),(v,y-tilt-.098,z+d),
                ((u+v)/2,y-tilt-.14,z+d),(u,y-tilt-.098,z+d)],k,PLAIN,Z)
    m.box(x,y-tilt-.021,z+d-.027,w,.046,.047,FERRO,IRONWORK)
    for s in [-1,1]:
        u=x+w*.46*s
        m.beam((u,y-.45,z),(u,y-tilt-.035,z+d),.026,FERRO,IRONWORK)
        m.beam((u,y+.076,z),(u,y-tilt+.021,z+d),.016,FERRO,IRONWORK)

def apron(m,w,d,y=.046,plinth='988b76',surface='89816d',z=0.):
    m.box(0,y*.5-.058,z,w,y+.116,d,plinth,STONE,bottom=False)
    m.face([(-w/2,y+.005,z-d/2),(w/2,y+.005,z-d/2),
            (w/2,y+.005,z+d/2),(-w/2,y+.005,z+d/2)],surface,TARMAC,Y)
    for s in [-1,1]:
        m.box(0,y+.012,z+s*(d*.5-.053),w,.042,.107,LIME,STONE,bottom=False)
        m.box((w*.5-.052)*s,y+.012,z,.104,.042,d-.21,LIME,STONE,bottom=False)
