from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
W=Path(__file__).resolve().parent;T=W.parent/'outputs'/'Textures'
rng=np.random.default_rng(89611)
def noise(n,shape=(1024,1024)):
    arr=rng.integers(0,256,(n,n),dtype=np.uint8)
    return np.asarray(Image.fromarray(arr).resize(shape,Image.Resampling.BICUBIC),float)/255-.5
y,x=np.mgrid[0:1024,0:1024]/1024
for nom,color in [('Saphir',(32,72,123)),('Grenat',(114,33,43)),('Emeraude',(34,109,85))]:
    a=noise(7);b=noise(35);micro=noise(120)
    bands=np.exp(-((np.sin(21*x-25*y+a*1.5)+.05)/.11)**2)
    value=.91+.30*a+.17*b+.06*micro+.06*bands
    rgb=np.stack([np.clip(c*value,0,255) for c in color],axis=2)
    Image.fromarray(rgb.astype('uint8')).save(T/(nom+'_cabochon.jpg'),quality=95,subsampling=0)
    Image.fromarray(np.uint8(np.clip(43+12*a+13*b+10*bands,0,255))).save(T/(nom+'_poli.jpg'),quality=94)
# Long, slightly curving filaments across the width of each mesh lock.
wx=x+.010*np.sin(2*np.pi*y)+.004*np.sin(4*np.pi*y+5*x)
strand=np.zeros_like(x)
for f in (34,57,82,109,135):strand+=np.sin(2*np.pi*f*wx+.8*np.sin(2*np.pi*x+f))*.07
value=.87+strand+.14*np.cos(2*np.pi*wx)+.06*noise(22)
base=np.array([68,48,38])
Image.fromarray(np.uint8(np.clip(value[:,:,None]*base,0,255))).save(T/'Meches_filaments.jpg',quality=96,subsampling=0)
