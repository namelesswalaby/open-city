"""NAM-120. python3 art/build.py west_ox_rural
Godot axes, metres. A span starts at one pole's foot and runs +X to the next
foot 24 m away. Stretch X for spacing. Mail doors and pipe mouth face +Z.
Set OC_RURAL_PREVIEW=1 for the scale lineup.
"""
import os
import sys
from math import cos, sin, tau

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import oc_build as oc
import oc_painter as op
from oc_house import solid_boxes

BASE = "west_ox_rural"
PNG = os.path.join(HERE, "data", BASE + "_sheet.png")
FAR = PNG.replace("_sheet", "_far_sheet")
ROADS = {"sign_north": ("RUSHBOW RD", "SILT FINCH LN"),
         "sign_south": ("HOPFORK RD", "OX REED LN")}
MAIL = {"mailbox_314": "#487978", "mailbox_528": "#e4cc98", "mailbox_701": "#455166"}
ARMS = [(8.6, 1.05), (7.65, .72)]
SPAN = 24
WHITE = "#fff4cf"


def paint():
    s = op.Sheet(512, 512, ss=3, seed=120)
    p = {}

    def patch(name, w, h, color):
        r = s.place(w, h, w / 100, h / 100, name=name)
        p[name] = r
        r.fill(color)
        r.mottle(.12, .16, .08)
        return r

    # Creosote pooling at the foot, splits and old staple scars.
    r = patch("cedar", 56, 256, "#956943")
    r.mottle(.028, .84, .24)
    r.shade(op.ramp(r.Y, .72, 0), "#392c24", .72)
    for x, y in ((.13, .61), (.38, 1.94), (.29, 1.25)):
        r.shade(r.oval(x, y, .054, .11), alpha=.55)
        r.light(r.oval(x, y, .033, .076), alpha=.35)
        r.fill("#49301f", r.line(x, y - .21, x + .01, y + .06, .014))
    r = patch("zinc", 24, 160, "#abb0a7")
    for i in range(10):
        r.fill("#393d39", r.oval(.12, .08 + i * .16, .027, .027))
    patch("iron", 32, 32, "#49403a")
    patch("line", 16, 16, "#241e20")
    patch("glass", 32, 32, "#85c0b6")
    patch("flag", 32, 32, "#f04322")
    r = patch("rails", 224, 32, "#b23e27")
    r.light(r.box(0, .22, 2.24, .26), alpha=.36)
    r.shade(r.box(0, 0, 2.24, .07), alpha=.55)
    for i in range(40):
        x, y = r.rng.uniform(0, 2.24), r.rng.uniform(0, .32)
        r.fill("#66341f", r.oval(x, y, .06, .014))
    r = patch("pipe", 160, 72, "#918e7e")
    r.mottle(.032, .04, .18)
    for i in range(10):
        x = i * .16
        r.raised(x, 0, x + .14, .72, .035)
        r.drip(x + .06, .72, .5, .04, "#853e21", .72)
    r = patch("concrete", 80, 64, "#c6b99f")
    r.mottle(.036, .036, .18)
    for pair in ROADS.values():
        for name in pair:
            r = patch(name, 304, 48, "#216454")
            r.fill(WHITE, r.box(.038, .03, 3.002, .45))
            r.fill("#236655", r.box(.06, .055, 2.98, .425))
            r.letters(name, 1.52, .107, .266, WHITE, thin=.15, serif=False,
                      squeeze=.94, gap=.17)
            for x in (.106, 2.934):
                r.drip(x, .24, .21, .034, "#b36e39", .85)
                r.fill("#bbb89e", r.oval(x, .24, .032, .032))
            r.mottle(.04, .04, .06)
    for name, color in MAIL.items():
        r = patch(name, 96, 112, color)
        r.raised(.04, .04, .92, 1.08, .035, sunk=True)
        r.fill("#302d2a", r.box(.093, .25, .867, .644))
        r.letters(name[-3:], .48, .313, .27, WHITE, serif=False, thin=.14)
        for x in (.12, .84):
            r.drip(x, .25, .24, .045, "#934523", .9)
            r.fill("#bfb29f", r.oval(x, .18, .027, .027))
        r = patch(name + " tin", 144, 64, color)
        r.raised(.02, .03, 1.42, .62, .037)
        for x in (.12, 1.32):
            r.fill("#864526", r.box(x, 0, x + .025, .64), .7)
        r.mottle(.07, .023, .12)
    s.save(PNG)
    s.save(FAR, shrink=4)
    return s, p


