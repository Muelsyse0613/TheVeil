"""Street and court side of workers' dwellings and covered markets."""
from quarter_fittings import *


def _wash(m,x,y,z,width):
    """The tether sags and each textile turns separately on the line."""
    with m.at(x,y,z,pi):
        def line(t):
            return width*(t-.5),-.097*sin(pi*t),.168+.036*sin(pi*t)
        for t in (0,1):
            p=line(t)
            m.beam((p[0],-.319,.012),p,.043,OAK,TIMBER)
        for j,c in enumerate(('b9aa8e','7a8078','a59d8c','b2a48b','6c7776')):
            t=j/5
            a,b=line(t+.014),line(t+.174)
            m.beam(line(t),line(t+.2),.015,CORD,TIMBER)
            dy=-.295-.096*(j%3)
            p,q=add(a,(.031,dy,.096)),add(b,(.049,dy-.029,.049))
            mid=add(mix(p,q,.5),(0,.03,.047))
            for pts in ([a,b,mid],[a,mid,p],[b,q,mid]):
                for s in EDGES:
                    m.face(pts,c,PLAIN,(0,0,s),(.97,.92,.74))


def _bouquet(m,x,y,z,w):
    """A pair of modest window boxes with flowering nasturtiums."""
    with m.at(x,y,z):
        m.box(0,0,0,w,.122,.151,WINE,TIMBER)
        m.box(0,.052,0,w+.028,.047,.179,OAK,TIMBER)
        for j in range(9):
            u=w*(j/9-.458)
            top=(u+.057*cos(j),.144+.058*sin(5*j),.062+.047*sin(j))
            m.beam((u,.057,0),top,.088,tint('5c663a',.951+.298*sin(j)),LEAF,.056)
            if j%3==1:
                m.cyl(*top,.043,.042,'b77343' if j==1 else '943f2a',LEAF,5,.031)


def _court(m,w,d,eave,levels,wall,paint,style):
    with m.at(z=-d/2,rot=pi):
        for i in range(levels):
            for j in range(4):
                x=(j-1.5)*1.109
                if i==0 and j==1:
                    h._door(m,x,0,paint)
                else:
                    h._sash(m,x,.806+1.32*i,.006,.502,.724,(i+j+style)%3==0,STONECAP,1,1)
        m.box(0,1.407,.031,w-.113,.07,.071,tint(wall,1.28),MASONRY)
        trough(m,0,eave-.011,.126,w+.186)
        hopper(m,2.162,.139,.016,eave-.013,-1)
        if style%2:lean_shed(m,1.332,.212,1.092,.361,.927,UMBER)
        else:
            m.box(1.459,.184,.184,.894,.376,.339,UMBER,TIMBER)
            m.box(1.459,.373,.184,.939,.045,.414,LOW_GREEN,PAINTED)
            for s in EDGES:
                m.box(1.459+s*.327,.203,.374,.034,.352,.033,FERRO,IRONWORK)
        cask(m,-2.037,.015,.205,.146)
        if style%3!=1:_wash(m,-.738,1.851,.371,1.838)
        else:_bouquet(m,.5,1.737,.087,.629)
        if levels>2:
            m.box(0,2.76,.041,w+.099,.091,.117,STONECAP,PLASTER)
            rail(m,(-1.91,2.811,.361),(.162,2.811,.361),.36,count=8)
            m.box(-.872,2.798,.16,2.109,.1,.442,STONECAP,STONE)


def _hearth(m,x,y,z,tall,c,pots,fired=False):
    h._stack(m,x,y,z,tall,.543,.395,c,pots)
    m.box(x,y+tall*.36,z,.599,.096,.427,LEAD,METAL)
    if fired:m.flue(x-.271+.271/pots,y+tall+.315,z,.106,.336)


