"""Generate the Northern Railway's instruments and painted ledger icons.

The atmospheric dial and its separate hand share a 512 px square centred at
(256, 256). The hand points north, so its clockwise rotation is 270 * S/80
minus 135 degrees. All final art is paths and simple SVG gradients: no fonts,
masks, filters, bitmaps or external files are needed by the importer.
"""
from math import atan2, ceil, cos, degrees, hypot, pi, radians, sin, tan
from pathlib import Path
from random import Random

OUTPUT = Path(__file__).resolve().parents[1] / 'art' / 'gauges'
ORIGIN = (256., 256.)
INCREMENTS = 80
LIMITS = (20, 36, 60, 80)


def number(v):
    if abs(v) < .0005:
        return '0'
    return f'{v:.3f}'.rstrip('0').rstrip('.')


def pair(p):
    return number(p[0]) + ',' + number(p[1])


def polar(radius, theta, centre=ORIGIN):
    a = radians(theta)
    return centre[0] + radius*cos(a), centre[1] + radius*sin(a)


def poly(points):
    return 'M' + ' '.join(pair(p) for p in points) + 'Z'


def sweep(radius, start, end, centre=ORIGIN, first='M'):
    """Use cubic arcs with at most a quadrant between successive endpoints."""
    count = max(1, ceil(abs(end-start)/90.))
    da = (end-start)/count
    handle = (4/3)*radius*tan(radians(da)/4)
    result = [first + pair(polar(radius, start, centre))]
    p = polar(radius, start, centre)
    for j in range(count):
        a = start+da*j
        b = start+da*(j+1)
        q = polar(radius, b, centre)
        u = polar(handle, a+90., p)
        v = polar(handle, b-90., q)
        result.append('C' + ' '.join(pair(w) for w in (u, v, q)))
        p = q
    return ''.join(result)


def band(r0, r1, start=0., end=360., centre=ORIGIN):
    return sweep(r1, start, end, centre) + sweep(r0, end, start, centre, 'L') + 'Z'


def radial_blade(a, r0, r1, w0, w1, centre=ORIGIN):
    return poly([polar(w, a+90., polar(r, a, centre))
                 for r,w in [(r0,w0/2),(r1,w1/2),(r1,-w1/2),(r0,-w0/2)]])


def tint(colour):
    return colour if colour.startswith('url(') else '#' + colour


class Plate:
    def __init__(self, name):
        self.name = name
        self.defs = []
        self.paths = []

    def save(self):
        dest = OUTPUT / (self.name + '.svg')
        doc = ['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">',
               '<defs>', *self.defs, '</defs>', *self.paths, '</svg>', '']
        contents='\n'.join(doc)
        if not dest.exists() or dest.read_text(encoding='utf-8')!=contents:
            dest.write_text(contents, encoding='utf-8')
        print(f'{dest.name:18} {len(self.paths):4} paths   {dest.stat().st_size:6} bytes')

    def path(self, d, colour, opacity=1.):
        alpha = f' fill-opacity="{number(opacity)}"' if opacity < 1 else ''
        self.paths.append(f'<path fill="{tint(colour)}"{alpha} d="{d}"/>')

    def disk(self, r, colour, centre=ORIGIN, opacity=1.):
        self.path(sweep(r,0.,360.,centre)+'Z', colour, opacity)

    def ring(self, radius, width, colour, opacity=1., start=0., end=360., centre=ORIGIN):
        self.path(band(radius-width/2,radius+width/2,start,end,centre), colour, opacity)

    def gradient(self, key, kind, space, stops):
        ident = self.name[0] + key
        entries = []
        for position,colour in stops:
            entries.append(f'<stop offset="{number(position)}" stop-color="#{colour}"/>')
        self.defs.append(f'<{kind}Gradient id="{ident}" gradientUnits="userSpaceOnUse" {space}>'
                         + ''.join(entries) + f'</{kind}Gradient>')
        return 'url(#' + ident + ')'

    def linear(self, key, p, q, stops):
        units = f'x1="{number(p[0])}" y1="{number(p[1])}" x2="{number(q[0])}" y2="{number(q[1])}"'
        return self.gradient(key, 'linear', units, stops)

    def radial(self, key, x, y, r, stops):
        units = f'cx="{number(x)}" cy="{number(y)}" r="{number(r)}"'
        return self.gradient(key, 'radial', units, stops)


def _turned_brass(p):
    # A brushed, turned surface reflects a pair of broad windows and the dark
    # workshop between. Small angular sectors interpolate the reflected lights
    # with gradients along chords instead of depending on conic-gradient support.
    stops = [(-180,'9f6538'),(-168,'674025'),(-155,'ba8150'),(-141,'efc489'),
             (-133,'fff0b7'),(-124,'f7d28a'),(-116,'c99459'),(-96,'d5a25e'),
             (-80,'956035'),(-72,'744625'),(-54,'bf894e'),(-44,'eabe7b'),
             (-36,'b7773d'),(-27,'845029'),(-10,'b77d43'),(7,'835127'),
             (26,'c58d4d'),(41,'f2c783'),(50,'ffe0a4'),(59,'c69050'),
             (67,'996037'),(85,'744627'),(99,'9b6335'),(119,'d5a264'),
             (138,'ac753e'),(150,'744527'),(165,'d48b47'),(180,'9f6538')]
    p.disk(236.7, '936434')
    for i,((a,c),(b,d)) in enumerate(zip(stops,stops[1:])):
        colour = p.linear('turn'+str(i),polar(220,a),polar(220,b),[(0,c),(1,d)])
        p.path(band(193.,236.7,a-.13,b+.13),colour)
    # Lathe tool lines and narrow steps on the bright part of the rim.
    for r,w,c,op in [
        (236.,1.6,'ffe8af',.91), (234.,1.6,'442514',.54),
        (232.2,.81,'fff2ba',.68), (229.4,1.35,'4c291b',.47),
        (227.7,.86,'ffffcb',.54), (225.9,.76,'60371f',.42),
        (221.9,.54,'4a2916',.22), (217.1,.84,'fff1c2',.22),
        (214.4,1.1,'5a2d10',.35), (211.7,2.5,'422510',.64),
        (209.9,.94,'ffe6a3',.8), (207.2,1.49,'492610',.54),
        (204.5,.7,'ffe3a7',.78), (202.,1.29,'432618',.72)]:
        p.ring(r,w,c,op)
    # Changing tool pressure and polish leave arcs of uneven length.
    rng=Random(753)
    scratches = {'ffe7b5':[], '3e2114':[], '468076':[]}
    for i in range(177):
        radius = rng.choice((232.7,229.7,225.9,215.3,211.2,207.7))+rng.uniform(-1.94,1.96)
        a=rng.uniform(0,360)
        w=rng.uniform(.13,.49)
        if i%5:
            d=band(radius-w,radius+w,a,a+rng.uniform(.4,6.8))
        else:
            d=poly([polar(radius-1.4,a), polar(radius+2.1,a+.77),polar(radius+.5,a+.76)])
        scratches[rng.choice(('ffe7b5','3e2114') if i%13 else ('468076',))].append(d)
    for col,paths in scratches.items():
        p.path(''.join(paths),col,.39 if col!='468076' else .66)


def _screw(p, name, centre, radius, angle, blue=False):
    x,y=centre
    r=radius
    dark='1b1713'
    outer=p.linear(name+'cup',(x-.68*r,y-.78*r),(x+.67*r,y+.99*r),
                   [(0,'442719'),(.39,'805327'),(.53,'3c2c22'),(.81,'f8cd80'),(1,'ac7140')])
    head=p.linear(name+'head',(x-r*.66,y-.87*r),(x+r*.81,y+.81*r),
                  [(0,'d6d3b7'),(.23,'757d76'),(.52,'38434a'),(.83,'4c5657'),(1,'151f25')]
                  if blue else
                  [(0,'fff1bb'),(.28,'e7bc76'),(.53,'956138'),(.86,'b08154'),(1,'4a3323')])
    p.disk(r*1.29,outer,centre)
    p.disk(r*1.116,dark,centre)
    p.disk(r,head,centre)
    p.ring(r*.926,r*.084,'fff2cb',.75,-163,-49,centre)
    p.ring(r*.895,r*.106,'13181c',.47,17,130,centre)
    def line(delta,w):
        mid=polar(delta,angle+90,centre)
        return radial_blade(angle,-r*.809,r*.81,w,w,mid)
    p.path(line(.095*r,.226*r),'ffedae',.78)
    p.path(line(-.03*r,.241*r),'1c1715')
    p.path(line(-.084*r,.067*r),'080f11')


