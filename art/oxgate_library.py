"""Oxgate Landmark: Carnegie Public Library, a wedge (item 629; walaby, 2026-12-18: "Make it a wedge").

Run with:  python3 art/build.py oxgate_library
Writes mods/base/models/oxgate_library.glb and art/data/oxgate_library.json.

Its outline is the signed-off downtown drawing's library lot (tools/plan_oxgate_downtown.py, row 2,
"library"), whose north-west corner Market Road cuts off: five corners (LOT_WORLD). The hall stands
0.6 m inside the lot's straight sides and far enough back from Market Road that its 4-column limestone
portico and 10 steps stay on the lot. Golden-buff brick over a raised 1.80 m rusticated limestone
basement, tall arched windows, a flat roof behind a limestone cornice with a copper-and-glass skylight
lantern (a hipped roof does not fit a wedge), and the walkable oak reading room: the desk inside the
door, reading tables with banker's lamps and bookstacks where they fit. The build checks that every
point of the model stands within the five corners (LIBRARY_LOT: PASS).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on the ground at the
middle of the lot's box (LOT_ZERO): placed there with no turn, it sits on its lot.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "brick": "#b5865a",
    "brick_dark": "#8f6743",
    "limestone": "#d6cfc0",
    "limestone_dark": "#b2aa99",
    "limestone_light": "#e6e1d4",
    "roof": "#7c4738",
    "copper": "#4e8770",
    "bronze": "#3b3228",
    "brass": "#cfa546",
    "glass": "#23343e",
    "skylight": "#8ba4b0",
    "sign_panel": "#efe9db",
    "floor": "#845e3a",
    "oak": "#664326",
    "oak_dark": "#4c301a",
    "door": "#522f1d",
    "plaster": "#efeae0",
    "lamp_green": "#2a7846",
    "lamp_glow": "#f3e8be",
    "book_red": "#8f322c",
    "book_blue": "#315375",
    "book_green": "#356144",
    "book_ochre": "#b58636",
    "dark": "#1b1d1f",
}

WX, WZ = 30.00, 35.00
W, E = -WX / 2, WX / 2             # -15.00 .. +15.00
N, S = -WZ / 2, WZ / 2             # -17.50 .. +17.50
MAIN_S = 11.00                     # Main hall z = -17.50 .. +11.00 (28.50 m deep)
PORT_S = 14.00                     # 4-column portico edge (+ 3.50 m 10-step stairs = exact +17.50!)
T = 0.48

FLOOR_Y = 1.80                     # Raised Carnegie basement (10 risers x 0.18 m!)
EAVE_Y = 8.20                      # One grand soaring 6.40 m tall reading-room storey!
RIDGE_Y = 12.10


def _column(b, m, x, z, y0, y1, r=0.40, solid=True):
    b.box((x, y0 + 0.24, z), (r * 2.55, 0.48, r * 2.55), m["limestone_light"], solid=solid)
    prof = [(y0 + 0.48, r * 1.08), (y0 + 0.68, r * 1.00), (y1 - 0.52, r * 0.86), (y1 - 0.34, r * 1.08)]
    b.seen.lathe((x, -z), prof, 12, m["limestone_light"])
    if solid:
        b.hit((x, (y0 + y1) / 2, z), (r * 1.9, y1 - y0, r * 1.9))
    b.box((x, y1 - 0.18, z), (r * 2.65, 0.36, r * 2.65), m["limestone_light"], solid=solid)


def _tall_win_x(b, m, x, z_face, sgn, y0=2.85, y1=6.85, w=2.20):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, z_face - sgn * (T / 2)), (w, h, 0.06), m["glass"])
    b.hit((x, yc, z_face - sgn * (T / 2)), (w, h, 0.14))
    b.box((x, y0 - 0.09, z_face + sgn * 0.08), (w + 0.32, 0.18, 0.20), m["limestone_light"])
    # Stepped classical arched limestone hood + keystone
    b.box((x, y1 + 0.14, z_face + sgn * 0.07), (w + 0.36, 0.28, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.32, z_face + sgn * 0.07), (w * 0.66, 0.18, 0.18), m["limestone_light"])
    b.box((x, y1 + 0.24, z_face + sgn * 0.11), (0.34, 0.42, 0.22), m["limestone_light"])
    for mx in (-w * 0.25, w * 0.25):
        b.box((x + mx, yc, z_face - sgn * 0.07), (0.06, h, 0.06), m["bronze"])
    for frac in (0.28, 0.56, 0.80):
        b.box((x, y0 + h * frac, z_face - sgn * 0.07), (w, 0.07, 0.06), m["bronze"])


def _tall_win_z(b, m, z, x_face, sgn, y0=2.85, y1=6.85, w=2.20):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x_face - sgn * (T / 2), yc, z), (0.06, h, w), m["glass"])
    b.hit((x_face - sgn * (T / 2), yc, z), (0.14, h, w))
    b.box((x_face + sgn * 0.08, y0 - 0.09, z), (0.20, 0.18, w + 0.32), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.14, z), (0.18, 0.28, w + 0.36), m["limestone_light"])
    b.box((x_face + sgn * 0.07, y1 + 0.32, z), (0.18, 0.18, w * 0.66), m["limestone_light"])
    b.box((x_face + sgn * 0.11, y1 + 0.24, z), (0.22, 0.42, 0.34), m["limestone_light"])
    for mz in (-w * 0.25, w * 0.25):
        b.box((x_face - sgn * 0.07, yc, z + mz), (0.06, h, 0.06), m["bronze"])
    for frac in (0.28, 0.56, 0.80):
        b.box((x_face - sgn * 0.07, y0 + h * frac, z), (0.06, 0.07, w), m["bronze"])


def _reading_table(b, m, cx, cz):
    """Long dark-oak Carnegie library reading table with twin emerald banker's lamps & benches."""
    b.box((cx, FLOOR_Y + 0.75, cz), (4.60, 0.10, 1.35), m["oak"], solid=True)
    for lx in (-1.95, 1.95):
        b.box((cx + lx, FLOOR_Y + 0.36, cz), (0.14, 0.72, 1.05), m["oak_dark"], solid=True)
    # Classic brass-and-emerald-glass library banker's lamps along the table centerline
    for bx in (-1.15, 1.15):
        b.box((cx + bx, FLOOR_Y + 0.94, cz), (0.08, 0.32, 0.08), m["brass"])
        b.box((cx + bx, FLOOR_Y + 1.14, cz), (0.34, 0.14, 0.18), m["lamp_green"])
    # Reading benches on both sides
    for sgn in (-1, 1):
        b.box((cx, FLOOR_Y + 0.44, cz + sgn * 1.00), (4.20, 0.07, 0.38), m["oak_dark"], solid=True)
        for lx in (-1.75, 1.75):
            b.box((cx + lx, FLOOR_Y + 0.21, cz + sgn * 1.00), (0.10, 0.42, 0.34), m["oak_dark"])


