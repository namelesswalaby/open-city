"""Oxgate Tall Building (Item 552): Mid-Century Telephone Exchange Switching Building
(`oxgate_phone_exchange`, 30.0 x 24.0 m, five tall windowless switching storeys to 22.8 m +
20.0 m galvanized steel lattice roof mast with microwave horn & parabolic dishes rising to 43.0 m).

Run with:  python3 art/build.py oxgate_phone_exchange
Writes mods/base/models/oxgate_phone_exchange.glb and art/data/oxgate_phone_exchange.json.

Fits inside a 78 x 40 m downtown lot; origin at ground centre, main street +Z.
  * Five tall heavy switching-equipment storeys (each 4.40 m, parapet 22.80 m) in dark utility
    brick framed by bold vertical precast concrete pilaster piers — almost no windows above the
    ground floor (only narrow louvered mechanical vents and two frosted stairwell slits).
  * One small recessed steel employee entrance door at (-9.50, 0.04, +12.00) (1.10 x 2.20 m clear
    opening into a small concrete security vestibule, tiny blank `sign_panel` 1.80 x 0.42 m),
    plus a closed steel utility service roll-door on the West (-X) face.
  * 20.0 m tall 4-legged galvanized steel lattice microwave mast on the roof (y = 22.50..42.50 m)
    with 6 X-braced tiers, upper maintenance platform, red aircraft beacon, and four large
    Midwest telephone-company microwave dishes & horn reflectors. Solid collider: `solid-colonly`.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_tel": "#6f4b3e",
    "brick_dark": "#54382e",
    "concrete": "#aca89e",
    "concrete_dark": "#7f7c75",
    "louver_dark": "#2d3236",
    "steel_galv": "#a4acb4",
    "steel_dark": "#3b4147",
    "dish_white": "#e5e3db",
    "dish_back": "#6c737a",
    "glass_frost": "#4a5f66",
    "roof": "#3a3e43",
    "sign_panel": "#e6e2d8",
    "beacon_red": "#c82d26",
    "lamp_warm": "#f5e3ba",
    "plaster": "#dad6cc",
}

W, E = -15.00, 15.00           # 30.00 m wide
N, S = -12.00, 12.00           # 24.00 m deep
FLOOR_Y = 0.04
ROOF_Y = 22.20                 # 5 tall switching storeys (~4.40 m each!)
PARAPET_Y = 23.00
MAST_BASE_Y = 22.20
MAST_TOP_Y = 42.20             # Exact 20.0 m steel lattice roof mast!
T = 0.46


def _microwave_dish(part, gx, gy, gz, yaw_deg, r=1.45, white_mat=None, back_mat=None, steel_mat=None):
    """Add a classic telecommunications microwave dish/drum aimed outward at `yaw_deg` (0 = +Z)."""
    ang = math.radians(yaw_deg)
    fx, fz = math.sin(ang), math.cos(ang)     # outward pointing vector
    rx, rz = math.cos(ang), -math.sin(ang)    # right axis
    sides = 10
    # Shallow drum/parabolic dish face (depth 0.55 m) + feed horn cone
    r_back, r_front = [], []
    for i in range(sides):
        a = math.tau * i / sides
        ca, sa = math.cos(a), math.sin(a)
        dx, dy, dz = rx * ca * r, sa * r, rz * ca * r
        r_back.append(part._v(*bl((gx - fx * 0.25 + dx * 0.72, gy + dy * 0.72, gz - fz * 0.25 + dz * 0.72))))
        r_front.append(part._v(*bl((gx + fx * 0.35 + dx, gy + dy, gz + fz * 0.35 + dz))))
    bslot = part._slot(back_mat)
    wslot = part._slot(white_mat)
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((r_back[i], r_back[j], r_front[j], r_front[i]))
        f.material_index = bslot
        f.smooth = False
    f_face = part.bm.faces.new(r_front)
    f_face.material_index = wslot
    f_back = part.bm.faces.new(r_back[::-1])
    f_back.material_index = bslot
    # Mounting strut back to mast
    part.beam(bl((gx - fx * 0.90, gy, gz - fz * 0.90)), bl((gx - fx * 0.20, gy, gz - fz * 0.20)), 0.14, 0.14, steel_mat)


def build():
    oc.reset()
    shiny = ("steel_galv", "glass_frost", "beacon_red", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_phone_exchange")
    b.first = m["brick_tel"]

    # --- 1. Heavy Concrete Base Plinth (-0.25..+0.04 m) & Main 5-Storey Windowless Switching Monolith ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, 0.0), (E - W + 0.30, FLOOR_Y + 0.25, S - N + 0.30), m["concrete_dark"], solid=True)
    # Upper 4.5 switching storeys (y = 3.60..23.00 m) as one heavy windowless monolith!
    b.box((0.0, (3.60 + PARAPET_Y) / 2.0, 0.0), (E - W, PARAPET_Y - 3.60, S - N), m["brick_tel"], solid=True)
    # Ground storey (0.04..3.60 m): solid switching mass EXCEPT the enclosed 5.0 x 3.94 m security vestibule at x = -12.0..-7.0, z = +7.60..+11.54
    b.box((0.0, 1.82, -2.20), (E - W, 3.56, S - N - 4.40), m["brick_tel"], solid=True)
    b.box((-13.50, 1.82, 9.57), (3.00, 3.56, 3.94), m["brick_tel"], solid=True)   # West of vestibule (-15.0..-12.0)
    b.box((4.00, 1.82, 9.57), (22.00, 3.56, 3.94), m["brick_tel"], solid=True)    # East of vestibule (-7.0..+15.0)
    # South front wall with ONE small open steel employee door at x = -9.50 (1.10 x 2.20 m clear!)
    b.wall("x", S - T / 2.0, W, E, 3.60, m["concrete"],
           gaps=[(-9.50, 1.10, FLOOR_Y, FLOOR_Y + 2.20)], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, 7.60, S - T, 3.60, m["concrete"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, 7.60, S - T, 3.60, m["concrete"], thick=T, bottom=FLOOR_Y)
    # Interior dim concrete vestibule behind the one small door (enclosed 5.0 x 3.94 m room + flush inner steel door)
    b.box((-9.50, FLOOR_Y + 0.015, 9.57), (4.96, 0.03, 3.90), m["plaster"])
    b.box((-9.00, FLOOR_Y + 1.08, S - T - 0.48), (0.06, 2.16, 0.90), m["steel_dark"])  # swung-in outer steel door
    b.box((-9.50, FLOOR_Y + 1.15, 7.66), (1.15, 2.25, 0.12), m["steel_dark"])           # locked inner door flush against back wall z=7.60
    # Small plain concrete canopy hood, bulkhead lamp & tiny blank `sign_panel` (1.80 x 0.42 m) over the one small door
    b.box((-9.50, 2.75, S + 0.65), (2.40, 0.24, 1.30), m["concrete_dark"], solid=True)
    b.box((-9.50, 2.59, S + 0.50), (0.50, 0.06, 0.30), m["lamp_warm"])
    b.box((-9.50, 3.25, S + 0.14), (1.80, 0.42, 0.08), m["sign_panel"])
    b.box((-9.50, -0.04, S + 0.95), (2.40, 0.14, 1.90), m["concrete"], solid=True)

    # --- 2. Brutalist/Mid-Century Precast Concrete Structural Pilasters, Belt Bands & Mechanical Louvers ---
    # Deep projecting vertical precast concrete piers dividing the blind brick facade into monolithic bays
    for px in (-14.7, -9.0, -3.0, 3.0, 9.0, 14.7):
        b.box((px, (3.60 + PARAPET_Y) / 2.0, S + 0.18), (0.85, PARAPET_Y - 3.60, 0.40), m["concrete"])
        b.box((px, (3.60 + PARAPET_Y) / 2.0, N - 0.18), (0.85, PARAPET_Y - 3.60, 0.40), m["concrete"])
    for pz in (-11.7, -6.0, 0.0, 6.0, 11.7):
        b.box((W - 0.18, (3.60 + PARAPET_Y) / 2.0, pz), (0.40, PARAPET_Y - 3.60, 0.85), m["concrete"])
        b.box((E + 0.18, (3.60 + PARAPET_Y) / 2.0, pz), (0.40, PARAPET_Y - 3.60, 0.85), m["concrete"])
    # Heavy precast concrete transfer band above ground floor (y = 3.65 m) and perimeter roof cornice framing exposed dark roof
    b.box((0.0, 3.65, 0.0), (E - W + 0.65, 0.55, S - N + 0.65), m["concrete"], solid=True)
    cw = 0.85
    b.box((0.0, PARAPET_Y - 0.25, S - cw / 2.0 + 0.36), (E - W + 0.72, 0.68, cw), m["concrete"], solid=True)
    b.box((0.0, PARAPET_Y - 0.25, N + cw / 2.0 - 0.36), (E - W + 0.72, 0.68, cw), m["concrete"], solid=True)
    b.box((W + cw / 2.0 - 0.36, PARAPET_Y - 0.25, 0.0), (cw, 0.68, S - N + 0.72), m["concrete"], solid=True)
    b.box((E - cw / 2.0 + 0.36, PARAPET_Y - 0.25, 0.0), (cw, 0.68, S - N + 0.72), m["concrete"], solid=True)
    b.box((0.0, PARAPET_Y + 0.04, 0.0), (E - W - 1.10, 0.16, S - N - 1.10), m["roof"])

    # Mechanical cooling louver bands (dark slotted intake grilles — NO office windows!) & 1 frosted stairwell slit
    for ly in (7.80, 16.60):
        for lx in (-6.0, 6.0):
            b.box((lx, ly, S + 0.04), (3.60, 1.05, 0.10), m["louver_dark"])
            b.box((lx, ly, N - 0.04), (3.60, 1.05, 0.10), m["louver_dark"])
    # One narrow vertical frosted stairwell slit on the far SE corner (almost no windows above ground floor!)
    b.box((12.40, 13.00, S + 0.03), (0.75, 14.50, 0.08), m["glass_frost"])
    # Ground-floor closed steel utility service roll-door on West (-X) face + 2 narrow ground-floor security windows
    b.box((W - 0.06, 1.85, -3.00), (0.12, 3.30, 3.40), m["steel_dark"])
    for gx in (0.0, 6.0):
        b.box((gx, 2.25, S + 0.04), (2.20, 0.90, 0.10), m["glass_frost"])

    # --- 3. 20.0 m TALL GALVANIZED STEEL LATTICE ROOF MAST (y = 22.20..42.20 m) + MICROWAVE DISHES! ---
    mx, mz = 2.00, -1.00          # Slightly off-centre over structural core
    # Reinforced concrete roof equipment plinth under mast
    b.box((mx, ROOF_Y + 0.55, mz), (5.20, 1.10, 5.20), m["concrete_dark"], solid=True)
    b.box((-7.50, ROOF_Y + 1.35, -3.00), (7.60, 2.50, 6.80), m["concrete_dark"], solid=True)  # chiller / cable headhouse

    tiers = 6
    base_half = 1.90              # 3.80 m square lattice base at y = 23.0 m
    top_half = 0.62               # 1.24 m square lattice top at y = 42.2 m
    ys = [23.00 + k * (MAST_TOP_Y - 23.00) / tiers for k in range(tiers + 1)]
    halves = [base_half + (top_half - base_half) * (k / float(tiers)) for k in range(tiers + 1)]

    # 4 continuous tapered corner angle-iron legs (0.14 -> 0.09 m steel beams)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.beam((mx + sx * base_half, 23.00, mz + sz * base_half),
                   (mx + sx * top_half, MAST_TOP_Y, mz + sz * top_half), 0.14, 0.14, m["steel_galv"])

    # 6 tiers of horizontal struts & X-diagonal lattice bracing on all 4 faces (bold >= 7 cm so crisp across town!)
    for k in range(tiers):
        y0, y1 = ys[k], ys[k + 1]
        h0, h1 = halves[k], halves[k + 1]
        # Horizontal girth rails at top of tier
        for sz in (-1, 1):
            b.beam((mx - h1, y1, mz + sz * h1), (mx + h1, y1, mz + sz * h1), 0.08, 0.08, m["steel_galv"])
        for sx in (-1, 1):
            b.beam((mx + sx * h1, y1, mz - h1), (mx + sx * h1, y1, mz + h1), 0.08, 0.08, m["steel_galv"])
        # X-bracing diagonals on South/North & West/East faces
        for sz in (-1, 1):
            b.beam((mx - h0, y0, mz + sz * h0), (mx + h1, y1, mz + sz * h1), 0.065, 0.065, m["steel_galv"])
            b.beam((mx + h0, y0, mz + sz * h0), (mx - h1, y1, mz + sz * h1), 0.065, 0.065, m["steel_galv"])
        for sx in (-1, 1):
            b.beam((mx + sx * h0, y0, mz - h0), (mx + sx * h1, y1, mz + h1), 0.065, 0.065, m["steel_galv"])
            b.beam((mx + sx * h0, y0, mz + h0), (mx + sx * h1, y1, mz - h1), 0.065, 0.065, m["steel_galv"])

    # Upper steel microwave deck platform at y = 35.8 m + top lightning mast & red aircraft warning beacon (43.2 m)
    b.box((mx, 35.80, mz), (3.10, 0.18, 3.10), m["steel_dark"])
    b.box((mx, 36.85, mz + 1.50), (3.10, 0.06, 0.06), m["steel_galv"])
    b.box((mx, 36.85, mz - 1.50), (3.10, 0.06, 0.06), m["steel_galv"])
    b.box((mx, MAST_TOP_Y + 0.08, mz), (1.40, 0.16, 1.40), m["steel_dark"])
    b.box((mx, MAST_TOP_Y + 0.65, mz), (0.09, 1.10, 0.09), m["steel_galv"])
    b.box((mx, MAST_TOP_Y + 1.25, mz), (0.28, 0.34, 0.28), m["beacon_red"])

    # Four big Microwave Parabolic Dishes mounted around the upper mast (facing S, E, W, NE!)
    _microwave_dish(b.seen, mx + 0.0, 38.2, mz + 1.65, 0.0, r=1.55,
                    white_mat=m["dish_white"], back_mat=m["dish_back"], steel_mat=m["steel_dark"])
    _microwave_dish(b.seen, mx + 1.60, 39.8, mz - 0.15, 90.0, r=1.40,
                    white_mat=m["dish_white"], back_mat=m["dish_back"], steel_mat=m["steel_dark"])
    _microwave_dish(b.seen, mx - 1.70, 34.0, mz + 0.20, -90.0, r=1.65,
                    white_mat=m["dish_white"], back_mat=m["dish_back"], steel_mat=m["steel_dark"])
    _microwave_dish(b.seen, mx + 0.85, 34.4, mz - 1.65, 165.0, r=1.30,
                    white_mat=m["dish_white"], back_mat=m["dish_back"], steel_mat=m["steel_dark"])

    # Clean tapered solid collider for the roof mast
    b.hit((mx, (MAST_BASE_Y + MAST_TOP_Y) / 2.0, mz), (3.60, MAST_TOP_Y - MAST_BASE_Y, 3.60))

    notes = (
        "Oxgate Tall Building (Item 552): Mid-Century Telephone Exchange (`oxgate_phone_exchange`, "
        "30.0 x 24.0 m, five tall windowless switching storeys to 23.0 m + 20.0 m galvanized steel "
        "lattice roof mast with four microwave dishes & beacon to 43.6 m; fits inside a 78 x 40 m "
        "downtown lot; origin at ground centre, main street +Z). Dark utility brick framed by heavy "
        "precast concrete pilasters and mechanical louver grilles—almost no windows above ground "
        "floor (one narrow frosted stairwell slit on SE corner). One small recessed steel employee "
        "door at (-9.50, 0.04, +12.00) (1.10 x 2.20 m clear opening into enclosed 5.0 x 3.94 m "
        "security vestibule with locked inner steel door flush against back wall z=7.60, blank "
        "`sign_panel` 1.80 x 0.42 m). Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_phone_exchange", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_phone_exchange", record["size_m"], shots=(("front", 36, 18), ("back", 216, 18)), middle=bl((0.0, 20.5, 0.0)))


if __name__ == "__main__":
    build()
