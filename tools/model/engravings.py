"""Copperplate frontispieces for the dispatch book.

Render the actual meshes as visible architectural lines, scored with an
engraver's parallel graver, then stippled. The SVG proofs and contact sheets
are working files. Only the transparent single-ink PNGs ship in the game.

    .work/env/bin/python -B tools/model/engravings.py [station dome ...]
"""
from collections import defaultdict
from math import pi, cos, sin, hypot
from pathlib import Path
import random
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import forge as f
import heritage
import exchange
import valley
import colliery
import passland
import railway
import harbour

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / '.work' / 'engraver'
PLATES = ROOT / 'art' / 'engravings'
TITLES = ('station', 'dome', 'works', 'mill', 'pit', 'scope', 'exchange')
INK = (52, 37, 23)
W, H, S = 700, 192, 4


def rotate(yaw, roll=0.):
    return np.array([[cos(yaw)*cos(roll), -cos(yaw)*sin(roll), sin(yaw)],
                     [sin(roll), cos(roll), 0.],
                     [-sin(yaw)*cos(roll), sin(yaw)*sin(roll), cos(yaw)]])


class Subject:
    def __init__(self, azimuth, elevation, top=10., base=170.):
        self.az = azimuth
        self.alt = elevation
        self.top = top
        self.base = base
        self.instances = []
        self.steam = []

    def put(self, m, x=0., y=0., z=0., yaw=0., size=1., roll=0.):
        self.instances.append((m, np.array([x, y, z]), rotate(yaw, roll), size))
        return self

    def prop(self, m, x, y, pixels, yaw=0., distance=0.):
        """Position a companion object by its foot in the drawing plane."""
        offset = (np.array([x, y, distance])-self.pan)/self.scale @ self.camera.T
        return self.put(m, *offset, self.az+yaw, pixels/self.scale)

    def frame(self):
        self.camera = camera(self.az, self.alt)
        screen = np.concatenate([(np.frombuffer(m.p, 'f').reshape(-1, 3) @ rot.T*scale+offset)
                                 @ self.camera for m, offset, rot, scale in self.instances])
        lo, hi = screen[:, :2].min(axis=0), screen[:, :2].max(axis=0)
        self.scale = min((self.base-self.top)/(hi[1]-lo[1]), 396./(hi[0]-lo[0]))
        self.pan = np.array([W/2-(hi[0]+lo[0])*self.scale/2, self.top-lo[1]*self.scale, 0])

    def project(self):
        points, ids, normals, colours, codes = [], [], [], [], []
        count = 0
        for m, offset, rot, scale in self.instances:
            vertices = np.frombuffer(m.p, 'f').reshape(-1, 3)
            tris = np.frombuffer(m.idx, 'I').reshape(-1, 3)
            points.append(vertices @ rot.T * scale + offset)
            ids.append(tris + count)
            normals.append(np.frombuffer(m.n, 'f').reshape(-1, 3)[tris[:, 0]] @ rot.T)
            albedo = np.frombuffer(m.c, 'B').reshape(-1, 4)[:, :3] @ [.2126, .7152, .0722]
            colours.append(np.sqrt(albedo[tris].mean(axis=1)/255))
            codes.append(np.round(np.frombuffer(m.mat, 'f').reshape(-1, 2)[tris[:, 0], 1]*32))
            count += len(vertices)
        self.world = np.concatenate(points)
        faces = np.concatenate(ids)
        self.sun_mesh = faces
        self.sun_normals = np.concatenate(normals)
        screen = self.world @ self.camera
        self.xyz = screen*self.scale + self.pan
        front = (self.sun_normals @ self.camera[:, 2]) > 1e-5
        self.face = faces[front]
        self.code = np.concatenate(codes)[front].astype('i')
        self.normal = self.sun_normals[front]
        self.luma = np.concatenate(colours)[front]
        a = np.round(self.world*10000).astype(np.int64)
        a -= a.min(axis=0)
        self.point_id = np.unique((a[:, 0]*(a[:, 1].max()+1)+a[:, 1])*(a[:, 2].max()+1)+a[:, 2],
                                  return_inverse=True)[1].reshape(-1)

    def xy(self, xyz):
        return (np.array(xyz) @ self.camera*self.scale+self.pan)[:2]


