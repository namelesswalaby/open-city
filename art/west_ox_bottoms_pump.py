"""Flaking green cast iron pitcher pump, lever raised, with a galvanized pail on the pad."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_build as w
import oc_painter as op


def paint(p):
    r = p.add("iron", .72, 1.3, 190, "#246054")
    r.fill("#a45128", op.ramp(r.noise(.08, .126), .57, .67))
    r.fill("#514539", r.noise(.04, .07) > .67, .95)
    r.light((r.X % .12 < .012), "#d3ad7a", .31)
    p.add("rim", .52, .12, 155, "#373531")
    p.add("water", .28, .28, 160, "#384b45")
    r = p.add("pail", .98, .32, 230, "#9ca4a0")
    r.mottle(.04, .21, .23)
    r.shade((r.Y % .119 < .009) | (r.X < .018), "#352a21", .79)
    r.light(r.Y % .119 > .107, "#f0f2e4", .69)
    r = p.add("pad", .8, .8, 200, "#aca593")
    r.mottle(.045, .032, .23)
    r.fill("#4b493d", r.oval(.28, .52, .26, .21) * (r.noise(.064, .07) > .31), .58)
    for x, y, a, b in ((0, .13, .18, .18), (.18, .18, .31, .1), (.18, .18, .28, .3)):
        r.fill(w.INK, r.line(x, y, a, b, .007), .78)


def model(m):
    m.box("pad", -.4, .4, 0, .1, -.4, .4, sides="NSEWU")
    stem = [(.1, .15), (.24, .073), (.87, .073), (.93, .11), (1.2, .11), (1.25, .08)]
    if m.far:
        stem = [stem[0], stem[2], stem[-1]]
    m.tube("iron", [((-.12, y, -.14), r) for y, r in stem], 4 if m.far else 8, end="rim")
    # The cast spout bends downward above the open pail.
    m.tube("iron", [((-.12, .99, -.09), .065), ((-.12, .99, .18), .055)], 4 if m.far else 6, axis="z", caps=not m.far)
    m.tube("iron", [((-.12, .88, .16), .044), ((-.12, 1, .16), .055)], 4 if m.far else 6, end="rim")
    m.tube("rim", [((-.14, 1.21, -.14), .043), ((-.14, 1.357, -.14), .043)], 4)
    # Raised lever and hand grip pivot at the plunger.
    handle = [((-.18, 1.35, -.14), .05), ((.15, 1.26, -.14), .036), ((.36, .89, -.14), .034)]
    m.tube("iron", handle, 4 if m.far else 8, axis="x")
    if not m.far:
        for y, r in ((1.18, .119),):
            m.tube("rim", [((-.12, y, -.14), r), ((-.12, y+.036, -.14), r)], 6, caps=False, solid=False)
        m.tube("rim", [((.36, .79, -.14), .04), ((.36, .945, -.14), .04)], 4)
    m.tube("pail", [((-.12, .1, .17), .122), ((-.12, .42, .17), .16)],
           6 if m.far else 8, caps=False)
    if not m.far:
        m.tube("pail", [((-.12, .42, .17), .16), ((-.12, .329, .17), .149)],
               8, caps=False, solid=False)
        m.tube("rim", [((-.12, .32, .17), .15), ((-.12, .33, .17), .15)], 4, end="water")
        for x in (-.276, .036):
            m.tube("rim", [((x, .38, .17), .009), ((x, .57, .17), .009)], 4, caps=False, solid=False)
        m.box("rim", -.285, .045, .56, .58, .16, .18, sides="NSUD", solid=False)


if __name__ == "__main__":
    w.build(__file__, 853, paint, model, (512, 512))
