"""Flexible urban parcels for White Elm Bend.

All six terraces accept the three civil contractor types. Housing is arranged
in back-to-back terraces and short mews. Shops and warehouses are assigned
street frontage first, then working yards. The quay parcel has less depth.
"""
from elm_base import *
import valley, colliery

SLATEBLUE='34474c'
GARNET='853d30'
SAGE='52614b'
LAVENDER='585767'
VERDIGRIS='456e65'
GLAZE='678389'

def hipped_bay(m,x,z,c,paint,tall):
    # Segmented projecting bay. Upper lights and lead flashing turn the corner.
    hgt=2.36 if not tall else 3.64
    face=[(-.894,-.038),(-.572,.425),(.572,.425),(.894,-.038)]
    with m.at(x,0,z):
        for (x0,z0),(x1,z1) in zip(face,face[1:]):
            run=hypot(x1-x0,z1-z0)
            with m.at((x0+x1)/2,.129,(z0+z1)/2,-atan2(z1-z0,x1-x0)):
                m.box(0,hgt*.5,-.07,run+.062,hgt,.147,paint,PAINTED)
                m.box(0,.142,.015,run+.027,.236,.085,STONECAP,STONE)
                count=3 if tall else 2
                for j in range(count):
                    y=(j+.5)*hgt/count
                    lit=(j==1 or run>.664) and (j!=0 if c==GARNET else j!=2)
                    h._sash(m,0,y+.067,.025,run-.111,.748,lit,
                            trim=IVORY,divisions=2 if run>.64 else 0,cap=0,style=0)
                    m.box(0,y-.395,.088,run+.054,.083,.127,LIME,PLASTER)
                    m.box(0,y+.486,.058,run+.023,.068,.071,tint(paint,1.26),PAINTED)
                for s in [-.5,.5]:
                    m.box(s*run,hgt*.5,.047,.073,hgt,.116,paint,PAINTED)
                for y in [hgt-.034,hgt+.049]:
                    m.box(0,y,.061,run+.148,.061,.167,STONECAP if y<hgt else LIME,PLASTER)
        for scale_a,scale_b,dy in [(1.12,1.,0.),(1.,.62,.074)]:
            for (u,q),(v,t) in zip(face,face[1:]):
                m.face([(u*scale_a,hgt+.221+dy,q*scale_a),(v*scale_a,hgt+.221+dy,t*scale_a),
                        (v*scale_b,hgt+.295+dy,t*scale_b),(u*scale_b,hgt+.295+dy,q*scale_b)],VERDIGRIS,ROOF,Y)
        m.face([(u*.62,hgt+.369,t*.62) for u,t in face],OXIDE,ROOF,Y)

