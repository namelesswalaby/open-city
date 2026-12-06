"""The mill village's dam, from reference photographs walaby supplied (made on the Mac at
his word, 2026-12-06; the PC sets it on its creek, and the falling water over it, a shader
and particles, is the PC's).

Run with:  python art/build.py mill_dam
Writes mods/base/models/mill_dam.glb and art/data/mill_dam.json:

  a low concrete dam 2.7 m high whose crest runs 64 m across the creek in a slight curve
  (bowed 2.5 m upstream at its middle), its upstream face upright and its downstream face
  a smooth curve down to a concrete apron; at its east end the older stepped stretch with
  a timber face, in front of where the mill stands, which lets thinner falls through; flat
  sandstone ledges and a few boulders below; a gauge box on a steel post in the pool by
  the crest.

Measured the game's way (art/lib/oc_game.py): x east, y up, z south. The water flows to
the south (+z): upstream is -z. Zero is on the creek bed at the foot of the crest's middle;
the crest is at y = 2.7. The crest "at a slant across the creek" is the angle the PC sets
it at on the map. The crest line is listed in CREST below (and in the record's notes), so
the water's sheet can be laid along it.

Roles: "concrete", "concrete_wet", "timber", "stone", "stone_dark", "iron", "gauge".
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build

COLOURS = {"concrete": "#a7a49b", "concrete_wet": "#6f6e66", "timber": "#5b4a38", "stone": "#bba47c",
           "stone_dark": "#8a7658", "iron": "#5d6064", "gauge": "#b9bcbd"}

oc.reset()
m = {role: oc.mat(role, c, rough=0.4 if role in ("concrete_wet", "iron", "gauge") else 0.9) for role, c in COLOURS.items()}
d = Build("mill_dam")

HIGH = 2.7                        # the crest above the creek bed below it
SPAN = 64.0                       # the curved crest, end to end, in x
BOW = 2.5                         # how far upstream its middle bows
OLD = 12.0                        # the older stepped stretch, east of the curve


def crest_z(x):
    """The crest's line: a shallow arc bowed upstream (-z)."""
    return -BOW * (1 - (2 * x / SPAN) ** 2)


CREST = [(x, crest_z(x)) for x in [-SPAN / 2 + SPAN * i / 16 for i in range(17)]]

# The concrete weir: swept along the crest from west to east. The section, u metres to the
# left of the way along (left is upstream, -z, going east): the upright upstream face, the
# crest 0.7 wide and rounded at its downstream edge, the face curving down to the foot.
section = [(1.2, -0.6), (1.2, HIGH - 0.05), (0.85, HIGH), (0.25, HIGH - 0.05), (-0.15, HIGH - 0.35),
           (-0.6, HIGH - 1.1), (-1.0, HIGH - 2.0), (-1.5, 0.15), (-2.2, 0.0), (-2.2, -0.6)]
d.extrude(CREST, section, m["concrete"], solid=True, faces={3: m["concrete_wet"], 4: m["concrete_wet"], 5: m["concrete_wet"], 6: m["concrete_wet"]})
# The apron below it: a concrete slab the falls land on, 4 m wide.
apron = [(-1.6, 0.12), (-6.2, 0.05), (-6.2, -0.5), (-1.6, -0.5)]
d.extrude(CREST, apron, m["concrete_wet"], solid=True)
# Wing walls tying the ends into the banks (the bridge's abutments meet them).
for x, sign in ((-SPAN / 2, -1), (SPAN / 2 + OLD, 1)):
    d.box((x + sign * 0.6, (HIGH + 0.8 - 0.6) / 2, crest_z(-SPAN / 2) - 1.0), (1.2, HIGH + 1.4, 9.0), m["concrete"], solid=True)

# The older stretch in front of the mill: three steps of timber-faced crib, its crest a
# hand higher, so the water through it falls thin, over the steps.
x0, x1 = SPAN / 2, SPAN / 2 + OLD
zc = crest_z(SPAN / 2)
for i, (top, front) in enumerate(((HIGH + 0.1, 0.0), (HIGH - 0.8, 1.0), (HIGH - 1.7, 2.0))):
    z0, z1 = zc - 1.2, zc + front + 1.0
    d.box(((x0 + x1) / 2, (top - 0.6) / 2, (z0 + z1) / 2), (OLD, top + 0.6, z1 - z0), m["stone_dark"], solid=True)
    for k in range(int(OLD / 0.5)):
        x = x0 + 0.25 + 0.5 * k
        d.box((x, top - 0.45, z1 + 0.04), (0.46, 0.9, 0.08), m["timber"])                 # the timber face, plank by plank
    d.box(((x0 + x1) / 2, top + 0.04, z1 - 0.15), (OLD, 0.08, 0.3), m["timber"])         # the cap
