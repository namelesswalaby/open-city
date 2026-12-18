"""The Branches: the parking decks under East 1's deck (item 602; walaby, 2026-12-18: "this should be
parking under here for the public reservoir and branches public trail access", "public parking to be
close to ground level and for resident parking to be above it", "build draft 2").

Built in East 1's own frame (the node East1 in mods/base/blocks/branches_e1.tscn: turned 9.76 degrees,
heights as the world's), so it lines up with the deck above and its piers. Surveyed in the game
(DEVLOG, Windows 481): between v 62 and v 118 nothing stands from the ground to the deck's underside
at 33.9 m; the opening is at about u 96, where the lake-side ramp (tools/make_region.py,
BRANCHES_LAKE_RAMP) arrives at 17.5 m.

    P1, public:    slab top 17.5 m, u 2 to 96, v 62 to 118, entered level from the ramp at the east.
    P2, residents: slab top 21.0 m over the same footprint (3.0 m clear under it, more than the 2.49 m
                   a van-accessible space needs), reached by a ramp inside, up from P1 along the north
                   side through an opening in P2 (the turn-off straight off the road, in draft 2, was
                   blocked by the cutting's west wall: DEVLOG, Windows 481).

Three aisles run east-west (along u); six rows of stalls, 2.75 m wide and 5.5 m deep, between them.
Columns stand at every third stall along the rows' backs and the decks' edges. A stair and lift core
stands at the west end (a shell: its doors are drawn; going up inside it is not built yet).

Run with:  python art/build.py branches_parking
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "deck": "#8d8a84",       # cast concrete, weathered
    "column": "#a8a39a",
    "paint": "#e9e6dc",      # stall lines
    "paint_blue": "#2f5d9e", # accessible stalls
    "guard": "#d8b23a",      # column guards and the parapet's top rail, safety yellow
    "rail": "#5c6066",
    "core": "#b3a388",       # the Branches' own warm stone, as East 1's base
    "door": "#3b4148",
}

U0, U1 = 2.0, 92.0       # (u 96 put P2's corner over the ramp's last 15 m: 4 m back, the ramp runs clear past it)
V0, V1 = 62.0, 118.0
P1, P2 = 17.5, 21.0
SLAB = 0.5
STALL_W, STALL_D, AISLE = 2.75, 5.5, 7.0
# Rows of stalls (their v from and to) and the aisles between them: 5.5 + 7 + 5.5 + 5.5 + 7 + 5.5 + 5.5 + 7 + 5.5 = 54 m.
ROWS = []
v = V0 + 1.0
for k in range(3):
    ROWS.append((v, v + STALL_D))
    v += STALL_D + AISLE
    ROWS.append((v, v + STALL_D))
    v += STALL_D
COLUMN_V = [V0 + 0.4, ROWS[1][1], ROWS[3][1], V1 - 0.4]          # the decks' edges and the backs of back-to-back rows
COLUMN_U = [U0 + 2.0 + 3 * STALL_W * k for k in range(12) if U0 + 2.0 + 3 * STALL_W * k < U1 - 1.0]
GROUND = 7.0          # the columns' feet: below the lowest ground in the hollow (about 8 m); the land hides the rest


HOLE = (40.0, 70.0)    # u from and to: the internal ramp, under an opening in P2, along the north side over the first row of stalls
RAMP_V = (V0 + 0.6, ROWS[0][1])


def stalls(b, m, top, accessible_from_west):
    """The stall lines on a deck whose top is `top`: a line at every stall's side, and a back line."""
    y = top + 0.006
    for (v0, v1) in ROWS:
        u = U0 + 4.0
        n = 0
        while u + STALL_W <= U1 - 6.0:
            if (v0, v1) == ROWS[0] and HOLE[0] - 2.0 <= u <= HOLE[1] + 1.0:
                u += STALL_W
                continue
            b.box((u, y, (v0 + v1) / 2), (0.1, 0.012, v1 - v0), m["paint"])
            if accessible_from_west and n < 6 and (v0, v1) == ROWS[2]:
                b.box((u + STALL_W / 2, y, (v0 + v1) / 2), (STALL_W - 0.3, 0.012, v1 - v0 - 0.3), m["paint_blue"])
            u += STALL_W
            n += 1
        b.box((u, y, (v0 + v1) / 2), (0.1, 0.012, v1 - v0), m["paint"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.9) for role, c in COLOURS.items()}
    b = Build("branches_parking")
    b.first = m["deck"]
    outline = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]

    # The two decks.
    b.slab(outline, P1 - SLAB, P1, m["deck"], solid=True)
    # P2 with an opening over the ramp: the main part south of the first row, and the north strip either side of the opening.
    b.slab([(U0, RAMP_V[1]), (U1, RAMP_V[1]), (U1, V1), (U0, V1)], P2 - SLAB, P2, m["deck"], solid=True)
    b.slab([(U0, V0), (HOLE[0], V0), (HOLE[0], RAMP_V[1]), (U0, RAMP_V[1])], P2 - SLAB, P2, m["deck"], solid=True)
    b.slab([(HOLE[1], V0), (U1, V0), (U1, RAMP_V[1]), (HOLE[1], RAMP_V[1])], P2 - SLAB, P2, m["deck"], solid=True)
    # The ramp: from P1 at u 70 up to P2 at u 40, 3.5 m over 30 m (about 12 %), between the north parapet and a kerb.
    b.slab([(HOLE[0], RAMP_V[0]), (HOLE[1], RAMP_V[0]), (HOLE[1], RAMP_V[1]), (HOLE[0], RAMP_V[1])], P1 - 0.3, P2, m["deck"], solid=True,
           top_y=[P2, P1, P1, P2], bottom_y=[P2 - SLAB, P1 - 0.3, P1 - 0.3, P2 - SLAB])
    b.beam((HOLE[0], P2 + 0.15, RAMP_V[1] - 0.1), (HOLE[1], P1 + 0.15, RAMP_V[1] - 0.1), 0.2, 0.3, m["guard"], solid=True)       # the ramp's kerb on the aisle side
    b.beam((HOLE[0] + 2.0, P2 + 0.55, RAMP_V[1] + 0.15), (HOLE[1], P2 + 0.55, RAMP_V[1] + 0.15), 0.15, 1.1, m["rail"], solid=True)  # P2's guard round the opening
    b.beam((HOLE[1], P2 + 0.55, RAMP_V[0]), (HOLE[1], P2 + 0.55, RAMP_V[1] + 0.15), 0.15, 1.1, m["rail"], solid=True)

    # Columns, from below the land to the upper deck's underside, with yellow guards at bumper height on P1.
    for u in COLUMN_U:
        for v in COLUMN_V:
            b.box((u, (GROUND + P2 - SLAB) / 2, v), (0.6, P2 - SLAB - GROUND, 0.6), m["column"], solid=True)
            b.box((u, P1 + 0.6, v), (0.66, 1.2, 0.66), m["guard"])
            b.box((u, P2 + 0.6, v), (0.66, 1.2, 0.66), m["guard"])

    # P2's edges: a low concrete upstand with a rail to 1.07 m (42 in), and a vehicle-stop rail at bumper height.
    # Left open: the short slab in from the ramp at its north-east corner.
    def parapet(a, c, y):
        (ua, va), (uc, vc) = a, c
        b.beam((ua, y + 0.2, va), (uc, y + 0.2, vc), 0.2, 0.4, m["deck"], solid=True)
        b.beam((ua, y + 0.55, va), (uc, y + 0.55, vc), 0.12, 0.1, m["rail"])
        b.beam((ua, y + 1.02, va), (uc, y + 1.02, vc), 0.08, 0.08, m["guard"], solid=True)
    parapet((U0, V0), (U1, V0), P2)
    parapet((U0, V1), (U1, V1), P2)
    parapet((U0, V0), (U0, V1), P2)
    parapet((U1, V0 + 0.2), (U1, V1), P2)
    parapet((U0, V0), (U0, V1), P1)            # P1's west edge stands 8 m over the hollow's floor

    # Paint: the stalls on both decks, about 160 a deck, six of them accessible on each, nearest the stair and lift
    # (the ADA's table asks 6 for 151 to 200 spaces, one of them van-accessible: the van's wider aisle is not drawn yet).
    stalls(b, m, P1, True)
    stalls(b, m, P2, True)

    # The stair and lift core at the west end, from the hollow's floor to the deck above (a shell for now),
    # with a door on each level facing east, along the middle aisle.
    cu, cv = U0 + 4.0, (ROWS[2][0] + ROWS[3][1]) / 2
    b.box((cu - 4.0, (GROUND + 33.9) / 2, cv), (8.0, 33.9 - GROUND, 9.0), m["core"], solid=True)
    for top in (P1, P2):
        b.box((cu + 0.03, top + 1.05, cv), (0.06, 2.1, 1.0), m["door"])
        b.box((cu + 0.05, top + 2.35, cv), (0.05, 0.25, 0.9), m["paint"])     # a blank panel over the door

    notes = ("The Branches' parking decks under East 1's deck, item 602: P1 public at 17.5 m and P2 residents at "
             "21.0 m, u 2 to 96, v 62 to 118 in East 1's frame (a child of East1 in branches_e1.tscn), the residents' "
             "slab off the lake-side ramp, columns, P2's parapets, stall lines, and the stair and lift core (a shell).")
    record = oc.export("branches_parking", [b.seen, b.solid], notes=notes)
    oc.preview("branches_parking", record["size_m"], shots=(("east", 70, 24), ("north", 160, 28)), middle=bl(((U0 + U1) / 2, 19.0, (V0 + V1) / 2)))


if __name__ == "__main__":
    build()
