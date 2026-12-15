"""ANI-11: reproducible editable DCC master, procedural arches, weighted rig, animation."""
import bpy, math, json, pathlib, sys
from mathutils import Vector
out=pathlib.Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(exist_ok=False)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def mat(name,color,metal,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF");b.inputs["Base Color"].default_value=(*color,1);b.inputs["Metallic"].default_value=metal;b.inputs["Roughness"].default_value=rough
    return m
bronze=mat("Anodized bronze",(.22,.12,.055),.82,.29)
ceramic=mat("Obsidian ceramic",(.025,.055,.066),.3,.37)
glow=mat("Ion emitter",(.09,.64,.56),.3,.24)
b=glow.node_tree.nodes.get("Principled BSDF");b.inputs["Emission Color"].default_value=(.055,.7,.56,1);b.inputs["Emission Strength"].default_value=2.0
def tube(name,points,radius,material,sides=10):
    vertices=[];faces=[]
    for i,p in enumerate(points):
        p=Vector(p);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
        u=t.cross(Vector((0,1,0)))
        if u.length<.001:u=t.cross(Vector((1,0,0)))
        u.normalize();v=t.cross(u).normalized()
        for j in range(sides):
            ang=math.tau*j/sides;vertices.append(tuple(p+radius*(u*math.cos(ang)+v*math.sin(ang))))
    for i in range(len(points)-1):
        for j in range(sides):faces.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    faces.extend([tuple(reversed(range(sides))),tuple(range((len(points)-1)*sides,len(points)*sides))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(material)
    for p in mesh.polygons:p.use_smooth=True
    return o
# A curved structural rib with controlled silhouette, repeated by editable Geometry Nodes.
pts=[(2.35+.72*math.sin(math.pi*t/48),.48*math.sin(math.pi*t/48),.12+3.7*t/48) for t in range(49)]
rib=tube("Parametric rib / source",pts,.075,bronze)
carrier=bpy.data.objects.new("Radial rib lattice",bpy.data.meshes.new("Lattice base"));bpy.context.collection.objects.link(carrier)
ng=bpy.data.node_groups.new("SUBSTRATA | radial lattice","GeometryNodeTree")
ng.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
count=ng.interface.new_socket(name="Rib count",in_out="INPUT",socket_type="NodeSocketInt");count.default_value=18;count.min_value=3;count.max_value=64
nodes=ng.nodes;links=ng.links
inp=nodes.new("NodeGroupInput");inp.location=(-600,160)
line=nodes.new("GeometryNodeMeshLine");line.location=(-390,180);line.inputs["Offset"].default_value=(0,0,0);links.new(inp.outputs["Rib count"],line.inputs["Count"])
obj=nodes.new("GeometryNodeObjectInfo");obj.location=(-380,-120);obj.inputs["Object"].default_value=rib
idx=nodes.new("GeometryNodeInputIndex");idx.location=(-620,-180)
div=nodes.new("ShaderNodeMath");div.operation="DIVIDE";div.location=(-410,-350);links.new(idx.outputs["Index"],div.inputs[0]);links.new(inp.outputs["Rib count"],div.inputs[1])
mul=nodes.new("ShaderNodeMath");mul.operation="MULTIPLY";mul.inputs[1].default_value=math.tau;mul.location=(-210,-350);links.new(div.outputs[0],mul.inputs[0])
vec=nodes.new("ShaderNodeCombineXYZ");vec.location=(-20,-260);links.new(mul.outputs[0],vec.inputs["Z"])
inst=nodes.new("GeometryNodeInstanceOnPoints");inst.location=(180,120);links.new(line.outputs["Mesh"],inst.inputs["Points"]);links.new(obj.outputs["Geometry"],inst.inputs["Instance"]);links.new(vec.outputs["Vector"],inst.inputs["Rotation"])
real=nodes.new("GeometryNodeRealizeInstances");real.location=(390,120);links.new(inst.outputs["Instances"],real.inputs["Geometry"])
o=nodes.new("NodeGroupOutput");o.location=(610,120);links.new(real.outputs["Geometry"],o.inputs["Geometry"])
mod=carrier.modifiers.new("Editable radial system","NODES");mod.node_group=ng
rib.hide_render=True;rib.hide_set(True)
def torus(name,r,z,minor,material):
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=12,major_radius=r,minor_radius=minor,location=(0,0,z))
    x=bpy.context.object;x.name=name;x.data.materials.append(material)
    for p in x.data.polygons:p.use_smooth=True
    return x
torus("Foundation ring",2.35,.12,.15,ceramic)
torus("Upper aperture",2.35,3.82,.10,bronze)
torus("Luminous horizon",2.32,1.35,.025,glow)
torus("Lower energy conduit",2.33,.42,.025,glow)
# Weighted two-bone flexible antenna, actually exported as a glTF skin/animation.
mesh=tube("Flexible signal filament",[(0,0,.3+i*.09) for i in range(37)],.12,glow,12)
arm=bpy.data.armatures.new("Signal skeleton");rig=bpy.data.objects.new("Signal rig",arm);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode="EDIT")
a=arm.edit_bones.new("Root");a.head=(0,0,.3);a.tail=(0,0,1.9)
b=arm.edit_bones.new("Tip");b.head=a.tail;b.tail=(0,0,3.54);b.parent=a;b.use_connect=True
bpy.ops.object.mode_set(mode="OBJECT")
g0=mesh.vertex_groups.new(name="Root");g1=mesh.vertex_groups.new(name="Tip")
for v in mesh.data.vertices:
    w=max(0,min(1,(v.co.z-1.55)/.7));g0.add([v.index],1-w,"REPLACE");g1.add([v.index],w,"REPLACE")
am=mesh.modifiers.new("Signal deformation","ARMATURE");am.object=rig;mesh.parent=rig
bone=rig.pose.bones["Tip"];bone.rotation_mode="XYZ"
for frame,value in [(1,-.24),(25,.36),(49,-.24)]:
    bone.rotation_euler=(0,value,0);bone.keyframe_insert(data_path="rotation_euler",frame=frame)
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=49;scene.render.fps=24;scene.frame_set(1)
bpy.context.view_layer.update()
dep=bpy.context.evaluated_depsgraph_get();ev=carrier.evaluated_get(dep);m=ev.to_mesh();polys=len(m.polygons);ev.to_mesh_clear()
assert polys>5000,polys
bpy.ops.wm.save_as_mainfile(filepath=str(out/"observatory.blend"))
bakedMesh=bpy.data.meshes.new_from_object(carrier.evaluated_get(dep),preserve_all_data_layers=True,depsgraph=dep)
baked=bpy.data.objects.new("Radial lattice / evaluated export",bakedMesh);bpy.context.collection.objects.link(baked)
assert len(bakedMesh.polygons)==polys
bpy.ops.object.select_all(action="DESELECT")
for x in scene.objects:
    if x not in (rib,carrier):x.select_set(True)
bpy.context.view_layer.objects.active=baked
bpy.ops.export_scene.gltf(filepath=str(out/"observatory.glb"),export_format="GLB",use_selection=True,export_animations=True)
report={"blender":bpy.app.version_string,"geometryNodes":ng.name,"nodes":len(nodes),"ribCount":18,"evaluatedPolygons":polys,"bones":len(arm.bones),"animationFrames":[1,25,49],"scope":"editable radial lattice and two-bone weighted fixture; not generic rigging or fluid simulation"}
(out/"dcc.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("ANI11",json.dumps(report))