def terrace(p,i):
    m=p.new('bay_house'+str(i))
    wall=[GARNET,'ac6449','b4936f'][i]
    paint=[BOTTLE,'5c4234','334d57'][i]
    stone=[IVORY,LIME,'c8ac7b'][i]
    roof=[SLATEBLUE,'4b4843',VERDIGRIS][i]
    tall=i in (0,2)
    n=3 if tall else 2
    w,d=3.32,2.47
    ht=1.28*n+.311
    m.box(0,ht/2,0,w,ht,d,wall,MASONRY,.68,False)
    m.box(0,.143,0,w+.079,.289,d+.086,'706454',STONE,bottom=False)
    for y,dt,hw,c in [(ht-.197,.079,.034,stone),(ht-.08,.082,.061,wall),(ht+.009,.114,.081,LIME)]:
        m.box(0,y,0,w+dt,hw,d+dt,c,PLASTER,bottom=False)
    left=i!=1
    x=(.886 if left else -.911)
    hipped_bay(m,-.601 if left else .543,d/2,wall,paint,tall)
    h._door(m,x,d*.5,paint,i!=0,stone)
    for j in range(1,n):
        h._sash(m,x,1.283*j+.838,d/2,.606,.837,(i+j)%3!=1,trim=stone,divisions=1,cap=2,style=1)
        if i==1:
            h._balcony(m,x,1.601,d*.5,1.043,paint)
    for a in [pi/2,pi,-pi/2]:
        with m.at(rot=a):
            width,depth=(w,d) if a==pi else (d,w)
            for j in range(n):
                if j==0 and a==pi:
                    h._door(m,-.951,depth/2,paint,False,LIME)
                else:
                    h._sash(m,-.671,1.28*j+.839,depth/2,.602,.817,i+j==2,LIME,1,1)
                h._sash(m,.618,1.28*j+.839,depth/2,.551,.847,(i+j)%3!=0,LIME,1,1)
                if j:
                    m.box(0,1.281*j+.197,depth*.5+.012,width-.126,.071,.06,tint(wall,.74),MASONRY)
            for x0 in [-width/2+.059,width/2-.059]:
                m.box(x0,ht*.51,depth*.5,.113,ht*.896,.092,tint(wall,.81),MASONRY)
    for x0 in [-1.563,1.563]:
        for j in range(7):
            m.box(x0,.443+.241*j,d*.5,.236 if j%2 else .18,.222,.114,stone,PLASTER)
    if i==0:
        # Clipped slate with a fire-break wall, an ornate stepped front, and
        # an iron aerial on the rear chimney stack.
        h._rect_hip(m,ht+.067,ht+1.026,w+.142,d+.244,w-.017,.41,roof,SLATES)
        m.box(0,ht+1.071,0,w+.069,.104,.504,OLD,METAL)
        with m.at(-.537,ht+.013,1.131):
            z=.194
            for j in range(5):
                dx=1.798-.297*j
                m.box(0,.119+.204*j,.015,dx,.213,.278,wall,MASONRY)
                m.box(0,.207+.204*j,.015,dx+.068,.063,.331,stone,PLASTER)
            m.box(0,1.101,.015,.281,.207,.26,'906e55',PLASTER)
            h._porthole(m,0,.464,z-.064,.236,True)
            h._pinnacle(m,0,1.207,.031,.591)
        h._loft(m,1.043,ht+.121,1.101,wall)
        for s in [-1,1]:
            m.beam((s*1.658,ht+.132,1.253),(s*1.658,ht+1.149,0),.128,STONECAP,STONE)
            m.beam((s*1.658,ht+.132,-1.253),(s*1.658,ht+1.149,0),.126,STONECAP,STONE)
        h._row_lights(m,.49,(ht+.388,-1.012),(ht+.89,-.418),1.198,5)
    elif i==2:
        # The eastern row has a mansard roof with a lead-lined deck, laundry
        # terrace, wreath dormers and paired lampirons on the corner bays.
        h._rect_hip(m,ht+.06,ht+1.011,w+.09,d+.21,w-.424,d-.633,roof,SLATES)
        m.box(0,ht+1.047,0,w-.396,.117,d-.571,'66584b',IRONWORK)
        m.box(.133,ht+1.123,.027,w-1.887,.091,.891,'565953',ROOF)
        for side in [-1,1]:
            h._loft(m,.821*side,ht+.236,1.208,wall,side>0)
            h._pinnacle(m,1.373*side,ht+1.088,.841,.641)
            m.box(1.331*side,ht+1.113,0,.103,.071,1.851,LIME,STONE)
            for j in range(5):
                x=.143+(j-2)*.244
                m.box(x,ht+1.185,.212*side,.218,.071,.391,'4c7074',DARK_GLASS)
        fence(m,(-1.246,ht+1.098,.828),(1.246,ht+1.098,.828),4,.33)
        h._balcony(m,.859,2.945,d*.5,1.142,paint)
        for y in [1.751,2.966]:
            m.box(.831,y,d/2+.164,.909,.112,.289,'657043',PAINTED)
            for j in range(7):
                u=.488+j*.107
                m.cyl(u,y+.051,d/2+.221,.083,.083,'5c6236',FIELD,6,.056)
                m.cyl(u,y+.124,d/2+.221,.044,.037,'b6543c' if j%2 else 'e6b99b',PLAIN,5,.026)
    else:
        m.roof(0,ht+.046,0,w+.147,1.021,d+.279,roof,.26,k=SLATES)
        for x0 in [-.89,.888]:h._loft(m,x0,ht+.169,1.087,wall,True)
        h._row_lights(m,.266,(ht+.324,-1.062),(ht+.889,-.244),1.511,6)
        awning(m,.491,1.263,1.718,1.553,.349,'833f2b',.137)
    h._frieze(m,0,ht-.134,d*.5+.069,w-.033,.192,.103)
    for s in [-1,1]:
        h._stack(m,s*1.348,ht+.327,-.379,1.057,.414,.492,wall,2)
        z=d*.5*s
        if s>0:
            gutter(m,(-1.699,ht+.029,z+.139),(1.7,ht+.029,z+.139),.041,(.029,.971))
        else:
            gutter(m,(-1.719,ht+.071,z-.142),(1.711,ht+.071,z-.142),.041)
    # Short chimney braces and a simple doubled boot scraper.
    for q in [-1,1]:
        m.beam((x+.219*q,.076,d*.5+.411),(x+.219*q,.178,d*.5+.411),.029,FERRO,IRONWORK)
    m.box(x,.182,d*.5+.411,.479,.024,.035,FERRO,IRONWORK)

