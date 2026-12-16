"""Oxgate Riverside Park (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 5):
Concrete River Boat Ramp & Courtesy Dock (`kit_boat_ramp`).

Exact specification:
- Concrete ramp into the river: `6.0 m` wide (`x = -3.0..+3.0`), `20.0 m` long (`z = -10.0..+10.0`)
  at exact `1 in 7` slope with the water's edge (`y = 0.0`) at its middle (`z = 0.0`):
  - Landward top (+Z = +10.0): `y = +1.43 m`
  - Water's edge (z = 0.0): `y = 0.00 m`
  - Submerged river toe (-Z = -10.0): `y = -1.43 m`
- Grooved concrete traction ribs down the ramp surface (>= 0.04 m),
- Timber courtesy dock along the East (+X) side supported on round wooden pilings, with mooring
  cleats and a sloped access gangway from the upper bank,
- Car-and-trailer rules sign post (`sign_panel`) beside the top approach on West (-X).
- **STRICT COLLIDER RULE**: ONE seen part AND a collision part (`solid-colonly`) **for the
  concrete ramp ONLY** (dock, piles, grooves, and sign post are visual-only on `b.seen`).

Run with:  python3 art/build.py kit_boat_ramp
Writes mods/base/models/kit_boat_ramp.glb and art/data/kit_boat_ramp.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#aba79d",
    "concrete_wet": "#7d7b74",
    "groove": "#8a867c",
    "curb": "#c4c0b6",
    "dock_wood": "#8f6f4c",
    "pile_wood": "#5c452e",
    "cleat": "#2a2e33",
    "post": "#3d434a",
    "sign_panel": "#f2ece0",
}

RW = 6.00      # 6 m wide ramp
RL = 20.00     # 20 m long at 1 in 7
Y_TOP = 10.0 / 7.0    # +1.4286 m at z = +10.0
Y_BOT = -10.0 / 7.0   # -1.4286 m at z = -10.0


def ramp_y(z):
    return z / 7.0


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.92) for role, c in COLOURS.items()}
    b = Build("kit_boat_ramp")
    b.first = m["concrete"]

    # --- 1. Sloped Concrete Boat Ramp (6 x 20 m at 1:7, SOLID COLLIDER FOR RAMP ONLY!) ---
    # Upper dry half (z = 0.0..+10.0) & lower wet/submerged half (z = -10.0..0.0) both solid!
    pts_hi = [(-RW / 2.0, 0.0), (RW / 2.0, 0.0), (RW / 2.0, 10.0), (-RW / 2.0, 10.0)]
    b.slab(pts_hi, -0.55, Y_TOP, m["concrete"], solid=True,
           bottom_y=[-0.55, -0.55, Y_TOP - 0.55, Y_TOP - 0.55],
           top_y=[0.0, 0.0, Y_TOP, Y_TOP])
    pts_lo = [(-RW / 2.0, -10.0), (RW / 2.0, -10.0), (RW / 2.0, 0.0), (-RW / 2.0, 0.0)]
    b.slab(pts_lo, Y_BOT - 0.55, 0.0, m["concrete_wet"], solid=True,
           bottom_y=[Y_BOT - 0.55, Y_BOT - 0.55, -0.55, -0.55],
           top_y=[Y_BOT, Y_BOT, 0.0, 0.0])

    # Everything below is VISUAL ONLY (`solid=False`) so `solid-colonly` holds ONLY the ramp!
    # Low sloped concrete edge curbs along both sides of ramp
    for cx in (-RW / 2.0 - 0.14, RW / 2.0 + 0.14):
        b.beam((cx, Y_BOT + 0.08, -10.0), (cx, Y_TOP + 0.08, 10.0), 0.28, 0.22, m["curb"])
    # Transverse traction grooves / concrete ribs down the entire 20 m ramp (>= 0.04 m thick!)
    for i in range(25):
        gz = -9.6 + i * 0.80
        gy = ramp_y(gz) + 0.025
        b.box((0.0, gy, gz), (RW - 0.30, 0.04, 0.14), m["groove"])

    # --- 2. Timber Courtesy Dock Along East (+X) Side on Wooden Piles (Visual-Only) ---
    # Level wooden walkway deck at y = +0.55 m (top +0.62 m), x = +3.35..+5.15 (1.8 m wide), z = -8.5..+0.5 (9.0 m long)
    DX, DW = 4.25, 1.80
    D_Y = 0.55
    D_TOP = D_Y + 0.07
    b.box((DX, D_Y, -4.00), (DW, 0.14, 9.00), m["dock_wood"])
    # Plank seam stringers underneath
    for sx in (DX - 0.72, DX + 0.72):
        b.box((sx, D_Y - 0.14, -4.00), (0.14, 0.18, 8.80), m["pile_wood"])
    # Round timber dock pilings driven into riverbed along both level dock edges (protruding 0.9 m above deck as mooring bollards)
    for pz in (-8.1, -5.2, -2.3, 0.35):
        for px in (DX - 0.82, DX + 0.82):
            b.seen.lathe((px, -pz), [(-2.20, 0.16), (D_Y + 0.88, 0.15)], 8, m["pile_wood"])
        if pz < -1.0:
            b.box((DX - 0.76, D_Y + 0.12, pz + 1.4), (0.14, 0.10, 0.34), m["cleat"])
    # Sloped 1:12.2 timber gangway (0.72 m rise over 8.80 m run: z = +0.50 @ y = 0.62 up to z = +9.30 @ y = 1.34)
    GZ0, GZ1 = 0.50, 9.30
    GY0, GY1 = D_TOP, 1.34
    b.slab([(DX - 0.80, GZ0), (DX + 0.80, GZ0), (DX + 0.80, GZ1), (DX - 0.80, GZ1)],
           GY0 - 0.14, GY1, m["dock_wood"],
           bottom_y=[GY0 - 0.14, GY0 - 0.14, GY1 - 0.14, GY1 - 0.14],
           top_y=[GY0, GY0, GY1, GY1])
    # Level top gangway landing apron meeting upper bank (z = +9.30..+10.00 at y = 1.34)
    b.box((DX, GY1 - 0.07, 9.65), (1.60, 0.14, 0.70), m["dock_wood"])
    # Timber gangway handrails on BOTH sides (parallel to gangway at +0.92 m above deck, with mid-rail & posts)
    for hx in (DX - 0.75, DX + 0.75):
        b.beam((hx, GY0 + 0.92, GZ0), (hx, GY1 + 0.92, GZ1), 0.07, 0.07, m["pile_wood"])
        b.beam((hx, GY0 + 0.46, GZ0), (hx, GY1 + 0.46, GZ1), 0.05, 0.05, m["pile_wood"])
        for t in (0.0, 0.25, 0.50, 0.75, 1.0):
            gz = GZ0 + (GZ1 - GZ0) * t
            gy = GY0 + (GY1 - GY0) * t
            b.box((hx, gy + 0.46, gz), (0.08, 0.92, 0.08), m["pile_wood"])

    # --- 3. Car-and-Trailer Launch Sign Post (`sign_panel`) at Top West Approach ---
    SX, SZ = -4.10, 8.80
    SY = ramp_y(SZ)
    b.box((SX, SY + 1.15, SZ), (0.12, 2.40, 0.12), m["post"])
    b.box((SX, SY + 1.95, SZ), (1.10, 0.84, 0.08), m["post"])
    b.box((SX, SY + 1.95, SZ + 0.05), (0.94, 0.68, 0.04), m["sign_panel"])

    notes = (
        "Oxgate Riverside Park: Concrete River Boat Ramp & Courtesy Dock (`kit_boat_ramp`, 6.0 m wide "
        "x 20.0 m long concrete ramp at exact 1 in 7 slope, water's edge y = 0.0 at middle z = 0.0, "
        "landward +Z top y = +1.43 m, submerged -Z toe y = -1.43 m). Transverse traction grooves, "
        "East timber courtesy dock on round pilings with mooring cleats and an 8.80 m 1:12.2 timber "
        "gangway (0.72 m rise) with handrails on BOTH sides, and West car-and-trailer launch sign "
        "post (`sign_panel`). STRICT COLLIDER: `solid-colonly` covers the concrete ramp slab ONLY; "
        "dock, gangway, piles, and sign post are visual-only."
    )
    record = oc.export("kit_boat_ramp", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_boat_ramp", record["size_m"], shots=(("front", 35, 22), ("back", 215, 22)), middle=bl((0.0, 0.5, 0.0)))


if __name__ == "__main__":
    build()
