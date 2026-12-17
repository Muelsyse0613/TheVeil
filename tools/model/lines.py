"""Pack the railway bed distances for scaled map lines and the broken-track marks.
Channel R is distance, G is pitch down the line, B is route index, A is the
dash phase along *administrative* boundaries. Taken from actual rail centres.
"""
import json
from math import hypot,pi
import numpy as np
from atlas import spline,BORDERS
from survey_maps import DIR,PX,X0,Z0,W,H,write
from pathlib import Path

def leading(paths,reach):
    gap=np.full((H,W),1.e6,'f')
    code=np.zeros_like(gap);dashes=np.ones_like(gap)
    for j,chain in enumerate(paths):
        length=0.
        r=int(np.ceil(reach/PX))+3
        for p,q in zip(chain[:-1],chain[1:]):
            x,z=p;a,b=q[0]-x,q[1]-z;L=hypot(a,b)
            if L<.0001:continue
            i=round((z+Z0)/PX);k=round((x+X0)/PX)
            if i< -r or i>=H+r or k< -r or k>=W+r:continue
            v=slice(max(i-r,0),min(i+r+1,H)),slice(max(k-r,0),min(k+r+1,W))
            s,t=np.ogrid[v]
            dx=t*PX-X0-x;dz=s*PX-Z0-z
            u=((a*dx+b*dz)/(L*L)).clip(0.,1.)
            d=(dx-u*a)**2+(dz-u*b)**2
            valid=d<gap[v]
            gap[v][valid]=d[valid]
            code[v][valid]=(j+1)/6.
            dashes[v][valid]=.503+.493*np.cos((length+L*u[valid])*2*pi/(1.62 if reach>1 else 1.33))
            length+=L
    return np.sqrt(gap),code,dashes

if __name__=='__main__':
    routes=json.loads((DIR.parent/'models'/'region_W.json').read_text())['props']
    rail,num,dash=leading([[(x,z) for x,y,z in routes[k]] for k in ('ab','ac','ad','de')],1.7)
    border,_,pulse=leading([spline(p,.15) for p in BORDERS],.82)
    write('alignment',(np.clip(rail/1.6,0,1),dash,num,.017+.979*pulse))

