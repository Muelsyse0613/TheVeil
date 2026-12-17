"""A surveyed high-relief sheet. The same elevations seat trees, posts and permanent way.
A fine indexed mesh uses area gradients, ridge folds, cuttings and river incision.
"""
from places import *
from math import floor
from functools import lru_cache
from bisect import bisect_right

def lattice(x,z):
    n=(x*1619+z*31337+6971)&0xffffffff
    n=((n<<13)&0xffffffff)^n
    return (n*(n*n*60493+19990303)+1376312589 & 0x7fffffff)/1073741824.-1

def noise(x,z):
    i,j=floor(x),floor(z)
    x-=i;z-=j
    x=x*x*(3-2*x)
    z=z*z*(3-2*z)
    return ((1-z)*((1-x)*lattice(i,j)+x*lattice(i+1,j))+
            z*((1-x)*lattice(i,j+1)+x*lattice(i+1,j+1)))

def shore(x,z):
    bay=45-14*hill(x*.85,0,0,0,28)-8*hill(x,0,-47,0,10)+4*sin(x*.24)
    edge=59+6*sin(z*.19)+2*sin(z*.64)+7*cos(z*.08)
    # Crags, tidal inlets and spits at the estuary. No straight edge along the bay.
    rough=2.37*noise(x*.241,z*.232)+1.24*noise(x*.78,z*.68)+.66*noise(x*1.86,z*1.98)
    return min(bay-z,edge-x,81+x+6*sin(z*.22))+rough*ramp(abs(x+2),4.,11.)

