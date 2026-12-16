"""Oxgate County Fairgrounds (Section I, item 38): Wooden Food Stand (`kit_fair_stand`,
exact 5.0 x 3.0 m footprint, serving front +Z).

Classic Midwest county fair wooden food booth (5.0 m wide x 3.0 m deep): cheerful painted red-
and-cream wooden siding, sloped corrugated-metal shed roof, wide serving opening with a wooden
counter shelf and hinged wooden shutter flap propped open overhead as a serving awning, blank
menu board (`sign_panel`) above the flap, visible interior fryer/cooler blocks, and rear door.

Run with:  python3 art/build.py kit_fair_stand
Writes mods/base/models/kit_fair_stand.glb and art/data/kit_fair_stand.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wood_red": "#a8382e",
    "wood_cream": "#ebe4d2",
    "counter": "#c9a56b",
    "roof": "#3a5e44",
    "steel": "#454c54",
    "interior": "#4d453d",
    "cooler": "#d8d8d4",
    "door": "#6e3828",
    "sign_panel": "#f4efe2",
}

WX, WZ = 5.00, 3.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.14
H_FRONT = 2.85
H_BACK = 2.40


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_fair_stand")
    b.first = m["wood_red"]

    # Timber skid base & floor
    b.box((0.0, 0.08, 0.0), (WX, 0.16, WZ), m["interior"], solid=True)

    # --- 1. Wooden Shed Walls with Wide Front Serving Window (x = -1.90..+1.90, y = 1.02..2.22 m!) ---
    b.wall("x", S - T / 2.0, W, E, H_FRONT - 0.01, m["wood_red"],
           gaps=[(0.0, 3.80, 1.02, 2.22)], thick=T, bottom=0.16)
    # Back (-Z) wall meeting rear roof soffit cleanly + shut rear service door
    b.box((0.0, (0.16 + H_BACK - 0.03) / 2.0, N + T / 2.0), (WX, H_BACK - 0.19, T), m["wood_red"], solid=True)
    b.box((-1.35, 1.16, N - 0.04), (0.95, 2.00, 0.08), m["door"])
    # Sloped trapezoidal side walls matching the exact underside of the shed roof (zero see-through slot!)
    for sx0 in (W, E - T):
        b.slab([(sx0, N), (sx0 + T, N), (sx0 + T, S), (sx0, S)],
               0.16, H_FRONT, m["wood_red"], solid=True,
               bottom_y=[0.16, 0.16, 0.16, 0.16],
               top_y=[H_BACK - 0.03, H_BACK - 0.03, H_FRONT - 0.01, H_FRONT - 0.01])
    # Cheerful cream corner trim boards
    for sx in (W, E):
        for sz in (N, S):
            h = H_FRONT if sz > 0 else H_BACK
            b.box((sx, h / 2.0, sz), (0.14, h, 0.14), m["wood_cream"])
    # Visible interior counter, stainless fryer/grill & drink cooler behind open serving window
    b.box((0.0, 0.56, -0.75), (4.40, 0.85, 0.85), m["interior"], solid=True)
    b.box((-1.15, 1.25, -0.75), (1.10, 0.72, 0.72), m["steel"])
    b.box((1.25, 1.25, -0.75), (0.95, 1.45, 0.72), m["cooler"])

    # --- 2. Propped-Up Hinged Flap Awning, Serving Counter Shelf & Blank Menu Board (`sign_panel`) ---
    # Deep wooden serving counter shelf projecting across the front window (y = 1.02 m)
    b.box((0.0, 1.02, S + 0.24), (4.10, 0.08, 0.54), m["counter"], solid=True)
    for bx in (-1.65, 0.0, 1.65):
        b.beam((bx, 0.55, S), (bx, 0.98, S + 0.44), 0.06, 0.06, m["wood_cream"])
    # Hinged wooden flap hinged at y = 2.24 m, propped open at a slight upward angle as a serving canopy!
    b.slab([(-1.95, S), (1.95, S), (1.95, S + 1.18), (-1.95, S + 1.18)], 2.18, 2.48, m["wood_cream"],
           bottom_y=[2.22, 2.22, 2.38, 2.38], top_y=[2.28, 2.28, 2.44, 2.44])
    # Twin angled wooden prop struts holding the open flap up from the window jambs
    for px in (-1.85, 1.85):
        b.beam((px, 1.08, S + 0.05), (px, 2.38, S + 1.05), 0.05, 0.05, m["wood_cream"])

    # Sloped corrugated-metal shed roof overhanging front & back
    b.slab([(W - 0.30, N - 0.30), (E + 0.30, N - 0.30), (E + 0.30, S + 0.45), (W - 0.30, S + 0.45)],
           H_BACK - 0.05, H_FRONT + 0.16, m["roof"], solid=True,
           bottom_y=[H_BACK - 0.04, H_BACK - 0.04, H_FRONT - 0.02, H_FRONT - 0.02],
           top_y=[H_BACK + 0.10, H_BACK + 0.10, H_FRONT + 0.12, H_FRONT + 0.12])

    # Blank Menu & Stand Name Board (`sign_panel`) proudly framed along the top fascia above the open flap!
    b.box((0.0, 3.25, S + 0.08), (4.40, 0.88, 0.12), m["wood_cream"], solid=True)
    b.box((0.0, 3.25, S + 0.15), (4.06, 0.66, 0.04), m["sign_panel"])

    notes = (
        "Oxgate County Fairgrounds: Wooden Food Stand (`kit_fair_stand`, exact 5.0 x 3.0 m, serving "
        "front +Z). Painted red-and-cream wooden fair booth with green shed roof, wooden serving "
        "counter shelf, hinged wooden flap propped open overhead on struts, interior cooler & grill "
        "silhouettes, and blank rooftop menu/name `sign_panel`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_fair_stand", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_fair_stand", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 1.8, 0.0)))


if __name__ == "__main__":
    build()
