"""Harbour dispatch machine, left-hand navigation and command bank.

A set of five independently hinged, spring-return selectors. The moving
faces and both nameplates are left free for the game's live insignia and
lettering. All dimensions use the compositing plane of the HUD.
"""
from math import cos, sin, pi, hypot
from random import Random

TAU = 2*pi
KEYS = (158., 253., 348., 443., 538.)


def _spindle(t, x, y, z, sections, mat, angle=0., facets=32):
    """Turn a shaft through a series of (axial position, radius) sections."""
    c, s = cos(angle), sin(angle)
    verts, faces = [], []
    for j, (u, r) in enumerate(sections):
        for i in range(facets):
            v = r*cos(i*TAU/facets)
            verts.append((x+u*c-v*s, y+u*s+v*c, z+r*sin(i*TAU/facets)))
        if not j:
            continue
        row = (j-1)*facets
        for i in range(facets):
            a, b = row+i, row+(i+1)%facets
            faces.append((a, b, b+facets, a+facets))
    faces.append(tuple(reversed(range(facets))))
    faces.append(tuple(range(len(verts)-facets, len(verts))))
    t.raw(verts, faces, mat, smooth=True)


def _collar(t, x, y, z, half, r, mat, angle=0.):
    k = min(.67, half*.52, r*.217)
    _spindle(t, x, y, z, [(-half, r-k), (-half+k*.324, r-.21*k),
                          (-half+k, r), (half-k, r), (half-.314*k, r-.153*k),
                          (half, r-k)], mat, angle)


def _coil(t, x, y, z, length, radius, count, wire, mat, angle=0.):
    c, s = cos(angle), sin(angle)
    curve = []
    for i in range(count*18+1):
        u = length*(i/(count*18)-.5)
        v = radius*cos(i*TAU/18.)
        curve.append((x+u*c-v*s, y+u*s+v*c, z+radius*sin(i*TAU/18.)))
    t.wire(curve, wire, mat)


def _mill(t, shape, x, y, z, depth, mat, bevel=.0, sx=1., sy=1.):
    outline = [(x+sx*u, y+sy*v) for u, v in shape]
    t.polygon(outline if sx*sy > 0. else outline[::-1], z, depth, mat, b=bevel)


def _paired(half):
    """Complete an outline described from the crown along the right edge."""
    return half+[(-u, v) for u, v in reversed(half) if abs(u) > .0001]


def _leaf(t, coords, z, w, rise, mat):
    """Chased relief with two flanks, a raised central rib and a tapered tip."""
    n = len(coords)
    verts, faces = [], []
    for i, (x, y) in enumerate(coords):
        ax, ay = coords[max(0, i-1)]
        bx, by = coords[min(n-1, i+1)]
        d = hypot(bx-ax, by-ay)
        k = (.06+.94*sin(pi*i/(n-1))**.838)
        for f in (-1., -.42, 0., .42, 1.):
            u = f*w*k/d
            verts.append((x+u*(by-ay), y-u*(bx-ax), z+rise*(1.-abs(f)**.72)*k))
        if i == 0:
            continue
        for j in range(4):
            k = 5*(i-1)+j
            faces.append((k, k+1, k+6, k+5))
    t.raw(verts, faces, mat, smooth=True)


