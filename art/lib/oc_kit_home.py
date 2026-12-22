"""What the kit's four small painted houses share (kit_gable_cottage, kit_shotgun_house, kit_cape_cod, kit_bungalow), on top
of art/lib/oc_house.py: a wall with its foundation and gable, the things that say who lives there (a ladder nobody put
away, a stack of firewood, a dish, a bicycle, chalk on the porch), rooms to paper, and the few boxes that furnish them.

Every box that stands on a floor goes into `hits`, so it is solid too: (centre, size) in the game's axes.
"""
import math

import numpy as np

import oc_house as oh
import oc_painter as op
from oc_house import AWAY, TURNED
from oc_painter import NIGHT, RUST, SOOT, STAIN, mix, ramp


# ------------------------------------------------------------------ walls
def wall(w, st, eave, foot, ridge=None, board=0.15, block="#a7a397", green=0.2, half=None, top=None):
    """Siding, the corner boards, a foundation with its ledge, and shade where the roof hangs over. ridge: this end has a gable, and
    st["gable"] gives it shingles of its own colour. half: from the middle of the gable to the eaves."""
    r = w.r
    w.boards(st["wall"], board, st.get("worn", 0.25))
    if st.get("peel"):
        w.peel(st["peel"], under=mix(st["wall"], "#8a8272", 0.7))
    if ridge is not None:
        half = half or (w.a1 - w.a0) / 2
        if st.get("gable"):
            g = w.cut(w.a0, w.a1, eave, w.y1, "gable")
            op.shingles(g, st["gable"], row=0.17, tab=0.16)
        w.band(eave - 0.08, eave + 0.08, st["trim"])
        slope = (ridge - eave) / half
        r.shade(np.where(r.Y > eave - w.y0 + 0.08, ramp(r.Y + np.abs(r.X - r.mw / 2) * slope, ridge - w.y0 - 0.65, ridge - w.y0), 0), SOOT, 0.55)
    if foot:
        b = w.cut(w.a0, w.a1, w.y0, foot, "foundation")
        if st.get("brick_foot"):
            op.brick(b, st["brick"], lively=0.3)
        else:
            op.stone(b, st.get("block", block), h=0.20, w=0.42)
        w.band(foot, foot + 0.07, mix(st["trim"], "#8a8478", 0.35))
    w.corners(st["trim"], 0.14, eave)
    w.grime(eave if ridge is None else None, 0.45, green)


def porch_shade(w, a, b, top, deep=0.8):
    """What a porch roof keeps off the wall behind it."""
    w.r.shade(w.box(a, b, top - deep, top, 0.10), SOOT, 0.5)
    w.r.shade(w.box(a, b, 0.0, top - deep, 0.10), SOOT, 0.16)


def cellar(w, a, y0=0.14, y1=0.46, wide=0.8):
    """A cellar window in the foundation, dark, with a well of old leaves."""
    r = w.r
    x0, x1 = w.span(a - wide / 2, a + wide / 2)
    r.fill("#d8d2c2", r.box(x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05))
    op.pane(r, x0, y0, x1, y1, seed_x=a, lights=False)
    r.fill("#d8d2c2", r.box((x0 + x1) / 2 - 0.02, y0, (x0 + x1) / 2 + 0.02, y1))
    r.fill("#7a5a34", r.box(x0, y0 - 0.02, x1, y0 + 0.05) * r.noise(0.1, 0.05, 2), 0.8)


def vent(w, a, y, trim, wide=0.46, high=0.56):
    r = w.r
    x, b = w.x(a), y - w.y0
    r.fill(trim, r.box(x - wide / 2 - 0.07, b - 0.07, x + wide / 2 + 0.07, b + high + 0.07))
    r.fill("#2e2c2a", r.box(x - wide / 2, b, x + wide / 2, b + high))
    for q in np.arange(b + 0.02, b + high - 0.02, 0.09):
        r.fill(mix(trim, "#6d675c", 0.3), r.box(x - wide / 2, q, x + wide / 2, q + 0.045))
    r.drip(x, b - 0.07, 0.6, 0.2, SOOT, 0.4)


