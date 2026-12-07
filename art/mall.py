"""The shopping mall at the Lake Road junction (Ada's design, DEVLOG Windows 57, Part 9 step 8;
the district `north_east`, Lakegate: "1-floor retail sheds", "one cluster of offices and a mall
at the Lake Road junction"; item 40).

Run with:  python art/build.py mall
Writes five models to mods/base/models/ and their records to art/data/:

  mall_hall    the mall itself: a shed 30 x 24 m, 8 m to the roof, its middle a tall glazed
               portal 12 m high standing 2 m proud of the front, MALL in tubes on its lintel,
               a 4 m doorway in its glass. Inside, a concourse with a kiosk and a skylight
               strip, and a passage 4 m wide through its west wall into the anchor store.
               Zero on the ground at its middle; the front wall at z +12, the portal's glass
               at z +13.8. Walked in.
  mall_anchor  the anchor store: 24 x 24 m, 9 m tall, a blue fascia band all round, a raised
               white panel over its entrance with MART in tubes, a glass entrance 8 m wide with
               a 3 m doorway; the passage from the concourse in its east wall. Zero on the
               ground at its middle; the front at z +12. Walked in.
  mall_units   a row of three shop units: 26 x 18 m, 6.5 m tall, each unit 8.7 m wide with a
               glass shopfront, a 2 m doorway at its middle and a coloured fascia panel ringed
               by a lit tube; a walkway canopy 3 m deep on posts along the front; a shut service
               door in each back wall. Zero on the ground at its middle; the fronts at z +9.
               Walked in.
  mall_yard    the service yard behind the units: block walls 2.4 m tall on three sides (the
               fourth is the units' back wall), a lorry gate 6 m wide in the east wall, a
               loading dock 1.2 m high against the units. Zero on the ground at its middle;
               the dock along z +6.
  mall_sign    the pylon at the kerb: two legs, a panel 6.5 x 3 m at 8 m facing east and west
               (along the street) with MALL in tubes on both faces and a tube round its edge,
               the three units' colours in a strip under it. Zero on the ground between the
               legs.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south.

Roles: "wall", "sheet", "band_anchor", "band_hall", "trim", "glass", "roof", "floor",
"concrete", "dark", "metal", "sign", "unit_a", "unit_b", "unit_c", "fence", "stripe", "neon",
"neon_mart", "neon_edge", "neon_unit". Colours are here. The tubes are the "neon*" roles,
which the scene's core/blocks/glow.gd lights.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wall": "#d8d2c4", "sheet": "#a9b0b5", "band_anchor": "#1d4f9c", "band_hall": "#1f6f78",
    "trim": "#d9dcde", "glass": "#2a3e4c", "roof": "#5a5d60", "floor": "#d6d3cc",
    "concrete": "#b4b1a9", "dark": "#1c1d20", "metal": "#9da3a8", "sign": "#f4f3ee",
    "unit_a": "#c8382c", "unit_b": "#e0a020", "unit_c": "#2e7d4f", "fence": "#9c9a94",
    "stripe": "#f2c230",
    "neon": "#ff4fa0", "neon_mart": "#ff3040", "neon_edge": "#ffd23a", "neon_unit": "#ffffff",
}
GLOSSY = ("glass", "neon", "neon_mart", "neon_edge", "neon_unit", "floor")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.8)
            for role, colour in COLOURS.items()}


# Letters in tubes, strokes on a grid 4 wide and 6 tall.
LETTERS = {
    "M": [((0, 0), (0, 6)), ((0, 6), (2, 3)), ((2, 3), (4, 6)), ((4, 6), (4, 0))],
    "A": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 0)), ((0, 3), (4, 3))],
    "L": [((0, 6), (0, 0)), ((0, 0), (4, 0))],
    "R": [((0, 0), (0, 6)), ((0, 6), (4, 6)), ((4, 6), (4, 3)), ((4, 3), (0, 3)), ((1.5, 3), (4, 0))],
    "T": [((0, 6), (4, 6)), ((2, 6), (2, 0))],
}


def tubes(b, mat, word, centre, right, unit, tube=0.11):
    """`word` in tubes on a face: `centre` the word's middle (x, y, z), `right` the reader's
    right as (dx, dz) on the ground, `unit` the grid's step in metres."""
    wide = (len(word) * 4 + (len(word) - 1) * 1.5) * unit

    def at(u, v):
        a = u * unit - wide / 2
        return (centre[0] + right[0] * a, centre[1] + (v - 3) * unit, centre[2] + right[1] * a)

    for n, ch in enumerate(word):
        u0 = n * 5.5
        for (ua, va), (ub, vb) in LETTERS[ch]:
            b.beam(at(u0 + ua, va), at(u0 + ub, vb), 0.08, tube, mat)
            for uu, vv in ((ua, va), (ub, vb)):
                b.box(at(u0 + uu, vv), (tube, tube, tube), mat)


