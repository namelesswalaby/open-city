"""Midwest Kit: dual-tenant florist & uniforms retail block (`kit_florist_uniforms`).

Built to the exact 30.00 x 22.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main north: frontage 30 m along X, depth 22 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 30.00 x 22.00 m (storefront recessed 0.65 m under a flush front canopy soffit
    so the building meets the exact 30.00 x 22.00 m wall envelope; parapet 5.20 m).
  * Two independent street-front shops separated by a central brick pilaster and solid party wall
    at x = 0.00, each with its own blank `sign_panel` (12.80 x 0.90 m each) and its own open
    1.80 x 2.35 m front double doorway (+Z) and 1.40 x 2.20 m rear service doorway (-Z):
    - West shop (Florist, x = -15..0): warm cream-brick trim, sage fascia stripe, broad display
      windows with visible stepped flower display tiers, colorful floral buckets (red, yellow,
      lavender, foliage), glass-front floral cooler on the West wall, and wooden wrapping counter.
    - East shop (Uniforms & Workwear, x = 0..+15): slate-navy fascia stripe, display windows with
      hanging garment displays, 4 long parallel chrome clothing rails loaded with navy/khaki/white
      uniforms, 2 fitting cubicles on the East wall, and checkout counter near the rear.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9d6850",           # Warm buff-terracotta commercial brick
    "stone": "#d8d1c2",           # Pale limestone piers, sill & coping
    "sage": "#4a735c",            # Florist bay accent fascia
    "navy": "#2c425c",            # Uniform shop accent fascia & workwear
    "sign_panel": "#f5f1e6",      # Twin blank tenant sign panels
    "glass": "#243642",
    "mullion": "#4c545c",
    "concrete": "#929088",
    "tile_florist": "#e2d8c5",    # Warm quarry tile in florist bay
    "tile_uniform": "#d6dadf",    # Crisp light grey vinyl tile in uniform shop
    "plaster": "#efeae0",
    "wood": "#7f5838",            # Florist display stands & checkout counters
    "chrome": "#bcc4cc",          # Clothing rails & cooler trim
    "cooler": "#dce5e8",          # Floral refrigerated cabinet
    "foliage": "#3e6b3a",
    "flower_red": "#b53f3c",
    "flower_gold": "#d9a536",
    "flower_lilac": "#8a689e",
    "khaki": "#b5a07a",
    "white_coat": "#ebeee8",
    "door": "#424a52",
    "roof": "#494745",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 30.00, 22.00             # Exact 30.00 x 22.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -15.00 .. +15.00
N, S = -WZ / 2.0, WZ / 2.0        # -11.00 .. +11.00
FRONT_Z = S - 0.65                # Storefront glass & doors set back 0.65 m under canopy soffit
T = 0.28
FLOOR_Y = 0.06
CEIL_Y = 3.90
PARAPET_Y = 5.20


def _flower_stand(b, m, cx, cz):
    """Two-tier wooden florist display stand with vibrant floral buckets."""
    b.box((cx, FLOOR_Y + 0.34, cz), (2.40, 0.68, 1.05), m["wood"], solid=True)
    b.box((cx, FLOOR_Y + 0.78, cz - 0.16), (2.30, 0.22, 0.48), m["wood"])
    palette = ("flower_red", "flower_gold", "flower_lilac", "foliage")
    for idx, ox in enumerate((-0.82, -0.27, 0.27, 0.82)):
        b.box((cx + ox, FLOOR_Y + 0.82, cz + 0.22), (0.38, 0.28, 0.34), m["foliage"])
        b.box((cx + ox, FLOOR_Y + 1.02, cz + 0.22), (0.34, 0.18, 0.30), m[palette[idx]])
        b.box((cx + ox, FLOOR_Y + 1.04, cz - 0.18), (0.38, 0.30, 0.34), m["foliage"])
        b.box((cx + ox, FLOOR_Y + 1.24, cz - 0.18), (0.34, 0.18, 0.30), m[palette[(idx + 2) % 4]])


def _clothing_rail(b, m, cx, cz, length=4.60, garment="navy"):
    """Chrome retail garment rack loaded with hung workwear/uniforms."""
    b.box((cx, FLOOR_Y + 0.06, cz), (0.52, 0.12, length), m["chrome"], solid=True)
    for oz in (-length / 2.0 + 0.12, length / 2.0 - 0.12):
        b.box((cx, FLOOR_Y + 0.78, cz + oz), (0.06, 1.44, 0.06), m["chrome"])
    b.box((cx, FLOOR_Y + 1.48, cz), (0.06, 0.06, length - 0.16), m["chrome"])
    b.box((cx, FLOOR_Y + 1.04, cz), (0.48, 0.82, length - 0.36), m[garment], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "chrome", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_florist_uniforms")
    b.first = m["brick"]

    # --- 1. Concrete Foundation (-0.45 .. +0.06 m) & Split Tenant Flooring ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((-7.50, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (14.40, 0.028, FRONT_Z - N - 0.40), m["tile_florist"])
    b.box((7.50, FLOOR_Y + 0.014, (N + FRONT_Z) / 2.0), (14.40, 0.028, FRONT_Z - N - 0.40), m["tile_uniform"])

    # --- 2. Outer Masonry Envelope & Recessed Dual Storefront ---
    # South Storefront Wall (z = FRONT_Z) with TWO independent OPEN 1.80 x 2.35 m doors (-7.50 & +7.50)
    s_gaps = [
        (-11.75, 5.10, 0.56, 3.15),
        (-7.50, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
        (-7.50, 1.80, FLOOR_Y + 2.45, 3.15),
        (-3.25, 5.10, 0.56, 3.15),
        (3.25, 5.10, 0.56, 3.15),
        (7.50, 1.80, FLOOR_Y, FLOOR_Y + 2.35),
        (7.50, 1.80, FLOOR_Y + 2.45, 3.15),
        (11.75, 5.10, 0.56, 3.15),
    ]
    b.wall("x", FRONT_Z - T / 2.0, W + T, E - T, CEIL_Y, m["brick"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    # Stone bulkheads under all 4 display windows + crisp display glazing & mullions
    for wx in (-11.75, -3.25, 3.25, 11.75):
        b.box((wx, 0.31, FRONT_Z + 0.01), (5.20, 0.50, 0.06), m["stone"])
        b.box((wx, 1.855, FRONT_Z - T / 2.0), (5.10, 2.59, 0.05), m["glass"])
        b.hit((wx, 1.855, FRONT_Z - T / 2.0), (5.10, 2.59, 0.12))
        for mx in (-1.70, 0.0, 1.70):
            b.box((wx + mx, 1.855, FRONT_Z - 0.03), (0.06, 2.59, 0.08), m["mullion"])
    # Open doors swung inside + transom windows above both entrances
    for dx in (-7.50, 7.50):
        b.box((dx, 2.83, FRONT_Z - T / 2.0), (1.80, 0.64, 0.05), m["glass"])
        b.hit((dx, 2.83, FRONT_Z - T / 2.0), (1.80, 0.64, 0.12))
        for ds in (-1, 1):
            b.box((dx + ds * 0.85, FLOOR_Y + 1.15, FRONT_Z - T - 0.44), (0.06, 2.28, 0.84), m["door"])

    # Front architectural piers at West, Center (tenant divider), and East (flush to S = +11.00)
    for px, pw in ((W + 0.40, 0.80), (0.00, 0.84), (E - 0.40, 0.80)):
        b.box((px, (FLOOR_Y + PARAPET_Y) / 2.0, (FRONT_Z + S) / 2.0), (pw, PARAPET_Y - FLOOR_Y, S - FRONT_Z), m["brick"], solid=True)
        b.box((px, (FLOOR_Y + CEIL_Y) / 2.0, S - 0.02), (pw + 0.04, CEIL_Y - FLOOR_Y, 0.06), m["stone"])

    # West (-15.00) & East (+15.00) Brick Walls (full length N .. FRONT_Z, solid, with high clerestory windows)
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N, FRONT_Z, PARAPET_Y, m["brick"],
               gaps=[(z, 3.00, 2.35, 3.25) for z in (4.00, -2.00)], thick=T, bottom=FLOOR_Y)
        for wz in (4.00, -2.00):
            b.box((xf - sgn * (T / 2.0), 2.80, wz), (0.05, 0.90, 3.00), m["glass"])
            b.hit((xf - sgn * (T / 2.0), 2.80, wz), (0.12, 0.90, 3.00))
            b.box((xf + sgn * 0.02, 2.34, wz), (0.10, 0.08, 3.12), m["stone"])

    # North Rear Alley Wall (-11.00): TWO OPEN 1.40 x 2.20 m rear service doors (-7.50 & +7.50)
    b.wall("x", N + T / 2.0, W + T, E - T, PARAPET_Y, m["brick"],
           gaps=[(-7.50, 1.40, FLOOR_Y, FLOOR_Y + 2.20), (7.50, 1.40, FLOOR_Y, FLOOR_Y + 2.20)],
           thick=T, bottom=FLOOR_Y)
    for rx in (-7.50, 7.50):
        b.box((rx - 0.64, FLOOR_Y + 1.08, N + T + 0.56), (0.06, 2.12, 1.08), m["door"])

    # Internal Party Wall at x = 0.00 separating Florist (West) and Uniform Shop (East)
    b.wall("z", 0.0, N + T, FRONT_Z - T, CEIL_Y, m["plaster"], thick=0.22, bottom=FLOOR_Y)

    # --- 3. Upper Fascia, Flush Canopy Soffit, Twin Blank Sign Panels & Flat Roof ---
    # Front parapet frieze flush to S = +11.00 (covers recessed storefront with a clean 0.65 m soffit)
    b.box((0.0, (CEIL_Y + PARAPET_Y) / 2.0, S - 0.34), (WX - 0.08, PARAPET_Y - CEIL_Y, 0.68), m["brick"], solid=True)
    # Tenant accent stripes (sage West, navy East) + TWIN BLANK `sign_panel` BOARDS!
    b.box((-7.50, CEIL_Y + 0.14, S + 0.02), (14.12, 0.24, 0.08), m["sage"])
    b.box((7.50, CEIL_Y + 0.14, S + 0.02), (14.12, 0.24, 0.08), m["navy"])
    b.box((-7.50, CEIL_Y + 0.74, S + 0.04), (12.80, 0.88, 0.10), m["sign_panel"])
    b.box((7.50, CEIL_Y + 0.74, S + 0.04), (12.80, 0.88, 0.10), m["sign_panel"])
    # Stone parapet coping (4 perimeter strips) & roof deck
    b.box((0.0, CEIL_Y + 0.16, (N + FRONT_Z) / 2.0), (WX - 2 * T, 0.28, FRONT_Z - N - T), m["roof"], solid=True)
    b.box((0.0, PARAPET_Y + 0.07, S - 0.18), (WX + 0.08, 0.14, 0.44), m["stone"])
    b.box((0.0, PARAPET_Y + 0.07, N + 0.16), (WX + 0.08, 0.14, 0.40), m["stone"])
    for xf in (W + 0.16, E - 0.16):
        b.box((xf, PARAPET_Y + 0.07, 0.0), (0.40, 0.14, WZ - 0.76), m["stone"])
    for lx in (-7.50, 7.50):
        b.box((lx, CEIL_Y - 0.03, S - 0.34), (2.40, 0.05, 0.38), m["lamp_warm"])

    # --- 4. West Interior — Florist Shop (x = -14.7 .. -0.1) ---
    # Window-visible flower display benches near front glass (+8.60)
    _flower_stand(b, m, -11.75, 8.55)
    _flower_stand(b, m, -3.25, 8.55)
    # Two mid-floor floral islands leaving wide 3.2+ m aisles straight in from door (-7.50)
    _flower_stand(b, m, -11.20, 3.20)
    _flower_stand(b, m, -3.60, 3.20)
    # Glass-fronted walk-in floral cooler along the West wall (x = -14.15, z = -3.80 .. +1.20)
    b.box((-14.15, FLOOR_Y + 1.25, -1.30), (1.10, 2.50, 5.20), m["cooler"], solid=True)
    b.box((-13.59, FLOOR_Y + 1.32, -1.30), (0.04, 1.85, 4.60), m["glass"])
    for fz in (-2.90, -1.80, -0.70, 0.40):
        b.box((-13.85, FLOOR_Y + 1.05, fz), (0.32, 0.42, 0.64), m["flower_red" if int(fz * 10) % 2 else "flower_gold"])
    # Wooden floral wrapping & checkout counter across rear-East (-4.20, z = -5.60), clear path to rear door (-7.50)!
    b.box((-3.80, FLOOR_Y + 0.48, -5.60), (5.40, 0.96, 0.85), m["wood"], solid=True)
    b.box((-3.80, FLOOR_Y + 0.99, -5.60), (5.52, 0.06, 0.96), m["stone"])

    # --- 5. East Interior — Uniform & Workwear Shop (x = +0.1 .. +14.7) ---
    # Window display racks visible right behind the front glass (+8.70)
    for gx, gmat in ((3.25, "navy"), (11.75, "khaki")):
        b.box((gx, FLOOR_Y + 0.16, 8.85), (3.60, 0.32, 0.90), m["wood"], solid=True)
        for ox, gm in ((-1.05, gmat), (0.0, "white_coat"), (1.05, "navy")):
            b.box((gx + ox, FLOOR_Y + 1.15, 8.85), (0.52, 1.10, 0.34), m[gm])
            b.box((gx + ox, FLOOR_Y + 0.56, 8.85), (0.08, 0.50, 0.08), m["chrome"])
    # 4 long parallel chrome clothing rails leaving a broad 3.40 m central avenue from door (+7.50)
    _clothing_rail(b, m, 3.20, 4.20, 4.60, "navy")
    _clothing_rail(b, m, 11.20, 4.20, 4.60, "khaki")
    _clothing_rail(b, m, 3.20, -1.80, 4.60, "white_coat")
    _clothing_rail(b, m, 11.20, -1.80, 4.60, "navy")
    # 2 open-front fitting booths tucked along East wall (x = +13.90, z = -4.50 & -6.50)
    for bz in (-4.40, -6.40):
        b.box((13.90, FLOOR_Y + 1.15, bz - 0.95), (1.50, 2.30, 0.12), m["plaster"], solid=True)
        b.box((13.90, FLOOR_Y + 1.15, bz + 0.95), (1.50, 2.30, 0.12), m["plaster"], solid=True)
    # Sales & tailoring counter at rear-West (x = +3.60, z = -6.80), clear route to rear door (+7.50)
    b.box((3.60, FLOOR_Y + 0.48, -6.80), (5.00, 0.96, 0.85), m["wood"], solid=True)
    b.box((3.60, FLOOR_Y + 0.99, -6.80), (5.12, 0.06, 0.96), m["stone"])

    # Overhead ceiling light strips in both shops
    for cx in (-7.50, 7.50):
        for lz in (5.00, 0.00, -5.00):
            b.box((cx, CEIL_Y - 0.04, lz), (4.20, 0.06, 0.45), m["lamp_warm"])

    notes = (
        "Midwest kit dual-tenant florist & uniforms retail block (`kit_florist_uniforms`, exact "
        "30.00 x 22.00 m Crossroads main-drag footprint from `tools/plan_oxgate_crossroads.py`; "
        "parapet 5.20 m; no forecourt). Split by a central brick pilaster and solid party wall "
        "into two independent walk-in shops, each with its own blank `sign_panel` (12.80 x 0.88 m), "
        "open 1.80 x 2.35 m front double doors (+Z) under a flush 0.65 m soffit, and open 1.40 x "
        "2.20 m rear service door (-Z). West florist features stepped flower display benches, "
        "glass-front floral cooler and wrapping counter; East uniform shop features window garment "
        "displays, 4 parallel chrome clothing rails with wide clear aisles, 2 fitting booths and "
        "checkout counter. Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_florist_uniforms", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_florist_uniforms", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.5, 0.0)))


if __name__ == "__main__":
    build()
