"""One painted image for a whole house, made with numpy and a seed: siding, brick, shingles, windows, stains.

A Plane is a flat piece of a model with a picture of its own: where it starts, which way its picture's two sides run (both
one metre long, in the game's axes) and how big it is. pack() finds every plane and every plain colour a place in one square
image at the finest scale that fits; paint() fills it. No photographs, and nothing read from a file.
"""
import numpy as np

PAD = 2                                         # pixels painted past every edge, so neighbours never bleed in
CHIP = 24                                       # a plain colour's square, in pixels


def rgb(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(c, str) else np.array(c, float)


def noise(r, h, w, cell):
    """Soft blotches `cell` pixels across, 0 to 1."""
    gh, gw = int(h / cell) + 3, int(w / cell) + 3
    g = r.random((gh, gw))
    y, x = np.arange(h) / cell, np.arange(w) / cell
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None, :]
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    c, d = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class Plane:
    def __init__(self, o, u, v, w, h, how, colour, scale=1.0, windows=(), doors=(), marks=(), trim="#ece7da", grime=0.0, shade=0.0, ends=0.0, line=None):
        self.o, self.u, self.v, self.w, self.h = o, u, v, w, h
        self.how, self.colour, self.scale, self.trim, self.grime, self.shade, self.ends, self.line = how, colour, scale, trim, grime, shade, ends, line
        self.windows, self.doors, self.marks = list(windows), list(doors), list(marks)

    def at(self, p):
        d = [p[i] - self.o[i] for i in range(3)]
        return sum(d[i] * self.u[i] for i in range(3)), sum(d[i] * self.v[i] for i in range(3))


def _table(r, idx, spread):
    """A tone for each number in idx, the same wherever the number is met again."""
    i = idx.astype(int)
    lo = i.min()
    return 1 + spread * (r.random(i.max() - lo + 1)[i - lo] * 2 - 1)


def _skin(how, U, Y, r, px):
    """Tone (a multiplier) of a surface at u, y in metres; px is a pixel in metres."""
    name, p = how if isinstance(how, tuple) else (how, None)
    one = np.ones(U.shape)
    if name == "laps":
        p = p or 0.2
        row, t = np.floor(Y / p), (Y / p) % 1
        k = one * _table(r, row, 0.05) * (0.94 + 0.1 * t)
        k *= np.where(t * p < px * 1.05, 0.72, 1)
        joint = (U + row * 1.37) % 3.4
        return k * np.where(joint < px * 0.9, 0.86, 1)
    if name == "battens":
        p = p or 0.4
        t = (U % p)
        return one * _table(r, np.floor(U / p), 0.05) * np.where(t < 0.05, 1.08, 1) * np.where((t >= 0.05) & (t < 0.05 + px * 1.05), 0.7, 1)
    if name == "slats":                         # boards with the dark showing between them
        p = p or 0.2
        row = np.floor(Y / p)
        t = (Y % p)
        return one * _table(r, row, 0.09) * np.where(t < 0.05, 0.22, 1) * np.where(((U + row * 0.7) % 2.6) < px, 0.7, 1)
    if name == "tin":
        p = p or 0.16
        return one * (0.93 + 0.11 * np.sin(U / p * 2 * np.pi)) * _table(r, np.floor(U / 0.8), 0.05) * np.where(((Y + 0.4) % 2.4) < px, 0.8, 1)
    if name in ("brick", "block", "shingle"):
        ph, pw = p or {"brick": (0.1, 0.3), "block": (0.2, 0.42), "shingle": (0.24, 0.34)}[name]
        row = np.floor(Y / ph)
        x = U / pw + (row % 2) * 0.5 + (_table(r, row, 0.2) if name == "shingle" else 0)
        tone = _table(r, (np.floor(x) - np.floor(x).min()) * 7 + (row - row.min()) * 131, 0.13 if name == "shingle" else 0.17)
        edge = ((x % 1) * pw < px) | ((Y / ph % 1) * ph < px)
        return tone * np.where(edge, 0.72 if name == "shingle" else 1.22, 1)
    if name == "stone":
        k, y, top = one * 1.18, Y.min(), Y.max()
        while y < top:
            t = r.uniform(0.2, 0.4)
            u = U.min() - r.random() * 0.5
            while u < U.max():
                w = r.uniform(0.3, 0.9)
                k[(Y > y + px) & (Y < y + t) & (U > u + px) & (U < u + w)] = r.uniform(0.74, 1.04)
                u += w
            y += t
        return k
    if name == "seams":
        p = p or 0.5
        t = U % p
        return one * _table(r, np.floor(U / p), 0.04) * np.where(t < px, 1.2, 1) * np.where((t >= px) & (t < 2 * px), 0.75, 1)
    if name == "boards":
        p = p or 0.16
        row = np.floor(Y / p)
        x = np.floor(U / 1.9 + _table(r, row, 0.5))
        return _table(r, (x - x.min()) * 5 + (row - row.min()) * 17, 0.12) * np.where((Y % p) < px * 0.8, 0.78, 1)
    if name == "tiles":
        p = p or 0.4
        return np.where((np.floor(U / p) + np.floor(Y / p)) % 2 > 0, 1.05, 0.93)
    return one


