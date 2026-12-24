"""Back-Alley Yard Kit: Shabby One-Car Detached Alley Garage (`kit_alley_garage_1`, 3.60 x 6.50 m,
lifting overhead door to +Z, East side door, gable roof; game-painted kit house roles `siding`,
`siding_line`, `roof`, `trim`, `door`, slightly shabbier back-alley finish, <= 400 tris).

Run with:  python3 art/build.py kit_alley_garage_1
Writes mods/base/models/kit_alley_garage_1.glb and art/data/kit_alley_garage_1.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Game-painted kit house roles (slightly weathered/shabbier default tints)
    "siding": "#cfc8b6",
    "siding_line": "#b2aa96",
    "roof": "#494b4d",
    "trim": "#e2ddd0",
    "door": "#c8c2b2",
    # Fixed-colour weathered materials
    "concrete": "#8e8c84",
    "roof_patch": "#35373a",
    "wood_patch": "#7c654d",
    "glass": "#28353c",
}

WX, WZ = 3.60, 6.50
W, E = -WX / 2.0, WX / 2.0     # -1.80 .. +1.80
N, S = -WZ / 2.0, WZ / 2.0     # -3.25 .. +3.25
FLOOR_Y = 0.05
EAVE_Y = 2.55
RIDGE_Y = 3.72


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "glass" else 0.92) for role, c in COLOURS.items()}
    b = Build("kit_alley_garage_1")
    b.first = m["siding"]

    # Weathered concrete slab (-0.20..+0.05 m) & main closed garage shell (0.05..2.55 m)
    b.box((0.0, (FLOOR_Y - 0.20) / 2.0, 0.0), (WX + 0.14, FLOOR_Y + 0.20, WZ + 0.14), m["concrete"])
    b.box((0.0, (FLOOR_Y + EAVE_Y) / 2.0, 0.0), (WX, EAVE_Y - FLOOR_Y, WZ), m["siding"])

    # Flush triangular front (+Z) & rear (-Z) gable ends (using exact 4-vert plates -> tiny tri count!)
    for gz, sgn in ((S, 1), (N, -1)):
        # Front/back triangular gable plate directly on Z plane
        v0 = b.seen._v(*bl((W, EAVE_Y, gz)))
        v1 = b.seen._v(*bl((E, EAVE_Y, gz)))
        v2 = b.seen._v(*bl((0.0, RIDGE_Y, gz)))
        verts = (v0, v1, v2) if sgn == 1 else (v1, v0, v2)
        f = b.seen.bm.faces.new(verts)
        f.material_index = b.seen._slot(m["siding"])
        f.smooth = False

    # Two pitched gable roof planes overhanging 0.24 m + ridge cap + proud tar-shingle repair patch
    run_x = WX / 2.0 + 0.24
    y_top, y_bot = RIDGE_Y + 0.06, EAVE_Y - 0.12
    for sx in (-1, 1):
        b.beam((0.0, y_top, 0.0), (sx * run_x, y_bot, 0.0), WZ + 0.48, 0.14, m["roof"])
    b.box((0.0, RIDGE_Y + 0.12, 0.0), (0.16, 0.09, WZ + 0.50), m["roof"])          # its solid: below, with the slopes
    # Shabby back-alley detail: asphalt repair patch sitting cleanly proud ON TOP of West roof slope
    slope_len = (run_x ** 2 + (y_top - y_bot) ** 2) ** 0.5
    nx, ny = -(y_top - y_bot) / slope_len, run_x / slope_len  # outward unit normal of West slope
    off = 0.07 + 0.025  # half roof thick (0.07) + half patch thick (0.02) + 5 mm proud
    def _west_pt(t):
        return (-t * run_x + nx * off, y_top + t * (y_bot - y_top) + ny * off, 0.80)
    b.beam(_west_pt(0.20), _west_pt(0.76), 1.95, 0.04, m["roof_patch"], solid=__name__ == "__main__")   # the painted ones borrow this solid and draw no raised patch
    b.box((W - 0.02, 0.92, -0.90), (0.04, 0.24, 2.20), m["wood_patch"])

    # Overhead sectional lifting garage door facing +Z (2.70 x 2.15 m) with horizontal panel lines & dusty windows
    b.box((0.0, FLOOR_Y + 1.08, S + 0.03), (2.70, 2.14, 0.06), m["door"])
    for py in (0.62, 1.16, 1.70):
        b.box((0.0, py, S + 0.065), (2.66, 0.04, 0.025), m["siding_line"])
    for gx in (-0.80, 0.0, 0.80):
        b.box((gx, 1.94, S + 0.065), (0.58, 0.28, 0.025), m["glass"])
    b.box((0.0, FLOOR_Y + 2.22, S + 0.05), (2.94, 0.14, 0.09), m["trim"])

    # East (+X) side service door (0.95 x 2.04 m) + concrete step + small weathered side window
    b.box((E + 0.025, FLOOR_Y + 1.02, 1.55), (0.05, 2.04, 0.95), m["door"])
    b.box((E + 0.035, FLOOR_Y + 2.08, 1.55), (0.07, 0.10, 1.12), m["trim"])
    b.box((E + 0.025, 1.48, -1.20), (0.05, 0.88, 0.82), m["glass"])

    # Subtle weathered clapboard shadow strips on long walls + corner trim
    for ly in (0.75, 1.55, 2.25):
        b.box((W - 0.015, ly, 0.0), (0.03, 0.04, WZ - 0.10), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx, (FLOOR_Y + EAVE_Y) / 2.0, sz), (0.12, EAVE_Y - FLOOR_Y, 0.12), m["trim"])

    # The solid (`solid-colonly`): the shut walls and gables, and the two slopes where they are drawn. (Until 2026-12-23 one
    # box as tall as the ridge: a person on the roof stood on a flat lid, a metre over the eaves.)
    b.hit_gable(WX + 0.08, WZ + 0.08, -0.05, EAVE_Y, RIDGE_Y, run_x, y_top, y_bot, 0.14, WZ / 2.0 + 0.24)
    b.hit((0.0, RIDGE_Y + 0.12, 0.0), (0.16, 0.09, WZ + 0.50))                        # the ridge cap

    notes = (
        "Back-Alley Yard Kit: One-Car Detached Alley Garage (`kit_alley_garage_1`, 3.60 x 6.50 m, "
        "ridge 3.885 m, zero on ground at middle, lifting door to +Z, East side door, <= 400 tris). "
        "Weathered back-alley character with proud roof repair patch on West slope and unpainted "
        "replacement board; game-painted kit house roles `siding`, `siding_line`, `roof`, `trim`, "
        "`door`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_alley_garage_1", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_alley_garage_1", record["size_m"], shots=(("front", 35, 20), ("back", 215, 20)), middle=bl((0.0, 1.7, 0.0)))


if __name__ == "__main__":
    build()
