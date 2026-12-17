"""Nine street-front designs for the three kinds of privately commissioned lot.

The building line, curb and load-bearing axes are common to these plots. Distinct
silhouettes stay legible from above: domestic chimneys, glazed market roofs and
goods hoists. Brick piers on all elevations survive a full camera orbit.
"""
from annex_kit import *


def _curb(m,w=6.,d=4.73):
    foundation(m,w,d,-.02,.288)
    m.box(0,-.04,2.252,w,.101,.16,HONEY,STONE)
    m.box(0,-.039,-2.21,w,.088,.107,SAND,STONE)
    for s in EDGES:
        x=2.622*s
        m.box(x,.018,2.186,.38,.047,.157,FERRO,IRONWORK)
        for j in range(5):m.box(x+.064*(j-2),.044,2.187,.025,.022,.153,LEAD,METAL)
    m.walk((-2.46,.019,2.118),(2.41,.019,2.118))


def _cheek(m,x,eave,w,c,style):
    with m.at(x,0,-.19,pi/2 if x>0 else -pi/2):
        count=3 if style==0 else 2
        height=(eave-.195)/count
        for i in range(count):
            a=height*(i+.5)+.154
            for j in EDGES:
                h._sash(m,j*.781,a,.018,.614,height*.571,(j+i)%3==1,SAND,1,1)
            h._panel(m,0,a,.029,.387,height-.011,tint(c,.872),MASONRY)
        for s in EDGES:
            h._quoin(m,s*(w/2-.141),.019,.211,eave-.219,.242,.091,int(eave*2.3))
        m.box(0,eave-.09,.059,w+.16,.114,.176,HONEY,PLASTER)
        m.box(0,.127,.022,w+.13,.27,.119,SAND,STONE)


def _planter(m,x,y,z,w):
    """Hanging pelargonium pots on the street side of the rail."""
    with m.at(x,y,z):
        m.box(0,0,0,w,.115,.138,MULBERRY,TIMBER)
        m.box(0,.059,0,w+.033,.026,.162,OAK,TIMBER)
        rng=random.Random(6637+round(x*423))
        for j in range(11):
            u=w*((j+.5)/11-.5)
            v=rng.uniform(.091,.174)
            a,b=(u,.052,0),(u+.063*rng.uniform(-1,1),v,rng.uniform(-.06,.103))
            m.beam(a,b,.106,tint('546044',rng.uniform(.41,1.24)),LEAF,.046)
            if j%3:
                m.cyl(b[0],v-.018,b[2],.037,.043,OXIDE if j%2 else 'b68849',LEAF,5,.051)


def _yard(m,style,d):
    """Fuel hatch, wash line, vent and downpipe typical of rear courts."""
    with m.at(z=-d/2-.19,rot=pi):
        for j in EDGES:
            m.box(j*1.998,.149,.192,.64,.292,.318,OAK,TIMBER)
            m.box(j*1.998,.315,.192,.668,.064,.349,SEA,PAINTED)
            for i in EDGES:
                m.box(j*1.998+i*.248,.153,.369,.043,.309,.041,FERRO,METAL)
        if style!=1:
            for s in EDGES:
                m.beam((1.038+.812*s,1.446,.02),(1.038+.812*s,1.914,.417),.04,OAK,TIMBER)
            rodline(m,(.227,1.899,.417),(1.849,1.899,.417),.012,CORD)
            for i,c in enumerate([CHALK,'acaa90','737e73','7d7561']):
                a=.298+i*.371
                b=a+.304
                end=1.429-.111*(i%3)
                p,q,r,t=(a,1.921,.412),(b,1.921,.412),(b+.042,end,.455),(a+.032,end+.061,.528)
                m.face([p,q,r,t],c,PLAIN,Z)
                m.face([p,q,r,t],c,PLAIN,(0,0,-1))
        else:
            utility(m,-.493,1.408,.019)
            _planter(m,-1.081,1.948,.195,.749)


