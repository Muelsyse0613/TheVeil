"""Survey of White Elm guildhall. All coordinates are relative to its south roof."""
from collections import defaultdict
import json
from math import floor
import struct

from forge import OUT

# The municipal distribution mains remain in the hall cellar. This is the
# upper pressure return, directly over the original meter, never on a new lot.
BASE=(1.495,6.552,.887)


class HallRoof:
    def __init__(self):
        layout=json.loads((OUT/'region_F.json').read_text())
        hall=layout['instances']['done_town']['bay_hall'][0]
        assert hall[3:]==[0,1]
        self.origin=[round(a+b,5) for a,b in zip(hall,BASE)]
        doc=(OUT/'region_F.glb').read_bytes()
        length=struct.unpack_from('<I',doc,12)[0]
        info=json.loads(doc[20:20+length])
        binary=memoryview(doc)[28+length:]
        def channel(idx,fmt):
            v=info['bufferViews'][info['accessors'][idx]['bufferView']]
            a=v['byteOffset']
            return binary[a:a+v['byteLength']].cast(fmt)

        self.cells=defaultdict(list)
        prim=next(m for m in info['meshes'] if m['name']=='bay_hall')['primitives'][0]
        p=channel(prim['attributes']['POSITION'],'f')
        ids=channel(prim['indices'],'I')
        def point(i):
            return tuple(p[3*i+j]-BASE[j] for j in range(3))
        for k in range(0,len(ids),3):
            a,b,c=(point(i) for i in ids[k:k+3])
            if max(a[1],b[1],c[1])<-1.48:continue
            x,y,z=a
            u,r=b[0]-x,b[2]-z
            v,s=c[0]-x,c[2]-z
            det=u*s-r*v
            if abs(det)<1e-8:continue
            face=(x,y,z,s/det,-v/det,-r/det,u/det,b[1]-y,c[1]-y)
            for i in range(floor(min(x,b[0],c[0])*8),floor(max(x,b[0],c[0])*8)+1):
                for j in range(floor(min(z,b[2],c[2])*8),floor(max(z,b[2],c[2])*8)+1):
                    self.cells[i,j].append(face)

    def level(self,x,z):
        height=-20.
        for a,b,c,xx,xz,zx,zz,d,e in self.cells[floor(x*8),floor(z*8)]:
            dx,dz=x-a,z-c
            u=dx*xx+dz*xz
            v=dx*zx+dz*zz
            if u>=-.000002 and v>=-.000002 and u+v<=1.000002:
                height=max(height,b+u*d+v*e)
        assert height>-1.48,(x,z)
        return height

    def check(self,mesh,offset=(0,0,0)):
        # Every foot has its own folded flashing. Check all vertices, not
        # merely the centre of the assembly or the guildhall bounding box.
        for p in zip(mesh.p[::3],mesh.p[1::3],mesh.p[2::3]):
            x,y,z=(p[i]+offset[i] for i in range(3))
            assert -2.24<x<1.25 and -.317<z<1.031,(mesh.name,x,y,z)
            assert y>=self.level(x,z)-.0002,(mesh.name,x,y,z)
