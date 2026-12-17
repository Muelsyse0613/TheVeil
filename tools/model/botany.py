"""Branch meshes, deciduous crowns, reeds, boulders and forest undergrowth."""
from forge import *

def card(m,root,tip,side,width,c,tile,bend=.15,shade=.51):
    # A creased leaf spray, with a high centre rib and downward curled outer tips.
    u0,v0=(tile%2)*.5,(tile//2)*.5
    for s in [-1,1]:
        a=add(root,scale(side,s*width*.42))
        b=add(tip,scale(side,s*width*.59))
        a=add(a,(0,-bend*.28,0))
        b=add(b,(0,-bend,0))
        count=len(m.p)
        m.face([root,a,b,tip],c,LEAF,Y,[shade,shade+.13,1.03,1.16])
        if count==len(m.p):continue
        for j,(u,v) in enumerate([(.25,.496),(.25+s*.246,.496),(.25+s*.246,.003),(.25,.003)]):
            m.uv[-8+2*j]=u0+u
            m.uv[-7+2*j]=v0+v
            n=tuple(m.n[-12+3*j+k] for k in range(3))
            spread=unit(sub(tip,root))
            new=unit(add(scale(n,.28),m.vec(add(scale(spread,.44),(.023,1,.01)))))
            for k in range(3):m.n[-12+3*j+k]=new[k]

def pine_tree(i,far=False):
    m=Mesh(('fir' if far else 'pine')+str(i))
    rng=random.Random(7303+71*i)
    height=rng.uniform(4.7,6.52)
    width=rng.uniform(1.02,1.43)
    c=['255044','344f3c','355951','536345','3c5d4e','3b5140'][i]
    lean=(rng.uniform(-.14,.14),height,rng.uniform(-.14,.14))
    m.rod((0,-.14,0),lean,.122,'664e3c',BARK,6,.014)
    layers=7 if far else 13
    for j in range(layers):
        t=j/layers
        y=.20+t*.783
        count=4 if far else (6 if j<=6 else 5)
        for b in range(count):
            a=b*TAU/count+j*2.06+rng.uniform(-.31,.31)
            radius=(1-t)**.82*width*rng.uniform(.67,1.37)+.078
            start=scale(lean,y+rng.uniform(-.042,.051))
            drop=radius*(.27-.49*t)-t*.21
            tip=add(start,(radius*cos(a),-drop+rng.uniform(-.35,.166),radius*sin(a)))
            side=unit((-sin(a),rng.uniform(-.46,.46),cos(a)))
            col=tint(c,rng.uniform(.67,1.24)*(.69+t*.65))
            card(m,start,tip,side,radius*(1.63 if far else 1.02),col,0,.44*radius,.32)
            if not far and b%3==1 and j<8:
                side=unit(add(side,(0,rng.uniform(-1.64,1.64),0)))
                card(m,mix(start,tip,.26),add(tip,(.063,.15,0)),side,radius*.87,col,0,.14,.49)
    for i in range(3):
        a=i*2.09
        card(m,scale(lean,.858),add(lean,(cos(a)*.19,.16,sin(a)*.19)),(-sin(a),0,cos(a)),.47,tint(c,1.21),0,.04,.7)
    return m

def sycamore(i):
    m=Mesh('elm'+str(i))
    rng=random.Random(102+i)
    c=['798452','647446','7d8139','5a734c'][i]
    prev=(0,-.12,0)
    for j in range(6):
        base=(.085*sin(j*1.25),.53+j*.5,.108*cos(j*1.45))
        m.rod(prev,base,.132-j*.016,'674733',BARK,7,.107-j*.016)
        prev=base
        if j<1:continue
        for k in range(2):
            a=k*pi+j*2.31+rng.random()
            rad=rng.uniform(.83,1.36)*(1-j*.109)
            fork=add(base,(cos(a)*rad,.36+rng.random()*.76,sin(a)*rad))
            m.rod(base,fork,.06,'654c3a',BARK,5,.032)
            for t in range(4):
                b=a+1.62*t+rng.uniform(-.5,.5)
                spread=rng.uniform(.35,.78)
                top=add(fork,(cos(b)*spread,rng.uniform(.43,1.),sin(b)*spread))
                m.rod(fork,top,.034,'58483c',BARK,4,.007,False)
                for side in (-1,1):
                    tip=add(top,(side*.24*cos(b),.19,side*.24*sin(b)))
                    card(m,mix(fork,top,.05),tip,(-sin(b+side*.7),0,cos(b+side*.7)),rng.uniform(.81,1.41),tint(c,rng.uniform(.57,1.23)),1,.31)
    return m

def weeds(i):
    m=Mesh('bush'+str(i))
    rng=random.Random(128+i)
    for j in range(5 if i<2 else 12):
        a=j*2.41
        off=rng.uniform(0,.26)
        v=(cos(a)*off,0,sin(a)*off)
        b=rng.uniform(.21,.53) if i<2 else rng.uniform(.32,.73)
        card(m,add(v,(0,-.03,0)),add(scale(v,1.52),(0,b,0)),(-sin(a),0,cos(a)),b*1.41,
             tint(['87915d','ad9358','5a6f42','765637'][i],rng.uniform(.73,1.14)),2 if i<2 else 3,.12)
    return m

def crag(i):
    m=Mesh('crag'+str(i))
    rng=random.Random(2090+i)
    count=9
    levels=[]
    for y,r in [(-.33,.92),(.29,1.),(.68,.82),(.93,.53)]:
        ring=[]
        for k in range(count):
            a=TAU*(k+rng.uniform(-.19,.19))/count
            f=r*rng.uniform(.89,1.19)
            ring.append((cos(a)*f-y*.15,y+rng.uniform(-.147,.147),.77*f*sin(a)+y*.23))
        levels.append(ring)
    for low,high in zip(levels,levels[1:]):
        for j in range(count):
            for pts in [(low[j-1],low[j],high[j]),(high[j],high[j-1],low[j-1])]:
                m.face(pts,tint('88847a',rng.uniform(.58,1.18)),ROCK,(low[j][0],.51,low[j][2]))
    for j in range(count):m.face([levels[-1][j-1],levels[-1][j],(0,1.07,.1)],'858279',ROCK,Y)
    return m

def forest_library():
    return [f(i) for f in (pine_tree,sycamore,weeds,crag) for i in range(4)]+[pine_tree(i,True) for i in range(4)]

def dress_hills(p,fun,avoid):
    rng=random.Random(8061+ord(p.id))
    trees=[]
    for i in range(4):
        group=p.inst['']
        for inst in group.pop('pine%d'%i,[]):
            x,y,z,rot,size=inst
            if avoid(x,z) or y<-.68:continue
            dist=hypot(x,z)
            if dist<21 and rng.random()<.44:continue
            if trees and min((x-a)**2+(z-b)**2 for a,b in trees[-105:])<.47:continue
            trees.append((x,z))
            kind='pine' if dist<38 else 'fir'
            p.put(kind+str(i),x,y+.12,z,rot,size*(.76 if dist<20 else .92))
    for j in range(3500):
        x=rng.uniform(-37,37);z=rng.uniform(-34,33)
        y=fun(x,z)
        if avoid(x,z) or y<p.water-.54:continue
        slope=abs(y-fun(x+1,z))+abs(y-fun(x,z+1))
        if slope>.77 or y<-.51:
            p.put('crag%d'%rng.randrange(4),x,y-.31,z,rng.random()*pi,rng.uniform(.15,1.15))
        elif j%7==0 and slope<.27:
            p.put('elm%d'%rng.randrange(4),x,y-.12,z,rng.random()*pi,rng.uniform(.48,1.22))
        elif y>p.water+.24:
            p.put('bush%d'%rng.randrange(4),x,y-.034,z,rng.random()*pi,rng.uniform(.61,1.75))
