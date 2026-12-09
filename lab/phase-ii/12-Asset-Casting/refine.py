import bpy, os, json
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'bread-casting.blend'))
sc=bpy.context.scene
# Same camera and source textures, altered lighting only (and exposure).
# Keep the dark surface from the first study.
sc.objects['Key / raking daylight'].data.energy=2.0
sc.objects['Key / raking daylight'].data.size=.11
sc.objects['Key / raking daylight'].data.size_y=.18
sc.objects['Rim / crust edge'].data.energy=2.3
sc.objects['Fill / soft neutral'].data.energy=.18
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.04
sc.view_settings.exposure=-.65
sc.cycles.samples=24
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'bread-casting-refined.blend'))
sc.render.filepath=str(root/'evidence'/'hero-refined.png')
bpy.ops.render.render(write_still=True)
(root/'refinement.json').write_text(json.dumps({'changes':'key/rim/fill intensity, key size, environment and exposure; original camera and materials preserved','render':'hero-refined.png','samples':24,'resolution':[720,480]},indent=2))
print('REFINED_READY',flush=True)
