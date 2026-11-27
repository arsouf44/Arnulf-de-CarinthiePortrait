"""Édition proportionnelle du scan existant dans Blender. Pas de remeshing."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
O=Path(bpy.data.filepath).parent;W=O.parent/'work'
head=next(o for o in bpy.context.scene.objects if o.name.startswith('Tête'))
name='Menton • inflexion impériale SI 5'
keys=head.data.shape_keys.key_blocks
if name not in keys:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=head;head.select_set(True)
    key=head.shape_key_add(name=name,from_mix=False)
    head.active_shape_key_index=list(keys).index(key)
    # Centre sur la pointe du menton du donneur, dans le profil orthographique.
    at=min(head.data.vertices,key=lambda v:(v.co-Vector((0,-.1155,.1606))).length)
    anchor=at.index;key.value=1.;head.show_only_shape_key=True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bm=bmesh.from_edit_mesh(head.data);bm.verts.ensure_lookup_table()
    bm.verts[anchor].select_set(True);bm.select_history.add(bm.verts[anchor])
    bmesh.update_edit_mesh(head.data)
    bpy.ops.transform.translate(value=(0,.0114,.0050),orient_type='GLOBAL',use_proportional_edit=True,proportional_edit_falloff='SMOOTH',proportional_size=.041)
    bpy.ops.object.mode_set(mode='OBJECT')
    key.value=1.;head.show_only_shape_key=False
    movements=[(key.data[v.index].co-keys[0].data[v.index].co).length for v in head.data.vertices]
    print('Ancre',anchor,'sommets',sum(d>.00001 for d in movements),'amplitude',max(movements),flush=True)
    assert 10<sum(d>.00001 for d in movements)<len(movements)*.3
    result={'Sommets déplacés de plus de 0,01 mm':sum(d>.00001 for d in movements),'Déplacement maximal en millimètres':max(movements)*1000,'Outil':'Blender, édition proportionnelle lissée sur le scan conservé, clé réversible'}
    (W/'retouche_profil.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(result,flush=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
