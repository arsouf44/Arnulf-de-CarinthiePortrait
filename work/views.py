import bpy, sys,math
from pathlib import Path
from mathutils import Vector
O=Path(bpy.data.filepath).parent
W=O.parent/'work'
scene=bpy.context.scene;cam=scene.camera
preview='preview' in sys.argv
views={
'Trois_quarts':((-.64,-.37,.238),(0,-.015,.139),.47),
'Face':((0,-.75,.198),(0,-.015,.139),.47),
'Profil_droit':((-.72,-.013,.17),(0,-.013,.17),.395),
'Profil_gauche':((.72,-.013,.17),(0,-.013,.17),.395),
'Dos':((.02,.74,.22),(0,-.015,.139),.47),
'Visage':((-.28,-.70,.252),(0,-.04,.231),.258),
'Chevelure':((-.48,.58,.32),(0,-.004,.262),.236),
'Diademe':((-.25,-.63,.38),(0,-.032,.28),.186),
'Fibule':((-.40,-.37,.44),None,.063)}
brooch=bpy.data.objects.get('Fibule • contour polylobé relevé sur la cire')
v=[brooch.matrix_world @ ve.co for ve in brooch.data.vertices];center=sum(v,Vector())/len(v)
poly=brooch.data.polygons[-1]
facing=Vector((-.92,.19,.30)).normalized()
views['Fibule']=(center+facing*.48+Vector((-.028,0,.025)),center,.073)
views['Drape']=((-.72,-.060,.126),(0,-.03,.076),.218)
for title in ('Face','Dos','Trois_quarts'):
    views[title]=(views[title][0],(0,-.005,.127),.49)
for title in ('Profil_droit','Profil_gauche'):
    pos=views[title][0];views[title]=((pos[0],pos[1],.127),(0,-.013,.127),.49)
views['Drape']=((-.72,-.20,.13),(0,-.005,.046),.258)
views['Fibule']=(center+Vector((-.50,0,0)),center,.075)
if preview:views={'Controle':views['Trois_quarts']}
if 'bijoux' in sys.argv:
    stone=bpy.data.objects['Cabochon • flanc visible']
    po=sum((stone.matrix_world@i.co for i in stone.data.vertices),Vector())/len(stone.data.vertices)
    views={'Tempe':(po+Vector((-.65,-.12,.023)),po+Vector((0,.035,.011)),.205),
           'Sertissure':(po+Vector((-.22,-.23,.075)),po,.037)}
if 'rapide' in sys.argv:views={'Essai_tempe':next(iter(views.values()))}
if 'portrait' in sys.argv:
    views={k:v for k,v in views.items() if k in ('Trois_quarts','Profil_droit','Profil_gauche','Visage','Face')}
if 'agrafe' in sys.argv:views={'Fibule':views['Fibule']}
for name,(pos,tar,scale) in views.items():
    for coll in bpy.data.collections:
        if coll.name[:2] in ['01','02','03','04']:coll.hide_render=name=='Fibule'
    cam.location=pos;cam.rotation_euler=(Vector(tar)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
    if name=='Fibule':
        studio_lights=[o for o in scene.objects if o.type=='LIGHT']
        for o in scene.objects:
            if o.type=='LIGHT':o.hide_render=True
        for title,offset,power,w,h in [('Reflet gauche',(-.11,.16,.12),1.55,.019,.14),('Contour droit',(-.07,-.14,.035),1.05,.012,.10)]:
            lamp=bpy.data.lights.new(title,'AREA');lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.energy=power
            obj=bpy.data.objects.new(title,lamp);scene.collection.objects.link(obj);obj.location=center+Vector(offset)
            obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
    small=preview or 'rapide' in sys.argv
    scene.cycles.samples=4 if small else (20 if name in ('Fibule','Sertissure','Tempe') else 16)
    scene.render.resolution_x=scene.render.resolution_y=480 if small else (1400 if name=='Sertissure' else 1080)
    scene.render.filepath=str((W if small else O/'Vues')/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    if name=='Fibule':
        for o in list(scene.objects):
            if o.type=='LIGHT' and o not in studio_lights:bpy.data.objects.remove(o,do_unlink=True)
        for o in studio_lights:o.hide_render=False