def _case(t):
    # The bed casting has a stepped, returned edge at the spring end. The
    # walnut rails are seated between two lips of blued iron.
    frame = [(1., 114.), (1., 44.), (3., 35.), (9., 23.), (16., 18.),
             (95., 18.), (104., 14.), (580., 14.), (589., 16.), (594., 22.),
             (596., 30.), (601., 36.), (603., 43.), (603., 84.),
             (604.5, 91.), (607.6, 99.), (607.6, 114.)]
    t.polygon(frame, 3.39, 6.76, 'black', b=1.48)
    t.plate(298.1, 65., 7.12, 582., 95.6, 6.75, 'wood', r=9.63, b=1.72)
    t.plate(346.6, 57.35, 9.31, 479.5, 85.47, 4.8, 'iron', r=5.6, b=1.5)
    t.plate(344.4, 57.71, 10.85, 475.1, 81.85, 3.75, 'black', r=3.9, b=.84)
    for y, z, h, d, colour in [(101.27, 7.1, 7.43, 7.2, 'wood'),
                                (104.88, 9.16, 1.65, 3.3, 'brass'),
                                (109.81, 7.68, 7.68, 5.46, 'black'),
                                (108.35, 10.36, 1.07, 1.44, 'bronze')]:
        t.box(303.7, y, z, 607., h, d, colour, b=min(.45, h*.31))
    # Lower tie rod, interrupted by the five return shoes.
    _collar(t, 347.4, 100.25, 11.5, 244.8, 1.91, 'bronze')
    _collar(t, 345., 13.17, 10.28, 247.8, 3.38, 'steel')
    # The hinge pin enters a socket in the right cheek of the binnacle.
    t.wire([(91.12, 18.06, 10.28), (93.47, 15.84, 10.28),
            (96.99, 13.61, 10.28), (100.63, 13.17, 10.28)], 3.32, 'bronze')
    _collar(t, 100.95, 13.17, 10.28, 1.92, 4.43, 'brass')
    for i in range(6):
        x = 110.5+i*95.
        # Cast ribs separate the rocking levers and carry the common spindle.
        t.plate(x, 59.71, 12.55, 7.3, 86.92, 6.31, 'bronze', r=3., b=1.31)
        t.plate(x, 58.7, 15.09, 5.6, 80.07, 4.42, 'iron', r=2.4, b=1.15)
        t.box(x, 59., 17.31, 1.04, 53.1, .893, 'brass', b=.387)
        for y in (24.65, 92.1):
            t.round(x, y, 16.25, 4.04, 3.41, 'bronze', b=.637, n=32)
            t.screw(x, y, 17.88, 2.49, 'steel', .53+i*1.337+y*.23)
        _collar(t, x, 13.17, 10.28, 5.21, 5.58, 'bronze')
        _collar(t, x, 13.17, 10.28, 3.61, 5.86, 'brass')
        _collar(t, x, 100.25, 11.5, 3.52, 3.27, 'brass')
    _end_return(t)


def _end_return(t):
    # A vertical return spring on a guide with square-ended anchor blocks.
    angle = pi*.5
    t.plate(595.12, 62., 8.2, 14.34, 64.52, 6.5, 'iron', r=5.1, b=1.44)
    t.plate(595.12, 60.14, 11.72, 11.83, 55., 2., 'ebony', r=4.8, b=.66)
    _collar(t, 595.3, 59.9, 15.66, 29., 2.09, 'steel', angle)
    _coil(t, 595.3, 59.9, 15.66, 29., 3.59, 11, .796, 'copper', angle)
    for sign in (-1, 1):
        y = 59.9+sign*17.43
        _collar(t, 595.3, y, 15.66, 2.15, 4.92, 'brass', angle)
        _collar(t, 595.3, y+sign*3.84, 15.66, 1.57, 4.22, 'iron', angle)
        t.plate(595.3, y+sign*9.21, 14.67, 12.08, 11.5, 7.64, 'bronze', r=4.1, b=1.35)
        t.screw(595.3, y+sign*9.21, 18.57, 3.1, 'steel', 1.29+.83*sign)
    t.plate(594.13, 101.21, 10.21, 21.6, 14.37, 8.75, 'black', r=4.2, b=1.37)
    t.round(595.3, 101.25, 14.31, 5.09, 3.71, 'brass', b=.65)
    t.screw(595.3, 101.25, 16.04, 3.17, 'iron', 2.25)


# Rounded shoulders in plan; the lower strokes widen into an integral socket
# for the separate black vitreous nameplate.
_BODY = _paired([(0., -39.8), (16.3, -39.8), (21., -38.91), (24.88, -36.8),
                 (28.67, -32.83), (32.72, -30.09), (36.43, -28.92),
                 (39.22, -25.81), (40.29, -22.14), (40.29, 1.39),
                 (39.32, 4.93), (38.62, 7.28), (39.09, 9.24),
                 (41.04, 11.48), (41.77, 14.25), (41.77, 31.86),
                 (40.82, 34.78), (37.74, 37.24), (23.88, 37.24),
                 (20.51, 40.83), (17.51, 41.62), (0., 41.62)])
