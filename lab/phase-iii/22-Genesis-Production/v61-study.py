import bpy,math,json,time,hashlib,bmesh,random
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise_vector
R=Path(__file__).resolve().parent;random.seed(93)
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v5-refined.blend'));s=bpy.context.scene
oldbread=s.objects['3DBread007'];oldpalm=s.objects['Palmier / rolled laminated dough']
for o in list(s.objects):
 if o not in [oldbread,oldpalm] and o.type not in {'CAMERA','LIGHT'}:bpy.data.objects.remove(o,do_unlink=True)
def select(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def normalize(o,width,loc):
 select(o);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
 lo=Vector([min(v.co[i] for v in o.data.vertices) for i in range(3)]);hi=Vector([max(v.co[i] for v in o.data.vertices) for i in range(3)]);c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));k=width/max(hi.x-lo.x,hi.y-lo.y)
 for v in o.data.vertices:v.co=(v.co-c)*k
 o.location=loc;o.data.update()
def material(name,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=rough;return m
folder=R/'source'/'3DBread003-v61';before=set(s.objects);bpy.ops.wm.obj_import(filepath=str(next(folder.glob('*.obj'))));new=next(o for o in s.objects if o not in before and o.type=='MESH');new.name='V61 / scored bread 003 source';select(new);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
m=material('V61 / source bread albedo and normal',.65);n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
for suffix in ['Color','NormalGL']:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(next(folder.glob('*_'+suffix+'.jpg'))));t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
 if suffix=='Color':l.new(t.outputs['Color'],bs.inputs['Base Color'])
 else:
  nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.85;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal'])
new.data.materials.clear();new.data.materials.append(m)
for f in new.data.polygons:f.use_smooth=True
# Same physical size within each pair, no alterations to scan surface/UV.
normalize(oldbread,.25,(-.16,0,0));normalize(new,.25,(.16,0,0))
# The new pastry is one continuous ribbon: center left -> outside left -> common bottom fold -> outside right -> center right.
# Nearly filled spiral cross section, irregular lamination relief on top and bottom faces.
N=260;K=32;pts=[]
for i in range(N+1):
 t=i/N;rad=.0035+.028*t;a=1.5*math.pi-math.tau*1.7*(1-t)
 pts.append(Vector((-.028+rad*math.cos(a),.010+rad*math.sin(a),0)))
a=pts[-1];b=Vector((.028,a.y,0))
for i in range(1,31):
 t=i/31;pts.append(Vector((a.x+(b.x-a.x)*t,a.y-.013*math.sin(math.pi*t),0)))
right=[Vector((-q.x,q.y,0)) for q in reversed(pts[:N+1])];pts+=right
verts=[];faces=[]
for j,c in enumerate(pts):
 tangent=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();normal=Vector((-tangent.y,tangent.x,0))
 t=j/(len(pts)-1);w=(.0042+.0018*min(1,min(t,1-t)*9))*(1+.07*math.sin(j*.38)+.035*math.sin(j*.117));ht=.0062*(1+.12*math.sin(j*.15)+.07*math.sin(j*.51))
 for k in range(K):
  q=math.tau*k/K;v=math.cos(q);z=math.sin(q);p=c+normal*w*v
  # flattened top and repeated uneven ridges along the cut face
  zz=math.copysign(abs(z)**.38,z)*ht
  zz+=.0011*math.cos(v*math.pi*5.5+.4*math.sin(j*.09))*abs(z)**3
  zz+=noise_vector(Vector((p.x*530,p.y*530,j*.031)))[0]*.00035
  verts.append((p.x,p.y,.008+zz))
for j in range(len(pts)-1):
 for k in range(K):
  a=j*K+k;b=j*K+(k+1)%K;faces.append((a,b,b+K,a+K))
