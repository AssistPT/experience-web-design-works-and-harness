import bpy, os, math, json, numpy as np
from mathutils import Vector
from math import sin,cos,pi
root=os.path.dirname(os.path.abspath(__file__))
base=os.path.dirname(os.path.dirname(root))
os.chdir(root)
os.makedirs('evidence',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def material(name,c,r=.5,m=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m;return a
def pbr(name,id,c,r,metal=0):
 a=material(name,c,r,metal);n=a.node_tree.nodes;l=a.node_tree.links;p=n.get('Principled BSDF')
 src=os.path.join(base,'03-Architectural-Aperture','source')
 uv=n.new('ShaderNodeTexCoord')
 for suffix,slot in [('Color','Base Color'),('NormalGL','Normal'),('Roughness','Roughness'),('Metalness','Metallic')]:
  path=os.path.join(src,id+'_'+suffix+'.jpg')
  if not os.path.exists(path):continue
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path,check_existing=True);t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color';l.new(uv.outputs['UV'],t.inputs['Vector'])
  if suffix=='Color':
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.8;mix.inputs[2].default_value=(*c,1);l.new(t.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],p.inputs[slot])
  elif suffix=='Roughness':
   rem=n.new('ShaderNodeMapRange');rem.inputs['To Min'].default_value=r;rem.inputs['To Max'].default_value=min(.95,r+.22);l.new(t.outputs[0],rem.inputs['Value']);l.new(rem.outputs['Result'],p.inputs[slot])
  elif suffix=='NormalGL':
   nn=n.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.36;l.new(t.outputs[0],nn.inputs['Color']);l.new(nn.outputs[0],p.inputs[slot])
  else:l.new(t.outputs[0],p.inputs[slot])
 return a
def box(name,loc,size,m,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 b=o.modifiers.new('Fabricated edge','BEVEL');b.width=bevel;b.segments=3
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def light(name,loc,target,energy,size,col,keys=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.color=col;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target)
 if keys:
  for f,e in keys:d.energy=e;d.keyframe_insert('energy',frame=f)
 return o
def append_object(path,name):
 with bpy.data.libraries.load(path,link=False) as (s,d):
  assert name in s.objects;d.objects=[name]
 o=d.objects[0];sc.collection.objects.link(o);o.parent=None;o.hide_render=False;o.hide_set(False);return o
stone=pbr('Dark honey travertine','Travertine004',(.61,.45,.28),.65)
bronze=pbr('Brushed dark bronze','Metal063',(.55,.29,.12),.31,.8)
floor=pbr('Dark mineral floor','Marble020',(.26,.21,.17),.63)
dark=material('Charcoal recess',(.025,.023,.019),.78)
glow=material('Amber inset',(.72,.31,.06),.35);p=glow.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.40,.08,1)
for f,e in [(1,0),(35,0),(65,.8),(100,2),(121,2)]:p.inputs['Emission Strength'].default_value=e;p.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
# Continuous set: asymmetric rib sections following a catenary-like ellipse,
# widened chamber beyond a narrow opening. Each rib has real closed cross-section.
def rib(name,y,w,h,depth,thick,m,skew=0):
 v=[];f=[];uv=[];N=64;profile=[(0,-depth/2),(thick*.18,-depth*.62),(thick*.82,-depth*.62),(thick,-depth/2),(thick,depth/2),(0,depth/2)]
 for i in range(N+1):
  a=pi*i/N;x=w*cos(a)+skew*sin(a);z=h*sin(a);nx=cos(a);nz=sin(a)
  for rr,dy in profile:v.append((x+rr*nx,y+dy,z+rr*nz))
 for i in range(N):
  for k in range(6):
   f.append((i*6+k,i*6+(k+1)%6,(i+1)*6+(k+1)%6,(i+1)*6+k));uv.extend(((k/6,i/10),((k+1)/6,i/10),((k+1)/6,(i+1)/10),(k/6,(i+1)/10)))
 f.extend([tuple(range(5,-1,-1)),tuple(N*6+k for k in range(6))]);uv.extend([(0,0)]*12)
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();layer=me.uv_layers.new()
 for i,u in enumerate(uv):layer.data[i].uv=u
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.data.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 be=o.modifiers.new('Edge radius','BEVEL');be.width=.026;be.segments=3;be.limit_method='ANGLE';o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
box('Continuous stage',(0,2,-.12),(12,23,.24),floor,.035)
box('Left wall',(-4.15,6,2.65),(.4,11,5.5),dark);box('Right wall',(4.15,6,2.65),(.4,11,5.5),dark)
box('Rear wall',(0,10,2.65),(8.4,.4,5.5),stone)
# portal starts in front of the large gallery; rhythmic widening and asymmetry.
rib('Threshold sculpted stone',.2,1.33,3.1,.56,.38,stone,.18)
rib('Threshold bronze reveal',.03,1.31,3.08,.045,.07,bronze,.18)
for i,y in enumerate([1.55,3.05,4.65,6.35,8.2,9.5]):
 w=1.9+min(i,3)*.44;hh=3.6+min(i,3)*.34
 rib('Gallery mineral vault %02d'%i,y,w,hh,.48,.43,stone,.22*sin(i*.8))
 rib('Gallery bronze seam %02d'%i,y-.28,w-.015,hh-.015,.035,.075,bronze,.22*sin(i*.8))
 rib('Recessed warm seam %02d'%i,y-.29,w-.025,hh-.025,.018,.022,glow,.22*sin(i*.8))
