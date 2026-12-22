"""Back yard C, painted: a swing set, a slide, a sandbox with toys and the mower robot's dock, in two color versions.

Run with:  python3 art/build.py kit_backyard_c_painted
Today's size (art/kit_backyard_c.py), on art/lib/oc_yard.py. Children live here: one swing has been re-hung higher than
the other, the grass under them is scuffed to dirt, the truck was left where the game ended. No solid shape.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_trade as ot
import oc_yard as yd

X0, X1, Z, H = -3.4, 0.0, 0.5, 2.25
SWINGS = ((-2.45, 0.56), (-0.95, 0.72))


def paint(s, st):
    p = {}
    p["frame"] = r = yd.plain(s, "swing steel", st["frame"], 0.24)
    for k in range(9):
        r.fill("#8a4a20", r.oval(float(r.rng.uniform(0, 1)), float(r.rng.uniform(0, 1)), 0.05, 0.09, 0.8), 0.75)
    p["chain"] = yd.plain(s, "chain", "#9ba3ab", 0.3, px=32)
    p["seat"] = yd.plain(s, "seat", "#2c3036", 0.2, px=32)
    p["scuff"] = r = ot.block(s, "scuff", 0.8, 1.3, 60)                          # dirt where feet drag
    r.fill("#665038")
    r.mottle(0.25, 0.25, 0.2)
    r.mottle(0.05, 0.05, 0.15)
    r.fill("#86694a", r.oval(0.4, 0.65, 0.2, 0.42, 0.8), 0.9)
    p["slide"] = r = ot.block(s, "slide chute", 0.52, 2.5, 96)
    r.fill(st["slide"])
    r.mottle(0.3, 0.6, 0.16)
    for x in (0.0, 0.43):
        r.light(r.box(x, 0, x + 0.09, 2.5), alpha=0.35)
        r.shade(r.box(x + (0.09 if x == 0 else -0.025), 0, x + (0.115 if x == 0 else 0), 2.5), "#4a3010", 0.6)
    r.light(r.line(0.24, 0.1, 0.28, 2.4, 0.1, 0.08), "#fff8e0", 0.35)
    r.shade(r.box(0, 0, 0.52, 0.2, 0.1), "#5a4020", 0.55)
    p["plastic"] = yd.plain(s, "slide plastic", st["slide"], 0.2)
    p["ladder"] = yd.plain(s, "slide ladder", st["ladder"], 0.22)
    p["timber"] = yd.planks(s, "sandbox timber", "#86664a", 0.11, 2.05, 0.22, 100)
    p["sand"] = r = ot.block(s, "sand", 2.05, 2.05, 80)
    r.fill("#d8c48c")
    r.mottle(0.4, 0.4, 0.14)
    r.mottle(0.05, 0.05, 0.1)
    for x, y in ((0.6, 1.3), (1.45, 0.65)):                                      # dug holes and a mould's print
        r.shade(r.oval(x, y, 0.22, 0.17, 0.7), "#7a5c30", 0.6)
        r.light(r.oval(x + 0.2, y + 0.14, 0.16, 0.12, 0.7), alpha=0.35)
    r.fill("#3f7ab0", r.line(1.2, 1.5, 1.55, 1.7, 0.06))                         # a spade
    r.fill("#3f7ab0", r.oval(1.62, 1.74, 0.11, 0.09))
    for x0, y0, x1, y1 in ((0, 0, 2.05, 0.13), (0, 1.92, 2.05, 2.05), (0, 0, 0.13, 2.05), (1.92, 0, 2.05, 2.05)):
        r.fill("#86664a", r.box(x0, y0, x1, y1))
        r.shade(r.box(x0, y0, x1, y1) * r.noise(0.2, 0.05), "#3a2818", 0.5)
    p["red"] = yd.plain(s, "red plastic", st["red"], 0.22, metres=(0.4, 0.4))
    p["ball"] = r = ot.block(s, "ball", 0.28, 0.28, 180)
    r.fill(st["red"])
    r.fill("#efe6cc", r.box(0, 0.11, 0.28, 0.17))
    r.light(r.oval(0.08, 0.21, 0.05, 0.04, 0.8), alpha=0.6)
    r.shade(1 - yd.op.ramp(r.Y, 0.0, 0.12), "#301410", 0.5)
    p["truck"] = r = ot.block(s, "toy truck", 0.44, 0.26, 180)
    r.fill(st["truck"])
    r.mottle(0.1, 0.1, 0.12)
    r.fill("#bfe0ea", r.box(0.29, 0.14, 0.4, 0.22))
    for x in (0.09, 0.34):
        r.fill("#1a1c20", r.oval(x, 0.05, 0.055, 0.055))
        r.fill("#b0b4b8", r.oval(x, 0.05, 0.02, 0.02))
    p["dock"] = yd.plain(s, "dock", "#3b4046", 0.2)
    p["mower"] = r = ot.block(s, "mower", 0.52, 0.48, 150)
    r.fill("#54904e")
    r.mottle(0.15, 0.15, 0.14)
    r.fill("#1e2a22", r.box(0.1, 0.1, 0.42, 0.3))
    r.fill("#e0e4d8", r.box(0.19, 0.35, 0.33, 0.41))
    r.fill("#d8602c", r.oval(0.43, 0.39, 0.035, 0.035))
    return p


def model(t, p, st, far):
    if far:
        flat = lambda r, x0, x1, y0, y1, z0, z1: yd.quad(t, r, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], both=True)
        flat(p["frame"], X0 - 0.1, X1 + 0.1, H - 0.08, H + 0.05, Z, Z)
        for x, lean in ((X0, -0.25), (X1, 0.25)):
            for sgn in (-1, 1):
                yd.quad(t, p["frame"], [(x + lean - 0.05, 0, Z + sgn * 1.05), (x + lean + 0.05, 0, Z + sgn * 1.05),
                                        (x + 0.05, H, Z), (x - 0.05, H, Z)], both=True)
        yd.quad(t, p["slide"], [(1.09, 0.12, 1.85), (1.61, 0.12, 1.85), (1.61, 1.55, -0.2), (1.09, 1.55, -0.2)], both=True)
        for x in (1.11, 1.59):
            yd.quad(t, p["ladder"], [(x - 0.04, 0, -0.95), (x + 0.04, 0, -0.95), (x + 0.04, 1.6, -0.26), (x - 0.04, 1.6, -0.26)], both=True)
        t.box((3.1, 0.11, -1.5), (2.05, 0.22, 2.05), p["timber"], sides="SWU", per={"U": p["sand"]})
        return
    for x, _ in SWINGS:
        pt = lambda dx, dz: (x + dx, 0.012, Z + dz)
        at = lambda dx, dz: (0.4 + dx, 0.65 - dz)
        for c in (((-0.3, 0.3), (0.12, 0.62), (0.38, -0.2), (-0.4, -0.28)), ((-0.4, -0.28), (0.38, -0.2), (0.16, -0.6), (-0.18, -0.52))):
            yd.quad(t, p["scuff"], [pt(*q) for q in c], [at(*q) for q in c])
    yd.beam(t, p["frame"], (X0 - 0.12, H, Z), (X1 + 0.12, H, Z), 0.09, ends=True)
    for x, lean in ((X0, -0.25), (X1, 0.25)):
        for sgn in (-1, 1):
            yd.beam(t, p["frame"], (x, H, Z), (x + lean, -0.05, Z + sgn * 1.05), 0.07)
        yd.quad(t, p["frame"], [(x + lean * 0.55, 1.02, Z + 0.56), (x + lean * 0.55, 1.02, Z - 0.56),
                                (x + lean * 0.55, 1.08, Z - 0.56), (x + lean * 0.55, 1.08, Z + 0.56)], both=True)
    for x, seat in SWINGS:
        for dx in (-0.22, 0.22):
            yd.quad(t, p["chain"], [(x + dx - 0.018, seat, Z), (x + dx + 0.018, seat, Z), (x + dx + 0.018, H - 0.04, Z),
                                    (x + dx - 0.018, H - 0.04, Z)], both=True)
        t.box((x, seat - 0.02, Z), (0.5, 0.05, 0.22), p["seat"], sides="SNEWU")
    chute = ((1.61, 1.5, -0.3), (1.09, 1.5, -0.3)), ((1.61, 0.14, 1.85), (1.09, 0.14, 1.85))
    (a, b), (c, d) = chute
    yd.quad(t, p["slide"], [d, c, a, b], both=True)
    for x in (1.09, 1.61):                                                       # its two side lips
        yd.quad(t, p["plastic"], [(x, 0.14, 1.85), (x, 1.5, -0.3), (x, 1.64, -0.3), (x, 0.28, 1.85)], both=True)
    for dx in (-0.24, 0.24):
        yd.beam(t, p["ladder"], (1.35 + dx, 1.66, -0.26), (1.35 + dx, -0.04, -0.95), 0.06)
    for y in (0.42, 0.88, 1.32):
        z = -0.95 + (y + 0.04) / 1.7 * 0.69
        yd.quad(t, p["plastic"], [(1.11, y, z + 0.08), (1.59, y, z + 0.08), (1.59, y, z - 0.08), (1.11, y, z - 0.08)], both=True)
    t.box((3.1, 0.11, -1.5), (2.05, 0.22, 2.05), p["timber"], sides="SNEWU", per={"U": p["sand"]})
    t.box((2.75, 0.34, -1.25), (0.24, 0.24, 0.24), p["red"], sides="SNEWU")
    t.box((0.25, 0.12, -1.65), (0.44, 0.24, 0.26), p["truck"], sides="SNEWU", per={"E": p["ladder"], "W": p["ladder"], "U": p["ladder"]})
    t.box((-0.65, 0.13, -1.1), (0.28, 0.28, 0.28), p["ball"], sides="SNEWU")
    t.box((-3.65, 0.04, 2.35), (0.85, 0.08, 0.75), p["dock"], sides="SNEWU")
    t.box((-3.65, 0.22, 2.66), (0.68, 0.36, 0.12), p["dock"], sides="SNEWU")
    t.box((-3.65, 0.17, 2.28), (0.52, 0.2, 0.48), p["mower"], sides="SNEWU")


ot.build(__file__, "kit_backyard_c", {
    "": dict(seed=553, frame="#3e6c58", slide="#d8b240", ladder="#4b79a1", red="#c04a3c", truck="#3f70a0"),
    "_b": dict(seed=569, frame="#7a3f34", slide="#4f8fa0", ladder="#d0a030", red="#6a9a3c", truck="#c06a2c"),
}, paint, model, "Back yard with a swing set, a slide, a sandbox with toys and a mower robot on its dock "
    "(9.0 x 6.0 m, house side -Z, alley +Z, no grass but the dirt worn under the swings).", solid_shape=False)
