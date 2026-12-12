from pathlib import Path
import bpy, math,json
from mathutils import Vector,Matrix
p=Path(__file__).parent
bpy.ops.wm.open_mainfile(filepath=str(p/'R08-previs.blend'))
sc=bpy.context.scene
sc.view_settings.exposure=-.65
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.12
for name,energy,size in [('Window key',1050,2.4),('Soft sky',230,5),('Right daylight',680,2.3),('Edge warm',420,1.0)]:
 o=bpy.data.objects[name];o.data.energy=energy;o.data.size=size
# Make the second chair a real participant: draw it toward the table only after the leaf has landed.
chair=bpy.data.objects['Chair.002']
chair.animation_data_clear()
for f,loc,rz in [(1,(4.02,-.25,0),-math.pi/2),(78,(4.02,-.25,0),-math.pi/2),(144,(3.79,-.30,0),-1.9)]:
 chair.location=loc;chair.rotation_euler.z=rz;chair.keyframe_insert('location',frame=f);chair.keyframe_insert('rotation_euler',frame=f)
# Make printed phrase read from left to right on the connected surface, not an added overlay.
title=bpy.data.objects['HAZ LUGAR']
title.data.size=.20
# Move final cup farther from the plate's alternative branch.
bpy.data.objects['Second coffee'].location=(3.10,-.82,.94)
# Avoid the plate intersecting the raised runner and allow contact with the highest textile surface.
rig=bpy.data.objects['Shared pastry and plate']
rig.animation_data_clear()
for f,loc in [(1,(-2.0,-.15,.966)),(78,(-2,-.15,.966)),(116,(1.62,-.22,.966)),(144,(1.90,-.22,.966))]:
 rig.location=loc;rig.keyframe_insert('location',frame=f)
sc.frame_set(1);bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(p/'R08-previs-R2.blend'))
for f,name,w,h,samples in [(1,'hero-R2',1920,1080,32),(54,'anticipation-R2',960,540,20),(82,'connection-R2',960,540,20),(144,'resolution-R2',960,540,20)]:
 sc.frame_set(f);sc.render.resolution_x=w;sc.render.resolution_y=h;sc.cycles.samples=samples;sc.render.filepath=str(p/'renders'/(name+'.png'));bpy.ops.render.render(write_still=True);print('R2_STILL',name,flush=True)
# Export representative geometry, using same animation samples and same transforms, not a recreated mesh.
R=Matrix.Rotation(-math.pi/2,4,'X')
def up(v):return [float(v.x),float(v.z),float(-v.y)]
def qt(ob,camera=False):
 m=R@ob.matrix_world if camera else R@ob.matrix_world@R.inverted()
 q=m.to_quaternion();return [q.x,q.y,q.z,q.w]
cam=sc.camera
objs=[bpy.data.objects['Shared place hinge'],rig,chair]
states=[]
for f in range(1,145):
 sc.frame_set(f);bpy.context.view_layer.update()
 states.append({'frame':f,'cam':{'pos':up(cam.location),'quat':qt(cam,True),'fov':math.degrees(2*math.atan(cam.data.sensor_width/(2*cam.data.lens*16/9)))},'objects':{o.name:{'pos':up(o.location),'quat':qt(o)} for o in objs}})
(p/'web'/'states.json').write_text(json.dumps(states,separators=(',',':')),encoding='utf-8')
sc.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');title.select_set(True);bpy.context.view_layer.objects.active=title;bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:
 if o.type in ['MESH','EMPTY']:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(p/'web'/'scene-master.glb'),export_format='GLB',use_selection=True,export_animations=False,export_yup=True,export_apply=True)
print('R08_EXPORT_DONE',flush=True)
