"""H · Reed Marsh. The settlement occupies a causeway above the flood fields.

The sluice, flood staff and piles indicate the true positions of the surviving
watercourses. Drainage replaces rough sedge with four kinds of raised crop and
brings the sail pump to life. The other road is served by a low chain ferry.
"""
from frontier_civil import *
import botany

TIDE=-.847
BANK=.397
FELD=-.217
# Centre, extent, rotation, bank height, crop and direction of the furrows.
POLDERS=[
    (-6.891,-12.341,7.351,6.569,-.086,-.243,0,False),
    (1.653,-13.376,8.211,8.451,-.071,FELD,4,True),
    (10.018,-15.228,6.774,10.781,-.059,-.147,0,False),
    (19.641,-15.086,9.346,8.901,-.012,-.033,3,True),
    (16.542,-2.141,7.195,4.403,.031,.177,0,True),
    (23.865,-2.421,5.997,4.321,.133,.267,1,False),
    (7.622,14.546,7.297,5.562,-.127,-.321,3,True),
    (16.916,14.541,8.367,6.236,.211,-.173,1,False),
]

def course(z):
    return -13.88+2.017*sin(z*.221)+2.626*sin(z*.114)+.113*z
def breadth(z):
    return 4.68+1.12*cos(z*.128+.75)+.351*sin(.684*z)
def cut(x):
    return -6.542-.052*x+.47*sin(x*.221)
def marshland(p,x,z):
    k=p.folded(x,z)
    q=p.rocky(x,z)
    y=.063+.466*k+.168*q+.181*sin(.213*x-.129*z)
    y+=ramp(abs(z),24.187,47.)*(2.54+1.892*k)
    y+=ramp(x,23.04,51.2)*(5.118+3.487*k+.71*q)
    y+=ramp(-x,24.,44.13)*(2.982+2.635*k+.593*q)
    y-=ramp(z,11.1,22.382)*(.791+.212*k)
    # The reed plain has a main stream and two backwaters on separate grades.
    dist=abs(x-course(z))-breadth(z)-.63*q
    y+=(TIDE+.017+.321*q+.166*k-y)*ramp(dist,6.717,.81)*ramp(dist,-.643,.764)
    y+=(TIDE-1.273+.19*q-y)*ramp(dist,1.01,-.51)
    f=x+25.+3.816*sin(.31*z)+k*1.7
    y+=(TIDE-.251+.376*q-y)*ramp(abs(f),4.22,1.876)*ramp(abs(z-3.),4.775,14.74)
    d=abs(z-cut(x))+.231*q
    y+=(TIDE-.529+.154*q-y)*ramp(d,2.274,1.276)*ramp(x,-17.2,-13.6)*ramp(x,49.,31.7)
    f=(z-21.941+sin(.39*x)*1.246+k*2.139)
    y+=(TIDE-.111+.231*q-y)*ramp(abs(f),3.679,.321)
    # The main road stands above the flood meadow. Its banks run north into
    # channels left by the river, and south into long beds of willow.
    y-=(.192+.284*sin(.814*x)+.108*k)*near(x,z,-9.416,10.226,6.881,7.27)
    y+=(.581+.611*k)*near(x,z,-24.382,1.971,6.681,5.419)
    y+=(.619+.479*q)*near(x,z,-12.812,-18.294,4.017,8.016)
    return y

def dykes(p):
    # Road site grades deliberately stop short of the old piling line.
    p.road([(-5.234,.057,2.489),(-2.436,.269,2.487),(2.377,.429,2.41),
            (11.614,.544,1.668),(18.783,.768,1.187),(27.493,1.113,.51),
            (35.801,1.751,-1.697),(49.27,2.214,-2.118),(64.603,2.823,-.472)],1.697,True,'96764f')
    p.road([(-17.331,-.064,2.411),(-20.341,.021,2.763),(-27.416,.737,2.009),(-33.22,1.637,-1.471),
            (-41.561,2.098,-3.11),(-52.421,2.837,-1.527)],1.422,True,'816849')
    p.road([(-4.574,.195,2.617),(-4.555,.263,-2.122),(-5.16,.349,-4.887)],1.17,False,'896d54')
    p.road([(-5.264,.393,-8.778),(-7.954,.189,-8.222),(-12.382,.028,-7.716),
            (-12.373,-.015,-11.392),(-11.846,.185,-16.594),(-8.424,.142,-19.819),
            (-3.891,.313,-20.724),(1.317,.487,-21.524),(4.094,.821,-26.631),
            (1.155,1.563,-35.147),(-3.724,2.87,-48.559)],1.079,False,'836642')
    p.road([(-5.324,.389,-8.826),(-2.546,.187,-8.759),(5.145,.087,-8.76),
            (12.763,.289,-9.043),(19.672,.366,-9.989),(28.114,.638,-12.802)],.914,False,'896b47')
    p.flat(-5.167,.387,-4.062,3.796,1.139,.0,.372)
    p.flat(-5.167,.387,-9.307,3.796,1.323,.0,.562)
    p.clear(-5.167,-6.658,5.011,6.838)
    # Gatekeeper's remnant on its own brick foot, independent of the wind pump.
    p.flat(-.912,.329,-9.923,3.226,2.733,.0,.537)
    p.flat(5.146,BANK,-1.574,12.729,5.381,0,.839,tag='farm')
    p.flat(-3.758,.148,5.258,3.929,2.958,-.069,1.081,tag='ferry')
    p.clear(-10.437,2.42,16.007,4.028)
    p.clear(-7.908,.23,5.896,2.451)
    supply(p,'camp',3.271,.494,6.927,.093,.944,1.313)
    supply(p,'granary',12.312,.703,6.649,-.099,.977,1.427)
    supply(p,'bunker',21.056,.873,5.811,.121,.919,1.642)
    for i,(x,z,w,d,r,h,c,t) in enumerate(POLDERS):
        if i==1:
            # The north-west corner is occupied by the surviving keeper's house.
            p.flat(x,h,z-1.106,w+.168,d-2.173,r,.897,tag='farm')
        else:p.flat(x,h,z,w+.191,d+.166,r,.882,tag='farm')

