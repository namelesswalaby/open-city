"""Midwest Kit: four-storey Main Street brick corner commercial block (15.00 x 30.00 m),
west party wall blank and flat, south and east street fronts with recessed SE corner entrance.

Run with:  python3 art/build.py kit_shopfront_corner
Writes mods/base/models/kit_shopfront_corner.glb and art/data/kit_shopfront_corner.json.

A classic 1900s Midwest Main Street four-storey corner block anchoring the end of a row:
  * Footprint: 15.00 m along X (-7.50 .. +7.50) by 30.00 m along Z (-15.00 .. +15.00).
  * West side wall (-X, x = -7.50) is completely blank and flat with zero projections past -7.50
    so `kit_shopfront_narrow` or `kit_shopfront_wide` tiles flush wall-to-wall against it.
  * South Main Street front (+Z) and East side-street front (+X) both carry full retail display
    windows, amber transom glass, blank cream sign bands, Indiana limestone belt courses, four
    storeys of tall double-hung windows with limestone sills and keystoned lintels, and a
    bracketed pressed-tin `trim` cornice crowned by a stepped SE corner parapet crest.
  * Southeast corner (+X/+Z): open recessed corner vestibule under a cast-iron corner column
    with an open walk-in double entrance (2.00 x 2.40 m, swung-in `door` leaves inside).
  * Rear alley face (-Z): open walk-in delivery doorway (1.60 x 2.30 m) with concrete stoop.
  * Game-painted roles: `trim` and `door` (brick, limestone, glass keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Main Street front
faces +Z, side street faces +X, blank party wall faces -X, alley faces -Z). Zero on ground.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Fixed masonry / glazing / interior roles
    "brick": "#8f4236",
    "brick_dark": "#6d3228",
    "limestone": "#d4cdbd",
    "glass": "#23323b",
    "transom": "#c89640",
    "sign_panel": "#ebe4d6",
    "roof": "#424649",
    "concrete": "#929088",
    "floor": "#826242",
    "tile": "#c7bfb0",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "shelf": "#6b5540",
    "iron": "#282b2e",
    "dark": "#1d1f21",
    # Game-painted roles for shopfronts
    "trim": "#233936",
    "door": "#4c221d",
}

WX, WZ = 15.00, 30.00
W, E = -WX / 2, WX / 2             # -7.50 .. +7.50
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
T = 0.34
FLOOR_Y = 0.08
FLOOR2_Y = 4.40
FLOOR3_Y = 7.90
FLOOR4_Y = 11.40
ROOF_Y = 15.00
PARAPET_Y = 16.30


def _upper_window_south(b, m, x, y0, y1):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((x, yc, S - T / 2), (1.45, h, 0.05), m["glass"])
    b.hit((x, yc, S - T / 2), (1.45, h, 0.12))
    b.box((x, y0 - 0.06, S + 0.05), (1.66, 0.13, 0.16), m["limestone"])
    b.box((x, y1 + 0.11, S + 0.04), (1.70, 0.22, 0.14), m["limestone"])
    b.box((x, y1 + 0.14, S + 0.07), (0.28, 0.30, 0.16), m["limestone"])  # keystone
    b.box((x, yc, S - 0.05), (1.45, 0.06, 0.05), m["trim"])
    b.box((x, yc, S - 0.05), (0.06, h, 0.05), m["trim"])


def _upper_window_east(b, m, z, y0, y1):
    yc, h = (y0 + y1) / 2, y1 - y0
    b.box((E - T / 2, yc, z), (0.05, h, 1.45), m["glass"])
    b.hit((E - T / 2, yc, z), (0.12, h, 1.45))
    b.box((E + 0.05, y0 - 0.06, z), (0.16, 0.13, 1.66), m["limestone"])
    b.box((E + 0.04, y1 + 0.11, z), (0.14, 0.22, 1.70), m["limestone"])
    b.box((E + 0.07, y1 + 0.14, z), (0.16, 0.30, 0.28), m["limestone"])  # keystone
    b.box((E - 0.05, yc, z), (0.05, 0.06, 1.45), m["trim"])
    b.box((E - 0.05, yc, z), (0.05, h, 0.06), m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_corner")
    b.first = m["brick"]

    # --- Concrete foundation slab (-0.45 .. +0.08 m, flush at x = -7.50) & interior floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])
    # Corner vestibule terrazzo tile floor
    b.box((E - 1.40, FLOOR_Y + 0.015, S - 1.40), (2.76, 0.026, 2.76), m["tile"])

    # --- West side party wall (-X, strictly flush at x = -7.50, ZERO projections!) ---
    b.box((W + T / 2, (FLOOR_Y + ROOF_Y + 0.55) / 2, 0.0), (T, ROOF_Y + 0.55 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
    b.box((W + T / 2, (ROOF_Y + 0.55 + PARAPET_Y) / 2, S - 1.80), (T, PARAPET_Y - (ROOF_Y + 0.55), 3.60), m["brick"], solid=True)
    b.box((W + T + 0.01, (FLOOR_Y + FLOOR2_Y - 0.16) / 2, 0.0), (0.02, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- Ground floor: South Main Street storefront (+Z, x = -7.50 .. +4.70) ---
    # SE corner vestibule occupies x = +4.70 .. +7.50, z = +12.20 .. +15.00
    VES_X = 4.70
    VES_Z = 12.20
    # Flush west corner pier and piers dividing 3 big Main Street display windows
    for px, pw in ((W + 0.25, 0.50), (-3.15, 0.46), (0.85, 0.46), (VES_X - 0.20, 0.40)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    for wx, ww in ((-5.19, 3.62), (-1.15, 3.54), (2.79, 3.42)):
        b.box((wx, FLOOR_Y + 0.36, S - 0.16), (ww, 0.72, 0.24), m["trim"], solid=True)
        b.box((wx, 1.92, S - 0.16), (ww, 2.24, 0.05), m["glass"])
        b.hit((wx, 1.92, S - 0.16), (ww, 2.24, 0.12))
        b.box((wx, 3.40, S - 0.16), (ww, 0.58, 0.05), m["transom"])
        b.hit((wx, 3.40, S - 0.16), (ww, 0.58, 0.12))
        b.box((wx, 3.06, S - 0.08), (ww + 0.08, 0.12, 0.14), m["trim"])
        b.box((wx, 1.92, S - 0.09), (0.08, 2.26, 0.10), m["trim"])

    # --- Ground floor: SE Corner recessed vestibule & cast-iron corner column ---
    # Sturdy corner cast-iron column supporting upper storeys at (E - 0.30, S - 0.30)
    b.box((E - 0.30, FLOOR_Y + 0.34, S - 0.30), (0.58, 0.68, 0.58), m["limestone"], solid=True)
    b.box((E - 0.30, (FLOOR_Y + 0.68 + 3.66) / 2, S - 0.30), (0.38, 3.66 - (FLOOR_Y + 0.68), 0.38), m["iron"], solid=True)
    b.box((E - 0.30, 3.74, S - 0.30), (0.56, 0.22, 0.56), m["iron"], solid=True)
    # Recessed west cheek wall of vestibule (x = 4.70, z = 12.20 .. 14.80) with display glass
    b.box((VES_X, FLOOR_Y + 0.36, 13.50), (0.18, 0.72, 2.48), m["trim"], solid=True)
    b.box((VES_X, 1.92, 13.50), (0.05, 2.24, 2.42), m["glass"])
    b.hit((VES_X, 1.92, 13.50), (0.12, 2.24, 2.42))
    b.box((VES_X, 3.40, 13.50), (0.05, 0.58, 2.42), m["transom"])
    b.box((VES_X, 3.06, 13.50), (0.14, 0.12, 2.50), m["trim"])
    # Recessed north inner vestibule wall (z = 12.20, x = 4.70 .. 7.50): OPEN 2.10 x 2.44 m double door!
    b.box((6.10, 3.48, VES_Z), (2.80, 1.84, 0.24), m["trim"], solid=True)
    b.box((6.10, 3.40, VES_Z + 0.08), (2.10, 0.56, 0.05), m["transom"])
    b.box((VES_X + 0.16, (FLOOR_Y + 2.52) / 2, VES_Z), (0.32, 2.52 - FLOOR_Y, 0.24), m["trim"], solid=True)
    b.box((E - 0.16, (FLOOR_Y + 2.52) / 2, VES_Z), (0.32, 2.52 - FLOOR_Y, 0.24), m["trim"], solid=True)
    # Swung-in painted double `door` leaves folded cleanly inside vestibule threshold
    b.box((5.10, FLOOR_Y + 1.20, VES_Z - 0.52), (0.06, 2.38, 0.96), m["door"])
    b.box((7.10, FLOOR_Y + 1.20, VES_Z - 0.52), (0.06, 2.38, 0.96), m["door"])
    # Vestibule overhead lintel beams & ceiling soffit
    b.box((6.10, 3.82, S - 0.16), (2.80, 0.34, 0.32), m["trim"], solid=True)
    b.box((E - 0.16, 3.82, 13.60), (0.32, 0.34, 2.80), m["trim"], solid=True)
    b.box((6.10, 3.68, 13.60), (2.68, 0.16, 2.68), m["plaster"])

    # --- Ground floor: East side-street storefront (+X = +7.50, z = -15.00 .. +12.20) ---
    # 3 wide side-street display windows (+12.20 .. -1.80), side stair lobby door (-5.60), 2 rear windows
    east_piers = ((12.00, 0.44), (7.50, 0.52), (3.00, 0.52), (-1.50, 0.56), (-4.40, 0.56), (-7.00, 0.56), (N + 0.30, 0.60))
    for pz, pw in east_piers:
        b.box((E - T / 2, (FLOOR_Y + FLOOR2_Y) / 2, pz), (T, FLOOR2_Y - FLOOR_Y, pw), m["brick"], solid=True)
    for wz, ww in ((9.75, 3.98), (5.25, 3.98), (0.75, 3.94)):
        b.box((E - 0.16, FLOOR_Y + 0.36, wz), (0.24, 0.72, ww), m["trim"], solid=True)
        b.box((E - 0.16, 1.92, wz), (0.05, 2.24, ww), m["glass"])
        b.hit((E - 0.16, 1.92, wz), (0.12, 2.24, ww))
        b.box((E - 0.16, 3.40, wz), (0.05, 0.58, ww), m["transom"])
        b.hit((E - 0.16, 3.40, wz), (0.12, 0.58, ww))
        b.box((E - 0.08, 3.06, wz), (0.14, 0.12, ww + 0.08), m["trim"])
        b.box((E - 0.09, 1.92, wz), (0.10, 2.26, 0.08), m["trim"])
    # Secondary side-street bay (-1.78 .. -4.12): display/office window
    b.box((E - 0.16, FLOOR_Y + 0.36, -2.95), (0.24, 0.72, 2.34), m["trim"], solid=True)
    b.box((E - 0.16, 1.92, -2.95), (0.05, 2.24, 2.34), m["glass"])
    b.hit((E - 0.16, 1.92, -2.95), (0.12, 2.24, 2.34))
    b.box((E - 0.16, 3.40, -2.95), (0.05, 0.58, 2.34), m["transom"])
    b.box((E - 0.08, 3.06, -2.95), (0.14, 0.12, 2.40), m["trim"])
    # Side-street upstairs stair/office entrance (-4.68 .. -6.72, shut painted double `door` + transom)
    b.box((E - 0.18, FLOOR_Y + 1.22, -5.70), (0.12, 2.44, 2.04), m["door"], solid=True)
    b.box((E - 0.16, 3.16, -5.70), (0.05, 0.72, 2.04), m["glass"])
    b.box((E - 0.08, 2.54, -5.70), (0.16, 0.14, 2.16), m["trim"])
    b.box((E - 0.12, 1.32, -5.70), (0.08, 2.44, 0.08), m["trim"])
    # Rear ground-floor side-street wall (-7.28 .. -14.40) with 2 tall arched-lintel office windows
    b.wall("z", E - T / 2, N + 0.60, -7.28, FLOOR2_Y, m["brick"],
           gaps=[(-9.20, 1.50, 1.20, 3.10), (-12.40, 1.50, 1.20, 3.10)], thick=T, bottom=FLOOR_Y)
    for wz in (-9.20, -12.40):
        b.box((E - T / 2, 2.15, wz), (0.05, 1.90, 1.50), m["glass"])
        b.hit((E - T / 2, 2.15, wz), (0.12, 1.90, 1.50))
        b.box((E + 0.05, 1.14, wz), (0.16, 0.13, 1.70), m["limestone"])
        b.box((E + 0.04, 3.21, wz), (0.14, 0.22, 1.74), m["limestone"])
        b.box((E - 0.05, 2.15, wz), (0.05, 0.06, 1.50), m["trim"])

    # --- Wrapping Storefront Lintel, Blank Sign Frieze & Limestone Belt Courses ---
    # Flush at W = -7.50, wrapping around SE corner along +X to N = -15.00
    b.box((0.06, 3.82, S - 0.06), (WX + 0.12, 0.26, 0.28), m["trim"], solid=True)
    b.box((E + 0.06, 3.82, 0.06), (0.28, 0.26, WZ + 0.12), m["trim"], solid=True)
    # Blank sign panels on south front and east front
    b.box((0.0, 4.14, S + 0.02), (WX - 0.50, 0.44, 0.08), m["sign_panel"])
    b.box((E + 0.02, 4.14, 3.60), (0.08, 0.44, 21.80), m["sign_panel"])
    # Limestone belt course at floor 2 (y = 4.44) & floor 4 (y = 11.44), flush at x = -7.50!
    for by, bh, bproj in ((FLOOR2_Y + 0.06, 0.26, 0.16), (FLOOR4_Y + 0.04, 0.20, 0.12)):
        b.box((bproj / 2, by, S + bproj / 2 - 0.04), (WX + bproj, bh, 0.26 + bproj), m["limestone"])
        b.box((E + bproj / 2 - 0.04, by, bproj / 2), (0.26 + bproj, bh, WZ + bproj), m["limestone"])

    # --- Upper Storeys (Floors 2, 3, 4): South Main Street (+Z) & East Side Street (+X) ---
    south_xs = (-5.60, -2.80, 0.00, 2.80, 5.60)
    east_zs = (12.60, 9.45, 6.30, 3.15, 0.00, -3.15, -6.30, -9.45, -12.60)
    floors = (
        (FLOOR2_Y, FLOOR3_Y, 5.15, 7.15),
        (FLOOR3_Y, FLOOR4_Y, 8.65, 10.65),
        (FLOOR4_Y, PARAPET_Y, 12.15, 14.15),
    )
    for y_bot, y_top, wy0, wy1 in floors:
        b.wall("x", S - T / 2, W, E, y_top, m["brick"],
               gaps=[(x, 1.45, wy0, wy1) for x in south_xs], thick=T, bottom=y_bot)
        b.wall("z", E - T / 2, N, S, y_top, m["brick"],
               gaps=[(z, 1.45, wy0, wy1) for z in east_zs], thick=T, bottom=y_bot)
        for ux in south_xs:
            _upper_window_south(b, m, ux, wy0, wy1)
        for uz in east_zs:
            _upper_window_east(b, m, uz, wy0, wy1)

    # Subtle brick corner quoins / pilasters framing the SE corner & end piers (strictly >= -7.50)
    b.box((W + 0.28, (FLOOR2_Y + 15.10) / 2, S + 0.04), (0.56, 15.10 - FLOOR2_Y, 0.10), m["brick"])
    b.box((E - 0.28, (FLOOR2_Y + 15.10) / 2, S + 0.04), (0.66, 15.10 - FLOOR2_Y, 0.12), m["brick"])
    b.box((E + 0.04, (FLOOR2_Y + 15.10) / 2, S - 0.28), (0.12, 15.10 - FLOOR2_Y, 0.66), m["brick"])
    b.box((E + 0.04, (FLOOR2_Y + 15.10) / 2, N + 0.28), (0.10, 15.10 - FLOOR2_Y, 0.56), m["brick"])

    # --- Wrapping Bracketed Pressed-Tin `trim` Cornice & SE Corner Pediment Crest ---
    # Flush at W = -7.50, projecting +0.60 m on +Z and +X!
    CO = 0.60
    b.box((CO / 2, PARAPET_Y - 0.20, S + CO / 2 - 0.05), (WX + CO, 0.46, CO + 0.14), m["trim"], solid=True)
    b.box((E + CO / 2 - 0.05, PARAPET_Y - 0.20, CO / 2), (CO + 0.14, 0.46, WZ + CO), m["trim"], solid=True)
    b.box((0.12, PARAPET_Y - 0.72, S + 0.10), (WX + 0.24, 0.14, 0.24), m["trim"])
    b.box((E + 0.10, PARAPET_Y - 0.72, 0.12), (0.24, 0.14, WZ + 0.24), m["trim"])
    # Cornice brackets along south (+Z) and east (+X) facades
    for bx in [-7.00 + 0.96 * k for k in range(16)]:
        b.box((bx, PARAPET_Y - 0.54, S + 0.20), (0.14, 0.34, 0.32), m["trim"])
    for bz in [-14.40 + 1.00 * k for k in range(30)]:
        b.box((E + 0.20, PARAPET_Y - 0.54, bz), (0.32, 0.34, 0.14), m["trim"])
    # Stepped SE corner parapet crest & limestone cap (crowns the corner above the entrance)
    b.box((E - 1.90, PARAPET_Y + 0.42, S - 0.16), (3.80, 0.84, 0.42), m["brick"], solid=True)
    b.box((E - 0.16, PARAPET_Y + 0.42, S - 1.90), (0.42, 0.84, 3.80), m["brick"], solid=True)
    b.box((E - 1.90, PARAPET_Y + 0.88, S - 0.14), (4.06, 0.16, 0.56), m["limestone"])
    b.box((E - 0.14, PARAPET_Y + 0.88, S - 1.90), (0.56, 0.16, 4.06), m["limestone"])
    # Limestone parapet coping along remaining street roof edges
    b.box((-1.90, PARAPET_Y + 0.08, S - 0.15), (11.20, 0.14, 0.42), m["limestone"])
    b.box((E - 0.15, PARAPET_Y + 0.08, -1.90), (0.42, 0.14, 26.20), m["limestone"])

    # --- Rear Alley Facade (-Z = -15.00): Open Walk-In Delivery Door + Upper Alley Windows ---
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-2.40, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (2.40, 1.50, 1.25, 2.75)], thick=T, bottom=FLOOR_Y)
    b.box((2.40, 2.00, N + T / 2), (1.50, 1.50, 0.05), m["glass"])
    b.hit((2.40, 2.00, N + T / 2), (1.50, 1.50, 0.12))
    b.box((-2.40, FLOOR_Y + 2.38, N - 0.02), (1.84, 0.16, 0.12), m["limestone"])
    b.box((-2.40 + 0.72, FLOOR_Y + 1.15, N + T + 0.68), (0.06, 2.26, 1.32), m["door"])
    b.box((-2.40, FLOOR_Y / 2, N - 0.50), (2.10, FLOOR_Y, 1.00), m["concrete"], solid=True)
    alley_xs = (-4.20, 0.00, 4.20)
    for y_bot, y_top, wy0, wy1 in (
        (FLOOR2_Y, FLOOR3_Y, 5.15, 6.95),
        (FLOOR3_Y, FLOOR4_Y, 8.65, 10.45),
        (FLOOR4_Y, ROOF_Y + 0.55, 12.15, 13.95),
    ):
        b.wall("x", N + T / 2, W, E, y_top, m["brick_dark"],
               gaps=[(x, 1.25, wy0, wy1) for x in alley_xs], thick=T, bottom=y_bot)
        for ux in alley_xs:
            b.box((ux, (wy0 + wy1) / 2, N + T / 2), (1.25, wy1 - wy0, 0.05), m["glass"])
            b.hit((ux, (wy0 + wy1) / 2, N + T / 2), (1.25, wy1 - wy0, 0.12))
            b.box((ux, wy0 - 0.05, N - 0.03), (1.42, 0.10, 0.10), m["limestone"])
            b.box((ux, wy1 + 0.06, N - 0.03), (1.44, 0.12, 0.10), m["limestone"])

    # --- Floor Slabs, Flat Built-Up Roof, and Walkable Corner Retail Interior ---
    b.box((0.0, FLOOR2_Y - 0.14, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    # Two rows of cast-iron interior columns down the 15 m floor plate
    for cx in (-2.50, 2.50):
        for cz in (-4.50, 1.50, 7.50):
            b.box((cx, (FLOOR_Y + FLOOR2_Y - 0.28) / 2, cz), (0.24, FLOOR2_Y - 0.28 - FLOOR_Y, 0.24), m["iron"], solid=True)
    # Sales counter along west wall + low merchandise shelving islands (clear of corner entry & aisles)
    b.box((-5.60, FLOOR_Y + 0.48, 4.50), (0.95, 0.96, 8.20), m["counter"], solid=True)
    for sx in (-1.00, 3.20):
        b.box((sx, FLOOR_Y + 0.82, 4.50), (0.85, 1.64, 4.80), m["shelf"], solid=True)
        b.box((sx, FLOOR_Y + 0.82, -1.80), (0.85, 1.64, 4.80), m["shelf"], solid=True)
    # Rear stockroom partition with wide 2.40 m open doorway leading to rear alley door
    b.wall("x", -8.00, W + T, E - T, FLOOR2_Y - 0.28, m["plaster"],
           gaps=[(-2.20, 2.40, FLOOR_Y, FLOOR_Y + 2.44)], thick=0.22, bottom=FLOOR_Y)

    notes = (
        "Midwest kit four-storey Main Street brick corner commercial block (15.00 x 30.00 m lot; "
        "cornice 16.30 m, SE corner crest 17.26 m). West party wall (-X, x = -7.50) completely blank "
        "and flat for wall-to-wall tiling; South (+Z) and East (+X) street fronts feature retail "
        "display windows, blank sign bands, limestone belt courses and keystoned lintels, bracketed "
        "`trim` cornice, and an open recessed SE corner entrance under a cast-iron corner column "
        "(2.10 x 2.44 m walk-in doorway with swung-in `door` leaves). Rear alley open delivery door "
        "(1.60 x 2.30 m) and walkable columned retail interior. Game-painted roles: `trim`, `door`. "
        "Front faces +Z; zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_shopfront_corner", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_corner", record["size_m"], shots=(("front", 36, 18), ("back", 216, 18)), middle=bl((0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
