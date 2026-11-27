from pathlib import Path
from math import sin, cos, pi, sqrt, atan2, exp, radians
import random
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

W=Path(__file__).resolve().parent
O=W.parent/'outputs'
T=O/'Textures'
R=O/'Vues';R.mkdir(exist_ok=True)
def collection(name):
    obj=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(obj);return obj
def move(obj,col):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    col.objects.link(obj);return obj
def material(name,color,rough,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    return m
def mesh(name,verts,faces,mat,col,uvs=None):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    o=bpy.data.objects.new(name,d);col.objects.link(o);d.materials.append(mat)
    for p in d.polygons:p.use_smooth=True
    if uvs:
        layer=d.uv_layers.new()
        for p in d.polygons:
            for i in p.loop_indices:layer.data[i].uv=uvs[d.loops[i].vertex_index]
    return o
def path_object(name,mat,r,col):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=2;data.bevel_depth=r;data.bevel_resolution=1
    o=bpy.data.objects.new(name,data);col.objects.link(o);data.materials.append(mat);return o
def spline(obj,pts,cycle=False,radii=None):
    sp=obj.data.splines.new('POLY');sp.points.add(len(pts)-1)
    for j,(p,co) in enumerate(zip(sp.points,pts)):
        p.co=(*co,1)
        if radii:p.radius=radii[j]
    sp.use_cyclic_u=cycle
def wire(name,pts,mat,r,col,cycle=False):
    o=path_object(name,mat,r,col);spline(o,pts,cycle);return o
def image_node(m,file,space):
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(T/file),check_existing=True)
    t.image.colorspace_settings.name=space;t.image.pack();return t
def smooth(o,n):
    s=o.modifiers.new('Subdivision de surface','SUBSURF');s.levels=n;s.render_levels=n
    return s
