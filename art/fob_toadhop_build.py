"""Shared paint and export for Toadhop. Coordinates are game meters, +Y up, +Z front."""
import json
import os
import sys

sys.dont_write_bytecode = True
import bpy
import numpy as np

ART = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(ART)
sys.path.insert(0, os.path.join(ART, "lib"))
import oc_build as oc
import oc_house as house
import oc_painter as op
import oc_painter_signs as signs

SLATE = "#374449"
STEEL = "#626e6e"
SAND = "#b1a582"
YELLOW = "#f4bd36"
WHITE = "#eeeadd"
DARK = "#222d32"


def patch(sheet, name, w, h, ppm, color):
    r = sheet.place(round(w * ppm), round(h * ppm), w, h, name=name)
    r.fill(color)
    r.mottle(0.32, 0.24, 0.075)
    r.mottle(0.05, 0.035, 0.052)
    return r


def stencil(r, text, cx, cy, width, height, color=WHITE):
    h = signs.fitted(text, "gothic", width, height)
    mask = signs.write(r, text, "gothic", cx, cy - h / 2, h)
    cuts = (abs(r.Y - cy) < 0.026 * h) | (abs(r.X - cx) < 0.018 * h)
    r.fill(color, mask * ~cuts, 0.97)


def hazard(r, x, y, w, h):
    band = r.box(x, y, x + w, y + h)
    r.fill(DARK, band)
    stripe = ((r.X - x - r.Y * 0.68) / h) % 1.18
    r.fill(YELLOW, band * (stripe < 0.65))
    r.fill(WHITE, band * (stripe > 0.95))
    r.fill(DARK, band * (r.noise(0.046, 0.06) > 0.76), 0.72)


def bolts(r, x0, x1, y, radius=0.024):
    for x in (x0, x1):
        r.fill(DARK, r.oval(x, y, radius, radius))
        r.fill("#adb2a7", r.oval(x, y + 0.004, radius * 0.6, radius * 0.6))


def concrete(s, name, w, h, ppm):
    r = patch(s, name, w, h, ppm, "#aaa89d")
    r.mottle(0.012, 0.013, 0.19)
    r.fill("#5b574a", r.noise(0.034, 0.03) > 0.78, 0.65)
    op.weather(r, 0.12, 0.46, 6)
    return r


def hardware(s, night):
    steel = patch(s, "galvanized edges", 1, 0.4, 56, STEEL)
    steel.raised(0, 0, 1, 0.4, 0.035)
    rim = patch(s, "powder coat", 1, 0.32, 64, SLATE)
    rim.raised(0, 0, 1, 0.32, 0.025)
    lens = patch(s, "LED array", 0.5, 0.24, 160, "#e7f6ff")
    lens.shade(((lens.X % 0.0625 < 0.008) | (lens.Y % 0.06 < 0.009)), DARK, 0.55)
    lens.raised(0, 0, 0.5, 0.24, 0.018, sunk=True)
    night[lens] = lambda x, y: op.rgb("#eef7ff")
    return steel, rim, lens


def cladding(s, name, w, h, color, ppm=54):
    r = patch(s, name, w, h, ppm, color)
    pitch = w / max(1, round(w / 1.18))
    rib = r.X % pitch
    r.shade(rib < 0.032, DARK, 0.66)
    r.light((rib > 0.032) & (rib < 0.058), WHITE, 0.44)
    for y in (0.11, h - 0.12):
        r.fill(DARK, (rib < 0.055) & (abs(r.Y - y) < 0.022))
    op.weather(r, 0.25, 0.32, 4)
    return r


def glass(r, night, x0, y0, x1, y1, count):
    op.window(r, x0, y0, x1, y1, blinds=(0.07,) * count, frame=DARK,
              trim=STEEL, sash=False, glow=0, seed_x=x0)
    # Leave the mullions dark. Use the same UV rectangles at both distances.
    previous = night.get(r)
    panes = [b for face, *b in r.sheet.lamps if face is r and x0 <= b[0] < x1]

    def lit(x, y):
        out = previous(x, y) if previous else np.zeros((len(y), x.shape[1], 3))
        for a, b, c, d in panes:
            mask = (x > a) & (x < c) & (y > b) & (y < d)
            out[mask] = op.rgb("#c9ebff")
        return out
    night[r] = lit


def beam(k, a, b, width, uv):
    """Open ends sit inside the two members the brace joins."""
    a, b = np.array(a), np.array(b)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 1, 0))
    u *= width / (2 * np.linalg.norm(u))
    v = np.cross(d, u)
    pts = [u + v, v - u, -u - v, u - v]
    for i, p in enumerate(pts):
        q = pts[(i + 1) % 4]
        k.quad([a + p, a + q, b + q, b + p], uv)


def solid(boxes):
    """One collision-only mesh made from (xmin, xmax, ymin, ymax, zmin, zmax)."""
    obj = bpy.data.objects.new("solid-colonly", bpy.data.meshes.new("solid"))
    bpy.context.scene.collection.objects.link(obj)
    hits = [(((a + b) / 2, (c + d) / 2, (e + f) / 2), (b - a, d - c, f - e))
            for a, b, c, d, e, f in boxes]
    house.solid_boxes(obj, hits)


def build(file, title, size, mass, seed, pixels, paint, model):
    name = os.path.basename(file)[:-3]
    sheet = op.Sheet(*pixels, ss=3, seed=seed)
    night = {}
    parts = paint(sheet, night)
    for far in (False, True):
        oc.reset()
        stem = name + ("_far" if far else "")
        path = os.path.join(ART, "data", stem)
        png = path + "_sheet.png"
        sheet.save(png, shrink=4 if far else 1)
        if night:
            signs.night_sheet(sheet, night, path + "_night.png", shrink=4 if far else 2)
        meshes = model(sheet, parts, far)
        for suffix, k in meshes.items():
            k.bake(strength=0.32 if far else 0.54, inset=0.38 if far else 0.16)
            obj = k.make(stem + suffix, png)
        if night:
            signs.light_up(obj.data.materials[0], path + "_night.png")
        op.export_painted(stem, ROOT, title + ". One painted material, " +
                          ("distant silhouette." if far else "full detail."))
    # A spawned prop gets a single enclosing box. Only the two barriers use it.
    if name not in ("fob_toadhop_jersey_barrier", "fob_toadhop_hesco_wall"):
        return
    prop = dict(name=title, shape="box", size=size, mass=mass,
                model="models/" + name + ".glb")
    with open(os.path.join(ROOT, "mods", "base", "props", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(prop, f, indent=2)
        f.write("\n")