# --- The wedge (item 629; walaby, 2026-12-18: "Make it a wedge") ---------------------------------
# The signed-off downtown drawing's library lot (tools/plan_oxgate_downtown.py, row 2, "library") has its
# north-west corner cut off by Market Road: five corners, in the game's world. The model's zero is the
# middle of their box, so placed at LOT_ZERO with no turn it sits on the lot.
LOT_WORLD = [(-7914.6, 7803.1), (-7909.0, 7803.1), (-7909.0, 7839.0), (-7939.0, 7839.0), (-7939.0, 7832.4)]
LOT_ZERO = ((-7939.0 + -7909.0) / 2, (7803.1 + 7839.0) / 2)
LOT = [(x - LOT_ZERO[0], z - LOT_ZERO[1]) for x, z in LOT_WORLD]
INSET = 0.60                       # the building's walls stand this far inside the lot's straight sides
PORTICO_D = 2.60                   # the portico's depth out from the slanted front
STEP_RUN, STEPS = 0.30, 10         # ten steps of 0.18 m up to the floor (1.80 m), 0.30 m each
SETBACK = PORTICO_D + STEP_RUN * STEPS + 0.40   # the slanted front stands this far back from Market Road


def _signed_area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2.0


def _builder_way(poly):
    """The outline the builder's slab() wants (the way round its other outlines go)."""
    return poly if _signed_area(poly) < 0 else poly[::-1]


