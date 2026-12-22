"""The second college's painted buildings: `Hall` (walls, stairs, floors, furniture, as measured in 2026) drawn the
painted way (art/lib/oc_painter.py; art/MODELLING.md, rule 5).

A model script calls the same things as before (face, wall, box, floor, dogleg ...). What a body can touch, the
solid, comes out of those calls untouched. What is seen is worked out when the script is done:

  1. Air is let in from outside, through every open door and up every stair, on a 10 cm grid. A face no air
     reaches (the room behind a locked door, the underside of a bed, a wall's end inside another wall) is not made.
  2. Walls are flat faces cut only round their openings. A window is one face, its frame, panes and blinds painted;
     sills, lintels and coloured panels are painted on faces above and below it.
  3. Faces are dealt to two nodes: `<name>` (outside; surfaces "painted" and "glass") and `<name>_inside`
     (one surface, "inside"), each with one image of its own. "glass" is kept a role so that windows can be lit
     at night (core/blocks/night_glass.gd): one window is one pane.

    b = Painted(NAME, COLOURS, "buff_brick", indoors=[(x0, x1, z0, z1, y0, y1), ...])
    ... the building ...
    b.finish(notes, middle)
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
ROOT = os.path.dirname(ART)
sys.path.insert(0, HERE)
sys.path.insert(0, ART)
import oc_build as oc
import oc_painter as op
from oc_game import wall_pieces
from oxgate_college_main_hall import Hall

UP = np.array([0.0, 1.0, 0.0])
CELL = 0.1
COURSE = 0.10
# roofs and ground are seen from far enough off to be painted at half the pixels
FINE = {"roof": 0.5, "paving": 0.6, "hedge": 0.7, "shingle": 0.8, "asphalt": 0.6, "shop_floor": 0.6, "hangar_roof": 0.6, "metal_roof": 0.6, "deck": 0.6, "ceiling": 0.6, "lino": 0.8, "carpet": 0.7, "carpet_up": 0.7, "plaster": 0.8}


# ------------------------------------------------------------------------------------- paints: strips
# A strip repeats sideways for ever. (metres high, how v is found, painter). "world": courses keep to the height
# above the ground; "base": the strip's foot stands on the wall's foot (a skirting, a dado).
HIGH_IN = {"buff_brick": 1.4, "buff_dark": 1.4, "brick_new": 1.4}     # indoors a shorter strip does
OUTDOORS = ("roof", "paving", "hedge", "asphalt", "hangar_roof", "metal_roof")


def _brick(c, **k):
    def f(r):
        op.brick(r, c, course=COURSE, lively=0.22, **k)
    return f


def _concrete(c):
    def f(r):
        r.fill(c)
        r.mottle(2.2, 1.0, 0.10)
        r.mottle(0.3, 0.3, 0.05)
        for y in np.arange(0, r.mh, 0.6):
            r.shade(r.box(0, y, r.mw, y + 0.03), op.STAIN, 0.22)
        r.shade(r.noise(0.5, 2.0, 3) ** 2, op.STAIN, 0.35)
    return f


def _boards(c):
    return lambda r: op.siding(r, c, board=0.2, worn=0.12)


def _tiles(a, b, size=0.5, joint="#00000", worn=0.2):
    def f(r):
        r.fill(a)
        on = ((np.floor(r.X / size) + np.floor(r.Y / size)) % 2 == 0).astype(np.float32)
        r.fill(b, on)
        r.mottle(size, size, 0.05)
        r.mottle(1.6, 1.2, 0.08)
        e = np.minimum((r.X / size) % 1.0, (r.Y / size) % 1.0)
        r.shade((e < 0.05).astype(np.float32), "#4a4038", 0.35)
        r.light(r.noise(1.1, 0.7, 3) ** 3, "#fff1d0", worn)
    return f


def _speckle(c):
    def f(r):
        r.fill(c)
        r.mottle(1.4, 1.0, 0.07)
        n = r.noise(0.07, 0.07, 1)
        r.fill("#8a7a63", (n > 0.80) * 1.0, 0.3)
        r.fill("#f2ead8", (n < 0.18) * 1.0, 0.3)
        for x in np.arange(0, r.mw, 1.6):
            r.shade(r.box(x, 0, x + 0.02, r.mh), op.STAIN, 0.4)
        r.shade(r.box(0, 0, r.mw, 0.02), op.STAIN, 0.4)
    return f


def _carpet(c):
    def f(r):
        r.fill(c)
        r.mottle(0.12, 0.12, 0.09, warm=False)
        r.mottle(1.3, 0.8, 0.10)
        r.shade(r.noise(0.7, 0.5, 3) ** 3, op.STAIN, 0.4)
    return f


def _planks(c, w=0.14):
    def f(r):
        r.blocks(c, 2.4, w, 0.012, op.mix(c, "#000000", 0.55), vary=0.07, offset=0.41)
        r.mottle(0.9, 0.06, 0.12)
        r.light(r.noise(1.4, 0.7, 3) ** 3, "#ffe9c0", 0.25)
    return f


def _plaster(wall, dado):
    """An institution's wall: a dark dado to elbow height, a painted line, scuffs, a skirting, old notices' corners."""
    def f(r):
        r.fill(wall)
        r.mottle(1.6, 1.0, 0.05)
        r.fill(dado, r.box(0, 0, r.mw, 1.15))
        r.mottle(0.7, 0.35, 0.05)
        r.fill(op.mix(dado, "#000000", 0.35), r.box(0, 1.15, r.mw, 1.20))
        r.fill(op.mix(dado, "#000000", 0.6), r.box(0, 0, r.mw, 0.13))
        r.light(r.box(0, 0.11, r.mw, 0.13), "#ffffff", 0.25)
        for _ in range(int(r.mw * 0.8)):
            x, y = r.rng.uniform(0, r.mw - 0.6), r.rng.uniform(0.2, 1.0)
            r.shade(r.line(x, y, x + r.rng.uniform(0.1, 0.5), y + r.rng.uniform(-0.05, 0.05), 0.02, 0.012), "#6b5f50", 0.4)
        for _ in range(int(r.mw * 0.5)):
            x, y = r.rng.uniform(0, r.mw - 0.4), r.rng.uniform(1.4, 1.7)
            r.shade(r.box(x + 0.015, y - 0.02, x + 0.225, y + 0.28), op.SOOT, 0.35)
            r.fill(("#f6f0de", "#e6d590", "#c9d6d4")[int(r.rng.integers(3))], r.box(x, y, x + 0.21, y + 0.3))
            for k in range(4):
                r.fill("#6f675c", r.box(x + 0.03, y + 0.05 + k * 0.05, x + 0.15 + 0.03 * (k % 2), y + 0.066 + k * 0.05), 0.7)
        r.shade(op.ramp(r.Y, r.mh - 0.7, r.mh), op.SOOT, 0.30)
        r.shade((1 - op.ramp(r.Y, 0, 0.6)) * 1.0, op.SOOT, 0.22)
    return f


def _ceiling(c):
    def f(r):
        r.fill(c)
        r.mottle(1.4, 1.4, 0.04)
        e = np.minimum((r.X / 0.6) % 1.0, (r.Y / 0.6) % 1.0)
        r.shade((e < 0.05).astype(np.float32), "#6d6455", 0.35)
        r.fill("#cdb88a", (r.noise(0.8, 0.8, 3) > 0.74) * 1.0, 0.35)
    return f


def _hedge(c):
    def f(r):
        r.fill(c)
        r.mottle(0.16, 0.14, 0.42, warm=True, octaves=2)
        r.fill("#8aa04e", (r.noise(0.10, 0.08, 1) > 0.80) * 1.0, 0.5)
        r.shade((r.noise(0.2, 0.18, 2) < 0.36) * 1.0, "#1f2f1c", 0.6)
    return f


def _flagstones(c):
    def f(r):
        r.blocks(c, 0.8, 0.6, 0.025, op.mix(c, "#4a4038", 0.6), vary=0.04)
        r.mottle(1.5, 1.0, 0.10)
        r.shade(r.noise(0.6, 0.5, 3) ** 3, op.STAIN, 0.4)
    return f


def _ribs(r, pitch, deep=0.35):
    f = (r.X / pitch) % 1.0
    r.shade(np.broadcast_to(op.ramp(f, 0.55, 0.75) * (1 - op.ramp(f, 0.85, 1.0)), (r.ny, r.nx)), op.NIGHT, deep)
    r.light(np.broadcast_to(op.ramp(f, 0.0, 0.12) * (1 - op.ramp(f, 0.2, 0.4)), (r.ny, r.nx)), "#ffffff", deep * 0.6)


def _sheet(c, pitch=0.25, rust=0.5):
    """Ribbed metal: its ribs, where one sheet laps the next, the screws along the lap and the rust that starts there."""
    def f(r):
        r.fill(c)
        r.mottle(1.2, 2.0, 0.09)
        _ribs(r, pitch)
        for x in np.arange(0, r.mw, 1.0):
            r.shade(r.box(x, 0, x + 1.0, r.mh), op.SOOT, r.rng.uniform(0, 0.13))
        r.shade(r.box(0, 0.10, r.mw, 0.16), op.NIGHT, 0.5)
        r.light(r.box(0, 0.16, r.mw, 0.20), "#ffffff", 0.2)
        for x in np.arange(pitch, r.mw, pitch * 2):
            r.fill("#4d4a45", r.oval(x, 0.28, 0.022, 0.022))
            if r.rng.random() < rust:
                r.drip(x, 0.28, r.rng.uniform(0.15, 0.27), 0.05, op.RUST, 0.6)
        for _ in range(int(r.mw * rust * 0.7)):
            x, y = r.rng.uniform(0.3, r.mw - 0.3), r.rng.uniform(0.5, r.mh)
            r.drip(x, y, r.rng.uniform(0.3, 1.1), r.rng.uniform(0.05, 0.2), op.RUST, r.rng.uniform(0.2, 0.5))
    return f


def _clad(c, low):
    """A steel shed's wall from the ground: a darker skirt, dents where trucks touched it, ribs all the way up."""
    def f(r):
        r.fill(c)
        r.mottle(1.4, 2.0, 0.05)
        r.fill(low, r.box(0, 0, r.mw, 1.45))
        r.shade(r.box(0, 1.41, r.mw, 1.45), op.NIGHT, 0.5)
        r.light(r.box(0, 1.45, r.mw, 1.49), "#ffffff", 0.4)
        for _ in range(int(r.mw * 0.5)):
            x, y, w = r.rng.uniform(0.3, r.mw - 1.0), r.rng.uniform(0.3, 1.2), r.rng.uniform(0.2, 0.7)
            r.fill(op.mix(low, "#d6d2c6", 0.5), r.line(x, y, x + w, y + r.rng.uniform(-0.05, 0.05), 0.035, 0.015), 0.8)
        for _ in range(int(r.mw * 0.4)):
            r.drip(r.rng.uniform(0.1, r.mw - 0.1), 1.45, r.rng.uniform(0.3, 0.9), 0.05, op.RUST, 0.45)
        _ribs(r, 0.3)
        r.shade(1 - op.ramp(r.Y, 0, 0.5), op.SOOT, 0.45)
    return f


