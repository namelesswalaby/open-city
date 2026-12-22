"""Oxgate riverside tall lift car: scenic glass, steel, and cedar through-entry gorge cab.

Measured in game axes (+X east toward guide spine, -X west toward river view, +Y up, +Z south):
  * Sized 2.36 m wide (x = -1.18 .. +1.18 m) by 2.46 m deep (z = -1.23 .. +1.23 m), fitting
    cleanly inside the 2.60 x 2.70 m gorge lift hoistway with 12 cm running clearance, and
    0.04 m from the door sill at each floor (z = +-1.27 m in the shaft; nothing here is wider
    than z = +-1.25 m).
  * It runs 28.43 m: its floor stands at y = 0.00 m in the shaft at the park and at y = 28.43 m at
    the bridge, 1.00 m and 29.43 m in the town.
  * Zero (0, 0, 0) sits on the top of the cab floor at its middle (deck slab y = -0.14 .. 0.00 m),
    seen-only part so the game's lift controller drives and collides it cleanly.
  * Clear 1.40 m wide by 2.30 m high unobstructed walkthrough portals on both +Z (south park
    landing entrance) and -Z (north bridge-walk entrance), the same size and on the same middle
    (x = 0) as the shaft's.
  * Asymmetric small-town civic interior:
      - West (-X) full-height river-view glazing with continuous stainless handrail.
      - East (+X) upper bluff-view glazing over cedar slat wainscoting, a narrow 0.24 m cedar
        perch bench (leaving 1.88 m clear through-aisle), and exterior steel guide-rail shoes
        at z = -0.75 m and +0.75 m.
      - Brushed stainless operating panel on the northeast return post, brass inspection plate
        on the northwest post, recessed warm ceiling lamp, oxidized-copper drip roof, and offset
        steel hoisting crosshead yoke.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import bl

COLOURS = {
    "steel": "#394843",
    "steel_dark": "#26302d",
    "floor": "#4d4e50",
    "stainless": "#c2cad0",
    "cedar": "#8e6540",
    "copper": "#588373",
    "glass": "#7898a6",
    "lamp": "#f4e6b8",
    "button": "#e8e2d4",
    "brass": "#a18344",
}

CAB_W = 2.36
CAB_L = 2.46
HX, HZ = CAB_W / 2.0, CAB_L / 2.0   # 1.18, 1.23 m
CEIL_Y = 2.34
DOOR_W = 1.40
DOOR_H = 2.30


def _box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def _beam(part, a, b_pt, w, h, mat):
    part.beam(bl(a), bl(b_pt), w, h, mat)


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.25 if role == "lamp" else (0.35 if role in ("glass", "stainless", "brass") else (0.50 if "steel" in role or role == "copper" else 0.85))
        m[role] = oc.mat(role, col, rough=rough)

    car = oc.Part("oxgate_river_lift_car", origin=bl((0.0, 0.0, 0.0)))

    # --- 1. Structural Floor Frame (y = -0.14 .. 0.00 m; walking top strictly at y = 0.00 m) ---
    _box(car, (0.0, -0.08, 0.0), (CAB_W, 0.12, CAB_L), m["steel_dark"])
    _box(car, (0.0, -0.01, 0.0), (CAB_W - 0.12, 0.024, CAB_L - 0.16), m["floor"])
    # Brushed stainless non-slip threshold sills across both +Z and -Z 1.40 m walkthrough portals
    for sz in (-1.0, 1.0):
        _box(car, (0.0, -0.008, sz * (HZ - 0.05)), (DOOR_W + 0.08, 0.024, 0.10), m["stainless"])

    # --- 2. Corner Posts, Door Return Cheeks & Headers (+Z and -Z open 1.40 x 2.30 m portals!) ---
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            # Heavy corner angle post (x = +-1.13, z = +-1.18)
            _box(car, (sx * (HX - 0.05), CEIL_Y / 2.0, sz * (HZ - 0.05)), (0.10, CEIL_Y, 0.10), m["steel_dark"])
            # Door return cheek panel framing the 1.40 m doorway (x = +-0.70 .. +-1.08)
            _box(car, (sx * 0.89, DOOR_H / 2.0, sz * (HZ - 0.04)), (0.38, DOOR_H, 0.08), m["steel"])
            _box(car, (sx * 0.725, DOOR_H / 2.0, sz * (HZ - 0.04)), (0.05, DOOR_H, 0.10), m["stainless"])
    # Portal transom headers and side top frame beams above y = 2.30 m all round
    for sz in (-1.0, 1.0):
        _box(car, (0.0, DOOR_H + 0.045, sz * (HZ - 0.04)), (CAB_W, 0.09, 0.09), m["steel_dark"])
    for sx in (-1.0, 1.0):
        _box(car, (sx * (HX - 0.04), 2.30, 0.0), (0.09, 0.09, CAB_L - 0.16), m["steel_dark"])

    # --- 3. West (-X) Full-Height Panoramic River-View Glazing & Grab Rail ---
    _box(car, (-HX + 0.04, 0.11, 0.0), (0.08, 0.22, CAB_L - 0.18), m["steel_dark"])
    _box(car, (-HX + 0.04, 1.24, 0.0), (0.04, 2.06, CAB_L - 0.18), m["glass"])
    # Exterior vertical mullion dividing west glass asymmetrically into two unequal panes
    _box(car, (-HX + 0.04, 1.24, -0.18), (0.07, 2.06, 0.06), m["steel"])
    # Interior brushed stainless handrail along west glass wall (y = 0.90 m)
    _box(car, (-HX + 0.12, 0.90, 0.0), (0.04, 0.04, CAB_L - 0.36), m["stainless"])
    for bz in (-0.85, 0.0, 0.85):
        _box(car, (-HX + 0.08, 0.90, bz), (0.08, 0.04, 0.04), m["steel_dark"])

    # --- 4. East (+X) Wainscoting, Upper Bluff Window, Cedar Perch Bench & Guide Shoes ---
    _box(car, (HX - 0.04, 0.44, 0.0), (0.08, 0.88, CAB_L - 0.18), m["steel_dark"])
    _box(car, (HX - 0.085, 0.46, 0.0), (0.03, 0.74, CAB_L - 0.26), m["cedar"])
    _box(car, (HX - 0.04, 1.58, 0.0), (0.04, 1.38, CAB_L - 0.18), m["glass"])
    _box(car, (HX - 0.04, 0.89, 0.0), (0.09, 0.06, CAB_L - 0.18), m["steel"])

    # Narrow 0.24 m cedar rest perch along east wall (x = +0.86 .. +1.10, leaving 1.88 m clear aisle!)
    _box(car, (HX - 0.20, 0.46, 0.05), (0.24, 0.05, 1.36), m["cedar"])
    for bz in (-0.48, 0.58):
        _beam(car, (HX - 0.07, 0.22, bz), (HX - 0.28, 0.44, bz), 0.05, 0.05, m["steel_dark"])

    # Exterior guide-rail channel shoes on +X at z = -0.75 and +0.75 (matching shaft guide rails!)
    for gz in (-0.75, 0.75):
        _box(car, (HX + 0.03, 0.12, gz), (0.08, 0.24, 0.14), m["steel_dark"])
        _box(car, (HX + 0.03, 2.24, gz), (0.08, 0.24, 0.14), m["steel_dark"])

    # --- 5. Asymmetric Controls: Northeast Operating Panel & Northwest Brass Inspection Plaque ---
    # Northeast return inside face (x = +0.89, z = -1.14, facing +Z into cab)
    _box(car, (0.89, 1.24, -HZ + 0.10), (0.22, 0.56, 0.035), m["stainless"])
    _box(car, (0.89, 1.42, -HZ + 0.12), (0.13, 0.07, 0.02), m["steel_dark"])
    for by in (1.28, 1.18, 1.08):
        _box(car, (0.85, by, -HZ + 0.12), (0.04, 0.04, 0.025), m["button"])
        _box(car, (0.93, by, -HZ + 0.12), (0.04, 0.04, 0.025), m["button"])
    # Northwest return inside face: small brass certificate plaque
    _box(car, (-0.89, 1.38, -HZ + 0.10), (0.18, 0.22, 0.025), m["brass"])

    # --- 6. Ceiling Diffuser, Oxidized-Copper Weather Drip Cap & Offset Hoisting Yoke ---
    _box(car, (0.0, CEIL_Y + 0.05, 0.0), (CAB_W, 0.10, CAB_L), m["steel_dark"])
    _box(car, (0.0, CEIL_Y - 0.012, 0.0), (1.16, 0.03, 1.32), m["lamp"])
    # Shallow four-way copper drip hood (0.02 m past the cab at the doors, to pass the shaft's sills)
    car.prism(
        (0.0, 0.0, CEIL_Y + 0.10, CAB_W + 0.10, CAB_L + 0.04),
        (0.0, 0.0, CEIL_Y + 0.22, CAB_W - 0.36, CAB_L - 0.36),
        m["copper"],
    )
    # Offset heavy steel hoisting crosshead beam & cable shackle block (shifted +0.12 m toward east spine)
    _box(car, (0.12, CEIL_Y + 0.27, 0.0), (2.18, 0.12, 0.24), m["steel_dark"])
    _box(car, (0.18, CEIL_Y + 0.38, 0.0), (0.34, 0.14, 0.28), m["stainless"])

    notes = (
        "Scenic outdoor cab for the riverside tall lift (2.36 x 2.46 m outer, 2.34 m clear inside "
        "headroom, zero on the floor top at the middle, seen-only part). Runs 28.43 m, from y = 0.00 m to "
        "y = 28.43 m in the shaft (1.00 to 29.43 m in the town). Open 1.40 x 2.30 m "
        "walkthrough portals on both south (+Z park landing) and north (-Z bridge walk) ends. "
        "Panoramic west river-view glazing with stainless handrail, east cedar wainscoting with "
        "upper bluff window, narrow cedar rest perch, exterior east guide shoes, northeast "
        "stainless control panel, brass inspection plate, warm ceiling diffuser, copper drip "
        "hood, and offset steel hoisting yoke."
    )
    record = oc.export("oxgate_river_lift_car", [car], notes=notes)
    oc.preview(
        "oxgate_river_lift_car",
        (3.8, 3.8, 3.8),
        shots=(("front", 34, 15), ("back", 214, 15)),
        middle=bl((0.0, 1.25, 0.0)),
    )


if __name__ == "__main__":
    build()
