"""The step-gabled municipal hall and the surveyors' fountain.

The hall follows the lower brow of the second river terrace. The arcade is
actually hollow: the broad cornice is supported by five piers, the exchange
doors are set a full game metre behind them, and the upper bay windows look
down on the quay. The iron instrument on the fountain is the old direction
marker of the post road.
"""
from elm_base import *

HALL='954a38'
POINT='734334'
BANDING='be995f'
VITREOUS='29383b'

def bell_louvre(m):
    for u in [-.319,.319]:
        with m.at(u,.0,0.):
            h._panel(m,0,.477,.009,.487,.849,'271f19',PLAIN)
            for i in range(6):
                y=.128+.119*i
                m.face([(-.25,y,.072),(.25,y,.072),(.25,y+.079,.017),(-.25,y+.079,.017)],
                       tint('675b4c',.92+.042*(i%3)),TIMBER,Y)
                h._panel(m,0,y-.021,.072,.497,.043,'3e3932',TIMBER)
            h._arc_band(m,0,.846,.004,.236,.077,.087,LIME,PLASTER,9,True)
            for side in [-.267,.267]:m.box(side,.438,.031,.061,.903,.117,LIME,PLASTER)
            for j in range(6):
                a=j*pi/6
                b=(j+1)*pi/6
                m.face([(0,.849,.018),(.232*cos(a),.849+.232*sin(a),.018),
                        (.232*cos(b),.849+.232*sin(b),.018)],'423329',TIMBER,Z)
    m.box(0,.011,.048,1.347,.094,.19,LIME,STONE)

def clock(m):
    """Roman numerals enamelled in ivory over dark teal, gilt minute track."""
    for r,z,c,k,n in [(.837,.013,STONECAP,STONE,24),(.786,.059,BOTTLE,PAINTED,24),
                       (.731,.11,GILT,BRASSWORK,36),(.674,.141,INKBLUE,ENAMEL,48)]:
        h._profile(m,0,0,z,r,.052,n,c,k)
    for r,w,c in [(.699,.019,FERRO),(.623,.016,'d6bd86'),(.567,.014,IVORY),(.361,.017,GILT),(.318,.011,GILT)]:
        h._hoop(m,0,0,.196,r,w,c,BRASSWORK,48)
    for j in range(60):
        u=TAU*j/60
        def xy(a,b):return (a*cos(u)+b*sin(u),b*cos(u)-a*sin(u))
        h._stroke(m,xy(0,.545 if j%5==0 else .58),xy(0,.619),.203,.031 if j%5==0 else .013,LIME)
        if j%5:continue
        glyphs=('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')[j//5]
        for k,ch in enumerate(glyphs):
            v=.064*(k-(len(glyphs)-1)*.5)
            if ch=='I':
                h._stroke(m,xy(v,.391),xy(v,.53),.206,.021,'efd692',BEACON)
                for y in [.397,.524]:
                    h._stroke(m,xy(v-.026,y),xy(v+.026,y),.207,.013,'efd692',BEACON)
            else:
                for s in [-1,1]:
                    h._stroke(m,xy(v-.029*s if ch=='X' else v,.389),xy(v+.029*s,.527),.206,.019,'efd692',BEACON)
    for a,length,w,z in [(-1.171,.362,.079,.222),(.761,.549,.062,.232)]:
        def hand(x,y):return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a),z
        m.face([hand(-.147*w,-.127),hand(.147*w,-.127),hand(.226*w,length*.79),hand(-.226*w,length*.79)],
               'f3c767',BEACON,Z)
        m.face([hand(0.,length*.413),hand(w*.552,length*.75),hand(0,length),hand(-w*.552,length*.75)],
               'f3c767',BEACON,Z)
    h._profile(m,0,0,.241,.061,.038,12,GILT,BRASSWORK)

def pinnacle(m,y,r,s):
    with m.at(0,y,0,size=s):
        m.cyl(0,0,0,r,.091,'8a7a5f',STONE,8)
        m.cyl(0,.091,0,r*.88,.078,GILT,BRASSWORK,8)
        m.cyl(0,.167,0,r*.88,.332,BLUEGREEN,ROOF,8,r*.22)
        m.cyl(0,.491,0,r*.29,.137,GILT,BRASSWORK,8,r*.09)

