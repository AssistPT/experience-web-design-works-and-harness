import bpy,math,json,time
from pathlib import Path
from mathutils import Vector
from mathutils.noise import noise_vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening-v5.blend'));sc=bpy.context.scene;cam=sc.camera
# Rebalance the composition to expose the foreground and lower the giant vase.
cam.location=(.01,-1.23,.205);aim=lambda o,t:setattr(o,'rotation_euler',(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler());aim(cam,(.005,.006,.069));cam.data.lens=40;cam.data.dof.focus_distance=1.23;cam.data.dof.aperture_fstop=11
sc.objects['Croissant / Poly Haven'].location.y=-.08
sc.objects['Palmier / rolled laminated dough'].location.y=-.125
sc.objects['3DCookie001'].location.y=-.08;sc.objects['Cookie / stacked instance'].location.y=-.08
# Replace rigid tile edges with independently softened, noisy sugar forms.
for o in sc.objects:
 if '/ segmented shell' in o.name:
  select=lambda obj:(bpy.ops.object.select_all(action='DESELECT'),obj.select_set(True),setattr(bpy.context.view_layer.objects,'active',obj))
  select(o);be=o.modifiers.new('Soft baked shell edges','BEVEL');be.width=.001;be.segments=3;be.limit_method='ANGLE';be.angle_limit=.55
  # Subtle sculpted cracks and irregularity at real geometry scale.
  o.data.update();v=list(o.data.vertices);co=[]
  for p in v:
   q=p.co.copy();q.z+=noise_vector(Vector((q.x*450,q.y*450,q.z*450)))[0]*.00065;co.extend(q)
  o.data.vertices.foreach_set('co',co);o.data.update()
# Hero loaf still uses an existing source scan. Strengthen browning rather than
# calling it a new scan or inventing an albedo measurement.
o=sc.objects['3DBread007'];m=o.data.materials[0];n=m.node_tree.nodes;l=m.node_tree.links;p=n['Principled BSDF'];src=p.inputs['Base Color'].links[0].from_socket;l.remove(p.inputs['Base Color'].links[0]);h=n.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.64;h.inputs['Saturation'].default_value=1.12;l.new(src,h.inputs['Color']);l.new(h.outputs['Color'],p.inputs['Base Color'])
# Retain source color on seeded bread, but richer, darker look development.
for name in ['3DBread001','3DBread010','3DBread013']:
 p=sc.objects[name].data.materials[0].node_tree.nodes['Principled BSDF'];n=sc.objects[name].data.materials[0].node_tree.nodes;l=sc.objects[name].data.materials[0].node_tree.links;src=p.inputs['Base Color'].links[0].from_socket;l.remove(p.inputs['Base Color'].links[0]);h=n.new('ShaderNodeHueSaturation');h.inputs['Value'].default_value=.64;h.inputs['Saturation'].default_value=1.13;l.new(src,h.inputs['Color']);l.new(h.outputs['Color'],p.inputs['Base Color'])
# Reduce vase scale (mesh built in world coordinates); transform its origin at
# its own footprint, so it remains at the right side.
o=sc.objects['Rear ceramic vase'];o.scale=(.72,.72,.72);o.location.x+=.095;o.location.y+=.07
# Source linen was too pale under the key. Darken PBR base tint without changing maps.
m=bpy.data.materials['Dark woven linen / source PBR'];n=m.node_tree.nodes
for q in n:
 if q.type=='MIX_RGB' and q.blend_type=='MULTIPLY':q.inputs[2].default_value=(.11,.075,.045,1)
# Maintain warmer backlight and limit the frontal specular blowout.
sc.objects['Raking window key'].data.energy=7.5;sc.objects['Warm back edge'].data.energy=25;sc.objects['Soft camera fill'].data.energy=1.1
# Actual projected mesh bounds of foreground objects; check all vertices.
bpy.context.view_layer.update();res={}
for name in ['Croissant / Poly Haven','Palmier / rolled laminated dough','3DCookie001','Cookie / stacked instance']:
 o=sc.objects[name];pts=[world_to_camera_view(sc,cam,o.matrix_world@v.co) for v in o.data.vertices];inside=sum(0<=p.x<=1 and 0<=p.y<=1 and p.z>0 for p in pts)/len(pts);res[name]=inside
(R/'v5-refinement-metrics.json').write_text(json.dumps({'projected_foreground_vertex_coverage':res,'scope':'mesh vertices in camera frustum, not visibility or occlusion; same panoramic output resolution; artistic review required'},indent=2));print('FRAME_COVERAGE',json.dumps(res),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-v5-refined.blend'))
sc.render.filepath=str(R/'evidence/opening-v5-refined.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('REFINED_SECONDS',time.perf_counter()-t,flush=True)
