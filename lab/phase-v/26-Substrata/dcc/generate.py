import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
random.seed(318)
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,col,metal=0,rough=.55):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 return m
def mesh(name,v,f,m):
 d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 for x in d.polygons:x.use_smooth=True
 return o
stone=mat('Basalt / layered mineral',(.095,.12,.125),.13,.82)
amber=mat('Oxidized bronze',(.35,.19,.085),.78,.38)
shell=mat('Pale porcelain',(.47,.65,.66),.32,.36)
def export(name):
 bpy.ops.export_scene.gltf(filepath=os.path.join(out,name+'.glb'),export_format='GLB',export_yup=True)
def clear():
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
out=os.path.abspath(os.path.join(os.path.dirname(__file__),'../assets'))
os.makedirs(out,exist_ok=True)
# Strata column: nonuniform rings, longitudinal fractures and sediment ledges.
v=[];f=[];n=36;k=58
for j in range(k+1):
 t=j/k;z=t*8;rad=(.95+.28*sin(t*21)+.10*sin(t*83))*(1-.35*t)
 for i in range(n):
  a=2*pi*i/n;rr=rad*(1+.18*sin(5*a+4*t)+.10*cos(9*a-2*t)+.05*sin(17*a+21*t))
  v.append((rr*cos(a)+.25*sin(t*6),rr*sin(a)+.22*sin(t*9),z+.08*sin(a*4+t*14)))
for j in range(k):
 for i in range(n):a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
f.extend([tuple(range(n-1,-1,-1)),tuple(k*n+i for i in range(n))])
o=mesh('Stratified basalt column',v,f,stone)
export('strata');bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'strata.blend'));clear()
# Archival turbine: blade surfaces are twisted cross sections, not primitive placeholders.
v=[];f=[];blades=17;steps=26
for b in range(blades):
 a=2*pi*b/blades;off=len(v)
 for j in range(steps+1):
  t=j/steps;rr=.53+2.35*t;th=a+.77*t*t;wid=.18+.19*sin(pi*t);height=.55*sin(pi*t)-.22*t
  for side,depth in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   angle=th+side*wid/(rr+.1);v.append((rr*cos(angle),rr*sin(angle),height+depth*.065))
 for j in range(steps):
  for k in range(4):q=off+j*4+k;r=off+j*4+(k+1)%4;f.append((q,r,r+4,q+4))
 f.append(tuple(off+i for i in range(3,-1,-1)));f.append(tuple(off+steps*4+i for i in range(4)))
o=mesh('17 twisted turbine blades',v,f,amber)
for major,minor,z,m in [(2.94,.065,.01,amber),(.54,.12,0,shell),(.33,.08,.19,amber)]:
 bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=96,minor_segments=12,location=(0,0,z));o=bpy.context.object;o.data.materials.append(m)
 for q in o.data.polygons:q.use_smooth=True
export('turbine');bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'turbine.blend'));clear()
# Bioluminescent growth: branching tapered curved tubes with eccentric cross sections.
v=[];f=[]
def branch(points,radius,phase):
 off=len(v);n=10
 for j,p in enumerate(points):
  t=j/(len(points)-1);P=Vector(p);D=Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)]);D.normalize();X=D.cross(Vector((0,1,0)))
  if X.length<.01:X=D.cross(Vector((1,0,0)))
  X.normalize();Y=D.cross(X).normalized();r=radius*(1-.91*t)*(1+.12*sin(t*28+phase))
  for i in range(n):
   a=2*pi*i/n;Q=P+r*(cos(a)*X+sin(a)*Y);v.append(tuple(Q))
 for j in range(len(points)-1):
  for i in range(n):a=off+j*n+i;b=off+j*n+(i+1)%n;f.append((a,b,b+n,a+n))
for i in range(13):
 a=2*pi*i/13+.22;h=2.8+random.random()*2.2
 points=[(cos(a)*(t*.9+t*t*.9),sin(a)*(t*.9+t*t*.9),t*h) for t in [j/28 for j in range(29)]]
 branch(points,.16+random.random()*.08,a)
 for t in [.38,.58,.77]:
  P=Vector(points[int(t*28)]);a2=a+random.choice([-1,1])*.9
  pts=[tuple(P+Vector((cos(a2)*u*1.25,sin(a2)*u*1.25,u*1.05))) for u in [j/16 for j in range(17)]]
  branch(pts,.085,a2)
mesh('Branching mineral growth',v,f,shell);export('growth');bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'growth.blend'))
print('SUBSTRATA_DCC_DONE')
