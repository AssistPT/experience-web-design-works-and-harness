import bpy, numpy as np, math, json, os
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
os.chdir(R)
(R/'evidence').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'12-Asset-Casting'/'bread-casting-refined.blend'))
sc=bpy.context.scene
bread=sc.objects['Bread 007 / source scan']
# Normalize the photogrammetric asset into a 1-unit studio, with exact world-space sampling.
bpy.context.view_layer.update()
coords=np.array([tuple(bread.matrix_world@v.co) for v in bread.data.vertices])
lo=coords.min(0);hi=coords.max(0);center=(lo+hi)/2;scale=1.5/max(hi-lo)
for o in list(sc.objects):
 if o!=bread:bpy.data.objects.remove(o,do_unlink=True)
bread.parent=None;bread.location=(0,0,0);bread.rotation_euler=(0,0,0);bread.scale=(1,1,1)
for v,p in zip(bread.data.vertices,(coords-center)*scale):v.co=p
bread.data.update()
for p in bread.data.polygons:p.use_smooth=True
bread.data.calc_loop_triangles()
rng=np.random.default_rng(8927)
verts=np.array([tuple(v.co) for v in bread.data.vertices]);tris=np.array([list(t.vertices) for t in bread.data.loop_triangles])
a=verts[tris];weights=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
N=11600
idx=rng.choice(len(a),N,p=weights/weights.sum());a=a[idx];u=np.sqrt(rng.random(N))[:,None];v=rng.random(N)[:,None]
P0=(1-u)*a[:,0]+u*(1-v)*a[:,1]+u*v*a[:,2]
# Spatial erosion field shared with the surface shader: normalized X + deterministic sinusoidal breakup.
xmin,xmax=verts[:,0].min(),verts[:,0].max();span=xmax-xmin
def field(p):return (p[:,0]-xmin)/span+.075*np.sin(p[:,1]*17+p[:,2]*12)+.035*np.sin(p[:,2]*39)
threshold=field(P0)
release=.12+.54*np.clip((1.10-threshold)/1.20,0,1)
layers=np.repeat([0,1,2],[10000,1450,150])
rad=np.concatenate([np.clip(rng.lognormal(-7.3,.63,10000),.00025,.0026),np.clip(rng.lognormal(-5.65,.45,1450),.0018,.009),np.clip(rng.lognormal(-4.5,.40,150),.006,.024)])
mass=np.array([.45,1.,2.5])[layers];drag=np.array([2.1,1.35,.65])[layers]
# fixed step force integration, released particles accelerated differently by layer.
P=P0.copy();V=np.zeros_like(P);F=[P.copy()];A=[np.zeros(N)];dt=1/120
jitter=rng.normal(0,1,(N,3));swirl=rng.uniform(.7,1.3,N)
for step in range(1,481):
 t=step/480;age=np.maximum(0,t-release);active=t>=release
 # Wind bends a plume to the upper right; vortices are spatial and time-dependent.
 W=np.stack((np.full(N,1.42),.65*np.sin(P[:,2]*5+t*5),.52+.42*np.cos(P[:,0]*4-t*3)),axis=1)
 curl=np.stack((.30*np.sin(P[:,1]*7+P[:,2]*6),-P[:,2]*1.2,P[:,1]*1.2),axis=1)
 acc=(W+curl*swirl[:,None]+.40*jitter*np.exp(-age[:,None]*4))/mass[:,None]-drag[:,None]*V
 acc[:,2]-=np.array([.04,.25,.85])[layers]
 V[active]+=acc[active]*dt;P[active]+=V[active]*dt
 if step%20==0:
  F.append(P.copy());A.append(np.clip(age/.045,0,1))
F=np.array(F,dtype=np.float32);A=np.array(A,dtype=np.float32)
assert np.isfinite(F).all()
np.savez_compressed('particle-cache.npz',positions=F,visibility=A,radius=rad,layer=layers,release=release)
# Surface erosion based on exactly the same spatial field (object-space coords).
m=bread.data.materials[0].copy();bread.data.materials[0]=m;n=m.node_tree.nodes;l=m.node_tree.links
out=n.get('Material Output');orig=out.inputs['Surface'].links[0].from_socket
tex=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tex.outputs['Object'],sep.inputs[0])
def mathnode(op,x,y=0):
 a=n.new('ShaderNodeMath');a.operation=op
 for i,v in enumerate([x,y]):
  if isinstance(v,(float,int)):a.inputs[i].default_value=v
  else:l.new(v,a.inputs[i])
 return a.outputs[0]
x=mathnode('DIVIDE',mathnode('SUBTRACT',sep.outputs['X'],float(xmin)),float(span))
s1=mathnode('MULTIPLY',mathnode('SINE',mathnode('ADD',mathnode('MULTIPLY',sep.outputs['Y'],17),mathnode('MULTIPLY',sep.outputs['Z'],12))),.075)
s2=mathnode('MULTIPLY',mathnode('SINE',mathnode('MULTIPLY',sep.outputs['Z'],39),0),.035)
cut=n.new('ShaderNodeMath');cut.operation='GREATER_THAN';l.new(mathnode('ADD',mathnode('ADD',x,s1),s2),cut.inputs[0])
for f in range(1,122,5):
 t=(f-1)/120;cut.inputs[1].default_value=1.10-1.20*(t-.12)/.54;cut.inputs[1].keyframe_insert('default_value',frame=f)
trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(cut.outputs[0],mix.inputs[0]);l.new(orig,mix.inputs[1]);l.new(trans.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
# Radius attribute is uniquely named; per-particle visibility represented by an
# animated extra point coordinate in the same mesh? Use scale cohorts instead,
# release timing remains approximate inside each cohort.
def mat(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
mats=[mat('Fine flour',(.64,.46,.26),.84),mat('Crust crumbs',(.49,.25,.092),.73),mat('Broken crust',(.37,.15,.046),.67)]
for layer in range(3):
 ids=np.where(layers==layer)[0]
 for cohort,ix in enumerate(np.array_split(ids[np.argsort(release[ids])],4)):
  me=bpy.data.meshes.new('Surface points');me.from_pydata(F[0,ix].tolist(),[],[]);me.update()
  o=bpy.data.objects.new('FX layer %d cohort %d'%(layer,cohort),me);sc.collection.objects.link(o)
  at=me.attributes.new('fx_radius_unique','FLOAT','POINT');at.data.foreach_set('value',rad[ix].astype(np.float32))
  o.shape_key_add(name='Basis')
  for k,pts in enumerate(F[:,ix]):
   key=o.shape_key_add(name='Cache %02d'%k);key.data.foreach_set('co',pts.ravel())
   for fr,val in [(1+max(0,k-1)*5,0),(1+k*5,1),(1+(k+1)*5,0)]:key.value=val;key.keyframe_insert('value',frame=fr)
  act=o.data.shape_keys.animation_data.action
  for fc in act.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
  g=bpy.data.node_groups.new(o.name+' geometry','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  n=g.nodes;l=g.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pt=n.new('GeometryNodeMeshToPoints');ico=n.new('GeometryNodeMeshIcoSphere');ico.inputs['Radius'].default_value=1;ico.inputs['Subdivisions'].default_value=1 if layer==0 else 2
  sm=n.new('GeometryNodeSetShadeSmooth');setm=n.new('GeometryNodeSetMaterial');setm.inputs['Material'].default_value=mats[layer];ins=n.new('GeometryNodeInstanceOnPoints')
  at=n.new('GeometryNodeInputNamedAttribute');at.data_type='FLOAT';at.inputs['Name'].default_value='fx_radius_unique';mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(at.outputs['Attribute'],mul.inputs[0])
  l.new(inp.outputs['Geometry'],pt.inputs['Mesh']);l.new(pt.outputs['Points'],ins.inputs['Points']);l.new(ico.outputs['Mesh'],sm.inputs['Geometry']);l.new(sm.outputs['Geometry'],setm.inputs['Geometry']);l.new(setm.outputs['Geometry'],ins.inputs['Instance']);l.new(mul.outputs[0],ins.inputs['Scale']);l.new(ins.outputs['Instances'],out.inputs['Geometry'])
  for k in range(len(F)):mul.inputs[1].default_value=float(A[k,ix].mean());mul.inputs[1].keyframe_insert('default_value',frame=1+k*5)
  o.modifiers.new('Layered particles','NODES').node_group=g
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,(.25,0,0));return o
light('Raking key',(-2.2,-3,2.7),210,2.2,(1,.86,.69));light('Backlight',(.7,2.1,1.8),650,1.5,(1,.74,.40));light('Cool fill',(2,-2,.5),80,2,(.62,.78,1))
d=bpy.data.cameras.new('FX camera');cam=bpy.data.objects.new('FX camera',d);sc.collection.objects.link(cam);sc.camera=cam;cam.location=(.85,-5.6,1.65);aim(cam,(.42,0,.05));d.lens=47
world=bpy.data.worlds.new('Black studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.025,.029,.038,1);world.node_tree.nodes['Background'].inputs[1].default_value=.12;sc.world=world
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.transparent_max_bounces=12;sc.render.resolution_x=640;sc.render.resolution_y=360;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.fps=30;sc.frame_start=1;sc.frame_end=121;sc.view_settings.exposure=0
sc.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'particle-baseline.blend'))
for f in [1,41,81,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('baseline-%03d.png'%f));bpy.ops.render.render(write_still=True)
meta={'counts':[10000,1450,150],'samples':len(F),'steps':480,'radius_ranges':[[float(rad[layers==i].min()),float(rad[layers==i].max())] for i in range(3)],'source':'ambientCG 3DBread007 CC0; reconstructed from prior work PC casting file','method':'surface area sample; shared erosion field; fixed-step forces with layer-dependent mass and drag; cached shape keys','limitations':'no collision solver; alpha cut is a surface effect, not solid fracture; cohort scale approximates individual release; no full volumetric dust simulation'}
(R/'metrics.json').write_text(json.dumps(meta,indent=2));print('BASELINE_READY',flush=True)
