"""Original instruments and stationery for Tianmu. Run with Python 3.

Only path geometry, solid colours and opacity are exported. Positions of fine
engraving strokes are fixed at build time, including the hand-cut north glyph.
All angles on the instrument are bearings clockwise from north, in degrees.
"""
from math import cos, sin, radians, tau
from pathlib import Path
from random import Random
import re

ART = Path(__file__).resolve().parents[1] / "art" / "insignia"
TOKEN = re.compile(r"[MCLQZ]|-?(?:\d+(?:\.\d*)?|\.\d+)")


def num(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def mix(a, b, t):
    t = min(1, max(0, t))
    return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}"
                         for i in (1, 3, 5))


def at(r, d):
    return r*sin(radians(d)), -r*cos(radians(d))


def arc(r, a, b, step=5):
    n = int(abs(b-a)/step)+1
    return [at(r, a+(b-a)*i/n) for i in range(n+1)]


class Plate:
    """A drawing frame. Bake all affine transforms for the in-game rasterizer."""
    def __init__(self, size, origin=None, basis=(1,0,0,1), lines=None):
        self.size = size
        self.o = origin if origin is not None else (size/2, size/2)
        self.basis = basis
        self.lines = [] if lines is None else lines

    def xy(self, x, y):
        a, b, c, d = self.basis
        return self.o[0]+a*x+c*y, self.o[1]+b*x+d*y

    def frame(self, x=0, y=0, angle=0, sx=1, sy=1):
        a, b, c, d = self.basis
        i, j = cos(radians(angle)), sin(radians(angle))
        basis = ((a*i+c*j)*sx, (b*i+d*j)*sx, (c*i-a*j)*sy, (d*i-b*j)*sy)
        return Plate(self.size, self.xy(x,y), basis, self.lines)

    def offset(self, dx, dy):
        """Translate in page directions, independent of local ornament rotation."""
        return Plate(self.size, (self.o[0]+dx, self.o[1]+dy), self.basis, self.lines)

    def _pair(self, x, y):
        u, v = self.xy(x,y)
        return num(u)+","+num(v)

    def _ink(self, curve, fill, pen, width, opacity):
        flags = [f'd="{curve}"', 'fill="'+(fill or "none")+'"']
        if pen:
            flags += [f'stroke="{pen}"', f'stroke-width="{num(width)}"',
                      'stroke-linecap="round"', 'stroke-linejoin="round"']
        if opacity < 1:
            flags.append(f'opacity="{opacity:.3f}"')
        self.lines.append("<path " + " ".join(flags) + "/>")

    def draw(self, d, fill=None, pen=None, width=1, opacity=1):
        # Local paths use absolute pairs only.
        tokens = iter(TOKEN.findall(d))
        curve = ""
        for token in tokens:
            if token in "MCLQZ":
                curve += token
            else:
                curve += ("" if curve[-1].isalpha() else " ") + self._pair(float(token),float(next(tokens)))
        self._ink(curve, fill, pen, width, opacity)

    def poly(self, pts, fill, pen=None, width=1, opacity=1):
        curve = "M"+" ".join(self._pair(x,y) for x,y in pts)+"Z"
        self._ink(curve, fill, pen, width, opacity)

    def line(self, pts, pen, width=1, opacity=1):
        self._ink("M"+" ".join(self._pair(x,y) for x,y in pts), None, pen, width, opacity)

    def ellipse(self, x, y, rx, ry, fill, pen=None, width=1, opacity=1):
        u, v = .55228475*rx, .55228475*ry
        nodes = [(x+rx,y),(x+rx,y+v),(x+u,y+ry),(x,y+ry),(x-u,y+ry),(x-rx,y+v),
                 (x-rx,y),(x-rx,y-v),(x-u,y-ry),(x,y-ry),(x+u,y-ry),(x+rx,y-v),(x+rx,y)]
        self._ink("M"+self._pair(*nodes[0])+"C"+" ".join(self._pair(*p) for p in nodes[1:])+"Z",
                  fill, pen, width, opacity)

    def disk(self, r, fill, pen=None, width=1, opacity=1):
        self.ellipse(0,0,r,r,fill,pen,width,opacity)

    def save(self, name):
        ART.mkdir(exist_ok=True, parents=True)
        size = self.size
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" '
                f'height="{size}" viewBox="0 0 {size} {size}">')
        (ART/(name+".svg")).write_text("\n".join([head, *self.lines, "</svg>", ""]), encoding="utf-8")


