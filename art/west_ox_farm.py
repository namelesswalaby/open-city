"""River-bottom homesteads. Run python3 art/build.py west_ox_farm.
Ground at zero, entry faces +Z. Dimensions below exclude the eaves and stoops.
"""
import os
import sys
from typing import NamedTuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
import bpy
import oc_build as oc
import oc_house as house
import oc_painter as op


class Plan(NamedTuple):
    kind: str
    x: float  # half spans
    z: float
    eave: float
    rise: float
    opening: float
    head: float
    coat: str
    accent: str
    roof: str
    seed: int
    porch: float = 0


PLANS = [
    Plan("house", 4, 5, 5.6, 2.7, 1.24, 2.26, "#dfc583", "#456858", "#584e49", 1981, 3.85),
    Plan("ranch", 6, 4, 3.1, 1.65, 1.24, 2.26, "#97afa5", "#9b4935", "#53595b", 1973, 2.15),
    Plan("pole_barn", 7, 11, 5.2, 1.9, 5.8, 4.4, "#a04e39", "#723e32", "#aaa99e", 1990),
    Plan("corn_crib", 2, 4, 3.4, 1.85, 1.4, 2.4, "#987048", "#553d32", "#80513e", 1956),
    Plan("seed_shed", 3, 3, 2.8, 0.95, 1.8, 2.25, "#afb1a0", "#45635a", "#6d7873", 2005),
]
CREAM = "#e8dbbb"
DARK = "#392e29"


def tin(r, paint):
    r.fill(paint)
    r.mottle(0.4, 2, 0.12)
    for i in range(1, int(r.mw / 0.38) + 1):
        u = i * 0.38
        r.shade(r.box(u - 0.045, 0, u, r.mh), DARK, 0.54)
        r.light(r.box(u, 0, u + 0.04, r.mh), CREAM, 0.45)
        if i % 3 == 1:
            r.drip(u, r.mh, r.rng.uniform(0.35, r.mh), 0.14, "#913718", 0.72)
    r.fill("#974528", op.ramp(r.noise(0.22, 0.65), 0.6, 0.81), 0.8)


def elevation(r, p, face):
    w, h = r.mw, p.eave
    mid = w / 2
    if p.porch:
        op.siding(r, p.coat, worn=0.9)
        for y in ([0.93, 3.79] if p.kind == "house" else [0.88]):
            for i, x in enumerate([mid * 0.41, mid * 1.59]):
                for side in (-1, 1):
                    u = x + side * 0.87
                    r.fill(p.accent, r.box(u - 0.14, y, u + 0.14, y + 1.33))
                    r.raised(u - 0.12, y + 0.06, u + 0.12, y + 1.27, 0.04, sunk=True)
                op.window(r, x - 0.61, y, x + 0.61, y + 1.33, frame=p.accent,
                          blinds=(0.13 + 0.52 * i, 0.21), seed_x=x)
        if face == "front":
            r.fill(p.accent, r.box(mid - 0.75, 0, mid + 0.75, 2.4))
            r.fill(CREAM, r.box(mid - 0.2, 2.42, mid + 0.2, 2.57))
            op.glows(r, mid - 0.2, 2.42, mid + 0.2, 2.57)
    elif p.kind == "corn_crib":
        house.planks(r, p.coat, wide=0.21)
        for i in range(1, int(r.mh / 0.21)):
            r.fill("#33251b", r.box(0, i * 0.21, w, i * 0.21 + 0.065))
        for i in range(int(w / 2)):
            r.fill(p.accent, r.box(i * 2, 0, i * 2 + 0.14, h))
            if face != "front":
                r.fill(p.accent, r.line(i * 2, 0.3, i * 2 + 2, h, 0.14))
    else:
        tin(r, p.coat)
        r.fill(p.accent, r.box(0, 0, w, 0.64))
        if face != "front":
            for i in range(int(w / 3)):
                x = (i + 0.5) * w / int(w / 3)
                op.window(r, x - 0.74, h - 1.15, x + 0.74, h - 0.42, lights=False)
    for x in (0, w - 0.14):
        r.fill(CREAM, r.box(x, 0, x + 0.14, h))
    if face != "side":
        # Louvered vent under the peak.
        for i in range(5):
            y = h + p.rise * 0.13 + 0.075 * i
            r.fill(DARK, r.box(mid - 0.43, y, mid + 0.43, y + 0.06))
            r.fill(CREAM, r.box(mid - 0.43, y, mid + 0.43, y + 0.024))
    if face == "front" and not p.porch:
        r.fill(DARK, r.box(mid - p.opening, p.head, mid + p.opening, p.head + 0.11))
        if p.kind == "seed_shed":
            r.letters("SEED", mid, 2.49, 0.25, DARK)
    op.weather(r, foot=0.75, runs=7)


