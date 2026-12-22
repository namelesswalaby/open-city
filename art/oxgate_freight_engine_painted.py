"""The painted Oxgate freight engine: today's `oxgate_freight_engine` (18.0 m over the couplers, 3.2 m wide, 4.7 m to
the cab roof, six axles on two three-axle trucks, walk-on corner stairs and walkways, walk-in cab) drawn the painted way.

Deep Midwestern railroad pine green (`#2c4a3b`) with weathered cream-gold visibility stripes and nose chevrons, yellow
safety handrails and pilot hazard bars, radiator grilles, roof fans, access doors, oil/exhaust soot and a furnished
seafoam-green cab (`inside`). Every moving part keeps its exact name, joint and hierarchy (`body`, `solid-colonly`,
`inside`, `bogie_a`, `bogie_b`, `axle_a_1..3`, `axle_b_1..3`, plus `coupler_a`, `coupler_b`, `bell` and `seat` markers),
with no words or numbers (matching today's unlettered engine). Includes `<name>_far` in one surface.

Run with:  python3 art/build.py oxgate_freight_engine_painted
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

END = 8.60
DECK = 1.55
HW = 0.80
DW = 1.60
CAB0, CAB1 = -4.60, -1.80   # Blender Y; game Z is +1.80 .. +4.60 (front is +Z = +6.90)
SH0, LH1 = -6.90, 6.90
SHT, CT, LHT = 3.42, 4.52, 4.12
DH = DECK + 2.05            # 3.60
WELL = 7.70
PIVOT = 4.60
AXLES = 1.75
WR = 0.52
DOOR_X, DOOR_W = 1.16, 0.84

ST = dict(
    seed=6311,
    paint="#2d4b3c",
    stripe="#dac88c",
    roof="#272e2b",
    frame="#382b25",
    deck="#484541",
    under="#242322",
    metal="#5a5d5f",
    rail="#e2b62d",
    cab_in="#869689",
    seat="#3a3c3f",
)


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
def paint_long_hood(r, is_left):
    """Long hood side: 8.70 m wide by 2.57 m high (DECK 1.55 to LHT 4.12).
    Left (+X, east): u=0 is cab end (z=+1.8), u=8.7 is rear end (z=-6.9).
    Right (-X, west): u=0 is rear end (z=-6.9), u=8.7 is cab end (z=+1.8)."""
    r.fill(ST["paint"])
    r.mottle(2.2, 1.1, 0.09)
    r.fill(ST["roof"], r.box(0, r.mh - 0.14, r.mw, r.mh))
    # Cream-gold belt stripe + thin upper rule
    r.fill(ST["stripe"], r.box(0, 0.44, r.mw, 0.66), 0.92)
    r.fill(ST["stripe"], r.box(0, 0.70, r.mw, 0.735), 0.78)

    def u_from_bl_y(by):
        # bl_y in [-1.8 .. 6.9]
        return (by - CAB1) if is_left else (LH1 - by)

    # Engine room tall access doors, hinges & latches
    for k, by in enumerate((-0.8, 0.4, 1.6, 2.8, 4.0)):
        ux = u_from_bl_y(by)
        a, b = sorted((ux - 0.54, ux + 0.54))
        r.raised(a, 0.12, b, r.mh - 0.28, 0.025, sunk=True, a=0.38)
        r.shade(r.box((a + b) / 2 - 0.012, 0.12, (a + b) / 2 + 0.012, r.mh - 0.28), NIGHT, 0.55)
        for ly in (0.85, 1.65):
            r.fill(ST["metal"], r.box((a + b) / 2 + 0.04, ly, (a + b) / 2 + 0.11, ly + 0.12))

    # Rear radiator grilles (bl_y = 4.4 .. 6.8)
    g0, g1 = sorted((u_from_bl_y(4.4), u_from_bl_y(6.8)))
    r.fill("#141617", r.box(g0, 0.88, g1, 2.18))
    for sy in np.arange(0.93, 2.15, 0.08):
        r.fill("#3d4244", r.box(g0 + 0.04, sy, g1 - 0.04, sy + 0.035), 0.7)
    for k in range(8):
        gx = g0 + 0.12 + k * (g1 - g0 - 0.24) / 7
        r.fill(ST["metal"], r.box(gx - 0.022, 0.88, gx + 0.022, 2.18))
    r.raised(g0, 0.88, g1, 2.18, 0.03, sunk=True)

    # Asymmetric intake louver & dynamic brake blister grille
    lv_y = -1.1 if is_left else 2.4
    l0, l1 = sorted((u_from_bl_y(lv_y - 0.45), u_from_bl_y(lv_y + 0.45)))
    r.fill("#17191a", r.box(l0, 1.68, l1, 2.04))
    for sy in np.arange(1.72, 2.02, 0.065):
        r.fill("#4d5652", r.box(l0 + 0.03, sy, l1 - 0.03, sy + 0.028))

    db0, db1 = sorted((u_from_bl_y(0.3), u_from_bl_y(2.9)))
    r.fill("#181a1b", r.box(db0, 2.16, db1, 2.42))
    r.raised(db0, 2.16, db1, 2.42, 0.025)

    # Exhaust soot near stack (bl_y = -0.6) & lower oil grime
    sx = u_from_bl_y(-0.6)
    r.shade(r.oval(sx, r.mh - 0.05, 1.4, 0.75, 0.6), NIGHT, 0.55)
    r.shade(1 - ramp(r.Y, 0.0, 0.55), SOOT, 0.36)
    r.fill(RUST, (1 - ramp(r.Y, 0.0, 0.45)) * ramp(r.noise(0.5, 0.3), 0.58, 0.80), 0.45)
    r.mottle(0.11, 0.11, 0.025, warm=False)


def paint_long_top(r):
    """Long hood roof (8.70 x 1.60 m): dynamic brake hatch, exhaust stack collar, twin radiator cooling fans."""
    r.fill(ST["roof"])
    r.mottle(1.5, 0.7, 0.10)
    # u=0 at cab (z=+1.8), u=8.7 at rear (z=-6.9)
    # Exhaust stack collar at bl_y = -0.6 => u = 1.2
    r.shade(r.oval(1.2, r.mh / 2, 1.1, 0.65, 0.6), NIGHT, 0.65)
    r.fill(ST["metal"], r.box(0.85, r.mh / 2 - 0.32, 1.55, r.mh / 2 + 0.32))
    r.fill("#111213", r.oval(1.2, r.mh / 2 + 0.15, 0.22, 0.20))
    # Dynamic brake hatch (bl_y = 0.3 .. 2.9 => u = 2.1 .. 4.7)
    r.fill(ST["paint"], r.box(2.1, 0.18, 4.7, r.mh - 0.18))
    r.fill("#191b1c", r.box(2.3, 0.30, 4.5, r.mh - 0.30))
    r.raised(2.1, 0.18, 4.7, r.mh - 0.18, 0.04)
    # Twin cooling fans (bl_y = 4.85 => u = 6.65; bl_y = 6.15 => u = 7.95)
    for fx, guard in ((6.65, False), (7.95, True)):
        r.fill(ST["metal"] if guard else "#2a2d2e", r.oval(fx, r.mh / 2, 0.60, 0.60))
        r.fill("#121314", r.oval(fx, r.mh / 2, 0.50, 0.50))
        for b in range(4):
            ang = b * math.pi / 4
            r.fill("#484c4e", r.line(fx - 0.44 * math.cos(ang), r.mh / 2 - 0.44 * math.sin(ang),
                                     fx + 0.44 * math.cos(ang), r.mh / 2 + 0.44 * math.sin(ang), 0.09))
        r.fill(ST["metal"], r.oval(fx, r.mh / 2, 0.14, 0.14))


def paint_short_hood(r, is_front):
    """Short hood nose (1.60 x 1.87 m) or side (2.30 x 1.87 m)."""
    r.fill(ST["paint"])
    r.mottle(1.0, 0.9, 0.08)
    r.fill(ST["stripe"], r.box(0, 0.44, r.mw, 0.66), 0.94)
    r.fill(ST["stripe"], r.box(0, 0.70, r.mw, 0.735), 0.78)
    if is_front:
        # Chevron hazard stripes on nose, blank dark numberboard, twin sealed-beam headlights
        for dy in (-0.18, 0.02):
            r.fill(ST["stripe"], r.line(0.12, 0.24 + dy, r.mw / 2, 0.52 + dy, 0.11), 0.88)
            r.fill(ST["stripe"], r.line(r.mw / 2, 0.52 + dy, r.mw - 0.12, 0.24 + dy, 0.11), 0.88)
        r.fill("#151718", r.box(0.32, r.mh - 0.42, r.mw - 0.32, r.mh - 0.14))
        r.raised(0.32, r.mh - 0.42, r.mw - 0.32, r.mh - 0.14, 0.025, sunk=True)
        r.fill("#181a1c", r.box(0.42, r.mh - 0.84, r.mw - 0.42, r.mh - 0.48))
        for lx in (r.mw / 2 - 0.20, r.mw / 2 + 0.20):
            r.fill(ST["metal"], r.oval(lx, r.mh - 0.66, 0.13, 0.13))
            r.fill("#fff4cc", r.oval(lx, r.mh - 0.66, 0.10, 0.10))
            op.glows(r, lx - 0.09, r.mh - 0.75, lx + 0.09, r.mh - 0.57)
    else:
        for ux in (0.70, 1.50):
            r.raised(ux - 0.34, 0.14, ux + 0.34, r.mh - 0.24, 0.022, sunk=True, a=0.38)
    r.shade(1 - ramp(r.Y, 0.0, 0.40), SOOT, 0.32)


def paint_rear_end(r):
    """Long hood rear end (1.60 x 2.57 m): stripe, blank numberboard, headlight & red marker lamps."""
    r.fill(ST["paint"])
    r.mottle(1.0, 1.0, 0.08)
    r.fill(ST["stripe"], r.box(0, 0.44, r.mw, 0.66), 0.94)
    r.fill("#151718", r.box(0.35, r.mh - 0.48, r.mw - 0.35, r.mh - 0.18))
    r.fill(ST["metal"], r.oval(r.mw / 2, r.mh - 0.76, 0.14, 0.14))
    r.fill("#fff4cc", r.oval(r.mw / 2, r.mh - 0.76, 0.10, 0.10))
    op.glows(r, r.mw / 2 - 0.09, r.mh - 0.85, r.mw / 2 + 0.09, r.mh - 0.67)
    for tx in (r.mw / 2 - 0.48, r.mw / 2 + 0.48):
        r.fill("#8a1e18", r.oval(tx, r.mh - 0.76, 0.08, 0.08))
    r.shade(1 - ramp(r.Y, 0.0, 0.45), SOOT, 0.38)


def paint_cab_side(r):
    """Cab side wall (2.80 x 2.97 m): belt stripe, blank unit rectangle, twin sliding cab windows."""
    r.fill(ST["paint"])
    r.mottle(1.2, 1.2, 0.08)
    r.fill(ST["stripe"], r.box(0, 0.44, r.mw, 0.66), 0.94)
    r.fill(ST["stripe"], r.box(0, 0.70, r.mw, 0.735), 0.78)
    r.fill("#3d4640", r.box(0.95, 0.86, 1.85, 1.24))
    r.raised(0.95, 0.86, 1.85, 1.24, 0.025)
    for wx in (0.40, 1.50):
        r.fill("#181b1d", r.box(wx - 0.04, 1.42, wx + 0.94, 2.48))
        op.pane(r, wx, 1.46, wx + 0.90, 2.44, seed_x=wx * 2.1, warm=0.35)
        r.fill(ST["metal"], r.box(wx + 0.43, 1.46, wx + 0.48, 2.44))
        r.raised(wx - 0.04, 1.42, wx + 0.94, 2.48, 0.03)
    r.shade(1 - ramp(r.Y, 0.0, 0.40), SOOT, 0.30)


def paint_cab_front(r):
    """Cab front wall (3.20 x 2.97 m): twin windshields, brow headlight, and left cab doorway."""
    r.fill(ST["paint"])
    r.mottle(1.2, 1.2, 0.08)
    # Seen from +Z (south): x=-1.6 is u=0, x=+1.6 is u=3.20.
    # Windshields at x=-0.95 (w=0.90 => u=0.20..1.10) and x=+0.20 (w=0.75 => u=1.425..2.175)
    for u0, u1 in ((0.20, 1.10), (1.42, 2.18)):
        r.fill("#16191b", r.box(u0 - 0.04, 1.62, u1 + 0.04, 2.48))
        op.pane(r, u0, 1.66, u1, 2.44, seed_x=u0 * 1.9, warm=0.35)
        # Windshield wiper blade
        um = (u0 + u1) / 2
        r.fill("#1a1c1d", r.line(um, 2.42, um - 0.14, 1.82, 0.025))
    # Brow lamp at x=0 => u=1.60, y=2.60..2.84
    r.fill("#181a1b", r.box(1.40, 2.58, 1.80, 2.88))
    r.fill("#fff4cc", r.oval(1.60, 2.73, 0.11, 0.09))
    op.glows(r, 1.50, 2.65, 1.70, 2.81)
    # Doorway backup at x=+1.16 (w=0.84 => u=2.34..3.18) for far model + stripe over door
    r.fill("#222a25", r.box(2.34, 0.0, 3.18, 2.05))
    r.fill(ST["stripe"], r.box(2.28, 2.06, 3.20, 2.18))


def paint_cab_back(r):
    """Cab rear wall (3.20 x 2.97 m): seen from -Z (north), centre window & two doorway backups."""
    r.fill(ST["paint"])
    r.mottle(1.2, 1.2, 0.08)
    r.fill("#16191b", r.box(1.18, 1.52, 2.02, 2.48))
    op.pane(r, 1.22, 1.56, 1.98, 2.44, warm=0.35)
    for u0, u1 in ((0.02, 0.86), (2.34, 3.18)):
        r.fill("#222a25", r.box(u0, 0.0, u1, 2.05))


def paint_pilot(r):
    """Center pilot end beam + snowplow (1.64 x 1.31 m): yellow hazard stripes, coupler pocket, ditch lamps."""
    r.fill(ST["frame"])
    r.mottle(0.8, 0.6, 0.10)
    for i in range(-3, 6):
        x0 = i * 0.34
        r.fill(ST["rail"], r.line(x0, 0.08, x0 + 0.38, 0.96, 0.11), 0.88)
    r.fill(ST["under"], r.box(0.24, 0.0, r.mw - 0.24, 0.66))
    for lx in (0.34, r.mw - 0.34):
        r.fill("#181a1b", r.box(lx - 0.10, 0.46, lx + 0.10, 0.66))
        r.fill("#fff4cc", r.oval(lx, 0.56, 0.075, 0.065))
        op.glows(r, lx - 0.065, 0.49, lx + 0.065, 0.63)
    r.fill(RUST, ramp(r.noise(0.4, 0.3), 0.58, 0.82), 0.45)


def paint_bogie3(r):
    """Three-axle HT-C truck sideframe (4.80 x 0.44 m): 3 journal boxes, 2 spring pockets, brake cylinders."""
    r.fill(ST["under"])
    r.mottle(0.6, 0.25, 0.12)
    r.fill("#383735", r.box(0.06, r.mh - 0.09, r.mw - 0.06, r.mh - 0.01))
    mid = r.mw / 2
    for sp in (mid - AXLES / 2, mid + AXLES / 2):
        r.fill("#101112", r.box(sp - 0.26, 0.07, sp + 0.26, r.mh - 0.10))
        for i in range(3):
            cx = sp - 0.16 + i * 0.16
            r.fill("#4c4e50", r.box(cx - 0.045, 0.09, cx + 0.045, r.mh - 0.12))
    for jx in (mid - AXLES, mid, mid + AXLES):
        r.fill(ST["metal"], r.box(jx - 0.19, 0.04, jx + 0.19, 0.30))
        r.raised(jx - 0.19, 0.04, jx + 0.19, 0.30, 0.025)
    r.fill(RUST, ramp(r.noise(0.4, 0.2), 0.55, 0.80), 0.40)


def paint_tank(r):
    """Under-slung diesel fuel tank side (3.90 x 0.84 m): sight glass, fuel filler neck, air reservoir above."""
    r.fill(ST["under"])
    r.mottle(0.8, 0.4, 0.12)
    r.raised(0.04, 0.04, r.mw - 0.04, 0.62, 0.03)
    # Air reservoir tank slung along top edge
    r.fill(ST["metal"], r.box(0.55, 0.64, 3.35, 0.82))
    r.shade(r.box(0.55, 0.60, 3.35, 0.64), NIGHT, 0.6)
    # Sight gauge & red fuel cap
    r.fill(ST["metal"], r.box(1.15, 0.22, 1.55, 0.52))
    r.fill("#111213", r.box(1.22, 0.25, 1.30, 0.49))
    r.fill("#9c2b23", r.oval(1.44, 0.40, 0.055, 0.055))
    r.shade(r.oval(1.44, 0.18, 0.22, 0.16, 0.6), NIGHT, 0.65)


def paint_cab_in(r):
    """Seafoam-green locomotive cab interior wall with bright window panes & gauges."""
    r.fill(ST["cab_in"])
    r.mottle(1.0, 1.0, 0.06)
    r.fill("#5f6e62", r.box(0, 0, r.mw, 0.85))
    r.fill("#cfdcd8", r.box(0.35, 1.45, 1.20, 2.40))
    r.fill("#cfdcd8", r.box(1.55, 1.45, 2.40, 2.40))
    r.shade(1 - ramp(r.Y, 0.0, 0.35), SOOT, 0.35)


def paint_stand(r):
    """Engineer's control stand: air gauges, throttle/dynamic-brake/reverser levers."""
    r.fill("#222526")
    r.raised(0.03, 0.03, r.mw - 0.03, r.mh - 0.03, 0.03)
    for gx in (0.18, 0.38, 0.58):
        r.fill("#ece6d4", r.oval(gx, r.mh - 0.22, 0.075, 0.075))
        r.fill("#1a1a1a", r.line(gx, r.mh - 0.22, gx + 0.04, r.mh - 0.18, 0.015))
    for ly, col in ((0.62, "#c9a43c"), (0.48, "#9ca1a3"), (0.34, "#8c2f26")):
        r.fill("#111213", r.box(0.12, ly - 0.03, 0.66, ly + 0.03))
        r.fill(col, r.box(0.34, ly - 0.05, 0.52, ly + 0.05))


