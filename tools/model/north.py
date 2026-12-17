"""North Quay. A foreign railhead, wholesale corn exchange and old bonded warehouses.
Metres above the quayside, +Z faces the tidal approach. Original offline assets.
"""
from places import *
import heritage as h
import harbour as docks
from botany import dress_hills

BUFF='c1b292'; STK='8f7865'; BLUE='334351'; IRONBLUE='303b3c'
SLATEBLUE='4a5258'; ASH='9b917c'; SALT='c4b9a3'
COPPERDARK='37635d'; OLDGOLD='ac824a'
XH,ZH=-4.2,-13.64
XT,ZT=8.16,-.79
STAIRS=(-11.336,10.427)
STEP_COUNT=27
STEP_DEPTH=4.19/STEP_COUNT
STEP_RISE=2.592/STEP_COUNT

def terminal():
    m=Mesh('north_terminus')
    # Front of the concourse, limestone bands above dark brick and rusticated base.
    m.box(0,1.87,0,13.15,3.68,4.46,'845246',MASONRY)
    for height,w,d in [(.223,.408,.14),(.491,.116,.18),(2.34,.14,.127),(3.522,.109,.24),(3.7,.213,.213)]:
        m.box(0,height,0,13.15+d,w,4.46+d,SALT if height>.5 else ASH,PLASTER)
    with m.at(0,3.786,0,pi/2):
        m.roof(0,0,0,4.67,1.026,13.67,BLUE,1.14,k=SLATES)
    # Cast iron canopy along the platform. Sloped rafters, criss-cross braces and cast spandrels.
    for group in (-1,1):
        with m.at(0,0,0,0 if group==1 else pi):
            for i in range(-5,6):
                xx=i*1.17
                if abs(i)<=1:
                    m.box(xx,.97,2.24,.898,1.835,.063,IRONBLUE,TIMBER)
                    h._sash(m,xx,1.29,2.278,.757,.91,True,OLDGOLD,2,0,2)
                    for s in [-1,1]:
                        m.box(xx+s*.231,.388,2.286,.275,.486,.031,COPPERDARK,PAINTED)
                else:
                    h._sash(m,xx,1.301,2.238,.68,1.28,i%3!=0,BUFF,1,1)
                h._sash(m,xx,2.963,2.238,.706,.783,i%4==1,ASH,2,0,2)
                for s in (-.472,.472):
                    m.box(xx+s,1.278,2.283,.108,1.993,.13,ASH,PLASTER)
            for i in range(25):
                m.box((i-12)*.526,3.543,2.354,.16,.199,.164,BUFF,PLASTER)
            for s in [-1,1]:
                h._quoin(m,s*6.464,2.221,.5,3.45,.295,.222,11)
    with m.at(6.576,0,0,pi/2):
        for xx in [-1.5,-.5,.5,1.5]:
            for yy in [1.269,2.893]:h._sash(m,xx,yy,.01,.657,.98,xx<0,SALT)
    for i in range(-4,5):
        xx=1.645*i
        m.cyl(xx,0,3.51,.047,2.15,IRONBLUE,IRONWORK,9,.036)
        m.cyl(xx,.023,3.51,.103,.34,IRONBLUE,IRONWORK,9,.094)
        for y in [.366,1.61,1.907]:
            m.cyl(xx,y,3.51,.067,.038,OLDGOLD,METAL,9)
        m.beam((xx,2.21,2.21),(xx,1.967,3.756),.09,IRONBLUE,IRONWORK)
        m.beam((xx,1.49,3.51),(xx,2.12,2.862),.06,IRONBLUE,IRONWORK)
        if i<4:
            for sign in [-1,1]:
                x=xx+(.0 if sign==1 else 1.645)
                m.beam((x,1.48,3.51),(x+.547*sign,1.96,3.51),.047,COPPERDARK,METAL)
            h._gaslight(m,xx+.82,1.91,3.287,.717)
    m.prism((0,2.12,2.95),(6.78,0,0),(0,.046,0),(0,-.11,.815),COPPERDARK,ROOF)
    for i in range(38):
        xx=(i-18.5)*.357
        m.beam((xx,2.29,2.15),(xx,2.056,3.753),.019,'567971',METAL)
    m.box(0,1.942,3.753,13.677,.114,.09,IRONBLUE,IRONWORK)
    # Barrel-vaulted daylight lantern above the concourse.
    for i in range(12):
        def arch(a,x):return (x,4.316+1.995*cos(a),2.24*sin(a))
        a,b=-pi*.458+i*pi*.916/12.,-pi*.458+(i+1)*pi*.916/12.
        shade=['5e787e','84989a','476871','738b8c'][i%4]
        m.face([arch(a,-5.817),arch(a,5.817),arch(b,5.817),arch(b,-5.817)],shade,PAINTED,(0,cos(a),sin(a)))
        for j in range(17):
            x=-5.813+j*.72675
            m.beam(arch(a,x),arch(b,x),.094 if j in [0,16] else .044,IRONBLUE,METAL,.058)
        for s in [-1,1]:
            m.face([arch(a,s*5.798),arch(b,s*5.798),(s*5.798,4.243,0)],'364954',SLATES,(s,0,0))
            m.beam((s*5.83,4.234,0),arch(a,s*5.83),.052,IRON,IRONWORK)
        m.beam(arch(a,-5.88),arch(a,5.88),.045,IRON,IRONWORK)
    for s in [-1,1]:
        m.box(0,4.011,s*2.151,11.86,1.253,.111,SLATEBLUE,SLATES)
        m.box(0,4.689,s*2.198,11.92,.141,.176,IRONBLUE,IRONWORK)
    m.box(0,6.388,0,12.,.176,.5,IRONBLUE,METAL)
    for i in range(53):
        m.box((i-26)*.218,6.568,0,.122,.179,.233,'232722',IRONWORK)
    m.roof(0,6.653,0,11.98,.136,.622,COPPERDARK,.236)
    # Harbour clock on a detached square Italianate campanile.
    with m.at(-6.32,0,1.156):
        m.box(0,3.11,0,2.28,6.22,2.59,'98705c',MASONRY)
        for yy,ww,hh,c in [(.22,2.57,.43,ASH),(2.41,2.48,.183,SALT),(4.31,2.42,.171,BUFF),(6.196,2.564,.2,ASH),(6.341,2.49,.12,SALT),(7.64,2.497,.19,BUFF)]:
            m.box(0,yy,0,ww,hh,ww+.261,c,PLASTER)
        for i in range(4):
            with m.at(0,0,0,i*pi/2):
                face=1.298 if i%2==0 else 1.146
                if i!=1:
                    with m.at(0,5.297,face,0,.744):h._dial(m)
                if i in [0,3]:
                    for xx in [-.425,.425]:h._sash(m,xx,3.341,face,.522,1.4,True,BUFF,1,2,2)
        m.box(0,6.999,0,1.697,1.25,1.945,INK,IRONWORK)
        for a in range(4):
            with m.at(0,0,0,pi*a/2):
                for zz in [-.91,0,.91]:
                    m.cyl(zz,6.38,1.093,.121,1.288,SALT,PLASTER,9)
                for k in range(8):m.box(0,6.521+k*.13,.997,1.877,.047,.058,IRON,IRONWORK)
        h._rect_hip(m,7.73,8.96,2.77,2.98,.74,.93,BLUE,SLATES,8)
        h._rect_hip(m,8.96,9.15,.923,.998,.75,.83,COPPERDARK)
        h._pinnacle(m,0,9.09,0,1.)
    m.box(.0,2.918,2.379,3.09,.502,.124,OLDGOLD,BRASSWORK)
    m.box(.0,2.918,2.447,2.995,.442,.028,BLUE,ENAMEL)
    return m