def paint(p, png):
    s = op.Sheet(1024, 768, ss=2, seed=p.seed)
    a = house.swatches(s, dict(trim=CREAM, dark=DARK, accent=p.accent, iron="#65635a",
                               clay="#a75136", straw="#cb9e50", wood="#946840", linen="#d1bf98"))
    for face in ("front", "back", "side"):
        side = face == "side"
        w, h = (2 * p.z, p.eave) if side else (2 * p.x, p.eave + p.rise)
        r = a[face] = s.place(352, round(352 * h / w), w, h, name=face)
        elevation(r, p, face)
    span = 2 * p.z + 0.6
    slope = (p.x + 0.32) * (1 + (p.rise / p.x)**2)**0.5
    r = a["roof"] = s.place(328, round(328 * slope / span), span, slope, name="roof")
    if p.porch:
        house.roofing(r, p.roof, mend=3, moss=0.55)
    else:
        tin(r, p.roof)
    r = a["leaf"] = s.place(round(160 * p.opening / p.head) if p.porch else round(80 * p.opening / p.head),
                             160, p.opening if p.porch else p.opening / 2, p.head, name="slider")
    house.planks(r, p.accent, wide=0.24)
    for y in (0.15, r.mh - 0.15):
        r.fill(CREAM, r.box(0, y - 0.06, r.mw, y + 0.06))
    r.fill(CREAM, r.line(0, 0.15, r.mw, r.mh - 0.15, 0.11))
    r.fill(DARK, r.box(0.07, 0.9, 0.16, 1.22))
    r = a["floor"] = s.place(round(180 * p.x / p.z), 180, 2 * p.x, 2 * p.z, name="floor")
    if p.porch:
        house.planks(r, "#997451", wide=0.24)
    else:
        op.plaster(r, "#938b79")
        for x in (0.37, 0.63):
            r.shade(r.box(x * r.mw - 0.18, 0, x * r.mw + 0.18, r.mh, 0.14), DARK, 0.48)
    r = a["lining"] = s.place(208, round(312 / p.x), 2 * p.x, 3, name="lining")
    house.planks(r, "#ceb996" if p.porch else "#997957", wide=0.28)
    r.fill(p.accent, r.box(0, 0, r.mw, 0.56))
    op.weather(r)
    r = a["stack"] = s.place(96, 96, 1.2, 1.2, name="stack")
    if p.porch:
        op.brick(r, "#904b36")
    else:
        house.planks(r, "#bf9056", wide=0.2)
        r.fill(DARK, r.box(0.45, 0.92, 0.75, 1.02))
        r.letters("OX", 0.6, 0.35, 0.34, DARK)
    s.save(png)
    return s, a


