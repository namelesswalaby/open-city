"""Oxgate Tall Building (Item 552): 1920s Eight-Storey Corner Office Block
(`oxgate_office_block_1920s`, 30.0 x 36.0 m footprint, height 31.6 m, inside a 78 x 40 m downtown
lot; origin at ground centre, main street +Z, side street +X).

Run with:  python3 art/build.py oxgate_office_block_1920s
Writes mods/base/models/oxgate_office_block_1920s.glb and art/data/oxgate_office_block_1920s.json.

Distinct tripartite Chicago-School / 1920s U-plan silhouette:
  * Two-storey rusticated Indiana limestone base (0.04..8.40 m) with tall bronze-framed corner
    shopfronts, blank `sign_panel` lintels, grand arched main office lobby entrance at
    (0.00, 0.04, +18.00) (2.40 x 2.80 m clear opening under bronze marquee), and East corner
    shop doorway at (+15.00, 0.04, +11.00) (1.40 x 2.35 m clear).
  * Six-storey warm buff/red brick office shaft (Floors 3..8, 8.40..28.80 m) carved into a deep
    recessed rear light court (10.0 x 22.0 m, x = -5..+5, z = -18..+4) so it reads cleanly as a
    bold U-plan from above, with paired office windows facing streets and light court.
  * Heavy projecting Beaux-Arts limestone cornice (overhanging 0.95 m with modillion brackets)
    and parapet to 31.6 m. Solid collider: `solid-colonly`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#d6cfc0",
    "limestone_light": "#e7e2d6",
    "limestone_dark": "#bab2a2",
    "brick": "#9e533b",
    "brick_dark": "#7b3d29",
    "glass": "#233440",
    "shade_warm": "#d9d0bc",
    "bronze": "#343734",
    "sign_panel": "#ece6d8",
    "roof": "#3d4146",
    "terrazzo": "#dad4c7",
    "plaster": "#ece7dc",
    "lamp_warm": "#f5e3ba",
    "wood_oak": "#7c5332",
}

W, E = -15.00, 15.00           # 30.00 m wide
N, S = -18.00, 18.00           # 36.00 m deep
CT_W, CT_E = -5.00, 5.00       # 10.00 m wide recessed rear light court
CT_S = 4.00                    # Light court opens North from z = +4.00 to -18.00 (22.0 m deep U!)
T = 0.48

FLOOR_Y = 0.04
BASE_TOP = 8.40                # 2-storey limestone base (4.60 m ground + 3.80 m mezzanine)
STOREY = 3.40                  # 6 upper brick office storeys (Floors 3..8)
SHAFT_FLOORS = [BASE_TOP + k * STOREY for k in range(6)]
CORNICE_Y = BASE_TOP + 6 * STOREY  # 28.80 m
ROOF_Y = 30.20
PARAPET_Y = 31.40


def _paired_win_ns(b, m, x, z_face, sgn, fy, shade=0.0):
    yc = fy + 1.72
    b.box((x, yc, z_face + sgn * 0.02), (2.40, 2.05, 0.06), m["glass"])
    if shade > 0.05:
        sh = 2.00 * shade
        b.box((x, fy + 2.72 - sh / 2.0, z_face - sgn * 0.03), (2.32, sh, 0.04), m["shade_warm"])
    b.box((x, yc, z_face + sgn * 0.05), (0.14, 2.05, 0.06), m["bronze"])
    b.box((x, fy + 0.65, z_face + sgn * 0.07), (2.56, 0.14, 0.16), m["limestone_light"])
    b.box((x, fy + 2.80, z_face + sgn * 0.05), (2.52, 0.16, 0.12), m["limestone"])


def _paired_win_ew(b, m, z, x_face, sgn, fy, shade=0.0):
    yc = fy + 1.72
    b.box((x_face + sgn * 0.02, yc, z), (0.06, 2.05, 2.40), m["glass"])
    if shade > 0.05:
        sh = 2.00 * shade
        b.box((x_face - sgn * 0.03, fy + 2.72 - sh / 2.0, z), (0.04, sh, 2.32), m["shade_warm"])
    b.box((x_face + sgn * 0.05, yc, z), (0.06, 2.05, 0.14), m["bronze"])
    b.box((x_face + sgn * 0.07, fy + 0.65, z), (0.16, 0.14, 2.56), m["limestone_light"])
    b.box((x_face + sgn * 0.05, fy + 2.80, z), (0.12, 0.16, 2.52), m["limestone"])


def build():
    oc.reset()
    shiny = ("glass", "bronze", "terrazzo", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_office_block_1920s")
    b.first = m["limestone"]

    # --- 1. Concrete/Stone Plinth & Walkable Ground-Floor Office Lobby + Corner Shop ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, 0.0), (E - W + 0.20, FLOOR_Y + 0.25, S - N + 0.20), m["limestone_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (E - W - 2 * T, 0.03, S - N - 2 * T), m["terrazzo"])

    # --- 2. Two-Storey Rusticated Limestone Base (0.04..8.40 m) with Corner Shopfronts ---
    # South Main Street (+Z = +18.0): central open 2.40 x 2.80 m lobby entrance + flanking tall shopfronts!
    s_base_gaps = [
        (0.0, 2.40, FLOOR_Y, FLOOR_Y + 2.80),
        (-9.50, 6.20, FLOOR_Y + 0.50, 4.10),
        (9.50, 6.20, FLOOR_Y + 0.50, 4.10),
        (-9.50, 5.40, 5.10, 7.45),
        (0.0, 4.20, 5.10, 7.45),
        (9.50, 5.40, 5.10, 7.45),
    ]
    b.wall("x", S - T / 2.0, W, E, BASE_TOP, m["limestone"], gaps=s_base_gaps, thick=T, bottom=FLOOR_Y)
    # East Side Street (+X = +15.0): open corner shop door at z = +11.0 (1.40 x 2.35 m) + shopfront windows
    e_base_gaps = [
        (11.00, 1.40, FLOOR_Y, FLOOR_Y + 2.35),
        (4.00, 5.60, FLOOR_Y + 0.50, 4.10),
        (-4.50, 5.60, FLOOR_Y + 0.50, 4.10),
        (-12.50, 5.20, FLOOR_Y + 0.50, 4.10),
        (11.00, 4.40, 5.10, 7.45),
        (4.00, 5.00, 5.10, 7.45),
        (-4.50, 5.00, 5.10, 7.45),
        (-12.50, 4.60, 5.10, 7.45),
    ]
    b.wall("z", E - T / 2.0, N + T, S - T, BASE_TOP, m["limestone"], gaps=e_base_gaps, thick=T, bottom=FLOOR_Y)
    # West & North base walls (service/alley faces, solid with upper mezzanine windows)
    b.wall("z", W + T / 2.0, N + T, S - T, BASE_TOP, m["limestone"], thick=T, bottom=FLOOR_Y)
    b.wall("x", N + T / 2.0, W, E, BASE_TOP, m["limestone"], thick=T, bottom=FLOOR_Y)

    # Glaze shopfronts & 2nd-floor mezzanine windows + blank shopfront `sign_panel` lintels!
    for sx in (-9.50, 9.50):
        b.box((sx, 2.32, S - T / 2.0), (6.20, 3.60, 0.06), m["glass"])
        b.hit((sx, 2.32, S - T / 2.0), (6.20, 3.60, 0.16))
        for mx in (-2.0, 2.0):
            b.box((sx + mx, 2.32, S - 0.10), (0.09, 3.60, 0.10), m["bronze"])
        b.box((sx, 4.55, S + 0.06), (5.40, 0.56, 0.08), m["sign_panel"])
        b.box((sx, 6.28, S - T / 2.0), (5.40, 2.35, 0.06), m["glass"])
        b.hit((sx, 6.28, S - T / 2.0), (5.40, 2.35, 0.16))
    b.box((0.0, 6.28, S - T / 2.0), (4.20, 2.35, 0.06), m["glass"])
    b.hit((0.0, 6.28, S - T / 2.0), (4.20, 2.35, 0.16))

    for ez, ww in ((4.00, 5.60), (-4.50, 5.60), (-12.50, 5.20)):
        b.box((E - T / 2.0, 2.32, ez), (0.06, 3.60, ww), m["glass"])
        b.hit((E - T / 2.0, 2.32, ez), (0.16, 3.60, ww))
        b.box((E + 0.06, 4.55, ez), (0.08, 0.56, ww - 0.60), m["sign_panel"])
    for ez, ww in ((11.00, 4.40), (4.00, 5.00), (-4.50, 5.00), (-12.50, 4.60)):
        b.box((E - T / 2.0, 6.28, ez), (0.06, 2.35, ww), m["glass"])
        b.hit((E - T / 2.0, 6.28, ez), (0.16, 2.35, ww))

    # Main Office Lobby Entrance Marquee (+Z = +18.0, x = 0.0) & blank brass-trimmed `sign_panel`
    b.box((0.0, 3.45, S + 1.05), (4.80, 0.42, 2.10), m["bronze"], solid=True)
    b.box((0.0, 3.48, S + 2.12), (3.80, 0.48, 0.08), m["sign_panel"])
    b.box((0.0, 3.22, S + 1.00), (2.60, 0.05, 1.10), m["lamp_warm"])
    # Swung-in double lobby doors & oak concierge desk inside walkable lobby
    for sx in (-1, 1):
        b.box((sx * 1.14, FLOOR_Y + 1.38, S - T - 0.50), (0.07, 2.74, 0.96), m["bronze"])
    b.box((0.0, FLOOR_Y + 0.52, 11.80), (3.80, 1.04, 0.90), m["wood_oak"], solid=True)
    # 2nd-floor ceiling & projecting limestone belt cornice capping the 2-storey base (y = 8.40 m)
    b.box((0.0, 4.55, 0.0), (E - W - 2 * T, 0.24, S - N - 2 * T), m["plaster"], solid=True)
    b.box((0.0, BASE_TOP - 0.10, 0.0), (E - W + 0.72, 0.42, S - N + 0.72), m["limestone_light"], solid=True)
    # Recessed light court floor roof at y = BASE_TOP (tar-and-gravel roof deck inside the U-well!)
    b.box((0.0, BASE_TOP + 0.14, (N + CT_S) / 2.0), (CT_E - CT_W, 0.16, CT_S - N), m["roof"], solid=True)

    # --- 3. Six-Storey Brick Office Shaft in Bold U-Plan (Floors 3..8, y = 8.40..28.80 m) ---
    shaft_h = CORNICE_Y - BASE_TOP  # 20.40 m
    shaft_cy = (BASE_TOP + CORNICE_Y) / 2.0
    # Front bar of the U (x = -15..+15, z = +4..+18)
    b.box((0.0, shaft_cy, (CT_S + S) / 2.0), (E - W, shaft_h, S - CT_S), m["brick"], solid=True)
    # West wing of the U (x = -15..-5, z = -18..+4)
    b.box(((W + CT_W) / 2.0, shaft_cy, (N + CT_S) / 2.0), (CT_W - W, shaft_h, CT_S - N), m["brick"], solid=True)
    # East wing of the U (x = +5..+15, z = -18..+4)
    b.box(((CT_E + E) / 2.0, shaft_cy, (N + CT_S) / 2.0), (E - CT_E, shaft_h, CT_S - N), m["brick"], solid=True)

    # Paired Chicago-School office windows on street faces, rear wing tips, AND inside the recessed light court!
    front_xs = (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0)
    side_zs = (-14.5, -9.2, -3.9, 1.4, 6.7, 12.0, 15.6)
    court_zs = (-14.5, -9.2, -3.9, 0.8)
    for f_i, fy in enumerate(SHAFT_FLOORS):
        for idx, wx in enumerate(front_xs):
            _paired_win_ns(b, m, wx, S, 1, fy, shade=(0.0, 0.35, 0.50, 0.15)[(idx + f_i) % 4])
        for idx, wz in enumerate(side_zs):
            _paired_win_ew(b, m, wz, E, 1, fy, shade=(0.20, 0.0, 0.45, 0.30)[(idx + f_i) % 4])
            _paired_win_ew(b, m, wz, W, -1, fy, shade=(0.30, 0.45, 0.0, 0.20)[(idx + f_i) % 4])
        # Rear wing tips facing North (-Z = -18.0)
        for wx in (-12.0, -7.8, 7.8, 12.0):
            _paired_win_ns(b, m, wx, N, -1, fy, shade=0.25)
        # Interior recessed U light-court windows!
        for wx in (-2.2, 2.2):
            _paired_win_ns(b, m, wx, CT_S, -1, fy, shade=0.30)
        for wz in court_zs:
            _paired_win_ew(b, m, wz, CT_W, 1, fy, shade=0.25)
            _paired_win_ew(b, m, wz, CT_E, -1, fy, shade=0.25)

    # --- 4. Heavy Projecting Beaux-Arts Limestone Cornice (0.95 m overhang) & Parapet following the U! ---
    # Front bar roof, cornice & parapet
    b.box((0.0, CORNICE_Y + 0.45, (CT_S + S) / 2.0), (E - W + 0.50, 0.90, S - CT_S + 0.50), m["limestone"], solid=True)
    b.box((0.0, CORNICE_Y + 1.15, (CT_S + S) / 2.0), (E - W + 1.90, 0.52, S - CT_S + 1.90), m["limestone_light"], solid=True)
    b.box((0.0, PARAPET_Y - 0.50, (CT_S + S) / 2.0), (E - W + 0.30, 0.95, S - CT_S + 0.30), m["limestone"], solid=True)
    b.box((0.0, PARAPET_Y - 0.10, (CT_S + S) / 2.0), (E - W - 0.80, 0.22, S - CT_S - 0.80), m["roof"])
    # West & East U-wings roof, cornice & parapet (preserving the crisp open U-court from above!)
    for wx_c in ((W + CT_W) / 2.0, (CT_E + E) / 2.0):
        ww = 10.00
        wd = CT_S - N
        wcz = (N + CT_S) / 2.0
        b.box((wx_c, CORNICE_Y + 0.45, wcz), (ww + 0.50, 0.90, wd + 0.50), m["limestone"], solid=True)
        b.box((wx_c, CORNICE_Y + 1.15, wcz), (ww + 1.40, 0.52, wd + 1.40), m["limestone_light"], solid=True)
        b.box((wx_c, PARAPET_Y - 0.50, wcz), (ww + 0.30, 0.95, wd + 0.30), m["limestone"], solid=True)
        b.box((wx_c, PARAPET_Y - 0.10, wcz), (ww - 0.80, 0.22, wd - 0.80), m["roof"])

    # Classic cornice modillion brackets along main street (+Z) & side street (+X)
    for bx in range(-14, 15, 2):
        b.box((float(bx), CORNICE_Y + 0.72, S + 0.58), (0.34, 0.42, 0.62), m["limestone_light"])
    for bz in range(-16, 17, 2):
        b.box((E + 0.58, CORNICE_Y + 0.72, float(bz)), (0.62, 0.42, 0.34), m["limestone_light"])

    # Modest brick elevator penthouse tucked on the West U-wing roof
    b.box((-10.0, PARAPET_Y + 1.40, 10.0), (5.60, 2.80, 6.40), m["brick_dark"], solid=True)
    b.box((-10.0, PARAPET_Y + 2.85, 10.0), (5.90, 0.22, 6.70), m["limestone"], solid=True)

    notes = (
        "Oxgate Tall Building (Item 552): 1920s Eight-Storey Corner Office Block "
        "(`oxgate_office_block_1920s`, 30.0 x 36.0 m footprint, cornice 31.4 m, penthouse 34.3 m, "
        "inside a 78 x 40 m downtown corner lot; origin at ground centre, main street +Z, side street "
        "+X). Tripartite Beaux-Arts U-plan: two-storey Indiana limestone base (0.04..8.40 m) with "
        "tall corner shopfronts, blank `sign_panel` lintels, main office lobby door at "
        "(0.00, 0.04, +18.00) (2.40 x 2.80 m clear under bronze marquee) and East shop door at "
        "(+15.00, 0.04, +11.00) (1.40 x 2.35 m clear); six-storey brick office shaft carved into a "
        "10 x 22 m recessed rear light court (reads clearly as a U from above); heavy bracketed "
        "limestone cornice overhanging 0.95 m. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_office_block_1920s", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_office_block_1920s", record["size_m"], shots=(("front", 38, 22), ("back", 218, 28)), middle=bl((0.0, 15.5, 0.0)))


if __name__ == "__main__":
    build()
