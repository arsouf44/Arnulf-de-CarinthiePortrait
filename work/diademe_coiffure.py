from pathlib import Path
from math import *
import ast,random,json
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

W=Path(__file__).resolve().parent;O=W.parent/'outputs';T=O/'Textures'
source=ast.parse((W/'bust.py').read_text(encoding='utf8'))
helpers={'mesh','path_object','spline','wire','material','image_node','surface','radial','scalp','hairline'}
exec(compile(ast.Module(body=[f for f in source.body if isinstance(f,ast.FunctionDef) and f.name in helpers],type_ignores=[]),'bust-helpers','exec'))
groups=bpy.data.collections
crown=next(c for c in groups if c.name.startswith('03'))
hair=next(c for c in groups if c.name.startswith('02'))
head=next(o for o in bpy.context.scene.objects if o.name.startswith('Tête'))
tree=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[list(p.vertices) for p in head.data.polygons])
for o in list(crown.objects):
    if not o.name.startswith('Lien arrière'):bpy.data.objects.remove(o,do_unlink=True)
for o in list(hair.objects):
    if not o.name.startswith('Sous-couche'):bpy.data.objects.remove(o,do_unlink=True)
gold=bpy.data.materials['Or travaillé • analogie viennoise']
gold.node_tree.nodes.get('Normal Map').inputs['Strength'].default_value=.14
bright=bpy.data.materials['Filets polis']
def band(a,t):
    z=.265+.030*cos(a)+.030*t
    for _ in range(3):
        sec,d=radial(a,z);z=.2625-.453*(sec.y+.003)+(.030-.0015*cos(a))*t
    sec,d=radial(a,z)
    return sec+d*(.0058+.0043*max(0.,cos(a))**2)
def frame(a,t=0):
    p=band(a,t);u=(band(a+.009,t)-band(a-.009,t)).normalized()
    vv=(band(a,t+.03)-band(a,t-.03)).normalized()
    n=u.cross(vv).normalized();return p,u,n.cross(u).normalized(),n
N=256
profile=[(-.467,-.0016),(-.497,-.00136),(-.507,-.00078),(-.512,.00055),(-.50,.00128),(-.480,.00165),(-.442,.00185),(-.39,.00154),(-.33,.00160),(0,.00186),(.34,.00160),(.4,.00154),(.445,.00182),(.488,.00158),(.505,.0011),(.51,.0003),(.504,-.00090),(.49,-.0014),(.465,-.0016)]
v=[];faces=[];uv=[]
for t,r in profile:
    for j in range(N):
        a=j*2*pi/N;v.append(band(a,t)+Vector((sin(a),-cos(a),0))*r);uv.append((j/N*8,t+.52))
for i in range(len(profile)):
    for j in range(N):
        k=(i+1)%len(profile);l=(j+1)%N
        faces.append((i*N+j,i*N+l,k*N+l,k*N+j))
bandmesh=mesh('Bandeau • jonc épais à lisières rabattues',v,faces,gold,crown,uv)
for side in [-1,1]:
    # Relief à faible saillie qui se rétrécit en arrière du cabochon.
    vv=[];ff=[];uv=[]
    for j in range(61):
        t=j/60;a=side*(.49+.83*t);p,u,v,n=frame(a)
        for k in range(13):
            e=k/6-1;w=(1-t)**.66
            foot=band(a,.045+.09*t+e*(.16*w+.004))
            vv.append(foot+n*(.00155+.0032*w*(1-e*e)))
            uv.append((t,(e+1)/2))
            if k and j:
                i=j*13+k;ff.append((i-14,i-1,i,i-13))
    mesh('Relief en amande • '+str(side),vv,ff,gold,crown,uv)

def tube(name,pts,r,mat,col,cyclic=False):
    return wire(name,pts,mat,r,col,cyclic)