def shutters(w, mid, sill, head, wide, colour, sides=(-1, 1), each=0.34):
    """One either side of a window; leave one out of `sides` and its ghost stays on the wall."""
    r = w.r
    for s in (-1, 1):
        a = mid + s * (wide / 2 + 0.13 + each / 2 + 0.01)
        x0, x1 = w.span(a - each / 2, a + each / 2)
        y0, y1 = sill - w.y0, head - w.y0
        if s not in sides:
            r.light(r.box(x0, y0, x1, y1), "#fff8e4", 0.35)
            for y in (y0 + 0.15, y1 - 0.15):
                r.fill(RUST, r.box(x0 + 0.02, y, x0 + 0.07, y + 0.05))
                r.drip(x0 + 0.045, y, 0.4, 0.05, RUST, 0.6)
            continue
        r.shade(r.box(x0 + 0.03, y0 - 0.05, x1 + 0.05, y1 - 0.02), SOOT, 0.55)
        r.fill(colour, r.box(x0, y0, x1, y1))
        for q0, q1 in ((y0 + 0.06, (y0 + y1) / 2 - 0.03), ((y0 + y1) / 2 + 0.03, y1 - 0.06)):
            for q in np.arange(q0, q1 - 0.03, 0.075):
                r.shade(r.box(x0 + 0.05, q, x1 - 0.05, q + 0.032), NIGHT, 0.45)
        r.raised(x0, y0, x1, y1, 0.025)


# ------------------------------------------------------------------ who lives there, painted on the wall
def ladder(w, a, b, y, rail=0.34, colour="#c4b28a"):
    """Hung up along the wall on two hooks."""
    r = w.r
    x0, x1 = w.span(a, b)
    y -= w.y0
    r.shade(r.box(x0 + 0.03, y - 0.09, x1 + 0.03, y + rail - 0.05), SOOT, 0.35)
    for q in np.arange(x0 + 0.15, x1, 0.30):
        r.fill(mix(colour, "#000000", 0.15), r.box(q, y, q + 0.05, y + rail))
    for q in (y, y + rail - 0.06):
        r.fill(colour, r.box(x0, q, x1, q + 0.06))
        r.shade(r.box(x0, q, x1, q + 0.015), NIGHT, 0.6)
    for q in (x0 + 0.5, x1 - 0.5):
        r.fill("#2b2825", r.box(q - 0.02, y + rail - 0.08, q + 0.02, y + rail + 0.05))


def woodpile(w, a, b, y0, y1):
    """Split logs stacked for the winter, ends out."""
    r = w.r
    x0, x1 = w.span(a, b)
    y0, y1 = y0 - w.y0, y1 - w.y0
    r.shade(r.box(x0 - 0.06, y0, x1 + 0.10, y1 + 0.04, 0.05), NIGHT, 0.5)
    r.fill("#3a2a1e", r.box(x0, y0, x1, y1 - 0.05))
    row, y = 0, y0 + 0.09
    while y < y1 - 0.05:
        for x in np.arange(x0 + 0.09 + 0.09 * (row % 2), x1 - 0.05, 0.18):
            c = ("#b98f5c", "#a77d4c", "#c9a473", "#8f6a42")[r.rng.integers(4)]
            q, h = r.rng.uniform(0.070, 0.090), r.rng.uniform(0.065, 0.085)
            r.fill(mix(c, "#2a1c12", 0.6), r.oval(x, y, q, h))
            r.fill(c, r.oval(x, y, q * 0.78, h * 0.78))
            r.fill(mix(c, "#5a3a20", 0.5), r.oval(x, y, q * 0.25, h * 0.25))
        y += 0.155
        row += 1


def dish(w, a, y, size=0.34):
    r = w.r
    x, b = w.x(a), y - w.y0
    r.shade(r.oval(x + 0.10, b - 0.10, size, size * 1.05, 0.2), SOOT, 0.5)
    r.fill("#5a5d5c", r.line(x, b - 0.05, x - 0.05, b - size - 0.20, 0.05))
    r.fill("#c9cbc6", r.oval(x, b, size, size * 1.05))
    r.light(r.oval(x - 0.06, b + 0.08, size * 0.7, size * 0.7, 0.5), "#ffffff", 0.45)
    r.shade(r.oval(x + 0.08, b - 0.10, size * 0.6, size * 0.6, 0.6), SOOT, 0.25)
    r.fill("#4a4d4c", r.line(x - 0.02, b - 0.28, x + 0.05, b, 0.03))
    r.fill("#33302d", r.box(x + 0.01, b - 0.05, x + 0.10, b + 0.05))
    r.drip(x - 0.05, b - size - 0.2, 0.8, 0.08, RUST, 0.5)


