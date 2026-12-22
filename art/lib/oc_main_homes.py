"""What Main Street's two big painted houses share (kit_victorian_brick_painted, kit_foursquare_painted): the things that
say who lives in a house (what hangs in a window, a bike against the wall, a pot of geraniums), and a far copy that is a
photograph of the near one. Painted with art/lib/oc_painter.py, which is not changed. Metres, y up, as there."""
import math
import os
import struct

import numpy as np
import oc_painter as op
from oc_painter import NIGHT, SOOT, STAIN, mix, pane, ramp, rgb


def untint(c, wall):
    """The colour to paint on a tinted wall so that it comes out as `c` under the wall's own colour, as near as it can."""
    return np.clip(rgb(c) / np.maximum(rgb(wall), 0.05), 0, 1)


def hexed(c):
    """A mixed colour as "#rrggbb", which the painter's own paints ask for."""
    return "#%02x%02x%02x" % tuple(int(round(float(v) * 255)) for v in np.clip(rgb(c), 0, 1))


# ---------------------------------------------------------------- things
def pot(r, x, y, s=0.2, clay="#b05a34", leaf="#5d8a45", bloom=None, seed=0, k=lambda c: c):
    """A flower pot with something growing in it, `s` across, standing at y."""
    r.fill(k(mix(clay, "#000000", 0.25)), r.poly([(x - s * 0.36, y), (x + s * 0.36, y), (x + s * 0.5, y + s * 0.85), (x - s * 0.5, y + s * 0.85)]))
    r.fill(k(clay), r.poly([(x - s * 0.36, y), (x + s * 0.12, y), (x + s * 0.2, y + s * 0.85), (x - s * 0.5, y + s * 0.85)]))
    r.fill(k(mix(clay, "#ffffff", 0.2)), r.box(x - s * 0.55, y + s * 0.72, x + s * 0.55, y + s * 0.92))
    bush(r, x, y + s * 1.35, s * 0.85, s * 0.75, leaf, bloom, seed=seed, k=k)


def bush(r, x, y, rx, ry, leaf="#5d8a45", bloom=None, n=None, seed=0, k=lambda c: c):
    """A clump of leaves round (x, y), dark below and light on top, with flowers if it has any."""
    g = np.random.default_rng(seed + 17)
    r.fill(k(mix(leaf, "#0c140a", 0.55)), r.oval(x, y, rx, ry))
    n = n or int(40 + 260 * rx * ry)
    for i in range(n):
        a, d = g.uniform(0, 2 * math.pi), math.sqrt(g.uniform(0, 1))
        px, py = x + math.cos(a) * d * rx * 1.08, y + math.sin(a) * d * ry * 1.08
        up = (py - y) / ry
        s = g.uniform(0.022, 0.042)
        c = mix(leaf, "#142010" if up < 0 else "#c4d480", 0.42 * abs(up) + 0.1 * g.uniform(0, 1))
        r.fill(k(c), r.oval(px, py, s, s * 0.7))
    if bloom:
        for i in range(max(5, int(n * 0.22))):
            a, d = g.uniform(0, 2 * math.pi), math.sqrt(g.uniform(0, 1))
            px, py = x + math.cos(a) * d * rx * 0.95, y + math.sin(a) * d * ry * 0.95 + ry * 0.1
            s = g.uniform(0.028, 0.045)
            r.fill(k(mix(bloom, "#3a0c10", 0.35)), r.oval(px, py - 0.01, s, s))
            r.fill(k(bloom if i % 4 else mix(bloom, "#ffffff", 0.45)), r.oval(px, py, s * 0.8, s * 0.75))


