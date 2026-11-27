"""Tracés manuels dans le détail A1 A6, 540 × 480 (agrandissement 2×)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = Path(__file__).resolve().parent
# Bord visible de la masse. Jonction interpolée avec la lisière en bas à droite.
bord = [(82,180),(98,155),(120,136),(146,112),(155,97),(150,78),(162,57),(180,41),(197,39),(213,46),(225,48),(243,40),(270,36),(290,40),(306,47),(322,37),(341,32),(360,38),(379,51),(392,76),(393,94),(408,108),(431,126),(445,150),(451,175),(455,195),(450,222),(436,239),(424,252),(408,275),(404,301),(395,324),(379,343),(350,353),(329,354),(312,362),(286,365),(269,380),(249,392),(227,397),(200,392),(182,380),(171,364),(170,340),(174,316),(165,301),(145,294),(128,281),(111,265),(96,248),(88,224),(88,203)]
# Les îlots sont des régions de galbe raccordées, sans sertissure tracée autour.
table = [(256,201),(252,174),(258,150),(275,119),(298,101),(325,90),(351,92),(378,105),(394,123),(401,149),(398,179),(403,203),(414,222),(403,240),(383,251),(353,259),(321,262),(292,257),(274,245),(264,227)]
flanc = [(93,184),(106,157),(140,123),(158,115),(167,132),(154,159),(143,183),(140,206),(145,225),(159,248),(178,266),(187,287),(177,301),(152,292),(128,278),(112,260),(98,231)]
sommet = [(154,98),(156,70),(173,47),(193,42),(215,49),(232,54),(260,44),(285,47),(306,57),(327,45),(345,41),(364,48),(381,68),(386,87),(374,94),(350,77),(324,78),(302,92),(285,86),(264,79),(241,81),(218,96),(197,111),(173,126)]
retour = [(177,310),(193,286),(204,247),(217,213),(236,201),(253,218),(252,246),(244,271),(239,288),(251,302),(270,308),(291,303),(308,291),(330,280),(350,282),(364,299),(349,322),(318,339),(284,344),(261,362),(239,379),(218,384),(193,376),(177,357)]
creux = [(177,134),(194,119),(208,121),(202,144),(185,169),(179,192),(178,217),(183,245),(178,255),(162,239),(151,217),(149,195),(156,170)]

def smooth(points):
    a = np.asarray(points, dtype=float)
    for _ in range(2):
        b = np.roll(a, -1, axis=0)
        a = np.stack((.75*a+.25*b,.25*a+.75*b), axis=1).reshape(-1,2)
    return a

def mask(points, blur):
    pic = Image.new('L',(540,480))
    ImageDraw.Draw(pic).polygon([tuple(p) for p in smooth(points)],fill=255)
    return np.asarray(pic.filter(ImageFilter.GaussianBlur(blur)),dtype=float)/255.

# Heights in millimetres are modelling decisions. Image brightness is unused.
height = (.49*mask(bord,10) + .58*mask(flanc,11) + .45*mask(sommet,9)
          + .64*mask(retour,13) + .93*mask(table,8) + 1.05*mask(table,32)
          - .26*mask(creux,7))
np.save(W/'galbe_agrafe.npy',height)
np.save(W/'bord_agrafe.npy',smooth(bord))
(W.parent/'outputs/Corpus/Trace_agrafe_A1_A6.json').write_text(json.dumps({
    'source':'Stiftsarchiv St. Gallen, A1 A6, photographie détail via Karolin',
    'cadre_original':[1390,2040,1660,2280],'agrandissement':2,
    'unite':'pixels du cadre agrandi. Origine en haut à gauche.',
    'lecture':'Contours interprétés. Le bord inférieur droit, la matière et les hauteurs restent incertains.',
    'enveloppe':bord,'surface_large':table,'flanc_gauche':flanc,'sommet':sommet,'retour_inferieur':retour,
    'depression':creux},ensure_ascii=False,indent=2),encoding='utf8')
