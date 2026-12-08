"""The quarry's machines in its block scenes (P55): the QuarryDrive node of a block, and the
crusher's lever. Used by tools/make_quarry_pit.py (the crane, the bench's conveyor foot) and
tools/make_quarry_works.py (the crusher and the conveyor's head), so both write them alike.

core/blocks/quarry_drive.gd says what a drive moves (the PC's parts, by name: quarry_jib,
quarry_hook, quarry_jaw, quarry_flywheel, quarry_roller, quarry_belt) and what drives it (the
lever of id "quarry" and the working hours "quarry" in mods/base/hours/works.json).
"""

SCRIPTS = [("drive", "res://core/blocks/quarry_drive.gd"), ("sluice", "res://core/blocks/sluice.gd")]
SOUNDS = "res://mods/base/sounds/"
ID = "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)"


def vec(v):
    return "Vector3(%s, %s, %s)" % tuple(float(x) for x in v)


def drive(at, about, crusher=None, belt=None, winch=None):
    """The block's QuarryDrive at `at` (the block's space); each sound is None (silent) or the
    point it plays at when its part is missing (the drive's space)."""
    s = ['[node name="QuarryDrive" type="Node3D" parent="."]',
         "transform = " + ID % tuple(float(x) for x in at),
         'script = ExtResource("drive")',
         'id = "quarry"',
         'hours = "quarry"',
         "reach = 60.0",
         "up_seconds = 6.0",
         "down_seconds = 12.0",
         'crusher_sound = "%s"' % (SOUNDS + "quarry_crusher.wav" if crusher else ""),
         'belt_sound = "%s"' % (SOUNDS + "quarry_belt.wav" if belt else ""),
         'winch_sound = "%s"' % (SOUNDS + "quarry_winch.wav" if winch else "")]
    for name, where in (("crusher_at", crusher), ("belt_at", belt), ("winch_at", winch)):
        if where:
            s.append("%s = %s" % (name, vec(where)))
    s.append('metadata/about = "%s"' % about)
    return "\n".join(s) + "\n"


def lever(at, about):
    """The machines' lever (core/blocks/sluice.gd, id "quarry") at `at` (the block's space)."""
    return "\n".join([
        '[node name="QuarryLever" type="Node3D" parent="."]',
        "transform = " + ID % tuple(float(x) for x in at),
        'script = ExtResource("sluice")',
        'id = "quarry"',
        "reach = 2.0",
        'prompt_on = "The quarry\'s power lever. Press <use> to stop the machines."',
        'prompt_off = "The quarry\'s power lever. Press <use> to start the machines."',
        'told_on = "Power on: the crusher, the belt and the crane run."',
        'told_off = "Power off: the machines run down."',
        'told_waiting = "They wait for the shift to begin."',
        'metadata/about = "%s"' % about]) + "\n"


# ---------------------------------------------------------------------------------------
# The moving parts (the PC's item 73): the models art/quarry_machines.py makes, stood as nodes of
# the names the drive knows. Each part's origin is its pivot (the model's zero).
PART_MODELS = [("jib", "derrick_jib"), ("hook", "derrick_hook"), ("jaw", "crusher_jaw"),
               ("flywheel", "crusher_flywheel"), ("roller", "belt_roller")]


def xf(x_axis, y_axis, at):
    """A tscn transform from a node's x and y axes (unit, at right angles) and its origin."""
    X, Y = x_axis, y_axis
    Z = (X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0])
    return "Transform3D(%s)" % ", ".join("%.5f" % v for v in (X[0], Y[0], Z[0], X[1], Y[1], Z[1], X[2], Y[2], Z[2], at[0], at[1], at[2]))


def part(name, rid, parent, transform, about):
    """One moving part: an instance of a part model, named for the drive."""
    return "\n".join(['[node name="%s" parent="%s" instance=ExtResource("%s")]' % (name, parent, rid),
                      "transform = " + transform,
                      "metadata/pad = false",
                      'metadata/about = "%s"' % about]) + "\n"


def numbered(base, i):
    return base if i == 0 else "%s_%03d" % (base, i)


BELT_SUBS = "\n".join([
    '[sub_resource type="Gradient" id="belt_gradient"]',
    "interpolation_mode = 1",
    "offsets = PackedFloat32Array(0, 0.82)",
    "colors = PackedColorArray(0.15, 0.145, 0.14, 1, 0.45, 0.43, 0.39, 1)",
    "",
    '[sub_resource type="GradientTexture2D" id="belt_texture"]',
    'gradient = SubResource("belt_gradient")',
    "width = 64",
    "height = 4",
    "",
    '[sub_resource type="StandardMaterial3D" id="belt_mat"]',
    'albedo_texture = SubResource("belt_texture")',
    "roughness = 0.9",
    "uv1_scale = Vector3(0.8, 0.8, 0.8)",
    "uv1_triplanar = true"]) + "\n"


def conveyor(parent, a, c, across_half, rest_from, rest_to, rollers, sub_id, about, roller_rid="roller"):
    """A conveyor's moving parts, in its model's space (the belt from a to c, both (x, y) at z 0,
    its across along z): the belt's surface (quarry_belt, its texture laid along the belt's x so the
    drive's uv scroll runs it; drawn from rest_from to rest_to metres along, clear of the drum
    housings) and `rollers` return idlers under it (quarry_roller...). Returns (subs, nodes)."""
    import math
    dx, dy = c[0] - a[0], c[1] - a[1]
    long = math.hypot(dx, dy)
    d = (dx / long, dy / long, 0.0)
    n = (-d[1], d[0], 0.0)                       # the belt's up, square to it
    def on(t, up):
        return (a[0] + d[0] * t + n[0] * up, a[1] + d[1] * t + n[1] * up, 0.0)
    run = rest_to - rest_from
    subs = '[sub_resource type="BoxMesh" id="%s"]\nmaterial = SubResource("belt_mat")\nsize = Vector3(%.3f, 0.012, %.3f)\n' % (sub_id, run, 2 * across_half)
    nodes = ["\n".join(['[node name="quarry_belt" type="MeshInstance3D" parent="%s"]' % parent,
                        "transform = " + xf(d, n, on((rest_from + rest_to) / 2, 0.068)),
                        "metadata/pad = false",
                        'metadata/about = "%s"' % about]) + "\n",
             "\n".join(['[node name="Run" type="MeshInstance3D" parent="%s/quarry_belt"]' % parent,
                        'mesh = SubResource("%s")' % sub_id,
                        'material_override = SubResource("belt_mat")']) + "\n"]
    for i in range(rollers):
        t = rest_from + run * (i + 0.5) / rollers
        nodes.append(part(numbered("quarry_roller", i), roller_rid, parent, xf((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), on(t, -0.35)),
                          "Item 73: a return idler under the belt (art/quarry_machines.py belt_roller), turned about its own x (across the belt) by QuarryDrive."))
    return subs, nodes
