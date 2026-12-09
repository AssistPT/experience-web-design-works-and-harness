import bpy, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'bread-casting-refined.blend'))
sc=bpy.context.scene;cam=sc.camera;obj=sc.objects['Bread 007 / source scan']
cam.location=(.075,-.20,.155)
target=Vector((.003,0,.043))
direction=(target-cam.location).normalized()
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
cam.data.lens=90
inv=obj.matrix_world.inverted()
hit,point,_,_=obj.ray_cast(inv@cam.location,(inv.to_3x3()@direction).normalized())
assert hit,'focus ray missed bread'
focus=obj.matrix_world@point
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(focus-cam.location).length;cam.data.dof.aperture_fstop=14
sc.cycles.samples=20
sc.render.filepath=str(root/'evidence'/'macro-refined.png')
bpy.ops.render.render(write_still=True)
(root/'focus-review.json').write_text(json.dumps({'surface_ray_hit':True,'focus_distance_m':cam.data.dof.focus_distance,'focus_point_m':list(focus),'fstop':14,'lens_mm':90,'note':'focus calculated from actual source mesh surface; no new texture detail'},indent=2))
print('MACRO_READY',flush=True)