def cable(w, pts, colour="#1f1d1b"):
    for (a, y), (b, z) in zip(pts, pts[1:]):
        w.r.fill(colour, w.r.line(w.x(a), y - w.y0, w.x(b), z - w.y0, 0.025))


def bicycle(w, a, y, colour="#c0472c", size=1.0):
    """Leaning there since the weather was good."""
    r = w.r
    x, b, R = w.x(a), y - w.y0, 0.33 * size
    f = 0.52 * size
    for o, col in ((0.05, None), (0.0, "#1f1d1c")):
        for s in (-1, 1):
            ring = np.maximum(r.oval(x + s * f + o, b + R - o, R, R) - r.oval(x + s * f + o, b + R - o, R - 0.045, R - 0.045), 0)
            r.shade(ring, SOOT, 0.5) if col is None else r.fill(col, ring)
    for s in (-1, 1):
        for i in range(6):
            t = i * math.pi / 6
            r.fill("#b9b9b2", r.line(x + s * f - math.cos(t) * R * 0.86, b + R - math.sin(t) * R * 0.86, x + s * f + math.cos(t) * R * 0.86,
                                     b + R + math.sin(t) * R * 0.86, 0.010), 0.55)
    seat, bar, crank = (x - 0.17 * size, b + 0.80 * size), (x + 0.36 * size, b + 0.80 * size), (x - 0.06 * size, b + 0.30 * size)
    for p, q in ((crank, seat), (seat, bar), (crank, bar), ((x - f, b + R), crank), ((x - f, b + R), seat), ((x + f, b + R), (bar[0] - 0.02, bar[1] + 0.12))):
        r.fill(colour, r.line(*p, *q, 0.045))
    r.fill("#241812", r.box(seat[0] - 0.13, seat[1] + 0.08, seat[0] + 0.12, seat[1] + 0.13))
    r.fill("#8f9494", r.line(bar[0] - 0.03, bar[1] + 0.14, bar[0] + 0.14, bar[1] + 0.18, 0.035))


def roses(w, a, b, y0, y1, bloom="#d9566a", seed=0.0):
    """A climber on a trellis, in flower."""
    r = w.r
    x0, x1 = w.span(a, b)
    q0, q1 = y0 - w.y0, y1 - w.y0
    for x in np.arange(x0 + 0.05, x1, 0.22):
        r.fill("#e4dcc8", r.box(x, q0, x + 0.035, q1 - 0.1))
    for y in np.arange(q0 + 0.2, q1 - 0.1, 0.24):
        r.fill("#e4dcc8", r.box(x0, y, x1, y + 0.03))
    oh.ivy(w, a, b, y0, y1)
    for _ in range(int((x1 - x0) * (q1 - q0) * 14)):
        x, t = r.rng.uniform(x0 + 0.06, x1 - 0.06), r.rng.uniform(0.05, 0.9)
        y = q0 + (q1 - q0) * t
        if abs(x - (x0 + x1) / 2) > (x1 - x0) * 0.5 * (1.1 - 0.7 * t):
            continue
        r.fill(mix(bloom, "#5a1c28", 0.35), r.oval(x, y - 0.012, 0.060, 0.058))
        r.fill(bloom, r.oval(x, y, 0.050, 0.046))
        r.fill(mix(bloom, "#ffffff", 0.5), r.oval(x - 0.012, y + 0.012, 0.018, 0.016))


