# R08: previsualizacion aislada. Preserva masters anteriores.
from pathlib import Path
import bpy, math, random, sys, json
from mathutils import Vector
from math import sin,cos,pi
p=Path(__file__).parent
root=Path(r'C:\CreativeProduction')
random.seed(41)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.fps=24
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25
sc.world=bpy.data.worlds.new('Daylight');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.40,.52,.75,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.30
def mat(name,a,b=None,rough=.55,metal=0,scale=8):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*a,1);n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*a,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if b:
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3.5
  r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1);l.new(tex.outputs['Fac'],r.inputs[0]);l.new(r.outputs['Color'],bs.inputs['Base Color'])
  fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=scale*9;bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.16;bn.inputs['Distance'].default_value=.015;l.new(fine.outputs['Fac'],bn.inputs['Height']);l.new(bn.outputs[0],bs.inputs['Normal'])
 return m
blue=mat('Cobalt enamel',(.013,.045,.24),(.028,.10,.43),.32)
linen=mat('Cream woven linen',(.60,.48,.30),(.86,.78,.58),.85,0,120)
red=mat('Vermilion ink',(.63,.045,.023),(.85,.085,.04),.47)
white=mat('Ivory stoneware',(.80,.72,.54),(.96,.88,.68),.27)
wood=mat('Honey wood',(.26,.105,.035),(.46,.25,.08),.50,0,12)
wall=mat('Lime plaster',(.66,.49,.30),(.90,.75,.54),.91,0,8)
tile=mat('Pale tile',(.55,.46,.34),(.74,.66,.52),.65)
dark=mat('Navy glazed edge',(.014,.025,.075),None,.34)
green=mat('Olive leaf',(.035,.14,.055),(.16,.31,.095),.65)
metal=mat('Brushed aluminium',(.40,.42,.43),None,.29,.75)
coffee=mat('Coffee',(.045,.014,.005),(.10,.035,.012),.19)
paper=mat('Print paper',(.88,.78,.55),None,.83)
def cube(name,loc,dim,m,bevel=.04,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  md=o.modifiers.new('Rounded corners','BEVEL');md.width=bevel;md.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 if parent:o.parent=parent
 return o
def empty(name,loc):
 o=bpy.data.objects.new(name,None);sc.collection.objects.link(o);o.location=loc;return o
def lathe(name,profile,loc,m,n=80,parent=None):
 v=[(r*cos(2*pi*j/n),r*sin(2*pi*j/n),z) for r,z in profile for j in range(n)]
 f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(profile)-1) for j in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.location=loc;o.data.materials.append(m)
 for poly in me.polygons:poly.use_smooth=True
 if parent:o.parent=parent
 return o
def plate(name,loc,r,parent=None):
 o=lathe(name,[(0,-.022),(r*.62,-.022),(r*.8,.005),(r,.08),(r*.99,.10),(r*.92,.11),(r*.82,.038),(r*.60,.015),(0,.015)],loc,white,96,parent)
 o.data.materials.append(blue)
 for poly in o.data.polygons:
  if poly.index//96 in [3,4]:poly.material_index=1
 return o
def torus(name,loc,r,minor,m,rot=(0,0,0),parent=None):
 bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=12,location=loc,major_radius=r,minor_radius=minor,rotation=rot);o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for face in o.data.polygons:face.use_smooth=True
 if parent:o.parent=parent
 return o
def mug(name,loc):
 q=empty(name,loc)
 cup=lathe(name+' body',[(0,0),(.18,0),(.20,.035),(.22,.29),(.22,.33),(.205,.34),(.192,.31),(.178,.075),(0,.075)],(0,0,0),white,parent=q)
 torus(name+' rim',(0,0,.328),.207,.011,blue,parent=q)
 torus(name+' handle',(.235,0,.19),.117,.032,blue,(pi/2,0,0),q)
 lathe(name+' coffee',[(0,.30),(.188,.30),(.188,.297),(0,.297)],(0,0,0),coffee,parent=q)
 plate(name+' saucer',(0,0,-.025),.32,q)
 return q
def text(name,body,loc,size,m,rot=(0,0,0),parent=None):
 c=bpy.data.curves.new(name,'FONT');c.body=body;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0004
 o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def light(name,pos,target,power,size,color,shape='DISK',sy=1):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape=shape;o.data.size=size;o.data.color=color
 if shape=='RECTANGLE':o.data.size_y=sy
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
# Stage: two distinct lived-in spaces, not exhibit platforms. Tabletop height .92.
cube('Terracotta courtyard floor',(-4,0,-.11),(8,12,.18),tile,0)
cube('Work pause floor',(4,0,-.11),(8,12,.18),dark,0)
# Tile joints / contrasting floor rhythm
for x in range(-8,0):
 cube('Floor grout',(x,0,-.014),(.016,12,.004),white,0)
for y in range(-6,7):
 cube('Floor grout',(-4,y,-.014),(8,.016,.004),white,0)
