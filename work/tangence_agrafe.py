from pathlib import Path
import json,numpy as np,bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parent;pin=next(c for c in bpy.data.collections if c.name.startswith('05'))
for o in pin.objects:o.location.x=0
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
robe=next(o for o in bpy.data.objects if o.name.startswith('Manteau ouvert'))
ev=robe.evaluated_get(dg);me=ev.data
tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[list(p.vertices) for p in me.polygons])
body=next(o for o in pin.objects if o.name.startswith('Fibule'))
q=[];errors=[]
for v in list(body.data.vertices)[::6]:
    p=v.co;hit=tree.ray_cast(Vector((-.30,p.y,p.z)),Vector((1,0,0)),.5)[0]
    if hit:
        gap=p.x-hit.x
        if gap>-.026:q.append([p.y-.06,p.z-.11,1]);errors.append(gap)
q=np.asarray(q);errors=np.asarray(errors)
coef=np.linalg.lstsq(q,errors,rcond=None)[0]
coef[:2]=np.clip(coef[:2],-1.2,1.2)
coef[2]=max(errors-q[:,:2]@coef[:2])+.0003
print('Tangence',coef,'résidus',np.percentile(errors-q@coef,[0,50,100]),flush=True)
# Preserve the photographed YZ outline. Tilt the pin back and bezel together
# to follow the slanted upper flap. Bake the affine change into existing meshes.
a,b,c=coef
mat=Matrix(((1,-a,-b,.060*a+.110*b-c),(0,1,0,0),(0,0,1,0),(0,0,0,1)))
for obj in pin.objects:
    obj.data.transform(mat)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
(W/'ecart_agrafe.json').write_text(json.dumps({'pente_y':float(a),'pente_z':float(b),'translation_centre_mm':float(-1000*c),'correction':'assise inclinée sur la lisière échantillonnée du manteau'}),encoding='utf8')