def gable_store(p,i):
    m=p.new('bay_store'+str(i))
    wall=['7f4135','86604a','a35c41'][i]
    roof=['424e53','62564c','3d5652'][i]
    trim=[LIME,'a48266','c0ad82'][i]
    w,d=(4.373,3.36) if not i else (4.075,3.32)
    ht=3.614 if i==0 else (3.219 if i==1 else 4.036)
    m.box(0,.221,0,w+.074,.437,d+.116,'686358',STONE,bottom=False)
    m.box(0,(ht+.426)/2,0,w,ht-.426,d,wall,MASONRY,.639,False)
    with m.at(rot=pi/2):
        m.roof(0,ht+.019,0,d+.298,1.167,w+.224,roof,0,k=SLATES)
    for a in [0,pi]:
        with m.at(rot=a):
            z=d*.5
            m.face([(-w*.5,ht,z+.167),(w*.5,ht,z+.167),(0,ht+1.093,z+.167)],wall,MASONRY,Z)
            for s in [-1,1]:
                u=w*.5*s
                m.beam((u+ .084*s,ht+.11,z+.153),(0,ht+1.298,z+.153),.187,trim,STONE,.13)
                m.beam((u+.087*s,ht+.181,z+.154),(0,ht+1.361,z+.154),.104,roof,ROOF,.097)
                for q in [.933,.363]:
                    m.box(u*q,ht*.497,z+.027,.162,ht,.123,tint(wall,.71),MASONRY)
                    m.box(u*q,ht-.073,z+.084,.234,.141,.221,trim,STONE)
                for j in range(2):
                    h._sash(m,1.364*s,1.129+j*(ht-1.89),z,.601,.678,
                            (s*j+i)==1,trim,1,1)
                for j in range(5):
                    m.box(u*.65,.471+.196*j,z+.046,.042,.015,.047,FERRO,IRONWORK)
                for j in range(3):
                    x=s*1.284+(j-1)*.112
                    m.box(x,ht+.119,z+.184,.054,.25,.042,'43362d',TIMBER)
            for y in [1.772,ht-.108]:
                m.box(0,y,z+.063,w+.031,.116,.128,trim,STONE)
            for y,sz in [(.794,1.473),((1.819+ht)/2,ht-2.076)]:
                m.box(0,y,z+.024,1.417,sz,.079,'493227',TIMBER)
                for j in range(10):
                    m.box((j-4.5)*.128,y,z+.077,.122,sz*.93,.054,tint(OAK,.71+.081*(j%5)),TIMBER)
                for s in [-1,1]:
                    x=.313*s
                    m.beam((x-.281,y-.346*sz,z+.128),(x+.281,y+.346*sz,z+.128),.069,'523b2a',TIMBER,.029)
                    for yy in [-.374,.322]:
                        m.box(x,y+yy*sz,z+.141,.61,.063,.051,FERRO,IRONWORK)
                    m.box(.729*s,y,z+.097,.084,sz+.062,.115,trim,STONE)
            m.box(0,.12,z+.178,1.604,.237,.523,'6e5b4b',TIMBER)
            m.box(0,1.807,z+.244,1.656,.092,.631,'79583e',TIMBER)
            for s in [-1,1]:
                m.beam((s*.671,1.478,z+.106),(s*.671,1.777,z+.522),.082,WOOD,TIMBER)
            h._porthole(m,0,ht+.573,z+.173,.21,False)
            if a==0:
                m.box(0,ht+.216,z+.536,.131,.132,1.169,FERRO,IRONWORK)
                m.beam((0,ht+.953,z+.167),(0,ht+.273,z+1.034),.036,FERRO,IRONWORK)
                with m.at(0,ht+.092,z+1.01,pi*.5):
                    h._profile(m,0,0,-.037,.116,.08,9,GILT,BRASSWORK)
                m.rod((0,ht+.106,z+1.109),(0,2.699,z+1.109),.016,CORD,TIMBER,5)
                m.box(0,2.641,z+1.108,.09,.146,.063,GILT,BRASSWORK)
                m.box(0,2.551,z+1.108,.16,.034,.061,FERRO,IRONWORK)
    for s in [-1,1]:
        with m.at(rot=s*pi*.5):
            for j in range(3):
                x=(j-1)*1.039
                h._sash(m,x,1.047,w*.5,.618,.591,False,trim,2,1)
                h._sash(m,x,ht-.764,w*.5,.709,.719,j%2==i%2,trim,2,1)
            gutter(m,(-d/2-.063,ht+.017,w/2+.125),(d/2+.063,ht+.017,w/2+.125),.049,(.081,))
    for j in range(8):m.box(0,ht+1.207,(j-3.5)*.437,.171,.069,.429,tint(OLD,1+.07*(j%2)),TIMBER)
    for s in [-1,1]:
        with m.at(rot=s*pi/2):
            h._row_lights(m,.263,(ht+.448,w*.322),(ht+.962,w*.095),1.523,6)

