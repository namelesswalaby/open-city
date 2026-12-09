"""The secure-site kit: what an entrance built against a rammer is made of (the PC's item 350; walaby,
2026-12-09: prisons, and military bases built since vehicle bombings changed how such places are made,
have entrances designed so that you cannot get a truck up to speed and ram into anything). Wyrlstone
State Prison's forecourt is the first to use it (tools/make_prison.py); a later secure site (a base, the
robot works' own gate) uses the same pieces.

Run with:  python art/build.py secure
Writes these models to mods/base/models/ and their records to art/data/:

  secure_block     a concrete anti-ram block, 3.0 m long, 1.2 m deep and 1.1 m high, its top edges
                   cut back, a reflector stripe at each end. Laid in lines they make a serpentine's
                   walls. Zero on the ground at its middle; long along x. Solid.
  secure_berm      10 m of planted earth berm, 4 m wide at its foot and 1.8 m high, shrubs along its
                   crown. Lines the serpentine and runs between the road and the wire. Zero on the
                   ground at its middle; along x. Solid.
  secure_bollards  10 m of steel bollards (1.1 m high, every 1.4 m, a yellow band) on a raised kerb
                   0.3 m high and 0.8 m deep. Zero on the ground at its middle; along x. Each bollard
                   and the kerb solid.
  secure_wedge     a rising wedge barrier 8 m wide, drawn raised: a steel plate in hazard stripes
                   rising from the road at +z to 1.0 m at -z, between two housings. Zero on the road
                   at its middle; across x, the approach from +z. Solid (raised is how it stands
                   until something lowers it: the systems' to move).
  secure_island    the turning loop's island: a kerbed round of grass 4 m in radius, 0.25 m high,
                   a NO ENTRY post in it. Zero on the ground at its middle. Solid.
  secure_apron     a tile of road surface 10 x 10 m, its top 12 cm up and sunk 0.5 m, drawn only: laid over the strip of
                   verge between two squares where a secure site's way runs across it. Zero on the
                   ground at its middle.

The drop-arm is Wendwater's barrier (pharma_barrier). The colours are here (COLOURS).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#a19e96", "concrete_dark": "#77756f", "grass": "#56683a", "earth": "#5d5141", "shrub": "#33452a",
    "steel": "#8e9497", "black": "#1e2022", "yellow": "#d8b23a", "red": "#a0302a", "white": "#e4e2dc",
    "reflector": "#e0e4e6", "asphalt": "#4a4a4c",
}
GLOSSY = ("steel", "reflector")


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.3 if role in GLOSSY else 0.85) for role, colour in COLOURS.items()}


# ---------------------------------------------------------------------------------------
m = start()
b = Build("secure_block")
b.box((0, 0.45, 0), (3.0, 0.9, 1.2), m["concrete"], solid=True)
b.slab([(-1.5, -0.6), (1.5, -0.6), (1.5, 0.6), (-1.5, 0.6)], 0.9, 1.1, m["concrete"], solid=True)
b.slab([(-1.35, -0.4), (1.35, -0.4), (1.35, 0.4), (-1.35, 0.4)], 1.1, 1.12, m["concrete_dark"])
for x in (-1.51, 1.51):
    b.box((x, 0.75, 0), (0.02, 0.15, 0.9), m["reflector"])
b.done("An anti-ram concrete block: 3.0 x 1.2 m and 1.1 m high, its top cut back, reflectors at the ends. "
       "Zero on the ground at its middle, long along x. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 3), ("back", 210, 3)), middle=bl((0, 0.55, 0)))

# ---------------------------------------------------------------------------------------
m = start()
br = Build("secure_berm")
br.extrude([(-5.0, 0.0), (5.0, 0.0)], [(2.0, 0.0), (0.9, 1.8), (-0.9, 1.8), (-2.0, 0.0)], m["grass"], solid=True)
for k in range(5):
    x = -4.0 + k * 2.0
    br.box((x, 2.15, 0.15 * (-1) ** k), (1.4, 0.7, 1.2), m["shrub"])
br.done("10 m of planted earth berm: 4 m wide at its foot, 1.8 m high, shrubs along its crown. Zero on the ground "
        "at its middle, along x. Solid shape: 'solid-colonly'.", shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 1.0, 0)))

# ---------------------------------------------------------------------------------------
m = start()
bo = Build("secure_bollards")
bo.box((0, 0.15, 0), (10.0, 0.3, 0.8), m["concrete"], solid=True)
for k in range(7):
    x = -4.2 + k * 1.4
    bo.box((x, 0.85, 0), (0.28, 1.1, 0.28), m["black"], solid=True)
    bo.box((x, 1.2, 0), (0.29, 0.12, 0.29), m["yellow"])
bo.done("10 m of anti-ram bollards: steel, 1.1 m high, every 1.4 m, on a raised kerb 0.3 m high. Zero on the ground "
        "at its middle, along x. Solid shape: 'solid-colonly'.", shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 0.6, 0)))

# ---------------------------------------------------------------------------------------
m = start()
w = Build("secure_wedge")
w.slab([(-4.0, -0.6), (4.0, -0.6), (4.0, 1.0), (-4.0, 1.0)], 0.0, 1.0, m["yellow"], solid=True,
       top_y=[1.0, 1.0, 0.02, 0.02])
for k in range(8):
    x = -3.5 + k * 1.0
    w.slab([(x - 0.25, -0.55), (x + 0.25, -0.55), (x + 0.25, 0.95), (x - 0.25, 0.95)], 0.0, 1.01, m["black"],
           top_y=[1.01, 1.01, 0.03, 0.03], bottom_y=[1.0, 1.0, 0.02, 0.02])
for x in (-4.5, 4.5):
    w.box((x, 0.6, 0.2), (1.0, 1.2, 1.8), m["concrete_dark"], solid=True)
    w.box((x, 1.25, 0.2), (0.3, 0.1, 0.3), m["red"])
w.done("A rising wedge barrier 8 m wide, drawn raised: a striped steel plate from the road at +z up to 1.0 m at -z, "
       "between two housings. Zero on the road at its middle. Solid shape: 'solid-colonly'.",
       shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 0.5, 0)))

# ---------------------------------------------------------------------------------------
m = start()
il = Build("secure_island")
ring = [(4.0 * math.cos(math.radians(a)), 4.0 * math.sin(math.radians(a))) for a in range(0, 360, 30)]
il.slab(ring, 0.0, 0.25, m["concrete"], solid=True)
il.slab([(x * 0.92, z * 0.92) for x, z in ring], 0.25, 0.3, m["grass"])
il.box((0, 1.3, 0), (0.1, 2.6, 0.1), m["steel"])
il.box((0, 2.4, 0.06), (0.7, 0.7, 0.03), m["red"])
il.box((0, 2.4, 0.08), (0.5, 0.12, 0.02), m["white"])
il.done("The turning loop's island: a kerbed round of grass 4 m in radius, 0.25 m high, a NO ENTRY post. Zero on the "
        "ground at its middle. Solid shape: 'solid-colonly'.", shots=(("front", 30, 5), ("back", 210, 5)), middle=bl((0, 0.5, 0)))

# ---------------------------------------------------------------------------------------
m = start()
ap = Build("secure_apron", solid_name=None)
ap.box((0, -0.19, 0), (10.0, 0.62, 10.0), m["asphalt"])     # sunk 0.5 m, its top 12 cm up: the verge between two level squares is not quite either's height
ap.done("A tile of road surface 10 x 10 m, its top 12 cm up and sunk 0.5 m, drawn only: over the verge between two squares where a secure site's "
        "way crosses it. Zero on the ground at its middle.", shots=(("front", 30, 6), ("back", 210, 6)), middle=bl((0, 0, 0)))
