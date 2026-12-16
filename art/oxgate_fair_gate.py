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

    # --- 1. Two Grand Red-Brick Gate Piers Flanking Exact 9.60 m Clear Driveway (x = ±5.75 m!) ---
    # Limestone plinths 1.90 m wide -> inner faces at ±4.80 m -> exact 9.60 m clear drive width at plinths!
    for sx in (-5.75, 5.75):
        b.box((sx, 0.30, 0.0), (1.90, 0.80, 1.90), m["limestone"], solid=True)
        b.box((sx, 2.75, 0.0), (1.60, 4.30, 1.60), m["brick"], solid=True)
        b.box((sx, 5.05, 0.0), (1.96, 0.34, 1.96), m["limestone"], solid=True)
        # Vintage cream lamp globe finial atop each brick pier (strictly clear of steel arch ends!)
        b.box((sx, 5.42, 0.0), (0.34, 0.44, 0.34), m["steel"])
        b.seen.lathe((sx, 0.0), [(5.60, 0.24), (5.88, 0.36), (6.16, 0.24), (6.26, 0.04)], 10, m["globe"])
        # Low curved wing brick fence wall stepping outward from pier
        out = 1 if sx > 0 else -1
        b.box((sx + out * 2.40, 0.85, 0.0), (3.40, 1.70, 0.56), m["brick_dark"], solid=True)
        b.box((sx + out * 2.40, 1.76, 0.0), (3.55, 0.16, 0.68), m["limestone"])

    # --- 2. Arched Dark-Steel Open-Web Lattice Arch Anchored to Inner Pier Faces (x = ±4.95 m, Clear of Lamps!) ---
    # Lower arch chord rises from y = 5.10 at inner pier face x = ±4.95 to y = 6.70 at x = 0 (clear >= 5.10 m, center 6.70 m!)
    # Upper arch chord rises from y = 5.95 at x = ±4.95 to y = 8.15 at x = 0!
    ARCH_HALF = 4.95
    N_ARC = 10
    lo_pts = []
    hi_pts = []
    for i in range(N_ARC + 1):
        t = -1.0 + 2.0 * i / N_ARC  # -1..+1
        ax = t * ARCH_HALF
        curve = 1.0 - t * t
        lo_pts.append((ax, 5.15 + 1.55 * curve))
        hi_pts.append((ax, 5.95 + 2.20 * curve))
    # Steel mounting end-plates & vertical arch shoes bolted cleanly onto inner brick pier faces (x = ±4.95, below caps!)
    for sgn in (-1, 1):
        b.box((sgn * ARCH_HALF, 4.70, 0.0), (0.14, 1.20, 0.80), m["steel"])
        for dz in (-0.28, 0.28):
            b.beam((sgn * ARCH_HALF, 4.40, dz), (sgn * ARCH_HALF, 5.95, dz), 0.12, 0.12, m["steel"])
    for i in range(N_ARC):
        x0, y0l = lo_pts[i]
        x1, y1l = lo_pts[i + 1]
        _, y0h = hi_pts[i]
        _, y1h = hi_pts[i + 1]
        for dz in (-0.28, 0.28):
            b.beam((x0, y0l, dz), (x1, y1l, dz), 0.14, 0.14, m["steel"])
            b.beam((x0, y0h, dz), (x1, y1h, dz), 0.16, 0.16, m["steel"])
            b.beam((x0, y0l, dz), (x0, y0h, dz), 0.09, 0.09, m["steel"])
            b.beam((x0, y0l, dz), (x1, y1h, dz), 0.08, 0.08, m["steel_trim"])
        b.beam((x0, y0h, -0.28), (x0, y0h, 0.28), 0.10, 0.10, m["steel"])
    # Large Centered Blank Fairgrounds Name `sign_panel` Mounted Cleanly Proud of the Steel Arch Truss!
    b.box((0.0, 6.65, 0.0), (8.20, 1.50, 0.72), m["steel_trim"], solid=True)
    b.box((0.0, 6.65, 0.38), (7.70, 1.20, 0.06), m["sign_panel"])
    b.box((0.0, 6.65, -0.38), (7.70, 1.20, 0.06), m["sign_panel"])
    # Crown decorative finial crest atop arch center (y = 8.15..9.48 m)
    b.box((0.0, 8.65, 0.0), (0.16, 1.10, 0.16), m["steel"])
    b.seen.lathe((0.0, 0.0), [(9.05, 0.22), (9.28, 0.30), (9.48, 0.06)], 10, m["globe"])

    # --- 3. Classic Fairgrounds Ticket Booth Beside East Pier (x = +9.0, z = +1.8, 2.9 x 2.5 m) ---
    TX, TZ = 9.00, 1.80
    b.box((TX, 0.10, TZ), (3.40, 0.20, 3.00), m["concrete"], solid=True)
    b.box((TX, 0.68, TZ), (2.90, 0.96, 2.50), m["brick"], solid=True)
    b.box((TX, 1.18, TZ), (3.10, 0.12, 2.70), m["counter"])
    for dx in (-1.35, 1.35):
        for dz in (-1.15, 1.15):
            b.box((TX + dx, 1.85, TZ + dz), (0.16, 1.35, 0.16), m["wood"], solid=True)
    b.box((TX, 1.85, TZ), (2.68, 1.28, 2.28), m["glass"], solid=True)
    b.box((TX, 2.62, TZ), (3.10, 0.34, 2.70), m["wood"], solid=True)
    b.box((TX, 2.62, TZ + 1.37), (2.10, 0.26, 0.04), m["sign_panel"])
    # Square-aligned hipped roof with 4 exact eaves parallel to the booth walls (not turned 45 deg!)
    hw, hd, y_eave, y_peak = 1.80, 1.60, 2.78, 3.88
    for part, rmat in ((b.seen, m["roof"]), (b.solid, b.first)):
        v0 = part._v(TX - hw, -(TZ - hd), y_eave)
        v1 = part._v(TX + hw, -(TZ - hd), y_eave)
        v2 = part._v(TX + hw, -(TZ + hd), y_eave)
        v3 = part._v(TX - hw, -(TZ + hd), y_eave)
        r0 = part._v(TX - 0.22, -TZ, y_peak)
        r1 = part._v(TX + 0.22, -TZ, y_peak)
        for verts in (
            (v0, v1, v2, v3),       # soffit underside
            (v0, v1, r1, r0),       # North roof slope
            (v2, v3, r0, r1),       # South roof slope
            (v1, v2, r1),           # East hip
            (v3, v0, r0),           # West hip
        ):
            f = part.bm.faces.new(verts)
            f.material_index = part._slot(rmat)
            f.smooth = False
    b.box((TX, y_peak + 0.04, TZ), (0.50, 0.08, 0.10), m["steel"])

    notes = (
        "Oxgate County Fairgrounds: Main Entrance Gate (`oxgate_fair_gate`, ~20.1 x 4.5 x 9.5 m, "
        "+Z approach). Two limestone-capped red-brick masonry piers with vintage lamp globes flanking "
        "an exact 9.60 m clear driveway at the plinths (overhead clearance >= 5.15 m), spanned by an "
        "arched dark-steel lattice truss anchored cleanly to the inner pier faces clear of the pier "
        "lamps and carrying a double-sided blank name `sign_panel`, plus a brick-and-wood square-"
        "hip-roofed ticket booth beside the East pier. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_fair_gate", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_fair_gate", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
