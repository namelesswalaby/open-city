"""Proof renderer for Gemini's Oxgate models (PACK.md, 16 December midday).

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python staging/gemini/proof.py -- <name> [name2 ...]

For each `<name>`, imports `mods/base/models/<name>.glb` and writes two 800x450 JPEG (quality 80)
Workbench renders into `staging/gemini/proofs/`:
  * `<name>_street.jpg`: eye-level (1.7 m) facing the +Z front, pulled back from the bounding-box
    diagonal and narrower vertical FOV so the full height and width stay in frame.
  * `<name>_above.jpg`: looking 60 deg down from front-right, aimed at the bounds centre and
    pulled back to fit the whole footprint and roofline.

Hides `*-colonly` collision meshes (matching Godot's building importer) while printing part info so
any stray collider on a street-thing is flagged immediately.
"""
import math
import os
import sys

import bpy
import mathutils

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "staging", "gemini", "proofs")


def render_model(name):
    glb = os.path.join(ROOT, "mods", "base", "models", name + ".glb")
    if not os.path.exists(glb):
        print(f"PROOF ERROR: missing {glb}")
        return
    os.makedirs(OUT_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_object_outline = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 450
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 80
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.52, 0.56, 0.62)

    # Compute visible bounds (hide -colonly meshes like Godot buildings; log if present)
    vis_meshes = []
    col_meshes = []
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        if obj.name.endswith("-colonly") or "-colonly" in obj.name:
            obj.hide_render = True
            obj.hide_viewport = True
            col_meshes.append(obj.name)
        else:
            vis_meshes.append(obj)

    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in vis_meshes for v in o.data.vertices]
    if not pts:
        print(f"PROOF ERROR: no visible geometry in {name}")
        return
    min_x = min(p.x for p in pts)
    max_x = max(p.x for p in pts)
    min_y = min(p.y for p in pts)   # Blender -Y == Game +Z (front of model)
    max_y = max(p.y for p in pts)
    min_z = min(p.z for p in pts)
    max_z = max(p.z for p in pts)
    mid_x = (min_x + max_x) / 2.0
    mid_y = (min_y + max_y) / 2.0
    mid_z = (min_z + max_z) / 2.0
    center = mathutils.Vector((mid_x, mid_y, mid_z))
    half_diag = 0.5 * math.sqrt(
        (max_x - min_x) ** 2 + (max_y - min_y) ** 2 + (max_z - min_z) ** 2
    )
    half_diag = max(half_diag, 0.5)

    # Subtle matte ground reference plane at z = -0.005 so floating parts show immediately
    bpy.ops.mesh.primitive_plane_add(
        size=max(400.0, half_diag * 12.0), location=(mid_x, mid_y, -0.005)
    )
    gnd = bpy.context.active_object
    gmat = bpy.data.materials.new("_proof_ground")
    gmat.diffuse_color = (0.28, 0.36, 0.25, 1.0)
    gnd.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("ProofCam")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36.0
    cam_data.clip_end = 2500.0
    cam = bpy.data.objects.new("ProofCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    sensor_h = cam_data.sensor_width * (scene.render.resolution_y / scene.render.resolution_x)

    def fit_dist(lens_mm, margin=1.18):
        half_fov_narrow = math.atan((0.5 * sensor_h) / lens_mm)
        return (half_diag / math.sin(half_fov_narrow)) * margin

    # 1. Street proof: eye level (1.7 m) facing the +Z front (Blender -Y), pulled back to fit full bounds
    cam_data.lens = 35.0
    d_street = max(fit_dist(cam_data.lens, margin=1.18), (max_y - min_y) * 0.5 + 2.5)
    cam_data.clip_start = max(0.15, d_street * 0.01)
    cam.location = mathutils.Vector((mid_x, mid_y - d_street, 1.70))
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    street_path = os.path.join(OUT_DIR, f"{name}_street.jpg")
    scene.render.filepath = street_path
    bpy.ops.render.render(write_still=True)

    # 2. Above proof: looking 60 deg down from front-right, pulled back to fit full bounds
    cam_data.lens = 45.0
    d_above = fit_dist(cam_data.lens, margin=1.18)
    cam_data.clip_start = max(0.15, d_above * 0.01)
    elev = math.radians(60.0)
    az_x, az_y = 0.32, -0.95
    az_len = math.hypot(az_x, az_y)
    dir_above = mathutils.Vector((
        (az_x / az_len) * math.cos(elev),
        (az_y / az_len) * math.cos(elev),
        math.sin(elev),
    ))
    cam.location = center + dir_above * d_above
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    above_path = os.path.join(OUT_DIR, f"{name}_above.jpg")
    scene.render.filepath = above_path
    bpy.ops.render.render(write_still=True)

    print(f"PROOF OK {name}: vis={len(vis_meshes)} col={len(col_meshes)} "
          f"bbox=({max_x-min_x:.2f}x{max_y-min_y:.2f}x{max_z-min_z:.2f}) -> {street_path}, {above_path}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for model_name in argv:
        render_model(model_name)
