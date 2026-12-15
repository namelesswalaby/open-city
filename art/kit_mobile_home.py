"""Midwest Edge Kit: Single-Wide Mobile Home (`kit_mobile_home`, 20.00 x 4.30 m hull, skirting,
wooden side-entry steps & landing, corrugated patio awning, horizontal propane tank at West end,
walkable living/kitchen interior, painted by the game via `siding`, `siding_line`, `roof`, `trim`, `door`).

Run with:  python3 art/build.py kit_mobile_home
Writes mods/base/models/kit_mobile_home.glb and art/data/kit_mobile_home.json.

Built to stand on gravel or grass at any rotation angle (zero on ground at hull middle; skirting
extends to -0.25 m below zero so uneven gravel never floats). Side entry door faces +Z.
Walkable open doorway (1.02 x 2.10 m) reached by 4 uniform 0.16 m treated-wood steps onto a
1.40 x 2.40 m landing under a metal awning (2.30 m clear headroom above landing).
Three suggested game-painter palettes for trailer courts (roles `siding` / `trim` / `roof` / `door`):
  1) Vintage Cream & Harvest Gold (#e6dfd0 / #c29b42 / #8b9196 / #5c3d28)
  2) Powder Blue & White         (#9eb8c7 / #f0eee8 / #7f878d / #2e4554)
  3) Mint Sage & Warm Tan        (#a7bfa8 / #dcd3bf / #8a877d / #4b382a)

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Game-painted kit house roles (exact names matching kit_bungalow / kit_ranch / kit_farmhouse!)
    "siding": "#e6dfd0",
    "siding_line": "#cdc5b4",
    "roof": "#8b9196",
    "trim": "#c29b42",
    "door": "#5c3d28",
    # Non-painted fixed material roles
    "skirting": "#cfc9bd",
    "wood_step": "#947452",
    "wood_dark": "#523a26",
    "awning": "#d8d3c8",
    "propane": "#d9dce0",
    "concrete": "#9a9791",
    "steel": "#50565c",
    "glass": "#283d4a",
    "linoleum": "#d6ccb8",
    "plaster": "#ebe6dc",
    "sofa": "#6e4638",
    "lamp_warm": "#f5e3ba",
}

WX, WZ = 20.00, 4.30
W, E = -WX / 2.0, WX / 2.0        # -10.00 .. +10.00
N, S = -WZ / 2.0, WZ / 2.0        # -2.15 .. +2.15
FLOOR_Y = 0.64                    # Raised steel chassis floor above skirting (4 x 0.16 m steps!)
EAVE_Y = 3.04                     # 2.40 m interior height
RIDGE_Y = 3.42                    # Low-crowned single-wide steel roof
T = 0.16
DOOR_X = -1.60                    # Side entry door center on +Z wall


def _slider_win_x(b, m, x, z_face, sgn, w=1.40, h=1.05):
    yc = FLOOR_Y + 1.38
    b.box((x, yc, z_face + sgn * 0.02), (w, h, 0.06), m["glass"])
    b.box((x, yc, z_face + sgn * 0.04), (0.06, h, 0.05), m["steel"])
    b.box((x, yc + h / 2.0 + 0.04, z_face + sgn * 0.05), (w + 0.16, 0.08, 0.08), m["trim"])
    b.box((x, yc - h / 2.0 - 0.04, z_face + sgn * 0.05), (w + 0.16, 0.08, 0.08), m["trim"])
    # Decorative louvered trailer shutters in `trim`
    for sx in (-1, 1):
        b.box((x + sx * (w / 2.0 + 0.22), yc, z_face + sgn * 0.04), (0.32, h + 0.04, 0.05), m["trim"])


def build():
    oc.reset()
    shiny = ("glass", "propane", "lamp_warm", "steel")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.85) for role, c in COLOURS.items()}
    b = Build("kit_mobile_home")
    b.first = m["siding"]

    # --- 1. Skirting & Raised Steel Chassis Subfloor (-0.25 .. +0.64 m) ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, 0.0), (WX - 0.12, FLOOR_Y + 0.25, WZ - 0.12), m["skirting"], solid=True)
    # Recessed chassis floor slab (top at FLOOR_Y = 0.64)
    b.box((0.0, FLOOR_Y - 0.08, 0.0), (WX, 0.16, WZ), m["steel"], solid=True)
    b.box((0.0, FLOOR_Y + 0.01, 0.0), (WX - 0.36, 0.02, WZ - 0.36), m["linoleum"])
    # Vertical skirting seam ribs along both long sides
    for rx in range(-9, 10, 2):
        for sz in (-1, 1):
            b.box((float(rx), FLOOR_Y / 2.0, sz * (WZ / 2.0 - 0.05)), (0.04, FLOOR_Y, 0.04), m["concrete"])

    # --- 2. Outer Siding Walls (y = 0.64 .. 3.04 m) + Open 1.02 x 2.10 m Side Entry Door (+Z) ---
    # South Front Wall (+Z = +2.15) with OPEN 1.02 x 2.10 m doorway at DOOR_X = -1.60!
    b.wall("x", S - T / 2.0, W, E, EAVE_Y, m["siding"],
           gaps=[(DOOR_X, 1.02, FLOOR_Y, FLOOR_Y + 2.10)], thick=T, bottom=FLOOR_Y)
    # Swung-in trailer storm/entry door leaf
    b.box((DOOR_X - 0.46, FLOOR_Y + 1.03, S - T - 0.44), (0.06, 2.04, 0.86), m["door"])
    # North Rear Wall (-Z = -2.15), West End (-10.0) & East End (+10.0)
    b.wall("x", N + T / 2.0, W, E, EAVE_Y, m["siding"], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, N + T, S - T, EAVE_Y, m["siding"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, EAVE_Y, m["siding"], thick=T, bottom=FLOOR_Y)

    # Signature horizontal trailer belt stripe & corrugation lines (`siding_line` + `trim` accent band!)
    for sy in (FLOOR_Y + 0.42, FLOOR_Y + 1.85):
        b.box((0.0, sy, S + 0.02), (WX + 0.04, 0.08, 0.04), m["siding_line"])
        b.box((0.0, sy, N - 0.02), (WX + 0.04, 0.08, 0.04), m["siding_line"])
    b.box((0.0, EAVE_Y - 0.14, S + 0.03), (WX + 0.08, 0.24, 0.06), m["trim"])
    b.box((0.0, EAVE_Y - 0.14, N - 0.03), (WX + 0.08, 0.24, 0.06), m["trim"])
    for sx in (-1, 1):
        b.box((sx * (WX / 2.0 + 0.03), EAVE_Y - 0.14, 0.0), (0.06, 0.24, WZ + 0.08), m["trim"])

    # Trailer Windows (front +Z, rear -Z, East living-room picture bay + window AC box!)
    for wx in (-7.20, -4.60, 1.80, 5.40, 8.10):
        _slider_win_x(b, m, wx, S, 1, w=1.70 if wx == 5.40 else 1.25)
    for wx in (-7.20, -3.50, 1.50, 6.20):
        _slider_win_x(b, m, wx, N, -1, w=1.30)
    # East end picture window (+X = +10.0)
    b.box((E + 0.02, FLOOR_Y + 1.42, 0.0), (0.06, 1.15, 2.30), m["glass"])
    b.box((E + 0.05, FLOOR_Y + 2.04, 0.0), (0.08, 0.08, 2.46), m["trim"])
    b.box((E + 0.05, FLOOR_Y + 0.80, 0.0), (0.08, 0.08, 2.46), m["trim"])
    # Window A/C unit sticking out North rear bedroom window (-7.20, -2.15)
    b.box((-7.20, FLOOR_Y + 1.08, N - 0.26), (0.58, 0.42, 0.48), m["propane"], solid=True)

    # --- 3. Low-Crowned Single-Wide Steel Roof (y = 3.04 .. 3.42 m) & Vent Stacks ---
    b.box((0.0, EAVE_Y + 0.09, 0.0), (WX + 0.28, 0.18, WZ + 0.28), m["roof"], solid=True)
    b.box((0.0, EAVE_Y + 0.26, 0.0), (WX + 0.12, 0.16, WZ * 0.62), m["roof"], solid=True)
    b.box((0.0, EAVE_Y + 0.36, 0.0), (WX, 0.08, WZ * 0.28), m["roof"], solid=True)
    # Stove/furnace roof vent pipes
    for vx in (-5.2, 0.8):
        b.box((vx, RIDGE_Y + 0.24, -0.50), (0.22, 0.48, 0.22), m["steel"])

    # --- 4. Wooden Side-Entry Steps, Landing Deck & Metal Patio Awning (+Z side, centered on DOOR_X = -1.60) ---
    # Treated-wood landing deck (x = -2.80..-0.40, z = +2.15..+3.55, top flush at FLOOR_Y = 0.64 m!)
    b.box((DOOR_X, FLOOR_Y - 0.06, 2.85), (2.40, 0.12, 1.40), m["wood_step"], solid=True)
    for lx in (DOOR_X - 1.12, DOOR_X + 1.12):
        for lz in (2.25, 3.45):
            b.box((lx, FLOOR_Y / 2.0, lz), (0.12, FLOOR_Y, 0.12), m["wood_dark"], solid=True)
    # 4 Uniform Treated-Wood Steps descending East (+X) from landing (-0.40) to ground (+0.76) -> 4 x 0.16 m risers!
    # Landing East side open; West & South sides get sturdy wooden safety railings!
    for st in range(4):
        sy = (3 - st) * 0.16 + 0.16
        sx = (DOOR_X + 1.20) + (st + 0.5) * 0.28
        b.box((sx, sy / 2.0, 2.85), (0.30, sy, 1.26), m["wood_step"], solid=True)
    # Landing handrails on West (-2.75) & South (+3.50) edges
    b.box((DOOR_X - 1.14, FLOOR_Y + 0.90, 2.85), (0.08, 0.08, 1.40), m["wood_step"], solid=True)
    b.box((DOOR_X, FLOOR_Y + 0.90, 3.50), (2.40, 0.08, 0.08), m["wood_step"], solid=True)
    for px in (DOOR_X - 1.14, DOOR_X, DOOR_X + 1.14):
        b.box((px, FLOOR_Y + 0.45, 3.50), (0.08, 0.90, 0.08), m["wood_dark"])
    # Corrugated Metal Patio Awning over landing & doorway (y = 2.98 -> 2.34 m clear headroom above landing!)
    b.box((DOOR_X + 0.30, 3.00, 2.92), (3.40, 0.10, 1.56), m["awning"], solid=True)
    b.box((DOOR_X + 0.30, 2.94, 3.68), (3.44, 0.16, 0.06), m["trim"])
    for ax in (DOOR_X - 1.28, DOOR_X + 1.88):
        b.box((ax, (FLOOR_Y + 2.96) / 2.0, 3.58), (0.07, 2.96 - FLOOR_Y, 0.07), m["steel"])

    # --- 5. Horizontal 500-Gallon Propane Tank & Hitch Tongue Stub at West End (-X = -10.0..-11.6) ---
    # Exposed A-frame steel trailer hitch tongue stub at West center
    b.box((W - 0.55, 0.36, -0.35), (1.10, 0.12, 0.10), m["steel"], solid=True)
    b.box((W - 0.55, 0.36, 0.35), (1.10, 0.12, 0.10), m["steel"], solid=True)
    b.box((W - 1.12, 0.34, 0.0), (0.20, 0.16, 0.24), m["steel"], solid=True)
    # Horizontal Propane Tank seated on two concrete saddles tucked on NW/West side (x = -10.85, z = -1.25..+0.95)
    tx = W - 0.72
    for sz in (-0.75, 0.55):
        b.box((tx, 0.14, sz), (0.66, 0.28, 0.24), m["concrete"], solid=True)
    # Octagonal/chamfered tank barrel + valve dome
    b.box((tx, 0.64, -0.10), (0.76, 0.76, 2.10), m["propane"], solid=True)
    b.box((tx, 0.64, -0.10), (0.64, 0.86, 2.16), m["propane"])
    b.box((tx, 1.12, -0.10), (0.34, 0.24, 0.42), m["steel"])

    # --- 6. Walkable Single-Wide Interior (Kitchenette, Living Room & Back Bedroom Partition) ---
    # Partition dividing rear bedroom (x < -4.2) with open 0.90 m hallway passage along South (+1.2)
    b.wall("z", -4.20, N + T, 0.65, EAVE_Y, m["plaster"], thick=0.14, bottom=FLOOR_Y)
    # Kitchen counter along North wall (x = -3.8..+1.6, z = -1.65) -> clear 2.4 m room straight inside door!
    b.box((-1.10, FLOOR_Y + 0.46, -1.60), (5.20, 0.92, 0.68), m["wood_step"], solid=True)
    b.box((-1.10, FLOOR_Y + 0.94, -1.60), (5.30, 0.05, 0.74), m["linoleum"])
    # Living room sofa along East/North corner (x = +5.8, z = -1.35)
    b.box((5.80, FLOOR_Y + 0.42, -1.35), (2.40, 0.84, 0.90), m["sofa"], solid=True)
    b.box((5.80, FLOOR_Y + 0.24, 0.10), (1.20, 0.48, 0.65), m["wood_dark"], solid=True)
    for lx in (-2.0, 4.8):
        b.box((lx, EAVE_Y - 0.10, 0.0), (1.40, 0.06, 0.50), m["lamp_warm"])

    notes = (
        "Midwest Edge Kit: Single-Wide Mobile Home (`kit_mobile_home`, 20.00 x 4.30 m hull, overall "
        "21.35 x 5.90 x 3.90 m including West hitch/propane tank and South wooden entry deck & awning; "
        "zero on ground at hull middle, skirting down to -0.25 m for uneven gravel/grass at any angle). "
        "Uses the game's kit-house paintable material roles (`siding`, `siding_line`, `roof`, `trim`, "
        "`door`) so trailer courts vary automatically across 3+ palettes (vintage cream/gold, powder "
        "blue/white, mint sage/tan). Walkable open 1.02 x 2.10 m side door (+Z) reached via 4 uniform "
        "0.16 m treated-wood steps onto a 2.40 x 1.40 m landing under a metal awning (2.34 m headroom), "
        "opening into a furnished kitchen & living room. Horizontal 500-gal propane tank on concrete "
        "blocks & hitch tongue at West end; window A/C unit on rear bedroom. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_mobile_home", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_mobile_home", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 1.8, 0.0)))


if __name__ == "__main__":
    build()
