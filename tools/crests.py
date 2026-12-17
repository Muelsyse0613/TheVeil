"""Tianmu's five command-strip reliefs, cut at eight times their HUD size.

Run with python3 tools/crests.py. The compass and the command strip share the
same path pen. No external images, fonts, masks or SVG filters are needed.
"""
from pathlib import Path
if __package__:
    from .insignia import Plate, arc, at
else:
    from insignia import Plate, arc, at

DEST = Path(__file__).resolve().parents[1] / "art" / "crests"
INK, SHADOW, DARK = "#120e0a", "#23140d", "#542f16"
PATINA, OXIDE, COPPER = "#30251a", "#703d1c", "#a46b36"
GOLD, LIGHT, EDGE = "#d7a557", "#f3cc84", "#fff0ba"

METALS = {
    "gold": ((.08,0,.66,1), [
        (0,"fad184"),(.15,"b57835"),(.29,"e9b866"),(.41,"ffe2a0"),
        (.58,"dca357"),(.78,"b67a38"),(.92,"dfb269"),(1,"9d662d")]),
    "pale": ((0,.15,.73,1), [
        (0,"ab7135"),(.27,"f1c981"),(.42,"ffdf9e"),(.56,"e3b567"),
        (.83,"bd8540"),(1,"edc57d")]),
    "bevel": ((.23,0,.7,1), [
        (0,"fff7ce"),(.3,"ecbc70"),(.5,"ffe19c"),(.72,"aa6124"),
        (.87,"875121"),(1,"f2bf67")]),
    "bronze": ((0,.27,.83,1), [
        (0,"ab7748"),(.22,"80502d"),(.51,"58361c"),(.68,"8a5429"),
        (.85,"673818"),(1,"462516")]),
    "black": ((.1,.1,1,.93), [
        (0,"1b1715"),(.3,"493927"),(.54,"271e15"),(.88,"1e1713"),(1,"3e3023")]),
    "steel": ((.4,0,.7,1), [
        (0,"936a42"),(.22,"dec698"),(.36,"af9066"),(.61,"dbc69d"),
        (.86,"926e46"),(1,"dbc595")]),
    "roller": ((0,0,0,1), [
        (0,"83501c"),(.15,"deb46c"),(.31,"fff0ba"),(.53,"eeb66a"),
        (.68,"c18338"),(.9,"754019"),(1,"ba783a")]),
    "rubine": ((0,0,.4,1), [
        (0,"982f1f"),(.24,"ba4a2e"),(.6,"782217"),(.82,"50160f"),(1,"863021")]),
}
BRASS, IVORY, RIM, AGED, RECESS, STEEL, ROLLER, RED = (f"url(#{name})" for name in METALS)


def export(p, name):
    defs = []
    body = "\n".join(p.lines)
    for material, (v, stops) in METALS.items():
        if f"url(#{material})" not in body:
            continue
        x1,y1,x2,y2 = v
        defs.append(f'<linearGradient id="{material}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">')
        defs.extend(f'<stop offset="{pos}" stop-color="#{colour}"/>' for pos,colour in stops)
        defs.append('</linearGradient>')
    data = "\n".join(['<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">',
                      '<defs>',*defs,'</defs>',body,'</svg>',''])
    DEST.mkdir(exist_ok=True, parents=True)
    f = DEST/(name+'.svg')
    if not f.exists() or f.read_text(encoding="utf-8") != data:
        f.write_text(data, encoding="utf-8")


def cast(p, d, fill=BRASS, width=5, depth=4):
    """Deep keyline and a burnished high side under the face of a casting."""
    p.offset(2,depth).draw(d,INK,INK,width+6,.85)
    p.draw(d,OXIDE,INK,width+4)
    p.offset(-.8,-1.6).draw(d,fill,RIM,width)
    p.draw(d,fill)


def cut(p, d, width=6, colour=DARK):
    p.offset(0,2.5).draw(d,None,EDGE,width+1,.78)
    p.draw(d,None,colour,width)


