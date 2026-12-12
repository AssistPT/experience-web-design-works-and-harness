# R04: isolated art-direction and DCC/web transfer experiment. No candidate application.
from pathlib import Path
import sys,math,json,random
import bpy
from mathutils import Vector, Matrix
from math import pi,sin,cos
out=Path(__file__).parent
root=Path(r'C:\CreativeProduction')
base=out.parent/'make-studies-R02.py'
# Reuse verified GLB import and procedural helpers; do not rerun historical scene.
prefix=base.read_text(encoding='utf-8').split("cro=source(")[0]
prefix=prefix.replace("out=Path(__file__).parent","out=Path(__file__).parent").replace("mode=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1","mode=1").replace("stage=out/f'R02-0{mode}';stage.mkdir(exist_ok=True)","stage=out")
exec(compile(prefix,str(base),'exec'))
random.seed(29)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.30,.34,.30,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.15
sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.2
# palette: toasted umber, chalk flour, deep herb, caramel; all exported materials use PBR constants.
def pbr(name,c,r,m=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF')
 b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
 a.diffuse_color=(*c,1);return a
topmat=pbr('Dark herb satin',(.024,.052,.028),.72)
cream=pbr('Flour ivory',(.57,.42,.24),.78)
toast=pbr('Toasted edge',(.27,.108,.035),.74)
mid=pbr('Caramel lamina',(.46,.24,.075),.71)
dark=pbr('Deep umber environment',(.025,.017,.012),.86)
labelmat=pbr('Embossed ivory lettering',(.95,.81,.54),.58)
def image_material(mat,filename):
 n=mat.node_tree.nodes;l=mat.node_tree.links;b=n.get('Principled BSDF');tx=n.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(out/'textures'/filename),check_existing=True);tx.extension='REPEAT';l.new(tx.outputs['Color'],b.inputs['Base Color'])
image_material(topmat,'olive-grain.png')
# three distinct reference assets; cake is CC0 and not an official SKU
cro=source('CC0 croissant 4K',root/'assets/polyhaven-croissant-4k/croissant.gltf')
ore=source('Historical oreja (illustrative)',root/'assets-private/transfer-20261211/Genesis_V72_Fuentes/genesis-v72/assets/oreja-A.glb')
cake=source('CC0 carrot cake 2K',root/'assets/polyhaven-carrot-cake-2k/carrot_cake.gltf')
# Recenter original geometry and preserve texture/material associations.
def point(u,opened):
 # monotonic X prevents self-crossing. A folded topography resolves into a shallow S.
 x=(u-.5)*(8.9+4.7*opened)
 y=(.86-.50*opened)*sin(2*pi*(u-.06))+.17*sin(4*pi*u)
 # broad high ridge between anchor wells; end fold is lower.
 z=.63+(1-opened)*(.55+.48*sin(2*pi*u+.65))**2+.12*opened
 # flatten the local shelves at the food anchors, without cutting the continuous surface.
 for a in [.18,.50,.82]:
  k=math.exp(-((u-a)/.12)**4)
  h=(.64+(.18 if a==.50 else .09)*(1-opened))
  z=z*(1-k)+h*k
 return Vector((x,y,z))
def surf(u,v,opened,depth=0):
 p=point(u,opened);t=(point(min(1,u+.0007),opened)-point(max(0,u-.0007),opened)).normalized()
 b=Vector((-t.y,t.x,0)).normalized()
 # broad shelf in center, sculptural curling edges between products
 width=(1.44+.16*cos(6*pi*(u-.18))+.20*opened)
 well=max(math.exp(-((u-a)/.11)**4) for a in [.18,.50,.82])
 fold=(.045+.39*(1-well)*(1-.78*opened))
 pos=p+b*(v*width*(1+.016*depth))
 pos.z+=fold*(abs(v)**3)+.06*v*sin(4*pi*u)*(1-well)
 pos.z-=depth*.091
 return pos
