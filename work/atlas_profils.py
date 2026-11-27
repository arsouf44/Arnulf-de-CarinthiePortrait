from fonds_visuels import *
from points_figures import pts,non
from points_lba import pts_lba
import numpy as np
import re,base64,io,html,zipfile
src=readcsv('Inventaire_des_cliches.csv');catalog=readcsv('Catalogue_concorde.csv')
kehr=readcsv('Empreintes_citees_par_Kehr.csv');mgh=readcsv('Facsimiles_MGH.csv');casts=readcsv('Moulages_Adler.csv')
lookup={r['Fichier dans le ZIP']:r for r in src}
act={r['ID Karolin']:r for r in catalog if r['ID Karolin']}
types={r['D Arn, témoin']:r['Type Kehr'] for r in kehr}
film=json.loads((W/'lba_ordre.json').read_text(encoding='utf8'));boxes=json.loads((W/'lba_boxes.json').read_text(encoding='utf8'))
smallindex={r:i for i,r in enumerate(boxes)}
fn=json.loads((W/'fenetres.json').read_text());selected=[];rawrows=[];counts={}
canvas=(410,350);dest=[complex(129,152),complex(272,155)]
def raster(pic):
    f=io.BytesIO();pic.convert('RGB').save(f,'JPEG',quality=86);return 'data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
def norm(img,points):
    src=[complex(x*img.width/200,y*img.height/180) for x,y in points]
    a=(dest[1]-dest[0])/(src[1]-src[0]);b=dest[0]-a*src[0]
    ia=1/a;ib=-b/a
    picture=img.transform(canvas,Image.Transform.AFFINE,(ia.real,-ia.imag,ib.real,ia.imag,ia.real,ib.imag),Image.Resampling.BICUBIC,fillcolor=35)
    return picture,([round(z,1) for z in ((a*src[2]+b).real,(a*src[2]+b).imag)] if len(src)>2 else None)
def typ(t):
    if t.startswith('Geib B'):return 'SI 2 ?'
    if t.startswith('Geib C'):return 'SI 3 ?'
    if t.startswith('Geib D'):return 'SI 5 ?'
    return t or 'à déterminer'
