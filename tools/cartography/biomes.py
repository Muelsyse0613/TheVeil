"""Individual engraved woods, agricultural tenancies and reed beds."""
import random
from math import pi, sin, cos, ceil, hypot
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

from geodesy import CHART


def tree(style, variant):
    rng=random.Random(8793+variant+501*style)
    a=Image.new('RGBA',(120,136))
    d=ImageDraw.Draw(a)
    # Blunt copperplate impression underneath the finer, disconnected twigs.
    d.ellipse((20,117,111,127),(42,38,26,61))
    d.line([(59,117),(108,122)],(29,36,29,143),4)
    d.line([(32,124),(73,124)],(37,36,28,171),3)
    trunk=(56,48,35,222)
    if style==0:  # fir
        x0=rng.uniform(52,66)
        d.line([(x0,6),(60,121)],trunk,5)
        edge=(30,49,41,249)
        inner=rng.choice([(52,79,63),(68,84,61),(65,83,63),(53,82,73),(67,88,70)])
        light=rng.choice([(171,176,126),(141,153,109),(197,179,125)])
        for j in range(8,-1,-1):
            x=x0+(60-x0)*j/9
            y=9+10.1*j
            reach=(9+j*3.7)*rng.uniform(.79,1.09)
            for s in (1,-1):
                x1=x+s*reach
                y1=y+reach*rng.uniform(.34,.66)+13
                limb=[(x,y),(x+s*reach*.31,y+9),(x+s*reach*.57,y+10),
                      (x+s*reach*.55,y+14),(x+s*reach*.85,y1-6),
                      (x1,y1),(x+s*reach*.81,y1-1),(x1,y1+5),
                      (x+s*reach*.58,y1),(x+s*reach*.49,y1+2),(x+s*reach*.4,y1-1),(x,y+18)]
                d.polygon(limb,edge)
                d.line(limb[:6],edge,4)
                d.line([(x,y+2),(x+s*reach*.47,y+12),(x1,y1)],inner,6)
                if s<0:
                    d.line([(x-1,y+1),(x+s*reach*.66,y+12),(x1+3,y1-5)],light,4)
    elif style==1:  # elm
        d.line([(58,31),(59,120)],trunk,6)
        edge=(39,53,39,239)
        fill=rng.choice([(101,113,74),(103,122,84),(96,110,75),(74,102,75),(115,122,76)])
        for x,y in [(28,57),(81,73),(57,66),(32,43),(75,41),(59,30)]:
            x+=rng.randrange(-6,7)
            y+=rng.randrange(-6,7)
            r=rng.randrange(16,29)
            d.line([(x,y),(59,106)],edge,3)
            contour=[]
            for j in range(24):
                a0=j*pi/12
                rr=r*rng.uniform(.74,1.15)
                contour.append((x+cos(a0)*rr,y+sin(a0)*rr*1.2))
            d.polygon(contour,fill)
            d.line(contour+[contour[0]],edge,5)
            d.line(contour[9:17],(196,188,127,230),4)
            for k in range(6):
                dx=x+rng.uniform(-.36,.64)*r
                dy=y+rng.uniform(-.48,.68)*r
                d.line([(dx,dy),(dx-7,dy+10)],edge if dx>x else (157,169,111),2)
    else:  # beds of reeds
        d=ImageDraw.Draw(a)
        for j in range(8):
            bx=rng.randint(37,82)
            h=rng.randint(21,64)
            ink=rng.choice([(62,85,70),(103,107,67),(55,78,60),(84,104,74)])
            d.line([(61,113),((bx+61)/2,105-h*.46),(bx,113-h)],ink,3)
            if j%3==0:d.ellipse((bx-3,108-h,bx+3,121-h),trunk)
        for j in range(4):
            x=rng.randrange(14,58)
            y=96+j*7
            d.line([(x,y),(x+42,y+1)],(202,201,155,200) if j%2 else (48,78,66,175),3)
    return a


