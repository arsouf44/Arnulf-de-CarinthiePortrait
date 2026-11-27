from inventory import *
from bs4 import BeautifulSoup
from collections import defaultdict
from functools import lru_cache
@lru_cache(None)
def lines(page):
    f=w/'ocr'/f'{page:03d}.html'
    if not f.exists():return []
    return [x.get_text(' ',strip=True) for x in BeautifulSoup(f.read_bytes(),'html.parser').select('.ocr_line')]
groups={
'SI 1':'1 4 5',
'SI 2':'2 10 11 15 16 17 19 20 25 26 28 32 37 38 44 48 49 50 51 52 53 58A 58A1 59 63 65 66 67 68 69 (72) 73 74 75 77 (78) 81 82 83 84 96 99 102 103 111 179 182',
'SI 3':'71 110 114 115 116 119 121 129 130 133 135 136 139',
'SI 4':'113',
'SI 5':'145 146 147 148 151 152 (156) 157 160 162 165 167 169 170 173',
'B 1':'141',
'Faux selon Kehr':'36 61 62 163 184 193'}
types={'SI 1':('Gemme antique, ménade','ARNOLFVS GRATIA DI REX','env. 53 × 46, forme A'), 'SI 2':('Profil, laurier et rubans, bouclier et lance droite','ARNOLFVS REX','40 × 38, forme B'), 'SI 3':('Profil, laurier sans ruban, lance oblique','ARNOLFVS PIVS REX','45–46 × 41, forme C'), 'SI 4':('Profil, cercle serti, sans armes','ARNOLFVS REX',''), 'SI 5':('Profil, diadème en bandeau, bouclier et lance','ARNOLFVS IMPR AVG',''), 'B 1':('Bulle de plomb, avers armé, revers à inscription','ARNOL[FVS] IMP AVG / RENo | VATIo | REGNI· | FRAN',''), 'Faux selon Kehr':('à consulter individuellement','','')}
ed={r[0]:r for r in items}
def hpos(num,i):
    pattern=re.compile(r'^[†*+ ]*'+str(num)+r'\s*[.:]\s*$')
    for j in (i,i-1,i-2,i-3):
        for n,l in enumerate(lines(j)):
            if pattern.fullmatch(l): return j,n
    return i,-1
def getloc(num,i):
    j,n=hpos(num,i)
    if n<0:return j,''
    ls=(lines(j)[n:]+lines(j+1))[:38]
    for k,l in enumerate(ls):
        if k>0 and re.fullmatch(r'[†*+ ]*\d{1,3}\.',l):break
        if re.search(r'(?:[Oo]r[gij].{2,11}[dDM][iIl]?plom|[Oo]riginal|[Ff]alschung|[Nn]achzeichn).{0,85}(?:archiv|[Bb]iblio|[Mm]useum|[Ss]ammlung)',l):
            return j,re.split(r'\s?[—–]\s?|\)\.',re.sub(r'^\d+ ','',' '.join(ls[k:k+2])))[0].split(' (A')[0][:200]
    return j,''
months={'janvier':'Januar','février':'Februar','mars':'März','avril':'April','mai':'Mai','juin':'Juni','juillet':'Juli','août':'August','septembre':'September','octobre':'Oktober','novembre':'November','décembre':'Dezember'}
def candidates(r):
    overrides={'STGALL-A4-A9':'111','STGALL-A4-A8':'110','STGALL-FF3-L21':'133','STGALL-A1-A6':'146','STGALL-FF3-L36':'151','STGALL-FF3-L37':'165'}
    if r['id'] in overrides:return [overrides[r['id']]]
    b=re.search(r'DD Arn,? n°\s*(\d+)',r.get('bi',''))
    if b:return [b.group(1)]
    f=re.fullmatch(r'(\d+)(?:er)? (\w+) (\d+)',r['d'])
    if not f:return []
    day,month,year=f.groups()
    return [k for k,row in ed.items() if re.search(r'\b'+year+' '+months.get(month,'---')+r' '+day+r'\b',row[1] or '')]
paired=defaultdict(list)
for r in arn:
    cc=candidates(r)
    if len(cc)==1:paired[cc[0]].append(r)
rows=[]
for typ,nums in groups.items():
    for v in nums.split():
        num=re.match(r'\(?(\d+)',v).group(1)
        e=ed.get(num)
        if e is None:continue
        j,loc=getloc(num,e[3])
        matched=paired[num]
        if num=='58':matched=[r for r in paired[num] if r['id']=={'58A':'MARBURG-75-54','58A1':'MARBURG-75-53'}[v]]
        loc={'1':'Coire (Chur)','10':'Paris, Bibliothèque nationale, Latin 9264','99':'Metz, collection Dufresne (localisation de l’édition)','113':'Bruxelles, Bibliothèque royale (localisation de l’édition)','135':'Munich','141':'Parme','145':'Munich'}.get(num,'')
        if typ=='SI 5':types[typ]=(types[typ][0],types[typ][1],'44 × 40, forme D')
        stat='Empreinte citée dans l’édition de 1940'
        if '(' in v:stat='Occurrence entre parenthèses chez Kehr'
        if num in ('179','182'):stat='Empreinte de type SI 2 sur acte faux'
        if typ.startswith('Faux'):stat='Sceau classé faux par Kehr'
        rows.append([v,typ,e[1],*types[typ],stat,loc,' / '.join(r['c'] for r in matched),' / '.join(r.get('dpf','') for r in matched),' / '.join(src(r) for r in matched),'https://www.digitale-sammlungen.de/de/view/bsb00000435?page='+str(j),'https://www.dmgh.de/mgh_dd_arn/img/150/mgh_dd_arn_00038.jpg'])
csvout('Empreintes_citees_par_Kehr.csv',['D Arn, témoin','Type Kehr','Date édition','Iconographie','Légende par type, développements exclus','Dimensions comparatives du type chez Geib en mm, H × L','Qualification diplomatique','Extrait OCR de localisation, lecture à contrôler sur la vue','Cote Karolin associée par numéro ou date unique','Institution actuelle selon ce rapprochement','Notice','Vue de la notice ou du texte','Table des types, p. XXXIX ; voir aussi XXXVIII'],rows)
if __name__=='__main__':
    for v in rows: print(v[0],v[1],v[2],v[7][:82],v[8])
