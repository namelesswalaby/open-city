"""The big farmhouse on Hollow Road: brick, about 1874, with a frame kitchen behind it. Original design.

Run with:  python3 art/build.py oxgate_country_brick_farmhouse
Writes mods/base/models/oxgate_country_brick_farmhouse.glb and its record to art/data/.

The bricks were burned from the clay across the lane, which is why Clay Pit Lane has a pit. A tall end stands with its
gable to the road; a lower wing runs west from it with a porch in the corner, and that is the door everybody uses. The
wing's west wall bowed out, so it is held by an iron rod with a star at each floor. The kitchen behind is frame, and
older than the house: the family lived in it while the bricks dried.

Walk-in: hall, front parlour, dining room, sitting room, kitchen and bathroom, with doors on the porch, on the east side
and out of the kitchen. The stair is shut in and the upstairs is closed. Measured the game's way (x east, y up, z south);
the road is to +z. Zero on the ground near the corner of the two parts.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_country_brick_farmhouse", {
    "brick": "#a5593f", "brick_line": "#8d4a35", "brick_dark": "#7c3f2f", "roof": "#4a4f55", "slate_band": "#6d6257", "trim": "#e9e2cd",
    "door": "#2f4a37", "hood": "#cfc5ac", "siding": "#d8d0b8", "siding_line": "#b3ab93", "plaster": "#d8cfb4", "plaster_b": "#c3cbb6",
    "paper": "#b9a27f", "sofa": "#54603f", "blanket": "#8c3f36", "rug": "#6b3a34", "iron": "#2b2a2a", "vine": "#5b7443", "cabinet": "#d7cfae",
}, lean=True, same={"hood": "trim", "paper": "plaster", "slate_band": "roof", "iron": "glass", "stone_b": "stone"})
FY = h.floor_y = 0.75
CL = FY + 2.9
UP = CL + 0.28
T = 0.26
MW, ME, MN, MS = 0.4, 5.7, -4.2, 4.5                            # the tall end
WW, WN, WS = -5.7, -3.3, 1.6                                    # the wing
EV, WV = UP + 2.65, UP + 2.15
KW, KE, KN = -5.1, -0.9, -7.7                                   # the frame kitchen
KV = FY + 2.45

# ---- the cellar's stones, the floors ------------------------------------------------------------------------------------------
h.b(MW, ME, -0.9, FY, MN, MS, "stone")
h.b(WW, MW, -0.9, FY, WN, WS, "stone")
h.b(KW, KE, -0.9, FY, KN, WN, "stone_b")
h.b(MW - 0.03, ME + 0.05, FY - 0.14, FY, MN - 0.05, MS + 0.05, "hood", solid=False)
h.b(WW - 0.05, MW, FY - 0.14, FY, WN - 0.05, WS + 0.05, "hood", solid=False)
h.floor(MW, ME - T, 0.3, MS - T, FY, "floor", boards="z")
h.floor(MW, ME - T, MN + T, 0.3, FY, "floor", boards="x")
h.floor(WW + T, MW, WN + T, WS - T, FY, "floor", boards="x")
h.floor(KW + 0.18, KE - 0.18, KN + 0.18, WN, FY, "lino")

# ---- walls -----------------------------------------------------------------------------------------------------------------------------
G = (FY + 0.65, FY + 2.4)
U = (UP + 0.6, UP + 2.1)
br = dict(skin="brick", thick=T, laps=0.42, line="brick_line", casing="hood")
hoods = []


def tall(along, face, out, mid, w, y, hole=True, **k):
    """A tall window with a stone hood that rises to a point off a flat."""
    hoods.append((along, face, out, mid, w, y[1]))
    return win(mid, w, y[0], y[1], hole=hole, **k)


h.wall("x", MS - T / 2, 1, MW, ME, FY, EV, [tall("x", MS, 1, 1.75, 0.95, G), tall("x", MS, 1, 3.95, 1.5, G, lights=2),
       tall("x", MS, 1, 1.75, 0.9, U, False), tall("x", MS, 1, 4.1, 0.9, U, False)], inside="paper", **br)
h.wall("x", MN + T / 2, -1, MW, ME, FY, EV, [tall("x", MN, -1, 3.6, 0.95, G), tall("x", MN, -1, 2.1, 0.85, U, False), tall("x", MN, -1, 4.4, 0.85, U, False)], **br)
h.wall("z", ME - T / 2, 1, MN + T, MS - T, FY, EV, [tall("z", ME, 1, 2.75, 0.95, G), tall("z", ME, 1, -0.95, 0.95, G), door(-2.75, 1.1, leaf=1),
       tall("z", ME, 1, 2.75, 0.9, U, False), tall("z", ME, 1, 0.55, 0.7, U, False), tall("z", ME, 1, -2.75, 0.9, U, False)], **br)
h.wall("z", MW + T / 2, -1, WS, MS - T, FY, EV, [tall("z", MW, -1, 3.05, 0.8, U, False)], inside="paper", **br)
h.wall("z", MW + T / 2, -1, MN + T, WN, FY, EV, [], **br)
h.wall("z", MW + T / 2, -1, WN, WS, WV - 0.3, EV, [], **br)
h.wall("z", MW + T / 2, -1, WN, WS, FY, WV - 0.3, [door(0.88, 1.05), door(-0.55, 1.05)], "plaster_b", thick=T, casing="door_in")
h.wall("x", WS - T / 2, 1, WW, MW, FY, WV, [door(-0.6, 1.15, FY, FY + 2.35, leaf=-1), tall("x", WS, 1, -2.55, 0.9, G), tall("x", WS, 1, -4.3, 0.9, G),
       tall("x", WS, 1, -4.3, 0.8, (UP + 0.45, UP + 1.7), False), tall("x", WS, 1, -1.5, 0.8, (UP + 0.45, UP + 1.7), False)], **br)
h.wall("x", WN + T / 2, -1, WW, MW, FY, WV, [door(-2.4, 1.1), tall("x", WN, -1, -3.2, 0.8, (UP + 0.45, UP + 1.7), False)], **br)
h.wall("z", WW + T / 2, -1, WN + T, WS - T, FY, WV, [tall("z", WW, -1, -1.9, 0.9, G), tall("z", WW, -1, 0.4, 0.8, (UP + 0.45, UP + 1.7), False)], **br)
for along, face, out, mid, w, y in hoods:
    o = [(mid - w / 2 - 0.16, y + 0.02), (mid + w / 2 + 0.16, y + 0.02), (mid + w / 2 + 0.16, y + 0.2), (mid + 0.12, y + 0.38), (mid - 0.12, y + 0.38), (mid - w / 2 - 0.16, y + 0.2)]
    h.sheet(along, min(face, face + out * 0.09), max(face, face + out * 0.09), o, "hood")
# the iron rod's stars on the wall that bowed
for y in (CL + 0.1, WV - 0.35):
    for a, c in (((0, 0.24), (0, -0.24)), ((0.22, 0.09), (-0.22, -0.09)), ((-0.22, 0.09), (0.22, -0.09)), ((0.14, -0.2), (-0.14, 0.2)), ((-0.14, -0.2), (0.14, 0.2))):
        h.stick((WW - 0.03, y + a[1], -0.75 + a[0]), (WW - 0.03, y + c[1], -0.75 + c[0]), 0.05, 0.05, "iron")

# ---- roofs, with brackets under the eaves ---------------------------------------------------------------------------------------------------
PX, PY = 3.2, EV + 2.5
kw_, ke_ = (PY - EV) / (PX - MW), (PY - EV) / (ME - PX)
h.roof("z", MN - 0.5, MS + 0.6, [(MW - 0.5, EV - 0.5 * kw_ + 0.12), (PX, PY + 0.12), (ME + 0.5, EV - 0.5 * ke_ + 0.12)], "roof", thick=0.2)
for z, o in ((MS - T / 2, 1), (MN + T / 2, -1)):
    h.gable_end("x", z, o, [(MW, EV), (ME, EV), (PX, PY - 0.09)], "brick", thick=T, laps=0.42, line="brick_line", skip=[(PX - 0.65, PX + 0.65, EV + 0.45, EV + 1.75)] if o > 0 else [])
h.seen.disc((PX - 0.1, -(MS + 0.02), EV + 1.1), 0.46, 0.1, h.mat("hood"), sides=12)
h.seen.disc((PX - 0.1, -(MS + 0.05), EV + 1.1), 0.34, 0.1, h.mat("glass"), sides=12)
h.b(PX - 0.12, PX - 0.08, EV + 0.76, EV + 1.44, MS + 0.09, MS + 0.12, "sash", solid=False)
h.b(PX - 0.44, PX + 0.24, EV + 1.08, EV + 1.12, MS + 0.09, MS + 0.12, "sash", solid=False)
WZ, WY = -0.5, WV + 1.75
tn, ts = (WY - WV) / (WZ - WN), (WY - WV) / (WS - WZ)
h.roof("x", WW - 0.5, MW, [(WN - 0.45, WV - 0.45 * tn + 0.12), (WZ, WY + 0.12), (WS + 0.45, WV - 0.45 * ts + 0.12)], "roof", thick=0.2)
h.gable_end("z", WW + T / 2, -1, [(WN, WV), (WS, WV), (WZ, WY - 0.09)], "brick", thick=T, laps=0.42, line="brick_line")
for z in [MN + 0.3 + k * 1.34 for k in range(7)]:               # brackets, two by two
    for x, o in ((MW, -1), (ME, 1)):
        if x == MW and WN - 0.5 < z < WS + 0.6:
            continue
        h.sheet("x", z - 0.06, z + 0.06, [(x, EV - 0.52), (x, EV - 0.02), (x + o * 0.38, EV - 0.3)], "trim")
for x in [WW + 0.35 + k * 1.02 for k in range(6)]:
    for z, o in ((WS, 1), (WN, -1)):
        h.sheet("z", x - 0.06, x + 0.06, [(z, WV - 0.45), (z, WV - 0.02), (z + o * 0.34, WV - 0.26)], "trim")
h.chimney(PX + 0.5, -1.9, 0.6, 0.95, EV + 1.0, PY + 1.15, "brick", pots=2)
h.chimney(-4.9, WZ + 0.35, 0.95, 0.55, WV + 0.6, WY + 1.2, "brick", pots=1)

# ---- rooms ---------------------------------------------------------------------------------------------------------------------------------------
h.b(MW + T, ME - T, CL, CL + 0.2, MN + T, MS - T, "plaster")
h.b(WW + T, MW, CL, CL + 0.2, WN + T, WS - T, "plaster_b")
h.inner("x", 0.3, MW + T, ME - T, [(4.6, 1.1, 2.3)], top=CL, role="paper", other="plaster")
h.inner("z", -1.55, WN + T, WS - T, [(0.75, 1.1, 2.3)], top=CL, role="plaster_b")
h.b(-1.49, MW, FY, CL, WN + T, -1.25, "plaster_b")              # the stair, shut in at the back of the hall
h.b(-1.25, -0.4, FY, FY + 2.1, -1.25, -1.21, "door_in", solid=False)
h.b(-0.52, -0.47, FY + 1.0, FY + 1.05, -1.21, -1.16, "steel", solid=False)

# ---- the porch in the corner --------------------------------------------------------------------------------------------------------------------------
QW, QS = -5.2, 3.85
h.b(QW, MW, FY - 0.14, FY, WS, QS, "deck")
for x in (QW + 0.2, -3.4, -1.75, 0.1):
    h.b(x - 0.2, x + 0.2, -0.6, FY - 0.14, QS - 0.45, QS - 0.05, "brick_dark")
h.b(QW + 0.1, MW, -0.3, FY - 0.14, QS - 0.3, QS - 0.25, "dark")
h.b(QW + 0.1, QW + 0.15, -0.3, FY - 0.14, WS, QS - 0.3, "dark")
for x in (QW + 0.12, -3.4, -1.75, 0.22):
    h.b(x - 0.09, x + 0.09, FY, FY + 0.95, QS - 0.27, QS - 0.09, "trim")
    h.round(x, QS - 0.18, [(FY + 0.95, 0.055), (FY + 1.15, 0.08), (FY + 2.25, 0.055), (FY + 2.35, 0.1), (FY + 2.55, 0.1)], 8, "trim", solid=0.07)
    for d in ((-1, 1) if -5 < x < 0 else (1,) if x < -5 else (-1,)):
        h.sheet("x", QS - 0.21, QS - 0.15, [(x, FY + 2.55), (x + d * 0.5, FY + 2.55), (x + d * 0.42, FY + 2.42), (x + d * 0.12, FY + 2.3), (x, FY + 2.05)], "trim")
h.b(QW, MW, FY + 2.55, FY + 2.75, QS - 0.28, QS - 0.08, "trim", solid=False)
h.b(QW, QW + 0.18, FY + 2.55, FY + 2.75, WS, QS - 0.28, "trim", solid=False)
h.sheet("z", QW - 0.25, MW, [(WS, FY + 2.75), (QS + 0.2, FY + 2.72), (QS + 0.2, FY + 2.82), (WS, FY + 3.2)], "roof", solid=True, edges={0: "soffit", 1: "trim"}, ends=("trim", "trim"))
h.rail((QW + 0.2, QS - 0.18), (-3.5, QS - 0.18), FY, posts=False)
h.rail((-3.3, QS - 0.18), (-1.85, QS - 0.18), FY, posts=False)
h.rail((QW + 0.12, WS), (QW + 0.12, QS - 0.27), FY, posts=False)
h.steps("z", QS + 1.35, QS, 0, FY, -0.77, 1.55, "stone")
h.b(-4.6, -3.0, FY + 0.42, FY + 0.48, WS + 0.35, WS + 0.8, "door")       # the swing nobody oiled, on its chains
h.b(-4.6, -3.0, FY + 0.48, FY + 0.95, WS + 0.33, WS + 0.37, "door", solid=False)
h.hit((-3.8, FY + 0.45, WS + 0.57), (1.6, 0.9, 0.45))
for x in (-4.55, -3.05):
    h.stick((x, FY + 0.45, WS + 0.6), (x, FY + 2.8, WS + 0.6), 0.02, 0.02, "iron")
for a, y0, y1, w in ((WW + 0.15, 0.0, 2.6, 0.8), (WW + 0.35, 1.8, 4.6, 1.1), (WW + 0.05, 3.9, 5.5, 0.7)):      # what grows up the corner
    h.b(a - 0.1, a + w, y0, y1, WS + 0.005, WS + 0.1, "vine", solid=False)
h.b(WW - 0.1, WW - 0.005, 0.0, 3.9, 0.75, WS + 0.1, "vine", solid=False)

# ---- the side door on the east -----------------------------------------------------------------------------------------------------------------------------
h.b(ME, ME + 1.3, -0.5, FY, -3.55, -1.95, "stone")
h.steps("z", -0.7, -1.95, 0, FY, ME + 0.7, 1.15, "stone")
h.sheet("x", -3.6, -1.9, [(ME, FY + 2.5), (ME + 1.35, FY + 2.42), (ME + 1.35, FY + 2.5), (ME, FY + 2.95)], "roof", edges={0: "soffit", 1: "trim"}, ends=("trim", "trim"))
for z in (-3.5, -2.0):
    h.stick((ME + 0.02, FY + 1.75, z), (ME + 1.15, FY + 2.42, z), 0.08, 0.09, "trim")
h.rail((ME + 1.24, -3.5), (ME + 1.24, -2.0), FY, "iron", gap=0.3)
h.rail((ME + 0.05, -3.5), (ME + 1.24, -3.5), FY, "iron", gap=0.3)

# ---- the frame kitchen ------------------------------------------------------------------------------------------------------------------------------------------
kt = dict(thick=0.18, laps=0.2)
h.wall("x", KN + 0.09, -1, KW, KE, FY, KV, [win(-4.05, 0.6, FY + 1.3, FY + 2.05, hung=False), win(-2.2, 0.9, FY + 0.9, FY + 2.1)], **kt)
h.wall("z", KE - 0.09, 1, KN + 0.18, WN, FY, KV, [door(-4.45, 1.05, FY, FY + 2.15, leaf=-1), win(-6.0, 0.9, FY + 0.95, FY + 2.1)], **kt)
h.wall("z", KW + 0.09, -1, KN + 0.18, WN, FY, KV, [win(-4.8, 1.3, FY + 1.05, FY + 2.1, lights=2), win(-6.85, 0.5, FY + 1.3, FY + 2.05, hung=False)], **kt)
KX, KY = -3.15, KV + 1.45
kl, kr = (KY - KV) / (KX - KW), (KY - KV) / (KE - KX)
h.roof("z", KN - 0.3, WN, [(KW - 0.32, KV - 0.32 * kl + 0.08), (KX, KY + 0.08), (KE + 0.32, KV - 0.32 * kr + 0.08)], "slate_band", thick=0.14)
h.gable_end("x", KN + 0.09, -1, [(KW, KV), (KE, KV), (KX, KY - 0.07)], thick=0.18, laps=0.2)
h.b(KW + 0.18, KE - 0.18, KV, KV + 0.12, KN + 0.18, WN, "plaster_b")
h.inner("x", -5.95, KW + 0.18, KE - 0.18, [(-3.0, 1.0)], top=KV, role="plaster_b")
h.chimney(-4.55, -5.6, 0.55, 0.55, KV, KY + 0.75, "brick_dark", pots=0)
for x, z in ((KW, KN), (KE, KN)):
    h.b(x - 0.07, x + 0.07, FY - 0.02, KV - 0.1, z - 0.07, z + 0.07, "trim", solid=False)
h.b(KE, KE + 1.1, -0.4, FY * 0.5, -5.05, -3.85, "stone_b")
h.steps("x", KE + 1.65, KE + 1.1, 0, FY * 0.5, -4.45, 1.2, "stone_b")
h.steps("x", KE + 0.6, KE, FY * 0.5, FY, -4.45, 1.2, "stone_b")
# the cellar's hatch
h.sheet("x", -2.9, -1.3, [(WW - 1.5, -0.3), (WW, -0.3), (WW, 0.72), (WW - 1.5, 0.2)], "stone_b", solid=True)
for z in (-2.48, -1.72):
    h.stick((WW - 1.42, 0.25, z), (WW - 0.08, 0.72, z), 0.7, 0.05, "door")
    h.b(WW - 0.75, WW - 0.55, 0.52, 0.56, z - 0.02, z + 0.02, "iron", solid=False)

# ---- what is in the rooms -------------------------------------------------------------------------------------------------------------------------------------------
h.sofa(1.25, 2.5, "E", 1.9)
h.b(1.9, 3.8, FY + 0.021, FY + 0.03, 1.4, 3.5, "rug", solid=False)
h.sofa(4.5, 3.75, "N", 0.95, role="rug")
h.b(4.75, 5.35, FY, FY + 1.25, 1.0, 2.0, "wood")                # a parlour organ, unplayed
h.b(4.55, 4.75, FY + 0.68, FY + 0.76, 1.05, 1.95, "white", solid=False)
h.table(3.0, -1.5, 1.9, 1.0, "NSEW")
h.b(0.75, 1.2, FY, FY + 2.05, -3.75, -2.35, "wood")             # a cupboard with the good plates
for i in range(3):
    h.b(1.2, 1.22, FY + 0.95 + i * 0.35, FY + 1.2 + i * 0.35, -3.6, -2.5, "white", solid=False)
h.b(WW + T, WW + T + 0.4, FY, CL, -0.65, 0.95, "brick")   # the sitting room's fire
h.b(WW + T + 0.38, WW + T + 0.42, FY + 0.06, FY + 0.78, -0.25, 0.55, "dark", solid=False)
h.b(WW + T, WW + T + 0.55, FY + 1.15, FY + 1.24, -0.75, 1.05, "wood", solid=False)
h.sofa(-3.6, 0.9, "N", 1.8, role="blanket")
h.shelves(-1.8, -1.2, "W", 1.2, 2.1)
h.b(-5.35, -4.6, FY, FY + 0.76, -2.95, -2.5, "wood")
h.chair(-4.2, -2.4, "W")
h.b(-4.6, -2.6, FY + 0.021, FY + 0.03, -1.7, 0.4, "rug", solid=False)
h.counter(-4.6, -4.75, "E", 2.2, sink=-0.1, stove=0.68)
h.fridge(-1.45, -5.5, "W", "white")
h.table(-2.6, -5.1, 0.95, 0.75, "N")
h.bath(-4.1, KN + 0.58, "S", 1.6)
h.toilet(-4.6, -6.35, "E")
h.basin(-1.45, KN + 0.45, "S")
h.b(-1.75, -1.1, FY, FY + 0.88, -6.75, -6.1, "white")
for x, z in ((3.0, 2.4), (3.0, -1.6), (-3.6, -0.7), (-0.6, 0.3)):
    h.lamp(x, z, CL)
h.lamp(-3.0, -4.8, KV)
h.lamp(-3.0, -6.9, KV)

h.done(
    "Oxgate country brick farmhouse: about 1874, for the big lots of Hollow Road, Stump Lane and Clay Pit Lane. A two-storey end 5.3 x 8.7 m, gable to the road, "
    "stone hoods and bracketed eaves; a lower two-storey wing 6.1 x 4.9 m with a porch in the corner; a one-storey frame kitchen 4.2 x 4.4 m behind; a side door "
    "on the east, a cellar hatch on the west. Floor top 0.75. Walk-in: hall, parlour, dining room, sitting room, kitchen, bathroom; stair shut in, upstairs "
    "closed. Road to +z; zero on the ground near the corner of the two parts.",
    start=(-0.7, 6.6), cuts=(FY + 2.0,),
    rooms={"hall": (-0.6, FY, 0.4), "parlour": (3.0, FY, 1.2), "dining room": (4.7, FY, -2.9), "sitting room": (-2.8, FY, -0.6), "kitchen": (-3.6, FY, -4.0),
           "bathroom": (-2.8, FY, -6.6), "kitchen yard": (1.4, 0, -5.6), "east side": (6.4, 0, 0.6)},
)
