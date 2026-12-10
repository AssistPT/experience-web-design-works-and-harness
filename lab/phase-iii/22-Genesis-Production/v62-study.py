import bpy,math,json,time,hashlib,bmesh,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent
base=R/'genesis-opening-v5-refined.blend';flour=R/'genesis-opening-v5-flour-only.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base)=='95787fad13b1e3b27ad62c657d4cf0e1768368bb77ce0049b4ad31a93e12133a'
def snapshot(path):
 bpy.ops.wm.open_mainfile(filepath=str(path));s=bpy.context.scene
 obs={}
 for o in s.objects:
  item={'type':o.type,'matrix':[round(float(v),8) for row in o.matrix_world for v in row],'hide_render':o.hide_render}
  if o.type=='MESH':
   co=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',co);item['mesh']=hashlib.sha256(co.tobytes()).hexdigest()
   item['materials']=[m.name for m in o.data.materials if m]
  if o.type=='LIGHT':item['light']=[o.data.energy,o.data.size if o.data.type=='AREA' else 0,list(o.data.color)]
  obs[o.name]=item
 return obs,{'camera':s.camera.name,'lens':s.camera.data.lens,'dof':s.camera.data.dof.use_dof,'focus':s.camera.data.dof.focus_distance,'exposure':s.view_settings.exposure,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'samples':s.cycles.samples}
a,ar=snapshot(base);b,br=snapshot(flour)
changed=[n for n in a.keys()&b.keys() if a[n]!=b[n]];added=sorted(b.keys()-a.keys());removed=sorted(a.keys()-b.keys())
assert changed==['Flour mound'] and len(added)==2 and not removed and ar==br,(changed,added,removed,ar,br)
s=bpy.context.scene
assert s.render.resolution_x==2400 and s.render.resolution_y==450
s.render.use_border=False;s.render.use_crop_to_border=False
metrics={'baseline_sha256':sha(base),'flour_master_sha256':sha(flour),'changed_original_objects':changed,'added_objects':added,'removed_objects':removed,'same_camera_render_settings':ar==br,'settings':br,'limitations':'Snapshot covers object transforms, vertex coordinates, material names, render visibility, light energy/size/color, camera parameters and output settings; not a hash of all shader graphs. Alternate pastry is not a palmier.'}
(R/'v62-metrics.json').write_text(json.dumps(metrics,indent=2))
def render(name):
 s.render.filepath=str(R/'evidence'/name);t=time.perf_counter();bpy.ops.render.render(write_still=True);return time.perf_counter()-t
metrics['flour_full_seconds']=render('v62-flour-full.png');print('FLOUR_FULL',metrics['flour_full_seconds'],flush=True)
(R/'v62-metrics.json').write_text(json.dumps(metrics,indent=2))
folder=R/'source'/'3DPastry003-v62';before=set(s.objects)
bpy.ops.wm.obj_import(filepath=str(next(folder.glob('*.obj'))));objs=[o for o in s.objects if o not in before and o.type=='MESH'];assert len(objs)==1
o=objs[0];o.name='V62 / alternate scanned cinnamon swirl'
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
old=s.objects['Palmier / rolled laminated dough'];lo=Vector([min(v.co[i] for v in o.data.vertices) for i in range(3)]);hi=Vector([max(v.co[i] for v in o.data.vertices) for i in range(3)]);c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));k=.115/max(hi.x-lo.x,hi.y-lo.y)
for v in o.data.vertices:v.co=(v.co-c)*k
o.location=old.location;o.rotation_euler=old.rotation_euler;old.hide_render=True
m=bpy.data.materials.new('V62 / scanned pastry color and normals');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Roughness'].default_value=.65;bs.inputs['Specular IOR Level'].default_value=.32
for suffix in ['Color','NormalGL']:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(next(folder.glob('*_'+suffix+'.jpg'))));t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
 if suffix=='Color':l.new(t.outputs['Color'],bs.inputs['Base Color'])
 else:
  nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.85;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs[0],bs.inputs['Normal'])
o.data.materials.clear();o.data.materials.append(m)
for f in o.data.polygons:f.use_smooth=True
bpy.context.view_layer.update();o.data.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
deps=bpy.context.evaluated_depsgraph_get()
def tree(o):
 e=o.evaluated_get(deps);m=e.to_mesh();t=BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons]);e.to_mesh_clear();return t
t=tree(o);names=['3DBread001','3DBread010','3DBread013','3DBread007','Croissant / Poly Haven','3DCookie001','Cookie / stacked instance','Editorial cloth / visible folds']+[q.name for q in s.objects if q.name.startswith('Concha ')]
hits={name:len(t.overlap(tree(s.objects[name]))) for name in names}
# Exact camera coverage; use same base mesh convention as V5.
cam=s.camera;T=np.array(cam.calc_matrix_camera(deps,x=2400,y=450)@cam.matrix_world.inverted());arr=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',arr);h=np.c_[arr.reshape(-1,3),np.ones(len(arr)//3)]@np.array(o.matrix_world).T@T.T;xy=h[:,:2]/np.maximum(h[:,3,None],1e-9);cov=float(((np.abs(xy)<=1)&(h[:,3,None]>0)).all(1).mean())
metrics['alternate']={'source':'https://ambientcg.com/view?id=3DPastry003','license':'CC0','archive_sha256':sha(R/'source'/'3DPastry003-v62.zip'),'triangles':len(o.data.loop_triangles),'nonmanifold_edges':bad,'width_m':.115,'overlap_pairs':hits,'coverage':cov,'maps':{q.image.name:list(q.image.size) for q in n if q.type=='TEX_IMAGE'}}
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-v62-alt-pastry.blend'))
# Render only central region at native pixel density; not a resized preview.
s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=.31;s.render.border_max_x=.71;s.render.border_min_y=0;s.render.border_max_y=1
metrics['alternate_crop_seconds']=render('v62-pastry-crop.png')
(R/'v62-metrics.json').write_text(json.dumps(metrics,indent=2));print('V62_DONE',json.dumps(metrics),flush=True)
