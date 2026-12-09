import bpy, math, os, sys, json, numpy as np
from mathutils import Vector, Quaternion
from math import sin,cos,pi
ROOT=os.path.dirname(os.path.abspath(__file__))
BASE=os.path.dirname(ROOT)
BLOCK=int(sys.argv[sys.argv.index('--')+1])
D=os.path.join(ROOT,['','07-Metamorphosis','08-Kinetic-Architecture','09-Food-Cinematography','10-Integrated-Transition'][BLOCK])
os.makedirs(os.path.join(D,'evidence'),exist_ok=True)
def mat(name,color,rough=.45,metal=0,em=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if em:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=em
 return m
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,target,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target);return o
def setup():
 global sc,cam
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
 world=bpy.data.worlds.new('Dark neutral environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.075,.09,.12,1);world.node_tree.nodes['Background'].inputs[1].default_value=.27;sc.world=world
 d=bpy.data.cameras.new('Cinematic camera');cam=bpy.data.objects.new('Cinematic camera',d);sc.collection.objects.link(cam);sc.camera=cam
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
 sc.render.resolution_x=720;sc.render.resolution_y=450;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='PNG';sc.frame_start=1;sc.frame_end=121;sc.render.fps=30
def camera(loc,target,lens,frame=None):
 cam.location=loc;aim(cam,target);cam.data.lens=lens
 if frame is not None:cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('lens',frame=frame)
def mesh(name,v,f,m):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 return o
def box(name,loc,scale,m,bevel=.03):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Physical edge radius','BEVEL');b.width=bevel;b.segments=3
 w=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def lights():
 light('Amber key',(-3,-5,5),(0,0,0),950,3.4,(1,.78,.49));light('Cool separation',(4,2,4),(0,0,0),1250,2.5,(.46,.68,1));light('Soft fill',(3,-4,1),(0,0,0),230,3,(1,.9,.76))
def record(name,frames,meta):
 sc.frame_set(frames[0]);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,name+'.blend'))
 for f in frames:
  sc.frame_set(f);sc.render.filepath=os.path.join(D,'evidence','frame-%03d.png'%f);bpy.ops.render.render(write_still=True)
 meta.update({'frames':frames,'resolution':[sc.render.resolution_x,sc.render.resolution_y],'render_engine':sc.render.engine,'status':'experimental; not artistically accepted'})
 with open(os.path.join(D,'metrics.json'),'w') as f:json.dump(meta,f,indent=2)
 print('BLOCK_READY',BLOCK,json.dumps(meta),flush=True)
def sample_kernel(n):
 before=set(sc.objects);bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,'02-Kernel-Modeling','kernel-low.glb'));obs=[o for o in sc.objects if o not in before];tris=[]
 for o in obs:
  if o.type=='MESH':
   o.data.calc_loop_triangles()
   tris.extend([[tuple(o.matrix_world@o.data.vertices[i].co) for i in t.vertices] for t in o.data.loop_triangles])
 a=np.asarray(tris);rng=np.random.default_rng(911);areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);a=a[rng.choice(len(a),n,p=areas/areas.sum())];u=np.sqrt(rng.random(n))[:,None];v=rng.random(n)[:,None];pts=(1-u)*a[:,0]+u*(1-v)*a[:,1]+u*v*a[:,2]
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
 pts-=pts.mean(axis=0);pts*=1.15/np.max(np.abs(pts));return pts
