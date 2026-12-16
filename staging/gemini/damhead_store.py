"""Damhead Provisions & Scoops — Tanner's on Upper Street (staging/gemini/design_damhead_store.md).

A compact 10.0 x 8.0 m gritstone-and-timber corner grocer, evening ice-cream hatch,
and rear stockroom for Upper Street in Damhead (base:damhead_upper).

Run with:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python staging/gemini/damhead_store.py
or, once landed in art/:
    python3 art/build.py damhead_store

Conventions (art/lib/oc_build.py):
  * Metres, origin on the ground at footprint centre (0, 0, 0), front faces +Z in Godot (-Y in Blender).
  * Completely step-free flush grade entry on Upper Street (+Z, 1.40 x 2.30 m) and rear delivery lane (-Z, 1.10 x 2.20 m).
  * Separate named parts: `damhead_store` (body + interior), `sign_panel` (fascia board), `solid-colonly` (collision).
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

# Footprint & heights (metres, game axes: x east, y up, z south/front)
W = 10.0          # x in [-5.0, +5.0]
D = 8.0           # z in [-4.0, +4.0]
T = 0.30          # outer gritstone wall thickness
INNER = 0.16      # interior partition thickness
EAVE_Y = 3.60     # outer wall top / eave height
CEIL_Y = 3.30     # interior ceiling underside
RIDGE_Y = 5.90    # pitched slate roof ridge height
FLOOR_Y = 0.04    # finished floor top (flush bevelled threshold)
AWN_DEPTH = 1.40  # front timber awning projection (+Z)


def to_bl(x, y, z):
    """Game (x, y, z) -> Blender (x, -z, y)."""
    return (x, -z, y)


def size_bl(sx, sy, sz):
    """Game box size (sx, sy, sz) -> Blender (sx, sz, sy)."""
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
        """Axis-aligned solid wall with rectangular openings: gaps=(mid, width, sill, head)."""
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
        """Gable triangle extruded along X from x_center - thick_x/2 to +thick_x/2."""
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
        """Roof slab spanning X in [x0, x1] sloping from (z_low, y_low) to (z_high, y_high)."""
        dz = z_high - z_low
        dy = y_high - y_low
        length = math.hypot(dz, dy)
        # Normal pointing upward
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
        "stone": oc.mat("stone", "#9c9484", rough=0.88),
        "plinth": oc.mat("plinth", "#6e685e", rough=0.90),
        "trim": oc.mat("trim", "#d8d1be", rough=0.80),
        "slate": oc.mat("slate", "#454b52", rough=0.82),
        "green_wood": oc.mat("green_wood", "#2e4b3c", rough=0.68),
        "cream": oc.mat("cream", "#dfd8c6", rough=0.85),
        "floor": oc.mat("floor", "#7d6850", rough=0.78),
        "wood_dark": oc.mat("wood_dark", "#5a4230", rough=0.75),
        "glass": oc.mat("glass", "#334857", rough=0.18),
        "metal": oc.mat("metal", "#5a626a", rough=0.50),
        "fridge": oc.mat("fridge", "#cfd4d6", rough=0.40),
        "crate": oc.mat("crate", "#a37b4f", rough=0.85),
        "clay": oc.mat("clay", "#9e533c", rough=0.80),
        "led_amber": oc.mat("led_amber", "#e0a238", rough=0.30),
        "solar": oc.mat("solar", "#222c3a", rough=0.30),
        "lamp": oc.mat("lamp", "#f0ece0", rough=0.30),
        "chalk": oc.mat("chalk", "#2a2e32", rough=0.90),
    }

    b = Builder("damhead_store")
    hw, hd = W / 2.0, D / 2.0  # 5.0, 4.0

    # --- 1. Footing skirt (below grade for slope tolerance) and floor slab ---
    b.box((0.0, -0.25, 0.0), (W + 0.08, 0.50, D + 0.08), m["plinth"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["floor"], solid=True)
    # Ceiling slab sealing attic from interior view
    b.box((0.0, CEIL_Y + 0.06, 0.0), (W - 0.24, 0.12, D - 0.24), m["cream"], solid=True)

    # --- 2. Outer gritstone walls ---
    # Front (+Z, z_mid = +3.85): door (-1.80, w=1.40, 0..2.30), display win (-3.65, w=1.80, 0.75..2.45),
    # ice-cream hatch (+2.60, w=2.20, 1.00..2.15)
    front_gaps = [
        (-3.65, 1.80, 0.75, 2.45),
        (-1.80, 1.40, 0.00, 2.30),
        (+2.60, 2.20, 1.00, 2.15),
    ]
    b.wall("x", hd - T / 2.0, -hw, hw, EAVE_Y, m["stone"], gaps=front_gaps)

    # Rear (-Z, z_mid = -3.85): delivery door (+0.80, w=1.10, 0..2.20), stockroom window (-2.60, w=1.60, 1.10..2.30)
    rear_gaps = [
        (-2.60, 1.60, 1.10, 2.30),
        (+0.80, 1.10, 0.00, 2.20),
    ]
    b.wall("x", -hd + T / 2.0, -hw, hw, EAVE_Y, m["stone"], gaps=rear_gaps)

    # Side walls (-X and +X)
    b.wall("z", -hw + T / 2.0, -hd + T, hd - T, EAVE_Y, m["stone"])
    b.wall("z", +hw - T / 2.0, -hd + T, hd - T, EAVE_Y, m["stone"])

    # Exterior dark stone plinth (proud by 0.04 m, broken cleanly at doors)
    # Front plinth segments: [-5.04..-2.52] and [-1.08..+5.04]
    b.box((-3.78, 0.30, hd + 0.02), (2.52, 0.60, 0.04), m["plinth"])
    b.box((+1.98, 0.30, hd + 0.02), (6.12, 0.60, 0.04), m["plinth"])
    # Rear plinth segments: [-5.04..+0.23] and [+1.37..+5.04]
    b.box((-2.405, 0.30, -hd - 0.02), (5.27, 0.60, 0.04), m["plinth"])
    b.box((+3.205, 0.30, -hd - 0.02), (3.67, 0.60, 0.04), m["plinth"])
    # Side plinths
    b.box((-hw - 0.02, 0.30, 0.0), (0.04, 0.60, D + 0.08), m["plinth"])
    b.box((+hw + 0.02, 0.30, 0.0), (0.04, 0.60, D + 0.08), m["plinth"])

    # --- 3. Glazing, sills, door surrounds, and open ice-cream hatch ---
    # Front display window (-3.65): stone sill, timber frame, glass pane
    b.box((-3.65, 0.71, hd + 0.04), (1.96, 0.08, 0.14), m["trim"], solid=True)
    b.box((-3.65, 2.49, hd + 0.02), (1.96, 0.08, 0.10), m["trim"])
    b.box((-3.65, 1.60, hd - 0.15), (1.76, 1.66, 0.05), m["glass"], solid=True)
    # Window vertical mullion
    b.box((-3.65, 1.60, hd - 0.12), (0.06, 1.68, 0.08), m["green_wood"])

    # Front door surround (-1.80, open doorway)
    b.box((-2.53, 1.15, hd + 0.03), (0.08, 2.30, 0.10), m["green_wood"])
    b.box((-1.07, 1.15, hd + 0.03), (0.08, 2.30, 0.10), m["green_wood"])
    b.box((-1.80, 2.35, hd + 0.03), (1.62, 0.10, 0.12), m["green_wood"])
    # Flush threshold sill strip
    b.box((-1.80, 0.02, hd - 0.05), (1.42, 0.04, 0.36), m["plinth"], solid=True)

    # Ice-cream serving hatch (+2.60, open 2.20 x 1.15 m): projecting counter shelf & raised top shutter
    b.box((+2.60, 0.99, hd + 0.14), (2.36, 0.06, 0.44), m["wood_dark"], solid=True)
    # Two brackets supporting the counter shelf
    for bx in (+1.68, +3.52):
        b.box((bx, 0.84, hd + 0.16), (0.08, 0.24, 0.26), m["green_wood"], solid=True)
    # Hatch jamb trim & raised awning shutter leaf above head
    b.box((+1.46, 1.58, hd + 0.03), (0.08, 1.18, 0.10), m["green_wood"])
    b.box((+3.74, 1.58, hd + 0.03), (0.08, 1.18, 0.10), m["green_wood"])
    b.box((+2.60, 2.20, hd + 0.06), (2.36, 0.10, 0.16), m["green_wood"])
    # Small menu chalkboard mounted flush-proud beside the hatch (+4.35)
    b.box((+4.35, 1.55, hd + 0.03), (0.76, 1.00, 0.05), m["green_wood"])
    b.box((+4.35, 1.55, hd + 0.06), (0.64, 0.88, 0.04), m["chalk"])

    # Rear delivery door surround & rear window
    b.box((+0.80, 2.25, -hd - 0.02), (1.28, 0.10, 0.10), m["trim"])
    b.box((+0.80, 0.02, -hd + 0.05), (1.12, 0.04, 0.36), m["plinth"], solid=True)
    b.box((-2.60, 1.06, -hd - 0.04), (1.76, 0.08, 0.14), m["trim"])
    b.box((-2.60, 1.70, -hd + 0.15), (1.56, 1.16, 0.05), m["glass"], solid=True)

    # --- 4. Gable triangles, pitched slate roof, and west stone chimney ---
    b.wedge_x(-hw + T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["stone"], solid=True)
    b.wedge_x(+hw - T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["stone"], solid=True)
    # Two pitched slate roof planes with 0.35 m eaves & gable overhangs
    ov_x = 0.35
    ov_z = 0.35
    slope = (RIDGE_Y - EAVE_Y) / hd  # 2.30 / 4.0 = 0.575
    eave_outer_y = EAVE_Y - slope * ov_z
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, -(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["slate"], solid=True)
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, +(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["slate"], solid=True)
    # Ridge cap beam sealing the apex
    b.box((0.0, RIDGE_Y + 0.11, 0.0), (W + 2 * ov_x + 0.04, 0.14, 0.24), m["slate"], solid=True)

    # West stone chimney stack rising cleanly through the west gable
    b.box((-4.52, 5.20, -0.20), (0.86, 3.00, 0.86), m["stone"], solid=True)
    b.box((-4.52, 6.76, -0.20), (0.98, 0.12, 0.98), m["trim"], solid=True)
    for cz in (-0.38, -0.02):
        b.box((-4.52, 7.00, cz), (0.24, 0.38, 0.24), m["clay"])

    # --- 5. Front heritage-green timber awning canopy ---
    awn_front_z = hd + AWN_DEPTH  # +5.40
    # Three grounded square posts (x = -4.60, 0.00, +4.60)
    for px in (-4.60, 0.00, +4.60):
        b.box((px, 1.35, awn_front_z - 0.08), (0.14, 2.70, 0.14), m["green_wood"], solid=True)
        # Plinth shoe at post base
        b.box((px, 0.08, awn_front_z - 0.08), (0.20, 0.16, 0.20), m["plinth"], solid=True)
    # Front timber header beam
    b.box((0.0, 2.68, awn_front_z - 0.08), (9.50, 0.16, 0.16), m["green_wood"], solid=True)
    # Sloped slate awning roof from wall (y = 2.94, z = 4.00) down to front (y = 2.74, z = 5.46)
    b.sloped_slab_z(-4.82, +4.82, awn_front_z + 0.06, 2.74, hd, 2.94, 0.09, m["slate"], solid=True)

    # --- 6. Separate sign_panel part above awning (cleanly between 3.03 awning top and 3.53 eave soffit) ---
    sign_part = oc.Part("sign_panel")
    # Frame backing + face panel at z = +4.06..+4.14 (proud of wall, zero flicker, clear of eave)
    sign_part.box(to_bl(0.0, 3.26, hd + 0.05), size_bl(5.80, 0.44, 0.06), m["green_wood"])
    sign_part.box(to_bl(0.0, 3.26, hd + 0.09), size_bl(5.60, 0.34, 0.04), m["cream"])

    # --- 7. Walkable interior: partition, shelving, gondola, L-counter, chiller, crates ---
    # Interior partition at z = -1.60 with 1.20 x 2.20 m open door at x = -0.60
    b.wall("x", -1.60, -hw + T, hw - T, CEIL_Y, m["cream"], gaps=[(-0.60, 1.20, 0.04, 2.24)], thick=INNER, bottom=FLOOR_Y)

    # West grocery wall shelving (grounded on FLOOR_Y = 0.04)
    b.box((-4.42, FLOOR_Y + 0.92, +1.00), (0.48, 1.84, 3.60), m["wood_dark"], solid=True)
    # Central island gondola (clear aisles >= 1.50 m all around)
    b.box((-1.60, FLOOR_Y + 0.68, +1.00), (0.86, 1.36, 2.30), m["wood_dark"], solid=True)
    b.box((-1.60, FLOOR_Y + 1.38, +1.00), (0.90, 0.05, 2.34), m["trim"])

    # East L-shaped service & scoop counter
    # North-south return facing shop floor (x = +1.45, z = +0.50..+3.35)
    b.box((+1.45, FLOOR_Y + 0.46, +1.92), (0.62, 0.92, 2.86), m["green_wood"], solid=True)
    b.box((+1.45, FLOOR_Y + 0.94, +1.92), (0.68, 0.05, 2.92), m["trim"], solid=True)
    # East-west rear return closing the counter corner (x = +1.76..+3.60, z = +0.50)
    b.box((+2.68, FLOOR_Y + 0.46, +0.50), (1.84, 0.92, 0.60), m["green_wood"], solid=True)
    b.box((+2.68, FLOOR_Y + 0.94, +0.50), (1.88, 0.05, 0.66), m["trim"], solid=True)
    # Ice-cream dipping chest directly behind the +Z hatch
    b.box((+2.60, FLOOR_Y + 0.45, +3.18), (1.90, 0.90, 0.72), m["fridge"], solid=True)
    b.box((+2.60, FLOOR_Y + 0.96, +3.18), (1.86, 0.14, 0.66), m["glass"])

    # Tall chilled drinks fridge against east wall (x = +4.28, z = -0.55)
    b.box((+4.28, FLOOR_Y + 1.00, -0.55), (0.76, 2.00, 1.10), m["fridge"], solid=True)
    b.box((+3.88, FLOOR_Y + 1.05, -0.55), (0.05, 1.56, 0.92), m["glass"])

    # Rear stockroom fixtures (z in [-3.70..-1.68]): crate rack west, chest chiller east, 2 delivery crates
    b.box((-4.34, FLOOR_Y + 0.85, -2.68), (0.62, 1.70, 1.80), m["wood_dark"], solid=True)
    b.box((+4.18, FLOOR_Y + 0.48, -2.68), (0.86, 0.96, 1.50), m["fridge"], solid=True)
    b.box((-2.40, FLOOR_Y + 0.30, -3.10), (0.64, 0.60, 0.64), m["crate"], solid=True)
    b.box((-1.68, FLOOR_Y + 0.30, -3.12), (0.64, 0.60, 0.64), m["crate"], solid=True)

    # Interior ceiling light battens (y = 3.24)
    for lx in (-2.20, +2.20):
        b.box((lx, CEIL_Y - 0.05, +1.00), (1.30, 0.08, 0.22), m["lamp"])
    b.box((0.00, CEIL_Y - 0.05, -2.68), (1.30, 0.08, 0.22), m["lamp"])

    # --- 8. Exterior bench under west window & 2030 solar parcel locker on west gable ---
    # Painted timber bench (grounded at y = 0.00)
    b.box((-3.65, 0.44, hd + 0.44), (1.60, 0.06, 0.44), m["wood_dark"], solid=True)
    b.box((-3.65, 0.72, hd + 0.24), (1.60, 0.32, 0.06), m["wood_dark"], solid=True)
    for blx in (-4.32, -2.98):
        b.box((blx, 0.22, hd + 0.44), (0.08, 0.44, 0.40), m["green_wood"], solid=True)

    # 2030 One Note Different: solar-topped community parcel locker against west wall (x = -5.26, z = +1.80)
    b.box((-5.26, 0.68, +1.80), (0.48, 1.36, 0.64), m["metal"], solid=True)
    b.box((-5.51, 1.05, +1.80), (0.04, 0.24, 0.36), m["led_amber"])
    b.box((-5.26, 1.39, +1.80), (0.50, 0.06, 0.66), m["solar"], solid=True)

    notes = (
        "Tanner's Provisions & Scoops (Damhead Upper Street): 10.0 x 8.0 m gritstone corner grocer "
        "with 1.40 m front awning, 1.40 x 2.30 m step-free Upper Street door, 2.20 x 1.15 m open "
        "ice-cream hatch, 1.10 x 2.20 m flush rear delivery door, walkable shop floor and rear "
        "stockroom, west-window bench, and 2030 solar parcel locker. Origin on ground at centre; "
        "+Z front. Separate sign_panel part; solid-colonly collision."
    )
    record = oc.export("damhead_store", [b.seen, sign_part, b.solid], notes=notes)
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT damhead_store:", rec["size_m"], "tris:", rec.get("triangles"))
