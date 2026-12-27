"""The painted Oxgate Beepis Cereal Works finished-goods warehouse: today's `oxgate_beepis_warehouse`
(123.4 x 141.0 x 12.5 m footprint) drawn the painted way on `oc_trade`.

L-shaped brick-dado and pale ribbed-steel industrial warehouse hall with twelve lorry loading-dock doors, rubber
bumpers, twenty-four yellow truck-court safety bollards and a continuous cantilevered steel canopy along the West (-X)
truck-court wall, twelve rooftop ventilators, blank cream fascia boards on West and South, and the cut-out two-storey
brick dispatch office at the SW corner (-X/+Z) with ribbon windows that light at night and a walkable ground-floor
dispatch lobby (`inside`) with counter, shipping map and open South and West doorways.

Run with:  python3 art/build.py oxgate_beepis_warehouse_painted
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

BRICK, BRICK_DARK, MORTAR = "#8c4a3c", "#6a362c", "#986457"
CLAD, CLAD_RIB, CONCRETE, ROOF = "#b8b4aa", "#979389", "#9a978e", "#42464b"
STEEL, STEEL_DARK, DOOR, BUMPER = "#454c54", "#2d3238", "#d4d0c5", "#1f2124"
YELLOW, PANEL, FLOOR, COUNTER = "#cfa12d", "#efeae0", "#8d8980", "#694a30"

WX, WZ = 121.6, 139.2
W, E = -WX / 2.0, WX / 2.0      # -60.80 .. +60.80
N, S = -WZ / 2.0, WZ / 2.0      # -69.60 .. +69.60
H_WALL = 10.20
H_TOP = 10.78

OX0, OX1 = W, W + 18.0          # -60.80 .. -42.80
OZ0, OZ1 = S - 18.0, S          # +51.60 .. +69.60
OCX, OCZ = (OX0 + OX1) / 2.0, (OZ0 + OZ1) / 2.0
OT = 0.34
FY = 0.08
HX0 = W + 2.20                  # -58.60

SOUTH_HOLES = [(OCX - 4.0, 2.00, 0.0, FY + 2.40)]
WEST_HOLES = [(OCZ - 3.5, 1.60, 0.0, FY + 2.40)]


def brick_fill(r, col, y0, y1):
    sub = r.box(0, y0, r.mw, y1)
    r.fill(col, sub)
    for k in range(int(r.mh / 0.18) + 1):
        yk = k * 0.18
        if y0 < yk < y1:
            r.shade(r.box(0, yk, r.mw, yk + 0.022) * sub, MORTAR, 0.32)
    r.mottle(2.0, 1.2, 0.06)


def paint_hall_strip(r, with_docks):
    """Main warehouse wall strip:
    - If `with_docks` is False: 16.0 m x 10.78 m plain hall bay (1.2 m concrete plinth, 3.0 m brick dado,
      6.0 m pale ribbed steel cladding, 0.58 m dark steel parapet coping, structural rib at u = 0/16).
    - If `with_docks` is True: 27.0 m x 10.78 m truck-dock strip carrying 3 lorry dock doors at u = 4.5, 13.5, 22.5."""
    # Concrete base (0.0 .. 1.20), brick dado (1.20 .. 4.20), ribbed steel cladding (4.20 .. 10.20), steel coping (10.20 .. 10.78)
    r.fill(CLAD)
    rib_step = 1.60 if not with_docks else 1.50
    for k in range(int(r.mw / rib_step)):
        ux = k * rib_step
        r.shade(r.box(ux, 4.20, ux + 0.16, H_WALL), CLAD_RIB, 0.18)
        r.light(r.box(ux + 0.16, 4.20, ux + 0.30, H_WALL), "#d2cec4", 0.10)
    r.mottle(3.2, 2.0, 0.05, warm=False)

    brick_fill(r, BRICK, 1.20, 4.20)
    r.fill("#c5bfb2", r.box(0, 4.14, r.mw, 4.26))
    r.shade(r.box(0, 3.98, r.mw, 4.14), "#3a221b", 0.42)

    r.fill(CONCRETE, r.box(0, 0.0, r.mw, 1.20))
    for jx in np.arange(4.0, r.mw, 4.5):
        r.shade(r.box(jx - 0.025, 0, jx + 0.025, 1.20), "#5b5850", 0.55)

    r.fill(STEEL, r.box(0, H_WALL, r.mw, H_TOP))
    r.shade(r.box(0, H_WALL - 0.20, r.mw, H_WALL), "#383a3d", 0.40)

    if not with_docks:
        # Structural cladding pilasters at u = 0..0.36 and 15.64..16.0
        for px0, px1 in ((0.0, 0.36), (15.64, 16.0)):
            r.fill(CLAD_RIB, r.box(px0, 1.20, px1, H_WALL))
        r.shade(r.box(15.50, 1.20, 15.64, H_WALL), "#5c5952", 0.35)
    else:
        # Continuous canopy shadow line at y = 5.00 + 3 overhead roll-up lorry dock doors at u = 4.5, 13.5, 22.5
        r.shade(r.box(0, 4.55, r.mw, 5.15), "#1d2024", 0.52)
        for idx, du in enumerate((4.5, 13.5, 22.5)):
            # Black rubber weather-seal cushion frame & pale roll-up sectional truck door (3.10 x 3.50 m, y = 1.20..4.70)
            r.fill(BUMPER, r.box(du - 1.72, 1.20, du + 1.72, 4.82))
            r.fill(DOOR, r.box(du - 1.54, 1.20, du + 1.54, 4.70))
            for sy in np.arange(1.62, 4.66, 0.44):
                r.shade(r.box(du - 1.52, sy - 0.025, du + 1.52, sy + 0.01), "#78756d", 0.58)
                r.light(r.box(du - 1.52, sy + 0.01, du + 1.52, sy + 0.04), "#f0ece2", 0.30)
            # Vision lites & yellow dock bay guide stripes
            for vx in (du - 0.85, du + 0.35):
                op.pane(r, vx, 2.60, vx + 0.50, 2.90, lights=False)
            if idx == 1:
                # Subtle lived-in detail: scuff mark on middle door's bottom panel
                r.shade(r.oval(du + 0.2, 1.55, 0.9, 0.32, 0.7), "#3a3835", 0.40)

    r.shade((1 - op.ramp(r.Y, 0.0, 2.0)) * (0.4 + 0.6 * r.noise(1.6, 0.8)), "#3a3128", 0.45)
    for dx in np.arange(2.5, r.mw - 1.0, 6.2):
        r.drip(dx, H_TOP - 0.12, float(r.rng.uniform(0.9, 2.6)), 0.20, "#504a42", 0.26)
    r.mottle(0.18, 0.18, 0.02, warm=False)


def paint_office_wall(r, is_south):
    """18.0 m x 8.68 m two-storey SW brick dispatch office exterior wall.
    South (+Z): u = x - OX0. Door center OCX - 4.0 -> u = 5.0 (w=2.0, h=2.48); lower window u = 11.5 (w=5.4, y=1.0..2.8).
    West (-X): u = z - OZ0. Door center OCZ - 3.5 -> u = 5.5 (w=1.6, h=2.48); lower window u = 12.0 (w=4.6, y=1.0..2.8)."""
    brick_fill(r, BRICK, 0.0, 3.80)
    brick_fill(r, BRICK_DARK, 3.80, 8.44)
    r.fill(CONCRETE, r.box(0, 0.0, 18.0, 0.22))
    r.fill(CONCRETE, r.box(0, 3.72, 18.0, 3.92))
    r.fill(CONCRETE, r.box(0, 8.40, 18.0, 8.68))

    # Upper 2nd-storey ribbon window (14.4 m wide, u = 1.8 .. 16.2, y = 5.35 .. 7.05)
    r.fill(CONCRETE, r.box(1.68, 5.18, 16.32, 5.35))
    ot.glazing(r, 1.80, 5.35, 16.20, 7.05, panes=8, frame=STEEL_DARK, lit=True)

    # Ground-floor doorway backup (for far model) + wide dispatch office window
    if is_south:
        du, dw, wu, ww = 5.0, 2.00, 11.5, 5.40
    else:
        du, dw, wu, ww = 5.5, 1.60, 12.0, 4.60
    r.fill(STEEL_DARK, r.box(du - dw / 2 - 0.12, 0.0, du + dw / 2 + 0.12, 2.58))
    r.fill("#28343c", r.box(du - dw / 2, 0.08, du + dw / 2, 2.48))
    r.fill(CONCRETE, r.box(wu - ww / 2 - 0.12, 0.84, wu + ww / 2 + 0.12, 1.00))
    ot.glazing(r, wu - ww / 2, 1.00, wu + ww / 2, 2.80, panes=4, frame=STEEL_DARK, lit=True)

    r.shade((1 - op.ramp(r.Y, 0.0, 1.5)) * (0.4 + 0.6 * r.noise(1.2, 0.8)), "#36271f", 0.45)
    for dx in (3.2, 9.4, 15.1):
        r.drip(dx, 8.40, 1.6, 0.20, "#3e322a", 0.30)


def paint(s, st):
    p = {}
    p["hall_strip"] = r = ot.strip(s, "warehouse clad wall", 16.0, H_TOP, px=54)
    paint_hall_strip(r, with_docks=False)
    p["dock_strip"] = r = ot.strip(s, "west lorry dock wall", 27.0, H_TOP, px=34)
    paint_hall_strip(r, with_docks=True)

    p["off_south"] = r = ot.block(s, "office south wall", 18.0, 8.68, px=26)
    paint_office_wall(r, is_south=True)
    p["off_west"] = r = ot.block(s, "office west wall", 18.0, 8.68, px=26)
    paint_office_wall(r, is_south=False)

    # Blank cream industrial sign panel (26.0 x 2.20 m): zero words
    p["sign"] = r = ot.block(s, "blank sign panel", 26.0, 2.20, px=18)
    r.fill(PANEL)
    r.mottle(2.2, 0.5, 0.07)
    r.fill(STEEL_DARK, r.box(0, 0, 26.0, 0.11) + r.box(0, 2.09, 26.0, 2.20)
           + r.box(0, 0, 0.12, 2.20) + r.box(25.88, 0, 26.0, 2.20))
    r.raised(0.24, 0.20, 25.76, 2.00, 0.05, sunk=True)
    for bx in (0.55, 8.8, 17.2, 25.45):
        for by in (0.32, 1.88):
            r.fill(STEEL, r.oval(bx, by, 0.06, 0.06))
            r.drip(bx, by - 0.06, 0.28, 0.06, op.RUST, 0.35)

    p["apron"] = r = ot.strip(s, "dock concrete apron", 18.0, 1.20, px=48)
    r.fill(CONCRETE)
    r.mottle(1.5, 0.4, 0.12, warm=False)
    r.fill(YELLOW, r.box(0, 1.06, 18.0, 1.20), 0.78)
    for bx in (2.78, 6.22, 11.78, 15.22):
        r.fill(BUMPER, r.box(bx - 0.14, 0.62, bx + 0.14, 1.12))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#3b352d", 0.50)

    # Walkable dispatch office lobby interior pieces
    p["in_wall"] = r = ot.block(s, "dispatch lobby wall", 17.32, 3.72, px=24)
    r.fill("#e5dfd0")
    r.mottle(1.6, 1.0, 0.05)
    r.fill("#5f6e68", r.box(0, 0, 17.32, 1.05))
    r.fill("#3c4844", r.box(0, 1.05, 17.32, 1.12))
    # Regional freight route map, clipboards & wall clock (no words)
    r.fill("#3a2b1e", r.box(2.40, 1.45, 5.60, 2.95))
    r.fill("#f3ede0", r.box(2.50, 1.55, 5.50, 2.85))
    for k, col in enumerate(("#2d5e8c", "#a33a2c", "#3c7a4c", "#c8922b")):
        r.fill(col, r.line(2.65, 1.72 + 0.24 * k, 5.35, 2.68 - 0.18 * k, 0.04))
    for cx in (7.2, 8.0, 8.8):
        r.fill("#8c653e", r.box(cx, 1.65, cx + 0.52, 2.35))
        r.fill("#f6f2e8", r.box(cx + 0.05, 1.70, cx + 0.47, 2.26))
    r.fill(STEEL_DARK, r.oval(12.5, 2.75, 0.34, 0.34))
    r.fill("#f5f1e6", r.oval(12.5, 2.75, 0.28, 0.28))
    r.fill("#1e2022", r.line(12.5, 2.75, 12.5, 2.95, 0.03))
    r.fill("#1e2022", r.line(12.5, 2.75, 12.66, 2.68, 0.03))
    ot.foot(r, 0.28)
    ot.under(r, 0.45, 0.45)

    p["in_south"] = r = ot.block(s, "dispatch inside south", 17.32, 3.72, px=24)
    r.fill("#e5dfd0")
    r.mottle(1.6, 1.0, 0.05)
    r.fill("#5f6e68", r.box(0, 0, 17.32, 1.05))
    # Seen from North looking South: left is East (OX1-OT), right is West (OX0+OT). Window center OCX+2.5 -> u = (OX1-OT) - (OCX+2.5) = 6.16
    ot.glazing(r, 6.16 - 2.70, 0.92, 6.16 + 2.70, 2.72, panes=4, frame=STEEL_DARK, day=True)
    ot.foot(r, 0.28)
    ot.under(r, 0.45, 0.45)

    p["in_west"] = r = ot.block(s, "dispatch inside west", 17.32, 3.72, px=24)
    r.fill("#e5dfd0")
    r.mottle(1.6, 1.0, 0.05)
    r.fill("#5f6e68", r.box(0, 0, 17.32, 1.05))
    # Seen from East looking West: left is South (OZ1-OT), right is North (OZ0+OT)?
    # Check oc_trade.face("east", c, d, ...): TURNED includes "east", so u = A1 - a1 = d - z!
    # Window center OCZ+3.0 (+63.60), d = 69.26 -> u = 69.26 - 63.60 = 5.66
    ot.glazing(r, 5.66 - 2.30, 0.92, 5.66 + 2.30, 2.72, panes=4, frame=STEEL_DARK, day=True)
    ot.foot(r, 0.28)
    ot.under(r, 0.45, 0.45)

    p["floor"] = r = ot.block(s, "dispatch floor", 17.32, 17.32, px=12)
    r.fill(FLOOR)
    r.mottle(2.2, 2.2, 0.07, warm=False)
    for i in range(20):
        for j in range(20):
            if (i + j) % 2:
                r.shade(r.box(i * 0.866, j * 0.866, (i + 1) * 0.866, (j + 1) * 0.866), "#6d6960", 0.30)

    p["ceil"] = r = ot.block(s, "dispatch ceiling", 17.32, 17.32, px=8)
    r.fill("#ded9cb")
    for ix in range(3):
        for iz in range(3):
            cx, cy = 3.2 + ix * 5.4, 3.2 + iz * 5.4
            r.light(r.oval(cx, cy, 2.0, 1.4, 0.9), "#fff2cf", 0.55)
            r.fill("#fff9e6", r.box(cx - 1.1, cy - 0.28, cx + 1.1, cy + 0.28))

    p["counter"] = r = ot.block(s, "dispatch counter", 7.0, 1.10, px=28)
    r.fill(COUNTER)
    r.mottle(0.9, 0.3, 0.10)
    for k in range(7):
        r.raised(0.12 + k * 0.98, 0.12, 0.98 + k * 0.98, 0.94, 0.04, sunk=True)
    r.fill("#d5cfc2", r.box(0, 0.98, 7.0, 1.10))

    p["roof"] = r = ot.block(s, "warehouse tar roof", 32.0, 32.0, px=5)
    r.fill(ROOF)
    r.mottle(4.0, 4.0, 0.14, warm=False)

    p["steel_m"] = ot.flat(s, "medium steel", STEEL, 0.10)
    p["steel_d"] = ot.flat(s, "dark steel", STEEL_DARK, 0.10)
    p["yellow"] = ot.flat(s, "safety bollard yellow", YELLOW, 0.10)
    p["conc_f"] = ot.flat(s, "plain concrete", CONCRETE, 0.12)
    p["counter_top"] = ot.flat(s, "counter laminate", "#d5cfc2", 0.08)
    return p


def outside(t, p, far):
    # 1. L-shaped Main Finished-Goods Warehouse Hall (cutting SW Dispatch Office OX0..OX1, OZ0..OZ1 out cleanly)
    # East wall (+X = E, z = N..S), North wall (-Z = N, x = HX0..E), South hall wall (+Z = S, x = OX1..E)
    t.face("east", N, S, 0.0, H_TOP, E, p["hall_strip"])
    t.face("north", HX0, E, 0.0, H_TOP, N, p["hall_strip"])
    t.face("south", OX1, E, 0.0, H_TOP, S, p["hall_strip"])
    # West truck-court wall (-X = HX0, z = N..OZ0): split at -64.5 and +43.5 so 12 doors sit at -60, -51, ..., +39
    t.face("west", N, -64.5, 0.0, H_TOP, HX0, p["hall_strip"])
    t.face("west", -64.5, 43.5, 0.0, H_TOP, HX0, p["dock_strip"], A0=-64.5)
    t.face("west", 43.5, OZ0, 0.0, H_TOP, HX0, p["hall_strip"])
    # Step-above-office L-recess walls (y = 8.68 .. H_TOP along z = OZ0 for x = HX0..OX1, and x = OX1 for z = OZ0..S)
    t.face("south", HX0, OX1, 8.60, H_TOP, OZ0, p["hall_strip"], Y0=0.0, ground=False)
    t.face("west", OZ0, S, 8.60, H_TOP, OX1, p["hall_strip"], Y0=0.0, ground=False)

    # L-shaped main hall roof (2 quads)
    y_rf = H_TOP if far else 10.52
    t.flat_up(HX0, E, N, OZ0, y_rf, p["roof"], whole=True)
    t.flat_up(OX1, E, OZ0, S, y_rf, p["roof"], whole=True)
    if not far:
        for rx in (-34.0, 0.0, 34.0):
            for rz in (-46.0, -16.0, 16.0, 44.0):
                t.box((rx, H_WALL + 0.96, rz), (2.80, 1.40, 2.80), p["steel_m"], sides="SNEWU",
                      per={"U": p["steel_d"]})

    # 2. West truck-court concrete dock apron, continuous cantilevered canopy & 24 yellow safety bollards
    t.box((W + 1.10, 0.60, -10.0), (2.20, 1.20, 112.0), p["apron"],
          sides="SNWU", per={"U": p["conc_f"], "S": p["conc_f"], "N": p["conc_f"]})
    t.box((W + 0.75, 5.15, -10.0), (2.90, 0.30, 112.0), p["steel_d"],
          sides="SNWU" if far else "SNWUD")
    if not far:
        for k in range(12):
            dz = -60.0 + k * 9.0
            for sgn in (-1, 1):
                t.box((W - 0.45, 0.55, dz + sgn * 2.30), (0.22, 1.10, 0.22), p["yellow"], sides="SNEWU")

    # 3. SW Corner Two-Storey Brick Dispatch Office (x = OX0..OX1, z = OZ0..OZ1, y = 0.0..8.68)
    t.wall("south", OZ1, OX0, OX1, 0.0, 8.68, p["off_south"], [] if far else SOUTH_HOLES)
    t.wall("west", OX0, OZ0, OZ1, 0.0, 8.68, p["off_west"], [] if far else WEST_HOLES)
    t.face("north", OX0, HX0, 0.0, 8.68, OZ0, p["off_west"], A1=HX0)
    t.flat_up(OX0, OX1, OZ0, OZ1, 8.68, p["roof"], whole=True)
    # Entry canopies over South and West dispatch office doors (solid=True in today's model)
    t.box((OCX - 4.0, 2.85, OZ1 + 0.75), (3.40, 0.20, 1.50), p["steel_d"], sides="SEWU" if far else "SEWUD")
    t.box((OX0 - 0.75, 2.85, OCZ - 3.5), (1.50, 0.20, 3.00), p["steel_d"], sides="SNWU" if far else "SNWUD")

    if not far:
        # Doorway jambs & heads for both open dispatch office doors
        s_mid, s_w, _, s_h = SOUTH_HOLES[0]
        t.face("east", OZ1 - OT, OZ1, 0.0, s_h, s_mid - s_w / 2, p["steel_d"], whole=True)
        t.face("west", OZ1 - OT, OZ1, 0.0, s_h, s_mid + s_w / 2, p["steel_d"], whole=True)
        t.flat_up(s_mid - s_w / 2, s_mid + s_w / 2, OZ1 - OT, OZ1, s_h, p["steel_d"], down=True, whole=True)

        w_mid, w_w, _, w_h = WEST_HOLES[0]
        t.face("south", OX0, OX0 + OT, 0.0, w_h, w_mid - w_w / 2, p["steel_d"], whole=True)
        t.face("north", OX0, OX0 + OT, 0.0, w_h, w_mid + w_w / 2, p["steel_d"], whole=True)
        t.flat_up(OX0, OX0 + OT, w_mid - w_w / 2, w_mid + w_w / 2, w_h, p["steel_d"], down=True, whole=True)

        # Two blank cream sign panels on South (+Z) and West (-X)
        t.box((12.0, 7.60, S + 0.34), (26.0, 2.20, 0.16), p["sign"], sides="SEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})
        t.box((HX0 - 0.34, 7.80, -10.0), (0.16, 2.20, 28.0), p["sign"], sides="SNWUD",
              per={"S": p["steel_d"], "N": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})


def inside(t, p):
    a, b, c, d = OX0 + OT, OX1 - OT, OZ0 + OT, OZ1 - OT
    fl, cl = FY + 0.02, 3.80
    t.flat_up(a, b, c, d, fl, p["floor"], whole=True)
    t.flat_up(a, b, c, d, cl, p["ceil"], down=True, whole=True)
    # Doorway thresholds
    s_mid, s_w, _, _ = SOUTH_HOLES[0]
    w_mid, w_w, _, _ = WEST_HOLES[0]
    t.flat_up(s_mid - s_w / 2, s_mid + s_w / 2, d, OZ1, fl, p["conc_f"], whole=True)
    t.flat_up(OX0, a, w_mid - w_w / 2, w_mid + w_w / 2, fl, p["conc_f"], whole=True)

    # Four interior lobby walls (cut for South and West doors)
    t.wall("north", d, a, b, fl, cl, p["in_south"], [(s_mid, s_w, fl, FY + 2.40)])
    t.wall("east", a, c, d, fl, cl, p["in_west"], [(w_mid, w_w, fl, FY + 2.40)])
    t.face("south", a, b, fl, cl, c, p["in_wall"], whole=True)
    t.face("west", c, d, fl, cl, b, p["in_wall"], whole=True)

    # Dispatch counter inside lobby (solid=True in today's model: c=(OCX+2.0, FY+0.55, OCZ-3.0), size=(7.0, 1.10, 0.90))
    t.box((OCX + 2.0, FY + 0.55, OCZ - 3.0), (7.0, 1.10, 0.90), p["counter"], sides="SNEWU",
          per={"U": p["counter_top"]})


def model(t, p, st, far):
    outside(t, p, far)
    if far:
        return
    t.inside()
    inside(t, p)


ot.build(
    __file__,
    "oxgate_beepis_warehouse",
    {"": {"seed": 7411}},
    paint,
    model,
    "Painted Oxgate Beepis Cereal Works finished-goods warehouse: 121.6 x 139.2 m brick-dado and ribbed-cladding hall "
    "with twelve West truck-court dock doors, continuous steel canopy and twenty-four yellow bollards, plus the SW "
    "two-storey brick dispatch office with walkable lobby (`inside`), counter, and blank sign panels.",
)
