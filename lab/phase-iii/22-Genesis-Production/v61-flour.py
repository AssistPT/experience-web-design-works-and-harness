import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v5-refined.blend'));s=bpy.context.scene
old=s.objects['Flour mound'];old.hide_render=True
with bpy.data.libraries.load(str(R/'genesis-opening-v6.blend'),link=False) as (src,dst):
 dst.objects=['Flour mound','V6 / flour surface agglomerates']
for o in dst.objects:
 if o is None:raise RuntimeError('missing flour source')
 s.collection.objects.link(o);o.name='V61 / '+('flour agglomerates' if 'agglomerates' in o.name else 'flour mound')
 o.hide_render=False
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v5-flour-only.blend'))
print('FLOUR_ONLY_MASTER_SAVED',flush=True)
# No recomposition or promotion; crop just flour area from locked panoramic camera for validation.
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.79;s.render.border_max_x=.99;s.render.border_min_y=.12;s.render.border_max_y=.77
s.render.filepath=str(R/'evidence/v61-flour-crop.png');bpy.ops.render.render(write_still=True)
print('FLOUR_CROP_DONE',flush=True)
