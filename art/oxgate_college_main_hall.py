"""Oxgate's second college: the main hall, the front door on Main (`oxgate_college_main_hall`).

80 x 30 m, three storeys. The state built it in 1936, in the buff brick and limestone the
later halls took from it: a clock tower standing off the middle, a west wing of big
drafting-room windows and a longer, plainer east wing. In 1974 it was a hundred desks short, so
a concrete-framed end went on to the east with ribbon windows, its roof a little lower. The
assembly hall pushes out at the back on the west side only, the boiler's chimney stands at the
back on the east. The clock has two dials, towards Main and towards town: nobody came from the
other two sides.

Inside: up the steps (or the ramp) to a lobby, a corridor the whole length, the registrar's
counter, a lounge, classrooms, the assembly hall, and two stairs a player can climb to the top
floor.

Game axes (x east, y up, z south), front +Z, zero at the middle of the footprint on the
ground. This script also holds `Hall`, the walls, stairs, floors and furniture the college's
other halls and the east side's shops are measured with; they import it from here.

    python3 build.py oxgate_college_main_hall      (run from the art folder)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl, wall_pieces

NAME = "oxgate_college_main_hall"
COLOURS = {
    "buff_brick": ("#c7ab7c", 0.9),      # the college's brick, as the small hall has it
    "buff_dark": ("#a0845a", 0.9),       # soldier courses, the 1974 infill
    "limestone": ("#ddd6c6", 0.85),
    "concrete": ("#a9a69d", 0.95),
    "steel_sash": ("#46584f", 0.5),      # the 1936 windows: green steel
    "bronze": ("#3d352c", 0.5),          # the 1974 windows
    "glass": ("#6f929d", 0.2),
    "door": ("#6b4429", 0.6),
    "copper": ("#6fa08c", 0.7),          # the tower's cap, gone green
    "roof": ("#4b4f53", 0.95),
    "plaster": ("#e4decf", 0.9),
    "ceiling": ("#efece4", 0.95),
    "terrazzo": ("#b9ad97", 0.6),
    "lino": ("#8d8f7c", 0.8),
    "wood": ("#8a6238", 0.7),
    "seat": ("#7d3b34", 0.8),            # the assembly hall's seats
    "chalkboard": ("#2f4a40", 0.7),
    "iron": ("#2a2d30", 0.6),
    "hedge": ("#46663a", 0.95),
    "lamp": ("#f6e7b0", 0.3),
    "dial": ("#f3efe2", 0.4),
    "sign_panel": ("#efe8d6", 0.5),
}

INSIDE = {("x", 1): "back", ("x", -1): "front", ("z", 1): "right", ("z", -1): "left"}


def win(mid, w, sill, head, bars=1, rails=1):
    return (mid, w, sill, head, "win", bars, rails)


def door(mid, w, sill, head, kind="door", leaves=2):
    """kind: door (standing open), shut, roll (shutter up), rolled (shutter down), void."""
    return (mid, w, sill, head, kind, leaves, 0)


class Hall(Build):
    """A walk-in building: Build, with materials by role, windows and doors that fill the gaps
    they are given, floors with stair holes, stairs, rails and plain furniture."""

    def __init__(self, name, colours, first):
        oc.reset()
        super().__init__(name)
        self.m = {r: oc.mat(r, c, rough=k) for r, (c, k) in colours.items()}
        self.first = self.m[first]
        self.look = dict(frame="iron", sill="limestone", head="limestone", glass="glass", door="door")

    def _m(self, r):
        return self.m[r] if isinstance(r, str) else r

    def box(self, c, s, material, solid=False, seen=True, faces=None):
        f = {k: self._m(v) for k, v in faces.items()} if faces else None
        super().box(c, s, self._m(material), solid=solid, seen=seen, faces=f)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

    def slab(self, outline, y0, y1, material, **k):
        super().slab(outline, y0, y1, self._m(material), **k)

    def gable(self, c, s, rise, material, ridge="x", ends=None, solid=True):
        super().gable(c, s, rise, self._m(material), ridge=ridge, ends=self._m(ends) if ends else None, solid=solid)

    def hip(self, x0, x1, z0, z1, y, rise, top_w, top_d, material, dx=0.0, dz=0.0, solid=True):
        """A roof that slopes on four sides to a top `top_w` x `top_d`, moved off the middle by dx, dz."""
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        lo, hi = (cx, -cz, y, x1 - x0, z1 - z0), (cx + dx, -(cz + dz), y + rise, top_w, top_d)
        self.seen.prism(lo, hi, self._m(material))
        if solid:
            self.solid.prism(lo, hi, self.first)

    def drum(self, c, profile, sides, material, solid_r=None):
        """A turned shape standing at c (x, z): profile [(y, radius), ...]."""
        self.seen.lathe((c[0], -c[1]), profile, sides, self._m(material))
        if solid_r:
            y0, y1 = profile[0][0], profile[-1][0]
            self.hit((c[0], (y0 + y1) / 2, c[1]), (2 * solid_r, y1 - y0, 2 * solid_r))

    def dial(self, c, r, depth, material, along="x", sides=12):
        self.seen.disc(bl(c), r, depth, self._m(material), axis="y" if along == "x" else "x", sides=sides)

    def turned(self, c, s, deg, material, solid=False):
        """A box turned `deg` about the vertical: centre (x, y, z), size (along, up, across)."""
        ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        pts = [(c[0] + u * ca - v * sa, c[2] + u * sa + v * ca) for u, v in
               ((-s[0] / 2, -s[2] / 2), (s[0] / 2, -s[2] / 2), (s[0] / 2, s[2] / 2), (-s[0] / 2, s[2] / 2))]
        self.slab(pts, c[1] - s[1] / 2, c[1] + s[1] / 2, material, solid=solid)

    # --- walls -------------------------------------------------------------------------------
    def on(self, along, at, off, u, y, su, sy, st, material, solid=False, seen=True, faces=None):
        """A box placed on a wall: `u` along it, `off` out of its middle plane."""
        c = (u, y, at + off) if along == "x" else (at + off, y, u)
        self.box(c, (su, sy, st) if along == "x" else (st, sy, su), material, solid=solid, seen=seen, faces=faces)

    def face(self, along, at, out, a, b, y0, y1, material, ops=(), thick=0.35, inner="plaster"):
        """An outside wall, its middle plane at `at`, looking towards `out` (+1 or -1). `ops`
        are win(...) and door(...). Solid as one piece but for the doors that are open."""
        faces = {INSIDE[(along, out)]: inner} if inner else None
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, [o[:4] for o in ops]):
            self.on(along, at, 0.0, (p0 + p1) / 2, (q0 + q1) / 2, p1 - p0, q1 - q0, thick, material, faces=faces)
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, [o[:4] for o in ops if o[4] in ("door", "roll", "void")]):
            self.on(along, at, 0.0, (p0 + p1) / 2, (q0 + q1) / 2, p1 - p0, q1 - q0, thick, self.first, solid=True, seen=False)
        for o in ops:
            if o[4] == "win":
                self.window(along, at, out, o, thick)
            elif o[4] != "void":
                self.doorway(along, at, out, o, thick)

    def window(self, along, at, out, o, thick):
        mid, w, sill, head, _, bars, rails = o
        k, h, y, f = self.look, head - sill, (sill + head) / 2, out * (thick / 2)
        self.on(along, at, f * 0.3, mid, y, w, h, 0.06, k["glass"])
        if k["sill"]:
            self.on(along, at, f + out * 0.02, mid, sill - 0.05, w + 0.16, 0.12, 0.16, k["sill"])
        if k["head"]:
            self.on(along, at, f + out * 0.005, mid, head + 0.11, w + 0.24, 0.24, 0.09, k["head"])
        for i in range(bars):
            self.on(along, at, f * 0.3 + out * 0.05, mid - w / 2 + w * (i + 1) / (bars + 1), y, 0.07, h, 0.06, k["frame"])
        for i in range(rails):
            self.on(along, at, f * 0.3 + out * 0.045, mid, sill + h * (i + 1) / (rails + 1) + (0.12 * h if rails == 1 else 0.0), w, 0.07, 0.05, k["frame"])

    def doorway(self, along, at, out, o, thick):
        mid, w, sill, head, kind, leaves, _ = o
        k, h, f = self.look, head - sill, out * (thick / 2)
        if kind in ("roll", "rolled"):
            self.on(along, at, f + out * 0.12, mid, head + 0.12, w + 0.3, 0.42, 0.34, k["frame"])
            for s in (-1, 1):
                self.on(along, at, f + out * 0.03, mid + s * (w / 2 + 0.07), sill + h / 2, 0.14, h, 0.1, k["frame"])
            if kind == "rolled":
                self.on(along, at, f * 0.3, mid, sill + h / 2, w, h, 0.08, k["door"])
                for i in range(1, 5):
                    self.on(along, at, f * 0.3 + out * 0.05, mid, sill + h * i / 5, w, 0.05, 0.04, k["frame"])
            else:
                self.on(along, at, f + out * 0.04, mid, head - 0.14, w, 0.3, 0.06, k["door"])
            return
        self.on(along, at, f + out * 0.01, mid, head + 0.09, w + 0.32, 0.18, 0.1, k["frame"])
        for s in (-1, 1):
            self.on(along, at, f + out * 0.01, mid + s * (w / 2 + 0.05), sill + h / 2, 0.1, h, 0.08, k["frame"])
        lw = w / leaves
        if kind == "shut":
            for i in range(leaves):
                self.on(along, at, f * 0.3, mid - w / 2 + lw * (i + 0.5), sill + h / 2, lw - 0.03, h - 0.02, 0.07, k["door"])
            return
        for s in ((-1, 1) if leaves == 2 else (-1,)):          # leaves standing open, inwards
            depth = lw - 0.05
            self.on(along, at, -f - out * (depth / 2 - 0.05), mid + s * (w / 2 - 0.03), sill + h / 2 - 0.02, 0.05, h - 0.06, depth, k["door"])

    def wall(self, along, at, a, b, top, material, gaps=(), thick=0.15, bottom=0.0, solid=True):
        super().wall(along, at, a, b, top, material, gaps=gaps, thick=thick, bottom=bottom, solid=solid)

    def ring(self, x0, x1, z0, z1, y0, y1, out, material, thick=0.35, skip="", solid=False):
        """A band round the outside of four walls (a coping, a string course), `out` proud.
        skip: letters of the sides left off, n e s w (n is -Z). solid: for a coping, which things up there rest on."""
        y, h, w = (y0 + y1) / 2, y1 - y0, thick + out + 0.02
        if "s" not in skip:
            self.box(((x0 + x1) / 2, y, z1 + out - w / 2), (x1 - x0 + 2 * out, h, w), material, solid=solid)
        if "n" not in skip:
            self.box(((x0 + x1) / 2, y, z0 - out + w / 2), (x1 - x0 + 2 * out, h, w), material, solid=solid)
        d0, d1 = z0 - out + (0.0 if "n" in skip else w), z1 + out - (0.0 if "s" in skip else w)
        if "e" not in skip:
            self.box((x1 + out - w / 2, y, (d0 + d1) / 2), (w, h, d1 - d0), material, solid=solid)
        if "w" not in skip:
            self.box((x0 - out + w / 2, y, (d0 + d1) / 2), (w, h, d1 - d0), material, solid=solid)

    # --- floors and stairs -------------------------------------------------------------------
    def floor(self, x0, x1, z0, z1, y, material, holes=(), thick=0.25, under="ceiling", solid=True):
        """A floor whose top is at y, less its holes [(x0, x1, z0, z1), ...]."""
        xs = sorted({x0, x1} | {min(max(v, x0), x1) for h in holes for v in h[:2]})
        for a, b in zip(xs, xs[1:]):
            z = z0
            cuts = sorted((max(h[2], z0), min(h[3], z1)) for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6)
            for c, d in cuts + [(z1, z1)]:
                if c - z > 0.01 and b - a > 0.01:
                    self.box(((a + b) / 2, y - thick / 2, (z + c) / 2), (b - a, thick, c - z), material, solid=solid,
                             faces={"bottom": under} if under else None)
                z = max(z, d)

    def flight(self, axis, lo, hi, start, sign, y0, y1, material, run=None, ground=False, riser=0.17):
        """Steps climbing along `axis` from `start` towards `sign`, lo..hi across: drawn as
        steps, solid as one ramp. ground: each step stands on the ground (a front step).
        Returns where the top step ends."""
        rise = y1 - y0
        run = run or rise * 1.5
        n = max(2, round(rise / riser))
        for i in range(n):
            u0, u1 = start + sign * run * i / n, start + sign * run * (i + 1) / n
            top = y0 + rise * (i + 1) / n
            bot = y0 - 0.3 if ground else top - rise / n - 0.06
            self.on("x" if axis == "z" else "z", (u0 + u1) / 2, 0.0, (lo + hi) / 2, (top + bot) / 2, hi - lo, top - bot, abs(u1 - u0), material)
        end = start + sign * run
        pts = [(start, lo), (start, hi), (end, hi), (end, lo)]
        outline = pts if axis == "x" else [(c, u) for u, c in pts]
        self.slab(outline, y0, y1, self.first, solid=True, seen=False, top_y=[y0, y0, y1, y1], bottom_y=[y0 - 0.25, y0 - 0.25, y1 - 0.25, y1 - 0.25])
        if not ground:
            m = (lo + hi) / 2
            p, q = ((start, y0 - 0.16, m), (end, y1 - 0.3, m)) if axis == "x" else ((m, y0 - 0.16, start), (m, y1 - 0.3, end))
            self.beam(p, q, hi - lo - 0.04, 0.12, "ceiling")
        return end

    def dogleg(self, axis, lo, hi, start, sign, y0, y1, material, iron="iron", land=1.4, well=0.3, up_first="lo"):
        """Two flights and a landing between them, climbing from `start` towards `sign` and back
        to it. Returns the hole the floor over it needs, as (lo, hi, near, far) in order."""
        half = (hi - lo - well) / 2
        ym = (y0 + y1) / 2
        a, b = ((lo, lo + half), (hi - half, hi)) if up_first == "lo" else ((hi - half, hi), (lo, lo + half))
        end = self.flight(axis, a[0], a[1], start, sign, y0, ym, material)
        far = end + sign * land
        other = "x" if axis == "z" else "z"
        self.on(other, (end + far) / 2, 0.0, (lo + hi) / 2, ym - 0.1, hi - lo, 0.2, land, material, solid=True)
        self.flight(axis, b[0], b[1], end, -sign, ym, y1, material)
        m = (lo + hi) / 2
        for p, q in (((start, y0), (end, ym)), ((end, ym), (start, y1))):
            pa, pb = ((p[0], p[1] + 0.95, m), (q[0], q[1] + 0.95, m)) if axis == "x" else ((m, p[1] + 0.95, p[0]), (m, q[1] + 0.95, q[0]))
            self.beam(pa, pb, 0.07, 0.07, iron)
            lift = 0.45
            pa, pb = ((p[0], p[1] + lift, m), (q[0], q[1] + lift, m)) if axis == "x" else ((m, p[1] + lift, p[0]), (m, q[1] + lift, q[0]))
            self.beam(pa, pb, well * 0.6, 0.85, self.first, solid=True, seen=False)
            for t in (0.05, 0.5, 0.95):
                u, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                self.box((u, y + 0.45, m) if axis == "x" else (m, y + 0.45, u), (0.05, 0.95, 0.05), iron)
        return (lo, hi, min(start, far), max(start, far))

    def rail(self, a, b, y, material="iron", solid=True, high=1.0, gap=1.4, y1=None):
        """A rail between two points (x, z), from a floor at y (to one at y1)."""
        y1 = y if y1 is None else y1
        self.beam((a[0], y + high, a[1]), (b[0], y1 + high, b[1]), 0.07, 0.07, material)
        self.beam((a[0], y + high * 0.5, a[1]), (b[0], y1 + high * 0.5, b[1]), 0.04, 0.04, material)
        n = max(1, round(math.dist(a, b) / gap))
        for i in range(n + 1):
            t = i / n
            self.box((a[0] + (b[0] - a[0]) * t, y + (y1 - y) * t + high / 2, a[1] + (b[1] - a[1]) * t), (0.05, high, 0.05), material)
        if solid:
            self.beam((a[0], y + high / 2, a[1]), (b[0], y1 + high / 2, b[1]), 0.08, high, self.first, solid=True, seen=False)

    # --- what stands in a room ---------------------------------------------------------------
    def table(self, x, z, sx, sz, y, top="wood", leg="iron", high=0.74):
        self.box((x, y + high - 0.03, z), (sx, 0.06, sz), top)
        if sx >= sz:
            for s in (-1, 1):
                self.box((x + s * (sx / 2 - 0.12), y + high / 2 - 0.03, z), (0.07, high - 0.06, sz * 0.8), leg)
        else:
            for s in (-1, 1):
                self.box((x, y + high / 2 - 0.03, z + s * (sz / 2 - 0.12)), (sx * 0.8, high - 0.06, 0.07), leg)
        self.hit((x, y + high / 2, z), (sx, high, sz))

    def chair(self, x, z, y, facing, seat="wood"):
        """A chair whose sitter looks towards `facing`: "+x", "-x", "+z" or "-z"."""
        s = 1 if facing[0] == "+" else -1
        self.box((x, y + 0.23, z), (0.42, 0.46, 0.42), seat)
        if facing[1] == "x":
            self.box((x - s * 0.19, y + 0.66, z), (0.05, 0.42, 0.42), seat)
        else:
            self.box((x, y + 0.66, z - s * 0.19), (0.42, 0.42, 0.05), seat)

    def classroom(self, x0, x1, z0, z1, y, facing, rows, cols, top="wood", seat="seat", board="chalkboard"):
        """Long tables with a bench of seats behind each, a board on the wall they look at."""
        ax, s = facing[1], 1 if facing[0] == "+" else -1
        depth = (x1 - x0) if ax == "x" else (z1 - z0)
        width = (z1 - z0) if ax == "x" else (x1 - x0)
        aisle = 1.1
        each = (width - aisle * (cols + 1)) / cols
        pitch = (depth - 3.8) / rows
        for r in range(rows):
            d = depth - 3.0 - pitch * r                     # from the back wall
            for c in range(cols):
                w = aisle + each / 2 + c * (each + aisle)
                if ax == "x":
                    x = x0 + d if s > 0 else x1 - d
                    self.table(x, z0 + w, 0.55, each, y, top=top)
                    self.box((x - s * 0.62, y + 0.24, z0 + w), (0.4, 0.46, each - 0.2), seat)
                else:
                    z = z0 + d if s > 0 else z1 - d
                    self.table(x0 + w, z, each, 0.55, y, top=top)
                    self.box((x0 + w, y + 0.24, z - s * 0.62), (each - 0.2, 0.46, 0.4), seat)
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        if ax == "x":
            wx = (x1 if s > 0 else x0) - s * 0.05
            self.box((wx, y + 1.6, cz), (0.06, 1.2, width * 0.55), board)
            self.table(wx - s * 1.2, cz + width * 0.22, 0.7, 1.5, y, top=top)
        else:
            wz = (z1 if s > 0 else z0) - s * 0.05
            self.box((cx, y + 1.6, wz), (width * 0.55, 1.2, 0.06), board)
            self.table(cx + width * 0.22, wz - s * 1.2, 1.5, 0.7, y, top=top)

    def shelf(self, x, z, sx, sz, high, y, frame, goods=(), boards=3):
        """Shelving: a solid block, with bands of goods standing 4 cm proud of it."""
        self.box((x, y + high / 2, z), (sx, high, sz), frame, solid=True)
        for i in range(boards):
            g = goods[i % len(goods)] if goods else None
            if g:
                step = high / boards
                if sx >= sz:
                    self.box((x, y + step * (i + 0.52), z), (sx - 0.12, step * 0.62, sz + 0.08), g)
                else:
                    self.box((x, y + step * (i + 0.52), z), (sx + 0.08, step * 0.62, sz - 0.12), g)

    def lights(self, spots, y, sx=0.3, sz=1.5, material="lamp"):
        for x, z in spots:
            self.box((x, y - 0.04, z), (sx, 0.08, sz), material)

    def bench(self, x, z, length, along="x", y=0.0, seat="wood", leg="iron"):
        s = (length, 0.08, 0.45) if along == "x" else (0.45, 0.08, length)
        self.box((x, y + 0.45, z), s, seat)
        for d in (-1, 1):
            o = d * (length / 2 - 0.3)
            self.box((x + (o if along == "x" else 0), y + 0.2, z + (0 if along == "x" else o)), (0.08 if along == "x" else 0.4, 0.42, 0.4 if along == "x" else 0.08), leg)
        self.hit((x, y + 0.25, z), (s[0], 0.5, s[2]))

    def bike_rack(self, x, z, n, along="x", y=0.0, material="iron"):
        for i in range(n):
            o = (i - (n - 1) / 2) * 0.75
            px, pz = (x + o, z) if along == "x" else (x, z + o)
            dx, dz = (0.0, 0.35) if along == "x" else (0.35, 0.0)
            self.beam((px - dx, y, pz - dz), (px - dx, y + 0.8, pz - dz), 0.05, 0.05, material)
            self.beam((px + dx, y, pz + dz), (px + dx, y + 0.8, pz + dz), 0.05, 0.05, material)
            self.beam((px - dx, y + 0.8, pz - dz), (px + dx, y + 0.8, pz + dz), 0.05, 0.05, material)
        w = n * 0.75
        self.hit((x, y + 0.4, z), (w, 0.8, 0.75) if along == "x" else (0.75, 0.8, w))

    def finish(self, notes, middle, shots=(("front", 28, 16), ("back", 208, 18)), zoom=1.0):
        record = oc.export(self.name, [self.seen, self.solid], notes=notes)
        self.solid.obj.hide_render = True
        oc.preview(self.name, [s * zoom for s in record["size_m"]], shots=shots, middle=bl(middle))


# --- the main hall ------------------------------------------------------------------------------
G = 0.6                                   # the ground floor stands on a plinth
F = [G, 4.7, 8.6]
ROOF, PAR = 12.5, 13.35
T = 0.35
WX, EX = -38.5, 26.0                      # the 1936 building
Z0, Z1 = -9.0, 10.0
TX0, TX1, TZ1, TZ0, TT = -13.4, -5.2, 11.6, 4.2, 18.9   # the tower
AX1, AZ0, AZ1, AR = 39.6, -6.2, 8.0, 12.05              # the 1974 end
C0, C1 = -0.7, 2.3                        # the corridor
SX0, SX1 = -11.8, -7.0                    # the main stair


def shell(b):
    lk = b.look
    lk.update(frame="steel_sash")
    # the plinth: one block under the old building, one under the new end, the hall's at the back
    for x0, x1, z0, z1 in ((WX, EX, Z0, Z1), (TX0, TX1, Z1, TZ1), (-36.0, -15.0, -13.4, Z0), (EX, AX1, AZ0, AZ1)):
        b.box(((x0 + x1) / 2, (G - 1.5) / 2, (z0 + z1) / 2), (x1 - x0, G + 1.5, z1 - z0), "limestone", solid=True, faces={"top": "terrazzo"})

    # front, west of the tower: three great triple windows a floor, for the drawing boards
    west = [win(x, 5.4, y + 0.9, y + 3.35, bars=5, rails=2) for y in F for x in (-34.6, -27.9, -20.4)]
    west = [w for w in west if not (w[0] == -20.4 and w[2] < 3)] + [win(-22.2, 1.5, 1.6, 3.95), win(-18.4, 1.5, 1.6, 3.95)]
    b.face("x", Z1 - T / 2, 1, WX, TX0, G, PAR, "buff_brick", west, thick=T)
    for x in (-38.0, -31.25, -24.2, -16.9):
        b.box((x, (F[1] + ROOF) / 2, Z1 + 0.08), (0.9, ROOF - F[1] + 0.2, 0.2), "limestone")
        b.box((x, ROOF + 0.35, Z1 + 0.1), (1.2, 0.5, 0.28), "limestone")
    # front, east of the tower: single windows, spaced as the rooms wanted them
    xs = (-3.2, -0.6, 2.0, 5.4, 9.8, 12.2, 14.6, 18.6, 21.0, 24.3)
    east = [win(x, 1.45, y + 0.95, y + 3.2) for y in F for x in xs if not (y == G and x in (18.6, 21.0))]
    east.append(win(19.8, 3.9, G + 0.95, G + 3.2, bars=3))
    b.face("x", Z1 - T / 2, 1, TX1, EX, G, PAR, "buff_brick", east, thick=T)
    b.box((16.8, F[1] - 0.2, Z1 + 0.03), (18.4, 0.3, 0.1), "limestone")
    b.box((7.6, 7.0, Z1 + 0.05), (0.5, 11.6, 0.16), "buff_dark")                 # one flat buttress, where the wing was joined on
    for x in (2.0, 21.0):
        b.box((x, F[2] + 1.25, Z1 + 0.22), (0.8, 0.5, 0.5), "concrete")          # window coolers, put in by the staff

    # the tower
    twz = TZ1 - T / 2
    b.face("x", twz, 1, TX0, TX1, G, TT, "buff_brick", [
        door(-9.5, 2.6, G, 3.3), win(-9.5, 2.6, 5.4, 8.1, bars=2, rails=3), win(-9.5, 2.6, 9.3, 12.0, bars=2, rails=3),
        win(-12.2, 0.8, 1.6, 3.3, 0), win(-6.6, 0.8, 1.6, 3.3, 0)], thick=T)
    b.face("z", TX0 + T / 2, -1, Z1, TZ1 - T, G, ROOF, "buff_brick", thick=T)
    b.face("z", TX1 - T / 2, 1, Z1, TZ1 - T, G, ROOF, "buff_brick", thick=T)
    b.face("z", TX0 + T / 2, -1, TZ0, TZ1 - T, ROOF, TT, "buff_brick", [win(9.2, 0.7, 13.6, 14.9, 0)], thick=T)
    b.face("z", TX1 - T / 2, 1, TZ0, TZ1 - T, ROOF, TT, "buff_brick", thick=T)
    b.face("x", TZ0 + T / 2, -1, TX0 + T, TX1 - T, ROOF, TT, "buff_brick", [door(-7.0, 1.1, ROOF, ROOF + 2.1, "shut", 1)], thick=T)
    for x, w in ((-11.35, 0.7), (-7.65, 0.7)):                                    # limestone piers beside the door, up to the clock
        b.box((x, 7.9, TZ1 + 0.1), (w, 14.6, 0.3), "limestone")
    b.box((-9.5, 3.95, TZ1 + 0.22), (3.0, 0.75, 0.5), "limestone")
    b.box((-9.5, 3.95, TZ1 + 0.5), (2.6, 0.5, 0.06), "sign_panel")
    b.box((-9.5, 12.75, TZ1 + 0.06), (3.0, 0.9, 0.2), "limestone")
    b.box((-9.5, 8.7, TZ1 + 0.04), (3.0, 0.5, 0.14), "buff_dark")
    b.clock((-9.5, 16.3, TZ1), 1.45, 0.2)
    b.clock((TX0, 16.3, 7.9), 1.45, 0.2, along="z")
    b.ring(TX0, TX1, TZ0, TZ1, TT, TT + 0.3, 0.18, "limestone", solid=True)
    b.floor(TX0 + T, TX1 - T, TZ0 + T, TZ1 - T, TT, "roof", under=None)
    b.hip(TX0 + 1.1, TX1 - 1.3, TZ0 + 1.0, TZ1 - 1.0, TT, 1.7, 2.2, 1.4, "copper", dx=-0.3)
    b.drum((-9.6, 7.9), [(TT + 1.6, 0.07), (TT + 6.2, 0.04)], 6, "iron")

    # west end
    b.face("z", WX + T / 2, -1, Z0, Z1 - T, G, PAR, "buff_brick",
           [win(6.6, 1.45, y + 0.95, y + 3.2) for y in F] + [win(0.8, 1.6, y + 0.95, y + 3.2) for y in F[1:]] +
           [win(-5.0, 1.45, F[2] + 0.95, F[2] + 3.2)], thick=T)
    b.box((WX - 0.05, 6.5, -5.0), (0.1, 2.0, 1.45), "buff_dark", faces={"right": "bricked"})                  # a window bricked up when the stage lights came
    # back: the assembly hall below on the west, windows over it, the plain east half
    up = [win(x, 1.45, y + 0.95, y + 3.2) for y in F[1:] for x in (-35.2, -31.6, -28.8, -24.4, -21.6, -17.4)]
    b.face("x", Z0 + T / 2, -1, WX, -36.0, G, PAR, "buff_brick", thick=T)
    b.face("x", Z0 + T / 2, -1, -36.0, -15.0, 4.45, PAR, "buff_brick", up, thick=T)
    bx = [(-13.4, 1.0), (-4.4, 0.8), (-1.6, 0.8), (3.2, 1.6), (6.4, 1.6), (9.6, 1.6), (17.8, 1.6), (22.4, 1.6)]
    back = [win(x, w, y + (0.95 if w > 1 else 1.7), y + 3.2) for y in F for x, w in bx if not (y == G and x in (-13.4, 17.8))]
    back += [win(-9.4, 1.9, 2.9 + d, 5.6 + d, bars=2, rails=3) for d in (0.0, 3.9)] + [door(17.8, 1.8, G, G + 2.4, "shut")]
    b.face("x", Z0 + T / 2, -1, -15.0, EX, G, PAR, "buff_brick", back, thick=T)
    b.box((17.8, G - 0.1, Z0 - 0.9), (3.4, 0.2, 1.8), "concrete", solid=True)     # the boiler man's dock
    b.box((17.8, (G - 0.2 - 1.0) / 2, Z0 - 0.9), (3.2, G + 0.8, 1.6), "concrete")
    b.flight("x", Z0 - 1.6, Z0 - 0.3, 21.0, -1, 0.0, G, "concrete", run=1.5, ground=True)
    b.box((14.1, 8.0, Z0 - 0.65), (1.9, 19.0, 1.3), "buff_dark", solid=True)       # the boiler's chimney
    b.box((14.1, 17.6, Z0 - 0.65), (2.2, 0.35, 1.6), "limestone", solid=True)
    # east end wall: old brick above the lower new roof, a doorway a floor in the corridor
    b.face("z", EX - T / 2, 1, Z0 + T, Z1 - T, G, PAR, "buff_brick", [door(0.8, 2.2, y, y + 2.5, "void") for y in F], thick=T)
    b.ring(WX, EX, Z0, Z1, PAR, PAR + 0.16, 0.08, "limestone", solid=True)
    b.ring(WX, EX, Z0, Z1, F[1] - 0.45, F[1] - 0.15, 0.06, "limestone", skip="es")
    b.box(((WX + TX0) / 2, F[1] - 0.3, Z1 + 0.03), (TX0 - WX, 0.3, 0.12), "limestone")
    b.box((16.8, ROOF - 0.15, Z1 + 0.04), (18.4, 0.35, 0.1), "buff_dark")

    # the assembly hall's own walls and roof
    hz = -13.4
    b.face("x", hz + T / 2, -1, -36.0, -15.0, G, 6.0, "buff_brick",
           [win(x, 1.7, 1.9, 4.9, bars=1, rails=3) for x in (-33.4, -30.2, -27.0, -21.6)] + [door(-17.6, 1.6, G, G + 2.3)], thick=T)
    b.face("z", -36.0 + T / 2, -1, hz + T, Z0, G, 6.0, "buff_brick", thick=T)
    b.face("z", -15.0 - T / 2, 1, hz + T, Z0, G, 6.0, "buff_brick", [win(-11.0, 1.2, 1.9, 4.1)], thick=T)
    b.floor(-36.0 + T, -15.0 - T, hz + T, Z0, 5.5, "roof", under="ceiling")
    b.ring(-36.0, -15.0, hz, Z0, 6.0, 6.14, 0.07, "limestone", skip="s", solid=True)
    b.box((-24.2, 3.0, hz - 0.12), (0.8, 6.0, 0.3), "buff_dark")
    b.flight("z", -18.7, -16.5, hz - 1.5, 1, 0.0, G, "concrete", run=1.5, ground=True, riser=0.15)   # out to the back

    # the 1974 end: a concrete frame, dark brick below ribbon windows, a slab for a roof
    lk.update(frame="bronze", sill=None, head=None)
    rib = [win(33.9, 9.6, y + 1.1, y + 2.9, bars=6, rails=0) for y in F[1:]] + [win(35.6, 6.4, G + 1.1, G + 2.9, bars=4, rails=0)]
    b.face("x", AZ1 - T / 2, 1, EX, AX1, G, AR, "buff_dark", rib + [door(28.4, 1.9, G, G + 2.4)], thick=T)
    b.face("x", AZ0 + T / 2, -1, EX, AX1, G, AR, "buff_dark", [win(30.4, 7.0, y + 1.1, y + 2.9, bars=4, rails=0) for y in F], thick=T)
    b.face("z", AX1 - T / 2, 1, AZ0 + T, AZ1 - T, G, AR, "buff_dark",
           [win(-3.4, 1.0, 2.2, 11.2, bars=0, rails=7)] + [win(4.6, 3.6, y + 1.1, y + 2.9, bars=2, rails=0) for y in F[1:]], thick=T)
    for x in (EX + 0.45, 28.7 + 1.3, 34.4, AX1 - 0.3):
        for z, s in ((AZ1, 1), (AZ0, -1)):
            if not (s > 0 and x == 30.0):
                b.box((x, (AR - 1.0) / 2, z + s * 0.12), (0.5, AR + 1.0, 0.32), "concrete")
    for y in F[1:]:
        b.ring(EX, AX1, AZ0, AZ1, y - 0.35, y + 0.05, 0.1, "concrete", skip="w")
    b.box(((EX + AX1) / 2 + 0.2, AR + 0.2, (AZ0 + AZ1) / 2), (AX1 - EX + 0.4, 0.4, AZ1 - AZ0 + 1.6), "concrete", solid=True)
    lk.update(frame="steel_sash", sill="limestone", head="limestone")


def grounds(b):
    # the steps, 6 m wide, a cheek wall each side, one of them with the lamp that still works
    b.box((-9.3, G / 2 - 0.3, TZ1 + 0.65), (6.4, G + 0.6, 1.3), "limestone", solid=True, faces={"top": "concrete"})
    b.flight("z", -12.3, -6.4, TZ1 + 2.9, -1, 0.0, G, "limestone", run=1.6, ground=True, riser=0.15)
    b.box((-12.75, 0.4, TZ1 + 1.7), (0.6, 1.8, 3.2), "limestone", solid=True)
    b.box((-6.15, 0.4, TZ1 + 2.35), (0.5, 1.8, 1.9), "limestone", solid=True)
    b.box((-12.75, 1.9, TZ1 + 2.7), (0.12, 1.2, 0.12), "iron")
    b.box((-12.75, 2.65, TZ1 + 2.7), (0.42, 0.42, 0.42), "lamp")
    # the ramp, 1 in 13, along the east wing
    pts = [(-6.1, TZ1), (-6.1, TZ1 + 1.3), (1.9, TZ1 + 1.3), (1.9, TZ1)]
    b.slab(pts, -0.3, G, "concrete", solid=True, top_y=[G, G, 0.02, 0.02], bottom_y=[-0.3] * 4)
    b.rail((-5.9, TZ1 + 1.24), (1.9, TZ1 + 1.24), G, y1=0.02)
    b.box((-1.4, 0.45, Z1 + 0.75), (6.6, 0.9, 0.9), "hedge", solid=True)
    b.box((14.0, 0.4, Z1 + 0.9), (17.0, 0.8, 1.0), "hedge", solid=True)
    b.box((-30.8, 0.35, Z1 + 0.8), (12.6, 0.7, 0.9), "hedge", solid=True)
    b.box((-19.0, 0.5, Z1 + 0.85), (6.0, 1.0, 1.0), "hedge", solid=True)
    b.slab([(-16.5, 15.0), (6.5, 15.0), (6.5, TZ1 + 1.3), (-5.5, TZ1 + 1.3), (-5.5, TZ1), (-14.5, TZ1), (-16.5, TZ1 + 1.4)], -0.1, 0.03, "concrete")
    b.bench(8.0, 13.6, 2.2)
    b.bike_rack(12.2, 13.4, 6)
    b.bench(-20.5, 13.2, 1.8)
    # the new end's door, and the way out of the assembly hall
    b.box((28.4, G / 2 - 0.3, AZ1 + 0.6), (2.8, G + 0.6, 1.2), "concrete", solid=True)
    b.flight("z", 27.0, 29.8, AZ1 + 2.8, -1, 0.0, G, "concrete", run=1.6, ground=True, riser=0.15)
    b.rail((29.72, AZ1 + 1.2), (29.72, AZ1 + 2.8), G, y1=0.0)
    b.box((28.6, 3.35, AZ1 + 0.9), (4.2, 0.22, 1.8), "concrete", solid=True)


def inside(b):
    CH = 3.85                                                     # rooms are this high, floor to slab
    # upper floors and roofs, holes for the two stairs
    ah = b.dogleg("z", 35.2, 39.1, C0, -1, F[0], F[1], "concrete", land=1.3, up_first="hi")
    b.dogleg("z", 35.2, 39.1, C0, -1, F[1], F[2], "concrete", land=1.3, up_first="hi")
    mh = b.dogleg("z", SX0, SX1, C0, -1, F[0], F[1], "terrazzo", land=1.5, well=0.4)
    b.dogleg("z", SX0, SX1, C0, -1, F[1], F[2], "terrazzo", land=1.5, well=0.4, up_first="lo")
    for y, m in ((F[1], "lino"), (F[2], "lino")):
        b.floor(WX + T, EX - T, Z0 + T, Z1 - T, y, m, holes=[mh])
        b.floor(TX0 + T, TX1 - T, Z1 - T, TZ1 - T, y, m)
        b.floor(EX - T, AX1 - T, AZ0 + T, AZ1 - T, y, m, holes=[ah])
    b.floor(WX + T, EX - T, Z0 + T, Z1 - T, ROOF, "roof")
    b.floor(TX0 + T, TX1 - T, Z1 - T, TZ1 - T, ROOF, "roof")
    for sx0, sx1, h in ((SX0, SX1, "lo"), (35.2, 39.1, "hi")):    # the top floor's rail round the empty flight
        mid = (sx0 + sx1) / 2
        a, c = (sx0, mid) if h == "lo" else (mid, sx1)
        b.rail((a, C0 + 0.05), (c, C0 + 0.05), F[2])

    # the corridor, both walls, three floors; doors where the rooms are
    south = {0: [(-28.5, 1.1), (-15.8, 1.4), (-9.3, 7.4), (-2.6, 1.8), (10.2, 1.1), (23.2, 1.1)],
             1: [(-36.2, 1.1), (-23.0, 1.1), (-9.3, 2.2), (-3.8, 1.1), (6.0, 1.1), (15.6, 1.1), (24.4, 1.1)],
             2: [(-28.0, 1.1), (-14.8, 1.1), (-9.3, 7.4), (0.4, 1.1), (8.6, 1.1), (22.0, 1.1)]}
    north = {0: [(-20.6, 2.0), (-9.4, 5.0), (-5.6, 1.1), (-1.2, 1.1), (1.8, 1.1), (13.0, 1.1)],
             1: [(-34.0, 1.1), (-20.0, 1.1), (-9.4, 5.0), (-5.6, 1.1), (1.8, 1.1), (18.4, 1.1)],
             2: [(-30.0, 1.1), (-16.0, 1.1), (-9.4, 5.0), (-3.0, 1.1), (6.4, 1.1), (13.8, 1.1), (24.0, 1.1)]}
    for i, y in enumerate(F):
        top = y + CH if i < 2 else ROOF - 0.25
        for z, d in ((C1, south[i]), (C0, north[i])):
            b.wall("x", z, WX + T, EX - T, top, "plaster", gaps=[(x, w, y, y + (2.3 if w < 4 else 3.0)) for x, w in d], bottom=y)
        for x in (SX0 - 0.1, SX1 + 0.1):                           # the stair's own walls
            b.wall("z", x, Z0 + T, C0, top, "plaster", bottom=y)
        b.lights([(x, 0.8) for x in (-33.0, -22.0, -9.4, 4.0, 14.0, 23.0)], top, 1.8, 0.25)
    walls = {0: ((C1, Z1 - T), (-26.0, TX0, TX1, 8.0), (C0, Z0 + T), (-14.6, 0.0, 11.4)),
             1: ((C1, Z1 - T), (-24.6, TX0, TX1, 11.0), (C0, Z0 + T), (-27.0, -3.6, 9.2)),
             2: ((C1, Z1 - T), (-16.2, 4.8, 17.4), (C0, Z0 + T), (-22.6, 1.0, 11.4, 21.0))}
    for i, (sz, sx, nz, nx) in walls.items():
        top = F[i] + CH if i < 2 else ROOF - 0.25
        for x in sx:
            b.wall("z", x, sz[0], sz[1] + (T if x in (TX0, TX1) else 0.0), top, "plaster", bottom=F[i])
        for x in nx:
            b.wall("z", x, nz[1], nz[0], top, "plaster", bottom=F[i])

    # ground floor, west front: a classroom, then the registrar behind a counter
    b.classroom(WX + T, -26.1, C1 + 0.1, Z1 - T, G, "-x", 4, 2)
    b.box((-19.2, G + 0.55, 5.4), (8.6, 1.1, 0.7), "wood", solid=True)
    b.box((-19.2, G + 1.13, 5.4), (8.8, 0.06, 0.85), "limestone")
    for x in (-22.0, -17.6):
        b.table(x, 8.0, 1.6, 0.8, G)
        b.chair(x, 8.75, G, "-z", "seat")
    for x in (-25.2, -24.6):
        b.box((x, G + 0.7, 9.2), (0.5, 1.4, 0.6), "steel_sash", solid=True, faces={"back": "cabinet", "front": "cabinet"})       # filing cabinets
    b.bench(-23.6, 3.0, 2.4, y=G)
    # the lobby: a glass case of prizes for welding, a notice board, two benches
    b.box((-13.0, G + 1.1, 6.6), (0.5, 2.2, 3.4), "wood", solid=True, faces={"left": "prizes"})
    b.box((-5.33, G + 1.6, 5.8), (0.06, 1.2, 2.6), "sign_panel", faces={"right": "notices"})
    b.bench(-5.7, 8.6, 2.4, along="z", y=G)
    # the lounge, east of the lobby
    for x, z in ((-2.6, 5.0), (1.0, 7.6), (4.6, 4.8)):
        b.table(x, z, 1.2, 1.2, G, top="limestone")
        for dx, f in ((-0.95, "+x"), (0.95, "-x")):
            b.chair(x + dx, z, G, f, "seat")
    b.box((6.9, G + 0.95, 9.0), (1.9, 1.9, 0.8), "seat", solid=True, faces={"front": "machine", "back": "machine"})               # the drinks machine
    b.classroom(8.1, EX - T, C1 + 0.1, Z1 - T, G, "+x", 5, 2)
    # the assembly hall: a low stage at the west, rows of seats, the back pillars
    b.wall("z", -36.0 + 0.08, Z0, C0, G + CH, "plaster", bottom=G)
    b.box((-33.6, G + 0.35, -7.0), (4.4, 0.7, 11.8), "wood", solid=True)
    b.box((-31.1, G + 0.18, -3.0), (0.6, 0.36, 1.6), "wood", solid=True)
    b.slab([(-30.4, -3.8), (-30.4, -2.2), (-31.4, -2.2), (-31.4, -3.8)], G, G + 0.7, b.first, solid=True, seen=False,
           top_y=[G, G, G + 0.7, G + 0.7], bottom_y=[G - 0.1] * 4)
    for x in (-29.0, -22.0):
        b.box((x, G + CH / 2, Z0 + T / 2), (0.6, CH, 0.6), "plaster", solid=True)
    b.box((-25.5, 4.45, Z0 + T / 2), (21.0, 0.3, 0.45), "plaster")
    for i in range(6):
        x = -27.4 + i * 1.55 + (0.5 if i > 3 else 0.0)
        for z, w in ((-10.9, 2.8), (-5.4, 5.0)):
            b.box((x, G + 0.23, z), (0.5, 0.46, w), "seat", faces={"right": "none"})
            b.box((x + 0.24, G + 0.46, z), (0.08, 0.92, w), "seat", faces={"front": "none", "back": "none"})
            b.hit((x + 0.05, G + 0.45, z), (0.6, 0.9, w))
    b.box((-35.6, G + 2.4, -7.0), (0.12, 2.6, 9.0), "seat", faces={"left": "curtain", "right": "curtain"})                        # the curtain
    # washrooms
    for x in (-4.9, -3.4, -1.9):
        b.box((x, G + 1.0, -7.4), (0.06, 1.9, 2.2), "limestone", solid=True)
    b.box((-3.4, G + 0.8, -1.05), (3.2, 0.14, 0.45), "limestone")
    b.classroom(0.1, 11.3, Z0 + T, C0 - 0.1, G, "-x", 4, 1)
    for x in (13.4, 16.2, 19.8, 23.0):                                             # the electrical laboratory's benches
        b.table(x, -4.2, 1.1, 3.6, G, high=0.92)
        b.box((x, G + 1.12, -4.2), (0.3, 0.4, 3.0), "steel_sash")
    # the new end: a computer room with the stair beside it
    b.wall("z", 34.9, AZ0 + T, C0, F[1] - 0.25, "plaster", bottom=G)
    for z in (-4.4, -2.6):
        b.table(30.4, z, 6.2, 0.8, G, top="limestone")
        for x in (28.2, 30.0, 31.8):
            b.box((x, G + 0.98, z), (0.5, 0.42, 0.3), "iron", faces={"front": "screen"})
    for x in (32.0, 36.0):
        b.table(x, 5.2, 1.4, 1.4, G, top="limestone")
        b.chair(x, 6.2, G, "-z", "seat")
    # upstairs: two drawing offices on the west front, a few classrooms, the rest is bare rooms
    b.classroom(WX + T, -24.7, C1 + 0.1, Z1 - T, F[1], "-x", 4, 2, top="limestone")
    b.classroom(TX1 + 0.1, 10.9, C1 + 0.1, Z1 - T, F[1], "+x", 5, 2)
    b.classroom(-3.5, 9.1, Z0 + T, C0 - 0.1, F[1], "-x", 4, 1)
    for x in (-35.0, -31.0, -27.0, -21.5):
        b.table(x, 6.4, 1.2, 4.6, F[2], top="limestone", high=0.95)
    b.classroom(4.9, 17.3, C1 + 0.1, Z1 - T, F[2], "-x", 4, 2)
    for y in F[1:]:
        for z in (-4.0, 5.0):
            b.table(30.2, z, 6.0, 1.0, y, top="limestone")


def roofs(b):
    b.box((-30.0, ROOF + 0.7, -2.0), (3.4, 1.4, 2.4), "concrete", solid=True)      # the air handler, 1981
    b.box((-26.8, ROOF + 0.35, -2.0), (3.2, 0.5, 0.8), "concrete", solid=True)      # its duct
    for x, z in ((2.0, -3.0), (5.0, 4.6), (19.6, -5.4)):
        b.box((x, ROOF + 0.5, z), (0.5, 1.0, 0.5), "iron", solid=True)
    b.gable((13.0, ROOF + 0.35, 1.0), (7.0, 2.6), 0.9, "glass", ends="steel_sash")   # the skylight over the corridor
    b.box((13.0, ROOF + 0.17, 1.0), (7.2, 0.36, 2.8), "limestone", solid=True)
    b.box((33.0, AR + 1.2, 0.0), (4.2, 1.6, 3.0), "bronze", solid=True)
    b.drum((-25.0, -11.2), [(5.5, 0.35), (6.5, 0.35), (6.55, 0.6), (6.8, 0.0)], 8, "iron")


def build():
    import oc_college as cl                # (it takes Hall from this file, so not at the top)
    e, paint = 0.1, {"clock": cl.clock(COLOURS["limestone"][0], COLOURS["dial"][0]), "bricked": cl.bricked(COLOURS["buff_dark"][0]), "prizes": cl.prizes(COLOURS["wood"][0]),
                     "notices": cl.notices(), "machine": cl.machine("#a8443a"), "curtain": cl.curtain(COLOURS["seat"][0]), "screen": cl.screen(),
                     "cabinet": cl.cabinet(COLOURS["steel_sash"][0])}
    b = cl.Painted(NAME, COLOURS, "buff_brick", seed=36, paint=paint, window="hall",
                   indoors=[(WX + e, EX, Z0 + e, Z1 - e, 0.0, ROOF - 0.1), (TX0 + e, TX1 - e, Z1 - 0.2, TZ1 - e, 0.0, ROOF - 0.1),
                            (-36.0 + e, -15.0 - e, -13.4 + e, Z0 + 0.2, 0.0, 5.4), (EX - 0.2, AX1 - e, AZ0 + e, AZ1 - e, 0.0, AR - 0.05)])
    shell(b)
    grounds(b)
    inside(b)
    roofs(b)
    b.finish("Oxgate's second college, the main hall: the front door on Main. 80 x 30 m, three storeys on a 0.6 m plinth, parapet "
             "13.4 m, clock tower 20.9 m. Buff brick and limestone of 1936 with a concrete-framed 1974 end on the east. Way in up the "
             "front steps or a 1 in 13 ramp through a 2.6 m door; a second door in the 1974 end and one out of the assembly hall. "
             "Corridor the whole length on every floor, two stairs a player can climb (drawn as steps, solid as ramps). Clock dials on "
             "the +Z and -X faces only. Blank sign boards (sign_panel).", middle=(0.0, 7.0, 0.0))


if __name__ == "__main__":
    build()
