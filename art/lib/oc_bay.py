"""The two Midwest kit bays (art/kit_mill_bay_painted.py, art/kit_warehouse_bay_painted.py), painted.

Twenty metres each, standing side by side: the front is ONE picture that wraps sideways (brick, grime and the half piers
at its edges are periodic), shown on front and back, so neighbours meet with no seam. Each has two looks: in use, and
long empty (tail "_empty"). Same solid shape as today's kit script, ground floor walked into as before."""
import numpy as np

import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

LIME, FLOOR = "#cfc7b6", 0.08
T, HW, HD = 0.44, 10.0, 20.0
ot.WIDE = 768                                                                   # 20 m across: 38 pixels a metre


def brick(r, colour, empty):
    base = op.rgb(colour)
    if not isinstance(colour, str):
        colour = "#%02x%02x%02x" % tuple(int(v * 255) for v in base)
    op.brick(r, colour, course=0.2, length=0.5, mortar=op.mix(colour, "#d8c4a8", 0.4), lively=0.35)
    r.mottle(2.5, 1.6, 0.08)
    if empty:
        r.shade(1.0, "#55564a", 0.32)                                           # decades of soot, the red gone dull
        r.shade(op.ramp(r.noise(3.0, 6.0), 0.45, 0.75), "#26241c", 0.55)
        r.shade(r.noise(2.0, 3.0) ** 2, "#3a3426", 0.75)
        r.fill(np.clip(base * 1.3, 0, 1), op.ramp(r.noise(2.5, 1.2), 0.66, 0.74), 0.35)     # spalled and repointed
        r.fill("#cbbba6", op.ramp(r.noise(0.9, 2.0), 0.68, 0.86), 0.3)                     # salts
        r.fill("#56603a", op.ramp(r.noise(0.8, 0.5), 0.55, 0.8) * (1 - op.ramp(r.Y, 0.3, 2.2)), 0.55)


def runs(r, n, y, long, empty):
    for _ in range(n * (2 if empty else 1)):
        r.drip(float(r.rng.uniform(0.4, r.mw - 0.4)), y - float(r.rng.uniform(0, 0.6)), float(r.rng.uniform(0.5, 1.0) * long),
               float(r.rng.uniform(0.07, 0.2)), "#2e2620" if empty else "#4a3a30", 0.55 if empty else 0.3)


def boards(r, x0, y0, x1, y1):
    n = max(2, int((y1 - y0) / 0.3))
    h = (y1 - y0) / n
    for i in range(n):
        if r.rng.random() < 0.12:
            continue
        a, tilt = y0 + i * h, float(r.rng.uniform(-0.05, 0.05))
        r.fill(("#8a7a62", "#75654e", "#9a8b72", "#66594a")[int(r.rng.integers(4))],
               r.poly([(x0 - 0.04, a), (x1 + 0.04, a + tilt), (x1 + 0.04, a + tilt + h - 0.04), (x0 - 0.04, a + h - 0.04)]))
        for x in (x0 + 0.12, x1 - 0.12):
            r.fill("#241c14", r.box(x, a + h * 0.4, x + 0.05, a + h * 0.4 + 0.05))