def _paired(m,w,d,eave,c,paint,roof):
    """Back-to-back terraces with central stair and paired shaped gables."""
    for s in EDGES:
        with m.at(s*w*.251):
            gable(m,w*.494,d,eave+.016,1.115,c,roof,LOW_GREEN,.047)
            with m.at(z=d/2+.059):
                for j in range(4):
                    dx=.993-.247*j
                    y=eave+.044+.266*j
                    m.box(0,y+.114,0,dx*2,.26,.209,c,MASONRY)
                    for side in EDGES:
                        m.box(side*dx,y+.106,.014,.136,.279,.238,LIME,PLASTER)
                        m.box(side*(dx-.069),y+.237,.018,.366,.074,.264,STONECAP,PLASTER)
                m.box(0,eave+1.155,0,.656,.111,.279,PALE,PLASTER)
                h._porthole(m,0,eave+.478,.111,.208,s>0)
                h._pinnacle(m,0,eave+1.209,0,.411)
            with m.at(z=-d/2-.068,rot=pi):
                vents(m,0,eave+.36,0,.713,.306,4)
            _hearth(m,s*.456,eave,-.418,1.251,CHERRY,2,s<0)
        with m.at(z=d/2):
            h._door(m,s*.451,.016,paint if s>0 else CHERRY,True)
            h._oriel(m,s*1.523,.135,.004,1.238,1.163,paint,s<0)
            _bouquet(m,s*1.514,1.642,.119,.777)
            for q in (.582,1.649):
                h._sash(m,q*s,2.129,.005,.644,.862,q>.6,LIME,1,2,1)
            hopper(m,s*2.213,.15,.011,eave-.037,-s)
    m.box(0,1.471,d/2+.04,w+.083,.076,.141,PALE,PLASTER)
    utility(m,.923,1.454,d/2+.018,size=.887)


def _mansard(m,w,d,eave,c,paint,roof):
    """Tall rentals with a canted bay, balcony and dormers on all four pitches."""
    h._rect_hip(m,eave+.025,eave+.927,w+.286,d+.303,w-.714,d-.654,roof,SLATES,5)
    h._rect_hip(m,eave+.927,eave+1.281,w-.677,d-.627,w-1.168,.289,LOW_GREEN,ROOF,4)
    m.box(0,eave+1.272,0,w-1.137,.091,.355,DEEP,METAL)
    for s in EDGES:
        for side in EDGES:
            with m.at(s*1.268,eave+.092,side*(d/2+.056),pi if side<0 else 0):
                dormer(m,0,0,0,.838,.895)
        _hearth(m,s*1.784,eave,-.221,1.412,OXBLOOD,3,s<0)
    with m.at(z=d/2):
        h._door(m,0,.018,paint)
        for j in range(2):
            h._sash(m,0,2.104+1.317*j,.003,.651,.829,j==1,LIME,1,2,1)
        h._balcony(m,0,1.573,.012,1.141,paint)
        _bouquet(m,.003,2.012,.506,.752)
        for s in EDGES:
            x=1.391*s
            h._oriel(m,x,.123,.008,1.339,1.249,paint,s<0)
            h._oriel(m,x,1.428,.008,1.339,1.242,paint,s>0)
            for u in (.993,1.796):
                h._sash(m,u*s,3.418,.009,.485,.729,u==.993,LIME,1,1,1)
            m.box(s*.561,2.173,.043,.114,3.834,.146,tint(c,1.23),MASONRY)
            for v in (.271,1.41,2.732,3.873):
                m.box(s*.561,v,.064,.167,.09,.196,STONECAP,PLASTER)
            hopper(m,s*2.183,.153,.016,eave-.029,-s)
        utility(m,-.551,1.272,.077,size=.866)
        h._frieze(m,0,eave-.245,.059,w-.239,.184,.097)


