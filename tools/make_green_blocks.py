"""Writes the block scenes of the plat's greens (Windows 15, part 8's sixth; the Circle made a park, the PC's item 285):

  avenue_square.tscn    a square an avenue crosses corner to corner: lawn, and trees in rows
                        along the avenue, clear of it. Drawn with the avenue from the north-west
                        corner to the south-east one (turn 0 or 2); turn 1 or 3 puts it on the
                        other diagonal.
  circle_green.tscn     a quarter of the Circle: the circle's middle on the square's south-east
                        corner (turn 0). Inside the circle road, a quarter of the park (walaby,
                        2026-12-08: "put a fountain in the middle and turn it into a park, then put
                        shops all around and make the circle one way traffic with parking on both
                        sides"): a paved square round the fountain, a path from where the avenue
                        meets the circle and half of each path from where the axes meet it, lawns,
                        a ring of trees clear of the paths, benches beside the paths. Outside the
                        circle road, facing it across the shop side's bays, two stone fronts with
                        shops behind their arcades (art/old_city.py's city_fronts_36), one either
                        side of the avenue. "roads": false, so the city lays no street along the
                        sides the four quarters share.
  circle_monument.tscn  the same quarter with the fountain (art/fountain.py) on that corner, the
                        circle's middle, its water drawn by a shader and its jets by particles.
                        (The name is kept from the gold-topped column it replaced, so the map and
                        the checks that name the block still find it.)

What the Mac's item 286 reads (people in the park, cars in the bays): each quarter's `more.park`,
in the block's own metres (turn 0, before the city turns the block): "benches" [[x, z, facing
degrees], ...] (also standing as base:bench things), "fountain" [x, z, rim radius, rim height]
(the rim is a seat all round), "paths" [[x0, z0, x1, z1], ...] (the paint rectangles of the paths).
The bays are the circle way's own, in mods/base/maps/region.json ("parking" and "bays", written by
tools/make_region.py). tools/check_circle.py holds both to their rules.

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
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else os.path.join(HERE, "..", "mods", "base", "blocks")

LAWN = "#4f7a45"
INNER = 38.5                    # trees stay this far from the middle each way (the pavement's back line is 38.95)
AVENUE_ROWS = [16.0, 25.0, 34.0]   # metres from the avenue's middle line, each side (its pavement ends 10.8 m out)
AVENUE_EVERY = 9.0              # metres between trees along a row
CIRCLE_R = 62.0                 # the circle's middle line, from its middle (tools/make_region.py)
CIRCLE_HALF = 2 * 3.5 / 2 + 2.4     # its two lanes and a parking lane each side (tools/make_region.py CIRCLE_PARKING)
EDGE_OUT = 0.5 + 0.3 + 3.0      # its shoulder, kerb and pavement (mods/base/ways/ways_look.json, "avenue")
ISLAND_EDGE = CIRCLE_R - CIRCLE_HALF - EDGE_OUT      # the island's lawn begins inside this (52.3 m)
OUTER_EDGE = CIRCLE_R + CIRCLE_HALF + EDGE_OUT       # the shop side's pavement ends here (71.7 m)
AVENUE_HALF = 4 * 3.5 / 2 + EDGE_OUT                 # an avenue's paved half (10.8 m)
AXIS_HALF = 2 * 3.5 / 2 + EDGE_OUT                   # an axis way's (7.3 m)
ISLAND_RING = 44.0              # a ring of trees on the island
ISLAND_EVERY = 15.0             # degrees between them
LAWN_RING = 30.0                # and an inner ring, on the lawns between the paths
LAWN_EVERY = 22.5
# (Item 269, walaby's photo of the Circle's Green: the trees read very dark and their crowns met
# and clipped into each other. Lighter leaves, and a little shorter, so a crown's 6 to 7 m keeps
# clear of the next at these spacings.)
TREE = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [6.5, 8.5]}
TREE_CLEAR = 4.0                # a tree's trunk stays this far from a path's edge (its crown leans over it)

# The park (item 285), in the quarter's metres: the circle's middle M on its south-east corner.
M = (50.0, 50.0)
PATH_COLOUR = "#b3ab9b"         # the quarry stone's gravel and flags
PLAZA = 12.0                    # the paved square round the fountain: 24 m across, a quarter in each block
PATH_W = 3.0                    # the paths' width
STREET_PAVE = (39.0, 43.0)      # the street sides' pavement, from the block's middle (core/square.gd: its back line to the kerb)
PAVEMENT = "#8d8d88"            # its colour (the map's pavement_color)
DIAG_STEP = 1.0               # the avenue's path is laid as overlapping squares along the diagonal (paint lies square to the block)
DIAG_SIDE = PATH_W / math.sqrt(2) + DIAG_STEP * 0.5   # each square's side: the path is PATH_W across the diagonal
BENCHES_DIAG = [20.0, 30.0]     # metres out from the middle along the avenue's path, a bench each side
BENCH_BACK = PATH_W / 2 + 0.9   # a bench's middle from the path's middle line
FOUNTAIN = {"model": "fountain", "rim_r": 7.0, "rim_h": 0.48, "water": 0.36, "top": 4.5,
            "bowls": [(2.3, 2.05), (3.6, 0.88)]}   # art/fountain.py's numbers: (water height, radius) in each bowl
WATER_BY_SHADER = False         # the rippling shader below; False: a plain glassy material (see WATER_SHADER's note)
WATER_COLOURS = ("#1d3940", "#4f7a80")             # deep and light, the shader's two
# The shop fronts facing the circle: (angle from the middle, degrees; 180 west, 270 north), the
# front face FRONT_R m out, the model's front (+z) to the middle. Two a quarter, one each side of the avenue (225).
FRONTS = [(201.0, "city_fronts_36", "old"), (249.0, "city_fronts_36", "new")]
FRONT_R = 72.5
FRONT_SIZE = (36.3, 14.8, 17.0)    # art/data/city_fronts_36_*.json: across, deep, high
STREET_BACK = 38.95             # the pavement's back line round the block's two street sides (north and west)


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


def polar(r, a):
    return (M[0] + r * math.cos(math.radians(a)), M[1] + r * math.sin(math.radians(a)))


def park_paths():
    """The paths' paint rectangles [x0, z0, x1, z1]: the plaza's quarter, half of each axis path, the avenue's path."""
    out = [[M[0] - PLAZA, M[1] - PLAZA, M[0], M[1]]]
    reach = ISLAND_EDGE + 1.0          # under the island's pavement by a metre, so no lawn shows between
    out.append([M[0] - PATH_W / 2, M[1] - reach, M[0], M[1] - PLAZA])     # the north axis's path (the east edge), its west half
    out.append([M[0] - reach, M[1] - PATH_W / 2, M[0] - PLAZA, M[1]])     # the west axis's, its north half
    t = PLAZA - DIAG_SIDE / 2
    end = (ISLAND_EDGE + 1.0) / math.sqrt(2)
    while t <= end:
        h = DIAG_SIDE / 2
        out.append([M[0] - t - h, M[1] - t - h, M[0] - t + h, M[1] - t + h])
        t += DIAG_STEP
    return [[round(v, 3) for v in r] for r in out]


