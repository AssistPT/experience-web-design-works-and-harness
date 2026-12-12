import bpy, math
from pathlib import Path
from mathutils import Vector
out=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(out/'R04-study.blend'))
sc=bpy.context.scene;sc.frame_set(145)
cam=sc.camera;cam.animation_data_clear();cam.data.animation_data_clear()
sc.render.resolution_x=960;sc.render.resolution_y=540;sc.render.resolution_percentage=100;sc.cycles.samples=18
sc.view_settings.exposure=-.35
key=bpy.data.objects.get('Key');fill=bpy.data.objects.get('Fill');rim=bpy.data.objects.get('Rim')
def aim(o,t):o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
for i in range(1,4):
 hero=bpy.data.objects['Hero%02d'%i];t=hero.matrix_world.translation.copy()
 cam.location=t+Vector((.85,-4.6,2.6));aim(cam,t);cam.data.lens=60;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=10;cam.data.dof.focus_distance=(cam.location-t).length
 for ob,delta in [(key,(-3,-3,5)),(fill,(3,-1,4)),(rim,(1,4,4))]:
  ob.location=t+Vector(delta);aim(ob,t)
 key.data.energy=1400;fill.data.energy=90;rim.data.energy=700
 sc.render.filepath=str(out/'lookdev'/('detail-%02d.png'%i));bpy.ops.render.render(write_still=True);print('DETAIL_DONE',i,flush=True)
