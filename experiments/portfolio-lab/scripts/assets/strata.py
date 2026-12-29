"""
STRATA / EL CORTE R1 — Reproducible Blender 4.5 LTS DCC Pipeline
Generates continuous Umbral -> Veta quarry architecture, Cycles CPU renders
(beauty/clay/wire/macro/mobile), linear EXR lightmap proof, baked PBR textures,
raw glTF/GLB export, camera-rail.json (Three.js Y-up), and source-manifest.json.

Usage:
  blender.exe --background --factory-startup --python-exit-code 1 --python strata.py -- --out <dir>
"""

import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler, Matrix, noise


SEED = 20261222
random.seed(SEED)


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, help="Output directory for dcc/umbral-veta-r1")
    parser.add_argument("--samples", type=int, default=20, help="Cycles CPU beauty samples")
    parser.add_argument("--bake-size", type=int, default=1024, help="Baked PBR/lightmap texture resolution")
    parser.add_argument("--skip-bake", action="store_true", help="Skip texture baking step")
    return parser.parse_args(argv)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def b2t_vec(v):
    """Blender Z-up (x, y, z) -> Three.js Y-up (x, z, -y)."""
    return [round(float(v[0]), 5), round(float(v[2]), 5), round(float(-v[1]), 5)]


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_render_engine(samples: int):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 0
    scene.cycles.transparent_max_bounces = 4
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    # AgX color management locked at exposure 1.0
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 1.0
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


def make_displaced_block(name, size_xyz, loc_xyz, subdiv_cuts=4, disp_amp=0.14, freq=0.9, strata_amp=0.08, seed_offset=0.0):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((size_xyz[0], size_xyz[1], size_xyz[2], 1.0)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=subdiv_cuts, use_grid_fill=True)

    for v in bm.verts:
        p = v.co + Vector((loc_xyz[0] + seed_offset, loc_xyz[1] + seed_offset * 0.7, loc_xyz[2]))
        n1 = noise.noise(p * freq)
        n2 = noise.noise(p * (freq * 2.7 + 0.3)) * 0.45
        strata = math.sin(p.z * 3.8 + n1 * 1.4) * strata_amp
        dir_vec = v.normal.normalized() if v.normal.length > 1e-4 else Vector((0, 0, 1))
        # Keep bottom flat where touching floor
        bottom_mask = 0.0 if (v.co.z + loc_xyz[2] <= 0.05) else 1.0
        v.co += dir_vec * ((n1 + n2) * disp_amp + strata) * bottom_mask

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()

    obj.location = Vector(loc_xyz)
    for poly in mesh.polygons:
        poly.use_smooth = False
    return obj


def make_hero_canto_veta(col):
    """Hero Asset 1: Foreground right limestone canto with sculpted diagonal oxide fracture (Veta)."""
    name = "Hero_Limestone_Veta"
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    link_to_collection(obj, col)

    sx, sy, sz = 3.2, 5.2, 5.8
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=14, use_grid_fill=True)

    for v in bm.verts:
        # Local coordinates centered at 0; place hero corner cleanly
        p = v.co
        wx = p.x + 2.85
        wy = p.y + 3.0
        wz = p.z + 2.9

        n1 = noise.noise(Vector((wx * 0.85, wy * 0.85, wz * 0.95)))
        n2 = noise.noise(Vector((wx * 2.4 + 3.1, wy * 2.4, wz * 2.8))) * 0.45
        n3 = noise.noise(Vector((wx * 5.2, wy * 5.2 + 1.7, wz * 6.0))) * 0.2
        strata = math.sin(wz * 4.4 + n1 * 1.5) * 0.065

        # Diagonal fracture plane running across the limestone face
        # Prominent on inner-left / front-left face (seen in Veta shot)
        fracture_coord = (wy - 3.6) * 0.58 - (wz - 2.15) * 0.82
        fracture_band = math.exp(-((fracture_coord / 0.26) ** 2))
        on_veta_face = 1.0 if p.x < -0.9 else 0.35
        fracture_indent = fracture_band * 0.26 * on_veta_face

        # Step ledge along lower-mid Veta section
        ledge_mask = math.exp(-(((wz - 1.55) / 0.55) ** 2)) * (1.0 if p.x < -0.5 else 0.0)
        ledge_push = -ledge_mask * 0.32

        bottom_mask = 0.0 if wz <= 0.08 else 1.0
        normal = v.normal.normalized() if v.normal.length > 1e-4 else Vector((-1, 0, 0))
        disp = ((n1 + n2 + n3) * 0.14 + strata - fracture_indent + ledge_push) * bottom_mask
        v.co += normal * disp

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()

    obj.location = Vector((2.85, 3.0, 2.9))
    for poly in mesh.polygons:
        poly.use_smooth = False
    return obj


