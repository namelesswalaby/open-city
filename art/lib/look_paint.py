"""A painter and a mesh builder for buildings that carry ONE small painted image (the look test,
art/look_test.py). New for that test; the shared oc_build and oc_game are used and not changed.

The painter (Sheet, Region) works in numpy, which Blender brings with it, so nothing is installed.
Every mark is made here from numbers and a seed: no photo and no file is read. It paints at several
times the final size and shrinks it, in the way an artist would paint big and scale down, then
settles the sheet on 256 colours and writes a small palette PNG.

The mesh builder (Skin) makes only the faces that can be seen, each pointing at a piece of the
sheet, and bakes soft shade into the corners' colours with rays (dark under ledges, in corners and
near the ground).
"""
import math
import os
import struct
import sys
import zlib

import numpy as np


# ---------------------------------------------------------------- colour
def rgb(c):
    if isinstance(c, str):
        h = c.lstrip("#")
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    return np.asarray(c, np.float32)


def mix(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


def ramp(t, a, b):
    """0 at a, 1 at b, eased."""
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the sheet
class Sheet:
    def __init__(self, width, height, ss=4, seed=1, base="#8a7f70"):
        self.w, self.h, self.ss = width, height, ss
        self.px = np.empty((height * ss, width * ss, 3), np.float32)
        self.px[:] = rgb(base)
        self.rng = np.random.default_rng(seed)

    def region(self, x, y, w, h, mw, mh, wrap=False):
        """A piece of the sheet, x, y, w, h in final pixels, that stands for mw x mh metres."""
        return Region(self, x, y, w, h, mw, mh, wrap)

    def small(self):
        s = self.ss
        a = self.px.reshape(self.h, s, self.w, s, 3).mean(axis=(1, 3))
        return np.clip(a, 0, 1)

    def save(self, path, colours=256):
        """Shrink, settle on a palette, write a PNG."""
        a = (self.small() * 255.0).astype(np.float32)
        flat = a.reshape(-1, 3)
        rng = np.random.default_rng(7)
        some = flat[rng.choice(len(flat), min(24000, len(flat)), replace=False)]
        # start the palette spread evenly along brightness, then settle it (k-means)
        pal = some[np.argsort(some.sum(axis=1))][np.linspace(0, len(some) - 1, colours).astype(int)].copy()
        pal += rng.normal(0, 1.5, pal.shape)

        def nearest(p):
            out = np.empty(len(p), np.int64)
            pp = (pal ** 2).sum(axis=1)
            for i in range(0, len(p), 32768):
                q = p[i:i + 32768]
                out[i:i + 32768] = (pp - 2 * q @ pal.T).argmin(axis=1)
            return out
        for _ in range(14):
            n = nearest(some)
            for k in range(colours):
                m = n == k
                if m.any():
                    pal[k] = some[m].mean(axis=0)
                else:
                    pal[k] = some[rng.integers(len(some))]
        idx = nearest(flat).astype(np.uint8).reshape(self.h, self.w)
        write_png(path, idx, np.clip(np.round(pal), 0, 255).astype(np.uint8))


def write_png(path, idx, pal=None):
    """8-bit PNG: palette if `pal`, else RGB."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    h, w = idx.shape[:2]
    raw = b"".join(b"\0" + idx[y].tobytes() for y in range(h))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3 if pal is not None else 2, 0, 0, 0))
    if pal is not None:
        out += chunk(b"PLTE", pal.tobytes())
    out += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out)


# ---------------------------------------------------------------- a piece of the sheet
class Region:
    """Paint in metres: x to the right from the left edge, y UP from the bottom edge."""

    def __init__(self, sheet, x, y, w, h, mw, mh, wrap):
        self.sheet, self.rect, self.mw, self.mh, self.wrap = sheet, (x, y, w, h), mw, mh, wrap
        s = sheet.ss
        self.px = sheet.px[y * s:(y + h) * s, x * s:(x + w) * s]
        self.nx, self.ny = w * s, h * s
        self.X = ((np.arange(self.nx) + 0.5) / self.nx * mw).astype(np.float32)[None, :]
        self.Y = ((self.ny - np.arange(self.ny) - 0.5) / self.ny * mh).astype(np.float32)[:, None]
        self.rng = sheet.rng

    # --- where it lands on the model
    def uv(self, x0=None, y0=None, x1=None, y1=None):
        """Metres inside the piece to sheet pixels (u0, v_bottom, u1, v_top), kept half a pixel in."""
        x, y, w, h = self.rect
        x0, y0 = 0 if x0 is None else x0, 0 if y0 is None else y0
        x1, y1 = self.mw if x1 is None else x1, self.mh if y1 is None else y1

        def fx(m):
            p = x + m / self.mw * w
            return p if self.wrap else min(max(p, x + 0.5), x + w - 0.5)

        def fy(m):
            return min(max(y + h - m / self.mh * h, y + 0.5), y + h - 0.5)
        return (fx(x0), fy(y0), fx(x1), fy(y1))

    # --- masks
    def box(self, x0, y0, x1, y1, soft=0.0):
        e = max(soft, 1e-4)
        if soft:
            return (ramp(self.X, x0 - e, x0 + e) * (1 - ramp(self.X, x1 - e, x1 + e)) *
                    ramp(self.Y, y0 - e, y0 + e) * (1 - ramp(self.Y, y1 - e, y1 + e)))
        return ((self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)).astype(np.float32)

    def oval(self, cx, cy, rx, ry, soft=0.0):
        d = np.sqrt(((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2)
        return 1 - ramp(d, 1 - soft, 1 + soft) if soft else (d <= 1).astype(np.float32)

    def line(self, x0, y0, x1, y1, width, soft=0.0):
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy + 1e-9
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / L, 0, 1)
        d = np.sqrt((self.X - x0 - t * dx) ** 2 + (self.Y - y0 - t * dy) ** 2)
        return 1 - ramp(d, width / 2 - soft, width / 2 + soft) if soft else (d <= width / 2).astype(np.float32)

    def poly(self, pts):
        """A filled outline."""
        inside = np.zeros((self.ny, self.nx), bool)
        n = len(pts)
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
            if ya == yb:
                continue
            c = ((ya > self.Y) != (yb > self.Y)) & (self.X < (xb - xa) * (self.Y - ya) / (yb - ya) + xa)
            inside ^= np.broadcast_to(c, inside.shape)
        return inside.astype(np.float32)

    # --- noise, 0 to 1, in lumps of sx by sy metres; it meets itself at the sides of a wrapped piece
    def noise(self, sx, sy, octaves=3):
        out = np.zeros((self.ny, self.nx), np.float32)
        amp, total = 1.0, 0.0
        for o in range(octaves):
            gx = max(1, int(round(self.mw / sx * 2 ** o)))
            gy = max(1, int(round(self.mh / sy * 2 ** o)))
            if gx > self.nx or gy > self.ny:
                break
            g = self.rng.random((gy + 2, gx + 2)).astype(np.float32)
            if self.wrap:
                g[:, gx] = g[:, 0]
                g[:, gx + 1] = g[:, 1]
            u = self.X[0] / self.mw * gx
            v = self.Y[:, 0] / self.mh * gy
            iu, iv = np.minimum(u.astype(int), gx - 1 if self.wrap else gx), np.minimum(v.astype(int), gy)
            fu, fv = u - iu, v - iv
            fu, fv = fu * fu * (3 - 2 * fu), (fv * fv * (3 - 2 * fv))[:, None]
            a = g[iv][:, iu] * (1 - fu) + g[iv][:, iu + 1] * fu
            b = g[iv + 1][:, iu] * (1 - fu) + g[iv + 1][:, iu + 1] * fu
            out += amp * (a * (1 - fv) + b * fv)
            total += amp
            amp *= 0.5
        return out / total

    # --- laying paint on
    def fill(self, colour, mask=1.0, alpha=1.0):
        m = np.asarray(mask, np.float32) * alpha
        if m.ndim < 2:
            m = np.full((1, 1), m, np.float32)
        self.px[:] = self.px * (1 - m[..., None]) + rgb(colour) * m[..., None]

    def shade(self, mask, colour="#5a4636", alpha=1.0):
        """Darken as a glaze: the paint under it shows through."""
        m = (np.asarray(mask, np.float32) * alpha)
        self.px[:] = self.px * (1 - m[..., None] * (1 - rgb(colour)))

    def light(self, mask, colour="#ffe9b8", alpha=1.0):
        m = (np.asarray(mask, np.float32) * alpha)[..., None]
        self.px[:] = self.px + (1 - self.px) * rgb(colour) * m

    def mottle(self, sx, sy, amount, warm=True, octaves=3):
        """Uneven, brushed colour: warm where light, cool where dark."""
        n = (self.noise(sx, sy, octaves) - 0.5) * 2 * amount
        k = np.array([1.0, 0.92, 0.72] if warm else [1, 1, 1], np.float32)
        self.px[:] = np.clip(self.px * (1 + n[..., None] * k), 0, 1)

    def drip(self, x, y, length, width, colour="#5a4636", alpha=0.5):
        """A stain running down from (x, y): dark at the top, thinning, a little crooked."""
        t = (y - self.Y) / length
        on = ((t >= 0) & (t <= 1)).astype(np.float32)
        p = self.rng.random() * 6
        wob = np.sin(self.Y * 5 + p) * width * 0.25
        w = width * (0.55 + 0.45 * np.clip(1 - t, 0, 1))
        across = np.clip(1 - np.abs(self.X - x - wob) / w, 0, 1)
        self.shade(on * across ** 0.8 * np.clip(1 - t, 0, 1) ** 1.3, colour, alpha)

    def raised(self, x0, y0, x1, y1, edge, lit="#fff4d8", dark="#4a3a30", a=0.55, sunk=False):
        """The painted bevel of a panel: light on its top and left, dark at the bottom and right."""
        if sunk:
            lit, dark = dark, lit
        self.fill(lit, self.box(x0, y1 - edge, x1, y1), a)
        self.fill(lit, self.box(x0, y0, x0 + edge, y1), a * 0.6)
        self.fill(dark, self.box(x0, y0, x1, y0 + edge), a * 0.8)
        self.fill(dark, self.box(x1 - edge, y0, x1, y1), a * 0.55)

    def blocks(self, colour, w, h, joint, joint_colour, vary=0.05, offset=0.5, tints=(), chance=0.0,
               lip=0.0, x0=0.0, y0=0.0):
        """Courses of brick or stone over the whole piece, each one its own tone."""
        row = np.floor((self.Y - y0) / h).astype(int)
        shift = (row % 2) * offset * w
        col = np.floor((self.X - x0 + shift) / w).astype(int)
        fx = (self.X - x0 + shift) / w - col
        fy = (self.Y - y0) / h - row
        cols, rows = int(math.ceil(self.mw / w)) + 3, int(math.ceil(self.mh / h)) + 3
        if self.wrap:
            col = col % int(round(self.mw / w))
        tone = 1 + self.rng.normal(0, vary, (rows, cols)).astype(np.float32)
        r, c = np.broadcast_arrays((row + 1) % rows, (col + 1) % cols)
        base = np.empty((rows, cols, 3), np.float32)
        base[:] = rgb(colour)
        for t in tints:
            pick = self.rng.random((rows, cols)) < chance / max(1, len(tints))
            base[pick] = rgb(t)
        self.px[:] = np.clip(base[r, c] * tone[r, c][..., None], 0, 1)
        jx, jy = joint / w / 2, joint / h / 2
        if lip:
            self.light(((fy > 1 - jy - lip) & (fy <= 1 - jy)).astype(np.float32) * np.ones_like(fx), alpha=0.16)
            self.shade(((fy < jy + lip) & (fy >= jy)).astype(np.float32) * np.ones_like(fx), alpha=0.22)
        gap = (fx < jx) | (fx > 1 - jx) | (fy < jy) | (fy > 1 - jy)
        self.fill(joint_colour, gap.astype(np.float32), 0.85)

    # --- letters
    def letters(self, text, cx, base, height, colour, thick=0.2, thin=0.09, gap=0.22, squeeze=1.0, wobble=0.0,
                serif=True, shade=None, shade_off=(0.06, -0.06), alpha=1.0):
        """Sign-writer's capitals: a flat brush held level, so uprights are fat and bars thin."""
        def width_of(ch):
            return GLYPH_W.get(ch, 0.62) * squeeze
        total = sum(width_of(c) + gap for c in text) - gap
        x = cx - total * height / 2
        mask = np.zeros((self.ny, self.nx), np.float32)
        sx, sy = self.nx / self.mw, self.ny / self.mh
        for ch in text:
            w = width_of(ch)
            dy = self.rng.normal(0, wobble) if wobble else 0.0
            tilt = self.rng.normal(0, wobble) if wobble else 0.0
            strokes = list(GLYPHS_.get(ch, []))
            if serif:
                strokes += SERIFS.get(ch, [])
            for st in strokes:
                pts = np.array(st, np.float32)
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    n = max(2, int(math.hypot((bx - ax) * w * height * sx, (by - ay) * height * sy) * 0.8))
                    for t in np.linspace(0, 1, n):
                        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                        qx = x + (px * (w - thick) + thick / 2 + tilt * (py - 0.5)) * height
                        qy = base + (py * (1 - thin) + thin / 2 + dy) * height
                        c0, c1 = (qx - thick * height / 2) * sx, (qx + thick * height / 2) * sx
                        r0, r1 = self.ny - (qy + thin * height / 2) * sy, self.ny - (qy - thin * height / 2) * sy
                        mask[max(0, int(round(r0))):max(0, int(round(r1))), max(0, int(round(c0))):max(0, int(round(c1)))] = 1
            x += (w + gap) * height
        if shade is not None:
            ox, oy = int(round(shade_off[0] * height * sx)), int(round(-shade_off[1] * height * sy))
            for k in range(1, 5):
                self.fill(shade, np.roll(np.roll(mask, ox * k // 4, 1), oy * k // 4, 0), alpha)
        self.fill(colour, mask, alpha)
        return mask


def _arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# Strokes on a square one wide and one high; the brush gives them their weight.
GLYPHS_ = {
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.34), (0.8, 0.34)]],
    "B": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.55, 1)] + _arc(0.55, 0.76, 0.35, 0.24, 90, -90) + [(0.1, 0.52)],
          [(0.55, 0.52)] + _arc(0.55, 0.26, 0.45, 0.26, 90, -90) + [(0.1, 0)]],
    "C": [_arc(0.5, 0.5, 0.5, 0.5, 48, 312, 24)],
    "D": [[(0.1, 0), (0.1, 1), (0.45, 1)] + _arc(0.45, 0.5, 0.55, 0.5, 90, -90, 20) + [(0.1, 0)]],
    "E": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.95, 1), (0.95, 0.86)], [(0.1, 0.52), (0.7, 0.52)], [(0.1, 0), (0.98, 0), (0.98, 0.15)]],
    "F": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.95, 1), (0.95, 0.86)], [(0.1, 0.52), (0.7, 0.52)]],
    "G": [_arc(0.5, 0.5, 0.5, 0.5, 48, 330, 24) + [(0.95, 0.42)], [(0.6, 0.42), (1, 0.42)]],
    "H": [[(0.08, 0), (0.08, 1)], [(0.92, 0), (0.92, 1)], [(0.08, 0.5), (0.92, 0.5)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "K": [[(0.08, 0), (0.08, 1)], [(0.95, 1), (0.1, 0.42)], [(0.35, 0.6), (0.98, 0)]],
    "L": [[(0.1, 1), (0.1, 0)], [(0.1, 0), (0.98, 0), (0.98, 0.16)]],
    "M": [[(0.05, 0), (0.05, 1), (0.5, 0.2), (0.95, 1), (0.95, 0)]],
    "N": [[(0.08, 0), (0.08, 1), (0.92, 0), (0.92, 1)]],
    "O": [_arc(0.5, 0.5, 0.5, 0.5, 0, 360, 30)],
    "P": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.55, 1)] + _arc(0.55, 0.73, 0.42, 0.27, 90, -90) + [(0.1, 0.46)]],
    "R": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.5, 1)] + _arc(0.5, 0.75, 0.4, 0.25, 90, -90) + [(0.1, 0.5)], [(0.5, 0.5), (0.98, 0)]],
    "S": [_arc(0.5, 0.75, 0.42, 0.25, 30, 250, 16) + _arc(0.5, 0.26, 0.46, 0.26, 80, -150, 18)],
    "T": [[(0.5, 0), (0.5, 1)], [(0, 0.86), (0, 1), (1, 1), (1, 0.86)]],
    "U": [[(0.08, 1), (0.08, 0.35)] + _arc(0.5, 0.35, 0.42, 0.35, 180, 360, 16) + [(0.92, 1)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "W": [[(0, 1), (0.25, 0), (0.5, 0.8), (0.75, 0), (1, 1)]],
    "Y": [[(0, 1), (0.5, 0.45), (1, 1)], [(0.5, 0.45), (0.5, 0)]],
    "1": [[(0.5, 0), (0.5, 1), (0.25, 0.85)]],
    "2": [_arc(0.5, 0.72, 0.45, 0.28, 170, -30, 14) + [(0.05, 0), (1, 0)]],
    "3": [_arc(0.45, 0.75, 0.42, 0.25, 150, -90, 14), _arc(0.45, 0.26, 0.5, 0.26, 90, -150, 16)],
    "4": [[(0.7, 0), (0.7, 1), (0, 0.3), (1, 0.3)]],
    "5": [[(0.95, 1), (0.15, 1), (0.1, 0.55)] + _arc(0.48, 0.32, 0.48, 0.32, 120, -150, 16)],
    "6": [_arc(0.5, 0.3, 0.46, 0.3, 0, 360, 20), [(0.04, 0.3), (0.2, 0.75), (0.8, 1)]],
    "8": [_arc(0.5, 0.76, 0.38, 0.24, 0, 360, 18), _arc(0.5, 0.26, 0.46, 0.26, 0, 360, 20)],
    "9": [_arc(0.5, 0.7, 0.46, 0.3, 0, 360, 20), [(0.96, 0.7), (0.8, 0.25), (0.2, 0)]],
    "&": [[(1, 0), (0.2, 0.75)] + _arc(0.45, 0.82, 0.25, 0.18, 180, 0, 8) + [(0.1, 0.4)] + _arc(0.42, 0.24, 0.4, 0.24, 160, 320, 10) + [(1, 0.5)]],
    "-": [[(0.1, 0.5), (0.9, 0.5)]],
    ".": [[(0.5, 0), (0.5, 0.05)]],
}
GLYPH_W = {" ": 0.32, "I": 0.36, "M": 0.92, "W": 1.0, "O": 0.76, "C": 0.72, "D": 0.74, "G": 0.78, "H": 0.74, "N": 0.76,
           "A": 0.78, "V": 0.74, "Y": 0.72, "K": 0.74, "R": 0.7, "U": 0.74, "1": 0.36, "-": 0.4, ".": 0.24, "&": 0.8}


def _feet(*at):
    return [[(max(0.0, x - s), y), (min(1.0, x + s), y)] for x, y, s in at]


SERIFS = {
    "A": _feet((0.02, 0, 0.16), (0.98, 0, 0.16)), "B": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)),
    "D": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)), "E": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)),
    "F": _feet((0.12, 0, 0.2), (0.05, 1, 0.1)), "H": _feet((0.08, 0, 0.17), (0.08, 1, 0.17), (0.92, 0, 0.17), (0.92, 1, 0.17)),
    "I": _feet((0.5, 0, 0.5), (0.5, 1, 0.5)), "K": _feet((0.08, 0, 0.17), (0.08, 1, 0.17), (0.95, 0, 0.15), (0.92, 1, 0.15)),
    "L": _feet((0.12, 1, 0.2), (0.05, 0, 0.1)), "M": _feet((0.05, 0, 0.14), (0.95, 0, 0.14)),
    "N": _feet((0.08, 0, 0.17), (0.92, 1, 0.17)), "P": _feet((0.12, 0, 0.2), (0.05, 1, 0.1)),
    "R": _feet((0.12, 0, 0.18), (0.05, 1, 0.1)), "T": _feet((0.5, 0, 0.2)), "U": _feet((0.08, 1, 0.17), (0.92, 1, 0.17)),
    "V": _feet((0.05, 1, 0.15), (0.95, 1, 0.15)), "W": _feet((0.02, 1, 0.12), (0.98, 1, 0.12)),
    "Y": _feet((0.02, 1, 0.15), (0.98, 1, 0.15), (0.5, 0, 0.2)), "1": _feet((0.5, 0, 0.5)),
}


