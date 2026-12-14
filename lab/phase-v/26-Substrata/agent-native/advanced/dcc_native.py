# Executed only by the trusted Blender executable; never writes the master.
import bpy, json, sys, pathlib
out = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
objects = list(bpy.context.scene.objects)
report = {
    "blender": bpy.app.version_string,
    "objects": len(objects),
    "meshes": sum(o.type == "MESH" for o in objects),
    "mesh_polygons": sum(len(o.data.polygons) for o in objects if o.type == "MESH"),
    "armatures": sum(o.type == "ARMATURE" for o in objects),
    "modifiers": [{"object": o.name, "types": [m.type for m in o.modifiers]} for o in objects],
    "materials": [m.name for m in bpy.data.materials],
    "actions": [a.name for a in bpy.data.actions],
    "node_groups": [{"name": n.name, "type": n.bl_idname} for n in bpy.data.node_groups],
    "frame_range": [bpy.context.scene.frame_start, bpy.context.scene.frame_end],
    "scope": "native source inventory and glTF export; not simulation or rig fidelity"
}
assert report["meshes"] > 0
bpy.ops.export_scene.gltf(filepath=str(out / "export.glb"), export_format="GLB", export_yup=True)
with (out / "native.json").open("x", encoding="utf-8") as f: json.dump(report, f, indent=2)
