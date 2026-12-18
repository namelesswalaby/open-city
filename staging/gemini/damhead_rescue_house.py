"""Standing List Round 4: Damhead Reservoir Fire & Water-Rescue Station (`damhead_rescue_house`).

Design sheet: staging/gemini/design_damhead_rescue_house.md
9.0 x 8.0 m single-bay gritstone-and-cedar volunteer fire & reservoir water-rescue station
(+Z Lake Road / Upper Street apron, -Z gear yard):
  * Coursed gritstone wainscot (y = 0.00..1.35 m), warm horizontal western-red-cedar siding
    above (1.35..4.10 m), deep-charcoal standing-seam gable roof (5.85 m ridge) with galvanized
    VHF lake-rescue radio mast on east gable (8.20 m).
  * Completely step-free flush concrete apron (y = 0.04 m) through BOTH the wide open
    3.60 x 3.30 m drive-in rescue/boat-trailer bay (+Z, with stowed red overhead door, twin
    yellow crash bollards & warning beacons) and the open 1.20 x 2.25 m east crew door (+Z),
    plus an open 1.15 x 2.15 m flush rear gear-yard door (-Z).
  * Walkable interior: west drive-in concrete apparatus bay with painted yellow wheel-guide
    stripes, wall-mounted orange rescue lifebuoys, and north wall extinguisher & electric-motor
    charger rack; east crew watch-room with 6 open turnout lockers (yellow helmets & orange
    PFDs) and VHF dispatch radio desk.
  * Exterior props: front bay crimson-framed blank fascia `sign_panel`, east squall/water-temp
    notice board (`sign_panel`), and rear timber drying rack.

Run with Blender (exports mods/base/models/damhead_rescue_house.glb and art/data/damhead_rescue_house.json).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "art", "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gritstone": "#8b8476",
    "stone_cap": "#c6bfb0",
    "cedar_siding": "#9c643c",
    "cedar_trim": "#6e4628",
    "roof_char": "#3b4046",
    "rescue_red": "#b8322a",
    "rescue_orange": "#e06524",
    "safety_yellow": "#dfb128",
    "concrete": "#aba79f",
    "concrete_dk": "#87847c",
    "steel_dark": "#32373d",
    "galv_mast": "#9aa3aa",
    "glass_dark": "#314652",
    "plaster_in": "#ded8c8",
    "beacon_amber": "#f5c238",
    "oak_desk": "#7d5b3b",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("rescue_red", "rescue_orange", "galv_mast", "glass_dark", "beacon_amber")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_rescue_house")
    b.first = m["cedar_siding"]

    W, D = 9.00, 8.00       # X: -4.50..+4.50, Z: -4.00..+4.00
    T = 0.30
    FLOOR_Y = 0.04
    WAIN_Y = 1.35
    EAVE_Y = 4.10
    RIDGE_Y = 5.85

    # --- 1. Footing Skirt, Concrete Aprons & Brushed Apparatus Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["concrete_dk"], solid=True)
    b.box((0.0, 0.016, D / 2.0 + 0.95), (W + 0.24, 0.04, 1.90), m["concrete"], solid=True)
    b.box((2.65, 0.016, -D / 2.0 - 0.55), (2.40, 0.04, 1.10), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["concrete_dk"], solid=True)

    # --- 2. Gritstone Wainscot + Cedar Siding Outer Walls ---
    # South front wall (+Z, z = +3.85):
    #   West drive-in apparatus bay (x = -1.65, 3.60 x 3.30 m) + East crew door (x = +2.50, 1.20 x 2.25 m)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, WAIN_Y, m["gritstone"],
           gaps=[(-1.65, 3.60, FLOOR_Y, WAIN_Y), (2.50, 1.20, FLOOR_Y, WAIN_Y)],
           thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["cedar_siding"],
           gaps=[(-1.65, 3.60, WAIN_Y, FLOOR_Y + 3.30), (2.50, 1.20, WAIN_Y, FLOOR_Y + 2.25)],
           thick=T, bottom=WAIN_Y, solid=True)

    # North rear wall (-Z, z = -3.85): flush rear door at x = +2.50 (1.15 x 2.15 m) + bay window at x = -1.65
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, WAIN_Y, m["gritstone"],
           gaps=[(2.50, 1.15, FLOOR_Y, WAIN_Y)], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["cedar_siding"],
           gaps=[(2.50, 1.15, WAIN_Y, FLOOR_Y + 2.15), (-1.65, 2.20, 1.65, 2.85)],
           thick=T, bottom=WAIN_Y, solid=True)
    b.box((-1.65, 2.25, -D / 2.0 + T / 2.0), (2.16, 1.16, 0.06), m["glass_dark"], solid=True)

    # West & East side walls with watch-room / bay clerestory windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, WAIN_Y, m["gritstone"],
               thick=T, bottom=FLOOR_Y, solid=True)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["cedar_siding"],
               gaps=[(0.0, 2.40, 1.65, 2.85)], thick=T, bottom=WAIN_Y, solid=True)
        b.box((wx, 2.25, 0.0), (0.06, 1.16, 2.36), m["glass_dark"], solid=True)

    # Stone wainscot cap broken cleanly at all doorways + dark cedar corner trim boards
    for x0, x1 in ((-4.50, -3.48), (0.18, 1.88), (3.12, 4.50)):
        b.box(((x0 + x1) / 2.0, WAIN_Y + 0.02, D / 2.0 + 0.02), (x1 - x0, 0.08, 0.08), m["stone_cap"])
    for x0, x1 in ((-4.50, 1.90), (3.10, 4.50)):
        b.box(((x0 + x1) / 2.0, WAIN_Y + 0.02, -D / 2.0 - 0.02), (x1 - x0, 0.08, 0.08), m["stone_cap"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), WAIN_Y + 0.02, 0.0), (0.08, 0.08, D + 0.04), m["stone_cap"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (W / 2.0 + 0.01), (WAIN_Y + EAVE_Y) / 2.0, sz * (D / 2.0 + 0.01)),
                  (0.14, EAVE_Y - WAIN_Y, 0.14), m["cedar_trim"])

    # --- 3. Apparatus Bay Framing, Stowed Red Door, Bollards, Beacons & Signs ---
    # Heavy crimson steel jambs & header framing the 3.60 x 3.30 m drive-in rescue bay
    for dx in (-1.85, 1.85):
        b.box((-1.65 + dx, 1.72, D / 2.0 + 0.02), (0.12, 3.36, 0.16), m["rescue_red"])
    b.box((-1.65, 3.40, D / 2.0 + 0.02), (3.82, 0.14, 0.16), m["rescue_red"])
    # Stowed red overhead sectional door hanging flat inside bay ceiling (y = 3.55 m)
    b.box((-1.65, 3.56, 1.85), (3.54, 0.09, 3.10), m["rescue_red"])
    # Twin yellow steel crash bollards guarding the apparatus bay opening (`solid=True`)
    for bx in (-3.65, 0.35):
        b.box((bx, 0.54, D / 2.0 + 0.36), (0.20, 1.04, 0.20), m["safety_yellow"], solid=True)
    # Twin amber warning beacons flanking the bay header
    for bx in (-3.65, 0.35):
        b.box((bx, 3.15, D / 2.0 + 0.12), (0.14, 0.22, 0.16), m["steel_dark"])
        b.seen.disc(bl((bx, 3.28, D / 2.0 + 0.12)), 0.075, 0.14, m["beacon_amber"], axis="z", sides=8)
    # Prominent station fascia `sign_panel` framed in crimson above apparatus bay
    b.box((-1.65, 3.78, D / 2.0 + 0.05), (4.46, 0.56, 0.06), m["rescue_red"])
    b.box((-1.65, 3.78, D / 2.0 + 0.09), (4.24, 0.42, 0.04), m["sign_panel"])

    # East crew door (+Z, x = +2.50): pitched cedar rain hood, crimson jambs & swung-in red door
    for dx in (-0.64, 0.64):
        b.box((2.50 + dx, 1.18, D / 2.0 + 0.02), (0.09, 2.28, 0.12), m["rescue_red"])
    b.box((2.50, 2.34, D / 2.0 + 0.02), (1.38, 0.10, 0.12), m["rescue_red"])
    b.box((1.96, FLOOR_Y + 1.10, D / 2.0 - 0.72), (0.06, 2.18, 1.06), m["rescue_red"])
    b.beam((2.50, 2.66, D / 2.0 + 0.02), (2.50, 2.42, D / 2.0 + 0.90), 1.84, 0.12, m["roof_char"], solid=True)
    # Water-temperature & squall-flag notice board (`sign_panel`) east of crew door (x = +3.85)
    b.box((3.82, 1.82, D / 2.0 + 0.06), (0.98, 0.78, 0.08), m["steel_dark"])
    b.box((3.82, 1.82, D / 2.0 + 0.11), (0.86, 0.66, 0.04), m["sign_panel"])

    # Rear gear-yard door (-Z, x = +2.50) + swung-in door leaf + exterior hose/gear drying rack
    b.box((3.02, FLOOR_Y + 1.06, -D / 2.0 + 0.72), (0.06, 2.08, 1.00), m["rescue_red"])
    for rx in (-2.60, -0.70):
        b.box((rx, 0.78, -D / 2.0 - 0.55), (0.08, 1.56, 0.08), m["cedar_trim"], solid=True)
    b.box((-1.65, 1.48, -D / 2.0 - 0.55), (2.06, 0.08, 0.12), m["cedar_trim"])

    # --- 4. Standing-Seam Charcoal Gable Roof & Galvanized VHF Radio Mast ---
    b.box((0.0, EAVE_Y - 0.06, 0.0), (W - 0.18, 0.12, D - 0.18), m["plaster_in"], solid=True)
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.76, D + 0.84), RIDGE_Y - EAVE_Y, m["roof_char"], ridge="x",
            ends=m["cedar_siding"], solid=True)
    # Standing-seam ribs along front & rear roof slopes
    for sx in (-3.6, -2.4, -1.2, 0.0, 1.2, 2.4, 3.6):
        b.beam((sx, RIDGE_Y + 0.03, 0.0), (sx, EAVE_Y + 0.02, D / 2.0 + 0.40), 0.05, 0.05, m["steel_dark"])
        b.beam((sx, RIDGE_Y + 0.03, 0.0), (sx, EAVE_Y + 0.02, -D / 2.0 - 0.40), 0.05, 0.05, m["steel_dark"])
    # Galvanized VHF lake-rescue radio mast mounted cleanly on east gable wall (x = +4.56, y = 4.2..8.2 m)
    b.box((W / 2.0 + 0.12, 6.10, 0.0), (0.08, 4.20, 0.08), m["galv_mast"])
    b.box((W / 2.0 + 0.12, 7.65, 0.0), (0.05, 0.05, 0.90), m["galv_mast"])  # VHF dipole crossbar
    for by in (4.40, 5.45):
        b.box((W / 2.0 + 0.04, by, 0.0), (0.18, 0.06, 0.10), m["steel_dark"])

    # --- 5. Walkable Interior: Apparatus Bay, Lifebuoys, Turnout Lockers & Radio Desk ---
    # Yellow wheel-guide stripes on west apparatus bay floor
    for gx in (-2.75, -0.55):
        b.box((gx, FLOOR_Y + 0.018, 0.0), (0.14, 0.032, 6.40), m["safety_yellow"])
    # Two bright-orange cork rescue lifebuoy rings mounted on west wall
    for bz in (-1.00, 0.85):
        b.seen.disc(bl((-W / 2.0 + T + 0.08, 1.50, bz)), 0.36, 0.10, m["rescue_orange"], axis="x", sides=10)
        b.seen.disc(bl((-W / 2.0 + T + 0.10, 1.50, bz)), 0.18, 0.11, m["plaster_in"], axis="x", sides=8)
    # North wall battery-charger bench & red fire extinguishers
    b.box((-1.65, FLOOR_Y + 0.44, -3.32), (2.40, 0.88, 0.64), m["steel_dark"], solid=True)
    for ex in (-2.40, -2.05):
        b.seen.disc(bl((ex, FLOOR_Y + 1.15, -3.32)), 0.09, 0.54, m["rescue_red"], axis="z", sides=8)

    # Partial waist-high divider between apparatus bay & east crew watch-room (x = +0.85, z = -1.6..+1.6)
    b.box((0.85, FLOOR_Y + 0.54, 0.0), (0.18, 1.08, 3.20), m["cedar_trim"], solid=True)
    # Six open turnout lockers along east wall (x = +3.85, z = -2.2..+0.8) with yellow helmets & orange PFDs
    b.box((3.88, FLOOR_Y + 0.98, -0.70), (0.58, 1.96, 3.10), m["steel_dark"], solid=True)
    for lz in (-1.75, -1.05, -0.35, 0.35):
        b.box((3.56, FLOOR_Y + 1.15, lz), (0.10, 0.58, 0.42), m["rescue_orange"])  # hanging PFD vest
        b.seen.disc(bl((3.62, FLOOR_Y + 1.72, lz)), 0.14, 0.14, m["safety_yellow"], axis="z", sides=8)
    # VHF Dispatch Radio Desk in front-east watch corner (x = +3.55, z = +2.30, clear of front door!)
    b.box((3.55, FLOOR_Y + 0.42, 2.30), (1.10, 0.84, 0.72), m["oak_desk"], solid=True)
    b.box((3.68, FLOOR_Y + 0.96, 2.30), (0.34, 0.24, 0.44), m["steel_dark"])  # VHF base radio

    notes = (
        "Damhead Reservoir Fire & Water-Rescue Station (`damhead_rescue_house`, 9.0 x 8.0 m, +Z "
        "road apron): gritstone lower wainscot, warm western-red-cedar siding, standing-seam "
        "charcoal gable roof (5.85 m ridge) with east VHF lake-rescue radio mast (8.20 m). Step-free "
        "open 3.60 x 3.30 m drive-in rescue/boat-trailer bay (stowed red overhead door, yellow "
        "bollards, twin amber beacons, crimson-framed fascia `sign_panel`) and open 1.20 x 2.25 m "
        "east crew watch-room door + flush 1.15 x 2.15 m rear door. Walkable interior holds bay "
        "wheel-guide lines, wall-mounted orange rescue lifebuoys, north charger/extinguisher bench, "
        "open turnout lockers with orange PFDs & yellow helmets, and VHF dispatch radio desk."
    )
    record = oc.export("damhead_rescue_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT damhead_rescue_house:", rec["size_m"], "tris:", rec.get("triangles"))