def floats(w, a, b, y, sag=0.16, seed=0):
    """Coloured glass balls on a wire: whoever lives here used to make them."""
    r = w.r
    x0, x1 = w.span(a, b)
    n = max(3, int((x1 - x0) / 0.34))
    last = None
    for i in range(n + 1):
        t = i / n
        x, h = x0 + (x1 - x0) * t, y - w.y0 - sag * math.sin(t * math.pi)
        if last:
            r.fill("#3c342a", r.line(*last, x, h, 0.018))
        last = (x, h)
    for i in range(n):
        t = (i + 0.5) / n
        x, h = x0 + (x1 - x0) * t, y - w.y0 - sag * math.sin(t * math.pi) - 0.13
        c, q = ("#3f8f7a", "#c98a2c", "#4f7fc4", "#a8433a", "#7aa04a")[(i * 2 + seed) % 5], 0.085 + 0.025 * ((i * 3) % 2)
        r.light(r.oval(x, h, q * 2, q * 2, 0.9), c, 0.35)
        r.fill(mix(c, "#000000", 0.35), r.oval(x, h, q, q))
        r.fill(c, r.oval(x - 0.008, h + 0.008, q * 0.82, q * 0.82))
        r.fill("#f6f3e6", r.oval(x - q * 0.35, h + q * 0.35, q * 0.22, q * 0.22))


def board(w, a, y, wide, high, text, ground="#f3ead6", ink="#2f3a4a", size=None):
    """A small painted sign screwed to the wall."""
    r = w.r
    x, b = w.x(a), y - w.y0
    r.shade(r.box(x - wide / 2 + 0.03, b - 0.05, x + wide / 2 + 0.05, b + high - 0.03), SOOT, 0.5)
    r.fill(ink, r.box(x - wide / 2, b, x + wide / 2, b + high))
    r.fill(ground, r.box(x - wide / 2 + 0.035, b + 0.035, x + wide / 2 - 0.035, b + high - 0.035))
    lines = text.split("/")
    h = size or (high - 0.10) / len(lines) * 0.72
    for i, t in enumerate(lines):
        r.letters(t, x, b + high - 0.05 - (high - 0.10) / len(lines) * (i + 0.86), h, ink, thick=0.2, thin=0.14, serif=False)


def scraped(w, a, b, y0, y1, new, primer="#b9b4a6"):
    """The part of a wall somebody has got to: scraped, primed, and the first of the new colour."""
    r = w.r
    x0, x1 = w.span(a, b)
    edge = r.noise(0.35, 0.22, 3)
    m = w.box(a, b, y0, y1)
    t = np.clip((r.X - x0) / (x1 - x0), 0, 1)
    if w.x(b) < w.x(a):
        t = 1 - t
    r.fill(primer, m * (t + 0.30 * (edge - 0.5) > 0.0), 0.62)
    r.fill(new, m * (t + 0.35 * (edge - 0.5) > 0.42), 0.88)
    f = (r.Y / 0.15) % 1.0                                                       # the boards show through both
    r.shade(m * (1 - ramp(f, 0.06, 0.48)), SOOT, 0.5)
    r.light(m * ramp(f, 0.62, 0.98), "#ffffff", 0.2)


# ------------------------------------------------------------------ pieces
def wood_deck(r, colour, chalk=False, rug=None):
    """Boards running out from the wall, worn in front of the door. chalk: a child got there first."""
    r.blocks(colour, 0.13, 3.0, 0.012, mix(colour, "#000000", 0.6), vary=0.05, offset=0.0)
    r.mottle(0.5, 0.9, 0.08)
    r.fill(mix(colour, "#cbb892", 0.6), ramp(r.noise(0.16, 0.7, 2), 0.58, 0.84), 0.4)
    if rug:
        x, y, c = rug
        r.fill(c, r.box(x - 0.45, y - 0.28, x + 0.45, y + 0.28))
        r.raised(x - 0.45, y - 0.28, x + 0.45, y + 0.28, 0.05, lit="#e8dcc0", dark="#e8dcc0")
    if chalk:
        x, y = chalk
        for i, c in enumerate(("#f4a9b8", "#a9d4f4", "#f4e7a0", "#b9e8b0")):
            r.fill(c, np.maximum(r.box(x - 0.18, y + i * 0.34, x + 0.18, y + 0.30 + i * 0.34) - r.box(x - 0.15, y + 0.03 + i * 0.34, x + 0.15, y + 0.27 + i * 0.34), 0), 0.8)
        r.fill("#f4e7a0", r.oval(x - 0.75, y + 0.6, 0.16, 0.16), 0.75)
        for i in range(8):
            t = i * math.pi / 4
            r.fill("#f4e7a0", r.line(x - 0.75 + math.cos(t) * 0.20, y + 0.6 + math.sin(t) * 0.20, x - 0.75 + math.cos(t) * 0.30, y + 0.6 + math.sin(t) * 0.30, 0.03), 0.8)


