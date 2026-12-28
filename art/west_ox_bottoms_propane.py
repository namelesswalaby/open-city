"""White horizontal propane tank. Rust bleeding down the head welds, hood over the fill valve."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_build as w
import oc_painter as op


def paint(p):
    # Sheet X wraps the circumference, sheet Y runs along the tank.
    r = p.add("enamel", 3.46, 2.8, 120, "#ede9d9")
    r.mottle(.38, .09, .07)
    for y in (1.14, 1.66):
        r.fill("#8c7967", abs(r.Y - y) < .013)
        r.fill("#fffdf3", abs(r.Y - y - .021) < .009)
        for x, direction in ((.21, 1), (1.64, -1), (2.93, 1)):
            for i in range(9):
                a = x + r.rng.uniform(-.24, .23)
                b = y + r.rng.uniform(-.103, .103)
                length = r.rng.uniform(.11, .65)
                r.fill("#974722", r.oval(a, b, .043, .028), .8)
                r.fill("#b85a28", r.line(a, b, a + length * direction, b, .021, .019), .49)
    r.fill("#984621", op.ramp(r.noise(.15, .066), .67, .8), .89)
    p.add("hood", .5, .32, 140, "#c0b9a5")
    p.add("cap", .24, .24, 138, "#dedbcc")
    b = p.add("block", .82, .25, 145, "#9a9486")
    b.mottle(.04, .056, .21)
    op.weather(b, .04, .12)


def model(m):
    for x in (-.76, .76):
        m.box("block", x - .156, x + .156, 0, .25, -.405, .405, sides="NSEWU")
    profile = [(-1.4, .135), (-1.34, .335), (-1.21, .494), (-1.05, .55),
               (1.05, .55), (1.21, .494), (1.34, .335), (1.4, .135)]
    if m.far:
        profile = [profile[i] for i in (0, 3, 4, 7)]
    m.tube("enamel", [((x, .74, 0), r) for x, r in profile], 8 if m.far else 16, axis="x", end="cap")
    m.box("hood", -.225, .225, 1.245, 1.4 if m.far else 1.365, -.173, .173, sides="NSEWU" if m.far else "NSEW")
    if not m.far:
        m.box("cap", -.24, .24, 1.365, 1.4, -.185, .185, sides="NSEWU")
        m.box("block", -.055, .055, 1.304, 1.382, .173, .197, sides="SEWUD")


if __name__ == "__main__":
    w.build(__file__, 854, paint, model, (512, 512))