def _case(p,drive=False):
    shade=p.linear('steel',(126,36),(391,478),
                   [(0,'75827b'),(.14,'3f504f'),(.33,'17282d'),(.66,'10191d'),(.85,'36423f'),(1,'111718')])
    chamfer=p.linear('lip',(53,27),(408,501),
                     [(0,'e6c886'),(.29,'786249'),(.53,'1c1e1d'),(.86,'b0834d'),(1,'523921')])
    bevel=p.linear('reveal',(127,79),(343,465),
                   [(0,'241e1b'),(.34,'6e4527'),(.63,'896239'),(.86,'e3b970'),(1,'f9df9f')])
    p.disk(251.,'050b0d',(256,259.8),.83)
    p.disk(250.5,'121a1c')
    p.disk(248.9,shade)
    p.ring(246.6,1.5,'bcc6aa',.51,-165,-57)
    p.disk(243.9,'0d1619')
    p.disk(241.6,chamfer)
    p.disk(239.4,'231d18')
    _turned_brass(p)
    p.ring(228.3,1.26,'ffefba',.94,-159,-95)
    p.ring(233.2,1.89,'ffdda1',.94,24,58)
    if drive:
        p.path(band(202.,236.5),'683923',.145)
    for i,(angle,slot) in enumerate([(-135,-22),(-45,41),(45,-63),(135,66)]):
        _screw(p,'s'+str(i),polar(221.,angle),10.18,slot,True)
    p.disk(205.,'2a1e13')
    p.disk(202.7,bevel)
    p.ring(200.,1.4,'ffd584',.66,22,149)
    p.disk(197.,'101b1c')


def _scale(p):
    # Eighty equal intervals. The coloured strip follows the actual simulation
    # thresholds, while the four cut lozenges are workshop calibration marks.
    def angle(v):
        return -225+270*v/INCREMENTS
    p.path(band(174.6,185.1,angle(0),angle(80)),'604832')
    for first,last,colour,edge in [
            (0,15,'386b60','7aa78e'),(15,35,'b17829','e0aa53'),(35,80,'8c3528','ca6550')]:
        a,b=angle(first),angle(last)
        p.path(band(175.9,184.1,a,b),colour)
        p.path(band(181.9,183.4,a,b),edge,.8)
    for r,w,c in [(171.6,1.65,'604930'),(134.6,1.31,'826d48'),(130.7,.73,'856e4e')]:
        p.ring(r,w,c,.96,angle(0),angle(80))
    fine=[]
    middles=[]
    large=[]
    for tick in range(INCREMENTS+1):
        a=angle(tick)
        if tick in LIMITS or tick%10==0:
            large.append(radial_blade(a,136,172.1,5.72,6.48))
        elif tick%5==0:
            middles.append(radial_blade(a,143.8,172,4.41,4.72))
        else:
            fine.append(radial_blade(a,154.8,171.9,2.93,3.22))
    p.path(''.join(fine),'473825')
    p.path(''.join(middles),'282722')
    p.path(''.join(large),'171f20')
    for tick in LIMITS:
        a=angle(tick)
        mid=polar(119.8,a)
        colour='773628' if tick>=36 else '213e3a'
        p.path(poly([polar(131.4,a),polar(6.9,a+90,mid),polar(106.8,a),polar(6.9,a-90,mid)]),colour)
        p.disk(2.69,'f3d897',mid)
    for tick in [15,35]:
        p.path(radial_blade(angle(tick),175.,185.4,3.81,3.81),'f8edc8')
    for tick in [0,80]:
        p.path(radial_blade(angle(tick),134.,186.2,5.9,6.36),'29261e')


def _sun_seal(p):
    # A miniature version of the eclipse mark pressed into the lower enamel.
    # There is no lettering to alias when the dial is used at 64 px.
    c=(256,379)
    ink='695335'
    p.ring(163,1.43,'92744b',.86,56,124)
    for s in [-1,1]:
        for i in range(3):
            x=256+s*(37.+i*2.2)
            d=379+i*7.
            other=256+s*(80.-11*i)
            p.path(poly([(x,d-1.7),(other,d-3.5+i*1.7),(other-s*8,d+1.76),(x,d+1.26)]),ink)
        p.path(poly([(256+s*33,377),(256+s*55,365),(256+s*54,369),(256+s*34,380)]),'97794e')
    for j in range(14):
        a=-193+j*15.8
        p.path(radial_blade(a,23.1,32.9 if j%3 else 37.6,2.48,1.18,c),ink)
    p.ring(19.2,3.61,ink,1.,-205,15,c)
    p.path('M240,378C243,359 267,358 272,377C261,385 248,386 240,378Z','a27a41')
    p.path('M225,391C248,387 268,376 290,365L282,375C266,384 253,390 222,395Z',ink)
    p.path('M238,398Q257,396 273,384L267,394Q253,400 238,398Z',ink)
    p.disk(2.32,ink,(256,404))


def atmospheric():
    p=Plate('atmospheric')
    _case(p)
    enamel=p.radial('enamel',268,268,211,
                   [(0,'f8ebce'),(.49,'f6e8ca'),(.74,'ead9b8'),(.855,'e5cfaa'),(.921,'c4ac83'),
                    (.973,'816949'),(1,'4f3f2f')])
    p.disk(193.8,enamel)
    p.ring(191.4,2.63,'745834',.41)
    p.ring(188.8,1.03,'ffefc7',.72,14,136)
    p.ring(98.,1.27,'997647',.44)
    p.ring(94.,.9,'957344',.31)
    # Faint concentric engine turning surrounds the spindle. It is subordinate
    # to the scale and vanishes into a warm half-tone at compact HUD sizes.
    for i in range(18):
        a=i*20+1.3
        p.path(sweep(88,a,a+16.9)+sweep(86.9,a+16.9,a,first='L')+'Z','b09360',.26)
    _scale(p)
    _sun_seal(p)
    for i,a in enumerate([48.35,131.65]):
        _screw(p,'stop'+str(i),polar(157.,a),6.64,32 if not i else -41,True)
    # Slight waviness in the reflected arc of glass, away from the index.
    p.path('M79,226C89,145 151,86 226,76C163,89 106,144 79,226Z','fffcef',.35)
    p.path('M340,422C385,395 416,354 429,311C420,358 389,401 340,422Z','fff6d5',.38)
    return p


def drive():
    p=Plate('drive')
    _case(p,True)
    enamel=p.radial('lacquer',208,154,304,
                   [(0,'33484a'),(.37,'203436'),(.68,'15272a'),(.89,'101b1e'),(1,'080f12')])
    bead=p.linear('bead',(113,95),(367,419),
                 [(0,'6f492c'),(.21,'906131'),(.49,'c18a4f'),(.66,'ebc381'),(.84,'9d6533'),(1,'f4cb83')])
    p.disk(192.8,'0c1416')
    p.disk(189.1,enamel)
    p.ring(186.8,2.52,'050d0e',.7)
    p.ring(182.6,1.7,'a88853',.65)
    p.ring(176.8,6.28,bead)
    p.ring(172.8,1.83,'060e11')
    p.ring(169.6,1.54,'b99c65',.45)
    p.ring(164.4,1.28,'0b1414',.88)
    # Broad meniscus near the edge; the central 300 px stay uninterrupted.
    p.path('M96,226C103,155 174,94 249,94C183,101 122,151 96,226Z','bdd2c7',.32)
    p.path('M132,159Q162,121 202,111Q165,126 132,159Z','ccdfc9',.4)
    p.path('M359,380C392,351 410,321 415,280C414,328 392,357 359,380Z','6b907c',.38)
    p.path('M169,394Q200,413 247,416Q198,418 169,394Z','ffe5ae',.19)
    return p


