import bpy, os, json, numpy as np
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'kernel-master.blend'))
sc=bpy.context.scene
master=bpy.data.objects['Kernel / authored detailed master']
low=bpy.data.objects['Kernel / optimized UV derivative']
hair=bpy.data.objects['Apical brush / optional detail']
before=set(sc.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(root,'kernel-low.glb'))
imports=[o for o in sc.objects if o not in before and o.type=='MESH']
assert len(imports)==1
imp=imports[0];imp.name='Verified / reimported GLB'
low.hide_render=True;hair.hide_render=True
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
sc.render.resolution_x=640;sc.render.resolution_y=640
sc.cycles.samples=24
cam=sc.camera
def camera(loc,look=(0,0,0),lens=68):
    cam.location=loc;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def render(name,high):
    master.hide_render=not high;imp.hide_render=high
    sc.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
camera((2.2,-7.8,1.35));render('controlled-master',True);render('controlled-glb',False)
camera((.85,-3.4,.42),(0,-.05,.30),100);render('macro-master',True);render('macro-glb',False)
# Wireframe shows actual triangles/quads (no screen-space fake grid).
m=bpy.data.materials.new('Topology / neutral graphite with wire lines');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.68
wf=n.new('ShaderNodeWireframe');wf.use_pixel_size=True;wf.inputs['Size'].default_value=.8
mix=n.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.20,.23,.25,1);mix.inputs[2].default_value=(.014,.018,.020,1);l.new(wf.outputs[0],mix.inputs[0]);l.new(mix.outputs[0],bs.inputs['Base Color'])
sc.view_layers[0].material_override=m;camera((2.2,-7.8,1.35));render('wireframe-glb',False);sc.view_layers[0].material_override=None
def pixels(path):
    im=bpy.data.images.load(os.path.join(root,'evidence',path+'.png'),check_existing=False)
    arr=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(arr);arr=arr.reshape(im.size[1],im.size[0],4);bpy.data.images.remove(im);return arr
def comparison(a,b):
    A=pixels(a);B=pixels(b);ma=A[:,:,3]>.5;mb=B[:,:,3]>.5;intersection=ma&mb;union=ma|mb
    return {'silhouette_iou':float(intersection.sum()/union.sum()),'foreground_channel_mae':float(np.abs(A[:,:,:3][intersection]-B[:,:,:3][intersection]).mean()),'pixel_domain':'Blender loaded PNG float channels, not perceptual quality score'}
me=imp.data;me.calc_loop_triangles()
mat=imp.data.materials[0];nodes=mat.node_tree.nodes
normals=[n for n in nodes if n.type=='NORMAL_MAP'];images=[{'name':n.image.name,'size':list(n.image.size)} for n in nodes if n.type=='TEX_IMAGE' and n.image]
metrics={'reimported_triangles':len(me.loop_triangles),'reimported_vertices':len(me.vertices),'normal_map_nodes':len(normals),'textures':images,'portrait':comparison('controlled-master','controlled-glb'),'macro':comparison('macro-master','macro-glb'),'scope':'Blender round-trip, identical camera and lights; no browser or mobile validation','note':'alpha masks exclude optional brush hairs; differences include simplified roughness and unsupported subsurface in GLB'}
assert len(me.loop_triangles)==7920 and normals and len(images)>=2
with open('evidence/export-review.json','w') as f:json.dump(metrics,f,indent=2)
print('EXPORT_REVIEW_READY',json.dumps(metrics),flush=True)
