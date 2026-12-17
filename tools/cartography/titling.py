"""Four dies for the title slip, on the same bifurcated wood-type grid as the HUD."""
import runpy
from functools import lru_cache
from PIL import Image, ImageDraw
from shapely import union_all
from geodesy import ROOT


@lru_cache(None)
def masters():
    # Reuse the game's own pen profiles without touching its font or glyph index.
    press = runpy.run_path(str(ROOT/'tools/letterpress.py'))
    d=press['Die']()
    h,v,s=d.h,d.v,d.bar
    marks={'图':press['letters']['图']}
    def done(key):
        marks[key]=union_all(d.shapes)
        d.shapes=[]
    h(39,4,96,8,'f','f',True)
    v(50,4,39,12.,'f','-')
    d.path((44,37),(56,37),(51,59),(41,81),(24,99),(10,107),(2,103),(15,94),(28,80),(39,59))
    d.path((48,43),(55,40),(67,64),(79,82),(98,98),(94,104),(87,103),(84,108),
           (68,92),(54,65))
    d.dot(50,39,7.,8.)
    done("大")
    h(12,9,34,7.1,'-','s')
    v(10,7,106,10.4,'f','f',True)
    s(33,13,22,44,9.5,'s','-')
    d.path((19,41),(26,40),(34,50),(40,64),(40,74),(35,82),(24,86),(21,80),
           (15,77),(15,74),(27,74),(30,69),(28,56))
    v(68,5,98,10.8,'f','-')
    h(28,42,94,7.3,'f','f')
    h(49,39,97,7.4,'f','f')
    v(46,63,104,10.2,'s','f')
    v(90,63,104,10.2,'s','f')
    h(96,46,90,7.7,'-','-')
    done('陆')
    h(77,3,97,6.6,'f','f',True)
    s(12,10,15,77,9.1,'s','-')
    s(11,13,34,6,6.5,'-','f')
    h(31,14,31,5.8,'-','f')
    h(53,14,32,5.8,'-','f')
    s(88,8,85,77,9.5,'s','-')
    h(11,67,88,6.2,'f','-')
    h(31,70,86,5.8,'f','-')
    h(53,70,86,5.8,'f','-')
    h(20,32,66,5.6)
    s(48,4,36,43,7.5,'f','c')
    h(43,35,65,5.7,'s','f')
    v(53,28,78,8.6,'f','-')
    h(61,34,67,5.6)
    s(40,85,8,105,9.2,'f','c')
    s(63,85,92,104,9.7,'c','f')
    done('舆')
    return marks


def lettering(plate,x,y):
    for i,ch in enumerate('大陆舆图'):
        union=masters()[ch]
        pieces=union.geoms if union.geom_type=='MultiPolygon' else [union]
        dim=448
        mask=Image.new('L',(dim,dim))
        pen=ImageDraw.Draw(mask)
        def screen(ring):return [((a+6)*4,b*4) for a,b in ring.coords]
        for geom in pieces:
            pen.polygon(screen(geom.exterior),255)
            for hole in geom.interiors:pen.polygon(screen(hole),0)
        j=i-1.5
        size=round(21.3*plate.r)
        mask=mask.rotate(-3.34*j,expand=True,resample=Image.Resampling.BICUBIC)
        span=round(size*mask.width/dim)
        mask=mask.resize((span,span),Image.Resampling.LANCZOS)
        center=plate.pos(x+j*24.82,y+2.1+.765*j*j)
        a=center[0]-span//2
        b=center[1]-span//2
        d=max(1,round(.37*plate.r))
        for du,dv,color in [(d,d,(170,129,68)),(-d,-d,(248,230,177)),(0,0,(30,39,39))]:
            plate.im.paste(color,(a+du,b+dv,a+du+span,b+dv+span),mask)
