import bpy,math,random,json,time,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;random.seed(81)
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v3.blend'));sc=bpy.context.scene
cloth=sc.objects['Folded linen'];heroes=[sc.objects[n] for n in ['3DBread001','3DBread010','3DBread013','3DBread007','3DCookie001','Croissant / Poly Haven']]
def tree(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(p.vertices) for p in m.polygons];t=BVHTree.FromPolygons(v,f,all_triangles=False);e.to_mesh_clear();return t
def intersects():
 bpy.context.view_layer.update();t=tree(cloth);return {o.name:len(t.overlap(tree(o))) for o in heroes}
before=intersects()
# Remove cloth intersection using real geometric placement rather than masking.
cloth.scale.x=.66;cloth.scale.y=.58;cloth.location.x=-.115;cloth.location.y=-.17
after=intersects()
for _ in range(12):
 if not sum(after.values()):break
 cloth.location.x-=.015;cloth.location.y-=.012;after=intersects()
assert sum(after.values())==0,after
def source_pbr(id,name,tint,uvscale):
 folder=R/'source'/id;m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(uvscale,uvscale,1);l.new(tc.outputs['UV'],mapping.inputs['Vector'])
 for suffix in ['Color','NormalGL','Roughness']:
  f=next(folder.glob('*_'+suffix+'.jpg'));im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color';t=n.new('ShaderNodeTexImage');t.image=im;l.new(mapping.outputs[0],t.inputs['Vector'])
  if suffix=='Color':
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);l.new(t.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
  elif suffix=='NormalGL':
   nn=n.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.8;l.new(t.outputs['Color'],nn.inputs['Color']);l.new(nn.outputs[0],p.inputs['Normal'])
  else:l.new(t.outputs['Color'],p.inputs['Roughness'])
 return m
def planar(o,axes,units):
 me=o.data;uv=me.uv_layers.active or me.uv_layers.new(name='Physical scale UV')
 for p in me.polygons:
  for li in p.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/units,v[axes[1]]/units)
wood=source_pbr('Wood051','Espresso wood / source PBR',(.74,.64,.49),1)
table=sc.objects['Walnut tabletop'];planar(table,(0,1),.8);table.data.materials.clear();table.data.materials.append(wood)
for o in sc.objects:
 if o.name.startswith('Oak slat'):planar(o,(0,2),.8);o.data.materials.clear();o.data.materials.append(wood)