def paint_wheel(r):
    cx, cy = r.mw / 2, r.mh / 2
    r.fill("#222120")
    r.fill("#74787a", r.oval(cx, cy, 0.50, 0.50))
    r.fill("#2b2926", r.oval(cx, cy, 0.42, 0.42))
    r.fill(RUST, r.oval(cx, cy, 0.39, 0.39) * (0.45 + 0.55 * r.noise(0.25, 0.25)), 0.42)
    r.fill(ST["metal"], r.oval(cx, cy, 0.16, 0.16))
    r.fill("#161616", r.oval(cx, cy, 0.07, 0.07))


def paint_steps(r):
    """5-tread stepwell ramp with yellow safety nosing bars."""
    r.fill(ST["deck"])
    for k in range(5):
        y0 = k * (r.mh / 5)
        r.shade(r.box(0, y0, r.mw, y0 + 0.10), NIGHT, 0.55)
        r.fill(ST["rail"], r.box(0.03, y0 + r.mh / 5 - 0.045, r.mw - 0.03, y0 + r.mh / 5 - 0.005))


def paint_sheet(png):
    s = Sheet(1024, 512, ss=4, seed=ST["seed"], base=ST["under"])
    p = {}
    lh_len, lh_h = LH1 - CAB1, LHT - DECK   # 8.70 x 2.57
    p["lh_l"] = s.place(278, 82, lh_len, lh_h, name="long hood left")
    paint_long_hood(p["lh_l"], is_left=True)
    p["lh_r"] = s.place(278, 82, lh_len, lh_h, name="long hood right")
    paint_long_hood(p["lh_r"], is_left=False)
    p["lh_top"] = s.place(278, 52, lh_len, 2 * HW, name="long hood roof")
    paint_long_top(p["lh_top"])
    p["lh_end"] = s.place(52, 82, 2 * HW, lh_h, name="long hood rear")
    paint_rear_end(p["lh_end"])

    sh_len, sh_h = CAB0 - SH0, SHT - DECK   # 2.30 x 1.87
    p["sh_nose"] = s.place(52, 60, 2 * HW, sh_h, name="short hood nose")
    paint_short_hood(p["sh_nose"], is_front=True)
    p["sh_side"] = s.place(74, 60, sh_len, sh_h, name="short hood side")
    paint_short_hood(p["sh_side"], is_front=False)

    cab_len, cab_h = CAB1 - CAB0, CT - DECK  # 2.80 x 2.97
    p["cab_side"] = s.place(90, 96, cab_len, cab_h, name="cab side")
    paint_cab_side(p["cab_side"])
    p["cab_front"] = s.place(102, 96, 2 * DW, cab_h, name="cab front")
    paint_cab_front(p["cab_front"])
    p["cab_back"] = s.place(102, 96, 2 * DW, cab_h, name="cab rear")
    paint_cab_back(p["cab_back"])

    p["pilot"] = s.place(56, 44, 2 * HW + 0.04, 1.31, name="pilot and plow")
    paint_pilot(p["pilot"])
    p["bogie"] = s.place(154, 16, 4.80, 0.44, name="three axle truck")
    paint_bogie3(p["bogie"])
    p["tank"] = s.place(124, 28, 3.90, 0.84, name="fuel tank")
    paint_tank(p["tank"])
    p["wheel"] = s.place(48, 48, 2 * WR, 2 * WR, name="wheel face")
    paint_wheel(p["wheel"])
    r = p["tread"] = s.place(80, 12, 3.26, 0.14, name="wheel tread")
    r.fill("#74787a")
    r.mottle(0.4, 0.08, 0.10, warm=False)

    p["steps"] = s.place(28, 52, 0.76, 1.56, name="corner stepwell")
    paint_steps(p["steps"])
    p["cab_in"] = s.place(88, 92, 2.80, 2.95, name="cab interior wall")
    paint_cab_in(p["cab_in"])
    p["stand"] = s.place(28, 36, 0.80, 1.10, name="control stand")
    paint_stand(p["stand"])

    r = p["deck"] = s.place(96, 32, 6.0, 2.0, name="walkway deck")
    r.fill(ST["deck"])
    r.mottle(0.8, 0.5, 0.10, warm=False)
    r.shade(((r.X / 0.10) % 1 < 0.35) * ((r.Y / 0.10) % 1 < 0.35), NIGHT, 0.25)

    for n, col in (("paint", ST["paint"]), ("roof", ST["roof"]), ("frame", ST["frame"]),
                   ("under", ST["under"]), ("metal", ST["metal"]), ("rail", ST["rail"]),
                   ("seat", ST["seat"]), ("dark", "#141516"), ("cab_f", "#535e55")):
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

    tuv = p["tread"].uv(0, 0, 0.54, 0.14)
    for i in range(6):
        j = (i + 1) % 6
        if x > 0:
            k.quad([ro[j], ro[i], ri[i], ri[j]], tuv)
        else:
            k.quad([ro[i], ro[j], ri[j], ri[i]], tuv)


