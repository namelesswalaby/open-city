"""Midwest Kit: modular single-bay strip-mall retail unit, designed to tile seamlessly along X.

Run with:  python3 art/build.py kit_strip_mall_unit
Writes mods/base/models/kit_strip_mall_unit.glb and art/data/kit_strip_mall_unit.json.

A single-shop American Midwest strip-mall bay (exact 6.00 m tiling pitch along X: x = -3.00 .. +3.00
with zero overhangs past +-3.00 so N copies placed every 6.0 m along X meet flush pier-to-pier,
sidewalk-to-sidewalk, canopy-to-canopy and parapet-to-parapet):
  * Retail box 6.0 x 11.0 m (z = -5.50 .. +5.50), flat roof with parapet to 4.90 m, stepped tan
    EIFS stucco sign band above a continuous standing-seam dark-bronze mansard canopy over a
    2.20 m covered concrete front walkway (z = +5.50 .. +7.70).
  * Warm Midwest tan-red brick bulkhead and corner pilasters, dark-bronze aluminium storefront
    glazing, open walk-in front doorway (1.15 x 2.20 m), rear alley steel service door
    (1.10 x 2.15 m) with utility meter and stoop, and rooftop HVAC unit.
  * Walkable interior: pale tile floor, drywall party walls, rear service counter, ceiling at
    3.45 m with recessed shop troffer lights (`lamp_shop`).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (storefront & walkway
face +Z). Zero on the ground at grade in the centre of the 6.0 x 11.0 m retail shell.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9a5d47",
    "brick_dark": "#754433",
    "stucco": "#e3dccb",
    "stucco_trim": "#f0ece0",
    "sign_panel": "#d4cbb8",
    "canopy": "#3d3f42",
    "canopy_rib": "#2a2c2f",
    "frame": "#2b2d30",
    "glass": "#24353e",
    "concrete": "#9a9890",
    "concrete_dark": "#787670",
    "tile": "#dbd6ca",
    "drywall": "#ece8df",
    "counter": "#5c4c3d",
    "roof": "#494d50",
    "steel": "#838b91",
    "door_rear": "#5a6066",
    "lamp_shop": "#fff7e6",
    "dark": "#1d1f21",
}

WX, WZ = 6.00, 11.00               # EXACT 6.00 m tiling pitch along X!
W, E = -WX / 2, WX / 2             # -3.00 .. +3.00
N, S = -WZ / 2, WZ / 2             # -5.50 .. +5.50
WALK_Z1 = S + 2.20                 # +7.70 front walkway curb edge
T = 0.22                           # wall thickness
FLOOR_Y = 0.14                     # raised sidewalk & interior slab height
CEIL_Y = 3.45                      # interior ceiling height
PARAPET_Y = 4.90                   # front parapet height
REAR_TOP = 4.10                    # rear parapet height


def build():
    oc.reset()
    shiny = ("glass", "canopy", "steel", "lamp_shop")
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_strip_mall_unit")
    b.first = m["brick"]

    # --- Concrete foundation slab & covered front walkway (strictly x = -3.00 .. +3.00) ---
    # Extends -0.45 m below grade for sloped lots; sidewalk curb at z = +7.70
    slab_d = WALK_Z1 - N
    slab_cz = (N + WALK_Z1) / 2
    b.box((0.0, (FLOOR_Y - 0.45) / 2, slab_cz), (WX, FLOOR_Y + 0.45, slab_d), m["concrete"], solid=True)
    # Interior vinyl tile floor flush at FLOOR_Y
    b.box((0.0, FLOOR_Y + 0.008, 0.0), (WX - 2 * T, 0.016, WZ - 2 * T), m["tile"])
    # Rear concrete delivery stoop (-Z = -5.50 .. -6.40)
    b.box((1.35, FLOOR_Y / 2, N - 0.45), (1.70, FLOOR_Y, 0.90), m["concrete_dark"], solid=True)

    # --- Side party walls (strictly flush at x = -3.00 and +3.00 for seamless tiling) ---
    for xx in (W + T / 2, E - T / 2):
        # Full exterior brick side wall up to sloped/stepped parapet line
        b.box((xx, (FLOOR_Y + REAR_TOP) / 2, 0.0), (T, REAR_TOP - FLOOR_Y, WZ), m["brick"], solid=True)
        # Raised front parapet cheek (z = +3.20 .. +5.50 up to PARAPET_Y)
        b.box((xx, (REAR_TOP + PARAPET_Y) / 2, 4.35), (T, PARAPET_Y - REAR_TOP, 2.30), m["stucco"], solid=True)
        # Interior drywall finish face
        in_x = xx + (T / 2 + 0.01 if xx < 0 else -(T / 2 + 0.01))
        b.box((in_x, (FLOOR_Y + CEIL_Y) / 2, 0.0), (0.02, CEIL_Y - FLOOR_Y, WZ - 2 * T), m["drywall"])

    # --- Rear concrete-block / brick alley wall (-Z = -5.50) with solid steel delivery door ---
    b.wall("x", N + T / 2, W + T, E - T, REAR_TOP, m["brick_dark"],
           gaps=[(1.35, 1.10, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((1.35, FLOOR_Y + 1.075, N + T / 2), (1.10, 2.15, 0.10), m["door_rear"], solid=True)
    b.box((1.35, FLOOR_Y + 2.24, N - 0.02), (1.30, 0.14, 0.12), m["concrete_dark"])
    # Rear utility meter box & conduit on alley wall
    b.box((-1.30, 1.45, N - 0.10), (0.52, 0.68, 0.20), m["steel"], solid=True)
    b.box((-1.30, 2.40, N - 0.06), (0.08, 1.35, 0.08), m["steel"])
    # Rear steel coping cap
    b.box((0.0, REAR_TOP + 0.04, N + 0.11), (WX, 0.08, 0.26), m["canopy"])

    # --- Front storefront (+Z = +5.50): open walk-in doorway + wide display window ---
    DOOR_X, DOOR_W, DOOR_H = -1.75, 1.15, 2.20
    WIN_X, WIN_W = 0.85, 3.40
    # Lower front wall + brick bulkhead under the display window (y = 0.14 .. 3.45)
    front_gaps = [
        (DOOR_X, DOOR_W, FLOOR_Y, FLOOR_Y + DOOR_H),
        (WIN_X, WIN_W, FLOOR_Y + 0.45, FLOOR_Y + 2.75),
        (DOOR_X, DOOR_W, FLOOR_Y + DOOR_H + 0.08, FLOOR_Y + 2.75),   # door transom glass
    ]
    b.wall("x", S - T / 2, W + T, E - T, CEIL_Y, m["brick"], gaps=front_gaps, thick=T, bottom=FLOOR_Y)
    # Display glass + door transom glass + dark-bronze aluminium mullions
    b.box((WIN_X, FLOOR_Y + 1.60, S - T / 2), (WIN_W, 2.30, 0.05), m["glass"])
    b.hit((WIN_X, FLOOR_Y + 1.60, S - T / 2), (WIN_W, 2.30, 0.12))
    b.box((DOOR_X, FLOOR_Y + 2.51, S - T / 2), (DOOR_W, 0.48, 0.05), m["glass"])
    b.hit((DOOR_X, FLOOR_Y + 2.51, S - T / 2), (DOOR_W, 0.48, 0.12))
    # Storefront bronze framing mullions (lower sill bar strictly under window, never across doorway)
    for mx in (DOOR_X - DOOR_W / 2 - 0.03, DOOR_X + DOOR_W / 2 + 0.03, WIN_X - WIN_W / 2, WIN_X, WIN_X + WIN_W / 2):
        b.box((mx, FLOOR_Y + 1.40, S - 0.02), (0.07, 2.76, 0.10), m["frame"])
    b.box((WIN_X, FLOOR_Y + 0.45, S - 0.02), (WIN_W + 0.08, 0.07, 0.10), m["frame"])
    for my in (FLOOR_Y + 2.22, FLOOR_Y + 2.75):
        b.box((0.0, my, S - 0.02), (WX - 0.56, 0.07, 0.10), m["frame"])
    # Flush edge brick pilasters (0.30 m wide at each edge -> 0.60 m pier when two units tile!)
    for sx in (W + 0.15, E - 0.15):
        b.box((sx, (FLOOR_Y + CEIL_Y) / 2, S + 0.02), (0.30, CEIL_Y - FLOOR_Y, 0.12), m["brick"])

    # --- Upper EIFS stucco parapet & blank recessed sign frieze (y = 3.45 .. 4.90, flush +-3.00) ---
    b.box((0.0, (CEIL_Y + PARAPET_Y) / 2, S - 0.14), (WX, PARAPET_Y - CEIL_Y, 0.32), m["stucco"], solid=True)
    # Recessed blank tenant sign-band box (ready for any shop's name/colour)
    b.box((0.0, 4.22, S + 0.03), (WX - 0.36, 0.86, 0.06), m["sign_panel"])
    # Stepped EIFS cornice moulding along the top edge (strictly width = WX = 6.00)
    b.box((0.0, PARAPET_Y - 0.10, S + 0.08), (WX, 0.22, 0.22), m["stucco_trim"])
    b.box((0.0, PARAPET_Y + 0.04, S + 0.06), (WX, 0.08, 0.28), m["canopy"])

    # --- Continuous covered walkway mansard canopy (z = +5.50 .. +7.78, strictly x = -3.00..+3.00) ---
    # Underside soffit beam at y = 2.95 m (2.81 m clear walkway headroom!)
    b.box((0.0, 3.04, (S + WALK_Z1) / 2), (WX, 0.18, WALK_Z1 - S), m["stucco_trim"], solid=True)
    # Sloped dark-bronze standing-seam mansard canopy roof (y = 3.12 at front curb up to 3.72 at wall)
    b.slab(
        [(W, S), (E, S), (E, WALK_Z1 + 0.08), (W, WALK_Z1 + 0.08)],
        3.12, 3.76, m["canopy"], solid=True,
        bottom_y=[3.60, 3.60, 3.06, 3.06],
        top_y=[3.76, 3.76, 3.22, 3.22],
    )
    # Standing-seam canopy ribs every 0.75 m across X
    for k in range(8):
        rx = W + 0.375 + k * 0.75
        b.beam((rx, 3.77, S + 0.04), (rx, 3.23, WALK_Z1 + 0.06), 0.035, 0.035, m["canopy_rib"])
    # Recessed under-canopy walkway light panel
    b.box((0.0, 2.94, S + 1.10), (1.20, 0.03, 0.45), m["lamp_shop"])

    # Twin slender brick-clad walkway columns tucked flush at edges (x = +-2.82, width 0.34 -> +-2.99)
    for cx in (-2.82, 2.82):
        b.box((cx, (FLOOR_Y + 2.95) / 2, WALK_Z1 - 0.22), (0.34, 2.95 - FLOOR_Y, 0.34), m["brick"], solid=True)
        b.box((cx, FLOOR_Y + 0.38, WALK_Z1 - 0.22), (0.36, 0.76, 0.36), m["brick_dark"])
        b.box((cx, 2.88, WALK_Z1 - 0.22), (0.36, 0.14, 0.36), m["stucco_trim"])

    # --- Roof slab, interior ceiling troffers, service counter & rooftop HVAC ---
    b.box((0.0, CEIL_Y + 0.14, 0.0), (WX - 0.04, 0.28, WZ - 0.04), m["roof"], solid=True)
    for lz in (-2.4, 2.0):
        b.box((0.0, CEIL_Y - 0.01, lz), (1.60, 0.04, 0.65), m["lamp_shop"])
    # Simple rear retail service counter inside the shop
    b.box((0.65, FLOOR_Y + 0.48, -2.80), (3.10, 0.96, 0.72), m["counter"], solid=True)
    b.box((0.65, FLOOR_Y + 0.99, -2.80), (3.20, 0.06, 0.80), m["stucco_trim"])
    # Rooftop HVAC package unit set behind the parapet sightline
    b.box((0.6, CEIL_Y + 0.72, -1.8), (1.45, 0.88, 1.25), m["steel"], solid=True)
    b.box((0.6, CEIL_Y + 1.18, -1.8), (0.95, 0.06, 0.85), m["dark"])

    notes = (
        "Midwest kit modular single-bay strip-mall retail unit (exact 6.00 m tiling pitch along X "
        "with zero side overhangs so copies repeat seamlessly every 6.0 m; 14.1 m deep including "
        "rear stoop and 2.2 m covered front walkway; 4.90 m front parapet). Tan-red brick, stepped "
        "EIFS stucco sign band, standing-seam dark-bronze mansard canopy, walk-in front doorway "
        "(1.15 x 2.20 m), display window, rear steel alley door, tiled walkable interior with rear "
        "counter and ceiling troffers, and rooftop HVAC. Front faces +Z; zero on ground at shell centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_strip_mall_unit", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_strip_mall_unit", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 2.4, 0.6)))


if __name__ == "__main__":
    build()
