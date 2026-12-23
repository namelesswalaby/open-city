"""Building in the game's axes: x to the east, y up, z to the south, in metres from the
model's zero. The mill village's models (art/mill.py, art/mill_dam.py,
art/covered_bridge.py) are measured this way; this turns each shape into Blender's axes
(Blender x = x, Blender y = -z, Blender z = y) for oc_build.

A building is two parts: what is seen and what is solid. The solid one is named
"...-colonly", so Godot's importer makes a StaticBody3D of it and leaves its mesh out
(art/MODELLING.md, "police station").
"""
import math

import oc_build as oc


def bl(p):
    """A game point (x, y, z) in Blender's axes."""
    return (p[0], -p[2], p[1])


def wall_pieces(a, b, bottom, top, gaps):
    """The solid pieces (p0, p1, y0, y1) of a wall from a to b, bottom to top, less its gaps
    (middle, width, sill, head). Gaps may share x (a window over a door): the wall is cut into
    columns at every gap's edge and each column keeps what no gap over it takes (item 345: a
    first-floor window over the front door and one over the garage each drew a 'sill' from the
    ground up across the opening below). Gaps that do not share x give the same pieces as before."""
    eps = 1e-6
    spans = [(m - w / 2, m + w / 2, s, h) for m, w, s, h in gaps]
    edges = sorted({a, b} | {min(max(x, a), b) for l, r, _, _ in spans for x in (l, r)})
    cols = []
    for x0, x1 in zip(edges, edges[1:]):
        if x1 - x0 < eps:
            continue
        cuts = sorted((max(s, bottom), min(h, top)) for l, r, s, h in spans if l <= x0 + eps and r >= x1 - eps)
        solid, y = [], bottom
        for s, h in cuts:
            if s > y + eps:
                solid.append((y, s))
            y = max(y, h)
        if top > y + eps:
            solid.append((y, top))
        if cols and abs(cols[-1][1] - x0) < eps and cols[-1][2] == solid:
            cols[-1][1] = x1
        else:
            cols.append([x0, x1, solid])
    return [(x0, x1, y0, y1) for x0, x1, solid in cols for y0, y1 in solid]


