"""Standing List Round 2: Damhead Lakeside Tavern (`damhead_tavern`).

Design sheet: staging/gemini/design_damhead_tavern.md
11.0 x 9.0 m working-locals Midwest lakeside tavern & fish-fry joint (+Z front):
  * Dressed limestone lower walls + dark weathered board-and-batten cedar siding, charcoal
    standing-seam metal gable roof (ridge 6.10 m), west stone fireplace chimney (6.95 m), and
    1.60 m covered timber front porch with illuminated blank `sign_panel` fascia.
  * Step-free flush entry (y = 0.04 m) via open 1.40 x 2.30 m front door (+Z) and 1.10 x 2.20 m
    rear keg-delivery door (-Z).
  * Walkable interior: mahogany L-shaped tavern bar with brass foot rail, triple chrome tap tower,
    backlit bottle back-bar & 6 grounded wooden stools; green-felt pool table under a hanging
    billiard lamp; 3 east fish-fry timber dining booths; lighted floor jukebox; and front porch benches.

Run with Blender (exports mods/base/models/damhead_tavern.glb and art/data/damhead_tavern.json).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "art", "lib"))
sys.dont_write_bytecode = True
import bmesh
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#969084",
    "cedar": "#4f3a29",
    "tavern_red": "#6d2420",
    "trim_cream": "#e8e0ce",
    "roof_metal": "#383e45",
    "concrete": "#a6a197",
    "wood_floor": "#5e4128",
    "mahogany": "#542c1a",
    "booth_wood": "#6b472b",
    "booth_vinyl": "#7a2c26",
    "felt_green": "#2c6a43",
    "brass": "#c9a03d",
    "chrome": "#b0b8bf",
    "glass_warm": "#d9b468",
    "lamp_green": "#2b6e44",
    "lamp_warm": "#ffeb9e",
    "jukebox_glow": "#e88b3a",
    "plaster": "#e3dbc9",
    "iron": "#25282c",
    "sign_panel": "#f0ece0",
}

W = 11.00
D = 9.00
HW, HD = W / 2.0, D / 2.0       # x = -5.5..+5.5, z = -4.5..+4.5
T = 0.30
FLOOR_Y = 0.04
EAVES_Y = 3.70
RIDGE_Y = 6.10
PORCH_D = 1.60                   # z = +4.50..+6.10


def add_prism_z(part, x0, x1, pts_yz, mat):
    """Extrude a 2D polygon [(z, y), ...] along X from x0 to x1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((x0, py, pz))) for (pz, py) in pts_yz]
    v1 = [part._v(*bl((x1, py, pz))) for (pz, py) in pts_yz]
    created = [part.bm.faces.new(v0), part.bm.faces.new(list(reversed(v1)))]
    n = len(pts_yz)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def build():
    oc.reset()
    shiny = ("glass_warm", "brass", "chrome", "lamp_warm", "jukebox_glow")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_tavern")
    b.first = m["cedar"]

    # --- 1. Footing Skirt, Step-Free Slab, Front Porch & Ceiling ---
    b.box((0.0, -0.225, 0.80), (W + 0.16, 0.45, D + PORCH_D + 0.16), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, HD + PORCH_D / 2.0), (W + 0.12, FLOOR_Y, PORCH_D + 0.12), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.20, FLOOR_Y, D - 0.20), m["wood_floor"], solid=True)
    b.box((0.0, 3.58, 0.0), (W - 0.30, 0.12, D - 0.30), m["plaster"], solid=True)
    # Exposed ceiling tie-beams across tavern interior
    for bx in (-3.20, 0.0, 3.20):
        b.box((bx, 3.44, 0.0), (0.18, 0.20, D - 0.60), m["mahogany"])

    # --- 2. Outer Walls (Limestone Wainscot y=0..1.25 + Board-and-Batten Cedar y=1.25..3.70) ---
    # South front wall (+Z, z = +4.50): open door (-1.60, 1.40 x 2.30 m) + flanking warm tavern windows
    front_gaps = [
        (-3.80, 1.80, 1.25, 2.55),
        (-1.60, 1.40, 0.00, 2.30),
        (1.60, 2.20, 1.25, 2.55),
        (4.10, 1.40, 1.25, 2.55),
    ]
    b.wall("x", HD - T / 2.0, -HW, HW, 1.25, m["limestone"], gaps=[(-1.60, 1.40, 0.00, 1.25)], thick=T, bottom=0.0)
    b.wall("x", HD - T / 2.0, -HW, HW, EAVES_Y, m["cedar"], gaps=front_gaps, thick=T, bottom=1.25)
    for wx, ww in ((-3.80, 1.80), (1.60, 2.20), (4.10, 1.40)):
        b.box((wx, 1.23, HD + 0.03), (ww + 0.18, 0.08, 0.14), m["limestone"])
        b.box((wx, 1.90, HD - T / 2.0), (ww - 0.04, 1.26, 0.05), m["glass_warm"], solid=True)
        b.box((wx, 1.90, HD - T / 2.0 + 0.03), (0.05, 1.26, 0.05), m["tavern_red"])
    # Open front timber door pinned inward + red door casing
    b.box((-1.60, 2.36, HD + 0.03), (1.64, 0.12, 0.10), m["tavern_red"])
    b.box((-2.25, 1.16, HD - T - 0.56), (0.06, 2.24, 1.10), m["tavern_red"], solid=True)

    # North rear wall (-Z, z = -4.50): rear keg-delivery door (+2.80, 1.10 x 2.20 m)
    b.wall("x", -HD + T / 2.0, -HW, HW, 1.25, m["limestone"], gaps=[(2.80, 1.10, 0.00, 1.25)], thick=T, bottom=0.0)
    b.wall("x", -HD + T / 2.0, -HW, HW, EAVES_Y, m["cedar"], gaps=[(2.80, 1.10, 1.25, 2.20)], thick=T, bottom=1.25)
    b.box((2.80, 2.26, -HD - 0.03), (1.32, 0.10, 0.10), m["tavern_red"])

    # West (-X) wall (solid around fireplace hearth) & East (+X) wall (3 booth windows)
    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, 1.25, m["limestone"], thick=T, bottom=0.0)
    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, EAVES_Y, m["cedar"], thick=T, bottom=1.25)

    east_win_zs = (-2.40, 0.00, 2.40)
    b.wall("z", HW - T / 2.0, -HD + T, HD - T, 1.25, m["limestone"], thick=T, bottom=0.0)
    b.wall("z", HW - T / 2.0, -HD + T, HD - T, EAVES_Y, m["cedar"],
           gaps=[(wz, 1.40, 1.25, 2.50) for wz in east_win_zs], thick=T, bottom=1.25)
    for wz in east_win_zs:
        b.box((HW + 0.03, 1.23, wz), (0.14, 0.08, 1.56), m["limestone"])
        b.box((HW - T / 2.0, 1.875, wz), (0.05, 1.22, 1.36), m["glass_warm"], solid=True)

    # --- 3. Pitched Standing-Seam Metal Gable Roof (ridge 6.10 m) & West Stone Chimney ---
    gable_pts = [(-HD, EAVES_Y), (HD, EAVES_Y), (0.0, RIDGE_Y)]
    add_prism_z(b.seen, -HW, -HW + T, gable_pts, m["cedar"])
    add_prism_z(b.solid, -HW, -HW + T, gable_pts, b.first)
    add_prism_z(b.seen, HW - T, HW, gable_pts, m["cedar"])
    add_prism_z(b.solid, HW - T, HW, gable_pts, b.first)

    slope = (RIDGE_Y - EAVES_Y) / HD
    ov_x, ov_z = 0.36, 0.36
    eave_out_y = EAVES_Y - slope * ov_z
    for side in (-1, 1):
        zo = side * (HD + ov_z)
        prof = [(zo, eave_out_y), (0.0, RIDGE_Y), (0.0, RIDGE_Y + 0.15), (zo, eave_out_y + 0.15)]
        if side < 0:
            prof = list(reversed(prof))
        add_prism_z(b.seen, -HW - ov_x, HW + ov_x, prof, m["roof_metal"])
        add_prism_z(b.solid, -HW - ov_x, HW + ov_x, prof, b.first)
    b.box((0.0, RIDGE_Y + 0.12, 0.0), (W + 2 * ov_x + 0.04, 0.14, 0.24), m["roof_metal"])
    # West stone fireplace chimney rising cleanly to y = 6.95 m
    b.box((-HW - 0.18, 3.45, 0.20), (0.86, 6.90, 1.28), m["limestone"], solid=True)
    b.box((-HW - 0.18, 6.94, 0.20), (0.98, 0.12, 1.40), m["limestone"])

    # --- 4. Covered Timber Front Porch (+Z, z = +4.50..+6.10), Illuminated Sign Fascia & Benches ---
    pz_front = HD + PORCH_D  # +6.10
    for px in (-5.20, -2.50, 0.10, 2.75, 5.20):
        b.box((px, 1.44, pz_front - 0.10), (0.16, 2.80, 0.16), m["cedar"], solid=True)
        b.box((px, 0.12, pz_front - 0.10), (0.24, 0.16, 0.24), m["limestone"])
    b.box((0.0, 2.84, pz_front - 0.10), (W + 0.10, 0.22, 0.18), m["tavern_red"], solid=True)
    porch_prof = [(HD, 3.44), (pz_front + 0.12, 2.94), (pz_front + 0.12, 3.04), (HD, 3.54)]
    add_prism_z(b.seen, -HW - 0.14, HW + 0.14, porch_prof, m["roof_metal"])
    add_prism_z(b.solid, -HW - 0.14, HW + 0.14, porch_prof, b.first)
    # Prominent blank tavern sign fascia mounted cleanly proud of porch eave (z = +6.26)
    b.box((0.0, 3.16, pz_front + 0.16), (5.56, 0.68, 0.10), m["tavern_red"])
    b.box((0.0, 3.16, pz_front + 0.22), (5.20, 0.52, 0.04), m["sign_panel"])
    for k in range(9):
        b.box((-2.40 + k * 0.60, 3.54, pz_front + 0.22), (0.10, 0.10, 0.08), m["lamp_warm"])
    # Two grounded wooden tavern benches under the front porch flanking the door
    for bx in (-3.80, 1.80):
        b.box((bx, 0.48, HD + 0.45), (1.65, 0.07, 0.44), m["booth_wood"], solid=True)
        b.box((bx, 0.78, HD + 0.24), (1.65, 0.34, 0.06), m["booth_wood"], solid=True)
        for lx in (bx - 0.68, bx + 0.68):
            b.box((lx, 0.24, HD + 0.45), (0.08, 0.48, 0.40), m["iron"], solid=True)

    # --- 5. Walkable Tavern Interior: Mahogany Bar, Pool Table, 3 East Booths, Jukebox ---
    # L-shaped mahogany tavern bar in NW corner (x = -4.60..-0.40, z = -2.20)
    b.box((-2.50, FLOOR_Y + 0.52, -2.20), (4.20, 1.04, 0.64), m["mahogany"], solid=True)
    b.box((-2.50, FLOOR_Y + 1.06, -2.20), (4.30, 0.06, 0.74), m["booth_wood"])
    b.box((-0.68, FLOOR_Y + 0.52, -3.20), (0.64, 1.04, 1.60), m["mahogany"], solid=True)
    # Brass foot rail, chrome triple tap tower, and backlit back-bar shelf against north wall
    b.box((-2.50, FLOOR_Y + 0.18, -1.78), (4.10, 0.05, 0.05), m["brass"])
    b.box((-2.40, FLOOR_Y + 1.32, -2.20), (0.32, 0.46, 0.14), m["chrome"])
    b.box((-2.60, FLOOR_Y + 0.96, -3.96), (3.80, 1.92, 0.52), m["mahogany"], solid=True)
    b.box((-2.60, FLOOR_Y + 1.48, -3.68), (3.40, 0.68, 0.05), m["lamp_warm"])
    # 6 grounded wooden bar stools along front of bar
    for k in range(6):
        sx = -4.25 + k * 0.70
        b.seen.disc(bl((sx, FLOOR_Y + 0.72, -1.42)), 0.18, 0.06, m["booth_vinyl"], axis="z", sides=8)
        b.box((sx, FLOOR_Y + 0.36, -1.42), (0.08, 0.72, 0.08), m["mahogany"], solid=True)

    # Green-felt pool table in SW lounge (-2.40, +1.40) under hanging green billiard lamp
    b.box((-2.40, FLOOR_Y + 0.72, 1.40), (2.40, 0.18, 1.32), m["mahogany"], solid=True)
    b.box((-2.40, FLOOR_Y + 0.83, 1.40), (2.16, 0.05, 1.08), m["felt_green"])
    for lx in (-3.40, -1.40):
        for lz in (0.90, 1.90):
            b.box((lx, FLOOR_Y + 0.34, lz), (0.14, 0.68, 0.14), m["mahogany"], solid=True)
    # Hanging billiard lamp on two solid iron drop rods from ceiling (y = 3.52 down to 2.15)
    for rx in (-2.95, -1.85):
        b.box((rx, 2.84, 1.40), (0.04, 1.38, 0.04), m["iron"])
        b.seen.disc(bl((rx, 2.12, 1.40)), 0.24, 0.18, m["lamp_green"], axis="z", sides=8)
    b.box((-2.40, 2.24, 1.40), (1.30, 0.05, 0.05), m["brass"])

    # Three fish-fry timber dining booths along east wall (z = -2.40, 0.00, +2.40)
    for bz in (-2.40, 0.00, 2.40):
        b.box((3.95, FLOOR_Y + 0.74, bz), (1.50, 0.07, 0.80), m["booth_wood"], solid=True)
        b.box((3.95, FLOOR_Y + 0.36, bz), (0.14, 0.72, 0.14), m["iron"], solid=True)
        for side in (-1, 1):
            b.box((3.95, FLOOR_Y + 0.44, bz + side * 0.74), (1.50, 0.12, 0.46), m["booth_vinyl"], solid=True)
            b.box((3.95, FLOOR_Y + 0.78, bz + side * 0.94), (1.50, 0.64, 0.10), m["booth_wood"], solid=True)

    # Classic lighted floor jukebox against north wall (+1.10, -3.86)
    b.box((1.10, FLOOR_Y + 0.76, -3.86), (0.86, 1.52, 0.62), m["mahogany"], solid=True)
    b.box((1.10, FLOOR_Y + 0.88, -3.53), (0.68, 1.06, 0.05), m["jukebox_glow"])

    notes = (
        "Damhead Lakeside Tavern (`damhead_tavern`, 11.0 x 9.0 m + 1.60 m covered front porch, "
        "+Z front): rough limestone wainscot, dark cedar board-and-batten siding, charcoal standing-seam "
        "metal gable roof (6.10 m ridge), west stone chimney (6.95 m), step-free 1.40 x 2.30 m front "
        "door & 1.10 x 2.20 m rear keg door, illuminated front fascia `sign_panel`, porch benches, "
        "walkable mahogany bar with 6 stools & tap tower, green-felt pool table under hanging billiard "
        "lamp, 3 east fish-fry booths, and lighted floor jukebox. `solid-colonly` covers walls, roof, "
        "and fixtures."
    )
    record = oc.export("damhead_tavern", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT damhead_tavern:", rec["size_m"], "tris:", rec.get("triangles"))