def add_debris_chips(col, mat_limestone):
    chips = []
    for i in range(14):
        rx = random.uniform(0.05, 0.18)
        ry = random.uniform(0.04, 0.14)
        rz = random.uniform(0.03, 0.10)
        chip = make_displaced_block(
            f"Veta_Debris_{i:02d}",
            (rx * 2, ry * 2, rz * 2),
            (
                random.uniform(1.05, 1.55),
                random.uniform(2.5, 4.9),
                random.uniform(0.03, 0.08),
            ),
            subdiv_cuts=2,
            disp_amp=0.025,
            freq=8.0,
            strata_amp=0.005,
            seed_offset=i * 3.1,
        )
        chip.rotation_euler = Euler((random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)))
        chip.data.materials.append(mat_limestone)
        link_to_collection(chip, col)
        chips.append(chip)
    return chips


def build_pbr_limestone_material(name="Mat_Limestone_Veta", with_vein=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.42
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep_xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tex_coord.outputs["Object"], sep_xyz.inputs["Vector"])

    # Multi-scale limestone noise
    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 2.6
    noise_macro.inputs["Detail"].default_value = 10.0
    noise_macro.inputs["Roughness"].default_value = 0.65
    nt.links.new(tex_coord.outputs["Object"], noise_macro.inputs["Vector"])

    noise_micro = nt.nodes.new("ShaderNodeTexNoise")
    noise_micro.inputs["Scale"].default_value = 16.0
    noise_micro.inputs["Detail"].default_value = 8.0
    noise_micro.inputs["Roughness"].default_value = 0.72
    nt.links.new(tex_coord.outputs["Object"], noise_micro.inputs["Vector"])

    # Limestone ramp: #8B7B60 -> #B6A382 -> #DFD3BC
    ramp_stone = nt.nodes.new("ShaderNodeValToRGB")
    ramp_stone.color_ramp.elements[0].position = 0.25
    ramp_stone.color_ramp.elements[0].color = (0.28, 0.22, 0.14, 1.0)
    e_mid = ramp_stone.color_ramp.elements.new(0.55)
    e_mid.color = (0.48, 0.39, 0.26, 1.0)
    ramp_stone.color_ramp.elements[1].position = 0.82
    ramp_stone.color_ramp.elements[1].color = (0.76, 0.67, 0.52, 1.0)
    nt.links.new(noise_macro.outputs["Fac"], ramp_stone.inputs["Fac"])

    if with_vein:
        # Diagonal rust-oxide vein mask matching geometry fracture: y*0.58 - z*0.82
        mul_y = nt.nodes.new("ShaderNodeMath")
        mul_y.operation = "MULTIPLY"
        mul_y.inputs[1].default_value = 0.58
        nt.links.new(sep_xyz.outputs["Y"], mul_y.inputs[0])

        mul_z = nt.nodes.new("ShaderNodeMath")
        mul_z.operation = "MULTIPLY"
        mul_z.inputs[1].default_value = 0.82
        nt.links.new(sep_xyz.outputs["Z"], mul_z.inputs[0])

        sub_yz = nt.nodes.new("ShaderNodeMath")
        sub_yz.operation = "SUBTRACT"
        nt.links.new(mul_y.outputs["Value"], sub_yz.inputs[0])
        nt.links.new(mul_z.outputs["Value"], sub_yz.inputs[1])

        offset_vein = nt.nodes.new("ShaderNodeMath")
        offset_vein.operation = "ADD"
        offset_vein.inputs[1].default_value = 0.28
        nt.links.new(sub_yz.outputs["Value"], offset_vein.inputs[0])

        # Perturb vein line with noise
        perturb = nt.nodes.new("ShaderNodeMath")
        perturb.operation = "ADD"
        nt.links.new(offset_vein.outputs["Value"], perturb.inputs[0])

        mul_noise = nt.nodes.new("ShaderNodeMath")
        mul_noise.operation = "MULTIPLY"
        mul_noise.inputs[1].default_value = 0.24
        nt.links.new(noise_macro.outputs["Fac"], mul_noise.inputs[0])
        nt.links.new(mul_noise.outputs["Value"], perturb.inputs[1])

        abs_vein = nt.nodes.new("ShaderNodeMath")
        abs_vein.operation = "ABSOLUTE"
        nt.links.new(perturb.outputs["Value"], abs_vein.inputs[0])

        ramp_vein = nt.nodes.new("ShaderNodeValToRGB")
        ramp_vein.color_ramp.elements[0].position = 0.0
        ramp_vein.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
        ramp_vein.color_ramp.elements[1].position = 0.16
        ramp_vein.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        nt.links.new(abs_vein.outputs["Value"], ramp_vein.inputs["Fac"])

        mix_col = nt.nodes.new("ShaderNodeMix")
        mix_col.data_type = "RGBA"
        mix_col.inputs["B"].default_value = (0.42, 0.12, 0.055, 1.0)  # Rust oxide #A55339 linear
        nt.links.new(ramp_vein.outputs["Color"], mix_col.inputs["Factor"])
        nt.links.new(ramp_stone.outputs["Color"], mix_col.inputs["A"])
        nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(ramp_stone.outputs["Color"], bsdf.inputs["Base Color"])

    # Roughness variation
    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.2
    ramp_r.color_ramp.elements[0].color = (0.72, 0.72, 0.72, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.85
    ramp_r.color_ramp.elements[1].color = (0.94, 0.94, 0.94, 1.0)
    nt.links.new(noise_micro.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])

    # Bump from micro + macro noise
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.04
    nt.links.new(noise_micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def build_dark_basalt_material(name="Mat_Basalt_Dark", base_rgb=(0.045, 0.048, 0.046)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    n_node = nt.nodes.new("ShaderNodeTexNoise")
    n_node.inputs["Scale"].default_value = 3.8
    n_node.inputs["Detail"].default_value = 9.0
    n_node.inputs["Roughness"].default_value = 0.68
    nt.links.new(tex_coord.outputs["Object"], n_node.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (base_rgb[0] * 0.65, base_rgb[1] * 0.65, base_rgb[2] * 0.65, 1.0)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (base_rgb[0] * 1.6, base_rgb[1] * 1.6, base_rgb[2] * 1.6, 1.0)
    nt.links.new(n_node.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.03
    nt.links.new(n_node.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def build_cool_slate_material():
    return build_dark_basalt_material("Mat_Courtyard_Slate", base_rgb=(0.14, 0.175, 0.172))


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


def setup_world_and_lights(col):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Quarry_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.052, 0.058, 1.0)
        bg.inputs["Strength"].default_value = 0.55

    # Warm grazing key light (~4300K) from upper-left raking across right canto & floor
    sun_data = bpy.data.lights.new("Key_Sun_4300K", type="SUN")
    sun_data.energy = 5.2
    sun_data.color = (1.0, 0.87, 0.72)
    sun_data.angle = math.radians(2.8)
    sun_obj = bpy.data.objects.new("Key_Sun_4300K", sun_data)
    sun_obj.location = Vector((-6.0, -2.5, 9.0))
    direction = Vector((2.6, 2.8, 1.4)) - sun_obj.location
    sun_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_to_collection(sun_obj, col)

    # Cool bounce area light (~7500K) inside recessed courtyard
    bounce_data = bpy.data.lights.new("Bounce_Cool_7500K", type="AREA")
    bounce_data.energy = 680.0
    bounce_data.color = (0.68, 0.79, 0.86)
    bounce_data.size = 6.5
    bounce_obj = bpy.data.objects.new("Bounce_Cool_7500K", bounce_data)
    bounce_obj.location = Vector((0.2, 9.2, 5.2))
    bdir = Vector((1.0, 4.5, 1.6)) - bounce_obj.location
    bounce_obj.rotation_euler = bdir.to_track_quat("-Z", "Y").to_euler()
    link_to_collection(bounce_obj, col)


def create_camera(name, loc, target, lens_mm, col):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.05
    cam_data.clip_end = 150.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    link_to_collection(cam_obj, col)
    return cam_obj


def bake_hero_maps(hero_obj, maps_dir: Path, bake_size: int):
    scene = bpy.context.scene
    mat = hero_obj.data.materials[0]
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    bpy.ops.object.select_all(action="DESELECT")
    hero_obj.select_set(True)
    bpy.context.view_layer.objects.active = hero_obj

    prev_samples = scene.cycles.samples
    scene.cycles.samples = 16
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True

    def bake_pass(img_name, colorspace, bake_type, file_name, file_format="PNG", pass_filter=None):
        img = bpy.data.images.new(img_name, width=bake_size, height=bake_size, alpha=False, float_buffer=(file_format == "OPEN_EXR"))
        img.colorspace_settings.name = colorspace
        tex_node = nt.nodes.new("ShaderNodeTexImage")
        tex_node.image = img
        for n in nt.nodes:
            n.select = False
        tex_node.select = True
        nt.nodes.active = tex_node
        if pass_filter is not None:
            bpy.ops.object.bake(type=bake_type, pass_filter=pass_filter)
        else:
            bpy.ops.object.bake(type=bake_type)
        out_path = maps_dir / file_name
        img.filepath_raw = str(out_path)
        img.file_format = file_format
        img.save()
        nt.nodes.remove(tex_node)
        return out_path

    # Diffuse color (albedo only, no lighting)
    hero_obj.data.uv_layers.active = hero_obj.data.uv_layers["UVMap"]
    base_path = bake_pass("HeroBaseColor", "sRGB", "DIFFUSE", "hero_basecolor.png", "PNG", {"COLOR"})
    rough_path = bake_pass("HeroRoughness", "Non-Color", "ROUGHNESS", "hero_roughness.png", "PNG")
    norm_path = bake_pass("HeroNormal", "Non-Color", "NORMAL", "hero_normal.png", "PNG")

    # Diffuse indirect lightmap on UVLightmap (EXR linear master)
    hero_obj.data.uv_layers.active = hero_obj.data.uv_layers["UVLightmap"]
    lm_path = bake_pass("HeroLightmapEXR", "Linear Rec.709", "DIFFUSE", "hero_lightmap_linear.exr", "OPEN_EXR", {"INDIRECT", "DIRECT"})
    hero_obj.data.uv_layers.active = hero_obj.data.uv_layers["UVMap"]

    # Create baked glTF-ready material on hero object for clean GLB export
    baked_mat = bpy.data.materials.new("Mat_Hero_Limestone_Baked")
    baked_mat.use_nodes = True
    bnt = baked_mat.node_tree
    bbsdf = next(n for n in bnt.nodes if n.type == "BSDF_PRINCIPLED")

    t_col = bnt.nodes.new("ShaderNodeTexImage")
    t_col.image = bpy.data.images.load(str(base_path), check_existing=True)
    t_col.image.colorspace_settings.name = "sRGB"
    bnt.links.new(t_col.outputs["Color"], bbsdf.inputs["Base Color"])

    t_r = bnt.nodes.new("ShaderNodeTexImage")
    t_r.image = bpy.data.images.load(str(rough_path), check_existing=True)
    t_r.image.colorspace_settings.name = "Non-Color"
    bnt.links.new(t_r.outputs["Color"], bbsdf.inputs["Roughness"])

    t_n = bnt.nodes.new("ShaderNodeTexImage")
    t_n.image = bpy.data.images.load(str(norm_path), check_existing=True)
    t_n.image.colorspace_settings.name = "Non-Color"
    nm = bnt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    bnt.links.new(t_n.outputs["Color"], nm.inputs["Color"])
    bnt.links.new(nm.outputs["Normal"], bbsdf.inputs["Normal"])

    scene.cycles.samples = prev_samples
    return baked_mat, {
        "baseColor": str(base_path),
        "roughness": str(rough_path),
        "normal": str(norm_path),
        "lightmapExr": str(lm_path),
    }


def render_shot(cam, filepath: Path, width: int, height: int, samples: int = None, clay=False, wire=False):
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(filepath)

    prev_samples = scene.cycles.samples
    prev_override = scene.view_layers[0].material_override
    prev_engine = scene.render.engine

    if samples is not None:
        scene.cycles.samples = samples

    if clay:
        clay_mat = bpy.data.materials.new("Temp_Clay")
        clay_mat.use_nodes = True
        bsdf = next(n for n in clay_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.78
        scene.view_layers[0].material_override = clay_mat

    if wire:
        wire_mat = bpy.data.materials.new("Temp_Wire")
        wire_mat.use_nodes = True
        nt = wire_mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        wf = nt.nodes.new("ShaderNodeWireframe")
        wf.inputs["Size"].default_value = 0.025
        c_bg = nt.nodes.new("ShaderNodeBsdfPrincipled")
        c_bg.inputs["Base Color"].default_value = (0.14, 0.14, 0.15, 1.0)
        c_line = nt.nodes.new("ShaderNodeEmission")
        c_line.inputs["Color"].default_value = (0.75, 0.85, 0.9, 1.0)
        c_line.inputs["Strength"].default_value = 1.6
        nt.links.new(wf.outputs["Fac"], mix.inputs["Fac"])
        nt.links.new(c_bg.outputs["BSDF"], mix.inputs[1])
        nt.links.new(c_line.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        scene.view_layers[0].material_override = wire_mat

    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0

    scene.view_layers[0].material_override = prev_override
    scene.cycles.samples = prev_samples
    scene.render.engine = prev_engine
    return round(dt, 2)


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

    mat_limestone = build_pbr_limestone_material("Mat_Limestone_Base", with_vein=False)
    mat_veta = build_pbr_limestone_material("Mat_Limestone_Veta", with_vein=True)
    mat_dark = build_dark_basalt_material("Mat_Basalt_Dark")
    mat_cool = build_cool_slate_material()

    # Floor slabs (cut quarry stone)
    for ix in range(-2, 3):
        for iy in range(-1, 5):
            slab = make_displaced_block(
                f"Slab_{ix}_{iy}",
                (2.15, 2.55, 0.25),
                (ix * 2.22, iy * 2.62, -0.125),
                subdiv_cuts=1,
                disp_amp=0.012,
                freq=1.8,
                strata_amp=0.005,
                seed_offset=ix * 7 + iy * 13,
            )
            slab.data.materials.append(mat_limestone if iy < 2 else mat_cool)
            link_to_collection(slab, col_arch)

    # Left dark basalt wall (frames Umbral left edge)
    left_wall = make_displaced_block(
        "Wall_Dark_Left", (1.6, 8.6, 6.2), (-2.95, 2.2, 3.1), subdiv_cuts=7, disp_amp=0.14, freq=0.75, strata_amp=0.06, seed_offset=2.0
    )
    left_wall.data.materials.append(mat_dark)
    link_to_collection(left_wall, col_arch)

    # Stepped inner jambs (center-left)
    jamb_a = make_displaced_block("Jamb_Inner_A", (0.95, 1.35, 3.35), (-1.45, 2.2, 1.68), subdiv_cuts=5, disp_amp=0.08, freq=1.2, strata_amp=0.04, seed_offset=11.0)
    jamb_a.data.materials.append(mat_limestone)
    link_to_collection(jamb_a, col_arch)

    jamb_b = make_displaced_block("Jamb_Inner_B", (0.9, 1.15, 3.35), (-0.42, 3.6, 1.68), subdiv_cuts=5, disp_amp=0.08, freq=1.3, strata_amp=0.04, seed_offset=19.0)
    jamb_b.data.materials.append(mat_limestone)
    link_to_collection(jamb_b, col_arch)

    # Rough limestone lintel overhead
    lintel = make_displaced_block("Lintel_Umbral", (6.2, 2.8, 2.5), (0.3, 2.5, 4.35), subdiv_cuts=8, disp_amp=0.16, freq=0.95, strata_amp=0.09, seed_offset=5.0)
    lintel.data.materials.append(mat_limestone)
    link_to_collection(lintel, col_arch)

    # Cool recessed courtyard walls + distant plinth
    back_wall = make_displaced_block("Courtyard_Wall_Back", (12.0, 1.4, 8.2), (1.0, 11.4, 4.1), subdiv_cuts=6, disp_amp=0.18, freq=0.55, strata_amp=0.08, seed_offset=31.0)
    back_wall.data.materials.append(mat_cool)
    link_to_collection(back_wall, col_arch)

    courtyard_right = make_displaced_block("Courtyard_Wall_Right", (1.6, 9.0, 8.2), (5.4, 7.6, 4.1), subdiv_cuts=5, disp_amp=0.16, freq=0.6, strata_amp=0.07, seed_offset=41.0)
    courtyard_right.data.materials.append(mat_cool)
    link_to_collection(courtyard_right, col_arch)

    plinth = make_displaced_block("Courtyard_Plinth", (2.1, 1.8, 1.05), (1.85, 9.2, 0.525), subdiv_cuts=3, disp_amp=0.04, freq=1.6, strata_amp=0.02, seed_offset=51.0)
    plinth.data.materials.append(mat_cool)
    link_to_collection(plinth, col_arch)

    # Hero limestone canto & Veta fracture
    hero = make_hero_canto_veta(col_hero)
    hero.data.materials.append(mat_veta)
    create_uv_maps(hero)
    add_debris_chips(col_hero, mat_limestone)

    setup_world_and_lights(col_lights)

    # Cameras
    cam_umbral_d = create_camera("Cam_Umbral_Desktop", (-0.35, -3.55, 1.68), (0.62, 3.2, 1.62), 35.0, col_cams)
    cam_umbral_m = create_camera("Cam_Umbral_Mobile", (-0.15, -3.85, 1.72), (0.72, 3.2, 1.85), 35.0, col_cams)
    cam_veta_d = create_camera("Cam_Veta_Desktop", (-0.45, 0.55, 2.08), (1.85, 3.35, 1.98), 55.0, col_cams)
    cam_veta_m = create_camera("Cam_Veta_Mobile", (-0.35, 0.45, 2.05), (1.72, 3.35, 1.95), 55.0, col_cams)
    cam_macro = create_camera("Cam_Macro_Veta", (0.28, 1.85, 2.15), (1.52, 3.25, 2.02), 85.0, col_cams)

    # Save master editable .blend with procedural shaders intact
    blend_path = master_dir / "strata-umbral-veta-r1.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # Render suite
    timings = {}
    timings["umbral_beauty_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-beauty-1080p.png", 1920, 1080, samples=args.samples)
    timings["umbral_clay_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-clay-1080p.png", 1920, 1080, samples=max(8, args.samples // 2), clay=True)
    timings["umbral_wire_1080p_s"] = render_shot(cam_umbral_d, renders_dir / "umbral-wire-1080p.png", 1920, 1080, samples=8, wire=True)
    timings["veta_beauty_1080p_s"] = render_shot(cam_veta_d, renders_dir / "veta-beauty-1080p.png", 1920, 1080, samples=args.samples)
    timings["veta_macro_1080p_s"] = render_shot(cam_macro, renders_dir / "veta-macro-1080p.png", 1920, 1080, samples=args.samples)
    timings["umbral_mobile_s"] = render_shot(cam_umbral_m, renders_dir / "umbral-mobile.png", 720, 1280, samples=max(12, args.samples // 2))
    timings["veta_mobile_s"] = render_shot(cam_veta_m, renders_dir / "veta-mobile.png", 720, 1280, samples=max(12, args.samples // 2))

    # Bake hero PBR & linear EXR lightmap
    baked_info = {}
    if not args.skip_bake:
        baked_mat, baked_info = bake_hero_maps(hero, maps_dir, args.bake_size)
        hero.data.materials[0] = baked_mat

    # Export raw GLB
    glb_raw = export_dir / "umbral-veta-raw.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_raw),
        export_format="GLB",
        use_selection=False,
        export_apply=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )

    # Export camera-rail.json in Three.js Y-up coordinates
    rail_points = [
        {"p": 0.0, "label": "Umbral", "pos": b2t_vec((-0.35, -3.55, 1.68)), "target": b2t_vec((0.62, 3.2, 1.62)), "lensMm": 35.0},
        {"p": 0.25, "label": "Approach", "pos": b2t_vec((-0.38, -2.15, 1.78)), "target": b2t_vec((0.95, 3.25, 1.75)), "lensMm": 39.0},
        {"p": 0.5, "label": "Canto Occlusion", "pos": b2t_vec((-0.42, -0.85, 1.92)), "target": b2t_vec((1.35, 3.30, 1.88)), "lensMm": 45.0},
        {"p": 0.75, "label": "Veta Reveal", "pos": b2t_vec((-0.44, -0.05, 2.02)), "target": b2t_vec((1.65, 3.32, 1.95)), "lensMm": 50.0},
        {"p": 1.0, "label": "Veta", "pos": b2t_vec((-0.45, 0.55, 2.08)), "target": b2t_vec((1.85, 3.35, 1.98)), "lensMm": 55.0},
    ]
    for pt in rail_points:
        # Vertical FOV for 36mm full-frame sensor at 16:9 (sensor_height = 20.25mm)
        sensor_h = 36.0 * (9.0 / 16.0)
        pt["fov"] = round(math.degrees(2.0 * math.atan(sensor_h / (2.0 * pt["lensMm"]))), 3)

    rail = {
        "coordinateSystem": "Three.js Y-up (converted from Blender Z-up via x, z, -y)",
        "controlPoints": rail_points,
        "mobile": {
            "umbral": {"pos": b2t_vec((-0.15, -3.85, 1.72)), "target": b2t_vec((0.72, 3.2, 1.85)), "lensMm": 35.0, "fov": 54.4},
            "veta": {"pos": b2t_vec((-0.35, 0.45, 2.05)), "target": b2t_vec((1.72, 3.35, 1.95)), "lensMm": 55.0, "fov": 36.2},
        },
    }
    rail_path = export_dir / "camera-rail.json"
    rail_path.write_text(json.dumps(rail, indent=2), encoding="utf-8")

    # Mesh stats
    total_tris = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            total_tris += len(o.data.loop_triangles)

    manifest = {
        "candidate": "STRATA / EL CORTE",
        "revision": "R1",
        "milestone": "DCC-FIRST Umbral + reversible transition to Veta",
        "blenderVersion": bpy.app.version_string,
        "seed": SEED,
        "colorManagement": {"viewTransform": bpy.context.scene.view_settings.view_transform, "look": bpy.context.scene.view_settings.look, "exposure": bpy.context.scene.view_settings.exposure},
        "provenance": "100% original procedural DCC geometry and shader graphs authored in strata.py; no external third-party textures or scans.",
        "license": "Proprietary lab prototype / original work",
        "triangleCount": total_tris,
        "renderTimingsSeconds": timings,
        "editableMaster": {
            "path": str(blend_path),
            "bytes": blend_path.stat().st_size,
            "sha256": sha256_file(blend_path),
        },
        "glbRaw": {
            "path": str(glb_raw),
            "bytes": glb_raw.stat().st_size,
            "sha256": sha256_file(glb_raw),
        },
        "bakedMaps": baked_info,
    }
    (out_dir / "source-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"[STRATA] Done. Tris={total_tris}, RawGLB={glb_raw.stat().st_size} bytes, Blend={blend_path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
