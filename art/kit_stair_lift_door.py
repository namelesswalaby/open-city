"""Garage Fittings Kit (14/18, <= 400 tris, TWO PARTS: `kit_stair_lift_door` and `Door`):
Parking-deck stair & lift core doorway (`kit_stair_lift_door`).

Part 1 (`kit_stair_lift_door`, origin (0, 0, 0)):
  - Heavy hollow-metal steel frame surrounding a 1.00 x 2.10 m door opening (x = -0.78 .. +0.22),
    an adjacent wired-glass sidelight (x = +0.30 .. +0.78) with steel muntins and kick panel,
    a brushed-steel lift call panel with two blank call buttons on the right cheek, and a
    blank 0.90 x 0.20 m overhead sign panel (`sign_panel`) centered above the door.
Part 2 (`Door`, origin at its left hinge edge (-0.78, 0.0, 0.0)):
  - Hinged 1.00 x 2.10 m painted steel stairwell door leaf with vision lite, stainless kick
    plate, front pull handle, rear panic push-bar, and hinge barrels; pivots cleanly about Y.

Run with:  python3 art/build.py kit_stair_lift_door
Writes mods/base/models/kit_stair_lift_door.glb and art/data/kit_stair_lift_door.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "frame": "#2e353d",       # dark coated hollow-metal steel frame & mullions
    "door": "#4c5b69",        # painted industrial slate-steel fire door leaf
    "glass": "#8da6aa",       # pale green-grey wired safety glass
    "stainless": "#b8c0c4",   # kick plate, lift call faceplate, pull/panic hardware
    "button": "#ebe6d8",      # two blank illuminated lift call buttons
    "sign_panel": "#f2ece0",  # blank 0.90 x 0.20 m overhead core sign panel
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.20 if role == "glass" else (0.35 if role in ("stainless", "button", "sign_panel") else 0.55))
         for role, c in COLOURS.items()}

    # --- Part 1: Steel Frame, Wired-Glass Sidelight, Lift Call Panel & Overhead Sign ---
    frame = oc.Part("kit_stair_lift_door", origin=bl((0.0, 0.0, 0.0)))

    # Heavy hollow-metal steel frame (door clear 1.00 x 2.10 m: x = -0.78..+0.22, y = 0..2.10).
    box(frame, (-0.82, 1.11, 0.0), (0.08, 2.22, 0.18), m["frame"])   # left hinge jamb
    box(frame, (0.26, 1.11, 0.0), (0.08, 2.22, 0.18), m["frame"])    # center door/sidelight mullion
    box(frame, (0.82, 1.11, 0.0), (0.08, 2.22, 0.18), m["frame"])    # right outer jamb
    box(frame, (0.0, 2.16, 0.0), (1.72, 0.12, 0.18), m["frame"])     # continuous top header

    # Sidelight of wired glass (x = +0.30 .. +0.78, y = 0.18 .. 2.10) over steel kick base.
    SX = 0.54
    box(frame, (SX, 0.09, 0.0), (0.48, 0.18, 0.14), m["frame"])      # lower steel kick panel
    box(frame, (SX, 1.14, 0.0), (0.48, 1.92, 0.04), m["glass"])      # wired safety glass pane
    # Crisp steel muntin bars reading as wired/reinforced safety glazing (>= 3.2 cm).
    for y in (0.76, 1.44):
        box(frame, (SX, y, 0.0), (0.48, 0.036, 0.06), m["frame"])
    box(frame, (SX, 1.14, 0.0), (0.036, 1.92, 0.06), m["frame"])

    # Lift call panel mounted on right cheek beside the sidelight (x = +0.96, y = 1.16, +Z face).
    CX = 0.96
    box(frame, (CX, 1.16, 0.06), (0.18, 0.34, 0.06), m["frame"])        # recessed wall mounting box
    box(frame, (CX, 1.16, 0.09), (0.14, 0.28, 0.036), m["stainless"])   # brushed stainless faceplate
    # Two blank square lift call buttons (upper & lower, zero arrows or text).
    box(frame, (CX, 1.22, 0.105), (0.044, 0.044, 0.032), m["button"])
    box(frame, (CX, 1.10, 0.105), (0.044, 0.044, 0.032), m["button"])

    # Blank 0.90 x 0.20 m overhead sign panel seated cleanly on the steel door header (x = -0.28).
    DX = -0.28
    box(frame, (DX, 2.34, 0.08), (0.96, 0.26, 0.04), m["frame"])
    box(frame, (DX, 2.34, 0.092), (0.90, 0.20, 0.032), m["sign_panel"])

    # --- Part 2: Hinged Steel Door Leaf (`Door`, origin at left hinge edge (-0.78, 0.0, 0.0)) ---
    door = oc.Part("Door", origin=bl((-0.78, 0.0, 0.0)))
    # 0.99 x 2.09 m painted steel fire door leaf centered at x = -0.285.
    box(door, (-0.285, 1.05, 0.0), (0.99, 2.09, 0.056), m["door"])
    # Narrow wired-glass vision lite near the latch side (x = -0.02, y = 1.48).
    box(door, (-0.02, 1.48, 0.0), (0.26, 0.78, 0.068), m["frame"])
    box(door, (-0.02, 1.48, 0.0), (0.20, 0.72, 0.074), m["glass"])
    box(door, (-0.02, 1.48, 0.0), (0.22, 0.034, 0.080), m["frame"])
    # Stainless kick plate at bottom of leaf (both faces).
    box(door, (-0.285, 0.14, 0.0), (0.94, 0.24, 0.064), m["stainless"])
    # Front pull handle (+Z) & rear panic crash bar (-Z).
    box(door, (0.10, 1.04, 0.065), (0.04, 0.28, 0.06), m["stainless"])
    box(door, (-0.28, 1.00, -0.065), (0.78, 0.06, 0.06), m["stainless"])
    # Three steel hinge knuckles along the hinge edge (x = -0.78).
    for y in (0.30, 1.05, 1.80):
        box(door, (-0.775, y, 0.032), (0.036, 0.12, 0.036), m["stainless"])

    notes = (
        "Garage Fittings Kit (14/18): Parking-deck stair & lift core door (`kit_stair_lift_door`, "
        "~1.92 x 0.22 x 2.51 m, +Z front, two parts `kit_stair_lift_door` + `Door`, <= 400 tris). "
        "Steel frame for 1.00 x 2.10 m opening, wired-glass sidelight with muntins, stainless lift "
        "call panel with two blank buttons, blank 0.90 x 0.20 m `sign_panel` overhead, and hinged "
        "`Door` leaf pivoted at (-0.78, 0, 0)."
    )
    record = oc.export("kit_stair_lift_door", [frame, door], notes=notes)
    oc.preview("kit_stair_lift_door", record["size_m"],
               shots=(("front", 24, 10), ("back", 204, 10)),
               middle=bl((0.05, 1.25, 0.0)))


if __name__ == "__main__":
    build()