def stamp_box(glyph,size):
    h=max(3,round(size))
    w=max(3,round(h*.87))
    token=glyph.resize((w,h),Image.Resampling.LANCZOS)
    return token, token.getchannel('A'), w//2, round(h*.91)


def forest(im, marks, frame, ratio):
    x0,y0,x1,y1=frame
    # Cell positions and acceptance are based on chart units. Both editions of
    # the plate therefore contain the same clusters and the same forest gaps.
    rng=np.random.default_rng(392811)
    atlas=np.asarray(marks)
    blotches=[]
    for index in range(2):
        step=.87 if index==0 else 1.27
        density=[.88,.57][index]
        rows=ceil(CHART['canvas'][1]/step)
        cols=ceil(CHART['canvas'][0]/step)
        sample=rng.random((rows,cols,6),dtype=np.float32)
        xx=(np.arange(cols,dtype=np.float32)[None,:]+sample[:,:,0])*step
        yy=(np.arange(rows,dtype=np.float32)[:,None]+sample[:,:,1])*step
        keep=(xx>x0)&(yy>y0)&(xx<x1)&(yy<y1)
        y,x=np.nonzero(keep)
        data=sample[y,x]
        xx=xx[y,x]
        yy=yy[y,x]
        x=((xx-x0)*ratio).astype(np.int32)
        y=((yy-y0)*ratio).astype(np.int32)
        kind=atlas[y,x]
        probability=(kind[:,0].astype(np.float32)/255)**1.55*density
        reeds=np.where(data[:,2]<.22*kind[:,1].astype(np.float32)/255)[0]
        style=(data[:,5]>(.41+.45*(kind[:,2].astype(np.float32)/255))).astype(np.uint8)
        style[reeds]=2
        keep=data[:,2]<probability
        keep[reeds]=True
        height=(.83+data[:,4]*.92)*(1.15 if index==0 else .91)
        var=(data[:,3]*19).astype(np.uint8)
        for city in CHART['regions']:
            a,b=city['anchor']
            keep &= (xx-a)**2+(yy-b)**2>(5.5+1.67*data[:,4])**2
        blotches.append(np.column_stack([y[keep],x[keep],style[keep],var[keep],np.rint(height[keep]*ratio)]))
    garden=np.vstack(blotches).astype(int)
    garden=garden[garden[:,0].argsort(kind='stable')]
    trees={(s,j):tree(s,j) for s in range(3) for j in range(19)}
    cache={}
    for y,x,style,var,h in garden:
        key=(style,var,h)
        if key not in cache:cache[key]=stamp_box(trees[style,var],h)
        tile,mask,dx,dy=cache[key]
        im.paste(tile,(int(x-dx),int(y-dy)),mask)
    return len(garden)


# Aligned with the low river. The long edges of the tenancies trace the
# drainage angle. These are historical fields, not current output or stock.
MEADOWS=[
    ((491,473),(501,483),(484,499),(470,489)),
    ((502,482),(517,490),(511,501),(494,495)),
    ((518,491),(528,496),(522,511),(510,506)),
    ((529,496),(543,500),(537,519),(524,513)),
    ((544,501),(560,511),(552,525),(539,518)),
    ((561,512),(573,519),(565,535),(554,527)),
    ((490,478),(499,493),(480,509),(465,496)),
    ((497,497),(511,502),(500,515),(484,508)),
    ((510,506),(522,511),(516,523),(503,517)),
    ((523,514),(537,520),(531,533),(518,526)),
    ((542,519),(555,528),(548,540),(535,534)),
    ((504,452),(516,456),(508,467),(496,459)),
    ((516,456),(529,461),(522,473),(511,466)),
    ((528,461),(539,463),(535,478),(523,475)),
    ((511,469),(522,474),(516,483),(506,476)),
    ((523,476),(535,480),(530,487),(519,483)),
    ((547,473),(560,477),(554,492),(540,489)),
    ((561,477),(577,483),(568,497),(555,491)),
    ((575,484),(581,495),(570,502),(564,495)),
    ((561,495),(573,504),(568,507),(556,500)),
    ((584,500),(592,510),(579,505),(576,498)),
    ((574,521),(592,530),(584,541),(573,536)),
    ((580,513),(596,521),(590,529),(577,522)),
    ((600,505),(611,511),(608,518),(598,518)),
    ((610,512),(619,517),(615,524),(608,523)),
    ((591,491),(607,497),(598,508),(584,500)),
    ((608,497),(621,507),(613,514),(601,508)),
    ((615,481),(628,487),(620,499),(606,492)),
    ((628,488),(641,495),(638,505),(625,500)),
    ((629,476),(641,483),(632,490),(619,484)),
    ((501,420),(514,432),(500,451),(485,445)),
    ((466,421),(477,427),(473,439),(461,435)),
    ((559,439),(575,442),(567,461),(551,457)),
    ((451,527),(462,521),(475,536),(463,544)),
    ((688,493),(698,492),(699,511),(684,515))
]
CROPS=['bd9358','b3aa68','ccb270','8e965e','b4b779','c0aa62','a58c54','7e905d','aa8e5a']


