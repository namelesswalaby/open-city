"""Oxgate County Fairgrounds (Section I, item 39): County Fairgrounds Main Entrance Gate
(`oxgate_fair_gate`, ~18.0 m wide, +Z approach).

Two heavy red-brick masonry piers with limestone caps flanking a wide 9.6 m clear vehicular
driveway (clear overhead >= 5.2 m for stock trailers & Borg 220!), spanned by an arched dark-
steel open-web lattice truss carrying a large blank fairgrounds name `sign_panel`, flanked by
pedestrian side arches and a charming hip-roofed wooden & brick ticket booth beside the East pier!

Run with:  python3 art/build.py oxgate_fair_gate
Writes mods/base/models/oxgate_fair_gate.glb and art/data/oxgate_fair_gate.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8d4034",
    "brick_dark": "#6b2e25",
    "limestone": "#d6cfc0",
    "steel": "#28333a",
    "steel_trim": "#2c5a40",
    "roof": "#3a5e44",
    "wood": "#e8e0ce",
    "glass": "#283c4c",
    "globe": "#f5e49c",
    "counter": "#7a5838",
    "concrete": "#a4a097",
    "sign_panel": "#f4efe2",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "globe") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_fair_gate")
    b.first = m["brick"]

    # --- 1. Two Grand Red-Brick Gate Piers Flanking 9.6 m Clear Driveway (x = ±5.60 m!) ---
    # Pier inner face at ±4.80 m -> exact 9.60 m clear drive width!
    for sx in (-5.60, 5.60):
        b.box((sx, 0.30, 0.0), (1.90, 0.80, 1.90), m["limestone"], solid=True)
        b.box((sx, 2.75, 0.0), (1.60, 4.30, 1.60), m["brick"], solid=True)
        b.box((sx, 5.05, 0.0), (1.96, 0.34, 1.96), m["limestone"], solid=True)
        # Vintage cream lamp globe finial atop each brick pier
        b.box((sx, 5.42, 0.0), (0.34, 0.44, 0.34), m["steel"])
        b.seen.lathe((sx, 0.0), [(5.60, 0.24), (5.88, 0.36), (6.16, 0.24), (6.26, 0.04)], 10, m["globe"])
        # Low curved wing brick fence wall stepping outward from pier
        out = 1 if sx > 0 else -1
        b.box((sx + out * 2.40, 0.85, 0.0), (3.40, 1.70, 0.56), m["brick_dark"], solid=True)
        b.box((sx + out * 2.40, 1.76, 0.0), (3.55, 0.16, 0.68), m["limestone"])

    # --- 2. Arched Dark-Steel Open-Web Lattice Arch Spanning Between Piers + Blank Name `sign_panel`! ---
    # Lower arch chord rises from y = 5.20 at x = ±5.6 to y = 6.70 at x = 0 (clear >= 5.2 m everywhere!)
    # Upper arch chord rises from y = 6.10 at x = ±5.6 to y = 8.15 at x = 0!
    N_ARC = 10
    lo_pts = []
    hi_pts = []
    for i in range(N_ARC + 1):
        t = -1.0 + 2.0 * i / N_ARC  # -1..+1
        ax = t * 5.60
        curve = 1.0 - t * t
        lo_pts.append((ax, 5.20 + 1.50 * curve))
        hi_pts.append((ax, 6.10 + 2.05 * curve))
    for i in range(N_ARC):
        x0, y0l = lo_pts[i]
        x1, y1l = lo_pts[i + 1]
        _, y0h = hi_pts[i]
        _, y1h = hi_pts[i + 1]
        # Twin front/back arch chords + diagonal lattice web struts (>= 0.09 m!)
        for dz in (-0.28, 0.28):
            b.beam((x0, y0l, dz), (x1, y1l, dz), 0.14, 0.14, m["steel"])
            b.beam((x0, y0h, dz), (x1, y1h, dz), 0.16, 0.16, m["steel"])
            b.beam((x0, y0l, dz), (x0, y0h, dz), 0.09, 0.09, m["steel"])
            b.beam((x0, y0l, dz), (x1, y1h, dz), 0.08, 0.08, m["steel_trim"])
        b.beam((x0, y0h, -0.28), (x0, y0h, 0.28), 0.10, 0.10, m["steel"])
    # Large Centered Blank Fairgrounds Name `sign_panel` Mounted Cleanly Proud of the Steel Arch Truss!
    b.box((0.0, 6.65, 0.0), (8.60, 1.50, 0.72), m["steel_trim"], solid=True)
    b.box((0.0, 6.65, 0.38), (8.10, 1.20, 0.06), m["sign_panel"])
    b.box((0.0, 6.65, -0.38), (8.10, 1.20, 0.06), m["sign_panel"])
    # Crown decorative finial crest atop arch center (y = 8.15..9.20 m)
    b.box((0.0, 8.65, 0.0), (0.16, 1.10, 0.16), m["steel"])
    b.seen.lathe((0.0, 0.0), [(9.05, 0.22), (9.28, 0.30), (9.48, 0.06)], 10, m["globe"])

    # --- 3. Classic Fairgrounds Ticket Booth Beside East Pier (x = +8.8, z = +1.8, 3.0 x 2.6 m) ---
    TX, TZ = 8.80, 1.80
    b.box((TX, 0.10, TZ), (3.40, 0.20, 3.00), m["concrete"], solid=True)
    # Brick lower wainscoting (0.20..1.15 m) + cream wood glazed upper ticket windows (1.15..2.50 m)
    b.box((TX, 0.68, TZ), (2.90, 0.96, 2.50), m["brick"], solid=True)
    b.box((TX, 1.18, TZ), (3.10, 0.12, 2.70), m["counter"])  # wrap-around ticket counter sill!
    # Corner window mullions + glazed ticket windows on front, left, right
    for dx in (-1.35, 1.35):
        for dz in (-1.15, 1.15):
            b.box((TX + dx, 1.85, TZ + dz), (0.16, 1.35, 0.16), m["wood"], solid=True)
    b.box((TX, 1.85, TZ), (2.68, 1.28, 2.28), m["glass"], solid=True)
    # Blank "TICKETS" fascia sign_panel + steep green hipped metal roof with finial!
    b.box((TX, 2.62, TZ), (3.10, 0.34, 2.70), m["wood"], solid=True)
    b.box((TX, 2.62, TZ + 1.37), (2.10, 0.26, 0.04), m["sign_panel"])
    b.seen.lathe((TX, -TZ), [(2.78, 2.55), (3.85, 0.12)], 4, m["roof"], turn=45)

    notes = (
        "Oxgate County Fairgrounds: Main Entrance Gate (`oxgate_fair_gate`, ~19.5 x 4.5 x 9.5 m, "
        "+Z approach). Two limestone-capped red-brick masonry piers with vintage lamp globes flanking "
        "a 9.6 m clear driveway (overhead clearance >= 5.2 m), spanned by an arched dark-steel lattice "
        "truss carrying a double-sided blank name `sign_panel`, plus a brick-and-wood hip-roofed "
        "ticket booth beside the East pier. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_fair_gate", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_fair_gate", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
