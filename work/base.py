from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

root=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Head.fbx'))
head=next(o for o in bpy.context.scene.objects if o.type=='MESH')
head.name='Étude morphologique • scan sous licence CC BY'
bpy.context.view_layer.objects.active=head
head.select_set(True)
head.scale*=40
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
pts=np.array([v.co[:] for v in head.data.vertices])
np.save(root/'headsrc.npy',pts)
print('RANGE',pts.min(0),pts.max(0))
for z in (.12,.16,.18,.20,.22,.24,.26,.28,.30,.32):
    sec=pts[abs(pts[:,2]-z)<.004]
    if len(sec):print(z,sec.min(0),sec.max(0))
for p in head.data.polygons:p.use_smooth=True
m=bpy.data.materials.new('Peau • photographie originale du donneur')
m.use_nodes=True
head.data.materials.clear()
head.data.materials.append(m)
bs=m.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.46
bs.inputs['Subsurface Weight'].default_value=.075
bs.inputs['Subsurface Scale'].default_value=.0018
def tex(file,color):
    t=m.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(str(root/file))
    t.image.colorspace_settings.name=color
    t.image.pack()
    return t
diff=tex('skin.jpg','sRGB')
bump=tex('bump.png','Non-Color')
bn=m.node_tree.nodes.new('ShaderNodeBump')
bn.inputs['Strength'].default_value=.22
bn.inputs['Distance'].default_value=.00035
m.node_tree.links.new(diff.outputs['Color'],bs.inputs['Base Color'])
m.node_tree.links.new(bump.outputs['Color'],bn.inputs['Height'])
m.node_tree.links.new(bn.outputs[0],bs.inputs['Normal'])
for node,loc in ((diff,(-600,240)),(bump,(-600,-120)),(bn,(-300,-100))):node.location=loc
c=bpy.context.scene
c.unit_settings.system='METRIC'
c.world=bpy.data.worlds.new('Fond')
c.world.color=(.13,.13,.13)
camd=bpy.data.cameras.new('Objectif orthographique')
cam=bpy.data.objects.new('Profil',camd)
c.collection.objects.link(cam)
c.camera=cam
target=Vector((0,0,.212))
cam.location=(-.65,0,.212)
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
camd.type='ORTHO';camd.ortho_scale=.33
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active
            sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            sp.region_3d.view_distance=.52
            sp.region_3d.view_location=target
            sp.region_3d.view_perspective='ORTHO'
            sp.overlay.show_overlays=False
            sp.clip_start=.0005
c.render.engine='BLENDER_WORKBENCH'
c.display.shading.light='STUDIO'
c.display.shading.color_type='MATERIAL'
c.render.resolution_x=c.render.resolution_y=650
c.render.resolution_percentage=100
c.render.filepath=str(root/'headside.png')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Sculpture.blend'))
bpy.ops.render.render(write_still=True)