def join(k, a, b, uv, along=False):
    """Join successive rings, wound counterclockwise looking down the axis."""
    for i in range(len(a)):
        pts = [a[i-1], a[i], b[i], b[i-1]]
        k.quad(pts[1:] + pts[:1] if along else pts, uv)


def pole(k, p, far, hits):
    n = 6 if far else 10

    def ring(y, r):
        return [(r*cos(tau*i/n), y, -r*sin(tau*i/n)) for i in range(n)]

    join(k, ring(0, .18), ring(8.94, .115), p["cedar"].uv())
    cap = ring(8.94, .115)
    for i in range(1, n-2, 2):
        k.quad([cap[0], *cap[i:i+3]], p["cedar"].uv())
    hits.append(((0, 4.47, 0), (.28, 8.94, .28)))
    for y, half in ARMS:
        w = half + .16
        k.box(-.08, .08, y-.26, y-.1, -w, w, p["cedar"].uv(0, 1, .56, 2))
        hits.append(((0, y-.18, 0), (.16, .16, 2*w)))
        for side in (-1, 1):
            z = side * half
            k.box(-.073, .073, y-.1, y+.04, z-.073, z+.073, p["glass"].uv(), "NSEWU")
            if not far:
                k.box(-.09, .09, y-.055, y-.022, z-.09, z+.09, p["iron"].uv())
                # Steel knee straps, bolted on the road face of the timber.
                pts = [(.09, y-.68, 0), (.09, y-.23, z*.76),
                       (.09, y-.16, z*.76), (.09, y-.61, 0)]
                k.quad(pts, p["iron"].uv())
                k.quad(pts[::-1], p["iron"].uv())
    if not far:
        k.box(-.07, .07, 1.54, 1.78, .159, .171, p["rails"].uv())


def wire(k, p, far, hits):
    steps = 4 if far else 6
    for y, half in ARMS:
        for z in (-half, half):
            last = None
            for j in range(steps + 1):
                t = j / steps
                h = y - 4 * .86 * t * (1-t)
                ring = [(SPAN*t, h + .021*cos(tau*i/3), z + .021*sin(tau*i/3))
                        for i in range(3)]
                if last:
                    join(k, last, ring, p["line"].uv())
                last = ring


def sign(k, p, far, hits, names):
    metal = p["zinc"].uv()
    k.box(-.045, .045, 0, 2.15, -.045, .045, metal, "NSEW")
    hits.append(((0, 1.075, 0), (.09, 2.15, .09)))
    for i, name in enumerate(names):
        y = 2.15 + .275*i
        w, d = (.018, .78) if i else (.78, .018)
        k.box(-w, w, y, y+.25, -d, d, metal, ("EW" if i else "NS") if far else "NSEWUD",
              uvs={side: p[name].uv() for side in ("EW" if i else "NS")})
        hits.append(((0, y+.125, 0), (2*w, .25, 2*d)))
    if not far:
        for y in (2.12, 2.4):
            k.box(-.065, .065, y, y+.03, -.065, .065, p["iron"].uv())


