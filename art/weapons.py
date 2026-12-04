"""Things held in the hand: a pistol, a submachine gun and a pump shotgun.

Run with:  python art/build.py weapons
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Each is one part. Its zero is where the hand closes round the grip, so the game only has
to put the model's zero at the hand. The muzzle points at -Y here, which is +Z in the
game; up is +Z here. Sizes are a little larger than life (a pistol 26 cm long, not 20)
so the shapes still read when the picture is cut to 240 lines.

These are generic shapes, not copies of any make: a slide and a grip; a box receiver, a
stick magazine and a wire stock; a long barrel over a tube, with a wooden pump and stock.

Roles: "metal" (the dark working parts), "grip" (what the hand holds on the pistol and
the submachine gun), "wood" (the shotgun's pump and stock), "dark" (the bore, the sights).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "metal": oc.mat("metal", "#2e3035", rough=0.45),
        "grip": oc.mat("grip", "#1a1a1c", rough=0.8),
        "wood": oc.mat("wood", "#6a4528", rough=0.7),
        "dark": oc.mat("dark", "#0c0c0d"),
    }


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=(("side", 90, 8), ("front", 30, 16)))


# --- Pistol: a slide over a frame, a raked grip, a trigger guard, two sights. ---
m = start()
p = oc.Part("pistol")
p.box((0, -0.045, 0.075), (0.040, 0.250, 0.046), m["metal"])                                  # slide
p.box((0, -0.050, 0.040), (0.034, 0.200, 0.026), m["grip"])                                   # frame under it
p.prism((0, 0.062, -0.100, 0.036, 0.058), (0, 0.030, 0.030, 0.036, 0.066), m["grip"])         # grip, raked back
p.box((0, -0.040, 0.004), (0.012, 0.074, 0.010), m["metal"])                                  # trigger guard, bottom
p.box((0, -0.074, 0.016), (0.012, 0.010, 0.030), m["metal"])                                  # ...and front
p.box((0, -0.155, 0.104), (0.010, 0.016, 0.012), m["dark"])                                   # front sight
p.box((0, 0.068, 0.104), (0.026, 0.014, 0.012), m["dark"])                                    # rear sight
p.box((0, -0.171, 0.078), (0.018, 0.004, 0.018), m["dark"])                                   # the bore
done("pistol", p, "Pistol, 26 cm. Zero is the hand on the grip; the muzzle is at -Y (0, -0.17, 0.078).")

# --- Submachine gun: a box receiver, a short barrel, a stick magazine ahead of the grip, a wire stock. ---
m = start()
p = oc.Part("smg")
p.box((0, -0.070, 0.085), (0.052, 0.340, 0.080), m["metal"])                                  # receiver
p.box((0, -0.300, 0.090), (0.026, 0.120, 0.026), m["metal"])                                  # barrel
p.box((0, -0.362, 0.090), (0.034, 0.012, 0.034), m["dark"])                                   # muzzle ring and bore
p.prism((0, -0.125, -0.150, 0.030, 0.046), (0, -0.110, 0.046, 0.030, 0.050), m["grip"])       # magazine
p.prism((0, 0.064, -0.100, 0.038, 0.054), (0, 0.032, 0.046, 0.038, 0.062), m["grip"])         # grip
p.box((0, -0.030, 0.012), (0.012, 0.090, 0.010), m["metal"])                                  # trigger guard
p.box((0, -0.060, 0.133), (0.020, 0.200, 0.016), m["dark"])                                   # sight rail
p.box((0, 0.200, 0.100), (0.016, 0.200, 0.016), m["metal"])                                   # stock, the rod
p.box((0, 0.305, 0.070), (0.030, 0.016, 0.110), m["metal"])                                   # ...and the butt plate
done("smg", p, "Submachine gun, 68 cm with its stock. Zero is the hand on the grip; the muzzle is at (0, -0.37, 0.09).")

# --- Pump shotgun: a long barrel over a tube, a wooden pump on the tube, a wooden stock. ---
m = start()
p = oc.Part("shotgun")
p.box((0, -0.030, 0.070), (0.050, 0.240, 0.076), m["metal"])                                  # receiver
p.box((0, -0.450, 0.092), (0.030, 0.600, 0.030), m["metal"])                                  # barrel
p.box((0, -0.380, 0.056), (0.030, 0.460, 0.030), m["metal"])                                  # the tube under it
p.box((0, -0.340, 0.054), (0.050, 0.170, 0.050), m["wood"])                                   # pump
p.box((0, -0.752, 0.092), (0.020, 0.004, 0.020), m["dark"])                                   # the bore
p.box((0, -0.735, 0.114), (0.008, 0.012, 0.012), m["dark"])                                   # bead sight
p.prism((0, 0.075, -0.050, 0.040, 0.054), (0, 0.055, 0.036, 0.040, 0.066), m["wood"])         # the wrist of the stock, where the hand goes
p.loft((0.090, 0.022, 0.100, 0.021), (0.390, -0.075, 0.062, 0.018), m["wood"])                # stock
p.box((0, 0.396, -0.006), (0.040, 0.012, 0.140), m["dark"])                                   # butt pad
p.box((0, -0.035, 0.022), (0.012, 0.090, 0.010), m["metal"])                                  # trigger guard
done("shotgun", p, "Pump shotgun, 1.15 m. Zero is the hand on the wrist of the stock; the muzzle is at (0, -0.75, 0.092).")
