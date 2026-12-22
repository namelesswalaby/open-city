"""The painted Oxgate boxcar: today's `oxgate_boxcar` (15.0 m over the couplers, 3.15 m wide, 4.63 m high,
walk-in floor at 1.10 m) drawn the painted way in two liveries.

    oxgate_boxcar_painted      weathered oxide red with sun-bleached blank panels, primer patch, rust runs and yard chalk
    oxgate_boxcar_painted_b    faded freight green with an ochre belt stripe, a mismatched oxide replacement door and chalk

Every moving part keeps its name, joint and hierarchy (`body`, `solid-colonly`, `door_l`, `door_r`, `bogie_a`,
`bogie_b`, `axle_a_1`, `axle_a_2`, `axle_b_1`, `axle_b_2`, plus `coupler_a` and `coupler_b` markers), and the walk-in
hold is in its own `inside` node under `body`. Outside posts, ribs, rivets, door hardware, rust and chalk marks are
painted into one 1024 x 512 image per livery; no words or railway names, matching today's unlettered car. Each has a
single-surface far model, `<name>_far`.

Run with:  python3 art/build.py oxgate_boxcar_painted
"""
import math
import os
import runpy
import struct
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import oc_build as oc
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, flip, mix, ramp, rgb

END = 7.10
HW = 1.575
SILL_Y = 0.77
UFRAME_Y = 0.86
FLOOR = 1.10
TOPS = 4.45
ROOF_EAVE = 4.52
ROOF_TOP = 4.63
PIVOT = 5.00
AX = 0.89
WR = 0.46
DOOR_W, DOOR_H = 3.00, 2.95
OPEN = 2.75

STYLES = {
    "": dict(
        seed=6101,
        body="#7b3527",
        patch="#924634",
        door_r="#7b3527",
        door_l="#763225",
        roof="#593a31",
        stripe=None,
        pinstripe="#cdbba0",
        blank="#cfc7b6",
        rail="#cbb178",
        under="#242220",
        metal="#56595b",
        lining="#978062",
        crate_a="#c4ae82",
        crate_b="#8c6e4b",
        band="#3a4c5e",
        variant="a",
    ),
    "_b": dict(
        seed=6129,
        body="#395243",
        patch="#3e4346",
        door_r="#78392b",      # mismatched shop replacement door
        door_l="#364d3f",
        roof="#47423c",
        stripe="#c79b42",
        pinstripe="#dfd3b2",
        blank="#b8b5aa",
        rail="#d8b95c",
        under="#232322",
        metal="#535759",
        lining="#a18c6e",
        crate_a="#b9a67d",
        crate_b="#7d6649",
        band="#7a352a",
        variant="b",
    ),
}


def borrow_train_solid(today_name):
    """Run today's multi-part train script and keep only its exact solid-colonly mesh."""
    kept = {}

    class Done(Exception):
        pass

    def catch(_name, parts, **_):
        kept["parts"] = parts
        raise Done

    was = oc.export
    oc.export = catch
    try:
        runpy.run_path(os.path.join(HERE, today_name + ".py"))
    except Done:
        pass
    finally:
        oc.export = was

    solid = next(p for p in kept["parts"] if "colonly" in p.name)
    solid.obj.parent = None
    solid.obj.location = (0.0, 0.0, 0.0)
    for p in kept["parts"]:
        if p is not solid:
            p.bm.free()
            bpy.data.objects.remove(p.obj)
    for o in list(bpy.data.objects):
        if o is not solid.obj:
            bpy.data.objects.remove(o)
    oc._markers.clear()
    oc._materials.clear()
    solid.finish()
    solid.obj.data.materials.clear()
    solid.obj.name = "solid-colonly"
    return solid.obj


def make_part(k, name, png, first, last, origin=(0.0, 0.0, 0.0), parent=None):
    """Build one named Blender mesh from quads[first:last] with its joint at `origin` (Blender coords)."""
    p_orig, parent_obj = parent if parent else ((0.0, 0.0, 0.0), None)
    mesh = bpy.data.meshes.new(name)
    verts, faces, uvs, cols, slots, roles = [], [], [], [], [], []
    W, H = k.sheet.w, k.sheet.h
    ox, oy, oz = origin
    for (pts, uv, _, role), cc in zip(k.quads[first:last], k.colours[first:last]):
        i = len(verts)
        if role not in roles:
            roles.append(role)
        slots += [roles.index(role)] * 2
        verts += [(p[0] - ox, -p[2] - oy, p[1] - oz) for p in pts]
        lum = [float(c.sum()) for c in cc]
        order = (0, 1, 2, 0, 2, 3) if abs(lum[0] - lum[2]) <= abs(lum[1] - lum[3]) else (0, 1, 3, 1, 2, 3)
        for t in (order[:3], order[3:]):
            faces.append([i + j for j in t])
            uvs += [(uv[j][0] / W, 1 - uv[j][1] / H) for j in t]
            cols += [cc[j] for j in t]
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    colour = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
    for i, (u, c) in enumerate(zip(uvs, cols)):
        layer.data[i].uv = u
        colour.data[i].color_srgb = (*[float(x) for x in c], 1.0)
    mesh.color_attributes.active_color = colour
    mesh.polygons.foreach_set("material_index", slots)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (ox - p_orig[0], oy - p_orig[1], oz - p_orig[2])
    if parent_obj is not None:
        obj.parent = parent_obj
    with open(png, "rb") as f:
        size = struct.unpack(">II", f.read(24)[16:])
    image = bpy.data.images.load(op.by_hand(png, size) or png, check_existing=True)
    for role in roles:
        obj.data.materials.append(op.painted_material(role, image))
    return (origin, obj)


def add_marker(name, at, parent):
    p_orig, parent_obj = parent
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = "ARROWS"
    obj.empty_display_size = 0.05
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (at[0] - p_orig[0], at[1] - p_orig[1], at[2] - p_orig[2])
    obj.parent = parent_obj
    return obj


