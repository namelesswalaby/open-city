"""Painted shops, offices and sheds: big plain buildings drawn as a few long faces, on top of art/lib/oc_painter.py.

A long wall is ONE face showing a wrapped strip (one module of doors or windows, repeating), so eighty metres of wall cost
two triangles. The shade is not baked with rays: a face is shaded by the way it looks and how near the ground it is, and
the dark under eaves is painted. Openings are cut where today's model has them; windows are painted, not cut.

    def paint(s, st): ... return {pieces}
    def model(t, p, st, far): t.wall("south", z, x0, x1, 0, 4, p["front"], holes); t.box(c, size, p["wood"]) ...
    oc_trade.build(__file__, "kit_drugstore", {"": {...}, "_b": {...}}, paint, model, "notes")

Writes <script name><tail>.glb (outside, the node "inside" for the rooms, and today's solid shape, borrowed) and
<name>_far.glb (the same picture a quarter the size, one surface, no solid shape).
"""
import importlib
import os

import numpy as np

import oc_build as oc
import oc_painter as op
from oc_game import wall_pieces

TURNED = ("north", "east")
SHADE = {"south": 1.0, "north": 0.97, "east": 0.9, "west": 0.9, "up": 1.0, "down": 0.62}
SIDES = {"S": "south", "N": "north", "E": "east", "W": "west", "U": "up", "D": "down"}
WIDE = 1024


def strip(s, name, metres, high, px=None):
    """A wrapped strip `metres` long and `high` tall. px: pixels a metre, if the sheet's width over `metres` is too many."""
    across = WIDE / metres
    return s.place(WIDE, max(8, round(high * (px or across))), metres, high, wrap=True, name=name)


def block(s, name, mw, mh, px=40, wide=None):
    """A piece mw x mh metres at px pixels a metre."""
    w = wide or min(WIDE - 16, max(8, round(mw * px)))
    return s.place(w, max(8, round(mh * w / mw)), mw, mh, name=name)


def flat(s, name, colour, speckle=0.06, wide=48, high=32, metres=(1.0, 0.7)):
    r = s.place(wide, high, *metres, name=name)
    r.fill(colour)
    if speckle:
        r.mottle(metres[0] / 3, metres[1] / 3, speckle)
    return r