cube('Patio rear wall',(-4,3.8,1.9),(8,.28,3.8),wall,.04)
cube('Workshop rear wall',(4,3.8,1.9),(8,.28,3.8),blue,.04)
# Real architectural depth and daylight window frame (recessed dark window field)
for cx,wm in [(-3.7,blue),(3.5,white)]:
 cube('Window shadow',(cx,3.63,2.22),(2.56,.05,2.15),dark,.06)
 for dx in [-1.34,1.34]:cube('Window vertical',(cx+dx,3.56,2.22),(.13,.16,2.38),wm,.015)
 for zz in [1.08,3.36]:cube('Window horizontal',(cx,3.56,zz),(2.78,.16,.13),wm,.015)
 for dx in [-.43,.43]:cube('Window mullion',(cx+dx,3.54,2.22),(.065,.10,2.2),wm,.012)
 cube('Window sill',(cx,3.39,1.08),(2.94,.55,.13),wood,.04)
# Patterned backsplash. Deliberately restrained, not ornamental icons.
for i in range(12):
 for j in range(2):
  x=-6.65+i*.45;z=.39+j*.43
  cube('Glazed tile',(x,3.62,z),(.42,.055,.40),white if (i+j)%2 else blue,.018)
# Workshop shelving, objects and book stack
for z in [1.12,1.78]:
 cube('Shelf',(5.7,3.40,z),(2.4,.62,.08),wood,.02)
 for i in range(5):
  cube('Notebook',(4.72+i*.37,3.30,z+.13),(.26,.37,.19),[paper,red,white,blue,linen][i],.018)
# potted foliage with actual curved leaves, behind dining area
for xx,yy in [(-5.9,2.7),(6.6,2.9)]:
 lathe('Terracotta planter',[(0,0),(.34,0),(.45,.58),(.47,.63),(.42,.63),(.40,.57),(0,.53)],(xx,yy,0),red,64)
 for i in range(15):
  a=i*2.399;length=.75+random.random()*.85;dx=.65*cos(a);dy=.65*sin(a)
  verts=[];faces=[]
  for j in range(17):
   t=j/16;w=.13*sin(pi*t)**.65
   for side in [-1,1]:verts.append((xx+dx*t+side*w*sin(a),yy+dy*t-side*w*cos(a),.57+length*t-.25*t*t))
  for j in range(16):faces.append((2*j,2*j+1,2*j+3,2*j+2))
  me=bpy.data.meshes.new('Leaf');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('Leaf',me);sc.collection.objects.link(o);o.data.materials.append(green)
  md=o.modifiers.new('Leaf thickness','SOLIDIFY');md.thickness=.006
# Table surfaces; no food array. A single moving plate connects places.
for cx,col in [(-2.2,wood),(2.2,wood)]:
 cube('Dining table',(cx,0,.84),(2.9,2.35,.16),col,.08)
 for dx in [-1.20,1.20]:
  for yy in [-.91,.91]:cube('Table leg',(cx+dx,yy,.40),(.13,.13,.83),blue,.035)
# Chairs mark people without fake generated human meshes.
def chair(x,y,angle,m):
 q=empty('Chair',(x,y,0));q.rotation_euler.z=angle
 cube('Seat',(0,0,.48),(.72,.71,.10),m,.065,q)
 for dx in [-.29,.29]:
  for dy in [-.27,.27]:cube('Leg',(dx,dy,.23),(.075,.075,.48),wood,.015,q)
 for dx in [-.30,.30]:cube('Back upright',(dx,.29,.79),(.07,.07,.64),wood,.018,q)
 cube('Backrest',(0,.29,1.04),(.70,.09,.34),m,.06,q)
chair(-2.5,1.67,0,blue);chair(2.2,1.67,0,red);chair(3.80,-.25,-pi/2,blue)
# Folded table leaves: one physical separator becomes a bridge. The same mesh stays throughout.
pivot=empty('Shared place hinge',(-.75,0,.92))
leaf=cube('Hinged separator and extension',(.75,0,-.07),(1.50,2.35,.14),blue,.045,pivot)
runner=cube('Printed runner',(.75,0,.009),(1.48,.86,.018),linen,.014,pivot)
for yy in [-.36,.36]:
 cube('Woven red stripe',(.75,yy,.022),(1.47,.035,.006),red,.001,pivot)
text('HAZ LUGAR','HAZ LUGAR',(.75,0,.027),.22,blue,(0,0,0),pivot)
# cloth rectangles on both sides exactly meet the bridge; printed graphic is inside the set.
for cx in [-2.20,2.20]:
 cube('Linen runner',(cx,0,.929),(2.90,.86,.018),linen,.012)
 for yy in [-.36,.36]:cube('Runner stripe',(cx,yy,.942),(2.89,.035,.006),red,.002)
