"""The mill village's covered bridge, from reference photographs walaby supplied (made on
the Mac at his word, 2026-12-06; the PC sets it over its creek, just upstream of the dam's
crest, and owns its look).

Run with:  python art/build.py covered_bridge
Writes mods/base/models/covered_bridge.glb and art/data/covered_bridge.json:

  a double span 78 m long, its timber house on stone-faced concrete abutments and one pier
  with a cutwater; inside each wall a timber truss (chords, posts, braces) with an arch
  through each span, tie beams overhead; board siding outside, small square windows with
  white trim two to a span, a metal roof. The deck is 7.6 m clear between the trusses and
  4.6 m clear under the tie beams, so a car (or a truck) drives through.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The deck runs along x;
zero is on the deck's top over the pier. The approaches on the abutments run to x = +-44
at the deck's height, to meet a way's ends. The creek flows to +z (upstream is -z, where the
pier's cutwater points).

Roles: "siding", "trim", "roof", "timber", "deck", "stone", "concrete", "dark", "mortar", "paving".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

# (Item 269, walaby's photos: the stone and concrete read as flat yellow and cream. Greyer, darker
# stone with its courses picked out, a weathered concrete, and the approaches' tops paved like the road.)
COLOURS = {"siding": "#8e2c27", "trim": "#e8e4da", "roof": "#8d9193", "timber": "#6e5236",
           "deck": "#76664f", "stone": "#857a68", "concrete": "#8a8781", "dark": "#1f1b18",
           "mortar": "#4d4840", "paving": "#55534f"}

oc.reset()
m = {role: oc.mat(role, c, rough=0.45 if role == "roof" else 0.9) for role, c in COLOURS.items()}
br = Build("covered_bridge")

HALF_L = 39.0                     # the house runs x -39 to 39: two spans of 38 m and the pier
CLEAR = 7.6                       # between the trusses
HEAD = 4.6                        # under the tie beams
WALL_TOP = 5.2                    # the eaves
WT = 0.3                          # the wall (siding and truss) thickness
ZW = CLEAR / 2 + WT / 2           # the walls' middles, either side
REACH = 44.0                      # the approaches' ends
FOOT = -6.5                       # the creek bed under the bridge
PIER = 1.2                        # the pier's half-thickness along x

# --- The deck: planks on a solid slab, floor beams and stringers under it.
br.box((0, -0.15, 0), (2 * HALF_L + 1.0, 0.3, CLEAR + 2 * WT), m["deck"], solid=True)
for i in range(int(2 * HALF_L / 1.5) + 1):
    x = -HALF_L + 1.5 * i
    br.box((x, -0.55, 0), (0.3, 0.5, CLEAR + 2 * WT + 0.6), m["timber"])
for z in (-ZW, ZW, -ZW / 3, ZW / 3):
    br.box((0, -1.0, z), (2 * HALF_L, 0.6, 0.35), m["timber"], solid=abs(z) > 1.0)
for z in (-CLEAR / 2 + 0.15, CLEAR / 2 - 0.15):
    br.box((0, 0.15, z), (2 * HALF_L, 0.3, 0.3), m["timber"], solid=True)       # the wheel guards

# --- The abutments and the approaches on them; the pier with its cutwater upstream.
for sign in (-1, 1):
    x0, x1 = sign * (HALF_L - 1.0), sign * REACH
    cx, lx = (x0 + x1) / 2, abs(x1 - x0)
    br.box((cx, (FOOT - 0.3) / 2, 0), (lx, -FOOT - 0.3, CLEAR + 3.0), m["concrete"], solid=True)
    # the approach's top, the abutment's whole width (item 269: only the deck's width was raised, a
    # 0.3 m step down to a shoulder each side, and a slot between the shoulder and the wing walls)
    br.box((cx, -0.155, 0), (lx, 0.29, CLEAR + 3.0), m["paving"], solid=True)    # (1 cm under the deck where they meet: no flicker)
    for i in range(1, 10):                                                                # the stone facing's courses
        y = FOOT + 0.62 * i
        br.box((sign * (HALF_L - 1.02), y, 0), (0.04, 0.05, CLEAR + 3.02), m["mortar"])
    br.box((sign * (HALF_L - 0.95), (FOOT - 0.3) / 2, 0), (0.12, -FOOT - 0.3, CLEAR + 3.0), m["stone"])
    for z in (-1, 1):                                                                     # wing walls along the bank
        br.box((sign * (HALF_L + 1.5), (FOOT + 0.6) / 2, z * (CLEAR / 2 + 1.85)), (5.0, -FOOT + 0.6, 0.8), m["stone"], solid=True)
        for i in range(1, 11):                                                            # its courses, both faces
            for f in (-1, 1):
                br.box((sign * (HALF_L + 1.5), FOOT + 0.62 * i, z * (CLEAR / 2 + 1.85) + f * 0.41), (5.02, 0.04, 0.02), m["mortar"])
    for i in range(1, 10):                                                                # the abutment's sides
        for f in (-1, 1):
            br.box((cx, FOOT + 0.62 * i, f * ((CLEAR + 3.0) / 2 + 0.01)), (lx, 0.04, 0.02), m["mortar"])
br.box((0, (FOOT - 1.0) / 2, 0), (2 * PIER, -FOOT - 1.0, CLEAR + 2.0), m["stone"], solid=True)
br.seen.prism((0, (CLEAR + 2.0) / 2 + 1.2, FOOT, 2 * PIER, 2.4), (0, (CLEAR + 2.0) / 2 + 0.6, -1.0, 2 * PIER * 0.3, 1.2), m["stone"])
br.solid.prism((0, (CLEAR + 2.0) / 2 + 1.2, FOOT, 2 * PIER, 2.4), (0, (CLEAR + 2.0) / 2 + 0.6, -1.0, 2 * PIER * 0.3, 1.2), m["stone"])
br.box((0, -1.1, 0), (2 * PIER + 0.4, 0.2, CLEAR + 2.4), m["concrete"])                # the pier's cap
for i in range(1, 9):                                                                     # the pier's courses
    for f in (-1, 1):
        br.box((f * (PIER + 0.01), FOOT + 0.62 * i, 0), (0.02, 0.04, CLEAR + 2.0), m["mortar"])

# --- The walls: board siding outside, with small square windows two to a span.
WINDOWS = (-27.0, -12.0, 12.0, 27.0)
WIN = 1.1
for sign in (-1, 1):
    z = sign * ZW
    br.wall("x", z, -HALF_L, HALF_L, WALL_TOP, m["siding"], gaps=[(x, WIN, 2.6, 2.6 + WIN * 0.8) for x in WINDOWS], thick=WT, bottom=-0.4)
    zo = sign * (ZW + WT / 2 + 0.03)
    for x in WINDOWS:
        br.box((x, 2.6 + WIN * 0.4, zo), (WIN + 0.2, 0.1, 0.05), m["trim"])     # (the sill)
        br.box((x, 2.6 + WIN * 0.8 + 0.05, zo), (WIN + 0.3, 0.1, 0.05), m["trim"])
        br.box((x, 2.55, zo), (WIN + 0.3, 0.1, 0.05), m["trim"])
        for dx in (-WIN / 2 - 0.05, WIN / 2 + 0.05):
            br.box((x + dx, 2.6 + WIN * 0.4, zo), (0.1, WIN * 0.8 + 0.1, 0.05), m["trim"])
        br.box((x, 2.6 + WIN * 0.8 + 0.3, sign * (ZW + WT / 2 + 0.25)), (WIN + 0.5, 0.06, 0.5), m["siding"])   # the little hood
    for i in range(int(2 * HALF_L / 0.6)):                                                # the boards' joints
        x = -HALF_L + 0.3 + 0.6 * i
        if all(abs(x - w) > WIN / 2 + 0.1 for w in WINDOWS):
            br.box((x, (WALL_TOP - 0.4) / 2, sign * (ZW + WT / 2 + 0.01)), (0.04, WALL_TOP + 0.4, 0.02), m["dark"])
# The portals: the board gable over each opening (the triangle is the roof's end), painted
# white as in walaby's reference (Windows 90; red until then).
for sign in (-1, 1):
    br.box((sign * (HALF_L - 0.15), (HEAD + WALL_TOP) / 2 + 0.05, 0), (0.3, WALL_TOP - HEAD - 0.1, CLEAR + 2 * WT), m["trim"], solid=True)
    br.box((sign * (HALF_L + 0.02), HEAD, 0), (0.1, 0.2, CLEAR), m["trim"])

# --- The trusses inside each wall: chords, posts every 3 m, braces, and an arch per span.
for sign in (-1, 1):
    z = sign * (CLEAR / 2 + 0.05)
    br.box((0, 0.45, z), (2 * HALF_L, 0.3, 0.3), m["timber"])
    br.box((0, HEAD - 0.15, z), (2 * HALF_L, 0.3, 0.3), m["timber"])
    for span in (-1, 1):
        a, c = (-HALF_L, -PIER) if span < 0 else (PIER, HALF_L)
        posts = [a + (c - a) * i / 12 for i in range(13)]
        for x in posts:
            br.box((x, (HEAD + 0.3) / 2, z), (0.25, HEAD - 0.3, 0.25), m["timber"])
        for i in range(12):
            x0, x1 = posts[i], posts[i + 1]
            up = (i < 6) == (span < 0)
            br.beam((x0, 0.6 if up else HEAD - 0.3, z), (x1, HEAD - 0.3 if up else 0.6, z), 0.2, 0.2, m["timber"])
        n = 12
        for i in range(n):                                                                # the arch, springing from the deck's ends
            t0, t1 = i / n, (i + 1) / n
            y0 = 0.4 + (HEAD - 0.8) * math.sin(math.pi * t0)
            y1 = 0.4 + (HEAD - 0.8) * math.sin(math.pi * t1)
            br.beam((a + (c - a) * t0, y0, z - sign * 0.2), (a + (c - a) * t1, y1, z - sign * 0.2), 0.22, 0.4, m["timber"])
# Tie beams overhead, across.
for i in range(27):
    x = -HALF_L + 3.0 * i
    br.box((x, HEAD + 0.12, 0), (0.25, 0.25, CLEAR + 0.2), m["timber"], solid=True)

# --- The roof: metal, its ridge along the bridge, a little overhang at the eaves and ends.
br.gable((0, WALL_TOP, 0), (2 * HALF_L + 1.0, CLEAR + 2 * WT + 1.0), 1.7, m["roof"], ridge="x", ends=m["trim"])
br.box((0, WALL_TOP - 0.02, 0), (2 * HALF_L, 0.04, CLEAR), m["timber"])

br.done("The mill village's covered bridge: two 38 m spans and a pier, 78 m long, timber trusses with an arch each span, board siding, two small windows a span, metal roof. "
        "Deck 7.6 m clear, 4.6 m headroom; approaches to x = +-44 at the deck's height. Zero on the deck over the pier; the deck runs along x; the cutwater points upstream (-z). "
        "Solid shape: 'solid-colonly'. Made from reference photographs walaby supplied.",
        shots=(("front", 15, 6), ("back", 200, 20)), middle=(0, 0, 0.5))