# Blackened copper, ormolu, polished ivory and blue enamel.
BLACK, INK = "#0d1417", "#16252a"
BROWN, COPPER, GOLD, GILT = "#633b22", "#ac7136", "#db9f4f", "#f2c883"
IVORY, WHITE = "#f9e4b4", "#fff5cf"


def compass():
    p = Plate(440)
    # Open dial, with a dark veil to keep the rose legible on snow.
    p.disk(161, INK, opacity=.42)
    p.disk(164, None, BLACK, 35)
    for radius, colour, width in [(178,GOLD,3.5),(173,COPPER,2),(162,INK,17),
                                  (151,GILT,4),(143,BLACK,4),(143,GOLD,1.7),
                                  (98,BLACK,6),(98,GILT,2),(91,GOLD,1.5)]:
        p.disk(radius, None, colour, width)
    p.line(arc(178,-97,33), IVORY, 3.5)
    p.line(arc(151,96,220), IVORY, 3)
    for a in (25,118,207,297):
        p.line(arc(173,a-7,a+6),GILT,2.3)
        p.line(arc(151,a-3,a+3),WHITE,3.4)
    for i in range(120):
        radial = p.frame(angle=i*3)
        if i % 5 == 0:
            radial.poly([(-3.4,-171),(3.4,-171),(0,-151)],IVORY)
        elif i % 2 == 0:
            radial.line([(0,-170),(0,-159)],GILT,2.8)
        else:
            radial.line([(0,-170),(0,-163)],GOLD,2)
    # Dot and lozenge ornaments at the four intercardinal bearings.
    for i in (45,135,225,315):
        u = p.frame(angle=i)
        u.draw("M0 -197 Q4 -182 17 -176 L7 -168 L0 -157 L-7 -168 L-17 -176 Q-4 -182 0 -197Z",
               GOLD, BLACK, 5)
        u.poly([(0,-193),(0,-162),(-11,-176)],IVORY)
        u.poly([(0,-184),(6,-176),(0,-168),(-6,-176)],INK)
        for sign in [-1,1]:
            f = u.frame(sx=sign)
            f.draw("M12 -177 C19 -191 32 -181 48 -173 Q34 -177 21 -174Z",GOLD,BLACK,3)
            f.ellipse(22,-180,4,3,IVORY)
    # Scrolls cut through the innermost hoop. The track behind is open.
    for k in range(8):
        s = p.frame(angle=k*45+22.5)
        s.line([(0,-137),(0,-80)],BLACK,4)
        s.line([(0,-137),(0,-80)],GILT,1.9)
        s.ellipse(0,-132,3.8,3.8,IVORY,BLACK,2)
        s.poly([(0,-122),(6,-110),(0,-102),(-6,-110)],GILT,BLACK,2.7)
        for sign in [-1,1]:
            t = s.frame(sx=sign)
            t.draw("M1 -79 C0 -96 12 -107 22 -101 C36 -92 13 -78 13 -93 "
                   "C8 -91 7 -84 1 -79Z",GOLD,BLACK,2.8)
            t.draw("M2 -83 C12 -108 31 -99 22 -92 Q15 -87 17 -95 Q13 -96 10 -95Z",IVORY)
        s.draw("M0 -99 Q4 -89 9 -85 Q0 -68 0 -53 Q0 -68 -9 -85 Q-4 -89 0 -99Z",GOLD,BLACK,3.5)
        s.draw("M0 -96 L0 -64 Q-1 -75 -6 -85Z",WHITE)
    # A common gold foot and deep channels separate the eight blades.
    p.disk(60, BLACK, GILT, 4)
    for k in (1,3,5,7):
        u = p.frame(angle=k*45)
        u.draw("M0 -150 Q7 -119 29 -39 L0 -5 L-29 -39 Q-7 -119 0 -150Z",COPPER,BLACK,6)
        u.draw("M0 -143 L0 -9 L-26 -40 Q-13 -88 0 -143Z",GILT)
        u.draw("M0 -137 L0 -28 L-14 -54Z",IVORY)
        u.draw("M0 -142 L5 -77 L22 -43 L6 -52Z",GOLD)
        u.poly([(-12,-91),(-7,-107),(0,-114),(0,-89),(-17,-75)],WHITE,opacity=.74)
        u.poly([(2,-128),(6,-119),(12,-95),(2,-86)],GILT,opacity=.80)
        u.line([(0,-143),(0,-24)],BLACK,2.4)
        for j in range(8):
            v = -84+j*5.7
            u.line([(3,v+7),(11+j*1.4,v-2)],BROWN,1.6)
    for k in range(4):
        n = p.frame(angle=k*90)
        r = 147 if k == 0 else 211
        n.poly([(0,-r),(34,-37),(0,-5),(-34,-37)],GOLD,BLACK,7.5)
        n.poly([(0,-r+3),(0,-7),(-31,-38)],IVORY)
        n.poly([(0,-r+4),(3,-45),(28,-38)],COPPER)
        n.poly([(0,-r+2),(-13,-49),(-29,-39)],WHITE)
        n.poly([(0,-r+2),(19,-60),(30,-39)],GOLD)
        if k:
            n.poly([(-10,-148),(0,-167),(0,-143),(-14,-128)],WHITE)
            n.poly([(0,-167),(10,-147),(13,-132),(0,-141)],GILT,opacity=.8)
            n.poly([(-26,-65),(-1,-95),(-1,-42),(-27,-43)],GOLD,opacity=.24)
            n.poly([(-29,-40),(-15,-69),(-1,-77),(-8,-54)],COPPER,opacity=.14)
            for j in range(8):
                y = -85+j*5.1
                n.line([(-2,y+7),(-11-j*1.9,y)],BROWN,1.1,.58)
        n.line([(0,-r+5),(0,-22)],BLACK,3.4)
        for j in range(9):
            t = -97+j*6.3
            n.line([(3,t+11),(14+j*1.65,t)],BROWN,1.65,.85)
        n.poly([(-27,-39),(0,-55),(27,-39),(0,-25)],GILT,BLACK,3.8)
        n.poly([(-25,-39),(0,-52),(0,-39)],WHITE)
        n.poly([(25,-39),(0,-27),(0,-39)],COPPER)
        if k:
            n.poly([(0,-133),(7.3,-109),(0,-93),(-7.3,-109)],BLACK)
            n.poly([(0,-126),(4,-110),(0,-102),(-4,-110)],IVORY)
    # Fleur-de-lis on the north blade, supporting the letter cartouche.
    for sign in (-1,1):
        s = p.frame(sx=sign)
        s.draw("M3 -89 C5 -135 43 -136 42 -113 C42 -99 25 -99 22 -105 "
               "C34 -114 18 -121 12 -87 Q20 -79 32 -83 Q23 -60 5 -76Z",GOLD,BLACK,4.2)
        s.draw("M7 -101 C13 -130 45 -131 37 -110 C39 -123 16 -123 7 -101Z",IVORY)
        s.draw("M9 -82 Q14 -78 24 -78 Q9 -70 9 -82Z",IVORY)
    p.draw("M0 -154 C3 -146 16 -136 13 -121 L4 -89 L10 -76 L0 -63 L-10 -76 L-4 -89 "
           "L-13 -121 C-16 -136 -3 -146 0 -154Z",COPPER,BLACK,4.5)
    p.draw("M0 -150 L0 -68 L-7 -77 L-3 -88 L-10 -121 Q-12 -132 0 -150Z",WHITE)
    p.draw("M-16 -93 Q0 -97 16 -93 L16 -84 Q0 -87 -16 -84Z",GILT,BLACK,3)
    shield = ("M-35 -157 L-39 -190 Q-24 -192 -16 -202 Q0 -202 0 -212 Q0 -202 16 -202 "
              "Q24 -192 39 -190 L35 -157 Q8 -156 0 -144 Q-8 -156 -35 -157Z")
    p.draw(shield,INK,BLACK,9)
    p.draw(shield,None,GILT,3.5)
    p.draw("M-22 -193 L-8 -193 L13 -170 L13 -185 Q13 -190 6 -190 L6 -193 "
           "L24 -193 L24 -190 Q18 -190 18 -185 L18 -157 L14 -157 L-12 -185 L-12 -166 "
           "Q-12 -161 -5 -161 L-5 -158 L-23 -158 L-23 -161 Q-17 -161 -17 -166 "
           "L-17 -186 Q-18 -190 -22 -190Z",WHITE)
    # Hand-burnished cap with a recessed blue stone.
    for radius, colour, x, y in [(38,BLACK,0,0),(33,GOLD,0,0),(32,WHITE,-.6,-1),
                                   (30,COPPER,.5,1),(27,BLACK,0,0),(22,GOLD,0,0),
                                   (18,BROWN,0,1),(15,INK,0,0),(11,"#417375",-1,-2),
                                   (7,"#31585d",1,1),(4.5,WHITE,-4,-5)]:
        p.ellipse(x,y,radius,radius,colour)
    for a in range(0,360,15):
        p.ellipse(*at(24.6,a),1.15,1.15,GILT)
    p.line(arc(19,-90,22),WHITE,2.8)
    p.line(arc(13,96,191),"#78a596",2)
    p.ellipse(2,-8,1.8,1.8,WHITE)
    p.save("compass")


