"""Branches Public Places — Station Level (21/36, <= 1500 tris, ONE SEEN PART):
Branches gift-shop display shelves and till counter (`kit_branches_gift_shelves`).

Two freestanding oak-and-steel gift display shelf units (spaced for a 0.84 m clear browsing
aisle) stocked with deep-green enamel mugs, folded valley hiking maps, wooden postcard racks,
and vinyl/book sleeves as simple shapes, paired with a matching Branches green-and-oak till
counter with register and countertop postcard stand. Origin on floor at middle, +Z front.
No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_branches_gift_shelves
Writes mods/base/models/kit_branches_gift_shelves.glb and art/data/kit_branches_gift_shelves.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "oak": "#856242",            # warm oak shelves, counter panels & wooden postcards
    "branches_green": "#254a43", # Branches deep green enamel mugs & counter base
    "brass": "#bd944c",          # counter trim & postcard rack dividers
    "terrazzo": "#dad5c9",       # till countertop
    "steel": "#323940",          # dark steel shelf uprights & till register
    "map_cream": "#ebe3cf",      # folded valley hiking maps & cream postcards
    "map_sage": "#6a8468",       # folded trail maps (sage cover)
    "sleeve_rust": "#a85c40",    # gift books / 7-inch vinyl sleeves
    "sleeve_navy": "#3b5064",    # guidebooks / vinyl sleeves
}


def shelf_unit(b, m, cx, cz):
    """Freestanding double-sided 0.88 x 0.54 x 1.48 m oak-and-steel display gondola."""
    # Base plinth & four steel corner uprights + central spine divider.
    b.box((cx, 0.08, cz), (0.88, 0.16, 0.54), m["branches_green"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((cx + sx * 0.41, 0.80, cz + sz * 0.24), (0.045, 1.36, 0.045), m["steel"])
    b.box((cx, 0.80, cz), (0.84, 1.28, 0.04), m["oak"])  # center spine board
    # Four warm oak shelves (y = 0.18, 0.58, 0.98, 1.38) + brass top header strip.
    for y in (0.18, 0.58, 0.98, 1.38):
        b.box((cx, y, cz), (0.86, 0.04, 0.50), m["oak"])
    b.box((cx, 1.46, cz), (0.88, 0.04, 0.08), m["brass"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "brass" else (0.50 if role in ("steel", "terrazzo") else 0.84))
         for role, c in COLOURS.items()}
    b = Build("kit_branches_gift_shelves", solid_name=None)
    b.first = m["oak"]

    # --- 1. Freestanding Shelf Unit A (Left, x = -1.42, z = +0.20): Mugs, Maps & Postcards ---
    UX1, UZ = -1.42, 0.20
    shelf_unit(b, m, UX1, UZ)
    # Row of deep-green enamel coffee mugs on mid shelf (+Z front & -Z back).
    for dx in (-0.28, -0.10, 0.08, 0.26):
        b.box((UX1 + dx, 0.66, UZ + 0.14), (0.10, 0.11, 0.10), m["branches_green"])
        b.box((UX1 + dx, 0.66, UZ - 0.14), (0.10, 0.11, 0.10), m["branches_green"])
    # Folded valley hiking map stacks on upper shelf (+Z & -Z).
    for dx, role in ((-0.26, "map_cream"), (-0.08, "map_sage"), (0.10, "map_cream"), (0.28, "map_sage")):
        b.box((UX1 + dx, 1.11, UZ + 0.13), (0.12, 0.22, 0.05), m["map_cream" if role == "map_cream" else "map_sage"])
        b.box((UX1 + dx, 1.11, UZ - 0.13), (0.12, 0.22, 0.05), m[role])
    # Slanted tiered postcard rack on top shelf (y = 1.40 .. 1.62).
    b.box((UX1, 1.46, UZ), (0.72, 0.12, 0.16), m["steel"])
    for dx, role in ((-0.24, "map_cream"), (-0.08, "oak"), (0.08, "map_cream"), (0.24, "oak")):
        b.box((UX1 + dx, 1.54, UZ + 0.08), (0.12, 0.18, 0.036), m[role])
    # Lower shelf gift boxes.
    for dx in (-0.22, 0.18):
        b.box((UX1 + dx, 0.30, UZ + 0.12), (0.28, 0.18, 0.18), m["sleeve_rust"])

    # --- 2. Freestanding Shelf Unit B (Center, x = +0.26, z = +0.20; 0.80 m clear aisle!) ---
    UX2 = 0.26
    shelf_unit(b, m, UX2, UZ)
    # Gift books & 7-inch vinyl sleeve bins on upper shelf.
    for dx, role in ((-0.26, "sleeve_navy"), (-0.08, "sleeve_rust"), (0.10, "sleeve_navy"), (0.28, "sleeve_rust")):
        b.box((UX2 + dx, 1.11, UZ + 0.13), (0.14, 0.22, 0.06), m[role])
        b.box((UX2 + dx, 1.11, UZ - 0.13), (0.14, 0.22, 0.06), m[role])
    # Folded trail maps & enamel mugs on mid shelf.
    for dx in (-0.26, -0.08, 0.10, 0.28):
        b.box((UX2 + dx, 0.70, UZ + 0.13), (0.12, 0.20, 0.05), m["map_sage"])
        b.box((UX2 + dx, 0.66, UZ - 0.14), (0.10, 0.11, 0.10), m["branches_green"])
    # Postcard rack on top shelf of Unit B.
    b.box((UX2, 1.46, UZ), (0.72, 0.12, 0.16), m["steel"])
    for dx, role in ((-0.24, "oak"), (-0.08, "map_cream"), (0.08, "oak"), (0.24, "map_cream")):
        b.box((UX2 + dx, 1.54, UZ + 0.08), (0.12, 0.18, 0.036), m[role])
    # Lower shelf rolled maps / gift stock.
    for dx in (-0.22, 0.18):
        b.box((UX2 + dx, 0.30, UZ + 0.12), (0.28, 0.18, 0.18), m["sleeve_navy"])

    # --- 3. Gift-Shop Till Counter (Right, x = +1.76, z = -0.35; 0.90+ m clear walkway) ---
    TX, TZ = 1.76, -0.35
    b.box((TX, 0.06, TZ), (1.26, 0.12, 0.64), m["steel"])
    b.box((TX, 0.54, TZ), (1.30, 0.84, 0.68), m["branches_green"])
    b.box((TX, 0.54, TZ + 0.34), (1.14, 0.70, 0.04), m["oak"])
    b.box((TX, 0.92, TZ + 0.35), (1.32, 0.04, 0.04), m["brass"])
    b.box((TX, 0.99, TZ + 0.02), (1.36, 0.06, 0.76), m["terrazzo"])
    # Compact cash till + card pad + countertop spinning postcard rack.
    b.box((TX - 0.16, 1.07, TZ - 0.04), (0.38, 0.10, 0.32), m["steel"])
    b.box((TX - 0.16, 1.24, TZ - 0.06), (0.32, 0.22, 0.05), m["steel"])
    b.box((TX + 0.14, 1.045, TZ + 0.16), (0.14, 0.05, 0.18), m["steel"])
    # Countertop spinning postcard rack (right corner of till).
    RX = TX + 0.46
    b.box((RX, 1.04, TZ + 0.10), (0.16, 0.04, 0.16), m["brass"])
    b.box((RX, 1.28, TZ + 0.10), (0.04, 0.44, 0.04), m["brass"])
    for sz in (-1, 1):
        b.box((RX, 1.32, TZ + 0.10 + sz * 0.06), (0.14, 0.30, 0.036), m["map_cream"])
    for sx in (-1, 1):
        b.box((RX + sx * 0.06, 1.32, TZ + 0.10), (0.036, 0.30, 0.14), m["oak"])

    notes = (
        "Branches Station Level (21/36): Branches gift-shop shelves & till counter "
        "(`kit_branches_gift_shelves`, ~4.30 x 1.22 x 1.63 m, +Z visitor front, <= 1500 tris). "
        "Two freestanding oak-and-steel display units (0.80 m clear aisle) stocked with deep-green "
        "enamel mugs, folded valley hiking maps, vinyl/book sleeves & tiered postcard racks, plus "
        "a matching Branches green-and-oak till counter with register and countertop postcard stand."
    )
    record = oc.export("kit_branches_gift_shelves", [b.seen], notes=notes)
    oc.preview("kit_branches_gift_shelves", record["size_m"],
               shots=(("front", 28, 16), ("back", 208, 16)),
               middle=bl((0.20, 0.80, 0.0)))


if __name__ == "__main__":
    build()