def screw(p, x, y, r, slotted=True):
    q = p.frame(x,y)
    q.disk(r+1.1,INK)
    q.offset(-.4,-1.1).disk(r-1,BRASS,EDGE,1.3)
    if slotted:
        q.line([(-.59*r,.44*r),(.59*r,-.44*r)],SHADOW,.37*r)


def build():
    p = Plate(256)
    # An oiled steel rule underneath the open divider. Alternate inch scores
    # are widened so the pattern survives at 32 px.
    q = p.frame(y=-13,angle=-30,sx=.975)
    cast(q,"M-121 -21 L110 -21 Q125 -21 125 -5 L125 5 Q125 21 110 21 L-121 21Z",STEEL,3)
    q.line([(-117,14),(108,14)],DARK,3)
    q.line([(-116,17),(108,17)],LIGHT,2.4)
    q.line([(-116,-17),(111,-17)],EDGE,2.6)
    for i in range(20):
        x = -112+10.5*i
        length = 5 if i%2==0 else -7
        q.line([(x,-15),(x,length)],SHADOW,4.5 if i%2==0 else 3.5)
    q.ellipse(106,-1,9,9,SHADOW,EDGE,2)
    q.ellipse(107,1,5.8,5.8,INK)
    # Arc slide and ratchet.
    a = p.frame(0,-71)
    cast(a,"M-81 77 Q0 132 81 77 L88 91 Q0 151 -88 91Z",BRASS,2.2)
    a.draw("M-76 87 Q0 136 76 87",None,DARK,3.6)
    a.draw("M-75 91 Q0 140 75 91",None,LIGHT,1.8)
    for side in [-1,1]:
        t = a.frame(sx=side)
        # Separate, tapering steel points below the locking jaws.
        cast(t,"M49 131 L76 124 L85 181 L65 155Z",STEEL,2.2,2)
        t.poly([(59,141),(69,138),(84,181)],EDGE)
        cast(t,"M-1 0 L21 -3 L81 126 L74 140 L55 148 L45 142 L-16 10Z")
        t.draw("M17 1 L75 126 L69 133 L8 12Z",IVORY)
        t.draw("M3 9 L59 132 L49 136 L-9 17Z",AGED)
        t.line([(8,23),(62,131)],EDGE,3)
        t.draw("M8 51 L33 39 M12 58 L37 46",None,DARK,2.6)
        t.draw("M10 53 L35 41 M13 60 L38 48",None,EDGE,1.6)
        for i in range(6):
            t.line([(43+1.6*i,71+3.7*i),(48+1.6*i,69+3.7*i)],OXIDE,1.6,.7)
        cast(t,"M42 124 L75 110 L83 127 L51 141Z",BRASS,1.8,2)
        screw(t,60,98,9)
        t.line([(52,128),(72,119)],DARK,3.4)
    cast(a,"M-10 -42 Q0 -48 10 -42 L9 -21 L-9 -21Z",IVORY,3)
    for x in (-5,0,5):
        a.line([(x,-41),(x,-32)],COPPER,1.9)
    a.disk(33,INK)
    a.offset(-.4,-1.7).disk(29,BRASS,EDGE,3.6)
    a.disk(21,RECESS,OXIDE,2)
    screw(a,0,0,15)
    export(p,"build")