class Profile:
    def __init__(self,paths,width=4.):
        self.tiles={}
        self.width=width
        for path in paths:
            for j in range(0,len(path)-1,2):
                a,b=path[j],path[min(j+2,len(path)-1)]
                dx,dz=b[0]-a[0],b[1]-a[1]
                if dx*dx+dz*dz<=1.e-8:continue
                px,pz=int(a[0]//width),int(a[1]//width)
                for i in range(px-1,px+2):
                    for k in range(pz-1,pz+2):
                        self.tiles.setdefault((i,k),[]).append((a[0],a[1],dx,dz,1/(dx*dx+dz*dz)))
    def dist(self,x,z):
        d=1.e5
        for a,b,dx,dz,inv in self.tiles.get((floor(x/self.width),floor(z/self.width)),()):
            xx=x-a;zz=z-b
            t=(xx*dx+zz*dz)*inv
            t=0 if t<0 else 1 if t>1 else t
            d=min(d,(xx-dx*t)**2+(zz-dz*t)**2)
        return sqrt(d)

class Relief:
    def __init__(self,towns,rivers,lines,frontier):
        self.towns=towns
        self.hydro=Profile(rivers,5.35)
        self.rails=Profile(lines,2.65)
        self.frontier=sorted(frontier)
        self.xs=[x for x,z in self.frontier]
    def foreign(self,x,z):
        i=min(max(1,bisect_right(self.xs,x)),len(self.xs)-1)
        a,b=self.frontier[i-1:i+1]
        v=a[1]+(b[1]-a[1])*sat((x-a[0])/max(.0001,b[0]-a[0]))
        return z<v
    def bank(self,x,z):
        return .75+.136*sin(x*.12+z*.171)+.087*noise(x*.18,z*.16)+.024*noise(x*.51,z*.47)
    @lru_cache(None)
    def at(self,x,z):
        coast=shore(x,z)
        if coast < -3.5:return -1.67
        d=min((x-a)**2+(z-b)**2 for a,b in self.towns.values())
        main=self.bank(x,z)
        tracks=self.rails.dist(x,z)
        cut=self.hydro.dist(x,z)
        if d<13:
            h=.83
        else:
            a=x+2.34*noise(x*.11,z*.095)+.55*noise(x*.314,z*.244)
            b=z+1.86*noise(x*.076-10.1,z*.147+14.73)+.72*noise(x*.269+4,z*.218-20)
            # Long, folded watersheds. Fine gullies cut across the primary crests.
            def ridge(cx,cz,rx,rz,s):
                return max(0.,1.-sqrt(((a-cx)/rx)**2+((b-cz-s*(a-cx))/rz)**2))**1.13
            block=max(ridge(-20,-14,23,12,.296),ridge(-37,-25,19,14,-.49)*.75,
                      ridge(-51,-33,24,17,-.25),ridge(-12,-7,12,8,.73)*.82,
                      ridge(25,-17.4,23,13,.35),ridge(44,-11.11,25,12,-.38)*.78,
                      ridge(51,11,11,28,-1.47),ridge(38,30,20,9,-.46)*.69,
                      ridge(-61,18,15,31,-.86),ridge(-27,36,22,11,-.153)*.89,
                      ridge(-7,-54,27,19,-.33)*.95,ridge(41,-51,17,28,.64)*1.11)
            foothill=(.52+.48*noise(a*.103-1,b*.089))**2
            folds=1.-abs(noise(a*.174+b*.086+2.1,b*.181+5.06))
            spurs=1.-abs(noise(a*.323+10.3,b*.437+6.74))
            fine=noise(x*1.28,z*1.34)
            striation=1.-abs(noise(a*.74-b*.244,b*.522+.145*a))
            massif=block**.917*(3.92+folds**1.63*4.63+spurs**1.87*2.62+.95*fine+striation**2*.91)
            massif*=.125+.875*ramp(cut,.78,5.08)
            massif*=.23+.77*ramp(coast,.19,5.12)
            plain=.042+.158*noise(a*.091,b*.103)+.056*noise(x*.34,z*.4)+.029*fine+foothill*.37
            h=main+(plain+massif)*ramp(tracks,.72,2.52)
            h=max(.28,h)
            h=.83+(h-.83)*ramp(d,13,43)
        if cut<2.06:
            channel=.017+.019*cos(x*1.78+z*.22)
            h=channel+(h-channel)*ramp(cut,.197,1.31+.255*ramp(h,1.,3.))
        return -1.2+(h+1.2)*ramp(coast,-1.13,2.18)
    def grade(self,x,z):
        # Retain a nearly level bridge deck across all watercourses.
        d=min((x-a)**2+(z-b)**2 for a,b in self.towns.values())
        return .83+(self.bank(x,z)-.83)*ramp(d,13,43)
    def surface(self,m):
        step=.46
        xs=[j*step for j in range(-223,224)]
        zs=[j*step for j in range(-190,191)]
        nx=len(xs);nz=len(zs)
        heights=[[self.at(x,z) for x in xs] for z in zs]
        self.grid=heights
        rng=random.Random(317)
        for j,z in enumerate(zs):
            for i,x in enumerate(xs):
                y=heights[j][i]
                dx=heights[j][min(i+1,nx-1)]-heights[j][max(0,i-1)]
                dz=heights[min(j+1,nz-1)][i]-heights[max(0,j-1)][i]
                n=unit((-dx,2*step,-dz))
                arid=.5+.5*noise(.092*x,.093*z)
                turf=blend('465c4d','8d8656',arid)
                if self.foreign(x,z):turf=blend('744f3d','ac8452',arid)
                heath=blend('695f52','a89572',arid)
                basin=mix(turf,heath,ramp(y,.6,4.6)*.89)
                cliff=mix(basin,rgb('6f706b'),sat(ramp(1-n[1],.08,.4)+ramp(y,3.6,6.3)*.56))
                ice=ramp(y+noise(x,z)*1.67,5.94,9.31)*ramp(n[1],.24,.75)
                c=mix(cliff,rgb('e8e4d3'),ice)
                c=mix(rgb('c3ad86'),c,ramp(y,.1,.49))
                c=scale(c,rng.uniform(.945,1.046))
                m.p.extend((x,y,z));m.n.extend(n)
                m.c.extend([round(255*sat(t)) for t in c]+[255])
                m.uv.extend((x,z))
                m.mat.extend((0.,30/32))
                if i==0 or j==0:continue
                top=(j-1)*nx+i-1
                if (i+j)&1:m.idx.extend((top,top+nx,top+nx+1,top,top+nx+1,top+1))
                else:m.idx.extend((top,top+nx,top+1,top+1,top+nx,top+nx+1))
