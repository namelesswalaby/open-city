"""Oxgate Victorian Quarter / Tracks (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 9,
labels `lumber` & `lumberyard`): Lumber and Coal Yard (`oxgate_lumber_yard`).

Chosen: Fitted strictly inside `QTR lumberyard` (`100.0 x 78.0 m`, `x = -7405..-7305`,
`z = 8261..8339`) at `96.0 x 74.0 m` (so all sheds, coal bins, office & truck scale fit in one
cohesive yard beside the tracks, fronting +Z / Poplar-Oak approach).
Features:
- Two long open-fronted timber-post lumber sheds (44 x 10 m each, sloped metal roofs) stocked
  with stacked golden pine lumber bundles and plywood sheets in multi-tier timber racks,
- Row of heavy plank-walled timber coal bins (28 x 9 m) heaped with dark coal mounds,
- Small frame yard office (14 x 9 m, walkable sales counter, open +Z door, blank `sign_panel`)
  right beside a flush concrete-and-steel truck scale weighbridge (18 x 4.2 m deck with yellow
  guide curbs right outside the scale-house window!).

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

WX, WZ = 96.0, 74.0  # fits cleanly inside 100.0 x 78.0 m `lumberyard` rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.92) for role, c in COLOURS.items()}
    b = Build("oxgate_lumber_yard")
    b.first = m["wood_shed"]

    # Gravel yard pad (96 x 74 m)
    b.box((0.0, 0.04, 0.0), (WX, 0.08, WZ), m["gravel"], solid=True)

    # --- 1. Two Long Open-Fronted Timber-Post Lumber Sheds with Stacked Boards (North & West-Center) ---
    def lumber_shed(cx, cz, open_south=True):
        """44.0 m wide x 9.6 m deep open-fronted post shed with sloped roof & 2-tier stacked lumber racks."""
        sw, sd = 44.0, 9.60
        x0, x1 = cx - sw / 2.0, cx + sw / 2.0
        z0, z1 = cz - sd / 2.0, cz + sd / 2.0
        back_z = z0 + 0.16 if open_south else z1 - 0.16
        # Back wall & end walls (open across the entire front!)
        b.box((cx, 2.75, back_z), (sw, 5.50, 0.28), m["wood_shed"], solid=True)
        for ex in (x0 + 0.14, x1 - 0.14):
            b.box((ex, 2.75, cz), (0.28, 5.50, sd), m["wood_shed"], solid=True)
        # Front timber posts every 5.5 m
        front_z = z1 - 0.18 if open_south else z0 + 0.18
        for i in range(9):
            px = x0 + 0.30 + i * 5.42
            b.box((px, 3.10, front_z), (0.24, 6.20, 0.24), m["wood_dark"], solid=True)
        # Sloped corrugated metal shed roof (higher on open front!)
        h_front, h_back = 6.35, 5.35
        y_n = h_back if open_south else h_front
        y_s = h_front if open_south else h_back
        b.slab([(x0 - 0.4, z0 - 0.4), (x1 + 0.4, z0 - 0.4), (x1 + 0.4, z1 + 0.4), (x0 - 0.4, z1 + 0.4)],
               5.10, 6.60, m["roof"], solid=True,
               bottom_y=[y_n - 0.22, y_n - 0.22, y_s - 0.22, y_s - 0.22],
               top_y=[y_n, y_n, y_s, y_s])
        # Stacked golden pine lumber bundles & plywood stacks on 2-tier timber racks inside each bay!
        for i in range(8):
            bx = x0 + 3.00 + i * 5.42
            b.box((bx, 1.05, cz), (4.40, 1.85, 5.80), m["pine"] if i % 2 == 0 else m["plywood"], solid=True)
            b.box((bx, 2.55, cz), (4.80, 0.20, 6.40), m["wood_dark"])
            b.box((bx, 3.65, cz), (4.20, 1.70, 5.40), m["plywood"] if i % 2 == 0 else m["pine"], solid=True)

    lumber_shed(-22.0, -29.0, open_south=True)   # NW shed facing yard drive
    lumber_shed(23.0, -29.0, open_south=True)    # NE shed facing yard drive

    # --- 2. Heavy Timber-Walled Coal Bins Heaped with Black Coal (West side, x = -44..-16, z = -4..+8) ---
    CB_Z0, CB_Z1 = -4.0, 5.0
    CB_CZ = (CB_Z0 + CB_Z1) / 2.0
    b.box((-30.0, 1.45, CB_Z0), (28.6, 2.90, 0.36), m["wood_dark"], solid=True)
    for wx in (-44.0, -34.7, -25.3, -16.0):
        b.box((wx, 1.45, CB_CZ), (0.36, 2.90, 9.20), m["wood_dark"], solid=True)
        # External timber buttress posts along bin walls
        b.box((wx, 1.45, CB_Z1 + 0.16), (0.42, 2.90, 0.32), m["steel"])
    # Three coal heaps inside the 3 timber coal bins (anthracite, lump, stoker coal!)
    for cx, pk in ((-39.3, 3.15), (-30.0, 2.85), (-20.6, 3.30)):
        b.seen.lathe((cx, -(CB_CZ - 0.6)), [(0.08, 4.10), (1.35, 2.95), (2.35, 1.45), (pk, 0.25)], 7, m["coal"])
        b.hit((cx, 1.35, CB_CZ), (8.20, 2.60, 7.60))

    # --- 3. Small Frame Yard Office (+Z SE Corner) & Flush Concrete/Steel Truck Scale Weighbridge! ---
    # Office at x = +16..+30 (14.0 m), z = +18..+27 (9.0 m), walkable with open +Z door & counter!
    OX0, OX1 = 16.0, 30.0
    OZ0, OZ1 = 18.0, 27.0
    OCX, OCZ = (OX0 + OX1) / 2.0, (OZ0 + OZ1) / 2.0
    OT = 0.28
    FY = 0.12
    OH = 3.55
    b.box((OCX, (FY - 0.35) / 2.0, OCZ), (14.0, FY + 0.35, 9.0), m["concrete"], solid=True)
    b.wall("x", OZ1 - OT / 2.0, OX0, OX1, OH, m["siding"],
           gaps=[(OCX - 3.5, 2.40, 0.95, 2.45), (OCX, 1.60, FY, FY + 2.30), (OCX + 3.5, 2.40, 0.95, 2.45)],
           thick=OT, bottom=FY)
    for wx in (OCX - 3.5, OCX + 3.5):
        b.box((wx, 1.70, OZ1 - OT / 2.0), (2.40, 1.50, 0.08), m["glass"])
        b.hit((wx, 1.70, OZ1 - OT / 2.0), (2.40, 1.50, 0.18))
    # West wall facing the truck scale: wide scale-clerk viewing window!
    b.wall("z", OX0 + OT / 2.0, OZ0, OZ1, OH, m["siding"],
           gaps=[(OCZ, 3.60, 0.95, 2.45)], thick=OT, bottom=FY)
    b.box((OX0 + OT / 2.0, 1.70, OCZ), (0.08, 1.50, 3.60), m["glass"])
    b.hit((OX0 + OT / 2.0, 1.70, OCZ), (0.18, 1.50, 3.60))
    b.box((OX1 - OT / 2.0, (FY + OH) / 2.0, OCZ), (OT, OH - FY, 9.0), m["siding"], solid=True)
    b.box((OCX, (FY + OH) / 2.0, OZ0 + OT / 2.0), (14.0, OH - FY, OT), m["siding"], solid=True)
    b.gable((OCX, OH, OCZ), (14.6, 9.6), 2.10, m["roof"], ridge="x", ends=m["siding"], solid=True)
    b.box((OCX, FY + 0.52, OCZ - 1.5), (7.60, 1.04, 0.85), m["wood_shed"], solid=True)
    # Blank yard office `sign_panel` mounted cleanly over front eaves
    b.box((OCX, 3.70, OZ1 + 0.24), (8.20, 1.05, 0.12), m["sign_panel"])

    # Flush Truck Scale Weighbridge directly West of the Office Window (x = +10.2, z = +13..+31, 4.2 x 18.0 m)!
    SC_X, SC_Z = 10.20, 22.00
    b.box((SC_X, 0.10, SC_Z), (4.20, 0.14, 18.00), m["steel"], solid=True)
    # Yellow steel wheel-guide curbs along both sides of the scale deck + approach concrete ramps
    for dx in (-2.18, 2.18):
        b.box((SC_X + dx, 0.22, SC_Z), (0.20, 0.26, 18.00), m["yellow"], solid=True)
    for dz in (-10.2, 10.2):
        b.box((SC_X, 0.08, SC_Z + dz), (4.40, 0.12, 2.40), m["concrete"], solid=True)

    # Extra stacked lumber bundles sitting outdoors in the South-West yard
    for lx, lz in ((-36.0, 22.0), (-26.0, 22.0), (-16.0, 22.0)):
        b.box((lx, 0.88, lz), (5.40, 1.60, 2.80), m["pine"], solid=True)

    notes = (
        "Oxgate Victorian Quarter / Tracks: Lumber & Coal Yard (`oxgate_lumber_yard`, fits exact "
        "100.0 x 78.0 m lot in `tools/plan_oxgate_quarter.py` item 9 label `lumberyard`, +Z entry). "
        "Two 44 m open-fronted timber-post lumber sheds stocked with 2-tier stacked pine boards & "
        "plywood, three plank-walled timber coal bins heaped with coal, a walkable frame yard office "
        "(open +Z door, blank `sign_panel`), and a 4.2 x 18.0 m steel truck scale weighbridge with "
        "yellow curbs beside the office window. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_lumber_yard", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_lumber_yard", record["size_m"], shots=(("front", 32, 20), ("back", 212, 20)), middle=bl((0.0, 4.0, 0.0)))


if __name__ == "__main__":
    build()
