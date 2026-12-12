import bpy, math, sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import interpolate_bezier
from math import pi, sin, cos
out=Path(__file__).parent
mode=int(sys.argv[sys.argv.index('--')+1]);dest=out/f'R03-0{mode}';dest.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(out/f'R02-0{mode}'/'study.blend'))
sc=bpy.context.scene
def sweep(name,points,widths,twist,material):
 pts=interpolate_bezier(*map(Vector,points),100)
 vs=[];ns=100;nv=20
 for i,p in enumerate(pts):
  u=i/(ns-1);t=(pts[min(i+1,ns-1)]-pts[max(i-1,0)]).normalized()
  b=t.cross(Vector((0,1,0))).normalized()
  if b.length<.001:b=Vector((1,0,0))
  n=t.cross(b).normalized()
  a=twist*sin(pi*u);b2=cos(a)*b+sin(a)*n;n2=t.cross(b2).normalized()
  w=widths[0]*(1-u)+widths[1]*u+.5*sin(pi*u)
  for j in range(nv+1):
   v=2*j/nv-1;co=p+b2*(v*w)+n2*(.12*v*v*sin(pi*u));vs.append(co)
 fs=[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(ns-1) for j in range(nv)]
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);m.materials.append(material)
 for p in m.polygons:p.use_smooth=True
 o.modifiers.new('Cast ceramic thickness','SOLIDIFY').thickness=.14
 b=o.modifiers.new('Polished chamfer','BEVEL');b.width=.055;b.segments=3
 o.modifiers.new('Weighted normal','WEIGHTED_NORMAL')
 return o
def camera(pos,target,lens,fstop):
 c=sc.camera;c.location=pos;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;c.data.dof.focus_distance=(Vector(target)-c.location).length;c.data.dof.aperture_fstop=fstop
if mode==1:
 sc.frame_set(1)
 for o in list(sc.objects):
  if 'Daylight arcade' in o.name or 'Lateral limestone wall' in o.name:o.hide_render=True
 ceramic=bpy.data.materials['Forest glazed ceramic'];stone=bpy.data.materials['Honed limestone'];bronze=bpy.data.materials['Patinated bronze']
 # architecture is continuous sculptural surface, not replicated arches
 sweep('Monumental folded vault',[(-7,3,.03),(-5,4,7),(4,3,7),(7,3,.03)],[.92,1.28],.44,ceramic)
 sweep('Diagonal inner fold',[(-6,4,.04),(-1,7,6),(4,5,5),(5,4,.03)],[.53,.85],-.60,stone)
 sweep('Foreground curved leaf',[(-5,-3,.04),(-6,-1,4),(-3,0,4),(-3,3,.04)],[.48,.72],.65,ceramic)
 # gold edge on the back shape is a narrow secondary surface, not a light trail
 sweep('Bronze structural seam',[(-7,3.1,.04),(-5,4.1,7.05),(4,3.1,7.05),(7,3.1,.04)],[.025,.035],.44,bronze)
 # change camera only after evaluating frame
 camera((4.8,-8.2,2.30),(-.12,0,1.58),35,7.2)
 sc.view_settings.exposure=-.30
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.cycles.samples=32
 name='vault-hero'
elif mode==2:
 sc.frame_set(289)
 cloth=bpy.data.objects['Folded woven table runner']
 # keep shape-key choreography but move each key's vertices just above tabletop
 for block in cloth.data.shape_keys.key_blocks:
  for v in block.data:
   x,y,z=v.co
   if abs(x)<=4.8:v.co.z=.908+max(-.006,min(.008,(z-.98)*.12))
   else:v.co.z=.908-.48*((abs(x)-4.8)/.4)**2
 for o in sc.objects:
  if o.name.startswith('Encounter ') and o.type=='EMPTY':
   for fc in []:pass
   # frame 289: retain plates on top of fabric, not intersecting
   o.location.z=.978
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.cycles.samples=32
 name='convergence-corrected'
else:
 sc.frame_set(217)
 # high-resolution crop away from extreme shallow depth of field
 sc.camera.data.dof.aperture_fstop=13
 camera((.95,-1.85,2.15),(.16,-.1,1.24),65,13)
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.cycles.samples=32
 name='macro-4k'
sc.render.filepath=str(dest/(name+'.png'));bpy.ops.wm.save_as_mainfile(filepath=str(dest/'study.blend'))
bpy.ops.render.render(write_still=True);print('R03_DONE',mode,name,flush=True)
