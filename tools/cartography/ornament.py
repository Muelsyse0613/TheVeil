"""Original instrument, engraved title, graticule and hydrographic figures."""
from math import cos, sin, atan2, pi, tau
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import random
from geodesy import ROOT, R, W, H

INK=(34,43,42)
BROWN=(78,54,37)
CREAM=(235,216,160)
BRASS=(178,134,75)
PAPER=(229,207,154)
HALO=(255,241,199)
BLUE=(35,65,73)
COPPER=(156,68,43)


@lru_cache(None)
def face(name,size):
    return ImageFont.truetype(str(ROOT/'art/fonts'/('North'+name+'.ttf')),size)


def circle(x,y,r,count=80,begin=0,end=tau):
    return [(x+r*cos(begin+(end-begin)*i/count),y+r*sin(begin+(end-begin)*i/count)) for i in range(count+1)]


def bezier(a,u,v,b,n=22):
    return [(a[0]*(1-t)**3+3*u[0]*(1-t)**2*t+3*v[0]*(1-t)*t*t+b[0]*t**3,
             a[1]*(1-t)**3+3*u[1]*(1-t)**2*t+3*v[1]*(1-t)*t*t+b[1]*t**3)
            for t in (i/n for i in range(n+1))]


def spiral(x,y,r,a,n,turns):
    return [(x+r*(1-t)*cos(a+turns*t*tau),y+r*(1-t)*sin(a+turns*t*tau)) for t in (i/n for i in range(n+1))]


