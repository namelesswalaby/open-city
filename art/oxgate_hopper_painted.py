"""The painted Oxgate covered hopper: today's `oxgate_hopper` (15.0 m over the couplers, 3.2 m wide, 4.5 m to the roof
walk, three hopper bays, walk-on end platforms at 1.25 m) drawn the painted way in two liveries.

    oxgate_hopper_painted      cement pearl-grey with grain spill streaks from the trough hatch, rust patch and chalk
    oxgate_hopper_painted_b    Midwestern grain-service ochre-tan with an oxide-brown bay band, cream sill line and chalk

Every moving part keeps its exact name, joint and hierarchy (`body`, `solid-colonly`, `bogie_a`, `bogie_b`,
`axle_a_1`, `axle_a_2`, `axle_b_1`, `axle_b_2`, plus `coupler_a` and `coupler_b` markers). Side posts, welds, rivets,
hatch lids, spill streaks, rust and yard chalk marks are painted into one 1024 x 512 image per livery; no words or
railway names, matching today's unlettered car. Each has a single-surface far model, `<name>_far`.

Run with:  python3 art/build.py oxgate_hopper_painted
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
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, flip, mix, ramp

END = 7.00
HW = 1.60
TOP = 4.10
LOW = 1.50
KNEE = 5.20
ENDLOW = 2.60
PLAT = 1.25
PIVOT = 5.55
AX = 0.89
WR = 0.46
BAYS = (-3.1, 0.0, 3.1)

STYLES = {
    "": dict(
        seed=6203,
        body="#b4b3aa",
        bay="#a4a299",
        roof="#a2a198",
        patch="#979892",
        blank="#c8c6bc",
        streak="#dfd8c2",
        stripe="#e0be52",
        rail="#e2c25a",
        walk="#3d3d3b",
        under="#262524",
        metal="#56595b",
        chalk="#3b3a38",
        variant="a",
    ),
    "_b": dict(
        seed=6247,
        body="#b89563",
        bay="#67392b",
        roof="#8d724e",
        patch="#544b44",
        blank="#cfc4ac",
        streak="#e2d7be",
        stripe="#efe6cf",
        rail="#e4c356",
        walk="#383634",
        under="#252322",
        metal="#545759",
        chalk="#f0ead8",
        variant="b",
    ),
}


def borrow_train_solid(today_name):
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
def chalk_marks(r, x0, y0, kind, ink):
    if kind == "tally":
        for i in range(4):
            ax = x0 + i * 0.075
            r.fill(ink, r.line(ax, y0, ax + 0.012, y0 + 0.22, 0.020), 0.80)
        r.fill(ink, r.line(x0 - 0.03, y0 + 0.03, x0 + 0.26, y0 + 0.19, 0.020), 0.80)
        for i in range(3):
            ax = x0 + 0.35 + i * 0.075
            r.fill(ink, r.line(ax, y0 + 0.01, ax + 0.01, y0 + 0.21, 0.020), 0.76)
    elif kind == "diamond":
        pts = [(x0, y0 + 0.16), (x0 + 0.16, y0 + 0.30), (x0 + 0.32, y0 + 0.16), (x0 + 0.16, y0 + 0.02)]
        for i in range(4):
            a, b = pts[i], pts[(i + 1) % 4]
            r.fill(ink, r.line(a[0], a[1], b[0], b[1], 0.022), 0.78)
    elif kind == "circle_x":
        for i in range(10):
            a0, a1 = math.tau * i / 10, math.tau * (i + 1) / 10
            r.fill(ink, r.line(x0 + 0.13 * math.cos(a0), y0 + 0.13 * math.sin(a0),
                               x0 + 0.13 * math.cos(a1), y0 + 0.13 * math.sin(a1), 0.020), 0.78)
        r.fill(ink, r.line(x0 - 0.08, y0 - 0.08, x0 + 0.08, y0 + 0.08, 0.018), 0.76)
        r.fill(ink, r.line(x0 - 0.08, y0 + 0.08, x0 + 0.08, y0 - 0.08, 0.018), 0.76)


def paint_side(r, st, is_left):
    """Hopper side sheet: 14.00 m wide by 2.60 m high (y = LOW 1.50 to TOP 4.10).
    Left side (`+X`) u=0 at South/B end (+z=7.0), u=14.0 at North/A end (-z=-7.0).
    Right side (`-X`) u=0 at North/A end (-z=-7.0), u=14.0 at South/B end (+z=7.0)."""
    mh = r.mh
    r.fill(st["body"])
    r.mottle(2.6, 1.3, 0.09)
    r.light(ramp(r.Y, mh * 0.45, mh * 0.96) * (0.5 + 0.5 * r.noise(2.0, 1.0)), "#fff3dc", 0.10)
    r.shade(1 - ramp(r.Y, 0.0, 0.75), SOOT, 0.28)

    def u_from_bl_y(by):
        gz = -by
        return (END - gz) if is_left else (gz + END)

    # Graphic lines & lower band (distinct between A and B)
    if st["variant"] == "a":
        # Dashed yellow sill reflectors along the middle belly (between knees)
        k0, k1 = sorted((u_from_bl_y(-KNEE), u_from_bl_y(KNEE)))
        for ux in np.arange(k0 + 0.35, k1 - 0.4, 1.15):
            r.fill(st["stripe"], r.box(ux, 0.14, ux + 0.38, 0.21), 0.86)
        r.fill("#747570", r.box(0.2, mh - 0.32, r.mw - 0.2, mh - 0.27), 0.55)
    else:
        # Oxide-brown lower belt band + twin cream lines
        r.fill(st["bay"], r.box(0.0, 0.0, r.mw, 0.42), 0.92)
        r.fill(st["stripe"], r.box(0.15, 0.44, r.mw - 0.15, 0.52), 0.84)
        r.fill(st["bay"], r.box(0.15, 0.55, r.mw - 0.15, 0.585), 0.75)

    # Top chord, sloped/horizontal bottom chord, and 9 outside side posts
    r.fill(mix(st["body"], "#1e1c1a", 0.18), r.box(0, mh - 0.12, r.mw, mh))
    r.shade(r.box(0, mh - 0.19, r.mw, mh - 0.12), NIGHT, 0.45)
    k0, k1 = sorted((u_from_bl_y(-KNEE), u_from_bl_y(KNEE)))
    r.fill(mix(st["body"], "#1e1c1a", 0.18), r.box(k0, 0, k1, 0.12))
    r.light(r.box(k0, 0.09, k1, 0.12), "#fff2d8", 0.26)
    # Sloped bottom chords at both ends
    r.fill(mix(st["body"], "#1e1c1a", 0.18), r.line(0.0, ENDLOW - LOW + 0.04, k0, 0.04, 0.12))
    r.fill(mix(st["body"], "#1e1c1a", 0.18), r.line(k1, 0.04, r.mw, ENDLOW - LOW + 0.04, 0.12))

    # Bay divider weld seams
    for wy in (-1.55, 1.55):
        ux = u_from_bl_y(wy)
        r.shade(r.box(ux - 0.018, 0.12, ux + 0.018, mh - 0.12), SOOT, 0.38)

    for k in range(9):
        by = -END + 0.6 + k * (2 * END - 1.2) / 8
        ux = u_from_bl_y(by)
        r.shade(r.box(ux + 0.045, 0.0, ux + 0.11, mh - 0.10), NIGHT, 0.45)
        r.fill(mix(st["body"], "#ffffff", 0.08), r.box(ux - 0.05, 0.0, ux + 0.05, mh - 0.10))
        r.light(r.box(ux - 0.05, 0.0, ux - 0.02, mh - 0.10), "#fff7e4", 0.28)

    # Blank painted-out reporting panels & asymmetric patches / grain streaks
    b0, b1 = sorted((u_from_bl_y(-4.6), u_from_bl_y(-2.4)))
    s0, s1 = sorted((u_from_bl_y(3.3), u_from_bl_y(4.5)))
    r.shade(r.box(b0 + 0.03, 1.46, b1 + 0.04, 2.02), NIGHT, 0.38)
    r.fill(st["patch"] if st["variant"] == "b" else st["blank"], r.box(b0, 1.50, b1, 2.02), 0.90)
    r.fill(st["blank"], r.box(s0, 0.85, s1, 1.24), 0.88)

    if not is_left:
        # Pale grain/flour spill streaks down from the trough hatch line (matching today's right side)
        for by, ln in ((-4.6, 1.35), (-1.8, 0.95), (2.3, 1.65), (4.4, 0.75)):
            ux = u_from_bl_y(by)
            r.fill(st["streak"], r.line(ux, mh, ux + 0.03, mh - ln, 0.19, 0.05), 0.78)
            r.fill(st["streak"], r.line(ux + 0.28, mh, ux + 0.26, mh - ln * 0.66, 0.11, 0.04), 0.65)
    else:
        # Rusty patch on the left side (matching today's left side)
        rx0, rx1 = sorted((u_from_bl_y(3.25), u_from_bl_y(4.15)))
        m_rust = r.box(rx0, 0.35, rx1, 0.88) * (0.45 + 0.55 * r.noise(0.25, 0.20))
        r.fill(RUST, m_rust, 0.82)

    # Painted ladder rungs + shadows on the ladder corner of each side
    lad_by = (END - 0.35) if is_left else (-END + 0.35)
    lux = u_from_bl_y(lad_by)
    for k in range(7):
        ry = 2.00 + k * 0.30 - LOW
        r.shade(r.box(lux - 0.21, ry - 0.04, lux + 0.23, ry - 0.01), NIGHT, 0.55)
        r.fill(st["rail"], r.box(lux - 0.21, ry - 0.01, lux + 0.21, ry + 0.022))

    # Soft rust runs & yard chalk marks (zero words)
    r.fill(RUST, (1 - ramp(r.Y, 0.0, 0.65)) * ramp(r.noise(0.55, 0.35, 3), 0.58 if st["variant"] == "a" else 0.50, 0.80), 0.58)
    for ux in np.arange(0.9, r.mw - 0.8, 2.2):
        r.drip(ux, mh - 0.12, r.rng.uniform(0.4, 1.1), 0.07, RUST, 0.42)

    if st["variant"] == "a":
        chalk_marks(r, 2.55 if is_left else 4.10, 0.38, "tally", st["chalk"])
        chalk_marks(r, 9.80 if is_left else 10.75, 0.42, "diamond", st["chalk"])
    else:
        chalk_marks(r, 3.15 if is_left else 2.40, 0.66, "circle_x", st["chalk"])
        chalk_marks(r, 10.35 if is_left else 9.45, 0.64, "tally", st["chalk"])

    r.mottle(0.12, 0.12, 0.025, warm=False)


def paint_end(r, st, is_b_end):
    """Upper end sheet (3.20 x 1.50 m, y = ENDLOW 2.60 to TOP 4.10)."""
    r.fill(st["body"])
    r.mottle(1.2, 0.9, 0.09)
    for k in range(3):
        zy = 0.35 + k * 0.45
        r.shade(r.box(0.20, zy - 0.06, r.mw - 0.20, zy - 0.02), NIGHT, 0.48)
        r.fill(mix(st["body"], "#ffffff", 0.08), r.box(0.20, zy - 0.02, r.mw - 0.20, zy + 0.05))
        r.light(r.box(0.20, zy + 0.02, r.mw - 0.20, zy + 0.05), "#fff6e0", 0.28)
    # End ladder painted on A-end left / B-end right
    lx = r.mw - 0.45 if not is_b_end else 0.45
    for dx in (-0.22, 0.22):
        r.fill(st["rail"], r.box(lx + dx - 0.018, 0.0, lx + dx + 0.018, r.mh))
    for k in range(5):
        ry = 0.10 + k * 0.28
        r.shade(r.box(lx - 0.22, ry - 0.035, lx + 0.22, ry - 0.01), NIGHT, 0.5)
        r.fill(st["rail"], r.box(lx - 0.22, ry - 0.01, lx + 0.22, ry + 0.02))
    r.fill(RUST, ramp(r.noise(0.4, 0.3), 0.58, 0.80), 0.42)


def paint_roof(r, st):
    """Roof crown + hatch lids + spilled grain dust (14.0 x 3.24 m sideways)."""
    r.fill(st["roof"])
    r.mottle(2.0, 1.1, 0.10)
    r.fill(st["streak"], ramp(r.noise(1.1, 0.5), 0.50, 0.78) * r.oval(r.mw * 0.52, r.mh * 0.5, 6.2, 0.85, 0.5), 0.48)
    r.fill(RUST, ramp(r.noise(0.8, 0.5, 3), 0.58, 0.80), 0.40)
    for k in range(1, 14):
        ux = k * (r.mw / 14.0)
        r.shade(r.box(ux, 0.05, ux + 0.05, r.mh - 0.05), NIGHT, 0.38)
    r.mottle(0.14, 0.14, 0.03, warm=False)


def paint_hatch_top(r, st):
    """Trough hatch top (13.2 x 0.70 m): 10 individual hatch covers, latch bars, and dark open bay 6."""
    r.fill(st["roof"])
    r.mottle(1.2, 0.4, 0.09)
    for k in range(10):
        x0 = 0.12 + k * 1.30
        if k == 6:
            r.fill("#141415", r.box(x0 + 0.04, 0.08, x0 + 1.16, r.mh - 0.08))
            r.fill(st["streak"], r.box(x0 - 0.06, 0.02, x0 + 1.24, 0.09), 0.75)
        else:
            r.raised(x0, 0.04, x0 + 1.20, r.mh - 0.04, 0.03)
            r.fill(st["metal"], r.box(x0 + 0.55, 0.02, x0 + 0.65, r.mh - 0.02))
    r.fill(RUST, ramp(r.noise(0.5, 0.25), 0.62, 0.84), 0.42)


def paint_walk(r, st):
    """Perforated steel running-board grating (7.0 x 0.55 m)."""
    r.fill(st["walk"])
    r.mottle(0.8, 0.3, 0.08, warm=False)
    r.shade(((r.X / 0.12) % 1 < 0.38) * ((r.Y / 0.09) % 1 < 0.45), NIGHT, 0.55)
    for ux in np.arange(0.55, r.mw, 0.75):
        r.shade(r.box(ux, 0, ux + 0.03, r.mh), NIGHT, 0.65)
    r.fill(RUST, ramp(r.noise(0.5, 0.25), 0.62, 0.82), 0.35)


def paint_bay(r, st):
    """Sloped hopper bay sheet (3.0 x 1.2 m): welded plates, outlet collar grime, rust."""
    r.fill(st["bay"])
    r.mottle(1.0, 0.6, 0.10)
    r.shade(1 - ramp(r.Y, 0.0, 0.45), SOOT, 0.45)
    r.fill(RUST, ramp(r.noise(0.45, 0.30), 0.55, 0.80), 0.55)
    r.raised(0.03, 0.03, r.mw - 0.03, r.mh - 0.03, 0.03, a=0.35)


def paint_wheel(r, st):
    cx, cy = r.mw / 2, r.mh / 2
    r.fill("#222120")
    r.fill("#6f7375", r.oval(cx, cy, 0.45, 0.45))
    r.fill("#2d2a27", r.oval(cx, cy, 0.37, 0.37))
    r.fill(RUST, r.oval(cx, cy, 0.35, 0.35) * (0.45 + 0.55 * r.noise(0.25, 0.25)), 0.45)
    r.fill(st["metal"], r.oval(cx, cy, 0.14, 0.14))
    r.fill("#181818", r.oval(cx, cy, 0.06, 0.06))


def paint_bogie(r, st):
    r.fill(st["under"])
    r.mottle(0.5, 0.25, 0.12)
    r.fill("#363533", r.box(0.05, r.mh - 0.09, r.mw - 0.05, r.mh - 0.01))
    sx0, sx1 = r.mw / 2 - 0.26, r.mw / 2 + 0.26
    r.fill("#111112", r.box(sx0, 0.06, sx1, r.mh - 0.10))
    for i in range(3):
        cx = sx0 + 0.09 + i * 0.17
        r.fill("#4b4c4e", r.box(cx - 0.05, 0.08, cx + 0.05, r.mh - 0.12))
    for jx in (r.mw / 2 - AX, r.mw / 2 + AX):
        r.fill(st["metal"], r.box(jx - 0.16, 0.03, jx + 0.16, 0.27))
        r.raised(jx - 0.16, 0.03, jx + 0.16, 0.27, 0.025)
    r.fill(RUST, ramp(r.noise(0.35, 0.2), 0.52, 0.78), 0.42)


def paint_sheet(st, png):
    s = Sheet(1024, 512, ss=4, seed=st["seed"], base=st["under"])
    p = {}
    side_h = TOP - LOW  # 2.60 m
    p["side_l"] = s.place(448, 84, 2 * END, side_h, name="left side")
    paint_side(p["side_l"], st, is_left=True)
    p["side_r"] = s.place(448, 84, 2 * END, side_h, name="right side")
    paint_side(p["side_r"], st, is_left=False)

    p["end_b"] = s.place(104, 48, 2 * HW, TOP - ENDLOW, name="brake end")
    paint_end(p["end_b"], st, is_b_end=True)
    p["end_a"] = s.place(104, 48, 2 * HW, TOP - ENDLOW, name="plain end")
    paint_end(p["end_a"], st, is_b_end=False)

    p["roof"] = s.place(448, 104, 2 * END, 2 * HW + 0.04, name="roof crown")
    paint_roof(p["roof"], st)
    p["hatch"] = s.place(396, 22, 13.2, 0.70, name="trough hatch")
    paint_hatch_top(p["hatch"], st)
    p["walk"] = s.place(224, 18, 7.0, 0.55, name="roof walk grating")
    paint_walk(p["walk"], st)
    p["bay"] = s.place(96, 38, 3.0, 1.2, name="hopper bay slope")
    paint_bay(p["bay"], st)

    p["bogie"] = s.place(88, 18, 2.50, 0.42, name="truck sideframe")
    paint_bogie(p["bogie"], st)
    p["wheel"] = s.place(44, 44, 2 * WR, 2 * WR, name="wheel face")
    paint_wheel(p["wheel"], st)
    r = p["tread"] = s.place(72, 12, 2.89, 0.14, name="wheel tread")
    r.fill("#74787a")
    r.mottle(0.4, 0.08, 0.10, warm=False)

    for n, col in (("under", st["under"]), ("metal", st["metal"]), ("rail", st["rail"]),
                   ("body", st["body"]), ("streak", st["streak"]), ("dark", "#161617"), ("roof_s", st["roof"])):
        r = p[n] = s.place(16, 16, 0.5, 0.5, name="plain " + n)
        r.fill(col)
        r.mottle(0.2, 0.2, 0.06)

    s.save(png)
    return s, p


# ------------------------------------------------------------------ geometry
def add_hex_wheel(k, p, x, gz, gy, r, w):
    xo, xi = (x + w / 2, x - w / 2) if x > 0 else (x - w / 2, x + w / 2)
    angs = [math.tau * i / 6 for i in range(6)]
    ro = [(xo, gy + r * math.sin(a), gz + r * math.cos(a)) for a in angs]
    ri = [(xi, gy + r * math.sin(a), gz + r * math.cos(a)) for a in angs]
    uvs = [(0.5 + 0.49 * math.cos(a), 0.5 + 0.49 * math.sin(a)) for a in angs]
    rx, ry, rw, rh = p["wheel"].rect

    def w_uv(idxs):
        return [(rx + uvs[i][0] * rw, ry + (1 - uvs[i][1]) * rh) for i in idxs]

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
    b_uv, u_uv = p["bogie"].uv(), p["under"].uv()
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


def add_side_profile(k, r, sx):
    """3-quad hopper side with sloped ends over the trucks, UV-mapped accurately onto `r`."""
    # r is 14.0 m x 2.60 m (y=LOW..TOP). Left (+X): u = END - gz. Right (-X): u = gz + END.
    rx0, ry0, rw, rh = r.rect

    def uv_pt(gz, gy):
        u = (END - gz) if sx > 0 else (gz + END)
        v = gy - LOW
        px = min(max(rx0 + u / r.mw * rw, rx0 + 0.5), rx0 + rw - 0.5)
        py = min(max(ry0 + rh - v / r.mh * rh, ry0 + 0.5), ry0 + rh - 0.5)
        return (px, py)

    x = sx * HW
    segs = [
        (END, ENDLOW, KNEE, LOW),
        (KNEE, LOW, -KNEE, LOW),
        (-KNEE, LOW, -END, ENDLOW),
    ]
    for za, ya, zb, yb in segs:
        if sx > 0:
            pts = [(x, ya, za), (x, yb, zb), (x, TOP, zb), (x, TOP, za)]
        else:
            pts = [(x, yb, zb), (x, ya, za), (x, TOP, za), (x, TOP, zb)]
        k.quad_uv(pts, [uv_pt(p[2], p[1]) for p in pts])


def build_near(s, p):
    k = Skin(s)
    ranges = {}

    q0 = len(k.quads)
    # 1. Sides, upper ends, and sloped end sheets
    add_side_profile(k, p["side_l"], 1)
    add_side_profile(k, p["side_r"], -1)
    k.south(-HW, HW, ENDLOW, TOP, END, p["end_b"].uv())
    k.north(-HW, HW, ENDLOW, TOP, -END, p["end_a"].uv())
    bay_uv = p["bay"].uv()
    k.quad([(-HW, LOW, KNEE), (HW, LOW, KNEE), (HW, ENDLOW, END), (-HW, ENDLOW, END)], bay_uv)
    k.quad([(HW, LOW, -KNEE), (-HW, LOW, -KNEE), (-HW, ENDLOW, -END), (HW, ENDLOW, -END)], bay_uv)

    # 2. Three tapered hopper bays underneath + half-open middle gate & grain dribble
    dk_uv, u_uv, m_uv, rl_uv = p["dark"].uv(), p["under"].uv(), p["metal"].uv(), p["rail"].uv()
    for idx, by in enumerate(BAYS):
        gz = -by
        t_hw, t_hd = HW - 0.05, 1.50
        b_hw, b_hd = 0.48, 0.38
        y_hi, y_lo = LOW, 0.54
        tl = [(-t_hw, y_hi, gz + t_hd), (t_hw, y_hi, gz + t_hd), (t_hw, y_hi, gz - t_hd), (-t_hw, y_hi, gz - t_hd)]
        bl = [(-b_hw, y_lo, gz + b_hd), (b_hw, y_lo, gz + b_hd), (b_hw, y_lo, gz - b_hd), (-b_hw, y_lo, gz - b_hd)]
        for i in range(4):
            j = (i + 1) % 4
            k.quad([bl[i], bl[j], tl[j], tl[i]], bay_uv)
        if idx != 1:
            k.down(-b_hw, b_hw, gz - b_hd, gz + b_hd, y_lo, dk_uv)
    # Half-open middle bay gate & pale spilled grain mound on the right (-X) side
    k.box(-0.70, 0.20, 0.43, 0.47, -0.35, 0.35, dk_uv, "WUD")
    k.box(-0.74, -0.50, 0.29, 0.36, -0.22, 0.22, p["streak"].uv(), "NWU")

    # Continuous centre sill running between end platforms
    k.box(-0.23, 0.23, 0.75, 1.15, -END - 0.42, END + 0.42, u_uv, "EWD")

    # 3. Roof crown, long trough hatch, propped lid at bay 6, and twin roof walks
    rf = p["roof"]
    rx0, ry0, rw, rh = rf.rect
    k.quad_uv([(HW, TOP, END), (HW, TOP, -END), (0.0, TOP + 0.20, -END), (0.0, TOP + 0.20, END)],
              [(rx0 + 0.5, ry0 + rh - 0.5), (rx0 + rw - 0.5, ry0 + rh - 0.5),
               (rx0 + rw - 0.5, ry0 + rh * 0.5), (rx0 + 0.5, ry0 + rh * 0.5)])
    k.quad_uv([(-HW, TOP, -END), (-HW, TOP, END), (0.0, TOP + 0.20, END), (0.0, TOP + 0.20, -END)],
              [(rx0 + rw - 0.5, ry0 + 0.5), (rx0 + 0.5, ry0 + 0.5),
               (rx0 + 0.5, ry0 + rh * 0.5), (rx0 + rw - 0.5, ry0 + rh * 0.5)])
    rs_uv = p["roof_s"].uv()
    k.quad([(-HW, TOP, END), (HW, TOP, END), (0.02, TOP + 0.20, END), (-0.02, TOP + 0.20, END)], rs_uv)
    k.quad([(HW, TOP, -END), (-HW, TOP, -END), (-0.02, TOP + 0.20, -END), (0.02, TOP + 0.20, -END)], rs_uv)

    ht = p["hatch"]
    hx0, hy0, hw, hh = ht.rect
    k.box(-0.34, 0.34, TOP + 0.19, TOP + 0.39, -6.60, 6.60, rs_uv, "EW")
    k.quad_uv([(-0.35, TOP + 0.39, 6.60), (0.35, TOP + 0.39, 6.60),
               (0.35, TOP + 0.39, -6.60), (-0.35, TOP + 0.39, -6.60)],
              [(hx0 + 0.5, hy0 + 0.5), (hx0 + 0.5, hy0 + hh - 0.5),
               (hx0 + hw - 0.5, hy0 + hh - 0.5), (hx0 + hw - 0.5, hy0 + 0.5)])
    # Propped hatch lid at k=6 (bl_y = +1.83 => game z = -1.83)
    lz0, lz1 = -1.83 - 0.55, -1.83 + 0.55
    lid = [(0.33, TOP + 0.39, lz1), (0.33, TOP + 0.39, lz0), (0.62, TOP + 0.94, lz0), (0.62, TOP + 0.94, lz1)]
    k.quad(lid, rs_uv)
    k.quad(lid[::-1], dk_uv)

    wk = p["walk"]
    wx0, wy0, ww, wh = wk.rect
    for sx in (-1, 1):
        xa, xb = sx * 0.85 - 0.275, sx * 0.85 + 0.275
        k.quad_uv([(xa, TOP + 0.26, 6.80), (xb, TOP + 0.26, 6.80),
                   (xb, TOP + 0.26, -6.80), (xa, TOP + 0.26, -6.80)],
                  [(wx0 + 0.5, wy0 + 0.5), (wx0 + 0.5, wy0 + wh - 0.5),
                   (wx0 + ww - 0.5, wy0 + wh - 0.5), (wx0 + ww - 0.5, wy0 + 0.5)])

    # 4. Walk-on end platforms, couplers, safety rails, corner sill steps, B-end brake & roof ladders
    w_plat = p["walk"].uv(0, 0, 3.2, 0.55)
    for ez in (-1, 1):
        z0, z1 = sorted((ez * (END - 0.32), ez * (END + 0.42)))
        k.box(-HW, HW, PLAT - 0.08, PLAT, z0, z1, w_plat, "U" + ("S" if ez > 0 else "N"))
        cz0, cz1 = sorted((ez * (END + 0.30), ez * (END + 0.81)))
        k.box(-0.17, 0.17, 0.75, 1.05, cz0, cz1, m_uv, ("S" if ez > 0 else "N") + "EWU")
        rz = ez * (END + 0.40)
        k.box(-HW + 0.10, HW - 0.10, PLAT + 0.97, PLAT + 1.02, rz - 0.025, rz + 0.025, rl_uv, "NS")
        for sx in (-1, 1):
            px = sx * (HW - 0.12)
            k.box(px - 0.025, px + 0.025, PLAT, PLAT + 1.02, rz - 0.025, rz + 0.025, rl_uv,
                  ("E" if sx > 0 else "W") + ("S" if ez > 0 else "N"))
            # Two corner sill steps (0.42 and 0.84)
            for idx_s, (sy, sout) in enumerate(((0.42, 0.32), (0.84, 0.18))):
                sx0, sx1 = sorted((sx * (HW - 0.05), sx * (HW + sout - 0.05)))
                sz0, sz1 = sorted((ez * (END - 0.15), ez * (END + 0.35)))
                sides_s = ("U" + ("E" if sx > 0 else "W")) if idx_s == 0 else "U"
                k.box(sx0, sx1, sy - 0.04, sy, sz0, sz1, rl_uv, sides_s)

    # B-end hand brake (x = -0.75, game z = +END + 0.05)
    bz = END + 0.05
    k.box(-0.78, -0.72, PLAT, PLAT + 1.92, bz - 0.02, bz + 0.04, m_uv, "SW")
    wz, wy = bz + 0.06, PLAT + 2.00
    k.quad([(-0.75, wy - 0.28, wz), (-0.47, wy, wz), (-0.75, wy + 0.28, wz), (-1.03, wy, wz)], dk_uv)
    k.quad([(-1.03, wy, wz - 0.02), (-0.75, wy + 0.28, wz - 0.02), (-0.47, wy, wz - 0.02), (-0.75, wy - 0.28, wz - 0.02)], dk_uv)

    # Opposite-corner side ladders reaching the roof walk
    for sx, gz in ((1, -(END - 0.35)), (-1, END - 0.35)):
        lx0, lx1 = sorted((sx * HW, sx * (HW + 0.09)))
        for dz in (-0.21, 0.21):
            k.box(lx0, lx1, 1.90, TOP + 0.58, gz + dz - 0.02, gz + dz + 0.02, rl_uv,
                  ("E" if sx > 0 else "W") + ("S" if dz > 0 else "N"))
    ranges["body"] = (q0, len(k.quads))

    # 5. Bogies & 4 wheelsets
    for tag, py in (("a", PIVOT), ("b", -PIVOT)):
        qb = len(k.quads)
        add_bogie(k, p, -py)
        ranges["bogie_" + tag] = (qb, len(k.quads))
        for idx, dy in enumerate((AX, -AX)):
            qa = len(k.quads)
            gz = -(py + dy)
            for sx in (-1, 1):
                add_hex_wheel(k, p, sx * 0.72, gz, WR, WR, 0.14)
            k.box(-0.65, 0.65, WR - 0.06, WR + 0.06, gz - 0.06, gz + 0.06, m_uv, "NS")
            ranges["axle_%s_%d" % (tag, idx + 1)] = (qa, len(k.quads))

    k.bake(strength=0.50, reach=2.6, ground=(0.76, 2.0), inset=0.22)
    return k, ranges


def build_far(s_far, p):
    """Far LOD: ~68 triangles, 1 surface, matching sloped hopper profile, 3 bays, hatch and trucks."""
    k = Skin(s_far)
    add_side_profile(k, p["side_l"], 1)
    add_side_profile(k, p["side_r"], -1)
    k.south(-HW, HW, ENDLOW, TOP, END, p["end_b"].uv())
    k.north(-HW, HW, ENDLOW, TOP, -END, p["end_a"].uv())
    bay_uv = p["bay"].uv()
    k.quad([(-HW, LOW, KNEE), (HW, LOW, KNEE), (HW, ENDLOW, END), (-HW, ENDLOW, END)], bay_uv)
    k.quad([(HW, LOW, -KNEE), (-HW, LOW, -KNEE), (-HW, ENDLOW, -END), (HW, ENDLOW, -END)], bay_uv)
    for by in BAYS:
        gz = -by
        k.quad([(-0.48, 0.54, gz + 0.38), (-0.48, 0.54, gz - 0.38), (-HW + 0.05, LOW, gz - 1.50), (-HW + 0.05, LOW, gz + 1.50)], bay_uv)
        k.quad([(0.48, 0.54, gz - 0.38), (0.48, 0.54, gz + 0.38), (HW - 0.05, LOW, gz + 1.50), (HW - 0.05, LOW, gz - 1.50)], bay_uv)

    rf = p["roof"]
    rx0, ry0, rw, rh = rf.rect
    k.quad_uv([(HW, TOP, END), (HW, TOP, -END), (0.0, TOP + 0.24, -END), (0.0, TOP + 0.24, END)],
              [(rx0 + 0.5, ry0 + rh - 0.5), (rx0 + rw - 0.5, ry0 + rh - 0.5),
               (rx0 + rw - 0.5, ry0 + rh * 0.5), (rx0 + 0.5, ry0 + rh * 0.5)])
    k.quad_uv([(-HW, TOP, -END), (-HW, TOP, END), (0.0, TOP + 0.24, END), (0.0, TOP + 0.24, -END)],
              [(rx0 + rw - 0.5, ry0 + 0.5), (rx0 + 0.5, ry0 + 0.5),
               (rx0 + 0.5, ry0 + rh * 0.5), (rx0 + rw - 0.5, ry0 + rh * 0.5)])
    k.box(-0.34, 0.34, TOP + 0.20, TOP + 0.39, -6.5, 6.5, p["roof_s"].uv(), "EWU")

    b_uv, u_uv, w_uv = p["bogie"].uv(), p["under"].uv(), p["wheel"].uv()
    # Continuous centre sill & end platforms so trucks never look detached at distance
    k.box(-0.26, 0.26, 0.72, 1.55, -END - 0.38, END + 0.38, u_uv, "EW")
    k.up(-HW, HW, END - 0.30, END + 0.40, PLAT, u_uv)
    k.up(-HW, HW, -END - 0.40, -END + 0.30, PLAT, u_uv)
    for gz in (-PIVOT, PIVOT):
        k.box(-1.02, 1.02, 0.34, 0.78, gz - 1.25, gz + 1.25, u_uv, "EW", uvs={"E": b_uv, "W": b_uv})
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
        name = "oxgate_hopper_painted" + tail
        png = os.path.join(HERE, "data", name + "_sheet.png")

        oc.reset()
        solid = borrow_train_solid("oxgate_hopper")
        s, p = paint_sheet(st, png)
        k, ranges = build_near(s, p)

        body = make_part(k, "body", png, *ranges["body"], origin=(0.0, 0.0, 0.0))
        for tag, py in (("a", PIVOT), ("b", -PIVOT)):
            bg = make_part(k, "bogie_" + tag, png, *ranges["bogie_" + tag], origin=(0.0, py, 0.8), parent=body)
            for idx, dy in enumerate((AX, -AX)):
                make_part(k, "axle_%s_%d" % (tag, idx + 1), png, *ranges["axle_%s_%d" % (tag, idx + 1)],
                          origin=(0.0, py + dy, WR), parent=bg)

        solid.parent = body[1]
        solid.location = (0.0, 0.0, 0.0)
        add_marker("coupler_a", (0.0, 7.7, 0.9), body)
        add_marker("coupler_b", (0.0, -7.7, 0.9), body)

        op.export_painted(
            name, ROOT,
            "Painted Oxgate three-bay covered hopper (%s livery). Same size, solid shape, walk-on end platforms, "
            "trucks (`bogie_a`, `bogie_b`), wheelsets (`axle_<a|b>_<1|2>`) and coupler markers as oxgate_hopper, "
            "on one 1024 x 512 image." % ("pearl grey" if not tail else "grain ochre"),
        )

        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        kf = build_far(s, p)
        kf.make(name + "_far", small)
        op.export_painted(
            name + "_far", ROOT,
            "Painted Oxgate covered hopper from far off: quarter-size image, one surface, no solid shape.",
        )
        oc.reset()


if __name__ == "__main__":
    main()
