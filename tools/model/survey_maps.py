"""Bake the physical surface atlas from the surveyed elevation grid.
R and G are perturbed gradient components. B stores exposure, A stream power.
The second texture stores district index, edge distance, altitude and bathymetry.
No simulation data, photographs or screen captures enter this process.
"""
from pathlib import Path
import struct, zlib
import numpy as np
from scipy import ndimage as ndi

DIR=Path(__file__).resolve().parents[2]/"art"/"surfaces"
SCALE=4
W,H=446*SCALE+1,380*SCALE+1
X0=223*.46
Z0=190*.46
PX=.46/SCALE

def chunk(name,data):
    return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
def write(name,channels):
    pixels=np.stack([np.clip(np.rint(v*255),0,255).astype('u1') for v in channels],axis=-1)
    raw=b''.join(b'\x00'+line.tobytes() for line in pixels)
    f=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,6,0,0,0))
    f+=chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'')
    (DIR/(name+'.png')).write_bytes(f)
    print(name,W,H,len(f)//1024,'KiB')
def sat(x):return np.clip(x,0.,1.)
def surface(grid,borders,towns):
    rng=np.random.default_rng(84256)
    def layer(period):
        a=rng.uniform(-1,1,(round(H/period)+1,round(W/period)+1)).astype('f4')
        return ndi.zoom(a,(H/a.shape[0],W/a.shape[1]),order=1)
    # Interpolated survey, striated bedrock and gullies eroded along the local slope.
    y=ndi.zoom(np.asarray(grid,'f4'),(H/len(grid),W/len(grid[0])),order=3)
    dy,dx=np.gradient(y,PX)
    tilt=np.hypot(dx,dy)
    relief=sat((y-1.65)*.24+tilt*.6)
    fine=layer(1.3)
    f2=layer(3.9); f3=layer(7.8); f4=layer(21.2); f5=layer(53.6)
    strata=abs(f3*.81+f2*.35+f4*.42)
    fault=.42-abs(f4*.58-f3*.25+.69*f5)
    joints=abs(.61*f2+.27*f3-.31*fine-.44*f4)
    high=y+relief*(.079*fine+.092*f2-.220*strata+.25*fault-.153*joints)
    high+=(1.-relief)*(.0091*fine+.023*f2+.035*f3)
    ny,nx=np.gradient(high,PX)
    damp=.02*np.ones_like(y)
    # Image-space routing over one frozen height field. Lower ground accumulates
    # rain from the eight neighbouring samples, then cuts darker rock channels.
    vectors=[(-1,0),(1,0),(0,1),(0,-1),(-1,-1),(1,1),(1,-1),(-1,1)]
    slopes=[np.maximum(0,high-np.roll(high,d,(0,1)))**2 for d in vectors]
    accum=sum(slopes)+1e-7
    weights=[v/accum for v in slopes]
    for _ in range(13):
        damp=.022+.968*sum(np.roll(damp*w,d,(0,1)) for w,d in zip(weights,vectors))
    flow=sat(np.log1p(damp*2.6)*1.39+f2*.09+f5*.073)
    shadow=np.zeros_like(y)
    for offset,amount in [(2,.58),(6,.33),(19,.19),(51,.09)]:
        avg=ndi.uniform_filter(high,offset*2+1)
        shadow+=np.clip(avg-high,-.23,.93)*amount
    valleys=ndi.gaussian_filter(flow,.65)
    high-=relief*.128*valleys
    ny,nx=np.gradient(high,PX)
    exposure=sat(.731-shadow*.473+f2*.047+f4*.057+fine*.065-.27*relief*(valleys-.37))
    d=np.sqrt(nx*nx+ny*ny+1.)
    write('terrain_field',(.5-.494*nx/d,.5-.494*ny/d,exposure,.08+flow*.913))
    # Find closed administrative areas in the actual engraved border network.
    def point(x,z):
        return np.clip(round((z+Z0)/PX),0,H-1),np.clip(round((x+X0)/PX),0,W-1)
    ink=np.zeros((H,W),dtype=bool)
    for path in borders:
        zs,xs=[],[]
        for i in range(len(path)-1):
            a=point(*path[i]);b=point(*path[i+1])
            count=1+max(abs(b[0]-a[0]),abs(b[1]-a[1]))
            zs.extend(np.rint(np.linspace(a[0],b[0],count)).astype('i4'))
            xs.extend(np.rint(np.linspace(a[1],b[1],count)).astype('i4'))
        ink[zs,xs]=True
    field=ndi.label(~ink)[0]
    ids=np.zeros_like(field)
    parts=set()
    for j,(k,p) in enumerate(towns.items()):
        entry=field[point(*p)]
        if entry==0 or entry in parts:raise RuntimeError(('Open province',k,entry))
        parts.add(entry)
        ids[field==entry]=j+1
    ids=ids[tuple(ndi.distance_transform_edt(ids==0,return_indices=True,return_distances=False))]
    line=ndi.distance_transform_edt(~ink)*PX
    coast=ndi.distance_transform_edt(y<-.045)*PX
    write('survey_index',(ids*40./255.,sat(line/4.6),sat((y+2.)/16.),.006+sat(coast/11.)*.989))

if __name__=="__main__":
    from atlas import TOWNS,spline,BORDERS,RAILS,RIVERS
    from relief import Relief
    b=[spline(p,.29) for p in BORDERS]
    h=Relief(TOWNS,[spline(p,.276) for p in RIVERS],[spline(path,.283) for path in RAILS.values()],spline(BORDERS[-1]+BORDERS[3][4:],.29))
    surface([[h.at(i*.46,j*.46) for i in range(-223,224)] for j in range(-190,191)],b,TOWNS)
