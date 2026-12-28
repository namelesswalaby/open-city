"""Bottoms kit. Sheet and export adapted from the West Ox slum kit. Coordinates in game meters, +Z toward the street."""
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
from math import cos, sin, tau

INK = "#302d29"
BONE = "#e2d5b6"
RUST = "#90482d"
AMBER = "#ffb756"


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


def tin(r, color, rust=0.55):
    r.fill(color)
    f = (r.X / 0.118) % 1
    r.shade(np.cos(6.283 * f) * 0.22 + 0.24, "#352f24", 0.7)
    r.light((f < 0.58) & (f > 0.42), BONE, 0.27)
    r.mottle(0.42, 1.65, 0.18)
    m = r.noise(0.31, 0.64) + 0.17 * (1 - op.ramp(r.Y, 0, 0.36))
    r.fill(RUST, op.ramp(m, 0.55, 0.78), rust)
    r.shade((r.X % 0.944 < 0.031) | (r.Y < 0.04), INK, 0.55)
    r.fill(INK, (r.X % 0.472 < 0.04) & (r.Y % 0.67 < 0.038))


def lettering(r, text, face, x, y, width, height, ink=BONE):
    h = signs.fitted(text, face, width, height)
    mask = signs.write(r, text, face, x, y - h * 0.5, h)
    r.fill("#2a201d", signs.moved(r, mask, 0.045 * h, -0.06 * h), 0.74)
    r.fill(ink, mask)
    return mask


class Model:
    def __init__(self, paint, far):
        self.p, self.far = paint, far
        self.out = op.Skin(paint.sheet)
        self.room = op.Skin(paint.sheet)
        self.solid = op.Skin(paint.sheet)

    def hit(self, *box):
        if not self.far:
            self.solid.box(*box, (0, 0, 1, 1))

    def box(self, key, *box, sides="NSEWUD", faces=None, solid=True, room=False):
        k = self.room if room else self.out
        k.box(*box, self.p[key].uv(), sides, {a: self.p[b].uv() for a, b in (faces or {}).items()})
        if solid:
            self.hit(*box)

    def slope(self, key, a, b, z0, z1, rear, front, thickness=0.1, edge="trim"):
        """Continuous sloping slab with a matching collision surface."""
        top = [(a, front, z1), (b, front, z1), (b, rear, z0), (a, rear, z0)]
        base = [(x, y - thickness, z) for x, y, z in top]
        for k in (self.out, self.solid):
            k.quad(top, self.p[key].uv())
            if not self.far:
                k.quad(base[::-1], self.p[edge].uv())
            for i in range(4):
                j = (i + 1) % 4
                k.quad([base[i], base[j], top[j], top[i]], self.p[edge].uv())

    def skin(self, points, key, uv=None, solid=True):
        self.out.quad(points, uv or self.p[key].uv())
        if solid and not self.far:
            self.solid.quad(points, (0, 0, 1, 1))

    def tube(self, key, sections, n, axis="y", caps=True, solid=True, end=None):
        """Join (center, radius) rings. Wrap one full painting around the sides."""
        r = self.p[key]
        def ring(c, radius):
            pts = []
            for i in range(n):
                a = -tau * i / n
                u, v = radius * cos(a), radius * sin(a)
                delta = {"x": (0, v, u), "y": (u, 0, v), "z": (v, u, 0)}[axis]
                pts.append(tuple(x + dx for x, dx in zip(c, delta)))
            return pts

        rings = [ring(*s) for s in sections]
        for j, (a, b) in enumerate(zip(rings, rings[1:])):
            for i in range(n):
                k = (i + 1) % n
                h = r.mh / (len(rings) - 1)
                uv = r.uv(i * r.mw / n, j * h, (i + 1) * r.mw / n, (j + 1) * h)
                self.skin([a[i], a[k], b[k], b[i]], key, uv, solid)
        if caps:
            for face in (rings[0][::-1], rings[-1]):
                for i in range(1, n - 2, 2):
                    self.skin([face[0], *face[i:i + 3]], end or key, solid=solid)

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


def build(file, seed, paint, model, size=(1024, 1024)):
    name = os.path.basename(file)[:-3]
    p = Paint(seed, size)
    paint(p)
    for far in (False, True):
        oc.reset()
        stem = name + ("_far" if far else "")
        path = os.path.join(ART, "data", stem)
        png = path + "_sheet.png"
        p.sheet.save(png, shrink=4 if far else 1)
        m = Model(p, far)
        model(m)
        m.out.bake(strength=0.3 if far else 0.56, inset=0.63 if far else 0.25)
        obj = m.out.make(stem, png)
        if p.lights:
            night = path + "_night.png"
            signs.night_sheet(p.sheet, p.lights, night, shrink=4 if far else 2)
            signs.light_up(obj.data.materials[0], night)
        if not far:
            if m.room.quads:
                m.room.bake(strength=0.36, inside=lambda pt: 1.08)
                m.room.make("inside", png)
            m.collision()
        op.export_painted(stem, os.path.dirname(ART), "West Ox. " + sys.modules["__main__"].__doc__.strip())
