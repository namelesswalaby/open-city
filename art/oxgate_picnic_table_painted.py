"""The painted municipal park picnic table: today's `oxgate_picnic_table` (2.18 x 1.53 m, asymmetrical east
wheelchair overhang with cantilever brace, shorter two-plank side benches, painted green steel-pipe walk-through
frame, off-center umbrella sleeve and brass property tag) drawn the painted way.

Same tabletop, benches, accessible east overhang, pipe frame and solid shape as today's model, which is not
changed. The five tabletop planks, the newer replacement plank, plank gaps, galvanized carriage bolts, umbrella
collar ring, cup stain and brass inventory plate are paint. Includes `oxgate_picnic_table_painted_far`.

Run with:  python3 art/build.py oxgate_picnic_table_painted
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import numpy as np
import oc_build as oc
import oc_house as oh
import oc_painter as op
from oc_painter import NIGHT, RUST, SOOT, STAIN, Sheet, Skin, mix, ramp

NAME = "oxgate_picnic_table_painted"
TODAY = "oxgate_picnic_table"


def beam(k, a, b, w, h, uv, caps=False, end_uv=None):
    """Outward-wound four-sided box beam between game points a and b; u runs along the beam."""
    pa, pb = np.array(a, float), np.array(b, float)
    v = pb - pa
    L = float(np.linalg.norm(v))
    if L < 1e-6:
        return
    d = v / L
    ref = np.array((0.0, 1.0, 0.0)) if abs(d[1]) < 0.99 else np.array((0.0, 0.0, 1.0))
    right = np.cross(ref, d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    c = [
        -right * (w / 2) + up * (h / 2),
        right * (w / 2) + up * (h / 2),
        right * (w / 2) - up * (h / 2),
        -right * (w / 2) - up * (h / 2),
    ]
    for i in range(4):
        j = (i + 1) % 4
        k.quad([pa + c[i], pb + c[i], pb + c[j], pa + c[j]], uv)
    if caps:
        cu = end_uv or uv
        k.quad([pa + c[0], pa + c[1], pa + c[2], pa + c[3]], cu)
        k.quad([pb + c[1], pb + c[0], pb + c[3], pb + c[2]], cu)


def paint_plank_grain(r, x0, y0, x1, y1, base_col, worn=0.35):
    m = r.box(x0, y0, x1, y1)
    r.fill(base_col, m)
    grain = r.noise(0.55, 0.035, 3)
    r.shade(m * (1 - ramp(grain, 0.25, 0.55)), "#472e19", 0.24)
    r.light(m * ramp(grain, 0.65, 0.90), "#dfba8c", 0.16 * (1 + worn))
    # Subtle bevel along plank edges
    r.light(r.box(x0, y1 - 0.010, x1, y1), "#ffe8c8", 0.22)
    r.shade(r.box(x0, y0, x1, y0 + 0.012), "#3a2414", 0.32)


def paint(png):
    s = Sheet(256, 256, ss=4, seed=5209)
    p = {}

    # 1. Five-plank tabletop (2.18 x 0.782 m): x runs -1.04..+1.14 (0..2.18), y runs +Z.. -Z (+0.391..-0.391 -> 0..0.782)
    # Note: Skin.up maps u along +X (x0 -> x1) and v_bottom..v_top along +Z -> -Z (z1 -> z0), so piece Y=0 is z=+0.391 (+Z front)
    # and piece Y=mh is z=-0.391 (-Z rear)!
    r = p["top"] = s.place(160, 60, 2.18, 0.782, name="tabletop")
    r.fill("#22160d")  # dark shadow in gaps between planks
    plank_zs = (-0.32, -0.16, 0.0, 0.16, 0.32)
    tx = lambda gx: gx - (-1.04)
    ty = lambda gz: 0.391 - gz
    for idx, pz in enumerate(plank_zs):
        yc = ty(pz)
        col = "#c2905c" if idx == 3 else ("#946740" if idx != 0 else "#8b5f3a")
        paint_plank_grain(r, 0.0, yc - 0.071, 2.18, yc + 0.071, col, worn=0.15 if idx == 3 else 0.45)
        for lx in (-0.82, 0.54):
            bx = tx(lx)
            r.shade(r.oval(bx, yc, 0.022, 0.022), NIGHT, 0.45)
            r.fill("#a4aeb6", r.oval(bx, yc, 0.016, 0.016))
            r.light(r.oval(bx - 0.004, yc + 0.004, 0.007, 0.007), "#eef4f8", 0.5)

    # Big soft sun/elbow wear across middle & east accessible end, plus one faint coffee ring
    r.light(r.oval(1.15, 0.39, 0.75, 0.30, 0.8), "#e6cba8", 0.14)
    r.shade(r.oval(1.75, 0.25, 0.075, 0.075) - r.oval(1.75, 0.25, 0.056, 0.056), "#4f321b", 0.38)
    r.shade((1 - ramp(np.minimum(r.X, 2.18 - r.X), 0.0, 0.10)) * (r.noise(0.05, 0.02, 2) > 0.55), "#3b2514", 0.35)

    # Off-center galvanized steel umbrella socket collar & dark hole at x = -0.22, z = 0.0
    ux, uy = tx(-0.22), ty(0.0)
    r.shade(r.oval(ux + 0.008, uy - 0.008, 0.060, 0.060), NIGHT, 0.5)
    r.fill("#9ea7b0", r.oval(ux, uy, 0.056, 0.056))
    r.light(r.oval(ux - 0.010, uy + 0.010, 0.044, 0.044), "#dce4ea", 0.35)
    r.fill("#1d2024", r.oval(ux, uy, 0.032, 0.032))

    # 2. Tabletop underside with dark end cleats & cross-arm shadow
    r = p["under"] = s.place(96, 36, 2.18, 0.782, name="tabletop underside")
    oh.planks(r, "#6d4a2d", 0.16, 0.2)
    for ex in (-0.98, 1.06):
        cx = tx(ex)
        r.fill("#4f341e", r.box(cx - 0.04, 0.02, cx + 0.04, 0.762))
        r.shade(r.box(cx - 0.07, 0.02, cx + 0.07, 0.762), NIGHT, 0.35)

    # 3. Front (+Z) and rear (-Z) two-plank benches (1.76 x 0.286 m)
    for label, front in (("bench_front", True), ("bench_back", False)):
        r = p[label] = s.place(128, 24, 1.76, 0.286, name=label.replace("_", " "))
        r.fill("#22160d")
        bx_fn = lambda gx: gx - (-1.00)
        for dz_i, yc in enumerate((0.215, 0.071)):  # dz = -0.075 (inner/north) -> y=0.215; dz = +0.075 (outer/south) -> y=0.071
            outer_front = front and (dz_i == 1)
            col = "#704b2d" if outer_front else "#966941"
            paint_plank_grain(r, 0.0, yc - 0.068, 1.76, yc + 0.068, col, worn=0.5)
            for lx in (-0.82, 0.54):
                px = bx_fn(lx)
                r.shade(r.oval(px, yc, 0.020, 0.020), NIGHT, 0.45)
                r.fill("#a4aeb6", r.oval(px, yc, 0.015, 0.015))
        # Soft sitting polish across seat center
        r.light(r.oval(0.88, 0.143, 0.58, 0.11, 0.8), "#e5c8a2", 0.16)

    # 4. tabletop & bench side/end edge strip
    r = p["edge"] = s.place(128, 12, 2.18, 0.06, name="cedar edge")
    r.fill("#865c38")
    r.mottle(0.4, 0.04, 0.10)
    r.shade(1 - ramp(r.Y, 0.0, 0.025), "#422a17", 0.4)

    r = p["end_grain"] = s.place(64, 12, 0.782, 0.06, name="plank ends")
    r.fill("#734e2f")
    r.mottle(0.08, 0.03, 0.12)
    for g in (0.151, 0.311, 0.471, 0.631):
        r.fill("#22160d", r.box(g - 0.010, 0, g + 0.010, 0.06))

    # 5. Painted green steel frame pipe & west leg with municipal brass inventory tag
    r = p["frame"] = s.place(96, 16, 1.48, 0.20, name="green pipe frame")
    r.fill("#2b5940")
    r.mottle(0.6, 0.12, 0.08)
    r.light(r.box(0, 0.13, 1.48, 0.18), "#82b396", 0.22)
    r.shade(r.box(0, 0.0, 1.48, 0.05), "#142b1e", 0.42)
    r.shade((1 - ramp(r.X, 0.0, 0.32)) * (0.4 + 0.6 * r.noise(0.15, 0.10)), SOOT, 0.4)

    r = p["west_leg"] = s.place(64, 16, 0.80, 0.20, name="west leg with brass tag")
    r.fill("#2b5940")
    r.mottle(0.4, 0.12, 0.08)
    r.light(r.box(0, 0.13, 0.80, 0.18), "#82b396", 0.20)
    # Municipal brass tag riveted partway up the front-west A-frame leg
    r.fill("#d4a83e", r.box(0.46, 0.04, 0.60, 0.16))
    r.raised(0.46, 0.04, 0.60, 0.16, 0.012)
    for rx in (0.478, 0.582):
        r.fill("#6e5214", r.oval(rx, 0.10, 0.008, 0.008))

    r = p["umbrella_tube"] = s.place(16, 32, 0.16, 0.40, name="umbrella sleeve")
    r.fill("#98a2aa")
    r.mottle(0.1, 0.2, 0.06, warm=False)
    r.fill("#727b84", r.box(0, 0.0, 0.16, 0.08))
    r.light(r.box(0.03, 0, 0.07, 0.40), "#dce5ec", 0.32)

    s.save(png)
    return s, p


def build_near(s, p):
    k = Skin(s)
    fg = p["frame"].uv()
    wleg = p["west_leg"].uv()
    edge = p["edge"].uv()
    ends = p["end_grain"].uv()

    # 1. Painted dark-green steel-pipe walk-through frame
    leg_xs = (-0.82, 0.54)
    for idx, lx in enumerate(leg_xs):
        for fz in (-0.62, 0.62):
            k.box(lx - 0.04, lx + 0.04, -0.18, 0.02, fz - 0.06, fz + 0.06, fg, "NSEW")
        # Bottom runner skid pipe along Z
        beam(k, (lx, 0.035, -0.68), (lx, 0.035, 0.68), 0.065, 0.065, fg, caps=True)
        # Angled A-frame legs
        beam(k, (lx, 0.05, -0.58), (lx, 0.72, -0.24), 0.065, 0.065, fg)
        beam(k, (lx, 0.05, 0.58), (lx, 0.72, 0.24), 0.065, 0.065, wleg if idx == 0 else fg)
        # Bench & tabletop cross-arms
        beam(k, (lx, 0.415, -0.74), (lx, 0.415, 0.74), 0.065, 0.065, fg, caps=True)
        beam(k, (lx, 0.715, -0.38), (lx, 0.715, 0.38), 0.065, 0.065, fg, caps=True)

    # Central spine & asymmetric diagonal sway braces (east cantilever brace for wheelchair overhang)
    beam(k, (-0.82, 0.36, 0.0), (0.54, 0.36, 0.0), 0.06, 0.06, fg)
    beam(k, (-0.82, 0.70, 0.0), (-0.30, 0.38, 0.0), 0.055, 0.055, fg)
    beam(k, (0.54, 0.42, 0.0), (0.98, 0.71, 0.0), 0.055, 0.055, fg)

    # Off-center galvanized umbrella guide tube
    beam(k, (-0.22, 0.36, 0.0), (-0.22, 0.75, 0.0), 0.052, 0.052, p["umbrella_tube"].uv())

    # 2. Unified five-plank cedar tabletop box (-1.04..+1.14, y = 0.748..0.804, z = -0.391..+0.391)
    k.box(-1.04, 1.14, 0.748, 0.804, -0.391, 0.391, edge, "NSEWUD",
          uvs={"U": p["top"].uv(), "D": p["under"].uv(), "E": ends, "W": ends})

    # 3. Front (+Z) and rear (-Z) unified two-plank bench boxes (-1.00..+0.76, y = 0.448..0.500)
    b_end = p["end_grain"].uv(0, 0, 0.31, 0.06)
    b_under = p["under"].uv(0, 0, 1.76, 0.286)
    k.box(-1.00, 0.76, 0.448, 0.500, 0.477, 0.763, edge, "NSEWUD",
          uvs={"U": p["bench_front"].uv(), "D": b_under, "E": b_end, "W": b_end})
    k.box(-1.00, 0.76, 0.448, 0.500, -0.763, -0.477, edge, "NSEWUD",
          uvs={"U": p["bench_back"].uv(), "D": b_under, "E": b_end, "W": b_end})

    k.bake(strength=0.45, reach=1.6, ground=(0.82, 1.2))
    return k


def build_far(s, p):
    """Compact distance LOD (62 triangles, 1 surface)."""
    k = Skin(s)
    fg = p["frame"].uv()
    edge = p["edge"].uv()

    for lx in (-0.82, 0.54):
        beam(k, (lx, 0.02, -0.58), (lx, 0.74, -0.22), 0.07, 0.07, fg)
        beam(k, (lx, 0.02, 0.58), (lx, 0.74, 0.22), 0.07, 0.07, fg)
    k.box(-1.04, 1.14, 0.748, 0.804, -0.391, 0.391, edge, "NSEWU", uvs={"U": p["top"].uv()})
    k.box(-1.00, 0.76, 0.448, 0.500, 0.477, 0.763, edge, "NSEWU", uvs={"U": p["bench_front"].uv()})
    k.box(-1.00, 0.76, 0.448, 0.500, -0.763, -0.477, edge, "NSEWU", uvs={"U": p["bench_back"].uv()})

    k.bake(strength=0.25, inset=0.5, ground=(0.85, 1.2))
    return k


def main():
    oc.reset()
    png = os.path.join(HERE, "data", NAME + "_sheet.png")
    solid = op.borrow_solid(importlib.import_module(TODAY), NAME)
    s, p = paint(png)
    k = build_near(s, p)
    k.make(NAME, png)
    solid.name = "solid-colonly"
    op.export_painted(
        NAME,
        ROOT,
        "The painted municipal park picnic table: five-plank cedar top with one newer replacement plank, "
        "accessible east overhang, shorter side benches, green pipe walk-through frame, umbrella collar and "
        "brass tag. One role, `painted`, in its own colors. Same solid shape as oxgate_picnic_table.",
    )

    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    kf = build_far(s, p)
    kf.make(NAME + "_far", small)
    op.export_painted(NAME + "_far", ROOT, "From far off: the painted picnic table, one surface, no solid shape.")
    oc.reset()


if __name__ == "__main__":
    main()
