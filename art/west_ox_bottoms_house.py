"""Toad Hop. Nine rises to a clapboard house on block piers, with a johnboat tied under the porch."""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_ox_bottoms_build as w
import oc_painter as op
import oc_house as house
from oc_game import wall_pieces

FLOOR, EAVE = 1.76, 4.56
DOOR = [(-1.5, 1.2, FLOOR, FLOOR + 2.15)]
TRIM = "#385e59"


def paint(p, shut=False):
    p.add("trim", .32, 1.6, 70, "#554f46" if shut else TRIM)
    wood = p.add("timber", .34, 2.5, 70, "#876447")
    wood.mottle(.033, .7, .24)
    op.weather(wood, .12, .5)
    pier = p.add("pier", .46, 1.6, 120)
    pier.blocks("#a8a393", .46, .2, .012, "#645f53", vary=.08)
    op.weather(pier, .15, .85)
    pier.fill("#534d36", pier.Y < .57 + .045 * pier.noise(.2, .1), .48)
    house.planks(p.add("boards", 3.7, 1.55, 54), "#987453", worn=.92)
    house.roofing(p.add("roof", 7, 4.4, 42), "#64554b", mend=7, moss=.76)
    w.tin(p.add("porch roof", 7.6, 1.8, 49), "#84918a", .86)
    g = p.add("gable", 7.6, 1.56, 58)
    op.siding(g, "#ad9c7a", worn=.8)
    g.fill(TRIM, g.box(3.39, .24, 4.21, .84))
    g.fill(w.INK, g.box(3.46, .32, 4.14, .76))
    g.fill(w.BONE, g.box(3.46, .32, 4.14, .76) * (g.Y % .08 < .032))
    for key, span, ppm in (("front", 7.6, 79), ("back", 7.6, 39), ("side", 8.05 if shut else 5.7, 46)):
        r = p.add(key, span, 2.8, ppm)
        op.siding(r, "#b3a892" if shut else "#dcc58e", board=.146, worn=.96)
        op.weather(r, .33, .54, 9)
        centers = [1.24, span - 1.24]
        if key == "front":
            centers = [.78, 4.68, 6.25]
            r.fill(TRIM, r.box(1.56, 0, 3.04, 2.32))
            r.fill("#281f1a", r.box(1.7, 0, 2.9, 2.15))
            if not shut:
                w.lettering(r, "14", "slab", 3.39, 1.76, .42, .21, w.INK)
                haze = op.ramp(((r.X - 2.3) / 1.5) ** 2 + ((r.Y - 2.4) / 2) ** 2, 1, 0)
                p.lit(r, "#b16b32", haze * .48 * (r.Y < 2.52))
        elif span > 7:
            centers.insert(1, span / 2)
        for i, x in enumerate(centers):
            op.window(r, x - .48, .8, x + .48, 2.05, frame=TRIM, trim=w.BONE,
                      blinds=(.21 + .1 * i, .45), seed_x=x, lights=False)
        if shut:
            for x in centers + ([2.3] if key == "front" else []):
                base = .08 if x == 2.3 else .78
                for i in range(3):
                    y = base + (2.07 - base) * i / 3
                    dy = .16 if i % 2 else -.09
                    r.fill("#30261e", r.line(x - .65, y, x + .65, y + dy, .25))
                    r.fill("#99704d", r.line(x - .65, y + .04, x + .65, y + .04 + dy, .21))
                    for s in (-1, 1):
                        r.fill(w.INK, r.oval(x + s * .54, y + .04 + dy * (.5 + s * .41), .021, .021))
            line = .63 + r.noise(.18, .07) * .084
            r.fill("#51472d", r.Y < line, .67)
            r.fill("#c7b691", abs(r.Y - line) < .018, .83)
            r.mottle(.046, .35, .17)
    if shut:
        return
    bulb = p.add("bulb", .2, .2, 180, "#ffdc87")
    p.lit(bulb, "#ffb24b")
    house.planks(p.add("floor", 3.8, 3, 42), "#a77954")
    wall = p.add("paper", 3.65, 2.7, 50)
    house.papered(wall, "#d3bc96", dado=TRIM)
    back = p.add("river picture", 7.28, 2.7, 50)
    house.papered(back, "#d3bc96", dado=TRIM)
    house.put_up(back, "landscape", 2.14, 1.62)
    house.put_up(back, "clock", 5.75, 1.97)
    p.add("plaster", 1, 1, 58, "#ded1b2")
    r = p.add("hull", 3.4, .52, 98, "#506545")
    r.fill("#c89545", r.box(0, .32, 3.4, .38))
    r.fill("#b3aca0", (r.Y > .47) | (r.Y < .035))
    r.fill(w.INK, (r.X % .22 < .024) & (r.Y % .37 < .025))
    w.lettering(r, "HIGH WATER", "slab", .82, .205, 1.24, .15)
    op.weather(r, .15, .42)
    p.add("rope", .16, .64, 80, "#d9af68")


