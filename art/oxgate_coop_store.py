"""Oxgate Downtown Freight Row (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 16,
label `coop`): Farm Co-Op Supply Store (`oxgate_coop_store`).

Chosen: Fitted cleanly inside the `95.0 x 77.0 m` freight-row lot (`x = -7735..-7640`,
`z = 7562..7639`, NW corner clipped by Market Road) at `54.0 x 44.0 m` centered well clear of
the Market Road clip, fronting Depot Street (+Z).
Features: tall corrugated-steel gable-front shed (36.0 x 38.0 m, eaves 7.2 m, ridge 11.8 m),
blank `sign_panel` on front gable, covered timber-and-steel front porch stocked with stacked
pallets and colorful bagged feed/seed sacks flanking a walkable ground-floor farm supply store
(open 2.4 x 2.5 m door & counter), wide sliding steel barn-track door (4.4 x 4.2 m) on the East
warehouse half, plus a farm diesel pump island and yellow steel-mesh propane cylinder exchange
cage on the West apron.

Run with:  python3 art/build.py oxgate_coop_store
Writes mods/base/models/oxgate_coop_store.glb and art/data/oxgate_coop_store.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel_wall": "#c4c7c9",
    "steel_rib": "#9da2a6",
    "roof": "#4a5258",
    "trim_green": "#2e5e3e",
    "concrete": "#9a968e",
    "wood": "#8a663e",
    "pallet": "#9e7a4c",
    "bag_tan": "#c9b386",
    "bag_red": "#b53c32",
    "bag_blue": "#36628c",
    "glass": "#283c4c",
    "steel_dark": "#2d3238",
    "yellow": "#d8a828",
    "propane_white": "#eeece6",
    "diesel_green": "#2c6b3f",
    "door": "#3b434a",
    "sign_panel": "#f2ece0",
    "floor": "#8d8980",
}

# Main steel shed: x = -14.0..+22.0 (36.0 m wide), z = -19.0..+17.0 (36.0 m deep)
# Front porch: z = +17.0..+21.0; West diesel pump & propane cage: x = -26.0..-14.0
SX0, SX1 = -14.0, 22.0
SCX = (SX0 + SX1) / 2.0  # +4.0
SW = SX1 - SX0           # 36.0
SZ0, SZ1 = -19.0, 17.0
SCZ = (SZ0 + SZ1) / 2.0  # -1.0
SD = SZ1 - SZ0           # 36.0
T = 0.32
FY = 0.08
EAVES = 7.20
RISE = 4.60              # ridge 11.80 m


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_coop_store")
    b.first = m["steel_wall"]

    # --- 1. Concrete Foundation Apron & Store/Warehouse Floor ---
    b.box((SCX, (FY - 0.45) / 2.0, 1.0), (SW + 0.6, FY + 0.45, SD + 4.4), m["concrete"], solid=True)
    b.box((SCX, FY + 0.02, SCZ), (SW - 2 * T, 0.04, SD - 2 * T), m["floor"])

    # --- 2. Tall Corrugated-Steel Gable Shed (Store West half, Warehouse East half) ---
    # Front (+Z = +17.0): open store entrance at x = -5.5 (2.4 x 2.5 m), store window x = -10.0, AND wide sliding barn-track door on East warehouse half (x = +12.0, 4.4 x 4.2 m)!
    b.wall("x", SZ1 - T / 2.0, SX0, SX1, EAVES, m["steel_wall"],
           gaps=[(-10.0, 3.60, 0.90, 2.90), (-5.5, 2.40, FY, FY + 2.50), (0.5, 3.60, 0.90, 2.90)],
           thick=T, bottom=FY)
    for wx in (-10.0, 0.5):
        b.box((wx, 1.90, SZ1 - T / 2.0), (3.60, 2.00, 0.08), m["glass"])
        b.hit((wx, 1.90, SZ1 - T / 2.0), (3.60, 2.00, 0.18))
    # Wide sliding barn-track steel warehouse door (mounted on heavy steel overhead track at x = +12.0, slid half-open look!)
    b.box((12.0, 4.55, SZ1 + 0.18), (9.60, 0.18, 0.22), m["steel_dark"])  # overhead sliding track
    b.box((12.0, 2.25, SZ1 + 0.12), (4.60, 4.30, 0.16), m["trim_green"], solid=True)
    b.box((12.0, 2.25, SZ1 + 0.22), (4.40, 0.14, 0.06), m["steel_dark"])
    b.box((12.0, 2.25, SZ1 + 0.22), (0.14, 4.10, 0.06), m["steel_dark"])

    # Side & rear walls + interior partition between walkable store (x = -14..+4) and warehouse (x = +4..+22)
    b.box((SX0 + T / 2.0, (FY + EAVES) / 2.0, SCZ), (T, EAVES - FY, SD), m["steel_wall"], solid=True)
    b.box((SX1 - T / 2.0, (FY + EAVES) / 2.0, SCZ), (T, EAVES - FY, SD), m["steel_wall"], solid=True)
    b.box((SCX, (FY + EAVES) / 2.0, SZ0 + T / 2.0), (SW, EAVES - FY, T), m["steel_wall"], solid=True)
    b.box((4.0, (FY + EAVES) / 2.0, SCZ), (T, EAVES - FY, SD - 2 * T), m["steel_rib"], solid=True)
    # Green steel wainscot band & vertical ribbing
    b.box((SCX, 1.00, SZ0 - 0.04), (SW + 0.08, 1.80, 0.08), m["trim_green"])
    b.box((SX0 - 0.04, 1.00, SCZ), (0.08, 1.80, SD + 0.08), m["trim_green"])
    b.box((SX1 + 0.04, 1.00, SCZ), (0.08, 1.80, SD + 0.08), m["trim_green"])
    # Walkable store interior counter & feed display shelves
    b.box((-5.5, FY + 0.52, 6.0), (8.0, 1.04, 0.90), m["wood"], solid=True)
    for rx in (-11.0, 1.0):
        b.box((rx, FY + 0.95, 9.5), (1.10, 1.90, 9.0), m["wood"], solid=True)

    # Tall Gable Steel Roof (ridge along Z) + Blank Co-Op Gable `sign_panel`!
    b.gable((SCX, EAVES, SCZ), (SW, SD), RISE, m["steel_wall"], ridge="z", ends=m["steel_wall"], solid=True)
    ov_x, ov_z = 0.65, 0.60
    y_tip = EAVES - RISE * (ov_x / (SW / 2.0))
    for sgn in (-1, 1):
        x_tip = SCX + sgn * (SW / 2.0 + ov_x)
        pts = [(SCX, SZ0 - ov_z), (x_tip, SZ0 - ov_z), (x_tip, SZ1 + ov_z), (SCX, SZ1 + ov_z)] if sgn == 1 else \
              [(x_tip, SZ0 - ov_z), (SCX, SZ0 - ov_z), (SCX, SZ1 + ov_z), (x_tip, SZ1 + ov_z)]
        tops = [EAVES + RISE + 0.22, y_tip + 0.22, y_tip + 0.22, EAVES + RISE + 0.22] if sgn == 1 else \
               [y_tip + 0.22, EAVES + RISE + 0.22, EAVES + RISE + 0.22, y_tip + 0.22]
        b.slab(pts, y_tip, EAVES + RISE + 0.22, m["roof"], solid=True, bottom_y=[t - 0.22 for t in tops], top_y=tops)
    b.box((SCX, EAVES + RISE + 0.26, SCZ), (0.36, 0.18, SD + 2 * ov_z), m["trim_green"])
    # Blank Co-Op `sign_panel` prominently mounted on the front (+Z) gable!
    b.box((SCX, 7.60, SZ1 + 0.18), (18.0, 2.20, 0.16), m["sign_panel"])

    # --- 3. Covered Front Porch Stocked with Pallets & Bagged Feed (x = -14..+6, z = +17..+21) ---
    b.slab([(-14.2, SZ1), (6.2, SZ1), (6.2, SZ1 + 4.10), (-14.2, SZ1 + 4.10)], 3.30, 4.30, m["trim_green"], solid=True,
           bottom_y=[4.05, 4.05, 3.30, 3.30], top_y=[4.30, 4.30, 3.55, 3.55])
    for px in (-13.6, -8.5, -2.5, 5.6):
        b.box((px, 1.75, SZ1 + 3.70), (0.20, 3.50, 0.20), m["wood"], solid=True)
    # Stacked pallets & colorful feed/seed sacks along porch (clear of store entrance x = -6.7..-4.3!)
    for px, bmat in ((-11.4, m["bag_tan"]), (-9.6, m["bag_red"]), (-0.5, m["bag_blue"]), (1.8, m["bag_tan"]), (3.9, m["bag_red"])):
        b.box((px, FY + 0.09, SZ1 + 1.45), (1.35, 0.18, 1.25), m["pallet"], solid=True)
        for layer in range(4):
            b.box((px, FY + 0.28 + layer * 0.22, SZ1 + 1.45), (1.18 - layer * 0.04, 0.18, 1.06 - layer * 0.04), bmat, solid=True)

    # --- 4. West Side Apron: Farm Diesel Pump Island & Yellow Propane Cylinder Cage (x = -26..-15) ---
    # Concrete diesel pump island at x = -22.5, z = +8.0
    b.box((-22.5, 0.12, 8.0), (2.40, 0.24, 5.40), m["concrete"], solid=True)
    b.box((-22.5, 1.05, 8.0), (0.95, 1.65, 0.72), m["diesel_green"], solid=True)
    b.box((-22.5, 1.55, 8.38), (0.64, 0.42, 0.06), m["sign_panel"])
    # Small canopy over diesel pump + protective yellow bollards
    b.box((-22.5, 4.35, 8.0), (4.80, 0.26, 6.20), m["roof"], solid=True)
    for pz in (5.80, 10.20):
        b.box((-22.5, 2.20, pz), (0.22, 4.20, 0.22), m["steel_dark"], solid=True)
        # Protective yellow bollards grounded cleanly into grade (-0.05..+1.10 m, zero float!)
        b.box((-22.5, 0.525, pz + (0.65 if pz > 8 else -0.65)), (0.20, 1.15, 0.20), m["yellow"], solid=True)
    # Above-ground cylindrical farm diesel bulk tank behind pump (x = -22.5, z = -3.0)
    b.box((-22.5, 1.45, -3.0), (2.60, 2.30, 5.80), m["steel_wall"], solid=True)
    for tz in (-4.8, -1.2):
        b.box((-22.5, 0.35, tz), (2.80, 0.70, 0.50), m["concrete"], solid=True)

    # Yellow steel-mesh propane cylinder exchange cage against West wall (x = -15.4, z = +12.5)
    PX, PZ = -15.40, 12.50
    b.box((PX, 0.08, PZ), (2.20, 0.16, 4.40), m["concrete"], solid=True)
    for dx in (-0.95, 0.95):
        for dz in (-2.00, 0.0, 2.00):
            b.box((PX + dx, 1.10, PZ + dz), (0.08, 2.08, 0.08), m["yellow"], solid=True)
    b.box((PX, 2.12, PZ), (2.00, 0.08, 4.10), m["yellow"], solid=True)
    b.box((PX, 1.15, PZ), (1.96, 0.06, 4.06), m["yellow"], solid=True)
    # Actual visible steel-mesh grid bars (>= 3.2 cm) across West front face and ends of cage!
    for mz in (-1.5, -1.0, -0.5, 0.5, 1.0, 1.5):
        b.box((PX - 0.95, 1.12, PZ + mz), (0.035, 1.96, 0.035), m["steel_dark"])
    for my in (0.48, 0.82, 1.48, 1.82):
        b.box((PX - 0.95, my, PZ), (0.035, 0.035, 4.00), m["steel_dark"])
        for ez in (-2.00, 2.00):
            b.box((PX, my, PZ + ez), (1.90, 0.035, 0.035), m["steel_dark"])
    # Rows of white 20-lb propane cylinders seated DIRECTLY on concrete pad (0.16 m) and middle shelf (1.18 m)!
    for cz in (-1.4, -0.7, 0.0, 0.7, 1.4):
        for base_y in (0.16, 1.18):
            b.seen.lathe((PX, -(PZ + cz)), [(base_y, 0.20), (base_y + 0.46, 0.20), (base_y + 0.56, 0.08)], 8, m["propane_white"])

    notes = (
        "Oxgate Downtown Freight Row: Farm Co-Op Supply Store (`oxgate_coop_store`, fits inside "
        "95.0 x 77.0 m lot in `tools/plan_oxgate_downtown.py` item 16 label `coop`, Depot St +Z). "
        "Tall corrugated-steel gable shed (36 x 36 m, ridge 11.8 m) with blank gable `sign_panel`, "
        "covered timber porch stocked with pallets and bagged feed flanking a walkable store entry "
        "(2.4 x 2.5 m), wide sliding steel warehouse door on the East half, plus a farm diesel pump "
        "island with bulk tank and yellow propane cylinder exchange cage on the West apron. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_coop_store", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_coop_store", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
