"""Painted houses you can walk into: what oc_painter.py has not got, and the step that turns a house built of boxes into one.

Two halves:
  1. More paints for oc_painter's Regions: shakes, battens, boards, logs, field stone, blocks, metal roofs, decks, floors,
     papered walls, and pictures for doors, windows, cupboards, beds and shelves. Made from numbers and a seed.
  2. Painting: a house script goes on saying walls, roofs and boxes. When it is done, every face is looked at: one that
     nobody can get to see is dropped, a wide one is cut where its picture repeats, each is given its piece of the image and
     the shade baked at its corners (as Skin.bake does), and what stands indoors goes into a node of its own, "inside".

    from oc_painter_homes import PaintedHome, door, win
    h = PaintedHome("oxgate_river_camp", {"siding": "#7f9384", ...}, {"siding": ("battens", 0.4), "roof": "seams"}, tint="siding")
    h.wall(...); h.roof(...); h.sofa(...); h.done(...)          # as oc_home.Home

The second list says how a role is painted (HOW has what a role gets unasked). `tint` is the role the game may repaint: it
becomes the surface "wall", painted near neutral, its colour the material's own. Outside: "wall" and "painted". Inside: one
surface, "painted". done() also writes <name>_far, the outline alone, its picture taken off the finished house by rays, so the
two always match; its one surface is "wall" too, so the same colour tints it.
"""
import json
import math
import os
import re
import sys
import time

import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
from oc_game import Build, bl, wall_pieces
from oc_home import Home, door, win  # noqa: F401  (a script takes all three from here)
from oc_home_lane import Home as LaneHome, door as lane_door, win as lane_win  # noqa: F401
from oc_painter import NIGHT, SOOT, STAIN, mix, ramp, rgb

sys.dont_write_bytecode = True
GREY = "#77726b"
T, IT = 0.22, 0.12                             # the lane houses' walls: outer, inner


# ================================================================ paints
# what the pieces are called on the guide a person repaints from: pictures by their first word, paints by their role
CALL = {"winin": "window seen from indoors", "runs": "stains under a window", "open": "open door", "shut": "shut door", "cup": "kitchen cupboards", "cup1": "kitchen cupboard", "hob": "cooker top",
        "stores": "shelves of stores", "seat": "sofa seat", "bed": "bed from above", "tub": "bath from above", "worktop": "worktop", "slide": "sliding barn door", "trellis": "climbing roses", "roses": "rose bush", "soldier": "bricks over a window", "win": "window"}
ROLES = {"wall": "house wall", "wall_b": "house wall second colour", "wall_g": "gable wall", "siding": "house wall", "door_f": "front door", "door_b": "back door", "door_in": "indoor door", "floor": "floorboards",
         "lino": "lino", "tile": "bathroom tiles", "trim": "outside trim", "trim_in": "indoor trim", "stone": "stonework", "roof": "roof"}
SIDES = {(0, 1): "front", (0, -1): "back", (-1, 0): "left side", (1, 0): "right side"}


class Patch(op.Region):
    """A piece that also meets itself top to bottom."""

    def noise(self, sx, sy, octaves=3):
        out, amp, total = np.zeros((self.ny, self.nx), np.float32), 1.0, 0.0
        for o in range(octaves):
            gx, gy = max(1, int(round(self.mw / sx * 2 ** o))), max(1, int(round(self.mh / sy * 2 ** o)))
            if gx > self.nx or gy > self.ny:
                break
            g = self.rng.random((gy + 2, gx + 2)).astype(np.float32)
            if self.wrap:
                g[:, gx], g[:, gx + 1] = g[:, 0], g[:, 1]
                g[gy], g[gy + 1] = g[0], g[1]
            u, v = self.X[0] / self.mw * gx, self.Y[:, 0] / self.mh * gy
            iu, iv = np.minimum(u.astype(int), gx), np.minimum(v.astype(int), gy)
            fu, fv = u - iu, v - iv
            fu, fv = fu * fu * (3 - 2 * fu), (fv * fv * (3 - 2 * fv))[:, None]
            a = g[iv][:, iu] * (1 - fu) + g[iv][:, iu + 1] * fu
            b = g[iv + 1][:, iu] * (1 - fu) + g[iv + 1][:, iu + 1] * fu
            out += amp * (a * (1 - fv) + b * fv)
            total += amp
            amp *= 0.5
        return out / max(total, 1e-6)

    def full(self, a):
        return np.broadcast_to(a, (self.ny, self.nx)).astype(np.float32)


def _soot(stray):
    return SOOT if stray == 1 else GREY


def _age(r, stray, stain=0.22, blot=0.07):
    r.mottle(1.5, 0.9, blot, warm=stray == 1)
    r.shade(r.noise(0.8, 2.2, 3) ** 2, STAIN if stray == 1 else "#8c857c", stain)


def battens(r, colour, step=0.4, worn=0.3):
    """Upright boards, a strip over each joint."""
    base, stray = op._wall(colour, "#dfe0d2")
    n = int(round(r.mw / step))
    k = np.floor(r.X / step).astype(int) % n
    tone = 1 + r.rng.normal(0, 0.03, n)
    r.px[:] = np.clip(base[None, None, :] * tone[k][..., None], 0, 1)
    f = (r.X / step) % 1.0 * step
    r.mottle(0.05, 1.6, 0.06)
    r.light(r.full(f < 0.018), "#ffffff", 0.45)
    r.light(r.full((f >= 0.018) & (f < 0.055)), "#ffffff", 0.14)
    r.shade(r.full((f >= 0.055) & (f < 0.085)), _soot(stray), 0.72)
    r.shade(r.full(f > step - 0.012), _soot(stray), 0.35)
    if worn:
        r.fill("#a3937c" if stray == 1 else "#aaa49a", (r.noise(0.05, 0.5, 2) > 0.80 - 0.10 * worn) * 1.0, 0.6)
    _age(r, stray)


def boards(r, colour, step=0.2, worn=0.6, across=False):
    """Barn boards: each its own tone, the dark between them, knots, grain. across: lying level."""
    base, stray = op._wall(colour, "#8d7a62")
    W, H, S, T = (r.mh, r.mw, r.Y, r.X) if across else (r.mw, r.mh, r.X, r.Y)
    n = int(round(W / step))
    k = np.floor(S / step).astype(int) % n
    tone = 1 + r.rng.normal(0, 0.075, n)
    r.px[:] = np.clip(base[None, None, :] * np.broadcast_to(tone[k], (r.ny, r.nx))[..., None], 0, 1)
    r.mottle(*((1.6, 0.03) if across else (0.03, 1.6)), 0.16, warm=stray == 1)
    f = (S / step) % 1.0 * step
    r.light(r.full((f > 0.012) & (f < 0.03)), "#fff0d0", 0.16)
    r.shade(r.full(f < 0.012), "#241a14" if stray == 1 else "#4c4844", 0.85)
    ends = r.rng.uniform(0, H, n)
    r.shade(r.full(np.abs(((T - ends[k] + H / 2) % H) - H / 2) < 0.008), "#241a14", 0.6)
    for _ in range(int(r.mw * r.mh * 1.6)):
        r.shade(r.oval(r.rng.uniform(0.05, r.mw - 0.05), r.rng.uniform(0.05, r.mh - 0.05), 0.022, 0.028, 0.5), "#3a281c", 0.55)
    if worn:
        r.fill("#a89a86" if stray == 1 else "#b4aea4", (r.noise(*((0.7, 0.06) if across else (0.06, 0.7)), 3) > 0.74 - 0.10 * worn) * 1.0, 0.35)
    _age(r, stray, 0.3)


def shakes(r, colour, row=0.17, tab=0.16, cut="flat"):
    """Cedar shingles on a wall, no two as wide; cut="round": fish scale."""
    base, stray = op._wall(colour, "#9b8a6f")
    n, rows = int(round(r.mw / tab)), int(round(r.mh / row))
    j = np.floor(r.Y / row).astype(int) % rows
    f = (r.Y / row) % 1.0
    wob = r.rng.uniform(-0.22, 0.22, (rows, n + 1)) if cut == "flat" else np.zeros((rows, n + 1))
    wob[:, n] = wob[:, 0]
    x = r.X / tab + (0.5 * (j % 2))
    i = np.floor(x).astype(int) % n
    j2, i2 = np.broadcast_arrays(j, i)
    u = np.broadcast_to(x % 1.0, i2.shape)
    left, right = wob[j2, i2], 1 + wob[j2, i2 + 1]
    i3 = np.where(u < left, (i2 - 1) % n, np.where(u > right, (i2 + 1) % n, i2))
    tone = 1 + r.rng.normal(0, 0.075, (rows, n))
    r.px[:] = np.clip(base[None, None, :] * tone[j2, i3][..., None], 0, 1)
    r.mottle(0.03, 0.4, 0.09, warm=stray == 1)
    gap = np.minimum(np.abs(u - left), np.abs(u - right)) * tab
    r.shade((gap < 0.009) * 1.0, _soot(stray), 0.7)
    if cut == "round":
        v = (0.62 - f) / 0.62
        edge = np.clip(np.abs(u - 0.5) * 2, 0, 1) ** 2.4
        r.shade(((v > 1 - edge) & (f < 0.62)) * 1.0, _soot(stray), 0.75)
    r.shade(r.full(f > 0.86), _soot(stray), 0.62)
    r.light(r.full(f < 0.10), "#ffffff", 0.18)
    _age(r, stray, 0.3)


def logs(r, colour, d=0.24):
    """Round logs and the pale chinking between them."""
    base, _ = op._wall(colour, "#8a6440")
    n = int(round(r.mh / d))
    j = np.floor(r.Y / d).astype(int) % n
    f = (r.Y / d) % 1.0
    tone = 1 + r.rng.normal(0, 0.06, n)
    r.px[:] = np.clip(base[None, None, :] * np.broadcast_to(tone[j] * (0.62 + 0.5 * np.sin(np.pi * np.clip(f * 0.9 + 0.12, 0, 1))), (r.ny, r.nx))[..., None], 0, 1)
    r.mottle(1.3, 0.03, 0.20)
    for _ in range(int(r.mw * r.mh * 1.3)):
        a, y = r.rng.uniform(0, r.mw - 0.6), (r.rng.integers(n) + r.rng.uniform(0.35, 0.7)) * d
        r.shade(r.line(a, y, a + r.rng.uniform(0.2, 0.6), y + r.rng.uniform(-0.02, 0.02), 0.012), "#24160e", 0.65)
        r.shade(r.oval(r.rng.uniform(0.05, r.mw - 0.05), y, 0.025, 0.02, 0.5), "#2c1a10", 0.6)
    r.fill("#cfc3a6", r.full(f < 0.13) * (0.8 + 0.4 * r.noise(0.3, 0.1)), 0.9)
    r.shade(r.full(f > 0.93), "#1c120c", 0.75)
    r.shade(r.full((f >= 0.13) & (f < 0.24)), "#1c120c", 0.35)
    _age(r, 1, 0.3)


def rubble(r, colour, size=0.34, mortar=None, squash=0.62):
    """Field or river stone: every stone its own size and tone, lit from above, bedded in mortar. Meets itself all round."""
    base, stray = op._wall(colour, "#9b9484")
    nx, ny = max(3, int(round(r.mw / size))), 2 * max(1, int(round(r.mh / (size * squash) / 2)))
    cx, cy = r.mw / nx, r.mh / ny
    jx, jy = r.rng.uniform(0.14, 0.86, (ny, nx)), r.rng.uniform(0.18, 0.82, (ny, nx))
    X, Y = np.broadcast_arrays(r.X, r.Y)
    gx, gy = np.floor(X / cx).astype(int), np.floor(Y / cy).astype(int)
    d1, d2 = np.full(X.shape, 9.0, np.float32), np.full(X.shape, 9.0, np.float32)
    who, ox, oy = np.zeros(X.shape, int), np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32)
    for a in (-2, -1, 0, 1, 2):
        for b in (-1, 0, 1):
            i, j = gx + a, gy + b
            sx, sy = (i + jx[j % ny, i % nx] + 0.5 * (j % 2)) * cx, (j + jy[j % ny, i % nx]) * cy
            dx, dy = (X - sx) / cx, (Y - sy) / cy
            d = (np.abs(dx) ** 2.6 + np.abs(dy) ** 2.6) ** (1 / 2.6)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            who, ox, oy = np.where(near, (j % ny) * nx + i % nx, who), np.where(near, dx, ox), np.where(near, dy, oy)
            d1 = np.where(near, d, d1)
    tone = 1 + r.rng.normal(0, 0.10, ny * nx)
    hue = r.rng.normal(0, 0.035 * (1 if stray == 1 else 0.3), (ny * nx, 3))
    r.px[:] = np.clip(base[None, None, :] * (tone[:, None] + hue)[who], 0, 1)
    r.mottle(0.10, 0.08, 0.12)
    gap = d2 - d1
    slope = np.clip((oy * 0.9 - ox * 0.5) * 1.3, -1, 1)
    rim = 1 - ramp(gap, 0.06, 0.42)
    r.light(rim * np.clip(slope, 0, 1), "#fff4dc", 0.42)
    r.shade(rim * np.clip(-slope, 0, 1), "#3c342c", 0.62)
    r.fill(mortar if mortar is not None else mix(base, "#cfc6b2", 0.45), (gap < 0.085) * 1.0, 0.85)
    r.shade((gap < 0.085) * np.clip(oy + 0.3, 0, 1), "#3c342c", 0.4)
    _age(r, stray, 0.28)


def block(r, colour):
    op.stone(r, colour, h=0.2, w=0.4, vary=0.03, chance=0.5)
    r.mottle(0.05, 0.05, 0.07)
    r.shade(r.noise(0.5, 1.8, 3) ** 2, STAIN, 0.3)


def stucco(r, colour):
    base, stray = op._wall(colour, "#d8cdb4")
    r.fill(base)
    r.mottle(0.05, 0.05, 0.08, warm=False)
    r.mottle(0.9, 0.9, 0.08)
    for _ in range(3 if r.mh > 1 else 0):
        x, y = r.rng.uniform(0.3, r.mw - 0.6), r.rng.uniform(0.5, r.mh - 0.2)
        for _ in range(5):
            a, b = x + r.rng.uniform(-0.14, 0.16), y - r.rng.uniform(0.05, 0.2)
            r.shade(r.line(x, y, a, b, 0.012), "#3c342c", 0.35)
            x, y = a, b
    _age(r, stray, 0.25)


def shingles(r, colour, row=0.20, tab=0.30):
    """oc_painter's, and the runs and one mended square a roof collects."""
    op.shingles(r, colour, row, tab)
    x = round(r.rng.uniform(0.2, r.mw - 1.0) / tab) * tab
    y = round(r.rng.uniform(0.3, r.mh - 0.9) / row) * row
    r.light(r.box(x, y, x + tab * 2, y + row * 2), "#e8d8b8", 0.13)
    r.shade(r.noise(0.25, 2.4, 2) ** 3, "#2c2824", 0.4)


def seams(r, colour, step=0.5, rust=0.35):
    """A standing-seam metal roof: broad pans, a lit rib, its shadow, and rust where the paint has gone."""
    base, stray = op._wall(colour, "#5d6362")
    n = int(round(r.mw / step))
    k = np.floor(r.X / step).astype(int) % n
    f = (r.X / step) % 1.0 * step
    tone = 1 + r.rng.normal(0, 0.035, n)
    r.px[:] = np.clip(base[None, None, :] * np.broadcast_to(tone[k], (r.ny, r.nx))[..., None], 0, 1)
    r.mottle(0.6, 1.8, 0.12)
    r.light(r.full((f > 0.16) & (f < step - 0.1)) * r.noise(0.3, 2.0, 2), "#e8f0f0", 0.12)
    if rust:
        m = r.noise(0.35, 0.7, 4)
        r.fill("#8a5638", ramp(m, 0.72 - 0.22 * rust, 0.86 - 0.2 * rust) * 1.0, 0.65)
        r.fill("#5c3626", ramp(m, 0.80 - 0.2 * rust, 0.92 - 0.2 * rust) * 1.0, 0.6)
    r.light(r.full(f < 0.03), "#ffffff", 0.42)
    r.shade(r.full((f >= 0.03) & (f < 0.085)), "#1c1e20", 0.62)
    r.shade(r.full(np.abs(r.Y - r.mh * 0.5) < 0.012), "#1c1e20", 0.4)
    r.shade(r.noise(0.15, 2.4, 2) ** 3, "#3a2e26", 0.4)


def tin(r, colour, step=0.15, rust=0.5):
    """Corrugated sheets, lapped, their nails weeping."""
    base, _ = op._wall(colour, "#8f9290")
    s = np.sin(r.X / step * 2 * np.pi)
    k = np.floor(r.X / (r.mw / 4)).astype(int)
    tone = 1 + r.rng.normal(0, 0.05, 5)
    r.px[:] = np.clip(base[None, None, :] * np.broadcast_to(tone[k], (r.ny, r.nx))[..., None], 0, 1)
    r.mottle(0.6, 1.6, 0.12)
    if rust:
        m = r.noise(0.5, 0.9, 4)
        r.fill("#8a5638", ramp(m, 0.70 - 0.25 * rust, 0.84 - 0.2 * rust), 0.7)
        r.fill("#5c3626", ramp(m, 0.80 - 0.25 * rust, 0.92 - 0.2 * rust), 0.6)
    r.light(r.full(np.clip(s, 0, 1) ** 2), "#ffffff", 0.22)
    r.shade(r.full(np.clip(-s, 0, 1)), "#26282a", 0.42)
    for y in (0.0, r.mh / 2):
        r.shade(r.box(0, y, r.mw, y + 0.03), "#1c1e20", 0.55)
        for x in np.arange(step * 0.25, r.mw, step * 4):
            r.drip(x, y + 0.1, 0.35, 0.03, "#6e3c22", 0.5)


def deck(r, colour, step=0.14):
    """Boards underfoot, out of doors: gaps, nails, grey where the rain sits."""
    base, _ = op._wall(colour, "#85796a")
    n = int(round(r.mh / step))
    j = np.floor(r.Y / step).astype(int) % n
    f = (r.Y / step) % 1.0 * step
    tone = 1 + r.rng.normal(0, 0.07, n)
    r.px[:] = np.clip(base[None, None, :] * np.broadcast_to(tone[j], (r.ny, r.nx))[..., None], 0, 1)
    r.mottle(1.2, 0.025, 0.18)
    r.mottle(1.1, 0.8, 0.10)
    r.light(r.full(f > step - 0.02), "#fff4e0", 0.18)
    r.shade(r.full(f < 0.018), "#181210", 0.85)
    for x in np.arange(r.mw / 6, r.mw, r.mw / 3):
        r.shade(r.full((np.abs(r.X - x) < 0.02) & (np.abs(f - step * 0.5) < 0.012)), "#2a2220", 0.6)
        r.shade(r.full(np.abs(r.X - x) < 0.05), "#3a3028", 0.12)


def floor(r, colour, step=0.12):
    """A boarded room: narrow planks, worn pale where people walk."""
    base, _ = op._wall(colour, "#8d6a45")
    n = int(round(r.mh / step))
    j = np.floor(r.Y / step).astype(int) % n
    at = r.rng.uniform(0, r.mw / 2, n)
    k = np.floor(((r.X - at[j]) % r.mw) / (r.mw / 2)).astype(int) % 2
    tone = 1 + r.rng.normal(0, 0.085, (n, 2))
    r.px[:] = np.clip(base[None, None, :] * tone[np.broadcast_to(j, k.shape), k][..., None], 0, 1)
    r.mottle(0.9, 0.02, 0.14)
    r.shade((((r.X - at[j]) % (r.mw / 2)) < 0.012) * 1.0, "#24160c", 0.7)
    f = (r.Y / step) % 1.0 * step
    r.shade(r.full(f < 0.015), "#24160c", 0.7)
    r.light(r.noise(1.4, 1.0, 2) ** 2, "#e8c890", 0.16)