def _loft_row(m,w,d,eave,c,paint,roof):
    """Rendered town houses sharing chimney breasts and an attic drying rail."""
    with m.at(rot=pi/2):
        gable(m,d,w,eave+.023,1.224,c,roof,DEEP,.121,SLATES)
        for s in EDGES:
            with m.at(rot=0 if s>0 else pi):
                h._porthole(m,0,eave+.452,w/2+.024,.211,s>0)
    h._row_lights(m,.14,(eave+.382,-.977),(eave+1.046,-.254),2.189,7)
    for x in (-1.478,0,1.478):
        dormer(m,x,eave+.138,d/2+.027,.935,.922)
    for s in EDGES:
        _hearth(m,s*2.102,eave,-.391,1.43,c,2,s>0)
        with m.at(z=d/2):
            h._door(m,s*.471,.022,paint if s<0 else CHERRY)
            h._oriel(m,s*1.559,.157,.004,1.201,1.181,paint,s<0)
            h._balcony(m,s*1.27,1.591,.007,1.944,FERRO)
            for j in range(3):
                h._sash(m,s*(.467+j*.711),2.099,.008,.45,.893,(j+s)%3==1,LIME,1,1,1)
            if s==1:_bouquet(m,1.649,2.026,.519,.981)
            hopper(m,2.211*s,.135,.014,eave-.024,-s)
    utility(m,0,1.332,d/2+.047,size=.91)
    m.box(0,1.434,d/2+.03,w+.083,.07,.112,STONECAP,PLASTER)


def house(style):
    if style>=3:return (cottage,landing,sunroom)[style-3]()
    m=Parcel('house_%d'%style)
    c,paint,roof,levels,build=[
        ('934d39',BOTTLE,SLATE_BLUE,2,_paired),
        ('834838',DEEP,'464b4e',3,_mansard),
        ('aa9170',BLUE,'42474b',2,_loft_row),
    ][style]
    w,d,eave=4.618,FRONT-REAR,.26+1.32*levels
    with m.at(z=(REAR+FRONT)*.5):
        m.box(0,eave/2,0,w,eave,d,c,PLASTER if style==2 else MASONRY,.58,False)
        cornice(m,w,d,eave,c)
        for s in EDGES:flank(m,s*w/2,0,d,levels,eave,c,style+int(s<0))
        _court(m,w,d,eave,levels,c,paint,style)
        build(m,w,d,eave,c,paint,roof)
        with m.at(z=d/2):
            trough(m,0,eave-.012,.134,w+.189)
            if style==2:
                brackets(m,0,1.533,.027,4.009,9,paint)
            elif style==1:
                roof_fence(m,0,eave+1.311,0-(d/2),2.914)
                h._profile(m,0,3.912,.11,.068,.049,9,BRONZE,BRASSWORK)
            else:
                for sx in EDGES:
                    brackets(m,1.537*sx,1.426,.051,.924,3,paint)
    crock(m,-.935,.01,1.124)
    return m


def _hall(m,w,d,y,c,paint):
    """Broad glass barrel vault with fanlight and shallow side aisles."""
    r=1.132
    for side in EDGES:
        a,b=(side*r,y+.418),(side*(w/2+.133),y+.021)
        for s in EDGES:
            m.face([(*a,s*d/2),(*b,s*d/2),(a[0],y,s*d/2)],c,MASONRY,(0,0,s))
        m.face([(*a,-d/2),(*b,-d/2),(*b,d/2),(*a,d/2)],LOW_GREEN,ROOF,Y)
        for j in range(6):
            z=d*(j/5-.5)
            m.beam((*a,z),(*b,z),.038,PEWTER,METAL)
    m.box(0,y+.195,0,2*r,.412,d,DEEP,PAINTED)
    with m.at(0,y+.407,0,size=r/1.376):
        annex._vault(m,0,0,0,1.376,(d+.148)*1.376/r,'5b7374')
    for s in EDGES:
        with m.at(z=s*d/2,rot=pi if s<0 else 0):
            h._sash(m,0,y+.202,.015,2*r-.103,.286,True,paint,7,0)


def _clerestory(m,w,d,y,c,paint):
    h._rect_hip(m,y+.012,y+.563,w+.289,d+.278,w-.754,1.362,SLATE_BLUE,SLATES,6)
    annex._lantern(m,0,y+.491,0,w-.819,1.311,paint)
    for s in EDGES:h._pinnacle(m,s*1.546,y+1.451,0,.691)