# Heated sealing wax has a broad uneven lip around a perfectly round die.
# A periodic cubic interpolant defines the outside of that lip. Its shoulders
# gradually lose the pooled shape and meet the circular impression.
POUR = (167,171,174,169,164,180,182,179,171,170,178,185,
        173,166,174,181,182,173,166,175,181,169,169,178)


def wax_radius(angle):
    s = (angle % 360)*len(POUR)/360
    i = int(s)
    t = s-i
    a,b,c,d = (POUR[j%len(POUR)] for j in range(i-1,i+3))
    return (b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a))) +
            .92*sin(radians(angle*20)) + .65*sin(radians(angle*31+17)))


def wax_edge(k=0, start=0, end=360, margin=0, step=3):
    n = int(abs(end-start)/step)+1
    for i in range(n+1):
        bearing = start + (end-start)*i/n
        yield at(wax_radius(bearing)*(1-k)+142*k+margin,bearing)


def wax_lip(p, rng):
    # Contact shadow; the broad translucent skirt has no hard filter bounds.
    for i in range(11,-1,-1):
        q = p.frame(3.5+i*.08, 6+i*.29)
        q.poly(wax_edge(margin=i*.86-1,step=4),"#23140a",opacity=.020+.13*(1-i/11)**2)
    for i, col in enumerate(("#260a0c","#3a0c11","#470e13","#530e12")):
        p.frame((4-i)*.54,(4-i)*1.25).poly(wax_edge(),col)
    # Broad steps of the rim. Illumination is from the upper left.
    ramp = [(0,"#420c11"), (.07,"#6b1116"), (.19,"#921d22"),
            (.34,"#ac2c27"),(.50,"#ae2d29"),(.63,"#9c2023"),
            (.77,"#86181d"),(.94,"#700f15"),(1.02,"#460a10")]
    for (x, a), (y, b) in zip(ramp,ramp[1:]):
        for j in range(3):
            p.poly(wax_edge(x+(y-x)*j/3),mix(a,b,j/3))
    # Dark turning faces at debris folds and in the lee of the die.
    for a,b,lo,hi,col,op in [
            (49,213,.00,.63,"#300714",.26), (94,179,.01,.27,"#3d0d13",.26),
            (117,195,.10,.52,"#360a12",.20),(349,416,.03,.49,"#380c1a",.14),
            (169,297,.55,.95,"#500a16",.27),(269,390,.50,.98,"#44050c",.29),
            (42,153,.47,.93,"#ff6950",.16),(258,336,.00,.29,"#ff6253",.33),
            (299,377,.13,.44,"#ff6f4a",.17),(182,238,.02,.44,"#f56046",.16)]:
        pts = []
        for bearing in range(a,b+1,3):
            k = lo + .18*(1-sin((bearing-a)/(b-a)*tau*.5))
            pts.append(at(wax_radius(bearing)*(1-k)+142*k,bearing))
        for bearing in range(a,b+1,3)[::-1]:
            k = hi - (hi-lo-.18)*(1-sin((bearing-a)/(b-a)*tau*.5))
            pts.append(at(wax_radius(bearing)*(1-k)+142*k,bearing))
        p.poly(pts,col,opacity=op)
    for start,end,k,width,opacity in [
            (-111,-91,.13,3,.41),(-91,-73,.22,5,.62),(-72,-67,.22,2.5,.47),
            (-60,-29,.19,5,.58),(-48,-31,.23,2.5,.87),(-27,-20,.26,2,.6),
            (-16,3,.17,4.5,.51),(6,24,.21,2.6,.56),(45,60,.27,2.8,.34),
            (63,77,.59,2.8,.31),(82,97,.78,3.8,.62),(107,116,.8,3.2,.55),
            (121,127,.9,1.7,.72),(139,157,.79,3.1,.48),(150,154,.72,2,.55),
            (163,185,.65,3,.42),(220,234,.19,2.3,.36),(240,244,.14,3.2,.48)]:
        pts = list(wax_edge(k,start,end,step=2))
        p.line(pts,"#ff795b",width*2.5,opacity*.35)
        p.line(pts,"#ffaf81",width,opacity*.73)
    # Little inward wrinkles in the varnish, individually paired bevels.
    for i in range(35):
        bearing = i*360/35+rng.uniform(-5,5)
        span = wax_radius(bearing)-142
        f = p.frame(*at(wax_radius(bearing),bearing),angle=bearing+rng.uniform(-24,24))
        crease = f"M0 0 Q-1.7 {num(span*.28)} {num(rng.uniform(-8,8))} {num(span*rng.uniform(.34,.74))}"
        f.draw(crease, None, "#44050c",rng.uniform(1.4,3.9),rng.uniform(.12,.47))
        f.frame(1.6).draw(crease, None, "#ff996d",1,rng.uniform(.10,.26))


