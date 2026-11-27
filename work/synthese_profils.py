from pathlib import Path
import re,json,base64,io
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parent;O=W.parent/'outputs'
h=(O/'Atlas_des_superpositions.html').read_text(encoding='utf8').split('const data=')[1]
items,end=json.JSONDecoder().raw_decode(h)
model=json.JSONDecoder().raw_decode(h[end:].split('model=',1)[1])[0]
def photo(s):return Image.open(io.BytesIO(base64.b64decode(s.split(',',1)[1]))).convert('RGB')
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
mod=photo(model);page=Image.new('RGB',(1800,1340),'#f7f4ed');d=ImageDraw.Draw(page)
d.text((55,36),'ICONOGRAPHIE ROYALE   /   CONTRÔLE DU PROFIL',font=font(21,True),fill='#875b40')
d.text((51,81),'Trois matrices confrontées au même visage',font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',48),fill='#24332a')
d.text((55,163),'En haut, l’empreinte. En bas, le profil Blender superposé à 42 %. Les deux repères turquoise fixent la pose.',font=font(25),fill='#49594c')
targets=[('STGALL-FF2-K29 · sceau','Matrice royale SI 2','Saint-Gall, Urk. FF2 K29'),('STGALL-FF3-L21 · sceau','Matrice royale SI 3','Saint-Gall, Urk. FF3 L21'),('HHSTA-AUR-27 · sceau','Matrice impériale SI 5','Vienne, UR AUR 27')]
for i,(id,title,cap) in enumerate(targets):
    row=next(a for a in items if a['id']==id);pic=photo(row['img'])
    x=55+i*573;w=536;hh=round(350*w/410)
    d.text((x,231),title,font=font(28,True),fill='#24332a')
    page.paste(pic.resize((w,hh),Image.Resampling.LANCZOS),(x,287))
    fused=Image.blend(pic,mod,.42);dr=ImageDraw.Draw(fused)
    for xx,yy in [(129,152),(272,155)]:dr.ellipse((xx-2,yy-2,xx+2,yy+2),outline='#87edd2',width=1)
    page.paste(fused.resize((w,hh),Image.Resampling.LANCZOS),(x,762))
    d.text((x,1230),cap,font=font(22),fill='#344a3e')
d.text((55,1296),'Photographies : Stiftsarchiv St. Gallen / e-chartae et Österreichisches Staatsarchiv. Anatomie de départ : scan de Lee Perry-Smith, CC BY 3.0.',font=font(18),fill='#49594c')
page.save(O/'Comparaison_trois_matrices.jpg',quality=92)
