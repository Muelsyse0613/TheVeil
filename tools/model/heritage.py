"""Tianmu's North Line architecture, in game metres (+Y up; principal facade +Z).

All ornament is geometry, including leaded lights and dial markings. Small
mouldings share the same surfaces as their parent building. No runtime work
other than instancing the resulting glTF meshes is required.
"""
from forge import *

CREAM = 'd2bf98'
LIME = 'ab9a7e'
SOOT = '3c3932'
COPING = '827666'
DUST = '766959'
OXIDE = '39635e'
TEAL = '365756'
PATINA = '62877b'
FERRO = '243638'
OAK = '734e32'
OXBLOOD = '874232'
HEARTH = 'b66245'
GILT = 'e2b36c'
SHALE = '404e55'
VIRIDIAN = '21443e'
PANE = '435b61'
BLUE_GLASS = '68868a'
MIDNIGHT = '1e2b2d'


def _panel(m,x,y,z,w,h,c,k=PLAIN,shades=None,variation=0.):
    """Front-only trim or glass, in facade coordinates."""
    a,b=w*.5,h*.5
    m.face([(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z)],c,k,Z,shades,variation=variation)


def _stroke(m,a,b,z,w,c,k=PLAIN):
    """Flat enamel lines. Distance to the plane of the backing is explicit."""
    x,y=b[0]-a[0],b[1]-a[1]
    d=.5*w/hypot(x,y)
    dx,dy=-y*d,x*d
    m.face([(a[0]-dx,a[1]-dy,z),(b[0]-dx,b[1]-dy,z),
            (b[0]+dx,b[1]+dy,z),(a[0]+dx,a[1]+dy,z)],c,k,Z)


def _profile(m,x,y,z,r,h,n,c,k=PLAIN):
    """Thin solid disc with its visible side facing the street."""
    m.rod((x,y,z),(x,y,z+h),r,c,k,n)


def _hoop(m,x,y,z,r,t,c,k=METAL,n=24,start=0,end=TAU):
    for j in range(n):
        a=start+(end-start)*j/n
        b=start+(end-start)*(j+1)/n
        m.face([(x+cos(u)*v,y+sin(u)*v,z)
                for u,v in ((a,r),(b,r),(b,r-t),(a,r-t))],c,k,Z)


def _arc_band(m,x,y,z,r,t,d,c=CREAM,k=PLASTER,n=10,keys=False):
    """Half-round archivolt with a raised keystone and inner/outer soffits."""
    for j in range(n):
        cap=keys and j==n//2
        a=pi*(j+.013)/n
        b=pi*(j+.987)/n
        outer=r+t*(1.56 if cap else 1.)
        inner=r-(.22*t if cap else 0.)
        zf=z+d*(1.26 if cap else 1.)
        col=tint(c,(.94,1.03,1.,.99,1.05)[j%5])
        def pt(alpha,radius,depth):return (x+radius*cos(alpha),y+radius*sin(alpha),depth)
        p,q,s,u=pt(a,inner,zf),pt(b,inner,zf),pt(b,outer,zf),pt(a,outer,zf)
        m.face([p,q,s,u],col,k,Z)
        nrm=(cos((a+b)/2),sin((a+b)/2),0)
        m.face([p,pt(a,inner,z),pt(b,inner,z),q],tint(col,.78),k,scale(nrm,-1))
        m.face([s,pt(b,outer,z),pt(a,outer,z),u],col,k,nrm)
        if cap:
            m.face([p,u,pt(a,outer,z),pt(a,inner,z)],col,k,X)
            m.face([q,s,pt(b,outer,z),pt(b,inner,z)],col,k,(-1,0,0))


def _opening(m,width,height,r,sill,spring,brick=BRICK,lit=False,door=False,
             trim=CREAM,t=.079,count=8,large=False):
    """One bay. The surrounding brick skin is pierced, with recessed sash,
    fanlight, splayed stone reveal, archivolt and a small projecting sill."""
    z=-.083 if large else -.062
    shade=PANE if not lit else ('ffd18b' if large else 'f1b564')
    glass=WINDOW if lit else DARK_GLASS
    jamb=r+t
    world=m.point((0,sill,0))
    light_group=(world[0]*.427+world[1]*.524+world[2]*.619+.211)%.99+.004
    gap=width/2-r
    _panel(m,0,(height+spring)*.5,-.14,width,height-spring,SOOT)
    if sill>0:_panel(m,0,sill*.5,0,width,sill,brick,MASONRY)
    for s in (-1,1):
        _panel(m,s*(r+gap*.5),.5*(height+sill),0,gap,height-sill,brick,MASONRY)
        m.face([(s*r,sill,0),(s*r,spring,0),(s*r,spring,z),(s*r,sill,z)],LIME,PLASTER,(-s,0,0))
        m.box(s*(r+t*.47),(spring+sill)*.5,.022,t*.95,spring-sill,.064,trim,PLASTER)
        m.box(s*(r+t*.51),spring,.046,t*1.5,.093,.139,LIME,PLASTER)
        if large:
            m.box(s*(r+t*.51),spring-.06,.027,t*1.23,.04,.107,CREAM,PLASTER)
            m.box(s*(r+t*.51),sill+.068,.037,t*1.28,.14,.106,COPING,PLASTER)
    for j in range(count):
        a,b=j*pi/count,(j+1)*pi/count
        u=(r*cos(a),spring+r*sin(a),0)
        v=(r*cos(b),spring+r*sin(b),0)
        m.face([u,v,(v[0],height,0),(u[0],height,0)],brick,MASONRY,Z)
        m.face([u,v,(v[0],v[1],z),(u[0],u[1],z)],LIME,PLASTER,(-cos((a+b)/2),-sin((a+b)/2),0))
        m.face([(u[0],u[1],z),(v[0],v[1],z),(0,spring,z)],shade,glass,Z,(.66,.7,1.),variation=light_group)
    _arc_band(m,0,spring,-.007,r,t,.073,trim,PLASTER,count+1,True)
    _hoop(m,0,spring,z+.009,r,.024,FERRO,IRONWORK,count,0,pi)
    for a in ((pi/6,pi/3,pi/2,2*pi/3,5*pi/6) if large else (pi/4,pi/2,3*pi/4)):
        _stroke(m,(0,spring),(r*cos(a),spring+r*sin(a)),z+.014,.019,FERRO,IRONWORK)
    if large:_hoop(m,0,spring,z+.017,r*.41,.017,FERRO,IRONWORK,12,0,pi)
    pane=spring-sill
    m.box(0,sill-.028,.028,2*jamb+.051,.075,.181,trim,PLASTER)
    if not door and (r>.279 or large):
        m.box(0,sill-.084,.028,2*jamb-.042,.042,.132,LIME,PLASTER)
        for s in (-1,1):m.box(s*(r-.065),sill-.111,.047,.071,.115,.126,COPING,PLASTER)
    if door:
        _panel(m,0,(sill+spring)*.5,z,2*r,pane,OAK,TIMBER)
        for s in (-1,1):
            x=s*r*.47
            m.box(x,(sill+spring)*.5,z+.011,r*.9,pane,.037,VIRIDIAN,PAINTED)
            _panel(m,x,sill+.688*pane,z+.033,.72*r,.463*pane,'f8c473',WINDOW)
            _panel(m,x,sill+.219*pane,z+.034,.66*r,.292*pane,FERRO,IRONWORK)
            _panel(m,x,sill+.219*pane,z+.039,.588*r,.233*pane,TEAL,PAINTED)
            _panel(m,x,sill+.687*pane,z+.042,.034,.465*pane,FERRO,IRONWORK)
            _panel(m,x,sill+.704*pane,z+.045,.72*r,.033,FERRO,IRONWORK)
            m.box(s*.078,sill+.415*pane,z+.066,.036,.142,.052,GILT,BRASSWORK)
        m.box(0,sill+.072,.209,2*jamb+.06,.112,.429,BASALT,STONE)
        m.box(0,sill+.032,.383,2*jamb+.14,.064,.3,COPING,STONE)
    else:
        _panel(m,0,(spring+sill)*.5,z,2*r,pane,shade,glass,(1.,.94,.68,.74),variation=light_group)
        for j in range(3 if large else 1):
            _panel(m,(j-1)*r*.5 if large else 0,(sill+spring)*.5,z+.012,.032 if j==1 else .022,pane,FERRO,IRONWORK)
        for frac in ((.29,.63) if large else (.52,)):
            _panel(m,0,sill+pane*frac,z+.016,2*r,.029,FERRO,IRONWORK)
        for s in (-1,1):_panel(m,s*(r-.014),(sill+spring)*.5,z+.018,.027,pane,FERRO,IRONWORK)
        _panel(m,0,sill+.023,z+.016,r*2,.045,FERRO,IRONWORK)
    m.box(0,spring,z+.027,2*r,.048,.039,FERRO,IRONWORK)


def _quoin(m,x,z,y0,y1,w,depth,count):
    """Stacked corner stone with alternating headers."""
    for i in range(count):
        ht=(y1-y0)/count
        f=1. if i%2 else 1.32
        m.box(x,y0+(i+.5)*ht,z,w*f,ht-.012,depth*(2.32-f),tint(LIME,.88+.12*(i%2)),PLASTER)


def _frieze(m,x,y,z,w,step,depth=.123):
    count=max(2,round(w/step))
    for j in range(count):
        m.box(x+w*((j+.5)/count-.5),y,z,w*.54/count,.095,depth,CREAM,PLASTER,bottom=False)


def _rect_hip(m,y0,y1,w0,d0,w1,d1,c,k=ROOF,seams=0):
    """Pavilion roofs and curved mansards, with raised standing seams."""
    for side in (-1,1):
        for rot,a,b,u,v in [(0,w0,d0,w1,d1),(pi/2,d0,w0,d1,w1)]:
            with m.at(rot=rot):
                p,q=(-a/2,y0,side*b/2),(a/2,y0,side*b/2)
                s,t=(u/2,y1,side*v/2),(-u/2,y1,side*v/2)
                m.face([p,q,s,t],c,k,Y,(.69,.69,1.,1.))
                for j in range(seams):
                    mixval=(j+.5)/seams
                    a0=mix(p,q,mixval)
                    a1=mix(t,s,mixval)
                    m.beam(a0,a1,.021,tint(c,1.42),METAL,.025)
        for other in (-1,1):
            m.beam((w0*.5*side,y0,d0*.5*other),(w1*.5*side,y1,d1*.5*other),.061,PATINA,METAL)