def raised(p, d, width=0, light="#e6654c", body="#ab3028"):
    # Bias both the cutting edge and the release bevel towards the key light.
    # Keeping these separate from the bezel avoids fake outer drop shadows.
    for dx,dy,w,col,alpha in [(1.9,3.2,3.6,"#4b0810",.42),
                              (1.6,2.2,1.5,"#430b12",.93),
                              (-1.25,-1.55,1.4,light,.94),
                              (0,0,0,body,1)]:
        p.offset(dx,dy).draw(d, None if width else col, col if width+w else None,
                             width+w,alpha)


def observatory(p):
    # The veiled sun and high-altitude streak from the game's observatory mark.
    for i in range(18):
        a = -125+i*14
        r = 57 if i%3==0 else 50
        q = p.frame(11,-45,angle=a)
        raised(q,f"M0 -39 L0 -{r}",3.2)
    raised(p,"M-18 -61 C-5 -83 26 -83 39 -63 C54 -39 35 -8 8 -10 "
             "C-1 -10 -7 -13 -12 -18 C19 -8 41 -49 13 -65 C4 -70 -6 -69 -18 -61Z")
    for side in [-1,1]:
        pos = p.frame(side*79,-6 if side<0 else -11,sx=side)
        raised(pos,"M0 -9 Q1 -2 8 0 Q1 1 0 9 Q-2 2 -8 0 Q-2 -2 0 -9Z")
        frond = p.frame(sx=side)
        raised(frond,"M65 64 Q82 45 88 17",2)
        raised(frond,"M84 32 Q84 12 97 4 Q96 22 84 32Z")
        raised(frond,"M77 45 Q73 36 73 19 Q83 25 77 45Z")
        raised(frond,"M77 47 Q84 38 96 31 Q93 45 77 47Z")
        raised(frond,"M64 64 Q73 55 84 51 Q77 65 64 64Z")
    raised(p,"M-104 -6 C-73 -35 61 -72 81 -68 Q103 -65 80 -53 "
             "C85 -62 77 -61 70 -60 C24 -54 -57 -30 -104 -6Z")
    # Fluted dome and an open slit, above a five-bay drum.
    raised(p,"M-66 39 C-65 5 -35 -24 0 -24 C35 -24 65 5 66 39Z",0,"#fb7953","#9d211f")
    for side in [-1,1]:
        t = p.frame(sx=side)
        raised(t,"M6 -20 Q32 -18 43 35",3.6)
        raised(t,"M11 -18 Q46 -8 56 34",2.4)
        raised(t,"M5 -21 Q24 -10 24 34",3)
    raised(p,"M-32 34 Q-30 3 0 -26 L18 -24 Q-4 -5 -10 34Z",0,"#db503f","#771720")
    raised(p,"M-30 34 Q-29 2 1 -25",4)
    raised(p,"M-9 34 Q-4 -4 17 -23",4)
    raised(p,"M-71 36 L71 36 L71 45 L-71 45Z")
    raised(p,"M-55 50 L-55 79 Q0 107 55 79 L55 50",5)
    for i in range(-2,3):
        q = p.frame(i*18,50+2*(2-abs(i)))
        raised(q,"M-5 20 L-5 6 C-5 -2 5 -2 5 6 L5 20Z",0,"#f07a53","#bb3829")
    raised(p,"M-43 78 Q0 92 43 78",3.6)


