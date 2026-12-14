import bpy,os
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'../assets'))
for name,ratio in [('growth',.23),('strata',.46)]:
 bpy.ops.wm.open_mainfile(filepath=os.path.join(root,name+'.blend'))
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   bpy.context.view_layer.objects.active=o;m=o.modifiers.new('Distance detail / retained original','DECIMATE');m.ratio=ratio;bpy.ops.object.modifier_apply(modifier=m.name)
 bpy.ops.export_scene.gltf(filepath=os.path.join(root,name+'-lod.glb'),export_format='GLB',export_yup=True)
 print('LOD',name,sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))
