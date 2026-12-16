"""Oxgate Beepis Cereal Works (Detail Drawing 2, `tools/plan_oxgate_works.py` label `warehouse`):
Finished-Goods Warehouse (`oxgate_beepis_warehouse`, exact 125.0 x 142.5 m drawing footprint).

Chosen: Built to the exact rectangle in `tools/plan_oxgate_works.py` (`x = -7985..-7860`,
`z = 7249..7391.5`, `125.0 x 142.5 m`). The truck court (`trucks`, off Water Street) lies
directly along the long West (-X) face, so all 12 lorry dock doors with rubber bumpers,
dock levelers, and continuous steel canopy line the West (-X) wall, while the 2-storey brick
dispatch office stands at the SW corner (-X / +Z) with walkable ground-floor dispatch lobby
and blank `sign_panel` on both West and South faces.

Run with:  python3 art/build.py oxgate_beepis_warehouse
Writes mods/base/models/oxgate_beepis_warehouse.glb and art/data/oxgate_beepis_warehouse.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4a3c",
    "brick_dark": "#6a362c",
    "cladding": "#b8b4aa",
    "cladding_rib": "#9e9a90",
    "concrete": "#9a978e",
    "roof": "#42464b",
    "steel": "#454c54",
    "steel_dark": "#2d3238",
    "glass": "#283c4a",
    "door": "#d4d0c5",
    "bumper": "#1f2124",
    "yellow": "#cfa12d",
    "sign_panel": "#efeae0",
    "floor": "#8d8980",
    "counter": "#694a30",
}

WX, WZ = 121.6, 139.2  # inset so West bollards/canopy and South canopy stay strictly inside 125.0 x 142.5 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0     # -60.80 .. +60.80 (drawing ±62.50)
N, S = -WZ / 2.0, WZ / 2.0     # -69.60 .. +69.60 (drawing ±71.25)
H_WALL = 10.20


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_warehouse")
    b.first = m["cladding"]

    # SW Corner Dispatch Office footprint: x = W..W+18.0 (-60.80..-42.80), z = S-18.0..S (+51.60..+69.60)
    OX0, OX1 = W, W + 18.0
    OZ0, OZ1 = S - 18.0, S
    OCX, OCZ = (OX0 + OX1) / 2.0, (OZ0 + OZ1) / 2.0

    # --- 1. Main Finished-Goods Warehouse Hall (L-shaped, cutting the SW Dispatch Office footprint OUT completely!) ---
    # Block A (North main hall): x = HX0..E, z = N..OZ0 (-69.60..+51.60, length 121.2 m)
    # Block B (SE hall east of dispatch office): x = OX1..E, z = OZ0..S (+51.60..+69.60, length 18.0 m)
    HX0, HX1 = W + 2.20, E
    HCX = (HX0 + HX1) / 2.0
    HW = HX1 - HX0
    blocks = [
        (HCX, (N + OZ0) / 2.0, HW, OZ0 - N),
        ((OX1 + E) / 2.0, OCZ, E - OX1, OZ1 - OZ0),
    ]
    for bx, bz, bw, bd in blocks:
        b.box((bx, 0.35, bz), (bw, 1.70, bd), m["concrete"], solid=True)
        b.box((bx, 2.70, bz), (bw, 3.00, bd), m["brick"], solid=True)
        b.box((bx, 7.20, bz), (bw, 6.00, bd), m["cladding"], solid=True)
        b.box((bx, H_WALL + 0.18, bz), (bw - 0.50, 0.36, bd - 0.50), m["roof"], solid=True)
    # Perimeter parapet coping tracing the L-shaped main hall roofline cleanly
    b.box((HCX, H_WALL + 0.45, N + 0.25), (HW, 0.65, 0.50), m["steel"])
    b.box(((OX1 + E) / 2.0, H_WALL + 0.45, S - 0.25), (E - OX1, 0.65, 0.50), m["steel"])
    b.box((HX0 + 0.25, H_WALL + 0.45, (N + OZ0) / 2.0), (0.50, 0.65, OZ0 - N), m["steel"])
    b.box((HX1 - 0.25, H_WALL + 0.45, 0.0), (0.50, 0.65, WZ), m["steel"])
    b.box(((HX0 + OX1) / 2.0, H_WALL + 0.45, OZ0 - 0.25), (OX1 - HX0, 0.65, 0.50), m["steel"])
    b.box((OX1 + 0.25, H_WALL + 0.45, OCZ), (0.50, 0.65, OZ1 - OZ0), m["steel"])
    for rx in (-34.0, 0.0, 34.0):
        for rz in (-46.0, -16.0, 16.0, 44.0):
            b.box((rx, H_WALL + 0.90, rz), (2.80, 1.30, 2.80), m["steel"])
            b.box((rx, H_WALL + 1.65, rz), (3.10, 0.22, 3.10), m["steel_dark"])

    # Vertical cladding pilasters along East, North & South main hall walls (skipping dispatch office zone)
    for z in range(-64, 65, 16):
        b.box((E + 0.14, 5.70, z), (0.28, 9.20, 0.65), m["cladding_rib"])
    for x in range(-48, 57, 16):
        b.box((x, 5.70, N - 0.14), (0.65, 9.20, 0.28), m["cladding_rib"])
        if x > OX1 + 2.0:
            b.box((x, 5.70, S + 0.14), (0.65, 9.20, 0.28), m["cladding_rib"])

    # --- 2. Long West (-X) Lorry Dock Wall: 12 Dock Doors with Bumpers, Court Bollards & Continuous Canopy! ---
    # Raised 1.2 m concrete dock apron (z = -66..+46, x = W..W+2.2)
    b.box((W + 1.10, 0.60, -10.0), (2.20, 1.20, 112.0), m["concrete"], solid=True)
    # Continuous cantilevered steel dock canopy above all 12 doors (y = 5.15 m, max reach W-0.70 = -61.50 <= -62.50!)
    b.box((W + 0.75, 5.15, -10.0), (2.90, 0.30, 112.0), m["steel_dark"], solid=True)
    for k in range(12):
        dz = -60.0 + k * 9.0  # 12 doors from z = -60 to z = +39
        # Overhead roll-up dock door (3.0 x 3.5 m)
        b.box((HX0 - 0.08, 2.95, dz), (0.18, 3.50, 3.10), m["door"])
        for ry in (1.7, 2.3, 2.9, 3.5, 4.1):
            b.box((HX0 - 0.18, ry, dz), (0.06, 0.06, 3.00), m["steel_dark"])
        # Black rubber dock bumpers on apron face + 24 yellow safety bollards standing ON THE TRUCK COURT in front of apron!
        for sgn in (-1, 1):
            b.box((W - 0.08, 1.05, dz + sgn * 1.72), (0.24, 0.48, 0.26), m["bumper"])
            b.box((W - 0.45, 0.55, dz + sgn * 2.30), (0.22, 1.10, 0.22), m["yellow"], solid=True)
        # Diagonal canopy hanger rod (>= 0.08 m)
        b.beam((HX0, 6.80, dz + 4.5), (W - 0.45, 5.25, dz + 4.5), 0.10, 0.10, m["steel"])

    # --- 3. Two-Storey Brick Dispatch Office at SW Corner (Own Walls, 100% Clear Walkable Lobby!) ---
    OT = 0.34
    FY = 0.08
    # Walkable dispatch office floor & solid 2nd storey shell above y = 3.80 m
    b.box((OCX, (FY - 0.45) / 2.0, OCZ), (18.0, FY + 0.45, 18.0), m["concrete"], solid=True)
    b.box((OCX, FY + 0.02, OCZ), (17.3, 0.04, 17.3), m["floor"])
    # Upper 2nd storey solid brick box (y = 3.80..8.40 m) + perimeter coping framing dark roof cleanly
    b.box((OCX, 6.10, OCZ), (18.0, 4.60, 18.0), m["brick_dark"], solid=True)
    b.box((OCX, 8.64, OCZ), (17.2, 0.24, 17.2), m["roof"])
    for sz_c in (OZ0 + 0.25, OZ1 - 0.25):
        b.box((OCX, 8.56, sz_c), (18.2, 0.36, 0.50), m["concrete"])
    for sx_c in (OX0 + 0.25, OX1 - 0.25):
        b.box((sx_c, 8.56, OCZ), (0.50, 0.36, 18.2), m["concrete"])
    # All 4 ground-floor walls of the Dispatch Office (0.08..3.80 m):
    # South (+Z) wall: OPEN entry door (2.0 x 2.4 m) & wide window
    b.wall("x", OZ1 - OT / 2.0, OX0, OX1, 3.80, m["brick"],
           gaps=[(OCX - 4.0, 2.00, FY, FY + 2.40), (OCX + 2.5, 5.40, 1.00, 2.80)], thick=OT, bottom=FY)
    b.box((OCX + 2.5, 1.90, OZ1 - OT / 2.0), (5.40, 1.80, 0.08), m["glass"])
    b.hit((OCX + 2.5, 1.90, OZ1 - OT / 2.0), (5.40, 1.80, 0.18))
    # West (-X) wall: OPEN driver door (1.6 x 2.4 m) & wide window
    b.wall("z", OX0 + OT / 2.0, OZ0, OZ1, 3.80, m["brick"],
           gaps=[(OCZ - 3.5, 1.60, FY, FY + 2.40), (OCZ + 3.0, 4.60, 1.00, 2.80)], thick=OT, bottom=FY)
    b.box((OX0 + OT / 2.0, 1.90, OCZ + 3.0), (0.08, 1.80, 4.60), m["glass"])
    b.hit((OX0 + OT / 2.0, 1.90, OCZ + 3.0), (0.18, 1.80, 4.60))
    # North (-Z) & East (+X) enclosed dispatch office back walls (closing the lobby cleanly!)
    b.wall("x", OZ0 + OT / 2.0, OX0 + OT, OX1 - OT, 3.80, m["brick"], thick=OT, bottom=FY)
    b.wall("z", OX1 - OT / 2.0, OZ0 + OT, OZ1 - OT, 3.80, m["brick"], thick=OT, bottom=FY)
    # Dispatch counter inside the walkable lobby (clear of both doors!)
    b.box((OCX + 2.0, FY + 0.55, OCZ - 3.0), (7.0, 1.10, 0.90), m["counter"], solid=True)
    # Upstairs office ribbon windows seated flush into South (+Z) and West (-X) walls (zero float!)
    b.box((OCX, 6.20, OZ1 + 0.02), (14.4, 1.70, 0.10), m["glass"])
    b.box((OX0 - 0.02, 6.20, OCZ), (0.10, 1.70, 14.4), m["glass"])
    # Entry canopies kept strictly inside drawing rectangle (S + 1.50 = +71.10 <= +71.25; OX0 - 1.50 = -62.30 >= -62.50!)
    b.box((OCX - 4.0, 2.85, OZ1 + 0.75), (3.40, 0.20, 1.50), m["steel_dark"], solid=True)
    b.box((OX0 - 0.75, 2.85, OCZ - 3.5), (1.50, 0.20, 3.00), m["steel_dark"], solid=True)

    # Blank `sign_panel` boards mounted cleanly proud of ribs on South (+Z) and West (-X) faces
    b.box((12.0, 7.60, S + 0.34), (26.0, 2.20, 0.16), m["sign_panel"])
    b.box((HX0 - 0.34, 7.80, -10.0), (0.16, 2.20, 28.0), m["sign_panel"])

    notes = (
        "Oxgate Beepis Cereal Works: Finished-Goods Warehouse (`oxgate_beepis_warehouse`, strictly "
        "inside exact 125.0 x 142.5 m rectangle in `tools/plan_oxgate_works.py` label `warehouse`). "
        "L-shaped 121.6 x 139.2 x 10.8 m industrial brick-dado & pale ribbed-cladding hall with 12 "
        "lorry dock doors, rubber bumpers, 24 yellow bollards on the court in front of the apron, "
        "& continuous steel canopy along the West (-X) truck-court wall, plus a cut-out 2-storey "
        "brick dispatch office at the SW corner (-X/+Z) with its own 4 walls and clear walkable "
        "17.3 x 17.3 m lobby (open doors on +Z and -X, canopies strictly inside rectangle) and "
        "blank `sign_panel` on +Z and -X. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_warehouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_warehouse", record["size_m"], shots=(("front", 32, 18), ("back", 215, 20)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