def seal():
    p = Plate(400, (196,189))
    rng = Random(1843)
    wax_lip(p,rng)
    # The die contact goes down, then back up to a small cable moulding.
    for r,x,y,col in [
            (146,1,2,"#ca3d31"), (144,1,2,"#f1644b"),
            (143,-1,-.8,"#5f0e15"),(141,-1,-.8,"#400911"),
            (139,1,1,"#941e21"), (136,0,-.8,"#df5241"),
            (134,1,1,"#a12a26"), (131,1,1,"#670e16"),
            (129,.5,.5,"#590b15")]:
        p.ellipse(x,y,r,r,col)
    for i in range(27):
        p.ellipse(i*.52,i*.54,128-i*1.9,128-i*1.9,mix("#650c15","#942321",1-(1-i/26)**3))
    for i in range(48):
        q = p.frame(angle=i*7.5)
        if i%6 == 0:
            raised(q,"M0 -129 L5 -118 L0 -109 L-5 -118Z",0,"#ee6b50","#a72825")
        else:
            x,y = at(119.5,i*7.5)
            for u,v,r,c in [(1,2,4.9,"#480914"),(-1,-1.5,4.4,"#d45342"),(0,0,4,"#a52926")]:
                p.ellipse(x+u,y+v,r,r,c)
    for dx,dy,w,c in [(1,1,4.5,"#480915"),(-.9,-1.1,3.8,"#d94e3b"),(0,0,3,"#a52b23")]:
        p.frame(dx,dy).disk(108.8,None,c,w)
    observatory(p.frame(angle=-4))
    # Pinpricks, dull flecks and polished spots in the hardened wax.
    for i in range(216):
        a = rng.uniform(0,360)
        r = rng.choice([rng.uniform(145,wax_radius(a)-4),107*rng.uniform(.05,1)**.5])
        x,y = at(r,a)
        w = rng.uniform(.35,1.65)
        h = w*rng.uniform(.48,1.1)
        if i%5==0:
            p.ellipse(x+.52,y+.8,w*1.1,h*1.1,"#ff9e62",opacity=.36)
            p.ellipse(x,y,w,h,"#460613",opacity=.59)
        else:
            p.ellipse(x,y,w,h,rng.choice(["#59111b","#ffb17c"]),opacity=rng.uniform(.10,.27))
    p.save("seal")