def needle():
    p=Plate('needle')
    p.disk(37.8,'402014',(257.8,260.4),.26)
    p.path('M258,83L273,233L273,280L263,316L253,316L245,278L245,232Z','452e19',.38)
    core=p.linear('ruby',(242,256),(270,256),
                  [(0,'521c16'),(.32,'a92e20'),(.47,'e05232'),(.54,'aa2c19'),(.76,'781d16'),(1,'471b17')])
    steel=p.linear('steel',(231,233),(281,280),
                   [(0,'677472'),(.25,'142124'),(.68,'0d1519'),(1,'53584f')])
    brass=p.linear('brass',(242,226),(278,282),
                   [(0,'ffecaf'),(.26,'d49951'),(.48,'efc781'),(.74,'794624'),(1,'c78b4b')])
    # Short pierced counterpoise behind a ridge-backed blued-steel needle.
    p.path('M240,263L272,263L263,301L269,311L256,339L243,311L249,301Z','172328')
    p.disk(15.4,'182226',(256,312))
    p.disk(10.3,brass,(256,312))
    p.disk(6.5,'171d1e',(256,312))
    p.path('M256,78L269.7,217L273,252L239,252L242.3,217Z','271918')
    p.path('M256,83L266.1,220L269,242L243,242L245.9,220Z',core)
    p.path('M256,91L255,221L248,233Z','ec6645')
    p.path('M256,118L263,231L257,224Z','741513')
    p.path('M256,88L249.1,188L247.9,204Z','ffd296',.81)
    p.disk(34.6,'121415')
    p.disk(32.6,steel)
    p.ring(30.2,1.37,'fff5bc',.61,-173,-41)
    p.disk(26.7,'482918')
    p.disk(24.8,brass)
    p.ring(21.,1.4,'6b4625')
    p.ring(19.,1.41,'ffdf91',.83,-5,138)
    _screw(p,'spindle',ORIGIN,13.65,-34,True)
    return p


# Small coloured engravings for the stock ledger. The model is orthographic:
# geometry and lighting are laid out at full size before the final reduction.
def _add(a,b):
    return a[0]+b[0],a[1]+b[1]


def _sub(a,b):
    return a[0]-b[0],a[1]-b[1]


def _mul(a,s):
    return a[0]*s,a[1]*s


def _mix(a,b,t):
    return _add(a,_mul(_sub(b,a),t))


def _normal(a,b):
    u,v=_sub(b,a)
    return _mul((-v,u),1./max(.0001,hypot(u,v)))


def _ink(p,a,b,*shades):
    stops=[(i/(len(shades)-1),c) if isinstance(c,str) else c for i,c in enumerate(shades)]
    return p.linear('w'+str(len(p.defs)),a,b,stops)


def _stroke(p,points,width,c,opacity=1.):
    offsets=[_mul(_normal(points[max(i-1,0)],points[min(i+1,len(points)-1)]),width*.5)
             for i in range(len(points))]
    p.path(poly([_add(u,v) for u,v in zip(points,offsets)]+
                list(reversed([_sub(u,v) for u,v in zip(points,offsets)]))),c,opacity)


def _ellipse(c,u,v,start=0.,end=360.,close=True):
    # A projected circle on the end of a pipe or the face of a wheel.
    def point(a):
        t=radians(a)
        return _add(c,_add(_mul(u,cos(t)),_mul(v,sin(t))))
    def tangent(a):
        return _sub(point(a+90.),c)
    count=max(1,ceil(abs(end-start)/90.))
    da=(end-start)/count
    h=(4/3)*tan(radians(da)/4)
    result=['M'+pair(point(start))]
    for i in range(count):
        a=start+i*da
        b=a+da
        result.append('C'+' '.join(pair(t) for t in [
            _add(point(a),_mul(tangent(a),h)),_sub(point(b),_mul(tangent(b),h)),point(b)]))
    return ''.join(result)+('Z' if close else '')


def _dot(p,x,y,r,steel=False):
    p.disk(1.24*r,'1e1a16',(x+.16*r,y+.29*r))
    p.disk(r,'797975' if steel else 'a87335',(x,y))
    p.disk(.703*r,'a1a9a2' if steel else 'd9ab65',(x-.121*r,y-.118*r))
    p.disk(.344*r,'fff2ce',(x-.386*r,y-.345*r))


def _hatch(p,seed,a,b,count,depth=1.):
    """Hairline engravings between the two curved edges of a metal or leaf strip."""
    rng=Random(seed)
    dark=[]
    bright=[]
    for i in range(count):
        ratio=(i+rng.uniform(.2,.8))/count
        pts=[_mix(u,v,ratio) for u,v in zip(a,b)]
        # De Casteljau split keeps the engraved taper inside curved outlines.
        def split(pts,t):
            j,k,l=(_mix(u,v,t) for u,v in zip(pts,pts[1:]))
            m,n=_mix(j,k,t),_mix(k,l,t)
            q=_mix(m,n,t)
            return [pts[0],j,m,q],[q,n,l,pts[-1]]
        start=rng.uniform(.014,.74)
        end=min(.992,start+rng.uniform(.17,.83))
        clip=split(split(pts,end)[0],start/end)[1]
        m,n=(_add(q,(0,depth*rng.uniform(.8,2.48))) for q in clip[1:3])
        (bright if i%3 else dark).append(
            'M'+pair(clip[0])+'C'+' '.join(map(pair,clip[1:]))+
            'C'+' '.join(map(pair,[n,m,clip[0]]))+'Z')
    p.path(''.join(dark),'392410',.45)
    p.path(''.join(bright),'fff1ca',.38)


def _grain_head(p,origin,tilt,size,cool=False):
    angle=radians(tilt)
    def f(x,y):
        return (origin[0]+size*(x*cos(angle)-y*sin(angle)),
                origin[1]+size*(x*sin(angle)+y*cos(angle)))
    def shape(start,*curves):
        return 'M'+pair(f(*start))+''.join('C'+' '.join(pair(f(x,y)) for x,y in row)
                                           for row in curves)+'Z'
    p.path(poly([f(-4,17),f(-9,-74),f(-3,-174),f(4,-179),f(10,-65),f(4,19)]),'6e461e')
    _stroke(p,[f(-.4,5),f(1,-181)],3.6*size,'fcd481')
    # The long tips and awns are part of the enclosing glumes, not outlines.
    for j in range(5):
        for side in (-1,1):
            y=-j*28-43+(8 if side>0 else 0)
            x=side*(39.-j*2.45)
            p.path(poly([f(x*.71,y+25),f(x+4*side,y-14),
                         f(x+side*(9.-j*.9),y-62+j*3),f(x-2*side,y-10)]),'dfb668')
    p.path(poly([f(-6,-146),f(1,-223),f(5,-148)]),'ebc778')
    # Alternating spikelets, individually burnished along their folded sides.
    for k in range(6,-1,-1):
        for side in (-1,1):
            bottom=-23.3*k+(4 if side<0 else -7)
            reach=1.-.066*max(0,k-2)-.141*max(0,k-4)
            def q(x,y):
                return side*x*reach,bottom+y*(.91+.09*reach)
            outer=shape(q(-1,3),[q(23,1),q(43,-22),q(38,-58)],
                        [q(24,-42),q(-9,-37),q(-1,3)])
            p.path(outer,'59381e')
            v=shape(q(1,-1),[q(19,-2),q(39,-23),q(36,-54)],
                    [q(23,-37),q(-4,-35),q(1,-1)])
            a,b=f(*q(0,-39)),f(*q(28,-9))
            cols=('9d7639','e9cc88','ad8039','66411f') if cool else (
                'b58443','ffdfa1','cc9548','855028')
            p.path(v,_ink(p,a,b,*cols))
            ridge=shape(q(2,-2),[q(18,-12),q(28,-27),q(34,-47)],
                        [q(24,-20),q(19,-10),q(2,-2)])
            p.path(ridge,'fff3ba',.86)
            p.path(shape(q(3,-6),[q(3,-25),q(18,-34),q(27,-38)],
                         [q(21,-34),q(9,-22),q(3,-6)]),'71431f',.74)
            p.path(shape(q(6,-5),[q(27,-11),q(30,-23),q(36,-43)],
                         [q(32,-19),q(22,-7),q(6,-5)]),'a75f25',.72)
    p.path(shape((0,-142),[(17,-156),(14,-181),(0,-204)],
                 [(-14,-184),(-19,-156),(0,-142)]),
           _ink(p,f(-11,-170),f(11,-170),'936026','f9d27c','c78430','6f3b19'))
    _stroke(p,[f(-2,-148),f(-1,-181),f(0,-200)],1.59*size,'ffecaa')


