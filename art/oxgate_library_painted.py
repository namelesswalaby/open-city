"""Oxgate's Carnegie library, painted: buff brick, arched windows and the reading room's books are pictures.

Run with:  python3 art/build.py oxgate_library_painted
Today's shape and solid (art/oxgate_library.py), the wedge on its lot. A librarian runs it: the frieze is blank, a
returns cart has been left by the desk, lamps are on at two tables and somebody has not pushed a chair back.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_civic as cv
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oxgate_library import EAVE_Y, FLOOR_Y, PORTICO_D, STEP_RUN, STEPS, T, _grow, _inside, _point, _wedge

BUFF = "#b5865a"
hall, front, d, inward = _wedge()
HALL = cv.ordered(hall)
FRONT = next(i for i, (a, b) in enumerate(zip(HALL, HALL[1:] + HALL[:1])) if {a, b} == set(front))
FA, FB = HALL[FRONT], HALL[(FRONT + 1) % len(HALL)]
FLEN = ((FB[0] - FA[0]) ** 2 + (FB[1] - FA[1]) ** 2) ** 0.5
MID = ((FA[0] + FB[0]) / 2, (FA[1] + FB[1]) / 2)
FWIN = [u for u in (FLEN / 2 - 9.0, FLEN / 2 - 5.5, FLEN / 2 + 5.5, FLEN / 2 + 9.0) if 1.6 < u < FLEN - 1.6]
DOOR = [(FLEN / 2, 2.6, FLOOR_Y, FLOOR_Y + 3.2)]
DESK = _point(MID, d, inward, 0.0, -4.0)
HIGH = EAVE_Y - 0.28


def at(along, out):
    return _point(MID, d, inward, along, out)


def rect(a0, a1, o0, o1):
    return [at(a0, o0), at(a1, o0), at(a1, o1), at(a0, o1)]


def furniture():
    """Where today's script puts its tables and bookstacks."""
    inner = _grow(hall, -(T + 1.2))
    tables, stacks = [], []
    fits = lambda x, z, hx, hz: all(_inside(inner, x + i * hx, z + j * hz) for i in (-1, 1) for j in (-1, 1))
    for x in (-8.0, 0.0, 8.0):
        for z in (8.0, 13.0):
            if len(tables) < 4 and fits(x, z, 2.6, 1.6) and abs(x - DESK[0]) + abs(z - DESK[1]) > 5.0:
                tables.append((x, z))

    def clear(x, z):
        return not any(abs(x - ox) < 0.45 + ax + 1.2 and abs(z - oz) < 3.0 + az + 1.2
                       for ox, oz, ax, az in [(DESK[0], DESK[1], 2.4, 0.7)] + [(x2, z2, 2.6, 1.6) for x2, z2 in tables])
    for z in (-4.0, -2.0, -1.0, 0.0, 1.0):
        xs = [k / 10.0 for k in range(-130, 131, 26) if fits(k / 10.0, z, 0.45, 3.0) and clear(k / 10.0, z)]
        if len(xs) >= 3:
            stacks = [(x, z) for x in xs[:5]]
            break
    return tables, stacks


def wall_picture(r, length, windows, door=None):
    cv.brickwork(r, BUFF)
    for u in windows:
        cv.arched(r, u, 2.85, 2.2, 4.1)
    cv.limestone(r.cut(0, 0, length, FLOOR_Y - 0.1, name="basement"), 1.3, 0.55, "#b2aa99")
    base = r.box(0, 0, length, FLOOR_Y - 0.1)
    for k in range(1, 4):
        r.shade(r.box(0, 0.42 * k, length, 0.42 * k + 0.08) * base, "#3c3226", 0.5)
    for u in windows:                                                            # the basement lights
        r.fill("#d6cfc0", r.box(u - 0.75, 0.35, u + 0.75, 1.25))
        ot.glazing(r, u - 0.6, 0.48, u + 0.6, 1.12, 3, lit=False)
    cv.band(r, FLOOR_Y - 0.15, FLOOR_Y + 0.1)
    cv.pilaster(r, 0.3, 0.6, FLOOR_Y + 0.1, HIGH, "#d6cfc0")
    cv.pilaster(r, length - 0.3, 0.6, FLOOR_Y + 0.1, HIGH, "#d6cfc0")
    cv.band(r, HIGH - 0.5, HIGH, "#d6cfc0")
    if door:
        u = door
        r.fill("#e6e1d4", r.box(u - 1.8, FLOOR_Y, u + 1.8, FLOOR_Y + 4.95))
        for side in (-1, 1):
            cv.pilaster(r, u + side * 1.56, 0.44, FLOOR_Y, FLOOR_Y + 4.7, "#e6e1d4")
        ot.glazing(r, u - 1.25, FLOOR_Y + 3.5, u + 1.25, FLOOR_Y + 4.4, 4)
    cv.grime(r, int(length / 4))


