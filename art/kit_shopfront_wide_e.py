"""Three-storey 1908 Roman-brick and copper-oriel wide shopfront (12.00 x 30.00 m).

Asymmetric Main Street commercial and upper-hall building with flat blank side party walls at +/-6.00 m:
- West-side recessed walk-in shop entrance flanked by a slim west showcase and two wide centre-east
  display windows divided by an ironspot brick pier, plus a far-east upstairs hall stair doorway.
- Second floor with a projecting verdigris-copper oriel bay window over the west shop entry and
  three flat-headed sash windows across the centre and east.
- Third floor with an asymmetric triple arched hall window group on the east, a paired lower arch
  bay on the west, and a slim stairwell window, topped by a corbelled brick parapet (11.95 m) and
  an off-centre east hall crest rising to 12.52 m.
- Walkable shop interior, rear partition, and open rear alley delivery door.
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
    "brick": "#ba925e",
    "brick_iron": "#573c2c",
    "brick_party": "#876944",
    "stone": "#ccc8be",
    "copper": "#4b7366",
    "glass": "#21323b",
    "transom": "#5d7d78",
    "sign_panel": "#f2ece0",
    "roof": "#3f4347",
    "concrete": "#918f87",
    "floor": "#846445",
    "tile": "#d5cec0",
    "plaster": "#ebe6da",
    "counter": "#5c4028",
    "shelf": "#6e5339",
    "trim": "#2c3834",
    "door": "#4c281e",
}

WX, WZ = 12.00, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.30
FLOOR_Y = 0.08
FLOOR2_Y = 4.25
FLOOR3_Y = 8.05
ROOF_Y = 11.40
PARAPET_Y = 11.95


def build():
    oc.reset()
    shiny = ("glass", "transom", "copper")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_wide_e")
    b.first = m["brick"]

    # Foundation (-0.45 .. +0.08 m) & walkable timber shop floor strictly within +/-6.00 m
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # Flat blank side party walls strictly flush at x = +/-6.00 m
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.30) / 2.0, -0.02), (T, ROOF_Y + 0.30 - FLOOR_Y, WZ - 0.04), m["brick_party"], solid=True)
        b.box((xx, (ROOF_Y + 0.30 + PARAPET_Y) / 2.0, S - 1.54), (T, PARAPET_Y - (ROOF_Y + 0.30), 3.00), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.16) / 2.0, 0.0), (0.03, FLOOR2_Y - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Asymmetric Ground-Floor Storefront (+Z = +15.00) ---
    # Piers: west (-6.00..-5.58), mid-shop (+0.90..+1.34), stair jamb (+4.22..+4.60), east (-5.64..+6.00)
    for px, pw in ((-5.79, 0.42), (1.12, 0.44), (4.41, 0.38), (5.82, 0.36)):
        b.box((px, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (pw, FLOOR2_Y - FLOOR_Y, T), m["brick_iron"], solid=True)
        b.box((px, FLOOR_Y + 0.28, S - 0.12), (pw, 0.56, 0.30), m["stone"])

    # Slim west showcase window (-5.58 .. -4.50, width 1.08 m)
    b.box((-5.04, FLOOR_Y + 0.32, S - 0.15), (1.08, 0.64, 0.24), m["trim"], solid=True)
    b.box((-5.04, 1.88, S - 0.15), (1.08, 2.32, 0.05), m["glass"])
    b.hit((-5.04, 1.88, S - 0.15), (1.08, 2.32, 0.14))
    b.box((-5.04, 3.32, S - 0.15), (1.08, 0.48, 0.05), m["transom"])
    b.box((-5.04, 3.06, S - 0.09), (1.10, 0.09, 0.14), m["trim"])

    # Two asymmetric centre-east display windows: (-2.40 .. +0.90, 3.30 m) & (+1.34 .. +4.22, 2.88 m)
    for wx, ww in ((-0.75, 3.30), (2.78, 2.88)):
        b.box((wx, FLOOR_Y + 0.32, S - 0.15), (ww, 0.64, 0.24), m["trim"], solid=True)
        b.box((wx, 1.88, S - 0.15), (ww, 2.32, 0.05), m["glass"])
        b.hit((wx, 1.88, S - 0.15), (ww, 2.32, 0.14))
        b.box((wx, 3.32, S - 0.15), (ww, 0.48, 0.05), m["transom"])
        b.box((wx, 3.06, S - 0.09), (ww + 0.06, 0.09, 0.14), m["trim"])
    b.box((-0.75, 1.88, S - 0.10), (0.07, 2.34, 0.09), m["trim"])

    # West-of-centre recessed shop vestibule (-4.50 .. -2.40, centre -3.45, depth 1.35 m)
    SHOP_X = -3.45
    VES_Z = S - 1.35
    b.box((SHOP_X, FLOOR_Y + 0.015, (VES_Z + S) / 2.0), (2.06, 0.026, 1.34), m["tile"])
    b.box((SHOP_X, 3.58, (VES_Z + S) / 2.0), (2.10, 0.12, 1.35), m["plaster"])
    for vx in (-4.44, -2.46):
        b.box((vx, FLOOR_Y + 0.32, (VES_Z + S) / 2.0), (0.12, 0.64, 1.32), m["trim"], solid=True)
        b.box((vx, 1.88, (VES_Z + S) / 2.0), (0.05, 2.32, 1.26), m["glass"])
        b.hit((vx, 1.88, (VES_Z + S) / 2.0), (0.12, 2.32, 1.26))
    # Open walk-in 1.86 x 2.40 m double entrance at VES_Z
    b.box((SHOP_X, 3.06, VES_Z), (2.12, 1.16, 0.18), m["trim"], solid=True)
    b.box((SHOP_X, 3.04, VES_Z + 0.06), (1.84, 0.70, 0.05), m["transom"])
    for sgn in (-1, 1):
        b.box((SHOP_X + sgn * 0.88, FLOOR_Y + 1.18, VES_Z - 0.48), (0.06, 2.34, 0.88), m["door"])

    # Far-east upstairs lodge/flats stair door (+4.60 .. +5.64, width 1.04 m, shut)
    STAIR_X = 5.12
    b.box((STAIR_X, FLOOR_Y + 1.14, S - 0.18), (1.04, 2.28, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.94, S - 0.16), (1.04, 0.96, 0.05), m["glass"])
    b.box((STAIR_X, 2.41, S - 0.11), (1.08, 0.10, 0.14), m["trim"])
    b.box((STAIR_X, 3.55, S + 0.02), (1.16, 0.24, 0.20), m["stone"])

    # Storefront lintel, copper-flashed pent ledge, sign board & stone belt course
    b.box((0.0, 3.68, S - 0.04), (WX, 0.20, 0.28), m["trim"], solid=True)
    b.box((-0.68, 4.04, S + 0.05), (9.72, 0.46, 0.08), m["sign_panel"])
    b.box((-0.68, 3.60, S + 0.14), (9.80, 0.08, 0.24), m["copper"])
    b.box((0.0, FLOOR2_Y + 0.10, S + 0.04), (WX, 0.22, 0.26), m["stone"])

    # --- 2. Second Floor: Copper Oriel Bay Window on West + Three Hall Windows + Stair Window ---
    f2_gaps = [
        (-0.35, 1.24, 5.05, 7.15),
        (1.51, 1.24, 5.05, 7.15),
        (3.37, 1.24, 5.05, 7.15),
        (5.12, 0.76, 4.80, 6.45),
    ]
    b.wall("x", S - T / 2.0, W, E, FLOOR3_Y, m["brick"], gaps=f2_gaps, thick=T, bottom=FLOOR2_Y)
    for ux, uw, wy0, wy1 in f2_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.16))
        b.box((ux, wy0 - 0.07, S + 0.05), (uw + 0.16, 0.14, 0.18), m["stone"])
        b.box((ux, wy1 + 0.09, S + 0.04), (uw + 0.18, 0.18, 0.16), m["brick_iron"])
        b.box((ux, yc, S - 0.06), (uw, 0.06, 0.06), m["trim"])

    # Projecting 3-sided verdigris-copper Oriel Bay at x = -3.60 (y = 4.64 .. 7.82, z to S + 0.54)
    OX = -3.60
    oriel_poly = [(OX - 1.18, S - 0.02), (OX + 1.18, S - 0.02), (OX + 0.80, S + 0.54), (OX - 0.80, S + 0.54)]
    b.slab(oriel_poly, 4.92, 5.42, m["copper"], solid=True)
    b.slab([(OX - 0.82, S - 0.02), (OX + 0.82, S - 0.02), (OX + 0.52, S + 0.36), (OX - 0.52, S + 0.36)],
           4.64, 4.92, m["copper"])
    b.slab(oriel_poly, 7.22, 7.46, m["copper"], solid=True)
    b.slab([(OX - 1.24, S - 0.02), (OX + 1.24, S - 0.02), (OX + 0.86, S + 0.58), (OX - 0.86, S + 0.58)],
           7.46, 7.78, m["copper"],
           bottom_y=[7.46, 7.46, 7.46, 7.46], top_y=[7.82, 7.82, 7.56, 7.56])
    # Oriel corner mullions & dark casement glass
    b.box((OX, 6.32, S + 0.50), (1.42, 1.80, 0.06), m["glass"], solid=True)
    for sgn in (-1, 1):
        b.beam((OX + sgn * 0.78, 6.32, S + 0.52), (OX + sgn * 1.14, 6.32, S + 0.01), 0.07, 1.80, m["glass"], solid=True)
        b.box((OX + sgn * 0.78, 6.32, S + 0.52), (0.12, 1.84, 0.12), m["copper"])
        b.box((OX + sgn * 1.14, 6.32, S + 0.04), (0.12, 1.84, 0.12), m["copper"])

    # Ironspot brick belt course at Floor 3
    b.box((0.0, FLOOR3_Y + 0.08, S + 0.04), (WX, 0.18, 0.24), m["brick_iron"])

    # --- 3. Third Floor: Asymmetric Arched Lodge Windows & Stepped East Hall Crest (12.52 m) ---
    # Paired lower arches on west (-4.35, -2.85), tall triple lodge arches on centre-east (-0.25, +1.51, +3.27), stair slit (+5.12)
    f3_gaps = [
        (-4.35, 1.10, 8.80, 10.45),
        (-2.85, 1.10, 8.80, 10.45),
        (-0.25, 1.18, 8.75, 10.80),
        (1.51, 1.18, 8.75, 10.80),
        (3.27, 1.18, 8.75, 10.80),
        (5.12, 0.76, 8.55, 10.15),
    ]
    b.wall("x", S - T / 2.0, W, E, PARAPET_Y, m["brick"], gaps=f3_gaps, thick=T, bottom=FLOOR3_Y)
    for ux, uw, wy0, wy1 in f3_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((ux, yc, S - T / 2.0), (uw, wh, 0.06), m["glass"])
        b.hit((ux, yc, S - T / 2.0), (uw, wh, 0.16))
        b.box((ux, wy0 - 0.07, S + 0.05), (uw + 0.16, 0.14, 0.18), m["stone"])
        b.box((ux, yc + 0.15, S - 0.06), (uw, 0.06, 0.06), m["trim"])
        # Stepped ironspot-brick arch head + stone keystone
        b.box((ux, wy1 + 0.08, S + 0.04), (uw + 0.22, 0.16, 0.16), m["brick_iron"])
        b.box((ux, wy1 + 0.20, S + 0.04), (uw * 0.68, 0.12, 0.16), m["brick_iron"])
        b.box((ux, wy1 + 0.18, S + 0.07), (0.24, 0.26, 0.18), m["stone"])

    # Vertical brick piers framing the asymmetric sections (strictly inside +/-6.00 m)
    for px, pw in ((-5.79, 0.42), (-1.42, 0.42), (4.41, 0.36), (5.82, 0.36)):
        b.box((px, (FLOOR2_Y + 0.22 + 11.55) / 2.0, S + 0.04), (pw, 11.55 - (FLOOR2_Y + 0.22), 0.10), m["brick_iron"])

    # Corbelled brick cornice band & stone coping (11.95 m) + off-centre east hall crest (12.52 m)
    b.box((0.0, 11.58, S + 0.08), (WX, 0.22, 0.28), m["brick_iron"])
    for cx in [-5.60 + 0.56 * k for k in range(21)]:
        b.box((cx, 11.38, S + 0.06), (0.18, 0.20, 0.18), m["brick_iron"])
    b.box((0.0, PARAPET_Y + 0.05, S - 0.04), (WX, 0.10, 0.38), m["stone"])

    HALL_X = 1.51
    b.box((HALL_X, 12.21, S - 0.05), (5.10, 0.42, 0.34), m["brick"], solid=True)
    b.box((HALL_X, 12.47, S - 0.03), (5.24, 0.10, 0.40), m["stone"])
    b.box((HALL_X, 12.21, S + 0.14), (2.60, 0.24, 0.06), m["stone"])

    # --- 4. Walkable Shop Interior, Floor Slabs, Stair Penthouse & Rear Alley Door (-Z) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.28, WZ - 2 * T), m["roof"], solid=True)
    # Asymmetric east rooftop stair bulkhead near +X and rear ventilator
    b.box((4.35, ROOF_Y + 0.52, 2.40), (2.10, 0.96, 3.40), m["brick_party"], solid=True)
    b.box((4.35, ROOF_Y + 1.04, 2.40), (2.24, 0.08, 3.54), m["stone"])

    # Interior sales counter on east side + two display islands + rear partition wall
    b.box((4.45, FLOOR_Y + 0.50, 2.80), (1.05, 1.00, 8.60), m["counter"], solid=True)
    for sz in (5.20, -1.20):
        b.box((-0.60, FLOOR_Y + 0.78, sz), (0.85, 1.56, 4.40), m["shelf"], solid=True)
    b.wall("x", -8.20, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(-2.10, 2.20, FLOOR_Y, FLOOR_Y + 2.42)], thick=0.22, bottom=FLOOR_Y)

    # Rear alley wall (-Z = -15.00): open 1.55 x 2.30 m walk-in doorway + 2nd & 3rd floor windows
    b.wall("x", N + T / 2.0, W, E, FLOOR2_Y, m["brick_party"],
           gaps=[(-2.10, 1.55, FLOOR_Y, FLOOR_Y + 2.30), (2.20, 1.55, 1.25, 2.80), (4.45, 0.95, 1.45, 2.80)],
           thick=T, bottom=FLOOR_Y)
    for ax, aw, ay, ah in ((2.20, 1.55, 2.025, 1.55), (4.45, 0.95, 2.125, 1.35)):
        b.box((ax, ay, N + T / 2.0), (aw, ah, 0.06), m["glass"])
        b.hit((ax, ay, N + T / 2.0), (aw, ah, 0.16))
        b.box((ax, ay - ah / 2.0 - 0.06, N - 0.03), (aw + 0.16, 0.12, 0.12), m["stone"])
    b.box((-2.10 + 0.70, FLOOR_Y + 1.15, N + T + 0.66), (0.06, 2.26, 1.28), m["door"])
    b.box((-2.10, FLOOR_Y / 2.0, N - 0.48), (2.05, FLOOR_Y, 0.96), m["concrete"], solid=True)

    alley_xs = (-3.90, -0.50, 2.90)
    for yb, yt, wy0, wy1 in ((FLOOR2_Y, FLOOR3_Y, 5.10, 6.95), (FLOOR3_Y, ROOF_Y + 0.30, 8.85, 10.60)):
        b.wall("x", N + T / 2.0, W, E, yt, m["brick_party"],
               gaps=[(x, 1.30, wy0, wy1) for x in alley_xs], thick=T, bottom=yb)
        for ux in alley_xs:
            b.box((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.30, wy1 - wy0, 0.06), m["glass"])
            b.hit((ux, (wy0 + wy1) / 2.0, N + T / 2.0), (1.30, wy1 - wy0, 0.16))
            b.box((ux, wy0 - 0.06, N - 0.03), (1.46, 0.12, 0.12), m["stone"])

    notes = (
        "Three-storey 1908 Roman-brick and copper-oriel wide shopfront (12.00 x 30.00 m, "
        "flat blank side party walls at +/-6.00 m, parapet 11.95 m, off-centre east hall crest "
        "12.52 m). West-side recessed walk-in shop entrance, two unequal centre-east display "
        "windows, east upstairs hall stair door, projecting copper second-floor oriel bay window, "
        "asymmetric arched third-floor lodge windows, walkable shop interior, and open rear alley "
        "delivery door. Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_wide_e", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_wide_e", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