def belfry(p):
    m=p.new('bay_belfry')
    # Substantial square lower tower and chamfered clock stage.
    m.box(0,.219,0,2.315,.437,2.306,'746452',STONE,bottom=False)
    m.box(0,2.502,0,2.04,4.29,2.032,HALL,MASONRY,.62)
    levels=[(.441,2.281,.156,STONECAP),(.573,2.168,.082,BUFF),(1.709,2.167,.057,BANDING),
            (2.304,2.278,.127,LIME),(2.436,2.167,.074,BUFF),(4.071,2.186,.084,BUFF),
            (4.283,2.276,.122,LIME),(4.418,2.439,.099,STONECAP),(4.538,2.457,.12,IVORY)]
    for y,w,t,c in levels:m.box(0,y,0,w,t,w,c,PLASTER,bottom=False)
    for x in [-.959,.959]:
        for z in [-.969,.969]:
            m.box(x,2.341,z,.254,4.317,.249,tint(POINT,.93),MASONRY)
            for y in [.57,1.61,2.359,3.909,4.193]:
                m.box(x,y,z,.326,.163,.326,LIME,PLASTER)
    for a in [0,pi/2,-pi/2,pi]:
        with m.at(rot=a):
            with m.at(0,.349,1.161):
                h._opening(m,1.499,1.839,.483,.052,1.206,brick=HALL,lit=True,
                           door=a in [0,-pi/2],trim=LIME,t=.121,count=12,large=True)
            for s in [-1,1]:
                with m.at(s*.374,2.488,1.117):
                    h._opening(m,.746,1.572,.222,.196,1.051,brick=HALL,lit=a!=pi,
                               trim=LIME,t=.063,count=8)
                h._panel(m,.681*s,3.981,1.116,.11,.152,GILT,BRASSWORK)
            h._frieze(m,0,4.381,1.136,2.217,.219,.223)
            m.box(0,2.181,1.102,1.65,.146,.215,'84563e',MASONRY)
            if a==0:
                h._balcony(m,0,2.428,1.126,1.678,BOTTLE)
                h._panel(m,0,2.194,1.219,.742,.123,'2b493c',ENAMEL)
                for j in range(4):
                    h._panel(m,(j-1.5)*.166,2.197,1.224,.06,.071,'d8ac5a',BRASSWORK)
    dock._rounded(m,0,4.573,0,2.109,1.945,2.109,.237,HALL,MASONRY)
    for y,w,t,c in [(4.629,2.241,.119,STONECAP),(6.452,2.198,.112,BUFF),
                    (6.558,2.256,.089,IVORY),(6.683,2.321,.101,LIME)]:
        dock._rounded(m,0,y,0,w,t,w,.18,c,PLASTER)
    for a in [0,pi/2,pi,-pi/2]:
        with m.at(0,5.611,0,a):
            with m.at(0,0,1.062):
                clock(m)
            for s in [-1,1]:
                m.box(.914*s,-.02,.914,.153,1.818,.152,'ab7351',PLASTER)
                m.cyl(.914*s,-.817,.972,.067,1.589,LIME,PLASTER,7)
                for y in [-.829,.746]:
                    m.cyl(.914*s,y,.972,.092,.11,STONECAP,STONE,7)
            h._frieze(m,0,.813,1.068,1.88,.185,.131)
            with m.at(0,1.262,.844):bell_louvre(m)
            fence(m,(-.984,1.136,1.095),(.984,1.136,1.095),2,.491)
    m.box(0,7.436,0,1.656,1.18,1.656,HALL,MASONRY)
    for y,w,t,c in [(6.763,1.924,.147,BUFF),(6.901,1.764,.093,IVORY),
                    (7.974,1.877,.143,LIME),(8.094,2.167,.171,FERRO)]:
        m.box(0,y,0,w,t,w,c,PLASTER)
    for x in [-.991,.991]:
        for z in [-.991,.991]:
            with m.at(x,6.748,z):
                m.box(0,.336,0,.137,.673,.137,IVORY,PLASTER)
                pinnacle(m,.644,.159,1.07)
    # Folded ogee tent roof, ridged copper flashing and a tiny ship vane.
    h._rect_hip(m,8.134,8.409,2.381,2.381,1.817,1.817,'4f7568',ROOF,7)
    h._rect_hip(m,8.408,9.461,1.82,1.82,1.262,1.262,'35594f',ROOF,6)
    h._rect_hip(m,9.453,9.881,1.257,1.257,.827,.827,'4e7767',ROOF,5)
    for a in [0,pi/2,-pi/2,pi]:
        with m.at(rot=a):
            with m.at(0,8.398,.867,0,.683):
                h._loft(m,0,0,0,'987255',True)
    m.cyl(0,9.873,0,.628,.054,FERRO,IRONWORK,8,.578)
    m.cyl(0,9.918,0,.574,.059,GILT,BRASSWORK,8,.481)
    m.lathe(0,9.967,0,[(0,.466),(.187,.302),(.589,.122),(.71,.048)],BLUEGREEN,ROOF,8)
    m.cyl(0,10.623,0,.036,.794,FERRO,IRONWORK,7,.022)
    m.cyl(0,10.642,0,.113,.141,'d4a64d',BRASSWORK,9,.108)
    for s in [-1,1]:
        m.face([(-.397,10.979,.021*s),(.396,10.979,.021*s),(.274,10.86,.021*s),(-.202,10.86,.021*s)],GILT,BRASSWORK,(0,0,s))
        m.face([(-.021,11.021,.029*s),(-.019,11.328,.029*s),(-.26,11.021,.029*s)],LIME,BRASSWORK,(0,0,s))
        m.face([(.023,11.021,.029*s),(.018,11.28,.029*s),(.269,11.021,.029*s)],GILT,BRASSWORK,(0,0,s))
    m.beam((-.482,10.879,.011),(.483,10.879,.011),.031,FERRO,IRONWORK)
    return m