def _showroom(tile, stripe):
    """An old car showroom's wall, whole, from the pavement to its coping: small enamelled tiles, three stripes near the top,
    tiles cracked, lost and put back in the wrong cream."""
    def f(r):
        r.blocks(tile, 0.3, 0.2, 0.012, op.mix(tile, "#4a4038", 0.6), vary=0.02, tints=(op.rgb(tile) * 0.92, op.rgb(tile) * 1.04), chance=0.12)
        r.mottle(1.6, 1.2, 0.04)
        for y in (3.95, 4.2, 4.45):
            r.fill(stripe, r.box(0, y, r.mw, y + 0.12))
            r.light(r.box(0, y + 0.09, r.mw, y + 0.12), "#ffffff", 0.35)
            r.shade(r.box(0, y - 0.03, r.mw, y), op.SOOT, 0.6)
        for _ in range(int(r.mw * 0.5)):
            i, j = int(r.rng.integers(1, int(r.mw / 0.3) - 1)), int(r.rng.integers(0, 19))
            x, y = i * 0.3 + (0.15 if j % 2 else 0.0), j * 0.2
            r.fill(("#8d8474", "#f3ecd4", "#d8c79c")[int(r.rng.integers(3))], r.box(x, y, x + 0.29, y + 0.19), 0.85)
        for _ in range(int(r.mw * 0.6)):
            r.drip(r.rng.uniform(0.1, r.mw - 0.1), r.rng.choice([3.95, 4.9]), r.rng.uniform(0.4, 1.4), r.rng.uniform(0.04, 0.1), op.RUST, 0.35)
        r.shade(1 - op.ramp(r.Y, 0, 0.7), op.SOOT, 0.45)
    return f


def _stucco(c):
    """Painted render: the trowel's drift, a hairline crack, a patch that never matched, splash at the foot."""
    def f(r):
        op.plaster(r, c)
        for _ in range(int(r.mw * 0.12)):
            x, y, w, h = r.rng.uniform(0.3, r.mw - 2.0), r.rng.uniform(0.4, 2.2), r.rng.uniform(0.5, 1.5), r.rng.uniform(0.3, 0.8)
            r.fill(op.mix(c, "#f6ead0", 0.45), r.box(x, y, x + w, y + h, 0.04), 0.7)
        for _ in range(int(r.mw * 0.15)):
            x, y = r.rng.uniform(0.3, r.mw - 1.5), r.rng.uniform(1.6, 3.1)
            for _ in range(6):
                q, t = x + r.rng.uniform(-0.1, 0.25), y - r.rng.uniform(0.1, 0.3)
                r.shade(r.line(x, y, q, t, 0.02), op.STAIN, 0.7)
                x, y = q, t
        r.shade(1 - op.ramp(r.Y, 0, 0.55), op.STAIN, 0.6)
    return f


def _workfloor(c):
    """Concrete that trucks and lathes stand on: saw cuts, oil, a crack someone filled, tyre marks."""
    def f(r):
        r.fill(c)
        r.mottle(2.4, 1.4, 0.10)
        r.mottle(0.3, 0.3, 0.04)
        for x in np.arange(0, r.mw - 0.1, 3.0):
            r.shade(r.box(x, 0, x + 0.05, r.mh), op.NIGHT, 0.45)
        r.shade(r.box(0, 0, r.mw, 0.05), op.NIGHT, 0.45)
        for _ in range(int(r.mw * 0.55)):
            x, y, w = r.rng.uniform(0.7, r.mw - 0.7), r.rng.uniform(0.6, r.mh - 0.6), r.rng.uniform(0.12, 0.5)
            r.shade(r.oval(x, y, w, w * r.rng.uniform(0.5, 0.9), 0.35), "#2b2622", r.rng.uniform(0.3, 0.65))
        for _ in range(int(r.mw * 0.15)):
            x, y = r.rng.uniform(0.5, r.mw - 4.0), r.rng.uniform(0.4, r.mh - 0.4)
            r.shade(r.line(x, y, x + r.rng.uniform(1.5, 3.4), y + r.rng.uniform(-0.3, 0.3), 0.16, 0.06), "#2b2622", 0.3)
        for _ in range(int(r.mw * 0.12)):
            x, y = r.rng.uniform(0.5, r.mw - 2.0), r.rng.uniform(0.4, r.mh - 1.0)
            for _ in range(4):
                q, t = x + r.rng.uniform(0.2, 0.45), y + r.rng.uniform(-0.12, 0.25)
                r.fill("#b3afa4", r.line(x, y, q, t, 0.05), 0.7)
                x, y = q, t
    return f


def _asphalt(c):
    """A yard laid once and dug up since: square cuts filled with newer, darker tar, their sealed edges, cracks, oil."""
    def f(r):
        r.fill(c)
        r.mottle(2.6, 1.6, 0.11)
        r.mottle(0.12, 0.12, 0.07)
        for _ in range(int(r.mw * 0.16)):
            w, h = r.rng.uniform(1.0, 4.0), r.rng.uniform(0.8, 2.0)
            x, y = r.rng.uniform(0.2, r.mw - w - 0.2), r.rng.uniform(0.2, r.mh - h - 0.2)
            r.fill(op.mix(c, ("#1f2022", "#1f2022", "#8d8a80")[int(r.rng.integers(3))], 0.5), r.box(x, y, x + w, y + h, 0.02), 0.85)
            for e in ((x, y, x + w, y), (x, y + h, x + w, y + h), (x, y, x, y + h), (x + w, y, x + w, y + h)):
                r.fill("#232325", r.line(*e, 0.07), 0.75)
        for _ in range(int(r.mw * 0.25)):
            x, y = r.rng.uniform(0.5, r.mw - 3.0), r.rng.uniform(0.3, r.mh - 0.3)
            for _ in range(6):
                q, t = x + r.rng.uniform(0.15, 0.5), y + r.rng.uniform(-0.3, 0.3)
                r.shade(r.line(x, y, q, t, 0.035), "#1b1a1a", 0.7)
                x, y = q, t
        for _ in range(int(r.mw * 0.2)):
            x, y, w = r.rng.uniform(0.6, r.mw - 0.6), r.rng.uniform(0.5, r.mh - 0.5), r.rng.uniform(0.15, 0.45)
            r.shade(r.oval(x, y, w, w * 0.7, 0.4), "#1c1a19", 0.5)
    return f


# ------------------------------------------------------------------------------------- paints: pictures and grains
def plain(c, metres=(0.5, 0.5), wear=0.08):
    def f(r):
        r.fill(c)
        r.mottle(0.35, 0.2, wear)
        r.shade(r.noise(0.15, 0.4, 2) ** 3, op.STAIN, 0.35)
    return ("grain", *metres, f)


def wood(c, metres=(1.2, 0.6)):
    def f(r):
        r.fill(c)
        r.mottle(0.9, 0.05, 0.20, octaves=2)
        r.mottle(0.6, 0.4, 0.06)
        r.shade(r.noise(0.5, 0.4, 3) ** 3, op.STAIN, 0.35)
    return ("grain", *metres, f)


def picture(mw, mh, f):
    """Stretched to the face it is on, whole."""
    return ("picture", mw, mh, f)


def repeat(mw, mh, f):
    """A picture laid side by side along a face longer than it is."""
    return ("repeat", mw, mh, f)


def leaf(c, glass=True):
    return picture(0.95, 2.1, lambda r: op.door(r, 0.0, 0.0, 0.95, 2.1, c, glass=glass))


def flush_door(c, number=""):
    """An inside door: a flat leaf in its frame, a wired pane, a note pinned to it."""
    def f(r):
        r.fill(op.mix(c, "#efe6d2", 0.45))
        r.fill(c, r.box(0.06, 0, 0.94, 2.09))
        r.mottle(0.5, 1.2, 0.06)
        r.raised(0.06, 0, 0.94, 2.09, 0.025)
        op.pane(r, 0.38, 1.35, 0.62, 1.85)
        r.fill("#b9b4a4", r.box(0.10, 0.0, 0.90, 0.20))
        r.fill(op.BRASS_LIT, r.box(0.83, 0.98, 0.90, 1.06))
        r.fill("#efe9d8", r.box(0.14, 1.36, 0.33, 1.62), 0.95)
        r.fill("#b9503c", r.box(0.17, 1.50, 0.30, 1.59), 0.8)
        r.shade(r.box(0.06, 0, 0.94, 2.09) * op.ramp(r.Y, 1.8, 2.1), op.NIGHT, 0.4)
    return picture(1.0, 2.15, f)


def bed(blanket):
    """A made bed from above, its head at the left: pillow, sheet turned down, blanket with a fold or two."""
    def f(r):
        r.fill("#dcdad0")
        r.mottle(0.4, 0.4, 0.05)
        r.fill("#f2efe6", r.box(0.08, 0.14, 0.50, 0.80, 0.03))
        r.shade(r.box(0.46, 0.12, 0.54, 0.82, 0.02), op.SOOT, 0.35)
        r.fill(blanket, r.box(0.70, 0, 2.0, 0.94))
        r.fill("#ece8dc", r.box(0.62, 0, 0.76, 0.94))
        for a in (0.95, 1.3, 1.62):
            r.shade(r.line(a, 0.05, a + r.rng.uniform(-0.1, 0.25), 0.9, 0.05, 0.03), op.NIGHT, 0.35)
            r.light(r.line(a + 0.05, 0.05, a + 0.1, 0.9, 0.04, 0.03), "#ffffff", 0.2)
        r.fill(op.mix(blanket, "#ffffff", 0.35), r.box(1.78, 0, 1.84, 0.94), 0.7)
    return picture(2.0, 0.94, f)


def bedside(blanket, frame="#8a6238"):
    def f(r):
        r.fill(frame)
        r.mottle(0.6, 0.05, 0.12)
        r.shade(r.box(0, 0, 2.0, 0.16), op.NIGHT, 0.65)
        r.fill("#e4e0d4", r.box(0, 0.34, 2.0, 0.56))
        r.fill(blanket, r.box(0.66, 0.24, 2.0, 0.56))
        r.shade(r.box(0, 0.20, 2.0, 0.28, 0.03), op.NIGHT, 0.35)
    return picture(2.0, 0.56, f)


def wardrobe(c):
    def f(r):
        r.fill(c)
        r.mottle(0.05, 1.2, 0.14)
        for a in (0.03, 0.56):
            r.raised(a, 0.10, a + 0.51, 1.88, 0.02)
            r.fill(op.BRASS_LIT, r.box(a + (0.44 if a < 0.3 else 0.04), 0.92, a + (0.47 if a < 0.3 else 0.07), 1.06))
        r.shade(r.box(0, 0, 1.1, 0.10), op.NIGHT, 0.7)
    return picture(1.1, 1.9, f)


