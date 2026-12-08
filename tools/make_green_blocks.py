"""Writes the block scenes of the plat's greens (Windows 15, part 8's sixth):

  avenue_square.tscn    a square an avenue crosses corner to corner: lawn, and trees in rows
                        along the avenue, clear of it. Drawn with the avenue from the north-west
                        corner to the south-east one (turn 0 or 2); turn 1 or 3 puts it on the
                        other diagonal.
  circle_green.tscn     a quarter of the circle's green: the circle's middle on the square's
                        south-east corner (turn 0), a ring of trees on the island and trees
                        between the circle and the streets. "roads": false, so the city lays no
                        street along the sides the four quarters share (through the island).
  circle_monument.tscn  the same quarter with the monument on that corner, the circle's middle:
                        one of the four squares is this one.

Each tree is a scatter entry of its own, one tree in an area a few centimetres across, so
that the rows are exact and the city's own rules still take out any tree that would stand on
a way, a block's pavement or the water (core/city.gd, scatter_spots, on_way_strip, _taken).

    python tools/make_green_blocks.py [out_dir]       (default mods/base/blocks)

The block's numbers (where rows run, how far apart) are here, at the top: change them and run
this again; do not edit the scenes it writes.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "mods", "base", "blocks")

LAWN = "#4f7a45"
INNER = 38.5                    # trees stay this far from the middle each way (the pavement's back line is 38.95)
AVENUE_ROWS = [16.0, 25.0, 34.0]   # metres from the avenue's middle line, each side (its pavement ends 10.8 m out)
AVENUE_EVERY = 9.0              # metres between trees along a row
CIRCLE_R = 62.0                 # the circle's middle line, from its middle (tools/make_region.py)
ISLAND_RING = 44.0              # a ring of trees on the island (its pavement ends 54.7 m out)
ISLAND_EVERY = 15.0             # degrees between them
OUTER_RING = 80.0               # and a ring between the circle and the streets
OUTER_EVERY = 10.0
# (Item 269, walaby's photo of the Circle's Green: the trees read very dark and their crowns met
# and clipped into each other. Lighter leaves, and a little shorter, so a crown's 6 to 7 m keeps
# clear of the next at these spacings.)
TREE = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [6.5, 8.5]}


def tree(x, z, seed):
    e = {"kind": "tree", "count": 1, "area": [round(x - 0.05, 2), round(z - 0.05, 2), round(x + 0.05, 2), round(z + 0.05, 2)],
         "gap": 1.0, "seed": seed}
    e.update(TREE)
    return e


def inside(x, z):
    return abs(x) <= INNER and abs(z) <= INNER


def avenue_trees():
    out = []
    u = (math.sqrt(0.5), math.sqrt(0.5))          # along the avenue, north-west to south-east
    n = (math.sqrt(0.5), -math.sqrt(0.5))         # across it
    for d in AVENUE_ROWS:
        for side in (1, -1):
            k = -20
            while k <= 20:
                t = k * AVENUE_EVERY + (AVENUE_EVERY * 0.5 if side < 0 else 0.0)    # the two sides staggered
                x = t * u[0] + side * d * n[0]
                z = t * u[1] + side * d * n[1]
                if inside(x, z):
                    out.append(tree(x, z, len(out) + 1))
                k += 1
    return out


def circle_trees():
    out = []
    cx, cz = 50.0, 50.0                            # the circle's middle, on the square's south-east corner
    for r, every in ((ISLAND_RING, ISLAND_EVERY), (OUTER_RING, OUTER_EVERY)):
        a = 180.0 + every * 0.5
        while a < 270.0:
            x = cx + r * math.cos(math.radians(a))
            z = cz + r * math.sin(math.radians(a))
            # streets only on the west and north sides (the other two are shared with the
            # other quarters); off the circle, clear of the axis's way (180, 270 degrees) and the
            # avenue's (225) by their pavements and more
            clear = r < CIRCLE_R or min(abs(a - b) for b in (180.0, 225.0, 270.0)) >= 12.0
            if x >= -INNER and z >= -INNER and clear:
                out.append(tree(x, z, len(out) + 1))
            a += every
    return out


def value(v):
    """A value in Godot's text form."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v) if isinstance(v, int) else ("%g" % v if "e" not in "%g" % v else repr(v))
    if isinstance(v, str):
        return '"%s"' % v
    if isinstance(v, list):
        return "[" + ", ".join(value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join('"%s": %s' % (k, value(x)) for k, x in v.items()) + "}"
    raise TypeError(v)


def colour(hexs):
    h = hexs.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return "Color(%.4f, %.4f, %.4f, 1)" % (r, g, b)


MONUMENT = [        # (name, mesh, size, y of its middle, colour): a stepped plinth and a column, on the corner
    ("Plinth", "BoxMesh", (9.0, 0.8, 9.0), 0.4, "#9a978e"),
    ("Step", "BoxMesh", (6.0, 1.2, 6.0), 1.4, "#a8a59b"),
    ("Column", "CylinderMesh", (1.1, 14.0), 9.0, "#bdb9ae"),
    ("Top", "SphereMesh", (1.6,), 16.6, "#c9a64a"),
]
DOWN = 1.0          # metres the plinth's solid reaches below the ground


def scene(name, title, more, monument=False):
    subs, nodes, solids = [], [], []
    if monument:
        for n, (part, mesh, size, y, col) in enumerate(MONUMENT):
            sid = "m%d" % n
            mat = "mat%d" % n
            subs.append('[sub_resource type="StandardMaterial3D" id="%s"]\nalbedo_color = %s\nroughness = 0.85\n' % (mat, colour(col)))
            if mesh == "BoxMesh":
                body = "size = Vector3(%g, %g, %g)" % size
            elif mesh == "CylinderMesh":
                body = "top_radius = %g\nbottom_radius = %g\nheight = %g" % (size[0] * 0.8, size[0], size[1])
            else:
                body = "radius = %g\nheight = %g" % (size[0], size[0] * 2)
            subs.append('[sub_resource type="%s" id="%s"]\nmaterial = SubResource("%s")\n%s\n' % (mesh, sid, mat, body))
            nodes.append('[node name="%s" type="MeshInstance3D" parent="Monument"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 50, %g, 50)\nmesh = SubResource("%s")\n%s'
                         % (part, y, sid, 'metadata/pad = "monument"\nmetadata/height = 17.5\n' if part == "Plinth" else 'metadata/pad = false\n'))
            # Its solid, shaped to it (item 71: walaby walked and drove through the monument).
            # The plinth's reaches DOWN below the ground, so a slope never shows a gap under it.
            shape_id = "s%d" % n
            if mesh == "BoxMesh":
                shape = "BoxShape3D", "size = Vector3(%g, %g, %g)" % (size[0], size[1] + DOWN * (part == "Plinth"), size[2])
            elif mesh == "CylinderMesh":
                shape = "CylinderShape3D", "height = %g\nradius = %g" % (size[1], size[0])
            else:
                shape = "SphereShape3D", "radius = %g" % size[0]
            solids.append('[sub_resource type="%s" id="%s"]\n%s\n' % (shape[0], shape_id, shape[1]))
            nodes.append('[node name="Solid" type="StaticBody3D" parent="Monument/%s"]\n%s\n[node name="Shape" type="CollisionShape3D" parent="Monument/%s/Solid"]\nshape = SubResource("%s")\n'
                         % (part, "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, %g, 0)\n" % (-DOWN * 0.5) if part == "Plinth" else "", part, shape_id))
    subs += solids
    head = '[gd_scene load_steps=%d format=3]\n\n[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]\n\n' % (2 + len(subs))
    text = head + "\n".join(subs) + ("\n" if subs else "")
    text += '[node name="%s" type="Node3D"]\nscript = ExtResource("block")\ntitle = "%s"\nground_color = %s\nmore = %s\n' % (name, title, colour(LAWN), value(more))
    if monument:
        text += '\n[node name="Monument" type="Node3D" parent="."]\n\n' + "\n".join(nodes)
    path = os.path.join(OUT, name + ".tscn")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path, len(more.get("scatter", []))


def main():
    os.makedirs(OUT, exist_ok=True)
    told = []
    told.append(scene("avenue_square", "Avenue Square", {"ways_through": True, "rough": 0.0, "scatter": avenue_trees(), "street_mix": {"fill": 0.3, "kinds": {"base:bench": 2, "base:bin": 1}}}))
    ring = circle_trees()
    told.append(scene("circle_green", "The Circle's Green", {"roads": False, "ways_through": True, "scatter": ring}))
    told.append(scene("circle_monument", "The Circle's Green, the Monument", {"roads": False, "ways_through": True, "scatter": ring}, monument=True))
    for path, n in told:
        print("%s: %d trees" % (os.path.relpath(path), n))


if __name__ == "__main__":
    main()