# ------------------------------------------------------------------ painting
def chalk_marks(r, x0, y0, kind="tally", ink="#ece7d8"):
    """Yardman's chalk marks without letters: tallies, routing diamonds, inspection crosses."""
    if kind == "tally":
        for i in range(4):
            ax = x0 + i * 0.075
            r.fill(ink, r.line(ax, y0, ax + 0.012, y0 + 0.24, 0.020), 0.82)
        r.fill(ink, r.line(x0 - 0.03, y0 + 0.04, x0 + 0.26, y0 + 0.21, 0.020), 0.82)
        for i in range(2):
            ax = x0 + 0.36 + i * 0.075
            r.fill(ink, r.line(ax, y0 + 0.01, ax + 0.01, y0 + 0.23, 0.020), 0.78)
    elif kind == "diamond":
        pts = [(x0, y0 + 0.18), (x0 + 0.18, y0 + 0.34), (x0 + 0.36, y0 + 0.18), (x0 + 0.18, y0 + 0.02)]
        for i in range(4):
            a, b = pts[i], pts[(i + 1) % 4]
            r.fill(ink, r.line(a[0], a[1], b[0], b[1], 0.022), 0.80)
        r.fill(ink, r.line(x0 + 0.08, y0 + 0.18, x0 + 0.28, y0 + 0.18, 0.018), 0.75)
    elif kind == "circle_x":
        for i in range(10):
            a0 = math.tau * i / 10
            a1 = math.tau * (i + 1) / 10
            r.fill(ink, r.line(x0 + 0.14 * math.cos(a0), y0 + 0.14 * math.sin(a0),
                               x0 + 0.14 * math.cos(a1), y0 + 0.14 * math.sin(a1), 0.020), 0.80)
        r.fill(ink, r.line(x0 - 0.09, y0 - 0.09, x0 + 0.09, y0 + 0.09, 0.018), 0.78)
        r.fill(ink, r.line(x0 - 0.09, y0 + 0.09, x0 + 0.09, y0 - 0.09, 0.018), 0.78)


def paint_side(r, st, is_left):
    """One full car side: 14.20 m wide by 3.68 m high (SILL_Y 0.77 to TOPS 4.45).
    Left side (`+X`) is seen looking West: u=0 is South/B end (+z=7.1), u=14.2 is North/A end (-z=-7.1).
    Right side (`-X`) is seen looking East: u=0 is North/A end (-z=-7.1), u=14.2 is South/B end (+z=7.1)."""
    mh = r.mh
    sill_h = FLOOR - SILL_Y  # 0.33 m side sill at the bottom
    r.fill(st["body"])
    # Big soft sun fade first, darker towards the sill, warmer bleach high up
    r.mottle(2.8, 1.6, 0.10)
    r.light(ramp(r.Y, mh * 0.45, mh * 0.96) * (0.55 + 0.45 * r.noise(2.2, 1.2)), "#f3dfc0", 0.12)
    r.shade(1 - ramp(r.Y, 0.0, 0.95), SOOT, 0.36)

    # Graphic lines / belt stripes (different between painting A and painting B)
    if st["variant"] == "a":
        # Thin worn sill pinstripe and upper data-band rule
        r.fill(st["pinstripe"], r.box(0.22, sill_h + 0.14, r.mw - 0.22, sill_h + 0.19), 0.58)
    else:
        # Broad ochre visibility belt with twin cream rules
        y_belt = sill_h + 0.52
        r.fill(st["stripe"], r.box(0.18, y_belt, r.mw - 0.18, y_belt + 0.30), 0.85)
        r.fill(st["pinstripe"], r.box(0.18, y_belt + 0.33, r.mw - 0.18, y_belt + 0.365), 0.72)
        r.fill(st["pinstripe"], r.box(0.18, y_belt - 0.055, r.mw - 0.18, y_belt - 0.02), 0.72)
        # Peel and wear along the stripe
        r.fill(st["body"], ramp(r.noise(0.55, 0.22, 3), 0.68, 0.84) * r.box(0.18, y_belt - 0.06, r.mw - 0.18, y_belt + 0.37), 0.65)

    def u_from_bl_y(by):
        # bl_y in [-END..END]; game z = -by
        gz = -by
        return (END - gz) if is_left else (gz + END)

    # Top chord, side sill channel, and 14 outside vertical Z-posts
    r.fill(mix(st["body"], "#1a1412", 0.18), r.box(0, 0, r.mw, sill_h))
    r.light(r.box(0, sill_h - 0.03, r.mw, sill_h), "#ffe8c2", 0.28)
    r.shade(r.box(0, sill_h - 0.08, r.mw, sill_h - 0.03), NIGHT, 0.42)
    r.fill(mix(st["body"], "#1a1412", 0.15), r.box(0, mh - 0.12, r.mw, mh))
    r.shade(r.box(0, mh - 0.20, r.mw, mh - 0.12), NIGHT, 0.50)

    posts = [y for y in [-END + 0.12 + k * 0.92 for k in range(16)] if not (-1.7 < y < 1.7)]
    for by in posts:
        ux = u_from_bl_y(by)
        r.shade(r.box(ux + 0.045, sill_h, ux + 0.115, mh - 0.10), NIGHT, 0.48)
        r.fill(mix(st["body"], "#ffffff", 0.06), r.box(ux - 0.05, sill_h, ux + 0.05, mh - 0.10))
        r.light(r.box(ux - 0.05, sill_h, ux - 0.02, mh - 0.10), "#fff2d6", 0.26)
        for ry in np.arange(sill_h + 0.18, mh - 0.18, 0.28):
            r.shade(r.oval(ux + 0.008, ry - 0.006, 0.015, 0.015), NIGHT, 0.42)

    # Blank reporting boards mounted over the posts, and asymmetric repair patches
    u_big0, u_big1 = sorted((u_from_bl_y(-5.6), u_from_bl_y(-3.2)))
    u_sm0, u_sm1 = sorted((u_from_bl_y(4.0), u_from_bl_y(5.2)))
    if st["variant"] == "a":
        if not is_left:
            p0, p1 = sorted((u_from_bl_y(2.15), u_from_bl_y(3.65)))
            r.fill(st["patch"], r.box(p0, 1.80 - SILL_Y, p1, 3.20 - SILL_Y), 0.90)
            r.raised(p0, 1.80 - SILL_Y, p1, 3.20 - SILL_Y, 0.025, a=0.45)
        r.shade(r.box(u_big0 + 0.03, 3.05 - SILL_Y - 0.04, u_big1 + 0.04, 3.75 - SILL_Y), NIGHT, 0.45)
        r.fill(st["blank"], r.box(u_big0, 3.05 - SILL_Y, u_big1, 3.75 - SILL_Y), 0.94)
        r.raised(u_big0, 3.05 - SILL_Y, u_big1, 3.75 - SILL_Y, 0.02, a=0.35)
        r.shade(r.box(u_sm0 + 0.03, 1.75 - SILL_Y - 0.04, u_sm1 + 0.04, 2.25 - SILL_Y), NIGHT, 0.45)
        r.fill(st["blank"], r.box(u_sm0, 1.75 - SILL_Y, u_sm1, 2.25 - SILL_Y), 0.92)
    else:
        if is_left:
            p0, p1 = sorted((u_from_bl_y(-2.95), u_from_bl_y(-1.75)))
            r.fill("#4b5f4f", r.box(p0, 1.45 - SILL_Y, p1, 2.65 - SILL_Y), 0.90)
            r.raised(p0, 1.45 - SILL_Y, p1, 2.65 - SILL_Y, 0.025, a=0.4)
        r.shade(r.box(u_big0 - 0.12, 2.85 - SILL_Y - 0.04, u_big1 + 0.14, 3.65 - SILL_Y), NIGHT, 0.45)
        r.fill(st["patch"], r.box(u_big0 - 0.15, 2.85 - SILL_Y, u_big1 + 0.10, 3.65 - SILL_Y), 0.95)
        r.raised(u_big0 - 0.15, 2.85 - SILL_Y, u_big1 + 0.10, 3.65 - SILL_Y, 0.02, a=0.35)
        r.fill(st["blank"], r.box(u_sm0 - 0.1, 1.95 - SILL_Y, u_sm1 + 0.15, 2.40 - SILL_Y), 0.90)

    # Doorway recess backup on the texture (for the far model where the wall isn't cut!)
    d0, d1 = sorted((u_from_bl_y(-1.5), u_from_bl_y(1.5)))
    if is_left:
        r.fill("#221c17", r.box(d0, sill_h, d1, sill_h + DOOR_H))
        r.fill("#6f573d", r.box(d0, sill_h, d1, sill_h + 0.22))
        r.fill("#4a3c2d", r.box(d0 + 0.15, sill_h + 0.22, d1 - 0.15, sill_h + 1.55), 0.55)

    # Upper and lower steel door tracks
    tr0 = u_from_bl_y(-(DOOR_W / 2 + 0.2))
    tr1 = u_from_bl_y(DOOR_W / 2 + (OPEN if is_left else 0.0) + 0.2)
    ta, tb = sorted((tr0, tr1))
    r.fill(st["metal"], r.box(ta, sill_h + DOOR_H + 0.04, tb, sill_h + DOOR_H + 0.13))
    r.shade(r.box(ta, sill_h + DOOR_H - 0.02, tb, sill_h + DOOR_H + 0.04), NIGHT, 0.62)
    r.fill(st["metal"], r.box(ta, sill_h - 0.10, tb, sill_h - 0.02))

    # End grab irons painted on the corner panels
    for end_u in (0.36, r.mw - 0.36):
        for k in range(3):
            gy = 1.50 + k * 0.45 - SILL_Y
            r.shade(r.box(end_u - 0.20, gy - 0.045, end_u + 0.22, gy - 0.01), NIGHT, 0.55)
            r.fill(st["rail"], r.box(end_u - 0.20, gy - 0.015, end_u + 0.20, gy + 0.02))

    # Rust blooms and rain streaks (asymmetric!)
    n_rust = r.noise(0.65, 0.45, 3)
    rust_band = (1 - ramp(r.Y, 0.05, 0.85)) * ramp(n_rust, 0.58 if st["variant"] == "a" else 0.52, 0.80)
    r.fill(RUST, rust_band, 0.65)
    for by in posts[::2 if is_left else 3]:
        ux = u_from_bl_y(by)
        r.drip(ux + 0.02, mh - 0.12, r.rng.uniform(0.6, 1.7), r.rng.uniform(0.05, 0.11), RUST, 0.48)
    for k in range(6):
        rx = r.rng.uniform(0.4, r.mw - 0.4)
        r.drip(rx, sill_h + 0.12, r.rng.uniform(0.18, 0.32), 0.08, RUST, 0.55)

    # Yard chalk marks (different places and symbols per side & variant, zero words)
    if st["variant"] == "a":
        if is_left:
            chalk_marks(r, 1.35, sill_h + 0.38, "tally")
            chalk_marks(r, 12.10, sill_h + 0.52, "diamond")
        else:
            chalk_marks(r, 2.25, sill_h + 0.44, "circle_x")
            chalk_marks(r, 10.60, sill_h + 0.36, "tally")
    else:
        if is_left:
            chalk_marks(r, 2.65, sill_h + 0.22, "circle_x", "#f2e59e")
            chalk_marks(r, 11.40, sill_h + 0.96, "tally")
        else:
            chalk_marks(r, 1.55, sill_h + 0.95, "diamond", "#f2e59e")
            chalk_marks(r, 11.95, sill_h + 0.24, "tally")

    # Fine grit last and faint
    r.mottle(0.12, 0.12, 0.025, warm=False)