def lino(r, colour, step=0.4):
    base, _ = op._wall(colour, "#b5b09a")
    odd = (np.floor(r.X / step) + np.floor(r.Y / step)) % 2
    r.px[:] = base[None, None, :]
    r.fill(mix(base, "#5c5446", 0.42), odd.astype(np.float32), 1.0)
    fx, fy = (r.X / step) % 1.0, (r.Y / step) % 1.0
    r.shade(r.full((fx < 0.04) | (fy < 0.04)), "#3a332a", 0.4)
    r.mottle(0.08, 0.08, 0.08)
    r.shade(r.noise(0.9, 0.9, 3) ** 2, STAIN, 0.35)


def carpet(r, colour):
    r.fill(rgb(colour))
    r.mottle(0.03, 0.03, 0.16, warm=False)
    r.mottle(0.8, 0.8, 0.12)


def concrete(r, colour):
    base, stray = op._wall(colour, "#a19d94")
    r.fill(base)
    r.mottle(0.05, 0.05, 0.09)
    r.mottle(1.2, 0.8, 0.13)
    x, y = r.rng.uniform(0.2, r.mw / 2), r.rng.uniform(0.3, r.mh * 0.8)
    for _ in range(8):
        a, b = x + r.rng.uniform(0.03, 0.22), y + r.rng.uniform(-0.12, 0.12)
        r.shade(r.line(x, y, a, b, 0.012), "#2e2a26", 0.5)
        x, y = a, b
    r.shade(r.noise(0.6, 0.6, 3) ** 2, STAIN if stray == 1 else GREY, 0.35)


def ceiling(r, colour):
    r.fill(mix(colour, "#f4efe2", 0.55))
    r.mottle(0.8, 0.8, 0.05)
    for y in np.arange(0, r.mh, r.mh / 4):
        r.shade(r.box(0, y, r.mw, y + 0.03), STAIN, 0.35)
    r.shade(r.noise(1.2, 1.2, 3) ** 3, "#a8763c", 0.4)


def room(r, colour, kind="paint", trim="#ece7da"):
    """An indoor wall from the floor up: 3.2 m along, 2.6 high, with its skirting. kind: paint, paper, stripe, wainscot,
    panel (boards, as in a den), tile (a bathroom), block, board (a camp's bare planks)."""
    c = rgb(colour)
    r.fill(c)
    if kind == "stripe":
        r.fill(mix(c, "#ffffff", 0.28), r.full((r.X / 0.2) % 1 < 0.42), 0.8)
        r.fill(mix(c, "#5a3a2a", 0.35), r.full(np.abs((r.X / 0.2) % 1 - 0.7) < 0.06), 0.7)
    elif kind == "paper":
        dark, pale, stem = mix(c, "#6a3a30", 0.42), mix(c, "#ffffff", 0.4), mix(c, "#4a5a38", 0.45)
        for i in range(8):
            for j in range(7):
                x, y = (i + 0.5 * (j % 2) + 0.25) * 0.4, 0.2 + j * 0.38
                r.fill(stem, r.line(x, y - 0.12, x + 0.03, y + 0.02, 0.022))
                r.fill(stem, r.oval(x - 0.045, y - 0.05, 0.04, 0.025))
                r.fill(dark, r.oval(x + 0.03, y + 0.05, 0.055, 0.055))
                r.fill(pale, r.oval(x + 0.02, y + 0.065, 0.026, 0.026))
    elif kind == "panel":
        for i in range(16):
            x = i * 0.2
            r.fill(mix(c, ("#3a2416", "#a07444")[i % 2], 0.16 * r.rng.random()), r.box(x, 0, x + 0.2, r.mh))
            r.shade(r.box(x, 0, x + 0.018, r.mh), "#1c100a", 0.75)
        r.mottle(0.03, 0.9, 0.16)
    elif kind == "board":
        for j in range(13):
            r.fill(mix(c, ("#6a4a2c", "#d8b888")[j % 2], 0.25 * r.rng.random()), r.box(0, j * 0.2, r.mw, j * 0.2 + 0.2))
            r.shade(r.box(0, j * 0.2, r.mw, j * 0.2 + 0.018), "#241610", 0.7)
        r.mottle(1.0, 0.03, 0.14)
    elif kind == "tile":
        op.stone(r, colour, h=0.15, w=0.15, vary=0.02, chance=0.2)
        r.fill(mix(c, "#f4f0e4", 0.6), r.box(0, 1.35, r.mw, r.mh))
        r.fill(mix(c, "#24343a", 0.45), r.box(0, 1.30, r.mw, 1.36))
    elif kind == "block":
        op.stone(r, colour, h=0.2, w=0.4, vary=0.03, chance=0.4)
    r.mottle(1.3, 1.0, 0.055)
    if kind == "wainscot":
        r.fill(mix(trim, "#d8cdb0", 0.3), r.box(0, 0, r.mw, 0.92))
        r.shade(r.full((r.X / 0.1) % 1 < 0.2) * r.box(0, 0.14, r.mw, 0.85), STAIN, 0.55)
        r.fill(mix(trim, "#ffffff", 0.3), r.box(0, 0.85, r.mw, 0.92))
        r.shade(r.box(0, 0.81, r.mw, 0.85), SOOT, 0.55)
    if kind != "block":
        r.fill(trim, r.box(0, 0, r.mw, 0.13))
        r.light(r.box(0, 0.11, r.mw, 0.13), "#ffffff", 0.5)
        r.shade(r.box(0, 0.13, r.mw, 0.16), SOOT, 0.4)
        r.shade(r.box(0, 0, r.mw, 0.03), SOOT, 0.6)
    r.shade(1 - ramp(r.Y, 0.0, 0.7), STAIN, 0.22)
    r.shade(ramp(r.Y, r.mh - 0.5, r.mh), STAIN, 0.20)
    r.shade(r.noise(0.7, 1.4, 3) ** 2, STAIN, 0.14)


# ---------------------------------------------------------------- strips and plain things
def strip(r, colour, wood=False):
    """A long narrow piece: a post, a rail, a corner board. Its length runs across."""
    r.fill(rgb(colour))
    if wood:
        r.mottle(0.9, 0.03, 0.22)
        for _ in range(4):
            x = r.rng.uniform(0.1, r.mw - 0.5)
            r.shade(r.line(x, r.mh * r.rng.uniform(0.3, 0.7), x + 0.4, r.mh * r.rng.uniform(0.3, 0.7), 0.012), "#241610", 0.5)
    else:
        r.mottle(0.5, 0.05, 0.06)
        r.fill("#a3937c", (r.noise(0.12, 0.03, 2) > 0.80) * 1.0, 0.55)
    e = r.mh
    r.light(r.box(0, e * 0.82, r.mw, e), "#ffffff", 0.30)
    r.shade(r.box(0, 0, r.mw, e * 0.2), SOOT, 0.42)
    r.shade(r.noise(0.5, 0.3, 3) ** 2, STAIN, 0.3)


def plain(r, colour, kind=""):
    """A small flat thing: soft edges, a little age. It stands for whatever size it is stretched to."""
    r.fill(rgb(colour))
    if kind == "plant":
        for _ in range(60):
            x, y, s = r.rng.uniform(0, 1), r.rng.uniform(0, 1), r.rng.uniform(0.05, 0.12)
            r.fill(mix(colour, ("#1e2a18", "#a8b868", "#5c7a3c")[r.rng.integers(3)], 0.45), r.oval(x, y, s, s * 0.6), 0.8)
        r.shade(1 - ramp(r.Y, 0, 0.6), "#1c2414", 0.5)
        return
    if kind == "wood":
        r.mottle(0.9, 0.05, 0.20)
    if kind == "cloth":
        r.mottle(0.04, 0.04, 0.12, warm=False)
        r.shade(r.noise(0.4, 0.25, 2) ** 2, "#3a2a24", 0.4)
    r.mottle(0.6, 0.6, 0.10)
    edge = np.minimum(np.minimum(r.X, r.mw - r.X) / r.mw, np.minimum(r.Y, r.mh - r.Y) / r.mh)
    r.shade(1 - ramp(edge, 0.0, 0.10), "#4a3a2e", 0.38)
    r.light(r.box(0, r.mh * 0.93, r.mw, r.mh), "#ffffff", 0.18)
    r.shade(1 - ramp(r.Y, 0, r.mh * 0.4), SOOT, 0.25)


# ---------------------------------------------------------------- pictures
def window(r, o, frame, trim):
    """What oc_painter.window paints, the size of the piece: trim, sash, curtains, a sill. o: win()'s own words."""
    w, h = o["width"], o["head"] - o["sill"]
    x0, y0 = (r.mw - w) / 2, 0.15
    n = o.get("lights", 1)
    look = o["look"]
    r.fill(trim)
    blinds = {0: (0.3,), 1: (0.0,), 2: (0.55,), 3: (0.0,), 4: (0.18,)}[look % 5] * n
    op.window(r, x0, y0, x0 + w, y0 + h, blinds=blinds, frame=frame, trim=trim, sash=o.get("hung", True), glow=0.4 if look % 3 == 1 else 0.0,
              sill=False, runs=False, seed_x=look * 1.3)
    pw = (w - 0.07 * (n + 1)) / n
    for i in range(n):
        a = x0 + 0.07 + i * (pw + 0.07)
        b = a + pw
        m = r.box(a, y0 + 0.08, b, y0 + h - 0.07)
        if look % 5 in (1, 3) and h > 0.8:                      # curtains, drawn back
            c = ("#d9c7a0", "#b8685a", "#8fa3a0", "#c9a45a", "#e4dcc8")[(look * 3 + 1) % 5]
            t = np.clip((r.Y - y0) / h, 0, 1)
            wide = pw * (0.20 + 0.16 * t ** 2)
            for q in ((r.X - a) < wide, (b - r.X) < wide):
                r.fill(c, m * q, 0.92)
                r.shade(m * q * (0.5 + 0.5 * np.sin(r.X * 95)), "#4a342a", 0.45)
            r.fill(mix(c, "#ffffff", 0.2), m * r.box(a, y0 + h - 0.24, b, y0 + h), 0.9)
            r.shade(m * r.box(a, y0 + h - 0.28, b, y0 + h - 0.24), "#241a16", 0.6)
        elif look % 5 == 4 and h > 0.8:                         # lace over the lower half
            r.fill("#e8e2d0", m * (r.Y < y0 + h * 0.52), 0.55)
            r.shade(m * (r.Y < y0 + h * 0.52) * (0.5 + 0.5 * np.sin(r.X * 70)), "#5a4c40", 0.35)
        for k in range(1, o.get("bars", 0) + 1):
            x = a + k * pw / (o["bars"] + 1)
            r.fill(frame, r.box(x - 0.014, y0 + 0.08, x + 0.014, y0 + h - 0.07), 0.95)
    if look % 7 == 2 and h > 1.0:                               # something on the ledge
        c = x0 + w * 0.3
        r.fill("#a9552f", r.box(c - 0.07, y0 + 0.08, c + 0.07, y0 + 0.22))
        for k in range(6):
            r.fill(("#5b7a3c", "#3f5f31", "#7a9448")[k % 3], r.line(c, y0 + 0.2, c - 0.15 + 0.06 * k, y0 + 0.36 + 0.05 * (k % 3), 0.04))
    r.fill(mix(trim, "#ffffff", 0.15), r.box(0, 0, r.mw, y0))
    r.shade(r.box(0, 0, r.mw, 0.045), STAIN, 0.6)
    r.shade(r.noise(0.2, 0.3) ** 2, STAIN, 0.25)


def window_in(r, trim, sky="#bcd0d2"):
    """The same window from indoors: daylight, the lane outside gone soft, curtains."""
    r.fill(trim)
    x0, x1, y0, y1 = 0.09, r.mw - 0.09, 0.09, r.mh - 0.09
    m = r.box(x0, y0, x1, y1)
    t = np.clip((r.Y - y0) / (y1 - y0), 0, 1)
    r.fill(sky, m)
    r.light(m * ramp(t, 0.4, 1.0), "#fff6e0", 0.6)
    r.fill("#8fa07a", m * (t < 0.34 + 0.08 * np.sin(r.X * 5) + 0.05 * np.sin(r.X * 13)), 0.85)
    r.fill("#6d8258", m * (t < 0.16), 0.7)
    r.fill(trim, r.box(x0, (y0 + y1) / 2 - 0.03, x1, (y0 + y1) / 2 + 0.03))
    r.fill(trim, r.box(r.mw / 2 - 0.02, y0, r.mw / 2 + 0.02, y1), 0.9)
    for q in ((r.X - x0) < 0.18 * r.mw, (x1 - r.X) < 0.18 * r.mw):
        r.fill("#cdb58c", q * (r.Y > 0.05), 0.95)
        r.shade(q * (0.5 + 0.5 * np.sin(r.X * 80)) * (r.Y > 0.05), "#5a4030", 0.5)
    r.raised(0, 0, r.mw, r.mh, 0.03)


def shutter(r, colour):
    r.fill(rgb(colour))
    r.mottle(0.2, 0.6, 0.08)
    lit, dark = mix(colour, "#ffffff", 0.4), mix(colour, "#000000", 0.6)
    for y0, y1 in ((0.06, r.mh * 0.48), (r.mh * 0.52, r.mh - 0.06)):
        r.fill(dark, r.box(0.05, y0, r.mw - 0.05, y1), 0.7)
        f = ((r.Y - y0) / 0.09) % 1.0
        r.fill(lit, r.box(0.055, y0, r.mw - 0.055, y1) * (f > 0.6), 0.55)
        r.fill(colour, r.box(0.055, y0, r.mw - 0.055, y1) * ((f > 0.25) & (f <= 0.6)), 0.9)
    r.raised(0, 0, r.mw, r.mh, 0.03, lit=lit, dark=dark)
    r.shade(r.noise(0.2, 0.5) ** 2, STAIN, 0.3)


def leaf(r, colour, kind="panel"):
    """A door's own face. kind: panel, glass, plank, garage, screen, barn."""
    w, h = r.mw, r.mh
    lit, dark = mix(colour, "#ffd9a8", 0.45), mix(colour, "#000000", 0.65)
    r.fill(rgb(colour))
    r.mottle(0.1, 1.0, 0.09)
    if kind in ("panel", "glass"):
        op.door(r, 0.03, 0.0, w - 0.03, h - 0.03, colour, glass=kind == "glass")
        r.fill(mix(colour, "#000000", 0.25), r.box(0.03, 0, w - 0.03, 0.13), 0.75)
    elif kind in ("plank", "barn"):
        n = max(5, int(round(w / 0.17)))
        for k in range(1, n):
            r.shade(r.box(k * w / n, 0, k * w / n + 0.02, h), "#1c120c", 0.7)
        edge = mix(colour, "#f0e6d0", 0.8) if kind == "barn" else dark
        for y in (0.06, h * 0.5, h - 0.2) if kind == "barn" else (h * 0.2, h * 0.75):
            r.fill(edge, r.box(0.02, y, w - 0.02 if kind == "barn" else w * 0.8, y + (0.14 if kind == "barn" else 0.06)), 0.9)
        if kind == "barn":
            for a, b in ((0.02, 0.16), (w - 0.16, w - 0.02)):
                r.fill(edge, r.box(a, 0.06, b, h - 0.06), 0.9)
            r.fill(edge, r.line(0.1, 0.12, w - 0.1, h * 0.5, 0.13), 0.9)
            r.fill(edge, r.line(w - 0.1, h * 0.52, 0.1, h - 0.12, 0.13), 0.9)
        r.fill("#b9b2a2", r.box(w * 0.84, h * 0.47, w * 0.9, h * 0.52))
    elif kind == "garage":
        rows, cols = max(3, int(round(h / 0.55))), max(2, int(round(w / 0.8)))
        for j in range(rows):
            y = j * h / rows
            r.shade(r.box(0, y, w, y + 0.03), "#1c1614", 0.8)
            for i in range(cols):
                x = i * w / cols
                r.raised(x + 0.07, y + 0.09, x + w / cols - 0.07, y + h / rows - 0.07, 0.035, sunk=True, lit=lit, dark=dark)
                if j == rows - 2:
                    op.pane(r, x + 0.09, y + 0.11, x + w / cols - 0.09, y + h / rows - 0.09, seed_x=i)
        r.shade(1 - ramp(r.Y, 0, 0.6), SOOT, 0.55)
    elif kind == "screen":
        m = r.box(0.1, h * 0.38, w - 0.1, h - 0.1)
        r.fill("#3a3f3c", m, 0.92)
        r.light(m * ((r.X * 16 % 1 < 0.25) | (r.Y * 16 % 1 < 0.25)), "#c8d0c8", 0.18)
        r.raised(0.1, 0.12, w - 0.1, h * 0.33, 0.03, sunk=True, lit=lit, dark=dark)
    r.shade(1 - ramp(r.Y, 0, 0.35), SOOT, 0.4)
    r.shade(r.noise(0.2, 0.7) ** 2, STAIN, 0.25)


def cupboards(r, colour, drawers=False, pull="#c9b98a"):
    """Kitchen cupboards or a chest: doors in a row, a drawer over each."""
    w, h = r.mw, r.mh
    lit, dark = mix(colour, "#ffffff", 0.4), mix(colour, "#000000", 0.62)
    r.fill(rgb(colour))
    r.mottle(0.6, 0.1, 0.08)
    if drawers:
        n = 3 if h > 0.5 else 2
        for j in range(n):
            y0, y1 = 0.08 + j * (h - 0.14) / n, 0.08 + (j + 1) * (h - 0.14) / n - 0.03
            r.raised(0.05, y0, w - 0.05, y1, 0.03, lit=lit, dark=dark)
            for x in (w * 0.25, w * 0.75):
                r.fill(pull, r.oval(x, (y0 + y1) / 2, 0.032, 0.026))
    else:
        n = max(1, int(round(w / 0.5)))
        for i in range(n):
            a, b = 0.03 + i * (w - 0.06) / n, 0.03 + (i + 1) * (w - 0.06) / n - 0.025
            top = h - 0.06
            if h > 0.75:
                r.raised(a, h - 0.24, b, top, 0.025, lit=lit, dark=dark)
                r.fill(pull, r.box((a + b) / 2 - 0.06, h - 0.17, (a + b) / 2 + 0.06, h - 0.14))
                top = h - 0.27
            r.raised(a, 0.10, b, top, 0.025, lit=lit, dark=dark)
            r.raised(a + 0.07, 0.17, b - 0.07, top - 0.07, 0.025, sunk=True, lit=lit, dark=dark)
            x = b - 0.045 if i % 2 == 0 else a + 0.045
            r.fill(pull, r.box(x - 0.014, top - 0.2, x + 0.014, top - 0.1))
    r.fill("#1e1814", r.box(0, 0, w, 0.06), 0.85)
    r.shade(ramp(r.Y, h - 0.06, h), "#1e1814", 0.55)
    r.shade(r.noise(0.3, 0.5) ** 2, STAIN, 0.2)


def wardrobe(r, colour):
    w, h = r.mw, r.mh
    lit, dark = mix(colour, "#ffd9a8", 0.4), mix(colour, "#000000", 0.65)
    r.fill(rgb(colour))
    r.mottle(0.05, 0.9, 0.18)
    for a, b in ((0.04, w / 2 - 0.01), (w / 2 + 0.01, w - 0.04)):
        r.raised(a, 0.32, b, h - 0.1, 0.03, lit=lit, dark=dark)
        for y0, y1 in ((0.42, h * 0.52), (h * 0.55, h - 0.2)):
            r.raised(a + 0.07, y0, b - 0.07, y1, 0.03, sunk=True, lit=lit, dark=dark)
    r.raised(0.04, 0.08, w - 0.04, 0.29, 0.03, lit=lit, dark=dark)
    for x in (w / 2 - 0.05, w / 2 + 0.05):
        r.fill("#d8b86a", r.oval(x, h * 0.5, 0.022, 0.034))
    r.shade(1 - ramp(r.Y, 0, 0.3), NIGHT, 0.5)


