"""Branches Public Places — Station Level (22/36, <= 1500 tris, ONE SEEN PART):
Trail outfitter's rental e-bike charging rack and counter (`kit_branches_bike_rack_rental`).

Six low-poly green step-through electric trail bikes docked into a 3.60 m steel charging
rack with a continuous power rail & teal status bar, paired with a compact oak-and-green
outfitter rental counter (tablet stand & stacked helmets) to the right. Origin on floor at
middle, +Z visitor side. Every bar/tire >= 3.8 cm. No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_branches_bike_rack_rental
Writes mods/base/models/kit_branches_bike_rack_rental.glb and art/data/kit_branches_bike_rack_rental.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "bike_green": "#3a6e54",     # trail outfitter step-through e-bike frames
    "tire": "#222528",           # wide gravel tires, battery packs & saddles
    "steel": "#343b42",          # charging rack beam, docks & counter plinth
    "rail_silver": "#858e96",    # handlebars, forks & base rail
    "charge_teal": "#3aa696",    # e-bike charging rail status bar
    "oak": "#856242",            # warm oak counter front
    "branches_green": "#254a43", # Branches architectural deep green counter frame
    "brass": "#bd944c",          # counter trim
    "terrazzo": "#dad5c9",       # countertop
    "helmet": "#c98b3c",         # rental helmets on counter
}


def step_through_ebike(b, m, x):
    """Low-poly step-through gravel e-bike docked nose-in toward -Z (152 tris)."""
    zf = -0.62  # front axle in dock
    zr = 0.56   # rear axle toward visitor (+Z)
    # Front and rear wide gravel wheels (8-sided discs along X, r = 0.33 m -> 56 tris).
    b.seen.disc(bl((x, 0.33, zf)), 0.33, 0.065, m["tire"], axis="x", sides=8)
    b.seen.disc(bl((x, 0.33, zr)), 0.33, 0.065, m["tire"], axis="x", sides=8)
    # Front fork & wide trail handlebars.
    b.beam((x, 0.33, zf), (x, 0.90, -0.44), 0.055, 0.055, m["rail_silver"])
    b.box((x, 0.92, -0.42), (0.50, 0.042, 0.042), m["tire"])
    # Sweeping low step-through downtube + integrated dark battery pack.
    b.beam((x, 0.78, -0.46), (x, 0.34, 0.02), 0.065, 0.075, m["bike_green"])
    b.beam((x, 0.64, -0.31), (x, 0.42, -0.07), 0.082, 0.092, m["tire"])
    # Seat tube & comfortable upright saddle.
    b.beam((x, 0.34, 0.02), (x, 0.82, 0.16), 0.052, 0.052, m["bike_green"])
    b.box((x, 0.85, 0.18), (0.16, 0.06, 0.24), m["tire"])
    # Rear chainstay & flat cargo/pannier tail rack grounded to seat tube & rear hub.
    b.beam((x, 0.34, 0.02), (x, 0.33, zr), 0.052, 0.052, m["bike_green"])
    b.box((x, 0.71, 0.38), (0.16, 0.04, 0.50), m["steel"])
    b.beam((x, 0.70, 0.58), (x, 0.33, zr), 0.042, 0.042, m["steel"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("charge_teal", "brass", "helmet") else (0.50 if role in ("steel", "rail_silver", "terrazzo", "bike_green") else 0.85))
         for role, c in COLOURS.items()}
    b = Build("kit_branches_bike_rack_rental", solid_name=None)
    b.first = m["bike_green"]

    # --- 1. 3.60 m Charging Rack & Power Rail (left/center, x = -2.25 .. +1.35, z = -0.82) ---
    RX = -0.45
    b.box((RX, 0.02, -0.58), (3.64, 0.04, 0.66), m["rail_silver"])     # wheel base channel plate
    b.box((RX, 0.22, -0.86), (3.64, 0.40, 0.16), m["steel"])           # rear charging power beam
    b.box((RX, 0.36, -0.77), (3.54, 0.05, 0.04), m["charge_teal"])     # glowing teal charging strip
    # Six docked step-through e-bikes spaced 0.58 m on center.
    for x in (-1.90, -1.32, -0.74, -0.16, 0.42, 1.00):
        b.box((x, 0.16, -0.70), (0.14, 0.28, 0.22), m["steel"])        # individual wheel dock slot
        step_through_ebike(b, m, x)

    # --- 2. Compact Trail Outfitter Rental Counter (right side, x = +2.40, z = -0.15) ---
    CX, CZ = 2.40, -0.15
    b.box((CX, 0.06, CZ), (1.16, 0.12, 0.62), m["steel"])
    b.box((CX, 0.54, CZ), (1.20, 0.84, 0.66), m["branches_green"])
    b.box((CX, 0.54, CZ + 0.33), (1.04, 0.70, 0.04), m["oak"])
    b.box((CX, 0.92, CZ + 0.34), (1.22, 0.04, 0.04), m["brass"])
    b.box((CX, 0.99, CZ + 0.02), (1.26, 0.06, 0.74), m["terrazzo"])
    # Check-out tablet stand & two domed rental trail helmets on the counter.
    b.box((CX - 0.24, 1.08, CZ - 0.02), (0.28, 0.12, 0.22), m["steel"])
    b.box((CX - 0.24, 1.22, CZ - 0.06), (0.26, 0.18, 0.04), m["charge_teal"])
    for hx in (CX + 0.18, CX + 0.42):
        b.seen.disc(bl((hx, 1.06, CZ + 0.06)), 0.10, 0.08, m["helmet"], axis="z", sides=6)
        b.seen.disc(bl((hx, 1.12, CZ + 0.06)), 0.072, 0.05, m["helmet"], axis="z", sides=6)

    notes = (
        "Branches Station Level (22/36): Trail outfitter's rental e-bike rack and counter "
        "(`kit_branches_bike_rack_rental`, ~5.30 x 1.84 x 1.31 m, +Z visitor front, <= 1500 tris). "
        "Six low-poly green step-through e-bikes docked in a 3.60 m steel charging rail with "
        "teal status strip, paired with a compact oak-and-green rental counter, tablet & helmets."
    )
    record = oc.export("kit_branches_bike_rack_rental", [b.seen], notes=notes)
    oc.preview("kit_branches_bike_rack_rental", record["size_m"],
               shots=(("front", 32, 18), ("back", 212, 18)),
               middle=bl((0.35, 0.65, -0.10)))


if __name__ == "__main__":
    build()
