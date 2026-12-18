"""Small civic buildings on surveyed lots, in district units.

Local axes: +Z street, +X along facade. The pitch is 5.80 by 4.65 INCLUDING
the lane. Nothing outside +/- 2.70 by 2.16 is guaranteed clear. Streets and
earthworks at the boundary are graded against the live neighbours in Godot.
"""
from annex_kit import *
import annex_blocks as annex

PITCH = (5.8,4.65)
REAR = -1.613
FRONT = .733
SLATE_BLUE = '424c54'
PLUMBAGO = '4a4a49'
CARBON = '343737'
DEEP = '324946'
BOTTLE = '355750'
LOW_GREEN = '52625a'
CHERRY = '793d34'
OXBLOOD = '813e2b'
WINE = '623733'
STONECAP = 'a5967d'
OCHRE = '92583f'
UMBER = '775040'
BRONZE = '98754b'
ASPHALT = '615a4e'
LARCH = '92683d'
PALE = 'c0a980'
SILT = '655644'
SLAG_DARK = '3a4447'


class Parcel(Pattern):
    def __init__(self, name):
        super().__init__(name)
        self.name = 'qm_' + name

    def anchors(self):
        def compact(rows):
            return [[round(v,4) for v in row] for row in rows]
        data=dict(lamps=compact(self.lamps), steam=compact(self.smoke))
        if self.gear:
            assert all(row[0]=='qm_flywheel' for row in self.gear)
            data['shafts']=compact([row[1:] for row in self.gear])
        return data


def coping(m,w,d,y,height,chamfer,c,k=STONE):
    """Projecting weathered masonry with real clipped corners and bevel courses."""
    def ring(yy,i):
        a,b=w*.5-i,d*.5-i
        u=min(.079,chamfer*2.1)
        return [(-a+u,yy,-b),(a-u,yy,-b),(a,yy,-b+u),(a,yy,b-u),
                (a-u,yy,b),(-a+u,yy,b),(-a,yy,b-u),(-a,yy,-b+u)]
    base=ring(y,chamfer)
    lower=ring(y+chamfer,0)
    upper=ring(y+height-chamfer,0)
    cap=ring(y+height,chamfer)
    m.face(base,tint(c,.429),k,(0,-1,0))
    for low,high,col in [(base,lower,.637),(lower,upper,1.),(upper,cap,1.084)]:
        for i in range(8):
            p,q=low[i-1],low[i]
            mid=mix(p,q,.5)
            m.face([p,q,high[i],high[i-1]],tint(c,col),k,(mid[0],0,mid[2]),(.847,.847,1.,1.))
    m.face(cap,c,k,Y)


def cornice(m,w,d,y,c,trim=LIME):
    """Battered masonry shoe, a sandstone fascia and a dark projecting drip."""
    m.box(0,.09,0,w+.085,.235,d+.084,ASPHALT,STONE,.67,False)
    coping(m,w+.116,d+.11,.169,.076,.017,STONECAP)
    m.box(0,y-.176,0,w+.076,.092,d+.076,tint(c,.69),MASONRY)
    coping(m,w+.141,d+.137,y-.149,.111,.019,trim,PLASTER)
    coping(m,w+.227,d+.224,y-.079,.087,.018,tint(trim,.847),PLASTER)
    m.box(0,y+.018,0,w+.256,.066,d+.26,DEEP,METAL)


def flank(m,x,z,d,levels,height,c,seed=0):
    """Paired windows, iron drainage, coal chute and alternating quoins."""
    with m.at(x,0,z,pi*.5 if x>0 else -pi*.5):
        for i in range(levels):
            y=(height-.33)*(i+.54)/levels+.153
            for s in EDGES:
                h._sash(m,s*d*.19,y,.003,.49,min(.772,(height-.42)*.65/levels),
                        (s+i*2+seed)%4==1,STONECAP,1,1)
        for s in EDGES:
            h._panel(m,s*(d/2-.092),height*.5,.003,.181,height-.428,tint(c,.78),MASONRY)
            for i in range(min(8,int((height-.43)/.201))):
                m.box(s*(d/2-.064),.333+i*.195,.022,.226 if i%2 else .154,.176,.076,
                      tint(STONECAP,1.+.074*(i%2)),PLASTER,bottom=False)
        if seed%2:
            downspout(m,d*.383,.061,.07,height-.094)
        else:
            vents(m,0,.467,.011,.31,.235,3)


def cask(m,x,y,z,r=.164):
    """Bowed timber staves bound with two iron hoops and an end bung."""
    with m.at(x,y,z,size=r/.164):
        m.lathe(0,0,0,[(0,.144),(.053,.157),(.191,.173),(.331,.158),(.398,.145)],'805339',TIMBER,10)
        for v in (.054,.306):
            m.cyl(0,v,0,.167,.038,CAULK,IRONWORK,10,caps=False)
        m.cyl(0,.388,0,.149,.032,FERRO,IRONWORK,10)
        m.cyl(0,.408,0,.133,.015,LARCH,TIMBER,10)
        m.cyl(.064,.421,.032,.025,.013,OAK,TIMBER,6)


def crock(m,x,y,z,d=.12):
    m.lathe(x,y,z,[(0,d*.57),(.124,d),(.168,d*.67),(.204,d*.65),(.212,d*.79)],'89523b',PLASTER,8)
    m.cyl(x,y+.191,z,d*.673,.015,SILT,SOIL,7)
    for j in range(8):
        a=j*TAU/8
        m.beam((x,y+.198,z),(x+cos(a)*d,y+.316+.055*sin(a*3),z+sin(a)*d),.065,
               tint('536248',.58+.071*j),LEAF,.037)