def _clip(poly, point, normal, offset):
    """The part of a convex outline where (p - point) . normal >= offset."""
    out = []
    n = len(poly)
    for k in range(n):
        a, b = poly[k], poly[(k + 1) % n]
        da = (a[0] - point[0]) * normal[0] + (a[1] - point[1]) * normal[1] - offset
        db = (b[0] - point[0]) * normal[0] + (b[1] - point[1]) * normal[1] - offset
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _grow(poly, by):
    """A convex outline grown outward by `by` (a cornice's overhang), corner by corner from the middle."""
    cx = sum(p[0] for p in poly) / len(poly)
    cz = sum(p[1] for p in poly) / len(poly)
    out = []
    for x, z in poly:
        dx, dz = x - cx, z - cz
        d = (dx * dx + dz * dz) ** 0.5 or 1.0
        out.append((x + dx / d * by, z + dz / d * by))
    return out


def _inside(poly, x, z, tol=0.01):
    """Inside a convex outline (either way round), within `tol` metres."""
    sign = 1.0 if _signed_area(poly) > 0 else -1.0
    n = len(poly)
    for k in range(n):
        a, b = poly[k], poly[(k + 1) % n]
        ex, ez = b[0] - a[0], b[1] - a[1]
        length = (ex * ex + ez * ez) ** 0.5 or 1.0
        if sign * (ex * (z - a[1]) - ez * (x - a[0])) / length < -tol:
            return False
    return True


def _wedge():
    """The hall's outline, the slanted front's two ends, and the front's way along and inward."""
    e, a = LOT[4], LOT[0]                       # Market Road's edge, from the west side to the north
    along = (a[0] - e[0], a[1] - e[1])
    length = (along[0] ** 2 + along[1] ** 2) ** 0.5
    d = (along[0] / length, along[1] / length)
    inward = (-d[1], d[0])
    if (LOT[2][0] - e[0]) * inward[0] + (LOT[2][1] - e[1]) * inward[1] < 0:
        inward = (d[1], -d[0])                   # (pointing into the lot, away from the road)
    xs = [p[0] for p in LOT]
    zs = [p[1] for p in LOT]
    box = [(min(xs) + INSET, max(zs) - INSET), (max(xs) - INSET, max(zs) - INSET),
           (max(xs) - INSET, min(zs) + INSET), (min(xs) + INSET, min(zs) + INSET)]
    hall = _clip(box, e, inward, SETBACK)
    # The slanted front: the hall's edge that lies on the setback line.
    front = None
    for k in range(len(hall)):
        p, q = hall[k], hall[(k + 1) % len(hall)]
        on = [abs((v[0] - e[0]) * inward[0] + (v[1] - e[1]) * inward[1] - SETBACK) < 1e-6 for v in (p, q)]
        if all(on):
            front = (p, q)
    return hall, front, d, inward