def sluice(p):
    """Twin-head lifting gate. An exposed screw running through the crosshead
    carries the handwheel and a small clutch; the grating is open over water.
    """
    m=p.bg
    x,y,z=(-5.167,BANK,-6.673)
    with m.at(x,y,z):
        for sign in (-1,1):
            with m.at(0,0,sign*1.974):
                dock._rounded(m,0,-2.154,0,4.463,2.137,1.876,.226,'836952',STONE)
                m.box(0,.029,0,4.699,.167,1.978,'9f9379',STONE)
                for i in range(5):
                    m.box((i-2)*.858,-.257,0,.835,.122,1.961,'6f604e',STONE)
                for t in (-1,1):
                    m.box(1.981*t,.423,0,.397,.789,1.737,'7b604a',MASONRY)
                    m.box(1.981*t,.832,0,.491,.159,1.806,SAND,STONE)
                m.box(0,-.827,0,4.478,.22,1.923,'5c5143',STONE)
                for u in (-1.199,.369):
                    m.box(u,1.511,-sign*.827,.57,3.048,.547,'815034',MASONRY)
                    for h in (.222,1.231,2.697,3.033):
                        m.box(u,h,-sign*.827,.69,.118,.675,ASH if h<1. else SAND,STONE)
                m.box(-.461,3.093,-sign*.826,2.428,.179,.719,SAND,STONE)
                m.box(-.461,3.214,-sign*.826,2.526,.104,.748,LIME,PLASTER)
                for h in (1.692,2.181):
                    m.box(-.41,h,-sign*.831,1.364,.156,.216,FERRO,IRONWORK)
            # The green uprights retain the original black iron slide.
            with m.at(-.44,0,sign*.948):
                m.box(-.127,1.022,0,.083,4.645,.184,FERRO,IRONWORK)
                m.box(.166,1.022,0,.091,4.688,.211,FERRO,IRONWORK)
                m.box(.019,.911,0,.351,4.709,.098,'3b4640',IRONWORK)
                m.box(.019,3.291,0,.534,.149,.383,'7d674b',IRONWORK)
            with m.at(-.271,0,sign*1.237):
                for q in (-1,1):
                    m.cyl(.047*q,.783,-sign*.478,.038,2.84,FERRO,IRONWORK,7)
            m.box(-.441,3.207,sign*.89,.614,.159,.366,'675943',IRONWORK)
        m.box(-.48,3.361,0,.544,.298,2.731,'314a48',IRONWORK)
        for t in (-1,1):
            m.box(-.48,3.254+t*.049,0,.654,.084,2.816,'586157',IRONWORK)
            m.beam((-.746,2.658,t*1.319),(-.751,3.202,t*.648),.111,FERRO,IRONWORK)
            m.cyl(-.457,.142,t*.704,.054,3.433,'79422c',IRONWORK,8)
            m.cyl(-.457,3.561,t*.704,.122,.144,GILT,BRASSWORK,10)
        for i in range(11):
            m.box(-.437,-1.491+i*.174,0,.236,.167,1.961,
                  tint('675237',.726+.033*i+.056*cos(i*7.72)),TIMBER)
        for v in (-1.328,-.533,.184):m.box(-.437,v,0,.334,.089,1.939,FERRO,METAL)
        m.cyl(-.451,.162,0,.074,4.951,'804a36',METAL,11)
        m.cyl(-.451,5.073,0,.136,.076,GILT,METAL,9)
        for i in range(24):
            m.cyl(-.451,3.561+.057*i,0,.084,.027,'b69b64',METAL,8)
        dock._wheel(m,-.452,3.83,.177,.399,18,GILT)
        m.cyl(-.451,3.411,0,.175,.362,'4c583d',IRONWORK,11)
        dock._disk(m,-.453,3.829,-.184,.073,.487,GILT,BRASSWORK)
        trestle(m,(1.197,.184,-1.817),(1.197,.184,1.827),.986,1.716,guard=3,foundation=False)
        for t in (-1,1):m.box(1.205,-.108,t*.881,1.072,.437,.448,'6a614c',STONE)
        with m.at(-1.831,.056,2.511):
            crossbeacon(m,0,.878,0,1.173,2.688,FERRO,False,.52)
        sounding(m,-2.203,-1.951,.741,3.174,-.728)
        for j in range(11):
            u=.157*j-.793
            m.rod((-2.577,-1.438,u),(-2.117,.363,u),.023,'493e32',IRONWORK,6)
        m.box(-2.132,.364,0,.077,.091,2.331,IRON,IRONWORK)
    p.marker('sluice',(x,y+4.03,z),[4.939,5.07,5.847],'旧圩闸与水尺')
    # Fragment of a flood keeper's cottage on the north bank.
    with m.at(-.912,.344,-9.923):
        m.box(0,-.298,0,3.189,.63,2.651,'77614c',STONE)
        m.box(0,.563,-.807,2.79,1.106,.247,'83472d',MASONRY)
        chipped_wall(m,(-1.391,.033,-.876),(-1.326,.041,.851),.727,.236,'81664b',seed=411)
        m.box(-.933,1.295,-.513,.522,2.592,.548,'75422c',MASONRY)
        for h in (.874,2.458):m.box(-.937,h,-.514,.647,.124,.621,SAND,STONE)
        for i in range(3):m.box(.449+.245*i,.652,.743,.076,1.342,.103,'473b2e',TIMBER)
        m.beam((1.103,1.339,.709),(-.967,.154,.69),.102,FIR,TIMBER)
        strewn(m,.487,.092,.037,541,.869,33,'834332')


