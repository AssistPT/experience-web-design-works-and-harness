import bpy, math, random, sys, json
from pathlib import Path
from mathutils import Vector, Quaternion
from math import sin, cos, pi
root=Path(r'C:\CreativeProduction')
out=Path(__file__).parent
mode=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1
stage=out/f'0{mode}';stage.mkdir(exist_ok=True)
src=root/'assets-private/transfer-20261211/Genesis_V72_Fuentes/genesis-v72/assets'
cc=root/'repository/experiments/orbita/public/models'
random.seed(73)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True
sc.render.resolution_x=800;sc.render.resolution_y=450;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('Warm open studio');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.34,.30,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.24
sc.render.fps=24
def material(name,a,b,rough,metal=0,scale=7,bump=.08):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
 p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4;tex.inputs['Roughness'].default_value=.72
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*a,1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(*b,1)
 l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=scale*9;fine.inputs['Detail'].default_value=2.5
 bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.025;l.new(fine.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs[0],p.inputs['Normal'])
 return m
green=material('Forest glazed ceramic',(.012,.045,.025),(.065,.21,.105),.29,.12,8,.17)
cream=material('Honed limestone',(.40,.29,.17),(.77,.64,.43),.63,0,6,.22)
clay=material('Fired terracotta',(.22,.065,.035),(.51,.22,.10),.62,0,10,.17)
gold=material('Patinated bronze',(.20,.09,.035),(.58,.34,.13),.3,.68,12,.06)
linen=material('Woven flax',(.38,.27,.14),(.78,.65,.40),.82,0,120,.28)
dark=material('Forest lacquer',(.007,.025,.015),(.035,.10,.058),.42,0,5,.1)
wood=material('Walnut',(.08,.031,.012),(.31,.13,.052),.46,0,9,.14)
def mesh(name,vs,fs,mat):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);o.data.materials.append(mat)
 for p in m.polygons:p.use_smooth=True
 return o
def bevel(o,width=.05,segments=3):
 m=o.modifiers.new('Soft manufactured edges','BEVEL');m.width=width;m.segments=segments
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def cube(name,loc,dim,mat,b=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if b:bevel(o,b)
 return o
def lathe(name,profile,loc,mat,n=96):
 vs=[(r*cos(2*pi*j/n),r*sin(2*pi*j/n),z) for r,z in profile for j in range(n)]
 fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(profile)-1) for j in range(n)]
 o=mesh(name,vs,fs,mat);o.location=loc;return o
def plinth(name,loc,r,mat):
 return lathe(name,[(0,-.2),(r*.84,-.2),(r,-.14),(r,.02),(r*.96,.09),(r*.87,.14),(0,.14)],loc,mat)
def plate(name,loc,r,mat):
 return lathe(name,[(0,-.07),(r*.63,-.07),(r*.83,-.035),(r,.09),(r*.99,.13),(r*.94,.14),(r*.85,.045),(r*.60,.008),(0,.008)],loc,mat)
def strip(name,mat,theta,span,r,z,w,bend,twist):
 vs=[];nu=100;nv=16
 for i in range(nu+1):
  u=i/nu;ang=theta+span*(u-.5)
  for j in range(nv+1):
   v=(j/nv-.5)*2;rr=r+w*v*(.5+.5*sin(pi*u))
   zz=z+bend*sin(pi*u)+twist*v*sin(2*pi*u+.4)+.18*v*v
   vs.append((rr*cos(ang),rr*sin(ang),zz))
 fs=[]
 for i in range(nu):
  for j in range(nv):k=i*(nv+1)+j;fs.append((k,k+1,k+nv+2,k+nv+1))
 o=mesh(name,vs,fs,mat);m=o.modifiers.new('Cast thickness','SOLIDIFY');m.thickness=.14;bevel(o,.04,3);return o
