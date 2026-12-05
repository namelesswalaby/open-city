"""The heavy weapons: a power fist, a grenade launcher and the grenade it throws.

Run with:  python art/build.py heavy
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Each is one part. Its zero is where the hand is, its business end points at -Y here, which
is +Z in the game; up is +Z here. Larger than life, like the other weapons, so the shapes
still read when the picture is cut to 240 lines.

The power fist is worn, not held: the hand is inside it. In the game it follows the
forearm ("held_turn" in mods/base/weapons/README.md), so its cuff lies back along the arm
(+Y here) and its knuckles are ahead of the hand.

These are generic shapes: an armoured glove with a ram on its back and a cuff; a fat
single barrel on a short stock with a drum.

Roles: "plate" (the fist's armour), "steel" (knuckles, the ram), "metal" (dark working
parts), "grip", "wood" (the launcher's stock), "dark" (the bore), "band" (the grenade's stripe),
"shell" (the grenade's body).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "plate": oc.mat("plate", "#c79a1e", rough=0.5),
        "steel": oc.mat("steel", "#b9bcc2", rough=0.3),
        "metal": oc.mat("metal", "#2e3035", rough=0.45),
        "grip": oc.mat("grip", "#1a1a1c", rough=0.8),
        "wood": oc.mat("wood", "#6a4528", rough=0.7),
        "dark": oc.mat("dark", "#0c0c0d"),
        "band": oc.mat("band", "#c0392b", rough=0.6),
        "shell": oc.mat("shell", "#4f5a3a", rough=0.6),
    }


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=(("side", 90, 8), ("front", 30, 16)))


# --- Power fist: a blocky armoured hand, four knuckle studs, a ram along its back, a cuff over the forearm. ---
m = start()
p = oc.Part("power_fist")
p.box((0, -0.050, 0.000), (0.170, 0.200, 0.150), m["plate"])                                  # the hand
p.box((0, -0.158, 0.000), (0.180, 0.024, 0.160), m["metal"])                                  # the striking face
for x in (-0.060, -0.020, 0.020, 0.060):
    p.box((x, -0.178, 0.020), (0.030, 0.020, 0.070), m["steel"])                              # knuckle studs
p.box((0.095, -0.020, -0.020), (0.030, 0.090, 0.070), m["plate"])                             # the thumb
p.loft((0.050, -0.065, 0.065, 0.075), (0.330, -0.085, 0.085, 0.095), m["plate"])              # the cuff, flaring back along the arm
p.box((0, 0.335, 0.000), (0.200, 0.014, 0.180), m["metal"])                                   # its rim
p.box((0, 0.060, 0.105), (0.050, 0.300, 0.050), m["steel"])                                   # the ram on the back of the hand
p.box((0, -0.105, 0.105), (0.066, 0.040, 0.066), m["metal"])                                  # ...its head
p.box((0, 0.225, 0.105), (0.070, 0.060, 0.070), m["metal"])                                   # ...and its cylinder
p.box((-0.102, 0.150, 0.000), (0.016, 0.160, 0.050), m["dark"])                               # a hose down the outside
done("power_fist", p, "Power fist, 53 cm. Zero is the hand inside it; the knuckles are at (0, -0.19, 0), the cuff runs back along +Y.")

# --- Grenade launcher: a fat barrel, a drum under it, a pistol grip, a short wooden stock. ---
m = start()
p = oc.Part("grenade_launcher")
p.lathe((0, 0.085), [(0.180, 0.050), (0.490, 0.050), (0.490, 0.058), (0.520, 0.058)], 8, m["metal"])   # barrel, with a ring at the muzzle (made standing)
p.lathe((0, 0.050), [(0.040, 0.082), (0.180, 0.082)], 8, m["grip"])                           # the drum behind it, its top chamber in line with the barrel
p.turn_x(90)                                                                                  # ...both laid along -Y
p.box((0, -0.522, 0.085), (0.060, 0.004, 0.060), m["dark"])                                   # the bore
p.box((0, 0.000, 0.070), (0.060, 0.090, 0.110), m["metal"])                                   # receiver, behind the drum
p.box((0, -0.110, 0.140), (0.030, 0.150, 0.016), m["metal"])                                  # the strap over the drum
p.prism((0, 0.066, -0.100, 0.038, 0.054), (0, 0.034, 0.030, 0.038, 0.062), m["grip"])         # grip, raked back
p.box((0, -0.030, 0.010), (0.012, 0.080, 0.010), m["metal"])                                  # trigger guard
p.loft((0.050, 0.030, 0.105, 0.022), (0.330, -0.060, 0.070, 0.019), m["wood"])                # stock
p.box((0, 0.336, 0.004), (0.042, 0.012, 0.140), m["dark"])                                    # butt pad
p.box((0, -0.300, 0.152), (0.010, 0.016, 0.034), m["dark"])                                   # leaf sight
done("grenade_launcher", p, "Grenade launcher, 86 cm. Zero is the hand on the grip; the muzzle is at (0, -0.52, 0.085).")

# --- Grenade: a stubby shell with a rounded nose and a stripe. Flies nose first (-Y here). ---
m = start()
p = oc.Part("grenade")
p.lathe((0, 0), [(-0.060, 0.034), (-0.020, 0.040), (0.020, 0.040), (0.036, 0.040), (0.070, 0.026), (0.086, 0.0)], 6,
        [m["metal"], m["shell"], m["band"], m["shell"], m["shell"]])
p.turn_x(90)
done("grenade", p, "Grenade, 15 cm. Zero is its middle; the nose is at (0, -0.086, 0).")
