"""Three-storey cut-limestone and buff-masonry west-corner building (15.00 x 30.00 m).

West-handed classical corner building for Main Street (+Z front, -X side street, flat blank +X
east party wall strictly at +7.50 m with zero projections and zero coplanar overlap):
- Chamfered 45-degree Southwest corner portal (-X/+Z) between fluted stone corner piers with an
  open walk-in corner entrance and swung-open bronze doors, rising into an eight-sided octagonal
  cut-stone corner tower crowned by a stepped pyramidal verdigris-copper lantern cap (16.45 m).
- Asymmetric South Main Street front (+Z) with two wide ground-floor windows, an east-end upstairs
  lobby door, paired upper windows over the main bays, and a single east upper window.
- Asymmetric West side-street front (-X) with three front display windows, a projecting mid-block
  stone pavilion bay with paired upper windows, and two smaller rear windows.
- Walkable stone-floored corner hall with east oak counter and open rear alley delivery door (-Z).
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
    "stone": "#c9c1b0",
    "stone_light": "#dfd9c9",
    "stone_dark": "#9f9786",
    "masonry_buff": "#c3ad8a",
    "brick_party": "#80796d",
    "granite": "#666460",
    "glass": "#223440",
    "marble": "#dbd4c6",
    "plaster": "#ece7dc",
    "oak": "#68462a",
    "brass": "#c69c3c",
    "copper": "#497366",
    "roof": "#414548",
    "concrete": "#929088",
    "sign_panel": "#f0eadc",
    "trim": "#384440",
    "door": "#4b3420",
}

WX, WZ = 15.00, 30.00
W, E = -WX / 2.0, WX / 2.0      # -7.50 .. +7.50 (East +7.50 is flat blank party wall!)
N, S = -WZ / 2.0, WZ / 2.0      # -15.00 .. +15.00
T = 0.42
FLOOR_Y = 0.08
GF_H = 5.10
TOP_Y = 13.30
PARA_Y = 14.55


def build():
    oc.reset()
    shiny = ("glass", "brass", "copper", "marble")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_corner_b_w")
    b.first = m["stone"]

    # --- 1. Granite Plinth & Walkable Hall Floor (Strictly Flush at +X = +7.50 m!) ---
    CHAM = 3.80
    base_poly = [(W, N), (E, N), (E, S), (W + CHAM, S), (W, S - CHAM)]
    # Inset upper_poly by T from East party wall (+7.50) so there is zero coplanar overlap at x = +7.50!
    upper_poly = [(W, N), (E - T, N), (E - T, S), (W + CHAM, S), (W, S - CHAM)]
    b.slab(base_poly, -0.45, FLOOR_Y, m["granite"], solid=True)
    b.slab([(W + T, N + T), (E - T, N + T), (E - T, S - T), (W + CHAM + 0.1, S - T), (W + T, S - CHAM - 0.1)],
           FLOOR_Y, FLOOR_Y + 0.04, m["marble"])

    # --- 2. Blank Flat East Party Wall (+X = +7.50, ZERO projections past +7.50!) ---
    b.box((E - T / 2.0, (FLOOR_Y + TOP_Y + 0.55) / 2.0, 0.0), (T, TOP_Y + 0.55 - FLOOR_Y, WZ), m["brick_party"], solid=True)
    b.box((E - T - 0.02, (FLOOR_Y + GF_H - 0.16) / 2.0, 0.0), (0.04, GF_H - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 3. Ground-Floor Cut-Limestone Fronts (y = 0.08 .. 5.10 m) ---
    # Asymmetric South (+Z, x = -3.70 .. +7.08): two wide windows (-1.55, +2.35) + east lobby door (+5.75)
    s_gaps = [(-1.55, 2.85, 0.90, 4.05), (2.35, 3.05, 0.90, 4.05), (5.75, 1.32, FLOOR_Y, 3.65)]
    b.wall("x", S - T / 2.0, W + CHAM, E - T, GF_H, m["stone"], gaps=s_gaps, thick=T, bottom=FLOOR_Y)
    for wx, ww in ((-1.55, 2.85), (2.35, 3.05)):
        b.box((wx, 2.475, S - T / 2.0), (ww, 3.15, 0.08), m["glass"])
        b.hit((wx, 2.475, S - T / 2.0), (ww, 3.15, 0.18))
        b.box((wx, 0.81, S + 0.08), (ww + 0.26, 0.18, 0.22), m["stone_light"])
        b.box((wx, 4.16, S + 0.08), (ww + 0.30, 0.24, 0.22), m["stone_light"])
        b.box((wx, 2.475, S - 0.08), (0.08, 3.15, 0.08), m["trim"])
        b.box((wx, 3.25, S - 0.08), (ww, 0.08, 0.08), m["trim"])
    # Shut East-end upstairs lobby door on +Z (x = +5.75)
    b.box((5.75, FLOOR_Y + 1.20, S - 0.18), (1.32, 2.40, 0.10), m["door"], solid=True)
    b.box((5.75, 3.06, S - 0.16), (1.32, 1.08, 0.06), m["glass"])
    b.box((5.75, 2.50, S - 0.10), (1.38, 0.10, 0.14), m["trim"])
    b.box((5.75, 3.78, S + 0.08), (1.60, 0.26, 0.22), m["stone_light"])

    # Asymmetric West Side-Street (+X = -7.50, z = -15.00 .. +11.20):
    # 3 front display windows (+8.50, +4.10, -0.30), projecting pavilion bay (-5.35), 2 smaller rear windows (-10.10, -13.00)
    w_gaps = [
        (8.50, 2.55, 0.90, 4.05),
        (4.10, 2.55, 0.90, 4.05),
        (-0.30, 2.55, 0.90, 4.05),
        (-5.35, 3.10, 0.90, 4.20),
        (-10.10, 1.65, 1.20, 3.85),
        (-13.00, 1.65, 1.20, 3.85),
    ]
    b.wall("z", W + T / 2.0, N, S - CHAM, GF_H, m["stone"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for wz, ww, wy0, wy1 in w_gaps:
        yc, wh = (wy0 + wy1) / 2.0, wy1 - wy0
        b.box((W + T / 2.0, yc, wz), (0.08, wh, ww), m["glass"])
        b.hit((W + T / 2.0, yc, wz), (0.18, wh, ww))
        b.box((W - 0.08, wy0 - 0.09, wz), (0.22, 0.18, ww + 0.26), m["stone_light"])
        b.box((W - 0.08, wy1 + 0.11, wz), (0.22, 0.24, ww + 0.30), m["stone_light"])
        b.box((W + 0.08, yc, wz), (0.08, wh, 0.08), m["trim"])
    # Shallow projecting stone pavilion frame on West side street around z = -5.35
    for pz in (-7.25, -3.45):
        b.box((W - 0.12, (FLOOR_Y + TOP_Y) / 2.0, pz), (0.26, TOP_Y - FLOOR_Y, 0.56), m["stone_light"])

    # --- 4. Chamfered Southwest Corner Portal & Octagonal Corner Tower (-X/+Z) ---
    # Diagonal SW corner portal between (-3.70, +15.00) and (-7.50, +11.20): 5.37 m span!
    for px, pz in ((W + CHAM - 0.36, S - 0.36), (W + 0.36, S - CHAM + 0.36)):
        b.seen.lathe((px, -pz), [(FLOOR_Y, 0.46), (3.35, 0.42), (3.58, 0.54)], 8, m["stone_light"])
        b.hit((px, 1.80, pz), (0.82, 3.45, 0.82))
    # Diagonal carved stone lintel & pediment block spanning SW corner entrance (clear 3.27 m tall!)
    b.beam((W + CHAM, 4.22, S), (W, 4.22, S - CHAM), 0.74, 1.75, m["stone_light"], solid=True)
    b.beam((W + CHAM - 0.45, 5.20, S - 0.15), (W + 0.15, 5.20, S - CHAM + 0.45), 0.52, 0.42, m["stone_light"])
    # Swung-open heavy oak/bronze corner doors folded back inside South and West jambs (>= 2.80 m clear!)
    b.box((W + CHAM + 0.65, FLOOR_Y + 1.40, S - T - 0.08), (1.12, 2.76, 0.09), m["door"])
    b.box((W + T + 0.08, FLOOR_Y + 1.40, S - CHAM - 0.65), (0.09, 2.76, 1.12), m["door"])
    # Chamfered octagonal granite threshold step outside SW corner portal
    b.seen.lathe((W + CHAM - 1.25, -(S - CHAM + 1.25)), [(-0.20, 2.75), (FLOOR_Y, 2.75)], 8, m["granite"])

    # Interior walkable marble hall: L-shaped oak-and-brass counter along East wall + display tables
    b.box((4.95, FLOOR_Y + 0.56, 2.60), (1.10, 1.12, 10.20), m["oak"], solid=True)
    b.box((4.50, FLOOR_Y + 1.34, 2.60), (0.08, 0.46, 9.80), m["brass"])
    for tz in (4.80, -2.20):
        b.box((-0.60, FLOOR_Y + 0.46, tz), (2.20, 0.92, 1.20), m["oak"], solid=True)

    # --- 5. Upper Two Storeys (y = 5.10 .. 13.30 m) + Straight Octagonal SW Tower & Copper Lantern ---
    import math
    b.slab(upper_poly, GF_H, TOP_Y, m["masonry_buff"], solid=True)
    TOW_X, TOW_Z = W + 2.55, S - 2.55
    oct_ring = lambda r: [(TOW_X + r * math.cos(math.radians(22.5 + 45.0 * i)),
                           TOW_Z + r * math.sin(math.radians(22.5 + 45.0 * i))) for i in range(8)]
    b.slab(oct_ring(2.68), GF_H, TOP_Y, m["stone_light"], solid=True)
    b.slab(oct_ring(2.94), TOP_Y, TOP_Y + 0.48, m["stone_light"])
    b.slab(oct_ring(2.74), TOP_Y + 0.48, PARA_Y, m["stone_light"], solid=True)
    # Stepped pyramidal verdigris-copper lantern cap (straight 8-gon, no twist, peak 16.45 m)
    b.seen.lathe((TOW_X, -TOW_Z), [(PARA_Y, 2.56), (15.45, 1.70), (15.85, 1.66), (16.45, 0.08)], 8, m["copper"])
    # Tall corner windows on the flat 45-degree SW face of the octagonal tower
    SW_X, SW_Z = TOW_X - 1.75, TOW_Z + 1.75
    for wy in (7.20, 10.90):
        b.beam((SW_X - 0.56, wy, SW_Z - 0.56), (SW_X + 0.56, wy, SW_Z + 0.56), 0.14, 2.20, m["glass"])
        b.beam((SW_X - 0.64, wy - 1.18, SW_Z - 0.64), (SW_X + 0.64, wy - 1.18, SW_Z + 0.64), 0.24, 0.16, m["stone"])
        b.beam((SW_X - 0.66, wy + 1.18, SW_Z - 0.66), (SW_X + 0.66, wy + 1.18, SW_Z + 0.66), 0.24, 0.20, m["stone"])

    # Asymmetric upper windows on South (+Z) and West (-X)
    s_up_xs = (-2.25, -0.85, 1.65, 3.05, 5.75)
    w_up_zs = (8.50, 4.10, -0.30, -4.55, -6.15, -10.10, -13.00)
    for wy in (7.20, 10.90):
        for ux in s_up_xs:
            b.box((ux, wy, S + 0.06), (1.16, 2.20, 0.14), m["glass"])
            b.box((ux, wy - 1.18, S + 0.12), (1.34, 0.16, 0.22), m["stone_light"])
            b.box((ux, wy + 1.18, S + 0.12), (1.36, 0.18, 0.22), m["stone_light"])
            b.box((ux, wy, S + 0.13), (1.16, 0.06, 0.04), m["trim"])
        for uz in w_up_zs:
            b.box((W - 0.06, wy, uz), (0.14, 2.20, 1.26), m["glass"])
            b.box((W - 0.12, wy - 1.18, uz), (0.22, 0.16, 1.44), m["stone_light"])
            b.box((W - 0.12, wy + 1.18, uz), (0.22, 0.18, 1.46), m["stone_light"])
            b.box((W - 0.13, wy, uz), (0.04, 0.06, 1.26), m["trim"])

    # Tall limestone pilasters framing the asymmetric bays (strictly <= +7.50!)
    for px in (-3.35, 0.40, 4.35, 7.12):
        b.box((px, (GF_H + TOP_Y) / 2.0, S + 0.11), (0.62, TOP_Y - GF_H, 0.22), m["stone_light"])
    for pz in (10.80, 6.30, 1.90, -2.10, -8.35, -11.55, -14.55):
        b.box((W - 0.11, (GF_H + TOP_Y) / 2.0, pz), (0.22, TOP_Y - GF_H, 0.62), m["stone_light"])

    # Roof slab, stone cornice trimmed cleanly into SW octagonal tower & strictly <= E = +7.50!
    b.slab(upper_poly, TOP_Y, TOP_Y + 0.42, m["roof"], solid=True)
    sc_x0, sc_x1 = W + CHAM - 0.45, E - 0.02     # -4.15 .. +7.48 (strictly <= +7.50!)
    b.box(((sc_x0 + sc_x1) / 2.0, TOP_Y + 0.18, S + 0.25), (sc_x1 - sc_x0, 0.52, 0.56), m["stone_light"])
    wc_z0, wc_z1 = N, S - CHAM + 0.45            # -15.00 .. +11.65
    b.box((W - 0.25, TOP_Y + 0.18, (wc_z0 + wc_z1) / 2.0), (0.56, 0.52, wc_z1 - wc_z0), m["stone_light"])
    b.box(((W + CHAM + E - T) / 2.0, PARA_Y - 0.42, S - 0.26), (E - T - (W + CHAM), 0.84, 0.52), m["stone_light"])
    b.box((W + 0.26, PARA_Y - 0.42, (N + S - CHAM) / 2.0), (0.52, 0.84, S - CHAM - N), m["stone_light"])

    # Blank carved entablature sign_panel on both South (+Z) and West (-X) street fronts
    b.box((1.55, 5.16, S + 0.22), (9.80, 0.86, 0.10), m["sign_panel"])
    b.box((W - 0.22, 5.16, 1.80), (0.10, 0.86, 13.80), m["sign_panel"])

    # --- 6. Rear Alley Face (-Z = -15.00): Open Walk-In Delivery Door (1.60 x 2.30 m) ---
    b.wall("x", N + T / 2.0, W, E - T, GF_H, m["stone_dark"],
           gaps=[(1.85, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (-3.10, 1.80, 1.35, 3.20)],
           thick=T, bottom=FLOOR_Y)
    b.box((-3.10, 2.275, N + T / 2.0), (1.80, 1.85, 0.08), m["glass"])
    b.hit((-3.10, 2.275, N + T / 2.0), (1.80, 1.85, 0.18))
    b.box((-3.10, 1.26, N - 0.04), (1.98, 0.16, 0.14), m["stone_light"])
    b.box((1.85 - 0.72, FLOOR_Y + 1.15, N + T + 0.65), (0.06, 2.26, 1.25), m["door"])
    b.box((1.85, FLOOR_Y / 2.0, N - 0.48), (2.10, FLOOR_Y, 0.96), m["concrete"], solid=True)

    for wy in (7.20, 10.90):
        for ax in (-4.20, -0.40, 3.40):
            b.box((ax, wy, N - 0.06), (1.40, 2.00, 0.12), m["glass"])
            b.box((ax, wy - 1.08, N - 0.08), (1.58, 0.14, 0.16), m["stone_light"])

    notes = (
        "Three-storey cut-limestone and buff-masonry west-corner building (15.00 x 30.00 m, "
        "flat blank East party wall strictly at +X = +7.50 m with zero coplanar overlap, Main "
        "Street +Z, side street -X, parapet 14.55 m, octagonal Southwest corner tower and copper "
        "pyramid lantern 16.45 m). Open chamfered Southwest corner entrance (>= 2.80 m clear "
        "between swung-open doors), asymmetric South and West windows with projecting side-street "
        "pavilion bay, walkable marble hall with east oak counter, and open rear alley door. "
        "Roles: trim, door, sign_panel."
    )
    record = oc.export("kit_shopfront_corner_b_w", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_corner_b_w", record["size_m"], shots=(("front", -38, 18), ("back", 142, 18)), middle=bl((0.0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