def point(quad,u,v):
    a,b,c,d=quad
    return tuple((1-v)*(x*(1-u)+y*u)+v*(z*u+t*(1-u)) for x,y,z,t in zip(a,b,c,d))


def crops(im, marks, frame, ratio):
    x0,y0,x1,y1=frame
    rng=random.Random(34385)
    field=Image.new('RGBA',im.size)
    d=ImageDraw.Draw(field)
    width=max(1,round(.064*ratio))
    edge=max(1,round(.13*ratio))
    for j,quad in enumerate(MEADOWS):
        columns=rng.randrange(2,6)
        knots=[0]+[(k+rng.uniform(-.25,.25))/columns for k in range(1,columns)]+[1]
        p0=lambda u,v: point(quad,u,v)
        parts=[]
        for c,(l,r) in enumerate(zip(knots,knots[1:])):
            split=rng.choice([.38,.46,.57,None,None])
            strips=[(0,1)] if split is None else [(0,split),(split,1)]
            for t,b in strips:
                if rng.random()<.12:continue
                u0=l+.018
                u1=r-.018
                v0=t+.012
                v1=b-.012
                parts.append([p0(u0,v0),p0(u1,v0),p0(u1,v1),p0(u0,v1)])
        for p in parts:
            px=lambda a,b:[round((a-x0)*ratio),round((b-y0)*ratio)]
            pts=[px(a,b) for a,b in p]
            color=rng.choice(CROPS)
            alpha=183 if j<19 else 155 if j<30 else 87
            tint=tuple(bytes.fromhex(color))
            d.polygon(pts, tint+(alpha,))
            if rng.random()<.57:p=p[1:]+p[:1]
            n=max(3,round(hypot(p[0][0]-p[1][0],p[0][1]-p[1][1])/.55))
            for k in range(1,n):
                ink=(233,209,150,161) if k%2 else (99,78,43,161)
                d.line([*px(*point(p,k/n,.035)),*px(*point(p,k/n,.965))],ink[:3]+(int(alpha*.74),),width)
            d.line(pts+[pts[0]],(79,76,44,round(alpha*.81)),edge)
    valid=marks.getchannel('A')
    avoid=ImageDraw.Draw(valid)
    for city in CHART['regions']:
        x,y=city['anchor']
        a=(x-x0)*ratio; b=(y-y0)*ratio; r=6.5*ratio
        avoid.ellipse((a-r,b-r,a+r,b+r),0)
    mask=ImageChops.multiply(valid,field.getchannel('A'))
    im.paste(field,(0,0),mask)
    tree=marks.getchannel('R')
    tree=ImageChops.subtract(tree,mask.point(lambda p:min(p*4,255)).filter(ImageFilter.MaxFilter(3)))
    marks=Image.merge('RGBA',(tree,*marks.split()[1:]))
    return marks


def decorate(im, marks, frame, ratio):
    marks = crops(im,marks,frame,ratio)
    trees = forest(im,marks,frame,ratio)
    return trees
