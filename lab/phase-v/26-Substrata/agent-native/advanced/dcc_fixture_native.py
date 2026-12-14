# Independent native bpy fixture, same bounded scene as the upstream generator.
import bpy, math, sys
out=sys.argv[sys.argv.index("--")+1]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.unit_settings.system="METRIC"; s.unit_settings.scale_length=1.0
s.frame_start=1; s.frame_end=250; s.frame_set(1); s.render.fps=24
s.render.engine="CYCLES"; s.render.resolution_x=320; s.render.resolution_y=240
s.render.resolution_percentage=100; s.render.film_transparent=False
s.cycles.samples=8; s.cycles.use_denoising=True
w=bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); s.world=w
w.use_nodes=True; w.node_tree.nodes.get("Background").inputs[0].default_value=(.05,.05,.05,1)
m=bpy.data.materials.new("Copper"); m.use_nodes=True
bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(.36,.17,.07,1)
bs.inputs["Metallic"].default_value=.65; bs.inputs["Roughness"].default_value=.38
bs.inputs["Specular IOR Level"].default_value=.5; bs.inputs["Alpha"].default_value=1
bpy.ops.mesh.primitive_cube_add(size=2.0,location=(0,0,0)); o=bpy.context.active_object; o.name="Fixture"; o.data.materials.append(m)
cam_data=bpy.data.cameras.new("FixtureCamera"); cam=bpy.data.objects.new("FixtureCamera",cam_data)
s.collection.objects.link(cam); cam.location=(4,-6,3); cam.rotation_euler=tuple(math.radians(x) for x in (67.4,0,33.7))
cam_data.lens=50; cam_data.sensor_width=36; cam_data.clip_start=.1; cam_data.clip_end=1000; s.camera=cam
ld=bpy.data.lights.new("Key",type="POINT"); light=bpy.data.objects.new("Key",ld)
s.collection.objects.link(light); light.location=(2,-3,5); ld.color=(1,.82,.65); ld.energy=1000; ld.shadow_soft_size=.25
s.render.image_settings.file_format="PNG"; s.render.filepath=out
bpy.ops.render.render(write_still=True)
