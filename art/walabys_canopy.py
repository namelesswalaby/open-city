"""Walaby's Travel Center modular forecourt canopy bay (base:walabys_canopy):
24.0 m wide x 14.0 m deep x 6.4 m high maroon-and-gold highway mega-canopy covering
four raised concrete pump islands (8 dispenser berths per bay — tile 10 bays for the
full 80-pump forecourt!), with recessed warm-white under-canopy light troughs, steel
crash bollards, and a `solid-colonly` collision hull on columns and kerbs.

Individual fuel dispensers are exported separately by `art/walabys_pump.py` so cars can
ram and detonate single pumps during pursuits while the overhead steel canopy stands.

Run with: python art/build.py walabys_canopy
Writes mods/base/models/walabys_canopy.glb, art/data/walabys_canopy.json and previews.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def build():
    oc.reset()

    maroon = oc.mat("maroon", "#5c161e", rough=0.45)
    gold = oc.mat("gold", "#e5a428", rough=0.38)
    cream = oc.mat("cream", "#f2eadc", rough=0.55)
    steel = oc.mat("steel", "#68707a", rough=0.48)
    concrete = oc.mat("concrete", "#9a9892", rough=0.90)
    kerb_yellow = oc.mat("hazard", "#d99b24", rough=0.55)
    ceiling = oc.mat("ceiling", "#e8e5dc", rough=0.65)
    lamp = oc.mat("lamp", "#fff5dc", rough=0.18)

    vis = oc.Part("walabys_canopy", (0.0, 0.0, 0.0))
    col = oc.Part("solid-colonly", (0.0, 0.0, 0.0))

    W, D = 24.0, 14.0
    CLEAR_Z, TOP_Z = 5.20, 6.30
    ISLAND_X = (-8.4, -2.8, 2.8, 8.4)  # 4 islands -> 5.6 m dual-lane drive-through bays

    # Four raised concrete pump islands (each holds 2 pumps at y = -2.6 and y = +2.6 -> 8 pumps per bay)
    for ix in ISLAND_X:
        vis.box((ix, 0.0, 0.09), (1.50, 8.60, 0.18), concrete)
        col.box((ix, 0.0, 0.09), (1.50, 8.60, 0.18), concrete)
        # Rounded/bevelled yellow nose crash kerbs & steel U-bollards at both ends
        for sy in (-1, 1):
            vis.box((ix, sy * 4.38, 0.10), (1.46, 0.20, 0.20), kerb_yellow)
            for bx in (-0.44, 0.44):
                vis.box((ix + bx, sy * 4.28, 0.54), (0.11, 0.11, 0.90), kerb_yellow)
            vis.box((ix, sy * 4.28, 0.96), (0.99, 0.11, 0.11), kerb_yellow)
            col.box((ix, sy * 4.28, 0.52), (1.02, 0.18, 0.96), concrete)

        # One supporting column between the two dispensers on each island.
        vis.box((ix, 0.0, CLEAR_Z / 2.0), (0.46, 0.46, CLEAR_Z), steel)
        vis.box((ix, 0.0, 0.65), (0.56, 0.56, 1.12), maroon)
        col.box((ix, 0.0, CLEAR_Z / 2.0), (0.50, 0.50, CLEAR_Z), concrete)
        for py in (-2.4, 2.4):
            col.box((ix, py, 1.28), (1.0, 0.64, 2.2), concrete)

    # Main overhead canopy deck, bright white soffit ceiling, and recessed LED light troughs
    vis.box((0.0, 0.0, (CLEAR_Z + TOP_Z) / 2.0), (W - 0.30, D - 0.30, TOP_Z - CLEAR_Z - 0.12), steel)
    vis.box((0.0, 0.0, CLEAR_Z + 0.03), (W - 0.40, D - 0.40, 0.06), ceiling)
    col.box((0.0, 0.0, (CLEAR_Z + TOP_Z) / 2.0), (W, D, TOP_Z - CLEAR_Z), concrete)

    # Maroon fascia wrap with bold gold racing stripe & cream crown trim on all 4 sides
    vis.box((0.0, -D / 2.0 + 0.12, (CLEAR_Z + TOP_Z) / 2.0), (W, 0.24, TOP_Z - CLEAR_Z), maroon)
    vis.box((0.0, D / 2.0 - 0.12, (CLEAR_Z + TOP_Z) / 2.0), (W, 0.24, TOP_Z - CLEAR_Z), maroon)
    vis.box((-W / 2.0 + 0.12, 0.0, (CLEAR_Z + TOP_Z) / 2.0), (0.24, D - 0.48, TOP_Z - CLEAR_Z), maroon)
    vis.box((W / 2.0 - 0.12, 0.0, (CLEAR_Z + TOP_Z) / 2.0), (0.24, D - 0.48, TOP_Z - CLEAR_Z), maroon)

    # Gold mid-band & cream upper lip around perimeter fascia
    for fy in (-D / 2.0 - 0.01, D / 2.0 + 0.01):
        vis.box((0.0, fy, CLEAR_Z + 0.26), (W + 0.04, 0.03, 0.20), gold)
        vis.box((0.0, fy, TOP_Z - 0.08), (W + 0.04, 0.03, 0.12), cream)
    for fx in (-W / 2.0 - 0.01, W / 2.0 + 0.01):
        vis.box((fx, 0.0, CLEAR_Z + 0.26), (0.03, D + 0.04, 0.20), gold)
        vis.box((fx, 0.0, TOP_Z - 0.08), (0.03, D + 0.04, 0.12), cream)

    # Under-canopy glowing light bays over every drive lane
    for lx in (-11.0, -5.6, 0.0, 5.6, 11.0):
        for ly in (-3.2, 3.2):
            vis.box((lx, ly, CLEAR_Z - 0.01), (1.80, 0.55, 0.04), lamp)

    # Markers for 8 `base:walabys_pump` dispensers per canopy bay (2 per island)
    idx = 0
    for ix in ISLAND_X:
        for py in (-2.4, 2.4):
            oc.marker(f"pump_{idx}", (ix, py, 0.18))
            idx += 1

    record = oc.export("walabys_canopy", [vis, col], notes=(
        "Walaby's modular 24 m x 14 m x 6.3 m highway forecourt canopy covering 4 islands / 8 pump "
        "markers (tile 10 bays for 80 pumps). Maroon & gold fascia, under-canopy lamps, solid-colonly."
    ))
    oc.preview("walabys_canopy", record["size_m"], shots=(("front", 32, 16), ("side", 115, 14)), middle=(0, 0, 2.8))


build()
