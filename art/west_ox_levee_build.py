"""West Ox trail kit. Game axes in meters, with +Z toward the approach.
Shared paint and export conventions follow the West Ox slum kit.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_signs as signs

INK = "#302d29"
BONE = "#e2d5b6"
RUST = "#90482d"


class Paint(dict):
    """One packed sheet. The small emissive image uses the same UV layout."""
    def __init__(self, seed, size):
        super().__init__()
        self.sheet = op.Sheet(*size, ss=3, seed=seed)
        self.lights = {}

    def add(self, key, w, h, ppm, color=None):
        r = self.sheet.place(round(w * ppm), round(h * ppm), w, h, name=key)
        if color:
            r.fill(color)
            r.mottle(0.12, 0.25, 0.11)
            r.mottle(0.025, 0.04, 0.10)
        self[key] = r
        return r

    def lit(self, r, color, mask=None):
        # Any painted mask is downsampled exactly once before the night sheet.
        if mask is None:
            self.lights[r] = lambda x, y: op.rgb(color)
        else:
            ss = self.sheet.ss
            a = mask.reshape(r.h, ss, r.w, ss).mean(axis=(1, 3))
            self.lights[r] = lambda x, y: a[:, :, None] * op.rgb(color)

def tarp(r, color):
    r.fill(color)
    r.mottle(0.38, 0.72, 0.16)
    f = np.sin(r.X * 12 + r.Y * 1.8 + np.sin(r.Y * 4 + r.X * 3))
    r.shade(op.ramp(f, 0.14, 0.97), "#142338", 0.51)
    r.light(op.ramp(-f, 0.71, 1), "#ced7d6", 0.24)
    r.raised(0.05, 0.04, r.mw - 0.05, r.mh - 0.04, 0.03)
    for x in np.linspace(0.09, r.mw - 0.09, 6):
        for y in (0.085, r.mh - 0.085):
            r.fill("#c3b38c", r.oval(x, y, 0.044, 0.044))
            r.fill(INK, r.oval(x, y, 0.023, 0.023))


class Model:
    def __init__(self, paint, far):
        self.p, self.far = paint, far
        self.out = op.Skin(paint.sheet)
        self.solid = op.Skin(paint.sheet)

    def hit(self, *box):
        self.solid.box(*box, (0, 0, 1, 1))

    def box(self, key, *box, sides="NSEWUD", faces=None, solid=False):
        self.out.box(*box, self.p[key].uv(), sides, {a: self.p[b].uv() for a, b in (faces or {}).items()})
        if solid:
            self.hit(*box)

    def beam(self, key, start, end, width, depth, caps=False, solid=False):
        """A rail, brace or stringer with its long grain along the span."""
        from mathutils import Vector
        a, b = Vector(start), Vector(end)
        along = (b - a).normalized()
        up = Vector((0, 1, 0)) if abs(along.y) < 0.97 else Vector((0, 0, 1))
        u = along.cross(up).normalized() * (width / 2)
        v = u.cross(along).normalized() * (depth / 2)
        ring = [-u - v, u - v, u + v, -u + v]
        for k in ([self.out, self.solid] if solid else [self.out]):
            for i, j in zip(ring, ring[1:] + ring[:1]):
                k.quad([a + i, b + i, b + j, a + j], self.p[key].uv())
            if caps:
                k.quad([a + q for q in ring], self.p[key].uv())
                k.quad([b + q for q in ring[::-1]], self.p[key].uv())

    def turn(self, x, z, sides, profile, solid=False):
        """Bands of a turned object. A descending profile draws its inside."""
        angles = [2 * math.pi * i / sides for i in range(sides)]
        def ring(y, r):
            return [(x + r * math.sin(t), y, z + r * math.cos(t)) for t in angles]
        bottom = ring(*profile[0])
        for y, radius, key in profile[1:]:
            top = ring(y, radius)
            region = self.p[key]
            for i in range(sides):
                j = (i + 1) % sides
                pts = [bottom[i], bottom[j], top[j], top[i]]
                uv = region.uv(region.mw * i / sides, 0, region.mw * (i + 1) / sides, region.mh)
                (self.solid if solid else self.out).quad(pts, uv)
            bottom = top

    def disk(self, key, x, y, z, radius, sides, solid=False):
        # Each face covers two sectors, from the center out to three rim points.
        for i in range(0, sides, 2):
            angles = [2 * math.pi * j / sides for j in (i, i + 1, i + 2)]
            pts = [(x, y, z)] + [(x + radius * math.sin(t), y, z + radius * math.cos(t)) for t in angles]
            (self.solid if solid else self.out).quad(pts, self.p[key].uv())

    def drum_hit(self, x, z, radius, height):
        self.turn(x, z, 12, [(0, radius), (height, radius, "iron")], True)
        self.disk("iron", x, height, z, radius, 12, True)

    def collision(self):
        # Mesh only. Godot imports the suffix as a static concave collision shape.
        verts, faces = [], []
        for pts, _, _, _ in self.solid.quads:
            i = len(verts)
            verts.extend((x, -z, y) for x, y, z in pts)
            faces.append((i, i + 1, i + 2, i + 3))
        mesh = bpy.data.meshes.new("solid")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        obj = bpy.data.objects.new("solid-colonly", mesh)
        bpy.context.scene.collection.objects.link(obj)


def build(file, seed, paint, model, size=(512, 512)):
    name = os.path.basename(file)[:-3]
    p = Paint(seed, size)
    paint(p)
    for far in (False, True):
        oc.reset()
        stem = name + ("_far" if far else "")
        path = os.path.join(ART, "data", stem)
        png = path + "_sheet.png"
        p.sheet.save(png, shrink=2 if far else 1)
        m = Model(p, far)
        model(m)
        m.out.bake(strength=0.3 if far else 0.56, inset=0.63 if far else 0.25)
        obj = m.out.make(stem, png)
        if p.lights:
            night = path + "_night.png"
            signs.night_sheet(p.sheet, p.lights, night, shrink=4 if far else 2)
            signs.light_up(obj.data.materials[0], night)
        if not far:
            m.collision()
        op.export_painted(stem, os.path.dirname(ART), "West Ox. " + sys.modules["__main__"].__doc__.strip())


def timber(p):
    """Raised grain, waterlines and iron stains below paired coach bolts."""
    p.add("iron", 0.2, 0.2, 160, "#4d4942")
    r = p.add("pile", 0.24, 2.5, 114, "#83644b")
    r.mottle(0.009, 0.45, 0.38)
    r.fill("#445949", (r.Y < 0.46 + 0.13 * r.noise(0.18, 0.08)), 0.62)
    for y in (1.24, 2.35):
        r.drip(0.12, y, 0.26, 0.05, RUST)
        r.fill(INK, r.oval(0.12, y, 0.035, 0.035))
        r.fill("#ada289", r.oval(0.12, y, 0.021, 0.021))
    for key, color in (("rail", "#bc9466"), ("beam", "#936b4a"), ("worn", "#ab9272")):
        r = p.add(key, 2, 0.22, 150, color)
        r.mottle(0.43, 0.011, 0.29)
        r.shade(r.Y < 0.018, INK, 0.58)
        r.light(r.Y > 0.203, BONE, 0.46)
        for x in (0.09, 1.91):
            for y in (0.06, 0.16):
                r.fill(INK, r.oval(x, y, 0.018, 0.018))
        for x, y in ((0.42, 0.074), (1.53, 0.14)):
            r.shade(r.oval(x, y, 0.075, 0.026), INK, 0.34)
            r.fill(INK, r.line(x - 0.03, y, x + 0.18, y - 0.01, 0.008), 0.64)
