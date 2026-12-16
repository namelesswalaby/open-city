"""Oxgate Victorian Quarter (Detail Drawing 4, `tools/plan_oxgate_quarter.py` item 6):
Victorian Mansion Funeral Home (`oxgate_funeral_home`, ~19.5 x 29.0 m, Main Street +Z).

One of Main's grandest Victorian frame houses, converted into a funeral home in 1931:
- Grand painted cream-and-sage 2.5-storey Victorian mansion (13.4 x 15.6 m main house, wraparound
  front porch with turned columns and steps/handrails, corner octagonal turret rising to 14.6 m,
  steep dark shingle roof),
- Added East (+X) drive-through porte-cochère (4.4 m clear drive lane x 4.0 m headroom for
  hearses/Borg 220) with a deep forest-green fabric awning projecting to the drive over an
  accessible side chapel door,
- Added low rear (-Z) brick-and-clapboard chapel wing (10.6 x 11.4 m) with stained-glass side
  lancets, oak pews, carpet aisle & lectern,
- Walkable throughout: front reception hall + wide interior arch straight into the rear chapel!
- Blank roadside brass-trimmed `sign_panel` on two posts by the front walk.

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

# Main house centered around x = -2.2 (so East porte-cochere fits cleanly within x = -9.5..+9.8 -> 19.3 m!)
# Main house: x = -8.8..+4.4 (13.2 m), z = -2.0..+12.4 (14.4 m)
# Front porch: z = +12.4..+14.8; Rear chapel wing: x = -7.5..+3.1 (10.6 m), z = -13.6..-2.0 (11.6 m)
# East porte-cochere drive-through: x = +4.4..+9.4 (4.4 m clear inside columns!), z = -1.0..+7.0
MX0, MX1 = -8.80, 4.40
MCX = (MX0 + MX1) / 2.0  # -2.20
MW = MX1 - MX0           # 13.20
MZ0, MZ1 = -2.00, 12.40
MCZ = (MZ0 + MZ1) / 2.0  # +5.20
MD = MZ1 - MZ0           # 14.40
T = 0.34
FY = 0.54                # 3 x 0.18 m front porch steps!
GF_H = 4.10
EAVES = 7.80
RISE = 3.80


def build():
    oc.reset()
    shiny = ("glass", "glass_stain", "glass_amber", "brass")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_funeral_home")
    b.first = m["siding"]

    # --- 1. Stone Foundation Plinths & Hardwood/Carpet Floors (Main House + Rear Chapel) ---
    b.box((MCX, (FY - 0.45) / 2.0, MCZ), (MW + 0.24, FY + 0.45, MD + 0.24), m["stone"], solid=True)
    b.box((MCX, FY + 0.02, MCZ), (MW - 2 * T, 0.04, MD - 2 * T), m["wood_floor"])
    b.box((MCX, FY + 0.045, 0.0), (2.20, 0.03, 24.4), m["carpet"])
    # Rear chapel plinth (x = -7.5..+3.1, z = -13.6..-2.0)
    CX0, CX1 = -7.50, 3.10
    CCX = (CX0 + CX1) / 2.0  # -2.20
    CW = CX1 - CX0           # 10.60
    CZ0, CZ1 = -13.60, -2.00
    CCZ = (CZ0 + CZ1) / 2.0  # -7.80
    CD = CZ1 - CZ0           # 11.60
    b.box((CCX, (FY - 0.45) / 2.0, CCZ), (CW + 0.20, FY + 0.45, CD + 0.20), m["stone"], solid=True)
    b.box((CCX, FY + 0.02, CCZ), (CW - 2 * T, 0.04, CD - 2 * T), m["wood_floor"])

    # --- 2. Ground-Floor Walkable Reception Hall & Open Connections (+Z Front, +X Porte-Cochère, -Z Chapel) ---
    # South (+Z = +12.4) front wall: open double door (x = -2.2, 2.0 x 2.5 m) + parlor bay windows
    b.wall("x", MZ1 - T / 2.0, MX0, MX1, GF_H, m["siding"],
           gaps=[(-6.0, 2.20, FY + 0.70, FY + 2.55), (MCX, 2.00, FY, FY + 2.50), (1.6, 2.20, FY + 0.70, FY + 2.55)],
           thick=T, bottom=FY)
    for wx in (-6.0, 1.6):
        b.box((wx, FY + 1.625, MZ1 - T / 2.0), (2.20, 1.85, 0.08), m["glass"])
        b.hit((wx, FY + 1.625, MZ1 - T / 2.0), (2.20, 1.85, 0.18))
        b.box((wx, FY + 0.64, MZ1 + 0.06), (2.44, 0.14, 0.18), m["siding_trim"])
        b.box((wx, FY + 2.62, MZ1 + 0.06), (2.46, 0.16, 0.18), m["siding_trim"])
    for sgn in (-1, 1):
        b.box((MCX + sgn * 0.94, FY + 1.25, MZ1 - T - 0.48), (0.08, 2.46, 0.92), m["door"])
    # East (+X = +4.4) wall facing porte-cochère: OPEN side chapel/hearse door at z = +2.5 (1.80 x 2.45 m)!
    b.wall("z", MX1 - T / 2.0, MZ0, MZ1, GF_H, m["siding"],
           gaps=[(2.50, 1.80, FY, FY + 2.45), (8.20, 1.60, FY + 0.80, FY + 2.50)], thick=T, bottom=FY)
    b.box((MX1 - T / 2.0, FY + 1.65, 8.20), (0.08, 1.70, 1.60), m["glass"])
    b.hit((MX1 - T / 2.0, FY + 1.65, 8.20), (0.18, 1.70, 1.60))
    # West (-X) wall & North (-Z = -2.0) interior wall with WIDE OPEN ARCHWAY (3.2 x 3.0 m) into Rear Chapel!
    b.box((MX0 + T / 2.0, (FY + GF_H) / 2.0, MCZ), (T, GF_H - FY, MD), m["siding"], solid=True)
    b.wall("x", MZ0 + T / 2.0, MX0, MX1, GF_H, m["plaster"],
           gaps=[(MCX, 3.20, FY, FY + 3.00)], thick=T, bottom=FY)
    # Reception desk & guest register lectern in front hall
    b.box((-6.40, FY + 0.50, 6.20), (2.20, 1.00, 1.10), m["pew"], solid=True)

    # --- 3. Upper 1.5 Storeys (y = 4.10..7.80 m) + Steep Victorian Roof + SW Octagonal Turret (to 14.6 m!) ---
    b.box((MCX, (GF_H + EAVES) / 2.0, MCZ), (MW, EAVES - GF_H, MD), m["siding"], solid=True)
    b.box((MCX, EAVES + 0.10, MCZ), (MW + 0.70, 0.24, MD + 0.70), m["siding_trim"])
    b.gable((MCX, EAVES, MCZ), (MW, MD), RISE, m["roof"], ridge="z", ends=m["siding"], solid=True)
    # Cross-gable dormer on East/West for authentic Victorian massing
    b.gable((MCX, EAVES, MCZ + 0.5), (MW + 0.8, 7.20), 3.30, m["roof"], ridge="x", ends=m["siding"], solid=True)
    # Upstairs Victorian shuttered windows on +Z & +X
    for wx in (-5.4, -2.2, 1.4):
        b.box((wx, 5.95, MZ1 + 0.06), (1.35, 1.95, 0.12), m["glass"])
        b.box((wx, 4.92, MZ1 + 0.10), (1.56, 0.14, 0.18), m["siding_trim"])
        b.box((wx, 6.98, MZ1 + 0.10), (1.58, 0.16, 0.18), m["siding_trim"])
        for sgn in (-1, 1):
            b.box((wx + sgn * 0.86, 5.95, MZ1 + 0.08), (0.34, 1.95, 0.08), m["sage"])
    # Grand SW Corner Octagonal Victorian Turret (grounded stone base -0.35..+0.54, sage shaft, dark conical roof to 14.6 m!)
    TX, TZ = -8.60, 11.80
    b.seen.lathe((TX, -TZ), [(-0.35, 2.34), (FY, 2.34)], 8, m["stone"])
    b.seen.lathe((TX, -TZ), [(FY, 2.25), (9.60, 2.25), (9.80, 2.55), (14.55, 0.06)], 8, m["sage"])
    b.hit((TX, 4.80, TZ), (4.20, 9.60, 4.20))
    b.seen.lathe((TX, -TZ), [(9.65, 2.58), (14.65, 0.04)], 8, m["roof"])
    b.box((TX, 15.10, TZ), (0.14, 0.90, 0.14), m["brass"])  # finial spire

    # --- 4. Wraparound Front Porch (+Z = +12.4..+14.8) with Turned Columns, Railings & 3 Steps ---
    b.box((MCX + 0.8, FY / 2.0, MZ1 + 1.25), (11.60, FY, 2.50), m["stone"], solid=True)
    b.box((MCX + 0.8, 3.65, MZ1 + 1.35), (12.00, 0.28, 2.75), m["roof"], solid=True)
    b.box((MCX + 0.8, 3.45, MZ1 + 2.62), (11.80, 0.24, 0.18), m["siding_trim"])
    for px in (-6.6, -3.5, -0.9, 1.8, 4.1):
        b.box((px, FY + 1.48, MZ1 + 2.32), (0.20, 2.95, 0.20), m["siding_trim"], solid=True)
    # Front steps (3 x 0.18 m) & iron handrails
    for k in range(3):
        sy = FY - (k + 1) * 0.18
        if sy > 0.01:
            b.box((MCX, sy / 2.0, MZ1 + 2.50 + (k + 0.5) * 0.36), (2.60, sy, 0.38), m["concrete"], solid=True)
    for hx in (MCX - 1.24, MCX + 1.24):
        b.beam((hx, FY + 0.92, MZ1 + 2.45), (hx, 0.96, MZ1 + 3.55), 0.05, 0.05, m["iron"])
        b.box((hx, 0.48, MZ1 + 3.55), (0.06, 0.96, 0.06), m["iron"])

    # --- 5. Added East (+X) Drive-Through Porte-Cochère & Forest-Green Awning to Drive! ---
    # Clear drive-through lane x = +4.8..+9.4 (4.6 m wide!) x y = 0..4.15 m tall!
    b.box((7.20, 4.45, 3.00), (5.60, 0.48, 7.60), m["siding_trim"], solid=True)
    b.gable((7.20, 4.68, 3.00), (5.60, 7.60), 1.45, m["roof"], ridge="z", ends=m["siding"], solid=True)
    for pz in (-0.30, 6.30):
        b.box((9.65, 2.15, pz), (0.52, 4.30, 0.52), m["siding_trim"], solid=True)
        b.box((9.65, 0.55, pz), (0.68, 1.10, 0.68), m["stone"], solid=True)
    # Deep forest-green fabric awning projecting from East door toward drive + gentle 1:12 side access ramp!
    b.slab([(MX1, 1.20), (MX1 + 1.55, 1.20), (MX1 + 1.55, 3.80), (MX1, 3.80)], 2.65, 3.35, m["awning"],
           bottom_y=[3.15, 2.65, 2.65, 3.15], top_y=[3.35, 2.85, 2.85, 3.35])
    # Accessible 1:12 side ramp from drive up to East side chapel door (landing z=1.5..3.5, ramp z=-5.0..+1.5 -> 6.5 m run for 0.54 m rise = exact 1:12!)
    b.box((MX1 + 0.70, FY / 2.0, 2.50), (1.40, FY, 2.20), m["concrete"], solid=True)
    b.slab([(MX1 + 0.10, -5.00), (MX1 + 1.35, -5.00), (MX1 + 1.35, 1.48), (MX1 + 0.10, 1.48)], -0.15, FY, m["concrete"], solid=True,
           bottom_y=[-0.15] * 4, top_y=[0.02, 0.02, FY, FY])

    # --- 6. Added Low Rear (-Z) Walkable Chapel Wing with Stained-Glass Lancets & Oak Pews ---
    CH_H = 4.60
    win_zs = (-11.0, -7.8, -4.6)
    for xx, out in ((CX0 + T / 2.0, -1), (CX1 - T / 2.0, 1)):
        b.wall("z", xx, CZ0 + T, CZ1, CH_H, m["siding"],
               gaps=[(z, 1.25, FY + 1.00, FY + 3.20) for z in win_zs], thick=T, bottom=FY)
        for z in win_zs:
            b.box((xx, FY + 1.85, z), (0.06, 1.65, 1.25), m["glass_stain"])
            b.box((xx, FY + 2.92, z), (0.06, 0.55, 1.25), m["glass_amber"])
            b.hit((xx, FY + 2.10, z), (0.16, 2.20, 1.25))
            b.box((xx + out * 0.18, FY + 0.94, z), (0.16, 0.14, 1.45), m["siding_trim"])
    b.box((CCX, (FY + CH_H) / 2.0, CZ0 + T / 2.0), (CW, CH_H - FY, T), m["siding"], solid=True)
    b.gable((CCX, CH_H, CCZ), (CW + 0.5, CD + 0.5), 2.80, m["roof"], ridge="z", ends=m["siding"], solid=True)
    # 5 rows of oak chapel pews flanking central crimson aisle + front floral dais & lectern!
    for row in range(5):
        pz = -10.2 + row * 1.65
        for px in (CCX - 2.65, CCX + 2.65):
            b.box((px, FY + 0.44, pz), (2.80, 0.08, 0.46), m["pew"], solid=True)
            b.box((px, FY + 0.84, pz + 0.20), (2.80, 0.44, 0.08), m["pew"], solid=True)
    b.box((CCX, FY + 0.55, -12.30), (1.40, 1.10, 0.85), m["pew"], solid=True)

    # --- 7. Blank Roadside Funeral Home Sign Board (`sign_panel`) on Two Posts ---
    SX, SZ = 3.20, 15.80
    for px in (SX - 0.95, SX + 0.95):
        b.box((px, 1.15, SZ), (0.14, 2.30, 0.14), m["siding_trim"], solid=True)
    b.box((SX, 1.65, SZ), (2.10, 1.10, 0.16), m["sage"], solid=True)
    b.box((SX, 1.65, SZ + 0.09), (1.84, 0.88, 0.04), m["sign_panel"])

    notes = (
        "Oxgate Victorian Quarter: Funeral Home (`oxgate_funeral_home`, ~19.5 x 29.0 m, Main St +Z). "
        "Grand painted cream-and-sage Victorian frame mansion with wraparound front porch, octagonal "
        "SW turret (15.5 m), East drive-through porte-cochere (4.6 m clear lane, 4.15 m headroom) "
        "with forest-green awning & 1:12 side ramp, low rear (-Z) stained-glass chapel wing with "
        "oak pews, and blank roadside `sign_panel`. Walkable front hall and chapel. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_funeral_home", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_funeral_home", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