def add_bogie3(k, p, gz):
    """Three-axle HT-C truck at game z = gz: 2 outer sideframes = 2 quads = 4 tris per truck."""
    b_uv = p["bogie"].uv()
    k.east(gz - 2.40, gz + 2.40, 0.42, 0.88, 1.12, b_uv)
    k.west(gz - 2.40, gz + 2.40, 0.42, 0.88, -1.12, b_uv)


def build_near(s, p):
    k = Skin(s)
    ranges = {}

    # ---------------- 1. body (exterior: hoods, cab, frame, stepwells, rails) ----------------
    q0 = len(k.quads)
    f_uv, d_uv, m_uv, rl_uv = p["frame"].uv(), p["deck"].uv(), p["metal"].uv(), p["rail"].uv()
    rf_uv, pt_uv, dk_uv, u_uv = p["roof"].uv(), p["paint"].uv(), p["dark"].uv(), p["under"].uv()

    # Game Z landmarks: front end +8.6, SH front +6.9, cab +4.6 .. +1.8, LH rear -6.9, rear end -8.6
    z_sh, z_c0, z_c1, z_lh = -SH0, -CAB0, -CAB1, -LH1   # +6.9, +4.6, +1.8, -6.9

    # Deck walkways (cut around 4 corner stepwells), side sills & deep underframe girder
    k.up(-HW, HW, -END, END, DECK, d_uv)
    k.up(-DW, -HW, -WELL, WELL, DECK, d_uv)
    k.up(HW, DW, -WELL, WELL, DECK, d_uv)
    k.east(-WELL, WELL, 1.24, DECK, DW, f_uv)
    k.west(-WELL, WELL, 1.24, DECK, -DW, f_uv)
    k.box(-1.02, 1.02, 0.86, 1.26, -END + 0.25, END - 0.25, u_uv, "EW")

    # Center sloped pilots/snowplows (between corner stepwells) & couplers at both ends
    pl_uv = p["pilot"].uv()
    pw = HW + 0.02
    k.quad([(-pw, 0.24, END + 0.14), (pw, 0.24, END + 0.14), (pw, DECK, END), (-pw, DECK, END)], pl_uv)
    k.quad([(pw, 0.24, -END - 0.14), (-pw, 0.24, -END - 0.14), (-pw, DECK, -END), (pw, DECK, -END)], pl_uv)
    k.box(-0.18, 0.18, 0.80, 1.10, END, END + 0.51, m_uv, "SU")
    k.box(-0.18, 0.18, 0.80, 1.10, -END - 0.51, -END, m_uv, "NU")

    # Under-slung fuel tank (x=-1.30..1.30, z=-1.95..1.95, y=0.42..1.25)
    tk_uv = p["tank"].uv()
    k.box(-1.30, 1.30, 0.42, 1.25, -1.95, 1.95, u_uv, "EW", uvs={"E": tk_uv, "W": flip(tk_uv)})

    # Four corner stepwells (sloped 5-tread ramp + inner cheek wall; solid-colonly carries exact 5-step blocks)
    st_uv = p["steps"].uv()
    for ez in (1, -1):
        za, zb = ez * WELL, ez * END
        for sx in (-1, 1):
            xa, xb = sorted((sx * HW, sx * DW))
            pts = [(xa, DECK, za), (xb, DECK, za), (xb, 0.26, zb), (xa, 0.26, zb)]
            k.quad(pts if ez < 0 else [pts[1], pts[0], pts[3], pts[2]], st_uv)
            z_lo, z_hi = sorted((za, zb))
            (k.east if sx > 0 else k.west)(z_lo, z_hi, 0.26, DECK, sx * HW, f_uv)

    # Short hood (z: +4.6 .. +6.9, x: -0.8 .. +0.8, y: 1.55 .. 3.42) + 4-sided brass bell
    k.south(-HW, HW, DECK, SHT, z_sh, p["sh_nose"].uv())
    k.east(z_c0, z_sh, DECK, SHT, HW, p["sh_side"].uv())
    k.west(z_c0, z_sh, DECK, SHT, -HW, flip(p["sh_side"].uv()))
    k.up(-HW, HW, z_c0, z_sh, SHT, pt_uv)
    k.box(0.32, 0.52, SHT, SHT + 0.48, 6.20, 6.40, rl_uv, "NSEW")

    # Cab exterior (z: +1.8 .. +4.6, x: -1.6 .. +1.6, y: 1.55 .. 4.52)
    cf, cb, cs = p["cab_front"], p["cab_back"], p["cab_side"]
    cab_h = CT - DECK
    dx0 = DOOR_X - DOOR_W / 2   # 0.74 (door opens 0.74 .. 1.58)
    # Front cab wall (S at z=+4.6): full lintel above DH + wall right of left door
    k.south(-DW, DW, DH, CT, z_c0, cf.uv(0.0, DH - DECK, 2 * DW, cab_h))
    k.south(-DW, dx0, DECK, DH, z_c0, cf.uv(0.0, 0.0, DW + dx0, DH - DECK))
    # Back cab wall (N at z=+1.8): full lintel above DH + center wall between twin doors
    k.north(-DW, DW, DH, CT, z_c1, cb.uv(0.0, DH - DECK, 2 * DW, cab_h))
    k.north(-dx0, dx0, DECK, DH, z_c1, cb.uv(DW - dx0, 0.0, DW + dx0, DH - DECK))
    # Cab side walls & pitched roof with sealed gables
    k.east(z_c1, z_c0, DECK, CT, DW, cs.uv())
    k.west(z_c1, z_c0, DECK, CT, -DW, flip(cs.uv()))
    k.quad([(DW + 0.06, CT, z_c0 + 0.06), (DW + 0.06, CT, z_c1 - 0.06),
            (0.0, CT + 0.18, z_c1 - 0.06), (0.0, CT + 0.18, z_c0 + 0.06)], rf_uv)
    k.quad([(-DW - 0.06, CT, z_c1 - 0.06), (-DW - 0.06, CT, z_c0 + 0.06),
            (0.0, CT + 0.18, z_c0 + 0.06), (0.0, CT + 0.18, z_c1 - 0.06)], rf_uv)
    k.quad([(-DW - 0.04, CT, z_c0), (DW + 0.04, CT, z_c0), (0.02, CT + 0.18, z_c0), (-0.02, CT + 0.18, z_c0)], rf_uv)
    k.quad([(DW + 0.04, CT, z_c1), (-DW - 0.04, CT, z_c1), (-0.02, CT + 0.18, z_c1), (0.02, CT + 0.18, z_c1)], rf_uv)

    # Long hood (z: -6.9 .. +1.8, x: -0.8 .. +0.8, y: 1.55 .. 4.12) + 4-sided exhaust stack
    k.east(z_lh, z_c1, DECK, LHT, HW, p["lh_l"].uv())
    k.west(z_lh, z_c1, DECK, LHT, -HW, p["lh_r"].uv())
    k.north(-HW, HW, DECK, LHT, z_lh, p["lh_end"].uv())
    lt = p["lh_top"]
    lx0, ly0, lw, lh = lt.rect
    k.quad_uv([(-HW, LHT, z_c1), (HW, LHT, z_c1), (HW, LHT, z_lh), (-HW, LHT, z_lh)],
              [(lx0 + 0.5, ly0 + 0.5), (lx0 + 0.5, ly0 + lh - 0.5),
               (lx0 + lw - 0.5, ly0 + lh - 0.5), (lx0 + lw - 0.5, ly0 + 0.5)])
    k.box(0.02, 0.28, LHT, LHT + 0.36, 0.42, 0.78, dk_uv, "NSEW")

    # Double-sided yellow walkway & corner-stepwell safety handrails
    for sx in (-1, 1):
        rx = sx * (DW - 0.04)
        for za, zb in ((-WELL, z_c1), (z_c0, WELL)):
            k.east(za, zb, DECK + 0.96, DECK + 1.03, rx, rl_uv)
            k.west(za, zb, DECK + 0.96, DECK + 1.03, rx, rl_uv)
        for ez in (1, -1):
            z0, z1 = ez * WELL, ez * (END - 0.08)
            pts = [(rx, DECK + 1.03, z0), (rx, 0.92, z1), (rx, 0.85, z1), (rx, DECK + 0.96, z0)]
            k.quad(pts if ez < 0 else pts[::-1], rl_uv)
            k.quad(pts[::-1] if ez < 0 else pts, rl_uv)
    ranges["body"] = (q0, len(k.quads))

    # ---------------- 2. inside (walk-in cab, node `inside`) ----------------
    q_in = len(k.quads)
    k.start_inside()
    iw, iz0, iz1 = DW - 0.08, z_c1 + 0.08, z_c0 - 0.08
    ci_uv = p["cab_in"].uv()
    k.up(-iw, iw, iz0, iz1, DECK + 0.02, p["cab_f"].uv())
    k.down(-iw, iw, iz0, iz1, CT - 0.04, ci_uv)
    k.west(iz0, iz1, DECK, CT, iw, ci_uv)
    k.east(iz0, iz1, DECK, CT, -iw, flip(ci_uv))
    k.north(-iw, dx0, DECK, CT, iz1, ci_uv)
    k.south(-dx0, dx0, DECK, CT, iz0, ci_uv)
    # Control stand (facing engineer at -Z / North) & two sloped cab seats
    k.box(-1.50, -1.02, DECK + 0.02, DECK + 1.12, 3.65, 4.45, p["stand"].uv(), "EN")
    st_seat = p["seat"].uv()
    k.quad([(-1.35, DECK + 0.45, 2.80), (-0.85, DECK + 0.45, 2.80), (-0.85, DECK + 0.95, 3.30), (-1.35, DECK + 0.95, 3.30)], st_seat)
    k.quad([(0.70, DECK + 0.45, 3.30), (1.20, DECK + 0.45, 3.30), (1.20, DECK + 0.95, 3.80), (0.70, DECK + 0.95, 3.80)], st_seat)
    ranges["inside"] = (q_in, len(k.quads))

    # ---------------- 3. bogies & 6 wheelsets (12 wheels) ----------------
    for tag, py in (("a", PIVOT), ("b", -PIVOT)):
        qb = len(k.quads)
        add_bogie3(k, p, -py)
        ranges["bogie_" + tag] = (qb, len(k.quads))
        for idx, dy in enumerate((AXLES, 0.0, -AXLES)):
            qa = len(k.quads)
            gz = -(py + dy)
            for sx in (-1, 1):
                add_hex_wheel(k, p, sx * 0.72, gz, WR, WR, 0.14)
            ranges["axle_%s_%d" % (tag, idx + 1)] = (qa, len(k.quads))

    k.bake(strength=0.50, reach=2.6, ground=(0.76, 2.0), inset=0.22,
           inside=lambda pt: 0.98 if abs(pt[0]) < DW - 0.1 and z_c1 + 0.1 < pt[2] < z_c0 - 0.1 and DECK < pt[1] < CT else None)
    return k, ranges


