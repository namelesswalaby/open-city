"""Back-Alley Yard Kit: Shabby Two-Car Detached Alley Garage (`kit_alley_garage_2`, 6.50 x 6.50 m,
wide lifting overhead door to +Z, East side door, gable roof; game-painted kit house roles `siding`,
`siding_line`, `roof`, `trim`, `door`, slightly shabbier back-alley finish, <= 400 tris).

Run with:  python3 art/build.py kit_alley_garage_2
Writes mods/base/models/kit_alley_garage_2.glb and art/data/kit_alley_garage_2.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding": "#cfc8b6",
    "siding_line": "#b2aa96",
    "roof": "#494b4d",
    "trim": "#e2ddd0",
    "door": "#c8c2b2",
    "concrete": "#8e8c84",
    "roof_patch": "#35373a",
    "wood_patch": "#7c654d",
    "glass": "#28353c",
}

WX, WZ = 6.50, 6.50
W, E = -WX / 2.0, WX / 2.0     # -3.25 .. +3.25
N, S = -WZ / 2.0, WZ / 2.0     # -3.25 .. +3.25
FLOOR_Y = 0.05
EAVE_Y = 2.60
RIDGE_Y = 4.25


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "glass" else 0.92) for role, c in COLOURS.items()}
    b = Build("kit_alley_garage_2")
    b.first = m["siding"]

    # Weathered concrete slab (-0.20..+0.05 m) & main closed two-car garage shell
    b.box((0.0, (FLOOR_Y - 0.20) / 2.0, 0.0), (WX + 0.14, FLOOR_Y + 0.20, WZ + 0.14), m["concrete"])
    b.box((0.0, (FLOOR_Y + EAVE_Y) / 2.0, 0.0), (WX, EAVE_Y - FLOOR_Y, WZ), m["siding"])

    # Flush triangular front (+Z) & rear (-Z) gable ends
    for gz, sgn in ((S, 1), (N, -1)):
        v0 = b.seen._v(*bl((W, EAVE_Y, gz)))
        v1 = b.seen._v(*bl((E, EAVE_Y, gz)))
        v2 = b.seen._v(*bl((0.0, RIDGE_Y, gz)))
        verts = (v0, v1, v2) if sgn == 1 else (v1, v0, v2)
        f = b.seen.bm.faces.new(verts)
        f.material_index = b.seen._slot(m["siding"])
        f.smooth = False

    # Two pitched gable roof planes + ridge cap + proud weathered shingle repair patch on East slope
    run_x = WX / 2.0 + 0.28
    y_top, y_bot = RIDGE_Y + 0.06, EAVE_Y - 0.14
    for sx in (-1, 1):
        b.beam((0.0, y_top, 0.0), (sx * run_x, y_bot, 0.0), WZ + 0.50, 0.16, m["roof"])
    b.box((0.0, RIDGE_Y + 0.14, 0.0), (0.18, 0.10, WZ + 0.52), m["roof"])
    slope_len = (run_x ** 2 + (y_top - y_bot) ** 2) ** 0.5
    nx, ny = (y_top - y_bot) / slope_len, run_x / slope_len   # outward unit normal of East slope
    off = 0.08 + 0.025  # half roof thick (0.08) + half patch thick (0.02) + 5 mm proud
    def _east_pt(t):
        return (t * run_x + nx * off, y_top + t * (y_bot - y_top) + ny * off, -1.10)
    b.beam(_east_pt(0.18), _east_pt(0.72), 2.30, 0.04, m["roof_patch"], solid=__name__ == "__main__")   # the painted ones borrow this solid and draw no raised patch
    b.box((0.0, 0.85, N - 0.02), (2.40, 0.26, 0.04), m["wood_patch"])

    # Wide double overhead lifting door facing +Z (5.00 x 2.16 m) with panel seams & 4 small dusty lights
    b.box((0.0, FLOOR_Y + 1.09, S + 0.03), (5.00, 2.16, 0.06), m["door"])
    for py in (0.62, 1.16, 1.70):
        b.box((0.0, py, S + 0.065), (4.94, 0.04, 0.025), m["siding_line"])
    for gx in (-1.75, -0.60, 0.60, 1.75):
        b.box((gx, 1.94, S + 0.065), (0.86, 0.28, 0.025), m["glass"])
    b.box((0.0, FLOOR_Y + 2.24, S + 0.05), (5.26, 0.14, 0.09), m["trim"])

    # East (+X) side service door (0.95 x 2.04 m) + dusty side window
    b.box((E + 0.025, FLOOR_Y + 1.02, 1.55), (0.05, 2.04, 0.95), m["door"])
    b.box((E + 0.035, FLOOR_Y + 2.08, 1.55), (0.07, 0.10, 1.12), m["trim"])
    b.box((E + 0.025, 1.50, -1.20), (0.05, 0.90, 0.95), m["glass"])
    b.box((W - 0.025, 1.50, 0.20), (0.05, 0.90, 0.95), m["glass"])

    # Clapboard shadow lines & corner trim boards
    for ly in (0.80, 1.75):
        b.box((W - 0.015, ly, 0.0), (0.03, 0.04, WZ - 0.12), m["siding_line"])
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx, (FLOOR_Y + EAVE_Y) / 2.0, sz), (0.13, EAVE_Y - FLOOR_Y, 0.13), m["trim"])

    b.hit_gable(WX + 0.08, WZ + 0.08, -0.05, EAVE_Y, RIDGE_Y, run_x, y_top, y_bot, 0.16, WZ / 2.0 + 0.25)
    b.hit((0.0, RIDGE_Y + 0.14, 0.0), (0.18, 0.10, WZ + 0.52))                        # the ridge cap

    notes = (
        "Back-Alley Yard Kit: Two-Car Detached Alley Garage (`kit_alley_garage_2`, 6.50 x 6.50 m, "
        "ridge 4.44 m, zero on ground at middle, wide 5 m lifting door to +Z, East side door, <= 400 tris). "
        "Slightly shabbier alley finish with proud roof repair patch on East slope and unpainted back "
        "board; game-painted kit house roles `siding`, `siding_line`, `roof`, `trim`, `door`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_alley_garage_2", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_alley_garage_2", record["size_m"], shots=(("front", 35, 20), ("back", 215, 20)), middle=bl((0.0, 1.9, 0.0)))


if __name__ == "__main__":
    build()
