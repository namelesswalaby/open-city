"""Oxgate entrance cabinets. Run python3 art/build.py oxgate_signboards.

Wall origin at the middle of the back, reading toward +Z. Put it on the
outer surface of the blank panel, turning 180 degrees on Station Street
and at the north mall entrance. Motors fits the existing trim's face.
Post origin on grade, both approaches lettered. Dimensions in metres.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
from oc_game import bl

# oxgate_mall_b2, oxgate_hospital_c1, oxgate_motors_painted and the six
# named retail anchors in oxgate_pylons.ANCHORS. No speculative tenants.
# Width, height, background, letters, accent, type, device, mounting point.
SIGNS = {
    "OXGATE MALL": (14, 1.60, "#174443", "#fff1cb", "#f08a53", "roman", "sun", "0, 8.60, +/-55.16"),
    "EMERGENCY": (16, 1.05, "#ad1726", "#fffafa", "#fffafa", "gothic", "pulse", "0, 5.45, -31.11"),
    "OXGATE MOTORS": (22.15, 1.38, "#142948", "#eefaff", "#ff862f", "gothic", "diamond", "0, 6.08, 10.277"),
    "BELL PHARMACY": (14, 1.15, "#1f6146", "#f6efd8", "#f0cf7a", "roman", "mortar", "4.2, 4.95, 12.10"),
    "HOLLIS DRUG": (22, 1.15, "#a3241c", "#fbeed2", "#fbeed2", "slab", "mortar", "0, 4.65, 11.10"),
    "SHOE BARN": (22, 1.25, "#f2dfa8", "#8c1d18", "#8c1d18", "poster", "shoe", "0, 5.05, 10.10"),
    "PRAIRIE MEDICAL": (20, 1.15, "#f4f1e8", "#1d2a44", "#257891", "gothic", "wheat", "0, 4.92, 6.69"),
    "OXGATE FURNITURE": (14, 1.15, "#46281a", "#f0c873", "#f0c873", "roman", "chair", "0, 5.45, 10.11"),
    "TRI-COUNTY TIRE": (14.5, .85, "#e8b530", "#17181a", "#17181a", "poster", "ring", "4.1, 4.68, 10.09"),
}


def badge(r, x, y, s, kind, accent, ink, ground):
    def line(points, colour, weight):
        for a, b in zip(points, points[1:]):
            r.fill(colour, r.line(x + s*a[0], y + s*a[1], x + s*b[0], y + s*b[1], weight*s))

    if kind == "diamond":
        line([(-1, 0), (-.12, .65), (1, 0)], ink, .17)
        line([(-1, 0), (.12, -.65), (1, 0)], accent, .17)
        line([(-.4, 0), (.4, 0)], ink, .14)
    elif kind == "sun":
        r.fill(accent, r.oval(x, y, .88*s, .88*s))
        for i in range(3):
            yy = y - i*.29*s
            r.fill(ground, r.box(x-s, yy-.12*s, x+s, yy))
        line([(-1, .08), (1, .08)], ink, .11)
    elif kind == "pulse":
        line([(-1, 0), (-.45, 0), (-.2, .78), (.14, -.8), (.45, 0), (1, 0)], ink, .16)
    else:
        sg.emblem(r, kind, x, y, s, accent, ground)


def paint(r, title, spec, post):
    w, h = r.mw, r.mh
    ground, ink, accent, face, kind = spec[2:7]
    r.fill(ground)
    sg.wear(r, ground, .24 if kind == "pulse" else .54)
    rows = title.split() if post else [title]
    for i, word in enumerate(rows):
        y = h * (.5 if len(rows) == 1 else (.71 if i == 0 else .29))
        room = w * .89 if post else w - 2.4*h
        width = sg.width(word, face)
        cap = min(h * (.34 if len(rows) > 1 else .66), room / width)
        stretch = min(1.42, room / (cap * width))
        mask = sg.write(r, word, face, w/2, y-cap/2, cap, stretch=stretch)
        sg.raise_letters(r, mask, ink, cap*.019, cast=ground != "#f4f1e8")
        if not post:
            margin = (w - width*cap*stretch)/2
            for x in (h*.64, w-h*.64):
                badge(r, x, h/2, h*.35, kind, accent, ink, ground)
            if margin > 1.36*h:
                for a, b in ((1.13*h, margin-.2*h), (w-margin+.2*h, w-1.13*h)):
                    for dy in (-.09, .09):
                        sg.rule(r, h*(.5+dy), a, b, .045*h, accent)
    sg.frame_of(r, "#647176", h*.056)
    sg.bolts(r, h*.085, n=max(2, round(w/3)), rad=.017*h)


def paint_set(prefix, title, spec, seed):
    sheet = op.Sheet(1024, 256, ss=3, seed=seed)
    w, h = spec[:2]
    wall = sheet.place(992, min(112, round(992*h/w)), w, h, name="wall")
    post = sheet.place(448, 112, 6, 1.5, name="post")
    steel = sheet.place(128, 40, .8, .25, name="return")
    leg = sheet.place(16, 112, .24, 3.5, name="upright")
    base = sheet.place(96, 48, .76, .38, name="foot")
    for r, colour in ((steel, "#455259"), (leg, "#687277"), (base, "#aba799")):
        r.fill(colour)
        sg.wear(r, colour, .72)
        r.light(r.box(0, 0, r.mw*.13, r.mh), "#ccd8dc", .35)
    sg.bolts(steel, .065)
    leg.shade(leg.box(0, 0, .24, .22), "#75351a", .68)
    paint(wall, title, spec, False)
    paint(post, title, spec, True)
    sheet.save(prefix + "_sheet.png")
    # Translucent paint filters the tubes. Leave frame, returns and posts dark.
    sheet.save(prefix + "_far_sheet.png", shrink=2)
    day = sheet.small()
    def backlight(r):
        x, y, w, h = r.rect
        def light(X, Y):
            edge = np.minimum(np.minimum(X, r.mw-X), np.minimum(Y, r.mh-Y))
            aperture = op.ramp(edge/r.mh, .055, .105)
            return day[y:y+h, x:x+w] * sg.through(X, Y, r.mw, r.mh) * aperture[..., None]
        return light
    lights = {r: backlight(r) for r in (wall, post)}
    sg.night_sheet(sheet, lights, prefix + "_night.png", shrink=1)
    sg.night_sheet(sheet, lights, prefix + "_far_night.png", shrink=2)
    return sheet, wall, post, steel, leg, base


def build(name, prefix, parts, title, spec, post, far):
    oc.reset()
    sheet, wall, panel, steel, leg, base = parts
    skin = op.Skin(sheet)
    solid = oc.Part("solid-colonly") if not far else None

    def box(x, y, z, w, h, d, region, sides, faces=None, collide=True):
        skin.box(x-w/2, x+w/2, y-h/2, y+h/2, z-d/2, z+d/2, region.uv(), sides, uvs=faces)
        if solid and collide:
            solid.box(bl((x, y, z)), (w, d, h), oc.mat("solid", "#637077"))

    if post:
        note = "Two faces +/-Z, origin on grade."
        box(0, 4.25, 0, 6, 1.5, .42, steel, "SNEWUD", {"S": panel.uv(), "N": panel.uv()})
        for x in (-2.17, 2.17):
            box(x, 1.94, 0, .24, 3.12, .24, leg, "SNEW")
            box(x, .19, 0, .76, .38, .64, base, "SNEWU")
            if not far:
                for y in (.435, 3.445):
                    box(x, y, 0, .42, .11, .42, steel, "SNEWUD", collide=False)
    else:
        note = "Back centre on panel at (%s), +Z outward before rotation." % spec[-1]
        box(0, 0, .06, *spec[:2], .12, steel, "S" if far else "SEWUD", {"S": wall.uv()})
    skin.bake(rays=24, ground=(.85, .45) if post else (1, 1))
    if far:
        prefix += "_far"
    skin.make(name, prefix + "_sheet.png")
    sg.light_up(bpy.data.materials["painted"], prefix + "_night.png")
    if solid:
        solid.finish()
    op.export_painted(name, ROOT, title + ". " + note)


for index, (title, spec) in enumerate(SIGNS.items()):
    key = {"OXGATE MALL": "mall", "OXGATE MOTORS": "motors"}.get(title, title.lower())
    stem = "oxgate_signboards_" + key.replace("-", "_").replace(" ", "_")
    prefix = os.path.join(HERE, "data", stem)
    parts = paint_set(prefix, title, spec, 108 + index)
    for post in (False, True):
        for far in (False, True):
            name = stem + ("_post" if post else "_wall") + ("_far" if far else "")
            build(name, prefix, parts, title, spec, post, far)
