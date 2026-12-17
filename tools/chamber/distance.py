"""Near and far rooflines, the telegraph and suspended particles in the shaft."""
from math import pi, sin, tau
from random import Random
from forge import V, Z, az, rx, rz


def city(g):
    rng=Random(287)
    # Gables, vents and flues beyond the drum. Reflect less sky in nearer buildings.
    g.loop(Z*3.15,Z,20.95,.28,9.533,'pane',0,172)
    for k in range(2):
        r=12.481+4.59*k
        count=38+9*k
        m='near' if k==0 else 'far'
        for i in range(count):
            a=-.185+i*pi/count
            with g.frame(az(a)*r,rz(a-pi/2)):
                w=r*tau/count*.561
                h=rng.uniform(.648,1.692)+k*.528
                roof=rng.uniform(.19,.45)
                g.box((0,0,h*.5-.381),(w,1.381,h+.762),m)
                for s in (-1,1):
                    g.box((0,s*.351,h+roof*.431),(w+.047,.889,.077),m,q=rx(-s*.381))
                if rng.random()<.834:
                    ch=rng.uniform(.426,.824)
                    g.box((w*.219,0,h+ch*.499),(.189,.22,ch),m)
                    g.box((w*.219,0,h+ch),(.229,.247,.057),m)
                if i%5==1:
                    h0=rng.uniform(2.618,3.581)
                    g.post((-w*.3,.227,h0*.5),Z,h0,.164,m,n=14,r2=.081)
                    g.post((-w*.3,.227,h0),Z,.183,.107,m,n=12)
                if i%12==3:
                    g.box((-.157,0,h+.534),(.694,.664,1.21),m)
                    g.post((-.157,0,h+1.376),Z,.763,.543,m,n=6,r2=.034)
                    g.post((-.157,0,h+1.761),Z,.718,.017,m,n=8)
                if not k and i%3==1:
                    for j in range(3):
                        g.box((-.316+.328*j,-.694,h-.281),(.119,.018,.136),'distant')
    prev=None
    for i in range(11):
        a=.216+.246*i
        h=3+.385*sin(2.1*i)
        p=az(a)*11.75+Z*h
        g.post(p-Z*1.285,Z,3.172,.059,'near',n=12)
        for z in [0,.197]:
            g.box(p+Z*z,(.788,.039,.045),'near',q=rz(a+pi*.5))
        if prev is not None:
            for z in [0,.167]:
                g.pipe([prev.lerp(p,j/13)+Z*(z-.203*sin(pi*j/13)) for j in range(14)],.011,'near',6)
        prev=p


def motes(g):
    # The specks sit in the illuminated air and share the camera's depth of field.
    rng=Random(48217)
    for i in range(471):
        s=rng.uniform(.095,.942)
        c=V((5.46,2.985,9.25)).lerp(V((-1.81,-2.31,.62)),s)
        v=c+V((rng.gauss(0,.711),rng.gauss(0,.768),rng.gauss(0,.566)))
        r=rng.uniform(.0016,.0067)
        g.globe(v,r,'mote' if i%5 else 'mote2',n=6)
