"""Oxgate Landmark: Railroad Freight House (60.00 x 15.00 m), single-storey brick freight depot
with boxcar-height loading platforms along both long sides under wide overhanging eaves.

Run with:  python3 art/build.py oxgate_freight_house
Writes mods/base/models/oxgate_freight_house.glb and art/data/oxgate_freight_house.json.

A classic 1900s Midwest railroad freight transfer house alongside Oxgate's tracks:
  * Footprint: 60.00 m long along X (-30.00 .. +30.00) by 15.00 m wide along Z (-7.50 .. +7.50).
  * Main brick freight shed (56.00 x 10.20 m) flanked along BOTH long sides (+Z truck side and
    -Z railcar side) by 2.40 m wide boxcar-height loading platforms (y = 1.08 m) edged with heavy
    timber rub-rails and reached via walkable stairs and a hand-truck ramp at the ends.
  * Wide sweeping overhanging gable roof eaves (60.4 x 15.4 m, ridge 7.60 m) supported on heavy
    angled timber eave brackets every 5 m, sheltering both loading platforms from weather.
  * Six 2.80 x 2.70 m sliding-door freight bays along each long side on black iron tracks (three
    wide open on each side with slid-aside wooden freight doors so you can walk straight through
    from truck dock to track dock), plus an east-end freight agent's office with blank sign board
    (`sign_panel`), chimney, and walkable plank interior with stacked crates and freight scale.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Zero on ground at centre.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8d4739",
    "brick_dark": "#6b342a",
    "limestone": "#cfc7b7",
    "concrete": "#929088",
    "platform": "#8a7f70",
    "timber": "#69492c",
    "timber_dark": "#4e3520",
    "door": "#4c5a4d",
    "iron": "#282c30",
    "roof": "#3a4046",
    "roof_rib": "#2c3136",
    "glass": "#23343e",
    "trim": "#e8e0cf",
    "sign_panel": "#eee7d6",
    "crate": "#a37b4b",
    "crate_dark": "#7f5d35",
    "dark": "#1b1d1f",
}

WX, WZ = 60.00, 15.00
W, E = -WX / 2, WX / 2             # -30.00 .. +30.00
N, S = -WZ / 2, WZ / 2             # -7.50 .. +7.50
BW, BE = -28.00, 28.00             # 56.00 m enclosed brick freight shed
BN, BS = -5.10, 5.10               # 10.20 m enclosed width (+ 2.40 m platforms each side = 15.00 m!)
T = 0.36

PLAT_Y = 1.08                      # Classic boxcar/truck loading dock height (6 x 0.18 m steps)
EAVE_Y = 4.65
RIDGE_Y = 7.65


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role == "glass" else 0.89) for role, c in COLOURS.items()}
    b = Build("oxgate_freight_house")
    b.first = m["brick"]

    # --- Full-Site Raised Concrete Freight Dock & Both Long Loading Platforms (-0.45 .. +1.08 m) ---
    # Main platform base under shed & both long sides (56 m long x 15.0 m wide, plus 2 m end platforms!)
    b.box((0.0, (PLAT_Y - 0.45) / 2, 0.0), (WX - 4.00, PLAT_Y + 0.45, WZ), m["concrete"], solid=True)
    # Heavy-timber loading dock rub-rails along BOTH 56 m long edges (+Z and -Z)
    for sgn, zf in ((-1, N), (1, S)):
        b.box((0.0, PLAT_Y - 0.10, zf + sgn * 0.04), (WX - 4.00, 0.24, 0.18), m["timber_dark"], solid=True)
        b.box((0.0, PLAT_Y + 0.014, zf - sgn * 1.20), (WX - 4.00, 0.028, 2.30), m["platform"])
    # Walkable heavy-timber interior freight floor
    b.box((0.0, PLAT_Y + 0.015, 0.0), (BE - BW - 2 * T, 0.03, BS - BN - 2 * T), m["timber"])

    # --- End Access Stairs & Smooth Hand-Truck Ramps at West (-30..-28) & East (+28..+30) Ends! ---
    # East End (+28 .. +30): 6 walkable concrete steps along +Z side + end landing
    b.box((BE + 1.00, (PLAT_Y - 0.45) / 2, 0.0), (2.00, PLAT_Y + 0.45, BS - BN), m["concrete"], solid=True)
    for k in range(6):
        st = PLAT_Y - k * 0.18
        b.box((BE + 1.00, st / 2, BS + k * 0.36 + 0.18), (1.90, st, 0.36), m["concrete"], solid=True)
        b.box((BE + 1.00, st / 2, BN - k * 0.36 - 0.18), (1.90, st, 0.36), m["concrete"], solid=True)
    # West End (-30 .. -28): smooth walkable hand-truck concrete ramp rising 0 -> 1.08 m along Z!
    b.box((BW - 1.00, (PLAT_Y - 0.45) / 2, -2.50), (2.00, PLAT_Y + 0.45, 5.20), m["concrete"], solid=True)
    b.slab([(BW - 1.96, 7.20), (BW - 0.04, 7.20), (BW - 0.04, 0.10), (BW - 1.96, 0.10)],
           0.0, 0.0, m["concrete"], solid=True,
           top_y=[0.02, 0.02, PLAT_Y, PLAT_Y], bottom_y=[-0.20, -0.20, -0.20, -0.20])

    # --- Long Brick Freight Walls (+Z = +5.10 & -Z = -5.10): 6 Freight Door Bays + Office Windows ---
    door_xs = (-22.5, -15.0, -7.5, 0.0, 7.5, 15.0)
    open_xs = (-15.0, 0.0, 15.0)
    off_xs = (21.5, 25.0)
    for sgn, zf in ((-1, BN), (1, BS)):
        gaps = [(dx, 2.80, PLAT_Y, PLAT_Y + 2.70) for dx in door_xs]
        gaps += [(ox, 1.35, PLAT_Y + 0.90, PLAT_Y + 2.55) for ox in off_xs]
        b.wall("x", zf - sgn * (T / 2), BW, BE, EAVE_Y, m["brick"], gaps=gaps, thick=T, bottom=PLAT_Y)
        # Freight door overhead iron sliding rails, lintels & open/closed wooden freight doors!
        for dx in door_xs:
            b.box((dx, PLAT_Y + 2.82, zf + sgn * 0.05), (3.16, 0.22, 0.16), m["limestone"])
            # Black iron sliding-door track extending right (+X) so open doors slide cleanly aside
            b.box((dx + 1.25, PLAT_Y + 2.94, zf + sgn * 0.12), (5.60, 0.09, 0.08), m["iron"])
            if dx in open_xs:
                # Slid open to the right (+2.85 m) so the 2.80 x 2.70 m bay is wide open!
                b.box((dx + 2.88, PLAT_Y + 1.36, zf + sgn * 0.08), (2.78, 2.68, 0.09), m["door"])
                b.box((dx + 2.88, PLAT_Y + 1.36, zf + sgn * 0.13), (2.78, 0.10, 0.04), m["timber_dark"])
                b.box((dx + 2.88, PLAT_Y + 2.10, zf + sgn * 0.13), (1.80, 0.72, 0.04), m["glass"])
            else:
                # Closed wooden sliding freight door sitting flush in the opening
                b.box((dx, PLAT_Y + 1.36, zf - sgn * 0.10), (2.80, 2.70, 0.10), m["door"], solid=True)
                b.box((dx, PLAT_Y + 1.36, zf + sgn * 0.02), (2.80, 0.10, 0.06), m["timber_dark"])
                b.box((dx, PLAT_Y + 2.10, zf + sgn * 0.02), (1.80, 0.72, 0.05), m["glass"])
        # East freight agent's office sash windows
        for ox in off_xs:
            b.box((ox, PLAT_Y + 1.72, zf - sgn * (T / 2)), (1.35, 1.65, 0.05), m["glass"])
            b.hit((ox, PLAT_Y + 1.72, zf - sgn * (T / 2)), (1.35, 1.65, 0.12))
            b.box((ox, PLAT_Y + 0.84, zf + sgn * 0.06), (1.55, 0.12, 0.16), m["limestone"])
            b.box((ox, PLAT_Y + 2.62, zf + sgn * 0.05), (1.58, 0.16, 0.14), m["limestone"])
            b.box((ox, PLAT_Y + 1.72, zf - sgn * 0.05), (1.35, 0.05, 0.04), m["trim"])
            b.box((ox, PLAT_Y + 1.72, zf - sgn * 0.05), (0.05, 1.65, 0.04), m["trim"])

    # --- West (-28.0) & East (+28.0) Brick End Walls: Freight Office Entry & Blank Depot Name Board ---
    # West end wall: solid brick with high gable vent
    b.box((BW + T / 2, (PLAT_Y + EAVE_Y) / 2, 0.0), (T, EAVE_Y - PLAT_Y, BS - BN), m["brick"], solid=True)
    # East end wall: open freight office doorway (1.15 x 2.25 m) + flanking office windows + BLANK sign board!
    b.wall("z", BE - T / 2, BN, BS, EAVE_Y, m["brick"],
           gaps=[(0.0, 1.15, PLAT_Y, PLAT_Y + 2.25), (-2.80, 1.25, PLAT_Y + 0.90, PLAT_Y + 2.50),
                 (2.80, 1.25, PLAT_Y + 0.90, PLAT_Y + 2.50)],
           thick=T, bottom=PLAT_Y)
    b.box((BE + 0.06, PLAT_Y + 2.34, 0.0), (0.16, 0.18, 1.40), m["limestone"])
    b.box((BE - T - 0.50, PLAT_Y + 1.11, 0.50), (0.94, 2.20, 0.06), m["door"])
    for oz in (-2.80, 2.80):
        b.box((BE - T / 2, PLAT_Y + 1.70, oz), (0.05, 1.60, 1.25), m["glass"])
        b.hit((BE - T / 2, PLAT_Y + 1.70, oz), (0.12, 1.60, 1.25))
        b.box((BE + 0.06, PLAT_Y + 0.84, oz), (0.16, 0.12, 1.45), m["limestone"])
        b.box((BE + 0.05, PLAT_Y + 2.56, oz), (0.14, 0.16, 1.48), m["limestone"])
    # Blank depot name signboard mounted cleanly on East gable end (`sign_panel`)
    b.box((BE + 0.08, 4.40, 0.0), (0.12, 0.82, 5.20), m["sign_panel"])
    b.box((BE + 0.05, 4.40, 0.0), (0.10, 0.96, 5.38), m["timber_dark"])

    # --- Wide Overhanging Gable Roof (60.4 x 15.4 m sheltering BOTH long platforms!) & Heavy Eave Brackets ---
    # Brick gable end triangles over the 56 x 10.2 m shed
    b.gable((0.0, EAVE_Y, 0.0), (BE - BW, BS - BN), RIDGE_Y - EAVE_Y - 0.12, m["brick"], ridge="x", ends=m["brick"])
    # Wide sweeping sloped roof planes reaching out over BOTH 2.40 m loading platforms (z = +-7.70 m!)
    ROOF_W = WX / 2 + 0.25             # +-30.25 m
    ROOF_Z = WZ / 2 + 0.25             # +-7.75 m
    ROOF_EAVE_Y = 3.88                 # Sweeps gently down from ridge 7.65 over the 7.75 m half-span!
    b.slab([(-ROOF_W, ROOF_Z), (ROOF_W, ROOF_Z), (ROOF_W, 0.0), (-ROOF_W, 0.0)],
           ROOF_EAVE_Y, ROOF_EAVE_Y, m["roof"], solid=True,
           top_y=[ROOF_EAVE_Y + 0.18, ROOF_EAVE_Y + 0.18, RIDGE_Y + 0.18, RIDGE_Y + 0.18],
           bottom_y=[ROOF_EAVE_Y, ROOF_EAVE_Y, RIDGE_Y, RIDGE_Y])
    b.slab([(-ROOF_W, 0.0), (ROOF_W, 0.0), (ROOF_W, -ROOF_Z), (-ROOF_W, -ROOF_Z)],
           ROOF_EAVE_Y, ROOF_EAVE_Y, m["roof"], solid=True,
           top_y=[RIDGE_Y + 0.18, RIDGE_Y + 0.18, ROOF_EAVE_Y + 0.18, ROOF_EAVE_Y + 0.18],
           bottom_y=[RIDGE_Y, RIDGE_Y, ROOF_EAVE_Y, ROOF_EAVE_Y])
    b.box((0.0, RIDGE_Y + 0.22, 0.0), (ROOF_W * 2 + 0.10, 0.14, 0.30), m["roof_rib"])
    # Heavy diagonal timber eave brackets supporting the wide platform eaves every 5.0 m on BOTH sides!
    for bx in [-27.5 + k * 5.0 for k in range(12)]:
        for sgn, zf in ((-1, BN), (1, BS)):
            b.beam((bx, 3.05, zf), (bx, ROOF_EAVE_Y + 0.06, zf + sgn * 2.25), 0.18, 0.22, m["timber_dark"])
            b.box((bx, ROOF_EAVE_Y + 0.10, zf + sgn * 1.15), (0.18, 0.18, 2.35), m["timber"])
    # Brick freight-office stove chimney rising cleanly on the east end
    b.box((23.00, 7.20, -2.00), (0.96, 3.80, 0.96), m["brick_dark"], solid=True)
    b.box((23.00, 9.16, -2.00), (1.16, 0.18, 1.16), m["limestone"])

    # --- Walkable Freight Shed Interior: Overhead Timber Trusses & Stacked Crates ---
    for tx in (-20.0, -10.0, 0.0, 10.0, 19.0):
        b.box((tx, EAVE_Y - 0.15, 0.0), (0.24, 0.30, BS - BN - 0.72), m["timber_dark"])
    # Freight office partition at x = +19.0 with wide open doorway into the freight shed
    b.wall("z", 19.00, BN + T, BS - T, EAVE_Y - 0.15, m["timber"],
           gaps=[(0.0, 1.60, PLAT_Y, PLAT_Y + 2.35)], thick=0.22, bottom=PLAT_Y)
    # Stacked freight crates tucked neatly between open cross-passages (never blocking open doors!)
    for cx, cz in ((-22.5, 2.2), (-7.5, -2.2), (7.5, 2.2), (-7.5, 2.2)):
        b.box((cx, PLAT_Y + 0.60, cz), (2.00, 1.20, 1.80), m["crate"], solid=True)
        b.box((cx + 0.10, PLAT_Y + 1.60, cz), (1.35, 0.82, 1.35), m["crate_dark"], solid=True)

    notes = (
        "Oxgate Railroad Freight House (60.00 x 15.00 m overall footprint; wide overhanging gable "
        "roof 60.5 x 15.5 m, ridge 7.83 m). Single-storey red-brick freight depot (56.0 x 10.2 m) "
        "flanked along BOTH long sides (+Z truck side and -Z railcar side) by 2.40 m wide boxcar-height "
        "loading platforms (1.08 m high) with timber rub-rails, walkable end stairs and a hand-truck "
        "ramp, and wide overhanging eaves supported by heavy diagonal timber brackets. Six sliding "
        "freight door bays per side (three wide open on each side for straight-through walking), east "
        "freight agent's office with blank sign board (`sign_panel`), and walkable plank interior "
        "with crates. Zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("oxgate_freight_house", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_freight_house", record["size_m"], shots=(("front", 28, 18), ("back", 208, 18)), middle=bl((0, 4.2, 0.0)))


if __name__ == "__main__":
    build()
