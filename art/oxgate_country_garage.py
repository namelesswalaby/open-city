"""A two-bay garage and workshop for any of the big lots, 1956, of concrete blocks somebody laid himself. Original design.

Run with:  python3 art/build.py oxgate_country_garage
Writes mods/base/models/oxgate_country_garage.glb and its record to art/data/.

The west bay is for the car that runs. Its door is up and stays up (2.8 m wide, 2.35 m high); the east bay's is shut,
because the car that does not run is behind it, or was. You can drive in, and walk through to the workshop and out at
the side. The wood store on the east was added when the oil got dear. Blocks, doors, windows and roof are painted into
one image. Measured the game's way (x east, y up, z south); the road is to +z. Zero on the ground in the middle of it.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from oc_painter_homes import PaintedHome, concrete as op_fill, cordwood, door, win

h = PaintedHome("oxgate_country_garage", {
    "block": "#c9c3b2", "gable": "#7f9a94", "roof": "#6a625c", "trim": "#ece6d6", "door": "#b0563a", "plaster": "#bdb7a8", "wood": "#76583c",
    "stone": "#8d897f", "logs": "#8a6a47", "stain": "#54504a", "rust": "#80503a", "patch": "#4f4a48", "tarp": "#7d8468", "drum": "#5a6f78",
}, {"block": "block", "gable": ("siding", 0.2), "stone": "concrete", "logs": "wood", "tarp": "cloth", "drum": "", "stain": "", "plaster": "block"}, tint="block", seed=1956, size=512, far_tint=False)
FY = h.floor_y = 0.06
W, E, N, S = -4.2, 4.2, -3.6, 3.2
EV, RX, RY = 2.75, -0.7, 4.75                                   # the ridge runs to the road, over the bay that gets used
T = 0.2

h.b(W, E, -0.5, FY, N, S, "stone", seen=False)
h.floor(W, E, N, S, FY - 0.012, "stone")


def oil(r):
    op_fill(r, h.colours["stone"])
    r.shade(r.oval(0.8, 1.1, 0.42, 0.7, 0.5), "#2a2622", 0.75)
    r.shade(r.oval(1.0, 0.7, 0.2, 0.25, 0.4), "#14120f", 0.8)
    r.shade(r.oval(0.4, 1.7, 0.1, 0.13, 0.4), "#2a2622", 0.7)


h.quad([(-3.1, FY + 0.012, -1.2), (-1.5, FY + 0.012, -1.2), (-1.5, FY + 0.012, 1.1), (-3.1, FY + 0.012, 1.1)], h.pic(1.6, 2.3, oil, "oil stain on the floor", density=40), (0, 1, 0))      # what the car that runs leaves
h.sheet("x", S, S + 0.8, [(-3.9, -0.3), (3.7, -0.3), (3.7, FY - 0.03), (-3.9, FY - 0.03)], "stone", solid=True)
k = dict(skin="block", thick=T)
shut = dict(door(2.05, 2.8, FY, FY + 2.35, panel="door"), hole=False)
h.wall("x", S - T / 2, 1, W, E, -0.3, EV, [door(-2.25, 2.8, FY, FY + 2.35), shut], shade=0.4, **k)
h.wall("x", N + T / 2, -1, W, E, -0.3, EV, [win(-2.4, 1.3, FY + 1.15, FY + 1.95, lights=3, hung=False), win(1.9, 1.3, FY + 1.15, FY + 1.95, lights=3, hung=False)], shade=0, **k)
h.wall("z", W + T / 2, -1, N + T, S - T, -0.3, EV, [win(1.0, 1.0, FY + 1.15, FY + 1.95, lights=2, hung=False), door(-2.2, 1.05, FY, FY + 2.15, leaf=1, casing="trim")], **k)
h.wall("z", E - T / 2, 1, N + T, S - T, -0.3, EV, **k)
kw, ke = (RY - EV) / (RX - W), (RY - EV) / (E - RX)
h.roof("z", N - 0.3, S + 0.7, [(W - 0.4, EV - 0.4 * kw + 0.1), (RX, RY + 0.1), (E + 0.3, EV - 0.3 * ke + 0.1)], thick=0.14, scale=0.5, marks=[(1, 1.0, 2.2, 1.6, 2.8, "patch")])
for z, o, ws in ((S - T / 2, 1, [win(-0.9, 0.9, EV + 0.6, EV + 1.25, lights=2, hung=False)]), (N + T / 2, -1, [])):
    h.gable_end("x", z, o, [(W, EV), (E, EV), (RX, RY - 0.06)], "gable", thick=T, windows=ws, marks=[(W, E, EV - 0.08, EV + 0.12, "trim")])
h.b(-3.55, -0.95, FY + 2.42, FY + 2.48, 0.5, S - 0.3, "door", solid=False)            # the open door, up under the ties
for z in (-2.2, 0.2):                                           # two ties across, and a ladder and planks laid on them
    h.b(W + T, E - T, EV - 0.12, EV, z - 0.05, z + 0.05, "wood", solid=False)
h.b(1.2, 1.7, EV, EV + 0.08, -3.2, 1.6, "wood", solid=False)
h.b(2.0, 3.0, EV, EV + 0.14, -3.0, 1.0, "wood", solid=False)

# ---- inside ------------------------------------------------------------------------------------------------------------------------------
h.b(-0.2, 3.9, FY, FY + 0.92, N + T, N + T + 0.65, "wood")      # the bench, all along the back
h.b(2.8, 3.1, FY + 0.92, FY + 1.2, N + 0.35, N + 0.7, "door", solid=False)            # the vice
h.shelves(3.75, -1.2, "W", 1.6, 1.9)
h.b(0.7, 3.2, FY, FY + 0.75, -0.4, 2.2, "tarp")                 # the car that does not run, under its sheet
h.b(0.95, 2.95, FY + 0.75, FY + 1.3, 0.0, 1.5, "tarp")
for i, (x, z) in enumerate(((-3.65, -0.4), (-3.6, 2.4))):       # tyres in a pile, and a drum
    h.round(x, z, [(FY, 0.33), (FY + (0.62 if i else 0.88), 0.33), (FY + (0.62 if i else 0.88), 0.0)], 8, "dark" if i else "drum", solid=0.28)

# ---- the wood store on the east -----------------------------------------------------------------------------------------------------------------
X = 5.7
h.roof("z", -2.9, 1.5, [(E, 2.3), (X + 0.25, 1.95)], role="rust", thick=0.08, under="wood", edge="wood")
for z in (-2.75, 1.35):
    h.post(X, z, -0.3, 1.95, 0.12, "wood")
h.b(E, X - 0.2, -0.2, 1.45, -2.6, 0.3, "logs")
ends = h.pic(1.45, 1.4, lambda r: cordwood(r, h.colours["logs"]), "cut ends of the firewood", density=46)
for a, b in ((-2.6, -1.15), (-1.15, 0.3)):
    h.decal("z", a, b, 0.03, 1.43, X - 0.2, 1, ends, 0.01)
for z, o in ((0.3, 1), (-2.6, -1)):
    h.decal("x", E + 0.02, X - 0.22, 0.03, 1.43, z, o, ends, 0.01)

h.eyes = [(-8.0, 1.7, 10.0, 0.0, 1.8, 0.0), (9.0, 1.7, -9.0, 1.0, 1.8, 0.0), (-3.4, 1.8, 2.8, 2.0, 1.0, -2.6), (3.6, 1.8, -2.4, -2.4, 1.2, 2.0)]

h.done(
    "Oxgate country garage: two bays and a workshop, 1956, 8.4 x 6.8 m, 4.9 m high, for any of the big lots. The west bay is open (2.8 x 2.35 m), the east one's door is "
    "painted shut; a side door 1.05 m wide on the west; a wood store 1.7 m deep on the east. Floor 0.06. Blocks, doors and roof are painted in one image. Road to +z; "
    "zero on the ground in the middle.",
    start=(-2.2, 5.6), cuts=(FY + 1.9,), rooms={"west bay": (-2.2, FY, 0.0), "workshop": (1.6, FY, -1.9), "side": (-5.0, 0, -2.2)},
)