def compose(key):
    if key == 'station':
        return Subject(-.30, .136).put(heritage.station())
    if key == 'dome':
        return Subject(-.89, .145).put(heritage.dome())
    if key == 'works':
        s = Subject(-.35, .188, 26.)
        s.put(heritage.plant()).put(heritage.mill(), 6.74, 0., -1.15)
        s.steam = [(-1.5, 11.27, 0.), (1.5, 9.87, 0.)]
        return s
    if key == 'mill':
        s = Subject(-.44, .118, 9., 185.)
        s.put(valley._windmill(), yaw=-.19)
        s.put(valley._sails(), 2.407*sin(-.19), 5.332, 2.407*cos(-.19), -.19, 1., -.449)
        s.put(valley._mill(), -6.34, 0., -1.48, .18, .866)
        s.put(valley._wheel(), -6.34-3.279*.866*cos(.18), .198*.866, -1.48+3.279*.866*sin(.18),
              -pi/2+.18, .866, -.716)
        return s
    if key == 'pit':
        s = Subject(.238, .105)
        flue = f.Mesh('flue')
        heritage._chimney(flue, 10.327, True)
        s.put(colliery._headframe()).put(colliery._winder(), -9.167)
        s.put(flue, -10.09, 0., -4.118).put(colliery._tipple(), 7.18, 0., -2.19, .09, .79)
        for z in (-.67, .67):
            s.put(colliery.sheave(), 0., 10.4, z)
        s.steam = [(-10.09, 10.327, -4.118)]
        return s
    if key == 'scope':
        return Subject(.238, .15).put(passland._eye_building()).put(passland._plates('found'))
    if key == 'exchange':
        return Subject(-.293, .17).put(exchange.north_exchange())
    raise ValueError(key)


def neighbours(s, key):
    if key == 'station':
        s.prop(railway.locomotive(), 496., 161., 14.1, pi+.158, -6)
        s.prop(railway.tender(), 564.8, 159.45, 14.1, pi+.158, -16.5)
        s.prop(railway._semaphore(True), 217, 161., 17.6, 1.37)
        s.prop(railway._water_column(), 151, 157., 12.7, .27)
        s.prop(harbour._dray(), 234, 168., 17.9, .192)
    elif key == 'dome':
        s.prop(harbour._tug(), 187., 155., 15.77, -.18)
        s.prop(harbour._crane(), 484., 151., 14.52, -.218)
        s.prop(harbour._lighter(), 557., 159., 12.66, -.22)
        for x in (269, 450):
            s.prop(harbour._bollard(), x, 169, 29.)
    elif key == 'works':
        s.prop(harbour._crane(), 196., 162., 13.3, 3.45)
        s.prop(railway._covered_freight(), 481., 161., 14.58, .112)
        s.prop(railway._wagon(False), 538.5, 159.7, 14.58, .112)
        s.prop(harbour._dray(), 226, 166, 16.46, -.37)
    elif key == 'mill':
        s.prop(valley._rick(), 477, 158, 12.97, -.25)
        s.prop(valley._rick(), 498, 157., 11.65, .67)
        s.prop(valley._barn(), 149, 149., 8.54, .338, -74)
        s.prop(harbour._dray(), 347, 164., 19., .6)
    elif key == 'pit':
        for x in (503, 519, 535):
            s.prop(colliery._hopper_car(), x, 164, 13., .123)
        s.prop(railway._water_column(), 177, 161., 12., 2.98)
    elif key == 'scope':
        s.prop(passland._derrick(), 484, 153., 14.15, 3.06)
        s.prop(passland._main_post(), 188, 145., 9.64, .283, -104)
        s.prop(harbour._dray(), 248, 164, 20., .335)
    elif key == 'exchange':
        s.prop(valley._market(), 172, 164., 17.9, -.284)
        s.prop(valley._market(), 536, 158., 15.3, .459)
        s.prop(harbour._dray(), 578, 162., 17.75, -.158)
        for x in (204, 501):
            s.prop(harbour._lamp(), x, 166, 22.2)


def camera(az, alt):
    towards = [sin(az)*cos(alt), sin(alt), cos(az)*cos(alt)]
    right = [cos(az), 0, -sin(az)]
    return np.column_stack((right, np.cross(right, towards), towards))


def raster(vertex, face, width, height):
    """Resolve visibility, batching triangles of similar projected area."""
    t = vertex[face]
    a, b, c = t[:, 0], t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
    det = b[:, 0]*c[:, 1]-b[:, 1]*c[:, 0]
    ij = np.maximum(np.floor(t[:, :, :2].min(axis=1)).astype(int), 0)
    extent = np.maximum(0, np.minimum(np.ceil(t[:, :, :2].max(axis=1)).astype(int),
                                      (width, height))-ij)
    area = extent[:, 0]*extent[:, 1]
    good = (area > 0) & (np.abs(det) > .0001)
    depth = np.full(width*height, -1e7)
    triangle = np.full(width*height, -1, dtype=np.int32)
    for step in range(int(area.max()).bit_length()):
        k = np.flatnonzero(good & (area >= 2**step) & (area < 2**(step+1)))
        size = max(1, 300000 >> step)
        for n in range(0, len(k), size):
            q = k[n:n+size, None]
            flat = np.arange(area[q].max())[None, :]
            x = ij[q, 0]+flat % extent[q, 0]
            y = ij[q, 1]+flat // extent[q, 0]
            dx, dy = x+.5-a[q, 0], y+.5-a[q, 1]
            u = (dx*c[q, 1]-dy*c[q, 0])/det[q]
            v = (dy*b[q, 0]-dx*b[q, 1])/det[q]
            inside = (flat < area[q]) & (u >= -1e-5) & (v >= -1e-5) & (u+v <= 1.00001)
            pixel = (y*width+x)[inside]
            z = (a[q, 2]+u*b[q, 2]+v*c[q, 2])[inside]
            np.maximum.at(depth, pixel, z)
            shown = z == depth[pixel]
            triangle[pixel[shown]] = np.broadcast_to(q, inside.shape)[inside][shown]
    return depth.reshape(height, width), triangle.reshape(height, width)