def path_lines():
    """The paths' middle lines, for keeping trees and benches off them: (a, b, half width)."""
    reach = ISLAND_EDGE + 1.0
    return [((M[0], M[1] - PLAZA), (M[0], M[1] - reach), PATH_W / 2),
            ((M[0] - PLAZA, M[1]), (M[0] - reach, M[1]), PATH_W / 2),
            (polar(PLAZA * math.sqrt(2), 225.0), polar(reach, 225.0), PATH_W / 2)]


def seg_dist(p, a, b):
    ax, az, bx, bz = a[0], a[1], b[0], b[1]
    dx, dz = bx - ax, bz - az
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(p[0] - ax - t * dx, p[1] - az - t * dz)


def off_paths(p, clear):
    if p[0] > M[0] - PLAZA - clear and p[1] > M[1] - PLAZA - clear:
        return False
    return all(seg_dist(p, a, b) >= h + clear for a, b, h in path_lines())


def fronts():
    """The shop fronts: [(node, model, wear, x, z, front direction (dx, dz), its four corners)]."""
    out = []
    for n, (a, model, wear) in enumerate(FRONTS):
        x, z = polar(FRONT_R, a)
        d = (-math.cos(math.radians(a)), -math.sin(math.radians(a)))      # its front, towards the middle
        r = (d[1], -d[0])                                                  # its +x
        w, deep = FRONT_SIZE[0] / 2, FRONT_SIZE[1]
        corners = [(x + r[0] * s * w - d[0] * k, z + r[1] * s * w - d[1] * k) for s in (-1, 1) for k in (0.0, deep)]
        out.append(("Front%d" % (n + 1), model, wear, x, z, d, corners))
    return out


