"""Build the atlas plates locally with deterministic terrain and typography."""
from pathlib import Path
from ctypes import CDLL, c_void_p, c_float
import sys
import subprocess
import time
import os
import argparse
import hashlib
import numpy as np
from PIL import Image
from geodesy import (ground, ridges, channels, proofs,
                     CHART, W, H, R, SHEET, EXTENT, OUTPUT, SCRATCH)


def address(a):
    return c_void_p(a.ctypes.data) if a is not None else None


def engine():
    source = Path(__file__).with_name('copper.cpp')
    so = SCRATCH/'copper.dylib'
    if not so.exists() or so.stat().st_mtime < source.stat().st_mtime:
        shared = ['-dynamiclib'] if sys.platform == 'darwin' else ['-shared','-fPIC']
        subprocess.run([os.getenv('CXX','c++'),'-O3','-ffp-contract=off','-std=c++17',
                        *shared,str(source),'-o',str(so)],check=True)
    return CDLL(str(so))


def relief(lib, refresh=False, passes=1.08):
    t=time.time()
    streams = channels()
    crests = ridges()
    towns = np.asarray([r['anchor'] for r in CHART['regions']],np.float32)
    cache = SCRATCH/'relief.dat'
    fingerprint = hashlib.sha256(repr([CHART, passes, R]).encode())
    fingerprint.update(Path(__file__).with_name('geodesy.py').read_bytes())
    fingerprint.update(Path(__file__).with_name('copper.cpp').read_bytes().split(b'// printing inks')[0])
    key = cache.with_suffix('.txt')
    refresh |= (not cache.is_file() or cache.stat().st_size!=5*4*W*R*H*R or
                not key.exists() or key.read_text()!=fingerprint.hexdigest())
    land = ground() if refresh else None
    lib.cut.restype = None
    lib.cut(address(land),W*R,H*R,R,address(streams),len(streams),address(crests),len(crests),
            address(towns),len(towns),str(cache).encode(),c_float(passes))
    assert cache.stat().st_size==5*4*W*R*H*R
    key.write_text(fingerprint.hexdigest())
    print('Relief' if refresh else 'Restored heightfield','%.2fs'%(time.time()-t),flush=True)
    return np.memmap(cache, np.float32, mode='r', shape=(5,H*R,W*R))


def proof_grey(m):
    coast, course, height, runoff, light = m
    print([(np.min(layer),np.mean(layer),np.max(layer)) for layer in m])
    pixels=np.clip(198+(light-.57)*103,24,250)
    pixels[coast<=0]=98
    pixels[course<0]=67
    a=Image.fromarray(pixels.astype(np.uint8))
    a.crop((383*R,279*R,825*R,579*R)).save(SCRATCH/'grey_south.png')
    a.resize((1440,912),Image.Resampling.LANCZOS).save(SCRATCH/'grey_world.png')


def shade(lib, extent, ratio):
    t=time.time()
    x,y,u,v = extent
    w,h = round((u-x)*ratio),round((v-y)*ratio)
    rgb=np.empty((h,w,3),np.uint8)
    marks=np.zeros((h,w,4),np.uint8)
    lib.print_sheet.restype = None
    lib.print_sheet(w,h,c_float(x),c_float(y),c_float(ratio),address(rgb),address(marks))
    print('First plate',w,h,'%.2fs'%(time.time()-t),flush=True)
    return Image.fromarray(rgb), Image.fromarray(marks)


def edition(library,model,frame,ratio,name,folder,proof=False):
    from biomes import decorate
    from ornament import decorate as engrave
    first, masks = shade(library,frame,ratio)
    start = time.time()
    trees=decorate(first,masks,frame,ratio)
    print('Land cover',trees,'marks','%.2fs'%(time.time()-start),flush=True)
    del masks
    engrave(first,frame,ratio,model)
    if proof:
        first.save(SCRATCH/(name+'-proof.png'))
        w=min(1600,first.width)
        first.resize((w,round(w*first.height/first.width)),Image.Resampling.LANCZOS).save(SCRATCH/(name+'-small.png'))
    first.save(folder/(name+'.webp'),quality=96 if name=='coast' else 97,method=6)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--rebuild',action='store_true')
    ap.add_argument('--passes',type=float,default=1.08)
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--output',type=Path,default=OUTPUT)
    ap.add_argument('--only',choices=['world','coast','auxiliary'])
    args=ap.parse_args()
    SCRATCH.mkdir(parents=True,exist_ok=True)
    args.output.mkdir(parents=True,exist_ok=True)
    proofs()
    library=engine()
    model=relief(library,args.rebuild,args.passes)
    if args.proof:proof_grey(model)
    if args.only in ('auxiliary',None):
        from paper import auxiliaries
        auxiliaries(args.output,model)
    if args.only in ('world',None):
        edition(library,model,EXTENT,4,'world',args.output,args.proof)
    if args.only in ('coast',None):
        edition(library,model,SHEET,10,'coast',args.output,args.proof)


if __name__=='__main__':
    main()
