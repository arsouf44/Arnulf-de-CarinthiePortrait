from planches import *
import math,csv
model=Image.open(O/'Vues'/'Profil_droit.png').convert('RGBA').resize((540,540),Image.Resampling.LANCZOS)
# Display coordinates on the 540 pixel orthographic view and 570 pixel seal crop.
modelpts={'Creux auriculaire':(292,167),'Pointe du nez':(399,175),'Menton antérieur':(373,228),'Centre de l’attache':(186,281)}
refpts={'Creux auriculaire':(310,293),'Pointe du nez':(486,297),'Menton antérieur':(443,385),'Centre de l’attache':(145,491)}
def cm(pt):return complex(*pt)
key=list(modelpts)
a=(cm(refpts[key[1]])-cm(refpts[key[0]]))/(cm(modelpts[key[1]])-cm(modelpts[key[0]]))
b=cm(refpts[key[0]])-a*cm(modelpts[key[0]])
inv=1/a;off=-b/a
warped=model.transform(crop.size,Image.Transform.AFFINE,(inv.real,-inv.imag,off.real,inv.imag,inv.real,off.imag),Image.Resampling.BICUBIC)
bg=Image.new('RGBA',crop.size,'#343b37');bg.alpha_composite(warped)
blend=crop.convert('RGBA');w=warped.copy();w.putalpha(w.getchannel('A').point(lambda v:int(v*.40)));blend.alpha_composite(w)
data=[]
for j,k in enumerate(key):
    pred=a*cm(modelpts[k])+b
    end=refpts[k];dd=ImageDraw.Draw(blend)
    dd.line((pred.real,pred.imag,*end),fill='#a4ffdb',width=3)
    for cx,cy,cc in [(pred.real,pred.imag,'#fcac5d'),(*end,'#8ee8db')]:
        dd.ellipse((cx-4,cy-4,cx+4,cy+4),outline=cc,width=2)
    delta=abs(pred-cm(end))
    data.append((k,*modelpts[k],*end,round(pred.real,2),round(pred.imag,2),round(delta,2),round(100*delta/abs(cm(refpts[key[1]])-cm(refpts[key[0]])),1)))
with (O/'Corpus'/'Reperes_profil.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Point','3D x','3D y','Cire x','Cire y','Recalé x','Recalé y','Résidu px','% du segment oreille-nez']);w.writerows(data)
im,d=init('Planche III   ·   Contrôle géométrique','Le profil confronté à la cire','A1 A6 et projection orthographique. Deux repères fixent la similitude plane. Le menton et l’attache restent libres.')
for i,r in enumerate([crop,bg,blend]):pic(im,r,(60+i*638,249,590,770))
tt(d,60,1055,'A   ·   Cire','Recadrage du détail Karolin en 570 × 740 px.\nLa pointe du nez présente un bord doux.\nLe repère auriculaire dépend de l’éclairage.')
tt(d,698,1055,'B   ·   Modèle recalé','Même inclinaison du segment oreille–nez.\nLa pose du buste et le contour du menton\nrestent différents sur les deux images.')
tt(d,1336,1055,'C   ·   Superposition','Vert : repère lu sur la cire. Ocre : modèle.\nMenton : '+str(data[2][-2])+' px d’écart.\nAttache : '+str(data[3][-2])+' px d’écart.')
footer(d,'Stiftsarchiv St. Gallen, A1 A6, CC BY-NC. Scan de départ : Lee Perry-Smith, CC BY 3.0. Les résidus décrivent la figure, pas l’anatomie historique.')
im.save(O/'Planche_profil.jpg',quality=93)
print(data)