def _oriel_court(m,c,w,d,eave):
    """Pair of two-storey canted bays under a high French mansard."""
    with m.at(z=d*.5-.19):
        h._door(m,0,.012,LACQUER,False,LIME)
        for j in range(2):
            y=1.682+j*1.412
            h._sash(m,0,y+.56,.009,.73,1.0,True,LIME,1,2,1)
        h._balcony(m,0,1.663,.013,1.234,SEA)
        _planter(m,.117,2.076,.555,.707)
        for s in EDGES:
            x=1.772*s
            for i in range(2):
                h._oriel(m,x,.174+i*1.532,.018,1.478,1.489,GREEN if i==0 else SEA,s*i!=-1)
            # Apron consoles and the sloped weather cap over the canted bay.
            with m.at(x,3.25,.168):
                h._rect_hip(m,0,.283,1.439,.634,1.137,.236,SEA,ROOF,4)
                for t in EDGES:
                    m.beam((.572*t,-.384,-.07),(.572*t,0,.184),.054,LACQUER,METAL)
            for j in EDGES:
                h._sash(m,x+j*.387,3.941,.016,.513,.781,j*s>0,LIME,1,1,1)
            for u in (.75,2.716):
                m.box(u*s,2.349,.034,.137,4.304,.162,tint(c,1.18),MASONRY)
                for y in (.228,1.566,3.127,4.329):
                    m.box(u*s,y,.072,.184,.122,.179,HONEY,PLASTER)
            utility(m,.562*s,1.303,.009)
            downspout(m,2.823*s,.092,.079,eave-.197)
        h._frieze(m,0,eave-.208,.087,w-.3,.189,.156)
    with m.at(z=-.19):
        h._rect_hip(m,eave,eave+.963,w+.28,d+.29,w-.76,d-.604,SLAG,SLATES,8)
        h._rect_hip(m,eave+.963,eave+1.315,w-.74,d-.58,w-1.61,.207,PEWTER,ROOF,6)
        m.box(0,eave+1.307,0,w-1.47,.085,.304,GREEN,ROOF)
        for s in EDGES:
            for q in EDGES:
                with m.at(1.658*s,eave+.067,q*(d*.5+.084),0 if q>0 else pi):
                    dormer(m,0,0,0,.759,.904)
        dormer(m,0,eave+.076,d/2+.06,.818,.998)
        for s in EDGES:
            h._stack(m,s*2.327,eave,-.39,1.728,.559,.448,tint(c,1.13),2)
        m.flue(-2.187,eave+2.036,-.39,.104,.362)


def _shaped_gables(m,c,w,d,eave):
    """Stepped gables, glazed dormers and paired timber entrance porches."""
    for side in EDGES:
        xd=w*.249*side
        with m.at(xd,0,-.19):
            gable(m,w*.494,d,eave+.067,1.383,c,SLAG,SEA,.066,SLATES)
            for q in EDGES:
                with m.at(z=q*(d/2+.044),rot=0 if q>0 else pi):
                    for step in range(5):
                        y=eave+.142+step*.299
                        a=(1.34-step*.248)
                        h._panel(m,0,y+.081,.091,2*a,.266,c,MASONRY)
                        for t in EDGES:
                            m.box(t*a,y+.068,.057,.167,.301,.324,LIME,PLASTER)
                            m.box(t*(a-.106),y+.202,.067,.398,.067,.348,HONEY,PLASTER)
                    m.box(0,eave+1.59,.091,.657,.134,.354,HONEY,PLASTER)
                    h._pinnacle(m,0,eave+1.648,.077,.562)
                    h._porthole(m,0,eave+.586,.136,.254,q>0)
            for x in EDGES:
                xx=x*.632
                h._sash(m,xx,2.398,d/2+.013,.756,1.073,side==x,LIME,1,2,1)
                for s in EDGES:
                    m.box(xx+s*.481,2.374,d/2+.025,.127,1.09,.051,SEA,TIMBER)
            h._oriel(m,.453*side,.135,d/2+.013,1.34,1.331,SEA,True)
            _planter(m,.633*side,1.804,d/2+.171,.739)
            h._door(m,-.823*side,d/2+.011,MULBERRY if side>0 else SEA,True)
            utility(m,-.232*side,1.485,d/2)
            downspout(m,1.22*side,d/2+.097,.033,eave-.191)
            # Paired chimney breasts in the valley between the ridges.
            h._stack(m,-.557*side,eave,-.501,1.627,.371,.48,OXIDE,2)
            if side<0:m.flue(.644,eave+1.935,-.501,.119,.348)
    with m.at(z=d*.5-.19):
        m.box(0,1.588,.051,w+.187,.09,.141,LIME,PLASTER)
        m.box(0,1.671,.054,w+.087,.04,.138,HONEY,PLASTER)
        h._frieze(m,0,eave-.199,.099,w-.23,.198,.171)


