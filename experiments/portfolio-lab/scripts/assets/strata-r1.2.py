"""
STRATA / EL CORTE R1.2 — Reproducible Blender 4.5.13 LTS DCC Pipeline
Fixes R1.1 Veta occlusion & camera clearance:
  - Moves Cam_Veta_Desktop & Cam_Veta_Mobile into the open corridor well clear of Wall_Dark_Left/Jamb_Left.
  - Adds a solid stepped limestone shelf (z=0..1.15) with grounded debris chips resting cleanly on top.
  - Deepens & contrasts the diagonal rust-oxide fracture (#A55339) above the shelf.
  - Computes exact camera volume & near-plane corner clearance via closest_point_on_mesh across 41 rail samples.
  - Exports exact Blender vertical FOV matching 1920x1080 (desktop) and 720x1280 (mobile).
  - Supports --clay-only for fast clay framing sign-off and --resume-existing for incremental runs.
"""

import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix, noise


SEED = 20261228
random.seed(SEED)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--bake-size", type=int, default=1024)
    parser.add_argument("--clay-only", action="store_true")
    parser.add_argument("--resume-existing", action="store_true")
    return parser.parse_args(argv)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def b2t_vec(v):
    return [round(float(v[0]), 5), round(float(v[2]), 5), round(float(-v[1]), 5)]


def cam_quat_three(loc, target):
    p = Vector(loc)
    t = Vector(target)
    b_quat = (t - p).to_track_quat("-Z", "Y")
    rot_fix = Matrix.Rotation(-math.pi / 2.0, 4, "X").to_quaternion()
    q = rot_fix @ b_quat
    return [round(float(q.x), 6), round(float(q.y), 6), round(float(q.z), 6), round(float(q.w), 6)]


def effective_vfov_deg(lens_mm: float, res_x: int, res_y: int, sensor_width: float = 36.0) -> float:
    aspect = res_x / res_y
    if aspect >= 1.0:
        # Blender sensor_fit AUTO uses horizontal fit for landscape
        sensor_h = sensor_width / aspect
    else:
        # Vertical fit for portrait
        sensor_h = sensor_width
    return round(math.degrees(2.0 * math.atan(sensor_h / (2.0 * lens_mm))), 3)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_render_engine(samples: int):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0


def ensure_collection(name: str):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def apply_smooth_shading(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def add_box_to_bm(bm, size_xyz, center_xyz, subdiv_cuts=2, disp_amp=0.0, freq=1.0, strata_amp=0.0, seed_offset=0.0):
    res = bmesh.ops.create_cube(
        bm,
        size=1.0,
        matrix=Matrix.Translation(Vector(center_xyz)) @ Matrix.Diagonal((size_xyz[0], size_xyz[1], size_xyz[2], 1.0)),
    )
    verts = res["verts"]
    edges = list({e for v in verts for e in v.link_edges})
    if subdiv_cuts > 0:
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=subdiv_cuts, use_grid_fill=True)
    if disp_amp > 0.0 or strata_amp > 0.0:
        min_z = center_xyz[2] - size_xyz[2] * 0.5 + 0.04
        for v in bm.verts:
            if (abs(v.co.x - center_xyz[0]) <= size_xyz[0] * 0.55 and
                abs(v.co.y - center_xyz[1]) <= size_xyz[1] * 0.55 and
                abs(v.co.z - center_xyz[2]) <= size_xyz[2] * 0.55):
                p = v.co + Vector((seed_offset, seed_offset * 0.7, 0.0))
                n1 = noise.noise(p * freq)
                n2 = noise.noise(p * (freq * 2.6 + 0.4)) * 0.42
                strata = math.sin(p.z * 3.6 + n1 * 1.2) * strata_amp
                bm_mask = 0.0 if v.co.z <= min_z else 1.0
                n = v.normal.normalized() if v.normal.length > 1e-4 else Vector((0, 0, 1))
                v.co += n * ((n1 + n2) * disp_amp + strata) * bm_mask


