"""Standing List Round 19 (1/4, Tolvermill): 1848 Village Livery & Wagon Monitor Barn (`mill_livery_stable`).

Design sheet: `staging/gemini/design_mill_livery_stable.md`.
Canonical lore (`mods/base/lore/city.md:585-598`): Whitewashed-cream Midwest timber monitor barn on
a creek-stone plinth sheltering visiting grain teams and harvest-festival wagons beside Tolvermill Green.

Key dimensions:
  - Overall: ~15.20 m wide (x = -7.40..+7.40 m + eaves) x 12.20 m deep (z = -5.20..+5.20 m + projecting
    hay-fork hood to +6.45 m) x 8.85 m tall to central monitor ridge.
  - Raised central clerestory monitor roof over twin side aisles, projecting +Z timber hay-hoist gable
    hood with iron pulley beam, dark cedar-shingle roofs, and creek-limestone plinth base.
  - Unobstructed step-free drive-through wagon aisle (+Z and -Z portals 3.80 m wide x 3.40 m tall)
    flanked by swung-open X-braced forest-green barn doors; walkable plank aisle with four oak stall
    partitions, hay mangers, tack bench, monitor posts, hanging barn lanterns, and blank gable sign (`sign_panel`).
  - Two parts: `mill_livery_stable` + `solid-colonly`.

Run with:  python3 art/build.py mill_livery_stable
Writes mods/base/models/mill_livery_stable.glb and art/data/mill_livery_stable.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8c897f",         # coursed creek-limestone foundation plinth
    "wall": "#e8e3d6",          # whitewashed-cream vertical board-and-batten timber siding
    "batten": "#d2cbb9",        # subtle vertical timber batten strips
    "trim": "#244734",          # deep Tolvermill forest-green doors, casings & hay-hood trim
    "roof": "#494743",          # weathered dark cedar-shingle barn roof
    "timber": "#6c4e35",        # heavy oak interior stalls, monitor posts & hay-hoist beam
    "floor": "#7d6852",         # worn oak plank wagon aisle floor
    "iron": "#2e3236",          # hay-hoist trolley, hinges & lantern cages
    "glass": "#8ea9b2",         # clerestory monitor & side stall windows
    "lamp": "#f5e2a8",          # warm hanging barn aisle lanterns
    "sign_panel": "#f2ead8",    # blank framed timber gable sign board (no text)
}

HX = 7.40          # outer width 14.80 m (x = -7.40 .. +7.40 m)
MX = 2.90          # raised central monitor half-width (5.80 m wide center bay)
HZ = 5.20          # body length 10.40 m (z = -5.20 .. +5.20 m)
WT = 0.24
EAVE_SIDE = 3.45   # outer aisle wall height
MON_BASE = 5.25    # where side roof meets monitor clerestory wall
MON_TOP = 6.95     # top of monitor clerestory wall
RIDGE_Y = 8.75     # monitor gable peak
PORT_W, PORT_H = 3.80, 3.40


def add_slope_z(b, x_in, y_in, x_out, y_out, z0, z1, thick, mat):
    """Single sloped roof slab running along Z from z0 to z1."""
    dx = x_out - x_in
    dy = y_out - y_in
    L = math.hypot(dx, dy)
    sx = 1.0 if dx > 0 else -1.0
    nx = -dy / L * thick * sx
    ny = abs(dx) / L * thick
    pts = [(x_in, y_in), (x_out, y_out), (x_out + nx, y_out + ny), (x_in + nx, y_in + ny)]
    if dx < 0:
        pts.reverse()
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
    slot = b.seen._slot(mat)
    for i in range(4):
        j = (i + 1) % 4
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot


def add_poly_z(b, pts_xy, z_center, thick, mat):
    """Extrude arbitrary convex/simple polygon in (x, y) along Z centered at z_center."""
    z0, z1 = z_center - thick * 0.5, z_center + thick * 0.5
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts_xy]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts_xy]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.22 if role in ("glass", "lamp") else (0.45 if role in ("iron", "sign_panel") else (0.65 if role == "trim" else 0.90))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_livery_stable", solid_name="solid-colonly")
    b.first = m["wall"]

    # --- 1. Step-Free Oak Plank Floor & Creek-Stone Plinth ---
    b.box((0.0, 0.03, 0.0), (HX * 2.0, 0.06, HZ * 2.0), m["floor"])
    b.hit((0.0, 0.03, 0.0), (HX * 2.0, 0.06, HZ * 2.0))

    # --- 2. Outer Side Aisle Walls (-X and +X, y = 0 .. 3.45 m) with Creek-Stone Plinth & Windows ---
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, 0.24, 0.0), (WT + 0.04, 0.48, HZ * 2.0 + 0.04), m["stone"])
        b.box((wx, (0.48 + EAVE_SIDE) * 0.5, 0.0), (WT, EAVE_SIDE - 0.48, HZ * 2.0), m["wall"])
        b.hit((wx, EAVE_SIDE * 0.5, 0.0), (WT, EAVE_SIDE, HZ * 2.0))
        for wz in (-3.0, 0.0, 3.0):
            b.box((wx, 2.10, wz), (WT + 0.04, 1.04, 1.24), m["trim"])
            b.box((wx, 2.10, wz), (WT + 0.08, 0.88, 1.08), m["glass"])
        for bz in (-4.2, -1.6, 1.6, 4.2):
            b.box((sx * (HX + 0.015), 1.96, bz), (0.036, 2.86, 0.06), m["batten"])

    # --- 3. Front (+Z) & Rear (-Z) Gable Monitor Facades with Open 3.80 x 3.40 m Drive-Through Portals ---
    for sz in (-1.0, 1.0):
        bz = sz * (HZ - WT * 0.5)
        # Flanking solid lower walls left & right of 3.80 m open wagon doorway.
        for x0, x1 in [(-HX, -PORT_W * 0.5), (PORT_W * 0.5, HX)]:
            xm, xw = (x0 + x1) * 0.5, x1 - x0
            b.box((xm, 0.24, bz), (xw, 0.48, WT + 0.04), m["stone"])
            b.box((xm, (0.48 + EAVE_SIDE) * 0.5, bz), (xw, EAVE_SIDE - 0.48, WT), m["wall"])
            b.hit((xm, EAVE_SIDE * 0.5, bz), (xw, EAVE_SIDE, WT))
        # Side lean-to gable wedges above EAVE_SIDE (x = +/-2.90 .. +/-7.40, y = 3.45 .. 5.25).
        add_poly_z(b, [(-HX, EAVE_SIDE), (-MX, EAVE_SIDE), (-MX, MON_BASE)], bz, WT, m["wall"])
        add_poly_z(b, [(MX, EAVE_SIDE), (HX, EAVE_SIDE), (MX, MON_BASE)], bz, WT, m["wall"])
        # Central raised monitor upper front/rear wall above portal (x = -2.90..+2.90, y = 3.40..6.95).
        b.box((0.0, (PORT_H + MON_TOP) * 0.5, bz), (MX * 2.0, MON_TOP - PORT_H, WT), m["wall"])
        b.hit((0.0, (PORT_H + MON_TOP) * 0.5, bz), (MX * 2.0, MON_TOP - PORT_H, WT))
        # Monitor top gable triangle (y = 6.95 .. 8.75 m).
        add_poly_z(b, [(-MX, MON_TOP), (MX, MON_TOP), (0.0, RIDGE_Y)], bz, WT, m["wall"])

        # Crisp forest-green doorway lintel & corner trim + hayloft door above portal!
        b.box((0.0, PORT_H + 0.08, bz), (PORT_W + 0.30, 0.16, WT + 0.08), m["trim"])
        b.box((0.0, 5.95, bz), (1.76, 1.76, WT + 0.05), m["trim"])       # closed timber hayloft shutter door
        b.beam((-0.78, 5.15, bz + sz * 0.16), (0.78, 6.75, bz + sz * 0.16), 0.09, 0.05, m["wall"])
        b.beam((-0.78, 6.75, bz + sz * 0.16), (0.78, 5.15, bz + sz * 0.16), 0.09, 0.05, m["wall"])

        # Swung-open X-braced forest-green barn doors folded flat beside the 3.80 m portal!
        for sx in (-1.0, 1.0):
            dx = sx * (PORT_W * 0.5 + 0.94)
            b.box((dx, PORT_H * 0.5, bz + sz * 0.18), (1.78, PORT_H - 0.06, 0.07), m["trim"])
            b.beam((dx - 0.78, 0.18, bz + sz * 0.22), (dx + 0.78, PORT_H - 0.22, bz + sz * 0.22), 0.10, 0.05, m["wall"])
            b.beam((dx - 0.78, PORT_H - 0.22, bz + sz * 0.22), (dx + 0.78, 0.18, bz + sz * 0.22), 0.10, 0.05, m["wall"])

    # Blank framed timber gable signboard (`sign_panel`, 4.20 x 0.62 m) centered above +Z portal.
    b.box((0.0, 4.18, HZ + 0.04), (4.36, 0.74, 0.06), m["trim"])
    b.box((0.0, 4.18, HZ + 0.065), (4.20, 0.62, 0.04), m["sign_panel"])

    # --- 4. Raised Clerestory Monitor Side Walls (x = +/-2.90, y = 5.25 .. 6.95) with Ribbon Windows ---
    for sx in (-1.0, 1.0):
        mx = sx * (MX - 0.10)
        b.box((mx, 5.55, 0.0), (0.20, 0.60, HZ * 2.0), m["wall"])
        b.box((mx, 6.72, 0.0), (0.20, 0.46, HZ * 2.0), m["wall"])
        for z0, z1 in [(-HZ, -3.60), (-1.40, 1.40), (3.60, HZ)]:
            b.box((mx, 6.18, (z0 + z1) * 0.5), (0.20, 0.66, z1 - z0), m["wall"])
        for wz in (-2.50, 2.50):
            b.box((mx, 6.18, wz), (0.24, 0.74, 2.24), m["trim"])
            b.box((mx, 6.18, wz), (0.27, 0.60, 2.08), m["glass"])

    # --- 5. Side Aisle Roofs, Central Monitor Roof & Projecting +Z Hay-Fork Gable Hood ---
    for sx in (-1.0, 1.0):
        # Side lean-to aisle roof (x = +/-2.90 down to +/-7.90 m with 0.50 m overhang).
        y_eave_out = EAVE_SIDE - 0.50 * ((MON_BASE - EAVE_SIDE) / (HX - MX))
        add_slope_z(b, sx * MX, MON_BASE, sx * (HX + 0.50), y_eave_out, -HZ - 0.45, HZ + 0.45, 0.16, m["roof"])
        # Central raised monitor roof (x = 0 down to +/-3.38 m with 0.48 m overhang; projects +1.30 m on +Z as hay hood!).
        y_mon_out = MON_TOP - 0.48 * ((RIDGE_Y - MON_TOP) / MX)
        add_slope_z(b, 0.0, RIDGE_Y, sx * (MX + 0.48), y_mon_out, -HZ - 0.45, HZ + 1.35, 0.16, m["roof"])
    # Ridge cap & projecting oak hay-hoist beam + iron pulley block under the +Z gable hood!
    b.box((0.0, RIDGE_Y + 0.18, 0.45), (0.24, 0.16, HZ * 2.0 + 1.88), m["trim"])
    b.box((0.0, 8.15, HZ + 0.65), (0.20, 0.22, 1.65), m["timber"])
    b.box((0.0, 7.82, HZ + 1.25), (0.14, 0.44, 0.18), m["iron"])

    # --- 6. Walkable Interior: 4 Oak Horse/Wagon Stall Bays, Monitor Posts, Tack Bench & Lanterns ---
    # Heavy interior monitor support posts at x = +/-2.80 (leaving full 5.30 m wide central wagon aisle clear!).
    for sx in (-1.0, 1.0):
        for pz in (-3.60, 0.0, 3.60):
            b.box((sx * 2.80, 2.65, pz), (0.22, 5.20, 0.22), m["timber"])
            b.hit((sx * 2.80, 1.80, pz), (0.28, 3.60, 0.28))
        # Oak stall partition walls dividing each side aisle into 2 stalls + front tack corner.
        for pz in (-1.60, 1.80):
            b.box((sx * 5.10, 0.72, pz), (4.40, 1.36, 0.14), m["timber"])
            b.hit((sx * 5.10, 0.72, pz), (4.40, 1.36, 0.14))
        # Hay mangers along outer side walls inside the stalls.
        for mz in (-3.30, 0.10):
            b.box((sx * 6.85, 0.78, mz), (0.65, 0.56, 2.20), m["timber"])
    # Tack & harness workbench in SE stall corner.
    b.box((5.20, 0.52, 4.55), (3.00, 0.92, 0.78), m["timber"])
    # Hanging warm barn lanterns along central wagon aisle.
    for lz in (-2.5, 2.5):
        b.box((0.0, 4.95, lz), (0.06, 0.90, 0.06), m["iron"])
        b.box((0.0, 4.44, lz), (0.36, 0.24, 0.36), m["lamp"])

    notes = (
        "Standing List Round 19 (1/4): 1848 Tolvermill Livery & Wagon Monitor Barn (`mill_livery_stable`, "
        "15.80 x 12.20 x 8.95 m, +Z/-Z drive-through portals 3.80 x 3.40 m, 2 parts `mill_livery_stable` "
        "+ `solid-colonly`, role `sign_panel`). Whitewashed-cream vertical timber monitor barn on a "
        "creek-limestone plinth with glazed clerestory monitor ridge, projecting +Z hay-fork gable hood "
        "with iron pulley beam, swung-open X-braced forest-green barn doors, 4 oak stall bays, tack bench, "
        "hanging lanterns, and blank gable signboard."
    )
    record = oc.export("mill_livery_stable", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_livery_stable", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 3.60, 0.20)))


if __name__ == "__main__":
    build()
