from pathlib import Path
import json
import numpy as np
from PIL import Image
W=Path(__file__).resolve().parent
files=list(Path('C:/Users/arsen/Pictures/Screenshots').glob('*174330.png'))
ss=Image.open(files[0]).convert('L')
ar=Image.open(W/'photos'/'images_STGALL-A1-A6_sceau-detail.jpg').convert('L')
def fit(box,target,scale):
    big=np.asarray(target,dtype=float)
    pil=Image.Resampling.LANCZOS
    tpl=np.asarray(ss.resize((round(ss.width*scale),round(ss.height*scale)),pil),dtype=float)
    h,w=tpl.shape;H,B=big.shape
    tpl-=tpl.mean()
    integ=lambda a: np.pad(a,((1,0),(1,0))).cumsum(0).cumsum(1)
    def region(a):return a[h:,w:]-a[:-h,w:]-a[h:,:-w]+a[:-h,:-w]
    var=region(integ(big**2))-region(integ(big))**2/(w*h)
    corr=np.fft.irfft2(np.fft.rfft2(big)*np.conj(np.fft.rfft2(tpl,s=big.shape,axes=(0,1))),s=big.shape,axes=(0,1))[:H-h+1,:B-w+1]
    ncc=corr/np.sqrt(np.maximum(var,1)*np.sum(tpl**2))
    j,i=np.unravel_index(np.argmax(ncc),ncc.shape)
    return (float(ncc[j,i]),i,j)
small=ar.resize((ar.width//8,ar.height//8),Image.Resampling.LANCZOS)
best=(-1,None,None,None)
for s in np.arange(.56,1.61,.025):
    score,x,y=fit(None,small,s/8)
    if score>best[0]:best=(score,s,x*8,y*8)
_,s,x,y=best
bb=(x-45,y-45,x+round(ss.width*(s+.04))+45,y+round(ss.height*(s+.04))+45)
crop=ar.crop(bb);small=crop.resize((crop.width//2,crop.height//2),Image.Resampling.LANCZOS)
for s1 in np.arange(s-.025,s+.0251,.0025):
    score,i,j=fit(None,small,s1/2)
    if score>best[0]:best=(score,s1,bb[0]+i*2,bb[1]+j*2)
print(best)
(W/'calage_capture.json').write_text(json.dumps([float(p) for p in best]),encoding='utf8')
