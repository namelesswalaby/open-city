"""Oxgate Beepis Cereal Works (Detail Drawing 2, `tools/plan_oxgate_works.py` label `ovens`):
Cooking, Flaking and Toasting Ovens Hall (`oxgate_beepis_ovens`).

Chosen: Built to the exact trapezoidal footprint in `tools/plan_oxgate_works.py` (`x = -7815.0..-7603.4`
north edge, clipped along Market Road to `x = -7638.0` on south edge, `z = 7398.5..7440.0`, i.e.
`211.6 x 41.5 m` overall). Origin on ground at bounding-box center `(-7709.2, 7419.25)`. South (+Z)
is the railroad loading side with rail-dock doors and canopies; North (-Z) faces the works cross-road.
Long low brick hall (~11.5 m high) crowned by a long row of steel roaster stacks and exhaust vents,
blank `sign_panel` on both long faces.

Run with:  python3 art/build.py oxgate_beepis_ovens
Writes mods/base/models/oxgate_beepis_ovens.glb and art/data/oxgate_beepis_ovens.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#864438",
    "brick_dark": "#663128",
    "concrete": "#9c988f",
    "limestone": "#c8c2b4",
    "roof": "#3f4348",
    "steel": "#4c5258",
    "steel_light": "#788088",
    "steel_dark": "#2d3136",
    "glass": "#283945",
    "door": "#424a52",
    "bumper": "#222426",
    "sign_panel": "#ece6d8",
}

# Exact drawing trapezoid centered at (-7709.2, 7419.25): drawing south edge is z = +20.75 (half of 41.5 m).
# South wall stepped back to Z_S = +18.10 so the 2.2 m rail-dock apron, bumpers & canopies ALL stay strictly <= +20.75!
X_W = -105.4
X_NE = 105.4
X_SE = 72.6   # slightly wider SE corner at z = +18.10 along Market Road diagonal
Z_N = -20.35
Z_S = 18.10   # dock apron reaches +20.30, bumpers +20.46, canopies +20.40 -> strictly inside +20.75!
H_WALL = 10.60
H_PARA = 11.40


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role in ("glass", "steel_light") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_ovens")
    b.first = m["brick"]

    poly = [(X_W, Z_N), (X_NE, Z_N), (X_SE, Z_S), (X_W, Z_S)]
    # Concrete foundation plinth (-0.50 .. +0.90 m)
    b.slab(poly, -0.50, 0.90, m["concrete"], solid=True)
    # Main brick industrial hall mass (0.90 .. 10.60 m)
    b.slab(poly, 0.90, H_WALL, m["brick"], solid=True)
    # Dark membrane roof slab & perimeter brick parapet (10.60 .. 11.40 m)
    b.slab(poly, H_WALL, H_WALL + 0.30, m["roof"], solid=True)
    # Perimeter parapet strips + limestone coping
    b.box(((X_W + X_NE) / 2.0, 11.00, Z_N + 0.25), (X_NE - X_W, 0.80, 0.50), m["brick_dark"])
    b.box(((X_W + X_NE) / 2.0, 11.45, Z_N + 0.25), (X_NE - X_W + 0.16, 0.14, 0.62), m["limestone"])
    b.box(((X_W + X_SE) / 2.0, 11.00, Z_S - 0.25), (X_SE - X_W, 0.80, 0.50), m["brick_dark"])
    b.box(((X_W + X_SE) / 2.0, 11.45, Z_S - 0.25), (X_SE - X_W + 0.16, 0.14, 0.62), m["limestone"])
    b.box((X_W + 0.25, 11.00, (Z_N + Z_S) / 2.0), (0.50, 0.80, Z_S - Z_N), m["brick_dark"])
    b.box((X_W + 0.25, 11.45, (Z_N + Z_S) / 2.0), (0.62, 0.14, Z_S - Z_N + 0.16), m["limestone"])
    # Slanted Market Road East parapet beam
    b.beam((X_NE - 0.25, 11.00, Z_N + 0.25), (X_SE - 0.25, 11.00, Z_S - 0.25), 0.50, 0.80, m["brick_dark"])
    b.beam((X_NE - 0.25, 11.45, Z_N + 0.25), (X_SE - 0.25, 11.45, Z_S - 0.25), 0.62, 0.14, m["limestone"])

    # Raised central longitudinal clerestory roof monitor along oven line (x = -96..+72, z = -7.5..+5.5)
    b.box((-12.0, 12.10, -1.0), (168.0, 2.40, 13.0), m["steel"], solid=True)
    b.box((-12.0, 13.45, -1.0), (169.0, 0.30, 13.8), m["roof"])
    for mz in (-7.54, 5.54):
        b.box((-12.0, 12.20, mz), (164.0, 1.35, 0.10), m["glass"])

    # Brick pilasters & industrial steel-sash windows along North (-Z) and South (+Z) walls
    for x in range(-100, 101, 10):
        # North wall pilaster + 2-tier factory sash windows
        b.box((x, 5.75, Z_N - 0.16), (0.85, 9.80, 0.34), m["brick_dark"])
        if x < 95:
            wx = x + 5.0
            b.box((wx, 4.10, Z_N - 0.08), (6.40, 3.20, 0.14), m["glass"])
            b.box((wx, 8.10, Z_N - 0.08), (6.40, 2.80, 0.14), m["glass"])
            b.box((wx, 2.46, Z_N - 0.12), (6.60, 0.16, 0.22), m["limestone"])
            b.box((wx, 6.66, Z_N - 0.12), (6.60, 0.16, 0.22), m["limestone"])
        # South (railroad) wall pilasters & upper windows (stops before slanted SE corner x = +70.8)
        if x <= 68:
            b.box((x, 5.75, Z_S + 0.16), (0.85, 9.80, 0.34), m["brick_dark"])
        if x <= 58:
            wx = x + 5.0
            b.box((wx, 8.10, Z_S + 0.08), (6.40, 2.80, 0.14), m["glass"])
            b.box((wx, 6.66, Z_S + 0.12), (6.60, 0.16, 0.22), m["limestone"])

    # Rail-side (+Z) loading dock apron, 8 roll-up rail loading doors, bumpers & steel canopies (ALL strictly <= +20.75!)
    b.box((-20.0, 0.55, Z_S + 1.10), (162.0, 1.10, 2.20), m["concrete"], solid=True)
    for dx in (-85, -65, -45, -25, -5, 15, 35, 55):
        b.box((dx, 2.95, Z_S + 0.10), (3.80, 3.70, 0.18), m["door"])
        b.box((dx, 5.05, Z_S + 1.15), (5.20, 0.22, 2.30), m["steel_dark"])
        for bs in (-2.05, 2.05):
            b.box((dx + bs, 1.15, Z_S + 2.28), (0.24, 0.42, 0.18), m["bumper"])
        # Loading bay horizontal door ribs
        for ry in (1.7, 2.4, 3.1, 3.8, 4.4):
            b.box((dx, ry, Z_S + 0.20), (3.70, 0.06, 0.06), m["steel_dark"])

    # Signature row of 14 steel roaster exhaust stacks & cylindrical cyclone vents seated solidly ON the roof!
    for i in range(14):
        sx = -92.0 + i * 12.2
        # Main vertical roaster stack (rising from monitor roof y=13.5 to y=20.2 m)
        b.seen.lathe((sx, 1.0), [(13.50, 0.82), (19.60, 0.72), (19.90, 0.96), (20.20, 0.18)], 10, m["steel_light"])
        # Offset rectangular toaster exhaust hood / blower housing along south roof deck (seated at y=10.85)
        b.box((sx + 3.2, 11.90, 11.20), (3.20, 2.10, 2.60), m["steel"])
        b.seen.lathe((sx + 3.2, -11.20), [(12.90, 0.48), (15.80, 0.44), (16.10, 0.72), (16.30, 0.12)], 8, m["steel_light"])
        # Exhaust duct seated solidly on the 10.90 m roof deck (y = 10.85..12.15, ZERO float!)
        b.box((sx + 3.2, 11.50, 7.80), (1.10, 1.30, 4.60), m["steel_dark"])

    # Blank industrial `sign_panel` bands mounted cleanly proud of pilasters on South (+Z) and North (-Z)
    b.box((-18.0, 10.10, Z_S + 0.40), (24.0, 1.80, 0.14), m["sign_panel"])
    b.box((-18.0, 10.10, Z_N - 0.40), (24.0, 1.80, 0.14), m["sign_panel"])

    notes = (
        "Oxgate Beepis Cereal Works: Cooking, Flaking & Toasting Ovens Hall (`oxgate_beepis_ovens`, "
        "exact drawing trapezoid from `tools/plan_oxgate_works.py` label `ovens`: 211.6 m N / 176.2 m S "
        "x 41.5 m, clipped along Market Road on East, origin at bbox center (-7709.2, 7419.25)). "
        "Long low brick hall (11.4 m parapet, 13.5 m clerestory monitor) crowned by 14 tall steel "
        "roaster stacks (to 20.2 m) and 14 exhaust hoods; 8 rail-side (+Z) loading dock doors with "
        "canopies and bumpers; blank `sign_panel` on both long faces. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_ovens", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_ovens", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0.0, 8.0, 0.0)))


if __name__ == "__main__":
    build()