def contours(x,z):
    run=max(abs(x)*.82,-z)-25
    rise=ramp(run,1,26)*(6.2+sin(x*.26+sin(z*.11))*3.+cos(z*.242+x*.161)*2.14+1.6*cos(x*.581-z*.237))
    beach=7.46+21*ramp(abs(x),30,60)*(1.05+.35*sin(x*.234))+.52*cos(x*.54)
    # Bedrock rises inside the terrace, behind the front masonry and stairs.
    shelf=2.53*ramp(-z,18.53,20.24)*ramp(abs(x),32,26)
    return -2.71+(2.66+(shelf+rise)*ramp(abs(z-4),2,8))*ramp(z,beach+.5,beach-.76)

def streets(p):
    m=p.m
    terrain(m,contours,(-79,79,-74,65),1)
    # A two-level city on a promontory.
    m.box(0,-.59,-3.9,64,1.17,23.12,'918374',TARMAC)
    m.box(0,-.73,7.706,64,1.5,.87,'695e54',STONE)
    m.box(0,.075,7.98,64,.185,.397,ASH,PLASTER)
    p.track(-57,57,4,.13)
    m.box(0,.02,4,95,.206,2.01,'5d5249',GRAVEL)
    p.road(0,6.42,64,2.5,.064)
    p.road(0,-5.1,64,3.25,.048)
    for x,w in [(-8.05,.694),(17.184,1.848)]:
        p.road(x,-.94,w,5.246,.072)
    for x,w in [(STAIRS[0],1.568),(STAIRS[1],1.613),(25.72,1.636)]:
        p.road(x,-10.163,w,7.22,.061)
    for j in range(40):
        x=-31.2+1.6*j
        m.box(x,-.59,8.134,.459,1.341,.221,'6d6458',STONE)
        if j%2==0:p.put('harbor_bollard',x,.158,7.98,-pi/2)
        if j%4==0:p.lamp(x+.64,7.8,.151)
    for x in (-29.167,-24.617,-19.102,-13.739,-6.088,1.731,8.842,15.232,18.784,24.688):
        p.lamp(x,-4.239,.248 if -24.36<x<-8.5 else .048)
    # Freight platform and clocks.
    m.box(XT,.071,.325,16.082,.395,6.041,'918476',TARMAC)
    m.box(XT,.194,3.245,16.22,.203,.236,BUFF,PLASTER)
    p.put('north_terminus',XT,.266,ZT)
    p.put('signal_go',18.1,.013,2.41,pi)
    p.put('water_column',-6.791,.037,2.088)
    for j in range(8):
        p.lights.append([XT+(j-3.5)*1.645,2.106,ZT+3.287,2.07,.87])
    # Leave clear lanes between the arcades and the traders' awnings.
    m.box(XH,.027,-11.713,13.86,.118,10.696,'a59786',TARMAC)
    m.box(XH,.076,ZH,11.707,.036,6.982,'867767',STONE)
    p.put('north_exchange',XH,.094,ZH)
    for x in [-1.746,0,1.746]:p.lights.append([x+XH,2.264,ZH+2.389,2.62,.96])
    for sign in (-1,1):
        p.lamp(XH+sign*2.526,-9.766,.092)
        for j in range(2):
            x=XH+sign*(3.765+1.984*j)
            p.put('valley_stall',x,.086,-8.823-.182*j,.089*sign,.831)
    for j in range(2):
        p.put('harbor_dray',XH-1-j*4,.055,-5.81,pi+.08*j,.91)
        p.put('harbor_grain',XH-1-j*4,.432,-5.81,pi+.08*j,.77)
    p.spot('trade',XT,7.02,-.85)
    p.spot('exchange',XH,8.21,ZH)
    p.spot('silo',-17.,6.1,-.73)
    p.props["walks"]=[[.762,.289,2.237,15.842,.289,2.237],[-22.44,.07,-4.788,23.443,.07,-4.788],
                     [-27.4,.081,6.11,22.58,.081,6.11],[-10.323,.104,-7.115,1.75,.104,-7.115],
                     [-8.047,.09,-3.456,-8.047,.09,1.496],[-23.67,2.551,-19.831,23.73,2.551,-19.831]]
    for x in STAIRS:
        p.props["walks"].append([x,.079,-13.398,x,.079,-6.917])
        p.props["walks"].append([x,.077+STEP_RISE,-13.64-STEP_DEPTH*.5,
                                 x,.077+STEP_COUNT*STEP_RISE,-13.64-(STEP_COUNT-.5)*STEP_DEPTH])
    p.forest(6800,contours,lambda x,y,z:z<-27 or (abs(x)>32 and abs(z-4)>3.967),density=.968)
    def cleared(x,z):
        return ((-32<x<32 and -27<z<10) or abs(z-4)<3.219
                or (-34.157<x<-30.5 and -3.561<z<1.13)
                or (31<x<33.63 and -17.16<z<-6.729))
    dress_hills(p,contours,cleared)

def library():
    return [terminal(),storehouse(),beacon()]

def north():
    p=Place("E")
    p.water=-1.25
    streets(p)
    waterfront(p)
    merchant_quarter(p)
    return p