def bike(r, x, y, s=0.62, colour="#b8432f", face=1, k=lambda c: c):
    """A bicycle leaning on a wall, wheels `s` across, its back wheel's middle at x. face: 1 points right."""
    R, f = s / 2, face
    c, c2 = k(colour), k(mix(colour, "#ffffff", 0.45))
    bx, fx, cy = x, x + f * s * 1.62, y + R
    r.shade(r.box(min(bx, fx) - R, y - 0.02, max(bx, fx) + R, y + 0.05), NIGHT, 0.5)
    for wx in (bx, fx):
        ring = r.oval(wx, cy, R, R) * (1 - r.oval(wx, cy, R - 0.045, R - 0.045))
        r.shade(r.oval(wx + 0.05, cy - 0.03, R, R) * (1 - r.oval(wx + 0.05, cy - 0.03, R - 0.05, R - 0.05)), NIGHT, 0.45)
        r.fill(k("#1e1d1f"), ring)
        r.fill(k("#c8c8c4"), r.oval(wx, cy, R - 0.045, R - 0.045) * (1 - r.oval(wx, cy, R - 0.062, R - 0.062)))
        for i in range(6):
            a = math.pi * i / 6 + 0.2
            r.fill(k("#b4b4b0"), r.line(wx - math.cos(a) * R * 0.85, cy - math.sin(a) * R * 0.85, wx + math.cos(a) * R * 0.85, cy + math.sin(a) * R * 0.85, 0.008), 0.7)
    crank = (bx + f * s * 0.72, cy - 0.02)
    seat = (bx + f * s * 0.50, y + s * 1.12)
    head = (bx + f * s * 1.36, y + s * 1.10)
    for a, b, w in ((crank, seat, 0.036), (crank, head, 0.040), ((seat[0] + f * 0.02, seat[1] - 0.07), (head[0], head[1] - 0.05), 0.036),
                    ((bx, cy), crank, 0.028), ((bx, cy), (seat[0], seat[1] - 0.08), 0.026), (head, (fx, cy), 0.036)):
        r.fill(c, r.line(*a, *b, w))
        r.fill(c2, r.line(a[0], a[1] + w * 0.3, b[0], b[1] + w * 0.3, w * 0.35))
    r.fill(k("#26231f"), r.line(seat[0] - 0.09, seat[1] + 0.02, seat[0] + 0.09, seat[1] + 0.03, 0.05))
    r.fill(k("#c8c8c4"), r.line(head[0], head[1], head[0] - f * 0.02, head[1] + 0.10, 0.028))
    r.fill(k("#26231f"), r.line(head[0] - f * 0.10, head[1] + 0.10, head[0] + f * 0.10, head[1] + 0.12, 0.035))
    r.fill(k("#3a3836"), r.oval(*crank, 0.065, 0.065))


def cat(r, x, y, s=0.3, fur="#c98a4a", k=lambda c: c):
    """A cat sat looking out, `s` high."""
    for a, b, w, h in ((0, 0.30, 0.30, 0.32), (0, 0.72, 0.21, 0.20)):
        r.fill(k(fur), r.oval(x + a * s, y + b * s, w * s, h * s))
    for q in (-1, 1):
        r.fill(k(fur), r.poly([(x + q * 0.19 * s, y + 0.80 * s), (x + q * 0.05 * s, y + 0.88 * s), (x + q * 0.17 * s, y + 1.05 * s)]))
        r.fill(k("#26301a"), r.oval(x + q * 0.08 * s, y + 0.74 * s, 0.035 * s, 0.045 * s))
    r.fill(k(mix(fur, "#ffffff", 0.6)), r.oval(x, y + 0.28 * s, 0.13 * s, 0.20 * s))
    r.fill(k(mix(fur, "#000000", 0.35)), r.line(x + 0.25 * s, y + 0.05 * s, x + 0.50 * s, y + 0.02 * s, 0.09 * s))


