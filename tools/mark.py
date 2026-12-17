"""Draw the app's original precision-instrument emblem as vector artwork."""
from math import pi,cos,sin
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'art'
v=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
<defs>
 <linearGradient id="metal" x1="0" y1="0" x2=".53" y2="1">
  <stop stop-color="#fff2c6"/><stop offset=".27" stop-color="#d39746"/>
  <stop offset=".48" stop-color="#ffe5a8"/><stop offset=".72" stop-color="#da9852"/><stop offset="1" stop-color="#994f28"/>
 </linearGradient>
 <radialGradient id="night" cx=".52" cy=".35" r=".67">
   <stop stop-color="#335965"/><stop offset=".6" stop-color="#16313e"/><stop offset="1" stop-color="#0b1720"/>
 </radialGradient>
 <linearGradient id="sky" x1=".5" y1="0" x2=".5" y2="1">
   <stop stop-color="#122434"/><stop offset=".58" stop-color="#376771"/>
   <stop offset=".84" stop-color="#bb8050"/><stop offset="1" stop-color="#ffcb8b"/>
 </linearGradient>
 <linearGradient id="copper" x1="0" y1="0" x2="1" y2="0">
   <stop stop-color="#142930"/><stop offset=".33" stop-color="#37665e"/>
   <stop offset=".63" stop-color="#71968a"/><stop offset=".90" stop-color="#233e44"/><stop offset="1" stop-color="#19353a"/>
 </linearGradient>
</defs>
<rect x="57" y="67" width="910" height="910" rx="206" fill="#080f17" opacity=".78"/>
<rect x="57" y="52" width="910" height="910" rx="206" fill="url(#night)"/>
<rect x="70" y="66" width="884" height="884" rx="198" fill="none" stroke="url(#metal)" stroke-width="11"/>
<rect x="90" y="86" width="844" height="844" rx="180" fill="none" stroke="#947449" stroke-width="4"/>
''']
def circle(x,y,r,fill='none',stroke='none',w=0):
    v.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
def path(d,stroke='none',w=0,fill='none',opacity=1):
    v.append(f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" opacity="{opacity}"/>')
def pt(a,r,x=512,y=512):return f'{x+r*cos(a):.3f},{y+r*sin(a):.3f}'
gold='url(#metal)'
circle(512,512,395,'none',gold,12)
circle(512,512,367,'#101f28','#977547',3)
circle(512,512,306,'url(#sky)',gold,13)
for k in range(96):
    a=k*pi/48.
    path(f'M{pt(a,329 if k%4 else 317)} L{pt(a,355)}','#e7ba72',3 if k%4 else 8)
for x in (167,857):
    for y in (167,857):
        circle(x,y,17,gold,'#0b1825',4)
        path(f'M{x-9},{y+7}l18,-14','#684931',4)
for k in range(4):
    a=k*pi*.5
    path(f'M{pt(a,419)}L{pt(a-.043,367)}L{pt(a,310)}L{pt(a+.043,367)}Z','#2e3c39',4,'#f1c980')
for s in [1,-1]:
    path(f'M{512+s*277},530 Q{512+s*214},431 512,432','#ddba74',4)
# A veiled star and an inclined dust stream, set above the coopered observatory.
for i in range(24):
    a=i*pi/12.
    path(f'M{pt(a,106,553,360)} L{pt(a,133 if i%3 else 151,553,360)}','#ffe0a1',3 if i%3 else 6)
circle(553,360,95,'#ffd89a','#fff1bc',7)
circle(524,349,84,'#1d3944')
path('M110,498 Q170,456 503,361 Q802,277 908,286','#976943',15)
path('M113,494 Q173,452 505,357 Q804,273 907,282','#ffdfa3',5)
# Masonry drum, ribs, aperture.
path('M257,668 Q512,561 767,668 Q513,946 257,668Z','none',0,'#13222c')
path('M326,620 L326,766 Q512,887 698,766 L698,620Z',gold,10,'#273337')
path('M299,626 A213,213 0 0 1 725,626Z',gold,12,'url(#copper)')
for xx in (323,379,440,512,584,645,701):
    path(f'M512,415 Q{xx},436 {xx},626','#c4ab76',5)
path('M412,622 Q428,491 526,407 L579,412 Q482,501 476,622Z',gold,10,'#10212c')
path('M290,626H734V653H290Z',gold,8,'#795730')
for j in range(7):
    x=366+49*j
    path(f'M{x-13},731V691a13,13 0 0 1 26,0V731Z','#916e4a',3,'#ffe2a4')
for j in range(6):
    x=390+49*j
    path(f'M{x},661V753','#a48761',7)
path('M339,747Q512,778 685,747',gold,9)
circle(512,512,307,'none','#d5ac6d',7)
v.append('</svg>')
(out/'mark.svg').write_text('\n'.join(v))

