"""The old bridle road from Lantern Harbour to the pass.

The rivers meander across this alignment three times. The town maintained
the first crossing in masonry, but the two remote trestles still show the
different ages of their timber repairs. The track follows the supplied
survey, including on the high saddle.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, hypot, pi, sin
from random import Random

from forge import GRAVEL, IRONWORK, MORTAR, SOIL, STONE, TIMBER, Y, add, tint


class _Path:
    """Offset sections along the original line, measured in map units."""
    def __init__(self, path, terrain):
        self.xy = path
        self.lengths = [0.]
        for (x, z), (u, v) in zip(path, path[1:]):
            self.lengths.append(self.lengths[-1]+hypot(u-x, v-z))
        self.end = self.lengths[-1]
        self.terrain = terrain

    def point(self, d):
        d = min(max(d, 0.), self.end)
        i = min(len(self.xy)-2, bisect_right(self.lengths, d)-1)
        t = (d-self.lengths[i])/max(.000001, self.lengths[i+1]-self.lengths[i])
        x, z = self.xy[i]
        u, v = self.xy[i+1]
        return x+(u-x)*t, z+(v-z)*t

    def frame(self, d):
        x, z = self.point(d)
        a, b = self.point(d-.097)
        u, v = self.point(d+.097)
        n = hypot(u-a, v-b)
        return x, z, (b-v)/n, (u-a)/n

    def at(self, d, t, y):
        x, z, nx, nz = self.frame(d)
        return x+t*nx, y, z+t*nz

    def bed(self, d, t=0.):
        x, z, nx, nz = self.frame(d)
        return self.terrain(x+t*nx, z+t*nz)

    def top(self, d, w=.102):
        return max(self.bed(d, t) for t in (-w, -.46*w, 0., .46*w, w))


def _crossings(path, hydro):
    """Find both banks on each reach. The northern stream bends around a
    shallow shoulder, so its far approach is longer than its near one."""
    last = None
    for i in range(1+ceil(path.end/.038)):
        d = min(path.end, i*.038)
        v = hydro.dist(*path.point(d))-1.051
        if last is not None and (v < 0.) != (last < 0.):
            foot = d-.038*v/(v-last)
            if v < 0.:
                near = foot
            else:
                yield near, foot
        last = v


def _stations(a, b, step):
    n = max(1, ceil((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def _span(m, path, a, b, h0, h1, w, thickness, colour, code, edges=True):
    """A draped slab with matching joints and a flat transverse profile."""
    p = path.at(a, -w, h0)
    q = path.at(a, w, h0)
    r = path.at(b, w, h1)
    s = path.at(b, -w, h1)
    m.face([p, q, r, s], colour, code, Y)
    if not edges:
        return
    under = (0., -thickness, 0.)
    for u, v in ((s, p), (q, r)):
        m.face([u, add(u, under), add(v, under), v], tint(colour, .72), code)
    m.face([add(s, under), add(r, under), add(q, under), add(p, under)],
           tint(colour, .43), code, (0., -1., 0.))


def _timber(m, path, a, b, deck, rng, upper):
    """Close-laid transverse boards on stringers and cross-braced bents."""
    w = .122 if upper else .129
    wood = '74583c' if upper else '72533e'
    boards = _stations(a, b, .075 if upper else .079)
    for i, (d, e) in enumerate(zip(boards, boards[1:])):
        c = 'a0805e' if i%13 == 2 else ('8f785c' if upper else '8d6d50')
        c = tint(c, rng.uniform(.782, 1.114))
        # Continuous top under the scored seam, no gaps between boards.
        _span(m, path, d, e, deck(d), deck(e), w+rng.uniform(-.003, .006), .034, c, TIMBER)
        _span(m, path, d, d+.0078, deck(d)+.0014, deck(d+.0078)+.0014, w, 0.,
              '493829', TIMBER, False)
    bents = _stations(a+.048, b-.048, .593 if upper else .61)
    for j, d in enumerate(bents):
        y = deck(d)
        m.beam(path.at(d, -w-.037, y-.101), path.at(d, w+.037, y-.101),
               .061, wood, TIMBER, .061)
        if j in (0, len(bents)-1):
            # Retaining stones remain visible in the margin of the earthwork.
            m.beam(path.at(d, -w-.015, y-.139), path.at(d, w+.015, y-.139),
                   .166, '756b5c', STONE, .202)
        for side in (-1, 1):
            t = (w-.017)*side
            bottom = min(path.bed(d, t)-.061, y-.146)
            p = path.at(d, t, bottom)
            m.beam(p, path.at(d, t, y-.102), .038, wood, TIMBER, .044)
            if bottom < y-.298:
                m.beam(path.at(d, t, max(bottom+.031, y-.478)), path.at(d, -t, y-.137),
                       .021, '735339', TIMBER)
            z = side*(w-.008)
            m.beam(path.at(d, z, y-.097), path.at(d, z, y+.11+rng.uniform(-.013, .016)),
                   .023, '6d4d34', TIMBER)
            if not j:
                continue
            prev = bents[j-1]
            py = deck(prev)
            m.beam(path.at(prev, t*.81, py-.058), path.at(d, t*.81, y-.058),
                   .046, '513f30', TIMBER, .058)
            # Older bays have a single rail. The newer repairs have a knee
            # rail too. Keep the entire walking line unobstructed.
            m.beam(path.at(prev, z, py+.084), path.at(d, z, y+.084),
                   .016, '967857', TIMBER, .022)
            if (j+side)%3 or not upper:
                m.beam(path.at(prev, z, py+.041), path.at(d, z, y+.041),
                       .013, '796044', TIMBER)
            if bottom < y-.398 and path.bed(prev, t) < py-.398:
                m.beam(path.at(prev, t, py-.127), path.at(d, t, y-.409),
                       .021, wood, TIMBER)
                m.beam(path.at(prev, t, py-.41), path.at(d, t, y-.127),
                       .018, '88674a', TIMBER)


def _arch(m, path, a, b, deck, rng):
    """Low segmental arch under the harbour end of the road."""
    mid, radius = (a+b)*.5, (b-a)*.339
    w = .136
    def intrados(t):
        return mid-radius*cos(t), .215+.353*sin(t)
    joints = [(a, .184)]+[intrados(pi*i/18) for i in range(19)]+[(b, .184)]
    for i, ((d, y), (e, yy)) in enumerate(zip(joints, joints[1:])):
        h, hh = deck(d), deck(e)
        _span(m, path, d, e, h, hh, w, .032, '92836b', STONE)
        m.face([path.at(d, -w, y), path.at(d, w, y), path.at(e, w, yy), path.at(e, -w, yy)],
               '4b4943', STONE, (0., -1., 0.))
        for side in (-1, 1):
            t = side*w
            nx, nz = path.frame(d)[2:]
            normal = (nx*side, 0., nz*side)
            m.face([path.at(d, t, y), path.at(e, t, yy),
                    path.at(e, t, hh-.029), path.at(d, t, h-.029)],
                   tint('736958', rng.uniform(.89, 1.09)), STONE, normal)
            if 0 < i < len(joints)-2:
                # Wedge stones around the opening, keystone on the crown.
                def wedge(angle, crown):
                    u, v = intrados(angle)
                    thickness = .094 if crown else .077
                    return path.at(u-thickness*cos(angle), t+side*.011, v+thickness*sin(angle))
                p = path.at(d, t+side*.011, y)
                q = path.at(e, t+side*.011, yy)
                m.face([p, q, wedge(i*pi/18, i==9), wedge((i-1)*pi/18, i==9)],
                       tint('a29378', rng.uniform(.754, 1.067)), MORTAR, normal)
            else:
                m.face([path.at(d, t, -.064), path.at(e, t, -.064), path.at(e, t, yy),
                        path.at(d, t, y)], '695f52', STONE, normal)
    for side in (-1, 1):
        t = .124*side
        spans = _stations(a, b, .198)
        for i, (d, e) in enumerate(zip(spans, spans[1:])):
            m.beam(path.at(d, t, deck(d)+.036), path.at(e, t, deck(e)+.036), .037,
                   tint('726a5c', rng.uniform(.843, 1.107)), STONE, .081)
            m.beam(path.at(d+.003, t, deck(d)+.084), path.at(e-.003, t, deck(e)+.084),
                   .048, 'aa9b81', MORTAR, .026)
        for d in (a, b):
            m.beam(path.at(d, t, deck(d)-.191), path.at(d, t, deck(d)+.121),
                   .055, '82735c', STONE)


def _endwall(m, path, d, upper, entering):
    """Close the transition between a broad deck and the narrower dirt lane."""
    x, z, nx, nz = path.frame(d)
    direction = -1. if entering else 1.
    w = .124
    low = min(path.terrain(x+nx*t, z+nz*t) for t in (-w, 0., w))-.052
    m.face([path.at(d, -w, upper-.001), path.at(d, w, upper-.001),
            path.at(d, w, low), path.at(d, -w, low)],
           '786958', STONE, (direction*nz, 0., -direction*nx))


def _earth(m, path, a, b, y0, y1, rng, narrow=False):
    # The centre is a grass-flecked crown. Scoured wheel tracks lie below two
    # narrow lips of compacted earth. The flanks slope down into the real mesh.
    pins = (-1., -.78, -.55, -.334, .334, .55, .78, 1.)
    heights = (-.021, -.004, -.006, -.003, -.003, -.006, -.004, -.021)
    colours = ('71644e', '8c7559', 'aa9170', '887659', 'aa9170', '8c7559', '71644e')
    def ring(d):
        width = (.089 if narrow else .111)+.0051*sin(1.8*d)+.0034*cos(4.8*d)
        x, z, nx, nz = path.frame(d)
        base = path.terrain(x, z)
        top = path.top(d, width*.84)
        bound = max(y0-.166*(d-a), y1-.166*(b-d))
        section = []
        for p, offset in zip(pins, heights):
            t = p*width
            u, v = x+t*nx, z+t*nz
            g = path.terrain(u, v)
            level = max(g+.019, .70*base+.30*g+.015, top+.008)
            if abs(p) == 1.:
                lift = g-.007
            else:
                lift = max(level+offset, bound)
            section.append((u, lift, v))
        return section
    stations = _stations(a, b, .097)
    prev = ring(a)
    for d in stations[1:]:
        after = ring(d)
        light = .968+.057*sin(3.23*d)+.027*cos(7.91*d)
        for j, c in enumerate(colours):
            m.face([prev[j], prev[j+1], after[j+1], after[j]],
                   tint(c, light*rng.uniform(.95, 1.046)), SOIL if j != 3 else GRAVEL, Y)
        prev = after


def _steps(m, path, a, b, rng):
    """Dressed granite treads on a rubble retaining wall. Use shorter
    treads where the survey runs directly up the face of the escarpment."""
    ss = [a]
    def split(d, e):
        if abs(path.top(d)-path.top(e)) > .054:
            split(d, .5*(d+e))
            split(.5*(d+e), e)
        else:
            ss.append(e)
    lengths = _stations(a, b, .106)
    for d, e in zip(lengths, lengths[1:]):
        split(d, e)
    y = []
    for d, e in zip(ss, ss[1:]):
        high = max(path.top(u, .099) for u in (d, .5*(d+e), e))
        h = high+.024
        y.append(h)
        # Wedge the base into the hillside so the downhill wall cannot float.
        c = tint('928975', rng.uniform(.836, 1.087))
        _span(m, path, d, e, h, h, .103, .027, c, STONE)
        for side in (-1, 1):
            t = side*.098
            nx, nz = path.frame(d)[2:]
            low, end = path.bed(d, t)-.029, path.bed(e, t)-.029
            m.face([path.at(d, t, low), path.at(e, t, end), path.at(e, t, h-.023), path.at(d, t, h-.023)],
                   tint('706654', rng.uniform(.814, 1.116)), STONE, (nx*side, 0., nz*side))
        if len(y)>1 and abs(y[-2]-h)>.0001:
            normal = path.frame(d)
            axis = 1 if y[-2] > h else -1
            m.face([path.at(d, -.103, y[-2]), path.at(d, .103, y[-2]),
                    path.at(d, .103, h), path.at(d, -.103, h)],
                   tint('756b59', rng.uniform(.83, 1.079)), MORTAR,
                   (axis*normal[3], 0., -axis*normal[2]))
    return y[0], y[-1]


def _kerb(m, path, a, b, side):
    """Short timber handholds pinned into exposed stair flights."""
    prev = None
    for d in _stations(a, b, .259):
        y = path.top(d)+.163
        p = path.at(d, side*.102, y)
        m.beam(path.at(d, side*.102, path.bed(d, side*.102)-.018), p,
               .015, '594634', TIMBER)
        if prev is not None:
            m.beam(prev, p, .016, '765c41', TIMBER)
        prev = p


def dress(p, h, route):
    from atlas import ground
    path = _Path(route, lambda x, z: ground(h, x, z))
    m, rng = p.m, Random(58719)
    works = []
    for i, (a, b) in enumerate(_crossings(path, h.hydro)):
        # Bed the approaches on the tops of the banks, keeping a generous
        # opening above the water even where the bed changes direction.
        h0 = max(path.top(a-k*.097, .129) for k in range(6))+.026
        h1 = max(path.top(b+k*.097, .129) for k in range(6))+.026
        def deck(d):
            t = (d-a)/(b-a)
            return h0+(h1-h0)*t+(.035 if i == 0 else .014)*sin(pi*t)
        if i == 0:
            _arch(m, path, a, b, deck, rng)
        else:
            _timber(m, path, a, b, deck, rng, i==2)
        _endwall(m, path, a, h0, True)
        _endwall(m, path, b, h1, False)
        works.append((a, b, h0, h1))
    # Keep the original saddle line. It predates the railway and is too
    # steep for continuous wagon ruts above the lower landing.
    for a, b in ((27.14, 29.94), (30.29, 32.23), (33.84, 35.09), (35.48, 37.69)):
        lo, hi = _steps(m, path, a, b, rng)
        works.append((a, b, lo, hi))
    _kerb(m, path, 30.412, 31.127, -1)
    _kerb(m, path, 35.52, 37.143, -1)
    prev, last = 0., path.top(0.)+.015
    for a, b, y0, y1 in sorted(works):
        _earth(m, path, prev, a, last, y0, rng)
        prev, last = b, y1
    _earth(m, path, prev, path.end, last, path.top(path.end)+.015, rng)
    # The station frontage retained the old line, while a later boiler hall
    # enclosed a section of it. Join the open cobbled lane at the river gate.
    x, z = route[0]
    street = _Path([(x-3.638, z-1.573), (x-3.606, z-1.902),
                    (x-3.46, z-2.411), path.point(4.426)], path.terrain)
    _earth(m, street, 0., street.end, street.top(0.)+.017, works[0][2], rng, True)
    # At the pass itself a small paved forecourt clears the corner of the
    # dispatch office. The original tread still meets the street to the south.
    x, z = route[-1]
    apron = _Path([path.point(path.end-2.138), (x-1.354, z+.976),
                   (x-1.107, z+.839), path.point(path.end-1.062)], path.terrain)
    paving = _stations(0., apron.end, .112)
    for d, e in zip(paving, paving[1:]):
        _span(m, apron, d, e, apron.top(d)+.022, apron.top(e)+.022, .103, .033,
              tint('948366', rng.uniform(.879, 1.028)), STONE)
    # A few granite mileposts survive at the rural bends.
    for d, side in ((8.64, -1), (14.49, 1), (18.7, -1), (23.91, 1), (26.3, -1), (42.12, 1)):
        x, z, nx, nz = path.frame(d)
        xx, zz = x+.152*nx*side, z+.152*nz*side
        y = path.terrain(xx, zz)
        with m.at(xx, y, zz, atan2(nx, nz)):
            m.box(0., .036, 0., .047, .119, .039, '857664', STONE, bottom=False)
            m.box(0., .103, 0., .051, .019, .046, 'aaa084', MORTAR)
            m.box(0., .07, 0., .049, .018, .041, '56493b', IRONWORK)