# Repeated floor framing and window stonework are instanced five times in E.
# Each warehouse's masonry, gable, hoist and door leaves are built separately.
def _bond_frame(name):
    m=Mesh(name)
    m.box(0,.228,0,4.916,.446,5.5,'6b6054',STONE)
    for yy in (.51,2.299,3.917,5.547):
        m.box(0,yy,0,4.938,.097,5.517,'92785c',PLASTER)
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            for s in (-1,1):
                h._quoin(m,s*2.304,2.646,.521,5.532,.25,.176,12)
                for i,yy in enumerate((1.432,3.132,4.717)):
                    x=s*1.463
                    h._sash(m,x,yy,2.687,.727,.861,i==1 and side==1,ASH,2,1,0)
                    for j in (-1,0,1):
                        h._panel(m,x+j*.216,yy,2.763,.027,.789,IRONBLUE,IRONWORK)
                    h._panel(m,x,yy-.606,2.694,.206,.207,IRONBLUE,IRONWORK)
                    m.rod((x,yy-.606,2.753),(x,yy-.606,2.686),.051,'99794f',METAL,6)
            for j in range(3):
                y=.483+j*1.626
                m.box(0,y-.044,2.784,1.676,.087,.34,'a79070',PLASTER)
                m.box(0,y+1.52,2.749,1.624,.124,.248,'ab926d',PLASTER)
                if side<0:
                    _bay_doors(m,y,'625447',False)
        with m.at(side*2.374,0,0,side*pi*.5):
            for i in (-1.862,-.613,.613,1.862):
                for j in range(3):
                    h._sash(m,i,1.426+1.612*j,.013,.696,.985,j==1,ASH,1,1)
        m.rod((side*2.443,.11,2.304),(side*2.443,5.464,2.304),.046,BLUE,IRONWORK,8)
        for i in range(5):
            m.cyl(side*2.443,.267+i*1.216,2.304,.066,.096,BRASS,METAL,8)
    return m


def _bay_doors(m,y,paint,ajar):
    """Battened leaves on strap hinges. Open bays have a safety chain."""
    m.box(0,y+.729,2.691,1.441,1.47,.062,'211f1d',TIMBER)
    for s in (-1,1):
        with m.at(.704*s,y,2.763,s*1.44 if ajar else 0):
            m.box(-s*.341,.725,0,.683,1.414,.064,paint,TIMBER)
            for i in range(5):
                h._panel(m,-s*(i+.5)*.134,.725,.036,.125,1.396,
                         tint(paint,(.85,1.08,.95,1.12,.9)[i]),TIMBER)
            for z in ([.041,-.043] if ajar else [.041]):
                for yy in (.174,1.26):
                    m.box(-s*.325,yy,z,.635,.067,.032,IRONBLUE,IRONWORK)
                if z>0:
                    h._stroke(m,(-s*.629,.227),(-s*.071,1.19),.045,.059,tint(paint,1.43),TIMBER)
    if ajar:
        h._panel(m,0,y+.71,2.742,1.354,1.28,INK,IRONWORK,(.4,.4,.74,.66))
        for s in (-1,1):
            m.beam((s*.678,y+.463,2.784),(0,y+.341,2.827),.021,'aa8b51',METAL)


def _bond_number(m,n,y,z):
    """Cast raised Roman numerals on blue-black enamel, legible from the rails."""
    if not n:return
    letters=('I','II','III','IV','V')[n-1]
    m.box(0,y,z,1.04,.518,.079,ASH,PLASTER)
    m.box(0,y,z+.042,.954,.437,.036,BLUE,ENAMEL)
    for i,ch in enumerate(letters):
        x=(i-.5*(len(letters)-1))*(.197 if n!=4 else .296)
        if ch=='I':
            m.box(x,y,z+.079,.063,.34,.055,'e0c387',BRASSWORK)
            for dy in (-.147,.147):
                m.box(x,y+dy,z+.083,.155,.044,.054,'e0c387',BRASSWORK)
        else:
            for side in (-1,1):
                m.beam((x+side*.145,y+.159,z+.086),(x,y-.154,z+.086),.062,
                       'e0c387',BRASSWORK,.044)
    for s in (-1,1):m.box(s*.41,y,z+.072,.046,.048,.029,BRASS,BRASSWORK)


def _ridge_vents(m,n,top):
    """Malt bins breathe through one long louvred lantern or rotating cowls."""
    if n in (2,5):
        for z in ((-1.53,.04) if n==2 else (-1.47,.94)):
            m.cyl(0,top-.14,z,.244,.331,IRONBLUE,IRONWORK,10)
            m.cyl(0,top+.151,z,.32,.334,'344d49',ROOF,10,.287,caps=False)
            for dy in (.206,.314,.421):
                m.cyl(0,top+dy,z,.34,.041,'698179',METAL,10,caps=False)
            m.cyl(0,top+.475,z,.413,.259,COPPERDARK,ROOF,10,.047)
            m.cyl(0,top+.729,z,.046,.097,OLDGOLD,BRASSWORK,6,.028)
    elif n==3:
        m.box(0,top-.156,0,1.051,.894,3.815,'313839',IRONWORK)
        for s in (-1,1):
            for i in range(4):
                m.box(s*.553,top-.109+i*.107,0,.084,.046,3.866,'66827a',TIMBER)
            for j in range(6):
                m.box(s*.583,top+.056,(j-2.5)*.748,.069,.516,.066,'705136',TIMBER)
        with m.at(rot=pi*.5):
            m.roof(0,top+.287,0,4.163,.354,1.535,'47655e',.217)
    elif n==4:
        for sign in (-1,1):
            with m.at(sign*1.477,top-.954,-.343,sign*pi*.5):
                m.prism((0,0,0),(1.262,0,0),(0,.034,.024),(0,.496,-.785),
                        '43575b',DARK_GLASS)
                for j in range(7):
                    m.beam(((j-3)*.418,-.488,.821),((j-3)*.418,.524,-.743),.052,IRON,IRONWORK)
                for u in (-1,0,1):
                    m.box(0,.487*u+.045,-.782*u+.037,2.606,.052,.052,STEEL,METAL)


