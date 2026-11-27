"""Relax the tailored mantle in Blender, using a subsampled copy of its mesh.
The deformation is stored as an editable shape key on the original fabric."""
from pathlib import Path
import bpy,numpy as np,math,sys
from mathutils import Vector
W=Path(__file__).resolve().parent;O=W.parent/'outputs'
scene=bpy.context.scene
mantle=next(o for o in scene.objects if o.name.startswith('Manteau ouvert'))
tunic=next(o for o in scene.objects if o.name.startswith('Tunique courte'))
na,nt,step=256,152,4
nn,mm=na//step,nt//step
def proxy(src,label,wrap=False):
    pts=np.array([v.co[:] for v in src.data.vertices]).reshape(nt+1,na+1,3)[::step,::step].copy()
    faces=[]
    for j in range(mm):
        for i in range(nn):
            h=j*(nn+1)+i;faces.append((h,h+nn+1,h+nn+2,h+1))
    me=bpy.data.meshes.new(label);me.from_pydata(pts.reshape(-1,3).tolist(),[],faces);me.update()
    obj=bpy.data.objects.new(label,me);scene.collection.objects.link(obj);return obj,pts
substrate,_=proxy(tunic,'Support temporaire de calcul')
substrate.modifiers.new('Contact de l’étoffe','COLLISION')
substrate.collision.thickness_outer=.0012
sim,before=proxy(mantle,'Étoffe temporaire de calcul')
pin=sim.vertex_groups.new(name='Épaule agrafée et appuis')
for j in range(mm+1):
    t=j/mm
    for i in range(nn+1):
        u=i/nn
        shoulder=math.exp(-(min(u,1-u)/.115)**2)
        w=max(0,1-t/.12)**2
        w=max(w,shoulder*math.exp(-(t/.26)**2))
        if w>0:pin.add([j*(nn+1)+i],min(1,w),'REPLACE')
cloth=sim.modifiers.new('Tombé par gravité','CLOTH')
cfg=cloth.settings;cfg.quality=7;cfg.mass=.000065
cfg.tension_stiffness=18;cfg.compression_stiffness=16;cfg.shear_stiffness=5;cfg.bending_stiffness=.08
cfg.vertex_group_mass=pin.name;cfg.pin_stiffness=1;cfg.time_scale=.44;cfg.air_damping=2
cloth.collision_settings.use_collision=True;cloth.collision_settings.distance_min=.001
cloth.collision_settings.use_self_collision=True;cloth.collision_settings.self_distance_min=.0013
cloth.point_cache.frame_start=1;cloth.point_cache.frame_end=19
for frame in range(1,20):
    scene.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
    result=sim.evaluated_get(dep)
    after=np.array([v.co[:] for v in result.data.vertices]).reshape(mm+1,nn+1,3)
delta=after-before
print('CLOTH mm percentiles',np.percentile(np.linalg.norm(delta,axis=2),[0,50,90,95,99,100])*1000,flush=True)
assert np.isfinite(delta).all() and np.abs(delta).max()>.0002
bpy.data.objects.remove(sim,do_unlink=True);bpy.data.objects.remove(substrate,do_unlink=True)
scene.frame_set(1)
def interp(u,t):
    x=min(nn-1.e-7,max(0.,u*nn));y=min(mm-1.e-7,max(0.,t*mm))
    i,j=int(x),int(y);fx,fy=x-i,y-j
    vec=(1-fy)*((1-fx)*delta[j,i]+fx*delta[j,i+1])+fy*((1-fx)*delta[j+1,i]+fx*delta[j+1,i+1])
    # The cropped lower edge has no weight of cloth beneath it; temper that boundary.
    return np.clip(vec,-.022,.022)*.71
mantle.shape_key_add(name='Coupe et plis du sceau')
key=mantle.shape_key_add(name='Relâchement du drapé simulé')
for j in range(nt+1):
    for i in range(na+1):
        k=j*(na+1)+i;key.data[k].co+=Vector(interp(i/na,j/nt))
key.value=1.
for obj in scene.objects:
    if obj.type!='CURVE':continue
    if obj.name.startswith(('Lisière du pan','Galon étroit du pan')):
        s=1. if obj.name.endswith('.001') else 0.
        for sp in obj.data.splines:
            for j,point in enumerate(sp.points):
                v=point.co.xyz+Vector(interp(s,j/(len(sp.points)-1)))
                point.co=(*v,1.)
    if obj.name.startswith('Ourlet du manteau'):
        for sp in obj.data.splines:
            for j,point in enumerate(sp.points):
                v=point.co.xyz+Vector(interp(j/(len(sp.points)-1),.003))
                point.co=(*v,1.)
scene['Drapé']='Simulation de drapé Blender sur une copie à 2 535 sommets, collision avec la tunique et ancrage à l’épaule. Interpolation sur le maillage complet.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str((O/'Arnulf_896_etude.blend') if 'final' in sys.argv else W/'Essai_tombe.blend'),compress=True)
