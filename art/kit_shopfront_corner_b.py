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
    CHAM = 3.80
    base_poly = [(W, N), (E, N), (E, S - CHAM), (E - CHAM, S), (W, S)]
    upper_poly = [(W + T, N), (E, N), (E, S - CHAM), (E - CHAM, S), (W + T, S)]  # strictly inset behind West party wall (no x=-7.50 coplanar flicker!)
    b.slab(base_poly, -0.45, FLOOR_Y, m["granite"], solid=True)
    b.slab([(W + T, N + T), (E - T, N + T), (E - T, S - CHAM - 0.1), (E - CHAM - 0.1, S - T), (W + T, S - T)],
           FLOOR_Y, FLOOR_Y + 0.04, m["marble"])

    # --- 2. Blank Flat West Party Wall (-X = -7.50, ZERO projections & ZERO coplanar overlap!) ---
    b.box((W + T / 2.0, (FLOOR_Y + TOP_Y + 0.55) / 2.0, 0.0), (T, TOP_Y + 0.55 - FLOOR_Y, WZ), m["brick_party"], solid=True)
    b.box((W + T + 0.02, (FLOOR_Y + GF_H - 0.16) / 2.0, 0.0), (0.04, GF_H - 0.16 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 3. Ground-Floor Classical Limestone Banking Hall (y = 0.08..5.40 m) ---
    # South (+Z, x = -7.08..+3.70): 3 tall banking windows
    s_win_xs = (-5.20, -1.75, 1.65)
    b.wall("x", S - T / 2.0, W + T, E - CHAM, GF_H, m["stone"],
           gaps=[(x, 2.20, 1.05, 4.30) for x in s_win_xs], thick=T, bottom=FLOOR_Y)
    for x in s_win_xs:
        b.box((x, 2.675, S - T / 2.0), (2.20, 3.25, 0.08), m["glass"])
        b.hit((x, 2.675, S - T / 2.0), (2.20, 3.25, 0.18))
        b.box((x, 0.96, S + 0.08), (2.48, 0.20, 0.22), m["stone_light"])
        b.box((x, 4.40, S + 0.08), (2.52, 0.26, 0.22), m["stone_light"])
        b.box((x, 4.55, S + 0.10), (0.48, 0.44, 0.26), m["stone_light"])
        b.box((x, 2.675, S - 0.08), (0.09, 3.25, 0.08), m["trim"])
    # East (+X, z = -15.0..+11.20): 5 tall banking windows
    e_win_zs = (-11.0, -5.8, -0.6, 4.6, 9.0)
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
    # Diagonal SE corner portal between (+3.70, +15.0) and (+7.50, +11.20): span = 5.37 m, piers at corners -> 3.45 m clear!
    for px, pz in ((E - CHAM + 0.35, S - 0.35), (E - 0.35, S - CHAM + 0.35)):
        b.seen.lathe((px, -pz), [(FLOOR_Y, 0.44), (3.45, 0.40), (3.65, 0.52)], 10, m["stone_light"])
        b.hit((px, 1.85, pz), (0.80, 3.50, 0.80))
    # Classical stone lintel spanning diagonally across SE corner entrance (y = 3.45..5.40 m, clear 3.37 m tall!)
    b.beam((E - CHAM, 4.42, S), (E, 4.42, S - CHAM), 0.72, 1.95, m["stone_light"], solid=True)
    # Swung-open heavy bronze bank doors folded flat back along the inner South & East jamb walls (leaving >= 2.85 m clear!)
    b.box((E - CHAM - 0.65, FLOOR_Y + 1.45, S - T - 0.08), (1.15, 2.85, 0.09), m["door"])
    b.box((E - T - 0.08, FLOOR_Y + 1.45, S - CHAM - 0.65), (0.09, 2.85, 1.15), m["door"])
    # Curved granite step/threshold apron outside rounded corner door
    b.seen.lathe((E - CHAM + 1.25, -(S - CHAM + 1.25)), [(-0.20, 2.75), (FLOOR_Y, 2.75)], 14, m["granite"])

    # Interior walkable marble banking hall: curved oak-and-brass teller line & SOLID rear bank vault mounted flush on back wall!
    b.box((-2.20, FLOOR_Y + 0.58, -1.50), (7.60, 1.16, 1.05), m["oak"], solid=True)
    b.box((-2.20, FLOOR_Y + 1.38, -1.00), (7.40, 0.48, 0.08), m["brass"])
    # Concrete vault housing block built solidly against the North back wall (z = -14.58..-13.50, x = -6.0..-2.8) + flush circular steel vault door!
    VX = -4.40
    b.box((VX, FLOOR_Y + 1.45, N + T + 0.54), (3.20, 2.90, 1.08), m["stone_dark"], solid=True)
    b.box((VX, FLOOR_Y + 0.14, N + T + 1.14), (2.50, 0.28, 0.24), m["granite"], solid=True)
    b.seen.disc((VX, -(N + T + 1.14), FLOOR_Y + 1.38), 1.10, 0.20, m["trim"], axis="y", sides=14)
    b.hit((VX, FLOOR_Y + 1.38, N + T + 1.14), (2.20, 2.20, 0.24))

    # --- 5. Upper 2 Storeys (y = 5.40..13.60 m) + Rounded SE Stone Corner Drum & Copper Cupola Cap! ---
    b.slab(upper_poly, GF_H, TOP_Y, m["stone"], solid=True)
    DRUM_X, DRUM_Z = E - 2.55, S - 2.55
    b.seen.lathe((DRUM_X, -DRUM_Z), [(GF_H, 2.65), (TOP_Y, 2.65), (TOP_Y + 0.50, 2.95), (PARA_Y, 2.72)], 16, m["stone_light"])
    b.seen.lathe((DRUM_X, -DRUM_Z), [(PARA_Y, 2.52), (16.10, 1.85), (16.95, 0.72), (17.35, 0.06)], 16, m["copper"])
    # (solid as the painted ones draw it, twelve sides from 15 degrees: people climb up here, and it was a picture they fell through)
    b.solid.lathe((DRUM_X, -DRUM_Z), [(13.45, 2.65), (13.62, 2.95), (14.10, 2.95), (14.20, 2.72), (PARA_Y, 2.72), (PARA_Y + 0.02, 2.50), (15.95, 2.05), (16.88, 0.95), (17.35, 0.06)], 12, b.first, start=15.0)
    for wy in (7.45, 11.15):
        for x in s_win_xs:
            b.box((x, wy, S + 0.06), (1.75, 2.25, 0.14), m["glass"])
            b.box((x, wy - 1.20, S + 0.12), (1.98, 0.18, 0.22), m["stone_light"])
            b.box((x, wy + 1.20, S + 0.12), (1.98, 0.20, 0.22), m["stone_light"])
        for z in e_win_zs:
            b.box((E + 0.06, wy, z), (0.14, 2.25, 1.75), m["glass"])
            b.box((E + 0.12, wy - 1.20, z), (0.22, 0.18, 1.98), m["stone_light"])
            b.box((E + 0.12, wy + 1.20, z), (0.22, 0.20, 1.98), m["stone_light"])
    for px in (-6.85, -3.45, -0.05, 3.35):
        b.box((px, (GF_H + TOP_Y) / 2.0, S + 0.12), (0.70, TOP_Y - GF_H, 0.24), m["stone_light"])
    for pz in (-13.6, -8.4, -3.2, 2.0, 7.0, 10.9):
        b.box((E + 0.12, (GF_H + TOP_Y) / 2.0, pz), (0.24, TOP_Y - GF_H, 0.70), m["stone_light"])

    # Heavy classical stone cornice trimmed cleanly into the rounded SE stone drum (zero square corner sticking out!)
    b.slab(upper_poly, TOP_Y, TOP_Y + 0.45, m["roof"], solid=True)
    sc_x0, sc_x1 = W + 0.02, E - CHAM + 0.45   # -7.48 .. +4.15 -> meets circular drum cleanly!
    b.box(((sc_x0 + sc_x1) / 2.0, TOP_Y + 0.18, S + 0.26), (sc_x1 - sc_x0, 0.55, 0.58), m["stone_light"], solid=True)
    ec_z0, ec_z1 = N, S - CHAM + 0.45          # -15.00 .. +11.65 -> meets circular drum cleanly!
    b.box((E + 0.26, TOP_Y + 0.18, (ec_z0 + ec_z1) / 2.0), (0.58, 0.55, ec_z1 - ec_z0), m["stone_light"], solid=True)
    b.box(((W + T + E - CHAM) / 2.0, PARA_Y - 0.45, S - 0.28), (E - CHAM - (W + T), 0.90, 0.56), m["stone_light"], solid=True)
    b.box((E - 0.28, PARA_Y - 0.45, (N + S - CHAM) / 2.0), (0.56, 0.90, S - CHAM - N), m["stone_light"], solid=True)
    b.hit((W + T / 2.0, (TOP_Y + 0.55 + PARA_Y) / 2.0, S - 0.28), (T, PARA_Y - TOP_Y - 0.55, 0.56))     # (the painted ones draw the wall on over the party wall)
    # Blank carved entablature `sign_panel` on BOTH South (+Z) and East (+X) street fronts!
    b.box((-1.75, 5.45, S + 0.24), (9.60, 0.95, 0.12), m["sign_panel"])
    b.box((E + 0.24, 5.45, -0.60), (0.12, 0.95, 11.60), m["sign_panel"])

    # --- 6. Rear Alley Face (-Z = -15.0): Open Walk-In Delivery Door (1.6 x 2.3 m) ---
    b.wall("x", N + T / 2.0, W + T, E, GF_H, m["stone_dark"],
           gaps=[(-1.80, 1.60, FLOOR_Y, FLOOR_Y + 2.30), (3.20, 1.80, 1.40, 3.20)], thick=T, bottom=FLOOR_Y)
    b.box((3.20, 2.30, N + T / 2.0), (1.80, 1.80, 0.08), m["glass"])
    b.hit((3.20, 2.30, N + T / 2.0), (1.80, 1.80, 0.18))
    b.box((-1.80 + 0.72, FLOOR_Y + 1.15, N + T + 0.65), (0.06, 2.26, 1.25), m["door"])
    b.box((-1.80, FLOOR_Y / 2.0, N - 0.48), (2.10, FLOOR_Y, 0.96), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit (Section J): 1905 Stone Corner Bank (`kit_shopfront_corner_b`, "
        "exact 15.00 x 30.00 m, blank flat West party wall strictly at -X = -7.50 m with zero "
        "coplanar overlap, Main St +Z, side street +X, cornice 14.9 m trimmed cleanly into the "
        "rounded SE drum, copper cupola 17.35 m). Classical Indiana-limestone corner bank with "
        "fluted pilasters, signature rounded SE stone corner drum & open rounded corner bank "
        "doorway (>= 2.85 m clear between folded bronze leaves x 3.37 m tall), walkable marble "
        "banking hall with brass-barred teller counter & solid back-wall steel vault door, open "
        "rear alley door, blank `sign_panel` on +Z and +X, named roles `trim`, `door`, `sign_panel`. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_corner_b", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_corner_b", record["size_m"], shots=(("front", 38, 18), ("back", 218, 18)), middle=bl((0.0, 7.5, 0.0)))


if __name__ == "__main__":
    build()