def grain():
    p=Plate('grain')
    rng=Random(9315)
    # Standing straw, then the flared cut ends below the binding.
    heads=[((136,283),-29.,.903),((348,255),22.,1.018),
           ((197,242),-14.,.976),((389,301),30.,.845),((263,249),4.7,1.036)]
    p.path('M136,302Q195,298 237,248Q324,278 391,302L326,347L360,433L312,457'
           'L251,442L221,460L154,436L201,341Z','583519')
    reeds=Random(233)
    for j in range(37):
        t=j/36
        a=(182.+150*t,342)
        b=(144.+226*t+reeds.uniform(-7,7),reeds.uniform(437,478))
        n=_normal(a,b)
        _stroke(p,[a,b],reeds.uniform(5.1,9.6),reeds.choice(('a57131','71461e','b38a49')))
        _stroke(p,[_add(a,_mul(n,2)),_add(b,_mul(n,2))],1.78,'e2be79',.76)
    for j in range(26):
        t=j/25
        x=189+t*134+rng.uniform(-5,5)
        bot=(133+t*245+rng.uniform(-14,15),rng.uniform(432,479))
        if j%3==1:bot=bot[0],bot[1]+7
        a=(x,rng.uniform(330,356))
        u=rng.uniform(4.1,7.1)
        n=_mul(_normal(a,bot),u)
        body=poly([_sub(a,n),_sub(bot,n),_add(bot,n),_add(a,n)])
        shade=_ink(p,_sub(a,n),_add(a,n),'6c3e19','a97029','d4a34a','f6cf7a','86511b')
        p.path(body,shade)
        _stroke(p,[_add(a,_mul(n,.65)),_add(bot,_mul(n,.66))],1.4,'ffe5a3',.81)
        _stroke(p,[_add(_mix(a,bot,.027),_mul(n,-.5)),_mix(a,bot,.85)],1.24,'764526',.68)
        if j%3!=0:
            c=_mix(a,bot,reeds.uniform(.58,.96))
            _stroke(p,[_sub(c,n),_add(c,n)],3.05,'784725',.78)
            _stroke(p,[_sub(_add(c,(0,-1.6)),n),_add(_add(c,(0,-1.6)),n)],2.58,'f4d596',.71)
        p.path(_ellipse(bot,n,(0,2.13)),'dcb068')
        p.path(_ellipse(bot,_mul(n,.55),(0,1.22)),'68431c')
    for j in range(22):
        a=(126.+j*12+rng.uniform(-6,6),rng.uniform(138,213))
        b=(199.+5.12*j,359.)
        n=_mul(_normal(a,b),4.91)
        p.path(poly([_sub(a,n),_sub(b,n),_add(b,n),_add(_mix(a,b,.22),n)]),
               _ink(p,_sub(a,n),_add(a,n),'815622','e0b159','a17329'))
    for i,(o,tilt,size) in enumerate(heads):
        direction=radians(tilt)
        b=(256+109*sin(direction),371)
        _stroke(p,[o,b],12,'80501d')
        _stroke(p,[_add(o,(-2,0)),_add(b,(-2,0))],4.73,'e7b563')
        _grain_head(p,o,tilt,size,i in (0,1))
    # Longer rolled leaves around the fan of ears.
    for upper,lower,edge,a,b,stops in [
        ([(227,354),(179,258),(67,279),(28,195)],[(140,339),(38,296)],
         'M220,350C158,324 70,283 33,211C73,276 152,313 220,350Z',
         (114,325),(156,266),('56441e','aa7a34','ddaa54','80672e')),
        ([(270,359),(309,264),(442,319),(481,198)],[(383,343),(480,320)],
         'M278,354C320,327 439,335 476,220C431,321 326,316 278,354Z',
         (356,287),(375,348),('65511d','dfb46b','a57830','60401a')),
        ([(275,359),(236,299),(204,315),(170,221)],[(205,345),(172,307)],
         'M255,348C199,308 206,311 173,239C202,321 217,330 255,348Z',
         (202,338),(245,278),('6c491d','c48b35','f0c466','94652a')),
        ([(264,344),(290,313),(331,297),(350,233)],[(303,336),(353,311)],
         'M272,341C307,319 335,292 348,248C339,305 294,330 272,341Z',
         (310,264),(339,323),('56431a','d7ab4f','97722f','816223'))]:
        path='M'+pair(upper[0])+'C'+' '.join(map(pair,upper[1:]))+'C'+(
            ' '.join(map(pair,[*reversed(lower),upper[0]])))+'Z'
        p.path(path,_ink(p,a,b,*stops))
        _hatch(p,upper[0][0],upper,[upper[0],*lower,upper[-1]],21)
        p.path(edge,'ffe5a3',.69)
    # Patinated linen under the twisted hemp. The cold green is shared with
    # the Northern Railway's enamel and separates the straw from the knot.
    p.path('M179,324Q249,339 330,317L332,382Q266,402 177,381Z','42301c')
    p.path('M181,319Q250,336 331,315L328,378Q260,393 178,376Z',
           _ink(p,(180,339),(330,342),'162d2a','447467','55806c','2a544c','18372e'))
    for row in [0,1,2]:
        y=332+13*row
        line=[(175+157*t/28,y+5*sin(pi*t/28)-t*.227) for t in range(29)]
        _stroke(p,line,15,'402b19',.89)
        _stroke(p,line,10.2,_ink(p,(178,y),(330,y),'936329','f1c984','ce9d5a','876032'))
        _stroke(p,[_add(a,(0,-3.1)) for a in line],1.94,'ffecad',.66)
        for k in range(2,27,2):
            _stroke(p,[_add(line[k],(-3,4)),_add(line[k],(2,-4))],2.12,'73441f')
            _stroke(p,[_add(line[k],(-1.4,4)),_add(line[k],(4,-4))],1.72,'f7d78b',.75)
    p.path('M249,354Q318,368 299,425Q287,416 280,418Q302,387 242,364Z',
           _ink(p,(263,401),(306,381),'4b331b','ecba6f','966533'))
    p.path('M252,352Q202,351 205,410L218,418Q208,382 256,362Z',
           _ink(p,(194,390),(230,390),'603b17','e8be73','a67533'))
    for q in [(205,407),(207,406),(211,408),(215,411),(284,415),(289,417),(294,417),(297,419)]:
        end=_add(q,(reeds.uniform(-3,3),reeds.uniform(9,18)))
        _stroke(p,[q,_add(_mix(q,end,.5),(reeds.uniform(-2.4,1.6),0)),end],
                1.69,reeds.choice(('e9bd73','714621','af8245')))
    for i in range(4):
        for a,b in [((218-i*3.4,367+10.4*i),(227-i*3.9,374+10.94*i)),
                    ((273+i*4.6,378+10.6*i),(282+i*5.1,371+11.7*i))]:
            _stroke(p,[a,b],1.7,'6d4525',.74)
            _stroke(p,[_add(a,(0,-2)),_add(b,(0,-2))],1.4,'f9d082',.89)
    for i in range(3):
        c=(242+10*i,350-i*1.8)
        p.path(_ellipse(c,(8,-3),(6,20)),_ink(p,_add(c,(-7,3)),_add(c,(8,-3)),
                                               '68441d','f2c47e','b38951','58381b'))
    return p