def particle_obj(name,frames,radii=.016):
 m=mat('Warm granules',(.65,.29,.065),.36,.27,.08);me=bpy.data.meshes.new(name);me.from_pydata(frames[0].tolist(),[],[]);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.shape_key_add(name='Basis')
 for i,arr in enumerate(frames):
  k=o.shape_key_add(name='Sample %02d'%i);k.data.foreach_set('co',arr.astype(np.float32).ravel());k.value=0;k.keyframe_insert('value',frame=1+max(0,i-1)*6);k.value=1;k.keyframe_insert('value',frame=1+i*6);k.value=0;k.keyframe_insert('value',frame=1+(i+1)*6)
 gn=bpy.data.node_groups.new(name+' Geometry','GeometryNodeTree');gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=gn.nodes;l=gn.links;a=n.new('NodeGroupInput');b=n.new('NodeGroupOutput');p=n.new('GeometryNodeMeshToPoints');i=n.new('GeometryNodeMeshIcoSphere');i.inputs['Radius'].default_value=radii;i.inputs['Subdivisions'].default_value=1;s=n.new('GeometryNodeSetMaterial');s.inputs['Material'].default_value=m;t=n.new('GeometryNodeInstanceOnPoints')
 l.new(a.outputs['Geometry'],p.inputs['Mesh']);l.new(p.outputs['Points'],t.inputs['Points']);l.new(i.outputs['Mesh'],s.inputs['Geometry']);l.new(s.outputs['Geometry'],t.inputs['Instance']);l.new(t.outputs['Instances'],b.inputs['Geometry']);o.modifiers.new('Particle instances','NODES').node_group=gn
 return o
def cache(n=4800):
 A=sample_kernel(n);rng=np.random.default_rng(527);a=rng.uniform(0,2*pi,n);q=rng.uniform(-1,1,n);r=1.42+.18*np.sin(a*3)+.07*q
 B=np.stack((r*np.cos(a),.18*q+.10*np.sin(3*a),r*np.sin(a)),axis=1)
 # Spatial nearest-angle correspondence instead of discrete height bands.
 def order(P):return np.argsort(np.arctan2(P[:,2],P[:,0]))
 A=A[order(A)];B=B[order(B)]
 P=A.copy();V=np.zeros_like(P);F=[P.copy()]
 for j in range(1,481):
  t=j/480;w=np.clip((t-.08)/.72,0,1);w=w*w*(3-2*w);pulse=sin(pi*t)**2
  field=np.stack((-P[:,2],.45*np.sin(P[:,0]*4+P[:,2]*3),P[:,0]),axis=1)
  target=A*(1-w)+B*w;V+=(42*(target-P)-10*V+24*pulse*field+7*pulse*(P/(np.linalg.norm(P,axis=1)[:,None]+.15)))/120;P+=V/120
  if j%24==0:F.append(P.copy())
 F=np.asarray(F,dtype=np.float32);np.save(os.path.join(D,'particle-cache.npy'),F);return F,float(np.sqrt(np.mean((F[-1]-B)**2)))
def petals():
 # Twelve fabricated curved blades, generated from actual cross sections, with depth and edge radii.
 ceramic=mat('Satin mineral composite',(.48,.34,.20),.38,.13);bronze=mat('Dark brass edge',(.39,.20,.075),.28,.82);out=[]
 for i in range(12):
  a=i*2*pi/12;v=[];faces=[];n=20
  for j in range(n+1):
   t=j/n;rad=.38+2.25*t;ang=.56*t+.17*sin(pi*t);w=.12+.34*sin(pi*t)+.075*t
   for s in [-1,1]:
    x=rad*cos(ang)-s*w*sin(ang);z=rad*sin(ang)+s*w*cos(ang);y=.48*sin(pi*t)+.20*t
    v.append((x,y,z))
  for j in range(n):faces.append((2*j,2*j+1,2*j+3,2*j+2))
  o=mesh('Iris blade %02d'%i,v,faces,ceramic);o.data.materials.append(bronze)
  so=o.modifiers.new('Solid section','SOLIDIFY');so.thickness=.105;so.material_offset_rim=1
  be=o.modifiers.new('Rounded fabrication edge','BEVEL');be.width=.025;be.segments=3
  o.rotation_mode='XYZ'
  for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:
   e=t*t*(3-2*t);o.rotation_euler=(.22*sin(pi*t+i*.15),-a-.55*e,.15*sin(pi*t));o.location=(.62*e*cos(a),.55*sin(pi*t),.62*e*sin(a));o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('location',frame=f)
  out.append(o)
 return out