def arcade(m):
    # Full-depth piers and soffits. No opaque wall plane behind the opening.
    for j in range(5):
        x=(j-2)*1.079
        m.box(x,.156,0,.302,.312,.369,'81735c',STONE)
        m.cyl(x,.301,0,.121,.143,LIME,PLASTER,8,.099)
        m.cyl(x,.443,0,.091,.795,'aa8261',STONE,8,.087)
        m.cyl(x,1.221,0,.11,.132,LIME,STONE,8,.147)
        m.box(x,1.339,0,.279,.11,.293,LIME,PLASTER)
        m.box(x,1.909,0,.141,.15,.217,'ae7e61',PLASTER)
        if j==4:continue
        u=x+.5395
        for s in [1,-1]:
            with m.at(u,1.39,0,0 if s>0 else pi):
                h._arc_band(m,0,0,-.014,.418,.094,.149,LIME,STONE,11,True)
                for i in range(12):
                    a=i*pi/12
                    b=(i+1)*pi/12
                    x0,x1=.512*cos(a),.512*cos(b)
                    m.face([(x0,.512*sin(a),.03),(x1,.512*sin(b),.03),(x1,.611,.03),(x0,.611,.03)],
                           HALL,MASONRY,Z)
        h._panel(m,u,1.93,.081,.106,.084,GILT,BRASSWORK)
    for y,w,t,d,c in [(2.031,4.602,.127,.36,STONECAP),(2.114,4.697,.073,.451,LIME),
                      (2.179,4.77,.07,.497,IVORY)]:
        m.box(0,y,0,w,t,d,c,PLASTER)
    fence(m,(-2.19,2.219,.146),(2.19,2.219,.146),4,.437)

