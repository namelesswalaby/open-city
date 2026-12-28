"""Tomatoes and bait under patched tin. The payment can still smells like coffee."""
import os
import sys
from math import cos, sin, tau

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_build as w
import oc_painter as op
import oc_house as house


def paint(p):
    p.add("trim", .5, .22, 100, "#4b4134")
    r = p.add("post", .32, 2.34, 81, "#886243")
    r.mottle(.025, .62, .26)
    op.weather(r, .15, .5)
    house.planks(p.add("deck", 2.7, 1.36, 70), "#987352", worn=.95)
    w.tin(p.add("roof", 3, 1.8, 78), "#738077", .86)
    r = p.add("warning", 2.72, .66, 167)
    w.signs.boards_(r, "#efdbac", 2)
    r.raised(.012, .014, 2.708, .646, .025)
    w.lettering(r, "HONOR SYSTEM.", "casual", 1.35, .485, 2.41, .226, "#a33121")
    w.lettering(r, "WE CAN SEE YOU.", "casual", 1.37, .174, 2.42, .207, "#233c38")
    w.signs.bolts(r, .071)
    r.mottle(.11, .04, .12)
    for name, text, col in (("farm", "TOMATOES", "#96331b"), ("bait", "NIGHT CRAWLERS", "#1f524f")):
        r = p.add(name, 1.09, .26, 176, col)
        w.lettering(r, text, "gothic", .545, .134, 1, .16, "#ffe3a8")
        w.signs.bolts(r, .037, rad=.011)
        op.weather(r, .03, .04)
    p.add("tomato", .34, .17, 152, "#d53a1a")
    r = p.add("crate", 1.14, .71, 168, "#422715")
    for row in range(4):
        for i in range(6):
            x, y = .096 + i*.188, .092 + row*.175
            r.fill(r.rng.choice(["#d33617", "#e4581e", "#a82a18"]), r.oval(x, y, .092, .086))
            r.light(r.oval(x-.041, y+.043, .025, .015), "#ffd474", .63)
            for t in range(5):
                a = t * tau / 5
                r.fill("#455120", r.line(x, y, x+.046*cos(a), y+.043*sin(a), .014))
    r = p.add("coffee", .85, .3, 208, "#9f291c")
    r.fill("#b9b7a7", (r.Y < .032) | (r.Y > .269))
    r.fill("#eecc8a", r.box(.51, .06, .756, .239))
    w.lettering(r, "COFFEE", "slab", .633, .15, .22, .064, "#4d2516")
    r = p.add("slot", .28, .28, 192, "#aa9e83")
    r.fill(w.INK, r.box(.113, .053, .167, .227))
    r = p.add("tubs", 1.03, .55, 154, "#423329")
    for x in (.17, .51, .85):
        for y in (.14, .41):
            r.fill("#c2b794", r.oval(x, y, .133, .13))
            r.fill("#376260", r.oval(x, y, .104, .103))
            for a in range(5):
                r.fill(w.INK, r.oval(x+.06*cos(a*1.257), y+.06*sin(a*1.257), .012, .012))


def model(m):
    m.slope("roof", -1.5, 1.5, -.9, .9, 2.17, 2.4, .09)
    for x in (-1.275, 1.275):
        for z, y in ((-.63, 2.14), (.65, 2.29)):
            m.box("post", x-.061, x+.061, 0, y, z-.06, z+.06, sides="NSEW")
    m.box("post", -1.36, 1.36, 1.625, 2.285, .719, .803, faces={"S": "warning"})
    m.box("post", -1.21, 1.21, .79, .88, -.69, .77, faces={"U": "deck"})
    m.box("post", -1.19, -.05, .88, 1.095, -.15, .63, sides="NSEWU", faces={"U": "crate", "S": "farm"})
    m.box("trim", .32, 1.18, .88, 1.11, -.09, .63, sides="NSEWU", faces={"U": "tubs", "S": "bait"})
    if m.far:
        m.box("coffee", .01, .27, .88, 1.18, .31, .57, sides="NSEWU", faces={"U": "slot"})
        return
    for z in (-.64, .63):
        m.box("post", -1.24, 1.24, .61, .79, z-.05, z+.05, sides="NSD")
    for x, z in ((-1.09, .19), (-.9, .37), (-.7, .2), (-.53, .03), (-.53, .39), (-.32, .22)):
        m.tube("tomato", [((x, 1.066, z), .088), ((x, 1.15, z), .099), ((x, 1.196, z), .041)],
               4, solid=False, caps=False)
        m.out.quad([(x, 1.196, z+.041), (x+.041, 1.196, z), (x, 1.196, z-.041),
                    (x-.041, 1.196, z)], m.p["trim"].uv())
    m.tube("coffee", [((.14, .88, .44), .132), ((.14, 1.18, .44), .132)], 10, caps=False)
    lid = m.p["slot"]
    for i in (1, 3, 5, 7):
        pts = [(.14 + .132*cos(j*tau/10), 1.18, .44 - .132*sin(j*tau/10)) for j in (0, i, i+1, i+2)]
        m.out.quad_uv(pts, [lid.uv(x, .58-z, .28, .28)[:2] for x, y, z in pts])
    m.box("post", -1.25, 1.25, .22, .33, -.665, -.59)


if __name__ == "__main__":
    w.build(__file__, 856, paint, model, (768, 512))