def room(m):
    k, p = m.room, m.p
    house.floor(k, p["floor"], -3.64, 3.64, -4.64, .74, FLOOR, big=3.8)
    k.down(-3.64, 3.64, -4.64, .74, 4.46, p["plaster"].uv())
    k.south(-3.64, 3.64, FLOOR, 4.46, -4.64, p["river picture"].uv())
    house.papers(k, p["paper"], "north", -3.64, 3.64, .74, FLOOR, 4.46, DOOR)
    for side, x in (("east", -3.64), ("west", 3.64)):
        house.papers(k, p["paper"], side, -4.64, .74, x, FLOOR, 4.46)
    # A window seat and the open door, folded against the jamb.
    m.box("timber", 3, 3.64, FLOOR, 2.18, -4.64, -.33, room=True, faces={"U": "boards"})
    m.box("trim", -2.1, -2.04, FLOOR + .02, 3.89, -.43, .74, room=True)


def boat(m):
    # Flared, flat-bottomed aluminum hull. Blunt bow to the right.
    outline = [(-.14, 2.35), (2.62, 2.35), (3.17, 2.08), (3.17, 1.55), (2.62, 1.28), (-.14, 1.28)]
    top = [(x, .55, z) for x, z in outline]
    base = [(x * .9 + .07, .02, z * .79 + .38) for x, z in outline]
    for i in range(6):
        j = (i + 1) % 6
        pts = [base[i], base[j], top[j], top[i]]
        m.skin(pts, "hull" if i in (0, 4) else "trim")
        inner = [(x + .014 * (1.5 - x), y, z + .026 * (1.8 - z)) for x, y, z in pts]
        m.skin(inner[::-1], "trim", solid=False)
        m.skin([pts[3], pts[2], inner[2], inner[3]], "rope", solid=False)
    for indices in ((0, 1, 4, 5), (1, 2, 3, 4)):
        m.skin([base[i] for i in indices], "trim")
    for x in (.36, 1.58, 2.52):
        m.box("timber", x, x + .23, .36, .43, 1.34, 2.29)
    m.tube("rope", [((3.12, .52, 2.01), .026), ((3.31, .78, 2.18), .026)],
           4, caps=False, solid=False)
    m.box("rope", 3.25, 3.75, .74, .82, 1.91, 2.41, sides="NSEW", solid=False)


def stairs(m):
    if m.far:
        m.slope("boards", -2.27, -.73, 2.44, 5, FLOOR, .2, .2, "timber")
        return
    for i in range(8):
        z, y = 5 - .32 * i, FLOOR * (i + 1) / 9
        m.box("timber", -2.27, -.73, y - .081, y, z - .32, z, faces={"U": "boards"})
    for x in (-2.26, -.74):
        m.slope("timber", x - .052, x + .052, 2.44, 5, 1.67, .18, .18, "timber")
        m.slope("timber", x - .052, x + .052, 2.39, 4.92, 2.7, 1.14, .092, "timber")
        for z, y in ((2.39, FLOOR), (4.87, .17)):
            m.box("trim", x - .052, x + .052, y, y + .94, z - .052, z + .052, sides="NSEW")