def _cupola(m,w,d,y,c,paint):
    h._rect_hip(m,y+.021,y+.737,w+.239,d+.273,w-1.372,1.449,PLUMBAGO,SLATES,5)
    m.box(0,y+.723,0,w-1.281,.092,1.514,DEEP,METAL)
    m.cyl(0,y+.739,0,.693,.597,paint,PAINTED,8)
    for j in range(8):
        with m.at(rot=TAU*(j+.5)/8):
            h._sash(m,0,y+1.033,.648,.333,.404,True,PALE,1,1)
            m.box(.26,y+1.032,.612,.062,.584,.057,BRONZE,BRASSWORK)
    m.lathe(0,y,0,[(1.277,.71),(1.361,.782),(1.413,.749),(1.706,.531),(1.934,.211),(2.025,.113)],LOW_GREEN,ROOF,8)
    h._pinnacle(m,0,y+2.011,0,.719)
    for s in EDGES:vents(m,s*1.201,y+.614,.961,.381,.148,3)


def market(style):
    """Arcade in front, two produce stands and a recessed cart entrance at rear."""
    if style==3:return _grain_hall()
    m=Parcel('market_%d'%style)
    c,striped,paint,y,build=[
        ('974c36','8d4335',BOTTLE,2.108,_hall),
        ('905038','466269',LOW_GREEN,2.153,_clerestory),
        ('876044','91663a',DEEP,2.032,_cupola),
    ][style]
    w,d,z=4.647,2.191,-.49
    with m.at(z=z):
        m.box(0,y*.49,0,w-.247,y*.96,d-.301,c,MASONRY,.53,False)
        cornice(m,w,d,y,c,STONECAP)
        for s in EDGES:
            with m.at(s*w/2,0,0,s*pi/2):
                rows(m,0,0,0,d,y,2,c,True)
                downspout(m,-.924,.119,.141,y-.132)
        with m.at(z=-d/2,rot=pi):
            for s in EDGES:rows(m,s*1.55,0,0,1.551,y,2,c,False)
            h._panel(m,0,y*.5,0,1.56,y,c,MASONRY)
            with m.at(y=.116,z=.009):h._sliding_door(m,1.106,1.28,OAK)
            vents(m,0,1.751,.011,1.,.181,3)
            m.box(0,.076,.237,1.573,.149,.512,STONECAP,STONE)
            cargo(m,1.456,.014,.221,1)
            cask(m,-1.846,.012,.241)
        with m.at(z=d/2):
            h._opening(m,1.495,y,.492,.103,1.293,c,True,True,PALE,.094,9,True)
            for s in EDGES:
                x=1.534*s
                h._panel(m,x,y/2,0,1.588,y,c,MASONRY)
                if (style==1 and s==1) or style==2:
                    _tea_window(m,x,s,paint,striped,style==2 or s<0)
                else:
                    with m.at(x,0,0,size=.899):
                        annex._arcade(m,0,.012,1.727,style,striped)
                m.box(s*.763,.986,.043,.119,1.764,.121,paint,PAINTED)
                for top in (.231,1.671):
                    m.box(s*.763,top,.091,.167,.123,.187,BRONZE,BRASSWORK)
                for j in range(6):
                    m.box(x+(j-2.5)*.235,1.823,.029,.126,.073,.113,LIME,PLASTER)
            utility(m,.739,1.595,.017,size=.863)
            shop_badge(m,-.777,1.421,.112,style%2,paint)
            trough(m,0,y-.027,.127,w+.183,paint)
            m.box(0,.06,.168,1.091,.141,.508,STONECAP,STONE)
            m.box(0,.038,.438,1.179,.081,.212,LIME,STONE)
        build(m,w,d,y,c,paint)
    return m


