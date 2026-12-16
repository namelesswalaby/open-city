"""Stanehollow Old Hole Garage — Sven Borg's 1908 Forge Shed (staging/gemini/design_stanehollow_garage.md).

An 11.0 x 9.0 m quarry-stone single-bay motor repair shed, tyre shop, parts office,
and front-east diesel + 2030 fast-charge island for Stanehollow.

Run with:
    /Applications/Blender.app/Contents/MacOS/Blender --background --python staging/gemini/stanehollow_garage.py
or, once landed in art/:
    python3 art/build.py stanehollow_garage

Conventions (art/lib/oc_build.py):
  * Metres, origin on the ground at building footprint centre (0, 0, 0), front faces +Z in Godot (-Y in Blender).
  * Flush grade entry across the 4.20 x 3.40 m open drive-in service bay, 1.20 x 2.25 m front office door,
    and 1.10 x 2.20 m rear yard door.
  * Separate named parts: `stanehollow_garage`, `sign_panel`, `solid-colonly`.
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

W = 11.0          # x in [-5.50, +5.50]
D = 9.0           # z in [-4.50, +4.50]
T = 0.34          # heavy Stanehollow quarry stone wall
INNER = 0.16      # internal blockwork partition
EAVE_Y = 3.90     # wall top / eave height
CEIL_Y = 3.60     # ceiling underside
RIDGE_Y = 5.40    # corrugated iron pitched ridge
FLOOR_Y = 0.04    # concrete floor top (flush threshold)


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
        "stone": oc.mat("stone", "#8c8e8a", rough=0.90),
        "plinth": oc.mat("plinth", "#5e605d", rough=0.92),
        "brick": oc.mat("brick", "#8a5244", rough=0.88),
        "trim": oc.mat("trim", "#c9c4b6", rough=0.82),
        "iron_roof": oc.mat("iron_roof", "#4a4f55", rough=0.72),
        "iron_dark": oc.mat("iron_dark", "#2c2f33", rough=0.58),
        "red_paint": oc.mat("red_paint", "#8f382e", rough=0.65),
        "cream": oc.mat("cream", "#e4dfd0", rough=0.82),
        "concrete": oc.mat("concrete", "#6b6d6c", rough=0.86),
        "concrete_dark": oc.mat("concrete_dark", "#4d504f", rough=0.88),
        "glass": oc.mat("glass", "#2e414f", rough=0.20),
        "wood": oc.mat("wood", "#6b4f38", rough=0.78),
        "crate": oc.mat("crate", "#9e774c", rough=0.85),
        "rubber": oc.mat("rubber", "#242527", rough=0.92),
        "drum": oc.mat("drum", "#3a566e", rough=0.60),
        "trolley": oc.mat("trolley", "#3d4854", rough=0.55),
        "screen_teal": oc.mat("screen_teal", "#34c2b8", rough=0.25),
        "lamp": oc.mat("lamp", "#f0ece0", rough=0.30),
    }

    b = Builder("stanehollow_garage")
    hw, hd = W / 2.0, D / 2.0  # 5.5, 4.5

    # --- 1. Footing skirt, concrete workshop floor, and ceiling slab ---
    b.box((0.0, -0.275, 0.0), (W + 0.08, 0.55, D + 0.08), m["plinth"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.12, FLOOR_Y, D - 0.12), m["concrete"], solid=True)
    # Recessed visual inspection-bay pad (flush at FLOOR_Y + 0.005, zero trip hazard)
    b.box((-2.20, FLOOR_Y + 0.005, 0.0), (2.40, 0.01, 5.40), m["concrete_dark"])
    # Interior ceiling slab
    b.box((0.0, CEIL_Y + 0.06, 0.0), (W - 0.28, 0.12, D - 0.28), m["cream"], solid=True)

    # --- 2. Heavy quarry-stone outer walls ---
    # Front (+Z, z_mid = +4.33): bay (-2.20, w=4.20, 0..3.40), office door (+2.20, w=1.20, 0..2.25),
    # office window (+4.10, w=1.80, 0.95..2.30)
    front_gaps = [
        (-2.20, 4.20, 0.00, 3.40),
        (+2.20, 1.20, 0.00, 2.25),
        (+4.10, 1.80, 0.95, 2.30),
    ]
    b.wall("x", hd - T / 2.0, -hw, hw, EAVE_Y, m["stone"], gaps=front_gaps)

    # Rear (-Z, z_mid = -4.33): clerestory window (-2.20, w=2.80, 2.10..3.10), yard door (+2.20, w=1.10, 0..2.20)
    rear_gaps = [
        (-2.20, 2.80, 2.10, 3.10),
        (+2.20, 1.10, 0.00, 2.20),
    ]
    b.wall("x", -hd + T / 2.0, -hw, hw, EAVE_Y, m["stone"], gaps=rear_gaps)

    # Side walls (-X and +X)
    b.wall("z", -hw + T / 2.0, -hd + T, hd - T, EAVE_Y, m["stone"])
    b.wall("z", +hw - T / 2.0, -hd + T, hd - T, EAVE_Y, m["stone"])

    # Dressed dark-stone plinth around exterior, broken cleanly at doors & bay
    # Front: [-5.54..-4.32], [-0.08..+1.58], [+2.82..+5.54]
    b.box((-4.93, 0.325, hd + 0.02), (1.22, 0.65, 0.04), m["plinth"])
    b.box((+0.75, 0.325, hd + 0.02), (1.66, 0.65, 0.04), m["plinth"])
    b.box((+4.18, 0.325, hd + 0.02), (2.72, 0.65, 0.04), m["plinth"])
    # Rear: [-5.54..+1.63], [+2.77..+5.54]
    b.box((-1.955, 0.325, -hd - 0.02), (7.17, 0.65, 0.04), m["plinth"])
    b.box((+4.155, 0.325, -hd - 0.02), (2.77, 0.65, 0.04), m["plinth"])
    # Sides
    b.box((-hw - 0.02, 0.325, 0.0), (0.04, 0.65, D + 0.08), m["plinth"])
    b.box((+hw + 0.02, 0.325, 0.0), (0.04, 0.65, D + 0.08), m["plinth"])

    # --- 3. Bay steel lintel, rolled shutter box, doors, glazing, and historic plaque ---
    # Bay steel lintel & rolled shutter drum (cleanly below 3.80 m roof overhang)
    b.box((-2.20, 3.44, hd + 0.03), (4.54, 0.10, 0.12), m["iron_dark"], solid=True)
    b.box((-2.20, 3.62, hd + 0.16), (4.46, 0.26, 0.28), m["iron_roof"], solid=True)
    # Bay steel jamb bumpers
    for jx in (-4.33, -0.07):
        b.box((jx, 1.70, hd + 0.02), (0.08, 3.40, 0.10), m["iron_dark"])
    # Historic 1908 Borg Forge cast-iron plaque beside west bay jamb
    b.box((-4.92, 1.65, hd + 0.03), (0.64, 0.42, 0.04), m["iron_dark"])

    # Front office door surround (+2.20, red-painted frame)
    b.box((+1.56, 1.125, hd + 0.03), (0.08, 2.25, 0.10), m["red_paint"])
    b.box((+2.84, 1.125, hd + 0.03), (0.08, 2.25, 0.10), m["red_paint"])
    b.box((+2.20, 2.30, hd + 0.03), (1.40, 0.10, 0.12), m["red_paint"])
    b.box((+2.20, 0.02, hd - 0.05), (1.22, 0.04, 0.40), m["plinth"], solid=True)

    # Front office window (+4.10)
    b.box((+4.10, 0.91, hd + 0.05), (1.96, 0.08, 0.16), m["trim"], solid=True)
    b.box((+4.10, 2.34, hd + 0.03), (1.96, 0.08, 0.10), m["trim"])
    b.box((+4.10, 1.625, hd - 0.17), (1.76, 1.31, 0.05), m["glass"], solid=True)
    b.box((+4.10, 1.625, hd - 0.13), (0.06, 1.33, 0.08), m["red_paint"])

    # Rear clerestory window & rear yard door
    b.box((-2.20, 2.06, -hd - 0.04), (2.96, 0.08, 0.12), m["trim"])
    b.box((-2.20, 2.60, -hd + 0.17), (2.76, 0.96, 0.05), m["glass"], solid=True)
    for mx in (-3.10, -1.30):
        b.box((mx, 2.60, -hd + 0.13), (0.06, 0.98, 0.08), m["iron_dark"])
    b.box((+2.20, 2.25, -hd - 0.02), (1.26, 0.10, 0.10), m["trim"])
    b.box((+2.20, 0.02, -hd + 0.05), (1.12, 0.04, 0.40), m["plinth"], solid=True)

    # --- 4. Gable ends, corrugated-iron pitched roof, and 1908 forge chimney ---
    b.wedge_x(-hw + T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["stone"], solid=True)
    b.wedge_x(+hw - T / 2.0, T, -hd, hd, EAVE_Y, RIDGE_Y, m["stone"], solid=True)
    ov_x, ov_z = 0.30, 0.30
    slope = (RIDGE_Y - EAVE_Y) / hd  # 1.50 / 4.50 = 0.3333
    eave_outer_y = EAVE_Y - slope * ov_z  # 3.80 m
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, -(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["iron_roof"], solid=True)
    b.sloped_slab_z(-hw - ov_x, hw + ov_x, +(hd + ov_z), eave_outer_y, 0.0, RIDGE_Y, 0.14, m["iron_roof"], solid=True)
    b.box((0.0, RIDGE_Y + 0.11, 0.0), (W + 2 * ov_x + 0.04, 0.12, 0.22), m["iron_dark"], solid=True)

    # West 1908 forge brick-and-stone flue rising cleanly out of west gable
    b.box((-5.04, 4.95, -0.30), (0.94, 2.40, 0.94), m["brick"], solid=True)
    b.box((-5.04, 6.20, -0.30), (1.06, 0.12, 1.06), m["trim"], solid=True)

    # --- 5. Separate sign_panel above east office front (y = 2.95..3.47, clear of 2.38 lintel and 3.85 eave) ---
    sign_part = oc.Part("sign_panel")
    sign_part.box(to_bl(+3.10, 3.21, hd + 0.05), size_bl(4.20, 0.52, 0.06), m["red_paint"])
    sign_part.box(to_bl(+3.10, 3.21, hd + 0.09), size_bl(4.02, 0.40, 0.04), m["cream"])

    # --- 6. Walkable interior: partition, workshop bay fixtures, parts office ---
    # Partition at x = +0.68 with 1.10 x 2.20 door at z = +0.80 and glazed viewing window at z = -1.60
    part_gaps = [
        (-1.60, 1.80, 1.05, 2.15),
        (+0.80, 1.10, 0.04, 2.24),
    ]
    b.wall("z", +0.68, -hd + T, hd - T, CEIL_Y, m["cream"], gaps=part_gaps, thick=INNER, bottom=FLOOR_Y)
    b.box((+0.68, 1.60, -1.60), (0.05, 1.06, 1.76), m["glass"], solid=True)

    # West repair bay fixtures (all grounded cleanly on FLOOR_Y = 0.04)
    # Heavy steel workbench along west wall
    b.box((-4.78, FLOOR_Y + 0.44, -0.20), (0.72, 0.88, 3.20), m["iron_dark"], solid=True)
    b.box((-4.78, FLOOR_Y + 0.91, -0.20), (0.76, 0.06, 3.26), m["wood"], solid=True)
    # Bench vice on north end of workbench
    b.box((-4.52, FLOOR_Y + 1.04, +0.90), (0.24, 0.20, 0.28), m["red_paint"])
    # Tall steel tool cabinet
    b.box((-4.78, FLOOR_Y + 0.90, -2.60), (0.64, 1.80, 1.04), m["red_paint"], solid=True)
    # Upright steel waste-oil drum
    b.box((-4.72, FLOOR_Y + 0.46, -3.65), (0.60, 0.92, 0.60), m["drum"], solid=True)
    # Two stacked heavy Borg pickup tyres near south-west wall
    b.box((-4.64, FLOOR_Y + 0.14, +2.85), (0.76, 0.28, 0.76), m["rubber"], solid=True)
    b.box((-4.62, FLOOR_Y + 0.42, +2.88), (0.76, 0.28, 0.76), m["rubber"], solid=True)

    # 2030 One Note Different: OBD-cloud diagnostic trolley in north-east corner of bay
    b.box((-0.12, FLOOR_Y + 0.44, -3.45), (0.66, 0.88, 0.56), m["trolley"], solid=True)
    b.box((-0.12, FLOOR_Y + 1.04, -3.55), (0.54, 0.34, 0.10), m["iron_dark"], solid=True)
    b.box((-0.12, FLOOR_Y + 1.04, -3.49), (0.46, 0.26, 0.04), m["screen_teal"])

    # East parts & reception office fixtures
    # Parts counter
    b.box((+3.30, FLOOR_Y + 0.48, -0.20), (2.40, 0.96, 0.68), m["wood"], solid=True)
    b.box((+3.30, FLOOR_Y + 0.99, -0.20), (2.46, 0.06, 0.74), m["trim"], solid=True)
    # Rear parts shelf
    b.box((+3.80, FLOOR_Y + 0.94, -3.82), (2.20, 1.88, 0.52), m["iron_dark"], solid=True)
    # Wooden waiting bench under front window
    b.box((+4.10, FLOOR_Y + 0.42, +3.72), (1.50, 0.06, 0.42), m["wood"], solid=True)
    for lx in (+3.46, +4.74):
        b.box((lx, FLOOR_Y + 0.21, +3.72), (0.08, 0.42, 0.38), m["iron_dark"], solid=True)
    # Delivery crate beside rear yard door
    b.box((+1.26, FLOOR_Y + 0.30, -3.65), (0.64, 0.60, 0.64), m["crate"], solid=True)

    # Ceiling strip lamps
    for lx, lz in ((-2.20, -1.50), (-2.20, +1.80), (+2.90, +0.20)):
        b.box((lx, CEIL_Y - 0.05, lz), (1.30, 0.08, 0.22), m["lamp"])

    # --- 7. Front-east roadside diesel pump + 2030 fast-charge island (clear of bay AND office door) ---
    isl_x, isl_z = +3.90, +6.10
    b.box((isl_x, 0.07, isl_z), (2.20, 0.14, 0.90), m["concrete"], solid=True)
    # Classic cream-and-red diesel pump (left on island)
    b.box((isl_x - 0.55, 0.14 + 0.72, isl_z), (0.64, 1.44, 0.44), m["cream"], solid=True)
    b.box((isl_x - 0.55, 0.14 + 1.32, isl_z), (0.68, 0.24, 0.48), m["red_paint"], solid=True)
    b.box((isl_x - 0.55, 0.14 + 0.94, isl_z + 0.23), (0.42, 0.28, 0.04), m["iron_dark"])
    # 2030 heavy-duty fast-charge pedestal (right on island)
    b.box((isl_x + 0.55, 0.14 + 0.78, isl_z), (0.42, 1.56, 0.34), m["trolley"], solid=True)
    b.box((isl_x + 0.55, 0.14 + 1.34, isl_z), (0.46, 0.08, 0.38), m["screen_teal"])
    b.box((isl_x + 0.55, 0.14 + 0.96, isl_z + 0.18), (0.28, 0.24, 0.04), m["screen_teal"])

    notes = (
        "Stanehollow Old Hole Garage (Sven Borg's 1908 forge shed): 11.0 x 9.0 m quarry-stone "
        "single-bay motor repair shed with 4.20 x 3.40 m open drive-in bay, 1.20 x 2.25 m flush "
        "parts-office door, 1.10 x 2.20 m flush rear yard door, west 1908 brick forge chimney, "
        "walkable workshop & parts office with 2030 OBD-cloud diagnostic trolley, and front-east "
        "diesel + fast-charge island. Origin on ground at centre; +Z front. Separate sign_panel; solid-colonly."
    )
    record = oc.export("stanehollow_garage", [b.seen, sign_part, b.solid], notes=notes)
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT stanehollow_garage:", rec["size_m"], "tris:", rec.get("triangles"))
