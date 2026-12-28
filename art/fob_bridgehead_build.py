"""Toadhop bridgehead helpers. Bounds are x0,x1,y0,y1,z0,z1 in game meters."""
import os
import sys

sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import bpy
import oc_build as oc
import oc_painter as op
import oc_painter_signs as signs

INK = "#202c31"
SLATE = "#415256"
STEEL = "#788487"
GOLD = "#efb639"
BONE = "#f3efda"
RED = "#b43429"


def stamp(r, text, x, y, w, h, ink=BONE):
    h = signs.fitted(text, "gothic", w, h)
    mask = signs.write(r, text, "gothic", x, y - h / 2, h)
    r.fill(ink, mask * (abs(r.Y - y) > 0.025 * h), 0.97)


def bolts(r, margin=0.055, radius=0.02):
    for x in (margin, r.mw - margin):
        for y in (margin, r.mh - margin):
            r.fill(INK, r.oval(x, y, radius, radius))
            r.fill("#c3c5b7", r.oval(x, y + radius * 0.2, radius * 0.63, radius * 0.63))


def stripes(r, lower, upper, pitch=0.38):
    band = (r.Y > lower) & (r.Y < upper)
    r.fill(INK, band)
    r.fill(GOLD, band & ((r.X - r.Y * 0.64) % pitch < pitch * 0.53))
    r.fill("#b2ac98", band & (r.noise(0.032, 0.026) > 0.76), 0.72)


class Paint(dict):
    def __init__(self, size, seed):
        super().__init__()
        self.sheet = op.Sheet(*size, ss=3, seed=seed)
        self.night = {}
        for name, color in (("rim", INK), ("steel", STEEL), ("slate", SLATE), ("gold", GOLD)):
            r = self.add(name, 0.8, 0.3, 88, color)
            r.raised(0, 0, 0.8, 0.3, 0.021)

    def add(self, name, w, h, ppm, color):
        r = self.sheet.place(round(w * ppm), round(h * ppm), w, h, name=name)
        r.fill(color)
        r.mottle(0.23, 0.28, 0.08)
        r.mottle(0.023, 0.032, 0.078)
        self[name] = r
        return r

    def concrete(self, name, w, h, ppm):
        r = self.add(name, w, h, ppm, "#b1aea0")
        r.mottle(0.016, 0.014, 0.17)
        r.fill("#5c574d", r.noise(0.017, 0.033) > 0.76, 0.7)
        op.weather(r, 0.14, 0.29, 5)
        return r

    def lens(self, name="light", color="#e4f5ff"):
        r = self.add(name, 0.52, 0.2, 128, color)
        r.shade((r.X % 0.052 < 0.008) | (r.Y % 0.05 < 0.007), INK, 0.42)
        r.raised(0, 0, r.mw, r.mh, 0.015, sunk=True)
        self.night[r] = lambda x, y: op.rgb(color)


class Model:
    def __init__(self, p, far):
        self.p, self.far = p, far
        self.out, self.room, self.solid = (op.Skin(p.sheet) for _ in range(3))

    def box(self, key, *bounds, sides="NSEWUD", faces=None, hit=True, room=False):
        uv = self.p[key].uv()
        skin = self.room if room else self.out
        skin.box(*bounds, uv, sides, {s: self.p[k].uv() for s, k in (faces or {}).items()})
        if hit and not self.far:
            self.solid.box(*bounds, uv)

    def collision(self):
        vertices, faces = [], []
        for quad, _, _, _ in self.solid.quads:
            start = len(vertices)
            vertices.extend((x, -z, y) for x, y, z in quad)
            faces.append(tuple(range(start, start + 4)))
        mesh = bpy.data.meshes.new("solid")
        mesh.from_pydata(vertices, [], faces)
        mesh.update()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("solid-colonly", mesh))


def build(file, seed, paint, model, size=(512, 512)):
    name = os.path.basename(file)[:-3]
    p = Paint(size, seed)
    paint(p)
    for far in (False, True):
        oc.reset()
        stem = name + ("_far" if far else "")
        path = os.path.join(ART, "data", stem)
        sheet = path + "_sheet.png"
        p.sheet.save(sheet, shrink=4 if far else 1)
        m = Model(p, far)
        model(m)
        m.out.bake(strength=0.32 if far else 0.52, inset=0.18)
        obj = m.out.make(stem, sheet)
        if p.night:
            night = path + "_night.png"
            signs.night_sheet(p.sheet, p.night, night, shrink=4 if far else 2)
            signs.light_up(obj.data.materials[0], night)
        if not far:
            if m.room.quads:
                m.room.bake(strength=0.35, inside=lambda pt: 1.05)
                m.room.make("inside", sheet)
            m.collision()
        op.export_painted(stem, os.path.dirname(ART), sys.modules["__main__"].__doc__.strip())
