import bpy, os, math, json, hashlib
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
source=next((root/'source'/'bread').rglob('*.obj'))
bpy.ops.wm.obj_import(filepath=str(source))
obs=[o for o in sc.objects if o.type=='MESH']
assert len(obs)==1, [o.name for o in obs]
o=obs[0];o.name='Bread 007 / source scan'
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
bpy.context.view_layer.update()
bounds=[o.matrix_world@Vector(c) for c in o.bound_box]
lo=Vector(tuple(min(p[i] for p in bounds) for i in range(3)));hi=Vector(tuple(max(p[i] for p in bounds) for i in range(3)))
# Normalize to 13 cm long (published approximate physical size).
s=.13/max(hi.x-lo.x,hi.y-lo.y);o.scale=(s,)*3
o.location=o.location*s+Vector((-(lo.x+hi.x)*s/2,-(lo.y+hi.y)*s/2,-lo.z*s))
bpy.context.view_layer.update()
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for p in o.data.polygons:p.use_smooth=True
def mat(name,c,rough,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
bread=mat('Bread / measured color and tangent normal',(.45,.22,.08),.56)
n=bread.node_tree.nodes;l=bread.node_tree.links;p=n['Principled BSDF'];p.inputs['Specular IOR Level'].default_value=.28
p.inputs['Subsurface Weight'].default_value=.035;p.inputs['Subsurface Scale'].default_value=.0025;p.inputs['Subsurface Radius'].default_value=(1,.42,.16)
for suffix in ('Color','NormalGL'):
 tex=n.new('ShaderNodeTexImage');path=next(source.parent.glob('*_'+suffix+'.jpg'));tex.image=bpy.data.images.load(str(path));tex.image.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
 if suffix=='Color':
  l.new(tex.outputs['Color'],p.inputs['Base Color'])
  # Use luminance as a restrained roughness proxy, not a scanned roughness map.
  rem=n.new('ShaderNodeMapRange');rem.inputs['From Min'].default_value=.08;rem.inputs['From Max'].default_value=.65;rem.inputs['To Min'].default_value=.72;rem.inputs['To Max'].default_value=.46;l.new(tex.outputs['Color'],rem.inputs['Value']);l.new(rem.outputs['Result'],p.inputs['Roughness'])
 else:
  nn=n.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.65;l.new(tex.outputs['Color'],nn.inputs['Color']);l.new(nn.outputs['Normal'],p.inputs['Normal'])
o.data.materials.clear();o.data.materials.append(bread)
# A dark studio and asymmetric presentation plate, not another tunnel.
bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=.108,depth=.008,location=(0,0,-.0045))
plate=bpy.context.object;plate.name='Matte ceramic presentation plate'
pm=mat('Hand-finished dark ceramic',(.025,.034,.037),.37,.04)
pn=pm.node_tree.nodes;pl=pm.node_tree.links;pp=pn['Principled BSDF'];noise=pn.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=150;noise.inputs['Detail'].default_value=3;tc=pn.new('ShaderNodeTexCoord');pl.new(tc.outputs['Generated'],noise.inputs['Vector']);b=pn.new('ShaderNodeBump');b.inputs['Strength'].default_value=.13;b.inputs['Distance'].default_value=.00018;pl.new(noise.outputs['Fac'],b.inputs['Height']);pl.new(b.outputs['Normal'],pp.inputs['Normal'])
plate.data.materials.append(pm)
b=plate.modifiers.new('Rounded lip','BEVEL');b.width=.0019;b.segments=4;plate.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
for p in plate.data.polygons:p.use_smooth=True
bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,-.009))
floor=bpy.context.object;floor.name='Charcoal seamless background';floor.data.materials.append(mat('Charcoal matte',(.012,.018,.021),.86))
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,target,energy,size,color,shape='DISK',sy=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;d.shape=shape
 if sy:d.size_y=sy
 d.color=color;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=loc;aim(o,target);return o
key=area('Key / raking daylight',(-.16,-.16,.22),(0,0,.025),5.5,.14,(1,.90,.76),'RECTANGLE',.22)
rim=area('Rim / crust edge',(.10,.13,.17),(0,0,.023),6,.095,(1,.79,.52))
fill=area('Fill / soft neutral',(.18,-.10,.10),(0,0,.025),.65,.14,(.82,.91,1))
world=bpy.data.worlds.new('Dark neutral environment');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.13,.15,1);world.node_tree.nodes['Background'].inputs[1].default_value=.10;sc.world=world
d=bpy.data.cameras.new('Art-directed portrait');cam=bpy.data.objects.new('Art-directed portrait',d);sc.collection.objects.link(cam);sc.camera=cam;d.clip_start=.005
def camera(loc,target,lens,stop=9):
 cam.location=loc;aim(cam,target);d.lens=lens;d.dof.use_dof=True;d.dof.focus_distance=(Vector(loc)-Vector(target)).length;d.dof.aperture_fstop=stop
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5
sc.render.resolution_x=720;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.2
camera((.16,-.29,.19),(0,0,.023),72)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'bread-casting.blend'))
def render(name):
 sc.render.filepath=str(root/'evidence'/(name+'.png'));bpy.ops.render.render(write_still=True)
render('hero')
# Same light with a closer camera, no artificial detail generation.
camera((.072,-.155,.085),(.008,-.003,.027),82,11);render('macro')
camera((.16,-.29,.19),(0,0,.023),72);d.dof.use_dof=False
# Clay of source mesh, no base color or normal texture.
sc.view_layers[0].material_override=mat('Neutral clay',(.42,.42,.42),.68);render('clay');sc.view_layers[0].material_override=None
o.data.calc_loop_triangles()
metrics={'asset':'ambientCG 3DBread007 HQ-2K-JPG','source_url':'https://ambientcg.com/view?id=3DBread007','license':'CC0 per source','source_triangles':len(o.data.loop_triangles),'vertices':len(o.data.vertices),'dimensions_m':list(o.dimensions),'uv_layers':len(o.data.uv_layers),'render_resolution':[720,480],'renders':['hero','macro','clay'],'map_policy':'source albedo and normal GL; roughness derived from luminance as heuristic; no AO multiplication or displacement; no claim measured roughness','source_zip_sha256':hashlib.sha256((root/'source'/'bread.zip').read_bytes()).hexdigest(),'limits':'sourced reference, not company product; no runtime parity; no full threshold reconstruction'}
(root/'metrics.json').write_text(json.dumps(metrics,indent=2))
print('CASTING_READY',json.dumps(metrics),flush=True)