def exchange(p):
    # The market canopy is a segmental iron-and-glass barrel vault with open
    # lateral aisles. The glazing fills its own panels between iron ribs.
    colliery._market_stall(p.new('bay_mercer'),161,BOTTLE)
    colliery._market_stall(p.new('bay_spices'),141,'8f6635')
    m=p.new('bay_arcade')
    w,d=5.817,3.253
    for s in [-1,1]:
        z=s*d*.5
        m.box(0,.083,z,w+.241,.141,.29,STONECAP,STONE)
        m.box(0,2.288,z,w+.241,.149,.216,BOTTLE,PAINTED)
        m.box(0,2.424,z,w+.27,.067,.216,LIME,PLASTER)
        for j in range(6):
            x=(j-2.5)*w/5
            m.cyl(x,.087,z,.139,.29,FERRO,IRONWORK,8,.109)
            m.cyl(x,.362,z,.083,1.644,'516f65',PAINTED,10,.066)
            m.cyl(x,1.982,z,.097,.233,GILT,BRASSWORK,8,.131)
            m.box(x,2.189,z,.317,.108,.287,FERRO,IRONWORK)
            for k in [-1,1]:
                if -1<j+k<6:
                    m.beam((x,1.847,z),(x+k*.433,2.255,z),.048,FERRO,IRONWORK)
                m.beam((x,1.913,z),(x,2.309,z-.461*s),.046,BOTTLE,IRONWORK)
            if j<5:
                if s>0:awning(m,x+w/10,2.241,z+.086,w*.2,.518,'934330',.29)
                if j in (0,4):
                    for k in range(6):
                        u=x+(k+.5)*w/30
                        m.box(u,.59,z-s*.059,.154,1.006,.061,'80512f',TIMBER)
                if j%2:
                    m.box(x+w/10,.431,z-s*.063,1.,.136,.331,OAK,TIMBER)
        if s<0:
            awning(m,0,2.221,z-.054,2.891,-.51,'5f7546',.26)
    def pt(x,t):
        return x,2.427+1.074*sin(pi*t),-1.704*cos(pi*t)
    for j in range(16):
        t,u=j/16,(j+1)/16
        for k in range(10):
            x=(k-5)*w/10
            x1=x+w/10
            co=tint(GLAZE,.77+.073*((k+2*j)%4))
            m.face([pt(x,t),pt(x,u),pt(x1,u),pt(x1,t)],co,DARK_GLASS,Y)
            m.beam(pt(x,t),pt(x,u),.041 if k%2 else .069,VERDIGRIS,METAL)
        if j%3==1:m.beam(pt(-w/2,t),pt(w/2,t),.043,FERRO,IRONWORK)
        m.beam(pt(w/2,t),pt(w/2,u),.081,VERDIGRIS,METAL)
    m.box(0,3.497,0,w+.347,.087,.181,VERDIGRIS,METAL)
    for s in [-1,1]:
        x=w/2*s
        for j in range(9):
            m.beam((x,2.444,0.),pt(x,.1+j*.1),.042,GILT,BRASSWORK)
        m.box(x,2.442,0,.173,.124,d+.277,FERRO,IRONWORK)
        h._pinnacle(m,x,3.519,0.,.84)
    for j in [-2.5,-1.5,-.5,.5,1.5,2.5]:
        m.box(j*w/5,2.441,0,.076,.062,d+.132,FERRO,IRONWORK)
        m.cyl(j*w/5,1.837,0,.021,.619,FERRO,IRONWORK,5)
        m.cyl(j*w/5,1.741,0,.124,.133,LIT,LAMP,7,.101)
        m.cyl(j*w/5,1.881,0,.197,.137,BOTTLE,METAL,8,.046)
    for s in [-1,1]:
        m.box(0,.347,s*.861,w-.74,.694,.756,'85563c',TIMBER)
        m.box(0,.731,s*.861,w-.637,.096,.821,'986c4a',TIMBER)
        for j in range(8):
            x=(j-3.5)*.606
            m.box(x,.866,s*.861,.568,.167,.553,'795338',TIMBER)
            for k in range(2):
                for v in range(2):
                    m.cyl(x+(k-.5)*.192,.939,s*.861+(v-.5)*.189,.119,.095,
                          ['a64b2b','a38644','8f9841','aa692f'][j%4],0,6,.071)

