"""Midwest Kit: enclosed steel industrial conveyor gallery bridge (44.00 m long x 3.00 m wide,
5.00 m underside clearance, braced steel support leg at each end) for crossing a works street.

Run with:  python3 art/build.py kit_conveyor_bridge
Writes mods/base/models/kit_conveyor_bridge.glb and art/data/kit_conveyor_bridge.json.

A classic Midwest cereal-works or glass-works elevated conveyor gallery bridging a street:
  * Length: 44.00 m along X (-22.00 .. +22.00); width: 3.00 m along Z (-1.50 .. +1.50).
  * Underside clearance: strictly 5.00 m above ground across the entire 39.6 m clear span so
    trucks and street traffic pass cleanly beneath it.
  * Support legs: one X-braced steel bent at each end (x = -20.60 and x = +20.60) grounded on
    poured-concrete pedestal piers (-0.45 .. +0.65 m).
  * Gallery: riveted dark-steel side Warren trusses wrapping a corrugated galvanized-steel
    enclosed conveyor tunnel (y = 5.00 .. 8.55 m) with rhythmic industrial inspection windows
    along both sides, shallow pitched roof with rotary exhaust vents, yellow underside clearance
    fascia bands, and flanged building-connection collars at both ends.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#394348",
    "steel_dark": "#282f33",
    "galv": "#8e969b",
    "galv_rib": "#747d82",
    "roof": "#5c6469",
    "glass": "#243540",
    "concrete": "#929088",
    "hazard": "#d4a42c",
    "dark": "#1b1d1f",
}

LX, WZ = 44.00, 3.00
W, E = -LX / 2, LX / 2             # -22.00 .. +22.00
N, S = -WZ / 2, WZ / 2             # -1.50 .. +1.50
CLEAR_Y = 5.00                     # Underside strictly 5.00 m above ground!
GALL_TOP_Y = 7.90
RIDGE_Y = 8.55


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("glass", "galv") else 0.86) for role, c in COLOURS.items()}
    b = Build("kit_conveyor_bridge")
    b.first = m["steel"]

    # --- Enclosed Corrugated Galvanized Steel Gallery Body (y = 5.10 .. 7.90 m, 44.00 x 2.84 m) ---
    b.box((0.0, (CLEAR_Y + 0.10 + GALL_TOP_Y) / 2, 0.0), (LX, GALL_TOP_Y - (CLEAR_Y + 0.10), WZ - 0.16),
          m["galv"], solid=True)
    # Bottom structural steel deck plate strictly at y = 5.00 .. 5.14 m (underside = 5.00 exact!)
    b.box((0.0, CLEAR_Y + 0.07, 0.0), (LX, 0.14, WZ), m["steel_dark"], solid=True)
    # Shallow pitched corrugated steel roof over gallery (y = 7.90 .. 8.55 m)
    b.gable((0.0, GALL_TOP_Y, 0.0), (LX, WZ + 0.24), RIDGE_Y - GALL_TOP_Y, m["roof"], ridge="x", ends=m["galv_rib"])

    # --- Riveted Exterior Steel Side Trusses, Inspection Windows & Corrugation Ribs (+Z and -Z) ---
    BAY_N = 11                     # 11 x 4.00 m truss bays = 44.00 m exact!
    BAY_W = LX / BAY_N             # 4.00 m
    for sgn in (-1, 1):
        zf = sgn * (WZ / 2 - 0.05)
        # Continuous bottom and top steel truss chords
        b.box((0.0, CLEAR_Y + 0.14, zf), (LX, 0.24, 0.18), m["steel"])
        b.box((0.0, GALL_TOP_Y - 0.12, zf), (LX, 0.22, 0.18), m["steel"])
        # Yellow clearance hazard band along the bottom chord over the street span (-18 .. +18)
        b.box((0.0, CLEAR_Y + 0.14, sgn * (WZ / 2 + 0.045)), (34.00, 0.16, 0.04), m["hazard"])
        # Vertical steel truss posts & diagonal Warren truss braces along all 11 bays
        for k in range(BAY_N + 1):
            px = W + k * BAY_W
            b.box((px, (CLEAR_Y + 0.14 + GALL_TOP_Y - 0.12) / 2, zf), (0.18, GALL_TOP_Y - CLEAR_Y - 0.26, 0.16), m["steel"])
            if k < BAY_N:
                x0, x1 = px, px + BAY_W
                xm = (x0 + x1) / 2
                # Alternating Warren truss diagonal strut
                if k % 2 == 0:
                    b.beam((x0, CLEAR_Y + 0.22, zf), (x1, GALL_TOP_Y - 0.20, zf), 0.12, 0.12, m["steel"])
                else:
                    b.beam((x0, GALL_TOP_Y - 0.20, zf), (x1, CLEAR_Y + 0.22, zf), 0.12, 0.12, m["steel"])
                # Corrugation vertical seam ribs
                for rx in (x0 + 1.0, x0 + 2.0, x0 + 3.0):
                    b.box((rx, (CLEAR_Y + 0.26 + GALL_TOP_Y - 0.22) / 2, sgn * (WZ / 2 - 0.08)),
                          (0.05, GALL_TOP_Y - CLEAR_Y - 0.50, 0.05), m["galv_rib"])
                # Industrial wired-glass inspection window centered in each truss bay
                b.box((xm, 6.68, sgn * (WZ / 2 - 0.07)), (1.50, 0.84, 0.06), m["glass"])
                b.box((xm, 6.68, sgn * (WZ / 2 - 0.03)), (1.58, 0.06, 0.05), m["steel_dark"])
                b.box((xm, 6.68, sgn * (WZ / 2 - 0.03)), (0.06, 0.88, 0.05), m["steel_dark"])
                b.box((xm, 6.23, sgn * (WZ / 2 - 0.02)), (1.64, 0.08, 0.08), m["steel"])
                b.box((xm, 7.13, sgn * (WZ / 2 - 0.02)), (1.64, 0.08, 0.08), m["steel"])

    # --- End Wall Connection Collars (-X = -22.00 & +X = +22.00) & Roof Exhaust Vents ---
    for sgn, xf in ((-1, W), (1, E)):
        b.box((xf + sgn * 0.04, 6.50, 0.0), (0.12, 2.74, WZ + 0.08), m["steel_dark"])
        b.box((xf + sgn * 0.08, 6.50, 0.0), (0.08, 2.10, 2.10), m["dark"])
    for vx in (-12.0, 0.0, 12.0):
        b.seen.lathe((vx, 0.0), [(RIDGE_Y - 0.05, 0.22), (RIDGE_Y + 0.45, 0.22), (RIDGE_Y + 0.55, 0.36), (RIDGE_Y + 0.72, 0.0)],
                     10, m["galv"])

    # --- Two Braced Steel Support Leg Bents (one at each end: x = -20.60 and x = +20.60) ---
    for lx in (-20.60, 20.60):
        # Heavy steel bolster beam directly beneath gallery underside (y = 4.66 .. 5.00 m at the leg only!)
        b.box((lx, 4.83, 0.0), (0.56, 0.34, WZ + 0.28), m["steel_dark"], solid=True)
        # Twin battered steel H-columns on poured concrete foundation pedestals
        for sgn in (-1, 1):
            z_top = sgn * 1.28
            z_bot = sgn * 1.62
            b.box((lx, 0.12, z_bot), (0.86, 1.14, 0.86), m["concrete"], solid=True)   # -0.45 .. +0.69 m
            b.beam((lx, 0.65, z_bot), (lx, 4.75, z_top), 0.32, 0.32, m["steel"], solid=True)
        # Horizontal tie strut & steel X-bracing between the two leg columns
        b.box((lx, 2.75, 0.0), (0.18, 0.18, 2.90), m["steel"])
        b.beam((lx, 0.85, -1.55), (lx, 2.75, 1.40), 0.10, 0.10, m["steel_dark"])
        b.beam((lx, 0.85, 1.55), (lx, 2.75, -1.40), 0.10, 0.10, m["steel_dark"])
        b.beam((lx, 2.75, -1.40), (lx, 4.65, 1.25), 0.10, 0.10, m["steel_dark"])
        b.beam((lx, 2.75, 1.40), (lx, 4.65, -1.25), 0.10, 0.10, m["steel_dark"])

    notes = (
        "Midwest kit enclosed steel industrial conveyor gallery bridge (44.00 m long along X by "
        "3.00 m wide along Z; underside strictly 5.00 m above ground across the 39.6 m clear street "
        "span). One X-braced steel support leg bent on concrete pedestals at each end (x = +-20.60 m), "
        "riveted exterior steel Warren side trusses, corrugated galvanized steel enclosure with 11 "
        "industrial inspection windows per side, yellow clearance hazard fascia bands, pitched roof "
        "with rotary vents, and flanged end connection collars. Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_conveyor_bridge", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_conveyor_bridge", record["size_m"], shots=(("front", 24, 16), ("back", 204, 16)), middle=bl((0, 4.4, 0.0)))


if __name__ == "__main__":
    build()
