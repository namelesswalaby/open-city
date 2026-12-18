"""Branches Public Places — Station Level (23/36, <= 1500 tris, 14 PARTS):
Bank of station PIN lockers (`kit_branches_lockers`).

3.00 m wide x 2.00 m high x 0.58 m deep Branches locker bank in deep green, warm oak,
dark steel, and brushed brass. Five bays with three door sizes:
  - Bays 1-2 (left): 8 small daypack lockers (Door_1 .. Door_8)
  - Bays 3-4 (middle-right): 4 medium suitcase lockers (Door_9 .. Door_12)
  - Bay 5 (far right): 1 tall paddle/gear locker (Door_13)
Every door is a separate hinged part (`Door_1` .. `Door_13`) pivoted on its left hinge
edge, with its own PIN keypad, status pad, and brass pull. Opening any door reveals a
finished recessed cubby. Origin on floor at middle, +Z visitor front. Every member >= 3 cm.
No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_branches_lockers
Writes mods/base/models/kit_branches_lockers.glb and art/data/kit_branches_lockers.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "branches_green": "#254a43",  # locker bank carcass & dividers
    "oak": "#856242",             # hinged locker doors & top cap
    "steel": "#323940",           # plinth & PIN keypad housings
    "brass": "#bd944c",           # pulls, hinges & top trim strip
    "keypad": "#cfd6d4",          # light keypad face / blank button cluster
    "status_teal": "#3aa696",     # active locker LED strip
}


def make_door(index, x0, x1, y0, y1, m):
    """Build one hinged locker door (`Door_<index>`) pivoted on its left hinge edge."""
    w = (x1 - x0) - 0.016   # crisp 8 mm reveal on each side
    h = (y1 - y0) - 0.016   # crisp 8 mm reveal top/bottom
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    z_door = 0.278
    # Hinge pivot on the left front edge so Y-rotation swings door outward (+Z).
    p = oc.Part(f"Door_{index}", origin=bl((x0 + 0.008, y0 + 0.008, z_door)))
    # Door slab (3.6 cm thick).
    p.box(bl((cx, cy, z_door)), (w, 0.036, h), m["oak"])
    # Brass hinge barrel on left edge (3.4 cm square).
    p.box(bl((x0 + 0.025, cy, z_door + 0.012)), (0.034, 0.034, min(0.14, h * 0.35)), m["brass"])
    # Brass pull handle near right edge.
    handle_y = cy if h < 1.0 else (y0 + 1.02)
    p.box(bl((x1 - 0.055, handle_y, z_door + 0.026)), (0.034, 0.044, 0.13), m["brass"])
    # PIN keypad housing & blank button face beside the pull.
    kp_x = x1 - 0.145
    kp_y = handle_y + (0.01 if h < 0.5 else 0.06)
    p.box(bl((kp_x, kp_y, z_door + 0.016)), (0.088, 0.036, 0.125), m["steel"])
    p.box(bl((kp_x, kp_y - 0.010, z_door + 0.024)), (0.058, 0.032, 0.074), m["keypad"])
    p.box(bl((kp_x, kp_y + 0.040, z_door + 0.024)), (0.058, 0.032, 0.030), m["status_teal"])
    return p


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("brass", "status_teal") else (0.50 if role in ("steel", "keypad") else 0.78))
         for role, c in COLOURS.items()}
    b = Build("kit_branches_lockers", solid_name=None)
    b.first = m["branches_green"]

    # --- 1. Main Locker Bank Carcass (3.00 m wide x 2.00 m high x 0.58 m deep) ---
    b.box((0.0, 0.06, -0.01), (3.00, 0.12, 0.56), m["steel"])            # floor plinth
    b.box((0.0, 1.04, -0.27), (3.00, 1.84, 0.04), m["branches_green"])   # rear wall
    b.box((0.0, 0.14, -0.01), (3.00, 0.04, 0.56), m["branches_green"])   # bottom deck
    b.box((0.0, 1.97, 0.00), (3.02, 0.06, 0.60), m["oak"])               # warm oak top cap
    b.box((0.0, 1.925, 0.285), (3.00, 0.034, 0.034), m["brass"])         # front cornice trim

    # Six vertical bay dividers at 0.592 m pitch -> 5 clear bays of 0.552 m width.
    div_x = [-1.48 + i * 0.592 for i in range(6)]
    for x in div_x:
        b.box((x, 1.04, -0.01), (0.04, 1.80, 0.56), m["branches_green"])

    y_bot, y_top = 0.16, 1.91
    # Horizontal interior shelves:
    # Bays 0 & 1: 4 small lockers each (3 interior shelves per bay).
    for bay in (0, 1):
        cx = 0.5 * (div_x[bay] + div_x[bay + 1])
        for sy in (0.5975, 1.035, 1.4725):
            b.box((cx, sy, -0.02), (0.56, 0.034, 0.52), m["branches_green"])
    # Bays 2 & 3: 2 medium lockers each (1 interior shelf per bay).
    for bay in (2, 3):
        cx = 0.5 * (div_x[bay] + div_x[bay + 1])
        b.box((cx, 1.035, -0.02), (0.56, 0.034, 0.52), m["branches_green"])
    # Bay 4 (far right): 1 tall full-height gear/paddle locker (no middle shelf).

    # --- 2. Thirteen Hinged Locker Doors (`Door_1` .. `Door_13`) ---
    doors = []
    idx = 1
    # Small doors (Bays 0 & 1, 4 rows each -> Door_1 .. Door_8)
    small_ys = [y_bot, 0.5975, 1.035, 1.4725, y_top]
    for bay in (0, 1):
        x0, x1 = div_x[bay] + 0.02, div_x[bay + 1] - 0.02
        for r in range(4):
            doors.append(make_door(idx, x0, x1, small_ys[r] + 0.017 if r > 0 else y_bot,
                                   small_ys[r + 1] - 0.017 if r < 3 else y_top, m))
            idx += 1
    # Medium doors (Bays 2 & 3, 2 rows each -> Door_9 .. Door_12)
    med_ys = [y_bot, 1.035, y_top]
    for bay in (2, 3):
        x0, x1 = div_x[bay] + 0.02, div_x[bay + 1] - 0.02
        for r in range(2):
            doors.append(make_door(idx, x0, x1, med_ys[r] + 0.017 if r > 0 else y_bot,
                                   med_ys[r + 1] - 0.017 if r < 1 else y_top, m))
            idx += 1
    # Tall door (Bay 4 -> Door_13)
    doors.append(make_door(idx, div_x[4] + 0.02, div_x[5] - 0.02, y_bot, y_top, m))

    notes = (
        "Branches Station Level (23/36): Bank of PIN lockers (`kit_branches_lockers`, "
        "3.02 x 0.62 x 2.00 m, +Z visitor front, <= 1500 tris). Five bays with three door sizes: "
        "8 small (Door_1..Door_8), 4 medium (Door_9..Door_12), and 1 tall (Door_13), each door "
        "a separate hinged part pivoted on its left edge with PIN keypad, LED strip & brass pull."
    )
    record = oc.export("kit_branches_lockers", [b.seen] + doors, notes=notes)
    oc.preview("kit_branches_lockers", record["size_m"],
               shots=(("front", 28, 14), ("back", 208, 14)),
               middle=bl((0.0, 1.00, 0.0)))


if __name__ == "__main__":
    build()
