"""Garage Fittings Kit (15/18, <= 300 tris, 2 parts: seen + solid-colonly):
Parking-deck edge parapet barrier (`kit_deck_parapet`).

4.00 m tiling section along X (x = -2.00 .. +2.00 m), +Z facing the parking deck interior.
Low chamfered precast concrete upstand (0.40 m high), three dark steel stanchions carrying
two horizontal steel rails up to 1.07 m (42 in), and a heavy galvanized steel vehicle-stop
bumper rail stood off on +Z at bumper height (y = 0.56 m). Origin on ground at middle.

Run with:  python3 art/build.py kit_deck_parapet
Writes mods/base/models/kit_deck_parapet.glb and art/data/kit_deck_parapet.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9f9d95",     # 0.40 m cast concrete deck-edge upstand curb
    "post": "#32383f",         # dark coated steel stanchions & standoff brackets
    "rail": "#7b848c",         # galvanized steel guard rails
    "bumper": "#aeb5ba",       # heavy galvanized steel vehicle-stop channel rail
    "hazard": "#d8a828",       # subtle safety-yellow bumper-rail end reflector tabs
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.42 if role in ("rail", "bumper", "hazard") else (0.55 if role == "post" else 0.90))
         for role, c in COLOURS.items()}
    b = Build("kit_deck_parapet", solid_name="solid-colonly")
    b.first = m["concrete"]

    # --- 1. Low Concrete Upstand Curb (4.00 m long, 0.40 m high, chamfered top, 20 tris) ---
    section = [
        (-0.13, 0.00),
        (0.13, 0.00),
        (0.13, 0.34),
        (0.10, 0.40),
        (-0.10, 0.40),
        (-0.13, 0.34),
    ]
    b.extrude([(-2.00, 0.0), (2.00, 0.0)], section, m["concrete"])

    # --- 2. Three Steel Stanchions & Two Guard Rails up to 1.07 m (42 in) ---
    for x in (-1.92, 0.0, 1.92):
        b.box((x, 0.416, 0.0), (0.14, 0.036, 0.14), m["post"])   # base anchor plate
        b.box((x, 0.72, 0.0), (0.07, 0.64, 0.07), m["post"])     # vertical post up to top rail
        # Heavy bumper standoff bracket projecting onto deck interior (+Z) at y = 0.56 m.
        b.box((x, 0.56, 0.10), (0.08, 0.14, 0.16), m["post"])

    # Mid guard rail (y = 0.76 m) and top handrail (y = 1.02 .. 1.07 m -> exact 42 in).
    b.box((0.0, 0.76, 0.0), (4.00, 0.045, 0.045), m["rail"])
    b.box((0.0, 1.045, 0.0), (4.00, 0.050, 0.072), m["rail"])

    # --- 3. Heavy Vehicle-Stop Bumper Rail on +Z Deck Side (y = 0.47 .. 0.65 m) ---
    b.box((0.0, 0.56, 0.19), (4.00, 0.18, 0.044), m["bumper"])         # main bumper web
    b.box((0.0, 0.635, 0.175), (4.00, 0.036, 0.074), m["bumper"])      # upper stiffening lip
    b.box((0.0, 0.485, 0.175), (4.00, 0.036, 0.074), m["bumper"])      # lower stiffening lip
    # Subtle yellow visibility reflector markers on bumper face near ends.
    for sx in (-1, 1):
        b.box((sx * 1.45, 0.56, 0.205), (0.24, 0.08, 0.032), m["hazard"])

    # Single clean full-length barrier collider box (12 tris).
    b.hit((0.0, 0.535, 0.04), (4.00, 1.07, 0.34))

    notes = (
        "Garage Fittings Kit (15/18): 4.00 m parking-deck edge parapet (`kit_deck_parapet`, "
        "4.00 x 0.35 x 1.07 m, +Z deck side, 2 parts `kit_deck_parapet` + `solid-colonly`, "
        "<= 300 tris). Low 0.40 m chamfered concrete upstand, three steel stanchions with two "
        "rails to 1.07 m (42 in), and a standoff galvanized steel vehicle-stop rail at bumper height."
    )
    record = oc.export("kit_deck_parapet", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("kit_deck_parapet", record["size_m"],
               shots=(("front", 28, 16), ("back", 208, 16)),
               middle=bl((0.0, 0.54, 0.0)))


if __name__ == "__main__":
    build()
