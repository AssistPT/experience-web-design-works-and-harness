import bpy, os, math, json
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'aperture-master.blend'))
sc=bpy.context.scene
# Preserve geometry and material maps except the specifically documented inlay.
inlay=sc.objects['Recessed opal line']
for v in inlay.data.vertices:
    x,y,z=v.co
    radial=Vector((x,0,max(0,z-1.55))).normalized()
    v.co-=radial*.019
    v.co.y=-.235+(y+.21)/.39*.024
inlay.data.update()
# A matte, honed roughness response and restrained normal strength.
def remap(mname,lo,hi):
    m=bpy.data.materials[mname];n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');src=p.inputs['Roughness'].links[0].from_socket
    node=n.new('ShaderNodeMapRange');node.inputs['To Min'].default_value=lo;node.inputs['To Max'].default_value=hi;l.new(src,node.inputs['Value']);l.new(node.outputs['Result'],p.inputs['Roughness'])
remap('Travertine / honed',.58,.84)
remap('Brushed champagne bronze',.27,.50)
remap('Honed dark marble',.50,.72)
# Dark studio cyclorama, a continuous curved background.
stage=sc.objects['Studio floor'];mat=stage.data.materials[0];p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.027,.023,.021,1);p.inputs['Roughness'].default_value=.82
v=[];faces=[]
profile=[(-10,-.187),(4,-.187)]+[(4+4*math.sin(a*math.pi/2/32),-.187+4*(1-math.cos(a*math.pi/2/32))) for a in range(1,33)]+[(8,12)]
for y,z in profile:v.extend([(-25,y,z),(25,y,z)])
for j in range(len(profile)-1):faces.append((j*2,j*2+1,j*2+3,j*2+2))
me=bpy.data.meshes.new('Studio infinity cove');me.from_pydata(v,[],faces);me.update()
o=bpy.data.objects.new('Studio infinity cove',me);sc.collection.objects.link(o);o.data.materials.append(mat)
for p in me.polygons:p.use_smooth=True
stage.hide_render=True
sc.objects['Large raking softbox'].data.energy=830
sc.objects['Narrow metallic highlight'].data.energy=580
sc.objects['Back rim'].data.energy=950
sc.objects['Soft fill'].data.energy=80
sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.16
sc.view_settings.exposure=-.18
sc.cycles.samples=40
cam=sc.camera;cam.data.clip_end=1000
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'aperture-refined.blend'))
def render(name):sc.render.filepath=os.path.join(root,'evidence',name+'.png');bpy.ops.render.render(write_still=True)
render('hero-refined')
cam.location=(2.55,-3.4,2.62);cam.rotation_euler=(Vector((1.12,-.18,1.65))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=90
render('macro-refined')
# Render a three-quarter reverse view to expose module seams and physical thickness.
cam.location=(-4.6,6.9,3.1);cam.rotation_euler=(Vector((0,0,1.25))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=54
render('rear-refined')
print('REFINED_READY',flush=True)