def slab(r):
    """Poured concrete, worn pale where people step, a crack that has been there for years."""
    r.fill("#aaa598")
    r.mottle(0.5, 0.5, 0.12)
    r.shade(ramp(r.noise(0.4, 0.4), 0.5, 0.8), STAIN, 0.35)
    if r.mh > 0.5:
        r.fill("#5a5348", r.line(r.mw * 0.72, 0, r.mw * 0.80, r.mh * 0.5, 0.014), 0.8)
        r.fill("#5a5348", r.line(r.mw * 0.80, r.mh * 0.5, r.mw * 0.74, r.mh, 0.012), 0.7)


def lattice(r, trim):
    """What closes the gap under a porch."""
    r.fill("#2a2622")
    for s in (1, -1):
        r.fill(mix(trim, "#8a8272", 0.35), np.abs(((r.X + s * r.Y) / 0.19) % 1 - 0.5) < 0.17)
    for q in ((0, r.mh - 0.10, r.mw, r.mh), (0, 0, r.mw, 0.07)):
        r.fill(trim, r.box(*q))
    r.shade(r.box(0, r.mh - 0.16, r.mw, r.mh - 0.10), NIGHT, 0.6)
    r.shade((1 - ramp(r.Y, 0.0, r.mh * 0.7)) * r.noise(0.4, 0.2), SOOT, 0.6)


def quilt(r, colours=("#c9553f", "#e8d9b8", "#46627c", "#d9a13f")):
    """A bed from above, pillows along the top edge."""
    n = 5
    a, b = r.mw / n, (r.mh - 0.45) / 6
    for i in range(n):
        for j in range(6):
            r.fill(colours[(i * 2 + j) % len(colours)], r.box(i * a, j * b, i * a + a, j * b + b))
            r.fill(colours[(i + j * 3 + 1) % len(colours)], r.poly([(i * a, j * b), (i * a + a, j * b), (i * a, j * b + b)]), 0.8)
    r.mottle(0.4, 0.4, 0.08)
    r.fill("#efe9dc", r.box(0, r.mh - 0.45, r.mw, r.mh))
    for x in (0.08, r.mw / 2 + 0.04):
        r.raised(x, r.mh - 0.40, x + r.mw / 2 - 0.12, r.mh - 0.07, 0.05)