class Plate:
    def __init__(self,im,frame,ratio):
        self.im=im
        self.ink=ImageDraw.Draw(im,'RGBA')
        self.frame=frame
        self.r=ratio

    def pos(self,x,y):
        return (round((x-self.frame[0])*self.r),round((y-self.frame[1])*self.r))

    def line(self,p,color=INK,width=.23):
        self.ink.line([self.pos(*v) for v in p],color,max(1,round(width*self.r)),joint='curve')

    def shape(self,p,color=CREAM,edge=None,width=.23):
        self.ink.polygon([self.pos(*v) for v in p],color)
        if edge:self.line(p+[p[0]],edge,width)

    def disk(self,x,y,r,color,edge=None,width=.23):
        self.ink.ellipse((*self.pos(x-r,y-r),*self.pos(x+r,y+r)),color,edge,max(1,round(width*self.r)))

    def arc(self,x,y,r,a,b,color=INK,width=.23):
        self.line(circle(x,y,r,max(12,int(abs(b-a)*r*1.8)),a,b),color,width)

    def letter(self,text,x,y,size=8,rgba=INK,font='Dial',rotation=0,stroke=0,edge=None):
        f=face(font,round(size*self.r))
        width=round(stroke*self.r)
        l,t,r,b=f.getbbox(text,stroke_width=width)
        stamp=Image.new('RGBA',(r-l+6,b-t+6))
        ImageDraw.Draw(stamp).text((3-l,3-t),text,fill=rgba,font=f,stroke_width=width,stroke_fill=edge)
        if rotation:stamp=stamp.rotate(rotation,expand=True,resample=Image.Resampling.BICUBIC)
        u,v=self.pos(x,y)
        self.im.paste(stamp,(u-stamp.width//2,v-stamp.height//2),stamp)

    def spaced(self,text,x,y,step,amount,rgba,font='Heading',arc=0,stroke=0,edge=None):
        for i,ch in enumerate(text):
            offset=i-(len(text)-1)/2
            v=y+arc*offset*offset
            rot=-atan2(arc*offset*2,step)*180/pi
            self.letter(ch,x+step*offset,v,amount,rgba,font,rot,stroke,edge)

    def graticule(self,values):
        # Retain the ruled lines on land, but almost erase their pigment in
        # the centre of the folds where routes will be plotted.
        wash=BLUE+(43,)
        pale=HALO+(47,)
        a,b,c,d=self.frame
        for axis in (0,1):
            top,left,base,right=(a,b,c,d) if axis==0 else (b,a,d,c)
            for u in range(50,1200 if axis==0 else 760,50):
                if not top-1<=u<=base+1:continue
                segments=[]
                flip=None
                for k in range(max(0,left-2),min(right+2,H if axis==0 else W),2):
                    x,y=(u,k) if axis==0 else (k,u)
                    land=values[0,y*R,x*R]>0.
                    if land!=flip:
                        if segments:self.line(segments+[(x,y)],wash if flip else pale,.07)
                        segments=[]
                        flip=land
                    segments.append((x,y))
                if segments:self.line(segments,wash if flip else pale,.07)
        for x in range(50,W,50):
            for y in range(50,H,50):
                if not a-2<=x<=c+2 or not b-2<=y<=d+2:continue
                ink=INK+(96,) if values[0,y*R,x*R]>0. else HALO+(135,)
                self.line([(x-1.31,y),(x+1.31,y)],ink,.21)
                self.line([(x,y-1.31),(x,y+1.31)],ink,.21)
                if (x%100==0 and y%100==0):self.disk(x,y,1.12,None,ink,.13)
        for x,y,phase in ((190,676,0.),(1054,98,.07854),(591,574,0.)):
            if self.r<7 and x==591:continue
            for z in range(16):
                ang=phase+z*tau/16
                u=cos(ang);v=sin(ang)
                points=[]
                for k in range(1,946 if x!=591 else 116):
                    px=x+u*k;py=y+v*k
                    if px<8 or py<8 or px>=W-8 or py>=H-8:break
                    if values[0,int(py*R),int(px*R)]>-.08:break
                    points.append((px,py))
                if len(points)>8:
                    self.line(points,HALO+(47 if x!=591 else 26,),.14 if z%2==0 else .1)

    def soundings(self,values):
        # Neither city positions nor resource inventories are written here.
        # The sparse numerals follow the shallow continental shelf.
        a,b,c,d=self.frame
        rng=random.Random(62347)
        bucket={}
        for k in range(3905):
            x=rng.uniform(27,W-27)
            y=rng.uniform(24,H-24)
            depth=-values[0,int(y*R),int(x*R)]
            if not 3.75<depth<18.5:continue
            if 974<x and y<166 or x<264 and y>603:continue
            if 529<x<683 and y>545 and y<575:continue
            if 748<x<894 and 197<y<265:continue
            if 200<x<297 and 259<y<339:continue
            key=int(x//14),int(y//12)
            if key in bucket:continue
            figure=int(depth*1.5+rng.random()*9)
            bucket[key]=figure
            if not a<x<c or not b<y<d:continue
            size=3.25 if self.r>=7 else 3.78
            self.letter(str(figure),x,y,size,BLUE+(185,) if depth<7.8 else HALO+(167,),'Dial',
                        stroke=.11,edge=INK+(82,))
            self.disk(x-2.6,y,.23,HALO+(163,))

    def margin(self):
        # A bookbinder's double rule enclosing the alternating scale bars.
        for d,width,color in [(0,12,INK),(1.7,7,BRASS),(2.3,4,INK),(3.12,3.1,PAPER),(3.7,1,INK),
                              (6.2,4.2,PAPER),(6.02,1.69,INK),(8.5,.5,BROWN),(9.3,.65,HALO),
                              (10.29,.38,INK),(11.18,.34,CREAM)]:
            self.line([(d,d),(W-d,d),(W-d,H-d),(d,H-d),(d,d)],color,width)
        for a in (0,1):
            length=H if a else W
            for reverse in (False,True):
                def mark(k,n):
                    if reverse:n=(W if a else H)-n
                    return (n,k) if a else (k,n)
                for m in range(10,length-7,5):
                    if m%10==0:self.line([mark(m,6),mark(m+5,6)],HALO,2.11)
                    if m%50==0:
                        self.line([mark(m,4.2),mark(m,14.5)],PAPER,.67)
                        for off in (-1.02,1.02):self.line([mark(m+off,8.),mark(m+off,12.)],INK,.23)
                        num=int(m/50)
                        self.letter('%02d'%num,*mark(m,17.),5.63,CREAM,'Dial',
                                    -90 if a and reverse else 90 if a else 0,.39,BLUE)
                    elif m%10==0:self.line([mark(m,7.92),mark(m,9.91)],INK,.25)
        for x in (0,W):
            for y in (0,H):
                u=-1 if x else 1
                v=-1 if y else 1
                p=lambda a,b:(x+a*u,y+b*v)
                self.shape([p(1,1),p(32,1),p(12,12),p(1,32)],INK,BRASS,.61)
                self.line([p(3,29),p(3,3),p(29,3)],PAPER,.61)
                self.disk(*p(8,8),4.11,BRASS,INK,.55)
                self.disk(*p(8,8),2.78,INK,HALO,.45)
                self.disk(*p(8,8),1.26,PAPER)
                for n in range(2):
                    point=lambda a,b:p(a,b) if n else p(b,a)
                    for j in range(3):
                        self.line([point(12+j*3.8,6),point(16+j*3.8,5)],CREAM,.6)
                    self.line([point(31,2),point(38,7),point(33,9),point(31,7),point(33,6)],BRASS,.43)

    def rose(self,x=190.,y=676.):
        def p(theta,r):return (x+r*cos(theta),y+r*sin(theta))
        self.disk(x,y,52.68,BLUE+(151,),INK,.63)
        self.disk(x,y,51.8,None,CREAM,1.)
        self.disk(x,y,50.1,None,CREAM,.24)
        self.disk(x,y,43.22,INK,CREAM,.7)
        self.disk(x,y,42.3,PAPER,INK,.43)
        self.disk(x,y,38.01,INK,BRASS,1.27)
        self.disk(x,y,34.9,BLUE,CREAM,.47)
        self.disk(x,y,25.2,BROWN,BRASS,.38)
        self.disk(x,y,18.2,INK,CREAM,.65)
        for j in range(144):
            theta=j*tau/144
            r=4. if j%9==0 else 2.45 if j%3==0 else 1.4
            self.line([p(theta,42),p(theta,42-r)],INK,.27 if j%3 else .55)
            if j%3==0:self.line([p(theta,34),p(theta,36.3)],CREAM,.24)
            if j%9==0 and j%18:self.line([p(theta,42.57),p(theta,50.21)],BRASS,.46)
        for j,ch in enumerate(['E','SE','S','SW','W','NW','N','NE']):
            theta=j*tau/8
            if j==6:continue
            self.letter(ch,*p(theta,46.55),7.55 if j%2==0 else 5.76,HALO,'Dial',0,.2,INK)
        for j in range(16):
            theta=tau*(j+.5)/16
            self.disk(*p(theta,47),.77,BRASS)
            self.disk(*p(theta,35.9),.86,CREAM)
        for grade,n,length,breadth in ((0,32,20.3,.6),(1,16,29.3,1.87),(2,8,36.8,3.1),(3,4,41.9,4.3)):
            for j in range(n):
                if grade!=3 and j%2==0:continue
                t=j*tau/n
                tip=p(t,length if grade<3 or j!=3 else 51.48)
                a=p(t+.646,3.5+breadth)
                b=p(t-.646,3.5+breadth)
                c=p(t,2.7)
                self.shape([a,tip,c],(219,183,118) if grade<3 else HALO,INK,.25)
                self.shape([b,tip,c],BRASS if grade==0 else (COPPER if grade==3 else (85,103,91)),INK,.3)
                self.line([a,tip],HALO,.38)
                self.line([b,tip],BRASS,.24)
        self.disk(x,y,7.75,INK,CREAM,.58)
        self.disk(x,y,5.1,BRASS,INK,.58)
        self.disk(x,y,3.52,COPPER,CREAM,.75)
        self.disk(x,y,1.2,CREAM)
        for s in (-1,1):
            p0=lambda a,b:(x+s*a,y-b)
            outer=bezier(p0(.21,47),p0(4.5,53),p0(8.4,54),p0(8.4,49))
            outer+=bezier(p0(8.4,49),p0(5,53),p0(3.81,50),p0(.09,45))
            self.shape(outer,CREAM,INK,.31)
        self.shape([(x,y-47),(x+2.2,y-54.5),(x,y-61),(x-2.2,y-54.5)],CREAM,INK,.47)
        self.shape([(x,y-47),(x+2.2,y-54.5),(x,y-61)],BRASS)
        self.line([(x-3.64,y-48.),(x+3.64,y-48.)],HALO,.8)

    def cartouche(self,cx=1084.,cy=95.):
        rng=random.Random(1273)
        # Laurel sprays are displaced to opposite sides of the central title.
        for s in [-1,1]:
            p=lambda u,v:(cx+s*u,cy+v)
            for n in (0,1):
                a=bezier(p(23,45),p(62,45),p(101,21),p(82,-19),38)
                if n==1:a=bezier(p(63,33),p(83,17),p(105,-14),p(72,-30),30)
                self.line(a,CREAM,1.01)
                for i in range(6 if n==0 else 13,len(a),2):
                    x,y=a[i]
                    a0=atan2(y-a[i-2][1],x-a[i-2][0])
                    for j in (-1,1):
                        u=a0+j*rng.uniform(.52,1.14)
                        dx=cos(u);dy=sin(u)
                        length=rng.uniform(5.,9.)
                        q=lambda t,v:(x+dx*t-dy*v,y+dy*t+dx*v)
                        self.shape([q(0,0),q(.63*length,1.26),q(length,0),q(.57*length,-1.44)],
                                   PAPER if j==1 else BRASS,INK,.23)
                        self.line([q(0,0),q(length*.88,0)],BROWN,.13)
        # Surveyor's hemispherical alidade, rotating star and latitude rings.
        x=cx;y=cy-29
        self.disk(x,y,24.4,INK,BRASS,.88)
        self.disk(x,y,22.91,BLUE,CREAM,.3)
        self.disk(x,y,19.15,BLUE,CREAM,.63)
        for j in range(84):
            t=tau*j/84
            a=19.92 if j%3==0 else 21.13
            self.line([(x+cos(t)*a,y+sin(t)*a),(x+cos(t)*22.89,y+sin(t)*22.89)],PAPER,.31)
        for angle in (.36,.71):
            self.line([(x+cos(a*.04*pi)*19.1*angle,y+sin(a*.04*pi)*19.1) for a in range(52)],PAPER,.18)
            self.line([(x+cos(a*.04*pi)*19.1,y+sin(a*.04*pi)*19.1*angle) for a in range(52)],PAPER,.18)
        self.line([(x-19.4,y),(x+19.4,y)],PAPER,.21)
        self.line([(x,y-19.4),(x,y+19.4)],PAPER,.21)
        t=-.56
        shuttle=lambda u,v:(x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t))
        self.shape([shuttle(-26,0),shuttle(0,2.6),shuttle(30,0),shuttle(0,-2.6)],HALO,INK,.36)
        self.shape([shuttle(-26,0),shuttle(0,2.6),shuttle(30,0)],COPPER)
        self.disk(x,y,2.7,BRASS,INK,.4)
        self.disk(x,y,1.3,HALO,INK,.28)
        # Back-turned slips of paper under the heading, with a hatched fold.
        for s in (-1,1):
            p=lambda u,v:(cx+s*u,cy+v)
            corner=bezier(p(18,-22),p(24,-38),p(46,-40),p(55,-33))
            corner+=bezier(p(55,-33),p(64,-28),p(78,-46),p(79,-41))
            self.line(corner,PAPER,.63)
            for n in [0,1,2]:
                curl=bezier(p(38,-35+n),p(55,-31+n),p(71,-48-n),p(71,-39+n))
                curl+=bezier(p(71,-39+n),p(71,-35+n),p(68,-36+n),p(68,-39+n))
                self.line(curl,BRASS if n==1 else PAPER,.26)
            self.disk(*p(28,-37),1.27,BRASS,INK,.21)
            self.shape([p(21,-38),p(24,-39.4),p(28,-37),p(24,-37.8)],PAPER,INK,.23)
            self.line([p(i,-35+(i-28)*.18) for i in range(27,44)],BRASS,.42)
            for flip in (-1,1):
                q=lambda a,b:p(a,b*flip)
                self.shape([q(53,12),q(76,11),q(91,17),q(80,21),q(86,29),q(57,25)],BRASS,INK,.47)
                for u in range(19):
                    t=u/18
                    self.line([q(56+u*.6,13+t*10),q(69+u*.8,12+14*t)],BROWN+(131,),.11)
                self.line([q(54,13),q(76,12.25),q(88,17.1),q(78.7,20.4),q(84,27.35)],PAPER,.66)
                self.line([q(58,23),q(83,27)],BROWN,.75)
                self.shape([q(49,16),q(71,15),q(60,26),q(54,27)],BROWN,INK,.41)
                for k in range(11):
                    self.line([q(67+k,13),q(59+k,24)],INK+(122,),.26)
        # Centre section. Slight bow, inner and outer rules and curled corners.
        for w,top,bottom,tint in ((70,-19,26,INK),(69,-18,25,PAPER),(67.63,-17.5,22.5,BROWN),(67,-17,21.8,HALO),(65,-16.1,21.3,CREAM)):
            def strip(h):return [(cx+j*w/60,cy+h+4.67*(j/60)**2) for j in range(-60,61)]
            self.shape(strip(top)+strip(bottom)[::-1],tint)
        for k in range(1000):
            a=rng.uniform(-63.,63.)
            b=rng.uniform(-14.,20.)+4.8*(a/60)**2
            self.line([(cx+a,cy+b),(cx+a+rng.uniform(.1,1.1),cy+b+rng.uniform(-.3,.2))],BROWN+(rng.randint(4,35),),.1)
        for s in (-1,1):
            p=lambda a,b:(cx+s*a,cy+b)
            for n in range(16):
                self.line([p(49+n,16.2),p(53+n*.72,19.7)],BROWN+(98,),.16)
                self.line([p(50+n,-11),p(53+n*.72,-7.8)],BROWN+(89,),.16)
            for flip in (-1,1):
                self.line(spiral(*p(62,4+flip*10),4.6,flip*1.54,18,s*flip*1.72),BROWN,.57)
                self.line([p(47,4+flip*14),p(56,4+flip*15)],BROWN,.32)
            self.disk(*p(57.5,3.6),3.35,INK,BROWN,.19)
            self.disk(*p(57.5,3.6),2.73,PAPER,COPPER,.27)
            for j in range(8):
                a=j*pi/4
                length=6.8 if j%4==0 else 5.83 if j%2==0 else 3.76
                tip=p(57.5+cos(a)*length,3.6+sin(a)*length)
                p0=p(57.5+cos(a+.69)*1.5,3.6+sin(a+.69)*1.5)
                p1=p(57.5+cos(a-.69)*1.5,3.6+sin(a-.69)*1.5)
                self.shape([p0,tip,p1],COPPER if j%2 else BROWN)
            self.disk(*p(57.5,3.6),1.1,CREAM,INK,.36)
        from titling import lettering
        lettering(self,cx,cy)
        for s in (-1,1):
            self.line([(cx+s*46,cy+18.1),(cx+s*19,cy+16.5),(cx,cy+16.3)],BROWN,.31)
            self.line([(cx+s*43,cy-11.1),(cx+s*19,cy-12.1),(cx,cy-12.2)],BROWN,.24)
        self.shape([(cx-39,cy+24),(cx,cy+25),(cx+39,cy+24),(cx+38,cy+40),(cx,cy+39),(cx-38,cy+40)],BLUE,BRASS,.42)
        self.spaced('南岸测绘局',cx,cy+31.4,13.5,9.61,HALO,'Heading',-.12,.07)
        # Suspended rose at the foot of the title.
        for s in (-1,1):
            p=lambda a,b:(cx+s*a,cy+b)
            self.line(bezier(p(0,45),p(16,44),p(22,44),p(28,45)),CREAM,.43)
            self.line(bezier(p(0,46),p(16,48),p(22,47),p(27,46)),BRASS,.37)
            self.line(spiral(*p(31,46),3.32,pi if s==1 else 0.,22,-1.75*s),CREAM,.4)
        self.shape([(cx,cy+39),(cx+8.3,cy+45),(cx,cy+51),(cx-8.3,cy+45)],INK,BRASS,.7)
        self.disk(cx,cy+45,3.7,COPPER,CREAM,.39)
        self.disk(cx,cy+45,1.4,PAPER)


def decorate(im, frame, ratio, relief):
    plate=Plate(im,frame,ratio)
    plate.graticule(relief)
    plate.soundings(relief)
    if frame == (0,0,W,H):
        plate.rose()
        plate.cartouche()
        plate.margin()
