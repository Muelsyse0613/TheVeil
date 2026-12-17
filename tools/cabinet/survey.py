"""Tools of the surveyor, travel kit and three-foot observational refractor."""
from studio import *


def plate(parent, points, depth, thickness, surface, bevel=0., name="Cut plate"):
    n=len(points)
    verts=[(x,depth+sign*thickness/2,z) for sign in (-1,1) for x,z in points]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    faces.extend((i,i+n,n+(i+1)%n,(i+1)%n) for i in range(n))
    return soften(mesh(name,verts,faces,surface,parent),bevel)


def divider():
    walnut=material("Rosewood inlay","843F27","321410",.03,.36,6.,.35,"leather")
    ivory=material("Aged boxwood","F6DAA3","CA9552",0.,.5,5.,.2)
    scale=material("Satin brass","F3CE7E","BA7D42",.66,.42,7.,.24)
    toolsteel=material("Burnished steel","F1F3F0","9A9B9A",.76,.32,7.,.12)
    rule=obj("Protractor and straightedge",pos=(0,.078,-.821),rot=(.04,-.285,.01))
    def arc(r,a):
        return (r*cos(a),r*sin(a))
    def annulus(r0,r1,y,d,m):
        pts=[arc(r1,pi*i/94) for i in range(95)]+[arc(r0,pi*(1-i/94)) for i in range(95)]
        plate(rule,pts,y,d,m,.01)
    annulus(.921,1.337,.0,.101,scale)
    annulus(1.261,1.353,-.016,.08,P.brass)
    annulus(.864,.963,-.026,.061,P.rail)
    for r,m in [(1.312,P.gold),(1.272,P.bronze),(.974,P.bronze),(.897,toolsteel)]:
        wire(rule,[(r*cos(pi*j/110),-.06,r*sin(pi*j/110)) for j in range(111)],.012,m)
    for j in range(73):
        a=j*pi/72
        length=.207 if not j%6 else (.133 if not j%2 else .076)
        m=P.black if j%6 else P.blue
        width=.015 if j%6 else .027
        box(rule,((1.252-length/2)*cos(a),-.056,(1.252-length/2)*sin(a)),(length,.015,width),m,.002,(0,-a,0))
        if not j%6:
            ball(rule,(1.014*cos(a),-.055,1.014*sin(a)),(.019,.011,.019),P.iron,n=10)
    for a in [pi*.5,pi/4,pi*.75]:
        part=obj("Spoke",parent=rule,rot=(0,pi/2-a,0))
        plate(part,[(-.116,.012),(.116,.012),(.062,.888),(-.062,.888)],-.017,.054,P.brass,.012)
        box(part,(0,-.046,.469),(.023,.008,.726),P.rail,.003)
    box(rule,(0,-.047,0),(3.09,.173,.39),walnut,.028)
    for s in (-1,1):
        box(rule,(0,-.105,.179*s),(3.124,.119,.073),P.brass,.014)
        box(rule,(1.499*s,-.067,0),(.109,.176,.393),P.brass,.014)
        for dz in [-.083,.083]:
            ball(rule,(1.502*s,-.162,dz),.025,toolsteel,n=12)
    box(rule,(0,-.148,0),(2.9,.039,.291),ivory,.008)
    for i in range(-30,31):
        length=.204 if not i%5 else (.14 if not i%2 else .087)
        box(rule,(i*.0465,-.168,-.139+length*.5),(.014 if not i%5 else .009,.011,length),P.black,.002)
    rod(rule,(0,-.086,.189),(0,-.169,.189),.197,P.brass,bevel=.009)
    ring(rule,(0,-.172,.189),.157,.025,P.rail,(pi/2,0,0))
    rod(rule,(0,-.18,.189),(0,-.202,.189),.105,P.silver,bevel=.007)
    box(rule,(0,-.213,.189),(.148,.016,.021),P.iron,.004,(0,.21,0))
    # A pair of stopped dividers with steel points, octagonal brass knees,
    # bone side cheeks and a knurled micrometric screw.
    hinge=obj("Survey dividers",pos=(.039,-.355,.967),rot=(0.,-.065,0.))
    for s in [-1,1]:
        arm=obj("Tapered arm",parent=hinge,rot=(.0,-s*.477,0))
        plate(arm,[(-.061,-1.742),(.061,-1.742),(.144,-.226),(.115,-.087),(-.11,-.087),(-.144,-.226)],0,.158,P.brass,.023)
        plate(arm,[(-.046,-1.433),(.046,-1.433),(.092,-.28),(-.092,-.28)],-.079,.055,P.rail,.014)
        plate(arm,[(-.022,-1.333),(.022,-1.333),(.055,-.376),(-.055,-.376)],-.11,.021,toolsteel,.007)
        box(arm,(0,0,-1.551),(.179,.201,.201),P.bronze,.017)
        for z in (-1.452,-1.641):
            box(arm,(0,0,z),(.185,.216,.033),P.brass,.009)
        for z,r in [(-1.536,.043),(-.341,.038)]:
            rod(arm,(0,-.109,z),(0,-.147,z),r,P.gold,n=20,bevel=.005)
            box(arm,(0,-.151,z),(.061,.012,.009),P.edge,.002,(0,.63,0))
        rod(arm,(0,0,-1.649),(0,0,-2.23),.069,toolsteel,.012,n=20)
        for t in (.774,.839):
            box(arm,(0,0,-t),(.223,.244,.034),P.brass,.007)
    for r,y,thick,m in [(.318,.029,.202,P.bronze),(.302,-.035,.142,P.brass),(.229,-.118,.074,P.rail),(.186,-.156,.077,toolsteel),(.093,-.198,.052,P.brass)]:
        rod(hinge,(0,y-thick*.5,0),(0,y+thick*.5,0),r,m,n=52,bevel=.008)
    ring(hinge,(0,-.188,0),.182,.015,P.gold,(pi/2,0,0))
    for i in range(20):
        a=i*tau/20
        ball(hinge,(.263*cos(a),-.111,.263*sin(a)),.014,P.silver,n=8)
    box(hinge,(0,-.231,0),(.141,.018,.022),P.iron,.003,(0,-.48,0))
    rod(hinge,(-.611,-.017,-.727),(.612,-.017,-.727),.028,P.silver,n=12)
    for i in range(34):
        x=(i-16.5)*.031
        ring(hinge,(x,-.017,-.727),.029,.0075,P.rail,(0,pi/2,.097),n=10,steps=5)
    for x in [-.118,.118,.568,-.568]:
        rod(hinge,(x-.031,-.017,-.727),(x+.031,-.017,-.727),.088,P.brass,n=16,bevel=.006)
    rod(hinge,(-.073,-.017,-.727),(.073,-.017,-.727),.139,P.rail,n=24,bevel=.01)
    for j in range(20):
        a=j*tau/20
        rod(hinge,(-.067,.14*cos(a)-.017,.14*sin(a)-.727),(.067,.14*cos(a)-.017,.14*sin(a)-.727),.01,P.brass,n=6)
    return dict(azimuth=10.,elevation=11.,spin=-6.5,coverage=.938,exposure=-.34,rim=.49)


