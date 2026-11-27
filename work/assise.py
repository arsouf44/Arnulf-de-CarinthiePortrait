from pathlib import Path
import numpy as np,bpy,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(__file__).resolve().parent
dg=bpy.context.evaluated_depsgraph_get()
cloth=next(c for c in bpy.data.collections if c.name.startswith('04'))
pin=next(c for c in bpy.data.collections if c.name.startswith('05'))
vs=[];fs=[]
for obj in cloth.objects:
    if obj.type!='MESH':continue
    ev=obj.evaluated_get(dg);m=ev.data;start=len(vs)
    vs.extend(ev.matrix_world@v.co for v in m.vertices);fs.extend([start+i for i in p.vertices] for p in m.polygons)
tree=BVHTree.FromPolygons(vs,fs);errors=[]
for obj in pin.objects:
    if not obj.name.startswith(('Fibule','Pierre centrale','Bâte')):continue
    gaps=[]
    for v in list(obj.data.vertices)[::6]:
        p=obj.matrix_world@v.co
        hit=tree.ray_cast(Vector((-.30,p.y,p.z)),Vector((1,0,0)),.50)[0]
        if hit is not None:gaps.append(p.x-hit.x)
    errors.extend(gaps)
    print(obj.name,'mm percentiles',np.percentile(gaps,[0,50,90,100])*1000,flush=True)
shift=max(0.,max(errors)+.00018)
if shift>.025:raise RuntimeError('Vérifier la pente de la lisière avant déplacement')
if shift>.0003:
    for o in pin.objects:o.location.x-=shift
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
(W/'ecart_agrafe.json').write_text(json.dumps({'translation_x_metres':-shift,'controle':'projection latérale contre le manteau évalué, maximum échantillonné'}),encoding='utf8')
