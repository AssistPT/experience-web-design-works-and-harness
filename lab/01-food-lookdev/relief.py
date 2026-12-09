import bpy, os, json
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'food-lookdev.blend'))
sc=bpy.context.scene
product=next(o for o in sc.objects if o.type=='MESH' and o.name.lower().startswith('croissant'))
# Independent working copy, retain original reference mesh.
original=product
obj=original.copy();obj.data=original.data.copy();sc.collection.objects.link(obj);obj.name='Croissant / relief master';original.hide_render=True;original.hide_set(True)
bpy.context.view_layer.objects.active=obj;obj.select_set(True)
for o in bpy.context.selected_objects:
    if o!=obj:o.select_set(False)
sub=obj.modifiers.new('Surface subdivision','SUBSURF');sub.levels=3;sub.render_levels=3
# UV-driven physical relief, not fake geometry statistics or original scan.
im=bpy.data.images.load(os.path.join(root,'source','textures','croissant_disp_2k.exr'));im.colorspace_settings.name='Non-Color'
tex=bpy.data.textures.new('CC0 scan / relief map',type='IMAGE');tex.image=im
dis=obj.modifiers.new('Surface relief from scan','DISPLACE');dis.texture=tex;dis.texture_coords='UV';dis.uv_layer=obj.data.uv_layers.active.name;dis.mid_level=.5;dis.strength=.0018
sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.11
sc.objects['Key / broad softbox'].data.energy=6.2
sc.objects['Rim / crust separation'].data.energy=9.0
sc.objects['Fill / detail recovery'].data.energy=.85
sc.objects['Key / broad softbox'].location=(-.24,-.16,.24)
sc.objects['Key / broad softbox'].data.size=.17
key=sc.objects['Key / broad softbox'];key.rotation_euler=(Vector((0,0,.035))-key.location).to_track_quat('-Z','Y').to_euler()
sc.view_settings.exposure=-.40
sc.cycles.samples=40
cam=sc.camera
def camera(loc,look,lens=85):
    cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def render(name):
    sc.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
camera((.31,-.53,.27),(0,0,.037),85)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'food-lookdev-relief.blend'))
render('beauty-relief')
camera((.13,-.25,.16),(.025,-.01,.046),100);render('macro-relief')
deps=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(deps);m=ev.to_mesh();m.calc_loop_triangles();stats={'sourceTriangles':1990,'reliefEvaluatedTriangles':len(m.loop_triangles),'displacementStrengthMetersLocal':.0018,'subdivisionLevel':3,'renderEngine':'Cycles CPU','status':'experimental adaptation of sourced asset, not approved'};ev.to_mesh_clear()
with open(os.path.join(root,'evidence','relief-metrics.json'),'w') as f:json.dump(stats,f,indent=2)
print('RELIEF_READY',json.dumps(stats),flush=True)
