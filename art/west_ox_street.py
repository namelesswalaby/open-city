"""NAM-101. python3 art/build.py west_ox_street

Stand B 24 m east of A at the same grade. Rotate the pair together.
The lamp reaches east. The freestanding sign reads from north and south.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True

import bpy
import numpy as np
import oc_build as oc
import oc_house as house
import oc_painter as op
import oc_painter_signs as signs


def bait(r):
    # A river catfish with a long whisker under the name.
    cream, red, blue = "#ffe2a1", "#aa4131", "#23494a"
    r.fill(blue)
    r.fill(red, r.box(0, 0, 3.2, .37))
    r.fill(cream, r.box(0, .355, 3.2, .375))
    r.fill("#dba14c", r.oval(.63, .78, .385, .365))
    r.fill(blue, r.poly([(.19, .91), (.43, .77), (.2, .55), (.25, .74)]))
    r.fill(blue, r.poly([(.51, .82), (.61, 1.01), (.78, .85)]))
    r.fill(blue, r.oval(.69, .74, .39, .155))
    r.fill(cream, r.oval(.76, .69, .31, .072))
    r.fill(blue, r.oval(.72, .735, .36, .062))
    r.fill(cream, r.oval(.93, .795, .03, .03))
    r.fill(cream, r.line(1.01, .68, 1.19, .49, .016))
    r.fill(cream, r.line(.97, .66, 1.06, .45, .012))
    name = signs.write(r, "BAIT", "slab", 2.12, .485, .57,
                       stretch=1.77 / signs.width("BAIT", "slab") / .57)
    signs.block_shade(r, name, .028, -.035, red)
    r.fill(cream, name)
    for text, x in (("MUD BEND", .85), ("OPEN LATE", 2.35)):
        r.fill(cream, signs.write(r, text, "gothic", x, .133, .16,
                                  stretch=1.18 / signs.width(text, "gothic") / .16))
    r.fill(cream, r.poly([(1.6, .145), (1.66, .215), (1.6, .285), (1.54, .215)]))
    signs.frame_of(r, "#966044", .078)
    signs.bolts(r, .045, n=5)
    signs.wear(r, blue, .94)


def paint(kind):
    pole = kind.startswith("pole")
    s = op.Sheet(512 if kind == "sign" else 128, 256 if kind == "sign" else 512,
                 seed=101 + ord(kind[-1]))
    p, lights = {}, {}

    def patch(name, w, h, width, height, base):
        r = p[name] = s.place(w, h, width, height, name=name)
        r.fill(base)
        return r

    steel = patch("steel", 32, 40, .4, .6, "#85867a")
    steel.mottle(.12, .25, .23)
    steel.fill("#974d2c", steel.noise(.055, .1) > .69, .75)
    dark = patch("strap", 24, 24, .25, .25, "#403936")
    dark.mottle(.04, .1, .15)
    if pole:
        wood = patch("cedar", 56, 464, 1.1, 9, "#956e49" if kind == "pole_a" else "#785941")
        wood.mottle(.05, 1.3, .35)
        wood.mottle(.013, .18, .19)
        wood.shade(1 - op.ramp(wood.Y, .1, 1.3), "#221d16", .85)
        for y in (1.45, 6.87, 8.41):
            wood.fill("#473f36", wood.box(0, y, 1.1, y + .07))
            wood.light(wood.box(0, y + .05, 1.1, y + .07), alpha=.38)
        wood.fill("#d8ae4c", wood.box(.19, 1.52, .36, 1.75))
        wood.letters("A" if kind == "pole_a" else "B", .275, 1.56, .14, "#30261e")
        patch("line", 16, 16, .2, .2, "#252327")
        r = patch("porcelain", 24, 32, .14, .2, "#9fbdab")
        for y in (.04, .1, .16):
            r.shade(r.box(0, y, .14, y + .025), "#173031", .82)
    elif kind == "sign":
        face = patch("Mud Bend", 496, 184, 3.2, 1.24, "#23494a")
        bait(face)
        lights[face] = sign_light
    else:
        shaft = patch("galvanized", 40, 464, .66, 7.65, "#858d86")
        shaft.mottle(.05, .35, .16)
        shaft.fill("#98552e", shaft.noise(.06, .08) > .56 + .3 * op.ramp(shaft.Y, 0, .85))
        shaft.fill("#484642", shaft.box(.05, .55, .26, 1.03))
        shaft.raised(.05, .55, .26, 1.03, .025)
        for y in (1.35, 1.51):
            shaft.fill("#d5a342", shaft.box(0, y, .66, y + .105))
        lens = patch("prismatic glass", 48, 24, .68, .34, "#ffe4ab")
        lens.shade((np.cos(lens.X * 160) + 1) * .15)
        lights[lens] = lambda x, y: np.array([1., .63, .19]) * (1 - .35 * abs(x - .34))[..., None]
    return s, p, lights


def sign_light(x, y):
    # A failing tube over the fish, full light under BAIT, none on the metal trim.
    edge = np.minimum(np.minimum(x, 3.2 - x), np.minimum(y, 1.24 - y))
    mask = op.ramp(edge, .075, .11) * (.38 + .62 * op.ramp(x, .62, 1.32))
    return signs.through(x, y, 3.2, 1.24) * mask[..., None]


def shaft(k, region, height, bottom, top, far):
    count = 4 if far else 8

    def point(i, y, radius):
        a = -math.tau * i / count
        return (radius * math.cos(a), y, radius * math.sin(a))

    for i in range(count):
        k.quad([point(i, 0, bottom), point(i + 1, 0, bottom),
                point(i + 1, height, top), point(i, height, top)],
               region.uv(i * region.mw / count, 0, (i + 1) * region.mw / count, height))
    for i in range(1, count - 1, 2):
        k.quad([point(j, height, top) for j in (0, i, i + 1, i + 2)], region.uv())


def run(k, points, z, radius, uv):
    """Closed section along X, shared rings at the bends."""
    def ring(x, y):
        return [(x, y + a * radius, z + b * radius)
                for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]

    rings = [ring(x, y) for x, y in sorted(points)]
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            k.quad([a[i - 1], b[i - 1], b[i], a[i]], uv)


def pole(k, p, far, direction):
    shaft(k, p["cedar"], 9, .195, .124, far)
    k.box(-.085, .085, 8.35, 8.53, -1.23, 1.23, p["cedar"].uv(.1, 2, .9, 3))
    for z in (-1, 1):
        k.box(-.077, .077, 8.53, 8.76, z - .077, z + .077, p["porcelain"].uv(), "NSEW" if far else "NSEWU")
    steps = 2 if far else 5
    for z in (-1, 0, 1):
        base, drop = (5.6, 1.3) if z == 0 else (7.4, 1.32)
        path = [(12 * direction * t, base + drop * (1 - t) ** 2)
                for t in (i / steps for i in range(steps + 1))]
        run(k, path, z, .026 if z == 0 else .018, p["line"].uv())
    if direction == 1:
        k.box(-.24, .24, 7.05, 7.8, .11, .59, p["steel"].uv())
        if not far:
            for y in (7.06, 7.78):
                k.box(-.26, .26, y, y + .045, .12, .64, p["strap"].uv())
            k.box(-.09, .09, 7.82, 7.97, .29, .47, p["porcelain"].uv())
    if not far:
        for y in (6.84, 8.32):
            k.box(-.155, .155, y, y + .08, -.155, .155, p["strap"].uv())
    hits = [((0, 4.5, 0), (.29, 9, .29)), ((0, 8.44, 0), (.17, .18, 2.46))]
    if direction == 1:
        hits.append(((0, 7.425, .35), (.48, .75, .48)))
    return hits


def housing(k, bottom, top, uv):
    """Sloped sides around the lamp's reflector and its dropped glass."""
    def corners(y, x0, x1, z):
        return [(x0, y, z), (x1, y, z), (x1, y, -z), (x0, y, -z)]

    a, b = corners(*bottom), corners(*top)
    for i in range(4):
        k.quad([a[i - 1], a[i], b[i], b[i - 1]], uv)
    k.quad(a[::-1], uv)
    k.quad(b, uv)