def chair(r, x, y, w=0.62, h=1.05, wood="#8a5d38", cloth=None, k=lambda c: c):
    """A rocking chair seen from the front."""
    c, d = k(wood), k(mix(wood, "#000000", 0.45))
    r.shade(r.box(x - w * 0.4, y + h * 0.05, x + w * 0.6, y + h * 0.95), NIGHT, 0.28)
    for q in (-1, 1):
        r.fill(d, r.line(x + q * w * 0.42, y + 0.02, x + q * w * 0.40, y + h * 0.55, 0.045))
        r.fill(c, r.line(x + q * w * 0.36, y + h * 0.42, x + q * w * 0.40, y + h, 0.045))
        r.fill(c, r.line(x + q * w * 0.50, y + h * 0.56, x + q * w * 0.36, y + h * 0.58, 0.05))
    for i in range(5):
        a = x + (i - 2) * w * 0.145
        r.fill(c, r.line(a, y + h * 0.42, a * 1.0, y + h * 0.95, 0.024))
    r.fill(c, r.box(x - w * 0.42, y + h * 0.90, x + w * 0.42, y + h))
    r.fill(k(cloth) if cloth else c, r.box(x - w * 0.40, y + h * 0.36, x + w * 0.40, y + h * 0.46))
    r.fill(d, r.box(x - w * 0.42, y + h * 0.30, x + w * 0.42, y + h * 0.36))
    r.fill(d, r.box(x - w * 0.46, y, x - w * 0.34, y + 0.04) + r.box(x + w * 0.34, y, x + w * 0.46, y + 0.04))


def card(r, x0, y0, x1, y1, text, paper="#f4ecd6", ink="#2c2a2a", k=lambda c: c, lines=0.62, **how):
    """A card, plate or board with lettering, one or more lines, each as large as fits."""
    r.shade(r.box(x0 + 0.015, y0 - 0.02, x1 + 0.02, y1), NIGHT, 0.45)
    r.fill(k(paper), r.box(x0, y0, x1, y1))
    rows = text.split("/")
    h = (y1 - y0) / len(rows)
    for i, t in enumerate(rows):
        wide = sum(op.GLYPH_W.get(c, 0.62) + 0.26 for c in t) - 0.26
        size = min(h * lines, (x1 - x0) * 0.86 / wide)
        r.letters(t, (x0 + x1) / 2, y1 - h * (i + 0.5) - size / 2, size, k(ink), gap=0.26, **dict(dict(thick=0.2, thin=0.14, serif=False), **how))