def gemmaterial(title,ior):
    m=material('Cabochon poli • '+title,(.12,.06,.04),.16);bs=m.node_tree.nodes.get('Principled BSDF')
    for n,slot,sp in [('_cabochon.jpg','Base Color','sRGB'),('_poli.jpg','Roughness','Non-Color')]:
        node=image_node(m,title+n,sp);m.node_tree.links.new(node.outputs[0],bs.inputs[slot])
    bs.inputs['IOR'].default_value=ior;bs.inputs['Transmission Weight'].default_value=.37
    bs.inputs['Coat Weight'].default_value=.41;bs.inputs['Coat Roughness'].default_value=.12
    return m
gems={k:gemmaterial(k,ior) for k,ior in [('Saphir',1.76),('Grenat',1.76),('Emeraude',1.58)]}
rng=random.Random(89611)
def mount(label,angle,t,rx,ry,gem,hand):
    p,u,v,n=frame(angle,t);p+=n*.00178
    fac=rx/.0078
    def pos(a,k,z):
        # La pointe du saphir temporal regarde vers l'arrière, en suivant la nervure.
        w=1+(.088 if gem=='Saphir' else .041)*cos(3*a+.65*hand)+.036*sin(2*a-.45)
        return p+u*(cos(a)*rx*k*w)+v*(sin(a)*ry*k*w)+n*z*fac
    loops=128
    for idx,(k,z,amp) in enumerate([(1.07,.00042,.00027),(1.055,.00175,.00023),(.985,.00355,.00027)]):
        obj=path_object('Jonc perlé '+str(idx+1)+' • '+label,bright,amp*fac,crown)
        pts=[];radii=[]
        for j in range(loops*5):
            a=j*2*pi/(loops*5);pts.append(pos(a,k,z));radii.append(1+.19*cos((72 if idx!=1 else 64)*a))
        spline(obj,pts,True,radii)
    cage=path_object('Entretoises et collets • '+label,gold,.00037*fac,crown)
    claws=path_object('Griffes trifides • '+label,bright,.00045*fac,crown)
    for j in range(12):
        a=(j+.35)*2*pi/12;spline(cage,[pos(a,1.07,.00050),pos(a,1.047,.0020),pos(a,.985,.00355)])
        for zz in (.00075,.00296):
            foot=pos(a,1.03,zz)
            ax=(pos(a+.01,1,zz)-pos(a-.01,1,zz)).normalized()
            out=ax.cross(n).normalized()
            spline(cage,[foot+(ax*cos(k*pi/12)+out*sin(k*pi/12))*.00044*fac for k in range(24)],True,[.55]*24)
        if j%3:continue
        spline(claws,[pos(a,k,z) for k,z in [(1.07,.0014),(1.06,.0029),(1.005,.0045),(.942,.0053)]],radii=[.73,1,1.03,.88])
        for finger in (-1,0,1):
            spline(claws,[pos(a+finger*da,k,z) for da,k,z in [(0,.946,.00522),(.039,.927,.00551),(.082,.875,.00577),(.111,.809 if finger==0 else .846,.00598)]],radii=[.94,.8,.78,.52])
    # Couronne du cabochon irrégulière, de faible courbure au sommet.
    vv=[];ff=[];uv=[];m=100
    for k,z in [(.86,.00275),(.97,.0031),(.995,.00385),(.97,.00452),(.916,.00541),(.79,.00605),(.60,.00666),(.39,.00712),(.18,.00732),(.026,.00736)]:
        for j in range(m):
            a=j*2*pi/m;vv.append(pos(a,k,z+.00020*k*sin(2*a+.35)));uv.append((.5+.47*k*cos(a),.5+.47*k*sin(a)))
    for k in range(9):
        for j in range(m):
            l=(j+1)%m;ff.append((k*m+j,k*m+l,(k+1)*m+l,(k+1)*m+j))
    ff.extend([tuple(reversed(range(m))),tuple(range(9*m,10*m))])
    obj=mesh('Cabochon • '+label,vv,ff,gems[gem],crown,uv)
    return {'position':label,'pierre_hypothétique':gem,'axes réels du maillage dans le plan en mm':[round((max(pt.dot(ax) for pt in vv)-min(pt.dot(ax) for pt in vv))*1000,2) for ax in (u,v)],'saillie du sommet au-dessus du support en mm':round(max((pt-p).dot(n) for pt in vv)*1000,2)}
