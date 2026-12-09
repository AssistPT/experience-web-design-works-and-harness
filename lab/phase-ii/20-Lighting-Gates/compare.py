import bpy,numpy as np,json
from pathlib import Path
R=Path(__file__).resolve().parent;B=R.parent/'17-Kinetic-Vault'/'evidence'
def rgb(path):
 im=bpy.data.images.load(str(path),check_existing=False);im.scale(640,360);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(360,640,4)[:,:,:3]
def stats(a,ref):
 y=a@np.array([.2126,.7152,.0722]);r=ref@np.array([.2126,.7152,.0722])
 return {'rgb_mae':float(np.mean(np.abs(a-ref))),'luma_mae':float(np.mean(np.abs(y-r))),'luma_rmse':float(np.sqrt(np.mean((y-r)**2))),'mean_luma':float(y.mean())}
d={}
for f in [41,81,101,121]:
 ref=rgb(B/('vault-%03d.png'%f));old=rgb(R.parent/'19-Continuous-FX'/'evidence'/('web-%d.png'%f));new=rgb(R/'evidence'/('web-%d.png'%f));d[str(f)]={'old':stats(old,ref),'new':stats(new,ref)}
for key in ['rgb_mae','luma_mae','luma_rmse']:
 a=np.mean([x['old'][key] for x in d.values()]);b=np.mean([x['new'][key] for x in d.values()]);print(key,a,b,1-b/a,flush=True)
(R/'parity-metrics.json').write_text(json.dumps({'frames':d,'method':'PNG pixels loaded in Blender, resized to 640x360, equal-weight full-frame linear RGB and luminance error versus matching Cycles renders; not perceptual quality or exact registration proof'},indent=2));print(json.dumps(d),flush=True)
