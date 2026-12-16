"""Oxgate Victorian Quarter / Viaduct Foot (Detail Drawing 4, `tools/plan_oxgate_quarter.py`
item 17, labels `substation` & `switchhouse`): Power Substation (`oxgate_substation`).

Chosen: Fitted cleanly to the exact combined `60.0 x 49.0 m` drawing footprint when placed
unturned at world `(-7400.0, 0, 8714.5)`:
- `substation` fenced transformer yard (`45 x 49 m`, local `x = -29.8..+14.8, z = -24.3..+24.3`),
- `switchhouse` brick control house OUTSIDE the fence (`12 x 14 m`, local `x = +18.0..+29.8,
  z = +10.5..+24.3`) with its flush steel door, louver, and blank `sign_panel` on Viaduct St (`+Z`).
Features:
- Crushed-stone fenced transformer yard surrounded by a steel-post security fence with angled top
  arms and a `4.8 m` double drive-in access gate on Viaduct St (`+Z`, one leaf swung open) —
  **NO COLLIDER ON THE FENCE** (strict PACK.md rule!),
- Three heavy high-voltage power transformers with cooling radiator banks, oil conservator drums
  mounted on twin steel support brackets & riser pipes (zero float), and ceramic porcelain bushings
  — **SOLID COLLIDERS FOR THE TRANSFORMERS**,
- Circuit breakers and galvanized steel transmission gantries with 3-phase overhead busbars and
  dead-end porcelain strain-insulator takeoffs directed along the railroad corridor toward BOTH
  works (North `-Z` toward Beepis works and West `-X` toward the railroad & glass works, zero wires
  ending in mid-air),
- Small 1-storey brick switch/control house outside the fence on Viaduct Street (`+Z`).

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

# Exact 60.0 x 49.0 m combined footprint (local x = -29.8..+29.8, z = -24.3..+24.3, Viaduct St at +Z)
# Fenced transformer yard: x = -29.8..+14.8 (44.6 m), z = -24.3..+24.3 (48.6 m)
# Brick switch/control house OUTSIDE fence: x = +18.0..+29.8 (11.8 m), z = +10.5..+24.3 (13.8 m)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "ceramic" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_substation")
    b.first = m["gantry"]

    FX0, FX1 = -29.4, 14.8
    FZ0, FZ1 = -24.0, 24.0
    FH = 2.60
    # Gate opening in South (+Z) fence at x = -9.4..-4.6 (4.80 m wide double gate!)
    GX0, GX1 = -9.4, -4.6

    # --- 1. Gravel Yard Pad (Visual-only ground pad so fence stays non-solid) ---
    b.box(((FX0 + FX1) / 2.0, 0.04, 0.0), (FX1 - FX0 + 0.3, 0.08, FZ1 - FZ0 + 0.3), m["gravel"])

    # --- 2. Perimeter Security Fence with Double Access Gate (STRICTLY NO COLLIDER: solid=False!) ---
    for fx in (-29.4, -24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 14.8):
        b.box((fx, FH / 2.0, FZ0), (0.09, FH, 0.09), m["fence"])
        b.beam((fx, FH, FZ0), (fx, FH + 0.42, FZ0 - 0.32), 0.06, 0.06, m["fence"])
        if not (GX0 + 0.2 < fx < GX1 - 0.2):
            b.box((fx, FH / 2.0, FZ1), (0.09, FH, 0.09), m["fence"])
            b.beam((fx, FH, FZ1), (fx, FH + 0.42, FZ1 + 0.32), 0.06, 0.06, m["fence"])
    for fz in (-24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0, 24.0):
        for fx, sgn in ((FX0, -1), (FX1, 1)):
            b.box((fx, FH / 2.0, fz), (0.09, FH, 0.09), m["fence"])
            b.beam((fx, FH, fz), (fx + sgn * 0.32, FH + 0.42, fz), 0.06, 0.06, m["fence"])
    for ry in (0.18, 1.35, FH - 0.05):
        b.box(((FX0 + FX1) / 2.0, ry, FZ0), (FX1 - FX0, 0.06, 0.06), m["fence"])
        # South fence split cleanly on either side of the 4.8 m access gate!
        b.box(((FX0 + GX0) / 2.0, ry, FZ1), (GX0 - FX0, 0.06, 0.06), m["fence"])
        b.box(((GX1 + FX1) / 2.0, ry, FZ1), (FX1 - GX1, 0.06, 0.06), m["fence"])
        b.box((FX0, ry, 0.0), (0.06, 0.06, FZ1 - FZ0), m["fence"])
        b.box((FX1, ry, 0.0), (0.06, 0.06, FZ1 - FZ0), m["fence"])
    # Heavy gate hinge posts + left closed gate leaf (carrying warning sign) + right swung-in open leaf!
    for gx in (GX0, GX1):
        b.box((gx, (FH + 0.20) / 2.0, FZ1), (0.16, FH + 0.20, 0.16), m["steel_dark"])
    # Left leaf (x = -9.4..-7.0, closed along FZ1)
    for ry in (0.20, 1.35, FH - 0.10):
        b.box((-8.20, ry, FZ1), (2.35, 0.07, 0.07), m["fence"])
    b.box((-7.05, FH / 2.0, FZ1), (0.08, FH - 0.20, 0.08), m["fence"])
    b.box((-8.20, 1.55, FZ1 + 0.05), (1.70, 0.85, 0.06), m["yellow"])
    b.box((-8.20, 1.55, FZ1 + 0.09), (1.42, 0.62, 0.04), m["sign_panel"])
    # Right leaf swung open inward 80 deg from hinge at (GX1 = -4.6, FZ1) -> clear 2.4 m walkable entry!
    for ry in (0.20, 1.35, FH - 0.10):
        b.beam((GX1, ry, FZ1), (GX1 - 0.40, ry, FZ1 - 2.30), 0.07, 0.07, m["fence"])
    b.box((GX1 - 0.40, FH / 2.0, FZ1 - 2.30), (0.08, FH - 0.20, 0.08), m["fence"])

    # --- 3. Three Heavy High-Voltage Power Transformers (SOLID COLLIDERS!) ---
    for tx in (-20.0, -7.0, 6.0):
        tz = -1.50
        b.box((tx, 0.18, tz), (7.20, 0.36, 9.00), m["concrete"], solid=True)
        # Main transformer tank (y = 0.35..4.15, SOLID!)
        b.box((tx, 2.25, tz), (4.20, 3.80, 5.40), m["transformer"], solid=True)
        # Cooling radiator fin banks on both sides (SOLID!)
        for sgn in (-1, 1):
            for rz in (-1.8, -0.6, 0.6, 1.8):
                b.box((tx + sgn * 2.55, 2.25, tz + rz), (0.90, 3.10, 0.42), m["transformer_dark"], solid=True)
        # Overhead cylindrical oil conservator drum seated solidly on twin steel brackets & riser pipe (zero float!)
        drum_z = tz - 1.40
        b.beam((tx - 1.60, 4.85, drum_z), (tx + 1.60, 4.85, drum_z), 0.72, 0.72, m["transformer"])
        for dx in (-1.10, 1.10):
            b.box((tx + dx, 4.46, drum_z), (0.14, 0.66, 0.18), m["steel_dark"])
            b.beam((tx + dx, 4.15, drum_z + 0.45), (tx + dx, 4.65, drum_z), 0.09, 0.09, m["steel_dark"])
        b.box((tx, 4.42, drum_z), (0.14, 0.56, 0.14), m["transformer_dark"])  # oil feed riser pipe to tank
        # Three tall brown ceramic porcelain high-voltage bushings rising from tank top (y = 4.15..6.30 m)
        for bx in (-1.20, 0.0, 1.20):
            b.seen.lathe((tx + bx, -(tz + 1.00)), [(4.15, 0.24), (5.20, 0.22), (6.30, 0.14)], 8, m["ceramic"])
            b.beam((tx + bx, 6.30, tz + 1.00), (tx + bx, 9.60, tz + 1.00), 0.06, 0.06, m["wire"])

    # Circuit-breaker cabinets & porcelain insulator support racks South of transformers (z = +11.5, solid!)
    for cx in (-20.0, -7.0, 6.0):
        b.box((cx, 1.15, 11.50), (3.40, 2.30, 1.80), m["steel_dark"], solid=True)
        for bx in (-1.10, 0.0, 1.10):
            b.seen.lathe((cx + bx, -11.50), [(2.30, 0.18), (3.85, 0.14)], 8, m["ceramic"])
            b.beam((cx + bx, 3.85, 11.50), (cx + bx, 9.60, 11.50), 0.06, 0.06, m["wire"])

    # --- 4. Galvanized Steel Transmission Gantries & Railroad-Corridor Takeoffs Toward BOTH Works ---
    # North (-Z = -19.5) and South (+Z = +15.5) main busbar gantries
    for gz in (-19.5, 15.5):
        for gx in (-25.5, -13.5, -0.5, 11.5):
            b.box((gx, 5.75, gz), (0.48, 11.50, 0.48), m["gantry"], solid=True)
        b.box((-7.00, 9.80, gz), (37.8, 0.85, 0.70), m["gantry"])
        for gx in (-25.5, -13.5, -0.5, 11.5):
            b.box((gx, 12.25, gz), (0.12, 1.80, 0.12), m["gantry"])
    # Three-phase overhead busbars spanning cleanly between South and North gantries (anchored on insulators — zero floating ends!)
    for tx in (-20.0, -7.0, 6.0):
        for bx in (-1.20, 0.0, 1.20):
            b.beam((tx + bx, 9.60, -19.5), (tx + bx, 9.60, 15.5), 0.06, 0.06, m["wire"])
            # Northbound railroad-corridor dead-end strain insulators (aimed North -Z toward Beepis works along the railroad!)
            b.beam((tx + bx, 9.80, -19.5), (tx + bx, 9.80, -20.85), 0.22, 0.22, m["ceramic"])
            b.box((tx + bx, 9.80, -20.92), (0.14, 0.14, 0.14), m["gantry"])
    # West (-X = -28.0) Railroad-Facing Takeoff H-Frame Gantry (feeds West along the railroad toward the Glass Works!)
    WGX = -28.0
    for wz in (-12.5, -2.5, 7.5):
        b.box((WGX, 5.75, wz), (0.48, 11.50, 0.48), m["gantry"], solid=True)
        b.box((WGX, 12.25, wz), (0.12, 1.80, 0.12), m["gantry"])
    b.box((WGX, 9.80, -2.5), (0.70, 0.85, 21.0), m["gantry"])
    # 3-phase high-voltage cross-feeders from main busbars to West railroad takeoff gantry + West-facing dead-end strain insulators
    for wz, tx_src in ((-9.5, -20.0), (-2.5, -7.0), (4.5, 6.0)):
        b.beam((tx_src, 9.60, wz), (WGX, 9.80, wz), 0.06, 0.06, m["wire"])
        b.beam((WGX, 9.80, wz), (WGX - 1.35, 9.80, wz), 0.22, 0.22, m["ceramic"])
        b.box((WGX - 1.42, 9.80, wz), (0.14, 0.14, 0.14), m["gantry"])

    # --- 5. Brick Switch / Control House OUTSIDE Fence at SE Corner Fronting Viaduct St (+Z) ---
    SX0, SX1 = 18.0, 29.6
    SZ0, SZ1 = 10.5, 24.1
    SCX, SCZ = (SX0 + SX1) / 2.0, (SZ0 + SZ1) / 2.0
    SW, SD, SH = SX1 - SX0, SZ1 - SZ0, 4.60
    b.box((SCX, SH / 2.0, SCZ), (SW, SH, SD), m["brick"], solid=True)
    b.box((SCX, SH + 0.24, SCZ), (SW + 0.30, 0.22, SD + 0.30), m["limestone"])
    b.box((SCX, SH + 0.42, SCZ), (SW - 0.60, 0.28, SD - 0.60), m["roof"], solid=True)
    # Flush-seated steel door, mechanical louver & blank `sign_panel` on Viaduct Street (+Z) face (embedded into wall, zero gap!)
    b.box((SCX - 2.2, 1.18, SZ1 + 0.02), (1.35, 2.30, 0.12), m["door"])
    b.box((SCX + 2.2, 2.40, SZ1 + 0.02), (2.40, 1.60, 0.12), m["steel_dark"])
    b.box((SCX, 3.85, SZ1 + 0.02), (4.60, 0.78, 0.10), m["sign_panel"])

    notes = (
        "Oxgate Victorian Quarter / Viaduct Foot: Power Substation (`oxgate_substation`, fits exact "
        "60.0 x 49.0 m combined `substation` 45 x 49 m + `switchhouse` 12 x 14 m drawing footprint "
        "in `tools/plan_oxgate_quarter.py` item 17 at world (-7400.0, 0, 8714.5), Viaduct St +Z). "
        "Perimeter steel security fence with angled top arms and a 4.8 m double drive-in gate (one "
        "leaf swung open; STRICTLY NO COLLIDER on fence), three heavy solid high-voltage power "
        "transformers with radiators, bracket-supported oil conservator drums & porcelain bushings "
        "(SOLID colliders), circuit breakers, galvanized steel transmission gantries with overhead "
        "busbars & dead-end porcelain strain-insulator takeoffs directed along the railroad toward "
        "both works (North -Z toward Beepis works, West -X toward the railroad & glass works), and "
        "SE brick switch/control house outside the fence with flush door, louver & blank `sign_panel` "
        "on Viaduct Street. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_substation", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_substation", record["size_m"], shots=(("front", 32, 18), ("back", 212, 20)), middle=bl((0.0, 5.0, 0.0)))


if __name__ == "__main__":
    build()