# Deep back wall relief, lateral fins, actual exhibit plinth and raised product.
for i in range(13):
 x=(i-6)*.50
 box('Back wall relief fin %02d'%i,(x,9.64,2.55),(.20,.38,5.1),bronze,.03)
box('Exhibit shadow plinth',(0,6.9,.12),(2.45,1.85,.24),dark,.08)
box('Exhibit stone pedestal',(0,6.9,.66),(2.12,1.5,.96),stone,.09)
box('Bronze exhibit edge',(0,6.9,1.16),(2.16,1.54,.075),bronze,.025)
food=append_object(os.path.join(base,'01-Food-Lookdev','food-lookdev-relief.blend'),'Croissant / relief master')
# Previous parent had scaled the source; normalize actual evaluated bounds.
bpy.context.view_layer.update()
food.scale=(1,1,1);food.location=(0,0,0);bpy.context.view_layer.update()
b=food.bound_box;lo=Vector(tuple(min(v[i] for v in b) for i in range(3)));hi=Vector(tuple(max(v[i] for v in b) for i in range(3)));scale=1.76/(hi.x-lo.x)
food.scale=(scale,)*3;food.location=(-scale*(lo.x+hi.x)/2,6.9-scale*(lo.y+hi.y)/2,1.20-scale*lo.z)
food.name='Reference pastry / CC0 not company product'
# Solid kernel: retain original geometry and material nodes; spatially erode surface
# from bottom upwards using noise threshold and transparent closure.
grain=append_object(os.path.join(base,'02-Kernel-Modeling','kernel-master.blend'),'Kernel / authored detailed master')
grain.scale=(.57,)*3;grain.location=(0,-3.1,1.62);grain.rotation_euler=(.06,-.19,.15)
m=grain.data.materials[0].copy();grain.data.materials[0]=m;n=m.node_tree.nodes;l=m.node_tree.links;out=n.get('Material Output');src=out.inputs['Surface'].links[0].from_socket
tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sep.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=3;l.new(tc.outputs['Generated'],noise.inputs['Vector'])
add=n.new('ShaderNodeMath');add.operation='MULTIPLY_ADD';l.new(noise.outputs['Fac'],add.inputs[0]);add.inputs[1].default_value=.45;l.new(sep.outputs['Z'],add.inputs[2])
cut=n.new('ShaderNodeMath');cut.operation='LESS_THAN';l.new(add.outputs[0],cut.inputs[0])
for f,v in [(1,-.1),(18,-.1),(30,.37),(43,.88),(56,1.55),(121,1.55)]:cut.inputs[1].default_value=v;cut.inputs[1].keyframe_insert('default_value',frame=f)
trans=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader');l.new(cut.outputs[0],mix.inputs[0]);l.new(src,mix.inputs[1]);l.new(trans.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
# Area weighted sampling of the actual grain, then individually staggered world-space
# trajectories into a swirling filament. Radius is sampled from a log distribution.
bpy.context.view_layer.update();grain.data.calc_loop_triangles()
rng=np.random.default_rng(918);N=10500
a=np.asarray([[tuple(grain.matrix_world@grain.data.vertices[j].co) for j in t.vertices] for t in grain.data.loop_triangles]);w=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);a=a[rng.choice(len(a),N,p=w/w.sum())];u=np.sqrt(rng.random(N))[:,None];v=rng.random(N)[:,None];A=(1-u)*a[:,0]+u*(1-v)*a[:,1]+u*v*a[:,2]
release=.16+.23*np.clip((A[:,2]-.8)/1.6,0,1)+rng.uniform(-.025,.035,N)
angle=rng.uniform(0,2*pi,N);endR=rng.uniform(.85,1.6,N);rad=np.clip(rng.lognormal(-5.65,.67,N),.0012,.016);rad[:250]*=1.7
P=[];size=[]
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
for k in range(41):
 t=k/40;q=smooth((t-release)/.38);a1=angle+3.7*q;rr=endR*(.3+.7*q)+.65*np.sin(pi*q)
 target=np.stack((rr*np.cos(a1),-3.1+5.5*q+1.4*np.sin(angle)*np.sin(pi*q),1.65+rr*np.sin(a1)),axis=1)
 pos=A*(1-q[:,None])+target*q[:,None];P.append(pos.astype(np.float32))
 # points start essentially hidden and grow with release; drift outward and fade by scale near end
 size.append((smooth((t-release)/.07)*(1-smooth((t-.76)/.24))).astype(np.float32))
