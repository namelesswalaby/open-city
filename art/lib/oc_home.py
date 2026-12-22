"""A house somebody can walk into, in the game's axes (art/lib/oc_game.py): walls with laps and real openings, roofs
of any section, steps that are solid as a ramp, furniture turned to face a way, and a walk through it before it is saved.

    h = Home("oxgate_river_camp", {...more colours or changed ones...})
    h.wall("x", at, out, a, b, y0, y1, [door(...), win(...)], "siding", "plaster", laps=0.22)
    h.roof("x", x0, x1, [(z, y), ...], "roof")             a section swept along x: gable, saltbox, gambrel, shed
    h.done(notes, start=(x, z), rooms={"kitchen": (x, y, z), ...})

done() walks a body 0.56 m wide and 1.8 m high from `start` on the ground over the solid shape and stops the build if a
room in `rooms` cannot be reached (a door too narrow, a sofa in the way, a step too high).
Home(name, colours, lean=True) builds the cheap way, and new models should: walls plain (no laps, battens or courses), a
window a flat panel on each face of an unbroken wall, furniture a box or two, and the small roles folded into about ten (SAME),
since every colour is a draw of its own. What is left is the outline, what sticks out and what a player touches.
With OC_LOOK set to a folder it also saves plans cut at the heights in `cuts` there, to look at while working.
"""
import math
import os

import bpy
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "siding": "#cfcabb", "siding_line": "#aaa596", "roof": "#4b4a48", "trim": "#ece7da", "door": "#6b3a2e", "sash": "#efece2",
    "glass": "#26323a", "plaster": "#e6decd", "plaster_b": "#d5dccf", "footing": "#77726a", "stone": "#a89f8d", "stone_b": "#8f8676",
    "brick": "#8c4a38", "brick_dark": "#6c3a2e", "floor": "#8d6a45", "lino": "#b5b09a", "deck": "#85796a", "wood": "#6d5138",
    "timber": "#9a7b55", "dark": "#1e1f20", "steel": "#9aa0a2", "rust": "#8a5338", "white": "#ebebe5", "cabinet": "#c4b795",
    "counter": "#5f5a52", "sofa": "#6c5a48", "bed": "#c8c3b4", "blanket": "#7c4238", "rug": "#7a4a3e", "concrete": "#a19d94",
    "plant": "#4d6a42", "door_in": "#d8cfba", "cloth": "#7a4a3e", "soffit": "#b9b3a3",
}
SAME = {                                       # lean: which roles share one colour
    "sash": "trim", "white": "trim", "bed": "trim", "soffit": "trim", "plaster_b": "plaster", "door_in": "plaster", "timber": "wood",
    "deck": "wood", "cabinet": "wood", "counter": "wood", "shutter": "door", "footing": "stone", "stone_b": "stone", "concrete": "stone", "steel": "stone",
    "lino": "stone", "brick_dark": "brick", "dark": "glass", "sofa": "cloth", "blanket": "cloth", "rug": "cloth", "rust": "brick",
}
TURN = {"S": 0, "W": 1, "N": 2, "E": 3}        # which way a thing faces: S is +z, the front of the house


def win(mid, width, sill, head, **k):
    return dict(kind="win", mid=mid, width=width, sill=sill, head=head, **k)


def door(mid, width=1.1, sill=None, head=None, **k):
    return dict(kind="door", mid=mid, width=width, sill=sill, head=head, **k)


