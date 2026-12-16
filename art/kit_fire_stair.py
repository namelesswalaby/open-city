"""Oxgate Victorian Quarter Kit (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 2):
Outside 3-Storey Steel Fire Stair (`kit_fire_stair` — ONE SEEN PART, NO COLLIDER).

Chosen: Built to match `kit_victorian_frame`'s exact three measured floor levels (`FLOOR_Y = 0.72 m`,
`FLOOR2_Y = 3.92 m`, `EAVE_Y = 7.12 m`, vs `kit_victorian_brick` 2-storey `0.80 / 4.40 m`) with
gentle `0.178–0.180 m` risers (4 steps `0.00 -> 0.72 m`, 18 steps `0.72 -> 3.92 m`, 18 steps
`3.92 -> 7.12 m`). Exact `2.20 m` overall width (`x = -1.10..+1.10`, house wall face at `-X`),
with `1.34 m` unobstructed clear doorway entry from the house onto EVERY landing (well above the
0.70 m player width) and wall mounting brackets anchored strictly underneath each actual landing.
Strict street-thing rule: ONE seen part ONLY, NO `-colonly` collider part!

Run with:  python3 art/build.py kit_fire_stair
Writes mods/base/models/kit_fire_stair.glb and art/data/kit_fire_stair.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#2e3338",
    "steel_grate": "#444b52",
    "rust": "#593b2e",
}


def add_rail(b, p0, p1, mat, h=1.02):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.52, z0), (x1, y1 + h * 0.52, z1), 0.04, 0.04, mat)
    for t in (0.0, 0.5, 1.0):
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t), (0.05, h, 0.05), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.86) for role, c in COLOURS.items()}
    b = Build("kit_fire_stair", solid_name=None)
    b.first = m["steel"]

    # Exact 2.20 m width: x in [-1.10, +1.10] (house face at -X = -1.10).
    # Landings at kit_victorian_frame's exact floors: 0.72 m (1F), 3.92 m (2F), 7.12 m (3F/attic).
    # Landing depth 1.50 m: South z = +2.34..+3.84 (1F & 3F), North z = -3.84..-2.34 (2F).
    # Clear house-side entry onto every landing = 1.34 m (between corner column at ±3.78 and flight stringer at ±2.34).
    H_TOP = 7.12
    for cx in (-1.04, 1.04):
        # South columns (+3.78) rise to 3F guardrail (8.17 m); North columns (-3.78) terminate cleanly at 2F guardrail (4.97 m)!
        b.box((cx, (3.92 + 1.05) / 2.0, -3.78), (0.12, 3.92 + 1.05, 0.12), m["steel"])
        b.box((cx, (H_TOP + 1.05) / 2.0, 3.78), (0.12, H_TOP + 1.05, 0.12), m["steel"])

    landings = [
        (0.72, 3.09, 1.50, False),   # 1F landing at South end (+2.34..+3.84) — ground flight enters from +Z outer half
        (3.92, -3.09, 1.50, True),   # 2F landing at North end (-3.84..-2.34)
        (7.12, 3.09, 1.50, True),    # 3F/attic landing at South end (+2.34..+3.84)
    ]
    for ly, lcz, ld, close_end in landings:
        b.box((0.0, ly - 0.06, lcz), (2.18, 0.12, ld), m["steel_grate"])
        # Wall mounting brackets strictly inside x = -1.10..-0.92 directly beneath THIS actual landing!
        for dz in (-ld / 2.0 + 0.16, ld / 2.0 - 0.16):
            b.box((-1.01, ly - 0.16, lcz + dz), (0.18, 0.22, 0.14), m["rust"])
        # Outer (+X) guardrail along full landing depth
        add_rail(b, (1.04, ly, lcz - ld / 2.0), (1.04, ly, lcz + ld / 2.0), m["steel"])
        # Outer end guardrail (on 1F South landing, leave outer +X half open for the ground approach steps!)
        z_out = lcz + (-ld / 2.0 if lcz < 0 else ld / 2.0)
        if close_end:
            add_rail(b, (-1.04, ly, z_out), (1.04, ly, z_out), m["steel"])
        else:
            add_rail(b, (-1.04, ly, z_out), (0.02, ly, z_out), m["steel"])
        # House side (-X = -1.10) stays completely open (1.34 m clear between corner column & flight!)

    # Flights:
    # 0) Ground -> 1F (0.00 -> 0.72 m): 4 gentle risers x 0.180 m on outer (+X) half from z = +4.92 to +3.84
    # 1) 1F -> 2F (0.72 -> 3.92 m): 18 gentle risers x 0.178 m on outer (+X) half from z = +2.34 to -2.34
    # 2) 2F -> 3F (3.92 -> 7.12 m): 18 gentle risers x 0.178 m on inner (-X) half from z = -2.34 to +2.34
    flights = [
        (0.50, 0.00, 4.92, 0.72, 3.84, 4),
        (0.50, 0.72, 2.34, 3.92, -2.34, 18),
        (-0.48, 3.92, -2.34, 7.12, 2.34, 18),
    ]
    for fx, y0, z0, y1, z1, n_steps in flights:
        for dx in (-0.46, 0.46):
            b.beam((fx + dx, y0 + 0.08, z0), (fx + dx, y1 + 0.08, z1), 0.06, 0.22, m["steel"])
        for s in range(n_steps):
            t = (s + 0.5) / n_steps
            sy = y0 + (y1 - y0) * t
            sz = z0 + (z1 - z0) * t
            b.box((fx, sy, sz), (0.90, 0.05, 0.26), m["steel_grate"])
        add_rail(b, (fx + 0.46, y0, z0), (fx + 0.46, y1, z1), m["steel"])
        add_rail(b, (fx - 0.46, y0, z0), (fx - 0.46, y1, z1), m["steel"])

    # Diagonal structural X-bracing on the outer (+X = +1.04) steel frame (up to 2F North column height!)
    b.beam((1.04, 0.72, -3.76), (1.04, 3.86, 3.76), 0.05, 0.05, m["rust"])
    b.beam((1.04, 3.86, -3.76), (1.04, 0.72, 3.76), 0.05, 0.05, m["rust"])
    b.beam((1.04, 3.98, -3.76), (1.04, 7.06, 3.76), 0.05, 0.05, m["rust"])

    notes = (
        "Oxgate Victorian Quarter Kit: Outside 3-Storey Steel Fire Stair (`kit_fire_stair`, exact "
        "2.20 m wide x 8.76 m long x 8.17 m tall, house-mounting face -X, ONE SEEN PART, NO COLLIDER "
        "— builder adds collider). Chosen: landings at `kit_victorian_frame`'s exact three measured "
        "floor heights (1F 0.72 m, 2F 3.92 m, 3F/attic 7.12 m) with gentle 0.178–0.180 m risers "
        "(4 + 18 + 18 steps), 1.34 m clear unobstructed entry from the house onto every landing, and "
        "wall mounting brackets anchored flush underneath each actual landing."
    )
    record = oc.export("kit_fire_stair", [b.seen], notes=notes)
    oc.preview("kit_fire_stair", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=bl((0.0, 4.0, 0.0)))


if __name__ == "__main__":
    build()
