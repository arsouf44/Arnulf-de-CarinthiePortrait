from pathlib import Path
from PIL import Image
import numpy as np
import shutil,zipfile
o=Path('outputs/Textures');o.mkdir(exist_ok=True)
for src,dst in [('skin.jpg','Peau_couleur_4096.jpg'),('bump16.png','Peau_deplacement_6000.png'),('bump.png','Peau_relief_source.png')]:
    shutil.copyfile(Path('work')/src,o/dst)
im=Image.open('work/bump16.png').resize((4096,4096), Image.Resampling.LANCZOS)
h=np.asarray(im,dtype=np.float32)/65535
normal=np.empty((4096,4096,3),dtype=np.uint8)
for a,b in zip(range(0,4096,128),range(128,4097,128)):
    y=(h[np.maximum(np.arange(a,b)-1,0)]-h[np.minimum(np.arange(a,b)+1,4095)])*1.7
    x=(np.roll(h[a:b],1,axis=1)-np.roll(h[a:b],-1,axis=1))*1.7
    l=np.sqrt(1+x*x+y*y)
    normal[a:b]=np.stack((x/l,-y/l,1/l),axis=2)*127+128
Image.fromarray(normal).save(o/'Peau_normales_4096.png')
Image.fromarray(np.uint8(np.clip(.48+(h-.5)*.13,0,1)*255)).save(o/'Peau_rugosite_4096.png')
del normal,h
# One square sample of a repeating plain weave as an illustrative cloth.
n=1024
y,x=np.mgrid[:n,:n]/n*32
warp=np.maximum(0,np.cos(2*np.pi*x))**.45
weft=np.maximum(0,np.cos(2*np.pi*y))**.45
order=np.cos(np.pi*(x-.05))*np.cos(np.pi*(y-.05))>0
height=np.where(order,np.maximum(warp,.63*weft),np.maximum(weft,.63*warp))
grain=np.random.default_rng(896).normal(0,.032,(n,n))
height=np.clip(.20+.68*height+grain,0,1)
Image.fromarray(np.uint8(height*255)).save(o/'Armure_toile_relief.png')
for name,base in [('Manteau_garance',(102,43,48)),('Tunique_lin',(190,159,119))]:
    Image.fromarray(np.uint8(np.clip(np.array(base)[None,None,:]*(.83+.32*height[:,:,None]),0,255))).save(o/(name+'.png'))
print('textures prêtes')
