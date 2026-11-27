from planches import *
import csv,itertools
im,d=init('Planche V   ·   Matrices distinctes','Comparer les profils gravés','La hauteur du nez dans le profil varie avec le choix du creux nasofrontal et du menton. Essai de repérage sur les planches de Posse.')
specs=[(3,(385,600,540,775),'Charles le Gros','Pl. 3, fig. 8',(131,118),(143,134),(134,157)),
       (4,(380,585,557,770),'Arnulf · SI 2','Pl. 4, fig. 8',(157,118),(164,131),(155,151)),
       (5,(39,46,190,222),'Arnulf · SI 3','Pl. 5, fig. 1',(148,121),(159,141),(150,157)),
       (5,(250,256,353,372),'Arnulf · B 1','Pl. 5, fig. 5',(95,118),(83,146),(100,172))]
records=[]
for j,(n,box,lab,ident,r,t,c) in enumerate(specs):
    im0=Image.open(P/f'posse{n}.jpg');sm=Image.open(P/f'ps{n}.jpg')
    bb=tuple(round(q*(im0.width/sm.width if k%2==0 else im0.height/sm.height)) for k,q in enumerate(box))
    # Retain the aspect of the photographed plate. Digitizing uses a convenient
    # 245 x 258 reference grid. A vertical ratio is independent of x scaling.
    region=im0.crop(bb);pen=ImageDraw.Draw(region)
    for (xx,yy),cc in zip((r,t,c),('#428c9b','#b64b39','#517144')):
        cx=xx*region.width/245;cy=(yy-3)*region.height/258
        pen.ellipse((cx-3,cy-3,cx+3,cy+3),outline=cc,width=2)
    pic(im,region,(60+j*473,295,444,581))
    d.text((60+j*473,920),lab,font=font(27,True),fill=ink)
    d.text((60+j*473,974),ident,font=font(23),fill=muted)
    z=[p[1]-3 for p in (r,t,c)]
    val=(z[1]-z[0])/(z[2]-z[0])
    alt=[((z[1]+b)-(z[0]+a))/((z[2]+c0)-(z[0]+a)) for a,b,c0 in itertools.product([-3,3],repeat=3)]
    d.text((60+j*473,1021),f'{val:.2f}   [{min(alt):.2f}–{max(alt):.2f}]',font=font(22),fill=muted)
    records.append((lab,ident,bb,z[0],z[1],z[2],round(val,3),round(min(alt),3),round(max(alt),3)))
d.text((60,1155),'Indice = hauteur racine–pointe du nez / hauteur racine–menton. Entre crochets : effet d’un déplacement de ±3 px pour chaque repère.',font=font(24),fill=ink)
d.text((60,1240),'Ces plages de sensibilité se recouvrent. L’image imprimée ne permet pas d’attribuer le visage au souverain par ce rapport.',font=font(24,False,True),fill=ink)
footer(d,'O. Posse, Die Siegel der deutschen Kaiser und Könige, vol. I, pl. 3–5. Coordonnées verticales du carroyage conservées dans le fichier CSV.')
im.save(O/'Planche_matrices.jpg',quality=94)
with (O/'Corpus'/'Proportions_matrices_Posse.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,delimiter=';');wr.writerow(['Attribution','Planche et figure','Cadre dans le scan intégral x1 y1 x2 y2','Racine y sur 258','Pointe y','Menton y','Racine–pointe/racine–menton','Sensibilité basse','Sensibilité haute']);wr.writerows(records)
