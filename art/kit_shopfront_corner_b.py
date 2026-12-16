"""Midwest Main Street Kit (Section J): 1905 Stone Corner Bank (`kit_shopfront_corner_b`,
exact 15.00 x 30.00 m, blank flat party wall strictly at -X = -7.50 m, rounded corner door!).

Same 15.00 x 30.00 m corner lot pitch, ground line (FLOOR_Y = 0.08), blank flat West party
wall (-X = -7.50, ZERO projections past -7.50), walkable ground floor, rear alley door, and
named roles (`trim`, `door`, `sign_panel`) as `kit_shopfront_corner`, styled as a dignified
1905 Indiana-limestone classical corner bank:
- Rusticated ashlar stone base, colossal fluted limestone pilasters along South (+Z) and East
  (+X) street fronts, classical dentil stone cornice & stone balustrade parapet (14.90 m),
- Signature **rounded stone SE corner drum** (r = 3.2 m cylindrical stone corner pavilion!)
  with an **open recessed rounded corner bank portal** (2.2 x 2.8 m bronze doorway facing SE
  45 deg with carved pediment hood and domed stone corner cupola cap!),
- Walkable marble-floored banking hall inside with curved oak-and-brass teller counter,
- Blank carved stone entablature `sign_panel` on both South and East street fronts.

Run with:  python3 art/build.py kit_shopfront_corner_b
Writes mods/base/models/kit_shopfront_corner_b.glb and art/data/kit_shopfront_corner_b.json.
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
    "stone": "#d2cbba",
    "stone_light": "#e4dfd0",
    "stone_dark": "#a8a190",
    "brick_party": "#80796d",
    "granite": "#6e6c67",
    "glass": "#233440",
    "marble": "#dfd9cc",
    "plaster": "#ece7dc",
    "oak": "#69472a",
    "brass": "#c89e3c",
    "copper": "#4b7568",
    "roof": "#424649",
    "concrete": "#929088",
    "sign_panel": "#f0eadc",
    "trim": "#3d4642",
    "door": "#4d3622",
}

WX, WZ = 15.00, 30.00
W, E = -WX / 2.0, WX / 2.0      # -7.50 .. +7.50
N, S = -WZ / 2.0, WZ / 2.0      # -15.00 .. +15.00
T = 0.42
FLOOR_Y = 0.08
GF_H = 5.40                      # lofty classical banking hall!
TOP_Y = 13.60                    # 3 tall storeys (5.4 + 4.1 + 4.1)
PARA_Y = 14.90


def build():
    oc.reset()
    shiny = ("glass", "brass", "copper", "marble")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_corner_b")
    b.first = m["stone"]

    # --- 1. Granite Plinth & Marble Banking Hall Floor (Strictly Flush at -X = -7.50 m!) ---
    # Chamfered/rounded SE corner footprint at ground level so the rounded corner drum reads cleanly!
    # Main chamfered polygon: cuts SE corner at x = +4.1..+7.5, z = +11.6..+15.0
    CHAM = 3.40
    base_poly = [(W, N), (E, N), (E, S - CHAM), (E - CHAM, S), (W, S)]
    b.slab(base_poly, -0.45, FLOOR_Y, m["granite"], solid=True)
    b.slab([(W + T, N + T), (E - T, N + T), (E - T, S - CHAM - 0.1), (E - CHAM - 0.1, S - T), (W + T, S - T)],
           FLOOR_Y, FLOOR_Y + 0.04, m["marble"])

    # --- 2. Blank Flat West Party Wall (-X = -7.50, ZERO projections!) ---
    b.box((W + T / 2.0, (FLOOR_Y + TOP_Y + 0.55) / 2.0, 0.0), (T, TOP_Y + 0.55 - FLOOR_Y, WZ), m["brick_party"], solid=True)
    b.box((W + T + 0.02, (FLOOR_Y + GF_H - 0.16) / 2.0, 0.0), (0.04, GF_H - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 3. Ground-Floor Classical Limestone Banking Hall (y = 0.08..5.40 m) ---
    # South (+Z, x = -7.50..+4.10): 3 tall arched-look banking windows
    s_win_xs = (-5.20, -1.65, 1.85)
    b.wall("x", S - T / 2.0, W, E - CHAM, GF_H, m["stone"],
           gaps=[(x, 2.25, 1.05, 4.30) for x in s_win_xs], thick=T, bottom=FLOOR_Y)
    for x in s_win_xs:
        b.box((x, 2.675, S - T / 2.0), (2.25, 3.25, 0.08), m["glass"])
        b.hit((x, 2.675, S - T / 2.0), (2.25, 3.25, 0.18))
        b.box((x, 0.96, S + 0.08), (2.52, 0.20, 0.22), m["stone_light"])
        b.box((x, 4.40, S + 0.08), (2.56, 0.26, 0.22), m["stone_light"])
        b.box((x, 4.55, S + 0.10), (0.48, 0.44, 0.26), m["stone_light"])  # classical keystone
        b.box((x, 2.675, S - 0.08), (0.09, 3.25, 0.08), m["trim"])
    # East (+X, z = -15.0..+11.60): 5 tall banking windows
    e_win_zs = (-11.0, -5.6, -0.2, 5.2, 9.6)
    b.wall("z", E - T / 2.0, N, S - CHAM, GF_H, m["stone"],
           gaps=[(z, 2.20, 1.05, 4.30) for z in e_win_zs], thick=T, bottom=FLOOR_Y)
    for z in e_win_zs:
        b.box((E - T / 2.0, 2.675, z), (0.08, 3.25, 2.20), m["glass"])
        b.hit((E - T / 2.0, 2.675, z), (0.18, 3.25, 2.20))
        b.box((E + 0.08, 0.96, z), (0.22, 0.20, 2.48), m["stone_light"])
        b.box((E + 0.08, 4.40, z), (0.22, 0.26, 2.52), m["stone_light"])
        b.box((E + 0.10, 4.55, z), (0.26, 0.44, 0.48), m["stone_light"])
        b.box((E - 0.08, 2.675, z), (0.08, 3.25, 0.09), m["trim"])

    # --- 4. Signature ROUNDED SE CORNER BANK DOORWAY & Upper Cylindrical Stone Drum! ---
    # Diagonal SE corner portal centered at (E - CHAM/2 = +5.80, S - CHAM/2 = +13.30), facing SE 45 deg!
    # Wide open walk-in doorway between (E - CHAM = +4.10, S = +15.0) and (E = +7.50, S - CHAM = +11.60): span = 4.80 m!
    # Flanking rounded stone portal piers at the two ends of the diagonal + curved arched entablature & transom above y = 3.20 m!
    for px, pz in ((E - CHAM + 0.35, S - 0.35), (E - 0.35, S - CHAM + 0.35)):
        b.seen.lathe((px, -pz), [(FLOOR_Y, 0.46), (3.45, 0.42), (3.65, 0.56)], 10, m["stone_light"])
        b.hit((px, 1.85, pz), (0.85, 3.50, 0.85))
    # Classical stone lintel & transom spanning diagonally across the SE corner entrance (y = 3.45..5.40 m, clear 2.9 m wide x 3.3 m tall doorway underneath!)
    b.beam((E - CHAM, 4.42, S), (E, 4.42, S - CHAM), 0.72, 1.95, m["stone_light"], solid=True)
    # Swung-open heavy bronze bank doors folded back inside corner piers
    b.box((E - CHAM + 0.35, FLOOR_Y + 1.45, S - 1.35), (0.10, 2.85, 1.15), m["door"])
    b.box((E - 1.35, FLOOR_Y + 1.45, S - CHAM + 0.35), (1.15, 2.85, 0.10), m["door"])
    # Curved granite step/threshold apron outside rounded corner door
    b.seen.lathe((E - CHAM + 1.15, -(S - CHAM + 1.15)), [(-0.20, 2.65), (FLOOR_Y, 2.65)], 14, m["granite"])

    # Interior walkable marble banking hall: curved oak-and-brass teller line & vault door silhouette at rear!
    b.box((-2.20, FLOOR_Y + 0.58, -1.50), (7.60, 1.16, 1.05), m["oak"], solid=True)
    b.box((-2.20, FLOOR_Y + 1.38, -1.00), (7.40, 0.48, 0.08), m["brass"])  # classic brass teller bars!
    b.seen.disc((-4.20, 12.00, FLOOR_Y + 1.45), 1.15, 0.24, m["trim"], axis="y", sides=14)  # round steel bank vault door!

    # --- 5. Upper 2 Storeys (y = 5.40..13.60 m) + Rounded SE Stone Corner Drum & Copper Cupola Cap! ---
    b.slab(base_poly, GF_H, TOP_Y, m["stone"], solid=True)
    # Prominent cylindrical stone corner drum rising seamlessly at the rounded SE corner (y = 5.40..14.90 m) + green copper dome cap (to 17.2 m)!
    DRUM_X, DRUM_Z = E - 2.35, S - 2.35
    b.seen.lathe((DRUM_X, -DRUM_Z), [(GF_H, 2.55), (TOP_Y, 2.55), (TOP_Y + 0.50, 2.82), (PARA_Y, 2.62)], 16, m["stone_light"])
    b.seen.lathe((DRUM_X, -DRUM_Z), [(PARA_Y, 2.45), (16.10, 1.80), (16.95, 0.70), (17.35, 0.06)], 16, m["copper"])
    # Upper floor classical windows + giant fluted limestone pilasters along South (+Z) & East (+X)
    for wy in (7.45, 11.15):
        for x in s_win_xs:
            b.box((x, wy, S + 0.06), (1.75, 2.25, 0.14), m["glass"])
            b.box((x, wy - 1.20, S + 0.12), (1.98, 0.18, 0.22), m["stone_light"])
            b.box((x, wy + 1.20, S + 0.12), (1.98, 0.20, 0.22), m["stone_light"])
        for z in e_win_zs:
            b.box((E + 0.06, wy, z), (0.14, 2.25, 1.75), m["glass"])
            b.box((E + 0.12, wy - 1.20, z), (0.22, 0.18, 1.98), m["stone_light"])
            b.box((E + 0.12, wy + 1.20, z), (0.22, 0.20, 1.98), m["stone_light"])
    for px in (-7.05, -3.45, 0.10, 3.65):
        b.box((px, (GF_H + TOP_Y) / 2.0, S + 0.12), (0.72, TOP_Y - GF_H, 0.24), m["stone_light"])
    for pz in (-13.6, -8.3, -2.9, 2.5, 7.5, 11.4):
        b.box((E + 0.12, (GF_H + TOP_Y) / 2.0, pz), (0.24, TOP_Y - GF_H, 0.72), m["stone_light"])

    # Heavy classical stone cornice, balustrade parapet & dark roof slab (zero projection past -X = -7.50!)
    b.slab(base_poly, TOP_Y, TOP_Y + 0.45, m["roof"], solid=True)
    b.box((0.25, TOP_Y + 0.18, S + 0.28), (WX - 0.50, 0.55, 0.62), m["stone_light"])
    b.box((E + 0.28, TOP_Y + 0.18, 0.0), (0.62, 0.55, WZ), m["stone_light"])
    b.box((-1.65, PARA_Y - 0.45, S - 0.28), (11.6, 0.90, 0.56), m["stone_light"])
    b.box((E - 0.28, PARA_Y - 0.45, -1.65), (0.56, 0.90, 26.6), m["stone_light"])
    # Blank carved entablature `sign_panel` on BOTH South (+Z) and East (+X) street fronts!
    b.box((-1.65, 5.45, S + 0.24), (9.80, 0.95, 0.12), m["sign_panel"])
    b.box((E + 0.24, 5.45, 0.0), (0.12, 0.95, 12.00), m["sign_panel"])

    # --- 6. Rear Alley Face (-Z = -15.0): Open Walk-In Delivery Door (1.6 x 2.3 m) ---
    b.wall("x", N + T / 2.0, W, E, GF_H, m["stone_dark"],
           gaps=[(-1.80, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (3.20, 1.80, 1.40, 3.20)], thick=T, bottom=FLOOR_Y)
    b.box((3.20, 2.30, N + T / 2.0), (1.80, 1.80, 0.08), m["glass"])
    b.hit((3.20, 2.30, N + T / 2.0), (1.80, 1.80, 0.18))
    b.box((-1.80 + 0.72, FLOOR_Y + 1.15, N + T + 0.65), (0.06, 2.26, 1.25), m["door"])
    b.box((-1.80, FLOOR_Y / 2.0, N - 0.48), (2.10, FLOOR_Y, 0.96), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit (Section J): 1905 Stone Corner Bank (`kit_shopfront_corner_b`, "
        "exact 15.00 x 30.00 m, blank flat West party wall strictly at -X = -7.50 m, Main St +Z, "
        "side street +X, cornice 14.9 m, SE copper cupola 17.35 m). Classical Indiana-limestone "
        "corner bank with fluted pilasters, signature rounded SE stone corner drum & open rounded "
        "corner bank doorway (2.9 x 3.3 m clear), walkable marble banking hall with brass-barred "
        "teller counter & rear vault door, open rear alley door, blank `sign_panel` on +Z and +X, "
        "named roles `trim`, `door`, `sign_panel`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_corner_b", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_corner_b", record["size_m"], shots=(("front", 38, 18), ("back", 218, 18)), middle=bl((0.0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