_FACE = _paired([(0., -23.71), (11.35, -23.71), (16.92, -22.66),
                 (22.75, -20.44), (26.64, -17.02), (28.18, -13.7),
                 (28.97, -9.38), (28.97, 10.48), (30.24, 15.28),
                 (32.99, 18.73), (36.1, 20.72), (36.1, 23.34),
                 (0., 23.34)])


def _hinge(t, x):
    # The knuckles of the centre sleeve enter the fork of the selector.
    for s in (-1, 1):
        _collar(t, x+s*30.3, 13.17, 10.28, 10.54, 3.76, 'iron')
        _coil(t, x+s*31.32, 13.17, 10.28, 13.42, 3.96, 7, .589, 'bronze')
        _collar(t, x+s*22.15, 13.17, 10.28, 1.82, 4.98, 'brass')
        _collar(t, x+s*39.68, 13.17, 10.28, 1.42, 4.34, 'steel')
        t.plate(x+s*14.95, 18.78, 13.73, 9.31, 16.27, 7.77, 'bronze', r=3.32, b=1.153)
    _collar(t, x, 12.92, 15.27, 19.84, 5.91, 'bronze')
    _collar(t, x, 12.92, 15.27, 17.64, 6.033, 'brass')
    _collar(t, x, 12.92, 15.27, 10.78, 6.149, 'iron')
    _collar(t, x, 12.92, 15.27, 9.29, 6.207, 'steel')
    for d in (-15.81, -12.56, 12.56, 15.81):
        _collar(t, x+d, 12.92, 15.27, .479, 6.19, 'bronze')
    for d in (-5.44, 5.44):
        _collar(t, x+d, 12.92, 15.27, .494, 6.257, 'iron')


def _cheek(t, x, sign):
    # A pair of chased brass leaves protect the narrow thumb of the key.
    # The die follows a tapered flute instead of a rectangular border.
    def xy(seq):
        return [(x+sign*u, v) for u, v in seq]
    def line(seq, z, r, mat):
        t.wire([(u, v, z) for u, v in xy(seq)], r, mat)
    line([(29.22, 25.65), (33.91, 29.52), (36.44, 33.62),
          (37.19, 38.43), (37.19, 54.85), (36.28, 59.71)], 19.02, .69, 'bronze')
    line([(29.2, 26.26), (33.31, 29.92), (35.73, 33.94),
          (36.6, 38.44), (36.6, 55.02), (35.55, 59.71)], 19.24, .294, 'bright')
    _leaf(t, xy([(34.35, 54.23), (33.33, 50.76), (32.77, 45.46),
                 (32.54, 40.42), (32.16, 36.08), (30.48, 32.03)]),
          18.85, 2.04, 1.75, 'brass')
    _leaf(t, xy([(34.27, 54.66), (35.06, 51.14), (35.46, 48.75),
                 (35.43, 45.3), (34.89, 42.37)]), 18.84, 1.12, 1.33, 'bronze')
    line([(33.56, 51.78), (33.1, 45.48), (32.56, 39.02),
          (31.76, 35.91)], 20.01, .216, 'bright')
    for dy, r in ((55.69, .906), (58.34, .592)):
        t.knob(x+34.57*sign, dy, 19.02, r, 'bright', .67)


def _glaze(t, x):
    """Rolled, undercut moulding around the dark enamel, open at its foot."""
    right = _FACE[:11]
    outline = [(-u, v) for u, v in reversed(right) if u]+right
    section = [(1.077, 1.058, 19.26), (1.064, 1.037, 21.13),
               (1.041, 1.029, 21.54), (1.031, 1.009, 22.31),
               (1.019, .998, 22.56), (.997, .981, 22.61),
               (.981, .96, 22.38), (.972, .944, 21.92),
               (.966, .932, 20.94), (.966, .932, 19.26)]
    v, f = [], []
    n = len(section)
    for j, (u, w) in enumerate(outline):
        v.extend((x+u*sx, 45.23+w*sy, z) for sx, sy, z in section)
        if j:
            for i in range(n):
                a = (j-1)*n+i
                b = (j-1)*n+(i+1)%n
                f.append((a, b, b+n, a+n))
    f.extend((tuple(reversed(range(n))), tuple(range(len(v)-n, len(v)))))
    t.raw(v, f, 'brass', smooth=True)
    t.wire([(x+u*1.052, 45.23+w*1.037, 21.47) for u, w in outline], .184, 'black')
    t.wire([(x+u*.981, 45.23+w*.956, 22.33) for u, w in outline], .234, 'bright')


