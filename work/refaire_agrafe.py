"""Remplacer le recto dans la scène existante. Unités de la scène : mètres."""
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector

O = Path(bpy.data.filepath).parent
W = O.parent/'work'
ob = next(o for o in bpy.context.scene.objects if o.name.startswith('Fibule'))
old = ob.data
h = np.load(W/'galbe_agrafe.npy')
border = np.load(W/'bord_agrafe.npy')
cc = np.array([265.,215.])
# Lecture demandée : un support légèrement festonné autour d'un seul cabochon.
mins,maxs=border.min(0),border.max(0)
cc=(mins+maxs)/2;axes=(maxs-mins)/2
delta=(border-cc)/axes
oval_outline=cc+delta/np.linalg.norm(delta,axis=1)[:,None]*axes
border=.48*border+.52*oval_outline
ratio = complex(176,4)/complex(107,8)
offset = complex(310,293)-ratio*complex(292,167)

def world(q,depth):
    seal = complex(80+q[0]/4,435+q[1]/4)
    pixel = (seal-offset)/ratio
    y = -.013-(pixel.real-270)*.49/540
    z = .127-(pixel.imag-270)*.49/540
    # The supporting plane is fitted to the earlier clasp back on the garment.
    x = -.55421692*y+.37349393*z-.09131476
    return (x-depth/1000,y,z)

verts=[]; faces=[]; uv=[]
sections=[(.986,-.26),(1.,.03),(.999,.17)]
sections += [(r,None) for r in np.linspace(.992,.009,101)]
for r,z in sections:
    for q in cc+r*(border-cc):
        i,j=np.rint(q).astype(int)
        depth=z if z is not None else .19+.43*h[j,i]*min(1.,(1-r)*32)
        verts.append(world(q,depth));uv.append((q[0]/540,1-q[1]/480))
count=len(border)
for ring in range(len(sections)-1):
    for i in range(count):
        a=ring*count+i;b=ring*count+(i+1)%count
        faces.append((a,b,b+count,a+count))
faces.extend([tuple(reversed(range(count))),tuple(range(len(verts)-count,len(verts)))])
mesh=bpy.data.meshes.new('Agrafe • enveloppe et relief continus')
mesh.from_pydata(verts,[],faces);mesh.update()
tex=mesh.uv_layers.new(name='Or satiné')
for poly in mesh.polygons:
    poly.use_smooth=len(poly.vertices)==4
    for i in poly.loop_indices:tex.data[i].uv=uv[mesh.loops[i].vertex_index]
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
bm.to_mesh(mesh);bm.free()
mat=bpy.data.materials['Or travaillé • analogie viennoise'].copy();mat.name='Métal satiné • hypothèse pour la fibule'
nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.52,.339,.154,1)
rough=bs.inputs['Roughness']
if rough.is_linked:
    src=rough.links[0].from_socket
    node=nt.nodes.new('ShaderNodeMath');node.operation='MULTIPLY_ADD'
    node.inputs[1].default_value=.24;node.inputs[2].default_value=.43
    nt.links.new(src,node.inputs[0]);nt.links.new(node.outputs[0],rough)
rough.default_value=.49
bs.inputs['Metallic'].default_value=.82
nt.nodes.get('Normal Map').inputs['Strength'].default_value=.09
mesh.materials.append(mat);ob.data=mesh
ob['Lecture']='A1 A6 • flanc continu, table dissymétrique, reprise basse. Profondeur et métal hypothétiques.'
ob['Hauteur du modelé en mm, choix de restitution']=round(float(h.max()),2)
bpy.data.meshes.remove(old)
def element(nom,rings,material):
    pts=[];polys=[];N=128
    for factor,dep in rings:
        for a in np.arange(N)*2*np.pi/N:
            xy=cc+np.array([np.cos(a)*118,np.sin(a)*119])*factor*(1+.025*np.sin(3*a+.4))
            pts.append(world(xy,dep))
    for k in range(len(rings)-1):
        for j in range(N):
            a=k*N+j;b=k*N+(j+1)%N;polys.append((a,b,b+N,a+N))
    polys.extend((tuple(reversed(range(N))),tuple(range(len(pts)-N,len(pts)))))
    me=bpy.data.meshes.new(nom);me.from_pydata(pts,[],polys);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(nom,me);ob.users_collection[0].objects.link(o);me.materials.append(material)
    uv=me.uv_layers.new()
    for poly in me.polygons:
        poly.use_smooth=len(poly.vertices)==4
        for li in poly.loop_indices:
            j=me.loops[li].vertex_index;k,idx=divmod(j,N);a=idx*2*np.pi/N
            uv.data[li].uv=(.5+.48*rings[k][0]*np.cos(a),.5+.48*rings[k][0]*np.sin(a))
    return o
for other in list(ob.users_collection[0].objects):
    if other.name.startswith(('Pierre centrale','Bâte fine')):bpy.data.objects.remove(other,do_unlink=True)
# Une bâte fine dont la lèvre déborde à peine de la base du cabochon.
element('Bâte fine • fibule',[(1.035,.61),(1.03,1.07),(1.016,1.68),(.979,1.87),(.962,1.68)],mat)
garnet=next(m for m in bpy.data.materials if m.name.startswith('Cabochon poli • Grenat'))
element('Pierre centrale • fibule, grenat de présentation',[(.96,1.52),(.985,1.78),(.972,2.21),(.88,3.67),(.70,4.83),(.48,5.57),(.22,5.91),(.02,5.98)],garnet)
ob['Lecture']='Support légèrement polylobé et cabochon central bombé selon la lecture demandée. Le grenat et le serti sont hypothétiques.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('AGRAFE',len(verts),len(faces),'une pierre centrale, sommet 5.98 mm',flush=True)
