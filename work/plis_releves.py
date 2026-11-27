import ast,csv,math
from pathlib import Path
W=Path(__file__).resolve().parent
node=next(s.value for s in ast.parse((W/'bust.py').read_text(encoding='utf8')).body if isinstance(s,ast.Assign) and any(getattr(t,'id','')=='fold_lines' for t in s.targets))
with (W.parent/'outputs'/'Corpus'/'Axes_des_plis_A1_A6.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,delimiter=';');wr.writerow(['Axe dans la planche manteau (haut vers bas)','Polyligne, coordonnées x y du recadrage 570 x 740','Direction initiale en degrés depuis horizontale descendante vers la droite','Longueur du premier segment (px)','Remarque'])
    for n,line in enumerate(ast.literal_eval(node),1):
        x,y=line[0];a,b=line[1];dx=a-x;dy=b-y
        wr.writerow([n,' | '.join(f'{xx} {yy}' for xx,yy in line),round(math.degrees(math.atan2(dy,dx)),1),round(math.hypot(dx,dy),1),'Segment relevé sur photographie, dépend du contour et du cadrage.'])