def _coal(p,rng,centre,radius,height):
    """Hard graphite planes, small cleats and a fresh break facing the sky."""
    skew=rng.uniform(-.238,.236)
    angle=rng.uniform(-.56,.49)
    r=cos(angle)
    s=sin(angle)
    def pt(u,v):
        x=radius*(u+v*skew)
        y=height*v
        return centre[0]+x*r-y*s,centre[1]+y*r+x*s
    rough=[(-.97,.061),(-.73,-.647),(-.241,-.969),(.48,-.847),(.947,-.347),
           (.936,.234),(.51,.813),(-.15,.976),(-.794,.659),
           (-.391,-.23),(.301,-.334),(.51,.183),(-.131,.425)]
    q=[pt(u+rng.uniform(-.147,.152),v+rng.uniform(-.15,.126)) for u,v in rough]
    p.path(poly(q[:9]),'080e13')
    sheen=rng.choice([('a1b2b9','7b8e99'),('91aab3','536877'),('c4ccca','798a9c'),
                      ('8c9a9e','b9bfb9'),('a7b3ce','697984')])
    planes=[([0,1,9,12,8],'4a5b69','121920'),
            ([1,2,9],sheen[0],'3f515e'),
            ([2,3,10,9],sheen[1],'24333d'),
            ([3,4,10],'3a454d','18212a'),
            ([4,5,11,10],'25313c','080f14'),
            ([5,6,11],'18232a','0b1017'),
            ([6,7,12,11],'171e27','060a0e'),
            ([7,8,12],'29313d','0d151b'),
            ([9,10,11,12],'364650','0b111a')]
    dark=[];bright=[]
    for idx,(indices,c0,c1) in enumerate(planes):
        vs=[q[i] for i in indices]
        low=min(vs,key=lambda a:a[1])
        high=max(vs,key=lambda a:a[1])
        p.path(poly(vs),_ink(p,low,high,c0,c1))
        if idx in (0,1,2,3,8):
            # Short mineral striations across the lit cleavage planes.
            for _ in range(int(6+.104*radius)):
                t=rng.uniform(.06,.82)
                a=_mix(vs[0],vs[-1],t)
                b=_mix(vs[1],vs[-2],t)
                begin=rng.uniform(.07,.7)
                u=_mix(a,b,begin)
                v=_mix(a,b,min(.958,begin+rng.uniform(.065,.37)))
                k=_mul(_normal(u,v),rng.uniform(.56,2.5))
                rng.choice((bright,dark,dark)).append(poly([u,v,_add(_mix(u,v,.73),k)]))
    p.path(''.join(bright),'ebf5f9',.49)
    p.path(''.join(dark),'0c1619',.61)
    # Each break throws a bright upper lip onto a dark stepped undercut.
    for a,b in [(q[1],q[9]),(q[2],q[10]),(q[9],q[12])]:
        cleat=[]
        for j in range(7):
            k=rng.uniform(-.061,.063)*height
            cleat.append(_add(_mix(a,b,.13+.130*j),(.92*k,k*.38)))
        _stroke(p,cleat,max(.87,radius*.036),'071016',.82)
        _stroke(p,[_add(pt,(-.6,-1.19)) for pt in cleat],max(.55,radius*.016),'e8eeee',.46)
    for i,j in [(0,1),(1,2),(2,3),(1,9),(9,10),(3,10),(10,11),(12,11),(12,8)]:
        t=rng.uniform(.16,.7)
        a,b=q[i],q[j]
        mid=_mix(a,b,t)
        n=_mul(_normal(a,b),rng.uniform(1.3,3.8))
        p.path(poly([a,mid,_mix(a,b,min(.966,t+.234)),_add(mid,n)]),
               rng.choice(('83939a','9eacb3','718391','526876')),rng.uniform(.43,.9))
    _stroke(p,q[1:4],2.37,'e2e9e6',.67)
    _stroke(p,q[9:11],1.44,'b9d1dc',.69)
    for i in range(5):
        a=_mix(q[9],q[10],rng.uniform(.071,.714))
        b=_mix(q[12],q[11],rng.uniform(.06,.52))
        k=rng.random()*.595
        mid=_mix(a,b,k)
        _stroke(p,[mid,_add(_mix(a,b,k+.075),(1.8,-.74)),_mix(a,b,k+.178)],1.07,
                rng.choice(('b8c8c9','071015')),rng.uniform(.36,.86))


def _truck_wheel(p,c,r):
    u=(.9*r,.173*r)
    v=(0.,.943*r)
    def wheel(scale,colour,dx=0,dy=0):
        p.path(_ellipse(_add(c,(dx,dy)),_mul(u,scale),_mul(v,scale)),colour)
    dark='0c161d'
    rim=_ink(p,_sub(c,u),_add(c,u),'35434b','cbbd9c','717366','374142','a6b2a8','2f3c43')
    wheel(1.02,dark,12,-5)
    wheel(1.,rim,7,-3)
    wheel(1.,'11191e')
    wheel(.97,rim)
    wheel(.82,'b7b5a1')
    wheel(.77,dark)
    p.path(_ellipse(c,_mul(u,.967),_mul(v,.967),43,176,False)+'L'+
           _ellipse(c,_mul(u,.918),_mul(v,.918),176,43,False)[1:]+'Z','f4dda8',.76)
    for i in range(8):
        t=i*pi/4
        pt=_add(c,_mul(_add(_mul(u,cos(t)),_mul(v,sin(t))),.813))
        _stroke(p,[c,pt],r*.137,'453f36')
        _stroke(p,[_add(c,(-1.5,-1.7)),_add(pt,(-1.5,-1.7))],r*.053,'a39a7e')
    wheel(.417,'202b2f')
    wheel(.345,rim)
    wheel(.26,'1b2023')
    _dot(p,*c,.196*r)


def _board(p,rng,a,b,c,d,light=True):
    ends=('945430','b88954','90603b','653c2b') if light else ('694229','88603d','5e4130','301e1b')
    # A full-width board slopes in perspective. Measure the light along the
    # normal so the top rebate shades the whole plank evenly.
    ortho=_normal(a,b)
    delta=_sub(d,a)
    foot=_add(a,_mul(ortho,sum(i*j for i,j in zip(ortho,delta))))
    p.path(poly([a,b,c,d]),_ink(p,a,foot,*ends))
    for i in range(23):
        y=rng.uniform(.083,.927)
        start=rng.uniform(.009,.704)
        n=rng.uniform(.052,.279)
        row=[]
        for j in range(6):
            t=start+n*j/5
            row.append(_mix(_mix(a,b,t),_mix(d,c,t),y+rng.uniform(-.047,.047)))
        _stroke(p,row,rng.uniform(.43,1.91),rng.choice(('341f14','ecbe88','211e18')),.58)
    _stroke(p,[a,b],2.7,'ca9160' if light else '977353',.68)
    _stroke(p,[c,d],3.4,'281e17')


