"""Midwest Kit: standalone roadside shoe outlet (`kit_shoe_outlet`).

Built to the exact 30.00 x 20.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[8250] east: frontage 30 m along X, depth 20 m along Z; no forecourt/lot).

Features:
  * Exact wall footprint: 30.00 x 20.00 m (parapet 6.20 m, raised central entrance gable/arch
    canopy tower 7.30 m) in warm tan architectural block, cream stucco upper fascia, and
    burnt-orange / dark-teal outlet accents.
  * Two massive 11.20 x 2.85 m broad display windows flanking an open 2.40 x 2.45 m central
    double doorway (+Z) beneath a blank sign fascia (`sign_panel`, 22.0 x 1.25 m).
  * Walkable retail showroom: warm carpet floor with central wood-look promenade aisle,
    6 parallel stocked shoe-box display racks, 4 padded leather fitting benches with floor
    mirrors, front-West checkout counter, open 2.20 x 2.35 m rear stock-room doorway leading
    into the stock room with box shelving, and an open 1.60 x 2.25 m rear alley door (-Z).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block": "#c6b9a3",           # Warm tan split-face concrete block lower walls
    "stucco": "#eee7d8",          # Cream EIFS upper facade
    "orange": "#c45a28",          # Classic factory-outlet burnt-orange accent stripe
    "teal": "#26545e",            # Deep teal trim & fitting bench leather
    "sign_panel": "#f6f2e8",      # Blank fascia sign band
    "glass": "#253844",
    "bronze": "#3a3530",
    "aluminum": "#b8bfc4",
    "concrete": "#8e8d87",
    "carpet": "#827c72",          # Warm retail carpet floor
    "wood_floor": "#b6956c",      # Central promenade aisle inlay
    "plaster": "#f0ece2",
    "shelf": "#d8d3c8",
    "box_a": "#b53f32",           # Stacked shoe boxes on outlet racks
    "box_b": "#2f5f87",
    "box_c": "#d49a2a",
    "box_d": "#e6e2d6",
    "bench_wood": "#6b4b32",
    "counter": "#4c433c",
    "counter_top": "#e2ddd2",
    "door": "#4c5156",
    "steel": "#747c84",
    "roof": "#3d4145",
    "lamp_shop": "#fff6e0",
    "dark": "#1d1f21",
}

WX, WZ = 30.00, 20.00             # Exact 30.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
T = 0.32
FLOOR_Y = 0.06
CEIL_Y = 4.55
ROOF_Y = 4.75
PARAPET_Y = 6.20
TOWER_Y = 7.30


def _fitting_bench(b, m, cx, cz):
    """Padded double-sided shoe-outlet fitting bench with wooden frame."""
    b.box((cx, FLOOR_Y + 0.22, cz), (2.20, 0.36, 0.68), m["bench_wood"], solid=True)
    b.box((cx, FLOOR_Y + 0.44, cz), (2.26, 0.10, 0.74), m["teal"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "lamp_shop")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_shoe_outlet")
    b.first = m["stucco"]

    # --- 1. Concrete Foundation (-0.45 .. +0.06 m), Carpet Floor & Central Promenade Aisle ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, 0.0), (WX - 2 * T, 0.028, WZ - 2 * T), m["carpet"])
    b.box((0.0, FLOOR_Y + 0.022, 2.00), (4.20, 0.012, 14.80), m["wood_floor"])

    # --- 2. Outer Walls (y = 0.06 .. 6.20 m) with Broad Display Windows (+Z = +10.00) ---
    s_gaps = [
        (-7.80, 11.20, 0.56, 3.45),         # Broad West display window!
        (0.00, 2.40, FLOOR_Y, FLOOR_Y + 2.45),   # Open central double entrance!
        (0.00, 2.40, FLOOR_Y + 2.55, 3.45),
        (7.80, 11.20, 0.56, 3.45),          # Broad East display window!
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["stucco"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Lower tan split-face block bulkhead along front below the broad display windows
    for x0, x1 in ((W, -1.25), (1.25, E)):
        b.box(((x0 + x1) / 2.0, 0.30, S + 0.02), (x1 - x0, 0.50, 0.06), m["block"])
    for wx in (-7.80, 7.80):
        b.box((wx, 2.005, S - T / 2.0), (11.20, 2.89, 0.05), m["glass"])
        b.hit((wx, 2.005, S - T / 2.0), (11.20, 2.89, 0.12))
        b.box((wx, 0.56, S - 0.02), (11.30, 0.08, 0.12), m["bronze"])
        b.box((wx, 3.46, S - 0.02), (11.30, 0.08, 0.12), m["bronze"])
        for mx in (-3.73, 0.0, 3.73):
            b.box((wx + mx, 2.005, S - 0.02), (0.08, 2.89, 0.10), m["bronze"])
        # Low window display shoe plinth right inside each broad display window!
        b.box((wx, FLOOR_Y + 0.28, S - T - 0.55), (9.60, 0.56, 0.85), m["bench_wood"], solid=True)
    b.box((0.0, 3.04, S - T / 2.0), (2.40, 0.84, 0.05), m["glass"])
    b.hit((0.0, 3.04, S - T / 2.0), (2.40, 0.84, 0.12))
    for ds in (-1, 1):
        b.box((ds * 1.15, FLOOR_Y + 1.20, S - T - 0.54), (0.06, 2.38, 1.00), m["bronze"])

    # West, East & Rear North Walls (side walls stop at S-T so front stucco owns front corners cleanly!)
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf - sgn * (T / 2.0), (FLOOR_Y + PARAPET_Y) / 2.0, (N + S - T) / 2.0),
              (T, PARAPET_Y - FLOOR_Y, (S - T) - N), m["block"], solid=True)
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["block"],
           gaps=[(0.00, 1.60, FLOOR_Y, FLOOR_Y + 2.25), (9.50, 2.80, FLOOR_Y, FLOOR_Y + 2.75)],
           thick=T, bottom=FLOOR_Y)
    for ds in (-1, 1):
        b.box((ds * 0.76, FLOOR_Y + 1.10, N + T + 0.42), (0.06, 2.20, 0.78), m["door"])
    b.box((9.50, FLOOR_Y + 1.375, N + T / 2.0), (2.80, 2.75, 0.12), m["steel"], solid=True)

    # --- 3. Raised Central Entry Canopy Arch, Blank Sign Band (`sign_panel`) & Flat Roof ---
    b.box((0.0, (PARAPET_Y + TOWER_Y) / 2.0, S - T / 2.0), (8.60, TOWER_Y - PARAPET_Y, T + 0.08), m["stucco"], solid=True)
    b.box((0.0, TOWER_Y - 0.12, S + 0.06), (8.80, 0.22, 0.14), m["orange"])
    b.box((0.0, 3.65, S + 0.35), (5.20, 0.22, 0.70), m["teal"])              # Entry canopy eyebrow
    # Prominent BLANK SIGN PANEL (`sign_panel`, 22.00 x 1.25 m) & orange/teal outlet fascia stripes
    b.box((0.0, 5.05, S + 0.05), (22.00, 1.25, 0.10), m["sign_panel"])
    b.box((0.0, 4.18, S + 0.04), (WX + 0.08, 0.20, 0.08), m["orange"])
    b.box((0.0, 5.95, S + 0.04), (WX + 0.08, 0.18, 0.08), m["teal"])
    # Flat dark roof inside aluminum-coped parapets & rooftop HVAC
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.06, S - T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    b.box((0.0, PARAPET_Y + 0.06, N + T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"])
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.06, 0.0), (T + 0.10, 0.12, WZ), m["aluminum"])
    b.box((-6.00, ROOF_Y + 0.45, -4.00), (2.20, 0.85, 1.80), m["steel"])

    # --- 4. Walkable Shoe Outlet Interior: Shoe Racks, 4 Fitting Benches, Checkout & Rear Stock Room ---
    # Rear Stock Room Partition Wall (z = -5.40) with OPEN 2.20 x 2.35 m Stock Room Door at x = 0.0!
    b.wall("x", -5.40, W + T, E - T, CEIL_Y, m["plaster"],
           gaps=[(0.00, 2.20, FLOOR_Y, FLOOR_Y + 2.35)], thick=0.22, bottom=FLOOR_Y)
    # Double swung-in stock room doors framing the open doorway
    for ds in (-1, 1):
        b.box((ds * 1.05, FLOOR_Y + 1.15, -5.40 - 0.54), (0.06, 2.30, 0.96), m["teal"])

    # Six Parallel Shoe-Box Display Racks (3 West, 3 East; leaving broad 4.2 m center & 2.6 m side aisles!)
    box_mats = (m["box_a"], m["box_b"], m["box_c"], m["box_d"])
    for idx, gx in enumerate((-12.20, -8.40, -3.60, 3.60, 8.40, 12.20)):
        b.box((gx, FLOOR_Y + 0.82, 0.60), (0.86, 1.64, 8.40), m["shelf"], solid=True)
        for k, sy in enumerate((0.40, 0.86, 1.32)):
            b.box((gx, FLOOR_Y + sy, 0.60), (0.94, 0.24, 7.90), box_mats[(idx + k) % 4])

    # Four Padded Shoe-Fitting Benches placed in the wide fitting bays (x = +-6.00 at z = +2.80 & -1.60)
    for bx in (-6.00, 6.00):
        for bz in (2.80, -1.60):
            _fitting_bench(b, m, bx, bz)

    # Front-West Checkout Counter tucked cleanly at x = -11.2, z = +6.6 (clear of central aisle & display risers!)
    b.box((-11.20, FLOOR_Y + 0.50, 6.60), (4.60, 1.00, 0.88), m["counter"], solid=True)
    b.box((-11.20, FLOOR_Y + 1.02, 6.60), (4.76, 0.08, 1.02), m["counter_top"], solid=True)
    # Rear Stock Room Box Shelving flanking the straight route to rear alley door (x = +-7.0, z = -7.8)
    for sx in (-8.00, 8.00):
        b.box((sx, FLOOR_Y + 1.10, -7.80), (7.60, 2.20, 0.90), m["steel"], solid=True)
    for lx in (-9.0, 0.0, 9.0):
        for lz in (-2.0, 4.2):
            b.box((lx, CEIL_Y - 0.04, lz), (2.40, 0.06, 0.65), m["lamp_shop"])

    notes = (
        "Midwest kit standalone roadside shoe outlet (`kit_shoe_outlet`, exact 30.00 x 20.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 6.20 m, raised "
        "entry arch 7.30 m; no forecourt). Two broad 11.20 x 2.89 m display windows with interior "
        "display risers flanking an open 2.40 x 2.45 m central double entrance (+Z) beneath a blank "
        "`sign_panel` (22.0 x 1.25 m). Walkable carpeted showroom with central wood promenade aisle, "
        "6 stocked shoe-box racks, 4 padded fitting benches, front-West checkout counter, open "
        "2.20 x 2.35 m rear stock-room double doorway, stock room shelving, and open 1.60 x 2.25 m "
        "rear delivery door (-Z). Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shoe_outlet", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shoe_outlet", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 3.0, 0.0)))


if __name__ == "__main__":
    build()