def warehouse_yard(p,g,index,w,d):
    front=d*.5
    # Independent freight sheds face a dray yard. Reserve warehouses near the
    # quay keep a clear loading face for wagons backing up to the river steps.
    s=min(.987,w/9.44,.77+d*.026)
    pos=-.147*d
    for j in [-1,1]:
        key='bay_store'+str((index+j+1)%3)
        x=j*w*.247
        p.at(g,key,x,.072,pos,0.,s)
    z=front-.847
    for row in range(3):
        for i in range(3):
            x=-w*.443+i*.53
            p.at(g,['harbor_crate','harbor_cask','harbor_grain'][row],
                 x,.071+.462*int(row==2),z+(row%2)*.47,.038*sin(row+i),.766)
    p.at(g,'harbor_dray',w*.073,.082,z+.218,-.11,.85)
    p.at(g,'harbor_grain',w*.306,.067,z,.369,.783)
    p.at(g,'harbor_crate',w*.384,.079,z,-.129,.957)
    with p.plot(g) as m:
        u=w*.214
        for sgn in [-1,1]:
            v=sgn*u
            m.box(v,.127,pos+1.726,1.599,.102,.732,'796049',TIMBER)
            for j in range(7):
                m.box(v-.641+.214*j,.169,pos+2.139,.189,.096,.311,'946c4b',TIMBER)
        for side in [-1,1]:
            m.box(side*(w*.485),.179,z,.174,.192,1.457,'746d5c',STONE)
            m.box(side*(w*.485),.289,z,.196,.074,1.452,LIME,STONE)
        for t in [.366,.688]:
            m.box(w*.102,.083,z+t,.931,.021,.041,'675742',TIMBER)
    p.walk(g,(-w*.23,.083,z-.315),(w*.278,.083,z-.315))
    p.lamp_at(g,w*.457,.076,z-.762,.871)

