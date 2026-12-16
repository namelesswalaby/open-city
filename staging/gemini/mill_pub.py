"""Tolvermill Village Pub — The Race & Wheel (staging/gemini/design_mill_pub.md).

A 12.0 x 9.0 m clapboard-over-sandstone village tavern, late-shift social room,
and covered timber veranda for Main Street in Tolvermill (base:mill_falls).

Run with:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python staging/gemini/mill_pub.py
or, once landed in art/:
    python3 art/build.py mill_pub

Conventions (art/lib/oc_build.py):
  * Metres, origin on the ground at building footprint centre (0, 0, 0), front faces +Z in Godot (-Y in Blender).
  * Step-free flush entry through the 1.50 x 2.30 m front porch doorway (+Z) and 1.10 x 2.20 m rear cellar door (-Z).
  * Separate named parts: `mill_pub`, `sign_panel`, `solid-colonly`.
  * Minimum part thickness >= 0.04 m (above 3 cm rule).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for candidate in (
    os.path.join(HERE, "lib"),
    os.path.join(HERE, "..", "..", "art", "lib"),
):
    if os.path.isdir(candidate) and candidate not in sys.path:
        sys.path.insert(0, candidate)

import bmesh
import bpy
import oc_build as oc

W = 12.0          # x in [-6.0, +6.0]
D = 9.0           # z in [-4.5, +4.5]
T = 0.30          # outer wall thickness
INNER = 0.16      # interior partition thickness
STONE_H = 0.85    # sandstone flood-plinth height
EAVE_Y = 3.80     # outer wall top / eave height
CEIL_Y = 3.40     # taproom ceiling underside
RIDGE_Y = 6.80    # pitched roof ridge height
FLOOR_Y = 0.04    # oiled timber floor top
PORCH_D = 1.80    # front veranda depth (+Z)


def to_bl(x, y, z):
    return (x, -z, y)


def size_bl(sx, sy, sz):
    return (sx, sz, sy)


class Builder:
    def __init__(self, name):
        self.seen = oc.Part(name)
        self.solid = oc.Part("solid-colonly")
        self.any_mat = None

    def box(self, center, size, mat, solid=False, seen=True):
        self.any_mat = self.any_mat or mat
        c = to_bl(*center)
        s = size_bl(*size)
        if seen:
            self.seen.box(c, s, mat)
        if solid:
            self.solid.box(c, s, self.any_mat)

    def wall(self, along, at, a, b, top, mat, gaps=(), thick=T, bottom=0.0):
        cuts = sorted(gaps, key=lambda g: g[0])
        cursor = a
        pieces = []
        for mid, width, sill, head in cuts:
            left, right = mid - width / 2.0, mid + width / 2.0
            if left > cursor + 1e-4:
                pieces.append((cursor, left, bottom, top))
            if head < top - 1e-4:
                pieces.append((left, right, head, top))
            if sill > bottom + 1e-4:
                pieces.append((left, right, bottom, sill))
            cursor = right
        if cursor < b - 1e-4:
            pieces.append((cursor, b, bottom, top))
        for p0, p1, y0, y1 in pieces:
            mid = (p0 + p1) / 2.0
            span = p1 - p0
            ym = (y0 + y1) / 2.0
            yh = y1 - y0
            if along == "x":
                self.box((mid, ym, at), (span, yh, thick), mat, solid=True)
            else:
                self.box((at, ym, mid), (thick, yh, span), mat, solid=True)

    def wedge_x(self, x_center, thick_x, z0, z1, y_base, y_peak, mat, solid=True):
        zm = (z0 + z1) / 2.0
        pts_yz = [(z0, y_base), (z1, y_base), (zm, y_peak)]
        x0 = x_center - thick_x / 2.0
        x1 = x_center + thick_x / 2.0

        def add_to(part, use_mat):
            slot = part._slot(use_mat)
            v0 = [part._v(*to_bl(x0, py, pz)) for (pz, py) in pts_yz]
            v1 = [part._v(*to_bl(x1, py, pz)) for (pz, py) in pts_yz]
            created = [
                part.bm.faces.new(v0),
                part.bm.faces.new(list(reversed(v1))),
            ]
            for i in range(3):
                j = (i + 1) % 3
                created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
            for f in created:
                f.material_index = slot
            bmesh.ops.recalc_face_normals(part.bm, faces=created)

        add_to(self.seen, mat)
        if solid:
            add_to(self.solid, self.any_mat or mat)

    def sloped_slab_z(self, x0, x1, z_low, y_low, z_high, y_high, thick, mat, solid=True):
        dz = z_high - z_low
        dy = y_high - y_low
        length = math.hypot(dz, dy)
        nz = -dy / length
        ny = dz / length
        if ny < 0:
            nz, ny = -nz, -ny
        prof = [
            (z_low, y_low),
            (z_high, y_high),
            (z_high + nz * thick, y_high + ny * thick),
            (z_low + nz * thick, y_low + ny * thick),
        ]

        def add_to(part, use_mat):
            slot = part._slot(use_mat)
            v0 = [part._v(*to_bl(x0, py, pz)) for (pz, py) in prof]
            v1 = [part._v(*to_bl(x1, py, pz)) for (pz, py) in prof]
            created = [
                part.bm.faces.new(v0),
                part.bm.faces.new(list(reversed(v1))),
            ]
            for i in range(4):
                j = (i + 1) % 4
                created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
            for f in created:
                f.material_index = slot
            bmesh.ops.recalc_face_normals(part.bm, faces=created)

        add_to(self.seen, mat)
        if solid:
            add_to(self.solid, self.any_mat or mat)


def build():
    oc.reset()
    m = {
        "clapboard": oc.mat("clapboard", "#c9bea8", rough=0.84),
        "sandstone": oc.mat("sandstone", "#9c8d74", rough=0.90),
        "stone_dark": oc.mat("stone_dark", "#6e6456", rough=0.92),
        "shingle": oc.mat("shingle", "#3e4246", rough=0.86),
        "oxblood": oc.mat("oxblood", "#6e2c26", rough=0.66),
        "cream": oc.mat("cream", "#eee8d8", rough=0.82),
        "oak": oc.mat("oak", "#5c412d", rough=0.76),
        "oak_dark": oc.mat("oak_dark", "#3e2b1d", rough=0.78),
        "brass": oc.mat("brass", "#c8a44d", rough=0.35),
        "brick": oc.mat("brick", "#8e4f3e", rough=0.86),
        "clay": oc.mat("clay", "#a3553e", rough=0.80),
        "glass": oc.mat("glass", "#324450", rough=0.18),
        "iron": oc.mat("iron", "#282b2e", rough=0.58),
        "barrel": oc.mat("barrel", "#7a583a", rough=0.84),
        "crate": oc.mat("crate", "#9e774c", rough=0.86),
        "led_amber": oc.mat("led_amber", "#e89e2e", rough=0.25),
        "lamp": oc.mat("lamp", "#f5ebd2", rough=0.30),
    }

    b = Builder("mill_pub")
    hw, hd = W / 2.0, D / 2.0  # 6.0, 4.5

    # --- 1. Footing skirt, oiled timber floor, front veranda deck, and ceiling ---
    b.box((0.0, -0.25, 0.0), (W + 0.08, 0.50, D + 0.08), m["stone_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["oak_dark"], solid=True)
    # Front flush veranda slab (z = +4.50..+6.30, grounded)
    b.box((0.0, -0.23, hd + PORCH_D / 2.0), (W, 0.54, PORCH_D), m["stone_dark"], solid=True)
    # Ceiling sealing attic
    b.box((0.0, CEIL_Y + 0.06, 0.0), (W - 0.26, 0.12, D - 0.26), m["cream"], solid=True)

    # --- 2. Outer walls (sandstone lower band + cream-buff clapboard upper wall) ---
    # Front (+Z): central door (0.00, w=1.50, 0..2.30), flanking windows (-3.60 and +3.60, w=2.40, 0.90..2.40)
    front_gaps = [
        (-3.60, 2.40, 0.90, 2.40),
        (0.00, 1.50, 0.00, 2.30),
        (+3.60, 2.40, 0.90, 2.40),
    ]
    b.wall("x", hd - T / 2.0, -hw, hw, EAVE_Y, m["clapboard"], gaps=front_gaps)

    # Rear (-Z): cellar delivery door (-3.80, w=1.10, 0..2.20), rear bar/hall window (+2.40, w=1.80, 1.05..2.30)
    rear_gaps = [
        (-3.80, 1.10, 0.00, 2.20),
        (+2.40, 1.80, 1.05, 2.30),
    ]
    b.wall("x", -hd + T / 2.0, -hw, hw, EAVE_Y, m["clapboard"], gaps=rear_gaps)

    # Side walls (-X and +X)
    b.wall("z", -hw + T / 2.0, -hd + T, hd - T, EAVE_Y, m["clapboard"])
    b.wall("z", +hw - T / 2.0, -hd + T, hd - T, EAVE_Y, m["clapboard"])

    # Exterior Wend-sandstone flood plinth (0.85 m high, 0.04 m proud, broken cleanly at doors)
    b.box((-3.395, STONE_H / 2.0, hd + 0.02), (5.29, STONE_H, 0.04), m["sandstone"])
    b.box((+3.395, STONE_H / 2.0, hd + 0.02), (5.29, STONE_H, 0.04), m["sandstone"])
    # Rear sandstone plinth broken around -3.80 cellar door (-4.35..-3.25)
    b.box((-5.205, STONE_H / 2.0, -hd - 0.02), (1.67, STONE_H, 0.04), m["sandstone"])
    b.box((+1.395, STONE_H / 2.0, -hd - 0.02), (9.29, STONE_H, 0.04), m["sandstone"])
    # Side sandstone plinths
    b.box((-hw - 0.02, STONE_H / 2.0, 0.0), (0.04, STONE_H, D + 0.08), m["sandstone"])
    b.box((+hw + 0.02, STONE_H / 2.0, 0.0), (0.04, STONE_H, D + 0.08), m["sandstone"])

    # --- 3. Door surrounds, tavern glazing, and rear cellar door ---
    # Front central double doorway (0.00, oxblood trim)
    b.box((-0.79, 1.15, hd + 0.03), (0.08, 2.30, 0.10), m["oxblood"])
    b.box((+0.79, 1.15, hd + 0.03), (0.08, 2.30, 0.10), m["oxblood"])
    b.box((0.00, 2.35, hd + 0.03), (1.72, 0.10, 0.12), m["oxblood"])
    b.box((0.00, 0.02, hd - 0.05), (1.52, 0.04, 0.36), m["stone_dark"], solid=True)

    # Twin front tavern windows (-3.60 and +3.60)
    for wx in (-3.60, +3.60):
        b.box((wx, 0.86, hd + 0.05), (2.56, 0.08, 0.14), m["sandstone"], solid=True)
        b.box((wx, 2.44, hd + 0.03), (2.56, 0.08, 0.10), m["oxblood"])
        b.box((wx, 1.65, hd - 0.15), (2.36, 1.46, 0.05), m["glass"], solid=True)
        for mx in (wx - 0.78, wx + 0.78):
            b.box((mx, 1.65, hd - 0.12), (0.06, 1.48, 0.08), m["oxblood"])
        b.box((wx, 1.65, hd - 0.12), (2.38, 0.06, 0.08), m["oxblood"])

    # Rear cellar door (-3.80) and rear window (+2.40)
    b.box((-3.80, 2.25, -hd - 0.02), (1.28, 0.10, 0.10), m["oxblood"])
    b.box((-3.80, 0.02, -hd + 0.05), (1.12, 0.04, 0.36), m["stone_dark"], solid=True)
    b.box((+2.40, 1.01, -hd - 0.04), (1.96, 0.08, 0.14), m["sandstone"])
    b.box((+2.40, 1.675, -hd + 0.15), (1.76, 1.21, 0.05), m["glass"], solid=True)

    # --- 4. Gable triangles, pitched shingle roof, and east brick hearth chimney ---
    b.wedge_x(-hw + T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["clapboard"], solid=True)
    b.wedge_x(+hw - T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["clapboard"], solid=True)
    ov_x, ov_z = 0.35, 0.35
    slope = (RIDGE_Y - EAVE_Y) / hd  # 3.0 / 4.5 = 0.6667
    eave_outer_y = EAVE_Y - slope * ov_z  # 3.567 m
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, -(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["shingle"], solid=True)
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, +(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["shingle"], solid=True)
    b.box((0.0, RIDGE_Y + 0.11, 0.0), (W + 2 * ov_x + 0.04, 0.14, 0.24), m["shingle"], solid=True)

    # East red-brick hearth chimney stack rising through east gable
    b.box((+5.44, 5.65, +0.20), (0.98, 3.70, 0.98), m["brick"], solid=True)
    b.box((+5.44, 7.56, +0.20), (1.10, 0.12, 1.10), m["sandstone"], solid=True)
    for cz in (+0.02, +0.38):
        b.box((+5.44, 7.80, cz), (0.24, 0.38, 0.24), m["clay"])

    # --- 5. Covered 1.80 m front timber veranda ---
    porch_z = hd + PORCH_D  # +6.30
    for px in (-5.50, -1.70, +1.70, +5.50):
        b.box((px, 1.35, porch_z - 0.10), (0.14, 2.70, 0.14), m["cream"], solid=True)
        b.box((px, 0.12, porch_z - 0.10), (0.22, 0.24, 0.22), m["sandstone"], solid=True)
    # Front veranda header beam
    b.box((0.0, 2.68, porch_z - 0.10), (11.30, 0.16, 0.16), m["oxblood"], solid=True)
    # Low porch balustrades flanking only the two outer bays (leaving 3.40 m central entrance completely open)
    for bx in (-3.60, +3.60):
        b.box((bx, 0.88, porch_z - 0.10), (3.66, 0.08, 0.10), m["cream"], solid=True)
        b.box((bx, 0.20, porch_z - 0.10), (3.66, 0.06, 0.08), m["cream"], solid=True)
        for bal_off in (-1.35, -0.90, -0.45, 0.0, +0.45, +0.90, +1.35):
            b.box((bx + bal_off, 0.54, porch_z - 0.10), (0.05, 0.64, 0.05), m["cream"])
    # Sloped shingle veranda roof (y = 2.94 at wall down to 2.74 at z = +6.36)
    b.sloped_slab_z(-5.80, +5.80, porch_z + 0.06, 2.74, hd, 2.94, 0.09, m["shingle"], solid=True)

    # --- 6. Separate sign_panel above veranda (y = 3.08..3.52, clear of 3.03 porch top & 3.74 eave soffit) ---
    sign_part = oc.Part("sign_panel")
    sign_part.box(to_bl(0.0, 3.30, hd + 0.05), size_bl(5.40, 0.44, 0.06), m["oxblood"])
    sign_part.box(to_bl(0.0, 3.30, hd + 0.09), size_bl(5.20, 0.34, 0.04), m["cream"])

    # --- 7. Roadside hanging pub sign post (south-east corner, grounded) ---
    b.box((+6.30, 2.10, +6.05), (0.18, 4.20, 0.18), m["oak_dark"], solid=True)
    b.box((+6.88, 3.92, +6.05), (1.10, 0.08, 0.08), m["iron"], solid=True)
    b.box((+6.88, 3.36, +6.05), (0.96, 0.96, 0.08), m["oxblood"], solid=True)
    b.box((+6.88, 3.36, +6.05), (0.76, 0.76, 0.10), m["cream"])

    # --- 8. Walkable interior: cellar partition, bar counter, gantry, hearth, 4 tables, bus countdown ---
    # North-west cellar walls (x = -2.10 with 1.10 x 2.20 door at z = -2.80; z = -1.50 solid)
    b.wall("z", -2.10, -hd + T, -1.50, CEIL_Y, m["cream"], gaps=[(-2.80, 1.10, 0.04, 2.24)], thick=INNER, bottom=FLOOR_Y)
    b.wall("x", -1.50, -hw + T, -2.10 + INNER / 2.0, CEIL_Y, m["cream"], thick=INNER, bottom=FLOOR_Y)
    # Three cellar ale barrels + delivery crate inside cellar
    for bx, bz in ((-5.10, -3.60), (-4.40, -3.60), (-5.10, -2.80)):
        b.box((bx, FLOOR_Y + 0.45, bz), (0.58, 0.90, 0.58), m["barrel"], solid=True)
    b.box((-2.85, FLOOR_Y + 0.30, -3.70), (0.64, 0.60, 0.64), m["crate"], solid=True)

    # Main bar counter (x = +1.40, z = -1.80, 4.80 m wide)
    b.box((+1.40, FLOOR_Y + 0.50, -1.80), (4.80, 1.00, 0.68), m["oxblood"], solid=True)
    b.box((+1.40, FLOOR_Y + 1.03, -1.80), (4.92, 0.06, 0.76), m["oak"], solid=True)
    # Brass footrail & twin tap font on counter
    b.box((+1.40, FLOOR_Y + 0.14, -1.40), (4.70, 0.05, 0.05), m["brass"])
    for tx in (+0.60, +2.20):
        b.box((tx, FLOOR_Y + 1.24, -1.80), (0.28, 0.36, 0.18), m["brass"])
    # Floor-to-ceiling back-bar bottle gantry against north wall
    b.box((+1.40, FLOOR_Y + 1.15, -3.90), (4.60, 2.30, 0.46), m["oak_dark"], solid=True)

    # East sandstone hearth fireplace (x = +5.30, z = +0.20)
    b.box((+5.34, FLOOR_Y + 1.10, +0.20), (0.72, 2.20, 1.60), m["sandstone"], solid=True)
    b.box((+4.96, FLOOR_Y + 0.52, +0.20), (0.08, 0.96, 0.88), m["iron"])
    b.box((+5.24, FLOOR_Y + 1.38, +0.20), (0.86, 0.10, 1.78), m["oak"], solid=True)

    # Four stout timber pub tables with paired benches (clear 2.20 m central aisle!)
    for tx in (-3.80, +3.20):
        for tz in (+0.60, +2.80):
            # Table top + pedestal legs
            b.box((tx, FLOOR_Y + 0.74, tz), (1.50, 0.06, 0.80), m["oak"], solid=True)
            for lx in (tx - 0.52, tx + 0.52):
                b.box((lx, FLOOR_Y + 0.36, tz), (0.10, 0.72, 0.64), m["oak_dark"], solid=True)
            # Paired bench seats north & south of table
            for bz in (tz - 0.62, tz + 0.62):
                b.box((tx, FLOOR_Y + 0.44, bz), (1.40, 0.06, 0.34), m["oak"], solid=True)
                for lx in (tx - 0.52, tx + 0.52):
                    b.box((lx, FLOOR_Y + 0.22, bz), (0.08, 0.44, 0.30), m["oak_dark"], solid=True)

    # 2030 One Note Different: Wendwater Shift-Coach Live Countdown Board inside front wall
    b.box((-1.65, 2.05, hd - T - 0.04), (1.10, 0.44, 0.08), m["iron"], solid=True)
    b.box((-1.65, 2.05, hd - T - 0.09), (0.96, 0.26, 0.04), m["led_amber"])

    # Warm ceiling lamp fittings
    for lx, lz in ((-3.00, +1.50), (+2.60, +1.50), (+1.40, -1.80)):
        b.box((lx, CEIL_Y - 0.06, lz), (1.10, 0.08, 0.22), m["lamp"])

    # --- 9. Exterior porch benches & rear empty keg barrels ---
    for bx in (-3.60, +3.60):
        b.box((bx, 0.44, hd + 0.46), (1.70, 0.06, 0.44), m["oak"], solid=True)
        b.box((bx, 0.72, hd + 0.24), (1.70, 0.32, 0.06), m["oak"], solid=True)
        for lx in (bx - 0.70, bx + 0.70):
            b.box((lx, 0.22, hd + 0.46), (0.08, 0.44, 0.40), m["oak_dark"], solid=True)
    # Two outside empty kegs beside rear -Z cellar door
    b.box((-5.05, 0.45, -hd - 0.46), (0.58, 0.90, 0.58), m["barrel"], solid=True)
    b.box((-4.42, 0.45, -hd - 0.48), (0.58, 0.90, 0.58), m["barrel"], solid=True)

    notes = (
        "The Race & Wheel (Tolvermill village pub): 12.0 x 9.0 m clapboard-over-sandstone tavern "
        "with 1.80 m covered timber veranda, 1.50 x 2.30 m step-free Main Street door, 1.10 x 2.20 m "
        "flush rear cellar door, walkable taproom with bar counter, sandstone hearth, four pub tables, "
        "north-west keg cellar, hanging roadside sign, and 2030 Wendwater shift-coach countdown board. "
        "Origin on ground at centre; +Z front. Separate sign_panel; solid-colonly."
    )
    record = oc.export("mill_pub", [b.seen, sign_part, b.solid], notes=notes)
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT mill_pub:", rec["size_m"], "tris:", rec.get("triangles"))
