import bpy,numpy as np,json,os
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'vault-master.blend'))
sc=bpy.context.scene;cam=sc.camera
leaves=[sc.objects['Matter receiver / leaf %02d'%i] for i in range(10)]
# Reuse EXACT previous silhouette and adjacent-ring measurement.
src=(R.parent/'16-Receiver-Gates'/'art.py').read_text()
exec(src[src.index('def lum('):src.index('before=summary(')])
old=R.parent/'16-Receiver-Gates'/'evidence'
before=summary(lum(old/'art-121.png'));after=summary(lum(R/'evidence/vault-121.png'))
roi=(slice(None),slice(int(w*.65),None))
a=float(lum(old/'art-041.png')[roi].mean());b=float(lum(R/'evidence/vault-041.png')[roi].mean())
m={'before':before,'after':after,'early_roi_before':a,'early_roi_after':b,'contrast_retention':after['leaf_background_ratio']/before['leaf_background_ratio'],'scope':'same mask and camera as FX10, sampled stills; early ROI includes any geometry and particles','provisional_gate':'contrast >= 95% of FX10, early ROI <= 0.0037823 (FX08), no final occlusion by new panels'}
m['passes']=m['contrast_retention']>=.95 and b<=.0037823
(R/'comparison-metrics.json').write_text(json.dumps(m,indent=2));print(json.dumps(m),flush=True)
