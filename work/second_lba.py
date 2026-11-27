from fonds_visuels import *
orders=json.loads((W/'details_lba.json').read_text())
cut={0:(103,82,66),1:(102,92,54),2:(106,87,60),4:(104,93,53),5:(108,89,65),6:(107,93,66),
8:(93,89,61),9:(104,87,57),10:(99,90,71),11:(105,86,65),12:(111,91,67),13:(114,92,70),14:(109,95,72),
15:(110,78,68),16:(110,80,68),17:(108,63,66),18:(107,83,68),19:(109,89,68),20:(103,85,68),21:(99,78,68),
22:(89,85,73),23:(111,91,64),25:(90,99,67),26:(103,93,62),27:(107,104,70),28:(105,85,61),29:(111,90,60),
30:(106,90,60),31:(102,95,61),33:(84,86,64),34:(104,94,59),35:(102,87,62),36:(89,90,60),38:(118,93,68),
40:(109,86,52),42:(102,88,56),43:(114,94,63),47:(120,91,61),48:(104,86,65),49:(101,100,61),52:(100,95,66),
54:(103,96,61),55:(105,90,64),56:(77,80,60),57:(89,92,65),59:(111,91,60),60:(115,97,55),
64:(101,93,68),68:(98,93,64),69:(103,98,74),70:(91,94,52),71:(105,96,54)}
seq=[];mapping={};D=W/'portraits_lba';D.mkdir(exist_ok=True)
for idx,(cx,cy,sz) in cut.items():
    gr,id,bb,url=orders[idx];p=W/'lba_details'/(id+'.jpg');im=Image.open(p)
    box=tuple(round(v) for v in ((cx-sz/2)/200*im.width,cy/180*im.height-sz/400*im.width,(cx+sz/2)/200*im.width,cy/180*im.height+sz/400*im.width))
    tile=im.crop(box);tile.thumbnail((960,960));tile.save(D/(id+'.jpg'),quality=95)
    seq.append((id+' #'+str(idx),ImageOps.autocontrast(tile.convert('L'),cutoff=.45)));mapping[id]=[gr,idx,box]
sheet(seq,'lba_face_')
(W/'lba_boxes.json').write_text(json.dumps(mapping),encoding='utf8')