def paint_end(r, st, is_b_end):
    """Dreadnaught pressed-steel car end: 3.15 m wide by 3.68 m high."""
    mh = r.mh
    sill_h = FLOOR - SILL_Y
    r.fill(st["body"])
    r.mottle(1.4, 1.2, 0.09)
    r.shade(1 - ramp(r.Y, 0.0, 0.9), SOOT, 0.38)
    r.fill(mix(st["body"], "#161210", 0.2), r.box(0, 0, r.mw, sill_h))

    # 7 horizontal pressed corrugation ribs
    for k in range(7):
        zy = sill_h + 0.35 + k * 0.44
        m = r.box(0.22, zy - 0.08, r.mw - 0.22, zy + 0.08)
        r.fill(mix(st["body"], "#ffffff", 0.07), m)
        r.light(r.box(0.22, zy + 0.03, r.mw - 0.22, zy + 0.08), "#ffe9c8", 0.30)
        r.shade(r.box(0.22, zy - 0.12, r.mw - 0.22, zy - 0.05), NIGHT, 0.52)

    # End grab irons on both corners
    for x0 in (0.18, r.mw - 0.58):
        for k in range(3):
            gy = 1.50 + k * 0.45 - SILL_Y
            r.shade(r.box(x0, gy - 0.04, x0 + 0.40, gy - 0.01), NIGHT, 0.55)
            r.fill(st["rail"], r.box(x0, gy - 0.01, x0 + 0.40, gy + 0.025))

    if is_b_end:
        # Shadow track of the vertical hand-brake staff and gear housing
        bx = r.mw / 2 + 0.55
        r.shade(r.box(bx - 0.07, sill_h, bx + 0.09, sill_h + 2.45), NIGHT, 0.45)
        r.fill(st["metal"], r.box(bx - 0.13, sill_h + 2.05, bx + 0.13, sill_h + 2.38))
        r.raised(bx - 0.13, sill_h + 2.05, bx + 0.13, sill_h + 2.38, 0.025)
    r.fill(RUST, (1 - ramp(r.Y, 0.05, 0.7)) * ramp(r.noise(0.45, 0.35), 0.55, 0.8), 0.55)
    r.mottle(0.12, 0.12, 0.025, warm=False)


