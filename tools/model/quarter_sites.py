"""Construction kept visible between monthly settlements.

Excavation, brickwork and roof trusses share a footprint, access road and
materials stack. Stoppage is a separate layer; it never discards progress.
"""
from quarter_kit import *


def marker(reserved):
    m=Parcel('reserve' if reserved else 'plan')
    for s in EDGES:
        with m.at(s*2.172,0,1.153,.04*s):
            for off in [0,.242]:
                m.box(-s*off,.164,0,.047,.504,.053,LARCH,TIMBER)
                m.box(-s*off,.373,0,.051,.069,.058,PALE,PLASTER)
            m.box(-s*.113,.289,.017,.417,.079,.037,WINE if reserved else ASH,TIMBER)
            if reserved and s==1:
                m.box(0,.389,0,.038,.779,.038,OAK,TIMBER)
                p=[(0,.766,0),(-.391,.626,.095),(0,.574,0)]
                for q in EDGES:m.face(p,'7a473b',PLAIN,(0,0,q))
    return m


def _spoil(m,x,z,width,depth,height,seed):
    """Irregular heap with a ragged skirt and individual stones."""
    rng=random.Random(seed)
    with m.at(x,0,z,rot=rng.uniform(-.19,.19)):
        crowns=[]
        for i in range(11):
            a=i*TAU/11
            r=rng.uniform(.73,1.)
            crowns.append((width*r*cos(a),0,depth*r*sin(a)))
        for i in range(11):
            p,q=crowns[i-1],crowns[i]
            top=(width*.13,height,-depth*.238)
            m.face([p,q,top],tint(SILT,rng.uniform(.77,1.25)),SOIL,Y,(.618,.631,.941))
        for i in range(7):
            p=crowns[i]
            m.cyl(p[0],-.011,p[2],rng.uniform(.042,.08),rng.uniform(.054,.139),
                  tint('695846',rng.uniform(.77,1.61)),ROCK,5,.027)