def _dial(m):
    """Local origin at dial centre. The numerals are laid out radially."""
    _profile(m,0,0,0,1.093,.083,48,SOOT,IRONWORK)
    _profile(m,0,0,.081,1.038,.055,48,'946535',BRASSWORK)
    _profile(m,0,0,.134,.974,.041,48,MIDNIGHT,ENAMEL)
    _profile(m,0,0,.171,.904,.021,64,'f3d6a0',BEACON)
    _hoop(m,0,0,.14,1.017,.025,GILT,BRASSWORK,48)
    _hoop(m,0,0,.184,.951,.015,BRASS,BRASSWORK,48)
    _hoop(m,0,0,.195,.861,.012,SOOT,IRONWORK,48)
    _hoop(m,0,0,.196,.756,.022,FERRO,IRONWORK,48)
    _hoop(m,0,0,.197,.494,.021,FERRO,IRONWORK,48)
    _hoop(m,0,0,.198,.454,.012,'91612d',BRASSWORK,48)
    for j in range(60):
        a=j*pi/30
        def at(w,h):
            return w*cos(a)+h*sin(a), h*cos(a)-w*sin(a)
        _stroke(m,at(0,.768 if j%5==0 else .805),at(0,.871),.20,
                .048 if j%5==0 else .017,INK,ENAMEL)
        if j%5:continue
        text=('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')[j//5]
        for idx,letter in enumerate(text):
            x=(idx-.5*(len(text)-1))*.087
            for sign in (-1,1):
                if letter=='I':
                    if sign==1:continue
                    _stroke(m,at(x,.531),at(x,.72),.209,.031,INK,ENAMEL)
                    _stroke(m,at(x-.032,.716),at(x+.032,.716),.21,.018,INK,ENAMEL)
                    _stroke(m,at(x-.029,.538),at(x+.029,.538),.21,.016,INK,ENAMEL)
                else:
                    _stroke(m,at(x-.037*sign if letter=='X' else x,.532),at(x+.037*sign,.72),.209,.023,INK,ENAMEL)
        x,y=at(0,.979)
        _panel(m,x,y,.148,.031,.031,'f5d293',BRASSWORK)
    for a,length,width,z in [(-.905,.516,.135,.237),(1.06,.814,.088,.25)]:
        def pos(w,h):return (w*cos(a)+h*sin(a),h*cos(a)-w*sin(a),z)
        m.face([pos(-width*.15,-.223),pos(width*.15,-.223),pos(width*.21,length*.72),pos(-width*.21,length*.72)],INK,IRONWORK,Z)
        m.face([pos(-width*.57,length*.63),pos(0,length*.39),pos(width*.57,length*.63),pos(0,length)],MIDNIGHT,IRONWORK,Z)
        m.face([pos(-width*.22,length*.63),pos(0,length*.49),pos(width*.22,length*.63),pos(0,length*.79)],BRASS,BRASSWORK,Z)
    _profile(m,0,0,.222,.094,.064,14,INK,IRONWORK)
    _profile(m,0,0,.286,.061,.031,12,GILT,BRASSWORK)


def _porthole(m,x,y,z,r,lit=False):
    _profile(m,x,y,z,r,.058,20,CREAM,PLASTER)
    _profile(m,x,y,z+.055,r*.79,.025,20,FERRO,IRONWORK)
    _profile(m,x,y,z+.081,r*.67,.012,20,LIT if lit else PANE,WINDOW if lit else DARK_GLASS)
    for j in range(4):
        a=j*pi/4; dx=cos(a)*r*.67; dy=sin(a)*r*.67
        _stroke(m,(x-dx,y-dy),(x+dx,y+dy),z+.096,.019,IRON,IRONWORK)
    _hoop(m,x,y,z+.097,r*.31,.011,FERRO,IRONWORK,12)


def _pinnacle(m,x,y,z,size=1.):
    with m.at(x,y,z,size=size):
        m.box(0,.059,0,.238,.118,.238,LIME,PLASTER)
        m.cyl(0,.118,0,.122,.207,OXIDE,ROOF,8,.047)
        m.cyl(0,.316,0,.047,.058,BRASS,BRASSWORK,8,.079,False)
        m.cyl(0,.374,0,.079,.101,GILT,BRASSWORK,8,.038)
        m.cyl(0,.475,0,.039,.259,IRON,IRONWORK,7,.009)


def _stack(m,x,y,z,h,w=.57,d=.45,c=BRICK,pots=2):
    m.box(x,y+h*.5,z,w,h,d,c,MASONRY,.72)
    m.box(x,y+h-.218,z,w+.048,.074,d+.048,tint(c,.71),MASONRY)
    m.box(x,y+h-.051,z,w+.1,.11,d+.1,COPING,PLASTER)
    for i in range(pots):
        xx=x+((i+.5)/pots-.5)*w
        r=min(.103,.4*w/pots)
        m.cyl(xx,y+h,z,r,.28,tint(c,.93),MASONRY,8,r*.83,False)
        m.cyl(xx,y+h+.24,z,r,.068,HEARTH,MASONRY,8)
        m.cyl(xx,y+h+.31,z,r*.77,.008,SOOT,IRONWORK,8)


def _tower(m):
    """Red brick clock tower, stacked orders, lantern, bell and wind vane."""
    m.box(0,3.721,0,2.36,7.44,2.36,OXBLOOD,MASONRY,.64)
    m.box(0,.179,0,2.94,.358,2.94,COPING,STONE)
    for rot in (0,pi,pi/2,-pi/2):
        with m.at(0,0,0,rot):
            # Tall lower door and archivolt. The lateral bays abut the wings.
            if rot in (0,pi):
                with m.at(0,0,1.37):
                    _opening(m,2.57,2.48,.724,.17,1.57,OXBLOOD,True,True,CREAM,.135,12,True)
            else:
                _panel(m,0,1.32,1.37,2.57,2.37,OXBLOOD,MASONRY)
            for j in (-1,0,1):
                with m.at(j*.793,3.038,1.37):
                    _opening(m,.794,1.56,.239,.189,1.075,BRICK,j!=1,False,CREAM,.077)
            m.box(0,2.739,1.367,2.48,.53,.116,OXBLOOD,MASONRY)
            if rot in (0,pi):
                # For the projected station-name inscription.
                m.box(0,2.766,1.489,2.35,.438,.17,BRASS,BRASSWORK)
                m.box(0,2.766,1.579,2.282,.362,.038,'16332f',ENAMEL)
                for s in (-1,1):
                    _panel(m,1.071*s,2.766,1.606,.042,.042,GILT,BRASSWORK)
            _panel(m,0,6.119,1.37,2.51,2.842,OXBLOOD,MASONRY)
            with m.at(0,6.14,1.368):
                _dial(m)
            for s in (-1,1):
                for y in (5.183,7.096):
                    m.box(1.02*s,y,1.41,.282,.278,.127,LIME,PLASTER)
                    _profile(m,1.02*s,y,1.473,.108,.02,8,CREAM,PLASTER)
                    _profile(m,1.02*s,y,1.491,.059,.035,8,'8a6a45',BRASSWORK)
            _frieze(m,0,7.327,1.407,2.64,.171)
            m.box(0,4.624,1.394,2.491,.097,.185,LIME,PLASTER)
            m.box(0,4.779,1.417,2.58,.109,.144,LIME,PLASTER)
            for j in range(9):
                m.box((j-4)*.285,4.696,1.397,.136,.115,.188,COPING,PLASTER)
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=1.29*sx,1.29*sz
            m.box(x,3.81,z,.32,7.44,.32,OXBLOOD,MASONRY)
            _quoin(m,x,z,.38,2.42,.329,.329,8)
            m.box(x,3.687,z,.25,1.93,.406,CREAM,PLASTER)
            m.box(x,3.687,z,.406,1.93,.25,CREAM,PLASTER)
            m.cyl(x,4.782,z,.184,2.552,'bdab89',PLASTER,10,.151)
            for py,d in [(2.441,.174),(2.936,.146),(4.502,.133),(4.897,.15),(7.227,.203)]:
                m.box(x,py,z,.385,d,.385,LIME,PLASTER)
    for py,w,d,c,k in ((.39,2.942,.16,LIME,PLASTER),(2.448,2.967,.121,LIME,PLASTER),
                       (3.017,3.018,.093,LIME,PLASTER),(4.844,3.021,.103,COPING,PLASTER),
                       (7.433,3.122,.144,CREAM,PLASTER),(7.541,3.26,.135,OXIDE,METAL),
                       (7.632,3.317,.076,BRASS,BRASSWORK)):
        m.box(0,py,0,w,d,w,c,k)
    # Elongated bell-shaped copper roof. A break in pitch throws a coloured rim.
    grades=((7.67,3.39),(7.878,2.728),(8.362,2.044),(9.118,1.263),(9.236,1.087))
    for (y,a),(yt,b) in zip(grades,grades[1:]):
        _rect_hip(m,y,yt,a,a,b,b,OXIDE,ROOF,5)
    for sx in (-1,1):
        for sz in (-1,1):_pinnacle(m,1.439*sx,7.683,1.439*sz,1.23)
    for j in range(4):
        with m.at(rot=j*pi/2):
            m.box(0,7.975,1.096,.54,.609,.693,PATINA,ROOF)
            _porthole(m,0,8.03,1.439,.243)
            with m.at(0,8.27,1.178,pi/2):
                m.roof(0,0,0,.781,.244,.746,OXIDE)
    m.box(0,9.236,0,1.228,.143,1.228,OXIDE,METAL)
    m.box(0,9.319,0,1.136,.052,1.136,'87623e',BRASSWORK)
    for j in range(4):
        with m.at(rot=j*pi/2):
            for s in (-1,1):
                m.beam((s*.409,9.511,.405),(s*.129,9.844,.405),.043,'283b36',METAL)
                m.beam((s*.297,9.357,.478),(s*.297,9.532,.478),.021,BRASS,BRASSWORK)
            m.box(0,9.49,.479,.836,.026,.041,FERRO,IRONWORK)
    for sx in (-1,1):
        for sz in (-1,1):
            m.cyl(sx*.407,9.35,sz*.407,.061,.537,'253732',METAL,8)
            m.cyl(sx*.407,9.799,sz*.407,.061,.097,BRASS,BRASSWORK,8,.124)
    m.lathe(0,9.402,0,[(.0,.263),(.062,.214),(.184,.16),(.286,.138),(.356,.062)],BRASS,BRASSWORK,14)
    m.cyl(0,9.706,0,.046,.202,IRON,METAL,8)
    m.box(0,9.908,0,1.155,.113,1.155,OXIDE,METAL)
    _rect_hip(m,9.962,10.176,1.327,1.327,.644,.644,COPPER,ROOF,3)
    _rect_hip(m,10.176,10.654,.644,.644,.101,.101,OXIDE,ROOF,2)
    m.cyl(0,10.629,0,.086,.139,GILT,BRASSWORK,12,.114)
    m.cyl(0,10.763,0,.11,.107,BRASS,BRASSWORK,12,.045)
    m.cyl(0,10.87,0,.027,.783,FERRO,IRONWORK,8,.014)
    m.box(0,11.076,0,.674,.033,.039,BRASS,BRASSWORK)
    m.box(0,11.076,0,.039,.033,.674,BRASS,BRASSWORK)
    for s in (-1,1):
        m.face([(0,11.33,.013*s),(.603,11.25,.013*s),(.437,11.43,.013*s),
                (.61,11.562,.013*s),(.0,11.584,.013*s)],'993c29',PLAIN,(0,0,s))


def _station_wing(m):
    # Body of a booking hall. Leave enough depth for the reveals in both skins.
    m.box(0,1.77,0,2.94,3.416,2.855,BRICK,MASONRY)
    for rot in (0,pi):
        with m.at(rot=rot):
            for j in (-1,0,1):
                with m.at(j*.952,.0,1.563):
                    _opening(m,.953,1.98,.309,.425,1.376,BRICK,j!=0,trim=LIME,t=.081)
                with m.at(j*.952,1.98,1.563):
                    _opening(m,.953,1.508,.292,.224,.993,HEARTH,j!=1,trim=CREAM,t=.072)
            _frieze(m,0,3.38,1.61,2.85,.195)
            for j in (-.476,.476):
                m.box(j,1.726,1.617,.115,3.35,.181,tint(OXBLOOD,1.12),MASONRY)
                m.box(j,1.044,1.693,.073,1.296,.04,LIME,PLASTER)
            # Drain head, gutter and copper downpipe.
            m.cyl(1.221,.112,1.73,.048,3.33,'3b5049',METAL,8)
            m.cyl(1.221,3.33,1.73,.069,.143,PATINA,METAL,8,.125)
            for y in (.424,1.136,2.378,3.096):
                m.box(1.221,y,1.683,.136,.053,.213,FERRO,IRONWORK)
    for y,h,w,d,c,k in ((.19,.38,2.878,3.327,COPING,STONE),(.395,.097,2.878,3.38,LIME,PLASTER),
                         (1.929,.119,2.844,3.331,LIME,PLASTER),(2.02,.046,2.83,3.282,LIME,PLASTER),
                         (3.477,.119,2.874,3.38,CREAM,PLASTER),(3.588,.114,2.835,3.519,OXIDE,METAL)):
        m.box(0,y,0,w,h,d,c,k)
    m.roof(0,3.66,0,2.911,1.136,3.62,'43645e')
    for j in range(8):
        x=(j-3.5)*.341
        for s in (-1,1):
            m.beam((x,3.69,1.819*s),(x,4.81,0),.033,PATINA,METAL,.041)
    # Brass ridge cocks, short roof lanterns and a slate apex.
    for s in (-1,1):
        with m.at(.0,3.904,.798*s,0 if s==1 else pi):
            m.box(0,.233,0,1.,.54,.767,FERRO,IRONWORK)
            m.box(0,.347,.404,.88,.239,.045,BLUE_GLASS,DARK_GLASS)
            for j in (-1.,0.,1.):m.box(j*.233,.36,.441,.03,.246,.042,FERRO,IRONWORK)
            m.roof(0,.505,0,1.163,.17,.952,OXIDE,.194)
    for j in range(8):
        x=(j-3.5)*.353
        m.box(x,4.968,0,.034,.382,.042,IRON,IRONWORK)
        if j in (0,7):m.cyl(x,5.12,0,.046,.153,BRASS,BRASSWORK,8,.016)
    m.box(0,5.047,0,2.5,.045,.048,IRON,IRONWORK)
    _stack(m,-.825,3.85,-.72,1.496,.433,.424,HEARTH)


def _station_pavilion(m):
    m.box(0,1.928,0,1.781,3.82,3.672,HEARTH,MASONRY)
    for a in (0.,pi):
        with m.at(rot=a):
            with m.at(0,0,2.035):
                _opening(m,2.08,2.028,.462,.15,1.34,BRICK,True,True,CREAM,.103,10,True)
            with m.at(0,2.026,2.035):
                _opening(m,2.08,1.86,.484,.198,1.089,BRICK,True,False,LIME,.109,12,True)
            m.face([(-1.064,3.881,2.034),(1.064,3.881,2.034),(0,5.253,2.034)],HEARTH,MASONRY,Z)
            m.box(0,4.025,2.077,1.613,.129,.152,CREAM,PLASTER)
            _porthole(m,0,4.444,2.04,.272,True)
            for s in (-1,1):
                m.beam((s*1.173,3.852,2.092),(0,5.262,2.092),.132,CREAM,PLASTER)
                m.beam((s*.745,4.052,2.072),(0,5.016,2.072),.054,COPING,PLASTER)
                _pinnacle(m,1.034*s,3.922,2.004,.84)
            _pinnacle(m,0,5.243,2.076,.82)
        with m.at(rot=a+pi/2):
            for j in (-1,0,1):
                with m.at(j*1.343,0,1.025):
                    _opening(m,1.344,2.015,.393,.424,1.426,BRICK,j!=1,t=.083,large=True)
                with m.at(j*1.343,2.013,1.025):
                    _opening(m,1.344,1.852,.369,.246,1.104,HEARTH,j==0,t=.091,large=True)
            for j in (-1,1):
                m.box(j*.679,1.982,1.033,.196,3.79,.176,OXBLOOD,MASONRY)
                m.box(j*.679,3.704,1.105,.282,.192,.126,LIME,PLASTER)
                m.box(j*.679,.562,1.097,.286,.146,.122,CREAM,PLASTER)
            _frieze(m,0,3.774,1.103,3.862,.223)
    for x in (-.95,.95):
        for z in (-1.96,1.96):
            _quoin(m,x,z,.311,3.835,.265,.26,13)
    for py,h,w,d,c,k in ((.12,.24,2.259,4.237,COPING,STONE),(.316,.11,2.268,4.259,LIME,PLASTER),
                         (2.02,.107,2.232,4.26,CREAM,PLASTER),(3.885,.103,2.284,4.321,LIME,PLASTER)):
        m.box(0,py,0,w,h,d,c,k)
    # Roof faces are set in just behind the projecting stone gables.
    for s in (-1,1):
        m.face([(s*1.164,3.956,-2.034),(s*1.164,3.956,2.034),(0,5.251,2.034),(0,5.251,-2.034)],COPPER,ROOF,Y)
        for j in range(11):
            z=(j-5)*.374
            m.beam((1.164*s,3.97,z),(0,5.263,z),.043,PATINA,METAL)
        m.box(s*1.165,3.946,0,.099,.101,4.097,OXIDE,METAL)
    m.box(0,5.278,0,.147,.118,4.138,OXIDE,METAL)
    _stack(m,.247,4.604,-.83,1.061,.454,.794,HEARTH,2)


def _gaslight(m,x,y,z,scale_factor=.95):
    with m.at(x,y,z,size=scale_factor):
        m.cyl(0,-.176,0,.015,.178,IRON,IRONWORK,6)
        m.cyl(0,-.243,0,.119,.068,OXIDE,METAL,8,.022)
        m.cyl(0,-.433,0,.083,.191,'fac686',LAMP,6,.093)
        m.cyl(0,-.46,0,.065,.049,IRON,IRONWORK,8,.094)
        m.cyl(0,-.512,0,.012,.063,BRASS,BRASSWORK,6,.047)


def _canopy(m):
    # Cast iron columns and filigree arch braces.
    xline=(-5.989,-3.949,-1.564,1.564,3.949,5.989)
    for x in xline:
        m.cyl(x,.027,3.226,.056,1.945,FERRO,IRONWORK,9,.043)
        m.cyl(x,.019,3.226,.123,.071,IRON,IRONWORK,8)
        m.cyl(x,.084,3.226,.094,.341,TEAL,METAL,8,.077)
        for y,r in ((.426,.092),(1.463,.077),(1.923,.091)):
            m.cyl(x,y,3.226,r,.067,OXIDE,METAL,8,r*.94)
        m.box(x,1.962,2.69,.119,.117,1.633,FERRO,IRONWORK)
        m.beam((x,1.344,3.226),(x,1.918,2.584),.044,TEAL,METAL)
    for a,b in zip(xline,xline[1:]):
        x=(a+b)/2
        for side in (-1,1):
            xx=a if side==1 else b
            # Swept supports have a circular casting filling the spandrel.
            prev=(xx,1.438,3.226)
            for j in range(1,7):
                t=.5*pi*j/6
                dst=(xx+side*.658*(1-cos(t)),1.438+.517*sin(t),3.226)
                m.beam(prev,dst,.049,TEAL,METAL)
                prev=dst
            _hoop(m,xx+side*.204,1.816,3.251,.143,.024,TEAL,METAL,14)
            m.beam((xx+.2*side,1.719,3.233),(xx+.2*side,1.912,3.233),.022,IRON,METAL)
        _gaslight(m,x,1.933,3.224)
    m.box(0,2.008,3.219,12.77,.128,.135,VIRIDIAN,METAL)
    m.box(0,1.948,3.244,12.76,.032,.122,BRASS,BRASSWORK)
    # The pitched iron-and-glass shelter is a separate structure, not a trim
    # line extruded from the station wall. Sky-facing panes are set into ribs.
    for i in range(30):
        x=-6.389+.426*i
        for row,s in enumerate((1,-1)):
            color=tint(BLUE_GLASS,(.72,.8,.84,.77,.81,.72,.87)[(i+row)%7])
            m.face([(x,2.084,2.682+s*.828),(x+.425,2.084,2.682+s*.828),
                    (x+.425,2.344,2.682),(x,2.344,2.682)],color,DARK_GLASS,Y,(.72,.72,1.,1.))
            m.beam((x,2.095,2.682+s*.827),(x,2.363,2.682),.042,TEAL,METAL,.048)
        if i%3==0:m.beam((x,2.039,1.861),(x,2.039,3.491),.052,IRON,IRONWORK)
    for z,h,w,color in ((3.51,2.087,.084,OXIDE),(2.682,2.36,.083,PATINA),
                        (1.854,2.083,.065,OXIDE),(3.12,2.226,.024,STEEL),(2.24,2.223,.024,STEEL)):
        m.box(0,h,z,12.882,w,w*1.48,color,METAL)
    for s in (-1,1):
        m.beam((6.385,2.089,2.682+s*.827),(6.385,2.358,2.682),.054,IRON,METAL)
    for j in range(64):
        x=(j-31.5)*.198
        m.face([(x-.069,2.079,3.515),(x+.069,2.079,3.515),(x,1.969,3.515)],TEAL,METAL,Z)
    # Suspended numbered track boards with gilt borders.
    for s in (-1,1):
        x=s*4.864
        m.box(x,1.891,3.334,.65,.082,.08,OXIDE,METAL)
        for r in (-1,1):m.box(x+r*.214,1.813,3.335,.022,.229,.022,IRON,METAL)
        m.box(x,1.581,3.339,.618,.352,.063,BRASS,BRASSWORK)
        _panel(m,x,1.581,3.376,.572,.313,FERRO,ENAMEL)
        _panel(m,x,1.581,3.38,.061,.223,CREAM,ENAMEL)
        _panel(m,x,1.474,3.38,.179,.032,CREAM,ENAMEL)
        _stroke(m,(x-.082,1.633),(x,1.686),3.383,.033,CREAM,ENAMEL)
    for s in (-1,1):
        x=s*2.908
        for t in (-1,1):
            m.box(x+t*.41,.24,2.137,.066,.33,.294,IRON,IRONWORK)
            m.beam((x+t*.41,.234,2.059),(x+t*.41,.678,1.966),.045,IRON,IRONWORK)
        for j in range(3):
            m.box(x,.377,2.087+j*.093,1.119,.051,.082,OAK,TIMBER)
        for j in range(2):m.box(x,.493+j*.113,2.043-j*.031,1.117,.081,.04,OAK,TIMBER)
    # Rear carriage entrance and its smaller iron hood.
    for s in (-1,1):
        m.cyl(1.204*s,.083,-2.648,.046,1.805,TEAL,METAL,7)
        m.beam((1.204*s,1.257,-2.648),(1.204*s,1.852,-1.951),.042,FERRO,IRONWORK)
    with m.at(0,1.938,-2.167):
        m.roof(0,0,0,3.163,.387,1.361,OXIDE,.532)
    for x in (-.686,0,.686):_gaslight(m,x,1.877,-2.614,.74)


# Local +Z label anchors for the station forecourt and platform.
STATION_SIGN = ((0,2.766,2.145),0,1.945,.298)


def station():
    m=Mesh('station')
    m.box(0,.101,0,12.274,.202,4.389,'716a60',STONE)
    for x in (-2.816,2.816):
        with m.at(x,0,0):
            _station_wing(m)
    for x in (-5.134,5.134):
        with m.at(x,0,0):
            _station_pavilion(m)
    with m.at(0,0,.527):
        _tower(m)
    _canopy(m)
    return m


def _ring_deck(m,y,inside,outside,thickness,color,k,n=48):
    def pt(i,radius,dy=0.):
        a=TAU*i/n
        return radius*sin(a),y+dy,radius*cos(a)
    for i in range(n):
        a=pt(i,inside);b=pt(i,outside);c=pt(i+1,outside);d=pt(i+1,inside)
        e=pt(i,inside,-thickness);f=pt(i,outside,-thickness)
        g=pt(i+1,outside,-thickness);h=pt(i+1,inside,-thickness)
        m.face([a,b,c,d],color,k,Y)
        m.face([e,f,g,h],tint(color,.65),k,(0,-1,0))
        normal=add(a,d)
        normal=(normal[0],0,normal[2])
        m.face([b,c,g,f],tint(color,.9),k,normal)
        m.face([a,d,h,e],tint(color,.72),k,scale(normal,-1))


def _roundhouse(m):
    # Hexadecagonal lower drum. Sides are planar so ashlar reveals have depth.
    m.cyl(0,0,0,3.458,.104,COPING,STONE,48)
    m.cyl(0,.098,0,3.364,.249,'796c5b',STONE,48)
    m.cyl(0,.318,0,3.21,.152,LIME,PLASTER,48)
    m.cyl(0,.422,0,2.78,2.183,BRICK,MASONRY,32)
    radius=2.932
    width=2*radius*math.tan(pi/16)
    for i in range(16):
        with m.at(rot=i*pi/8):
            if i==0:
                m.box(0,1.357,2.913,1.449,2.019,.484,'974f39',MASONRY)
                with m.at(0,.396,3.267):
                    _opening(m,1.476,1.96,.446,.016,1.169,BRICK,True,True,CREAM,.119,12,True)
                for x in (-.679,.679):
                    m.box(x,1.352,3.246,.21,1.836,.223,'b79770',PLASTER)
                    m.box(x,2.21,3.272,.283,.179,.289,CREAM,PLASTER)
                    m.cyl(x,.449,3.354,.11,1.709,TEAL,METAL,10,.076)
                    m.cyl(x,2.012,3.354,.082,.152,BRASS,BRASSWORK,10,.143)
                m.box(0,2.355,3.215,1.706,.143,.531,LIME,PLASTER)
                m.box(0,2.442,3.215,1.801,.057,.711,OXIDE,METAL)
                for t in range(5):
                    z=3.548+.091*t
                    m.box(0,.221-.042*t,z,1.477+.066*t,.442-.084*t,.175,COPING,STONE)
                for side in (-1,1):
                    for t in (0,4):
                        m.cyl(side*.736,.38-.078*t,3.539+.094*t,.026,.532,FERRO,METAL,7)
                        m.cyl(side*.736,.881-.078*t,3.539+.094*t,.047,.067,BRASS,BRASSWORK,7)
                    m.beam((side*.736,.884,3.527),(side*.736,.543,3.941),.041,BRASS,BRASSWORK)
            else:
                with m.at(0,.431,radius):
                    _opening(m,width+.003,1.979,.306,.328,1.424,'a9583b',
                             i%4 in (0,1),False,LIME,.089,10,True)
            x=width*.496
            m.box(x,1.407,radius-.009,.177,2.013,.156,'b08e6c',PLASTER)
            for y,h,w in ((.552,.173,.26),(.731,.086,.244),(1.862,.084,.207),(2.224,.225,.262)):
                m.box(x,y,radius+.018,w,h,.201,CREAM,PLASTER)
            if i%4==2:
                m.cyl(-.449,.448,3.076,.044,1.956,OXIDE,METAL,8)
                for t in (.861,1.76):m.cyl(-.449,t,3.076,.068,.069,BRASS,BRASSWORK,8)
            # Deep brackets for the iron observing gallery.
            if i!=0:
                for side in (-1,1):
                    x=side*.461
                    m.beam((x,2.046,3.033),(x,2.562,3.564),.066,TEAL,METAL)
                    m.box(x,2.54,3.277,.107,.102,.702,FERRO,IRONWORK)
    m.cyl(0,2.341,0,3.107,.126,LIME,PLASTER,48)
    m.cyl(0,2.46,0,3.201,.132,FERRO,IRONWORK,48)
    _ring_deck(m,2.633,2.971,3.645,.091,'5c5e55',IRONWORK)
    m.cyl(0,2.58,0,3.05,.806,TEAL,METAL,64)
    for y,h,r,col,k in [(2.642,.069,3.116,OXIDE,ROOF),(2.739,.039,3.095,BRASS,BRASSWORK),
                         (2.953,.062,3.113,BRASS,BRASSWORK),(3.044,.046,3.146,IRON,IRONWORK),
                         (3.235,.071,3.176,FERRO,METAL),(3.311,.069,3.216,BRASS,BRASSWORK),
                         (3.393,.054,3.178,PATINA,ROOF)]:
        m.cyl(0,y,0,r,h,col,k,64,caps=False)
    for j in range(96):
        with m.at(rot=j*TAU/96):
            m.box(0,3.164,3.115,.111,.161,.153,tint(BRASS,1.03 if j%3 else .83),BRASSWORK)
            if j%2==0:
                m.box(0,2.849,3.042,.059,.223,.117,'82583a',METAL)
                m.box(0,2.852,3.117,.048,.047,.038,BRASS,BRASSWORK)
            if j%3==0:
                m.cyl(0,2.593,3.573,.022,.639,TEAL,METAL,6)
                m.cyl(0,3.216,3.573,.034,.053,BRASS,BRASSWORK,7)
        if j%2==0:
            for y,w,color,k in ((2.886,.029,TEAL,METAL),(3.192,.045,BRASS,BRASSWORK)):
                m.beam((3.573*sin(TAU*j/96),y,3.573*cos(TAU*j/96)),
                       (3.573*sin(TAU*(j+2)/96),y,3.573*cos(TAU*(j+2)/96)),w,color,k)
    # Spaced gallery lamps, earthed lightning rod and weather instruments.
    for i in (1,3,5,7):
        with m.at(rot=i*pi/4):
            m.cyl(0,3.157,3.553,.046,.403,FERRO,METAL,7)
            m.cyl(0,3.513,3.553,.089,.186,LIT,LAMP,7,.103)
            m.cyl(0,3.684,3.553,.151,.156,OXIDE,ROOF,7,.019)
    with m.at(rot=pi*.61):
        m.cyl(0,2.63,3.376,.043,2.531,BRASS,BRASSWORK,9,.024)
        m.cyl(0,5.123,3.376,.074,.148,IRON,IRONWORK,10)
        for j in range(3):
            with m.at(0,5.19,3.376,TAU*j/3):
                m.box(.199,0,0,.389,.027,.024,BRASS,BRASSWORK)
                m.rod((.382,0,-.093),(.382,0,.047),.025,OXIDE,METAL,9,.104)
        m.cyl(0,5.236,3.376,.021,.327,IRON,METAL,7,.009)
        for s in (-1,1):m.beam((0,4.63,3.376),(.515*s,3.18,3.526),.017,IRON,IRONWORK)


def _copper_shutters(m):
    # A true slit cut in a sphere. The plane x=±slit is shared by the rails
    # and rotating dome, so the shutters have real thickness even from above.
    base=3.389
    radius=3.074
    slit=.482
    a0=math.asin(slit/radius)
    steps=27
    bands=40
    for sign in (-1,1):
        def node(j,i,r=radius):
            polar=a0+(pi/2-a0)*j/steps
            a=math.acos(min(1.,slit/(radius*sin(polar))))*(i*2/bands-1)
            return (sign*r*sin(polar)*cos(a),base+r*cos(polar),r*sin(polar)*sin(a))
        for j in range(steps):
            for i in range(bands):
                p,q,r,s=node(j,i),node(j,i+1),node(j+1,i+1),node(j+1,i)
                color=tint(('477d71','43776d','558275','477c70','527f73')[(i//2+sign)%5],
                           (.87,.95,1.01,.93,1.06)[(j//3+(i//2)*3)%5])
                n=sub(p,(0,base,0))
                if j==0:m.face([p,r,s],color,ROOF,n)
                else:m.face([p,q,r,s],color,ROOF,n)
                if j%4==3:
                    pp,qq=node(j,i,radius+.012),node(j,i+1,radius+.012)
                    m.face([pp,qq,mix(qq,node(j+1,i+1,radius+.012),.082),
                            mix(pp,node(j+1,i,radius+.012),.082)],'739284',METAL,n)
                if j>0 and i%4==2:
                    p0=node(j,i,radius+.012);q0=node(j+1,i,radius+.012)
                    a=unit(sub(node(j,i+1),p));b=unit(sub(node(j+1,i+1),s))
                    peak=node(j,i,radius+.05);tip=node(j+1,i,radius+.05)
                    for d in (-1,1):
                        m.face([add(p0,scale(a,.026*d)),peak,tip,add(q0,scale(b,.026*d))],
                               '78a08a' if d==1 else OXIDE,METAL,n)
        # Twin brass guides attached to the exposed shutter edges.
        def edge(a,x,r):
            return (sign*x,base+cos(a)*r,sin(a)*r)
        inner_radius=sqrt(radius*radius-slit*slit)
        for j in range(68):
            a=((j/68)-.5)*pi;b=(((j+1)/68)-.5)*pi
            outward=(0,cos(a),sin(a))
            m.face([edge(a,slit,inner_radius+.04),edge(b,slit,inner_radius+.04),
                    edge(b,slit,inner_radius-.169),edge(a,slit,inner_radius-.169)],FERRO,IRONWORK,(-sign,0,0))
            for x,w,d,c,k in ((.459,.073,.048,'ab7941',BRASSWORK),(.559,.061,.103,TEAL,METAL),
                              (.633,.052,.062,BRASS,BRASSWORK)):
                m.face([edge(a,x,inner_radius+d),edge(b,x,inner_radius+d),
                        edge(b,x+w,inner_radius+d),edge(a,x+w,inner_radius+d)],c,k,outward)
                m.face([edge(a,x,inner_radius+d),edge(b,x,inner_radius+d),
                        edge(b,x,inner_radius-.03),edge(a,x,inner_radius-.03)],tint(c,.78),k,(-sign,0,0))
            if j%2==0:
                m.beam(edge(a,.696,inner_radius+.041),edge(b-.013,.696,inner_radius+.041),.048,OXIDE,METAL)
                m.beam(edge(a,.466,inner_radius+.063),edge(a,.531,inner_radius+.063),.024,GILT,BRASSWORK)
    # Inner shutter tracks shade the underside but leave the middle open.
    for sign in (-1,1):
        for i in range(26):
            a=pi*(i/26-.5);b=pi*((i+1)/26-.5)
            def rail(theta,x,r):return (sign*x,base+cos(theta)*r,sin(theta)*r)
            n=(0,cos(a),sin(a))
            m.face([rail(a,.289,2.714),rail(a,.647,2.714),rail(b,.647,2.714),rail(b,.289,2.714)],MIDNIGHT,IRONWORK,n)
            m.face([rail(a,.289,2.714),rail(a,.289,2.245),rail(b,.289,2.245),rail(b,.289,2.714)],FERRO,IRONWORK,(-sign,0,0))
        m.box(sign*.234,3.519,2.951,.456,.205,.187,TEAL,METAL)
        m.box(sign*.258,3.622,2.953,.462,.054,.228,BRASS,BRASSWORK)


def _refractor(m):
    # Local coordinate frame along the tube, with +v towards the upper finder.
    origin=(0,3.585,0)
    axis=unit((0,.636,1))
    up=unit((0,1,-.636))
    def pos(t,u=0.,v=0.):
        return add(add(add(origin,scale(axis,t)),scale(X,u)),scale(up,v))
    def piece(t1,t2,r,c,k,n=24,r2=None):
        m.rod(pos(t1),pos(t2),r,c,k,n,r2)
    m.cyl(0,3.187,0,.398,.773,IRON,IRONWORK,20,.253)
    m.rod((-.386,3.729,.27),(.386,3.729,.27),.325,BRASS,BRASSWORK,20)
    for sign in (-1,1):
        m.beam((sign*.213,3.492,1.884),pos(2.25,sign*.22,-.083),.108,FERRO,IRONWORK)
        m.beam((sign*.421,3.472,2.773),pos(2.25,sign*.22,-.083),.072,BRASS,BRASSWORK)
    piece(.0,2.807,.23,OXIDE,METAL,24,.284)
    piece(2.624,3.342,.301,'915832',BRASSWORK,28,.275)
    piece(3.302,4.352,.286,'ac7b45',BRASSWORK,28,.333)
    piece(4.24,4.878,.382,FERRO,METAL,32,.391)
    for a,b,r,c,k in ((1.813,.103,.296,BRASS,BRASSWORK),(2.282,.169,.334,TEAL,METAL),
                      (2.741,.072,.322,GILT,BRASSWORK),(3.053,.036,.331,BRASS,BRASSWORK),
                      (3.19,.092,.347,VIRIDIAN,IRONWORK),(3.312,.113,.364,FERRO,METAL),
                      (3.44,.061,.344,GILT,BRASSWORK),(3.781,.034,.337,BRASS,BRASSWORK),
                      (4.079,.048,.347,BRASS,BRASSWORK),(4.193,.086,.391,BRASS,BRASSWORK),
                      (4.297,.029,.406,BRASS,BRASSWORK),(4.627,.042,.397,BRASS,BRASSWORK),
                      (4.782,.109,.423,GILT,BRASSWORK),(4.887,.033,.401,FERRO,METAL)):
        piece(a,a+b,r,c,k,28)
    # Recessed objective lens, with graded rings instead of a flat end cap.
    for j in range(6):
        t=4.922+j*.004
        piece(t,t+.005,.351-j*.051,blend('10272f','386b77',j/7),ALLOY,28)
    for i in range(14):
        a=TAU*i/14;u=.374*cos(a);v=.374*sin(a)
        m.rod(pos(4.917,u,v),pos(4.935,u,v),.014,BRASS,BRASSWORK,6)
        if i%2==0:m.rod(pos(3.244,.318*cos(a),.318*sin(a)),pos(4.217,.332*cos(a),.332*sin(a)),.011,'efbf73',BRASSWORK,6)
    # Finder, fine focus wheel and bronze rack.
    for x in (3.273,4.094):
        m.beam(pos(x,.212,.173),pos(x,.253,.417),.044,IRON,IRONWORK)
    m.rod(pos(3.117,.258,.386),pos(4.523,.258,.386),.043,BRASS,BRASSWORK,12,.064)
    m.rod(pos(4.432,.258,.386),pos(4.544,.258,.386),.086,TEAL,METAL,12)
    m.rod(pos(4.542,.258,.386),pos(4.552,.258,.386),.066,'264550',ALLOY,12)
    for s in (-1,1):
        m.rod(pos(3.647,.26*s),pos(3.647,.415*s),.036,BRASS,BRASSWORK,8)
        m.rod(pos(3.647,.386*s),pos(3.647,.437*s),.098,BRASS,BRASSWORK,12)


def dome():
    m=Mesh('dome')
    _roundhouse(m)
    _copper_shutters(m)
    _refractor(m)
    return m


# Buildings in the quayside terraces have narrower profiles and shorter floors
# than the public buildings. Sashes are set inside modelled stone or timber cases.
def _sash(m,x,y,z,w,h,lit=False,trim=LIME,divisions=1,cap=1,style=0):
    k=WINDOW if lit else DARK_GLASS
    c='f3bf76' if lit else PANE
    edge=SOOT if style==2 else FERRO
    # Deep sill and four corners to avoid flat black backplates.
    loc=m.point((x,y,z))
    group=(loc[0]*.573+loc[1]*.362+loc[2]*.243+.039)%.99+.003
    _panel(m,x,y,z+.023,w,h,c,k,(.93,.87,.74,.66),group)
    for s in (-1,1):
        m.face([(x+s*w/2,y-h/2,z+.022),(x+s*w/2,y+h/2,z+.022),
                (x+s*(w/2+.021),y+h/2,z+.065),(x+s*(w/2+.021),y-h/2,z+.065)],
                tint(trim,.62),PLASTER,(-s,0,.1))
        _panel(m,x+s*(w/2-.012),y,z+.028,.025,h,edge,IRONWORK)
        _panel(m,x,y+s*(h/2-.012),z+.028,w,.025,edge,IRONWORK)
        if style==1:
            m.box(x+s*(w/2+.043),y,z+.051,.066,h+.029,.081,trim,PLASTER)
        elif style==2:
            m.box(x+s*(w/2+.057),y,z+.051,.094,h+.021,.074,trim,TIMBER)
        else:_panel(m,x+s*(w/2+.027),y,z+.066,.043,h+.015,trim,PLASTER)
    if divisions:
        for i in range(divisions):
            _panel(m,x+w*((i+1)/(divisions+1)-.5),y,z+.034,.024,h,edge,IRONWORK)
    _panel(m,x,y+h*.091,z+.036,w,.031,edge,IRONWORK)
    if style==1 and h>.66:
        _panel(m,x,y-h*.219,z+.041,w,.014,edge,IRONWORK)
    if cap:
        m.box(x,y+h/2+.043,z+.056,w+.169,.087,.126,trim,PLASTER,bottom=False)
        if cap==2:
            m.box(x,y+h/2+.093,z+.056,w+.22,.044,.162,tint(trim,1.12),PLASTER,bottom=False)
            m.box(x,y+h/2+.052,z+.103,.094,.146,.097,LIME,PLASTER)
        m.box(x,y-h/2-.036,z+.044,w+.163,.069,.165,LIME,PLASTER)
    else:
        _panel(m,x,y-h/2,z+.054,w+.073,.059,trim,PLASTER)
        _panel(m,x,y+h/2,z+.057,w+.074,.051,trim,PLASTER)


def _door(m,x,z,paint=VIRIDIAN,canopy=False,trim=LIME):
    y=.121
    m.box(x,.063,z+.135,.789,.126,.344,COPING,STONE)
    m.box(x,.039,z+.314,.911,.078,.213,LIME,STONE)
    m.box(x,.694,z+.034,.615,1.168,.089,paint,PAINTED)
    _panel(m,x,1.126,z+.087,.504,.196,'ffd3a7',WINDOW)
    _panel(m,x,1.126,z+.09,.032,.196,FERRO,IRONWORK)
    for s in (-1,1):
        xx=x+s*.127
        for y,h in ((.343,.26),(.76,.374)):
            _panel(m,xx,y,z+.083,.185,h,SOOT,IRONWORK)
            _panel(m,xx,y,z+.089,.143,h-.048,tint(paint,1.42),PAINTED)
        m.box(x+s*.344,.706,z+.059,.086,1.158,.119,trim,PLASTER)
        m.box(x+s*.344,1.256,z+.065,.116,.098,.142,LIME,PLASTER)
    m.box(x,.502,z+.092,.185,.041,.026,BRASS,BRASSWORK)
    _profile(m,x+.193,.621,z+.089,.029,.036,7,GILT,BRASSWORK)
    m.box(x,1.323,z+.069,.847,.09,.146,trim,PLASTER)
    if canopy:
        m.box(x,1.387,z+.293,.916,.061,.624,OXIDE,ROOF)
        for s in (-1,1):
            m.beam((x+.36*s,1.071,z+.124),(x+.36*s,1.36,z+.504),.048,TEAL,METAL)


def _oriel(m,x,y,z,w,h,paint=TEAL,lit=True):
    """Three-sided bay, set into the masonry, with lead-covered cap."""
    with m.at(x,y,z):
        front=.327*w
        back=.5*w
        depth=.264*w
        shape=[(-back,-.023),(-front,depth),(front,depth),(back,-.023)]
        for (l,p),(r,q) in zip(shape,shape[1:]):
            dist=hypot(r-l,q-p)
            with m.at((r+l)*.5,0,(p+q)*.5,-atan2(q-p,r-l)):
                m.box(0,h*.49,-.03,dist+.046,h*.98,.083,paint,PAINTED)
                _sash(m,0,h*.568,.014,dist-.086,h*.718,lit,LIME,int(dist>.54),0,0)
                m.box(-dist*.5,h*.5,.069,.062,h,.079,LIME,PLASTER)
                for t in (.05,.174,.945):
                    m.box(0,h*t,.061,dist+.054,.056,.097,tint(paint,1.24),METAL)
        m.face([(a,h,b) for a,b in shape],OXIDE,ROOF,Y)
        for (l,p),(r,q) in zip(shape,shape[1:]):
            m.face([(l,h,p),(r,h,q),(r*.87,h+.083,q*.773),(l*.87,h+.083,p*.773)],OXIDE,ROOF,Y)
        m.face([(a*.87,h+.083,b*.773) for a,b in shape],PATINA,ROOF,Y)


def _balcony(m,x,y,z,w,paint=TEAL):
    m.box(x,y,z+.241,w,.097,.529,COPING,PLASTER)
    m.box(x,y+.477,z+.479,w+.027,.045,.052,paint,METAL)
    m.box(x,y+.186,z+.479,w,.028,.036,paint,METAL)
    for i in range(round(w/.118)+1):
        xx=x+w*(i/round(w/.118)-.5)
        m.box(xx,y+.254,z+.479,.022,.408,.029,paint,METAL)
    for s in (-1,1):
        xx=x+s*(w*.5-.094)
        m.beam((xx,y-.281,z+.016),(xx,y-.044,z+.447),.054,FERRO,IRONWORK)
        m.box(xx+s*.094,y+.483,z+.264,.045,.056,.496,paint,METAL)


def _shop(m,z,paint,cloth,store):
    # Shop window with stained kickboard, transom, sign fascia and hanging tablet.
    for x in (-.968,.968):
        m.box(x,.708,z+.046,1.071,1.241,.138,paint,PAINTED)
        _sash(m,x,.748,z+.118,.882,.829,True,LIME,2,0,2)
        _panel(m,x,.196,z+.119,.862,.141,tint(paint,1.37),PAINTED)
        _panel(m,x,.196,z+.124,.784,.102,tint(paint,.84),PAINTED)
        for s in (-1,1):m.box(x+s*.517,.708,z+.122,.077,1.387,.147,tint(paint,.72),PAINTED)
        m.box(x,.315,z+.208,1.066,.071,.257,paint,TIMBER)
    _door(m,0,z+.03,paint,False,trim=paint)
    m.box(0,1.354,z+.102,3.149,.239,.196,paint,PAINTED)
    for sy in (-1,1):m.box(0,1.354+.099*sy,z+.208,3.18,.026,.063,'bb9561',BRASSWORK)
    for xx in (-1.124,0,1.124):
        _panel(m,xx,1.357,z+.208,.363,.109,'39261f',ENAMEL)
        for j in range(3):_panel(m,xx+(j-1)*.105,1.356,z+.216,.038,.066,'baa16f',BRASSWORK)
    for s in (-1,1):
        m.box(.571*s,1.358,z+.218,.583,.014,.046,BRASS,BRASSWORK)
    if cloth:
        for x in (-.958,.958):
            for j in range(7):
                a=x+(j-3.5)*.15
                c=cloth if j%2==0 else 'd8c69e'
                m.face([(a,1.251,z+.164),(a+.149,1.251,z+.164),
                        (a+.149,1.074,z+.696),(a,1.074,z+.696)],c,PLAIN,Y)
                m.face([(a,1.077,z+.693),(a+.149,1.077,z+.693),(a+.149,1.011,z+.693),
                        (a+.074,.976,z+.693),(a,1.011,z+.693)],tint(c,.87),PLAIN,Z)
            for s in (-1,1):
                m.beam((x+s*.514,.961,z+.188),(x+s*.514,1.069,z+.701),.023,FERRO,IRONWORK)
    sx=1.426 if store%2 else -1.426
    m.box(sx,1.709,z+.448,.048,.037,.967,FERRO,IRONWORK)
    m.beam((sx,1.949,z+.031),(sx,1.722,z+.553),.03,FERRO,IRONWORK)
    for s in (-1,1):
        m.box(sx,1.572,z+.63+s*.144,.021,.291,.023,BRASS,BRASSWORK)
    with m.at(sx,1.29,z+.631,pi/2):
        _profile(m,0,0,-.034,.245,.068,12,BRASS,BRASSWORK)
        for s in (-1,1):
            _profile(m,0,0,.044*s,.216,.013*s,12,paint,ENAMEL)
            m.face([(-.12,0,.067*s),(0,.145,.067*s),(.12,0,.067*s),(0,-.145,.067*s)],GILT,BRASSWORK,(0,0,s))


def _loft(m,x,y,z,col,roundel=False):
    with m.at(x,y,z):
        m.box(0,.243,-.352,.678,.49,.741,col,MASONRY)
        if roundel:
            _porthole(m,0,.261,.019,.181)
        else:
            _sash(m,0,.249,.021,.398,.342,False,LIME,1,0)
        with m.at(0,.489,-.328,pi/2):
            m.roof(0,0,0,.924,.258,.825,OXIDE)
        for s in (-1,1):m.beam((s*.404,.485,.139),(0,.746,.139),.056,LIME,PLASTER)


def _row_lights(m,x,a,b,width,n,iron=FERRO):
    """Glazed panels on a pitched roof. a and b are the sill and head (y,z)."""
    ya,za=a
    yb,zb=b
    def corner(u,t,dy):
        return (x+u,ya+(yb-ya)*t+dy,za+(zb-za)*t)
    for i in range(n):
        k=width*(i/n-.5)
        m.face([corner(k,0,0),corner(k+width/n,0,0),corner(k+width/n,1,0),corner(k,1,0)],
               tint(BLUE_GLASS,.78+.11*(i%3)),DARK_GLASS,Y,(.74,.69,.94,1.))
    for i in range(n+1):
        k=width*(i/n-.5)
        m.beam(corner(k,0,.012),corner(k,1,.012),.031,iron,METAL,.041)
    for t in (0.,.487,1.):
        if t==1. and zb==0. and za<0.:continue  # shared crown of the roof lantern
        m.beam(corner(-width*.5,t,.013),corner(width*.5,t,.013),.032,iron,METAL)


def _terraced_cottage(m,w,d,c,brick):
    # The two neighbouring houses share brick firebreaks with stone saddles.
    # Flashings follow the barge, stopping water short of the dormer cheeks.
    z=d*.5+.138
    m.roof(0,0,0,w-.081,1.043,z*2,c,k=SLATES)
    for x in (-.758,.716):
        _loft(m,x,.197,d*.42,brick)
    for s in (-1,1):
        x=s*(w*.5+.018)
        with m.at(x,0,0,pi*.5*s):
            for k in (-1,1):
                m.face([(-z,.0,.077*k),(z,.0,.077*k),(0,1.172,.077*k)],
                       brick,MASONRY,(0,0,k),(.68,.72,1.))
                m.beam((k*(z+.015),.027,0),(0,1.179,0),.201,COPING,STONE,.075)
                m.beam((k*(z+.007),.071,0),(0,1.207,0),.168,LIME,PLASTER,.034)
            _panel(m,0,.53,.079,.383,.31,'72402d',MASONRY)
            _stroke(m,(-.13,.439),(.13,.629),.086,.032,IRON,IRONWORK)
            _stroke(m,(-.13,.629),(.13,.439),.086,.032,IRON,IRONWORK)
        m.box(0,-.012,s*z,w+.089,.078,.089,FERRO,IRONWORK)
    for k in range(9):
        m.box((k-4)*.32,1.084,0,.298,.063,.145,tint('7e5941',1-.124*(k%2)),MASONRY, bottom=False)
    _row_lights(m,.36,(.269,-1.018),(.83,-.309),.791,3)


def _counting_house(m,w,d,c,brick):
    # The leaded roof lantern lights a narrow internal stairwell between the
    # front and back offices. The two dormers sit below its zinc curb.
    _rect_hip(m,0,.917,w+.149,d+.289,w-.516,d-1.093,c,SLATES)
    _rect_hip(m,.917,1.002,w-.515,d-1.092,w-.862,.687,SOOT,METAL)
    m.box(0,.932,0,w-.406,.072,d-1.014,'59645c',METAL)
    m.box(0,1.001,0,w-.788,.061,.707,'625e55',METAL)
    for x in (-.777,.777):
        _loft(m,x,.078,d*.5+.064,brick)
    with m.at(0,0,0,pi):
        for x in (-.747,.746):
            _row_lights(m,x,(.284,1.111),(.775,.748),.562,2)
    for s in (-1,1):
        m.box(0,.011,s*(d*.5+.129),w+.113,.052,.082,FERRO,METAL)
        _row_lights(m,.0,(1.058,s*.29),(1.267,.0),1.613,6,TEAL)
        m.box(0,1.043,s*.296,1.729,.099,.04,FERRO,METAL)
        u=s*.823
        m.face([(u,1.041,-.313),(u,1.041,.313),(u,1.275,0)],
               OXIDE,METAL,(s,0,0))
        m.box(u,1.041,0,.048,.087,.633,TEAL,METAL)
    m.box(0,1.272,0,1.769,.047,.069,'9d8760',BRASSWORK)
    for s in (-1,1):
        # Narrow ridge finials at the end of the glazed vents.
        m.cyl(s*.858,1.221,0,.043,.154,FERRO,IRONWORK,6,.028)
        m.cyl(s*.858,1.374,0,.051,.094,'937449',BRASSWORK,6,.006)


def _cross_gables(m,w,d,c,brick):
    # Queen Anne revival. A shallower subsidiary gable interrupts the western
    # slope, with a glazed opening above the old chimney breast.
    with m.at(rot=pi/2):
        m.roof(0,0,0,d+.282,1.184,w+.185,c,k=SLATES)
    half=w*.5+.095
    centre=-.382
    span=.784
    for s in (-1,1):
        with m.at(0,0,s*(d*.5+.16),0 if s==1 else pi):
            m.face([(-w*.542,-.038,0),(w*.542,-.038,0),(0,1.206,0)],
                   brick,MASONRY,Z)
            for sign in (-1,1):
                m.beam((sign*(w*.5+.129),-.045,.027),(0,1.202,.027),.102,LIME,PLASTER)
                m.beam((sign*(w*.5+.133),-.084,.061),(0,1.148,.061),.041,COPING,PLASTER)
                x=sign*(w*.5-.131)
                m.box(x,.098,.024,.267,.362,.162,brick,MASONRY)
                m.box(x,.288,.024,.302,.069,.193,LIME,PLASTER)
                _stroke(m,(sign*.417,.247),(sign*.771,.247),.011,.052,CREAM,PLASTER)
                _stroke(m,(sign*.418,.387),(sign*.616,.387),.011,.047,CREAM,PLASTER)
            _porthole(m,0,.475,.018,.279,False)
            _pinnacle(m,0,1.152,.031,.728)
            m.box(0,.016,.017,w+.093,.11,.105,CREAM,PLASTER)
    # The valleys meet the main roof at the actual intersection of its pitch.
    ridge=.863
    apex=(-half*(1-ridge/1.184),ridge,centre)
    tip=(-half+.019,ridge,centre)
    for s in (-1,1):
        foot=(-half,0,centre+span*s)
        m.face([tip,foot,apex],tint(c,.91 if s<0 else 1.05),SLATES,Y)
        m.beam(foot,apex,.056,'506766',METAL,.045)
    m.beam(tip,apex,.091,'775744',MASONRY)
    with m.at(-half+.019,0,centre,-pi/2):
        m.face([(-span,0,0),(span,0,0),(0,ridge,0)],brick,MASONRY,Z)
        for s in (-1,1):
            m.beam((span*s,0,.015),(0,ridge,.015),.083,LIME,PLASTER,.069)
        _sash(m,0,.297,.012,.418,.329,False,LIME,1,0)
    with m.at(rot=pi/2):
        _row_lights(m,-.784,(.318,1.223),(.851,.479),.518,2,'444a48')


def _bow_parapet(m,w,d,c,brick):
    # A London butterfly roof: two inward pitches drain into a sunken lead
    # valley. Low parapets screen it from the street. The original single
    # round-light dormer serves a small stair door on the roof.
    half=d*.5
    for s in (-1,1):
        m.face([(-w*.5,.343,s*half),(w*.5,.343,s*half),(w*.5,.064,0),(-w*.5,.064,0)],
               c,SLATES,Y,(.97,.98,.74,.71))
        for j in range(7):
            x=(j-3)*.432
            m.beam((x,.355,s*half),(x,.07,.0),.024,'5c5d53',METAL)
        m.box(0,.183,s*half,w+.079,.408,.133,brick,PLASTER)
        m.box(0,.395,s*half,w+.145,.095,.197,LIME,PLASTER)
        m.box(0,.421,s*half,w+.157,.032,.211,CREAM,PLASTER)
        with m.at(w*.5*s,0,0,s*pi/2):
            m.box(0,.219,0,d+.119,.472,.138,tint(brick,.879),PLASTER)
            m.box(0,.477,0,d+.184,.078,.185,COPING,STONE)
            for x in (-.916,.916):
                m.box(x,.264,.032,.184,.529,.189,brick,PLASTER)
                m.box(x,.529,.025,.253,.084,.201,LIME,PLASTER)
    m.box(0,.078,0,w,.063,.165,'536062',METAL)
    m.box(0,.3,.845,.889,.531,.676,brick,PLASTER)
    _loft(m,0,.401,half+.046,brick,True)
    # A short wrought-iron walk guards the drying yard at the rear.
    for dx in (-1.331,1.331):
        m.box(dx,.325,-.356,.066,.553,.126,FERRO,IRONWORK)
    for j in range(16):
        x=(j-7.5)*.173
        m.box(x,.58,-half,.024,.313,.027,FERRO,IRONWORK)
    for y in (.554,.744):
        m.box(0,y,-half,w-.493,.042,.044,'49544e',METAL)
    for s in (-1,1):
        x=.981*s
        m.box(x,.342,half+.057,.791,.071,.113,'baac90',PLASTER)
        m.box(x,.191,half+.067,.694,.152,.032,tint(brick,.687),PLASTER)
    _row_lights(m,.418,(.196,-.392),(.349,-1.037),.734,3)


def _glass_atelier(m,w,d,c,brick):
    # An upper workshop. A bank of roof lights on each pitch flanks an
    # opening monitor, with rendered masonry around the louvres at each end.
    half=d*.5+.134
    edge=w*.5+.062
    for s in (-1,1):
        m.face([(-edge,.0,s*half),(edge,.0,s*half),(edge,.754,s*.365),(-edge,.754,s*.365)],
               c,SLATES,Y,(.76,.71,.97,1.))
        m.box(0,.0,s*half,w+.175,.097,.082,FERRO,IRONWORK)
        _row_lights(m,-.102,(.134,s*1.24),(.736,s*.421),2.381,8,TEAL)
        m.box(0,.898,s*.364,2*edge,.322,.081,FERRO,IRONWORK)
        for i in range(3):
            m.box(0,.813+i*.076,s*.408,2*edge+.05,.034,.067,'57716b',METAL)
        for i in range(-3,4):
            m.box(i*.529,.903,s*.437,.047,.272,.054,TEAL,METAL)
        with m.at(edge*s,0,0,s*pi/2):
            m.face([(-half,0,0),(half,0,0),(.365,.755,0),(-.365,.755,0)],brick,MASONRY,Z)
            m.box(0,.911,-.044,.77,.359,.091,brick,MASONRY)
            for k in (-1,1):
                m.beam((half*k,0,.016),(.371*k,.763,.016),.072,LIME,PLASTER)
            _sash(m,0,.462,.021,.632,.401,False,LIME,2,0)
            for i in range(3):
                _panel(m,0,.793+i*.082,.031,.515,.053,FERRO,IRONWORK)
    m.roof(0,1.092,0,w+.146,.201,.997,'445754',k=METAL)


def _corner_shop(m,w,d,c,brick):
    # The round window of this corner shop is the central light of a
    # projecting, octagonal watch bay. Its short flared cap is sheet copper.
    _rect_hip(m,0,.843,w+.169,d+.297,w-1.179,d-1.123,c,SLATES)
    _rect_hip(m,.843,1.056,w-1.179,d-1.123,w-1.717,.123,c,SLATES)
    m.box(0,1.064,0,w-1.667,.053,.142,'74685a',METAL)
    _loft(m,-.673,.094,d*.5+.084,brick,True)
    x,z=1.049,.998
    r=.563
    for i in range(8):
        a=i*pi/4
        with m.at(x,0,z,a):
            face=r*cos(pi/8)
            width=r*2*sin(pi/8)
            m.box(0,.342,face-.044,width+.017,.768,.095,brick,MASONRY)
            m.box(0,.035,face-.052,width+.069,.157,.145,LIME,PLASTER)
            m.box(0,.713,face-.053,width+.082,.098,.143,COPING,METAL)
            if i==0:_porthole(m,0,.419,face+.02,.168)
            elif i in (1,2,7):
                _sash(m,0,.423,face+.017,.235,.347,i==1,CREAM,1,0)
            if i in (0,1,2,7):
                m.box(width*.5,.401,face,.053,.611,.072,LIME,PLASTER)
            if i in (0,1,2):
                m.beam((0,-.256,face-.256),(0,.015,face-.017),.091,LIME,PLASTER)
    with m.at(x,0,z,pi/8):
        m.cyl(0,.721,0,.651,.092,FERRO,METAL,8)
        m.cyl(0,.813,0,.644,.189,'486b64',ROOF,8,.477,False)
        m.cyl(0,1.002,0,.477,.505,'3f6561',ROOF,8,.089,False)
        m.cyl(0,1.507,0,.107,.079,'916c41',BRASSWORK,8,.067)
        m.cyl(0,1.579,0,.043,.136,FERRO,IRONWORK,7,.009)
        for i in range(8):
            a=i*pi/4
            m.beam((.477*cos(a),1.002,.477*sin(a)),(.086*cos(a),1.507,.086*sin(a)),
                   .022,'6c8878',METAL)
    for s in (-1,1):
        m.box(0,-.017,s*(d*.5+.122),w+.131,.068,.067,FERRO,METAL)


def _warehouse_loft(m,w,d,c,brick):
    # Paired roofs share a lead gutter. A small jib projects from the
    # weatherboarded central lucam for lifting bales up from the pavement.
    depth=d*.5+.138
    for s in (-1,1):
        with m.at(s*w*.25,0,0,pi/2):
            m.roof(0,.146,0,depth*2,.786,w*.5+.098,c,k=SLATES)
        m.box(w*.5*s,.068,0,.131,.178,d+.248,brick,MASONRY)
        m.box(w*.5*s,.159,0,.174,.055,d+.297,FERRO,METAL)
        with m.at(0,0,s*depth,pi if s<0 else 0):
            m.box(0,.074,-.076,w+.056,.181,.172,brick,MASONRY)
            m.box(0,.114,.051,w+.084,.075,.104,'ba9977',PLASTER)
            for k in (-1,1):
                x=k*w*.25
                edge=w*.25+.069
                m.face([(x-edge,.114,.012),(x+edge,.114,.012),(x,.966,.012)],brick,MASONRY,Z)
                for sign in (-1,1):
                    m.beam((x+sign*edge,.121,.056),(x,.978,.056),.075,'b19675',PLASTER)
                _panel(m,x,.468,.026,.316,.294,'3f332a',TIMBER)
                for j in range(4):
                    _panel(m,x,.371+j*.069,.036,.293,.031,'796653',TIMBER)
                m.box(x,.967,.045,.129,.112,.159,'727268',STONE)
            m.box(0,.482,-.156,.807,.84,.524,OAK,TIMBER)
            for k in (-1,1):
                m.box(.381*k,.474,.127,.068,.854,.085,'4c3628',TIMBER)
                m.beam((.386*k,.283,.123),(.386*k,.889,.367),.053,'594333',TIMBER)
                m.box(.377*k,.649,-.501,.049,.531,.549,'654832',TIMBER)
            _sash(m,0,.408,.115,.529,.516,True,LIME,1,0)
            m.box(0,.786,.201,.117,.109,.608,OAK,TIMBER)
            m.box(0,.613,.487,.029,.371,.033,IRON,METAL)
            m.box(0,.451,.489,.144,.041,.039,'a2824f',BRASSWORK)
            m.box(0,.556,-.774,.812,.711,.074,'53402e',TIMBER)
            with m.at(0,0,-.817,pi):
                _panel(m,0,.707,0,.464,.309,'2c302d',IRONWORK)
                for j in range(4):
                    _panel(m,0,.608+j*.067,.014,.432,.036,'705744',TIMBER)
            with m.at(0,.911,-.219,pi/2):
                m.roof(0,0,0,1.167,.231,.916,'464b45',k=SLATES)
    m.box(0,.118,0,.124,.089,d+.083,'585b52',METAL)


def _coach_house(m,w,d,c,brick):
    # A deep double pitch over a hayloft. The two sashes share one long
    # timber cheek and lean-to roof above the carriage entrance.
    z=d*.5+.117
    half=w*.5+.073
    for s in (-1,1):
        for a,b,y0,y1 in ((z,.827,0,.778),(.827,0,.778,1.189)):
            m.face([(-half,y0,s*a),(half,y0,s*a),(half,y1,s*b),(-half,y1,s*b)],
                   c,SLATES,Y,(.741,.73,1.,.98))
            with m.at(s*half,0,0,s*pi/2):
                m.beam((a,y0,0),(b,y1,0),.071,'7f765e',TIMBER)
                m.beam((-a,y0,0),(-b,y1,0),.071,'7f765e',TIMBER)
        m.box(0,.778,s*.823,w+.176,.068,.079,'746151',METAL)
        m.box(0,.006,s*z,w+.125,.069,.086,OXIDE,METAL)
        with m.at(s*half,0,0,s*pi/2):
            m.face([(-z,0,-.01),(z,0,-.01),(.827,.778,-.01),(0,1.189,-.01),
                    (-.827,.778,-.01)],'684f39',TIMBER,Z)
            for j in range(-5,6):
                x=j*.189
                h=.754+(.837-abs(x))*(.47 if abs(x)<.837 else 1.64)
                _panel(m,x,h*.5,.002,.162,h,tint('805d41',.77+.157*(j%3)),TIMBER)
            for j in range(5):
                _panel(m,0,.327+j*.085,.013,.322,.061,SOOT,TIMBER)
            _panel(m,0,.064,.024,2.56,.097,FERRO,METAL)
    m.box(0,1.199,0,w+.172,.088,.099,'84543f',MASONRY)
    m.box(0,.448,1.013,2.254,.717,.579,'68523c',TIMBER)
    for j in range(-6,7):
        _panel(m,j*.172,.488,1.306,.151,.621,tint('785b42',.739+.103*(j%3)),TIMBER)
    for x in (-.758,.716):
        _sash(m,x,.478,1.32,.402,.358,False,LIME,1,0)
    for x in (-1.079,-.351,.326,1.079):
        m.box(x,.453,1.321,.068,.689,.061,'493628',TIMBER)
    for s in (-1,1):
        x=1.121*s
        m.face([(x,.768,1.313),(x,.836,1.313),(x,.962,.669),(x,.761,.669)],
               '68523c',TIMBER,(s,0,0))
    m.face([(-1.213,.824,1.419),(1.213,.824,1.419),(1.213,1.072,.211),(-1.213,1.072,.211)],
           '425351',METAL,Y)
    m.box(0,.799,1.418,2.415,.076,.084,'6b7264',METAL)
    for x in (-1.196,-.396,.396,1.196):
        m.beam((x,.823,1.418),(x,1.072,.211),.035,'718074',METAL)
    _row_lights(m,.131,(.806,-.806),(1.097,-.211),1.19,4)


def _flues(m,i,w,brick):
    # Valley and harbour smoke is positioned from the first chimney. Retain
    # its centre and rim height while varying the cross-section and pots.
    s=-1 if i%2 else 1
    x=s*(w*.5-.299)
    angle=pi/2 if i in (0,1,4,6) else 0.
    width=(.514,.695,.414,.496,.577,.383,.619,.451)[i]
    with m.at(x,.011,-.224,angle):
        _stack(m,0,0,0,1.386,width,.345 if angle else .401,brick,3 if i in (1,4,6) else 2)
        if i in (1,2,3,6):
            m.box(0,1.027,0,width+.057,.106,.454,tint(brick,.808),MASONRY)
        if i in (4,7):
            m.box(0,.879,0,width+.028,.069,.412,FERRO,IRONWORK)
    if i==0:
        _stack(m,-1.284,.013,.122,1.211,.422,.337,'793d31',2)
    elif i==1:
        _stack(m,1.228,.011,-.591,1.244,.322,.363,'6e392c',1)
    elif i==3:
        with m.at(1.23,.018,.131,pi*.5):
            _stack(m,0,0,0,.961,.679,.298,'825344',3)
    elif i==6:
        _stack(m,-1.139,.014,.492,1.013,.342,.298,'764231',1)


def _row_endwall(m,i,h,brick,side):
    """Fittings on the alley wall. Keep the sash line, air bricks and the
    projecting chimney breast of the original terrace clear."""
    if i in (0,2,6):
        # Pairs of iron tie plates lock the gable back to the floor joists.
        # Their orientation differs according to the timber behind the wall.
        for y in ((1.518,h-.321) if i!=6 else (1.522,2.674,h-.307)):
            m.box(.321,y,.094,.497,.074,.047,tint(brick,.656),MASONRY,bottom=False)
            for k in (-1,1):
                u=.115*k
                _stroke(m,(.321-u,y-.128),(.321+u,y+.128),.122,.033,FERRO,IRONWORK)
            _panel(m,.321,y,.128,.069,.063,'796b55',METAL)
        if i==0 and side==-1:
            # Low cast-iron coal chute with a hinged door and a small catch.
            m.box(.837,.352,.032,.474,.341,.077,'594a3b',METAL)
            _panel(m,.837,.353,.074,.379,.248,'2f3632',IRONWORK)
            _panel(m,.837,.412,.078,.194,.029,COPING,METAL)
            _panel(m,.837,.337,.082,.033,.143,'806947',METAL)
        elif i==2:
            for y in (.365,h-.331):
                m.box(-1.086,y,.041,.202,.148,.096,LIME,PLASTER)
            _panel(m,-1.086,h*.5,.037,.159,h-.594,tint(brick,.813),MASONRY)
        elif i==6:
            # Paired headers in the hoist house. Cast shoulders below the
            # heavy valley gutters carry their load down to the fire wall.
            for x in (-1.016,.847):
                m.box(x,h-.067,.041,.247,.209,.151,tint(brick,.848),MASONRY)
                m.box(x,h-.207,.055,.174,.112,.115,LIME,PLASTER)
            for y in (1.537,2.646):
                _panel(m,.762,y,.091,.321,.083,'502e24',MASONRY)
                _panel(m,.816,y+.099,.091,.403,.083,'9c5c42',MASONRY)
    if i in (1,3,5):
        # A shallow projecting surround, either glazed on the upper storeys
        # or closed in matching render where a party wall blocks the light.
        trim='b9956a' if i==5 else 'b8a587'
        for y in ((.852,2.113,3.23) if i!=5 else (.834,2.117)):
            x=.846
            colour=tint(brick,.734) if i==3 else '4c5a57'
            _panel(m,x,y,.017,.331,.621,colour,PLASTER if i==3 else DARK_GLASS)
            if i!=3:
                _panel(m,x,y,.028,.034,.628,FERRO,IRONWORK)
                _panel(m,x,y+.056,.03,.34,.044,FERRO,IRONWORK)
            for s in (-1,1):
                _panel(m,x+.192*s,y,.036,.052,.69,trim,PLASTER)
            m.box(x,y-.344,.061,.489,.069,.127,trim,STONE,bottom=False)
            if i==1:
                for sign in (-1,1):
                    _stroke(m,(x+.223*sign,y+.331),(x,y+.425),.041,.064,trim,PLASTER)
            else:
                _panel(m,x,y+.348,.034,.482,.073,trim,PLASTER)
        if i==3:
            # Coursed stucco at street height and a fluted upper pilaster.
            for j in range(8):
                _panel(m,.321,.279+j*.159,.089,.427,.133,tint('b09070',.966+.104*(j%2)),PLASTER)
            for j in (-1,0,1):
                _panel(m,.321+.121*j,2.573,.089,.043,1.861,'9a795c',PLASTER)
            for y in (1.546,h-.183):
                m.box(.321,y,.063,.537,.101,.125,CREAM,PLASTER)
        if i==5:
            # The shopfront turns the corner to meet the service entrance.
            for x in (-1.052,-.286):
                m.box(x,.79,.055,.099,1.342,.126,'214143',PAINTED)
                m.box(x,1.357,.06,.163,.141,.132,'597265',PAINTED)
            m.box(-.684,1.437,.049,.956,.124,.147,'285150',PAINTED)
            _panel(m,-.684,1.463,.127,.841,.023,'b19571',BRASSWORK)
            for j in range(5):
                _panel(m,.318,.903+j*.13,.089,.388,.086,
                       '83503a' if j%2 else 'ac7759',MASONRY)
    if i in (1,4,7):
        # Rainwater hopper, offsets and cast pipe collars in the alley.
        x=-.252 if i!=7 else -.247
        m.cyl(x,.168,.079,.037,h-.353,FERRO,METAL,6)
        for y in (.338,1.482,h-.448):
            m.box(x,y,.064,.108,.057,.125,'6a6257',METAL)
        m.cyl(x,h-.266,.066,.042,.145,'435651',METAL,6,.07)
        if i==4:
            for y in (.836,2.036):
                _panel(m,.314,y,.088,.389,.659,'653c2d',MASONRY)
                for k in range(6):
                    _panel(m,.313,y+.094*(k-2.5),.092,.313,.042,'272d2a',IRONWORK)
                m.box(.314,y+.337,.081,.451,.051,.106,'856a4f',STONE,bottom=False)
        if i==7:
            # Painted timber framing in the loft over the carriage entrance.
            for x in (.162,.487):
                m.box(x,2.105,.102,.064,1.103,.053,'564332',TIMBER)
            for y in (1.581,2.571):
                m.box(.327,y,.089,.536,.081,.079,'6a4f38',TIMBER)
            _stroke(m,(.16,1.624),(.48,2.516),.122,.063,'6c533e',TIMBER)
            _stroke(m,(.48,1.624),(.16,2.516),.123,.063,'5e4330',TIMBER)
            _panel(m,.322,.689,.088,.375,.527,'5e4633',TIMBER)
            for j in range(5):
                _panel(m,.179+.071*j,.681,.093,.053,.465,'89694d',TIMBER)


def _row_roof(m,i,y,w,d,c,brick):
    with m.at(y=y):
        (_terraced_cottage, _counting_house, _cross_gables, _bow_parapet,
         _glass_atelier, _corner_shop, _warehouse_loft, _coach_house)[i](m,w,d,c,brick)
        _flues(m,i,w,brick)
    for side in (-1,1):
        with m.at(w*.5*side,0,0,side*pi/2):
            _row_endwall(m,i,y,brick,side)


def house(i):
    i=int(i)%8
    m=Mesh('row%02d'%i)
    rng=random.Random(2121+i*73)
    brick=('974d38','7c4736','af6e50','c6a788','8d4f37','aa8163','87463c','a75536')[i]
    paint=('2c513f','205446','6a3028','403d34','28505a','244651','6c3327','344249')[i]
    roof=('414e55','35494a','55565b','604d45','4c5a5e','3b4649','385353','4c4746')[i]
    w=(3.16,3.262,3.096,3.238,3.212,3.149,3.046,3.138)[i]
    d=(2.363,2.31,2.45,2.327,2.504,2.345,2.304,2.488)[i]
    floors=(2,3,2,3,2,2,3,2)[i]
    base=1.536
    story=1.102 if i in (3,6) else 1.187
    h=base+(floors-1)*story+.103
    m.box(0,h*.5,0,w,h,d,brick,PLASTER if i==3 else MASONRY,.689,False)
    m.box(0,.112,0,w+.116,.224,d+.067,COPING,STONE)
    m.box(0,h-.084,0,w+.142,.126,d+.167,LIME,PLASTER)
    m.box(0,h-.149,0,w+.081,.062,d+.093,SOOT,IRONWORK)
    m.box(0,base-.043,0,w+.107,.088,d+.064,tint(LIME,.88),PLASTER)
    if floors==3:m.box(0,base+story-.035,0,w+.066,.057,d+.079,brick,MASONRY)
    for front,angle in ((True,0),(False,pi)):
        with m.at(0,0,d*.5*(1 if front else -1),angle):
            if front and i in (1,2,5,6):
                _shop(m,0,paint,{1:'973c28',5:'324a4a'}.get(i),i)
            elif front and i in (4,7):
                m.box(-.418,.659,.041,1.846,1.261,.135,paint,TIMBER)
                for j in range(8):
                    x=-1.249+j*.237
                    m.box(x,.682,.109,.036,1.237,.033,OAK,TIMBER)
                for side in (-1,1):
                    m.beam((-.416+side*.849,.128,.141),(-.416+side*.061,1.19,.141),.058,SOOT,METAL)
                    m.box(-.418+side*.086,.601,.147,.051,.136,.048,BRASS,BRASSWORK)
                m.box(-.411,1.307,.089,1.962,.143,.226,LIME,PLASTER)
                _door(m,1.026,0,paint)
            elif front:
                _door(m,-1.014,0,paint,canopy=i==0)
                _oriel(m,.508,.157,0,1.673,1.188,paint,i!=3)
            else:
                _door(m,.984,0,paint)
                for j in (-1,0):_sash(m,j*.983,.832,0,.593,.799,j==-1,LIME,1,1,0)
            for floor in range(floors-1):
                y=base+story*(floor+.492)
                cols=3 if not front or i not in (2,4,7) else 2
                width=.463 if cols==3 else .67
                for j in range(cols):
                    x=(j-(cols-1)*.5)*(.984 if cols==3 else 1.332)
                    if i==6 and front and floor==0 and j==1:
                        _oriel(m,0,y-.434,0,1.047,.876,TEAL,False)
                    else:
                        _sash(m,x,y,0,width,.646 if floor==1 else .737,rng.random()>.45,
                              CREAM if i in (0,1,2,3) else LIME,1 if cols==3 else 2,
                              2 if front and floor==0 else 1,int(front and floor==0))
                if front and floor==0 and i in (1,3):_balcony(m,0,base+.023,0,2.618,paint)
            if front:
                _frieze(m,0,h-.169,.064,w-.103,.223,.089)
            x=w*.5-.084
            m.cyl(x,.201,.098,.037,h-.207,FERRO,METAL,6)
            for y in (.481,1.422,h-.421):m.box(x,y,.093,.095,.046,.141,OXIDE,METAL)
            m.cyl(x,h-.206,.104,.047,.142,OXIDE,METAL,7,.081)
    for s in (-1,1):
        with m.at(w*.5*s,0,0,s*pi/2):
            # The lanes separating the terraces can expose either end wall.
            m.box(.321,h*.5,.036,.469,h,.094,tint(brick,.868),MASONRY)
            for j in range(floors):
                y=.879 if j==0 else base+story*(j-.51)
                _sash(m,-.684,y,.003,.387,.681,False,LIME,1,1,0)
                if i%2==0:
                    for k in range(4):
                        _panel(m,.849,y-.217+k*.054,.026,.292,.037,FERRO,IRONWORK)
            if i in (2,6):
                _quoin(m,.964,.023,.331,h-.23,.171,.136,floors*4)
    _row_roof(m,i,h,w,d,roof,brick)
    return m


# Goods depot and municipal heating equipment.
def _pipe(m,points,radius,color=BRASS,k=BRASSWORK,segments=9,turn=1.62,collars=False):
    """Sweep a circular pipe around tangent fillets. The tube has a parallel
    transported frame, so elbows do not twist, even out of the initial plane."""
    nodes=[points[0]]
    for a,b,c in zip(points,points[1:],points[2:]):
        v,w=unit(sub(a,b)),unit(sub(c,b))
        radius_bend=min(turn*radius,.42*math.dist(a,b),.42*math.dist(b,c))
        p,q=add(b,scale(v,radius_bend)),add(b,scale(w,radius_bend))
        for j in range(5):
            t=j*.25
            nodes.append(mix(mix(p,b,t),mix(b,q,t),t))
        if collars:
            for p1,direction in ((p,v),(q,w)):
                m.rod(p1,add(p1,scale(direction,.55*radius)),1.31*radius,FERRO,METAL,segments)
    nodes.append(points[-1])
    u=None
    for i,center in enumerate(nodes):
        n=unit(sub(nodes[min(i+1,len(nodes)-1)],center))
        v=unit(sub(center,nodes[max(i-1,0)]))
        normal=unit(add(n,v))
        if u is None:u=unit(cross(normal,Y if abs(normal[1])<.96 else X))
        u=unit(sub(u,scale(normal,dot(normal,u))))
        b=unit(cross(normal,u))
        ring=[]
        for j in range(segments):
            theta=TAU*j/segments
            a=add(scale(u,radius*cos(theta)),scale(b,radius*sin(theta)))
            ring.append(add(center,a))
        if i:
            for j in range(segments):
                normal=add(sub(ring[j],center),sub(ring[j-1],center))
                m.face([last[j-1],last[j],ring[j],ring[j-1]],color,k,normal)
        last=ring


def _sliding_door(m,w,h,paint=OAK):
    m.box(0,h*.5,.023,w,h,.047,FERRO,IRONWORK)
    for s in (-1,1):
        with m.at(s*w*.246,.0,.047):
            m.box(0,h*.5,.018,w*.479,h-.058,.07,paint,TIMBER)
            for j in range(6):
                _panel(m,(j-2.5)*.075*w,h*.5,.055,w*.068,h-.093,
                    tint(paint,(.84,.97,.75,.89,1.08,.96)[j]),TIMBER)
            for x in [-w*.213,w*.213]:
                m.box(x,h*.5,.069,.048,h-.013,.044,tint(paint,.73),TIMBER)
            for y in (.098,h*.5,h-.098):
                m.box(0,y,.066,w*.484,.073,.051,IRON,IRONWORK)
            for y,d in [(.139,h*.481),(h-.139,h*.522)]:
                m.beam((s*w*.187,y,.062),(-s*w*.178,d,.062),.063,paint,TIMBER,.057)
            m.box(-s*w*.139,h*.473,.111,.051,.176,.05,BRASS,BRASSWORK)
            for y in (.112,h-.112):
                m.box(s*w*.171,y,.105,.064,.064,.03,COPING,METAL)
    for s in (-1,1):
        m.box(s*w*.516,h*.5,.043,.097,h+.077,.133,LIME,PLASTER)
        m.box(s*w*.353,h+.076,.127,.063,.271,.059,IRON,IRONWORK)
        _profile(m,s*w*.353,h+.191,.106,.068,.061,9,STEEL,METAL)
    m.box(0,h+.054,.067,w+.308,.134,.193,COPING,PLASTER)
    m.box(0,h+.171,.094,w+.38,.066,.06,FERRO,METAL)


def _shed_bay(m,idx):
    # Three north-light monitor bands. Each steep pane is divided into smaller
    # rows by galvanized glazing bars; the back slope has folded sheet seams.
    plane=(-1.06,3.049)
    top=(.652,4.149)
    edge=(1.061,3.049)
    for s in (-1,1):
        with m.at(s*3.093,0.,0,s*pi/2):
            m.face([(-s*plane[0],plane[1]-.03,0),(-s*top[0],top[1],0),(-s*edge[0],edge[1]-.03,0)],OXBLOOD,MASONRY,Z)
            m.beam((-s*plane[0],plane[1],.028),(-s*top[0],top[1],.028),.104,LIME,PLASTER,.092)
            m.beam((-s*top[0],top[1],.028),(-s*edge[0],edge[1],.028),.122,LIME,PLASTER)
            _porthole(m,-s*.365,3.409,.003,.195)
            if idx==0:
                m.box(0,1.523,-.053,2.151,3.046,.106,BRICK,MASONRY)
                with m.at(0,.145,.004):_sliding_door(m,1.481,1.641)
                _sash(m,0,2.394,.0,1.231,.536,False,COPING,3,1)
                # Stout timber cat beam and pulley in the hoist bay.
                m.box(0,2.922,.047,.137,.156,.966,OAK,TIMBER)
                m.beam((0,2.574,.084),(0,2.921,.449),.076,IRON,METAL)
                m.rod((-.064,2.846,.454),(.054,2.846,.454),.082,IRON,METAL,10)
                m.box(.044,2.519,.448,.012,.641,.012,OAK,TIMBER)
                _profile(m,.044,2.192,.432,.051,.035,7,FERRO,METAL)
            else:
                _opening(m,2.119,3.03,.694,.553,2.026,'904c37',idx==1 or s==-1,trim=LIME,t=.126,count=14,large=True)
                for j in range(6):
                    x=(j-2.5)*.168
                    _panel(m,x,.321,.038,.108,.137,FERRO,IRONWORK)
            m.box(0,2.948,.061,2.134,.128,.182,LIME,PLASTER)
            m.box(0,2.811,.045,2.131,.042,.092,tint(LIME,.77),PLASTER)
            _frieze(m,0,2.837,.068,1.63,.184,.167)
    a,b=plane,top
    m.face([(-3.092,a[1],a[0]),(-3.092,b[1],b[0]),(3.092,b[1],b[0]),(3.092,a[1],a[0])],
           '43555b' if idx else '4b5959',ROOF,Y,(.67,1.,1.,.67))
    for i in range(16):
        x=(i-7.5)*.409
        m.beam((x,plane[1]+.015,plane[0]),(x,top[1]+.013,top[0]),.028,'667370',METAL,.027)
    for j in range(18):
        x=(j-9)*.343
        m.face([(x,top[1],top[0]),(x+.341,top[1],top[0]),(x+.341,edge[1],edge[0]),
                (x,edge[1],edge[0])],BLUE_GLASS,DARK_GLASS,Y)
        m.beam((x,top[1],top[0]),(x,edge[1],edge[0]),.042,FERRO,METAL)
    for j in range(4):
        t=j/3
        z=top[0]*(1-t)+edge[0]*t
        y=top[1]*(1-t)+edge[1]*t
        m.box(0,y,z,6.211,.044,.068,TEAL,METAL)
    m.box(0,4.178,top[0],6.347,.075,.149,PATINA,ROOF)
    m.box(0,3.049,-1.056,6.356,.085,.123,TEAL,METAL)
    for sx in (-1,1):
        # Exhaust cowls above the glazing.
        x=sx*1.769+(idx*.481)
        if idx!=0 and sx==(-1 if idx==1 else 1):continue
        m.cyl(x,3.583,.031,.138,.702,'526464',METAL,10)
        m.cyl(x,4.205,.031,.191,.176,FERRO,IRONWORK,10)
        for k in (4.237,4.307,4.379):m.cyl(x,k,.031,.208,.029,OXIDE,METAL,10)
        m.cyl(x,4.411,.031,.267,.138,PATINA,METAL,10,.037)


def mill():
    m=Mesh('mill')
    m.box(0,.117,0,6.483,.234,6.719,'71665d',STONE)
    m.box(0,1.519,0,5.902,2.922,6.016,'803e2f',MASONRY,.619)
    for idx in (-1,0,1):
        with m.at(0,0,idx*2.12):_shed_bay(m,idx)
    for s in (-1,1):
        # Brick buttresses on the gable side, alternating dressed-stone bands.
        for j in (-1.5,-.5,.5,1.5):
            x=3.065*s;z=j*2.113
            m.box(x,1.572,z,.31,3.085,.281,HEARTH,MASONRY)
            m.box(x,.34,z,.398,.491,.37,COPING,STONE)
            for y,h in ((.539,.083),(.671,.05),(1.958,.085),(2.903,.11),(3.076,.137)):
                m.box(x,y,z,.369,h,.334,LIME,PLASTER)
            if abs(j)==.5:
                xx=3.239*s
                m.cyl(xx,.131,z,.043,2.859,TEAL,METAL,8)
                m.cyl(xx,2.963,z,.058,.165,PATINA,METAL,8,.103)
                for y in (.337,1.322,2.621):m.cyl(xx,y,z,.064,.045,IRON,IRONWORK,8)
        with m.at(0,0,3.181*s,0 if s==1 else pi):
            for j in range(5):
                x=(j-2)*1.236
                if j==2 and s==1:
                    m.box(x,1.518,-.073,1.253,3.03,.146,OXBLOOD,MASONRY)
                    with m.at(x,.193,.017):_sliding_door(m,.939,1.619,TEAL)
                    _sash(m,x,2.436,.011,.919,.528,True,LIME,2,1)
                else:
                    with m.at(x,0,0):
                        _opening(m,1.237,3.017,.391,.504,2.236,BRICK,j%3!=1,t=.092,count=10,large=True)
                        m.box(0,.519,.09,.856,.105,.123,COPING,PLASTER)
                if j:
                    m.box(x-.618,1.552,.003,.204,2.932,.251,OXBLOOD,MASONRY)
                    m.box(x-.618,.408,.018,.282,.439,.316,COPING,STONE)
                    m.box(x-.618,2.71,.053,.281,.177,.292,LIME,PLASTER)
                    m.box(x-.618,1.873,.017,.253,.062,.279,LIME,PLASTER)
            m.box(0,2.981,.034,6.286,.165,.219,LIME,PLASTER)
            _frieze(m,0,2.839,.086,5.929,.196,.127)
            # Steam feed and rain lines suspended clear of the upper transoms.
            for y in (2.772,2.665):
                _pipe(m,[(-3.137,y,.054),(-3.137,y,.214),(3.121,y,.214),(3.121,y,.047)],.042,
                      TEAL if y<2.72 else 'a18254',METAL,8)
            for j in range(8):m.box((j-3.5)*.824,2.718,.196,.044,.217,.144,FERRO,METAL)
            if s==1:
                m.box(0,.14,.251,1.997,.28,.595,COPING,STONE)
                m.box(0,.068,.543,2.048,.136,.261,LIME,STONE)
    return m


def _chimney(m,height,hatch):
    """Tapered red-brick flue with soot-darkened crown and riveted collars."""
    def radius(y):return .667-.275*(y/height)**.83
    m.cyl(0,0,0,.836,.466,OXBLOOD,MASONRY,16,.718)
    m.cyl(0,.397,0,.736,.089,LIME,PLASTER,16)
    breaks=(.44,.83,height*.296,height*.585,height-.836,height-.298,height-.016)
    for i,(y,h) in enumerate(zip(breaks,breaks[1:])):
        color=('884433','98503a','995540','8d4c3a','754333','483932')[i]
        m.cyl(0,y,0,radius(y),h-y,color,MASONRY,24,radius(h),False,ao=.93)
    # Collar pair and soot-black bore. No pale cap is visible below the smoke.
    for y,w,h,c,k in ((height-.794,.052,.076,CREAM,PLASTER),(height-.672,.037,.054,LIME,PLASTER),
                       (height-.404,.059,.066,HEARTH,MASONRY),(height-.322,.075,.096,SOOT,IRONWORK),
                       (height-.228,.087,.074,COPING,PLASTER),(height-.154,.096,.154,'39322d',MASONRY)):
        m.cyl(0,y,0,radius(y)+w,h,c,k,24,caps=False)
    _ring_deck(m,height,.298,.495,.127,'352b26',MASONRY,24)
    m.cyl(0,height-.182,0,.344,.051,'131819',PLAIN,24)
    for j in range(7):
        y=.821+(height-1.653)*j/7
        r=radius(y)
        m.cyl(0,y,0,r+.036,.052,IRON,IRONWORK,24,caps=False)
        for a in (0,2.09,4.188):
            with m.at(rot=a):
                m.box(0,y+.026,r+.024,.097,.091,.067,FERRO,IRONWORK)
                m.box(0,y+.026,r+.061,.036,.036,.034,STEEL,METAL)
    with m.at(rot=-.914 if hatch else .644):
        # Two rails follow the taper; each rung remains level.
        for sx in (-1,1):
            for a,b in zip(breaks,breaks[1:]):
                m.rod((sx*.108,a,radius(a)+.121),(sx*.108,b,radius(b)+.121),.014,'3f453e',IRONWORK,5,caps=False)
        for j in range(1,round(height/.169)):
            y=.399+j*.169
            if y>height-.063:break
            m.box(0,y,radius(y)+.121,.239,.016,.024,IRON,IRONWORK)
            if j%5==0:
                for sx in (-1,1):m.box(sx*.108,y,radius(y)+.049,.026,.035,.157,FERRO,METAL)
    # Service ring with stanchions. The ladder goes through the gap in its rail.
    py=height*(.476 if hatch else .343)
    r=radius(py)
    _ring_deck(m,py,r-.012,r+.347,.058,STEEL,IRONWORK,28)
    for i in range(14):
        with m.at(rot=TAU*i/14):
            m.beam((0,py-.348,r+.004),(0,py-.055,r+.309),.037,FERRO,METAL)
            m.cyl(0,py,r+.318,.015,.408,IRON,METAL,6)
    for i in range(28):
        a,b=TAU*i/28,TAU*(i+1)/28
        if i in ((23,24) if hatch else (2,3)):continue
        for h in (.211,.384):
            m.beam(((r+.318)*sin(a),py+h,(r+.318)*cos(a)),((r+.318)*sin(b),py+h,(r+.318)*cos(b)),.023,IRON,METAL)
    # Grounded conductor on the far side.
    m.rod((.264,.112,-.724),(.264,height+.454,-.461),.017,STEEL,METAL,6)


def _boiler(m,side):
    m.cyl(0,.078,0,.636,2.275,'49595a',IRONWORK,24)
    m.cyl(0,0,0,.718,.216,COPING,STONE,18)
    m.lathe(0,2.317,0,[(0,.638),(.114,.598),(.276,.481),(.375,.289),(.413,.139)],PATINA,ROOF,24)
    m.cyl(0,2.699,0,.168,.148,'a37d49',BRASSWORK,14)
    for idx,y in enumerate((.264,.706,1.145,1.635,2.071,2.296)):
        m.cyl(0,y,0,.659,.071,BRASS if idx in (0,3,5) else FERRO,BRASSWORK if idx in (0,3,5) else METAL,24,caps=False)
        for j in range(10):
            with m.at(rot=TAU*j/10):
                m.box(0,y+.037,.656,.035,.036,.027,'ab895b',BRASSWORK)
    # Bolted maintenance hatch and analogue pressure gauge.
    _profile(m,0,.866,.593,.271,.098,20,IRON,IRONWORK)
    _profile(m,0,.866,.686,.218,.047,20,TEAL,METAL)
    _hoop(m,0,.866,.744,.156,.024,BRASS,BRASSWORK,20)
    for j in range(8):
        a=TAU*j/8
        _profile(m,.236*cos(a),.866+.236*sin(a),.692,.024,.041,6,LIME,METAL)
    _profile(m,0,1.839,.602,.162,.112,20,BRASS,BRASSWORK)
    _profile(m,0,1.839,.71,.117,.013,20,CREAM,ENAMEL)
    for j in range(7):
        a=pi*j/6
        _stroke(m,(cos(a)*.074,1.839+sin(a)*.074),(cos(a)*.104,1.839+sin(a)*.104),.727,.012,INK,ENAMEL)
    _stroke(m,(0,1.816),(.063*side,1.908),.733,.017,OXBLOOD,ENAMEL)
    _pipe(m,[(0,2.805,0),(0,3.203,0),(0,3.203,-1.172),(0,1.911,-1.172)],.098,
          'b98247',BRASSWORK,12,collars=True)
    _pipe(m,[(.161*side,1.438,.557),(.438*side,1.438,.686),(.438*side,2.294,.686),
             (.438*side,2.294,.338)],.041,BRASS,BRASSWORK,8)
    for y in (1.538,2.142):
        m.cyl(.438*side,y,.686,.075,.047,FERRO,METAL,8)
    _profile(m,.438*side,1.713,.685,.027,.114,7,IRON,METAL)
    _hoop(m,.438*side,1.713,.802,.123,.029,'ad4933',METAL,14)
    for j in range(3):
        a=TAU*j/3
        _stroke(m,(.438*side,1.713),(.438*side+.121*cos(a),1.713+.121*sin(a)),.805,.014,OXBLOOD,METAL)


def plant():
    m=Mesh('plant')
    # Plinths, firing chambers and the two stepped brick stacks share the
    # original steam emitter centres in places.py (-1.5, 11.27) and (1.5, 9.87).
    m.box(0,.097,.001,5.302,.194,2.993,COPING,STONE)
    m.box(0,1.176,0,5.072,2.302,2.443,'84412f',MASONRY,.652)
    m.box(0,2.314,0,5.276,.116,2.774,LIME,PLASTER)
    m.box(0,2.431,0,5.368,.129,2.853,'424c49',METAL)
    for side,h in [(-1,8.8),(1,7.4)]:
        x=1.5*side
        with m.at(x,2.478,0):_chimney(m,h,side==-1)
        with m.at(x,0,-1.367,pi):
            _opening(m,2.142,2.269,.594,.363,1.371,'813827',True,t=.094,count=10,large=True)
        with m.at(x,0,1.36):
            _opening(m,2.096,2.276,.518,.391,1.416,'88432e',True,t=.113,count=10,large=True)
        for end in (-1,1):
            _quoin(m,side*2.471,end*1.279,.249,2.258,.274,.249,8)
            for j in (0,1,2,3):
                m.box(side*.419,.463+j*.491,end*1.248,.193,.129,.297,'bc9975',PLASTER)
        with m.at(side*2.688,0,0,side*pi/2):
            for j in (-1,1):
                with m.at(j*.629,0,0):_opening(m,1.262,2.31,.339,.431,1.607,'854131',True,t=.089,large=True)
        with m.at(.789*side,0,2.366):
            _boiler(m,side)
        # Dry return and outlet with red isolation wheel.
        _pipe(m,[(side*1.493,1.147,1.251),(side*1.493,1.147,1.879),
                 (side*1.893,1.147,1.879),(side*1.893,1.147,2.494),
                 (side*1.326,1.147,2.494)],.127,'97623c',BRASSWORK,12,collars=True)
        _pipe(m,[(side*2.269,1.834,1.17),(side*2.269,1.834,2.041),
                 (side*2.269,.348,2.041),(side*1.257,.348,2.041)],.107,'5b786f',METAL,12,collars=True)
        for j in range(5):
            x=(j-2)*1.227
            m.cyl(x,2.473,1.282*side,.018,.502,IRON,METAL,6)
        for height in (2.73,2.951):
            m.box(0,height,side*1.284,4.978,.026,.029,FERRO,METAL)
            m.box(side*2.451,height,0,.025,.027,2.566,FERRO,METAL)
    m.box(0,1.115,-1.257,.999,2.225,.158,HEARTH,MASONRY)
    m.box(0,1.127,1.269,.997,2.244,.146,HEARTH,MASONRY)
    with m.at(0,.144,-1.346,pi):
        _sliding_door(m,.714,1.268,TEAL)
    for y in (.658,1.307,2.014):
        m.rod((-.474,y,1.442),(.474,y,1.442),.075,TEAL,METAL,10)
        m.rod((-.22,y,1.442),(-.141,y,1.442),.106,BRASS,BRASSWORK,10)
    return m


def architecture():
    """All twelve named meshes for the common library in build.py."""
    return [station(),dome(),mill(),plant()]+[house(i) for i in range(8)]