def lockers(c, n=4):
    """A bank of steel lockers, one dented, one with stickers."""
    def f(r):
        r.fill(op.mix(c, "#000000", 0.5))
        w = r.mw / n
        for i in range(n):
            for y0, y1 in ((0.10, 0.92), (0.95, 1.77)):
                a = i * w + 0.012
                r.fill(op.mix(c, "#ffffff", r.rng.uniform(0, 0.12)), r.box(a, y0, a + w - 0.024, y1))
                r.raised(a, y0, a + w - 0.024, y1, 0.012)
                for k in range(3):
                    r.fill("#23282a", r.box(a + w * 0.3, y1 - 0.10 - k * 0.05, a + w * 0.7, y1 - 0.08 - k * 0.05), 0.8)
                r.fill("#cfd3d0", r.box(a + w * 0.76, y0 + 0.36, a + w * 0.84, y0 + 0.48))
        r.fill("#d6a53c", r.oval(w * 1.5, 1.3, 0.07, 0.07))
        r.fill("#b9503c", r.box(w * 1.3, 0.5, w * 1.55, 0.62))
        r.shade(r.noise(0.5, 0.6, 3) ** 3, op.RUST, 0.4)
    return picture(n * 0.3, 1.8, f)


def books(frame, shades=("#7c3a31", "#39546b", "#8b7a45", "#4c6b4d", "#c9b98e", "#5b3f5c"), boards=4):
    def f(r):
        r.fill(op.mix(frame, "#000000", 0.62))
        h = r.mh / boards
        for b in range(boards):
            y = b * h + 0.05
            x = 0.05
            while x < r.mw - 0.07:
                w = r.rng.uniform(0.03, 0.07)
                if r.rng.random() > 0.07:
                    t = r.rng.uniform(0.62, 0.86) * h
                    c = op.mix(shades[int(r.rng.integers(len(shades)))], "#e9dcb8", r.rng.uniform(0, 0.25))
                    r.fill(c, r.box(x, y, x + w - 0.006, y + t))
                    r.fill("#efe2bd", r.box(x, y + t * 0.62, x + w - 0.006, y + t * 0.70), 0.6)
                x += w
            r.fill(frame, r.box(0, b * h, r.mw, b * h + 0.05))
            r.shade(r.box(0, (b + 1) * h - 0.12, r.mw, (b + 1) * h), op.NIGHT, 0.55)
        r.fill(frame, r.box(0, 0, 0.05, r.mh))
        r.fill(frame, r.box(r.mw - 0.05, 0, r.mw, r.mh))
    return repeat(1.8, 0.45 * boards, f)


def washers(n=1):
    """Front-loading machines, or a cooker, seen square on."""
    def f(r):
        r.fill("#e4e4dc")
        for i in range(n):
            a = i * 0.75
            r.raised(a + 0.01, 0.02, a + 0.74, 0.89, 0.02)
            r.fill("#b9bcb8", r.oval(a + 0.375, 0.42, 0.25, 0.25))
            r.fill("#26313a", r.oval(a + 0.375, 0.42, 0.19, 0.19))
            r.light(r.oval(a + 0.32, 0.49, 0.07, 0.05, 0.4), "#d8e8ea", 0.6)
            r.fill("#8f9698", r.box(a + 0.05, 0.76, a + 0.70, 0.85))
            r.fill("#b9503c", r.oval(a + 0.62, 0.805, 0.025, 0.025))
        r.shade(r.noise(0.4, 0.3, 3) ** 3, op.RUST, 0.35)
    return picture(0.75 * n, 0.9, f)


def cupboards(c, top="#cfc8b6"):
    def f(r):
        r.fill(c)
        r.mottle(0.7, 0.06, 0.1)
        for i in range(4):
            r.raised(i * 0.55 + 0.02, 0.10, i * 0.55 + 0.53, 0.80, 0.022)
            r.fill("#e0ddd2", r.box(i * 0.55 + 0.40, 0.66, i * 0.55 + 0.48, 0.69))
        r.fill(top, r.box(0, 0.84, 2.2, 0.9))
        r.shade(r.box(0, 0, 2.2, 0.10), op.NIGHT, 0.7)
    return picture(2.2, 0.9, f)


def worktop(c="#cfc8b6", sink=True):
    def f(r):
        r.fill(c)
        r.mottle(0.5, 0.3, 0.06)
        if sink:
            r.fill("#9aa09f", r.box(0.9, 0.12, 1.5, 0.5))
            r.fill("#5f6666", r.box(0.95, 0.16, 1.45, 0.46, 0.02))
        for x in (0.25, 1.95):
            r.fill("#3a3a3a", r.oval(x, 0.32, 0.11, 0.11))
        r.fill("#b9503c", r.oval(1.75, 0.2, 0.06, 0.06))
    return picture(2.2, 0.62, f)


def blackboard(c="#2f4a40"):
    def f(r):
        r.fill("#8a6238")
        r.fill(c, r.box(0.06, 0.08, 3.94, 1.14))
        r.mottle(1.1, 0.5, 0.18)
        r.light(r.noise(0.9, 0.3, 3) ** 2 * r.box(0.06, 0.08, 3.94, 1.14), "#dfe8dc", 0.30)
        for y in (0.94, 0.78, 0.62, 0.46):
            x = 0.25
            while x < r.rng.uniform(1.5, 2.3):
                w = r.rng.uniform(0.08, 0.3)
                r.fill("#e8ebe0", r.box(x, y, x + w, y + 0.025), 0.75)
                x += w + 0.07
        for a, b in (((2.7, 0.3), (3.6, 0.3)), ((2.7, 0.3), (2.7, 0.95)), ((2.7, 0.35), (3.1, 0.55)), ((3.1, 0.55), (3.5, 0.92))):
            r.fill("#e8ebe0", r.line(*a, *b, 0.02), 0.85)
        r.fill("#d9c47c", r.box(0.4, 0.05, 0.55, 0.08))
    return picture(4.0, 1.2, f)


