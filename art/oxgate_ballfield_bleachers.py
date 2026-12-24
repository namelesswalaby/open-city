"""Oxgate municipal ballfield five-tier aluminum and galvanized-steel small bleachers (oxgate_ballfield_bleachers).

Asymmetrical small-town American park ballfield bleachers (~9.6 x 4.1 m, +Z diamond front):
  * Five stepped tiers of anodized aluminum seat planks and footboards on galvanized steel angle-iron
    A-frame stringers anchored to a concrete ground pad.
  * Off-center west (-X) climbing stair aisle with painted green tubular handrail, paired with a
    cutout front-east (+X) ground-level wheelchair and lawn-chair companion bay bordered in yellow.
  * Rear and upper-side tubular steel safety guardrail with vertical pickets, an off-center blank
    booster-club sign_panel banner on the upper rear rail, a forgotten blue clip-on stadium cushion
    on the third row, and a painted green park trash barrel chained beside the east end.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "alum_seat": "#c9d0d6",
    "alum_foot": "#adb5bd",
    "steel_galv": "#88919a",
    "rail_green": "#224d37",
    "stripe_yellow": "#dea828",
    "cushion_blue": "#2b5b8c",
    "concrete": "#9a968e",
    "steel_dark": "#2d3238",
    "sign_panel": "#f3efe2",
}


def build():
    oc.reset()
    shiny = ("alum_seat", "alum_foot", "steel_galv", "stripe_yellow")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_ballfield_bleachers")
    b.first = m["steel_galv"]

    # Footprint: concrete pad x = -4.55 .. +4.15 (8.70 m) + east trash barrel to +4.80 -> ~9.4 m wide
    # z = -1.75 .. +1.95 (3.70 m deep), +Z facing the diamond
    b.box((-0.20, -0.16, 0.10), (8.74, 0.32, 3.74), m["concrete"], solid=True)
    b.box((-0.20, 0.02, 0.10), (8.74, 0.04, 3.74), m["concrete"], solid=True)

    # Accessible companion bay yellow border stripes on front-east concrete pad (x = +2.35 .. +3.95, z = +0.55 .. +1.80)
    b.box((3.15, 0.045, 1.80), (1.64, 0.01, 0.08), m["stripe_yellow"])
    b.box((2.35, 0.045, 1.18), (0.08, 0.01, 1.28), m["stripe_yellow"])
    b.box((3.95, 0.045, 1.18), (0.08, 0.01, 1.28), m["stripe_yellow"])

    # --- 1. Galvanized Steel A-Frame Stringer Trusses ---
    # 5 main stringers across X; east-most stringer (+3.95) starts behind companion cutout at Row 3!
    full_stringers = (-4.25, -2.35, -0.25, 2.05)
    for sx in full_stringers:
        # Bottom runner, rear vertical column, angled seat bearer, mid post & diagonal brace
        b.box((sx, 0.08, -0.02), (0.08, 0.08, 3.16), m["steel_galv"], solid=True)
        b.box((sx, 0.98, -1.52), (0.08, 1.84, 0.08), m["steel_galv"], solid=True)
        b.box((sx, 0.56, -0.15), (0.08, 1.00, 0.08), m["steel_galv"], solid=True)
        b.beam((sx, 0.36, 1.48), (sx, 1.90, -1.52), 0.08, 0.09, m["steel_galv"], solid=True)
        b.beam((sx, 0.10, -0.15), (sx, 1.82, -1.52), 0.06, 0.06, m["steel_galv"])

    # Shortened east stringer at x = +3.95 supporting Rows 3, 4 & 5 behind the accessible bay
    ex = 3.95
    b.box((ex, 0.08, -0.78), (0.08, 0.08, 1.64), m["steel_galv"], solid=True)
    b.box((ex, 0.98, -1.52), (0.08, 1.84, 0.08), m["steel_galv"], solid=True)
    b.box((ex, 0.62, -0.10), (0.08, 1.12, 0.08), m["steel_galv"], solid=True)
    b.beam((ex, 1.10, 0.05), (ex, 1.90, -1.52), 0.08, 0.09, m["steel_galv"], solid=True)
    b.beam((ex, 0.10, -0.10), (ex, 1.82, -1.52), 0.06, 0.06, m["steel_galv"])

    # Longitudinal rear X-bracing behind bleachers
    b.beam((-4.25, 0.25, -1.52), (-0.25, 1.75, -1.52), 0.06, 0.06, m["steel_galv"])
    b.beam((-0.25, 0.25, -1.52), (3.95, 1.75, -1.52), 0.06, 0.06, m["steel_galv"])

    # --- 2. Five Stepped Rows of Anodized Aluminum Seat Planks & Twin Footboards ---
    # Row i (0..4): seat z goes +1.35 -> -1.37 (step -0.68 m), seat y goes 0.44 -> 1.88 (step +0.36 m)
    # Rows 0 & 1 end at x = +2.22 (leaving +2.35..+3.95 open for accessible bay!); Rows 2, 3, 4 span to +4.08!
    # West stair aisle sits at x = -3.65 .. -2.90, with bright yellow tread nosing blocks!
    for row in range(5):
        sy = 0.44 + row * 0.36
        sz = 1.35 - row * 0.68
        x_left = -4.40
        x_right = 2.22 if row < 2 else 4.10
        span = x_right - x_left
        cx = (x_left + x_right) * 0.5

        # Aluminum seat plank (0.28 m deep, twin extruded ribs via slight end caps)
        b.box((cx, sy, sz), (span, 0.055, 0.28), m["alum_seat"], solid=True)
        b.box((x_left - 0.01, sy, sz), (0.02, 0.06, 0.29), m["steel_dark"])
        b.box((x_right + 0.01, sy, sz), (0.02, 0.06, 0.29), m["steel_dark"])

        # Footboard plank ahead & 0.18 m below each seat (for rows 1..4, plus low front footrest for row 0)
        fy = sy - 0.18
        fz = sz + 0.34
        b.box((cx, fy, fz), (span, 0.045, 0.24), m["alum_foot"], solid=True)

        # Off-center west stair-aisle intermediate step tread with yellow safety nosing at x = -3.28
        b.box((-3.28, fy + 0.02, fz + 0.02), (0.74, 0.04, 0.24), m["alum_foot"], solid=True)
        b.box((-3.28, fy + 0.042, fz + 0.13), (0.74, 0.015, 0.03), m["stripe_yellow"])

    # Walkable smooth ramp collider along the west stair aisle so a player walks right up to Row 5!
    b.beam((-3.28, 0.04, 1.82), (-3.28, 1.88, -1.35), 0.78, 0.08, m["alum_foot"], solid=True, seen=False)

    # Painted green tubular center-aisle climbing handrail along x = -2.86
    b.beam((-2.86, 0.04, 1.74), (-2.86, 0.92, 1.74), 0.055, 0.055, m["rail_green"], solid=True)
    b.beam((-2.86, 1.86, -1.24), (-2.86, 2.68, -1.24), 0.055, 0.055, m["rail_green"], solid=True)
    b.beam((-2.86, 0.92, 1.74), (-2.86, 2.68, -1.24), 0.055, 0.055, m["rail_green"], solid=True)
    b.beam((-2.86, 0.56, 1.74), (-2.86, 2.32, -1.24), 0.045, 0.045, m["rail_green"])

    # Forgotten clip-on padded blue stadium seat cushion with backrest on Row 3 (x = +0.85)
    r3_y, r3_z = 0.44 + 2 * 0.36, 1.35 - 2 * 0.68
    b.box((0.85, r3_y + 0.055, r3_z), (0.42, 0.06, 0.34), m["cushion_blue"], solid=True)
    b.box((0.85, r3_y + 0.24, r3_z - 0.15), (0.42, 0.32, 0.05), m["cushion_blue"], solid=True)

    # --- 3. Rear & Upper-Side Green Tubular Safety Guardrail Cage + Blank Booster Banner ---
    rz = -1.56
    g_bot, g_top = 1.88, 2.94
    # Rear upright guardrail posts
    for gx in (-4.38, -2.35, -0.25, 2.05, 4.08):
        b.box((gx, (g_bot - 0.15 + g_top) * 0.5, rz), (0.065, g_top - g_bot + 0.15, 0.065), m["rail_green"], solid=True)
    # Rear horizontal rails
    for gy in (g_bot + 0.12, g_bot + 0.56, g_top):
        b.box((-0.15, gy, rz), (8.52, 0.06, 0.06), m["rail_green"], solid=True)
    # Vertical safety pickets every 0.42 m across rear guardrail
    px = -4.15
    while px <= 3.90:
        b.box((px, (g_bot + 0.12 + g_top) * 0.5, rz), (0.03, g_top - g_bot - 0.14, 0.03), m["steel_galv"])
        px += 0.44
    b.box((-0.15, (g_bot + g_top) * 0.5, rz), (8.50, g_top - g_bot, 0.08), m["rail_green"], solid=True, seen=False)

    # West (-X at -4.38, rows 2..4) and East (+X at +4.08, rows 2..4) stepped side safety guardrails
    for sx_side in (-4.38, 4.08):
        b.box((sx_side, 1.98, 0.05), (0.065, 0.96, 0.065), m["rail_green"], solid=True)
        b.beam((sx_side, 2.94, rz), (sx_side, 2.22, 0.05), 0.06, 0.06, m["rail_green"], solid=True)
        b.beam((sx_side, 2.44, rz), (sx_side, 1.72, 0.05), 0.05, 0.05, m["rail_green"], solid=True)
        for sz_p in (-1.15, -0.75, -0.35):
            t_f = (sz_p - rz) / (0.05 - rz)
            py_top = 2.94 + t_f * (2.22 - 2.94)
            py_bot = 1.92 + t_f * (1.20 - 1.92)
            b.box((sx_side, (py_bot + py_top) * 0.5, sz_p), (0.03, py_top - py_bot, 0.03), m["steel_galv"])

    # Off-center blank booster-club / sponsor banner plaque (sign_panel) mounted on upper rear-east rail
    b.box((1.45, 2.52, rz), (3.10, 0.64, 0.08), m["rail_green"], solid=True)
    b.box((1.45, 2.52, rz + 0.05), (2.92, 0.50, 0.03), m["sign_panel"])
    b.box((1.45, 2.52, rz - 0.05), (2.92, 0.50, 0.03), m["sign_panel"])

    # --- 4. Painted Green Park Trash Barrel on Small Concrete Apron at East End (no dumpsters!) ---
    tx, tz = 4.55, 0.85
    b.box((tx, -0.10, tz), (0.76, 0.28, 0.76), m["concrete"], solid=True)
    b.seen.disc(bl((tx, 0.44, tz)), 0.28, 0.80, m["rail_green"], axis="z", sides=10)
    b.seen.disc(bl((tx, 0.86, tz)), 0.30, 0.06, m["stripe_yellow"], axis="z", sides=10)
    b.box((tx, 0.44, tz), (0.36, 0.80, 0.36), m["rail_green"], solid=True, seen=False)

    notes = (
        "Oxgate municipal ballfield five-tier small bleachers (oxgate_ballfield_bleachers, asymmetrical "
        "9.5 x 3.8 m footprint, +Z diamond front): anodized aluminum seat planks and footboards on "
        "galvanized angle-iron A-frame stringers over a concrete pad, off-center west stair aisle with "
        "yellow tread nosings and painted green climbing handrail, front-east cutout accessible companion "
        "bay, rear and side safety guardrail cage with vertical pickets, off-center blank booster "
        "sign_panel banner, blue stadium cushion on Row 3, and east green trash barrel. Solid collider: "
        "solid-colonly."
    )
    record = oc.export("oxgate_ballfield_bleachers", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_ballfield_bleachers", record["size_m"])
    return record


if __name__ == "__main__":
    build()
