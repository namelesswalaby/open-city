"""Midwest Kit: two-storey red-brick corner tavern with recessed corner entrance, limestone
trim, pressed-tin cornice, blade sign, and walkable bar room interior.

Run with:  python3 art/build.py kit_corner_tavern
Writes mods/base/models/kit_corner_tavern.glb and art/data/kit_corner_tavern.json.

A classic American Midwest neighbourhood brick corner tavern (12.0 x 10.0 m footprint, two
full storeys to 7.20 m, bracketed pressed-tin parapet cornice to 8.20 m, corner pediment to
8.85 m):
  * Weathered red-brown Midwest brick with Indiana limestone plinth, belt course, window
    sills, and keystone lintels.
  * Classic recessed south-east (+X, +Z) corner entrance under a cast-iron corner column,
    with a walk-in doorway (1.35 x 2.35 m) plus wide dark-green timber tavern windows and
    amber glass transoms along both street fronts (+Z and +X), shaded by canvas awnings.
  * Corner-mounted vertical tavern blade sign (`lamp_sign` glow faces, no brand lettering).
  * Walkable ground-floor bar room: oak plank floor, long L-shaped dark mahogany bar counter
    with brass foot rail, draft tap towers and bottle backbar, timber booths along the window
    wall, and rear alley service door.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (main street fronts
face +Z and +X, recessed corner entry at +X/+Z). Zero on ground at grade in the centre of
the 12.0 x 10.0 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8d4336",
    "brick_dark": "#692f25",
    "limestone": "#cfc8b8",
    "cornice": "#2c3135",
    "trim": "#234033",
    "trim_cream": "#ebe5d5",
    "awning": "#6e2624",
    "glass": "#223038",
    "transom": "#c98e32",
    "floor": "#66482d",
    "bar_wood": "#4a2c1c",
    "brass": "#c49a3a",
    "bottle": "#3b6b45",
    "roof": "#424649",
    "iron": "#222528",
    "lamp_sign": "#ffe6a6",
    "sign_body": "#1d3b2f",
    "plaster": "#dfd6c3",
}

WX, WZ = 12.0, 10.0                # 12 m along X (-6..+6), 10 m along Z (-5..+5)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.34                           # thick brick bearing walls
FLOOR_Y = 0.16                     # one low limestone step up from sidewalk
FLOOR2_Y = 3.70                    # second floor slab top
ROOF_Y = 7.25                      # flat roof deck
PARAPET_Y = 8.15                   # brick parapet top
CORNER_X0, CORNER_Z0 = E - 2.30, S - 2.30   # recessed ground-floor corner alcove (+3.7..+6, +2.7..+5)


def build():
    oc.reset()
    shiny = ("glass", "transom", "brass", "bottle", "lamp_sign", "cornice")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_corner_tavern")
    b.first = m["brick"]

    # --- Limestone foundation plinth (-0.50 .. +0.16 m) & oak tavern floor ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.10, FLOOR_Y + 0.50, WZ + 0.10), m["limestone"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["floor"])

    # --- Upper-storey helper for tall arched/hooded brick apartment windows ---
    def upper_win(axis, at, out, mid, sill=4.45, head=6.45, width=1.18):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.06), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.07, face + out * 0.04), (width + 0.24, 0.14, 0.14), m["limestone"])
            b.box((mid, head + 0.12, face + out * 0.03), (width + 0.30, 0.24, 0.10), m["limestone"])
            b.box((mid, head + 0.16, face + out * 0.05), (0.24, 0.32, 0.12), m["limestone"])  # keystone
            b.box((mid, yc, face - out * 0.03), (width, 0.06, 0.05), m["trim_cream"])
            b.box((mid, yc, face - out * 0.03), (0.05, h, 0.05), m["trim_cream"])
        else:
            b.box((at, yc, mid), (0.06, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.04, sill - 0.07, mid), (0.14, 0.14, width + 0.24), m["limestone"])
            b.box((face + out * 0.03, head + 0.12, mid), (0.10, 0.24, width + 0.30), m["limestone"])
            b.box((face + out * 0.05, head + 0.16, mid), (0.12, 0.32, 0.24), m["limestone"])
            b.box((face - out * 0.03, yc, mid), (0.05, 0.06, width), m["trim_cream"])
            b.box((face - out * 0.03, yc, mid), (0.05, h, 0.05), m["trim_cream"])

    # --- Ground-floor storefront window bay helper (dark green wood bulkhead + plate glass + amber transom) ---
    def storefront_bay(axis, at, out, mid, width):
        face = at + out * (T / 2 + 0.01)
        # Main clear tavern window (y = 0.95 .. 2.55) + amber transom glass (y = 2.65 .. 3.25)
        if axis == "x":
            b.box((mid, 1.75, at), (width, 1.60, 0.05), m["glass"])
            b.hit((mid, 1.75, at), (width, 1.60, 0.12))
            b.box((mid, 2.95, at), (width, 0.60, 0.05), m["transom"])
            b.hit((mid, 2.95, at), (width, 0.60, 0.12))
            # Dark green painted timber kickplate panel below sill & transom bar
            b.box((mid, 0.55, face), (width + 0.12, 0.78, 0.08), m["trim"])
            b.box((mid, 2.60, face), (width + 0.12, 0.12, 0.09), m["trim"])
            b.box((mid, 3.30, face), (width + 0.18, 0.14, 0.10), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.04), 1.80, face), (0.10, 3.15, 0.10), m["trim"])
            # Sloped canvas storefront awning over the bay
            b.slab(
                [(mid - width / 2 - 0.10, face), (mid + width / 2 + 0.10, face),
                 (mid + width / 2 + 0.10, face + out * 1.15), (mid - width / 2 - 0.10, face + out * 1.15)] if out == 1 else
                [(mid - width / 2 - 0.10, face + out * 1.15), (mid + width / 2 + 0.10, face + out * 1.15),
                 (mid + width / 2 + 0.10, face), (mid - width / 2 - 0.10, face)],
                2.45, 3.18, m["awning"], solid=False,
                bottom_y=[3.04, 3.04, 2.46, 2.46] if out == 1 else [2.46, 2.46, 3.04, 3.04],
                top_y=[3.18, 3.18, 2.60, 2.60] if out == 1 else [2.60, 2.60, 3.18, 3.18],
            )
            # Awning valance drop
            b.box((mid, 2.45, face + out * 1.13), (width + 0.20, 0.24, 0.05), m["awning"])
        else:
            b.box((at, 1.75, mid), (0.05, 1.60, width), m["glass"])
            b.hit((at, 1.75, mid), (0.12, 1.60, width))
            b.box((at, 2.95, mid), (0.05, 0.60, width), m["transom"])
            b.hit((at, 2.95, mid), (0.12, 0.60, width))
            b.box((face, 0.55, mid), (0.08, 0.78, width + 0.12), m["trim"])
            b.box((face, 2.60, mid), (0.09, 0.12, width + 0.12), m["trim"])
            b.box((face, 3.30, mid), (0.10, 0.14, width + 0.18), m["trim"])
            for sgn in (-1, 1):
                b.box((face, 1.80, mid + sgn * (width / 2 + 0.04)), (0.10, 3.15, 0.10), m["trim"])
            b.slab(
                [(face, mid - width / 2 - 0.10), (face + out * 1.15, mid - width / 2 - 0.10),
                 (face + out * 1.15, mid + width / 2 + 0.10), (face, mid + width / 2 + 0.10)],
                2.45, 3.18, m["awning"], solid=False,
                bottom_y=[3.04, 2.46, 2.46, 3.04],
                top_y=[3.18, 2.60, 2.60, 3.18],
            )
            b.box((face + out * 1.13, 2.45, mid), (0.05, 0.24, width + 0.20), m["awning"])

    # --- Ground floor walls (FLOOR_Y .. FLOOR2_Y) with recessed SE corner alcove ---
    # South wall (+Z = +5.0) runs from W (-6.0) to CORNER_X0 (+3.70) with two wide tavern bays
    south_gf_gaps = [(-3.60, 2.70, 0.95, 3.25), (0.60, 2.70, 0.95, 3.25)]
    b.wall("x", S - T / 2, W, CORNER_X0, FLOOR2_Y, m["brick"], gaps=south_gf_gaps, thick=T, bottom=FLOOR_Y)
    storefront_bay("x", S - T / 2, 1, -3.60, 2.70)
    storefront_bay("x", S - T / 2, 1, 0.60, 2.70)

    # East wall (+X = +6.0) runs from N (-5.0) to CORNER_Z0 (+2.70) with two wide tavern bays
    east_gf_gaps = [(-2.60, 2.50, 0.95, 3.25), (0.75, 2.30, 0.95, 3.25)]
    b.wall("z", E - T / 2, N, CORNER_Z0, FLOOR2_Y, m["brick"], gaps=east_gf_gaps, thick=T, bottom=FLOOR_Y)
    storefront_bay("z", E - T / 2, 1, -2.60, 2.50)
    storefront_bay("z", E - T / 2, 1, 0.75, 2.30)

    # Recessed SE corner entrance alcove walls (creating a real sheltered corner porch with cast-iron column!)
    # Open walk-in doorway on the recessed east-facing leg (x = CORNER_X0, z = CORNER_Z0 .. S) — 1.35 x 2.35 m clear!
    b.wall("z", CORNER_X0 - T / 2, CORNER_Z0, S - T, FLOOR2_Y, m["trim"],
           gaps=[(CORNER_Z0 + 1.15, 1.35, FLOOR_Y, FLOOR_Y + 2.35)], thick=T, bottom=FLOOR_Y)
    b.wall("x", CORNER_Z0 - T / 2, CORNER_X0 - T, E - T, FLOOR2_Y, m["trim"],
           gaps=[(CORNER_X0 + 1.15, 1.30, 1.05, 2.55)], thick=T, bottom=FLOOR_Y)
    b.box((CORNER_X0 + 1.15, 1.80, CORNER_Z0 - T / 2), (1.30, 1.50, 0.05), m["glass"])
    b.hit((CORNER_X0 + 1.15, 1.80, CORNER_Z0 - T / 2), (1.30, 1.50, 0.12))
    # Amber transom above the open corner doorway
    b.box((CORNER_X0 - T / 2, FLOOR_Y + 2.72, CORNER_Z0 + 1.15), (0.06, 0.62, 1.35), m["transom"])
    # Cast-iron fluted corner column supporting the overhanging upper brick corner at (E - 0.24, S - 0.24)
    b.seen.lathe((E - 0.24, -(S - 0.24)), [
        (FLOOR_Y, 0.22), (FLOOR_Y + 0.55, 0.20), (FLOOR_Y + 0.62, 0.14),
        (FLOOR2_Y - 0.28, 0.13), (FLOOR2_Y - 0.15, 0.21), (FLOOR2_Y, 0.22),
    ], 10, m["iron"])
    b.solid.lathe((E - 0.24, -(S - 0.24)), [(FLOOR_Y, 0.20), (FLOOR2_Y, 0.20)], 8, b.first)

    # West & North rear alley walls (ground floor): rear service delivery door on North (-Z)
    b.wall("z", W + T / 2, N + T, S - T, FLOOR2_Y, m["brick_dark"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-3.2, 1.10, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y)
    b.box((-3.2, FLOOR_Y + 1.075, N + T / 2), (1.10, 2.15, 0.10), m["iron"], solid=True)
    b.box((-3.2, FLOOR_Y + 2.25, N - 0.02), (1.34, 0.16, 0.10), m["limestone"])

    # --- Second floor full brick box (overhangs cleanly over the SE corner column!) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 0.08, 0.24, WZ - 0.08), m["plaster"], solid=True)
    # Continuous Indiana limestone belt course around all 4 sides at FLOOR2_Y
    b.box((0.0, FLOOR2_Y, 0.0), (WX + 0.14, 0.24, WZ + 0.14), m["limestone"])

    south_uf_xs = (-4.2, -1.4, 1.4, 4.2)
    east_uf_zs = (-3.0, 0.0, 3.0)
    b.wall("x", S - T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(x, 1.18, 4.45, 6.45) for x in south_uf_xs], thick=T, bottom=FLOOR2_Y)
    b.wall("z", E - T / 2, N + T, S - T, PARAPET_Y, m["brick"],
           gaps=[(z, 1.18, 4.45, 6.45) for z in east_uf_zs], thick=T, bottom=FLOOR2_Y)
    b.wall("x", N + T / 2, W, E, PARAPET_Y - 0.45, m["brick_dark"],
           gaps=[(-3.2, 1.05, 4.55, 6.25), (2.4, 1.05, 4.55, 6.25)], thick=T, bottom=FLOOR2_Y)
    b.wall("z", W + T / 2, N + T, S - T, PARAPET_Y - 0.45, m["brick_dark"], thick=T, bottom=FLOOR2_Y)
    for x in south_uf_xs:
        upper_win("x", S - T / 2, 1, x)
    for z in east_uf_zs:
        upper_win("z", E - T / 2, 1, z)
    for x in (-3.2, 2.4):
        upper_win("x", N + T / 2, -1, x, 4.55, 6.25, 1.05)

    # --- Flat roof, bracketed pressed-tin cornice & raised SE corner pediment ---
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    # Deep projecting pressed-tin cornice along South (+Z) and East (+X) street facades
    b.box((0.0, PARAPET_Y - 0.05, S + 0.22), (WX + 0.50, 0.36, 0.48), m["cornice"], solid=True)
    b.box((E + 0.22, PARAPET_Y - 0.05, 0.0), (0.48, 0.36, WZ + 0.50), m["cornice"], solid=True)
    # Corbelled cornice brackets every 1.2 m along both street faces
    for bx in [-5.4 + 1.2 * k for k in range(10)]:
        b.box((bx, PARAPET_Y - 0.36, S + 0.14), (0.14, 0.30, 0.26), m["cornice"])
    for bz in [-4.2 + 1.2 * k for k in range(8)]:
        b.box((E + 0.14, PARAPET_Y - 0.36, bz), (0.26, 0.30, 0.14), m["cornice"])
    # Raised stepped corner pediment crowning the SE corner (+X/+Z)
    b.box((E - 1.35, PARAPET_Y + 0.35, S - 0.15), (2.90, 0.65, 0.42), m["brick"], solid=True)
    b.box((E - 0.15, PARAPET_Y + 0.35, S - 1.35), (0.42, 0.65, 2.90), m["brick"], solid=True)
    b.box((E - 1.35, PARAPET_Y + 0.72, S - 0.10), (3.10, 0.16, 0.56), m["limestone"])
    b.box((E - 0.10, PARAPET_Y + 0.72, S - 1.35), (0.56, 0.16, 3.10), m["limestone"])
    # Brick chimney on the back-west parapet
    b.box((W + 0.9, ROOF_Y + 1.4, -1.8), (0.95, 2.4, 0.95), m["brick_dark"], solid=True)
    b.box((W + 0.9, ROOF_Y + 2.65, -1.8), (1.08, 0.14, 1.08), m["limestone"])

    # --- Corner vertical tavern blade sign projecting off the SE corner (y = 4.2 .. 6.9 m) ---
    # Two horizontal iron brackets + vertical enamel box with glowing blank side faces (`lamp_sign`)
    for sy in (4.65, 6.45):
        b.beam((E - 0.10, sy, S - 0.10), (E + 0.54, sy, S + 0.54), 0.08, 0.08, m["iron"])
    b.box((E + 0.62, 5.55, S + 0.62), (0.28, 2.40, 0.84), m["sign_body"], solid=True)
    for sgn in (-1, 1):
        b.box((E + 0.62 + sgn * 0.15, 5.55, S + 0.62), (0.04, 2.08, 0.64), m["lamp_sign"])
    b.box((E + 0.62, 6.80, S + 0.62), (0.34, 0.12, 0.90), m["brass"])
    b.box((E + 0.62, 4.30, S + 0.62), (0.34, 0.12, 0.90), m["brass"])

    # --- Walkable tavern bar-room interior (L-shaped mahogany bar, taps, backbar, booths) ---
    # Main bar counter along the north-west interior (x = -4.2 .. +1.8, z = -2.2)
    b.box((-1.2, FLOOR_Y + 0.54, -2.20), (6.0, 1.08, 0.72), m["bar_wood"], solid=True)
    b.box((-1.2, FLOOR_Y + 1.11, -2.14), (6.15, 0.08, 0.88), m["bar_wood"])
    b.box((-1.2, FLOOR_Y + 0.16, -1.72), (5.8, 0.05, 0.05), m["brass"])       # brass foot rail
    # L-return wing at west end
    b.box((-4.10, FLOOR_Y + 0.54, -0.80), (0.72, 1.08, 2.40), m["bar_wood"], solid=True)
    # Three brass draft beer tap towers on the counter
    for tx in (-2.6, -1.2, 0.2):
        b.box((tx, FLOOR_Y + 1.38, -2.18), (0.14, 0.48, 0.14), m["brass"])
        b.box((tx, FLOOR_Y + 1.54, -2.06), (0.06, 0.18, 0.14), m["trim_cream"])
    # Backbar cabinet & rows of green glass bottles along the north wall
    b.box((-1.2, FLOOR_Y + 0.50, N + 0.72), (5.8, 1.00, 0.52), m["bar_wood"], solid=True)
    for row_y in (FLOOR_Y + 1.45, FLOOR_Y + 1.95):
        b.box((-1.2, row_y, N + 0.58), (5.6, 0.06, 0.28), m["bar_wood"])
        for k in range(18):
            bx = -3.7 + k * 0.29
            b.box((bx, row_y + 0.16, N + 0.58), (0.08, 0.26, 0.08), m["bottle"])
    # Two timber tavern booth tables tucked along the south storefront windows (clear of corner entry!)
    for bx in (-3.60, 0.60):
        b.box((bx, FLOOR_Y + 0.38, S - 1.35), (1.35, 0.76, 0.85), m["bar_wood"], solid=True)
        for sx in (-0.98, 0.98):
            b.box((bx + sx, FLOOR_Y + 0.48, S - 1.35), (0.48, 0.96, 1.05), m["awning"], solid=True)

    notes = (
        "Midwest kit two-storey red-brick corner tavern (12.0 x 10.0 m, parapet 8.15 m, SE corner "
        "pediment 8.85 m): Indiana limestone plinth, belt course and window hoods, bracketed "
        "pressed-tin cornice, recessed south-east corner entrance with cast-iron column and open "
        "walk-in doorway (1.35 x 2.35 m), wide dark-green timber windows with amber transoms and "
        "canvas awnings along both street fronts, glowing vertical corner blade sign (`lamp_sign`), "
        "rear alley service door, and walkable bar room (L-shaped bar, brass rail, taps, bottle "
        "backbar, window booths). Front faces +Z/+X; zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_corner_tavern", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_corner_tavern", record["size_m"], shots=(("front", 38, 16), ("back", 218, 16)), middle=bl((0.2, 4.1, 0.2)))


if __name__ == "__main__":
    build()
