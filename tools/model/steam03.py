"""White Elm heating experiment. Gauge, roof-mounted steam return and regulator.

Run after the ordinary White Elm region bake. The original hall and all measured
lots remain intact. python3 -B tools/model/steam03.py
"""
from forge import *
from steam03_roof import HallRoof

PATINA='42675f'
COPPER_TUBE='ab704b'
OXIDE='554538'
CAST='2c393b'
CASE='345752'
RED='964533'
ENAMEL_FACE='dccda4'
TIMBER_DECK='896c50'
BRZ='a17b46'
RUBBER='302e2a'
SPINDLE=(-.425,.797,.304)
BOOST=(.419,.826,.274)
HAND=(-1.259,.525,.649)
RELIEF=(-1.827,1.107,.153)
ESCAPE=(.937,1.447,.233)
LANTERN=(-2.018,.553,.626)


def pipe(m,ps,r=.046,c=COPPER_TUBE,n=9):
    """Short straight lengths and true elbows formed around a bending die."""
    def line(a,b):
        if dot(sub(b,a),sub(b,a))>1e-9:
            m.rod(a,b,r,c,METAL,n,caps=False)
    last=ps[0]
    for a,b,d in zip(ps,ps[1:],ps[2:]):
        u,v=sub(a,b),sub(d,b)
        length=min(r*2.21,.455*sqrt(dot(u,u)),.455*sqrt(dot(v,v)))
        p,q=add(b,scale(unit(u),length)),add(b,scale(unit(v),length))
        line(last,p)
        last=p
        for t in (.25,.50,.75,1.):
            loc=mix(mix(p,b,t),mix(b,q,t),t)
            line(last,loc)
            last=loc
    line(last,ps[-1])


def flange(m,p,axis,r,boss=IRON,bolts=6):
    side=unit(cross(axis,Y if abs(axis[1])<.9 else Z))
    up=cross(axis,side)
    def washer(t,w,rad,c,k):
        m.rod(add(p,scale(axis,t-w*.5)),add(p,scale(axis,t+w*.5)),rad,c,k,12)
    washer(0,.036,r*.899,RUBBER,IRONWORK)
    for s in (-1,1):washer(s*.019,.023,r,boss,METAL)
    for j in range(bolts):
        a=TAU*j/bolts
        spot=add(p,add(scale(side,r*.766*cos(a)),scale(up,r*.766*sin(a))))
        m.rod(add(spot,scale(axis,-.04)),add(spot,scale(axis,.04)),.011,BRZ,BRASSWORK,5)


def pedestal(m,hall,x,z,w,d,cap=-.097):
    """Splayed roof saddle. The apron folds over the standing metal seams."""
    points=[]
    for a,b in [((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))]:
        for j in range(5):
            u,v=mix((a[0],0,a[1]),(b[0],0,b[1]),j*.2)[::2]
            q=x+w*.5*u
            t=z+d*.5*v
            points.append(((q,hall.level(q,t)+.001,t),(x+.361*w*u,cap,z+.361*d*v)))
    # Stop flashing immediately over the highest folded seam. A narrow
    # iron shoe then carries the frame, or a jacketed riser the pressure line.
    seat=min(cap-.024,max(p[0][1] for p in points)+.052)
    points=[(a,(b[0],seat,b[2])) for a,b in points]
    for (a,b),(p,q) in zip(points,points[1:]+points[:1]):
        m.face([a,p,q,b],PATINA,METAL,(a[0]-x,.052,a[2]-z),(.451,.451,.826,.919))
    m.box(x,seat,z,w*.777,.024,d*.777,PATINA,METAL)
    if cap<-.164:
        m.cyl(x,seat,z,.061,cap-seat,OXIDE,METAL,10)
        for h in (seat+.006,cap-.047):
            m.cyl(x,h,z,.076,.028,BRZ,BRASSWORK,12)
        m.cyl(x,cap-.019,z,.056,.038,COPPER_TUBE,METAL,12)
        return
    m.box(x,(seat+cap)/2,z,.077,cap-seat,.07,CAST,IRONWORK)
    m.box(x,cap,z,w*.768,.026,d*.768,CAST,IRONWORK)
    if cap-seat>.277:
        m.box(x,seat+.027,z,.102,.054,.104,STEEL,IRONWORK)
        if z>.4:
            for s in (-1,1):
                m.beam((x,seat+.074,z),(x+.102*s,cap,z),.026,PATINA,IRONWORK)
            m.rod((x,seat+.028,z+.052),(x,seat+.028,z+.064),.015,BRZ,BRASSWORK,6)


