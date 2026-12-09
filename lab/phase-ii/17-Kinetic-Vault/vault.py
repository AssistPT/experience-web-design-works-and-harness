import bpy,numpy as np,math,json,os,time,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R);(R/'evidence').mkdir(exist_ok=True)
B=R.parent/'16-Receiver-Gates'
bpy.ops.wm.open_mainfile(filepath=str(B/'receiver-art.blend'))
sc=bpy.context.scene;cam=sc.camera
C=np.load(R.parent/'15-Matter-Receiver'/'receiver-cache.npz');P=C['positions'];V=C['visibility'];arrival=C['arrival'];target=C['target'];group=C['group']
mineral=bpy.data.materials['Honed basalt / tactile microfinish'];bronze=bpy.data.materials['Brushed bronze']
# Real closed panels, each with an authored folded and deployed mesh. The
# underlying receiver, original leaf surfaces, camera and particle cache are untouched.
# Recess side panels unfold toward the visitor, progressively changing the spatial enclosure.
for name in ['Overhead canopy','Overhead luminous inset','Raised exhibition base','Exhibition inlay']:
 sc.objects[name].hide_render=True
metal=bronze.copy();metal.name='Vault edge / aged bronze'
m=metal.node_tree.nodes.get('Principled BSDF');m.inputs['Metallic'].default_value=.65
def pos(side,u,v,open,th=0):
 # Narrow folds unfold into asymmetric curved architectural wings.
 z=-1.10+4.42*v
 x=4+side*(1.27+(1.15+.32*math.sin(math.pi*v))*u +open*(.24*u-.60*u*max(0,(v-.63)/.37)**2))
 y=1.03-.065*u-open*(2.45*u**1.5+side*.10*u*math.sin(math.pi*v))
 return (x,y+th,z+open*.13*math.sin(math.pi*u)*math.sin(math.pi*v))
def mesh(name,base,final,faces,mats,indices=None):
 me=bpy.data.meshes.new(name);me.from_pydata(base,[],faces);me.update()
 for m in mats:me.materials.append(m)
 if indices:
  for p,idx in zip(me.polygons,indices):p.material_index=idx
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);non=sum(not e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 assert non==0,(name,non)
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
 for p in me.polygons:p.use_smooth=True
 o.shape_key_add(name='Folded');k=o.shape_key_add(name='Deployed');k.data.foreach_set('co',np.array(final,np.float32).ravel())
 return o,k,non
panels=[];NU=36;NV=20
for side in [-1,1]:
 for band in range(3):
  v0=band/3+.008;v1=(band+1)/3-.008
  def points(open):
   return [pos(side,i/NU,v0+(v1-v0)*j/NV,open,th) for th in [0,.085] for j in range(NV+1) for i in range(NU+1)]
  a=points(0);b=points(1);S=(NU+1)*(NV+1)
  def ix(k,j,i):return k*S+j*(NU+1)+i
  faces=[];ind=[]
  for k in range(2):
   for j in range(NV):
    for i in range(NU):faces.append((ix(k,j,i),ix(k,j,i+1),ix(k,j+1,i+1),ix(k,j+1,i)));ind.append(0)
  for j in [0,NV]:
   for i in range(NU):faces.append((ix(0,j,i),ix(0,j,i+1),ix(1,j,i+1),ix(1,j,i)));ind.append(1)
  for i in [0,NU]:
   for j in range(NV):faces.append((ix(0,j,i),ix(0,j+1,i),ix(1,j+1,i),ix(1,j,i)));ind.append(1)
  o,k,non=mesh('Deploying vault %s %d'%(side,band),a,b,faces,[mineral,metal],ind)
  # Delay each band by assigned deposition: no unrelated timeline switch.
  ids=np.where((group>=band*3)&(group<min(10,band*3+4)))[0]
  for f in range(1,122,5):
   t=(f-1)/120;dep=float(np.mean(t>=arrival[ids]))
   k.value=dep*dep*(3-2*dep);k.keyframe_insert('value',frame=f)
  panels.append((o,k,float(np.max(np.linalg.norm(np.array(b)-np.array(a),axis=1)))))
# Curved continuous floor with shallow inlaid tracks. Track light grows with arrivals.
def rail(name,pts,material,radius):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 ob=bpy.data.objects.new(name,cu);sc.collection.objects.link(ob);cu.materials.append(material)
 return ob,cu
amber=bpy.data.materials['Amber reveal / inset'].copy();amber.name='Contact traces / amber'
p=amber.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Strength'].default_value=.65
p.inputs['Base Color'].default_value=(.32,.16,.055,1)
for side in [-1,1]:
 pts=[(4+side*(1.38+.72*u),.94-2.7*u,-1.144) for u in np.linspace(0,1,65)]
 ob,cu=rail('Depositional floor trace %s'%side,pts,amber,.015)
 for f in range(1,122,5):
  t=(f-1)/120;cu.bevel_factor_end=float(np.mean(t>=arrival));cu.keyframe_insert('bevel_factor_end',frame=f)
# Actual assigned endpoint contact markers, linked to existing target points.
# Small sampled set; light pulses are authored visual response, not collision physics.
pulse=bpy.data.materials.new('Contact impulse / warm');pulse.use_nodes=True
pp=pulse.node_tree.nodes.get('Principled BSDF');pp.inputs['Base Color'].default_value=(.8,.42,.12,1);pp.inputs['Emission Color'].default_value=(1,.48,.12,1);pp.inputs['Emission Strength'].default_value=2
rng=np.random.default_rng(22);ids=np.sort(rng.choice(len(arrival),48,replace=False))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.016);proto=bpy.context.object;proto.name='Contact impulse prototype';proto.data.materials.append(pulse);proto.hide_render=True
for i in ids:
 ob=proto.copy();ob.data=proto.data;sc.collection.objects.link(ob);ob.name='Surface contact %05d'%i;ob.location=target[i];ob.hide_render=False
 f=1+int(round(arrival[i]*120))
 for fr,s in [(1,.001),(max(1,f-1),.001),(f,1),(min(121,f+5),.001),(121,.001)]:
  ob.scale=(s,)*3;ob.keyframe_insert('scale',frame=fr)
