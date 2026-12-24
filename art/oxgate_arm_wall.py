"""The concrete walls of Oxgate's smaller arm of water (job card docs/cards/R04; the ring's final drawing: between the lake and
the first bend the arm runs 0.88 km between two upright walls 40 m apart, 4 m over the water and 4 m under it).

Run with:  python art/build.py oxgate_arm_wall
Writes mods/base/models/<name>.glb and art/data/<name>.json for each of:

  oxgate_arm_wall          25 m of wall: five cast bays, a tide line, a coping 3.5 m deep that a person walks on.
  oxgate_arm_wall_end_r    the last 25 m, its top falling toward +X from the coping to a metre and a half over the water, where
                           the natural bank takes over.
  oxgate_arm_wall_end_l    the same, falling toward -X.
  oxgate_arm_wall_stair    a flight against the wall, 2 m wide: from 1.7 m under the water to the coping, a swimmer's way out.

X runs along the wall, the origin is on its face at the water's level, the face looks to -Y here (+Z in the game) and the ground
stands behind it. The ground behind is cut 1 m back from the face (tools/make_oxgate_arm.py), so the coping covers the gap. The
solids are in the block scenes that tool writes. Roles: "concrete", "concrete_wet" (up to the tide line), "joint", "coping".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

LENGTH = 25.0         # one piece, end to end
BAY = 5.0             # a cast bay
FOOT = -4.7           # sunk under the bed (-4)
TOP = 4.1             # the coping's top over the water
THICK = 0.7           # the wall under the coping
COPING = (0.12, 3.5, 0.28)      # how far it stands out over the face, how far back it reaches, how thick it is
TIDE = 0.45           # wet up to here
END_LOW = 1.5         # the end piece's top where it stops
STAIR = {"wide": 2.0, "low": -1.7, "run": 0.3, "steps": 31, "landing": 2.0}


def start():
    oc.reset()
    return {
        "concrete": oc.mat("concrete", "#9b9890", rough=0.95),
        "concrete_wet": oc.mat("concrete_wet", "#6a6a62", rough=0.7),
        "joint": oc.mat("joint", "#4e4d48", rough=1.0),
        "coping": oc.mat("coping", "#aaa79e", rough=0.95),
    }


def slab(p, x0, x1, y0, y1, low, high0, high1, material):
    """A block from x0 to x1 whose foot is at `low` (a pair: at x0 and at x1) and whose top runs from high0 at x0 to high1 at x1."""
    l0, l1 = low if isinstance(low, tuple) else (low, low)
    b = [p._v(x0, y0, l0), p._v(x1, y0, l1), p._v(x1, y1, l1), p._v(x0, y1, l0)]
    t = [p._v(x0, y0, high0), p._v(x1, y0, high1), p._v(x1, y1, high1), p._v(x0, y1, high0)]
    for verts in ((b[3], b[2], b[1], b[0]), tuple(t), (b[0], b[1], t[1], t[0]), (b[1], b[2], t[2], t[1]), (b[2], b[3], t[3], t[2]), (b[3], b[0], t[0], t[3])):
        f = p.bm.faces.new(verts)
        f.material_index = p._slot(material)
        f.smooth = False


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=(("front", 25, 12), ("back", 205, 12)))


def wall(p, m, top):
    """The wall along X, its coping's top at top(x)."""
    out, back, thick = COPING
    n = int(round(LENGTH / BAY))
    slab(p, -LENGTH / 2, LENGTH / 2, 0.05, THICK, FOOT, top(-LENGTH / 2) - 0.05, top(LENGTH / 2) - 0.05, m["joint"])
    for k in range(n):
        a, b = -LENGTH / 2 + k * BAY, -LENGTH / 2 + (k + 1) * BAY
        slab(p, a + 0.02, b - 0.02, 0.0, 0.3, FOOT, TIDE, TIDE, m["concrete_wet"])
        slab(p, a + 0.02, b - 0.02, 0.0, 0.3, TIDE, top(a) - thick, top(b) - thick, m["concrete"])
        slab(p, a + 0.01, b - 0.01, -out, back, (top(a) - thick, top(b) - thick), top(a), top(b), m["coping"])


m = start()
p = oc.Part("oxgate_arm_wall")
wall(p, m, lambda x: TOP)
done("oxgate_arm_wall", p, "25 m of the smaller arm's concrete wall along X, its face at the origin looking to -Y, the water's level at 0: 4.1 m over it, 4.7 m under.")

for hand, way in (("r", 1.0), ("l", -1.0)):
    m = start()
    p = oc.Part("oxgate_arm_wall_end_" + hand)
    wall(p, m, lambda x: TOP + (END_LOW - TOP) * (0.5 + way * x / LENGTH))
    done("oxgate_arm_wall_end_" + hand, p, "The wall's last 25 m, its top falling from the coping to 1.5 m over the water toward %sX." % ("+" if way > 0 else "-"))

m = start()
p = oc.Part("oxgate_arm_wall_stair")
s = STAIR
length = s["run"] * s["steps"]
rise = (TOP - s["low"]) / s["steps"]
x = -(length + s["landing"]) / 2
for k in range(s["steps"]):
    y = s["low"] + rise * (k + 1)
    # (the last tread is the coping's own height: it stops where the coping begins, or the two flicker in one another)
    slab(p, x, x + s["run"], -s["wide"], -COPING[0] if k == s["steps"] - 1 else 0.0, FOOT, y, y, m["concrete_wet"] if y < TIDE else m["concrete"])
    x += s["run"]
slab(p, x, x + s["landing"], -s["wide"], -COPING[0], FOOT, TOP, TOP, m["concrete"])
done("oxgate_arm_wall_stair", p, "A flight of %d steps, %.2f m each, up the wall toward +X: from %.1f m under the water to the coping, 2 m wide, a 2 m landing at its head." % (s["steps"], rise, -s["low"]))