def fuel():
    p=Plate('fuel')
    rng=Random(517)
    edge=_ink(p,(62,241),(412,398),'20262b','6e756b','383e40','171d20','535757')
    # Wheels behind the sprung sill. The scuttle carries a mound of angular
    # anthracite rather than a flat top, visible in the small HUD silhouette.
    _truck_wheel(p,(417,373),41)
    p.path('M54,342L404,312L459,331L453,356L318,419L62,377Z','12191d')
    _truck_wheel(p,(126,407),53)
    _truck_wheel(p,(267,434),54)
    p.path('M65,353L312,404L448,339L453,365L314,429L62,379Z',edge)
    _stroke(p,[(62,372),(314,423),(455,356)],4.1,'161f25')
    p.path('M26,211L187,149L484,198L325,285Z','191c1d')
    _stroke(p,[(27,215),(187,148),(482,198)],11,'6b6b5c')
    for x,y,w,h in [(135,159,70,58),(322,130,89,63),(236,101,86,72),(411,170,57,46),
                    (141,167,64,69),(305,148,82,69),(214,181,72,65),(388,190,57,48),
                    (88,209,51,41),(159,223,57,41),(252,225,58,44),(324,222,57,48),
                    (120,222,34,24),(365,216,28,22),(193,232,18,19),(293,251,23,17)]:
        _coal(p,rng,(x,y),w,h)
    # Three planes of weathered oak with forged edge straps.
    a,b,c=(28,218),(322,274),(482,198)
    d,e,f=(70,358),(312,405),(444,342)
    for start,end,bottom,corner,lit in [(a,b,d,e,True),(b,c,e,f,False)]:
        for j in range(3):
            t=j/3
            s=(j+1)/3
            _board(p,rng,_mix(start,bottom,t),_mix(end,corner,t),
                   _mix(end,corner,s),_mix(start,bottom,s),lit)
    for start,end,bottom,corner,ts in [(a,b,d,e,[.051,.232,.741,.963]),(b,c,e,f,[.063,.456,.94])]:
        for t in ts:
            u=_mix(start,end,t)
            v=_mix(bottom,corner,t)
            _stroke(p,[u,v],19.4,'31261b',.65)
            _stroke(p,[u,v],14.5,edge)
            _stroke(p,[_add(u,(-6,-1)),_add(v,(-6,-1))],2.26,'a39e84',.75)
            for r in [.144,.486,.863]:
                _dot(p,*_mix(u,v,r),3.4,True)
    for u,v,w in [(a,b,c),(d,e,f)]:
        _stroke(p,[u,v,w],19.7,'151819')
        _stroke(p,[_add(pt,(0,-2)) for pt in [u,v,w]],13.4,edge)
        _stroke(p,[_add(pt,(0,-7.4)) for pt in [u,v,w]],3.38,'a39e89')
        for j in range(4):
            _dot(p,*_mix(u,v,.073+.284*j),3.1)
            _dot(p,*_mix(v,w,.083+.267*j),2.72)
    # Two shoe plates and the recessed coupling boss.
    for i,(x,y) in enumerate([(128,365),(265,392)]):
        p.path(poly([(x-17,y-11),(x+17,y-5),(x+14,y+28),(x-14,y+23)]),
               _ink(p,(x-15,y),(x+14,y),'4c5350','818174','2b3133'))
        _dot(p,x,y+11,6.2)
    p.path('M137,277L211,291L208,336L145,324Z','332618')
    p.path('M141,280L207,293L205,331L147,320Z',
           _ink(p,(143,279),(201,331),'e0bd7f','ac7a44','62422a'))
    _dot(p,175,307,12.76,True)
    for x,y in [(150,289),(199,300),(151,315),(198,323)]:_dot(p,x,y,2.39)
    return p


def _stock(x,y,z):
    """Parallel projection shared by the masonry, cut spruce and pipe bundle."""
    return 199.+.866*x-.737*z,267.-y+.397*x+.388*z


def _unit_block(x,y,z,w,h,d):
    return tuple(_stock(x+i*w,y+j*h,z+k*d) for i,j,k in [
        (0,1,0),(1,1,0),(1,1,1),(0,1,1),(1,0,0),(1,0,1),(0,0,1)])


def _brick(p,rng,x,y,z,w,h,d):
    a,b,c,q,e,f,g=_unit_block(x,y,z,w,h,d)
    outside,inside=rng.choice([('bc6d4c','864630'),('b56144','7d3d28'),('c3684c','90432d'),
                               ('c57355','8e442f'),('b4634c','773b2e')])
    p.path(poly([a,b,c,q]),'b97855')
    for face,colours in [([q,c,f,g],('dc8962',outside,inside)),([b,c,f,e],('965136','80422f','572619'))]:
        u,v,j,k=face
        # Worn arrises keep the dark bed joint at the bottom of each course.
        p.path(poly([_mix(u,v,.02),_mix(v,u,.022),_mix(v,j,.098),
                     _mix(j,v,.07),_mix(j,k,.029),_mix(k,j,.018),_mix(k,u,.123),_mix(u,k,.074)]),
               _ink(p,u,k,*colours))
        _stroke(p,[_mix(u,v,.041),_mix(u,v,.947)],1.86,'e0a078',.76)
        _stroke(p,[_mix(k,u,.071),_mix(j,v,.071)],1.97,'502518',.71)
        veins={'edb085':[],'512716':[]}
        for _ in range(23):
            s=rng.uniform(.063,.932)
            t=rng.uniform(.085,.93)
            centre=_mix(_mix(u,v,s),_mix(k,j,s),t)
            angle=rng.uniform(-56,42)
            radius=rng.uniform(.47,1.76)
            fleck=poly([polar(radius*(1.64 if i==0 else 1.),angle+i*120,centre) for i in range(3)])
            veins[rng.choice(['edb085','512716'])].append(fleck)
        for colour,marks in veins.items():p.path(''.join(marks),colour,.43)
        i=rng.uniform(.38,.71)
        chip=_add(_mix(u,v,i+.04),(-1.6,3.4))
        p.path(poly([_mix(u,v,i),_mix(u,v,i+.098),chip]),'743924',.76)
        if int(x+z+y)%5==1:
            wear=Random(int(x*13+y*27+z*31))
            marks=[chip]
            for _ in range(wear.randint(3,5)):
                marks.append(_add(marks[-1],(wear.uniform(-4.2,5.4),wear.uniform(1.9,4.8))))
            _stroke(p,marks,1.34,'622a18',.74)


def _joist(p,rng,x,y,z,w,h,d):
    a,b,c,q,e,f,g=_unit_block(x,y,z,w,h,d)
    p.path(poly([a,b,c,q]),_ink(p,a,q,'83532e','d8a464','b07038','daaa6a'))
    _board(p,rng,q,c,f,g,True)
    p.path(poly([b,c,f,e]),_ink(p,b,e,'b9844d','9e6432','80502d'))
    _stroke(p,[a,b,c,q],2.35,'e7b674')
    _stroke(p,[g,f,e],3.2,'3c2b1e')
    _stroke(p,[c,f],2.96,'52301a')
    dark=[];light=[]
    for i in range(33):
        v=rng.uniform(.054,.957)
        s=rng.uniform(.009,.71)
        reach=rng.uniform(.132,.986-s)
        path=[]
        for j in range(7):
            t=s+reach*j/6
            point=_mix(_mix(a,b,t),_mix(q,c,t),v+sin(t*16.)*.024+rng.uniform(-.015,.016))
            path.append(point)
        (light if i%3==0 else dark).append(poly([*path,*[_add(u,(0,1.32)) for u in reversed(path)]]))
    p.path(''.join(dark),'5c351a',.49)
    p.path(''.join(light),'efc78d',.54)
    for i in range(7):
        t=.153+.113*i
        _stroke(p,[_mix(b,e,t),_mix(_mix(b,e,t),_mix(c,f,t-.08),.67),_mix(c,f,t+.019)],1.06,
                '633817' if i%2 else 'efbd79',.78)
    _stroke(p,[_mix(b,c,.36),_mix(e,f,.291),_mix(b,c,.24)],1.9,'56351b')