def corps():
    p = Plate(256)
    # The rail engineers' shield, with the doublure and its chased centre seam.
    shell = ("M0 -112 Q46 -87 94 -89 L90 -6 C87 47 51 83 0 111 "
             "C-51 83 -87 47 -90 -6 L-94 -89 Q-46 -87 0 -112Z")
    cast(p,shell,BRASS,6)
    p.frame(sx=.91,sy=.91).draw(shell,AGED,DARK,3.5)
    p.frame(sx=.85,sy=.85).draw(shell,RECESS,EDGE,3)
    p.draw("M0 -88 L0 90 Q63 54 72 -12 L76 -73 Q33 -75 0 -88Z",INK,opacity=.40)
    for side in [-1,1]:
        f = p.frame(sx=side)
        f.draw("M0 -99 Q43 -79 82 -80 L79 -10 Q74 53 0 99",None,GOLD,1.9)
        for i in range(10):
            f.line([(56+i*2,-67),(70+i*.35,-59+i*2)],COPPER,1.25,.55)
        for y,x in [(-74,69),(-2,67),(39,53)]:
            screw(f,x,y,4.4,False)
        # Stacked flying wheel feathers, in the company pattern.
        for i in range(3):
            f.frame(y=i*11).draw(f"M29 -59 L{72-i*5} -59 L{65-i*5} -51 L29 -51Z",IVORY)
    # The two broad chevrons keep the existing corps sign legible far away.
    for y,scale in [(-1,1),(36,.77)]:
        f = p.frame(0,y,sx=scale,sy=scale)
        cast(f,"M-58 -14 L0 12 L58 -14 L58 5 L0 36 L-58 5Z",IVORY,2.5,3)
        f.poly([(0,15),(55,-10),(55,4),(0,32)],BRASS)
        f.line([(-54,-7),(0,19),(54,-7)],EDGE,2.2)
    q = p.frame(y=-44)
    gear=[]
    for i in range(9):
        for d,r in [(-20,29),(-13,29),(-9,38),(9,38),(13,29)]:
            gear.append(at(r,i*40+d))
    q.offset(1,3).poly(gear,INK,INK,7)
    q.poly(gear,BRASS,RIM,4)
    q.disk(22,RECESS,DARK,3)
    for i in range(6):
        q.line([(0,0),at(20,i*60)],GOLD,4.6)
    screw(q,0,0,9,False)
    q.line(arc(21,-96,36),EDGE,2)
    export(p,"corps")


def policy():
    p = Plate(256)
    q = p.frame(x=-5,angle=-7)
    # A warrant advanced over the turned upper edge of a roll of vellum.
    cast(q,"M-61 -93 L82 -93 Q64 -89 67 -55 L71 61 Q70 82 55 87 L-86 87 "
           "Q-63 72 -65 48 L-69 -68 Q-71 -88 -61 -93Z",IVORY,3)
    q.draw("M-67 -53 L-42 -48 L-43 47 Q-43 61 -56 70 L-76 70 Q-61 62 -65 43Z",COPPER,opacity=.51)
    q.draw("M-67 -59 L66 -59 L67 -38 Q11 -59 -67 -43Z",OXIDE,opacity=.7)
    q.draw("M-54 -42 L-54 33 M55 -45 L55 18",None,DARK,2.8)
    q.draw("M-58 -44 L-58 35 M59 -46 L59 18",None,LIGHT,1.8)
    cast(q,"M-66 -57 C-91 -57 -87 -102 -58 -102 L80 -102 Q62 -97 65 -57Z",ROLLER,3.4)
    q.ellipse(78,-80,17,22,BRASS,SHADOW,4)
    q.ellipse(78,-80,10,15,AGED,EDGE,2)
    q.draw("M73 -73 Q68 -89 77 -89 Q85 -89 83 -79 Q80 -73 76 -79",None,SHADOW,4.6)
    q.draw("M-65 -95 Q-75 -93 -75 -83 M-59 -95 L48 -95",None,EDGE,2.6)
    for x in (-52,-46,40,46):
        q.frame(x).draw("M0 -99 Q-11 -83 -2 -60",None,OXIDE,2)
    for i in range(7):
        q.line([(-34+i*10,-73),(-41+i*10,-60)],OXIDE,1.8,.5)
    # Bold strokes cut into the sheet, followed by a flourish for the signature.
    cut(q,"M-33 -29 L34 -29",10)
    cut(q,"M-39 -4 L40 -4 M-39 16 L15 16",7)
    cut(q,"M-44 41 Q-21 7 -23 39 Q-12 29 -9 37 L-1 34",4)
    cast(q,"M-87 49 L44 49 Q30 67 40 87 L-88 87 Q-108 72 -87 49Z",ROLLER,3)
    q.draw("M-68 52 Q-77 69 -66 84 M-61 52 Q-70 69 -59 84",None,DARK,2)
    q.ellipse(-86,68,13,19,BRASS,DARK,4)
    q.ellipse(-86,68,8,12,SHADOW,LIGHT,2.7)
    q.ellipse(-86,68,3.5,7,AGED)
    # Pendant seal in claret enamel, with split tails and a stamped gold star.
    s = p.frame(54,52,angle=7)
    for side in (-1,1):
        t = s.frame(sx=side)
        cast(t,"M5 17 L28 18 L38 54 L22 50 L14 63Z",RED,2.2,2)
        t.line([(26,27),(31,47)],LIGHT,2)
    edge=[]
    for i in range(32):
        edge.append(at(43 if i%2==0 else 38,i*11.25))
    s.offset(1,2).poly(edge,SHADOW,INK,3.6)
    s.poly(edge,BRASS,RIM,4)
    s.disk(31,RED,OXIDE,5)
    s.disk(28,None,EDGE,1.6)
    for i in range(16):
        s.line([at(34,i*22.5),at(40,i*22.5)],DARK,1.45,.83)
    star=[at(21 if i%2==0 else 9,i*30) for i in range(12)]
    s.offset(1,2).poly(star,INK,SHADOW,3)
    s.poly(star,IVORY,EDGE,2)
    s.disk(5,AGED)
    export(p,"policy")


