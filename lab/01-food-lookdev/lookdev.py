import bpy, os, json, math
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(root,'source','croissant_2k.gltf'))
scene=bpy.context.scene
meshes=[o for o in scene.objects if o.type=='MESH']
bpy.context.view_layer.update()
bounds=[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo=Vector(tuple(min(p[i] for p in bounds) for i in range(3)));hi=Vector(tuple(max(p[i] for p in bounds) for i in range(3)))
center=(lo+hi)/2
scale=.22/max(hi.x-lo.x,hi.y-lo.y)
parent=bpy.data.objects.new('Product scale / source scan',None);scene.collection.objects.link(parent)
for o in meshes:
    mw=o.matrix_world.copy();o.parent=parent;o.matrix_world=mw
parent.scale=(scale,)*3;parent.location=(-center.x*scale,-center.y*scale,-lo.z*scale)
bpy.context.view_layer.update()
for o in meshes:
    for p in o.data.polygons:p.use_smooth=True
def mat(name,c,r):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return m
# Original staging: sculpted presentation surface, studio light and photographic composition.
bpy.ops.mesh.primitive_plane_add(size=200)
floor=bpy.context.object;floor.name='Warm charcoal seamless backdrop';floor.location.z=-.002;floor.data.materials.append(mat('Charcoal matte',(.029,.022,.018),.82))
def area(name,loc,energy,size,color,target,shape='DISK',sy=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape=shape;d.size=size;d.color=color
    if sy is not None:d.size_y=sy
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Key / broad softbox',(-.30,-.22,.42),11,.30,(1,.86,.71),(0,0,.04))
area('Rim / crust separation',(.16,.22,.30),15,.21,(1,.92,.80),(0,0,.05))
area('Fill / detail recovery',(.28,-.18,.18),3,.25,(.78,.85,1),(0,0,.04))
world=bpy.data.worlds.new('Studio HDRI');world.use_nodes=True;n=world.node_tree.nodes;bg=n.get('Background');bg.inputs['Strength'].default_value=.18;env=n.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.join(root,'source','studio.hdr'));world.node_tree.links.new(env.outputs['Color'],bg.inputs['Color']);scene.world=world
d=bpy.data.cameras.new('Product camera / 85mm');cam=bpy.data.objects.new('Product camera / 85mm',d);scene.collection.objects.link(cam);scene.camera=cam;d.lens=85
def camera(loc,look,lens=85):
    cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=lens
camera((.34,-.58,.33),(0,0,.04))
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.cycles.max_bounces=6;scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.render.image_settings.file_format='PNG'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'food-lookdev.blend'))
def render(name):scene.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
render('beauty')
# neutral clay test on actual geometry
clay=mat('Clay review',(.48,.48,.48),.67)
scene.view_layers[0].material_override=clay;scene.cycles.samples=16;render('clay');scene.view_layers[0].material_override=None
# detail framing and close-range texture inspection
camera((.13,-.25,.16),(.025,-.01,.046),100);scene.cycles.samples=32;render('macro')
metrics={'source':'Poly Haven croissant, 2K glTF, CC0 benchmark, not company product','mesh_count':len(meshes),'vertices':sum(len(o.data.vertices) for o in meshes),'triangles':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in meshes),'renders':['beauty','clay','macro'],'render_engine':'Cycles CPU','resolution':[960,720],'original_work':'scale, lighting, camera, material evaluation, scene layout; mesh is sourced not original sculpture'}
with open(os.path.join(root,'evidence','metrics.json'),'w') as f:json.dump(metrics,f,indent=2)
print('LOOKDEV_READY',json.dumps(metrics),flush=True)
