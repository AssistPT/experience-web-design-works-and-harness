import bpy,math,time,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-refined.blend'));sc=bpy.context.scene
# Match the concept's dark toasted palette with reversible look-development
# grading, not a claim of recovered measured albedo.
for id,fac,tint,sat in [('3DBread001',.64,(1,.58,.32),1.12),('3DBread010',.73,(1,.76,.48),1.12),('3DBread013',.72,(1,.79,.57),1.05),('3DBread007',.79,(1,.66,.37),1.08),('3DCookie001',.79,(1,.73,.45),1.06)]:
 m=sc.objects[id].data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];link=p.inputs['Base Color'].links[0];src=link.from_socket;l.remove(link)
 h=n.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=fac;l.new(src,h.inputs['Color'])
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);l.new(h.outputs[0],mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
# Source-derived croissant, with original 4K maps and material.
S=R/'source'/'croissant';blend=S/'croissant_4k.blend'
with bpy.data.libraries.load(str(blend),link=False) as (a,b):b.objects=list(a.objects)
obs=[o for o in b.objects if o and o.type=='MESH']
assert obs,'missing croissant mesh'
for o in obs:sc.collection.objects.link(o)
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0]
if len(obs)>1:bpy.ops.object.join()
o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
v=[v.co.copy() for v in o.data.vertices];lo=Vector([min(p[i] for p in v) for i in range(3)]);hi=Vector([max(p[i] for p in v) for i in range(3)]);s=.205/max(hi.x-lo.x,hi.y-lo.y);center=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
for v in o.data.vertices:v.co=(v.co-center)*s
o.name='Croissant / Poly Haven';o.location=(-.095,-.122,.001);o.rotation_euler.z=-.18
for p in o.data.polygons:p.use_smooth=True
# Bind original maps explicitly to avoid path remapping ambiguity.
m=bpy.data.materials.new('Croissant / source diffuse normal roughness');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];p.inputs['Subsurface Weight'].default_value=.02;p.inputs['Subsurface Scale'].default_value=.0018
for suffix,target,linear in [('diff','Base Color',False),('nor_gl','Normal',True),('rough','Roughness',True)]:
 f=next((S/'textures').glob('croissant_'+suffix+'_4k.*'));im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='Non-Color' if linear else 'sRGB';tex=n.new('ShaderNodeTexImage');tex.image=im
 if suffix=='nor_gl':
  norm=n.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=1.;l.new(tex.outputs['Color'],norm.inputs['Color']);l.new(norm.outputs[0],p.inputs[target])
 else:l.new(tex.outputs['Color'],p.inputs[target])
o.data.materials.clear();o.data.materials.append(m);o.data.calc_loop_triangles();tris=len(o.data.loop_triangles)
# Move the small roll back to prevent overlap with the new pastry.
sc.objects['3DBread007'].location=(-.22,-.085,0)
sc.objects['3DBread013'].location=(-.235,.065,0)
# Increase real surface texture visibility through raking key, not pixel upscaling.
light=sc.objects['Raking window key'];light.data.energy=11;light.data.color=(1,.86,.69);light.data.size=.25
sc.objects['Warm back edge'].data.energy=24;sc.objects['Soft camera fill'].data.energy=1.4
sc.view_settings.exposure=-.42
# Add textile micro-weave from two perpendicular wave fields. Detail is
# procedural bump and colour, not a sourced textile scan.
mat=bpy.data.materials['Woven flax / fine fibre relief'];n=mat.node_tree.nodes;l=mat.node_tree.links;p=n['Principled BSDF'];tc=n.new('ShaderNodeTexCoord');ws=[]
for direction in ['X','Y']:
 w=n.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction=direction;w.inputs['Scale'].default_value=570.;w.inputs['Distortion'].default_value=1.5;l.new(tc.outputs['Object'],w.inputs['Vector']);ws.append(w)
q=n.new('ShaderNodeMath');q.operation='MULTIPLY';l.new(ws[0].outputs['Color'],q.inputs[0]);l.new(ws[1].outputs['Color'],q.inputs[1]);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00013;b.inputs['Strength'].default_value=.55;l.new(q.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
# Lower camera slightly and tighten stage while preserving bowl and surrounding
# texture; separate full-HD master from low-resolution comparison renders.
cam=sc.camera;cam.location=(.01,-.82,.235);target=Vector((.015,.025,.074));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43;cam.data.dof.focus_distance=(cam.location-Vector((.015,.015,.07))).length;cam.data.dof.aperture_fstop=9
sc.render.resolution_percentage=100;sc.cycles.samples=12
# Unused MTL images should not inflate packed source; retained material images
# are packed, unused orphan images removed only in new scene.
for im in list(bpy.data.images):
 if im.users==0 and im.type=='IMAGE':bpy.data.images.remove(im)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v3.blend'))
meta={'source':'https://polyhaven.com/a/croissant','license':'CC0','triangles':tris,'files':{str(p.relative_to(S)):hashlib.sha256(p.read_bytes()).hexdigest() for p in S.rglob('*') if p.is_file()},'grading':'art-directed toast tint; not measured food albedo','resolution':[1920,1080],'samples':12}
(R/'v3-metrics.json').write_text(json.dumps(meta,indent=2));print('V3_SAVED',json.dumps(meta),flush=True)
sc.render.filepath=str(R/'evidence'/'opening-v3-1080.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('FULLHD_SECONDS',time.perf_counter()-t,flush=True)