class T:
    def __init__(self, s, far):
        self.k = op.Skin(s)
        self.k.colours = []
        self.far = far
        self.indoors = False
        self.stretch = False                                 # a wrapped strip laid flat: one face, stretched, not rows

    def inside(self):
        self.k.start_inside()
        self.indoors = True

    def quad(self, pts, uv, light, low=None):
        """pts: bottom left, bottom right, top right, top left as seen."""
        self.k.quad(pts, uv)
        cols = []
        for p in pts:
            v = light * (0.86 if self.indoors else 1.0)
            if low is not None:
                v *= 0.82 + 0.18 * min(1.0, max(0.0, (p[1] - low) / 2.2))
            cols.append(np.clip(np.array([v ** 0.9, v, v ** 1.07]), 0, 1))
        self.k.colours.append(cols)

    def face(self, way, a0, a1, y0, y1, at, r, A0=None, A1=None, Y0=None, light=None, whole=False, ground=True):
        """One rectangle looking `way`, a0..a1 along x (south, north) or z (east, west), showing the part of r that lies
        there when r's left edge (as seen) is at A0 or A1 and its foot at Y0. whole: r stretched over the face."""
        if way in ("up", "down"):
            raise ValueError("use flat_up / flat_down")
        A0, A1, Y0 = a0 if A0 is None else A0, a1 if A1 is None else A1, y0 if Y0 is None else Y0
        if whole:
            uv = r.uv()
        else:
            u = (A1 - a1) if way in TURNED else (a0 - A0)
            uv = r.uv(u, y0 - Y0, u + a1 - a0, y1 - Y0)
        if way == "south":
            pts = [(a0, y0, at), (a1, y0, at), (a1, y1, at), (a0, y1, at)]
        elif way == "north":
            pts = [(a1, y0, at), (a0, y0, at), (a0, y1, at), (a1, y1, at)]
        elif way == "east":
            pts = [(at, y0, a1), (at, y0, a0), (at, y1, a0), (at, y1, a1)]
        else:
            pts = [(at, y0, a0), (at, y0, a1), (at, y1, a1), (at, y1, a0)]
        self.quad(pts, uv, SHADE[way] if light is None else light, y0 * 0 if ground and not self.indoors else None)

    def wall(self, way, at, a0, a1, y0, y1, r, holes=(), Y0=None, light=None):
        """A wall less its openings [(middle, width, sill, head), ...], the picture running through them."""
        for p0, p1, q0, q1 in wall_pieces(a0, a1, y0, y1, holes):
            self.face(way, p0, p1, q0, q1, at, r, a0, a1, y0 if Y0 is None else Y0, light)

    def flat_up(self, x0, x1, z0, z1, y, r, light=1.0, down=False, whole=False):
        """A floor, a roof, a table top (down: a ceiling). r is stretched over it, or, if a wrapped strip, laid in rows."""
        rows = 1 if whole or self.far or self.stretch or not r.wrap else max(1, int(np.ceil((z1 - z0) / r.mh - 1e-6)))
        deep = (z1 - z0) if rows == 1 else r.mh
        for i in range(rows):
            a, b = z0 + i * deep, min(z1, z0 + (i + 1) * deep)
            uv = r.uv(0, 0, x1 - x0, b - a if rows > 1 or whole else r.mh) if r.wrap else r.uv()
            if down:
                pts = [(x0, y, a), (x1, y, a), (x1, y, b), (x0, y, b)]
                self.quad(pts, uv, light * 0.8)
            else:
                pts = [(x0, y, b), (x1, y, b), (x1, y, a), (x0, y, a)]
                self.quad(pts, uv, light)

    def box(self, c, size, r, sides="SNEWU", per=None):
        """A box as today's scripts give it: centre and size (along x, up, along z). r: a piece for every side, stretched
        over it (a wrapped strip runs along it); per: {side letter: piece} where one differs."""
        x0, x1, y0, y1, z0, z1 = c[0] - size[0] / 2, c[0] + size[0] / 2, c[1] - size[1] / 2, c[1] + size[1] / 2, c[2] - size[2] / 2, c[2] + size[2] / 2
        for q in sides:
            p = (per or {}).get(q, r)
            way = SIDES[q]
            if q in "UD":
                self.flat_up(x0, x1, z0, z1, y1 if q == "U" else y0, p, down=q == "D", whole=not p.wrap)
                continue
            a0, a1 = (x0, x1) if q in "SN" else (z0, z1)
            at = {"S": z1, "N": z0, "E": x1, "W": x0}[q]
            self.face(way, a0, a1, y0, y1, at, p, whole=not p.wrap)


