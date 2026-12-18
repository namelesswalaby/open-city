"""Branches Public Places — Station Level (20/36, <= 1500 tris, ONE SEEN PART):
Overlook Cafe & Bakery counter (`kit_branches_cafe_counter`).

3.60 m cafe counter (+Z visitor side) in warm oak, Branches deep green, brushed brass,
and pale terrazzo with a brass footrail, a slanted glass bakery case stocked with pastries,
a dual-group espresso & coffee machine with stacked mugs and till, an overhead stanchion-
mounted blank menu board (`sign_panel`), and two high bar stools on the visitor side.
Origin on floor at middle, +Z front. No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_branches_cafe_counter
Writes mods/base/models/kit_branches_cafe_counter.glb and art/data/kit_branches_cafe_counter.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "oak": "#856242",           # warm oak counter front, trays & stool seats
    "branches_green": "#254a43",# Branches architectural green framing & espresso housing
    "brass": "#bd944c",         # footrail, trim & menu board edging
    "terrazzo": "#dad5c9",      # pale stone cafe countertop
    "steel": "#323940",         # dark steel frames, stool legs & till
    "stainless": "#b8c0c4",     # espresso machine deck, drip tray & coffee urn
    "glass": "#a6c2c6",         # bakery display case glazing
    "pastry": "#c28848",        # scones, loaves & cider donuts in bakery case
    "mug": "#f0eadc",           # stacked warm-ivory coffee mugs
    "sign_panel": "#f2ece0",    # blank overhead menu board
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.18 if role == "glass" else (0.34 if role in ("brass", "stainless", "sign_panel") else (0.50 if role in ("steel", "terrazzo") else 0.85)))
         for role, c in COLOURS.items()}
    b = Build("kit_branches_cafe_counter", solid_name=None)
    b.first = m["oak"]

    # --- 1. 3.60 m Cafe Counter with Overhanging Customer Ledge & Brass Footrail ---
    CZ = 0.05
    b.box((0.0, 0.06, CZ - 0.02), (3.52, 0.12, 0.66), m["steel"])
    b.box((0.0, 0.54, CZ), (3.56, 0.86, 0.70), m["branches_green"])
    for x in (-1.16, 0.0, 1.16):
        b.box((x, 0.54, CZ + 0.345), (1.02, 0.72, 0.04), m["oak"])
    b.box((0.0, 0.93, CZ + 0.36), (3.58, 0.04, 0.04), m["brass"])
    # Countertop overhanging +0.20 m on +Z visitor side for bar seating (y = 0.97 .. 1.03 m).
    b.box((0.0, 1.00, CZ + 0.08), (3.66, 0.06, 0.92), m["terrazzo"])
    # Brass customer footrail along front base.
    b.box((0.0, 0.22, CZ + 0.48), (3.44, 0.04, 0.04), m["brass"])
    for x in (-1.40, 0.0, 1.40):
        b.box((x, 0.22, CZ + 0.41), (0.04, 0.04, 0.14), m["brass"])

    # --- 2. Glass Bakery Display Case (left side, x = -1.02, width 1.24 m) ---
    BX = -1.02
    b.box((BX, 1.055, CZ + 0.08), (1.24, 0.05, 0.62), m["steel"])         # case base tray
    b.box((BX, 1.60, CZ - 0.04), (1.24, 0.04, 0.38), m["steel"])          # top cap glass rail
    for sx in (-1, 1):
        b.box((BX + sx * 0.60, 1.33, CZ - 0.20), (0.04, 0.56, 0.04), m["steel"])
        b.beam((BX + sx * 0.60, 1.06, CZ + 0.36), (BX + sx * 0.60, 1.60, CZ + 0.14), 0.04, 0.04, m["steel"])
        # Side glass cheeks.
        b.box((BX + sx * 0.60, 1.32, CZ + 0.04), (0.032, 0.50, 0.46), m["glass"])
    # Slanted front glass display face (thickness 3.4 cm, clean angled slab).
    b.slab([(BX - 0.58, CZ + 0.14), (BX + 0.58, CZ + 0.14),
            (BX + 0.58, CZ + 0.36), (BX - 0.58, CZ + 0.36)],
           1.06, 1.61, m["glass"],
           bottom_y=[1.57, 1.57, 1.06, 1.06],
           top_y=[1.61, 1.61, 1.10, 1.10])
    # Two interior pastry display trays stocked with scones, loaves & cider donuts.
    b.box((BX, 1.14, CZ + 0.06), (1.12, 0.036, 0.46), m["oak"])
    b.box((BX, 1.36, CZ + 0.01), (1.12, 0.036, 0.34), m["oak"])
    for px in (-1.42, -1.16, -0.90, -0.64):
        b.box((px, 1.195, CZ + 0.08), (0.16, 0.08, 0.14), m["pastry"])
        b.box((px, 1.41, CZ + 0.02), (0.14, 0.07, 0.12), m["pastry"])

    # --- 3. Till + Commercial Espresso & Coffee Machine (center & right of counter) ---
    # Compact cafe till & tip jar at center (x = -0.02).
    b.box((-0.02, 1.08, CZ + 0.02), (0.34, 0.10, 0.30), m["steel"])
    b.box((-0.02, 1.24, CZ + 0.02), (0.28, 0.20, 0.05), m["steel"])
    # Dual-group espresso machine (x = +0.78, y = 1.03 .. 1.54 m).
    EX = 0.78
    b.box((EX, 1.06, CZ - 0.06), (0.72, 0.06, 0.46), m["stainless"])      # drip tray & base
    b.box((EX, 1.29, CZ - 0.18), (0.70, 0.44, 0.24), m["branches_green"]) # rear boiler chassis
    b.box((EX, 1.44, CZ - 0.04), (0.72, 0.14, 0.44), m["stainless"])      # upper group hood
    for gx in (EX - 0.18, EX + 0.18):
        b.box((gx, 1.34, CZ + 0.06), (0.10, 0.10, 0.12), m["steel"])      # group heads
    # Stacked warm-ivory coffee mugs on top warming deck + tall insulated drip urn beside it.
    for mx in (EX - 0.20, EX - 0.04, EX + 0.12):
        b.box((mx, 1.56, CZ - 0.08), (0.10, 0.10, 0.10), m["mug"])
    b.box((1.42, 1.24, CZ - 0.10), (0.24, 0.42, 0.24), m["stainless"])    # drip coffee urn
    b.box((1.42, 1.47, CZ - 0.10), (0.26, 0.05, 0.26), m["steel"])

    # --- 4. Overhead Stanchion-Mounted Blank Menu Board (1.60 x 0.72 m `sign_panel`) ---
    for sx in (-1, 1):
        b.box((sx * 0.88, 1.80, CZ - 0.34), (0.055, 1.56, 0.055), m["steel"])
        b.box((sx * 0.88, 1.09, CZ - 0.34), (0.09, 0.12, 0.09), m["brass"])
    b.box((0.0, 2.28, CZ - 0.31), (1.72, 0.80, 0.07), m["branches_green"])
    b.box((0.0, 2.68, CZ - 0.29), (1.74, 0.036, 0.09), m["brass"])
    b.box((0.0, 1.88, CZ - 0.29), (1.74, 0.036, 0.09), m["brass"])
    b.box((0.0, 2.28, CZ - 0.26), (1.60, 0.70, 0.032), m["sign_panel"])

    # --- 5. Two High Cafe Stools on +Z Visitor Side (x = +0.52 and +1.28, z = +0.86) ---
    SZ = 0.86
    for sx in (0.52, 1.28):
        # Four tapered dark-steel legs + brass cross footrests.
        for dx in (-0.16, 0.16):
            for dz in (-0.16, 0.16):
                b.beam((sx + dx * 1.15, 0.0, SZ + dz * 1.15), (sx + dx * 0.88, 0.70, SZ + dz * 0.88),
                       0.038, 0.038, m["steel"])
        b.box((sx, 0.24, SZ + 0.16), (0.34, 0.034, 0.034), m["brass"])
        b.box((sx, 0.24, SZ - 0.16), (0.34, 0.034, 0.034), m["brass"])
        # Warm oak round/octagonal bar-stool seat & low curved green backrest.
        b.seen.disc(bl((sx, 0.73, SZ)), 0.21, 0.06, m["oak"], axis="z", sides=8)
        b.box((sx, 0.88, SZ + 0.18), (0.34, 0.14, 0.05), m["branches_green"])
        for dx in (-0.12, 0.12):
            b.box((sx + dx, 0.80, SZ + 0.18), (0.036, 0.16, 0.036), m["steel"])

    notes = (
        "Branches Station Level (20/36): Overlook Cafe & Bakery counter (`kit_branches_cafe_counter`, "
        "~3.66 x 1.66 x 2.68 m, +Z visitor front, <= 1500 tris). 3.60 m oak-and-green counter with "
        "brass footrail & terrazzo bar ledge, slanted glass bakery case stocked with pastries, "
        "dual-group espresso machine & coffee urn, stanchion-mounted blank menu board (`sign_panel`), "
        "and two high cafe stools on the visitor side."
    )
    record = oc.export("kit_branches_cafe_counter", [b.seen], notes=notes)
    oc.preview("kit_branches_cafe_counter", record["size_m"],
               shots=(("front", 30, 16), ("back", 210, 16)),
               middle=bl((0.0, 1.30, 0.20)))


if __name__ == "__main__":
    build()
