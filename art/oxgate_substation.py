"""Oxgate Victorian Quarter / Viaduct Foot (Detail Drawing 4, `tools/plan_oxgate_quarter.py`
item 17, labels `substation` & `switchhouse`): Power Substation (`oxgate_substation`).

Chosen: Fitted strictly inside the combined `substation` (`45 x 49 m`, `x = -7430..-7385`,
`z = 8690..8739`) + `switchhouse` (`12 x 14 m`, `x = -7382..-7370`, `z = 8725..8739`) lots
along Viaduct Street (+Z = 8739) = `58.0 x 47.0 m`.
Features:
- Crushed-stone fenced transformer yard (42 x 44 m on West) surrounded by a steel-post chain-link
  security fence with angled top arms — **NO COLLIDER ON THE FENCE** (strict PACK.md rule!),
- Three heavy high-voltage power transformers with cooling radiator banks, oil conservator drums,
  and porcelain ceramic insulators — **SOLID COLLIDERS FOR THE TRANSFORMERS**,
- Circuit breakers, capacitor banks, and two tall galvanized steel H-frame transmission gantries
  (11.5 m high) with overhead busbars and outgoing feeder lines at the gantry tops heading toward
  the alley utility poles,
- Small 1-storey brick switch/control house (11.5 x 13.5 m) at the SE corner fronting Viaduct
  Street (+Z) with steel door, louvers, and blank `sign_panel`.

Run with:  python3 art/build.py oxgate_substation
Writes mods/base/models/oxgate_substation.glb and art/data/oxgate_substation.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel": "#8d8b84",
    "concrete": "#9f9c94",
    "transformer": "#5b6963",
    "transformer_dark": "#3d4743",
    "gantry": "#969ea6",
    "steel_dark": "#33383d",
    "ceramic": "#7d4b3a",
    "wire": "#2a2d30",
    "fence": "#7d858c",
    "brick": "#844035",
    "limestone": "#cdc7b8",
    "roof": "#3d4146",
    "door": "#3e464d",
    "yellow": "#d8a828",
    "sign_panel": "#f0eadc",
}

# Combined footprint 58.0 x 47.0 m (x = -29..+29, z = -23.5..+23.5, Viaduct St at +Z)
# Fenced transformer yard: x = -28.0..+14.0 (42.0 m), z = -22.5..+22.5 (45.0 m)
# Brick switch/control house: x = +16.5..+28.0 (11.5 m), z = +9.5..+23.0 (13.5 m)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "ceramic" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_substation")
    b.first = m["gantry"]

    # --- 1. Gravel Yard Pad (Visual-only ground pad so fence stays non-solid) ---
    b.box((-7.0, 0.04, 0.0), (42.6, 0.08, 45.6), m["gravel"])

    # --- 2. Perimeter Security Fence Around Yard (STRICTLY NO COLLIDER: solid=False!) ---
    FX0, FX1 = -28.0, 14.0
    FZ0, FZ1 = -22.5, 22.5
    FH = 2.60
    # Fence posts every 4.5 m + 3 horizontal rails + angled barbed-wire outriggers (>= 0.05 m!)
    for fx in range(-28, 15, 6):
        for fz in (FZ0, FZ1):
            b.box((fx, FH / 2.0, fz), (0.09, FH, 0.09), m["fence"])
            b.beam((fx, FH, fz), (fx, FH + 0.42, fz + (0.32 if fz > 0 else -0.32)), 0.06, 0.06, m["fence"])
    for fz in range(-22, 23, 6):
        for fx in (FX0, FX1):
            b.box((fx, FH / 2.0, fz), (0.09, FH, 0.09), m["fence"])
            b.beam((fx, FH, fz), (fx + (0.32 if fx > 0 else -0.32), FH + 0.42, fz), 0.06, 0.06, m["fence"])
    for ry in (0.18, 1.35, FH - 0.05):
        b.box(((FX0 + FX1) / 2.0, ry, FZ0), (FX1 - FX0, 0.06, 0.06), m["fence"])
        b.box(((FX0 + FX1) / 2.0, ry, FZ1), (FX1 - FX0, 0.06, 0.06), m["fence"])
        b.box((FX0, ry, 0.0), (0.06, 0.06, FZ1 - FZ0), m["fence"])
        b.box((FX1, ry, 0.0), (0.06, 0.06, FZ1 - FZ0), m["fence"])
    # High-voltage warning sign panel on South (+Z) fence gate (visual-only)
    b.box((-7.0, 1.65, FZ1 + 0.08), (1.80, 0.90, 0.06), m["yellow"])
    b.box((-7.0, 1.65, FZ1 + 0.12), (1.50, 0.65, 0.04), m["sign_panel"])

    # --- 3. Three Heavy High-Voltage Power Transformers (SOLID COLLIDERS!) ---
    # Concrete containment pads + main tanks + cooling radiator banks + oil conservator drums + porcelain bushings!
    for tx in (-20.0, -7.0, 6.0):
        tz = -1.50
        b.box((tx, 0.18, tz), (7.20, 0.36, 9.00), m["concrete"], solid=True)
        # Main transformer tank (SOLID!)
        b.box((tx, 2.25, tz), (4.20, 3.80, 5.40), m["transformer"], solid=True)
        # Cooling radiator fin banks on both sides (SOLID!)
        for sgn in (-1, 1):
            for rz in (-1.8, -0.6, 0.6, 1.8):
                b.box((tx + sgn * 2.55, 2.25, tz + rz), (0.90, 3.10, 0.42), m["transformer_dark"], solid=True)
        # Overhead cylindrical oil conservator drum on brackets
        b.beam((tx - 1.60, 4.85, tz - 1.40), (tx + 1.60, 4.85, tz - 1.40), 0.72, 0.72, m["transformer"])
        # Three tall brown ceramic porcelain high-voltage bushings rising from tank top (y = 4.15..6.40 m)
        for bx in (-1.20, 0.0, 1.20):
            b.seen.lathe((tx + bx, -(tz + 1.00)), [(4.15, 0.24), (5.20, 0.22), (6.30, 0.14)], 8, m["ceramic"])
            # Bus jumper wire up to overhead gantry busbar!
            b.beam((tx + bx, 6.30, tz + 1.00), (tx + bx, 9.60, tz + 1.00), 0.06, 0.06, m["wire"])

    # Circuit-breaker cabinets & porcelain insulator support racks South of transformers (z = +11.0, solid!)
    for cx in (-20.0, -7.0, 6.0):
        b.box((cx, 1.15, 11.50), (3.40, 2.30, 1.80), m["steel_dark"], solid=True)
        for bx in (-1.10, 0.0, 1.10):
            b.seen.lathe((cx + bx, -11.50), [(2.30, 0.18), (3.85, 0.14)], 8, m["ceramic"])

    # --- 4. Two Tall Galvanized Steel Transmission Gantries (11.5 m) & Outgoing Overhead Lines! ---
    for gz in (-13.5, 16.5):
        # 4 steel lattice-look portal columns spanning across all 3 bays
        for gx in (-25.0, -13.5, -0.5, 11.5):
            b.box((gx, 5.75, gz), (0.48, 11.50, 0.48), m["gantry"], solid=True)
        # Heavy horizontal steel gantry truss beam at y = 9.80 m & lightning peaks at y = 13.0 m
        b.box((-6.75, 9.80, gz), (37.2, 0.85, 0.70), m["gantry"])
        for gx in (-25.0, -13.5, -0.5, 11.5):
            b.box((gx, 12.25, gz), (0.12, 1.80, 0.12), m["gantry"])
    # Three-phase overhead conductor busbars spanning N-S between gantries (y = 9.60 m, >= 0.06 m!)
    for tx in (-20.0, -7.0, 6.0):
        for bx in (-1.20, 0.0, 1.20):
            b.beam((tx + bx, 9.60, -13.5), (tx + bx, 9.60, 16.5), 0.06, 0.06, m["wire"])
            # Outgoing feeder line stubs leaving North (-Z) and South (+Z) from gantry tops toward utility poles!
            b.beam((tx + bx, 9.80, -13.5), (tx + bx, 9.20, -21.5), 0.05, 0.05, m["wire"])
            b.beam((tx + bx, 9.80, 16.5), (tx + bx, 9.20, 22.8), 0.05, 0.05, m["wire"])

    # --- 5. Small Brick Switch / Control House at SE Corner Fronting Viaduct St (+Z) ---
    SX0, SX1 = 16.5, 28.0
    SZ0, SZ1 = 9.5, 23.0
    SCX, SCZ = (SX0 + SX1) / 2.0, (SZ0 + SZ1) / 2.0
    SH = 4.60
    b.box((SCX, SH / 2.0, SCZ), (11.5, SH, 13.5), m["brick"], solid=True)
    b.box((SCX, SH + 0.24, SCZ), (11.8, 0.22, 13.8), m["limestone"])
    b.box((SCX, SH + 0.42, SCZ), (10.9, 0.28, 12.9), m["roof"], solid=True)
    # Steel door, louver vent & blank `sign_panel` facing Viaduct Street (+Z)
    b.box((SCX - 2.2, 1.20, SZ1 + 0.08), (1.35, 2.30, 0.14), m["door"])
    b.box((SCX + 2.2, 2.40, SZ1 + 0.08), (2.40, 1.60, 0.14), m["steel_dark"])
    b.box((SCX, 3.85, SZ1 + 0.14), (4.60, 0.78, 0.10), m["sign_panel"])

    notes = (
        "Oxgate Victorian Quarter / Viaduct Foot: Power Substation (`oxgate_substation`, fits combined "
        "`substation` 45 x 49 m + `switchhouse` 12 x 14 m lots in `tools/plan_oxgate_quarter.py` item 17, "
        "Viaduct St +Z). Perimeter steel security fence with angled top arms (STRICTLY NO COLLIDER on "
        "fence), three heavy solid high-voltage power transformers with radiators & porcelain bushings "
        "(SOLID colliders), circuit breakers, two 11.5 m galvanized steel transmission gantries with "
        "overhead busbars & outgoing lines, and SE brick switch/control house with blank `sign_panel`. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_substation", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_substation", record["size_m"], shots=(("front", 32, 18), ("back", 212, 20)), middle=bl((0.0, 5.0, 0.0)))


if __name__ == "__main__":
    build()
