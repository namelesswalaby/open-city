"""West Ox's common construction. Coordinates in game meters, +Z toward the street."""
import os
import sys

sys.dont_write_bytecode = True
ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import bpy
import numpy as np
import oc_build as oc
import oc_house as house
import oc_painter as op
import oc_painter_signs as signs
from oc_game import wall_pieces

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

    def common(self, trim):
        self.add("trim", 0.4, 1.5, 68, trim)
        self.add("iron", 0.4, 0.6, 80, "#453d33")
        wood = self.add("timber", 0.38, 2.6, 64, "#836348")
        wood.mottle(0.028, 0.55, 0.23)
        op.weather(wood, foot=0.55)
        block = self.add("block", 1.2, 0.6, 88)
        block.blocks("#aaa598", 0.4, 0.2, 0.014, "#756d60", vary=0.065)
        op.weather(block, 0.1, 0.4)
        return self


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
        self.room = op.Skin(paint.sheet)
        self.solid = op.Skin(paint.sheet)

    def hit(self, *box):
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


class Building:
    """The shell, its opening and its solid all use the same plan."""
    def __init__(self, left, right, rear, front, floor, eave, door, depth, trim, paint, use):
        self.left, self.right, self.rear, self.front = left, right, rear, front
        self.floor, self.eave, self.door, self.depth = floor, eave, door, depth
        self.trim, self.paint, self.use = trim, paint, use
        self.shop = use in ("bait", "market", "bar")
        self.width, self.height = right - left, eave - floor

    def walls(self, p, windows):
        p.common(self.trim)
        for key, span, ppm in (("front", self.width, 68), ("back", self.width, 34),
                               ("side", self.front - self.rear, 36)):
            r = p.add(key, span, self.height, ppm)
            if self.use in ("house", "bait"):
                op.siding(r, self.paint, board=0.155, worn=0.87)
            elif self.use == "trailer":
                op.siding(r, self.paint, board=0.205, worn=0.62)
                for y, h, c in ((0.5, 0.22, RUST), (0.78, 0.06, "#aa8139"), (2.14, 0.11, RUST)):
                    r.fill(c, r.box(0, y, span, y + h), 0.88)
            else:
                r.blocks(self.paint, 0.41, 0.205, 0.014, op.mix(self.paint, INK, 0.34), vary=0.048)
                r.mottle(0.7, 0.35, 0.13)
                r.fill(self.trim, r.box(0, 0, span, 0.54), 0.8)
            op.weather(r, 0.32, 0.56, 7)
            if key == "front":
                # Seen through the far opening only. The near wall is actually cut.
                x = self.door - self.left
                r.fill(self.trim, r.box(x - 0.7, 0, x + 0.7, 2.26))
                r.fill("#241f1a", r.box(x - 0.6, 0, x + 0.6, 2.15))
                for center, width in windows:
                    x = center - self.left
                    a, b = x - width / 2, x + width / 2
                    y = 0.73 if self.shop else 0.85
                    op.window(r, a, y, b, 2.08, frame=self.trim, trim=BONE,
                              blinds=(0.12, 0.04) if self.shop else (0.41, 0.2),
                              sash=not self.shop, glow=0.72 if self.shop else 0.25)
                    if self.use == "market":
                        r.fill("#393833", r.box(a, y, b, 2.08) * ((r.X - a) % 0.19 < 0.036))
                        for h in (0.99, 1.8):
                            r.fill(INK, r.box(a, h, b, h + 0.035))
            elif not self.shop:
                for i, x in enumerate(np.linspace(1.35, span - 1.35, max(2, round(span / 3.2)))):
                    op.window(r, x - 0.59, 0.89, x + 0.59, 2.03, blinds=(0.17 + i * 0.11,),
                              frame=self.trim, seed_x=i + 1.5)
            else:
                for y in (0.4, 2.23):
                    r.fill("#5b5143", r.box(0.7, y, 1.36, y + 0.34))
                    r.fill("#afa892", r.box(0.73, y, 1.33, y + 0.34) * (r.Y % 0.065 < 0.024))
                r.drip(0.84, 2.23, 1.4, 0.16)
        bulb = p.add("porch bulb", 0.18, 0.18, 210, "#ffe19c")
        p.lit(bulb, AMBER)
        deck = p.add("porch boards", 3.5, 1.75, 45)
        house.planks(deck, "#937155", worn=0.91)
        r = p.add("floor", 3.5, 3.5, 45)
        if self.use == "market":
            r.blocks("#c4b298", 0.36, 0.36, 0.015, "#6d5e4d", tints=("#978873",), chance=0.45)
        else:
            house.planks(r, "#7d5742" if self.shop else "#aa805b")
        room = p.add("wallpaper", 4, self.height, 44)
        house.papered(room, "#ad8c68" if self.shop else "#ceb893", dado=self.trim)
        back = p.add("back wall", self.width - 0.32, self.height, 44)
        house.papered(back, "#c8b080", dado=self.trim)
        if self.shop:
            self.stock(back)
        else:
            house.put_up(back, "landscape", back.mw * 0.5, 1.66)
            house.put_up(back, "clock", back.mw * 0.79, 1.91)
        p.add("ceiling", 1, 1, 64, "#d8cdb7")
        for r in (p["front"], p["back"], p["side"]):
            mask = np.zeros((r.ny, r.nx), np.float32)
            for face, a, b, c, d in p.sheet.lamps:
                if face is r:
                    mask += r.box(a, b, c, d)
            if mask.any():
                p.lit(r, AMBER, mask)

    def stock(self, r):
        """Wall shelving, stocked in paint. A clear place for the clerk behind the counter."""
        r.fill("#4e392b", r.box(0.36, 0.86, r.mw - 0.36, 2.22))
        for y in (0.9, 1.34, 1.78):
            for i, x in enumerate(np.arange(0.45, r.mw - 0.6, 0.22)):
                if i % 11 == 8:
                    continue
                color = r.rng.choice(["#925030", "#8a9468", "#e1b769", "#b5805a", "#4c7875"])
                h = r.rng.uniform(0.17, 0.32)
                r.fill(color, r.box(x, y, x + 0.155, y + h))
                r.fill(BONE, r.box(x, y + 0.05, x + 0.15, y + h * 0.61), 0.8)
                if self.use == "bar":
                    r.fill(color, r.box(x + 0.046, y + h, x + 0.102, y + h + 0.08))
            r.fill("#9e7548", r.box(0.32, y - 0.064, r.mw - 0.32, y))
        text = {"bait": "LIVE BAIT", "market": "CASH ONLY", "bar": "LAST CALL"}[self.use]
        lettering(r, text, "slab", r.mw / 2, 2.51, 3.2, 0.31, INK)

    def shell(self, m):
        p, k = m.p, m.out
        a, b, c, d = self.left, self.right, self.rear, self.front
        f, h, x = self.floor, self.eave, self.door
        trim = p["trim"].uv()
        slab = f - 0.15
        m.box("timber" if not self.shop else "block", a, b, slab, f, c, d, sides="NSEWD")
        hole = [(x, 1.2, f, f + 2.15)]
        if m.far:
            k.south(a, b, f, h, d, p["front"].uv())
        else:
            k.holed("south", a, b, f, h, d, p["front"], hole, role="painted")
            house.jambs(k, trim, "south", x - 0.6, x + 0.6, f, f + 2.15, d, 0.16, p["floor"].uv())
            for left, right, lo, hi in wall_pieces(a, b, f, h, hole):
                m.hit(left, right, lo, hi, d - 0.16, d)
            m.hit(a, a + 0.16, f, h, c, d)
            m.hit(b - 0.16, b, f, h, c, d)
            m.hit(a, b, f, h, c, c + 0.16)
            m.hit(a, b, h - 0.1, h, c, d)
            m.box("iron", x - 0.15, x + 0.15, f + 2.34, f + 2.41, d, d + 0.21, solid=False)
            m.box("porch bulb", x - 0.073, x + 0.073, f + 2.21, f + 2.34, d + 0.04, d + 0.18, solid=False)
            for u in (a, b):
                m.box("trim", u - 0.045, u + 0.045, f, h, d - 0.07, d + 0.04, solid=False)
            self.interior(m, hole)
        k.north(a, b, f, h, c, p["back"].uv())
        k.west(c, d, f, h, a, p["side"].uv())
        k.east(c, d, f, h, b, p["side"].uv())

    def interior(self, m, hole):
        k, p = m.room, m.p
        a, b, c, d = self.left + 0.16, self.right - 0.16, self.rear + 0.16, self.front - 0.16
        f, h = self.floor, self.eave - 0.1
        house.floor(k, p["floor"], a, b, c, d, f, big=3.8)
        k.down(a, b, c, d, h, p["ceiling"].uv())
        k.south(a, b, f, h, c, p["back wall"].uv())
        house.papers(k, p["wallpaper"], "north", a, b, d, f, h, hole)
        for way, at in (("east", a), ("west", b)):
            house.papers(k, p["wallpaper"], way, c, d, at, f, h)
        for z in (c + (d - c) * 0.3, c + (d - c) * 0.74):
            m.box("trim", -0.6, 0.6, h - 0.09, h, z - 0.16, z + 0.16,
                  sides="NSEWD", faces={"D": "porch bulb"}, solid=False, room=True)
        if self.shop:
            m.box("wallpaper", a + 1.6, b - 1.6, f, f + 0.97, c + 1.3, c + 2.05,
                  sides="NSEW", room=True)
            m.box("timber", a + 1.53, b - 1.53, f + 0.97, f + 1.08, c + 1.24, c + 2.12,
                  faces={"U": "porch boards"}, room=True)
        else:
            # Built-in lower cabinets and a worktop against the back wall.
            m.box("wallpaper", a, a + 2.5, f, f + 0.88, c, c + 0.61, sides="SE", room=True)
            m.box("trim", a, a + 2.54, f + 0.88, f + 0.96, c, c + 0.66, room=True)

    def porch(self, m, left, right, steps, roof=True):
        f, x, d = self.floor, self.door, self.front
        edge = self.depth / 2 - 0.32 * (steps - 1)
        m.box("timber", left, right, max(0, f - 0.16), f, d, edge, faces={"U": "porch boards"})
        if steps > 1:
            if m.far:
                m.box("timber", x - 0.82, x + 0.82, 0, f * 0.67, edge, self.depth / 2, sides="SEWU")
            else:
                for i in range(1, steps):
                    m.box("timber", x - 0.82, x + 0.82, 0, f * (1 - i / steps),
                          edge + (i - 1) * 0.32, edge + i * 0.32, faces={"U": "porch boards"})
        if roof:
            m.slope("awning", left, right, d - 0.03, edge, f + 2.57, f + 2.25, 0.09, "timber")
        for u in (left + 0.15, right - 0.15):
            if roof:
                m.box("timber", u - 0.068, u + 0.068, f, f + 2.22, edge - 0.23, edge - 0.09, sides="NSEW")
            if f > 0.17 and not m.far:
                m.box("block", u - 0.14, u + 0.14, 0, f - 0.16, edge - 0.3, edge)

    def flat(self, m, top):
        m.box("trim", self.left - 0.15, self.right + 0.15, self.eave, top,
              -self.depth / 2, self.front + 0.18, faces={"U": "roof"})