def paint_door(r, st, colour):
    """Sliding steel boxcar door: 3.10 m wide by 3.03 m high."""
    r.fill(colour)
    r.mottle(1.2, 1.2, 0.09)
    r.raised(0.02, 0.02, r.mw - 0.02, r.mh - 0.02, 0.04, a=0.45)
    if st["variant"] == "b" and colour == st["door_l"]:
        y_belt = 0.52
        r.fill(st["stripe"], r.box(0.04, y_belt, r.mw - 0.04, y_belt + 0.30), 0.82)
        r.fill(st["pinstripe"], r.box(0.04, y_belt + 0.33, r.mw - 0.04, y_belt + 0.365), 0.70)
    # 4 vertical stiffening ribs + horizontal panel seams
    for ux in (0.42, 1.17, 1.92, 2.67):
        r.shade(r.box(ux + 0.03, 0.08, ux + 0.09, r.mh - 0.08), NIGHT, 0.48)
        r.fill(mix(colour, "#ffffff", 0.08), r.box(ux - 0.03, 0.08, ux + 0.03, r.mh - 0.08))
        r.light(r.box(ux - 0.03, 0.08, ux - 0.01, r.mh - 0.08), "#fff2d6", 0.28)
    for hy in (0.98, 2.02):
        r.shade(r.box(0.06, hy - 0.025, r.mw - 0.06, hy), NIGHT, 0.42)
    # Latch handle bar & route-card holder clip
    r.shade(r.box(0.24, 0.82, 0.34, 1.74), NIGHT, 0.55)
    r.fill(st["metal"], r.box(0.21, 0.85, 0.28, 1.75))
    r.fill("#1d1e20", r.box(2.26, 0.96, 2.64, 1.24))
    r.fill(st["blank"], r.box(2.29, 0.99, 2.61, 1.21))
    r.shade(1 - ramp(r.Y, 0.0, 0.55), SOOT, 0.35)
    r.fill(RUST, ramp(r.noise(0.4, 0.35), 0.62, 0.82) * (1 - ramp(r.Y, 0.0, 0.8)), 0.55)
    r.mottle(0.11, 0.11, 0.025, warm=False)


def paint_roof(r, st):
    """Roof laid sideways on the sheet (mw=14.32 along car, mh=3.24 across car)."""
    r.fill(st["roof"])
    r.mottle(2.2, 1.2, 0.12)
    # Galv / rust weathering down the crown and towards eaves
    mid = r.mh / 2
    crown = 1 - np.clip(np.abs(r.Y - mid) / (mid * 0.85), 0, 1)
    r.light(crown * (0.5 + 0.5 * r.noise(1.8, 0.8)), "#d8c7ab", 0.16)
    r.fill(RUST, ramp(r.noise(0.9, 0.55, 3), 0.54, 0.78), 0.48)
    # 14 standing-seam transverse ribs
    for k in range(1, 15):
        ux = k * (r.mw / 15.0)
        r.shade(r.box(ux + 0.03, 0.06, ux + 0.09, r.mh - 0.06), NIGHT, 0.48)
        r.light(r.box(ux - 0.03, 0.06, ux + 0.03, r.mh - 0.06), "#ffe8c8", 0.24)
    r.shade(np.maximum(r.Y < 0.14, r.Y > r.mh - 0.14).astype(np.float32), SOOT, 0.45)
    r.mottle(0.15, 0.15, 0.03, warm=False)


def paint_wheel(r, st):
    """Steel freight wheel face (0.92 x 0.92 m): bright worn tread rim, dark oil-stained dish, axle boss."""
    cx, cy = r.mw / 2, r.mh / 2
    r.fill("#222120")
    r.fill("#6f7375", r.oval(cx, cy, 0.45, 0.45))          # outer steel tyre rim
    r.fill("#2d2a27", r.oval(cx, cy, 0.37, 0.37))          # recessed wheel dish
    r.fill(RUST, r.oval(cx, cy, 0.35, 0.35) * (0.45 + 0.55 * r.noise(0.25, 0.25)), 0.45)
    r.fill(st["metal"], r.oval(cx, cy, 0.14, 0.14))        # hub boss
    r.fill("#181818", r.oval(cx, cy, 0.06, 0.06))          # grease cap shadow
    r.mottle(0.10, 0.10, 0.04, warm=False)


def paint_bogie(r, st):
    """Cast-steel Bettendorf truck sideframe (2.50 x 0.42 m): journal boxes, bolster spring pocket."""
    r.fill(st["under"])
    r.mottle(0.5, 0.25, 0.12)
    # Top arch bar & diagonal compression arms
    r.fill("#363533", r.box(0.05, r.mh - 0.09, r.mw - 0.05, r.mh - 0.01))
    r.light(r.box(0.05, r.mh - 0.03, r.mw - 0.05, r.mh - 0.01), "#cfc6b4", 0.22)
    # Central coil-spring window
    sx0, sx1 = r.mw / 2 - 0.26, r.mw / 2 + 0.26
    r.fill("#111112", r.box(sx0, 0.06, sx1, r.mh - 0.10))
    for i in range(3):
        cx = sx0 + 0.09 + i * 0.17
        r.fill("#4b4c4e", r.box(cx - 0.05, 0.08, cx + 0.05, r.mh - 0.12))
        for ky in np.arange(0.10, r.mh - 0.13, 0.055):
            r.shade(r.box(cx - 0.055, ky, cx + 0.055, ky + 0.022), NIGHT, 0.75)
    # Journal boxes at the two axles (2.50/2 +/- 0.89 => 0.36 and 2.14)
    for jx in (r.mw / 2 - AX, r.mw / 2 + AX):
        r.fill(st["metal"], r.box(jx - 0.16, 0.03, jx + 0.16, 0.27))
        r.raised(jx - 0.16, 0.03, jx + 0.16, 0.27, 0.025)
    r.fill(RUST, ramp(r.noise(0.35, 0.2), 0.52, 0.78), 0.42)


def paint_inside_wall(r, st):
    """Timber matchboard car lining with dark steel load-restraint rails."""
    r.blocks(st["lining"], 2.4, 0.19, 0.012, mix(st["lining"], "#1d1610", 0.55), vary=0.05, offset=0.37)
    r.mottle(1.4, 0.9, 0.09)
    for zy in (0.90, 2.10):
        r.shade(r.box(0, zy - 0.07, r.mw, zy - 0.04), NIGHT, 0.45)
        r.fill(st["under"], r.box(0, zy - 0.04, r.mw, zy + 0.04))
        r.light(r.box(0, zy + 0.02, r.mw, zy + 0.04), "#bdb8ac", 0.25)
    r.shade(1 - ramp(r.Y, 0.0, 0.55), SOOT, 0.45)
    r.shade(ramp(r.Y, r.mh - 0.55, r.mh), NIGHT, 0.38)