def _stocks(m,second):
    rng=random.Random(91835 if second else 21294)
    for j in range(4):
        for i in range(4-j//2-int(second and j==3)):
            m.box(-.421+i*.22+.078*(j%2),.069+.122*j,1.134,.212,.115,.357,
                  tint('955037',rng.uniform(.729,1.33)),MASONRY)
        for i in range(3):
            if second and j==3 and i==2:continue
            m.box(-1.423+rng.uniform(-.046,.046),.087+.094*j,1.034+.121*i,
                  1.346-.18*int(second and j>1),.085,.11,tint(ASH if second else LARCH,rng.uniform(.78,1.19)),TIMBER)
    for s in EDGES:
        m.box(-1.411+.561*s,.021,1.164,.074,.039,.433,OAK,TIMBER)
    if second:
        # A low mortar tub, spare bricks and two iron dogs keeping the ash
        # boards off the damp ground. Keep the contractor's path clear.
        m.cyl(1.827,.016,1.081,.224,.314,'6a5641',TIMBER,12,.31)
        m.cyl(1.827,.309,1.081,.312,.029,FERRO,IRONWORK,12)
        m.cyl(1.827,.333,1.081,.272,.013,'c2b8a1',GRAVEL,12)
        m.beam((1.763,.339,1.131),(1.593,.757,1.194),.027,LARCH,TIMBER)
        for x in [-1.881,-.956]:
            m.box(x,.418,1.103,.039,.026,.262,FERRO,IRONWORK)
        for j in range(3):
            for i in range(2):
                m.box(1.244+i*.171,.073+j*.114,1.137,.163,.107,.288,tint(RUSSET,.85+.1*j),MASONRY)
    else:
        cask(m,1.873,.015,1.13)
        crate(m,1.421,.017,1.141,.401,.371,.35,-.137)


def _trench(m,w,d,second):
    """Deep-looking cut above the unmodified terrain, retained with timber."""
    with m.at(z=-.453):
        m.box(0,.024,0,w+.319,.079,d+.312,'524232',SOIL,.59,False)
        for s in EDGES:
            for angle,width,depth in [(0,w,d),(pi/2,d,w)]:
                with m.at(rot=angle):
                    b=depth/2
                    m.box(0,.118,s*b,width+.134,.253,.141,'826646',TIMBER)
                    m.box(0,.119,s*(b-.421),width-.43,.213,.139,LARCH,TIMBER)
                    m.box(0,.081,s*(b-.209),width+.123,.072,.278,'413c32',GRAVEL)
                    for j in range(8):
                        x=width*(j/7-.5)
                        m.box(x,.164,s*(b+.098),.076,.336,.072,OAK,TIMBER)
                        if j%2:m.box(x,.264,s*(b-.178),.084,.063,.698,ASH,TIMBER)
                    if s==1 and angle==0:
                        for j in range(5):
                            m.box(-1.671+.396*j,.163,b-.208,.366,.109,.239,
                                  tint(ASPHALT,.91+.12*(j%3)),STONE)
        for j in range(4 if second else 3):
            m.box(.777+j*.114,.293,d/2-.189,.109,.074,1.056,LARCH,TIMBER)
        _spoil(m,-.931,.073,.701,.427,.414 if second else .422,97 if second else 117)
        _spoil(m,1.531,-.351,.407,.451,.252 if second else .327,55 if second else 661)
        _spoil(m,-1.521,-1.304,.593,.231,.316,142 if second else 778)
        # Two shovel shafts and blades left against the dump.
        for j in EDGES:
            p=(-.834+j*.161,.183,.37)
            q=add(p,(j*.239,.702,.117))
            m.beam(p,q,.03,LARCH,TIMBER)
            m.box(*q,.127,.027,.029,OAK,TIMBER)
            m.box(*p,.13,.201,.037,FERRO,IRONWORK)


def _brickwork(m,w,d,roof,second):
    with m.at(z=-.537):
        m.box(0,.091,0,w+.293,.218,d+.322,'706454',STONE,.67,False)
        m.box(0,.224,0,w,.049,d,'736457',GRAVEL,bottom=False)
        hgt=2.417 if roof else 1.196
        for s in EDGES:
            x=s*w*.5
            m.box(x,hgt*.45+.123,0,.251,hgt*.874,d,'8b4732',MASONRY)
            for i in range(5):
                m.box(x,hgt*.89+.168+i*.108,-i*.117,.251,.103,d-.234*i,
                      tint(RUSSET,.681+i*.119),MASONRY)
        for j in range(6):
            x=w*(j/5-.5)
            for q in EDGES:
                high=hgt-.123*((j+q+int(second))%3)
                m.box(x,high*.5+.127,q*d/2,.218,high,.232,'8e4933',MASONRY)
                m.box(x,.519*high+.206,q*d/2,.084,high+.189,.096,LARCH,TIMBER)
                if j==5:continue
                if q>0 and j==2:continue
                a=x+w/10
                m.box(a,.319,q*d/2,w/5,.597,.204,'955138',MASONRY)
                if roof:m.box(a,hgt-.306,q*d/2,w/5,.661,.224,'8d4931',MASONRY)
            if roof:
                y=hgt+.324
                m.box(x,y,0,.103,.139,d+.313,OAK,TIMBER)
                if j<5:
                    m.box(x,y+.443,0,.094,.898,.096,LARCH,TIMBER)
                    for s in EDGES:
                        m.beam((x,y+.921,0),(x,y,s*(d/2+.161)),.097,OAK,TIMBER)
                        m.beam((x,y,s*.731),(x,y+.621,s*.357),.054,ASH,TIMBER)
        if roof:
            m.box(-.272,hgt+1.257,0,w-.473,.112,.106,OAK,TIMBER)
            for s in EDGES:
                for j in range(6):
                    m.box(-1.421,hgt+.448+.144*j,s*(.978-.173*j),1.832,.069,.183,
                          tint(LARCH,.73+.125*(j%4)),TIMBER)
            m.face([(-2.271,hgt+.429,-1.089),(-1.072,hgt+.429,-1.089),
                    (-1.072,hgt+1.336,0),(-2.271,hgt+1.336,0)],SLATE_BLUE,SLATES,Y)
        with m.at(z=d/2+.174):annex.scaffold(m,w+.231,.379,2 if roof else 1,1.145,1.089)
        with m.at(z=-d/2-.154,rot=pi):annex.scaffold(m,w-.198,.319,1,1.257,1.039)
        ladder(m,(.681,.022,1.958),(.681,1.411,1.534))


def _opposite(m,suffix):
    # Alternate street works keep the gate facing the same approach. Bake the
    # reflection before export so winding, brass lamps and dirt all agree.
    assert not m.gear and not m.panes
    for i in range(0,len(m.p),3):
        m.p[i]=-m.p[i]
        m.n[i]=-m.n[i]
    for i in range(0,len(m.idx),3):
        m.idx[i+1],m.idx[i+2]=m.idx[i+2],m.idx[i+1]
    for item in m.lamps+m.smoke:item[0]=-item[0]
    m.name+=suffix
    return m


def stage(i,second=False):
    m=Parcel('site_%d'%i)
    if i==0:_trench(m,4.041,1.981,second)
    else:
        _brickwork(m,4.043,1.878,i==2,second)
        if second:crane(m,2.414,0,-.702,-.333,1.573,2.84 if i==1 else 4.142)
        else:crane(m,2.404,0,-.337,-.219,1.432,3.183 if i==1 else 3.978)
    _stocks(m,second)
    return _opposite(m,'b') if second else m


def activity(stalled,second=False):
    """Canvas over brick stacks and a chained gate when the job is idle."""
    m=Parcel('stalled' if stalled else 'active')
    if not stalled:
        with m.at(-2.286,0,.678):
            m.box(0,.693,0,.076,1.421,.076,OAK,TIMBER)
            utility(m,0,1.253,.039,size=.749)
        return _opposite(m,'_b') if second else m
    for s in EDGES:
        x=.971+s*.314
        m.box(x,.389,1.39,.051,.792,.063,LARCH,TIMBER)
        m.box(x,.748,1.391,.057,.088,.071,CHERRY,PAINTED)
    m.beam((.576,.348,1.427),(1.368,.593,1.427),.1,CHERRY,PAINTED,.115)
    m.beam((.576,.593,1.416),(1.368,.348,1.416),.09,PALE,PAINTED,.115)
    # Creased canvas pinned to the brick and timber piles.
    for x,w,y in [(-1.428,1.426,.438),(-.069,1.017,.502)]:
        for j in range(8):
            a=x+w*(j/8-.5)
            b=a+w/8
            def p(u,k):
                hgt=y+.034*sin(u*17.)+.017*cos(u*21.)
                return [(u,hgt-.272,.893),(u,hgt+.013,.971),(u,hgt+.036,1.358),
                        (u+.021,.099+.047*cos(u*9),1.409)][k]
            for i in range(3):
                m.face([p(a,i),p(b,i),p(b,i+1),p(a,i+1)],tint('766854',.939+.103*(j%2)),PLAIN,
                       [(0,0,-1),Y,Z][i])
    with m.at(-2.29,0,.779):
        m.box(0,.713,0,.058,1.511,.062,OAK,TIMBER)
        for j in range(3):
            x0,x1=.196*j,.196*(j+1)
            def q(u,v):return u,1.441-v-u*.251,.049+.077*sin(u*7.)
            for s in EDGES:
                m.face([q(x0,0),q(x1,0),q(x1,.315),q(x0,.315)],CHERRY if j!=1 else PALE,PLAIN,(0,0,s))
    return _opposite(m,'_b') if second else m