def _hoist(m,n):
    # Timber overhang at the middle lucam. The adjacent stores have an iron
    # cathead or a sheltered weighing hatch instead of identical hanging loads.
    if n==2:
        m.box(0,6.432,3.009,1.534,1.704,1.099,'664835',TIMBER)
        for i in range(12):
            h._panel(m,(i-5.5)*.122,6.437,3.564,.113,1.633,
                     tint('795337',.8+.077*(i%4)),TIMBER)
        with m.at(rot=pi*.5):
            m.roof(-2.769,7.256,0,2.128,.686,1.913,'355c57',k=ROOF)
        for z in (3.845,1.699):
            m.face([(-.92,7.245,z),(.92,7.245,z),(0,7.951,z)],
                   '715236',TIMBER,(0,0,1 if z>3 else -1))
        for s in (-1,1):
            m.beam((s*.722,5.632,2.639),(s*.693,6.06,3.539),.133,'67452d',TIMBER)
            m.box(s*.72,6.459,3.621,.103,1.734,.149,'433326',TIMBER)
            m.beam((s*.959,7.243,3.843),(0,7.963,3.843),.095,BUFF,TIMBER)
            m.box(s*.788,6.513,3.141,.105,1.586,.12,'533b2e',TIMBER)
        for j in range(4):
            m.box(0,6.721+j*.104,3.628,.865,.063,.124,BLUE,IRONWORK)
        _bond_number(m,n,6.247,3.625)
    elif n==4:
        # A low iron canopy leaves the weigh-house doors and the top jib clear.
        m.prism((0,2.283,3.052),(2.367,0,0),(0,.034,.005),(0,-.085,.426),
                '476b62',ROOF)
        for x in (-2.147,-.842,.842,2.147):
            m.beam((x,2.351,2.668),(x,2.18,3.513),.065,IRON,IRONWORK)
            m.beam((x,1.887,2.693),(x,2.219,3.217),.052,IRON,IRONWORK)
        m.box(0,2.141,3.475,4.803,.118,.088,IRON,IRONWORK)
    reach=(3.559,3.567,3.459,3.287,3.499)[n-1]
    mat=IRONBLUE if n in (3,4) else '634532'
    style=IRONWORK if n in (3,4) else TIMBER
    m.box(0,5.646,(reach+2.74)/2,.144,.147,reach-2.482,mat,style)
    for s in (-1,1):
        m.beam((s*.562,5.367,2.653),(s*.051,5.616,reach-.093),.071,mat,style)
    m.rod((-.119,5.548,reach),(.119,5.548,reach),.131,OLDGOLD,METAL,12)
    m.rod((-.137,5.548,reach),(.137,5.548,reach),.057,IRON,IRONWORK,8)
    level=(.846,2.374,3.84,3.532,1.691)[n-1]
    for dz in (-.088,.088):
        m.rod((0,5.555,reach+dz),(0,level+.639,reach+dz),.019,'785939',TIMBER,5)
    m.rod((-.068,level+.639,reach),(.068,level+.639,reach),.098,STEEL,METAL,9)
    if n in (1,2,5):
        for side in (-1,1):
            for sign in (-1,1):
                eye=(side*.336,level+.359,reach+sign*.298)
                m.beam((0,level+.639,reach),eye,.019,IRONBLUE,IRONWORK)
                m.beam(eye,(side*.381,level,reach+sign*.318),.019,IRONBLUE,IRONWORK)
            m.box(0,level-.063,reach+side*.271,.81,.099,.074,IRON,IRONWORK)
        m.box(0,level,reach,.827,.084,.694,'846140',TIMBER)
        return level+.04,reach
    m.beam((0,level+.639,reach),(0,level+.136,reach),.04,IRON,IRONWORK)
    m.beam((0,level+.137,reach),(.086,level+.19,reach),.044,IRON,IRONWORK)


def _bond_skin(m,n):
    brick=('854937','653f36','90583e','a18a70','71483d')[n-1]
    paint=('5d4433','31524c','6c4833','3a4a4e','645343')[n-1]
    roof=('414349','35454a','414844','3e4b52','49464a')[n-1]
    rise=(1.998,2.151,1.801,1.668,2.048)[n-1]
    top=5.566+rise
    m.box(0,2.786,0,4.754,5.528,5.344,brick,MASONRY)
    with m.at(0,5.566,0,pi*.5):
        m.roof(0,0,0,5.338,rise,4.995,roof,.0,k=SLATES)
    for side in (-1,1):
        with m.at(rot=0 if side==1 else pi):
            m.face([(-2.451,5.499,2.68),(2.451,5.499,2.68),(0,top+.027,2.68)],brick,MASONRY,Z)
            for sign in (-1,1):
                if n in (1,2,5):
                    for i in range(7):
                        y=5.701+i*rise/6.79
                        x=sign*(2.266-.325*i)
                        m.box(x,y,2.677,.383,.614,.299,tint(brick,.929),MASONRY)
                        m.box(x,y+.341,2.674,.406,.082,.364,ASH,PLASTER)
                else:
                    m.beam((sign*2.49,5.628,2.688),(0,top+.096,2.688),.192,BUFF,PLASTER,.231)
                    m.beam((sign*2.486,5.55,2.782),(0,top+.012,2.782),.066,'86735d',STONE)
                    m.box(sign*2.39,5.654,2.68,.243,.428,.25,ASH,MORTAR)
            if n in (1,2,5):
                m.box(0,top+.269,2.678,.347,.349,.334,ASH,PLASTER)
            if side<0:
                h._porthole(m,0,6.127,2.686,.351,n==1)
                continue
            for j in range(3):
                _bay_doors(m,.483+1.626*j,paint,(n,j) in ((1,1),(2,2),(3,0),(4,0),(5,1)))
            if n!=2:
                _bond_number(m,n,6.225,2.723)
                if n in (1,5):
                    h._porthole(m,0,6.925,2.687,.264,n==1)
                else:
                    for i in range(3):
                        m.box(0,6.58+.09*i,2.734,.79-i*.184,.046,.127,IRONBLUE,IRONWORK)
    _ridge_vents(m,n,top)
    return _hoist(m,n)


def storehouse():
    # Atlas towns still need one complete, self-contained bonded store.
    m=_bond_frame('north_bond')
    _bond_skin(m,1)
    return m

def beacon():
    m=Mesh('north_light')
    m.cyl(0,-.31,0,1.313,.651,BASALT,STONE,18,1.171)
    m.cyl(0,.211,0,1.09,4.23,'ccbea3',PLASTER,24,.732)
    for yy,rad,width,col in [(.412,1.124,.173,'776853'),(1.971,.972,.136,'925546'),
        (2.21,.932,.354,'8c4b36'),(3.842,.832,.118,'975241'),(4.293,.858,.119,ASH)]:
        m.cyl(0,yy,0,rad,width,col,MASONRY,24,rad-.021)
    for j in range(4):
        with m.at(0,0,0,j*pi*.5):
            if j==1:h._door(m,0,.967)
            h._sash(m,0,2.98,.87,.26,.599,j%2,ASH,1,1)
    m.cyl(0,4.411,0,.827,.289,IRON,METAL,24,1.01)
    m.cyl(0,4.657,0,1.159,.111,'414948',IRONWORK,28)
    m.cyl(0,4.747,0,.529,.801,'ffd484',LAMP,12)
    for j in range(16):
        a=j*TAU/16
        for r,hgt,col in [(1.08,.478,IRON),(.584,.923,IRONBLUE)]:
            m.cyl(r*cos(a),4.758,r*sin(a),.024,hgt,col,IRONWORK,6)
        for y in [4.993,5.221]:
            m.beam((1.08*cos(a),y,1.08*sin(a)),(1.08*cos(a+TAU/16),y,1.08*sin(a+TAU/16)),.038,IRON,IRONWORK)
    m.cyl(0,5.583,0,.792,.119,IRON,METAL,16)
    m.cyl(0,5.692,0,.833,.477,COPPERDARK,ROOF,16,.181)
    h._pinnacle(m,0,6.082,0,.831)
    return m