def paint_floor(r, st):
    """Heavy oak freight floor planks with oil stains and scuff tracks."""
    r.blocks("#7c6347", 0.94, 0.22, 0.014, "#2d2319", vary=0.06, offset=0.5)
    r.mottle(1.1, 0.8, 0.12)
    r.shade(ramp(r.noise(0.65, 0.55), 0.58, 0.80), "#2e241b", 0.55)
    r.mottle(0.12, 0.12, 0.03, warm=False)


def paint_crates(r, st):
    """Palletised cartons: wooden pallet base, stacked corrugated boxes, strapping bands."""
    r.fill(st["crate_a"])
    r.blocks(st["crate_a"], 0.92, 0.55, 0.020, "#3a2e22", vary=0.06, offset=0.0)
    # Wooden pallet slats at bottom 0.14 m
    r.fill("#6e5338", r.box(0, 0, r.mw, 0.14))
    for px in np.arange(0.12, r.mw - 0.1, 0.85):
        r.fill("#1d1712", r.box(px + 0.14, 0.03, px + 0.44, 0.11))
    # Packing tape & steel strapping bands (no text)
    for ky in np.arange(0.14 + 0.52, r.mh, 0.55):
        r.fill("#dfd3b4", r.box(0, ky - 0.05, r.mw, ky), 0.65)
    for sx in np.arange(0.28, r.mw, 0.46):
        r.fill("#1f2022", r.box(sx, 0.14, sx + 0.022, r.mh), 0.78)
    for cx in np.arange(0.46, r.mw - 0.2, 0.92):
        r.fill(st["band"], r.box(cx - 0.18, 0.30, cx + 0.18, 0.44), 0.80)
    r.shade(1 - ramp(r.Y, 0.0, 0.30), NIGHT, 0.35)


def paint_sheet(st, png):
    s = Sheet(1024, 512, ss=4, seed=st["seed"], base=st["under"])
    p = {}
    side_h = TOPS - SILL_Y  # 3.68 m
    p["side_l"] = s.place(456, 118, 2 * END, side_h, name="left side")
    paint_side(p["side_l"], st, is_left=True)
    p["side_r"] = s.place(456, 118, 2 * END, side_h, name="right side")
    paint_side(p["side_r"], st, is_left=False)

    p["end_b"] = s.place(102, 118, 2 * HW, side_h, name="brake end")
    paint_end(p["end_b"], st, is_b_end=True)
    p["end_a"] = s.place(102, 118, 2 * HW, side_h, name="plain end")
    paint_end(p["end_a"], st, is_b_end=False)

    p["roof"] = s.place(456, 104, 2 * END + 0.12, 2 * HW + 0.12, name="roof")
    paint_roof(p["roof"], st)

    p["door_l"] = s.place(100, 98, DOOR_W + 0.10, DOOR_H + 0.08, name="left sliding door")
    paint_door(p["door_l"], st, st["door_l"])
    p["door_r"] = s.place(100, 98, DOOR_W + 0.10, DOOR_H + 0.08, name="right sliding door")
    paint_door(p["door_r"], st, st["door_r"])

    p["bogie"] = s.place(88, 18, 2.50, 0.42, name="truck sideframe")
    paint_bogie(p["bogie"], st)
    p["wheel"] = s.place(44, 44, 2 * WR, 2 * WR, name="wheel face")
    paint_wheel(p["wheel"], st)
    r = p["tread"] = s.place(72, 12, 2.89, 0.14, name="wheel tread")
    r.fill("#74787a")
    r.mottle(0.4, 0.08, 0.10, warm=False)
    r.shade(r.box(0, 0, r.mw, 0.03), NIGHT, 0.5)

    p["in_side"] = s.place(352, 84, 2 * END - 0.14, TOPS - FLOOR, name="hold side lining")
    paint_inside_wall(p["in_side"], st)
    p["in_end"] = s.place(78, 84, 2 * HW - 0.14, TOPS - FLOOR, name="hold end lining")
    paint_inside_wall(p["in_end"], st)
    p["floor"] = s.place(160, 72, 7.0, 3.0, name="hold plank floor")
    paint_floor(p["floor"], st)
    p["crates"] = s.place(92, 60, 2.76, 1.80, name="pallet cartons")
    paint_crates(p["crates"], st)

    for n, col in (("under", st["under"]), ("metal", st["metal"]), ("rail", st["rail"]),
                   ("body", st["body"]), ("ceil", "#6b563e"), ("brake", "#1d1d1e")):
        r = p[n] = s.place(16, 16, 0.5, 0.5, name="plain " + n)
        r.fill(col)
        r.mottle(0.2, 0.2, 0.06)

    s.save(png)
    return s, p


# ------------------------------------------------------------------ geometry helpers
def add_hex_wheel(k, p, x, gz, gy, r, w):
    """6-sided wheel centred at game (x, gy, gz) on an X axle: 10 quads = 20 triangles."""
    xo, xi = (x + w / 2, x - w / 2) if x > 0 else (x - w / 2, x + w / 2)
    # 6 corners around (gz, gy)
    angs = [math.tau * i / 6 for i in range(6)]
    ro = [(xo, gy + r * math.sin(a), gz + r * math.cos(a)) for a in angs]
    ri = [(xi, gy + r * math.sin(a), gz + r * math.cos(a)) for a in angs]
    uvs = [(0.5 + 0.49 * math.cos(a), 0.5 + 0.49 * math.sin(a)) for a in angs]
    rx, ry, rw, rh = p["wheel"].rect

    def w_uv(idxs):
        return [(rx + uvs[i][0] * rw, ry + (1 - uvs[i][1]) * rh) for i in idxs]

    # Outer face (facing +X if x>0 else -X)
    if x > 0:
        k.quad_uv([ro[0], ro[1], ro[2], ro[3]], w_uv([0, 1, 2, 3]))
        k.quad_uv([ro[0], ro[3], ro[4], ro[5]], w_uv([0, 3, 4, 5]))
        k.quad_uv([ri[3], ri[2], ri[1], ri[0]], w_uv([3, 2, 1, 0]))
        k.quad_uv([ri[5], ri[4], ri[3], ri[0]], w_uv([5, 4, 3, 0]))
    else:
        k.quad_uv([ro[3], ro[2], ro[1], ro[0]], w_uv([3, 2, 1, 0]))
        k.quad_uv([ro[5], ro[4], ro[3], ro[0]], w_uv([5, 4, 3, 0]))
        k.quad_uv([ri[0], ri[1], ri[2], ri[3]], w_uv([0, 1, 2, 3]))
        k.quad_uv([ri[0], ri[3], ri[4], ri[5]], w_uv([0, 3, 4, 5]))

    tuv = p["tread"].uv(0, 0, 0.48, 0.14)
    for i in range(6):
        j = (i + 1) % 6
        if x > 0:
            k.quad([ro[j], ro[i], ri[i], ri[j]], tuv)
        else:
            k.quad([ro[i], ro[j], ri[j], ri[i]], tuv)


