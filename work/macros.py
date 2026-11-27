from pathlib import Path
import bpy
from mathutils import Vector
O=Path(bpy.data.filepath).parent
s=bpy.context.scene;camera=s.camera
sceneobjects=s.objects
gem=next(o for o in sceneobjects if o.name=='Cabochon • flanc visible')
pts=[gem.matrix_world@v.co for v in gem.data.vertices]
center=sum(pts,Vector())/len(pts)
views=[('Sertissure',center,Vector((-.64,-.77,.13)),.041)]
m=next(o for o in sceneobjects if o.name.startswith('Manteau ouvert'))
deps=bpy.context.evaluated_depsgraph_get()
ev=m.evaluated_get(deps)
v=ev.data.vertices[54*257+39]
pos=ev.matrix_world@v.co;normal=(ev.matrix_world.to_3x3()@v.normal).normalized()
if normal.dot(Vector((pos.x,pos.y,0)))<0:normal=-normal
views.append(('Tissage',pos,normal,.052))
for name,c,view,width in views:
    camera.location=c+view.normalized()*.31
    camera.rotation_euler=(c-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=width;s.cycles.samples=40
    s.render.resolution_x=s.render.resolution_y=1400
    s.render.filepath=str(O/'Vues'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
