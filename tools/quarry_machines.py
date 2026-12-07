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
        'prompt_on = "The quarry\'s power lever. Press Use to stop the machines."',
        'prompt_off = "The quarry\'s power lever. Press Use to start the machines."',
        'told_on = "Power on: the crusher, the belt and the crane run."',
        'told_off = "Power off: the machines run down."',
        'told_waiting = "They wait for the shift to begin."',
        'metadata/about = "%s"' % about]) + "\n"
