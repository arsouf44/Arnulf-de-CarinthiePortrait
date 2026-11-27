from pathlib import Path
import bpy
O=Path(bpy.data.filepath).parent
head=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.shape_keys and 'Ouverture des paupières du scan' in o.data.shape_keys.key_blocks)
head.data.shape_keys.key_blocks[1].value=1.
if 'Menton • inflexion impériale SI 5' in head.data.shape_keys.key_blocks:
    head.data.shape_keys.key_blocks['Menton • inflexion impériale SI 5'].value=0.
head.modifiers[0].levels=1
bpy.ops.object.select_all(action='DESELECT');head.select_set(True)
bpy.context.view_layer.objects.active=head;bpy.ops.object.convert(target='MESH')
eyes=[o for o in bpy.data.objects if o.name.startswith('Yeux ouverts')]
for o in eyes:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(O/'Objets'/'Tete_variante_profil.glb'),export_format='GLB',use_selection=True,export_animations=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(O/'Arnulf_896_interactif.glb'))
for img in bpy.data.images:
    if img.type!='IMAGE':continue
    w,h=img.size
    if max(w,h)>1024:
        ratio=1024/max(w,h);img.scale(round(w*ratio),round(h*ratio));img.pack()
for obj in list(bpy.context.scene.objects):
    if obj.type!='MESH':continue
    triangles=len(obj.data.polygons)
    if triangles<1500:continue
    if obj.name.startswith('Mèches'):ratio=.23
    elif 'Manteau ouvert' in obj.name or 'Tunique courte' in obj.name:ratio=.11
    elif 'Tête' in obj.name:ratio=.65
    else:ratio=.45
    mod=obj.modifiers.new('Réduction dédiée au rendu interactif','DECIMATE');mod.ratio=ratio
    bpy.context.view_layer.objects.active=obj;bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.ops.export_scene.gltf(filepath=str(O/'Arnulf_896_leger.glb'),export_format='GLB',export_animations=False,export_apply=True)
