"""Oxgate County Fairgrounds (Section I, item 36): Open-Sided Steel Livestock Show Barn
(`kit_show_barn`, exact 20.0 x 60.0 m footprint).

Open-sided galvanized steel portal-frame show barn (`20.0 x 60.0 m`, eaves 4.8 m, ridge 8.4 m
with continuous raised ridge vent cap): concrete show-ring floor with wide 5.6 m central aisle,
rows of tubular-steel livestock pens & gates down BOTH sides (10 pens per side), and a dedicated
livestock wash rack at the North (-Z) end with overhead steel hose-boom rack, tie-rail stanchions,
and concrete splash partition. Completely walkable end-to-end and open along all four sides.

Run with:  python3 art/build.py kit_show_barn
Writes mods/base/models/kit_show_barn.glb and art/data/kit_show_barn.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#a4a097",
    "concrete_wet": "#7d807d",
    "roof": "#b8bfc4",
    "roof_trim": "#2e5c3e",
    "steel": "#454c54",
    "steel_galv": "#8e969e",
    "gate_red": "#9c3830",
    "wood_bed": "#c2a26b",
    "drain": "#2b2f33",
    "sign_panel": "#f2ece0",
}

WX, WZ = 20.0, 60.0
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
EAVES = 4.80
RISE = 3.50  # ridge 8.30 m


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("kit_show_barn")
    b.first = m["roof"]

    # --- 1. Concrete Show-Barn Floor Pad (20 x 60 m) ---
    b.box((0.0, -0.16, 0.0), (WX, 0.48, WZ), m["concrete"], solid=True)
    # Wet concrete wash-rack zone at North (-Z = -29.5..-22.0) with central floor drain grate
    b.box((0.0, 0.09, -25.8), (18.6, 0.04, 7.20), m["concrete_wet"])
    b.box((0.0, 0.11, -25.8), (1.20, 0.04, 6.20), m["drain"])

    # --- 2. Open-Sided Steel Portal Frame Columns, Trusses & Gable Steel Roof ---
    for z in range(-28, 29, 8):
        for sx in (W + 0.25, E - 0.25):
            b.box((sx, EAVES / 2.0, z), (0.28, EAVES, 0.28), m["steel"], solid=True)
        # Exposed steel roof tie-chord & sloped rafter beams across 20 m span
        b.box((0.0, EAVES - 0.10, z), (WX - 0.5, 0.24, 0.22), m["steel"])
        b.beam((W + 0.25, EAVES, z), (0.0, EAVES + RISE - 0.10, z), 0.22, 0.24, m["steel"])
        b.beam((E - 0.25, EAVES, z), (0.0, EAVES + RISE - 0.10, z), 0.22, 0.24, m["steel"])
    # Corrugated metal gable roof slopes (open gables for airflow with green fascia trim!)
    ov_x, ov_z = 0.60, 0.60
    y_tip = EAVES - RISE * (ov_x / (WX / 2.0))
    for sgn in (-1, 1):
        x_tip = sgn * (WX / 2.0 + ov_x)
        pts = [(0.0, N - ov_z), (x_tip, N - ov_z), (x_tip, S + ov_z), (0.0, S + ov_z)] if sgn == 1 else \
              [(x_tip, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_tip, S + ov_z)]
        tops = [EAVES + RISE + 0.18, y_tip + 0.18, y_tip + 0.18, EAVES + RISE + 0.18] if sgn == 1 else \
               [y_tip + 0.18, EAVES + RISE + 0.18, EAVES + RISE + 0.18, y_tip + 0.18]
        b.slab(pts, y_tip, EAVES + RISE + 0.18, m["roof"], solid=True, bottom_y=[t - 0.18 for t in tops], top_y=tops)
    # Raised ridge ventilation monitor cap running full 60 m length (y = 8.4..9.0 m)
    b.box((0.0, EAVES + RISE + 0.55, 0.0), (1.80, 0.18, WZ + 0.80), m["roof_trim"])
    for rz in range(-28, 29, 8):
        for rx in (-0.65, 0.65):
            b.box((rx, EAVES + RISE + 0.30, rz), (0.10, 0.44, 0.10), m["steel"])
    # Gable-end green fascia & blank barn number/name `sign_panel` on South (+Z) gable
    b.box((0.0, EAVES + 0.55, S + 0.08), (14.0, 1.15, 0.18), m["roof_trim"])
    b.box((0.0, EAVES + 0.55, S + 0.20), (8.40, 0.85, 0.06), m["sign_panel"])

    # --- 3. Rows of Steel Livestock Pens & Gates Down BOTH Sides (z = -20..+28, leaving 6.0 m central aisle!) ---
    # West pens: x = -9.4..-3.0 (6.4 m deep); East pens: x = +3.0..+9.4 (6.4 m deep) -> 6.0 m clear show aisle!
    # 10 pens per side (4.8 m each from z = -20.0 to z = +28.0); thin rail colliders + open 1.40 m gate into EVERY pen!
    for sgn in (-1, 1):
        x_in = sgn * 3.00
        x_out = sgn * 9.40
        x_mid = (x_in + x_out) / 2.0
        # Straw/shavings bedding strips inside pens
        b.box((x_mid, 0.10, 4.0), (6.00, 0.06, 47.4), m["wood_bed"])
        # Continuous outer perimeter pen rail (x = ±9.4) with its own thin collider
        for ry in (0.45, 0.85, 1.25):
            b.box((x_out, ry, 4.0), (0.06, 0.06, 48.0), m["steel_galv"])
        b.hit((x_out, 0.68, 4.0), (0.12, 1.36, 48.0))
        # Pen divider rails & vertical posts every 4.8 m, each with its own thin collider
        for k in range(11):
            pz = -20.0 + k * 4.80
            b.box((x_in, 0.68, pz), (0.09, 1.36, 0.09), m["steel"])
            b.box((x_out, 0.68, pz), (0.09, 1.36, 0.09), m["steel"])
            for ry in (0.45, 0.85, 1.25):
                b.box((x_mid, ry, pz), (6.40, 0.06, 0.06), m["steel_galv"])
            b.hit((x_mid, 0.68, pz), (6.40, 1.36, 0.12))
        # Inner aisle pen fronts: 3.40 m fixed red rail + 1.40 m OPEN pen gate swung into pen so EVERY pen is walkable!
        for k in range(10):
            z0 = -20.0 + k * 4.80
            z_gate_post = z0 + 3.40
            b.box((x_in, 0.68, z_gate_post), (0.09, 1.36, 0.09), m["steel"])
            for ry in (0.45, 0.85, 1.25):
                b.box((x_in, ry, z0 + 1.70), (0.06, 0.06, 3.40), m["gate_red"])
                # Swung-open red gate leaf folded cleanly into the pen along the gate post (leaving 1.40 m open entry!)
                b.box((x_in + sgn * 0.68, ry, z_gate_post), (1.34, 0.06, 0.06), m["gate_red"])
            b.hit((x_in, 0.68, z0 + 1.70), (0.12, 1.36, 3.40))
            b.hit((x_in + sgn * 0.68, 0.68, z_gate_post), (1.36, 1.36, 0.12))

    # --- 4. Livestock Wash Rack at North (-Z = -29..-22) End ---
    # Concrete splash wall along north edge + twin tubular steel wash stalls with overhead swing hose booms!
    b.box((0.0, 0.75, -29.2), (16.0, 1.50, 0.28), m["concrete"], solid=True)
    for wx in (-7.2, -3.6, 3.6, 7.2):
        # Wash stall steel divider posts & tie-rails
        b.box((wx, 1.35, -28.6), (0.10, 2.70, 0.10), m["steel_galv"], solid=True)
        b.box((wx, 1.35, -23.4), (0.10, 2.70, 0.10), m["steel_galv"], solid=True)
        b.box((wx, 1.05, -26.0), (0.08, 0.08, 5.20), m["steel_galv"])
        b.box((wx, 2.65, -26.0), (0.08, 0.08, 5.20), m["steel_galv"])
    # Overhead wash-water header pipe spanning all wash bays at y = 2.68 m
    b.box((0.0, 2.68, -26.0), (14.8, 0.10, 0.10), m["steel"])

    notes = (
        "Oxgate County Fairgrounds: Open-Sided Steel Show Barn (`kit_show_barn`, exact 20.0 x 60.0 m, "
        "+Z front, ridge 8.3 m). Galvanized portal-frame gable steel roof with raised ridge vent and "
        "blank South `sign_panel`, wide 6.0 m walkable concrete central show aisle flanked by 20 red-"
        "and-galvanized steel livestock pens (10 per side), and a North (-Z) livestock wash rack with "
        "concrete splash wall, floor drain, steel tie stalls, and overhead water pipe header. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_show_barn", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_show_barn", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 4.0, 0.0)))


if __name__ == "__main__":
    build()