def front_faults():
    """Where a front would stand on a way, its pavement or the street's: none, or the reasons."""
    faults = []
    for node, _, _, _, _, _, corners in fronts():
        for c in corners:
            dx, dz = c[0] - M[0], c[1] - M[1]
            if math.hypot(dx, dz) < OUTER_EDGE + 0.3:
                faults.append("%s: a corner %.1f m from the middle, on the circle's pavement (%.1f)" % (node, math.hypot(dx, dz), OUTER_EDGE))
            if abs(-dx + dz) / math.sqrt(2) < AVENUE_HALF + 1.0:
                faults.append("%s: a corner %.1f m from the avenue's middle line (its paving %.1f)" % (node, abs(-dx + dz) / math.sqrt(2), AVENUE_HALF))
            if min(abs(dx), abs(dz)) < AXIS_HALF + 1.0:
                faults.append("%s: a corner %.1f m from an axis way's middle line (its paving %.1f)" % (node, min(abs(dx), abs(dz)), AXIS_HALF))
            if c[0] < -STREET_BACK or c[1] < -STREET_BACK:
                faults.append("%s: a corner at (%.1f, %.1f), past the street's pavement" % (node, c[0], c[1]))
    return faults


def in_front(p, clear):
    """Is a place within `clear` m of a shop front's ground (its footprint and the pavement before it)?"""
    for _, _, _, x, z, d, corners in fronts():
        r = (d[1], -d[0])
        u = (p[0] - x) * r[0] + (p[1] - z) * r[1]
        v = -((p[0] - x) * d[0] + (p[1] - z) * d[1])        # metres behind the front face
        if abs(u) <= FRONT_SIZE[0] / 2 + clear and -clear - 3.0 <= v <= FRONT_SIZE[1] + clear:
            return True
    return False


def circle_trees():
    out = []
    for r, every in ((ISLAND_RING, ISLAND_EVERY), (LAWN_RING, LAWN_EVERY)):
        a = 180.0 + every * 0.5
        while a < 270.0:
            p = polar(r, a)
            if p[0] >= -INNER and p[1] >= -INNER and off_paths(p, TREE_CLEAR):
                out.append(tree(p[0], p[1], len(out) + 1))
            a += every
    # Behind and beside the fronts, on what is left of the outer lawn: a tree wherever one fits.
    for r in (80.0, 92.0):
        a = 180.0 + 5.0
        while a < 270.0:
            p = polar(r, a)
            clear = min(abs(a - b) for b in (180.0, 225.0, 270.0)) >= math.degrees((AVENUE_HALF + 4.0) / r)
            if p[0] >= -INNER and p[1] >= -INNER and clear and not in_front(p, 3.5):
                out.append(tree(p[0], p[1], len(out) + 1))
            a += 5.0
    return out


