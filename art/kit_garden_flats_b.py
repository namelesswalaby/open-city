"""Midwest Residential Kit (Section J): Three-Storey Mid-Century Garden Apartments Variant
(`kit_garden_flats_b`, exact 72.00 x 14.00 m footprint, different stair rhythm & balconies!).

Same 72.00 x 14.00 m lot footprint and ground line (`FLOOR_Y = 0.54 m`, 3 x 0.18 m steps) as
`kit_garden_flats`, redesigned so a row of garden apartment blocks never looks stamped from one
mold:
- **Different stair door rhythm**: THREE wide glass-transom walk-up stair entries spaced every
  **24.00 m** (`x = -24.00, 0.00, +24.00` instead of `kit_garden_flats`'s four every 18 m),
  crowned by flat cantilevered concrete mid-century entry canopies and tall vertical stairwell
  ribbon windows rising all three storeys,
- **Projecting Concrete & Steel-Railed Balconies** on the 2nd and 3rd storeys along the front
  (+Z) facade flanking every stair hall (12 balconies total, crisp dark-steel guardrails >= 0.04 m!),
- Warm tan/buff mid-century brick with dark-bronze trim and a clean flat roof with parapet &
  rooftop stair bulkheads (distinct silhouette from `kit_garden_flats`'s red-brick hipped roof!),
- Three walkable straight-through terrazzo ground-floor stair halls (+Z to -Z) with mailboxes,
  apartment doors, and interior stairs. Named roles: `trim`, `door`, `sign_panel`.

Run with:  python3 art/build.py kit_garden_flats_b
Writes mods/base/models/kit_garden_flats_b.glb and art/data/kit_garden_flats_b.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#b5966e",
    "brick_dark": "#8c714f",
    "concrete": "#c7c3b8",
    "concrete_dark": "#969288",
    "trim": "#2e393e",
    "door": "#4a3326",
    "glass": "#243642",
    "roof": "#3d4247",
    "terrazzo": "#dad4c7",
    "plaster": "#ede8dc",
    "oak": "#6e4b2e",
    "brass": "#c8a045",
    "sign_panel": "#f0eadc",
}

WX, WZ = 72.00, 14.00
W, E = -WX / 2.0, WX / 2.0         # -36.00 .. +36.00
BN, BS = -5.60, 5.60               # 11.20 m masonry depth (+ 1.40 m front balconies / stoops -> strictly <= 14.00 m!)
T = 0.34
FLOOR_Y = 0.54                     # 3 x 0.18 m steps matching `kit_garden_flats`
FLOOR_YS = (0.54, 3.54, 6.54, 9.64)
PARA_Y = 10.35
STAIR_XS = (-24.00, 0.00, 24.00)   # 3 entries at 24.00 m rhythm (vs 4 at 18 m in `kit_garden_flats`!)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "brass", "terrazzo") else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_garden_flats_b")
    b.first = m["brick"]

    # --- 1. Concrete Foundation Plinth (-0.45 .. +0.54 m) ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, BS - BN), m["concrete_dark"], solid=True)

    # --- 2. Ground Floor: 3 Walkable Straight-Through Stair Halls (every 24 m!) + 4 Solid Apt Blocks ---
    hall_half = 1.85
    spans = [
        (W, STAIR_XS[0] - hall_half),
        (STAIR_XS[0] + hall_half, STAIR_XS[1] - hall_half),
        (STAIR_XS[1] + hall_half, STAIR_XS[2] - hall_half),
        (STAIR_XS[2] + hall_half, E),
    ]
    for x0, x1 in spans:
        b.box(((x0 + x1) / 2.0, (FLOOR_Y + FLOOR_YS[1]) / 2.0, 0.0), (x1 - x0, FLOOR_YS[1] - FLOOR_Y, BS - BN), m["brick"], solid=True)

    for sx in STAIR_XS:
        b.box((sx, FLOOR_Y + 0.015, 0.0), (hall_half * 2.0, 0.03, BS - BN - 2 * T), m["terrazzo"])
        b.box((sx, FLOOR_YS[1] - 0.14, 0.0), (hall_half * 2.0, 0.28, BS - BN - 2 * T), m["plaster"], solid=True)
        for sgn, zf in ((-1, BN), (1, BS)):
            b.wall("x", zf - sgn * (T / 2.0), sx - hall_half, sx + hall_half, FLOOR_YS[1], m["brick_dark"],
                   gaps=[(sx, 1.40, FLOOR_Y, FLOOR_Y + 2.30)], thick=T, bottom=FLOOR_Y)
            b.box((sx + 0.62, FLOOR_Y + 1.13, zf - sgn * (T + 0.56)), (0.06, 2.24, 1.08), m["door"])
            # 3 walkable concrete steps (0.18 m rise each) with steel handrails on BOTH sides!
            b.box((sx, (FLOOR_Y - 0.45) / 2.0, zf + sgn * 0.28), (2.60, FLOOR_Y + 0.45, 0.56), m["concrete"], solid=True)
            for k in range(3):
                st = FLOOR_Y - k * 0.18
                b.box((sx, st / 2.0, zf + sgn * (0.56 + k * 0.24 + 0.12)), (2.20, st, 0.24), m["concrete"], solid=True)
            for hx in (-1.04, 1.04):
                z_top = zf + sgn * 0.44
                z_bot = zf + sgn * 1.26
                b.beam((sx + hx, FLOOR_Y + 0.92, z_top), (sx + hx, 0.92, z_bot), 0.05, 0.05, m["trim"])
                b.box((sx + hx, FLOOR_Y + 0.46, z_top), (0.05, 0.92, 0.05), m["trim"])
                b.box((sx + hx, 0.46, z_bot), (0.05, 0.92, 0.05), m["trim"])
            # Crisp cantilevered mid-century flat concrete entry canopy + grounded steel support posts!
            b.box((sx, FLOOR_Y + 2.66, zf + sgn * 0.72), (3.40, 0.20, 1.44), m["concrete"], solid=True)
            if sgn == 1:
                b.box((sx, FLOOR_Y + 2.66, zf + 1.46), (1.80, 0.16, 0.04), m["sign_panel"])
                for px in (-1.50, 1.50):
                    b.box((sx + px, (FLOOR_Y + 2.66) / 2.0, zf + 1.28), (0.09, FLOOR_Y + 2.66, 0.09), m["trim"], solid=True)
                    b.box((sx + px, 0.04, zf + 1.28), (0.18, 0.08, 0.18), m["concrete"])
        # Interior hall apartment doors, brass mailbox bank & flight hint
        for sgn_x in (-1, 1):
            b.box((sx + sgn_x * (hall_half - 0.05), FLOOR_Y + 1.08, 1.60), (0.08, 2.16, 0.96), m["door"])
        b.box((sx - hall_half + 0.10, FLOOR_Y + 1.35, 3.40), (0.14, 0.72, 1.15), m["brass"])
        for k in range(8):
            b.box((sx + 1.05, FLOOR_Y + (k + 1) * 0.20, -1.00 - k * 0.26), (1.10, 0.18, 0.26), m["oak"], solid=True)

    # --- 3. Floors 2 & 3 Tan-Brick Upper Mass + Flat Roof with Parapet & 3 Stair Bulkheads! ---
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[3]) / 2.0, 0.0), (WX, FLOOR_YS[3] - FLOOR_YS[1], BS - BN), m["brick"], solid=True)
    b.box((0.0, FLOOR_YS[3] + 0.16, 0.0), (WX - 0.6, 0.32, BS - BN - 0.6), m["roof"], solid=True)
    # Continuous concrete coping & brick roof parapet (y = 9.64..10.35 m)
    for sz in (BN + 0.22, BS - 0.22):
        b.box((0.0, 9.95, sz), (WX, 0.68, 0.44), m["brick_dark"])
        b.box((0.0, 10.34, sz), (WX + 0.16, 0.12, 0.54), m["concrete"])
    for sx in (W + 0.22, E - 0.22):
        b.box((sx, 9.95, 0.0), (0.44, 0.68, BS - BN), m["brick_dark"])
        b.box((sx, 10.34, 0.0), (0.54, 0.12, BS - BN + 0.16), m["concrete"])
    # 3 rooftop stair bulkheads rising over the 3 stair cores (reads totally distinct from hipped roof at 105 m!)
    for sx in STAIR_XS:
        b.box((sx, FLOOR_YS[3] + 1.15, -1.60), (4.20, 2.00, 4.40), m["brick_dark"], solid=True)
        b.box((sx, FLOOR_YS[3] + 2.22, -1.60), (4.45, 0.16, 4.65), m["concrete"])

    # --- 4. Mid-Century Horizontal Ribbon Windows, Tall Stairwell Glass & 12 Projecting Balconies! ---
    # Per 24 m unit centered on sx: balcony bays at sx ± 6.2 m (width 4.0 m), outer apt window at sx ± 11.2 (for middle)
    balc_xs = (-30.2, -17.8, -6.2, 6.2, 17.8, 30.2)
    for fi in range(3):
        wy0 = FLOOR_YS[fi] + 0.85
        wy1 = FLOOR_YS[fi] + 2.30
        yc, h = (wy0 + wy1) / 2.0, wy1 - wy0
        for bx in balc_xs:
            if fi == 0:
                # Ground-floor (+Z) wide horizontal mid-century picture window (0.85 m sill)
                b.box((bx, yc, BS + 0.04), (3.50, h, 0.08), m["glass"])
                b.box((bx, wy0 - 0.07, BS + 0.08), (3.70, 0.14, 0.18), m["concrete"])
                b.box((bx, yc, BS + 0.07), (0.08, h, 0.05), m["trim"])
            else:
                # 2F & 3F (+Z) full-height glazed sliding balcony door right down to balcony floor (y = FLOOR_YS[fi]..+2.30)!
                dy0, dy1 = FLOOR_YS[fi] + 0.02, FLOOR_YS[fi] + 2.30
                dyc, dh = (dy0 + dy1) / 2.0, dy1 - dy0
                b.box((bx, dyc, BS + 0.04), (3.50, dh, 0.08), m["glass"])
                b.box((bx, dy1 + 0.05, BS + 0.07), (3.66, 0.10, 0.10), m["trim"])
                b.box((bx, dy0 + 0.03, BS + 0.07), (3.66, 0.06, 0.10), m["trim"])
                for mx in (-1.75, 0.0, 1.75):
                    b.box((bx + mx, dyc, BS + 0.07), (0.09, dh, 0.08), m["trim"])
                b.box((bx + 0.18, dy0 + 1.05, BS + 0.11), (0.05, 0.36, 0.06), m["door"])
            # Rear (-Z) matching wide horizontal apartment window
            b.box((bx, yc, BN - 0.04), (3.20, h, 0.08), m["glass"])
            b.box((bx, wy0 - 0.07, BN - 0.08), (3.40, 0.14, 0.18), m["concrete"])
        # Continuous vertical dark-glass stairwell ribbon rising above all 3 stair entries (2F & 3F)
        if fi > 0:
            for sx in STAIR_XS:
                b.box((sx, FLOOR_YS[fi] + 1.45, BS + 0.05), (1.60, 2.45, 0.08), m["glass"])
                b.box((sx, FLOOR_YS[fi] + 1.45, BN - 0.05), (1.60, 2.45, 0.08), m["glass"])
                for mx in (-0.82, 0.82):
                    b.box((sx + mx, FLOOR_YS[fi] + 1.45, BS + 0.07), (0.09, 2.50, 0.08), m["trim"])
        # End-wall apartment windows (-36 & +36)
        for sgn, xf in ((-1, W), (1, E)):
            for uz in (-2.80, 2.80):
                b.box((xf + sgn * 0.04, yc, uz), (0.08, h, 2.20), m["glass"])
                b.box((xf + sgn * 0.08, wy0 - 0.07, uz), (0.16, 0.14, 2.40), m["concrete"])

    # 12 Projecting Concrete & Dark-Steel Railed Balconies on 2F & 3F (+Z, z = +5.60..+6.95 -> strictly inside 14.0 m!)
    for fi in (1, 2):
        by = FLOOR_YS[fi]
        for bx in balc_xs:
            # Cantilevered concrete balcony slab (4.20 m wide x 1.35 m deep)
            b.box((bx, by - 0.09, BS + 0.68), (4.20, 0.18, 1.36), m["concrete"], solid=True)
            # Dark steel balcony railing (top rail, mid rail, corner & middle balusters >= 0.05 m!)
            b.box((bx, by + 1.02, BS + 1.30), (4.20, 0.06, 0.06), m["trim"])
            b.box((bx, by + 0.54, BS + 1.30), (4.20, 0.05, 0.05), m["trim"])
            for sgn in (-1, 1):
                b.box((bx + sgn * 2.06, by + 1.02, BS + 0.66), (0.06, 0.06, 1.32), m["trim"])
                b.box((bx + sgn * 2.06, by + 0.54, BS + 0.66), (0.05, 0.05, 1.32), m["trim"])
            for rx in (-2.06, -1.03, 0.0, 1.03, 2.06):
                b.box((bx + rx, by + 0.52, BS + 1.30), (0.05, 1.04, 0.05), m["trim"])

    notes = (
        "Midwest Residential Kit (Section J): Mid-Century Garden Flats Variant (`kit_garden_flats_b`, "
        "exact 72.00 x 14.00 m matching `kit_garden_flats`, +Z front, parapet 10.35 m). Distinct tan-"
        "brick flat-roof design with THREE walkable straight-through stair halls at a 24.0 m rhythm "
        "(x = -24, 0, +24 m), cantilevered concrete canopies, 3 rooftop stair bulkheads, 12 projecting "
        "concrete & dark-steel balconies on 2F/3F, and named roles `trim`, `door`, `sign_panel`. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_garden_flats_b", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_garden_flats_b", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 5.2, 0.0)))


if __name__ == "__main__":
    build()
