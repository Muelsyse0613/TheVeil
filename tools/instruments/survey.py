"""Five detachable parts of the draughtsman's console. See API.md.
The four central die sockets are empty. Their contents, progress ring and all
type are drawn by the game on top of this common mechanism.
"""
from pathlib import Path
from math import sin, cos, pi
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from machine import draw


def lip(t,x,y,w,h,z=0.,enamel='black',r=5.,trim='bronze'):
    t.plate(x,y,z,w,h,3.8,'ebony',r,.8)
    t.plate(x,y,z+1.73,w-1.6,h-1.6,2.6,trim,r-.6,.95)
    t.plate(x,y,z+2.37,w-4.5,h-4.5,1.95,'ebony',r-1.45,.67)
    t.plate(x,y,z+3.07,w-6.1,h-6.1,1.3,enamel,max(1,r-2.2),.43)


def fluted(t,x,y,z,length,swivel=False):
    # Swaged shaft with two collar pairs. End bands stay clear of the socket.
    for ys,size,mat in [(0,length,'black'),(-1.,length-2,'bronze')]:
        t.plate(x,y+ys,z,size,6.,3.,mat,2.,1.32)
    for k in (-1,1):
        for dx,w,m in [(1.,3,'iron'),(4.,3,'brass'),(8.,1.7,'bright')]:
            t.plate(x+(length*.5-dx)*k,y,z+.35,w,8.5,4.3,m,.85,min(.7,w*.39))
    if swivel:
        t.plate(x,y,z+.6,length*.43,7.5,4.3,'iron',2.1,1.41)
        for j in range(-3,4):
            t.box(x+j*2.6,y,z+2.72,.87,5.85,.67,'bronze',.25)


def spandrel(t,x,y,d,z):
    # Pair of engraved scroll stops either end of the place-name.
    for s in (1,-1):
        pts=[]
        for j in range(37):
            a=j/36.*pi*2.13
            r=(10.-8.9*j/36.)*(1-.38*sin(a))
            pts.append((x+d*(14.+r*cos(a)),y+s*(6.1+r*sin(a)),z))
        pts[:0]=[(x+d*u,y+s*v,z) for u,v in [(-11.,.5),(-2.,.65),(5.,1.7),(21.,5.25)]]
        t.wire(pts,.64,'brass')
        t.knob(*pts[-1],1.55,'bright',.44)
        t.wire([(x+d*u,y+s*v,z-.1) for u,v in [(15,.75),(27,1),(35,4),(42,4),(46,2)]],.44,'bright')
    t.box(x-9.*d,y,z+.37,6.3,6.3,1.4,'brass',.45,pi*.25)
    t.box(x-9.*d,y,z+1.,3.15,3.15,.74,'red',.32,pi*.25)


def wheel(t,x,y,z,r,dial=False):
    t.round(x,y,z-1,r+2,3.3,'ebony',1.1,96)
    t.lathe(x,y,[(r+1.4,z-1),(r+1.4,z),(r+.5,z+1.),(r-1,z+1.2),
                 (r-2.75,z+3.),(r-4.,z+3.2),(r-4.55,z+3.),(r-4.8,z)],'bronze',104)
    t.ring(x,y,z+1.05,r+.12,.69,'brass')
    t.round(x,y,z+.7,r-3.35,3.3,'ebony',1.)
    t.ring(x,y,z+2.84,r-3.87,.87,'bright')
    t.ring(x,y,z+2.33,r-6.13,.61,'brass')
    if not dial:
        t.round(x,y,z+1.9,r-5.98,2.2,'black',.91)
        for j in range(60):
            a=j*pi/30.
            big=j%5==0
            l=1.85 if big else .72
            t.box(x+(r-1.21)*cos(a),y+(r-1.21)*sin(a),z+2,l,.72,.41,
                  'bright' if big else 'brass',.16,a)
    for a in ((pi*.25,pi*.75,pi*1.25,pi*1.75) if dial else (pi*.2,pi*.8,pi*1.2,pi*1.8)):
        t.screw(x+(r-1.28)*cos(a),y+(r-1.28)*sin(a),z+2.59,1.72,'steel',a*.73)