def add_bogie(k, p, gz):
    """One Bettendorf truck at game z = gz: 2 tapered sideframes + bolster = 8 quads = 16 triangles."""
    b_uv = p["bogie"].uv()
    u_uv = p["under"].uv()
    for sx in (-1, 1):
        x0, x1 = (sx * 0.91, sx * 1.05) if sx > 0 else (sx * 1.05, sx * 0.91)
        xf, xb = (x1, x0) if sx > 0 else (x0, x1)
        z_lo0, z_lo1 = gz - 1.25, gz + 1.25
        z_hi0, z_hi1 = gz - 0.95, gz + 0.95
        y0, y1 = 0.34, 0.76
        if sx > 0:
            k.quad([(xf, y0, z_lo1), (xf, y0, z_lo0), (xf, y1, z_hi0), (xf, y1, z_hi1)], b_uv)
            k.quad([(xb, y0, z_lo0), (xb, y0, z_lo1), (xb, y1, z_hi1), (xb, y1, z_hi0)], flip(b_uv))
        else:
            k.quad([(xf, y0, z_lo0), (xf, y0, z_lo1), (xf, y1, z_hi1), (xf, y1, z_hi0)], b_uv)
            k.quad([(xb, y0, z_lo1), (xb, y0, z_lo0), (xb, y1, z_hi0), (xb, y1, z_hi1)], flip(b_uv))
        k.up(x0, x1, z_hi0, z_hi1, y1, u_uv)
    k.box(-0.92, 0.92, 0.54, 0.78, gz - 0.20, gz + 0.20, u_uv, "NS")