def bulbs(r, x0, x1, y, sag=0.12, n=9, k=lambda c: c):
    """A string of coloured lights, hung from both ends."""
    px = None
    for i in range(n * 3 + 1):
        t = i / (n * 3)
        q = (x0 + (x1 - x0) * t, y - sag * 4 * t * (1 - t))
        if px:
            r.fill(k("#22301f"), r.line(*px, *q, 0.014))
        px = q
        if i % 3 == 1:
            c = ("#f0c23c", "#d9482f", "#4fa3c9", "#6fbf5a", "#e07ab0")[(i // 3) % 5]
            r.fill(k(mix(c, "#fff0c0", 0.3)), r.oval(q[0], q[1] - 0.035, 0.050, 0.055, 0.8), 0.5)
            r.fill(k(c), r.oval(q[0], q[1] - 0.035, 0.024, 0.032))


def sheet_curtain(r, x0, y0, x1, y1, kind):
    """A bedsheet somebody nailed up: it sags, and one corner has come down."""
    w, h = x1 - x0, y1 - y0
    low = y0 + h * (0.05, 0.22, 0.10, 0.34)[kind % 4]
    t = (r.X - x0) / w
    top = y1 - 0.05 - 0.10 * np.sin(np.clip(t, 0, 1) * math.pi) - (0.36 * ramp(t, 0.72, 1.0) if kind % 3 == 1 else 0)
    m = r.box(x0, low, x1, y1) * (r.Y < top)
    if kind % 4 == 0:                                                            # stripes
        r.fill("#e9e4d6", m)
        r.fill("#5f86a8", m * ((r.X / 0.12) % 1 < 0.4), 0.9)
    elif kind % 4 == 1:                                                          # tie-dye
        d = np.sqrt((r.X - (x0 + x1) / 2) ** 2 + (r.Y - (y0 + h * 0.55)) ** 2) + 0.03 * np.sin(np.arctan2(r.Y - (y0 + h * 0.55), r.X - (x0 + x1) / 2) * 9)
        for i, c in enumerate(("#e8b83a", "#d8643a", "#b8406e", "#5a4a96", "#3f86a0", "#7aa850", "#e8b83a", "#d8643a", "#b8406e")):
            r.fill(c, m * (d >= i * 0.14))
    elif kind % 4 == 2:                                                          # a child's planets, kept
        r.fill("#2f4470", m)
        for i, c in enumerate(("#e8b83a", "#d8643a", "#8fb8c8", "#e8b83a", "#c9d4a0", "#d8643a")):
            cx, cy = x0 + w * (0.25 + 0.5 * (i % 2)), y0 + h * (0.22 + 0.14 * i)
            r.fill(c, m * r.oval(cx, cy, 0.09, 0.09))
            if i % 3 == 0:
                r.fill("#efe6c8", m * r.line(cx - 0.15, cy - 0.04, cx + 0.15, cy + 0.04, 0.022))
    else:                                                                        # checks
        r.fill("#e9dcc0", m)
        r.fill("#b8503f", m * ((r.X / 0.16) % 1 < 0.5), 0.55)
        r.fill("#b8503f", m * ((r.Y / 0.16) % 1 < 0.5), 0.55)
    r.shade(m * (0.5 + 0.5 * np.sin((r.X - x0) * 17 + np.sin(r.Y * 2.2) * 0.8)) * (0.35 + 0.65 * ramp(r.Y, low, y1)), SOOT, 0.5)
    r.light(m * (0.5 - 0.5 * np.sin((r.X - x0) * 17 + np.sin(r.Y * 2.2) * 0.8)), "#ffffff", 0.14)
    r.shade(r.box(x0, low - 0.06, x1, low), "#000000", 0.4)


def drapes(r, x0, y0, x1, y1, cloth, back=0.25, sheer=False, tie=True):
    """A pair of curtains drawn back; sheer: lace."""
    w, h = x1 - x0, y1 - y0
    t = np.clip((r.Y - y0) / h, 0, 1)
    swing = back + (0.5 - back) * ramp(t, 0.35, 1.0) ** 1.6 if tie else np.full_like(t, back)
    m = r.box(x0, y0, x1, y1) * np.maximum(r.X < x0 + w * swing, r.X > x1 - w * swing)
    r.fill(cloth, m, 0.74 if sheer else 0.95)
    r.shade(m * (0.5 + 0.5 * np.sin(r.X * 40 + r.Y * 3)), "#7d7466" if sheer else mix(cloth, "#000000", 0.6), 0.40)
    if sheer:
        r.fill("#fffaf0", r.box(x0, y1 - h * 0.12, x1, y1), 0.75)


def venetian(r, x0, y0, x1, y1, down=1.0, tilt=0.5, crooked=False, colour="#e4dcc6"):
    """A slatted blind. crooked: somebody looks out through it."""
    low = y1 - (y1 - y0) * down
    m = r.box(x0, low, x1, y1)
    y = r.Y + (0.10 * np.exp(-(((r.X - (x0 + x1) / 2) / 0.12) ** 2)) * np.exp(-(((r.Y - (y0 + y1) / 2) / 0.16) ** 2)) * np.sign(r.Y - (y0 + y1) / 2) if crooked else 0)
    f = (y / 0.075) % 1
    r.fill(colour, m * (f < 0.40 + 0.45 * tilt), 0.95)
    r.shade(m * (f < 0.16), SOOT, 0.55)
    for a in (0.22, 0.78):
        r.fill(mix(colour, "#8a7a5a", 0.5), m * r.box(x0 + (x1 - x0) * a - 0.012, low, x0 + (x1 - x0) * a + 0.012, y1))
    r.fill(mix(colour, "#8a7a5a", 0.35), r.box(x0, low, x1, low + 0.04))


def foil(r, x0, y0, x1, y1):
    """Kitchen foil taped over the glass, for someone who sleeps by day."""
    m = r.box(x0, y0, x1, y1)
    r.fill("#aab2b8", m)
    a = r.noise(0.16, 0.14, 3)
    r.light(m * ramp(a, 0.52, 0.72), "#ffffff", 0.75)
    r.shade(m * ramp(a, 0.50, 0.28), "#3c4854", 0.7)
    for i in range(1, 3):
        r.shade(r.box(x0, y0 + (y1 - y0) * i / 3 - 0.012, x1, y0 + (y1 - y0) * i / 3 + 0.004), "#2c343c", 0.6)
    for cx, cy in ((x0 + 0.05, y1 - 0.06), (x1 - 0.05, y1 - 0.06), (x0 + 0.05, y0 + 0.06), (x1 - 0.05, y0 + 0.06)):
        r.fill("#d8c88a", r.box(cx - 0.06, cy - 0.025, cx + 0.06, cy + 0.025))


def lamp(r, x, y, s=0.5, shade="#f7cf7a", base="#7a4a24"):
    r.fill("#ffdf9a", r.oval(x, y + s * 0.8, s * 0.75, s * 0.75, 0.9), 0.42)
    r.fill(base, r.box(x - 0.025, y, x + 0.025, y + s * 0.65))
    r.fill(shade, r.poly([(x - s * 0.32, y + s * 0.6), (x + s * 0.32, y + s * 0.6), (x + s * 0.17, y + s), (x - s * 0.17, y + s)]))


def sashes(r, st, x0, y0, x1, y1, lights, dress, bars=0):
    """The glass and sashes of one double-hung window. dress(r, i, a, b0, b, b1): paints what is behind light i's glass."""
    sash = st["sash"]
    lit = mix(sash, "#ffffff", 0.4)
    r.fill(mix(sash, "#000000", 0.4), r.box(x0, y0, x1, y1))
    r.fill(sash, r.box(x0 + 0.02, y0, x1 - 0.02, y1 - 0.02))
    w = (x1 - x0 - 0.055 * (lights + 1)) / lights
    mid = y0 + (y1 - y0) * 0.5
    for i in range(lights):
        a = x0 + 0.055 + i * (w + 0.055)
        dress(r, i, a, y0 + 0.07, a + w, y1 - 0.055)
        for j in range(1, bars):
            c = a + w * j / bars
            r.fill(sash, r.box(c - 0.014, mid, c + 0.014, y1 - 0.05))
        r.fill(sash, r.box(a, mid - 0.032, a + w, mid + 0.032))
        r.fill(lit, r.box(a, mid + 0.012, a + w, mid + 0.032), 0.8)
        r.fill(lit, r.box(a - 0.03, y0, a - 0.014, y1 - 0.02), 0.45)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.02, 0.34)), NIGHT, 0.6)
    r.shade(m * (1 - ramp(r.X - x0, 0.0, 0.10)), NIGHT, 0.45)


