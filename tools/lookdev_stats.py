"""Colour statistics for lookdev frames. Standard library only.
python3 tools/lookdev_stats.py .work/south/lookdev/base .work/south/lookdev/final A K ...
Prints HSV saturation mean and 90th percentile, value mean and the 5th and
95th percentiles of each frame, before -> after.
"""
import zlib,struct,sys,colorsys
def load(p):
    d=open(p,'rb').read();i=8;idat=b'';
    while i<len(d):
        n,t=struct.unpack('>I4s',d[i:i+8]);c=d[i+8:i+8+n];i+=12+n
        if t==b'IHDR':w,h,bd,ct=struct.unpack('>IIBB',c[:10])
        elif t==b'IDAT':idat+=c
    bpp={2:3,6:4}[ct];raw=zlib.decompress(idat);st=w*bpp;prev=bytearray(st);out=[];o=0
    for y in range(h):
        f=raw[o];row=bytearray(raw[o+1:o+1+st]);o+=1+st
        for x in range(st):
            a=row[x-bpp] if x>=bpp else 0;b=prev[x];c=prev[x-bpp] if x>=bpp else 0
            if f==1:row[x]=(row[x]+a)&255
            elif f==2:row[x]=(row[x]+b)&255
            elif f==3:row[x]=(row[x]+(a+b)//2)&255
            elif f==4:
                pa=abs(b-c);pb=abs(a-c);pc=abs(a+b-2*c)
                row[x]=(row[x]+(a if pa<=pb and pa<=pc else b if pb<=pc else c))&255
        out.append(row);prev=row
    return w,h,bpp,out
def stats(p):
    w,h,bpp,rows=load(p);S=[];V=[]
    for y in range(0,h,4):
        r=rows[y]
        for x in range(0,w,4):
            R,G,B=r[x*bpp]/255,r[x*bpp+1]/255,r[x*bpp+2]/255
            hh,s,v=colorsys.rgb_to_hsv(R,G,B);S.append(s);V.append(v)
    S.sort();V.sort();n=len(S)
    return sum(S)/n,S[int(n*.9)],sum(V)/n,V[int(n*.05)],V[int(n*.95)]

if __name__=='__main__':
    before,after,*names=sys.argv[1:]
    for name in names:
        b=stats('%s/%s.png'%(before,name));f=stats('%s/%s.png'%(after,name))
        print('%-12s sat %.3f->%.3f p90 %.3f->%.3f | val %.3f->%.3f p5 %.3f->%.3f p95 %.3f->%.3f'%(name,b[0],f[0],b[1],f[1],b[2],f[2],b[3],f[3],b[4],f[4]))
