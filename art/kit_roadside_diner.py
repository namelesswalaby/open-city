"""Midwest Kit: streamlined highway roadside diner (`kit_roadside_diner`).

Built to the exact 9.00 x 18.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[8050] east: frontage 9 m along X, depth 18 m along Z; no forecourt/road included).

Features:
  * Exact wall footprint: 9.00 m wide (-4.50 .. +4.50) x 18.00 m deep (-9.00 .. +9.00),
    single-storey streamlined Midwest chrome-and-enamel diner (parapet 4.40 m, central
    rooftop monitor/HVAC crown 5.10 m).
  * Front entrance (+Z): recessed entry porch inside the 18 m footprint with a wide open
    1.50 x 2.30 m doorway beneath a projecting stainless eyebrow canopy, a prominent blank
    sign band (`sign_panel`, 7.60 x 0.90 m), and wrap-around corner dining windows along
    the front, West, and East walls.
  * Walkable interior: checkered/striped diner tile floor, four red-vinyl window booths
    along the West wall plus a front-East corner booth, a long East lunch counter with
    8 chrome stools, pie display, coffee urns, and kitchen pass-through window, and an
    unobstructed 2.70 m wide clear route between booths and counter running straight from
    the front door back past the rear service corridor to an open 1.15 x 2.15 m rear door.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#cfd5da",           # Brushed stainless diner exterior cladding
    "steel_dark": "#7f878f",      # Fluted trim & rooftop mechanicals
    "enamel": "#f0eadc",          # Warm cream porcelain-enamel upper wall band
    "stripe": "#b5362c",          # Classic Midwest diner crimson accent belt
    "teal": "#2f787d",            # Secondary mid-century turquoise stripe
    "sign_panel": "#f5f1e6",      # Blank fascia sign band over front door
    "glass": "#233642",
    "chrome": "#dde2e6",
    "concrete": "#8e8d86",
    "tile": "#e8e3d6",
    "tile_accent": "#c8d4d4",
    "plaster": "#efeae0",
    "booth_red": "#9c2f29",
    "table_top": "#e4dfd2",
    "counter_top": "#d8e3e2",
    "counter_base": "#3b6c70",
    "roof": "#414549",
    "door": "#51585e",
    "lamp_diner": "#fff5d8",
    "dark": "#1d2022",
}

WX, WZ = 9.00, 18.00              # Exact 9.00 x 18.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -4.50 .. +4.50
N, S = -WZ / 2.0, WZ / 2.0        # -9.00 .. +9.00
FRONT_Z = 7.90                    # Sheltered front entry recessed 1.10 m inside S = +9.00
T = 0.24                          # Wall thickness -> 8.52 m clear interior width
FLOOR_Y = 0.10
CEIL_Y = 3.55
ROOF_Y = 3.75
PARAPET_Y = 4.55


def _booth(b, m, cx, cz, x_wall_side):
    """Diner booth (table + two opposing red-vinyl benches) anchored against East (+1) or West (-1) wall."""
    # Table top + pedestal
    b.box((cx, FLOOR_Y + 0.76, cz), (1.30, 0.08, 0.86), m["table_top"], solid=True)
    b.box((cx, FLOOR_Y + 0.38, cz), (0.14, 0.74, 0.14), m["chrome"], solid=True)
    # Two opposing red-vinyl bench seats & backrests
    for sz in (-0.82, 0.82):
        b.box((cx, FLOOR_Y + 0.44, cz + sz), (1.42, 0.16, 0.56), m["booth_red"], solid=True)
        b.box((cx, FLOOR_Y + 0.72, cz + sz + (0.24 if sz > 0 else -0.24)), (1.42, 0.68, 0.14), m["booth_red"], solid=True)
        b.box((cx, FLOOR_Y + 0.20, cz + sz), (1.36, 0.36, 0.46), m["steel_dark"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "steel", "chrome", "tile", "counter_top", "lamp_diner")
    m = {role: oc.mat(role, c, rough=0.24 if role in shiny else 0.86) for role, c in COLOURS.items()}
    b = Build("kit_roadside_diner")
    b.first = m["steel"]

    # --- 1. Concrete Foundation (-0.45 .. +0.10 m) & Diner Tile Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["tile"])
    # Center turquoise-tinted tile aisle stripe guiding from front door straight between booths & counter
    b.box((-0.65, FLOOR_Y + 0.022, 1.40), (1.70, 0.014, 12.20), m["tile_accent"])

    # --- 2. Exterior Perimeter Walls (y = 0.10 .. 4.55 m) ---
    # Front Wall (z = +7.90): open 1.50 x 2.30 m center-left door + flanking wrap-around dining windows
    DOOR_X, DOOR_W, DOOR_H = -0.65, 1.50, 2.30
    f_gaps = [
        (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H),
        (-2.85, 2.30, 1.00, 2.65),          # West corner booth front window
        (2.35, 3.60, 1.00, 2.65),           # East corner booth front window
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, PARAPET_Y, m["enamel"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    # Front glass panes & chrome window trim
    for wx, ww in ((-2.85, 2.30), (2.35, 3.60)):
        b.box((wx, 1.825, FRONT_Z - T / 2.0), (ww, 1.65, 0.05), m["glass"])
        b.hit((wx, 1.825, FRONT_Z - T / 2.0), (ww, 1.65, 0.12))
        b.box((wx, 0.98, FRONT_Z + 0.02), (ww + 0.14, 0.08, 0.10), m["chrome"])
        b.box((wx, 2.68, FRONT_Z + 0.02), (ww + 0.14, 0.08, 0.10), m["chrome"])
    # Chrome door jambs & swung-in diner door leaf
    for sgn in (-1, 1):
        b.box((DOOR_X + sgn * (DOOR_W / 2.0 + 0.04), FLOOR_Y + DOOR_H / 2.0, FRONT_Z + 0.02),
              (0.08, DOOR_H, 0.10), m["chrome"])
    b.box((DOOR_X, FLOOR_Y + DOOR_H + 0.05, FRONT_Z + 0.02), (DOOR_W + 0.16, 0.10, 0.10), m["chrome"])
    b.box((DOOR_X - DOOR_W / 2.0 + 0.04, FLOOR_Y + 1.12, FRONT_Z - T - 0.56), (0.06, 2.22, 1.05), m["door"])

    # West Wall (-4.50): 4 wide booth picture windows along the dining hall
    w_win_zs = (-2.60, 0.20, 3.00, 5.80)
    b.wall("z", W + T / 2.0, N, FRONT_Z, PARAPET_Y, m["enamel"],
           gaps=[(z, 2.20, 1.00, 2.65) for z in w_win_zs], thick=T, bottom=FLOOR_Y)
    for wz in w_win_zs:
        b.box((W + T / 2.0, 1.825, wz), (0.05, 1.65, 2.20), m["glass"])
        b.hit((W + T / 2.0, 1.825, wz), (0.12, 1.65, 2.20))
        b.box((W - 0.02, 0.98, wz), (0.10, 0.08, 2.34), m["chrome"])
        b.box((W - 0.02, 2.68, wz), (0.10, 0.08, 2.34), m["chrome"])

    # East Wall (+4.50): front corner booth window + counter back-bar high windows
    e_win_zs = (5.80, 2.60, -0.40)
    b.wall("z", E - T / 2.0, N, FRONT_Z, PARAPET_Y, m["enamel"],
           gaps=[(5.80, 2.40, 1.00, 2.65), (2.60, 2.20, 1.60, 2.65), (-0.40, 2.20, 1.60, 2.65)],
           thick=T, bottom=FLOOR_Y)
    b.box((E - T / 2.0, 1.825, 5.80), (0.05, 1.65, 2.40), m["glass"])
    b.hit((E - T / 2.0, 1.825, 5.80), (0.12, 1.65, 2.40))
    for wz in (2.60, -0.40):
        b.box((E - T / 2.0, 2.125, wz), (0.05, 1.05, 2.20), m["glass"])
        b.hit((E - T / 2.0, 2.125, wz), (0.12, 1.05, 2.20))

    # Rear Alley Wall (-9.00): open walk-in rear service exit (1.15 x 2.15 m) + kitchen exhaust fan
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["steel"],
           gaps=[(-0.65, 1.15, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((-0.65 - 0.54, FLOOR_Y + 1.05, N + T + 0.52), (0.06, 2.08, 0.96), m["door"])
    b.box((2.10, 2.45, N - 0.06), (1.10, 0.90, 0.14), m["steel_dark"])

    # --- 3. Classic Streamlined Diner Stainless Cladding, Crimson/Teal Stripes, Canopy & Blank Sign Band ---
    # Lower fluted stainless skirt (y = 0.10 .. 0.96) around West, East, and Front bulkhead
    b.box((W - 0.02, 0.53, (N + FRONT_Z) / 2.0), (0.06, 0.86, FRONT_Z - N), m["steel"])
    b.box((E + 0.02, 0.53, (N + FRONT_Z) / 2.0), (0.06, 0.86, FRONT_Z - N), m["steel"])
    b.box((-2.95, 0.53, FRONT_Z + 0.02), (3.00, 0.86, 0.06), m["steel"])
    b.box((2.30, 0.53, FRONT_Z + 0.02), (4.30, 0.86, 0.06), m["steel"])

    # Mid-century crimson & turquoise racing stripes wrapping West, Front, and East parapets!
    for sy, sh, mat_s in ((3.05, 0.20, m["stripe"]), (3.32, 0.12, m["teal"]), (4.32, 0.18, m["stripe"])):
        b.box((W - 0.03, sy, (N + FRONT_Z) / 2.0), (0.06, sh, FRONT_Z - N + 0.06), mat_s)
        b.box((E + 0.03, sy, (N + FRONT_Z) / 2.0), (0.06, sh, FRONT_Z - N + 0.06), mat_s)
        b.box((0.0, sy, FRONT_Z + 0.03), (WX + 0.06, sh, 0.06), mat_s)

    # Front Cantilevered Stainless Canopy (z = +7.90 .. +9.00, strictly within 18.00 m depth!)
    b.box((0.0, 2.98, (FRONT_Z + S) / 2.0), (WX, 0.28, S - FRONT_Z), m["steel"], solid=True)
    b.box((0.0, 3.06, S - 0.02), (WX + 0.04, 0.10, 0.06), m["stripe"])
    b.box((0.0, 2.83, (FRONT_Z + S) / 2.0), (3.60, 0.03, 0.45), m["lamp_diner"])
    # Slender chrome corner canopy support poles inside S = +9.00
    for cx in (-4.32, 4.32):
        b.box((cx, (FLOOR_Y + 2.86) / 2.0, S - 0.16), (0.14, 2.86 - FLOOR_Y, 0.14), m["chrome"], solid=True)

    # Prominent BLANK SIGN BAND (`sign_panel`, 7.60 x 0.90 m) directly above the front canopy & door!
    b.box((0.0, 3.84, FRONT_Z + 0.06), (7.60, 0.84, 0.10), m["sign_panel"])
    b.box((0.0, PARAPET_Y + 0.07, FRONT_Z - T / 2.0), (WX + 0.08, 0.14, T + 0.10), m["chrome"], solid=True)
    b.box((0.0, PARAPET_Y + 0.07, N + T / 2.0), (WX + 0.08, 0.14, T + 0.10), m["chrome"], solid=True)
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.07, (N + FRONT_Z) / 2.0), (T + 0.10, 0.14, FRONT_Z - N), m["chrome"], solid=True)

    # Flat Roof inside Parapets + Streamlined Clerestory/Vent Hood & Rooftop HVAC
    b.box((0.0, ROOF_Y - 0.10, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.24, FRONT_Z - N - 2 * T), m["roof"], solid=True)
    b.box((0.0, ROOF_Y + 0.50, -5.60), (2.40, 0.95, 1.90), m["steel_dark"], solid=True)
    b.box((0.0, ROOF_Y + 0.35, 1.50), (3.20, 0.65, 8.60), m["steel"], solid=True)

    # --- 4. Walkable Diner Interior: Corner Booths, Long Lunch Counter + Stools, Clear 2.70 m Aisle ---
    # Overhead warm fluorescent diner ceiling fixtures
    for lz in (-3.20, 0.20, 3.60, 6.20):
        b.box((-0.65, CEIL_Y - 0.04, lz), (1.40, 0.06, 0.50), m["lamp_diner"])

    # Four Red-Vinyl Window Booths along the West Wall (x = -4.20 .. -2.75 -> inner edge x = -2.75!)
    for bz in (-2.60, 0.20, 3.00, 5.80):
        _booth(b, m, -3.48, bz, -1)

    # Front-East Corner Booth right inside the front-right wrap-around corner glass (z = +5.80, x = +2.75 .. +4.20)
    _booth(b, m, 3.48, 5.80, 1)

    # Long Classic Midwest Lunch Counter along the East Side (z = -3.80 .. +3.60)
    # Counter top edge at x = +1.70, chrome stools at x = +1.25 -> CLEAR AISLE x = -2.75 .. +0.95 (3.70 m! / 2.70 m past stools!)
    b.box((2.15, FLOOR_Y + 0.52, -0.10), (0.86, 1.04, 7.40), m["counter_base"], solid=True)
    b.box((2.10, FLOOR_Y + 1.06, -0.10), (1.02, 0.08, 7.56), m["counter_top"], solid=True)
    # Chrome diner stools tucked neatly in front of counter (x = +1.30)
    for k in range(8):
        sz = -3.20 + k * 0.90
        b.box((1.30, FLOOR_Y + 0.34, sz), (0.09, 0.68, 0.09), m["chrome"])
        b.box((1.30, FLOOR_Y + 0.72, sz), (0.36, 0.10, 0.36), m["booth_red"], solid=True)
    # Back-bar stainless prep counter, pie display case & twin coffee urns along East wall (x = +3.85)
    b.box((3.82, FLOOR_Y + 0.45, -0.10), (0.76, 0.90, 7.20), m["steel"], solid=True)
    b.box((3.82, FLOOR_Y + 1.15, 2.20), (0.50, 0.50, 1.20), m["glass"])          # glass pie case
    for uz in (-0.40, 0.30):
        b.box((3.82, FLOOR_Y + 1.18, uz), (0.36, 0.56, 0.36), m["chrome"])      # coffee urns

    # Rear Kitchen Partition Wall (z = -4.80) with open 1.50 m service corridor & stainless order pass-through
    b.wall("x", -4.80, W + T, E - T, CEIL_Y, m["plaster"],
           gaps=[(-0.65, 1.50, FLOOR_Y, FLOOR_Y + 2.30), (2.20, 2.40, 1.10, 2.15)],
           thick=0.18, bottom=FLOOR_Y)
    b.box((2.20, 1.08, -4.80), (2.46, 0.08, 0.42), m["steel"])                  # pass-through shelf
    # Rear kitchen stainless grill hood & prep table tucked against East side of kitchen (leaving clear route to rear door!)
    b.box((2.50, FLOOR_Y + 0.46, -6.90), (2.20, 0.92, 3.20), m["steel"], solid=True)
    b.box((2.50, 2.40, -6.90), (2.30, 0.70, 3.30), m["steel_dark"])

    notes = (
        "Midwest kit streamlined highway roadside diner (`kit_roadside_diner`, exact 9.00 x 18.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 4.55 m, monitor "
        "5.10 m; zero forecourt/road geometry). Brushed stainless & cream enamel with crimson/teal "
        "stripes, recessed front porch inside footprint with open 1.50 x 2.30 m front door, blank "
        "sign fascia (`sign_panel`, 7.60 x 0.84 m), wrap-around corner dining windows, walkable tiled "
        "dining room with 4 West window booths, front-East corner booth, East Formica lunch counter "
        "with 8 chrome stools, pie case & coffee urns, a 2.70+ m clear main aisle straight through to "
        "the rear service corridor and open 1.15 x 2.15 m rear door. Front faces +Z; zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_roadside_diner", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_roadside_diner", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.2, 0.0)))


if __name__ == "__main__":
    build()