def _point(p, d, inward, along=0.0, out=0.0):
    """From p, `along` the front and `out` toward the road."""
    return (p[0] + d[0] * along - inward[0] * out, p[1] + d[1] * along - inward[1] * out)


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "lamp_green", "lamp_glow")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_library")
    b.first = m["brick"]
    hall, front, d, inward = _wedge()
    hall = _builder_way(hall)
    f0, f1 = front
    if (f1[0] - f0[0]) * d[0] + (f1[1] - f0[1]) * d[1] < 0:
        f0, f1 = f1, f0                           # f0 to f1 runs along d
    flen = ((f1[0] - f0[0]) ** 2 + (f1[1] - f0[1]) ** 2) ** 0.5
    mid = ((f0[0] + f1[0]) / 2, (f0[1] + f1[1]) / 2)

    # --- The raised rusticated limestone basement, its cap and the oak floor (the wedge's outline) ---
    b.slab(hall, -0.50, FLOOR_Y - 0.12, m["limestone_dark"], solid=True)
    b.slab(_builder_way(_grow(hall, 0.22)), FLOOR_Y - 0.12, FLOOR_Y, m["limestone_light"])
    b.slab(_builder_way(_grow(hall, -T)), FLOOR_Y, FLOOR_Y + 0.03, m["floor"])

    # --- The walls: the straight sides as before (tall arched windows), the slanted front with the door ---
    n = len(hall)
    for k in range(n):
        p, q = hall[k], hall[(k + 1) % n]
        if {p, q} == {f0, f1}:
            continue
        if abs(p[1] - q[1]) < 1e-6:                     # along x, at z
            a, c = sorted((p[0], q[0]))
            z = p[1]
            sgn = 1 if z > 0 else -1
            wins = [a + (c - a) * (i + 1) / (int((c - a) / 5.5) + 1) for i in range(int((c - a) / 5.5))]
            b.wall("x", z - sgn * T / 2, a, c, EAVE_Y, m["brick"], gaps=[(x, 2.20, 2.85, 6.85) for x in wins], thick=T, bottom=FLOOR_Y)
            for x in wins:
                _tall_win_x(b, m, x, z, sgn)
        elif abs(p[0] - q[0]) < 1e-6:                   # along z, at x
            a, c = sorted((p[1], q[1]))
            x = p[0]
            sgn = 1 if x > 0 else -1
            wins = [a + (c - a) * (i + 1) / (int((c - a) / 5.5) + 1) for i in range(int((c - a) / 5.5))]
            b.wall("z", x - sgn * T / 2, a, c, EAVE_Y, m["brick"], gaps=[(z, 2.20, 2.85, 6.85) for z in wins], thick=T, bottom=FLOOR_Y)
            for z in wins:
                _tall_win_z(b, m, z, x, sgn)
    # The slanted front on Market Road: the door in its middle, tall windows either side.
    wins = [t for t in (flen / 2 - 9.0, flen / 2 - 5.5, flen / 2 + 5.5, flen / 2 + 9.0) if 1.6 < t < flen - 1.6]
    gaps = [(flen / 2, 2.60, FLOOR_Y, FLOOR_Y + 3.20), (flen / 2, 2.60, FLOOR_Y + 3.45, FLOOR_Y + 4.45)] + [(t, 2.20, 2.85, 6.85) for t in wins]
    wall_c = _point(f0, d, inward, 0.0, -T / 2)       # the wall's middle line, half a wall inside the front
    for t0, t1, y0, y1 in wall_pieces(0.0, flen, FLOOR_Y, EAVE_Y, gaps):
        pa = _point(wall_c, d, inward, t0)
        pb = _point(wall_c, d, inward, t1)
        b.beam((pa[0], (y0 + y1) / 2, pa[1]), (pb[0], (y0 + y1) / 2, pb[1]), T, y1 - y0, m["brick"], solid=True)
    for t, y0, y1 in [(t, 2.85, 6.85) for t in wins] + [(flen / 2, FLOOR_Y + 3.45, FLOOR_Y + 4.45)]:
        w = 2.20 if y1 == 6.85 else 2.60
        pa = _point(wall_c, d, inward, t - w / 2)
        pb = _point(wall_c, d, inward, t + w / 2)
        b.beam((pa[0], (y0 + y1) / 2, pa[1]), (pb[0], (y0 + y1) / 2, pb[1]), 0.06, y1 - y0, m["glass"])
        sa = _point(f0, d, inward, t - w / 2 - 0.16, 0.08)
        sb = _point(f0, d, inward, t + w / 2 + 0.16, 0.08)
        b.beam((sa[0], y0 - 0.09, sa[1]), (sb[0], y0 - 0.09, sb[1]), 0.20, 0.18, m["limestone_light"])
        b.beam((sa[0], y1 + 0.14, sa[1]), (sb[0], y1 + 0.14, sb[1]), 0.18, 0.28, m["limestone_light"])
    # The door's limestone surround and its two oak leaves, swung in.
    for side in (-1, 1):
        sp = _point(f0, d, inward, flen / 2 + side * 1.56, 0.08)
        b.box((sp[0], FLOOR_Y + 2.35, sp[1]), (0.44, 4.70, 0.44), m["limestone_light"])
        la = _point(f0, d, inward, flen / 2 + side * 0.70, -(T + 0.55))
        lb = _point(f0, d, inward, flen / 2 + side * 0.70, -(T + 1.65))
        b.beam((la[0], FLOOR_Y + 1.56, la[1]), (lb[0], FLOOR_Y + 1.56, lb[1]), 0.08, 3.10, m["door"])
    ha = _point(f0, d, inward, flen / 2 - 1.85, 0.10)
    hb = _point(f0, d, inward, flen / 2 + 1.85, 0.10)
    b.beam((ha[0], FLOOR_Y + 4.75, ha[1]), (hb[0], FLOOR_Y + 4.75, hb[1]), 0.28, 0.36, m["limestone_light"])

    # --- The eave cornice and a flat roof behind it (a hipped roof does not fit a wedge) ---
    b.slab(_builder_way(_grow(hall, 0.60)), EAVE_Y - 0.28, EAVE_Y + 0.28, m["limestone_light"], solid=True)
    b.slab(hall, EAVE_Y + 0.28, EAVE_Y + 0.52, m["roof"])
    cx = sum(p[0] for p in hall) / len(hall)
    cz = sum(p[1] for p in hall) / len(hall)
    # The copper-and-glass skylight lantern over the reading room.
    b.box((cx, EAVE_Y + 1.10, cz), (7.60, 1.20, 6.20), m["copper"], solid=True)
    for sgn in (-1, 1):
        b.box((cx, EAVE_Y + 1.15, cz + sgn * 3.12), (6.80, 0.78, 0.06), m["skylight"])
        b.box((cx + sgn * 3.82, EAVE_Y + 1.15, cz), (0.06, 0.78, 5.40), m["skylight"])
    b.seen.prism((cx, -cz, EAVE_Y + 1.70, 8.10, 6.70), (cx, -cz, EAVE_Y + 2.90, 2.60, 1.20), m["copper"])

    # --- The portico on Market Road: a stone platform, four columns, an entablature with a blank frieze ---
    plat = [_point(mid, d, inward, -5.80, 0.0), _point(mid, d, inward, 5.80, 0.0),
            _point(mid, d, inward, 5.80, PORTICO_D), _point(mid, d, inward, -5.80, PORTICO_D)]
    b.slab(_builder_way(plat), -0.50, FLOOR_Y - 0.04, m["limestone_dark"], solid=True)
    b.slab(_builder_way([_point(mid, d, inward, -5.92, -0.07), _point(mid, d, inward, 5.92, -0.07),
                         _point(mid, d, inward, 5.92, PORTICO_D + 0.07), _point(mid, d, inward, -5.92, PORTICO_D + 0.07)]),
           FLOOR_Y - 0.10, FLOOR_Y + 0.02, m["limestone_light"])
    for t in (-4.80, -1.75, 1.75, 4.80):
        cp = _point(mid, d, inward, t, PORTICO_D - 0.48)
        _column(b, m, cp[0], cp[1], FLOOR_Y, 7.65, r=0.40)
    ea = _point(mid, d, inward, -6.00, PORTICO_D / 2)
    eb = _point(mid, d, inward, 6.00, PORTICO_D / 2)
    b.beam((ea[0], 8.15, ea[1]), (eb[0], 8.15, eb[1]), PORTICO_D + 0.48, 1.00, m["limestone_light"], solid=True)
    fa = _point(mid, d, inward, -4.40, PORTICO_D + 0.27)
    fb = _point(mid, d, inward, 4.40, PORTICO_D + 0.27)
    b.beam((fa[0], 8.15, fa[1]), (fb[0], 8.15, fb[1]), 0.10, 0.56, m["sign_panel"])     # the blank frieze ("PUBLIC LIBRARY")
    # Ten walkable steps down to the pavement, each 0.18 m and 0.30 m, with stone cheeks and bronze lamps.
    for k in range(STEPS):
        top = FLOOR_Y - k * 0.18
        o0 = PORTICO_D + k * STEP_RUN
        step = [_point(mid, d, inward, -4.30, o0), _point(mid, d, inward, 4.30, o0),
                _point(mid, d, inward, 4.30, o0 + STEP_RUN), _point(mid, d, inward, -4.30, o0 + STEP_RUN)]
        b.slab(_builder_way(step), 0.0, top, m["limestone_light"], solid=True)
    for side in (-1, 1):
        ca = _point(mid, d, inward, side * 4.85, PORTICO_D)
        cb = _point(mid, d, inward, side * 4.85, PORTICO_D + STEP_RUN * STEPS)
        b.beam((ca[0], 1.05, ca[1]), (cb[0], 1.05, cb[1]), 1.10, 2.10, m["limestone_dark"], solid=True)
        lp = _point(mid, d, inward, side * 4.85, PORTICO_D + STEP_RUN * STEPS - 0.40)
        b.box((lp[0], 2.95, lp[1]), (0.18, 1.38, 0.18), m["bronze"])
        b.box((lp[0], 3.80, lp[1]), (0.44, 0.44, 0.44), m["lamp_glow"])

    # --- The oak reading room: its ceiling, the desk inside the door, tables and stacks where they fit ---
    b.slab(_builder_way(_grow(hall, -T)), EAVE_Y - 0.37, EAVE_Y - 0.03, m["plaster"], solid=True)
    inner = _grow(hall, -(T + 1.2))
    desk = _point(mid, d, inward, 0.0, -4.0)
    b.box((desk[0], FLOOR_Y + 0.54, desk[1]), (4.60, 1.08, 1.15), m["oak"], solid=True)
    b.box((desk[0], FLOOR_Y + 1.12, desk[1]), (4.80, 0.10, 1.30), m["oak_dark"], solid=True)

    def fits(x, z, hx, hz):
        return all(_inside(inner, x + sx * hx, z + sz * hz) for sx in (-1, 1) for sz in (-1, 1))

    placed = 0
    tables = []
    for tx in (-8.0, 0.0, 8.0):
        for tz in (8.0, 13.0):
            if placed < 4 and fits(tx, tz, 2.6, 1.6) and abs(tx - desk[0]) + abs(tz - desk[1]) > 5.0:
                _reading_table(b, m, tx, tz)
                tables.append((tx, tz))
                placed += 1

    def clear(x, z, hx, hz):
        """Clear of the desk and the tables, with an aisle round them."""
        for ox, oz, ax, az in [(desk[0], desk[1], 2.4, 0.7)] + [(tx, tz, 2.6, 1.6) for tx, tz in tables]:
            if abs(x - ox) < hx + ax + 1.2 and abs(z - oz) < hz + az + 1.2:
                return False
        return True

    # Bookstacks, 6 m long, 2.6 m apart: the first row across the room where three or more fit.
    book_mats = (m["book_red"], m["book_blue"], m["book_green"], m["book_ochre"])
    stacks = 0
    for zc in (-4.0, -2.0, -1.0, 0.0, 1.0):
        xs = [x / 10.0 for x in range(-130, 131, 26) if fits(x / 10.0, zc, 0.45, 3.0) and clear(x / 10.0, zc, 0.45, 3.0)]
        if len(xs) >= 3:
            for idx, sx in enumerate(xs[:5]):
                b.box((sx, FLOOR_Y + 1.15, zc), (0.72, 2.30, 6.00), m["oak_dark"], solid=True)
                for k, by in enumerate((0.48, 0.96, 1.44, 1.92)):
                    b.box((sx, FLOOR_Y + by, zc), (0.82, 0.30, 5.60), book_mats[(idx + k) % 4])
                stacks += 1
            break

    # --- The lot, checked: every point of the model stands within the five corners (none on Market Road) ---
    out = 0
    for part in (b.seen, b.solid):
        for v in part.bm.verts:
            x, z = v.co.x, -v.co.y
            if not _inside(LOT, x, z, tol=0.02):
                out += 1
    print("LIBRARY_LOT: %s (%d points outside the lot's five corners; %d reading tables, %d bookstacks)" % ("PASS" if out == 0 else "FAIL", out, placed, stacks))
    if out:
        raise SystemExit("LIBRARY_LOT: FAIL")

    notes = (
        "Oxgate Carnegie Public Library, a wedge (item 629): its outline is the downtown drawing's library lot "
        "(Market Road cuts its north-west corner), the slanted front on Market Road with the 4-column limestone "
        "portico, blank frieze (`sign_panel`) and 10 walkable steps (0.18 m, 0.30 m); golden-buff brick over a "
        "raised 1.80 m rusticated limestone basement; tall arched windows; a flat roof behind a limestone cornice "
        "with a copper-and-glass skylight lantern; the walkable oak reading room with its desk inside the door, "
        "reading tables and bookstacks. Zero on the ground at the middle of the lot's box: placed at %.1f, %.1f "
        "with no turn it sits on its lot. Solid collider: `solid-colonly`." % LOT_ZERO
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_library", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_library", record["size_m"], shots=(("front", 230, 20), ("back", 50, 20)), middle=bl((cx, 5.0, cz)))


if __name__ == "__main__":
    build()