def rooms(s, st, p):
    """The pieces every one of these houses is furnished from."""
    from mill_glebe_duplex_painted import bookcase, fridge, kitchen_front, worktop
    r = p["room"] = s.place(118, 108, 3.0, 2.75, name="living room wall")
    oh.papered(r, *st["paper"])
    r = p["paper"] = s.place(60, 108, 1.5, 2.75, name="living room paper")
    oh.papered(r, *st["paper"][:3])
    r = p["kitchen"] = s.place(118, 108, 3.0, 2.75, name="kitchen wall")
    oh.papered(r, st["kitchen"], hang=(("tiles", 0, 0), ("shelf", 1.5, 1.95)))
    r = p["tiles"] = s.place(60, 108, 1.5, 2.75, name="kitchen paper")
    oh.papered(r, st["kitchen"], hang=(("tiles", 0, 0),))
    if "bedroom" in st:
        r = p["bedroom"] = s.place(118, 108, 3.0, 2.75, name="bedroom wall")
        oh.papered(r, *st["bedroom"])
        r = p["bedpaper"] = s.place(60, 108, 1.5, 2.75, name="bedroom paper")
        oh.papered(r, *st["bedroom"][:3])
        p["bed"] = s.place(48, 64, 1.45, 2.0, name="bed from above")
        quilt(p["bed"], st.get("quilt", ("#c9553f", "#e8d9b8", "#46627c", "#d9a13f")))
    r = p["sofa"] = s.place(36, 26, 1.1, 0.8, name="sofa")
    r.fill(st["sofa"])
    r.mottle(0.12, 0.12, 0.18)
    r.shade(r.box(0.53, 0, 0.57, 0.8) + r.box(0, 0.36, 1.1, 0.40), NIGHT, 0.4)
    r.light(r.box(0, 0.74, 1.1, 0.8), "#ffffff", 0.2)
    r = p["day"] = s.place(36, 44, 1.2, 1.5, name="window from indoors")
    h = st["front"][0]
    oh.daylight(r, st, h if h.split(":")[0] in ("sheet", "foil", "lace", "drape") else None)
    p["kfront"] = s.place(98, 34, 2.8, 0.94, name="kitchen cupboards")
    kitchen_front(p["kfront"], st.get("cupboards", "#cdd2cf"), st.get("washer", False))
    p["ktop"] = s.place(98, 24, 2.8, 0.66, name="worktop")
    worktop(p["ktop"])
    p["fridge"] = s.place(26, 66, 0.68, 1.84, name="fridge")
    fridge(p["fridge"], st.get("fridge", "#cfd2ce"))
    p["books"] = s.place(44, 70, 1.12, 1.84, name="bookcase")
    bookcase(p["books"])
    p["floor"] = s.place(66, 66, 2.4, 2.4, name="floor indoors")
    oh.planks(p["floor"], st.get("floor", "#a5845d"), 0.15)
    r = p["door"] = s.place(38, 84, 0.96, 2.14, name="front door")
    op.door(r, 0, 0, r.mw, r.mh, st["door"], lights=False)


def outdoors(s, st, p, deck=(3.9, 1.9), rail=1.8, high=0.86, lat=(3.8, 0.55), steps=1.7, stoop=False, **q):
    p["deck"] = s.place(round(deck[0] * 28), round(deck[1] * 28), *deck, name="porch floor")
    slab(p["deck"]) if stoop else wood_deck(p["deck"], st.get("deck", "#8a8172"), **q)
    p["tread"] = s.place(round(steps * 33), 12, steps, 0.34, name="step")
    slab(p["tread"]) if stoop else wood_deck(p["tread"], st.get("deck", "#8a8172"))
    p["tread"].light(p["tread"].box(0, 0.0, steps, 0.05), "#fff4dc", 0.3)
    if lat:
        p["lattice"] = s.place(round(lat[0] * 30), round(lat[1] * 30), *lat, name="lattice under the porch")
        lattice(p["lattice"], st["trim"])
    if rail:
        p["rail"] = s.place(round(rail * 34), round(high * 34), rail, high, name="porch rail")
        oh.railing(p["rail"], st["trim"], kind=st.get("rail", "stick"))
    p["green"] = r = s.place(44, 16, 0.88, 0.30, name="flowers")
    r.fill("#4d6e46")
    r.mottle(0.10, 0.10, 0.5)
    for i in range(22):
        r.fill(st.get("flowers", ("#e8d9c0", "#c0472c", "#8fb060", "#d9a13f"))[i % 4], r.oval(r.rng.uniform(0, 0.88), r.rng.uniform(0.08, 0.3), 0.032, 0.03))
    p["wood"] = s.place(44, 22, 0.92, 0.46, name="planter wood")
    oh.planks(p["wood"], "#7a5b3e", 0.115)
    p["skirt"] = s.place(70, 14, 2.40, 0.50, name="footing")
    op.stone(p["skirt"], st.get("block", "#8f887a"), h=0.25, w=0.5)
    r = p["stack"] = s.place(26, 60, 0.75, 1.75, name="chimney")
    op.brick(r, st["brick"], lively=0.35)
    r.shade(ramp(r.Y, 0.9, 1.75), SOOT, 0.55)
    if st.get("couch"):
        r = p["couch"] = s.place(40, 30, 1.4, 0.8, name="couch left outside")
        c = st["couch"]
        r.fill(c)
        r.fill(mix(c, "#d9c27a", 0.4), ((r.X / 0.2) % 1 < 0.3), 0.6)
        r.fill(mix(c, "#5a2a1c", 0.5), ((r.Y / 0.2) % 1 < 0.25), 0.4)
        r.mottle(0.3, 0.3, 0.2)
        r.shade(r.box(0.68, 0, 0.72, 0.8) + r.box(0, 0.38, 1.4, 0.42), NIGHT, 0.5)
        r.fill("#e2d8bc", r.oval(0.35, 0.55, 0.07, 0.05))
    p.update(oh.swatches(s, dict(trim=st["trim"], concrete="#aaa496", dark="#1f1e1d", steel="#a4a9a8", cream="#ece6d8", ceiling="#e6e0d2",
                                 soffit=st.get("soffit", mix(st["trim"], "#8a9a98", 0.45)), mat=mix(st["door"], "#8a7a60", 0.4))))