def build_near(s, p):
    """Assemble all parts in one Skin so baked AO shades bogies, wheels, doors and hold together."""
    k = Skin(s)
    ranges = {}

    # ---------------- 1. body (exterior) ----------------
    q0 = len(k.quads)
    sl, sr = p["side_l"], p["side_r"]
    side_h = TOPS - SILL_Y
    # Left side (+X, east): u=0 at z=+END (7.1), u=14.2 at z=-END (-7.1); doorway z in [-1.5, +1.5], y in [1.10, 4.05]
    k.east(1.5, END, SILL_Y, TOPS, HW, sl.uv(0.0, 0.0, END - 1.5, side_h))
    k.east(-END, -1.5, SILL_Y, TOPS, HW, sl.uv(END + 1.5, 0.0, 2 * END, side_h))
    k.east(-1.5, 1.5, SILL_Y, FLOOR, HW, sl.uv(END - 1.5, 0.0, END + 1.5, FLOOR - SILL_Y))
    k.east(-1.5, 1.5, FLOOR + DOOR_H, TOPS, HW, sl.uv(END - 1.5, FLOOR + DOOR_H - SILL_Y, END + 1.5, side_h))

    # Right side (-X, west): u=0 at z=-END (-7.1), u=14.2 at z=+END (7.1); keep doorway opening behind door_r too
    k.west(-END, -1.5, SILL_Y, TOPS, -HW, sr.uv(0.0, 0.0, END - 1.5, side_h))
    k.west(1.5, END, SILL_Y, TOPS, -HW, sr.uv(END + 1.5, 0.0, 2 * END, side_h))
    k.west(-1.5, 1.5, SILL_Y, FLOOR, -HW, sr.uv(END - 1.5, 0.0, END + 1.5, FLOOR - SILL_Y))
    k.west(-1.5, 1.5, FLOOR + DOOR_H, TOPS, -HW, sr.uv(END - 1.5, FLOOR + DOOR_H - SILL_Y, END + 1.5, side_h))

    # Doorway jambs on open left side
    b_uv = p["body"].uv()
    k.south(HW - 0.07, HW, FLOOR, FLOOR + DOOR_H, -1.5, b_uv)
    k.north(HW - 0.07, HW, FLOOR, FLOOR + DOOR_H, 1.5, b_uv)
    k.down(HW - 0.07, HW, -1.5, 1.5, FLOOR + DOOR_H, b_uv)

    # Ends: B end at game z = +END (south), A end at game z = -END (north)
    k.south(-HW, HW, SILL_Y, TOPS, END, p["end_b"].uv())
    k.north(-HW, HW, SILL_Y, TOPS, -END, p["end_a"].uv())

    # Pitched roof flush with walls so no sky slit shows from track level (2 slopes + 2 end gables = 4 quads)
    rf = p["roof"]
    rx0, ry0, rw, rh = rf.rect
    k.quad_uv([(HW, TOPS, END), (HW, TOPS, -END),
               (0.0, ROOF_TOP, -END), (0.0, ROOF_TOP, END)],
              [(rx0 + 0.5, ry0 + rh - 0.5), (rx0 + rw - 0.5, ry0 + rh - 0.5),
               (rx0 + rw - 0.5, ry0 + rh * 0.5), (rx0 + 0.5, ry0 + rh * 0.5)])
    k.quad_uv([(-HW, TOPS, -END), (-HW, TOPS, END),
               (0.0, ROOF_TOP, END), (0.0, ROOF_TOP, -END)],
              [(rx0 + rw - 0.5, ry0 + 0.5), (rx0 + 0.5, ry0 + 0.5),
               (rx0 + 0.5, ry0 + rh * 0.5), (rx0 + rw - 0.5, ry0 + rh * 0.5)])
    r_end = rf.uv(0, 0, 1.0, 0.4)
    k.quad([(-HW, TOPS, END), (HW, TOPS, END), (0.02, ROOF_TOP, END), (-0.02, ROOF_TOP, END)], r_end)
    k.quad([(HW, TOPS, -END), (-HW, TOPS, -END), (-0.02, ROOF_TOP, -END), (0.02, ROOF_TOP, -END)], r_end)

    # Underframe underside, centre sill, and couplers at both ends
    u_uv, m_uv, rl_uv = p["under"].uv(), p["metal"].uv(), p["rail"].uv()
    k.down(-HW, HW, -END, END, UFRAME_Y, u_uv)
    k.box(-0.25, 0.25, 0.44, UFRAME_Y, -END, END, u_uv, "EWD")
    k.box(-0.17, 0.17, 0.75, 1.05, END, END + 0.51, m_uv, "SEWU")
    k.box(-0.17, 0.17, 0.75, 1.05, -END - 0.51, -END, m_uv, "NEWU")

    # B-end hand brake platform, staff, and wheel (at x=+0.55, game z = +END + 0.12)
    bz = END + 0.12
    k.box(0.10, 1.00, FLOOR + 0.08, FLOOR + 0.12, END, bz + 0.10, m_uv, "SU")
    k.box(0.52, 0.58, 0.80, FLOOR + 2.25, bz - 0.02, bz + 0.04, m_uv, "SE")
    br_uv = p["brake"].uv()
    wz = bz + 0.08
    wy = FLOOR + 2.30
    k.quad([(0.55, wy - 0.30, wz), (0.85, wy, wz), (0.55, wy + 0.30, wz), (0.25, wy, wz)], br_uv)
    k.quad([(0.25, wy, wz - 0.02), (0.55, wy + 0.30, wz - 0.02), (0.85, wy, wz - 0.02), (0.55, wy - 0.30, wz - 0.02)], br_uv)

    # Loading step under open left doorway (+X side, z in [-0.70, 0.70]): 2 treads + 2 sloped cheek stringers
    for y_top, x_out in ((0.35, HW + 0.57), (0.75, HW + 0.31)):
        k.box(HW - 0.02, x_out, y_top - 0.06, y_top, -0.70, 0.70, m_uv, "EU", uvs={"E": rl_uv})
    for sz in (-0.68, 0.68):
        pts = [(HW + 0.52, 0.29, sz), (HW - 0.02, 0.92, sz), (HW - 0.02, 1.00, sz), (HW + 0.52, 0.35, sz)]
        k.quad(pts, m_uv)
        k.quad(pts[::-1], m_uv)

    # Corner sill steps (4 corners) + proud corner ladder stiles on opposite corners
    for sx in (-1, 1):
        for ez in (-1, 1):
            x0, x1 = sorted((sx * (HW - 0.28), sx * (HW + 0.02)))
            z0, z1 = sorted((ez * (END - 0.02), ez * (END + 0.22)))
            k.box(x0, x1, 0.52, 0.57, z0, z1, rl_uv, "U" + ("S" if ez > 0 else "N"))
    for sx, gz in ((1, -(END - 0.35)), (-1, END - 0.35)):
        lx0, lx1 = sorted((sx * HW, sx * (HW + 0.09)))
        for dz in (-0.20, 0.20):
            k.box(lx0, lx1, 0.45, 2.85, gz + dz - 0.02, gz + dz + 0.02, rl_uv,
                  ("E" if sx > 0 else "W") + ("S" if dz > 0 else "N"))
    ranges["body"] = (q0, len(k.quads))

    # ---------------- 2. inside (walk-in cargo hold, node `inside`) ----------------
    q_in = len(k.quads)
    k.start_inside()
    ix, iz = HW - 0.07, END - 0.07
    k.up(-ix, ix, -iz, iz, FLOOR + 0.01, p["floor"].uv())
    k.down(-ix, ix, -iz, iz, TOPS - 0.01, p["ceil"].uv())

    ins = p["in_side"]
    in_h = TOPS - FLOOR
    k.west(-iz, -1.5, FLOOR, TOPS, ix, ins.uv(0.0, 0.0, iz - 1.5, in_h))
    k.west(1.5, iz, FLOOR, TOPS, ix, ins.uv(iz + 1.5, 0.0, 2 * iz, in_h))
    k.west(-1.5, 1.5, FLOOR + DOOR_H, TOPS, ix, ins.uv(iz - 1.5, DOOR_H, iz + 1.5, in_h))
    k.east(1.5, iz, FLOOR, TOPS, -ix, ins.uv(0.0, 0.0, iz - 1.5, in_h))
    k.east(-iz, -1.5, FLOOR, TOPS, -ix, ins.uv(iz + 1.5, 0.0, 2 * iz, in_h))
    k.east(-1.5, 1.5, FLOOR + DOOR_H, TOPS, -ix, ins.uv(iz - 1.5, DOOR_H, iz + 1.5, in_h))
    ine = p["in_end"].uv()
    k.north(-ix, ix, FLOOR, TOPS, iz, ine)
    k.south(-ix, ix, FLOOR, TOPS, -iz, ine)

    # Palletised cargo stacks at both ends matching solid-colonly bounds
    cr = p["crates"]
    k.box(-1.38, 1.38, FLOOR + 0.01, 2.79, 3.25, 6.85, cr.uv(0, 0, 2.76, 1.68), "NEWU")
    k.box(-1.38, 1.38, FLOOR + 0.01, 2.24, -6.85, -4.50, cr.uv(0, 0, 2.76, 1.13), "SEWU")
    ranges["inside"] = (q_in, len(k.quads))

    # ---------------- 3. sliding doors (`door_l`, `door_r`) ----------------
    for sx, tag, pic in ((1, "door_l", "door_l"), (-1, "door_r", "door_r")):
        qd = len(k.quads)
        gz = -OPEN if sx > 0 else 0.0
        xc = sx * (HW + 0.08)
        duv = p[pic].uv()
        euv = p["body"].uv()
        sides = "ENSU" if sx > 0 else "EWNSU"
        k.box(xc - 0.03, xc + 0.03, FLOOR + DOOR_H / 2 - (DOOR_H + 0.08) / 2,
              FLOOR + DOOR_H / 2 + (DOOR_H + 0.08) / 2,
              gz - (DOOR_W + 0.10) / 2, gz + (DOOR_W + 0.10) / 2,
              duv, sides, uvs={"N": euv, "S": euv, "U": euv, "E" if sx < 0 else "W": flip(duv)})
        ranges[tag] = (qd, len(k.quads))

    # ---------------- 4. bogies & 4 wheelsets ----------------
    for tag, py in (("a", PIVOT), ("b", -PIVOT)):
        qb = len(k.quads)
        add_bogie(k, p, -py)
        ranges["bogie_" + tag] = (qb, len(k.quads))
        for idx, dy in enumerate((AX, -AX)):
            qa = len(k.quads)
            gz = -(py + dy)
            for sx in (-1, 1):
                add_hex_wheel(k, p, sx * 0.72, gz, WR, WR, 0.14)
            k.box(-0.65, 0.65, WR - 0.065, WR + 0.065, gz - 0.065, gz + 0.065, m_uv, "NSD")
            ranges["axle_%s_%d" % (tag, idx + 1)] = (qa, len(k.quads))

    k.bake(strength=0.52, reach=2.6, ground=(0.76, 2.0), inset=0.20,
           inside=lambda pt: 0.94 if abs(pt[0]) < HW - 0.08 and abs(pt[2]) < END - 0.08 and FLOOR < pt[1] < TOPS else None)
    return k, ranges