def waterfront(p):
    m=p.m
    rng=p.rng
    # Twin piers with a steam winch between the vessel and the freight platform.
    docks._jetty(m,-20.676,-16.62,8.08,19.73,.188,7)
    docks._jetty(m,-6.487,-9.234,8.08,16.42,.186,6)
    docks._jetty(m,17.555,14.157,8.08,21.62,.178,8,True)
    for x,z,r in [(-17.718,11.977,0.),(-19.59,17.721,pi+.15),(-7.472,10.733,0.121)]:
        p.put('harbor_derrick',x,.194,z,r)
    free=[]
    for j in range(46):
        x=rng.uniform(-20.161,-18.414) if j<26 else rng.uniform(-8.97,-7.155)
        z=rng.uniform(8.675,15.191) if j<26 else rng.uniform(12.438,16.137)
        kind=['harbor_cask','harbor_crate','harbor_grain'][j%3]
        if j and min(hypot(a-x,b-z) for a,b in free)<.63:continue
        free.append((x,z))
        rot,sz=rng.uniform(-.31,.48),rng.uniform(.77,1.094)
        deck=.188 if j<26 else .186
        p.put(kind,x,deck,z,rot,sz)
        if kind=='harbor_crate' and sz>.96:
            p.put(kind,x,deck+.541*sz,z,rot+.062,.772)
    # Lighters are fast to the pier heads. The grain skids occupy the open
    # forward hold and leave both the folded tarpaulin and the bitts clear.
    for x,z,r,bollard in [(-15.281,14.019,pi/2,-16.839),(-22.088,13.166,-pi/2,-20.43),
                          (-5.20,12.918,pi/2,-6.723),(2.169,10.18,pi,None)]:
        p.put("harbor_lighter",x,p.water,z,r)
        with m.at(x,p.water,z,r):
            for s in (-1,1):
                for dx in (.177,1.018):
                    p.put("harbor_grain",*m.point((dx,.407,s*.291)),r,.721)
        for s in (-1,1):
            if bollard is None:
                start=(x+s*1.803,p.water+.587,z-.416)
                end=(.8 if s<0 else 4.,.398,7.98)
            else:
                start=(x-.416*sin(r),p.water+.587,z+s*1.803)
                dz=-1.029 if x>-6 and s<0 else s*2.257
                end=(bollard,.364,z+dz)
                p.put('harbor_bollard',bollard,.186,end[2])
            docks._cable(m,start,end,.087,.021,docks.HEMP)
    for x,z,r in [(-12.164,16.112,pi/2),(9.,10.603,pi),(-25.64,14.783,-pi/2)]:
        p.put('harbor_tug',x,p.water,z,r)
        p.steam.append([x-1.04*cos(r),p.water+3.219,z+1.04*sin(r),.302])
    m.cyl(15.843,-2.,21.423,2.096,2.389,'756858',STONE,28,1.93)
    m.cyl(15.843,.372,21.423,1.99,.24,BUFF,PLASTER,28)
    p.put('north_light',15.843,.633,21.423,.492)
    p.lights.append([15.843,5.798,21.423,6.18,1.52])
    p.lamp(15.71,9.431,.178)
    p.lamp(-19.963,11.12,.188)
    p.put('harbor_rescue',14.479,.178,12.658,-pi*.5)
    p.put('harbor_rescue',-8.871,.186,9.021,pi*.5)
    for x,z,rot,sz in [(17.03,13.175,.1,.954),(16.344,13.12,-.04,.863),
                       (16.892,13.788,-.119,.701)]:
        p.put('harbor_crate',x,.178,z,rot,sz)
    for start,end in ((-15.2,-12),(-12,-9.33),(-5.6,-2.4),(-2.4,.8),(.8,4),
                      (4,7.2),(7.2,10.4),(10.4,13.6)):
        span=(end-start-.38)*.5
        for i in (.5,1.5):
            p.put("harbor_fence",start+.19+i*span,.167,8.059,0,span/1.917)
    for x in [2.76,10.98,20.214,-12.65]:
        p.put('harbor_bench',x,.064,7.306,pi)

def _quayside_stores(p):
    m=p.m
    p.meshes.append(_bond_frame('north_aisles'))
    # The west apron now supports the entire stockpile, including the outside
    # edge of the skids. The line remains clear from z=3.05 all the way east.
    m.box(-16.423,.107,-.685,15.877,.282,7.301,'887664',TARMAC)
    m.box(-16.423,.121,2.931,15.91,.266,.146,'7c7266',STONE)
    m.box(24.48,.002,-.574,11.779,.176,6.964,'907e69',TARMAC)
    m.box(24.48,.017,2.896,11.845,.162,.119,ASH,PLASTER)
    for xx in (-23.789,-19.079,-13.73,-9.208,19.248,24.217,29.691):
        m.box(xx,.152 if xx<0 else .034,3.014,.349,.215 if xx<0 else .118,
              .079,'5a4e42',TIMBER)
    for n,(xx,y,z,yaw,sz) in enumerate([
            (-21.761,.242,-1.14,0,1),(-16.423,.242,-1.14,0,1),(-11.085,.242,-1.14,0,1),
            (21.562,.085,-.893,-.055,.974),(27.463,.085,-.856,.035,.876)],1):
        p.put('north_aisles',xx,y,z,yaw,sz)
        with m.at(xx,y,z,yaw,sz):
            load=_bond_skin(m,n)
            if load:
                pos=m.point((0,load[0],load[1]))
                p.put('harbor_grain' if n!=5 else 'harbor_crate',*pos,yaw,.671*sz)
            # Portable timber steps from loading apron to the raised door sill.
            for j in range(4):
                hgt=.393-.094*j
                m.box(0,hgt/2,2.986+j*.147,1.175,hgt,.148,'836043',TIMBER)
        if n<=3:
            for s in (-1,1):
                for k in range(2 if n==2 else 3):
                    p.put('harbor_grain',xx+s*(1.087+.63*k),.248,2.117,
                          s*(.019+.023*n-.013*k),.679 if k else .73)
                if n!=2 or s==1:p.put('harbor_crate',xx+s*1.486,.252,2.657,-.026,.861)
                if n==1:p.put('harbor_cask',xx+s*2.159,.248,2.634,.3,.824)
    # Slightly narrower trans-shipment shed leaves a lane to the main street.
    m.box(-27.504,-.014,-.774,6.259,.139,5.217,'897a67',TARMAC)
    m.box(-31.844,-.083,-1.128,2.811,.177,3.021,'726656',STONE)
    p.put('valley_elevator',-27.524,.059,-.71,.017,.89)
    p.put('water_tower',-31.872,.006,-1.118,0,.741)
    p.put('valley_shed',-3.82,.026,-.467,0,.899)
    for x,y,z in [(-4.326,-.004,2.157),(-1.683,-.004,2.421),(19.211,.09,2.471)]:
        p.put('harbor_dray',x,y,z,.023,.824)
        p.put('harbor_grain',x-.073,y+.344,z,.023,.692)
    for x,z,name,yaw,size in [
            (20.59,2.281,'cask',.23,.94),(20.98,2.676,'cask',.58,.78),
            (23.322,2.373,'grain',.076,.87),(24.165,2.365,'crate',-.148,.84),
            (25.963,2.132,'crate',.108,1.),(25.221,2.603,'crate',-.173,.72),
            (28.572,2.273,'grain',.227,.812),(29.264,2.411,'cask',.088,.94)]:
        p.put('harbor_'+name,x,.091,z,yaw,size)
    # A clear gap between the two rows of sheds for carts and station staff.
    for i in range(3):
        xx=-14.736-i*5.91
        p.put('valley_barn' if i%2==0 else 'mill',xx,0,-10.534,pi/2,.933)
        if i==1:p.put('harbor_dray',-18.542,.048,-6.219,.103,.762)
        else:p.put('harbor_dray',xx+1.05,-.004,-7.264,.017,.762)
    for x,z in [(-15.983,-7.386),(-19.712,-6.336),(-27.767,-7.615)]:
        p.put('harbor_cask',x,.048 if z>=-6.725 else -.005,z,.272,.897)