def buckle(parent,x,y,z,width=.215,height=.228):
    r=width*.5
    s=height*.5
    flat=obj("Heel bar buckle",parent=parent,pos=(x,y,z))
    for a in (-1,1):
        rod(flat,(-r,a*-.003,s*a),(r,a*-.003,s*a),.024,P.brass,bevel=.004)
        rod(flat,(a*r,.0,-s),(a*r,0,s),.023,P.brass)
        for b in (-1,1):
            ball(flat,(a*r,0,b*s),.025,P.brass,n=12)
    rod(flat,(0,0,-s),(0,-.028,s),.016,P.gold)
    ball(flat,(0,-.028,s),.019,P.gold,n=12)


def pillow(parent,center,size,surface,tuck=.015):
    group=obj("Waxed canvas",parent=parent,pos=center)
    def hull(u,t):
        def sq(a,n):
            return math.copysign(abs(a)**n,a)
        h=(t-.5)*pi
        a=u*tau
        shoulder=abs(cos(h))**.275
        z=sq(sin(h),.35)
        wrinkle=tuck*(.48*sin(11*a+z*4)+.91*sin(4*a-z*6)+.35*sin(21*a-z*2)+.314*cos(a*13+z*17))
        return V((size[0]*sq(cos(a),.42)*(shoulder+wrinkle),
                  size[1]*sq(sin(a),.411)*(shoulder+wrinkle*2),size[2]*z))
    cloth(group,"Sewn cushion",hull,104,46,surface)
    return group