def sashwin(r, cx, y0, w, h, cols, rows, empty, lit=True, day=False, ruin=None):
    """A steel sash window: sill, head, grid. ruin: None, "broken" or "boards" (chosen by chance when empty)."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, y0 + h
    if empty and ruin is None:
        ruin = ("broken", "boards", "broken", "boards", "")[int(r.rng.integers(5))]
    r.shade(r.box(x0 - 0.12, y0 - 0.42, x1 + 0.12, y0 - 0.16), "#2a1c14", 0.45)
    r.fill(LIME, r.box(x0 - 0.12, y0 - 0.16, x1 + 0.12, y0))
    r.fill("#2c3236", r.box(x0 - 0.04, y0, x1 + 0.04, y1 + 0.04))
    op.pane(r, x0, y0, x1, y1, seed_x=cx * 1.3 + y0, lights=lit and not day and not empty,
            blind=0.0 if empty or r.rng.random() > 0.3 else float(r.rng.uniform(0.2, 0.5)))
    if day:
        r.light(r.box(x0, y0, x1, y1), "#dceaf2", 0.55)
    if empty:
        r.fill("#77725e", r.box(x0, y0, x1, y1), 0.5)
    cw, ch = w / cols, h / rows
    if ruin == "broken":
        for _ in range(int(r.rng.integers(6, 14))):
            i, j = int(r.rng.integers(cols)), int(r.rng.integers(rows))
            a, b = x0 + i * cw, y0 + j * ch
            r.fill("#090a0b", r.poly([(a, b), (a + cw, b + ch * 0.2), (a + cw * 0.7, b + ch), (a + cw * 0.15, b + ch * 0.8)]))
    for i in range(1, cols):
        r.fill("#3c464b", r.box(x0 + i * cw - 0.03, y0, x0 + i * cw + 0.03, y1))
    for j in range(1, rows):
        r.fill("#3c464b", r.box(x0, y0 + j * ch - 0.03, x1, y0 + j * ch + 0.03))
    r.shade(r.box(x0, y1 - 0.2, x1, y1), "#0c1014", 0.5)
    if ruin == "boards":
        boards(r, x0, y0, x1, y1)


def pier(r, cx, w, y0, y1, colour, empty):
    r.shade(r.box(cx + w / 2, y0, cx + w / 2 + 0.22, y1), "#2a1810", 0.5)
    r.fill(colour, r.box(cx - w / 2, y0, cx + w / 2, y1), 0.55)
    r.light(r.box(cx - w / 2, y0, cx - w / 2 + 0.07, y1), "#ffd8b8", 0.45)


def course(r, y, high=0.22):
    r.shade(r.box(0, y - high / 2 - 0.2, r.mw, y - high / 2), "#2a1810", 0.45)
    r.fill(LIME, r.box(0, y - high / 2, r.mw, y + high / 2))
    r.shade(r.box(0, y - high / 2, r.mw, y + high / 2) * r.noise(0.8, 0.2), "#7a6a50", 0.45)


def roofing(r, empty, seams=2.5):
    op.tar(r, seams=seams)
    r.shade(1.0, "#35363a", 0.3)
    if empty:
        for _ in range(9):
            a, b = float(r.rng.uniform(1, r.mw - 5)), float(r.rng.uniform(0.3, max(1.0, r.mh - 4)))
            c = ("#1e1d1c", "#7d7970", "#59483a", "#232221")[int(r.rng.integers(4))]
            r.fill(c, r.box(a, b, a + float(r.rng.uniform(1.5, 4)), b + float(r.rng.uniform(1.5, 4)), 0.1))
        r.fill("#66703f", op.ramp(r.noise(3.0, 3.0), 0.6, 0.8), 0.5)


def floorboards(r, empty, concrete=True):
    r.fill("#8d8a80")
    r.mottle(2.0, 2.0, 0.14)
    for x in np.arange(0, r.mw, 4.0):
        r.shade(r.box(x, 0, x + 0.08, r.mh), "#3a342c", 0.5)
    for y in np.arange(0, r.mh, 6.5):
        r.shade(r.box(0, y, r.mw, y + 0.08), "#3a342c", 0.5)
    r.shade(r.box(r.mw * 0.36, 0, r.mw * 0.64, r.mh) * r.noise(1.0, 4.0), "#4a3c2a", 0.35)
    if empty:
        r.shade(r.noise(2.5, 2.5) ** 2, "#2e2a20", 0.8)
        for _ in range(140):
            x, y = float(r.rng.uniform(0, r.mw)), float(r.rng.uniform(0, r.mh))
            r.fill(("#9a5a42", "#c9c2b0", "#57452f")[int(r.rng.integers(3))], r.box(x, y, x + 0.4, y + 0.22))


def ceiling(r, empty):
    """Plank deck and the heavy beams over the two post rows."""
    r.fill("#6e4e31")
    r.mottle(1.5, 0.4, 0.16)
    for y in np.arange(0, r.mh, 0.5):
        r.shade(r.box(0, y, r.mw, y + 0.07), "#201208", 0.5)
    for y in np.arange(3.2, r.mh, 6.5):
        r.fill("#4c3420", r.box(0, y - 0.22, r.mw, y + 0.22))
    for x in (0.25, 0.75):
        r.fill("#3e2a18", r.box(r.mw * x - 0.3, 0, r.mw * x + 0.3, r.mh))
    if empty:
        r.shade(r.noise(2.0, 2.0) ** 2, "#14100a", 0.75)
        r.fill("#0b0a09", op.ramp(r.noise(1.5, 1.5), 0.76, 0.8))


def timber(r, empty):
    r.fill("#6e4e31")
    r.mottle(0.1, 1.0, 0.2)
    for x in (0.1, 0.27):
        r.shade(r.box(x, 0, x + 0.02, r.mh), "#1c1006", 0.55)
    r.fill("#353c40", r.box(0, r.mh - 0.45, r.mw, r.mh - 0.25))
    if empty:
        r.shade(r.noise(0.3, 1.0), "#1e1a12", 0.5)


# ---------------------------------------------------------------- the parapet: a slope from the outer edge down to the roof
def parapet(t, r_cope, y_roof, y_top, edge):
    a, c, d = HW - T, HD - T, HD + edge
    for k in (1, -1):
        sh.shape(t, r_cope, [(-HW * k, y_top, d * k), (HW * k, y_top, d * k), (a * k, y_roof, c * k), (-a * k, y_roof, c * k)],
                 [(0, 0), (20, 0), (19.5, 0.9), (0.5, 0.9)])
        sh.shape(t, r_cope, [(HW * k, y_top, d * k), (HW * k, y_top, -d * k), (a * k, y_roof, -c * k), (a * k, y_roof, c * k)],
                 [(0, 0), (20, 0), (19.5, 0.9), (0.5, 0.9)])


def doorway(t, way, holes, r_jamb, inner_top):
    """The jambs of each opening through the wall, and a head splayed up to the ceiling indoors."""
    k = 1 if way == "south" else -1
    z, zi = HD * k, (HD - T) * k
    for m, w, sill, head in holes:
        a, b = m - w / 2, m + w / 2
        for x, side in ((a, "east"), (b, "west")):
            t.face(side, min(z, zi), max(z, zi), sill, head, x, r_jamb, whole=True)
        p, q = (a, b) if k > 0 else (b, a)
        sh.shape(t, r_jamb, [(q, head, z), (p, head, z), (p, inner_top, zi), (q, inner_top, zi)],
                 [(0, 0), (0.44, 0), (0.44, 1.2), (0, 1.2)], 0.6)


def shell(t, p, y_roof, y_top, edge, ceil, front, back, far):
    """Front, back and ends outside; returns nothing drawn inside."""
    t.stretch = True
    for way, z, holes, k in (("south", HD, front, 1), ("north", -HD, back, -1)):
        if far or not holes:
            t.face(way, -HW, HW, 0, y_top, z, p["front"], Y0=0)
            continue
        head = holes[0][3]                                                      # one face over every door, piers between
        t.face(way, -HW, HW, head, y_top, z, p["front"], Y0=0)
        edges = [-HW] + [x for m, w, _, _ in sorted(holes) for x in (m - w / 2, m + w / 2)] + [HW]
        for a, b in zip(edges[::2], edges[1::2]):
            t.face(way, a, b, 0, head, z, p["front"], -HW, HW, Y0=0)
    for way, x in (("east", HW), ("west", -HW)):
        t.face(way, -HD, HD, 0, y_top, x, p["end"], ground=False)
    t.flat_up(-HW + T, HW - T, -HD + T, HD - T, y_roof, p["roof"], whole=True)
    parapet(t, p["cope"], y_roof, y_top, edge)
    if edge:
        for way, z in (("south", HD + edge), ("north", -HD - edge)):
            y = y_top - 0.55
            a, b = (HD, z) if z > 0 else (z, -HD)
            t.face(way, -HW, HW, y, y_top, z, p["cornice"], ground=False)
            t.flat_up(-HW, HW, a, b, y, p["cornice"], down=True, whole=True)
            for side, x in (("east", HW), ("west", -HW)):
                t.face(side, a, b, y, y_top, x, p["cornice"], ground=False)


def inside(t, p, ceil, front, back):
    t.inside()
    t.flat_up(-HW + T, HW - T, -HD + T, HD - T, FLOOR + 0.03, p["floor"], whole=True)
    t.flat_up(-HW + T, HW - T, -HD + T, HD - T, ceil, p["ceiling"], down=True, whole=True)
    for way, z, holes in (("north", HD - T, front), ("south", -HD + T, back)):
        t.wall(way, z, -HW, HW, FLOOR, ceil, p["within"], [(m, w, sill, ceil) for m, w, sill, _ in holes], Y0=0)
    for way, x in (("east", -HW + T), ("west", HW - T)):
        t.face(way, -HD + T, HD - T, FLOOR, ceil, x, p["end"], Y0=0, ground=False)
    for way, holes in (("south", front), ("north", back)):
        doorway(t, way, holes, p["jamb"], ceil)


def posts(t, p, xs, ceil):
    """Each post one slanting board seen from both sides: four triangles, seen from anywhere on the floor."""
    for cx in xs:
        for cz in (-13.0, -6.5, 0.0, 6.5, 13.0):
            k = 1 if cx < 0 else -1
            cv.thin(t, p["post"], [(cx - 0.17, FLOOR, cz - 0.17 * k), (cx + 0.17, FLOOR, cz + 0.17 * k),
                                   (cx + 0.17, ceil, cz + 0.17 * k), (cx - 0.17, ceil, cz - 0.17 * k)],
                    [(0, 0), (0.48, 0), (0.48, 4.0), (0, 4.0)])


def common(s, p, st, brick_c, trim, top, ceil_name="ceiling"):
    empty = st["empty"]
    p["end"] = r = ot.strip(s, "end wall", 20.0, top, 20)
    brick(r, op.mix(brick_c, "#3a1c14", 0.2), empty)
    course(r, 4.6)
    runs(r, 9, top, 7.0, empty)
    ot.foot(r, 0.4)
    p["roof"] = r = ot.block(s, "roof", 19.12, 39.12, wide=216)
    roofing(r, empty)
    p["cope"] = r = ot.strip(s, "parapet", 20.0, 0.9, 30)
    r.fill("#b9b0a0")
    r.mottle(1.5, 0.4, 0.14)
    for x in np.arange(0, 20, 1.25):
        r.shade(r.box(x, 0, x + 0.05, 0.9), "#4a4034", 0.6)
    r.fill(trim, r.box(0, 0.4, 20, 0.9), 0.75)
    if empty:
        r.shade(r.noise(0.8, 0.3), "#38321f", 0.6)
    p["jamb"] = r = ot.block(s, "jamb", 0.44, 3.2, 40)
    brick(r, brick_c, empty)
    r.shade(1.0, "#2a1c14", 0.25)
    p["post"] = r = ot.block(s, "post", 0.48, 4.0, 40)
    timber(r, empty)
    p["floor"] = r = ot.block(s, "floor", 19.12, 39.12, wide=240)
    floorboards(r, empty)
    p["ceiling"] = r = ot.block(s, "ceiling", 19.12, 39.12, wide=240)
    ceiling(r, empty)


# ---------------------------------------------------------------- the mill
M_BRICK, M_TRIM = "#8c4839", "#a45744"
M_TOP, M_ROOF, M_CEIL = 25.4, 24.64, 4.04
M_FRONT = [(-2.5, 2.4, FLOOR, 2.88)]
M_BACK = [(2.5, 2.4, FLOOR, 2.88)]


def mill_paint(s, st):
    empty, p = st["empty"], {}
    p["front"] = r = ot.strip(s, "mill front", 20.0, M_TOP, 38)
    brick(r, M_BRICK, empty)
    for x in (0.0, 5.0, 10.0, 15.0, 20.0):
        pier(r, x, 0.88, 0, M_TOP - 0.55, M_TRIM, empty)
    for k in range(6):
        y = (0.08, 4.4, 8.4, 12.4, 16.4, 20.4)[k]
        y0, h = (1.05, 2.6) if k == 0 else (y + 0.72, 2.5)
        for cx in (2.5, 7.5, 12.5, 17.5):
            if k == 0 and cx == 7.5:
                continue
            r.fill(M_TRIM, r.oval(cx, y0 + h, 1.55, 0.5) * r.box(cx - 2, y0 + h, cx + 2, y0 + h + 0.6))
            r.fill(LIME, r.box(cx - 0.16, y0 + h + 0.14, cx + 0.16, y0 + h + 0.58))
            sashwin(r, cx, y0, 2.7, h, 3, 4, empty, ruin=("boards" if empty and k == 0 else None))
    course(r, 4.4)
    course(r, 20.4)
    for x in np.arange(0.5, 20, 1.0):                                           # corbels
        r.shade(r.box(x - 0.14, M_TOP - 1.0, x + 0.18, M_TOP - 0.62), "#241008", 0.55)
        r.fill(M_TRIM, r.box(x - 0.14, M_TOP - 0.84, x + 0.14, M_TOP - 0.55))
    r.fill(LIME, r.box(6.12, 2.88, 8.88, 3.16))                                 # the doorway's surround
    r.fill(M_TRIM, r.box(6.55, 3.16, 8.45, 3.34))
    for x in (6.12, 8.7):
        r.fill(LIME, r.box(x, FLOOR, x + 0.18, 2.88))
    runs(r, 14, M_TOP - 0.6, 6.0, empty)
    runs(r, 6, 4.2, 2.5, empty)
    ot.foot(r, 0.45)
    p["within"] = r = ot.strip(s, "mill inside", 20.0, M_CEIL, 30)
    brick(r, "#a0685a", empty)
    for cx in (2.5, 7.5, 17.5):
        sashwin(r, cx, 1.05, 2.7, 2.6, 3, 4, empty, day=True, ruin=("boards" if empty else None))
    for x in (10.45, 13.75):                                                    # the steel door leaves, swung open flat
        r.fill("#3b4744", r.box(x, FLOOR, x + 1.1, 2.82))
        r.raised(x + 0.1, 0.3, x + 1.0, 2.6, 0.05)
        r.fill("#1c2220", r.box(x + 0.45, 1.3, x + 0.65, 1.42))
        r.drip(x + 0.6, 2.8, 2.0, 0.2, "#8a4a26", 0.6 if empty else 0.25)
    r.shade(op.ramp(r.Y, M_CEIL - 0.8, M_CEIL), "#2a1c10", 0.6)
    common(s, p, st, M_BRICK, M_TRIM, M_TOP)
    # A blind party wall, two repeats along its 40 m. Recessed brick panels
    # between the piers and iron louvres under the eaves. Keep the lower
    # courses plain where this strip also lines the ground floor.
    r = p["end"]
    for x in (0.0, 5.0, 10.0, 15.0, 20.0):
        pier(r, x, 0.88, 4.7, M_TOP, M_TRIM, empty)
    for x in (2.5, 7.5, 12.5, 17.5):
        for y in (5.0, 12.8):
            r.shade(r.box(x - 1.75, y, x + 1.75, y + 7.0), "#391e19", 0.25)
            r.shade(r.box(x - 1.75, y + 6.66, x + 1.75, y + 7.0), "#211812", 0.6)
            r.light(r.box(x - 1.82, y - 0.15, x + 1.82, y), LIME, 0.52)
        r.fill("#282322", r.box(x - 1.05, 21.6, x + 1.05, 23.6))
        for n in range(8):
            y = 21.65 + n * 0.24
            r.fill("#694638" if empty else "#555a57", r.box(x - 0.95, y, x + 0.95, y + 0.14))
            r.light(r.box(x - 0.95, y, x + 0.95, y + 0.05), LIME, 0.4)
        r.fill(LIME, r.box(x - 1.2, 21.44, x + 1.2, 21.6))
    course(r, 20.4)
    p["cornice"] = r = ot.strip(s, "cornice", 20.0, 0.55, 38)
    brick(r, M_TRIM, empty)
    r.fill(LIME, r.box(0, 0.38, 20, 0.55))
    r.shade(r.box(0, 0, 20, 0.14), "#2a1008", 0.6)
    p["monitor"] = r = ot.strip(s, "clerestory", 20.0, 1.9, 38)
    brick(r, "#693428", empty)
    r.fill("#353c40", r.box(0, 0.45, 20, 1.75))
    for i, x in enumerate(np.arange(0.0, 20, 2.5)):
        op.pane(r, x + 0.08, 0.53, x + 2.42, 1.67, seed_x=x, lights=not empty)
        if empty:
            r.fill("#6a6654", r.box(x + 0.08, 0.53, x + 2.42, 1.67), 0.4)
            if i % 3 == 1:
                boards(r, x + 0.08, 0.53, x + 2.42, 1.67)
            else:
                r.fill("#090a0b", r.poly([(x + 0.4, 0.6), (x + 1.3, 0.8), (x + 0.9, 1.6)]))
        r.fill("#353c40", r.box(x + 1.22, 0.53, x + 1.28, 1.67))
    p["slope"] = r = ot.strip(s, "monitor roof", 20.0, 4.9, 16)
    roofing(r, empty, seams=1.25)
    p["hopper"] = r = ot.block(s, "hopper", 2.6, 3.4, 40)
    r.fill("#5c6064")
    body = r.box(0.15, 1.4, 2.45, 3.3) + r.poly([(0.15, 1.4), (1.0, 0.65), (1.6, 0.65), (2.45, 1.4)])
    r.fill("#8b9499", body)
    r.light(r.box(0.55, 0.7, 0.95, 3.3) * body, "#e8f0f0", 0.45)
    r.shade(r.box(1.8, 0.7, 2.45, 3.3) * body, "#1c2428", 0.5)
    for y in (1.4, 2.35, 3.25):
        r.fill("#4a5054", r.box(0.15, y, 2.45, y + 0.08))
    for x in (0.3, 2.15):
        r.fill("#565c60", r.box(x, 0.0, x + 0.14, 1.35))
    r.drip(1.3, 3.2, 2.4, 0.3, "#8a4a26", 0.8 if empty else 0.35)
    if empty:
        r.shade(r.noise(0.5, 0.8), "#4a2c14", 0.7)
    return p


def mill_model(t, p, st, far):
    shell(t, p, M_ROOF, M_TOP, 0.0 if far else 0.45, M_CEIL, M_FRONT, M_BACK, far)
    base, eave = M_ROOF, 26.55
    for way, z in (("south", 4.3), ("north", -4.3)):
        t.face(way, -HW, HW, base, eave, z, p["monitor"], ground=False)
    for way, x in (("east", HW), ("west", -HW)):
        t.face(way, -4.3, 4.3, base, eave, x, p["end"], Y0=base - 8.0, ground=False)
    for k in (1, -1):
        sh.shape(t, p["slope"], [(-HW * k, eave, 4.7 * k), (HW * k, eave, 4.7 * k), (HW * k, 27.9, 0), (-HW * k, 27.9, 0)],
                 [(0, 0), (20, 0), (20, 4.9), (0, 4.9)])
        sh.shape(t, p["end"], [(HW * k, eave, 4.7 * k), (HW * k, eave, -4.7 * k), (HW * k, 27.9, 0)], [(0, 9), (9.4, 9), (4.7, 10.35)])
    if far:
        return
    inside(t, p, M_CEIL, M_FRONT, M_BACK)
    posts(t, p, (-5.0, 5.0), M_CEIL)
    for x in (-7.6, 7.6):
        for z in (-9.5, 0.0, 9.5):
            sh.round_wall(t, p["hopper"], x, z, 1.5, FLOOR, 3.48, 3, turn=np.pi / 6 if x < 0 else np.pi * 7 / 6)


# ---------------------------------------------------------------- the warehouse
W_BRICK, W_TRIM = "#9d6d4e", "#b37e5b"
W_TOP, W_ROOF, W_CEIL = 17.0, 16.24, 4.24
BAYS = (3.4, 10.0, 16.6)
W_FRONT = [(-6.6, 3.2, FLOOR, 3.28), (0.0, 3.2, FLOOR, 3.28)]
W_BACK = [(0.0, 3.2, FLOOR, 3.28)]


def shutter(r, cx, empty):
    r.fill("#353d42", r.box(cx - 1.74, FLOOR, cx + 1.74, 3.56))
    r.fill("#737a7f", r.box(cx - 1.6, FLOOR, cx + 1.6, 3.28))
    for y in np.arange(0.35, 3.2, 0.3):
        r.shade(r.box(cx - 1.6, y, cx + 1.6, y + 0.07), "#1c2226", 0.55)
        r.light(r.box(cx - 1.6, y + 0.07, cx + 1.6, y + 0.12), alpha=0.25)
    r.shade(r.box(cx - 1.6, FLOOR, cx + 1.6, 1.2) * r.noise(0.5, 0.4), "#7a4a2a", 0.85 if empty else 0.35)
    if empty:
        r.shade(r.box(cx - 1.6, FLOOR, cx + 1.6, 3.28) * r.noise(0.6, 1.4), "#6a3818", 0.7)
        r.fill("#0c0b0a", r.poly([(cx + 0.4, FLOOR), (cx + 1.6, FLOOR), (cx + 1.6, 0.8), (cx + 1.0, 0.45)]))


def warehouse_paint(s, st):
    empty, p = st["empty"], {}
    p["front"] = r = ot.strip(s, "warehouse front", 20.0, W_TOP, 38)
    brick(r, W_BRICK, empty)
    for x in (0.0, 5.0, 10.0, 15.0, 20.0):
        pier(r, x, 0.9, 4.72, W_TOP - 0.55, W_TRIM, empty)
    for y in (4.6, 8.4, 12.2):
        for cx in (2.5, 7.5, 12.5, 17.5):
            r.fill("#353d42", r.box(cx - 1.59, y + 2.95, cx + 1.59, y + 3.15))
            sashwin(r, cx, y + 0.8, 2.9, 2.15, 4, 3, empty)
    course(r, 4.6, 0.24)
    course(r, W_TOP - 0.62, 0.16)
    r.fill(W_TRIM, r.box(0, W_TOP - 0.52, 20, W_TOP), 0.8)
    r.fill(LIME, r.box(0, W_TOP - 0.16, 20, W_TOP))
    for cx in BAYS:
        shutter(r, cx, empty)
        r.fill("#353d42", r.box(cx - 1.78, 3.28, cx + 1.78, 3.56))
        for side in (-1.68, 1.68):                                              # yellow pier guards
            r.fill("#d4a42c", r.box(cx + side - 0.09, FLOOR, cx + side + 0.09, 1.23), 0.6 if empty else 1.0)
            r.fill("#2a2622", r.box(cx + side - 0.09, 0.55, cx + side + 0.09, 0.75))
    for x in (2.5, 7.5, 12.5, 17.5):                                            # the canopy's tie rods, painted
        r.shade(r.line(x + 0.25, 4.9, x + 0.25, 3.9, 0.07), "#241810", 0.45)
        r.fill("#353d42", r.line(x, 4.95, x, 3.95, 0.08))
    r.shade(r.box(0, 2.6, 20, 3.84) * op.ramp(r.Y, 2.6, 3.84), "#241810", 0.5)
    runs(r, 12, W_TOP - 0.7, 5.0, empty)
    ot.foot(r, 0.45)
    p["within"] = r = ot.strip(s, "warehouse inside", 20.0, W_CEIL, 30)
    brick(r, "#ae8466", empty)
    for cx in BAYS:
        shutter(r, cx, empty)
    r.shade(op.ramp(r.Y, W_CEIL - 0.8, W_CEIL), "#2a1c10", 0.6)
    common(s, p, st, W_BRICK, W_TRIM, W_TOP)
    p["canopy"] = r = ot.strip(s, "canopy", 20.0, 1.7, 30)
    r.fill("#3a4045")
    r.mottle(2.0, 0.8, 0.16)
    for x in np.arange(0, 20, 1.0):
        r.shade(r.box(x, 0, x + 0.12, 1.7), "#10141a", 0.5)
    r.light(r.box(0, 0.0, 20, 0.12), "#c8d0d4", 0.5)
    for _ in range(14 if empty else 4):
        r.drip(float(r.rng.uniform(0.5, 19.5)), 1.6, 1.5, 0.4, "#8a4a26", 0.75)
    if empty:
        r.fill("#140f0c", op.ramp(r.noise(1.2, 0.8), 0.72, 0.76))
    p["crate"] = r = ot.block(s, "crates", 2.3, 2.4, 40)
    r.fill("#805e36")
    for y0, y1, x0, x1 in ((0.0, 1.3, 0.0, 2.3), (1.34, 2.4, 0.3, 2.0)):
        r.fill("#a37b4b", r.box(x0 + 0.04, y0 + 0.04, x1 - 0.04, y1 - 0.04))
        for y in np.arange(y0 + 0.3, y1, 0.3):
            r.shade(r.box(x0, y, x1, y + 0.03), "#2a1808", 0.55)
        r.fill("#69492c", r.line(x0 + 0.15, y0 + 0.1, x1 - 0.15, y1 - 0.1, 0.12))
        for x in (x0, x1 - 0.14):
            r.fill("#69492c", r.box(x, y0, x + 0.14, y1))
        r.shade(r.box(x0, y0, x1, y0 + 0.12), "#1c1006", 0.5)
    r.fill("#e8e0cf", r.box(1.4, 0.75, 1.85, 1.05), 0.4 if empty else 1.0)
    if empty:
        r.shade(r.noise(0.5, 0.5), "#24201a", 0.65)
    return p


def warehouse_model(t, p, st, far):
    shell(t, p, W_ROOF, W_TOP, 0.0, W_CEIL, W_FRONT, W_BACK, far)
    for k in (1, -1):
        wall, out = HD * k, (HD + 1.6) * k
        uv = [(0, 0), (20, 0), (20, 1.7), (0, 1.7)]
        sh.shape(t, p["canopy"], [(-HW * k, 3.9, out), (HW * k, 3.9, out), (HW * k, 4.1, wall), (-HW * k, 4.1, wall)], uv)
        if not far:
            sh.shape(t, p["canopy"], [(-HW * k, 3.76, wall), (HW * k, 3.76, wall), (HW * k, 3.9, out), (-HW * k, 3.9, out)], uv, 0.55)
    if far:
        return
    inside(t, p, W_CEIL, W_FRONT, W_BACK)
    posts(t, p, (-4.2, 4.2), W_CEIL)
    for cz in (-9.5, -3.5, 2.5, 8.5):
        x0, x1, z0, z1 = 6.05, 8.3, cz - 1.12, cz + 1.12
        a, b, c, d = 6.4, 7.9, cz - 0.7, cz + 0.8
        low, top = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)], [(a, d), (b, d), (b, c), (a, c)]
        for i in range(4):
            j = (i + 1) % 4
            sh.shape(t, p["crate"], [(low[i][0], FLOOR, low[i][1]), (low[j][0], FLOOR, low[j][1]), (top[j][0], 2.38, top[j][1]), (top[i][0], 2.38, top[i][1])],
                     [(0, 0), (2.3, 0), (2.0, 2.4), (0.3, 2.4)])
        sh.shape(t, p["crate"], [(q[0], 2.38, q[1]) for q in top], [(0.4, 1.4), (1.9, 1.4), (1.9, 2.35), (0.4, 2.35)])


def make(file, today, paint, model, notes):
    ot.build(file, today, {"": {"seed": 1909, "empty": False}, "_empty": {"seed": 1932, "empty": True}}, paint, model, notes)