def _bank_steps(m,x):
    # The two stairs approach the terrace from the market and east court.
    for j in range(STEP_COUNT):
        y=.061+STEP_RISE*(j+1)
        z=-13.64-(j+.5)*STEP_DEPTH
        m.box(x,(y-.14)*.5,z,1.421,y+.14,STEP_DEPTH+.001,
              '8c7e6d' if j%2==0 else '958876',STONE,bottom=False)
        m.box(x,y-.016,z+STEP_DEPTH*.5-.011,1.427,.032,.04,SALT,PLASTER,bottom=False)
    for s in (-1,1):
        xx=x+s*.709
        m.beam((xx,.126,-13.621),(xx,2.732,-17.862),.187,STK,STONE,.254)
        m.beam((xx,.559,-13.621),(xx,3.165,-17.862),.057,IRONBLUE,IRONWORK)
        for k in range(8):
            z=-13.645-k*.601
            y=.205+k*.369
            if k==0:
                m.box(xx,.285,z,.249,.498,.241,ASH,PLASTER)
                m.box(xx,.528,z,.269,.071,.263,SALT,PLASTER)
            else:
                m.box(xx,y+.165,z,.045,.408,.05,IRONBLUE,IRONWORK)
        m.cyl(xx,.539,-13.645,.053,.097,OLDGOLD,BRASSWORK,6,.026)


def _terrace(p):
    m=p.m
    # A full return under the ends of the upper road, with a sandstone parapet
    # and arched entrances to the merchants' cellars in the retaining wall.
    m.box(0,1.191,-19.782,52.,2.604,3.417,'88755b',STONE)
    m.box(0,2.297,-22.458,51.988,.418,5.181,'918574',TARMAC)
    m.box(0,2.558,-18.457,52.112,.19,1.294,SALT,PLASTER)
    m.box(0,.142,-18.023,52.08,.368,.218,'615a4d',STONE)
    m.box(0,2.423,-17.984,52.079,.14,.286,'ad9a7c',PLASTER)
    p.road(0,-19.89,51.827,1.82,2.541)
    for x in STAIRS:_bank_steps(m,x)
    piers=[-24.78+2.137*j for j in range(24)]
    piers[6]-=.345
    for j,xx in enumerate(piers):
        m.box(xx,1.318,-17.983,.448,2.672,.474,'786c5b',STONE)
        m.box(xx,2.644,-17.973,.538,.163,.536,'b5a889',PLASTER)
        if j in (0,3,6,10,13,17,20,23):p.lamp(xx,-17.94,2.725)
        if j==0:continue
        xm=(piers[j-1]+xx)/2
        if min(abs(xm-x) for x in STAIRS)<.91:continue
        gap=xx-piers[j-1]
        # Railing between stone posts, interrupted at the stair landings.
        for yy in (2.772,3.096):
            m.box(xm,yy,-18.134,gap,.038,.042,IRONBLUE,IRONWORK)
        for k in range(6):
            m.box(xx-gap*k/6,2.887,-18.134,.033,.471,.034,IRON,IRONWORK)
        if j in (1,3,5,8,14,16,18,20,22):
            with m.at(xm,0,-18.077):
                h._arc_band(m,0,1.275,.008,.607,.117,.157,ASH,STONE,9,True)
                h._panel(m,0,.673,.193,1.193,1.267,'58493b',TIMBER)
                for s in (-1,1):
                    m.box(s*.666,.66,.126,.125,1.264,.157,ASH,STONE)
                for i in range(7):
                    angle=pi*i/7
                    m.face([(0,1.274,.191),(.604*cos(angle),1.274+.604*sin(angle),.191),
                            (.604*cos(angle+pi/7),1.274+.604*sin(angle+pi/7),.191)],INK,IRONWORK,Z)
                for yy in (.28,1.07):
                    h._panel(m,0,yy,.199,1.095,.055,IRONBLUE,IRONWORK)
                h._panel(m,0,.691,.199,.044,1.19,IRONBLUE,IRONWORK)
    # Short returns guard the exposed corners where the upper road meets
    # the hillside. The approach to both stairs stays open.
    for s,x0 in [(-1,piers[0]),(1,piers[-1])]:
        x=s*25.737
        m.box(x,1.318,-17.983,.447,2.672,.474,'786c5b',STONE)
        m.box(x,2.644,-17.973,.523,.163,.536,'b5a889',PLASTER)
        for yy in (2.772,3.096):
            m.box((x0+x)/2,yy,-18.134,abs(x-x0),.038,.042,IRONBLUE,IRONWORK)
            m.box(x,yy,-19.586,.042,.038,2.904,IRONBLUE,IRONWORK)
        for i in range(1,4):
            m.box(x0+(x-x0)*i*.25,2.887,-18.134,.033,.471,.034,IRON,IRONWORK)
        for i in range(9):
            m.box(x,2.791,-18.134-.363*i,.044,.659,.044,IRON,IRONWORK)
    m.box(0,-.043,-16.686,51.87,.16,2.585,'8c7f6b',TARMAC)
    # A low-pressure main runs along the cellar heads and turns through the
    # stonework before it reaches the stairs. Keep the loading arches free.
    for x0,x1 in ((-24.78,-12.303),(11.549,24.371)):
        z=-17.65
        docks._tube(m,[(x0,2.146,-17.962),(x0,2.146,z),(x1,2.146,z),
                       (x1,2.146,-17.962)],.071,'3d4a46',IRONWORK,8)
        for x in piers:
            if x<x0-.01 or x>x1+.01:continue
            m.box(x,2.111,-17.727,.112,.167,.184,IRONBLUE,IRONWORK)
            m.rod((x-.052,2.146,z),(x+.052,2.146,z),.092,'9a724c',METAL,8)
    for x,z in [(-22.219,-16.911),(-21.691,-16.832),(-21.889,-16.373),
                (-14.908,-16.914),(-13.913,-16.793)]:
        p.put('harbor_cask',x,.037,z,.227,.84)
    p.put('harbor_dray',-16.818,.037,-15.852,.188,.828)
    p.put('harbor_crate',-16.914,.385,-15.834,.188,.8)


