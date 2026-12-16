"""Proof renderer for Gemini's Oxgate models (PACK.md, 16 December midday).

Usage:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python staging/gemini/proof.py -- <name> [name2 ...]

For each `<name>`, imports `mods/base/models/<name>.glb` and writes two 800x450 JPEG (quality 80)
Workbench renders into `staging/gemini/proofs/`:
  * `<name>_street.jpg`: across the street, camera 1.7 m above ground and 25 m from the +Z front.
  * `<name>_above.jpg`: 105 m up looking 60 deg down onto the footprint and roofline.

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
    span = max(max_x - min_x, max_y - min_y, 4.0)

    # Subtle matte ground reference plane at z = -0.005 so floating parts show immediately
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(mid_x, mid_y, -0.005))
    gnd = bpy.context.active_object
    gmat = bpy.data.materials.new("_proof_ground")
    gmat.diffuse_color = (0.28, 0.36, 0.25, 1.0)
    gnd.data.materials.append(gmat)

    cam_data = bpy.data.cameras.new("ProofCam")
    cam = bpy.data.objects.new("ProofCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # 1. Street proof: 1.7 m above ground, 25 m in front of the +Z front face (Blender -Y)
    cam_data.lens = 35.0 if span > 14.0 else 55.0
    cam.location = mathutils.Vector((mid_x, min_y - 25.0, 1.70))
    aim_z = max(1.4, min(max_z * 0.45, 14.0))
    cam.rotation_euler = (mathutils.Vector((mid_x, mid_y, aim_z)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    street_path = os.path.join(OUT_DIR, f"{name}_street.jpg")
    scene.render.filepath = street_path
    bpy.ops.render.render(write_still=True)

    # 2. Above proof: 105 m up, looking 60 deg down (horizontal offset 105 / tan(60 deg) = 60.62 m)
    cam_data.lens = 45.0 if span > 26.0 else 85.0
    horiz = 105.0 / math.tan(math.radians(60.0))  # 60.62 m
    cam.location = mathutils.Vector((mid_x + horiz * 0.32, mid_y - horiz * 0.95, 105.0))
    cam.rotation_euler = (mathutils.Vector((mid_x, mid_y, max(0.5, max_z * 0.25))) - cam.location).to_track_quat("-Z", "Y").to_euler()
    above_path = os.path.join(OUT_DIR, f"{name}_above.jpg")
    scene.render.filepath = above_path
    bpy.ops.render.render(write_still=True)

    print(f"PROOF OK {name}: vis={len(vis_meshes)} col={len(col_meshes)} "
          f"bbox=({max_x-min_x:.2f}x{max_y-min_y:.2f}x{max_z-min_z:.2f}) -> {street_path}, {above_path}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for model_name in argv:
        render_model(model_name)