def cable_punt(p):
    m=p.mesh('fr_chain_ferry')
    offsets=[(-1.272,1.464,.076),(-1.074,1.938,.044),(-.872,2.17,.017),
             (.858,2.17,.017),(1.033,1.982,.044),(1.27,1.543,.076)]
    hull=lambda w,d,h:dock._hull(offsets,d,w,h)
    dock._loft(m,[hull(.746,.889,-.34),hull(.946,.95,.208),hull(1.,1.,.387)],'343b33',TIMBER,False,True)
    dock._loft(m,[hull(1.,1.,.384),hull(1.009,1.005,.443)],'7e3528',PAINTED,False)
    dock._deck(m,hull(.981,.958,.391),hull(1.,.996,.461),'73503a')
    for h,c,r in ((.157,'494339',.042),(.445,'c2a77c',.059)):
        q=hull(1.017,1.017,h)
        dock._tube(m,q+q[:1],r,c,TIMBER,5)
    for j in range(19):
        m.box((j-9)*.129,.496,0,.123,.038,3.09+.836*ramp(abs(j-9),9.,6.8),
              tint('855c39',.914+.133*sin(j*1.872)),TIMBER)
    for t in (-1,1):
        with m.at(0,.531,t*1.944):
            m.box(0,.169,0,1.741,.372,.193,'36534b',PAINTED)
            m.box(0,.353,0,1.841,.073,.233,LIME,PAINTED)
            for j in range(5):
                m.box(-.732+j*.367,.146,.159*t,.077,.574,.084,'4e4132',TIMBER)
        for s in (-1,1):
            with m.at(s*.964,.512,t*1.477):
                dock._profile(m,0,0,0,[(.0,.097),(.184,.069),(.207,.091),(.249,.098)],IRON,IRONWORK,7)
                m.rod((-.126,.196,0),(.127,.196,0),.039,FIR,TIMBER,6)
        m.box(0,.689,t*1.642,1.377,.291,.473,'475247',TIMBER)
        m.box(0,.856,t*1.642,1.463,.062,.516,OAK,TIMBER)
    # Weather screen around the hand winch; passengers have an open gangway.
    for t in (-1,1):
        for z in (-1.879,-.764):
            m.box(t*.813,1.266,z,.087,1.494,.094,FERRO,IRONWORK)
            m.beam((t*.813,1.673,z),(t*.531,2.004,z),.047,'4a6258',IRONWORK)
        m.prism((t*.498,2.088,-1.332),(t*.498,-.091,0),(0,.04,0),(0,0,.76),'466158',ROOF)
        for j in range(4):
            z=-1.973+.444*j
            m.beam((0,2.248,z),(t*.978,2.066,z),.032,'86653d',METAL)
    m.box(0,2.174,-1.329,.092,.121,1.579,SAND,PAINTED)
    m.box(-.368,.769,-1.081,.579,.441,.572,FERRO,IRONWORK)
    dock._wheel(m,-.396,1.192,-.703,.273,0,GILT,6)
    dock._disk(m,-.396,1.192,-1.618,.091,1.008,FIR,TIMBER)
    for z in (1.166,-1.213):
        handrail(m,(-1.117,.542,z-.484),(-1.117,.542,z+.474),.449,.49,FERRO)
        m.cyl(-1.121,.993,z,.06,.077,GILT,BRASSWORK,7)
    with m.at(.804,0,1.736,pi*.331):dock._buoy(m,0,1.12,0,.246)
    m.cyl(.79,.604,1.539,.046,.816,FIR,TIMBER,7)
    return m

