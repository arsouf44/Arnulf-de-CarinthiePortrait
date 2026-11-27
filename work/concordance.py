from pathlib import Path
import csv
from collections import defaultdict
C=Path(__file__).resolve().parents[1]/'outputs'/'Corpus'
def read(name):
    with (C/name).open(encoding='utf-8-sig') as f:return list(csv.reader(f,delimiter=';'))[1:]
acts=read('Actes_Arnulf_Karolin.csv')
byloc={(r[4],r[14]):r for r in acts}
used=set();data=[]
for e in read('Empreintes_citees_par_Kehr.csv'):
    a=byloc.get((e[8],e[10]))
    if a:used.add(a[0])
    matching='Localisation de Kehr. Cote actuelle à contrôler.'
    if a:
        matching='Notice rapprochée par date unique. Identification à contrôler.'
        if 'DD Arn' in a[13]:matching='Renvoi au numéro MGH dans la notice Karolin.'
        if a[0] in ['STGALL-A1-A6','STGALL-FF3-L36','STGALL-FF3-L37','STGALL-FF3-L21','STGALL-A4-A8','STGALL-A4-A9']:matching='Concordance spécifique du témoin saint-gallois, voir les deux sources.'
    data.append([e[0],a[0] if a else '',a[2] if a else e[2],e[2],a[5] if a else e[7],a[4] if a else '',a[7] if a else 'Non relevé individuellement',e[1],e[3],e[4],e[5],'Non mesuré',e[6],matching,e[11],a[14] if a else '',a[15] if a else ''])
for a in acts:
    if a[0] in used:continue
    data.append(['',a[0],a[2],'',a[5],a[4],a[7],a[9],'',a[10],a[11],'Non mesuré',a[6],'Notice Karolin sans correspondance établie avec la liste typologique.','',a[14],a[15]])
with (C/'Catalogue_concorde.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,delimiter=';');wr.writerow(['D Arn ou témoin','ID Karolin','Date notice disponible','Date éditoriale','Institution (actuelle si notice rapprochée, historique sinon)','Cote','État déclaré ou constat à établir','Matrice ou attribution provisoire','Iconographie de la matrice','Légende typologique','Dimensions du type chez Geib, mm H × L','Diamètre individuel','Tradition ou qualification diplomatique','Fondement de la concordance','Fac-similé de l’édition','Notice de fonds ou portail','Fiche Karolin']);wr.writerows(data)
print(len(data),len(used),len(acts)-len(used))