P=np.array(P);size=np.array(size);np.savez_compressed('matter-cache.npz',positions=P,radii=rad,visibility=size)
# Geometry nodes radius per point, 3 size bands with individually staggered release
# encoded as point position + scale shape-key companion mesh: use custom attributes
# and cache keyframes for each band, while radius remains stable within the band.
dust=material('Warm flour / mineral particulate',(.63,.37,.13),.56,.12)
p=dust.node_tree.nodes.get('Principled BSDF');p.inputs['Subsurface Weight'].default_value=.07;p.inputs['Emission Color'].default_value=(.32,.12,.015,1);p.inputs['Emission Strength'].default_value=.12
# Three independently keyframed cohorts; each radius uses per-point visibility
# via mesh-to-points radius attribute from a second animated coordinate axis.
# For simplicity per-point release is represented by hidden-size cohorts, not material opacity.
for j,ids in enumerate(np.array_split(np.argsort(release),6)):
 me=bpy.data.meshes.new('Dust cohort mesh');me.from_pydata(P[0,ids].tolist(),[],[]);me.update();o=bpy.data.objects.new('Dust cohort %02d'%j,me);sc.collection.objects.link(o)
 attr=me.attributes.new('radius','FLOAT','POINT');attr.data.foreach_set('value',rad[ids].astype(np.float32))
 o.shape_key_add(name='Basis')
 for k,pts in enumerate(P[:,ids]):
  key=o.shape_key_add(name='Sample %02d'%k);key.data.foreach_set('co',pts.ravel())
  for fr,val in [(1+max(0,k-1)*3,0),(1+k*3,1),(1+(k+1)*3,0)]:key.value=val;key.keyframe_insert('value',frame=fr)
 for fc in o.data.shape_keys.animation_data.action.fcurves:
  for key in fc.keyframe_points:key.interpolation='LINEAR'
 gn=bpy.data.node_groups.new('Dust geometry %02d'%j,'GeometryNodeTree');gn.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');gn.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=gn.nodes;l=gn.links;inp=n.new('NodeGroupInput');out=n.new('NodeGroupOutput');pts=n.new('GeometryNodeMeshToPoints');ico=n.new('GeometryNodeMeshIcoSphere');ico.inputs['Radius'].default_value=1;ico.inputs['Subdivisions'].default_value=1;setm=n.new('GeometryNodeSetMaterial');setm.inputs['Material'].default_value=dust;ins=n.new('GeometryNodeInstanceOnPoints');at=n.new('GeometryNodeInputNamedAttribute');at.data_type='FLOAT';at.inputs['Name'].default_value='radius';mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(at.outputs['Attribute'],mul.inputs[0])
 l.new(inp.outputs['Geometry'],pts.inputs['Mesh']);l.new(pts.outputs['Points'],ins.inputs['Points']);l.new(ico.outputs['Mesh'],setm.inputs['Geometry']);l.new(setm.outputs['Geometry'],ins.inputs['Instance']);l.new(mul.outputs[0],ins.inputs['Scale']);l.new(ins.outputs[0],out.inputs['Geometry'])
 for k in range(41):mul.inputs[1].default_value=float(size[k,ids].mean());mul.inputs[1].keyframe_insert('default_value',frame=1+k*3)
 o.modifiers.new('Instanced dust','NODES').node_group=gn
