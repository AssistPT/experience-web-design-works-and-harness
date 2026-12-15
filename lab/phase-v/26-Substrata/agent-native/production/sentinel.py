"""Native editable monolith study. Original source; no external meshes."""
import bpy, math, random, pathlib, sys, json
from mathutils import Vector
out=pathlib.Path(sys.argv[sys.argv.index("--")+1]);out.mkdir(exist_ok=False)
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def mat(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.86;p.inputs["Metallic"].default_value=.08
    return m
palette=[mat("Basalt | ash",(.11,.075,.055)),mat("Basalt | exposed seam",(.25,.155,.084)),mat("Basalt | oxide",(.38,.23,.11))]
rng=random.Random(71);n=32;levels=44;vertices=[];faces=[]
for i in range(levels):
    t=i/(levels-1);z=-2.5+5*t
    taper=1-.34*t-.13*math.exp(-((t-.76)/.12)**2)
    for j in range(n):
        a=math.tau*j/n
        wave=1+.12*math.sin(a*3+t*9)+.045*math.sin(a*11+t*45)+.06*math.cos(t*85+a*2)
        x=.9*taper*wave*math.cos(a)+.24*t*t
        y=.62*taper*wave*math.sin(a)+.13*math.sin(t*4)
        zz=z+.07*math.sin(a*5+t*17)*math.sin(math.pi*t)
        vertices.append((x,y,zz))
for i in range(levels-1):
    for j in range(n):faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
faces.extend([tuple(reversed(range(n))),tuple(range((levels-1)*n,levels*n))])
mesh=bpy.data.meshes.new("Erosion strata");mesh.from_pydata(vertices,[],faces);mesh.update();o=bpy.data.objects.new("Eroded sentinel",mesh);bpy.context.collection.objects.link(o)
for m in palette:mesh.materials.append(m)
for f in mesh.polygons:
    z=sum(vertices[i][2] for i in f.vertices)/len(f.vertices)
    f.material_index=2 if math.sin(z*10+.5)>.94 else 1 if math.sin(z*5.1)>.72 else 0
    f.use_smooth=True
# A bevel is retained as an editable modifier on the master.
bevel=o.modifiers.new("Weathered micro edges","BEVEL");bevel.width=.035;bevel.segments=2;bevel.limit_method="ANGLE";bevel.angle_limit=.36
bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"sentinel.blend"))
bpy.ops.export_scene.gltf(filepath=str(out/"sentinel.glb"),export_format="GLB",export_apply=True)
report={"blender":bpy.app.version_string,"sourceVertices":len(vertices),"sourcePolygons":len(faces),"materials":len(palette),"modifier":"editable bevel","scope":"procedural erosion approximation, not geological simulation"}
(out/"dcc.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report))