class Home(Build):
    def __init__(self, name, colours=None, lean=False, same=None):
        oc.reset()
        super().__init__(name)
        self.lean, self.same = lean, dict(SAME, **(same or {})) if lean else {}
        self.m = {}
        self.colours = dict(COLOURS, **(colours or {}))
        self.first = self.mat("footing")
        self.floor_y = 0.0
        self._edge_out = {}
        self.lines = []                         # laps and battens, faces only: added when the shape is finished

    def mat(self, role):
        if not isinstance(role, str):
            return role
        role = self.same.get(role, role)
        if role not in self.m:
            self.m[role] = oc.mat(role, self.colours[role], rough=0.35 if role in ("glass", "steel", "white") else 0.88)
        return self.m[role]

    # -- plain shapes --------------------------------------------------------------------------------------------------
    def b(self, x0, x1, y0, y1, z0, z1, role, solid=True, seen=True):
        """A box by its edges."""
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), self.mat(role), solid=solid, seen=seen)

    def put(self, along, u, y, d, su, sy, sd, role, solid=False):
        if along == "x":
            self.box((u, y, d), (su, sy, sd), self.mat(role), solid=solid)
        else:
            self.box((d, y, u), (sd, sy, su), self.mat(role), solid=solid)

    def line(self, along, u0, u1, y0, y1, face, out, role, proud=0.012, sides=False):
        """A flat strip on a wall's face: two triangles, not a box's twelve (a sided house has hundreds of them)."""
        self.lines.append((along, u0, u1, y0, y1, face + out * proud, out, self.mat(role)))
        if sides:                               # a batten's two edges
            for u in (u0, u1):
                self._edge_out[(along, face)] = out
                self.lines.append((along, u, None, y0, y1, face, proud * (1 if u == u1 else -1), self.mat(role)))

    def _finish(self):
        import bmesh
        part, bm = self.seen, self.seen.bm
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for along, u0, u1, y0, y1, d, out, mat in self.lines:
            if u1 is None:                      # an edge, from the wall's face out
                w, sg = abs(out), 1 if out > 0 else -1
                pts = [(u0, y0, 0), (u0, y0, 1), (u0, y1, 1), (u0, y1, 0)]
                o2 = self._edge_out
                pts = [(u, y, d + o2.get((along, d), 1) * w * k) for u, y, k in pts]
                want = (sg, 0, 0) if along == "x" else (0, 0, sg)
            else:
                pts = [(u0, y0, d), (u1, y0, d), (u1, y1, d), (u0, y1, d)]
                want = (0, 0, 1 if out > 0 else -1) if along == "x" else (1 if out > 0 else -1, 0, 0)
            f = bm.faces.new([part._v(*bl((u, y, e) if along == "x" else (e, y, u))) for u, y, e in pts])
            f.normal_update()
            n = f.normal
            if n.x * want[0] - n.y * want[2] < 0:
                f.normal_flip()
            f.material_index = part._slot(mat)
        self._dress(bm, part)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(part.mesh)
        bm.free()
        part.mesh.update()
        return part

    def _dress(self, bm, part):
        """Nothing here: oc_painted.py lays the painted image on at this point."""

    def stick(self, a, b, w, h, role, solid=False):
        self.beam(a, b, w, h, self.mat(role), solid=solid)

    def post(self, x, z, y0, y1, w, role, solid=True, cap=None):
        self.b(x - w / 2, x + w / 2, y0, y1, z - w / 2, z + w / 2, role, solid=solid)
        if cap:
            self.b(x - w * 0.8, x + w * 0.8, y1 - 0.14, y1, z - w * 0.8, z + w * 0.8, cap, solid=False)

    def sheet(self, along, d0, d1, outline, role, solid=False, seen=True, edges=None, ends=None):
        """An upright outline [(u, y), ...] (u is x if along == "x") carried from d0 to d1 on the other axis.
        edges: {index of an outline edge: role}; ends: (role at d0, role at d1)."""
        for part in self._parts(solid, seen):
            shown = part is self.seen
            pt = lambda u, y, d: part._v(*bl((u, y, d) if along == "x" else (d, y, u)))
            r0, r1 = [pt(u, y, d0) for u, y in outline], [pt(u, y, d1) for u, y in outline]
            n = len(outline)
            for i in range(n):
                f = part.bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
                f.material_index = part._slot(self.mat((edges or {}).get(i, role)) if shown else self.first)
            for k, ring in enumerate((r0[::-1], r1)):
                f = part.bm.faces.new(ring)
                f.material_index = part._slot(self.mat(ends[k] if ends else role) if shown else self.first)

    # -- walls ---------------------------------------------------------------------------------------------------------
    def wall(self, along, at, out, a, b, y0, y1, openings=(), skin="siding", inside="plaster", thick=0.2, laps=0.0, battens=0.0,
             line="siding_line", casing="trim", base=0.0, base_role=None):
        """An outside wall whose outer face looks towards `out` (+1 or -1 on the other axis); `at` is its middle."""
        gaps = []
        for o in openings:
            if o["kind"] == "door":
                o["sill"] = self.floor_y if o["sill"] is None else o["sill"]
                o["head"] = o["sill"] + 2.2 if o["head"] is None else o["head"]
            if o["kind"] == "win" and self.lean:
                o["hole"], o["two"] = False, o.get("hole", True)
            if o.get("hole", True):
                gaps.append((o["mid"], o["width"], o["sill"], o["head"]))
        side = {("x", 1): "front", ("x", -1): "back", ("z", 1): "left", ("z", -1): "right"}[(along, out)]
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, gaps):
            c, s = (p0 + p1) / 2, p1 - p0
            if along == "x":
                self.box((c, (q0 + q1) / 2, at), (s, q1 - q0, thick), self.mat(inside), solid=True, faces={side: self.mat(skin)})
            else:
                self.box((at, (q0 + q1) / 2, c), (thick, q1 - q0, s), self.mat(inside), solid=True, faces={side: self.mat(skin)})
        face = at + out * thick / 2
        wide = [(o["mid"], o["width"] + 0.24, o["sill"] - 0.12 if o["kind"] == "win" else o["sill"], o["head"] + 0.14) for o in openings]
        if laps and not self.lean:
            y = y0 + laps
            while y < y1 - 0.05:
                for p0, p1, _, _ in wall_pieces(a, b, y - 0.01, y + 0.01, [g for g in wide if g[2] < y < g[3]]):
                    self.line(along, p0, p1, y - 0.013, y + 0.013, face, out, line)
                y += laps
        if battens and not self.lean:
            u = a + battens / 2
            while u < b:
                for _, _, q0, q1 in wall_pieces(u - 0.02, u + 0.02, y0, y1, wide):
                    self.line(along, u - 0.025, u + 0.025, q0, q1, face, out, line, 0.024, True)
                u += battens
        if base_role:
            for p0, p1, q0, q1 in wall_pieces(a, b, y0, y0 + base, gaps):
                self.put(along, (p0 + p1) / 2, (q0 + q1) / 2, face + out * 0.02, p1 - p0, q1 - q0, 0.04, base_role)
        for o in openings:
            (self._window if o["kind"] == "win" else self._door)(along, at, out, thick, dict({"casing": casing}, **o))

    def _window(self, along, at, out, thick, o):
        mid, w, s, h = o["mid"], o["width"], o["sill"], o["head"]
        if self.lean:
            self._panel(along, at + out * thick / 2, out, mid, w, s, h, o["casing"], o.get("lights", 1), o.get("hung", True))
            self.put(along, mid, s - 0.05, at + out * (thick / 2 + 0.05), w + 0.26, 0.08, 0.12, o["casing"])
            if o.get("two"):
                self._panel(along, at - out * thick / 2, -out, mid, w, s, h, "trim", 1, False)
            for k in o.get("shutters", ()):
                self.line(along, mid + k * (w / 2 + 0.3) - 0.19, mid + k * (w / 2 + 0.3) + 0.19, s - 0.05, h + 0.05, at + out * thick / 2, out, "shutter", 0.03)
            return
        face, hole, yc, hh = at + out * thick / 2, o.get("hole", True), (s + h) / 2, h - s
        g = at if hole else face + out * 0.012
        gs = 0.05 if hole else 0.03
        self.put(along, mid, yc, g, w, hh, 0.06 if hole else 0.03, "glass", solid=hole)
        self.put(along, mid, s - 0.05, face + out * 0.05, w + 0.26, 0.08, 0.14, o["casing"])
        self.put(along, mid, h + 0.07, face + out * 0.025, w + 0.24, 0.14, 0.05, o["casing"])
        for k in (-1, 1):
            self.put(along, mid + k * (w / 2 + 0.05), yc, face + out * 0.02, 0.1, hh, 0.04, o["casing"])
            self.put(along, mid + k * (w / 2 - 0.03), yc, g + out * gs, 0.06, hh, 0.04, "sash")
        lights = o.get("lights", 1)
        for k in range(1, lights):
            self.put(along, mid - w / 2 + k * w / lights, yc, g + out * gs, 0.07, hh, 0.045, "sash")
        for e in (s + 0.03, h - 0.03):
            self.put(along, mid, e, g + out * gs, w, 0.06, 0.04, "sash")
        if o.get("hung", True):
            self.put(along, mid, yc + 0.02, g + out * gs, w, 0.06, 0.045, "sash")
        for k in range(1, o.get("bars", 0) + 1):
            self.put(along, mid - w / 2 + k * w / (o["bars"] + 1), yc + hh / 4 if o.get("hung", True) else yc, g + out * gs, 0.03, hh / 2 if o.get("hung", True) else hh, 0.035, "sash")
        for k in o.get("shutters", ()):
            self.put(along, mid + k * (w / 2 + 0.1 + 0.2), yc, face + out * 0.03, 0.38, hh + 0.1, 0.05, "shutter")
            for q in (-0.25, 0.25):
                self.put(along, mid + k * (w / 2 + 0.3), yc + q * hh, face + out * 0.058, 0.28, hh * 0.4, 0.015, "trim")

    def _panel(self, along, face, out, mid, w, s, h, casing, lights=1, hung=True):
        """A window as flat panels: the casing, the glass over it, a bar or two over that."""
        self.line(along, mid - w / 2 - 0.1, mid + w / 2 + 0.1, s - 0.06, h + 0.12, face, out, casing, 0.012)
        self.line(along, mid - w / 2, mid + w / 2, s, h, face, out, "glass", 0.02)
        for k in range(1, lights):
            u = mid - w / 2 + k * w / lights
            self.line(along, u - 0.035, u + 0.035, s, h, face, out, "sash", 0.028)
        if hung:
            self.line(along, mid - w / 2, mid + w / 2, (s + h) / 2 - 0.03, (s + h) / 2 + 0.03, face, out, "sash", 0.028)

    def _door(self, along, at, out, thick, o):
        mid, w, s, h = o["mid"], o["width"], o["sill"], o["head"]
        for f, k in () if self.lean else ((at + out * (thick / 2 + 0.02), 1), (at - out * (thick / 2 + 0.015), 0)):
            for e in (-1, 1):
                self.put(along, mid + e * (w / 2 + 0.06), (s + h) / 2, f, 0.12, h - s, 0.05, o["casing"])
            self.put(along, mid, h + 0.07, f, w + (0.32 if k else 0.24), 0.14, 0.06, o["casing"])
        if self.lean:
            for f, k in ((at + out * thick / 2, out), (at - out * thick / 2, -out)):
                for e in (-1, 1):
                    u = mid + e * (w / 2 + 0.06)
                    self.line(along, u - 0.06, u + 0.06, s, h + 0.12, f, k, o["casing"], 0.015)
                self.line(along, mid - w / 2, mid + w / 2, h, h + 0.12, f, k, o["casing"], 0.015)
        self.put(along, mid, s + 0.015, at, w, 0.03, thick + 0.06, "wood")
        if o.get("leaf"):                       # the leaf, stood open inside against its hinge side (-1 or 1)
            e = mid + o["leaf"] * (w / 2 + 0.0)
            d = at - out * (thick / 2 + (w - 0.04) / 2)
            role = o.get("role", "door")
            self.put(along, e, (s + h) / 2, d, 0.05, h - s - 0.04, w - 0.06, role)
            if o.get("pane", True) and not self.lean:
                self.put(along, e, s + (h - s) * 0.72, d, 0.06, (h - s) * 0.32, (w - 0.06) * 0.62, "glass")

    def inner(self, along, at, a, b, openings=(), role="plaster", thick=0.12, top=None, bottom=None, other=None):
        """A wall between two rooms; openings are doorways, (middle, width) with an optional head."""
        y0, y1 = self.floor_y if bottom is None else bottom, top
        gaps = [(o[0], o[1], y0, y0 + (o[2] if len(o) > 2 else 2.15)) for o in openings]
        faces = {"back" if along == "x" else "right": self.mat(other)} if other else None
        for p0, p1, q0, q1 in wall_pieces(a, b, y0, y1, gaps):
            c, s = (p0 + p1) / 2, p1 - p0
            self.box((c, (q0 + q1) / 2, at) if along == "x" else (at, (q0 + q1) / 2, c), (s, q1 - q0, thick) if along == "x" else (thick, q1 - q0, s), self.mat(role), solid=True, faces=faces)
        for m, w, s, hd in () if self.lean else gaps:
            for k in (-1, 1):
                self.put(along, m + k * (w / 2 + 0.035), (s + hd) / 2, at, 0.07, hd - s, thick + 0.05, "door_in")
            self.put(along, m, hd + 0.04, at, w + 0.14, 0.08, thick + 0.05, "door_in")

    def gable_end(self, along, at, out, outline, skin="siding", inside=None, thick=0.2, laps=0.0, battens=0.0, line="siding_line", solid=True, skip=()):
        """The wall under a roof's end: outline [(u, y), ...]; `along` is the way the wall runs. skip: (u0, u1, y0, y1) left clear of laps."""
        d0, d1 = at - thick / 2, at + thick / 2
        self.sheet(along, d0, d1, outline, skin, solid=solid, ends=(skin if out < 0 else inside or skin, skin if out > 0 else inside or skin))
        ys, face = [y for _, y in outline], at + out * thick / 2

        def cross(k, v):                        # where the outline is crossed at height (k = 1) or at u (k = 0)
            got = []
            for p, q in zip(outline, outline[1:] + outline[:1]):
                if (p[k] - v) * (q[k] - v) < 0:
                    f = (v - p[k]) / (q[k] - p[k])
                    got.append(p[1 - k] + f * (q[1 - k] - p[1 - k]))
            return sorted(got)
        if laps and not self.lean:
            y = min(ys) + laps
            while y < max(ys) - 0.1:
                c = cross(1, y)
                for p, q in zip(c[::2], c[1::2]):
                    for u0, u1, _, _ in wall_pieces(p, q, y - 0.01, y + 0.01, [((s0 + s1) / 2, s1 - s0, t0, t1) for s0, s1, t0, t1 in skip if t0 < y < t1]):
                        self.line(along, u0, u1, y - 0.013, y + 0.013, face, out, line)
                y += laps
        if battens and not self.lean:
            us = [u for u, _ in outline]
            u = min(us) + battens / 2
            while u < max(us):
                c = cross(0, u)
                for p, q in zip(c[::2], c[1::2]):
                    for _, _, t0, t1 in wall_pieces(u - 0.02, u + 0.02, p, q, [((s0 + s1) / 2, s1 - s0, e0, e1) for s0, s1, e0, e1 in skip]):
                        self.line(along, u - 0.025, u + 0.025, t0, t1, face, out, line, 0.024, True)
                u += battens

    def roof(self, ridge, a0, a1, tops, role="roof", thick=0.16, solid=True, under="soffit", edge="trim", seams=0.0, seam_role=None, ends=None):
        """A roof as a section swept along its ridge ("x" or "z") from a0 to a1: tops [(u, y), ...] is its upper line across the
        ridge, one eave to the other, so two points are a shed, three a gable or a saltbox, five a gambrel."""
        n = len(tops)
        low = [(u, y - thick) for u, y in reversed(tops)]
        edges = {i: under for i in range(n, 2 * n)}
        edges[n - 1] = edges[2 * n - 1] = edge
        self.sheet("z" if ridge == "x" else "x", a0, a1, list(tops) + low, role, solid=solid, edges=edges, ends=ends or (edge, edge))
        if seams and not self.lean:                               # a metal roof's standing seams
            k = max(1, int(round((a1 - a0) / seams)))
            for i in range(k + 1):
                r = a0 + 0.03 + i * (a1 - a0 - 0.06) / k
                for (u, y), (v, w) in zip(tops, tops[1:]):
                    p, q = ((r, y + 0.02, u), (r, w + 0.02, v)) if ridge == "x" else ((u, y + 0.02, r), (v, w + 0.02, r))
                    self.stick(p, q, 0.05, 0.05, seam_role or role)

    # -- floors, steps, rails ------------------------------------------------------------------------------------------
    def floor(self, x0, x1, z0, z1, y, role="floor", boards=None, line="wood"):
        """A room's floor: a sheet 2 cm thick on what holds it up; boards: "x" or "z" draws a few joints along that way."""
        self.b(x0, x1, y - 0.005, y + 0.02, z0, z1, role, solid=False)
        if boards and not self.lean:
            lo, hi = (z0, z1) if boards == "x" else (x0, x1)
            k = max(2, int((hi - lo) / 0.55))
            for i in range(1, k):
                u = lo + i * (hi - lo) / k
                self.put(boards, (x0 + x1) / 2 if boards == "x" else (z0 + z1) / 2, y + 0.021, u, (x1 - x0) if boards == "x" else (z1 - z0), 0.006, 0.02, line)

    def steps(self, axis, start, end, y0, y1, c, width, role="deck", closed=True, stringer=None):
        """Steps along `axis` from `start` (at y0) up to `end` (at y1), `c` their middle across; drawn as treads, solid as a ramp."""
        n = max(2, int(math.ceil((y1 - y0) / 0.178)))
        run, rise, sg = (end - start) / n, (y1 - y0) / n, 1 if end > start else -1
        for i in range(n):
            u, y = start + run * (i + 0.5), y0 + rise * (i + 1)
            if i == n - 1 and not closed:
                y -= 0.004
            bottom = (y0 - 0.4 if y0 < 0.5 else y0) if closed else y - 0.06
            self.put(axis, u, (y + bottom) / 2, c, abs(run) + (0.0 if closed else 0.03), y - bottom, width, role)
        a, b = start - sg * abs(run) * 0.6, end
        self.sheet(axis, c - width / 2, c + width / 2, [(a, y0 - 0.02), (b, y1), (b, y1 - 0.2), (a + sg * 0.3, y0 - 0.2)], role, solid=True, seen=False)
        if not closed:
            for s in (-1, 1):
                e = c + s * (width / 2 + 0.03)
                p, q = (start, y0 - 0.05, e), (end, y1 - 0.12, e)
                if axis == "z":
                    p, q = (e, p[1], start), (e, q[1], end)
                self.stick(p, q, 0.06, 0.26, stringer or role)

    def rail(self, p, q, y, role="trim", high=0.95, gap=0.2, posts=True, solid=True, y2=None, pick=0.035):
        """A railing from p to q (x, z) standing at y (and y2 at q, on a flight)."""
        y2 = y if y2 is None else y2
        L = math.dist(p, q)
        at = lambda f, dy: (p[0] + f * (q[0] - p[0]), y + f * (y2 - y) + dy, p[1] + f * (q[1] - p[1]))
        self.stick(at(0, high), at(1, high), 0.08, 0.06, role)
        self.stick(at(0, 0.12), at(1, 0.12), 0.05, 0.05, role)
        k = int(L / (max(0.9, gap * 3) if self.lean else gap))
        for i in range(1, k):
            f = i / k
            c = at(f, (high + 0.12) / 2)
            self.box(c, (pick, high - 0.12, pick), self.mat(role))
        if posts:
            for f in (0, 1):
                c = at(f, (high + 0.06) / 2)
                self.box(c, (0.1, high + 0.06, 0.1), self.mat(role))
        if solid:
            a, b = at(0, 0), at(1, 0)
            axis = "x" if abs(q[0] - p[0]) > abs(q[1] - p[1]) else "z"
            i = 0 if axis == "x" else 2
            d = a[2 - i]
            self.sheet(axis, d - 0.05, d + 0.05, [(a[i], a[1]), (b[i], b[1]), (b[i], b[1] + high), (a[i], a[1] + high)], role, solid=True, seen=False)

    def chimney(self, x, z, w, d, y0, y1, role="brick", cap="stone", pots=1):
        self.b(x - w / 2, x + w / 2, y0, y1, z - d / 2, z + d / 2, role)
        if not self.lean:
            self.b(x - w / 2 - 0.05, x + w / 2 + 0.05, y1 - 0.3, y1 - 0.18, z - d / 2 - 0.05, z + d / 2 + 0.05, role, solid=False)
        self.b(x - w / 2 - 0.08, x + w / 2 + 0.08, y1, y1 + 0.1, z - d / 2 - 0.08, z + d / 2 + 0.08, cap, solid=False)
        for i in range(0 if self.lean else pots):
            o = (i - (pots - 1) / 2) * 0.35
            self.seen.lathe((x + (o if w > d else 0), -(z + (0 if w > d else o))), [(y1 + 0.05, 0.11), (y1 + 0.4, 0.09)], 7, self.mat("rust"))

    # -- what is in the rooms --------------------------------------------------------------------------------------------
    def at(self, x, z, face, y=None):
        """A place to put parts of a thing: place(u, v, y0, y1, su, sv, role), v towards the way it faces."""
        t, base = TURN[face], self.floor_y if y is None else y

        def place(u, v, y0, y1, su, sv, role, solid=True):
            du, dv = [(u, v), (-v, u), (-u, -v), (v, -u)][t]
            sx, sz = (su, sv) if t % 2 == 0 else (sv, su)
            self.box((x + du, base + (y0 + y1) / 2, z + dv), (sx, y1 - y0, sz), self.mat(role), solid=solid)
        return place

    def sofa(self, x, z, face, w=1.9, role="sofa", y=None):
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0.02, 0.0, 0.42, w, 0.82, role)
            p(0, -0.32, 0.42, 0.82, w, 0.2, role)
            return
        p = self.at(x, z, face, y)
        p(0, 0.02, 0.1, 0.42, w, 0.82, role)
        p(0, -0.32, 0.42, 0.82, w, 0.2, role)
        for s in (-1, 1):
            p(s * (w / 2 - 0.08), 0.04, 0.42, 0.6, 0.16, 0.76, role, False)
        for i in range(2 if w > 1.4 else 1):
            k = (i - 0.5) * (w - 0.36) / 2 if w > 1.4 else 0
            p(k, 0.08, 0.42, 0.5, (w - 0.4) / (2 if w > 1.4 else 1), 0.6, "blanket" if i == 1 else role, False)

    def bed(self, x, z, face, w=1.5, blanket="blanket", y=None):
        """x, z is its middle; the pillow end is away from the way it faces."""
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0.3, 0.0, 0.55, w, 1.4, blanket)
            p(0, -0.72, 0.0, 0.58, w, 0.64, "white")
            p(0, -1.05, 0.0, 1.0, w + 0.06, 0.06, "wood")
            return
        p = self.at(x, z, face, y)
        p(0, 0, 0.12, 0.36, w, 2.0, "wood")
        p(0, 0.02, 0.36, 0.55, w - 0.06, 1.92, "bed", False)
        p(0, 0.3, 0.5, 0.59, w + 0.02, 1.36, blanket, False)
        p(0, -1.02, 0.1, 1.0, w + 0.06, 0.06, "wood")
        for s in ((-1, 1) if w > 1.2 else (0,)):
            p(s * w / 4, -0.72, 0.55, 0.66, 0.5 if w > 1.2 else 0.6, 0.34, "white", False)

    def table(self, x, z, sx=1.4, sz=0.85, chairs="NSEW", role="wood", y=None, seat=None):
        base = self.floor_y if y is None else y
        self.b(x - sx / 2, x + sx / 2, base + 0.7, base + 0.76, z - sz / 2, z + sz / 2, role)
        if self.lean:
            self.b(x - sx * 0.3, x + sx * 0.3, base, base + 0.7, z - 0.08, z + 0.08, role, solid=False)
        for i in () if self.lean else (-1, 1):
            for j in (-1, 1):
                self.b(x + i * (sx / 2 - 0.08) - 0.035, x + i * (sx / 2 - 0.08) + 0.035, base, base + 0.7, z + j * (sz / 2 - 0.08) - 0.035, z + j * (sz / 2 - 0.08) + 0.035, role, solid=False)
        for c in chairs:
            dx, dz = {"N": (0.1, -sz / 2 - 0.14), "S": (-0.12, sz / 2 + 0.18), "E": (sx / 2 + 0.16, 0.05), "W": (-sx / 2 - 0.2, -0.04)}[c]
            self.chair(x + dx, z + dz, {"N": "S", "S": "N", "E": "W", "W": "E"}[c], seat or role, y)

    def chair(self, x, z, face, role="wood", y=None, solid=False):
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0, 0.0, 0.45, 0.4, 0.4, role, solid)
            p(0, -0.18, 0.45, 0.92, 0.4, 0.05, role, False)
            return
        p = self.at(x, z, face, y)
        p(0, 0, 0.42, 0.47, 0.42, 0.42, role, solid)
        p(0, -0.19, 0.47, 0.92, 0.4, 0.04, role, False)
        for i in (-1, 1):
            for j in (-1, 1):
                p(i * 0.17, j * 0.17, 0, 0.42, 0.04, 0.04, role, False)

    def counter(self, x, z, face, length, sink=None, stove=None, upper=(), y=None, role="cabinet"):
        """A run of cupboards 0.62 deep, its back against the wall behind it; sink, stove: metres along from its middle."""
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0, 0.0, 0.92, length, 0.62, role)
            if sink is not None:
                p(sink, 0.02, 0.92, 0.935, 0.62, 0.42, "steel", False)
            if stove is not None:
                p(stove, 0.03, 0.0, 0.95, 0.68, 0.64, "white", False)
                p(stove, 0.03, 0.95, 0.96, 0.52, 0.48, "dark", False)
            for u, w in upper:
                p(u, -0.13, 1.45, 2.1, w, 0.34, role, False)
            return
        p = self.at(x, z, face, y)
        p(0, 0, 0.08, 0.88, length, 0.6, role)
        p(0, 0.01, 0.88, 0.93, length + 0.02, 0.64, "counter", False)
        k = max(1, int(length / 0.6))
        for i in range(k):
            u = -length / 2 + (i + 0.5) * length / k
            p(u, 0.305, 0.14, 0.82, length / k - 0.06, 0.02, "door_in", False)
            p(u + 0.18, 0.325, 0.62, 0.74, 0.02, 0.02, "steel", False)
        if sink is not None:
            p(sink, 0.02, 0.915, 0.94, 0.62, 0.42, "steel", False)
            p(sink, -0.2, 0.93, 1.16, 0.04, 0.04, "steel", False)
        if stove is not None:
            p(stove, 0.02, 0.02, 0.95, 0.68, 0.66, "white", False)
            p(stove, -0.27, 0.95, 1.12, 0.68, 0.06, "white", False)
            p(stove, 0.352, 0.25, 0.68, 0.5, 0.01, "dark", False)
            for i in (-0.17, 0.17):
                for j in (-0.12, 0.16):
                    p(stove + i, j, 0.95, 0.965, 0.2, 0.2, "dark", False)
        for u, w in upper:
            p(u, -0.13, 1.45, 2.1, w, 0.34, role, False)
            p(u, 0.045, 1.49, 2.06, w - 0.08, 0.015, "door_in", False)

    def fridge(self, x, z, face, role="white", y=None):
        if self.lean:
            self.at(x, z, face, y)(0, 0, 0.0, 1.72, 0.72, 0.68, role)
            return
        p = self.at(x, z, face, y)
        p(0, 0, 0.03, 1.72, 0.72, 0.68, role)
        p(0, 0.345, 1.2, 1.215, 0.7, 0.01, "dark", False)
        p(-0.28, 0.36, 0.7, 1.12, 0.03, 0.04, "steel", False)
        p(-0.28, 0.36, 1.28, 1.55, 0.03, 0.04, "steel", False)

    def shelves(self, x, z, face, w=0.9, high=1.9, role="wood", full=True, y=None):
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0, 0, high, w, 0.3, role)
            for i in range(int(high / 0.45)):    # the books, a stripe to a shelf
                p(0.04 * (-1) ** i, 0.155, 0.12 + i * 0.45, 0.4 + i * 0.45, w - 0.2, 0.01, "blanket", False)
            return
        p = self.at(x, z, face, y)
        p(0, -0.14, 0, high, w, 0.03, role)
        for s in (-1, 1):
            p(s * (w / 2 - 0.02), 0, 0, high, 0.04, 0.3, role)
        k = int(high / 0.42)
        for i in range(k + 1):
            e = 0.06 + i * (high - 0.08) / k
            p(0, 0, e - 0.02, e + 0.02, w - 0.06, 0.29, role, i == 0)
            if full and i < k:
                for j, c in enumerate(("blanket", "sofa", "rug", "cabinet", "siding_line")):
                    if (i * 3 + j) % 4:
                        p(-w / 2 + 0.12 + j * (w - 0.2) / 5, 0.0, e + 0.02, e + 0.2 + 0.05 * ((i + j) % 3), (w - 0.2) / 7, 0.2, c, False)

    def bath(self, x, z, face, w=1.6, y=None):
        p = self.at(x, z, face, y)
        p(0, 0, 0, 0.55, w, 0.74, "white")
        p(0, 0, 0.55, 0.555, w - 0.16, 0.56, "steel", False)
        p(w / 2 - 0.06, 0, 0.6, 0.72, 0.05, 0.16, "steel", False)

    def toilet(self, x, z, face, y=None):
        p = self.at(x, z, face, y)
        p(0, 0.06, 0, 0.4, 0.36, 0.5, "white")
        p(0, -0.26, 0.36, 0.78, 0.42, 0.18, "white")

    def basin(self, x, z, face, y=None):
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0, 0.0, 0.86, 0.52, 0.42, "white")
            p(0, -0.2, 1.25, 1.85, 0.5, 0.02, "glass", False)
            return
        p = self.at(x, z, face, y)
        p(0, 0, 0.0, 0.8, 0.5, 0.4, "cabinet")
        p(0, 0, 0.8, 0.88, 0.58, 0.46, "white", False)
        p(0, -0.16, 0.88, 1.02, 0.04, 0.04, "steel", False)
        p(0, -0.24, 1.25, 1.9, 0.5, 0.02, "glass", False)

    def stove(self, x, z, face, pipe, y=None):
        """A wood stove with its pipe up to `pipe`."""
        if self.lean:
            p = self.at(x, z, face, y)
            p(0, 0, 0.1, 0.82, 0.62, 0.52, "dark")
            self.seen.lathe((x, -z), [((self.floor_y if y is None else y) + 0.8, 0.09), (pipe, 0.09)], 5, self.mat("dark"))
            return
        p = self.at(x, z, face, y)
        base = self.floor_y if y is None else y
        p(0, 0, 0, 0.04, 1.1, 1.0, "brick_dark", False)
        p(0, 0, 0.18, 0.8, 0.62, 0.52, "dark")
        p(0, 0.02, 0.8, 0.84, 0.68, 0.58, "dark", False)
        p(0, 0.265, 0.34, 0.66, 0.4, 0.02, "rust", False)
        for i in (-0.25, 0.25):
            for j in (-0.2, 0.2):
                p(i, j, 0, 0.18, 0.05, 0.05, "dark", False)
        self.seen.lathe((x, -z), [(base + 0.82, 0.08), (pipe, 0.08)], 7, self.mat("dark"))

    def lamp(self, x, z, y, role="sash"):
        if self.lean:
            return
        self.b(x - 0.16, x + 0.16, y - 0.12, y, z - 0.16, z + 0.16, role, solid=False)

    def round(self, x, z, profile, sides, role, solid=None):
        """A turned thing standing at (x, z): [(y, radius), ...]; solid: the half-width of the box somebody bumps into."""
        bands = [self.mat(r) for r in role] if isinstance(role, (list, tuple)) else self.mat(role)
        self.seen.lathe((x, -z), profile, sides, bands)
        if solid:
            y0, y1 = min(y for y, _ in profile), max(y for y, _ in profile)
            self.hit((x, (y0 + y1) / 2, z), (solid * 2, y1 - y0, solid * 2))

    # -- done ------------------------------------------------------------------------------------------------------------
    def done(self, notes, start=None, rooms=None, shots=(("front", 28, 14), ("back", 208, 14)), middle=None, cuts=()):
        self.seen.finish = self._finish
        record = oc.export(self.name, [self.seen, self.solid], notes=notes)
        c = [self.seen.obj.matrix_world @ v.co for v in self.seen.mesh.vertices]
        lo, hi = [min(p[i] for p in c) for i in range(3)], [max(p[i] for p in c) for i in range(3)]
        mid = middle or ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] / 2)
        print("OC_BUILD %s: %d colours; x %.2f..%.2f z %.2f..%.2f top %.2f" % (self.name, len(self.m), lo[0], hi[0], -hi[1], -lo[1], hi[2]))
        self.solid.obj.hide_render = True       # the pictures show what the game draws, not what it bumps into
        wide = 0.84 * math.hypot(hi[0] - lo[0], hi[1] - lo[1])      # a wide house seen from its corner still fits the picture
        oc.preview(self.name, [wide, wide, max(wide, hi[2])], shots=shots, middle=mid)
        self.solid.obj.hide_render = False
        if os.environ.get("OC_LOOK"):
            self._look(os.environ["OC_LOOK"], lo, hi, cuts)
        if start:
            self._walk(start, rooms or {}, lo, hi)
        return record

    def _look(self, folder, lo, hi, cuts):
        sc = bpy.context.scene
        self.solid.obj.hide_render = True
        cam = bpy.data.objects.new("Cut", bpy.data.cameras.new("Cut"))
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
        cam.data.type, cam.data.ortho_scale = "ORTHO", max(hi[0] - lo[0], hi[1] - lo[1]) + 0.6
        for i, y in enumerate(cuts):            # straight down, everything above y cut away; the front (+z) at the foot
            cam.location = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 60.0)
            cam.rotation_euler = (0, 0, 0)
            cam.data.clip_start, cam.data.clip_end = 60.0 - y, 100.0
            sc.render.filepath = os.path.join(folder, "%s_cut%d.png" % (self.name, i))
            bpy.ops.render.render(write_still=True)
        self.solid.obj.hide_render = False

    def _walk(self, start, rooms, lo, hi):
        """Flood the ground and floors a body can stand on, 0.12 m at a time, and say which rooms it never got to."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        me = self.solid.mesh
        tree = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        R, STEP, UP = 0.27, 0.12, 0.24
        down = Vector((0, 0, -1))

        def ground(x, y, h):
            hit = tree.ray_cast(Vector((x, y, h + UP + 0.02)), down, 6.0)
            return max(0.0, hit[0].z) if hit[0] is not None else 0.0

        def fits(x, y, h):
            for d in (0.55, 0.95, 1.35, 1.53):
                n = tree.find_nearest(Vector((x, y, h + d)), R)
                if n[0] is not None:
                    return False
            return True
        x0, x1, y0, y1 = lo[0] - 1.2, hi[0] + 1.2, min(lo[1], -start[1]) - 1.2, max(hi[1], -start[1]) + 1.2
        key = lambda x, y: (round((x - x0) / STEP), round((y - y0) / STEP))
        s = key(start[0], -start[1])
        seen, todo, tops = {(s, 0)}, [(s, 0.0)], {}
        while todo:
            (i, j), h = todo.pop()
            tops.setdefault((i, j), []).append(h)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a = (i + di, j + dj)
                x, y = x0 + a[0] * STEP, y0 + a[1] * STEP
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    continue
                g = ground(x, y, h)
                if g < h - 0.6 or (a, round(g / 0.3)) in seen or not fits(x, y, g):
                    continue
                seen.add((a, round(g / 0.3)))
                todo.append((a, g))
        lost = []
        for name, (x, y, z) in rooms.items():
            i, j = key(x, -z)
            if not any(abs(h - y) < 0.35 for di in range(-3, 4) for dj in range(-3, 4) for h in tops.get((i + di, j + dj), ())):
                lost.append(name)
        print("OC_BUILD %s walk: %d of %d rooms reached%s" % (self.name, len(rooms) - len(lost), len(rooms), "; NOT " + ", ".join(lost) if lost else ""))
        if lost:
            raise SystemExit("no way into: " + ", ".join(lost))