# ---------------------------------------------------------------- the model
class Skin:
    """The seen faces of a building, in the game's axes (x east, y up, z south), one material."""

    def __init__(self, sheet):
        self.sheet = sheet
        self.quads = []         # (four corners from the bottom left as seen, four uv pixels, tint)

    def quad(self, pts, uv, tint=1.0):
        """pts: bottom left, bottom right, top right, top left as seen from outside. uv: from Region.uv."""
        u0, v0, u1, v1 = uv
        self.quads.append(([tuple(float(c) for c in p) for p in pts], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint))

    def face(self, o, du, dv, uv, us=(), vs=(), tint=1.0):
        """A flat rectangle from corner o along du and dv, cut at the fractions us, vs so the baked shade has corners."""
        cu, cv = [0.0] + sorted(us) + [1.0], [0.0] + sorted(vs) + [1.0]
        u0, v0, u1, v1 = uv

        def p(a, b):
            return tuple(o[i] + du[i] * a + dv[i] * b for i in range(3))
        for a0, a1 in zip(cu, cu[1:]):
            for b0, b1 in zip(cv, cv[1:]):
                self.quad((p(a0, b0), p(a1, b0), p(a1, b1), p(a0, b1)),
                          (u0 + (u1 - u0) * a0, v0 + (v1 - v0) * b0, u0 + (u1 - u0) * a1, v0 + (v1 - v0) * b1), tint)

    # the six ways a flat face can look, by the way it faces
    def south(self, x0, x1, y0, y1, z, uv, **k):
        self.face((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), uv, **k)

    def north(self, x0, x1, y0, y1, z, uv, **k):
        self.face((x1, y0, z), (x0 - x1, 0, 0), (0, y1 - y0, 0), uv, **k)

    def east(self, z0, z1, y0, y1, x, uv, **k):
        self.face((x, y0, z1), (0, 0, z0 - z1), (0, y1 - y0, 0), uv, **k)

    def west(self, z0, z1, y0, y1, x, uv, **k):
        self.face((x, y0, z0), (0, 0, z1 - z0), (0, y1 - y0, 0), uv, **k)

    def up(self, x0, x1, z0, z1, y, uv, **k):
        self.face((x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), uv, **k)

    def down(self, x0, x1, z0, z1, y, uv, **k):
        self.face((x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), uv, **k)

    def box(self, x0, x1, y0, y1, z0, z1, uv, sides="NSEWUD", uvs=None, **k):
        """A box, only the named sides; uvs = {side: uv} where one differs."""
        uvs = uvs or {}
        at = {"S": (self.south, (x0, x1, y0, y1, z1)), "N": (self.north, (x0, x1, y0, y1, z0)),
              "E": (self.east, (z0, z1, y0, y1, x1)), "W": (self.west, (z0, z1, y0, y1, x0)),
              "U": (self.up, (x0, x1, z0, z1, y1)), "D": (self.down, (x0, x1, z0, z1, y0))}
        for s in sides:
            f, a = at[s]
            f(*a, uvs.get(s, uv), **k)

    def tiled(self, way, a0, a1, y0, y1, at, region, tint=1.0, slide=0.0, y_from=0.0, step=None):
        """A wall of a wrapped strip: long quads, cut only where the strip ends going up. `slide` moves each
        higher row along (whole bricks) so the eye finds no repeat."""
        y, row = y0, 0
        lo = y_from
        while y < y1 - 1e-6:
            hi = min(region.mh, lo + (y1 - y))
            f = getattr(self, way)
            f(a0, a1, y, y + hi - lo, at, region.uv(slide * row, lo, slide * row + (a1 - a0), hi), tint=tint)
            y += hi - lo
            lo = 0.0
            row += 1

    # --- baked shade
    def bake(self, reach=3.0, rays=96, strength=0.75, ground=(0.70, 2.6), inside=None, floor=0.30, tint_at=None):
        """One colour a corner: how much open air it sees within `reach` metres, times the grime near the ground.
        inside(point) -> a base brightness for corners under a roof. tint_at(point, normal) -> extra colour."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        verts, tris = [], []
        for pts, _, _ in self.quads:
            i = len(verts)
            verts += pts
            tris += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
        g = len(verts)
        verts += [(-200, -0.02, -200), (200, -0.02, -200), (200, -0.02, 200), (-200, -0.02, 200)]
        tris += [(g, g + 1, g + 2), (g, g + 2, g + 3)]
        tree = BVHTree.FromPolygons(verts, tris)
        rng = np.random.default_rng(3)
        ball = rng.normal(size=(rays * 2, 3))
        ball /= np.linalg.norm(ball, axis=1)[:, None]
        self.colours = []
        seen = {}
        for pts, _, tint in self.quads:
            p = np.array(pts)
            n = np.cross(p[1] - p[0], p[3] - p[0])
            n /= np.linalg.norm(n) or 1
            mid = p.mean(axis=0)
            out = []
            for q in p:
                key = (tuple(np.round(q, 2)), tuple(np.round(n, 2)), tuple(np.sign(np.round(mid - q, 3))))
                if key not in seen:
                    to = mid - q
                    at = q + to / (np.linalg.norm(to) or 1) * min(0.12, np.linalg.norm(to) * 0.4) + n * 0.02
                    hit = 0.0
                    dirs = ball + n * 1.001
                    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
                    for d in dirs[:rays]:
                        h = tree.ray_cast(Vector(at), Vector(d), reach)
                        if h[0] is not None:
                            hit += 1 - (h[3] / reach) ** 1.5
                    a = 1 - strength * hit / rays
                    if inside is None or inside(at) is None:
                        a *= ground[0] + (1 - ground[0]) * float(ramp(np.float32(q[1]), 0.0, ground[1]))
                    else:
                        a *= inside(at)
                    a = max(a, floor)
                    # shade goes warm brown, not grey
                    c = np.array([a ** 0.90, a ** 1.0, a ** 1.06])
                    if tint_at:
                        c = c * np.array(tint_at(q, n))
                    seen[key] = c
                c = seen[key] * rgb([tint] * 3 if isinstance(tint, (int, float)) else tint)
                out.append(np.clip(c, 0, 1))
            self.colours.append(out)

    def make(self, name, png):
        """The Blender object: one material named after its use, one image."""
        import bpy
        mesh = bpy.data.meshes.new(name)
        verts, faces, uvs, cols = [], [], [], []
        W, H = self.sheet.w, self.sheet.h
        for (pts, uv, _), cc in zip(self.quads, self.colours):
            i = len(verts)
            verts += [(p[0], -p[2], p[1]) for p in pts]
            # cut the way the shade runs, so it does not crease
            lum = [float(c.sum()) for c in cc]
            order = (0, 1, 2, 0, 2, 3) if abs(lum[0] - lum[2]) <= abs(lum[1] - lum[3]) else (0, 1, 3, 1, 2, 3)
            for t in (order[:3], order[3:]):
                faces.append([i + k for k in t])
                uvs += [(uv[k][0] / W, 1 - uv[k][1] / H) for k in t]
                cols += [cc[k] for k in t]
        mesh.from_pydata(verts, [], faces)
        layer = mesh.uv_layers.new(name="UVMap")
        colour = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        for i, (u, c) in enumerate(zip(uvs, cols)):
            layer.data[i].uv = u
            colour.data[i].color_srgb = (*[float(x) for x in c], 1.0)
        mesh.color_attributes.active_color = colour
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(painted_material("painted", png))
        return obj


def painted_material(name, png):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    t = m.node_tree
    b = t.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Metallic"].default_value = 0.0
    i = t.nodes.new("ShaderNodeTexImage")
    i.image = bpy.data.images.load(png)
    t.links.new(i.outputs["Color"], b.inputs["Base Color"])
    return m


def borrow_solid(module, name):
    """Run today's model script as far as its export and keep only its solid shape, so the painted building is walked
    in, bumped into and stood on exactly like the one beside it. Its file and pictures are not written."""
    import bpy
    import oc_build as oc

    class Done(Exception):
        pass
    kept = {}

    def catch(_name, parts, **_):
        kept["parts"] = parts
        raise Done
    was, oc.export = oc.export, catch
    try:
        module.build()
    except Done:
        pass
    finally:
        oc.export = was
    seen, solid = kept["parts"]
    seen.bm.free()
    bpy.data.objects.remove(seen.obj)
    solid.finish()
    solid.obj.data.materials.clear()
    return solid.obj


def export_painted(name, root, notes):
    """Write the .glb with its image inside and its record. oc_build.export leaves out UVs and corner colours (no
    model had an image before), so this test writes its own."""
    import json
    import bpy
    out = os.path.join(root, "mods", "base", "models", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True,
                              export_materials="EXPORT", export_normals=True, export_texcoords=True,
                              export_vertex_color="ACTIVE", export_image_format="AUTO",
                              export_animations=False, export_cameras=False, export_lights=False)
    rec = measure(out)
    rec.update(model=name, file="mods/base/models/%s.glb" % name, blender=bpy.app.version_string, notes=notes)
    with open(os.path.join(root, "art", "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)
    print("OC_BUILD %s: %d triangles drawn in %d surfaces, %d bytes" % (name, rec["triangles_drawn"], rec["surfaces_drawn"], rec["bytes"]))
    sys.stdout.flush()
    return rec


def measure(path):
    """What a .glb holds, read from the file itself."""
    import json
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20 + n])
    body = data[20 + n + 8:]
    out = {"bytes": len(data), "triangles_drawn": 0, "surfaces_drawn": 0, "triangles_solid": 0, "vertices_drawn": 0, "images": []}
    for node in g["nodes"]:
        if "mesh" not in node:
            continue
        for p in g["meshes"][node["mesh"]]["primitives"]:
            tris = g["accessors"][p["indices"]]["count"] // 3
            if "colonly" in node["name"]:
                out["triangles_solid"] += tris
            else:
                out["triangles_drawn"] += tris
                out["surfaces_drawn"] += 1
                out["vertices_drawn"] += g["accessors"][p["attributes"]["POSITION"]]["count"]
                out.setdefault("attributes", sorted(p["attributes"]))
    for im in g.get("images", []):
        v = g["bufferViews"][im["bufferView"]]
        png = body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        w, h = struct.unpack(">II", png[16:24])
        out["images"].append({"size": [w, h], "png_bytes": len(png),
                              "video_memory_rgba8_kb": round(sum(max(1, w >> i) * max(1, h >> i) * 4 for i in range(12)) / 1024),
                              "video_memory_bc1_kb": round(sum(max(1, ((w >> i) + 3) // 4) * max(1, ((h >> i) + 3) // 4) * 8 for i in range(11)) / 1024)})
    return out