def ferry(p):
    water=TIDE
    deck=-.179
    x,z=-9.864,2.404
    p.marker('ferry',(-6.693,2.511,2.733),[7.776,3.749,6.427])
    m=p.mesh('done_ferry')
    cable_punt(p)
    f=p.pin('ferry',x,water,z,0,1.,'done_ferry')
    f.add('fr_chain_ferry')
    f.add('harbor_cask',-.748,.507,.909,.08,.86)
    f.add('harbor_grain',.226,.507,1.06,-.27,.731)
    f.add('harbor_crate',.713,.518,1.079,.071,.669)
    trestle(m,(-8.263,deck,z),(-4.428,.326,z),3.282,1.618,'7c5e42',3.151,0)
    trestle(m,(-14.821,deck,z),(-18.873,.218,z),2.361,1.64,'826042',3.107,0)
    trestle(m,(-8.916,water+.552,z),(-8.12,deck+.052,z),1.227,1.4,'997d57',1.,0,False)
    for sign in (-1,1):
        for x0,y0,z0 in [(-8.076,deck+.021,1.391),(-14.966,deck+.019,.963)]:
            p.put('harbor_bollard',x0,y0,z+sign*z0,0,1.14,'done_ferry')
        dock._cable(m,(x+.953,water+.748,z+sign*1.453),(-8.079,deck+.247,z+sign*1.39),.081,.024,'8e6644',7,TIMBER)
        handrail(m,(-14.993,deck,z+sign*1.093),(-18.693,.231,z+sign*1.084),.591,1.,FIR,True)
    trestle(m,(-7.417,-.079,.831),(-7.417,-.073,-1.059),2.127,1.413,guard=0)
    p.put('harbor_derrick',-7.446,-.04,-.164,pi-.306,.715,'done_ferry')
    p.put('harbor_rescue',-6.858,.022,.828,.013,.857,'done_ferry')
    f=p.pin('ferry',-3.758,.148,5.258,-.069,1.,'done_ferry')
    with m.at(*f.pose,.861):
        small_lodge(m,'756042','495558',True)
    f.smoke(-.925,2.682,-.363,.236,.105)
    f.add('harbor_bench',-1.219,.038,1.262,-.071,.931)
    f.add('harbor_grain',1.106,.066,1.272,0,.91)
    f.lamp(1.731,.032,1.421,.844)
    f.glow(-.624,1.527,1.167,.623)
    f.walk((-1.627,.068,-1.37),(1.892,.098,-1.361))
    p.lantern(-7.276,.031,3.888,'done_ferry',.0,.731)
    p.lantern(-15.78,-.026,1.376,'done_ferry',.0,.845)
    p.put('harbor_dray',-5.614,.163,2.519,0,.874,'done_ferry')
    p.put('harbor_crate',-6.189,.104,1.222,0,.93,'done_ferry')
    p.put('harbor_crate',-6.146,.606,1.219,.13,.748,'done_ferry')
    p.put('harbor_crate',-5.417,.176,1.259,.38,.87,'done_ferry')
    # Construction barge and fresh piling. Neither provides a crossing yet.
    w=p.mesh('work_ferry')
    trestle(w,(-7.619,-.084,z),(-4.428,.326,z),1.587,1.18,guard=0)
    p.put('pass_derrick',-4.479,.124,4.741,.107,.73,'work_ferry')
    p.put('harbor_lighter',-9.243,TIDE,1.749,-1.891,.941,'work_ferry')
    p.put('harbor_crate',-5.739,.194,2.253,.035,.788,'work_ferry')
    p.lantern(-6.718,.083,3.133,'work_ferry',.0,.72)
    p.walk((-5.522,.228,2.802),(-7.288,.039,2.789),'work_ferry')
    for j in range(8):
        w.box(-3.924,.245+j*.085,6.131,2.916,.079,.799,tint(OAK,.887+.081*sin(j)),TIMBER)
    # Silted pier heads. Leave a berth-sized opening all the way down the river.
    m=p.mesh('old_ferry')
    for x0 in (-7.931,-7.019,-6.103,-14.833,-15.955):
        for sign in (-1,1):
            d=1.334 if x0>-10 else 1.051
            top=TIDE+.787+.227*sin(5.173*x0+sign)
            m.cyl(x0,TIDE-1.687,z+sign*d,.13,top-TIDE+1.687,'513e2c',TIMBER,8,.119)
            m.cyl(x0,top-.167,z+sign*d,.14,.086,'4b4036',IRONWORK,8)
    m.beam((-7.923,TIDE+.791,3.721),(-5.872,TIDE+1.1,3.739),.152,'695039',TIMBER)
    with m.at(-3.926,.212,5.031,-.173):
        chipped_wall(m,(-1.353,0.,-.764),(1.453,0.,-.764),.447,.311,'7c5e47',seed=384)
        strewn(m,.376,.043,.224,14,.883,17,'79573a')
    p.put('harbor_lighter',-12.993,TIDE-.388,5.994,.667,.899,'old_ferry')
    for j in range(7):
        gap=.008*j*j
        m.prism((-6.211-j*.212,-.021-j*.043,3.761-gap),(.098,.019,0),(0,.037,0),
                (0,.037-gap*.34,.592+.094*sin(j*1.63)),'69523d',TIMBER)


