"""Colour treatment and channel-preserving delivery copies of the Poly Haven
photographic fabric maps. Preserve the original captures in Ressources."""
from pathlib import Path
from PIL import Image
import numpy as np,json,hashlib,csv
W=Path(__file__).resolve().parent
O=W.parent/'outputs';raw=O/'Ressources'/'Textiles_Poly_Haven';T=O/'Textures'
sources=[]
for label,role in [('satin','Manteau'),('lin','Tunique')]:
    files=json.loads((W/(label+'-files.json')).read_text(encoding='utf8'))
    for channel,ext in [('Diffuse','jpg'),('nor_gl','png'),('Rough','jpg'),('anisotropy_strength','jpg'),('anisotropy_rotation','jpg')]:
        data=files[channel]['4k'][ext];p=raw/(label+'_'+channel+'.'+ext)
        digest=hashlib.md5(p.read_bytes()).hexdigest()
        assert digest==data['md5'] and p.stat().st_size==data['size'],p
        sources.append((role,channel,p.name,data['url'],digest))
    convert=[('nor_gl','normales'),('Rough','rugosite'),('anisotropy_strength','anisotropie'),('anisotropy_rotation','orientation')]
    for chan,dst in convert:
        inputp=raw/(label+'_'+chan+('.png' if chan=='nor_gl' else '.jpg'))
        im=Image.open(inputp).convert('RGB' if chan=='nor_gl' else 'L')
        im.save(T/(role+'_'+dst+'_photo4K.jpg'),quality=95,subsampling=0)
    im=Image.open(raw/(label+'_Diffuse.jpg')).convert('RGB')
    w,h=im.size
    # Preserve variations within the photographic field. The palette is
    # conjectural. Three-stitch clusters reference Latin 1152, f. 3v.
    result=Image.new('RGB',im.size)
    for j in range(0,h,200):
        bottom=min(j+200,h);arr=np.asarray(im.crop((0,j,w,bottom)),dtype=np.float32)
        if role=='Manteau':
            arr*=np.array([.84,.77,.71],dtype='float32')
        else:
            L=(arr[:,:,0]*.26+arr[:,:,1]*.58+arr[:,:,2]*.16)/169.
            rgb=L[:,:,None]*np.array([67,49,77],dtype='float32')
            yy,xx=np.mgrid[j:bottom,0:w];u=xx/w*8;v=yy/h*8
            dx=(u+.5*(np.floor(v)%2))%1-.50;dy=v%1-.5
            motif=np.zeros_like(L)
            for ax,ay,angle in [(0,-.076,0),(-.061,.045,.66),(.061,.045,-.66)]:
                a=dx-ax;b=dy-ay
                ex=a*np.cos(angle)+b*np.sin(angle);ey=-a*np.sin(angle)+b*np.cos(angle)
                r=(ex/.030)**2+(ey/.061)**2
                motif=np.maximum(motif,np.clip(2.-1.42*r,0,1))
            arr=rgb*(1-motif[:,:,None])+L[:,:,None]*np.array([175,129,62])*motif[:,:,None]
        result.paste(Image.fromarray(np.uint8(np.clip(arr,0,255))),(0,j))
    result.save(T/(role+'_couleur_photo4K.jpg'),quality=96,subsampling=0)
with (raw/'Provenance.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Usage','Carte','Nom local','Original Poly Haven','MD5 vérifié contre API']);w.writerows(sources)
