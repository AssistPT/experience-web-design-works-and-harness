import bpy,numpy as np,math,json,os,time,bmesh
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent;os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'receiver-camera.blend'))
sc=bpy.context.scene;cam=sc.camera
# Same camera, particle cache, leaf positions and arrival timing. Replace visually
# repetitive wall panels with a continuous sculpted recess and a readable stem.
mineral=bpy.data.materials['Honed basalt / tactile microfinish'];bronze=bpy.data.materials['Brushed bronze'];ceramic=bpy.data.materials['Warm mineral grain relief']
def tune(m,colors,rough,bump):
 n=m.node_tree.nodes;p=n.get('Principled BSDF')
 p.inputs['Roughness'].default_value=rough
 r=next(x for x in n if x.type=='VALTORGB')
 for e,c in zip(r.color_ramp.elements,colors):e.color=(*c,1)
 for node in n:
  if node.type=='BUMP':node.inputs['Strength'].default_value=bump;node.inputs['Distance'].default_value=.004
tune(mineral,[(.023,.026,.029),(.052,.057,.063)],.76,.20)
tune(bronze,[(.17,.075,.026),(.43,.225,.081)],.35,.14)
tune(ceramic,[(.35,.19,.065),(.69,.46,.21)],.49,.20)
for o in sc.objects:
 if o.name.startswith(('Mineral wall panel','Bronze boundary')):o.hide_render=True
# Continuous curved architectural relief: variable depth and edge return, not
# independent stripes. Closed section, sculpted by actual geometry.
v=[];faces=[];NX=92;NZ=48
for side in range(2):
 for j in range(NZ+1):
  z=-1.06+4.33*j/NZ
  for i in range(NX+1):
   u=-1+2*i/NX;x=4+2.51*u
   # recessed behind leaves, smoothly flared at edges
   y=1.05-.38*abs(u)**2.4+.035*math.sin(z*2.1+u*2.8)*abs(u)**1.8
   v.append((x,y+.28*side,z))
S=(NX+1)*(NZ+1)
def ix(side,j,i):return side*S+j*(NX+1)+i
for side in range(2):
 for j in range(NZ):
  for i in range(NX):faces.append((ix(side,j,i),ix(side,j,i+1),ix(side,j+1,i+1),ix(side,j+1,i)))
for i in range(NX):
 for j in [0,NZ]:faces.append((ix(0,j,i),ix(0,j,i+1),ix(1,j,i+1),ix(1,j,i)))
for j in range(NZ):
 for i in [0,NX]:faces.append((ix(0,j,i),ix(0,j+1,i),ix(1,j+1,i),ix(1,j,i)))
me=bpy.data.meshes.new('Sculpted continuous mineral recess');me.from_pydata(v,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
o=bpy.data.objects.new('Receiving niche / closed curved wall',me);sc.collection.objects.link(o);o.data.materials.append(mineral)
for p in me.polygons:p.use_smooth=True
# A continuous stem, physically anchored to the base of the grain motif;
# its reveal follows deposited fraction instead of a separate timer.
curve=bpy.data.curves.new('Wheat spine','CURVE');curve.dimensions='3D';curve.bevel_depth=.031;curve.bevel_resolution=4
s=curve.splines.new('POLY');s.points.add(64)
for i,p in enumerate(s.points):
 t=i/64;p.co=(4.02+.10*t+.045*math.sin(t*math.pi),.78-.035*math.sin(t*math.pi),-.68+3.13*t,1);p.radius=1-.42*t
stem=bpy.data.objects.new('Arrival-driven wheat spine',curve);sc.collection.objects.link(stem);curve.materials.append(bronze)
C=np.load(R.parent/'15-Matter-Receiver'/'receiver-cache.npz');arr=C['arrival']
for k,t in enumerate(np.linspace(0,1,25)):
 curve.bevel_factor_end=float(np.mean(t>=arr));curve.keyframe_insert('bevel_factor_end',frame=1+k*5)
# Localize final key to sculpture; wall grazing light is independent.
collection=bpy.data.collections.new('Relief lighting receivers');sc.collection.children.link(collection)
leaves=[sc.objects['Matter receiver / leaf %02d'%i] for i in range(10)]
for o in leaves+[stem]:collection.objects.link(o)
key=sc.objects['Gallery sculpture key'];key.light_linking.receiver_collection=collection
key.location=(2.8,-1.2,3.3);key.rotation_euler=(Vector((4,.6,1.2))-key.location).to_track_quat('-Z','Y').to_euler();key.data.size=1.6
def power(name,peak):
 d=sc.objects[name].data
 for f,q in [(1,0),(41,0),(61,.035),(81,.4),(101,1),(121,1)]:
  d.energy=peak*q;d.keyframe_insert('energy',frame=f)
power('Gallery sculpture key',245);power('Gallery grazing wall wash',95);power('Gallery cool separation',125)
sc.objects['Gallery grazing wall wash'].data.color=(.70,.81,1)
sc.objects['Gallery cool separation'].data.color=(1,.76,.48)
# No changes to camera or original 10 leaf meshes. Render identical settings.
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(R/'receiver-art.blend'))
times={}
for f in [41,81,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('art-%03d.png'%f));t=time.perf_counter();bpy.ops.render.render(write_still=True);times[str(f)]=time.perf_counter()-t
def lum(path):
 im=bpy.data.images.load(str(path),check_existing=False);a=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(a);a=a.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);return a[:,:,:3]@np.array([.2126,.7152,.0722])