def mailbox(k, p, far, hits, name):
    tall = name == "mailbox_528"
    y = 1.08 if tall else .98
    w = .16 if tall else .132
    d = .32 if tall else .28
    post = "zinc" if name == "mailbox_701" else "cedar"
    k.box(-.057, .057, 0, y-.05, -.057, .057, p[post].uv(), "NSEW")
    k.box(-w, w, y-.05, y, -d, d, p["cedar"].uv())
    hits.extend([((0, (y-.05)/2, 0), (.114, y-.05, .114)),
                 ((0, y+w, 0), (2*w, 2*w+.1, 2*d))])
    tin = p[name + " tin"].uv()
    k.box(-w, w, y, y+1.4*w, -d, d, tin, "EW")
    k.south(-w, w, y, y+1.4*w, d, p[name].uv(0, 0, .96, .70))
    k.north(-w, w, y, y+1.4*w, -d, tin)
    # Folded shoulders and crown of the rolled lid.
    bands = [(1, 1.4), (.51, 2.24)] if far else [(1, 1.4), (.86, 1.93), (.51, 2.24)]
    for (a, h), (b, j) in zip(bands, bands[1:]):
        for side in (-1, 1):
            z = side*d
            face = [(-side*a*w, y+h*w, z), (side*a*w, y+h*w, z),
                    (side*b*w, y+j*w, z), (-side*b*w, y+j*w, z)]
            k.quad(face, p[name].uv(0, .5*h, .96, .5*j) if side == 1 else tin)
            k.quad([(side*a*w, y+h*w, z), (side*a*w, y+h*w, -z),
                    (side*b*w, y+j*w, -z), (side*b*w, y+j*w, z)], tin)
    top = y+2.24*w
    k.up(-.51*w, .51*w, -d, d, top, tin)
    if not far:
        k.box(-.037, .037, top-.037, top+.012, d-.036, d+.025, p["iron"].uv())
    flag = p["flag"].uv()
    if name == "mailbox_701":
        k.box(w, w+.018, y+.1, y+.13, -.18, .12, flag)
        k.box(w, w+.018, y+.13, y+.19, -.18, -.08, flag)
    else:
        k.box(w, w+.018, y+.1, y+.42, .09, .12, flag)
        k.box(w, w+.018, y+.33, y+.42, -.012, .09, flag)


def gate(k, p, far, hits):
    rail = p["rails"].uv()
    for side in (-1, 1):
        x = side*2
        k.box(x-.09, x+.09, 0, 1.53, -.09, .09, p["cedar"].uv(), "NSEWU")
        hits.append(((x, .765, 0), (.18, 1.53, .18)))
        if not far:
            for y in (.22, 1.26):
                k.box(x-.115, x+.115, y-.04, y+.04, -.11, .11, p["iron"].uv())
    for x in (-1.881, 0, 1.881):
        k.box(x-.032, x+.032, .19, 1.29, -.032, .032, rail, "NSEWUD" if not far else "NSEW")
    for i in range(5):
        y = .22 + i*.26
        n = 4 if far else 8
        rings = [[(x, y+.034*cos(tau*(j+.5)/n), .034*sin(tau*(j+.5)/n))
                  for j in range(n)] for x in (-1.881, 1.881)]
        join(k, *rings, rail, along=True)
    hits.append(((0, .74, 0), (3.82, 1.1, .068)))


def culvert(k, p, far, hits):
    # Leave a real bore, with a rolled concrete lip proud of the corrugations.
    n = 10 if far else 16

    def ring(z, r):
        return [(r*sin(tau*i/n), .58-r*cos(tau*i/n), z) for i in range(n)]

    rear, front = ring(-.8, .535), ring(.25, .535)
    bore, back = ring(.4, .415), ring(-.8, .415)
    join(k, rear, front, p["pipe"].uv(), along=True)
    join(k, front, ring(.4, .58), p["concrete"].uv())
    join(k, ring(.4, .58), bore, p["concrete"].uv())
    join(k, bore, back, p["pipe"].uv(), along=True)
    join(k, back, rear, p["concrete"].uv())


