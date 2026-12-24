"""Walaby's Road Stop Flagship Store (Exit 204) — Redesigned 2.0 Architecture & 3D Signage.

Design sheet: staging/gemini/design_walabys_overhaul.md
Target footprint: 96.0 m wide (X: -48..+48) x 76.0 m deep (Z: -38..+38), floor-centred at Y = 0.
Local game axes (via art/lib/oc_game.py): +X east, +Y up, +Z front.
On site, rotated 180 deg around +Y so local +Z front faces site north (-Z) toward the unified
`walabys_forecourt` canopy.

Upgrades over 1.0 (art/ART_DIRECTION.md):
  * Highway silhouette (400 m): soaring 17.6 m limestone-and-amber-glass Highway Cupola &
    Beacon Tower (smooth tapered slate pyramid + brass lantern), 72 m clerestory gable spine
    with gold ridge cap, and twin heavy-timber & limestone Entrance/Exit gable porticoes.
  * Forecourt elevation (40 m): rough-cut limestone wainscot, full-width covered veranda with
    striped maroon-and-gold awnings, deeply recessed mullioned storefront glazing, and grand
    central parapet marquee carrying crisp, zero-overlap 3D geometric `WALABY'S` lettering
    (plus `EXIT 204`, `ENTRANCE`, `EXIT`, `COFFEE`, `KANGAROO TACOS`).
  * Up-close craft & full walkable interior (all 7 doorways, 10 markers, and 4 east booths
    preserved at exact coordinates for `walabys_booths.gd` — replaces `Store/Name` Label3D
    and `Store/Fittings` `walabys_detail.glb` cleanly with zero overlap).

Run with:  python3 art/build.py walabys_store
Writes mods/base/models/walabys_store.glb, art/data/walabys_store_{front,back}.png & .json.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
import oc_game as og
import strokes

COLOURS = {
    "maroon": "#5c161e",
    "maroon_dark": "#400e14",
    "chilli": "#b83a24",
    "gold": "#e5a428",
    "cream": "#f2eadc",
    "stucco": "#d8cab2",
    "limestone": "#bfb49f",
    "limestone_dark": "#978d7b",
    "charcoal": "#2c2a2e",
    "steel": "#656e78",
    "concrete": "#9a9892",
    "floor_tile": "#cfc7b8",
    "dock_floor": "#8d8b86",
    "glass": "#4b6f84",
    "glass_amber": "#e2c98d",
    "oak": "#9b6b40",
    "timber": "#5d3f28",
    "stainless": "#b6bec4",
    "terracotta": "#b64b2e",
    "roof_slate": "#41464e",
    "lamp": "#fff3d0",
    "blue": "#2b6578",
    "sage": "#567560",
    "hazard": "#d99b24",
}


def _sign(b, mat, text, centre, right, width, height, depth=0.05, caps=True):
    """Crisp 3D geometric stroke lettering using art/lib/strokes.py (zero overlap)."""
    unit = strokes.fit(text, width, height / 6.0)
    stroke = max(depth, unit * 0.86)
    if caps:
        strokes.paint(b, mat, text, centre, right, unit, stroke)
        return
    # Lean beam-only strokes for interior signs (cuts 2/3 of stroke tris, still solid 3D)
    w = strokes.wide(text, unit)
    u0 = 0.0
    for ch in text.upper():
        for x1, y1, x2, y2 in strokes.GLYPHS.get(ch, []):
            p1 = (centre[0] + right[0] * ((u0 + x1) * unit - w / 2), centre[1] + (y1 - 3) * unit, centre[2] + right[1] * ((u0 + x1) * unit - w / 2))
            p2 = (centre[0] + right[0] * ((u0 + x2) * unit - w / 2), centre[1] + (y2 - 3) * unit, centre[2] + right[1] * ((u0 + x2) * unit - w / 2))
            if x1 == x2 and abs(right[0]) > 0.5:
                b.beam(p1, p2, stroke, 0.035, mat)
            else:
                b.beam(p1, p2, 0.035, stroke, mat)
        u0 += 4 + strokes.GAP


def _storefront_glazing(b, axis, fixed, center, y0, y1, width, m, mullions=5):
    """Recessed storefront glass with dark aluminum mullions, limestone sill & maroon header."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    if axis == "x":
        b.box((center, ym, fixed), (width, yh, 0.08), m["glass"], solid=True)
        b.box((center, y0 - 0.04, fixed + 0.06), (width + 0.36, 0.16, 0.42), m["limestone"])
        b.box((center, y1 + 0.06, fixed + 0.06), (width + 0.36, 0.20, 0.42), m["maroon"])
        for i in range(mullions + 1):
            mx = center - width / 2.0 + width * i / mullions
            b.box((mx, ym, fixed + 0.08), (0.10, yh, 0.16), m["charcoal"])
        b.box((center, y0 + yh * 0.72, fixed + 0.08), (width, 0.08, 0.14), m["charcoal"])
    else:
        b.box((fixed, ym, center), (0.08, yh, width), m["glass"], solid=True)
        b.box((fixed + 0.06, y0 - 0.04, center), (0.42, 0.16, width + 0.36), m["limestone"])
        b.box((fixed + 0.06, y1 + 0.06, center), (0.42, 0.20, width + 0.36), m["maroon"])
        for i in range(mullions + 1):
            mz = center - width / 2.0 + width * i / mullions
            b.box((fixed + 0.08, ym, mz), (0.16, yh, 0.10), m["charcoal"])
        b.box((fixed + 0.08, y0 + yh * 0.72, center), (0.14, 0.08, width), m["charcoal"])


