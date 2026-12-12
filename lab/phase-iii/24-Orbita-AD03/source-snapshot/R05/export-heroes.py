import bpy, json
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'R04-R2'/'R04-study.blend'))
bpy.context.scene.frame_set(145)
for i in [2,1,3]:
 ob=bpy.data.objects[f'Hero{i:02}']
 children=list(ob.children_recursive)
 bpy.ops.object.select_all(action='DESELECT')
 ob.location=(0,0,0);ob.rotation_euler=(0,0,0);ob.scale=(1,1,1)
 ob.animation_data_clear();bpy.context.view_layer.update()
 ob.select_set(True)
 for child in children:child.select_set(True)
 bpy.context.view_layer.objects.active=ob
 dest=p/'web'/f'hero-{i:02}-master.glb'
 bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
 print('EXPORTED',dest.name,dest.stat().st_size,flush=True)