def paint(s, st):
    p = {}
    for i, (a, b) in enumerate(zip(HALL, HALL[1:] + HALL[:1])):
        L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        p["out%d" % i] = r = ot.block(s, "wall %d" % i, L, HIGH, 24)
        if i == FRONT:
            wall_picture(r, L, FWIN, FLEN / 2)
        else:
            n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 5.5)
            wall_picture(r, L, [L * (k + 1) / (n + 1) for k in range(n)])
    p["lime"] = r = ot.strip(s, "dressed", 6.0, 0.6, 50)
    cv.limestone(r, 1.5, 0.6, "#ded8ca")
    r.shade(r.box(0, 0.12, 6.0, 0.2), "#6a5e4c", 0.45)
    p["cornice"] = r = ot.strip(s, "cornice", 4.0, 0.56, 70)
    r.fill("#e2ddd0")
    r.mottle(1.0, 0.3, 0.07)
    for k in range(16):
        r.fill("#c4bcaa", r.box(0.25 * k, 0.08, 0.25 * k + 0.14, 0.24))
        r.shade(r.box(0.25 * k + 0.14, 0.0, 0.25 * k + 0.2, 0.24), "#3a2c22", 0.4)
    r.shade(r.box(0, 0.24, 4.0, 0.3), "#4a4030", 0.5)
    p["roof"] = r = ot.block(s, "roof", 32.0, 37.0, 7)
    r.fill("#7c4738")
    r.mottle(4.0, 3.0, 0.12)
    r.mottle(0.5, 0.5, 0.09)
    p["copper"] = r = ot.strip(s, "copper", 4.0, 2.2, 50)
    r.fill("#4e8770")
    r.mottle(0.8, 1.4, 0.14)
    for k in range(8):
        r.shade(r.box(0.5 * k, 0, 0.5 * k + 0.05, 2.2), "#16302a", 0.6)
        r.drip(0.5 * k + 0.25, 2.2, float(r.rng.uniform(0.6, 1.8)), 0.18, "#a8c8b4", 0.4)
    p["lantern"] = r = ot.block(s, "lantern", 7.6, 1.2, 36)
    r.fill("#4e8770")
    r.mottle(1.0, 0.5, 0.12)
    for k in range(8):
        ot.glazing(r, 0.45 + 0.85 * k, 0.2, 1.15 + 0.85 * k, 0.95, 1, "#2c3a34")
    p["stone"] = r = ot.strip(s, "rusticated", 4.0, 2.1, 40)
    cv.limestone(r, 1.3, 0.42, "#b2aa99")
    cv.grime(r, 2, 1.0)
    p["step"] = r = ot.flat(s, "step", "#d9d3c5", 0.09, 96, 96, (2.0, 2.0))
    p["tread"] = r = ot.strip(s, "riser", 8.6, 0.2, 60)
    r.fill("#c9c2b2")
    r.mottle(0.8, 0.2, 0.1)
    r.light(r.box(0, 0.14, 8.6, 0.2), alpha=0.6)
    r.shade(r.box(0, 0.0, 8.6, 0.06), "#4a4030", 0.55)
    p["column"] = r = ot.strip(s, "column", 2.5, 5.5, 40)
    r.fill("#e6e1d4")
    for k in range(10):
        r.shade(r.box(0.25 * k, 0.5, 0.25 * k + 0.09, 5.1), "#8a806c", 0.4)
    for y in (0.0, 5.05):
        r.shade(r.box(0, y + 0.4, 2.5, y + 0.48), "#4a4030", 0.5)
    r.mottle(0.4, 2.0, 0.08)
    p["frieze"] = r = ot.block(s, "frieze", 8.8, 1.0, 50)
    r.fill("#d6cfc0")
    r.fill("#efe9db", r.box(0.2, 0.2, 8.6, 0.8))
    r.raised(0.2, 0.2, 8.6, 0.8, 0.07, sunk=True)
    r.mottle(1.5, 0.4, 0.07)
    p["door"] = r = ot.block(s, "door leaf", 1.1, 3.1, 50)
    r.fill("#522f1d")
    r.mottle(0.1, 1.0, 0.14)
    ot.glazing(r, 0.18, 1.5, 0.92, 2.85, 2, "#3a2012", lit=False)
    r.raised(0.15, 0.2, 0.95, 1.2, 0.05, sunk=True)
    r.fill("#cfa546", r.oval(0.92, 1.33, 0.06, 0.06))
    p["bronze"] = ot.flat(s, "bronze", cv.BRONZE, 0.12)
    p["lamp"] = r = ot.flat(s, "lamp glass", "#f3e8be", 0.05)
    op.glows(r, 0.1, 0.1, 0.9, 0.6)

    # the reading room
    for i, (a, b) in enumerate(zip(HALL, HALL[1:] + HALL[:1])):
        pts = cv.inset(HALL, T)
        L = ((pts[(i + 1) % len(pts)][0] - pts[i][0]) ** 2 + (pts[(i + 1) % len(pts)][1] - pts[i][1]) ** 2) ** 0.5
        p["in%d" % i] = r = ot.block(s, "inside %d" % i, L, HIGH - FLOOR_Y, 16)
        r.fill("#efeae0")
        r.mottle(2.0, 1.6, 0.06)
        cv.books(r.cut(0, 0, L, 1.9, name="cases"), 0.55)
        r.fill("#664326", r.box(0, 1.9, L, 2.05))
        if i == FRONT:
            r.fill("#664326", r.box(L / 2 - 1.55, 0, L / 2 + 1.55, 3.4))
            ot.glazing(r, L / 2 - 1.25, 3.5 - FLOOR_Y + FLOOR_Y - 0.0, L / 2 + 1.25, 4.4, 4, "#3a2012", day=True)
        else:
            src = a, b
            n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 5.5)
            for k in range(n):
                cv.arched(r, L * (k + 1) / (n + 1), 2.85 - FLOOR_Y, 2.2, 4.1, "#d6cfc0", lit=False, day=True)
        ot.under(r, 0.4, 0.8)
    p["floor"] = r = ot.block(s, "oak floor", 30.0, 35.0, 16)
    r.fill("#8a6440")
    r.mottle(2.0, 0.2, 0.13)
    for k in range(int(35.0 / 0.35)):
        r.shade(r.box(0, 0.35 * k, 30, 0.35 * k + 0.06), "#3a2414", 0.4)
    for x, z in furniture()[0]:                                                  # runners under the tables
        u, v = x - min(q[0] for q in HALL), z - min(q[1] for q in HALL)
        r.fill("#7a3430", r.box(u - 2.9, v - 1.8, u + 2.9, v + 1.8))
        r.fill("#c8a24a", r.box(u - 2.7, v - 1.6, u + 2.7, v - 1.5))
        r.fill("#c8a24a", r.box(u - 2.7, v + 1.5, u + 2.7, v + 1.6))
    p["ceiling"] = r = ot.block(s, "ceiling", 30.0, 35.0, 8)
    r.fill("#e6e0d2")
    r.mottle(3.0, 3.0, 0.05)
    for x in range(0, 30, 5):
        r.fill("#8a6a48", r.box(x, 0, x + 0.4, 35))
    for y in range(0, 35, 5):
        r.fill("#8a6a48", r.box(0, y, 30, y + 0.4))
    for x in range(2, 30, 10):
        for y in range(2, 35, 10):
            r.light(r.oval(x + 0.5, y + 0.5, 2.0, 2.0, 1.6), "#f8e8b0", 0.4)
            r.fill("#fff4cc", r.oval(x + 0.5, y + 0.5, 0.5, 0.5))
    p["oak"] = r = ot.strip(s, "oak panel", 4.8, 1.08, 50)
    r.fill("#664326")
    r.mottle(0.15, 0.8, 0.14)
    for k in range(4):
        r.raised(0.12 + 1.2 * k, 0.14, 1.08 + 1.2 * k, 0.9, 0.05, sunk=True)
    p["top"] = r = ot.block(s, "table top", 4.8, 1.4, 50)
    r.fill("#75492a")
    r.mottle(1.2, 0.08, 0.14)
    for x, y, c in ((0.6, 0.4, "#8f322c"), (1.0, 0.7, "#e8dcc0"), (3.4, 0.8, "#e8dcc0"), (3.8, 0.3, "#315375")):
        r.fill(c, r.box(x, y, x + 0.34, y + 0.26))
    p["stack"] = r = ot.block(s, "bookstack", 6.0, 2.3, 45)
    cv.books(r, 0.52)
    p["green"] = ot.flat(s, "lamp green", "#2a7846", 0.12)
    p["cart"] = r = ot.block(s, "returns", 1.2, 1.0, 60)
    cv.books(r, 0.42)
    return p


