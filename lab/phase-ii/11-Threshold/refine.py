import bpy, os, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=os.path.dirname(os.path.abspath(__file__));os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'threshold-master.blend'))
sc=bpy.context.scene;cam=sc.camera
# Isolate macro lighting from architecture using Cycles light linking.
receivers=bpy.data.collections.new('Macro lighting receivers');sc.collection.children.link(receivers)
for o in sc.objects:
 if o.name.startswith(('Kernel /','Dust cohort')):receivers.objects.link(o)
for name in ['Grain raking key','Grain rim']:
 sc.objects[name].light_linking.receiver_collection=receivers
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.065
vol=bpy.data.materials['Atmosphere'].node_tree.nodes
next(n for n in vol if n.type=='PRINCIPLED_VOLUME').inputs['Density'].default_value=.005
# Slightly suppress macro directional bump and introduce natural color mottling.
grain=next(o for o in sc.objects if o.name.startswith('Kernel /'))
m=grain.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
for node in n:
 if node.type=='BUMP':node.inputs['Strength'].default_value=.18;node.inputs['Distance'].default_value=.004
old=p.inputs['Base Color'].links[0].from_socket
coord=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=16;noise.inputs['Detail'].default_value=3;l.new(coord.outputs['Generated'],noise.inputs['Vector'])
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.43,.23,.09,1);ramp.color_ramp.elements[1].color=(.88,.68,.35,1);l.new(noise.outputs['Fac'],ramp.inputs[0])
mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.48;l.new(old,mix.inputs[1]);l.new(ramp.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
# Reframe start and end; maintain continuous camera path.
poses=[(1,(.12,-7.05,1.78),(0,-3.1,1.62),43),(22,(-.16,-6.15,1.68),(0,-3.1,1.6),39),(42,(.22,-4.2,1.60),(0,.25,1.64),38),(61,(.13,-1.72,1.58),(0,3.5,1.60),30),(81,(-.12,.78,1.65),(0,6.9,1.5),31),(101,(.36,2.9,1.82),(0,6.9,1.55),38),(121,(.52,4.0,1.92),(0,6.9,1.5),43)]
for f,loc,target,lens in poses:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.focus_distance=(Vector(loc)-Vector(target)).length
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
# Fix visibility of product during early reveal with light cues rather than image overlays.
# Camera clearance from static set only (excludes dissolving grain and dust).
sc.frame_set(1);deps=bpy.context.evaluated_depsgraph_get();verts=[];faces=[]
for o in sc.objects:
 if o.type!='MESH' or o.name.startswith(('Dust cohort','Kernel /','Atmospheric volume')):continue
 ev=o.evaluated_get(deps);me=ev.to_mesh();off=len(verts);verts.extend([ev.matrix_world@v.co for v in me.vertices]);faces.extend([tuple(off+i for i in p.vertices) for p in me.polygons]);ev.to_mesh_clear()
tree=BVHTree.FromPolygons(verts,faces,all_triangles=False)
minimum=999;at=0;distances=[]
for f in range(1,122):
 sc.frame_set(f);nearest=tree.find_nearest(cam.location);d=nearest[3];distances.append(d)
 if d<minimum:minimum=d;at=f
sc.frame_set(1);sc.cycles.samples=20;sc.render.resolution_x=900;sc.render.resolution_y=506
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'threshold-refined.blend'))
for f in [1,22,42,61,81,101,121]:
 sc.frame_set(f);sc.render.filepath=os.path.join(root,'evidence','refined-%03d.png'%f);bpy.ops.render.render(write_still=True)
with open('refinement-metrics.json','w') as f:json.dump({'frames':121,'static_clearance_min':minimum,'at_frame':at,'sampled_per_frame':True,'excluded':'grain, particles, volume; unsigned nearest surface distance, not swept-frustum or intersection proof','resolution':[900,506],'light_linking':True,'changes':'isolated macro lights, reduced atmosphere, mottled material, restrained bump, wider camera framing'},f,indent=2)
print('REFINED_READY',minimum,at,flush=True)
