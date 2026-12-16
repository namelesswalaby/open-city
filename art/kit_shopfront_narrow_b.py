"""Midwest Main Street Kit (Item 553): 1884 Italianate Narrow Shopfront (`kit_shopfront_narrow_b`,
exact 7.50 x 30.00 m, blank flat side party walls, parapet & bracketed cornice to 10.45 m — ~1.7 m
taller than `kit_shopfront_narrow`).
Cast-iron ground-floor storefront with slim columns, walkable shop, three tall arched upstairs
windows with projecting hood mouldings, heavy bracketed Italianate cornice with blank date panel
(`sign_panel`), and rear alley door. Game-painted roles: `trim`, `door`, `sign_panel`.

Run with:  python3 art/build.py kit_shopfront_narrow_b
Writes mods/base/models/kit_shopfront_narrow_b.glb and art/data/kit_shopfront_narrow_b.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4435",
    "brick_dark": "#6b3226",
    "limestone": "#d6cfc0",
    "glass": "#23333c",
    "transom": "#c89640",
    "sign_panel": "#ece6d8",
    "roof": "#3f4348",
    "concrete": "#929088",
    "floor": "#826242",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "trim": "#293f37",
    "door": "#6b2b24",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0     # exact -3.75 .. +3.75
N, S = -WZ / 2.0, WZ / 2.0     # -15.00 .. +15.00
T = 0.28
FLOOR_Y = 0.08
FLOOR2_Y = 4.35
ROOF_Y = 9.05
PARAPET_Y = 10.25


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("glass", "transom") else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow_b")
    b.first = m["brick"]

    # Foundation (-0.45..+0.08) & hardwood shop floor (strictly inside +/-3.75)
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Blank flat party side walls (flush at +/-3.75, zero projections!)
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.45) / 2.0, 0.0), (T, ROOF_Y + 0.45 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.45 + PARAPET_Y) / 2.0, S - 1.60), (T, PARAPET_Y - (ROOF_Y + 0.45), 3.20), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2.0, 0.0), (0.02, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. 1884 Cast-Iron Ground-Floor Storefront (+Z = +15.0) with 4 Slim Fluted Columns (`trim`) ---
    SHOP_X = -0.55
    STAIR_X = 2.85
    VES_Z = S - 1.15
    # Five slim cast-iron columns strictly inside +/-3.75 (max cap reach 3.59 + 0.15 = 3.74 <= 3.75!)
    for cx in (-3.59, -1.32, 0.22, 2.08, 3.59):
        b.box((cx, (FLOOR_Y + 3.68) / 2.0, S - 0.14), (0.24, 3.60, 0.24), m["trim"], solid=True)
        b.box((cx, FLOOR_Y + 0.34, S - 0.12), (0.30, 0.68, 0.30), m["trim"])
        b.box((cx, 3.55, S - 0.12), (0.30, 0.22, 0.30), m["trim"])

    # Flanking tall glass display windows + amber transom
    for wx, ww in ((-2.46, 2.04), (1.15, 1.64)):
        b.box((wx, FLOOR_Y + 0.34, S - 0.14), (ww, 0.68, 0.20), m["trim"], solid=True)
        b.box((wx, 1.88, S - 0.14), (ww, 2.24, 0.05), m["glass"])
        b.hit((wx, 1.88, S - 0.14), (ww, 2.24, 0.14))
        b.box((wx, 3.30, S - 0.14), (ww, 0.56, 0.05), m["transom"])
        b.box((wx, 3.00, S - 0.08), (ww + 0.06, 0.10, 0.12), m["trim"])
    # Vestibule side cheeks & open walk-in shop doorway (1.30 x 2.30 m)
    for vx in (-1.30, 0.20):
        b.box((vx, FLOOR_Y + 0.34, (VES_Z + S) / 2.0), (0.12, 0.68, 1.15), m["trim"], solid=True)
        b.box((vx, 1.88, (VES_Z + S) / 2.0), (0.05, 2.24, 1.10), m["glass"])
        b.hit((vx, 1.88, (VES_Z + S) / 2.0), (0.12, 2.24, 1.10))
    b.box((SHOP_X, 3.06, VES_Z), (1.52, 1.36, 0.16), m["trim"], solid=True)
    b.box((SHOP_X, 3.30, S - 0.14), (1.42, 0.56, 0.05), m["transom"])
    b.box((SHOP_X + 0.58, FLOOR_Y + 1.15, VES_Z - 0.54), (0.06, 2.26, 0.96), m["door"])
    # Upstairs flat street stair door (shut `door`)
    b.box((STAIR_X, FLOOR_Y + 1.14, S - 0.16), (1.28, 2.28, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 3.02, S - 0.14), (1.28, 0.66, 0.05), m["glass"])
    # Cast-iron lintel & blank storefront `sign_panel` (width <= 7.50)
    b.box((0.0, 3.72, S - 0.06), (WX, 0.22, 0.28), m["trim"], solid=True)
    b.box((0.0, 4.06, S - 0.03), (WX - 0.36, 0.46, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.06, S - 0.01), (WX, 0.20, 0.26), m["limestone"])

    # --- 2. Tall Italianate Upper Storey (4.35..10.25 m): 3 Tall Arched Windows with Hood Mouldings! ---
    win_xs = (-2.30, 0.0, 2.30)
    up_gaps = [(wx, 1.16, 5.15, 8.15) for wx in win_xs]
    b.wall("x", S - T / 2.0, W + T, E - T, PARAPET_Y, m["brick"], gaps=up_gaps, thick=T, bottom=FLOOR2_Y)
    for wx in win_xs:
        b.box((wx, 6.65, S - T / 2.0), (1.16, 3.00, 0.06), m["glass"])
        b.hit((wx, 6.65, S - T / 2.0), (1.16, 3.00, 0.16))
        b.box((wx, 6.65, S - 0.08), (1.16, 0.07, 0.06), m["trim"])
        # Semicircular brick arch spandrels turning the upper opening into a true round arch (r=0.58, spring y=7.57)
        y_sp, r_in, r_hd = 7.57, 0.58, 0.74
        segs = 8
        for side_s in (-1, 1):
            cx_corner = wx + side_s * r_in
            for k in range(segs // 2):
                a0 = (k / (segs // 2)) * (math.pi / 2.0)
                a1 = ((k + 1) / (segs // 2)) * (math.pi / 2.0)
                x0 = wx + side_s * math.cos(a0) * r_in
                y0 = y_sp + math.sin(a0) * r_in
                x1 = wx + side_s * math.cos(a1) * r_in
                y1 = y_sp + math.sin(a1) * r_in
                # Front & back brick spandrel triangles filling corner (cx_corner, y_sp + r_in)
                for zf, rev in ((S, side_s < 0), (S - T, side_s > 0)):
                    va = b.seen._v(*bl((cx_corner, y_sp + r_in, zf)))
                    vb = b.seen._v(*bl((x0, y0, zf)))
                    vc = b.seen._v(*bl((x1, y1, zf)))
                    f = b.seen.bm.faces.new((va, vc, vb) if rev else (va, vb, vc))
                    f.material_index = b.seen._slot(m["brick"])
                    f.smooth = False
        # True curved semicircular limestone Italianate hood moulding + keystone
        for k in range(segs):
            a0 = math.pi * k / segs
            a1 = math.pi * (k + 1) / segs
            p0 = (wx + math.cos(a0) * (r_in + 0.08), y_sp + math.sin(a0) * (r_in + 0.08), S + 0.07)
            p1 = (wx + math.cos(a1) * (r_in + 0.08), y_sp + math.sin(a1) * (r_in + 0.08), S + 0.07)
            b.beam(p0, p1, 0.16, 0.18, m["limestone"])
        b.box((wx, y_sp + r_in + 0.12, S + 0.11), (0.22, 0.30, 0.22), m["limestone"])  # keystone
        # Corbelled stone sill & hood stops
        b.box((wx, 5.06, S + 0.07), (1.42, 0.18, 0.20), m["limestone"])
        for sx in (-0.64, 0.64):
            b.box((wx + sx, 7.36, S + 0.07), (0.18, 0.42, 0.18), m["limestone"])

    # Heavy Bracketed Italianate Cornice (y = 9.25..10.15) + Central Pediment with Blank Date `sign_panel`!
    b.box((0.0, 9.55, S + 0.14), (WX, 0.54, 0.38), m["trim"], solid=True)
    b.box((0.0, 9.96, S + 0.32), (WX, 0.30, 0.72), m["trim"], solid=True)
    for bx in (-3.35, -2.25, -1.12, 0.0, 1.12, 2.25, 3.35):
        b.box((bx, 9.48, S + 0.42), (0.20, 0.68, 0.44), m["trim"])
    # Raised central crown pediment (to 10.95 m) holding blank stone/painted date panel (`sign_panel`)
    b.box((0.0, 10.45, S + 0.16), (2.70, 0.78, 0.42), m["trim"], solid=True)
    b.box((0.0, 10.88, S + 0.20), (2.10, 0.26, 0.48), m["trim"])
    b.box((0.0, 10.45, S + 0.40), (1.65, 0.40, 0.06), m["sign_panel"])

    # --- 3. Interior Ceilings, Shop Counter & Rear Alley Wall (-Z = -15.0) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.box((2.10, FLOOR_Y + 0.50, 2.00), (1.40, 1.00, 6.20), m["counter"], solid=True)
    # Rear alley wall with open 1.15 x 2.20 m alley door at x = -1.65 & 2 upstairs flat windows
    b.wall("x", N + T / 2.0, W + T, E - T, ROOF_Y + 0.45, m["brick_dark"],
           gaps=[(-1.65, 1.15, FLOOR_Y, FLOOR_Y + 2.20),
                 (-1.65, 1.10, 5.20, 7.60), (1.65, 1.10, 5.20, 7.60)],
           thick=T, bottom=FLOOR_Y)
    for wx in (-1.65, 1.65):
        b.box((wx, 6.40, N + T / 2.0), (1.10, 2.40, 0.06), m["glass"])
        b.hit((wx, 6.40, N + T / 2.0), (1.10, 2.40, 0.16))
    b.box((-1.15, FLOOR_Y + 1.10, N + T + 0.48), (0.06, 2.18, 0.94), m["door"])
    b.box((-1.65, 0.04, N - 0.45), (1.50, 0.12, 0.90), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit: 1884 Italianate Narrow Shopfront (`kit_shopfront_narrow_b`, exact "
        "7.50 x 30.00 m, cornice 10.11 m, crown pediment 11.01 m — ~1.5 m taller than `kit_shopfront_narrow`, "
        "blank flat side party walls strictly +/-3.75 m, street +Z). Cast-iron columned ground storefront "
        "with open walk-in door (-0.55, 0.08, +13.85, 1.30 x 2.30 m clear), three tall semicircular-arched "
        "upstairs windows with curved stone hood mouldings & keystones, heavy bracketed Italianate cornice "
        "with blank date `sign_panel`, and open rear alley door (-1.65, 0.08, -15.00, 1.15 x 2.20 m). "
        "Game-painted roles: `trim`, `door`, `sign_panel`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_narrow_b", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow_b", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 5.0, 0.0)))


if __name__ == "__main__":
    build()
