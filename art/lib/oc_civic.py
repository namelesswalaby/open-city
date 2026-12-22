"""What Oxgate's painted civic buildings share, on top of oc_trade: brick and limestone, windows, doorway reveals,
open counters, post-and-rail work and the far copy's plain boxes."""
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

LIME, LIME_DARK, JOINT = "#d3cab6", "#a89f8d", "#8d8473"
BRICK, MORTAR = "#9a4a35", "#b9a48c"
BRONZE = "#3b3228"


def brickwork(r, colour=BRICK):
    op.brick(r, colour, course=0.16, length=0.48, mortar=MORTAR)
    r.mottle(5.0, 3.0, 0.09)


def limestone(r, w=1.4, h=0.6, colour=LIME):
    r.fill(colour)
    r.blocks(colour, w, h, 0.03, JOINT, vary=0.045, tints=("#c8bea8", "#ddd5c2"), chance=0.3, lip=0.06)
    r.mottle(2.5, 2.0, 0.06)


def grime(r, runs=8, high=2.0, amount=0.4):
    r.shade((1 - op.ramp(r.Y, 0.0, high)) * (0.35 + 0.65 * r.noise(1.0, 0.7)), "#54483a", amount)
    for _ in range(runs):
        r.drip(float(r.rng.uniform(0.05, 0.95) * r.mw), r.mh, float(r.rng.uniform(1.0, 4.0)), float(r.rng.uniform(0.2, 0.6)), "#4a4038", 0.3)


def band(r, y0, y1, colour=LIME, x0=0.0, x1=None):
    """A stone course or coping lying across a wall, its shadow under it."""
    x1 = r.mw if x1 is None else x1
    r.shade(r.box(x0, y0 - 0.22, x1, y0), "#3a2c22", 0.45)
    r.fill(colour, r.box(x0, y0, x1, y1))
    r.shade(r.box(x0, y0, x1, y0 + 0.07), "#5a5040", 0.5)
    r.light(r.box(x0, y1 - 0.06, x1, y1), alpha=0.6)


def pilaster(r, cx, w, y0, y1, colour=LIME):
    r.shade(r.box(cx + w / 2, y0, cx + w / 2 + 0.3, y1), "#2e2018", 0.45)
    r.fill(colour, r.box(cx - w / 2, y0, cx + w / 2, y1))
    r.shade(r.box(cx + w / 2 - 0.12, y0, cx + w / 2, y1), "#6a5e4c", 0.45)
    r.light(r.box(cx - w / 2, y0, cx - w / 2 + 0.08, y1), alpha=0.6)
    for y in (y0, y1 - 0.3):
        r.fill(colour, r.box(cx - w / 2 - 0.08, y, cx + w / 2 + 0.08, y + 0.3))


def window(r, cx, y0, w, h, panes=3, transom=0.68, lit=True, day=False, frame=BRONZE, trim=LIME):
    """A tall window with a stone sill and head, mullions and one transom."""
    x0, x1, y1 = cx - w / 2, cx + w / 2, y0 + h
    r.shade(r.box(x0 - 0.3, y0 - 0.45, x1 + 0.3, y0 - 0.2), "#3a2c22", 0.45)
    r.fill(trim, r.box(x0 - 0.22, y0 - 0.22, x1 + 0.22, y0))
    r.fill(trim, r.box(x0 - 0.25, y1, x1 + 0.25, y1 + 0.34))
    r.fill(trim, r.box(cx - 0.18, y1, cx + 0.18, y1 + 0.46))
    ot.glazing(r, x0, y0, x1, y1, panes, frame, lit, day)
    r.shade(r.box(x0, y1 - 0.22, x1, y1), "#10141a", 0.45)
    r.fill(frame, r.box(x0, y0 + h * transom - 0.04, x1, y0 + h * transom + 0.04))


def reveals(t, way, at, thick, holes, r, y_from=0.0):
    """The jambs and head of each doorway [(middle, width, sill, head), ...] through a wall whose outer face, looking
    `way`, is at `at`."""
    inner = at - thick if way in ("south", "east") else at + thick
    lo, hi = min(at, inner), max(at, inner)
    for m, w, sill, head in holes:
        a, b = m - w / 2, m + w / 2
        if way in ("south", "north"):
            t.face("east", lo, hi, max(sill, y_from), head, a, r, whole=True)
            t.face("west", lo, hi, max(sill, y_from), head, b, r, whole=True)
            t.flat_up(a, b, lo, hi, head, r, down=True, whole=True)
        else:
            t.face("south", lo, hi, max(sill, y_from), head, a, r, whole=True)
            t.face("north", lo, hi, max(sill, y_from), head, b, r, whole=True)
            t.flat_up(lo, hi, a, b, head, r, down=True, whole=True)


def counter(t, x, z, y, w, h, d, front, top, over=0.2):
    """A counter: its sides and a top a little wider."""
    t.box((x, y + h / 2, z), (w, h, d), front, sides="SNEW")
    t.box((x, y + h + 0.06, z), (w + over, 0.12, d + over), top, sides="SNEWU")


def post(t, x, z, y0, y1, w, r, d=None, sides="SNEW"):
    t.box((x, (y0 + y1) / 2, z), (w, y1 - y0, d or w), r, sides=sides)