mesures=[]
for a,label in [(-.49,'flanc visible'),(.49,'flanc restitué par symétrie')]:
    mesures.append(mount(label,a,.026,.0078,.00585,'Saphir',1 if a<0 else -1))
mesures.append(mount('front inférieur',0,-.225,.005,.00425,'Grenat',-1))
mesures.append(mount('front supérieur',0,.236,.00550,.00435,'Emeraude',1))
outer=[band(j*2*pi/N,0)+Vector((sin(j*2*pi/N),-cos(j*2*pi/N),0))*.00186 for j in range(N)]
dim=[round((max(p[i] for p in outer)-min(p[i] for p in outer))*1000,1) for i in (0,1)]

# Coiffure. Une mèche possède un ruban fermé de sous-poil et des brins de diamètres variés.
center=Vector((0,-.021,.254))
def hairvolume(d):
    return max(0.,d.z)**1.7*(.0105+.0025*d.y)
cap_obj=next(o for o in hair.objects if o.name.startswith('Sous-couche'))
originalcap=W/'sous_couche_base.npy'
if not originalcap.exists():np.save(originalcap,np.asarray([list(v.co) for v in cap_obj.data.vertices]))
for vertex,xyz in zip(cap_obj.data.vertices,np.load(originalcap)):
    pt=Vector(xyz);d=(pt-center).normalized()
    vertex.co=pt+d*hairvolume(d)
hairmat=material('Mèches • filaments et ombres dans la masse',(.06,.032,.023),.69)
bs=hairmat.node_tree.nodes.get('Principled BSDF');bs.inputs['Anisotropic'].default_value=.27
bs.inputs['Specular IOR Level'].default_value=.14
hairmat.node_tree.links.new(image_node(hairmat,'Meches_filaments.jpg','sRGB').outputs[0],bs.inputs['Base Color'])
fiber=[bpy.data.materials['Cheveux • '+str(i)] for i in range(4)]
for m in fiber:
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.55
    b.inputs['Anisotropic'].default_value=.38
    b.inputs['Specular IOR Level'].default_value=.28
