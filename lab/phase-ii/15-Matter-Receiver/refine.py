import bpy, numpy as np, json, os, time
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'receiver-master.blend'))
sc=bpy.context.scene;cam=sc.camera
# Isolate the three traveling FX lights from the static set.
fx=bpy.data.collections.new('FX illumination receivers');sc.collection.children.link(fx)
for o in sc.objects:
 if o.name.startswith(('FX layer','Bread 007')):fx.objects.link(o)
for name in ['Raking key','Backlight','Cool fill']:sc.objects[name].light_linking.receiver_collection=fx
# Conceal the architecture with actual light cues, not image fades.
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.035
for name in ['Gallery grazing wall wash','Gallery cool separation','Gallery sculpture key']:
 d=sc.objects[name].data
 peak={'Gallery grazing wall wash':320,'Gallery cool separation':210,'Gallery sculpture key':500}[name]
 for f,v in [(1,0),(41,0),(61,.035),(81,.40),(101,1),(121,1)]:
  d.energy=peak*v;d.keyframe_insert('energy',frame=f)
m=bpy.data.materials['Amber reveal / inset'];p=m.node_tree.nodes.get('Principled BSDF')
for f,v in [(1,0),(41,0),(61,.15),(81,.7),(101,1.4),(121,1.4)]:
 p.inputs['Emission Strength'].default_value=v;p.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
# Early shot preserves the source, final shot sees the entire receiving relief.
cam.animation_data_clear();cam.data.animation_data_clear()
poses=[(1,(.85,-4.2,1.05),(0,0,0),52),(31,(1.15,-4.9,1.25),(.55,0,.15),49),(41,(1.65,-5.0,1.25),(.85,.1,.18),47),(61,(2.5,-6.5,1.65),(1.9,.28,.55),39),(81,(3.5,-6.4,1.9),(3.5,.6,.85),40),(101,(4.45,-6.4,2.0),(4,.65,1.1),39),(121,(4.8,-6.5,2.1),(4,.65,1.1),39)]
for f,loc,target,lens in poses:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
sc.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'receiver-refined.blend'))
times={}
for f in [41,61,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('refined-%03d.png'%f));st=time.perf_counter();bpy.ops.render.render(write_still=True);times[str(f)]=time.perf_counter()-st
def pixels(path):
 im=bpy.data.images.load(str(path),check_existing=False);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);return a[:,:,:3]@np.array([.2126,.7152,.0722])
compare={}
for f in [41,61,121]:
 a=pixels(R/'evidence'/('receiver-%03d.png'%f));b=pixels(R/'evidence'/('refined-%03d.png'%f))
 compare[str(f)]={'initial_bright_fraction':float((a>.035).mean()),'refined_bright_fraction':float((b>.035).mean()),'initial_luminance':float(a.mean()),'refined_luminance':float(b.mean())}
(R/'refinement.json').write_text(json.dumps({'comparison':compare,'seconds':times,'method':'light linking, delayed architectural light, camera restaging; same particles and geometry','scope':'three sampled renders, not motion or artistic acceptance'},indent=2));print('REFINEMENT_READY',flush=True)