def _small_court(m,x,z,w,d,levels,eave,c,paint):
    """Rear scullery, sashes to the stairwell and stacked slate hearths."""
    with m.at(x,0,z-d/2,pi):
        for j in range(levels):
            for s in EDGES:
                if not j and s<0:h._door(m,-.623,.007,paint)
                else:h._sash(m,.63*s,.722+1.271*j,.008,.59,.829,j==1,LIME,1,1)
        lean_shed(m,1.638,.203,.811,.359,.979,UMBER)
        hopper(m,-1.642,.126,.018,eave-.114,1)
        trough(m,0,eave-.007,.116,w+.232)
        cask(m,-1.994,.006,.216,.159)
        crock(m,.321,.012,.232,.117)


def cottage():
    """Pair of uneven mill cottages sharing a flower court and central flues."""
    m=Parcel('house_3')
    wall='8b513a'
    paint=LOW_GREEN
    w,d=4.589,1.981
    z=-.549
    y=2.757
    with m.at(z=z):
        m.box(0,y/2,0,w,y,d,wall,MASONRY,.623,False)
        cornice(m,w,d,y,wall)
        for s in EDGES:flank(m,s*w/2,0,d,2,y,wall,int(s<0))
        with m.at(rot=pi/2):gable(m,d,w,y+.021,.947,wall,SLAG,DEEP,.109)
        with m.at(-1.086,0,.572):
            m.box(0,y/2,0,2.024,y,1.429,wall,MASONRY,.66,False)
            gable(m,2.029,1.457,y+.017,1.234,wall,SLATE_BLUE,BOTTLE,.109)
            with m.at(z=.719):
                h._oriel(m,0,.144,.011,1.442,1.119,paint,True)
                for s in EDGES:
                    h._sash(m,s*.382,2.013,.021,.494,.878,s>0,LIME,1,1,1)
                    m.box(s*.955,1.404,.043,.096,2.71,.106,STONECAP,PLASTER)
                h._porthole(m,0,y+.453,.045,.186,False)
                m.box(0,1.395,.046,2.061,.077,.154,STONECAP,PLASTER)
                _bouquet(m,.067,1.492,.115,.886)
                h._pinnacle(m,0,y+1.26,.046,.431)
        with m.at(z=d/2):
            h._door(m,.539,.002,CHERRY,True)
            h._sash(m,1.543,.839,.018,.692,.739,True,LIME,1,1,1)
            shutters(m,1.543,.835,.099,.764,.717,paint)
            for u in (.529,1.483):
                h._sash(m,u,2.071,.013,.571,.757,u<1,STONECAP,1,1)
            trough(m,1.161,y-.027,.124,2.362)
            hopper(m,2.173,.153,.014,y-.026,-1)
            utility(m,.163,1.327,.022,size=.863)
        _hearth(m,.167,y,-.082,1.338,OXBLOOD,3,True)
        _hearth(m,2.114,y,-.247,1.15,OXBLOOD,2)
        dormer(m,1.496,y+.17,.921,.812,.804,True)
    _small_court(m,0,z,w,d,2,y,wall,paint)
    _wash(m,-.912,1.673,-1.789,1.839)
    # Sunken strips of kitchen herbs behind a low iron balustrade.
    m.box(1.697,.084,1.055,1.242,.156,.574,SILT,SOIL)
    m.box(1.697,.149,1.321,1.276,.131,.091,ASPHALT,STONE)
    rail(m,(1.079,.116,1.325),(2.336,.116,1.325),.379,FERRO,9)
    for j in range(4):
        crock(m,1.264+.281*j,.151,.951+.077*sin(j),.123)
    crock(m,-.143,.014,1.12)
    return m


def _balustrade(m,x,y,z,w,c):
    """Inset balcony with bulb-shaped turned balusters and brass end finials."""
    with m.at(x,y,z):
        m.box(0,0,.197,w+.144,.089,.431,STONECAP,STONE)
        m.box(0,.449,.392,w+.125,.042,.047,c,IRONWORK)
        m.box(0,.107,.392,w+.091,.038,.052,c,METAL)
        n=round(w/.139)
        for j in range(n+1):
            u=w*(j/n-.5)
            m.box(u,.272,.392,.025,.353,.029,c,IRONWORK)
            if j%2==0:
                m.cyl(u,.214,.393,.035,.089,tint(c,1.103),METAL,5,.022)
        for s in EDGES:
            m.box(s*w/2,.444,.202,.043,.054,.418,c,METAL)
            m.cyl(s*w/2,.439,.392,.041,.099,BRONZE,BRASSWORK,6,.019)


