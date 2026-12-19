"""Midwest Kit: low-roofed fast-food / drive-in cafe with pickup window and order counter (`kit_drive_in_cafe`).

Built to the exact 12.00 x 20.00 m Crossroads strip/drag footprint (`tools/plan_oxgate_crossroads.py`,
repeated three times at STRIP[7750] east, STRIP[8050] west, and Main south; no forecourt/drive).

Features:
  * Wall box 12.00 x 19.00 m (z = -10.00 .. +9.00) with 1.00 m covered front roof apron to
    z = +10.00 (total 12.00 x 20.00 m footprint); low trapezoidal mansard roof (eaves 3.30 m,
    crown 4.55 m) in warm dark-terracotta standing seam over buff brick & cream stucco.
  * Blank sign fascia (`sign_panel`, 9.20 x 0.85 m) on the front mansard slope over the
    open 1.80 x 2.30 m walk-in entrance (+Z) and wrap-around dining-room windows.
  * West drive-thru side (-X): sliding pickup window (z = -1.80) and rear pay/order window
    (z = -5.40) under a 0.70 m rain hood at y = 2.95 m (1.05 m clear above a Borg 220).
  * Walkable interior: tiled dining lobby with 6 tables along the East & West windows,
    a wide 4.40 m unobstructed central path straight from the front doors to the 7.40 m
    order counter with twin registers and blank overhead menu board (`sign_panel`), plus
    an open rear staff alley door (1.15 x 2.15 m on -Z).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b07c55",           # Warm Midwest tan-buff fast-food brick
    "stucco": "#ece5d5",          # Cream upper wall band
    "roof": "#7c3b2c",            # Low terracotta-rust mansard roof
    "roof_flat": "#3d4145",       # Recessed flat roof deck behind mansard
    "accent": "#d49a2a",          # Warm mustard-gold fascia trim stripe
    "sign_panel": "#f5f1e6",      # Blank front sign band & interior menu board
    "glass": "#253844",
    "aluminum": "#b4bbc0",
    "bronze": "#3a352f",
    "concrete": "#8e8d87",
    "tile": "#d6c5b0",            # Warm quarry-tile dining floor
    "tile_path": "#e5ddd0",       # Lighter central queue path tile
    "plaster": "#efeae0",
    "counter": "#6b4732",
    "counter_top": "#dfd9cc",
    "seat": "#b04832",
    "table": "#e4ded2",
    "steel": "#8e969e",
    "door": "#4a433d",
    "door_leaf": "#3a352f",       # The front door leaves (the bronze's colour)
    "lamp_cafe": "#fff6dd",
    "dark": "#1d1f21",
}

WX, WZ = 12.00, 20.00             # Exact 12.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -6.00 .. +6.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
FRONT_Z = 9.00                    # Recessed 1.00 m under the low front overhang (to z = +10.00)
T = 0.28
FLOOR_Y = 0.08
EAVE_Y = 3.30
CROWN_Y = 4.55


def _table_set(b, m, cx, cz):
    """Compact fast-food 4-seat booth/table set tucked along a window wall."""
    b.box((cx, FLOOR_Y + 0.74, cz), (1.20, 0.07, 0.84), m["table"], solid=True)
    b.box((cx, FLOOR_Y + 0.37, cz), (0.12, 0.72, 0.12), m["bronze"], solid=True)
    for sz in (-0.70, 0.70):
        b.box((cx, FLOOR_Y + 0.44, cz + sz), (1.16, 0.10, 0.40), m["seat"], solid=True)
        b.box((cx, FLOOR_Y + 0.22, cz + sz), (0.10, 0.42, 0.10), m["bronze"])


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "steel", "lamp_cafe", "counter_top")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("kit_drive_in_cafe")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.08 m) & Quarry-Tile Dining Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.028, FRONT_Z - N - 2 * T), m["tile"])
    # Lighter central tile walkway from front door straight to order counter
    b.box((0.0, FLOOR_Y + 0.022, 4.60), (3.40, 0.014, 8.20), m["tile_path"])

    # --- 2. Outer Walls (y = 0.08 .. 3.30 m) ---
    # South Front Wall (z = +9.00): OPEN 1.80 x 2.30 m central double door + wide flanking dining glass
    s_gaps = [
        (-3.55, 3.80, 0.82, 2.88),
        (0.00, 1.80, FLOOR_Y, FLOOR_Y + 2.30),
        (0.00, 1.80, FLOOR_Y + 2.38, 2.88),
        (3.55, 3.80, 0.82, 2.88),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W, E, EAVE_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    for wx in (-3.55, 3.55):
        b.box((wx, 1.85, FRONT_Z - T / 2.0), (3.80, 2.06, 0.05), m["glass"])
        b.hit((wx, 1.85, FRONT_Z - T / 2.0), (3.80, 2.06, 0.12))
        b.box((wx, 0.82, FRONT_Z - 0.02), (3.88, 0.07, 0.12), m["bronze"])
        b.box((wx, 2.89, FRONT_Z - 0.02), (3.88, 0.07, 0.12), m["bronze"])
        b.box((wx, 1.85, FRONT_Z - 0.02), (0.07, 2.06, 0.10), m["bronze"])
    b.box((0.0, 2.66, FRONT_Z - T / 2.0), (1.80, 0.44, 0.05), m["glass"])
    b.hit((0.0, 2.66, FRONT_Z - T / 2.0), (1.80, 0.44, 0.12))
    # Swung-in double door leaves clear of the 1.80 m opening. Their own role (`door_leaf`, the bronze's colour) so a
    # branch can hide them and hang its own shut doors (Gully's: mods/base/scripts/gullys_finish.gd, NOW item 650).
    for ds in (-1, 1):
        b.box((ds * 0.86, FLOOR_Y + 1.14, FRONT_Z - T - 0.45), (0.06, 2.24, 0.84), m["door_leaf"])

    # East Dining Wall (+6.00): 3 wide picture windows along the dining booths
    e_win_zs = (6.80, 3.80, 0.80)
    b.wall("z", E - T / 2.0, N, FRONT_Z, EAVE_Y, m["brick"],
           gaps=[(z, 2.40, 0.82, 2.88) for z in e_win_zs], thick=T, bottom=FLOOR_Y)
    for wz in e_win_zs:
        b.box((E - T / 2.0, 1.85, wz), (0.05, 2.06, 2.40), m["glass"])
        b.hit((E - T / 2.0, 1.85, wz), (0.12, 2.06, 2.40))
        b.box((E + 0.02, 0.82, wz), (0.10, 0.07, 2.48), m["bronze"])
        b.box((E + 0.02, 2.89, wz), (0.10, 0.07, 2.48), m["bronze"])

    # West Drive-Thru Side Wall (-6.00): dining windows (front) + DRIVE-THRU PICKUP WINDOW (-1.80) + PAY WINDOW (-5.40)
    w_gaps = [
        (6.80, 2.40, 0.82, 2.88),
        (3.80, 2.40, 0.82, 2.88),
        (-1.80, 1.90, 1.12, 2.32),          # Drive-thru pickup window
        (-5.40, 1.40, 1.12, 2.32),          # Drive-thru pay/order window
    ]
    b.wall("z", W + T / 2.0, N, FRONT_Z, EAVE_Y, m["brick"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for wz in (6.80, 3.80):
        b.box((W + T / 2.0, 1.85, wz), (0.05, 2.06, 2.40), m["glass"])
        b.hit((W + T / 2.0, 1.85, wz), (0.12, 2.06, 2.40))
    # Drive-thru pickup & pay windows with projecting stainless service ledges & protective rain hood
    for wz, ww in ((-1.80, 1.90), (-5.40, 1.40)):
        b.box((W + T / 2.0, 1.72, wz), (0.05, 1.20, ww), m["glass"])
        b.hit((W + T / 2.0, 1.72, wz), (0.12, 1.20, ww))
        b.box((W - 0.14, 1.12, wz), (0.34, 0.10, ww + 0.20), m["aluminum"], solid=True)
        b.box((W - 0.04, 2.34, wz), (0.14, 0.08, ww + 0.16), m["bronze"])
    # Drive-thru overhead rain canopy hood at y = 2.95 m (1.05 m clear above Borg 220 roof; 0.70 m wide)
    b.box((W - 0.35, 3.00, -3.40), (0.70, 0.18, 6.20), m["roof"], solid=True)
    b.box((W - 0.35, 2.89, -1.80), (0.35, 0.04, 1.40), m["lamp_cafe"])

    # North Rear Service Wall (-10.00): open 1.15 x 2.15 m staff alley door + exhaust vent
    b.wall("x", N + T / 2.0, W, E, EAVE_Y, m["brick"],
           gaps=[(4.20, 1.15, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((4.20 - 0.52, FLOOR_Y + 1.05, N + T + 0.50), (0.06, 2.08, 0.94), m["door"])
    b.box((-2.20, 2.35, N - 0.06), (1.30, 0.90, 0.14), m["steel"])

    # --- 3. Low Overhanging Mansard Roof (eaves 3.30 .. crown 4.55 m) & Blank Sign Band ---
    # Deep soffit overhang reaching z = +10.00 on Front (+1.00 m sheltered walkway) and +0.30 m on sides/back
    b.box((0.0, EAVE_Y + 0.08, (N + S) / 2.0), (WX + 0.50, 0.16, WZ + 0.30), m["stucco"], solid=True)
    b.box((0.0, EAVE_Y - 0.01, FRONT_Z + 0.50), (3.80, 0.04, 0.40), m["lamp_cafe"])
    # Slender corner canopy posts on Front apron (inside 12 x 20 m footprint!)
    for cx in (-5.75, 5.75):
        b.box((cx, (FLOOR_Y + EAVE_Y) / 2.0, S - 0.18), (0.22, EAVE_Y - FLOOR_Y, 0.22), m["brick"], solid=True)
    # Tapered low mansard roof shell (y = 3.38 .. 4.55 m)
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.08, WX + 0.56, WZ + 0.34),
                 (0.0, 0.0, CROWN_Y, WX - 1.10, WZ - 1.30), m["roof"],
                 faces={"top": m["roof_flat"]})
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.08, WX + 0.56, WZ + 0.34),
                  (0.0, 0.0, CROWN_Y, WX - 1.10, WZ - 1.30), m["brick"])
    # Accent gold trim stripe along lower mansard skirt
    b.box((0.0, EAVE_Y + 0.22, S + 0.18), (WX + 0.60, 0.14, 0.08), m["accent"])
    b.box((0.0, EAVE_Y + 0.22, N - 0.18), (WX + 0.60, 0.14, 0.08), m["accent"])
    for sx in (W - 0.29, E + 0.29):
        b.box((sx, EAVE_Y + 0.22, 0.0), (0.08, 0.14, WZ + 0.38), m["accent"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 9.20 x 0.85 m) mounted vertically on the Front mansard face!
    b.box((0.0, 3.98, S - 0.06), (9.20, 0.85, 0.24), m["sign_panel"])
    # Rooftop HVAC & kitchen exhaust hood tucked low on the roof crown
    b.box((0.0, CROWN_Y + 0.38, -4.50), (2.40, 0.72, 1.80), m["steel"])

    # --- 4. Walkable Interior: Dining Tables, Wide Clear Aisle, Order Counter & Blank Menu Board ---
    # 6 Dining tables along West & East windows (x = +-4.45 -> inner edge +-3.85 -> 7.70 m wide open center!)
    for tz in (6.80, 4.20, 1.60):
        _table_set(b, m, -4.45, tz)
        _table_set(b, m, 4.45, tz)
    # Full-width Front Order Counter (z = -0.35, x = -3.80 .. +3.60) with open corridor at East (+3.60 .. +5.65)
    b.box((-0.10, FLOOR_Y + 0.52, -0.35), (7.40, 1.04, 0.88), m["counter"], solid=True)
    b.box((-0.10, FLOOR_Y + 1.06, -0.35), (7.56, 0.08, 1.02), m["counter_top"], solid=True)
    # Twin cash registers on counter
    for rx in (-1.60, 1.40):
        b.box((rx, FLOOR_Y + 1.24, -0.35), (0.48, 0.30, 0.42), m["dark"])
    # Blank overhead menu board behind counter (`sign_panel`)
    b.box((-0.10, 2.48, -2.20), (6.40, 0.86, 0.14), m["sign_panel"])
    # Rear kitchen prep island & fryer/grill hood tucked cleanly behind counter (leaving East hall clear to rear door!)
    b.box((-1.60, FLOOR_Y + 0.46, -5.00), (4.60, 0.92, 2.60), m["steel"], solid=True)
    b.box((-1.60, 2.38, -5.00), (4.70, 0.65, 2.70), m["bronze"])
    for lz in (1.80, 5.40):
        b.box((0.0, EAVE_Y - 0.04, lz), (3.20, 0.06, 0.60), m["lamp_cafe"])

    notes = (
        "Midwest kit low-roofed drive-in / fast-food cafe (`kit_drive_in_cafe`, exact 12.00 x 20.00 m "
        "Crossroads footprint repeated 3x in `tools/plan_oxgate_crossroads.py`; no forecourt/drive). "
        "Wall box 12.00 x 19.00 m plus 1.00 m front canopy overhang under a low terracotta mansard "
        "roof (eaves 3.30 m, crown 4.55 m; 0.70 m West drive-thru window rain hood at y = 2.95 m, "
        "1.05 m clear above Borg 220). Open 1.80 x 2.30 m front entrance (+Z), blank `sign_panel` "
        "(9.20 x 0.85 m), West drive-thru pickup & pay windows, walkable quarry-tile dining room with "
        "6 window tables, wide 4.40+ m clear central route to the 7.40 m order counter & blank menu "
        "board, and open 1.15 x 2.15 m rear staff door. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_drive_in_cafe", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_drive_in_cafe", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.2, 0.0)))


if __name__ == "__main__":
    build()
