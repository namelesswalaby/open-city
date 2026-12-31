"""NAM-114. python3 art/build.py west_ox_levee

Godot metres. Set deck origin at trail lip, marsh toward -Z. Rail repeats
every 2.4 m along X. Bench and sign face +Z. Stairs start at the toe
and climb toward -Z, meeting the crest at (0, 1.44, -2.88).
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
sys.dont_write_bytecode = True
import bpy
import oc_build as oc
from oc_painter import Sheet, Skin, export_painted

BASE = "west_ox_levee"
CREAM, GOLD, GREEN = "#ffecc1", "#e9a845", "#234c47"


def paint():
    s = Sheet(512, 512, ss=2, seed=114)
    p = {}
    # Bleached plank ends, dark joints, bolt runs and a worn walking line.
    r = p["floor"] = s.place(288, 192, 4.8, 3.2, name="overlook")
    for i in range(20):
        y = i * .16
        r.fill(s.rng.choice(["#af8560", "#a47b59", "#b79776", "#a9886c"]),
               r.box(0, y, 4.8, y + .16))
        r.fill("#47352a", r.box(0, y, 4.8, y + .018))
        r.fill("#efc992", r.box(0, y + .018, 4.8, y + .031))
        for x in (.14, 1.65, 3.15, 4.66):
            r.fill("#453c34", r.oval(x, y + .08, .019, .019))
        x = s.rng.uniform(.4, 4.4)
        r.shade(r.oval(x, y + .085, .09, .022), alpha=.6)
    r.light(r.oval(2.3, 1.4, .94, 2.3, .38), alpha=.22)
    r.mottle(.46, .024, .28)
    r.mottle(.04, .04, .12)
    for name, color in (("oak", "#b77e48"), ("edge", "#77503a"),
                        ("steel", "#345455"), ("tread", "#ad8868")):
        r = p[name] = s.place(176, 36, 1.8, .36, name=name)
        r.fill(color)
        r.mottle(.35, .018, .33)
        r.raised(0, 0, 1.8, .36, .018)
        if name == "tread":
            r.fill(GOLD, r.box(0, .01, 1.8, .06))
        for x in (.13, 1.67):
            r.drip(x, .18, .19, .05, "#843e22")
            r.fill("#362f27", r.oval(x, .18, .032, .032))
            r.fill("#b1aba0", r.oval(x, .19, .018, .018))
    r = p["post"] = s.place(32, 208, .16, 1.04, name="blazed upright")
    r.fill("#365352")
    r.fill("#8e492e", r.box(0, 0, .16, .13))
    for y in (.76, .85):
        r.fill(GOLD, r.box(0, y, .16, y + .05))
    r.mottle(.02, .18, .28)
    r = p["board"] = s.place(392, 196, 1.4, .7, name="trail marker")
    r.fill(CREAM)
    r.fill(GREEN, r.box(.018, .018, 1.382, .682))
    r.fill(GOLD, r.box(.035, .035, 1.365, .15))
    r.letters("WEST OX", .88, .516, .094, GOLD, serif=False)
    r.letters("LEVEE", .88, .323, .142, CREAM, serif=False)
    r.letters("TRAIL", .88, .186, .101, CREAM, serif=False)
    r.letters("MARSH OVERLOOK", .70, .061, .064, GREEN, serif=False)
    for x, d in ((.09, 1), (1.31, -1)):
        for y in (.055, .131):
            r.fill(GREEN, r.line(x, .093, x + d * .06, y, .022))
    # Cattails against a low sun over the slough.
    r.fill(GOLD, r.oval(.255, .444, .171, .171))
    for x, y in ((.15, .42), (.215, .50), (.29, .38)):
        r.fill(GREEN, r.line(x, .26, x + .018, y, .013))
        r.fill(GREEN, r.line(x + .018, y, x + .026, y + .064, .031))
    for y in (.21, .255, .30):
        r.fill(CREAM, r.line(.09, y, .42, y, .014))
    for x in (.052, 1.348):
        r.drip(x, .64, .26, .03, "#883b20")
        r.fill("#b8ada0", r.oval(x, .64, .013, .013))
    r.mottle(.024, .032, .14)
    return s, {key: region.uv() for key, region in p.items()}


class Part:
    def __init__(self, sheet, uv, far):
        self.skin = Skin(sheet)
        self.solid = Skin(sheet)
        self.uv, self.far = uv, far

    def box(self, material, x, y, z, w, h, d, sides="NSEWUD", hit=False,
            rise=0, lean=0, **faces):
        # Shear the same prism for sloping rails, backrests and collision ramps.
        for k in (self.skin, self.solid):
            if k is self.solid and (not hit or self.far):
                continue
            if k is self.skin and not material:
                continue
            first = len(k.quads)
            k.box(x-w/2, x+w/2, y, y+h, z-d/2, z+d/2, self.uv[material or "steel"],
                  sides if k is self.skin else "NSEWUD",
                  uvs={side: self.uv[key] for side, key in faces.items()})
            for pts, *_ in k.quads[first:]:
                pts[:] = [(a, b + rise*(.5+(z-c)/d), c - lean*(b-y)/h) for a,b,c in pts]

    def collision(self, name):
        mesh = bpy.data.meshes.new(name)
        verts, faces = [], []
        for pts, *_ in self.solid.quads:
            faces.append(tuple(range(len(verts), len(verts)+4)))
            verts.extend((x, -z, y) for x,y,z in pts)
        mesh.from_pydata(verts, [], faces)
        bpy.context.collection.objects.link(bpy.data.objects.new(name + "-colonly", mesh))


def deck(k):
    b = k.box
    b("edge", 0, -.20, -1.6, 4.8, .20, 3.2, "NSEWU" if k.far else "NSEWUD", hit=True, U="floor")
    for x in (-2.04, 2.04):
        for z in (-2.84, -.36):
            b("steel", x, -2.4, z, .24, 2.20, .24, "NSEW", hit=True)
        if not k.far:
            b("steel", x, -.43, -1.6, .28, .23, 3.16, "NSEWD")
            b("edge", x, -1.35, -1.6, .14, .18, 2.48, rise=.94)
    for x in (-2.31, 2.31):
        for z in (-3.11, -.09) if k.far else (-3.11, -1.6, -.09):
            b("post", x, 0, z, .12, 1, .12, "NSEW")
        b("oak", x, 1, -1.51, .18, .1, 3.02, "EWUS" if k.far else "EWUDS")
        b(None, x, 0, -1.6, .16, 1.1, 3.2, hit=True)
    if not k.far:
        b("post", 0, 0, -3.11, .12, 1, .12, "NSEW")
        for h in (.33, .67):
            b("steel", 0, h, -3.11, 4.62, .065, .055, "NSUD")
            for x in (-2.31, 2.31):
                b("steel", x, h, -1.6, .055, .065, 3.02, "EWUD")
    b("oak", 0, 1, -3.11, 4.8, .1, .18, "NSEWU" if k.far else "NSEWUD")
    b(None, 0, 0, -3.11, 4.8, 1.1, .16, hit=True)


def rail(k):
    b = k.box
    for x in (-.6, .6):
        b("post", x, 0, 0, .12, 1, .12, "NSEW")
        if not k.far:
            b("steel", x, 0, 0, .24, .055, .18, "NSEWU")
    for h in (.33, .67):
        b("steel", 0, h, 0, 2.4, .065, .055, "NSUD")
    b("oak", 0, 1, 0, 2.4, .1, .18, "NSUD")
    b(None, 0, 0, 0, 2.4, 1.1, .16, hit=True)


def bench(k):
    b = k.box
    for x in (-.68, .68):
        b("steel", x, 0, 0, .12, .41, .22, "NSEW", hit=True)
        b("steel", x, 0, 0, .14, .07, .54, "NSEWU")
        if not k.far:
            b("steel", x, .35, 0, .12, .06, .55, "NSEWD")
        b("steel", x, .41, -.23, .075, .5, .06, lean=.10)
        if not k.far:
            for z in (.19, -.16):
                b("steel", x, .47, z, .04, .16, .04)
            b("oak", x, .63, .015, .08, .045, .45)
    for i in range(1 if k.far else 4):
        b("oak", 0, .41, .01 if k.far else -.2+i*.14, 1.9, .06, .54 if k.far else .12)
    for i in range(1 if k.far else 2):
        b("oak", 0, .59+i*.18, -.214-i*.036, 1.9, .34 if k.far else .16, .05,
          lean=.068 if k.far else .032)
    b(None, 0, .41, .01, 1.9, .06, .54, hit=True)
    b(None, 0, .59, -.214, 1.9, .34, .05, hit=True, lean=.068)


def sign(k):
    b = k.box
    b("edge", 0, 0, 0, .16, 2.36, .16, hit=True)
    b("steel", 0, 2.36, 0, .2, .04, .20)
    b("steel", 0, 1.57, .11, 1.4, .7, .06, hit=True, S="board")
    if not k.far:
        b("post", 0, 0, 0, .19, .78, .19)
        for y in (1.67, 2.17):
            b("edge", 0, y, .048, 1.32, .075, .064)


def stairs(k):
    b = k.box
    # A continuous player ramp under the nosings. Last tread meets the crest.
    b("floor" if k.far else None, 0, 0 if k.far else -.09, -1.44, 1.8, .09, 2.88,
      hit=True, rise=1.35 if k.far else 1.44)
    if not k.far:
        for i in range(8):
            b("edge", 0, i*.18, -.18-i*.36, 1.8, .18, .36, U="tread")
    for x in (-.81, .81):
        if not k.far:
            b("steel", x, 0, -1.65, .13, .20, 2.46, rise=1.23)
        for z in (.12, 2.76) if k.far else (.12, 1.44, 2.76):
            b("post", x, z/2, -z, .1, .96, .1, "NSEW")
        b("oak", x, .92, -1.44, .15, .08, 2.88, rise=1.44)
        b("steel", x, .46, -1.44, .065, .06, 2.88, rise=1.44)
        b(None, x, 0, -1.44, .13, 1, 2.88, hit=True, rise=1.35 if k.far else 1.44)


def build():
    sheet, uv = paint()
    for far in (False, True):
        suffix = "_far" if far else ""
        png = str(HERE / "data" / (BASE + suffix + "_sheet.png"))
        sheet.save(png, shrink=4 if far else 1)
        for maker in (deck, rail, bench, sign, stairs):
            oc.reset()
            name = BASE + "_" + maker.__name__ + suffix
            k = Part(sheet, uv, far)
            maker(k)
            k.skin.bake(reach=.75, strength=.38, ground=(.9, .32), inset=.025)
            k.skin.make(name, png)
            if not far:
                k.collision(name)
            rec = export_painted(name, str(HERE.parent), __doc__)
            assert rec["triangles_drawn"] <= (100 if far else 300)
            assert rec["surfaces_drawn"] == 1 and bool(rec["triangles_solid"]) != far


if __name__ == "__main__":
    build()