def _selector(t, x, rng):
    # Shadow gap and raised counterbored carrier.
    _mill(t, _BODY, x, 56.4, 12.66, 4.09, 'ebony', 1.09, 1.037, 1.021)
    _mill(t, _BODY, x, 56.2, 14.43, 5.17, 'iron', 1.244)
    _mill(t, _BODY, x, 56.2, 16.34, 3.87, 'bronze', .943, .973, .979)
    _mill(t, _BODY, x, 56.2, 17.334, 3.21, 'black', .853, .936, .953)
    _hinge(t, x)
    # The lip is raised over the enamel so that the reflections run along it.
    _mill(t, _FACE, x, 45.23, 18.934, 3.483, 'bronze', .93, 1.061, 1.041)
    _mill(t, _FACE, x, 45.23, 19.689, 2.785, 'brass', .76, 1.023, 1.015)
    _mill(t, _FACE, x, 45.23, 20.144, 2.347, 'black', .61, .982, .958)
    _mill(t, _FACE, x, 45.23, 20.79, 1.482, 'teal', .602, .95, .929)
    _glaze(t, x)
    for side in (-1, 1):
        _cheek(t, x, side)
        t.screw(x+side*35.05, 32.54, 19.28, 1.847, 'brass', rng.uniform(-1.3, 1.3))
    # A polished surround and black insert. The central 69 x 21 is clear.
    t.plate(x, 79.27, 19.47, 81.81, 29.677, 3.974, 'iron', r=4.5, b=.983)
    t.plate(x, 79.45, 20.529, 79.83, 27.569, 3.05, 'bronze', r=3.51, b=.814)
    t.plate(x, 79.71, 21.347, 77.22, 25.253, 2.26, 'brass', r=2.775, b=.641)
    t.plate(x, 79.88, 21.883, 75.62, 23.129, 1.612, 'ebony', r=2.396, b=.526)
    surround = []
    for i, (u, v) in enumerate(((35.29, -9.09), (35.29, 9.09),
                                 (-35.29, 9.09), (-35.29, -9.09))):
        for j in range(6):
            a = (i-1+j/5)*pi*.5
            surround.append((x+u+2.88*cos(a), 79.88+v+2.88*sin(a), 22.61))
    t.wire(surround, .525, 'brass', True)
    for side in (-1, 1):
        t.knob(x+side*36.5, 79.9, 22.81, .847, 'bright', .66)
    # A ribbed finger purchase, standing proud of the return bar.
    t.plate(x, 96.04, 18.25, 40.96, 7.45, 5.32, 'bronze', r=3.04, b=1.11)
    t.plate(x, 96.68, 20.86, 36.16, 5.62, 3.28, 'brass', r=2.19, b=1.12)
    for j in range(-6, 7):
        t.box(x+j*2.247, 96.684, 22.46, .695, 3.651, .543, 'bronze', b=.218, a=.174)
    for side in (-1, 1):
        _collar(t, x+side*26.47, 100.25, 11.5, 4.916, 2.66, 'iron')
        _collar(t, x+side*25.54, 100.25, 11.5, 2.23, 2.974, 'brass')