# Copperplate ornament for the upper left of a page. The two arms are
# impressions of the same cutting, turned over about the mitre.
SEPIA = "#362412"


def corner_arm(p):
    def ink(d):
        p.draw(d,SEPIA)

    # Old double rule with a pierced, tapering terminal.
    ink("M18 5 L231 5 L268 7 L231 9 L18 9Z")
    ink("M23 13 L209 13 L237 15 L209 16 L34 15Z")
    ink("M220 11 L237 9 L255 12 L237 14Z")
    ink("M269 5 L277 7 L269 10 L264 7Z")
    p = p.frame(x=35,sx=.868)
    # Inverted tulip at the end of the quill.
    ink("M141 23 C178 31 203 52 228 30 C253 8 253 20 272 16 C263 24 254 30 243 31 "
        "L248 25 C228 37 217 51 185 45 C171 43 154 30 141 23Z")
    ink("M225 40 Q245 31 266 31 C251 34 243 45 225 40Z")
    ink("M208 33 Q219 25 245 20 C225 17 215 21 208 33Z")
    ink("M205 47 Q224 46 235 53 Q219 55 205 47Z")
    ink("M244 38 Q266 32 274 22 Q268 35 244 38Z")
    for x,y,r in [(237,53,2.2),(243,49,1.7),(251,44,1.2),(270,36,1.6)]:
        p.ellipse(x,y,r,r,SEPIA)
    # An inverted ovolo and a tucked curl.
    ink("M152 21 C182 22 194 51 210 31 C207 46 192 42 181 35 Q162 24 152 21Z")
    ink("M168 20 C184 19 186 25 192 28 C193 18 210 16 211 24 C212 31 202 32 201 27 "
        "Q202 29 205 25 Q198 23 197 31 C186 30 181 25 168 20Z")
    # Body of the acanthus and its turned-under lip.
    ink("M38 31 C79 4 127 18 153 35 C174 49 186 57 207 51 "
        "C191 57 182 64 162 52 L168 60 Q149 55 139 43 C110 22 78 15 38 31Z")
    ink("M40 39 C75 16 116 28 134 42 C153 55 157 73 144 85 "
        "C134 94 112 93 107 78 C101 63 118 50 129 60 C140 69 128 80 121 76 "
        "C115 73 118 66 122 65 C116 65 113 70 115 76 C119 84 131 84 137 76 "
        "C149 53 98 14 40 39Z")
    ink("M98 38 C121 37 140 51 137 68 C130 45 104 58 101 69 "
        "Q99 56 113 52 C97 47 82 57 81 61 C80 53 93 42 110 46Z")
    ink("M151 54 C157 76 151 88 135 94 C148 94 161 86 161 74 "
        "C164 79 163 84 160 89 Q176 80 165 67 Q174 68 183 64 Q158 60 151 54Z")
    # Folded leaf with small burin cuts along its outer vein.
    ink("M36 46 C56 34 88 31 103 41 C89 39 79 47 77 55 Q70 51 74 45 "
        "Q53 53 45 60 Q44 56 58 46 Q48 46 36 46Z")
    ink("M74 52 C73 63 87 65 88 76 C90 62 97 62 99 55 Q99 72 91 83 "
        "Q88 86 86 79 Q83 72 74 68 Q66 60 74 52Z")
    ink("M55 61 C60 53 67 49 72 48 Q61 56 70 70 Q59 66 64 55Z")
    # The cut tapers at both ends to keep the rasterized leaves separated.
    for i in range(9):
        x = 103+i*5.6
        y = 24.2+i*.53+i*i*.172
        p.poly([(x,y),(x+7,y+3+i*.3),(x+12,y+8+i*.5)],SEPIA,opacity=.87)
    for i in range(6):
        x = 164+4.9*i
        y = 47+2*i-.13*i*i
        p.poly([(x,y),(x+1.2,y+5),(x+5,y+9-i*.95)],SEPIA)
    for i in range(6):
        x = 153+i*3.7
        y = 60+i*1.5-.12*i*i
        p.poly([(x,y),(x-1,y+4),(x+5,y+10-i)],SEPIA)
    for i in range(8):
        x = 49+i*6
        y = 34-i*1.7+.13*i*i
        p.poly([(x,y),(x-6.7,y+5),(x-9,y+10-i*.55)],SEPIA)
    # The short parallel scores below the curling terminal leave a clean gap
    # above the paired rules, even in the smallest impression.
    for i in range(8):
        x = 204+i*4.7
        y = 42-i*.48-.136*i*i
        p.poly([(x,y-1.7),(x+1.8,y-.9),(x+5,y+4.7-i*.3)],SEPIA)
    for i in range(10):
        x = 99+i*3.4
        y = 65+5.55*i-.31*i*i
        p.poly([(x,y-1.9),(x+2.1,y-1),(x+1,y+4.7-i*.17)],SEPIA)
    p.draw("M88 35 Q80 30 63 35 M147 82 Q140 92 123 94",None,SEPIA,1.6)
    # A fine freestanding volute gives air beneath the heavy engraving.
    p.draw("M94 69 C92 98 127 103 142 94 C117 101 113 114 129 114 "
           "C139 114 140 103 132 103",None,SEPIA,2.8)
    p.ellipse(131,104,4.1,4.1,SEPIA)
    p.draw("M173 69 C211 77 207 48 189 58",None,SEPIA,2.7)
    p.ellipse(189,58,4.3,4.3,SEPIA)
    p.ellipse(175,78,3.6,3.6,SEPIA)
    p.ellipse(183,78,2.2,2.2,SEPIA)
    p.ellipse(191,76,1.4,1.4,SEPIA)


