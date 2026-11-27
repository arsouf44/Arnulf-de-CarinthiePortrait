from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
v=np.load('work/headsrc.npy')
fs=np.load('work/faces.npy',allow_pickle=True)
out=Image.new('RGB',(1200,640),'white');d=ImageDraw.Draw(out)
for p in fs:
    q=v[list(p)]
    if q[:,1].max()>-.072 or q[:,2].min()<.22 or q[:,2].max()>.261:continue
    def xy(co):
        return (int((co[0]-.006)*22000),int((.254-co[2])*20000))
    pts=[xy(co) for co in q]
    z=q[:,1].mean();color=int(np.clip((z+.107)*6500+40,25,230))
    d.polygon(pts,fill=(color,color,color),outline=(24,86,97))
for i in range(1,6):
    xx=xy([i*.01,0,0])[0];d.line([(xx,0),(xx,640)],fill='#ff9898');d.text((xx,2),str(i*10),fill='red')
for i in range(228,255,2):
    yy=xy([0,0,i/1000])[1];d.text((1,yy),str(i),fill='red');d.line([(25,yy),(39,yy)],fill='red')
out.save('work/eye_wire.jpg')