def _copper(p,rng,x,y,z,length,radius):
    a=_stock(x,y,z)
    b=_stock(x+length,y,z)
    u=_mul((-.737,.388),radius)
    v=(0.,radius)
    normal=_normal(a,b)
    # The ellipse shares the end-face projection with the timbers. Solve its
    # tangencies analytically so rolled bands meet both edges of the cylinder.
    phi=atan2(normal[1],normal[0]*(-.737)+normal[1]*.388)
    strip=_add(_mul(u,cos(phi)),_mul(v,sin(phi)))
    illumination=_mul(normal,normal[0]*strip[0]+normal[1]*strip[1])
    front=_ink(p,_sub(a,illumination),_add(a,illumination),
               '6b3321',(.061,'9e5431'),(.186,'d6894a'),(.241,'ffdd9f'),(.302,'efa861'),
               (.439,'a64e26'),(.561,'7e4126'),(.698,'512919'),(.781,'773721'),
               (.916,'ae5933'),'5f301e')
    p.path(_ellipse(a,u,v),front)
    p.path(poly([_sub(a,strip),_sub(b,strip),_add(b,strip),_add(a,strip)]),front)
    for i in range(36):
        t=rng.uniform(-.938,.931)
        begin=rng.uniform(.007,.862)
        delta=_mul(strip,t)
        start=_add(_mix(a,b,begin),delta)
        end=_add(_mix(a,b,min(.981,begin+rng.uniform(.089,.27))),delta)
        _stroke(p,[start,end],rng.uniform(.48,1.14),'ffdf9f' if i%2 else '6b3316',.44)
    for t in [.176,.805]:
        centre=_mix(a,b,t)
        next_pt=_mix(a,b,t+.0461)
        angle=degrees(phi)
        curve=_ellipse(centre,u,v,angle,angle+180.,False)
        back=_ellipse(next_pt,u,v,angle+180.,angle,False)
        collar=_ink(p,_sub(centre,illumination),_add(centre,illumination),
                    '3b3020','b99660','f3d599','8b794e','31453e','574632')
        p.path(curve+'L'+back[1:]+'Z',collar)
        p.path(curve+'L'+_ellipse(_add(centre,(1.9,.83)),u,v,angle+180.,angle,False)[1:]+'Z',
               '362519',.91)
        p.path(back+'L'+_ellipse(_add(next_pt,(-1.6,-.72)),u,v,angle,angle+180.,False)[1:]+'Z',
               'fbdd9e',.73)
    bevel=_ink(p,_sub(b,v),_add(b,v),'f3b977','e59955','934522','ffbf78','9a4a29')
    p.path(_ellipse(b,u,v),bevel)
    p.path(_ellipse(b,_mul(u,.861),_mul(v,.861)),'67351f')
    inner=_ink(p,_sub(b,v),_add(b,v),'220f0b','251810','140f0e','53301f','c17540')
    p.path(_ellipse(b,_mul(u,.777),_mul(v,.777)),inner)
    # Warm reflected strip on the cut edge inside the bore.
    p.path(_ellipse(b,_mul(u,.778),_mul(v,.778),28,145,False)+'L'+
           _ellipse(b,_mul(u,.726),_mul(v,.714),145,28,False)[1:]+'Z','f1ad6f',.68)
    p.path(_ellipse(b,_mul(u,.962),_mul(v,.962),201,316,False)+'L'+
           _ellipse(b,_mul(u,.907),_mul(v,.91),316,201,False)[1:]+'Z','ffe9b1',.91)


def materials():
    p=Plate('materials')
    rng=Random(912)
    a,b,c,d,e,f,g=_unit_block(0,0,0,309,115,216)
    p.path(poly([a,b,e,f,g,d]),'301e18')
    for j in range(3):
        h=j*38.1+1.3
        xcuts=[0,101,208,309] if j%2==0 else [0,56,157,261,309]
        zcuts=[0,72,144,216] if j%2==0 else [0,115,216]
        for z1,z2 in zip(zcuts[:-2],zcuts[1:-1]):
            _brick(p,rng,199,h,z1,109,36.7,z2-z1-2.1)
        for x1,x2 in zip(xcuts[:-1],xcuts[1:]):
            _brick(p,rng,x1,h,zcuts[-2],x2-x1-1.9,36.7,zcuts[-1]-zcuts[-2]-.91)
    for j in range(3):
        _joist(p,rng,-8+j*2,114,74*j-2,326,25.3,73)
    _joist(p,rng,-1,139.7,147,309,24.1,71)
    # Contact shadows run across the end grain and upper plank.
    _stroke(p,[_stock(.3,165,128),_stock(310,165,128)],15.6,'41291c',.48)
    _stroke(p,[_stock(1,165,126),_stock(309,165,126)],9.83,'2e221b',.58)
    _copper(p,rng,-6,174,34,323,35.7)
    _copper(p,rng,-7,174,108,325,35.7)
    _copper(p,rng,3,236,71,304,35.24)
    return p


def _lamp_rim(p,mid,y,r,h,depth,col,glint=True):
    left=mid-r
    right=mid+r
    top=_ellipse((mid,y),(r,0),(0,depth))
    bottom=_ellipse((mid,y+h),(r,0),(0,depth),0,180,False)
    p.path('M'+pair((left,y))+'L'+pair((right,y))+'L'+bottom[1:]+'Z',col)
    p.path(top,'38261c')
    if glint:
        p.path(_ellipse((mid,y),(r,0),(0,depth),0,180,False)+'L'+
               _ellipse((mid,y+2.6),(r,0),(0,depth),180,0,False)[1:]+'Z','fed696',.83)
        p.path(_ellipse((mid,y+h),(r,0),(0,depth),0,180,False)+'L'+
               _ellipse((mid,y+h-2.6),(r,0),(0,depth),180,0,False)[1:]+'Z','231b16',.92)