def arch(name,x,y,w,h,depth,mat):
 vs=[];n=64; thick=.42
 for yy in [y-depth/2,y+depth/2]:
  for i in range(n+1):
   a=pi*i/n
   for rr in [w/2,w/2+thick]:
    vs.append((x+rr*cos(a),yy,h-w/2+rr*sin(a)))
 fs=[]
 for i in range(n):
  k=2*i;K=2*(n+1)
  fs += [(k,k+2,k+3,k+1),(k+K,k+K+1,k+K+3,k+K+2),(k,k+K,k+K+2,k+2),(k+1,k+3,k+K+3,k+K+1)]
 o=mesh(name,vs,fs,mat);bevel(o,.045)
 for side in [-1,1]:cube(name+' pier',(x+side*(w/2+thick/2),y,(h-w/2)/2),(thick,depth,h-w/2),mat,.055)
 return o
def area(name,pos,target,power,size,color,shape='DISK',size_y=None):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape=shape;o.data.size=size;o.data.color=color
 if size_y is not None:o.data.size_y=size_y
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def empty(name):
 o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);return o
def source(name,p):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p));objs=list(set(bpy.data.objects)-before)
 meshes=[o for o in objs if o.type=='MESH']
 if not meshes:raise RuntimeError(str(p))
 # flatten imported meshes into normalized local geometry; preserve normals/UV/materials
 pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
 lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
 center=(lo+hi)/2;size=max(hi-lo);parent=empty(name+' master');data=[]
 for o in meshes:
  m=o.data.copy();m.transform(o.matrix_world);m.transform(__import__('mathutils').Matrix.Translation(-center));m.transform(__import__('mathutils').Matrix.Scale(1/size,4));data.append(m)
 for o in objs:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 bpy.data.objects.remove(parent,do_unlink=True)
 print('SOURCE',name,list(hi-lo),len(data),flush=True)
 return data
def food(name,data,loc,scale,rotation=(0,0,0)):
 p=empty(name);p.location=loc;p.scale=(scale,)*3;p.rotation_euler=rotation
 for i,m in enumerate(data):
  o=bpy.data.objects.new(name+f' {i}',m);sc.collection.objects.link(o);o.parent=p
 return p
def word(name,txt,loc,size,mat,rot=(0,0,0)):
 c=bpy.data.curves.new(name,'FONT');c.body=txt;c.align_x='CENTER';c.size=size;c.extrude=.002;c.bevel_depth=.001
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(mat);return o
def key(o,frame,loc=None,rot=None,scale=None):
 if loc is not None:o.location=loc;o.keyframe_insert('location',frame=frame)
 if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=frame)
 if scale is not None:o.scale=(scale,)*3;o.keyframe_insert('scale',frame=frame)
frames=[1,73,145,217,289,361]
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
def shot(frame,pos,target,lens=44,fstop=6):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector(target)-cam.location).length;cam.data.dof.aperture_fstop=fstop
 cam.keyframe_insert('location',frame=frame);cam.keyframe_insert('rotation_euler',frame=frame);cam.data.keyframe_insert('lens',frame=frame);cam.data.keyframe_insert('dof.focus_distance',frame=frame);cam.data.keyframe_insert('dof.aperture_fstop',frame=frame)