def ring(b, mat, centre, wide, tall, z_face, tube=0.08):
    """A tube round a panel facing south: `centre` (x, y), its face at z `z_face`."""
    x, y = centre
    for dy in (-tall / 2, tall / 2):
        b.box((x, y + dy, z_face), (wide, tube, tube), mat)
    for dx in (-wide / 2, wide / 2):
        b.box((x + dx, y, z_face), (tube, tall, tube), mat)


def bollards(b, m, z, xs=(-2.1, -0.7, 0.7, 2.1)):
    """Steel bollards before a doorway, 1.4 m apart: a person walks between, a car does not."""
    for x in xs:
        b.box((x, 0.5, z), (0.25, 1.0, 0.25), m["metal"], solid=True)
        b.box((x, 0.85, z), (0.27, 0.12, 0.27), m["stripe"])


def glazed(b, m, x0, x1, z, top, door=None, door_top=2.8):
    """A glass front from x0 to x1 at z, `top` high, with an open doorway (centre, width)."""
    spans = [(x0, x1)] if door is None else [(x0, door[0] - door[1] / 2), (door[0] + door[1] / 2, x1)]
    for a, c in spans:
        if c - a < 0.05:
            continue
        b.box(((a + c) / 2, (0.3 + top) / 2, z), (c - a, top - 0.3, 0.05), m["glass"])
        b.hit(((a + c) / 2, (0.3 + top) / 2, z), (c - a, top - 0.3, 0.16))
        b.box(((a + c) / 2, 0.15, z), (c - a, 0.3, 0.3), m["dark"], solid=True)
    if door is not None:
        b.box((door[0], (door_top + top) / 2, z), (door[1] + 0.2, top - door_top, 0.05), m["glass"])
        b.hit((door[0], (door_top + top) / 2, z), (door[1] + 0.2, top - door_top, 0.16))
        for side in (-1, 1):
            b.box((door[0] + side * (door[1] / 2 + 0.08), door_top / 2, z), (0.14, door_top, 0.22), m["trim"], solid=True)
        b.box((door[0], door_top + 0.05, z), (door[1] + 0.3, 0.12, 0.22), m["trim"], solid=True)
    x = x0 + 2.0
    while x < x1 - 0.5:                                                      # mullions
        if door is None or abs(x - door[0]) > door[1] / 2 + 0.3:
            b.box((x, top / 2, z + 0.04), (0.12, top, 0.18), m["trim"], solid=True)
        x += 2.5


T = 0.3

# ---------------------------------------------------------------------------------------
# The mall hall: a shed with a tall glazed portal at the middle of its front.
HX, HZ, HH = 30.0, 24.0, 8.0
W, E, N, S = -HX / 2, HX / 2, -HZ / 2, HZ / 2
PORTAL_W, PORTAL_H, PORTAL_OUT = 10.0, 12.0, 2.0
GLASS_Z = S + PORTAL_OUT - 0.2
PASSAGE = (-4.0, 4.0, 0.0, 3.0)        # in the west wall: centre z, width, bottom, top

m = start()
b = Build("mall_hall")
b.wall("x", S - T / 2, W, E, HH, m["sheet"], gaps=[(0.0, PORTAL_W, 0.0, HH)], thick=T)
# The portal: two piers, a lintel carrying MALL, the glass between with its doorway.
for side in (-1, 1):
    b.box((side * (PORTAL_W / 2 + 0.5), PORTAL_H / 2, S + PORTAL_OUT / 2 - 0.25), (1.0, PORTAL_H, PORTAL_OUT + 0.5), m["band_hall"], solid=True)