def build_far(s_far, p):
    """Far LOD: ~56 triangles, 1 surface, matching livery, roof crown, open door dark recess, and trucks."""
    k = Skin(s_far)
    side_h = TOPS - SILL_Y
    k.east(-END, END, SILL_Y, TOPS, HW, p["side_l"].uv(0, 0, 2 * END, side_h))
    k.west(-END, END, SILL_Y, TOPS, -HW, p["side_r"].uv(0, 0, 2 * END, side_h))
    k.south(-HW, HW, SILL_Y, TOPS, END, p["end_b"].uv())
    k.north(-HW, HW, SILL_Y, TOPS, -END, p["end_a"].uv())
    # Slid-open left door plate and shut right door plate
    k.plate("east", -OPEN - 1.55, -OPEN + 1.55, FLOOR - 0.04, FLOOR + DOOR_H + 0.04, HW, p["door_l"].uv(), proud=0.06)
    k.plate("west", -1.55, 1.55, FLOOR - 0.04, FLOOR + DOOR_H + 0.04, -HW, p["door_r"].uv(), proud=0.06)
    # Pitched roof (2 slopes + 2 end gables, sealed flush)
    rf = p["roof"]
    rx0, ry0, rw, rh = rf.rect
    k.quad_uv([(HW, TOPS, END), (HW, TOPS, -END),
               (0.0, ROOF_TOP, -END), (0.0, ROOF_TOP, END)],
              [(rx0 + 0.5, ry0 + rh - 0.5), (rx0 + rw - 0.5, ry0 + rh - 0.5),
               (rx0 + rw - 0.5, ry0 + rh * 0.5), (rx0 + 0.5, ry0 + rh * 0.5)])
    k.quad_uv([(-HW, TOPS, -END), (-HW, TOPS, END),
               (0.0, ROOF_TOP, END), (0.0, ROOF_TOP, -END)],
              [(rx0 + rw - 0.5, ry0 + 0.5), (rx0 + 0.5, ry0 + 0.5),
               (rx0 + 0.5, ry0 + rh * 0.5), (rx0 + rw - 0.5, ry0 + rh * 0.5)])
    r_end = rf.uv(0, 0, 1.0, 0.4)
    k.quad([(-HW, TOPS, END), (HW, TOPS, END), (0.02, ROOF_TOP, END), (-0.02, ROOF_TOP, END)], r_end)
    k.quad([(HW, TOPS, -END), (-HW, TOPS, -END), (-0.02, ROOF_TOP, -END), (0.02, ROOF_TOP, -END)], r_end)
    k.down(-HW, HW, -END, END, SILL_Y, p["under"].uv())
    # Simplified trucks & wheel silhouettes so the car stands on rails at 140 m
    b_uv, u_uv, w_uv = p["bogie"].uv(), p["under"].uv(), p["wheel"].uv()
    for gz in (-PIVOT, PIVOT):
        k.box(-1.02, 1.02, 0.34, 0.78, gz - 1.25, gz + 1.25, u_uv, "NSEW", uvs={"E": b_uv, "W": b_uv})
        for dz in (-AX, AX):
            for sx in (-1, 1):
                wx = sx * 0.76
                pts = [(wx, 0.02, gz + dz + 0.40), (wx, 0.02, gz + dz - 0.40),
                       (wx, 0.78, gz + dz - 0.40), (wx, 0.78, gz + dz + 0.40)]
                k.quad(pts if sx > 0 else pts[::-1], w_uv)
                k.quad(pts[::-1] if sx > 0 else pts, w_uv)
    k.bake(strength=0.28, inset=0.8)
    return k


def main():
    only = os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None
    for tail, st in STYLES.items():
        if only is not None and tail not in only:
            continue
        name = "oxgate_boxcar_painted" + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")

        oc.reset()
        solid = borrow_train_solid("oxgate_boxcar")
        s, p = paint_sheet(st, png)
        k, ranges = build_near(s, p)

        body = make_part(k, "body", png, *ranges["body"], origin=(0.0, 0.0, 0.0))
        make_part(k, "inside", png, *ranges["inside"], origin=(0.0, 0.0, 0.0), parent=body)
        make_part(k, "door_l", png, *ranges["door_l"], origin=(HW + 0.08, OPEN, FLOOR + DOOR_H / 2), parent=body)
        make_part(k, "door_r", png, *ranges["door_r"], origin=(-(HW + 0.08), 0.0, FLOOR + DOOR_H / 2), parent=body)
        for tag, py in (("a", PIVOT), ("b", -PIVOT)):
            bg = make_part(k, "bogie_" + tag, png, *ranges["bogie_" + tag], origin=(0.0, py, 0.8), parent=body)
            for idx, dy in enumerate((AX, -AX)):
                make_part(k, "axle_%s_%d" % (tag, idx + 1), png, *ranges["axle_%s_%d" % (tag, idx + 1)],
                          origin=(0.0, py + dy, WR), parent=bg)

        solid.parent = body[1]
        solid.location = (0.0, 0.0, 0.0)
        add_marker("coupler_a", (0.0, 7.5, 0.9), body)
        add_marker("coupler_b", (0.0, -7.5, 0.9), body)

        op.export_painted(
            name, ROOT,
            "Painted Oxgate 50 ft outside-post boxcar (%s livery). Same size, solid shape, open hold (`inside`), "
            "moving doors (`door_l`, `door_r`), trucks (`bogie_a`, `bogie_b`), wheelsets (`axle_<a|b>_<1|2>`) and "
            "coupler markers as oxgate_boxcar, on one 1024 x 512 image." % ("oxide red" if not tail else "freight green"),
        )

        # Far model: 1 surface, quarter-size sheet
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        kf = build_far(s, p)
        kf.make(name + "_far", small)
        op.export_painted(
            name + "_far", ROOT,
            "Painted Oxgate boxcar from far off: quarter-size image, one surface, no solid shape.",
        )
        oc.reset()


if __name__ == "__main__":
    main()