def item(id,group,number,matrix,url,img,ps,note,box='',studyid=None):
    matrix=typ(matrix);display=img.copy() if img else None
    chin=None;mode='document'
    if ps:
        display,chin=norm(ImageOps.autocontrast(img.convert('L'),cutoff=.5),ps);mode='superposé'
    elif display:
        display.thumbnail(canvas,Image.Resampling.LANCZOS);background=Image.new('RGB',canvas,'#292b27')
        background.paste(display,((canvas[0]-display.width)//2,(canvas[1]-display.height)//2));display=background
    unit=studyid if studyid else (number or id)
    selected.append(dict(id=id,g=group,n=number,t=matrix,u=url,img=raster(display) if display else '',ok=bool(ps),note=note,chin=chin,unit=unit))
    rawrows.append([id,group,number,matrix,url,mode,str(box),str(ps or ''),str(chin or ''),note])
for i,f in enumerate(photos):
    tile=Image.open(W/'visages'/f'{i:02}.jpg');ps=pts.get(i)
    if i<46:
        r=lookup[f.name];ident=r['Identifiant'];ct=act.get(ident,{})
        number=ct.get('D Arn ou témoin','');matrix=ct.get('Matrice ou attribution provisoire','');group=ct.get('Institution (actuelle si notice rapprochée, historique sinon)','') or ident.split('-')[0]
        url=r['Notice'] or r['Fichier consulté'];key=ident+' · '+r['Vue']+(' détail' if 'detail' in f.name else '')
        note=non.get(i,'Deux repères lus sur la cire.' if ps else 'Repères faciaux.')
        if i==29:
            l,t,rr,bb=fn[i]['crop_original'];ps=[((1230+2*x-l)/(rr-l)*200,(1170+2*y-t)/(bb-t)*180) for x,y in [(310,293),(486,297),(443,385)]]
            note='Empreinte de construction du modèle impérial.'
        if i==30:note='Seconde vue de A1 A6. Même objet que le cliché de détail.'
    else:
        r=next(r for r in casts if r['Cote']==f.stem);group='Vienne · collection Melly-Pettenegg';key=f.stem;number='';url=r['Photographie']
        matrix={46:'SI 3',47:'SI 2',48:'Attribution discutée · Posse I 4, 6',49:'Attribution discutée',50:'SI 2'}[i]
        note=non.get(i,'Moulage. '+r['Note du catalogue']);ident=key
    item(key,group,number,matrix,url,tile,ps,note,fn[i]['crop_original'],number or ident)
for id,r in act.items():
    if any(p.name.startswith('images_'+id+'_') for p in photos):continue
    item(id,'Karolin',r['D Arn ou témoin'],r['Matrice ou attribution provisoire'],r['Fiche Karolin'],None,None,'Notice recensée. Aucun cliché de cette notice dans le lot photographique examiné.')
details={r[1]:r for r in json.loads((W/'details_lba.json').read_text())}
mnum=lambda r:(re.findall(r'\d+',r['Diplôme']) or [''])[0]
for r in film:
    name=r['ID'];lba=r['LBA'];ct=next((x for x in mgh if re.search('/lba/'+lba+r'(?:$|\s)',x['URL de consultation'])),{})
    number=mnum(ct) if ct else '';matrix=types.get(number,'à déterminer')
    if number=='58':matrix='SI 2'
    ps=None;box='';url=r['Vue de repérage']
    if name in boxes:
        p=W/'portraits_lba'/(name+'.jpg');ps=pts_lba.get(smallindex[name]);box=[details[name][2],boxes[name][-1]]
        note='Détail au pas natif ; deux repères lus.' if ps else 'Champ facial examiné. La limite de l’oreille ou celle du nez est trop ambiguë pour recaler ce cliché.'
    elif name in details:
        p=W/'lba_details'/(name+'.jpg');box=details[name][2];note='Zone sigillaire inspectée ; profil absent, fragmentaire ou insuffisamment délimité.'
    else:
        p=W/'lba'/(name+'.jpg');note='Vue d’ensemble, verso, zone sans profil ou photographie technique.'
    if name in details:url=details[name][3]
    if matrix.startswith('Faux') or '†' in ct.get('Diplôme',''):
        ps=None;note+=' Tradition diplomatique signalée comme fausse ; écartée de la restitution.'
    if number=='102':note+=' Série de Hildesheim. Les répétitions du même tirage ou les éclairages du même objet comptent pour un seul acte.'
    item('LBA '+lba+' · '+r['Négatif'],ct.get('Dépôt','')+' · LBA',number,matrix,url,Image.open(p),ps,note,box,number or lba)
# Donner une ligne de niveau documentaire à chaque témoin absent de l'atlas.
for r in catalog:
    number=r['D Arn ou témoin']
    if number and not any(z['n']==number for z in selected):
        item('D Arn '+number+' · notice',r['Institution (actuelle si notice rapprochée, historique sinon)'],number,r['Matrice ou attribution provisoire'],r['Fac-similé de l’édition'] or r['Notice de fonds ou portail'],None,None,'Type ou tradition signalé par l’édition. Photographie individuelle non vérifiée dans cet atlas. '+r['Qualification diplomatique'] if 'Qualification diplomatique' in r else 'Témoin du répertoire éditorial. Photographie individuelle non vérifiée dans cet atlas.')
for r in mgh:
    number=mnum(r)
    if number and not any(z['n']==number for z in selected):
        msg='Référence de fac-similé ou de dépôt dans les MGH. La présence d’une empreinte lisible reste à vérifier.'
        if number in ('93','95','100','127'):msg+=' Lors du contrôle, le serveur IRHT a renvoyé sa page d’indisponibilité.'
        item(r['Diplôme']+' · répertoire MGH',r['Dépôt'],number,types.get(number,''),r['URL de consultation'].split(' | ')[0] or 'https://data.mgh.de/databases/abbildungsverzeichnis/abbver_db_search.xql?group=arnulf',None,None,msg)
# Les planches de Posse donnent des états distincts, dont l'intaille et la bulle.
for plate,fig,region,mt,comment in [(4,6,(55,620,157,730),'Attribution discutée','Type problématique chez Posse.'),(4,7,(208,585,358,765),'SI 1','Intaille antique, figure féminine.'),(4,8,(399,587,558,765),'SI 2','Type royal.'),(5,1,(40,45,194,217),'SI 3','Type royal.'),(5,2,(224,65,370,213),'SI 4','Petit type de Bruxelles ; attribution discutée.'),(5,3,(413,59,568,215),'SI 5','Empreinte de 897.'),(5,4,(69,270,162,376),'SI 5 ?','Posse distingue cet exemplaire munichois.'),(5,5,(249,255,357,368),'B 1','Bulle de Parme ; avers tourné à gauche.'),(5,6,(437,268,539,366),'B 1','Revers de la bulle sans portrait.')]:
    img=Image.open(W/f'posse{plate}.jpg');sm=Image.open(W/f'ps{plate}.jpg');bb=[round(v*img.size[i%2]/sm.size[i%2]) for i,v in enumerate(region)]
    tile=img.crop(bb);item(f'Posse I, pl. {plate}, fig. {fig}','Planches de Posse','',mt,'https://de.wikisource.org/wiki/Die_Siegel_der_deutschen_Kaiser_und_K%C3%B6nige_Band_1/%C3%9Cbersicht_%C3%BCber_die_Siegeltafeln',tile,None,comment+' Vue de recueil pour contrôle typologique.',bb)
model=Image.open(O.parent/'Vues/Profil_droit.png').convert('RGBA').resize((540,540),Image.Resampling.LANCZOS)
back=Image.new('RGB',model.size,'#55574f');back.paste(model,mask=model.getchannel('A'))
reg,chin=norm(back,[(x/540*200,y/540*180) for x,y in [(292,167),(399,175),(373,228)]])
refs={};modelview=raster(reg)
for id,mat in [('STGALL-A1-A6 · sceau détail','SI 5'),('STGALL-FF2-K29 · sceau','SI 2'),('STGALL-FF3-L21 · sceau','SI 3')]:
    z=next((z for z in selected if z['id']==id and z['ok']),None)
    if z:refs[mat]=z['img']
with (O/'Registre_examen_visuel.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,delimiter=';');wr.writerow(['Témoin','Provenance','D Arn','Matrice et réserve','Source','Traitement','Fenêtre dans le cliché (LBA : région puis recadrage local)','Points dans fenêtre locale affichée 200 × 180 : oreille, nez et menton facultatif','Menton dans la superposition 410 × 350','Observation']);wr.writerows(rawrows)
stats={'fiches':len(selected),'superpositions':sum(z['ok'] for z in selected),'vues_avec_menton':sum(bool(z['chin']) for z in selected),'lba_vues':len(film),'lba_regions':len(details),'lba_portraits_recadres':len(boxes),'actes_numerotes_avec_superposition':len({z['n'] for z in selected if z['ok'] and z['n']}),'superpositions_par_famille':{key:sum(z['ok'] and z['t']==key for z in selected) for key in sorted({z['t'] for z in selected if z['ok']})},'ancrages_modele_apres':chin}
print(stats,flush=True);(W/'bilan_figures.json').write_text(json.dumps(stats,ensure_ascii=False),encoding='utf8')
tpl=(W/'atlas_profils_template.html').read_text(encoding='utf8')
(O.parent/'Atlas_des_superpositions.html').write_text(tpl.replace('___DATA___',json.dumps(selected,ensure_ascii=False)).replace('___MODEL___',json.dumps(modelview)).replace('___REF___',json.dumps(refs)).replace('___COUNT___',str(stats['superpositions'])),encoding='utf8')
# Copie d’étude de chaque région à la résolution retournée par le service IIIF.
with zipfile.ZipFile(O/'Releves_Marbourg_et_Vienne.zip','w',compression=zipfile.ZIP_STORED) as z:
    for p in sorted((W/'adler').glob('*.jpg')):z.write(p,'Adler/'+p.name)
    for p in sorted((W/'lba_details').glob('*.jpg')):z.write(p,'LBA/'+p.name)
    for p in sorted((W/'lba').glob('*.json')):z.write(p,'Manifestes/'+p.name)
    for f in ['Moulages_Adler.csv','Vues_LBA.csv','Registre_examen_visuel.csv']:z.write(O/f,f)
