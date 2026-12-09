import bpy, bmesh, numpy as np, math, json, os
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise
R=Path(__file__).resolve().parent;os.chdir(R)
(R/'evidence').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(R.parent/'13-Particle-Stack'/'particle-lookdev.blend'))
sc=bpy.context.scene; bread=sc.objects['Bread 007 / source scan']
# Recover the original opaque surface shader. Do not modify prior .blend.
m=bread.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links
out=n.get('Material Output');mix=out.inputs['Surface'].links[0].from_node
assert mix.type=='MIX_SHADER'
original=mix.inputs[1].links[0].from_socket
l.new(original,out.inputs['Surface'])
# A porous crumb material: multiscale alveoli, local color, actual cap relief.
crumb=bpy.data.materials.new('Crumb / porous interior');crumb.use_nodes=True
n=crumb.node_tree.nodes;l=crumb.node_tree.links;p=n.get('Principled BSDF')
p.inputs['Roughness'].default_value=.84;p.inputs['Specular IOR Level'].default_value=.18
p.inputs['Subsurface Weight'].default_value=.065;p.inputs['Subsurface Scale'].default_value=.012;p.inputs['Subsurface Radius'].default_value=(1,.55,.27)
tc=n.new('ShaderNodeTexCoord')
def vor(scale):
 v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale;l.new(tc.outputs['Object'],v.inputs['Vector']);return v
v=vor(24);micro=vor(91)
r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.11;r.color_ramp.elements[0].color=(.105,.057,.022,1);r.color_ramp.elements[1].position=.42;r.color_ramp.elements[1].color=(.73,.56,.33,1);r.color_ramp.elements.new(.29).color=(.38,.23,.10,1)
l.new(v.outputs['Distance'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.75;b.inputs['Distance'].default_value=.025;l.new(v.outputs['Distance'],b.inputs['Height'])
b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.26;b2.inputs['Distance'].default_value=.003;l.new(micro.outputs['Distance'],b2.inputs['Height']);l.new(b.outputs[0],b2.inputs['Normal']);l.new(b2.outputs[0],p.inputs['Normal'])
bread.data.materials.append(crumb)
# Closed cutter with a corrugated front matching the previous erosion field,
# plus a shallow multiscale geometric relief on the actual cut surface.
# This is an animated solid boolean, not a stress-driven fracture solver.
N=72;verts=[];faces=[];span=1.5
for side in range(2):
 for j in range(N+1):
  z=-.66+1.32*j/N
  for i in range(N+1):
   y=-.82+1.64*i/N
   if side==0:x=-4
   else:
    q=.075*math.sin(y*17+z*12)+.035*math.sin(z*39)
    relief=.021*noise(Vector((1.3,y*43,z*43)))+.009*noise(Vector((3.1,y*99,z*99)))
    x=-.75-span*q+relief
   verts.append((x,y,z))
S=(N+1)**2
def ix(side,j,i):return side*S+j*(N+1)+i
for side in range(2):
 for j in range(N):
  for i in range(N):
   faces.append(tuple(ix(side,j+dj,i+di) for dj,di in [(0,0),(0,1),(1,1),(1,0)]))
for i in range(N):
 for j in [0,N]:faces.append((ix(0,j,i),ix(0,j,i+1),ix(1,j,i+1),ix(1,j,i)))
for j in range(N):
 for i in [0,N]:faces.append((ix(0,j,i),ix(0,j+1,i),ix(1,j+1,i),ix(1,j,i)))
me=bpy.data.meshes.new('Closed corrugated erosion tool');me.from_pydata(verts,[],faces);me.update()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
cutter=bpy.data.objects.new('Erosion volume / animated solid tool',me);sc.collection.objects.link(cutter)
cutter.data.materials.append(m);cutter.data.materials.append(crumb)
for p in me.polygons:p.material_index=1
cutter.hide_render=True;cutter.display_type='WIRE';cutter.hide_set(True)
mod=bread.modifiers.new('Closed crumb exposure','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=cutter;mod.material_mode='TRANSFER'
for f in range(1,122,5):
 t=(f-1)/120;threshold=1.10-1.20*(t-.12)/.54
 cutter.location.x=span*threshold;cutter.keyframe_insert('location',frame=f)
for fc in cutter.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
# Inspect solid shell in isolation, same render setup at each time.
for o in sc.objects:
 if o.name.startswith('FX layer'):o.hide_render=True
cam=sc.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.location=(2.5,-4.2,1.65);cam.rotation_euler=(Vector((-.12,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=56
sc.render.resolution_x=720;sc.render.resolution_y=405;sc.cycles.samples=16
sc.render.film_transparent=False
metrics=[]
for f in [1,31,41,51,61,71,81,121]:
 sc.frame_set(f);bpy.context.view_layer.update();ev=bread.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=ev.to_mesh();bm=bmesh.new();bm.from_mesh(mesh)
 cap=sum(p.material_index==1 for p in mesh.polygons)
 metrics.append({'frame':f,'vertices':len(mesh.vertices),'faces':len(mesh.polygons),'cap_faces':cap,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'volume_abs':abs(bm.calc_volume()) if len(bm.faces) else 0})
 bm.free();ev.to_mesh_clear()
print('TOPOLOGY',json.dumps(metrics),flush=True)
(R/'geometry-metrics.json').write_text(json.dumps({'states':metrics,'method':'exact solid Boolean intersection; procedural relief and porous material, not measured bread interior or physical fracture','source':'ambientCG 3DBread007 CC0 scan, previous particle-lookdev master'},indent=2))
sc.frame_set(41);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'closed-erosion.blend'))
for f in [1,41,61]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('geometry-%03d.png'%f));bpy.ops.render.render(write_still=True)
print('GEOMETRY_READY',flush=True)
