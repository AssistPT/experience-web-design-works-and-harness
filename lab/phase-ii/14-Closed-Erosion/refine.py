import bpy,bmesh,numpy as np,math,json,os
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'closed-erosion.blend'))
sc=bpy.context.scene;bread=sc.objects['Bread 007 / source scan'];cut=sc.objects['Erosion volume / animated solid tool']
crumb=bpy.data.materials['Crumb / porous interior']
# Preserve the erosion timing, reduce repeated waves and use multiscale noise.
# This changes the front by a small amount relative to the cached release field;
# synchronisation is approximate and explicitly measured later.
for v in cut.data.vertices:
 x,y,z=v.co
 if x<-3:continue
 v.co.x=-.75-.032*math.sin(y*17+z*12)-.013*math.sin(z*39)+.075*noise(Vector((4.2,y*9,z*9)))+.028*noise(Vector((2.3,y*32,z*32)))+.008*noise(Vector((7.1,y*100,z*100)))
cut.data.update()
# Less contrasting, irregular pores: deform coordinates before Voronoi sampling.
n=crumb.node_tree.nodes;l=crumb.node_tree.links
tc=next(x for x in n if x.type=='TEX_COORD');voro=[x for x in n if x.type=='TEX_VORONOI']
ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=14;ns.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],ns.inputs['Vector'])
scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.065;l.new(ns.outputs['Color'],scale.inputs[0])
add=n.new('ShaderNodeVectorMath');add.operation='ADD';l.new(tc.outputs['Object'],add.inputs[0]);l.new(scale.outputs[0],add.inputs[1])
for node in voro:l.new(add.outputs[0],node.inputs['Vector'])
ramp=next(x for x in n if x.type=='VALTORGB')
for e,c in zip(ramp.color_ramp.elements,[(.20,.12,.055,1),(.49,.34,.17,1),(.77,.62,.40,1)]):e.color=c
# Derive four closed shard prototypes from actual source scan, using local
# intersections centered on positions sampled from the coarse particle layer.
C=np.load(R.parent/'13-Particle-Stack'/'particle-cache.npz')
F=C['positions'];A=C['visibility'];L=C['layer'];release=C['release']
ids=np.where(L==2)[0];ids=ids[np.argsort(release[ids])]
shards=[]
for j,ix in enumerate(np.array_split(ids,4)):
 pos=Vector(F[0,ix[len(ix)//2]])
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.055,location=pos)
 tool=bpy.context.object;tool.scale=(1.15,.76,.88);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 tool.data.materials.append(bread.data.materials[0]);tool.data.materials.append(crumb)
 for p in tool.data.polygons:p.material_index=1
 ob=bread.copy();ob.data=bread.data.copy();sc.collection.objects.link(ob)
 for mod in list(ob.modifiers):ob.modifiers.remove(mod)
 mod=ob.modifiers.new('Source patch closed intersection','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=tool;mod.material_mode='TRANSFER'
 bpy.context.view_layer.update();ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
 me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get())
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.objects.remove(tool,do_unlink=True)
 assert len(me.vertices)>10
 coords=np.array([tuple(v.co) for v in me.vertices]);center=coords.mean(0);extent=np.linalg.norm(coords-center,axis=1).max()
 for v,p in zip(me.vertices,(coords-center)/extent):v.co=p
 me.update();bm=bmesh.new();bm.from_mesh(me);non=sum(not e.is_manifold for e in bm.edges);bm.free()
 assert non==0,non
 shard=bpy.data.objects.new('Extracted crust and crumb prototype %d'%j,me);sc.collection.objects.link(shard);shard.hide_render=True;shard.hide_set(True)
 shards.append({'prototype':j,'source_particle':int(ix[len(ix)//2]),'faces':len(me.polygons),'nonmanifold_edges':non,'cap_faces':sum(p.material_index==1 for p in me.polygons)})
 cohort=sc.objects['FX layer 2 cohort %d'%j];g=cohort.modifiers[0].node_group;n=g.nodes;l=g.links;ins=next(x for x in n if x.bl_idname=='GeometryNodeInstanceOnPoints')
 obj=n.new('GeometryNodeObjectInfo');obj.inputs['Object'].default_value=shard
 l.new(obj.outputs['Geometry'],ins.inputs['Instance'])
# Restore previous particle layers. Keep volumetric effect affordable.
for o in sc.objects:
 if not o.name.startswith('FX layer'):continue
 o.hide_render=False
 for node in o.modifiers[0].node_group.nodes:
  if node.bl_idname=='GeometryNodePointsToVolume':
   node.inputs['Voxel Size'].default_value=.085;node.inputs['Density'].default_value=.12
vm=bpy.data.materials['Reconstructed flour aerosol']
v=next(x for x in vm.node_tree.nodes if x.type=='PRINCIPLED_VOLUME');v.inputs['Density'].default_value=.34;v.inputs['Color'].default_value=(.72,.63,.48,1)
sc.objects['Backlight'].data.color=(1,.86,.65);sc.objects['Cool fill'].data.energy=85
# Camera framing follows bounding extents of active particles and remaining source.
cam=sc.camera
for k in range(len(F)):
 f=1+k*5;t=k/(len(F)-1);live=F[k,A[k]>.5]
 source=F[0] if t<.66 else np.empty((0,3))
 allp=np.concatenate([live,source],axis=0)
 if not len(allp):allp=F[0]
 lo=allp.min(0);hi=allp.max(0);center=(lo+hi)/2
 q=max(0,(t-.25)/.75)
 target=Vector(center);cam.location=target+Vector((1.45*(1-q)+.5,-5.2,1.45))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=48
 # Expand frame until all cached sample centers have margin.
 for _ in range(25):
  bpy.context.view_layer.update()
  pts=np.array([tuple(world_to_camera_view(sc,cam,Vector(x))) for x in [lo,hi]+[np.array([x,y,z]) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]]])
  if ((pts[:,:2]>=.07)&(pts[:,:2]<=.93)).all():break
  cam.data.lens*=.94
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
# Verify output topology and framing at cache times.
metrics=[]
for k in range(len(F)):
 f=1+k*5;sc.frame_set(f);bpy.context.view_layer.update()
 ev=bread.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);non=sum(not e.is_manifold for e in bm.edges);vol=abs(bm.calc_volume()) if len(bm.faces) else 0;bm.free();ev.to_mesh_clear()
 live=F[k,A[k]>.5]
 if len(live):
  p=np.array([tuple(world_to_camera_view(sc,cam,Vector(x))) for x in live]);frac=float(((p[:,0]>=0)&(p[:,0]<=1)&(p[:,1]>=0)&(p[:,1]<=1)&(p[:,2]>0)).mean())
 else:frac=None
 metrics.append({'frame':f,'nonmanifold_edges':non,'volume_abs':vol,'active_centers_in_frame':frac})
(R/'refinement-metrics.json').write_text(json.dumps({'shards':shards,'states':metrics,'scope':'25 sampled cache states, centers only; changed erosion profile and old cache approximately synchronised; four repeated prototypes, no physical fracture or collision solver'},indent=2))
sc.frame_set(41);sc.render.resolution_x=640;sc.render.resolution_y=360;sc.cycles.samples=8;sc.cycles.volume_bounces=1
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'erosion-refined.blend'))
for f in [1,41,61,91,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('refined-%03d.png'%f));bpy.ops.render.render(write_still=True)
print('REFINEMENT_READY',flush=True)
