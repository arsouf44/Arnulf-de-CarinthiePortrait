"""Pose only the eyelids of the existing Lee Perry-Smith sculpt; its sockets
and upper and lower lid rims are already distinct surfaces of one scanned head.
Weights follow mesh connectivity to avoid picking the opposing closed rim."""
from heapq import heappush,heappop
E=scan.data
P=np.array([v.co[:] for v in E.vertices])
adj=[[] for _ in E.vertices]
for edge in E.edges:
    i,j=edge.vertices
    vec=P[i]-P[j]
    length=float(np.linalg.norm(vec*np.array([.32,.68,1.])))
    adj[i].append((j,length));adj[j].append((i,length))
def falloff(seeds):
    dist=np.full(len(P),1.)
    queue=[]
    for k in seeds:dist[k]=0.;heappush(queue,(0.,k))
    while queue:
        d,k=heappop(queue)
        if d>dist[k] or d>.023:continue
        for j,cost in adj[k]:
            val=d+cost
            if val<dist[j]:dist[j]=val;heappush(queue,(val,j))
    return dist
posed=scan.shape_key_add(name='Ouverture des paupières du scan')
for side,up,down,xc in [(1,[826,2461],[853,2377],.0264),(-1,[1827,5830],[1851,5785],-.0265)]:
    du=falloff(up);dl=falloff(down)
    # Smooth sculpt weights on the anatomically separate lid margins.
    u=np.exp(-(du/.0105)**2)*np.clip((dl-du+.0015)/.005,0,1)
    l=np.exp(-(dl/.009)**2)*np.clip((du-dl+.0015)/.005,0,1)
    cross=np.clip(1-((P[:,0]-xc)/.0148)**2,0,1)**.86
    dz=(.0076*u-.00105*l)*cross
    for idx in np.where(abs(dz)>.000002)[0]:
        key=posed.data[int(idx)]
        key.co.z+=float(dz[idx])
        key.co.y+=float(dz[idx])*.075
posed.value=1
posed.slider_min=0;posed.slider_max=1

# Original CC0 MakeHuman high-poly eyes and UVs, posed in the existing sockets.
bpy.ops.wm.obj_import(filepath=str(W/'yeux.obj'),forward_axis='NEGATIVE_Z',up_axis='Y')
eyes=list(bpy.context.selected_objects)
eye_mat=material('Iris brun • convention de visualisation',(.3,.26,.19),.22)
eb=eye_mat.node_tree.nodes.get('Principled BSDF')
eb.inputs['Coat Weight'].default_value=.35
eb.inputs['Coat Roughness'].default_value=.12
eye_tex=image_node(eye_mat,'Iris_MakeHuman.png','sRGB')
eye_mat.node_tree.links.new(eye_tex.outputs['Color'],eb.inputs['Base Color'])
eye_mat.node_tree.links.new(eye_tex.outputs['Alpha'],eb.inputs['Alpha'])
for eye in eyes:
    world=eye.matrix_world.copy()
    # OBJ coordinates are right/up/forward. Blender converts to X/Z/-Y.
    for vertex in eye.data.vertices:
        x,y,z=world@vertex.co
        side=1 if x>0 else -1
        vertex.co=(side*.0265+(x-side*.29145)*.094,-.1019+(y+1.4628)*.094,.2409+(z-15.7506)*.094)
    from mathutils import Matrix
    eye.matrix_world=Matrix.Identity(4)
    eye.name='Yeux ouverts • globes et iris MakeHuman'
    eye.data.materials.clear();eye.data.materials.append(eye_mat)
    for f in eye.data.polygons:f.use_smooth=True
    move(eye,headcol)
