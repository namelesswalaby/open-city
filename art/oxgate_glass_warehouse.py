"""Oxgate Glass & Bottling Works (Detail Drawing 3, `tools/plan_oxgate_flats.py` label `warehouse`):
Bottle & Finished-Goods Warehouse (`oxgate_glass_warehouse`, exact 161.0 x 200.0 m drawing lot).

Chosen: Built to fit cleanly inside `FLATS warehouse` (`x = -8030..-7869`, `z = 8440..8640`,
`161.0 x 200.0 m`) in `tools/plan_oxgate_flats.py` — the warehouse directly fronting the South
(+Z) truck court (`z = 8650..8739`) AND receiving the 5.0 m-high overhead bottle conveyor bridge
from the bottling hall across Second Street (`+X` East wall at `z_local = +50.0`, world `z = 8590`).
Features: 158 x 196 m industrial brick-dado & pale ribbed steel hall (10.6 m high), 14 lorry dock
doors with bumpers, yellow bollards & continuous steel canopy along the South (+Z) truck court
face, elevated 5.0..9.3 m open steel conveyor collar on the East (+X) wall (`z = +50.0`), rooftop vent fans,
and blank `sign_panel` on +Z and +X.

Run with:  python3 art/build.py oxgate_glass_warehouse
Writes mods/base/models/oxgate_glass_warehouse.glb and art/data/oxgate_glass_warehouse.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8d5142",
    "cladding": "#c4c1b8",
    "cladding_rib": "#a8a49b",
    "concrete": "#9a968e",
    "roof": "#42464b",
    "steel": "#485058",
    "steel_light": "#8d969e",
    "steel_dark": "#2c3136",
    "door": "#dad6cc",
    "bumper": "#1e2022",
    "yellow": "#d4a428",
    "sign_panel": "#f0eadc",
}

WX, WZ = 158.0, 196.0  # fits cleanly inside 161.0 x 200.0 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
H_WALL = 10.40


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_glass_warehouse")
    b.first = m["cladding"]

    # Main warehouse hall (North z = N .. S - 2.4 leaving 2.4 m South dock apron!)
    HZ0, HZ1 = N, S - 2.40
    HCZ = (HZ0 + HZ1) / 2.0
    HD = HZ1 - HZ0
    b.box((0.0, 0.35, HCZ), (WX, 1.70, HD), m["concrete"], solid=True)
    b.box((0.0, 2.70, HCZ), (WX, 3.00, HD), m["brick"], solid=True)
    b.box((0.0, 7.30, HCZ), (WX, 6.20, HD), m["cladding"], solid=True)
    # Dark roof slab + steel perimeter parapet + 16 rooftop exhaust ventilators
    b.box((0.0, H_WALL + 0.18, HCZ), (WX - 0.8, 0.36, HD - 0.8), m["roof"], solid=True)
    for sz in (HZ0 + 0.28, HZ1 - 0.28):
        b.box((0.0, H_WALL + 0.45, sz), (WX, 0.68, 0.56), m["steel"])
    for sx in (W + 0.28, E - 0.28):
        b.box((sx, H_WALL + 0.45, HCZ), (0.56, 0.68, HD), m["steel"])
    for rx in (-52.0, -18.0, 18.0, 52.0):
        for rz in (-66.0, -22.0, 22.0, 62.0):
            b.box((rx, H_WALL + 0.88, rz), (3.00, 1.25, 3.00), m["steel"])
            b.box((rx, H_WALL + 1.60, rz), (3.30, 0.22, 3.30), m["steel_dark"])

    # Vertical cladding ribs along West, East & North walls
    for z in range(-88, 89, 16):
        b.box((W - 0.14, 5.80, z), (0.28, 9.20, 0.65), m["cladding_rib"])
        if abs(z - 50.0) > 4.0:
            b.box((E + 0.14, 5.80, z), (0.28, 9.20, 0.65), m["cladding_rib"])
    for x in range(-64, 65, 16):
        b.box((x, 5.80, N - 0.14), (0.65, 9.20, 0.28), m["cladding_rib"])

    # --- South (+Z) Truck-Court Wall: 14 Lorry Dock Doors, Bumpers, Bollards & Continuous Steel Canopy! ---
    b.box((0.0, 0.60, S - 1.20), (WX, 1.20, 2.40), m["concrete"], solid=True)
    b.box((0.0, 5.20, S - 0.90), (WX - 6.0, 0.30, 3.20), m["steel_dark"], solid=True)
    for k in range(14):
        dx = -65.0 + k * 10.0
        b.box((dx, 2.95, HZ1 + 0.08), (3.10, 3.50, 0.18), m["door"])
        for ry in (1.7, 2.3, 2.9, 3.5, 4.1):
            b.box((dx, ry, HZ1 + 0.18), (3.00, 0.06, 0.06), m["steel_dark"])
        for sgn in (-1, 1):
            b.box((dx + sgn * 1.72, 1.05, S + 0.08), (0.26, 0.48, 0.24), m["bumper"])
            # 28 yellow safety bollards standing ON THE TRUCK COURT in front of the dock apron (z = S + 0.45 <= +100.0)!
            b.box((dx + sgn * 2.30, 0.55, S + 0.45), (0.22, 1.10, 0.22), m["yellow"], solid=True)
        b.beam((dx + 5.0, 6.90, HZ1), (dx + 5.0, 5.30, S + 0.45), 0.10, 0.10, m["steel"])

    # --- Elevated 5.0..9.3 m Open Steel Conveyor Collar on East (+X) Wall at z = +50.0 (world z = 8590!) ---
    # East wall outer face: local x = +79.0 (world x = -7870.5; 41.5 m clear to bottling hall West wall at -7829.0!)
    # Collar stands 0.95 m proud (max x = +79.95 <= +80.5 drawing boundary!)
    CZ = 50.0
    cx_col = E + 0.475
    b.box((cx_col, 4.88, CZ), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
    b.box((cx_col, 9.42, CZ), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
    for pz in (CZ - 2.12, CZ + 2.12):
        b.box((cx_col, 7.15, pz), (0.95, 4.54, 0.28), m["steel_light"], solid=True)
    b.box((E + 0.05, 7.15, CZ), (0.14, 4.30, 3.96), m["steel_dark"])

    # Blank `sign_panel` proudly mounted on South (+Z) truck court face and East (+X) Second St face
    b.box((0.0, 7.80, HZ1 + 0.36), (32.0, 2.20, 0.16), m["sign_panel"])
    b.box((E + 0.36, 7.80, -10.0), (0.16, 2.20, 30.0), m["sign_panel"])

    notes = (
        "Oxgate Glass & Bottling Works: Full-Goods Warehouse (`oxgate_glass_warehouse`, strictly "
        "inside exact 161.0 x 200.0 m rectangle in `tools/plan_oxgate_flats.py` label `warehouse`, "
        "+Z truck court). 158 x 196 x 12.1 m brick-dado & pale ribbed-steel hall with 14 lorry dock "
        "doors, bumpers, 28 yellow bollards standing on the truck court in front of the apron & "
        "continuous steel canopy along +Z facing the Viaduct St truck court, plus an open 5.0..9.3 m "
        "steel conveyor collar (0.95 m proud, 3.96 m wide) on the East (+X) wall (local x = +79.0 / "
        "world x = -7870.5, z = +50.0 / world z = 8590; 41.5 m clear span across Second Street to "
        "bottling hall West wall at world x = -7829.0 for `kit_conveyor_bridge`). Blank `sign_panel` "
        "on +Z and +X. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_glass_warehouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_glass_warehouse", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
