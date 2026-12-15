"""Midwest Kit: six-storey brick industrial mill bay (EXACT 20.00 x 40.00 m repeat along X),
blank flat end walls, tall arched industrial windows, and walkable ground mill floor.

Run with:  python3 art/build.py kit_mill_bay
Writes mods/base/models/kit_mill_bay.glb and art/data/kit_mill_bay.json.

One modular bay of a 1900s Midwest cereal works or flour mill designed to repeat end-to-end:
  * Footprint: EXACT 20.00 m along X (-10.00 .. +10.00, zero projections past +-10.00) by
    40.00 m along Z (-20.00 .. +20.00). Both end walls (-X and +X) are completely blank and flat
    with half-pilasters at +-10.00 that merge into full masonry piers when copies tile flush.
  * Six storeys of industrial red-brown brick (parapet 25.40 m, continuous rooftop clerestory
    monitor ridge 27.40 m) with corbelled brick cornice and limestone belt/coping courses.
  * Four 5.00 m bays on both the South (+Z) and North (-Z) facades with tall multi-pane steel-sash
    arched windows (intact glass, stepped brick arch rings, limestone sills).
  * Walkable concrete ground mill floor with heavy-timber posts, overhead beams, open walk-in
    industrial doorways on both +Z and -Z (2.40 x 2.80 m, swung-in steel `door` leaves), and
    milling hoppers clear of the through-aisle.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4839",
    "brick_dark": "#693428",
    "brick_trim": "#a45744",
    "limestone": "#cfc7b6",
    "concrete": "#929088",
    "floor": "#7a7870",
    "glass": "#23343e",
    "skylight": "#6b8491",
    "steel": "#353c40",
    "iron": "#282c2f",
    "timber": "#6e4e31",
    "door": "#3b4744",
    "roof": "#3d4145",
    "hopper": "#8b9499",
    "dark": "#1b1d1f",
}

WX, WZ = 20.00, 40.00              # EXACT 20.00 m tiling pitch along X!
W, E = -WX / 2, WX / 2             # -10.00 .. +10.00
N, S = -WZ / 2, WZ / 2             # -20.00 .. +20.00
T = 0.44

FLOOR_Y = 0.08
FLOOR_YS = (0.08, 4.40, 8.40, 12.40, 16.40, 20.40, 24.40)   # 6 storeys -> roof at 24.40 m
PARAPET_Y = 25.40


def _arched_window(b, m, x, z_face, sgn, y0, y1, w=2.70, is_ground=False):
    """Tall industrial multi-pane steel-sash arched window (intact panes, stepped brick arch crown)."""
    yc, h = (y0 + y1) / 2, y1 - y0
    z_g = z_face - sgn * (T / 2)
    b.box((x, yc, z_g), (w, h, 0.06), m["glass"])
    if is_ground:
        b.hit((x, yc, z_g), (w, h, 0.14))
    # Limestone sill
    b.box((x, y0 - 0.08, z_face + sgn * 0.06), (w + 0.24, 0.16, 0.18), m["limestone"])
    # Stepped segmental arch brick header + limestone keystone
    b.box((x, y1 + 0.12, z_face + sgn * 0.04), (w + 0.18, 0.24, 0.12), m["brick_trim"])
    b.box((x, y1 + 0.30, z_face + sgn * 0.04), (w * 0.66, 0.18, 0.12), m["brick_trim"])
    b.box((x, y1 + 0.22, z_face + sgn * 0.08), (0.30, 0.42, 0.16), m["limestone"])
    # Industrial steel-sash multi-pane grid (2 vertical + 3 horizontal mullions)
    for mx in (-w * 0.22, w * 0.22):
        b.box((x + mx, yc, z_face - sgn * 0.07), (0.06, h, 0.06), m["steel"])
    for frac in (0.25, 0.50, 0.75):
        b.box((x, y0 + h * frac, z_face - sgn * 0.07), (w, 0.06, 0.06), m["steel"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "hopper")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_mill_bay")
    b.first = m["brick"]

    # --- Concrete foundation slab (-0.45 .. +0.08 m, STRICTLY +-10.00 along X) & mill floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.014, 0.0), (WX - 2 * T, 0.028, WZ - 2 * T), m["floor"])

    # --- Completely Blank Flat End Party Walls (-X = -10.00 & +X = +10.00, ZERO projections!) ---
    for xx in (W + T / 2, E - T / 2):
        b.box((xx, (FLOOR_Y + PARAPET_Y) / 2, 0.0), (T, PARAPET_Y - FLOOR_Y, WZ), m["brick_dark"], solid=True)

    # --- Ground Floor South (+Z) & North (-Z) Walls: Open Walk-In Industrial Doors + 3 Arched Windows ---
    bay_xs = (-7.50, -2.50, 2.50, 7.50)
    # South (+Z): open 2.40 x 2.80 m doorway in bay -2.50; arched windows in other 3 bays
    b.wall("x", S - T / 2, W, E, FLOOR_YS[1], m["brick"],
           gaps=[(-2.50, 2.40, FLOOR_Y, FLOOR_Y + 2.80)] +
                [(x, 2.70, 1.05, 3.65) for x in (-7.50, 2.50, 7.50)],
           thick=T, bottom=FLOOR_Y)
    for ux in (-7.50, 2.50, 7.50):
        _arched_window(b, m, ux, S, 1, 1.05, 3.65, is_ground=True)
    # South doorway lintel, arch & swung-in industrial steel double `door` leaves
    b.box((-2.50, FLOOR_Y + 2.94, S + 0.05), (2.76, 0.28, 0.16), m["limestone"])
    b.box((-2.50, FLOOR_Y + 3.16, S + 0.04), (1.90, 0.18, 0.12), m["brick_trim"])
    for ds in (-1, 1):
        b.box((-2.50 + ds * 1.12, FLOOR_Y + 1.38, S - T - 0.60), (0.07, 2.74, 1.12), m["door"])

    # North (-Z): open 2.40 x 2.80 m yard doorway in bay +2.50; arched windows in other 3 bays
    b.wall("x", N + T / 2, W, E, FLOOR_YS[1], m["brick"],
           gaps=[(2.50, 2.40, FLOOR_Y, FLOOR_Y + 2.80)] +
                [(x, 2.70, 1.05, 3.65) for x in (-7.50, -2.50, 7.50)],
           thick=T, bottom=FLOOR_Y)
    for ux in (-7.50, -2.50, 7.50):
        _arched_window(b, m, ux, N, -1, 1.05, 3.65, is_ground=True)
    b.box((2.50, FLOOR_Y + 2.94, N - 0.05), (2.76, 0.28, 0.16), m["limestone"])
    b.box((2.50, FLOOR_Y + 3.16, N - 0.04), (1.90, 0.18, 0.12), m["brick_trim"])
    for ds in (-1, 1):
        b.box((2.50 + ds * 1.12, FLOOR_Y + 1.38, N + T + 0.60), (0.07, 2.74, 1.12), m["door"])

    # --- Upper Five Mill Storeys (Floors 2-6, y = 4.40 .. 25.40 m): Solid Mass + Deep Recessed Arched Windows ---
    # Closed upper floors mass capped at roof deck (24.40 m) so the dark roof sits tucked inside parapets!
    b.box((0.0, (FLOOR_YS[1] + FLOOR_YS[6]) / 2, 0.0), (WX - 2 * T, FLOOR_YS[6] - FLOOR_YS[1], WZ - 0.56), m["brick"], solid=True)
    # Outer facade skin walls with true window cutouts on Floors 2-6 (both +Z and -Z)
    for sgn, zf in ((-1, N), (1, S)):
        for k in range(1, 6):
            y_bot = FLOOR_YS[k]
            y_top = PARAPET_Y if k == 5 else FLOOR_YS[k + 1]
            wy0 = y_bot + 0.72
            wy1 = y_bot + 3.22
            b.wall("x", zf - sgn * (T / 2), W, E, y_top, m["brick"],
                   gaps=[(x, 2.70, wy0, wy1) for x in bay_xs], thick=T, bottom=y_bot, solid=False)
            for ux in bay_xs:
                _arched_window(b, m, ux, zf, sgn, wy0, wy1, is_ground=False)

        # Full-height brick pilasters: half-pilasters flush at +-10.00 + full pilasters at -5, 0, +5!
        for px, pw in ((W + 0.22, 0.44), (-5.00, 0.88), (0.0, 0.88), (5.00, 0.88), (E - 0.22, 0.44)):
            b.box((px, (FLOOR_Y + PARAPET_Y - 0.55) / 2, zf + sgn * 0.09),
                  (pw, PARAPET_Y - 0.55 - FLOOR_Y, 0.20), m["brick_trim"])
        # Continuous limestone belt courses at floor 2 (4.40) and floor 6 (20.40) — strictly 20.00 m wide!
        for by in (FLOOR_YS[1], FLOOR_YS[5]):
            b.box((0.0, by, zf + sgn * 0.10), (WX, 0.22, 0.24), m["limestone"])
        # Corbelled industrial brick cornice & limestone parapet coping (strictly 20.00 m wide!)
        b.box((0.0, PARAPET_Y - 0.50, zf + sgn * 0.14), (WX, 0.22, 0.30), m["brick_trim"])
        b.box((0.0, PARAPET_Y - 0.22, zf + sgn * 0.26), (WX, 0.34, 0.52), m["brick_trim"])
        b.box((0.0, PARAPET_Y + 0.08, zf + sgn * 0.04), (WX, 0.16, 0.56), m["limestone"])
        # Repeating corbel brick dentils under the cornice (strictly inside +-10.00)
        for k in range(20):
            dx = -9.50 + k * 1.00
            b.box((dx, PARAPET_Y - 0.68, zf + sgn * 0.12), (0.28, 0.24, 0.22), m["brick_trim"])

    # --- Flat Built-Up Roof & Continuous Factory Clerestory Monitor Ridge (strictly 20.00 m wide!) ---
    b.box((0.0, FLOOR_YS[6] + 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    # Continuous rooftop clerestory skylight monitor spanning exact +-10.00 along X
    b.box((0.0, FLOOR_YS[6] + 1.15, 0.0), (WX, 2.00, 8.60), m["brick_dark"], solid=True)
    for sgn in (-1, 1):
        b.box((0.0, FLOOR_YS[6] + 1.25, sgn * 4.32), (WX - 0.40, 1.25, 0.08), m["skylight"])
        for mx in (-7.5, -5.0, -2.5, 0.0, 2.5, 5.0, 7.5):
            b.box((mx, FLOOR_YS[6] + 1.25, sgn * 4.36), (0.14, 1.32, 0.10), m["steel"])
    b.gable((0.0, FLOOR_YS[6] + 2.15, 0.0), (WX, 9.40), 1.35, m["roof"], ridge="x", ends=m["brick_dark"])

    # --- Walkable Ground-Floor Mill Interior: Heavy-Timber Posts, Ceiling Beams & Milling Hoppers ---
    b.box((0.0, FLOOR_YS[1] - 0.18, 0.0), (WX - 2 * T, 0.36, WZ - 2 * T), m["timber"], solid=True)
    # Heavy-timber column grid (clear central N-S through-aisle between x = -4.2 and +4.2!)
    for cx in (-5.0, 5.0):
        for cz in (-13.0, -6.5, 0.0, 6.5, 13.0):
            b.box((cx, (FLOOR_Y + FLOOR_YS[1] - 0.36) / 2, cz), (0.34, FLOOR_YS[1] - 0.36 - FLOOR_Y, 0.34), m["timber"], solid=True)
        b.box((cx, FLOOR_YS[1] - 0.50, 0.0), (0.36, 0.34, WZ - 2 * T), m["timber"])
    # Cylindrical steel grain/cereal milling hoppers tucked neatly along outer side bays (clear of walkway!)
    for hx in (-7.60, 7.60):
        for hz in (-9.50, 0.0, 9.50):
            b.seen.lathe((hx, -hz), [(FLOOR_Y + 0.70, 0.35), (FLOOR_Y + 1.50, 1.15), (FLOOR_Y + 3.40, 1.15)], 12, m["hopper"])
            b.hit((hx, FLOOR_Y + 1.75, hz), (2.20, 3.40, 2.20))
            for lx in (-0.75, 0.75):
                for lz in (-0.75, 0.75):
                    b.box((hx + lx, FLOOR_Y + 0.65, hz + lz), (0.12, 1.30, 0.12), m["iron"])

    notes = (
        "Midwest kit six-storey brick industrial mill bay (EXACT 20.00 m repeat width along X by "
        "40.00 m deep along Z; parapet 25.40 m, clerestory monitor ridge 27.90 m). Both end walls "
        "(-X, +X) completely blank and flat with flush half-pilasters so copies tile seamlessly into "
        "long works buildings. Four 5.00 m bays on South (+Z) and North (-Z) facades with tall intact "
        "multi-pane steel-sash arched windows, limestone sills and keystones, and corbelled brick cornice. "
        "Walkable concrete ground mill floor with heavy-timber posts, steel milling hoppers, and open "
        "walk-in industrial doorways (2.40 x 2.80 m) on both +Z and -Z. Zero on ground. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_mill_bay", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_mill_bay", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 13.0, 0.0)))


if __name__ == "__main__":
    build()
