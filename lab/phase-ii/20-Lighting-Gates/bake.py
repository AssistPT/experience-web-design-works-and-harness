import bpy,numpy as np,json,math,time,zlib,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;A=R/'preview'/'public'/'assets'
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'17-Kinetic-Vault'/'vault-master.blend'))
sc=bpy.context.scene;sc.frame_set(121);bpy.context.view_layer.update()
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.render.bake.margin=3
for o in sc.objects:
 if o.name.startswith(('FX layer','Bread 007','Surface contact','Extracted crust','Erosion volume')):o.hide_render=True
# A projected UV map of the actual front/top surface. Preserve original objects by
# loading a separate disposable bake scene, and retain source geometry/world lights.
records={}
for key,name,axes,axis,sign in [('wall','Receiving niche / closed curved wall',(0,2),1,-1),('floor','Continuous gallery floor',(0,1),2,1)]:
 o=sc.objects[name];verts=[o.matrix_world@v.co for v in o.data.vertices];normal=o.matrix_world.to_3x3()
 faces=[tuple(p.vertices) for p in o.data.polygons if (normal@p.normal)[axis]*sign>.5]
 assert faces,(name,len(faces))
 lo=[min(v[a] for v in verts) for a in axes];hi=[max(v[a] for v in verts) for a in axes]
 me=bpy.data.meshes.new(key+' projected bake mesh');me.from_pydata(verts,[],faces);me.update();uv=me.uv_layers.new(name='Projected lightmap')
 for p in me.polygons:
  for li in p.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=[(v[a]-lo[j])/(hi[j]-lo[j]) for j,a in enumerate(axes)]
 proxy=bpy.data.objects.new(key+' bake proxy',me)
 for col in o.users_collection:col.objects.link(proxy)
 mat=o.data.materials[0].copy();me.materials.append(mat);o.hide_render=True;proxy.hide_render=False
 n=mat.node_tree.nodes;tex=n.new('ShaderNodeTexImage')
 bpy.ops.object.select_all(action='DESELECT');proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
 dim=[192,160];item={'size':dim,'lo':lo,'hi':hi,'axes':list(axes),'faces':len(faces)}
 for mode in ['AO','DIFFUSE']:
  label='ao' if mode=='AO' else 'indirect'
  im=bpy.data.images.new(key+' '+label,width=dim[0],height=dim[1],alpha=True,float_buffer=True);tex.image=im;n.active=tex
  t=time.perf_counter()
  kwargs={'type':mode}
  if mode=='DIFFUSE':kwargs['pass_filter']={'INDIRECT'}
  bpy.ops.object.bake(**kwargs)
  arr=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(arr);arr=arr.reshape(dim[1],dim[0],4)
  rgb=arr[:,:,:3];valid=arr[:,:,3]>.5
  if mode=='AO':data=np.clip(rgb.mean(2),0,1);scale=1.;data[~valid]=1.;raw=np.rint(data*255).astype(np.uint8)
  else:
   rgb=np.maximum(rgb,0);scale=max(float(np.quantile(rgb[valid],.995)) if valid.any() else 0.,1e-5);raw=np.rint(np.clip(rgb/scale,0,1)*255).astype(np.uint8);raw[~valid]=0
  p=A/(key+'-'+label+'.z');p.write_bytes(zlib.compress(raw.tobytes(),9))
  item[label]={'scale':scale,'valid_fraction':float(valid.mean()),'mean':float(rgb[valid].mean()) if valid.any() else 0.,'min':float(rgb[valid].min()) if valid.any() else 0.,'max':float(rgb[valid].max()) if valid.any() else 0.,'bytes':p.stat().st_size,'seconds':time.perf_counter()-t}
  print('BAKED',key,label,item[label],flush=True)
  bpy.data.images.remove(im)
 records[key]=item
 bpy.data.objects.remove(proxy,do_unlink=True);o.hide_render=False
(A/'lightmaps.json').write_text(json.dumps(records));(R/'bake-metrics.json').write_text(json.dumps(records,indent=2))
# Reuse source PBR maps, resized to 768 square; encode color and packed roughness/height/metallic.
textures={}
for id,prefix in [('Concrete036','stone'),('Metal013','bronze')]:
 src=R/'source'/id
 def read(suffix,linear=False):
  im=bpy.data.images.load(str(next(src.glob('*_'+suffix+'.jpg'))),check_existing=False)
  im.colorspace_settings.name='Non-Color' if linear else 'sRGB';im.scale(768,768);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(768,768,4)
 # Save original color via resize, not gamma-converted raw arrays.
 im=bpy.data.images.load(str(next(src.glob('*_Color.jpg'))),check_existing=False);im.scale(768,768);im.filepath_raw=str(A/(prefix+'-color.jpg'));im.file_format='JPEG';im.save();bpy.data.images.remove(im)
 rough=read('Roughness',True)[:,:,0];height=read('Displacement',True)[:,:,0];metal=read('Metalness',True)[:,:,0] if id=='Metal013' else np.zeros_like(rough)
 packed=np.rint(np.clip(np.stack([rough,height,metal],axis=-1),0,1)*255).astype(np.uint8)
 (A/(prefix+'-rhm.z')).write_bytes(zlib.compress(packed.tobytes(),9))
 textures[prefix]={'source':id,'license':'CC0','archive_sha256':hashlib.sha256((R/'source'/(id+'.zip')).read_bytes()).hexdigest(),'resolution':[768,768],'channels':'R roughness, G height, B metallic','bytes':(A/(prefix+'-rhm.z')).stat().st_size+(A/(prefix+'-color.jpg')).stat().st_size}
(R/'texture-metrics.json').write_text(json.dumps(textures,indent=2));print('TEXTURES_READY',json.dumps(textures),flush=True)