# Authored lighting sequence: dark macro -> amber threshold -> product chamber.
world=bpy.data.worlds.new('Black warm environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.045,.035,.028,1);world.node_tree.nodes['Background'].inputs[1].default_value=.22;sc.world=world
light('Grain raking key',(-2.6,-4.8,3.4),(0,-3.1,1.62),360,1.8,(1,.72,.43),[(1,360),(30,360),(60,90),(85,0),(121,0)])
light('Grain rim',(1.9,-2.2,2.9),(0,-3.1,1.6),230,1.2,(1,.91,.7),[(1,230),(45,230),(75,0),(121,0)])
light('Threshold reveal',(-1.4,.8,3.1),(0,-.7,1.6),430,2.0,(1,.66,.32),[(1,0),(35,0),(65,430),(121,220)])
for j,y in enumerate([2.1,4.8,7.4]):
 light('Vault wash %d'%j,(-2.3,y,3.6),(1.0,y+.9,1.6),350,2.2,(1,.75,.45),[(1,0),(45,0),(75,250),(105,350),(121,350)])
light('Product softbox',(-1.8,4.8,3.6),(0,6.9,1.4),650,2.1,(1,.88,.67),[(1,0),(55,0),(85,360),(112,650),(121,650)])
light('Product rim',(1.8,7.8,2.8),(0,6.9,1.5),430,1.2,(1,.57,.26),[(1,0),(55,0),(90,360),(121,430)])
# Actual volume with low density; visual scattering, no claim of physical flour simulation.
vol=bpy.data.materials.new('Atmosphere');vol.use_nodes=True;n=vol.node_tree.nodes;n.clear();out=n.new('ShaderNodeOutputMaterial');vv=n.new('ShaderNodeVolumePrincipled');vv.inputs['Density'].default_value=.012;vv.inputs['Anisotropy'].default_value=.30;vv.inputs['Color'].default_value=(.72,.56,.38,1);vol.node_tree.links.new(vv.outputs[0],out.inputs['Volume'])
box('Atmospheric volume',(0,2.3,2.5),(10,17,7),vol,0)
camd=bpy.data.cameras.new('Continuous cinematic camera');cam=bpy.data.objects.new('Continuous cinematic camera',camd);sc.collection.objects.link(cam);sc.camera=cam
camd.clip_start=.03;camd.dof.use_dof=True;camd.dof.aperture_fstop=5.6
poses=[(1,(.12,-6.9,1.78),(0,-3.1,1.62),58),(22,(-.16,-6.05,1.68),(0,-3.1,1.6),52),(42,(.22,-4.2,1.60),(0,.25,1.64),40),(61,(.13,-1.72,1.58),(0,3.5,1.60),32),(81,(-.12,.78,1.65),(0,6.9,1.5),32),(101,(.36,2.9,1.82),(0,6.9,1.55),42),(121,(.55,4.2,1.92),(0,6.9,1.5),50)]
for f,loc,target,lens in poses:
 cam.location=loc;aim(cam,target);camd.lens=lens;camd.dof.focus_distance=(Vector(loc)-Vector(target)).length
 for attr in ['location','rotation_euler']:cam.keyframe_insert(attr,frame=f)
 camd.keyframe_insert('lens',frame=f);camd.dof.keyframe_insert('focus_distance',frame=f)
sc.frame_start=1;sc.frame_end=121;sc.render.fps=30;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12;sc.cycles.volume_bounces=1
sc.render.resolution_x=900;sc.render.resolution_y=506;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.render.image_settings.file_format='PNG'
sc.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'threshold-master.blend'))
for f in [1,22,42,61,81,101,121]:
 sc.frame_set(f);sc.render.filepath=os.path.join(root,'evidence','frame-%03d.png'%f);bpy.ops.render.render(write_still=True)
meta={'scene':'Threshold / grain to material gallery','frames':[1,22,42,61,81,101,121],'particles':N,'cohorts':6,'cache_states':41,'source':'own kernel master; sourced Poly Haven croissant relief; ambientCG maps CC0','method':'world-space spatial surface erosion and staggered trajectories; physical gallery meshes, lighting cues, single camera','limitations':'trajectories authored, not physics solver; cohort mean radius scaling approximates release; no collision or runtime verification; illustrative product not brand asset'}
with open('metrics.json','w') as f:json.dump(meta,f,indent=2)
print('THRESHOLD_READY',flush=True)
