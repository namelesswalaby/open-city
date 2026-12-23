"""Backyard Street Thing (Item 553): Suburban Back Yard B — Above-Ground Pool & Deck (`kit_backyard_b`,
9.0 x 6.0 m; house side -Z, alley side +Z; no grass mesh — game provides ground).
Round above-ground pool (4.60 m across, 1.20 m high) with pale blue water and A-frame ladder,
small cedar deck on the house side with two chairs, and a 2030 back-step parcel locker box.
One seen part (<= 600 triangles, nothing thinner than 3 cm) and one solid part: the pool filled to its water,
its pump, the deck and its step, the chairs and the parcel box. The ladder is only drawn.

Run with:  python3 art/build.py kit_backyard_b
Writes mods/base/models/kit_backyard_b.glb and art/data/kit_backyard_b.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl


def build():
    oc.reset()
    m = {
        "pool_wall": oc.mat("pool_steel", "#d8d5cc", rough=0.55),
        "pool_rim": oc.mat("pool_rim", "#ecebe4", rough=0.45),
        "water": oc.mat("pool_water", "#6ab7cf", rough=0.20),
        "deck": oc.mat("wood_deck", "#8a6849", rough=0.92),
        "deck_dark": oc.mat("wood_post", "#634b35", rough=0.94),
        "steel": oc.mat("steel_galv", "#a2aab2", rough=0.38),
        "chair": oc.mat("chair_white", "#e5e3db", rough=0.72),
        "parcel": oc.mat("parcel_box", "#394148", rough=0.55),
        "led": oc.mat("parcel_led", "#4ad6a7", rough=0.25),
    }
    b = Build("kit_backyard_b")
    b.first = m["pool_wall"]

    # --- 1. Round Above-Ground Pool (4.60 m dia -> R = 2.30 m, 1.20 m high; at x = +1.35, z = +0.35) ---
    px, pz = 1.35, 0.35
    cx, cy, _ = bl((px, 0.0, pz))
    # Corrugated metal outer wall + white resin top rim (12-sided cylinder, hollow recessed top for water)
    b.seen.lathe((cx, cy), [
        (-0.06, 2.30),
        (1.14, 2.30),
        (1.16, 2.38),
        (1.22, 2.38),
        (1.22, 2.18),
        (1.06, 2.18),
        (1.06, 0.0),
    ], 12, [m["pool_wall"], m["pool_rim"], m["pool_rim"], m["pool_rim"], m["pool_wall"], m["water"]])

    # Solid: a filled 12-sided block up to the water, so nobody walks through the wall or sinks in, and the rim
    # (until 2026-12-22 the rim's outer 9 cm had none, and a foot on it went to the ground)
    b.solid.lathe((cx, cy), [(-0.05, 0.0), (-0.05, 2.29), (1.13, 2.29), (1.15, 2.38), (1.22, 2.38), (1.22, 2.18), (1.05, 2.18), (1.05, 0.0)], 12, m["pool_wall"])

    # Galvanized steel A-frame pool ladder straddling the West rim (x = -0.95, z = +0.35)
    for lz in (pz - 0.26, pz + 0.26):
        b.beam((px - 2.65, -0.04, lz), (px - 2.32, 1.48, lz), 0.045, 0.045, m["steel"])
        b.beam((px - 2.32, 1.48, lz), (px - 1.98, 0.90, lz), 0.045, 0.045, m["steel"])
    for sy in (0.38, 0.74, 1.10):
        t = (sy + 0.04) / 1.52
        b.box((px - 2.65 + t * 0.33, sy, pz), (0.12, 0.04, 0.54), m["pool_rim"])
    # Pool filter pump canister beside the pool
    b.box((px - 2.25, 0.32, pz + 1.65), (0.55, 0.68, 0.55), m["parcel"], solid=True)

    # --- 2. Small Cedar Deck on the House Side (x = -3.8..-1.2, z = -2.7..-0.6, y = 0.44 m) ---
    b.box((-2.50, 0.40, -1.65), (2.70, 0.14, 2.10), m["deck"], solid=True)
    for dx in (-3.72, -1.28):
        for dz in (-2.58, -0.72):
            b.box((dx, 0.18, dz), (0.12, 0.44, 0.12), m["deck_dark"])
    # Wide wooden step down from deck toward pool/yard
    b.box((-2.50, 0.12, -0.42), (1.80, 0.24, 0.38), m["deck"], solid=True)
    # Two resin patio chairs on the deck
    for cx_c in (-3.05, -1.95):
        b.box((cx_c, 0.66, -1.75), (0.56, 0.42, 0.52), m["chair"], solid=True)
        b.box((cx_c, 1.06, -1.98), (0.56, 0.46, 0.08), m["chair"], solid=True)

    # --- 3. 2030 Detail: Locked Parcel Delivery Box on the Back Step (house side -Z: x = -0.35, z = -2.45) ---
    b.box((-0.35, 0.08, -2.45), (0.95, 0.18, 0.72), m["deck_dark"], solid=True)
    b.box((-0.35, 0.54, -2.45), (0.64, 0.76, 0.52), m["parcel"], solid=True)
    b.box((-0.35, 0.84, -2.18), (0.28, 0.05, 0.04), m["led"])

    notes = (
        "Backyard Street Thing: Above-Ground Pool & Deck (`kit_backyard_b`, 9.0 x 6.0 m, house side "
        "-Z, alley +Z, zero on ground at middle, no grass). Round 4.60 m x 1.20 m above-ground pool "
        "with pale blue water, A-frame ladder & filter pump; small cedar deck with two chairs on "
        "house side; 2030 smart parcel box on back step. Solid: the pool filled to its water, pump, deck, step, chairs and parcel box."
    )
    record = oc.export("kit_backyard_b", [b.seen, b.solid], notes=notes)
    oc.preview("kit_backyard_b", record["size_m"], shots=(("front", 32, 24), ("back", 212, 24)), middle=bl((0.0, 0.8, 0.0)))


if __name__ == "__main__":
    build()
