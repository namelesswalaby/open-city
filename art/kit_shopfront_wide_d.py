"""Two-storey 1890s pressed-brick and sandstone wide shopfront (12.00 x 30.00 m).

Asymmetric small-town mercantile front with flat blank side party walls at +/-6.00 m:
- Far-west upstairs stair door under a sandstone lintel, wide two-pane west display window with
  amber transom glass, east-of-centre recessed shop vestibule with open walk-in double doorway
  flanked by cast-iron columns, and an east side display window.
- Second floor with an asymmetric window grouping (slim west stair window, paired twin windows
  sharing a sandstone mullion and hood over the main display, and two single keystoned windows
  to the east), bracketed pressed-metal cornice (8.95 m), and an off-centre west parapet crest
  rising to 9.52 m.
- Walkable shop interior, stockroom partition, and open rear alley delivery doorway.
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
    "brick": "#6d3634",
    "brick_dark": "#522726",
    "sandstone": "#c9b391",
    "sandstone_dark": "#a69172",
    "iron": "#2b3033",
    "glass": "#21323b",
    "transom": "#c4923e",
    "sign_panel": "#f0e8d8",
    "roof": "#414549",
    "concrete": "#918f87",
    "floor": "#7e5e3f",
    "tile": "#cfc6b4",
    "plaster": "#ebe5d8",
    "counter": "#593d26",
    "shelf": "#6c5037",
    "trim": "#263c35",
    "door": "#59251e",
}

WX, WZ = 12.00, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.30
FLOOR_Y = 0.08
FLOOR2_Y = 4.35
ROOF_Y = 8.20
PARAPET_Y = 8.95


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_wide_d")
    b.first = m["brick"]

    # Foundation (-0.45 .. +0.08 m) & walkable wood plank floor strictly within +/-6.00 m
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Flat blank side party walls strictly flush at x = +/-6.00 m
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.35) / 2.0, -0.02), (T, ROOF_Y + 0.35 - FLOOR_Y, WZ - 0.04), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.35 + PARAPET_Y) / 2.0, S - 1.62), (T, PARAPET_Y - (ROOF_Y + 0.35), 3.16), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.16) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Asymmetric 1890s Ground-Floor Mercantile Front (+Z = +15.00) ---
    # West end pier (-6.00..-5.62), stair divider (-4.62..-4.24), east end pier (+5.44..+6.00)
    for px, pw in ((-5.81, 0.38), (-4.43, 0.38), (5.72, 0.56)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
        b.box((px, FLOOR_Y + 0.34, S - 0.12), (pw, 0.68, 0.32), m["sandstone"])
    # Rusticated sandstone quoins on the broader east pier (+5.44..+6.00, strictly <= +6.00)
    for qy in (1.20, 2.05, 2.90):
        b.box((5.73, qy, S + 0.03), (0.54, 0.34, 0.08), m["sandstone"])

    # Cast-iron columns flanking the east-of-centre shop vestibule (x = +0.20 and x = +2.40)
    for ix in (0.20, 2.40):
        b.box((ix, FLOOR_Y + 0.28, S - 0.14), (0.30, 0.56, 0.30), m["sandstone"], solid=True)
        b.box((ix, 2.18, S - 0.14), (0.22, 3.08, 0.22), m["iron"], solid=True)
        b.box((ix, 3.64, S - 0.14), (0.32, 0.16, 0.32), m["iron"])

    # Far-west upstairs stair doorway (-5.62 .. -4.62, width 1.00 m, shut)
    STAIR_X = -5.12
    b.box((STAIR_X, FLOOR_Y + 1.15, S - 0.18), (1.00, 2.30, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.96, S - 0.16), (1.00, 0.96, 0.05), m["transom"])
    b.box((STAIR_X, 2.42, S - 0.11), (1.04, 0.10, 0.14), m["trim"])
    b.box((STAIR_X, 3.56, S + 0.02), (1.16, 0.24, 0.22), m["sandstone"])

    # Wide west-centre display bay (-4.24 .. +0.09, width 4.33 m, split 2.60 + 1.73 m)
    b.box((-2.075, FLOOR_Y + 0.34, S - 0.15), (4.33, 0.68, 0.24), m["trim"], solid=True)
    b.box((-2.075, FLOOR_Y + 0.34, S - 0.02), (4.05, 0.44, 0.04), m["sandstone_dark"])
    b.box((-2.075, 1.92, S - 0.15), (4.33, 2.28, 0.05), m["glass"])
    b.hit((-2.075, 1.92, S - 0.15), (4.33, 2.28, 0.14))
    b.box((-2.075, 3.38, S - 0.15), (4.33, 0.50, 0.05), m["transom"])
    b.box((-2.075, 3.09, S - 0.09), (4.36, 0.10, 0.14), m["trim"])
    b.box((-1.64, 1.92, S - 0.10), (0.09, 2.30, 0.10), m["trim"])

    # East side display window (+2.51 .. +5.44, width 2.93 m)
    b.box((3.975, FLOOR_Y + 0.34, S - 0.15), (2.93, 0.68, 0.24), m["trim"], solid=True)
    b.box((3.975, FLOOR_Y + 0.34, S - 0.02), (2.68, 0.44, 0.04), m["sandstone_dark"])
    b.box((3.975, 1.92, S - 0.15), (2.93, 2.28, 0.05), m["glass"])
    b.hit((3.975, 1.92, S - 0.15), (2.93, 2.28, 0.14))
    b.box((3.975, 3.38, S - 0.15), (2.93, 0.50, 0.05), m["transom"])
    b.box((3.975, 3.09, S - 0.09), (2.96, 0.10, 0.14), m["trim"])

    # East-of-centre recessed shop vestibule (+0.20 .. +2.40, centre +1.30, depth 1.40 m)
    SHOP_X = 1.30
    VES_Z = S - 1.40
    b.box((SHOP_X, FLOOR_Y + 0.015, (VES_Z + S) / 2.0), (2.12, 0.026, 1.38), m["tile"])
    b.box((SHOP_X, 3.64, (VES_Z + S) / 2.0), (2.16, 0.12, 1.40), m["plaster"])
    for vx in (0.26, 2.34):
        b.box((vx, FLOOR_Y + 0.34, (VES_Z + S) / 2.0), (0.12, 0.68, 1.32), m["trim"], solid=True)
        b.box((vx, 1.92, (VES_Z + S) / 2.0), (0.05, 2.28, 1.26), m["glass"])
        b.hit((vx, 1.92, (VES_Z + S) / 2.0), (0.12, 2.28, 1.26))
    # Open walk-in 1.92 x 2.42 m double entrance at VES_Z
    b.box((SHOP_X, 3.10, VES_Z), (2.18, 1.18, 0.18), m["trim"], solid=True)
    b.box((SHOP_X, 3.08, VES_Z + 0.06), (1.88, 0.72, 0.05), m["transom"])
    for sgn in (-1, 1):
        b.box((SHOP_X + sgn * 0.90, FLOOR_Y + 1.20, VES_Z - 0.50), (0.06, 2.38, 0.92), m["door"])

    # Cast-iron lintel, proud sign board over retail bays & rock-faced sandstone belt course
    b.box((0.0, 3.74, S - 0.04), (WX, 0.22, 0.28), m["trim"], solid=True)
    b.box((0.60, 4.10, S + 0.05), (9.80, 0.48, 0.09), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.12, S + 0.05), (WX, 0.26, 0.28), m["sandstone"])

    # --- 2. Asymmetric Second-Floor Windows, Bracketed Cornice & West Pediment Crest ---
    # 1 slim stair window (-5.12), paired twin bay (-2.82, -1.32), entry bay (+1.30), east bay (+3.98)
    upper_gaps = [
        (-5.12, 1.04, 5.15, 7.35),
        (-2.82, 1.22, 5.15, 7.45),
        (-1.32, 1.22, 5.15, 7.45),
        (1.30, 1.40, 5.15, 7.45),
        (3.98, 1.56, 5.15, 7.45),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=upper_gaps, thick=T, bottom=FLOOR2_Y)

    for ux, uw, wy0, wy1 in upper_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.16))
        b.box((ux, wy0 - 0.08, S + 0.06), (uw + 0.20, 0.16, 0.20), m["sandstone"])
        b.box((ux, yc, S - 0.06), (uw, 0.06, 0.06), m["trim"])
        b.box((ux, yc, S - 0.06), (0.06, wh, 0.06), m["trim"])
    # Shared sandstone hood & central colonnette over the paired west-centre twin windows
    b.box((-2.07, 6.30, S + 0.04), (0.28, 2.30, 0.14), m["sandstone"])
    b.box((-2.07, 7.58, S + 0.07), (3.00, 0.26, 0.22), m["sandstone"])
    b.box((-2.07, 7.64, S + 0.10), (0.38, 0.36, 0.24), m["sandstone"])
    # Individual sandstone lintel hoods + keystones over the stair, entry, and east windows
    for ux, uw in ((-5.12, 1.04), (1.30, 1.40), (3.98, 1.56)):
        b.box((ux, 7.56 if ux > -4.0 else 7.46, S + 0.06), (uw + 0.24, 0.22, 0.20), m["sandstone"])
        b.box((ux, 7.62 if ux > -4.0 else 7.52, S + 0.09), (0.28, 0.32, 0.22), m["sandstone"])

    # Brick pilasters framing the asymmetric bays (strictly inside +/-6.00 m)
    for px, pw in ((-5.82, 0.36), (-4.20, 0.34), (-0.10, 0.36), (2.64, 0.36), (5.74, 0.52)):
        b.box((px, (FLOOR2_Y + 0.25 + 8.35) / 2.0, S + 0.04), (pw, 8.35 - (FLOOR2_Y + 0.25), 0.10), m["brick"])

    # Bracketed pressed-metal cornice strictly within +/-6.00 m (y = 8.40 .. 8.95)
    b.box((0.0, 8.74, S + 0.22), (WX, 0.32, 0.52), m["trim"], solid=True)
    b.box((0.0, 8.36, S + 0.10), (WX, 0.14, 0.24), m["trim"])
    for bx in [-5.64 + 0.94 * k for k in range(13)]:
        b.box((bx, 8.54, S + 0.18), (0.14, 0.28, 0.28), m["trim"])
    b.box((0.0, PARAPET_Y + 0.05, S - 0.04), (WX, 0.10, 0.38), m["sandstone"])

    # Off-centre western stepped brick & sandstone parapet crest over the twin-window bay (to 9.52 m)
    CREST_X = -2.07
    b.box((CREST_X, 9.20, S - 0.05), (4.20, 0.44, 0.34), m["brick"], solid=True)
    b.box((CREST_X, 9.47, S - 0.03), (4.36, 0.10, 0.42), m["sandstone"])
    b.box((CREST_X, 9.22, S + 0.14), (2.20, 0.26, 0.06), m["sandstone"])

    # --- 3. Walkable Shop Interior, Floor Slabs, Rooftop Hatch & Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    # Asymmetric east rooftop wooden access bulkhead & west brick chimney
    b.box((3.25, ROOF_Y + 0.48, -3.60), (1.90, 0.86, 2.40), m["brick_dark"], solid=True)
    b.box((3.25, ROOF_Y + 0.95, -3.60), (2.06, 0.10, 2.56), m["roof"])
    b.box((5.15, (ROOF_Y + 9.42) / 2.0, -9.50), (0.72, 9.42 - ROOF_Y, 0.72), m["brick_dark"], solid=True)
    b.box((5.15, 9.46, -9.50), (0.82, 0.08, 0.82), m["sandstone"])

    # Interior apothecary/mercantile counter along west wall + east display shelving + stockroom wall
    b.box((-4.55, FLOOR_Y + 0.52, 2.50), (1.05, 1.04, 8.20), m["counter"], solid=True)
    b.box((-1.90, FLOOR_Y + 0.46, 5.80), (1.80, 0.92, 1.10), m["shelf"], solid=True)
    b.box((4.75, FLOOR_Y + 0.96, 1.40), (0.70, 1.92, 7.60), m["shelf"], solid=True)
    b.wall("x", -8.40, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(-1.40, 2.20, FLOOR_Y, FLOOR_Y + 2.42)], thick=0.22, bottom=FLOOR_Y)

    # Rear alley wall (-Z = -15.00): open 1.55 x 2.30 m walk-in doorway at x = -1.60 + windows
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-1.60, 1.55, FLOOR_Y, FLOOR_Y + 2.30), (2.65, 1.50, 1.25, 2.85), (-4.30, 1.05, 1.40, 2.85)],
           thick=T, bottom=FLOOR_Y)
    for ax, aw, ay, ah in ((2.65, 1.50, 2.05, 1.60), (-4.30, 1.05, 2.125, 1.45)):
        b.box((ax, ay, N + T / 2.0), (aw, ah, 0.06), m["glass"])
        b.hit((ax, ay, N + T / 2.0), (aw, ah, 0.16))
        b.box((ax, ay - ah / 2.0 - 0.06, N - 0.03), (aw + 0.16, 0.12, 0.12), m["sandstone"])
    b.box((-1.60 - 0.70, FLOOR_Y + 1.15, N + T + 0.66), (0.06, 2.26, 1.28), m["door"])
    b.box((-1.60, FLOOR_Y / 2.0, N - 0.48), (2.05, FLOOR_Y, 0.96), m["concrete"], solid=True)

    alley_2f = [(-4.10, 1.25, 5.20, 7.10), (-0.85, 1.35, 5.20, 7.10), (3.15, 1.45, 5.20, 7.10)]
    b.wall("x", N + T / 2.0, W, E, ROOF_Y + 0.35, m["brick_dark"], gaps=alley_2f, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in alley_2f:
        b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.06), m["glass"])
        b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (uw, wy1 - wy0, 0.16))
        b.box((ux, wy0 - 0.06, N - 0.03), (uw + 0.16, 0.12, 0.12), m["sandstone"])

    notes = (
        "Two-storey 1890s pressed-brick and sandstone wide shopfront (12.00 x 30.00 m, "
        "flat blank side party walls at +/-6.00 m, bracketed cornice 8.95 m, off-centre west "
        "parapet crest 9.52 m). West stair doorway, wide west display bay with amber transom, "
        "east-of-centre recessed shop vestibule with open walk-in double entrance and cast-iron "
        "columns, paired twin second-floor bay, walkable shop interior, and open rear alley door. "
        "Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_wide_d", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_wide_d", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.7, 0.0)))


if __name__ == "__main__":
    build()
