import bpy, numpy as np,json,os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'receiver-refined.blend'))
sc=bpy.context.scene;C=np.load(R/'receiver-cache.npz');P=C['positions'];V=C['visibility'];arrival=C['arrival'];group=C['group'];leaves=[sc.objects['Matter receiver / leaf %02d'%i] for i in range(10)]
stats=[]
for k,t in enumerate(np.linspace(0,1,len(P))):
 f=1+k*5;sc.frame_set(f);bpy.context.view_layer.update();pts=P[k,V[k]>.5];fraction=None
 if len(pts):
  p=np.array([tuple(world_to_camera_view(sc,sc.camera,Vector(x))) for x in pts]);fraction=float(((p[:,:2]>=0)&(p[:,:2]<=1)&(p[:,2,None]>0)).all(axis=1).mean())
 err=max(abs(float(o.scale.x)-max(.001,float(np.mean(t>=arrival[group==i]))**.5)) for i,o in enumerate(leaves))
 stats.append({'frame':f,'coverage':fraction,'max_scale_error':err})
# Final relief vertices projected in actual camera, not an estimate from image brightness.
sc.frame_set(121);bpy.context.view_layer.update();pts=np.array([tuple(world_to_camera_view(sc,sc.camera,o.matrix_world@v.co)) for o in leaves for v in o.data.vertices]);inside=((pts[:,:2]>=0)&(pts[:,:2]<=1)&(pts[:,2,None]>0)).all(axis=1)
def y(path):
 im=bpy.data.images.load(str(path),check_existing=False);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);return a[:,:,:3]@np.array([.2126,.7152,.0722])
a=y(R/'evidence/receiver-041.png');b=y(R/'evidence/refined-041.png');roi=(slice(None),slice(int(a.shape[1]*.65),None))
d={'states':stats,'min_coverage':min(x['coverage'] for x in stats if x['coverage'] is not None),'max_arrival_scale_error':max(x['max_scale_error'] for x in stats),'final_relief_vertices_in_frame':float(inside.mean()),'final_relief_projected_bounds':{'min':pts[:,:2].min(0).tolist(),'max':pts[:,:2].max(0).tolist()},'early_right_roi_luma_before':float(a[roi].mean()),'early_right_roi_luma_after':float(b[roi].mean()),'roi_definition':'rightmost 35% of frame 41, includes wall and possible particles; camera changed; descriptive not isolated lighting test'}
(R/'validation.json').write_text(json.dumps(d,indent=2));print('VALIDATION',json.dumps({k:v for k,v in d.items() if k!='states'}),flush=True)
