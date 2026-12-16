"""Midwest Main Street Kit (Item 553): One-Storey 1950s Post-Fire Infill Shopfront
(`kit_shopfront_narrow_d`, exact 7.50 x 30.00 m, ONE STOREY ONLY to 5.15 m parapet so the
Main Street roofline drops dramatically between two-storey neighbours).
Wide 1950s plate-glass front in brushed aluminum mullions, blank sign band (`sign_panel`), open
walk-in shop door, flat roof, blank party walls strictly at its own height, and rear alley door.
Game-painted roles: `trim`, `door`, `sign_panel`.

Run with:  python3 art/build.py kit_shopfront_narrow_d
Writes mods/base/models/kit_shopfront_narrow_d.glb and art/data/kit_shopfront_narrow_d.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_buff": "#c2a882",
    "brick_dark": "#8a7558",
    "terrazzo_bulk": "#6b6e6c",
    "glass": "#233440",
    "sign_panel": "#ece6d8",
    "roof": "#3d4146",
    "concrete": "#929088",
    "floor": "#9a8f7c",
    "plaster": "#ebe6da",
    "counter": "#69513c",
    "trim": "#9ea6ae",
    "door": "#394854",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.28
FLOOR_Y = 0.08
ROOF_Y = 4.40
PARAPET_Y = 5.15


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "trim") else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow_d")
    b.first = m["brick_buff"]

    # Foundation & walkable single-storey retail floor
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Blank flat side party walls ONLY at its own 1-storey height (neighbours supply higher walls!)
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + PARAPET_Y) / 2.0, 0.0), (T, PARAPET_Y - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + ROOF_Y - 0.15) / 2.0, 0.0), (0.02, ROOF_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Wide 1950s Plate-Glass Front (+Z = +15.0) & Wide Blank Sign Band (`sign_panel`) ---
    # Slim buff-brick edge jambs (flush at +/-3.75)
    b.box((W + 0.18, (FLOOR_Y + PARAPET_Y) / 2.0, S - T / 2.0), (0.36, PARAPET_Y - FLOOR_Y, T), m["brick_buff"], solid=True)
    b.box((E - 0.18, (FLOOR_Y + PARAPET_Y) / 2.0, S - T / 2.0), (0.36, PARAPET_Y - FLOOR_Y, T), m["brick_buff"], solid=True)
    # Upper 1950s buff-brick sign fascia band (y = 3.25..5.15) + aluminum coping + blank `sign_panel` (6.80 x 0.78 m)
    b.box((0.0, 4.20, S - T / 2.0), (WX - 0.72, 1.90, T), m["brick_buff"], solid=True)
    b.box((0.0, 4.18, S + 0.04), (6.80, 0.78, 0.08), m["sign_panel"])
    b.box((0.0, PARAPET_Y + 0.04, S), (WX, 0.12, 0.36), m["trim"])
    b.box((0.0, 3.28, S + 0.04), (WX - 0.16, 0.14, 0.24), m["trim"], solid=True)

    # Wide plate-glass display window (x = -0.95..+3.39, 4.34 m wide!) over low terrazzo bulkhead
    b.box((1.22, FLOOR_Y + 0.26, S - 0.14), (4.36, 0.52, 0.22), m["terrazzo_bulk"], solid=True)
    b.box((1.22, 1.90, S - 0.14), (4.34, 2.66, 0.05), m["glass"])
    b.hit((1.22, 1.90, S - 0.14), (4.34, 2.66, 0.14))
    for mx in (-0.95, 0.50, 1.95, 3.39):
        b.box((mx, 1.90, S - 0.10), (0.07, 2.70, 0.08), m["trim"])
    # Left display window beside open 1.30 x 2.30 m walk-in shop door (door at x = -1.65)
    b.box((-2.85, FLOOR_Y + 0.26, S - 0.14), (1.06, 0.52, 0.22), m["terrazzo_bulk"], solid=True)
    b.box((-2.85, 1.90, S - 0.14), (1.04, 2.66, 0.05), m["glass"])
    b.hit((-2.85, 1.90, S - 0.14), (1.04, 2.66, 0.14))
    # Open 1.30 x 2.31 m flush front entrance at x = -1.65 (FLOOR_Y 0.08 .. header bottom 2.39 m)
    b.box((-1.65, 2.835, S - 0.14), (1.30, 0.77, 0.05), m["glass"])
    b.box((-1.65, 2.43, S - 0.10), (1.34, 0.08, 0.10), m["trim"])
    b.box((-1.06, FLOOR_Y + 1.15, S - 0.65), (0.06, 2.28, 0.96), m["door"])

    # --- 2. Flat Roof, Interior Counter & Rear Alley Wall (-Z = -15.0) ---
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, ROOF_Y - 0.16, 0.0), (WX - 2 * T, 0.06, WZ - 2 * T), m["plaster"])
    # Rooftop 1950s HVAC metal unit so the low flat roof reads with real texture from 105 m above!
    b.box((0.80, ROOF_Y + 0.55, -2.50), (1.80, 0.88, 1.50), m["trim"], solid=True)
    b.box((1.95, FLOOR_Y + 0.48, 3.00), (1.35, 0.96, 5.50), m["counter"], solid=True)
    # Rear alley wall with open 1.15 x 2.20 m alley door at x = -1.65
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["brick_dark"],
           gaps=[(-1.65, 1.15, FLOOR_Y, FLOOR_Y + 2.20)], thick=T, bottom=FLOOR_Y)
    b.box((-1.15, FLOOR_Y + 1.10, N + T + 0.48), (0.06, 2.18, 0.94), m["door"])
    b.box((-1.65, 0.04, N - 0.45), (1.50, 0.12, 0.90), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit: One-Storey 1950s Post-Fire Infill Shopfront (`kit_shopfront_narrow_d`, "
        "exact 7.50 x 30.00 m, ONE STOREY ONLY to 5.15 m parapet, blank flat side party walls strictly "
        "+/-3.75 m, street +Z). Wide 1950s aluminum plate-glass display window, open walk-in front door "
        "(-1.65, 0.08, +15.00, 1.30 x 2.30 m clear), wide blank `sign_panel` (6.80 x 0.78 m), flat roof "
        "with HVAC box, and open rear alley door (-1.65, 0.08, -15.00). Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_narrow_d", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow_d", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0.0, 2.6, 0.0)))


if __name__ == "__main__":
    build()
