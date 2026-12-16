"""Oxgate Downtown Riverfront (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 21,
label `river`): Steamboat-Era River Warehouse (`oxgate_river_warehouse`, exact 40.0 x 27.9 m lot).

Chosen: Built strictly inside the `40.0 x 27.9 m` Water & Depot Street corner lot (`(0, 1, "N")`,
label `river`, 4 storeys, `+Z` front facing Depot Street) at `38.4 x 23.6 m` core so the front
stone loading platform (`+Z` to `+13.40 m <= +13.95 m`), roof eaves (`±19.75 m <= ±20.00 m`), and
both projecting gable hoist beams (`±13.70 m <= ±13.95 m`) remain strictly inside the lot rectangle.
1870s steamboat-era 4-storey warehouse: rough river-limestone ground floor (0..4.5 m), weathered
dark red brick 2nd, 3rd & 4th storeys (4.5..16.2 m), low gable slate roof (ridge 19.8 m along Z),
small deeply recessed warehouse windows, stacked heavy timber loading doors on all four storeys
(ground `+Z` door seated cleanly atop the `0.76 m` stone loading platform), crowned by projecting
timber-and-iron hoist beams with pulley blocks under both gable peaks.

Run with:  python3 art/build.py oxgate_river_warehouse
Writes mods/base/models/oxgate_river_warehouse.glb and art/data/oxgate_river_warehouse.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#969084",
    "stone_light": "#b8b2a5",
    "stone_dark": "#757066",
    "brick": "#7e3d32",
    "brick_dark": "#5e2c24",
    "roof": "#3a3e44",
    "timber": "#593e28",
    "timber_dark": "#3f2b1c",
    "iron": "#26292d",
    "glass": "#24323b",
    "concrete": "#8f8b83",
}

WX, WZ = 38.4, 23.6  # leaves room for loading platform (+13.40) & hoist beams (±13.70) inside 40.0 x 27.9 m lot
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
EAVES = 16.20        # 4 full storeys matching drawing (0..4.5, 4.5..8.4, 8.4..12.3, 12.3..16.2)
RISE = 3.60          # ridge 19.80 m along Z
PLAT_H = 0.76


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role == "glass" else 0.92) for role, c in COLOURS.items()}
    b = Build("oxgate_river_warehouse")
    b.first = m["brick"]

    # Foundation + 1st storey rough limestone (0..4.5 m) + 2nd..4th storeys weathered brick (4.5..16.2 m)
    b.box((0.0, 2.00, 0.0), (WX, 5.00, WZ), m["stone"], solid=True)
    b.box((0.0, 4.55, 0.0), (WX + 0.32, 0.24, WZ + 0.32), m["stone_light"])
    b.box((0.0, (4.50 + EAVES) / 2.0, 0.0), (WX, EAVES - 4.50, WZ), m["brick"], solid=True)
    # Stone corner quoins on all 4 corners
    for sx in (W, E):
        for sz in (N, S):
            for qy in range(1, 16):
                qw = 0.72 if qy % 2 == 0 else 0.48
                b.box((sx + (0.04 if sx > 0 else -0.04), qy, sz + (0.04 if sz > 0 else -0.04)),
                      (qw, 0.48, qw), m["stone_light"])

    # Low gable roof (ridge along Z so front +Z & rear -Z show wide gable peaks with hoist beams)
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["brick"], ridge="z", ends=m["brick"], solid=True)
    ov_x, ov_z = 0.55, 0.50
    y_tip = EAVES - RISE * (ov_x / (WX / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.24, y_tip + 0.24, y_tip + 0.24, EAVES + RISE + 0.24] if sgn == 1 else \
               [y_tip + 0.24, EAVES + RISE + 0.24, EAVES + RISE + 0.24, y_tip + 0.24]
        b.slab(pts, y_tip, EAVES + RISE + 0.24, m["roof"], solid=True, bottom_y=[t - 0.24 for t in tops], top_y=tops)
    b.box((0.0, EAVES + RISE + 0.28, 0.0), (0.34, 0.16, WZ + 2 * ov_z), m["iron"])

    # Small recessed steamboat-era warehouse windows across all 4 floors (+Z, -Z, -X, +X)
    win_ys = (2.45, 6.45, 10.35, 14.25)
    for wx in (-15.0, -9.6, -4.4, 4.4, 9.6, 15.0):
        for wy in win_ys:
            for sz, out in ((S, 1), (N, -1)):
                b.box((wx, wy, sz + out * 0.06), (1.35, 1.85, 0.12), m["glass"])
                b.box((wx, wy - 0.98, sz + out * 0.12), (1.58, 0.18, 0.22), m["stone_light"])
                b.box((wx, wy + 0.98, sz + out * 0.12), (1.58, 0.22, 0.22), m["stone_light"])
                b.box((wx, wy, sz + out * 0.12), (0.06, 1.85, 0.06), m["iron"])
                b.box((wx, wy, sz + out * 0.12), (1.35, 0.06, 0.06), m["iron"])
    for wz in (-8.4, -2.8, 2.8, 8.4):
        for wy in win_ys:
            for sx, out in ((W, -1), (E, 1)):
                b.box((sx + out * 0.06, wy, wz), (0.12, 1.85, 1.35), m["glass"])
                b.box((sx + out * 0.12, wy - 0.98, wz), (0.22, 0.18, 1.58), m["stone_light"])
                b.box((sx + out * 0.12, wy + 0.98, wz), (0.22, 0.22, 1.58), m["stone_light"])

    # Stacked Timber Loading Doors on ALL 4 Floors + Projecting Hoist Beam & Pulley Under Gable Peak (+Z & -Z)
    for sz, out in ((S, 1), (N, -1)):
        # Ground-floor door on +Z sits cleanly atop the 0.76 m loading platform (threshold 0.76..0.94, door 0.94..3.54)
        gf_ly = (PLAT_H + 0.18 + 1.30) if out == 1 else 1.55
        for ly in (gf_ly, 6.20, 10.10, 14.00):
            dh = 2.60
            b.box((0.0, ly, sz + out * 0.08), (2.40, dh, 0.14), m["timber"])
            b.box((0.0, ly, sz + out * 0.16), (0.08, dh, 0.06), m["timber_dark"])
            b.box((0.0, ly - dh / 2.0 - 0.09, sz + out * 0.14), (2.75, 0.18, 0.26), m["stone_light"])
            b.box((0.0, ly + dh / 2.0 + 0.11, sz + out * 0.14), (2.75, 0.22, 0.26), m["stone_light"])
            for hy in (ly - 0.75, ly + 0.75):
                b.box((0.0, hy, sz + out * 0.16), (2.26, 0.10, 0.05), m["iron"])
        # Projecting timber & iron hoist beam staying strictly inside ±13.95 m lot line (max z = ±13.70 m)
        b.box((0.0, EAVES + 1.85, sz + out * 0.85), (0.34, 0.36, 2.00), m["timber_dark"])
        b.beam((0.0, EAVES + 0.30, sz + out * 0.10), (0.0, EAVES + 1.75, sz + out * 1.55), 0.22, 0.22, m["timber_dark"])
        b.box((0.0, EAVES + 1.25, sz + out * 1.68), (0.24, 0.65, 0.44), m["iron"])
        b.box((0.0, EAVES + 0.55, sz + out * 1.68), (0.08, 0.85, 0.08), m["iron"])

    # Stone loading platform along front (+Z Depot St) base — z = +11.80..+13.40 (strictly inside +13.95 lot line!)
    b.box((0.0, PLAT_H / 2.0, S + 0.80), (10.0, PLAT_H, 1.60), m["stone_dark"], solid=True)

    notes = (
        "Oxgate Downtown Riverfront: Steamboat-Era River Warehouse (`oxgate_river_warehouse`, fits "
        "strictly inside the 40.0 x 27.9 m Water & Depot St corner lot in `tools/plan_oxgate_downtown.py` "
        "item 21 label `river`, +Z front facing Depot Street). 4-storey 1870s limestone-base & weathered-brick "
        "warehouse (19.8 m ridge) with stone quoins, small recessed multi-pane windows, stacked timber "
        "loading doors on all four floors (ground +Z door seated cleanly atop the 0.76 m stone loading "
        "platform inside the lot line), and projecting gable hoist beams with pulley blocks. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_river_warehouse", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_river_warehouse", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
