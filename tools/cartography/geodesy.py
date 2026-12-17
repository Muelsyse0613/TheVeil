"""Reference geography shared by both engraved sheets. No random territory."""

import json
from math import sin, pi, tau, ceil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from shapely import Polygon, Point, union_all

ROOT = Path(__file__).resolve().parents[2]
CHART = json.loads((ROOT / 'data/Tianmu_Atlas_02.json').read_text())
SCRATCH = ROOT / '.work/south/chart'
OUTPUT = ROOT / 'art/atlas02'
W, H = CHART['canvas']
R = 4
EXTENT = (0, 0, W, H)
SHEET = (366, 246, 834, 642)
# Rim width, crest height. Each line is a structural fold, not a summit chain.
RIDGES = (
    (45, 15), (32, 11), (38, 16), (19, 8), (32, 11),
    (42, 20), (29, 11), (57, 24), (34, 16), (36, 11),
    (23, 10), (34, 15), (29, 8), (35, 13), (25, 11), (28, 13),
    (17, 6), (25, 15), (26, 19), (26, 17), (14, 9), (17, 9)
)
BASINS = [
    # A few smaller spurs join, but do not replace, the supplied spines.
    (21, 10, [(287, 204), (293, 181), (316, 163)]),
    (19, 7, [(215, 166), (212, 145), (204, 131)]),
    (20, 9, [(340, 95), (328, 106), (315, 142)]),
    (18, 9, [(234, 350), (245, 370), (283, 411)]),
    (18, 8, [(193, 378), (202, 390), (218, 427)]),
    (21, 9, [(170, 354), (198, 338)]),
    (31, 10, [(296, 334), (335, 322), (375, 340)]),
    (19, 6, [(291, 433), (283, 466), (289, 474)]),
    (22, 9, [(377, 469), (354, 482), (327, 499)]),
    (10, 5, [(302, 414), (318, 434), (346, 449)]),
    (22, 8, [(345, 548), (378, 539), (412, 555)]),
    (16, 9, [(532, 636), (521, 663)]),
    (24, 11, [(665, 618), (674, 649), (706, 672)]),
    (14, 7, [(925, 684), (948, 689), (982, 714)]),
    (17, 8, [(107, 577), (136, 605)]),
    (24, 13, [(382, 382), (425, 369), (464, 367)]),
    (17, 7, [(434, 317), (431, 336), (459, 350)]),
    (14, 5, [(451, 438), (464, 420), (473, 394)]),
    (18, 7, [(512, 310), (525, 326), (537, 347)]),
    (23, 12, [(583, 252), (557, 286), (576, 320), (597, 339)]),
    (17, 8, [(588, 313), (557, 355), (552, 375)]),
    (15, 5, [(520, 399), (525, 416), (510, 428)]),
    (15, 6, [(502, 514), (486, 505), (467, 497)]),
    (17, 8, [(666, 337), (691, 296), (684, 265)]),
    (17, 7, [(691, 341), (728, 341), (749, 359)]),
    (14, 9, [(706, 379), (679, 394), (661, 402)]),
    (16, 9, [(597, 407), (625, 399), (648, 397)]),
    (13, 7, [(597, 408), (596, 430), (610, 442)]),
    (13, 9, [(683, 429), (653, 431), (640, 427)]),
    (12, 5, [(571, 461), (587, 477), (597, 481)]),
    (17, 6, [(647, 482), (665, 472), (678, 469)]),
    (15, 7, [(635, 497), (646, 507), (672, 514)]),
    (15, 5, [(760, 450), (750, 469), (743, 481)]),
    (21, 8, [(765, 493), (738, 517), (739, 543)]),
    (31, 13, [(775, 312), (774, 379), (804, 418)]),
    (44, 17, [(672, 152), (642, 151), (600, 208)]),
    (17, 8, [(716, 137), (725, 165), (759, 174)]),
    (12, 8, [(749, 151), (769, 100)]),
    (26, 12, [(799, 136), (830, 171), (886, 179)]),
    (26, 11, [(905, 484), (975, 480), (1014, 491)]),
    (12, 6, [(1051, 223), (1083, 213), (1119, 236)]),
    (23, 7, [(995, 317), (1008, 351), (1025, 359)]),
    (21, 8, [(932, 292), (949, 335), (971, 363)]),
    (14, 6, [(901, 569), (900, 538), (920, 509)]),
    (13, 7, [(1060, 416), (1053, 448)]),
]
# Radius at mouth in chart units. Tiny screen derivatives are widened in the
# general sheet; the close sheet shows the width of each arm.
MOUTHS = [1.87, 1.09, 1.03, .42, 1.27, 1.41, .74, 1.09, .87, .48, .76, .54,
          1.23, 1.26, .94, .54, .57, 1.26, 1.23]
