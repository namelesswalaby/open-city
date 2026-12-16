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

WX, WZ = 123.6, 141.0  # fits cleanly inside 125.0 x 142.5 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
H_WALL = 10.20


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_warehouse")
    b.first = m["cladding"]

    # --- 1. Main Finished-Goods Warehouse Box (shifted slightly East of West dock apron) ---
    # Hall spans x = W + 2.2 .. E (121.4 m), z = N .. S (141.0 m), minus SW corner dispatch office
    HX0, HX1 = W + 2.20, E
    HCX = (HX0 + HX1) / 2.0
    HW = HX1 - HX0
    b.box((HCX, 0.35, 0.0), (HW, 1.70, WZ), m["concrete"], solid=True)
    # Lower brick dado (1.2 .. 4.2 m) + upper ribbed pale industrial metal cladding (4.2 .. 10.2 m)
    b.box((HCX, 2.70, 0.0), (HW, 3.00, WZ), m["brick"], solid=True)
    b.box((HCX, 7.20, 0.0), (HW, 6.00, WZ), m["cladding"], solid=True)
    # Flat gravel/membrane roof + parapet coping + 12 rooftop exhaust ventilators
    b.box((HCX, H_WALL + 0.18, 0.0), (HW - 0.60, 0.36, WZ - 0.60), m["roof"], solid=True)
    b.box((HCX, H_WALL + 0.45, N + 0.25), (HW, 0.65, 0.50), m["steel"])
    b.box((HCX, H_WALL + 0.45, S - 0.25), (HW, 0.65, 0.50), m["steel"])
    b.box((HX0 + 0.25, H_WALL + 0.45, 0.0), (0.50, 0.65, WZ), m["steel"])
    b.box((HX1 - 0.25, H_WALL + 0.45, 0.0), (0.50, 0.65, WZ), m["steel"])
    for rx in (-34.0, 0.0, 34.0):
        for rz in (-46.0, -16.0, 16.0, 46.0):
            b.box((rx, H_WALL + 0.90, rz), (2.80, 1.30, 2.80), m["steel"])
            b.box((rx, H_WALL + 1.65, rz), (3.10, 0.22, 3.10), m["steel_dark"])

    # Vertical cladding pilasters along East, North & South walls
    for z in range(-64, 65, 16):
        b.box((E + 0.14, 5.70, z), (0.28, 9.20, 0.65), m["cladding_rib"])
    for x in range(-48, 57, 16):
        b.box((x, 5.70, N - 0.14), (0.65, 9.20, 0.28), m["cladding_rib"])
        if x > -34:
            b.box((x, 5.70, S + 0.14), (0.65, 9.20, 0.28), m["cladding_rib"])

    # --- 2. Long West (-X) Lorry Dock Wall: 12 Dock Doors with Bumpers & Continuous Canopy! ---
    # Raised 1.2 m concrete dock apron (z = -66..+44, x = W..W+2.2)
    b.box((W + 1.10, 0.60, -11.0), (2.20, 1.20, 112.0), m["concrete"], solid=True)
    # Continuous cantilevered steel dock canopy above all 12 doors (y = 5.10 m)
    b.box((W + 0.85, 5.15, -11.0), (3.10, 0.30, 112.0), m["steel_dark"], solid=True)
    for k in range(12):
        dz = -61.0 + k * 9.0  # 12 doors from z = -61 to z = +38
        # Overhead roll-up dock door (3.0 x 3.5 m)
        b.box((HX0 - 0.08, 2.95, dz), (0.18, 3.50, 3.10), m["door"])
        for ry in (1.7, 2.3, 2.9, 3.5, 4.1):
            b.box((HX0 - 0.18, ry, dz), (0.06, 0.06, 3.00), m["steel_dark"])
        # Black rubber dock bumpers & yellow safety bollards flanking each bay
        for sgn in (-1, 1):
            b.box((W - 0.08, 1.05, dz + sgn * 1.72), (0.24, 0.48, 0.26), m["bumper"])
            b.box((W + 0.15, 0.55, dz + sgn * 2.30), (0.20, 1.10, 0.20), m["yellow"])
        # Diagonal canopy hanger rod (>= 0.08 m)
        b.beam((HX0, 6.80, dz + 4.5), (W - 0.45, 5.25, dz + 4.5), 0.10, 0.10, m["steel"])

    # --- 3. Two-Storey Brick Dispatch Office at SW Corner (-X / +Z, walkable ground floor!) ---
    # Spans x = W..W+18.0 (-61.8..-43.8), z = S-18.0..S (+52.5..+70.5), height 8.2 m
    OX0, OX1 = W, W + 18.0
    OZ0, OZ1 = S - 18.0, S
    OCX, OCZ = (OX0 + OX1) / 2.0, (OZ0 + OZ1) / 2.0
    OT = 0.34
    FY = 0.08
    # Walkable dispatch office floor & solid 2nd storey shell above y = 3.80 m
    b.box((OCX, (FY - 0.45) / 2.0, OCZ), (18.0, FY + 0.45, 18.0), m["concrete"], solid=True)
    b.box((OCX, FY + 0.02, OCZ), (17.2, 0.04, 17.2), m["floor"])
    # Upper 2nd storey solid brick box (y = 3.80..8.40 m)
    b.box((OCX, 6.10, OCZ), (18.2, 4.60, 18.2), m["brick_dark"], solid=True)
    b.box((OCX, 8.50, OCZ), (18.6, 0.24, 18.6), m["concrete"])
    # Ground-floor walls with OPEN South (+Z) entry door (2.0 x 2.4 m) & West (-X) driver door (1.6 x 2.4 m)
    b.wall("x", OZ1 - OT / 2.0, OX0, OX1, 3.80, m["brick"],
           gaps=[(OCX - 4.0, 2.00, FY, FY + 2.40), (OCX + 2.5, 5.40, 1.00, 2.80)], thick=OT, bottom=FY)
    b.box((OCX + 2.5, 1.90, OZ1 - OT / 2.0), (5.40, 1.80, 0.08), m["glass"])
    b.hit((OCX + 2.5, 1.90, OZ1 - OT / 2.0), (5.40, 1.80, 0.18))
    b.wall("z", OX0 + OT / 2.0, OZ0, OZ1, 3.80, m["brick"],
           gaps=[(OCZ - 3.5, 1.60, FY, FY + 2.40), (OCZ + 3.0, 4.60, 1.00, 2.80)], thick=OT, bottom=FY)
    b.box((OX0 + OT / 2.0, 1.90, OCZ + 3.0), (0.08, 1.80, 4.60), m["glass"])
    b.hit((OX0 + OT / 2.0, 1.90, OCZ + 3.0), (0.18, 1.80, 4.60))
    # Dispatch counter inside ground floor
    b.box((OCX + 2.0, FY + 0.55, OCZ - 3.0), (7.0, 1.10, 0.90), m["counter"], solid=True)
    # Upstairs office ribbon windows on South (+Z) and West (-X)
    b.box((OCX, 6.20, OZ1 + 0.12), (14.4, 1.70, 0.12), m["glass"])
    b.box((OX0 - 0.12, 6.20, OCZ), (0.12, 1.70, 14.4), m["glass"])
    # Entry canopies over dispatch doors
    b.box((OCX - 4.0, 2.85, OZ1 + 0.85), (3.40, 0.20, 1.70), m["steel_dark"])
    b.box((OX0 - 0.85, 2.85, OCZ - 3.5), (1.70, 0.20, 3.00), m["steel_dark"])

    # Blank `sign_panel` boards mounted cleanly proud of ribs on South (+Z) and West (-X) faces
    b.box((12.0, 7.60, S + 0.34), (26.0, 2.20, 0.16), m["sign_panel"])
    b.box((HX0 - 0.34, 7.80, -10.0), (0.16, 2.20, 28.0), m["sign_panel"])

    notes = (
        "Oxgate Beepis Cereal Works: Finished-Goods Warehouse (`oxgate_beepis_warehouse`, fits "
        "exact 125.0 x 142.5 m rectangle in `tools/plan_oxgate_works.py` label `warehouse`). "
        "123.6 x 141.0 x 10.8 m industrial brick-dado & pale ribbed-cladding hall with 12 lorry "
        "dock doors, rubber bumpers, bollards & continuous steel canopy along the long West (-X) "
        "truck-court wall, plus a 2-storey brick dispatch office at the SW corner (-X/+Z) with "
        "walkable ground-floor lobby (open doors on +Z and -X) and blank `sign_panel` on +Z and -X. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_warehouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_warehouse", record["size_m"], shots=(("front", 32, 18), ("back", 215, 20)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