def notices(c="#b98a55"):
    def f(r):
        r.fill("#6b4a2c")
        r.fill(c, r.box(0.04, 0.04, 1.76, 0.96))
        r.mottle(0.08, 0.08, 0.10)
        for k in range(13):
            x, y = 0.1 + (k % 5) * 0.33 + r.rng.uniform(-0.03, 0.05), 0.10 + (k // 5) * 0.29 + r.rng.uniform(-0.02, 0.04)
            r.fill(("#efe9d8", "#e6cf7e", "#a9c0c4", "#d98f73", "#efe9d8")[k % 5], r.box(x, y, x + 0.2, y + 0.24))
            for j in range(3):
                r.fill("#4b4640", r.box(x + 0.03, y + 0.05 + j * 0.05, x + 0.16, y + 0.065 + j * 0.05), 0.7)
            r.fill("#b9503c", r.oval(x + 0.1, y + 0.22, 0.015, 0.015))
    return picture(1.8, 1.0, f)


def pigeonholes(c="#b4bab9"):
    """Letter boxes by the porter's desk: numbered doors, one hanging open, one stuffed full."""
    def f(r):
        r.fill(op.mix(c, "#000000", 0.45))
        for i in range(12):
            for j in range(4):
                x, y = 0.03 + i * 0.245, 0.03 + j * 0.24
                r.fill(op.mix(c, "#ffffff", r.rng.uniform(0, 0.25)), r.box(x, y, x + 0.23, y + 0.22))
                r.raised(x, y, x + 0.23, y + 0.22, 0.01)
                r.fill("#23282a", r.box(x + 0.05, y + 0.15, x + 0.18, y + 0.17))
                r.fill("#d8c08a", r.box(x + 0.09, y + 0.06, x + 0.14, y + 0.09))
                if (i * 5 + j * 3) % 11 == 0:
                    r.fill("#1d2022", r.box(x + 0.01, y + 0.01, x + 0.22, y + 0.21))
                    r.fill("#efe9d8", r.box(x + 0.04, y + 0.02, x + 0.19, y + 0.13))
                    r.fill("#b9503c", r.box(x + 0.07, y + 0.08, x + 0.21, y + 0.12))
    return picture(3.0, 1.0, f)


def screen():
    """A television or a computer that is on."""
    def f(r):
        r.fill("#23282a")
        r.fill("#51717c", r.box(0.08, 0.10, 0.92, 0.92))
        r.fill("#c8a552", r.box(0.16, 0.22, 0.50, 0.52))
        r.fill("#dfe6df", r.box(0.56, 0.62, 0.84, 0.68))
        r.fill("#dfe6df", r.box(0.56, 0.50, 0.78, 0.56))
        r.light(r.poly([(0.08, 0.92), (0.42, 0.92), (0.10, 0.36), (0.08, 0.36)]), "#dff0f0", 0.3)
    return picture(1.0, 1.0, f)


def panels(c):
    """Insulated panels screwed up where glass was: joints, screws, rust under them, a tag nobody cleaned off."""
    def f(r):
        r.fill(c)
        r.mottle(1.2, 0.8, 0.06)
        for x in np.arange(0, r.mw + 0.1, 1.0):
            r.shade(r.box(x - 0.02, 0, x + 0.02, r.mh), op.SOOT, 0.7)
            for y in (0.15, 0.75, 1.35, 1.95):
                r.fill("#5d5a52", r.oval(x + 0.08, y, 0.018, 0.018))
                r.drip(x + 0.08, y, 0.22, 0.02, op.RUST, 0.5)
        r.drip(1.4, 2.1, 0.9, 0.3, op.STAIN, 0.3)
    return picture(4.0, 2.1, f)


def hangar_leaf(c):
    """One leaf of the hangar's door: ribbed steel in a frame, a row of wired panes, a wicket door, a mended corner."""
    def f(r):
        r.fill(c)
        r.mottle(1.2, 1.6, 0.08)
        _ribs(r, 0.3)
        for i in range(4):
            x = 0.3 + i * 1.38
            op.pane(r, x, 3.35, x + 1.26, 4.45, seed_x=i)
            r.fill("#4a5054", r.box(x + 0.61, 3.35, x + 0.65, 4.45) + r.box(x, 3.88, x + 1.26, 3.92))
        for x in (0.0, 1.94, 3.92, 5.86):
            r.fill(op.mix(c, "#20282c", 0.45), r.box(x, 0, x + 0.14, 5.2))
        for y in (0.0, 2.5, 5.02):
            r.fill(op.mix(c, "#20282c", 0.45), r.box(0, y, 6.0, y + 0.18))
        r.raised(2.35, 0.2, 3.25, 2.25, 0.04)
        r.fill("#d8b23a", r.box(3.08, 1.05, 3.16, 1.25))
        r.fill("#a7725a", r.box(4.3, 0.25, 5.5, 1.1), 0.85)
        r.shade(r.box(4.3, 1.06, 5.5, 1.1), op.NIGHT, 0.5)
        for _ in range(12):
            r.drip(r.rng.uniform(0.2, 5.8), r.rng.choice([3.3, 2.5, 5.0]), r.rng.uniform(0.4, 1.4), r.rng.uniform(0.05, 0.14), op.RUST, 0.5)
        r.shade(1 - op.ramp(r.Y, 0, 0.7), op.SOOT, 0.5)
    return picture(6.0, 5.2, f)


def drawers(c, n=6):
    """A mechanic's tool chest: drawers, their long pulls, stickers, one drawer not quite shut."""
    def f(r):
        r.fill(c)
        for i in range(n):
            y = 0.12 + i * 1.2 / n
            r.raised(0.05, y, 1.15, y + 1.2 / n - 0.03, 0.02)
            r.fill("#c9cbc6", r.box(0.12, y + 1.2 / n - 0.09, 1.08, y + 1.2 / n - 0.05))
        r.shade(r.box(0.05, 0.50, 1.15, 0.53), op.NIGHT, 0.8)
        r.fill("#e6d590", r.box(0.16, 0.9, 0.34, 1.02))
        r.fill("#4c7a88", r.box(0.38, 0.92, 0.50, 1.0))
        r.shade(r.noise(0.4, 0.3, 3) ** 3, op.SOOT, 0.5)
    return picture(1.2, 1.4, f)


def bins(frame, shades=("#a8362c", "#4a6da0", "#d8b23a", "#66757f", "#8e9391", "#a7725a")):
    """Steel shelves of parts: boxes, tins, coils, a gap where something was borrowed."""
    def f(r):
        r.fill(op.mix(frame, "#0c0d0e", 0.72))
        for b in range(4):
            y, x = 0.06 + b * 0.56, 0.06
            while x < 2.7:
                w, h = r.rng.uniform(0.14, 0.42), r.rng.uniform(0.18, 0.42)
                w = min(w, 2.94 - x)
                if r.rng.random() > 0.16:
                    c = op.mix(shades[int(r.rng.integers(len(shades)))], "#5d584e", r.rng.uniform(0.1, 0.55))
                    r.fill(c, r.box(x, y, x + w - 0.02, y + h))
                    r.shade(r.box(x, y, x + w - 0.02, y + h * 0.35), op.NIGHT, 0.3)
                    if r.rng.random() < 0.5:
                        r.fill("#e6dfca", r.box(x + w * 0.25, y + h * 0.5, x + w * 0.7, y + h * 0.75), 0.85)
                x += w
            r.fill(frame, r.box(0, y - 0.06, 3.0, y))
        for x in (0.0, 1.48, 2.95):
            r.fill(frame, r.box(x, 0, x + 0.05, 2.3))
    return repeat(3.0, 2.3, f)


def lathe(c):
    """A lathe's front: feed levers, the lead screw, a tray of swarf, the maker's plate, oil down its paint."""
    def f(r):
        r.fill(c)
        r.mottle(0.6, 0.3, 0.08)
        r.fill("#2a2d2c", r.box(0.75, 0.0, 1.7, 0.42))
        r.fill("#8e8a76", r.box(0.7, 0.42, 2.4, 0.50))
        r.fill("#a9adab", r.box(0.7, 0.60, 2.4, 0.64))
        r.raised(0.05, 0.05, 0.68, 0.76, 0.02)
        r.raised(1.76, 0.05, 2.36, 0.40, 0.02)
        for x, y in ((0.16, 0.62), (0.34, 0.62), (0.52, 0.62)):
            r.fill("#1d2022", r.oval(x, y, 0.05, 0.05))
            r.fill("#c9cbc6", r.line(x, y, x + 0.05, y - 0.11, 0.02))
        r.fill("#c9b25a", r.box(0.18, 0.30, 0.46, 0.42))
        r.fill("#b0b5b3", r.oval(1.25, 0.66, 0.10, 0.10))
        r.fill(c, r.oval(1.25, 0.66, 0.06, 0.06))
        for _ in range(6):
            r.drip(r.rng.uniform(0.1, 2.3), r.rng.uniform(0.4, 0.8), 0.3, 0.05, "#241f1a", 0.5)
    return picture(2.4, 0.8, f)


def head(c):
    """The box over it: speed dials, a chart, a red stop."""
    def f(r):
        r.fill(c)
        r.raised(0.02, 0.02, 0.68, 0.54, 0.02)
        for x in (0.16, 0.36):
            r.fill("#d9d6cb", r.oval(x, 0.36, 0.08, 0.08))
            r.fill("#1d2022", r.line(x, 0.36, x + 0.04, 0.42, 0.02))
        r.fill("#e6dfca", r.box(0.08, 0.10, 0.44, 0.22))
        r.fill("#b5322a", r.oval(0.57, 0.20, 0.05, 0.05))
    return picture(0.7, 0.56, f)


def chuck(c):
    """Its end: the chuck and three jaws, bright where hands keep them so."""
    def f(r):
        r.fill(c)
        r.fill("#3a3d3e", r.oval(0.3, 0.30, 0.21, 0.21))
        r.fill("#b9bdba", r.oval(0.3, 0.30, 0.19, 0.19))
        for a in (0.5, 2.6, 4.7):
            r.fill("#5d6264", r.line(0.3, 0.30, 0.3 + 0.17 * math.cos(a), 0.30 + 0.17 * math.sin(a), 0.07))
        r.fill("#17191a", r.oval(0.3, 0.30, 0.05, 0.05))
    return picture(0.6, 0.56, f)


def cutter(c):
    """The computer-driven cutter: sliding doors with a lit window, a keypad, a safety notice, one yellow stripe."""
    def f(r):
        r.fill("#c3c8c6")
        r.fill(c, r.box(0, 0, 4.4, 0.55))
        r.fill("#d8b23a", r.box(0, 0.55, 4.4, 0.62))
        op.pane(r, 1.0, 0.95, 3.2, 1.85, warm=0.6)
        r.raised(0.9, 0.7, 2.09, 1.98, 0.03)
        r.raised(2.11, 0.7, 3.3, 1.98, 0.03)
        r.fill("#1d2022", r.box(3.55, 0.9, 4.15, 1.7))
        r.fill("#79c0b4", r.box(3.62, 1.32, 4.08, 1.62))
        for i in range(12):
            r.fill("#cfd2cc", r.box(3.63 + (i % 4) * 0.115, 0.97 + (i // 4) * 0.1, 3.71 + (i % 4) * 0.115, 1.04 + (i // 4) * 0.1))
        r.fill("#e6d23a", r.box(0.3, 1.3, 0.65, 1.62))
        r.fill("#1d2022", r.poly([(0.36, 1.35), (0.59, 1.35), (0.475, 1.57)]))
        r.shade(r.noise(0.8, 0.5, 3) ** 3, op.SOOT, 0.5)
    return picture(4.4, 2.1, f)


def engine(c):
    """Bare metal: pipes, a belt, bolts, oil."""
    def f(r):
        r.fill(c)
        r.mottle(0.2, 0.2, 0.18)
        for y in (0.2, 0.5, 0.8):
            r.shade(r.box(0, y, 1.2, y + 0.04), op.NIGHT, 0.7)
        for x in (0.2, 0.45, 0.7, 0.95):
            r.fill(op.mix(c, "#c9cbc6", 0.45), r.box(x, 0.55, x + 0.12, 0.95))
            r.shade(r.box(x + 0.08, 0.55, x + 0.12, 0.95), op.NIGHT, 0.6)
        r.fill("#17191a", r.oval(0.35, 0.3, 0.2, 0.2))
        r.fill(op.mix(c, "#c9cbc6", 0.5), r.oval(0.35, 0.3, 0.15, 0.15))
        r.fill("#a7572f", r.box(0.62, 0.12, 1.1, 0.42), 0.6)
        r.shade(r.noise(0.25, 0.35, 3) ** 2, "#1b1613", 0.6)
    return picture(1.2, 1.0, f)


def frame_ends(c):
    """A stack of boards seen from the side: the gaps between them, stickers of pale wood, a stamped mark."""
    def f(r):
        r.fill(c)
        for i in range(1, 5):
            r.shade(r.box(0, i * 0.09 - 0.012, 4.0, i * 0.09 + 0.006), op.NIGHT, 0.75)
        for i in range(5):
            r.fill(op.mix(c, ("#e6cf9a", "#8a6238")[i % 2], 0.35), r.box(0, i * 0.09 + 0.006, 4.0, (i + 1) * 0.09 - 0.012), 0.5)
        for x in np.arange(0.35, 4.0, 1.0):
            r.shade(r.box(x, 0, x + 0.02, 0.45), op.NIGHT, 0.5)
        r.fill("#6d3a34", r.box(1.6, 0.13, 2.1, 0.30), 0.5)
    return picture(4.0, 0.45, f)


def gable_glass(w, y0, tops, frame, bars=6):
    """The glass end of a hall, `w` wide from y0 up to the line `tops` [(across, height), ...]: mullions, a transom, sky,
    the lamps inside, a pane replaced with a paler one."""
    high = max(t[1] for t in tops) - y0

    def f(r):
        for i in range(bars):
            for j in range(2):
                op.pane(r, w * i / bars, high * j / 2, w * (i + 1) / bars, high * (j + 1) / 2, seed_x=i * 1.7 + j, warm=0.25 * ((i + j) % 3 == 0))
        r.fill("#a9b8b4", r.box(w * 3 / bars, 0, w * 4 / bars, high / 2), 0.35)
        for i in range(bars + 1):
            r.fill(frame, r.box(w * i / bars - 0.08, 0, w * i / bars + 0.08, high))
        r.fill(frame, r.box(0, high / 2 - 0.05, w, high / 2 + 0.05) + r.box(0, 0, w, 0.16))
        for (a, p), (c, q) in zip(tops, tops[1:]):
            r.fill(frame, r.line(a, p - y0 - 0.06, c, q - y0 - 0.06, 0.2))
        r.shade(r.noise(1.5, 0.8, 3) ** 3, op.SOOT, 0.4)
    return picture(w, high, f)


def shop_pane(show=0, inside=False):
    """One tall pane of a shop's window. show: 0 a poster taped inside it, 1 a table of books behind it, 2 a hand-written card.
    inside: the same from the room, the street in it."""
    def f(r):
        if inside:
            r.fill("#8fa6b0")
            r.fill("#c2cfd2", op.ramp(r.Y, 1.2, 2.7))
            r.fill("#6d7a80", r.box(0, 0.75, 0.7, 1.55) + r.box(0.8, 0.75, 1.2, 1.35))
            r.fill("#5f625e", r.box(0, 0, 1.2, 0.75))
            r.light(r.line(0.2, 0.3, 0.9, 2.6, 0.18, 0.1), "#ffffff", 0.25)
        else:
            op.pane(r, 0, 0, 1.2, 2.7, warm=0.35, seed_x=show * 2.3)
        if show == 0:
            r.fill("#c9b98e" if not inside else "#e6dfca", r.box(0.30, 0.5, 0.78, 1.15), 0.85)
            if not inside:
                r.fill("#7c3a31", r.box(0.34, 0.86, 0.74, 1.10), 0.85)
                r.fill("#5a4030", r.box(0.38, 0.62, 0.70, 0.66) + r.box(0.38, 0.72, 0.64, 0.76), 0.8)
        elif show == 1 and not inside:
            for i in range(7):
                h = r.rng.uniform(0.18, 0.34)
                r.fill(("#7c3a31", "#39546b", "#8b7a45", "#c9b98e", "#4c6b4d")[i % 5], r.box(0.08 + i * 0.15, 0.18, 0.20 + i * 0.15, 0.18 + h), 0.75)
            r.fill("#4a3524", r.box(0.05, 0.08, 1.15, 0.18), 0.8)
        elif show == 2:
            r.fill("#f0ead6", r.box(0.62, 1.42, 1.0, 1.66), 0.95)
            if not inside:
                r.fill("#a8332b", r.box(0.67, 1.56, 0.95, 1.60) + r.box(0.67, 1.48, 0.86, 1.52), 0.9)
        r.fill("#bcc3c4", r.box(0, 0, 0.05, 2.7) + r.box(1.15, 0, 1.2, 2.7) + r.box(0, 0, 1.2, 0.06) + r.box(0, 2.62, 1.2, 2.7))
    return picture(1.2, 2.7, f)


def copier(c):
    """An office copier's front: paper drawers, the open tray, a panel, a note about jams."""
    def f(r):
        r.fill(c)
        for y in (0.10, 0.34):
            r.raised(0.08, y, 1.12, y + 0.21, 0.02)
            r.fill("#5d6264", r.box(0.45, y + 0.13, 0.75, y + 0.17))
        r.fill("#23282a", r.box(0.06, 0.62, 1.14, 0.78))
        r.fill("#f4f1e6", r.box(0.22, 0.63, 0.80, 0.68))
        r.fill("#3a3f42", r.box(0.06, 0.84, 1.14, 0.98))
        r.fill("#79c0b4", r.box(0.70, 0.86, 0.94, 0.96))
        r.fill("#e6d25a", r.box(0.18, 0.80, 0.38, 0.99))
        r.shade(r.noise(0.4, 0.3, 3) ** 3, op.SOOT, 0.4)
    return picture(1.2, 1.0, f)


def cartons(c="#b08a58"):
    """Cardboard boxes, stacked: tape, a printed arrow, a crushed corner."""
    def f(r):
        r.fill(c)
        r.mottle(0.5, 0.4, 0.09)
        for x0, x1, y0, y1 in ((0, 0.62, 0, 0.55), (0.62, 1.2, 0, 0.62), (0, 0.5, 0.55, 1.1), (0.5, 1.2, 0.62, 1.1)):
            r.fill(op.mix(c, ("#7d5c36", "#d6b888")[int(r.rng.integers(2))], 0.25), r.box(x0, y0, x1, y1))
            r.raised(x0, y0, x1, y1, 0.015)
            m = (x0 + x1) / 2
            r.fill("#d8c49a", r.box(m - 0.03, y0, m + 0.03, y1), 0.8)
            r.fill("#5a4030", r.box(x0 + 0.06, y0 + 0.08, x0 + 0.18, y0 + 0.16), 0.7)
        r.shade(r.noise(0.4, 0.3, 3) ** 3, op.STAIN, 0.5)
    return picture(1.2, 1.1, f)


def dumpster(c):
    """A lot bin's side: ribs, a fork pocket, old stencils, rust along the bottom."""
    def f(r):
        r.fill(c)
        r.mottle(0.5, 0.4, 0.10)
        for x in (0.02, 0.62, 1.22, 1.82):
            r.raised(x, 0, x + 0.07, 1.2, 0.015)
        r.fill(op.mix(c, "#101010", 0.5), r.box(0, 0.62, 1.9, 0.74))
        r.fill("#e6dfca", r.box(0.76, 0.84, 1.16, 1.06), 0.7)
        for _ in range(9):
            r.drip(r.rng.uniform(0.1, 1.8), r.rng.uniform(0.3, 1.1), r.rng.uniform(0.2, 0.6), 0.06, op.RUST, 0.6)
        r.shade(1 - op.ramp(r.Y, 0, 0.35), op.RUST, 0.7)
    return picture(1.9, 1.2, f)


def oven(c):
    """A pizza oven: two long doors, the glow behind them, flour, a peel's scorch."""
    def f(r):
        r.fill(c)
        r.mottle(0.6, 0.4, 0.06)
        for y in (0.55, 1.15):
            r.raised(0.2, y, 2.6, y + 0.48, 0.03)
            r.fill("#2a1a12", r.box(0.45, y + 0.12, 2.35, y + 0.36))
            r.light(r.box(0.45, y + 0.12, 2.35, y + 0.24) * r.noise(0.5, 0.1, 2), "#ff9a3c", 0.9)
            r.fill("#e8e8e2", r.box(0.5, y + 0.41, 2.3, y + 0.44))
        for x in (0.5, 0.9, 1.3):
            r.fill("#1d2022", r.oval(x, 1.76, 0.05, 0.05))
        r.fill("#b5322a", r.oval(2.2, 1.76, 0.03, 0.03))
        r.light(r.noise(0.5, 0.2, 3) ** 3, "#f6efe0", 0.5)
        r.shade(r.box(0.2, 1.63, 2.6, 1.7), "#1a1210", 0.6)
    return picture(2.8, 1.9, f)


def menu():
    """The board over a pizza counter: what there is and what it costs, one price changed by hand."""
    def f(r):
        r.fill("#2b2622")
        r.raised(0, 0, 4.0, 0.7, 0.03)
        for i, (word, price) in enumerate((("SLICE", "4"), ("WHOLE", "19"), ("SALAD", "7"), ("SODA", "3"))):
            x = 0.12 + i * 0.97
            r.fill(("#7a2a22", "#8b5a24")[i % 2], r.box(x, 0.08, x + 0.9, 0.62))
            r.letters(word, x + 0.36, 0.36, 0.17, "#f3e8c8", serif=False)
            r.letters(price, x + 0.66, 0.13, 0.17, "#ffd76a", serif=False)
        r.fill("#f3efe2", r.box(1.60, 0.11, 1.92, 0.32))
        r.letters("21", 1.76, 0.14, 0.15, "#a8332b", serif=False)
    return picture(4.0, 0.7, f)


def arcade():
    """An old arcade cabinet that still works: marquee, screen, sticks, a coin door."""
    def f(r):
        r.fill("#23282a")
        r.fill("#c65a28", r.box(0.05, 1.55, 0.75, 1.76))
        r.fill("#ffd76a", r.box(0.15, 1.61, 0.65, 1.70))
        r.fill("#0c0d12", r.box(0.10, 1.05, 0.70, 1.50))
        for i in range(14):
            x, y = r.rng.uniform(0.13, 0.64), r.rng.uniform(1.1, 1.45)
            r.fill(("#79c0b4", "#ffd76a", "#d65a4a")[i % 3], r.box(x, y, x + 0.03, y + 0.03))
        r.fill("#3f4b7a", r.box(0.04, 0.86, 0.76, 1.0))
        for x in (0.2, 0.42, 0.52, 0.62):
            r.fill("#d65a4a", r.oval(x, 0.93, 0.03, 0.03))
        r.fill("#7d8184", r.box(0.25, 0.2, 0.55, 0.6))
        r.fill("#17191a", r.box(0.33, 0.42, 0.36, 0.5) + r.box(0.44, 0.42, 0.47, 0.5))
        r.shade(r.noise(0.3, 0.4, 3) ** 3, op.SOOT, 0.4)
    return picture(0.8, 1.8, f)


def vent(c):
    """A louvred vent in its frame."""
    def f(r):
        r.fill(c)
        r.fill("#1f2426", r.box(0.1, 0.1, 1.2, 1.0))
        for i in range(7):
            r.fill(op.mix(c, "#000000", 0.35), r.box(0.1, 0.13 + i * 0.125, 1.2, 0.2 + i * 0.125))
    return picture(1.3, 1.1, f)


def machine(c, word="COLD"):
    """A drinks machine's lit front."""
    def f(r):
        r.fill(c)
        r.raised(0.02, 0.02, 1.08, 1.84, 0.03)
        r.fill("#efe6cc", r.box(0.10, 1.28, 0.74, 1.74))
        r.letters(word, 0.42, 1.42, 0.17, "#a8332b", serif=False)
        for i in range(5):
            r.fill(("#b9503c", "#4c7a88", "#d6a53c", "#5d7d4a", "#7a4c6c")[i], r.box(0.12 + i * 0.125, 0.86, 0.22 + i * 0.125, 1.16))
        r.fill("#23282a", r.box(0.80, 0.7, 1.0, 1.6))
        r.fill("#1d2022", r.box(0.14, 0.16, 0.74, 0.42))
        r.shade(r.noise(0.4, 0.5, 3) ** 3, op.RUST, 0.4)
    return picture(1.1, 1.86, f)


def clock(ring, face):
    """A clock's dial with its stone rim, ten to five for good."""
    def f(r):
        r.fill(ring)
        r.shade(1 - r.oval(1.0, 1.0, 0.86, 0.86), op.SOOT, 0.25)
        r.fill("#6d675b", r.oval(1.0, 1.0, 0.86, 0.86))
        r.fill(face, r.oval(1.0, 1.0, 0.83, 0.83))
        for i in range(12):
            t = math.pi * i / 6
            s0 = 0.62 if i % 3 == 0 else 0.69
            r.fill("#2a2d30", r.line(1 + s0 * math.sin(t), 1 + s0 * math.cos(t), 1 + 0.77 * math.sin(t), 1 + 0.77 * math.cos(t), 0.05 if i % 3 == 0 else 0.03))
        for t, n, w in ((2 * math.pi * 50 / 60, 0.70, 0.045), (2 * math.pi * (4 + 50 / 60) / 12, 0.44, 0.065)):
            r.fill("#1d2022", r.line(1 - 0.12 * math.sin(t), 1 - 0.12 * math.cos(t), 1 + n * math.sin(t), 1 + n * math.cos(t), w))
        r.fill("#1d2022", r.oval(1.0, 1.0, 0.05, 0.05))
        r.drip(0.8, 0.3, 0.3, 0.12, op.STAIN, 0.35)
    return picture(2.0, 2.0, f)


def prizes(c):
    """A glass case: cups, a plaque, a gap where one is out for cleaning."""
    def f(r):
        r.fill(c)
        r.fill("#2b2420", r.box(0.12, 0.35, 3.28, 2.0))
        for y in (0.42, 1.2):
            r.fill(op.mix(c, "#ffffff", 0.25), r.box(0.12, y - 0.05, 3.28, y))
            for i in range(9):
                x = 0.35 + i * 0.34
                if (i, y) == (5, 1.2):
                    continue
                g = ("#d6b04a", "#c9ccc8", "#b0743f")[(i * 2 + int(y)) % 3]
                k = 0.10 + 0.025 * ((i * 3) % 4)
                r.fill(g, r.oval(x, y + 0.24 + k, k, k * 1.1))
                r.fill(g, r.box(x - 0.02, y + 0.05, x + 0.02, y + 0.26))
                r.fill("#1d1a18", r.box(x - 0.07, y, x + 0.07, y + 0.07))
        for i in range(1, 3):
            r.fill(op.mix(c, "#000000", 0.2), r.box(i * 1.13 - 0.02, 0.35, i * 1.13 + 0.02, 2.0))
        r.light(r.poly([(0.3, 0.35), (0.9, 0.35), (1.7, 2.0), (1.1, 2.0)]), "#cfe0e2", 0.18)
    return picture(3.4, 2.2, f)


def curtain(c):
    """A stage curtain, its folds, the hem dark with years of floor."""
    def f(r):
        r.fill(c)
        r.shade((0.5 + 0.5 * np.sin(r.X * 14 + 0.7 * np.sin(r.X * 3))) * np.ones_like(r.Y), op.NIGHT, 0.5)
        r.light((np.clip(np.sin(r.X * 14 + 1.9), 0, 1) ** 4) * np.ones_like(r.Y), "#f0c0a0", 0.16)
        r.shade((1 - op.ramp(r.Y, 0.0, 0.5)) * np.ones_like(r.X), op.SOOT, 0.5)
    return picture(3.0, 2.6, f)


def cabinet(c):
    """A filing cabinet's drawers."""
    def f(r):
        r.fill(c)
        for i in range(4):
            r.raised(0.03, 0.04 + i * 0.34, 0.57, 0.35 + i * 0.34, 0.012)
            r.fill("#cfd3d0", r.box(0.22, 0.24 + i * 0.34, 0.38, 0.29 + i * 0.34))
            r.fill("#22272a", r.box(0.24, 0.15 + i * 0.34, 0.36, 0.18 + i * 0.34))
    return picture(0.6, 1.4, f)


def treads(c="#2a2d30", n=9):
    """Steel steps from above: each one's lit nosing, the dark under it, the grip worn bright in the middle."""
    def f(r):
        r.fill(c)
        g = (r.X / r.mw * n) % 1.0
        r.shade(np.broadcast_to((g < 0.35) * 1.0, (r.ny, r.nx)), "#0c0d0e", 0.75)
        r.light(np.broadcast_to((g > 0.86) * 1.0, (r.ny, r.nx)), "#dfe4e4", 0.42)
        r.light(((g > 0.4) & (((r.Y / 0.08) % 1.0) < 0.5)) * 1.0, "#cfd6d6", 0.12)
        r.light(r.oval(r.mw / 2, r.mh / 2, r.mw * 0.6, r.mh * 0.3, 0.7), "#d8dcda", 0.16)
        r.shade(r.noise(0.3, 0.3, 3) ** 2, op.RUST, 0.5)
    return picture(2.4, 1.3, f)


def bricked(c, w=1.6, h=2.0):
    """A window bricked up: the new brick a shade off, its sill left behind."""
    def f(r):
        op.brick(r, c, course=COURSE)
        e = np.minimum(np.minimum(r.X, r.mw - r.X), np.minimum(r.Y, r.mh - r.Y))
        r.shade((e < 0.05) * 1.0, op.SOOT, 0.7)
    return picture(w, h, f)


# ------------------------------------------------------------------------------------- windows
CURTAINS = ("#a4553f", "#5a7487", "#c8a552", "#7d8a5a", "#d9d2bf", "#6f4d63")


def paint_window(r, bars, rails, frame, v, kind):
    """One opening, edge to edge, frame and all. v: which of its painted lives this one is. kind: "room" (a lived-in
    room), "hall" (a public one: blinds), "shop", "stair" (bare glass)."""
    w, h = r.mw, r.mh
    lit, dark = op.mix(frame, "#ffffff", 0.4), op.mix(frame, "#000000", 0.5)
    r.fill(dark)
    r.fill(frame, r.box(0.03, 0.02, w - 0.03, h - 0.03))
    nx, ny = bars + 1, rails + 1
    pw = (w - 0.06 * (nx + 1)) / nx
    ys = [0.06, h - 0.06]
    if rails == 1:
        ys = [0.06, h * 0.62, h - 0.06]                             # the old rule: the rail a little above the middle
    elif rails > 1:
        ys = [0.06 + (h - 0.12) * i / ny for i in range(ny + 1)]
    n = v % 7
    full = r.box(0.06, 0.06, w - 0.06, h - 0.06)
    blind = (0.0, 0.32, 0.0, 0.62, 0.0, 0.18, 0.0)[n] if kind not in ("shop", "stair") else 0.0
    for i in range(nx):
        a = 0.06 + i * (pw + 0.06)
        op.pane(r, a, 0.06, a + pw, h - 0.06, min(0.9, blind + (0.12 if (i + v) % 3 == 0 and blind else 0.0)), seed_x=v * 2.3 + i * 1.7,
                warm=0.55 if n == 4 else 0.0)
    if kind == "room":
        c = CURTAINS[v % len(CURTAINS)]
        if n in (0, 2, 4, 6):                                         # curtains drawn back, folds in them
            q = w * (0.13 if n != 6 else 0.36)
            for s0, s1 in ((0.06, q), (w - q, w - 0.06)):
                m = r.box(s0, 0.06, s1, h - 0.06)
                r.fill(c, m, 0.92)
                r.shade(m * (0.5 + 0.5 * np.sin(r.X * 60)), op.NIGHT, 0.35)
        sx = w * (0.32 + 0.09 * (v % 4))                              # what stands on the sill
        if n in (0, 3):
            r.fill("#a4553f", r.box(sx, 0.06, sx + 0.15, 0.20))
            r.fill("#5d7d4a", r.oval(sx + 0.075, 0.32, 0.14, 0.15))
            r.fill("#86a05c", r.oval(sx + 0.04, 0.37, 0.07, 0.08))
        elif n in (1, 5):
            for k in range(6):
                r.fill(CURTAINS[(k + v) % 6], r.box(sx + k * 0.05, 0.06, sx + k * 0.05 + 0.043, 0.24 + 0.03 * ((k * 7) % 4)))
        elif n == 2:                                                  # a flag for a curtain, or a poster turned out
            r.fill("#b9503c", r.box(w * 0.55, h * 0.35, w * 0.86, h * 0.85))
            r.fill("#e8d9a8", r.box(w * 0.55, h * 0.52, w * 0.86, h * 0.68))
    elif kind == "hall" and n in (2, 5):
        for k in range(4):
            r.fill("#dcd6c4", r.box(w * (0.15 + 0.2 * k), h * 0.45, w * (0.15 + 0.2 * k) + 0.2, h * 0.45 + 0.28), 0.55)
    # the frame again, over what hangs behind it
    for i in range(nx + 1):
        a = i * (pw + 0.06)
        r.fill(frame, r.box(a, 0, a + 0.06, h))
        r.fill(lit, r.box(a + 0.008, 0, a + 0.026, h), 0.55)
    for y in ys:
        r.fill(frame, r.box(0, y - 0.03, w, y + 0.03))
        r.fill(lit, r.box(0, y + 0.008, w, y + 0.026), 0.6)
    r.shade((1 - op.ramp(h - r.Y, 0.03, 0.40)) * np.ones_like(r.X), op.NIGHT, 0.66)          # the reveal's shadow
    r.shade((1 - op.ramp(np.minimum(r.X, w - r.X), 0.0, 0.13)) * np.ones_like(r.Y), op.NIGHT, 0.42)
    del full


def paint_window_in(r, bars, rails, frame, v, kind):
    """The same opening from the room: pale, the frame dark against it, a sill board with dust on it."""
    w, h = r.mw, r.mh
    r.fill("#9db0b3")
    r.fill("#c5cfca", op.ramp(r.Y, h * 0.3, h) * np.ones_like(r.X), 0.8)
    r.fill("#7d8a86", (r.Y < h * (0.34 + 0.06 * np.sign(np.sin(r.X * 3 + v)))) * 1.0, 0.8)
    if v % 3 == 1:
        r.fill("#d8c9a2", r.box(0, h * 0.66, w, h))
        r.shade(r.box(0, h * 0.64, w, h * 0.67), op.NIGHT, 0.4)
    nx, ny = bars + 1, rails + 1
    f = op.mix(frame, "#000000", 0.25)
    for i in range(nx + 1):
        a = (w - 0.06) * i / nx
        r.fill(f, r.box(a, 0, a + 0.06, h))
    for i in range(ny + 1):
        y = (h - 0.06) * i / ny
        r.fill(f, r.box(0, y, w, y + 0.06))
    r.fill("#e4dcc8", r.box(0, 0, w, 0.07))
    r.shade(r.box(0, 0, w, 0.02), op.STAIN, 0.6)


def paint_under(r, wall, panel, sill, h_panel):
    """What is under a window: its sill and its runs, or a coloured panel."""
    wall(r)
    w, h = r.mw, r.mh
    if panel:
        y0, y1 = h - h_panel, h
        lo, hi = op.mix(panel, "#000000", 0.4), op.mix(panel, "#ffffff", 0.4)
        r.fill("#b4bab9", r.box(0, y0 - 0.03, w, y1))
        r.fill(panel, r.box(0.05, y0 + 0.02, w - 0.05, y1 - 0.03))
        r.raised(0.05, y0 + 0.02, w - 0.05, y1 - 0.03, 0.03, lit=hi, dark=lo)
        r.mottle(0.9, 0.3, 0.05)
        r.shade(r.box(0, y0 - 0.18, w, y0 - 0.03) * op.ramp(r.Y, y0 - 0.18, y0 - 0.03), op.SOOT, 0.55)
        for x in (0.08, w * r.rng.uniform(0.3, 0.7), w - 0.08):
            r.drip(x, y1, r.rng.uniform(0.4, h * 0.95), 0.07, op.STAIN, 0.55)
    if sill:
        r.fill(op.mix(sill, "#ffffff", 0.2), r.box(0, h - 0.13, w, h))
        r.shade(r.box(0, h - 0.13, w, h - 0.10), op.STAIN, 0.6)
        r.shade(r.box(0.03, h - 0.30, w - 0.03, h - 0.13) * op.ramp(r.Y, h - 0.30, h - 0.13), op.SOOT, 0.65)
        for x in (0.06, w - 0.07, w * r.rng.uniform(0.25, 0.75)):
            r.drip(x, h - 0.12, r.rng.uniform(0.25, h), 0.06, op.STAIN, 0.5)


def paint_head(r, wall, head):
    wall(r)
    r.fill(head)
    r.mottle(0.6, 0.2, 0.06)
    r.raised(0, 0, r.mw, r.mh, 0.03)
    for x in np.arange(r.mw / 2 - 1.5, r.mw, 0.5):
        r.shade(r.box(x, 0, x + 0.02, r.mh), op.STAIN, 0.4)
    r.shade(r.box(0, 0, r.mw, 0.04), op.SOOT, 0.5)


def paint_shutter(r, c):
    r.fill(c)
    f = (r.Y / 0.11) % 1.0
    r.shade(np.broadcast_to((f < 0.3) * 1.0, (r.ny, r.nx)), op.NIGHT, 0.45)
    r.light(np.broadcast_to((f > 0.75) * 1.0, (r.ny, r.nx)), "#ffffff", 0.22)
    r.mottle(1.2, 0.6, 0.08)
    r.shade(r.noise(0.6, 1.2, 3) ** 2, op.RUST, 0.4)


# ------------------------------------------------------------------------------------- the building
def paints(colours):
    """What each role of the college is painted with, unless a script says otherwise."""
    c = {k: v[0] for k, v in colours.items()}
    out = {}

    def strip(role, high, f, anchor="world"):
        if role in c:
            out[role] = ("strip", high, f(c[role]), anchor)
    for k in ("buff_brick", "buff_dark", "brick_new"):
        strip(k, 2.6, _brick)
    for k in ("concrete", "soffit"):
        strip(k, 1.2, _concrete)
    for k in ("boards", "boards_red"):
        strip(k, 3.2, _boards)
    strip("limestone", 1.3, lambda x: lambda r: op.stone(r, x))
    strip("roof", 3.0, lambda x: lambda r: op.tar(r))
    strip("shingle", 2.4, lambda x: lambda r: op.shingles(r, x))
    strip("hedge", 1.0, _hedge)
    strip("leaves", 1.0, _hedge)
    strip("paving", 1.8, _flagstones)
    strip("lino", 1.5, lambda x: _tiles(x, op.mix(x, "#5f6355", 0.35)))
    strip("tile_floor", 3.0, lambda x: _tiles(x, op.mix(x, "#d9c8a8", 0.5), 0.4))
    strip("terrazzo", 1.6, _speckle)
    strip("carpet", 1.5, _carpet)
    strip("carpet_up", 1.5, _carpet)
    strip("quarry", 1.5, lambda x: _tiles(x, op.mix(x, "#7d4530", 0.4), 0.3))
    strip("ceiling", 1.2, _ceiling)
    strip("hangar_roof", 3.0, lambda x: _sheet(x, 0.25, 0.7))
    strip("metal_roof", 3.0, lambda x: _sheet(x, 0.5, 0.15))
    strip("siding", 3.0, lambda x: _clad(x, c.get("siding_low", x)), "base")
    strip("deck", 1.0, lambda x: _sheet(x, 0.2, 0.05))
    strip("shop_floor", 3.0, _workfloor)
    strip("asphalt", 4.0, _asphalt)
    strip("tile_cream", 4.9, lambda x: _showroom(x, c.get("tile_green", "#3f6f5a")), "base")
    strip("stucco", 3.3, _stucco, "base")
    strip("plaster", 3.3, lambda x: _plaster(x, "#a3ae93"), "base")
    for k in ("wood", "seat", "door"):
        if k in c:
            out[k] = wood(c[k]) if k != "seat" else plain(c[k])
    if "chalkboard" in c:
        out["chalkboard"] = blackboard(c["chalkboard"])
    if "door" in c:
        out["door_out"] = leaf(c["door"])
        out["door_in"] = flush_door(c["door"])
    return out


class Painted(Hall):
    def __init__(self, name, colours, first, indoors, paint=None, seed=1, sheet=1024, px=40, inside=(1024, 1024), px_in=48, window="hall"):
        super().__init__(name, colours, first)
        self.colours = {k: v[0] for k, v in colours.items()}
        self.paint = paints(colours)
        self.known = set(self.paint)                     # (left on a box is +x, right is -x: oc_build)
        self.paint.update(paint or {})
        self.indoors, self.seed = indoors, seed
        self.sizes = {"painted": (sheet, sheet, px), "inside": (*inside, px_in)}
        self.planes, self.flats, self.stops, self.extra = [], [], [], []
        self.window_kind, self.levels, self.soffits = window, [], ()
        self.bare = first                                # a parapet's inner side, where there is no concrete
        self.breaks, self.outside = {}, set()             # {(along, face at): (cuts along it, cuts up it)}, {(along, face at)} drawn with the outside
        self.rng = np.random.default_rng(seed)
        self.steps, self.posts, self.rows = True, None, None

    def _m(self, r):
        """Any name is a role: paint is found by it when the building is finished."""
        if isinstance(r, str) and r not in self.m:
            self.m[r] = oc.mat(r, "#808080")
        return super()._m(r)

    # --- openings ----------------------------------------------------------------------------
    def face(self, along, at, out, a, b, y0, y1, material, ops=(), thick=0.35, inner="plaster"):
        opens = [o for o in ops if o[4] in ("door", "roll", "void")]
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, [o[:4] for o in opens]):
            self.on(along, at, 0.0, (p0 + p1) / 2, (q0 + q1) / 2, p1 - p0, q1 - q0, thick, self.first, solid=True, seen=False)
            self._stop(along, at, p0, p1, q0, q1, thick)
        k = dict(self.look)
        outer, room = [], []
        leaf_ = "door_out" if k["door"] == "door" else "door_out_" + k["door"]
        if leaf_ not in self.paint:
            self.paint[leaf_] = leaf(self.colours.get(k["door"], "#6a6a6a"))
        for o in ops:
            mid, w, sill, head, kind, bars, rails = o[:7]
            more = o[7] if len(o) > 7 else {}
            r = [mid - w / 2, mid + w / 2, max(sill, y0), min(head, y1)]
            if kind == "win":
                got = self._window(r, bars, rails, k, material, more)
                outer += got
                room += [(*g[:4], ("window_in", *g[4][1:])) for g in got if g[4][0] == "window"]
            elif kind in ("shut", "rolled"):
                what = ("shutter", k["door"]) if kind == "rolled" else ("role", leaf_)
                n = bars if kind == "shut" else 1
                for i in range(n):
                    q = (r[0] + w / n * i, r[0] + w / n * (i + 1), r[2], r[3])
                    outer.append((*q, what))
                    room.append((*q, what))
            else:
                outer.append((*r, None))
                room.append((*r, None))
                self._reveals(along, at, r, y0, thick, material)
                if kind == "roll":
                    self.on(along, at, out * thick / 2 + out * 0.12, mid, head + 0.12, w + 0.3, 0.42, 0.34, k["frame"])
                elif kind == "door":
                    f = 0.11
                    for q in ((r[0] - f, r[0], r[2], r[3] + f), (r[1], r[1] + f, r[2], r[3] + f), (r[0], r[1], r[3], r[3] + f)):
                        if q[0] >= a - 1e-6 and q[1] <= b + 1e-6:
                            outer.append((*q, ("role", k["frame"])))
                    leaves = bars
                    lw = w / leaves
                    for s in ((-1, 1) if leaves == 2 else (-1,)):        # leaves standing open, inwards
                        depth = lw - 0.05
                        side = {"left": leaf_, "right": leaf_} if along == "x" else {"front": leaf_, "back": leaf_}
                        self.on(along, at, -out * (thick / 2 + depth / 2 - 0.05), mid + s * (w / 2 - 0.03), sill + (head - sill) / 2 - 0.02, 0.05, head - sill - 0.06, depth, "door", faces=side)
        self.planes.append((along, at + out * thick / 2, out, a, b, y0, y1, material, outer))
        self.planes.append((along, at - out * thick / 2, -out, a, b, y0, y1, inner or material, room))
        self._caps(along, at, a, b, y0, y1, thick, material)

    def _window(self, r, bars, rails, k, material, more):
        """A window's faces: the opening (cut into lights if it is a long or a tall one), its head, its sill or panel."""
        x0, x1, y0, y1 = r
        nx, ny = bars + 1, rails + 1
        cx = max(1, round((x1 - x0) / 2.6)) if x1 - x0 > 3.6 else 1
        cy = max(1, round((y1 - y0) / 2.6)) if y1 - y0 > 3.6 else 1
        cx, cy = min(cx, nx), min(cy, ny)
        out = []
        xs, ys = [round(nx * i / cx) for i in range(cx + 1)], [round(ny * i / cy) for i in range(cy + 1)]
        for i in range(cx):
            for j in range(cy):
                out.append((x0 + (x1 - x0) * xs[i] / nx, x0 + (x1 - x0) * xs[i + 1] / nx, y0 + (y1 - y0) * ys[j] / ny, y0 + (y1 - y0) * ys[j + 1] / ny,
                            ("window", xs[i + 1] - xs[i] - 1, ys[j + 1] - ys[j] - 1, k["frame"], more.get("kind", self.window_kind))))
        panel = more.get("panel")
        if panel or k["sill"]:
            low = y0 - (panel[1] if panel else 0.0) - more.get("runs", 0.45)
            e = 0.0 if panel else 0.08
            out.append((x0 - e, x1 + e, low, y0, ("under", material, panel[0] if panel else None, None if panel else k["sill"], panel[1] if panel else 0.0)))
        if k["head"]:
            out.append((x0 - 0.1, x1 + 0.1, y1, y1 + 0.23, ("head", material, k["head"])))
        return out

    def pane(self, along, at, s, x0, x1, y0, y1, bars=1, rails=1, frame="iron", kind=None):
        """A window on its own, laid on whatever is behind it: a picture of glass, no wall."""
        self.planes.append((along, at, s, x0, x1, y0, y1, frame, [(x0, x1, y0, y1, ("window", bars, rails, frame, kind or self.window_kind))]))

    def _stop(self, along, at, p0, p1, q0, q1, thick):
        t = thick / 2
        self.stops.append((p0, p1, q0, q1, at - t, at + t) if along == "x" else (at - t, at + t, q0, q1, p0, p1))

    def _reveals(self, along, at, r, y0, thick, material):
        t = thick / 2
        for u, s in ((r[0], 1), (r[1], -1)):
            self.planes.append(("z" if along == "x" else "x", u, s, at - t, at + t, r[2], r[3], material, []))
        self.flats.append((along, at, r[0], r[1], r[3], -1, thick, material))
        if r[2] > y0 + 0.02:
            self.flats.append((along, at, r[0], r[1], r[2], 1, thick, material))

    def floor(self, x0, x1, z0, z1, y, material, *a, **k):
        if material != "roof":
            self.levels.append((x0, x1, z0, z1, y))
        super().floor(x0, x1, z0, z1, y, material, *a, **k)

    def _caps(self, along, at, a, b, y0, y1, thick, material):
        t = thick / 2
        for u, s in ((a, -1), (b, 1)):
            self.planes.append(("z" if along == "x" else "x", u, s, at - t, at + t, y0, y1, material, []))
        self.flats.append((along, at, a, b, y1, 1, thick, material))
        self.flats.append((along, at, a, b, y0, -1, thick, material))

    def wall(self, along, at, a, b, top, material, gaps=(), thick=0.15, bottom=0.0, solid=True):
        """gaps: (middle, width, sill, head), or with "shut" after them for a closed door painted on the wall (its own
        solid leaf is the script's to add, with seen=False)."""
        for p0, p1, q0, q1 in wall_pieces(a, b, bottom, top, [g[:4] for g in gaps]):
            if solid:
                self.on(along, at, 0.0, (p0 + p1) / 2, (q0 + q1) / 2, p1 - p0, q1 - q0, thick, self.first, solid=True, seen=False)
            self._stop(along, at, p0, p1, q0, q1, thick)
        rects = []
        for g in gaps:
            r = [max(a, g[0] - g[1] / 2), min(b, g[0] + g[1] / 2), max(g[2], bottom), min(g[3], top)]
            if r[1] - r[0] < 0.02:
                continue
            if len(g) > 4:
                self._stop(along, at, r[0], r[1], r[2], r[3], thick)
                rects.append((*r, ("role", "door_in")))
            else:
                rects.append((*r, None))
                self._reveals(along, at, r, bottom, thick, material)
        heads = [r[3] for r in rects if r[3] < top - 0.02]                     # one line over all the doors: a long strip above it
        if heads:
            h = max(set(heads), key=heads.count)
            rects = [q for r in rects for q in (((*r[:3], h, r[4]), (r[0], r[1], h, r[3], r[4])) if r[4] is None and r[2] < h - 0.05 and r[3] > h + 0.05 else (r,))]
        for s in (1, -1):
            self.planes.append((along, at + s * thick / 2, s, a, b, bottom, top, material, rects))
        self._caps(along, at, a, b, bottom, top, thick, material)

    # --- cheaper furniture, the same solids ----------------------------------------------------
    def table(self, x, z, sx, sz, y, top="wood", leg="iron", high=0.74):
        edge = ("left", "right", "front", "back") if self.rows else ("left", "right") if sx >= sz else ("front", "back")
        self.box((x, y + high - 0.03, z), (sx, 0.06, sz), top, faces={k: "none" for k in edge})        # (its short edges are not drawn)
        if self.rows:                                                           # a row in a classroom: one long panel under it
            h0, h1 = y + 0.1, y + high
            for t in (-1, 1):
                if sx >= sz:
                    self.quad([(x - sx * 0.47, h0, z + t * 0.02), (x + sx * 0.47, h0, z + t * 0.02), (x + sx * 0.47, h1, z + t * 0.02), (x - sx * 0.47, h1, z + t * 0.02)], leg, (0, 0, t), y)
                else:
                    self.quad([(x + t * 0.02, h0, z - sz * 0.47), (x + t * 0.02, h0, z + sz * 0.47), (x + t * 0.02, h1, z + sz * 0.47), (x + t * 0.02, h1, z - sz * 0.47)], leg, (t, 0, 0), y)
            self.hit((x, y + high / 2, z), (sx, high, sz))
            return
        for s in (-1, 1):                                                       # each end's legs are one thin panel
            h0, h1 = y, y + high - 0.06
            for t in (-1, 1):
                if sx >= sz:
                    u, w = x + s * (sx / 2 - 0.12) + t * 0.02, sz * 0.4
                    self.quad([(u, h0, z - w), (u, h0, z + w), (u, h1, z + w), (u, h1, z - w)], leg, (t, 0, 0), y)
                else:
                    u, w = z + s * (sz / 2 - 0.12) + t * 0.02, sx * 0.4
                    self.quad([(x - w, h0, u), (x + w, h0, u), (x + w, h1, u), (x - w, h1, u)], leg, (0, 0, t), y)
        self.hit((x, y + high / 2, z), (sx, high, sz))

    def chair(self, x, z, y, facing, seat="wood"):
        s = 1 if facing[0] == "+" else -1
        ahead = {"+x": "right", "-x": "left", "+z": "front", "-z": "back"}[facing]      # (the side under the desk is not drawn)
        self.box((x, y + 0.23, z), (0.42, 0.46, 0.42), seat, faces={ahead: "none"})
        for t in (1, -1):                                                        # its back is a thin panel
            if facing[1] == "x":
                u = x - s * 0.19 + t * 0.015
                self.quad([(u, y + 0.46, z - 0.21), (u, y + 0.46, z + 0.21), (u, y + 0.87, z + 0.21), (u, y + 0.87, z - 0.21)], seat, (t, 0, 0), y)
            else:
                u = z - s * 0.19 + t * 0.015
                self.quad([(x - 0.21, y + 0.46, u), (x + 0.21, y + 0.46, u), (x + 0.21, y + 0.87, u), (x - 0.21, y + 0.87, u)], seat, (0, 0, t), y)

    def classroom(self, x0, x1, z0, z1, y, facing, rows, cols, top="wood", seat="seat", board="chalkboard"):
        """Hall's own, less what is under a desk or behind a board."""
        self.rows = {"+x": "right", "-x": "left", "+z": "front", "-z": "back"}[facing]
        super().classroom(x0, x1, z0, z1, y, facing, rows, cols, top, seat, board)
        self.rows = None

    def clock(self, c, r, depth, along="x", sides=16, rim="limestone"):
        """A dial `depth` thick, its face looking along +z (along x) or -x (along z): one picture and a rim."""
        t = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
        at = (lambda u, y, d: (c[0] + u, c[1] + y, c[2] + d)) if along == "x" else (lambda u, y, d: (c[0] - d, c[1] + y, c[2] + u))
        out = np.array((0, 0, 1.0) if along == "x" else (-1.0, 0, 0))
        ring = [(r * math.cos(a), r * math.sin(a)) for a in t]
        self.quad([at(u, y, depth) for u, y in ring], "clock", out)
        for (u, y), (w, q) in zip(ring, ring[1:] + ring[:1]):
            self.quad([at(u, y, 0), at(u, y, depth), at(w, q, depth), at(w, q, 0)], rim, np.array(at(u + w, y + q, 0)) - np.array(at(0, 0, 0)))

    def shelf(self, x, z, sx, sz, high, y, frame, goods=(), boards=3, front="books"):
        self.box((x, y + high / 2, z), (sx, high, sz), frame, solid=True,
                 faces={"front": front, "back": front} if sx >= sz else {"left": front, "right": front})

    def quad(self, pts, role, out, foot=0.0):
        """One flat face given by its corners in order, turned to look towards `out`."""
        p = np.array(pts, float)
        n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))
        self.extra.append((p if np.dot(n, out) > 0 else p[::-1], role, foot))

    def bar(self, a, b, width, height, material):
        """A thin bar (a rail, a post, a hoop) as three long faces, no ends."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.cross(d, UP)
        side = np.array([1.0, 0.0, 0.0]) if np.linalg.norm(side) < 1e-3 else side / np.linalg.norm(side)
        up = np.cross(side, d)
        off = [side * width * 0.55 + up * height * 0.4, -side * width * 0.55 + up * height * 0.4, -up * height * 0.6]
        for p, q in ((0, 1), (1, 2), (2, 0)):
            self.quad([a + off[p], b + off[p], b + off[q], a + off[q]], material, off[p] + off[q])

    def box(self, c, s, material, solid=False, seen=True, faces=None):
        if self.posts is not None and s[0] == 0.05 and s[1] == 0.95 and s[2] == 0.05:      # a stair's posts: every other one
            self.posts += 1
            if self.posts % 2 == 0:
                return
        if self.rows and s[1] == 0.46 and not faces:
            faces = {self.rows: "none"}
        thin = sorted(range(3), key=lambda i: s[i])
        if seen and not faces and s[thin[1]] <= 0.17 and s[thin[2]] > 0.3:
            i = thin[2]
            a, b = list(c), list(c)
            a[i], b[i] = c[i] - s[i] / 2, c[i] + s[i] / 2
            w, h = (s[0], s[2]) if i == 1 else (s[2 if i == 0 else 0], s[1])
            self.bar(a, b, w, h, material)
            seen = False
            if not solid:
                return
        super().box(c, s, material, solid=solid, seen=seen, faces=faces)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        if seen and max(width, height) <= 0.085:
            self.bar(a, b, width, height, material)
            seen = False
            if not solid:
                return
        super().beam(a, b, width, height, material, solid=solid, seen=seen)

    def flight(self, axis, lo, hi, start, sign, y0, y1, material, run=None, ground=False, riser=0.17):
        if ground:
            keep, self.steps = self.steps, False
            end = self.flight(axis, lo, hi, start, sign, y0, y1, material, run)
            self.steps = keep
            run = run or (y1 - y0) * 1.5
            at = (lambda u, y, c: (u, y, c)) if axis == "x" else (lambda u, y, c: (c, y, u))
            n = max(2, round((y1 - y0) / riser))
            line = [(start, y0 - 0.1)]
            for i in range(n):
                u0, u1, ya, yb = start + sign * run * i / n, start + sign * run * (i + 1) / n, y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                line += [(u0, yb), (u1, yb)]
                self.quad([at(u0, ya - (0.1 if i == 0 else 0), lo), at(u0, ya - (0.1 if i == 0 else 0), hi), at(u0, yb, hi), at(u0, yb, lo)], material, at(-sign, 0, 0))
                self.quad([at(u0, yb, lo), at(u0, yb, hi), at(u1, yb, hi), at(u1, yb, lo)], material, UP)
            for c, s in ((lo, -1), (hi, 1)):
                self.quad([at(u, y, c) for u, y in line + [(end, y0 - 0.1)]], material, at(0, 0, s))
            return end
        run = run or (y1 - y0) * 1.5                                           # the solid ramp, as Hall has it
        end = start + sign * run
        pts = [(start, lo), (start, hi), (end, hi), (end, lo)]
        self.slab(pts if axis == "x" else [(c, u) for u, c in pts], y0, y1, self.first, solid=True, seen=False,
                  top_y=[y0, y0, y1, y1], bottom_y=[y0 - 0.25, y0 - 0.25, y1 - 0.25, y1 - 0.25])
        if not self.steps:
            return end
        at = (lambda u, y, c: (u, y, c)) if axis == "x" else (lambda u, y, c: (c, y, u))
        n = max(2, round((y1 - y0) / max(riser, 0.235)))
        rise = (y1 - y0) / n
        for i in range(n):                                                     # treads and risers between two closed strings
            u0, u1 = start + sign * run * i / n, start + sign * run * (i + 1) / n
            y = y0 + rise * (i + 1)
            self.quad([at(u0, y - rise, lo), at(u0, y - rise, hi), at(u0, y, hi), at(u0, y, lo)], material, at(-sign, 0, 0))
            self.quad([at(u0, y, lo), at(u0, y, hi), at(u1, y, hi), at(u1, y, lo)], material, UP)
        for c, s in ((lo, -1), (hi, 1)):
            e = end + sign * 0.004                                             # a hair into the landing, so the two never share an edge
            self.quad([at(start, y0 - 0.2, c), at(e, y1 - 0.2, c), at(e, y1, c), at(end - sign * run / n, y1, c), at(start, y0 + rise, c)], material, at(0, 0, s))
        self.quad([at(start, y0 - 0.2, lo), at(start, y0 - 0.2, hi), at(end, y1 - 0.2, hi), at(end, y1 - 0.2, lo)], "ceiling", -UP)
        return end

    def dogleg(self, *a, steps=True, **k):
        self.steps = steps
        self.posts = 0
        out = super().dogleg(*a, **k)
        self.posts = None
        self.steps = True
        return out

    def fire_flight(self, lo, hi, z0, z1, y0, y1, material):
        """A steel flight along x from lo to hi, z0..z1 across: the ramp a body climbs, its treads painted on it."""
        q = lambda o: [(lo, y0 + o, z1), (hi, y1 + o, z1), (hi, y1 + o, z0), (lo, y0 + o, z0)]
        self.quad(q(0.0), "treads", UP)
        self.quad(q(-0.16), material, -UP)
        for z, s in ((z0, -1), (z1, 1)):
            self.quad([(lo, y0 - 0.16, z), (hi, y1 - 0.16, z), (hi, y1, z), (lo, y0, z)], material, (0, 0, s))

    def rail(self, a, b, y, material="iron", solid=True, high=1.0, gap=1.4, y1=None):
        super().rail(a, b, y, material, solid, high, max(gap, 2.6), y1)

    def bike_rack(self, x, z, n, along="x", y=0.0, material="iron"):
        for i in range(n):
            o = (i - (n - 1) / 2) * 0.75
            p, d = ((x + o, z), (0.0, 0.35)) if along == "x" else ((x, z + o), (0.35, 0.0))
            for s in (-1, 1):
                self.beam((p[0] + s * d[0], y, p[1] + s * d[1]), (p[0] + s * d[0], y + 0.8, p[1] + s * d[1]), 0.05, 0.05, material)
            self.beam((p[0] - d[0], y + 0.8, p[1] - d[1]), (p[0] + d[0], y + 0.8, p[1] + d[1]), 0.05, 0.05, material)
        w = n * 0.75
        self.hit((x, y + 0.4, z), (w, 0.8, 0.75) if along == "x" else (0.75, 0.8, w))

    # --- finishing -----------------------------------------------------------------------------
    def finish(self, notes, middle, shots=(("front", 28, 16), ("back", 208, 18)), zoom=1.0):
        import finish_painted
        finish_painted.run(self, notes, middle, shots, zoom)
