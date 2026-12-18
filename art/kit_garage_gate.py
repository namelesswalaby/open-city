"""Garage Fittings Kit (11/18, <= 500 tris, TWO PARTS: `kit_garage_gate` and `Arm`):
Residents' parking-deck barrier gate & card-reader island (`kit_garage_gate`).

Part 1 (`kit_garage_gate`, origin (0, 0, 0)):
  - Low chamfered precast concrete island (0.86 x 2.20 x 0.15 m) wrapping both units.
  - Operator pivot cabinet at rear of island (z = -0.58, height 1.15 m) with axle boss at
    (0.20, 0.96, -0.58).
  - Driver's-side gooseneck card-reader pedestal at front of island (z = +0.62, total height
    1.12 m from ground) facing +X toward the approaching car lane, carrying a blank
    0.15 x 0.20 m panel (`sign_panel`) and dark RFID reader pad beneath a rain hood.
Part 2 (`Arm`, origin at its hinge pivot (0.20, 0.96, -0.58)):
  - 3.60 m long red-and-white striped barrier arm extending along +X (x = 0.20 .. 3.80 m),
    able to swing up 85 deg about its Z hinge axis cleanly into vertical open position.

Run with:  python3 art/build.py kit_garage_gate
Writes mods/base/models/kit_garage_gate.glb and art/data/kit_garage_gate.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "concrete": "#a4a199",     # low 0.15 m chamfered concrete island
    "cabinet": "#343b42",      # dark coated steel operator cabinet & gooseneck post
    "accent": "#d8a828",       # safety-yellow cabinet upper band
    "steel": "#525b63",        # pivot hub, rain hood & mounting plates
    "arm_white": "#eceae2",    # reflective white barrier boom
    "arm_red": "#b83028",      # alternating red reflective hazard bands
    "reader_pad": "#1d2226",   # dark RFID tap zone
    "sign_panel": "#f0eadc",   # blank 0.15 x 0.20 m card-reader panel
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role in ("arm_white", "arm_red", "sign_panel") else (0.50 if role in ("cabinet", "accent", "steel") else 0.88))
         for role, c in COLOURS.items()}

    # --- Part 1: Island, Operator Cabinet & Card-Reader Pedestal ---
    base = oc.Part("kit_garage_gate", origin=bl((0.0, 0.0, 0.0)))

    # Low chamfered precast concrete island 0.15 m high round both cabinet and pedestal.
    base.prism((0.0, 0.0, 0.0, 0.86, 2.20), (0.0, 0.0, 0.15, 0.74, 2.08), m["concrete"])

    # Operator pivot cabinet at rear of island (z = -0.58, y = 0.15 .. 1.16 m).
    GZ = -0.58
    box(base, (0.0, 0.17, GZ), (0.44, 0.04, 0.42), m["steel"])         # base flange
    box(base, (0.0, 0.62, GZ), (0.36, 0.86, 0.34), m["cabinet"])       # main housing
    box(base, (0.0, 1.07, GZ), (0.38, 0.08, 0.36), m["accent"])        # yellow upper collar
    box(base, (0.0, 1.135, GZ), (0.40, 0.05, 0.38), m["steel"])        # weather cap
    # Horizontal pivot shaft housing on +X side of cabinet (at y = 0.96, z = -0.58).
    base.disc(bl((0.20, 0.96, GZ)), 0.075, 0.10, m["steel"], axis="x", sides=8)

    # Driver's-side card-reader pedestal at front of island (z = +0.62, total height ~1.12 m).
    PZ = 0.62
    box(base, (0.0, 0.17, PZ), (0.26, 0.04, 0.26), m["steel"])         # bolted post plate
    box(base, (0.0, 0.56, PZ), (0.09, 0.76, 0.09), m["cabinet"])       # vertical gooseneck stem
    box(base, (0.10, 0.92, PZ), (0.24, 0.08, 0.09), m["cabinet"])      # short forward reach toward lane (+X)
    # Card-reader housing facing +X toward the driver's window (y = 0.86 .. 1.14 m).
    box(base, (0.20, 1.00, PZ), (0.14, 0.28, 0.22), m["cabinet"])
    box(base, (0.23, 1.13, PZ), (0.18, 0.04, 0.24), m["steel"])        # protective rain hood
    # Blank 0.15 x 0.20 m card-reader instruction/display panel (`sign_panel`, facing +X).
    box(base, (0.262, 1.00, PZ), (0.032, 0.20, 0.15), m["sign_panel"])
    # Small dark RFID tap pad just below the blank panel on the +X face.
    box(base, (0.264, 0.87, PZ), (0.032, 0.06, 0.12), m["reader_pad"])

    # --- Part 2: Hinged Barrier Arm (`Arm`, origin at pivot (0.20, 0.96, -0.58), 3.60 m along +X) ---
    PIV = (0.20, 0.96, GZ)
    arm = oc.Part("Arm", origin=bl(PIV))
    # Heavy pivot clamp collar & counterweight tail around the hinge axle.
    box(arm, (0.28, 0.96, GZ), (0.28, 0.14, 0.11), m["steel"])
    # 3.60 m barrier boom extending along +X from x = 0.20 to x = 3.80 m.
    box(arm, (2.00, 0.96, GZ), (3.60, 0.09, 0.052), m["arm_white"])
    # Alternating red reflective hazard bands spaced along the 3.60 m boom (zero z-fighting).
    for xc in (0.75, 1.35, 1.95, 2.55, 3.15, 3.66):
        box(arm, (xc, 0.96, GZ), (0.28, 0.098, 0.060), m["arm_red"])
    # Protective dark rubber bumper strip along the boom underside.
    box(arm, (2.08, 0.905, GZ), (3.40, 0.032, 0.044), m["reader_pad"])

    notes = (
        "Garage Fittings Kit (11/18): Residents' parking-deck barrier gate (`kit_garage_gate`, "
        "~4.23 x 2.20 x 1.16 m, +Z approach front, two parts `kit_garage_gate` + `Arm`, <= 500 tris). "
        "Low 0.15 m chamfered concrete island holding the operator cabinet and 1.12 m driver-side "
        "card-reader pedestal (blank 0.15 x 0.20 m `sign_panel` facing +X lane); `Arm` pivots on "
        "(0.20, 0.96, -0.58) extending 3.60 m along +X and rotates up 85 deg about Z."
    )
    record = oc.export("kit_garage_gate", [base, arm], notes=notes)
    oc.preview("kit_garage_gate", record["size_m"],
               shots=(("front", 32, 18), ("back", 212, 18)),
               middle=bl((1.40, 0.65, 0.0)))


if __name__ == "__main__":
    build()