def harvested(p,index,parcel):
    x,z,w,d,r,h,c,t=parcel
    if index==1:d-=2.314;z-=1.137
    if t:w,d,r=d,w,r+pi*.5
    tag,earth,leaf,tip,width,rise=valley.CROPS[c]
    m=p.mesh('done_farm')
    n=max(6,round(w/(width*1.092)))
    k=max(5,round(d/.583))
    rng=random.Random(851+index)
    f=p.pin('farm',x,h,z,r,1.,'done_farm')
    with m.at(*f.pose):
        for j in range(n):
            left=(j/n-.5)*w
            col=tint(leaf,rng.uniform(.89,1.136))
            tipcol=tint(tip,rng.uniform(.84,1.029))
            prev=None
            for i in range(k+1):
                u=i/k
                v=sin(pi*j/n)*sin(pi*u)
                bend=.082*v*sin(u*5.169+d*.371)
                centre=left+bend
                depth=(u-.5)*d+.088*v*cos(j*.17)
                height=.013+rise*(.771+.124*sin(u*8.272+j*1.619))
                strip=[(centre+t*w/n,b,depth) for t,b in ((0.,.021),(.206,.037),(.347,height),(.747,height*.784),(.949,.026),(1.,.021))]
                if prev:
                    for q,b in enumerate((earth,col,tipcol,col,earth)):
                        m.face([prev[q],prev[q+1],strip[q+1],strip[q]],b,SOIL if q in (0,4) else FIELD,Y,(.67,1.,1.,.8))
                    if rng.random()>.041:
                        f.add('valley_'+tag,centre+.499*w/n,.43*height+.026,depth-.472*d/k,
                              rng.uniform(-.47,.35),rng.uniform(.809,1.324))
                prev=strip
        for sign in (-1,1):
            m.prism((0,.004,sign*(d*.5+.054)),(.5*w+.104,0,0),(0,.079,0),(0,0,.131),'805f3b',SOIL)
        if index in (0,2,3,4,6):
            handrail(m,(-.5*w-.033,.012,-.5*d-.094),(-.5*w-.033,.008,.5*d+.115),.432,1.365,'644b36',True)
    # Wet crops keep their long drainage furrows. A ruined gate and occasional
    # split-rail fence identify the old plots before the first reconstruction.
    if index in (0,2,4,6):
        m=p.mesh('lot_farm')
        with m.at(*f.pose):
            handrail(m,(-w*.5,.0,d*.5),(-.126,.01,d*.5),.39,1.192,'665640',True)
            m.beam((-.264,.397,d*.5),(1.762,.011,d*.5),.063,FIR,TIMBER,.116)
            for j in range(5):
                h0=.104+.213*sin(j+4.13)**2
                m.cyl(-.5*w,.0,d*.5-1.26*j,.054,h0,FIR,TIMBER,6)
    m=p.mesh('work_farm')
    with m.at(*f.pose):
        for j in range(0,max(1,int(w/.591)),1):
            off=-.5*w+.281+j*.591
            m.prism((off,.013,0),(.294,0,0),(0,.024,0),(0,0,.48*d),tint('7e5938',.824+.091*sin(4.037*j)),SOIL)
            m.prism((off,.055,0),(.155,0,0),(0,.044,0),(0,0,.48*d),'6c4730',SOIL)