def books(r, colour):
    """A bookcase, full."""
    w, h = r.mw, r.mh
    r.fill(mix(colour, "#000000", 0.55))
    n = max(2, int(round(h / 0.38)))
    s = (h - 0.07) / n
    cols = ("#8c3524", "#c9973f", "#4d6f6b", "#d8c79c", "#5b4a6a", "#5c6a3a", "#a4632f", "#8fa3a0", "#2f4a5c")
    for j in range(n):
        y, x = 0.05 + j * s, 0.05
        while x < w - 0.08:
            bw, bh = r.rng.uniform(0.035, 0.075), s * r.rng.uniform(0.55, 0.85)
            if r.rng.random() < 0.08:
                x += 0.09
                continue
            r.fill(cols[r.rng.integers(len(cols))], r.box(x, y, x + bw - 0.008, y + bh))
            r.light(r.box(x, y, x + bw * 0.3, y + bh), "#ffffff", 0.2)
            r.fill("#e8d8a8", r.box(x + 0.006, y + bh * 0.7, x + bw - 0.014, y + bh * 0.78), 0.7)
            x += bw
        r.shade(r.box(0, y + s * 0.7, w, y + s), "#120c08", 0.55)
        r.fill(colour, r.box(0, y - 0.03, w, y))
        r.light(r.box(0, y - 0.01, w, y), "#ffe8c0", 0.4)
    for a, b in ((0, 0.04), (w - 0.04, w)):
        r.fill(colour, r.box(a, 0, b, h))
    r.fill(colour, r.box(0, h - 0.04, w, h))


def bed_top(r, quilt, sheet="#e8e2d2"):
    """From above, the foot at the bottom: pillows, the sheet turned down, a patched quilt."""
    w, h = r.mw, r.mh
    r.fill(rgb(sheet))
    line = h * 0.68
    cols = [mix(quilt, c, 0.35) for c in ("#f0e0b8", "#38281e", "#c87848", "#6a8a94")] + [rgb(quilt)] * 3
    n = max(3, int(round(w / 0.24)))
    s = w / n
    for i in range(n):
        for j in range(int(line / s) + 1):
            r.fill(cols[(i * 5 + j * 3 + (i * j) % 4) % len(cols)], r.box(i * s, j * s, i * s + s, min(j * s + s, line)))
    r.shade(r.box(0, 0, w, line) * (((r.X / s) % 1 < 0.08) | ((r.Y / s) % 1 < 0.08)), "#2c1e18", 0.4)
    r.fill(mix(sheet, "#ffffff", 0.3), r.box(0, line, w, line + 0.14))
    r.shade(r.box(0, line - 0.05, w, line), "#2c1e18", 0.45)
    k = 2 if w > 1.2 else 1
    for i in range(k):
        cx = (i + 0.5) * w / k
        r.shade(r.oval(cx + 0.02, h * 0.875, w / k * 0.43, h * 0.095, 0.25), "#6a5a4c", 0.55)
        r.fill("#f6f2e6", r.oval(cx, h * 0.89, w / k * 0.40, h * 0.082, 0.12))
        r.shade(r.line(cx - 0.12, h * 0.875, cx + 0.1, h * 0.885, 0.02, 0.02), "#8a7a6a", 0.4)
    r.mottle(0.25, 0.25, 0.09)
    r.shade(1 - ramp(np.minimum(r.X, w - r.X), 0, 0.09), "#3a2a24", 0.4)


def cushions(r, colour, n=2):
    """A sofa's back or seat seen square on."""
    w, h = r.mw, r.mh
    r.fill(rgb(colour))
    r.mottle(0.04, 0.04, 0.12, warm=False)
    for i in range(n):
        a, b = 0.02 + i * (w - 0.04) / n, 0.02 + (i + 1) * (w - 0.04) / n
        e = np.minimum(np.minimum(r.X - a, b - r.X), np.minimum(r.Y - 0.02, h - 0.02 - r.Y))
        r.light(r.box(a, 0, b, h) * ramp(e, 0.0, 0.14), "#fff0d8", 0.16)
        r.shade(r.box(a, 0, b, h) * (1 - ramp(e, 0.0, 0.05)), "#1e1410", 0.6)
    r.shade(r.noise(0.3, 0.2) ** 2, "#3a2a24", 0.35)


def sofa_front(r, colour):
    w, h = r.mw, r.mh
    cushions(r, colour, 2 if w > 1.3 else 1)
    r.shade(r.box(0, 0, w, h * 0.42), "#2c1e18", 0.35)
    r.shade(r.box(0, h * 0.42, w, h * 0.5), "#1e1410", 0.6)
    r.shade(1 - ramp(r.Y, 0, 0.12), NIGHT, 0.7)


def cooker(r, colour="#e6e2d6"):
    w, h = r.mw, r.mh
    r.fill(rgb(colour))
    r.mottle(0.4, 0.4, 0.05)
    r.raised(0.02, 0.05, w - 0.02, h - 0.17, 0.025)
    r.fill("#241f1e", r.box(w * 0.18, h * 0.32, w * 0.82, h * 0.62))
    r.light(r.line(w * 0.25, h * 0.36, w * 0.5, h * 0.6, 0.04), "#ffffff", 0.25)
    r.fill("#a8a8a2", r.box(w * 0.14, h * 0.68, w * 0.86, h * 0.72))
    r.shade(r.box(w * 0.14, h * 0.65, w * 0.86, h * 0.68), NIGHT, 0.5)
    for i in range(5):
        r.fill("#2c2a28", r.oval(w * (0.14 + 0.18 * i), h - 0.08, 0.03, 0.03))
    r.shade(1 - ramp(r.Y, 0, 0.2), SOOT, 0.6)
    r.shade(r.noise(0.2, 0.4) ** 2, STAIN, 0.25)


def hob(r, colour="#e6e2d6"):
    r.fill(rgb(colour))
    for x in (0.27, 0.73):
        for y in (0.28, 0.74):
            for q, c in ((0.18, "#1e1c1c"), (0.13, "#4a4442"), (0.10, "#1e1c1c"), (0.05, "#4a4442")):
                r.fill(c, r.oval(x * r.mw, y * r.mh, q * r.mw, q * r.mh))
    r.shade(r.noise(0.2, 0.2) ** 2, STAIN, 0.4)


def fridge(r, colour="#e8e6dc"):
    w, h = r.mw, r.mh
    r.fill(rgb(colour))
    r.mottle(0.5, 0.8, 0.04)
    r.shade(r.box(0, h * 0.70, w, h * 0.715), NIGHT, 0.75)
    r.light(r.box(0, h * 0.715, w, h * 0.727), "#ffffff", 0.6)
    for y0, y1 in ((h * 0.42, h * 0.66), (h * 0.75, h * 0.9)):
        r.fill("#8d8f8c", r.box(0.06, y0, 0.095, y1))
        r.shade(r.box(0.095, y0, 0.12, y1), SOOT, 0.45)
    for x, y, c in ((0.55, 0.55, "#d8b45a"), (0.68, 0.60, "#a8483a"), (0.62, 0.48, "#e8e0c0"), (0.4, 0.82, "#5a7a8a")):
        r.shade(r.box(w * x + 0.01, h * y - 0.015, w * x + 0.12, h * y + 0.09), SOOT, 0.4)
        r.fill(c, r.box(w * x, h * y, w * x + 0.11, h * y + 0.10))
    r.fill("#3a3634", r.box(0, 0, w, 0.07))
    r.shade(1 - ramp(np.minimum(r.X, w - r.X), 0, 0.05), SOOT, 0.4)


def sink(r, colour="#b8bcbc"):
    r.fill(rgb(colour))
    r.fill("#6f7676", r.box(0.05, 0.05, r.mw - 0.05, r.mh - 0.11))
    r.light(r.box(0.05, 0.05, r.mw - 0.05, r.mh * 0.4), "#ffffff", 0.35)
    r.fill("#2c2e2e", r.oval(r.mw / 2, r.mh * 0.45, 0.03, 0.03))
    r.fill("#e8ecec", r.box(r.mw / 2 - 0.018, r.mh * 0.55, r.mw / 2 + 0.018, r.mh - 0.03))


def tub(r):
    w, h = r.mw, r.mh
    r.fill("#f0ece0")
    r.shade(r.oval(w / 2, h / 2, w * 0.45, h * 0.40, 0.08), "#8a969a", 0.75)
    r.fill("#dfe4e0", r.oval(w * 0.49, h * 0.47, w * 0.40, h * 0.32, 0.2))
    r.shade(r.oval(w * 0.72, h / 2, w * 0.13, h * 0.16, 0.6), "#a8763c", 0.35)
    r.fill("#3a3c3c", r.oval(w * 0.82, h / 2, 0.03, 0.03))


def mirror(r):
    r.fill("#c8a868")
    m = r.box(0.04, 0.04, r.mw - 0.04, r.mh - 0.04)
    r.fill("#a9bcbd", m)
    r.light(m * np.clip(1 - np.abs(r.X + r.Y * 0.5 - r.mw * 0.8) / 0.12, 0, 1), "#ffffff", 0.55)
    r.shade(m * (1 - ramp(r.Y, 0, r.mh * 0.5)), "#4a5a5c", 0.5)


def rug(r, colour):
    w, h = r.mw, r.mh
    r.fill(rgb(colour))
    pale, dark = mix(colour, "#e8d0a0", 0.6), mix(colour, "#1c1414", 0.5)
    for k, c in ((0.06, pale), (0.11, dark), (0.20, rgb(colour)), (0.25, pale), (0.29, dark), (0.33, rgb(colour))):
        r.fill(c, r.box(k, k, w - k, h - k))
    n = max(2, int(round(max(w, h) / 0.6)))
    s = min(w, h) * 0.17
    for i in range(n):
        x, y = (w * (i + 0.5) / n, h / 2) if w >= h else (w / 2, h * (i + 0.5) / n)
        for q, c in ((1.0, pale), (0.7, dark), (0.4, rgb("#c8883c"))):
            r.fill(c, ((np.abs(r.X - x) + np.abs(r.Y - y)) < s * q) * 1.0)
    r.mottle(0.03, 0.03, 0.16, warm=False)
    r.mottle(0.6, 0.6, 0.12)


def lattice(r, colour):
    """Crossed laths under a porch, the dark behind."""
    r.fill("#16130f")
    s = 0.17
    for k, a in ((1, 0.85), (-1, 1.0)):
        f = ((r.X + k * r.Y) / s) % 1.0
        r.fill(mix(colour, "#000000", 0.25 if k == 1 else 0.0), r.full(f < 0.30), a)
        r.shade(r.full((f >= 0.30) & (f < 0.38)), "#000000", 0.5)
    r.shade(r.noise(0.4, 0.4), "#3a2e22", 0.4)


def stores(r, colour, fill, n=4):
    """Shelves of what a household keeps: boxes, tins and jars, folded things, books, in the colours given."""
    w, h = r.mw, r.mh
    r.fill(mix(colour, "#000000", 0.6))
    s = (h - 0.06) / n
    for j in range(n):
        y, x = 0.04 + j * s, 0.05
        while x < w - 0.1:
            c, k = fill[r.rng.integers(len(fill))], r.rng.integers(5)
            bw = min((0.05, 0.10, 0.24, 0.30, 0.07)[k] * r.rng.uniform(0.8, 1.2), w - 0.05 - x)
            bh = s * (0.72, 0.5, 0.55, 0.32, 0.62)[k] * r.rng.uniform(0.8, 1.05)
            if r.rng.random() < 0.12:
                x += 0.1
                continue
            c = mix(c, "#e8dcc0", 0.25 * r.rng.random())
            r.fill(c, r.box(x, y, x + bw - 0.01, y + bh))
            r.light(r.box(x, y + bh - 0.018, x + bw - 0.01, y + bh), "#ffffff", 0.35)
            r.shade(r.box(x + bw * 0.7, y, x + bw - 0.01, y + bh), NIGHT, 0.3)
            if k in (1, 2):
                r.fill("#e4dcc4", r.box(x + bw * 0.2, y + bh * 0.3, x + bw * 0.75, y + bh * 0.6), 0.8)
            if k == 3:
                r.shade(r.box(x, y + bh * 0.48, x + bw - 0.01, y + bh * 0.54), NIGHT, 0.5)
            x += bw
        r.shade(r.box(0, y + s * 0.65, w, y + s), "#120c08", 0.5)
        r.fill(colour, r.box(0, y - 0.035, w, y))
        r.light(r.box(0, y - 0.01, w, y), "#ffe8c0", 0.4)
    for a, b in ((0, 0.04), (w - 0.04, w)):
        r.fill(colour, r.box(a, 0, b, h))
    r.fill(colour, r.box(0, h - 0.04, w, h))


def coats(r, colours):
    """Coats on their hooks along a board."""
    n = len(colours)
    r.fill("#d8ccb0")
    r.fill("#6a4a30", r.box(0, r.mh - 0.09, r.mw, r.mh))
    for i, c in enumerate(colours):
        x, w = (i + 0.5) * r.mw / n, r.mw / n * 0.92
        d = r.mh * r.rng.uniform(0.02, 0.22)
        m = r.poly([(x - w * 0.5, d), (x + w * 0.5, d), (x + w * 0.42, r.mh * 0.75), (x + 0.04, r.mh - 0.05), (x - 0.04, r.mh - 0.05), (x - w * 0.42, r.mh * 0.75)])
        r.shade(r.box(x - w * 0.5 + 0.03, d - 0.02, x + w * 0.5 + 0.03, r.mh * 0.75), SOOT, 0.4)
        r.fill(c, m)
        r.shade(m * (0.5 + 0.5 * np.sin((r.X - x) * 60)), NIGHT, 0.35)
        r.shade(m * r.box(x - 0.008, d, x + 0.008, r.mh * 0.8), NIGHT, 0.6)
        r.light(m * (r.X < x - w * 0.25), "#ffffff", 0.12)


def chart(r, colour):
    """A river pilot's chart: the river winding between its banks, soundings, a compass."""
    w, h = r.mw, r.mh
    r.fill(colour)
    r.mottle(0.3, 0.3, 0.08)
    mid = h * (0.5 + 0.22 * np.sin(r.X / w * 7.0) + 0.06 * np.sin(r.X / w * 17.0))
    d = np.abs(r.Y - mid)
    r.fill("#4a5a50", d < h * 0.145)
    r.fill("#9dbcc0", d < h * 0.13)
    r.fill("#7fa4ac", d < h * 0.05)
    r.fill("#8a3a2c", (np.abs(r.Y - mid - 0.01) < 0.006) * ((r.X / 0.05) % 1 < 0.6))
    for x in np.arange(0.12, w, 0.2):
        r.fill("#5a5040", r.box(x, 0, x + 0.004, h), 0.35)
    for y in np.arange(0.1, h, 0.2):
        r.fill("#5a5040", r.box(0, y, w, y + 0.004), 0.35)
    r.fill("#8a3a2c", r.oval(w * 0.85, h * 0.8, 0.05, 0.05) - r.oval(w * 0.85, h * 0.8, 0.038, 0.038))
    r.fill("#5a5040", r.full(1.0) - r.box(0.012, 0.012, w - 0.012, h - 0.012), 0.7)


def soldiers(r, colour):
    """A course of bricks on end, over an opening."""
    r.fill(mix(colour, "#b8a890", 0.5))
    n = int(round(r.mw / 0.075))
    for i in range(n):
        c = mix(colour, ("#3a1c18", "#c88a6a", "#7a4a3a")[r.rng.integers(3)], 0.28 * r.rng.random())
        r.fill(c, r.box(i * r.mw / n + 0.006, 0.01, (i + 1) * r.mw / n - 0.006, r.mh - 0.01))
    r.light(r.box(0, r.mh - 0.03, r.mw, r.mh), "#ffe8d0", 0.25)
    r.shade(r.box(0, 0, r.mw, 0.03), SOOT, 0.6)
    r.mottle(0.3, 0.2, 0.08)


def _flowers(r, rose, pale, n, inside=None):
    for k in range(n):
        x, y = r.rng.uniform(0.05, r.mw - 0.05), r.rng.uniform(0.05, r.mh - 0.05)
        if inside is not None and not inside(x, y):
            continue
        s, c = r.rng.uniform(0.028, 0.045), rose if k % 3 else pale
        r.shade(r.oval(x + 0.01, y - 0.015, s, s), "#141c0c", 0.6)
        r.fill(mix(c, "#4a1020", 0.35), r.oval(x, y, s, s))
        r.fill(c, r.oval(x - 0.004, y + 0.006, s * 0.72, s * 0.7))
        r.fill(mix(c, "#ffffff", 0.35), r.oval(x - 0.008, y + 0.012, s * 0.3, s * 0.28))


def rosebush(r, leaf_, rose, pale):
    ivy(r, leaf_)
    _flowers(r, rose, pale, 34)


def trellis(r, leaf_, rose, pale, wood="#d8d0bc", wall="#5a2c26"):
    """Roses up a lattice of laths, thick at the foot, a few sprays at the top."""
    r.fill(wall)
    r.shade(r.noise(0.2, 0.08, 2), "#2a1410", 0.4)
    for x in (0.05, 0.35, 0.65, 0.95):
        r.fill(wood, r.box(x * r.mw - 0.018, 0, x * r.mw + 0.018, r.mh))
    for k in range(6):
        y = 0.12 + k * (r.mh - 0.2) / 5
        r.fill(wood, r.box(0, y - 0.018, r.mw, y + 0.018))
        r.shade(r.box(0, y - 0.035, r.mw, y - 0.018), SOOT, 0.5)

    def grown(x, y):
        return y < r.mh * (0.78 + 0.2 * math.sin(x * 9.0)) * (0.62 + 0.38 * abs(math.sin(x * 4.0 + 0.6)))
    for k in range(620):
        x, y, s = r.rng.uniform(0, r.mw), r.rng.uniform(0, r.mh), r.rng.uniform(0.03, 0.055)
        if grown(x, y) and r.rng.random() < 1.15 - 0.5 * y / r.mh:
            r.fill(mix(leaf_, ("#1c2814", "#a8b868", "#3c5a2c")[k % 3], 0.4), r.oval(x, y, s, s * 0.7))
    _flowers(r, rose, pale, 60, grown)


def framed(r, frame, colour):
    """A picture on a wall: a field and a hill in its colour, in a frame."""
    w, h = r.mw, r.mh
    r.fill(frame)
    e = min(w, h) * 0.12
    m = r.box(e, e, w - e, h - e)
    r.fill(mix(colour, "#efe6cc", 0.7), m)
    t = 0.42 + 0.12 * np.sin(r.X / w * 5.0)
    r.fill(colour, m * (r.Y / h < t))
    r.fill(mix(colour, "#2a2418", 0.5), m * (r.Y / h < t - 0.16))
    r.shade(r.box(0, 0, w, e * 0.4), SOOT, 0.5)


def telly(r, colour="#1c2024"):
    """A television, off, with the room in it."""
    r.fill(colour)
    m = r.box(0.03, 0.05, r.mw - 0.03, r.mh - 0.03)
    r.fill("#20303a", m)
    r.light(m * r.poly([(r.mw * 0.5, r.mh), (r.mw * 0.8, r.mh), (r.mw * 0.5, 0), (r.mw * 0.3, 0)]), "#a8c4cc", 0.22)


def louvre(r, colour):
    r.fill("#1c1a18")
    f = (r.Y / 0.10) % 1.0
    r.fill(colour, r.full(f > 0.45), 0.9)
    r.light(r.full(f > 0.85), "#ffffff", 0.4)
    for q in (r.box(0, 0, 0.07, r.mh), r.box(r.mw - 0.07, 0, r.mw, r.mh), r.box(0, 0, r.mw, 0.07), r.box(0, r.mh - 0.07, r.mw, r.mh)):
        r.fill(colour, q)
    r.raised(0, 0, r.mw, r.mh, 0.025)


