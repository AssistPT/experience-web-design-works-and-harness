from pathlib import Path
import json, struct, shutil, io, math
import numpy as np
from PIL import Image, ImageFilter
p=Path(__file__).parent;w=p/'web';old=p/'iteration-web-01';old.mkdir(exist_ok=True)
for f in ['film-6s.mp4','qa.json']:
 if (p/f).exists():shutil.copy2(p/f,old/f)
for f in (p/'renders').glob('*.jpg'):
 if f.name.startswith(('web-','hero-web','mobile-')):shutil.copy2(f,old/f.name)
shutil.copy2(w/'scene.glb',old/'scene.glb')
# Restore the exact color ranges from Blender's original material definitions. Generate independent UV color tiles
# from these ranges, not an assertion that the Cycles noise networks have been baked pixel-for-pixel.
source=old/'scene.glb';b=source.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bo=20+n;bn,typ=struct.unpack_from('<II',b,bo);buf=bytearray(b[bo+8:bo+8+bn])
# Retain original textures for the actual scanned pastry.
colors={
'Honey wood':((.26,.105,.035),(.46,.25,.08),'wood'),
'Cobalt enamel':((.013,.045,.24),(.028,.10,.43),'fine'),
'Vermilion ink':((.63,.045,.023),(.85,.085,.04),'fine'),
'Ivory stoneware':((.80,.72,.54),(.96,.88,.68),'fine'),
'Olive leaf':((.035,.14,.055),(.16,.31,.095),'fine'),
'Cream woven linen':((.60,.48,.30),(.86,.78,.58),'linen'),
'Coffee':((.045,.014,.005),(.10,.035,.012),'fine'),
'Lime plaster':((.66,.49,.30),(.90,.75,.54),'plaster'),
'Toasted crumbs':((.48,.16,.035),(.85,.48,.12),'fine'),
'Pale tile':((.55,.46,.34),(.74,.66,.52),'plaster')}
rng=np.random.default_rng(73);N=512;yy,xx=np.mgrid[0:N,0:N]
def noise(a,b):
 return np.asarray(Image.fromarray(np.uint8(rng.random((b,a))*255)).resize((N,N),Image.Resampling.BICUBIC),dtype=np.float32)/255
def srgb(a):return np.where(a<=.0031308,a*12.92,1.055*np.power(np.maximum(a,0),1/2.4)-.055)
def addimage(data,name):
 while len(buf)%4:buf.append(0)
 off=len(buf);buf.extend(data);vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(data)})
 ii=len(j.setdefault('images',[]));j['images'].append({'name':name,'bufferView':vi,'mimeType':'image/jpeg'})
 ti=len(j.setdefault('textures',[]));j['textures'].append({'source':ii});return ti
for m in j['materials']:
 if m.get('name') not in colors:continue
 a,z,kind=colors[m['name']]
 a,z=np.array(a),np.array(z);base=m.setdefault('pbrMetallicRoughness',{})
 if kind=='wood':v=.5+.28*np.sin(xx*.23+noise(16,5)*14)+.16*(noise(160,8)-.5)+.08*(noise(512,512)-.5)
 elif kind=='linen':v=.50+.11*np.sin(xx*.7)+.11*np.sin(yy*.7)+.18*(noise(70,70)-.5)
 elif kind=='plaster':v=.45+.35*(noise(20,20)-.5)+.24*(noise(180,180)-.5)+.10*(noise(N,N)-.5)
 else:v=.48+.25*(noise(36,36)-.5)+.12*(noise(N,N)-.5)
 col=a[None,None,:]+np.clip(v,0,1)[:,:,None]*(z-a)[None,None,:]
 # Use per-material uniform color if primitives lack UV0. All textured meshes have UV0 by validation.
 mi=j['materials'].index(m);pr=[k for mesh in j['meshes'] for k in mesh['primitives'] if k.get('material')==mi]
 if pr and all('TEXCOORD_0' in k.get('attributes',{}) for k in pr):
  im=Image.fromarray(np.uint8(np.clip(srgb(col)*255,0,255)));f=io.BytesIO();im.save(f,format='JPEG',quality=92);idx=addimage(f.getvalue(),m['name']+' derived UV tile');base['baseColorTexture']={'index':idx};base['baseColorFactor']=[1,1,1,1]
 else:base['baseColorFactor']=[*list((a+z)/2),1]
# preserve binary offsets of meshopt streams; append only new embedded images
while len(buf)%4:buf.append(0)
j['buffers'][0]['byteLength']=len(buf)
js=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode('utf-8');js+=b' '*((-len(js))%4)
out=struct.pack('<III',0x46546c67,2,12+8+len(js)+8+len(buf))+struct.pack('<II',len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf
(w/'scene.glb').write_bytes(out)
print('MATERIAL_EXPORT_FIXED',len(out),len(j['images']))