def benches():
    """[x, z, facing degrees] (the bench's front, +z, turned to face that way: 0 south, 90 east)."""
    out = []
    u = (-math.sqrt(0.5), -math.sqrt(0.5))       # out along the avenue's path
    n = (math.sqrt(0.5), -math.sqrt(0.5))        # across it
    for t in BENCHES_DIAG:
        for side in (1, -1):
            x = M[0] + u[0] * t + n[0] * side * BENCH_BACK
            z = M[1] + u[1] * t + n[1] * side * BENCH_BACK
            face = (-n[0] * side, -n[1] * side)   # towards the path
            out.append([round(x, 2), round(z, 2), round(math.degrees(math.atan2(face[0], face[1])), 1)])
    # two on the lawn at the plaza's edge, looking at the fountain
    for x, z in ((M[0] - PLAZA - 0.9, M[1] - 6.0), (M[0] - 6.0, M[1] - PLAZA - 0.9)):
        face = (M[0] - x, M[1] - z)
        out.append([round(x, 2), round(z, 2), round(math.degrees(math.atan2(face[0], face[1])), 1)])
    return out


def value(v):
    """A value in Godot's text form."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v) if isinstance(v, int) else ("%g" % v if "e" not in "%g" % v else repr(v))
    if isinstance(v, str):
        return '"%s"' % v
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join('"%s": %s' % (k, value(x)) for k, x in v.items()) + "}"
    raise TypeError(v)


def colour(hexs, a=1.0):
    h = hexs.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return "Color(%.4f, %.4f, %.4f, %g)" % (r, g, b, a)


def facing(d, x, y, z):
    """A Transform3D (rows, as Godot writes it) turning a model's front (+z) to the level direction d."""
    dx, dz = d
    return "Transform3D(%.5f, 0, %.5f, 0, 1, 0, %.5f, 0, %.5f, %.3f, %.3f, %.3f)" % (dz, dx, -dx, dz, x, y, z)


WATER_SHADER = """shader_type spatial;
render_mode blend_mix, cull_disabled;
uniform vec4 deep : source_color = %s;
uniform vec4 light : source_color = %s;
varying vec3 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float wave(vec2 p, float t) { return sin(p.x * 3.1 + t * 1.7) * sin(p.y * 2.7 - t * 1.3) + 0.5 * sin((p.x + p.y) * 5.3 + t * 2.9); }
void fragment() {
	vec2 p = world.xz;
	float w = wave(p, TIME);
	float e = 0.05;
	float wx = wave(p + vec2(e, 0.0), TIME) - w;
	float wz = wave(p + vec2(0.0, e), TIME) - w;
	ALBEDO = mix(deep.rgb, light.rgb, clamp(0.5 + 0.22 * w, 0.0, 1.0));
	ALPHA = deep.a;
	ROUGHNESS = 1.0;      // (glossier, even at 0.5, it mirrored the bright sky at a walker's eye height and read as a white plate: Windows 170's pictures)
	SPECULAR = 0.0;
	NORMAL_MAP = normalize(vec3(0.5 - wx * 1.6, 0.5 - wz * 1.6, 1.0));
}
""" % (colour(WATER_COLOURS[0], 0.93).replace("Color", "vec4"), colour(WATER_COLOURS[1], 0.93).replace("Color", "vec4"))