def oculus(r, ring, sash):
    """A round window in a stone ring."""
    c, R = r.mw / 2, r.mw / 2
    r.fill(rgb(ring))
    r.mottle(0.2, 0.2, 0.1)
    for k in range(12):
        a = k * math.pi / 6
        r.shade(r.line(c + R * 0.7 * math.cos(a), c + R * 0.7 * math.sin(a), c + R * math.cos(a), c + R * math.sin(a), 0.02), SOOT, 0.7)
    r.shade(r.oval(c, c, R * 0.76, R * 0.76), NIGHT, 0.6)
    r.fill(sash, r.oval(c, c, R * 0.72, R * 0.72))
    m = r.oval(c, c, R * 0.60, R * 0.60)
    r.fill(op.GLASS_DARK, m)
    r.fill(op.GLASS_SKY, m * ramp(r.Y, c - R * 0.3, c + R * 0.7), 0.7)
    r.light(m * r.line(c - R * 0.5, c - R * 0.4, c + R * 0.2, c + R * 0.6, 0.06), "#ffffff", 0.35)
    r.fill(sash, m * r.box(c - 0.02, 0, c + 0.02, r.mh))
    r.fill(sash, m * r.box(0, c - 0.02, r.mw, c + 0.02))


def hearth(r, colour):
    """The mouth of a fireplace: sooty brick, a grate, embers."""
    w, h = r.mw, r.mh
    op.brick(r, colour, 0.08, 0.24)
    m = r.poly([(w * 0.14, 0), (w * 0.86, 0), (w * 0.86, h * 0.68), (w * 0.72, h * 0.82), (w * 0.28, h * 0.82), (w * 0.14, h * 0.68)])
    r.shade(ramp(r.Y, h * 0.6, h), NIGHT, 0.45)
    r.fill("#14100e", m)
    for x in (0.3, 0.45, 0.6):
        r.fill("#6a4a30", r.line(w * x, h * 0.13, w * (x + 0.14), h * 0.22, 0.07))
    r.fill("#c85a24", r.oval(w / 2, h * 0.12, w * 0.2, h * 0.05, 0.6), 0.8)
    r.fill("#4a4644", r.box(w * 0.22, h * 0.07, w * 0.78, h * 0.10))


def glazed(r, colour):
    """A wall of glass from outside: dark at the foot, the sky in it higher up, a lit room showing through here and there."""
    t = r.Y / r.mh
    r.fill(rgb(op.GLASS_DARK))
    r.fill(op.GLASS_SKY, r.full(ramp(t, 0.25, 1.0)), 0.75)
    r.fill("#c8a060", r.noise(1.2, 0.9, 2) ** 3 * (1 - t), 0.55)
    for x, w in ((0.15, 0.30), (0.62, 0.12), (0.8, 0.05)):
        d = r.X / r.mw - x - (t - 0.5) * 0.35
        r.light(r.full(np.abs(d) < w / 4), "#dfeef0", 0.22)
    r.shade(r.noise(0.5, 1.0, 3) ** 2, NIGHT, 0.3)


def view(r, ground=True):
    """What a wall of glass shows from indoors: the far bank gone soft, the water, the sky."""
    t = np.broadcast_to(r.Y / r.mh, (r.ny, r.nx))
    r.fill("#a9c4cc")
    r.light(ramp(t, 0.2, 1.0), "#fff6e0", 0.5)
    r.mottle(1.2, 0.3, 0.05, warm=False)
    if ground:
        hill = 0.50 + 0.06 * np.sin(r.X * 2.2) + 0.03 * np.sin(r.X * 6.1)
        r.fill("#7f9672", t < hill)
        r.fill("#5f7a55", (t < hill) * (r.noise(0.25, 0.2, 2) > 0.5), 0.5)
        r.fill("#8fb0b8", t < 0.36)
        r.light((t < 0.36) * ((r.noise(0.9, 0.05, 2)) > 0.6), "#ffffff", 0.3)
        r.fill("#7c9358", t < 0.14)


def cordwood(r, colour):
    """Split logs stacked, their ends towards you."""
    r.fill("#1c1410")
    s = 0.17
    for j in range(int(r.mh / s) + 1):
        for i in range(int(r.mw / s) + 1):
            x, y = (i + 0.5 * (j % 2) + 0.3) * s, (j + 0.5) * s
            c = mix(colour, ("#e8c890", "#7a5434", "#c89860")[r.rng.integers(3)], 0.35)
            m = r.oval(x, y, s * r.rng.uniform(0.44, 0.52), s * r.rng.uniform(0.42, 0.5))
            r.fill("#4a3424", m)
            r.fill(c, r.oval(x, y, s * 0.40, s * 0.39))
            r.shade(r.oval(x, y, s * 0.16, s * 0.15, 0.4), "#7a4e2c", 0.5)
            r.shade(r.line(x, y, x + s * 0.3 * r.rng.uniform(-1, 1), y + s * 0.3, 0.008), "#3a2416", 0.6)


def ivy(r, colour):
    """Leaves over leaves, for what grows on a wall."""
    r.fill(mix(colour, "#10180c", 0.7))
    for k in range(420):
        x, y, s = r.rng.uniform(0, r.mw), r.rng.uniform(0, r.mh), r.rng.uniform(0.03, 0.055)
        c = mix(mix(colour, "#1c2814", 0.55 * (1 - k / 420)), ("#a8b868", "#6a8a3c", "#3c5a2c")[k % 3], 0.35)
        m = r.oval(x, y, s, s * 0.75)
        r.shade(r.oval(x + 0.012, y - 0.014, s, s * 0.75), "#141c0c", 0.55)
        r.fill(c, m)
        r.light(m * (r.Y > y), "#f0f4c0", 0.14)


def slats(r, colour, wide=0.17):
    """A corn crib: boards with a gap between each, the dark behind, and the corn in it."""
    colour = op._wall(colour, "#9b8f7e")[0]
    r.fill("#17130f")
    corn = r.noise(0.07, 0.05, 2)
    r.fill("#a8842f", r.full(corn > 0.52) * (r.Y < r.mh * 0.8), 0.75)
    r.fill("#d8b24a", r.full(corn > 0.68) * (r.Y < r.mh * 0.8), 0.7)
    n = int(round(r.mw / wide))
    wide = r.mw / n
    for i in range(n):
        x, c = i * wide, mix(colour, ("#4a4036", "#c8bca4", "#7a6a56")[r.rng.integers(3)], 0.30 * r.rng.random())
        r.shade(r.box(x + wide * 0.72, 0, x + wide * 0.86, r.mh), NIGHT, 0.7)
        r.fill(c, r.box(x, 0, x + wide * 0.74, r.mh))
        r.light(r.box(x, 0, x + 0.012, r.mh), "#fff2d8", 0.25)
        for _ in range(3):
            g = x + r.rng.uniform(0.02, wide * 0.7)
            r.shade(r.line(g, 0, g + r.rng.uniform(-0.01, 0.01), r.mh, 0.006), SOOT, 0.35)
    for y in (r.mh * 0.25, r.mh * 0.75):                        # nail heads along each rail
        for i in range(n):
            r.shade(r.oval((i + 0.37) * wide, y, 0.013, 0.013), "#2a1a12", 0.8)
    r.mottle(0.5, 0.9, 0.10)


TILES = {                                      # kind: (paint, metres across, metres up, step across, step up, pixels a metre)
    "siding": (op.siding, 3.2, 2.4, 0, None, 40), "battens": (battens, None, 2.4, None, 0, 38), "boards": (boards, 3.2, 2.4, 0.2, 0, 38),
    "planks": (lambda r, c, s=0.2: boards(r, c, s, across=True), 3.2, 2.4, 0, 0.2, 38), "shakes": (shakes, 3.2, 2.04, 0.32, 0.34, 40),
    "scales": (lambda r, c: shakes(r, c, 0.17, 0.2, "round"), 3.2, 2.04, 0.4, 0.34, 42), "logs": (logs, 3.2, 1.92, 0, 0.24, 38),
    "brick": (lambda r, c: op.brick(r, c), 3.2, 2.0, 0.32, 0.2, 44), "block": (block, 3.2, 2.0, 0.4, 0.4, 34),
    "rubble": (rubble, 3.4, 1.7, 0, 0, 42), "stucco": (stucco, 3.2, 2.4, 0, 0, 32), "stone": (lambda r, c: op.stone(r, c, 0.3, 0.6), 3.0, 1.8, 0.6, 0.6, 36),
    "shingles": (shingles, 3.0, 2.4, 0.3, 0.4, 36), "seams": (seams, None, 3.0, None, 0, 30), "tin": (tin, 3.0, 2.4, 0.15, 0, 34),
    "zinc": (lambda r, c: tin(r, c, 0.15, 0.12), 3.0, 2.4, 0.15, 0, 34), "deck": (deck, 2.4, 1.68, 0, 0.14, 36), "floor": (floor, 2.6, 1.92, 0, 0.12, 34), "lino": (lino, 1.6, 1.6, 0.8, 0.8, 30),
    "carpet": (carpet, 1.6, 1.6, 0, 0, 20), "concrete": (concrete, 2.4, 1.8, 0, 0, 28), "ceiling": (ceiling, 3.2, 3.2, 0, 0, 12),
    "ivy": (ivy, 1.4, 1.4, 0, 0, 44), "glazed": (glazed, 3.0, 3.0, 0, 0, 30), "lattice": (lattice, 2.04, 1.02, 0.17, 0, 42), "slats": (slats, 3.06, 2.0, 0.17, 0, 40),
}
HOW = {                                        # what a role gets unasked
    "siding": "siding", "wall": "siding", "roof": "shingles", "brick": "brick", "brick_dark": "brick", "stone": "rubble", "stone_b": "rubble", "footing": "rubble",
    "concrete": "concrete", "deck": "deck", "floor": "floor", "lino": "lino", "carpet": "carpet", "rust": "tin", "block": "block", "lattice": "lattice",
    "plaster": "room", "plaster_b": "room", "soffit": "ceiling", "plant": "plant", "wood": "wood", "timber": "wood", "door": "wood", "door_in": "wood",
    "cabinet": "wood", "counter": "wood", "sofa": "cloth", "blanket": "cloth", "cloth": "cloth", "rug": "cloth", "bed": "cloth",
}
METAL = ("shingles", "seams", "tin", "zinc")
LONG = 2.4                                     # what a strip stands for, along
AXIS = {"S": (0, 0, 1), "N": (0, 0, -1), "E": (1, 0, 0), "W": (-1, 0, 0)}
SIDE = {"S": "front", "N": "back", "E": "left", "W": "right"}


