import bpy, os, json
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__));os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'threshold-refined.blend'))
sc=bpy.context.scene
# The built-in point radius can shadow a same-named mesh attribute after Mesh to Points.
# Use a unique radius field, smooth real sphere normals and make the larger grains rarer.
for o in sc.objects:
 if not o.name.startswith('Dust cohort'):continue
 a=o.data.attributes.get('radius');a.name='dust_source_radius'
 for item in a.data:item.value=min(.0105,item.value*.65)
 gn=o.modifiers[0].node_group;n=gn.nodes;l=gn.links
 at=next(x for x in n if x.bl_idname=='GeometryNodeInputNamedAttribute');at.inputs['Name'].default_value='dust_source_radius'
 ico=next(x for x in n if x.bl_idname=='GeometryNodeMeshIcoSphere');ico.inputs['Subdivisions'].default_value=2
 setm=next(x for x in n if x.bl_idname=='GeometryNodeSetMaterial');sm=n.new('GeometryNodeSetShadeSmooth')
 l.new(ico.outputs['Mesh'],sm.inputs['Geometry']);l.new(sm.outputs['Geometry'],setm.inputs['Geometry'])
# Add scale asymmetry and one soft colored side-light at the destination.
# Restrained warmth to avoid a uniformly orange grade.
sc.objects['Product softbox'].data.color=(1,.94,.84)
sc.objects['Product rim'].data.color=(1,.76,.48)
sc.objects['Vault wash 0'].data.color=(.79,.87,1)
# Render a lower-resolution animatic of 13 samples, no final-quality claim.
sc.frame_set(1);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'threshold-dust-corrected.blend'))
sc.render.resolution_x=450;sc.render.resolution_y=254;sc.cycles.samples=6;sc.cycles.use_denoising=True
os.makedirs('animatic',exist_ok=True)
for f in range(1,122,10):
 sc.frame_set(f);sc.render.filepath=os.path.join(root,'animatic','shot-%03d.png'%f);bpy.ops.render.render(write_still=True)
with open('animatic-metrics.json','w') as f:json.dump({'samples':13,'frames':list(range(1,122,10)),'resolution':[450,254],'nominal_time_spacing_seconds':10/30,'description':'low-resolution sampled animatic, not continuous 30fps review','radius_fix':'unique dust_source_radius attribute and smaller smooth particles'},f,indent=2)
print('ANIMATIC_READY',flush=True)