def room(m,hall,left,right,crossbars):
    center=(left+right)*.5
    width=right-left
    for x in crossbars:
        for z in (-.105,.586):
            pedestal(m,hall,x,z,.194,.197)
        m.box(x,-.062,.254,.072,.068,1.033,CAST,IRONWORK)
        for z in (-.244,.763):
            m.box(x,-.064,z,.102,.087,.037,BRZ,BRASSWORK)
    m.box(center,-.024,.241,width,.053,1.037,CAST,METAL)
    # Lock the uprights together behind the exposed flow pipes.
    for a,b in zip(crossbars,crossbars[1:]):
        middle=(a+b)/2
        for post in (a,b):
            m.beam((post,-.395,.573),(middle,-.061,.573),.034,CAST,IRONWORK)
        m.box(middle,-.065,.573,.124,.063,.082,PATINA,METAL)
    for j in range(8):
        z=-.197+j*.128
        m.box(center,.018,z,width-.018,.043,.121,tint(TIMBER_DECK,1.-.067*(j%3)),TIMBER,bottom=False)
    for z in (-.265,.751):
        m.box(center,.016,z,width,.062,.039,IRON,IRONWORK)
        m.box(center,.041,z,width,.026,.05,PATINA,METAL)
    # Open guard rail on the rear edge, with one return beside the access ladder.
    for x in (left+.044,right-.044):
        m.cyl(x,.023,-.223,.018,.429,IRON,IRONWORK,7)
        m.cyl(x,.406,-.223,.025,.069,BRZ,BRASSWORK,8)
    for y in (.201,.445):
        m.rod((left+.041,y,-.223),(right-.041,y,-.223),.014,BRZ if y>.3 else IRON,IRONWORK,7)


def meter(m):
    x,y,z=HAND
    for r,h,w,c,k in [(.179,-.071,.085,CAST,IRONWORK),(.163,-.025,.024,BRZ,BRASSWORK),
                      (.139,-.008,.013,ENAMEL_FACE,ENAMEL),(.114,-.003,.007,'f0e1be',ENAMEL)]:
        m.rod((x,y,z+h-w),(x,y,z+h),r,c,k,24)
    for i in range(17):
        a=(i/16.-.5)*pi*1.446
        def tick(r):return x+sin(a)*r,y+cos(a)*r,z
        m.beam(tick(.087 if i%4==0 else .104),tick(.126),.009 if i%4==0 else .005,RED if i>13 else CAST,PAINTED)
    m.rod((x,y,z),(x,y,z+.032),.021,BRZ,BRASSWORK,10)


def turbine(m,x,z,height):
    m.box(x,.074,z,.341,.116,.396,CAST,IRONWORK)
    m.lathe(x,.108,z,[(0,.137),(.056,.137),(.079,.114),(.133,.114),(.16,.131),
                       (.367,.131),(.391,.089),(.42,.089),(.441,.064)],CASE,PAINTED,16)
    for i in range(10):
        a=i*TAU/10
        m.cyl(x+.128*cos(a),.279,z+.128*sin(a),.011,.191,PATINA,IRONWORK,5)
    for y,r in [(.199,.139),(.276,.158),(.481,.15),(.563,.092)]:
        m.cyl(x,y,z,r,.032,BRZ,BRASSWORK,16)
    m.cyl(x,.526,z,.046,height-.526,CAST,IRONWORK,9)
    m.cyl(x,height-.047,z,.082,.05,BRZ,BRASSWORK,12)
    pipe(m,[(x,.408,z),(x,.408,.647),(x,.259,.647),(x,.259,.38)],.035)
    flange(m,(x,.408,.503),Z,.08)


