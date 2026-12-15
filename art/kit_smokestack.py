"""Midwest Kit: 60 m tall radial-brick industrial smokestack (10.00 m base diameter)
with a blank painted band near the top, iron compression rings, climbing ladder, and corbelled crown.

Run with:  python3 art/build.py kit_smokestack
Writes mods/base/models/kit_smokestack.glb and art/data/kit_smokestack.json.

A towering 1900s Midwest factory radial-brick chimney for the cereal works, glass works, and power plants:
  * Base: 10.00 m diameter concrete plinth (-0.50 .. +1.20 m) and dark-brick base pedestal
    (1.20 .. 7.50 m) with a cast-iron cleanout hatch on +Z and brick flue breeching stub on -Z.
  * Shaft: 24-sided tapering radial-brick stack rising to 60.00 m (radius 4.40 m at 7.5 m tapering
    to 2.35 m at 57.5 m) ringed with riveted steel tension bands and a side steel climbing ladder.
  * Blank Band: 9.0 m tall cream-buff blank cylinder band (`sign_panel`, y = 44.50 .. 53.50 m) near
    the top for the game's lettering or works livery.
  * Crown: corbelled radial-brick lip, iron cap ring, recessed soot-dark flue bore, and red aviation
    warning beacons at the 60.0 m rim.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#944e3c",
    "brick_dark": "#6d382b",
    "brick_trim": "#ab5e48",
    "sign_panel": "#e9e2d2",
    "limestone": "#cfc7b7",
    "concrete": "#929088",
    "iron": "#282c30",
    "steel": "#3c4247",
    "beacon": "#c9312b",
    "soot": "#1d1e20",
    "dark": "#1a1c1e",
}


def _stack_r(y):
    """Outer radius of the tapering brick shaft for y in [7.5, 57.6]."""
    t = max(0.0, min(1.0, (y - 7.50) / (57.60 - 7.50)))
    return 4.40 * (1.0 - t) + 2.35 * t


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "beacon" else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_smokestack")
    b.first = m["brick"]

    # --- Concrete Circular Base Pad (EXACT 10.00 m diameter, y = -0.50 .. +1.20 m) ---
    b.seen.lathe((0.0, 0.0), [(-0.50, 5.00), (1.10, 5.00), (1.25, 4.88)], 24, m["concrete"])
    b.solid.lathe((0.0, 0.0), [(-0.50, 5.00), (7.60, 4.55), (57.60, 2.38), (60.00, 2.72)], 12, b.first)

    # --- Dark-Brick Pedestal Base (y = 1.25 .. 7.50 m) + Limestone Water-Table Collar ---
    b.seen.lathe((0.0, 0.0), [(1.25, 4.85), (7.10, 4.55), (7.20, 4.78), (7.55, 4.78), (7.65, 4.40)],
                 24, [m["brick_dark"], m["limestone"], m["limestone"], m["limestone"]])
    # Cast-iron cleanout hatch door on +Z and boiler-flue breeching collar on -Z
    b.box((0.0, 2.45, 4.66), (1.50, 2.10, 0.44), m["brick_trim"], solid=True)
    b.box((0.0, 2.40, 4.82), (1.10, 1.72, 0.16), m["iron"])
    b.box((0.0, 3.60, 4.72), (1.72, 0.24, 0.50), m["limestone"])
    b.box((0.0, 3.40, -4.55), (2.80, 3.60, 1.10), m["brick_dark"], solid=True)
    b.box((0.0, 3.40, -5.06), (2.20, 2.90, 0.14), m["soot"])

    # --- Tapering Radial-Brick Chimney Shaft (y = 7.65 .. 57.60 m) with BLANK Band (44.5 .. 53.5 m) ---
    shaft_prof = [
        (7.65, _stack_r(7.65)),
        (26.00, _stack_r(26.00)),
        (44.20, _stack_r(44.20)),
        (44.50, _stack_r(44.50) + 0.04),
        (53.50, _stack_r(53.50) + 0.04),
        (53.80, _stack_r(53.80)),
        (57.40, _stack_r(57.40)),
    ]
    shaft_mats = [
        m["brick"],
        m["brick"],
        m["brick_dark"],       # crisp dark trim line below blank band
        m["sign_panel"],       # 9.0 m tall BLANK painted band near the top!
        m["brick_dark"],       # crisp dark trim line above blank band
        m["brick"],
    ]
    b.seen.lathe((0.0, 0.0), shaft_prof, 24, shaft_mats)

    # --- Riveted Steel Compression Tension Hoops around the Brick Shaft ---
    for hy in (14.0, 21.5, 29.0, 36.5, 43.8, 54.1):
        hr = _stack_r(hy) + 0.07
        b.seen.lathe((0.0, 0.0), [(hy - 0.14, hr), (hy + 0.14, hr)], 24, m["iron"])

    # --- Corbelled Radial-Brick Crown, Iron Cap Ring, Dark Flue Bore & Aviation Beacons (57.4 .. 60.0 m) ---
    crown_prof = [
        (57.40, 2.36),
        (57.80, 2.52),
        (58.35, 2.52),
        (58.70, 2.74),
        (59.45, 2.74),
        (59.65, 2.86),
        (59.98, 2.86),
        (60.00, 2.15),
        (58.60, 2.05),         # recessed soot-black inner flue bore!
    ]
    crown_mats = [
        m["brick_trim"],
        m["brick_trim"],
        m["brick_dark"],
        m["brick_trim"],
        m["iron"],
        m["iron"],
        m["iron"],
        m["soot"],
    ]
    b.seen.lathe((0.0, 0.0), crown_prof, 24, crown_mats)
    # Recessed dark inner flue floor cap at y = 58.60 m
    b.seen.lathe((0.0, 0.0), [(58.55, 2.06), (58.62, 0.0)], 16, m["soot"])
    # Four red aviation obstruction beacon lights around the top iron crown rim
    for ang_deg in (45, 135, 225, 315):
        ang = math.radians(ang_deg)
        bx, bz = math.cos(ang) * 2.66, math.sin(ang) * 2.66
        b.box((bx, 60.02, bz), (0.14, 0.24, 0.14), m["iron"])
        b.box((bx, 60.24, bz), (0.24, 0.28, 0.24), m["beacon"])

    # --- Side Steel Climbing Ladder along -X face (y = 3.6 .. 58.6 m) ---
    # Two vertical stringer rails following the exact shaft batter from x = -(r + 0.22)
    r_bot = _stack_r(7.50) + 0.22
    r_top = _stack_r(57.40) + 0.22
    for dz in (-0.22, 0.22):
        b.beam((-4.80, 3.60, dz), (-r_bot, 7.60, dz), 0.07, 0.07, m["steel"])
        b.beam((-r_bot, 7.60, dz), (-r_top, 57.60, dz), 0.07, 0.07, m["steel"])
    # Stand-off ladder tie brackets & safety hoops every 4.0 m up the shaft
    for ly in range(10, 58, 4):
        rx = _stack_r(ly)
        b.box((-rx - 0.12, float(ly), 0.0), (0.36, 0.08, 0.50), m["iron"])
        # Semi-circular safety cage ring indicator
        b.box((-rx - 0.56, float(ly), 0.0), (0.07, 0.08, 0.72), m["steel"])
        b.box((-rx - 0.34, float(ly), -0.36), (0.44, 0.08, 0.07), m["steel"])
        b.box((-rx - 0.34, float(ly), 0.36), (0.44, 0.08, 0.07), m["steel"])

    notes = (
        "Midwest kit 60 m tall radial-brick industrial smokestack (10.00 m base diameter, 60.38 m "
        "to aviation beacons). Concrete foundation pad, dark-brick pedestal base with cast-iron "
        "cleanout door (+Z) and boiler-flue breeching collar (-Z), 24-sided tapering radial-brick "
        "shaft with steel compression hoops, caged steel climbing ladder (-X), 9.0 m tall BLANK "
        "painted sign band near the top (`sign_panel`, y = 44.5 .. 53.5 m), corbelled brick crown "
        "with iron cap ring, recessed dark flue bore, and four red aviation beacons. Zero on ground. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_smokestack", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_smokestack", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 30.0, 0.0)))


if __name__ == "__main__":
    build()
