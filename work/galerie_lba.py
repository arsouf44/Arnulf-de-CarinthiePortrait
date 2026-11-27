from fonds_visuels import *
rows=[r for r in readcsv('Vues_LBA.csv') if not r['Négatif'].startswith('Karteikarte')]
seq=[]
for r in rows:
    f=W/'lba'/(r['ID']+'.jpg')
    try:
        im=Image.open(f);im.thumbnail((520,520));seq.append((r['ID'],im.copy()))
    except OSError:seq.append((r['ID']+' • erreur',Image.new('RGB',(130,130))))
sheet(seq,'lba_general_')
(W/'lba_ordre.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
print(len(rows))
