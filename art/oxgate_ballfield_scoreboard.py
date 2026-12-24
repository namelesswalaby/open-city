"""Oxgate municipal ballfield post-mounted outfield scoreboard and booster clock (oxgate_ballfield_scoreboard).

Asymmetrical small-town American outfield steel scoreboard (~6.1 x 1.5 m, 5.52 m tall, +Z diamond front):
  * Forest-green enameled steel scoreboard cabinet elevated on two heavy steel legs and concrete pier
    footings, displaying a nine-inning plus R-H-E dark recessed score grid, warm amber score lamps,
    team name sign_panel strips, and BALL / STRIKE / OUT indicator lenses.
  * Asymmetrical top sponsor header sign_panel on the west-center, paired on the upper east (+X)
    corner with a taller round booster-club field clock and a side-mounted PA horn speaker.
  * Rear galvanized channel girts, an off-center west steel maintenance ladder, rear electrical
    disconnect box with conduit drop, and a low number-tile storage locker.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "board_green": "#1e4a35",
    "trim_gold": "#dfa62c",
    "trim_cream": "#efe9d8",
    "window_dark": "#1c2024",
    "lamp_amber": "#ffcf54",
    "lamp_red": "#d93829",
    "lamp_green": "#38b862",
    "steel_galv": "#8e97a0",
    "steel_dark": "#2d3238",
    "concrete": "#9a968e",
    "clock_face": "#f7f4eb",
    "sign_panel": "#f3efe2",
}


def build():
    oc.reset()
    shiny = ("lamp_amber", "lamp_red", "lamp_green", "trim_gold", "steel_galv", "clock_face")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.84) for k, v in COLOURS.items()}
    b = Build("oxgate_ballfield_scoreboard")
    b.first = m["board_green"]

    # Two asymmetric main steel support columns: west at x = -2.05 (to y = 5.05), taller east at x = +1.95 (to y = 5.35)
    for lx, top_h in ((-2.05, 5.05), (1.95, 5.35)):
        # Sunken & raised concrete pier footing (-0.32 .. +0.34 m)
        b.box((lx, 0.01, -0.18), (0.58, 0.66, 0.58), m["concrete"], solid=True)
        b.box((lx, 0.36, -0.18), (0.44, 0.06, 0.44), m["steel_dark"])
        # Heavy steel H-column mast
        b.box((lx, (0.34 + top_h) * 0.5, -0.18), (0.18, top_h - 0.34, 0.18), m["steel_dark"], solid=True)
        # Rear angled wind-brace strut down to rear concrete anchor pad
        b.box((lx, -0.14, -1.12), (0.38, 0.36, 0.38), m["concrete"], solid=True)
        b.beam((lx, 0.04, -1.12), (lx, 2.35, -0.22), 0.09, 0.09, m["steel_galv"], solid=True)

    # --- 1. Main Scoreboard Cabinet (x = -2.85 .. +2.55, y = 2.10 .. 4.34, z = -0.06 .. +0.20) ---
    cx, cw = -0.15, 5.40
    cy, ch = 3.22, 2.24
    cz = 0.07
    b.box((cx, cy, cz), (cw, ch, 0.24), m["board_green"], solid=True)
    # Gold & cream perimeter border frame proud of front face (+Z at z = +0.19)
    fz = 0.20
    b.box((cx, 4.31, fz), (cw + 0.08, 0.08, 0.06), m["trim_gold"])
    b.box((cx, 2.13, fz), (cw + 0.08, 0.08, 0.06), m["trim_gold"])
    b.box((-2.85, cy, fz), (0.08, ch + 0.04, 0.06), m["trim_gold"])
    b.box((2.55, cy, fz), (0.08, ch + 0.04, 0.06), m["trim_gold"])
    b.box((cx, 2.86, fz), (cw - 0.12, 0.05, 0.04), m["trim_cream"])

    # Guest & Home blank team-name sign_panel strips on the left (-2.68 .. -1.72)
    for ry in (3.82, 3.28):
        b.box((-2.20, ry, fz + 0.01), (0.94, 0.36, 0.03), m["sign_panel"])

    # 9 Inning digit windows + R / H / E digit windows across x = -1.52 .. +2.34
    for col in range(12):
        wx = -1.48 + col * 0.31 + (0.14 if col >= 9 else 0.0)
        # Small cream column header bar (innings 1..9 and R H E)
        b.box((wx, 4.12, fz + 0.01), (0.18, 0.09, 0.02), m["trim_cream"] if col < 9 else m["trim_gold"])
        for row_i, ry in enumerate((3.82, 3.28)):
            b.box((wx, ry, fz + 0.01), (0.24, 0.38, 0.03), m["window_dark"])
            # Lit amber digit bars in early innings & totals so the board looks alive and asymmetrical!
            if col < 5 or col >= 9:
                bar_w = 0.08 if (col + row_i) % 2 == 0 else 0.13
                b.box((wx, ry, fz + 0.03), (bar_w, 0.22, 0.015), m["lamp_amber"])

    # Bottom row (y = 2.48): BALL (3 green lenses), STRIKE (2 red lenses), OUT (2 red lenses) + AT BAT box
    for idx, lx_b in enumerate((-2.35, -2.07, -1.79)):
        l_mat = m["lamp_green"] if idx < 2 else m["window_dark"]
        b.seen.disc(bl((lx_b, 2.48, fz + 0.02)), 0.09, 0.04, l_mat, axis="y", sides=10)
    for idx, lx_s in enumerate((-0.85, -0.57)):
        l_mat = m["lamp_red"] if idx < 1 else m["window_dark"]
        b.seen.disc(bl((lx_s, 2.48, fz + 0.02)), 0.09, 0.04, l_mat, axis="y", sides=10)
    for idx, lx_o in enumerate((0.35, 0.63)):
        l_mat = m["lamp_red"] if idx < 1 else m["window_dark"]
        b.seen.disc(bl((lx_o, 2.48, fz + 0.02)), 0.09, 0.04, l_mat, axis="y", sides=10)
    # AT BAT two-digit window on bottom right
    b.box((1.78, 2.48, fz + 0.01), (0.58, 0.38, 0.03), m["window_dark"])
    b.box((1.78, 2.48, fz + 0.03), (0.28, 0.22, 0.015), m["lamp_amber"])

    # --- 2. Asymmetrical Top Sponsor Panel (West-Center) & Round Booster Clock + PA Horn (East) ---
    # West-center sponsor header cabinet (x = -2.85 .. +1.25, y = 4.42 .. 5.14)
    b.box((-0.80, 4.78, cz), (4.10, 0.70, 0.22), m["board_green"], solid=True)
    b.box((-0.80, 4.78, cz), (4.18, 0.76, 0.16), m["trim_gold"])
    b.box((-0.80, 4.78, fz + 0.01), (3.90, 0.52, 0.03), m["sign_panel"])

    # Round booster-club clock housing rising higher on upper East (+X: x = +1.95, y = 4.92, r = 0.58 m)
    b.seen.disc(bl((1.95, 4.92, cz)), 0.60, 0.24, m["trim_gold"], axis="y", sides=14)
    b.seen.disc(bl((1.95, 4.92, fz + 0.01)), 0.51, 0.04, m["clock_face"], axis="y", sides=14)
    b.box((1.95, 4.92, cz), (0.82, 0.82, 0.22), m["board_green"], solid=True, seen=False)
    # Asymmetric clock hands (quarter past four — afternoon ballgame!)
    b.beam((1.95, 4.92, fz + 0.04), (2.34, 4.92, fz + 0.04), 0.045, 0.02, m["window_dark"])
    b.beam((1.95, 4.92, fz + 0.045), (2.18, 4.72, fz + 0.045), 0.055, 0.02, m["lamp_red"])

    # Side-mounted PA megaphone horn speaker clamped off the east edge, aimed forward (+Z) toward the diamond
    b.beam((2.55, 3.75, 0.04), (2.86, 3.75, 0.14), 0.07, 0.07, m["steel_dark"])
    b.seen.disc(bl((2.88, 3.75, 0.16)), 0.10, 0.14, m["steel_dark"], axis="y", sides=10)
    b.seen.disc(bl((2.88, 3.75, 0.28)), 0.17, 0.12, m["steel_galv"], axis="y", sides=10)
    b.seen.disc(bl((2.88, 3.75, 0.38)), 0.25, 0.10, m["steel_galv"], axis="y", sides=10, cap=m["window_dark"])

    # --- 3. Rear Structural Girts, Off-Center West Maintenance Ladder & Electrical Box ---
    for gy in (2.32, 3.22, 4.14, 4.78):
        w_girt = 4.24 if gy > 4.4 else 5.20
        gx_c = -0.75 if gy > 4.4 else -0.15
        b.box((gx_c, gy, -0.10), (w_girt, 0.10, 0.10), m["steel_galv"])

    # Off-center steel maintenance rung ladder up the west leg (-Z at z = -0.36, x = -2.35 .. -1.85)
    for rx in (-2.34, -1.86):
        b.box((rx, 2.42, -0.36), (0.05, 4.20, 0.05), m["steel_galv"], solid=True)
    for step_k in range(12):
        ry_s = 0.55 + step_k * 0.34
        b.box((-2.10, ry_s, -0.36), (0.46, 0.035, 0.035), m["steel_galv"])

    # Rear electrical disconnect cabinet & conduit on the east mast + spare number/tool box on west mast
    b.box((1.95, 1.52, -0.33), (0.38, 0.52, 0.18), m["steel_galv"], solid=True)
    b.box((1.95, 0.85, -0.30), (0.06, 0.90, 0.06), m["steel_dark"])
    b.box((-1.55, 1.18, -0.20), (0.76, 0.56, 0.34), m["board_green"], solid=True)

    notes = (
        "Oxgate municipal ballfield post-mounted outfield scoreboard (oxgate_ballfield_scoreboard, "
        "asymmetrical 6.0 x 1.5 m footprint, 5.52 m tall, +Z diamond front): elevated forest-green "
        "enameled steel scoreboard with gold trim, nine-inning plus R-H-E digit windows with warm amber "
        "lamps, team sign_panel strips, and BALL/STRIKE/OUT indicator lenses, crowned by an off-center "
        "west blank sponsor sign_panel, a taller upper-east round booster clock, a side PA horn speaker, "
        "and a rear west steel maintenance ladder and electrical disconnect box. Solid collider: "
        "solid-colonly."
    )
    record = oc.export("oxgate_ballfield_scoreboard", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_ballfield_scoreboard", record["size_m"])
    return record


if __name__ == "__main__":
    build()