b.box((0, (6.5 + PORTAL_H) / 2, S + PORTAL_OUT / 2 - 0.25), (PORTAL_W, PORTAL_H - 6.5, PORTAL_OUT + 0.5), m["band_hall"], solid=True)
b.box((0, PORTAL_H + 0.1, S + PORTAL_OUT / 2 - 0.25), (PORTAL_W + 2.4, 0.2, PORTAL_OUT + 0.8), m["trim"])
b.box((0, 9.3, S + PORTAL_OUT + 0.02), (8.0, 2.6, 0.06), m["dark"])                 # a dark panel behind the tubes
tubes(b, m["neon"], "MALL", (0, 9.3, S + PORTAL_OUT + 0.1), (1, 0), 0.32)
ring(b, m["neon_edge"], (0, 9.3), 8.2, 2.8, S + PORTAL_OUT + 0.08)
glazed(b, m, -PORTAL_W / 2, PORTAL_W / 2, GLASS_Z, 6.5, door=(0.0, 4.0), door_top=3.0)
b.box((0, 0.02, S + PORTAL_OUT / 2 - 0.2), (PORTAL_W, 0.04, PORTAL_OUT + 0.4), m["floor"])   # the vestibule's floor
bollards(b, m, S + PORTAL_OUT + 1.6)
# A band along the top of the front either side of the portal.
for side in (-1, 1):
    mid = side * (PORTAL_W / 2 + 1.0 + (HX / 2 - PORTAL_W / 2 - 1.0) / 2)
    b.box((mid, HH - 0.7, S + 0.05), (HX / 2 - PORTAL_W / 2 - 1.0, 1.4, 0.15), m["band_hall"])
b.wall("x", N + T / 2, W, E, HH, m["sheet"], thick=T)
b.box((6.0, 1.05, N - 0.02), (1.8, 2.1, 0.06), m["dark"])                          # a fire door (shut)
b.wall("z", W + T / 2, N + T, S - T, HH, m["sheet"], gaps=[PASSAGE], thick=T)
b.wall("z", E - T / 2, N + T, S - T, HH, m["sheet"], thick=T)
b.box((0, HH - 0.1, 0), (HX, 0.2, HZ), m["roof"], solid=True)
b.box((0, HH + 0.35, 0), (3.0, 0.5, HZ - 4.0), m["glass"])                        # the skylight strip
for along, at, a, c in (("x", N - 0.05, W - 0.05, E + 0.05), ("z", W - 0.05, N, S), ("z", E + 0.05, N, S)):
    b.wall(along, at, a, c, HH + 0.8, m["band_hall"], thick=0.1, bottom=HH - 0.3, solid=False)