def guildhall(p):
    m=p.new('bay_hall')
    # Main hall, one side visibly stepped down from the clock house.
    m.box(0,.187,0,6.631,.328,4.562,'766b5d',STONE,bottom=False)
    m.box(0,2.048,0,6.196,3.511,4.098,'644638',MASONRY)
    for a,w,d,n in [(0,6.457,4.39,6),(pi,6.457,4.39,6),(pi/2,4.39,6.457,4),(-pi/2,4.39,6.457,4)]:
        with m.at(rot=a):
            for j in range(n):
                x=w*((j+.5)/n-.5)
                with m.at(x,.344,d/2):
                    h._opening(m,w/n,2.107,.342,.037 if a==0 and j==3 else .496,1.419,
                               brick=HALL,lit=j%3!=1,door=a==0 and j==3,trim=LIME,t=.086,count=9)
                with m.at(x,2.446,d/2):
                    h._opening(m,w/n,1.899,.333,.282,1.166,
                               brick=HALL,lit=(j+int(a))%3!=2,trim=LIME,t=.068,count=9,large=True)
                h._panel(m,x,4.175,d/2+.024,w/n-.179,.143,'874838',MASONRY)
                h._panel(m,x,4.189,d/2+.033,w/n-.431,.071,'c28d5a',PLASTER)
                for f in [-1,1]:
                    m.box(x+f*w/(2*n),3.391,d/2+.027,.09,1.828,.119,'a86644',MASONRY)
            for y,hh,dd,c in [(.338,.176,.178,STONECAP),(.691,.076,.116,LIME),
                                (2.382,.134,.225,LIME),(2.541,.088,.173,STONECAP),
                                (4.062,.086,.118,'b88b65'),(4.301,.115,.134,LIME),
                                (4.46,.146,.286,'9f8d6f'),(4.569,.069,.333,IVORY)]:
                m.box(0,y,d/2,w+dd,hh,dd,c,PLASTER)
            h._frieze(m,0,4.371,d/2+.076,w,.184,.249)
            gutter(m,(-w*.5-.147,4.601,d/2+.206),(w*.5+.147,4.601,d/2+.206),.067,(.04,.961))
            for s in [-1,1]:
                h._quoin(m,s*(w/2-.018),d/2-.022,.363,4.258,.19,.232,15)
    # Three real copper roof pitches with fan seams, skylights and chimneys.
    h._rect_hip(m,4.597,5.676,6.888,4.794,6.027,3.386,'3c4c52',SLATES)
    h._rect_hip(m,5.68,6.311,6.041,3.412,4.541,1.563,'43675f',ROOF,13)
    m.box(0,6.329,0,4.68,.104,1.596,OXIDE,ROOF)
    for s in [-1,1]:
        m.box(0,5.711,1.713*s,6.084,.121,.094,BOTTLE,METAL)
        for i in range(4):
            if i==0 and s==1:continue
            with m.at((i-1.5)*1.453,4.712,2.286*s,0. if s==1 else pi):
                h._loft(m,0,0,0,HALL,i==2)
        with m.at(s*3.328,4.769,0,s*pi/2):
            h._loft(m,0,0,0,RUSSET,False)
        h._stack(m,2.476*s,5.26,-.681,1.613,.639,.537,HALL,3)
        with m.at(rot=0. if s==1 else pi):
            h._row_lights(m,0,(6.438,.513),(6.807,0),3.214,11,FERRO)
            m.box(0,6.407,.494,3.329,.132,.089,FERRO,IRONWORK)
    m.box(0,6.81,0,3.403,.054,.086,GILT,BRASSWORK)
    for x in [-1.607,1.607]:
        m.face([(x,6.417,-.518),(x,6.417,.518),(x,6.809,0.)],BLUEGREEN,ROOF,(x,0,0))
        h._pinnacle(m,x,6.782,0.,.78)
    with m.at(1.024,.296,3.032):arcade(m)
    m.box(1.024,.178,2.689,4.666,.248,1.302,STONECAP,STONE)
    m.box(1.024,2.353,2.65,4.48,.223,1.02,'8b7662',STONE)
    m.box(1.024,2.512,2.65,4.55,.143,1.029,'92816c',STONE)
    for i in range(3):
        m.box(1.041,.245-i*.092,3.403+i*.133,4.737+i*.169,.129,.259,'ab9478',STONE)
    for x in [-1.002,3.07]:
        m.box(x,.582,3.644,.226,.677,.212,LIME,STONE)
        h._gaslight(m,x,.915,3.641,.631)

