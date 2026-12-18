"""Offline workshop crew for Tianmu's active plots. No external dependencies.

One city batch holds all trades. Motions are solved offline and shared by every
instance, with a different start time and cadence for each worker. The asset in
its bind pose is a fully dressed navvy with the other tools laid out beside him.
"""
import base64
import json
import struct
from contextlib import contextmanager

from forge import Mesh,OUT,glb,tint,add,sub,scale,unit,dot,cross,mix,X,Y,Z,TAU,sin,cos
from quarter_crew_pose import pose,axes,point,pivot,rows,CLIPS,FRAMES,SLEEVE,WRIST,THIGH,SHIN

# Fabric paint codes used by the crew material, unrelated to the town atlas.
FELT,WOOL,LINEN,VEST,SCARF,LEATHER,STEEL,WOOD,SKIN=range(2,11)
BRASS='ac8852'
IRON='3d494c'
OAK='92653c'
HEM='494032'
HIDE='735135'
FACE='bc8865'
DARK='35291e'
CLOTH='596069'
WHITE='faf7ed'

# The first fourteen transforms are torso, head and both legs and arms. Each
# prop has a separate bind space so the other tools are visible in the GLB.
BIND=pose('spade',0.)[:15]+[
    pivot((.416,0.,0.)),pivot((.639,.087,-.166)),pivot((.786,.079,0.)),
    pivot((.936,.077,-.13)),pivot((.61,.018,.156)),pivot((1.237,.016,.048)),
    pivot((1.503,.151,0.)),pivot((-.384,.019,.075))]
COUNT=len(BIND)


