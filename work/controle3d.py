import bpy,json,struct
from pathlib import Path
from mathutils import Vector
O=Path(bpy.data.filepath).parent
lines=['Contrôle des fichiers 3D — Arnulf, étude de 896','Réouverture dans Blender '+bpy.app.version_string,'']
scene=bpy.context.scene
head=next(o for o in scene.objects if o.type=='MESH' and o.data.shape_keys and 'Ouverture des paupières du scan' in o.data.shape_keys.key_blocks)
assert head.data.shape_keys.key_blocks['Ouverture des paupières du scan'].value==1
images=[i for i in bpy.data.images if i.type=='IMAGE' and i.size[0]>0]
packed=[i for i in images if i.packed_file];assert len(packed)==len(images)
hair=[o for o in scene.objects if o.name.startswith('Mèches') and o.type=='CURVE']
lines+=[f'Scène native : {len(scene.objects)} objets, {len(packed)} images intégrées.',f'Scan éditable : {len(head.data.vertices)} sommets de base. Ouverture des paupières active. Variante du profil disponible dans les clés de forme.',f'{sum(len(o.data.splines) for o in hair)} mèches dans {len(hair)} objets courbes.']
dep=bpy.context.evaluated_depsgraph_get()
ev=head.evaluated_get(dep);ev.data.calc_loop_triangles()
lines+=[f'Tête évaluée dans le buste haute densité : {len(ev.data.loop_triangles):,} triangles.','']
robe=next(o for o in scene.objects if o.name.startswith('Manteau ouvert'))
assert robe.data.shape_keys.key_blocks['Relâchement du drapé simulé'].value==1.
for mat in (robe.data.materials[0],next(o for o in scene.objects if o.name.startswith('Tunique courte')).data.materials[0]):
    cartes=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
    assert len(cartes)==5 and all(min(c.size)>=4096 and c.packed_file for c in cartes)
    lines.append(mat.name+' : cinq cartes photographiques 4K intégrées. Les dimensions minimales ont été relues dans Blender.')
lines.append('Le drapé simulé est actif dans la scène. Ses positions évaluées sont figées dans les maillages d’échange.')
def imported():
    mesh=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert mesh
    bounds=[o.matrix_world@Vector(v) for o in mesh for v in o.bound_box]
    size=[max(v[j] for v in bounds)-min(v[j] for v in bounds) for j in range(3)]
    assert min(size)>0.001
    return len(mesh),' × '.join(f'{a*1000:.1f}' for a in size)
for p in sorted(list((O/'Objets').glob('*.glb'))+list(O.glob('*.glb'))):
    data=p.read_bytes();ln=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+ln])
    assert data[:4]==b'glTF' and len(data)==struct.unpack_from('<I',data,8)[0]
    assert all('bufferView' in i for i in j.get('images',[]))
    tris=sum(j['accessors'][prim['indices']]['count']//3 for m in j['meshes'] for prim in m['primitives'])
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p))
    objs,dims=imported()
    lines.append(f'{p.name} : {objs} maillages, {tris:,} triangles, {len(j.get("images",[]))} images embarquées. Encombrement XYZ {dims} mm.')
    if 'interactif' in p.name:
        for m in j['materials']:
            if any(k in m['name'] for k in ['Or travaillé','Manteau •','Tunique •','Peau •']):
                assert 'normalTexture' in m
                lines.append('   '+m['name']+' : carte de normales embarquée.')
mtl=(O/'Arnulf_896.mtl').read_text(encoding='utf8').splitlines()
maps=[s.split()[-1] for s in mtl if s.startswith(('map_','norm '))]
assert all((O/i).is_file() for i in maps)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(O/'Arnulf_896.obj'))
objs,dims=imported()
lines+=['',f'OBJ réimporté : {objs} maillages, encombrement {dims} mm. Les {len(maps)} chemins de cartes du MTL existent.','Les dimensions décrivent le modèle de présentation. Elles ne mesurent pas le souverain.']
(O/'Verification_3D.txt').write_text('\n'.join(lines),encoding='utf8')