class Build:
    def __init__(self, name, solid_name="solid-colonly"):
        self.name = name
        self.seen = oc.Part(name)
        self.solid = oc.Part(solid_name) if solid_name else None
        self.first = None

    def _parts(self, solid, seen):
        out = []
        if seen:
            out.append(self.seen)
        if solid and self.solid is not None:
            out.append(self.solid)
        return out

    def box(self, c, s, material, solid=False, seen=True, faces=None):
        """A box: centre (x, y, z) and size (along x, up, along z)."""
        self.first = self.first or material
        for part in self._parts(solid, seen):
            part.box(bl(c), (s[0], s[2], s[1]), material if part is self.seen else self.first, faces=faces if part is self.seen else None)

    def hit(self, c, s):
        """Something solid that is not drawn."""
        self.box(c, s, self.first, solid=True, seen=False)

    def hit_gable(self, w, d, foot, eave, ridge, run, y_top, y_bot, thick, end):
        """The solid of a small shut house with its ridge along z: the walls and gables as one body (w x d metres, its
        walls to `eave`, its gables to `ridge`), and the two slopes of its roof where they are drawn, so a person stands
        on the tiles and not on a flat lid over them. Each slope is the beam drawn from (0, y_top) to (run, y_bot), `thick`
        through; end: how far it reaches each way along z."""
        w, d = w / 2.0, d / 2.0
        fall, long = (y_top - y_bot) / run, math.hypot(run, y_top - y_bot)
        up = thick / 2.0 * long / run                        # from the beam's middle to its top, straight up
        half = run + thick / 2.0 * (y_top - y_bot) / long
        top, tip = y_top + up, y_top + up - fall * half
        self.extrude([(0.0, d), (0.0, -d)], [(-w, foot), (w, foot), (w, eave), (0.0, ridge), (-w, eave)], self.first, solid=True, seen=False)
        for s in (-1, 1):
            edge = [(0.0, -end), (s * half, -end), (s * half, end), (0.0, end)]
            ys = [top, tip, tip, top]
            if s > 0:
                edge, ys = edge[::-1], ys[::-1]
            self.slab(edge, 0, 0, self.first, solid=True, seen=False, top_y=ys, bottom_y=[y - 2.0 * up for y in ys])

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        """A box between two game points; `width` is across and level, `height` the other way."""
        self.first = self.first or material
        for part in self._parts(solid, seen):
            part.beam(bl(a), bl(b), width, height, material if part is self.seen else self.first)

    def wall(self, along, at, a, b, top, material, gaps=(), thick=0.25, bottom=0.0, solid=True):
        """A wall from a to b along "x" or "z", standing at `at` on the other axis, from
        `bottom` to `top`, with gaps: (middle, width, sill, head)."""
        for p0, p1, y0, y1 in wall_pieces(a, b, bottom, top, gaps):
            mid, long = (p0 + p1) / 2, p1 - p0
            if along == "x":
                self.box((mid, (y0 + y1) / 2, at), (long, y1 - y0, thick), material, solid=solid)
            else:
                self.box((at, (y0 + y1) / 2, mid), (thick, y1 - y0, long), material, solid=solid)

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        """A flat-topped shape of any outline [(x, z), ...] from y0 to y1 (a ledge of rock).
        top_y: a list of heights, one per corner, for a top that tilts; bottom_y the same for
        its underside (a roof that falls keeps its thickness)."""
        tops_ = top_y or [y1] * len(outline)
        bots_ = bottom_y or [y0] * len(outline)
        if any(t < b - 1e-9 for t, b in zip(tops_, bots_)):
            # A top below its underside turns that end inside-out (item 299: two shelters'
            # roofs did, and tools/model_holes.py found them).
            raise ValueError("slab: a corner's top is below its underside")
        self.first = self.first or material
        for part in self._parts(solid, seen):
            mat = material if part is self.seen else self.first
            tops = top_y or [y1] * len(outline)
            lo = [part._v(*bl((x, bots_[i], z))) for i, (x, z) in enumerate(outline)]
            hi = [part._v(*bl((x, tops[i], z))) for i, (x, z) in enumerate(outline)]
            slot = part._slot(mat)
            for ring in (lo[::-1], hi):
                f = part.bm.faces.new(ring)
                f.material_index = slot
            n = len(outline)
            for i in range(n):
                j = (i + 1) % n
                f = part.bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
                f.material_index = slot

    def extrude(self, path, section, material, solid=False, seen=True, faces=None, closed=False):
        """A shape swept along a path on the ground: path [(x, z), ...]; section [(u, y), ...]
        round the cross-section, u metres to the left of the path (looking along it).
        faces: {index of a section edge: material} to paint one face along the length.
        closed: the path is a loop (do not repeat its first point): each corner is mitred, the last
        ring joins the first, and there are no end caps (2026-12-19, item 671: a loop drawn as an open
        path with its first point repeated left two end caps on top of each other)."""
        self.first = self.first or material
        if closed and len(path) > 2 and tuple(path[0]) == tuple(path[-1]):
            path = list(path[:-1])
        n = len(path)
        lefts = []
        for i in range(n):
            if closed:
                a, p, b = path[(i - 1) % n], path[i], path[(i + 1) % n]
                n1 = self._left_of(a, p)
                n2 = self._left_of(p, b)
                mx, mz = n1[0] + n2[0], n1[1] + n2[1]
                ml = math.hypot(mx, mz) or 1.0
                mx, mz = mx / ml, mz / ml
                cos_half = max(mx * n1[0] + mz * n1[1], 0.2)   # the mitre's length, held short of a spike
                lefts.append((mx / cos_half, mz / cos_half))
                continue
            a = path[max(i - 1, 0)]
            b = path[min(i + 1, n - 1)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dz) or 1.0
            lefts.append((dz / length, -dx / length))        # left of the way along, in x/z
        for part in self._parts(solid, seen):
            mat = material if part is self.seen else self.first
            rings = []
            for (x, z), (lx, lz) in zip(path, lefts):
                rings.append([part._v(*bl((x + lx * u, y, z + lz * u))) for u, y in section])
            m = len(section)
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                for k in range(m):
                    kk = (k + 1) % m
                    f = part.bm.faces.new((rings[i][k], rings[i][kk], rings[j][kk], rings[j][k]))
                    f.material_index = part._slot((faces or {}).get(k, mat) if part is self.seen else mat)
            if not closed:
                for ring in (rings[0], rings[-1][::-1]):
                    f = part.bm.faces.new(ring)
                    f.material_index = part._slot(mat)

    @staticmethod
    def _left_of(a, b):
        """The unit left of the way from a to b, in x/z."""
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dz) or 1.0
        return (dz / length, -dx / length)

    def gable(self, c, s, rise, material, ridge="x", ends=None, solid=True):
        """A roof as a wedge: c is the middle of its eaves (x, y, z), s its size (x, z) at
        the eaves, `rise` the ridge's height above them, the ridge along "x" or "z".
        ends: a material for the two triangular ends (a gable wall)."""
        w, d = s[0], s[1]
        top = (c[0], -c[2], c[1] + rise, w, 0.04) if ridge == "x" else (c[0], -c[2], c[1] + rise, 0.04, d)
        bottom = (c[0], -c[2], c[1], w, d)
        sides = ("left", "right") if ridge == "x" else ("front", "back")
        faces = {k: ends for k in sides} if ends else None
        self.first = self.first or material
        self.seen.prism(bottom, top, material, faces=faces)
        if solid and self.solid is not None:
            self.solid.prism(bottom, top, self.first)

    def arch(self, face, at, mid, width, sill, spring, dark, ring_mat, depth=0.5, ring=0.35):
        """A round-arched opening drawn on a wall face: a dark recess from `sill` up to
        `spring` and a half-round over it, with a ring of stones round the curve.
        face: "x" for a wall along x (standing at z = at), "z" for one along z (at x = at);
        the recess is drawn `depth` deep, centred on `at`."""
        r = width / 2

        def p(u, y, off=0.0):
            return (mid + u, y, at + off) if face == "x" else (at + off, y, mid + u)

        size = (lambda du, dy: (du, dy, depth)) if face == "x" else (lambda du, dy: (depth, dy, du))
        self.box(p(0, (sill + spring) / 2), size(width, spring - sill), dark)
        steps = 4
        for i in range(steps):
            y0 = spring + r * i / steps
            y1 = spring + r * (i + 1) / steps
            half = r * math.sqrt(max(0.0, 1 - ((y0 - spring + (y1 - y0) / 2) / r) ** 2))
            self.box(p(0, (y0 + y1) / 2), size(2 * half, y1 - y0), dark)
        n = 7
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            rr = r + ring / 2
            self.beam(p(-math.cos(a0) * rr, spring + math.sin(a0) * rr, 0.0), p(-math.cos(a1) * rr, spring + math.sin(a1) * rr, 0.0),
                      depth + 0.06, ring, ring_mat)

    def done(self, notes, shots=None, middle=None):
        parts = [self.seen] + ([self.solid] if self.solid is not None else [])
        record = oc.export(self.name, parts, notes=notes)
        if shots:
            oc.preview(self.name, record["size_m"], shots=shots, middle=middle)
        else:
            oc.preview(self.name, record["size_m"], middle=middle)
        return record
