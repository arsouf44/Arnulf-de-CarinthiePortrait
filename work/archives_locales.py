from inventory import *
import shutil,zipfile,hashlib,struct
from PIL import Image
root=out.parent
scan=root/'Ressources';scan.mkdir(exist_ok=True)
for source,name in [('lps.zip','Scan_Lee_Perry_Smith_original.zip'),('License.txt','Licence_scan_CC_BY_3.txt'),('yeux.obj','Yeux_MakeHuman_CC0.obj')]:
    shutil.copyfile(w/source,scan/name)
records=[]
with zipfile.ZipFile(out/'Cliches_de_travail.zip','w',compression=zipfile.ZIP_STORED,allowZip64=True) as archive:
    for r in arn:
        for im in r['im']:
            name=im['f'].replace('/','_')+'.jpg'
            f=w/'photos'/name
            if not f.exists():continue
            image=Image.open(f);image.verify()
            width,height=Image.open(f).size
            assert (width,height)==(im['w'],im['h'])
            archive.write(f,name)
            records.append((r['id'],r['c'],name,im['v'],width,height,im.get('cr',r.get('dpf','')),im.get('cap',''),src(r),imgurl(im),meta['r2']+im['f']+'.png' if im.get('pb') else '',hashlib.sha256(f.read_bytes()).hexdigest()))
csvout('Inventaire_des_cliches.csv',['Identifiant','Cote','Fichier dans le ZIP','Vue','Largeur px','Hauteur px','Crédit disponible','Nature du cliché','Notice','Fichier consulté','Maître PNG référencé','SHA-256'],records)
for f in ['posse3.jpg','posse4.jpg','posse5.jpg']:
    shutil.copyfile(w/f,out/('Posse_planche_'+f[5]+'.jpg'))
print(len(records))
