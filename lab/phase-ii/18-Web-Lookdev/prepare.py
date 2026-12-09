import bpy,numpy as np,json,math
from pathlib import Path
R=Path(__file__).resolve().parent;A=R/'preview'/'public'/'assets'
C=np.load(R.parent/'13-Particle-Stack'/'particle-cache.npz');rad=C['radius'];layer=C['layer']
np.stack([rad,layer],axis=1).astype(np.float32).tofile(A/'particle-style.f32')
# Save shared color and tangent-space normal maps at 1024 square, preserving original UVs.
S=R.parent/'12-Asset-Casting'/'source'/'bread'
for suffix,name in [('Color','bread-color.jpg'),('NormalGL','bread-normal.jpg')]:
 im=bpy.data.images.load(str(next(S.rglob('*_'+suffix+'.jpg'))),check_existing=False)
 im.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
 im.scale(1024,1024);im.filepath_raw=str(A/name);im.file_format='JPEG';im.save();bpy.data.images.remove(im)
# Export actual animation cues for key, fill, rim and stem. Coordinates transformed to glTF.
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'17-Kinetic-Vault'/'vault-master.blend'))
sc=bpy.context.scene
def curve(o,path,index=0):
 ad=o.animation_data
 if not ad or not ad.action:return None
 bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
 return next((f for f in bag.fcurves if f.data_path==path and f.array_index==index),None)
names=['Raking key','Backlight','Cool fill','Gallery grazing wall wash','Gallery cool separation','Gallery sculpture key','Vault cool grazing light','Vault warm grazing light']
lights=[]
for name in names:
 o=sc.objects[name];d=o.data
 loc=[curve(o,'location',i) for i in range(3)];rot=[curve(o,'rotation_euler',i) for i in range(3)];en=curve(d,'energy')
 from mathutils import Euler,Vector
 poses=[]
 for f in range(1,122):
  p=Vector([c.evaluate(f) if c else o.location[i] for i,c in enumerate(loc)])
  r=Euler([c.evaluate(f) if c else o.rotation_euler[i] for i,c in enumerate(rot)],o.rotation_mode)
  v=r.to_quaternion()@Vector((0,0,-1));gl=lambda q:[q[0],q[2],-q[1]]
  poses.append({'p':gl(p),'t':gl(p+v),'e':en.evaluate(f) if en else d.energy})
 lights.append({'name':name,'color':list(d.color),'size':d.size,'poses':poses})
stem=sc.objects['Arrival-driven wheat spine'].data;fc=curve(stem,'bevel_factor_end')
(A/'lighting.json').write_text(json.dumps({'lights':lights,'stem':[fc.evaluate(f) for f in range(1,122)]}))
print('ASSETS_READY',len(rad),flush=True)