def build():
    oc.reset()
    shiny = ("glass", "glass_amber", "stainless", "gold", "lamp")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.78) for k, v in COLOURS.items()}
    # Gentle sunlit & night-beacon emission on lamps, cupola amber glass, and marquee gold
    for role, col, strength in (
        ("lamp", (1.00, 0.92, 0.72, 1.0), 1.60),
        ("glass_amber", (0.98, 0.85, 0.52, 1.0), 0.75),
        ("gold", (0.96, 0.72, 0.20, 1.0), 0.28),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = og.Build("walabys_store")
    b.first = m["stucco"]

    # ---- Layout Constants (exact 96 x 76 m envelope; all doorways & markers preserved!) ----
    HW = 48.0       # X: -48..+48
    FZ = 36.0       # front wall; porticoes & veranda extend to +38.2
    RZ = -36.0      # rear wall; rear dock canopy extends to -38.0
    H_WALL = 7.40
    WT = 0.42
    IT = 0.26
    FLOOR_Y = 0.04

    # ---- 1. Flush Floor Slabs, Front Veranda & Rear Dock Apron ----
    b.box((0.0, 0.02, 0.0), (96.0, 0.04, 72.0), m["floor_tile"], solid=True)
    b.box((0.0, 0.02, 37.20), (96.4, 0.04, 2.40), m["concrete"], solid=True)
    b.box((0.0, 0.02, -37.10), (96.4, 0.04, 2.20), m["dock_floor"], solid=True)
    # Recessed tile floor runner bands guiding from Entrance (-18) & Exit (+18) into concourse
    for rx in (-18.0, 18.0):
        b.box((rx, 0.042, 29.0), (4.60, 0.036, 13.6), m["maroon"])
        for side in (-2.15, 2.15):
            b.box((rx + side, 0.045, 29.0), (0.14, 0.036, 13.6), m["gold"])

    # ---- 2. Exterior Walls with Limestone Wainscot & Generous Door/Window Openings ----
    # Front wall (Z = +36.0): Entrance at X=-18 (5.6x3.4), Exit at X=+18 (5.6x3.4), glazing
    front_gaps = [
        (-36.0, 12.0, 1.15, 4.40),   # west coffee/storefront glazing
        (-18.0,  5.6, 0.00, 3.40),   # ENTRANCE door opening (5.6 x 3.4 m clear)
        (  0.0, 16.0, 1.15, 4.40),   # central display glazing
        ( 18.0,  5.6, 0.00, 3.40),   # EXIT door opening (5.6 x 3.4 m clear)
        ( 36.0, 12.0, 1.15, 4.40),   # east dining/kangaroo-taco glazing
    ]
    b.wall("x", FZ, -HW, HW, H_WALL, m["stucco"], gaps=front_gaps, thick=WT, solid=True)
    # Limestone lower wainscot proud on front wall (breaks cleanly around both 5.6 m doors)
    for x0, x1 in ((-48.0, -20.85), (-15.15, 15.15), (20.85, 48.0)):
        xm = 0.5 * (x0 + x1)
        b.box((xm, 0.58, FZ + 0.14), (x1 - x0, 1.16, 0.24), m["limestone"])
        b.box((xm, 1.20, FZ + 0.18), (x1 - x0 + 0.08, 0.10, 0.28), m["limestone_dark"])
    # Storefront glazing with mullions & frames
    _storefront_glazing(b, "x", FZ, -36.0, 1.15, 4.40, 12.0, m, mullions=5)
    _storefront_glazing(b, "x", FZ,   0.0, 1.15, 4.40, 16.0, m, mullions=6)
    _storefront_glazing(b, "x", FZ,  36.0, 1.15, 4.40, 12.0, m, mullions=5)
    # Dark-framed automatic-door portals & warm entry headers on Entrance (-18) & Exit (+18)
    for px in (-18.0, 18.0):
        for s in (-1.0, 1.0):
            b.box((px + s * 2.92, 1.72, FZ + 0.10), (0.24, 3.44, 0.48), m["charcoal"])
            b.box((px + s * 2.94, 1.65, FZ + 0.36), (0.10, 0.80, 0.06), m["gold"])
        b.box((px, 3.52, FZ + 0.10), (6.16, 0.24, 0.50), m["charcoal"])
        b.box((px, 3.44, FZ + 0.36), (5.60, 0.07, 0.06), m["lamp"])

    # Rear wall (Z = -36.0): Two wide loading dock bays at X=+16 and X=+32 (4.4 x 4.2 m clear)
    rear_gaps = [
        (16.0, 4.4, 0.0, 4.2),
        (32.0, 4.4, 0.0, 4.2),
    ]
    b.wall("x", RZ, -HW, HW, H_WALL, m["stucco"], gaps=rear_gaps, thick=WT, solid=True)
    # Rear limestone plinth (breaks cleanly at the two dock doors)
    for x0, x1 in ((-48.0, 13.75), (18.25, 29.75), (34.25, 48.0)):
        b.box((0.5 * (x0 + x1), 0.58, RZ - 0.14), (x1 - x0, 1.16, 0.24), m["limestone"])
    # Framed steel roll-up headers over both rear dock bays
    for dx in (16.0, 32.0):
        b.box((dx, 4.35, RZ - 0.12), (4.80, 0.30, 0.44), m["steel"])

    # West wall (X = -48.0): High clerestory windows along retail zone + limestone wainscot
    west_gaps = [(12.0, 14.0, 3.8, 5.8), (-4.0, 10.0, 3.8, 5.8)]
    b.wall("z", -HW, RZ, FZ, H_WALL, m["stucco"], gaps=west_gaps, thick=WT, solid=True)
    b.box((-HW - 0.14, 0.58, 0.0), (0.24, 1.16, 72.2), m["limestone"])
    b.box((-HW - 0.18, 1.20, 0.0), (0.28, 0.10, 72.3), m["limestone_dark"])
    for wz, ww in ((12.0, 14.0), (-4.0, 10.0)):
        _storefront_glazing(b, "z", -HW, wz, 3.8, 5.8, ww, m, mullions=4)

    # East wall (X = +48.0): Dining windows + rear staff service door (Z = -26.0, 2.4 x 2.8 m)
    east_gaps = [
        ( 12.0, 14.0, 1.15, 4.40),
        ( -2.0, 10.0, 1.15, 4.40),
        (-26.0,  2.4, 0.00, 2.80),
    ]
    b.wall("z", HW, RZ, FZ, H_WALL, m["stucco"], gaps=east_gaps, thick=WT, solid=True)
    for z0, z1 in ((-36.0, -27.25), (-24.75, 36.0)):
        b.box((HW + 0.14, 0.58, 0.5 * (z0 + z1)), (0.24, 1.16, z1 - z0), m["limestone"])
        b.box((HW + 0.18, 1.20, 0.5 * (z0 + z1)), (0.28, 0.10, z1 - z0), m["limestone_dark"])
    _storefront_glazing(b, "z", HW,  12.0, 1.15, 4.40, 14.0, m, mullions=5)
    _storefront_glazing(b, "z", HW,  -2.0, 1.15, 4.40, 10.0, m, mullions=4)
    # East staff service door frame & rain hood
    b.box((HW + 0.10, 2.92, -26.0), (0.76, 0.16, 2.80), m["maroon"])

    # Corner dressed-limestone pilasters & perimeter maroon/gold/cream parapet cornice
    for cx in (-HW, HW):
        for cz in (RZ, FZ):
            b.box((cx, 3.70, cz), (0.90, H_WALL, 0.90), m["limestone"])
    for sz in (-1.0, 1.0):
        b.box((0.0, 7.70, sz * (FZ + 0.08)), (96.6, 1.32, 0.30), m["maroon"], solid=True)
        b.box((0.0, 7.36, sz * (FZ + 0.25)), (96.7, 0.24, 0.06), m["gold"])
        b.box((0.0, 8.34, sz * (FZ + 0.26)), (96.8, 0.18, 0.10), m["cream"])
    for sx in (-1.0, 1.0):
        b.box((sx * (HW + 0.08), 7.70, 0.0), (0.30, 1.32, 72.6), m["maroon"], solid=True)
        b.box((sx * (HW + 0.25), 7.36, 0.0), (0.06, 0.24, 72.7), m["gold"])
        b.box((sx * (HW + 0.26), 8.34, 0.0), (0.10, 0.18, 72.8), m["cream"])

    # ---- 3. Full-Width Front Veranda, Striped Awnings & Twin Heavy-Timber Gable Porticoes ----
    # Flanking striped maroon-and-gold storefront awnings + `COFFEE` / `KANGAROO TACOS` fascia bands
    for side, label in ((-1.0, "COFFEE"), (1.0, "KANGAROO TACOS")):
        wx = side * 36.0
        # Fascia signboard above storefront window (y = 5.30, z = +36.26)
        b.box((wx, 5.30, FZ + 0.22), (14.4, 0.96, 0.18), m["maroon"])
        b.box((wx, 4.86, FZ + 0.32), (14.5, 0.10, 0.05), m["gold"])
        b.box((wx, 5.74, FZ + 0.32), (14.5, 0.10, 0.05), m["gold"])
        _sign(b, m["lamp"], label, (wx, 5.30, FZ + 0.38), (1.0, 0.0), 12.2, 0.56)
        # Sloped striped awning over the 12 m window bay (7 alternating maroon/gold panels)
        for j in range(7):
            ax = wx + (j - 3) * 1.92
            amat = m["gold"] if j % 2 else m["maroon"]
            b.beam((ax, 4.62, FZ + 0.15), (ax, 4.18, FZ + 1.65), 1.90, 0.10, amat)
            b.box((ax, 4.02, FZ + 1.66), (1.90, 0.26, 0.08), m["cream"] if j % 2 else m["maroon"])
        # Continuous timber veranda beam & limestone-base posts directly supporting the awning corners
        b.box((wx, 4.00, FZ + 1.56), (13.4, 0.18, 0.24), m["timber"])
        for col_x in (side * 42.2, side * 29.8):
            b.box((col_x, 0.56, FZ + 1.56), (0.60, 1.12, 0.60), m["limestone"], solid=True)
            b.box((col_x, 2.52, FZ + 1.56), (0.34, 2.80, 0.34), m["timber"], solid=True)
            b.box((col_x, 3.88, FZ + 1.56), (0.44, 0.12, 0.44), m["gold"])

    # Twin Soaring Heavy-Timber & Limestone Gable Porticoes at Entrance (-18) & Exit (+18)
    for px, label in ((-18.0, "ENTRANCE"), (18.0, "EXIT")):
        # Thick porch canopy deck & gold/cream fascia (Z = +35.8..+38.3)
        b.box((px, 5.35, 37.05), (13.6, 0.96, 2.50), m["maroon"], solid=True)
        b.box((px, 5.02, 38.32), (13.7, 0.22, 0.07), m["gold"])
        b.box((px, 5.78, 38.32), (13.7, 0.14, 0.08), m["cream"])
        # Gable pediment rising proudly to Y = 10.6 m (flush at Z = +38.3 so lettering sits proud!)
        b.gable((px, 5.83, 36.65), (13.6, 3.30), 4.75, m["roof_slate"], ridge="z", ends=m["maroon"], solid=True)
        # Cream gable bargeboards & gold ridge cap
        b.box((px, 10.64, 36.65), (0.34, 0.18, 3.50), m["gold"])
        b.beam((px - 6.80, 5.80, 38.34), (px, 10.58, 38.34), 0.16, 0.24, m["cream"])
        b.beam((px + 6.80, 5.80, 38.34), (px, 10.58, 38.34), 0.16, 0.24, m["cream"])
        # Exposed heavy-timber king-post truss accent on pediment face
        b.box((px, 8.20, 38.34), (0.22, 2.40, 0.10), m["timber"])
        b.beam((px - 3.6, 7.60, 38.34), (px, 9.40, 38.34), 0.14, 0.18, m["gold"])
        b.beam((px + 3.6, 7.60, 38.34), (px, 9.40, 38.34), 0.14, 0.18, m["gold"])
        # Crisp 3D geometric `ENTRANCE` / `EXIT` lettering centered cleanly in pediment base
        _sign(b, m["lamp"], label, (px, 6.65, 38.42), (1.0, 0.0), 6.8, 0.84)
        # Pair of stout limestone-base timber portico piers framing the 5.6 m clear doorway
        for cx in (-5.65, 5.65):
            b.box((px + cx, 0.65, 37.75), (0.96, 1.30, 0.96), m["limestone"], solid=True)
            b.box((px + cx, 1.34, 37.75), (1.06, 0.12, 1.06), m["limestone_dark"])
            b.box((px + cx, 3.15, 37.75), (0.64, 3.54, 0.64), m["maroon"], solid=True)
            b.box((px + cx, 2.80, 38.10), (0.16, 2.60, 0.08), m["lamp"])  # vertical pier sconce
        # Protective yellow safety bollards flanking the 5.6 m clear opening (at ±3.45 m)
        for bx in (-3.45, 3.45):
            b.box((px + bx, 0.50, 38.05), (0.16, 1.00, 0.16), m["hazard"], solid=True)
        # Under-canopy warm ceiling lamp strip
        b.box((px, 4.84, 37.10), (7.6, 0.08, 0.95), m["lamp"])

    # ---- 4. GRAND CENTRAL FRONT MARQUEE PARAPET & ZERO-OVERLAP 3D `WALABY'S` LETTERING ----
    # Raised architectural maroon parapet spanning X: -11.8..+11.8, Y: 7.4..10.4, Z: +36.25
    b.box((0.0, 8.90, FZ + 0.20), (23.6, 3.00, 0.56), m["maroon"], solid=True)
    b.box((0.0, 10.48, FZ + 0.24), (24.4, 0.24, 0.80), m["limestone"])
    b.box((0.0, 10.68, FZ + 0.24), (16.0, 0.18, 0.66), m["gold"])
    # Framing gold double border & flanking diagonal speed chevrons (clear of `WALABY'S`!)
    b.box((0.0, 7.62, FZ + 0.50), (23.0, 0.14, 0.06), m["gold"])
    b.box((0.0, 10.14, FZ + 0.50), (23.0, 0.14, 0.06), m["gold"])
    for sx in (-1.0, 1.0):
        for k, cmat in enumerate((m["chilli"], m["gold"], m["cream"])):
            x0 = sx * (8.95 + k * 0.82)
            x1 = sx * (9.65 + k * 0.82)
            b.beam((x0, 7.92, FZ + 0.54), (x1, 9.86, FZ + 0.54), 0.10, 0.36, cmat)
    # GIANT CRISP 3D GEOMETRIC `WALABY'S` LETTERING (16.8 x 1.85 m, ZERO OVERLAP!)
    _sign(b, m["lamp"], "WALABY'S", (0.0, 8.90, FZ + 0.62), (1.0, 0.0), 16.4, 1.80, depth=0.08)

    # ---- 5. HIGHWAY SILHOUETTE: MAIN ROOF, 72 m CLERESTORY SPINE & 17.6 m HIGHWAY CUPOLA ----
    # Main flat roof deck (Y = 7.4..7.8)
    b.box((0.0, 7.60, 0.0), (96.0, 0.40, 72.0), m["roof_slate"], solid=True)
    # Raised 72 m central clerestory gable hall (X: -36..+36, Z: -14..+14, Y: 7.8..11.2, ridge 14.2)
    b.box((0.0, 9.50, 0.0), (72.0, 3.40, 28.0), m["maroon"], solid=True)
    for sz in (-1.0, 1.0):
        b.box((0.0, 9.45, sz * 14.08), (66.0, 1.50, 0.09), m["glass_amber"])
        b.box((0.0, 10.82, sz * 14.10), (72.3, 0.28, 0.10), m["gold"])
        for mx in range(-30, 31, 6):
            b.box((float(mx), 9.45, sz * 14.12), (0.14, 1.54, 0.12), m["charcoal"])
    b.gable((0.0, 11.20, 0.0), (72.6, 28.8), 3.00, m["roof_slate"], ridge="x", ends=m["maroon"], solid=True)
    b.box((0.0, 14.25, 0.0), (72.8, 0.24, 0.56), m["gold"], solid=True)

    # Soaring Highway Cupola & Beacon Lantern Tower (X: -7.5..+7.5, Z: +16.5..+31.5, Y: 7.8..17.8 m!)
    TCZ = 24.0
    b.box((0.0, 10.35, TCZ), (15.0, 5.10, 15.0), m["maroon"], solid=True)
    # Four corner dressed-limestone piers framing glowing warm-amber clerestory windows on all 4 sides
    for sx in (-7.25, 7.25):
        for sz in (-7.25, 7.25):
            b.box((sx, 10.45, TCZ + sz), (1.30, 5.30, 1.30), m["limestone"])
    for sx in (-1.0, 1.0):
        b.box((sx * 7.56, 10.40, TCZ), (0.10, 2.50, 9.20), m["gold"])
        b.box((sx * 7.62, 10.40, TCZ), (0.08, 2.00, 8.40), m["glass_amber"])
    for sz in (-1.0, 1.0):
        b.box((0.0, 10.40, TCZ + sz * 7.56), (9.20, 2.50, 0.10), m["gold"])
        b.box((0.0, 10.40, TCZ + sz * 7.62), (8.40, 2.00, 0.08), m["glass_amber"])
    # Cream limestone frieze band around cupola top + crisp `EXIT 204` on front face (well above `WALABY'S`!)
    b.box((0.0, 12.60, TCZ), (15.8, 1.05, 15.8), m["cream"])
    b.box((0.0, 13.18, TCZ), (16.4, 0.24, 16.4), m["limestone"])
    _sign(b, m["maroon"], "EXIT 204", (0.0, 12.60, TCZ + 7.98), (1.0, 0.0), 7.4, 0.78, depth=0.06)
    # Smooth tapered 4-sided dark-slate pyramidal roof (`prism`!) crowned by glowing brass beacon lantern
    b.seen.prism((0.0, -TCZ, 13.30, 16.2, 16.2), (0.0, -TCZ, 16.30, 3.80, 3.80), m["roof_slate"])
    b.solid.prism((0.0, -TCZ, 13.30, 16.2, 16.2), (0.0, -TCZ, 16.30, 3.80, 3.80), b.first)
    b.box((0.0, 16.95, TCZ), (3.20, 1.25, 3.20), m["lamp"], solid=True)
    for sx in (-1.52, 1.52):
        for sz in (-1.52, 1.52):
            b.box((sx, 16.95, TCZ + sz), (0.26, 1.32, 0.26), m["gold"])
    b.seen.prism((0.0, -TCZ, 17.58, 3.70, 3.70), (0.0, -TCZ, 18.45, 0.30, 0.30), m["gold"])

    # Rear loading dock canopy (X: +8..+40, Z: -38.2..-36.0, Y = 4.95) + rubber dock bumpers
    b.box((24.0, 4.95, -37.10), (32.4, 0.48, 2.20), m["steel"], solid=True)
    b.box((24.0, 4.95, -38.22), (32.5, 0.48, 0.08), m["maroon"])
    b.box((24.0, 4.78, -38.27), (32.5, 0.12, 0.05), m["gold"])
    for bx in (13.5, 18.5, 29.5, 34.5):
        b.box((bx, 0.65, -36.32), (0.36, 1.10, 0.26), m["charcoal"], solid=True)
    # Rear rooftop HVAC mechanical screens
    for hx in (-30.0, 30.0):
        b.box((hx, 8.85, -24.0), (14.0, 2.10, 9.0), m["steel"], solid=True)
        b.box((hx, 9.94, -24.0), (14.2, 0.14, 9.2), m["limestone"], solid=True)

    # ---- 6. Exterior Front Veranda Lived-in Travel-Center Props (+Z, clear of ±18 doors) ----
    # Four bagged-ice merchandiser chests tucked cleanly outside the veranda awning posts
    for ix in (-45.0, -26.8, 26.8, 45.0):
        b.box((ix, 0.92, 36.78), (2.20, 1.76, 0.92), m["cream"], solid=True)
        b.box((ix, 1.62, 37.25), (2.22, 0.34, 0.06), m["maroon"])
        b.box((ix, 1.46, 37.26), (2.22, 0.08, 0.05), m["gold"])
    # Two grounded timber picnic tables flanking the central display window
    for tx in (-5.6, 5.6):
        b.box((tx, 0.76, 37.25), (2.10, 0.08, 0.86), m["oak"], solid=True)
        for sz in (-0.64, 0.64):
            b.box((tx, 0.45, 37.25 + sz), (2.10, 0.07, 0.32), m["oak"], solid=True)
        for lx in (-0.82, 0.82):
            b.box((tx + lx, 0.38, 37.25), (0.09, 0.74, 1.42), m["charcoal"])
    # Four maroon-and-steel trash bins beside portico outer piers
    for bx in (-24.6, -11.4, 11.4, 24.6):
        b.box((bx, 0.52, 37.45), (0.58, 1.00, 0.58), m["maroon"], solid=True)
        b.box((bx, 1.05, 37.45), (0.64, 0.08, 0.64), m["charcoal"])

    # ---- 7. Interior Partitions (Restroom Wing & Separate Rear Loading / Back-of-House) ----
    b.wall("x", -14.0, -HW + 0.2, HW - 0.2, H_WALL, m["cream"], gaps=[
        (-32.0, 4.4, 0.0, 3.2),
        (  4.0, 3.2, 0.0, 3.2),
    ], thick=IT, solid=True)
    b.wall("z", -20.0, RZ + 0.2, -14.0, H_WALL, m["cream"], gaps=[], thick=IT, solid=True)
    # Restroom Wing interior (X: -48..-20, Z: -36..-14)
    b.wall("x", -20.0, -47.8, -20.0, 4.2, m["cream"], gaps=[
        (-40.0, 2.6, 0.0, 2.8),
        (-28.0, 2.6, 0.0, 2.8),
    ], thick=IT, solid=True)
    b.wall("z", -34.0, -35.8, -20.0, 4.2, m["cream"], gaps=[], thick=IT, solid=True)
    # Twin 8.0 m spotless stainless washbasin counters & mirrors
    for rx in (-41.0, -27.0):
        b.box((rx, 0.45, -34.8), (8.0, 0.90, 0.80), m["stainless"], solid=True)
        b.box((rx, 1.55, -35.45), (7.6, 1.00, 0.06), m["glass"])
    # Restroom header fascia with crisp 3D `RESTROOMS` lettering
    b.box((-32.0, 3.70, -13.78), (6.6, 0.68, 0.16), m["maroon"])
    b.box((-32.0, 3.38, -13.70), (6.6, 0.10, 0.05), m["gold"])
    _sign(b, m["lamp"], "RESTROOMS", (-32.0, 3.72, -13.64), (1.0, 0.0), 5.6, 0.34, caps=False)

    # ---- 8. Walkable Concourse Fixtures (all aisles >= 3.0 m, replaces walabys_detail.glb!) ----
    # Exposed steel concourse roof trusses & glowing ceiling light bays
    for tz in (-6.0, 8.0, 22.0):
        b.box((0.0, 7.12, tz), (94.0, 0.36, 0.28), m["steel"])
    for lx in (-30.0, -3.0, 24.0):
        for lz in (24.0, 4.0):
            b.box((lx, 7.26, lz), (8.0, 0.10, 0.80), m["lamp"])

    # 8a. Six Checkout Till Lanes (Z = +25.0, X = -8, -4, 0, +4, +8, +12 -> 2.8 m clear lanes)
    for i, tx in enumerate((-8.0, -4.0, 0.0, 4.0, 8.0, 12.0)):
        b.box((tx, 0.48, 25.0), (1.10, 0.96, 3.20), m["maroon"], solid=True)
        b.box((tx, 0.98, 25.0), (1.16, 0.06, 3.26), m["oak"])
        b.box((tx, 1.04, 25.35), (0.68, 0.04, 0.96), m["charcoal"])     # conveyor belt
        b.box((tx, 1.24, 24.45), (0.42, 0.36, 0.28), m["charcoal"])     # POS terminal
        b.box((tx, 1.24, 24.60), (0.32, 0.22, 0.05), m["blue"])         # POS screen
        b.box((tx, 1.22, 26.05), (0.56, 0.38, 0.24), m["cream"])        # paper bag stack
        # Overhead hanging lane-number lightbox (lit on both +Z and -Z faces!)
        b.box((tx, 5.95, 25.0), (0.08, 2.55, 0.08), m["steel"])
        b.box((tx, 4.62, 25.0), (0.90, 0.86, 0.64), m["gold"])
        for s in (-1.0, 1.0):
            _sign(b, m["charcoal"], str(i + 1), (tx, 4.62, 25.0 + s * 0.36), (s, 0.0), 0.50, 0.50, caps=False)
    b.box((2.0, 4.62, 25.0), (24.0, 0.64, 0.48), m["maroon"])
    b.box((2.0, 4.30, 25.27), (24.0, 0.12, 0.05), m["gold"])

    # 8b. Four West Merchandise Gondola Aisles (X = -40, -34, -28, -22, Z = -5..+11)
    for i, (gx, name) in enumerate(zip((-40.0, -34.0, -28.0, -22.0), ("DRINKS", "SNACKS", "TRAVEL", "GIFTS"))):
        b.box((gx, 0.95, 3.0), (1.40, 1.90, 16.0), m["cream"], solid=True)
        b.box((gx, 1.95, 3.0), (1.48, 0.14, 16.1), m["maroon"])
        for ez in (-5.2, 11.2):
            b.box((gx, 0.70, ez), (1.40, 1.40, 0.70), m["gold"], solid=True)
        # Overhead maroon aisle sign with 3D lettering
        b.box((gx, 2.72, 10.55), (2.60, 0.54, 0.14), m["maroon"])
        b.box((gx, 2.22, 10.55), (0.10, 0.50, 0.10), m["steel"])
        _sign(b, m["lamp"], name, (gx, 2.72, 10.67), (1.0, 0.0), 2.25, 0.28, caps=False)
        # Colourful grouped retail stock bands along both sides of each gondola
        for h in range(3):
            smat = (m["maroon"], m["blue"], m["sage"], m["chilli"])[(i + h) % 4]
            for s in (-1.0, 1.0):
                b.box((gx + s * 0.76, 0.46 + 0.52 * h, 3.0), (0.16, 0.34, 15.2), smat)

    # 8c. Center-West Famous Jerky Bar (X = -3, Z = +3, 12.0 x 5.2 m island walkable all round)
    b.box((-3.0, 0.52, 3.0), (12.0, 1.04, 5.2), m["maroon"], solid=True)
    b.box((-3.0, 1.08, 3.0), (12.2, 0.08, 5.4), m["oak"])
    b.box((-3.0, 1.46, 3.0), (10.6, 0.68, 3.6), m["glass"])
    for j in range(6):
        b.box((-7.2 + j * 1.68, 1.18, 4.95), (1.10, 0.16, 0.36), m["cream"])  # jerky sample trays
    b.box((-3.0, 4.42, 3.0), (13.0, 0.72, 6.0), m["maroon"])
    b.box((-3.0, 4.08, 3.0), (13.1, 0.14, 6.1), m["gold"])
    _sign(b, m["lamp"], "JERKY BAR", (-3.0, 4.44, 6.07), (1.0, 0.0), 10.6, 0.46, caps=False)
    for sx in (-5.8, 5.8):
        for sz in (-2.4, 2.4):
            b.box((-3.0 + sx, 2.75, 3.0 + sz), (0.18, 3.30, 0.18), m["charcoal"])

    # 8d. Center-East Kangaroo Taco Counter (X = +24, Z = +4) & Oak Salsa Island (Z = +10.5)
    b.box((24.0, 0.52, 4.0), (16.0, 1.04, 1.4), m["terracotta"], solid=True)
    b.box((24.0, 1.08, 4.0), (16.2, 0.08, 1.5), m["oak"])
    b.box((24.0, 0.48, -2.0), (15.0, 0.96, 1.2), m["stainless"], solid=True)
    b.box((24.0, 3.80, -2.0), (15.4, 0.90, 1.8), m["stainless"])
    b.box((24.0, 4.42, 4.0), (16.8, 0.76, 1.8), m["maroon"])
    b.box((24.0, 4.05, 4.92), (16.9, 0.16, 0.05), m["gold"])
    _sign(b, m["lamp"], "KANGAROO TACOS", (24.0, 4.45, 4.98), (1.0, 0.0), 14.0, 0.50, caps=False)
    # Three menu boards hanging behind the taco counter (`CLASSIC`, `HOT`, `EXTRA HOT`)
    for i, mlabel in enumerate(("CLASSIC", "HOT", "EXTRA HOT")):
        mx = 18.8 + i * 5.2
        b.box((mx, 3.46, 4.32), (4.85, 1.12, 0.12), m["charcoal"])
        _sign(b, m["cream"], mlabel, (mx, 3.58, 4.42), (1.0, 0.0), 4.2, 0.30, caps=False)
    # Oak salsa & condiment island (Z = +10.5) with mild/hot/green sauce caddies
    b.box((24.0, 0.50, 10.5), (6.0, 1.00, 1.2), m["oak"], solid=True)
    for i, smat in enumerate((m["gold"], m["chilli"], m["sage"])):
        b.box((22.2 + i * 1.8, 1.16, 10.5), (0.95, 0.28, 0.42), smat)

    # 8e. Four East-Window Dining Booths (EXACT `walabys_booths.gd` coords: X = +42.5, Z = 14, 7, 0, -7!)
    for dz in (14.0, 7.0, 0.0, -7.0):
        b.box((42.5, 0.76, dz), (2.4, 0.08, 1.4), m["oak"], solid=True)
        b.box((42.5, 0.38, dz), (0.30, 0.76, 0.30), m["charcoal"], solid=True)
        for sz in (-1.05, 1.05):
            b.box((42.5, 0.44, dz + sz), (2.2, 0.12, 0.55), m["maroon"], solid=True)
            b.box((42.5, 0.76, dz + sz * 1.24), (2.2, 0.68, 0.14), m["maroon"])
            b.box((42.5, 1.10, dz + sz * 1.24), (2.22, 0.06, 0.18), m["cream"])
        # Hanging red diner shade & warm pendant lamp over each booth
        b.box((42.5, 5.00, dz), (0.05, 4.70, 0.05), m["charcoal"])
        b.box((42.5, 2.60, dz), (0.84, 0.28, 0.54), m["maroon"])
        b.box((42.5, 2.44, dz), (0.74, 0.07, 0.48), m["lamp"])

    # 8f. Rear Back-of-House Pallet Racks (X = -12, -4, Z = -26, well clear of dock bays)
    for rx in (-12.0, -4.0):
        b.box((rx, 1.80, -26.0), (2.0, 3.60, 10.0), m["steel"], solid=True)

    # ---- 9. Markers (EXACT local coords preserved!) ----
    marker_defs = [
        ("entrance_door",     (-18.0, 0.04,  36.0),   0.0),
        ("exit_door",         ( 18.0, 0.04,  36.0), 180.0),
        ("tills_bank",        (  2.0, 0.04,  28.0), 180.0),
        ("jerky_counter",     ( -3.0, 0.04,   8.0), 180.0),
        ("taco_counter",      ( 24.0, 0.04,   7.0), 180.0),
        ("restroom_entry",    (-32.0, 0.04, -14.0), 180.0),
        ("service_pass_door", (  4.0, 0.04, -14.0), 180.0),
        ("rear_dock_west",    ( 16.0, 0.04, -36.0), 180.0),
        ("rear_dock_east",    ( 32.0, 0.04, -36.0), 180.0),
        ("staff_east_door",   ( 48.0, 0.04, -26.0), -90.0),
    ]
    for mname, pos, turn in marker_defs:
        oc.marker(mname, og.bl(pos), turn=turn)

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes=(
            "Walaby's Road Stop redesigned flagship store (96 x 76 m, +Y up, +Z front). "
            "Limestone wainscot, full-width front veranda & striped awnings, twin timber gable "
            "porticoes, 18.4 m highway cupola & beacon tower, crisp zero-overlap 3D WALABY'S "
            "marquee lettering, and full walkable interior replacing walabys_detail.glb & Label3D."
        ),
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"], shots=(("front", 28, 16), ("back", 208, 18)), middle=(0.0, 0.0, 6.0))
    return record


if __name__ == "__main__":
    build()