def _inn(p):
    # Pub overlooking the quay. Leaded bays, an anchor board, and the corner
    # smoking room with a copper roof distinguish it from the adjoining houses.
    m=p.m
    x,z=-11.47,-23.168
    with m.at(x,2.505,z,-.035):
        m.box(0,1.934,0,4.831,3.868,2.849,'804530',MASONRY)
        m.box(0,.127,0,4.955,.254,2.928,'827563',STONE)
        m.box(0,3.804,0,4.986,.164,2.984,BUFF,PLASTER)
        m.roof(0,3.892,0,5.128,1.179,3.193,'41484c',.329,k=SLATES)
        for s in (-1,1):
            h._stack(m,s*1.824,4.238,-.075,1.147,.561,.415,'874a35',2)
            h._quoin(m,s*2.34,1.419,.229,3.737,.176,.137,11)
            h._oriel(m,s*1.366,.146,1.427,1.541,1.257,'57332a',True)
            h._loft(m,s*1.145,4.074,1.28,'84503d',s==1)
            for j in range(2):
                h._sash(m,s*1.746,2.206+1.017*j,1.433,.641,.651,j==0,ASH,2,1,1)
            with m.at(s*2.411,0,0,s*pi/2):
                for xx in (-.704,.704):
                    for yy in (.823,2.208,3.221):
                        h._sash(m,xx,yy,.013,.536,.656,yy<1,ASH,1,1)
        h._door(m,0,1.424,'443029')
        m.box(0,1.522,1.545,4.704,.248,.259,'633326',ENAMEL)
        for yy in (1.405,1.642):
            m.box(0,yy,1.704,4.726,.047,.064,'be9656',BRASSWORK)
        for u in (-1.42,1.42):h._panel(m,u,1.526,1.681,1.353,.069,OLDGOLD,BRASSWORK)
        h._oriel(m,0,1.735,1.416,1.605,1.149,'584330',True)
        h._sash(m,0,3.319,1.424,.702,.582,False,BUFF,2,1)
        # Copper-clad western lookout turret carried on stone corbels.
        with m.at(-2.135,3.024,.802):
            m.cyl(0,0,0,.589,1.348,'90553d',MASONRY,8)
            m.cyl(0,.914,0,.651,.137,BUFF,PLASTER,8)
            m.cyl(0,1.283,0,.695,.152,IRONBLUE,IRONWORK,8)
            m.cyl(0,1.412,0,.77,1.537,COPPERDARK,ROOF,8,.106)
            h._pinnacle(m,0,2.908,0,.707)
        # The anchor is modelled as brass relief on a dark swinging board.
        m.box(2.207,2.049,1.845,.068,.077,.873,IRON,IRONWORK)
        m.beam((2.207,2.309,1.457),(2.207,2.056,2.051),.055,IRON,IRONWORK)
        with m.at(2.207,1.493,2.026,pi*.5):
            for s in (-1,1):
                m.box(s*.131,.421,0,.025,.253,.022,OLDGOLD,BRASSWORK)
            h._profile(m,0,0,-.054,.332,.108,12,BRASS,BRASSWORK)
            for s in (-1,1):
                h._profile(m,0,0,.056*s,.291,.015*s,12,BLUE,ENAMEL)
                h._stroke(m,(0,-.203),(0,.171),s*.079,.046,BRASS,BRASSWORK)
                h._stroke(m,(-.129,.091),(.129,.091),s*.079,.033,BRASS,BRASSWORK)
                for k in (-1,1):
                    h._stroke(m,(0,-.211),(.164*k,-.065),s*.079,.046,BRASS,BRASSWORK)
        for xx,zz in [(-1.652,1.973),(-.786,2.134),(1.489,1.968)]:
            a,b,c=m.point((xx,0,zz))
            p.put('harbor_cask',a,b,c,.13,.789)
        for s in (-1,1):
            m.box(s*.583,1.54,1.747,.041,.044,.31,BRASS,BRASSWORK)
            h._gaslight(m,s*.583,1.544,1.872,.657)
        p.steam.append([*m.point((-1.824,5.692,-.075)),.132,.24])
    # Salvaged barrel-head outside the public house with two pewter tankards.
    with m.at(-14.979,2.506,-23.124):
        docks._profile(m,0,0,0,[(0,.166),(.06,.188),(.344,.18),(.39,.151)],
                       '775538',TIMBER,12)
        for y in (.051,.31):
            m.cyl(0,y,0,.191,.023,IRONBLUE,IRONWORK,12,caps=False)
        m.cyl(0,.381,0,.286,.042,'9a6945',TIMBER,14)
        for s in (-1,1):
            x,z=.159*s,-.076*s
            m.cyl(x,.423,z,.047,.097,'aba598',METAL,8,.039)
            m.cyl(x,.52,z,.033,.002,'684430',ENAMEL,8)
            m.box(x+.044*s,.473,z,.032,.041,.019,'aba598',METAL)


def _upper_street(p):
    m=p.m
    # Short runs of terraced shops with a pub, two yards and access alleys.
    _inn(p)
    row=[(7,-23.528,-22.381,.058,.801),(6,-20.509,-22.722,.044,.882),
         (2,-17.313,-22.859,.116,.836),(3,-6.811,-23.181,-.044,.937),
         (5,-3.456,-22.669,-.072,.851),(0,-.394,-22.623,-.069,.811),
         (4,4.365,-23.682,.091,.844),(1,7.506,-23.73,.084,.815),
         (2,13.397,-22.689,.024,.834),(1,16.634,-22.558,.023,.916),
         (7,20.659,-23.32,.134,.751),(3,23.762,-22.974,.127,.844)]
    for j,(i,x,z,a,sz) in enumerate(row):
        p.put('row%02d'%i,x,2.505,z,a,sz)
        if j in (1,3,7,9):
            width=(3.16,3.262,3.096,3.238,3.212,3.149,3.046,3.138)[i]
            dx=(width*.5-.299)*sz*(-1 if i%2 else 1)
            height=5.558 if i in (3,6) else 5.728
            p.steam.append([x+dx*cos(a)-.224*sz*sin(a),2.505+height*sz,
                            z-dx*sin(a)-.224*sz*cos(a),.116,.2])
    rng=random.Random(8791)
    for j in range(15):
        x=-24.88+j*3.495+rng.uniform(-.467,.467)
        z=rng.uniform(-27.647,-26.023)
        p.put('elm%d'%(j%4),x,contours(x,z)-.051,z,rng.random()*pi,rng.uniform(.726,1.207))
    for j,(x,z) in enumerate([(-15.329,-21.062),(-8.274,-21.282),(1.811,-21.514),
                              (9.963,-22.098),(18.781,-21.123),(21.293,-21.482)]):
        p.put('elm%d'%(j%4),x,2.452,z,.74*j,.741 if j!=3 else .965)
        for i in range(4):
            a=i*pi*.5+.321
            p.put('bush%d'%((i+j)%4),x+.379*cos(a),2.482,z+.379*sin(a),a,.613)
    for x,z,yaw in [(-15.544,-23.124,pi*.5),(-14.414,-23.124,-pi*.5),
                    (2.51,-22.685,-pi*.5),(10.477,-21.334,-.06)]:
        p.put('harbor_bench',x,2.506,z,yaw,.885)
    p.put('harbor_bench',18.911,2.541,-20.52,.158,.885)
    p.put('harbor_pillarbox',-14.094,2.505,-21.425,.087,.834)
    p.put('harbor_dray',5.725,2.505,-21.728,-.113,.765)
    p.put('harbor_crate',5.612,2.828,-21.726,.103,.695)
    p.lamp(-13.796,-21.006,2.506)
    p.lamp(8.731,-20.969,2.506)


