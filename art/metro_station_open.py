"""The metro's open station, Yards and College Hill (DEVLOG Iteration 228, the metro, Part 5 and P2b;
L4's markers). One model, measured in the station's own space: zero on the rail's floor at the
station's place, +z along the line, +x to its right, y up.

  station_open   two side platforms in the open, 3.88 m wide and 1 m high, their edges 3.32 m from the
                 middle (6 cm from a car's side, item 235), 64 m of flat top and a ramp down at each end onto the
                 bed, so the way in from the land at the rails' level is up a ramp; a canopy on posts
                 over each, open over the stairs; a footbridge across both tracks, its deck 6 m over
                 the rails, with a stair at 1 in 2 up from the back of each platform; a dark board
                 hung under each canopy (the board markers' places), benches, a yellow edge line,
                 lamps on the posts. Solid: platforms, ramps, stairs (one ramp under the steps),
                 the deck and its parapets, posts, benches.

Built for both open stations of the region (Windows 85's survey, Windows 99): at Yards the bank is
level with the rails 8 m each side; at College Hill the cut's floor is, out to its north wall at
+7 to +8 m. The footbridge does not reach the land at College Hill (there is no street bridge over
the cut yet: Windows 85 owes one), so there the way in is up the ramps from the cut's floor.

The numbers the game reads (the markers and the way in) are written into
mods/base/blocks/station_open.tscn by hand from the same constants: change both together.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

PLAT_H = 1.0
EDGE = 3.32             # item 235: a car's side is 3.256 m from the middle (track 1.8, half car 1.456 with its skirt), so 6 cm of gap
PLAT_W = 7.2 - EDGE     # 3.88: the platforms' back (OUT) stays at 7.2, where the stairs and footbridge stand
FLAT, RAMP = 32.0, 4.0                 # the flat top runs to |z| = FLAT, the ramp on to FLAT + RAMP
TRACK_APART, GAUGE = 3.6, 1.435
BED_W, BED_L = 8.4, 80.0
DECK = 6.0                             # the footbridge's walking deck over the rails
STAIR_W = 1.6                          # each stair on the back of its platform: x from EDGE+PLAT_W-STAIR_W to EDGE+PLAT_W
STAIR_Z0, SLOPE = 8.0, 0.5
STAIR_Z1 = STAIR_Z0 + (DECK - PLAT_H) / SLOPE     # 18
DECK_Z0, DECK_Z1 = STAIR_Z1, STAIR_Z1 + 2.6       # the deck's width along the line: 18 to 20.6
CANOPY_Y = PLAT_H + 3.6
CANOPY_SPANS = ((-FLAT, STAIR_Z0 - 0.5), (DECK_Z1 + 0.5, FLAT))
POST_X = EDGE + PLAT_W - 0.25

COLOURS = {
    "concrete": "#9a968d", "concrete_dark": "#5e5c58", "slab": "#b3ada0", "edge": "#d9b23a",
    "bed": "#4a453d", "ballast": "#6b655b", "rail": "#77767a", "sleeper": "#4a4038",
    "board": "#15181a", "board_frame": "#3a3f44", "bench": "#5a4532", "steel": "#2f6f6a",
    "roof": "#3f4a4c", "roof_under": "#c9c6bc", "lamp": "#f3efe0", "step": "#9c988f", "nosing": "#c9a634",
    "rail_hand": "#2c3a36", "deck": "#8a867d",
}


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("rail", "steel", "rail_hand", "roof") else 0.9)
            for role, colour in COLOURS.items()}


m = start()
b = Build("station_open")
OUT = EDGE + PLAT_W                    # 7.2: the platforms' back edge
# the bed and tracks the station's length (the line's own bed runs on outside it)
b.box((0, 0.01, 0), (BED_W, 0.02, BED_L), m["ballast"])
for t in (-TRACK_APART / 2, TRACK_APART / 2):
    b.box((t, 0.02, 0), (2.6, 0.02, BED_L), m["bed"])
    for r in (-GAUGE / 2, GAUGE / 2):
        b.box((t + r, 0.075, 0), (0.07, 0.15, BED_L), m["rail"])
    z = -BED_L / 2 + 0.4
    while z < BED_L / 2:
        b.box((t, 0.04, z), (2.4, 0.06, 0.22), m["sleeper"])
        z += 0.8
# the platforms, each with a ramp down at each end
for s in (-1, 1):
    x = s * (EDGE + PLAT_W / 2)
    b.box((x, PLAT_H / 2, 0), (PLAT_W, PLAT_H, FLAT * 2), m["concrete"], solid=True)
    b.box((x, PLAT_H + 0.01, 0), (PLAT_W, 0.02, FLAT * 2), m["slab"])
    b.box((s * (EDGE + 0.3), PLAT_H + 0.02, 0), (0.5, 0.02, FLAT * 2), m["edge"])
    b.box((s * (EDGE + 0.02), PLAT_H / 2, 0), (0.04, PLAT_H, FLAT * 2), m["concrete_dark"])
    for e in (-1, 1):
        x0, x1 = sorted((s * EDGE, s * OUT))
        z0, z1 = sorted((e * FLAT, e * (FLAT + RAMP)))
        tops = [PLAT_H if abs(zz - e * FLAT) < 0.01 else 0.0 for (xx, zz) in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        b.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0.0, PLAT_H, m["concrete"], solid=True, top_y=tops)
# the stairs up to the footbridge, on the back of each platform, rising towards +z
SX0, SX1 = OUT - STAIR_W, OUT
n = int(round((DECK - PLAT_H) / 0.16))
rise, going = (DECK - PLAT_H) / n, (STAIR_Z1 - STAIR_Z0) / n
for s in (-1, 1):
    x0, x1 = sorted((s * SX0, s * SX1))
    sx = (x0 + x1) / 2
    for i in range(n):
        z0 = STAIR_Z0 + i * going
        top = PLAT_H + (i + 1) * rise
        b.box((sx, (PLAT_H + top) / 2, z0 + going / 2), (STAIR_W, top - PLAT_H + 0.02, going), m["step"])
        b.box((sx, top + 0.005, z0 + 0.04), (STAIR_W, 0.01, 0.06), m["nosing"])
    b.slab([(x0, STAIR_Z0), (x1, STAIR_Z0), (x1, STAIR_Z1), (x0, STAIR_Z1)], PLAT_H - 0.3, DECK, m["step"],
           solid=True, seen=False, top_y=[PLAT_H, PLAT_H, DECK, DECK])
    # the stair's inner side: a low wall with a handrail (the outer side is the platform's back edge, railed too)
    for x in (s * (SX0 - 0.06), s * (SX1 + 0.04)):
        b.beam((x, PLAT_H + 0.45, STAIR_Z0 + 0.3), (x, DECK + 0.45, STAIR_Z1), 0.1, 0.9, m["concrete_dark"], solid=True)
        b.beam((x, PLAT_H + 1.0, STAIR_Z0 + 0.3), (x, DECK + 1.0, STAIR_Z1), 0.05, 0.05, m["rail_hand"])
# the footbridge: a deck across both platforms and tracks, parapets on its long sides
DX = OUT + 0.1
b.box((0, DECK - 0.2, (DECK_Z0 + DECK_Z1) / 2), (DX * 2, 0.4, DECK_Z1 - DECK_Z0), m["deck"], solid=True)
b.box((0, DECK - 0.55, (DECK_Z0 + DECK_Z1) / 2), (DX * 2 - 0.4, 0.3, DECK_Z1 - DECK_Z0 - 0.6), m["concrete_dark"])     # its beam
for z in (DECK_Z1 + 0.06,):
    b.box((0, DECK + 0.55, z), (DX * 2, 1.1, 0.12), m["concrete_dark"], solid=True)
# the stair side of the deck: a parapet between the two stair heads
b.box((0, DECK + 0.55, DECK_Z0 - 0.06), ((SX0 - 0.12) * 2, 1.1, 0.12), m["concrete_dark"], solid=True)
for s in (-1, 1):
    b.box((s * (DX + 0.06), DECK + 0.55, (DECK_Z0 + DECK_Z1) / 2), (0.12, 1.1, DECK_Z1 - DECK_Z0), m["concrete_dark"], solid=True)
    # the deck's piers, at the platforms' backs
    for z in (DECK_Z0 + 0.3, DECK_Z1 - 0.3):
        b.box((s * (OUT - 0.2), (PLAT_H + DECK - 0.4) / 2, z), (0.3, DECK - 0.4 - PLAT_H, 0.3), m["concrete_dark"], solid=True)
# the canopies: posts at the platform's back, a roof sloping a little towards the track
for s in (-1, 1):
    for (za, zb) in CANOPY_SPANS:
        cz, cl = (za + zb) / 2, zb - za
        b.box((s * (EDGE + PLAT_W / 2 + 0.1), CANOPY_Y + 0.08, cz), (PLAT_W + 0.4, 0.12, cl), m["roof"], solid=True)   # solid: one who hops the footbridge's parapet lands on it (pool P78)
        b.box((s * (EDGE + PLAT_W / 2 + 0.1), CANOPY_Y, cz), (PLAT_W + 0.3, 0.04, cl - 0.1), m["roof_under"])
        b.box((s * (EDGE + 0.15), CANOPY_Y - 0.15, cz), (0.1, 0.3, cl), m["roof"])     # the fascia at the track side
        k = max(1, int(round(cl / 8.0)))
        for i in range(k + 1):
            z = za + 0.3 + (cl - 0.6) * i / k
            b.box((s * POST_X, (PLAT_H + CANOPY_Y) / 2, z), (0.16, CANOPY_Y - PLAT_H, 0.16), m["steel"], solid=True)
            b.box((s * (POST_X - 0.35), CANOPY_Y - 0.25, z), (0.5, 0.08, 0.2), m["lamp"])
# the boards, hung under each canopy facing the track, the board markers' places
for s in (-1, 1):
    b.box((s * (OUT - 2.0), PLAT_H + 2.6, -12.0), (0.08, 0.8, 2.2), m["board_frame"])
    b.box((s * (OUT - 2.05), PLAT_H + 2.6, -12.0), (0.02, 0.6, 2.0), m["board"])
    b.box((s * (OUT - 2.0), PLAT_H + 3.25, -12.6), (0.03, 0.5, 0.03), m["steel"])
    b.box((s * (OUT - 2.0), PLAT_H + 3.25, -11.4), (0.03, 0.5, 0.03), m["steel"])
# benches against the posts, and a railing along each platform's back
for s in (-1, 1):
    for z in (-24.0, -4.0, 26.0):
        b.box((s * (OUT - 0.6), PLAT_H + 0.45, z), (0.45, 0.06, 2.0), m["bench"], solid=True)
        for dz in (-0.8, 0.8):
            b.box((s * (OUT - 0.6), PLAT_H + 0.21, z + dz), (0.06, 0.42, 0.06), m["steel"])
    x = s * (OUT - 0.04)
    for (za, zb) in ((-FLAT, STAIR_Z0), (DECK_Z1, FLAT)):
        b.beam((x, PLAT_H + 1.05, za), (x, PLAT_H + 1.05, zb), 0.05, 0.05, m["rail_hand"])
        b.hit((x, PLAT_H + 0.55, (za + zb) / 2), (0.08, 1.1, zb - za))
        z = za
        while z <= zb:
            b.box((x, PLAT_H + 0.52, z), (0.05, 1.05, 0.05), m["rail_hand"])
            z += 2.0
b.done("The metro's open station (Yards, College Hill): two side platforms 3.88 m wide at 1 m, the edges 3.32 m from the "
       "middle, 64 m flat and a ramp at each end; canopies on posts; a footbridge 6 m over the rails with a stair "
       "up from each platform. Zero on the rail's floor at the station's place; +z along the line. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 2.5, 0)))


# ---------------------------------------------------------------------------------------
# Its far level (pool P78): the same shape in a few boxes, no sleepers, rails, posts or railings.
# Godot's importer cannot thin the near model (its boxes have hard edges; let it merge them and
# the canopies fold into dark wedges), so station_open.tscn draws this one past FAR_FROM metres.
m = start()
f = Build("station_open_far", solid_name=None)
f.box((0, 0.01, 0), (BED_W, 0.02, BED_L), m["ballast"])
for t in (-TRACK_APART / 2, TRACK_APART / 2):
    f.box((t, 0.04, 0), (2.6, 0.06, BED_L), m["bed"])
for s in (-1, 1):
    x = s * (EDGE + PLAT_W / 2)
    f.box((x, PLAT_H / 2, 0), (PLAT_W, PLAT_H, FLAT * 2), m["slab"])
    f.box((s * (EDGE + 0.3), PLAT_H + 0.02, 0), (0.5, 0.02, FLAT * 2), m["edge"])
    for e in (-1, 1):
        x0, x1 = sorted((s * EDGE, s * OUT))
        z0, z1 = sorted((e * FLAT, e * (FLAT + RAMP)))
        tops = [PLAT_H if abs(zz - e * FLAT) < 0.01 else 0.0 for (xx, zz) in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        f.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0.0, PLAT_H, m["concrete"], top_y=tops)
    x0, x1 = sorted((s * SX0, s * SX1))
    f.slab([(x0, STAIR_Z0), (x1, STAIR_Z0), (x1, STAIR_Z1), (x0, STAIR_Z1)], PLAT_H - 0.3, DECK, m["step"],
           top_y=[PLAT_H, PLAT_H, DECK, DECK])
    for (za, zb) in CANOPY_SPANS:
        cz, cl = (za + zb) / 2, zb - za
        f.box((s * (EDGE + PLAT_W / 2 + 0.1), CANOPY_Y + 0.05, cz), (PLAT_W + 0.4, 0.18, cl), m["roof"])
        k = max(1, int(round(cl / 8.0)))
        for i in range(k + 1):                                                         # the posts, where the near model has them
            f.box((s * POST_X, (PLAT_H + CANOPY_Y) / 2, za + 0.3 + (cl - 0.6) * i / k), (0.16, CANOPY_Y - PLAT_H, 0.16), m["steel"])
f.box((0, DECK - 0.35, (DECK_Z0 + DECK_Z1) / 2), (DX * 2, 0.7, DECK_Z1 - DECK_Z0), m["deck"])
f.box((0, DECK + 0.55, (DECK_Z0 + DECK_Z1) / 2), (DX * 2 + 0.24, 1.1, DECK_Z1 - DECK_Z0 + 0.24), m["concrete_dark"])
f.done("The open station's far level: its bed, platforms, ramps, stairs, footbridge and canopies in a few boxes, "
       "drawn only. Zero as station_open's.", shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((0, 2.5, 0)))
