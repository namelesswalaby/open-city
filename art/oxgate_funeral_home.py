"""Oxgate Victorian Quarter (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 6):
Victorian Mansion Funeral Home (`oxgate_funeral_home`, strictly inside 19.5 x 36.0 m Main Street
lot at 19.24 x 28.4 m, centered on X = 0.0, Main Street +Z).

Chosen: Centered symmetrically on X = 0.0 (`x = -9.62..+9.62 m <= 19.50 m` lot width) with the
rear stained-glass chapel wing tucked along the West side behind the house (`x = -7.00..+0.60`,
`z = -12.80..-2.20`) so the East rear corner (`x = +0.60..+9.75`, `z = -17.0..-9.0`) stays
completely free for the lot's `7 x 8 m` `kit_carriage_house` on the alley.

Features:
- Grand painted cream-and-sage 2.5-storey Victorian frame mansion (`11.20 x 13.60 m` main house,
  wraparound front porch with turned columns and 3 steps + dual iron handrails, exterior SW
  octagonal turret at `(-8.06, +11.40)` flush outside the interior hall wall and clear of the
  parlour window, rising to `15.55 m` finial),
- Added East (`+X`) drive-through porte-cochère (`x = +4.20..+9.62`, `3.41 m` clear drive lane
  beside side ramp x `4.15 m` headroom for hearses/Borg 220) with a deep forest-green fabric awning
  over an accessible side chapel door (`1.80 x 2.45 m`) and a `1:12` side ramp (`6.50 m` run for
  `0.54 m` rise) with iron handrails on BOTH sides,
- Added low rear (`-Z`) stained-glass chapel wing (`7.60 x 10.60 m`) with 10 grounded oak pews
  (5 rows x 2 sides, each with solid end standards seated on the floor), crimson aisle & lectern,
- Walkable throughout: unobstructed front reception hall + `2.80 x 3.00 m` arch straight into chapel,
- Blank roadside brass-trimmed `sign_panel` on two posts beside the front steps.

Run with:  python3 art/build.py oxgate_funeral_home
Writes mods/base/models/oxgate_funeral_home.glb and art/data/oxgate_funeral_home.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "siding": "#e6e0cf",
    "siding_trim": "#f6f3eb",
    "sage": "#5c7063",
    "stone": "#8e897f",
    "roof": "#34393f",
    "awning": "#234a39",
    "glass": "#283b4a",
    "glass_stain": "#426a8a",
    "glass_amber": "#cf9a3c",
    "wood_floor": "#7a593a",
    "pew": "#593b25",
    "carpet": "#6b282b",
    "plaster": "#ede8dc",
    "door": "#4a2f1e",
    "iron": "#25282c",
    "brass": "#c9a03a",
    "sign_panel": "#f2ece0",
    "concrete": "#9f9b92",
}

# Symmetrically centered on X = 0.0 inside the 19.50 m lot (total X span -9.62..+9.62 = 19.24 m!):
# Main house: x = -7.00..+4.20 (11.20 m), z = -2.20..+11.40 (13.60 m)
# SW exterior turret: center (-8.06, +11.40), shaft r = 1.40 -> West eaves -9.62, East edge -6.66 (flush outside hall!)
# East porte-cochère: x = +4.20..+9.62 (outer column +8.81..+9.29, eaves +9.62)
# Rear West chapel wing: x = -7.00..+0.60 (7.60 m), z = -12.80..-2.20 (10.60 m) -> leaves rear East 9.15 m free for 7x8 carriage house!
MX0, MX1 = -7.00, 4.20
MCX = (MX0 + MX1) / 2.0  # -1.40
MW = MX1 - MX0           # 11.20
MZ0, MZ1 = -2.20, 11.40
MCZ = (MZ0 + MZ1) / 2.0  # +4.60
MD = MZ1 - MZ0           # 13.60
T = 0.34
FY = 0.54                # 3 x 0.18 m front porch steps
GF_H = 4.10
EAVES = 7.80
RISE = 3.60


def add_rail(b, p0, p1, mat, h=0.92):
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    for t in (0.0, 0.33, 0.67, 1.0):
        b.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + h / 2.0, z0 + (z1 - z0) * t), (0.055, h, 0.055), mat)


def build():
    oc.reset()
    shiny = ("glass", "glass_stain", "glass_amber", "brass")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_funeral_home")
    b.first = m["siding"]

    # --- 1. Stone Foundation Plinths & Hardwood/Carpet Floors (Main House + Rear West Chapel) ---
    b.box((MCX, (FY - 0.45) / 2.0, MCZ), (MW + 0.24, FY + 0.45, MD + 0.24), m["stone"], solid=True)
    b.box((MCX, FY + 0.02, MCZ), (MW - 2 * T, 0.04, MD - 2 * T), m["wood_floor"])
    # Rear chapel wing tucked on West side behind house so East rear corner holds the 7x8 m carriage house
    CX0, CX1 = -7.00, 0.60
    CCX = (CX0 + CX1) / 2.0  # -3.20
    CW = CX1 - CX0           # 7.60
    CZ0, CZ1 = -12.80, -2.20
    CCZ = (CZ0 + CZ1) / 2.0  # -7.50
    CD = CZ1 - CZ0           # 10.60
    b.box((CCX, (FY - 0.45) / 2.0, CCZ), (CW + 0.20, FY + 0.45, CD + 0.20), m["stone"], solid=True)
    b.box((CCX, FY + 0.02, CCZ), (CW - 2 * T, 0.04, CD - 2 * T), m["wood_floor"])
    # Crimson carpet runner in front hall & straight down the chapel aisle
    b.box((MCX, FY + 0.045, MCZ), (2.00, 0.03, MD - 1.0), m["carpet"])
    b.box((CCX, FY + 0.045, CCZ), (1.60, 0.03, CD - 0.6), m["carpet"])

    # --- 2. Ground-Floor Walkable Reception Hall & Open Connections (+Z Front, +X Porte-Cochère, -Z Chapel) ---
    # South (+Z = +11.40) front wall: open double door (x = -1.40, 2.0 x 2.5 m) + parlour windows clear of turret!
    b.wall("x", MZ1 - T / 2.0, MX0, MX1, GF_H, m["siding"],
           gaps=[(-4.80, 1.80, FY + 0.70, FY + 2.55), (MCX, 2.00, FY, FY + 2.50), (1.80, 2.00, FY + 0.70, FY + 2.55)],
           thick=T, bottom=FY)
    for wx, ww in ((-4.80, 1.80), (1.80, 2.00)):
        b.box((wx, FY + 1.625, MZ1 - T / 2.0), (ww, 1.85, 0.08), m["glass"])
        b.hit((wx, FY + 1.625, MZ1 - T / 2.0), (ww, 1.85, 0.18))
        b.box((wx, FY + 0.64, MZ1 + 0.06), (ww + 0.24, 0.14, 0.18), m["siding_trim"])
        b.box((wx, FY + 2.62, MZ1 + 0.06), (ww + 0.26, 0.16, 0.18), m["siding_trim"])
    for sgn in (-1, 1):
        b.box((MCX + sgn * 0.94, FY + 1.25, MZ1 - T - 0.48), (0.08, 2.46, 0.92), m["door"])
    # East (+X = +4.20) wall facing porte-cochère: OPEN side chapel door at z = +2.50 (1.80 x 2.45 m)
    b.wall("z", MX1 - T / 2.0, MZ0, MZ1, GF_H, m["siding"],
           gaps=[(2.50, 1.80, FY, FY + 2.45), (7.80, 1.60, FY + 0.80, FY + 2.50)], thick=T, bottom=FY)
    b.box((MX1 - T / 2.0, FY + 1.65, 7.80), (0.08, 1.70, 1.60), m["glass"])
    b.hit((MX1 - T / 2.0, FY + 1.65, 7.80), (0.18, 1.70, 1.60))
    # West (-X) wall & North (-Z = -2.20) wall with WIDE OPEN ARCHWAY (2.80 x 3.00 m at x = CCX = -3.20) into Chapel!
    b.box((MX0 + T / 2.0, (FY + GF_H) / 2.0, MCZ), (T, GF_H - FY, MD), m["siding"], solid=True)
    b.wall("x", MZ0 + T / 2.0, MX0, MX1, GF_H, m["plaster"],
           gaps=[(CCX, 2.80, FY, FY + 3.00)], thick=T, bottom=FY)
    # Reception desk on East side of front hall (clear of both doors & chapel arch)
    b.box((1.90, FY + 0.50, 6.00), (2.00, 1.00, 1.00), m["pew"], solid=True)

    # --- 3. Upper 1.5 Storeys (y = 4.10..7.80 m) + Steep Victorian Roof + Exterior SW Octagonal Turret ---
    b.box((MCX, (GF_H + EAVES) / 2.0, MCZ), (MW, EAVES - GF_H, MD), m["siding"], solid=True)
    b.box((MCX, EAVES + 0.10, MCZ), (MW + 0.60, 0.24, MD + 0.60), m["siding_trim"])
    b.gable((MCX, EAVES, MCZ), (MW, MD), RISE, m["roof"], ridge="z", ends=m["siding"], solid=True)
    b.gable((MCX, EAVES, MCZ + 0.4), (MW + 0.6, 6.80), 3.10, m["roof"], ridge="x", ends=m["siding"], solid=True)
    for wx in (-4.80, -1.40, 1.80):
        b.box((wx, 5.95, MZ1 + 0.06), (1.30, 1.90, 0.12), m["glass"])
        b.box((wx, 4.94, MZ1 + 0.10), (1.50, 0.14, 0.18), m["siding_trim"])
        b.box((wx, 6.96, MZ1 + 0.10), (1.52, 0.16, 0.18), m["siding_trim"])
        for sgn in (-1, 1):
            b.box((wx + sgn * 0.82, 5.95, MZ1 + 0.08), (0.32, 1.90, 0.08), m["sage"])
    # Exterior SW Corner Octagonal Turret: center (-8.06, +11.40), r = 1.40 -> East edge -6.66 flush outside hall, West eaves -9.62!
    TX, TZ = -8.06, 11.40
    b.seen.lathe((TX, -TZ), [(-0.35, 1.46), (FY, 1.46)], 8, m["stone"])
    b.seen.lathe((TX, -TZ), [(FY, 1.40), (9.50, 1.40), (9.70, 1.56), (14.40, 0.06)], 8, m["sage"])
    b.solid.lathe((TX, -TZ), [(-0.35, 1.40), (9.60, 1.40)], 8, b.first)  # octagonal collider strictly outside hall (x <= -6.66)!
    b.seen.lathe((TX, -TZ), [(9.55, 1.56), (14.55, 0.04)], 8, m["roof"])
    b.box((TX, 15.05, TZ), (0.14, 0.90, 0.14), m["brass"])  # finial spire to 15.50 m

    # --- 4. Front Porch (+Z = +11.40..+13.80) with Turned Columns & 3 Steps + Dual Handrails ---
    b.box((-1.15, FY / 2.0, MZ1 + 1.20), (10.70, FY, 2.40), m["stone"], solid=True)
    b.box((-1.15, 3.65, MZ1 + 1.30), (11.00, 0.28, 2.60), m["roof"], solid=True)
    b.box((-1.15, 3.45, MZ1 + 2.52), (10.80, 0.24, 0.18), m["siding_trim"])
    for px in (-6.10, -3.10, 0.30, 3.85):
        b.box((px, FY + 1.48, MZ1 + 2.22), (0.20, 2.95, 0.20), m["siding_trim"], solid=True)
    for k in range(3):
        sy = FY - (k + 1) * 0.18
        if sy > 0.01:
            b.box((MCX, sy / 2.0, MZ1 + 2.40 + (k + 0.5) * 0.36), (2.60, sy, 0.38), m["concrete"], solid=True)
    for hx in (MCX - 1.24, MCX + 1.24):
        add_rail(b, (hx, FY, MZ1 + 2.40), (hx, 0.04, MZ1 + 3.48), m["iron"])

    # --- 5. East (+X) Drive-Through Porte-Cochère (x = +4.20..+9.62 <= +9.75), Awning & 1:12 Side Ramp ---
    # Porte-cochère roof x = +4.20..+9.62 (5.42 m), outer columns at x = +9.05 (4.61 m wall-to-column, 3.41 m clear lane beside ramp)
    b.box((6.91, 4.45, 2.80), (5.42, 0.48, 7.20), m["siding_trim"], solid=True)
    b.gable((6.91, 4.68, 2.80), (5.42, 7.20), 1.40, m["roof"], ridge="z", ends=m["siding"], solid=True)
    for pz in (-0.30, 5.90):
        b.box((9.05, 2.15, pz), (0.48, 4.30, 0.48), m["siding_trim"], solid=True)
        b.box((9.05, 0.55, pz), (0.62, 1.10, 0.62), m["stone"], solid=True)
    # Deep forest-green fabric awning projecting from East side door toward drive
    b.slab([(MX1, 1.30), (MX1 + 1.40, 1.30), (MX1 + 1.40, 3.70), (MX1, 3.70)], 2.65, 3.35, m["awning"],
           bottom_y=[3.15, 2.65, 2.65, 3.15], top_y=[3.35, 2.85, 2.85, 3.35])
    # Accessible 1:12 side ramp up to East side chapel door (landing z = +1.40..+3.60, ramp z = -5.10..+1.40 = 6.50 m for 0.54 m rise)
    b.box((MX1 + 0.60, FY / 2.0, 2.50), (1.20, FY, 2.20), m["concrete"], solid=True)
    b.slab([(MX1, -5.10), (MX1 + 1.20, -5.10), (MX1 + 1.20, 1.40), (MX1, 1.40)], -0.15, FY, m["concrete"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[0.02, 0.02, FY, FY])
    # Iron handrails on BOTH sides of the 0.54 m-rise side ramp + landing edge guardrails!
    for hx in (MX1 + 0.08, MX1 + 1.12):
        add_rail(b, (hx, 0.02, -5.10), (hx, FY, 1.40), m["iron"])
    add_rail(b, (MX1 + 1.12, FY, 1.40), (MX1 + 1.12, FY, 3.55), m["iron"])
    add_rail(b, (MX1 + 0.08, FY, 3.55), (MX1 + 1.12, FY, 3.55), m["iron"])

    # --- 6. Added Low Rear West (-Z) Walkable Chapel Wing with Stained-Glass Lancets & Grounded Oak Pews ---
    CH_H = 4.60
    win_zs = (-10.4, -7.5, -4.6)
    for xx, out in ((CX0 + T / 2.0, -1), (CX1 - T / 2.0, 1)):
        b.wall("z", xx, CZ0 + T, CZ1, CH_H, m["siding"],
               gaps=[(z, 1.20, FY + 1.00, FY + 3.20) for z in win_zs], thick=T, bottom=FY)
        for z in win_zs:
            b.box((xx, FY + 1.85, z), (0.06, 1.65, 1.20), m["glass_stain"])
            b.box((xx, FY + 2.92, z), (0.06, 0.55, 1.20), m["glass_amber"])
            b.hit((xx, FY + 2.10, z), (0.16, 2.20, 1.20))
            b.box((xx + out * 0.18, FY + 0.94, z), (0.16, 0.14, 1.40), m["siding_trim"])
    b.box((CCX, (FY + CH_H) / 2.0, CZ0 + T / 2.0), (CW, CH_H - FY, T), m["siding"], solid=True)
    b.gable((CCX, CH_H, CCZ), (CW + 0.5, CD + 0.5), 2.40, m["roof"], ridge="z", ends=m["siding"], solid=True)
    # 10 grounded oak chapel pews (5 rows x 2 sides), each with solid floor-seated end standards!
    for row in range(5):
        pz = -10.0 + row * 1.55
        for px in (CCX - 1.95, CCX + 1.95):
            b.box((px, FY + 0.44, pz), (2.05, 0.08, 0.46), m["pew"], solid=True)
            b.box((px, FY + 0.84, pz + 0.20), (2.05, 0.44, 0.08), m["pew"], solid=True)
            for ex in (-0.98, 0.98):
                b.box((px + ex, FY + 0.44, pz + 0.02), (0.09, 0.88, 0.50), m["pew"], solid=True)
    b.box((CCX, FY + 0.55, -11.70), (1.30, 1.10, 0.80), m["pew"], solid=True)

    # --- 7. Blank Roadside Funeral Home Sign Board (`sign_panel`) Beside Front Steps ---
    SX, SZ = 2.80, 14.95
    for px in (SX - 0.90, SX + 0.90):
        b.box((px, 1.15, SZ), (0.14, 2.30, 0.14), m["siding_trim"], solid=True)
    b.box((SX, 1.65, SZ), (2.00, 1.05, 0.16), m["sage"], solid=True)
    b.box((SX, 1.65, SZ + 0.09), (1.76, 0.84, 0.04), m["sign_panel"])

    notes = (
        "Oxgate Victorian Quarter: Funeral Home (`oxgate_funeral_home`, strictly inside 19.5 x 36.0 m "
        "Main St lot at 19.24 x 28.4 m, centered on x = 0.0, Main St +Z). Grand painted cream-and-sage "
        "Victorian frame mansion with front porch & dual-rail steps, exterior SW octagonal turret "
        "(15.50 m finial, collider strictly outside front hall & clear of parlour window), East "
        "drive-through porte-cochere (3.41 m clear drive lane beside ramp, 4.15 m headroom) with "
        "forest-green awning & 1:12 side ramp (6.50 m run, iron handrails on BOTH sides), low rear West "
        "(-Z) stained-glass chapel wing (leaving rear East corner free for the 7x8 m `kit_carriage_house`) "
        "with 10 grounded oak pews (end standards seated on floor), and blank roadside `sign_panel`. "
        "Walkable front hall and chapel. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_funeral_home", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_funeral_home", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
