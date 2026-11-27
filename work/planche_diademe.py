from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont,ImageOps
W=Path(__file__).resolve().parent;O=W.parent/'outputs'
pic=Image.open(next(Path('C:/Users/arsen/Pictures/Screenshots').glob('*174330.png'))).convert('RGB')
reg=json.loads((W/'calage_capture.json').read_text())
crown=json.loads((W/'dimensions_diademe.json').read_text())
rep={'capture_px':[1030,702],'origine':'angle supérieur gauche','image_source':'Stiftsarchiv St. Gallen, A1 A6, sceau-detail',
     'bord_haut':[[110,404],[690,150]],'bord_bas':[[110,522],[685,248]],
     'champ_du_relief_lateral':[[624,229],[631,209],[647,197],[662,198],[674,211],[671,222],[662,230],[640,232]],
     'saillies_au_front_centres_approximatifs':[[725,156],[740,210]],
     'axes_de_sillons_choisis':[[[317,27],[251,106],[210,207],[184,308]],[[267,49],[203,137],[172,237],[151,348]],[[216,86],[166,173],[132,281],[107,382]],[[190,508],[170,560],[158,623],[161,675]],[[274,462],[253,540],[252,610],[271,663]]],
     'statut':'La plage détourée comprend la transition avec la cire. Les limites centrales au front et les groupes capillaires sont incertains.',
     'calage_capture_vers_original':{'echelle':reg[1],'translation_xy':reg[2:],'correlation_normalisee_indicative':reg[0]},'modele_3D':crown}
(O/'Corpus/Mesures_diademe.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False),encoding='utf8')
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),s)
paper='#f7f4ed';ink='#28342e';sub='#415449'
out=Image.new('RGB',(1900,1550),paper);d=ImageDraw.Draw(out)
d.text((55,35),'INSIGNES IMPÉRIAUX   /   SAINT-GALL, A1 A6',font=font(21,True),fill='#865839')
d.text((53,77),'Le diadème, de la tempe au front',font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',51),fill=ink)
d.text((55,151),'Capture fournie et profil du modèle. L’oreille et la pointe du nez servent de repères de pose.',font=font(26),fill=sub)
def paste(im,box):
    im=im.convert('RGBA');im.thumbnail(box[2:],Image.Resampling.LANCZOS);x,y,w,h=box
    bg=Image.new('RGB',im.size,'#56584f');bg.paste(im,mask=im.getchannel('A'));out.paste(bg,(x+(w-im.width)//2,y+(h-im.height)//2))
paste(pic,(55,217,875,600));paste(Image.open(O/'Vues/Profil_cale.png'),(969,217,875,600))
d.text((55,830),'A    Photographie de la cire',font=font(27,True),fill=ink);d.text((970,830),'B    Projection de la scène Blender',font=font(27,True),fill=ink)
trace=pic.copy();t=ImageDraw.Draw(trace)
for name in ('bord_haut','bord_bas'):t.line([tuple(v) for v in rep[name]],fill='#f5d17a',width=4)
t.line([tuple(v) for v in rep['champ_du_relief_lateral']+[rep['champ_du_relief_lateral'][0]]],fill='#a1efdb',width=3)
for row in rep['axes_de_sillons_choisis']:t.line([tuple(v) for v in row],fill='#aecde3',width=2)
for x,y in rep['saillies_au_front_centres_approximatifs']:t.ellipse((x-11,y-11,x+11,y+11),outline='#f0d196',width=3)
paste(trace.crop((65,92,775,525)),(55,920,610,415))
paste(Image.open(O/'Vues/Sertissure.png'),(700,920,444,415))
d.text((1185,938),'Lecture du relief',font=font(28,True),fill=ink)
d.multiline_text((1185,1002),'Sur la capture, le bord supérieur monte de 24°.\nLe relief de la tempe occupe environ 50 × 35 px.\nDeux saillies se détachent au bord frontal.\nLes sillons derrière le bandeau guident les mèches.',font=font(22),fill=sub,spacing=10)
d.multiline_text((1185,1191),'Dans le modèle, le saphir latéral mesure\n15,7 × 12,1 mm. Les griffes trifides s’appuient\nsur une monture ajourée à joncs perlés.',font=font(22),fill=sub,spacing=9)
d.text((55,1393),'C    Bords, relief latéral et sillons choisis',font=font(23,True),fill=ink)
d.text((700,1393),'D    Monture de restitution',font=font(23,True),fill=ink)
d.line((55,1462,1845,1462),fill='#b3baac',width=2)
d.text((55,1490),'Cire : Stiftsarchiv St. Gallen, A1 A6.   Analogie technique : KHM, projet CROWN.   Les millimètres décrivent uniquement l’objet numérique.',font=font(19),fill=sub)
out.save(O/'Comparaison_diademe.jpg',quality=93)