def flyballs():
    m=Mesh('st_governor')
    m.cyl(0,0,0,.019,.369,IRON,IRONWORK,9)
    for y in (.069,.291):
        m.cyl(0,y,0,.046,.062,BRZ,BRASSWORK,10)
    for s in (-1,1):
        m.rod((0,.316,0),(s*.186,.069,0),.017,BRASS,BRASSWORK,7)
        m.rod((0,.104,0),(s*.116,.159,0),.011,PATINA,IRONWORK,6)
        m.lathe(s*.186,.069,0,[(-.059,.011),(-.047,.039),(-.022,.056),(.022,.056),(.047,.039),(.059,.011)],BRZ,BRASSWORK,12)
        m.cyl(s*.186,.057,0,.06,.018,OXIDE,METAL,12)
    return m


def relief(m,p):
    x,y,z=p
    for h,r,c,k in [(.194,.041,BRZ,BRASSWORK),(.123,.076,IRON,IRONWORK),(.094,.06,BRZ,BRASSWORK),
                     (.053,.078,PATINA,METAL),(.032,.073,BRZ,BRASSWORK)]:
        m.cyl(x,y-h,z,r,.035,c,k,10)
    m.cyl(x,y-.194,z,.041,.17,COPPER_TUBE,METAL,10)
    m.cyl(x,y,z,.05,.007,RUBBER,IRONWORK,10)


def legacy(hall):
    m=Mesh('st_return')
    room(m,hall,-2.087,-.073,(-1.94,-1.235,-.271))
    # Return-side surge vessel supported on saddles with hexagonal plugs,
    # warm bare bronze lines and a Bourdon dial facing the river.
    x,y,z=-1.283,.469,.207
    for u in (-1.663,-.906):
        m.box(u,.136,z,.146,.203,.454,CAST,IRONWORK)
        m.box(u,.051,z,.222,.054,.574,PATINA,PAINTED)
        for s in (-1,1):m.cyl(u,.069,z+s*.233,.028,.034,BRZ,BRASSWORK,6)
    m.rod((x-.529,y,z),(x+.529,y,z),.309,CASE,PAINTED,24)
    for s in (-1,1):
        def point(t):return x+s*t,y,z
        for t,u,r,f in [(.528,.582,.309,.273),(.582,.635,.273,.16),(.635,.66,.16,.044)]:
            m.rod(point(t),point(u),r,PATINA,METAL,20,f,False)
        for t,r in [(.481,.331),(.368,.319)]:
            m.rod(point(t-.026),point(t+.026),r,BRZ if t>.45 else CAST,BRASSWORK if t>.45 else IRONWORK,24)
        for j in range(13):
            a=j*TAU/13
            m.rod(add(point(.468),(0,.313*cos(a),.313*sin(a))),
                  add(point(.531),(0,.313*cos(a),.313*sin(a))),.016,STEEL,METAL,6)
    meter(m)
    # Small cast isolation wheel on the return, just under the gauge.
    m.rod((-.815,.452,.559),(-.815,.452,.711),.019,BRZ,BRASSWORK,8)
    def rim(a):
        return (-.815+.102*cos(a),.452+.102*sin(a),.707)
    for j in range(15):
        m.rod(rim(j*TAU/15),rim((j+1)*TAU/15),.015,RED,PAINTED,5,caps=False)
        if j%5==0:m.beam((-.815,.452,.707),rim(j*TAU/15),.014,RED,PAINTED)
    m.rod((-.815,.452,.692),(-.815,.452,.731),.029,BRZ,BRASSWORK,6)
    turbine(m,SPINDLE[0],SPINDLE[2],SPINDLE[1])
    pipe(m,[(-.756,y,z),(-.425,y,z),(-.425,.667,z),(-.425,.667,.311)],.053)
    pipe(m,[(-1.672,.672,.189),(-1.672,.946,.189),(-1.827,.946,.189),(-1.827,.946,.153)],.049)
    relief(m,RELIEF)
    # Bare flow and return lines enter their own sealed roof penetrations.
    for u,px in [(-1.726,-1.84),(-.828,-.607)]:
        pedestal(m,hall,px,.854,.194,.181,-.219)
        pipe(m,[(u,.461,.401),(u,.461,.622),(u,.196,.622),(px,.196,.622),(px,.196,.854),(px,-.223,.854)],.04)
        flange(m,(px,.038,.854),Y,.085)
    x,y,z=LANTERN
    m.cyl(x,.035,z,.023,.553,CAST,IRONWORK,8)
    m.cyl(x,y-.103,z,.087,.038,BRZ,BRASSWORK,8)
    m.cyl(x,y-.065,z,.067,.132,'ffbc68',LAMP,6,.087)
    m.cyl(x,y+.067,z,.117,.086,PATINA,METAL,8,.033)
    m.cyl(x,y+.143,z,.027,.043,BRZ,BRASSWORK,6)
    for s in (-1,1):m.rod((x+s*.063,y-.067,z),(x+s*.08,y+.067,z),.009,CAST,IRONWORK,5)
    return m

