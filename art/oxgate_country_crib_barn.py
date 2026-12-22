"""A crib barn for the biggest lots, about 1885: two corn cribs, a way through between them, a loft over all. Original design.

Run with:  python3 art/build.py oxgate_country_crib_barn
Writes mods/base/models/oxgate_country_crib_barn.glb and its record to art/data/.

The east crib was built second and bigger, so the way through is not in the middle. The lean-to on the east is for
whatever will not fit. You can drive in at one end and out at the other (2.9 m wide, 2.9 m high); the cribs and the loft
are shut, so they are plain shapes with painted walls. Measured the game's way (x east, y up, z south); the road is to
+z. Zero on the ground in the middle of the barn without its lean-to.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painted import Painted, door

h = Painted("oxgate_country_crib_barn", {
    "slats": "#9b8f7e", "boards": "#8d8171", "roof": "#8c7466", "trim": "#7d6f5e", "door": "#6b5a49", "rust": "#7a4630", "tin": "#a09c92", "hay": "#b99f58", "wood": "#6a5a48",
}, {"slats": "slats", "boards": ("battens", 0.27), "roof": ("tin", 0.2)}, seed=1885, size=512)
W, E, N, S = -4.4, 4.9, -4.4, 4.4
A0, A1 = -1.6, 1.3                                              # the way through
Y1, RX, RY = 3.05, -0.1, 6.5                                    # the cribs' top; the ridge
SX = 7.7                                                        # the lean-to's posts

h.block(W, A0, N, S, -0.3, Y1, "slats", front=[door(-3.3, 0.9, 0.35, 2.3, panel="door", casing="trim")], left=[door(-1.6, 0.8, 0.35, 2.1, panel="door", casing="trim")], shade=0.9)
h.block(A1, E, N, S, -0.3, Y1, "slats", front=[door(2.9, 1.2, 0.35, 2.4, panel="door", casing="trim")], back=[door(4.0, 0.9, 0.35, 2.3, panel="door", casing="trim")],
        right=[door(1.4, 0.8, 0.35, 2.1, panel="door", casing="trim")], shade=0.9)
h.b(A0, A1, Y1 - 0.12, Y1, N, S, "wood")                        # the loft's floor, over the way through

kw, ke = (RY - Y1) / (RX - W), (RY - Y1) / (E - RX)
h.roof("z", N - 0.4, S + 0.55, [(W - 0.45, Y1 - 0.45 * kw + 0.12), (RX, RY + 0.12), (E + 0.4, Y1 - 0.4 * ke + 0.12)], thick=0.12, under="wood", edge="wood", scale=0.5,
       marks=[(0, 1.2, 4.0, 0, 0.6, "rust"), (0, 6.4, 7.2, 1.4, 3.6, "tin"), (1, 0, 9.8, 0, 0.35, "rust"), (1, 3.2, 4.0, 1.0, 3.3, "tin")])
gable = [(W, Y1), (E, Y1), (RX, RY)]
h.gable_end("x", S - 0.05, 1, gable, "boards", thick=0.1, marks=[(-0.95, 0.65, Y1 + 0.6, Y1 + 2.3, "trim"), (-0.85, -0.17, Y1 + 0.7, Y1 + 2.2, "door"), (-0.13, 0.55, Y1 + 0.7, Y1 + 2.2, "dark"),
                                                                (-0.13, 0.55, Y1 + 0.7, Y1 + 1.35, "hay")])
h.gable_end("x", N + 0.05, -1, gable, "boards", thick=0.1, marks=[(0.6, 1.3, Y1 + 0.6, Y1 + 1.3, "dark")])
h.sheet("x", S + 0.5, S + 1.35, [(RX - 0.75, RY - 0.42), (RX, RY + 0.13), (RX + 0.75, RY - 0.42), (RX, RY + 0.02)], "roof")       # the hay hood, and its beam
h.stick((RX, RY - 0.2, S), (RX, RY - 0.2, S + 1.25), 0.12, 0.14, "wood")

# ---- the lean-to ------------------------------------------------------------------------------------------------------------------------
h.roof("z", N + 0.6, S - 0.7, [(E, Y1 - 0.15), (SX + 0.3, 2.15)], thick=0.1, under="wood", edge="wood", scale=0.5, marks=[(0, 0, 9, 0, 0.3, "rust")])
for z in (N + 0.8, -0.4, S - 0.9):
    h.post(SX, z, -0.3, 2.2, 0.16, "wood")
h.block(E + 0.02, SX - 0.1, N + 0.7, N + 2.3, -0.3, 1.25, "slats", front=(), back=(), left=(), right=None, shade=0)       # a bin across the back of it
h.quad([(E, 1.25, N + 0.7), (SX - 0.1, 1.25, N + 0.7), (SX - 0.1, 1.25, N + 2.3), (E, 1.25, N + 2.3)], "hay", (0, 1, 0))

h.done(
    "Oxgate country crib barn: two corn cribs of about 1885 with a way through between them (2.9 x 2.9 m, open at both ends), a shut loft over all with a hay hood, and "
    "an open lean-to 2.8 m deep on the east. 9.3 x 8.8 m without the lean-to, 6.6 m high. The cribs and loft are plain shapes with painted walls. Road to +z; zero on "
    "the ground in the middle of the barn.",
    start=(-0.1, 7.0), rooms={"way through": (-0.1, 0, 0.0), "out behind": (-0.1, 0, -5.4), "lean-to": (6.3, 0, 1.0)},
)