def _dormer_row(m,c,w,d,eave):
    """Attic workshops over a pair of rendered, iron-balconied flats."""
    with m.at(0,0,-.19,pi/2):
        gable(m,d,w,eave+.094,1.443,tint(c,.97),'484f54',PEWTER,.144,SLATES)
        for s in EDGES:
            with m.at(z=s*(w*.5+.031),rot=pi if s<0 else 0):
                h._porthole(m,0,eave+.489,.021,.217,False)
    with m.at(z=d*.5-.19):
        h._door(m,-.456,.012,LACQUER,True)
        h._door(m,.456,.012,MULBERRY,True)
        for s in EDGES:
            h._oriel(m,s*1.788,.169,.011,1.318,1.274,BLUE,s<0)
            for xx in (.517,1.405,2.265):
                h._sash(m,s*xx,2.348,.015,.562,1.06,xx!=1.405,SAND,1,1,1)
            h._balcony(m,1.391*s,1.769,.012,2.41,FERRO)
            _planter(m,1.751*s,2.127,.523,.959)
            for j in range(3):
                x=s*(.539+.797*j)
                h._profile(m,x,2.051,.516,.079,.029,8,RIM,BRASSWORK)
            utility(m,.968*s,1.387,.009)
            downspout(m,2.592*s,.122,.03,eave-.13)
            h._stack(m,2.483*s,eave-.041,-1.355,1.917,.511,.54,MAHOGANY,2)
        m.flue(2.356,eave+2.185,-1.355,.127,.385)
        m.box(0,1.538,.039,w+.127,.094,.112,HONEY,PLASTER)
        h._frieze(m,0,eave-.18,.072,w-.23,.17,.164)
    for side in EDGES:
        for x in (-1.674,0,1.674):
            with m.at(x,eave+.198,side*(d/2-.05)-.19,0 if side>0 else pi):
                dormer(m,0,0,0,.906,.98)


def house(style):
    m=Pattern('home'+str(style))
    _curb(m)
    colour=['8e4736','a95941','ac9073'][style]
    eave=[4.687,3.287,3.181][style]
    w,d=5.58,3.054
    m.box(0,eave/2,-.19,w,eave,d,colour,MASONRY if style<2 else PLASTER,.561)
    for side in EDGES:_cheek(m,w*.5*side,eave,d,colour,style)
    for sy in EDGES:
        with m.at(z=sy*d*.5-.19,rot=pi if sy<0 else 0):
            for y,t,c in [(.117,.186,SAND),(.238,.046,HONEY),(eave-.105,.157,LIME),(eave,.082,SEA)]:
                m.box(0,y,.039,w+.16,t,.168,c,PLASTER if y<eave else METAL)
            if sy<0:
                floors=3 if style==0 else 2
                for j in range(floors):
                    for i,x in enumerate((-2.164,-1.082,0,1.082,2.164)):
                        if j==0 and i==2:h._door(m,0,.005,SEA)
                        else:h._sash(m,x,(eave-.184)*(j+.54)/floors,.008,.607,.855,(i+j)%3!=1,LIME,1,1)
                m.box(0,1.507,.033,w+.018,.069,.096,HONEY,PLASTER)
                for s in EDGES:downspout(m,s*2.59,.078,.067,eave-.184)
    [_oriel_court,_shaped_gables,_dormer_row][style](m,colour,w,d,eave)
    _yard(m,style,d)
    return m


def _awning(m,x,y,z,w,c,stripes=11):
    """Canvas under tension. Each alternating gore ends in a scalloped valance."""
    with m.at(x,y,z):
        depth=.631
        for j in range(stripes):
            a=w*(j/stripes-.5)
            b=a+w/stripes
            cloth=c if j%2==0 else CHALK
            for k in range(3):
                def v(u,t):return (u,-.207*t-.066*sin(pi*t),depth*t)
                v0,v1,v2,v3=v(a,k/3),v(b,k/3),v(b,(k+1)/3),v(a,(k+1)/3)
                m.face([v0,v1,v2,v3],cloth,PLAIN,Y)
                m.face([v0,v1,v2,v3],tint(cloth,.607),PLAIN,(0,-1,0))
            m.face([(a,-.201,depth),(b,-.201,depth),(b,-.298,depth),((a+b)/2,-.328,depth),
                    (a,-.298,depth)],tint(cloth,.957),PLAIN,Z)
        for s in EDGES:
            m.beam((s*w*.479,-.453,.016),(s*w*.479,-.212,depth),.029,FERRO,IRONWORK)
        m.box(0,.013,.041,w+.098,.056,.081,PEWTER,METAL)


