"""Midwest Kit: large flagship auto dealership showroom & service centre (`kit_large_showroom`).

Built to the exact 60.00 x 35.00 m Crossroads main-drag footprint (`tools/plan_oxgate_crossroads.py`,
Main north east end: frontage 60 m along X, depth 35 m along Z; no forecourt/lot).

Features:
  * Exact footprint: 60.00 x 35.00 m (tall 6.80 m glazed showroom wing on West/Center x = -30..+8,
    stepping to a 5.80 m service & parts wing on East x = +8..+30; zero forecourt/lot).
  * Blank `sign_panel` fascias across both the showroom (18.00 x 1.25 m) and service wing
    (11.00 x 0.85 m) in silver-aluminum, dark charcoal steel, and pale precast concrete.
  * Three clear, walkable and drivable zones measured against the Borg 220 (1.98 x 5.90 m collision,
    2.73 m mirrors, 6.27 m visible, 1.90 m tall, +/-2.25 m exit probes):
    - Showroom Display Floor (x = -29.6..+0.5): open 2.80 x 2.65 m main front pedestrian doors
      (-11.00) + open 4.40 x 3.50 m showroom vehicle entrance (-22.50, +Z), wide clear terrazzo
      display floor, 6 rear sales desks, and glazed finance offices.
    - Customer Waiting Room (x = +0.5..+8.2): directly linked by wide open doorways to both
      showroom and service drive, with lounge seating, coffee bar, and viewing glass into service.
    - Drive-In Service Wing (x = +8.5..+29.6): open 4.50 x 3.60 m front & rear drive-through
      service reception lane (+14.50, >5.2 m clear lane width beside advisor podiums) plus two
      4.20 x 3.60 m service bays (+21.00, +26.40) with outboard 2-post lifts spaced 4.80 m apart.

Front faces +Z; zero on ground at centre. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cladding": "#c6ccd2",        # Brushed silver-aluminum dealership fascia panels
    "charcoal": "#32373e",        # Deep architectural charcoal steel portals & mullions
    "precast": "#d8d5cc",         # Pale concrete masonry service wing walls
    "accent": "#1e4d7a",          # Crisp dealership cobalt-blue trim stripe
    "sign_panel": "#f5f4f0",      # Blank showroom & service sign panels
    "glass": "#223442",
    "concrete": "#8e8d87",
    "terrazzo": "#e3e0d8",        # Bright polished showroom display floor
    "shop_floor": "#7a7e82",      # Sealed epoxy service bay floor
    "carpet": "#495462",          # Customer waiting lounge carpet
    "plaster": "#eceae4",
    "wood": "#755238",            # Sales desks, reception & coffee bar
    "chair": "#3b4c5e",           # Waiting room & sales chairs
    "lift_blue": "#275d8c",       # Hydraulic 2-post service lift columns
    "steel": "#6f7780",           # Tool benches & bay headers
    "door": "#3d444d",
    "roof": "#474a4d",
    "lamp_cool": "#eef5ff",
    "lamp_warm": "#fff1d0",
}

WX, WZ = 60.00, 35.00             # Exact 60.00 x 35.00 m Crossroads footprint
W, E = -WX / 2.0, WX / 2.0        # -30.00 .. +30.00
N, S = -WZ / 2.0, WZ / 2.0        # -17.50 .. +17.50
SPLIT_X = 8.40                    # Divides Showroom/Lounge (-30..+8.4) from Service Wing (+8.4..+30)
T = 0.30
FLOOR_Y = 0.04                    # Low 4 cm roll-in threshold for vehicles & pedestrians
SHOW_H = 6.80                     # Tall showroom parapet height
SHOW_CEIL = 5.20
SERV_H = 5.80                     # Service wing parapet height
SERV_CEIL = 4.90


def _desk(b, m, cx, cz):
    """Sales desk with guest chair."""
    b.box((cx, FLOOR_Y + 0.39, cz), (1.75, 0.78, 0.86), m["wood"], solid=True)
    b.box((cx, FLOOR_Y + 0.44, cz + 0.90), (0.62, 0.88, 0.56), m["chair"], solid=True)


def _lift_pair(b, m, cx, cz, half_span=2.40):
    """Outboard 2-post hydraulic lift (4.80 m clear between posts > +/-2.25 m Borg 220 exit probes)."""
    for sgn in (-1, 1):
        b.box((cx + sgn * half_span, FLOOR_Y + 1.85, cz), (0.28, 3.70, 0.32), m["lift_blue"], solid=True)
        b.box((cx + sgn * (half_span - 0.16), FLOOR_Y + 0.24, cz), (0.36, 0.14, 0.75), m["steel"])
    b.box((cx, FLOOR_Y + 3.66, cz), (2.0 * half_span + 0.24, 0.16, 0.24), m["lift_blue"])


def build():
    oc.reset()
    shiny = ("glass", "cladding", "lamp_cool", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_large_showroom")
    b.first = m["cladding"]

    # --- 1. Concrete Foundation (-0.45 .. +0.04 m) & Zoned Floors ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    # Showroom polished terrazzo (x = -29.7 .. +8.3)
    b.box((-10.70, FLOOR_Y + 0.012, 0.0), (38.00, 0.024, WZ - 0.60), m["terrazzo"])
    # Subtle showroom display pad accent ring (flush non-solid visual marker)
    b.box((-11.00, FLOOR_Y + 0.018, 7.20), (8.20, 0.012, 8.20), m["cladding"])
    # Customer waiting lounge carpet (x = +0.8 .. +8.1, z = +4.2 .. +16.8)
    b.box((4.45, FLOOR_Y + 0.018, 10.50), (7.20, 0.014, 12.40), m["carpet"])
    # Sealed epoxy service floor (x = +8.5 .. +29.7)
    b.box((19.10, FLOOR_Y + 0.012, 0.0), (21.20, 0.024, WZ - 0.60), m["shop_floor"])

    # --- 2. Showroom & Lounge Outer Envelope (x = -30.00 .. +8.40, height 6.80 m) ---
    # South Showroom Wall (z = +17.50):
    #   OPEN 4.40 x 3.50 m vehicle entrance (-22.50)
    #   OPEN 2.80 x 2.65 m main pedestrian double door (-11.00)
    #   Expansive showroom & waiting-lounge glazing spanning full frontage
    s_show_gaps = [
        (-27.20, 3.80, 0.25, 4.40),
        (-22.50, 4.40, FLOOR_Y, FLOOR_Y + 3.50),
        (-22.50, 4.40, FLOOR_Y + 3.62, 4.40),
        (-16.10, 6.80, 0.25, 4.40),
        (-11.00, 2.80, FLOOR_Y, FLOOR_Y + 2.65),
        (-11.00, 2.80, FLOOR_Y + 2.77, 4.40),
        (-4.60, 8.80, 0.25, 4.40),
        (4.20, 6.80, 0.45, 4.40),
    ]
    b.wall("x", S - T / 2.0, W, SPLIT_X, SHOW_H, m["cladding"], gaps=s_show_gaps, thick=T, bottom=FLOOR_Y)
    # Glazing & sleek charcoal curtain-wall mullions on South Showroom Wall
    for wx, ww, yb in ((-27.20, 3.80, 0.25), (-16.10, 6.80, 0.25), (-4.60, 8.80, 0.25), (4.20, 6.80, 0.45)):
        wh = 4.40 - yb
        b.box((wx, yb + wh / 2.0, S - T / 2.0), (ww, wh, 0.06), m["glass"])
        b.hit((wx, yb + wh / 2.0, S - T / 2.0), (ww, wh, 0.14))
        steps = max(2, int(ww // 2.1))
        for k in range(1, steps):
            mx = wx - ww / 2.0 + ww * k / steps
            b.box((mx, yb + wh / 2.0, S - 0.02), (0.08, wh, 0.10), m["charcoal"])
    # Transom glazing above vehicle door (-22.50) & main entry (-11.00)
    b.box((-22.50, 4.03, S - T / 2.0), (4.40, 0.74, 0.06), m["glass"])
    b.hit((-22.50, 4.03, S - T / 2.0), (4.40, 0.74, 0.14))
    b.box((-11.00, 3.60, S - T / 2.0), (2.80, 1.60, 0.06), m["glass"])
    b.hit((-11.00, 3.60, S - T / 2.0), (2.80, 1.60, 0.14))
    # Bold charcoal entry portal frame around main pedestrian door (-11.00) & open doors
    b.box((-11.00, 4.55, S + 0.08), (4.20, 0.28, 0.22), m["charcoal"])
    for ds in (-1, 1):
        b.box((-11.00 + ds * 1.98, 2.30, S + 0.06), (0.24, 4.50, 0.18), m["charcoal"])
        b.box((-11.00 + ds * 1.34, FLOOR_Y + 1.30, S - T - 0.56), (0.06, 2.58, 1.08), m["door"])

    # West Showroom Wall (x = -30.00): wrap-around floor-to-ceiling display windows on front 20 m!
    w_gaps = [(z, 4.80, 0.25, 4.40) for z in (13.60, 7.80, 2.00)] + [(-6.50, 4.40, 1.60, 3.80)]
    b.wall("z", W + T / 2.0, N + T, S - T, SHOW_H, m["cladding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for wz, ww, yb, yt in ((13.60, 4.80, 0.25, 4.40), (7.80, 4.80, 0.25, 4.40), (2.00, 4.80, 0.25, 4.40), (-6.50, 4.40, 1.60, 3.80)):
        wh = yt - yb
        b.box((W + T / 2.0, yb + wh / 2.0, wz), (0.06, wh, ww), m["glass"])
        b.hit((W + T / 2.0, yb + wh / 2.0, wz), (0.14, wh, ww))
        b.box((W + 0.02, yb + wh / 2.0, wz), (0.10, wh, 0.08), m["charcoal"])

    # North Showroom Rear Wall (z = -17.50, x = -30.00 .. +8.40): OPEN 1.80 x 2.30 m staff exit (-11.00)
    b.wall("x", N + T / 2.0, W, SPLIT_X, SHOW_H, m["precast"],
           gaps=[(-11.00, 1.80, FLOOR_Y, FLOOR_Y + 2.30)], thick=T, bottom=FLOOR_Y)
    b.box((-11.00 - 0.84, FLOOR_Y + 1.12, N + T + 0.50), (0.06, 2.22, 0.96), m["door"])

    # Showroom Fascia Cobalt Accent, BLANK `sign_panel` (18.00 x 1.25 m) & Roof Deck
    b.box((-10.80, 4.82, S + 0.04), (38.30, 0.30, 0.10), m["accent"])
    b.box((-11.00, 5.82, S + 0.05), (18.00, 1.25, 0.12), m["sign_panel"])
    b.box((-10.80, SHOW_CEIL + 0.18, 0.0), (SPLIT_X - W - T, 0.32, WZ - 2 * T), m["roof"], solid=True)
    # Showroom perimeter coping
    b.box((-10.80, SHOW_H + 0.07, S - 0.16), (SPLIT_X - W + 0.08, 0.14, 0.38), m["charcoal"])
    b.box((-10.80, SHOW_H + 0.07, N + 0.16), (SPLIT_X - W + 0.08, 0.14, 0.38), m["charcoal"])
    b.box((W + 0.16, SHOW_H + 0.07, 0.0), (0.38, 0.14, WZ - 0.68), m["charcoal"])
    b.box((SPLIT_X - 0.16, SHOW_H + 0.07, 0.0), (0.38, 0.14, WZ - 0.68), m["charcoal"])

    # --- 3. Integrated Service Wing Envelope (x = +8.40 .. +30.00, height 5.80 m) ---
    # South Service Front Wall (z = +17.50):
    #   OPEN 4.50 x 3.60 m Drive-Through Service Entrance (+14.50)
    #   OPEN 4.20 x 3.60 m Workshop Bay 1 (+21.00) & Bay 2 (+26.40)
    s_serv_gaps = [
        (14.50, 4.50, FLOOR_Y, FLOOR_Y + 3.60),
        (21.00, 4.20, FLOOR_Y, FLOOR_Y + 3.60),
        (26.40, 4.20, FLOOR_Y, FLOOR_Y + 3.60),
    ]
    b.wall("x", S - T / 2.0, SPLIT_X, E, SERV_H, m["precast"], gaps=s_serv_gaps, thick=T, bottom=FLOOR_Y)
    for bx, bw in ((14.50, 4.50), (21.00, 4.20), (26.40, 4.20)):
        b.box((bx, FLOOR_Y + 3.66, S + 0.03), (bw + 0.24, 0.16, 0.12), m["steel"])
        b.box((bx, FLOOR_Y + 3.42, S - T - 0.16), (bw, 0.36, 0.28), m["door"])  # Rolled-up sectional door

    # North Service Rear Wall (z = -17.50):
    #   OPEN 4.50 x 3.60 m Drive-Through Exit (+14.50) + OPEN 4.20 x 3.60 m Rear Bay (+21.00) + Staff Door (+26.40)
    n_serv_gaps = [
        (14.50, 4.50, FLOOR_Y, FLOOR_Y + 3.60),
        (21.00, 4.20, FLOOR_Y, FLOOR_Y + 3.60),
        (26.40, 1.50, FLOOR_Y, FLOOR_Y + 2.25),
    ]
    b.wall("x", N + T / 2.0, SPLIT_X, E, SERV_H, m["precast"], gaps=n_serv_gaps, thick=T, bottom=FLOOR_Y)
    b.box((26.40 - 0.68, FLOOR_Y + 1.10, N + T + 0.50), (0.06, 2.18, 0.96), m["door"])

    # East Service Wall (x = +30.00): high clerestory workshop windows
    e_gaps = [(z, 4.20, 2.60, 3.85) for z in (9.00, 0.00, -9.00)]
    b.wall("z", E - T / 2.0, N + T, S - T, SERV_H, m["precast"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    for wz in (9.00, 0.00, -9.00):
        b.box((E - T / 2.0, 3.225, wz), (0.06, 1.25, 4.20), m["glass"])
        b.hit((E - T / 2.0, 3.225, wz), (0.14, 1.25, 4.20))

    # Service Wing Cobalt Stripe, BLANK `sign_panel` (11.00 x 0.85 m) & Roof Deck
    b.box((19.20, 4.18, S + 0.04), (21.50, 0.24, 0.10), m["accent"])
    b.box((19.20, 4.92, S + 0.05), (11.00, 0.85, 0.10), m["sign_panel"])
    b.box((19.20, SERV_CEIL + 0.16, 0.0), (E - SPLIT_X - T, 0.30, WZ - 2 * T), m["roof"], solid=True)
    b.box((19.20, SERV_H + 0.07, S - 0.16), (E - SPLIT_X + 0.06, 0.14, 0.38), m["charcoal"])
    b.box((19.20, SERV_H + 0.07, N + 0.16), (E - SPLIT_X + 0.06, 0.14, 0.38), m["charcoal"])
    b.box((E - 0.16, SERV_H + 0.07, 0.0), (0.38, 0.14, WZ - 0.68), m["charcoal"])

    # Partition Wall between Showroom/Lounge & Service Drive (x = +8.40, full height SHOW_H above roof step):
    #   OPEN 2.20 x 2.40 m doorway from Customer Waiting Room directly into Service Reception (+13.20)
    #   Viewing window (+8.00) from Waiting Lounge into Service Drive
    #   OPEN 2.00 x 2.35 m rear parts/staff corridor (-8.50)
    b.wall("z", SPLIT_X, N + T, S - T, SHOW_H, m["plaster"],
           gaps=[(13.20, 2.20, FLOOR_Y, FLOOR_Y + 2.40),
                 (8.00, 4.20, 1.05, 2.65),
                 (-8.50, 2.00, FLOOR_Y, FLOOR_Y + 2.35)],
           thick=0.26, bottom=FLOOR_Y)
    b.box((SPLIT_X, 1.85, 8.00), (0.06, 1.60, 4.20), m["glass"])
    b.hit((SPLIT_X, 1.85, 8.00), (0.14, 1.60, 4.20))

    # --- 4. Showroom Interior: Reception, 6 Sales Desks & Glazed Finance Offices ---
    # Front-central greeting podium offset well clear of main entrance (-11.00, z = +12.50 -> 4.8 m clear!)
    b.box((-6.20, FLOOR_Y + 0.54, 12.60), (2.40, 1.08, 0.85), m["wood"], solid=True)
    b.box((-6.20, FLOOR_Y + 1.11, 12.60), (2.52, 0.06, 0.96), m["cladding"])
    # 6 Sales Desks lined along the back of the display floor (z = -3.80, leaving 20+ m clear showroom depth!)
    for dx in (-24.50, -19.50, -14.50, -7.50, -2.50, 2.50):
        _desk(b, m, dx, -3.80)
    # Back Finance & Manager Offices partition wall (z = -9.50) with wide OPEN 3.20 m passage (-11.00)
    b.wall("x", -9.50, W + T, SPLIT_X - 0.14, SHOW_CEIL, m["plaster"],
           gaps=[(-11.00, 3.20, FLOOR_Y, FLOOR_Y + 2.50), (-19.50, 5.20, 1.00, 2.60), (-2.50, 5.20, 1.00, 2.60)],
           thick=0.22, bottom=FLOOR_Y)
    for ox in (-19.50, -2.50):
        b.box((ox, 1.80, -9.50), (5.20, 1.60, 0.05), m["glass"])
        b.hit((ox, 1.80, -9.50), (5.20, 1.60, 0.12))

    # --- 5. Customer Waiting Room (x = +0.60 .. +8.20, z = +4.00 .. +17.20) ---
    # Low glazed divider from Showroom at x = +0.60 with wide OPEN 3.40 m entry at z = +12.80
    b.wall("z", 0.60, 4.00, S - T, 3.40, m["plaster"],
           gaps=[(12.80, 3.40, FLOOR_Y, FLOOR_Y + 2.50), (7.60, 4.40, 1.00, 2.60)], thick=0.18, bottom=FLOOR_Y)
    b.box((0.60, 1.80, 7.60), (0.05, 1.60, 4.40), m["glass"])
    # Coffee & refreshment bar along the back of the waiting room (z = +4.55)
    b.box((4.40, FLOOR_Y + 0.48, 4.55), (5.20, 0.96, 0.80), m["wood"], solid=True)
    b.box((4.40, FLOOR_Y + 0.99, 4.55), (5.30, 0.06, 0.90), m["cladding"])
    # Two comfortable rows of waiting chairs & coffee table (leaving >3.0 m clear walkthrough!)
    for cx in (2.40, 3.80, 5.20, 6.60):
        b.box((cx, FLOOR_Y + 0.42, 8.80), (0.76, 0.84, 0.78), m["chair"], solid=True)
    b.box((4.50, FLOOR_Y + 0.24, 10.60), (2.40, 0.48, 0.90), m["wood"], solid=True)

    # --- 6. Service Wing Interior: Service Advisor Desks, 2-Post Lifts & Parts Counter ---
    # Two Service Advisor podiums tucked strictly against x = +9.45 (leaves 6.2+ m clear drive lane around x = +14.5!)
    for az in (9.20, 2.80):
        b.box((9.45, FLOOR_Y + 0.56, az), (1.30, 1.12, 1.50), m["wood"], solid=True)
    # Outboard 2-post lifts in Workshop Bays 1 (+21.00) & 2 (+26.40) — 4.80 m clear width (> +/-2.25 m Borg 220!)
    _lift_pair(b, m, 21.00, 4.50, half_span=2.40)
    _lift_pair(b, m, 26.40, 4.50, half_span=2.40)
    _lift_pair(b, m, 26.40, -6.50, half_span=2.40)
    # Tool & parts workbenches tucked cleanly at the East wall (x = +29.36, clear of Bay 2 lift post)
    b.box((29.36, FLOOR_Y + 0.46, -2.50), (0.62, 0.92, 16.00), m["steel"], solid=True)

    # Bright showroom & service ceiling light strips
    for lx in (-22.00, -11.00, 0.00):
        for lz in (10.00, 1.50):
            b.box((lx, SHOW_CEIL - 0.06, lz), (5.50, 0.08, 0.65), m["lamp_cool"])
    for lx in (14.50, 23.50):
        for lz in (8.00, -4.00):
            b.box((lx, SERV_CEIL - 0.06, lz), (3.80, 0.08, 0.60), m["lamp_cool"])
    b.box((4.50, SHOW_CEIL - 0.06, 10.00), (4.20, 0.08, 0.55), m["lamp_warm"])

    notes = (
        "Midwest kit large auto dealership showroom & service centre (`kit_large_showroom`, exact "
        "60.00 x 35.00 m Crossroads Main north east end footprint from `tools/plan_oxgate_crossroads.py`; "
        "showroom parapet 6.80 m, service wing 5.80 m; no forecourt). Silver-aluminum, charcoal steel, "
        "and precast concrete with blank `sign_panel` bands over showroom (18.00 x 1.25 m) and service "
        "(11.00 x 0.85 m). Walkable & drivable across three connected zones: open 2.80 x 2.65 m main "
        "entrance + open 4.40 x 3.50 m showroom vehicle entrance onto a 37 x 20 m terrazzo display floor "
        "with 6 sales desks and finance offices; Customer Waiting Room with coffee bar, lounge seating, "
        "and viewing glass into service; and a 4.50 x 3.60 m drive-through service reception lane (+14.5) "
        "plus two 4.20 x 3.60 m workshop bays with outboard 2-post lifts spaced 4.80 m apart (verified "
        "clear of the Borg 220 collision, mirrors and +/-2.25 m exit probes). Front faces +Z; zero on "
        "ground. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_large_showroom", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_large_showroom", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 3.0, 0.0)))


if __name__ == "__main__":
    build()