cro=source('CC0 croissant',cc/'croissant/croissant.gltf')
bun=source('CC0 buns',cc/'hamburger_buns/hamburger_buns.gltf')
ore=source('Historical oreja (illustrative)',src/'oreja-A.glb')
cookie=source('Historical floral (illustrative)',src/'floral.glb')
cinn=source('Historical canela (illustrative)',src/'canela.glb')
# each study: abstract staging, existing meshes only; not candidate production
if mode==1:
 cube('Limestone stage',(0,0,-.28),(28,28,.5),cream,.1)
 cube('Rear forest wall',(0,6,3),(25,.38,6),dark,.1)
 for x,w,h in [(-5.4,3.4,4.9),(-1.2,4.1,5.9),(3.8,3.4,4.9)]:arch('Daylight arcade',x,5.3,w,h,.7,cream)
 area('Sun through side opening',(-5,-2,7),(0,0,1),2200,5,(1,.82,.58),'RECTANGLE',3)
 area('Soft bounce',(4,-5,4),(0,0,1),1100,5,(.78,.91,1))
 area('Warm rear',(0,4,6),(0,0,1),1900,3,(1,.73,.45))
 base=plinth('Rotating sculptural foot',(0,0,.2),1.6,gold)
 center=food('Central laminated sculpture',cro,(0,0,2.05),2.85,(.22,0,-.5))
 petals=[];products=[]
 for i,(data,name) in enumerate([(bun,'PAN DULCE'),(ore,'HOJALDRE'),(cookie,'GALLETAS')]):
  a=2*pi*i/3+.3
  pivot=empty('Opening lobe '+name)
  ribbon=strip('Cast folded ceramic '+name,green,a,2.25,1.50,.34,1.05,2.20,.66);ribbon.parent=pivot
  dish=plinth('Limestone cradle '+name,(2.00*cos(a),2.00*sin(a),.52),.96,cream);dish.parent=pivot
  tag=word('Engraved family '+name,name,(2*cos(a),2*sin(a)-.67,.69),.17,dark);tag.parent=pivot
  f=food(name,data,(2*cos(a),2*sin(a),1.08),1.65,(.06,.02,a+.4));f.parent=pivot
  petals.append(pivot);products.append(f)
  for j,p in enumerate([0,.14,.53,1,.94,.72]):
   key(pivot,frames[j],(p*1.18*cos(a),p*1.18*sin(a),0),(0,0,p*.18*(-1 if i==1 else 1)))
 for j,f in enumerate(frames):key(center,f,(0,0,2.05-.6*j/5),(0.22,.03,-.5+j*.18),2.85-.16*j)
 shots=[((6,-10,4.5),(0,0,1.65),46),((4.6,-7,3.5),(0,0,1.8),48),((6.6,-9,6),(0,0,1.4),40),((7,-9,7.5),(0,0,.75),38),((.2,-8,10),(0,0,.5),39),((8,-11,5),(0,0,1.2),42)]
elif mode==2:
 cube('Dark green cyclorama',(0,0,-.25),(35,35,.45),dark,.1)
 # shallow continuous table with articulated dish islands and tactile cloth
 table=cube('Long walnut table',(0,0,.32),(10,5.4,.64),wood,.28)
 # woven cloth through center, draped sculpted surface
 vs=[];N=100;M=18
 for i in range(N+1):
  x=-5.2+10.4*i/N
  for j in range(M+1):
   y=-.72+1.44*j/M;z=.68+.055*sin(8*y+2*x)+.025*cos(x*3)
   if abs(x)>4.8:z-=.6*((abs(x)-4.8)/.4)**2
   vs.append((x,y,z))
 fs=[(i*(M+1)+j,i*(M+1)+j+1,(i+1)*(M+1)+j+1,(i+1)*(M+1)+j) for i in range(N) for j in range(M)]
 cloth=mesh('Folded woven table runner',vs,fs,linen);cloth.modifiers.new('Cloth edge','SOLIDIFY').thickness=.012
 area('Low sun',(1,-5,6),(0,0,.8),2300,4,(1,.72,.42),'RECTANGLE',2.0)
 area('Broad overhead',(-4,2,7),(0,0,1),1500,5,(.83,.93,1))
 area('Rim',(5,4,5),(0,0,1),1200,3,(1,.77,.55))
 specs=[(cro,'01',(-3.4,-1.2)),(ore,'02',(3.4,1.15)),(cookie,'03',(-2.9,1.5)),(bun,'04',(3,-1.5)),(cinn,'05',(0,1.65))]
 movers=[]
 for i,(data,name,xy) in enumerate(specs):
  p=empty('Encounter '+name);plate('Hand glazed serving dish',(0,0,0),.92,cream if i%2==0 else green).parent=p
  food('Food '+name,data,(0,0,.38),1.55,(0,0,i*.63)).parent=p
  movers.append(p)
  target=[(-1.18,-.35),(1.18,.35),(-3.15,1.5),(3.15,-1.4),(0,1.8)][i]
  final=[(-1.55,-.9),(1.55,-.8),(-2.9,1.0),(2.9,1.0),(0,1.4)][i]
  for j,t in enumerate([0,.28,.73,1,1,1]):
   end=target if j<4 else final
   x=xy[0]*(1-t)+end[0]*t;y=xy[1]*(1-t)+end[1]*t
   z=.70+(.18*sin(pi*t) if i<2 else 0)
   key(p,frames[j],(x,y,z),(0,0,(i-2)*.12*t))
 word('Table label','ENCUENTROS',(0,-2.25,.67),.25,cream)
 shots=[((7,-9,8),(0,0,.6),38),((5,-6,6),(-1,-.4,.8),47),((3,-5,4.2),(0,0,.8),44),((.1,-6,9),(0,0,.6),42),((-.1,-.4,10.6),(0,0,.7),40),((-6,-9,6.4),(0,0,.8),38)]