# Inside: the concourse floor, a kiosk off the walk, a band of light over the passage.
b.box((0, 0.02, 0), (HX - 2 * T, 0.04, HZ - 2 * T), m["floor"])
b.box((8.0, 1.2, 2.0), (3.0, 2.4, 2.0), m["unit_b"], solid=True)                    # the kiosk
b.box((8.0, 2.5, 2.0), (3.4, 0.2, 2.4), m["trim"], solid=True)
b.box((W + T + 0.02, 3.6, PASSAGE[0]), (0.04, 0.6, 5.0), m["band_anchor"])         # over the passage: the anchor's blue
b.done("A shopping mall's hall: 30 x 24 x 8 m, a glazed portal 12 m tall at the middle of the front with MALL in tubes on its lintel "
       "and a 4 m doorway, a concourse with a kiosk and a skylight, a 4 m passage through the west wall into the anchor store. Walk-in. "
       "Zero on the ground at its middle; front wall at z +12, portal glass at z +13.8. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 5.0, 0)))


# ---------------------------------------------------------------------------------------
# The anchor store.
AX, AZ, AH = 24.0, 24.0, 9.0
aw, ae, an, as_ = -AX / 2, AX / 2, -AZ / 2, AZ / 2
ENTRY_W = 8.0

m = start()
a = Build("mall_anchor")
a.wall("x", as_ - T / 2, aw, ae, AH, m["wall"], gaps=[(0.0, ENTRY_W, 0.0, 6.0)], thick=T)
glazed(a, m, -ENTRY_W / 2, ENTRY_W / 2, as_ - T / 2, 6.0, door=(0.0, 3.0), door_top=2.8)
a.box((0, 8.6, as_ + 0.25), (12.0, 5.2, 0.5), m["sign"], solid=True)              # the raised panel over the entrance
a.box((0, 11.3, as_ + 0.25), (12.4, 0.2, 0.7), m["band_anchor"])
tubes(a, m["neon_mart"], "MART", (0, 8.6, as_ + 0.55), (1, 0), 0.36)
bollards(a, m, as_ + 1.6)
a.wall("x", an + T / 2, aw, ae, AH, m["wall"], thick=T)
a.wall("z", aw + T / 2, an + T, as_ - T, AH, m["wall"], thick=T)
a.wall("z", ae - T / 2, an + T, as_ - T, AH, m["wall"], gaps=[PASSAGE], thick=T)
a.box((0, AH - 0.1, 0), (AX, 0.2, AZ), m["roof"], solid=True)
for along, at, x0, x1 in (("x", as_ + 0.05, aw - 0.05, ae + 0.05), ("x", an - 0.05, aw - 0.05, ae + 0.05),
                          ("z", aw - 0.05, an, as_), ("z", ae + 0.05, an, as_)):
    a.wall(along, at, x0, x1, AH + 0.6, m["band_anchor"], thick=0.1, bottom=AH - 1.6, solid=False)
a.box((0, 0.02, 0), (AX - 2 * T, 0.04, AZ - 2 * T), m["floor"])
a.box((0, 4.5, an + T + 0.02), (14.0, 1.0, 0.04), m["band_anchor"])               # a band on the back wall
a.done("A shopping mall's anchor store: 24 x 24 x 9 m, a blue fascia band all round, a raised white panel over the entrance with MART in tubes, "
       "a glass entrance 8 m wide with a 3 m doorway; a 4 m passage in its east wall from the mall. Walk-in. "
       "Zero on the ground at its middle; front at z +12. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 5.0, 0)))


# ---------------------------------------------------------------------------------------
# The row of shop units.
UX, UZ, UH = 26.0, 18.0, 6.5
uw, ue, un, us = -UX / 2, UX / 2, -UZ / 2, UZ / 2
UNIT = UX / 3
CENTRES = [uw + UNIT / 2, 0.0, ue - UNIT / 2]
PANELS = ["unit_a", "unit_b", "unit_c"]
CANOPY = 3.0

m = start()
u = Build("mall_units")
for i, cx in enumerate(CENTRES):
    x0 = cx - UNIT / 2 + (0.3 if i == 0 else 0.1)
    x1 = cx + UNIT / 2 - (0.3 if i == 2 else 0.1)
    glazed(u, m, x0, x1, us - T / 2, 3.2, door=(cx, 2.0), door_top=2.6)
    u.box((cx, 3.85, us - T / 2), (UNIT, 1.3, T), m["wall"], solid=True)          # over the glass, under the canopy
    u.box((cx, 5.1, us + 0.1), (6.0, 1.2, 0.12), m[PANELS[i]])        # the fascia panel
    ring(u, m["neon_unit"], (cx, 5.1), 6.1, 1.3, us + 0.2)
    u.box((cx, 1.05, un - 0.02), (1.2, 2.1, 0.06), m["dark"])                      # the service door (shut)
u.box((uw + 0.15, UH / 2, us - T / 2), (0.3, UH, T), m["wall"], solid=True)
u.box((ue - 0.15, UH / 2, us - T / 2), (0.3, UH, T), m["wall"], solid=True)
u.box((0, 5.25, us - T / 2), (UX, 2.5, T), m["wall"], solid=True)                  # the wall over the units' fronts
u.wall("x", un + T / 2, uw, ue, UH, m["wall"], thick=T)
u.wall("z", uw + T / 2, un + T, us - T, UH, m["wall"], thick=T)
u.wall("z", ue - T / 2, un + T, us - T, UH, m["wall"], thick=T)
for px in (-UNIT / 2, UNIT / 2):                                                    # the party walls between units
    u.wall("z", px, un + T, us - T, UH, m["wall"], thick=0.2)
u.box((0, UH - 0.1, 0), (UX, 0.2, UZ), m["roof"], solid=True)
u.box((0, UH + 0.4, us - 0.1), (UX + 0.2, 0.8, 0.2), m["wall"], solid=True)         # the parapet
# The walkway canopy on posts.
u.box((0, 3.45, us + CANOPY / 2), (UX + 0.4, 0.25, CANOPY), m["trim"], solid=True)
u.box((0, 3.25, us + CANOPY + 0.05), (UX + 0.4, 0.3, 0.1), m["band_hall"])
for px in (uw + 0.25, -UNIT / 2, UNIT / 2, ue - 0.25):
    u.box((px, 1.65, us + CANOPY - 0.2), (0.25, 3.3, 0.25), m["metal"], solid=True)
u.box((0, 0.05, us + CANOPY / 2), (UX, 0.1, CANOPY), m["concrete"])                 # the walkway's paving
for cx in CENTRES:
    u.box((cx, 0.02, 0), (UNIT - 0.6, 0.04, UZ - 2 * T), m["floor"])
u.done("A row of three shop units: 26 x 18 x 6.5 m, each 8.7 m wide with a glass shopfront, a 2 m doorway and a coloured fascia panel ringed by a lit tube; "
       "a walkway canopy 3 m deep on posts; a shut service door in each back wall. Walk-in. Zero on the ground at its middle; fronts at z +9. "
       "Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 3.5, 0)))


# ---------------------------------------------------------------------------------------
# The service yard behind the units.
YX, YZ, YH = 26.0, 12.0, 2.4
yw, ye, yn, ys = -YX / 2, YX / 2, -YZ / 2, YZ / 2
GATE = (0.0, 6.0)

m = start()
y = Build("mall_yard")
y.wall("x", yn + 0.15, yw, ye, YH, m["fence"], thick=0.3)
y.wall("z", yw + 0.15, yn + 0.3, ys, YH, m["fence"], thick=0.3)
y.wall("z", ye - 0.15, yn + 0.3, ys, YH, m["fence"], gaps=[(GATE[0], GATE[1], 0.0, YH)], thick=0.3)
for side in (-1, 1):                                                                # the gate's piers
    y.box((ye - 0.15, 1.4, GATE[0] + side * (GATE[1] / 2 + 0.25)), (0.5, 2.8, 0.5), m["concrete"], solid=True)
y.box((0, YH + 0.05, yn + 0.15), (YX, 0.1, 0.4), m["concrete"])
DOCK = (-3.0, 10.0, 2.5, 1.2)                                                       # centre x, width, depth, height
y.box((DOCK[0], DOCK[3] / 2, ys - DOCK[2] / 2), (DOCK[1], DOCK[3], DOCK[2]), m["concrete"], solid=True)
y.box((DOCK[0], DOCK[3] - 0.05, ys - DOCK[2] + 0.06), (DOCK[1], 0.1, 0.12), m["stripe"])
for side in (-1, 1):
    y.box((DOCK[0] + side * (DOCK[1] / 2 - 0.4), 0.6, ys - DOCK[2] - 0.12), (0.3, 0.5, 0.24), m["dark"], solid=True)  # dock bumpers
y.box((0, 0.02, 0), (YX - 0.6, 0.04, YZ - 0.3), m["concrete"])
y.done("A shopping mall's service yard: block walls 2.4 m tall on three sides, a 6 m lorry gate in the east wall, a loading dock 1.2 m high "
       "against the units (the fourth side). Zero on the ground at its middle; the dock along z +6. Solid shape: 'solid-colonly'.",
       shots=(("front", 20, 12), ("back", 200, 12)), middle=bl((0, 1.5, 0)))


# ---------------------------------------------------------------------------------------
# The pylon sign: a panel facing east and west, MALL on both faces, the units' colours under it.
m = start()
g = Build("mall_sign")
PW, PH, PD, PY = 6.5, 3.0, 0.5, 8.0
for z in (-2.0, 2.0):
    g.box((0, PY / 2, z), (0.4, PY, 0.4), m["metal"], solid=True)
    g.box((0, 0.2, z), (1.0, 0.4, 1.0), m["concrete"], solid=True)
g.box((0, PY, 0), (PD, PH, PW), m["band_hall"], solid=True)
g.box((0, PY + PH / 2 + 0.2, 0), (PD + 0.2, 0.4, PW + 0.2), m["trim"], solid=True)
g.box((0, 5.6, 0), (PD, 1.2, PW), m["sign"], solid=True)
for face in (1, -1):
    x = face * (PD / 2 + 0.05)
    tubes(g, m["neon"], "MALL", (x, PY, 0), (0, -face), 0.25)
    for dy in (-PH / 2 + 0.16, PH / 2 - 0.16):
        g.box((x, PY + dy, 0), (0.08, 0.08, PW - 0.3), m["neon_edge"])
    for dz in (-PW / 2 + 0.16, PW / 2 - 0.16):
        g.box((x, PY, dz), (0.08, PH - 0.3, 0.08), m["neon_edge"])
    for i, role in enumerate(PANELS):
        g.box((x, 5.6, (i - 1) * 2.05), (0.04, 0.9, 1.8), m[role])
g.done("A shopping mall's pylon sign: two legs, a 6.5 x 3 m panel at 8 m facing east and west with MALL in tubes on both faces and a tube round its edge, "
       "the three units' colours in a strip under it. Tube roles 'neon', 'neon_edge' glow (core/blocks/glow.gd). Zero on the ground between the legs.",
       shots=(("front", 90, 10), ("back", 270, 10)), middle=bl((0, 6.0, 0)))