def corner():
    p = Plate(280,(0,0))
    for arm in [p,p.frame(angle=90,sy=-1)]:
        corner_arm(arm)
    # Diagonal crowning fleur, dressed with a pair of engraved calyx leaves.
    q = p.frame(39,39,angle=-45,sx=.84,sy=.9)
    for s in (-1,1):
        a = q.frame(sx=s)
        a.draw("M1 32 C3 42 26 42 21 60 Q23 48 31 45 Q25 78 14 80 "
               "C19 64 3 55 1 32Z",SEPIA)
        a.draw("M17 30 Q28 39 36 23 Q37 42 17 39Z",SEPIA)
        a.draw("M15 64 C28 86 17 99 8 102 Q20 89 15 64Z",SEPIA)
        for i in range(5):
            a.poly([(6+i*2,42+i*3),(11+i*2,41+i*3),(15+i,46+i*4)],SEPIA)
    q.draw("M0 45 C0 63 13 65 8 87 Q2 96 0 115 Q-2 96 -8 87 C-13 65 0 63 0 45Z",SEPIA)
    q.ellipse(0,120,3.2,3.2,SEPIA)
    for i in range(8):
        y = 68+3.7*i
        x = 8.4-max(0,i-5)*1.4
        for s in (-1,1):
            q.poly([(s*(x-1),y-2),(s*(x+1.4),y),(s*15,y+4)],SEPIA)
    # An eight-petalled button and the square bead at the exact outside corner.
    for i in range(8):
        petal = q.frame(angle=45*i)
        petal.draw("M-3 -16 C-9 -22 -3 -26 0 -30 C3 -26 9 -22 3 -16Z",SEPIA)
    q.disk(14.3,None,SEPIA,3.2)
    q.disk(8.4,SEPIA)
    q.ellipse(0,-40,3,3,SEPIA)
    p.draw("M4 4 L21 4 L21 9 Q11 11 9 21 L4 21Z",SEPIA)
    p.draw("M5 22 Q8 9 22 5 M12 23 Q13 14 23 12",None,SEPIA,2.4)
    p.save("corner")


if __name__ == "__main__":
    compass()
    seal()
    corner()
