"""A house with its rooms, for the homes on Oxgate's lanes (Sawmill Lane and the river): walls with their
windows and doors cut and trimmed, roofs with the ridge anywhere, stairs a body can climb, and plain
furniture. Each house's script says where things go; nothing here decides a plan, so no two come out alike.

In the game's axes (art/lib/oc_game.py): x east, y up, z south, a house's front to +z.

    h = Home("oxgate_x", {"wall": "#..", ...})      h.m["wall"] is a material
    h.shell("x", S, 1, W, E, 0.45, 3.1, "wall", "plaster", [win(...), door(...)])
    h.inner("z", 2.0, N, S, 0.45, 3.1, [(mid, width)])
    h.roof(...); h.stairs(...); h.room("kitchen", x, z); h.done(notes, shots)

A wall's `face` is its outer face; `out` is +1 when that looks towards +x or +z. Everything a body meets is
solid; laps, trims, glass bars, curtains, door leaves and small things on tables are only drawn.
"""
import json
import math
import os

import bmesh

import oc_build as oc
from oc_game import Build, bl, wall_pieces

T = 0.22            # outer walls
IT = 0.12           # inner walls
SHINY = ("glass", "steel", "white", "tin", "roof_tin", "dark_glass")


def win(mid, width, sill, head, **k):
    """A window: bars (upright), rail (the sash's middle), frame, shutters, curtain (a role each)."""
    return dict(k, kind="win", mid=mid, w=width, y0=sill, y1=head)


def door(mid, width, base, height=2.15, **k):
    """A doorway out: leaf (role, or None for a bare opening), hinge (-1/+1: which side), swing (degrees in)."""
    return dict(k, kind="door", mid=mid, w=width, y0=base, y1=base + height)


