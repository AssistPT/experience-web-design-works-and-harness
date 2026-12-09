import bpy, os, json, numpy as np
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
os.chdir(R)
bpy.ops.wm.open_mainfile(filepath=str(R/'particle-baseline.blend'))
sc=bpy.context.scene
cache=np.load(R/'particle-cache.npz')
F=cache['positions'];A=cache['visibility'];layers=cache['layer']
# Follow plume, but maintain a compositional anchor at the erosion front.
cam=sc.camera
for f,t in [(1,0),(31,.25),(61,.5),(91,.75),(121,1)]:
 k=round(t*(len(F)-1));live=F[k,A[k]>.5]
 center=np.median(live,axis=0) if len(live) else np.zeros(3)
 q=max(0,(t-.28)/.72);target=Vector((.22+q*float(center[0])*.70,0,q*float(center[2])*.7))
 cam.location=target+Vector((.65,-4.5-1.9*q,1.15+.5*q))
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=49-7*q
 for a in ['location','rotation_euler']:cam.keyframe_insert(a,frame=f)
 cam.data.keyframe_insert('lens',frame=f)
# Dust volume is generated from a subset of the actual moving micro-particles.
# This is a density reconstruction, not a fluid simulation.
for o in sc.objects:
 if not o.name.startswith('FX layer'):continue
 layer=int(o.name.split()[2]);g=o.modifiers[0].node_group;n=g.nodes;l=g.links
 ico=next(x for x in n if x.bl_idname=='GeometryNodeMeshIcoSphere')
 if layer==2:
  ico.inputs['Subdivisions'].default_value=1
  tr=n.new('GeometryNodeTransform');tr.inputs['Scale'].default_value=(1.7,.65,.85)
  sm=next(x for x in n if x.bl_idname=='GeometryNodeSetShadeSmooth')
  l.new(ico.outputs['Mesh'],tr.inputs['Geometry']);l.new(tr.outputs['Geometry'],sm.inputs['Geometry'])
  ins=next(x for x in n if x.bl_idname=='GeometryNodeInstanceOnPoints')
  rv=n.new('FunctionNodeRandomValue');rv.data_type='FLOAT_VECTOR'
  rv.inputs[0].default_value=(0,0,0);rv.inputs[1].default_value=(6.28,6.28,6.28)
  # vector output explicitly selected
  l.new(rv.outputs[0],ins.inputs['Rotation'])
 if layer==0:
  # Keep original small instanced dust and add a low-density VDB grid.
  pt=next(x for x in n if x.bl_idname=='GeometryNodeMeshToPoints')
  mul=next(x for x in n if x.bl_idname=='ShaderNodeMath')
  pv=n.new('GeometryNodePointsToVolume');pv.resolution_mode='VOXEL_SIZE'
  pv.inputs['Voxel Size'].default_value=.065;pv.inputs['Density'].default_value=.18
  # Per-cohort activation controls volume radius so unopened cohorts stay hidden.
  r=n.new('ShaderNodeMath');r.operation='MULTIPLY'
  for k in range(len(F)):
   r.inputs[0].default_value=mul.inputs[1].default_value if False else 0
   # Read existing animated multiplier at the exact cached frame.
   sc.frame_set(1+k*5);r.inputs[0].default_value=mul.inputs[1].default_value;r.inputs[0].keyframe_insert('default_value',frame=1+k*5)
  r.inputs[1].default_value=.045
  l.new(r.outputs[0],pv.inputs['Radius']);l.new(pt.outputs['Points'],pv.inputs['Points'])
  vm=bpy.data.materials.get('Reconstructed flour aerosol')
  if vm is None:
   vm=bpy.data.materials.new('Reconstructed flour aerosol');vm.use_nodes=True
   nn=vm.node_tree.nodes;nn.clear();oo=nn.new('ShaderNodeOutputMaterial');vv=nn.new('ShaderNodeVolumePrincipled')
   vv.inputs['Density'].default_value=.48;vv.inputs['Density Attribute'].default_value='density';vv.inputs['Color'].default_value=(.66,.51,.33,1);vv.inputs['Anisotropy'].default_value=.38
   vm.node_tree.links.new(vv.outputs[0],oo.inputs['Volume'])
  setv=n.new('GeometryNodeSetMaterial');setv.inputs['Material'].default_value=vm;l.new(pv.outputs['Volume'],setv.inputs['Geometry'])
  out=next(x for x in n if x.type=='GROUP_OUTPUT');old=out.inputs['Geometry'].links[0].from_socket
  join=n.new('GeometryNodeJoinGeometry');l.new(old,join.inputs['Geometry']);l.new(setv.outputs['Geometry'],join.inputs['Geometry']);l.new(join.outputs[0],out.inputs['Geometry'])
# Broader microdust backlight, less flat illumination on the intact solid.
sc.objects['Raking key'].data.energy=130
sc.objects['Backlight'].data.energy=780;sc.objects['Backlight'].data.size=1.25
sc.objects['Cool fill'].data.energy=45
sc.cycles.samples=16;sc.cycles.volume_bounces=1;sc.render.resolution_x=768;sc.render.resolution_y=432
sc.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'particle-lookdev.blend'))
for f in [1,31,61,91,121]:
 sc.frame_set(f);sc.render.filepath=str(R/'evidence'/('lookdev-%03d.png'%f));bpy.ops.render.render(write_still=True)
(R/'lookdev.json').write_text(json.dumps({'frames':[1,31,61,91,121],'resolution':[768,432],'volume':'Points to Volume density reconstruction from fine dust cohorts; no fluid simulation','fragments':'elongated faceted instances with random rotation','camera':'keyframed follow of live cloud median','limitations':'surface mask still not a fracture interior; density not physically calibrated; no runtime parity'},indent=2))
print('LOOKDEV_READY',flush=True)
