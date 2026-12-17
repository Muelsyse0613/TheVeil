"""Paper tooth, shore coverage and shared-edge distance to adjacent territory."""
from PIL import Image, ImageDraw
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from geodesy import CHART,W,H

KEYS = ['', '灯港','穗谷','铁松岭','镜山口','白榆湾','长桥坪','芦泽','松风隘','黑杉谷','赤岩台','西岬','东岬']
BOUNDS = (424,312,784,576)


def districts(scale=8):
    x0,y0,x1,y1=BOUNDS
    shape=((y1-y0)*scale,(x1-x0)*scale)
    index=Image.new('L',shape[::-1])
    ink=ImageDraw.Draw(index)
    ranges={}
    for row in CHART['regions']:
        poly=[(round((x-x0)*scale-.5),round((y-y0)*scale-.5)) for x,y in row['boundary']]
        i=KEYS.index(row['name'])
        xs,ys=zip(*poly)
        ranges[i]=np.s_[min(ys)-2:max(ys)+3,min(xs)-2:max(xs)+3]
        ink.polygon(poly,i)
    data=np.array(index)
    atlas=np.zeros((*shape,3),np.uint8)
    atlas[:,:,0]=data*17
    # Resolve a boundary to two individual neighbours. Ownership of either
    # can change independently; no national frontier is painted into the map.
    for code,rect in ranges.items():
        local=data[rect]
        valid=local==code
        d,nearest=distance_transform_edt(valid,return_indices=True)
        atlas[rect][valid,1]=local[nearest[0][valid],nearest[1][valid]]*17
        atlas[rect][valid,2]=np.minimum(255,np.rint((d[valid]-.5)*16/scale)).astype(np.uint8)
        assert not np.any(atlas[rect][valid,1]==code*17)
    for row in CHART['regions']:
        x,y=row['anchor']
        assert data[(y-y0)*scale,(x-x0)*scale]==KEYS.index(row['name'])
    return Image.fromarray(atlas)


def roughness(dim=768):
    seed=np.random.default_rng(31882231)
    def fuzz(size,shape=None):
        v=seed.standard_normal((dim,dim),dtype=np.float32)
        a=gaussian_filter(v, (size,shape or size),mode='wrap')
        return a/a.std()
    def clip(a):return np.minimum(255,np.maximum(0,a+127)).astype(np.uint8)
    tooth=fuzz(.5)*31+fuzz(2.2)*18+fuzz(9)*8
    paper=fuzz(.48,3.7)*22+fuzz(5,.58)*16+fuzz(2.7)*12
    foxed=fuzz(31)*23+fuzz(11)*13+fuzz(3.3)*9+fuzz(.88)*7
    pepper=seed.uniform(size=paper.shape)
    tooth[pepper>.994]-=43
    tooth[pepper<.01]+=28
    return Image.fromarray(np.stack((clip(tooth),clip(paper),clip(foxed)),axis=2))


def shore(relief):
    plate=np.clip(relief[0]*46+127,0,255)
    return Image.fromarray(plate.astype(np.uint8)).resize((W*2,H*2),Image.Resampling.LANCZOS)


def auxiliaries(folder,model):
    districts().save(folder/'parishes.png',optimize=True)
    roughness().save(folder/'tooth.png',optimize=True)
    shore(model).save(folder/'littoral.png',optimize=True)