class Seen(oc.Part):
    """The drawn part, with a list of flat strips (a siding's lines) added after the rest is turned outwards: two
    triangles each, where a box is twelve, and a boarded house has four hundred."""

    def __init__(self, name):
        super().__init__(name)
        self.strips = []

    def finish(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        for corners, mat in self.strips:
            f = self.bm.faces.new([self._v(*c) for c in corners])
            f.material_index = self._slot(mat)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(self.mesh)
        self.bm.free()
        self.mesh.update()
        return self


class Home(Build):
    def __init__(self, name, colours, first="wall"):
        oc.reset()
        super().__init__(name)
        import bpy
        bpy.data.objects.remove(self.seen.obj)
        self.seen = Seen(name)
        self.m = {r: oc.mat(r, c, rough=0.35 if r in SHINY else 0.88) for r, c in colours.items()}
        self.first = self.m[first]
        self.y = 0.0                 # the floor the furniture stands on
        self.rooms = []

    def mat(self, r):
        return self.m[r] if isinstance(r, str) else r

    # ---- the shell --------------------------------------------------------------------------------
    def put(self, along, u, y, d, su, sy, sd, mat, solid=False, faces=None):
        if along == "x":
            self.box((u, y, d), (su, sy, sd), self.mat(mat), solid=solid, faces=faces)
        else:
            self.box((d, y, u), (sd, sy, su), self.mat(mat), solid=solid, faces=faces)

    def line(self, along, u0, u1, y, face, out, mat, h=0.022):
        """A thin line on a wall's face, two triangles."""
        d = face + out * 0.012
        q = [(u0, y - h / 2), (u1, y - h / 2), (u1, y + h / 2), (u0, y + h / 2)]
        if (out > 0) != (along == "x"):
            q = q[::-1]
        self.seen.strips.append(([bl((u, v, d) if along == "x" else (d, v, u)) for u, v in q], self.mat(mat)))

    def strike(self, along, u, y, d, su, sy, sd):
        """Solid, not drawn."""
        self.hit((u, y, d) if along == "x" else (d, y, u), (su, sy, sd) if along == "x" else (sd, sy, su))

    def shell(self, along, face, out, a, b, y0, y1, skin, inside, holes=(), lap=None, lap_mat=None, thick=T, trim="trim", lap_from=None):
        """An outer wall from a to b with its windows and doors. inside: a role, or [(from, to, role)] room by room.
        lap: the distance between its siding's lines (or a brick's courses), drawn in lap_mat."""
        at = face - out * thick / 2
        gaps = [(o["mid"], o["w"], o["y0"], o["y1"]) for o in holes]
        key = ("front" if out > 0 else "back") if along == "x" else ("left" if out > 0 else "right")
        for s0, s1, role in (inside if isinstance(inside, list) else [(a, b, inside)]):
            s0, s1 = max(s0, a), min(s1, b)
            near = [g for g in gaps if g[0] + g[1] / 2 > s0 and g[0] - g[1] / 2 < s1]
            for p0, p1, q0, q1 in wall_pieces(s0, s1, y0, y1, near):
                faces = {key: self.mat(skin)}
                for end, side in ((abs(p0 - a) < 1e-4, "right" if along == "x" else "back"), (abs(p1 - b) < 1e-4, "left" if along == "x" else "front")):
                    if end:
                        faces[side] = self.mat(skin)                      # the wall's own end, seen at the corner
                self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, at, p1 - p0, q1 - q0, thick, role, solid=True, faces=faces)
        if lap:
            wide = [(o["mid"], o["w"] + 0.24 + (0.9 * o["w"] if o.get("shutters") else 0.0), o["y0"] - 0.1, o["y1"] + 0.16) for o in holes]
            y = (lap_from if lap_from is not None else y0) + lap
            while y < y1 - 0.12:
                for p0, p1, q0, q1 in wall_pieces(a + 0.06, b - 0.06, y - 0.01, y + 0.01, wide):
                    self.line(along, p0, p1, y, face, out, lap_mat)
                y += lap
        for o in holes:
            (self._window if o["kind"] == "win" else self._door)(along, face, out, thick, o, o.get("frame", trim))

    def _window(self, along, face, out, thick, o, trim):
        mid, w, s, t = o["mid"], o["w"], o["y0"], o["y1"]
        yc, hh, at = (s + t) / 2, t - s, face - out * thick / 2
        self.put(along, mid, yc, at, w, hh, 0.05, "glass")
        self.strike(along, mid, yc, at, w, hh, 0.04)
        sash = o.get("sash", trim)
        for sg in (-1, 1):
            self.put(along, mid + sg * (w / 2 - 0.025), yc, at, 0.05, hh, 0.09, sash)
            self.put(along, mid + sg * (w / 2 + 0.05), yc, face + out * 0.015, 0.10, hh, 0.05, trim)
        self.put(along, mid, t - 0.025, at, w, 0.05, 0.09, sash)
        self.put(along, mid, s - 0.04, face + out * 0.03, w + 0.26, 0.08, 0.12, trim)
        self.put(along, mid, s + 0.015, face - out * (thick - 0.02), w + 0.1, 0.03, 0.12, trim)       # the sill inside
        self.put(along, mid, t + 0.065, face + out * 0.02, w + 0.24, 0.13, 0.07, trim)
        if o.get("rail", True):
            self.put(along, mid, yc, at, w, 0.05, 0.08, sash)
        for k in range(1, o.get("bars", 1) + 1):
            self.put(along, mid - w / 2 + k * w / (o.get("bars", 1) + 1), yc, at, 0.035, hh, 0.07, sash)
        if o.get("shutters"):
            sw = w * 0.42
            for sg in o.get("sides", (-1, 1)):
                self.put(along, mid + sg * (w / 2 + 0.12 + sw / 2), yc, face + out * 0.02, sw, hh, 0.04, o["shutters"])
        if o.get("curtain"):
            for sg, part in ((-1, o.get("drawn", (0.26, 0.2))[0]), (1, o.get("drawn", (0.26, 0.2))[1])):
                if part > 0:
                    self.put(along, mid + sg * (w / 2 + 0.06 - part * w / 2), yc + 0.02, face - out * (thick + 0.05), part * w, hh + 0.2, 0.04, o["curtain"])

    def _door(self, along, face, out, thick, o, trim):
        mid, w, s, t = o["mid"], o["w"], o["y0"], o["y1"]
        for f, sg_ in ((face + out * 0.015, 1), (face - out * (thick + 0.015), -1)):
            for sg in (-1, 1):
                self.put(along, mid + sg * (w / 2 + 0.05), (s + t) / 2, f, 0.10, t - s, 0.05, trim)
            self.put(along, mid, t + 0.06, f, w + 0.24, 0.12, 0.06, trim)
        self.put(along, mid, s + 0.012, face - out * thick / 2, w, 0.024, thick + 0.06, o.get("step", trim))
        if o.get("leaf"):
            self.leaf(along, mid + o.get("hinge", 1) * (w / 2 - 0.02), face - out * thick, -out, -o.get("hinge", 1), w - 0.05, s, t - s - 0.03,
                      o["leaf"], o.get("swing", 86), glass=o.get("lite"))

    def leaf(self, along, hinge, at, into, across, w, y0, hgt, mat, swing=86, glass=None):
        """A door standing open: hung at `hinge` on the wall, its free edge turned `swing` degrees from shut (across: the way
        it lies when shut) to the side `into` (+1/-1 on the other axis)."""
        c, s = math.cos(math.radians(swing)), math.sin(math.radians(swing))
        def p(r, y):
            u, d = hinge + across * c * r, at + into * (0.03 + s * r)
            return (u, y, d) if along == "x" else (d, y, u)
        self.beam(p(0, y0 + 0.02 + hgt / 2), p(w, y0 + 0.02 + hgt / 2), 0.045, hgt, self.mat(mat))
        if glass:
            self.beam(p(w * 0.2, y0 + hgt * 0.72), p(w * 0.8, y0 + hgt * 0.72), 0.055, hgt * 0.36, self.mat(glass))
        self.beam(p(w - 0.1, y0 + 1.02), p(w - 0.04, y0 + 1.02), 0.14, 0.05, self.mat("steel"))

    def corner(self, x, z, sx, sz, y0, y1, mat="trim", w=0.13):
        """Boards up an outer corner; sx, sz say which way it looks."""
        self.box((x - sx * w / 2 + sx * 0.012, (y0 + y1) / 2, z + sz * 0.012), (w, y1 - y0, 0.03), self.mat(mat))
        self.box((x + sx * 0.012, (y0 + y1) / 2, z - sz * w / 2 + sz * 0.012), (0.03, y1 - y0, w), self.mat(mat))

    def inner(self, along, at, a, b, y0, y1, doors=(), near="plaster", far=None, thick=IT, head=2.12, trim="trim_in"):
        """A wall between rooms: near is its -x or -z side's colour, far the other's. doors: (middle, width) or
        (middle, width, leaf role, hinge side, which side it opens to)."""
        far = far or near
        gaps = [(d[0], d[1], y0, y0 + head) for d in doors]
        keys = ("back", "front") if along == "x" else ("right", "left")
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, gaps):
            self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, at, p1 - p0, q1 - q0, thick, near, solid=True, faces={keys[1]: self.mat(far)})
        for d in doors:
            for sg in (-1, 1):
                self.put(along, d[0] + sg * (d[1] / 2 + 0.03), y0 + head / 2, at, 0.07, head, thick + 0.05, trim)
            self.put(along, d[0], y0 + head + 0.03, at, d[1] + 0.13, 0.08, thick + 0.05, trim)
            if len(d) > 2:
                self.leaf(along, d[0] + d[3] * (d[1] / 2 - 0.02), at + d[4] * thick / 2, d[4], -d[3], d[1] - 0.05, y0, head - 0.03, d[2])

    def floor(self, x0, z0, x1, z1, y, mat):
        self.box(((x0 + x1) / 2, y + 0.01, (z0 + z1) / 2), (x1 - x0, 0.02, z1 - z0), self.mat(mat))

    def deck(self, x0, z0, x1, z1, y0, y1, mat, solid=True, faces=None):
        """A box by its corners."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), y1 - y0, abs(z1 - z0)), self.mat(mat), solid=solid,
                 faces={k: self.mat(v) for k, v in faces.items()} if faces else None)

    # ---- roofs ------------------------------------------------------------------------------------
    def plane(self, p, q, u0, u1, ridge, thick, mat, solid=True, edge=None, ends=(True, True)):
        """One roof plane: from p to q, each (across, height of its underside), from u0 to u1 along the ridge ("x" or "z")."""
        (a, ya), (c, yc) = p, q
        if ridge == "x":
            out, ys = [(u0, a), (u1, a), (u1, c), (u0, c)], [ya, ya, yc, yc]
        else:
            out, ys = [(a, u0), (a, u1), (c, u1), (c, u0)], [ya, ya, yc, yc]
        area = sum(o[0] * n[1] - n[0] * o[1] for o, n in zip(out, out[1:] + out[:1]))
        if area < 0:
            out, ys = out[::-1], ys[::-1]
        self.slab(out, 0, 0, self.mat(mat), solid=solid, bottom_y=ys, top_y=[y + thick for y in ys])
        if edge:
            low, yl = (p if ya < yc else q)
            s = 1 if low > (c if ya < yc else a) else -1
            self.put(ridge, (u0 + u1) / 2, yl + thick / 2 - 0.02, low + s * 0.012, u1 - u0, thick + 0.08, 0.03, edge)
            for u, sg in [e for e, on in zip(((u0, -1), (u1, 1)), ends) if on]:      # the boards up its ends
                a3 = (u + sg * 0.012, ya + thick / 2 - 0.02, a) if ridge == "x" else (a, ya + thick / 2 - 0.02, u + sg * 0.012)
                b3 = (u + sg * 0.012, yc + thick / 2 - 0.02, c) if ridge == "x" else (c, yc + thick / 2 - 0.02, u + sg * 0.012)
                self.beam(a3, b3, 0.03, thick + 0.08, self.mat(edge))

    def poly(self, pts, y_at, thick, mat, solid=True):
        """A roof plane of any outline: pts [(x, z), ...], y_at(x, z) the height of its underside (keep it flat)."""
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) < 0:
            pts = pts[::-1]
        ys = [y_at(x, z) for x, z in pts]
        self.slab(pts, 0, 0, self.mat(mat), solid=solid, bottom_y=ys, top_y=[y + thick for y in ys])

    def roof(self, ridge, u0, u1, lo, hi, eave_lo, eave_hi, top, top_y, mat, over=0.4, rake=0.35, thick=0.14, edge="trim", solid=True):
        """Two planes that meet at `top` (its place across, height top_y): the walls at lo and hi reach eave_lo and
        eave_hi, so the ridge need not be in the middle nor the eaves level. The planes run `over` past the walls."""
        s_lo, s_hi = (top_y - eave_lo) / (top - lo), (top_y - eave_hi) / (hi - top)
        self.plane((lo - over, eave_lo - s_lo * over), (top, top_y), u0 - rake, u1 + rake, ridge, thick, mat, solid, edge)
        self.plane((hi + over, eave_hi - s_hi * over), (top, top_y), u0 - rake, u1 + rake, ridge, thick, mat, solid, edge)
        self.put(ridge, (u0 + u1) / 2, top_y + thick, top, u1 - u0 + 2 * rake, 0.07, 0.24, mat)

    def peak(self, along, face, out, lo, hi, eave_lo, eave_hi, top, top_y, base, skin, inside, holes=(), lap=None, lap_mat=None, thick=T, prof=None):
        """The wall under a roof's end, from `base` up to its two slopes. Its windows (few, small) are cut by columns.
        prof: [(across, height), ...] from lo to hi instead, for a roof of more than two slopes."""
        d0, d1 = face - out * thick, face
        height = lambda u: eave_lo + (top_y - eave_lo) * (u - lo) / (top - lo) if u <= top else eave_hi + (top_y - eave_hi) * (hi - u) / (hi - top)
        if prof:
            top_y = max(y for _, y in prof)
            def height(u):
                for (u0, y0), (u1, y1) in zip(prof, prof[1:]):
                    if u <= u1 + 1e-9:
                        return y0 + (y1 - y0) * (u - u0) / (u1 - u0)
                return prof[-1][1]
        cuts = sorted({lo, hi, top} | {u for u, _ in prof or []} | {v for o in holes for v in (o["mid"] - o["w"] / 2, o["mid"] + o["w"] / 2)})
        def piece(u0, u1, b0, b1, t0, t1, d0, d1, mat, solid):
            q = [(u0, d0), (u1, d0), (u1, d1), (u0, d1)]
            q = q if along == "x" else [(d, u) for u, d in q]
            bs, ts = [b0, b1, b1, b0], [max(t0, b0), max(t1, b1), max(t1, b1), max(t0, b0)]
            if sum(o[0] * n[1] - n[0] * o[1] for o, n in zip(q, q[1:] + q[:1])) < 0:
                q, bs, ts = q[::-1], bs[::-1], ts[::-1]
            self.slab(q, 0, 0, self.mat(mat), solid=solid, bottom_y=bs, top_y=ts)
        skin_in = out * 0.03
        for u0, u1 in zip(cuts, cuts[1:]):
            hole = next((o for o in holes if o["mid"] - o["w"] / 2 < (u0 + u1) / 2 < o["mid"] + o["w"] / 2), None)
            spans = [(base, None)] if not hole else [(base, hole["y0"]), (hole["y1"], None)]
            for y0, y1 in spans:
                t0, t1 = (height(u0), height(u1)) if y1 is None else (y1, y1)
                if max(t0, t1) - y0 < 0.02:
                    continue
                piece(u0, u1, y0, y0, t0, t1, d0, d1 - skin_in, inside, True)
                piece(u0, u1, y0, y0, t0, t1, d1 - skin_in, d1, skin, False)
        if lap:
            y = base + lap
            while y < top_y - 0.25:
                l = lo + (top - lo) * max(0.0, (y - eave_lo) / (top_y - eave_lo)); r = hi - (hi - top) * max(0.0, (y - eave_hi) / (top_y - eave_hi))
                for p0, p1, q0, q1 in wall_pieces(l + 0.08, r - 0.08, y - 0.01, y + 0.01, [(o["mid"], o["w"] + 0.24, o["y0"] - 0.1, o["y1"] + 0.16) for o in holes]):
                    self.line(along, p0, p1, y, face, out, lap_mat)
                y += lap
        for o in holes:
            self._window(along, face, out, thick, o, o.get("frame", "trim"))

    def wall_gable(self, a, b, wall, back, eave, peak_y, mat, lo, ridge_z, ridge_y, x0, x1, over=0.4, rake=0.35, thick=0.14, edge="trim"):
        """The front half of a roof whose ridge runs along x, with a gable standing in it over the wall from x = a to b:
        lo: the main roof's eave height at the front wall (z = wall); its ridge at ridge_z, ridge_y; it runs x0 to x1."""
        s = (ridge_y - lo) / (wall - ridge_z)
        for u0, u1, o, e in ((x0 - rake, a, over, (True, False)), (a, b, -0.05, None), (b, x1 + rake, over, (False, True))):
            self.plane((wall + o, lo - s * o), (ridge_z, ridge_y), u0, u1, "x", thick, mat, True, edge if e else None, e or (False, False))
        self.roof("z", back, wall, a, b, eave, eave, (a + b) / 2, peak_y, mat, over=0.1, rake=0.0, thick=thick, edge=None)
        for p in (a, b):                                                # its front boards, and the plane carried out over them
            m_ = (a + b) / 2
            sl = (peak_y - eave) / (m_ - a)
            o = p - 0.1 if p == a else p + 0.1
            self.plane((o, eave - sl * 0.1), (m_, peak_y), wall, wall + rake, "z", thick, mat, True, None)
            self.beam((o, eave - sl * 0.1 + thick / 2, wall + rake + 0.015), (m_, peak_y + thick / 2, wall + rake + 0.015), 0.03, thick + 0.1, self.mat(edge))

    def uprights(self, along, face, out, a, b, y0, top_at, holes, mat, step=0.42, w=0.05):
        """Upright strips over the joints of a boarded wall, stopped at its windows; top_at(across) is how high each goes."""
        n = int((b - a) / step)
        for k in range(n + 1):
            u = a + 0.05 + k * (b - a - 0.1) / n
            y, top = y0, top_at(u)
            for o in sorted([o for o in holes if abs(u - o["mid"]) < o["w"] / 2 + 0.13], key=lambda o: o["y0"]) + [None]:
                y1 = min(top, o["y0"] - 0.08) if o else top
                if y1 - y > 0.06:
                    self.put(along, u, (y + y1) / 2, face + out * 0.012, w, y1 - y, 0.024, mat)
                y = o["y1"] + 0.13 if o else y

    # ---- ways up ----------------------------------------------------------------------------------
    def steps(self, along, c, edge, direction, width, top, n, mat, run=0.30, ground=0.0):
        """n solid treads falling from a deck at `top`, away from its edge (n + 1 equal risers). along: the way you climb."""
        for k in range(n):
            y = ground + (top - ground) * (n - k) / (n + 1)
            e = edge + direction * (run * k + run / 2)
            self.put("x" if along == "z" else "z", c, (y + ground - 0.4) / 2, e, width, y - ground + 0.4, run, mat, solid=True)

    def stairs(self, along, c, width, foot, head, y0, y1, n, mat, side=None, open_under=False):
        """A flight inside: n risers from `foot` to `head`; drawn as steps, solid as one slope through their nosings."""
        run = (head - foot) / n
        for k in range(1, n):
            t = y0 + (y1 - y0) * k / n
            lo = t - 0.05 if open_under else y0
            self.put("x" if along == "z" else "z", c, (lo + t) / 2, foot + run * (k + 0.5), width, t - lo, abs(run) + (0.03 if open_under else 0), side or mat,
                     faces={"top": self.mat(mat)})
        a, b_ = foot, head - run * 0.0
        q = [(c - width / 2, a), (c + width / 2, a), (c + width / 2, b_), (c - width / 2, b_)]
        q = q if along == "z" else [(z, x) for x, z in q]
        tops = [y0 + 0.01, y0 + 0.01, y1, y1]
        bots = [y0 - 0.1, y0 - 0.1, y1 - 0.22, y1 - 0.22] if open_under else [y0 - 0.1] * 4
        if sum(o[0] * n_[1] - n_[0] * o[1] for o, n_ in zip(q, q[1:] + q[:1])) < 0:
            q, tops, bots = q[::-1], tops[::-1], bots[::-1]
        self.slab(q, 0, 0, self.first, solid=True, seen=False, bottom_y=bots, top_y=tops)

    def rail(self, a, b, y, mat, h=0.92, post=0.07, gap=0.16, bars=0.035, solid=True, yb=None):
        """A rail from a to b ((x, z) each) standing on y (and yb at b), with its uprights."""
        yb = y if yb is None else yb
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / gap))
        self.beam((a[0], y + h, a[1]), (b[0], yb + h, b[1]), post, post, self.mat(mat))
        for k in range(1, n):
            f = k / n
            y_ = y + (yb - y) * f
            self.box((a[0] + f * (b[0] - a[0]), y_ + h / 2, a[1] + f * (b[1] - a[1])), (bars, h, bars), self.mat(mat))
        if solid:
            self.beam((a[0], y + h / 2, a[1]), (b[0], yb + h / 2, b[1]), 0.07, h + 0.06, self.first, solid=True, seen=False)

    def post(self, x, z, y0, y1, w, mat, solid=True):
        self.box((x, (y0 + y1) / 2, z), (w, y1 - y0, w), self.mat(mat), solid=solid)

    def turned(self, x, z, profile, sides, mat, solid=None):
        """A turned shape standing at (x, z): profile [(y, radius), ...]; solid = (width, y0, y1) for a plain box of solid."""
        self.seen.lathe((x, -z), profile, sides, [self.mat(q) for q in mat] if isinstance(mat, (list, tuple)) else self.mat(mat))
        if solid:
            self.hit((x, (solid[1] + solid[2]) / 2, z), (solid[0], solid[2] - solid[1], solid[0]))

    # ---- furniture: (x, z) is the middle of a piece's back, `face` the way it looks (n, s, e, w) -------
    def bit(self, x, z, face, u, y, v, su, sy, sv, mat, solid=False):
        """A box of a piece: u to its side, v out from its back, y from the floor to the box's middle."""
        dx, dz = {"s": (u, v), "n": (-u, -v), "e": (v, -u), "w": (-v, u)}[face]
        turn = face in "ew"
        self.box((x + dx, self.y + y, z + dz), (sv if turn else su, sy, su if turn else sv), self.mat(mat), solid=solid)

    def sofa(self, x, z, face, w, mat, arm=0.16):
        self.bit(x, z, face, 0, 0.22, 0.44, w, 0.42, 0.82, mat, True)
        self.bit(x, z, face, 0, 0.63, 0.12, w, 0.42, 0.22, mat, True)
        for s in (-1, 1):
            self.bit(x, z, face, s * (w / 2 - arm / 2), 0.52, 0.46, arm, 0.22, 0.78, mat)

    def bed(self, x, z, face, w, cover, wood="wood", length=2.0, sheet="white"):
        self.bit(x, z, face, 0, 0.24, length / 2 + 0.05, w, 0.44, length, cover, True)
        self.bit(x, z, face, 0, 0.45, 0.32, w - 0.02, 0.06, 0.5, sheet)
        for s in ((-1, 1) if w > 1.2 else (0,)):
            self.bit(x, z, face, s * w / 4, 0.53, 0.3, min(0.62, w * 0.42 if s else w * 0.7), 0.12, 0.36, sheet)
        self.bit(x, z, face, 0, 0.5, 0.025, w + 0.06, 1.0, 0.05, wood)

    def table(self, x, z, w, d, mat="wood", h=0.76):
        """By its middle."""
        self.box((x, self.y + h - 0.03, z), (w, 0.06, d), self.mat(mat))
        for sx in (-1, 1):
            for sz in (-1, 1):
                self.box((x + sx * (w / 2 - 0.06), self.y + h / 2 - 0.03, z + sz * (d / 2 - 0.06)), (0.06, h - 0.06, 0.06), self.mat(mat))
        self.hit((x, self.y + h / 2, z), (w, h, d))

    def chair(self, x, z, face, mat="wood"):
        self.bit(x, z, face, 0, 0.44, 0.21, 0.42, 0.05, 0.42, mat, True)
        self.bit(x, z, face, 0, 0.7, 0.02, 0.42, 0.5, 0.04, mat)
        for s in (-1, 1):
            self.bit(x, z, face, s * 0.18, 0.21, 0.03, 0.04, 0.42, 0.04, mat)
            self.bit(x, z, face, s * 0.18, 0.21, 0.39, 0.04, 0.42, 0.04, mat)

    def counter(self, x, z, face, w, front="cabinet", top="wood", sink=None, doors=True):
        self.bit(x, z, face, 0, 0.44, 0.3, w, 0.88, 0.58, front, True)
        self.bit(x, z, face, 0, 0.9, 0.31, w + 0.02, 0.04, 0.63, top)
        n = max(1, int(w / 0.55))
        if doors:
            for k in range(1, n):
                self.bit(x, z, face, -w / 2 + k * w / n, 0.44, 0.593, 0.02, 0.74, 0.01, top)
        if sink is not None:
            self.bit(x, z, face, sink, 0.925, 0.32, 0.6, 0.02, 0.42, "steel")
            self.bit(x, z, face, sink, 1.03, 0.09, 0.04, 0.22, 0.04, "steel")

    def cupboard(self, x, z, face, w, front="cabinet", y=1.45, h=0.62):
        self.bit(x, z, face, 0, y + h / 2, 0.17, w, h, 0.32, front)

    def cooker(self, x, z, face, mat="white"):
        self.bit(x, z, face, 0, 0.45, 0.31, 0.62, 0.9, 0.6, mat, True)
        self.bit(x, z, face, 0, 0.91, 0.33, 0.56, 0.02, 0.48, "dark")
        self.bit(x, z, face, 0, 0.42, 0.615, 0.46, 0.34, 0.01, "dark")
        self.bit(x, z, face, 0, 1.0, 0.04, 0.62, 0.2, 0.06, mat)

    def fridge(self, x, z, face, mat="white", h=1.72):
        self.bit(x, z, face, 0, h / 2, 0.34, 0.7, h, 0.66, mat, True)
        self.bit(x, z, face, 0, h * 0.68, 0.675, 0.7, 0.015, 0.015, "steel")
        self.bit(x, z, face, 0.27, h * 0.5, 0.69, 0.03, 0.36, 0.03, "steel")

    def toilet(self, x, z, face):
        self.bit(x, z, face, 0, 0.56, 0.1, 0.42, 0.4, 0.18, "white", True)
        self.bit(x, z, face, 0, 0.21, 0.4, 0.36, 0.42, 0.5, "white", True)

    def basin(self, x, z, face, mirror=True):
        self.bit(x, z, face, 0, 0.8, 0.22, 0.5, 0.14, 0.42, "white", True)
        self.bit(x, z, face, 0, 0.37, 0.16, 0.16, 0.74, 0.16, "white")
        if mirror:
            self.bit(x, z, face, 0, 1.5, 0.02, 0.5, 0.6, 0.03, "steel")

    def bath(self, x, z, face, length=1.6):
        """Lying along its back."""
        self.bit(x, z, face, 0, 0.27, 0.37, length, 0.54, 0.72, "white", True)
        self.bit(x, z, face, 0, 0.545, 0.37, length - 0.2, 0.012, 0.52, "steel")

    def shelf(self, x, z, face, w, h, mat="wood", fill=("dark",), n=4):
        self.bit(x, z, face, 0, h / 2, 0.02, w, h, 0.03, mat)
        for s in (-1, 1):
            self.bit(x, z, face, s * (w / 2 - 0.02), h / 2, 0.16, 0.04, h, 0.3, mat)
        for k in range(n + 1):
            self.bit(x, z, face, 0, 0.03 + k * (h - 0.06) / n, 0.16, w, 0.035, 0.3, mat)
        for k in range(n):
            f = 0.55 + 0.4 * ((k * 7 + 3) % 5) / 5
            self.bit(x, z, face, -(1 - f) * w / 2 * (1 if k % 2 else -1), 0.05 + k * (h - 0.06) / n + 0.13, 0.15, (w - 0.1) * f, 0.24, 0.2, fill[k % len(fill)])
        dx = {"s": (0, 0.16), "n": (0, -0.16), "e": (0.16, 0), "w": (-0.16, 0)}[face]
        self.hit((x + dx[0], self.y + h / 2, z + dx[1]), (0.32 if face in "ew" else w, h, w if face in "ew" else 0.32))

    def chest(self, x, z, face, w, h, d=0.48, mat="wood", drawers=3):
        self.bit(x, z, face, 0, h / 2, d / 2 + 0.01, w, h, d, mat, True)
        for k in range(drawers):
            y = 0.1 + (k + 0.5) * (h - 0.16) / drawers
            self.bit(x, z, face, 0, y + (h - 0.16) / drawers / 2, d + 0.012, w - 0.06, 0.015, 0.008, "dark")
            self.bit(x, z, face, 0, y, d + 0.02, 0.16, 0.025, 0.025, "steel")

    def wardrobe(self, x, z, face, w=1.1, h=1.95, mat="wood"):
        self.bit(x, z, face, 0, h / 2, 0.3, w, h, 0.58, mat, True)
        self.bit(x, z, face, 0, h / 2, 0.595, 0.02, h - 0.1, 0.01, "dark")
        for s in (-1, 1):
            self.bit(x, z, face, s * 0.07, h * 0.52, 0.6, 0.03, 0.16, 0.03, "steel")

    def telly(self, x, z, face, w=1.1, stand="wood"):
        self.bit(x, z, face, 0, 0.24, 0.22, w + 0.2, 0.48, 0.4, stand, True)
        self.bit(x, z, face, 0, 0.82, 0.2, w, 0.62, 0.05, "dark")

    def lamp(self, x, z, shade="shade"):
        self.turned(x, z, [(self.y, 0.14), (self.y + 0.03, 0.02), (self.y + 1.3, 0.02)], 6, "steel")
        self.turned(x, z, [(self.y + 1.28, 0.19), (self.y + 1.55, 0.12)], 8, shade)

    def bulb(self, x, z, ceil, shade="shade"):
        self.turned(x, z, [(ceil - 0.16, 0.13), (ceil - 0.06, 0.17), (ceil, 0.05)], 8, shade)

    def rug(self, x0, z0, x1, z1, mat):
        self.box(((x0 + x1) / 2, self.y + 0.028, (z0 + z1) / 2), (x1 - x0, 0.016, z1 - z0), self.mat(mat))

    def picture(self, x, z, face, w, h, mat, y=1.55, frame="wood"):
        self.bit(x, z, face, 0, y, 0.012, w + 0.08, h + 0.08, 0.02, frame)
        self.bit(x, z, face, 0, y, 0.026, w, h, 0.01, mat)

    # ---- the record -------------------------------------------------------------------------------
    def room(self, name, x, z, y=None):
        """A place in a room a body must be able to stand and walk to (read by whoever checks the model)."""
        self.rooms.append((name, round(x, 2), round(self.y if y is None else y, 2), round(z, 2)))

    def done(self, notes, shots=None, middle=None):
        if os.environ.get("OC_ROOMS"):
            with open(os.environ["OC_ROOMS"], "w", encoding="utf-8") as f:
                json.dump(self.rooms, f)
        record = oc.export(self.name, [self.seen, self.solid], notes=notes)
        self.solid.obj.hide_render = True                                # the pictures show what is drawn
        oc.preview(self.name, record["size_m"], shots=shots or (("front", 30, 12), ("back", 210, 12)), middle=middle)
        return record