def _fountain(p):
    """Small cast-iron drinking fountain at the fork of the two market aisles."""
    m=p.m
    with m.at(XH,.086,-8.611):
        m.cyl(0,0,0,.762,.073,'958975',STONE,16)
        m.cyl(0,.072,0,.631,.064,'b3a58d',PLASTER,16)
        m.lathe(0,.13,0,[(0,.421),(.071,.46),(.212,.552),(.25,.604),
                     (.303,.602),(.322,.534),(.234,.462)],'455755',METAL,14)
        m.cyl(0,.375,0,.527,.008,'4c7475',DARK_GLASS,16)
        m.lathe(0,.351,0,[(0,.223),(.081,.211),(.112,.15),(.41,.106),
                     (.555,.126),(.642,.269),(.696,.292),(.742,.073)],IRONBLUE,IRONWORK,12)
        m.cyl(0,1.047,0,.113,.154,OLDGOLD,BRASSWORK,10,.036)
        for j in range(4):
            with m.at(rot=j*pi*.5):
                m.rod((0,.816,.059),(0,.816,.284),.046,BRASS,BRASSWORK,7)
                for k in range(5):
                    def spout(t):return (0,.815-.433*t*t,.282+.164*t)
                    m.beam(spout(k*.2),spout(k*.2+.2),.017,'8caaa2',ALLOY)
    # Weekly grain quotations pinned beside the eastern arcade.
    with m.at(2.203,.086,-10.356,-.417):
        for s in (-1,1):
            m.box(s*.438,.604,0,.069,1.208,.085,'624831',TIMBER)
            m.box(s*.438,.118,0,.114,.235,.129,IRONBLUE,IRONWORK)
        m.box(0,.859,0,.879,.611,.063,'473831',TIMBER)
        m.roof(0,1.201,0,1.092,.094,.414,COPPERDARK,.079,.044)
        for y in (.582,1.167):
            m.box(0,y,.048,1.004,.062,.085,'815734',TIMBER)
        for x,y,w,hh,c in [(-.201,.902,.317,.379,'d7c39b'),(.188,.843,.36,.414,'c5ae83')]:
            h._panel(m,x,y,.041,w,hh,c)
            for j in range(4):
                h._panel(m,x,y+hh*(.31-.189*j),.044,w*(.56 if j==0 else .8),
                         .026 if j==0 else .012,'654338' if j==0 else '79654a')
            h._profile(m,x,y+.432*hh,.045,.016,.018,6,BRASS,BRASSWORK)


def _lower_street(p):
    # Broad paved corners and courts, so the cart streets no longer run
    # through terraced houses. Avoid the ungraded slope beyond the east wall.
    m=p.m
    for x,z,w,d in [(6.32,-11.657,6.251,9.745),(14.686,-11.678,6.461,9.753),
                    (21.858,-12.072,6.047,10.441),(29.451,-12.078,5.496,10.537)]:
        m.box(x,-.097,z,w,.237,d,'897b68',TARMAC)
    m.box(25.72,-.044,-15.673,1.636,.21,4.01,'8c8272',TARMAC)
    shops=[(0,4.77,-8.594,.023,.804),(5,7.978,-8.619,-.038,.826),
           (4,4.732,-11.873,.046,.837),(7,8.017,-14.981,-.029,.782),
           (1,4.903,-15.172,.015,.792),(3,13.082,-8.674,-.016,.824),
           (2,16.336,-8.645,.059,.786),(6,15.936,-11.946,.064,.846),
           (4,13.151,-15.182,-.038,.817),(1,16.321,-15.202,.034,.834),
           (6,20.349,-8.817,.047,.835),(1,23.469,-8.812,-.063,.808),
           (7,20.371,-12.421,-.045,.773),(2,23.394,-15.597,-.032,.818),
           (4,20.397,-15.683,-.032,.849),(1,28.121,-8.806,.038,.791),
           (2,30.992,-8.62,.062,.722),(3,30.389,-12.063,.113,.791),
           (7,28.234,-15.219,.045,.783),(0,31.02,-15.019,.063,.746)]
    for i,x,z,a,sz in shops:
        p.put('row%02d'%i,x,.021,z,a,sz)
    _fountain(p)
    for x,z,a in [(-5.919,-8.877,pi*.5),(-2.501,-8.733,-pi*.5)]:
        p.put('harbor_bench',x,.086,z,a,.816)
    for j,(x,z,a,s) in enumerate([
            (2.535,-11.271,.18,.762),(18.157,-13.343,.14,.893),
            (-24.481,-5.762,.74,.822),(18.689,-6.126,.92,.886),
            (12.03,-6.183,.185,.663),(6.281,-6.167,.53,.692),(23.471,-5.721,.97,.837),
            (8.214,-11.726,.127,.569),(13.01,-12.273,-.046,.713),(23.534,-12.17,.154,.68)]):
        p.put('elm%d'%((j*7)%4),x,.012 if z<-6.725 else .047,z,a,s)
    for x,y,z in [(-9.95,.086,-8.081),(-9.513,.086,-8.123),(.951,.086,-8.052),
                  (-14.472,.037,-16.956),(13.611,.021,-11.424)]:
        p.put('harbor_crate',x,y,z,-.132,.575)
    p.put('harbor_cask',1.637,.086,-8.052,0,.779)
    p.put('harbor_cases',-6.114,.086,-8.135,.061,.79)
    for bay in (-4,-3,3,4,5):
        p.put('harbor_cases',XT+bay*1.17,.271,1.695,.062,.74)
    p.put('harbor_pillarbox',15.49,.277,1.16,.69)
    for x,z in [(-22.117,-6.37),(-18.756,-15.161),(-8.117,-6.302),(10.066,-6.211)]:
        p.lamp(x,z,.048 if z>-6.725 else -.005)


def merchant_quarter(p):
    _quayside_stores(p)
    _terrace(p)
    _upper_street(p)
    _lower_street(p)
