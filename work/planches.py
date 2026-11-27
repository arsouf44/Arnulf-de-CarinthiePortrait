from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import ast, re, json
P=Path(__file__).resolve().parent
O=P.parent/'outputs'
paper='#f7f4ed';ink='#252924';black='#1d2824';accent='#8b583d';muted='#495951'
def font(n,b=False,ser=False):
    return ImageFont.truetype('C:/Windows/Fonts/'+(('georgiab' if b else 'georgia') if ser else ('segoeuib' if b else 'segoeui'))+'.ttf',n)
def init(kicker,title,subtitle):
    im=Image.new('RGB',(1990,1520),paper);d=ImageDraw.Draw(im)
    d.text((60,32),kicker.upper(),fill=accent,font=font(22,True))
    d.text((58,70),title,fill=ink,font=font(55,False,True))
    d.text((60,160),subtitle,fill=muted,font=font(26))
    d.line((60,219,1930,219),fill='#9caaa0',width=2)
    return im,d
def pic(im,src,box):
    if isinstance(src,(Path,str)):src=Image.open(src)
    x,y,w,h=box
    thumb=ImageOps.contain(src.convert('RGB'),(w,h),Image.Resampling.LANCZOS)
    im.paste(thumb,(x+(w-thumb.width)//2,y+(h-thumb.height)//2))
def tt(d,x,y,label,body):
    d.text((x,y),label,font=font(26,True),fill=ink)
    d.multiline_text((x,y+44),body,font=font(24),fill=muted,spacing=9)
def footer(d,msg):
    d.line((60,1410,1930,1410),fill='#9caaa0',width=2);d.text((60,1436),msg,font=font(21),fill=muted)
crop=Image.open(P/'896.jpg').crop((1230,1170,2370,2650)).resize((570,740),Image.Resampling.LANCZOS)
raw=(P/'bust.py').read_text(encoding='utf8')
tree=ast.parse(raw)
def literal(name):
    return ast.literal_eval(next(s.value for s in tree.body if isinstance(s,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in s.targets)))
folds=literal('fold_lines')
overlay=crop.copy();dd=ImageDraw.Draw(overlay)
for i,points in enumerate(folds):
    dd.line(points,fill='#8af1db',width=2)
dd.ellipse((110,454,182,539),outline='#ffd47f',width=2)
for line in [[(202,221),(444,112)],[(201,274),(446,161)]]:
    dd.line(line,fill='#b3dcff',width=2)
ps=Image.open(P/'psautier.jpg');ww,hh=ps.size
detail=ps.crop(tuple(int(s*q) for s,q in zip((ww,hh,ww,hh),(.419,.362,.657,.563))))
im,d=init('Planche I   ·   Costume de cour','Où s’attache le manteau ?','Le profil de 896, son relevé sur un double du cliché et un parallèle peint du IXe siècle.')
for i,a in enumerate([crop,overlay,detail]):pic(im,a,(60+i*638,250,590,775))
tt(d,60,1060,'A   ·   Arnulf, empreinte A1 A6','Le cou est dégagé. Sous la nuque,\nle relief de l’attache précède le départ\ndes plis. Les arcs se creusent vers la poitrine.')
tt(d,698,1060,'B   ·   Lecture du relief','Vert : axes de plis lisibles. Ocre : zone\nde l’agrafe. Bleu : bords du diadème.\nLes profondeurs restent indéterminées.')
tt(d,1336,1060,'C   ·   Charles le Chauve','BnF, Latin 1152, fol. 3v. Le bras droit\nlaisse voir la manche décorée. Un pan\nfranchit la poitrine depuis l’épaule droite.')
footer(d,'A–B  Stiftsarchiv St. Gallen, A1 A6, CC BY-NC, détail via Karolin.   C  Bibliothèque nationale de France, Psautier de Charles le Chauve.')
im.save(O/'Planche_manteau.jpg',quality=93)
im,d=init('Planche II   ·   Étude du motif','Quelle forme pour l’agrafe ?','Deux tirages de la même matrice permettent de confronter les creux, les accidents de cire et la direction de la lumière.')
first=Image.open(P/'fibA.jpg');tr=first.copy();td=ImageDraw.Draw(tr)
rel=json.loads((O/'Corpus/Trace_agrafe_A1_A6.json').read_text(encoding='utf8'))
out=[tuple(q) for q in rel['enveloppe']];td.line(out+[out[0]],fill='#f0ce83',width=2)
table=[tuple(q) for q in rel['surface_large']];td.line(table+[table[0]],fill='#bedcd4',width=2)
for i,a in enumerate([first,tr,Image.open(P/'fibB.jpg')]):pic(im,a,(60+i*638,290,580,550))
tt(d,60,920,'A   ·   Saint-Gall, A1 A6, 896','Le plus fort bombement se trouve\nà droite sur le cliché. Le bord extérieur\nprésente plusieurs changements de pente.')
tt(d,698,920,'B   ·   Contours de travail','Ocre : enveloppe proposée. Vert : grande\nsurface à droite. La jonction inférieure\ndroite avec le drapé est incertaine.')
tt(d,1336,920,'C   ·   Saint-Gall, FF3 L36, 897','La masse arrondie se retrouve sous\nun éclairage différent. La répétition\nporte sur le motif du graveur.')
d.text((60,1225),'Geib décrit une rosette qui rassemble le vêtement sur l’épaule droite (§ 139). La cire ne livre ni le revers, ni les matériaux.',font=font(27,False,True),fill=ink)
footer(d,'Sources photographiques : Stiftsarchiv St. Gallen, A1 A6 et FF3 L36, e-chartae, CC BY-NC. Recadrages et relevé de cette étude.')
im.save(O/'Planche_fibule.jpg',quality=94)
im,d=init('Planche IV   ·   Témoins de SI 5','Le buste impérial sur quatre empreintes','Détails de même hauteur de présentation. Les agrandissements sont indépendants et ne donnent pas l’échelle physique.')
for j,(fname,rect,lab,dt) in enumerate([
('images_STGALL-A1-A6_sceau-detail.jpg',(1250,1140,2380,2660),'Saint-Gall · A1 A6','9 août 896'),
('images_HHSTA-AUR-27_sceau.jpg',(555,591,1000,1060),'Vienne · UR AUR 27','20 novembre 896'),
('images_STGALL-FF3-L36_sceau.jpg',(4600,2110,5880,3950),'Saint-Gall · FF3 L36','30 janvier 897'),
('images_BAYHSTA-HUFREISING-4_sceau.jpg',(550,600,1030,1110),'Munich · Freising 4','13 décembre 898')]):
    tile=Image.open(P/'photos'/fname).crop(rect)
    pic(im,tile,(60+475*j,295,445,680))
    d.text((60+475*j,1030),lab,font=font(26,True),fill=ink)
    d.text((60+475*j,1080),dt,font=font(25),fill=muted)
d.text((60,1220),'Le même geste du graveur traverse quatre empreintes. Les plis survivent à des degrés différents selon la cire et sa photographie.',font=font(24,False,True),fill=ink)
footer(d,'Détails via Karolin. Stiftsarchiv St. Gallen (CC BY-NC), Österreichisches Staatsarchiv, Bayerisches Hauptstaatsarchiv. Cotes et liens dans le corpus.')
im.save(O/'Planche_empreintes.jpg',quality=94)
