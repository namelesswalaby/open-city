"""Oxgate Victorian Quarter / Tracks (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 9,
labels `lumber` & `lumberyard`): Lumber and Coal Yard (`oxgate_lumber_yard`).

Chosen: Fitted strictly inside the union of BOTH quarter rectangles when placed unturned at world
`(-7333.5, 0, 8300.0)` (overall `142.0 x 76.0 m`, leaving the empty SE quadrant outside both
rectangles completely clear):
- `lumberyard` (`100.0 x 78.0 m`, local `x = -71.5..+28.5, z = -39.0..+39.0`): gravel yard pad,
  two long 44 m open-fronted timber-post lumber sheds along the North edge with roof-flush sloped
  end/back walls and fully supported 2-tier timber rack uprights holding floor- & shelf-seated pine
  and plywood stacks, three plank-walled timber coal bins with matching conical heap colliders
  (open fronts unobstructed), outdoor lumber stacks, and a flush `4.2 x 18.0 m` truck scale
  weighbridge beside the east yard approach;
- `lumber` (`38.0 x 38.0 m`, 1 storey, "the shed and office", local `x = +33.5..+71.5, z = -38.0..0.0`):
  covered drive-through timber millwork/lumber sales shed + walkable frame yard office (`open +Z`
  door, scale/yard viewing window, blank `sign_panel`) strictly inside the `38 x 38 m` footprint.

Run with:  python3 art/build.py oxgate_lumber_yard
Writes mods/base/models/oxgate_lumber_yard.glb and art/data/oxgate_lumber_yard.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel": "#8d877a",
    "concrete": "#9f9b92",
    "wood_shed": "#7a5838",
    "wood_dark": "#523a24",
    "pine": "#cfa361",
    "plywood": "#b88e52",
    "roof": "#495057",
    "coal": "#202224",
    "siding": "#c8c2b2",
    "trim": "#3d5948",
    "glass": "#283c4c",
    "steel": "#454c54",
    "yellow": "#d8a828",
    "sign_panel": "#f2ece0",
    "door": "#4d3522",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.92) for role, c in COLOURS.items()}
    b = Build("oxgate_lumber_yard")
    b.first = m["wood_shed"]

    # --- 1. Yard Pads Strictly Inside Both Rectangles (`lumberyard` & `lumber`) ---
    # `lumberyard`: local x = -71.5..+28.5 (100 m), z = -39.0..+39.0 (78 m) -> pad 98 x 76 m centered at (-21.5, 0)
    b.box((-21.5, 0.04, 0.0), (98.0, 0.08, 76.0), m["gravel"], solid=True)
    # `lumber`: local x = +33.5..+71.5 (38 m), z = -38.0..0.0 (38 m) -> pad 36.6 x 36.6 m centered at (+52.5, -19.0)
    b.box((52.5, 0.04, -19.0), (36.6, 0.08, 36.6), m["concrete"], solid=True)

    # --- 2. Two Long Open-Fronted Timber-Post Lumber Sheds Inside `lumberyard` (North Edge) ---
    def lumber_shed(cx, cz, sw=44.0, sd=9.60, n_bays=8):
        """Open-fronted post shed with roof-flush sloped walls & grounded rack uprights/stacks."""
        x0, x1 = cx - sw / 2.0, cx + sw / 2.0
        z0, z1 = cz - sd / 2.0, cz + sd / 2.0
        h_back_in = 5.12   # strictly under roof soffit (5.13 m) so ZERO roof poke-through!
        h_front_in = 6.12
        # Back wall (top 5.12 <= 5.13 roof soffit!)
        b.box((cx, (0.08 + h_back_in) / 2.0, z0 + 0.16), (sw, h_back_in - 0.08, 0.28), m["wood_shed"], solid=True)
        # Trapezoidal sloped end walls matching exact underside of shed roof
        for ex in (x0, x1 - 0.28):
            b.slab([(ex, z0), (ex + 0.28, z0), (ex + 0.28, z1), (ex, z1)],
                   0.08, h_front_in, m["wood_shed"], solid=True,
                   bottom_y=[0.08, 0.08, 0.08, 0.08],
                   top_y=[h_back_in, h_back_in, h_front_in, h_front_in])
        # Front timber posts & rack shelf uprights at EVERY bay divider (grounded at y = 0.08!)
        bay_w = (sw - 0.60) / n_bays
        for i in range(n_bays + 1):
            px = x0 + 0.30 + i * bay_w
            b.box((px, (0.08 + h_front_in) / 2.0, z1 - 0.18), (0.24, h_front_in - 0.08, 0.24), m["wood_dark"], solid=True)
            # Twin interior rack uprights supporting the middle shelf deck (y = 0.08..2.45)
            for uz in (cz - 2.95, cz + 2.95):
                b.box((px, (0.08 + 2.45) / 2.0, uz), (0.18, 2.37, 0.18), m["wood_dark"], solid=True)
            # Cross-bearer timber beam spanning between uprights directly under the shelf
            b.box((px, 2.48, cz), (0.18, 0.16, 6.20), m["wood_dark"])
        # Sloped corrugated metal shed roof (soffit 5.13..6.13, top 5.35..6.35)
        b.slab([(x0 - 0.4, z0 - 0.4), (x1 + 0.4, z0 - 0.4), (x1 + 0.4, z1 + 0.4), (x0 - 0.4, z1 + 0.4)],
               5.13, 6.35, m["roof"], solid=True,
               bottom_y=[5.13, 5.13, 6.13, 6.13],
               top_y=[5.35, 5.35, 6.35, 6.35])
        # Seated 2-tier golden pine & plywood stacks (lower seated at y=0.08, shelf 2.45..2.65, upper seated at y=2.65!)
        for i in range(n_bays):
            bx = x0 + 0.30 + (i + 0.5) * bay_w
            # Lower lumber bundle seated directly on pad (0.08..1.98)
            b.box((bx, 1.03, cz), (bay_w - 0.90, 1.90, 5.80), m["pine"] if i % 2 == 0 else m["plywood"], solid=True)
            # Shelf deck planks resting solidly on the bay-divider cross-bearers (y = 2.45..2.65)
            b.box((bx, 2.55, cz), (bay_w - 0.12, 0.20, 6.20), m["wood_dark"])
            # Upper lumber bundle seated directly on shelf top (2.65..4.35)
            b.box((bx, 3.50, cz), (bay_w - 1.10, 1.70, 5.40), m["plywood"] if i % 2 == 0 else m["pine"], solid=True)

    lumber_shed(-46.5, -31.5, sw=44.0, sd=9.60, n_bays=8)   # NW shed inside `lumberyard`
    lumber_shed(2.5, -31.5, sw=44.0, sd=9.60, n_bays=8)    # NE shed inside `lumberyard`

    # --- 3. Heavy Timber-Walled Coal Bins with Sloped Heap Colliders (West Side of `lumberyard`) ---
    CB_Z0, CB_Z1 = -5.0, 4.0
    CB_CZ = (CB_Z0 + CB_Z1) / 2.0
    b.box((-52.0, 1.45, CB_Z0), (28.6, 2.90, 0.36), m["wood_dark"], solid=True)
    for wx in (-66.0, -56.7, -47.3, -38.0):
        b.box((wx, 1.45, CB_CZ), (0.36, 2.90, 9.20), m["wood_dark"], solid=True)
        b.box((wx, 1.45, CB_Z1 + 0.16), (0.42, 2.90, 0.32), m["steel"])
    # Three coal heaps with matching conical lathe colliders (open bin fronts stay completely unobstructed!)
    for cx, pk in ((-61.3, 3.15), (-52.0, 2.85), (-42.6, 3.30)):
        prof = [(0.08, 4.00), (1.35, 2.85), (2.35, 1.40), (pk, 0.25)]
        b.seen.lathe((cx, -(CB_CZ - 0.6)), prof, 7, m["coal"])
        b.solid.lathe((cx, -(CB_CZ - 0.6)), prof, 7, b.first)

    # --- 4. Flush Truck Scale Weighbridge & Outdoor Stacks Inside `lumberyard` ---
    SC_X, SC_Z = 21.00, 16.00
    b.box((SC_X, 0.10, SC_Z), (4.20, 0.14, 18.00), m["steel"], solid=True)
    for dx in (-2.18, 2.18):
        b.box((SC_X + dx, 0.22, SC_Z), (0.20, 0.26, 18.00), m["yellow"], solid=True)
    for dz in (-10.2, 10.2):
        b.box((SC_X, 0.08, SC_Z + dz), (4.40, 0.12, 2.40), m["concrete"], solid=True)
    for lx, lz in ((-58.0, 20.0), (-48.0, 20.0), (-38.0, 20.0)):
        b.box((lx, 0.88, lz), (5.40, 1.60, 2.80), m["pine"], solid=True)

    # --- 5. `lumber` Rectangle (38 x 38 m, local x = +33.5..+71.5, z = -38.0..0.0): Office + Covered Sales Shed ---
    # Walkable 1-storey frame yard office at SE of `lumber` (x = +46..+68, z = -14..-3 -> 22 x 11 m, open +Z door!)
    OX0, OX1 = 46.0, 68.0
    OZ0, OZ1 = -14.0, -3.0
    OCX, OCZ = (OX0 + OX1) / 2.0, (OZ0 + OZ1) / 2.0
    OT = 0.28
    FY = 0.12
    OH = 3.55
    b.box((OCX, (FY - 0.35) / 2.0, OCZ), (OX1 - OX0, FY + 0.35, OZ1 - OZ0), m["concrete"], solid=True)
    b.wall("x", OZ1 - OT / 2.0, OX0, OX1, OH, m["siding"],
           gaps=[(OCX - 5.5, 2.80, 0.95, 2.45), (OCX, 1.80, FY, FY + 2.30), (OCX + 5.5, 2.80, 0.95, 2.45)],
           thick=OT, bottom=FY)
    for wx in (OCX - 5.5, OCX + 5.5):
        b.box((wx, 1.70, OZ1 - OT / 2.0), (2.80, 1.50, 0.08), m["glass"])
        b.hit((wx, 1.70, OZ1 - OT / 2.0), (2.80, 1.50, 0.18))
    b.wall("z", OX0 + OT / 2.0, OZ0, OZ1, OH, m["siding"],
           gaps=[(OCZ, 4.00, 0.95, 2.45)], thick=OT, bottom=FY)
    b.box((OX0 + OT / 2.0, 1.70, OCZ), (0.08, 1.50, 4.00), m["glass"])
    b.hit((OX0 + OT / 2.0, 1.70, OCZ), (0.18, 1.50, 4.00))
    b.box((OX1 - OT / 2.0, (FY + OH) / 2.0, OCZ), (OT, OH - FY, OZ1 - OZ0), m["siding"], solid=True)
    b.box((OCX, (FY + OH) / 2.0, OZ0 + OT / 2.0), (OX1 - OX0, OH - FY, OT), m["siding"], solid=True)
    b.gable((OCX, OH, OCZ), (OX1 - OX0 + 0.6, OZ1 - OZ0 + 0.6), 2.10, m["roof"], ridge="x", ends=m["siding"], solid=True)
    b.box((OCX, FY + 0.52, OCZ - 1.5), (9.60, 1.04, 0.85), m["wood_shed"], solid=True)
    b.box((OCX, 3.70, OZ1 + 0.24), (10.2, 1.05, 0.12), m["sign_panel"])
    # Matching covered 1-storey millwork & finish-lumber shed along North half of `lumber` (x = +36..+69, z = -35.5..-25.9)
    lumber_shed(52.5, -30.7, sw=33.0, sd=9.60, n_bays=6)

    notes = (
        "Oxgate Victorian Quarter / Tracks: Lumber & Coal Yard (`oxgate_lumber_yard`, placed unturned at "
        "world (-7333.5, 0, 8300.0) to fit BOTH `tools/plan_oxgate_quarter.py` item 9 rectangles: "
        "`lumberyard` 100 x 78 m and `lumber` 38 x 38 m, +Z approach). Three open-fronted timber-post "
        "lumber sheds (two 44 m in `lumberyard`, one 33 m in `lumber`) with roof-flush sloped walls "
        "and grounded 2-tier rack uprights holding seated pine & plywood stacks, three timber coal "
        "bins with sloped conical heap colliders (open fronts clear), walkable 1-storey frame yard "
        "office in `lumber` (open +Z door, blank `sign_panel`), and 4.2 x 18.0 m steel truck scale "
        "weighbridge. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_lumber_yard", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_lumber_yard", record["size_m"], shots=(("front", 32, 20), ("back", 212, 20)), middle=bl((0.0, 4.0, 0.0)))


if __name__ == "__main__":
    build()
