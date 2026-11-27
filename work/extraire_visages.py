from fonds_visuels import *
# Localisation manuelle dans la vue générale de chaque source (200 × 180).
# Troisième valeur : côté de la fenêtre en unités de largeur de la vue.
windows=[
(98,92,116),(113,133,15),(135,148,13),(130,135,15),(144,85,75),(105,85,78),
(96,90,76),(110,96,74),(106,96,69),(169,126,15),(156,112,16),(161,109,15),
(110,90,80),(140,149,15),(149,135,14),(147,136,17),(177,132,15),(158,152,16),
(95,87,68),(89,87,84),(94,90,95),(113,96,84),(104,94,72),(145,147,15),
(48,145,16),(156,135,16),(42,133,18),(101,92,40),(149,147,24),(110,86,80),
(101,89,43),(107,101,40),(121,79,43),(124,94,45),(136,91,47),(111,87,44),
(120,84,45),(125,97,50),(119,92,45),(106,78,44),(120,77,47),(136,82,45),
(119,91,46),(129,80,46),(123,84,42),(108,97,43),(99,87,82),(101,84,91),
(104,83,93),(105,83,94),(102,84,92)]
S=W/'visages';S.mkdir(exist_ok=True)
seq=[];data=[]
for idx,(f,(x,y,side)) in enumerate(zip(photos,windows,strict=True)):
    im=Image.open(f);w,h=im.size
    box=tuple(round(a) for a in (w*x/200-w*side/400,h*y/180-w*side/400,w*x/200+w*side/400,h*y/180+w*side/400))
    raw=im.crop(box);raw.thumbnail((1200,1200),Image.Resampling.LANCZOS);raw.save(S/f'{idx:02}.jpg',quality=95)
    gray=ImageOps.autocontrast(raw.convert('L'),cutoff=.6);seq.append((label(f),gray))
    data.append({'index':idx,'image':f.name,'crop_original':box,'w':w,'h':h})
sheet(seq,'tetes_')
(W/'fenetres.json').write_text(json.dumps(data),encoding='utf8')