# Separate architectural lighting from leaf key and source FX. Late grazing
# light makes moving wings readable, without exposing them in the macro shot.
co=bpy.data.collections.new('Vault light receivers');sc.collection.children.link(co)
for o,k,d in panels:co.objects.link(o)
def lamp(name,loc,targ,power,col):
 d=bpy.data.lights.new(name,'AREA');d.size=2.4;d.color=col;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(targ)-o.location).to_track_quat('-Z','Y').to_euler();o.light_linking.receiver_collection=co
 for f in range(1,122,5):
  t=(f-1)/120;d.energy=power*float(np.mean(t>=arrival))**1.4;d.keyframe_insert('energy',frame=f)
lamp('Vault cool grazing light',(1.9,-2.2,2.5),(2.6,.2,1.5),170,(.64,.79,1))
lamp('Vault warm grazing light',(6.1,-2.0,2.8),(5.4,.2,1.5),185,(1,.76,.47))
# Check actual panel displacement and mesh topology. Final panel occlusion check
# uses rays from camera to original leaf vertices; only new panels tested.
sc.frame_set(121);bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get();vv=[];ff=[]
for o,k,d in panels:
 ev=o.evaluated_get(deps);me=ev.to_mesh();off=len(vv);vv.extend([ev.matrix_world@v.co for v in me.vertices]);ff.extend([tuple(off+i for i in p.vertices) for p in me.polygons]);ev.to_mesh_clear()
tree=BVHTree.FromPolygons(vv,ff,all_triangles=False)
leaves=[sc.objects['Matter receiver / leaf %02d'%i] for i in range(10)]
hits=0;count=0
for o in leaves:
 for v in list(o.data.vertices)[::3]:
  p=o.matrix_world@v.co;d=p-cam.location
  hit=tree.ray_cast(cam.location,d.normalized(),max(0,d.length-.005))
  count+=1;hits+=hit[0] is not None
# Sample animation states by key curves without repeated full scene evaluation.
stats=[]
for f in range(1,122):
 vals=[]
 for o,k,d in panels:
  owner=o.data.shape_keys;ad=owner.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
  fc=next(c for c in bag.fcurves if c.data_path.endswith('.value'))
  vals.append(float(fc.evaluate(f)))
 stats.append({'frame':f,'deployment':vals,'arrived':int(np.sum((f-1)/120>=arrival))})
metrics={'panels':len(panels),'closed_panel_meshes':len(panels),'max_displacement_scene_units':max(d for o,k,d in panels),'per_panel_displacement':[d for o,k,d in panels],'deployment_start':stats[0]['deployment'],'deployment_end':stats[-1]['deployment'],'leaf_rays':count,'leaf_rays_blocked_by_new_panels':hits,'contact_markers':len(ids),'original_cache_and_camera_unchanged':True,'states':stats,'scope':'authored deformation and endpoint response; no collisions, physical coupling or continuous occlusion claim; prior center coverage remains applicable only to projection, not visibility'}
(R/'architecture-metrics.json').write_text(json.dumps(metrics,indent=2));print('ARCH_METRICS',json.dumps({k:v for k,v in metrics.items() if k!='states'}),flush=True)
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'vault-master.blend'))
times={}
for f in [41,81,101,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('vault-%03d.png'%f));st=time.perf_counter();bpy.ops.render.render(write_still=True);times[str(f)]=time.perf_counter()-st
(R/'render-times.json').write_text(json.dumps(times,indent=2))
print('VAULT_READY',flush=True)