def upgrade(hall):
    m=Mesh('st_twin')
    room(m,hall,-.069,1.181,(.103,1.032))
    x,y,z=BOOST
    turbine(m,x,z,y)
    # Paired bypasses connect the lead pump to the second bank. Only the
    # add-on side has the new insulated main and pressure vessel.
    for h,c in ((.309,COPPER_TUBE),(.599,'928465')):
        pipe(m,[(-.427,h,.298),(-.427,h,-.028),(.417,h,-.028),(.417,h,.268)],.054,c)
        flange(m,(-.04,h,-.028),X,.093,BRZ)
        for i in range(4):
            a=(i-1.5)*.17
            m.rod((a,h,-.028),(a+.024,h,-.028),.061,CAST,IRONWORK,10)
    x,y,z=ESCAPE
    m.cyl(x,.049,z,.24,.091,CAST,IRONWORK,16)
    m.lathe(x,.13,z,[(0,.186),(.066,.228),(.134,.228),(.177,.191),(.911,.191),(.989,.226),
                       (1.049,.226),(1.109,.191),(1.168,.112),(1.183,.056)],'875a42',METAL,18)
    for r,h,c,k in [(.235,.237,BRZ,BRASSWORK),(.203,.432,CAST,METAL),(.198,.776,CAST,METAL),
                    (.209,1.058,BRZ,BRASSWORK),(.232,1.176,PATINA,PAINTED)]:
        m.cyl(x,h,z,r,.04,c,k,18)
    for j in range(16):
        a=j*TAU/16
        m.cyl(x+.206*cos(a),1.182,z+.206*sin(a),.011,.055,BRZ,BRASSWORK,5)
    relief(m,ESCAPE)
    # Local sight glass. Fittings are offset from the vertical steam line.
    for h in (.484,.984):
        m.rod((x+.102,h,z+.131),(x+.145,h,z+.268),.024,BRZ,BRASSWORK,7)
        m.cyl(x+.145,h-.031,z+.268,.039,.062,BRZ,BRASSWORK,8)
    m.cyl(x+.145,.49,z+.268,.021,.483,'829892',ENAMEL,10)
    m.cyl(x+.145,.512,z+.268,.024,.252,'33515c',PAINTED,10)
    pipe(m,[(x,.621,z),(.604,.621,z),(.604,.391,z),(.468,.391,z)],.043)
    pipe(m,[(x,1.033,z),(x,1.033,.58),(x,.161,.58),(.772,.161,.58),(.772,.161,.84),(.772,-.251,.84)],.048)
    flange(m,(x,.731,.58),Y,.084)
    pedestal(m,hall,.772,.84,.19,.19,-.249)
    # Narrow enamel hood above both governors. A scalloped end, a copper
    # ridge and straight seams, leaving the action visible below the eave.
    for u in (-.624,.682):
        m.box(u,.676,-.149,.051,1.299,.064,CAST,IRONWORK)
        m.box(u,1.289,.041,.049,.046,.65,PATINA,IRONWORK)
        m.beam((u,1.027,-.142),(u,1.289,.246),.029,BRZ,BRASSWORK)
    for j in range(8):
        x=-.699+.182*j
        tone=tint(PATINA,.934+.038*(j%3))
        for z,k,h,b in [(-.273,.004,1.303,1.463),(.004,.386,1.463,1.29)]:
            m.prism((x+.091,(h+b)/2,(z+k)/2),(.092,0,0),(0,.018,0),(0,(b-h)*.5,(k-z)*.5),tone,ROOF)
            m.beam((x,h+.022,z),(x,b+.022,k),.017,BRZ,BRASSWORK)
    m.box(.023,1.461,.004,1.494,.043,.049,BRZ,BRASSWORK)
    m.box(.023,1.278,.389,1.494,.063,.043,CAST,IRONWORK)
    for i in range(13):
        x=-.651+i*.114
        m.box(x,1.246,.407,.051,.059,.031,BRZ,BRASSWORK)
    return m