if BLOCK==1:
 setup();lights();F,rms=cache();particle_obj('Kernel to orbital aperture',F,.021)
 for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:camera((.7*sin(pi*t),-6.5+.65*sin(pi*t),.5+.18*t),(0,0,0),47-8*t,f)
 record('metamorphosis',[1,31,61,91,121],{'points':len(F[0]),'cache_states':len(F),'endpoint_rms':rms,'method':'area-weighted source mesh, angular ordering, fixed-step rotational/repulsive/damped attraction field','limitations':'no collisions; target is abstract ring, not a physical substance; five stills only'})
elif BLOCK==2:
 setup();lights();blades=petals();dark=mat('Charcoal stage',(.025,.029,.035),.74);box('Floor',(0,0,-2.95),(30,30,.15),dark,.02)
 for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:camera((3.2*sin(.7*t),-8.7+1.3*t,1.1-.65*t),(0,0,0),43-5*t,f)
 record('kinetic-iris',[1,31,61,91,121],{'blades':len(blades),'method':'curved authored profiles, solidify, beveled edges, individual keyframed hinges','limitations':'no interference or structural analysis; abstract kinetic sculpture, not fabricated mechanism'})
elif BLOCK==3:
 bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,'01-Food-Lookdev','food-lookdev-relief.blend'));sc=bpy.context.scene;cam=sc.camera
 sc.render.resolution_x=840;sc.render.resolution_y=560;sc.cycles.samples=24;sc.render.resolution_percentage=100;sc.render.fps=30
 # Retain the displacement master; new photographic composition, focus and edge lighting.
 sc.objects['Key / broad softbox'].data.energy=5.5;sc.objects['Key / broad softbox'].data.size=.12;sc.objects['Rim / crust separation'].data.energy=10.5;sc.objects['Fill / detail recovery'].data.energy=.65
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=7.1
 # Scale and focus calibrated in metres for the sourced pastry.
 for f,loc,target,lens in [(1,(.30,-.47,.22),(0,0,.045),76),(61,(.19,-.32,.14),(.02,0,.045),91),(121,(.15,-.24,.115),(.035,-.015,.06),92)]:
  camera(loc,target,lens,f);cam.data.dof.focus_distance=(Vector(loc)-Vector(target)).length;cam.data.dof.keyframe_insert('focus_distance',frame=f)
 record('food-cinematic',[1,61,121],{'source':'Poly Haven croissant CC0; existing relief adaptation, not company product','method':'actual displacement, calibrated raking light, authored focus and focal length','limitations':'not original scan or sculpt; extreme close detail must be reviewed; no export parity'})
else:
 setup();lights();F,rms=cache(4800);p=particle_obj('Shared matter continuum',F,.018);blades=petals()
 # Same world; iris emerges behind the matter, camera traverses its opening.
 for o in blades:
  for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:
   a=int(o.name.split()[-1])*2*pi/12;e=t*t*(3-2*t);scale=.12+.88*e;o.scale=(scale,)*3;o.location=(.62*e*cos(a),1.8+.6*(1-e),.62*e*sin(a));o.keyframe_insert('scale',frame=f);o.keyframe_insert('location',frame=f)
 for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:
  # camera passes through particle ring then enters aperture; final shot faces an illuminated destination.
  y=-6.8+9.15*t;camera((.24*sin(pi*t),y,.18*sin(pi*t)),(0,y+4,0),49-14*t,f)
 # Distinct destination beyond iris, a sculptural luminous core.
 gold=mat('Destination / luminous pearl',(.8,.46,.17),.3,.2,1.2)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.56,location=(0,5.9,0));bpy.context.object.name='Destination core';bpy.context.object.data.materials.append(gold)
 for poly in bpy.context.object.data.polygons:poly.use_smooth=True
 light('Destination backlight',(0,6.8,2),(0,5.9,0),380,1.3,(1,.62,.26))
 record('integrated-shot',[1,31,61,91,121],{'points':len(F[0]),'blades':len(blades),'endpoint_rms':rms,'method':'single 3D space, cached world-space particles, keyframed blade geometry and continuous camera passage; no 2D crossfade','limitations':'abstract proof only; no brand narrative or runtime validation; clearance not independently measured'})
