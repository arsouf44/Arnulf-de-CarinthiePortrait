import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

w = Path('work')
out = Path('outputs/Corpus')
out.mkdir(parents=True, exist_ok=True)
raw = (w/'actes.js').read_text(encoding='utf-8')
acts = json.JSONDecoder().raw_decode(raw.split('const ACTS_RAW=')[1])[0]
meta = json.JSONDecoder().raw_decode(raw.split('const META=')[1])[0]
arn = [r for r in acts if r['k']=='arnulf']
def csvout(name, header, rows):
    with (out/name).open('w', encoding='utf-8-sig', newline='') as f:
        writer=csv.writer(f, delimiter=';')
        writer.writerow(header)
        writer.writerows(rows)

def sealinfo(r):
    if not r.get('sg') or r.get('se')!='conserve': return ('à déterminer', '', '')
    if r['id']=='STGALL-A4-A9':return ('Kehr SI 2, D 111','ARNOLFVS REX','40 × 38')
    if r['y']<=892: return ('Geib B / Posse 2, attribution chronologique à contrôler','ARNOLFVS REX','40 × 38')
    if r['y']<=895: return ('Geib C / Posse 3, attribution chronologique à contrôler','ARNOLFVS PIVS REX','45–46 × 41')
    return ('Geib D / Posse 6, attribution chronologique à contrôler','ARNOLFVS IMPERATOR AVGVSTVS','44 × 40')
def src(r): return r.get('sv','').replace('e-chartae.ch/fr/', 'e-chartae.ch/de/')
def imgs(r):
    return [im for im in r['im'] if im.get('v')=='sceau']
def imgurl(im): return meta['r2']+im['f']+('.png' if im.get('pj') else '.jpg')
def row(r):
    t,leg,dim=sealinfo(r)
    return [r['id'],r['k'],r['d'],r.get('l',''),r['c'],r.get('dpf',r.get('dp','')),r.get('tr',''),r.get('se','non renseigné'),r.get('su',''),t,leg,dim,'non mesuré',r.get('bi',''),src(r),'https://karolin-cf9.pages.dev/#acte-'+r['id'],' | '.join(imgurl(im) for im in imgs(r))]
header=['Identifiant Karolin','Souverain','Date de la notice','Lieu de délivrance','Cote','Institution ou fonds','Tradition','État déclaré dans Karolin','Support','Type proposé','Légende du type (normalisée)','Dimensions du type chez Geib en mm (H × L)','Diamètre de cet exemplaire','Édition citée dans la notice','Source institutionnelle ou portail','Karolin','Clichés dédiés pleine taille']
csvout('Actes_Arnulf_Karolin.csv',header,map(row,arn))
controls=['charles-gros','charles2','charles3','louis-germ','louis-jeune','carloman-bav','zwentibold','louis-enfant','eudes']
csvout('Comparaison_actes_Karolin.csv',header,([*row(r)[:9],'','','',*row(r)[12:]] for r in acts if r['k'] in controls))
ns={'t':'http://www.tei-c.org/ns/1.0'}
items=[]
for tei in ET.parse(w/'kehr.xml').findall('t:TEI',ns):
    b=tei.find('.//t:sourceDesc/t:bibl',ns)
    p=tei.find('.//t:pb',ns)
    if b is None or p is None:continue
    idx=int(p.get('{http://www.w3.org/XML/1998/namespace}id').split('_')[-1])
    items.append((b.findtext('t:idno',namespaces=ns),b.findtext('t:date',namespaces=ns),p.get('n'),idx,'https://www.digitale-sammlungen.de/de/view/bsb00000435?page='+str(idx),'https://api.digitale-sammlungen.de/ocr/bsb00000435/'+str(idx)))
csvout('Repertoire_edition_Kehr.csv',['N° D Arn','Date selon Kehr (allemand)','Page au premier jalon du texte','Vue BSB du jalon','Fac-similé de l’édition','OCR'],items)
def config(name,jobs):
    (w/(name+'.curl')).write_text('\n'.join(f'url = "{u}"\noutput = "{p.as_posix()}"' for u,p in jobs),encoding='utf-8')
(w/'photos').mkdir(exist_ok=True)
(w/'ocr').mkdir(exist_ok=True)
config('ocr', [('https://api.digitale-sammlungen.de/ocr/bsb00000435/'+str(i),w/'ocr'/f'{i:03d}.html') for i in range(8,352)])
jobs=[]
for r in arn:
    pictures=imgs(r)
    if not pictures and r.get('se')!='disparu':
        pictures=[im for im in r['im'] if im.get('v')=='recto'][:1] or r['im'][:1]
    for im in pictures:
        jobs.append((imgurl(im),w/'photos'/(im['f'].replace('/','_')+'.jpg')))
config('photos',jobs)
print(len(arn),len(items),len(jobs))