def _binnacle(t):
    """A separate binnacle with a bayonet bezel and a rolling outer grip."""
    x, y = 58., 53.
    # The dark carrier overlaps the common bed by a few units. Its diameter
    # is slightly larger than the turned outer brass ring.
    t.round(x, y, 6.78, 52.3, 13.47, 'black', b=2.53, n=128)
    t.ring(x, y, 11.27, 50.02, 1.79, 'iron', n=128)
    t.round(x, y, 12.96, 49.91, 7.13, 'bronze', b=1.411, n=128)
    t.lathe(x, y, [(39.3, 15.47), (48.97, 15.47), (49.62, 16.31),
                   (49.65, 18.47), (49.39, 19.31), (48.74, 20.1),
                   (47.27, 20.49), (40.09, 20.49), (39.3, 19.87)], 'brass', 144)
    t.ring(x, y, 19.78, 48.88, .572, 'bright', 144)
    t.ring(x, y, 20.21, 47.67, .49, 'bronze', 144)
    t.lathe(x, y, [(42.7, 19.1), (47.31, 19.1), (47.23, 20.32),
                   (46.79, 20.82), (42.68, 20.82)], 'black', 144)
    # Cut knurl on the outer grip. Shorter flats and small register marks on
    # every fifth rib keep the reflected highlights legible at native scale.
    for j in range(120):
        a = j*TAU/120
        radial = 45.19 if j%5 else 44.89
        t.box(x+radial*cos(a), y+radial*sin(a), 20.934,
              2.77 if j%5 else 3.41, .884 if j%5 else 1.14, .839,
              'bronze' if j%5 else 'steel', b=.256, a=a+.217)
    t.ring(x, y, 20.88, 42.89, .563, 'bright', n=144)
    t.lathe(x, y, [(37.68, 17.07), (42.49, 17.09), (42.88, 19.81),
                   (42.61, 21.31), (42.03, 21.97), (41.13, 22.85),
                   (40.32, 23.23), (39.28, 23.26), (38.77, 23.06),
                   (38.32, 22.55), (37.68, 20.14)], 'brass', 144)
    t.ring(x, y, 22.99, 39.96, .459, 'bright', n=144)
    t.ring(x, y, 22.01, 38.27, .399, 'bronze', n=144)
    t.ring(x, y, 20.47, 37.863, .308, 'steel', n=144)
    t.round(x, y, 17.02, 38.28, 4.31, 'ebony', b=.717, n=144)
    # Four keeper screws with flush washers at the quartering points.
    for j in range(4):
        a = pi*(.25+.5*j)
        u, v = x+45.221*cos(a), y+45.221*sin(a)
        t.round(u, v, 21.423, 3.13, 1.772, 'brass', b=.418, n=32)
        t.screw(u, v, 22.157, 2.15, 'iron', a+.531*j)
    for side in (-1, 1):
        # Retaining ears and the toe of the map key are anchored to the bed.
        u = x+side*49.92
        t.plate(u, y, 13.66, 10.61, 23.04, 8.477, 'iron', r=4.71, b=1.481)
        _collar(t, u, y, 18.68, 8.25, 3.661, 'bronze', pi*.5)
        _collar(t, u, y, 18.68, 5.85, 3.802, 'brass', pi*.5)
        t.plate(x+side*40.49, 95.68, 14.13, 14.49, 24.04, 8.27,
                'bronze', r=6.24, b=1.667, a=-side*.512)
        t.screw(x+side*43.17, 99.74, 18.05, 3.189, 'steel', .287+side*.606)
    # A low cartouche overlaps only the lower annulus, leaving the full
    # 75-unit compass field clear. The name is overlaid by the game.
    badge = _paired([(0., -10.73), (24.33, -10.73), (27.29, -9.94),
                     (29.32, -7.95), (30.04, -6.43), (33.73, -5.96),
                     (35.87, -3.14), (36.14, 1.93), (35.0, 4.86),
                     (32.15, 5.82), (30.04, 5.94), (27.84, 9.53),
                     (24.55, 10.42), (0., 10.42)])
    _mill(t, badge, x, 101.75, 21.83, 4.53, 'black', .934)
    _mill(t, badge, x, 101.75, 23.42, 3.04, 'brass', .693, .963, .948)
    _mill(t, badge, x, 101.75, 24.33, 1.972, 'ebony', .753, .926, .843)
    for side in (-1, 1):
        t.screw(x+side*30.11, 101.74, 25.01, 1.937, 'brass', .831+side*.367)


def build(t):
    rng = Random(27331)
    _case(t)
    for x in KEYS:
        _selector(t, x, rng)
    _binnacle(t)
