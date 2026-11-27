from pathlib import Path
import bpy, json
O=Path(bpy.data.filepath).parent
part=O/'Objets';part.mkdir(exist_ok=True)
scene=bpy.context.scene
d=bpy.data
head=next(o for o in next(c for c in d.collections if c.name.startswith('01')).objects if o.data.shape_keys)
def elements(n):
    return list(next(c for c in d.collections if c.name.startswith(n)).objects)
def select(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
def glb(path,objs):
    select(objs)
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,export_extras=True,export_animations=False,export_yup=True)
    print('EXPORT',path.name,path.stat().st_size,flush=True)
for obj in [*elements('02'),*elements('03'),*elements('04'),*elements('05')]:
    if obj.type=='CURVE' or (obj.type=='MESH' and obj.data.shape_keys):
        select([obj]);bpy.ops.object.convert(target='MESH')
skin=head.data.materials[0]
skin.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.075
def remap_images(mat):
    if not mat.use_nodes:return
    for node in mat.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            name={'skin.jpg':'Peau_couleur_4096.jpg','bump.png':'Peau_relief_source.png'}.get(node.image.name,node.image.name)
            if (O/'Textures'/name).exists():node.image.filepath=str(O/'Textures'/name)
for mat in bpy.data.materials:remap_images(mat)
# Bake the evaluated head into an exchange copy only. The native scene keeps all shape keys.
head.modifiers[0].levels=1
select([head])
bpy.ops.object.convert(target='MESH')
hair=elements('02')
eyes=[o for o in elements('01') if o!=head]
hair_lod=[o for o in hair if not o.name.startswith('Mèches') or o.name.endswith(('01','04','07','10'))]
for group,objs in [('Tete_nue',[head,*eyes]),('Tete_chevelee',[head,*eyes,*hair_lod]),('Diademe',elements('03')),('Fibule',elements('05')),('Vetement',elements('04'))]:
    glb(part/(group+'.glb'),objs)
allparts=[head,*eyes,*hair_lod,*elements('03'),*elements('04'),*elements('05')]
glb(O/'Arnulf_896_interactif.glb',allparts)
select(allparts)
bpy.ops.wm.obj_export(filepath=str(O/'Arnulf_896.obj'),export_selected_objects=True,export_materials=True,apply_modifiers=True,path_mode='RELATIVE')
print('OBJ', (O/'Arnulf_896.obj').stat().st_size,flush=True)
import re
mtl=O/'Arnulf_896.mtl'
source=mtl.read_text(encoding='utf8')
mtl.write_text(re.sub(r'(?:\.\./)+([^\s/]+\.(?:png|jpg))',r'Textures/\1',source),encoding='utf8')
