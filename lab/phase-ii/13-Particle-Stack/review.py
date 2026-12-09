import bpy, json, numpy as np
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'particle-lookdev.blend'))
sc=bpy.context.scene
C=np.load(R/'particle-cache.npz');F=C['positions'];A=C['visibility'];L=C['layer']
# Exact cached-state projection checks, no claim of a swept-frustum guarantee.
results=[]
for k in range(len(F)):
 f=1+5*k;sc.frame_set(f);bpy.context.view_layer.update()
 live=F[k,A[k]>.5]
 if len(live):
  p=np.array([tuple(world_to_camera_view(sc,sc.camera,Vector(x))) for x in live])
  inside=(p[:,0]>=0)&(p[:,0]<=1)&(p[:,1]>=0)&(p[:,1]<=1)&(p[:,2]>0)
  frac=float(inside.mean())
 else:frac=1.
 results.append({'frame':f,'active_samples':len(live),'inside_frame_fraction':frac})
# Render a sampled animatic with the same final material and volume settings.
(R/'animatic').mkdir(exist_ok=True)
sc.render.resolution_x=384;sc.render.resolution_y=216;sc.cycles.samples=4
sc.cycles.use_denoising=True
for f in range(1,122,15):
 sc.frame_set(f);sc.render.filepath=str(R/'animatic'/('frame-%03d.png'%f));bpy.ops.render.render(write_still=True)
(R/'animatic-review.json').write_text(json.dumps({'rendered_frames':list(range(1,122,15)),'resolution':[384,216],'projection_samples':results,'min_inside_fraction':min(x['inside_frame_fraction'] for x in results),'scope':'sampled preview, not continuous 30fps playback; projection uses cached center positions and individual visibility, rendered cohort activation is approximate'},indent=2))
print('ANIMATIC_READY',flush=True)