def ledger():
    p = Plate(256).frame(y=-7)
    # Curved, gilt fore edges and a split binding. The spine, boards and
    # register silk project past the pages so each survives mip reduction.
    cast(p,"M-112 -65 Q-56 -85 0 -52 Q56 -85 112 -65 L112 75 "
           "Q51 61 11 90 L-11 90 Q-51 61 -112 75Z",AGED,5)
    p.draw("M-111 59 Q-50 42 0 73 Q50 42 111 59 L111 72 Q50 59 10 86 "
           "L-10 86 Q-50 59 -111 72Z",BRASS)
    p.draw("M-110 68 Q-47 53 0 81 Q47 53 110 68",None,EDGE,2.6)
    for side in (-1,1):
        q = p.frame(sx=side)
        cast(q,"M0 -55 Q39 -86 103 -69 L103 59 Q53 42 0 71Z",ROLLER,2.5)
        q.draw("M2 62 Q44 34 100 51 M4 68 Q40 41 101 56",None,SHADOW,2.5)
        cast(q,"M0 -59 Q41 -95 95 -81 L95 46 Q38 31 0 61Z",IVORY,2.5,2)
        q.draw("M1 -59 Q19 -72 34 -76 Q14 -40 21 47 L0 62Z",DARK,opacity=.30)
        q.draw("M4 -58 Q12 -64 15 -64 L13 51 L3 57Z",OXIDE,opacity=.38)
        q.draw("M85 -80 L85 41 L92 42 L92 -78Z",LIGHT,opacity=.78)
        q.draw("M13 -56 Q42 -78 87 -73 M13 45 Q45 26 87 38",None,DARK,2.7)
        q.draw("M13 -52 Q42 -74 87 -69 M13 42 Q45 23 87 35",None,EDGE,2)
        for i in range(6):
            q.line([(16+i*4,-61-i*1.6),(20+i*4,-63-i*1.5)],DARK,1.6,.6)
        if side==1:
            # A ruled table with a separate amount column.
            cut(q,"M22 -35 Q43 -50 76 -45 M22 -13 Q43 -28 76 -23 "
                  "M22 9 Q43 -6 76 -1 M22 30 Q43 15 76 20",5)
            cut(q,"M57 -45 L57 17",5)
        else:
            cut(q,"M26 -33 Q45 -47 72 -44",9)
            cut(q,"M23 -9 Q46 -23 77 -19 M23 12 Q46 -2 77 2 M23 31 Q36 24 51 22",5.8)
        q.draw("M105 28 L112 30 L112 75 L79 71 L79 63 L105 63Z",BRASS,DARK,2.5)
        screw(q,105,67,4.3,False)
        q.line([(82,67),(95,68)],DARK,2.6)
    p.draw("M0 -59 L0 61",None,INK,5.5)
    p.draw("M-6 -52 L-6 57",None,LIGHT,2.4)
    cast(p,"M22 48 Q37 40 49 41 L57 101 L39 88 L26 106Z",RED,2,2)
    p.draw("M28 55 L31 94 L38 83 L51 93 L46 50",None,LIGHT,2.3)
    export(p,"ledger")


