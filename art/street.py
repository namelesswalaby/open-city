"""Things that stand along the streets: three trees and two lamp posts.

Run with:  python art/build.py street
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Every one of these is drawn hundreds of times, so they are kept to a few dozen triangles
and one part each. Trees are built at a nominal height and scaled by the game to the
height each one is given, so only the proportions matter here.

Roles: "bark", "leaves" (the game tints these per tree), "leaves_dark" (the underside,
tinted the same but darker), "metal", "lamp" (the lens; the game makes it glow at night).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "bark": oc.mat("bark", "#5b4632"),
        "leaves": oc.mat("leaves", "#4a7a40"),
        "dark": oc.mat("leaves_dark", "#35592f"),
        "metal": oc.mat("metal", "#3b3d40", rough=0.6),
        "lamp": oc.mat("lamp", "#e6e0cc", rough=0.4),
    }


def done(name, part, notes, size=None):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, size or record["size_m"])


# --- A broadleaf tree: the ordinary street and garden tree. 8 m. ---
m = start()
t = oc.Part("tree_oak")
# Trunk: five sides, flared at the foot, leaning a touch, running up into the crown.
t.lathe((0, 0), [(-0.4, 0.42), (0.5, 0.27), (3.4, 0.19)], 5, m["bark"], turn=18, lean=(0.03, 0.015))
# Crown: a lumpy ball with a darker underside. Each ring is turned and the whole thing is
# squashed a little one way, so no two sides have the same outline.
t.lathe((0.1, 0.0), [(2.5, 0.0), (3.1, 2.0), (4.5, 2.75), (6.2, 2.3), (7.4, 1.25), (8.0, 0.0)], 6,
        [m["dark"], m["dark"], m["leaves"], m["leaves"], m["leaves"]], turn=24, lean=(0.03, -0.02), squash=(1.0, 0.88))
# A second, smaller clump low on one side breaks the ball shape.
t.lathe((-1.5, 0.9), [(2.9, 0.0), (3.5, 1.25), (4.6, 1.45), (5.5, 0.0)], 5,
        [m["dark"], m["leaves"], m["leaves"]], turn=30)
done("tree_oak", t, "Broadleaf street tree. One part: 5-sided trunk, 6-sided crown with a dark underside, one side clump.")

# --- A conifer: three skirts of needles, each over the one below. 10 m. ---
m = start()
t = oc.Part("tree_pine")
t.lathe((0, 0), [(-0.4, 0.26), (0.6, 0.17), (4.0, 0.10)], 5, m["bark"], turn=18)
# Each skirt: a point underneath (so there is a dark underside to see from the ground),
# out to its rim, then up to a point that hides inside the next skirt.
for n, (low, rim, top, radius) in enumerate([(1.4, 2.0, 5.2, 2.3), (3.7, 4.4, 7.6, 1.75), (6.2, 6.8, 10.0, 1.2)]):
    t.lathe((0, 0), [(low, 0.12), (rim, radius), (top, 0.0)], 6, [m["dark"], m["leaves"]], turn=30 + n * 17)
done("tree_pine", t, "Conifer. One part: trunk and three 6-sided skirts, dark underneath.")

# --- A tall narrow tree for rows along field edges and avenues. 11 m. ---
m = start()
t = oc.Part("tree_poplar")
t.lathe((0, 0), [(-0.4, 0.24), (0.5, 0.15), (2.2, 0.12)], 5, m["bark"], turn=18)
t.lathe((0, 0), [(1.3, 0.0), (2.4, 0.85), (5.0, 1.2), (8.2, 0.95), (10.2, 0.45), (11.0, 0.0)], 5,
        [m["dark"], m["dark"], m["leaves"], m["leaves"], m["leaves"]], turn=22, lean=(0.012, 0.0))
done("tree_poplar", t, "Tall narrow tree. One part: trunk and a 5-sided spindle crown.")

# --- A street lamp: a post on the pavement with an arm reaching out over the road. ---
# The arm points to the model's front (-Y here, +Z in the game); the game turns it to the road.
m = start()
p = oc.Part("lamp_post")
# Everything is a little stouter than a real one: at the game's coarse picture a true
# 10 cm pole breaks up into dots a block away.
p.prism((0, 0, -0.3, 0.38, 0.38), (0, 0, 0.8, 0.30, 0.30), m["metal"])                  # base box, sunk a little for slopes
p.prism((0, 0, 0.8, 0.30, 0.30), (0, 0, 0.98, 0.20, 0.20), m["metal"])                  # its sloped cap
p.lathe((0, 0), [(0.98, 0.10), (5.5, 0.07)], 5, m["metal"])                              # the pole
p.prism((0, -0.02, 5.40, 0.13, 0.16), (0, -1.2, 5.93, 0.11, 0.13), m["metal"])          # the arm, rising as it reaches out
p.prism((0, -1.6, 5.93, 0.36, 0.96), (0, -1.6, 6.03, 0.26, 0.80), m["metal"])           # the head's cover...
p.prism((0, -1.6, 5.77, 0.24, 0.74), (0, -1.6, 5.93, 0.34, 0.92), m["lamp"])            # ...and the lens bowl under it, seen from the side as a bright strip
done("lamp_post", p, "Street lamp, 6 m, arm 2 m to the front. The bowl under the head is the 'lamp' role; the game hangs the light just under its middle.")

# --- A lot lamp: a shorter post with a lantern on top, for parks, yards and car parks. ---
m = start()
p = oc.Part("lamp_lot")
p.prism((0, 0, -0.3, 0.32, 0.32), (0, 0, 0.55, 0.26, 0.26), m["metal"])
p.lathe((0, 0), [(0.55, 0.085), (3.5, 0.06)], 5, m["metal"])
p.prism((0, 0, 3.5, 0.13, 0.13), (0, 0, 3.62, 0.38, 0.38), m["metal"])                  # the cup under the lantern
p.prism((0, 0, 3.62, 0.34, 0.34), (0, 0, 4.04, 0.48, 0.48), m["lamp"])                  # the lantern: glass all round
p.prism((0, 0, 4.04, 0.60, 0.60), (0, 0, 4.22, 0.12, 0.12), m["metal"])                 # its hat
done("lamp_lot", p, "Lot lamp, 4.2 m, lantern on top (the 'lamp' role), the same from every side. The game hangs the light just under the lantern's middle.")