def lantern(t, p, far):
    cx = sum(q[0] for q in HALL) / len(HALL)
    cz = sum(q[1] for q in HALL) / len(HALL)
    t.box((cx, EAVE_Y + 1.1, cz), (7.6, 1.2, 6.2), p["lantern"], sides="SNEW")
    y0, y1 = EAVE_Y + 1.7, EAVE_Y + 2.9
    lo = cv.ordered(cv.square(cx, cz, 8.1, 6.7))
    hi = cv.ordered(cv.square(cx, cz, 2.6, 1.2))
    for i in range(4):
        a, b, c, e = lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]
        L = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        sh.shape(t, p["copper"], [(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1]), (e[0], y1, e[1])], [(0, 0), (L, 0), (L - 2.7, 2.2), (2.7, 2.2)])
    cv.fan(t, p["copper"], hi, y1)


def outside(t, p, far):
    for i, (a, b) in enumerate(zip(HALL, HALL[1:] + HALL[:1])):
        cv.span(t, p["out%d" % i], a, b, 0.0, HIGH, DOOR if i == FRONT and not far else ())
    cornice = cv.inset(HALL, -0.45)
    cv.prism(t, cornice, EAVE_Y - 0.28, EAVE_Y + 0.28, p["cornice"], p["roof"], None if far else p["lime"])
    lantern(t, p, far)
    # the portico: platform, columns, the beam they carry, the steps
    cv.prism(t, rect(-5.9, 5.9, 0.0, PORTICO_D), 0.0, FLOOR_Y, p["stone"], p["step"])
    beam = rect(-6.0, 6.0, 0.0, PORTICO_D + 0.24)
    cv.prism(t, beam, 7.65, 8.65, p["lime"], p["roof"], None if far else p["lime"])
    cv.span(t, p["frieze"], at(-4.4, PORTICO_D + 0.27), at(4.4, PORTICO_D + 0.27), 7.85, 8.45, v0=7.65)
    for along in (-4.8, -1.75, 1.75, 4.8):
        x, z = at(along, PORTICO_D - 0.48)
        sh.round_wall(t, p["column"], x, z, 0.38, FLOOR_Y, 7.3 if far else 7.65, 4 if far else 8)
        if not far:
            for y0, y1 in ((FLOOR_Y, FLOOR_Y + 0.45), (7.3, 7.65)):
                cv.prism(t, rect(along - 0.52, along + 0.52, PORTICO_D - 1.0, PORTICO_D + 0.04), y0, y1, p["lime"], p["step"] if y0 < 3 else None, p["step"] if y0 > 3 else None)
    end = PORTICO_D + STEP_RUN * STEPS
    if far:
        a, b = at(-4.3, PORTICO_D), at(4.3, PORTICO_D)
        c, e = at(-4.3, end), at(4.3, end)
        sh.shape(t, p["step"], [(c[0], 0, c[1]), (e[0], 0, e[1]), (b[0], FLOOR_Y, b[1]), (a[0], FLOOR_Y, a[1])], [(0, 0), (2, 0), (2, 2), (0, 2)])
    else:
        for k in range(STEPS):
            y, o = FLOOR_Y - k * 0.18, PORTICO_D + k * STEP_RUN
            a, b = at(-4.3, o + STEP_RUN), at(4.3, o + STEP_RUN)
            cv.span(t, p["tread"], a, b, y - 0.18, y, v0=y - 0.18)
            cv.fan(t, p["step"], rect(-4.3, 4.3, o, o + STEP_RUN), y)
    for side in (-1, 1):
        cheek = rect(side * 4.85 - 0.55, side * 4.85 + 0.55, PORTICO_D, end)
        cv.prism(t, cheek, 0.0, 2.1, p["stone"], p["step"])
        if not far:
            x, z = at(side * 4.85, end - 0.4)
            t.box((x, 2.95, z), (0.18, 1.7, 0.18), p["bronze"], sides="SNEW")
            t.box((x, 3.95, z), (0.44, 0.44, 0.44), p["lamp"], sides="SNEWUD")
    if far:
        return
    # the doorway's sides and its open leaves
    a, b = at(-1.3, 0.0), at(1.3, 0.0)
    ai, bi = at(-1.3, -T), at(1.3, -T)
    cv.span(t, p["lime"], a, ai, FLOOR_Y, FLOOR_Y + 3.2)
    cv.span(t, p["lime"], bi, b, FLOOR_Y, FLOOR_Y + 3.2)
    cv.fan(t, p["lime"], rect(-1.3, 1.3, -T, 0.0), FLOOR_Y + 3.2, down=True)
    cv.fan(t, p["step"], rect(-1.3, 1.3, -T, 0.0), FLOOR_Y + 0.02)