def sodium(k, p, far):
    shaft(k, p["galvanized"], 7.65, .135, .075, far)
    steel, band, glass = [p[key].uv() for key in ("steel", "strap", "prismatic glass")]
    path = [(0, 7.49), (.56, 8.04), (1.28, 8.24), (2.14, 8.24)]
    run(k, path, 0, .055, steel)
    k.box(-.18, .18, 0, .43, -.18, .18, band, "NSEWU")
    housing(k, (8.12, 1.94, 2.82, .235), (8.33, 1.97, 2.68, .155), steel)
    housing(k, (7.99, 2.19, 2.62, .11), (8.13, 2.04, 2.72, .17), glass)
    if not far:
        run(k, [(0, 7.04), (.87, 8.12)], 0, .03, band)
        for y in (.43, 7.04, 7.49):
            k.box(-.143, .143, y - .06, y + .06, -.143, .143, steel)
        k.box(2.06, 2.68, 8.32, 8.39, -.15, .15, steel, "NSEWU")
        k.box(1.91, 2.85, 8.105, 8.15, -.25, .25, band)
        k.box(2.14, 2.25, 8.39, 8.47, -.055, .055, band, "NSEWU")
    return [((0, 3.825, 0), (.21, 7.65, .21)), ((2.38, 8.16, 0), (.88, .34, .47))]