def farm(p):
    key='done_farm'
    p.marker('farm',(4.965,BANK+5.56,-1.686),[12.54,6.78,5.823])
    m=p.mesh(key)
    with m.at(5.081,BANK,-1.618):
        yardsurface(m,12.684,5.221,'96774d',GRAVEL)
    f=p.pin('farm',1.797,BANK+.089,-1.671,-.168,.916,key)
    f.add('valley_tower')
    p.rotor(key,'valley_sails',*f.pos(0,5.332,2.407),f.pose[-1],f.size,-.41)
    f=p.pin('farm',7.781,BANK+.089,-2.015,-.042,.961,key)
    f.add('valley_barn')
    f.add('harbor_grain',-1.696,.0,2.223,-.162,.837)
    f.add('harbor_grain',-1.131,.015,2.273,.093,.926)
    f.add('harbor_crate',1.821,.0,2.313,-.061,.86)
    f.add('harbor_dray',-.114,.0,2.467,.126,.844)
    f.lamp(-3.037,.0,2.427,.864)
    f.glow(.36,1.251,1.89,.569)
    p.lantern(-.694,BANK+.089,.486,key,0,.783)
    p.walk((-.001,BANK+.103,.645),(3.841,BANK+.094,.512),key)
    p.walk((4.219,BANK+.114,-.279),(4.156,BANK+.113,-3.638),key)
    p.put('valley_rick',10.889,BANK+.079,-2.682,.21,.741,key)
    p.put('valley_rick',10.854,BANK+.079,-1.121,-.094,.674,key)
    p.put('valley_rick',12.549,p.sample(12.549,-2.717),-2.717,.25,1.081,key)
    p.put('valley_rick',12.697,p.sample(12.697,-.895),-.895,-.14,.838,key)
    # Pipe stand and water wheel regulator at the downstream end of the mill.
    with m.at(.543,BANK+.081,-2.719):
        m.box(-.88,.337,-.037,.667,.636,1.318,'8e5842',MASONRY)
        dock._wheel(m,-.976,.953,.179,.487,14,'965030',7)
        dock._disk(m,-.979,.953,-.811,.094,1.133,IRON,IRONWORK)
        pipe=[(-.886,.862,-.539),(-1.151,.859,-.548),(-1.227,.812,-.662),
              (-1.272,.771,-1.906),(-1.27,.59,-2.201),(-1.27,-.839,-2.581)]
        dock._tube(m,pipe,.15,'4c615d',METAL,11)
        for pt in (pipe[2],pipe[3],pipe[-1]):m.cyl(*pt,.211,.091,'794731',IRONWORK,9)
        m.box(-1.275,.254,-1.828,.381,.878,.353,FIR,TIMBER)
    for i,parcel in enumerate(POLDERS):harvested(p,i,parcel)
    w=p.pin('farm',5.116,BANK,-1.524,0,1.,'work_farm')
    w.add('fr_stage0',2.164,0,0)
    w.add('pass_derrick',-3.577,.024,.404,-.24,.94)
    w.add('harbor_crate',-5.256,.011,-1.61,.261,.794)
    w.add('harbor_dray',-2.819,.033,1.849,.164,.72)
    w.lamp(5.752,.012,2.197,.927)
    w.walk((-.889,.073,2.386),(4.537,.066,2.336))
    m0=p.mesh('lot_farm')
    with m0.at(1.789,BANK,-1.489):
        for j in range(16):
            if j in (1,4,5,14):continue
            a=TAU*j/16
            with m0.at(1.967*sin(a),.033,1.967*cos(a),a):
                ht=.411+.34*cos(3.319*a)+1.411*ramp(j,5,9)*ramp(j,13,11)
                m0.box(0,.5*ht-.073,0,.769,ht+.081,.342,tint('755345',.894+.136*cos(a*3.977)),MASONRY)
                m0.box(0,ht-.034,0,.746,.079,.391,'9f886d',STONE)
        strewn(m0,.034,.053,-.713,719,1.227,22,'855339')
        m0.beam((-1.132,.25,.472),(-.367,2.71,-1.314),.239,'544230',TIMBER)
        m0.beam((1.312,.081,1.041),(.337,2.63,-1.401),.246,'725136',TIMBER)
        m0.box(0,2.591,-1.318,1.913,.261,.217,'48362c',TIMBER)
        dock._wheel(m0,.0,2.49,-.939,.679,23,'916750')
        dock._disk(m0,0,2.49,-1.689,.107,.917,'684130',IRONWORK)

