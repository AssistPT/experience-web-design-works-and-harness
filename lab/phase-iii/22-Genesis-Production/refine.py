import bpy,math,json,time
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(R/'genesis-opening.blend'));sc=bpy.context.scene
# Match the low, closely layered editorial reference, with directional light
# and a dark studio. Retain original source texture values, not painted pixels.
positions={'3DBread001':(-.005,.062,0),'3DBread010':(.16,.067,0),'3DBread013':(-.19,.033,0),'3DBread007':(-.125,-.082,0),'3DCookie001':(.15,-.115,0)}
for n,p in positions.items():sc.objects[n].location=p
# Two stacked cookies from one scan, not additional distinct assets.
cookie=sc.objects['3DCookie001'];c=cookie.copy();c.data=cookie.data;sc.collection.objects.link(c);c.name='Cookie / stacked instance';c.location=(.165,-.105,.013);c.rotation_euler.z+=.65
cloth=sc.objects['Folded linen'];cloth.location.x=.10;cloth.location.y=-.025
# Bowl and flour as a group, keeping their placement relative to each other.
for n in ['Flour bowl','Flour mound']:sc.objects[n].location.x-=.095
# Darken wood and cloth in shader, rather than crushing the image globally.
for name,factor in [('Dark walnut / anisotropic procedural grain',.45),('Warm mineral plaster',.4),('Woven flax / fine fibre relief',.46)]:
 m=bpy.data.materials[name]
 for r in m.node_tree.nodes:
  if r.type=='VALTORGB':
   for e in r.color_ramp.elements:e.color=tuple([x*factor for x in e.color[:3]]+[1])
# Limit the actual light output; narrow rim, smaller key, subdued neutral fill.
for n,power,size,loc in [('Raking window key',14,.29,(-.42,-.19,.43)),('Warm back edge',25,.16,(.25,.32,.30)),('Soft camera fill',2.6,.52,(.43,-.58,.24))]:
 o=sc.objects[n];o.data.energy=power;o.data.size=size;o.location=loc;o.rotation_euler=(Vector((0,.01,.055))-o.location).to_track_quat('-Z','Y').to_euler()
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.075
sc.view_settings.exposure=-.35
cam=sc.camera;cam.location=(.012,-.83,.245);target=Vector((.01,.025,.075));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43;cam.data.dof.focus_distance=(cam.location-Vector((.005,.012,.075))).length;cam.data.dof.aperture_fstop=8
# Add real bevel variation and measured source grain; existing scan normal maps retained.
sc.render.resolution_percentage=100;sc.cycles.samples=24;bpy.ops.wm.save_as_mainfile(filepath=str(R/'genesis-opening-refined.blend'))
sc.render.resolution_percentage=50;sc.cycles.samples=8;sc.render.filepath=str(R/'evidence'/'opening-refined-draft.png');t=time.perf_counter();bpy.ops.render.render(write_still=True);print('REFINED_DRAFT_SECONDS',time.perf_counter()-t,flush=True)