# ------------------------------------------------------------------ shapes
def footing(k, uv, x0, x1, z0, z1, low=-0.5, top=0.0):
    for way, a, b, at in (("south", x0, x1, z1), ("north", x0, x1, z0), ("east", z0, z1, x1), ("west", z0, z1, x0)):
        getattr(k, way)(a, b, low, top, at, uv)


def deck(k, r, x0, x1, z0, z1, y, shade=0.80):
    """A porch floor: one face, all of whose corners are in corners, so it is given its shade."""
    oh.even(k, shade, shade, y, y + 1)
    k.up(x0, x1, z0, z1, y, r.uv(0, 0, x1 - x0, z1 - z0))
    k.even[-1][0].append(len(k.quads))


def room(k, pic, p, x0, x1, z0, z1, y0, y1, south=(), north=(), east=(), west=(), start=0):
    """Four papered walls, named for where they stand, the floor and the ceiling."""
    oh.papers(k, pic, "north", x0, x1, z1, y0, y1, south, start)
    oh.papers(k, pic, "south", x0, x1, z0, y0, y1, north, start)
    oh.papers(k, pic, "west", z0, z1, x1, y0, y1, east, start)
    oh.papers(k, pic, "east", z0, z1, x0, y0, y1, west, start)
    oh.floor(k, p["floor"], x0, x1, z0, z1, y0)
    k.down(x0, x1, z0, z1, y1, p["ceiling"].uv())


def hung(k, r, way, mid, at, y0, y1, wide=None):
    """One stretch of a wall with what they put up on it."""
    wide = wide or r.mw
    oh.even(k, 0.86, 0.98, y0, y1)                                               # the same light as the paper round it (oh.papers)
    k.plate(way, mid - wide / 2, mid + wide / 2, y0, y1, at, r.uv((r.mw - wide) / 2, 0, (r.mw + wide) / 2, r.mh), proud=0.012)
    k.even[-1][0].append(len(k.quads))


def seat(k, stuff, way, mid, back, y, w, far, deep=0.80, hits=None):
    """A couch, or a chair if it is narrow; from far off, a box."""
    if not far:
        return oh.couch(k, stuff, way, mid, back, y, w=w, deep=deep, hits=hits)
    d = AWAY[way]
    lo, hi = sorted((back + d * 0.05, back + d * deep * 0.8))
    if way in ("south", "north"):
        k.box(mid - w / 2, mid + w / 2, y, y + 0.66, lo, hi, stuff.uv(), ("S" if d > 0 else "N") + "U")
    else:
        k.box(lo, hi, y, y + 0.66, mid - w / 2, mid + w / 2, stuff.uv(), ("E" if d > 0 else "W") + "U")


def day(k, p, way, at, *windows):
    """Windows seen from indoors: (middle, sill, head, width)."""
    for c, s, h, w in windows:
        k.plate(way, c - w / 2 - 0.08, c + w / 2 + 0.08, s - 0.08, h + 0.08, at, p["day"].uv())


