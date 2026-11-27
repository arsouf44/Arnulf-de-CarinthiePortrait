import csv,json,sys,math
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
W=Path(__file__).resolve().parent;O=W.parent/'outputs/Corpus'
def readcsv(name):
    with (O/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
photos=sorted((W/'photos').glob('*.jpg'))+sorted((W/'adler').glob('*.jpg'))
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
def sheet(seq,prefix):
    for begin in range(0,len(seq),12):
        tile=Image.new('RGB',(660,4*216),'#272927');d=ImageDraw.Draw(tile)
        for i,(nm,im) in enumerate(seq[begin:begin+12]):
            a,b=i%3*220,i//3*216
            img=im.resize((200,180),Image.Resampling.LANCZOS).convert('RGB')
            tile.paste(img,(a,b));d.text((a,b+181),str(begin+i)+' '+nm[:25],font=font)
            for j in range(1,10):
                d.line((a+j*20,b+177,a+j*20,b+179),fill='white')
                d.line((a,b+j*18,a+2,b+j*18),fill='white')
        tile.save(W/(prefix+str(begin//12)+'.jpg'),quality=91)
def label(f):return f.stem.replace('images_','').replace('_sceau','').replace('_recto',' R').replace('_verso',' V')
if __name__=='__main__':
    seq=[]
    for f in photos:
        im=Image.open(f);im.thumbnail((800,800));seq.append((label(f),im.copy()))
    sheet(seq,'inspection_')
