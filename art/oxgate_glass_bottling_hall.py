"""Oxgate Glass & Bottling Works (Detail Drawing 3, `tools/plan_oxgate_flats.py` label `bottling`):
Bottling Hall (`oxgate_glass_bottling_hall`, exact 130.0 x 96.0 m drawing footprint).

Chosen: Fits cleanly inside `x = -7830..-7700`, `z = 8542..8638` (`130.0 x 96.0 m`) from
`tools/plan_oxgate_flats.py`. One tall bright industrial storey (8.8 m eaves) with 5 long
E-W saw-tooth north-light roof monitors (rising to 12.4 m), wide clerestory & wall window
bands, and elevated steel conveyor collars at y = 5.0..9.3 m on BOTH ends (West `-X` toward Second
Street's conveyor bridge to the bottle warehouse, and East `+X` toward the works line/cullet
yard). Blank `sign_panel` on South (+Z) and West (-X).

Run with:  python3 art/build.py oxgate_glass_bottling_hall
Writes mods/base/models/oxgate_glass_bottling_hall.glb and art/data/oxgate_glass_bottling_hall.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#a46a52",
    "brick_dark": "#7d4e3b",
    "concrete": "#9f9b92",
    "limestone": "#cfc9bc",
    "roof": "#454a50",
    "sawtooth": "#555c63",
    "steel": "#495057",
    "steel_light": "#8c949c",
    "steel_dark": "#2d3238",
    "glass": "#2c4657",
    "door": "#3f474f",
    "sign_panel": "#f0eadc",
}

WX, WZ = 128.0, 94.0  # fits cleanly inside 130.0 x 96.0 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
H_WALL = 8.80


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_glass_bottling_hall")
    b.first = m["brick"]

    # Main one-storey wide hall mass + concrete base + perimeter parapet
    b.box((0.0, 0.35, 0.0), (WX, 1.70, WZ), m["concrete"], solid=True)
    b.box((0.0, 5.00, 0.0), (WX, H_WALL - 1.20, WZ), m["brick"], solid=True)
    b.box((0.0, H_WALL + 0.18, 0.0), (WX - 0.80, 0.36, WZ - 0.80), m["roof"], solid=True)
    for sz in (N + 0.30, S - 0.30):
        b.box((0.0, H_WALL + 0.50, sz), (WX, 0.72, 0.60), m["brick_dark"])
        b.box((0.0, H_WALL + 0.92, sz), (WX + 0.20, 0.16, 0.72), m["limestone"])
    for sx in (W + 0.30, E - 0.30):
        b.box((sx, H_WALL + 0.50, 0.0), (0.60, 0.72, WZ), m["brick_dark"])
        b.box((sx, H_WALL + 0.92, 0.0), (0.72, 0.16, WZ + 0.20), m["limestone"])

    # 5 long E-W saw-tooth north-light roof monitors spanning the whole hall (y = 8.8..12.4 m)!
    BAY_D = 16.0
    for i in range(5):
        z0 = -42.0 + i * 17.0
        z1 = z0 + BAY_D
        pts = [(W + 3.0, z0), (E - 3.0, z0), (E - 3.0, z1), (W + 3.0, z1)]
        b.slab(pts, H_WALL + 0.30, H_WALL + 3.70, m["sawtooth"], solid=True,
               bottom_y=[H_WALL + 0.30] * 4,
               top_y=[H_WALL + 3.70, H_WALL + 3.70, H_WALL + 0.55, H_WALL + 0.55])
        b.box((0.0, H_WALL + 2.15, z0 - 0.08), (WX - 7.5, 2.85, 0.14), m["glass"])

    # Pilasters & continuous bright daylight factory window bands along all 4 walls (skip South door bays x = -32, +32!)
    for x in range(-56, 57, 16):
        for sz, out in ((N, -1), (S, 1)):
            b.box((x, H_WALL / 2.0, sz + out * 0.18), (0.90, H_WALL, 0.36), m["brick_dark"])
            if x < 50:
                wx = x + 8.0
                if sz == S and abs(abs(wx) - 32.0) < 1.0:
                    # Door bay: clean limestone lintel over 3.80 m door + higher clerestory window (5.20..6.90, clear of door!)
                    b.box((wx, 3.92, sz + out * 0.14), (4.00, 0.24, 0.24), m["limestone"])
                    b.box((wx, 6.05, sz + out * 0.08), (11.6, 1.70, 0.14), m["glass"])
                    b.box((wx, 5.12, sz + out * 0.14), (11.8, 0.18, 0.24), m["limestone"])
                else:
                    b.box((wx, 5.10, sz + out * 0.08), (11.6, 3.60, 0.14), m["glass"])
                    b.box((wx, 3.22, sz + out * 0.14), (11.8, 0.18, 0.24), m["limestone"])
    for z in range(-40, 41, 16):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.18, H_WALL / 2.0, z), (0.36, H_WALL, 0.90), m["brick_dark"])
            if z < 35 and abs(z + 8.0) > 4.0:
                wz = z + 8.0
                b.box((sx + out * 0.08, 5.10, wz), (0.14, 3.60, 11.6), m["glass"])
                b.box((sx + out * 0.14, 3.22, wz), (0.24, 0.18, 11.8), m["limestone"])

    # Elevated Steel Conveyor Collars at y = 5.0..9.3 m at BOTH Ends (<= 0.95 m proud, strictly inside 130.0 m lot!)
    # West wall outer face: local x = -64.0 (world x = -7829.0); East wall outer face: local x = +64.0 (world x = -7701.0)
    for sx, out in ((W, -1), (E, 1)):
        cx = sx + out * 0.475
        b.box((cx, 4.88, 0.0), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
        b.box((cx, 9.42, 0.0), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
        for pz in (-2.12, 2.12):
            b.box((cx, 7.15, pz), (0.95, 4.54, 0.28), m["steel_light"], solid=True)
        b.box((sx + out * 0.05, 7.15, 0.0), (0.14, 4.30, 3.96), m["steel_dark"])

    # Grounded service doors centered cleanly in 16 m bays (x = -32, +32, clear of pilasters at -40, -24, +24, +40!)
    b.box((-32.0, 1.90, S + 0.10), (3.40, 3.80, 0.18), m["door"])
    b.box((32.0, 1.90, S + 0.10), (3.40, 3.80, 0.18), m["door"])
    b.box((0.0, 7.60, S + 0.42), (26.0, 1.90, 0.16), m["sign_panel"])
    b.box((W - 0.42, 7.60, 22.0), (0.16, 1.90, 22.0), m["sign_panel"])

    notes = (
        "Oxgate Glass & Bottling Works: Bottling Hall (`oxgate_glass_bottling_hall`, strictly inside "
        "exact 130.0 x 96.0 m rectangle in `tools/plan_oxgate_flats.py` label `bottling`, +Z south). "
        "Chosen: one wide tall industrial storey (8.8 m walls, 5 full-length E-W saw-tooth north-light "
        "roof monitors to 12.5 m) stands for the drawing's 2 storeys. Grounded bay-centered service "
        "doors at x = -32 and +32 (clear of pilasters). Open 5.0..9.3 m steel conveyor collars (0.95 m "
        "proud, 3.96 m wide) on BOTH ends: West wall world x = -7829.0 (41.5 m clear to warehouse East "
        "wall at world x = -7870.5 for `kit_conveyor_bridge`), East wall world x = -7701.0. Blank "
        "`sign_panel` on +Z and -X. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_glass_bottling_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_glass_bottling_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