def building(hall):
    m=Mesh('st_gantry')
    room(m,hall,-.069,1.181,(.103,1.032))
    # A timber shear with a double pulley, temporary stakes and braces.
    for z in (-.156,.617):
        m.box(.936,.973,z,.072,1.893,.078,TIMBER_DECK,TIMBER)
        m.beam((.323,.095,z),(.936,1.48,z),.049,'936d49',TIMBER)
        for h in (.244,.891,1.647):
            m.box(.936,h,z,.087,.061,.096,CAST,IRONWORK)
    m.box(.936,1.719,.239,.064,.071,.862,WOOD,TIMBER)
    m.box(.557,1.838,.278,1.217,.093,.092,TIMBER_DECK,TIMBER)
    m.beam((.931,1.181,.256),(.431,1.815,.256),.053,WOOD,TIMBER)
    m.box(.936,.946,.239,.064,.071,.862,WOOD,TIMBER)
    for y in (1.751,1.076):
        m.rod((.203,y,.212),(.203,y,.341),.085,CAST,IRONWORK,12)
        m.rod((.203,y,.204),(.203,y,.351),.031,BRZ,BRASSWORK,8)
    for x in (.133,.277):m.cyl(x,1.073,.276,.011,.692,'826741',TIMBER,6)
    for s in (-1,1):
        m.rod((.203,1.044,.278),(.203+s*.171,.886,.278),.011,IRON,IRONWORK,6)
    m.rod((-.036,.846,.278),(.478,.846,.278),.067,COPPER_TUBE,METAL,10)
    for x in (.014,.42):flange(m,(x,.846,.278),X,.121,IRON,4)
    for j in range(4):
        m.box(.402,.081+.069*j,.519,.807,.067,.169,tint(TIMBER_DECK,1.-j*.066),TIMBER)
    for h in (.705,.858):m.box(.494,h,-.193,1.271,.042,.047,'a27c53',TIMBER)
    m.box(-.061,.471,-.21,.06,.883,.061,TIMBER_DECK,TIMBER)
    for j in range(5):
        m.box(.935,.277+j*.142,.686,.052,.06,.046,BRZ,BRASSWORK)
    # Striped contractor pennant folds along the hoist.
    for i in range(3):
        def point(u,h):
            return .933-.205*u,1.703-.045*u-h,.676+.05*sin(3*u)
        p=[point(i,0),point(i+1,0),point(i+1,.185),point(i,.185)]
        for normal in (Z,scale(Z,-1)):m.face(p,RED if i!=1 else ENAMEL_FACE,PAINTED,normal)
    return m


def hand():
    m=Mesh('st_hand')
    m.beam((0,-.052,.015),(0,.109,.015),.014,RED,PAINTED,.018)
    m.rod((0,0,.01),(0,0,.037),.017,BRZ,BRASSWORK,10)
    return m


def build():
    hall=HallRoof()
    stationary=[legacy(hall),building(hall),upgrade(hall)]
    for m in stationary:hall.check(m)
    governor=flyballs()
    needle=hand()
    hall.check(governor,SPINDLE)
    hall.check(governor,BOOST)
    hall.check(needle,HAND)
    assert hall.origin[::2]==[-.45,-7.14]
    glb('steam03',stationary+[governor,needle])
    anchors={'origin':hall.origin,'spindle':SPINDLE,'boost':BOOST,'hand':HAND,
             'relief':RELIEF,'escape':ESCAPE,'light':LANTERN}
    (OUT/'steam03.json').write_text(json.dumps(anchors,separators=(',',':'))+'\n')


if __name__=='__main__':build()
