import bpy,numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parent;A=R/'preview'/'public'/'assets'
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'17-Kinetic-Vault'/'vault-master.blend'))
sc=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
objs=[]
for i in range(4):
 o=sc.objects['Extracted crust and crumb prototype %d'%i];o.hide_render=False;o.hide_viewport=False;o.hide_set(False);o.select_set(True);objs.append(o)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.export_scene.gltf(filepath=str(A/'shards.glb'),export_format='GLB',use_selection=True,export_materials='NONE',export_animations=False)
C=np.load(R.parent/'13-Particle-Stack'/'particle-cache.npz');ids=np.where(C['layer']==2)[0];ids=ids[np.argsort(C['release'][ids])]
(A/'shards.json').write_text(json.dumps([x.tolist() for x in np.array_split(ids,4)]))
print('SHARDS_READY',flush=True)
