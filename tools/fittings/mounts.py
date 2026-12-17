"""Construction in logical pixels. The camera looks down the local Z axis."""
from math import sin,cos,pi,sqrt


def edge_curve(a,b,c,d,n=9):
    return [tuple((1-t)**3*w+3*(1-t)**2*t*x+3*(1-t)*t*t*y+t**3*z
                  for w,x,y,z in zip(a,b,c,d)) for t in [i/n for i in range(n+1)]]


def outline(inset):
    # The left end is tangent to both sills. Two connected arcs form the
    # shoulder at the right edge, outside the text area.
    r=50.53-inset
    x=277.42-inset
    y=52-r
    p=[(51+r*cos(pi*(.5+i/114)),52+r*sin(pi*(.5+i/114))) for i in range(115)]
    c=edge_curve((x-9.39,y),(x-3.42,y),(x-5.92,y+4.52),(x-3.04,y+5.92))
    c+=edge_curve(c[-1],(x-.45,y+7.24),(x,y+7.14),(x,y+10.72))[1:]
    return p+c+[(u,104-v) for u,v in reversed(c)]


def stud(d,x,y,z,r,a,m='gold'):
    # A recessed slotted bolt with a machined cup and one freshly caught lip.
    d.disk(x,y,z,r*1.44,.33,'pitch',.143,40)
    d.bead(x,y,z+.161,r*1.28,.263,'bronze',46)
    d.disk(x,y,z+.14,r*1.16,.27,'black',.091,40)
    d.disk(x,y,z+.356,r,.58,m,.193,40)
    d.bar(x,y,z+.672,r*1.58,r*.261,.097,'pitch',.034,a)
    d.bar(x-.157*r*sin(a),y+.157*r*cos(a),z+.703,r*1.54,r*.052,.069,'pale',0,a)


def plaque(d,active):
    """278 by 104. Preserve end caps of 104 and 18 when fitting to text."""
    def layer(inset,z,depth,m,bevel):
        d.prism(outline(inset),z,depth,m,bevel)

    layer(0,1.45,2.9,'black',.71)
    layer(.37,2.42,1.71,'iron',.49)
    layer(.86,3.11,1.45,'gold' if active else 'blued',.45)
    layer(1.38,3.87,1.42,'pale' if active else 'nickel',.45)
    layer(2.66,4.51,.77,'bronze' if active else 'black',.23)
    layer(3.03,4.83,.67,'pitch',.23)
    layer(3.48,5.11,.8,'gold' if active else 'iron',.31)
    layer(4.08,5.26,.94,'green' if active else 'blue',.41)

    # An enamel seat with a black groove, a burnished edge and a second
    # inset face. The dial centre is retained at every stage.
    d.disk(51,52,5.76,46.57,.91,'pitch',.27,164)
    d.bead(51,52,6.13,45.63,.808,'gold' if active else 'nickel',160)
    d.lip(51,52,5.97,44.51,1.56,.81,'black',.24,160)
    d.disk(51,52,6.19,44.07,.86,'sea' if active else 'well',.37,164)
    d.bead(51,52,6.68,43.34,.211,'blued',144)

    for v in (-1,1):
        stud(d,270.74,52+v*29.84,5.73,1.89,.623+.83*v,'gold' if active else 'cast')
        stud(d,98.21,52+v*40.63,5.73,1.58,-.733+.45*v,'cast')


def keytop(d,inset,z,curve,m,r):
    # A shallow cylindrical crown supported across the length of the key.
    # Rounding is confined to the end caps (26 px, both ends).
    w=215-inset
    h=28-inset
    rows=[-h+r*(1-cos(pi*i/32)) for i in range(17)]
    rows+=[(h-r)*(i/12-1) for i in range(1,24)]
    rows+=[h-r*(1-cos(pi*i/32)) for i in range(16,-1,-1)]
    verts=[]
    faces=[]
    for y in rows:
        t=max(0.,abs(y)-(h-r))
        edge=w-r+sqrt(max(0.,r*r-t*t))
        for side in [-1,1]:
            verts.append((215+side*edge,28+y,z+curve*(1-(y/h)**2)))
    for j in range(len(rows)-1):
        a=j*2
        faces.append((a,a+1,a+3,a+2))
    d.mesh(verts,faces,m,0,True)


def press(d,secondary):
    """430 by 56. Both slotted heads fit inside 26-pixel end caps."""
    def mould(inset,z,depth,m,b,r):
        d.bar(215,28,z,430-inset*2,56-inset*2,depth,m,b,r=r)

    mould(.5,1.46,2.89,'black',.79,7.91)
    mould(1.03,2.53,2.19,'iron' if secondary else 'cast',.79,7.48)
    mould(1.92,3.39,1.91,'pitch',.64,6.68)
    mould(2.93,4.39,2.15,'black' if secondary else 'bronze',.74,6.06)
    mould(3.36,5.02,2.25,'blued' if secondary else 'gold',.76,5.73)
    mould(4.21,5.63,2.52,'nickel' if secondary else 'pale',.75,5.26)
    mould(5.45,6.73,1.09,'iron' if secondary else 'cast',.31,4.12)
    face='slate' if secondary else 'ivory'
    mould(6.17,7.09,.99,face,.39,3.62)
    keytop(d,6.59,7.63,1.47,face,3.12)
    for x,sign in [(14.66,1),(415.34,-1)]:
        stud(d,x,28,9.1,2.21,.67*sign,'gold' if secondary else 'cast')
        for diff in [-.59,.59]:
            a=x+sign*8.63+diff
            edge=('iron' if secondary else 'cast') if diff*sign<0 else ('nickel' if secondary else 'pale')
            d.bar(a,28,8.43,.73,28.5,1.73,edge,.29)