def furnish(k, p, uv):
    x, z = p.x - 0.2, p.z - 0.2

    def block(a, b, c, d, e, f, colour):
        k.box(a, b, c, d, e, f, uv[colour], "NSEWU")

    if p.porch:
        # Kitchen counter, icebox, a daybed with a folded blanket, table and stools.
        block(-x, -x + 3.2, 0.06, 0.91, -z, -z + 0.7, "accent")
        block(-x, -x + 3.2, 0.91, 0.98, -z, -z + 0.74, "trim")
        block(-x + 0.3, -x + 1.2, 0.98, 1, -z + 0.1, -z + 0.6, "iron")
        block(-x + 3.25, -x + 4.05, 0.06, 1.95, -z, -z + 0.75, "linen")
        block(x - 1.3, x, 0.06, 0.51, -z, -z + 2.3, "wood")
        block(x - 1.3, x, 0.51, 0.7, -z, -z + 2.3, "trim")
        block(x - 1.32, x, 0.7, 0.76, -z + 0.9, -z + 2.32, "accent")
        block(x - 1.1, x - 0.2, 0.7, 0.84, -z + 0.1, -z + 0.55, "linen")
        block(-2.5, -2.2, 0.06, 0.79, 0.1, 0.4, "wood")
        block(-3.1, -1.6, 0.79, 0.88, -0.3, 0.8, "wood")
        for t in (-0.86, 1.05):
            block(-2.6, -2.1, 0.06, 0.5, t, t + 0.46, "accent")
    else:
        # Drying bins, a seed sorting bench or pallet stacks beside a tractor aisle.
        if p.kind == "corn_crib":
            for side in (-1, 1):
                a = -x if side < 0 else x - 0.79
                block(a, a + 0.79, 0.06, 1.37, -z, z - 0.6, "lining")
                block(a + 0.04, a + 0.75, 1.37, 1.47, -z, z - 0.7, "straw")
        elif p.kind == "seed_shed":
            block(-x, x, 0.06, 0.93, -z, -z + 0.8, "accent")
            block(-x, x, 0.93, 1, -z, -z + 0.84, "wood")
            for i in range(4):
                block(i - 2, i - 1.4, 1, 1.42, -z + 0.1, -z + 0.6, "stack")
        else:
            for i in range(6):
                t = -z + 4 * i
                for a in (-x, x - 0.24):
                    block(a, a + 0.24, 0.06, p.eave, t, t + 0.24, "wood")
                block(-x, x, 4.75, 5, t, t + 0.24, "wood")
        for i in range(6 if p.kind == "pole_barn" else 2):
            a = x - 1.25 if p.kind != "corn_crib" else -0.6
            t = -z + (1.4 * (i // 2) if p.kind != "seed_shed" else 1.1)
            y = 0.06 + i % 2
            block(a, a + 1.2, y, y + 1, t, t + 1.2, "stack")


def model(s, a, p, far):
    k = op.Skin(s)
    uv = {name: r.uv() for name, r in a.items()}
    x, z, h, peak = p.x, p.z, p.eave, p.eave + p.rise
    d, top = p.opening / 2, p.head
    piers = [(-x, -d, 0), (d, x, 0), (-d, d, top)]
    for l, r, y in piers:
        k.south(l, r, y, h, z, a["front"].uv(l + x, y, r + x, h))
    k.north(-x, x, 0, h, -z, a["back"].uv(0, 0, 2*x, h))
    k.east(-z, z, 0, h, x, uv["side"])
    k.west(-z, z, 0, h, -x, uv["side"])
    for sign, face in [(1, "front"), (-1, "back")]:
        u, v, w, t = a[face].uv(0, h, 2*x, peak)
        m = (u + w) / 2
        k.quad_uv([(-sign*x, h, sign*z), (sign*x, h, sign*z),
                   (sign*0.02, peak, sign*z), (-sign*0.02, peak, sign*z)],
                  [(u, v), (w, v), (m+1, t), (m-1, t)])
        # Each roof plane has a soffit, two rakes and a drip edge.
        e = sign * (x + 0.32)
        y = h - 0.32 * p.rise / x
        f = sign * (z + 0.3)
        base = [(e, y, f), (e, y, -f), (0, peak, -f), (0, peak, f)]
        cap = [(i, j + 0.15, l) for i, j, l in base]
        k.quad(cap, uv["roof"])
        if not far:
            k.quad(base[::-1], uv["wood"])
        for i in (0, 1, 3):
            j = (i + 1) % 4
            k.quad([base[i], base[j], cap[j], cap[i]], uv["trim"])
    if far:
        k.south(-d, d, 0, top, z, uv["dark"])
    if p.porch:
        b = p.porch
        k.box(-b, b, 0, 0.06, z, z + 1.8, uv["wood"], "SEWU")
        k.box(-b, b, 2.62, 2.8, z, z + 1.85, uv["trim"], "SEWUD", {"U": uv["roof"]})
        for i in ([-b+0.2, b-0.2] if far or b < 3 else [-b+0.2, -1.2, 1.2, b-0.2]):
            k.box(i-0.08, i+0.08, 0.06, 2.62, z+1.53, z+1.69, uv["accent"], "NSEW")
        k.box(-1.55, -0.9, peak-1.1, peak+0.55, -2, -1.3, uv["stack"], "NSEWU")
        if not far:
            k.box(-1.62, -0.83, peak+0.55, peak+0.68, -2.07, -1.23, uv["iron"])
            k.box(d, d+0.08, 0.06, top, z-1.42, z-0.18, uv["leaf"])
            # Slatted porch seat and two clay pots.
            k.box(-b+0.25, -b+0.76, 0.45, 0.54, z+0.16, z+1.48, uv["wood"])
            for t in (0.24, 1.3):
                k.box(-b+0.29, -b+0.72, 0.06, 0.45, z+t, z+t+0.09, uv["accent"])
                k.box(b-0.84, b-0.51, 0.06, 0.42, z+t-0.1, z+t+0.22, uv["clay"], "NSEWU", {"U": uv["dark"]})
    else:
        k.box(-2*d, 2*d, top, top+0.12, z, z+0.18, uv["iron"])
        for i in (-2*d, d):
            k.box(i, i+d, 0.03, top, z+0.02, z+0.13, uv["accent"], "SEWU",
                  {"S": uv["leaf"] if i > 0 else op.flip(uv["leaf"])})
    if p.kind == "corn_crib":
        # Slatted ridge vent and a rain cap over the drying bins.
        k.box(-0.41, 0.41, peak-0.4, peak+0.63, -0.6, 0.6, a["side"].uv(0.2, 1, 1.4, 2), "NSEW")
        k.box(-0.55, 0.55, peak+0.63, peak+0.76, -0.74, 0.74, uv["iron"])
    elif p.kind == "seed_shed":
        k.box(-2.1, 2.1, 2.36, 2.45, z, z+1.1, uv["accent"], "SEWUD")
        for i in (-2, 2):
            k.box(i-0.06, i+0.06, 0, 2.36, z+0.9, z+1.02, uv["wood"], "NSEW")
    if not far:
        k.box(-d, d, 0, 0.06, z-0.18, z, uv["wood"], "SU")
        k.east(z-0.18, z, 0, top, -d, uv["trim"])
        k.west(z-0.18, z, 0, top, d, uv["trim"])
        k.down(-d, d, z-0.18, z, top, uv["trim"])
        k.start_inside()
        ix, iz = x-0.18, z-0.18
        ceiling = 2.85 if p.porch else h
        k.up(-ix, ix, -iz, iz, 0.06, uv["floor"])
        k.down(-ix, ix, -iz, iz, ceiling, uv["wood"])
        k.south(-ix, ix, 0, ceiling, -iz, uv["lining"])
        k.west(-iz, iz, 0, ceiling, ix, uv["lining"])
        k.east(-iz, iz, 0, ceiling, -ix, uv["lining"])
        for l, r, y in piers:
            k.north(max(-ix, l), min(ix, r), y, ceiling, iz, uv["lining"])
        furnish(k, p, uv)
    k.bake(rays=48, strength=0.3 if far else 0.55, inset=0.55)
    return k


def build(p):
    name = "west_ox_farm_" + p.kind
    png = os.path.join(HERE, "data", name + "_sheet.png")
    s, a = paint(p, png)
    for far in (False, True):
        oc.reset()
        label = name + ("_far" if far else "")
        k = model(s, a, p, far)
        if far:
            small = png.replace("_sheet", "_far_sheet")
            s.save(small, shrink=4)
            k.make(label, small)
        else:
            k.make(label, png, part="outside")
            k.make("inside", png, part="inside")
            # Reuse the low-poly faces so the doorway, roof slopes and fittings all collide.
            mesh = bpy.data.meshes.new("solid")
            points = [(x, -z, y) for pts, *_ in k.quads for x, y, z in pts]
            mesh.from_pydata(points, [], [tuple(range(i, i+4)) for i in range(0, len(points), 4)])
            bpy.context.collection.objects.link(bpy.data.objects.new("solid-colonly", mesh))
        rec = op.export_painted(label, os.path.dirname(HERE), "West Ox. " + (
            "Distant shell." if far else "Ground floor open to +Z. %d exterior triangles." % (2*k.inner)))
        assert rec["triangles_drawn"] <= (100 if far else 600)


if __name__ == "__main__":
    for plan in PLANS:
        if os.getenv("OC_ONLY", plan.kind) == plan.kind:
            build(plan)
