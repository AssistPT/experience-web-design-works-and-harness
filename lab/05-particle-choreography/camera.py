import bpy, os, json, math
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'particle-choreography.blend'))
sc=bpy.context.scene;cam=sc.camera
cam.animation_data_clear();cam.data.animation_data_clear()
def gl(v):return [v.x,v.z,-v.y]
def smooth(t):return t*t*(3-2*t)
poses=[]
for i in range(41):
    t=i/40;s=smooth(t);a=-.32+.42*s
    radius=5.65+.45*s
    cam.location=(radius*math.sin(a),-radius*math.cos(a),.12+.35*s)
    target=Vector((0,0,.06-.10*s));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=52-17*s
    fr=1+i*3;cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr);cam.data.keyframe_insert('lens',frame=fr)
    q=cam.rotation_euler.to_quaternion();up=q@Vector((0,1,0))
    # Blender horizontal sensor fit, 4:3 reference; convert to vertical.
    fovy=2*math.atan(math.tan(cam.data.angle_x/2)*3/4)
    poses.append({'progress':t,'position':gl(cam.location),'target':gl(target),'up':gl(up),'fov':math.degrees(fovy)})
sc.render.resolution_x=720;sc.render.resolution_y=540;sc.cycles.samples=24
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'cinematic-refined.blend'))
for i in [0,10,20,30,40]:
    sc.frame_set(1+3*i);sc.render.filepath=os.path.join(root,'evidence','shot-%02d.png'%i);bpy.ops.render.render(write_still=True)
with open('camera.json','w') as f:json.dump({'poses':poses,'aspect':4/3,'duration':4,'intent':'start close on grain, orbit and pull back to reveal the architectural aperture; constant world space particle IDs'},f,indent=2)
print('SHOTS_READY',flush=True)