# Project the exact unchanged leaf triangles into a screen-space silhouette mask.
# This is not an object-ID render; occlusion and antialiasing are not modeled.
sc.frame_set(121);bpy.context.view_layer.update();w=sc.render.resolution_x;h=sc.render.resolution_y
mask=np.zeros((h,w),bool)
for ob in leaves:
 ob.data.calc_loop_triangles()
 xy=np.array([tuple(world_to_camera_view(sc,cam,ob.matrix_world@v.co))[:2] for v in ob.data.vertices])*[w,h]
 for t in ob.data.loop_triangles:
  a,b,c=xy[list(t.vertices)];lo=np.maximum(0,np.floor(np.min([a,b,c],0)).astype(int));hi=np.minimum([w-1,h-1],np.ceil(np.max([a,b,c],0)).astype(int))
  if (hi<lo).any():continue
  xx,yy=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5);q=np.stack([xx-a[0],yy-a[1]],axis=-1);u=b-a;v=c-a;det=u[0]*v[1]-u[1]*v[0]
  if abs(det)<1e-8:continue
  s=(q[:,:,0]*v[1]-q[:,:,1]*v[0])/det;t2=(u[0]*q[:,:,1]-u[1]*q[:,:,0])/det
  mask[lo[1]:hi[1]+1,lo[0]:hi[0]+1]|=(s>=0)&(t2>=0)&(s+t2<=1)
def dilate(m,r):
 p=np.pad(m,r);o=np.zeros_like(m)
 for dy in range(-r,r+1):
  for dx in range(-r,r+1):
   if dx*dx+dy*dy<=r*r:o|=p[r+dy:r+dy+h,r+dx:r+dx+w]
 return o
inner=mask & ~dilate(~mask,2);ring=dilate(mask,16)&~dilate(mask,5)
def summary(a):
 fg=float(a[inner].mean());bg=float(a[ring].mean())
 return {'leaf_mean_luma':fg,'adjacent_mean_luma':bg,'leaf_background_ratio':fg/max(bg,1e-9),'leaf_p95':float(np.quantile(a[inner],.95))}
before=summary(lum(R/'evidence/camera-121.png'));after=summary(lum(R/'evidence/art-121.png'))
early=lum(R/'evidence/art-041.png');base=lum(R.parent/'15-Matter-Receiver'/'evidence/refined-041.png');roi=(slice(None),slice(int(w*.65),None))
meta={'before':before,'after':after,'early_roi_before':float(base[roi].mean()),'early_roi_after':float(early[roi].mean()),'render_seconds':times,'mask_pixels':int(inner.sum()),'ring_pixels':int(ring.sum()),'method':'fixed final camera and unchanged leaf silhouette projected from triangles; adjacent 5–16px ring; linear PNG loaded luminance; not object-ID or perceptual metric','goal':'higher foreground/background luminance separation; preserve delayed reveal and camera/arrival data','limits':'procedural mineral and stem, not photorealistic scan; no artistic approval or continuous review'}
(R/'art-metrics.json').write_text(json.dumps(meta,indent=2));print('ART_METRICS',json.dumps(meta),flush=True)
