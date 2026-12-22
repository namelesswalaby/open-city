"""Oxgate's riverside park, down in the gorge beside the water (docs/towns/oxgate.md, number 7: "between the water and Water Street: a
levee walk the length of downtown, a bandshell, a boat ramp").

    python tools/make_oxgate_riverside.py      writes mods/base/blocks/oxgate_riverside_*.tscn, and checks them

One park over fourteen squares, written in the map's own metres and cut into squares here. The ground, the river road, the boat ramp's
road and Main's bridge are tools/oxgate_gorge.py's. Why each thing is there: people come down to walk by the water, hear the band, eat
under a roof, and put a boat in. Do not edit the scenes by hand: change this and run it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oxgate_gorge as G                                    # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
SQUARES = [(i, j) for j in range(76, 83) for i in (-82, -81)]
CONCRETE, ASPHALT, LINE = "Color(0.72, 0.7, 0.66, 1)", "Color(0.24, 0.24, 0.25, 1)", "Color(0.85, 0.85, 0.8, 1)"
NORTH, SOUTH = 7632.0, 8248.0
WALK = -8187.0                                              # the levee walk, along the water
BACK = -8136.0                                              # the inner path, along the river road
STAIR = (G.RIM[1] - G.FACE - 2.0, 7966.5)                   # its foot; art/oxgate_gorge_stair.py
SHELL = (-8163.0, 7776.0)                                   # it faces south, over its lawn
LAWN = (-8182.0, 7785.0, -8143.0, 7838.0)
SHELTER = (-8162.0, 8102.0)
PARKING = (-8162.0, 7995.0, -8132.0, 8013.0)
JETTY = (-8199.0, 7979.0)
# x from, z from, x to, z to, colour: painted on the ground
PAINT = [
    (WALK - 1.75, NORTH, WALK + 1.75, 7985.4, CONCRETE), (WALK - 1.75, 7994.6, WALK + 1.75, SOUTH, CONCRETE),
    (BACK - 1.25, NORTH, BACK + 1.25, 7985.4, CONCRETE), (BACK - 1.25, 8013.0, BACK + 1.25, SOUTH, CONCRETE),
    (STAIR[0] - 5.5, STAIR[1] - 1.5, STAIR[0] + 0.2, STAIR[1] + 1.5, CONCRETE),       # the stair's foot to the road...
    (WALK, STAIR[1] - 1.5, G.ROAD_X - 4.5, STAIR[1] + 1.5, CONCRETE),                 # ...and from the road to the water
    (WALK, SHELTER[1] - 9.0, BACK, SHELTER[1] - 6.5, CONCRETE), (SHELTER[0] - 1.25, SHELTER[1] - 7.0, SHELTER[0] + 1.25, SHELTER[1] - 4.4, CONCRETE),
    (JETTY[0], JETTY[1] - 1.25, WALK, JETTY[1] + 1.25, CONCRETE),
    PARKING + (ASPHALT,),
] + [(WALK, z - 1.25, BACK, z + 1.25, CONCRETE) for z in (NORTH + 1.25, 7700.0, 7750.0, 7842.0, 7905.0, 8050.0, 8170.0, SOUTH - 1.25)] \
  + [(x - 0.06, 8007.5, x + 0.06, 8012.8, LINE) for x in range(-8160, -8132, 3)]
# model, x, z, turned (degrees), height over the ground, how tall from far off
PIECES = [("oxgate_bandshell", SHELL[0], SHELL[1], 0.0, 0.0, 9.4), ("oxgate_park_shelter", SHELTER[0], SHELTER[1], 180.0, 0.0, 6.2),
          ("oxgate_gorge_stair", STAIR[0], STAIR[1], 0.0, 0.0, 29.0), ("jetty", JETTY[0], JETTY[1], -90.0, 0.0, 0.8)]
BENCHES = [(WALK + 2.6, z, -90) for z in range(7645, 8246, 24) if not 7940 < z < 8000] \
    + [(x, z, 180) for z in (7806, 7814, 7822, 7830) for x in (-8174, -8169, -8157, -8152)]     # before the bandshell, facing it
LAMPS = [(WALK + 2.6, z, 90) for z in range(7657, 8246, 36) if not 7935 < z < 8000] + [(BACK - 1.9, z, -90) for z in (7720, 7790, 7860, 7930, 8040, 8110, 8180)]
KEEP = [LAWN, (-8176.0, 7764.0, -8150.0, 7790.0), (-8200.0, 7936.0, -8050.0, 7974.0), (-8200.0, 7974.0, -8128.0, 8017.0),
        (SHELTER[0] - 9, SHELTER[1] - 10, SHELTER[0] + 9, SHELTER[1] + 8)]     # no trees: the lawn, the bandshell, the bridge and stair, the boat ramp, the shelter
TREES = {"kind": "tree", "models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb", "models/tree_poplar.glb"],
         "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [7.0, 11.0]}


def f(v):
    return "%g" % round(v, 3)


def cut(r, i, j):
    """What of a rectangle lies in square (i, j), from its middle: (middle x, z, size x, z), or None."""
    cx, cz = i * 100.0, j * 100.0
    x0, x1, z0, z1 = max(r[0], cx - 50), min(r[2], cx + 50), max(r[1], cz - 50), min(r[3], cz + 50)
    return None if x1 - x0 < 0.05 or z1 - z0 < 0.05 else ((x0 + x1) / 2 - cx, (z0 + z1) / 2 - cz, x1 - x0, z1 - z0)


def scene(i, j):
    import json
    import math
    name = "oxgate_riverside_%d_%d" % (-i, j)
    cx, cz = i * 100.0, j * 100.0
    here = lambda x, z: cx - 50 <= x < cx + 50 and cz - 50 <= z < cz + 50
    clear = [[c[0] - cx, c[1] - cz, c[2] - cx, c[3] - cz] for c in KEEP if cut(c, i, j)]
    z0, z1 = max(-46.0, NORTH - cz), min(46.0, SOUTH - cz)
    scatter = []
    if i == -82:
        scatter.append(dict(TREES, count=13, area=[WALK + 6 - cx, z0, 49.0, z1], gap=7.5, seed=5, clear=clear))
    else:
        scatter.append(dict(TREES, count=5, area=[-49.0, z0, BACK - 2.5 - cx, z1], gap=8.0, seed=6, clear=clear))
        scatter.append(dict(TREES, count=14, area=[-14.0, z0, 41.0, z1], gap=6.0, seed=7, clear=clear))       # the bank, both sides of the river road
    ents = [{"id": "base:bench", "pos": [x - cx, 0.45, z - cz], "yaw": yaw} for x, z, yaw in BENCHES if here(x, z)]
    more = {"roads": False, "pavement_ring": False, "roadside": False, "street_mix": False, "scatter": scatter, "entities": ents}
    models = [p for p in PIECES if here(p[1], p[2])]
    out = ['[gd_scene format=3]', '', '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]', '[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]']
    out += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (m[0], m[0]) for m in models]
    out += ['', '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("block")', 'title = "Riverside Park, Oxgate"',
            'ground_color = Color(0.33, 0.42, 0.25, 1)', 'more = ' + json.dumps(more),
            'metadata/_about = "Oxgate\'s riverside park, one square of it (docs/towns/oxgate.md, number 7). Written by tools/make_oxgate_riverside.py: do not edit by hand."', '',
            '[node name="Pieces" type="Node3D" parent="."]', '']
    for m, x, z, turn, up, tall in models:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        flat = 'metadata/pad = false' if m in ("jetty", "oxgate_gorge_stair") else 'metadata/pad = "%s"\nmetadata/height = %s' % (m, f(tall))
        out += ['[node name="%s" parent="Pieces" instance=ExtResource("%s")]' % (m, m),
                'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)' % (f(c), f(s), f(-s), f(c), f(x - cx), f(up), f(z - cz)), flat, '']
    out += ['[node name="Paving" type="Node3D" parent="."]', '']
    for n, r in enumerate(PAINT):
        q = cut(r, i, j)
        if q:
            out += ['[node name="P%d" type="Node3D" parent="Paving"]' % n, 'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, 0, %s)' % (f(q[0]), f(q[1])),
                    'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (f(q[2]), f(q[3])), 'color = ' + r[4], '']
    out += ['[node name="Lamps" type="Node3D" parent="."]', '']
    for n, (x, z, turn) in enumerate(LAMPS):
        if here(x, z):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            out += ['[node name="L%d" type="Node3D" parent="Lamps"]' % n,
                    'transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, 0, %s)' % (f(c), f(s), f(-s), f(c), f(x - cx), f(z - cz)), 'script = ExtResource("lamp")', '']
    return name, "\n".join(out)


def cells():
    """The map's cells for the park (tools/make_region.py)."""
    return [{"at": [i, j], "block": "base:oxgate_riverside_%d_%d" % (-i, j)} for i, j in SQUARES]


def main():
    ok = True
    for i, j in SQUARES:
        name, text = scene(i, j)
        paints = text.count('id="paint"') and text.count('ExtResource("paint")')
        if paints > 40:
            ok = False
            print("  %s: %d paints, 40 at most" % (name, paints))
        with open(os.path.join(OUT, name + ".tscn"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    flat = (G.SHORE, G.RIM[1] - G.FACE)                     # the level ground, west to east
    for m, x, z, *_ in PIECES[:2]:
        if not flat[0] + 8 < x < flat[1] - 8:
            ok = False
            print("  %s is not on the level ground" % m)
    print("RIVERSIDE: %s (%d squares, %.0f m along the water, level ground %.0f m wide, %d benches, %d lamps)" % (
        "PASS" if ok else "FAIL", len(SQUARES), SOUTH - NORTH, flat[1] - flat[0], len(BENCHES), len(LAMPS)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