def ribbon(name,layer,mat):
 nu,nv=192,28
 vs=[surf(i/nu,2*j/nv-1,0,layer) for i in range(nu+1) for j in range(nv+1)]
 faces=[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)]
 o=mesh(name,vs,faces,mat)
 # surface normals and UV coordinates retained in glTF. Face winding upward.
 for poly in o.data.polygons:poly.use_smooth=True
 if o.data.polygons[0].normal.z<0:
  import bmesh
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 uv=o.data.uv_layers.new(name='Surface UV')
 for poly in o.data.polygons:
  for li in poly.loop_indices:
   idx=o.data.loops[li].vertex_index;uv.data[li].uv=(4*(idx//(nv+1))/nu,idx%(nv+1)/nv)
 o.shape_key_add(name='Basis');m=o.shape_key_add(name='Unfold')
 for i in range(nu+1):
  for j in range(nv+1):m.data[i*(nv+1)+j].co=surf(i/nu,2*j/nv-1,1,layer)
 # no topology-changing modifiers on morph geometry. Edge thickness via layered surfaces.
 return o,m
layers=[]
for i,mat in enumerate([topmat,cream,toast,mid,cream,toast,mid,cream]):
 o,m=ribbon('Lamina%02d'%i,i,mat);layers.append((o,m))
# the side skins connect all laminae in alternating material bands, not disconnected sheets.
def edge_band(side,layer,mat):
 nu=192;vs=[surf(i/nu,side,0,j) for i in range(nu+1) for j in [layer,layer+1]]
 fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(nu)]
 o=mesh('Edge%s%02d'%('L' if side<0 else 'R',layer),vs,fs,mat)
 o.shape_key_add(name='Basis');m=o.shape_key_add(name='Unfold')
 for i in range(nu+1):
  for j in range(2):m.data[i*2+j].co=surf(i/nu,side,1,layer+j)
 return o,m
for side in [-1,1]:
 for i,mat in enumerate([cream,toast,mid,cream,toast,mid,cream]):layers.append(edge_band(side,i,mat))
# ground is a single tactile backdrop. No room, pedestal, metal base, or orbit lines.
ground=cube('Ground',(0,0,-.195),(200,200,.35),dark,0)
anchors=[(.18,cake,'Hero01','PAN DULCE',1.89,.08),(.50,cro,'Hero02','HOJALDRE',3.02,-.55),(.82,ore,'Hero03','GALLETAS',2.0,.23)]
heroes=[];labels=[]
# Family labels are conceptual navigation names, not labels authenticating products.
for u,data,name,caption,size,yaw in anchors:
 f=food(name,data,(0,0,0),size,(0,0,yaw));f.name=name;heroes.append((u,f,yaw))
 txt=word(name+'Label',caption,(0,0,0),.17,labelmat);txt.name=name+'Label';labels.append((u,txt))
 # orient actual topography: horizontal within flattened anchor zone
 ground_food(f,0);f['bottomOffset']=float(f.location.z)
def pose(t):
 for o,m in layers:m.value=t
 for u,f,yaw in heroes:
  p=surf(u,0,t)
  f.location=(p.x,p.y,p.z+f['bottomOffset']+.035)
  f.rotation_euler=(0,0,yaw+.22*t*(u-.5))
 for u,o in labels:
  p=surf(u,-.84,t);o.location=(p.x,p.y,p.z+.035);o.rotation_euler=(0,0,.05)
# light: restrained directional warm key, cold neutral fill and soft rim; same camera for look comparisons.
keylight=area('Key',(-5,-6,8),(0,0,1),4800,4.1,(1,.79,.53),'RECTANGLE',2.5)
filllight=area('Fill',(4,-1,6),(0,0,1),500,5,(.78,.92,1))
rimlight=area('Rim',(2,5,7),(0,0,1),2700,4,(1,.85,.65),'RECTANGLE',2)
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
# 8 seconds, 24 fps. True shape key and camera keyframes; sample export for shared web study.
sc.render.fps=24;sc.frame_start=1;sc.frame_end=192
def cam_pose(pos,target,lens,aperture=8):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.clip_end=220;cam.data.dof.use_dof=True
 cam.data.dof.focus_distance=(Vector(target)-cam.location).length;cam.data.dof.aperture_fstop=aperture
def render(path,w,h,samples):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples
 sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('RENDER',path.name,flush=True)
# controlled lookdev: three genuinely identical camera compositions, different key/fill ratios
pose(0);cam_pose((.65,-13.8,8.1),(0,0,.93),40,10)
for name,ratio,fill,exposure in [('01-soft',1.0,1.4,-.2),('02-chiaroscuro',1.1,.38,-.35),('03-warm-rim',.82,.75,-.22)]:
 keylight.data.energy=3360*ratio;filllight.data.energy=350*fill;rimlight.data.energy=1890*(1.42 if name=='03-warm-rim' else 1)
 sc.view_settings.exposure=exposure
 render(out/'lookdev'/(name+'.png'),960,540,20)
# choose the contrast hypothesis. Review can independently reject.
keylight.data.energy=3200;filllight.data.energy=250;rimlight.data.energy=1900;sc.view_settings.exposure=-.34
timeline=[
 (1,0,(.65,-13.8,8.1),(0,0,.93),40),
 (25,.05,(.9,-10.8,6.2),(0,0,1.04),39),
 (58,.24,(2.4,-11,6.8),(0,0,.94),37),
 (98,.78,(.4,-13,8.2),(0,0,.76),35),
 (145,1,(-.9,-16,11.6),(0,0,.65),37),
 (192,1,(-2.3,-16,8.8),(0,0,.65),36)]
for fr,t,cp,ct,lens in timeline:
 sc.frame_set(fr);pose(t);cam_pose(cp,ct,lens,9)
 for o,m in layers:m.keyframe_insert('value',frame=fr)
 for u,f,yaw in heroes:f.keyframe_insert('location',frame=fr);f.keyframe_insert('rotation_euler',frame=fr)
 for u,o in labels:o.keyframe_insert('location',frame=fr)
 cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr);cam.data.keyframe_insert('lens',frame=fr);cam.data.keyframe_insert('dof.focus_distance',frame=fr)