def osier(p):
    rng=p.seed
    for sign in (-1,1):
        bank(p,lambda t:(course(t)+sign*breadth(t),t),1110,'816749',39,.917)
    # Sedge follows the waterline and catches glints from the current.
    for j in range(2958):
        x=rng.uniform(-32.73,31.72)
        z=rng.uniform(-27.61,32.913)
        if j<1024:
            x=rng.uniform(-15.67,28.62)
            z=cut(x)+rng.choice((-1.71,1.686))+rng.uniform(-.33,.53)
        if p.cleared(x,z,.19) or p.kerb(x,z)[0]<.36:continue
        h=p.sample(x,z)
        if not TIDE-.184<h<TIDE+.37:continue
        s=rng.uniform(.673,1.84)
        for q in range(rng.randint(1,3)):
            u=x+rng.uniform(-.371,.371)
            v=z+rng.uniform(-.311,.311)
            y=p.sample(u,v)
            if y>TIDE-.19:p.put('valley_reeds',u,y-.038,v,rng.uniform(-pi,pi),s*rng.uniform(.71,1.347))
    for j in range(131):
        x,z=rng.uniform(-12.,24.),rng.choice((-21.173,18.44))+rng.uniform(-.86,.89)
        if p.cleared(x,z,.483) or p.kerb(x,z)[0]<.61:continue
        h=p.sample(x,z)
        if h<TIDE+.187:continue
        p.put('elm%d'%(j%4),x,h-.113,z,rng.uniform(.0,TAU),rng.uniform(.426,1.022))
    p.vegetation=lambda x,y,z,g,b:(g*(1.471 if y>.09 else .467),.962 if y<1.7 else .65,.718+.3*ramp(abs(z),11.,27.))
    p.scatter(.748,.759,.079,1.078,.061)

def willow(p):
    """A coppiced willow with an old hollow trunk and pendulous shoots.

    The canopy uses actual leaf cards so summer wind and winter leaf loss
    match the forest on either side of the water.
    """
    rng=random.Random(4709)
    r=rng.uniform
    m=p.mesh('elm_waterwillow')
    trunk=[(0.,-.211,.0),(.137,.322,.062),(.247,1.082,.106),(.467,1.397,.231)]
    for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
        m.rod(a,b,.26-.041*j,'59402c',BARK,8,.216-.041*j)
    for j in range(9):
        theta=TAU*j/9
        side=(cos(theta),0,sin(theta))
        root=trunk[-1]
        m.rod(trunk[1],add(scale(side,.468),(.13,-.051,.06)),.129,'59402c',BARK,6,.071)
        hip=add(root,add(scale(side,r(.241,.483)),(.0,r(.306,.711),0)))
        m.rod(root,hip,.104,'503b2e',BARK,6,.074)
        for i in range(3):
            a=theta+r(-.442,.412)
            out=(cos(a),0,sin(a))
            crosswise=(-sin(a),0,cos(a))
            top=add(hip,add(scale(out,r(.546,1.127)),(.0,r(.468,1.746),.067)))
            tip=add(top,add(scale(out,r(.36,.781)),(.0,r(-.38,.279),.0)))
            m.rod(hip,top,.046,'614c34',BARK,5,.017,False)
            m.rod(top,tip,.023,'674a30',BARK,5,.008,False)
            botany.card(m,mix(hip,top,.21),add(tip,(0,.45,0)),crosswise,r(1.32,1.871),'516431',1,.33)
            for s in (-1,1):
                bud=add(top,add(scale(crosswise,s*.367),(0,.622,0)))
                botany.card(m,mix(hip,top,.489),bud,out,1.31,'476337',1,.21)
            for q in range(4):
                b=add(add(mix(top,tip,r(-.13,1.27)),scale(crosswise,r(-.407,.32))),(.0,.18,.0))
                drop=add(b,add(scale(out,r(.082,.511)),(r(-.14,.03),-r(.642,1.81),r(.0,.165))))
                width=tint('657335',r(.563,.911))
                botany.card(m,b,drop,crosswise,r(.51,.893),width,1,.23,.84)
    poses=[(-8.616,-4.073,.684),(-4.773,8.298,.812),(-2.141,10.084,.714),
           (-20.48,5.749,1.106),(-22.873,6.414,.883),(-22.689,-.361,1.031),
           (-18.26,-2.844,.791),(-11.641,-12.861,.779),(-13.76,-23.083,1.129),
           (5.579,-10.413,.776),(14.031,-12.42,.728),(8.196,10.366,.676),
           (19.655,11.879,.876),(29.016,-3.347,.93),(27.944,4.131,.811),
           (3.659,18.639,.974),(-.764,16.894,1.),(-.441,18.642,.69)]
    for j,(x,z,s) in enumerate(poses):
        h=p.sample(x,z)
        if h<TIDE-.037:continue
        p.put('elm_waterwillow',x,h-.123,z,j*3.859,s)
        p.clear(x,z,1.214,1.203)
    m=p.mesh('bush_marshreed')
    for j in range(13):
        a=r(0,TAU)
        root=(.271*cos(a),-.022,.227*sin(a))
        tip=(root[0]*1.89+.112,r(.377,.927),root[2]*1.42)
        c=tint('86834a',r(.719,1.109))
        botany.card(m,root,tip,(-sin(a),0,cos(a)),r(.321,.552),c,2,.113,.48)
        if j%4:continue
        m.beam(root,tip,.018,'786136',TIMBER)
        m.beam(tip,add(tip,(.071,.152,.0)),.052,'967951',TIMBER,.028)
    for j in range(2321):
        z=r(-31.,31.)
        x=course(z)+rng.choice([-1,1])*(breadth(z)+r(.18,3.011))
        if j<712:x=r(-26.,29.);z=r(12.,24.)
        if p.cleared(x,z,.146) or p.kerb(x,z)[0]<.157:continue
        h=p.sample(x,z)
        if TIDE-.133<h<TIDE+.293:
            p.put('bush_marshreed',x,h-.047,z,r(.0,TAU),r(.728,1.557))
    # A timber revetment catches the almost vertical silt banks opposite the mill.
    prev=None
    for i in range(103):
        x=-11.87+i*.321
        z=cut(x)-1.268-.071*sin(.281*x)
        if abs(x+5.167)<2.492:
            prev=None
            continue
        h=min(p.sample(x,z-.597)+.034,.081+r(-.062,.083))
        if h<TIDE+.2:
            prev=None
            continue
        if i%3==1:
            m=p.bg
            m.cyl(x,TIDE-.26,z+.114,.074,h-TIDE+.31,'684d32',TIMBER,7)
            m.cyl(x,h-.033,z+.114,.084,.037,'443c30',IRONWORK,7)
        if prev:
            m=p.bg
            if i%7:
                pt=(x,h-.124,z)
                m.prism(mix(pt,prev,.5),scale(sub(pt,prev),.483),(.0,.156,.0),(.0,.0,.057),'735c3d',TIMBER)
                m.box(x-.156,(TIDE-.148+h-.29)*.5,z,.309,h-.181-TIDE,.094,'524333',TIMBER)
        prev=(x,h-.124,z)

