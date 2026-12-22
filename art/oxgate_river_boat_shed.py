"""A boat shed for any of the river homes: one bay a trailer can be backed through, and a lean-to. Original design.

Run with:  python3 art/build.py oxgate_river_boat_shed
Writes mods/base/models/oxgate_river_boat_shed.glb and its record to art/data/.

Built of what was going: tin off a chicken house, one wall of old boards, a sheet of clear plastic let into the roof to
paint by. The boat inside has been half painted for three summers. The lean-to is the workshop, with a cot in it for the
nights nobody is speaking.

Walk-in: the bay is open at both ends (3.3 m wide and 2.9 m high to the road, 3.0 by 2.7 to the river) with room to walk
down both sides of the boat, and the lean-to by a door from the bay and one of its own. The slab is level with the ground,
so a trailer rolls in. Measured the game's way (x east, y up, z south); the road is to +z. Zero on the ground in the
middle of the bay.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_home import Home, door, win

h = Home("oxgate_river_boat_shed", {
    "siding": "#8b9094", "siding_line": "#6e7377", "boards": "#8a6f55", "boards_line": "#6a543f", "roof": "#7a4d3c", "clear": "#b9cfc9",
    "door": "#3f6b5a", "trim": "#c9c0aa", "plaster": "#a78a66", "hull": "#e6e2d4", "hull_b": "#b5482f", "varnish": "#a5693a", "tyre": "#26262a",
    "canvas": "#7d8a63", "blanket": "#46607c",
})
h.floor_y = 0.03
W, E, N, S = -2.75, 2.55, -4.9, 4.7
EV = 3.25
RX, RY = 0.15, 5.0                                              # the ridge
LW, LN, LS, LT = -5.35, -3.1, 3.2, 2.45                         # the lean-to, on the west
T = 0.14

h.b(W, E, -0.7, 0.03, N, S, "concrete")
h.b(LW, W, -0.7, 0.03, LN, LS, "concrete")
h.sheet("x", S, S + 0.9, [(-2.3, -0.3), (1.5, -0.3), (1.5, 0.012), (-2.3, 0.012)], "footing", solid=True)
h.sheet("x", N - 1.3, N, [(-1.6, -0.3), (1.5, -0.3), (1.5, 0.012), (-1.6, 0.012)], "footing", solid=True)
h.b(-0.6, 0.35, 0.03, 0.036, -1.6, 0.4, "footing", solid=False)      # an oil stain nobody mentions

# ---- the bay's walls: tin on three sides, boards on the east --------------------------------------------------------------------
tin = dict(skin="siding", inside="plaster", thick=T, battens=0.28)
h.wall("x", S - T / 2, 1, W, E, 0.0, EV, [door(-0.4, 3.3, 0.03, 2.95)], **tin)
h.wall("x", N + T / 2, -1, W, E, 0.0, EV, [door(0.1, 3.0, 0.03, 2.75)], **tin)
h.wall("z", E - T / 2, 1, N + T, S - T, 0.0, EV, [win(2.2, 1.1, 1.2, 2.1, lights=2, hung=False), win(-2.7, 0.8, 1.35, 2.2)], skin="boards", inside="plaster", thick=T, laps=0.27, line="boards_line")
h.wall("z", W + T / 2, -1, N + T, S - T, 0.0, EV, [door(1.2, 1.1, 0.03, 2.18)], **tin)
h.b(E, E + 0.03, 0.1, 1.15, -1.4, 0.6, "siding", solid=False)   # tin over the rot
for x, z in ((W, S), (E, S), (E, N), (W, N)):
    h.b(x - 0.07, x + 0.07, 0, EV - 0.15, z - 0.07, z + 0.07, "trim", solid=False)
kw_, ke_ = (RY - EV - 0.02) / (RX - W), (RY - EV - 0.02) / (E - RX)
for z, o in ((S - T / 2, 1), (N + T / 2, -1)):
    h.gable_end("x", z, o, [(W, EV), (E, EV), (RX, RY - 0.13)], "siding", "plaster", thick=T, battens=0.28,
                skip=[(-0.55, 0.85, EV + 0.28, EV + 1.12)] if o > 0 else [])
h.b(-0.45, 0.75, EV + 0.38, EV + 1.02, S, S + 0.04, "hull_b", solid=False)
h.stick((-0.25, EV + 0.7, S + 0.05), (0.55, EV + 0.7, S + 0.05), 0.02, 0.09, "hull")      # an old transom, hung up for its colour

# the roof, a clear sheet let into the east slope
C0, C1 = -1.9, -0.5
yl, yr = EV + 0.02 - 0.35 * kw_, EV + 0.02 - 0.4 * ke_
for a, c in ((N - 0.35, C0), (C1, S + 0.5)):
    h.roof("z", a, c, [(W - 0.35, yl), (RX, RY), (E + 0.4, yr)], "roof", thick=0.1, seams=0.7)
xa, xb = RX + 0.55, E - 0.3
ya = lambda x: RY - ke_ * (x - RX)
h.roof("z", C0, C1, [(W - 0.35, yl), (RX, RY), (xa, ya(xa))], "roof", thick=0.1, seams=0.7, ends=("roof", "roof"))
h.roof("z", C0, C1, [(xb, ya(xb)), (E + 0.4, yr)], "roof", thick=0.1, seams=0.7, ends=("roof", "roof"))
h.roof("z", C0 - 0.05, C1 + 0.05, [(xa - 0.1, ya(xa - 0.1) + 0.03), (xb + 0.1, ya(xb + 0.1) + 0.03)], "clear", thick=0.03, under="clear", edge="clear")
for z in (-3.4, 0.0, 2.4):                                      # ties, with a canoe slung from two of them
    h.b(W + T, E - T, EV - 0.02, EV + 0.14, z - 0.05, z + 0.05, "timber")
    h.stick((RX, EV, z), (RX, RY - 0.15, z), 0.08, 0.08, "timber")
prof = [(-0.75, 0.05), (0.0, 0.3), (0.9, 0.36), (1.8, 0.31), (2.75, 0.05)]
for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
    h.seen.loft((-z1, 2.68, 3.02, r1), (-z0, 2.68, 3.02, r0), h.mat("door"), cx=1.75)

# the road doors: one slid aside, the other off its rail and leaning on the wall
h.b(W - 0.2, E + 0.45, 3.05, 3.15, S + 0.02, S + 0.1, "steel", solid=False)
h.b(1.32, 2.92, 0.08, 3.05, S + 0.05, S + 0.11, "door")
for y in (0.6, 1.55, 2.5):
    h.b(1.35, 2.89, y - 0.07, y + 0.07, S + 0.11, S + 0.14, "trim", solid=False)
h.stick((1.4, 0.6, S + 0.125), (2.84, 1.55, S + 0.125), 0.02, 0.12, "trim")
h.stick((E + 0.42, 0.0, 3.4), (E + 0.08, 2.85, 3.4), 1.7, 0.06, "door", solid=True)

# ---- the lean-to -------------------------------------------------------------------------------------------------------------------------
h.wall("x", LS - 0.06, 1, LW, W, 0.0, LT, [door(-4.0, 1.1, 0.03, 2.2, leaf=-1, pane=False)], "boards", "plaster", thick=0.12, laps=0.27, line="boards_line")
h.wall("x", LN + 0.06, -1, LW, W, 0.0, LT, [win(-4.2, 0.9, 1.1, 1.95, lights=2, hung=False)], "boards", "plaster", thick=0.12, laps=0.27, line="boards_line")
h.wall("z", LW + 0.06, -1, LN + 0.12, LS - 0.12, 0.0, LT, [win(1.5, 0.7, 1.1, 1.95), win(-1.1, 1.3, 1.1, 1.95, lights=3, hung=False)], "boards", "plaster", thick=0.12, laps=0.27, line="boards_line")
for z in (LS - 0.06, LN + 0.06):
    o = 1 if z > 0 else -1
    h.gable_end("x", z, o, [(LW, LT), (W, LT), (W, LT + 0.52), (LW, LT + 0.0001)], "boards", "plaster", thick=0.12)
h.sheet("x", LN - 0.3, LS + 0.35, [(LW - 0.35, LT - 0.07), (W, LT + 0.52), (W, LT + 0.62), (LW - 0.35, LT + 0.03)], "roof", solid=True, edges={0: "timber", 3: "trim"}, ends=("trim", "trim"))

# ---- the boat on its trailer ------------------------------------------------------------------------------------------------------------------
B0, B1 = -2.9, 2.35                                             # stern (to the river), bow (to the road)
sections = [(B0, 0.62, 1.32, 0.86), (-1.2, 0.58, 1.36, 0.95), (0.6, 0.6, 1.45, 0.86), (1.7, 0.72, 1.55, 0.5), (B1, 1.0, 1.64, 0.06)]
for i, ((z0, a0, t0, w0), (z1, a1, t1, w1)) in enumerate(zip(sections, sections[1:])):
    m_ = "hull_b" if i < 2 else "hull"                          # painted as far as this
    h.seen.loft((-z1, a1, t1, w1), (-z0, a0, t0, w0), h.mat(m_), faces={"top": h.mat("varnish")}, cx=-0.05)
    h.solid.loft((-z1, a1, t1, w1), (-z0, a0, t0, w0), h.first, cx=-0.05)
h.b(-0.72, 0.62, 1.34, 1.38, -2.6, -0.2, "dark", solid=False)
for z in (-2.2, -1.1):
    h.b(-0.72, 0.62, 1.36, 1.46, z - 0.16, z + 0.16, "varnish", solid=False)
h.stick((-0.72, 1.45, -0.05), (-0.62, 1.95, 0.25), 0.05, 0.05, "steel")
h.stick((0.62, 1.45, -0.05), (0.52, 1.95, 0.25), 0.05, 0.05, "steel")
h.stick((-0.64, 1.93, 0.24), (0.54, 1.93, 0.24), 0.05, 0.05, "steel")
h.stick((-0.6, 1.7, 0.12), (0.5, 1.7, 0.12), 0.02, 0.4, "glass")
h.b(-0.22, 0.14, 1.05, 1.75, -3.3, -2.93, "dark")              # the engine
h.b(-0.15, 0.07, 0.35, 1.05, -3.2, -3.02, "steel", solid=False)
for x in (-0.6, 0.5):
    h.b(x - 0.05, x + 0.05, 0.45, 0.57, -2.8, 1.2, "steel", solid=False)
    h.stick((x, 0.5, 1.2), (-0.05, 0.5, 3.1), 0.1, 0.1, "steel")
h.b(-0.98, 0.88, 0.4, 0.48, -1.45, -1.35, "steel", solid=False)
for x in (-0.98, 0.88):
    h.seen.disc((x, 1.4, 0.33), 0.3, 0.2, h.mat("tyre"), axis="x", sides=10, cap=h.mat("steel"))
h.stick((-0.05, 0.03, 3.0), (-0.05, 0.55, 3.0), 0.07, 0.07, "steel")
h.hit((-0.05, 0.3, 0.1), (1.9, 0.55, 6.0))

# ---- things ---------------------------------------------------------------------------------------------------------------------------------------
h.shelves(E - T - 0.17, 0.0, "W", 1.5, 2.0, "timber")
for i, (x, z, c) in enumerate(((1.9, 4.2, "hull_b"), (1.95, 3.9, "hull"), (1.3, 1.95, "hull_b"))):
    h.round(x, z, [(0.03, 0.09), (0.26, 0.09)], 8, ["steel"], solid=None)
    h.round(x, z, [(0.255, 0.08), (0.265, 0.08)], 8, c)
h.b(-2.55, -2.1, 0.03, 0.5, -4.5, -3.7, "door")                 # life jackets in a crate
h.b(-2.5, -2.15, 0.45, 0.62, -4.45, -3.75, "varnish", solid=False)
for i in range(3):
    h.stick((-2.55, 0.05, -2.9 + i * 0.12), (-2.5, 2.5 - i * 0.2, -3.2 + i * 0.1), 0.05, 0.05, "timber")   # oars
h.b(LW + 0.12, LW + 0.75, 0.85, 0.93, -2.3, 0.3, "timber")      # the bench under the long window
for z in (-2.2, 0.2):
    h.b(LW + 0.15, LW + 0.7, 0.03, 0.85, z - 0.04, z + 0.04, "timber")
h.b(LW + 0.2, LW + 0.5, 0.93, 1.15, -0.4, 0.0, "steel", solid=False)     # a vice
h.b(LW + 0.25, LW + 0.65, 0.93, 1.13, -1.7, -1.15, "hull_b", solid=False)
h.b(LW + 0.15, LW + 0.7, 0.03, 0.4, -1.6, -0.6, "wood")
h.stick((-3.55, 0.03, -2.65), (-3.55, 0.95, -2.65), 0.5, 0.06, "timber", solid=True)      # an engine on its stand
h.b(-3.75, -3.35, 0.75, 1.3, -2.85, -2.45, "dark")
h.b(-3.62, -3.48, 0.15, 0.75, -2.55, -2.4, "steel", solid=False)
h.b(LW + 0.14, LW + 0.94, 0.3, 0.42, 0.75, 2.65, "canvas")      # the cot
for z in (0.8, 2.6):
    h.b(LW + 0.16, LW + 0.92, 0.03, 0.3, z - 0.03, z + 0.03, "timber", solid=False)
h.b(LW + 0.12, LW + 0.96, 0.41, 0.5, 0.75, 1.95, "blanket", solid=False)
h.b(LW + 0.25, LW + 0.8, 0.42, 0.55, 2.2, 2.6, "white", solid=False)
h.fridge(-3.15, 2.2, "W", "door", y=0.03)
h.lamp(-4.1, 0.0, LT + 0.2)
h.b(-0.15, 0.45, EV - 0.12, EV - 0.02, -0.7, 0.7, "steel", solid=False)
h.round(3.3, -3.2, [(0.0, 0.3), (0.85, 0.3), (0.88, 0.27)], 10, "rust", solid=0.29)
h.b(2.75, 3.55, 0.0, 0.5, -2.4, -1.3, "timber")                 # crab pots
h.b(2.85, 3.45, 0.5, 0.95, -2.25, -1.55, "timber")

h.done(
    "Oxgate river boat shed: 5.3 x 9.6 m bay open at both ends (3.3 x 2.9 m to the road, 3.0 x 2.7 m to the river) with a boat on its trailer in it, "
    "a 2.6 x 6.3 m workshop lean-to on the west with its own door, tin on three sides and boards on the others, a clear sheet in the roof. Slab level "
    "with the ground. Zero on the ground in the middle of the bay; the road to +z.",
    start=(-1.3, 7.0), cuts=(2.3, 4.2),
    rooms={"bay, east side": (1.55, 0.03, -2.0), "bay, west side": (-1.8, 0.03, -1.0), "workshop": (-3.8, 0.03, -0.8), "cot": (-3.8, 0.03, 1.6), "river end": (0.1, 0, -6.0)},
)
