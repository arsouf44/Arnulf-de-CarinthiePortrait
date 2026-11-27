from pathlib import Path
import json,re,csv
W=Path(__file__).resolve().parent;O=W.parent/'outputs/Corpus';L=W/'lba'
def cfg(p,pairs):
    p.write_text('\n'.join(f'url = "{u}"\noutput = "{f.as_posix()}"' for u,f in pairs),encoding='utf8')
todo=[]
for f in sorted(L.glob('*.html')):
    s=f.read_text(encoding='utf8',errors='replace')
    m=re.search(r'/signposting/describedby/([a-f0-9-]+)',s) or re.search(r'/entities/urkunde/([a-f0-9-]+)',s)
    if m:todo.append(('https://urkundenrepositorium.uni-marburg.de/server/iiif/'+m[1]+'/manifest',f.with_suffix('.json')))
cfg(W/'manifestes.curl',todo)
views=[];inventory=[]
for f in sorted(L.glob('*.json')):
    try:d=json.loads(f.read_text(encoding='utf8'))
    except ValueError:continue
    for j,c in enumerate(d.get('sequences',[{}])[0].get('canvases',[])):
        name=c['label'];res=c['images'][0]['resource'];service=res['service']['@id'].rstrip('/')
        id=f.stem+'-'+str(j)
        url=service+'/full/!1300,1300/0/default.jpg'
        inventory.append([id,f.stem,name,c['width'],c['height'],d.get('license',''),d['@id'],service,url])
        views.append((url,L/(id+'.jpg')))
cfg(W/'vues_lba.curl',views)
with (O/'Vues_LBA.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter=';');w.writerow(['ID','LBA','Négatif','Largeur native','Hauteur native','Droits du manifeste','Manifeste','Service IIIF','Vue de repérage']);w.writerows(inventory)
print(len(todo),'notices avec UUID',len(views),'vues')