def model(s, p, part, far):
    k, hits = op.Skin(s), []
    if part in ROADS:
        sign(k, p, far, hits, ROADS[part])
    elif part in MAIL:
        mailbox(k, p, far, hits, part)
    else:
        {"pole": pole, "wire": wire, "gate": gate, "culvert": culvert}[part](k, p, far, hits)
    k.bake(reach=.65, rays=48, strength=.45, inset=.018, ground=(.78, .48))
    name = BASE + "_" + part + ("_far" if far else "")
    return k.make(name, FAR if far else PNG), hits


def build():
    s, p = paint()
    for part in ("pole", "wire", *MAIL, *ROADS, "gate", "culvert"):
        for far in (False, True):
            oc.reset()
            obj, hits = model(s, p, part, far)
            if not far:
                # Follow the actual sag and hollow pipe instead of blocking the air.
                mesh = bpy.data.meshes.new("solid") if hits else obj.data.copy()
                solid = bpy.data.objects.new("solid-colonly", mesh)
                if hits:
                    solid_boxes(solid, hits)
                mesh.materials.clear()
                bpy.context.scene.collection.objects.link(solid)
            rec = op.export_painted(obj.name, ROOT, "West Ox county roads. " +
                                    ("24 m along +X, origin at pole foot." if part == "wire" else part))
            assert rec["surfaces_drawn"] == 1 and rec["triangles_drawn"] <= (100 if far else 300)
    if os.getenv("OC_RURAL_PREVIEW"):
        preview(s, p)


def preview(s, p):
    from mathutils import Vector
    oc.reset()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 2400
    scene.render.resolution_y = 1440
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (.64, .72, .82)
    scene.view_settings.view_transform = "Standard"

    def place(part, x, y=0, angle=0):
        obj, _ = model(s, p, part, False)
        obj.location = (x, y, 0)
        obj.rotation_euler.z = angle

    a = .82
    x, y = SPAN*cos(a)/2, SPAN*sin(a)/2
    place("pole", -x, 1-y, a)
    place("wire", -x, 1-y, a)
    place("pole", x, 1+y, a)
    place("sign_north", -6.2, 0, .51)
    place("sign_south", -4.25, 0, -.57)
    for i, part in enumerate(MAIL):
        place(part, -2.79 + i*.81, 0, -.61)
    place("gate", 2.97, 0, -.12)
    place("culvert", 6.32, 0, -.47)

    # Neutral articulated height reference, crown at 1.80 m.
    suit = bpy.data.materials.new("Scale")
    suit.diffuse_color = (.098, .15, .18, 1)

    def form(x, z, rx, ry, rz, tilt=0):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, location=(x, 0, z))
        obj = bpy.context.object
        obj.scale = (rx, ry, rz)
        obj.rotation_euler.y = tilt
        obj.data.materials.append(suit)

    form(0, 1.67, .099, .115, .13)
    form(0, 1.54, .07, .07, .096)
    form(0, 1.32, .212, .127, .245)
    form(0, 1.084, .155, .12, .205)
    form(0, .95, .18, .128, .144)
    for side in (-1, 1):
        form(side*.097, .70, .092, .10, .264, -.09*side)
        form(side*.134, .298, .068, .074, .256, -.065*side)
        form(side*.15, .052, .068, .139, .052)
        form(side*.211, 1.31, .066, .068, .182, -.18*side)
        form(side*.265, 1.025, .049, .056, .168, -.12*side)
        form(side*.287, .834, .042, .05, .085)
    bpy.ops.mesh.primitive_plane_add(size=300)
    ground = bpy.data.materials.new("Clay")
    ground.diffuse_color = (.46, .42, .33, 1)
    bpy.context.object.data.materials.append(ground)
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.rotation_euler = (.49, -.53, -.18)
    sun.data.energy = 2.1
    sun.data.angle = .14
    bpy.ops.object.camera_add(location=(0, -38, 8.3))
    cam = bpy.context.object
    cam.rotation_euler = (Vector((0, 0, 4.32)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 19.7
    scene.camera = cam
    scene.render.filepath = os.path.join(ROOT, ".test", "preview_rural.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