def uncovered(solid, k, reach=0.4):
    """Sides and tops of the solid shape with nothing drawn near them: an invisible wall or a thing not drawn."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    verts, tris = [], []
    for pts, *_ in k.quads:
        i = len(verts)
        verts += [(p[0], -p[2], p[1]) for p in pts]
        tris += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
    tree = BVHTree.FromPolygons(verts, tris)
    bad = []
    for f in solid.data.polygons:
        c, n = f.center, f.normal
        if f.area < 0.5 or c.z < 0.15 or n.z < -0.5:
            continue
        hit = tree.find_nearest(Vector(c), reach)
        if hit[0] is None:
            bad.append((round(c.x, 1), round(c.z, 1), round(-c.y, 1), round(f.area, 1)))
    return bad


def pack(s):
    for h in range(128, 4097, 64):
        s.h = h
        try:
            s.pack()
            return
        except ValueError as e:
            why = e
    raise ValueError("oc_trade: too much to paint for one sheet: %s; %s" % (why, sorted(((r.h, r.w, r.name) for r in s.pieces), reverse=True)[:14]))


def build(file, today, styles, paint, model, notes, solid_shape=True, more=(), parts=None):
    """more: boxes (centre, size), in the game's axes, for what the painting adds to today's model: they join its solid shape.
    parts(name, png, sheet, pieces): makes the named moving parts (a boom) as objects of their own, near model only."""
    here = os.path.dirname(os.path.abspath(file))
    root = os.path.dirname(here)
    base = os.path.basename(file)[:-3]
    only = os.environ["OC_ONLY"].split(",") if "OC_ONLY" in os.environ else None
    for tail, st in styles.items():
        if only is not None and tail not in only:
            continue
        name = base + tail
        png = os.path.join(here, "data", name + "_sheet.png")
        oc.reset()
        solid = op.borrow_solid(importlib.import_module(today), name) if solid_shape else None
        s = op.Sheet(WIDE, 4096, ss=2, seed=st["seed"])
        p = paint(s, st)
        pack(s)
        s.save(png)
        t = T(s, False)
        model(t, p, st, False)
        k = t.k
        if k.inner is None:
            k.make(name, png)
        else:
            k.make(name, png, part="outside")
            k.make("inside", png, part="inside")
            print("OC_BUILD   of which outside %d, inside %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner)))
        if parts:
            parts(name, png, s, p)
        if solid:
            if more:
                import oc_house
                oc_house.solid_boxes(solid, more)
            solid.name = "solid-colonly"
            bad = uncovered(solid, k)
            print("OC_BUILD   solid with nothing drawn within 0.4 m: %d %s" % (len(bad), bad[:12]))
        op.export_painted(name, root, "%s One role, `painted`, in its own colours: not for a block to tint. %s%s" % (
            notes, "The rooms are a part of their own, `inside`. " if k.inner is not None else "",
            "Same solid shape as %s%s." % (today, ", and %d boxes for what is added" % len(more) if more else "") if solid else "No solid shape, as %s." % today))
        oc.reset()
        small = png.replace("_sheet", "_far_sheet")
        s.save(small, shrink=4)
        t = T(s, True)
        model(t, p, st, True)
        t.k.make(name + "_far", small)
        op.export_painted(name + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
    oc.reset()


def glazing(r, x0, y0, x1, y1, panes=3, frame="#4a4038", lit=True, day=False):
    """A big window, painted: frame, mullions and dark glass. day: seen from indoors, looking out at the light."""
    r.fill(frame, r.box(x0 - 0.07, y0 - 0.07, x1 + 0.07, y1 + 0.07))
    w = (x1 - x0) / panes
    for i in range(panes):
        a, b = x0 + i * w + 0.04, x0 + (i + 1) * w - 0.04
        op.pane(r, a, y0 + 0.02, b, y1 - 0.02, seed_x=i * 1.3, lights=lit and not day)
        if day:
            r.light(r.box(a, y0 + 0.02, b, y1 - 0.02), "#dceaf2", 0.5)


def foot(r, amount=0.3):
    r.shade(1 - op.ramp(r.Y, 0.0, 0.9), "#6a5a48", amount)


def under(r, amount=0.55, deep=0.6):
    """The dark under a ceiling or an eave, along the top of a wall."""
    r.shade(r.box(0, r.mh - deep, r.mw, r.mh) * op.ramp(r.Y, r.mh - deep, r.mh), "#8a7a68", amount)


def parapet(t, p, x0, x1, z0, z1, roof, top, thick, r_roof, r_wall, r_cope):
    """A flat roof inside its parapet: the deck, the inside of the wall round it and the coping."""
    a, b, c, d = x0 + thick, x1 - thick, z0 + thick, z1 - thick
    t.flat_up(a, b, c, d, roof, r_roof, whole=True)
    for way, at, lo, hi in (("south", c, a, b), ("north", d, a, b), ("east", a, c, d), ("west", b, c, d)):
        t.face(way, lo, hi, roof, top, at, r_wall, whole=True, ground=False)
    for u0, u1, v0, v1 in ((x0, x1, z0, c), (x0, x1, d, z1), (x0, a, c, d), (b, x1, c, d)):
        t.flat_up(u0, u1, v0, v1, top, r_cope, whole=True)
