"""Things to hit with: a wooden bat and a knife.

Run with:  python art/build.py melee
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Each is one part. Its zero is where the hand closes round it, and its business end points
at -Y here, which is +Z in the game (the same way a gun's muzzle does); up is +Z here.
In the game these follow the forearm (see "held_turn" in mods/base/weapons/README.md), so
a swing of the arm is a swing of the bat. A little larger than life, like the guns, so
the shapes still read when the picture is cut to 240 lines.

These are generic shapes: a turned club with a knob and a taped handle; a plain
single-edged blade with a crossguard.

Roles: "wood" (the bat), "tape" (its handle; the knife's grip), "steel" (the blade),
"dark" (the crossguard).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "wood": oc.mat("wood", "#b08a58", rough=0.6),
        "tape": oc.mat("tape", "#1c1c1e", rough=0.85),
        "steel": oc.mat("steel", "#c9ccd2", rough=0.25),
        "dark": oc.mat("dark", "#2a2a2e", rough=0.5),
    }


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=(("side", 90, 8), ("front", 30, 16)))


# --- Bat: a knob, a thin taped handle, swelling to the barrel, a rounded end. Turned on eight sides. ---
m = start()
p = oc.Part("bat")
p.lathe((0, 0), [(-0.095, 0.020), (-0.080, 0.026), (-0.066, 0.016), (0.130, 0.016), (0.300, 0.020),
                 (0.520, 0.031), (0.730, 0.034), (0.775, 0.029), (0.790, 0.016)], 8,
        [m["wood"], m["wood"], m["tape"], m["wood"], m["wood"], m["wood"], m["wood"], m["wood"]])
p.turn_x(90)
done("bat", p, "Bat, 89 cm. Zero is the hand on the taped handle; the far end is at (0, -0.79, 0).")

# --- Knife: a grip, a crossguard, a single-edged blade that narrows to a point. ---
m = start()
p = oc.Part("knife")
p.loft((0.062, -0.017, 0.017, 0.012), (-0.050, -0.015, 0.015, 0.011), m["tape"])              # grip (the butt end a little fuller)
p.box((0, -0.056, 0.0), (0.016, 0.012, 0.062), m["dark"])                                     # crossguard
p.loft((-0.062, -0.019, 0.017, 0.0032), (-0.220, -0.015, 0.017, 0.0026), m["steel"])          # blade: the edge is underneath
p.loft((-0.220, -0.015, 0.017, 0.0026), (-0.290, 0.011, 0.017, 0.0008), m["steel"])           # ...sweeping up to the point
done("knife", p, "Knife, 35 cm. Zero is the hand on the grip; the point is at (0, -0.29, 0.014), the edge is underneath.")
