"""Oxgate Beepis Cereal Works (Detail Drawing 2, `tools/plan_oxgate_works.py` label `boiler`):
Boiler House (`oxgate_beepis_boiler_house`, exact 99.0 x 38.5 m drawing footprint).

Chosen: Built to fit inside `x = -7439..-7340 (99.0 m)`, `z = 7381.5..7420.0 (38.5 m)` from
`tools/plan_oxgate_works.py`. The tall brick boiler hall occupies the West/center (`x = -48.5..+22.0`),
with big arched industrial windows along both long sides, a raised roof monitor, a heavy steel
coal bunker and inclined enclosed coal conveyor climbing up its East side (`x = +22..+44`), leaving
clear yard space on the East end for `kit_smokestack` (`octagon(-7320, 7400, 5)` directly east!).
At the West (-X) end, the insulated main steam pipe's first span projects West at y = 6.5 m on
steel trestles toward Mill Street (`conveyors`: `[-7465, 7400]` to `[-7435, 7400]`).

Run with:  python3 art/build.py oxgate_beepis_boiler_house
Writes mods/base/models/oxgate_beepis_boiler_house.glb and art/data/oxgate_beepis_boiler_house.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#874135",
    "brick_dark": "#652f25",
    "limestone": "#cbc4b5",
    "concrete": "#98948b",
    "roof": "#3d4146",
    "steel": "#495057",
    "steel_light": "#788088",
    "steel_dark": "#2d3238",
    "pipe": "#b8bcc0",
    "coal": "#242628",
    "glass": "#283a47",
    "door": "#404850",
    "sign_panel": "#efeae0",
}

# Drawing footprint 99.0 x 38.5 m (x = -49.5..+49.5, z = -19.25..+19.25)
# Boiler hall occupies x = -48.5..+21.5 (70.0 m long) x z = -16.5..+16.5 (33.0 m wide), height 16.5 m
# Coal bunker + inclined conveyor on East (+21.5..+42.0), leaving room on East side for `kit_smokestack`!
# Steam pipe first span projects West (-X) from x = -48.5 out to x = -54.5 at y = 6.8 m toward Mill Street!
HX0, HX1 = -48.5, 21.5
HCX = (HX0 + HX1) / 2.0
HW = HX1 - HX0  # 70.0 m
HZ0, HZ1 = -16.5, 16.5
HD = HZ1 - HZ0  # 33.0 m
H_WALL = 16.20


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role in ("glass", "pipe") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_boiler_house")
    b.first = m["brick"]

    # --- 1. Tall Brick Boiler Hall ---
    b.box((HCX, 0.35, 0.0), (HW + 0.60, 1.70, HD + 0.60), m["concrete"], solid=True)
    b.box((HCX, (1.20 + H_WALL) / 2.0, 0.0), (HW, H_WALL - 1.20, HD), m["brick"], solid=True)
    # Brick parapet + limestone cornice + dark roof slab + clerestory roof monitor
    b.box((HCX, H_WALL + 0.50, 0.0), (HW + 0.50, 0.42, HD + 0.50), m["limestone"])
    b.box((HCX, H_WALL + 0.76, 0.0), (HW - 1.20, 0.30, HD - 1.20), m["roof"], solid=True)
    b.box((HCX, H_WALL + 1.05, HZ0 + 0.32), (HW, 0.90, 0.64), m["brick_dark"])
    b.box((HCX, H_WALL + 1.05, HZ1 - 0.32), (HW, 0.90, 0.64), m["brick_dark"])
    b.box((HX0 + 0.32, H_WALL + 1.05, 0.0), (0.64, 0.90, HD), m["brick_dark"])
    b.box((HX1 - 0.32, H_WALL + 1.05, 0.0), (0.64, 0.90, HD), m["brick_dark"])
    # Tall roof monitor (y = 16.5..19.4 m)
    b.box((HCX, 17.85, 0.0), (HW - 10.0, 2.70, 11.0), m["steel"], solid=True)
    b.box((HCX, 19.35, 0.0), (HW - 9.0, 0.30, 11.8), m["roof"])
    for mz in (-5.56, 5.56):
        b.box((HCX, 17.95, mz), (HW - 12.0, 1.45, 0.12), m["glass"])

    # --- 2. Big Arched Industrial Windows & Brick Pilasters on Both Long Faces (+Z & -Z) ---
    for i in range(8):
        px = HX0 + 3.5 + i * 9.0
        for sz, out in ((HZ0, -1), (HZ1, 1)):
            b.box((px, H_WALL / 2.0, sz + out * 0.22), (1.10, H_WALL - 0.6, 0.44), m["brick_dark"])
        if i < 7:
            wx = px + 4.5
            for sz, out in ((HZ0, -1), (HZ1, 1)):
                # Tall 4.6 x 9.8 m arched industrial window bay
                b.box((wx, 8.20, sz + out * 0.08), (4.60, 9.20, 0.14), m["glass"])
                # Stepped limestone arch crown & keystone + sill
                b.box((wx, 3.52, sz + out * 0.14), (4.95, 0.24, 0.28), m["limestone"])
                b.box((wx, 12.90, sz + out * 0.14), (4.20, 0.36, 0.26), m["limestone"])
                b.box((wx, 13.30, sz + out * 0.14), (2.90, 0.34, 0.26), m["limestone"])
                b.box((wx, 13.68, sz + out * 0.16), (0.85, 0.56, 0.32), m["limestone"])
                # Dark steel industrial window mullions (>= 0.08 m)
                for mx in (-1.50, 0.0, 1.50):
                    b.box((wx + mx, 8.20, sz + out * 0.14), (0.10, 9.20, 0.08), m["steel_dark"])
                for my in (5.4, 7.6, 9.8, 11.8):
                    b.box((wx, my, sz + out * 0.14), (4.60, 0.10, 0.08), m["steel_dark"])

    # Large industrial roll-up service door + blank `sign_panel` on South (+Z) face
    b.box((HX0 + 8.0, 2.30, HZ1 + 0.10), (3.80, 4.40, 0.18), m["door"])
    b.box((HCX, 15.10, HZ1 + 0.48), (18.0, 1.40, 0.14), m["sign_panel"])

    # --- 3. External Coal Bunker & Inclined Steel Conveyor on East (+X) Side ---
    # Concrete coal pit & black coal heap at x = +35..+44, z = -12..-2 (leaving SE/E apron clear for smokestack!)
    b.box((39.5, 1.60, -7.0), (9.0, 3.20, 10.0), m["concrete"], solid=True)
    b.box((39.5, 3.45, -7.0), (7.6, 1.20, 8.4), m["coal"])
    # Elevated steel coal bunker attached to East wall (x = +21.5..+28.5, y = 7.5..15.2, z = -11..-3)
    b.box((25.0, 11.60, -7.0), (7.0, 7.20, 8.0), m["steel"], solid=True)
    b.box((25.0, 15.40, -7.0), (7.4, 0.36, 8.4), m["steel_dark"])
    for sx in (22.2, 27.8):
        for sz in (-10.4, -3.6):
            b.box((sx, 4.00, sz), (0.50, 8.00, 0.50), m["steel_dark"], solid=True)
    # Inclined enclosed steel coal conveyor climbing from coal hopper (+39.5, 3.2) up to top of bunker (+25.5, 14.2)
    b.beam((39.5, 3.40, -7.0), (25.5, 14.20, -7.0), 1.80, 1.80, m["steel_light"], solid=True)
    # Conveyor support trestle bents
    b.box((33.0, 4.20, -7.0), (0.45, 8.40, 2.40), m["steel_dark"], solid=True)
    # Large steel flue breeching duct stub at East wall (+21.5..+27.5, y = 4.2..7.2, z = +5.5) toward `kit_smokestack`!
    b.box((24.5, 5.80, 5.50), (6.40, 3.20, 3.60), m["steel_dark"], solid=True)
    b.box((27.0, 2.10, 5.50), (0.60, 4.20, 3.20), m["concrete"], solid=True)

    # --- 4. Main Steam Pipe's First Span Leaving West (-X) Toward Mill Street! ---
    # Horizontal insulated steam main at y = 7.0 m, z = +0.5 m, running from West wall (x = -48.5) to x = -55.5!
    b.beam((-48.0, 7.00, 0.50), (-55.5, 7.00, 0.50), 1.15, 1.15, m["pipe"], solid=True)
    b.beam((-48.0, 5.70, 0.50), (-55.5, 5.70, 0.50), 0.55, 0.55, m["pipe"])
    # Steel pipe-bridge support gantry at x = -53.5 (leaving clear headroom y = 5.2 m underneath!)
    for pz in (-0.85, 1.85):
        b.box((-53.5, 3.80, pz), (0.36, 7.60, 0.36), m["steel_dark"], solid=True)
    b.box((-53.5, 5.20, 0.50), (0.36, 0.32, 3.10), m["steel_dark"])
    b.box((-53.5, 7.60, 0.50), (0.36, 0.32, 3.10), m["steel_dark"])
    # Pipe flange rings
    for fx in (-49.8, -52.2, -54.8):
        b.box((fx, 7.00, 0.50), (0.18, 1.42, 1.42), m["steel"])

    notes = (
        "Oxgate Beepis Cereal Works: Boiler House (`oxgate_beepis_boiler_house`, fits exact 99.0 x "
        "38.5 m rectangle in `tools/plan_oxgate_works.py` label `boiler`). Tall 16.5 m brick hall "
        "(19.5 m roof monitor) with 7 big arched steel-sash industrial windows along both +Z and -Z "
        "walls, external steel coal bunker & inclined coal conveyor on the East side leaving clear "
        "space and a flue breeching duct stub for `kit_smokestack` to the East, plus the insulated "
        "main steam pipe's first span projecting West (-X) at y = 7.0 m on steel trestles toward "
        "Mill Street. Blank `sign_panel` on +Z. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_boiler_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_boiler_house", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0.0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
