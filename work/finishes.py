"""Make repeatable, tileable material maps for the model. No human geometry."""
from pathlib import Path
import numpy as np
from PIL import Image

out=Path(__file__).resolve().parents[1]/'outputs'/'Textures'
n=2048
rng=np.random.default_rng(896)
y,x=np.mgrid[:n,:n].astype('float32')*(2*np.pi/n)
def field(scale):
    result=np.zeros_like(x)
    for k in range(9):
        i,j=rng.integers(-scale,scale+1,2)
        result+=np.sin(i*x+j*y+rng.uniform(0,6.28)).astype('float32')/5
    return result
def gray(name,val):
    Image.fromarray(np.uint8(np.clip(val,0,255))).save(out/name)
def normal(name,h,strength):
    dx=(np.roll(h,1,1)-np.roll(h,-1,1))*strength
    dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    l=np.sqrt(1+dx*dx+dy*dy)
    pix=np.stack((dx/l,dy/l,1/l),axis=2)
    Image.fromarray(np.uint8(np.clip((pix+1)*127.5,0,255))).save(out/name)
for name,freq,dye in [('Manteau',46,[163,119,59]),('Tunique',56,[60,49,76])]:
    a=freq*x+.32*field(6)+.11*field(28)
    b=(freq+2)*y+.26*field(7)+.16*field(26)
    warp=np.maximum(0,np.cos(a))**.47
    weft=np.maximum(0,np.cos(b))**.47
    cross=.5+.46*np.cos(a/2)*np.cos(b/2) if freq%2==0 else .5+.38*np.cos(27*x)*np.cos(28*y)
    fiber=.032*(np.sin(7*a+1.4*np.sin(b/2))+np.sin(6*b+1.3*np.sin(a)))
    h=warp*cross+weft*(1-cross)+fiber+.046*field(19)
    light=1+.12*(h-h.mean())+.028*field(5)+.026*field(21)+.012*rng.normal(size=x.shape)
    col=np.stack([v*light for v in dye],axis=-1)
    if name=='Tunique':
        # Small woven groups after the decorated sleeve on BnF Latin 1152, f. 3v.
        motif=np.zeros_like(x)
        for cx,cy in [(1.6,1.45),(4.72,4.58)]:
            for dx,dy in [(0,-.19),(-.17,.16),(.17,.16)]:
                ell=((x-cx-dx)/.090)**2+((y-cy-dy)/.160)**2
                motif=np.maximum(motif,np.clip(1.8-ell,0,1))
        thread=light*(.90+.12*np.cos(a))
        col=col*(1-motif[:,:,None])+np.array([180,145,78])*thread[:,:,None]*motif[:,:,None]
    Image.fromarray(np.uint8(np.clip(col,0,255))).save(out/(name+'_couleur_2048.jpg'),quality=96,subsampling=0)
    normal(name+'_normales_2048.png',h,1.8)
    gray(name+'_rugosite_2048.png',188+14*h+5*field(16))
hammer=.45*field(9)+.23*field(22)+.034*field(85)+.005*field(350)
normal('Or_normales_2048.png',hammer,3.7)
gray('Or_rugosite_2048.png',77+8*field(9)+6*field(30)+3*np.sin(212*y+.4*field(9)))
