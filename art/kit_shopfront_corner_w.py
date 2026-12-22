"""Three-storey amber-brick and sandstone west-corner commercial block (15.00 x 30.00 m).

West-handed corner building for Main Street (+Z front, -X side street, flat blank +X east party
wall strictly at +7.50 m with zero projections):
- Recessed Southwest corner vestibule (-X/+Z) behind a rusticated sandstone corner pier, with an
  open walk-in double entrance and swung-in doors.
- Asymmetric South Main Street front (+Z) with three unequal display windows, prism transom glass,
  and an asymmetric upper window rhythm (wide tripartite corner bay, two paired bays, and a single
  east bay).
- Asymmetric West side-street front (-X) with two front display bays, a sandstone-hooded upstairs
  stair lobby doorway, a mid-block service window, three high-silled rear windows, and an engaged
  side-street brick chimney breast.
- Bracketed pressed-metal cornice (14.20 m) and stepped Southwest corner attic crest (15.55 m),
  walkable columned corner shop interior, and open rear alley delivery doorway (-Z).
- Recolourable roles: trim, door, sign_panel.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#9e5638",
    "brick_dark": "#763f28",
    "sandstone": "#d1c4ab",
    "sandstone_dark": "#ae9f84",
    "glass": "#22333c",
    "transom": "#567b74",
    "sign_panel": "#efe8d9",
    "roof": "#404448",
    "concrete": "#929088",
    "floor": "#846444",
    "tile": "#cdc4b4",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "shelf": "#6d533c",
    "iron": "#2a2e31",
    "trim": "#293d39",
    "door": "#52251d",
}

WX, WZ = 15.00, 30.00
W, E = -WX / 2.0, WX / 2.0      # -7.50 .. +7.50 (East +7.50 is flat blank party wall!)
N, S = -WZ / 2.0, WZ / 2.0      # -15.00 .. +15.00
T = 0.34
FLOOR_Y = 0.08
FLOOR2_Y = 4.45
FLOOR3_Y = 8.95
ROOF_Y = 13.30
PARAPET_Y = 14.20


def _win_south(b, m, x, w, y0, y1, arched=False):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((x, yc, S - T / 2.0), (w, h, 0.05), m["glass"])
    b.hit((x, yc, S - T / 2.0), (w, h, 0.14))
    b.box((x, y0 - 0.07, S + 0.05), (w + 0.20, 0.14, 0.18), m["sandstone"])
    b.box((x, y1 + 0.10, S + 0.04), (w + 0.22, 0.20, 0.16), m["sandstone"])
    if arched:
        b.box((x, y1 + 0.22, S + 0.06), (w * 0.56, 0.14, 0.18), m["sandstone"])
    b.box((x, yc + 0.12, S - 0.05), (w, 0.06, 0.05), m["trim"])
    if w > 1.8:
        for mx in (-0.58, 0.58):
            b.box((x + mx, yc, S - 0.05), (0.06, h, 0.05), m["trim"])
    else:
        b.box((x, yc, S - 0.05), (0.06, h, 0.05), m["trim"])


def _win_west(b, m, z, w, y0, y1, arched=False):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    b.box((W + T / 2.0, yc, z), (0.05, h, w), m["glass"])
    b.hit((W + T / 2.0, yc, z), (0.14, h, w))
    b.box((W - 0.05, y0 - 0.07, z), (0.18, 0.14, w + 0.20), m["sandstone"])
    b.box((W - 0.04, y1 + 0.10, z), (0.16, 0.20, w + 0.22), m["sandstone"])
    if arched:
        b.box((W - 0.06, y1 + 0.22, z), (0.18, 0.14, w * 0.56), m["sandstone"])
    b.box((W + 0.05, yc + 0.12, z), (0.05, 0.06, w), m["trim"])
    if w > 1.8:
        for mz in (-0.58, 0.58):
            b.box((W + 0.05, yc, z + mz), (0.05, h, 0.06), m["trim"])
    else:
        b.box((W + 0.05, yc, z), (0.05, h, 0.06), m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_corner_w")
    b.first = m["brick"]

    # Foundation (-0.45 .. +0.08 m, strictly flush at E = +7.50) & walkable interior floor
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])
    # Southwest corner vestibule terrazzo tile floor
    b.box((W + 1.45, FLOOR_Y + 0.015, S - 1.45), (2.86, 0.026, 2.86), m["tile"])

    # --- East Side Blank Flat Party Wall (+X = +7.50, ZERO projections past +7.50!) ---
    b.box((E - T / 2.0, (FLOOR_Y + ROOF_Y + 0.45) / 2.0, -0.02), (T, ROOF_Y + 0.45 - FLOOR_Y, WZ - 0.04), m["brick_dark"], solid=True)
    b.box((E - T / 2.0, (ROOF_Y + 0.45 + PARAPET_Y) / 2.0, S - 1.84), (T, PARAPET_Y - (ROOF_Y + 0.45), 3.60), m["brick"], solid=True)
    b.box((E - T - 0.015, (FLOOR_Y + FLOOR2_Y - 0.16) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Ground Floor: South Main Street Storefront (+Z, x = -4.60 .. +7.50) ---
    VES_X = -4.60
    VES_Z = 12.10
    # Asymmetric South piers: vestibule jamb (-4.60..-4.20), mid-left (-0.50..-0.04), mid-right (+4.42..+4.86), east flush pier (+6.94..+7.50)
    for px, pw in ((-4.40, 0.40), (-0.27, 0.46), (4.64, 0.44), (E - 0.28, 0.56)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
        b.box((px, FLOOR_Y + 0.32, S - 0.15), (pw, 0.64, 0.34), m["sandstone"])
    # Three unequal South display windows: (-4.20..-0.50 = 3.70 m), (-0.04..+4.42 = 4.46 m), (+4.86..+6.94 = 2.08 m)
    for wx, ww in ((-2.35, 3.70), (2.19, 4.46), (5.90, 2.08)):
        b.box((wx, FLOOR_Y + 0.34, S - 0.16), (ww, 0.68, 0.24), m["trim"], solid=True)
        b.box((wx, 1.92, S - 0.16), (ww, 2.32, 0.05), m["glass"])
        b.hit((wx, 1.92, S - 0.16), (ww, 2.32, 0.14))
        b.box((wx, 3.42, S - 0.16), (ww, 0.56, 0.05), m["transom"])
        b.box((wx, 3.11, S - 0.09), (ww + 0.06, 0.11, 0.14), m["trim"])
    b.box((2.19, 1.92, S - 0.10), (0.08, 2.34, 0.10), m["trim"])

    # --- 2. Southwest Corner Recessed Vestibule (-X/+Z) & Rusticated Sandstone Corner Pier ---
    b.box((W + 0.36, FLOOR_Y + 0.40, S - 0.36), (0.72, 0.80, 0.72), m["sandstone_dark"], solid=True)
    b.box((W + 0.34, (FLOOR_Y + 0.80 + 3.68) / 2.0, S - 0.34), (0.62, 3.68 - (FLOOR_Y + 0.80), 0.62), m["sandstone"], solid=True)
    for ry in (1.40, 2.15, 2.90):
        b.box((W + 0.34, ry, S - 0.34), (0.68, 0.24, 0.68), m["sandstone_dark"])
    b.box((W + 0.34, 3.76, S - 0.34), (0.74, 0.20, 0.74), m["sandstone"], solid=True)

    # Recessed east cheek display wall of vestibule (x = -4.60, z = 12.10 .. 14.84)
    b.box((VES_X, FLOOR_Y + 0.34, 13.48), (0.16, 0.68, 2.60), m["trim"], solid=True)
    b.box((VES_X, 1.92, 13.48), (0.05, 2.32, 2.52), m["glass"])
    b.hit((VES_X, 1.92, 13.48), (0.12, 2.32, 2.52))
    b.box((VES_X, 3.42, 13.48), (0.05, 0.56, 2.52), m["transom"])
    b.box((VES_X, 3.11, 13.48), (0.14, 0.11, 2.58), m["trim"])

    # Recessed north inner vestibule wall (z = 12.10, x = -7.50 .. -4.60): OPEN 2.14 x 2.46 m double entrance!
    b.box((-6.05, 3.48, VES_Z), (2.90, 1.88, 0.24), m["trim"], solid=True)
    b.box((-6.05, 3.40, VES_Z + 0.08), (2.14, 0.56, 0.05), m["transom"])
    b.box((W + 0.18, (FLOOR_Y + 2.54) / 2.0, VES_Z), (0.36, 2.54 - FLOOR_Y, 0.24), m["trim"], solid=True)
    b.box((VES_X - 0.18, (FLOOR_Y + 2.54) / 2.0, VES_Z), (0.36, 2.54 - FLOOR_Y, 0.24), m["trim"], solid=True)
    for dx in (-7.04, -5.06):
        b.box((dx, FLOOR_Y + 1.22, VES_Z - 0.54), (0.06, 2.40, 0.98), m["door"])
    b.box((-6.05, 3.84, S - 0.16), (2.90, 0.34, 0.32), m["trim"], solid=True)
    b.box((W + 0.16, 3.84, 13.55), (0.32, 0.34, 2.90), m["trim"], solid=True)
    b.box((-6.05, 3.72, 13.55), (2.78, 0.14, 2.78), m["plaster"])

    # --- 3. Ground Floor: Asymmetric West Side-Street Front (-X = -7.50, z = -15.00 .. +12.10) ---
    west_piers = ((11.88, 0.44), (7.38, 0.52), (2.88, 0.52), (0.04, 0.56), (-1.40, 0.48), (-4.72, 0.56), (N + 0.30, 0.60))
    for pz, pw in west_piers:
        b.box((W + T / 2.0, (FLOOR_Y + FLOOR2_Y) / 2.0, pz), (T, FLOOR2_Y - FLOOR_Y, pw), m["brick"], solid=True)
    # Two wide front side-street display windows (+11.66..+7.64 = 4.02 m, +7.12..+3.14 = 3.98 m)
    for wz, ww in ((9.65, 4.02), (5.13, 3.98)):
        b.box((W + 0.16, FLOOR_Y + 0.34, wz), (0.24, 0.68, ww), m["trim"], solid=True)
        b.box((W + 0.16, 1.92, wz), (0.05, 2.32, ww), m["glass"])
        b.hit((W + 0.16, 1.92, wz), (0.14, 2.32, ww))
        b.box((W + 0.16, 3.42, wz), (0.05, 0.56, ww), m["transom"])
        b.box((W + 0.09, 3.11, wz), (0.14, 0.11, ww + 0.06), m["trim"])
    # Upstairs stair lobby entrance at z = +1.46 (+0.32 .. +2.62, width 2.30 m? Wait: 2.62 - 0.32 = 2.30 m)
    b.wall("z", W + T / 2.0, 0.32, 2.62, FLOOR2_Y, m["brick"],
           gaps=[(1.47, 1.76, FLOOR_Y, 3.42)], thick=T, bottom=FLOOR_Y)
    b.box((W + 0.18, FLOOR_Y + 1.18, 1.47), (0.12, 2.36, 1.76), m["door"], solid=True)
    b.box((W + 0.16, 2.94, 1.47), (0.05, 0.96, 1.76), m["glass"])
    b.box((W + 0.08, 2.46, 1.47), (0.16, 0.12, 1.84), m["trim"])
    b.box((W - 0.08, 3.56, 1.47), (0.26, 0.26, 2.12), m["sandstone"])
    # Mid-block side-street window (-1.16 .. +0.04 is pier, -1.64 .. -4.44 = 2.80 m at z = -3.04)
    b.box((W + 0.16, FLOOR_Y + 0.42, -3.04), (0.24, 0.84, 2.80), m["sandstone_dark"], solid=True)
    b.box((W + 0.16, 2.04, -3.04), (0.05, 2.16, 2.80), m["glass"])
    b.hit((W + 0.16, 2.04, -3.04), (0.14, 2.16, 2.80))
    b.box((W + 0.16, 3.42, -3.04), (0.05, 0.52, 2.80), m["transom"])
    b.box((W + 0.09, 3.13, -3.04), (0.14, 0.10, 2.86), m["trim"])
    # Rear West side-street wall (-5.00 .. -14.40) with three high-silled brick service windows
    b.wall("z", W + T / 2.0, N + 0.60, -5.00, FLOOR2_Y, m["brick"],
           gaps=[(-7.20, 1.40, 1.45, 3.10), (-10.10, 1.40, 1.45, 3.10), (-12.90, 1.40, 1.45, 3.10)],
           thick=T, bottom=FLOOR_Y)
    for wz in (-7.20, -10.10, -12.90):
        b.box((W + T / 2.0, 2.275, wz), (0.05, 1.65, 1.40), m["glass"])
        b.hit((W + T / 2.0, 2.275, wz), (0.14, 1.65, 1.40))
        b.box((W - 0.05, 1.38, wz), (0.16, 0.14, 1.60), m["sandstone"])
        b.box((W - 0.04, 3.20, wz), (0.14, 0.20, 1.64), m["sandstone"])

    # --- 4. Wrapping Storefront Lintel, Sign Panels & Sandstone Belt Courses (FLUSH at E = +7.50!) ---
    # Notice: cx = -0.06, width = WX + 0.12 = 15.12 -> spans -7.62 .. +7.50 (strictly <= +7.50!)
    b.box((-0.06, 3.84, S - 0.06), (WX + 0.12, 0.24, 0.28), m["trim"], solid=True)
    b.box((W - 0.06, 3.84, 0.06), (0.28, 0.24, WZ + 0.12), m["trim"], solid=True)
    b.box((0.20, 4.16, S + 0.03), (WX - 0.90, 0.46, 0.08), m["sign_panel"])
    b.box((W - 0.03, 4.16, 4.20), (0.08, 0.46, 19.60), m["sign_panel"])
    for by, bh, bp in ((FLOOR2_Y + 0.08, 0.26, 0.16), (FLOOR3_Y + 0.06, 0.20, 0.12)):
        # Spans W - bp .. E (+7.50), strictly <= +7.50!
        b.box((-bp / 2.0, by, S + bp / 2.0 - 0.04), (WX + bp, bh, 0.26 + bp), m["sandstone"])
        b.box((W - bp / 2.0 + 0.04, by, bp / 2.0), (0.26 + bp, bh, WZ + bp), m["sandstone"])

    # --- 5. Upper Storeys (Floors 2 & 3): Asymmetric Window Rhythm & West Chimney Breast ---
    # South: wide corner tripartite bay (-5.80, 2.20 m), paired bays (-2.45, -0.85) & (+1.75, +3.35), east bay (+5.75)
    south_wins = [(-5.80, 2.20), (-2.45, 1.32), (-0.85, 1.32), (1.75, 1.32), (3.35, 1.32), (5.75, 1.42)]
    # West: corner bay (+12.60, 2.20 m), paired bays (+9.10, +6.90) & (+3.10, +0.90), chimney at -5.35, rear bays (-2.60, -8.30, -11.90)
    west_wins = [(12.60, 2.20), (9.10, 1.36), (6.90, 1.36), (3.10, 1.36), (0.90, 1.36), (-2.60, 1.42), (-8.30, 1.42), (-11.90, 1.42)]

    for yb, yt, wy0, wy1, arch_top in (
        (FLOOR2_Y, FLOOR3_Y, 5.30, 7.65, False),
        (FLOOR3_Y, PARAPET_Y, 9.75, 12.10, True),
    ):
        b.wall("x", S - T / 2.0, W, E, yt, m["brick"],
               gaps=[(x, w, wy0, wy1) for x, w in south_wins], thick=T, bottom=yb)
        b.wall("z", W + T / 2.0, N, S, yt, m["brick"],
               gaps=[(z, w, wy0, wy1) for z, w in west_wins], thick=T, bottom=yb)
        for ux, uw in south_wins:
            _win_south(b, m, ux, uw, wy0, wy1, arched=arch_top)
        for uz, uw in west_wins:
            _win_west(b, m, uz, uw, wy0, wy1, arched=arch_top)

    # Engaged brick chimney breast rising up the West side-street wall at z = -5.45 to 15.35 m
    b.box((W - 0.14, (FLOOR2_Y + 15.30) / 2.0, -5.45), (0.32, 15.30 - FLOOR2_Y, 1.36), m["brick_dark"], solid=True)
    b.box((W - 0.14, 15.36, -5.45), (0.44, 0.12, 1.50), m["sandstone"])

    # Brick corner & end pilasters (strictly <= +7.50!)
    b.box((E - 0.28, (FLOOR2_Y + 13.40) / 2.0, S + 0.04), (0.56, 13.40 - FLOOR2_Y, 0.10), m["brick"])
    b.box((W + 0.30, (FLOOR2_Y + 13.40) / 2.0, S + 0.04), (0.60, 13.40 - FLOOR2_Y, 0.12), m["brick"])
    b.box((W - 0.04, (FLOOR2_Y + 13.40) / 2.0, S - 0.30), (0.12, 13.40 - FLOOR2_Y, 0.60), m["brick"])
    b.box((W - 0.04, (FLOOR2_Y + 13.40) / 2.0, N + 0.28), (0.10, 13.40 - FLOOR2_Y, 0.56), m["brick"])

    # --- 6. Wrapping Bracketed Cornice & Stepped SW Corner Attic Crest (FLUSH at E = +7.50!) ---
    CO = 0.56
    # cx = -CO/2, width = WX + CO -> spans -7.50 - CO .. +7.50 (strictly <= +7.50!)
    b.box((-CO / 2.0, PARAPET_Y - 0.20, S + CO / 2.0 - 0.05), (WX + CO, 0.42, CO + 0.14), m["trim"], solid=True)
    b.box((W - CO / 2.0 + 0.05, PARAPET_Y - 0.20, CO / 2.0), (CO + 0.14, 0.42, WZ + CO), m["trim"], solid=True)
    b.box((-0.12, PARAPET_Y - 0.68, S + 0.10), (WX + 0.24, 0.14, 0.24), m["trim"])
    b.box((W - 0.10, PARAPET_Y - 0.68, 0.12), (0.24, 0.14, WZ + 0.24), m["trim"])
    for bx in [-7.10 + 0.95 * k for k in range(16)]:
        if bx + 0.07 <= E:
            b.box((bx, PARAPET_Y - 0.50, S + 0.18), (0.14, 0.32, 0.30), m["trim"])
    for bz in [-14.40 + 1.00 * k for k in range(30)]:
        if abs(bz - (-5.45)) > 0.9:
            b.box((W - 0.18, PARAPET_Y - 0.50, bz), (0.30, 0.32, 0.14), m["trim"])

    # Stepped SW corner attic towerlet crest above corner bay (to 15.56 m)
    b.box((W + 2.05, PARAPET_Y + 0.44, S - 0.17), (4.10, 0.88, 0.42), m["brick"], solid=True)
    b.box((W + 0.17, PARAPET_Y + 0.44, S - 2.05), (0.42, 0.88, 4.10), m["brick"], solid=True)
    b.box((W + 1.25, PARAPET_Y + 1.06, S - 0.17), (2.50, 0.36, 0.44), m["brick"], solid=True)
    b.box((W + 0.17, PARAPET_Y + 1.06, S - 1.25), (0.44, 0.36, 2.50), m["brick"], solid=True)
    b.box((W + 1.28, PARAPET_Y + 1.30, S - 0.15), (2.68, 0.12, 0.54), m["sandstone"])
    b.box((W + 0.15, PARAPET_Y + 1.30, S - 1.28), (0.54, 0.12, 2.68), m["sandstone"])
    b.box((W + 2.08, PARAPET_Y + 0.92, S - 0.15), (4.24, 0.12, 0.50), m["sandstone"])
    b.box((W + 0.15, PARAPET_Y + 0.92, S - 2.08), (0.50, 0.12, 4.24), m["sandstone"])
    # Sandstone coping along remaining street parapets (strictly <= +7.50!)
    b.box((2.05, PARAPET_Y + 0.07, S - 0.15), (10.90, 0.14, 0.42), m["sandstone"])
    b.box((W + 0.15, PARAPET_Y + 0.07, -2.05), (0.42, 0.14, 25.90), m["sandstone"])

    # --- 7. Rear Alley Facade (-Z = -15.00), Walkable Interior & Rooftop Stair Hut ---
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(2.35, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (-2.60, 1.50, 1.25, 2.80), (-5.40, 1.15, 1.40, 2.80)],
           thick=T, bottom=FLOOR_Y)
    for ax, aw, ay, ah in ((-2.60, 1.50, 2.025, 1.55), (-5.40, 1.15, 2.10, 1.40)):
        b.box((ax, ay, N + T / 2.0), (aw, ah, 0.05), m["glass"])
        b.hit((ax, ay, N + T / 2.0), (aw, ah, 0.14))
        b.box((ax, ay - ah / 2.0 - 0.06, N - 0.03), (aw + 0.16, 0.12, 0.12), m["sandstone"])
    b.box((2.35, FLOOR_Y + 2.38, N - 0.02), (1.84, 0.16, 0.12), m["sandstone"])
    b.box((2.35 - 0.72, FLOOR_Y + 1.15, N + T + 0.68), (0.06, 2.26, 1.32), m["door"])
    b.box((2.35, FLOOR_Y / 2.0, N - 0.50), (2.10, FLOOR_Y, 1.00), m["concrete"], solid=True)

    alley_xs = (-4.60, -0.40, 3.90)
    for yb, yt, wy0, wy1 in ((FLOOR2_Y, FLOOR3_Y, 5.30, 7.30), (FLOOR3_Y, ROOF_Y + 0.45, 9.75, 11.75)):
        b.wall("x", N + T / 2.0, W, E, yt, m["brick_dark"],
               gaps=[(x, 1.30, wy0, wy1) for x in alley_xs], thick=T, bottom=yb)
        for ux in alley_xs:
            b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.30, wy1 - wy0, 0.05), m["glass"])
            b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.30, wy1 - wy0, 0.14))
            b.box((ux, wy0 - 0.06, N - 0.03), (1.46, 0.12, 0.10), m["sandstone"])

    # Floor slabs, roof, rooftop stair penthouse, cast-iron interior columns & counter on East wall
    b.box((0.0, FLOOR2_Y - 0.14, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.box((3.60, ROOF_Y + 0.65, -2.20), (2.40, 1.10, 3.60), m["brick_dark"], solid=True)
    b.box((3.60, ROOF_Y + 1.25, -2.20), (2.56, 0.10, 3.76), m["sandstone"])

    for cx in (-2.40, 2.40):
        for cz in (-4.40, 1.60, 7.60):
            b.box((cx, (FLOOR_Y + FLOOR2_Y - 0.28) / 2.0, cz), (0.24, FLOOR2_Y - 0.28 - FLOOR_Y, 0.24), m["iron"], solid=True)
    b.box((5.55, FLOOR_Y + 0.50, 4.20), (0.98, 1.00, 8.60), m["counter"], solid=True)
    for sx in (-3.10, 1.10):
        b.box((sx, FLOOR_Y + 0.80, 4.20), (0.85, 1.60, 4.60), m["shelf"], solid=True)
        b.box((sx, FLOOR_Y + 0.80, -2.00), (0.85, 1.60, 4.60), m["shelf"], solid=True)
    b.wall("x", -8.20, W + T, E - T, FLOOR2_Y - 0.28, m["plaster"],
           gaps=[(2.20, 2.40, FLOOR_Y, FLOOR_Y + 2.44)], thick=0.22, bottom=FLOOR_Y)

    notes = (
        "Three-storey amber-brick and sandstone west-corner commercial block (15.00 x 30.00 m, "
        "flat blank East party wall strictly at +X = +7.50 m, Main Street +Z, side street -X, "
        "cornice 14.20 m, stepped Southwest corner crest 15.56 m). Recessed Southwest corner "
        "vestibule under a rusticated sandstone corner pier with open walk-in double entrance, "
        "asymmetric display windows and upper window bays, engaged West chimney breast, walkable "
        "columned corner shop interior, and open rear alley delivery door. "
        "Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_corner_w", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_corner_w", record["size_m"], shots=(("front", -36, 18), ("back", 144, 18)), middle=bl((0.0, 7.2, 0.0)))


if __name__ == "__main__":
    build()