def cube_bevel(name,loc,scale,mat,angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name
    o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=angle
    o.data.materials.append(mat);move(o,jewel)
    mod=o.modifiers.new('Arêtes rabattues','BEVEL');mod.width=.00045;mod.segments=3
    return o
def oval(name,p,u,v,n,rx,ry,profile,mat,col,seg=56):
    vv=[];ff=[]
    for r,h in profile:
        for i in range(seg):
            a=2*pi*i/seg;vv.append(p+u*(r*rx*cos(a))+v*(r*ry*sin(a))+n*h)
    for j in range(len(profile)-1):
        for i in range(seg):
            a=j*seg+i;b=j*seg+(i+1)%seg;ff.append((a,b,b+seg,a+seg))
    ff.extend([tuple(reversed(range(seg))),tuple(range(len(vv)-seg,len(vv)))])
    uv=[(.5+.47*r*cos(2*pi*i/seg),.5+.47*r*sin(2*pi*i/seg)) for r,_ in profile for i in range(seg)]
    return mesh(name,vv,ff,mat,col,uv)
scan=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bpy.context.view_layer.objects.active=scan
if scan.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
headcol=collection('01 • Tête | scan sculpté')
haircol=collection('02 • Chevelure | mèches')
crown=collection('03 • Diadème | SI 5')
cloth=collection('04 • Vêtement | drapé')
jewel=collection('05 • Fibule | interprétation')
studio=collection('06 • Studio et vues')
move(scan,headcol);scan.name='Tête • variante de profil, 896'
m=scan.data.materials[0];bs=m.node_tree.nodes.get('Principled BSDF')
normal=image_node(m,'Peau_normales_4096.png','Non-Color');nm=m.node_tree.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.7
m.node_tree.links.new(normal.outputs[0],nm.inputs['Color']);m.node_tree.links.new(nm.outputs[0],bs.inputs['Normal'])
rough=image_node(m,'Peau_rugosite_4096.png','Non-Color');m.node_tree.links.new(rough.outputs[0],bs.inputs['Roughness'])
orig=np.load(W/'headsrc.npy')
scan.shape_key_add(name='Sculpture principale')
ret=scan.shape_key_add(name='Variante • profil avant accentuation')
for k,co in zip(ret.data,orig):k.co=co
ret.value=0
exec(compile((W/'palpebres.py').read_text(encoding='utf8'),str(W/'palpebres.py'),'exec'))
tree=BVHTree.FromPolygons([v.co.copy() for v in scan.data.vertices],[list(p.vertices) for p in scan.data.polygons])
smooth(scan,3)
disp=scan.modifiers.new('Microrelief photographique 6000 px','DISPLACE');disp.texture_coords='UV';disp.strength=.00065;disp.mid_level=.5
tx=bpy.data.textures.new('Déplacement 16 bits • scan','IMAGE');tx.image=bpy.data.images.load(str(T/'Peau_deplacement_6000.png'));tx.image.colorspace_settings.name='Non-Color';tx.image.pack();disp.texture=tx
gold=material('Or travaillé • analogie viennoise',(.82,.524,.161),.30,.95)
bright=material('Filets polis',(.70,.43,.18),.24,.84)
darkgold=material('Métal en retrait',(.24,.118,.048),.43,.69)
def apply_maps(mat,normalfile,roughfile,strength):
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;bs=nodes.get('Principled BSDF')
    nm=nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=strength
    links.new(image_node(mat,normalfile,'Non-Color').outputs[0],nm.inputs['Color'])
    links.new(nm.outputs[0],bs.inputs['Normal'])
    links.new(image_node(mat,roughfile,'Non-Color').outputs[0],bs.inputs['Roughness'])
apply_maps(gold,'Or_normales_2048.png','Or_rugosite_2048.png',.48)
def gemstone(name,color,ior):
    m=material(name,color,.125)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['IOR'].default_value=ior;b.inputs['Transmission Weight'].default_value=.31
    b.inputs['Coat Weight'].default_value=.55;b.inputs['Coat Roughness'].default_value=.085
    return m
garnet=gemstone('Grenat • analogie Reichskrone',(.235,.012,.023),1.76)
blue=gemstone('Saphir • analogie Reichskrone',(.011,.052,.255),1.76)
green=gemstone('Émeraude • analogie Reichskrone',(.009,.195,.093),1.58)
thread=material('Fil teint • bord du manteau',(.30,.118,.067),.68)
hairm=[material('Cheveux • '+str(i),col,.48) for i,col in enumerate([(.047,.022,.015),(.065,.032,.020),(.034,.016,.011),(.085,.048,.031)])]
def textile(name,color):
    m=material(name,(.29,.1,.1),.86)
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Sheen Weight'].default_value=.23
    t=image_node(m,color+'_couleur_photo4K.jpg','sRGB')
    m.node_tree.links.new(t.outputs[0],bs.inputs['Base Color'])
    apply_maps(m,color+'_normales_photo4K.jpg',color+'_rugosite_photo4K.jpg',.72)
    for term,slot in [('anisotropie','Anisotropic'),('orientation','Anisotropic Rotation')]:
        tex=image_node(m,color+'_'+term+'_photo4K.jpg','Non-Color')
        m.node_tree.links.new(tex.outputs[0],bs.inputs[slot])
    bs.inputs['Sheen Weight'].default_value=.31 if color=='Manteau' else .18
    return m
wool=textile('Manteau • textile ocre doré','Manteau')
linen=textile('Tunique • textile violacé à motifs','Tunique')
def surface(o,d):
    p=tree.ray_cast(Vector(o)+Vector(d)*.5,-Vector(d),.7)[0]
    return p
def radial(a,z):
    d=Vector((sin(a),-cos(a),0));org=Vector((0,-.017,z));p=surface(org,d)
    return (p if p is not None else org+d*.065),d
def band(a,t):
    z=.265+.030*cos(a)+.026*t
    for iteration in range(3):
        section,_=radial(a,z)
        z=.257-.425*(section.y+.003)+.026*t
    p,d=radial(a,z);return p+d*.0045
N=192
cs=[(-.5,-.0011),(-.52,.0001),(-.46,.0009),(-.34,.001),(0,.0008),(.34,.001),(.46,.0009),(.52,.0001),(.5,-.0011)]
vv=[];ff=[]
for t,rad in cs:
    for i in range(N):
        a=i*2*pi/N;p=band(a,t);vv.append(p+Vector((sin(a),-cos(a),0))*rad)
for j in range(len(cs)):
    for i in range(N):
        k=(j+1)%len(cs);ff.append((j*N+i,j*N+(i+1)%N,k*N+(i+1)%N,k*N+i))
bandmesh=mesh('Bandeau cintré et revers',vv,ff,gold,crown)
layer=bandmesh.data.uv_layers.new()
for poly in bandmesh.data.polygons:
    j,i=divmod(poly.index,N)
    for li,(a,b) in zip(poly.loop_indices,[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]):
        layer.data[li].uv=(8*a/N,b/len(cs))
def frame(a):
    p=band(a,0);u=(band(a+.005,0)-band(a-.005,0)).normalized()
    up=(band(a,.03)-band(a,-.03)).normalized();n=u.cross(up).normalized();v=n.cross(u).normalized()
    return p,u,v,n
def setting(name,p,u,v,n,rx,ry,stone):
    oval('Sertissure • '+name,p,u,v,n,rx,ry,[(.97,.00085),(1,.00115),(.96,.00175),(.87,.00193),(.81,.00164)],bright,crown,72)
    oval('Cabochon • '+name,p,u,v,n,rx*.88,ry*.88,[(1,.00153),(.96,.00190),(.84,.00241),(.65,.00285),(.40,.0032),(.17,.00335),(.02,.00338)],stone,crown,72)
    for i in range(4):
        a=pi*(.25+i*.5);dir=u*(rx*cos(a))+v*(ry*sin(a))
        wire('Griffe rabattue • '+name,[p+dir*s+n*h for s,h in [(1,.00115),(.98,.00170),(.91,.0020),(.83,.00212)]],bright,.00017,crown)
for side in [-1,1]:
    a=side*.72
    p,u,v,n=frame(a)
    label='flanc visible' if side==-1 else 'flanc restitué par symétrie'
    setting(label,p,u,v,n,.0063,.0036,blue)
    # A shallow ridge tapers back from the oval. Its outline is clearer on FF3 L36.
    rib=path_object('Nervure effilée • '+label,gold,.00125,crown)
    pts=[]
    for j in range(21):
        q=j/20;aa=side*(.76+.56*q);pp,uu,vv,nn=frame(aa)
        pts.append(band(aa,.08+.07*sin(pi*q))+nn*.00072)
    spline(rib,pts,radii=[.78*sin(pi*j/20)**.65+.04 for j in range(21)])
    ridges=[];polys=[];ruv=[]
    for j in range(37):
        q=j/36;aa=side*(.77+.52*q)
        pp,uu,vv,nn=frame(aa)
        for k in range(9):
            t=k/4-1;w=(1-q)**.75
            foot=band(aa,.01+.12*q+t*(.113*w+.008))
            ridges.append(foot+nn*(.00095+.0019*w*(1-t*t)))
            ruv.append((q,.5+t*.5))
            if j and k:
                idx=j*9+k;polys.append((idx-10,idx-1,idx,idx-9))
    mesh('Relief étiré au revers de l’ovale • '+label,ridges,polys,gold,crown,ruv)
for i,level in enumerate([-.175,.21]):
    p,u,v,n=frame(0)
    setting('front '+str(i+1),band(0,level),u,v,n,.0027,.0029,[garnet,green][i])
for side in [-1,1]:
    aa=pi+side*.13;p=band(aa,-.46)
    for k in range(5):
        tail=[p+Vector((side*(k-2)*.00062+side*.0031*sin(pi*j/18),.0026*sin(pi*j/18)+.0013*j/18,-(.021+.0012*k)*j/18)) for j in range(19)]
        wire('Lien arrière • lecture de Geib',tail,thread,.00052,crown)
# Short swept layers follow the scanned skull; their free ends descend at the nape.
center=Vector((0,-.021,.254))
def hairline(a):
    return 1.62-.55*cos(a)+.32*max(-cos(a),0)+.075*sin(3*a+.3)+.034*cos(8*a)
def scalp(a,t):
    d=Vector((sin(t)*sin(a),-sin(t)*cos(a),cos(t)));p=surface(center,d)
    return (p if p is not None else center+d*.073),d
v=[];f=[];ns=152;nr=30
for j in range(nr+1):
    for i in range(ns):
        a=2*pi*i/ns;t=.001+(hairline(a)-.001)*j/nr
        p,d=scalp(a,t);v.append(p+d*(.0015 if j<nr else .00055))
for j in range(nr):
    for i in range(ns):f.append((j*ns+i,(j+1)*ns+i,(j+1)*ns+(i+1)%ns,j*ns+(i+1)%ns))
mesh('Sous-couche de chevelure',v,f,hairm[0],haircol)
rng=random.Random(896)
for g in range(12):
    # The groups can be hidden independently for interactive display.
    obj=path_object('Mèches '+str(g+1).zfill(2),hairm[g%4],.00016 if g%3 else .00022,haircol)
    obj.data.bevel_resolution=0
    for s in range(690):
        a=rng.uniform(-pi,pi);limit=hairline(a);t0=limit*sqrt(rng.uniform(.0002,1))
        length=rng.uniform(.40,.78);flow=(.30+.11*sin(4*a+3*t0)+rng.uniform(-.035,.035))*(1 if sin(a+.36)>0 else -1)
        pts=[];radii=[]
        for j in range(7):
            q=j/6;aa=a+flow*q+.07*sin(pi*q)*sin(7*a+3*t0);tt=t0+length*q
            clamp=min(tt,hairline(aa));p,d=scalp(aa,clamp)
            p+=d*(.0017+.0028*sin(pi*q)+.0004*cos(12*a)+.00035*q)
            if tt>clamp:
                extra=tt-clamp;over=max(0.,min(1.,(.55-cos(aa))/.85))
                p.z-=over*extra*(.042-.009*cos(aa));p+=Vector((sin(aa),-cos(aa),0))*.0017*sin(extra*6)*over
            bz=.257-.425*(p.y+.003)
            if abs(p.z-bz)<.014:p-=Vector((sin(aa),-cos(aa),0))*.0036
            pts.append(p);radii.append([.56,.85,1,.95,.72,.43,.065][j])
        spline(obj,pts,radii=radii)
# Dressing is restricted to the torso. The complete scan is kept in the blend.
from mathutils import Matrix
pin_a=-2.12
pivot=Vector((0,-.016,0))
bust_turn=radians(-40)
turn=Matrix.Rotation(bust_turn,3,'Z')
body_tree=BVHTree.FromPolygons([turn@(vv.co-pivot)+pivot for vv in scan.data.vertices],[list(poly.vertices) for poly in scan.data.polygons])
neck=scan.vertex_groups.new(name='Cou et tête • limite sous le vêtement')
for vv in scan.data.vertices:
    a=atan2(vv.co.x,-vv.co.y)
    collar=.117+.003*(1+cos(a-pin_a))/2-.018*max(cos(a-bust_turn),0)
    if vv.co.z>collar-.005:neck.add([vv.index],1,'REPLACE')
cut=scan.modifiers.new('Présentation en buste • épaules couvertes','MASK');cut.vertex_group=neck.name
# Polylines in the A1 A6 reference crop, expressed in photograph pixels.
# These are centre lines of visible ridges and stop at the last readable point.
fold_lines=[
 [(196,488),(227,499),(272,505),(311,506),(346,501),(363,493),(372,481)],
 [(191,498),(220,514),(260,529),(309,542),(345,547),(376,542),(391,529),(398,513)],
 [(187,507),(215,529),(251,550),(296,569),(344,583),(389,586),(415,580),(424,571)],
 [(185,515),(209,542),(242,569),(284,596),(332,616),(378,623),(411,623),(432,617)],
 [(183,523),(203,558),(233,590),(271,622),(314,647),(361,660),(405,665),(446,662)],
 [(174,530),(189,568),(211,605),(243,642),(282,675),(318,695)],
 [(163,536),(169,578),(179,618),(199,660),(220,696)]]
# Compute a smooth Euclidean distance field around measured ridges at 1 px
# spacing. Only a low-relief interpretation is applied; the photograph supplies no depth.
fy,fx=np.mgrid[0:360,0:540];fx=fx+50;fy=fy+416
relief=np.zeros_like(fx,dtype=float)
for line in fold_lines:
    dist=np.full(fx.shape,1.e6)
    for (x1,y1),(x2,y2) in zip(line,line[1:]):
        dx=x2-x1;dy=y2-y1
        q=np.clip(((fx-x1)*dx+(fy-y1)*dy)/(dx*dx+dy*dy),0,1)
        dist=np.minimum(dist,(fx-x1-q*dx)**2+(fy-y1-q*dy)**2)
    relief+=np.exp(-dist/(7.0**2))
def cross_section(a,z):
    # A smooth tailoring volume bridges the open boundary of the shoulder scan.
    # The neckline encloses the unturned neck. The turn grows below the collar.
    d=Vector((sin(a),-cos(a),0))
    t=max(0,min(1,(.124-z)/.119))
    shoulder=1-exp(-3.8*t*t)
    chest=max(0,min(1,(.012-z)/.124))
    rx=.061+.114*shoulder-.020*chest
    ry=.062+.040*(1-exp(-2.8*t))+.012*chest
    relative=a-bust_turn*shoulder
    depth=1/sqrt((sin(relative)/rx)**2+(cos(relative)/ry)**2)
    return Vector((0,.006*t,z))+d*depth,d
def garment(a,t,mantle):
    gathered=(1+cos(a-pin_a))/2
    start=.117+.003*gathered-.018*max(cos(a-bust_turn),0)
    if mantle:
        separation=abs(sin((a-pin_a)/2))
        front=max(cos(a-bust_turn),0)
        rim=.098+.026*separation-.031*front**2
        start=rim+(start+.002-rim)*front**.8
    z=start*(1-t)-.087*t
    p,d=cross_section(a,z)
    if t<.19 and (not mantle or cos(a-bust_turn)>.1):
        startpoint=tree.ray_cast(Vector((0,0,z))+d*.30,-d,.55)[0]
        if startpoint is not None:
            q=t/.19;q=q*q*(3-2*q)
            mix=(1-q)*(max(cos(a-bust_turn),0) if mantle else 1)
            p=startpoint*mix+p*(1-mix)
    # Allowance for cloth; the under-tunic stays behind the mantle.
    p+=d*(.0026 if not mantle else .0064)
    if mantle:
        sx=247.5-1810*p.y;sy=692-1810*z
        ix=int(round(sx))-50;iy=int(round(sy))-416
        value=relief[iy,ix] if 0<=iy<360 and 0<=ix<540 else 0
        side=max(0,min(1,(-p.x+.015)/.055))
        spread=abs(sin((a-pin_a)/2))**.72
        fan=0.
        # Each fold leaves the same fastening. The lowest folds drop farther
        # across the chest, where the sheet hangs with more free length.
        for k,drop in enumerate([.014,.037,.069,.106,.155,.207]):
            crest=.097-drop*spread+.011*sin(a-pin_a)*spread-.006*spread*spread
            width=.0018+.00055*k+.0035*spread
            fan+=(.0012+.0040*spread)*exp(-((z-crest)/width)**2)
        free=max(0,min(1,(.080-z)/.14))
        fall=(.0024*sin(11*a+2.3*t)+.0013*sin(17*a-1.2*t))*free
        p+=d*(.0014*value*side+fan+fall)
        pleat=exp(-(sin((a-pin_a)/2)/.42)**2-(t/.32)**2)
        p.y+=.010*pleat;p.z+=.014*pleat
    return p
def curtain_angle(s,t,mantle):
    if not mantle:return pin_a+s*pi*2
    gap=.012+.62*t**.68
    return pin_a+gap+s*(2*pi-2*gap)
for mantle,mat,name in [(False,linen,'Tunique courte • épaule visible'),(True,wool,'Manteau ouvert • pans agrafés à droite')]:
    na=256;nt=152;v=[];f=[];uv=[]
    for j in range(nt+1):
        for i in range(na+1):
            t=j/nt;s=i/na;a=curtain_angle(s,t,mantle);v.append(garment(a,t,mantle));uv.append((3.15*s,.83*t))
    for j in range(nt):
        for i in range(na):
            h=j*(na+1)+i;f.append((h,h+na+1,h+na+2,h+1))
    o=mesh(name,v,f,mat,cloth,uv)
    so=o.modifiers.new('Épaisseur du tissage','SOLIDIFY');so.thickness=.0016
    if mantle:
        # The turned edges follow the two open termini, not a circular collar.
        for s in [0,1]:
            pts=[garment(curtain_angle(s,j/nt,True),j/nt,True) for j in range(nt+1)]
            wire('Lisière du pan',pts,wool,.00074,cloth)
        pts=[garment(curtain_angle(i/na,.003,True),.003,True) for i in range(na+1)]
        wire('Ourlet du manteau',pts,thread,.0009,cloth)
        for s in [0,1]:
            wire('Galon étroit du pan', [garment(curtain_angle(s,j/nt,True),j/nt,True) for j in range(nt+1)],thread,.0015,cloth)
    if not mantle:
        # Close the underside of the cropped display bust.
        vv=[garment(curtain_angle(i/na,1,False),1,False) for i in range(na)]
        mesh('Coupe inférieure de présentation',vv,[tuple(reversed(range(na)))],linen,cloth)
# Shallow irregular rosette, reconstructed from the photographed lobes. Pixel
# coordinates refer to the A1 A6 detail crop 1390,2040 to 1660,2280 at 2x.
p=garment(pin_a,.024,True)
n=Vector((-.83,-.46,.31)).normalized()
u=Vector((0,-1,0));u=(u-n*u.dot(n)).normalized();v=n.cross(u).normalized()
p+=n*.0027
def rosepoint(x,y,h):
    return p+u*(float(x-250)*.000116)+v*(float(222-y)*.000116)+n*h
outline=[(81,184),(93,151),(119,131),(145,123),(156,91),(179,61),(203,48),(234,49),(257,59),(275,78),(298,88),(326,82),(354,91),(378,107),(394,133),(407,167),(415,201),(407,224),(389,249),(366,263),(375,281),(373,304),(358,327),(337,346),(307,353),(284,355),(266,374),(244,391),(216,398),(191,392),(171,377),(157,354),(158,333),(166,313),(147,311),(125,298),(106,280),(94,255),(85,225)]
def chaikin(points,it=3):
    arr=np.array(points,dtype=float)
    for j in range(it):
        nex=np.roll(arr,-1,axis=0);arr=np.stack((arr*.75+nex*.25,arr*.25+nex*.75),axis=1).reshape((-1,2))
    return arr
border=chaikin(outline,2);N=len(border);vv=[];ff=[]
profiles=[(.95,-.0008),(1,0),(.997,.00055)]+[(r,.0008) for r in np.linspace(.987,.004,65)]
def chased(x,y):
    h=0.
    for cx,cy,rx,ry,peak in [(315,176,69,81,.0051),(207,102,46,45,.00165),(139,224,49,68,.00205),(212,342,45,50,.0019),(318,298,45,39,.00125)]:
        dist=((x-cx)/rx)**2+((y-cy)/ry)**2
        if cx!=315:peak*=.68
        groove=(.00048 if cx==315 else .00015)*(.72+.28*sin((x+.48*y)*.023))
        h+=peak*exp(-1.17*dist)-groove*exp(-((sqrt(dist)-.92)/.14)**2)
    return h
for jj,(factor,height) in enumerate(profiles):
    for x,y in border:
        xx=247+(x-247)*factor;yy=220+(y-220)*factor
        vv.append(rosepoint(xx,yy,height+(chased(xx,yy)*min(1.,(1-factor)*10) if jj>2 else 0)))
for j in range(len(profiles)-1):
    for k in range(N):
        q=(k+1)%N;ff.append((j*N+k,(j+1)*N+k,(j+1)*N+q,j*N+q))
ff.extend((tuple(range(N)),tuple(reversed(range(len(vv)-N,len(vv))))))
back=mesh('Fibule • contour polylobé relevé sur la cire',vv,ff,gold,jewel,[(.5+(co-p).dot(u)*20,.5+(co-p).dot(v)*20) for co in vv])
wire('Ardillon • restitution du revers',[p-u*.012-n*.001,p-u*.006-n*.003,p+u*.013-n*.0014],darkgold,.00065,jewel)
for k in [-1,1]:
    wire('Charnière ou crochet du revers',[p+u*k*.011+v*cos(i*pi/14)*.0018-n*(.001+sin(i*pi/14)*.002) for i in range(15)],gold,.00065,jewel)

cam=bpy.context.scene.camera;move(cam,studio)
def lighting(name,loc,power,size,color):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color
    ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,-.02,.18))-ob.location).to_track_quat('-Z','Y').to_euler()
lighting('Lumière principale',(-.34,-.49,.52),7.8,.32,(1,.88,.78))
lighting('Réflexion froide',(.41,-.33,.27),3.5,.34,(.78,.87,1))
lighting('Contour',(.02,.32,.43),10,.23,(1,.82,.67))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=18;scene.cycles.use_denoising=True
scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.26,.30,.34,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.34
scene.render.film_transparent=True
cam.data.lens=72;cam.data.type='ORTHO'
def camera(x,y,z,target,scale):
    cam.location=(x,y,z);cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
camera(-.64,-.37,.238,(0,-.005,.127),.49)
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,-.015,.139);sp.region_3d.view_distance=.76
            sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
scan['Crédit']='Lee Perry-Smith, Infinite-Realities. Scan CC BY 3.0, conversions McGuire, Cardenas, Takahashi. Sculpture manuelle Blender.'
scene.render.resolution_x=scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.render.filepath='//Vues/Trois_quarts.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'Arnulf_896_etude.blend'),compress=True)
print('SCÈNE ENREGISTRÉE')
