"""The Wend ferry's landings (the PC's item 242; walaby, 2026-12-07 21:03: "yards station is so close to
the water it should also be a port, maybe for a ferry?"). Timber on tarred piles, as the docks of the
railway years were built (mods/base/lore/city.md, "The Railway Years").

Run with:  python art/build.py ferry_landing
Writes these models to mods/base/models/ and their records to art/data/. Every one is measured the game's
way (x east, y up, z south) and stood by tools/make_ferry.py, which reads the capitals below: change both
together.

  ferry_stage      the landing stage the ferry lies against: a timber deck STAGE_W across and STAGE_L along
                   the berth, on piles PILE_DOWN deep, a rubbing strake and four bollards on its berth edge,
                   a rail round its other three sides with a gap GAP wide in the middle of its back for the
                   walk, and two lamps. Zero on the deck's top at the middle of its berth edge; the berth is
                   at -x (the ferry lies along z there), the deck runs to +x.
  ferry_walk       WALK_L of the walk out to the stage: a timber deck WALK_W wide on two piles, a rail each
                   side. Zero on the deck's top at the middle of its west end; it runs to +x. Laid end to end.
  ferry_shelter    the waiting shelter on the stage: timber back and ends, a felt roof falling to the back,
                   a bench. Zero on the deck at the middle of its open front, which looks to -x; SHELTER_L
                   along z.
  ferry_board      the timetable board: a dark board on two posts, a pale frame and a little roof. Zero on
                   the ground under its middle; its face looks to -z, BOARD_SIZE (width, height) at BOARD_Y.
  ferry_sign       the sign at the way in: a post with a blue plate, an anchor-and-wave mark and an arrow
                   (the words are a Label3D in the block, tools/make_ferry.py). Zero on the ground at the
                   post's foot; the plate's face looks to -z, its arrow points to +x.

Solid: the decks (one slab each), the rails, the piles, the bollards, the shelter's walls, roof and bench,
the board's posts, the sign's post.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "deck": "#7a6248", "deck_dark": "#5a4634", "pile": "#2a2622", "rail": "#d8d4c6", "iron": "#262829",
    "strake": "#3d3227", "felt": "#2f3335", "board": "#14181b", "frame": "#cfcab8", "plate": "#1f4f9c",
    "mark": "#f2efe4", "lamp": "#f3efe0", "post": "#3a3f44",
}

STAGE_W, STAGE_L, PILE_DOWN, GAP = 8.0, 24.0, 7.0, 3.0
WALK_W, WALK_L = 3.0, 10.0
SHELTER_L, SHELTER_D, SHELTER_H = 6.0, 2.2, 2.7
BOARD_SIZE, BOARD_Y = (1.6, 1.1), 1.7
RAIL_H = 1.1


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.35 if role in ("iron", "rail", "lamp") else 0.9)
            for role, colour in COLOURS.items()}


def rail(b, m, a, c):
    """A rail from a to c (x, z) on the deck: a top rail and a mid rail on posts every 2 m, solid as one thin wall."""
    import math
    (ax, az), (cx, cz) = a, c
    L = math.hypot(cx - ax, cz - az)
    b.beam((ax, RAIL_H, az), (cx, RAIL_H, cz), 0.07, 0.07, m["rail"])
    b.beam((ax, RAIL_H * 0.5, az), (cx, RAIL_H * 0.5, cz), 0.05, 0.05, m["rail"])
    n = max(1, int(round(L / 2.0)))
    for k in range(n + 1):
        t = k / n
        b.box((ax + (cx - ax) * t, RAIL_H / 2, az + (cz - az) * t), (0.08, RAIL_H, 0.08), m["rail"])
    b.beam((ax, RAIL_H / 2, az), (cx, RAIL_H / 2, cz), 0.06, RAIL_H, m["rail"], solid=True, seen=False)


# ---------------------------------------------------------------------------------------
# The landing stage.
m = start()
s = Build("ferry_stage")
L2 = STAGE_L / 2
s.box((STAGE_W / 2, -0.2, 0), (STAGE_W, 0.4, STAGE_L), m["deck"], solid=True)                       # the deck
for k in range(int(STAGE_L / 0.5)):                                                                  # the planks' joints
    s.box((STAGE_W / 2, 0.003, -L2 + 0.25 + k * 0.5), (STAGE_W - 0.1, 0.006, 0.02), m["deck_dark"])
s.box((STAGE_W / 2, -0.55, 0), (STAGE_W - 0.4, 0.3, STAGE_L - 0.4), m["deck_dark"])                  # the bearers under
for x in (0.3, STAGE_W / 2, STAGE_W - 0.3):                                                          # the piles
    for z in (-L2 + 0.4, -L2 / 2, 0.0, L2 / 2, L2 - 0.4):
        s.box((x, -PILE_DOWN / 2, z), (0.35, PILE_DOWN, 0.35), m["pile"], solid=True)
s.box((-0.12, -0.35, 0), (0.24, 0.5, STAGE_L), m["strake"], solid=True)                              # the rubbing strake on the berth edge
for z in (-L2 + 1.5, -L2 / 3, L2 / 3, L2 - 1.5):                                                     # the bollards
    s.box((0.45, 0.22, z), (0.32, 0.44, 0.32), m["iron"], solid=True)
    s.box((0.45, 0.47, z), (0.44, 0.08, 0.44), m["iron"])
rail(s, m, (0.3, -L2 + 0.1), (STAGE_W - 0.1, -L2 + 0.1))                                             # the north and south ends
rail(s, m, (0.3, L2 - 0.1), (STAGE_W - 0.1, L2 - 0.1))
rail(s, m, (STAGE_W - 0.1, -L2 + 0.1), (STAGE_W - 0.1, -GAP / 2))                                    # the back, open in the middle for the walk
rail(s, m, (STAGE_W - 0.1, GAP / 2), (STAGE_W - 0.1, L2 - 0.1))
for z in (-L2 + 0.1, L2 - 0.1):                                                                      # a lamp at each back corner
    s.box((STAGE_W - 0.4, 2.0, z), (0.12, 4.0, 0.12), m["post"])
    s.box((STAGE_W - 0.4, 4.05, z), (0.36, 0.3, 0.36), m["lamp"])
s.done("The Wend ferry's landing stage: a timber deck 8 m across and 24 m along the berth on tarred piles 7 m deep, a rubbing "
       "strake and four bollards on the berth edge (-x), a rail round the other three sides with a 3 m gap in the back for the "
       "walk, two lamps. Zero on the deck's top at the middle of its berth edge. Solid shape: 'solid-colonly'.",
       shots=(("front", 250, 20), ("back", 70, 20)), middle=bl((STAGE_W / 2, 0, 0)))


# ---------------------------------------------------------------------------------------
# A length of the walk.
m = start()
w = Build("ferry_walk")
w.box((WALK_L / 2, -0.15, 0), (WALK_L, 0.3, WALK_W), m["deck"], solid=True)
for k in range(int(WALK_L / 0.5)):
    w.box((0.25 + k * 0.5, 0.003, 0), (0.02, 0.006, WALK_W - 0.1), m["deck_dark"])
for x in (0.3, WALK_L / 2 + 0.3):
    for z in (-WALK_W / 2 + 0.2, WALK_W / 2 - 0.2):
        w.box((x, -PILE_DOWN / 2, z), (0.3, PILE_DOWN, 0.3), m["pile"], solid=True)
    w.box((x, -0.45, 0), (0.25, 0.3, WALK_W), m["deck_dark"])
for z in (-WALK_W / 2 + 0.05, WALK_W / 2 - 0.05):
    rail(w, m, (0.0, z), (WALK_L, z))
w.done("A 10 m length of the walk out to the ferry's stage: a timber deck 3 m wide on piles, a rail each side. Zero on the deck's "
       "top at the middle of its west end; it runs to +x. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 25), ("back", 210, 25)), middle=bl((WALK_L / 2, 0, 0)))


# ---------------------------------------------------------------------------------------
# The waiting shelter.
m = start()
h = Build("ferry_shelter")
S2 = SHELTER_L / 2
h.wall("z", SHELTER_D - 0.1, -S2, S2, SHELTER_H - 0.25, m["deck_dark"], thick=0.15)                  # the back
for sgn in (-1, 1):
    h.wall("x", sgn * (S2 - 0.08), 0.5, SHELTER_D, SHELTER_H - 0.25, m["deck_dark"], thick=0.15)     # the ends, open at the front corner
h.slab([(-0.4, -S2 - 0.3), (SHELTER_D + 0.25, -S2 - 0.3), (SHELTER_D + 0.25, S2 + 0.3), (-0.4, S2 + 0.3)],
       SHELTER_H - 0.25, SHELTER_H - 0.12, m["felt"], solid=True,
       top_y=[SHELTER_H, SHELTER_H - 0.4, SHELTER_H - 0.4, SHELTER_H],
       bottom_y=[SHELTER_H - 0.13, SHELTER_H - 0.53, SHELTER_H - 0.53, SHELTER_H - 0.13])                               # the roof, falling to the back
h.box((SHELTER_D - 0.55, 0.45, 0), (0.45, 0.06, SHELTER_L - 0.8), m["deck"], solid=True)             # the bench
for z in (-S2 + 0.8, 0.0, S2 - 0.8):
    h.box((SHELTER_D - 0.55, 0.21, z), (0.3, 0.42, 0.1), m["iron"])
h.done("The Wend ferry's waiting shelter: timber back and ends, a felt roof falling to the back, a bench. Zero on the deck at the "
       "middle of its open front (looking to -x); 6 m along z. Solid shape: 'solid-colonly'.",
       shots=(("front", 250, 10), ("back", 70, 15)), middle=bl((SHELTER_D / 2, 1.3, 0)))


# ---------------------------------------------------------------------------------------
# The timetable board.
m = start()
t = Build("ferry_board")
bw, bh = BOARD_SIZE
for x in (-bw / 2 - 0.1, bw / 2 + 0.1):
    t.box((x, (BOARD_Y + bh / 2 + 0.2) / 2, 0.0), (0.1, BOARD_Y + bh / 2 + 0.2, 0.1), m["post"], solid=True)
t.box((0, BOARD_Y, 0.03), (bw + 0.16, bh + 0.16, 0.05), m["frame"])
t.box((0, BOARD_Y, 0.0), (bw, bh, 0.04), m["board"])
for k in range(5):                                                                                   # the times' rows, pale lines
    t.box((-bw / 4, BOARD_Y + bh / 2 - 0.3 - k * 0.15, -0.025), (bw * 0.35, 0.03, 0.01), m["mark"])
    t.box((bw / 4, BOARD_Y + bh / 2 - 0.3 - k * 0.15, -0.025), (bw * 0.25, 0.03, 0.01), m["mark"])
t.slab([(-bw / 2 - 0.25, -0.25), (bw / 2 + 0.25, -0.25), (bw / 2 + 0.25, 0.25), (-bw / 2 - 0.25, 0.25)],
       BOARD_Y + bh / 2 + 0.2, BOARD_Y + bh / 2 + 0.3, m["felt"])
t.done("The Wend ferry's timetable board: a dark board 1.6 by 1.1 m in a pale frame on two posts, a little roof. Zero on the "
       "ground under its middle; the face looks to -z. Solid shape: 'solid-colonly'.",
       shots=(("front", 180, 5), ("back", 0, 5)), middle=bl((0, 1.4, 0)))


# ---------------------------------------------------------------------------------------
# The sign at the way in.
m = start()
g = Build("ferry_sign")
g.box((0, 1.4, 0.0), (0.1, 2.8, 0.1), m["post"], solid=True)
g.box((0, 2.35, -0.06), (1.2, 0.7, 0.03), m["plate"])
g.box((0, 2.35, -0.045), (1.26, 0.76, 0.02), m["mark"])                                              # the plate's pale edge
g.box((-0.25, 2.47, -0.08), (0.05, 0.3, 0.01), m["mark"])                                            # the anchor's shank
g.box((-0.25, 2.58, -0.08), (0.2, 0.04, 0.01), m["mark"])                                            # ... its stock
g.box((-0.25, 2.33, -0.08), (0.26, 0.04, 0.01), m["mark"])                                           # ... its arms
for k in range(4):                                                                                   # a wave under it
    g.box((-0.43 + k * 0.12, 2.18 + (0.02 if k % 2 else -0.02), -0.08), (0.1, 0.03, 0.01), m["mark"])
g.box((0.2, 2.35, -0.08), (0.3, 0.07, 0.01), m["mark"])                                              # the arrow's shaft, pointing to +x
g.beam((0.37, 2.35, -0.08), (0.27, 2.43, -0.08), 0.06, 0.01, m["mark"])
g.beam((0.37, 2.35, -0.08), (0.27, 2.27, -0.08), 0.06, 0.01, m["mark"])
g.done("The sign at the way in to the Wend ferry: a post with a blue plate, an anchor over a wave and an arrow pointing to +x. Zero "
       "on the ground at the post's foot; the face looks to -z. Solid shape: 'solid-colonly'.",
       shots=(("front", 180, 5), ("back", 0, 5)), middle=bl((0, 2.0, 0)))