# two place settings on receiving side, separated by depth.
mug('Patio coffee',(-2.65,.75,.94));mug('Work coffee',(2.45,.76,.94));mug('Second coffee',(3.0,-.74,.94))
# folded paper, notebook, pencil - real context distinction
cube('Notebook',(2.58,.26,.96),(.66,.47,.065),blue,.025)
cube('Paper top',(2.58,.26,1.00),(.62,.43,.018),paper,.012)
pen=cube('Pencil',(2.63,.28,1.025),(.49,.025,.025),red,.006);pen.rotation_euler.z=.32
nap=cube('Folded napkin',(-2.90,-.71,.96),(.51,.45,.058),red,.04);nap.rotation_euler.z=-.12
# Hero: preserved 4K photogrammetric reference, no official SKU claim.
plateRig=empty('Shared pastry and plate',(-2.0,-.15,.963));plate('Blue rim shared plate',(0,0,0),.54,plateRig)
before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(root/'assets/polyhaven-croissant-4k/croissant.gltf'));objs=list(set(bpy.data.objects)-before);meshes=[o for o in objs if o.type=='MESH']
from mathutils import Matrix
points=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
lo=Vector(tuple(min(v[i] for v in points) for i in range(3)));hi=Vector(tuple(max(v[i] for v in points) for i in range(3)));center=(lo+hi)/2;fac=.86/max(hi-lo)
for obj in meshes:
 me=obj.data.copy();me.transform(obj.matrix_world);me.transform(Matrix.Translation(-center));me.transform(Matrix.Scale(fac,4));new=bpy.data.objects.new('Croissant CC0 hero',me);sc.collection.objects.link(new);new.parent=plateRig;new.location.z=(hi.z-lo.z)*fac/2+.025;new.rotation_euler.z=-.28
for o in objs:
 if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
# crumbs stay on the plate, not animated dust
crumb=mat('Toasted crumbs',(.48,.16,.035),(.85,.48,.12),.72)
for i in range(19):
 a=random.random()*2*pi;r=.37+random.random()*.08
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.012+random.random()*.014,location=(r*cos(a),r*sin(a),.048))
 o=bpy.context.object;o.name='Crumb';o.scale=(1.3,.8,.52);o.data.materials.append(crumb);o.parent=plateRig
# lighting: warm afternoon from one side and neutral bounce, not uniform studio.
light('Window key',(-5,-3,5.5),(-1.7,0,.9),2200,3.1,(1,.81,.58),'RECTANGLE',2.4)
light('Soft sky',(-1,4,6),(0,0,.8),1500,5,(.72,.85,1),'RECTANGLE',4)
light('Right daylight',(4,-1,5),(1.8,0,.9),2000,3.0,(1,.91,.76),'RECTANGLE',3)
light('Edge warm',(-.8,2,3.8),(-1.8,0,1),900,1.5,(1,.70,.40))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
cam.data.clip_end=100;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=7.1
# timeline 144 frames at 24fps: hold, hinge, connect, transfer, resolve.
def k(o,prop,f,val):
 setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
for f,rot in [(1,-pi/2),(30,-pi/2),(78,0),(144,0)]:k(pivot,'rotation_euler',f,(0,rot,0))
for f,xyz in [(1,(-2.0,-.15,.963)),(78,(-2,-.15,.963)),(116,(1.70,-.15,.963)),(144,(1.90,-.12,.963))]:k(plateRig,'location',f,xyz)
def shot(f,pos,target,lens,aperture):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.focus_distance=(Vector(target)-cam.location).length;cam.data.dof.aperture_fstop=aperture
 for prop in ['location','rotation_euler']:cam.keyframe_insert(prop,frame=f)
 for prop in ['lens','dof.focus_distance','dof.aperture_fstop']:cam.data.keyframe_insert(prop,frame=f)
for f,pos,t,l,a in [(1,(-4.65,-3.4,2.05),(-1.98,-.08,1.12),48,5.6),(30,(-4.4,-4.7,2.55),(-1.7,0,1.18),43,7.1),(78,(-.5,-6.9,4.8),(0,0,.9),41,9),(116,(2.7,-5.7,3.65),(1.5,0,1.0),47,8),(144,(3.35,-4.35,2.4),(1.95,-.05,1.12),54,6.3)]:shot(f,pos,t,l,a)
sc.frame_start=1;sc.frame_end=144
sc.frame_set(1);bpy.ops.file.pack_all();sc.render.resolution_x=1920;sc.render.resolution_y=1080
bpy.ops.wm.save_as_mainfile(filepath=str(p/'R08-previs.blend'))
# One actual native hero and 3 stage stills. Preview only, no candidate application.
for f,name,w,h,samples in [(1,'hero-master',1920,1080,32),(54,'anticipation',960,540,16),(82,'connection',960,540,16),(144,'resolution',960,540,16)]:
 sc.frame_set(f);sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples;sc.render.filepath=str(p/'renders'/(name+'.png'));bpy.ops.render.render(write_still=True);print('STILL',name,flush=True)
print('R08_STILLS_DONE',flush=True)