def inside(t, p):
    room = cv.inset(HALL, T)
    n = len(room)
    for i in range(n):
        a, b = room[(i + 1) % n], room[i]
        L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        cv.span(t, p["in%d" % i], a, b, FLOOR_Y, HIGH, [(L / 2, 2.6, FLOOR_Y, FLOOR_Y + 3.2)] if i == FRONT else ())
    cv.fan(t, p["floor"], room, FLOOR_Y + 0.02)
    cv.fan(t, p["ceiling"], room, EAVE_Y - 0.37, down=True)
    for side in (-1, 1):
        x0 = side * 0.7
        cv.span(t, p["door"], at(x0, -T - 0.55), at(x0, -T - 1.65), FLOOR_Y, FLOOR_Y + 3.1, v0=FLOOR_Y)
        cv.span(t, p["door"], at(x0, -T - 1.65), at(x0, -T - 0.55), FLOOR_Y, FLOOR_Y + 3.1, v0=FLOOR_Y)
    x, z = DESK
    t.box((x, FLOOR_Y + 0.54, z), (4.6, 1.08, 1.15), p["oak"], sides="SNEW")
    t.box((x, FLOOR_Y + 1.12, z), (4.8, 0.1, 1.3), p["top"], sides="SNEWU")
    t.box((x + 3.2, FLOOR_Y + 0.6, z - 0.2), (1.2, 0.9, 0.5), p["cart"], sides="SNEWU", per={"E": p["oak"], "W": p["oak"], "U": p["oak"]})
    tables, stacks = furniture()
    for i, (cx, cz) in enumerate(tables):
        t.box((cx, FLOOR_Y + 0.75, cz), (4.6, 0.1, 1.35), p["top"], sides="SNEWUD")
        for lx in (-1.95, 1.95):
            t.box((cx + lx, FLOOR_Y + 0.35, cz), (0.14, 0.7, 1.05), p["oak"], sides="SNEW")
        for bx in (-1.15, 1.15):
            cv.post(t, cx + bx, cz, FLOOR_Y + 0.8, FLOOR_Y + 1.07, 0.07, p["bronze"], sides="SN")
            t.box((cx + bx, FLOOR_Y + 1.14, cz), (0.34, 0.14, 0.18), p["green"], sides="SNEWU")
        for sgn in (-1, 1):
            z = cz + sgn * (1.0 + (0.3 if (i, sgn) == (1, 1) else 0.0))
            t.box((cx, FLOOR_Y + 0.44, z), (4.2, 0.07, 0.38), p["oak"], sides="SNEWU")
            for lx in (-1.75, 1.75):
                t.box((cx + lx, FLOOR_Y + 0.2, z), (0.1, 0.4, 0.34), p["oak"], sides="SNEW")
    for sx, sz in stacks:
        t.box((sx, FLOOR_Y + 1.15, sz), (0.82, 2.3, 6.0), p["stack"], sides="EWSNU", per={"S": p["oak"], "N": p["oak"], "U": p["oak"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(__file__, "oxgate_library", {"": {"seed": 629}}, paint, model,
         "Oxgate's Carnegie library, painted: the wedge with its four-column portico and ten steps, arched windows in buff "
         "brick, blank frieze, copper lantern, and the walkable reading room with desk, tables and bookstacks.")
