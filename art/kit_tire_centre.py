"""Midwest Kit: modern 3-bay regional tire & alignment centre (`kit_tire_centre`).

Built to the exact 26.00 x 20.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main south: frontage 26 m along X, depth 20 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 26.00 x 20.00 m (elevated 6.20 m West corner customer pavilion at x = -13..-4.8
    with a recessed 1.40 m sheltered corner entry vestibule, paired with a deeper 5.40 m three-bay
    service wing at x = -4.8..+13.0; no forecourt).
  * Distinct from `kit_tire_shop` (24 x 18 m, 2 bays): steel-blue & crisp off-white ribbed cladding
    with gold-ochre fascia band, taller corner entrance tower, twin blank `sign_panel` boards
    (7.20 x 0.90 m on corner tower, 14.50 x 0.85 m over bays), and a much deeper 16.5 m clear
    service floor ahead of rear tire storage & balancing benches.
  * Measured against the Borg 220 (1.98 x 5.90 m collision, 2.73 m mirrors, 6.27 m visible,
    1.90 m tall, +/-2.25 m exit probes):
    - Three open 4.20 x 3.60 m front drive-in bays (-1.70, +4.10, +9.90) on 5.80 m centers,
      plus an open 4.20 x 3.60 m rear drive-through exit on Bay 2 (+4.10, -Z).
    - Outboard 2-post hydraulic lifts spaced 4.80 m clear (+/-2.40 m > +/-2.25 m exit probes) in
      all three bays with clear 16.5 m working depth.
  * Walkable West customer showroom: open 2.00 x 2.40 m front double doors (-8.90), tire display
    racks, L-shaped counter, waiting chairs, viewing window into Bay 1, open 1.50 x 2.30 m passage
    to the shop floor, and open 1.40 x 2.25 m rear delivery door (-Z).

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cladding": "#e4e6e8",        # Crisp off-white ribbed metal service cladding
    "slate": "#2e4459",           # Deep steel-blue corner pavilion & trim
    "gold": "#d49b2a",            # Classic tire-centre amber-gold fascia stripe
    "sign_panel": "#f7f5ee",      # Blank tower & service bay sign panels
    "glass": "#223442",
    "mullion": "#38414a",
    "concrete": "#8e8d87",
    "shop_floor": "#777b80",      # Deep sealed workshop concrete floor
    "tile": "#d6dadf",            # Customer waiting & showroom tile floor
    "plaster": "#eceae4",
    "counter": "#3b4f66",
    "counter_top": "#e2dfd7",
    "tire": "#1e2022",            # Rubber tires on display & rear storage racks
    "rack": "#b5492c",            # Industrial orange-red tire racking & lifts
    "steel": "#6d757e",
    "chair": "#43586e",
    "door": "#39424a",
    "roof": "#46494c",
    "lamp_cool": "#eef5ff",
    "lamp_warm": "#fff1cc",
}

WX, WZ = 26.00, 20.00             # Exact 26.00 x 20.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -13.00 .. +13.00
N, S = -WZ / 2.0, WZ / 2.0        # -10.00 .. +10.00
SPLIT_X = -4.80                   # Divides West Customer Pavilion (-13..-4.8) from 3-Bay Shop (-4.8..+13)
OFFICE_Z = S - 1.40               # Sheltered 1.40 m recessed front entry vestibule (+8.60)
T = 0.28
FLOOR_Y = 0.04
TOWER_H = 6.20
SHOP_H = 5.40
CEIL_Y = 4.60


def _lift_pair(b, m, cx, cz, half_span=2.40):
    """Outboard 2-post lift (4.80 m clear between posts > +/-2.25 m Borg 220 exit probes)."""
    for sgn in (-1, 1):
        b.box((cx + sgn * half_span, FLOOR_Y + 1.85, cz), (0.26, 3.70, 0.30), m["rack"], solid=True)
        b.box((cx + sgn * (half_span - 0.15), FLOOR_Y + 0.22, cz), (0.34, 0.14, 0.70), m["steel"])
    b.box((cx, FLOOR_Y + 3.66, cz), (2.0 * half_span + 0.22, 0.16, 0.22), m["rack"])


def _tire_rack(b, m, cx, cz, length=3.80):
    """Double-deck steel tire rack stocked with dark rubber tires."""
    b.box((cx, FLOOR_Y + 0.90, cz), (length, 1.80, 0.72), m["rack"], solid=True)
    for ry in (0.48, 1.32):
        for k in range(-3, 4):
            b.box((cx + k * 0.48, FLOOR_Y + ry, cz + 0.04), (0.34, 0.62, 0.62), m["tire"])


def build():
    oc.reset()
    shiny = ("glass", "lamp_cool", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_tire_centre")
    b.first = m["cladding"]

    # --- 1. Concrete Foundation (-0.45 .. +0.04 m) & Zoned Floors ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((-8.90, FLOOR_Y + 0.012, (N + OFFICE_Z) / 2.0), (7.80, 0.024, OFFICE_Z - N - 0.40), m["tile"])
    b.box((4.10, FLOOR_Y + 0.012, 0.0), (17.40, 0.024, WZ - 0.56), m["shop_floor"])

    # --- 2. West Corner Customer Pavilion (x = -13.00 .. -4.80, height 6.20 m) ---
    # Recessed South Storefront Wall (z = +8.60) with OPEN 2.00 x 2.40 m double doors (-8.90)
    s_off_gaps = [
        (-11.40, 2.20, 0.45, 3.20),
        (-8.90, 2.00, FLOOR_Y, FLOOR_Y + 2.40),
        (-8.90, 2.00, FLOOR_Y + 2.52, 3.20),
        (-6.40, 2.20, 0.45, 3.20),
    ]
    b.wall("x", OFFICE_Z - T / 2.0, W + T, SPLIT_X, CEIL_Y, m["slate"], gaps=s_off_gaps, thick=T, bottom=FLOOR_Y)
    for wx in (-11.40, -6.40):
        b.box((wx, 1.825, OFFICE_Z - T / 2.0), (2.20, 2.75, 0.05), m["glass"])
        b.hit((wx, 1.825, OFFICE_Z - T / 2.0), (2.20, 2.75, 0.12))
    b.box((-8.90, 2.88, OFFICE_Z - T / 2.0), (2.00, 0.64, 0.05), m["glass"])
    b.hit((-8.90, 2.88, OFFICE_Z - T / 2.0), (2.00, 0.64, 0.12))
    for ds in (-1, 1):
        b.box((-8.90 + ds * 0.94, FLOOR_Y + 1.18, OFFICE_Z - T - 0.46), (0.06, 2.32, 0.88), m["door"])

    # Corner canopy pier (x = -12.70, z = +9.70) & Upper Pavilion Fascia flush to S = +10.00
    b.box((W + 0.30, (FLOOR_Y + CEIL_Y) / 2.0, S - 0.30), (0.60, CEIL_Y - FLOOR_Y, 0.60), m["slate"], solid=True)
    b.box((-8.90, (CEIL_Y + TOWER_H) / 2.0, S - 0.72), (8.20, TOWER_H - CEIL_Y, 1.44), m["slate"], solid=True)
    b.box((-8.90, CEIL_Y + 0.18, S + 0.03), (8.24, 0.26, 0.08), m["gold"])
    b.box((-8.90, CEIL_Y + 0.88, S + 0.04), (7.20, 0.90, 0.10), m["sign_panel"])
    b.box((-8.90, CEIL_Y - 0.04, S - 0.72), (3.00, 0.05, 0.45), m["lamp_warm"])

    # West Wall (x = -13.00): tall wrap-around showroom windows (+5.00, +1.00) + high rear stock window
    w_gaps = [(5.00, 3.00, 0.45, 3.20), (1.00, 3.00, 0.45, 3.20), (-5.50, 2.80, 2.20, 3.20)]
    b.wall("z", W + T / 2.0, N + T, OFFICE_Z, TOWER_H, m["slate"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for wz, ww, yb, yt in w_gaps:
        wh = yt - yb
        b.box((W + T / 2.0, yb + wh / 2.0, wz), (0.05, wh, ww), m["glass"])
        b.hit((W + T / 2.0, yb + wh / 2.0, wz), (0.12, wh, ww))
    # Upper West corner wall return above recessed porch (z = +8.60 .. +10.00, y = CEIL_Y .. TOWER_H)
    b.box((W + T / 2.0, (CEIL_Y + TOWER_H) / 2.0, (OFFICE_Z + S) / 2.0), (T, TOWER_H - CEIL_Y, S - OFFICE_Z), m["slate"], solid=True)

    # North Pavilion Rear Wall (-10.00, x = -13.00 .. -4.80): OPEN 1.40 x 2.25 m rear stock door (-8.90)
    b.wall("x", N + T / 2.0, W, SPLIT_X, TOWER_H, m["slate"],
           gaps=[(-8.90, 1.40, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y)
    b.box((-8.90 - 0.64, FLOOR_Y + 1.10, N + T + 0.50), (0.06, 2.18, 0.96), m["door"])
    # Pavilion Roof Deck & Coping
    b.box((-8.90, CEIL_Y + 0.16, (N + OFFICE_Z) / 2.0), (8.20 - T, 0.28, OFFICE_Z - N - T), m["roof"], solid=True)
    b.box((-8.90, TOWER_H + 0.07, S - 0.16), (8.26, 0.14, 0.36), m["cladding"])
    b.box((-8.90, TOWER_H + 0.07, N + 0.16), (8.26, 0.14, 0.36), m["cladding"])
    b.box((W + 0.16, TOWER_H + 0.07, 0.0), (0.36, 0.14, WZ - 0.66), m["cladding"])
    b.box((SPLIT_X - 0.16, TOWER_H + 0.07, 0.0), (0.36, 0.14, WZ - 0.66), m["cladding"])

    # --- 3. Deep 3-Bay Service Wing (x = -4.80 .. +13.00, height 5.40 m) ---
    # South Front Wall (z = +10.00): THREE OPEN 4.20 x 3.60 m service bays (-1.70, +4.10, +9.90)
    bay_xs = (-1.70, 4.10, 9.90)
    b.wall("x", S - T / 2.0, SPLIT_X, E, SHOP_H, m["cladding"],
           gaps=[(bx, 4.20, FLOOR_Y, FLOOR_Y + 3.60) for bx in bay_xs], thick=T, bottom=FLOOR_Y)
    for bx in bay_xs:
        b.box((bx, FLOOR_Y + 3.66, S + 0.03), (4.40, 0.14, 0.10), m["steel"])
        b.box((bx, FLOOR_Y + 3.42, S - T - 0.16), (4.20, 0.34, 0.26), m["door"])
    # Gold fascia stripe & BLANK `sign_panel` (14.50 x 0.85 m) over the 3 service bays!
    b.box((4.10, 4.02, S + 0.03), (17.74, 0.22, 0.08), m["gold"])
    b.box((4.10, 4.68, S + 0.04), (14.50, 0.85, 0.10), m["sign_panel"])

    # North Rear Wall (-10.00, x = -4.80 .. +13.00): OPEN 4.20 x 3.60 m rear drive-through exit on Bay 2 (+4.10)!
    b.wall("x", N + T / 2.0, SPLIT_X, E, SHOP_H, m["cladding"],
           gaps=[(4.10, 4.20, FLOOR_Y, FLOOR_Y + 3.60)], thick=T, bottom=FLOOR_Y)
    b.box((4.10, FLOOR_Y + 3.66, N - 0.03), (4.40, 0.14, 0.10), m["steel"])

    # East Service Wall (x = +13.00): high clerestory shop windows
    e_gaps = [(z, 3.60, 2.65, 3.75) for z in (4.50, -3.50)]
    b.wall("z", E - T / 2.0, N + T, S - T, SHOP_H, m["cladding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    for wz in (4.50, -3.50):
        b.box((E - T / 2.0, 3.20, wz), (0.05, 1.10, 3.60), m["glass"])
        b.hit((E - T / 2.0, 3.20, wz), (0.12, 1.10, 3.60))

    # Shop Roof Deck & Coping
    b.box((4.10, CEIL_Y + 0.16, 0.0), (E - SPLIT_X - T, 0.28, WZ - 2 * T), m["roof"], solid=True)
    b.box((4.10, SHOP_H + 0.07, S - 0.16), (E - SPLIT_X + 0.06, 0.14, 0.36), m["slate"])
    b.box((4.10, SHOP_H + 0.07, N + 0.16), (E - SPLIT_X + 0.06, 0.14, 0.36), m["slate"])
    b.box((E - 0.16, SHOP_H + 0.07, 0.0), (0.36, 0.14, WZ - 0.66), m["slate"])

    # Dividing Wall (x = -4.80, height TOWER_H so roof step is sealed):
    #   Viewing window (+4.20) from customer lounge into Bay 1 + OPEN 1.50 x 2.30 m passage door (-2.40)
    b.wall("z", SPLIT_X, N + T, S - T, TOWER_H, m["plaster"],
           gaps=[(4.20, 4.00, 1.05, 2.55), (-2.40, 1.50, FLOOR_Y, FLOOR_Y + 2.30)],
           thick=0.24, bottom=FLOOR_Y)
    b.box((SPLIT_X, 1.80, 4.20), (0.05, 1.50, 4.00), m["glass"])
    b.hit((SPLIT_X, 1.80, 4.20), (0.12, 1.50, 4.00))

    # --- 4. Customer Showroom Interior (x = -12.7 .. -4.9) ---
    # L-shaped service counter at z = -0.20 (leaving broad 8.5 m open waiting & display floor in front!)
    b.box((-7.60, FLOOR_Y + 0.52, -0.20), (4.60, 1.04, 0.80), m["counter"], solid=True)
    b.box((-7.60, FLOOR_Y + 1.07, -0.20), (4.72, 0.06, 0.92), m["counter_top"])
    # Tire displays along West window (-12.10) & customer waiting seats (-11.90)
    for tz in (5.80, 4.20):
        b.box((-12.10, FLOOR_Y + 0.42, tz), (0.72, 0.84, 1.15), m["tire"], solid=True)
    for cz in (2.20, 1.00):
        b.box((-11.95, FLOOR_Y + 0.42, cz), (0.76, 0.84, 0.78), m["chair"], solid=True)
    # Rear West tire stock racks behind counter (-6.50, leaving clear path to rear door at -8.90!)
    _tire_rack(b, m, -11.30, -6.20, 2.40)

    # --- 5. Deep 3-Bay Service Floor Interior (16.5 m Clear Depth Ahead of Rear Wall!) ---
    # Outboard 2-post lifts spaced 4.80 m clear in all 3 bays (z = +1.80, deep working zone!)
    for bx in bay_xs:
        _lift_pair(b, m, bx, 1.80, half_span=2.40)
    # Rear tire racking & wheel balancer benches tucked at N + 0.80 (-9.20) in Bays 1 & 3 (Bay 2 drive-through stays clear!)
    _tire_rack(b, m, -1.70, -9.15, 3.80)
    _tire_rack(b, m, 9.90, -9.15, 3.80)
    b.box((12.35, FLOOR_Y + 0.46, -2.50), (0.62, 0.92, 6.20), m["steel"], solid=True)

    # Ceiling lighting
    for lx in (-8.90, -1.70, 4.10, 9.90):
        for lz in (4.50, -3.50):
            b.box((lx, CEIL_Y - 0.06, lz), (2.60, 0.06, 0.45), m["lamp_cool"])

    notes = (
        "Midwest kit 3-bay regional tire & alignment centre (`kit_tire_centre`, exact 26.00 x 20.00 m "
        "Crossroads Main south footprint from `tools/plan_oxgate_crossroads.py`; West pavilion 6.20 m, "
        "service wing 5.40 m; no forecourt). Distinct from `kit_tire_shop`: steel-blue & crisp white "
        "cladding with gold fascia band, taller West corner customer pavilion with a 1.40 m recessed "
        "sheltered entry (open 2.00 x 2.40 m doors), twin blank `sign_panel` boards (7.20 x 0.90 m, "
        "14.50 x 0.85 m), and a deeper 16.5 m clear 3-bay service floor. Three open 4.20 x 3.60 m "
        "front bays (-1.70, +4.10, +9.90) on 5.80 m centers plus open 4.20 x 3.60 m rear drive-through "
        "exit on Bay 2, with outboard 2-post lifts spaced 4.80 m apart (verified clear of Borg 220 "
        "collision, mirrors and +/-2.25 m exit probes). Front faces +Z; zero on ground. Solid collider: "
        "`solid-colonly`."
    )
    record = oc.export("kit_tire_centre", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_tire_centre", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 2.7, 0.0)))


if __name__ == "__main__":
    build()