def lean_shed(m,x,z,w,d,y,c,roof=SLATE_BLUE):
    """Low lean-to with lead flashing against a higher wall. Front +Z."""
    with m.at(x,0,z):
        m.box(0,y*.49,0,w,y,d,c,TIMBER,.63,False)
        for s in EDGES:
            m.face([(s*w/2,y-.051,-d/2),(s*w/2,y+.266,-d/2),(s*w/2,y-.003,d/2)],
                   tint(c,.87),TIMBER,(s,0,0))
        e=w/2+.052
        m.face([(-e,y+.288,-d*.53),(e,y+.288,-d*.53),(e,y,d*.62),(-e,y,d*.62)],
               roof,SLATES,Y,(.77,.77,1.,1.))
        m.box(0,y-.026,d*.611,w+.127,.075,.066,DEEP,METAL)
        m.box(0,y+.262,-d*.518,w+.098,.109,.066,STEEL,METAL)
        for s in EDGES:
            m.beam((s*e,y+.291,-d*.535),(s*e,y+.007,d*.613),.044,DEEP,METAL)
            m.box(s*(w/2-.041),y/2,d/2,.068,y,.069,tint(c,.65),TIMBER)
        for i in range(4):
            u=(i/3-.5)*(w-.222)
            h._panel(m,u,y*.486,d/2+.016,.014,y*.874,tint(c,.5),TIMBER)
        m.box(0,y*.713,d/2+.017,w-.206,.054,.049,FERRO,IRONWORK)


def ladder(m,start,end,w=.323):
    p,q=start,end
    for s in EDGES:
        m.beam(add(p,(s*w/2,0,0)),add(q,(s*w/2,0,0)),.045,LARCH,TIMBER)
    n=round(math.dist(p,q)/.175)
    for i in range(1,n):
        m.box(*mix(p,q,i/n),w,.036,.042,ASH,TIMBER)


def crane(m,x,y,z,angle,length=1.167,tall=2.786):
    """Timber gin with two-part rope fall, cheek plates and suspended hod."""
    with m.at(x,y,z,angle):
        m.cyl(0,0,0,.093,tall,OAK,TIMBER,8,.061)
        for t in (.101,tall*.813,tall-.09):
            m.cyl(0,t,0,.101,.086,FERRO,IRONWORK,8)
        m.beam((0,tall-.176,-length*.417),(0,tall-.176,length),.096,LARCH,TIMBER)
        m.beam((0,tall*.564,0),(0,tall-.199,length*.78),.074,OAK,TIMBER)
        for s in EDGES:
            rodline(m,(0,tall-.048,0),(0,tall-.157,length*.4*s),.013,CAULK)
            m.box(s*.071,tall-.241,.939*length,.034,.211,.173,FERRO,IRONWORK)
        m.rod((-.064,tall-.282,.936*length),(.064,tall-.282,.936*length),.077,BRONZE,METAL,9)
        for s in EDGES:
            rodline(m,(0,tall-.284,.936*length+s*.052),(0,tall*.4,.936*length+s*.022),.013,CORD)
        base=tall*.4-.38
        m.cyl(0,base,.936*length,.146,.207,'775745',TIMBER,9,.17)
        m.cyl(0,base+.157,.936*length,.179,.057,FERRO,METAL,9)
        for s in EDGES:rodline(m,(s*.147,base+.203,.936*length),(0,tall*.4,.936*length),.016,FERRO)


def sloped_panel(m,x,y,z,w,t,depth,c):
    """Curved canvas with a small apron, underside and two corner ties."""
    def p(u,s):
        return x+u,y-t*s-.073*sin(pi*s),z+depth*s
    for j in range(5):
        a,b=w*(j/5-.5),w*((j+1)/5-.5)
        for i in range(3):
            v=[p(a,i/3),p(b,i/3),p(b,(i+1)/3),p(a,(i+1)/3)]
            m.face(v,tint(c,1.+.07*(j%2)),PLAIN,Y)
            m.face(v,tint(c,.56),PLAIN,(0,-1,0))
        m.face([p(a,1),p(b,1),add(p(b,1),(0,-.13,0)),add(p(a,1),(0,-.13,0))],tint(c,.86),PLAIN,Z)
    for s in EDGES:
        m.beam(p(w*.485*s,1),add(p(w*.485*s,0),(0,-.412,0)),.029,FERRO,IRONWORK)
    m.box(x,y-t,z+depth,w+.06,.041,.059,OAK,TIMBER)


def cargo(m,x,y,z,seed=0):
    with m.at(x,y,z):
        crate(m,0,0,0,.503,.404,.431,.039)
        if seed%2:
            crate(m,0,.437,0,.417,.342,.339,-.085)
            cask(m,-.457,0,.032,.152)
        else:
            cask(m,.42,0,-.001,.174)
            cask(m,.763,0,.025,.142)


def grain(m,x,y,z,seed):
    """Hessian sacks stacked running-bond on a pair of runners."""
    with m.at(x,y,z):
        for s in EDGES:
            m.box(s*.231,.039,0,.083,.082,.431,OAK,TIMBER)
        m.box(0,.101,0,.903,.052,.424,LARCH,TIMBER)
        for j in range(3):
            for i in range(3-j):
                xx=(i-(2-j)*.5)*.284
                with m.at(xx,.241+j*.185,0,(i%2-.5)*.166):
                    a,b=(0,0,-.18),(0,0,.18)
                    c=tint('b19a75',.67+.098*((i+j+seed)%5))
                    m.rod(a,b,.14,c,PLAIN,7,.12,True,.9)
                    m.rod((0,0,.181),(0,.012,.24),.117,c,PLAIN,7,.031)
                    m.rod((0,.012,.24),(0,.012,.261),.033,CORD,TIMBER,5,.047)
