"""Borg's badge and the lettering on its vehicles, shared by art/borg.py (the mark alone) and
art/borg220.py (the Borg 220 pickup). The PC's item 378.

The badge is our own: a fortress, because a borg is a castle or stronghold (walaby,
2026-12-09, afternoon: "isn't Borg also, a Swedish word"). A heavy round plate of steel, a
field of the brand's red inside it, and on the field a gatehouse in steel: two towers with
battlements, a wall between them with three merlons, and a dark arched gate.

Measured as art/lib/oc_build.py measures (Blender's axes): x is the vehicle's left, -y its
front, z up. A badge faces along y (`face` -1 looks to the front, +1 to the back).

The letters are strokes (the models have no text): "2", "0", "4", "x" and a fuel pump, enough
for "220", "4x4" and the fuel badge. Each glyph is 0.6 units wide and 1 unit tall.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND_FILE = os.path.join(HERE, "..", "..", "mods", "base", "brands", "borg.json")


def colours():
    """The brand's colours, from mods/base/brands/borg.json ("colors")."""
    with open(BRAND_FILE, encoding="utf-8") as f:
        return json.load(f)["colors"]


def materials(oc):
    """The badge's materials, by role: steel (the plate and the gatehouse), field, gate."""
    c = colours()
    return {"steel": oc.mat("badge", c["steel"], rough=0.2),
            "field": oc.mat("badge_field", c["field"], rough=0.35),
            "gate": oc.mat("badge_gate", c["gate"], rough=0.6)}


def badge(part, centre, h, m, face=-1, depth=None):
    """Borg's badge, `h` tall, its back at `centre` (x, y, z), facing along y by `face`."""
    x, y, z = centre
    d = depth if depth is not None else max(0.006, h * 0.06)
    # The steel plate, and the field proud of it.
    part.disc((x, y + face * d / 2, z), h * 0.54, d, m["steel"], axis="y", sides=16)
    part.disc((x, y + face * (d + 0.001), z), h * 0.45, 0.002 + d * 0.2, m["field"], axis="y", sides=16)
    f = y + face * (d * 1.3 + 0.002)                                # the gatehouse's back, on the field
    t = d * 0.6                                                     # how far it stands proud

    def blk(u, v, w, hh, mat=None, out=0.0):
        part.box((x + u * h, f + face * (t / 2 + out), z + v * h), (w * h, t, hh * h), mat or m["steel"])

    blk(0.0, -0.10, 0.50, 0.30)                                     # the wall
    for s in (-1, 1):
        blk(s * 0.20, -0.02, 0.16, 0.46)                            # a tower
        for k in (-1, 1):
            blk(s * 0.20 + k * 0.05, 0.25, 0.05, 0.08)              # its two merlons
    for u in (-0.08, 0.0, 0.08):
        blk(u, 0.09, 0.05, 0.08)                                    # the wall's merlons
    blk(0.0, -0.17, 0.12, 0.16, m["gate"], out=0.0005)              # the gate
    part.disc((x, f + face * (t + 0.0006), z - 0.09 * h), 0.06 * h, 0.001 + t * 0.02, m["gate"], axis="y", sides=10)   # its arch


# Glyphs: strokes in a cell 0.6 wide, 1 tall, (u right, v up).
GLYPHS = {
    "2": [((0, 1), (0.6, 1)), ((0.6, 1), (0.6, 0.5)), ((0.6, 0.5), (0, 0.5)), ((0, 0.5), (0, 0)), ((0, 0), (0.6, 0))],
    "0": [((0, 0), (0.6, 0)), ((0.6, 0), (0.6, 1)), ((0.6, 1), (0, 1)), ((0, 1), (0, 0))],
    "4": [((0, 1), (0, 0.45)), ((0, 0.45), (0.6, 0.45)), ((0.48, 1), (0.48, 0))],
    "x": [((0.05, 0.65), (0.55, 0)), ((0.05, 0), (0.55, 0.65))],
    # a fuel pump: its body, a window in it, the hose round to the nozzle on its right
    "fuel": [((0, 0), (0, 1)), ((0, 1), (0.42, 1)), ((0.42, 1), (0.42, 0)), ((0.42, 0), (0, 0)), ((0.08, 0.85), (0.34, 0.85)),
             ((0.08, 0.62), (0.34, 0.62)), ((0.42, 0.75), (0.6, 0.62)), ((0.6, 0.62), (0.6, 0.18)), ((0.6, 0.18), (0.5, 0.12))],
}


def word_width(word):
    return len(word) * 0.6 + (len(word) - 1) * 0.3


def letters(part, word, centre, right, unit, mat, normal, stroke=0.14, depth=0.006):
    """`word` in strokes, `unit` tall, its middle at `centre` on a face whose outward normal is
    `normal` ("x+", "x-", "y+", "y-"); `right` is the reader's right, a unit vector (x, y, 0)."""
    cx, cy, cz = centre
    n = {"x+": (1, 0), "x-": (-1, 0), "y+": (0, 1), "y-": (0, -1)}[normal]
    ox, oy = cx + n[0] * depth / 2, cy + n[1] * depth / 2
    w = word_width(word) * unit
    u0 = -w / 2
    for ch in [word] if word in GLYPHS else word:
        for (a, b) in GLYPHS[ch]:
            pa = (ox + right[0] * (u0 + a[0] * unit), oy + right[1] * (u0 + a[0] * unit), cz - unit / 2 + a[1] * unit)
            pb = (ox + right[0] * (u0 + b[0] * unit), oy + right[1] * (u0 + b[0] * unit), cz - unit / 2 + b[1] * unit)
            vertical = abs(a[0] - b[0]) < 1e-6
            # oc_build's beam takes x as "across" for a vertical beam: on a face looking along y
            # that is in the face, so its width is the stroke and its height the depth there.
            if vertical and normal in ("y+", "y-"):
                part.beam(pa, pb, stroke * unit, depth, mat)
            else:
                part.beam(pa, pb, depth, stroke * unit, mat)
        u0 += 0.9 * unit if ch in GLYPHS else 0