def scene(name, title, more, fountain=False):
    subs, nodes, ext = [], [], []
    park = "park" in more
    if park:
        ext.append('[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]')
        ext.append('[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]')
    for model in sorted({"%s_%s" % (m, w) for _, m, w, _, _, _, _ in fronts()}) if park else []:
        ext.append('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (model, model))
    if fountain:
        ext.append('[ext_resource type="PackedScene" path="res://mods/base/models/fountain.glb" id="fountain"]')
        if WATER_BY_SHADER:
            subs.append('[sub_resource type="Shader" id="water_shader"]\ncode = "%s"\n' % WATER_SHADER.replace('"', '\\"'))
            subs.append('[sub_resource type="ShaderMaterial" id="water_mat"]\nshader = SubResource("water_shader")\n')
        else:
            subs.append('[sub_resource type="StandardMaterial3D" id="water_mat"]\ntransparency = 1\nalbedo_color = %s\nroughness = 0.25\nmetallic_specular = 0.3\n' % colour(WATER_COLOURS[0], 0.9))
        waters = [(FOUNTAIN["water"], FOUNTAIN["rim_r"] - 0.62)] + FOUNTAIN["bowls"]
        for n, (y, r) in enumerate(waters):
            subs.append('[sub_resource type="CylinderMesh" id="water%d"]\nmaterial = SubResource("water_mat")\ntop_radius = %g\nbottom_radius = %g\nheight = 0.02\nradial_segments = 40\nrings = 1\n' % (n, r, r))
        # The jets: one up from the finial into the top bowl, and the bowls' rims spilling over.
        subs.append('[sub_resource type="StandardMaterial3D" id="drop_mat"]\ntransparency = 1\nshading_mode = 0\nalbedo_color = Color(0.82, 0.9, 0.95, 0.5)\nbillboard_mode = 3\n')
        subs.append('[sub_resource type="QuadMesh" id="drop"]\nmaterial = SubResource("drop_mat")\nsize = Vector2(0.08, 0.2)\n')
        # (item 306) The jets are CPUParticles3D, not GPUParticles3D: a ParticleProcessMaterial makes a
        # shader of its own at run time, and the Mac's load check found one shader leaked at exit from the
        # day these jets came in (Windows 170). CPU particles draw the same drops with no process shader.
        # (They have no radial velocity: radial_accel 0.8-1.4 over the spill's 0.75 s moves a drop
        # 0.2-0.4 m out, as the old radial_velocity 0.25-0.45 did.)
        f = FOUNTAIN
        nodes.append('[node name="Fountain" type="Node3D" parent="."]\n')
        nodes.append('[node name="Stone" parent="Fountain" instance=ExtResource("fountain")]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, 0, %g)\nmetadata/pad = "fountain"\nmetadata/height = %g\n' % (M[0], M[1], f["top"]))
        for n, (y, r) in enumerate(waters):
            nodes.append('[node name="Water%d" type="MeshInstance3D" parent="Fountain"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, %g, %g)\nmesh = SubResource("water%d")\ncast_shadow = 0\nmetadata/pad = false\n' % (n, M[0], y, M[1], n))
        nodes.append('[node name="Jet" type="CPUParticles3D" parent="Fountain"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, %g, %g)\ncast_shadow = 0\namount = 160\nlifetime = 1.2\nmesh = SubResource("drop")\ndirection = Vector3(0, 1, 0)\nspread = 16.0\ngravity = Vector3(0, -9.8, 0)\ninitial_velocity_min = 2.4\ninitial_velocity_max = 3.2\nscale_amount_min = 0.7\nscale_amount_max = 1.3\nmetadata/pad = false\n' % (M[0], f["top"], M[1]))
        for n, (y, r) in enumerate(FOUNTAIN["bowls"]):
            nodes.append('[node name="Spill%d" type="CPUParticles3D" parent="Fountain"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, %g, %g)\ncast_shadow = 0\namount = %d\nlifetime = 0.75\nmesh = SubResource("drop")\nemission_shape = 6\nemission_ring_axis = Vector3(0, 1, 0)\nemission_ring_height = 0.02\nemission_ring_radius = %g\nemission_ring_inner_radius = %g\nspread = 0.0\ninitial_velocity_min = 0.0\ninitial_velocity_max = 0.0\ngravity = Vector3(0, -9.8, 0)\nradial_accel_min = 0.8\nradial_accel_max = 1.4\nscale_amount_min = 0.8\nscale_amount_max = 1.4\nmetadata/pad = false\n' % (n, M[0], y + 0.1, M[1], 260 if n == 0 else 120, r + 0.2, r + 0.1))
    head = '[gd_scene load_steps=%d format=3]\n\n[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]\n%s\n\n' % (2 + len(ext) + len(subs), "\n".join(ext))
    text = head + "\n".join(subs) + ("\n" if subs else "")
    text += '[node name="%s" type="Node3D"]\nscript = ExtResource("block")\ntitle = "%s"\nground_color = %s\nmore = %s\nmetadata/_about = "Written by tools/make_green_blocks.py: do not edit by hand."\n' % (name, title, colour(LAWN), value(more))
    text += "\n" + "\n".join(nodes)
    if not park:
        with open(os.path.join(OUT, name + ".tscn"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return os.path.join(OUT, name + ".tscn"), len(more.get("scatter", []))
    # The shop fronts facing the circle.
    text += '\n[node name="Buildings" type="Node3D" parent="."]\n'
    for node, model, wear, x, z, d, _ in fronts():
        text += '\n[node name="%s" parent="Buildings" instance=ExtResource("%s_%s")]\ntransform = %s\nmetadata/pad = "%s"\nmetadata/height = %g\n' % (node, model, wear, facing(d, x, 0, z), node.lower(), FRONT_SIZE[2])
        text += '\n[node name="NightGlass" type="Node3D" parent="Buildings/%s"]\nscript = ExtResource("night_glass")\ntarget = NodePath("..")\nrole = "dark"\nshare = 0.35\nby_world = true\n' % node
    text += '\n[node name="Things" type="Node3D" parent="."]\n'
    for n, (x, z, face) in enumerate(more["park"]["benches"]):
        d = (math.sin(math.radians(face)), math.cos(math.radians(face)))
        text += '\n[node name="Bench%d" type="Node3D" parent="Things"]\ntransform = %s\nscript = ExtResource("spawn")\nthing = "base:bench"\n' % (n + 1, facing(d, x, 0.4, z))
    path = os.path.join(OUT, name + ".tscn")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path, len(more.get("scatter", []))


def park_more():
    paths = park_paths()
    # The lawn and the paths reach the block's very edge ("paint_reach": the ground's own pavement
    # ring would otherwise cut the park along the two sides it shares with the next quarters, and
    # hide the paved square round the fountain); the pavement is painted back along the two street sides.
    lo, hi = STREET_PAVE
    along = 50.0 - (-hi)                # from the west street's kerb to the block's east edge (93 m)
    strips = [{"pos": [(50.0 - hi) / 2, 0, -(lo + hi) / 2], "size": [along, 0, hi - lo], "color": PAVEMENT},       # the north street's
              {"pos": [-(lo + hi) / 2, 0, (50.0 - hi) / 2], "size": [hi - lo, 0, along], "color": PAVEMENT}]       # the west street's
    return {"roads": False, "ways_through": True, "paint_reach": 50.0, "scatter": circle_trees(),
            "paint": strips + [{"pos": [round((r[0] + r[2]) / 2, 3), 0, round((r[1] + r[3]) / 2, 3)], "size": [round(r[2] - r[0], 3), 0, round(r[3] - r[1], 3)],
                               "color": PATH_COLOUR} for r in paths],
            "park": {"benches": benches(), "fountain": [M[0], M[1], FOUNTAIN["rim_r"], FOUNTAIN["rim_h"]], "paths": paths}}


def main():
    faults = front_faults()
    if faults:
        sys.exit("make_green_blocks: the shop fronts do not fit:\n  " + "\n  ".join(faults))
    if len(park_more()["paint"]) > 40:
        sys.exit("make_green_blocks: %d paint rectangles, the ground draws 40 (core/square.gd MAX_PAINT)" % len(park_more()["paint"]))
    os.makedirs(OUT, exist_ok=True)
    told = []
    told.append(scene("avenue_square", "Avenue Square", {"ways_through": True, "rough": 0.0, "scatter": avenue_trees(), "street_mix": {"fill": 0.3, "kinds": {"base:bench": 2, "base:bin": 1}}}))
    told.append(scene("circle_green", "The Circle's Green", park_more()))
    told.append(scene("circle_monument", "The Circle's Green, the Fountain", park_more(), fountain=True))
    for path, n in told:
        print("%s: %d trees" % (os.path.relpath(path), n))


if __name__ == "__main__":
    main()