def shops(p,g,index,w,d):
    x0=-.172*w if index%2==0 else .172*w
    y=.073
    if index in (0,1,3,5):
        p.at(g,'bay_arcade',x0,y,-.159*d,0.,min(.987,w/9.76))
        variant={0:6,1:5,3:1,5:2}[index]
        p.at(g,'row0'+str(variant),-x0*1.823,y,-.159*d,0.,.883)
        p.glow(g,x0,y+1.86,-.159*d,2.97,.448)
        dx=1.283*(-1 if variant%2 else 1)*.883
        ht=5.57 if variant==6 else (5.731 if variant==1 else 4.533)
        p.smoke(g,-x0*1.823+dx,y+ht*.883,-.159*d-.198,.132,.324)
    else:
        for j in [-1,0,1]:
            p.at(g,['row04','row05','row01'][j+1],.321*w*j,y,-.175*d,0.,min(.856,w/11.173))
    z=d*.5-1.238
    for i in [-1,1]:
        x=i*.285*w
        canopy=['valley_stall','bay_mercer','bay_spices'][(i+index+2)%3]
        p.at(g,canopy,x,y,z,.047*sin(index*3+i),.902)
        p.at(g,'harbor_cask',x+.95,y,z-.46,-.418,.64)
        p.at(g,'harbor_grain',x-.868,y,z+.433,.381,.586)
    with p.plot(g) as m:
        # A shallow pushcart with canvas roof and turned handles.
        m.box(-.14,.339,z,1.227,.183,.643,OAK,TIMBER)
        for j in range(9):
            m.box(-.651+.128*j,.517,z,.104,.149,.593,'9b6437',TIMBER)
            for k in [-1,0,1]:
                m.cyl(-.651+.128*j,.582,z+.148*k,.067,.062,
                      ('a34d2b','8b8246','a78239')[j%3],PLAIN,6,.045)
        for t in [-1,1]:
            with m.at(-.279,.273,z+.363*t,0 if t>0 else pi):
                h._hoop(m,0,0,.026,.203,.027,'442f20',TIMBER,16)
                for i in range(5):
                    q=i*pi/5
                    m.beam((-.194*cos(q),-.194*sin(q),0),(.194*cos(q),.194*sin(q),0),.026,'865534',TIMBER)
            m.beam((.458,.286,z+.241*t),(1.393,.661,z+.241*t),.059,'865534',TIMBER)
        for x in [-.698,.463]:
            for t in [-1,1]:
                m.cyl(x,.423,z+t*.279,.027,1.177,WOOD,TIMBER,5)
        awning(m,-.099,1.587,z-.401,1.419,.891,[SAGE,NAVY,LAVENDER][index%3],.132)
        for t in [-1,1]:
            m.cyl(t*(w*.467),.063,z,.046,1.96,BOTTLE,IRONWORK,6)
        festoon(m,(-w*.469,2.011,z),(0.,1.942,z-.337),'a74b2a',.227)
        festoon(m,(0.,1.942,z-.337),(w*.469,2.011,z),BOTTLE,.243)
        m.cyl(0.,1.418,z-.337,.034,.557,WOOD,TIMBER,6)
    p.lamp_at(g,w*.437,.064,-d*.404,.89)
    p.walk(g,(-.421*w,.086,d*.5-.314),(.419*w,.086,d*.5-.314))
    p.walk(g,(-.281*w,.084,z-.756),(.231*w,.084,z-.756))

def homes(p,g,index,w,d):
    # Three homes on the street, a garden or yard and a rear mews. Waterfront
    # frontage is shallower. The oldest terraces keep their rear outbuildings.
    q=min(.944,w/10.927)
    z0=d*.097 if index!=2 else -.111*d
    for i in range(3):
        x=(i-1)*w*.322
        facades=[
            ('bay_house0','row01','bay_house2'),('row00','bay_house2','row06'),
            ('row04','bay_house1','row05'),('row03','bay_house0','bay_house1'),
            ('bay_house2','row02','bay_house1'),('bay_house1','row06','row03')
        ]
        key=facades[index][i]
        p.at(g,key,x,.073,z0+.061*(i%2),0.,q)
        if i==1 or (index+i)%3==1:
            ht=4.573 if key=='bay_house1' else 5.853
            dx,dz=-1.348,-.377
            if key.startswith('row'):
                j=int(key[-1])
                ht=[4.543,5.73,4.543,5.56,4.543,4.543,5.56,4.543][j]
                dx,dz=1.293*(-1 if j%2 else 1),-.224
            p.smoke(g,x+dx*q,.073+ht*q,z0+.061*(i%2)+dz*q,.144,.46)
    if index!=2:
        for i in [-1,1]:
            x=.336*w*i
            p.at(g,'row0'+str((index+i+2)%8),x,.074,-d*.308,pi,.746)
        p.at(g,'elm_bay'+str(index%3),.461,.014,-d*.319,.551,.692)
        with p.plot(g) as m:
            # A clothes line at the rear, traversing the narrow green.
            a,b=(-1.394,1.442,-d*.336),(1.231,1.358,-d*.336)
            for x,y,z in [a,b]:m.box(x,y*.5,z,.046,y,.052,OAK,TIMBER)
            rope(m,a,b,.133,.012,FERRO)
            for j in range(6):
                v=(j+.5)/6
                u=mix(a,b,v)
                y=u[1]-.532*v*(1.-v)
                z=u[2]
                for s in [-1,1]:
                    m.face([(u[0]-.127,y,z),(u[0]+.127,y,z),(u[0]+.11,y-.327,z+.071),
                            (u[0]-.14,y-.339,z+.087)],IVORY if j%2 else ZINC,PLAIN,(0.,0.,s))
    v=d*.5
    with p.plot(g) as m:
        for s in [-1,1]:
            x=.313*w*s
            fence(m,(x-.793,.08,v-.147),(x+.793,.08,v-.147),2,.411)
            for i in range(4):
                m.cyl(x+(i-1.5)*.371,.123,v-.415,.146,.224,'985939',MASONRY,8,.179)
        m.box(0,.107,v-.363,1.116,.064,.639,STONECAP,STONE)
    for side in [-1,1]:
        p.at(g,'bush2',w*.312*side,.166,v-.421,.461*side,.746)
    p.lamp_at(g,-w*.453,.076,v-.24,.833)
    p.walk(g,(-w*.383,.095,v-.799),(.411*w,.095,v-.799))

