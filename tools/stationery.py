"""Original game materials. Fibres, sized drawing stock, japanned metal and brass.
Offline tool, requires numpy and scipy. All noise sources are deterministic.
"""
from pathlib import Path
import struct,zlib
import numpy as np
from scipy.ndimage import gaussian_filter as blur
ROOT=Path(__file__).resolve().parents[1]/'art'/'stationery'
ROOT.mkdir(exist_ok=True)

def chunk(name,data):
    return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)

def store(name,a):
    h,w,depth=a.shape
    pixels=np.clip(np.rint(a),0,255).astype('u1')
    raw=b''.join(b'\x00'+line.tobytes() for line in pixels)
    header=struct.pack('>IIBBBBB',w,h,8,2 if depth==3 else 6,0,0,0)
    out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw,7))+chunk(b'IEND',b'')
    (ROOT/(name+'.png')).write_bytes(out)

rng=np.random.default_rng(178913)
size=(1024,1024)
def noise(a=0.,b=0.):
    base=rng.standard_normal(size,dtype='f')
    if a:base=blur(base,(a,b or a),mode="wrap")
    return (base-base.mean())/base.std()
def clip(a):
    return np.clip(a,0,1)
def color(a):
    return np.array(a,dtype='f')
def mix(a,b,t):return a+(b-a)*t[...,None]

y,x=np.indices(size,dtype='f')
wire=1.2*np.sin(x*1.17+.091*noise(2))+.78*np.cos(.455*y+.045*noise(2))
damp=noise(54)*.58+noise(23)*.33+.23*noise(8)+.16*noise(3)
speck=clip((noise(.71)-2.37)*.83)
fibre=.61*noise(.44,1.57)+.31*noise(1.56,.52)+wire*.07+noise(.92)*.21
fox=clip(-1.56-damp*.92+.25*noise(2)+.16*noise(.9))
rough=3.65*fibre+noise(.4)*2.1+noise(4)*1.61+wire+4*damp-fox*16-speck*37
paper=color([229,215,184])+rough[...,None]*color([.77,1.,1.14])
paper+=damp[...,None]*color([1.,3.2,6.1])
paper-=clip(-1.6+noise(4))[:,:,None]*color([4.3,5.8,6.])
store('rag',paper)
store('fibres',np.stack((131+rough*7,119+42*damp+7*noise(.93),139+fibre*36+noise(1.3)*22-112*speck),axis=-1))
# A black iron backing plate with marbled reflections on the rolled lacquer.
size=(256,1024)
y,x=np.indices(size,dtype='f')
f=y/255.
grain=noise(.53,6.)
rough=3.8*noise(.54)+2.2*noise(1.4)+2.8*noise(6)+3.2*noise(13)+grain*2.1
scratch=clip((noise(.32,7.)-2.83)*1.65)
oxide=clip(-1.51+noise(8)*.63+noise(31)*.44+noise(.89)*.48)
cast=clip(.66-.61*f+.32*np.exp(-((f-.12)**2)/.007)+.06*noise(53))
iron=mix(color([10,13,15]),color([41,50,50]),cast)+rough[...,None]*.54
iron+=oxide[...,None]*color([25,13,6])+scratch[...,None]*color([27,24,21])
store('iron',iron)
polish=.25+.28*(1.-f)+.15*np.exp(-((f-.76)**2)/.019)+.24*np.exp(-((f-.18)**2)/.013)
polish+=.058*noise(22,64)+.039*noise(1.,27.)+.038*grain+.03*noise(.42)
brass=mix(color([54,29,15]),color([252,215,130]),clip(polish))
brass+=.9*rough[...,None]+scratch[...,None]*color([35,29,17])-oxide[...,None]*color([61,30,5])
store('brass',brass)
for n,c in [('claret',([42,17,17],[137,58,34])),('teal',([11,28,30],[48,83,74]))]:
    face=mix(color(c[0]),color(c[1]),clip(.2+.72*cast+.051*noise(16)))
    store(n,face+rough[...,None]*.58+scratch[...,None]*19)