class Pen:
    """Keep ink weights in physical pixels of the 700 by 192 plate."""
    def __init__(self):
        self.marks = defaultdict(list)

    def draw(self, path, width=.5, ink=180):
        value = max(0, min(255, round(ink)))
        if value > 5:
            self.marks[(value, max(1, round(width*S)))].append(tuple(path))

    def stroke(self, x, y, u, v, width=.5, ink=180):
        self.draw(((x, y), (u, v)), width, ink)

    def render(self, canvas):
        d = ImageDraw.Draw(canvas)
        for (alpha, weight), paths in sorted(self.marks.items()):
            for path in paths:
                d.line([(round(x*S), round(y*S)) for x, y in path], fill=alpha, width=weight)

    def write(self, out):
        for (alpha, weight), paths in sorted(self.marks.items()):
            out.write(f'<path stroke-opacity="{alpha/255:.3f}" stroke-width="{weight/S:g}" d="')
            for p in paths:
                out.write('M'+' '.join(f'{a:.2f},{b:.2f}' for a, b in p))
            out.write('"/>\n')


def visible_edges(s, depth, pen):
    # Match edges by their *positions*, not indices. The modelling tools
    # deliberately split vertices for discontinuous normals and paint.
    face = s.face
    ends = np.column_stack((face.ravel(), np.roll(face, -1, axis=1).ravel()))
    a, b = np.sort(s.point_id[ends], axis=1).T.astype(np.int64)
    key = a*len(s.xyz)+b
    order = np.argsort(key, kind='stable')
    begin = np.flatnonzero(np.r_[True, np.diff(key[order]) != 0])
    i, j = order[begin], order[np.r_[begin[1:]-1, len(key)-1]]
    lone = i == j
    ni, nj = s.normal[i//3], s.normal[j//3]
    crease = np.sum(ni*nj, axis=1) < .938
    keep = lone | crease | (s.code[i//3] != s.code[j//3])
    pair = s.xyz[ends[i[keep]]]
    outline = lone[keep]
    start, delta = pair[:, 0], pair[:, 1]-pair[:, 0]
    length = np.hypot(delta[:, 0], delta[:, 1])
    use = length > .33
    start, delta, length = start[use], delta[use], length[use]
    outline = outline[use]
    count = np.maximum(1, np.ceil(length*S)).astype(int)
    edge = np.repeat(np.arange(len(count)), count)
    step = (np.arange(len(edge))-(np.cumsum(count)-count)[edge]+.5)/count[edge]
    x, y, z = (start[edge]+delta[edge]*step[:, None]).T
    col, row = np.clip((x*S).astype(int), 1, W*S-2), np.clip((y*S).astype(int), 1, H*S-2)
    near = ndi.minimum_filter(depth, size=3)
    visible = ((depth[row, col] < z+.185) | (near[row, col] < z+.066))
    active = np.flatnonzero(visible)
    changes = np.flatnonzero((np.diff(active) != 1) | (np.diff(edge[active]) != 0))+1
    lt, rt = active[np.r_[0, changes]], active[np.r_[changes-1, -1]]
    seg = edge[lt]
    t0, t1 = step[lt]-.5/count[seg], step[rt]+.5/count[seg]
    span = (t1-t0)*length[seg]
    p0 = start[seg]+t0[:, None]*delta[seg]
    p1 = start[seg]+t1[:, None]*delta[seg]
    middle = (lt+rt)//2
    silhouette = near[row[middle], col[middle]] < z[middle]-1.65
    for k in np.flatnonzero(span > .31):
        outer = silhouette[k]
        side = outline[seg[k]]
        x0, y0, _ = p0[k]
        x1, y1, _ = p1[k]
        ink = 241 if outer else (177 if side else 135)
        if 207. < x0 < 493.:
            ink *= 1.053
        if span[k] < 1.05:
            ink *= .68
        width = (.79 if outer else .46) if span[k] > 1.74 else .29
        pen.stroke(x0, y0, x1, y1, width, ink)


def exposure(s, depth, ids):
    lit = camera(-.972, .846)
    pos = s.world @ lit
    low = pos[:, :2].min(axis=0)
    sc = s.scale*3
    extent = np.ceil(np.ptp(pos[:, :2], axis=0)*sc+7).astype(int)
    pos[:, :2] = (pos[:, :2]-low)*sc+3
    shadow, _ = raster(pos, s.sun_mesh[s.sun_normals @ lit[:, 2] > .0001], *extent)
    row, col = np.nonzero(ids >= 0)
    n = ids[row, col]
    points = np.column_stack(((col+.5)/S, (row+.5)/S, depth[row, col]))
    ltx = ((points-s.pan)/s.scale) @ (s.camera.T @ lit)
    tx, ty = ((ltx[:, :2]-low)*sc+3).astype(int).T
    shade = shadow[ty, tx]-ltx[:, 2] > .58/s.scale
    illum = (s.normal @ lit[:, 2])[n]
    luma = np.clip(s.luma[n], .05, .95)
    wall = s.code[n]
    density = .32-.42*(luma-.36)-.308*illum+.178*shade
    density[np.isin(wall, (f.WINDOW, f.DARK_GLASS))] += .154
    density[np.isin(wall, (f.BEACON, f.LAMP))] *= .095
    density[np.isin(wall, (f.ROOF, f.SLATES))] += .100
    tone = np.zeros_like(depth)
    tone[row, col] = np.clip(density, .045, .91)
    return tone


def score(tone, pen, angle, spacing, floor, width, offset):
    """Trace parallel graver cuts. Clip them at the scene's voids and
    re-cut at a different angle on the dark side of cast shadows."""
    x, y = cos(angle), sin(angle)
    rows, cols = np.nonzero(tone > floor)
    if not len(rows):
        return
    u = (cols*x+rows*y)/S
    v = (rows*x-cols*y)/S
    stride = 1./S
    u = np.arange(u.min()-.25, u.max()+.25, stride)[None, :]
    v = np.arange(v.min()-spacing+offset, v.max()+spacing, spacing)[:, None]
    xx, yy = x*u-y*v, y*u+x*v
    col = np.clip((xx*S).astype(int), 0, W*S-1)
    row = np.clip((yy*S).astype(int), 0, H*S-1)
    grade = np.round(np.clip((tone[row, col]-floor)*10, 0, 5)).astype(int)
    runs = np.diff(np.pad(grade, ((0, 0), (1, 1))), axis=1)
    r, a = np.nonzero((runs[:, :-1] != 0) & (grade > 0))
    _, b = np.nonzero((runs[:, 1:] != 0) & (grade > 0))
    for i, j, k in zip(r, a, b):
        if k == j:
            continue
        ink = 71+32*grade[i, j]
        pen.stroke(xx[i, j], yy[i, j], xx[i, k], yy[i, k], width, ink)


def occlusion(file, ids):
    # The proof remains editable. One compact SVG knockout mask keeps all
    # the background pen strokes (including wires) behind the architecture.
    solid = ids >= 0
    rises = np.diff(np.pad(solid.astype('b'), ((0, 0), (1, 1))), axis=1)
    rows, a = np.nonzero(rises > 0)
    _, b = np.nonzero(rises < 0)
    file.write('<defs><mask id="void" maskUnits="userSpaceOnUse" x="0" y="0" '
               'width="700" height="192" stroke="none">'
               '<rect fill="white" width="700" height="192"/>'
               '<path fill="black" d="')
    for y, x, u in zip(rows, a, b):
        file.write(f'M{x/S:g} {y/S:g}H{u/S:g}v{1/S:g}H{x/S:g}Z')
    file.write('"/></mask></defs>\n')


def plate(key):
    s = compose(key)
    s.frame()
    neighbours(s, key)
    s.project()
    depth, ids = raster(s.xyz*[S, S, 1], s.face, W*S, H*S)
    tone = exposure(s, depth, ids)
    pen, bg, fg = Pen(), Pen(), Pen()
    visible_edges(s, depth, pen)
    for params in [(-1.053, 1.74, .056, .49, .1),
                   (.511, 1.874, .332, .47, .73),
                   (.092, 1.99, .581, .36, .49)]:
        score(tone, pen, *params)
    environment(key, s, ids, bg, fg)
    mask = Image.new('L', (W*S, H*S))
    bg.render(mask)
    mask.paste(0, mask=Image.fromarray(((ids >= 0)*255).astype('uint8')))
    pen.render(mask)
    fg.render(mask)
    img = Image.new('RGBA', (W*2, H*2), INK+(0,))
    alpha = mask.resize(img.size, Image.Resampling.LANCZOS)
    img.putalpha(alpha)
    large = Image.new('RGB', img.size, (233, 212, 172))
    large.paste(INK, (0, 0, *img.size), alpha)
    large.save(PROOF/(key+'-print.png'))
    img.save(PLATES/(key+'.png'), optimize=True)
    with open(PROOF/(key+'.svg'), 'w', encoding='utf-8') as file:
        file.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
                   'fill="none" stroke="#342517" stroke-linecap="round">\n')
        occlusion(file, ids)
        file.write('<g mask="url(#void)">\n')
        bg.write(file)
        file.write('</g>\n')
        pen.write(file)
        fg.write(file)
        file.write('</svg>\n')
    return img


def _fade(x, half=310):
    t = max(0., min(1., (half-abs(x-W*.5))/107.))
    return t*t*(3.-2*t)


def ground(key, ids, pen, rng):
    # Marry all the objects to one plane of broken burin lines. Shortest,
    # darkest cuts sit directly at the feet, then break out into stipples.
    cols = np.arange(W)
    y = ((np.arange(H*S)[:, None]+.5)*(ids >= 0)).max(axis=0).reshape(W, S).max(axis=1)/S
    shuffled = list(cols[y > 132])
    rng.shuffle(shuffled)
    for i in shuffled:
        material = .54 if key == 'dome' and (i < 250 or i > 517) else 1.
        for j in range(4):
            xx = i+rng.uniform(-1., 1.)
            yy = min(y[i]+rng.expovariate(.57), 183.)
            leng = rng.uniform(1.5, 12.)
            w = rng.choice((.29, .4, .57, .65))
            val = rng.uniform(81, 196)*material
            pen.stroke(xx-1.3, yy, xx+leng, yy+rng.uniform(-.37, .37), w, val)
    level = 164 if key != 'dome' else 160
    for j in range(650):
        x = rng.uniform(33, 654)
        y = level+rng.gauss(0, 7.2)
        amt = _fade(x)*max(0., 1.-abs(y-level)/23.)
        if amt < .052:
            continue
        length = rng.triangular(1., 59., 4.)*amt
        y += sin(x*.032)*1.26
        point = y+rng.uniform(-.456, .434)
        pen.draw([(x, y), (x+length*.6, point), (x+length, y+rng.uniform(-.39, .36))],
                 rng.choice((.25, .35, .53, .56)), rng.uniform(47, 157)*amt)
    for i in range(1140):
        x = rng.uniform(51, 644)
        y = level+rng.gauss(3, 9.)
        amt = _fade(x)*max(0., 1.-abs(y-level)/23.)
        if amt < .1:
            continue
        dx = rng.uniform(.2, 2.2)
        pen.stroke(x, y, x+dx, y+rng.uniform(-.56, .48), rng.choice((.45, .62, .75)), 154*amt)
    for j in range(24):
        x = rng.uniform(73, 623)
        y = rng.uniform(171, 183)
        size = rng.uniform(2., 5.)
        a = _fade(x)*.818
        pen.draw([(x, y), (x+size*.27, y-size*.36), (x+size*.72, y-size*.26), (x+size, y),
                  (x+size*.36, y+.29), (x, y)], .43, 152*a)


def line_ridge(pen, rng, knots, value=116., snow=False):
    """An uneven horizon with hatched runs entering the gullies."""
    line = [knots[0]]
    def step(p, q, noise):
        x, y = p
        u, v = q
        if u-x <= 1.74:
            line.append(q)
            return
        middle = ((x+u)*.5, (y+v)*.5+rng.gauss(0., noise))
        step(p, middle, noise*.683)
        step(middle, q, noise*.683)
    for p, q in zip(knots, knots[1:]):
        step(p, q, (q[0]-p[0])**.5*(.43 if snow else .334))
    for idx, ((x, y), (u, v)) in enumerate(zip(line, line[1:])):
        opacity = value*_fade(x)
        if opacity < 5:
            continue
        if rng.random() < .917:
            pen.stroke(x, y, u, v, .394 if snow else .371, opacity*1.28)
        k = min(idx+6, len(line)-1)
        slope = (line[k][1]-y)/(line[k][0]-x)
        dx = -1 if slope < -.11 else 1
        cut = rng.uniform(5., 23.)*(.96 if slope > -.113 else .46)
        if snow:
            cut *= 2.1
        if rng.random() < .76:
            t = .279 if not snow else .53
            a = opacity*(.88 if slope > 0 else .407)
            pen.draw([(x, y+.206), (x+dx*cut*t*.5, y+cut*.478),
                      (x+dx*cut*t+rng.uniform(-1.27, 1.48), y+cut)], rng.choice((.36, .51)), a)
        if snow and rng.random() < .117:
            for n in range(rng.randrange(3, 8)):
                nx, ny = x+n*1.61, y+n*.37+1.26
                pen.stroke(nx, ny, nx+.46*cut, ny+cut*.86, .396, opacity*.51)


def fir(pen, rng, x, y, h, strength):
    blend = _fade(x)*strength
    if blend < 7:
        return
    lean = rng.uniform(-.046, .046)
    pen.stroke(x, y, x+lean*h, y-h, .83, blend)
    pen.stroke(x+.76, y, x+.19+lean*h, y-.82*h, .42, blend*.76)
    density = max(13, int(h*.87))
    for q in range(density):
        d = (q+.4)/density
        crown = h*(.04+d*.815)
        width = h*(.017+.165*d**.727)*rng.uniform(.4, 1.13)
        y0 = y-h+crown
        x0 = x+(h-crown)*lean
        dx = width if q%2 else -width
        drop = h*(.016+d*.045)*rng.uniform(.54, 1.54)
        a = blend*rng.uniform(.53, 1.)
        pen.draw([(x0, y0), (x0+.42*dx, y0+drop*.75), (x0+dx, y0+drop*.963)],
                 .456 if d < .41 else .65, a)
        for j in range(int(width*.83)+1):
            t = rng.random()
            px = x0+dx*t
            py = y0+drop*t**.73
            pen.stroke(px, py, px+dx*.24, py+rng.uniform(-.63, 1.764), .465, a*.838)


def elm(pen, rng, x, y, h, strength, slim=.33):
    """Jointed branches under individually scored clusters of leaves."""
    ink = strength*_fade(x)
    lean = rng.uniform(-.081, .081)
    pen.draw([(x, y), (x+h*lean*.17, y-h*.21), (x+h*lean, y-h*.62)],
             max(.78, .028*h), ink)
    pen.draw([(x+1.41, y), (x+h*lean*.17+1.09, y-h*.21), (x+h*lean+.29, y-h*.62)],
             .42, ink*.81)
    # Crowns are deliberately asymmetric. Lower limbs sweep outward while
    # the leaders rise almost vertically at the tip.
    for j in range(13):
        t = (j+rng.random())/13.
        side = 1 if j%2 else -1
        height = .47+.468*t+rng.uniform(-.074, .058)
        spread = slim*(.136+.69*sin(pi*t*.79+.32))*(1.-t**4)
        root = .28+.275*t+rng.uniform(-.077, .064)
        x0, y0 = x+lean*h*(root/.61)**1.35, y-h*root
        ex = x+lean*h+side*h*spread*rng.uniform(.57, 1.077)
        ey = y-h*height
        m = ((x0+ex)*.5+rng.uniform(-.02,.02)*h, y0*.604+ey*.396)
        pen.draw([(x0, y0), m, (ex, ey)], .67 if t < .42 else .477,
                 ink*rng.uniform(.643, .88))
        for i in range(4):
            radius = rng.uniform(.061, .115)*h
            u = ex+rng.uniform(-.263, .263)*h*slim
            v = ey+rng.uniform(-.075, .098)*h
            pen.stroke(m[0]*.5+ex*.5, m[1]*.5+ey*.5, u, v, .367, ink*.675)
            for k in range(int(radius*3.)+2):
                dx, dy = rng.uniform(-radius, radius), rng.uniform(-radius, radius)
                if dx*dx+dy*dy > radius*radius:
                    continue
                px, py = u+dx*min(slim*4.23, 1.32), v+dy
                a = rng.uniform(.72, 2.7)
                val = ink*rng.uniform(.45, .96)*(.83+.211*dy/radius)
                pen.draw([(px, py), (px+.29*a, py-.42*a), (px+.75*a, py-.206*a),
                          (px+1.13*a, py-.46*a)], rng.choice((.33, .485, .65, .79)), val)
                if dy > 0 and rng.random() < .43:
                    pen.stroke(px+.75*a, py, px, py+.687*a, .42, val)


def grass(pen, rng, x, y, radius, height):
    val = _fade(x)
    for _ in range(int(radius*3.5)):
        dx = rng.uniform(-1, 1)
        dy = rng.uniform(-1, 1)
        h = height*(.28+.72*(1.-dx*dx))*rng.uniform(.33, 1.15)
        u = x+dx*radius
        v = y+dy*1.68
        lean = (dx*.49+rng.uniform(-.536, .762))*h
        pen.draw([(u, v), (u+lean*.42, v-h*.639), (u+lean, v-h)],
                 rng.choice((.3, .5, .56, .67)), rng.uniform(74, 206)*val)


def sky(pen, rng, x, y, w, h, direction, value):
    """Wind-swept, open linework with broken, finely stippled edges."""
    for j in range(13):
        t = j/12.
        x0 = x+direction*(w*t**1.42)
        y0 = y-h*(.741*t**.59+.17*sin(pi*t)) + rng.uniform(-1.43, 1.434)
        a = (.079+.262*t)*w
        b = (.117+.257*t)*h
        start = rng.uniform(-2.88, -2.04)
        end = rng.uniform(-.619, .35)
        strength = value*(1.-.74*t)
        if j%2 or j < 3:
            path = []
            for k in range(16):
                u = start+(end-start)*k/15
                path.append((x0+direction*(a*cos(u)*.534+a*.051*sin(11*u)),
                             max(5.4, y0+b*sin(u)+b*.086*cos(7*u))))
            pen.draw(path, .47, strength*.71)
        for _ in range(13):
            px = x0+rng.uniform(-a, a)*.55
            py = y0+rng.uniform(-b, b)
            length = rng.uniform(.081, .795)*a
            if py > 5.88:
                pen.stroke(px, py, px+length*direction, max(4.95, py-rng.uniform(-.048, .132)*length),
                           rng.choice((.265, .35, .496)), strength*rng.uniform(.21, .726))
        for _ in range(19):
            px = x0+rng.gauss(0., a*.43)
            py = y0+rng.gauss(0., b*.746)
            if py > 4.9:
                pen.stroke(px, py, px+.664, py-.237, .51, strength*.61)


def crossarms(pen, x, y, h, amt):
    x1 = x+.877
    pen.draw([(x-1, y), (x1-.7, y-h), (x1+.529, y-h-.469), (x+1.38, y)], .673, amt)
    pen.stroke(x+.664, y, x1+.13, y-h+.145, .46, amt*.89)
    for i in (0., 6.62):
        x0 = x1-.118*i
        y0 = y-h+3.44+i
        pen.stroke(x0-8.44, y0, x0+8.29, y0, .879, amt)
        pen.stroke(x0-8.15, y0+1.1, x0+8.26, y0+1.1, .502, amt)
        for d in (-7.62, -4.3, 4.15, 7.59):
            pen.stroke(x0+d, y0, x0+d, y0-2.246, .88, amt)
            pen.stroke(x0+d-.692, y0-1.853, x0+d+.623, y0-1.854, .675, amt)


def telegraph(pen, poles, amt):
    for x, y, high in poles:
        if high:
            crossarms(pen, x, y, high, _fade(x)*amt)
    for (x, y, h), (u, v, k) in zip(poles, poles[1:]):
        for trail in (1.692, 8.1):
            pts = []
            for i in range(29):
                t = i/28.
                x0 = x+(u-x)*t
                y0 = y-h+(v-k-y+h)*t+trail+(u-x)*.362*t*(1-t)
                pts.append((x0, y0))
            for i in range(28):
                pen.draw(pts[i:i+2], .56, amt*.732*_fade(pts[i][0]))


def fence(pen, x0, y0, x1, y1, h, n, value):
    pen.stroke(x0, y0-h*.79, x1, y1-h*.79, .76, value)
    pen.stroke(x0, y0-h*.337, x1, y1-h*.337, .584, value)
    for i in range(n+1):
        x = x0+(x1-x0)*i/n
        y = y0+(y1-y0)*i/n
        pen.stroke(x, y, x+.44*sin(x), y-h, 1.05, value*_fade(x))
        pen.stroke(x+.99, y, x+1.+.43*sin(x), y-h, .52, value*.666*_fade(x))


def rail(pen, x0, y0, x1, y1, n):
    for d in (0., 1.58, 4.79, 5.49):
        pen.stroke(x0, y0+d, x1, y1+d, .736 if d < 2. else .5, 197 if d < 2. else 137)
    for j in range(n):
        x = x0+(x1-x0)*j/n
        y = y0+(y1-y0)*j/n
        pen.stroke(x, y-1.1, x+3.35, y+7.84, .7, 137)
        pen.stroke(x+1.77, y-1.1, x+5.04, y+7.84, .586, 129)


def environment(key, s, ids, bg, fg):
    rng = random.Random(977+13*TITLES.index(key))
    ground(key, ids, bg, rng)
    if key == 'station':
        line_ridge(bg, rng, [(54, 153), (156, 125), (224, 138), (310, 118), (463, 137),
                             (525, 131), (604, 139), (671, 153)], 74)
        telegraph(bg, [(42, 125, 0), (116, 155, 54), (183, 154, 78), (285, 94, 0)], 196)
        sky(bg, rng, 469, 126, 123, 51, 1, 133)
        rail(bg, 437, 162, 615, 158.64, 27)
        fence(bg, 89, 160, 264, 162, 10.4, 11, 139)
        for x, y, h in [(242, 155, 43), (133, 155, 29), (605, 157, 56)]:
            elm(bg, rng, x, y, h, 142)
    elif key == 'dome':
        line_ridge(bg, rng, [(58, 145), (129, 122), (156, 130), (203, 111),
                             (329, 133), (450, 141), (550, 109), (629, 143)], 66)
        sky(bg, rng, 172, 108, 85, 26, -1, 128)
        fence(bg, 236, 163, 463, 165, 14.42, 18, 181)
        for y, w in [(151, .64), (153, 1.09), (159, .83), (161, .65)]:
            bg.stroke(425, y, 514, y, w, 181)
        for x in range(445, 520, 9):
            bg.stroke(x, 151, x+.62, 165, 1.27, 174)
        for i in range(178):
            x = rng.uniform(77, 622)
            y = rng.uniform(143., 169.)
            bg.stroke(x, y, x+rng.uniform(7, 55), y+rng.uniform(-.43, .41), .432, 96*_fade(x))
        for x, y, rr in [(223, 71, 5), (239, 66, 3.2), (194, 87, 3.8), (503, 43, 4.5)]:
            bg.draw([(x-rr,y-.12*rr), (x-.35*rr,y-.226*rr), (x,y+.24*rr),
                     (x+.319*rr,y-.11*rr), (x+rr,y-.274*rr)], .651, 176)
    elif key == 'works':
        line_ridge(bg, rng, [(55, 152), (187, 127), (254, 140), (378, 132),
                             (502, 106), (587, 127), (658, 144)], 82)
        for n, xyz in enumerate(s.steam):
            x, y = s.xy(xyz)
            sky(bg, rng, x, y+1, 152-37*n, 24+7*n, 1, 172)
        rail(bg, 423, 162., 626, 158., 28)
        fence(bg, 97, 164, 281, 165, 11.86, 11, 152)
        telegraph(bg, [(404, 106, 0), (449, 154, 69), (579, 154, 46), (652, 127, 0)], 165)
    elif key == 'mill':
        line_ridge(bg, rng, [(62, 156), (164, 109), (229, 128), (340, 114), (473, 137),
                             (550, 94), (602, 127), (644, 148)], 77)
        line_ridge(bg, rng, [(76, 151), (194, 141), (241, 152), (331, 145), (482, 120),
                             (555, 142), (646, 151)], 86)
        fence(bg, 406, 160, 606, 147, 13.5, 11, 149)
        fence(bg, 121, 156, 236, 150, 9.4, 9, 137)
        for x, y, h, w in [(185, 152, 45, .15), (205, 155, 67, .16), (223, 154, 53, .17),
                           (526, 151, 73, .195), (547, 149, 63, .23), (587, 147, 27, .45)]:
            elm(bg, rng, x, y, h, 153, w)
        for j in range(155):
            x = rng.uniform(86, 306)
            y = rng.uniform(165.5, 184.)
            fg.stroke(x, y, x+rng.uniform(3.13, 30.4), y+rng.uniform(-.8, .34),
                      rng.choice((.39, .46, .635)), rng.uniform(58, 164)*_fade(x))
        for x, y, r, h in [(118, 158, 19, 16), (198, 159, 18, 17), (300, 169, 11, 11),
                           (414, 163, 12, 13), (560, 156, 25, 16)]:
            grass(fg, rng, x, y, r, h)
    elif key == 'pit':
        line_ridge(bg, rng, [(51, 154), (154, 92), (188, 102), (215, 78), (348, 131),
                             (452, 117), (530, 82), (674, 152)], 81, True)
        x, y = s.xy(s.steam[0])
        sky(bg, rng, x, y, 124, 23, -1, 154)
        for a, b in ((91, 224), (410, 604)):
            for q in range(24):
                x = rng.uniform(a, b)
                y = rng.uniform(147, 157)
                fir(bg, rng, x, y, rng.uniform(22, 58)*_fade(x), rng.uniform(83, 157))
        rail(bg, 450, 165., 605, 163., 26)
        fence(bg, 96, 163., 210, 162., 11.28, 9, 169)
        fence(bg, 386, 106., 463, 106., 9.24, 10, 173)
        for dy in (0., 4.2, 7.36):
            bg.stroke(389, 106+dy, 469, 106+dy, .82, 202)
        for i in range(7):
            x = 394+i*9
            bg.stroke(x, 106, x+9, 113, .84, 182)
            bg.stroke(x, 113, x+9, 106, .62, 171)
    elif key == 'scope':
        line_ridge(bg, rng, [(51, 142), (120, 81), (138, 95), (201, 41), (264, 83),
                             (356, 123), (434, 72), (467, 89), (523, 32), (617, 121), (655, 139)], 95, True)
        line_ridge(bg, rng, [(77, 152), (168, 98), (232, 112), (297, 84), (401, 130),
                             (459, 96), (518, 117), (548, 90), (616, 142)], 102, True)
        for a, b in ((92, 158), (225, 288), (502, 614)):
            for q in range(12):
                x = rng.uniform(a, b)
                y = rng.uniform(143, 156)
                fir(bg, rng, x, y, rng.uniform(24, 65), rng.uniform(112, 173))
        for x, h in [(138, 63), (246, 78), (523, 86), (548, 49), (578, 58)]:
            fir(bg, rng, x, 158, h, 184)
        fence(bg, 381, 163, 594, 152, 13.73, 17, 153)
        fence(bg, 106, 151, 273, 162, 11.15, 14, 178)
    elif key == 'exchange':
        line_ridge(bg, rng, [(43, 156), (164, 126), (277, 146), (372, 119),
                             (459, 145), (550, 136), (659, 152)], 58)
        for x, y, h, b in [(111, 153, 48, .354), (150, 151, 79, .47), (181, 155, 46, .396),
                           (509, 155, 66, .39), (538, 151, 57, .427), (595, 156, 47, .421)]:
            elm(bg, rng, x, y, h, 174, b)
        for x0, x1 in ((96, 233), (453, 613)):
            fence(bg, x0, 158, x1, 158, 13.4, 11, 144)
            for x in range(x0, x1, 3):
                bg.stroke(x, 158., x, 147., .563, 128*_fade(x))
        for i in range(7):
            y = 165+.316*i*i
            for j in range(7):
                x = rng.uniform(136., 531.)
                bg.stroke(x, y, x+rng.uniform(17, 86), y+rng.uniform(-.18, .19),
                          .469, 104*_fade(x))



def main(keys):
    PROOF.mkdir(parents=True, exist_ok=True)
    PLATES.mkdir(parents=True, exist_ok=True)
    paper = (233, 212, 172)
    proof = Image.new('RGB', (W, H*len(keys)), paper)
    small = Image.new('RGB', (W//2, H//2*len(keys)), paper)
    for row, key in enumerate(keys):
        start = time.monotonic()
        img = plate(key)
        for leaf, factor in ((proof, 1), (small, 2)):
            alpha = img.getchannel('A').resize((W//factor, H//factor), Image.Resampling.LANCZOS)
            leaf.paste(INK, (0, row*(H//factor), W//factor, (row+1)*(H//factor)), alpha)
        print(key, img.getbbox(), round(time.monotonic()-start, 2), 's', flush=True)
    for name, img in (('preview', proof), ('small', small)):
        img.save(PROOF/(name+'.png'))


if __name__ == '__main__':
    main(sys.argv[1:] or TITLES)
