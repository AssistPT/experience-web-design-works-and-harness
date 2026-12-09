import bpy, os, json, math, numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
# Sample actual authored surfaces, area-weighted. Both target point sets share IDs.
rng=np.random.default_rng(45031)
def sample(path,n):
    old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=path)
    obs=[o for o in sc.objects if o not in old]
    tris=[]
    for o in obs:
        if o.type!='MESH':continue
        o.data.calc_loop_triangles()
        tris.extend([[tuple(o.matrix_world@o.data.vertices[i].co) for i in t.vertices] for t in o.data.loop_triangles])
    a=np.array(tris,dtype=np.float32);weights=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
    a=a[rng.choice(len(a),n,p=weights/weights.sum())]
    u=np.sqrt(rng.random(n))[:,None];v=rng.random(n)[:,None];p=(1-u)*a[:,0]+u*(1-v)*a[:,1]+u*v*a[:,2]
    for o in obs:bpy.data.objects.remove(o,do_unlink=True)
    p-=np.mean(p,axis=0)
    return p
N=6000;A=sample(os.path.join(root,'..','02-Kernel-Modeling','kernel-low.glb'),N)
# Target uses initial arch GLB, NOT refined; provenance recorded.
B=sample(os.path.join(root,'..','03-Architectural-Aperture','aperture.glb'),N)
A*=1.02/np.max(np.abs(A));B*=1.52/np.max(np.abs(B))
# Stable approximate matching by height then azimuth, avoids random ID swaps.
def order(p):
    return np.lexsort((np.arctan2(p[:,1],p[:,0]),np.floor((p[:,2]-p[:,2].min())/(np.ptp(p[:,2])+1e-9)*32)))
A=A[order(A)];B=B[order(B)]
# Damped spring simulation with a time-dependent attractor and a rotational field.
# Fixed timestep, cached positions, no claim of CFD or collision solver.
P=A.copy();V=np.zeros_like(P);dt=1/120;frames=[P.copy()];peak=0
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
for step in range(1,481):
    t=step/480;w=smooth((t-.13)/.68);pulse=math.sin(math.pi*smooth(t))**2
    target=A*(1-w)+B*w
    field=np.stack([-P[:,1],P[:,0],.25*np.sin(P[:,0]*5+P[:,2]*3)],axis=1)
    acc=36*(target-P)-11*V+19*pulse*field
    V+=acc*dt;P+=V*dt;peak=max(peak,float(np.linalg.norm(V,axis=1).max()))
    if step%12==0:frames.append(P.copy())
# Exact endpoint settling is simulated, not forcibly snapped.
F=np.array(frames,dtype=np.float32);np.save('positions.npy',F)
# Export Y-up positions to runtime; binary float32, frame-major.
G=F[:,:,[0,2,1]].copy();G[:,:,2]*=-1;G.tofile('positions.f32')
# Blender scene uses geometry nodes to render actual small volumetric instanced particles.
mesh=bpy.data.meshes.new('Cached points');mesh.from_pydata(F[0].tolist(),[],[]);mesh.update()
obj=bpy.data.objects.new('World-space particle cache',mesh);sc.collection.objects.link(obj)
obj.shape_key_add(name='Basis')
for i,pts in enumerate(F):
    k=obj.shape_key_add(name='Cache %02d'%i);k.data.foreach_set('co',pts.ravel())
    k.value=0;k.keyframe_insert('value',frame=max(0,i-1)*3+1)
    k.value=1;k.keyframe_insert('value',frame=i*3+1)
    k.value=0;k.keyframe_insert('value',frame=(i+1)*3+1)
# Linear interpolation between cached snapshots, first key matches Basis.
act=obj.data.shape_keys.animation_data.action
for fc in act.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
m=bpy.data.materials.new('Warm particulate / metallic dielectric mix');m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.55,.28,.075,1);p.inputs['Metallic'].default_value=.32;p.inputs['Roughness'].default_value=.31
p.inputs['Emission Color'].default_value=(.50,.23,.035,1);p.inputs['Emission Strength'].default_value=.13
gn=bpy.data.node_groups.new('Point cache / instanced microspheres','GeometryNodeTree')
gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
n=gn.nodes;l=gn.links
inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pts=n.new('GeometryNodeMeshToPoints');pts.mode='VERTICES';ico=n.new('GeometryNodeMeshIcoSphere');ico.inputs['Radius'].default_value=.012;ico.inputs['Subdivisions'].default_value=1
setm=n.new('GeometryNodeSetMaterial');setm.inputs['Material'].default_value=m
ins=n.new('GeometryNodeInstanceOnPoints');rv=n.new('FunctionNodeRandomValue');rv.data_type='FLOAT_VECTOR';rv.inputs[0].default_value=(.55,.55,.55);rv.inputs[1].default_value=(1.35,1.35,1.35)
l.new(inp.outputs['Geometry'],pts.inputs['Mesh']);l.new(pts.outputs['Points'],ins.inputs['Points']);l.new(ico.outputs['Mesh'],setm.inputs['Geometry']);l.new(setm.outputs['Geometry'],ins.inputs['Instance']);l.new(rv.outputs['Value'],ins.inputs['Scale']);l.new(ins.outputs['Instances'],out.inputs['Geometry'])
mod=obj.modifiers.new('Particle geometry','NODES');mod.node_group=gn
world=bpy.data.worlds.new('Dark studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.017,.022,.03,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.4;sc.world=world
def area(name,pos,energy,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(-3,-4,4),850,3,(1,.72,.42));area('Cool rim',(3,2,3),1000,2,(.48,.67,1));area('Fill',(0,-5,0),150,4,(1,.9,.7))
cd=bpy.data.cameras.new('Choreographed camera');cam=bpy.data.objects.new('Choreographed camera',cd);sc.collection.objects.link(cam);sc.camera=cam
def camera(t):
    a=-.22+.46*t;cam.location=(5.5*math.sin(a),-5.5*math.cos(a),.25+.55*t);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=52-8*math.sin(pi*t) if False else 52-8*math.sin(math.pi*t)
for i in range(41):
    camera(i/40);fr=i*3+1;cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr);cd.keyframe_insert('lens',frame=fr)
sc.frame_start=1;sc.frame_end=121;sc.render.fps=30
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.render.resolution_x=720;sc.render.resolution_y=540;sc.render.resolution_percentage=100
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'particle-choreography.blend'))
for i in [0,10,20,30,40]:
    sc.frame_set(i*3+1);sc.render.filepath=os.path.join(root,'evidence','frame-%02d.png'%i);bpy.ops.render.render(write_still=True)
metrics={'particles':N,'frames':len(F),'simulation_steps':480,'timestep_seconds':dt,'peak_speed':peak,'endpoint_rms':float(np.sqrt(np.mean((F[-1]-B)**2))),'cache_bytes':os.path.getsize('positions.f32'),'finite':bool(np.isfinite(F).all()),'source':'kernel-low.glb and initial aperture.glb, area-weighted surface samples','limitations':'damped attraction and swirl, no collisions or fluid solver; abstract lab not narrative; render only five frames, no continuous review'}
assert metrics['finite']
with open('evidence/metrics.json','w') as f:json.dump(metrics,f,indent=2)
print('PARTICLE_READY',json.dumps(metrics),flush=True)