def sign(k, p, far):
    face, band, steel = [p[key].uv() for key in ("Mud Bend", "strap", "steel")]
    k.box(-1.6, 1.6, 2.6, 3.84, -.145, .145, band, uvs={"N": face, "S": face})
    hits = [((0, 3.22, 0), (3.2, 1.24, .29))]
    for x in (-1.08, 1.08):
        k.box(x - .065, x + .065, 0, 2.6, -.065, .065, steel, "NSEW")
        hits.append(((x, 1.3, 0), (.13, 2.6, .13)))
        if not far:
            for y in (0, 2.46):
                k.box(x - .11, x + .11, y, y + .14, -.11, .11, band)
    if not far:
        for y in (2.58, 3.82):
            k.box(-1.64, 1.64, y, y + .04, -.18, .18, steel)
    return hits


def build(kind):
    sheet, pieces, lights = paint(kind)
    for far in (False, True):
        oc.reset()
        name = "west_ox_street_" + kind + ("_far" if far else "")
        base = os.path.join(HERE, "data", name)
        png = base + "_sheet.png"
        sheet.save(png, shrink=4 if far else 1)
        k = op.Skin(sheet)
        if kind.startswith("pole"):
            hits = pole(k, pieces, far, 1 if kind == "pole_a" else -1)
        else:
            hits = (sign if kind == "sign" else sodium)(k, pieces, far)
        k.bake(strength=.38, inset=.25)
        obj = k.make(name, png)
        if lights:
            night = base + "_night.png"
            signs.night_sheet(sheet, lights, night, shrink=4 if far else 2)
            signs.light_up(obj.data.materials[0], night)
        if not far:
            solid = bpy.data.objects.new("solid-colonly", bpy.data.meshes.new("solid"))
            bpy.context.scene.collection.objects.link(solid)
            house.solid_boxes(solid, hits)
        rec = op.export_painted(name, os.path.dirname(HERE), __doc__)
        assert rec["triangles_drawn"] + rec["triangles_solid"] <= (100 if far else 300)
        assert rec["surfaces_drawn"] == 1


if __name__ == "__main__":
    for kind in ("pole_a", "pole_b", "sodium", "sign"):
        build(kind)
