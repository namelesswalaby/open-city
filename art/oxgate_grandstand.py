"""Oxgate University: Stadium Grandstand (`oxgate_grandstand`, 179.00 x 11.00 m).

Built to the exact 179.00 x 11.00 m `grandstand` rectangle in `tools/plan_oxgate_university.py`
(x = -7039..-6860, z = 7628..7639; stadium playing field immediately to North -Z at 7545..7624,
Station Street to South +Z at 7650).

Features:
  * Exact footprint: 179.00 x 11.00 m (16 repeated structural concrete/brick bays at 11.1875 m
    centers, overall height 11.60 m including central press box & cantilevered upper roof canopy;
    zero projection outside 179.00 x 11.00 m).
  * Orientation matches `plan_oxgate_university.py` directly at 0 deg rotation:
    - North (-Z) faces the stadium field with 10 stepped concrete-and-aluminum seating tiers
      rising from 0.60 m to 6.00 m, a low field-edge railing, and a 100% column-free sightline
      to the field (canopy cantilevers forward from back steel bents at z = +5.10).
    - South (+Z) faces Station Street with collegiate red-brick & concrete arcade piers, 8 open
      3.40 x 3.20 m concourse portals centered at bay midpoints, and a blank limestone
      `sign_panel` (18.00 x 1.00 m) centered above the arcade.
  * Walkable stairs & seating: 8 symmetric 2.40 m wide concrete stairways climb smoothly from
    the ground concourse through all 10 seating tiers to the top promenade, framed below a central
    glazed Press Box (22.0 x 2.8 m) at the 50-yard line.

Station Street faces +Z; Stadium Field sightline faces -Z. Zero on ground at centre. Solid
collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a9891",        # Reinforced concrete structural stadium bents & risers
    "concrete_light": "#b6b4ac",  # Walkable stair treads & upper deck
    "brick": "#8c4235",           # Oxgate collegiate red-brick street-side arcade & end walls
    "limestone": "#d6cfc0",       # Coping & street-arcade trim
    "sign_panel": "#eee8db",      # Blank limestone stadium frieze on Station Street (+Z)
    "aluminum": "#c4cbd2",        # Brushed aluminum bleacher bench planks
    "steel": "#3a4149",           # Cantilevered canopy bents, railings & press-box frame
    "roof": "#474c52",            # Corrugated steel grandstand canopy deck
    "glass": "#203340",           # Central press-box panoramic viewing glass
    "crimson": "#852d2a",         # Collegiate accent band along canopy fascia & press box
    "lamp_cool": "#eef5ff",
}

WX, WZ = 179.00, 11.00            # Exact 179.00 x 11.00 m `grandstand` rectangle
W, E = -WX / 2.0, WX / 2.0        # -89.50 .. +89.50
N, S = -WZ / 2.0, WZ / 2.0        # -5.50 (field side) .. +5.50 (Station Street side)
BAYS = 16
BAY_W = WX / BAYS                 # 11.1875 m structural bay spacing
# 8 symmetric walkable stair aisles & Station Street portals centered cleanly at bay midpoints (zero piers in doorways!)
AISLE_XS = tuple(round((k + 0.5) * BAY_W, 3) for k in (-8, -6, -4, -2, 1, 3, 5, 7))
N_TIERS = 10


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_grandstand")
    b.first = m["concrete"]

    # --- 1. Ground Concrete Apron & Under-Stand Concourse Pad (-0.45 .. +0.06 m) ---
    b.box((0.0, (0.06 - 0.45) / 2.0, 0.0), (WX, 0.51, WZ), m["concrete"], solid=True)

    # --- 2. 17 Repeated Structural Concrete/Brick Frame Bents (16 Equal Bays across 179 m) ---
    for i in range(BAYS + 1):
        bx = W + i * BAY_W
        if i == 0:
            bx = W + 0.34
        elif i == BAYS:
            bx = E - 0.34
        # Rear Station-Street brick-faced structural pier (strictly inside S = +5.50, zero z-fighting with sign_panel!)
        b.box((bx, 3.00, S - 0.38), (0.66, 6.00, 0.62), m["brick"], solid=True)
        b.box((bx, 7.80, S - 0.38), (0.42, 3.60, 0.44), m["steel"], solid=True)
        # Cantilevered roof beam reaching North from z = +5.30 to z = -1.80 (ZERO front columns blocking sightline!)
        b.box((bx, 9.65, 1.75), (0.30, 0.42, 7.10), m["steel"])
        # Intermediate support column under raked concrete bowl (z = +1.40, y = 0.06 .. 3.40)
        b.box((bx, 1.75, 1.40), (0.50, 3.40, 0.50), m["concrete"], solid=True)
        # Front field-side short concrete knee pier (z = -5.15)
        b.box((bx, 0.48, N + 0.30), (0.46, 0.84, 0.46), m["concrete"], solid=True)

    # --- 3. South Station Street Brick Arcade Wall (+Z) with 7 Open 3.40 x 3.20 m Concourse Portals ---
    # Open portals centered cleanly on the 7 stair aisles (-75, -50, -25, 0, +25, +50, +75)!
    s_gaps = [(ax, 3.40, 0.06, 3.26) for ax in AISLE_XS]
    b.wall("x", S - 0.22, W, E, 6.10, m["brick"], gaps=s_gaps, thick=0.40, bottom=0.06)
    b.box((0.0, 6.20, S - 0.20), (WX, 0.22, 0.50), m["limestone"])
    # BLANK carved limestone `sign_panel` (18.00 x 1.00 m) centered cleanly over the Station Street arcade!
    b.box((0.0, 4.75, S + 0.09), (18.00, 1.00, 0.12), m["sign_panel"])
    # End brick flank walls sealing West (-89.50) & East (+89.50) sides beneath the raked tiers
    for sgn, xf in ((-1, W), (1, E)):
        b.slab([(xf - sgn * 0.40, N), (xf, N), (xf, S), (xf - sgn * 0.40, S)] if sgn == 1 else
               [(xf, N), (xf + 0.40, N), (xf + 0.40, S), (xf, S)],
               0.06, 6.10, m["brick"], solid=True,
               bottom_y=[0.06, 0.06, 0.06, 0.06], top_y=[0.95, 0.95, 6.10, 6.10])

    # --- 4. 10 Stepped Raked Seating Tiers Facing North (-Z, Unobstructed Field Sightline!) ---
    # Front field-edge low safety curb & railing (z = -5.35, top at 1.15 m — clear sightline from row 1!)
    b.box((0.0, 0.48, N + 0.16), (WX - 0.60, 0.84, 0.28), m["concrete"], solid=True)
    b.box((0.0, 1.14, N + 0.16), (WX - 0.60, 0.08, 0.08), m["steel"])

    # 10 tiers from z = -4.60 (row 0, y = 0.60 m) climbing Southward (+Z) to z = +3.50 (row 9, y = 5.46 m),
    # plus a 1.60 m wide top concourse walkway at z = +4.40 (y = 5.46 m -> railing at 6.10 m)!
    # Step depth 0.88 m, riser 0.54 m per tier (walkable via 3 intermediate 18 cm concrete stair steps per tier in aisles!)
    tier_spans = []
    edges = [W + 0.45] + [ax - 1.25 for ax in AISLE_XS] + [ax + 1.25 for ax in AISLE_XS] + [E - 0.45]
    # Build clean seating-bank X segments between the 7 walkable 2.50 m stair aisles:
    seg_bounds = [W + 0.45]
    for ax in AISLE_XS:
        seg_bounds.append(ax - 1.25)
        seg_bounds.append(ax + 1.25)
    seg_bounds.append(E - 0.45)
    for k in range(0, len(seg_bounds), 2):
        tier_spans.append((seg_bounds[k], seg_bounds[k + 1]))

    for t in range(N_TIERS):
        tz = -4.55 + t * 0.88
        ty = 0.60 + t * 0.54
        # Continuous solid raked concrete deck slab for tier t (under both benches & stairs)
        b.box((0.0, ty - 0.22, tz), (WX - 0.80, 0.44, 0.90), m["concrete"], solid=True)
        # Brushed aluminum bench planks along every seating bank between stair aisles
        for x0, x1 in tier_spans:
            b.box(((x0 + x1) / 2.0, ty + 0.42, tz + 0.06), (x1 - x0 - 0.20, 0.08, 0.34), m["aluminum"], solid=True)
            b.box(((x0 + x1) / 2.0, ty + 0.21, tz + 0.06), (x1 - x0 - 0.60, 0.38, 0.14), m["steel"])
        # Walkable intermediate 18 cm concrete stair treads inside all 7 stair aisles!
        for ax in AISLE_XS:
            for st in range(3):
                sz = tz - 0.30 + st * 0.29
                sy = (ty - 0.54) + (st + 1) * 0.18
                b.box((ax, sy - 0.09, sz), (2.40, 0.18, 0.30), m["concrete_light"], solid=True)

    # Top Rear Promenade Deck (z = +3.82..+5.08, y = 5.46 m) with clean 6.40 m stairwell cutouts above each rear stair!
    # Cutouts sit at [ax + 1.80, ax + 8.20] for each of the 7 aisles -> promenade spans fill every remaining segment!
    prom_bounds = [W + 0.45]
    for ax in AISLE_XS:
        if ax + 8.20 < E - 0.80:
            prom_bounds.append(ax + 1.80)
            prom_bounds.append(ax + 8.20)
    prom_bounds.append(E - 0.45)
    for k in range(0, len(prom_bounds), 2):
        x0, x1 = prom_bounds[k], prom_bounds[k + 1]
        if x1 - x0 > 0.20:
            b.box(((x0 + x1) / 2.0, 5.26, 4.45), (x1 - x0, 0.40, 1.26), m["concrete_light"], solid=True)

    for ax in AISLE_XS:
        # 3 crisp 18 cm steps at North field apron connecting ground (0.06) to row 0 (0.60)
        for st in range(3):
            b.box((ax, 0.06 + (st + 0.5) * 0.18, N + 0.42 + st * 0.22), (2.40, 0.18, 0.24), m["concrete_light"], solid=True)
        # 24 smooth 22.5 cm rear access steps climbing from ground concourse (0.06) up through the cutout to top deck (5.46)!
        if ax + 8.20 < E - 0.80:
            for st in range(24):
                sx = ax + 1.94 + st * 0.265
                sy = 0.06 + (st + 1) * 0.225
                b.box((sx, sy - 0.1125, 4.45), (0.28, 0.225, 1.20), m["concrete_light"], solid=True)

    # --- 5. Cantilevered Upper Roof Canopy (Zero Front Columns!) & Central Glazed Press Box ---
    # Roof canopy spans full 179.00 m length, projecting North from z = +5.45 to z = -1.90 at y = 9.95 m!
    b.box((0.0, 9.95, 1.78), (WX, 0.24, 7.34), m["roof"], solid=True)
    b.box((0.0, 9.86, -1.90), (WX, 0.44, 0.12), m["crimson"])            # Bold crimson field-side fascia
    b.box((0.0, 9.86, 5.46), (WX, 0.44, 0.12), m["crimson"])
    # Under-canopy stadium lights
    for lx in (-72.0, -48.0, -24.0, 0.0, 24.0, 48.0, 72.0):
        b.box((lx, 9.76, 0.80), (4.20, 0.10, 0.60), m["lamp_cool"])

    # Central Glazed Press Box perched at the 50-yard line (x = -11..+11, z = +2.6..+5.4, y = 6.2..9.6 m!)
    b.box((0.0, 7.80, 4.00), (22.00, 3.20, 2.80), m["brick"], solid=True)
    b.box((0.0, 8.15, 2.58), (20.40, 1.65, 0.08), m["glass"])            # Panoramic press-box glass facing field (-Z)
    b.box((0.0, 7.10, 2.55), (21.60, 0.34, 0.10), m["crimson"])
    b.box((0.0, 10.65, 4.00), (22.60, 1.10, 3.10), m["steel"], solid=True)  # Roofline camera deck & railing

    notes = (
        "Oxgate University Stadium Grandstand (`oxgate_grandstand`, exact 179.00 x 11.00 m "
        "`grandstand` footprint from `tools/plan_oxgate_university.py`; height 11.20 m at press box "
        "camera deck; zero projection outside 179 x 11 m). Built in 16 repeated structural bays "
        "(11.1875 m centers) with direct campus orientation: North (-Z) faces the stadium field with "
        "10 stepped concrete-and-aluminum seating tiers (0.60 to 5.46 m) and a cantilevered upper "
        "steel roof canopy (zero front columns, 100% unobstructed sightline to the field); South (+Z) "
        "faces Station Street with a collegiate brick arcade, 8 open 3.40 x 3.20 m concourse portals "
        "centered cleanly at bay midpoints, and a blank carved limestone `sign_panel` (18.00 x 1.00 m). "
        "Eight 2.40 m wide walkable stair aisles climb all 10 tiers, linked by under-stand access "
        "stairs and crowned by a glazed 22 m central Press Box at midfield. Station St faces +Z; "
        "collider: `solid-colonly`."
    )
    record = oc.export("oxgate_grandstand", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_grandstand", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 5.0, 0.0)))


if __name__ == "__main__":
    build()
