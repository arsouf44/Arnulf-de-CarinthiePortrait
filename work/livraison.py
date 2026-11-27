from pathlib import Path
import zipfile,hashlib,csv
from PIL import Image
W=Path(__file__).resolve().parent;O=W.parent/'outputs'
expected=['Trois_quarts','Face','Profil_droit','Profil_gauche','Dos','Visage','Chevelure','Diademe','Fibule','Drape','Sertissure','Tissage','Profil_cale','Tempe']
for stem in expected:
    with Image.open(O/'Vues'/(stem+'.png')) as im:
        dim=1400 if stem in ['Sertissure','Tissage'] else 1080
        assert im.size==((1030,702) if stem=='Profil_cale' else (dim,dim)) and im.getchannel('A').getextrema()[1]>0
    with Image.open(O/'Vues'/(stem+'.png')) as im:
        im.verify()
for s in ['unification_vues','plan_joaillerie','facia_vues','unification_exports','unification_variantes','unification_controle3d']:
    assert 'Blender quit' in (W/(s+'.log')).read_text(encoding='utf8',errors='replace')
archive=O/'Arnulf_896_projet.zip'
temp=W/'dossier_complet.tmp.zip'
manifest=O/'Inventaire_livraison.csv'
files=sorted(p for p in O.rglob('*') if p.is_file() and p not in [archive,manifest])
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f,delimiter=';');wr.writerow(['Chemin dans le dossier','Octets','SHA-256'])
    for p in files:
        with p.open('rb') as src:sha=hashlib.file_digest(src,'sha256').hexdigest()
        wr.writerow([p.relative_to(O).as_posix(),p.stat().st_size,sha])
with zipfile.ZipFile(temp,'w',allowZip64=True) as z:
    for p in [*files,manifest]:
        comp=zipfile.ZIP_DEFLATED if p.suffix in ('.obj','.glb','.mtl','.md','.csv','.txt') else zipfile.ZIP_STORED
        z.write(p,p.relative_to(O).as_posix(),compress_type=comp,compresslevel=1)
with zipfile.ZipFile(temp) as z:
    assert z.testzip() is None and len(z.namelist())==len(files)+1
temp.replace(archive)
print('Dossier vérifié',len(files)+1,archive.stat().st_size)