else:
 # one physical anchor, match-cut by moving from wide table to the crust then pulling out
 cube('Pale daylight floor',(0,0,-.28),(30,30,.5),cream,.08)
 cube('Studio plaster wall',(0,6,3),(25,.4,6),cream,.12)
 for x,w,h in [(-3.8,3.5,4.6),(1.3,4.8,5.8),(6,3,4.8)]:arch('Open bakery colonnade',x,5,w,h,.58,clay)
 cube('Table walnut',(0,0,.62),(7.8,4.7,.27),wood,.18)
 for x in [-3,3]:
  for y in [-1.7,1.7]:cube('Table supports',(x,y,.24),(.3,.3,.65),wood,.06)
 plate('Hero stoneware',(0,0,.79),1.47,green)
 hero=food('Same laminated pastry anchor',ore,(0,0,1.15),2.35,(.04,-.05,-.18))
 others=[(cro,(-2.4,.5,.99),1.45),(cookie,(2.2,.4,.98),1.45),(cinn,(1.8,-1.5,.99),1.2),(bun,(-1.8,-1.45,.99),1.15)]
 for i,(data,pos,size) in enumerate(others):
  plate('Side dish '+str(i),(pos[0],pos[1],.79),.78,cream)
  food('Family '+str(i),data,pos,size,(0,0,i*.45))
 # linen folds in foreground and bronze rim to retain spatial orientation
 vs=[];N=80;M=12
 for i in range(N+1):
  x=-4+8*i/N
  for j in range(M+1):
   y=1.3+j/M*.75;vs.append((x,y,.79+.04*sin(12*y+3*x)))
 fs=[(i*(M+1)+j,i*(M+1)+j+1,(i+1)*(M+1)+j+1,(i+1)*(M+1)+j) for i in range(N) for j in range(M)]
 mesh('Linen horizon anchor',vs,fs,linen)
 area('Window daylight',(-4,-1,6),(0,0,1),2300,5,(1,.84,.64),'RECTANGLE',3)
 area('Soft white bounce',(4,-3,5),(0,0,1),900,5,(.83,.95,1))
 area('Rear sunlight',(0,5,5),(0,0,1),1100,3,(1,.78,.48))
 shots=[((7,-9,5),(0,0,1),42),((3.3,-4.1,3.4),(0,0,1.18),46),((1.18,-1.95,2.05),(0,0,1.15),60),((.48,-.86,1.73),(0,-.2,1.19),72),((-.5,-3.0,3.8),(0,0,1.02),40),((-.3,-7,8),(0,0,1),38)]
for f,(pos,tgt,lens) in zip(frames,shots):shot(f,pos,tgt,lens,7 if mode!=3 else 5.6)
sc.frame_start=1;sc.frame_end=361
# pack images for editable offline copy
bpy.ops.file.pack_all()
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(stage/'study.blend'))
for i,f in enumerate(frames):
 sc.frame_set(f);sc.render.filepath=str(stage/f'frame-{i+1:02}.png')
 bpy.ops.render.render(write_still=True);print('FRAME_DONE',mode,i+1,f,flush=True)
print('STUDY_DONE',mode,flush=True)