strands=[path_object('Mèches '+str(i+1).zfill(2),fiber[i%4],(.000074,.000083,.000063,.000091)[i%4],hair) for i in range(12)]
for o in strands:o.data.bevel_resolution=0
vv=[];ff=[];uv=[];qsteps=18;ring=10
for layer,(number,tstart,tend,width) in enumerate([(41,.10,.98,.0052),(62,.45,1.50,.0045),(80,.94,2.10,.0038),(73,1.36,2.54,.0034)]):
    for g in range(number):
        a=2*pi*(g+rng.uniform(-.31,.31))/number+(layer%2)*.065
        limit=hairline(a)
        if layer>=2 and cos(a)>.55:continue
        start=min(tstart+rng.uniform(-.18,.14),limit-.24);end=tend+rng.uniform(-.15,.18)
        if layer==3:end=max(end,limit+.22)
        if cos(a)>.52:end=min(end,limit+.02)
        phase=rng.uniform(-pi,pi);flow=(.39+.16*sin(3*a+.4)+rng.uniform(-.13,.11))*(1 if sin(a+.18)>0 else -1)
        half=width*rng.uniform(.57,1.16)
        guide=[];dirs=[];wide=[]
        for j in range(qsteps):
            q=j/(qsteps-1);aa=a+flow*(q**.85)+.066*sin(2*pi*q+phase)*sin(pi*q)
            theta=start+(end-start)*q;cap=hairline(aa)
            p,d=scalp(aa,min(theta,cap));unit=Vector((sin(aa),-cos(aa),0))
            extra=max(theta-cap,0);rear=min(1.,max(0.,(.60-cos(aa))/.9))
            p.z-=extra*rear*.033;p+=unit*(.0039*rear*sin(extra*5))
            if p.z<.251 and abs(sin(aa))>.61:
                s0=min(1.,(.251-p.z)/.033)
                p.y+=.012*s0;p.z+=.005*s0
            bz=.2625-.453*(p.y+.003)
            squeeze=max(0.,1-abs(p.z-bz)/.021)
            p+=d*(hairvolume(d)+.0028+sin(pi*q)*(.0026+.0010*cos(phase))+.0007*cos(phase+q*4)-.011*squeeze)
            guide.append(p);dirs.append(d);wide.append(half*(.23+.77*sin(pi*(.12+.88*q))**.6)*(1-.91*q**5))
        sides=[]
        for j in range(qsteps):
            tan=(guide[min(qsteps-1,j+1)]-guide[max(0,j-1)]).normalized()
            side=dirs[j].cross(tan).normalized();sides.append(side)
            for k in range(ring):
                angle=2*pi*k/ring
                vv.append(guide[j]+side*(wide[j]*cos(angle))+dirs[j]*(wide[j]*.12*sin(angle)-.00047))
                uv.append((k/ring,j/(qsteps-1)))
                if j:
                    here=len(vv)-1;adj=here+(1 if k<ring-1 else 1-ring)
                    ff.append((here-ring,adj-ring,adj,here))
        for i in range(77):
            lateral=rng.uniform(-1.14,1.14);delta=rng.uniform(-.00017,.00060);seed=rng.uniform(-pi,pi)
            starti=rng.choice([0,0,0,1,2]);endi=qsteps-rng.choice([0,0,0,1,2])
            pts=[];rads=[]
            for j in range(starti,endi):
                q=j/(qsteps-1);w=wide[j]
                off=lateral+.077*sin(q*5+seed)+.031*sin(q*12+phase+seed)
                h=w*.14*sqrt(max(0.,1-min(1,off*off)))+delta+.00025
                pts.append(guide[j]+sides[j]*(w*off)+dirs[j]*h)
                part=(j-starti)/(endi-starti-1)
                rads.append(.68+.30*sin(pi*part) if part<.76 else max(.055,(1-part)*3.9))
            spline(strands[(i+g)%12],pts,radii=rads)
locks=mesh('Boucles groupées • nuque et sommet',vv,ff,hairmat,hair,uv)
# Short underlying hairs close the spaces between the longer locks at the crown.
for m in range(4400):
    a=rng.uniform(-pi,pi);theta=hairline(a)*sqrt(rng.random());flow=(.19+.07*sin(3*a))*(1 if sin(a+.18)>0 else -1)
    length=rng.uniform(.22,.52);pts=[];rads=[]
    for j in range(9):
        q=j/8;aa=a+flow*q;t=min(hairline(aa),theta+q*length);p,d=scalp(aa,t)
        bz=.2625-.453*(p.y+.003)
        squeeze=max(0.,1-abs(p.z-bz)/.023)
        p+=d*(hairvolume(d)+.0020+.002*sin(pi*q)-.006*squeeze)
        pts.append(p);rads.append((.63+.32*sin(pi*q)) if j<8 else .08)
    spline(strands[m%12],pts,radii=rads)
count=sum(len(o.data.splines) for o in strands)
for s in bpy.data.screens:
    for ar in s.areas:
        if ar.type=='VIEW_3D':ar.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
(W/'dimensions_diademe.json').write_text(json.dumps({'encombrement extérieur médian transversal et antéropostérieur, en projection horizontale mm':dim,'largeur verticale de section avant et arrière nominale mm':[28.5,31.5],'épaisseur radiale au milieu du jonc mm':3.46,'sertissures':mesures,'brins individuels':count},ensure_ascii=False,indent=2),encoding='utf8')
print('DIADEME',dim,mesures,count,flush=True)