def make(p):
    for i in range(3):
        terrace(p,i)
        gable_store(p,i)
    exchange(p)
    settlers(p)
    for i in range(6):
        key='block'+str(i)
        _,_,_,_,w,d,_=PLOTS[key]
        for kind,draw in [('house',homes),('market',shops),('store',warehouse_yard)]:
            g='done_'+key+'_'+kind
            with p.plot(g) as m:apron(m,w,d,.066,'71695a','8d836e')
            draw(p,g,i,w,d)


def cottage(p,i):
    unpainted=['826649','9d764d','837056'][i]
    wall=['bda079','937456','637361'][i]
    door=[NAVY,'7b382a',BOTTLE][i]
    brick=[RUSSET,'854632','864738'][i]
    roof=[LEAD,'4c534c','464f59'][i]
    w,d=3.408,2.41
    ht=1.871
    m=p.new('bay_lodge'+str(i))
    m.box(0,.147,0,w+.163,.334,d+.199,'716451',STONE,bottom=False)
    m.box(0,1.036,0,w,ht-.194,d,wall,TIMBER,bottom=False)
    valley._gable(m,w,d,ht,.973,wall,roof,frame='ad926f',kind=TIMBER)
    for j in range(4):
        with m.at(rot=pi*.5*j):
            width,depth=(w,d) if j%2==0 else (d,w)
            for s in [-1,1]:
                x=(width*.5-.057)*s
                m.box(x,1.048,depth*.5,.139,1.692,.134,door,PAINTED)
            for k in range(8):
                m.box(0,.337+.183*k,depth*.5+.009,width-.19,.168,.041,
                      tint(wall,.877+.067*((k+j)%4)),TIMBER)
            if j%2:
                h._sash(m,0,1.064,depth*.5+.037,.741,.741,i==1,IVORY,2,1)
                h._porthole(m,0,2.161,depth*.5+.026,.177,i==2)
                for s in [-1,1]:
                    for k in range(4):
                        x=s*(.345+k*.186)
                        y=.611-k*.161
                        m.box(x,ht+.5*y,depth*.5,.067,y,.079,door,PAINTED)
            else:
                h._door(m,0,depth*.5+.039,door,False,LIME)
                for s in [-1,1]:
                    h._sash(m,1.017*s,.907,depth*.5+.036,.596,.829,s>0,IVORY,1,2,0)
                    m.box(1.023*s,.436,depth*.5+.152,.752,.118,.213,door,PAINTED)
                if j==0:
                    # Rain porch with treillage and pegged brackets.
                    m.box(0,.156,1.562,1.291,.154,.817,unpainted,TIMBER)
                    for s in [-1,1]:
                        x=s*.559
                        m.box(x,.942,1.891,.092,1.568,.113,door,PAINTED)
                        for t in [-1,1]:
                            m.beam((x,1.325,1.889),(x+.328*t,1.633,1.891),.053,door,PAINTED)
                    m.box(0,1.613,1.891,1.757,.079,.085,IVORY,PLASTER)
                    m.face([(-.901,1.652,1.984),(.901,1.652,1.984),(.901,1.82,1.188),(-.901,1.82,1.188)],
                           roof,ROOF,Y)
                    m.box(0,.114,2.052,1.047,.172,.252,STONECAP,STONE)
    h._stack(m,1.153,2.153,-.288,1.097,.431,.46,brick,2)
    if i!=0:h._loft(m,-.638,ht+.071,.97,wall,i==2)
    if i==0:h._row_lights(m,.421,(2.098,.985),(2.611,.429),.986,3)
    gutter(m,(-1.876,1.832,1.425),(1.869,1.832,1.425),.038,(.071,.943))
    for j in range(5):
        for k in range(4-j//2):
            x=-1.231+.156*k
            m.rod((x,.337+.123*j,1.289),(x,.337+.123*j,1.771+.027*sin(k)),.069,
                  tint(unpainted,.913+.121*((k+j)%3)),TIMBER,7)

def settlers(p):
    # Three temporary homesteads. The herb beds, laundry and vegetable carts
    # all leave together when the permanent lease for that block begins.
    for i in range(3):cottage(p,i)
    for i,n in enumerate([0,1,3]):
        g='bay_pioneers'+str(n)
        frame=PLOTS['block'+str(n)]
        rng=random.Random(822+i)
        key='bay_garden'+str(n)
        m=p.new(key)
        p.at(g,key)
        sign=-1 if i==1 else 1
        x0=-2.27*sign
        p.at(g,'bay_lodge'+str(i),x0,.008,.277,-.041*sign,.993)
        p.touch_area(g,'street',(x0,1.436,.277),(3.621,2.861,2.819))
        if n!=3:p.touch_area(g,'street',(-x0*.72,1.273,-.147),(3.307,2.532,2.731))
        p.smoke(g,x0+1.158,3.55,.044,.131,.569)
        p.glow(g,x0,1.269,1.97,1.539,.546)
        if n==0:
            p.at(g,'bay_lodge1',1.458,.01,-.554,.108,.921)
            p.at(g,'valley_stall',2.551,.013,1.996,-.21,.813)
            p.at(g,'harbor_crate',2.997,.033,1.094,-.291,.832)
            p.at(g,'harbor_cask',3.735,.024,1.731,.217,.846)
        elif n==1:
            p.at(g,'bay_lodge2',-1.581,.012,-.154,.092,.893)
            p.at(g,'harbor_dray',-2.614,.029,2.04,-.146)
            p.at(g,'harbor_crate',-3.161,.026,1.23,-.296,.741)
            p.at(g,'harbor_cask',-3.568,.047,1.811,.332,.931)
        else:
            for j in range(3):
                x=1.072+j*.942
                m.box(x,.031,.732,.814,.106,3.435,'60472d',SOIL,bottom=False)
                for k in range(13):
                    u=x+(-.173 if k%2 else .178)
                    p.at(g,'valley_'+('roots' if j else 'oats'),u,.097,-.896+k*.268,
                         rng.uniform(-.123,.123),rng.uniform(.914,1.139))
            p.at(g,'valley_rick',2.241,.026,-1.871,.148,.933)
            p.at(g,'bay_planks',-.473,.044,-2.316,.036,.731)
        for k in range(4):
            x=(4.28-.371*k)*sign
            z=-2.881+.833*k
            p.at(g,'elm_bay'+str(k%3),x,-.091,z,rng.uniform(-pi,pi),rng.uniform(.478,.823))
        for k in range(44):
            x,z=rng.uniform(-4.591,4.664),rng.uniform(-3.165,-2.116)
            p.at(g,'bush'+str(k%4),x,-.069,z,rng.uniform(-pi,pi),rng.uniform(.516,1.223))
        # Low wooden paling along the front. A gate opening faces the door.
        for j in range(43):
            x=(j-21)*.213
            if abs(x-x0)<.64 or abs(x-2.041*sign)<1.23:continue
            hgt=.514+rng.uniform(-.06,.055)
            m.box(x,hgt*.5,2.829,.146,hgt,.047,tint('916f4c',.9+.082*(j%3)),TIMBER)
            for y in [.164,.385]:m.box(x,y,2.798,.216,.058,.061,'5b452e',TIMBER)
        for k in range(6):
            m.box(x0+.082*cos(k*1.135),.033,2.248+.216*k,.829,.052,.202,'938169',STONE)
        p.walk(g,(-4.287,.039,3.287),(4.281,.039,3.287))
        p.at(g,'harbor_cask',x0+1.342,.068,1.923,.183,.789)