def fountain(p):
    m=p.new('bay_fountain')
    m.cyl(0,.001,0,1.043,.094,'7e7565',STONE,12)
    m.cyl(0,.072,0,.992,.117,'a29278',STONE,12)
    m.lathe(0,0,0,[(.178,.873),(.268,.807),(.366,.871),(.411,.919),
                   (.487,.927),(.491,.806),(.363,.777)],LIME,STONE,16)
    m.cyl(0,.305,0,.793,.099,'526d68',DARK_GLASS,16)
    m.lathe(0,.362,0,[(0,.309),(.089,.271),(.114,.185),(.41,.116),(.477,.164),
                        (.571,.171),(.653,.473),(.719,.51),(.753,.444),(.77,.128),
                        (1.101,.105),(1.153,.154),(1.247,.111)],BLUEGREEN,ROOF,12)
    for j in range(8):
        a=j*pi/4
        for i in range(5):
            def spout(t):
                r=.47+.213*t
                return (r*cos(a),1.064+.12*t-.766*t*t,r*sin(a))
            m.rod(spout(i/5),spout((i+1)/5),.012,'99c1c3',DARK_GLASS,5,caps=False)
    for a in [0.,pi/2]:
        with m.at(0,1.948,0,a):
            h._hoop(m,0,0,.018,.377,.037,GILT,BRASSWORK,32)
            with m.at(rot=pi):h._hoop(m,0,0,.021,.377,.037,GILT,BRASSWORK,32)
    m.rod((-.341,1.691,0),(.358,2.291,0),.024,BRASS,BRASSWORK,8)
    m.cyl(0,1.849,0,.119,.162,'a77e3e',BRASSWORK,12)
    m.cyl(0,2.305,0,.061,.127,'c9a45c',BRASSWORK,8,.026)

def make(p):
    belfry(p)
    guildhall(p)
    fountain(p)
    g='done_town'
    p.props['landmarks']['bay_belfry']='市政厅钟楼'
    p.props['boxes']['bay_belfry']=[2.357,10.951,2.347]
    p.props['tower']=coords(PLOTS['town'],-3.67,9.063,1.358)
    with p.plot(g) as m:
        apron(m,9.967,7.619,.078,'716453','897c68')
        # Surveyors' fountain mosaic and brass compass line.
        for i in range(32):
            a=TAU*i/32
            pts=lambda ang,r:(3.21+cos(ang)*r,.089,1.41+sin(ang)*r)
            m.face([pts(a,.968),pts(a+pi/16,.968),pts(a+pi/16,1.414),pts(a,1.414)],
                   'b9ae91' if i%2 else '6d6a5c',STONE,Y)
        ring(m,3.21,.093,1.41,1.428,.055,GILT,BRASSWORK,40)
        # The signal cord traces the route to the passenger landing.
        for u in [-4.631,4.51]:
            m.cyl(u,.085,3.239,.063,2.19,IRON,IRONWORK,9,.052)
            m.cyl(u,2.294,3.239,.087,.169,GILT,BRASSWORK,9,.045)
        festoon(m,(-4.631,2.285,3.239),(-.097,2.834,2.132),VANE,.353)
        festoon(m,(-.097,2.834,2.132),(4.51,2.285,3.239),BOTTLE,.329)
    p.at(g,'bay_hall',-1.495,.083,-.887)
    p.at(g,'bay_belfry',-3.67,.083,1.358)
    p.at(g,'bay_fountain',3.21,.091,1.41)
    p.at(g,'row07',3.378,.08,-1.72,s=.817)
    p.at(g,'harbor_cases',-4.463,.101,2.929,.16,.93)
    p.at(g,'harbor_bench',2.028,.086,2.767,pi+.355,.94)
    p.at(g,'harbor_bench',4.403,.086,.068,-pi/2+.334,.91)
    p.at(g,'harbor_pillarbox',4.554,.092,2.763,pi*.273,.941)
    p.at(g,'harbor_bench',-3.462,.081,2.984,-.136,.84)
    p.at(g,'harbor_dray',3.104,.087,-.057,.079,.93)
    for x,z in [(-4.553,2.753),(1.806,.17),(4.655,1.949)]:p.lamp_at(g,x,.097,z,.78)
    for x in [-2.5,1.577]:p.glow(g,x,1.316,2.754,1.71,.73)
    p.glow(g,-3.67,5.841,2.631,2.1,.41)
    for x in [-3.971,.981]:p.smoke(g,x,7.234,-1.57,.162,.473)
    p.walk(g,(-3.827,.113,3.497),(3.964,.113,3.497))
    p.walk(g,(1.821,.104,-.086),(1.821,.104,2.436))
    p.walk(g,(-2.356,.376,1.851),(1.421,.376,1.851))