TRIBUTARIES = [
    (.68, [(430, 340), (455, 373), (452, 391), (473, 398), (489, 416), (480, 431)]),
    (.52, [(493, 342), (498, 369), (508, 387)]),
    (.34, [(463, 487), (477, 467), (489, 451)]),
    (.41, [(579, 346), (564, 356), (574, 381), (566, 408)]),
    (.43, [(629, 412), (615, 402), (592, 388)]),
    (.38, [(628, 451), (615, 466), (604, 483), (578, 490), (564, 506)]),
    (.44, [(677, 434), (659, 461), (649, 470), (655, 500), (665, 530), (665, 546)]),
    (.4, [(724, 465), (734, 444), (725, 436)]),
    (.45, [(780, 414), (760, 406), (735, 416), (710, 412)]),
    (.41, [(722, 353), (709, 362), (693, 376), (710, 412)]),
    (.43, [(675, 291), (644, 286), (631, 306), (643, 326)]),
    (.58, [(623, 264), (603, 299), (558, 291), (551, 315)]),
    (.83, [(388, 404), (412, 411), (425, 444), (415, 476), (426, 516), (447, 545), (450, 578)]),
    (.43, [(463, 491), (462, 508), (473, 525), (478, 556)]),
    (.54, [(603, 319), (544, 339), (534, 343)]),
    (.57, [(367, 263), (373, 287), (349, 309), (341, 313)]),
    (.74, [(326, 420), (284, 417), (274, 427), (248, 429)]),
    (.41, [(492, 112), (500, 155), (476, 155), (490, 184)]),
    (.53, [(740, 278), (782, 301), (810, 320), (806, 349), (825, 365)]),
    (.94, [(835, 490), (863, 489), (876, 462), (903, 429)]),
    (.79, [(925, 311), (909, 276), (935, 258), (959, 255)]),
    (.54, [(824, 331), (860, 339), (875, 373), (897, 373)]),
    (.75, [(621, 73), (603, 100), (577, 103), (574, 102)]),
    (.57, [(402, 256), (418, 228), (413, 202), (408, 184)]),
    (.85, [(214, 196), (216, 165), (190, 156), (171, 128), (140, 123)]),
    (.46, [(116, 289), (135, 321), (103, 348), (78, 353), (76, 349)]),
    (.53, [(761, 146), (791, 153), (820, 189), (816, 221)]),
    (.41, [(934, 199), (925, 209), (939, 232), (959, 255)]),
    (.75, [(1005, 298), (1041, 257)]),
    (.75, [(1003, 464), (989, 427), (969, 432), (953, 450)]),
    (.52, [(1002, 485), (992, 517), (968, 534), (962, 557)]),
    (.52, [(689, 626), (699, 638), (721, 658), (735, 682)]),
    (.55, [(495, 95), (500, 92)]),
    (.56, [(338, 129), (337, 126)]),
    (.69, [(1103, 274), (1107, 278), (1106, 285)]),
    (.71, [(1011, 455), (1010, 460)]),
    (.71, [(116, 464), (108, 466)]),
    (.52, [(573, 155), (568, 153), (559, 155)]),
    (.52, [(882, 396), (878, 396)]),
]


def sounding(raw, i):
    """Exactly registered to Plate.river; cubic tangent and damped meander."""
    seq = [complex(*p) for p in raw]
    path = []
    for j, (a, b) in enumerate(zip(seq, seq[1:])):
        u = (b-seq[max(0,j-1)])*.5
        v = (seq[min(j+2,len(seq)-1)]-a)*.5
        d = b-a
        n = d*1j/abs(d)*min(3.2,abs(d)*.115)
        ph = 1.72*j + 2.64*i + .41
        count = ceil(abs(d)*2.1)
        for k in range(count):
            t = k / count
            bend = sin(tau*t+ph) + .34*sin(4.8*pi*t+ph*.87) + .13*sin(9.9*pi*t-ph)
            q = a+d*(t*t*(3-2*t)) + t*(1-t)*(u*(1-t)-v*t)
            path.append(q+n*(sin(t*pi)**2*bend))
    path.append(seq[-1])
    return np.array([(z.real,z.imag) for z in path])


def channels():
    s = []
    for i, (width,r) in enumerate(list(zip(MOUTHS,CHART['rivers']))+TRIBUTARIES):
        p = sounding(r, i)
        f = np.hstack(([0],np.hypot(*np.diff(p,axis=0).T).cumsum()))
        t = f/max(f)
        w = width*(.22 + .78*t**.88)
        if i in (12,16,17,18) or i>=len(CHART['rivers'])+32:w = width*(.76+.24*t)
        if i==0:w *= .80 + .15*t + .08*(t>.72) + .06*(t>.9)
        w *= 1. + .105*np.cos(f*.343) + .042*np.sin(f*1.312)
        points = np.column_stack((p,w))
        s.append(np.column_stack((points[:-1],points[1:])))
    return np.vstack(s).astype(np.float32)


def ridges():
    segs = []
    for width,height,line in [(w,h,q) for (w,h),q in zip(RIDGES,CHART['ridges'])]+BASINS:
        for a,b in zip(line,line[1:]):
            segs.append((*a,*b,width,height))
    return np.array(segs,np.float32)


def ground():
    land = Image.new('L', (W*R,H*R),0)
    ink = ImageDraw.Draw(land)
    for poly in [CHART['mainland']]+CHART['islands']:
        ink.polygon([(round(x*R),round(y*R)) for x,y in poly],255)
    for poly in CHART['lakes']:
        ink.polygon([(round(x*R),round(y*R)) for x,y in poly],0)
    return np.array(land)


def proofs():
    geometry = Polygon(CHART['mainland'],CHART['lakes'])
    interior = []
    for row in CHART['regions']:
        poly = Polygon(row['boundary'])
        assert poly.is_valid and poly.contains(Point(row['anchor'])) and geometry.covers(poly)
        interior.append(poly)
    merged = union_all(interior)
    assert abs(merged.area-sum(p.area for p in interior))<1.e-6
    assert merged.symmetric_difference(Polygon(CHART['south_02'])).area < 1e-6
    assert len(RIDGES)==len(CHART['ridges']) and len(MOUTHS)==len(CHART['rivers'])
    for i, section in enumerate(CHART['rivers']):
        q = sounding(section, i)
        for node in section:assert np.any(np.all(q==node,axis=1))
    print('Chart profiles registered',len(interior),'regions',len(CHART['rivers']),'watercourses',flush=True)


if __name__=='__main__':
    proofs()