def morale():
    """A portable gas lamp with a verdigris ventilator and cut panes."""
    p=Plate('morale')
    def copper(a,b):
        return _ink(p,(a,0),(b,0),'392617',(.067,'99663a'),(.162,'f8d790'),
                    (.244,'c28b4c'),(.371,'dfb071'),(.47,'ad7437'),(.61,'72452a'),
                    (.73,'553321'),(.835,'996137'),(.931,'d09c55'),'422a19')
    def enamel(a,b):
        return _ink(p,(a,0),(b,0),'111f22','305550','59847a','294f47',
                    '193531','102323','34564b','14282b')
    # Pivoting handle and short chimney. The backdrop remains transparent
    # through the handle and around the trumpet base.
    loop='M155,120C149,-15 357,-22 357,117L341,117C341,1 165,5 171,120Z'
    p.path(loop,copper(155,357))
    p.path('M155,118C151,-14 355,-19 357,113C348,-14 160,-5 155,118Z','ffdfa3')
    p.path('M169,122C162,2 339,-2 341,117C331,9 175,9 174,121Z','2e251b')
    _hatch(p,86,[(155,120),(149,-15),(357,-22),(357,117)],
           [(171,120),(165,5),(341,1),(341,117)],8,.8)
    for s in (-1,1):
        x=256+94*s
        p.path(poly([(x-7,78),(x+7,78),(x+13,133),(x-14,133)]),copper(x-11,x+11))
        _dot(p,x,111,9.8)
    _lamp_rim(p,256,64,41,12,6,copper(215,297))
    p.path('M202,99L212,69Q256,80 300,69L310,99Z',enamel(202,310))
    for j in range(7):
        x=219+j*12.3
        y=80+3.81*sin(pi*j/6)
        p.path(_ellipse((x,y),(3.7,0),(0,8.01)),'0b1717')
        p.path(_ellipse((x+.8,y+1),(3.7,0),(0,8.01),-51,109,False)+'L'+
               _ellipse((x+1.9,y+1.6),(3.7,0),(0,8.01),109,-51,False)[1:]+'Z','fff0bc',.27)
    _lamp_rim(p,256,95,66,12,6.3,copper(190,322))
    p.path('M229,61Q237,48 256,48Q276,48 283,61L285,67Q256,74 227,67Z',copper(229,283))
    # Cowl and side lugs. Reflections roll across the pressed enamel.
    p.path('M62,184Q105,174 125,146C143,122 204,119 206,105'
           'Q256,118 306,105C312,119 369,122 387,146Q408,174 450,184'
           'Q418,221 256,225Q94,221 62,184Z',enamel(67,447))
    p.path('M91,178C129,168 133,142 170,133L228,113Q173,150 169,190Z','8eb4a0',.41)
    p.path('M327,131Q369,143 375,157Q350,150 298,141Z','86ad92',.19)
    p.path('M214,125Q149,162 140,184L161,189Q177,152 214,125Z','cadac3',.35)
    p.path('M206,106Q256,114 306,106Q322,118 342,122Q253,109 178,124Z','101d1d',.65)
    for j in range(9):
        x=(j-4)*.25
        a=(256+x*50,107-4*x*x)
        b=(256+x*168,194-13*x*x)
        c=(256+x*115,119-5*x*x)
        d=(256+x*98,165-6*x*x)
        def rib(offset):
            return 'M'+pair(a)+'C'+' '.join(map(pair,[c,d,b]))+'L'+pair(_add(b,(offset,0)))+(
               'C'+' '.join(map(pair,[_add(d,(offset,0)),_add(c,(offset,0)),_add(a,(offset*.6,0))])))+'Z'
        p.path(rib(7.2),'0a1f1b',.6)
        p.path(rib(4.8),'b58041' if j%2 else 'ce9b58',.91)
        p.path(rib(1.71),'ffde92',.84)
        if 1<=j<8:
            b2=_add(b,(18.6,0))
            mid=_add(d,(12.6,0))
            p.path('M'+pair(b)+'Q'+pair(d)+' '+pair(c)+'Q'+pair(mid)+' '+pair(b2)+'Z','9daea4',.118)
    # Amber optical cage. The transmission is strongest around the mantle,
    # with darker bevels where multiple thicknesses of glass meet.
    glow=p.radial('chimney',251,319,166,[(0,'fff4bd'),(.249,'ffdc88'),(.48,'edb154'),
                (.653,'ca7c2f'),(.822,'803d16'),(1.,'392318')])
    p.path('M87,185L425,185L376,389Q256,423 136,389Z','29221b')
    p.path('M98,189L414,189L370,385Q256,414 142,385Z',glow)
    p.path('M104,199L173,210L192,384L146,377Z',
           _ink(p,(115,308),(189,298),'7b3f1c','d38128','ffce6b','c87222','753c1e'))
    p.path('M338,211L409,199L366,377L319,384Z',
           _ink(p,(321,290),(395,300),'a45a20','e38b2c','d18128','81411a','432315'))
    p.path('M188,211Q257,219 324,211L307,389Q255,397 205,389Z',glow)
    p.path('M119,211L141,215L146,269L132,265Z','fff2b2',.46)
    p.path('M146,274L159,352L142,297L140,273Z','ffffde',.25)
    p.path('M342,244L376,216L360,278L339,288Z','ffeeab',.37)
    p.path('M384,227L392,218L361,352L358,344Z','ffe8a1',.44)
    p.path('M196,227L215,226L218,322L206,301Z','ffe7a2',.61)
    p.path('M211,225Q257,233 312,225Q251,253 211,225Z','ffefb1',.36)
    p.path('M190,219Q249,225 321,216L314,289L310,231Q267,245 204,230L208,305Z',
           'a05925',.31)
    p.path('M218,242L225,242L231,297L224,314Z','fff9bb',.47)
    p.path('M309,244L304,245L293,317L302,308Z','fff6cc',.31)
    p.path('M203,364Q253,375 311,365L310,386Q262,399 204,383Z','c56821',.49)
    for s in (-1,1):
        a=(256+s*154,195)
        b=(256+s*66,388)
        _stroke(p,[a,b],6.8,'72471e',.91)
        _stroke(p,[_add(a,(-1,0)),_add(b,(-1,0))],2.65,'ffd188',.86)
    fire=p.radial('fire',251,319,79,[(0,'ffffff'),(.38,'fffde0'),(.61,'ffef9c'),(1,'ff9618')])
    p.path('M243,354C202,337 213,297 241,279Q264,264 247,235'
           'C305,282 269,288 288,305C303,332 275,352 268,354Z',fire)
    p.path('M249,353Q215,337 242,304Q264,290 264,268C270,304 295,338 259,355Z','fffef3')
    p.path('M226,346Q207,323 227,304Q220,322 231,342Z','fff7a9',.87)
    p.path('M275,342Q285,331 281,311Q298,322 275,342Z','ffe099',.66)
    # Perforated wick carrier and the reflected mantle inside the lower glass.
    p.path('M214,390L221,367L237,349H275L291,367L303,390Z',copper(212,300))
    _lamp_rim(p,256,350,25,10,2.9,copper(231,281))
    for j in range(7):
        x=229+9*j
        p.disk(3.14,'3c2b20',(x,376))
    # Forged uprights, a black inner rebate and screw collars.
    for side in [-1,1]:
        for i,(t,b,w) in enumerate([(168,117,15.8),(78,58,17.7)]):
            a=(256+t*side,193)
            e=(256+b*side,391)
            n=_mul(_normal(a,e),w*.5)
            _stroke(p,[a,e],w+6.76,'37251a')
            _stroke(p,[a,e],w,_ink(p,_add(a,n),_sub(a,n),
                '6e4b27','ffe0a2','b8793b','654125','281d1a'))
            for q in [.08,.911]:
                x,y=_mix(a,e,q)
                p.path(poly([(x-14,y-8),(x+14,y-8),(x+13,y+7),(x-12,y+7)]),copper(x-13,x+13))
                _dot(p,x,y,4.3)
    # Broad eaves sit in front of the glass. The middle of the cowl remains
    # enamel, the lower lip is unpainted rolled brass.
    roof=copper(61,451)
    p.path('M61,173Q256,210 451,173L450,193Q256,233 62,193Z',roof)
    p.path('M62,174Q256,211 450,174Q259,220 62,178Z','ffe2a4',.89)
    p.path('M69,190Q256,228 442,190L441,198Q261,235 69,198Z','241a15',.84)
    _hatch(p,65,[(73,177),(185,198),(330,198),(440,177)],
           [(73,190),(191,212),(330,212),(440,190)],11,.64)
    for s in [-1,1]:
        x=256+173*s
        _dot(p,x,186,7.1,True)
    # Foot reservoir and knurled regulator. The copper roll on either side of
    # the black enamel also remains visible when reduced to 40 pixels.
    foot=copper(103,409)
    p.path('M122,374Q256,405 390,374L388,398Q256,428 123,398Z',foot)
    p.path('M124,375Q257,403 388,375Q261,412 124,379Z','ffe1a2',.91)
    p.path('M137,400Q257,424 375,400Q342,419 374,445Q419,458 385,474'
           'Q257,505 127,474Q94,458 137,445Q171,419 137,400Z',enamel(125,387))
    p.path('M139,400Q257,424 373,400L364,410Q254,434 149,410Z','0a1614',.68)
    p.path('M144,423Q254,446 367,423L366,432Q254,458 145,431Z',foot)
    p.path('M144,423Q255,445 367,423Q260,452 144,425Z','ffe4a4',.83)
    p.path('M124,449Q256,478 388,449L397,463Q261,501 116,463Z',foot)
    p.path('M122,449Q257,475 389,449Q255,488 122,453Z','fcdb98',.83)
    p.path('M125,469Q259,498 385,469L382,479Q256,510 129,479Z','291d16')
    _hatch(p,89,[(129,452),(211,470),(303,470),(384,452)],
           [(119,463),(203,486),(312,486),(394,463)],14,.7)
    for side in [-1,1]:
        for i in range(7):
            x=256+side*(43+6.8*i)
            y=416-.000835*(x-256)**2
            _stroke(p,[(x,y),(x+1,y+8)],1.29,'f4da9b',.48)
    _screw(p,'tap',(256,432),17.11,-13)
    for s in [-1,1]:
        _dot(p,256+s*91,423,6.6)
    return p


if __name__ == '__main__':
    OUTPUT.mkdir(parents=True,exist_ok=True)
    for draw in [atmospheric,needle,drive,grain,fuel,materials,morale]:
        draw().save()