def model(m, shut=False):
    k, p = m.out, m.p
    front, edge = (3.25, 5) if shut else (.9, 2.44)
    if m.far:
        m.box("timber", -3.8, 3.8, 1.6, FLOOR, -4.8, edge, sides="NSEW")
        k.up(-3.8, 3.8, front, edge, FLOOR, p["boards"].uv())
    else:
        m.box("timber", -3.8, 3.8, 1.6, FLOOR, -4.8, front, sides="NEWD")
        m.box("timber", -3.8, 3.8, 1.6, FLOOR, front, edge, sides="SEWUD", faces={"U": "boards"})
    k.north(-3.8, 3.8, FLOOR, EAVE, -4.8, p["back"].uv())
    k.west(-4.8, front, FLOOR, EAVE, -3.8, p["side"].uv())
    k.east(-4.8, front, FLOOR, EAVE, 3.8, p["side"].uv())
    if shut or m.far:
        k.south(-3.8, 3.8, FLOOR, EAVE, front, p["front"].uv())
        m.hit(-3.8, 3.8, FLOOR, EAVE, -4.8, front)
    else:
        k.holed("south", -3.8, 3.8, FLOOR, EAVE, front, p["front"], DOOR, role="painted")
        house.jambs(k, p["trim"].uv(), "south", -2.1, -.9, FLOOR, 3.91, front, .16, p["floor"].uv())
        for a, b, y, h in wall_pieces(-3.8, 3.8, FLOOR, EAVE, DOOR):
            m.hit(a, b, y, h, .74, front)
        for a in (-3.8, 3.64):
            m.hit(a, a + .16, FLOOR, EAVE, -4.8, front)
        m.hit(-3.8, 3.8, FLOOR, EAVE, -4.8, -4.64)
        m.hit(-3.8, 3.8, 4.46, EAVE, -4.8, front)
        room(m)
    house.gable_roof(k, p["roof"], p["trim"], "z", 0, -5, front + .21, 4, 4.61, 6.2, far=m.far)
    for s, z in ((1, front), (-1, -4.8)):
        u, v, a, b = p["gable"].uv()
        k.quad_uv([(-3.8*s, EAVE, z), (3.8*s, EAVE, z), (.11*s, 6.07, z), (-.11*s, 6.07, z)],
                  [(u, v), (a, v), ((u+a)/2+6, b), ((u+a)/2-6, b)])
        x = 4 * s
        m.solid.quad([(x, 4.61, front + .21), (x, 4.61, -5), (0, 6.2, -5), (0, 6.2, front + .21)][::s],
                     (0, 0, 1, 1))
    m.slope("porch roof", -3.85, 3.85, front, edge, 4.38, 4.02, .1)
    for x in (-3.5, 3.5):
        for z in ([-4.5, edge - .28] if m.far else [-4.5, -1.97, front - .3, edge - .28]):
            m.box("pier", x - .23, x + .23, 0, 1.6, z - .23, z + .23, sides="NSEW")
        m.box("trim", x - .08, x + .08, FLOOR, 4, edge - .36, edge - .2, sides="NS" if m.far else "NSEW")
    if not m.far:
        for z in (-4.5, -1.97, front - .3):
            m.box("pier", -.23, .23, 0, 1.6, z - .23, z + .23, sides="NSEW")
        for x in (-3.77, 3.77):
            m.box("trim", x - .06, x + .06, FLOOR, EAVE, front - .07, front + .04)
        if shut:
            for i in range(6):
                m.box("timber", -2.1 + .2*i, -1.91 + .2*i, FLOOR, 3.87, front, front + .04)
            for y in (2.07, 3.33):
                m.box("timber", -2.24, -.76, y, y + .19, front + .04, front + .08)
        else:
            boat(m)
            m.box("trim", -1.66, -1.34, 3.982, 4.035, 2.03, 2.35, solid=False)
            for x in (.64, 2.18):
                m.box("trim", x - .05, x + .05, FLOOR, 2.65, 2.12, 2.22, sides="NSEW")
            for y in (1.92, 2.57):
                m.box("timber", -.69, 3.5, y, y + .09, 2.11, 2.25)
    if shut:
        # Rack the entire shell and its solid together. Keep both eaves in bounds.
        def lean(x, y):
            return x + .095 * y

        xs = [lean(x, y) for pts, *_ in k.quads for x, y, z in pts]
        lo, hi = min(xs), max(xs)
        for skin in (m.out, m.solid):
            for pts, *_ in skin.quads:
                pts[:] = [(8 * (lean(x, y) - lo) / (hi - lo) - 4, y, z) for x, y, z in pts]
    else:
        m.box("bulb", -1.58, -1.42, 3.81, 3.982, 2.11, 2.27, sides="S" if m.far else "NSEWD", solid=False)
        stairs(m)


if __name__ == "__main__":
    w.build(__file__, 851, paint, model)
