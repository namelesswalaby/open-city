"""Midwest Kit: drive-through automatic tunnel car wash (`kit_tunnel_wash`).

Built to the exact 10.00 x 26.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[8250] west: frontage 10 m along X, depth 26 m along Z; no forecourt/drive included).

Vehicle & walk-in clearances (verified against Borg 220: 1.98 x 5.90 m collision, 2.73 m
visible mirrors, 6.27 m visible length, 1.90 m tall):
  * Both tunnel ends (+Z entry, -Z exit) are wide open: 4.20 m wide x 3.40 m tall
    centred at x = +1.55 (x = -0.55 .. +3.65), clearing Borg 220 mirrors by 0.735 m/side,
    collision width by 1.11 m/side, and cab roof by 1.50 m.
  * Clear interior tunnel envelope: 6.10 m wide x 25.44 m long x 4.40 m ceiling.
  * Non-solid floor conveyor guide rails set outboard at x = +1.55 +- 1.18 m (2.36 m clear
    between rails); side brush drums set outboard at +-1.85 m (0.485 m past visible mirrors);
    suspended cloth mitter curtains & exit blower nozzles hang at y = 2.55 .. 3.55 m
    (0.65 m clear above the 1.90 m Borg 220 roof, non-solid).
  * West equipment & attendant office wing (x = -5.00 .. -1.60) with open 1.15 x 2.20 m
    front office door (+Z), service counter, and glazed observation windows into the tunnel.
  * Blank sign fascia (`sign_panel`, 8.80 x 1.10 m) over the South entrance arch.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block": "#e5e6e1",           # Painted white-cream cinderblock wash bay walls
    "brick": "#8d969e",           # Pale slate lower splash wainscot
    "blue": "#1f5f8b",            # Classic car-wash cobalt-blue stripe & arch frames
    "yellow": "#d9a528",          # Safety yellow bollards & fascia stripe
    "sign_panel": "#f5f2e8",      # Blank sign fascia above front entry
    "glass": "#28404f",           # East & office observation windows
    "aluminum": "#b8bfc4",
    "concrete": "#8b8c88",
    "concrete_wet": "#676c70",    # Wet tunnel wash floor lane
    "tile": "#dcd9cf",            # Office floor tile
    "rail": "#4a5259",            # Conveyor guide rails
    "curtain_a": "#2b7cb3",       # Suspended blue wash mitter curtains
    "curtain_b": "#d44b3c",       # Suspended red-orange wash curtains
    "brush": "#358f74",           # Side rotary brush bristles
    "steel": "#646d75",           # Overhead dryer blowers & equipment tanks
    "roof": "#3d4247",
    "door": "#424a52",
    "counter": "#5c4d3e",
    "lamp_wash": "#eef8ff",
    "dark": "#1c2024",
}

WX, WZ = 10.00, 26.00             # Exact 10.00 x 26.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -5.00 .. +5.00
N, S = -WZ / 2.0, WZ / 2.0        # -13.00 .. +13.00
T = 0.28                          # Outer masonry wall thickness
PART_X = -1.65                    # Partition wall separating West office from East wash tunnel
BAY_CX = 1.55                     # Tunnel drive-through centerline (+1.55)
BAY_W, BAY_H = 4.20, 3.40         # Wide open drive-through ends (x = -0.55 .. +3.65)
FLOOR_Y = 0.06                    # Low drive-in concrete slab
CEIL_Y = 4.45
ROOF_Y = 4.65
PARAPET_Y = 5.85


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "concrete_wet", "lamp_wash", "steel")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_tunnel_wash")
    b.first = m["block"]

    # --- 1. Concrete Drive-Through Foundation Slab (-0.45 .. +0.06 m) & Wet Wash Lane ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Wet center drive-through lane strip (non-solid visual inlay +0.012 m above concrete)
    b.box((BAY_CX, FLOOR_Y + 0.012, 0.0), (BAY_W + 0.40, 0.024, WZ - 0.20), m["concrete_wet"])
    # Office tile floor in West wing (x = -4.72 .. -1.80, z = +1.00 .. +12.72)
    b.box((-3.26, FLOOR_Y + 0.014, 6.80), (2.90, 0.028, 11.40), m["tile"])

    # --- 2. Outer Perimeter Walls (South Entry +Z, North Exit -Z, East Window Wall, West Wall) ---
    # South Front Wall (z = +13.00): OPEN 4.20 x 3.40 m tunnel entry + OPEN 1.15 x 2.20 m office door (-3.30)
    s_gaps = [
        (BAY_CX, BAY_W, FLOOR_Y, FLOOR_Y + BAY_H),
        (-3.30, 1.15, FLOOR_Y, FLOOR_Y + 2.20),
        (-3.30, 1.40, FLOOR_Y + 2.40, FLOOR_Y + 3.20),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["block"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Tunnel entry steel jambs, safety yellow bumper bollards (outside 4.20 m clear opening!) & header
    for sgn in (-1, 1):
        b.box((BAY_CX + sgn * (BAY_W / 2.0 + 0.08), FLOOR_Y + BAY_H / 2.0, S + 0.02), (0.16, BAY_H, 0.14), m["blue"])
        b.box((BAY_CX + sgn * (BAY_W / 2.0 + 0.24), FLOOR_Y + 0.55, S + 0.16), (0.18, 1.10, 0.18), m["yellow"], solid=True)
    b.box((BAY_CX, FLOOR_Y + BAY_H + 0.10, S + 0.04), (BAY_W + 0.36, 0.20, 0.16), m["yellow"])
    # Swung-in office door leaf + transom glass
    b.box((-3.82, FLOOR_Y + 1.08, S - T - 0.54), (0.06, 2.14, 1.02), m["door"])
    b.box((-3.30, FLOOR_Y + 2.80, S - T / 2.0), (1.40, 0.80, 0.05), m["glass"])
    b.hit((-3.30, FLOOR_Y + 2.80, S - T / 2.0), (1.40, 0.80, 0.12))

    # North Rear Exit Wall (z = -13.00): matching wide OPEN 4.20 x 3.40 m tunnel exit!
    n_gaps = [(BAY_CX, BAY_W, FLOOR_Y, FLOOR_Y + BAY_H)]
    b.wall("x", N + T / 2.0, W, E, PARAPET_Y, m["block"], gaps=n_gaps, thick=T, bottom=FLOOR_Y)
    for sgn in (-1, 1):
        b.box((BAY_CX + sgn * (BAY_W / 2.0 + 0.08), FLOOR_Y + BAY_H / 2.0, N - 0.02), (0.16, BAY_H, 0.14), m["blue"])
    b.box((BAY_CX, FLOOR_Y + BAY_H + 0.10, N - 0.04), (BAY_W + 0.36, 0.20, 0.16), m["yellow"])
    # Closed rear equipment-room door on West half (-3.30)
    b.box((-3.30, FLOOR_Y + 1.10, N - 0.04), (1.20, 2.20, 0.12), m["door"])

    # East Street/Tunnel Observation Wall (x = +5.00): 5 wide glass bays showing cars moving through!
    e_win_zs = (-8.40, -4.20, 0.00, 4.20, 8.40)
    b.wall("z", E - T / 2.0, N, S, PARAPET_Y, m["block"],
           gaps=[(z, 3.20, 1.15, 3.30) for z in e_win_zs], thick=T, bottom=FLOOR_Y)
    for wz in e_win_zs:
        b.box((E - T / 2.0, 2.225, wz), (0.05, 2.15, 3.20), m["glass"])
        b.hit((E - T / 2.0, 2.225, wz), (0.12, 2.15, 3.20))
        b.box((E + 0.02, 1.12, wz), (0.10, 0.08, 3.34), m["aluminum"])
        b.box((E + 0.02, 3.33, wz), (0.10, 0.08, 3.34), m["aluminum"])

    # West Wall (x = -5.00): solid utility wall with upper clerestory vents & side office window
    b.wall("z", W + T / 2.0, N, S, PARAPET_Y, m["block"],
           gaps=[(8.60, 2.40, 1.15, 2.85)], thick=T, bottom=FLOOR_Y)
    b.box((W + T / 2.0, 2.00, 8.60), (0.05, 1.70, 2.40), m["glass"])
    b.hit((W + T / 2.0, 2.00, 8.60), (0.12, 1.70, 2.40))

    # --- 3. Cobalt-Blue & Yellow Car-Wash Fascia Stripes, Blank Sign Panel & Flat Roof ---
    # Prominent BLANK SIGN BAND (`sign_panel`, 8.80 x 1.10 m) across South parapet over entry!
    b.box((0.0, 4.92, S + 0.04), (8.80, 1.10, 0.10), m["sign_panel"])
    for sy, sh, mat_s in ((4.12, 0.24, m["blue"]), (5.62, 0.20, m["blue"]), (3.92, 0.10, m["yellow"])):
        b.box((0.0, sy, S + 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((0.0, sy, N - 0.03), (WX + 0.06, sh, 0.06), mat_s)
        b.box((E + 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
        b.box((W - 0.03, sy, 0.0), (0.06, sh, WZ + 0.06), mat_s)
    # Coping caps along all 4 parapets & dark flat roof deck inside
    b.box((0.0, ROOF_Y - 0.10, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.06, S - T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"], solid=True)
    b.box((0.0, PARAPET_Y + 0.06, N + T / 2.0), (WX + 0.08, 0.12, T + 0.10), m["aluminum"], solid=True)
    for sx in (W + T / 2.0, E - T / 2.0):
        b.box((sx, PARAPET_Y + 0.06, 0.0), (T + 0.10, 0.12, WZ), m["aluminum"], solid=True)
    # Rooftop water-reclaim tank & blower exhaust hood
    b.box((-2.80, ROOF_Y + 0.55, -5.00), (2.20, 1.05, 3.20), m["steel"], solid=True)

    # --- 4. Interior Partition (West Office & Equipment Room) ---
    # Wall at x = PART_X (-1.65) with viewing glass looking from office into the wash tunnel!
    b.wall("z", PART_X, N + T, S - T, CEIL_Y, m["block"],
           gaps=[(8.40, 3.20, 1.15, 2.80), (3.80, 3.20, 1.15, 2.80)], thick=0.22, bottom=FLOOR_Y)
    for wz in (8.40, 3.80):
        b.box((PART_X, 1.975, wz), (0.05, 1.65, 3.20), m["glass"])
        b.hit((PART_X, 1.975, wz), (0.12, 1.65, 3.20))
    # Office service counter tucked on the West side (x = -4.20) leaving clear walk-in path!
    b.box((-4.20, FLOOR_Y + 0.50, 7.60), (0.85, 1.00, 3.60), m["counter"], solid=True)
    b.box((-3.26, CEIL_Y - 0.06, 6.80), (1.40, 0.06, 4.50), m["lamp_wash"])

    # --- 5. Tunnel Wash Equipment: Guide Rails, Arches, Outboard Brushes & High Suspended Curtains ---
    # All tunnel moving/cloth/rail parts are non-solid (`solid=False`) AND physically clear of the
    # Borg 220 (1.98 m collision / 2.73 m mirrors / 1.90 m tall) so vehicles roll straight through!
    # Low conveyor guide rails along tunnel floor (x = BAY_CX +- 1.18 -> 2.36 m clear between rails!)
    for sgn in (-1, 1):
        b.box((BAY_CX + sgn * 1.18, FLOOR_Y + 0.06, 0.0), (0.14, 0.12, WZ - 0.60), m["rail"])
        b.box((BAY_CX + sgn * 1.18, FLOOR_Y + 0.13, 0.0), (0.10, 0.03, WZ - 0.60), m["yellow"])

    # Four overhead wash/rinse/blower gantry arches (clear inner span 4.60 m, beam at y = 3.65 m)
    for az in (8.20, 2.20, -3.60, -9.20):
        for sgn in (-1, 1):
            b.box((BAY_CX + sgn * 2.40, 1.90, az), (0.20, 3.68, 0.24), m["blue"])
        b.box((BAY_CX, 3.74, az), (5.00, 0.24, 0.28), m["blue"])
        # Bright waterproof tunnel ceiling lights between arches
        b.box((BAY_CX, CEIL_Y - 0.08, az - 2.60 if az > -8 else az + 2.60), (2.20, 0.06, 0.50), m["lamp_wash"])

    # Suspended cloth mitter curtains hanging from overhead bars at y = 2.55 .. 3.55 m (0.65 m ABOVE Borg roof!)
    for idx, cz in enumerate((6.00, 4.40, -1.20, -6.20)):
        c_mat = m["curtain_a"] if idx % 2 == 0 else m["curtain_b"]
        b.box((BAY_CX, 3.62, cz), (4.00, 0.10, 0.12), m["steel"])
        for k in range(7):
            cx = BAY_CX - 1.50 + k * 0.50
            b.box((cx, 3.05, cz), (0.34, 1.00, 0.06), c_mat)

    # Side rotary wash brush drums set cleanly outboard at x = BAY_CX +- 2.02 m (clear of 2.73 m mirrors!)
    for bz in (0.40, -5.20):
        for sgn in (-1, 1):
            bx = BAY_CX + sgn * 2.02
            b.seen.lathe((bx, -bz), [(0.35, 0.34), (2.35, 0.34)], 10, m["brush"])
            b.box((bx, 2.95, bz), (0.16, 1.15, 0.16), m["steel"])

    # Exit dryer blower nozzles suspended at z = -9.20 (y = 2.65 .. 3.55 m, 0.75 m clear above Borg roof!)
    for nx in (BAY_CX - 1.10, BAY_CX, BAY_CX + 1.10):
        b.box((nx, 3.12, -9.20), (0.76, 0.86, 0.54), m["steel"])
        b.box((nx, 2.66, -9.20), (0.62, 0.14, 0.36), m["yellow"])

    notes = (
        "Midwest kit drive-through tunnel car wash (`kit_tunnel_wash`, exact 10.00 x 26.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`, parapet 5.85 m; no "
        "forecourt/drive). Wide open drive-through ends (+Z entry, -Z exit) 4.20 m wide x 3.40 m "
        "tall centred at x = +1.55 (clears Borg 220 2.73 m mirrors by 0.735 m/side, 1.98 m "
        "collision width by 1.11 m/side, 1.90 m cab roof by 1.50 m). Non-solid floor conveyor "
        "guide rails (2.36 m clear), outboard side brushes (3.36 m clear), overhead spray arches, "
        "high suspended mitter curtains (y >= 2.55 m, 0.65 m clear above Borg 220), and exit "
        "blowers. Walk-in West attendant office (open 1.15 x 2.20 m front door) with viewing "
        "windows into the tunnel; blank `sign_panel` (8.80 x 1.10 m) over entry. Front faces +Z; "
        "zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_tunnel_wash", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_tunnel_wash", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
