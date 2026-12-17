"""Original optical marks for the Academy. Paths are in punched points.

The ten small pictograms share the same stroke weight and use negative
space instead of coloured parts. No font or external file is required.
"""
from math import sin, cos, pi
from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / 'art' / 'meridian'
DEST.mkdir(parents=True, exist_ok=True)


def write(name, width, height, art, scale=4):
    xml = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * scale}" height="{height * scale}" viewBox="0 0 {width} {height}">'
    (DEST / f'{name}.svg').write_text(xml + '\n' + art + '\n</svg>\n', encoding='utf-8')


def path(d, wt=2, ink='white', fill='none'):
    return f'<path stroke-linecap="round" stroke-linejoin="round" stroke-width="{wt}" stroke="{ink}" fill="{fill}" d="{d}"/>\n'


def cut(d, colour='white'):
    return path(d, 0, 'none', colour)


def circle(x, y, r, wt=2, fill='none'):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" stroke="white" stroke-width="{wt}" fill="{fill}"/>\n'


def dot(x, y, r):
    return circle(x, y, r, 0, 'white')


def turned(a, b, deg, art):
    return f'<g transform="translate({a} {b}) rotate({deg})">{art}</g>\n'


def star(x, y, r):
    d = ''
    for i in range(8):
        a = pi * i / 4
        scale = r * (.265 if i % 2 else 1.)
        d += (' L' if i else 'M') + f'{x + scale * cos(a):.3f} {y + scale * sin(a):.3f}'
    return cut(d + 'Z')


