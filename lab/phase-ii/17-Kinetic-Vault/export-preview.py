import bpy,numpy as np,json,math,os
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'vault-master.blend'))
sc=bpy.context.scene;cam=sc.camera
out=R/'preview'/'public'/'assets';out.mkdir(parents=True,exist_ok=True)
# Export actual geometry, including vault morph targets. Static material proxies
# preserve color class only, NOT Cycles lighting, volume or procedural materials.
sc.frame_set(121);bpy.context.view_layer.update()
objs=[o for o in sc.objects if o.name.startswith(('Deploying vault','Matter receiver / leaf','Receiving niche /','Continuous gallery floor'))]
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
 o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.export_scene.gltf(filepath=str(out/'vault.glb'),export_format='GLB',use_selection=True,export_animations=False,export_morph=True,export_materials='EXPORT')
# Cache original shape erosion as 13 actual evaluated mesh snapshots, using a
# single material proxy; discrete topology changes are acknowledged.
bread=sc.objects['Bread 007 / source scan']
# Export separate GLBs with two surface material classes; baked evaluated mesh.
for f in range(1,72,10):
 sc.frame_set(f);deps=bpy.context.evaluated_depsgraph_get();ev=bread.evaluated_get(deps);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=deps)
 if not len(me.vertices):bpy.data.meshes.remove(me);continue
 o=bpy.data.objects.new('Eroded source',me);sc.collection.objects.link(o);o.matrix_world=bread.matrix_world
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.gltf(filepath=str(out/('bread-%03d.glb'%f)),export_format='GLB',use_selection=True,export_animations=False,export_materials='EXPORT')
 bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(me)
# Full per-frame camera/leaf/panel animation evaluated from original curves.
def curve(owner,path,index=0):
 ad=owner.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
 return next(c for c in bag.fcurves if c.data_path==path and c.array_index==index)
lc=[curve(cam,'location',i) for i in range(3)];rc=[curve(cam,'rotation_euler',i) for i in range(3)];fc=curve(cam.data,'lens')
from mathutils import Euler
def gl(v):return [v[0],v[2],-v[1]]
panels=sorted([o for o in objs if o.name.startswith('Deploying vault')],key=lambda o:o.name);leaves=sorted([o for o in objs if o.name.startswith('Matter receiver')],key=lambda o:o.name)
pc=[curve(o.data.shape_keys,'key_blocks["Deployed"].value') for o in panels];ls=[curve(o,'scale') for o in leaves]
rows=[]
for f in range(1,122):
 loc=Vector([c.evaluate(f) for c in lc]);q=Euler([c.evaluate(f) for c in rc],cam.rotation_mode).to_quaternion();forward=q@Vector((0,0,-1));up=q@Vector((0,1,0));fov=2*math.atan(cam.data.sensor_width/(2*fc.evaluate(f))*sc.render.resolution_y/sc.render.resolution_x)
 rows.append({'position':gl(loc),'target':gl(loc+forward),'up':gl(up),'fov':math.degrees(fov),'panels':[c.evaluate(f) for c in pc],'leaves':[c.evaluate(f) for c in ls]})
C=np.load(R.parent/'15-Matter-Receiver'/'receiver-cache.npz');P=C['positions'][:,:,[0,2,1]].copy();P[:,:,2]*=-1;V=C['visibility'].astype(np.float32)
P.astype(np.float32).tofile(out/'positions.f32');V.tofile(out/'visibility.f32')
(out/'motion.json').write_text(json.dumps({'frames':rows,'panelNames':[o.name for o in panels],'leafNames':[o.name for o in leaves],'points':P.shape[1],'cacheFrames':P.shape[0],'breadFrames':[int(p.stem.split('-')[1]) for p in sorted(out.glob('bread-*.glb'))],'scope':'geometry and motion preview; discrete source erosion snapshots; no Cycles volume, procedural shading, contact lights or full visual parity'}))
print('PREVIEW_ASSETS_READY',flush=True)