@contextmanager
def joint(m,index):
    start=len(m.p)//3
    yield
    t=BIND[index]
    for i in range(start,len(m.p)//3):
        v,n=point(t,m.p[i*3:i*3+3]),unit(axes(t,m.n[i*3:i*3+3]))
        for j in range(3):
            m.p[3*i+j]=v[j]
            m.n[3*i+j]=n[j]
        m.mat[i*2]=index


def body(m,profile,c,k,n=10):
    """Irregular elliptical sections for coats, boots, caps and jawlines."""
    def ring(h,x,z,d=0.):
        return [(x*cos(TAU*j/n),h,d+z*sin(TAU*j/n)) for j in range(n)]
    p=ring(*profile[0])
    m.face(p,tint(c,.54),k,(0,-1,0))
    for shape in profile[1:]:
        q=ring(*shape)
        for j in range(n):
            a=TAU*(j-.5)/n
            m.face([p[j-1],p[j],q[j],q[j-1]],c,k,(cos(a),0,sin(a)),(.824,.824,1.,1.))
        p=q
    m.face(p,c,k,Y)


def chest(m):
    with joint(m,0):
        body(m,[(-.042,.094,.061),(.032,.082,.059),(.104,.083,.059),(.19,.113,.067),
                (.234,.107,.062),(.251,.074,.048)],WHITE,VEST,12)
        # Waist seam, leather belt and a burnished square buckle.
        m.lathe(0,0,0,[(.016,.091),(.039,.091)],DARK,LEATHER,10)
        m.box(0,.028,.09,.033,.024,.007,BRASS,STEEL)
        m.box(0,.028,.095,.016,.011,.004,DARK,LEATHER)
        for s in (-1,1):
            m.beam((s*.058,.245,.046),(s*.016,.153,.067),.023,'beb198',LINEN,.01)
            m.beam((s*.053,.24,-.041),(s*.047,.042,-.058),.022,'876142',LEATHER,.012)
            m.box(s*.058,.051,.049,.034,.037,.022,'75523b',LEATHER)
        for i in range(3):m.box(0,.068+i*.032,.062,.009,.009,.006,BRASS,STEEL)
        # Collar and loose neckerchief visible above the shoulder line.
        m.cyl(0,.239,0,.044,.062,FACE,SKIN,9)
        m.cyl(0,.235,0,.072,.034,WHITE,SCARF,10,.063)
        m.beam((.013,.251,.064),(-.019,.196,.072),.033,WHITE,SCARF,.017)
        m.box(-.011,.244,.066,.039,.039,.029,WHITE,SCARF)
    with joint(m,21):
        # A waxed leather bib on the bricklayer and joiner.
        m.face([(-.065,.173,.057),(.065,.173,.057),(.088,-.062,.08),(-.088,-.062,.08)],
               '825e42',LEATHER,Z,(.863,.863,.734,.734))
        m.face([(-.088,-.061,.08),(.088,-.061,.08),(.086,-.135,.094),(-.086,-.135,.094)],
               '78583e',LEATHER,Z)
        m.box(.028,.089,.079,.054,.051,.014,'92683f',LEATHER)
        m.box(.028,.114,.081,.058,.009,.019,'694831',LEATHER)


def head(m):
    with joint(m,1):
        body(m,[(.009,.033,.038,.017),(.031,.054,.056,.012),(.073,.063,.069,.011),
                (.112,.064,.066,.007),(.136,.038,.04)],FACE,SKIN,10)
        body(m,[(.042,.045,.035,-.025),(.071,.062,.047,-.019),(.111,.066,.06,-.009)],DARK,FELT)
        m.box(0,.061,.077,.022,.027,.018,'cb936d',SKIN)
        m.box(0,.034,.071,.047,.012,.009,'563822',FELT)
        for s in (-1,1):
            m.cyl(s*.06,.047,.004,.011,.031,'b77e59',SKIN,6)
            m.box(s*.028,.079,.073,.014,.007,.006,DARK,FELT)
            m.box(s*.031,.087,.071,.026,.006,.007,DARK,FELT)
            m.box(s*.053,.061,.041,.013,.044,.025,'4a3326',FELT)
        # A cloth flat cap with a pressed peak and seamed crown.
        body(m,[(.098,.072,.075),(.109,.079,.093,.008),(.127,.083,.087),
                (.151,.063,.065,-.014),(.159,.022,.022,-.011)],WHITE,FELT)
        body(m,[(.097,.067,.052,.057),(.108,.067,.052,.057)],'463729',LEATHER,9)
        m.cyl(0,.154,-.013,.014,.009,'554139',LEATHER,7)
    with joint(m,20):
        # Foreman's brim sits over the common crown.
        m.cyl(0,.098,.003,.104,.012,WHITE,FELT,12,.106)
        m.cyl(0,.11,0,.088,.054,WHITE,FELT,11,.069)
        m.cyl(0,.119,0,.085,.019,'725037',LEATHER,11,.08)


def legs(m):
    for side in range(2):
        j=2+side*3
        with joint(m,j):
            m.lathe(0,0,0,[(-.034,.033),(-.009,.058),(.066,.056),
                            (THIGH-.041,.044),(THIGH+.023,.042)],WHITE,WOOL,8)
        with joint(m,j+1):
            m.lathe(0,0,0,[(-.024,.039),(.021,.045),(.062,.044),(.114,.033),(.127,.041)],
                    WHITE,WOOL,8)
            m.cyl(0,.102,0,.038,SHIN-.079,'49352a',LEATHER,8,.034)
            m.cyl(0,.114,0,.043,.023,'71523d',LEATHER,8)
        with joint(m,j+2):
            body(m,[(-.057,.045,.073,.022),(-.043,.045,.073,.022)],'292320',LEATHER,8)
            body(m,[(-.044,.043,.071,.022),(-.023,.041,.07,.022),
                    (.003,.033,.042),(.022,.034,.038)],'443326',LEATHER,8)


def arms(m):
    for side in range(2):
        j=8+side*3
        s=1 if side else -1
        with joint(m,j):
            m.lathe(0,0,0,[(-.037,.027),(-.015,.046),(.026,.048),(.105,.038),
                            (SLEEVE+.013,.035)],WHITE,LINEN,8)
            m.cyl(0,.108,0,.041,.039,'d6c8aa',LINEN,8,.044)
        with joint(m,j+1):
            m.lathe(0,0,0,[(-.022,.021),(.002,.036),(.048,.035),(.11,.024),
                            (WRIST+.004,.021)],FACE,SKIN,7)
            m.cyl(0,.116,0,.032,.021,'69503b',LEATHER,7,.03)
        with joint(m,j+2):
            # Glove, curved thumb and knuckles surround the actual grip.
            body(m,[(-.033,.021,.021),(-.023,.032,.032),(.018,.032,.032),
                    (.031,.022,.023)],HIDE,LEATHER,7)
            m.rod((-.026*s,.017,-.009),(-.024*s,0,.029),.014,'9b744e',LEATHER,6)


def shovel(m):
    with joint(m,14):
        m.cyl(0,.086,0,.014,.479,OAK,WOOD,8,.017)
        m.cyl(0,.077,0,.022,.069,IRON,STEEL,8,.017)
        for s in (-1,1):
            m.beam((0,.539,0),(s*.041,.601,0),.014,IRON,STEEL)
            m.beam((s*.041,.593,0),(s*.041,.624,0),.014,IRON,STEEL)
        m.rod((-.049,.624,0),(.049,.624,0),.015,OAK,WOOD,8)
        for s in (-1,1):
            profile=[(0,.004,-.017),(.048,.028,-.009),(.056,.11,.007),(0,.118,.006)]
            p=[(x*s,y,z) for x,y,z in profile]
            for n in (-1,1):m.face(p,'566168',STEEL,(0,0,n))
            m.box(s*.031,.109,0,.064,.009,.033,IRON,STEEL)
    with joint(m,22):
        m.lathe(0,0,0,[(-.017,.021),(.001,.043),(.022,.034),(.036,.008)],'60472f',0,7)
        m.cyl(-.033,-.005,.009,.017,.024,'785942',0,5,.012)
        m.cyl(.019,.014,.022,.016,.019,'65513f',0,5,.008)
    with joint(m,15):
        m.box(0,.051,0,.154,.094,.147,'775136',WOOD)
        m.box(0,.011,0,.164,.021,.153,IRON,STEEL)
        m.box(0,.331,0,.063,.54,.057,OAK,WOOD)
        for y in (.125,.545):m.box(0,y,0,.076,.027,.07,IRON,STEEL)
        m.rod((-.071,.538,0),(.071,.538,0),.014,OAK,WOOD,7)
        m.rod((-.059,.396,0),(.059,.396,0),.015,OAK,WOOD,7)


def trades(m):
    with joint(m,16):
        # Offset shank of a brick trowel, pitched flat to the mortar bed.
        m.rod((0,0,-.064),(0,0,.047),.014,OAK,WOOD,7)
        m.rod((0,0,.039),(0,-.069,.077),.009,IRON,STEEL,6)
        p=[(-.046,-.068,.058),(.046,-.068,.058),(.012,-.068,.191),(-.012,-.068,.191)]
        for s in (-1,1):m.face(p,'849091',STEEL,(0,s,0))
    with joint(m,19):
        m.box(0,.055,0,.176,.019,.139,'875e41',WOOD)
        m.cyl(0,.024,0,.014,.029,IRON,STEEL,6)
        for i in range(3):
            m.cyl((i-1)*.037,.064,.009*i,.037,.036-.004*i,'908676',0,7,.014)
    with joint(m,17):
        m.cyl(0,-.069,0,.016,.286,'956040',WOOD,8,.013)
        m.box(0,.207,0,.052,.049,.069,IRON,STEEL)
        m.rod((0,.207,.03),(0,.207,.047),.024,'707572',STEEL,8)
        for s in (-1,1):m.beam((s*.012,.207,-.024),(s*.012,.19,-.082),.016,IRON,STEEL)
    with joint(m,18):
        m.beam((0,-.044,.005),(0,.034,-.014),.022,'864829',WOOD)
        for y in (-.042,.035):m.box(0,y,.019,.026,.017,.073,'864829',WOOD)
        m.box(0,-.02,.054,.025,.107,.021,'864829',WOOD)
        p=[(0,-.068,.056),(0,-.068,.224),(0,-.024,.216),(0,.018,.056)]
        for s in (-1,1):
            m.face(p,'829293',STEEL,(s,0,0))
            for j in range(8):
                z=.065+j*.019
                m.face([(0,-.068,z),(0,-.076,z+.006),(0,-.068,z+.017)],IRON,STEEL,(s,0,0))

def action(role,t):
    motion=pose(role,t)
    tool=motion[14]
    item={'spade':14,'ram':15,'trowel':16,'peg':17,'peg_low':17,'roof':17,'saw':18}[role]
    out=motion[:14]+[None]*(COUNT-14)
    out[item]=tool
    if role=='trowel':out[19]=motion[15]
    if role=='spade':
        # The blade lifts a clod, then the wrist releases it into the spoil
        # heap. With the shovel cadence and half-scale metre, the gravity
        # term is 0.5 * 4.905 * (0.162 / 0.349)^2.
        drop=.553
        if t<drop:
            clod=point(tool,(0.,.069,.019))
            size=min(1.,max(0.,(t-.075)*10.))
        else:
            p=point(pose(role,drop)[14],(0.,.069,.019))
            u=min((t-drop)/.162,1.)
            clod=add(mix(p,(.043,.141,.862),u),(0.,.529*u*(1.-u),0.))
            size=min(1.,(1.-u)*8.5)
        out[22]=(scale(X,size),scale(Y,size),scale(Z,size),clod)
    if role in ('ram','peg','peg_low'):out[20]=motion[1]
    if role in ('saw','trowel'):out[21]=motion[0]
    return out


def relative(transform,bind):
    """Current joint frame multiplied by its inverse bind matrix."""
    if transform is None:return ((0.,0.,0.,0.),)*3
    basis=tuple(axes(transform,tuple(dot(axis,q) for q in bind[:3])) for axis in (X,Y,Z))
    origin=sub(transform[3],axes(basis,bind[3]))
    return rows(basis+(origin,))


def bake():
    # Three RGBA16F texels per affine frame, with one repeated row at the end
    # of each clip for interpolation over the seam. No animation runs in Python
    # or on the game thread during play.
    matrices=bytearray()
    for name in CLIPS:
        for i in range(FRAMES+1):
            motion=action(name,(i%FRAMES)/FRAMES)
            for transform,bind in zip(motion,BIND):
                for row in relative(transform,bind):
                    matrices.extend(struct.pack('<4e',*row))
    return {'labels':CLIPS,'width':COUNT*3,'height':len(CLIPS)*(FRAMES+1),'frames':FRAMES,
            'matrices':base64.b64encode(matrices).decode('ascii')}


def build():
    m=Mesh('qc_joiners')
    chest(m)
    head(m)
    legs(m)
    arms(m)
    shovel(m)
    trades(m)
    glb('quarter_crew',[m])
    clip=bake()
    (OUT/'quarter_crew.json').write_text(json.dumps(clip,separators=(',',':'))+'\n')
    print('baked',len(CLIPS),'motions,',COUNT,'joints,',FRAMES,'poses per motion')


if __name__=='__main__':build()