def ice_sheet(p):
    """Continuous opaque river cover with hairline fractures. Crevices branch
    and taper towards the bank and individual plates lift along the edges."""
    m=p.mesh('floes_H')
    rng=random.Random(6082)
    r=rng.uniform
    # Keep unbroken ice on the flooded flats as well as in the main channel.
    m.face([(x,TIDE+.019,z) for x,z in ((-88,-88),(-88,88),(88,88),(88,-88))],
           '74868a',ICE,Y)
    def point(i,j):
        return (i*1.478+.436*sin(i*43.729+j*21.9),TIDE+.044+.014*sin(i*1.384+j*2.211),
                j*1.214+.313*cos(j*36.19-i*8.45))
    def fracture(x,z,a,length,width,depth=0):
        origin=(x,TIDE+.068,z)
        while length>.11:
            step=min(length,r(.162,1.097))
            angle=a+r(-.319,.319)
            target=add(origin,(step*cos(angle),.0,step*sin(angle)))
            crosswise=(-width*sin(angle),.0,width*cos(angle))
            m.face([sub(origin,crosswise),add(origin,crosswise),add(target,crosswise),sub(target,crosswise)],
                   '506570',ICE,Y)
            if depth==0 and rng.random()<.174:
                fracture(target[0],target[2],angle+r(.612,1.297),length*.57,width*.673,1)
            origin=target
            width*=.893
            length-=step
    for i in range(-32,41):
        for j in range(-47,43):
            x,y,z=point(i,j)
            if p.sample(x,z)>TIDE+.387:continue
            pts=[point(i,j),point(i,j+1),point(i+1,j+1),point(i+1,j)]
            target=mix(pts[0],pts[2],.503)
            bank=ramp(p.sample(x,z),TIDE-.79,TIDE+.076)
            col=blend('8197a1','afbcbd',r(.038,.62)+.329*bank)
            inset=.014+.123*bank
            for q in range(4):
                m.face([mix(pts[q-1],target,inset),mix(pts[q],target,inset),target],tint(col,r(.978,1.027)),ICE,Y)
            if rng.random()<.084 and abs(x)<31 and abs(z)<36:
                fracture(x,z,r(.0,TAU),r(1.891,5.267),r(.013,.057))


def marsh():
    p=Frontier('H',TIDE,[2.167,.694,-1.257,34.937,-.298],marshland)
    dykes(p)
    p.make_ground()
    sluice(p)
    ferry(p)
    farm(p)
    telegraph(p,[(-2.118,3.724),(4.26,3.294),(9.682,2.882),(17.136,2.407),(25.71,1.896),(33.114,.291)],3.212,.296,'done_farm')
    willow(p)
    osier(p)
    ice_sheet(p)
    return p
