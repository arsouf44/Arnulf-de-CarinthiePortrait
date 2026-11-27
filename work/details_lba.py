from fonds_visuels import *
rs=json.loads((W/'lba_ordre.json').read_text(encoding='utf8'));dest=W/'lba_details';dest.mkdir(exist_ok=True)
# Cadrages dans les vues générales. Les numéros omis ont été examinés au même
# grossissement et montrent une zone sans sceau, un verso ou une coupe de document.
windows={
0:(157,122,26),1:(142,125,29),2:(154,125,25),3:(152,111,22),4:(143,122,28),5:(95,73,99),6:(93,65,102),
8:(143,121,20),9:(149,129,25),10:(155,122,29),13:(157,138,25),14:(123,85,100),
18:(154,142,27),19:(154,141,27),20:(154,141,27),21:(118,89,106),22:(118,89,106),23:(104,96,49),
24:(111,82,76),25:(110,82,76),26:(105,82,76),27:(107,90,76),
33:(155,123,26),34:(148,121,26),35:(156,120,28),36:(158,125,26),37:(149,132,28),38:(159,122,28),39:(168,119,32),
40:(128,116,28),41:(159,112,26),43:(142,131,28),44:(154,123,27),45:(137,117,25),46:(143,131,27),47:(137,114,25),
48:(151,127,26),49:(158,127,22),50:(170,133,25),51:(151,125,19),53:(144,143,34),54:(148,117,20),55:(177,129,26),
56:(153,118,31),57:(48,124,24),58:(148,122,25),59:(144,119,25),60:(151,124,28),61:(150,126,24),62:(155,108,26),
63:(137,130,28),64:(136,132,15),65:(166,119,32),66:(146,124,24),67:(144,119,30),68:(152,122,29),69:(168,129,24),
70:(177,125,31),71:(158,131,27),72:(153,120,25),74:(148,132,27),75:(150,96,31),76:(117,152,28),77:(95,137,23),
78:(152,123,26),79:(176,140,23),80:(139,152,24),81:(155,128,22),82:(149,143,22),85:(127,119,44),86:(121,157,35),87:(144,119,31)}
conf=[];order=[]
for i,r in enumerate(rs):
    if i not in windows:continue
    x,y,size=windows[i];w,h=int(r['Largeur native']),int(r['Hauteur native'])
    box=[round(w*x/200-w*size/400),round(h*y/180-w*size/400),round(w*size/200),round(w*size/200)]
    box[0]=max(0,min(w-box[2],box[0]));box[1]=max(0,min(h-box[3],box[1]))
    url=r['Service IIIF']+'/'+','.join(map(str,box))+'/max/0/default.jpg'
    target=dest/(r['ID']+'.jpg')
    conf.append(f'url = "{url}"\noutput = "{target.as_posix()}"')
    order.append([i,r['ID'],box,url])
(W/'details_lba.curl').write_text('\n'.join(conf),encoding='utf8')
(W/'details_lba.json').write_text(json.dumps(order),encoding='utf8')
if 'planche' in sys.argv:
    seq=[]
    for i,id,_,_ in order:
        try:
            im=Image.open(dest/(id+'.jpg'));im.thumbnail((600,600));im=ImageOps.autocontrast(im.convert('L'),cutoff=.4)
        except OSError:im=Image.new('L',(120,120))
        seq.append((id,im))
    sheet(seq,'lba_tetes_')