def punches():
    # Double observatory, opening shutters, and a triangulated fix.
    def dome(cx, cy):
        return turned(cx, cy, 0,
            path('M-12 0A12 12 0 0 1 12 0 M-13 3H13M-10 7V16H10V7M0 -12Q-6 -7 -5 0', 2.9) +
            cut('M-3 17V10a3 3 0 0 1 6 0V17Z'))
    joint = dome(18, 37) + dome(46, 37) + star(32, 12, 9) + path('M15 20L24 15M40 15L49 20', 2.)
    # Semaphore arm, code lamps and the ladder.
    block = path('M13 55H51M26 32V55M37 31V55M26 47H37M26 39H37M13 37L43 7L52 16L22 46Z', 3)
    block += cut('M39 10L48 19L41 26L32 17ZM26 23L35 32L22 45L13 36Z')
    block += circle(13, 15, 5, 2.7) + dot(13, 15, 1.6)
    # Bed, stepped spindle, drive belt, centres, tool post and carriage wheel.
    lathe = path('M5 39H59M8 44H56M11 47V55M52 47V55M7 34V18H18V34M21 23V31M25 24V30M27 27H42M45 34V23H54V34M55 28H60', 3.2)
    lathe += path('M5 55H17M46 55H58M30 33H40M49 18H54M10 13V9H19V13', 2.6)
    lathe += circle(34, 50, 6, 2.3) + dot(34, 50, 2)
    # Roof vents and an inner chamber. Leave a wide band of shadow in the walls.
    insulate = path('M4 29L32 8L60 29M8 55H56M12 50V30L32 15L52 30V50M24 50V32H40V50', 3.4)
    insulate += cut('M16 32H20V50H16ZM44 32H48V50H44ZM28 35H36V48H28Z')
    insulate += circle(32, 25, 2.2, 2.) + path('M47 7V14M53 7V18', 2.4)
    # A meridian quadrant with a single bright transit.
    eph = circle(28, 29, 20, 2.9) + turned(28, 29, -38, '<ellipse rx="27" ry="7.8" stroke="white" stroke-width="2.65" fill="none"/>')
    eph += path('M23 49L18 56H39L33 49M8 8L14 14M42 43L48 49', 3)
    eph += dot(27, 28, 4) + star(52, 11, 10) + star(48, 54, 4.5)
    clock = circle(32, 36, 21, 3) + circle(32, 7, 4.7, 2.5) + path('M17 14L12 18M47 14L52 18M28 13H36', 3.25)
    for j in range(12):
        clock += turned(32, 36, j * 30, path('M0 -16.5V-14.2' if j % 3 == 0 else 'M0 -16V-15.5', 2.))
    clock += dot(32, 36, 3) + path('M23 30L32 36L40 27', 3.6)
    gauge = turned(32, 32, 44,
        path('M-6 -28H-13L-22 -21V-19H9L17 -24H-2V27H3V-19M-7 -10H-22L-15 -3H6L8 -9H-7V-14H-2', 2.8) +
        path('M8 1H15M8 7H12M8 13H15M8 19H12', 2.4))
    vent = circle(32, 32, 25, 2.5) + dot(32, 32, 4)
    for j in range(5):
        vent += turned(32, 32, j * 72, cut('M-3 -6C-16 -19 -1 -25 9 -19Q17 -15 6 -12Q1 -10 2 -6Z'))
    # A wooden plate camera with rails, folding bellows and a field tripod.
    camera = path('M7 8H14V39H7ZM6 42H58M18 15L38 20V30L18 35ZM40 16H46V39H40Z', 3.2)
    camera += cut('M48 19H56V16H60V33H56V30H48ZM27 45H39L49 60H44L34 48V60H30V48L20 60H16Z')
    camera += path('M21 16V33M27 17V32M33 18V31M8 4H14', 2.4)
    wire = path('M23 8H34L37 57H20ZM15 57H42M12 19H49M12 33H48M18 12V19M42 12V19M18 26V33M42 26V33', 3.1)
    wire += path('M44 15Q54 9 60 12M43 29Q54 23 60 26M2 17Q10 17 17 14M2 31Q10 31 17 28M23 43H34', 1.8)
    glyphs = [joint, block, lathe, insulate, eph, clock, gauge, vent, camera, wire]
    write('punches', 320, 128, ''.join(turned(i % 5 * 64, i // 5 * 64, 0, g) for i, g in enumerate(glyphs)))


def reflect(art, x=0, y=0):
    return f'<g transform="translate({x} {y})">{art}<g transform="scale(-1 1)">{art}</g></g>'


def leaves():
    # Tapered scrolling stems and narrow lancet leaves inspired by fern fronds.
    stem = path('M1 2C21 -15 51 6 75 -16C91 -31 72 -44 58 -32C47 -22 62 -13 67 -22C69 -27 65 -28 63 -26', 1.16)
    stem += path('M4 0C27 -13 47 6 69 -11C89 -26 76 -38 70 -36M59 -31C53 -25 56 -20 59 -19', .62)
    stem += dot(63.5, -26.5, 1.55)
    stem += path('M18 -5C27 -2 33 10 49 10C62 10 71 2 66 -4C63 -8 57 -5 61 -2', 1)
    stem += path('M29 -2C40 9 51 12 62 4M36 -5C31 -10 29 -25 45 -25C59 -25 55 -9 47 -13C42 -17 49 -20 49 -17', .96)
    stem += dot(49, -17, 1.5)
    stem += cut('M38 -6 Q23 -20 44 -29Q30 -27 30 -19Q28 -25 15 -24Q28 -21 30 -10Q25 -18 14 -16Q22 -15 22 -11Q4 -15 1 -6Q12 -12 28 -6Z')
    stem += path('M21 -20L10 -23L6 -20M16 -23L14 -27M19 -22L19 -26', .92)
    stem += cut('M39 -6Q31 -13 42 -23Q36 -14 42 -11Q46 -7 50 -10Q49 -7 42 -7Q39 -9 39 -6')
    stem += cut('M9 1C20 -2 26 7 28 13Q23 5 14 9Q21 4 14 4L8 6Q11 4 9 1Z')
    stem += path('M66 5C96 -9 90 -33 109 -33C126 -33 126 -19 111 -21C101 -23 109 -28 111 -26', 1.)
    stem += cut('M73 -6 C90 -21 82 -33 100 -43 Q88 -28 87 -20Q93 -27 102 -29Q91 -22 92 -18Q102 -22 103 -16Q96 -18 86 -9Q90 -16 85 -12Q80 -10 73 -6Z')
    stem += path('M59 13C86 1 76 18 88 9C96 1 90 -5 86 0C85 4 88 5 89 3M74 8Q85 6 82 4', .97)
    stem += cut('M58 14Q71 12 71 19Q74 12 78 13Q70 8 58 14Z M88 -8Q95 -17 116 -14Q126 -13 138 -24Q132 -12 108 -11Q106 -7 116 -6Q100 -7 99 -10Q92 -12 88 -8Z')
    stem += path('M97 0Q104 5 114 0Q124 -5 132 -3M98 -1L97 2L92 5M106 2Q116 5 120 2', .8)
    stem += path('M123 -9H177 M139 -12L144 -15H154M140 -6L144 -3H154', .8)
    stem += star(177, -9, 5) + dot(159, -9, 2.6)
    return stem



def instruments():
    write('bough', 190, 68, turned(1, 45, 0, leaves()))
    # Optical reticle. The notches at four and eight o'clock take the label.
    cheek = path('M32 -29 C39 -22 40 -12 46 -5 Q55 6 62 -2 C70 -10 59 -15 58 -8Q58 -3 62 -6', .86)
    cheek += path('M45 -7 C54 8 44 16 50 23 Q53 27 58 24 C62 20 57 15 56 20', 1.1)
    cheek += dot(55.9, 20, 1.36)
    cheek += cut('M44 0Q45 11 55 12Q69 11 67 7Q65 15 56 15Q61 18 64 16Q61 21 53 15Q48 12 44 0Z')
    cheek += cut('M55 7Q67 5 70 -7Q70 -2 75 -1Q70 1 69 4Q68 -1 65 3Q58 11 55 7Z')
    cheek += path('M48 0Q56 14 60 7M40 14C37 25 49 35 55 29C58 27 54 24 53 27', .92)
    cheek += path('M-4 -40L7 -40C23 -39 33 -32 39 -21Q44 -13 50 -18C55 -24 44 -25 47 -21M42 -21Q36 -30 33 -37', .84)
    cheek += dot(47, -21, 1.37)
    cheek += cut('M36 -32Q40 -30 44 -29Q40 -32 40 -39Q40 -34 36 -32Z')
    cheek += path('M41 1H55', 1.1)
    cheek += star(54, 1, 2.8)
    write('optics', 160, 96, reflect(cheek, 80, 44))
    # Graduated azimuth ring used behind a physical catalogue specimen.
    g = ''
    for major in [83, 89, 115, 128]:
        g += circle(0, 0, major, .62 if major != 115 else 1.26)
    for j in range(180):
        height = 12 if j % 15 == 0 else 8 if j % 5 == 0 else 3.1
        g += turned(0, 0, j * 2, path(f'M0 -115v-{height}', 1.36 if j % 5 == 0 else .68))
    for i in range(12):
        g += turned(0, 0, i * 30, path('M0 -89V-104L3 -107L0 -110L-3 -107L0 -104', .8))
    g += path('M-186 0H186M0 -145V145M-50 51L78 -78M-58 -57L83 83', .7)
    g += circle(-28, 0, 81, 1.) + circle(27, 0, 57, .88)
    g += turned(0, 0, -23, '<ellipse rx="157" ry="43" stroke-width=".89" stroke="white" fill="none"/>')
    g += reflect(star(168, 0, 7) + dot(149, 0, 2.6))
    g += star(0, -129, 12) + star(0, 129, 12)
    write('declination', 382, 298, turned(191, 149, 0, g), 3)
    # Tempered glass face. Two specular arcs and a shallow concave edge.
    glass = '''<defs>
    <radialGradient id="rim">
      <stop offset="65%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="86%" stop-color="#000000" stop-opacity=".25"/>
      <stop offset="90%" stop-color="#000000" stop-opacity=".47"/>
      <stop offset="92%" stop-color="#b6ad99" stop-opacity=".29"/>
      <stop offset="96%" stop-color="#141719" stop-opacity=".74"/>
      <stop offset="100%" stop-color="#dedacf" stop-opacity=".1"/>
    </radialGradient>
    <linearGradient id="glare" x1=".29" y1=".03" x2=".71" y2=".97">
      <stop offset="0%" stop-color="#fffeee" stop-opacity=".29"/>
      <stop offset="39%" stop-color="#c0ceda" stop-opacity=".03"/>
      <stop offset="68%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#131419" stop-opacity=".29"/>
    </linearGradient></defs>
    <circle cx="50" cy="50" r="49.9" fill="url(#glare)"/>
    <circle cx="50" cy="50" r="49.9" fill="url(#rim)"/>'''
    glass += cut('M13 22 Q30 -2 59 5 Q35 1 13 22 M21 21 Q32 7 49 9 Q34 10 21 21 M94 61 Q91 80 69 91 Q89 82 94 61', '#f9f4e4')
    write('glass', 100, 100, glass)
    # The ends of a composing stick are raised just enough to catch the light.
    end = 'M0 -16.5 H54Q61 -16 66 -10Q71 -4 79 -3L83 0L79 3 Q71 4 66 10Q61 16 54 16.5H0'
    band = cut(end, '#11151b') + path(end, .9, '#adafa9')
    band += path('M54 -14Q59 -13 63 -10 M54 14Q59 13 63 10', .77, '#9c967f')
    band += star(70, 0, 3) + dot(77, 0, .9)
    write('caption', 170, 36, reflect(band, 85, 18))
    # Optical falloff, sampled as additive light and as a contact shadow.
    write('bloom', 96, 96, '''
    <defs><radialGradient id="light" r=".5">
    <stop offset="0%" stop-color="white" stop-opacity="1"/>
    <stop offset="30%" stop-color="white" stop-opacity=".76"/>
    <stop offset="46%" stop-color="white" stop-opacity=".45"/>
    <stop offset="68%" stop-color="white" stop-opacity=".14"/>
    <stop offset="87%" stop-color="white" stop-opacity=".028"/>
    <stop offset="100%" stop-color="white" stop-opacity="0"/>
    </radialGradient></defs>
    <rect x="0" y="0" width="96" height="96" fill="url(#light)"/>''', 3)


if __name__ == '__main__':
    punches()
    instruments()