def expedition():
    sack=material("Oiled canvas","787851","333D26",0.,.74,6.,.72,"textile")
    light=material("Khaki drill","A09969","525330",0.,.69,4.3,.63,"textile")
    felt=material("Felted wool","E4D4B2","947D60",0.,.79,6.,.63,"felt")
    feltline=material("Wool selvedge","9F3E25","6E241C",0.,.73,6.,.41,"wool")
    harness=material("Oak bark leather","99502D","512916",0.,.47,4.5,.32,"leather")
    dark=material("Bridle wax","6C351B","381814",0.,.48,7.,.31,"leather")
    root=obj("Surveyor's pack")
    pillow(root,(0,0,1.087),(1.035,.498,1.014),sack)
    pillow(root,(0,-.01,.269),(1.055,.505,.243),dark,.006)
    pillow(root,(0,-.135,1.693),(1.085,.521,.435),light,.011)
    pillow(root,(0,-.577,.791),(.939,.191,.472),light,.024)
    pillow(root,(0,-.649,1.096),(.947,.171,.218),sack,.011)
    for z,r,zoff in [(1.452,1.022,.056),(.958,.896,.077),(.37,.901,.031)]:
        y=-.662 if z>1.3 else (-.804 if z>.6 else -.707)
        edge=[(r*(i/18-1),y+.094*abs(i/18-1)**7,z+zoff*(i/18-1)**2) for i in range(37)]
        wire(root,edge,.029,harness,smooth=True)
        for v in (edge[0],edge[-1]):
            ball(root,V(v),.031,dark,n=10)
        for i in range(35):
            wire(root,[V(edge[i])+V((j*.78,0,.043))*.047 for j in [.0,.87]],.006,P.thread)
    # Two full-length cinch straps and a shorter latch on the storm flap.
    for side in (-1,1):
        x=side*.642
        trace=[(.456,.144),(.0,.036),(-.412,.107),(-.604,.231),(-.772,.462),(-.799,.772),
               (-.855,1.012),(-.833,1.199),(-.676,1.42),(-.691,1.701),(-.657,1.893),(-.471,2.06),
               (-.30,2.13),(.186,2.119),(.381,1.943),(.522,1.52),(.602,1.207),(.57,.642),(.433,.171)]
        def strip(u,t):
            y,z=spline(trace,t*(len(trace)-1))
            return V((x+.178*(u-.5),y-.008*sin(pi*u),z))
        belt=cloth(root,"Girth",strip,12,144,harness)
        thick=belt.modifiers.new("Strap thickness",'SOLIDIFY')
        thick.thickness=.037
        for u in (.05,.95):
            wire(root,[strip(u,j/130) for j in range(131)],.009,dark)
            for j in range(29):
                wire(root,[strip(u,.16+(j+k)*.016)+V((0,-.013,0)) for k in [0.,.52]],.005,P.thread)
        buckle(root,x,-.889,1.074,.234,.239)
        buckle(root,x,-.727,1.69,.222,.213)
        box(root,(x,-.667,1.946),(.176,.054,.418),harness,.017)
        for j in range(8):
            for dx in [-.068,.068]:
                rod(root,(x+dx,-.697,1.777+.033*j),(x+dx,-.697,1.792+.033*j),.0045,P.thread,n=7)
        box(root,(x,-.691,1.425),(.205,.054,.074),dark,.015)
        ball(root,(x,-.724,1.427),.026,P.brass,n=12)
        for u in (-.075,.075):
            wire(root,[(x+u,-.818,.389),(x+u,-.815,.654),(x+u,-.842,.899)],.006,P.thread,smooth=True)
        side_buckle=obj("Side buckle",parent=root,pos=(side*1.279,.006,.838),rot=(0,0,side*pi*.5))
        buckle(side_buckle,0,-.026,.0,.173,.169)
        box(side_buckle,(0,-.024,-.2),(.117,.034,.231),harness,.017)
        for z,y in [(.602,-.803),(.691,-.804),(.782,-.824),(1.485,-.71),(1.862,-.699)]:
            ball(root,(x,y,z),(.017,.008,.017),P.edge,n=10)
        box(root,(x,-.803,.48),(.195,.045,.122),dark,.019)
        ball(root,(x,-.839,.47),.022,P.brass,n=12)
    # Stitched outer pouches, leather corner pieces and compression straps.
    for s in (-1,1):
        x=s*1.016
        pillow(root,(x,.015,.75),(.248,.383,.542),sack,.012)
        pillow(root,(x,.025,1.15),(.266,.416,.227),harness,.011)
        rod(root,(1.276*s,.027,.623),(1.291*s,.027,1.17),.063,dark,n=8)
        ball(root,(1.312*s,.03,1.06),.043,P.brass)
        wire(root,[(x,-.202,.31),(s*1.17,-.245,.36),(s*1.208,-.251,.712),(s*1.18,-.293,1.035)],.027,P.hide,smooth=True)
        wire(root,[(s*.703,.41,1.91),(s*.819,.755,1.727),(s*.867,.782,.849),(s*.775,.47,.21)],.071,dark,smooth=True)
        rod(root,(s*.81,.391,.103),(s*.81,.391,2.113),.056,P.hide,bevel=.009)
    # Sleeping roll. Its spiral layers are modelled in section, not painted.
    roll=obj("Wool bedroll",parent=root,pos=(0,-.064,2.304),rot=(-.08,-.04,.012))
    def wool(u,t):
        a=tau*u
        x=2.77*(t-.5)
        d=.387+.015*cos(a*5+4*t)+.014*sin(11*a+1.7*t)
        d+=.018*(.62-cos(t*8.))-.069*math.exp(-((abs(x)-.711)/.098)**2)
        return V((x,d*cos(a),d*sin(a)))
    cloth(roll,"Army blanket",wool,100,101,felt)
    for sign in (-1,1):
        x=1.38*sign
        rod(roll,(1.29*sign,0,0),(1.382*sign,0,0),.383,felt,n=80)
        turns=[]
        for j in range(240):
            t=j/239
            a=t*7.77*pi
            r=.021+t*.346
            turns.append((x+.013*sign,r*cos(a),r*sin(a)))
        wire(roll,turns,.031,felt,n=3)
        wire(roll,[(v[0]+sign*.015,v[1]*.89,v[2]*.89) for v in turns],.011,P.string,n=2)
        for z,th in [(.902,.027),(.917,.008),(.881,.008)]:
            t=z if sign>0 else 1.-z
            wire(roll,[wool(i/92,t) for i in range(92)],th,feltline,True)
        ring(roll,(sign*.719,0,0),.37,.045,dark,(0,pi/2,0),n=64)
        rod(roll,(sign*.613,0,0),(sign*.811,0,0),.388,harness,n=72,bevel=.012)
        for dx in (-.083,.083):
            ring(roll,(sign*.713+dx,0,0),.388,.008,P.thread,(0,pi/2,0),n=64)
        buckle(roll,sign*.712,-.411,-.012,.255,.206)
    wire(root,[(-.326,.376,2.174),(-.234,.401,2.571),(.245,.39,2.58),(.358,.32,2.12)],.058,dark,smooth=True)
    # A rolled map in its lacquered cylindrical case.
    case=obj("Chart case",parent=root,pos=(1.167,.228,1.366),rot=(-.21,.135,.07))
    rod(case,(0,0,-.343),(0,0,.772),.151,P.blue,n=48,bevel=.023)
    for z in (-.327,.041,.656,.732):
        ring(case,(0,0,z),.155,.027,P.brass)
    rod(case,(0,0,.741),(0,0,.842),.132,P.cream,n=44,bevel=.015)
    ring(case,(0,0,.838),.101,.016,P.thread)
    # Compass hanging by the front loop.
    wire(root,[(-.146,-.678,1.895),(-.268,-.72,1.64),(.005,-.821,1.341),(.15,-.768,1.632),(.146,-.678,1.895)],.019,harness,smooth=True)
    for sign in (-1,1):
        x=.146*sign
        box(root,(x,-.651,1.978),(.093,.061,.28),dark,.019)
        ball(root,(x,-.693,1.88),.036,P.brass,n=16)
        ring(root,(x,-.687,1.903),.046,.014,P.bronze,(pi/2,0,0))
    hand=obj("Pocket compass",parent=root,pos=(.003,-.858,1.221),rot=(pi/2,.172,-.151))
    ring(hand,(0,.201,0),.054,.02,P.brass)
    rod(hand,(0,0,-.028),(0,0,.043),.171,P.brass,n=48,bevel=.012)
    rod(hand,(0,0,.043),(0,0,.054),.139,P.cream,n=56)
    ring(hand,(0,0,.057),.145,.012,P.gold)
    for j in range(12):
        a=tau*j/12
        box(hand,(.113*cos(a),.113*sin(a),.06),(.026,.008,.008),P.rail,0,(0,0,a))
    rod(hand,(0,0,.065),(0,.117,.068),.025,P.red,.003,n=8)
    rod(hand,(0,0,.061),(0,-.114,.067),.024,P.iron,.003,n=8)
    ball(hand,(0,0,.072),.019,P.brass,n=12)
    return dict(azimuth=26.,elevation=17.,coverage=.935,exposure=-.12,rim=.38)