def masthead(t):
    # 432 x 94. Scroll brackets to the column over the three ward keys.
    for scale,z,h,m,cut in [(1.,-1,6,'black',1.55),(.988,1.15,4.7,'brass',1.14),
                            (.975,2.83,2.95,'ebony',1.),(.968,3.9,2.4,'iron',.94)]:
        outline=[(-215,-12),(-215,29),(-208,36),(-207,53),(-196,63),(-178,63),
                 (-168,72),(-164,81),(-155,90),(-53,90),(-48,92)]
        points=[(216+scale*x,-9+scale*(y+9)) for x,y in outline+[(-x,y) for x,y in reversed(outline)]]
        t.polygon(points,z,h,m,cut)
    lip(t,216,18.9,404.,52.,5.,'teal',9.,'bronze')
    lip(t,216,62,314.,45.,5.,'black',8.,'brass')
    for dx in [-49.,49.]:
        t.box(216+dx,62,9,2.3,32,1.23,'ebony',.55)
        t.box(216+dx+.34,62,9.45,.73,31,.72,'bronze',.27)
    for k in (-1,1):
        spandrel(t,216+135*k,23.,k,9.2)
        for dx,y in [(207,15),(191,53),(144,85)]:
            t.screw(216+dx*k,y,5.1,2.68,'steel',dx*k*.37)
        t.plate(216+k*172,51,5.,14,13,4.4,'bronze',3.5,.76)
        t.screw(216+k*172,51,7.2,3.,'steel',k*.6)
        fluted(t,216+114*k,42.8,9.7,60.)
    t.knob(216,87.3,5.76,3.25,'brass',.69)


def wing(t,right):
    def p(x):return 452-x if right else x
    # Overhanging wings meet a slim shaft across the full window.
    t.plate(p(215),24.5,-1,462,85,5,'ebony',10,1.55)
    t.plate(p(215),23.5,.6,460,82,4.3,'bronze',10,1.35)
    t.plate(p(215),23.1,2.47,456,79.2,3.3,'black',9,1.06)
    for x in ((6.,439.) if right else (6.,)):
        for y in (11.,50.):t.screw(p(x),y,4.1,2.75,'steel',x*y*.1)
    if right:
        lip(t,p(335),28,193.,63.,4.,'ebony')
        wheel(t,p(197),32.,5.,29.9,True)
        lip(t,p(84),32,143.,49,4.,'teal',7.,'brass')
    else:
        lip(t,75.,30,127.,56.,4.,'teal',7.,'bronze')
        for x in (222.5,367.5):
            lip(t,x,27.5,143.,62.3,4.,'ebony',5.,'bronze')
            for k in (-1,1):
                t.box(x+k*65,39,8.,3.1,3.1,1.,'brass',.34,pi*.25)
        t.screw(145.,31.,4.2,3.61,'brass',1.9)
    length=244 if right else 306
    t.plate(p(length*.5),95.5,0,length-2.,49,6,'black',7,1.6)
    lip(t,p(length*.5),95.,length-4.,47.,2.,'ebony',6.,'bronze')
    n=2 if right else 4
    for j in range(n):
        span=(length-18)/n
        x=9+(j+.5)*span
        t.plate(p(x),95.,5.95,span-2.25,35.25,2.1,'teal' if j==n-1 else 'black',3.,.84)
    for x in (35.,length-35.):
        t.plate(p(x),68,2.,28.,15.,5.5,'black',3.25,1.46)
        fluted(t,p(x),68.,5.4,43,True)


