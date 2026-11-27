from planches import *
im,d=init('Planche VI   ·   Contrôle de la restitution','Manteau et rosette : de la cire au modèle','Les deux premières colonnes rapprochent l’empreinte de l’épaule en 3D. La troisième isole la lecture du bijou.')
def on_gray(path,box=None):
    f=Image.open(path).convert('RGBA')
    if box:f=f.crop(box)
    canvas=Image.new('RGB',f.size,'#444843');canvas.paste(f,mask=f.getchannel('A'));return canvas
feat=crop.crop((62,423,475,720))
model=on_gray(O/'Vues'/'Profil_droit.png',(252,488,845,981))
pic(im,feat,(60,254,605,504));pic(im,model,(695,254,605,504));pic(im,first,(1331,254,584,504))
tt(d,60,780,'A   ·   Empreinte de 896','La ligne supérieure quitte l’attache\net descend sous le cou. Les autres plis\ns’ouvrent progressivement vers le bas.')
tt(d,695,780,'B   ·   Épaule droite du modèle','Le manteau couvre la poitrine et laisse\nparaître la tunique à l’épaule. La chute\nsous le bord du sceau est restituée.')
tt(d,1331,780,'C   ·   Détail de la rosette','La cire porte un large relief. Sur le buste,\nune seule pierre centrale bombée repose\nsur un support légèrement polylobé.')
pic(im,on_gray(O/'Vues'/'Fibule.png'),(1390,995,420,348))
d.text((60,1120),'Contrôle de position',font=font(31,False,True),fill=ink)
d.multiline_text((60,1185),'La position du cabochon se contrôle dans le profil recalé sur l’oreille et le nez.\nLe grenat rouge, la courbure de sa calotte et sa bâte fine sont des choix de restitution.\nLe retour du manteau passe sous le bord du support.',font=font(24),fill=muted,spacing=9)
footer(d,'Cire : Stiftsarchiv St. Gallen, A1 A6 (CC BY-NC). Vues du modèle réalisées dans Blender. Les recadrages ont des échelles différentes.')
im.save(O/'Comparaison_costume_896.jpg',quality=94)
