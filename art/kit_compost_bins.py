"""Branches Public Places — Garden (29/36, <= 1500 tris, ONE SEEN PART):
Three-bay slatted timber compost bins (`kit_compost_bins`).

Three aerated slatted cedar compost bays in a row (1.20 m each, 3.64 m overall width,
1.10 m deep, 1.04 m high) with removable drop-in front slats, blank bay marker plaques
along the rear top rail, a rich layered organic compost heap mounded in the left bay,
a low settled bed in the middle bay, and spare slats leaning beside the open right bay.
Origin on floor/ground at middle, +Z garden front. Every member >= 3 cm. No words or logos.
Solid: the back board, and a plain box for each of the four walls between and beside the bays; the bays stay open (card Q20).

Run with:  python3 art/build.py kit_compost_bins
Writes mods/base/models/kit_compost_bins.glb and art/data/kit_compost_bins.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7a5637",           # main vertical posts & slats
    "cedar_light": "#916b47",     # removable front slats & top weather rail
    "steel": "#343b42",           # front slat-channel brackets & tool head
    "compost_dark": "#332418",    # dark finished compost & heap base
    "leaf_litter": "#69512f",     # dried leaves & straw topping the active heap
    "green_scraps": "#486b3a",    # fresh garden clippings on top of heap
    "sign_panel": "#f2ece0",      # three blank bay marker plates along rear rail
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role == "steel" else (0.38 if role == "sign_panel" else 0.90))
         for role, c in COLOURS.items()}
    b = Build("kit_compost_bins")
    b.first = m["cedar"]

    # --- 1. Eight Vertical Cedar Corner & Bay-Divider Posts (3 bays x 1.20 m = 3.60 m) ---
    post_xs = (-1.78, -0.59, 0.59, 1.78)
    for px in post_xs:
        b.box((px, 0.52, -0.50), (0.09, 1.04, 0.09), m["cedar"])      # rear post
        b.box((px, 0.49, 0.50), (0.09, 0.98, 0.09), m["cedar"])       # front post
        # Dark steel front slat-guide cleats on inside faces of front posts.
        b.box((px, 0.46, 0.445), (0.11, 0.88, 0.032), m["steel"])

    # --- 2. Aerated Horizontal Slatted Walls (5 slats high with 5 cm air gaps) ---
    slat_ys = (0.12, 0.30, 0.48, 0.66, 0.84)
    # Continuous rear slatted wall across all three bays.
    for sy in slat_ys:
        b.box((0.0, sy, -0.52), (3.62, 0.13, 0.036), m["cedar"])
    # Four side & divider slatted walls separating the three 1.20 m bays.
    for px in post_xs:
        for sy in slat_ys:
            b.box((px, sy, 0.0), (0.038, 0.13, 0.94), m["cedar"])
    # Top rear cap rail + three blank bay-marker plaques mounted above each bay.
    b.box((0.0, 1.055, -0.50), (3.68, 0.042, 0.12), m["cedar_light"])
    bay_xs = (-1.185, 0.0, 1.185)
    for bx in bay_xs:
        b.box((bx, 1.15, -0.50), (0.30, 0.17, 0.036), m["cedar"])
        b.box((bx, 1.15, -0.478), (0.24, 0.12, 0.032), m["sign_panel"])

    # --- 3. Removable Front Drop-in Slats per Bay ---
    # Bay 1 (left, active heap): 3 front slats seated.
    for sy in (0.12, 0.30, 0.48):
        b.box((bay_xs[0], sy, 0.485), (1.12, 0.13, 0.034), m["cedar_light"])
    # Bay 2 (center, curing): 4 front slats seated.
    for sy in (0.12, 0.30, 0.48, 0.66):
        b.box((bay_xs[1], sy, 0.485), (1.12, 0.13, 0.034), m["cedar_light"])
    # Bay 3 (right, open/ready): 1 bottom retainer slat seated + 2 spare slats leaning flat against right wall.
    b.box((bay_xs[2], 0.12, 0.485), (1.12, 0.13, 0.034), m["cedar_light"])
    b.beam((1.96, 0.02, -0.14), (1.82, 0.92, -0.14), 0.14, 0.034, m["cedar_light"])
    b.beam((1.98, 0.02, 0.08), (1.83, 0.90, 0.08), 0.14, 0.034, m["cedar_light"])

    # --- 4. Organic Compost Heap in Bay 1 (left) & Settled Finished Humus in Bay 2 (center) ---
    # Bay 1: organically twisted multi-band tapered compost heap (dark base -> leaves -> fresh clippings).
    b.box((bay_xs[0], 0.20, -0.02), (1.10, 0.40, 0.90), m["compost_dark"])
    b.seen.lathe((bay_xs[0], 0.04),
                 [(0.34, 0.52), (0.52, 0.44), (0.68, 0.30), (0.81, 0.16), (0.88, 0.0)],
                 7,
                 [m["compost_dark"], m["leaf_litter"], m["leaf_litter"], m["green_scraps"]],
                 turn=18.0, lean=(0.06, 0.08), squash=(1.04, 0.86))
    b.seen.lathe((bay_xs[0] + 0.18, -0.08),
                 [(0.36, 0.32), (0.50, 0.24), (0.62, 0.12), (0.68, 0.0)],
                 6, [m["compost_dark"], m["leaf_litter"], m["green_scraps"]],
                 turn=22.0, squash=(0.95, 0.85))
    # Bay 2: low settled bed of dark cured compost with a gentle organic swell.
    b.box((bay_xs[1], 0.15, -0.02), (1.10, 0.30, 0.90), m["compost_dark"])
    b.seen.lathe((bay_xs[1] + 0.04, 0.06),
                 [(0.26, 0.44), (0.35, 0.28), (0.41, 0.0)],
                 7, m["compost_dark"], turn=15.0, squash=(1.08, 0.88))

    # --- 5. Solid: the back board to its rail's top, and the four walls; no slat, heap or bay ---
    b.hit((0.0, 0.538, -0.50), (3.68, 1.076, 0.12))
    for px in post_xs:
        b.hit((px, 0.4525, 0.0525), (0.09, 0.905, 0.985))

    notes = (
        "Branches Garden (29/36): Three slatted timber compost bins (`kit_compost_bins`, "
        "3.80 x 1.10 x 1.24 m, +Z front, <= 1500 tris). Three 1.20 m aerated cedar bays in a "
        "row with removable front slats, blank bay marker plaques, an active layered compost "
        "heap in the left bay, cured humus in the center bay, and spare slats leaning at right. "
        "Solid: the back board and the four side walls."
    )
    record = oc.export("kit_compost_bins", [b.seen, b.solid], notes=notes)
    oc.preview("kit_compost_bins", record["size_m"],
               shots=(("front", 28, 22), ("back", 208, 22)),
               middle=bl((0.0, 0.55, 0.0)))


if __name__ == "__main__":
    build()