def tray(t):
    # 448 x 144, extends 4 px above the general sill. Socket pitch 102.
    lip(t,222.5,81.,444.,144.,0.,'iron',11.,'brass')
    lip(t,220.,83.,420.,140.,4.,'black',9.,'bronze')
    for x in [67,169,271,373]:
        t.round(x,55.,3.,47.,6.,'black',1.93)
        wheel(t,x,55.,8.25,43.5)
        lip(t,x,113.,94.,34.,6.3,'teal',6.,'bronze')
        for k in (-1,1):t.screw(x+40*k,113.,10.1,1.86,'brass',x*k*.22)
        t.round(x-29.,82.,12.1,11.7,4.2,'ebony',.91)
        t.ring(x-29.,82.,14.24,10.64,.87,'brass')
    for y in [24.,119.]:
        for x in [7.93,436.]:t.screw(x,y,3.7,3.03,'brass',x*.54+y*.11)
    for j in range(3):
        x=118.+j*102
        t.box(x,55.,8.13,1.5,46.,1.7,'ebony',.56)
        t.box(x+.69,55.,8.37,.69,45.,1.7,'iron',.32)
        for s in [-1,1]:t.screw(x,55.+32*s,8.5,2.62,'brass',s+j)


def clerk(t):
    # 416 x 144; space above the lower rail also holds the public works quote.
    lip(t,208.,81,411.,144.,0.,'iron',11.,'brass')
    lip(t,208.,49.,391.,66.,4.,'ebony',9.,'bronze')
    lip(t,208.,104.5,391.,52.,4.,'black',7.,'bronze')
    for y in [24.,119.]:
        for x in [9.,407.]:t.screw(x,y,3.71,2.56,'brass',x*.54+y*.11)
    for x in (46.,370.):fluted(t,x,80.,8.4,43,True)


def station(t):
    # Triple thermometer rack. Bulb centres (68 + 110*i,179), tick pitch 9.
    # Recessed glass bore remains clear for the live meniscus and its shadow.
    lip(t,178,140,353.,277.,0.,'iron',12.,'brass')
    lip(t,178.,140,334,256.,4.,'black',9.)
    lip(t,178.,253,280.,31.,8.,'teal',6.)
    for j,x in enumerate((68,178,288)):
        trim=('brass','copper','steel')[j]
        lip(t,x,125,105,221,8.,'black',9.)
        lip(t,x,122.5,89,154,12.,'ebony',9.,trim)
        t.plate(x,113.,16.21,12.,128.,3.6,'iron',6.,1.46)
        t.plate(x,115.5,17.47,7.9,120.,2.35,'teal',3.9,1.13)
        t.round(x,179.,18.08,12.5,4.,'ebony',1.4)
        t.ring(x,179.,20.29,10.67,1.23,trim)
        t.ring(x,179.,20.22,9.03,.43,'bright')
        for s in (-1,1):
            for q in range(61):
                wide=q%15==0
                normal=q%5==0
                w=11.8 if wide else 8.42 if normal else 3.3
                t.box(x+(7.+w*.5)*s,61+1.8*q,15.96,w,
                      1.1 if wide else .76 if normal else .45,.49,
                      'bright' if wide else 'brass' if normal else 'iron',.145)
            for y in (31.,216.):
                xx=x+41.9*s
                if y<60:t.screw(xx,y,11.97,2.25,trim,.047*x*s)
                else:t.box(xx,y,12.1,3.52,3.52,1.3,trim,.56,pi*.25)
            for y in (58,185):
                t.screw(x+35.9*s,y,16.,2.16,'steel',s*.94+y*.6)
        t.plate(x,53.5,19.13,10.,5.8,3.6,trim,2.02,1.14)
        t.round(x,53.,21.,1.44,1.32,'ebony',.6)
    for x in (9.,347.):
        for y in (10.,93.,187.,270.):
            t.screw(x,y,3.88,2.77,'brass',.33*y+.6*x)
    for x in (25.,331.):
        fluted(t,x,252.,7.,26,True)


PARTS={'thermograph':((356,280),station),
       'plat_tray': ((448,144),tray),'plat_clerk':((416,144),clerk),
       'plat_esc':((452,122),lambda t:wing(t,False)),
       'plat_date':((452,122),lambda t:wing(t,True)),
       'plat_index':((432,94),masthead)}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for name,(dimensions,make) in PARTS.items():
        if 'all' in args or name in args:
            draw(name,'--draft' in args,40,build=make,dimensions=dimensions)
