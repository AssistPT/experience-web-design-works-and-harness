import bpy,math,random,json,hashlib,time,bmesh
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;random.seed(27)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def material(name,color,rough=.6):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;return m
def texture(mat,folder):
 n=mat.node_tree.nodes;l=mat.node_tree.links;p=n['Principled BSDF']
 for suffix in ['Color','NormalGL','Roughness','Displacement']:
  matches=list(folder.rglob('*_'+suffix+'.jpg'))
  if not matches:continue
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(matches[0]));t.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
  if suffix=='Color':l.new(t.outputs['Color'],p.inputs['Base Color'])
  if suffix=='NormalGL':
   normal=n.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.85;l.new(t.outputs['Color'],normal.inputs['Color']);l.new(normal.outputs['Normal'],p.inputs['Normal'])
  if suffix=='Roughness':l.new(t.outputs['Color'],p.inputs['Roughness'])
 return {i.name:list(i.size) for i in bpy.data.images if i.source=='FILE'}
records=[];food=[]
def import_food(id,folder,width,pos,angle,archive):
 source=next(folder.rglob('*.obj'));before=set(sc.objects);bpy.ops.wm.obj_import(filepath=str(source));objs=[o for o in sc.objects if o not in before and o.type=='MESH']
 if not objs:raise RuntimeError(id)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 if len(objs)>1:bpy.ops.object.join()
 o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 verts=[v.co.copy() for v in o.data.vertices];lo=Vector([min(v[i] for v in verts) for i in range(3)]);hi=Vector([max(v[i] for v in verts) for i in range(3)]);s=width/max(hi.x-lo.x,hi.y-lo.y)
 center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
 for v in o.data.vertices:v.co=(v.co-center)*s
 o.location=pos;o.rotation_euler.z=angle;o.name=id
 mat=material(id+' / scan color and normal',(.48,.25,.09),.61);p=mat.node_tree.nodes['Principled BSDF'];p.inputs['Specular IOR Level'].default_value=.32;p.inputs['Subsurface Weight'].default_value=.025;p.inputs['Subsurface Scale'].default_value=.002
 texture(mat,source.parent);o.data.materials.clear();o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 o.data.calc_loop_triangles();bm=bmesh.new();bm.from_mesh(o.data);non=sum(not e.is_manifold for e in bm.edges);bm.free()
 maps={n.image.name:list(n.image.size) for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'}
 records.append({'asset':id,'url':'https://ambientcg.com/view?id='+id,'license':'CC0','triangles':len(o.data.loop_triangles),'vertices':len(o.data.vertices),'nonmanifold_edges':non,'maps':maps,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'scale_m':width,'roughness':'constant unless source roughness exists'})
 food.append(o);return o
old=R.parent.parent/'Phase-II'/'12-Asset-Casting'/'source'
layout=[('3DBread001',.235,(-.035,.075,0),-.25),('3DBread010',.20,(.20,.09,0),.55),('3DBread013',.18,(-.245,.025,0),-.32),('3DCookie001',.092,(.20,-.125,0),.20)]
for id,width,loc,rot in layout:
 folder=R/'source'/id;archive=R/'source'/(id+'.zip')
 if folder.exists() and archive.exists() and list(folder.rglob('*.obj')):import_food(id,folder,width,loc,rot,archive)
roll=import_food('3DBread007',old/'bread',.135,(-.11,-.12,0),-.55,old/'bread.zip')
if len(food)<3:raise RuntimeError('minimum three distinct sourced food assets')
# Stage geometry: physical countertop, individually beveled oak slats, backdrop.
def noise_mat(name,colors,scale,rough,bump=.001,stretch=(1,1,1)):
 m=material(name,colors[0],rough);n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=stretch;l.new(tc.outputs['Object'],vm.inputs[0]);q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=4;l.new(vm.outputs[0],q.inputs['Vector']);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=(*colors[0],1);r.color_ramp.elements[1].position=.82;r.color_ramp.elements[1].color=(*colors[1],1);l.new(q.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=bump;l.new(q.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal']);return m
wood=noise_mat('Dark walnut / anisotropic procedural grain',[(.035,.014,.007),(.16,.073,.031)],16,.49,.0015,(.12,16,3))
wall=noise_mat('Warm mineral plaster',[(.035,.025,.017),(.13,.089,.055)],8,.87,.002)
linen=noise_mat('Woven flax / fine fibre relief',[(.045,.033,.025),(.16,.12,.087)],1250,.95,.00016)
ceramic=noise_mat('Unglazed brown ceramic',[(.045,.025,.013),(.19,.099,.045)],110,.65,.0008)
def box(name,loc,dim,mat,bevel=.003):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);b=o.modifiers.new('Beveled joinery','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
box('Walnut tabletop',(0,0,-.035),(2,1.25,.07),wood)
box('Plaster rear wall',(0,.65,.60),(3,.05,1.4),wall)
for i in range(11):box('Oak slat %02d'%i,(-.65+i*.048,.613,.60),(.031,.025,1.2),wood,.001)
# Authored cloth mesh, shaped folds; thickness and subdivision produce real silhouette.
verts=[];faces=[];nx,ny=72,56
for j in range(ny+1):
 v=j/ny
 for i in range(nx+1):
  u=i/nx;x=-.51+.32*u;y=-.31+.45*v
  z=.008+.045*(.5+.5*math.sin(u*19+v*5+math.sin(v*8)))*math.sin(math.pi*u)**.55+.008*math.sin(v*23+u*12)
  verts.append((x,y,max(.002,z)))
for j in range(ny):
 for i in range(nx):
  k=j*(nx+1)+i;faces.append((k,k+1,k+nx+2,k+nx+1))
me=bpy.data.meshes.new('Folded linen topology');me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new('Folded linen',me);sc.collection.objects.link(ob);ob.data.materials.append(linen);ob.modifiers.new('Subdivided drape','SUBSURF').levels=1;ob.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.001
for p in me.polygons:p.use_smooth=True
# Closed profile thrown bowl with real inner wall and rounded lip.
prof=[(0,.004),(.041,.004),(.064,.014),(.079,.039),(.086,.067),(.085,.072),(.079,.073),(.076,.067),(.069,.041),(.054,.021),(.033,.012),(0,.012)]
v=[];f=[];steps=96
for rr,z in prof:
 for i in range(steps):
  a=i/steps*math.tau;v.append((.39+rr*math.cos(a),.115+rr*math.sin(a),z))
for j in range(len(prof)-1):
 for i in range(steps):f.append((j*steps+i,j*steps+(i+1)%steps,(j+1)*steps+(i+1)%steps,(j+1)*steps+i))
me=bpy.data.meshes.new('Thrown ceramic bowl');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('Flour bowl',me);sc.collection.objects.link(o);me.materials.append(ceramic)
for p in me.polygons:p.use_smooth=True
flour=noise_mat('Flour / fine powder relief',[(.54,.43,.28),(.82,.72,.52)],850,.98,.001)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(.39,.115,.062));o=bpy.context.object;o.name='Flour mound';o.scale=(.072,.071,.021);o.data.materials.append(flour)
for p in o.data.polygons:p.use_smooth=True
# Actual tiny flour crumbs clustered in foreground; single joined mesh.
crumb=material('Dry crumbs',(.42,.22,.075),.91);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1);proto=bpy.context.object;proto.hide_render=True
for i in range(330):
 o=proto.copy();o.data=proto.data;sc.collection.objects.link(o);o.hide_render=False;o.location=(random.uniform(-.36,.4),random.uniform(-.29,-.195),random.uniform(.001,.004));r=random.uniform(.0006,.0035);o.scale=(r*1.4,r,r*.7);o.rotation_euler=(random.random(),random.random(),random.random()*6)
proto.data.materials.append(crumb)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,target,power,size,color):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target)
light('Raking window key',(-.47,-.16,.49),(0,0,.055),100,.37,(1,.87,.68))
light('Warm back edge',(.27,.37,.43),(0,.02,.055),120,.28,(1,.74,.48))
light('Soft camera fill',(.43,-.58,.24),(0,0,.03),19,.58,(.84,.92,1))
world=bpy.data.worlds.new('Warm dark studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.15,.12,1);world.node_tree.nodes['Background'].inputs[1].default_value=.19;sc.world=world
d=bpy.data.cameras.new('Genesis opening camera');cam=bpy.data.objects.new('Genesis opening camera',d);sc.collection.objects.link(cam);sc.camera=cam;cam.location=(.035,-1.05,.34);aim(cam,(.01,.005,.055));d.lens=44;d.clip_start=.005;d.dof.use_dof=True;d.dof.focus_distance=(cam.location-Vector((.01,.02,.05))).length;d.dof.aperture_fstop=10
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=0
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening.blend'))
metrics={'hero_assets':records,'distinct_hero_assets':len(food),'hero_triangles':sum(x['triangles'] for x in records),'scene_mesh_objects':sum(o.type=='MESH' for o in sc.objects),'master_resolution':[1920,1080],'samples':12,'provenance':'CC0 reference assets, not company product scans; procedural authored stage, linen, flour, ceramic. Roughness may be heuristic; not exact generated reference.'}
(R/'metrics.json').write_text(json.dumps(metrics,indent=2));print('MASTER_SAVED',json.dumps(metrics),flush=True)
sc.render.resolution_percentage=50;sc.cycles.samples=6;sc.render.filepath=str(R/'evidence'/'opening-draft.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('DRAFT_SECONDS',time.perf_counter()-t,flush=True)
