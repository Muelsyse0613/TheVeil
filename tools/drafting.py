"""Draft original patent diagrams in SVG from meridians and spur profiles."""
from pathlib import Path
from math import tau, cos, sin, radians

BASE = Path(__file__).resolve().parents[1] / "art" / "drafting"
BASE.mkdir(parents=True, exist_ok=True)


class Sheet:
    def __init__(self):
        self.parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="1280" viewBox="-320 -320 640 640" fill="none" stroke="#ffffff" stroke-width="0.92">']

    def add(self, s):
        self.parts.append(s)

    def save(self, name):
        self.add('</svg>')
        (BASE/(name+'.svg')).write_text('\n'.join(self.parts)+'\n',encoding='utf8')

    def path(self, pts, width=.77, opacity=1., close=False):
        cmd='M'+' '.join('%.2f,%.2f'%point for point in pts)+('Z' if close else '')
        self.add(f'<path d="{cmd}" stroke-width="{width}" stroke-opacity="{opacity}"/>')

    def circle(self, x, y, r, width=.77, opacity=1.):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" stroke-width="{width}" stroke-opacity="{opacity}"/>')

    def arc(self, r, a, b, width=.83):
        self.path([(r*cos(t),r*sin(t)) for t in (a+(b-a)*i/108 for i in range(109))],width)

    def axis(self, x, y, r, steps):
        for k in range(steps):
            a=k*tau/steps
            length=12. if not k%10 else (7.3 if not k%5 else 3.8)
            self.path([(x+cos(a)*d,y+sin(a)*d) for d in (r-length,r)],.82 if not k%5 else .5)
        for k in range(4):
            a=k*tau*.25
            self.path([(x+cos(a)*d,y+sin(a)*d) for d in (0,r+20)],.55)
            self.circle(x+cos(a)*(r+12),y+sin(a)*(r+12),2.)

    def wheel(self, x, y, n, arms, phase=0., pitch=4.8):
        r=n*pitch*.5
        self.add(f'<g transform="translate({x} {y}) rotate({phase})">')
        for a in [0.,90.]:
            self.add(f'<path transform="rotate({a})" d="M{-r-22},0 H{r+22}" stroke-opacity=".64" stroke-dasharray="12 4 3 4" stroke-width=".77"/>')
        pts=[]
        for i in range(n):
            for f,dx in [(-.46,-1.19),(-.32,-1.1),(-.25,0),(-.147,1.),(.147,1.),(.25,0),(.32,-1.1),(.46,-1.19)]:
                a=(f+i)*tau/n
                pts.append(((r+dx*pitch)*cos(a),(r+dx*pitch)*sin(a)))
        self.path(pts,.99,close=True)
        for rad in [r-pitch*1.27,r*.846,r*.79,r*.76,r*.28,r*.223,r*.19,r*.091]:
            self.circle(0,0,rad,1.16 if rad==r*.79 else .65)
        for i in range(arms):
            self.add(f'<g transform="rotate({i*360./arms}) scale({r*.01})">')
            self.add('<path d="M-12 25 C-6 31 -8 61 -8 67 Q-8 73 -14 75 M12 25 C6 31 8 61 8 67 Q8 73 14 75 M-3 28 L-4 74 H4 L3 28 Z"/>')
            self.circle(0,16,2.25)
            self.circle(0,82,2.13)
            self.add('</g>')
        for i in range(n*2):
            t=tau*i/(2.*n)
            self.path([(r*.85*cos(t),r*.85*sin(t)),((r-1.3*pitch)*cos(t+.04),(r-1.3*pitch)*sin(t+.04))],.5,.75)
        self.add('</g>')


def machine():
    d=Sheet()
    d.wheel(-45,32,74,8,-3)
    d.wheel(-45,32,23,5,17)
    d.wheel(155,-124,32,6,-8)
    d.wheel(156,204,36,6,12)
    d.wheel(-223,-158,35,6,7)
    for x,y,w,up in [(-45,-221,198,-1),(21,252,189,1),(-230,-118,126,-1)]:
        d.path([(x-w,y-17*up),(x-w,y+9*up)],.7)
        d.path([(x+w,y-17*up),(x+w,y+9*up)],.7)
        d.path([(x-w,y),(x+w,y)],.64)
        for j in [-1,1]:
            d.path([(x+j*(w-12),y+2.2),(x+j*w,y),(x+j*(w-12),y-2.2)])
    d.save('transmission')


def celestial():
    d=Sheet()
    for r in (299,297,280,277,248,235,228,225,194):
        d.circle(0,0,r,1.1 if r in (299,280,225) else .7)
    d.axis(0,0,295,360)
    d.axis(0,0,246,180)
    for angle in (0.,27.,-31.):
        d.add(f'<g transform="rotate({angle})">')
        for r in (46,109,162):
            d.add(f'<ellipse cx="0" cy="0" rx="194" ry="{r}" stroke-width=".66"/>')
        d.add('<path d="M-262 0 H262 M0 -262 V262" stroke-width=".64" stroke-dasharray="12 5 3 5"/></g>')
    for i in range(12):
        a=tau*i/12.-.038
        for r in (252,260,263):d.arc(r,a-.35,a)
        d.circle(218*cos(a),218*sin(a),4.5)
        d.path([(cos(a)*r,sin(a)*r) for r in (198.,279.)],.8,.9)
    for i in range(-3,4):
        x=i*61
        y=i*23+35
        d.circle(x,y,9 if i%2 else 12)
        d.circle(x,y,3)
    d.path([(-269,-66),(258,132)],1.)
    d.save('orbit')


if __name__=='__main__':
    machine()
    celestial()