def landing():
    """Austere high-density galleries with a central covered stair and fire wall."""
    m=Parcel('house_4')
    c,paint='794632',DEEP
    w,d,y=4.628,2.286,4.047
    with m.at(z=-.439):
        m.box(0,y/2,0,w,y,d,c,MASONRY,.56,False)
        cornice(m,w,d,y,c,STONECAP)
        for s in EDGES:
            flank(m,s*w/2,0,d,3,y,c,1)
            with m.at(s*w/2,0,0,s*pi/2):
                m.box(0,y+.497,0,d+.241,1.127,.106,c,MASONRY)
                m.box(0,y+1.081,0,d+.349,.097,.168,STONECAP,STONE)
                vents(m,0,y+.489,.059,.677,.312)
        with m.at(z=d/2):
            for s in EDGES:
                for j in range(3):
                    for i in range(2):
                        x=s*(.971+i*.809)
                        if j==0:
                            with m.at(x,0,.097):
                                h._opening(m,.82,1.374,.246,.289,1.011,c,s*i<1,False,LIME,.047,7)
                        else:
                            h._sash(m,x,.757+1.239*j,.009,.534,.789,(i+s+j)%3==1,STONECAP,1,1,1)
                for u in (1.364,2.613):
                    _balustrade(m,s*1.391,u,.021,1.47,FERRO)
                    brackets(m,s*1.39,u,.036,1.231,3)
                hopper(m,s*2.193,.126,.021,y-.056,-s)
                if s>0:_bouquet(m,1.347,2.941,.409,.986)
                else:_bouquet(m,-1.286,1.691,.409,.711)
            trough(m,0,y-.049,.113,w+.171)
            # Recessed stair tower with stepped attic and paired slit windows.
            m.box(0,y*.539,.097,1.146,y*1.084,.261,'91593e',MASONRY)
            with m.at(z=.231):
                h._door(m,0,.009,paint)
                for j in range(2):
                    for s in EDGES:
                        h._sash(m,s*.202,1.929+j*1.19,.023,.237,.981,s>0,STONECAP,0,0)
                m.box(0,y+.134,.071,1.273,.118,.196,STONECAP,PLASTER)
                utility(m,0,1.379,.109,size=.776)
                h._porthole(m,0,y-.153,.051,.173,False)
            with m.at(0,y+.241,-.131):
                gable(m,1.197,.822,0,.639,'98573b',SLATE_BLUE,DEEP,.074)
            h._pinnacle(m,0,y+.882,.276,.503)
        # Shallow roof hidden behind the stepped fire walls.
        with m.at(rot=pi/2):gable(m,d,w-.034,y+.041,.897,c,SLAG_DARK,DEEP,.066,SLATES)
        for s in EDGES:
            _hearth(m,s*1.35,y,-.216,1.319,CHERRY,3,s>0)
            h._row_lights(m,s*1.387,(y+.224,1.016),(y+.687,.401),1.167,5)
        _court(m,w,d,y,3,c,paint,4)
    crock(m,.626,.012,1.081,.13)
    return m


