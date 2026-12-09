import bpy, os, json, math, numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'..','03-Architectural-Aperture','aperture-refined.blend'))
sc=bpy.context.scene
# Static lighting exercise: neutral diffuse proxy of actual architectural geometry.
# Preserve original scene separately. A unique atlas encodes direct and indirect
# diffuse lighting, not specular, original PBR or dynamic shadows.
names=[o.name for o in sc.objects if o.type=='MESH' and o.name not in ('Studio floor','Studio infinity cove')]
bpy.ops.object.select_all(action='DESELECT')
copies=[]
for name in names:
    o=sc.objects[name]; c=o.copy();c.data=o.data.copy();sc.collection.objects.link(c)
    o.hide_render=True;o.hide_set(True);c.hide_render=False;c.hide_set(False)
    bpy.context.view_layer.objects.active=c;c.select_set(True)
    bpy.ops.object.convert(target='MESH')
    c.select_set(False);copies.append(c)
for o in copies:o.select_set(True)
bpy.context.view_layer.objects.active=copies[0]
bpy.ops.object.join()
proxy=bpy.context.object;proxy.name='Static aperture / unique lighting atlas'
proxy.data.materials.clear()
m=bpy.data.materials.new('Neutral diffuse receiver');m.use_nodes=True
p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.8,.8,.8,1);p.inputs['Roughness'].default_value=1;p.inputs['Specular IOR Level'].default_value=0
proxy.data.materials.append(m)
for poly in proxy.data.polygons:poly.material_index=0
# Remove old tiled UV and create nonoverlapping-atlas candidate.
while proxy.data.uv_layers:proxy.data.uv_layers.remove(proxy.data.uv_layers[0])
proxy.data.uv_layers.new(name='Lightmap')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.015)
bpy.ops.object.mode_set(mode='OBJECT')
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.render.bake.use_selected_to_active=False;sc.render.bake.margin=4
sc.render.bake.use_pass_direct=True;sc.render.bake.use_pass_indirect=True;sc.render.bake.use_pass_color=False
im=bpy.data.images.new('Diffuse irradiance atlas',width=1024,height=1024,alpha=False,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;m.node_tree.nodes.active=node
bpy.ops.object.bake(type='DIFFUSE')
im.filepath_raw=os.path.join(root,'irradiance.exr');im.file_format='OPEN_EXR';im.save()
# Encode a display-ready texture using Blender's scene view transform, for a
# controlled unlit reproduction; this is not an HDR runtime lightmap.
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
im.save_render(os.path.join(root,'irradiance.png'),scene=sc)
sc.render.resolution_x=720;sc.render.resolution_y=720;sc.render.resolution_percentage=100;sc.render.film_transparent=True
# Hide studio floor for both comparisons AFTER baking, preserving its bounced light.
for name in ('Studio floor','Studio infinity cove'):sc.objects[name].hide_render=True
sc.render.filepath=os.path.join(root,'evidence','direct-reference.png');bpy.ops.render.render(write_still=True)
# Replay baked linear irradiance with emission shader, multiply neutral albedo.
n=m.node_tree.nodes;l=m.node_tree.links;out=n.get('Material Output')
em=n.new('ShaderNodeEmission');mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.inputs['Scale'].default_value=.8
l.new(node.outputs['Color'],mul.inputs[0]);l.new(mul.outputs['Vector'],em.inputs[0]);l.new(em.outputs[0],out.inputs['Surface'])
sc.render.filepath=os.path.join(root,'evidence','baked-replay.png');bpy.ops.render.render(write_still=True)
# GLB carries unique UV only; runtime material supplied separately.
bpy.ops.object.select_all(action='DESELECT');proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
bpy.ops.export_scene.gltf(filepath=os.path.join(root,'lightmap-proxy.glb'),export_format='GLB',use_selection=True,export_materials='NONE')
cam=sc.camera
def gl(v):return [v.x,v.z,-v.y]
mat=cam.matrix_world;forward=mat.to_quaternion() @ Vector((0,0,-1));up=mat.to_quaternion() @ Vector((0,1,0))
metrics={'atlas':[1024,1024],'bake':'Cycles diffuse direct+indirect, without albedo; static neutral receiver','objects_combined':len(names),'triangles':sum(len(p.vertices)-2 for p in proxy.data.polygons),'camera':{'position':gl(cam.location),'target':gl(cam.location+forward),'up':gl(up),'fov':math.degrees(cam.data.angle_x)},'files':{'glb':os.path.getsize('lightmap-proxy.glb'),'exr':os.path.getsize('irradiance.exr'),'png':os.path.getsize('irradiance.png')},'limitations':'unique smart UV atlas, not measured overlap; floor hidden for reference after bake, so bounce mismatch; neutral material only, no PBR/specular parity; png display encoded separately'}
with open('evidence/metrics.json','w') as f:json.dump(metrics,f,indent=2)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'lightmap-study.blend'))
print('LIGHTMAP_READY',json.dumps(metrics),flush=True)
