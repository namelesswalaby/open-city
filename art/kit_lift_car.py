"""Playtest Kit (1/6, <= 600 tris, THREE PARTS: `kit_lift_car`, `DoorL`, `DoorR`):
Public building passenger elevator cab (`kit_lift_car`) for The Branches riverwalk-to-parking lift.

ADA 2010 Standards Table 407.4.1 (Side/Off-Centered minimum public elevator car):
  - Standard requires >= 68 in (1.73 m) inside width, >= 51 in (1.30 m) back wall to front return,
    >= 54 in (1.37 m) back wall to inside face of door, >= 36 in (0.914 m) clear door opening.
  - Built inside dimensions: 1.86 m wide (x = -0.93..+0.93) x 1.32 m back-to-return / 1.38 m
    back-to-door (z = -0.69..+0.69) x 2.32 m clear height (y = 0.08..2.40 m), with 0.94 m x 2.10 m
    clear doorway centered on +Z so both 0.47 m door leaves slide cleanly into the side pockets
    without protruding beyond the outer shell (2.02 x 1.60 x 2.56 m).

Parts:
  - `kit_lift_car` (origin (0, 0, 0)): structural cab shell, non-slip floor, kickplates, warm
    laminated interior wall panels, recessed ceiling light, continuous back/side stainless handrail
    at y = 0.90 m, and blank stainless car operating panel (COP) on the right front return.
  - `DoorL` (origin (-0.47, 0.08, 0.72)): left sliding stainless door leaf (0.47 x 2.10 m) with
    rubber safety edge; slides -X by 0.47 m to open.
  - `DoorR` (origin (+0.47, 0.08, 0.72)): right sliding stainless door leaf (0.47 x 2.10 m) with
    rubber safety edge; slides +X by 0.47 m to open.

Run with:  python3 art/build.py kit_lift_car
Writes mods/base/models/kit_lift_car.glb and art/data/kit_lift_car.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "shell": "#5b646d",         # industrial steel hoistway exterior & door frame
    "wall": "#cfc9bc",          # warm brushed-stone / laminate interior cab panels
    "floor": "#45484c",         # dark speckled non-slip terrazzo cab floor
    "stainless": "#c2cad0",     # brushed stainless doors, handrail, COP plate, sill
    "trim": "#2a2f34",          # dark charcoal kickplates, rubber door edges, crosshead & guide shoes
    "light": "#f4efe0",         # recessed overhead cab ceiling diffuser panel
    "button": "#e8e3d5",        # blank unlabelled call panel buttons (no text)
}


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.25 if role == "light" else (0.35 if role in ("stainless", "button") else (0.55 if role in ("shell", "trim") else 0.75))
        m[role] = oc.mat(role, col, rough=rough)

    # --- Part 1: Elevator Car Shell & Interior (`kit_lift_car`, origin at ground center) ---
    car = oc.Part("kit_lift_car", origin=bl((0.0, 0.0, 0.0)))

    # Floor slab (y = 0.00 .. 0.08 m, outer 2.02 x 1.56 m) & brushed aluminum door threshold sill.
    box(car, (0.0, 0.04, 0.0), (2.02, 0.08, 1.54), m["floor"])
    box(car, (0.0, 0.04, 0.74), (2.02, 0.08, 0.12), m["stainless"])

    # Ceiling & roof deck plenum (clear ceiling at y = 2.40 m, total height 2.56 m).
    box(car, (0.0, 2.48, 0.02), (2.02, 0.16, 1.60), m["shell"])
    # Recessed ceiling trim frame & warm glowing diffuser panel (flush at y = 2.385 m).
    box(car, (0.0, 2.385, 0.0), (1.36, 0.032, 0.88), m["trim"])
    box(car, (0.0, 2.382, 0.0), (1.24, 0.032, 0.76), m["light"])

    # Back wall (inside face z = -0.69, outer face z = -0.77 -> 0.08 m thick).
    box(car, (0.0, 1.24, -0.75), (2.02, 2.32, 0.04), m["shell"])     # exterior steel back
    box(car, (0.0, 1.24, -0.71), (1.86, 2.32, 0.04), m["wall"])      # interior back panel
    box(car, (0.0, 0.17, -0.685), (1.86, 0.18, 0.032), m["trim"])    # back baseboard kickplate

    # Left & right side walls (inside faces x = +/-0.93, outer faces x = +/-1.01 -> 0.08 m thick).
    for sx in (-1.0, 1.0):
        box(car, (sx * 0.99, 1.24, 0.02), (0.04, 2.32, 1.56), m["shell"])   # exterior steel wall
        box(car, (sx * 0.95, 1.24, 0.0), (0.04, 2.32, 1.38), m["wall"])     # interior side panel
        box(car, (sx * 0.925, 0.17, 0.0), (0.032, 0.18, 1.38), m["trim"])   # side kickplate

    # Front returns & transom header framing the 0.94 x 2.10 m doorway (x = -0.47..+0.47, y = 0.08..2.18).
    # Returns sit at z = +0.63..+0.69 (back-to-return clear = 1.32 m >= 1.30 m ADA 51 in).
    # Outer door header/jamb surround sits at z = +0.76..+0.80 so leaves slide cleanly at z = +0.725!
    for sx in (-1.0, 1.0):
        # Inner return panel (width 0.46 m: x = 0.47..0.93, y = 0.08..2.40).
        box(car, (sx * 0.70, 1.24, 0.66), (0.46, 2.32, 0.06), m["stainless"])
        # Outer front hoistway fascia cheek (width 0.54 m: x = 0.47..1.01, z = 0.78) creating the door pocket.
        box(car, (sx * 0.74, 1.24, 0.78), (0.54, 2.32, 0.04), m["shell"])
    # Door transom header above y = 2.18 m (spanning full width across pocket & opening).
    box(car, (0.0, 2.29, 0.72), (2.02, 0.22, 0.16), m["shell"])

    # Continuous interior brushed-stainless handrail (y = 0.90 m, 0.04 m bar stood off walls by 0.05 m).
    HR_Y = 0.90
    box(car, (0.0, HR_Y, -0.62), (1.76, 0.04, 0.04), m["stainless"])        # back handrail bar
    for sx in (-1.0, 1.0):
        box(car, (sx * 0.86, HR_Y, -0.02), (0.04, 0.04, 1.24), m["stainless"])  # side handrail bar
        # Standoff mounting brackets (back & side).
        box(car, (sx * 0.62, HR_Y, -0.665), (0.036, 0.036, 0.06), m["trim"])
        for bz in (-0.42, 0.38):
            box(car, (sx * 0.905, HR_Y, bz), (0.06, 0.036, 0.036), m["trim"])

    # Blank Car Operating Panel (COP) on inside face of right front return (x = +0.70, facing -Z).
    COP_X = 0.70
    box(car, (COP_X, 1.22, 0.625), (0.24, 0.58, 0.032), m["trim"])       # dark recessed bezel
    box(car, (COP_X, 1.22, 0.618), (0.20, 0.52, 0.032), m["stainless"])  # brushed faceplate
    box(car, (COP_X, 1.40, 0.610), (0.14, 0.08, 0.032), m["trim"])       # blank dark floor display
    # Two rows of blank unlabelled floor/door call buttons (no text or symbols).
    for by in (1.26, 1.18, 1.10, 1.02):
        for bx in (COP_X - 0.042, COP_X + 0.042):
            box(car, (bx, by, 0.608), (0.036, 0.036, 0.032), m["button"])

    # Subtle exterior vertical guide-rail channels & roof hoisting crosshead beam (readable in open shaft).
    for sx in (-1.0, 1.0):
        box(car, (sx * 1.025, 1.28, 0.0), (0.04, 2.48, 0.14), m["trim"])
    box(car, (0.0, 2.62, 0.0), (2.06, 0.12, 0.22), m["trim"])           # overhead steel hoisting crosshead beam
    box(car, (0.0, 2.46, 0.72), (1.10, 0.12, 0.14), m["stainless"])     # door operator motor track header box

    # --- Part 2: Left Sliding Door Leaf (`DoorL`, origin at left pocket edge (-0.47, 0.08, 0.725)) ---
    door_l = oc.Part("DoorL", origin=bl((-0.47, 0.08, 0.725)))
    # 0.47 m wide x 2.10 m high leaf spanning x = -0.47 .. 0.00 m, y = 0.08 .. 2.18 m.
    box(door_l, (-0.245, 1.13, 0.725), (0.45, 2.09, 0.044), m["stainless"])
    box(door_l, (-0.015, 1.13, 0.725), (0.032, 2.09, 0.048), m["trim"])   # rubber safety edge astragal

    # --- Part 3: Right Sliding Door Leaf (`DoorR`, origin at right pocket edge (+0.47, 0.08, 0.725)) ---
    door_r = oc.Part("DoorR", origin=bl((0.47, 0.08, 0.725)))
    # 0.47 m wide x 2.10 m high leaf spanning x = 0.00 .. +0.47 m, y = 0.08 .. 2.18 m.
    box(door_r, (0.245, 1.13, 0.725), (0.45, 2.09, 0.044), m["stainless"])
    box(door_r, (0.015, 1.13, 0.725), (0.032, 2.09, 0.048), m["trim"])    # rubber safety edge astragal

    notes = (
        "Playtest Kit (1/6): Public passenger elevator cab (`kit_lift_car`, 2.09 x 1.60 x 2.56 m outer; "
        "1.86 x 1.32/1.38 x 2.32 m clear inside, exceeding ADA 2010 Table 407.4.1 mins of 68 in/1.73 m wide, "
        "51 in/1.30 m back-to-return, 54 in/1.37 m back-to-door, 36 in/0.91 m doorway). Three parts: "
        "`kit_lift_car`, `DoorL`, `DoorR` (center-parting 0.47 m leaves sliding +/-X into side pockets), "
        "stainless 3-wall handrail, recessed ceiling light, and blank COP. <= 600 tris."
    )
    record = oc.export("kit_lift_car", [car, door_l, door_r], notes=notes)
    oc.preview("kit_lift_car", record["size_m"],
               shots=(("front", 28, 12), ("back", 208, 14)),
               middle=bl((0.0, 1.28, 0.0)))


if __name__ == "__main__":
    build()