# ================================================================ the step from boxes to a painted house
def far_windows(hits, x, y):
    """Pack the covered pixels into rectangles without bridging gaps in the glass."""
    height, width = hits.shape
    samples = hits.reshape(height // 2, 2, width // 2, 2)
    pixels = np.zeros((height // 2, width // 2), dtype=np.int32)
    for number in np.unique(hits):
        if number:
            pixels[(samples == number).sum(axis=(1, 3)) >= 2] = number

    windows = []
    previous = {}
    for row, line in enumerate(pixels, y):
        spans = {}
        edges = np.flatnonzero(np.diff(np.pad(line, 1)))
        for left, right in zip(edges, edges[1:]):
            if not line[left]:
                continue
            key = (x + int(left), x + int(right), int(line[left]))
            if key in previous:
                rect = previous[key]
                rect[3] = row + 1
            else:
                rect = [key[0], row, key[1], row + 1, key[2]]
                windows.append(rect)
            spans[key] = rect
        previous = spans
    return windows


class Painting:
    """Mixed into a house builder (oc_home.Home): roles become paints when the shape is finished."""

    def painting(self, hows=None, tint=None, seed=1, size=512, far_size=256, far_tint=True):
        self.far_tint = far_tint                                # False: the far model keeps its true colours and is not repainted (role "painted")
        self.hows = dict(HOW, **(hows or {}))
        self.tints = (tint,) if isinstance(tint, str) else tuple(tint or ())    # several: the same colour, painted differently
        self.tint, self.seed, self.size, self.far_size = self.tints[0] if self.tints else None, seed, size, far_size
        self.pics, self.temp, self.quads, self.far, self.doorways, self.floors, self.eyes = {}, {}, [], [], [], [], []
        self.looks, self.roofing = np.random.default_rng(seed), False

    # -- roles and pictures --------------------------------------------------------------------------------------------------
    def mat(self, role):
        if not isinstance(role, str):
            return role
        if role not in self.temp:
            self.temp[role] = bpy.data.materials.new("~" + role)       # "~": never mistaken for a role that is exported
        return self.temp[role]

    def pic(self, w, h, paint, key=None, face=None, density=50, wall=False):
        """A picture w by h metres, stretched over the face it is given to as a role. paint(region) draws it; the same key is
        the same picture. face: which way the thing stands, for a picture that lies on its top."""
        key = "@%s;%.2f;%.2f" % (key or "p%d" % len(self.pics), w, h)
        self.pics.setdefault(key, dict(mw=w, mh=h, paint=paint, mode="fit", px=density, wall=wall))
        return key + ("^" + face if face else "")

    def quad(self, pts, role, towards, far=False):
        """One flat face, seen from the side `towards` points to."""
        self.quads.append((pts, role, towards))
        if far:
            self.far.append((pts, towards))

    def decal(self, along, u0, u1, y0, y1, face, out, role, proud=0.012):
        """A flat picture a little proud of a wall's face."""
        d = face + out * proud
        self.quad([(u, y, d) if along == "x" else (d, y, u) for u, y in ((u0, y0), (u1, y0), (u1, y1), (u0, y1))], role,
                  (0, 0, out) if along == "x" else (out, 0, 0))

    # -- which paint a face gets --------------------------------------------------------------------------------------------------
    def _spec(self, key, **k):
        self.specs.setdefault(key, k)
        return key

    def _how(self, role):
        how = self.hows.get(role, "")
        return how if isinstance(how, tuple) else (how, None)

    def _tile(self, role, how, p, wall):
        fn, mw, mh, su, sv, px = TILES[how]
        if how in ("battens", "seams"):
            p = p or (0.4 if how == "battens" else 0.5)
            mw = p * max(1, round(3.0 / p))
            su = p
        if how == "siding":
            p = p or 0.15
            mh, sv = p * 2 * round(1.2 / p), p
        colour = "wall" if wall else self.colours[role]
        args = (p,) if p is not None else ()
        return self._spec("%s~%s" % (role, how), mw=mw, mh=mh, su=su, sv=sv, px=px, mode="tile", wall=wall, paint=lambda r: fn(r, colour, *args))

    def _paint_for(self, tag, pts, n, inside):
        """The key of the paint for a face whose role is `tag`."""
        if tag[0] == "@":
            key = tag.split("^")[0]
            self.specs.setdefault(key, self.pics[key])
            return key
        role = tag.partition("|")[0]
        how, p = self._how(role)
        c = self.colours.get(role, "#8a8478")
        size = pts.max(axis=0) - pts.min(axis=0)
        long = float(np.linalg.norm(size))
        order = np.sort(size)[::-1]
        if how == "room":
            if abs(n[1]) > 0.5:
                return self._tile(role, "ceiling", None, False)
            if order[1] < 0.2:
                return self._strip(role, c)
            return self._spec("%s~room" % role, mw=3.2, mh=2.6, px=30, mode="room", paint=lambda r: room(r, c, p or "paint", self.colours.get("trim_in", self.colours.get("trim", "#ece7da"))))
        if how in TILES:
            if order[1] < (0.3 if how == "deck" and inside else 0.075) and how not in METAL:
                return self._strip(role, c, how in ("deck", "boards", "planks", "floor"))
            return self._tile(role, how, p, role in self.tints)
        wood, across = how == "wood", 0 if tag.endswith("|-") or role not in ("wood", "cabinet", "counter", "bench") else max(size[0], size[2])
        if wood and inside and abs(n[1]) < 0.3 and size[1] > 0.5 and 0.45 < across < 2.6:
            if size[1] > 1.4:
                return self._spec("%s~wardrobe" % role, mw=1.1, mh=1.9, px=40, mode="fit", paint=lambda r: wardrobe(r, c))
            return self._spec("%s~drawers" % role, mw=1.0, mh=0.85, px=44, mode="fit", paint=lambda r: cupboards(r, c, True))
        if long > 0.7 and order[1] < long * 0.35 and how != "plant":
            return self._strip(role, c, wood)
        return self._spec("%s~plain" % role, mw=1.0, mh=1.0, px=30, mode="fit", paint=lambda r: plain(r, c, how))

    def _strip(self, role, c, wood=False):
        return self._spec("%s~strip" % role, mw=LONG, mh=0.2, px=36, tall=8, mode="strip", paint=lambda r: strip(r, c, wood))

    # -- laying pictures on: a face cut where its picture ends ----------------------------------------------------------------------
    @staticmethod
    def _axes(n, way=None, face=None):
        if abs(n[1]) > 0.9999:
            if face:
                v = -np.array(AXIS[face], float)
                return np.cross(v, (0, 1.0, 0)) * (1 if n[1] > 0 else -1), v
            u = np.array((1.0, 0, 0)) if way != "z" else np.array((0, 0, 1.0))
            return u, np.cross(n, u)
        u = np.cross((0, 1, 0), n)
        u /= np.linalg.norm(u)
        return u, np.cross(n, u)

    @staticmethod
    def _clip(poly, k, v, keep):
        """poly [(point, uv)] on one side of uv[k] == v."""
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = (a[1][k] - v) * keep, (b[1][k] - v) * keep
            if da >= -1e-7:
                out.append(a)
            if (da > 1e-7 and db < -1e-7) or (da < -1e-7 and db > 1e-7):
                t = da / (da - db)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out

    def _cut(self, pts, n, key, tag):
        """The face in pieces: [(points, metres inside its picture)]."""
        s = self.specs[key]
        u, v = self._axes(n, tag.partition("|")[2] or None, tag.partition("^")[2] or None)
        uv = np.stack([pts @ u, pts @ v], axis=1)
        lo, hi = uv.min(axis=0), uv.max(axis=0)
        if s["mode"] == "fit":
            return [(pts, (uv - lo) / np.maximum(hi - lo, 1e-6) * (s["mw"], s["mh"]))]
        if s["mode"] == "strip":
            d = max((pts[(i + 1) % len(pts)] - pts[i] for i in range(len(pts))), key=np.linalg.norm)
            d = d / np.linalg.norm(d)
            if d @ u < -1e-6 or (abs(d @ u) < 1e-6 and d @ v < 0):
                d = -d
            uv = np.stack([pts @ d, pts @ np.cross(n, d)], axis=1)
            lo, hi = uv.min(axis=0), uv.max(axis=0)
            L = hi[0] - lo[0]
            k = max(1, int(math.ceil(L / (LONG * 2.2))))
            f = min(1.0, L / k / s["mw"])
            q = (uv - lo) / np.maximum(hi - lo, 1e-6) * (k * f * s["mw"], s["mh"])
            if k == 1:
                q[:, 0] += self.cutter.uniform(0, 1) * (1 - f) * s["mw"]
                return [(pts, q)]
            out, poly = [], list(zip(pts, q))
            for i in range(k):
                c = self._clip(self._clip(poly, 0, i * f * s["mw"], 1), 0, (i + 1) * f * s["mw"], -1)
                if len(c) > 2:
                    out.append((np.array([p for p, _ in c]), np.array([t - (i * f * s["mw"], 0) for _, t in c])))
            return out
        poly, out = list(zip(pts, uv)), []
        if s["mode"] == "room":
            a, b = pts.min(axis=0) - 0.35, pts.max(axis=0) + 0.35
            levels = sorted({y for x0, x1, z0, z1, y in self.floors if a[0] < x1 and b[0] > x0 and a[2] < z1 and b[2] > z0 and y < hi[1] - 0.05})
            marks = [-99.0] + levels + [99.0]
            for b, t in zip(marks, marks[1:]):
                part = self._clip(self._clip(poly, 1, b, 1), 1, t, -1)
                if len(part) < 3:
                    continue
                if b < -50:                                     # under the lowest floor, or in no room at all
                    b = lo[1] if len(marks) == 2 else t - 2.6
                top = b + 2.6
                for q, base in ((self._clip(part, 1, top, -1), b), (self._clip(part, 1, top, 1), top - 1.1)):
                    if len(q) > 2:
                        out += self._across([(p, np.array((w[0], min(max(w[1] - base, 0.0), 2.6)))) for p, w in q], s)
            return out
        start = []                                              # a tile: begin where its courses agree with the world's, cut where it ends
        for k in (0, 1):
            m, step, L = s[("mw", "mh")[k]], s[("su", "sv")[k]], hi[k] - lo[k]
            if step:
                spare = max(0, int((m - L - (lo[k] % step)) / step)) if L < m else int(m / step + 0.01) - 1
                o = (lo[k] % step) + step * int(self.cutter.integers(0, spare + 1))
            else:
                o = self.cutter.uniform(0, m - L) if L < m else 0.0
            start.append(lo[k] - o)
        poly = [(p, np.array((w[0] - start[0], w[1] - start[1]))) for p, w in poly]
        w = np.array([t for _, t in poly])
        for j in range(int(math.floor(w[:, 1].min() / s["mh"] + 1e-6)), int(math.ceil(w[:, 1].max() / s["mh"] - 1e-6))):
            row = self._clip(self._clip(poly, 1, j * s["mh"], 1), 1, (j + 1) * s["mh"], -1)
            if len(row) > 2:
                out += self._across([(p, t - (0, j * s["mh"])) for p, t in row], s)
        return out

    def _across(self, poly, s):
        out, us = [], [t[0] for _, t in poly]
        lo = min(us) if s["mode"] == "room" else 0.0
        for i in range(int(math.floor((min(us) - lo) / s["mw"] + 1e-6)), int(math.ceil((max(us) - lo) / s["mw"] - 1e-6))):
            a = lo + i * s["mw"]
            c = self._clip(self._clip(poly, 0, a, 1), 0, a + s["mw"], -1)
            if len(c) > 2:
                out.append((np.array([p for p, _ in c]), np.array([t - (a, 0) for _, t in c])))
        return out

    # -- where the air is ----------------------------------------------------------------------------------------------------------
    def _air(self, shells):
        """A grid of the house: 0 where nobody can look from, 1 out of doors, 2 indoors."""
        g = 0.09
        lo, hi = np.min([s["lo"] for s in shells], axis=0) - 0.7, np.max([s["hi"] for s in shells], axis=0) + 0.7
        lo[1] = -0.05
        n = np.ceil((hi - lo) / g).astype(int)
        full = np.zeros(n, bool)
        ax = [lo[i] + (np.arange(n[i]) + 0.5) * g for i in range(3)]
        for s in shells:
            ext = s["hi"] - s["lo"]
            k = int(np.argmin(ext))
            if s["planes"] is not None:                         # a crack is no way in, and a sheet of glass thinner than a cell shuts the air out
                pad = max(0.035, (g - ext[k]) / 2 + 1e-3 if np.sort(ext)[1] > 0.4 else 0)
                s = dict(s, planes=[(m, d + (pad if abs(m[k]) > 0.9 else 0.035)) for m, d in s["planes"]])
            r = [(max(0, int((s["lo"][i] - lo[i]) / g) - 1), min(n[i], int((s["hi"][i] - lo[i]) / g) + 2)) for i in range(3)]
            sub = [ax[i][r[i][0]:r[i][1]] for i in range(3)]
            if min(len(q) for q in sub) == 0:
                continue
            P = np.stack(np.meshgrid(*sub, indexing="ij"), axis=-1)
            full[r[0][0]:r[0][1], r[1][0]:r[1][1], r[2][0]:r[2][1]] |= self._within(s, P.reshape(-1, 3)).reshape(P.shape[:3])
        shut = full.copy()
        for x0, x1, y0, y1, z0, z1 in self.doorways:
            a = [np.abs(ax[0] - (x0 + x1) / 2) < (x1 - x0) / 2 + 0.02, np.abs(ax[1] - (y0 + y1) / 2) < (y1 - y0) / 2 + 0.06, np.abs(ax[2] - (z0 + z1) / 2) < (z1 - z0) / 2 + 0.02]
            shut |= a[0][:, None, None] & a[1][None, :, None] & a[2][None, None, :]
        outside, both = self._flood(shut), self._flood(full)
        air = np.where(outside, 1, np.where(both, 2, 0)).astype(np.int8)
        air[shut & ~full] = 1
        if os.environ.get("OC_LEAK"):
            self._leak(shut, lo, g, [float(v) for v in os.environ["OC_LEAK"].split(",")])
        return air, lo, g

    @staticmethod
    def _leak(shut, lo, g, at):
        """While working: how the open air gets from the sky to a room (OC_LEAK=x,y,z, a point in it) with its doors shut."""
        from collections import deque
        s = tuple(np.floor((np.array(at) - lo) / g).astype(int))
        back, todo = {s: None}, deque([s])
        while todo:
            c = todo.popleft()
            if c[1] == shut.shape[1] - 1:
                way = []
                while c:
                    way.append(tuple(round(float(lo[i] + (c[i] + 0.5) * g), 2) for i in range(3)))
                    c = back[c]
                print("OC_BUILD LEAK", way[::-1][::3])
                return
            for k in range(3):
                for d in (-1, 1):
                    n = list(c)
                    n[k] += d
                    n = tuple(n)
                    if 0 <= n[k] < shut.shape[k] and not shut[n] and n not in back:
                        back[n] = c
                        todo.append(n)
        print("OC_BUILD LEAK none: %d cells of room" % len(back))

    @staticmethod
    def _flood(full):
        seen = np.zeros(full.shape, bool)
        seen[:, -1, :] = ~full[:, -1, :]
        while True:
            before = int(seen.sum())
            for k in range(3):
                f, view = np.moveaxis(full, k, -1), np.moveaxis(seen, k, -1)
                edge, s = f.reshape(-1), view.reshape(-1)
                run = np.cumsum(edge | (np.arange(edge.size) % f.shape[-1] == 0))    # the air between two walls along this axis is one run
                hit = np.zeros(run[-1] + 1, bool)
                hit[run[s]] = True
                view[...] = (hit[run] & ~edge).reshape(f.shape)
            if int(seen.sum()) == before:
                return seen

    @staticmethod
    def _within(s, P):
        if s["planes"] is not None:
            ok = np.ones(len(P), bool)
            for n, d in s["planes"]:
                ok &= P @ n < d - 1e-5
            return ok
        ok = ((P > s["lo"]) & (P < s["hi"])).all(axis=1)
        for i in np.nonzero(ok)[0]:                             # not convex: count the faces over it
            at, k = P[i] + np.array((1.7e-4, 0, 2.3e-4)), 0
            while k < 40:
                h = s["tree"].ray_cast(at, (0, 1, 0))
                if h[0] is None:
                    break
                at = np.array(h[0]) + (0, 1e-5, 0)
                k += 1
            ok[i] = k % 2 == 1
        return ok

    @staticmethod
    def _shells(bm):
        """Every closed shape in the mesh, in the game's axes."""
        from mathutils.bvhtree import BVHTree
        out, done = [], set()
        for f0 in bm.faces:
            if f0.index in done:
                continue
            faces, todo = [], [f0]
            done.add(f0.index)
            while todo:
                f = todo.pop()
                faces.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index not in done:
                            done.add(g.index)
                            todo.append(g)
            if any(len(e.link_faces) != 2 for f in faces for e in f.edges):
                continue
            verts = {v.index: np.array((v.co.x, v.co.z, -v.co.y)) for f in faces for v in f.verts}
            P, planes = np.array(list(verts.values())), []
            for f in faces:
                n = np.array((f.normal.x, f.normal.z, -f.normal.y))
                planes.append((n, float(np.mean([verts[v.index] @ n for v in f.verts]))))
            convex = all((P @ n < d + 2e-3).all() for n, d in planes)
            s = dict(lo=P.min(axis=0), hi=P.max(axis=0), planes=planes if convex else None)
            if not convex:
                ids = {k: i for i, k in enumerate(verts)}
                s["tree"] = BVHTree.FromPolygons([tuple(p) for p in P], [[ids[v.index] for v in f.verts] for f in faces])
            out.append(s)
        return out

    @staticmethod
    def _samples(pts):
        out = []
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            m = max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b))
            k = int(min(14, max(4, math.ceil(m / 0.25))))
            for x in range(k):
                for y in range(k - x):
                    s, t = (x + 1 / 3) / k, (y + 1 / 3) / k
                    out.append(a + (b - a) * s + (c - a) * t)
        return np.array(out)

    # -- finishing ----------------------------------------------------------------------------------------------------------------------
    def _finish(self):
        import bmesh
        from mathutils.bvhtree import BVHTree
        part, bm = self.seen, self.seen.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.faces.index_update()
        bm.verts.index_update()
        bm.normal_update()
        named = {m.name: role for role, m in self.temp.items()}
        names = [named[m.name] for m in part.slots]
        shells = self._shells(bm)
        air, lo, g = self._air(shells)
        polys = [(np.array([(v.co.x, v.co.z, -v.co.y) for v in f.verts], float), np.array((f.normal.x, f.normal.z, -f.normal.y)), names[f.material_index]) for f in bm.faces]
        flat = []
        for pts, role, towards in self.quads:
            pts = np.array(pts, float)
            n = np.cross(pts[1] - pts[0], pts[-1] - pts[0])
            n /= np.linalg.norm(n)
            if n @ np.array(towards) < 0:
                pts, n = pts[::-1], -n
            polys.append((pts, n, role))
            flat.append(pts)
        verts, faces = [(0, -99, 0), (1, -99, 0), (0, -99, 1)], [[0, 1, 2]]
        for p in flat:
            faces.append(list(range(len(verts), len(verts) + len(p))))
            verts += [tuple(q) for q in p]
        over = BVHTree.FromPolygons(verts, faces)
        self.specs, self.cutter = {}, np.random.default_rng(self.seed + 5)
        los, his = np.array([s["lo"] for s in shells]), np.array([s["hi"] for s in shells])

        def state(pts, n):
            """0 if nobody can see it, 1 from outside, 2 from a room."""
            P = self._samples(pts)
            at = P + n * 0.004
            free = at[:, 1] > 0.0
            for i in np.nonzero(((los < at.max(axis=0)) & (his > at.min(axis=0))).all(axis=1))[0]:
                idx = np.nonzero(free)[0]
                if not len(idx):
                    return 0
                free[idx[self._within(shells[i], at[idx])]] = False
            votes = [0, 0, 0]
            for p in P[free]:
                h = over.ray_cast(p + n * 0.002, n, 0.035)
                if h[0] is not None and np.dot(h[1], n) > 0.9:
                    continue
                for d in (0.03, 0.075, 0.12, 0.17):
                    i = np.floor((p + n * d - lo) / g).astype(int)
                    if (i < 0).any() or (i >= air.shape).any():
                        votes[1] += 1
                        break
                    if air[tuple(i)]:
                        votes[air[tuple(i)]] += 1
                        break
            if votes[1] + votes[2] == 0:
                return 0
            return 2 if votes[2] > votes[1] else 1
        self.cells = []                                         # (points, picture metres, key, 1 outside or 2 inside, normal)
        for pts, n, tag in polys:
            st = state(pts, n)
            if not st:
                continue
            key = self._paint_for(tag, pts, n, st == 2)
            for p in self._convex(pts, n):
                pieces = self._cut(p, n, key, tag)
                for q, uv in pieces:
                    keep = [i for i in range(len(q)) if np.linalg.norm(q[i] - q[i - 1]) > 1e-4]
                    q, uv = q[keep], uv[keep]
                    if len(q) > 2:
                        s2 = state(q, n) if len(pieces) > 1 else st
                        if not s2 and tag[-2:] in ("|x", "|z"):
                            s2 = st                             # a floor somebody laid: mostly under the furniture, but not all
                        if not s2 and n[1] > 0.9 and np.sort(q.max(axis=0) - q.min(axis=0))[1] < 0.15:
                            s2 = st                             # a sliver of floor along a wall
                        if s2:
                            self.cells.append((q, uv, key, s2, n))
        self._part_twins()
        self._sheet()
        self._shade()
        bm.free()
        return part

    def _part_twins(self):
        """Where two boxes met, the faces between them are gone, and two faces that both look the right way can run along one
        edge the same way round. tools/model_holes.py reads that as one of them being turned over, so such a pair is
        parted by 0.3 mm, which nobody can see. (Which way a face looks was settled by its closed shape before the cut.)"""
        for _ in range(6):
            edges = {}
            for i, (q, _, _, st, _) in enumerate(self.cells):
                k = [tuple(np.round(p, 4)) for p in q]
                for a, b in zip(k, k[1:] + k[:1]):
                    edges.setdefault((st, a, b), []).append(i)
            move = {c[-1] for e, c in edges.items() if len(c) > 1 and (e[0], e[2], e[1]) not in edges}
            if not move:
                return
            for i in move:
                q, uv, key, st, n = self.cells[i]
                mid = q.mean(axis=0)
                self.cells[i] = (q + (mid - q) / np.maximum(np.linalg.norm(mid - q, axis=1), 1e-6)[:, None] * 3e-4, uv, key, st, n)

    @staticmethod
    def _convex(pts, n):
        """The face itself, or its triangles if it is hollow."""
        k = len(pts)
        if k <= 3 or all(np.cross(pts[(i + 1) % k] - pts[i], pts[(i + 2) % k] - pts[(i + 1) % k]) @ n > -1e-7 for i in range(k)):
            return [pts]
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        out = []
        for t in tessellate_polygon([[Vector(p) for p in pts]]):
            q = pts[list(t)]
            c = np.cross(q[1] - q[0], q[2] - q[0]) @ n
            if abs(c) > 1e-7:
                out.append(q if c > 0 else q[::-1])
        return out

    # -- the image ------------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _pack(want, size, gap):
        """Places for pieces {key: (w, h)} on shelves, a small one in any gap left on an earlier shelf; None if they do not fit."""
        shelf, y, at = [], 0, {}
        for k, (w, h) in sorted(want.items(), key=lambda b: (-b[1][1], -b[1][0], str(b[0]))):
            spot = next((s for s in shelf if s[0] + w <= size), None)
            if spot is None:
                spot = [0, y]
                y += h + gap
                if y - gap > size or w > size:
                    return None
                shelf.append(spot)
            at[k] = (spot[0], spot[1], w, h)
            spot[0] += w + gap
        return at

    @staticmethod
    def _fits(want, size):
        """Whether op.Sheet will find room for pieces of these sizes, its gutters and all (its own first try)."""
        g, used = 2 * op.GUTTER, [0] * (size // 8)
        for w, h in sorted(((-(-(w + g) // 8), -(-(h + g) // 8)) for w, h in want), key=lambda c: (-c[1], -c[0])):
            if w > len(used):
                return False
            y, x = min((max(used[x:x + w]), x) for x in range(len(used) - w + 1))
            used[x:x + w] = [y + h] * w
            if (y + h) * 8 > size:
                return False
        return True

    def _call(self, key):
        """What a piece is, in plain words, for whoever repaints it by hand."""
        if key[0] == "@":
            k = re.split("[;|~]", key[1:])[0]
            if re.fullmatch("p[0-9]+", k):
                f = self.specs[key]["paint"]
                k = next((n for n in getattr(f, "__code__", None).co_names if n not in ("h", "self", "colours", "op", "m", "np")), "picture") if hasattr(f, "__code__") else "picture"
            word = re.match("[a-z]*[0-9]?", k.replace("_", " "))[0]
            if re.match("win[0-9.]", k):
                word = "win"
            what = CALL.get(word) or CALL.get(word.rstrip("0123456789")) or re.sub("[0-9.]+", " ", k.replace("_", " "))
            if what == "window":
                n = next(c[4] for c in self.cells if c[2] == key)
                what += " " + SIDES.get((int(round(n[0])), int(round(n[2]))), "")
            return what
        role, how = key.split("~")
        what = ROLES.get(role) or re.sub(" b$", " 2", re.sub(" c$", " 3", role.replace("_", " ")))
        mode = self.specs[key]["mode"]
        return what + {"room": " room wall", "tile": " ceiling" if how == "ceiling" else " repeats both ways", "strip": " long edge"}.get(mode, " small faces" if how == "plain" else " " + how)

    def _sheet(self):
        used = {k: self.specs[k] for k in sorted({c[2] for c in self.cells})}
        self.png = os.path.join(oc.ROOT, "art", "data", self.name + "_sheet.png")
        names, old = {}, {}
        for k in used:
            n = re.sub(" +", " ", re.sub("[^a-z0-9 ]", " ", self._call(k).lower())).strip()
            names[k] = next(m for m in [n] + ["%s %d" % (n, i) for i in range(2, 999)] if m not in names.values())
        if os.path.exists(op.layout_of(self.png)):
            with open(op.layout_of(self.png), encoding="utf-8") as f:
                old = json.load(f)
            old = {q["name"]: tuple(q["rect"][2:]) for q in old["pieces"]} if old["size"][0] == self.size else {}

        def sizes(f):
            return {k: (max(8, int(round(s["mw"] * s["px"] * f))), max(s.get("tall", 8), int(round(s["mh"] * s["px"] * f)))) for k, s in used.items()}
        steps = [1.6 * 0.98 ** i for i in range(120)]
        same = [sum(old.get(names[k]) == v for k, v in sizes(f).items()) for f in steps] if old else [0]
        first = same.index(max(same)) if max(same) > len(used) * 0.6 else 0     # as fine as last time, so nothing moves under a painting by hand
        f = next(f for f in steps[first:] if self._fits(sizes(f).values(), self.size))
        self.sheet, self.dens = op.Sheet(self.size, self.size, ss=4 if self.size < 1000 else 3, seed=self.seed), f
        for k, (w, h) in sizes(f).items():
            s = used[k]
            r = Patch(self.sheet, w, h, s["mw"], s["mh"], s["mode"] in ("tile", "room"))
            r.rng = np.random.default_rng([self.seed, sum(ord(c) * (i + 1) for i, c in enumerate(k))])
            r.px[:] = 0.5
            s["paint"](r)
            np.clip(r.px, 0, 1, out=r.px)
            r.wrap, r.name, s["piece"] = False, names[k], r            # (it repeats by being cut at its edge, not by running off the sheet)
            self.sheet.pieces.append(r)
        self.sheet.save(self.png)
        for k in used:
            used[k]["at"] = used[k]["piece"].rect

    def _uv(self, key, uv):
        s = self.specs[key]
        x, y, w, h = s["at"]
        u = x + np.clip(uv[:, 0] / s["mw"] * w, 0.5, w - 0.5)
        v = y + h - np.clip(uv[:, 1] / s["mh"] * h, 0.5, h - 0.5)
        return np.stack([u / self.size, 1 - v / self.size], axis=1)

    # -- shade in the corners ------------------------------------------------------------------------------------------------------------------
    def _shade(self, rays=56, reach=2.8):
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        verts, faces = [], []
        for q, _, _, _, _ in self.cells:
            faces.append(list(range(len(verts), len(verts) + len(q))))
            verts += [tuple(p) for p in q]
        g = len(verts)
        verts += [(-200, -0.02, -200), (-200, -0.02, 200), (200, -0.02, 200), (200, -0.02, -200)]
        faces.append([g, g + 1, g + 2, g + 3])
        tree = BVHTree.FromPolygons(verts, faces)
        ball = np.random.default_rng(3).normal(size=(rays, 3))
        ball /= np.linalg.norm(ball, axis=1)[:, None]
        self.shades, seen = [], {}
        for q, _, _, st, n in self.cells:
            mid, out = q.mean(axis=0), []
            dirs = ball + n * 1.001
            dirs /= np.linalg.norm(dirs, axis=1)[:, None]
            dirs = [Vector(d) for d in dirs]
            for p in q:
                key = (tuple(np.round(p, 2)), tuple(np.round(n, 1)), tuple(np.sign(np.round(mid - p, 2))), st)
                if key not in seen:
                    to = mid - p
                    L = np.linalg.norm(to) or 1
                    at = Vector(p + to / L * min(0.35, L * 0.4) + n * 0.03)
                    hit = 0.0
                    for d in dirs:
                        h = tree.ray_cast(at, d, reach)
                        if h[0] is not None:
                            hit += 1 - (h[3] / reach) ** 1.5
                    if st == 1:
                        a = (1 - 0.75 * hit / rays) * (0.70 + 0.30 * float(ramp(np.float32(p[1]), 0.0, 2.6)))
                    else:
                        a = 1.04 - 0.80 * hit / rays
                    a = min(1.0, max(a, 0.30))
                    seen[key] = np.array([a ** 0.90, a, a ** 1.06])
                out.append(seen[key])
            self.shades.append(np.array(out))
        walls = [(q, n, cc) for (q, _, key, st, n), cc in zip(self.cells, self.shades) if st == 1 and self.specs[key].get("wall") and key[0] != "@"]
        for i, (q, _, key, _, n) in enumerate(self.cells):      # a stain takes the shade of the wall it lies on, or its edges show
            if key.startswith("@runs"):
                self.shades[i] = np.array([self._on(p, n, walls, c) for p, c in zip(q, self.shades[i])])

    def _on(self, p, n, walls, own):
        for q, m, cc in walls:
            if m @ n < 0.99 or abs((p - q[0]) @ n) > 0.03 or (p < q.min(axis=0) - 0.03).any() or (p > q.max(axis=0) + 0.03).any():
                continue
            for a, b, c in self._fan(q, cc):
                M = np.stack([q[a], q[b], q[c]]).T
                k = np.linalg.lstsq(np.vstack([M, np.ones(3)]), np.append(p, 1.0), rcond=None)[0]
                if (k > -0.03).all():
                    return np.clip(k @ cc[[a, b, c]], 0, 1)
        return own

    # -- the model ------------------------------------------------------------------------------------------------------------------------------
    def _object(self, name, which, image):
        """The faces of one kind as a Blender object, its materials "wall" and "painted"."""
        verts, faces, uvs, cols, slots, roles = [], [], [], [], [], []
        for (q, uv, key, st, _), cc in zip(self.cells, self.shades):
            if st != which:
                continue
            wall = self.specs[key].get("wall")
            role = "wall" if wall and which == 1 else "painted"
            if role not in roles:
                roles.append(role)
            i, t = len(verts), self._uv(key, uv)
            verts += [(p[0], -p[2], p[1]) for p in q]
            if wall and which == 2:                             # the outside's paint seen from a room: its colour goes into the corners
                cc = cc * rgb(self.colours[self.tint])
            for tri in self._fan(q, cc):
                faces.append([i + k for k in tri])
                slots.append(roles.index(role))
                uvs += [t[k] for k in tri]
                cols += [cc[k] for k in tri]
        return self._mesh(name, verts, faces, uvs, cols, slots, [op.painted_material(r, image, self.colours[self.tint] if r == "wall" else None) for r in roles])

    @staticmethod
    def _fan(q, cc):
        n = len(q)
        if n == 4:
            lum = cc.sum(axis=1)
            return [(0, 1, 2), (0, 2, 3)] if abs(lum[0] - lum[2]) <= abs(lum[1] - lum[3]) else [(0, 1, 3), (1, 2, 3)]
        if n == 3:
            return [(0, 1, 2)]
        best = max(range(n), key=lambda s: min(np.linalg.norm(np.cross(q[(s + i) % n] - q[s], q[(s + i + 1) % n] - q[s])) for i in range(1, n - 1)))
        return [(best, (best + i) % n, (best + i + 1) % n) for i in range(1, n - 1)]

    @staticmethod
    def _mesh(name, verts, faces, uvs, cols, slots, mats):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([[float(c) for c in v] for v in verts], [], faces)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
        c = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        c.data.foreach_set("color_srgb", np.hstack([np.clip(np.array(cols, np.float32), 0, 1), np.ones((len(cols), 1), np.float32)]).ravel())
        mesh.color_attributes.active_color = c
        for m in mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set("material_index", slots)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def finish_painted(self, notes, start=None, rooms=None, shots=None, middle=None, cuts=()):
        self._finish()
        bpy.data.objects.remove(self.seen.obj)
        self.solid.finish()
        self.solid.obj.data.materials.clear()
        image = bpy.data.images.load(self.sheet.hand or self.png)
        outside = self._object(self.name, 1, image)
        inside = self._object("inside", 2, image) if any(c[3] == 2 for c in self.cells) else None
        rec = op.export_painted(self.name, oc.ROOT, notes)
        a, b = len(outside.data.polygons), len(inside.data.polygons) if inside else 0
        rec.update(triangles_outside=a, triangles_inside=b, surfaces_outside=len(outside.data.materials), tinted=self.tint)
        c = np.array([v.co for v in outside.data.vertices])
        lo, hi = c.min(axis=0), c.max(axis=0)
        rec["size_m"], rec["built"] = [round(float(v), 3) for v in hi - lo], time.strftime("%Y-%m-%d")
        self._record(rec)
        print("OC_BUILD %s: outside %d triangles in %d surfaces, inside %d, solid %d; %.0f px to the metre on a wall; x %.2f..%.2f z %.2f..%.2f top %.2f" % (
            self.name, a, rec["surfaces_outside"], b, rec["triangles_solid"], self.dens * 40, lo[0], hi[0], -hi[1], -lo[1], hi[2]))
        if start:
            self._walk(start, rooms or {}, list(lo), list(hi))
        self.solid.obj.hide_render = True
        self._light((outside, inside))
        mid = middle or tuple((lo + hi) / 2)
        wide = max(0.80 * math.hypot(hi[0] - lo[0], hi[1] - lo[1]), hi[2] * 1.25)
        self._photo(mid, wide, shots or (("front", 28, 12), ("back", 208, 14)), os.path.join(oc.ROOT, "art", "data"), self.name)
        look = os.environ.get("OC_LOOK")
        if look:
            self._plans(look, lo, hi, cuts)
        if a + b > 100:
            self._far(outside, mid, wide, look)
        return rec

    @staticmethod
    def _record(rec):
        with open(os.path.join(oc.ROOT, "art", "data", rec["model"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2)

    # -- pictures of it ---------------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def _light(objs):
        """Show the shade at the corners too, under a plain sun."""
        for m in {m.name: m for o in objs if o for m in o.data.materials}.values():
            t = m.node_tree
            b = t.nodes["Principled BSDF"]
            b.inputs["Specular IOR Level"].default_value = 0.1
            was = b.inputs["Base Color"].links[0].from_socket
            c, x = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeMix")
            c.layer_name = "shade"
            x.data_type, x.blend_type = "RGBA", "MULTIPLY"
            x.inputs["Factor"].default_value = 1.0
            t.links.new(was, x.inputs["A"])
            t.links.new(c.outputs["Color"], x.inputs["B"])
            t.links.new(x.outputs["Result"], b.inputs["Base Color"])
        if "PreviewSun" in bpy.data.objects:
            return
        sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = 16
        sc.view_settings.view_transform = "Standard"
        sun = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
        sun.data.energy, sun.data.angle, sun.data.color = 3.1, 0.02, (1.0, 0.94, 0.84)
        sc.collection.objects.link(sun)
        w = sc.world = bpy.data.worlds.new("Sky")
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.52, 0.66, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.95
        me = bpy.data.meshes.new("PreviewGround")
        me.from_pydata([(-60, -60, -0.01), (60, -60, -0.01), (60, 60, -0.01), (-60, 60, -0.01)], [], [(0, 1, 2, 3)])
        gm = bpy.data.materials.new("PreviewGrass")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.13, 0.17, 0.07, 1)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
        me.materials.append(gm)
        sc.collection.objects.link(bpy.data.objects.new("PreviewGround", me))

    @staticmethod
    def _photo(mid, wide, shots, folder, name, size=(800, 600)):
        if os.environ.get("OC_SKIP_PREVIEWS") == "1":
            return
        import mathutils
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = size
        cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
        cam.data.lens = 50
        sc.collection.objects.link(cam)
        sc.camera = cam
        for label, turn, lift in shots:
            a, e = math.radians(turn), math.radians(lift)
            bpy.data.objects["PreviewSun"].rotation_euler = (math.radians(48), 0, a - math.radians(50))
            cam.location = mathutils.Vector(mid) + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * wide * 1.9
            cam.rotation_euler = (mathutils.Vector(mid) - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(folder, "%s_%s.png" % (name, label))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)

    def _plans(self, folder, lo, hi, cuts):
        """From above with the top cut off, and from each of h.eyes (x, y, z, looking at x, y, z): to look at while working."""
        import mathutils
        sc = bpy.context.scene
        cam = bpy.data.objects.new("Cut", bpy.data.cameras.new("Cut"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = 900, 900
        sun = bpy.data.objects["PreviewSun"]
        sun.data.use_shadow = False
        cam.data.type, cam.data.ortho_scale = "ORTHO", max(hi[0] - lo[0], hi[1] - lo[1]) + 0.6
        for i, y in enumerate(cuts):
            cam.location = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 60.0)
            cam.rotation_euler = (0, 0, 0)
            cam.data.clip_start, cam.data.clip_end = 60.0 - y, 100.0
            sc.render.filepath = os.path.join(folder, "%s_cut%d.png" % (self.name, i))
            bpy.ops.render.render(write_still=True)
        cam.data.type, cam.data.lens, cam.data.clip_start = "PERSP", 18, 0.05
        sc.render.resolution_x, sc.render.resolution_y = 800, 500
        for i, e in enumerate(self.eyes):
            cam.location = bl(e[:3])
            cam.rotation_euler = (mathutils.Vector(bl(e[3:])) - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(folder, "%s_eye%d.png" % (self.name, i))
            bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)
        sun.data.use_shadow = True

    # -- far away ---------------------------------------------------------------------------------------------------------------------------------------
    def _far(self, outside, mid, wide, look):
        """<name>_far: the outline alone, its picture taken off the house by a ray for every pixel."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree

        def lin(c):
            return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)

        def srgb(c):
            return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
        small, S = self.sheet.small(), self.far_size
        # Sawmill Lane's far sheet is a new view of the house. Follow the same rays
        # as the paint so that each visible window keeps its number across the fade.
        lane = self.name.startswith("oxgate_sawmill_")
        if lane:
            with open(self.png.replace("_sheet.png", "_lit.json"), encoding="utf-8") as f:
                near = json.load(f)["models"][self.name]["lit"]
            numbers = np.zeros((self.size, self.size), dtype=np.int32)
            for number, (x0, y0, x1, y1) in enumerate(near["windows"], 1):
                numbers[y0:y1, x0:x1] = number
            windows = []
        colour = self.colours[self.tint] if self.tint and self.far_tint else None
        tint = lin(rgb(self.colours[self.tint])) if self.tint else np.ones(3)
        me = outside.data
        V, F = [tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
        uv, col = np.zeros(len(me.loops) * 2, np.float32), np.zeros(len(me.loops) * 4, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        me.color_attributes[0].data.foreach_get("color_srgb", col)
        uv, col = uv.reshape(-1, 3, 2), col.reshape(-1, 3, 4)[..., :3]
        wall = [me.materials[p.material_index].name == "wall" for p in me.polygons]
        tree = BVHTree.FromPolygons(V, F)

        def area(p):
            return sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) / 2 for i in range(1, len(p) - 1))
        keep = sorted(((np.array(p, float), np.array(t, float)) for p, t in self.far), key=lambda p: -area(p[0]))
        while sum(len(p) - 2 for p, _ in keep) > 100:
            keep.pop()
        up = [(p, 0 if abs(t[0]) > 0.5 else 2) for p, t in keep if abs(t[1]) < 0.5]
        for p, k in up:                                         # a wall that stops a wall's thickness short of the corner: up to it
            j = 2 - k
            for q, m in up:
                if m != j or not q[:, k].min() - 0.05 < p[0][k] < q[:, k].max() + 0.05:
                    continue
                for end in (p[:, j].min(), p[:, j].max()):
                    if 0.005 < abs(end - q[0][j]) < 0.3 and np.abs(p[:, j] - q[0][j]).max() > 0.3:     # (never a narrow wall down to nothing)
                        p[np.abs(p[:, j] - end) < 1e-4, j] = q[0][j]
        rects = []
        for p, t in keep:
            n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
            n /= np.linalg.norm(n)
            if n @ t < 0:
                p, n = p[::-1], -n
            u, v = self._axes(n)
            q = np.stack([p @ u, p @ v], axis=1)
            rects.append((p, n, u, v, q.min(axis=0), q.max(axis=0), q))
        f = 40.0
        while True:
            at = self._pack({i: (max(3, int((r[5][0] - r[4][0]) * f)), max(3, int((r[5][1] - r[4][1]) * f))) for i, r in enumerate(rects)}, S, 4)
            if at:
                break
            f *= 0.97
        img = np.full((S, S, 3), 0.4, np.float32)
        verts, faces, uvs = [], [], []
        for i, (p, n, u, v, l, h, q) in enumerate(rects):
            x, y, w, hh = at[i]
            o, back = n * (p[0] @ n), -Vector(bl(tuple(n)))
            got, miss = np.zeros((hh * 2, w * 2, 3), np.float32), np.zeros((hh * 2, w * 2), bool)
            if lane:
                hits = np.zeros(miss.shape, dtype=np.int32)
            for b in range(hh * 2):
                for a in range(w * 2):
                    s = o + u * (l[0] + (a + 0.5) / w / 2 * (h[0] - l[0])) + v * (h[1] - (b + 0.5) / hh / 2 * (h[1] - l[1])) + n * 0.45
                    hit = tree.ray_cast(Vector(bl(tuple(s))), back, 1.1)
                    if hit[0] is None or hit[1].dot(back) > -0.2:
                        miss[b, a] = True
                        continue
                    A, B, C = (np.array(V[k]) for k in F[hit[2]])
                    e0, e1, e2 = B - A, C - A, np.array(hit[0]) - A
                    d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1
                    den = d00 * d11 - d01 * d01 or 1e-9
                    k1, k2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
                    k = np.array((1 - k1 - k2, k1, k2))
                    st = k @ uv[hit[2]]
                    row = min(self.size - 1, max(0, int((1 - st[1]) * self.size)))
                    col_index = min(self.size - 1, max(0, int(st[0] * self.size)))
                    c = lin(small[row, col_index]) * lin(k @ col[hit[2]])
                    if lane:
                        hits[b, a] = numbers[row, col_index]
                    got[b, a] = (c if wall[hit[2]] else c / np.maximum(tint, 0.05)) if colour else c * tint if wall[hit[2]] else c
            if lane:
                windows.extend(far_windows(hits, x, y))
            if miss.any():
                got[miss] = np.median(got[~miss], axis=0) * 0.25 if (~miss).any() else 0.05
            got = np.clip(got, 0, 1).reshape(hh, 2, w, 2, 3).mean(axis=(1, 3))
            img[y:y + hh, x:x + w] = srgb(got)
            img[max(0, y - 2):y + hh + 2, max(0, x - 2):x + w + 2] = np.pad(img[y:y + hh, x:x + w], ((min(y, 2), min(2, S - y - hh)), (min(x, 2), min(2, S - x - w)), (0, 0)), mode="edge")
            j = len(verts)
            verts += [(c[0], -c[2], c[1]) for c in p]
            t = np.stack([(x + np.clip((q[:, 0] - l[0]) / (h[0] - l[0]) * w, 0.5, w - 0.5)) / S, 1 - (y + hh - np.clip((q[:, 1] - l[1]) / (h[1] - l[1]) * hh, 0.5, hh - 0.5)) / S], axis=1)
            for tri in self._fan(p, np.ones((len(p), 3))):
                faces.append([j + k for k in tri])
                uvs += [t[k] for k in tri]
        png = os.path.join(oc.ROOT, "art", "data", self.name + "_far_sheet.png")
        op.write_png(png, (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
        for ob in list(bpy.data.objects):
            if not ob.name.startswith("Preview"):
                bpy.data.objects.remove(ob)
        for role in ("wall", "painted"):
            if role in bpy.data.materials:
                bpy.data.materials.remove(bpy.data.materials[role])
        keep_ = [bpy.data.objects["PreviewGround"], bpy.data.objects["PreviewSun"]]
        for ob in keep_:
            bpy.context.scene.collection.objects.unlink(ob)
        name = self.name + "_far"
        if lane:
            from oc_painter_main import write_lit
            if not windows:
                raise ValueError("No windows found on " + name)
            write_lit(name, (S, S), windows)
        o = self._mesh(name, verts, faces, uvs, np.ones((len(uvs), 3)), [0] * len(faces), [op.painted_material("wall" if colour else "painted", bpy.data.images.load(png), colour)])
        rec = op.export_painted(name, oc.ROOT, "What %s is far away: its outline, one surface, a %d px image taken off the house itself. No solid shape." % (self.name, S))
        self._record(rec)
        for ob in keep_:
            bpy.context.scene.collection.objects.link(ob)
        if look:
            self._light((o,))
            self._photo(mid, wide, (("front", 28, 12), ("back", 208, 14)), look, name, (500, 375))


# ================================================================ the houses built with oc_home
class PaintedHome(Painting, Home):
    """oc_home.Home, painted. Windows are pictures on both faces of an unbroken wall (each still stops a body as before)."""

    def __init__(self, name, colours=None, hows=None, tint="siding", seed=1, size=512, far_size=256, far_tint=True):
        self.painting(hows, tint, seed, size, far_size, far_tint)
        Home.__init__(self, name, colours, lean=True)
        self.same = {}

    def b(self, x0, x1, y0, y1, z0, z1, role, solid=True, seen=True, far=False, faces=None):
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), self.mat(role), solid=solid, seen=seen,
                 faces={k: self.mat(v) for k, v in (faces or {}).items()} or None)
        if far:
            y0 = max(y0, 0.0)
            for a, b, t in (((x0, z1), (x1, z1), (0, 0, 1)), ((x0, z0), (x1, z0), (0, 0, -1)), ((x0, z0), (x0, z1), (-1, 0, 0)), ((x1, z0), (x1, z1), (1, 0, 0))):
                self.far.append(([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], t))
            self.far.append(([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)))

    def line(self, along, u0, u1, y0, y1, face, out, role, proud=0.012, sides=False):
        self.decal(along, u0, u1, y0, y1, face, out, role, proud)

    # -- walls ---------------------------------------------------------------------------------------------------------------------
    def wall(self, along, at, out, a, b, y0, y1, openings=(), skin="siding", inside="plaster", thick=0.2, casing="trim", foot=None, far=True, base=0.0, base_role=None,
             marks=(), ends=0.0, sash=None, runs=True, **_):
        """As Home.wall. foot: (role, y), another paint up to y (a foundation). marks: (u0, u1, y0, y1, role). ends: a corner board
        this wide at each end. A window's look= picks its curtains; a door's leaf stands open inside, its style= is leaf()'s kind."""
        face, gaps, turn = at + out * thick / 2, [], (0, 0, out) if along == "x" else (out, 0, 0)
        for o in openings:
            if o["kind"] == "door":
                o["sill"] = self.floor_y if o["sill"] is None else o["sill"]
                o["head"] = o["sill"] + 2.2 if o["head"] is None else o["head"]
                if o.get("hole", True):
                    gaps.append((o["mid"], o["width"], o["sill"], o["head"]))
                    d, u, v = (at - thick / 2, at + thick / 2), (o["mid"] - o["width"] / 2, o["mid"] + o["width"] / 2), (o["sill"], o["head"])
                    self.doorways.append(u + v + d if along == "x" else d + v + u)
        side = {("x", 1): "front", ("x", -1): "back", ("z", 1): "left", ("z", -1): "right"}[(along, out)]
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, gaps):
            cuts = [q0] + ([foot[1]] if foot and q0 < foot[1] < q1 else []) + [q1]
            for r0, r1 in zip(cuts, cuts[1:]):
                role = foot[0] if foot and r1 <= foot[1] + 1e-6 else skin
                c, s = (p0 + p1) / 2, p1 - p0
                self.box((c, (r0 + r1) / 2, at) if along == "x" else (at, (r0 + r1) / 2, c), (s, r1 - r0, thick) if along == "x" else (thick, r1 - r0, s),
                         self.mat(inside), solid=True, faces={side: self.mat(role)})
        if base_role:
            for p0, p1, q0, q1 in wall_pieces(a, b, y0, y0 + base, gaps):
                self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, face + out * 0.02, p1 - p0, q1 - q0, 0.04, base_role)
        for m in marks:
            self.decal(along, m[0], m[1], m[2], m[3], face, out, m[4], 0.015)
        for k in ((a, a + ends), (b - ends, b)) if ends else ():
            self.decal(along, *k, max(y0, foot[1] if foot else y0), y1, face, out, casing, 0.014)
        if far:
            low = 0.0 if y0 < 1.45 else y0                      # from far away it stands on the ground
            self.far.append(([(u, y, face) if along == "x" else (face, y, u) for u, y in ((a, low), (b, low), (b, y1), (a, y1))], turn))
        for o in openings:
            if o["kind"] == "win":
                self._win(along, at, out, thick, o, o.get("casing", casing), sash, skin if runs else None, inside, max(y0 + base, foot[1] if foot else y0))
            else:
                self._gate(along, at, out, thick, o, o.get("casing", casing))

    def _win(self, along, at, out, thick, o, casing, sash=None, skin=None, inside=None, low=0.0):
        mid, w, s, h = o["mid"], o["width"], o["sill"], o["head"]
        self.window_on(along, at + out * thick / 2, out, mid, w, s, h, casing, sash, skin, low=low, **{k: v for k, v in o.items() if k in ("lights", "hung", "bars", "look", "shutters")})
        if inside and o.get("hole", True):
            tr, wide = self.colours["trim"], w > 1.35
            pic = self.pic(1.9 if wide else 1.1, 1.3, lambda r: window_in(r, tr), "winin%d" % wide, density=40)
            self.decal(along, mid - w / 2 - 0.09, mid + w / 2 + 0.09, s - 0.08, h + 0.08, at - out * thick / 2, -out, pic, 0.014)

    def window_on(self, along, face, out, mid, w, s, h, casing="trim", sash=None, skin=None, look=None, shutters=(), ledge=True, low=0.0, **k):
        """A painted window on any flat face, with a real sill, and the runs under it on a wall the game may tint."""
        look = int(self.looks.integers(0, 35)) if look is None else look
        same = "win%.1f|%.1f|%d%d%d|%s" % (w, h - s, k.get("lights", 1), k.get("hung", True), k.get("bars", 0), casing)
        have = [q for q in self.pics if q.startswith("@" + same + "#")]
        o = dict(k, width=w, sill=s, head=h, look=look)
        frame, trim = self.colours[sash or ("sash" if "sash" in self.colours else casing)], self.colours[casing]
        if len(have) >= 2:                                      # two of a size are enough: the third is one of them again
            pic = have[look % 2]
        else:
            pic = self.pic(w + 0.26, h - s + 0.33, lambda r: window(r, o, frame, trim), "%s#%d" % (same, len(have)), density=56)
        self.decal(along, mid - w / 2 - 0.13, mid + w / 2 + 0.13, s - 0.15, h + 0.18, face, out, pic, 0.02)
        if ledge:
            self.put(along, mid, s - 0.03, face + out * 0.05, w + 0.26, 0.07, 0.1, casing)
        for e in shutters:
            c = self.colours.get("shutter", self.colours["door"])
            pic, u = self.pic(0.38, h - s + 0.1, lambda r: shutter(r, c), "shutter", density=50), mid + e * (w / 2 + 0.33)
            self.decal(along, u - 0.19, u + 0.19, s - 0.08, h + 0.06, face, out, pic, 0.03)
        how, p = self._how(skin or "")
        if skin in self.tints and how in TILES and how not in ("rubble", "stone") and s - low > 0.4:
            fn, step = TILES[how][0], (p or 0.15) if how == "siding" else TILES[how][4] or 0
            args, y1 = (p,) if p is not None else (), s - 0.06
            y0 = max(low + 0.02, y1 - 0.75)
            if step:
                y0 = math.ceil(y0 / step - 1e-6) * step

            def stain(r):
                fn(r, "wall", *args)
                r.shade(ramp(r.Y, r.mh - 0.16, r.mh), "#6f6a64", 0.6)
                for x, ln, wd in ((0.07, 0.75, 0.08), (r.mw - 0.07, 0.65, 0.07), (r.mw * 0.4, 0.45, 0.06), (r.mw * 0.7, 0.3, 0.05)):
                    r.drip(x, r.mh, ln, wd, "#7d6c58", 0.75)
            pic = self.pic(1.7 if w > 1.35 else 1.1, round(y1 - y0, 1), stain, "runs|%s" % skin, density=40, wall=True)
            self.decal(along, mid - w / 2 - 0.12, mid + w / 2 + 0.12, y0, y1, face, out, pic, 0.006)

    def door_on(self, along, face, out, mid, w, s, h, role="door", kind="panel", proud=0.02):
        """A shut door painted on a face."""
        c = self.colours[role]
        self.decal(along, mid - w / 2, mid + w / 2, s, h, face, out, self.pic(w, h - s, lambda r: leaf(r, c, kind), "leaf|%s|%s" % (role, kind), density=50), proud)

    def _gate(self, along, at, out, thick, o, casing):
        mid, w, s, h, open_ = o["mid"], o["width"], o["sill"], o["head"], o.get("hole", True)
        for f, k in ((at + out * thick / 2, out), (at - out * thick / 2, -out)) if open_ else ((at + out * thick / 2, out),):
            for e in (-1, 1):
                u = mid + e * (w / 2 + 0.06)
                self.decal(along, u - 0.06, u + 0.06, s, h + 0.13, f, k, casing, 0.022)
            self.decal(along, mid - w / 2, mid + w / 2, h, h + 0.13, f, k, casing, 0.022)
        if not open_:
            self.door_on(along, at + out * thick / 2, out, mid, w, s, h, o.get("panel", o.get("role", "door")), o.get("style", "garage" if w > 1.8 else "panel"))
            return
        self.put(along, mid, s + 0.015, at, w, 0.03, thick + 0.06, "wood")
        if o.get("leaf"):
            e, d, L, role = mid + o["leaf"] * w / 2, at - out * (thick / 2 + (w - 0.04) / 2), w - 0.06, o.get("role", "door")
            c, kind = self.colours[role], o.get("style", "glass" if o.get("pane", True) else "panel")
            pic = self.mat(self.pic(1.0, 2.1, lambda r: leaf(r, c, kind), "open|%s|%s" % (role, kind), density=48))
            self.box((e, (s + h) / 2, d) if along == "x" else (d, (s + h) / 2, e), (0.05, h - s - 0.04, L) if along == "x" else (L, h - s - 0.04, 0.05),
                     self.mat(role), faces={k: pic for k in (("left", "right") if along == "x" else ("front", "back"))})

    def inner(self, along, at, a, b, openings=(), role="plaster", thick=0.12, top=None, bottom=None, other=None):
        """A wall between two rooms: Home's, with a painted casing round each doorway."""
        y0 = self.floor_y if bottom is None else bottom
        gaps = [(o[0], o[1], y0, y0 + (o[2] if len(o) > 2 else 2.15)) for o in openings]
        faces = {"back" if along == "x" else "right": self.mat(other)} if other else None
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, top, gaps):
            c, s = (p0 + p1) / 2, p1 - p0
            self.box((c, (q0 + q1) / 2, at) if along == "x" else (at, (q0 + q1) / 2, c), (s, q1 - q0, thick) if along == "x" else (thick, q1 - q0, s), self.mat(role), solid=True, faces=faces)
        for m, w, s, hd in gaps:
            for k in (-1, 1):
                for e in (-1, 1):
                    u = m + e * (w / 2 + 0.05)
                    self.decal(along, u - 0.05, u + 0.05, s, hd + 0.1, at + k * thick / 2, k, "trim", 0.016)
                self.decal(along, m - w / 2, m + w / 2, hd, hd + 0.1, at + k * thick / 2, k, "trim", 0.016)

    def gable_end(self, along, at, out, outline, skin="siding", inside=None, thick=0.2, solid=True, windows=(), marks=(), casing="trim", far=True, sash=None, **_):
        face, back, foot = at + out * thick / 2, inside or "plaster", outline[0][1]
        outline = [(u, max(y, foot)) for u, y in outline]       # a corner under the foot would turn the wall over there
        outline = [p for i, p in enumerate(outline) if math.dist(p, outline[i - 1]) > 0.004]
        self.sheet(along, at - thick / 2, at + thick / 2, outline, "plaster", solid=solid, ends=(skin if out < 0 else back, skin if out > 0 else back))
        if far:
            self.far.append(([(u, y, face) if along == "x" else (face, y, u) for u, y in outline], (0, 0, out) if along == "x" else (out, 0, 0)))
        for o in windows:
            self._win(along, at, out, thick, dict(o, hole=bool(o.get("two"))), o.get("casing", casing), sash, skin, back if o.get("two") else None, foot)
        for m in marks:
            self.decal(along, m[0], m[1], m[2], m[3], face, out, m[4], 0.015)

    def sheet(self, along, d0, d1, outline, role, solid=False, seen=True, edges=None, ends=None):
        """Home's. A porch's roof made this way counts in the outline seen from far away."""
        Home.sheet(self, along, d0, d1, outline, role, solid, seen, edges, ends)
        if not seen or self.roofing or not str(role).startswith("roof") or abs(d1 - d0) < 1.2:
            return
        for i, (p, q) in enumerate(zip(outline, outline[1:] + outline[:1])):
            u, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.01
            over = sum((a[0] > u) != (b[0] > u) and a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) > y for a, b in zip(outline, outline[1:] + outline[:1]))
            if abs(q[0] - p[0]) > 0.6 and over % 2 == 0 and any(abs(c[1] - y) > 0.02 for c in outline):
                pts = [(p, d0), (q, d0), (q, d1), (p, d1)]
                if (edges or {}).get(i) != "soffit":
                    self.far.append(([(c[0], c[1], d) if along == "x" else (d, c[1], c[0]) for c, d in pts], (0, 1, 0)))

    def roof(self, ridge, a0, a1, tops, role="roof", thick=0.16, solid=True, under="soffit", edge="trim", ends=None, marks=(), far=True, **_):
        """As Home.roof. marks: patches on a slope, (which slope, u0, u1, v0, v1, role), u along the ridge and v up from the eave."""
        self.roofing = True
        Home.roof(self, ridge, a0, a1, tops, role, thick, solid, under, edge, ends=ends)
        self.roofing = False
        pt = (lambda a, u: (a, u[1], u[0])) if ridge == "x" else (lambda a, u: (u[0], u[1], a))
        for p, q in zip(tops, tops[1:]) if far else ():
            self.far.append(([pt(a0, p), pt(a1, p), pt(a1, q), pt(a0, q)], (0, 1, 0)))
        for i, u0, u1, v0, v1, r in marks:
            lo, hi = (tops[i], tops[i + 1]) if tops[i][1] <= tops[i + 1][1] else (tops[i + 1], tops[i])
            L = math.dist(lo, hi)
            du, dy = (hi[0] - lo[0]) / L, (hi[1] - lo[1]) / L
            n = (-dy, du) if du > 0 else (dy, -du)              # up and out of the slope
            self.quad([pt(u, (lo[0] + du * v + n[0] * 0.02, lo[1] + dy * v + n[1] * 0.02)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], r, (0, 1, 0))

    def floor(self, x0, x1, z0, z1, y, role="floor", boards=None, way=None, far=False, **_):
        self.floors.append((min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), y))
        self.quad([(x0, y + 0.012, z0), (x1, y + 0.012, z0), (x1, y + 0.012, z1), (x0, y + 0.012, z1)], role + "|" + (way or boards or "x"), (0, 1, 0), far)

    def block(self, x0, x1, z0, z1, y0, y1, skin, front=(), back=(), left=(), right=(), solid=True, foot=None, casing="trim", sash=None, **_):
        """Four painted walls round something nobody gets into. front is +z, left is +x; each a list of win()s and door()s."""
        self.b(x0, x1, y0, y1, z0, z1, skin, solid=solid)
        for along, at, out, a, b, on in (("x", z1, 1, x0, x1, front), ("x", z0, -1, x0, x1, back), ("z", x1, 1, z0, z1, left), ("z", x0, -1, z0, z1, right)):
            if on is None:
                continue
            self.far.append(([(c, y, at) if along == "x" else (at, y, c) for c, y in ((a, y0), (b, y0), (b, y1), (a, y1))], (0, 0, out) if along == "x" else (out, 0, 0)))
            if foot:
                self.decal(along, a, b, y0, foot[1], at, out, foot[0], 0.01)
            for o in on:
                if o["kind"] == "win":
                    self._win(along, at, out, 0.0, dict(o, hole=False), o.get("casing", casing), sash, skin)
                else:
                    self._gate(along, at, out, 0.0, dict(o, hole=False), o.get("casing", casing))

    def chimney(self, x, z, w, d, y0, y1, role="brick", cap="stone", pots=1):
        self.b(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, role, far=True)
        self.b(x - w / 2 - 0.05, x + w / 2 + 0.05, y1 - 0.26, y1 - 0.12, z - d / 2 - 0.05, z + d / 2 + 0.05, role, solid=False)
        self.b(x - w / 2 - 0.08, x + w / 2 + 0.08, y1, y1 + 0.1, z - d / 2 - 0.08, z + d / 2 + 0.08, cap, solid=False)
        for i in range(pots):
            o = (i - (pots - 1) / 2) * 0.35
            self.seen.lathe((x + (o if w > d else 0), -(z + (0 if w > d else o))), [(y1 + 0.05, 0.11), (y1 + 0.4, 0.09)], 6, self.mat("rust"))

    def rail(self, p, q, y, role="trim", high=0.95, gap=0.27, posts=True, solid=True, y2=None, pick=0.04):
        """Home's, its balusters 0.27 m apart or more."""
        self.lean = False
        Home.rail(self, p, q, y, role, high, max(gap, 0.27), posts, solid, y2, max(pick, 0.04))
        self.lean = True

    # -- what stands in the rooms: a box or two with a picture on the front ------------------------------------------------------------------
    def at(self, x, z, face, y=None):
        t, base = {"S": 0, "W": 1, "N": 2, "E": 3}[face], self.floor_y if y is None else y

        def place(u, v, y0, y1, su, sv, role, solid=True, front=None, top=None):
            du, dv = [(u, v), (-v, u), (-u, -v), (v, -u)][t]
            faces = {k: self.mat(f) for k, f in ((SIDE[face], front), ("top", top and top + "^" + face)) if f}
            self.box((x + du, base + (y0 + y1) / 2, z + dv), (su, y1 - y0, sv) if t % 2 == 0 else (sv, y1 - y0, su), self.mat(role), solid=solid, faces=faces or None)
        return place

    def sofa(self, x, z, face, w=1.9, role="sofa", y=None):
        p, c, n = self.at(x, z, face, y), self.colours[role], 2 if w > 1.3 else 1
        seat = self.pic(1.9 if n == 2 else 0.9, 0.62, lambda r: cushions(r, c, n), "seat|%s|%d" % (role, n), density=34)
        p(0, 0.02, 0.0, 0.42, w, 0.82, role, front=self.pic(1.9 if n == 2 else 0.9, 0.42, lambda r: sofa_front(r, c), "sofa|%s|%d" % (role, n), density=34), top=seat)
        p(0, -0.32, 0.42, 0.82, w, 0.2, role, front=seat)
        for s in (-1, 1):
            p(s * (w / 2 - 0.08), 0.05, 0.42, 0.6, 0.16, 0.76, role, False)

    def bed(self, x, z, face, w=1.5, blanket="blanket", y=None):
        p, c, two = self.at(x, z, face, y), self.colours[blanket], w > 1.2
        p(0, 0, 0.0, 0.57, w, 2.0, blanket, top=self.pic(1.5 if two else 0.95, 2.0, lambda r: bed_top(r, c), "bed|%s|%d" % (blanket, two), density=36))
        p(0, -1.02, 0.0, 1.0, w + 0.06, 0.06, "wood")

    def chair(self, x, z, face, role="wood", y=None, solid=False):
        p = self.at(x, z, face, y)
        p(0, 0, 0.0, 0.45, 0.4, 0.4, role, solid)
        p(0, -0.18, 0.45, 0.92, 0.4, 0.05, role, False)

    def table(self, x, z, sx=1.4, sz=0.85, chairs="NSEW", role="wood", y=None, seat=None):
        Home.table(self, x, z, sx, sz, chairs, role + "|-", y, (seat or role) + "|-")

    def counter(self, x, z, face, length, sink=None, stove=None, upper=(), y=None, role="cabinet"):
        p, c, t = self.at(x, z, face, y), self.colours[role], self.colours["counter"]

        def front(w, h):
            return self.pic(min(max(1, round(w / 0.5)) * 0.5, 2.0), h, lambda r: cupboards(r, c), "cup|%s" % role, density=42)
        p(0, 0, 0.0, 0.92, length, 0.62, role + "|-", front=front(length, 0.92), top=self.pic(1.6, 0.62, lambda r: plain(r, t, "wood"), "worktop", density=28))
        if sink is not None:
            p(sink, 0.02, 0.915, 0.935, 0.62, 0.42, "steel", False, top=self.pic(0.62, 0.42, sink_, "sink", density=50))
        if stove is not None:
            p(stove, 0.03, 0.0, 0.95, 0.68, 0.64, "white", False, front=self.pic(0.68, 0.95, cooker, "cooker", density=50), top=self.pic(0.68, 0.64, hob, "hob", density=42))
        for u, w in upper:
            p(u, -0.13, 1.45, 2.1, w, 0.34, role + "|-", False, front=front(w, 0.65))

    def fridge(self, x, z, face, role="white", y=None):
        c = self.colours[role]
        self.at(x, z, face, y)(0, 0, 0.0, 1.72, 0.72, 0.68, role, front=self.pic(0.72, 1.72, lambda r: fridge(r, c), "fridge|" + role, density=44))

    def shelves(self, x, z, face, w=0.9, high=1.9, role="wood", full=True, y=None):
        c = self.colours[role]
        self.at(x, z, face, y)(0, 0, 0, high, w, 0.3, role, front=self.pic(round(w * 2) / 2 or 0.5, round(high * 2) / 2, lambda r: books(r, c), "books|" + role, density=48))

    def bath(self, x, z, face, w=1.6, y=None):
        self.at(x, z, face, y)(0, 0, 0, 0.55, w, 0.74, "white", top=self.pic(1.6, 0.74, tub, "tub", density=36))

    def basin(self, x, z, face, y=None):
        p, c = self.at(x, z, face, y), self.colours["cabinet"]
        p(0, 0, 0.0, 0.86, 0.52, 0.42, "white", front=self.pic(0.5, 0.92, lambda r: cupboards(r, c), "cup1", density=42), top=self.pic(0.62, 0.42, sink_, "sink", density=50))
        p(0, -0.2, 1.25, 1.85, 0.5, 0.02, "white", False, front=self.pic(0.5, 0.6, mirror, "mirror", density=42))

    def rug(self, x0, x1, z0, z1, role="rug", y=None):
        c, y = self.colours[role], self.floor_y if y is None else y
        self.quad([(x0, y + 0.024, z0), (x1, y + 0.024, z0), (x1, y + 0.024, z1), (x0, y + 0.024, z1)],
                  self.pic(abs(x1 - x0), abs(z1 - z0), lambda r: rug(r, c), "rug|" + role, density=30), (0, 1, 0))

    def hearth_on(self, along, u0, u1, y0, y1, face, out, role="brick"):
        c = self.colours[role]
        self.decal(along, u0, u1, y0, y1, face, out, self.pic(u1 - u0, y1 - y0, lambda r: hearth(r, c), "hearth", density=44))

    def vent(self, along, u0, u1, y0, y1, face, out, role="trim"):
        c = self.colours[role]
        self.decal(along, u0, u1, y0, y1, face, out, self.pic(u1 - u0, y1 - y0, lambda r: louvre(r, c), "vent", density=50), 0.02)

    def done(self, notes, start=None, rooms=None, shots=None, middle=None, cuts=()):
        return self.finish_painted(notes, start, rooms, shots, middle, cuts)


sink_ = sink


# ================================================================ the houses built with oc_home_lane
LANE = {"wood_b": "wood", "wood": "wood", "deck_new": "deck", "sofa_b": "cloth", "quilt": "cloth", "quilt_b": "cloth", "quilt_c": "cloth", "curtain": "cloth", "rug_b": "cloth",
        "floor_b": "floor", "tile": "lino", "tin": "tin", "crate": "wood", "door_f": "wood", "door_b": "wood", "log": "wood", "beam": "wood", "slab": "concrete", "leaf": "plant", "leaf_b": "plant"}


class _Roles:
    """h.m["wood"], as the lane's scripts say it."""

    def __init__(self, home):
        self.home = home

    def __getitem__(self, role):
        return self.home.mat(role)


class PaintedLane(Painting, LaneHome):
    """oc_home_lane.Home, painted: the same words, the same solids, but a window is a picture on an unbroken wall, laps, ribs and
    battens are paint, and a piece of furniture is a box or two with a picture on its front."""

    def __init__(self, name, colours, hows=None, tint="wall", seed=1, size=1024, far_size=256, far_tint=True):
        self.painting(dict(LANE, **(hows or {})), tint, seed, size, far_size, far_tint)
        oc.reset()
        Build.__init__(self, name)
        self.colours = dict({"door": "#7a4a34", "counter": "#8a7a62", "soffit": "#b8ae98", "rust": "#8a5a3f", "white": "#ecece6", "cabinet": "#d8cfb8"}, **colours)
        self.m, self.first = _Roles(self), self.mat(self.tint or "wall")
        self.y, self.rooms, self.start, self.cuts = 0.0, [], (0.0, 13.0), None

    floor_y = property(lambda self: self.y)
    window_on, door_on, at, rug_on, hearth_on, vent, _walk = (PaintedHome.window_on, PaintedHome.door_on, PaintedHome.at, PaintedHome.rug, PaintedHome.hearth_on,
                                                              PaintedHome.vent, Home._walk)

    # -- walls --------------------------------------------------------------------------------------------------------------------------------
    def line(self, *_, **__):
        """A lap or a course: the paint has it."""

    uprights = line

    def shell(self, along, face, out, a, b, y0, y1, skin, inside, holes=(), thick=T, trim="trim", far=True, runs=True, **_):
        at, side, gaps = face - out * thick / 2, {("x", 1): "front", ("x", -1): "back", ("z", 1): "left", ("z", -1): "right"}[(along, out)], []
        for o in holes:
            if o["kind"] == "door":
                gaps.append((o["mid"], o["w"], o["y0"], o["y1"]))
                d, u, v = tuple(sorted((face, face - out * thick))), (o["mid"] - o["w"] / 2, o["mid"] + o["w"] / 2), (o["y0"], o["y1"])
                self.doorways.append(u + v + d if along == "x" else d + v + u)
        rooms = inside if isinstance(inside, list) else [(a, b, inside)]
        for s0, s1, role in rooms:
            s0, s1 = max(s0, a), min(s1, b)
            for p0, p1, q0, q1 in wall_pieces(s0, s1, y0, y1, [g for g in gaps if g[0] + g[1] / 2 > s0 and g[0] - g[1] / 2 < s1]) if s1 > s0 else ():
                faces = {side: self.mat(skin)}
                for end, k in ((abs(p0 - a) < 1e-4, "right" if along == "x" else "back"), (abs(p1 - b) < 1e-4, "left" if along == "x" else "front")):
                    if end:
                        faces[k] = self.mat(skin)
                self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, at, p1 - p0, q1 - q0, thick, role, solid=True, faces=faces)
        if far:
            low = 0.0 if y0 < 1.45 else y0
            self._see(along, face, out, [(a, low), (b, low), (b, y1), (a, y1)])
        for o in holes:
            if o["kind"] == "win":
                role = next((r for s0, s1, r in rooms if s0 <= o["mid"] <= s1), None)
                self._window(along, face, out, thick, o, o.get("frame", trim), skin if runs else None, role if role != skin else None, y0)
            else:
                self._door(along, face, out, thick, o, o.get("frame", trim))

    def _see(self, along, face, out, outline):
        self.far.append(([(u, y, face) if along == "x" else (face, y, u) for u, y in outline], (0, 0, out) if along == "x" else (out, 0, 0)))

    def _window(self, along, face, out, thick, o, trim, skin=None, inside=None, low=0.0):
        mid, w, s, t, n = o["mid"], o["w"], o["y0"], o["y1"], o.get("bars", 1)
        k = dict(lights=n + 1, bars=0) if n and w / (n + 1) > 0.5 else dict(lights=1, bars=n)
        self.window_on(along, face, out, mid, w, s, t, trim, o.get("sash"), skin, look=o.get("look"), shutters=o.get("sides", (-1, 1)) if o.get("shutters") else (),
                       low=low, hung=o.get("rail", True), **k)
        if inside:
            tr, wide = self.colours.get("trim_in", self.colours["trim"]), w > 1.35
            pic = self.pic(1.9 if wide else 1.1, 1.3, lambda r: window_in(r, tr), "winin%d" % wide, density=40)
            self.decal(along, mid - w / 2 - 0.09, mid + w / 2 + 0.09, s - 0.08, t + 0.08, face - out * thick, -out, pic, 0.014)

    def _frame(self, along, mid, w, s, h, faces, role, wide=0.1):
        """Painted boards round a doorway, on each (face, out)."""
        for f, k in faces:
            for e in (-1, 1):
                u = mid + e * (w / 2 + wide / 2)
                self.decal(along, u - wide / 2, u + wide / 2, s, h + wide, f, k, role, 0.018)
            self.decal(along, mid - w / 2, mid + w / 2, h, h + wide, f, k, role, 0.018)

    def _door(self, along, face, out, thick, o, trim):
        mid, w, s, t = o["mid"], o["w"], o["y0"], o["y1"]
        self._frame(along, mid, w, s, t, ((face, out), (face - out * thick, -out)), trim, 0.12)
        self.put(along, mid, s + 0.012, face - out * thick / 2, w, 0.024, thick + 0.06, o.get("step", trim))
        if o.get("leaf"):
            self.leaf(along, mid + o.get("hinge", 1) * (w / 2 - 0.02), face - out * thick, -out, -o.get("hinge", 1), w - 0.05, s, t - s - 0.03, o["leaf"], o.get("swing", 86), glass=o.get("lite"))

    def leaf(self, along, hinge, at, into, across, w, y0, hgt, mat, swing=86, glass=None):
        c, s = math.cos(math.radians(swing)), math.sin(math.radians(swing))
        n = (-into * s, across * c)                             # level, square to the leaf: (along the wall, off it)

        def p(r, y, q=0.0):
            u, d = hinge + across * c * r + n[0] * q, at + into * (0.03 + s * r) + n[1] * q
            return (u, y, d) if along == "x" else (d, y, u)
        n = (into * s, -across * c)
        self.beam(p(0, y0 + 0.02 + hgt / 2), p(w, y0 + 0.02 + hgt / 2), 0.045, hgt, self.mat(mat))
        colour, kind = self.colours[mat], "glass" if glass else "panel"
        pic = self.pic(1.0, 2.1, lambda r: leaf(r, colour, kind), "open|%s|%s" % (mat, kind), density=48)
        for q in (-1, 1):
            t = (n[0] * q, 0, n[1] * q) if along == "x" else (n[1] * q, 0, n[0] * q)
            self.quad([p(r, y, q * 0.027) for r, y in ((0, y0 + 0.02), (w, y0 + 0.02), (w, y0 + 0.02 + hgt), (0, y0 + 0.02 + hgt))], pic, t)

    def corner(self, x, z, sx, sz, y0, y1, mat="trim", w=0.13):
        self.decal("x", min(x, x - sx * w), max(x, x - sx * w), y0, y1, z, sz, mat, 0.016)
        self.decal("z", min(z, z - sz * w), max(z, z - sz * w), y0, y1, x, sx, mat, 0.016)

    def inner(self, along, at, a, b, y0, y1, doors=(), near="plaster", far=None, thick=IT, head=2.12, trim="trim_in"):
        far, key = far or near, "front" if along == "x" else "left"
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, [(d[0], d[1], y0, y0 + head) for d in doors]):
            self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, at, p1 - p0, q1 - q0, thick, near, solid=True, faces={key: self.mat(far)})
        for d in doors:
            self._frame(along, d[0], d[1], y0, y0 + head, ((at + thick / 2, 1), (at - thick / 2, -1)), trim)
            u, v, y = (d[0] - d[1] / 2, d[0] + d[1] / 2), (at - thick / 2 - 0.03, at + thick / 2 + 0.03), y0 + 0.016        # its threshold, over the floors' joint
            self.quad([(p, y, q) if along == "x" else (q, y, p) for p, q in ((u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1]))], "wood|-", (0, 1, 0))
            if len(d) > 2:
                self.leaf(along, d[0] + d[3] * (d[1] / 2 - 0.02), at + d[4] * thick / 2, d[4], -d[3], d[1] - 0.05, y0, head - 0.03, d[2])

    def floor(self, x0, z0, x1, z1, y, mat, way="x"):
        self.floors.append((min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), y))
        self.quad([(x0, y + 0.012, z0), (x1, y + 0.012, z0), (x1, y + 0.012, z1), (x0, y + 0.012, z1)], mat + "|" + way, (0, 1, 0))

    def deck(self, x0, z0, x1, z1, y0, y1, mat, solid=True, faces=None, far=False):
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        LaneHome.deck(self, x0, z0, x1, z1, y0, y1, mat, solid, faces)
        if faces and "top" in faces:
            self.floors.append((x0, x1, z0, z1, y1))
        if far:
            self.mass(x0, x1, y0, y1, z0, z1)

    def mass(self, x0, x1, y0, y1, z0, z1):
        """Counts in the outline seen from far away."""
        y0 = max(y0, 0.0)
        for along, face, out, a, b in (("x", z1, 1, x0, x1), ("x", z0, -1, x0, x1), ("z", x1, 1, z0, z1), ("z", x0, -1, z0, z1)):
            self._see(along, face, out, [(a, y0), (b, y0), (b, y1), (a, y1)])
        self.far.append(([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)))

    # -- roofs --------------------------------------------------------------------------------------------------------------------------------
    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None, far=None):
        """Build's. A roof's underside is its soffit, and a big one counts in the outline seen from far away."""
        Build.slab(self, outline, y0, y1, material, solid, seen, top_y, bottom_y)
        role = material.name[1:]
        if not seen or self._how(role)[0] not in METAL:
            return
        bm = self.seen.bm
        bm.faces.ensure_lookup_table()
        bm.faces[-(len(outline) + 2)].material_index = self.seen._slot(self.mat("soffit"))
        pts = [(x, y, z) for (x, z), y in zip(outline, top_y or [y1] * len(outline))]
        size = sum(np.linalg.norm(np.cross(np.subtract(pts[i], pts[0]), np.subtract(pts[i + 1], pts[0]))) / 2 for i in range(1, len(pts) - 1))
        if size > 3.0 if far is None else far:
            self.far.append((pts, (0, 1, 0)))

    def peak(self, along, face, out, lo, hi, eave_lo, eave_hi, top, top_y, base, skin, inside, holes=(), thick=T, prof=None, **_):
        """The wall under a roof's end: whole, its windows pictures on it."""
        prof = prof or [(lo, eave_lo), (top, top_y), (hi, eave_hi)]
        d0, d1 = sorted((face, face - out * thick))
        for (u0, t0), (u1, t1) in zip(prof, prof[1:]):
            q = [(u0, d0), (u1, d0), (u1, d1), (u0, d1)]
            q, ts = q if along == "x" else [(d, u) for u, d in q], [max(t, base) for t in (t0, t1, t1, t0)]
            if sum(o[0] * n[1] - n[0] * o[1] for o, n in zip(q, q[1:] + q[:1])) < 0:
                q, ts = q[::-1], ts[::-1]
            Build.slab(self, q, 0, 0, self.mat(inside), solid=True, bottom_y=[base] * 4, top_y=ts)
        outline = [(lo, base), (hi, base)] + [(u, y) for u, y in prof[::-1] if y > base + 0.01]
        self.quad([(u, y, face + out * 0.004) if along == "x" else (face + out * 0.004, y, u) for u, y in outline], skin, (0, 0, out) if along == "x" else (out, 0, 0))
        self._see(along, face, out, outline)
        for o in holes:
            self._window(along, face, out, thick, o, o.get("frame", "trim"), skin, inside if inside != skin else None, base)

    # -- what stands in the rooms: (x, z) is the middle of a piece's back ----------------------------------------------------------------------
    def rail(self, a, b, y, mat, h=0.92, post=0.07, gap=0.27, bars=0.04, solid=True, yb=None):
        LaneHome.rail(self, a, b, y, mat, h, post, max(gap, 0.27), max(bars, 0.04), solid, yb)

    def turned(self, x, z, profile, sides, mat, solid=None):
        LaneHome.turned(self, x, z, profile, min(sides, 7), mat, solid)

    def sofa(self, x, z, face, w, mat, arm=0.16):
        p, c, n = self.at(x, z, face.upper()), self.colours[mat], 2 if w > 1.3 else 1
        seat = self.pic(1.9 if n == 2 else 0.9, 0.62, lambda r: cushions(r, c, n), "seat|%s|%d" % (mat, n), density=34)
        p(0, 0.44, 0.0, 0.43, w, 0.82, mat, front=self.pic(1.9 if n == 2 else 0.9, 0.42, lambda r: sofa_front(r, c), "sofa|%s|%d" % (mat, n), density=34), top=seat)
        p(0, 0.12, 0.43, 0.84, w, 0.22, mat, front=seat)
        for s in (-1, 1):
            p(s * (w / 2 - arm / 2), 0.46, 0.43, 0.63, arm, 0.78, mat, False)

    def bed(self, x, z, face, w, cover, wood="wood", length=2.0, sheet="white"):
        p, c, two = self.at(x, z, face.upper()), self.colours[cover], w > 1.2
        p(0, length / 2 + 0.05, 0.0, 0.52, w, length, cover, top=self.pic(1.5 if two else 0.95, 2.0, lambda r: bed_top(r, c), "bed|%s|%d" % (cover, two), density=36))
        p(0, 0.025, 0.0, 1.0, w + 0.06, 0.05, wood)

    def table(self, x, z, w, d, mat="wood", h=0.76):
        """A top and two boards under it."""
        self.box((x, self.y + h - 0.03, z), (w, 0.06, d), self.mat(mat + "|-"))
        for s in (-1, 1):
            c, e = ((x + s * (w / 2 - 0.1), z), (0.06, d - 0.14)) if w >= d else ((x, z + s * (d / 2 - 0.1)), (w - 0.14, 0.06))
            self.box((c[0], self.y + h / 2 - 0.03, c[1]), (e[0], h - 0.06, e[1]), self.mat(mat + "|-"))
        self.hit((x, self.y + h / 2, z), (w, h, d))

    def chair(self, x, z, face, mat="wood"):
        p = self.at(x, z, face.upper())
        p(0, 0.21, 0.0, 0.46, 0.4, 0.4, mat + "|-")
        p(0, 0.03, 0.46, 0.94, 0.4, 0.05, mat + "|-", False)

    def _fronts(self, w, h, role):
        c = self.colours[role]
        return self.pic(min(max(1, round(w / 0.5)) * 0.5, 2.0), h, lambda r: cupboards(r, c), "cup|%s" % role, density=42)

    def counter(self, x, z, face, w, front="cabinet", top="wood", sink=None, doors=True):
        p, t = self.at(x, z, face.upper()), self.colours[top]
        p(0, 0.31, 0.0, 0.92, w, 0.62, front, front=self._fronts(w, 0.92, front) if doors else None, top=self.pic(1.6, 0.62, lambda r: plain(r, t, "wood"), "worktop|" + top, density=28))
        if sink is not None:
            p(sink, 0.32, 0.915, 0.935, 0.62, 0.42, "steel", False, top=self.pic(0.62, 0.42, sink_, "sink", density=50))
            p(sink, 0.09, 0.92, 1.14, 0.04, 0.04, "steel", False)

    def cupboard(self, x, z, face, w, front="cabinet", y=1.45, h=0.62):
        self.at(x, z, face.upper())(0, 0.17, y, y + h, w, 0.32, front, False, front=self._fronts(w, 0.65, front))

    def cooker(self, x, z, face, mat="white"):
        p, c = self.at(x, z, face.upper()), self.colours[mat]
        p(0, 0.32, 0.0, 0.93, 0.62, 0.62, mat, front=self.pic(0.68, 0.95, lambda r: cooker(r, c), "cooker|" + mat, density=50), top=self.pic(0.68, 0.64, lambda r: hob(r, c), "hob|" + mat, density=42))
        p(0, 0.04, 0.93, 1.1, 0.62, 0.06, mat, False)

    def fridge(self, x, z, face, mat="white", h=1.72):
        c = self.colours[mat]
        self.at(x, z, face.upper())(0, 0.34, 0.0, h, 0.7, 0.66, mat, front=self.pic(0.72, 1.72, lambda r: fridge(r, c), "fridge|" + mat, density=44))

    def basin(self, x, z, face, mirror=True):
        p, c, glass = self.at(x, z, face.upper()), self.colours["cabinet"], globals()["mirror"]
        p(0, 0.22, 0.0, 0.87, 0.5, 0.42, "white", front=self.pic(0.5, 0.92, lambda r: cupboards(r, c), "cup1", density=42), top=self.pic(0.62, 0.42, sink_, "sink", density=50))
        if mirror:
            p(0, 0.02, 1.2, 1.8, 0.5, 0.03, "white", False, front=self.pic(0.5, 0.6, glass, "mirror", density=42))

    def bath(self, x, z, face, length=1.6):
        self.at(x, z, face.upper())(0, 0.37, 0.0, 0.54, length, 0.72, "white", top=self.pic(1.6, 0.74, tub, "tub", density=36))

    def shelf(self, x, z, face, w, h, mat="wood", fill=("dark",), n=4):
        c, f = self.colours[mat], tuple(self.colours[k] for k in fill)
        self.at(x, z, face.upper())(0, 0.16, 0.0, h, w, 0.32, mat, front=self.pic(round(w * 2) / 2 or 0.5, round(h * 2) / 2, lambda r: stores(r, c, f, n), "stores|%s|%s" % (mat, "".join(fill)), density=46))

    def chest(self, x, z, face, w, h, d=0.48, mat="wood", drawers=3):
        c = self.colours[mat]
        self.at(x, z, face.upper())(0, d / 2 + 0.01, 0.0, h, w, d, mat + "|-", front=self.pic(1.0, 0.85, lambda r: cupboards(r, c, True), "chest|" + mat, density=44))

    def wardrobe(self, x, z, face, w=1.1, h=1.95, mat="wood"):
        c = self.colours[mat]
        self.at(x, z, face.upper())(0, 0.3, 0.0, h, w, 0.58, mat + "|-", front=self.pic(1.1, 1.9, lambda r: wardrobe(r, c), "wardrobe|" + mat, density=42))

    def telly(self, x, z, face, w=1.1, stand="wood"):
        p = self.at(x, z, face.upper())
        p(0, 0.22, 0.0, 0.48, w + 0.2, 0.4, stand + "|-", front=self._fronts(w + 0.2, 0.5, stand))
        p(0, 0.2, 0.5, 1.13, w, 0.05, "dark", False, front=self.pic(1.1, 0.62, lambda r: telly(r), "telly", density=36))

    def rug(self, x0, z0, x1, z1, mat):
        self.rug_on(min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1), mat)

    def picture(self, x, z, face, w, h, mat, y=1.55, frame="wood"):
        a, b = self.colours[frame], self.colours[mat]
        self.at(x, z, face.upper())(0, 0.015, y - h / 2 - 0.04, y + h / 2 + 0.04, w + 0.08, 0.025, frame + "|-", False, front=self.pic(w, h, lambda r: framed(r, a, b), "framed|" + mat, density=60))

    # -- the record ------------------------------------------------------------------------------------------------------------------------------
    def done(self, notes, shots=None, middle=None):
        cuts = self.cuts or sorted({round(r[2], 1) + 2.0 for r in self.rooms})[:3]
        return self.finish_painted(notes, self.start, {n: (x, y, z) for n, x, y, z in self.rooms}, shots, middle, cuts)
