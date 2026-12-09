import bpy,numpy as np,json,math,os,time
from pathlib import Path
from mathutils import Vector,Euler
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
B=R.parent/'15-Matter-Receiver'
bpy.ops.wm.open_mainfile(filepath=str(B/'receiver-refined.blend'))
sc=bpy.context.scene;cam=sc.camera
C=np.load(B/'receiver-cache.npz');P=C['positions'];V=C['visibility']
assert cam.data.type=='PERSP' and cam.data.sensor_fit in ('AUTO','HORIZONTAL') and abs(cam.data.shift_x)+abs(cam.data.shift_y)<1e-6
aspect=sc.render.resolution_x*sc.render.pixel_aspect_x/(sc.render.resolution_y*sc.render.pixel_aspect_y);sensor=cam.data.sensor_width
def curves(owner,path,n):
 bag=owner.animation_data.action.layers[0].strips[0].channelbag(owner.animation_data.action_slot)
 c={fc.array_index:fc for fc in bag.fcurves if fc.data_path==path}
 assert len(c)==n,(path,len(c))
 return [c[i] for i in range(n)]
locs=curves(cam,'location',3);rots=curves(cam,'rotation_euler',3);lensc=curves(cam.data,'lens',1)[0]
def values(f):
 return np.array([c.evaluate(f) for c in locs]),np.array([c.evaluate(f) for c in rots]),lensc.evaluate(f)
def pts(f):
 k=min(23,(f-1)//5);a=(f-1-k*5)/5
 return (P[k]*(1-a)+P[k+1]*a)[V[k]*(1-a)+V[k+1]*a>.5]
def projection(x,loc,rot,lens):
 M=np.array(Euler(tuple(rot),cam.rotation_mode).to_matrix())
 q=(x-loc)@M;z=-q[:,2]
 return .5+q[:,:2]/np.maximum(z[:,None],1e-9)*lens/sensor*np.array([1,aspect]),z
def fraction(x,loc,rot,lens,margin=0):
 if not len(x):return None
 p,z=projection(x,loc,rot,lens)
 return float(((p>=margin)&(p<=1-margin)&(z[:,None]>0)).all(axis=1).mean())
# Cross-check analytical projection against actual Blender camera at original key frames.
err=0.
for f in [41,81,101,121]:
 sc.frame_set(f);bpy.context.view_layer.update()
 loc,rot,lens=values(f)
 x=P[min(24,(f-1)//5),::120]
 expected=np.array([tuple(world_to_camera_view(sc,cam,Vector(a)))[:2] for a in x])
 actual,_=projection(x,loc,rot,lens)
 err=max(err,float(np.max(np.abs(expected-actual))))
assert err<.0001,err
print('PROJECTION_VALIDATED',err,flush=True)
original=[values(f) for f in range(1,122)]
live=[pts(f) for f in range(1,122)]
# Solve minimum horizontal/vertical camera shift and zoom within guarded
# composition. No geometry evaluation needed during the search.
offset=np.zeros((121,3));factor=np.ones(121)
for i,(loc,rot,lens) in enumerate(original):
 x=live[i];old=fraction(x,loc,rot,lens)
 if old is None or old>=.98:continue
 p,z=projection(x,loc,rot,lens)
 lo,hi=np.quantile(p,[.005,.995],axis=0)
 center=(lo+hi)/2
 shift=(center-.5)*np.array([sensor/lens,sensor/lens/aspect])*np.median(z)
 M=np.array(Euler(tuple(rot),cam.rotation_mode).to_matrix())
 offset[i]=M@np.array([shift[0],shift[1],0])
 for j in range(50):
  if fraction(x,loc+offset[i],rot,lens*factor[i],.025)>=.985:break
  factor[i]*=.98
ker=np.exp(-.5*(np.arange(-6,7)/2.5)**2);ker/=ker.sum()
for j in range(3):offset[:,j]=np.convolve(offset[:,j],ker,'same')
factor=np.convolve(np.pad(factor,(6,6),constant_values=1),ker,'valid')
rows=[];new=[]
for i,(loc,rot,lens) in enumerate(original):
 x=live[i];ll=lens*factor[i];loc2=loc+offset[i]
 for _ in range(60):
  c=fraction(x,loc2,rot,ll)
  if c is None or c>=.975:break
  ll*=.99
 new.append((loc2,rot,ll))
 rows.append({'frame':i+1,'prior':fraction(x,loc,rot,lens),'coverage':fraction(x,loc2,rot,ll),'lens':ll,'translation':float(np.linalg.norm(offset[i]))})
cam.animation_data_clear();cam.data.animation_data_clear()
# Keyframe without scene.frame_set in loop: explicit frame argument.
for i,(loc,rot,lens) in enumerate(new):
 cam.location=loc;cam.rotation_euler=rot;cam.data.lens=lens
 cam.keyframe_insert('location',frame=i+1);cam.keyframe_insert('rotation_euler',frame=i+1);cam.data.keyframe_insert('lens',frame=i+1)
for owner in [cam,cam.data]:
 for fc in owner.animation_data.action.layers[0].strips[0].channelbag(owner.animation_data.action_slot).fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
locs=curves(cam,'location',3);rots=curves(cam,'rotation_euler',3);lensc=curves(cam.data,'lens',1)[0]
for i,row in enumerate(rows):row['verified']=fraction(live[i],*values(i+1))
# Cross-check actual evaluated scene and geometry at critical frames.
checks=[]
for f in [41,61,76,81,91,101,121]:
 sc.frame_set(f);bpy.context.view_layer.update();x=live[f-1][::17]
 if len(x):
  p,z=projection(x,*values(f));actual=np.array([tuple(world_to_camera_view(sc,cam,Vector(a)))[:2] for a in x])
  checks.append(float(np.max(np.abs(p-actual))))
assert max(checks)<.0001
sc.frame_set(121);bpy.context.view_layer.update()
leaves=[sc.objects['Matter receiver / leaf %02d'%i] for i in range(10)]
final=np.array([tuple(o.matrix_world@v.co) for o in leaves for v in o.data.vertices])
fc=fraction(final,*values(121))
mn=min(r['verified'] for r in rows if r['verified'] is not None)
metrics={'prior_min_121':min(r['prior'] for r in rows if r['prior'] is not None),'new_min_121':mn,'new_min_25':min(r['verified'] for r in rows[::5] if r['verified'] is not None),'final_relief_coverage':fc,'guardrail':.95,'passed':mn>=.95 and fc==1.,'projection_max_error':max([err]+checks),'scope':'all 121 integer frames; interpolated cache center/visibility, exact keyed camera curves cross-checked against Blender at 7 frames; not volume, occlusion, subframes or continuous playback','rows':rows}
(R/'camera-metrics.json').write_text(json.dumps(metrics,indent=2));print('CAMERA_METRICS',json.dumps({k:v for k,v in metrics.items() if k!='rows'}),flush=True)
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'receiver-camera.blend'))
for f in [76,81,91,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('camera-%03d.png'%f));bpy.ops.render.render(write_still=True)
print('CAMERA_READY',flush=True)