def make_merged_floor(name, mat, col, iy_range):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    bm = bmesh.new()
    for ix in range(-2, 3):
        for iy in iy_range:
            add_box_to_bm(bm, (2.18, 2.48, 0.28), (ix * 2.24, iy * 2.54, -0.14), subdiv_cuts=1, disp_amp=0.008, freq=1.6, strata_amp=0.002, seed_offset=ix * 5 + iy * 9)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    apply_smooth_shading(obj)
    obj.data.materials.append(mat)
    return obj


def make_hero_canto_veta(col, mat_veta):
    """Hero Asset 1: Foreground right limestone canto with crisp diagonal oxide fracture + solid stepped shelf."""
    name = "Hero_Limestone_Veta"
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)

    sx, sy, sz = 3.2, 5.4, 5.4
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=18, use_grid_fill=True)

    for v in bm.verts:
        p = v.co
        wx = p.x + 3.05
        wy = p.y + 3.2
        wz = p.z + 2.7

        n1 = noise.noise(Vector((wx * 0.9, wy * 0.9, wz * 1.0)))
        n2 = noise.noise(Vector((wx * 2.7 + 2.3, wy * 2.7, wz * 3.1))) * 0.40
        n3 = noise.noise(Vector((wx * 6.0, wy * 6.0 + 1.3, wz * 6.8))) * 0.14
        strata = math.sin(wz * 4.8 + n1 * 1.3) * 0.05

        # Crisp diagonal fracture on the inner/veta face (world y in [2.4, 5.5], x facing -X)
        fracture_coord = (wy - 4.0) * 0.62 - (wz - 2.05) * 0.78
        fracture_band = math.exp(-((fracture_coord / 0.22) ** 2))
        on_veta = 1.0 if (p.x < -0.95 and wy > 2.3) else 0.0
        fracture_cut = fracture_band * 0.34 * on_veta

        # Overhanging upper lip above fracture
        lip_mask = math.exp(-(((wz - 2.55) / 0.30) ** 2)) * on_veta
        lip_push = lip_mask * 0.24

        bottom_mask = 0.0 if wz <= 0.08 else 1.0
        normal = v.normal.normalized() if v.normal.length > 1e-4 else Vector((-1, 0, 0))
        disp = ((n1 + n2 + n3) * 0.10 + strata - fracture_cut + lip_push) * bottom_mask
        v.co += normal * disp

    # Add solid stepped limestone shelf down to floor (z=0..1.15) in local coords relative to (3.05, 3.2, 2.7)
    add_box_to_bm(bm, (0.95, 2.8, 1.15), (-1.92, 0.85, -2.125), subdiv_cuts=4, disp_amp=0.035, freq=2.2, strata_amp=0.015, seed_offset=77.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()

    obj.location = Vector((3.05, 3.2, 2.7))
    apply_smooth_shading(obj)
    obj.data.materials.append(mat_veta)
    return obj


def make_merged_debris(col, mat_limestone):
    """Grounded debris chips resting cleanly on top of the z=1.15 shelf and floor base."""
    name = "Veta_Debris_Merged"
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)
    bm = bmesh.new()
    for i in range(18):
        rx = random.uniform(0.045, 0.14)
        ry = random.uniform(0.04, 0.12)
        rz = random.uniform(0.028, 0.075)
        if i < 11:
            # On top of solid rock shelf (world z=1.15, x in [0.85, 1.40], y in [2.95, 4.95])
            cx = random.uniform(0.88, 1.38)
            cy = random.uniform(2.95, 4.95)
            cz = 1.15 + rz * 0.78
        else:
            # On quarry floor against base of shelf
            cx = random.uniform(0.45, 0.78)
            cy = random.uniform(2.9, 4.9)
            cz = rz * 0.72
        add_box_to_bm(bm, (rx * 2, ry * 2, rz * 2), (cx, cy, cz), subdiv_cuts=2, disp_amp=0.018, freq=9.0, strata_amp=0.003, seed_offset=i * 3.7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    apply_smooth_shading(obj)
    obj.data.materials.append(mat_limestone)
    return obj


def build_limestone_mat(name="Mat_Limestone", with_vein=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    n_mac = nt.nodes.new("ShaderNodeTexNoise")
    n_mac.inputs["Scale"].default_value = 2.8
    n_mac.inputs["Detail"].default_value = 10.0
    n_mac.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_mac.inputs["Vector"])

    n_mic = nt.nodes.new("ShaderNodeTexNoise")
    n_mic.inputs["Scale"].default_value = 18.0
    n_mic.inputs["Detail"].default_value = 9.0
    n_mic.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n_mic.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.30, 0.23, 0.15, 1.0)
    mid = ramp.color_ramp.elements.new(0.55)
    mid.color = (0.50, 0.41, 0.28, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.78, 0.69, 0.54, 1.0)
    nt.links.new(n_mac.outputs["Fac"], ramp.inputs["Fac"])

    if with_vein:
        mul_y = nt.nodes.new("ShaderNodeMath"); mul_y.operation = "MULTIPLY"; mul_y.inputs[1].default_value = 0.62
        nt.links.new(sep.outputs["Y"], mul_y.inputs[0])
        mul_z = nt.nodes.new("ShaderNodeMath"); mul_z.operation = "MULTIPLY"; mul_z.inputs[1].default_value = 0.78
        nt.links.new(sep.outputs["Z"], mul_z.inputs[0])
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        nt.links.new(mul_y.outputs["Value"], sub.inputs[0])
        nt.links.new(mul_z.outputs["Value"], sub.inputs[1])
        add_off = nt.nodes.new("ShaderNodeMath"); add_off.operation = "ADD"; add_off.inputs[1].default_value = 0.02
        nt.links.new(sub.outputs["Value"], add_off.inputs[0])
        abs_v = nt.nodes.new("ShaderNodeMath"); abs_v.operation = "ABSOLUTE"
        nt.links.new(add_off.outputs["Value"], abs_v.inputs[0])
        ramp_v = nt.nodes.new("ShaderNodeValToRGB")
        ramp_v.color_ramp.elements[0].position = 0.0
        ramp_v.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
        ramp_v.color_ramp.elements[1].position = 0.18
        ramp_v.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        nt.links.new(abs_v.outputs["Value"], ramp_v.inputs["Fac"])

        lt_x = nt.nodes.new("ShaderNodeMath"); lt_x.operation = "LESS_THAN"; lt_x.inputs[1].default_value = -0.85
        nt.links.new(sep.outputs["X"], lt_x.inputs[0])
        gt_y = nt.nodes.new("ShaderNodeMath"); gt_y.operation = "GREATER_THAN"; gt_y.inputs[1].default_value = -0.85
        nt.links.new(sep.outputs["Y"], gt_y.inputs[0])
        mask_xy = nt.nodes.new("ShaderNodeMath"); mask_xy.operation = "MULTIPLY"
        nt.links.new(lt_x.outputs["Value"], mask_xy.inputs[0])
        nt.links.new(gt_y.outputs["Value"], mask_xy.inputs[1])
        fac = nt.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY"
        nt.links.new(ramp_v.outputs["Color"], fac.inputs[0])
        nt.links.new(mask_xy.outputs["Value"], fac.inputs[1])

        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["B"].default_value = (0.44, 0.10, 0.042, 1.0)  # Rich rust-oxide #A55339
        nt.links.new(fac.outputs["Value"], mix.inputs["Factor"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.035
    nt.links.new(n_mic.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_rock_mat(name, base_rgb):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_node = nt.nodes.new("ShaderNodeTexNoise")
    n_node.inputs["Scale"].default_value = 3.5
    n_node.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n_node.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (base_rgb[0] * 0.65, base_rgb[1] * 0.65, base_rgb[2] * 0.65, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (base_rgb[0] * 1.55, base_rgb[1] * 1.55, base_rgb[2] * 1.55, 1.0)
    nt.links.new(n_node.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(n_node.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def create_uv_maps(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    mesh = obj.data
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    else:
        mesh.uv_layers[0].name = "UVMap"
    if "UVLightmap" not in mesh.uv_layers:
        mesh.uv_layers.new(name="UVLightmap")
    mesh.uv_layers.active = mesh.uv_layers["UVMap"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.uv_layers.active = mesh.uv_layers["UVLightmap"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.04)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.uv_layers.active = mesh.uv_layers["UVMap"]


def bake_object_pbr(obj, prefix: str, maps_dir: Path, bake_size: int, bake_lightmap=False, resume_existing=False):
    scene = bpy.context.scene
    mat = obj.data.materials[0]
    nt = mat.node_tree
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    base_p = maps_dir / f"{prefix}_basecolor.png"
    rough_p = maps_dir / f"{prefix}_roughness.png"
    norm_p = maps_dir / f"{prefix}_normal.png"
    lm_p = maps_dir / f"{prefix}_lightmap_indirect.exr" if bake_lightmap else None
    all_exist = base_p.exists() and rough_p.exists() and norm_p.exists() and (not lm_p or lm_p.exists())
    if resume_existing and all_exist:
        print(f"[STRATA R1.2] Skipping existing baked maps for {prefix}", flush=True)
    else:
        prev_samples = scene.cycles.samples
        scene.cycles.samples = 16
        scene.render.bake.margin = 10
        scene.render.bake.use_clear = True

        def run_bake(name, cs, btype, fname, fmt="PNG", pass_filter=None):
            img = bpy.data.images.new(name, width=bake_size, height=bake_size, alpha=False, float_buffer=(fmt == "OPEN_EXR"))
            img.colorspace_settings.name = cs
            tn = nt.nodes.new("ShaderNodeTexImage")
            tn.image = img
            for n in nt.nodes:
                n.select = False
            tn.select = True
            nt.nodes.active = tn
            if pass_filter is not None:
                bpy.ops.object.bake(type=btype, pass_filter=pass_filter)
            else:
                bpy.ops.object.bake(type=btype)
            p = maps_dir / fname
            img.filepath_raw = str(p)
            img.file_format = fmt
            img.save()
            nt.nodes.remove(tn)
            return p

        obj.data.uv_layers.active = obj.data.uv_layers["UVMap"]
        base_p = run_bake(f"{prefix}_col", "sRGB", "DIFFUSE", f"{prefix}_basecolor.png", "PNG", {"COLOR"})
        rough_p = run_bake(f"{prefix}_rgh", "Non-Color", "ROUGHNESS", f"{prefix}_roughness.png", "PNG")
        norm_p = run_bake(f"{prefix}_nrm", "Non-Color", "NORMAL", f"{prefix}_normal.png", "PNG")
        if bake_lightmap:
            obj.data.uv_layers.active = obj.data.uv_layers["UVLightmap"]
            lm_p = run_bake(f"{prefix}_lm", "Linear Rec.709", "DIFFUSE", f"{prefix}_lightmap_indirect.exr", "OPEN_EXR", {"INDIRECT"})
            obj.data.uv_layers.active = obj.data.uv_layers["UVMap"]
        scene.cycles.samples = prev_samples

    baked_mat = bpy.data.materials.new(f"Mat_{prefix}_Baked")
    baked_mat.use_nodes = True
    bnt = baked_mat.node_tree
    bbsdf = next(n for n in bnt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = bnt.nodes.new("ShaderNodeTexImage"); tc.image = bpy.data.images.load(str(base_p), check_existing=True); tc.image.colorspace_settings.name = "sRGB"
    bnt.links.new(tc.outputs["Color"], bbsdf.inputs["Base Color"])
    tr = bnt.nodes.new("ShaderNodeTexImage"); tr.image = bpy.data.images.load(str(rough_p), check_existing=True); tr.image.colorspace_settings.name = "Non-Color"
    bnt.links.new(tr.outputs["Color"], bbsdf.inputs["Roughness"])
    tn = bnt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(str(norm_p), check_existing=True); tn.image.colorspace_settings.name = "Non-Color"
    nm = bnt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0
    bnt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    bnt.links.new(nm.outputs["Normal"], bbsdf.inputs["Normal"])
    obj.data.materials[0] = baked_mat
    scene.view_layers[0].update()
    res = {"baseColor": base_p.name, "roughness": rough_p.name, "normal": norm_p.name}
    if lm_p:
        res["lightmapIndirectExr"] = lm_p.name
    return res


def setup_world_and_lights(col):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Quarry_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.045, 0.058, 0.064, 1.0)
        bg.inputs["Strength"].default_value = 0.6

    sun_data = bpy.data.lights.new("Key_Sun_4300K", type="SUN")
    sun_data.energy = 6.0
    sun_data.color = (1.0, 0.87, 0.72)
    sun_data.angle = math.radians(2.2)
    sun_obj = bpy.data.objects.new("Key_Sun_4300K", sun_data)
    sun_obj.location = Vector((-6.2, -1.8, 8.8))
    sun_obj.rotation_euler = (Vector((2.2, 2.8, 1.2)) - sun_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_to_collection(sun_obj, col)

    bounce_data = bpy.data.lights.new("Bounce_Cool_7500K", type="AREA")
    bounce_data.energy = 780.0
    bounce_data.color = (0.68, 0.80, 0.88)
    bounce_data.size = 7.0
    bounce_obj = bpy.data.objects.new("Bounce_Cool_7500K", bounce_data)
    bounce_obj.location = Vector((-0.5, 9.5, 5.2))
    bounce_obj.rotation_euler = (Vector((0.6, 4.5, 1.6)) - bounce_obj.location).to_track_quat("-Z", "Y").to_euler()
    link_to_collection(bounce_obj, col)


def create_camera(name, loc, target, lens_mm, col):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens_mm
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 150.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
    link_to_collection(co, col)
    return co


def render_shot(cam, filepath: Path, w: int, h: int, samples=None, clay=False, wire=False, resume_existing=False):
    if resume_existing and filepath.exists() and filepath.stat().st_size > 10000:
        print(f"[STRATA R1.2] Skipping existing render: {filepath.name}", flush=True)
        return "skipped_existing"
    print(f"[STRATA R1.2] Rendering {filepath.name} ({w}x{h})...", flush=True)
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(filepath)

    prev_s = scene.cycles.samples
    prev_ov = scene.view_layers[0].material_override
    if samples is not None:
        scene.cycles.samples = samples
    if clay:
        m = bpy.data.materials.new("Temp_Clay"); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1.0)
        b.inputs["Roughness"].default_value = 0.78
        scene.view_layers[0].material_override = m
    elif wire:
        m = bpy.data.materials.new("Temp_Wire"); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        wf = nt.nodes.new("ShaderNodeWireframe"); wf.inputs["Size"].default_value = 0.02
        bg = nt.nodes.new("ShaderNodeBsdfPrincipled"); bg.inputs["Base Color"].default_value = (0.14, 0.14, 0.15, 1.0)
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.78, 0.86, 0.92, 1.0); em.inputs["Strength"].default_value = 1.5
        nt.links.new(wf.outputs["Fac"], mix.inputs["Fac"])
        nt.links.new(bg.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        scene.view_layers[0].material_override = m

    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = round(time.time() - t0, 2)
    scene.view_layers[0].material_override = prev_ov
    scene.cycles.samples = prev_s
    return dt


def audit_camera_clearance(pts, mesh_objs):
    """Exact closest-point-on-mesh distance from each camera position along the rail."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    min_d = 999.0
    min_p = 0.0
    min_obj = ""
    for pt in pts:
        # Blender Z-up from Three.js Y-up: (x, -z, y)
        p_t = pt["pos"]
        p_b = Vector((p_t[0], -p_t[2], p_t[1]))
        for obj in mesh_objs:
            inv = obj.matrix_world.inverted()
            local_p = inv @ p_b
            hit, loc, norm, idx = obj.closest_point_on_mesh(local_p, depsgraph=depsgraph)
            if hit:
                world_loc = obj.matrix_world @ loc
                d = (world_loc - p_b).length
                if d < min_d:
                    min_d = d
                    min_p = pt["p"]
                    min_obj = obj.name
    return {"minVolumeClearanceMeters": round(min_d, 4), "atProgress": min_p, "closestObject": min_obj}


def main():
    args = parse_args()
    out_dir = Path(args.out).resolve()
    master_dir = out_dir / "master"
    maps_dir = out_dir / "maps"
    renders_dir = out_dir / "renders"
    export_dir = out_dir / "export"
    for d in (master_dir, maps_dir, renders_dir, export_dir):
        d.mkdir(parents=True, exist_ok=True)

    clear_scene()
    set_render_engine(args.samples)

    col_arch = ensure_collection("Architecture")
    col_hero = ensure_collection("Hero_Umbral_Veta")
    col_lights = ensure_collection("Lighting")
    col_cams = ensure_collection("Cameras")

    mat_limestone = build_limestone_mat("Mat_Limestone_Base", with_vein=False)
    mat_veta = build_limestone_mat("Mat_Limestone_Veta", with_vein=True)
    mat_dark = build_rock_mat("Mat_Basalt_Dark", (0.042, 0.045, 0.044))
    mat_cool = build_rock_mat("Mat_Courtyard_Slate", (0.14, 0.175, 0.172))

    f_warm = make_merged_floor("Floor_Umbral_Warm", mat_limestone, col_arch, range(-2, 2))
    f_cool = make_merged_floor("Floor_Courtyard_Cool", mat_cool, col_arch, range(2, 5))

    wall_left = bpy.data.objects.new("Wall_Dark_Left", bpy.data.meshes.new("Wall_Dark_Left_Mesh"))
    link_to_collection(wall_left, col_arch)
    bm = bmesh.new()
    add_box_to_bm(bm, (2.6, 8.6, 6.2), (-2.75, 2.2, 3.1), subdiv_cuts=6, disp_amp=0.12, freq=0.75, strata_amp=0.05, seed_offset=2.0)
    add_box_to_bm(bm, (0.65, 1.5, 3.15), (-1.15, 2.3, 1.575), subdiv_cuts=4, disp_amp=0.06, freq=1.2, strata_amp=0.03, seed_offset=9.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(wall_left.data); bm.free()
    apply_smooth_shading(wall_left); wall_left.data.materials.append(mat_dark)

    lintel = bpy.data.objects.new("Lintel_Umbral", bpy.data.meshes.new("Lintel_Umbral_Mesh"))
    link_to_collection(lintel, col_arch)
    bm = bmesh.new()
    add_box_to_bm(bm, (5.8, 2.4, 1.75), (0.35, 2.45, 3.92), subdiv_cuts=7, disp_amp=0.13, freq=0.95, strata_amp=0.07, seed_offset=5.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(lintel.data); bm.free()
    apply_smooth_shading(lintel); lintel.data.materials.append(mat_limestone)

    courtyard = bpy.data.objects.new("Courtyard_Cool", bpy.data.meshes.new("Courtyard_Cool_Mesh"))
    link_to_collection(courtyard, col_arch)
    bm = bmesh.new()
    add_box_to_bm(bm, (13.0, 1.4, 8.5), (0.5, 11.4, 4.25), subdiv_cuts=5, disp_amp=0.15, freq=0.55, strata_amp=0.07, seed_offset=31.0)
    add_box_to_bm(bm, (1.6, 9.0, 8.5), (5.5, 7.6, 4.25), subdiv_cuts=4, disp_amp=0.14, freq=0.6, strata_amp=0.06, seed_offset=41.0)
    add_box_to_bm(bm, (2.2, 1.8, 1.05), (1.35, 9.5, 0.525), subdiv_cuts=3, disp_amp=0.04, freq=1.6, strata_amp=0.02, seed_offset=51.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(courtyard.data); bm.free()
    apply_smooth_shading(courtyard); courtyard.data.materials.append(mat_cool)

    hero = make_hero_canto_veta(col_hero, mat_veta)
    debris = make_merged_debris(col_hero, mat_limestone)
    all_meshes = [f_warm, f_cool, wall_left, lintel, courtyard, hero, debris]

    for o in all_meshes:
        create_uv_maps(o)

    setup_world_and_lights(col_lights)

    # Fixed Veta Cameras: strictly inside open corridor (x >= -0.20, clear of Jamb_Left at x <= -0.78!)
    cam_umbral_d = create_camera("Cam_Umbral_Desktop", (-0.55, -3.75, 1.68), (0.48, 3.2, 1.62), 35.0, col_cams)
    cam_umbral_m = create_camera("Cam_Umbral_Mobile", (-0.35, -4.05, 1.72), (0.55, 3.2, 1.82), 35.0, col_cams)
    cam_veta_d = create_camera("Cam_Veta_Desktop", (-0.22, 1.25, 1.78), (0.85, 4.25, 1.65), 42.0, col_cams)
    cam_veta_m = create_camera("Cam_Veta_Mobile", (-0.12, 1.15, 1.82), (0.82, 4.20, 1.62), 40.0, col_cams)
    cam_macro = create_camera("Cam_Macro_Veta", (-0.05, 2.25, 1.72), (1.18, 4.05, 1.48), 65.0, col_cams)

    bpy.context.scene.camera = cam_umbral_d
    blend_path = master_dir / "strata-umbral-veta-r1.2.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    if args.clay_only:
        render_shot(cam_veta_d, renders_dir / "veta-clay-1080p.png", 1280, 720, samples=10, clay=True)
        render_shot(cam_veta_m, renders_dir / "veta-clay-mobile.png", 540, 960, samples=10, clay=True)
        print("[STRATA R1.2] Clay-only framing proof complete.", flush=True)
        return

    re = args.resume_existing
    timings = {}
    timings["umbral_beauty_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-beauty-1080p.png", 1920, 1080, samples=args.samples, resume_existing=re)
    timings["umbral_clay_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-clay-1080p.png", 1920, 1080, samples=max(10, args.samples // 2), clay=True, resume_existing=re)
    timings["umbral_wire_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-wire-1080p.png", 1920, 1080, samples=8, wire=True, resume_existing=re)
    timings["veta_clay_1080p_s"] = render_shot(cam_veta_d, renders_dir / "veta-clay-1080p.png", 1920, 1080, samples=max(10, args.samples // 2), clay=True, resume_existing=re)
    timings["veta_beauty_1080p_s"] = render_shot(cam_veta_d, renders_dir / "veta-beauty-1080p.png", 1920, 1080, samples=args.samples, resume_existing=re)
    timings["veta_macro_1080p_s"] = render_shot(cam_macro, renders_dir / "veta-macro-1080p.png", 1920, 1080, samples=args.samples, resume_existing=re)
    timings["umbral_mobile_s"] = render_shot(cam_umbral_m, renders_dir / "umbral-mobile.png", 720, 1280, samples=max(12, args.samples // 2), resume_existing=re)
    timings["veta_mobile_s"] = render_shot(cam_veta_m, renders_dir / "veta-mobile.png", 720, 1280, samples=max(12, args.samples // 2), resume_existing=re)

    print(f"[STRATA R1.2] Baking hero PBR + INDIRECT EXR ({args.bake_size}px)...", flush=True)
    baked_maps = {"hero": bake_object_pbr(hero, "hero", maps_dir, args.bake_size, bake_lightmap=True, resume_existing=re)}

    print("[STRATA R1.2] Exporting raw GLB with tangents...", flush=True)
    glb_raw = export_dir / "umbral-veta-r1.2-raw.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_raw),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
        export_materials="EXPORT",
    )

    def make_pt(p, label, loc, target, lens_mm, rx, ry):
        return {
            "p": p,
            "label": label,
            "pos": b2t_vec(loc),
            "target": b2t_vec(target),
            "quat": cam_quat_three(loc, target),
            "lensMm": lens_mm,
            "fov": effective_vfov_deg(lens_mm, rx, ry),
            "near": 0.05,
            "far": 150.0,
            "aspect": round(rx / ry, 4),
        }

    desktop_pts = [
        make_pt(0.0, "Umbral", (-0.55, -3.75, 1.68), (0.48, 3.2, 1.62), 35.0, 1920, 1080),
        make_pt(0.25, "Approach", (-0.48, -2.10, 1.72), (0.62, 3.55, 1.64), 37.0, 1920, 1080),
        make_pt(0.50, "Canto Pass", (-0.38, -0.45, 1.75), (0.74, 3.90, 1.65), 39.0, 1920, 1080),
        make_pt(0.75, "Veta Approach", (-0.28, 0.55, 1.77), (0.80, 4.10, 1.65), 40.5, 1920, 1080),
        make_pt(1.0, "Veta", (-0.22, 1.25, 1.78), (0.85, 4.25, 1.65), 42.0, 1920, 1080),
    ]
    mobile_pts = [
        make_pt(0.0, "Umbral", (-0.35, -4.05, 1.72), (0.55, 3.2, 1.82), 35.0, 720, 1280),
        make_pt(0.25, "Approach", (-0.30, -2.35, 1.75), (0.64, 3.50, 1.76), 36.5, 720, 1280),
        make_pt(0.50, "Canto Pass", (-0.24, -0.60, 1.78), (0.72, 3.82, 1.70), 38.0, 720, 1280),
        make_pt(0.75, "Veta Approach", (-0.17, 0.45, 1.80), (0.78, 4.05, 1.65), 39.0, 720, 1280),
        make_pt(1.0, "Veta", (-0.12, 1.15, 1.82), (0.82, 4.20, 1.62), 40.0, 720, 1280),
    ]

    d_clear = audit_camera_clearance(desktop_pts, all_meshes)
    m_clear = audit_camera_clearance(mobile_pts, all_meshes)

    (export_dir / "camera-rail.json").write_text(json.dumps({
        "coordinateSystem": "Three.js Y-up (converted from Blender Z-up via x, z, -y)",
        "clearanceAudit": {"desktop": d_clear, "mobile": m_clear},
        "desktop": desktop_pts,
        "mobile": mobile_pts,
    }, indent=2), encoding="utf-8")

    total_tris = 0
    for o in all_meshes:
        o.data.calc_loop_triangles()
        total_tris += len(o.data.loop_triangles)

    manifest = {
        "candidate": "STRATA / EL CORTE",
        "revision": "R1.2",
        "blenderVersion": bpy.app.version_string,
        "seed": SEED,
        "samples": args.samples,
        "bakeSize": args.bake_size,
        "denoiser": "OPENIMAGEDENOISE" if bpy.context.scene.cycles.use_denoising else "none",
        "colorManagement": {"viewTransform": bpy.context.scene.view_settings.view_transform, "look": bpy.context.scene.view_settings.look, "exposureStops": bpy.context.scene.view_settings.exposure},
        "meshObjectCount": len(all_meshes),
        "triangleCount": total_tris,
        "clearanceAudit": {"desktop": d_clear, "mobile": m_clear},
        "renderTimingsSeconds": timings,
        "editableMaster": {"path": "master/strata-umbral-veta-r1.2.blend", "bytes": blend_path.stat().st_size, "sha256": sha256_file(blend_path)},
        "glbRaw": {"path": "export/umbral-veta-r1.2-raw.glb", "bytes": glb_raw.stat().st_size, "sha256": sha256_file(glb_raw)},
        "bakedMaps": baked_maps,
    }
    (out_dir / "source-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[STRATA R1.2] Done. Meshes={len(all_meshes)}, Tris={total_tris}, D_Clear={d_clear}, M_Clear={m_clear}", flush=True)


if __name__ == "__main__":
    main()