def build_far(s_far, p):
    """Far LOD: 80 triangles, 1 surface, matching short hood, cab, long hood, underframe, fuel tank and 6-axle trucks."""
    k = Skin(s_far)
    z_sh, z_c0, z_c1, z_lh = -SH0, -CAB0, -CAB1, -LH1
    k.box(-DW, DW, 1.24, DECK, -END, END, p["frame"].uv(), "NSEWU", uvs={"U": p["deck"].uv()})
    k.box(-1.02, 1.02, 0.76, 1.26, -END + 0.25, END - 0.25, p["under"].uv(), "EW")
    k.south(-HW, HW, 0.28, 1.26, END, p["pilot"].uv())
    k.north(-HW, HW, 0.28, 1.26, -END, p["pilot"].uv())
    k.box(-HW, HW, DECK, SHT, z_c0, z_sh, p["paint"].uv(), "SEWU",
          uvs={"S": p["sh_nose"].uv(), "E": p["sh_side"].uv(), "W": flip(p["sh_side"].uv())})
    k.box(-DW, DW, DECK, CT, z_c1, z_c0, p["roof"].uv(), "NSEWU",
          uvs={"S": p["cab_front"].uv(), "N": p["cab_back"].uv(), "E": p["cab_side"].uv(), "W": flip(p["cab_side"].uv())})
    k.box(-HW, HW, DECK, LHT, z_lh, z_c1, p["roof"].uv(), "NEWU",
          uvs={"N": p["lh_end"].uv(), "E": p["lh_l"].uv(), "W": p["lh_r"].uv()})
    k.box(-1.30, 1.30, 0.42, 1.25, -1.95, 1.95, p["under"].uv(), "EW", uvs={"E": p["tank"].uv(), "W": flip(p["tank"].uv())})
    b_uv, u_uv, w_uv = p["bogie"].uv(), p["under"].uv(), p["wheel"].uv()
    for gz in (-PIVOT, PIVOT):
        k.box(-1.10, 1.10, 0.42, 0.90, gz - 2.40, gz + 2.40, u_uv, "EW", uvs={"E": b_uv, "W": b_uv})
        for dz in (-AXLES, 0.0, AXLES):
            for sx in (-1, 1):
                wx = sx * 0.76
                pts = [(wx, 0.02, gz + dz + 0.46), (wx, 0.02, gz + dz - 0.46),
                       (wx, 0.92, gz + dz - 0.46), (wx, 0.92, gz + dz + 0.46)]
                k.quad(pts if sx > 0 else pts[::-1], w_uv)
    k.bake(strength=0.28, inset=0.9)
    return k