def telescope():
    brass=material("Telescope brass","F5C578","9B592A",.88,.32,4.,.21)
    pale=material("Gilt meridian","FFE59F","C99256",.81,.31,6.,.16)
    wood=material("Polished mahogany","9A4324","491E12",.03,.38,7.,.31,"lacquer")
    cap=material("Cold bronze","39686B","123435",.62,.38,7.,.27,"lacquer")
    lens=material("Crown glass","1D949B","071825",.42,.19,1.6,.03,"lacquer")
    surface=lens.node_tree.nodes["Principled BSDF"]
    surface.inputs["Coat Weight"].default_value=.72
    surface.inputs["Coat Roughness"].default_value=.17
    root=obj("Transit telescope")
    # A survey tripod with paired mahogany spars and sliding brass-shod legs.
    for j in range(3):
        a=tau*j/3+.46
        top=V((.153*cos(a),.153*sin(a),1.44))
        base=V((1.074*cos(a),1.074*sin(a),.027))
        direction=(top-base).normalized()
        across=V((-sin(a),cos(a),0.))
        side=direction.cross(across)
        basis=Matrix((across,side,direction)).transposed().to_quaternion()
        shaft=obj("Extension leg",parent=root,pos=base,rot=basis)
        h=(top-base).length
        rod(shaft,(0,0,0),(0,0,.252),.013,P.silver,.065,bevel=.007)
        box(shaft,(0,0,.629),(.129,.119,.962),wood,.021)
        for z,w,d in [(0.205,.157,.105),(.44,.191,.121),(.683,.301,.123),(1.09,.293,.109),(h-.196,.281,.119)]:
            box(shaft,(0,0,z),(w,.149,d),brass,.014)
            for sign in (-1,1):
                ball(shaft,(0,sign*.083,z),.027,pale,n=12)
        for sign in (-1,1):
            box(shaft,(sign*.097,0,(h+.607)*.5),(.072,.122,h-.651),wood,.013)
            box(shaft,(sign*.119,-.066,(h+.629)*.5),(.013,.012,h-.724),P.bronze,.005)
        rod(shaft,(-.181,.0,h-.081),(.181,0,h-.081),.051,P.silver,bevel=.009)
        for sign in (-1,1):
            rod(shaft,(.152*sign,.0,h-.081),(.213*sign,0,h-.081),.076,brass,n=8,bevel=.008)
        p=base+(top-base)*.444
        rod(root,p,(0,0,.488),.029,P.brass)
    rod(root,(0,0,.448),(0,0,.509),.13,P.rail,bevel=.012)
    # Short spirit level, azimuth circle and a toothed sector for the altitude.
    lathe(root,[(.166,1.369),(.352,1.395),(.383,1.435),(.389,1.519),(.352,1.548),(.247,1.562),(.212,1.603),(.171,1.808)],cap,60)
    for z,r,s,m in [(1.412,.367,.022,brass),(1.496,.385,.019,pale),(1.553,.289,.035,brass),(1.606,.199,.024,brass)]:
        ring(root,(0,0,z),r,s,m,n=64)
    for i in range(64):
        a=tau*i/64
        box(root,(.391*cos(a),.391*sin(a),1.464),(.012,.013,.054 if not i%4 else .074),pale,.002,(0,0,a))
    for j in [0,1,2]:
        a=tau*j/3+.48
        rod(root,(.272*cos(a),.272*sin(a),1.525),(.449*cos(a),.449*sin(a),1.544),.032,P.brass)
        rod(root,(.417*cos(a),.417*sin(a),1.544),(.502*cos(a),.502*sin(a),1.558),.064,pale,n=14,bevel=.007)
    yoke=obj("Altitude cradle",parent=root,pos=(0,0,1.976),rot=(0,0,-.324))
    for sign in [-1,1]:
        s=sign
        ring(yoke,(0,s*.307,.0),.37,.038,brass,(pi*.5,0,0),n=72)
        rod(yoke,(-.035,.0,-.455),(.022,.283*s,.022),.098,cap,.092)
        rod(yoke,(0,s*.228,0),(0,s*.43,0),.169,P.rail,n=42,bevel=.009)
        rod(yoke,(0,s*.411,0),(0,s*.465,0),.147,brass,n=40,bevel=.012)
        ring(yoke,(0,.469*s,0),.114,.016,pale,(pi*.5,0,0))
        rod(yoke,(0,s*.449,0),(0,s*.526,0),.061,P.silver,n=6,bevel=.006)
        for j in range(3):
            a=(-.025+.666*j)*pi
            rod(yoke,(.122*cos(a),s*.328,.122*sin(a)),(.373*cos(a),s*.321,.373*sin(a)),.03,brass,.022,n=12)
        for i in range(34):
            a=pi*(i+.25)/34
            box(yoke,(.367*cos(a),s*.309,-.367*sin(a)),(.032,.094,.022),P.bronze,.003,(0,a,0))
    # The optical tube's local Z axis follows the optical axis, with local Y up.
    scope=obj("Objective",parent=yoke,rot=(0,pi*.5-.481,0))
    lathe(scope,[(.146,-1.37),(.164,-1.31),(.185,-1.246),(.225,-1.213),(.234,-.985),(.251,-.89),(.262,-.337),
                 (.284,-.241),(.301,.212),(.307,.414),(.341,.979),(.367,1.086),(.402,1.115),(.429,1.502),(.42,1.543)],brass,76)
    lathe(scope,[(.261,-.949),(.268,-.886),(.282,-.263),(.265,-.216)],wood,60)
    for z0,z1,r0,r1 in [(-1.256,-1.142,.211,.239),(-.231,.261,.307,.33),(.932,1.194,.379,.425)]:
        rod(scope,(0,0,z0),(0,0,z1),r0,cap,r1,n=68,bevel=.009)
    for z,r in [(-1.278,.20),(-1.153,.241),(-.98,.244),(-.898,.273),(-.313,.282),(-.265,.296),(-.168,.316),(.203,.331),
                (.271,.338),(.32,.324),(.876,.353),(.932,.381),(1.037,.418),(1.149,.43),(1.212,.428),(1.43,.435),(1.525,.441)]:
        ring(scope,(0,0,z),r,.024,pale if z not in [-.98,.32,1.43] else P.bronze,n=68)
    for a in [tau*j/24 for j in range(24)]:
        ball(scope,(.423*cos(a),.423*sin(a),1.117),.021,P.gold,n=10)
    for j in range(8):
        a=tau*j/8
        rod(scope,(.27*cos(a),.27*sin(a),-.881),(.285*cos(a),.285*sin(a),-.332),.009,P.bronze,n=8)
    rod(scope,(0,0,1.49),(0,0,1.544),.396,P.rail,n=76)
    ring(scope,(0,0,1.547),.382,.024,P.bronze,n=72)
    ball(scope,(0,0,1.551),(.363,.363,.081),lens,n=64)
    ring(scope,(0,0,1.578),.342,.015,P.black,n=64)
    # Drawtube, knurled focusing wheel and a small coaxial finder.
    lathe(scope,[(.121,-1.944),(.143,-1.919),(.139,-1.886),(.109,-1.83),(.101,-1.77),(.103,-1.63),(.144,-1.58),(.137,-1.34)],P.rail,46)
    for z,r in [(-1.917,.135),(-1.827,.101),(-1.744,.104),(-1.69,.10),(-1.61,.139),(-1.56,.141),(-1.395,.147)]:
        ring(scope,(0,0,z),r,.018,pale)
    rod(scope,(0,-.353,-1.168),(0,.0,-1.168),.052,P.rail)
    rod(scope,(0,-.399,-1.168),(0,-.294,-1.168),.116,brass,n=20,bevel=.009)
    for i in range(15):
        a=tau*i/15
        ball(scope,(.115*cos(a),-.344,-1.168+.115*sin(a)),(.012,.053,.014),pale,n=10)
    for z in [-.858,-.368]:
        rod(scope,(-.267,-.053,z),(-.482,-.053,z),.03,P.bronze)
        ring(scope,(-.443,-.053,z),.088,.018,brass)
    rod(scope,(-.443,-.053,-1.124),(-.443,-.053,-.166),.059,brass,.081,n=36)
    for z,r in [(-1.073,.063),(-1.013,.063),(-.348,.077),(-.196,.084)]:
        ring(scope,(-.443,-.053,z),r,.016,P.silver)
    rod(scope,(-.443,-.053,-.173),(-.443,-.053,-.157),.064,cap,n=32)
    return dict(azimuth=10.,elevation=12.,spin=-2.,coverage=.94,exposure=-.24,rim=.62)
