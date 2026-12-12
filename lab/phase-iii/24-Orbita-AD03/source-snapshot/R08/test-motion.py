import bpy, math, time, sys
from pathlib import Path
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p/'R08-previs.blend'))
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=768;sc.render.resolution_y=432;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
sc.eevee.taa_render_samples=16
sc.frame_set(78);sc.render.filepath=str(p/'renders'/'eevee-test.jpg')
t=time.monotonic();bpy.ops.render.render(write_still=True);print('EEVEE_SECONDS',time.monotonic()-t,flush=True)