def telegram():
    p = Plate(256)
    # A telegram on the company wire, closed with a large lightning cipher.
    # The two dark diagonal seams carry the envelope silhouette at 32 pixels.
    cast(p,"M-110 -72 L110 -72 L110 72 L-110 72Z",BRASS,5.4)
    for side in (-1,1):
        q = p.frame(sx=side)
        q.draw("M105 -62 L105 61 L33 2Z",AGED)
        q.draw("M105 -48 L105 54 L64 16Z",BRASS,opacity=.72)
        q.draw("M103 -56 L103 58",None,EDGE,3.6)
        for i in range(7):
            q.line([(75+i*4,-27-i*3.4),(82+i*3,-11-i*2.3)],OXIDE,2,.81)
        q.draw("M-2 -22 L107 68 L0 68Z",IVORY)
        q.draw("M99 63 L57 33 L76 64Z",GOLD)
        q.draw("M35 2 L107 65",None,SHADOW,9)
        q.draw("M34 9 L100 66",None,EDGE,2.8)
    p.draw("M-106 -63 L106 -63 L0 31Z",SHADOW,SHADOW,8)
    p.draw("M-105 -69 L105 -69 L0 14Z",IVORY)
    p.draw("M-93 -65 L94 -65",None,DARK,2)
    for side in (-1,1):
        q = p.frame(sx=side)
        q.line([(43,-31),(84,-62)],COPPER,2)
        q.line([(43,-23),(98,-65)],EDGE,3)
        q.line([(42,62),(83,62)],DARK,2.5)
        q.line([(43,65),(84,65)],EDGE,1.6)
        # The sounder's dots and dashes chase the lip of the flap.
        for x in (43,52,69):
            q.ellipse(x,54,2.1,2.1,DARK)
        q.line([(58,54),(63,54)],DARK,3.7)
        q.line([(47,-56),(60,-56)],DARK,3.7)
        q.ellipse(67,-56,2.1,2.1,DARK)
    # The shadow gap around the bolt breaks all four seams.
    bolt = "M15 -108 L55 -108 L14 -20 L58 -20 L-40 108 L-15 18 L-57 18Z"
    p.offset(0,2).draw(bolt,INK,INK,18)
    p.draw(bolt,BRASS)
    p.draw("M15 -108 L55 -108 L30 -96Z",EDGE)
    p.draw("M15 -108 L30 -96 L-20 -2 L-57 18Z",IVORY)
    p.draw("M55 -108 L14 -20 L-20 -2 L30 -96Z",BRASS)
    p.draw("M14 -20 L58 -20 L27 -2 L-20 -2Z",IVORY)
    p.draw("M-20 -2 L27 -2 L-15 18 L-57 18Z",COPPER)
    p.draw("M27 -2 L58 -20 L-40 108Z",BRASS)
    p.draw("M-40 108 L-15 18 L27 -2Z",IVORY)
    p.draw("M30 -96 L-20 -2 L27 -2 L-35 99",None,EDGE,3.6)
    p.draw(bolt,None,EDGE,4.5)
    export(p,"telegram")


if __name__ == "__main__":
    build()
    corps()
    policy()
    ledger()
    telegram()
