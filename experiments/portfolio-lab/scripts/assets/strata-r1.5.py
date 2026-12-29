"""Build the R1.5 quarry and render either previews or the full paired views."""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[2] / "refinement/strata/dcc"
OUT = ROOT / "umbral-veta-r1.5"
PREVIEW = "--preview" in sys.argv
random.seed(1501)
for folder in ("master", "renders", "export", "maps"):
    (OUT / folder).mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 2 if PREVIEW else 8
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.adaptive_threshold = .045
scene.view_settings.view_transform = 'AgX'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.world = bpy.data.worlds.new("Open sky")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.042,.055,.073,1)


def grain(x, y, z):
    return noise.noise(Vector((x,y,z)))


def stone(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = .87
    coords = nodes.new("ShaderNodeTexCoord")
    texture = nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value = 5
    texture.inputs["Detail"].default_value = 8
    texture.inputs["Roughness"].default_value = .74
    link(coords.outputs["Object"], texture.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, location, factor in zip(ramp.color_ramp.elements, (.25,.75), (.37,1.45)):
        stop.position = location
        stop.color = (*[c * factor for c in color],1)
    link(texture.outputs["Fac"], ramp.inputs[0])
    link(ramp.outputs[0], shader.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .028
    bump.inputs["Strength"].default_value = .52
    link(texture.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    return mat


lime = stone("Calcite", (.415,.346,.263))
oxide = stone("Hematite", (.30,.075,.022))
ochre = stone("Oxidised lip", (.33,.191,.106))
basalt = stone("Basalt", (.016,.014,.012))
slate = stone("Cool slate", (.045,.069,.073))
tile = stone("Sawn floor", (.135,.112,.088))


def mesh_object(name, vertices, faces, materials, slots=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    for mat in materials:
        mesh.materials.append(mat)
    if slots:
        mesh.polygons.foreach_set("material_index", slots)
    return obj


def masonry(name, blocks, mat, cuts, relief):
    bm = bmesh.new()
    for center, size in blocks:
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1)
        bmesh.ops.subdivide_edges(part, edges=list(part.edges), cuts=cuts, use_grid_fill=True)
        part.normal_update()
        verts = {}
        for v in part.verts:
            p = Vector([center[i]+v.co[i]*size[i] for i in range(3)])
            depth = noise.noise(p*2.7) + .35*noise.noise(p*10) + .13*noise.noise(p*28)
            verts[v] = bm.verts.new(p + v.normal*depth*relief)
        for face in part.faces:
            bm.faces.new([verts[v] for v in face.verts])
        part.free()
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.set_sharp_from_angle(angle=math.radians(38))
    return obj


masonry("Paving", [((i*1.72,j*1.93,-.13),(1.707,1.918,.26))
                    for i in range(-2,3) for j in range(-2,6)], tile, 2, .006)
masonry("West reveal", [((-2.35,1,2.8),(2,7,5.6)),((-1.55,2.35,1.7),(1.23,1.6,3.4))], basalt, 14,.075)
masonry("Lintel", [((.15,2.45,3.85),(5.8,2.6,1.46))], lime, 22,.085)
masonry("Sunlit jamb", [((2.75,1.92,1.65),(2.12,2.5,3.3))], lime, 29,.083)
masonry("Courtyard", [((i*2.84+(j%2)*.32,9.6+random.uniform(-.12,.12),j*1.6+.8),
                        (2.79,1.15,1.56)) for i in range(-2,3) for j in range(4)]
         + [((-.9,8,.38),(1.85,1.4,.76)),((-2.5,6,2),(2,5,4))], slate, 5,.05)


# Each horizontal strip follows the same irregular fault. Its recess and pigment
# stay registered even after triangulation and baking.
def fault(x):
    return 1.32 + .412*(x-.1) + .11*grain(3*x,2,5) + .043*grain(19*x,7,4)


rows = [-1.7,-1.1,-.75,-.58,-.4,-.26,-.18,-.12,-.08,-.052,-.03,-.012,0,.014,.032,.049,.08,.12,.18,.27,.4,.56,.8,1.1,1.55,2.15]
verts, faces, slots = [], [], []
for i in range(181):
    x = .19 + i*.018
    for j,offset in enumerate(rows):
        width = max(.22, .76 + .84*grain(x*6,3,4) + .34*grain(x*33,2,1))
        delta = offset * (1 + (width-1)*math.exp(-abs(offset)*9))
        z = fault(x)+delta
        rock = .135*grain(x*3,z*3,2)+.045*grain(x*10,z*10,8)+.016*grain(x*37,z*32,4)
        recess = .062*math.exp(-(offset/.029)**2) + .024*grain(x*34,z*36,1)*math.exp(-abs(offset)*9)
        edge = .11*grain(z*3,2,1)*math.exp(-i/9)
        verts.append((x+edge,4.44-.28*x+rock+recess,z))
        if i and j:
            n = len(verts)-1
            k = len(rows)
            faces.append((n-k-1,n-1,n,n-k))
            mid = abs((offset+rows[j-1])/2)
            slots.append(1 if mid<.019 + .014*grain(x*18,z*16,2) else 2 if mid<.041 and grain(x*14,z*9,3)>.02 else 0)
hero = mesh_object("Fault",verts,faces,[lime,oxide,ochre],slots)
for face in hero.data.polygons:
    face.use_smooth = True
masonry("Broken shelf", [((1.65,4.05,.58),(2.92,1.13,1.16))],lime,28,.036)
chips = bmesh.new()
for i in range(68):
    x = random.uniform(.32,1.84)
    y = random.uniform(3.55,3.91)
    radius = .018 + random.random()**3*.108
    points = bmesh.ops.create_icosphere(chips,subdivisions=1,radius=radius)["verts"]
    for v in points:
        v.co.x *= random.uniform(.72,1.35)
        v.co.z *= random.uniform(.21,.63)
    bottom = min(v.co.z for v in points)
    for v in points:
        v.co += Vector((x,y,1.155-bottom))
mesh = bpy.data.meshes.new("Spall")
chips.to_mesh(mesh)
chips.free()
obj = bpy.data.objects.new("Spall",mesh)
scene.collection.objects.link(obj)
mesh.materials.append(lime)


def illuminate(name, position, rgb, power, radius):
    light = bpy.data.lights.new(name, 'POINT')
    light.energy = power
    light.color = rgb
    light.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = position


illuminate("Portal", (1.24,-.58,3.15), (1,.77,.52), 295,.19)
illuminate("Grazing", (-.58,3.08,2.78), (1,.83,.64), 134,.13)
sun = bpy.data.lights.new("Slit", 'SPOT')
sun.energy = 1350
sun.color = (1,.74,.46)
sun.spot_size = .56
sun.spot_blend = .36
spot = bpy.data.objects.new("Slit",sun)
scene.collection.objects.link(spot)
spot.location = (-.73,.58,2.95)
spot.rotation_euler = (Vector((1.71,1.35,.8))-spot.location).to_track_quat('-Z','Y').to_euler()
illuminate("Court", (.2,7.1,4.8), (.57,.77,1), 430,1.3)
rail = json.loads((ROOT / "umbral-veta-r1.4/export/camera-rail.json").read_text())
rail.pop("sweptNearPlaneAudit",None)
cameras = {}
for profile in ("desktop","mobile"):
    points = rail[profile]
    for point in points:
        t = point["p"]
        point.pop("quat",None)
        point["target"] = [round(-.16*(1-t)+.77*t,4),1.48,-(3.2+.98*t)]
    for shot, key in (("umbral",points[0]),("veta",points[-1])):
        cam = bpy.data.cameras.new(shot+"-"+profile)
        cam.lens = key["lensMm"]
        cam.clip_start,cam.clip_end = key["near"],key["far"]
        camera = bpy.data.objects.new(cam.name,cam)
        scene.collection.objects.link(camera)
        x,y,z = key["pos"]
        camera.location = (x,-z,y)
        x,y,z = key["target"]
        camera.rotation_euler = (Vector((x,-z,y))-camera.location).to_track_quat('-Z','Y').to_euler()
        cameras[cam.name] = camera


def render(name, camera, w, h):
    scene.camera = camera
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(OUT/"renders"/(name+".png"))
    bpy.ops.render.render(write_still=True)


if PREVIEW:
    for shot in ("umbral","veta"):
        render(shot+"-draft", cameras[shot+"-desktop"],576,324)
    sys.exit(0)

scene.camera = cameras["umbral-desktop"]
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.filepath = "//../renders/umbral-beauty-1080p.png"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"master"/"strata-umbral-veta-r1.5.blend"))
(OUT/"export"/"camera-rail.json").write_text(json.dumps(rail,indent=2))

if "--export-only" not in sys.argv:
    for name, camera in cameras.items():
        if name.endswith("desktop"):
            render(name.replace("-desktop","-beauty-1080p"), camera, 1920,1080)
        else:
            render(name,camera,720,1280)


def bake_surface(obj):
    # All solids are matte. Store static diffuse radiance in a single
    # display-referred map per mesh, leaving the procedural master intact.
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    mesh = obj.data
    if obj == hero:
        uv = mesh.uv_layers.new(name="Face")
        for loop in mesh.loops:
            x,y,z = mesh.vertices[loop.vertex_index].co
            uv.data[loop.index].uv = ((x+.08)/3.7,(z+.65)/6.2)
    else:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.12, island_margin=.012)
        bpy.ops.object.mode_set(mode="OBJECT")
    size = 2048 if obj == hero else 512 if obj.name == "Spall" else 1024
    image = bpy.data.images.new(obj.name, width=size,height=size,alpha=False,float_buffer=True)
    targets = []
    for mat in mesh.materials:
        nodes = mat.node_tree.nodes
        target = nodes.new("ShaderNodeTexImage")
        target.image = image
        nodes.active = target
        targets.append((nodes,target))
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT','COLOR'},margin=5)
    for nodes,target in targets:
        nodes.remove(target)
    path = OUT/"maps"/(obj.name+".png")
    image.save_render(str(path),scene=scene)
    baked = bpy.data.materials.new("Diffuse_"+obj.name)
    baked.use_nodes = True
    tree = baked.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    tree.links.new(tex.outputs["Color"],tree.nodes["Principled BSDF"].inputs["Base Color"])
    mesh.materials.clear()
    mesh.materials.append(baked)
    for face in mesh.polygons:
        face.material_index = 0


scene.cycles.samples = 4
for obj in list(scene.objects):
    if obj.type == 'MESH':
        print("Bake",obj.name,flush=True)
        bake_surface(obj)
bpy.ops.export_scene.gltf(filepath=str(OUT/"export"/"umbral-veta-r1.5-raw.glb"),
                          export_format='GLB',export_yup=True,export_apply=True)

