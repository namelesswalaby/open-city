"""The co-operative's concrete silo, painted, cheap enough to stand eleven in a row.

Run with:  python3 art/build.py oxgate_silo_painted
Today's size and solid shape (the silo in art/oxgate.py, which builds its whole kit at once, so the solid is taken from
today's oxgate_silo.glb as it stands). Twelve flat sides, a rim, the tin headhouse, the elevator leg and its hopper; the
ladder and the pour lines are paint. The wear is many small things spread evenly: no one mark to count down the row.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

RAD, H = 3.2, 24.0
ROUND = 2 * math.pi * RAD


def paint(s):
    p = {}
    p["shaft"] = r = s.place(ot.WIDE, 600, ROUND, H, wrap=True, name="silo wall")
    r.fill("#b5afa3")
    r.mottle(2.2, 3.5, 0.08)
    r.mottle(0.6, 0.9, 0.08)
    for y in range(3, int(H), 3):                                                 # the slip-form's pour lines
        r.shade(r.box(0, y - 0.05, ROUND, y + 0.04), "#5c564a", 0.45)
        r.light(r.box(0, y + 0.04, ROUND, y + 0.12), alpha=0.25)
    for k in range(70):                                                           # short streaks under the lines
        x, y = float(r.rng.uniform(0, ROUND - 0.2)), 3.0 * int(r.rng.integers(1, 9))
        r.drip(x, y - 0.05, float(r.rng.uniform(0.4, 1.5)), float(r.rng.uniform(0.08, 0.18)), "#6e6656", 0.3)
    u = ROUND * 3.5 / 12                                                          # the ladder, on the face to +x
    r.shade(r.box(u - 0.2, 0.3, u + 0.36, H), "#3a342c", 0.22)
    for x in (u - 0.27, u + 0.22):
        r.fill("#4a4440", r.box(x, 0.2, x + 0.08, H))
    for k in range(1, int(H / 0.4)):
        r.fill("#4a4440", r.box(u - 0.27, k * 0.4, u + 0.3, k * 0.4 + 0.07))
    r.shade(1 - op.ramp(r.Y, 0.0, 1.6), "#4a3e2a", 0.6)
    r.light(op.ramp(r.Y, H - 5, H), "#fff0d0", 0.14)
    p["rim"] = r = ot.block(s, "rim", ROUND, 0.3, 25, wide=500)
    r.fill("#a8a296")
    r.mottle(1.0, 0.2, 0.15)
    r.shade(r.box(0, 0, ROUND, 0.07), "#4a4438", 0.6)
    p["top"] = r = ot.block(s, "roof slab", 6.8, 6.8, 12)
    r.fill("#8e897e")
    r.mottle(1.5, 1.5, 0.2)
    p["tin"] = r = ot.block(s, "headhouse tin", 3.0, 3.0, 40)
    r.fill("#8d9698")
    r.mottle(1.0, 1.0, 0.14)
    for k in range(12):
        r.shade(r.box(0.25 * k, 0, 0.25 * k + 0.05, 3.0), "#3c4448", 0.4)
        r.light(r.box(0.25 * k + 0.06, 0, 0.25 * k + 0.11, 3.0), alpha=0.25)
    for k in range(14):
        r.drip(float(r.rng.uniform(0.1, 2.9)), float(r.rng.uniform(1.2, 3.0)), float(r.rng.uniform(0.4, 1.4)), 0.12, "#7a4a24", 0.45)
    p["leg"] = r = ot.block(s, "elevator leg", 0.7, 25.0, 20, wide=24)
    r.fill("#7f878a")
    r.mottle(0.3, 2.0, 0.18)
    for k in range(1, 17):
        r.shade(r.box(0, k * 1.5, 0.7, k * 1.5 + 0.12), "#2c3236", 0.6)
    r.shade(r.box(0, 0, 0.1, 25.0), "#2c3236", 0.4)
    return p


def model(t, p, far):
    n = 6 if far else 12
    sh.round_wall(t, p["shaft"], 0.0, 0.0, RAD, -0.05, H, n)
    if not far:
        sh.round_wall(t, p["rim"], 0.0, 0.0, RAD * 1.06, H, H + 0.3, n)
    yd.disc(t, p["top"], 0.0, 0.0, RAD * (1.0 if far else 1.06), H if far else H + 0.3, n)
    y0, y1 = (H, H + 3.7) if far else (H + 0.3, H + 3.3)
    t.box((0, (y0 + y1) / 2, 0), (2.6, y1 - y0, 2.6), p["tin"], sides="SNEWU" if far else "SNEW")
    if not far:                                                                   # its gable roof, ridge along x
        y, top = H + 3.3, H + 4.1
        for z in (1.5, -1.5):
            q = [(-1.5, y, z), (1.5, y, z), (1.5, top, 0.0), (-1.5, top, 0.0)]
            yd.quad(t, p["tin"], q if z > 0 else [q[1], q[0], q[3], q[2]])
        for x in (-1.3, 1.3):
            tri = [(x, y, 1.3), (x, y, -1.3), (x, top - 0.05, 0.0)]
            if x < 0:
                tri = [tri[1], tri[0], tri[2]]
            sh.shape(t, p["tin"], tri, [(0, 0), (2.6, 0), (1.3, 0.8)])
    a, b = (-RAD - 4.0, 0.0, 0.0), (-RAD - 0.2, H + 1.0, 0.0)                     # the leg up from the intake
    if far:
        yd.quad(t, p["leg"], [(a[0] - 0.35, 0, 0), (a[0] + 0.35, 0, 0), (b[0] + 0.35, b[1], 0), (b[0] - 0.35, b[1], 0)], both=True)
    else:
        yd.beam(t, p["leg"], a, b, 0.7)
        t.box((-RAD - 4.4, 0.6, 0.0), (1.8, 1.2, 1.8), p["tin"], sides="SNEWU")


def build():
    import bpy
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    name = "oxgate_silo_painted"
    png = os.path.join(here, "data", name + "_sheet.png")
    oc.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(root, "mods", "base", "models", "oxgate_silo.glb"))
    for o in list(bpy.data.objects):
        if o.name != "solid-colonly":
            bpy.data.objects.remove(o)
    bpy.data.objects["solid-colonly"].data.materials.clear()
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=673)
    p = paint(s)
    ot.pack(s)
    s.save(png)
    t = ot.T(s, False)
    model(t, p, False)
    t.k.make(name, png)
    op.export_painted(name, root, "The co-operative's concrete silo, 24 m, painted: pour lines and ladder on the wall, tin "
                      "headhouse, elevator leg and hopper. One role, `painted`. Same solid shape as oxgate_silo.")
    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    t = ot.T(s, True)
    model(t, p, True)
    t.k.make(name + "_far", small)
    op.export_painted(name + "_far", root, "From far off: the same picture a quarter the size, one surface. No solid shape.")
    oc.reset()


if __name__ == "__main__":
    build()
