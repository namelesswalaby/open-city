"""Standing List Round 2: Stanehollow Post Office & Township Annex (`stanehollow_post_office`).

Design sheet: staging/gemini/design_stanehollow_post_office.md
Compact 8.0 x 7.0 m rural Midwest fourth-class post office & township notice annex (+Z front):
  * Fieldstone wainscot + white clapboard walls, dark weathered shingle gable roof (ridge 5.20 m),
    1.50 m covered front porch on 4 white square posts with angled flagpole & blank fascia `sign_panel`.
  * Completely step-free flush entry (y = 0.04 m floor) through front customer door (1.20 x 2.25 m)
    and rear mail-van loading door (1.10 x 2.15 m) under a short rear rain hood.
  * Walkable interior: west wall brass PO-box bank above a sorting ledge, clear public vestibule,
    L-shaped timber/brass service counter with parcel scale & open pass-through, rear mail-sorting
    pigeonhole case, canvas mail hamper, and parcel shelf.
  * Front porch props: blue steel postal collection drop box and glazed township notice board
    (`sign_panel`).

Run with Blender (exports mods/base/models/stanehollow_post_office.glb and art/data/stanehollow_post_office.json).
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
    "fieldstone": "#8e897e",
    "clapboard": "#eceae0",
    "white_trim": "#f4f2eb",
    "navy_trim": "#243b55",
    "shingle": "#44494f",
    "porch_roof": "#555c63",
    "concrete": "#a8a49b",
    "wood_floor": "#7a5b3c",
    "plaster": "#ebe6d8",
    "oak_counter": "#755436",
    "brass": "#c6a14a",
    "dropbox_blue": "#255387",
    "canvas_hamper": "#b8ad94",
    "steel": "#7d858d",
    "glass": "#384f60",
    "lamp": "#fff0b8",
    "sign_panel": "#f0ece0",
}

W = 8.00
D = 7.00
HW, HD = W / 2.0, D / 2.0       # x = -4..+4, z = -3.5..+3.5
T = 0.28
FLOOR_Y = 0.04
EAVES_Y = 3.35
RIDGE_Y = 5.20
PORCH_D = 1.50                   # z = +3.50..+5.00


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
    shiny = ("glass", "brass", "steel", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("stanehollow_post_office")
    b.first = m["clapboard"]

    # --- 1. Footing Skirt, Step-Free Slab, Front Porch Deck & Ceiling ---
    b.box((0.0, -0.225, 0.75), (W + 0.16, 0.45, D + PORCH_D + 0.16), m["fieldstone"], solid=True)
    # Continuous step-free concrete slab across front porch & threshold (y = 0.00..0.04 m)
    b.box((0.0, FLOOR_Y / 2.0, HD + PORCH_D / 2.0), (W + 0.10, FLOOR_Y, PORCH_D + 0.10), m["concrete"], solid=True)
    # Interior warm wood floor flush at y = 0.04 m
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.18, FLOOR_Y, D - 0.18), m["wood_floor"], solid=True)
    # Interior flat plaster ceiling (y = 3.22..3.34 m)
    b.box((0.0, 3.28, 0.0), (W - 0.28, 0.12, D - 0.28), m["plaster"], solid=True)

    # --- 2. Outer Walls (Fieldstone Wainscot y=0..1.05 + White Clapboard y=1.05..3.35) ---
    # South front wall (+Z, z = +3.50): open door (-0.80, 1.20 x 2.25 m) + west window (-2.70)
    front_gaps = [
        (-2.70, 1.40, 1.05, 2.30),
        (-0.80, 1.20, 0.00, 2.25),
    ]
    b.wall("x", HD - T / 2.0, -HW, HW, 1.05, m["fieldstone"], gaps=[(-0.80, 1.20, 0.00, 1.05)], thick=T, bottom=0.0)
    b.wall("x", HD - T / 2.0, -HW, HW, EAVES_Y, m["clapboard"], gaps=front_gaps, thick=T, bottom=1.05)
    # Front window frame & glass + open navy front door leaf pinned inward
    b.box((-2.70, 1.03, HD + 0.03), (1.56, 0.08, 0.12), m["white_trim"])
    b.box((-2.70, 1.675, HD - T / 2.0), (1.36, 1.22, 0.05), m["glass"], solid=True)
    b.box((-2.70, 1.675, HD - T / 2.0 + 0.03), (0.05, 1.22, 0.05), m["white_trim"])
    b.box((-0.80, 2.31, HD + 0.03), (1.42, 0.10, 0.10), m["navy_trim"])
    b.box((-1.36, 1.12, HD - T - 0.48), (0.06, 2.18, 0.94), m["navy_trim"], solid=True)

    # North rear wall (-Z, z = -3.50): open mail-van loading door (+1.40, 1.10 x 2.15 m) + rear window (-1.80)
    rear_gaps = [
        (-1.80, 1.40, 1.15, 2.25),
        (1.40, 1.10, 0.00, 2.15),
    ]
    b.wall("x", -HD + T / 2.0, -HW, HW, 1.05, m["fieldstone"], gaps=[(1.40, 1.10, 0.00, 1.05)], thick=T, bottom=0.0)
    b.wall("x", -HD + T / 2.0, -HW, HW, EAVES_Y, m["clapboard"], gaps=rear_gaps, thick=T, bottom=1.05)
    b.box((-1.80, 1.13, -HD - 0.03), (1.56, 0.08, 0.12), m["white_trim"])
    b.box((-1.80, 1.70, -HD + T / 2.0), (1.36, 1.06, 0.05), m["glass"], solid=True)
    b.box((1.40, 2.22, -HD - 0.03), (1.30, 0.10, 0.10), m["navy_trim"])
    # Short rear mail-van rain hood over loading door
    b.box((1.40, 2.40, -HD - 0.45), (1.60, 0.10, 0.90), m["porch_roof"])

    # West (-X) and East (+X) walls with side windows
    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, 1.05, m["fieldstone"], thick=T, bottom=0.0)
    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, EAVES_Y, m["clapboard"],
           gaps=[(-1.80, 1.30, 1.15, 2.25)], thick=T, bottom=1.05)
    b.box((-HW + T / 2.0, 1.70, -1.80), (0.05, 1.06, 1.26), m["glass"], solid=True)
    b.box((-HW - 0.03, 1.13, -1.80), (0.12, 0.08, 1.44), m["white_trim"])

    b.wall("z", HW - T / 2.0, -HD + T, HD - T, 1.05, m["fieldstone"], thick=T, bottom=0.0)
    b.wall("z", HW - T / 2.0, -HD + T, HD - T, EAVES_Y, m["clapboard"],
           gaps=[(0.40, 1.40, 1.15, 2.25)], thick=T, bottom=1.05)
    b.box((HW - T / 2.0, 1.70, 0.40), (0.05, 1.06, 1.36), m["glass"], solid=True)
    b.box((HW + 0.03, 1.13, 0.40), (0.12, 0.08, 1.54), m["white_trim"])

    # White vertical corner boards & stone wainscot cap trim
    for cx in (-HW, HW):
        for cz in (-HD, HD):
            b.box((cx, EAVES_Y / 2.0, cz), (0.14, EAVES_Y, 0.14), m["white_trim"])

    # --- 3. Pitched Shingle Gable Roof (East-West Ridge at y = 5.20 m) ---
    gable_pts = [(-HD, EAVES_Y), (HD, EAVES_Y), (0.0, RIDGE_Y)]
    add_prism_z(b.seen, -HW, -HW + T, gable_pts, m["clapboard"])
    add_prism_z(b.solid, -HW, -HW + T, gable_pts, b.first)
    add_prism_z(b.seen, HW - T, HW, gable_pts, m["clapboard"])
    add_prism_z(b.solid, HW - T, HW, gable_pts, b.first)

    slope = (RIDGE_Y - EAVES_Y) / HD
    ov_x, ov_z = 0.34, 0.34
    eave_out_y = EAVES_Y - slope * ov_z
    for side in (-1, 1):
        zo = side * (HD + ov_z)
        prof = [(zo, eave_out_y), (0.0, RIDGE_Y), (0.0, RIDGE_Y + 0.15), (zo, eave_out_y + 0.15)]
        if side < 0:
            prof = list(reversed(prof))
        add_prism_z(b.seen, -HW - ov_x, HW + ov_x, prof, m["shingle"])
        add_prism_z(b.solid, -HW - ov_x, HW + ov_x, prof, b.first)
    b.box((0.0, RIDGE_Y + 0.12, 0.0), (W + 2 * ov_x + 0.04, 0.14, 0.24), m["shingle"])

    # --- 4. Covered Front Porch (+Z, z = +3.50..+5.00), Sign Fascia & Flagpole ---
    pz_front = HD + PORCH_D  # +5.00
    for px in (-3.75, -1.65, 1.65, 3.75):
        b.box((px, 1.38, pz_front - 0.10), (0.14, 2.68, 0.14), m["white_trim"], solid=True)
        b.box((px, 0.12, pz_front - 0.10), (0.20, 0.16, 0.20), m["fieldstone"])
    # Porch fascia header & sloped standing-seam porch roof (clear under main eaves)
    b.box((0.0, 2.74, pz_front - 0.10), (W + 0.10, 0.22, 0.16), m["navy_trim"], solid=True)
    porch_prof = [(HD, 3.16), (pz_front + 0.12, 2.82), (pz_front + 0.12, 2.92), (HD, 3.26)]
    add_prism_z(b.seen, -HW - 0.14, HW + 0.14, porch_prof, m["porch_roof"])
    add_prism_z(b.solid, -HW - 0.14, HW + 0.14, porch_prof, b.first)
    # Blank front fascia `sign_panel` (`4.40 x 0.44 m` mounted cleanly proud of the 5.12 porch eave!)
    b.box((0.0, 2.96, pz_front + 0.16), (4.68, 0.56, 0.08), m["navy_trim"])
    b.box((0.0, 2.96, pz_front + 0.21), (4.40, 0.44, 0.04), m["sign_panel"])
    # Short angled stainless flagpole bracket on west-front porch post
    b.beam((-3.75, 2.48, pz_front - 0.02), (-3.75, 3.62, pz_front + 0.92), 0.045, 0.045, m["steel"])
    # Warm porch ceiling light globe over front doorway
    b.seen.disc(bl((-0.80, 2.76, HD + 0.72)), 0.12, 0.14, m["lamp"], axis="z", sides=8)

    # --- 5. Exterior Porch Props: Blue Postal Drop Box & Glazed Township Notice Board ---
    # Classic blue steel postal collection drop box bolted on east front porch (+3.10, +4.40)
    dx, dz = 3.10, 4.40
    b.box((dx, 0.64, dz), (0.54, 1.18, 0.54), m["dropbox_blue"], solid=True)
    b.box((dx, 1.24, dz), (0.56, 0.10, 0.56), m["dropbox_blue"])
    b.box((dx, 1.02, dz + 0.28), (0.42, 0.14, 0.08), m["steel"])       # spring mail chute handle
    # Glazed township notice bulletin board on east front wall (+2.10, y=1.65, z=+3.54)
    b.box((2.10, 1.65, HD + 0.04), (1.62, 1.04, 0.07), m["navy_trim"])
    b.box((2.10, 1.65, HD + 0.085), (1.44, 0.88, 0.04), m["sign_panel"])

    # --- 6. Walkable Interior: Brass PO-Box Wall, Service Counter, Sorting Case & Hamper ---
    # West wall brass PO-box bank (x = -3.60, z = +1.15) above oak sorting ledge
    b.box((-3.52, FLOOR_Y + 0.42, 1.15), (0.40, 0.84, 2.70), m["oak_counter"], solid=True)
    b.box((-3.56, FLOOR_Y + 1.46, 1.15), (0.28, 1.24, 2.66), m["brass"], solid=True)
    for k in range(5):
        b.box((-3.40, FLOOR_Y + 1.46, 0.05 + k * 0.55), (0.04, 1.20, 0.04), m["navy_trim"])
    for ry in (1.20, 1.54, 1.88):
        b.box((-3.40, ry, 1.15), (0.04, 0.04, 2.62), m["navy_trim"])

    # L-shaped postal service counter (x = +0.55, z = -0.30..+2.90) with parcel scale & rear pass-through
    b.box((0.55, FLOOR_Y + 0.48, 1.30), (0.64, 0.96, 3.16), m["oak_counter"], solid=True)
    b.box((0.55, FLOOR_Y + 0.98, 1.30), (0.72, 0.06, 3.24), m["white_trim"])
    # Counter brass parcel scale & register screen
    b.box((0.52, FLOOR_Y + 1.08, 1.95), (0.36, 0.14, 0.36), m["steel"])
    b.box((0.56, FLOOR_Y + 1.18, 0.65), (0.28, 0.32, 0.34), m["navy_trim"])
    # Partial rear divider wall with 1.05 m open clerk walkway into sorting room
    b.box((-2.25, FLOOR_Y + 0.56, -0.50), (2.90, 1.12, 0.16), m["oak_counter"], solid=True)

    # Rear sorting room (-Z): pigeonhole mail-sorting case against north wall + canvas hamper + parcel shelf
    b.box((-1.80, FLOOR_Y + 0.96, -2.96), (2.40, 1.92, 0.52), m["oak_counter"], solid=True)
    b.box((-1.80, FLOOR_Y + 1.36, -2.68), (2.28, 1.04, 0.05), m["plaster"])
    # Rolling canvas mail hamper grounded near rear loading door
    b.box((2.65, FLOOR_Y + 0.44, -2.10), (0.86, 0.80, 0.64), m["canvas_hamper"], solid=True)
    b.box((2.65, FLOOR_Y + 0.86, -2.10), (0.90, 0.06, 0.68), m["steel"])
    # Parcel pickup shelf against east workroom wall
    b.box((3.44, FLOOR_Y + 0.90, -1.60), (0.56, 1.80, 2.20), m["oak_counter"], solid=True)
    # Two interior overhead ceiling light battens
    b.box((-1.40, 3.19, 1.20), (1.40, 0.08, 0.22), m["lamp"])
    b.box((1.60, 3.19, -1.40), (1.40, 0.08, 0.22), m["lamp"])

    notes = (
        "Stanehollow Rural Post Office & Township Annex (`stanehollow_post_office`, 8.0 x 7.0 m + "
        "1.50 m covered front porch, +Z front): fieldstone wainscot, white clapboard walls, weathered "
        "shingle gable roof (5.20 m ridge), step-free 1.20 x 2.25 m front door and 1.10 x 2.15 m rear "
        "mail-van loading door, walkable vestibule with brass PO-box bank, L-shaped oak service counter, "
        "rear sorting case & canvas hamper, blue postal collection drop box, glazed notice board "
        "(`sign_panel`), and front fascia `sign_panel`. `solid-colonly` covers walls, roof, and fixtures."
    )
    record = oc.export("stanehollow_post_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT stanehollow_post_office:", rec["size_m"], "tris:", rec.get("triangles"))
