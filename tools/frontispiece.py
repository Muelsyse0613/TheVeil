"""An engraved opening mark, built from the same sorts as the railway atlas.
Run this generator, then tools/emblem.gd to rasterise the icon and splash.
"""
from math import pi, sin, cos, radians, tau
from letterpress import letters, ROOT
from random import Random

drawing=['''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="484" viewBox="0 0 880 484">
<defs>
 <linearGradient id="foil" x1="0" y1="0" x2=".23" y2="1">
  <stop stop-color="#e7bf76"/><stop offset=".1" stop-color="#fff6d1"/>
  <stop offset=".42" stop-color="#f5d392"/><stop offset=".62" stop-color="#d4ad70"/>
  <stop offset=".84" stop-color="#ead099"/><stop offset="1" stop-color="#ae7244"/>
 </linearGradient>
 <radialGradient id="beam">
  <stop stop-color="#3a565b" stop-opacity=".52"/><stop offset=".63" stop-color="#214754" stop-opacity=".29"/>
  <stop offset="1" stop-color="#143140" stop-opacity="0"/>
 </radialGradient>
</defs>
<ellipse cx="440" cy="242" rx="432" ry="240" fill="url(#beam)"/>''']
def ink(s):
    drawing.append(s)
def point(p):return '%.2f,%.2f'%p
def line(coords,col='#d6af73',w=1,alpha=1,closed=False):
    ink(f'<path d="M{" ".join(map(point,coords))}{"Z" if closed else ""}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{alpha}"/>')
def disk(x,y,r,col,alpha=1):
    ink(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{col}" opacity="{alpha}"/>')
def star(x,y,size,col='#f3dfac',sides=4,slim=.74):
    points=[]
    for j in range(2*sides):
        a=pi*j/sides
        m=size*(.226 if j%2 else 1)
        points.append((x+cos(a)*m*slim,y+sin(a)*m))
    ink(f'<path d="M{" ".join(map(point,points))}Z" fill="{col}"/>')
def sky(angle,r,w=1):
    t=radians(angle)
    return (440.+r*cos(t),245.+w*r*sin(t))
def arc(a,b,r,c='#be9155',w=1.,alpha=.74,squeeze=1.):
    line([sky(a+(b-a)*j/96,r,squeeze) for j in range(97)],c,w,alpha)
def border(x,y,l):
    line([(x-l,y),(x+l,y)],'#d8ac71',1.6,.93)
    line([(x-l*.92,y+4),(x+l*.92,y+4)],'#c39155',.7,.74)
    star(x,y,6)
    for s in [-1,1]:
        disk(x+s*l,y,1.9,'#e3be78')
def print_text(words,centres,top,size,hero):
    for letter,cx in zip(words,centres):
        geometry=letters[letter]
        glyphs=geometry.geoms if geometry.geom_type=='MultiPolygon' else [geometry]
        paths=[]
        for poly in glyphs:
            for ring in [poly.exterior,*poly.interiors]:
                pts=[(cx+(a-50)*.952*size/112,top+b*size/112) for a,b in ring.coords[:-1]]
                paths.append('M'+' '.join(map(point,pts))+'Z')
        path=''.join(paths)
        if hero:
            for dy,fg,stroke,width in [(5,'#09151b','#08161a',3),(3,'#82502c','#956544',1.7),(1.5,'#452813','#673b1e',1.5)]:
                ink(f'<path d="{path}" fill-rule="evenodd" transform="translate(0 {dy})" fill="{fg}" stroke="{stroke}" stroke-width="{width}"/>')
        ink(f'<path d="{path}" fill-rule="evenodd" fill="url(#foil)" stroke="#ffeab8" stroke-width="{.73 if hero else .2}"/>')

rng=Random(334)
for i in range(144):
    a=rng.uniform(0,tau)
    r=rng.uniform(.28,1)
    x,y=440+cos(a)*r*366,241+sin(a)*r*213
    if (abs(x-440)<179 and abs(y-239)<122) or abs(y-224)<11:continue
    disk(x,y,rng.uniform(.29,1.28),'#e8d8b9',rng.uniform(.2,.71))
# Fragment of the travelling meridian behind the name.
for a,b in [(202,338),(22,158)]:
    arc(a,b,200.,'#e7b36e',1.,.64)
    arc(a+1,b-1,196.,'#c08e56',.7,.67)
    arc(a+2,b-2,183.,'#c7a474',1.,.46)
    for i in range(a+3,b-2):
        if i in (90,270):continue
        u=182 if i%15==0 else 187 if i%5==0 else 191
        line([sky(i,196),sky(i,u)],'#deb77a',1.31 if i%5==0 else .56,.95 if i%5==0 else .57)
for r in [285,292]:
    for a,b in [(16,56),(124,164),(196,236),(304,344)]:
        arc(a,b,r,'#b58a4d',.8,.59,.47)
# A short segment of a sidereal table above the logotype.
for dx in [-1,1]:
    x=440+dx*260
    ang=dx*10
    border(x,225,71)
    star(x+dx*87,225,10)
    line([(440+dx*151,224),(440+dx*162,215),(440+dx*174,224),(440+dx*162,233)],'#edbe77',1.3,.95,True)
    disk(440+dx*162,224,3.2,'#ffdc96')
    for j in range(3):disk(x+dx*(96+7*j),225,1.8-j*.42,'#c79861',.85-j*.18)
    for j in range(2):
        ink(f'<path d="M{440+dx*34},109 Q{440+dx*62},{105+j*5} {440+dx*107},126" fill="none" stroke="#d2aa6b" stroke-width=".9"/>')
    line([(440+dx*116,329),(440+dx*168,329)],'#d1ad72',1.1)
    star(440+dx*175,329,5.13)
for i in range(13):
    a=(i-6)*.175
    x=440+38*sin(a)
    y=103-35*cos(a)
    disk(x,y,1.4,'#ffd796',.8)
disk(440,99,21,'#d4af69')
disk(446,94,20,'#182d36')
star(449,92,11)
star(430,45,3.)
star(440,47,8.)
star(450,45,3.)
star(440,436,10.)
line([(407,388),(433,388),(440,393),(447,388),(473,388)],'#c5995d',1)
for s in [-1,1]:
    line([(440+s*43,388),(440+s*54,388)],'#cc9e62',1)
    disk(440+s*60,388,2,'#d8b97e')
print_text("天幕",(363,517),143,151,True)
print_text("北线回电",(363.5,414.5,465.5,516.5),312,37.4,False)
ink('</svg>')
(ROOT/'art'/'frontispiece.svg').write_text('\n'.join(drawing))
