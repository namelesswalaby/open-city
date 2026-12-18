"""Trailhead Lot Kit (6/10, <= 800 tris, ONE SEEN PART):
Park waste & recycling station with timber surround and dog-bag dispenser post (`kit_waste_station`).

Two side-by-side bins — dark charcoal-green trash (left) and slate-blue recycling (right) —
housed inside a slatted cedar timber surround with slightly-ajar sloped chute lids so a player
can see the openings, paired with a dog-bag dispenser box on a post beside them. Origin on
ground at middle, +Z front. No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_waste_station
Writes mods/base/models/kit_waste_station.glb and art/data/kit_waste_station.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "timber": "#6d4e35",       # cedar posts & framing
    "slat": "#846244",         # horizontal cedar surround slats
    "concrete": "#9a9891",     # ground pad & post base
    "trash": "#2f3b34",        # charcoal-green trash bin & hood
    "recycle": "#355c7d",      # slate-blue recycling bin & hood
    "chute_dark": "#16181a",   # dark interior chute throat behind open lids
    "steel": "#3a4046",        # dispenser post, hinge trim & hardware
    "dispenser": "#315b43",    # forest-green dog-bag dispenser housing
    "bag_teal": "#5fa69e",     # rolled dog-bag tab peeking from slot
    "sign_panel": "#f0eadc",   # blank icon/header plaques
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role in ("trash", "recycle", "steel", "dispenser") else 0.88)
         for role, c in COLOURS.items()}
    b = Build("kit_waste_station", solid_name=None)
    b.first = m["timber"]

    # --- 1. Concrete Pad & Slatted Timber Surround (x = -0.96 .. +0.46, depth 0.74 m) ---
    CX = -0.25
    b.box((CX, 0.03, 0.0), (1.48, 0.06, 0.78), m["concrete"])

    # Six cedar corner & center-divider posts (y = 0.06 .. 0.96).
    for x in (-0.92, -0.25, 0.42):
        for sz in (-1, 1):
            b.box((x, 0.51, sz * 0.33), (0.09, 0.90, 0.09), m["timber"])
    # Top timber surround cap rim frames.
    for sz in (-1, 1):
        b.box((CX, 0.94, sz * 0.33), (1.44, 0.06, 0.11), m["timber"])
    for x in (-0.92, -0.25, 0.42):
        b.box((x, 0.94, 0.0), (0.11, 0.06, 0.74), m["timber"])

    # Horizontal cedar slats wrapping front, back, and both ends (4 tiers for clean slatted rhythm).
    for y in (0.18, 0.39, 0.60, 0.80):
        for sz in (-1, 1):
            b.box((CX, y, sz * 0.34), (1.36, 0.14, 0.04), m["slat"])
        for x in (-0.93, 0.43):
            b.box((x, y, 0.0), (0.04, 0.14, 0.64), m["slat"])

    # --- 2. Two Lidded Bins inside Surround: Trash (left, x = -0.585) & Recycling (right, x = +0.085) ---
    for bx, role in ((-0.585, "trash"), (0.085, "recycle")):
        # Inner bin liner body visible through slat gaps.
        b.box((bx, 0.49, 0.0), (0.54, 0.84, 0.56), m[role])
        # Raised domed/hooded top cowl (y = 0.94 .. 1.18) with dark front chute throat.
        b.box((bx, 1.07, -0.10), (0.56, 0.24, 0.36), m[role])       # rear hood mass
        b.box((bx, 1.17, 0.02), (0.58, 0.05, 0.60), m[role])        # overhanging rain roof
        for sx in (-1, 1):
            b.box((bx + sx * 0.26, 1.06, 0.16), (0.05, 0.22, 0.24), m[role])  # hood cheek walls
        b.box((bx, 1.05, 0.12), (0.48, 0.18, 0.16), m["chute_dark"])  # dark interior chute throat
        # Slightly-open hinged push-flap lid (tilted inward/upward ~28 deg so player sees it ajar!).
        b.slab([(bx - 0.22, 0.16), (bx + 0.22, 0.16),
                (bx + 0.22, 0.29), (bx - 0.22, 0.29)],
               0.97, 1.14, m["steel"],
               bottom_y=[1.09, 1.09, 1.00, 1.00],
               top_y=[1.13, 1.13, 1.04, 1.04])
        # Blank color-coded header plaque on the front hood fascia (zero text).
        b.box((bx, 1.17, 0.32), (0.36, 0.07, 0.036), m["sign_panel"])

    # --- 3. Dog-Bag Dispenser on a Post beside the Bins (right side, x = +0.80) ---
    DX = 0.80
    b.box((DX, 0.03, 0.0), (0.24, 0.06, 0.24), m["concrete"])
    b.box((DX, 0.78, 0.0), (0.08, 1.48, 0.08), m["steel"])
    # Forest-green weatherproof dog-bag dispenser box (y = 1.02 .. 1.38).
    b.box((DX, 1.20, 0.08), (0.26, 0.36, 0.14), m["dispenser"])
    # Sloped rain cap over dispenser box.
    b.slab([(DX - 0.15, 0.00), (DX + 0.15, 0.00),
            (DX + 0.15, 0.17), (DX - 0.15, 0.17)],
           1.36, 1.43, m["steel"],
           bottom_y=[1.39, 1.39, 1.36, 1.36],
           top_y=[1.43, 1.43, 1.40, 1.40])
    # Dark dispenser slot + chunky teal bag tab sticking out cleanly (>= 3.2 cm).
    b.box((DX, 1.16, 0.15), (0.14, 0.06, 0.036), m["chute_dark"])
    b.box((DX, 1.13, 0.175), (0.06, 0.07, 0.034), m["bag_teal"])
    # Small blank placard mounted above the dispenser on the post (zero text).
    b.box((DX, 1.56, 0.04), (0.24, 0.18, 0.04), m["steel"])
    b.box((DX, 1.56, 0.055), (0.20, 0.14, 0.032), m["sign_panel"])

    notes = (
        "Trailhead Lot Kit (6/10): Park waste & recycling station with dog-bag dispenser post "
        "(`kit_waste_station`, ~1.96 x 0.78 x 1.65 m, +Z front, <= 800 tris). Slatted cedar "
        "surround holding dark trash and slate-blue recycling bins with slightly-open tilted "
        "chute lids, plus adjacent post-mounted green dog-bag dispenser with bag tab and blank placard."
    )
    record = oc.export("kit_waste_station", [b.seen], notes=notes)
    oc.preview("kit_waste_station", record["size_m"],
               shots=(("front", 28, 16), ("back", 208, 16)),
               middle=bl((0.0, 0.80, 0.0)))


if __name__ == "__main__":
    build()
