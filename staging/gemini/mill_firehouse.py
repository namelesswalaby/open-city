"""Standing List Round 2: Tolvermill Volunteer Fire & Rescue Barn (`mill_firehouse`).

Design sheet: staging/gemini/design_mill_firehouse.md
10.0 x 12.0 m single-bay rural Midwest volunteer firehouse & rescue hall (+Z front):
  * Painted white concrete-block walls with firehouse-red waist stripe and weathered brick corner
    pilasters, dark standing-seam metal gable roof (ridge 6.70 m), and NW hose-drying / siren tower
    with louvered wooden lantern and steel siren horn reaching 9.30 m.
  * Step-free concrete washdown apron and floor (y = 0.04 m), wide open 3.80 x 3.40 m apparatus
    bay door (+Z), open 1.20 x 2.25 m crew/meeting door (+Z), and 1.10 x 2.15 m rear hose-yard door.
  * Walkable interior: wide clear west apparatus bay with yellow wheel guides, steel turnout-gear
    locker rack (yellow helmets & bunker coats) and coiled red hose reel; east radio/meeting corner
    with VHF console desk, coffee counter, stacked folding tables, and county map board.
  * Exterior props: blank fascia `sign_panel` flanked by twin red beacon globes, plus front-west
    cast-iron red fire hydrant.

Run with Blender (exports mods/base/models/mill_firehouse.glb and art/data/mill_firehouse.json).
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
    "block_white": "#e6e4dc",
    "fire_red": "#b83028",
    "brick_trim": "#8f4638",
    "roof_metal": "#3e434a",
    "concrete": "#a39f96",
    "floor_bay": "#8b8982",
    "stripe_yellow": "#e3b534",
    "steel": "#7d858d",
    "steel_dark": "#2d3237",
    "gear_tan": "#b59656",
    "wood_desk": "#755234",
    "glass": "#384f60",
    "brass": "#c8a03c",
    "beacon_red": "#e3392d",
    "lamp": "#fff0b8",
    "louver_dark": "#33383e",
    "sign_panel": "#f0ece0",
}

W = 10.00
D = 12.00
HW, HD = W / 2.0, D / 2.0       # x = -5..+5, z = -6..+6
T = 0.30
FLOOR_Y = 0.04
EAVES_Y = 4.60
RIDGE_Y = 6.70


def add_prism_x(part, z0, z1, pts_xy, mat):
    """Extrude a 2D polygon [(x, y), ...] along Z from z0 to z1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((px, py, z0))) for (px, py) in pts_xy]
    v1 = [part._v(*bl((px, py, z1))) for (px, py) in pts_xy]
    created = [part.bm.faces.new(v0), part.bm.faces.new(list(reversed(v1)))]
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def build():
    oc.reset()
    shiny = ("glass", "brass", "steel", "beacon_red", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("mill_firehouse")
    b.first = m["block_white"]

    # --- 1. Footing Skirt, Concrete Apron, Walkable Apparatus Floor & Ceiling ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["concrete"], solid=True)
    # Front washdown concrete apron (+Z, z = +6.00..+8.60)
    b.box((0.0, 0.02, HD + 1.30), (W + 0.20, 0.04, 2.60), m["concrete"], solid=True)
    # Heavy interior concrete bay slab flush at y = 0.04 m
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.20, FLOOR_Y, D - 0.20), m["floor_bay"], solid=True)
    # Yellow floor wheel-guide stripes in apparatus bay
    for sx in (-2.95, -0.25):
        b.box((sx, FLOOR_Y + 0.015, 0.40), (0.12, 0.03, 9.80), m["stripe_yellow"])
    # Ceiling liner sealing attic (y = 4.46..4.58 m)
    b.box((0.0, 4.52, 0.0), (W - 0.30, 0.12, D - 0.30), m["block_white"], solid=True)

    # --- 2. Outer Walls (White Concrete Block + Red Waist Stripe + Brick Pilasters) ---
    # South front wall (+Z, z = +6.00): wide 3.80 x 3.40 m apparatus bay (-1.60) + crew door (+2.60, 1.20 x 2.25)
    front_gaps = [
        (-1.60, 3.80, 0.00, 3.40),
        (2.60, 1.20, 0.00, 2.25),
        (4.10, 0.90, 1.15, 2.25),
    ]
    b.wall("x", HD - T / 2.0, -HW, HW, EAVES_Y, m["block_white"], gaps=front_gaps, thick=T, bottom=0.0)
    # Apparatus bay steel jambs, raised red sectional door tucked inside lintel, crew door & canopy
    for jx in (-3.56, 0.36):
        b.box((jx, 1.70, HD + 0.03), (0.14, 3.40, 0.12), m["fire_red"])
    b.box((-1.60, 3.46, HD + 0.03), (4.06, 0.14, 0.14), m["fire_red"])
    b.box((-1.60, 3.30, HD - 0.65), (3.76, 0.10, 1.05), m["fire_red"])     # raised overhead bay door
    b.box((2.60, 2.31, HD + 0.03), (1.38, 0.12, 0.10), m["fire_red"])
    b.box((2.60, 2.52, HD + 0.56), (1.80, 0.10, 1.04), m["fire_red"])      # crew door rain canopy
    b.box((2.04, 1.12, HD - T - 0.48), (0.06, 2.18, 0.94), m["fire_red"], solid=True)
    b.box((4.10, 1.70, HD - T / 2.0), (0.86, 1.06, 0.05), m["glass"], solid=True)

    # North rear wall (-Z, z = -6.00): flush rear hose-yard door (+2.60, 1.10 x 2.15 m) + rear window (-1.60)
    rear_gaps = [
        (-1.60, 1.80, 1.35, 2.55),
        (2.60, 1.10, 0.00, 2.15),
    ]
    b.wall("x", -HD + T / 2.0, -HW, HW, EAVES_Y, m["block_white"], gaps=rear_gaps, thick=T, bottom=0.0)
    b.box((-1.60, 1.95, -HD + T / 2.0), (1.76, 1.16, 0.05), m["glass"], solid=True)
    b.box((2.60, 2.22, -HD - 0.03), (1.28, 0.10, 0.10), m["fire_red"])

    # West (-X) and East (+X) side walls with industrial high bay windows
    side_zs = (-3.20, 0.20, 3.40)
    b.wall("z", -HW + T / 2.0, -HD + T, HD - T, EAVES_Y, m["block_white"],
           gaps=[(wz, 1.60, 2.40, 3.45) for wz in side_zs], thick=T, bottom=0.0)
    b.wall("z", HW - T / 2.0, -HD + T, HD - T, EAVES_Y, m["block_white"],
           gaps=[(wz, 1.60, 1.25, 2.40) for wz in side_zs], thick=T, bottom=0.0)
    for wz in side_zs:
        b.box((-HW + T / 2.0, 2.925, wz), (0.05, 1.00, 1.56), m["glass"], solid=True)
        b.box((HW - T / 2.0, 1.825, wz), (0.05, 1.10, 1.56), m["glass"], solid=True)
        b.box((HW + 0.03, 1.23, wz), (0.12, 0.08, 1.72), m["brick_trim"])

    # Brick corner pilasters & bold red waist stripe along west/east/north walls
    for cx in (-HW, HW):
        for cz in (-HD, HD):
            b.box((cx, EAVES_Y / 2.0, cz), (0.34, EAVES_Y, 0.34), m["brick_trim"])
    b.box((-HW - 0.02, 1.05, 0.0), (0.04, 0.36, D - 0.20), m["fire_red"])
    b.box((HW + 0.02, 1.05, 0.0), (0.04, 0.36, D - 0.20), m["fire_red"])
    b.box((0.0, 1.05, -HD - 0.02), (W - 0.20, 0.36, 0.04), m["fire_red"])

    # --- 3. Pitched Metal Gable Roof (North-South Ridge at y = 6.70 m) & Front Sign Fascia ---
    gable_pts = [(-HW, EAVES_Y), (HW, EAVES_Y), (0.0, RIDGE_Y)]
    add_prism_x(b.seen, -HD, -HD + T, gable_pts, m["block_white"])
    add_prism_x(b.solid, -HD, -HD + T, gable_pts, b.first)
    add_prism_x(b.seen, HD - T, HD, gable_pts, m["block_white"])
    add_prism_x(b.solid, HD - T, HD, gable_pts, b.first)

    slope = (RIDGE_Y - EAVES_Y) / HW
    ov_x, ov_z = 0.36, 0.36
    eave_out_y = EAVES_Y - slope * ov_x
    for side in (-1, 1):
        xo = side * (HW + ov_x)
        prof = [(xo, eave_out_y), (0.0, RIDGE_Y), (0.0, RIDGE_Y + 0.16), (xo, eave_out_y + 0.16)]
        if side < 0:
            prof = list(reversed(prof))
        add_prism_x(b.seen, -HD - ov_z, HD + ov_z, prof, m["roof_metal"])
        add_prism_x(b.solid, -HD - ov_z, HD + ov_z, prof, b.first)
    b.box((0.0, RIDGE_Y + 0.14, 0.0), (0.26, 0.14, D + 2 * ov_z + 0.04), m["roof_metal"])

    # Prominent blank station fascia `sign_panel` (`5.20 x 0.62 m`) above bay + twin red beacon globes
    b.box((-0.20, 4.02, HD + 0.06), (5.52, 0.74, 0.10), m["fire_red"])
    b.box((-0.20, 4.02, HD + 0.12), (5.20, 0.60, 0.04), m["sign_panel"])
    for bx in (-3.30, 2.90):
        b.box((bx, 4.02, HD + 0.14), (0.14, 0.14, 0.24), m["steel_dark"])
        b.seen.disc(bl((bx, 4.02, HD + 0.28)), 0.14, 0.22, m["beacon_red"], axis="y", sides=8)

    # --- 4. NW Hose-Drying & Civil-Defence Siren Tower Reaching 9.30 m ---
    tx, tz = -3.45, -4.45
    # Square hose-drying shaft rising cleanly through NW roof slope (y = 4.60..7.60)
    b.box((tx, 6.10, tz), (2.20, 3.00, 2.20), m["fire_red"], solid=True)
    b.box((tx, 7.64, tz), (2.38, 0.10, 2.38), m["block_white"])
    # Louvered wooden siren lantern stage (y = 7.68..8.36) + pyramidal metal cap + steel siren cone to 9.30 m
    b.box((tx, 8.02, tz), (1.76, 0.68, 1.76), m["louver_dark"], solid=True)
    for sx in (-0.88, 0.88):
        for sz in (-0.88, 0.88):
            b.box((tx + sx, 8.02, tz + sz), (0.16, 0.72, 0.16), m["block_white"])
    b.box((tx, 8.40, tz), (2.28, 0.10, 2.28), m["block_white"])
    b.box((tx, 8.56, tz), (2.06, 0.22, 2.06), m["roof_metal"])
    b.box((tx, 8.74, tz), (1.32, 0.16, 1.32), m["roof_metal"])
    # Steel outdoor civil-defence siren post & yellow horn reaching 9.30 m
    b.box((tx, 9.00, tz), (0.12, 0.42, 0.12), m["steel_dark"])
    b.seen.disc(bl((tx, 9.18, tz)), 0.34, 0.24, m["stripe_yellow"], axis="z", sides=8)

    # --- 5. Walkable Interior: Turnout-Gear Rack, Hose Reel, Radio Desk & Breakfast Tables ---
    # West apparatus bay: turnout-gear locker rack (x = -4.35, z = +0.40) with yellow helmets & bunker coats
    b.box((-4.38, FLOOR_Y + 1.05, 0.40), (0.58, 2.10, 3.40), m["steel"], solid=True)
    for k in range(5):
        gz = -0.95 + k * 0.68
        b.box((-4.22, FLOOR_Y + 0.96, gz), (0.28, 1.05, 0.44), m["gear_tan"])       # hanging bunker coat
        b.seen.disc(bl((-4.24, FLOOR_Y + 1.76, gz)), 0.15, 0.14, m["stripe_yellow"], axis="z", sides=8)
    # Coiled red fire hose on brass-hub wall reel (-4.38, z = -2.40)
    b.seen.disc(bl((-4.32, FLOOR_Y + 1.35, -2.40)), 0.42, 0.28, m["fire_red"], axis="x", sides=10)
    b.seen.disc(bl((-4.26, FLOOR_Y + 1.35, -2.40)), 0.14, 0.32, m["brass"], axis="x", sides=8)

    # Low knee-wall dividing west bay from east radio/meeting corner (2.2 m wide open pass-through)
    b.box((0.95, FLOOR_Y + 0.55, -2.90), (0.22, 1.10, 4.80), m["block_white"], solid=True)
    b.box((0.95, FLOOR_Y + 0.55, 3.85), (0.22, 1.10, 3.60), m["block_white"], solid=True)

    # East radio & dispatch desk (+3.55, z = +1.80) with VHF radio console & coffee counter
    b.box((3.55, FLOOR_Y + 0.38, 1.80), (1.30, 0.76, 1.70), m["wood_desk"], solid=True)
    b.box((3.55, FLOOR_Y + 0.88, 1.95), (0.44, 0.24, 0.56), m["steel_dark"])       # VHF radio console
    # Coffee counter & stainless urn along north-east wall
    b.box((3.65, FLOOR_Y + 0.46, -4.60), (1.90, 0.92, 0.72), m["wood_desk"], solid=True)
    b.seen.disc(bl((3.20, FLOOR_Y + 1.12, -4.60)), 0.14, 0.38, m["steel"], axis="z", sides=8)
    # Stacked folding pancake-breakfast tables against east wall (+4.45, z = -1.50)
    b.box((4.42, FLOOR_Y + 0.52, -1.50), (0.34, 1.04, 2.10), m["block_white"], solid=True)
    # Overhead fluorescent bay light battens
    for lz in (-2.60, 2.20):
        b.box((-1.60, 4.40, lz), (1.80, 0.08, 0.24), m["lamp"])
        b.box((2.90, 4.40, lz), (1.40, 0.08, 0.22), m["lamp"])

    # --- 6. Front Apron Cast-Iron Red Fire Hydrant (-4.35, +7.30) ---
    hx, hz = -4.35, HD + 1.30
    b.seen.disc(bl((hx, 0.40, hz)), 0.15, 0.76, m["fire_red"], axis="z", sides=8)
    b.seen.disc(bl((hx, 0.82, hz)), 0.18, 0.10, m["fire_red"], axis="z", sides=8)
    b.seen.disc(bl((hx, 0.54, hz)), 0.07, 0.42, m["brass"], axis="x", sides=6)
    b.hit((hx, 0.44, hz), (0.38, 0.88, 0.38))

    notes = (
        "Tolvermill Volunteer Fire & Rescue Barn (`mill_firehouse`, 10.0 x 12.0 m + 2.60 m washdown "
        "apron, +Z front): white concrete-block walls with firehouse-red waist stripe and brick corner "
        "pilasters, dark metal gable roof (6.70 m ridge), NW hose-drying and siren tower reaching 9.30 m, "
        "step-free 3.80 x 3.40 m open apparatus bay door, 1.20 x 2.25 m crew door, 1.10 x 2.15 m rear "
        "hose-yard door, blank fascia `sign_panel` with twin red beacons, apron fire hydrant, walkable "
        "bay with turnout-gear lockers & hose reel, and east radio/meeting corner. `solid-colonly` covers "
        "walls, roof, fixtures, and hydrant."
    )
    record = oc.export("mill_firehouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT mill_firehouse:", rec["size_m"], "tris:", rec.get("triangles"))
