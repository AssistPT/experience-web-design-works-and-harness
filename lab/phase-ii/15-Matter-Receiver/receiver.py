import bpy, numpy as np, math, json, os, time, bmesh
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
(R/'evidence').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'14-Closed-Erosion'/'erosion-cinematic.blend'))
sc=bpy.context.scene;cam=sc.camera
C=np.load(R.parent/'13-Particle-Stack'/'particle-cache.npz');F=C['positions'];A=C['visibility'];L=C['layer'];release=C['release'];N=len(L)
rng=np.random.default_rng(1262)
def mat(name,c,r=.5,metal=0,rough_detail=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
 if rough_detail:
  tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=55;noise.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],noise.inputs['Vector'])
  b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.012;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
  ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=tuple(x*.72 for x in c)+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,x*1.18) for x in c)+(1,);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 return m
mineral=mat('Honed basalt / tactile microfinish',(.075,.061,.049),.78,0,True)
bronze=mat('Brushed bronze',(.39,.20,.075),.32,.78,True)
ceramic=mat('Warm mineral grain relief',(.64,.38,.15),.47,.12,True)
dark=mat('Dark recess',(.016,.020,.023),.82)
glow=mat('Amber reveal / inset',(.68,.31,.07),.42,.15)
p=glow.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.39,.08,1);p.inputs['Emission Strength'].default_value=1.4
def box(name,loc,dim,m,bevel=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Edge radius','BEVEL');b.width=bevel;b.segments=3
  o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
# Destination is a built-in gallery wall with a sculptural grain motif.
# Architectural elements are stationary; only the relief assembles from arriving matter.
box('Continuous gallery floor',(3.3,1.0,-1.24),(9.8,7.4,.18),mineral,.04)
box('Deep receiving alcove',(4.0,1.25,1.05),(5.1,.34,4.5),dark,.065)
for i in range(9):
 x=1.72+i*.56
 box('Mineral wall panel %02d'%i,(x,1.02,1.05),(.53,.30,4.35),mineral,.035)
 if i in [0,8]:box('Bronze boundary %02d'%i,(x, .83,1.05),(.065,.05,4.35),bronze,.012)
box('Raised exhibition base',(4.0,.34,-.99),(4.95,1.85,.33),mineral,.065)
box('Exhibition inlay',(4.0,-.59,-.825),(4.74,.034,.024),glow,.006)
box('Overhead canopy',(4.0,.1,3.35),(5.1,2.15,.22),mineral,.06)
box('Overhead luminous inset',(4.0,-.85,3.19),(4.72,.045,.025),glow,.005)
# Curved, thick relief leaves with continuous closed geometry; no flat cards.
# Each leaf scales from its base according to the arrival fraction assigned to it.
leaves=[];targets=[];groups=[]
for i in range(10):
 row=i//2;side=-1 if i%2==0 else 1
 root=Vector((4.02+row*.025,.69,-.36+row*.56))
 direction=Vector((side*(.72-.07*row),-.12,.63)).normalized()
 axis=Vector((direction.z,0,-direction.x)).normalized()
 depth=Vector((0,-1,0))
 length=1.11-.085*row;width=.235-.014*row
 v=[tuple(root)];rings=24;around=20
 for j in range(1,rings):
  t=j/rings;center=root+direction*length*t+depth*(.16*math.sin(math.pi*t))
  for k in range(around):
   a=2*math.pi*k/around
   pos=center+axis*(width*math.sin(math.pi*t)**.72*math.cos(a))+depth*(.104*math.sin(math.pi*t)**.8*math.sin(a))
   v.append(tuple(pos))
 tip=len(v);v.append(tuple(root+direction*length))
 faces=[]
 for k in range(around):faces.append((0,1+(k+1)%around,1+k))
 for j in range(rings-2):
  for k in range(around):a=1+j*around+k;b=1+j*around+(k+1)%around;faces.append((a,b,b+around,a+around))
 for k in range(around):faces.append((tip,1+(rings-2)*around+k,1+(rings-2)*around+(k+1)%around))
 me=bpy.data.meshes.new('Closed grain relief leaf');me.from_pydata([tuple(Vector(q)-root) for q in v],[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('Matter receiver / leaf %02d'%i,me);sc.collection.objects.link(o);o.location=root;o.data.materials.append(ceramic if i%2==0 else bronze)
 for p in me.polygons:p.use_smooth=True
 leaves.append(o)
 # Sample exact triangles on final surface, prioritise the visible front.
 me.calc_loop_triangles();a=np.array([[tuple(root+me.vertices[k].co) for k in t.vertices] for t in me.loop_triangles])
 weights=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
 targets.append((a,weights/weights.sum()))
# Divide by release order, then route points into receiver leaves. Every assigned
# endpoint lies on the finished mesh; trajectory is art-directed, not collision dynamics.
order=np.argsort(release);dest=np.empty((N,3));group=np.empty(N,dtype=int);arrival=np.empty(N)
for i,ids in enumerate(np.array_split(order,10)):
 a,w=targets[i];sample=a[rng.choice(len(a),len(ids),p=w)];u=np.sqrt(rng.random(len(ids)))[:,None];v=rng.random(len(ids))[:,None]
 dest[ids]=(1-u)*sample[:,0]+u*(1-v)*sample[:,1]+u*v*sample[:,2];group[ids]=i
 arrival[ids]=.63+.028*i+rng.uniform(0,.055,len(ids))
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
# Preserve source motion early. Gradually bend the existing path toward the actual
# receiver and taper the spiral as it reaches its assigned surface.
P=[];visibility=[]
for k,t in enumerate(np.linspace(0,1,len(F))):
 start=np.maximum(release+.12,.34);q=smooth((t-start)/(arrival-start))
 angle=3.6*q+F[0,:,1]*2
 swirl=np.stack((np.zeros(N),.30*np.sin(angle),.48*np.cos(angle)),axis=1)*np.sin(np.pi*q)[:,None]
 P.append((F[k]*(1-q[:,None])+dest*q[:,None]+swirl).astype(np.float32))
 visibility.append((A[k]*(1-smooth((t-arrival+.025)/.055))).astype(np.float32))
P=np.array(P);V=np.array(visibility);np.savez_compressed('receiver-cache.npz',positions=P,visibility=V,target=dest,group=group,arrival=arrival)
# Replace positions and activation in the existing 12 cohorts; maintain IDs,
# source-extracted fragments, shader-independent solid erosion, and volume density.
for layer in range(3):
 ids=np.where(L==layer)[0];ids=ids[np.argsort(release[ids])]
 for cohort,ix in enumerate(np.array_split(ids,4)):
  o=sc.objects['FX layer %d cohort %d'%(layer,cohort)]
  for k,pts in enumerate(P[:,ix]):o.data.shape_keys.key_blocks['Cache %02d'%k].data.foreach_set('co',pts.ravel())
  n=o.modifiers[0].node_group.nodes
  mul=next(x for x in n if x.bl_idname=='ShaderNodeMath')
  vol=next((x for x in n if x.bl_idname=='GeometryNodePointsToVolume'),None)
  r=vol.inputs['Radius'].links[0].from_node if vol else None
  for k in range(len(P)):
   f=1+k*5;val=float(V[k,ix].mean());mul.inputs[1].default_value=val;mul.inputs[1].keyframe_insert('default_value',frame=f)
   if r:r.inputs[0].default_value=val;r.inputs[0].keyframe_insert('default_value',frame=f)
# Geometry grows with measured arrival fractions, not an unrelated animation.
for i,o in enumerate(leaves):
 ids=np.where(group==i)[0]
 for k,t in enumerate(np.linspace(0,1,len(P))):
  deposited=float(np.mean(t>=arrival[ids]));s=max(.001,deposited**.5)
  o.scale=(s,s,s);o.keyframe_insert('scale',frame=1+k*5)
# Environment reveal is staged with lighting; no visibility cuts or 2D overlay.
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,power,size,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=col;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target)
 for f,v in [(1,0),(31,0),(61,.20),(81,.65),(101,1),(121,1)]:d.energy=power*v;d.keyframe_insert('energy',frame=f)
 return o
area('Gallery grazing wall wash',(3.3,-1.3,2.8),(4,1,.9),420,2.4,(1,.79,.52))
area('Gallery cool separation',(6,-1,1.9),(4,.6,1.1),250,2.3,(.66,.82,1))
area('Gallery sculpture key',(3.1,-2,3.1),(4,.6,1.2),450,2.3,(1,.91,.74))
# The camera tracks the journey, ending with a composed view of the receiving
# space. We choose meaningful composition over all outlier coverage.
cam.animation_data_clear();cam.data.animation_data_clear()
poses=[(1,(.7,-4.8,1.2),(0,0,0),52),(31,(1.0,-5.3,1.35),(.6,.2,.15),47),(61,(2.0,-6.8,1.85),(2,.45,.65),38),(81,(3.3,-6.4,1.8),(3.25,.65,1.05),39),(101,(4.6,-5.7,2.0),(4,.65,1.1),43),(121,(5.0,-5.5,2.0),(4,.65,1.15),44)]
for f,loc,target,lens in poses:
 cam.location=loc;aim(cam,target);cam.data.lens=lens
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
# World-space counts and projected visibility; target assignment not proof of material conservation.
stats=[]
for k,t in enumerate(np.linspace(0,1,len(P))):
 f=1+k*5;sc.frame_set(f);bpy.context.view_layer.update();live=V[k]>.5;pts=P[k,live]
 if len(pts):
  p=np.array([tuple(world_to_camera_view(sc,cam,Vector(x))) for x in pts]);coverage=float(((p[:,:2]>=0)&(p[:,:2]<=1)&(p[:,2,None]>0)).all(axis=1).mean())
 else:coverage=None
 stats.append({'frame':f,'deposited_count':int(np.sum(t>=arrival)),'active_count':int(live.sum()),'center_coverage':coverage,'leaf_scales':[float(o.scale.x) for o in leaves]})
sc.frame_set(1);sc.render.resolution_x=640;sc.render.resolution_y=360;sc.cycles.samples=8;sc.cycles.volume_bounces=1
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'receiver-master.blend'))
times={}
for f in [41,61,81,101,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('receiver-%03d.png'%f));st=time.perf_counter();bpy.ops.render.render(write_still=True);times[str(f)]=time.perf_counter()-st
# Sample actual raster output; descriptive indicators, not aesthetics scores.
def visual(path):
 im=bpy.data.images.load(str(path),check_existing=False);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);y=a[:,:,:3]@np.array([.2126,.7152,.0722])
 mask=y>.035
 return {'bright_fraction':float(mask.mean()),'mean_luminance':float(y.mean()),'p90_luminance':float(np.quantile(y,.9))}
compare={}
for f in [41,61,121]:
 compare[str(f)]={'prior':visual(R.parent/'14-Closed-Erosion'/'evidence'/('cinematic-%03d.png'%f)),'receiver':visual(R/'evidence'/('receiver-%03d.png'%f))}
metrics={'points':N,'receiver_leaves':len(leaves),'endpoint_rms':float(np.sqrt(np.mean((P[-1]-dest)**2))),'deposited_final':stats[-1]['deposited_count'],'states':stats,'image_comparison':compare,'render_seconds':times,'resolution':[640,360],'samples':8,'scope':'art-directed paths, matched receiver surfaces, geometry growth driven by arrivals; no collision, mass conservation or continuous playback validation; raster luminance is descriptive, not artistic score'}
(R/'metrics.json').write_text(json.dumps(metrics,indent=2))
print('RECEIVER_READY',json.dumps({k:v for k,v in metrics.items() if k!='states'}),flush=True)