# ---------------------------------------------------------------- the far copy
def one_role(k):
    """Every face under the one role: the walls carry their own colour, so nothing jumps where the near copy and the far
    one swap, and the outside is one surface."""
    k.quads = [(pts, uv, t, "painted") for pts, uv, t, _ in k.quads]
    return k


def far_copy(k, name, png, shapes, size=(512, 256), density=9.0):
    """<name>_far: `shapes` are its few faces, [(four corners as in Skin.quad, how far out to look from, "" or the name of a
    plain colour), ...]. Each face's picture is taken off the near house by a ray a pixel, paint and baked shade together, and
    so is where its windows are, for the night."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import oc_build as oc
    small, lamps = k.sheet.small(), op.lamps_of(k.sheet)[..., 0]
    H, W = small.shape[:2]
    last = len(k.quads) if k.inner is None else k.inner
    verts, tris, of = [], [], []
    for n, (pts, _, _, _) in enumerate(k.quads[:last]):
        i = len(verts)
        verts += pts
        tris += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
        of += [(n, (0, 1, 2)), (n, (0, 2, 3))]
    tree = BVHTree.FromPolygons(verts, tris)
    far = op.Sheet(*size, ss=2)
    faces, plain = [], {}
    for n, (pts, out, kind) in enumerate(shapes):
        p = np.array(pts, float)
        if kind:
            if kind not in plain:
                plain[kind] = far.place(8, 8, 1, 1, name="plain " + kind)
                plain[kind].px[:] = rgb(kind)
            faces.append((p, plain[kind], None))
            continue
        nrm = np.cross(p[1] - p[0], p[3] - p[0])
        if np.linalg.norm(nrm) < 1e-6:
            nrm = np.cross(p[1] - p[0], p[2] - p[0])
        nrm /= np.linalg.norm(nrm)
        along = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
        up = np.cross(nrm, along)
        q = np.stack([(p - p[0]) @ along, (p - p[0]) @ up], 1)
        lo, hi = q.min(0), q.max(0)
        w, h = max(4, round((hi[0] - lo[0]) * density)), max(4, round((hi[1] - lo[1]) * density))
        r = far.place(w, h, hi[0] - lo[0], hi[1] - lo[1], name="face %d" % n)
        got, miss, glow = np.zeros((r.ny, r.nx, 3), np.float32), np.zeros((r.ny, r.nx), bool), np.zeros((r.ny, r.nx), np.float32)
        for b in range(r.ny):
            for a in range(r.nx):
                s = p[0] + along * (lo[0] + float(r.X[0, a])) + up * (lo[1] + float(r.Y[b, 0])) + nrm * out
                at, _, t, _ = tree.ray_cast(Vector(s), Vector(-nrm), out + 0.8)
                if at is None:
                    miss[b, a] = True
                    continue
                m, c = of[t]
                P, uv, _, _ = k.quads[m]
                A, B, C = (np.array(P[j]) for j in c)
                e0, e1, e2 = B - A, C - A, np.array(at) - A
                d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1
                den = d00 * d11 - d01 * d01 or 1e-9
                k1, k2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
                f = (1 - k1 - k2, k1, k2)
                u = sum(g * uv[j][0] for g, j in zip(f, c))
                v = sum(g * uv[j][1] for g, j in zip(f, c))
                i, j = min(H - 1, max(0, int(v))), int(u) % W
                got[b, a] = small[i, j] * sum(g * np.asarray(k.colours[m][q]) for g, q in zip(f, c))
                glow[b, a] = lamps[i, j]
        if miss.any():
            got[miss] = rgb("#2a2520")                       # an open doorway
        r.px[:] = got
        _far_lamps(r, glow.reshape(r.h, 2, r.w, 2).mean(axis=(1, 3)) > 0.3)
        faces.append((p, r, q - lo))
    far.save(png)
    for f in (op.layout_of(png), png.replace("_sheet", "_guide")):                # nobody paints a far copy by hand: it follows the near one
        if os.path.exists(f):
            os.remove(f)
    m = op.Skin(far)
    for p, r, q in faces:
        if q is None:
            m.quad(p, r.uv())
            continue
        x0, y0, x1, y1 = r.uv()
        m.quad_uv(p, [(x0 + (x1 - x0) * a / r.mw, y0 + (y1 - y0) * b / r.mh) for a, b in q])
    m.colours = [[np.ones(3)] * 4 for _ in m.quads]
    oc.reset()
    m.make(name, png)


def _far_lamps(r, on):
    """List the lit rectangles of a far picture, given as a mask a pixel each."""
    sx, sy = r.mw / r.w, r.mh / r.h
    for y0 in range(on.shape[0]):
        for x0 in range(on.shape[1]):
            if not on[y0, x0]:
                continue
            x1, y1 = x0, y0
            while x1 < on.shape[1] and on[y0, x1]:
                x1 += 1
            while y1 < on.shape[0] and on[y1, x0:x1].mean() > 0.5:
                y1 += 1
            on[y0:y1, x0:x1] = False
            if x1 - x0 > 1 and y1 - y0 > 1:
                op.glows(r, x0 * sx, r.mh - y1 * sy, x1 * sx, r.mh - y0 * sy)


def add_solid(obj, boxes):
    """More boxes (x0, x1, y0, y1, z0, z1) on the solid shape, for what this painting adds to the outline."""
    import bmesh
    b = bmesh.new()
    b.from_mesh(obj.data)
    for x0, x1, y0, y1, z0, z1 in boxes:
        v = [b.verts.new((x, -z, y)) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        fs = [b.faces.new([v[i] for i in f]) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
        bmesh.ops.recalc_face_normals(b, faces=fs)
    b.to_mesh(obj.data)
    b.free()