def _rect(img, U, Y, u0, u1, y0, y1, c, a=1.0):
    m = (U >= u0) & (U < u1) & (Y >= y0) & (Y < y1)
    img[m] = img[m] * (1 - a) + rgb(c) * a


def _face(pl, W, H, dens, r, ou, oy):
    """The picture of one plane; ou, oy: where its corner is, so that laps meet round a corner and up a gable."""
    U, Y = np.meshgrid((np.arange(W) - PAD + 0.5) / dens + ou, (np.arange(H) - PAD + 0.5) / dens + oy)
    px = 1 / dens
    img = rgb(pl.colour)[None, None, :] * _skin(pl.how, U, Y, r, px)[:, :, None]
    blot = noise(r, H, W, max(3, dens * 1.3)) * 0.6 + noise(r, H, W, max(2, dens * 0.3)) * 0.4
    img *= (0.91 + 0.17 * blot)[:, :, None]
    v = Y - oy
    if pl.shade:                                # under the eaves
        img *= (1 - 0.42 * np.clip(1 - (pl.h - v) / pl.shade, 0, 1) ** 1.3)[:, :, None]
    if pl.grime:                                # splashed up from the ground
        g = np.clip(1 - v / (pl.grime * (0.5 + noise(r, H, W, max(2, dens * 0.5)))), 0, 1) * 0.55
        img = img * (1 - g[:, :, None]) + rgb("#4b4234") * g[:, :, None]
    for m in pl.marks:                          # (u0, u1, y0, y1, colour) or with a strength after it
        _rect(img, U, Y, *m)
    if pl.ends:
        for u0, u1 in ((ou, ou + pl.ends), (ou + pl.w - pl.ends, ou + pl.w)):
            _rect(img, U, Y, u0 - (1 if u0 == ou else 0), u1 + (1 if u0 != ou else 0), oy - 1, oy + pl.h + 1, pl.trim)
            _rect(img, U, Y, u1 if u0 == ou else u0 - px, (u1 if u0 == ou else u0 - px) + px, oy, oy + pl.h, "#000000", 0.3)
    for w in pl.windows:
        mid, wide, s, h = w["mid"], w["width"], w["sill"], w["head"]
        a, b, casing = mid - wide / 2, mid + wide / 2, w.get("casing") or pl.trim
        for k in range(3):                      # what the rain brought down from the sill
            u = r.uniform(a, b)
            _rect(img, U, Y, u, u + r.uniform(1, 2.5) * px, s - r.uniform(0.3, 0.9), s, "#3a332a", 0.16)
        for k in w.get("shutters", ()):
            c = mid + k * (wide / 2 + 0.31)
            _rect(img, U, Y, c - 0.2, c + 0.2, s - 0.04, h + 0.04, w["shutter"])
            for q in np.arange(s, h, 0.1):
                _rect(img, U, Y, c - 0.14, c + 0.14, q, q + px, "#000000", 0.22)
        _rect(img, U, Y, a - 0.12, b + 0.12 + px, s - 0.14, h + 0.12, "#000000", 0.3)
        _rect(img, U, Y, a - 0.11, b + 0.11, s - 0.08, h + 0.13, casing)
        m = (U >= a) & (U < b) & (Y >= s) & (Y < h)
        f = np.clip((Y - s) / (h - s) + 0.35 * np.sin((U - a) * 2.2 + mid), 0, 1)[:, :, None]
        img[m] = (rgb("#1d262d") * (1 - f) + rgb("#5c7180") * f)[m]
        if w.get("blind"):
            _rect(img, U, Y, a, b, h - (h - s) * w["blind"], h, "#cfc6ab", 0.85)
        _rect(img, U, Y, a, b, h - 1.2 * px, h, "#000000", 0.45)
        n = w.get("lights", 1)
        for k in range(1, n):
            u = a + k * wide / n
            _rect(img, U, Y, u - 0.035, u + 0.035, s, h, casing)
        if w.get("hung", True):
            _rect(img, U, Y, a, b, (s + h) / 2 - 0.03, (s + h) / 2 + 0.03, casing)
    for d in pl.doors:                          # a casing round the opening, and dark in it for the far model
        a, b = d["mid"] - d["width"] / 2, d["mid"] + d["width"] / 2
        _rect(img, U, Y, a - 0.14, b + 0.14, d["sill"], d["head"] + 0.15, "#000000", 0.25)
        _rect(img, U, Y, a - 0.12, b + 0.12, d["sill"], d["head"] + 0.13, d.get("casing") or pl.trim)
        _rect(img, U, Y, a, b, d["sill"], d["head"], d.get("panel") or "#26221e")
        if d.get("panel"):                      # a shut door, painted: its boards or its four panels
            n = max(1, int(round((d["head"] - d["sill"]) / 0.55)))
            for k in range(1, n):
                q = d["sill"] + k * (d["head"] - d["sill"]) / n
                _rect(img, U, Y, a, b, q, q + px, "#000000", 0.35)
    return img