faces.append(tuple(reversed(range(K))));faces.append(tuple((len(pts)-1)*K+i for i in range(K)))
me=bpy.data.meshes.new('V61 continuous laminated ribbon');me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
palm=bpy.data.objects.new('V61 / connected palmier study',me);s.collection.objects.link(palm)
for f in me.polygons:f.use_smooth=True
m=material('V61 caramel / flaky pastry',.58);n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Coat Weight'].default_value=.08
tc=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=175;q.inputs['Detail'].default_value=4;l.new(tc.outputs['Object'],q.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.22;r.color_ramp.elements[0].color=(.105,.024,.004,1);r.color_ramp.elements[1].position=.78;r.color_ramp.elements[1].color=(.68,.35,.105,1);l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],bs.inputs['Base Color']);mi=n.new('ShaderNodeTexNoise');mi.inputs['Scale'].default_value=880;mi.inputs['Detail'].default_value=3;l.new(tc.outputs['Object'],mi.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00065;b.inputs['Strength'].default_value=.6;l.new(mi.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal']);me.materials.append(m)
normalize(oldpalm,.12,(-.078,0,0));normalize(palm,.12,(.078,0,0))
def stats(o):
 bm=bmesh.new();bm.from_mesh(o.data);unseen=set(bm.verts);components=0
 while unseen:
  components+=1;stack=[unseen.pop()]
  while stack:
   for e in stack.pop().link_edges:
    for v in e.verts:
     if v in unseen:unseen.remove(v);stack.append(v)
 bad=sum(not e.is_manifold for e in bm.edges);bm.free();o.data.calc_loop_triangles()
 return {'triangles':len(o.data.loop_triangles),'connected_components':components,'nonmanifold_edges':bad}
metrics={'bread_v5':stats(oldbread),'bread_v61':stats(new),'palmier_v5':stats(oldpalm),'palmier_v61':stats(palm),'source':{'id':'3DBread003','license':'CC0','url':'https://ambientcg.com/view?id=3DBread003','archive_sha256':hashlib.sha256((R/'source'/'3DBread003-v61.zip').read_bytes()).hexdigest(),'maps':{x.image.name:list(x.image.size) for x in new.data.materials[0].node_tree.nodes if x.type=='TEX_IMAGE'}},'limitations':'Palmier authored, not scanned. Manifold and connectivity do not prove lack of self-intersections or physical realism. Same width within pairs; isolated studio is not production shot.'}
# Neutral controlled studio
bpy.ops.mesh.primitive_plane_add(size=4);floor=bpy.context.object;floor.name='Comparison studio floor';m=material('Neutral graphite',.85);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.075,.075,.075,1);floor.data.materials.append(m)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
cam=s.camera;cam.data.type='ORTHO';cam.data.dof.use_dof=False;cam.data.clip_start=.001;s.view_settings.exposure=0
s.render.resolution_x=1440;s.render.resolution_y=780;s.render.resolution_percentage=100;s.cycles.samples=10
def setup(pair,scale):
 for o in [oldbread,new,oldpalm,palm]:o.hide_render=o not in pair
 cam.location=(0,-.62*scale,.60*scale);aim(cam,(0,0,.025*scale));cam.data.ortho_scale=.64*scale
 for name,pos,energy,size in [('Raking window key',(-.40,-.30,.55),24,.40),('Warm back edge',(.35,.25,.45),20,.30),('Soft camera fill',(.12,-.5,.25),8,.5)]:
  o=s.objects[name];o.location=Vector(pos)*scale;o.data.energy=energy*scale**2;o.data.size=size*scale;o.data.color=(1,.96,.90) if name!='Soft camera fill' else (.94,.97,1);aim(o,(0,0,0))
setup([oldbread,new],1)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-v61-asset-studio.blend'))
for key,pair,scale in [('bread',[oldbread,new],1),('palmier',[oldpalm,palm],.49)]:
 setup(pair,scale);s.render.filepath=str(R/f'evidence/v61-{key}-comparison.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);metrics[key+'_seconds']=time.perf_counter()-t
 (R/'v61-metrics.json').write_text(json.dumps(metrics,indent=2));print('V61',key,json.dumps(metrics),flush=True)
