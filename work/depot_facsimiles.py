from pathlib import Path
from html import unescape
import re,csv,json
W=Path(__file__).resolve().parent;O=W.parent/'outputs/Corpus'
L=W/'lba';L.mkdir(exist_ok=True);A=W/'adler';A.mkdir(exist_ok=True)
clean=lambda s:' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
s=(W/'reg_mgh.html').read_text(encoding='utf8')
rows=[]
for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>',s,re.S):
    cells=re.findall(r'<td\b[^>]*>(.*?)</td>',tr,re.S)
    if len(cells)<6 or 'DArn.' not in cells[1]:continue
    urls=list(dict.fromkeys(re.findall(r'href="(https?[^"]+)"',cells[5])))
    rows.append([clean(cells[1]).split('(')[0].strip(),clean(cells[3]),clean(cells[4]),clean(cells[5]),' | '.join(urls)])
with (O/'Facsimiles_MGH.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Diplôme','Date','Dépôt','Références photographiques MGH','URL de consultation']);w.writerows(rows)
links=sorted(set(re.findall(r'https://urkundenrepositorium.uni-marburg.de/handle/lba/\d+',s)))
def config(file,pairs):
    file.write_text('\n'.join(f'url = "{u}"\noutput = "{p.as_posix()}"' for u,p in pairs),encoding='utf8')
config(W/'notices_lba.curl',[(u,L/(u.split('/')[-1]+'.html')) for u in links])
ad=(W/'moulages_adler.html').read_text(encoding='utf8')
casts=[]
for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',ad,re.S):
    if 'Siegelabguss: Arnulf' not in row:continue
    c=re.findall(r'<td\b[^>]*>(.*?)</td>',row,re.S)
    url='https://www.gesellschaftadler.org'+re.search(r'href="([^"]+/bild/[^"]+)"',c[0]).group(1)
    casts.append([*[clean(x) for x in c[1:]],url])
with (O/'Moulages_Adler.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['Cote','Attribution','Légende','Champ libre','Datation dans le catalogue','Note du catalogue','Photographie']);w.writerows(casts)
config(W/'moulages.curl',[(c[-1],A/(c[0]+'.jpg')) for c in casts])
print(len(rows),len(links),len(casts))
