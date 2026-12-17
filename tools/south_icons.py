"""Hand-cut emblems of the treasury and the South Shore optical institute."""
from pathlib import Path
from math import cos, sin, pi

HERE=Path(__file__).resolve().parents[1]/'art'
INK='#2d1c14'
GOLD='url(#gold)'
RIM='url(#rim)'
TIDE='url(#blue)'
prefix="""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192" height="384" width="384"><defs>
<linearGradient id="gold" x1="0" x2=".8" y1=".1" y2="1"><stop stop-color="#ffefad"/><stop offset=".34" stop-color="#efae55"/><stop offset=".5" stop-color="#ffda76"/><stop offset=".87" stop-color="#ad5d1f"/><stop offset="1" stop-color="#ebbb76"/></linearGradient>
<linearGradient id="rim"><stop stop-color="#613519"/><stop offset=".2" stop-color="#c37b3a"/><stop offset=".36" stop-color="#ffe4a0"/><stop offset=".46" stop-color="#e8bc6d"/><stop offset=".62" stop-color="#a75b28"/><stop offset=".81" stop-color="#673e1b"/><stop offset="1" stop-color="#b06d34"/></linearGradient>
<radialGradient id="blue"><stop stop-color="#577b7e"/><stop offset=".74" stop-color="#182d31"/><stop offset="1" stop-color="#3e4946"/></radialGradient>
</defs>"""

def path(d,fill=GOLD,stroke=INK,w=2):
    return f'<path d="{d}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" stroke="{stroke}" stroke-width="{w}"/>'
def ring(x,y,rx,ry=None,fill=GOLD,stroke=INK,w=2):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry or rx}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def star(x,y,r):
    pts=[]
    for i in range(16):
        a=i*pi/8
        rad=r*(1 if i%4==0 else .65 if i%2==0 else .31)
        pts.append(f'{x+cos(a)*rad:.2f},{y+sin(a)*rad:.2f}')
    return path('M'+' '.join(pts)+'Z',GOLD,INK,1.4)

def die(out,x,y,r):
    out.extend([ring(x,y,r,r,GOLD,INK,4),ring(x,y,r-4,r-4,'none','#ffefbe',2.8),
        ring(x,y,r-11,r-11,RIM,'#7a401e',2),ring(x,y,r-14,r-14,GOLD,'#f5dca7',2)])
    for j in range(48):
        a=j*pi/24
        out.append(ring(x+(r-8)*cos(a),y+(r-8)*sin(a),1.35,fill='#fff0b9',stroke='#a95d27',w=.45))
    out.extend([star(x,y,r-16),ring(x,y,8,8,INK,'#d99034',1.2),ring(x,y,4,4,GOLD)])

def purse():
    out=[prefix]
    for x,y,n in [(64,128,5),(65,73,3),(126,149,3)]:
        for j in range(n):
            yy=y-j*10
            out.append(ring(x,yy+9,53,19,RIM,INK,4))
            out.append(path(f'M{x-53},{yy} v9 a53,19 0 0,0 106,0 v-9',RIM,INK,2.6))
            for i in range(1,29):
                u=x+53*cos(i*pi/29)
                v=yy+19*sin(i*pi/29)
                out.append(path(f'M{u},{v} v8','none','#66361b',1.3))
            out.append(ring(x,yy,53,19,GOLD,INK,2.8))
        out.append(ring(x,yy,45,15,'none','#7c4319',1.7))
        out.append(ring(x,yy,41,12,'none','#eecf8c',1.3))
    out.append('<g transform="rotate(-18 125 89)">')
    die(out,125,89,55)
    out.append('</g></svg>')
    (HERE/'gauges/treasury.svg').write_text(''.join(out))

def glass():
    out=[prefix,ring(96,89,63,fill=TIDE,stroke=INK,w=4),ring(96,89,58,fill='none',stroke=GOLD,w=2)]
    for j in range(36):
        a=j*pi/18
        x,y=cos(a),sin(a)
        s=46 if j%3==0 else 52
        out.append(path(f'M{96+57*x},{89+57*y}L{96+s*x},{89+s*y}','none','#e9bd75',2))
    out.extend([star(87,53,13),star(135,88,10),star(44,29,16),
                path('M90,101 L49,172 L59,177 L95,123 L94,187 L104,187 L104,123 L142,177 L152,172 L107,99 Z',RIM,INK,4),
                path('M100,112 L100,183 M58,168 L96,107 L144,169','none','#ffdc91',2),
                '<g transform="rotate(-30 95 87)">'])
    for x,e,h in [(10,49,10),(37,80,14),(63,166,21),(148,177,28),(174,187,31),(4,13,15),(58,69,21),(83,96,24)]:
        out.append(path(f'M{x},{87-h} H{e} V{87+h} H{x}Z',GOLD,INK,3.3))
        out.append(path(f'M{x+1},{87-h+4} H{e-1}','none','#ffebbb',2.5))
        out.append(path(f'M{x+2},{87+h-5} H{e-1}','none','#693012',3.1))
    out.extend(['</g>',ring(98,101,18,fill=GOLD,stroke=INK,w=4),ring(98,101,10,fill=TIDE),ring(98,101,5),
                '</svg>'])
    (HERE/'crests/observations.svg').write_text(''.join(out))

if __name__=='__main__':
    purse()
    glass()
