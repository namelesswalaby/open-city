"""Toadhop command kit. Shared sheet and two levels of detail. Coordinates in game meters, +Z toward the street."""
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

SLATE = "#374449"
STEEL = "#626e6e"
SAND = "#b1a582"
YELLOW = "#f4bd36"
WHITE = "#eeeadd"
DARK = "#222d32"
OLIVE = "#727957"
RUST = "#964a32"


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

def stencil(r, text, cx, cy, width, height, color=WHITE):
    h = signs.fitted(text, "gothic", width, height)
    mask = signs.write(r, text, "gothic", cx, cy - h / 2, h)
    cuts = (abs(r.Y - cy) < 0.026 * h) | (abs(r.X - cx) < 0.018 * h)
    r.fill(color, mask * ~cuts, 0.97)
    return mask * ~cuts


def hazard(r, x, y, w, h):
    band = r.box(x, y, x + w, y + h)
    r.fill(DARK, band)
    stripe = ((r.X - x - r.Y * 0.68) / h) % 1.18
    r.fill(YELLOW, band * (stripe < 0.65))
    r.fill(WHITE, band * (stripe > 0.95))
    r.fill(DARK, band * (r.noise(0.046, 0.06) > 0.76), 0.72)


class Model:
    def __init__(self, paint, far):
        self.p, self.far = paint, far
        self.out = op.Skin(paint.sheet)
        self.room = op.Skin(paint.sheet)
        self.solid = op.Skin(paint.sheet)

    def hit(self, *box):
        self.solid.box(*box, (0, 0, 1, 1))

    def box(self, key, *box, sides="NSEWUD", faces=None, solid=True, room=False):
        k = self.room if room else self.out
        k.box(*box, self.p[key].uv(), sides, {a: self.p[b].uv() for a, b in (faces or {}).items()})
        if solid:
            self.hit(*box)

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
        op.export_painted(stem, os.path.dirname(ART), "FOB Toadhop. " + sys.modules["__main__"].__doc__.strip())


def hardware(p):
    for key, color in (("rail", SLATE), ("steel", STEEL), ("rubber", DARK), ("paint", OLIVE)):
        r = p.add(key, 1, 0.4, 76, color)
        r.raised(0, 0, 1, 0.4, 0.018)
    lens = p.add("lamp", 0.42, 0.13, 160, "#fff2cc")
    lens.shade(lens.X % 0.05 < 0.009, DARK, 0.42)
    p.lit(lens, "#ffd68b")


def siding(r, spacing=0.6):
    seam = r.X % spacing
    r.shade(seam < 0.036, DARK, 0.7)
    r.light((seam > 0.036) & (seam < 0.055), WHITE, 0.55)
    for y in (0.1, r.mh - 0.1):
        r.fill(DARK, (seam < 0.065) & (abs(r.Y - y) < 0.019))
    op.weather(r, 0.18, 0.34, 5)


def vent(r, x, y, w, h):
    r.fill(DARK, r.box(x, y, x + w, y + h))
    mask = r.box(x + 0.04, y + 0.04, x + w - 0.04, y + h - 0.04)
    r.fill(STEEL, mask * ((r.Y - y) % 0.084 < 0.05))
    r.fill("#b1b6a5", mask * ((r.Y - y) % 0.084 < 0.014))
    r.raised(x, y, x + w, y + h, 0.03, sunk=True)
    r.drip(x + w * 0.88, y, 0.4, 0.08, RUST)


def drum(m, x, y, rings, band, cap, n=8, solid=True):
    """Lathe about Z, from back to front. A strip around the barrel and planar end UVs."""
    start = len(m.out.quads)
    circle = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]
    skin = m.p[band]
    ends = m.p[cap]
    z0, z1 = rings[0][0], rings[-1][0]

    def ring(z, radius):
        return [(x + radius * u, y + radius * v, z) for u, v in circle]

    for (a, r), (b, s) in zip(rings, rings[1:]):
        back, front = ring(a, r), ring(b, s)
        for i in range(n):
            j = (i + 1) % n
            uv = skin.uv((a - z0) * skin.mw / (z1 - z0), i * skin.mh / n,
                         (b - z0) * skin.mw / (z1 - z0), (i + 1) * skin.mh / n)
            m.out.quad([back[j], front[j], front[i], back[i]], uv)
    uv = [ends.uv((1 + u) * ends.mw / 2, (1 + v) * ends.mh / 2, ends.mw, ends.mh)[:2]
          for u, v in circle]
    for side, section in ((-1, rings[0]), (1, rings[-1])):
        points = ring(*section)
        for i in range(1, n - 2, 2):
            indices = [0, i, i + 1, i + 2][::side]
            m.out.quad_uv([points[j] for j in indices], [uv[j] for j in indices])
    if solid:
        m.solid.quads.extend(m.out.quads[start:])