fabric=source_pbr('Fabric030','Dark woven linen / source PBR',(.30,.24,.19),1);planar(cloth,(0,1),.18);cloth.data.materials.clear();cloth.data.materials.append(fabric)
p=fabric.node_tree.nodes['Principled BSDF'];p.inputs['Sheen Weight'].default_value=.22
# Croissant: glazing is art-directed, keep original roughness but compress
# range and use a subtle coat response. No invented source displacement.
m=sc.objects['Croissant / Poly Haven'].data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Coat Weight'].default_value=.23;p.inputs['Coat Roughness'].default_value=.32
link=p.inputs['Roughness'].links[0];src=link.from_socket;l.remove(link);q=n.new('ShaderNodeMapRange');q.inputs['From Min'].default_value=0;q.inputs['From Max'].default_value=1;q.inputs['To Min'].default_value=.28;q.inputs['To Max'].default_value=.52;l.new(src,q.inputs['Value']);l.new(q.outputs[0],p.inputs['Roughness'])
link=p.inputs['Base Color'].links[0];src=link.from_socket;l.remove(link);h=n.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.78;h.inputs['Saturation'].default_value=1.22;l.new(src,h.inputs['Color']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(1,.70,.36,1);l.new(h.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
# Flour is a rough, irregular mound (not a smooth cream dome).
fl=sc.objects['Flour mound'];fl.scale.z*=1.30;tex=bpy.data.textures.new('Flour mound coarse irregularity',type='CLOUDS');tex.noise_scale=.15;mod=fl.modifiers.new('Flour relief','DISPLACE');mod.texture=tex;mod.strength=.085;mod.mid_level=.5
# Set ceramic source visual: warmer, subtly uneven. Add a sculpted rear vase
# with a closed lathed profile, as a background prop.
profile=[(.025,0),(.035,.009),(.052,.025),(.066,.062),(.063,.115),(.047,.152),(.032,.174),(.032,.207),(.038,.212),(.038,.218),(.029,.218),(.027,.203),(.026,.174),(.040,.149),(.056,.115),(.058,.062),(.044,.028),(.027,.012)]
v=[];f=[];N=72
for r,z in profile:
 for j in range(N):
  a=j/N*math.tau;v.append((.338+r*math.cos(a),.267+r*math.sin(a),z))
for i in range(len(profile)-1):
 for j in range(N):f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
# close at bottom with n-gons
f.append(tuple(reversed(range(N))));f.append(tuple(range((len(profile)-1)*N,len(profile)*N)))
mesh=bpy.data.meshes.new('Hand turned vase profile');mesh.from_pydata(v,[],f);mesh.update();o=bpy.data.objects.new('Rear ceramic vase',mesh);sc.collection.objects.link(o);o.data.materials.append(bpy.data.materials['Unglazed brown ceramic'])
for p in mesh.polygons:p.use_smooth=True
# Background dry stalks, individually placed real curves; not a botanical scan.
def mat(name,col):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=.78;return m
straw=mat('Dry straw',(.38,.19,.047));grain=mat('Dry golden husks',(.49,.28,.082))
for i in range(13):
 angle=(i/13)*math.tau;h=random.uniform(.11,.21);dx=random.uniform(.025,.075)*math.cos(angle);dy=random.uniform(.025,.075)*math.sin(angle);base=Vector((.338+dx*.13,.267+dy*.13,.195));tip=base+Vector((dx,dy,h))
 cu=bpy.data.curves.new('Dry stem curve','CURVE');cu.dimensions='3D';cu.bevel_depth=.00075;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(8)
 for k,p in enumerate(sp.points):
  t=k/8;p.co=(*(base.lerp(tip,t)+Vector((dx*.13*math.sin(t*math.pi),dy*.13*math.sin(t*math.pi),0))),1)
 ob=bpy.data.objects.new('Dry stalk',cu);sc.collection.objects.link(ob);cu.materials.append(straw)
 for j in range(7):
  t=.68+j*.045;pt=base.lerp(tip,t);side=-1 if j%2 else 1
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=pt+Vector((side*.003,.001,0)));ob=bpy.context.object;ob.name='Dry husk';ob.scale=(.003,.002,.008);ob.rotation_euler.y=side*.48;ob.data.materials.append(grain)
# Raking highlights and a more cinematic background.
sc.objects['Warm back edge'].data.size=.13;sc.objects['Warm back edge'].data.energy=22
sc.objects['Raking window key'].data.energy=12
sc.camera.data.dof.aperture_fstop=10
sc.render.resolution_percentage=100;sc.cycles.samples=12
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v4.blend'))
meta={'cloth_triangle_overlap_pairs_before':before,'cloth_triangle_overlap_pairs_after':after,'method':'world-space evaluated mesh BVH triangle overlap, not containment or all-scene collision detection','source_maps':{id:{'sha256':hashlib.sha256((R/'source'/(id+'.zip')).read_bytes()).hexdigest(),'resolution':[2048,2048],'license':'CC0','url':'https://ambientcg.com/view?id='+id} for id in ['Wood051','Fabric030']},'croissant':'art-directed coat and roughness remapping, original 4K normal/color retained','background':'authored vase and stylized stalks, not scanned wheat','resolution':[1920,1080],'samples':12}
(R/'v4-metrics.json').write_text(json.dumps(meta,indent=2));print('V4_SAVED',json.dumps(meta),flush=True)
sc.render.filepath=str(R/'evidence'/'opening-v4-1080.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('V4_SECONDS',time.perf_counter()-t,flush=True)