def main():
    name = "oxgate_freight_engine_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")

    oc.reset()
    solid = borrow_train_solid("oxgate_freight_engine")
    s, p = paint_sheet(png)
    k, ranges = build_near(s, p)

    body = make_part(k, "body", png, *ranges["body"], origin=(0.0, 0.0, 0.0))
    make_part(k, "inside", png, *ranges["inside"], origin=(0.0, 0.0, 0.0), parent=body)
    for tag, py in (("a", PIVOT), ("b", -PIVOT)):
        bg = make_part(k, "bogie_" + tag, png, *ranges["bogie_" + tag], origin=(0.0, py, 1.0), parent=body)
        for idx, dy in enumerate((AXLES, 0.0, -AXLES)):
            make_part(k, "axle_%s_%d" % (tag, idx + 1), png, *ranges["axle_%s_%d" % (tag, idx + 1)],
                      origin=(0.0, py + dy, WR), parent=bg)

    solid.parent = body[1]
    solid.location = (0.0, 0.0, 0.0)
    add_marker("coupler_a", (0.0, 9.0, 0.95), body)
    add_marker("coupler_b", (0.0, -9.0, 0.95), body)
    add_marker("bell", (0.42, -6.3, 3.85), body)
    add_marker("seat", (-1.1, -3.05, 2.1), body)

    op.export_painted(
        name, ROOT,
        "Painted Oxgate six-axle road freight diesel. Same size, solid shape, corner steps, walkways, walk-in cab "
        "(`inside`), trucks (`bogie_a`, `bogie_b`), wheelsets (`axle_<a|b>_<1..3>`) and markers (`coupler_a`, "
        "`coupler_b`, `bell`, `seat`) as oxgate_freight_engine, on one 1024 x 512 image.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(name + "_far", small)
    op.export_painted(
        name + "_far", ROOT,
        "Painted Oxgate freight engine from far off: quarter-size image, one surface, no solid shape.",
    )
    oc.reset()


if __name__ == "__main__":
    main()