def _produce(m,x,y,z,variant,seed):
    rng=random.Random(seed)
    with m.at(x,y,z):
        m.box(0,.202,0,1.298,.411,.393,OAK,TIMBER)
        for s in EDGES:
            m.box(s*.619,.227,.196,.055,.468,.066,ASH,TIMBER)
            m.box(0,.233+.154*s,.202,1.283,.062,.049,ASH,TIMBER)
        m.box(0,.424,0,1.333,.063,.459,ASH,TIMBER)
        for j in range(3):
            xx=(j-1)*.419
            m.box(xx,.473,0,.406,.051,.379,WOOD,TIMBER)
            col=[OXIDE,'bd7f39','7b8046','a16a3b','8a794b'][(j+variant)%5]
            for n in range(6):
                u,v=(n%3-1)*.115,(n//3-.5)*.142
                m.cyl(xx+u+rng.uniform(-.027,.027),.479+rng.uniform(-.019,.018),v,.068,.113,tint(col,rng.uniform(.68,1.39)),PLAIN,5,.063)
            m.box(xx,.526,.179,.414,.108,.03,ASH,TIMBER)
        # Small enamel price slates angled at the bread baskets.
        for s in EDGES:
            m.box(.412*s,.412,.243,.17,.106,.015,FERRO,ENAMEL)
            h._panel(m,.412*s,.428,.256,.115,.012,HONEY)
            h._panel(m,.412*s,.389,.256,.072,.008,HONEY)
        for i in range(4):
            xx=(i-1.5)*.314
            m.box(xx,.139,.213,.037,.282,.029,OAK,TIMBER)


def _arcade(m,x,z,w,style,c,hgt=1.871):
    with m.at(x,0,z):
        for s in EDGES:
            xx=s*w*.471
            for y,t,size,colour in [(.163,.326,.18,SEA),(hgt*.51,hgt*.7,.113,c),(hgt-.186,.149,.157,SEA),(hgt-.083,.09,.222,RIM)]:
                m.box(xx,y,.066,size,t,size,colour,PAINTED if colour!=RIM else BRASSWORK)
        m.box(0,hgt-.05,.051,w,.151,.213,SEA,PAINTED)
        m.box(0,hgt+.044,.055,w+.05,.042,.246,RIM,BRASSWORK)
        h._sash(m,0,.955,.018,w-.281,1.374,True,LACQUER,3,0,2)
        _awning(m,0,hgt-.132,.129,w-.111,c,9)
        _produce(m,0,.012,.397,style,57+style)
        for j in range(3):
            xx=(j-1)*.349
            m.cyl(xx,.625,.151,.071,.174,'a16a41',ENAMEL,8,.061)
            m.cyl(xx,.799,.151,.043,.066,GREEN,ENAMEL,8)
        m.box(0,.603,.111,1.094,.048,.144,ASH,TIMBER)


def _fan(m,r,y,z,colour):
    """Iron fanlight with a central rosette carried at the sill."""
    with m.at(0,y,z):
        for i in range(18):
            a,b=i*pi/18,(i+1)*pi/18
            m.face([(0,0,0),(r*cos(a),r*sin(a),0),(r*cos(b),r*sin(b),0)],
                   'e4a463',WINDOW,Z,variation=.312)
        h._arc_band(m,0,0,.015,r,.103,.101,colour,PLASTER,15,True)
        for j in range(13):
            a=j*pi/12
            m.beam((0,0,.089),(r*cos(a),r*sin(a),.089),.043,SEA,PAINTED)
        for frac in (.32,.673):
            h._hoop(m,0,0,.128,r*frac,.041,RIM,METAL,18,0,pi)
        h._profile(m,0,.016,.125,.128,.066,10,HONEY,PLASTER)


def _vault(m,x,y,z,r,d,tint_colour):
    with m.at(x,y,z):
        n=16
        def crown(t,u):
            a=pi*t/n
            return (r*cos(a),r*sin(a),u)
        for j in range(n):
            p,q=crown(j,-d/2),crown(j+1,-d/2)
            m.face([p,q,add(q,(0,0,d)),add(p,(0,0,d))],tint(tint_colour,.893+.112*sin(j*1.48)),ICE,(p[0],p[1],0))
            m.beam(p,add(p,(0,0,d)),.041,LACQUER,PAINTED)
        for i in range(9):
            for j in range(n):
                p,q=[crown(t,d*(i/8-.5)) for t in (j,j+1)]
                m.beam(p,q,.079 if i%4==0 else .036,GREEN,METAL)
        for s in EDGES:
            with m.at(z=s*d/2,rot=pi if s<0 else 0):
                _fan(m,r-.091,0,.018,LIME)
                m.box(0,.027,.052,2*r+.089,.083,.213,SEA,PAINTED)
        m.box(0,r+.013,0,.183,.094,d+.098,PEWTER,METAL)
        for s in EDGES:h._pinnacle(m,0,r+.029,s*d*.49,.801)


def _lantern(m,x,y,z,w,d,c):
    with m.at(x,y,z):
        m.box(0,.226,0,w,.441,d,LACQUER,PAINTED)
        for angle,width,depth in [(0,w,d),(pi,w,d),(pi/2,d,w),(-pi/2,d,w)]:
            with m.at(rot=angle):
                h._sash(m,0,.234,depth/2+.015,width-.079,.324,True,SEA,round(width/.31),0)
        h._rect_hip(m,.469,.932,w+.311,d+.298,w-.357,.213,c,ROOF,6)
        m.box(0,.942,0,w-.308,.078,.229,GREEN,ROOF)


def _coping(m,w,d,y,trim=HONEY):
    for side in EDGES:
        for angle,a,b in [(0,w,d),(pi/2,d,w)]:
            with m.at(rot=angle):
                m.box(0,y-.043,side*(b/2+.029),a+.223,.103,.161,trim,PLASTER)
                m.box(0,y-.123,side*(b/2+.029),a+.132,.039,.104,SEA,METAL)


def market(style):
    m=Pattern('market'+str(style))
    _curb(m)
    c=[OXIDE,'4b6c73','977038'][style]
    brick=[RUSSET,'986440','a8553e'][style]
    w,d,y=5.451,2.976,[2.471,2.654,2.558][style]
    z=-.251
    m.box(0,y*.49,z,w-.183,y*.982,d-.207,brick,MASONRY,.584)
    with m.at(z=z):
        for side in EDGES:
            with m.at(side*w*.5,0,0,side*pi/2):
                rows(m,0,0,0,d,y,2,brick,True)
                downspout(m,-d*.42,.115,.023,y-.17)
                for s in EDGES:
                    m.box(d*.47*s,.5*y,.036,.132,y,.126,SAND,STONE)
        with m.at(z=-d*.5,rot=pi):
            for s in EDGES:
                rows(m,s*1.806,0,0,w/3+.013,y,2,brick,True)
                downspout(m,s*2.641,.073,.09,y-.127)
            h._panel(m,0,y/2,0,w/3,y,brick,MASONRY)
            with m.at(y=.079,z=.011):h._sliding_door(m,1.307,1.448,OAK)
            vents(m,0,1.988,.024,1.178,.317,4)
            crate(m,1.311,.014,.317,.493,.483,.422,-.084)
            utility(m,-.822,1.439,.011)
        with m.at(z=d/2):
            for side in EDGES:
                x=side*1.825
                h._panel(m,x,y/2,0,1.814,y,brick,MASONRY)
                _arcade(m,x,.007,1.748,style,c)
                for j in range(4):
                    m.box(x+(j-1.5)*.348,2.179,.041,.19,.105,.087,LIME,PLASTER)
            with m.at():
                h._opening(m,1.841,y,.613,.138,1.479,brick,True,True,LIME,.107,11,True)
            m.box(0,.077,.263,1.387,.157,.528,HONEY,STONE)
            m.box(0,.034,.531,1.479,.064,.133,SAND,STONE)
            for s in EDGES:
                utility(m,s*.829,1.541,.022)
                m.box(s*.939,1.091,.111,.123,2.142,.171,SEA,PAINTED)
                h._profile(m,s*.939,2.183,.126,.116,.092,10,RIM,BRASSWORK)
                h._profile(m,s*.939,2.183,.216,.085,.025,10,SEA,ENAMEL)
        _coping(m,w,d,y)
        if style==0:
            for s in EDGES:
                m.face([(s*1.348,y+.458,-d/2),(s*1.348,y+.458,d/2),
                        (s*(w/2+.102),y,d/2+.124),(s*(w/2+.102),y,-d/2-.124)],GREEN,ROOF,Y)
                for q in EDGES:
                    m.face([(s*1.348,y-.057,q*d/2),(s*1.348,y+.458,q*d/2),
                            (s*(w/2+.113),y,q*d/2)],brick,MASONRY,(0,0,q))
                for j in range(8):
                    zz=d*(j/7-.5)
                    m.beam((s*1.348,y+.467,zz),(s*(w/2+.114),y+.011,zz),.035,PEWTER,METAL)
            _vault(m,0,y+.403,0,1.376,d+.149,'57777e')
            m.box(0,y+.205,0,2.748,.411,d,SEA,PAINTED)
            for i in range(8):
                h._sash(m,(i-3.5)*.326,y+.203,d*.5+.018,.256,.297,i%2==1,SEA,0,0)
        elif style==1:
            h._rect_hip(m,y,y+.627,w+.205,d+.212,w-1.145,1.588,SLAG,SLATES,7)
            _lantern(m,0,y+.602,0,4.218,1.543,GREEN)
            for s in EDGES:h._pinnacle(m,1.849*s,y+1.515,0,.772)
        else:
            h._rect_hip(m,y,y+.635,w+.169,d+.279,w-1.716,1.624,PEWTER,ROOF,8)
            m.box(0,y+.612,0,w-1.678,.091,1.683,SEA,METAL)
            m.cyl(0,y+.633,0,.813,.731,SEA,PAINTED,8)
            for i in range(8):
                with m.at(rot=TAU*(i+.5)/8):
                    h._sash(m,0,y+1.011,.771,.389,.456,True,HONEY,1,1)
                    m.box(.298,y+1.,.72,.052,.704,.081,RIM,BRASSWORK)
            m.lathe(0,y,0,[(1.296,.886),(1.389,.922),(1.584,.748),(1.862,.362),(2.181,.129)],GREEN,ROOF,8)
            h._pinnacle(m,0,y+2.129,0,.864)
    for s in EDGES:m.add_prop('harbor_cask',s*2.684,.008,1.737,.17,.688)
    return m


def _goods_jib(m,x,y,z,length=.86):
    """Swan-neck bracket, cathead, purchase and free hook on a loading bay."""
    with m.at(x,y,z):
        m.box(0,0,length*.448,.141,.149,length+.213,OAK,TIMBER)
        for side in EDGES:
            a,b=(side*.052,-.59,.035),(side*.052,-.052,length*.717)
            m.beam(a,b,.066,FERRO,IRONWORK,.096)
            m.beam((side*.053,-.042,.085),(side*.053,-.336,.389),.041,FERRO,IRONWORK)
            m.box(side*.079,-.092,length*.878,.025,.257,.187,FERRO,IRONWORK)
            for dist in [.098,.799]:m.box(side*.079,0,length*dist,.017,.196,.066,RIM,BRASSWORK)
        m.rod((-.067,-.166,length*.87),(.067,-.166,length*.87),.104,RIM,METAL,11)
        for off in (-.062,.062):rodline(m,(0,-.165,length*.87+off),(0,-1.246,length*.87+off),.012,CAULK)
        m.rod((-.067,-1.226,length*.87),(.067,-1.226,length*.87),.069,OAK,TIMBER,10)
        m.beam((0,-1.276,length*.87),(0,-1.377,length*.87),.027,FERRO,METAL)
        h._hoop(m,0,-1.428,length*.87,.064,.027,FERRO,METAL,10,-.177*pi,1.488*pi)


def _cathead(m,x,y,z,c):
    with m.at(x,y,z):
        m.box(0,.462,-.641,1.49,.926,1.34,c,PAINTED)
        gable(m,1.531,1.362,.921,.432,c,SLAG,SEA,.087)
        for i in range(8):h._panel(m,(i-3.5)*.186,.47,.057,.019,.886,tint(c,1.6),TIMBER)
        vents(m,0,.489,.079,.856,.441,5)
        _goods_jib(m,0,1.016,.14,.777)


def _shed_front(m,style,x,z,y,brick,colour):
    with m.at(x,0,z):
        h._panel(m,0,y/2,0,1.84,y,brick,MASONRY)
        with m.at(y=.373,z=.01):h._sliding_door(m,1.339,1.333,colour)
        if style==1:
            for j in EDGES:
                h._sash(m,.355*j,2.223,.004,.539,.444,j>0,LIME,1,1)
        else:
            h._sash(m,0,2.655,.009,1.196,.94,x>-.1,LIME,3,1,1)
            for s in EDGES:
                m.box(.672*s,2.192,.081,.073,.088,.147,RIM,BRASSWORK)


def store(style):
    m=Pattern('store'+str(style))
    _curb(m)
    w,d,y=5.489,3.031,[3.534,2.713,3.403][style]
    c=[SEA,MULBERRY,BLUE][style]
    brick=[OXIDE,'986243','8b4d36'][style]
    with m.at(z=-.238):
        m.box(0,y*.49,0,w-.238,y*.98,d-.145,brick,MASONRY,.61)
        with m.at(z=-d/2,rot=pi):
            for i in range(2):
                rows(m,0,y*.489*i,.004,w,y*.51,5,brick,False,i==1)
            for s in EDGES:downspout(m,2.485*s,.066,.104,y-.114)
        for side in EDGES:
            with m.at(w/2*side,0,0,side*pi/2):
                h._panel(m,0,y*.5,0,d,y,brick,MASONRY)
                for j in EDGES:
                    h._sash(m,.666*j,y*.638,.013,.821,y*.383,j>0,LIME,2,2,1)
                    vents(m,j*.656,.587,.006,.623,.293,4)
                    m.box(j*(d/2-.159),y/2,.018,.266,y,.183,tint(brick,1.18),MASONRY)
                m.box(0,.241,.061,d+.11,.383,.189,SAND,STONE)
        for i in (-1,0,1):
            _shed_front(m,style,i*1.818,d/2,y,brick,c if i==0 else OAK)
        for step in range(4):
            x=(step-1.5)*1.818
            m.box(x,y*.49,d/2+.056,.153,y,.138,brick,MASONRY)
            for t in (.284,y-.179,1.829):
                m.box(x,t,d/2+.066,.214,.176,.215,SAND,PLASTER)
        _coping(m,w,d,y)
        with m.at(z=d/2):
            m.box(0,.186,.299,w+.089,.371,.686,SAND,STONE)
            m.box(0,.326,.324,w+.141,.081,.752,OAK,TIMBER)
            for i in range(12):m.box((i-5.5)*.45,.242,.632,.129,.228,.116,FERRO,IRONWORK)
            for s in EDGES:utility(m,s*.906,1.583,.044)
            crate(m,2.396,.371,.325,.433,.451,.388,.07)
            m.add_prop('harbor_cask',1.882,.364,.326,.139,.754)
            m.add_prop('harbor_grain',-2.135,.371,.291,-.054,.735)
            m.add_prop('harbor_crate',-1.534,.371,.303,.04,.741)
            m.add_prop('harbor_crate',-1.557,.774,.324,-.068,.679)
        if style==0:
            with m.at(rot=pi/2):gable(m,d,w,y,1.132,brick,SLAG,GREEN,.123)
            _cathead(m,-.063,y-.048,d*.5+.116,c)
            for s in EDGES:
                with m.at(0,0,0,s*pi/2):
                    vents(m,0,y+.37,w/2+.083,.716,.339)
        elif style==1:
            for s in EDGES:
                with m.at(w*.25*s,0,0):
                    gable(m,w*.493,d,y+.027,.853,brick,'515454',SEA,.064)
                    for q in EDGES:
                        with m.at(rot=0 if q>0 else pi):
                            vents(m,0,y+.332,d*.5+.033,1.069,.356,4)
                    _goods_jib(m,0,y-.129,d/2+.101,.745)
            for i in (-1,0,1):
                x=i*w*.5
                m.box(x,y+.362,0,.112,.973,d+.316,LIME,PLASTER)
                m.box(x,y+.836,0,.148,.099,d+.369,SEA,METAL)
        else:
            h._rect_hip(m,y,y+.942,w+.25,d+.287,w-1.347,.873,SLAG,SLATES,6)
            m.box(0,y+.899,0,w-1.304,.082,.931,SEA,ROOF)
            _lantern(m,0,y+.911,0,2.439,.699,SEA)
            # A painted, corrugated shed over the front loading platform.
            for j in range(15):
                x=(j-7)*.371
                m.face([(x-.186,2.071,d/2),(x+.186,2.071,d/2),
                        (x+.186,1.954,d/2+.769),(x-.186,1.954,d/2+.769)],tint(SEA,1+.13*(j%3)),ROOF,Y)
                m.beam((x-.186,2.089,d/2),(x-.186,1.962,d/2+.763),.029,PEWTER,METAL)
            m.box(0,1.929,d/2+.772,w+.217,.094,.082,GREEN,METAL)
            for x in [-2.702,-.919,.919,2.702]:
                m.beam((x,2.217,d/2+.05),(x,1.946,d/2+.693),.026,FERRO,IRONWORK)
    return m


def scaffold(m,w,depth,tiers=2,spacing=1.223,levels=1.218):
    """A tied timber scaffold, local base at the inner sill of the walk boards."""
    bays=max(2,round(w/spacing))
    for j in range(bays+1):
        x=w*(j/bays-.5)
        for offset in (0,depth):
            m.cyl(x,0,offset,.047,tiers*levels+.589,ASH,TIMBER,7,.036)
            if j:
                for k in range(tiers):
                    x0=x-w/bays
                    y0=levels*k+.134
                    m.beam((x0,y0,offset),(x,y0+levels-.17,offset),.049,OAK,TIMBER,.068)
                    if j%2==0:
                        m.beam((x0,y0+levels-.17,offset+.044),(x,y0,offset+.044),.042,ASH,TIMBER)
        for k in range(tiers):
            y=levels*(k+1)-.095
            m.box(x,y,depth*.5,.069,.063,depth+.194,OAK,TIMBER)
            m.cyl(x,y-.024,depth,.057,.136,FERRO,IRONWORK,7)
            if j:
                x0=x-w/bays*.5
                m.box(x0,y+.536,depth,w/bays+.011,.059,.048,ASH,TIMBER)
                for n in range(3):
                    m.box(x0,y+.057,depth*(.167+n/3),w/bays+.011,.05,depth*.309,
                          tint(ASH,.76+.123*((j+n+k)%4)),TIMBER)


def worksite(style):
    m=Pattern('stage'+str(style))
    _curb(m)
    rng=random.Random(77891+style)
    w,d=4.693,2.109
    with m.at(z=-.548):
        m.box(0,.117,0,w+.375,.229,d+.221,'7b6f5d',STONE)
        m.box(0,.242,0,w,.063,d,'6d6052',GRAVEL)
        for side in EDGES:
            x=w*.5*side
            m.box(x,.613,0,.331,.778,d,'93513e',MASONRY)
            for i in range(5):
                m.box(x,1.068+.143*i,-.121*i-.06,.326,.139,d-.221*i,'ae6747',MASONRY)
        for j in range(6):
            x=w*(j/5-.5)
            t=(2.436 if style==0 else 1.379)+rng.uniform(-.296,.118)
            m.box(x,.14+t/2,-d/2,.324,t,.324,RUSSET,MASONRY)
            for s in EDGES:
                m.box(x,.206+t*.5,s*d/2,.094,t+.247,.094,ASH,TIMBER)
            if (j<4 if style==0 else j%2==1):
                q=3.171 if style==0 else 2.479
                m.box(x,q*.5,0,.112,q,.126,RUST,TIMBER)
                m.box(x,q-.726,0,.161,.127,d+.366,OAK,TIMBER)
                for s in EDGES:
                    m.beam((x,q,0),(x,q-.701,s*(d/2+.19)),.124,OAK,TIMBER)
                    m.beam((x,q-.729,s*.683),(x,q-.23,s*.329),.069,ASH,TIMBER)
        m.box(-.928,3.159 if style==0 else 2.455,0,2.988,.143,.129,OAK,TIMBER)
        if style:
            with m.at(rot=pi):scaffold(m,4.83,.394,1,1.071)
            scaffold(m,4.83,.479,2,1.073,1.069)
        else:
            with m.at(z=1.201):scaffold(m,4.991,.501,2,1.163)
    for row in range(5):
        for i in range(5-row//2):
            m.box(-.178+i*.271+(row%2)*.115,.073+row*.129,1.591,.258,.121,.34,
                  tint(RUSSET,rng.uniform(.779,1.233)),MASONRY)
    for j in range(4):
        for k in range(3):
            m.box(-1.276+rng.uniform(-.046,.046),.054+j*.086,1.524+k*.119,1.324,.08,.114,tint(ASH,1.+.17*(j%2)),TIMBER)
    crate(m,1.858,.023,1.474,.609,.551,.529,.111)
    m.add_prop('harbor_cask',2.439,.022,1.487,0,.769)
    with m.at(2.52,.021,-.608,rot=.22):
        m.cyl(0,0,0,.074,3.818,OAK,TIMBER,8,.051)
        m.beam((0,3.553,-.602),(0,3.553,1.316),.081,ASH,TIMBER)
        m.beam((0,2.712,0),(0,3.556,.863),.068,OAK,TIMBER)
        for s in EDGES:
            rodline(m,(0,3.708,0),(0,3.565,s*.531),.015,CAULK)
        rodline(m,(0,3.547,1.201),(0,2.052,1.201),.016,CAULK)
        m.cyl(0,1.704,1.201,.163,.237,FERRO,METAL,9,.197)
        m.cyl(0,1.924,1.201,.208,.044,RIM,METAL,9)
        for s in EDGES:rodline(m,(0,2.073,1.201),(.175*s,1.933,1.201),.018,FERRO)
    utility(m,-2.419,1.421,1.125)
    return m


def library():
    return [fn(j) for j in range(3) for fn in (house,market,store)]+[worksite(j) for j in range(2)]
