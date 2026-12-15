"""Midwest Kit: two-storey highway motor court with outside gallery, stairs, walk-in office & open guest room (`kit_motor_court`).

Built to the exact 60.00 x 12.00 m Crossroads strip footprint (`tools/plan_oxgate_crossroads.py`,
STRIP[7650] west: frontage 60 m along X, depth 12 m along Z, two storeys; no forecourt/lot).
Built new rather than reusing `art/motel.py` because `motel_rooms` (28 x 11.2 m, all doors shut)
plus `motel_office` (12 x 10 m) cannot fit two room rows + office inside 60 x 12 m (68 m) and
has no walk-in guest room.

Features:
  * Exact footprint: 60.00 x 12.00 m (room block 60.00 x 9.60 m at z = -6.00 .. +3.60 plus
    2.40 m ground walkway & 2nd-floor open outside gallery at z = +3.60 .. +6.00).
  * Two storeys (floor 1 at 0.10 m, gallery floor 2 at 3.20 m, eaves 6.30 m, hipped roof 8.05 m).
  * West walk-in Registration Office (x = -30 .. -22): open 1.40 x 2.25 m front doorway, glass
    front, blank sign panel (`sign_panel`, 7.60 x 0.90 m) over the office gallery, reception desk,
    key-rack board, and waiting bench.
  * Two walkable exterior 16-step staircases inside the gallery footprint (x = -21.0..-16.2 and
    x = +24.8..+29.6) climbing cleanly from ground to the full-length 2nd-floor outside gallery.
  * One walkable open Ground-Floor Guest Room (x = -15.0 .. -9.0): open 1.10 x 2.15 m doorway,
    carpeted floor, bed with headboard & nightstands, dresser, and clear walk-around aisle.
  * Remaining ground-floor and upper-floor guest rooms rendered with shut doors, windows & AC units.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stucco": "#e6dcc8",          # Warm Midwest sandstone-cream motor court stucco
    "brick": "#9d5a42",           # Warm brick accent piers & lower office wainscot
    "teal": "#2c6b70",            # Classic highway motor-court teal railings & trim band
    "trim": "#f2eee4",            # Clean white window/door trim & gallery fascia
    "roof": "#4f4640",            # Weathered brown-slate hipped shingle roof
    "sign_panel": "#f5f1e6",      # Blank fascia sign band above office
    "glass": "#243642",
    "door": "#a84a36",            # Painted terracotta motel room doors
    "door_office": "#3d464d",
    "concrete": "#9c9a92",        # Walkway, gallery slab & stair treads
    "concrete_dark": "#76756e",
    "tile": "#dfd8ca",            # Office floor tile
    "carpet": "#6d7873",          # Guest room carpet
    "plaster": "#efeae0",         # Interior walls
    "wood": "#6b4c35",            # Reception counter, headboard & dresser
    "bed_sheet": "#eae6dc",
    "bed_blanket": "#3b6570",
    "ac": "#c6c8c4",              # Under-window through-wall AC units
    "steel": "#353c42",           # Gallery columns & stair stringers
    "lamp_motel": "#fff3d0",
    "dark": "#1d1f21",
}

WX, WZ = 60.00, 12.00             # Exact 60.00 x 12.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -30.00 .. +30.00
N, S = -WZ / 2.0, WZ / 2.0        # -6.00 .. +6.00
FRONT_Z = 3.60                    # Room front wall at +3.60; 2.40 m outside gallery +3.60..+6.00
T = 0.26
F1_Y = 0.10
F2_Y = 3.20
EAVE_Y = 6.30
ROOF_TOP_Y = 8.05


def _stair(b, m, x_bot, x_top, z_mid, width=1.25):
    """Walkable 16-step exterior steel-and-concrete stair from F1_Y to F2_Y along X."""
    steps = 16
    dx = (x_top - x_bot) / steps
    dy = (F2_Y - F1_Y) / steps
    for i in range(steps):
        sx = x_bot + (i + 0.5) * dx
        sy_top = F1_Y + (i + 1) * dy
        b.box((sx, sy_top - dy / 2.0, z_mid), (abs(dx) + 0.04, dy, width), m["concrete_dark"], solid=True)
    # Outer teal stair handrail along +Z side
    b.beam((x_bot, F1_Y + 0.95, z_mid + width / 2.0), (x_top, F2_Y + 0.95, z_mid + width / 2.0), 0.06, 0.08, m["teal"])
    for frac in (0.0, 0.33, 0.67, 1.0):
        px = x_bot + (x_top - x_bot) * frac
        py = F1_Y + (F2_Y - F1_Y) * frac
        b.box((px, py + 0.48, z_mid + width / 2.0), (0.06, 0.96, 0.06), m["steel"])


def _shut_room_bay(b, m, x_mid, y0, z_face):
    """Standard motel room front facade bay (4.40 m wide): shut numbered door + window + AC box."""
    # Shut painted door
    dx = x_mid - 1.10
    b.box((dx, y0 + 1.08, z_face + 0.03), (0.96, 2.16, 0.10), m["door"])
    b.box((dx, y0 + 2.20, z_face + 0.05), (1.14, 0.10, 0.08), m["trim"])
    b.box((dx + 0.34, y0 + 1.02, z_face + 0.09), (0.06, 0.06, 0.05), m["dark"])
    # Framed guest-room window + under-window AC unit
    wx = x_mid + 0.80
    b.box((wx, y0 + 1.58, z_face + 0.02), (1.75, 1.24, 0.06), m["glass"])
    b.box((wx, y0 + 0.94, z_face + 0.05), (1.88, 0.08, 0.10), m["trim"])
    b.box((wx, y0 + 2.22, z_face + 0.05), (1.88, 0.08, 0.10), m["trim"])
    b.box((wx, y0 + 0.56, z_face + 0.09), (0.76, 0.44, 0.22), m["ac"])
    b.box((wx, y0 + 0.56, z_face + 0.21), (0.64, 0.30, 0.02), m["dark"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_motel", "steel")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_motor_court")
    b.first = m["stucco"]

    # --- 1. Ground Foundation Slab (-0.45 .. +0.10 m) & Covered Front Walkway (+3.60 .. +6.00) ---
    b.box((0.0, (F1_Y - 0.45) / 2.0, 0.0), (WX, F1_Y + 0.45, WZ), m["concrete"], solid=True)
    # Office tile floor (x = -29.74 .. -22.10) & Open Guest Room carpet (x = -14.88 .. -9.12)
    b.box((-25.92, F1_Y + 0.014, (N + FRONT_Z) / 2.0), (7.60, 0.028, FRONT_Z - N - 2 * T), m["tile"])
    b.box((-12.00, F1_Y + 0.014, (N + FRONT_Z) / 2.0), (5.74, 0.028, FRONT_Z - N - 2 * T), m["carpet"])

    # --- 2. Ground Floor Room Block (y = 0.10 .. 3.20, z = -6.00 .. +3.60) ---
    # 2a. Walkable West Registration Office (x = -30.00 .. -22.00)
    b.wall("x", FRONT_Z - T / 2.0, W, -22.00, F2_Y, m["brick"],
           gaps=[(-28.10, 2.20, 0.85, 2.45), (-25.80, 1.40, F1_Y, F1_Y + 2.25), (-23.60, 2.00, 0.85, 2.45)],
           thick=T, bottom=F1_Y)
    for wx, ww in ((-28.10, 2.20), (-23.60, 2.00)):
        b.box((wx, 1.65, FRONT_Z - T / 2.0), (ww, 1.60, 0.05), m["glass"])
        b.hit((wx, 1.65, FRONT_Z - T / 2.0), (ww, 1.60, 0.12))
        b.box((wx, 0.85, FRONT_Z + 0.02), (ww + 0.12, 0.07, 0.10), m["trim"])
    b.box((-26.46, F1_Y + 1.10, FRONT_Z - T - 0.56), (0.06, 2.18, 1.05), m["door_office"])
    # Office West end wall, rear wall, and East partition wall (-22.00)
    b.wall("z", W + T / 2.0, N, FRONT_Z, EAVE_Y, m["stucco"], gaps=[(0.0, 1.80, 0.95, 2.25)], thick=T, bottom=F1_Y)
    b.box((W + T / 2.0, 1.60, 0.0), (0.05, 1.30, 1.80), m["glass"])
    b.hit((W + T / 2.0, 1.60, 0.0), (0.12, 1.30, 1.80))
    b.box((-22.00, (F1_Y + F2_Y) / 2.0, (N + FRONT_Z) / 2.0), (0.24, F2_Y - F1_Y, FRONT_Z - N), m["plaster"], solid=True)
    # Office rear wall (-6.00) spanning full 60 m behind all rooms (with small bathroom frosted windows)
    b.box((0.0, (F1_Y + EAVE_Y) / 2.0, N + T / 2.0), (WX, EAVE_Y - F1_Y, T), m["stucco"], solid=True)
    for k in range(12):
        rx = -27.20 + k * 4.95
        for ry in (1.75, 4.85):
            b.box((rx, ry, N - 0.02), (0.90, 0.70, 0.06), m["glass"])

    # 2b. Solid middle block between Office (-22.00) and Open Guest Room (-15.00): linen/ice alcove
    b.box((-18.50, (F1_Y + F2_Y) / 2.0, (N + FRONT_Z) / 2.0), (7.00, F2_Y - F1_Y, FRONT_Z - N), m["stucco"], solid=True)
    # Vending / ice machine tucked beside the office wall clear of the stair foot
    b.box((-21.30, F1_Y + 0.95, FRONT_Z + 0.04), (1.05, 1.90, 0.12), m["teal"])

    # 2c. Walkable Open Guest Room 101 (x = -15.00 .. -9.00, 6.00 m wide x 9.10 m deep!)
    b.wall("x", FRONT_Z - T / 2.0, -15.00, -9.00, F2_Y, m["stucco"],
           gaps=[(-13.60, 1.10, F1_Y, F1_Y + 2.15), (-10.80, 2.00, 0.95, 2.25)], thick=T, bottom=F1_Y)
    b.box((-10.80, 1.60, FRONT_Z - T / 2.0), (2.00, 1.30, 0.05), m["glass"])
    b.hit((-10.80, 1.60, FRONT_Z - T / 2.0), (2.00, 1.30, 0.12))
    b.box((-10.80, 0.56, FRONT_Z + 0.08), (0.76, 0.44, 0.22), m["ac"])
    # Swung-in room door leaf & room side partition walls (-15.00 and -9.00)
    b.box((-14.12, F1_Y + 1.05, FRONT_Z - T - 0.52), (0.06, 2.08, 0.96), m["door"])
    for px in (-14.90, -9.10):
        b.box((px, (F1_Y + F2_Y) / 2.0, (N + FRONT_Z) / 2.0), (0.22, F2_Y - F1_Y, FRONT_Z - N), m["plaster"], solid=True)

    # 2d. Ground-Floor Shut Guest Rooms Wing (x = -9.00 .. +30.00, 39.0 m -> 8 rooms @ 4.5 m + utility end)
    b.box((10.50, (F1_Y + F2_Y) / 2.0, (N + FRONT_Z) / 2.0), (39.00, F2_Y - F1_Y, FRONT_Z - N), m["stucco"], solid=True)
    for k in range(8):
        _shut_room_bay(b, m, -6.50 + k * 4.50, F1_Y, FRONT_Z)

    # --- 3. Second Floor (y = 3.20 .. 6.30): Full-Length Walkable Outside Gallery + 12 Upper Rooms ---
    # Solid upper floor room volume (x = -30 .. +30, z = -6.00 .. +3.60)
    b.box((0.0, (F2_Y + EAVE_Y) / 2.0, (N + FRONT_Z) / 2.0), (WX, EAVE_Y - F2_Y, FRONT_Z - N), m["stucco"], solid=True)
    for k in range(12):
        _shut_room_bay(b, m, -27.20 + k * 4.95, F2_Y, FRONT_Z)

    # Walkable 2nd-floor outside gallery deck (y = 3.04 .. 3.20, cleanly cut open around BOTH stairwells!)
    # Full 2.40 m deep gallery segments outside the two stair openings
    for gx0, gx1 in ((-30.00, -20.80), (-16.00, 24.40), (29.20, 30.00)):
        b.box(((gx0 + gx1) / 2.0, F2_Y - 0.08, (FRONT_Z + S) / 2.0), (gx1 - gx0, 0.16, S - FRONT_Z), m["concrete"], solid=True)
        b.box(((gx0 + gx1) / 2.0, F2_Y - 0.08, S + 0.02), (gx1 - gx0, 0.22, 0.06), m["teal"])
    # Continuous inner 1.08 m upper walkway behind each stairwell (z = +3.60 .. +4.68) + stairwell guardrails!
    for gx0, gx1 in ((-20.80, -16.00), (24.40, 29.20)):
        b.box(((gx0 + gx1) / 2.0, F2_Y - 0.08, (FRONT_Z + 4.68) / 2.0), (gx1 - gx0, 0.16, 4.68 - FRONT_Z), m["concrete"], solid=True)
        b.box(((gx0 + gx1) / 2.0, F2_Y + 1.00, 4.68), (gx1 - gx0, 0.07, 0.07), m["teal"], solid=True)
        for p in range(5):
            px = gx0 + (gx1 - gx0) * (p / 4.0)
            b.box((px, F2_Y + 0.50, 4.68), (0.04, 1.00, 0.04), m["steel"])
    # Slender steel support columns framing the stairwells & gallery cleanly (none blocking any step or door!)
    for cx in (-29.80, -21.00, -15.80, -10.00, -4.00, 2.00, 8.00, 14.00, 20.00, 24.20, 29.80):
        b.box((cx, (F1_Y + EAVE_Y) / 2.0, S - 0.14), (0.18, EAVE_Y - F1_Y, 0.18), m["steel"], solid=True)

    # Second-floor gallery outer safety railings along z = +5.90 (continuous on full-depth sections!)
    for x0, x1 in ((-29.90, -20.80), (-16.00, 24.40), (29.20, 29.90)):
        xm, rw = (x0 + x1) / 2.0, x1 - x0
        b.box((xm, F2_Y + 1.00, S - 0.10), (rw, 0.07, 0.08), m["teal"], solid=True)
        b.box((xm, F2_Y + 0.18, S - 0.10), (rw, 0.05, 0.06), m["teal"])
        n_pick = max(2, int(rw / 0.85))
        for p in range(n_pick + 1):
            px = x0 + rw * (p / n_pick)
            b.box((px, F2_Y + 0.58, S - 0.10), (0.04, 0.84, 0.04), m["steel"])
    # End safety railings at West (-29.90) & East (+29.90) gallery ends
    for ex in (W + 0.10, E - 0.10):
        b.box((ex, F2_Y + 1.00, (FRONT_Z + S) / 2.0), (0.08, 0.07, S - FRONT_Z), m["teal"], solid=True)
        b.box((ex, F2_Y + 0.58, (FRONT_Z + S) / 2.0), (0.05, 0.84, 0.05), m["steel"])

    # Two Walkable 16-Step Exterior Staircases rising cleanly through the open gallery stairwells!
    _stair(b, m, -20.80, -16.00, 5.28, width=1.16)
    _stair(b, m, 29.20, 24.40, 5.28, width=1.16)

    # Under-gallery warm sconce lights along both floors
    for lx in (-26.0, -13.0, -2.0, 9.0, 20.0):
        b.box((lx, F2_Y - 0.18, FRONT_Z + 1.20), (0.80, 0.04, 0.30), m["lamp_motel"])
        b.box((lx, EAVE_Y - 0.04, FRONT_Z + 1.20), (0.80, 0.04, 0.30), m["lamp_motel"])

    # --- 4. Continuous Overhanging Hipped Shingle Roof (eaves 6.30 .. ridge 8.05 m) & Blank Sign Band ---
    b.box((0.0, EAVE_Y + 0.10, 0.0), (WX + 0.60, 0.20, WZ + 0.40), m["trim"], solid=True)
    b.box((0.0, EAVE_Y + 0.14, S + 0.22), (WX + 0.64, 0.16, 0.06), m["teal"])
    # Hipped roof prism covering the entire 60 x 12 m motor court
    b.seen.prism((0.0, 0.0, EAVE_Y + 0.20, WX + 0.60, WZ + 0.40),
                 (0.0, 0.0, ROOF_TOP_Y, WX - 10.00, 0.60), m["roof"])
    b.solid.prism((0.0, 0.0, EAVE_Y + 0.20, WX + 0.60, WZ + 0.40),
                  (0.0, 0.0, ROOF_TOP_Y, WX - 10.00, 0.60), m["stucco"])
    # Prominent BLANK SIGN PANEL (`sign_panel`, 7.60 x 0.90 m) mounted over the West Registration Office!
    b.box((-26.00, EAVE_Y + 0.65, S + 0.12), (7.60, 0.90, 0.16), m["sign_panel"])
    b.box((-26.00, EAVE_Y + 1.14, S + 0.14), (7.80, 0.10, 0.20), m["teal"])

    # --- 5. Walkable Interior Furnishings: Registration Office & Open Guest Room 101 ---
    # 5a. West Office Reception Desk, Key Rack & Lobby Bench (x = -29.74 .. -22.10, z = -5.74 .. +3.34)
    b.box((-26.00, F1_Y + 0.52, -1.60), (4.60, 1.04, 0.85), m["wood"], solid=True)
    b.box((-26.00, F1_Y + 1.06, -1.60), (4.76, 0.08, 0.98), m["trim"], solid=True)
    b.box((-26.00, F1_Y + 1.85, N + T + 0.06), (2.40, 1.10, 0.10), m["wood"])       # key-rack cubby board
    b.box((-29.10, F1_Y + 0.44, 0.80), (0.72, 0.14, 2.20), m["teal"], solid=True)   # waiting bench

    # 5b. Open Guest Room 101 (x = -14.88 .. -9.12, z = -5.74 .. +3.34): Queen Bed, Nightstands, Dresser
    # Bed placed against East room wall (x = -11.40..-9.20, z = -0.80) leaving wide 2.30 m walkway from door!
    b.box((-10.45, F1_Y + 0.28, -0.80), (2.10, 0.56, 1.75), m["bed_sheet"], solid=True)
    b.box((-10.75, F1_Y + 0.58, -0.80), (1.45, 0.08, 1.78), m["bed_blanket"])
    b.box((-9.32, F1_Y + 0.72, -0.80), (0.12, 1.15, 1.85), m["wood"], solid=True)   # headboard
    for nz in (-2.05, 0.45):
        b.box((-9.55, F1_Y + 0.32, nz), (0.52, 0.64, 0.52), m["wood"], solid=True)  # nightstands
    # Dresser along West room wall (x = -14.45, z = -1.20)
    b.box((-14.45, F1_Y + 0.44, -1.20), (0.62, 0.88, 1.80), m["wood"], solid=True)
    # Rear bathroom partial partition wall (z = -3.60) with open 1.10 m doorway on West side
    b.wall("x", -3.60, -14.88, -9.12, F2_Y, m["plaster"],
           gaps=[(-13.40, 1.10, F1_Y, F1_Y + 2.15)], thick=0.16, bottom=F1_Y)

    notes = (
        "Midwest kit two-storey highway motor court (`kit_motor_court`, exact 60.00 x 12.00 m "
        "Crossroads strip footprint from `tools/plan_oxgate_crossroads.py`; eaves 6.30 m, hipped "
        "roof 8.05 m; no forecourt/lot). Room block 60.00 x 9.60 m plus 2.40 m covered walkway & "
        "walkable 2nd-floor outside gallery with teal railings and twin 16-step exterior stairs "
        "inside the footprint. Walk-in West Registration Office (open 1.40 x 2.25 m front door, "
        "reception desk, key board, bench) beneath blank `sign_panel` (7.60 x 0.90 m), plus one "
        "open walkable ground-floor Guest Room 101 (open 1.10 x 2.15 m door, queen bed, nightstands, "
        "dresser, rear bath alcove) and 20 shut exterior room bays with AC units. Front faces +Z; "
        "zero on ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_motor_court", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_motor_court", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 3.6, 0.0)))


if __name__ == "__main__":
    build()
