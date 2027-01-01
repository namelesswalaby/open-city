"""The names over the shops of Eastfield Row, one model a side: Main Street's own signs (art/oxgate_main_signs.py).

Run with:  python art/build.py eastfield_row_signs
What each shop is called and how its sign is painted are SHOPS in tools/make_eastfield_row.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
argv, sys.argv = sys.argv, sys.argv[:1] + ["--", "999"]      # (Main Street's own are not made again)
import oxgate_main_signs as S
sys.argv = argv
import make_eastfield_row as E

# The panels of the fronts Main Street does not use: how far each stands from the wall line, its foot, its width.
S.PANEL.update({"wide_c": (.03, 3.5, 11.0), "wide_d": (.06, 3.62, 11.0), "wide_e": (.06, 3.62, 11.0), "narrow_e": (.06, 3.62, 6.9), "narrow_f": (.08, 3.3, 6.6), "corner_w": (.09, 3.72, 14.0)})
S.FLOORS.update({"wide_c": (6.2,), "wide_d": (6.2,), "wide_e": (6.2, 9.4), "narrow_e": (6.2, 9.4), "narrow_f": (6.0,)})
S.BRICK.update({k: "#6d3428" for k in ("wide_c", "wide_d", "wide_e", "narrow_e", "narrow_f")})
for name, row, turned in E.rows():
    for s in row:
        p = [c.strip() for c in s["sign"].split("|")] + [""] * 5
        S.BY_NAME[s["name"]] = (p[0].split(":")[0], (p[0].split(":") + [None])[1], p[1], p[2], p[3], p[4])
    row = sorted(row, key=lambda s: s["x0"])
    S.signs(name, row, turned, "Eastfield Row", ends=(False, False))