# save precise states for the web transfer, sampled from Blender's real keyframe interpolation
def y_up(v):return [float(v[0]),float(v[2]),float(-v[1])]
R=Matrix.Rotation(-pi/2,4,'X')
def quat(o):
 q=(R@o.matrix_world).to_quaternion();return [q.x,q.y,q.z,q.w]
def gltf_quat(o):
 q=(R@o.matrix_world@R.inverted()).to_quaternion();return [q.x,q.y,q.z,q.w]
states=[]
for fr in range(1,193):
 sc.frame_set(fr);bpy.context.view_layer.update()
 states.append({'frame':fr,'morph':float(layers[0][1].value),'camera':{'position':y_up(cam.location),'quaternion':quat(cam),'fov':math.degrees(2*math.atan(cam.data.sensor_width/(2*cam.data.lens*16/9)))},'objects':{o.name:{'position':y_up(o.location),'quaternion':gltf_quat(o)} for _,o,*_ in heroes+labels}})
(out/'web'/'states.json').write_text(json.dumps(states,separators=(',',':')),encoding='utf-8')
# export exact representative geometry plus same texture materials, morph targets; typography converted to mesh in export copy
sc.frame_set(1);bpy.context.view_layer.update()
bpy.ops.file.pack_all()
sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.cycles.samples=48
bpy.ops.wm.save_as_mainfile(filepath=str(out/'R04-study.blend'))
# 6 stills and native hero, using same geometry and keyframes
for j,(fr,*_) in enumerate(timeline):
 sc.frame_set(fr);render(out/('state-%02d.png'%(j+1)),960,540,24)
sc.frame_set(1);render(out/'hero-master.png',1920,1080,48)
# controlled hero material study: same frame, crop to product-rich composition; no claim of official product.
sc.frame_set(145);render(out/'collection-master.png',1920,1080,32)
# preserve original DCC before export; convert only text in current memory to mesh.
sc.frame_set(1);bpy.ops.object.select_all(action='DESELECT')
for u,o in labels:o.select_set(True)
bpy.context.view_layer.objects.active=labels[0][1];bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:
 if o.type in {'MESH','EMPTY'}:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out/'web'/'fold.glb'),export_format='GLB',use_selection=True,export_animations=False,export_morph=True,export_apply=False,export_yup=True,export_image_format='AUTO')
print('R04_DCC_DONE',flush=True)