def sunroom():
    """Rendered terraces below a leaded orangery and one long veranda."""
    m=Parcel('house_5')
    c,paint='ae9877','425c54'
    w,d,y=4.566,2.31,2.899
    with m.at(z=-.43):
        m.box(0,y/2,0,w,y,d,c,PLASTER,.54,False)
        cornice(m,w,d,y,c,PALE)
        for s in EDGES:flank(m,s*w/2,0,d,2,y,c,2)
        with m.at(z=d*.5):
            for s in EDGES:
                h._door(m,s*1.672,.011,paint if s<0 else MULBERRY)
                h._oriel(m,s*.691,.116,.019,1.072,1.139,paint,s>0)
                for u in (.581,1.667):
                    h._sash(m,u*s,2.09,.028,.611,.918,u<1,LIME,1,1,1)
                    shutters(m,u*s,2.09,.119,.949,.644,paint)
                hopper(m,s*2.192,.141,.024,y-.067,-s)
            _balustrade(m,0,1.454,.029,3.997,paint)
            brackets(m,0,1.454,.033,3.901,7,paint)
            for s in EDGES:_bouquet(m,s*.666,1.793,.426,.937)
            trough(m,0,y-.022,.143,w+.201)
            utility(m,-1.208,1.334,.022,size=.774)
        h._rect_hip(m,y+.037,y+.911,w+.198,d+.264,w-1.223,.702,SLATE_BLUE,SLATES,7)
        m.box(0,y+.903,0,w-1.147,.071,.821,LOW_GREEN,METAL)
        # Glazed conservatory on the recessed attic.
        with m.at(0,y+.696,0):
            m.box(0,.218,0,2.44,.404,1.027,paint,PAINTED)
            for a,w0,d0 in [(0,2.44,1.027),(pi,2.44,1.027),(pi*.5,1.027,2.44),(-pi*.5,1.027,2.44)]:
                with m.at(rot=a):
                    h._sash(m,0,.269,d0/2+.011,w0-.079,.311,a==0.,paint,round(w0/.293),0)
            with m.at(rot=pi/2):gable(m,1.052,2.476,.429,.447,paint,LOW_GREEN,paint,.058,ROOF)
            for s in EDGES:
                with m.at(rot=pi if s<0 else 0):
                    h._row_lights(m,0,(.491,.561),(.863,.052),2.314,9)
            roof_fence(m,0,.88,0,2.461)
        for s in EDGES:_hearth(m,s*1.981,y,-.427,1.192,OXBLOOD,2,s==1)
        _court(m,w,d,y,2,c,paint,5)
    return m


def _tea_window(m,x,s,paint,striped,curtain):
    """Enamelled tea cabinet, copper urn, crockery and a hinged display flap."""
    with m.at(x,0,0):
        h._sash(m,0,.917,.023,1.282,1.246,True,paint,3,0,2)
        m.box(0,.277,.113,1.426,.509,.276,paint,PAINTED)
        m.box(0,.516,.203,1.426,.068,.427,LARCH,TIMBER)
        for j in range(4):
            u=(j-1.5)*.339
            h._panel(m,u,.281,.265,.289,.324,DEEP,PAINTED)
            h._panel(m,u,.281,.269,.234,.264,tint(paint,1.18),PAINTED)
        for q in EDGES:
            m.box(.712*q,.842,.074,.09,1.65,.197,paint,PAINTED)
            m.box(.711*q,1.582,.107,.143,.127,.214,BRONZE,BRASSWORK)
        if curtain:
            sloped_panel(m,0,1.628,.071,1.511,.156,.584,striped)
        else:
            m.box(0,1.687,.133,1.566,.167,.209,paint,PAINTED)
            for j in EDGES:
                m.box(0,1.682+j*.057,.237,1.499,.019,.025,BRONZE,BRASSWORK)
        # Copper samovar and two smaller lacquer tins.
        with m.at(-.406*s,.546,.247):
            m.lathe(0,0,0,[(0,.086),(.052,.081),(.091,.047),(.161,.124),(.279,.118),
                           (.336,.073),(.359,.111),(.381,.014)],'94633a',BRASSWORK,10)
            for q in EDGES:
                m.beam((q*.081,.211,0),(q*.153,.237,0),.035,FERRO,METAL)
            h._profile(m,0,.161,.112,.021,.057,6,BRASS,BRASSWORK)
        for j in range(4):
            u=(.116+j*.118)*s
            m.cyl(u,.543,.236,.049,.139,CHERRY if j%2 else LIME,ENAMEL,7)
            m.cyl(u,.679,.236,.052,.039,BRONZE,BRASSWORK,7,.039)
        basket(m,.543*s,.006,.564,int(s>0))
        basket(m,.217*s,.006,.584,2)