# Gaps between the planks where the thin falls come through: dark slots in the top step.
for x in (x0 + 2.0, x0 + 5.5, x0 + 9.0):
    d.box((x, HIGH - 0.05, zc + 0.95), (0.5, 0.3, 0.12), m["concrete_wet"])

# The sandstone ledges below: flat slabs, tilted a little, with boulders among them.
ledges = [((-20, 6), 7.0, 3.0, 0.3, 10), ((-6, 9), 9.0, 4.0, 0.45, -8), ((8, 7.5), 6.0, 3.0, 0.35, 15),
          ((20, 10), 8.0, 5.0, 0.5, -4), ((34, 6), 9.0, 4.0, 0.6, 6), ((42, 9), 6.0, 3.5, 0.4, -12),
          ((-28, 11), 5.0, 3.0, 0.3, 20), ((2, 14), 7.0, 3.0, 0.25, 3)]
for (cx, cz), lx, lz, h, turn in ledges:
    a = math.radians(turn)
    corners = []
    for i, (ux, uz) in enumerate(((-0.5, -0.5), (0.1, -0.62), (0.5, -0.4), (0.55, 0.3), (0.0, 0.52), (-0.5, 0.35))):
        px, pz = ux * lx, uz * lz
        corners.append((cx + px * math.cos(a) - pz * math.sin(a), cz + px * math.sin(a) + pz * math.cos(a)))
    tops = [h + 0.08 * ((i * 37) % 5 - 2) / 2 for i in range(6)]
    d.slab(corners[::-1], -0.4, h, m["stone"], solid=True, top_y=tops[::-1])
    d.slab([(x + 0.0, z) for x, z in corners[:3]][::-1] + [(cx, cz)], h - 0.02, h + 0.03, m["stone_dark"])
for cx, cz, s in ((-14, 4.5, 1.2), (-3, 5.5, 0.9), (14, 12, 1.4), (27, 13, 1.0), (-24, 15, 1.1), (6, 4.6, 0.8)):
    d.seen.lathe((cx, -cz), [(-0.2, s * 0.55), (s * 0.35, s * 0.62), (s * 0.7, s * 0.4), (s * 0.85, 0.0)], 7, m["stone_dark"], turn=13, squash=(1.0, 0.8))
    d.hit((cx, s * 0.35, cz), (s * 0.9, s * 0.7, s * 0.8))

# The gauge box on its steel post in the pool, a little upstream of the crest, with two
# raking struts down to the dam.
gx, gz = 18.0, crest_z(18.0) - 4.0
d.box((gx, 2.0, gz), (0.14, 4.0, 0.14), m["iron"], solid=True)
d.box((gx, 4.2, gz), (0.7, 1.0, 0.5), m["gauge"], solid=True)
d.box((gx, 4.0, gz - 0.26), (0.72, 0.06, 0.02), m["iron"])
for dx in (-0.9, 0.9):
    d.beam((gx, 3.2, gz), (gx + dx, HIGH - 0.4, gz + 2.6), 0.07, 0.07, m["iron"])

d.done("The mill village's dam: concrete crest 2.7 m high, 64 m across in a slight curve bowed 2.5 m upstream, upright upstream face, curved downstream face, 4 m apron; "
       "a 12 m older stepped timber-faced stretch at its east end, sandstone ledges and boulders below, a gauge box upstream. "
       "Zero on the creek bed at the foot of the crest's middle; water flows to +z. Crest line (x, z) at y 2.7: %s. Solid shape: 'solid-colonly'. "
       "Made from reference photographs walaby supplied." % [(round(x, 2), round(z, 2)) for x, z in CREST],
       shots=(("front", 20, 18), ("back", 160, 12)), middle=(6, -4, 1.5))
