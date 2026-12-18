"""Trailhead Lot Kit (4/10, <= 400 tris, TWO PARTS: `Bollard` and `Gate`):
Timber parking-lot bollard and partner lockable steel trail swing gate (`kit_lot_bollard`).

Part 1 (`Bollard`, origin at (0, 0, 0)):
  - 0.90 m high weathered cedar timber bollard (0.16 x 0.16 m with chamfered cap) on a
    concrete base collar, with a high-visibility white reflective band near the top.
Part 2 (`Gate`, origin at its hinge pivot (0.60, 0, 0)):
  - 3.60 m long lockable yellow tubular steel swing barrier gate, OPEN by default (swung
    90 deg along -Z, z = 0 .. -3.60 m) so the trail entrance is clear; turning `Gate` around
    its Y axis swings it cleanly on its hinge barrel to close the 3.6 m opening to cars.
  - Includes steel hinge barrel & collars on pivot, main horizontal tube, lower brace rail,
    diagonal truss brace, red/white reflective warning stripes, and padlock latch box at tip.

Run with:  python3 art/build.py kit_lot_bollard
Writes mods/base/models/kit_lot_bollard.glb and art/data/kit_lot_bollard.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "timber": "#6d4e35",       # cedar bollard post
    "timber_cap": "#573d28",   # chamfered timber cap
    "concrete": "#9a9891",     # ground collars / footing
    "reflect_white": "#eef1f2",  # high-visibility reflective band / stripes
    "reflect_red": "#b83028",  # red hazard reflective stripes on gate arm
    "gate_yellow": "#d8a828",  # safety-yellow tubular steel swing gate
    "steel": "#343a40",        # dark steel hinge barrel, collars, lock hasp
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def beam(part, a, b, w, h, mat):
    part.beam(bl(a), bl(b), w, h, mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if "reflect" in role else (0.50 if role in ("gate_yellow", "steel") else 0.88))
         for role, c in COLOURS.items()}

    # --- Part 1: Bollard (centered at world origin (0, 0, 0), 0.90 m tall) ---
    bollard = oc.Part("Bollard", origin=bl((0.0, 0.0, 0.0)))
    box(bollard, (0.0, 0.04, 0.0), (0.24, 0.08, 0.24), m["concrete"])
    box(bollard, (0.0, 0.45, 0.0), (0.16, 0.82, 0.16), m["timber"])
    # Chamfered pyramid cap from y = 0.86 to 0.90 m.
    bollard.prism((0.0, 0.0, 0.86, 0.16, 0.16), (0.0, 0.0, 0.90, 0.09, 0.09), m["timber_cap"])
    # High-visibility reflective band near the top (y = 0.72 .. 0.80 m).
    box(bollard, (0.0, 0.76, 0.0), (0.172, 0.08, 0.172), m["reflect_white"])

    # --- Part 2: Gate (origin at its hinge pivot (0.60, 0.0, 0.0), 3.60 m long, OPEN along -Z) ---
    HX = 0.60
    gate = oc.Part("Gate", origin=bl((HX, 0.0, 0.0)))
    # Cylindrical-octagonal steel hinge post & swivel barrel centered right on the pivot axis.
    gate.disc(bl((HX, 0.04, 0.0)), 0.13, 0.08, m["concrete"], axis="z", sides=8)
    gate.disc(bl((HX, 0.55, 0.0)), 0.065, 0.98, m["steel"], axis="z", sides=8)
    gate.disc(bl((HX, 0.46, 0.0)), 0.082, 0.12, m["steel"], axis="z", sides=8)
    gate.disc(bl((HX, 0.87, 0.0)), 0.082, 0.14, m["steel"], axis="z", sides=8)

    # 3.60 m swing arm extending OPEN along -Z (z = 0.0 .. -3.60 m).
    # Main horizontal barrier tube (y = 0.86, 0.09 x 0.09 m steel box section).
    box(gate, (HX, 0.86, -1.80), (0.09, 0.09, 3.60), m["gate_yellow"])
    # Lower horizontal brace tube from hinge out to 2.10 m (y = 0.46).
    box(gate, (HX, 0.46, -1.05), (0.07, 0.07, 2.10), m["gate_yellow"])
    # Vertical mid-strut and diagonal truss brace strengthening the 3.6 m cantilever.
    box(gate, (HX, 0.66, -1.15), (0.06, 0.42, 0.06), m["gate_yellow"])
    beam(gate, (HX, 0.46, -2.06), (HX, 0.86, -2.95), 0.06, 0.06, m["gate_yellow"])
    beam(gate, (HX, 0.46, -0.06), (HX, 0.86, -1.15), 0.06, 0.06, m["gate_yellow"])
    # Alternating red & white reflective hazard bands on the main arm (readable from both sides).
    for zc, mat_k in ((-1.45, "reflect_red"), (-1.75, "reflect_white"),
                      (-2.05, "reflect_red"), (-2.35, "reflect_white"),
                      (-3.15, "reflect_red")):
        box(gate, (HX, 0.86, zc), (0.102, 0.102, 0.24), m[mat_k])
    # Lockable steel padlock latch box & hasp at the free tip (z = -3.56 m).
    box(gate, (HX, 0.86, -3.56), (0.12, 0.14, 0.14), m["steel"])
    box(gate, (HX, 0.74, -3.56), (0.06, 0.10, 0.08), m["steel"])

    notes = (
        "Trailhead Lot Kit (4/10): Timber parking bollard and lockable 3.60 m steel swing gate "
        "(`kit_lot_bollard`, two parts `Bollard` and `Gate`, <= 400 tris). `Bollard` is 0.90 m "
        "high at (0,0,0) with a reflective top band; `Gate` pivots cleanly on its hinge at "
        "(0.60,0,0), open by default along -Z (3.60 m) with truss bracing, red/white reflective "
        "stripes, and padlock latch box."
    )
    record = oc.export("kit_lot_bollard", [bollard, gate], notes=notes)
    oc.preview("kit_lot_bollard", record["size_m"],
               shots=(("front", 38, 18), ("back", 225, 18)),
               middle=bl((0.30, 0.55, -1.60)))


if __name__ == "__main__":
    build()
