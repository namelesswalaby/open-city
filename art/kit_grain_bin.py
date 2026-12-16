"""Farmstead Edge Kit: Corrugated Steel Grain Bin (`kit_grain_bin`, 6.00 m diameter, 7.00 m to
the eave, conical steel roof to 9.35 m, external galvanized wall & roof ladder with safety cage,
aeration fan duct, concrete base ring).

Run with:  python3 art/build.py kit_grain_bin
Writes mods/base/models/kit_grain_bin.glb and art/data/kit_grain_bin.json.

Built to stand beside `kit_farmhouse` and `kit_machine_shed` on gravel or grass at any angle
(concrete base extends to -0.25 m; zero on ground at bin centre; ladder & door face +Z).
Solid collider: `solid-colonly`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "galv_light": "#b8c0c7",
    "galv_band": "#9ba3ab",
    "roof_steel": "#a6aeb6",
    "steel_dark": "#4e555c",
    "concrete": "#929088",
    "ladder_steel": "#788088",
}

RADIUS = 3.00           # 6.00 m exact diameter
EAVE_Y = 7.00           # 7.00 m to the eave
PEAK_Y = 8.95           # 33-deg conical roof peak


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role != "concrete" else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_grain_bin")
    b.first = m["galv_light"]

    # --- 1. Concrete Foundation Ring (-0.25..+0.32 m, R = 3.16 m) ---
    b.seen.lathe((0.0, 0.0), [(-0.25, 3.16), (0.32, 3.16), (0.32, 3.00)], 16, m["concrete"])

    # --- 2. Corrugated Galvanized Steel Cylinder (y = 0.32..7.00 m, R = 3.00 m, 16 corrugated courses) ---
    n_courses = 16
    profile = [(0.32, RADIUS)]
    band_mats = []
    for k in range(n_courses):
        y_mid = 0.32 + (k + 0.5) * (EAVE_Y - 0.32) / n_courses
        y_top = 0.32 + (k + 1.0) * (EAVE_Y - 0.32) / n_courses
        profile.append((y_mid, RADIUS + 0.035))
        band_mats.append(m["galv_light"])
        profile.append((y_top, RADIUS))
        band_mats.append(m["galv_band"])
    b.seen.lathe((0.0, 0.0), profile, 16, band_mats)

    # --- 3. Conical Steel Roof (y = 7.00..8.95 m) + Peak Fill Cap / Vent (to 9.38 m) ---
    roof_prof = [
        (EAVE_Y - 0.04, RADIUS + 0.16),
        (EAVE_Y + 0.05, RADIUS + 0.16),
        (PEAK_Y, 0.46),
        (PEAK_Y + 0.28, 0.46),
        (PEAK_Y + 0.32, 0.56),
        (PEAK_Y + 0.44, 0.0),
    ]
    roof_mats = [m["steel_dark"], m["roof_steel"], m["galv_band"], m["steel_dark"], m["roof_steel"]]
    b.seen.lathe((0.0, 0.0), roof_prof, 16, roof_mats)

    # Vertical exterior roof ribs (8 radial standing seams down the cone)
    for i in range(8):
        ang = math.tau * i / 8.0
        x0, z0 = math.cos(ang) * 0.48, math.sin(ang) * 0.48
        x1, z1 = math.cos(ang) * (RADIUS + 0.14), math.sin(ang) * (RADIUS + 0.14)
        b.beam((x0, PEAK_Y + 0.02, z0), (x1, EAVE_Y + 0.05, z1), 0.06, 0.06, m["galv_band"])

    # --- 4. External Galvanized Steel Wall Ladder (+Z face, x = +0.55) + Safety Cage + Roof Ladder ---
    lx = 0.55
    lz = RADIUS + 0.22
    # Two vertical ladder rails (y = 0.35..7.10 m) + wall stand-off brackets
    for dx in (-0.22, 0.22):
        b.box((lx + dx, 3.72, lz), (0.045, 6.76, 0.045), m["ladder_steel"])
    for by in (1.0, 2.5, 4.0, 5.5, 6.9):
        b.box((lx - 0.22, by, lz - 0.11), (0.04, 0.04, 0.22), m["ladder_steel"])
        b.box((lx + 0.22, by, lz - 0.11), (0.04, 0.04, 0.22), m["ladder_steel"])
    # Rungs every 0.36 m
    ry = 0.55
    while ry <= 6.95:
        b.box((lx, ry, lz), (0.44, 0.032, 0.032), m["ladder_steel"])
        ry += 0.36
    # Safety cage hoops (y = 2.60..7.05 m) & vertical cage straps
    for cy in (2.60, 3.70, 4.80, 5.90, 7.00):
        b.box((lx, cy, lz + 0.58), (0.68, 0.035, 0.035), m["ladder_steel"])
        for dx in (-0.34, 0.34):
            b.box((lx + dx, cy, lz + 0.29), (0.035, 0.035, 0.58), m["ladder_steel"])
    for vx, vz in ((-0.34, 0.36), (0.0, 0.58), (0.34, 0.36)):
        b.box((lx + vx, 4.80, lz + vz), (0.032, 4.44, 0.032), m["ladder_steel"])

    # Sloped roof ladder from eave up to peak fill hatch
    for dx in (-0.20, 0.20):
        b.beam((lx + dx, EAVE_Y + 0.14, RADIUS + 0.14), (dx, PEAK_Y + 0.08, 0.50), 0.045, 0.045, m["ladder_steel"])
    for k in range(1, 7):
        t = k / 7.0
        rx = lx * (1.0 - t)
        ry = (EAVE_Y + 0.14) * (1.0 - t) + (PEAK_Y + 0.08) * t
        rz = (RADIUS + 0.14) * (1.0 - t) + 0.50 * t
        b.box((rx, ry, rz), (0.42, 0.032, 0.032), m["ladder_steel"])

    # --- 5. Lower Steel Walk-In Clean-Out Door Frame (+Z left of ladder) & Aeration Fan Box (-X side) ---
    b.box((-0.65, 1.32, RADIUS + 0.04), (0.88, 1.56, 0.10), m["steel_dark"])
    b.box((-0.65, 1.32, RADIUS + 0.09), (0.76, 1.44, 0.04), m["galv_band"])
    # Side aeration fan housing & motor duct on West (-X) base
    b.box((-RADIUS - 0.55, 0.62, 0.0), (1.15, 0.72, 0.78), m["steel_dark"], solid=True)
    b.box((-RADIUS - 1.18, 0.62, 0.0), (0.18, 0.62, 0.62), m["galv_light"])

    # --- 6. Clean 12-Sided Solid Collider (`solid-colonly`) ---
    b.solid.lathe((0.0, 0.0), [(-0.25, 3.18), (EAVE_Y + 0.08, 3.12), (PEAK_Y + 0.40, 0.50)], 12, m["galv_light"])

    notes = (
        "Farmstead Edge Kit: Corrugated Steel Grain Bin (`kit_grain_bin`, exact 6.00 m diameter, "
        "7.00 m to eave, 9.39 m to peak vent cap, zero on ground at centre, built for gravel/grass "
        "at any angle). Sixteen-course corrugated galvanized steel cylinder on a concrete base ring "
        "(to -0.25 m), standing-seam conical steel roof, external wall ladder with safety cage + roof "
        "inspection ladder on +Z, lower clean-out hatch, and West aeration fan unit. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_grain_bin", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_grain_bin", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)), middle=bl((0.0, 4.4, 0.0)))


if __name__ == "__main__":
    build()