def against(k, way, mid, wide, deep, at, y0, y1, uv, side, top, hits=None, ends=(True, True)):
    """A box with its back to a wall at `at`: its front, two ends and a top whose picture has the wall along its top edge."""
    d = AWAY[way]
    a, b = mid - wide / 2, mid + wide / 2
    f = at + d * deep
    lo, hi = min(at, f), max(at, f)
    getattr(k, way)(a, b, y0, y1, f, uv)
    if way in ("south", "north"):
        if ends[0]:
            k.west(lo, hi, y0, y1, a, side)
        if ends[1]:
            k.east(lo, hi, y0, y1, b, side)
        P = lambda q, z: (q, y1, z)
    else:
        if ends[0]:
            k.north(lo, hi, y0, y1, a, side)
        if ends[1]:
            k.south(lo, hi, y0, y1, b, side)
        P = lambda q, z: (z, y1, q)
    l, r = (b, a) if way in TURNED else (a, b)
    k.quad([P(l, f), P(r, f), P(r, at), P(l, at)], top)
    if hits is not None:
        c, s = (mid, (y0 + y1) / 2, (at + f) / 2), (wide, y1 - y0, deep)
        hits.append((c, s) if way in ("south", "north") else ((c[2], c[1], c[0]), (s[2], s[1], s[0])))


def counter(k, p, way, mid, at, y, hits, wide=2.8, cold=1):
    """The kitchen: cupboards, a worktop, the fridge at one end (cold: +1 or -1, or 0 for none)."""
    against(k, way, mid, wide, 0.62, at, y, y + 0.94, p["kfront"].uv(0, 0, wide, 0.94), p["cream"].uv(), p["ktop"].uv(0, 0, wide, 0.66), hits)
    if cold:
        against(k, way, mid + cold * (wide / 2 + 0.36), 0.68, 0.66, at, y, y + 1.84, p["fridge"].uv(), p["steel"].uv(), p["steel"].uv(), hits)


def bed(k, p, way, mid, at, y, hits):
    against(k, way, mid, 1.45, 2.0, at, y, y + 0.52, p["bed"].uv(0, 0, 1.45, 0.30), p["bed"].uv(0.0, 0.2, 0.3, 0.5), p["bed"].uv(), hits)
    k.plate(way, mid - 0.78, mid + 0.78, y, y + 1.05, at, p["wood"].uv(), proud=0.04)


def books(k, p, way, mid, at, y):
    """A bookcase drawn flat: nobody bumps into it."""
    k.plate(way, mid - 0.56, mid + 0.56, y, y + 1.84, at, p["books"].uv(), proud=0.03)


def planter(k, p, way, mid, at, y, far, wide=0.88, deep=0.34, hits=None, out=0.06):
    d = AWAY[way]
    lo, hi = sorted((at + d * out, at + d * (out + deep)))
    for g, a, b, t in ((0.0, 0.0, 0.5, "green"),) if far else ((0.0, 0.0, 0.34, "wood"), (0.05, 0.34, 0.56, "green")):
        if way in ("south", "north"):
            box = (mid - wide / 2 + g, mid + wide / 2 - g, y + a, y + b, lo + g, hi - g)
            sides = ("S" if d > 0 else "N") + ("U" if far else "EWU")
        else:
            box = (lo + g, hi - g, y + a, y + b, mid - wide / 2 + g, mid + wide / 2 - g)
            sides = ("E" if d > 0 else "W") + ("U" if far else "NSU")
        k.box(*box, p[t].uv(), sides)
    if hits is not None:
        s = (wide, 0.5, deep) if way in ("south", "north") else (deep, 0.5, wide)
        c = (mid, y + 0.25, (lo + hi) / 2) if way in ("south", "north") else ((lo + hi) / 2, y + 0.25, mid)
        hits.append((c, s))


def chimney(k, p, x, z, wide, y0, y1, far, cap=0.10, deep=None):
    deep = deep or wide
    k.box(x - wide / 2, x + wide / 2, y0, y1, z - deep / 2, z + deep / 2, p["stack"].uv(), "NSEW")
    q, h = 0.05, cap
    k.box(x - wide / 2 - q, x + wide / 2 + q, y1, y1 + h, z - deep / 2 - q, z + deep / 2 + q, p["concrete"].uv(), "U" if far else "NSEWUD", uvs={"U": p["dark"].uv()})


def post(k, uv, x, z, y0, y1, far, half=0.08, base=0.0):
    k.box(x - half, x + half, y0, y1, z - half, z + half, uv, "S" if far else "NSEW")
    if base and not far:
        k.box(x - half - 0.04, x + half + 0.04, y0, y0 + base, z - half - 0.04, z + half + 0.04, uv, "NSEWU")
