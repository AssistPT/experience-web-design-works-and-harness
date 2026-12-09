import bpy,numpy as np,json,os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'erosion-refined.blend'))
sc=bpy.context.scene;cam=sc.camera
C=np.load(R.parent/'13-Particle-Stack'/'particle-cache.npz');F=C['positions'];A=C['visibility']
cam.animation_data_clear();cam.data.animation_data_clear()
key=sc.objects['Raking key'];rim=sc.objects['Backlight'];fill=sc.objects['Cool fill']
# Follow the visually meaningful central 96% of points, not remote outliers.
for k in range(len(F)):
 f=1+k*5;t=k/(len(F)-1);sc.frame_set(f);live=F[k,A[k]>.5]
 if len(live):
  lo,hi=np.quantile(live,[.02,.98],axis=0)
  if t<.65:lo=np.minimum(lo,F[0].min(0));hi=np.maximum(hi,F[0].max(0))
 else:lo=F[0].min(0);hi=F[0].max(0)
 target=Vector((lo+hi)/2);q=max(0,(t-.25)/.75)
 cam.location=target+Vector((1.65*(1-q)+.8,-4.4,1.10))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=54
 corners=[Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]]
 # Test projected points rather than reducing focal length indefinitely.
 for j in range(30):
  bpy.context.view_layer.update()
  p=np.array([tuple(world_to_camera_view(sc,cam,v)) for v in corners])
  if ((p[:,:2]>=.035)&(p[:,:2]<=.965)).all():break
  cam.data.lens*=.95
 for attr in ['location','rotation_euler']:cam.keyframe_insert(attr,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
 for light,offset,power in [(key,(-2.3,-3.1,2.4),105),(rim,(1.2,2.2,1.9),670),(fill,(2,-2,.3),35)]:
  light.location=target+Vector(offset);light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
  light.data.energy=power
  for attr in ['location','rotation_euler']:light.keyframe_insert(attr,frame=f)
  light.data.keyframe_insert('energy',frame=f)
rim.data.color=(1,.84,.59);fill.data.color=(.75,.86,1)
m=bpy.data.materials['Crumb / porous interior'];r=next(n for n in m.node_tree.nodes if n.type=='VALTORGB')
for e,c in zip(r.color_ramp.elements,[(.15,.075,.028,1),(.40,.23,.095,1),(.64,.45,.24,1)]):e.color=c
stats=[]
for k in range(len(F)):
 sc.frame_set(1+k*5);live=F[k,A[k]>.5]
 if len(live):
  p=np.array([tuple(world_to_camera_view(sc,cam,Vector(x))) for x in live]);stats.append({'frame':1+k*5,'inside':float(((p[:,0]>=0)&(p[:,0]<=1)&(p[:,1]>=0)&(p[:,1]<=1)&(p[:,2]>0)).mean())})
sc.frame_set(1);sc.render.resolution_x=640;sc.render.resolution_y=360;sc.cycles.samples=8
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'erosion-cinematic.blend'))
for f in [41,61,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('cinematic-%03d.png'%f));bpy.ops.render.render(write_still=True)
(R/'cinematic-metrics.json').write_text(json.dumps({'frames':[41,61,121],'active_center_projection':stats,'min_fraction':min(x['inside'] for x in stats),'scope':'keyframed camera and following lights, percentile bounds, sample centers only; three stills not continuous review'},indent=2))
print('CINEMATIC_READY',flush=True)