def _grain_hall():
    """Open roof over a corn exchange. Daylight passes through the iron arcade."""
    m=Parcel('market_3')
    w,d=4.631,1.712
    z=-.677
    y=1.916
    with m.at(z=z):
        m.box(0,y/2,0,w,y,d,'a38767',PLASTER,.634,False)
        cornice(m,w,d,y,'8f6048')
        h._rect_hip(m,y+.032,y+.783,w+.312,d+.306,w-1.346,.244,SLATE_BLUE,SLATES,7)
        m.box(0,y+.768,0,w-1.263,.091,.331,LOW_GREEN,METAL)
        for s in EDGES:
            with m.at(w/2*s,0,0,s*pi/2):
                h._sash(m,0,.889,.011,1.157,1.086,True,DEEP,3,1,2)
                hopper(m,.748,.121,.017,y-.04,-1)
            with m.at(z=-d/2,rot=pi):
                h._sash(m,1.523*s,1.08,.017,1.092,.987,s>0,DEEP,2,1,2)
                crate(m,1.708*s,.014,.196,.498,.341,.471,.079*s)
        with m.at(z=-d/2,rot=pi):
            with m.at(y=.104,z=.017):h._sliding_door(m,1.137,1.278,UMBER)
            m.box(0,.054,.193,1.341,.114,.418,LIME,STONE)
        with m.at(z=d/2):
            for s in EDGES:
                h._sash(m,s*1.511,.919,.017,1.316,1.015,True,DEEP,3,1,2)
            h._door(m,0,.013,paint=BOTTLE)
            m.box(0,1.714,.513,w+.281,.114,1.148,FERRO,IRONWORK)
            # Clear-glass canopy with a fan-cut fascia and turned columns.
            for j in range(12):
                u=w*((j+.5)/12-.5)
                v=u-w/24
                m.face([(v,2.002,0),(v+w/12,2.002,0),(v+w/12,1.78,1.083),(v,1.78,1.083)],
                       '52646b',DARK_GLASS,Y)
                m.beam((v,2.019,0),(v,1.789,1.092),.034,DEEP,METAL)
            for j in range(4):
                x=w*(j/3-.5)
                m.lathe(x,0,1.,[(0,.099),(.261,.104),(.334,.067),(.371,.045),
                                 (1.428,.046),(1.506,.082),(1.591,.111),(1.681,.104)],BOTTLE,METAL,8)
                for py in (.26,1.482,1.609):m.cyl(x,py,1.,.093,.032,BRONZE,BRASSWORK,8)
                if j: m.beam((x,1.367,1.),(x-.287,1.682,1.),.041,LOW_GREEN,IRONWORK)
                if j!=3:m.beam((x,1.367,1.),(x+.287,1.682,1.),.041,LOW_GREEN,IRONWORK)
            m.box(0,1.762,1.081,w+.246,.109,.116,DEEP,METAL)
            for j in range(3):
                x=w*(j/3-.333)
                h._gaslight(m,x,1.66,.719,.726)
                if j==1:m.glow(x,1.409,.711,1.513,.591)
            grain(m,1.539,.013,.498,3)
            basket(m,1.073,.017,.798,2)
            handcart(m,-1.802,.018,.566,angle=-.012,size=.774)
        # A small louvred roof tower with an enamel clock and a wind arrow.
        with m.at(0,y+.666,0):
            m.box(0,.356,0,1.031,.804,.964,OCHRE,MASONRY)
            for a in (0,pi,pi*.5,-pi*.5):
                with m.at(rot=a):
                    if a==0:
                        with m.at(0,.386,.489,size=.303):h._dial(m)
                    else:vents(m,0,.399,.517,.619,.428,5)
            h._rect_hip(m,.757,1.424,1.229,1.168,.157,.16,BOTTLE,ROOF,4)
            h._pinnacle(m,0,1.395,0,.718)
            m.beam((-.244,1.746,0),(.255,1.746,0),.027,BRONZE,BRASSWORK)
    return m
