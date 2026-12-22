"""Oxgate's standing signboards, painted: the county's, the police's, the fire houses', the impound's and the university's.

Run with:  python3 art/build.py oxgate_boards_painted
One maker for all twelve. The sizes, places and words are the plain boards' own (the BOARDS tables that
art/oxgate_county_signs.py and art/oxgate_campus_signs.py build from); zero is each building's own. The halls have
carved limestone, the president and the union cast bronze, the town's offices enamel or gilt under lamps. No solid
shape, as the plain ones have none.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
import oc_trade as ot

TINTS = {"red": "#8c1d18", "navy": "#1d2a44", "green": "#22523a", "brown": "#5a3a1e"}
# name: [(x, y of the middle, z of the wall it hangs on, wide, tall, look, face, tint, the words, a second line)], lamps a board
BOARDS = {
    "oxgate_county_boards": ([(0, 11.95, 17.27, 17.0, 1.35, "enamel", "roman", "brown", "Oxgate County", ""),
                              (0, 3.68, 17.88, 7.4, .62, "enamel", "light", "navy", "County Building", "")], 0),
    "oxgate_police_boards": ([(0, 7.36, 4.90, 4.9, .62, "enamel", "slab", "navy", "Oxgate Police", "")], 0),
    "oxgate_fire_boards": ([(0, 7.48, 5.30, 4.9, .62, "gilt", "slab", "red", "Oxgate Fire House", "")], 2),
    "oxgate_impound_board": ([(0, 1.75, 0.02, 5.2, 1.0, "enamel", "gothic", "navy", "City Impound", "Cash only. Bring the other key")], 2),
    "oxgate_president_boards": ([(0, 8.74, 27.69, 5.3, .62, "bronze", "light", "navy", "Office of the President", "")], 2),
    "oxgate_chapel_boards": ([(0, 6.30, 27.64, 6.6, .70, "stone", "roman", "brown", "University Chapel", "")], 0),
    "oxgate_union_boards": ([(0, 5.55, 39.14, 10.8, .92, "bronze", "slab", "red", "Student Union", "")], 0),
    "oxgate_agronomy_boards": ([(0, 5.45, 16.14, 9.8, .82, "stone", "roman", "green", "Agronomy Hall", "")], 0),
    "oxgate_rhetoric_boards": ([(0, 5.45, 16.14, 9.8, .82, "stone", "roman", "navy", "Rhetoric Hall", "")], 0),
    "oxgate_prairie_boards": ([(0, 3.32, 12.76, 5.0, .54, "stone", "slab", "brown", "Prairie Hall", "")], 0),
    "oxgate_dining_boards": ([(-8, 5.45, 17.14, 10.8, .88, "stone", "slab", "green", "Dining Hall", "")], 4),
    "oxgate_fire2_boards": ([(-2.7, 10.48, 11.14, 8.4, .72, "stone", "slab", "red", "Oxgate Fire House No. 2", "")], 3),
}
OUT, BACK = .14, .16                      # the face stands OUT of the wall line; the sides run BACK, into any tablet behind


def lettering(r, text, face, cx, mid, height, room):
    h = min(height, room / sg.width(text, face))
    return sg.write(r, text, face, cx, mid - h / 2, h), h


def board(r, look, face, tint, text, sub):
    wide, tall = r.mw, r.mh
    ink = op.mix(TINTS[tint], "#000000", .3)
    mid = tall * (.62 if sub else .5)
    room = wide - max(.5, tall * .9)
    if look == "stone":
        r.fill("#d6cdb6")
        r.mottle(wide / 7, tall, .12)
        r.mottle(.06, .06, .07)
        x = 1.6
        while x < wide - .8:                                             # the joints between its stones
            r.shade(r.box(x, 0, x + .012, tall), "#5a5040", .35)
            x += 1.7
        r.raised(.07, .07, wide - .07, tall - .07, .035, sunk=True)
        m, h = lettering(r, text, face, wide / 2, mid, tall * .52, room)
        e = h * .045
        r.fill("#fff8e4", sg.moved(r, m, e, -e), .9)                     # the cut's lower lip catches the light
        r.fill(ink, m)
        r.shade(m * (1 - sg.moved(r, m, 0, -e * 1.4)), "#140c06", .65)
        for u in (.24, wide - .24):
            r.fill("#9a9280", r.oval(u, tall / 2, .07, .07))
            r.light(r.oval(u - .02, tall / 2 + .02, .03, .03), alpha=.5)
        r.shade(1 - op.ramp(r.Y, 0, tall * .45), "#6a5a40", .28)
        for k in range(int(wide / 1.6)):
            r.drip(float(r.rng.uniform(.3, wide - .3)), tall, float(r.rng.uniform(.2, tall)), .09, "#6a5c40", .3)
    elif look == "bronze":
        r.fill("#43321c")
        r.mottle(wide / 8, tall / 2, .3)
        r.mottle(.04, .04, .1)
        r.raised(.05, .05, wide - .05, tall - .05, .05, lit="#e8c888", dark="#140c04")
        r.raised(.13, .13, wide - .13, tall - .13, .02, lit="#c8a060", dark="#140c04", sunk=True)
        m, h = lettering(r, text, face, wide / 2, mid, tall * .5, room)
        sg.raise_letters(r, m, "#d8aa58", h * .045, lit="#fff0c0", dark="#4a300c")
        sg.bolts(r, .09, "#c89c50", .02)
        for k in range(int(wide / 1.3)):                                 # green where the rain sits
            r.fill("#5a8a70", r.oval(float(r.rng.uniform(.2, wide - .2)), float(r.rng.uniform(0, tall * .3)), .12, .05, .9), .4)
    else:
        ground = op.mix(TINTS[tint], "#0c0a0a", .45 if look == "gilt" else .1)
        r.fill(ground)
        r.mottle(wide / 6, tall / 2, .14)
        line = "#d2a04a" if look == "gilt" else "#efe6cc"
        r.fill(line, r.box(.06, .06, wide - .06, tall - .06) * (1 - r.box(.095, .095, wide - .095, tall - .095)), .9)
        m, h = lettering(r, text, face, wide / 2, mid, tall * (.46 if sub else .54), room)
        if look == "gilt":
            sg.gild(r, m, h * .04)
        else:
            r.shade(sg.moved(r, m, h * .06, -h * .06), "#04040a", .6)
            r.fill("#f4ecd4", m)
        if sub:
            s, _ = lettering(r, sub, "slab", wide / 2, tall * .24, tall * .17, room)
            r.fill("#f0d890", s)
        sg.bolts(r, .045, "#8a857a", .016)
        r.shade(1 - op.ramp(r.Y, 0, tall * .4), "#1a1008", .25)
        for k in range(int(wide)):
            r.drip(float(r.rng.uniform(.2, wide - .2)), tall - .1, float(r.rng.uniform(.15, tall * .8)), .05, "#6a3c1c", .35)


def paint(s, name, boards, lamps):
    p = {"faces": []}
    for i, (_, _, _, wide, tall, look, face, tint, text, sub) in enumerate(boards):
        px = min(110, 990 / wide)
        r = ot.block(s, "%s %d" % (text, i), wide, tall, px)
        board(r, look, face, tint, text, sub)
        p["faces"].append(r)
    look, tint = boards[0][5], boards[0][7]
    edge = {"stone": "#b4ab94", "bronze": "#5a4424"}.get(look, op.mix(TINTS[tint], "#000000", .35))
    p["edge"] = ot.flat(s, "board's edge", edge, .14)
    if lamps:
        p["iron"] = ot.flat(s, "lamp iron", "#24262a", .14)
        p["glass"] = r = ot.block(s, "lamp glass", .2, .14, 100)
        r.fill("#fff0d0")
        op.glows(r, 0, 0, .2, .14)
    return p


def model(t, p, boards, lamps, far):
    for (x, y, wall, wide, tall, *_), r in zip(boards, p["faces"]):
        x0, x1, y0, y1 = x - wide / 2, x + wide / 2, y - tall / 2, y + tall / 2
        z1, z0 = wall + OUT, wall - (BACK if wall > 1 else .02)
        t.face("south", x0, x1, y0, y1, z1, r, whole=True, ground=False)
        if far:
            continue
        t.face("east", z0, z1, y0, y1, x1, p["edge"], whole=True, ground=False)
        t.face("west", z0, z1, y0, y1, x0, p["edge"], whole=True, ground=False)
        t.flat_up(x0, x1, z0, z1, y1, p["edge"], whole=True)
        t.flat_up(x0, x1, z0, z1, y0, p["edge"], down=True, whole=True)
        for k in range(lamps):                                           # a bent arm and its shade, looking back at the words
            u = x0 + wide * (k + .5) / lamps
            t.box((u, y1 + .23, z1 + .08), (.03, .03, .38), p["iron"], sides="EWU")
            t.face("south", u - .015, u + .015, y1, y1 + .23, z1 - .11, p["iron"], whole=True, ground=False)
            t.box((u, y1 + .2, z1 + .23), (.22, .1, .16), p["iron"], sides="SEWUD", per={"D": p["glass"]})


def build():
    root = os.path.dirname(HERE)
    for i, (name, (boards, lamps)) in enumerate(BOARDS.items()):
        out = name + "_painted"
        png = os.path.join(HERE, "data", out + "_sheet.png")
        oc.reset()
        s = op.Sheet(ot.WIDE, 4096, ss=2, seed=1800 + i)
        p = paint(s, name, boards, lamps)
        ot.pack(s)
        s.save(png)
        t = ot.T(s, False)
        model(t, p, boards, lamps, False)
        t.k.make(out, png)
        words = ", ".join(b[8] for b in boards)
        op.export_painted(out, root, "Oxgate's board: %s. Zero is its building's own. One role, `painted`, in its own colours. No solid shape." % words)
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=2)
        t = ot.T(s, True)
        model(t, p, boards, lamps, True)
        t.k.make(out + "_far", small)
        op.export_painted(out + "_far", root, "From far off: the faces alone, the picture half the size. No solid shape.")
    oc.reset()


build()
