"""Walaby's Road Stop (Exit 204) — Unified Semi-Capable Mega-Forecourt (`walabys_forecourt`).

Design sheet: staging/gemini/design_walabys_overhaul.md
Replaces the six disconnected `walabys_fuel` / `walabys_fuel_pair` squares with ONE
monumental `156.0 x 44.0 x 10.6 m` maroon-and-gold travel-center forecourt canopy:
  * Site anchor: square (8, 53), world center (800, 5300), zero rotation
    (spans x = 722..878, z = 5278..5322; other 5 fuel squares become `base:walabys_apron`).
  * 16 parallel raised concrete pump islands (1.60 x 32.0 x 0.18 m) spaced 9.20 m
    center-to-center -> **7.60 m clear curb-to-curb** lanes between every pair of islands
    (effortless semi-truck drive-through) and **5.40 m clear underside height**.
  * 64 `base:walabys_pump` markers (`pump_00`..`pump_63`, 4 per island at z = ±11.4, ±3.8,
    y = 0.18 m -> 128 fuelling berths under ONE continuous roof).
  * Central transverse gable monitor (`36 x 44 m`, ridge `10.6 m`) tying both north
    (highway-facing) and south (store-facing) `WALABY'S` / `EXIT 204` geometric-stroke
    pediments into one real architectural roof structure.
  * 2 parts: `walabys_forecourt` + `solid-colonly` (islands, bollards, columns, roof deck).

Run with:  python3 art/build.py walabys_forecourt
Writes mods/base/models/walabys_forecourt.glb and art/data/walabys_forecourt_*.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
import oc_game as og
import strokes

COLOURS = {
    "maroon": "#5c161e",
    "maroon_dark": "#420f15",
    "gold": "#e5a428",
    "cream": "#f2eadc",
    "sandstone": "#c7b89e",
    "steel": "#5c646e",
    "roof_slate": "#41464d",
    "concrete": "#9a9892",
    "hazard": "#d99b24",
    "ceiling": "#ece8df",
    "lamp": "#fff3d1",
}


def _paint_sign(b, mat, text, centre, right, width, height):
    unit = strokes.fit(text, width, height / 6.0)
    strokes.paint(b, mat, text, centre, right, unit, max(0.06, unit * 0.88))


def build():
    oc.reset()
    shiny = ("gold", "lamp", "steel")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.82) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("lamp", (1.00, 0.92, 0.72, 1.0), 1.65),
        ("gold", (0.98, 0.74, 0.22, 1.0), 0.35),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = og.Build("walabys_forecourt")
    b.first = m["maroon"]

    # ---- Forecourt Dimensions (game coords: +X east, +Y up, +Z south/store, -Z north/highway) ----
    W = 156.0           # X: -78.0 .. +78.0
    D = 44.0            # Z: -22.0 .. +22.0
    CLEAR_Y = 5.40      # 5.40 m clear underside height (1.30 m above a 4.1 m semi trailer!)
    FASCIA_TOP = 6.85   # top of continuous perimeter maroon fascia
    ISLAND_N = 16
    PITCH = 9.20        # 9.20 m c/c - 1.60 m island = 7.60 m clear semi-capable drive lanes!
    ISLAND_XS = [-0.5 * (ISLAND_N - 1) * PITCH + i * PITCH for i in range(ISLAND_N)]
    PUMP_ZS = (-11.4, -3.8, 3.8, 11.4)
    COL_ZS = (-7.6, 7.6)

    # ---- 1. Sixteen Semi-Capable Raised Concrete Pump Islands, Crash Bollards & Columns ----
    idx = 0
    for ix in ISLAND_XS:
        # Raised concrete island (1.60 x 32.0 x 0.18 m)
        b.box((ix, 0.09, 0.0), (1.60, 0.18, 32.0), m["concrete"], solid=True)
        # Yellow safety nose kerbs & solid twin-post crash guards at both ends (z = ±16.0)
        for sz in (-1.0, 1.0):
            b.box((ix, 0.11, sz * 16.12), (1.54, 0.22, 0.24), m["hazard"])
            b.box((ix - 0.44, 0.56, sz * 15.88), (0.14, 0.94, 0.14), m["hazard"], solid=True)
            b.box((ix + 0.44, 0.56, sz * 15.88), (0.14, 0.94, 0.14), m["hazard"], solid=True)
        # Two structural steel columns per island at z = -7.6 and +7.6 (clear of all 4 pumps!)
        for cz in COL_ZS:
            b.box((ix, 0.56, cz), (0.80, 0.96, 0.80), m["sandstone"], solid=True)
            b.box((ix, 1.80, cz), (0.64, 1.52, 0.64), m["maroon"])
            b.box((ix, 3.98, cz), (0.48, 2.84, 0.48), m["steel"], solid=True)
        # Four breakable `walabys_pump` markers along each island (64 total!)
        for pz in PUMP_ZS:
            oc.marker(f"pump_{idx:02d}", og.bl((ix, 0.18, pz)))
            idx += 1

    # ---- 2. Continuous Monumental Canopy Deck, Bright Soffit Ceiling & Structural Girders ----
    b.box((0.0, 6.18, 0.0), (W - 0.50, 1.32, D - 0.50), m["steel"], solid=True)
    b.box((0.0, CLEAR_Y + 0.05, 0.0), (W - 0.60, 0.10, D - 0.60), m["ceiling"])
    for cz in COL_ZS:
        b.box((0.0, CLEAR_Y - 0.07, cz), (W - 2.0, 0.20, 0.36), m["maroon_dark"])

    # Shallow crowned dark-slate metal roof deck above fascia (y = 6.85..7.70)
    b.seen.prism(
        (0.0, 0.0, FASCIA_TOP, W - 0.8, D - 0.8),
        (0.0, 0.0, FASCIA_TOP + 0.85, W - 18.0, D - 16.0),
        m["roof_slate"],
    )
    b.solid.prism(
        (0.0, 0.0, FASCIA_TOP, W - 0.8, D - 0.8),
        (0.0, 0.0, FASCIA_TOP + 0.85, W - 18.0, D - 16.0),
        b.first,
    )
    b.box((0.0, FASCIA_TOP + 0.90, 0.0), (W - 18.0, 0.16, 0.50), m["gold"])

    # ---- 3. Bold Maroon Perimeter Fascia with Gold Racing Stripe & Cream Crown ----
    f_mid = 0.5 * (CLEAR_Y + FASCIA_TOP)
    f_h = FASCIA_TOP - CLEAR_Y
    for sz in (-1.0, 1.0):
        b.box((0.0, f_mid, sz * (D / 2.0 - 0.16)), (W, f_h, 0.32), m["maroon"], solid=True)
        b.box((0.0, CLEAR_Y + 0.30, sz * (D / 2.0 + 0.04)), (W + 0.12, 0.22, 0.08), m["gold"])
        b.box((0.0, FASCIA_TOP - 0.10, sz * (D / 2.0 + 0.05)), (W + 0.16, 0.18, 0.10), m["cream"])
    for sx in (-1.0, 1.0):
        b.box((sx * (W / 2.0 - 0.16), f_mid, 0.0), (0.32, f_h, D - 0.64), m["maroon"], solid=True)
        b.box((sx * (W / 2.0 + 0.04), CLEAR_Y + 0.30, 0.0), (0.08, 0.22, D + 0.12), m["gold"])
        b.box((sx * (W / 2.0 + 0.05), FASCIA_TOP - 0.10, 0.0), (0.10, 0.18, D + 0.16), m["cream"])

    # ---- 4. Recessed Under-Canopy Warm LED Light Troughs Over Every Single Drive Lane ----
    lane_xs = [-0.5 * ISLAND_N * PITCH + i * PITCH for i in range(ISLAND_N + 1)]
    for lx in lane_xs:
        for lz in (-9.2, 9.2):
            b.box((lx, CLEAR_Y - 0.02, lz), (1.10, 0.06, 11.2), m["lamp"])

    # ---- 5. Central Transverse Gable Monitor Roof & Dual `WALABY'S` Marquee Pediments ----
    MON_W = 36.0
    MON_EAVE = 8.40
    MON_RIDGE = 10.75
    # Raised maroon monitor box spanning Z: -21.85..+21.85 (y = 6.85..8.40)
    b.box((0.0, 0.5 * (FASCIA_TOP + MON_EAVE), 0.0), (MON_W, MON_EAVE - FASCIA_TOP, D - 0.30), m["maroon"], solid=True)
    # Pitched dark-slate transverse gable roof (flush Z: -21.85..+21.85 so signage at ±22.10 sits cleanly proud!)
    b.gable((0.0, MON_EAVE, 0.0), (MON_W + 1.2, D - 0.30), MON_RIDGE - MON_EAVE, m["roof_slate"], ridge="z", ends=m["maroon"], solid=True)
    # Gold roof ridge cap & cream gable rake trim on both highway (-Z) and store (+Z) faces
    b.box((0.0, MON_RIDGE + 0.08, 0.0), (0.55, 0.20, D + 0.4), m["gold"])
    for sz in (-1.0, 1.0):
        bz = sz * (D / 2.0 + 0.04)
        b.beam((-MON_W / 2.0 - 0.6, MON_EAVE - 0.06, bz), (0.0, MON_RIDGE + 0.04, bz), 0.20, 0.26, m["cream"])
        b.beam((MON_W / 2.0 + 0.6, MON_EAVE - 0.06, bz), (0.0, MON_RIDGE + 0.04, bz), 0.20, 0.26, m["cream"])
        # Framed marquee band on both monitor gable faces (proud at z = ±22.02, letters at ±22.14)
        face_z = sz * (D / 2.0 + 0.02)
        b.box((0.0, FASCIA_TOP + 0.14, face_z), (MON_W - 0.8, 0.14, 0.08), m["gold"])
        # Flanking diagonal gold & cream speed chevrons
        for sx in (-1.0, 1.0):
            for k, cmat in enumerate((m["gold"], m["cream"])):
                x0 = sx * (11.6 + k * 1.15)
                x1 = sx * (12.4 + k * 1.15)
                b.beam((x0, FASCIA_TOP + 0.34, face_z + sz * 0.06), (x1, MON_EAVE + 0.22, face_z + sz * 0.06), 0.10, 0.34, cmat)
        # Crisp 3D geometric `WALABY'S` lettering strictly proud of gable face (zero clipping!)
        right = (1.0, 0.0) if sz > 0 else (-1.0, 0.0)
        _paint_sign(b, m["lamp"], "WALABY'S", (0.0, 8.05, face_z + sz * 0.12), right, 18.2, 1.72)
        # Clean sub-header `EXIT 204` on lower fascia below `WALABY'S`
        _paint_sign(b, m["cream"], "EXIT 204", (0.0, f_mid + 0.12, sz * (D / 2.0 + 0.10)), right, 8.2, 0.60)

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes=(
            "Walaby's Road Stop unified semi-capable highway forecourt canopy (156 x 44 x 10.9 m, "
            "5.40 m clear underside height, 16 islands at 9.20 m centers = 7.60 m clear lanes, "
            "64 pump markers pump_00..pump_63, transverse gable monitor with 3D WALABY'S & EXIT 204)."
        ),
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"], shots=(("front", 28, 7), ("back", 208, 7)), middle=(0.0, 0.0, 4.5))


if __name__ == "__main__":
    build()