def pack(planes, chips, size):
    """Places for all: [(x, y, w, h)] of the planes, {colour: (x, y)} of the chips, and pixels to the metre."""
    dens = 48.0
    while dens > 6:
        boxes = [(int(p.h * dens * p.scale) + 1 + 2 * PAD, int(p.w * dens * p.scale) + 1 + 2 * PAD, i) for i, p in enumerate(planes)]
        boxes += [(CHIP, CHIP, c) for c in chips]
        x = y = row = 0
        out, ok = {}, True
        for h, w, i in sorted(boxes, key=lambda b: (-b[0], -b[1])):
            if x + w > size:
                x, y, row = 0, y + row, 0
            if w > size or y + h > size:
                ok = False
                break
            out[i] = (x, y, w, h)
            x, row = x + w, max(row, h)
        if ok:
            return out, dens
        dens *= 0.97
    raise ValueError("the planes do not fit the image")


def paint(planes, chips, places, dens, size, seed):
    """The image, rows from the bottom, 0 to 1."""
    out = np.full((size, size, 3), 0.4)
    for i, p in enumerate(planes):
        x, y, w, h = places[i]
        ou = sum(p.o[k] * p.u[k] for k in range(3))
        oy = sum(p.o[k] * p.v[k] for k in range(3))
        out[y:y + h, x:x + w] = _face(p, w, h, dens * p.scale, np.random.default_rng(seed * 1000 + i), ou, oy)
    for k, (key, (c, how)) in enumerate(sorted(chips.items())):
        x, y, w, h = places[key]
        r = np.random.default_rng(seed * 77 + k)
        t = np.linspace(0, 1, h)[:, None]
        tone = 0.86 + 0.17 * t                  # darker at the foot: what little light there is indoors comes from above
        if how == "wood":
            tone = tone * (1 + 0.1 * (r.random((1, w)) - 0.5)) * (1 + 0.05 * (r.random((h, w)) - 0.5))
        else:
            tone = tone * (1 + 0.07 * (noise(r, h, w, 5) - 0.5)) * np.ones((h, w))
        out[y:y + h, x:x + w] = rgb(c)[None, None, :] * tone[:, :, None]
    return np.clip(out, 0, 1)
