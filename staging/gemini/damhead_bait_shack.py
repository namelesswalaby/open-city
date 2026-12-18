"""Standing List Round 5: Damhead Marina Bait, Tackle & Boat-Rental Shed (`damhead_bait_shack`).

Design sheet: staging/gemini/design_damhead_bait_shack.md
Compact 6.5 x 5.5 m (+ 1.4 m covered front porch) weathered cedar-shingle lakeside bait,
tackle, ice & electric trolling-battery rental shack (+Z marina lane, -Z reservoir dock walk):
  * Weathered cedar-shingle walls with cream trim, marine-navy door/fascia accents, pitched
    dark-shingle gable roof (4.65 m ridge), and covered front timber porch on 4 posts with
    blank fascia `sign_panel` + notice board (`sign_panel`).
  * Completely step-free flush entry (y = 0.04 m timber floor) through open 1.20 x 2.20 m
    front door (+Z) and 1.10 x 2.15 m rear dockside door (-Z) under a short rain hood.
  * Walkable interior: west twin live-bait minnow aerator tanks & fishing-rod wall rack,
    NE pine tackle & rental counter with lure case & brass register, east 2030 marine lithium
    trolling-battery swap charger rack (4 packs + green charge LEDs), and NW orange PFD &
    kayak-paddle rack.
  * Front porch props: white insulated bagged-ice chest on east porch and grounded cedar bench
    with iron backrest stanchions on west porch.

Run with Blender (or move to art/ and run `python3 art/build.py damhead_bait_shack`).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for candidate in (
    os.path.join(HERE, "lib"),
    os.path.join(HERE, "..", "..", "art", "lib"),
):
    if os.path.isdir(candidate) and candidate not in sys.path:
        sys.path.insert(0, candidate)
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar_shingle": "#8e6d51",
    "cedar_dark": "#634832",
    "trim_cream": "#ebe5d5",
    "navy_trim": "#243b55",
    "roof_shingle": "#3c4147",
    "porch_wood": "#9b7e5c",
    "pine_floor": "#8a6a47",
    "plaster_in": "#e3dccb",
    "bait_tank": "#387e85",
    "water_tank": "#5ca3a8",
    "ice_white": "#eef0f2",
    "pfd_orange": "#e06424",
    "battery_yel": "#deb028",
    "charge_green": "#44c268",
    "glass_dark": "#314652",
    "iron_dark": "#2d3238",
    "galv_steel": "#98a2aa",
    "brass": "#c29b3e",
    "lamp_glow": "#f6e7a8",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("glass_dark", "water_tank", "ice_white", "charge_green", "galv_steel", "brass", "lamp_glow")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_bait_shack")
    b.first = m["cedar_shingle"]

    W, D = 6.50, 5.50       # X: -3.25..+3.25, Z: -2.75..+2.75
    T = 0.26
    FLOOR_Y = 0.04
    EAVE_Y = 3.15
    RIDGE_Y = 4.65
    PORCH_D = 1.40          # Z: +2.75..+4.15

    # --- 1. Footing Skirt, Flush Timber Porch Deck, Rear Dock Pad & Interior Floor ---
    b.box((0.0, -0.225, PORCH_D / 2.0), (W + 0.16, 0.45, D + PORCH_D + 0.16), m["iron_dark"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, D / 2.0 + PORCH_D / 2.0), (W + 0.12, FLOOR_Y, PORCH_D + 0.08), m["porch_wood"], solid=True)
    b.box((1.10, 0.018, -D / 2.0 - 0.50), (2.20, 0.036, 1.00), m["porch_wood"], solid=True)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["pine_floor"], solid=True)
    b.box((0.0, EAVE_Y - 0.06, 0.0), (W - 0.20, 0.12, D - 0.20), m["plaster_in"], solid=True)

    # --- 2. Outer Cedar-Shingle Walls, Windows & Open Flush Doors ---
    # South front wall (+Z, z = +2.62): front door (-0.90, 1.20 x 2.20) + east tackle window (+1.45, 2.00 x 1.25)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["cedar_shingle"],
           gaps=[(-0.90, 1.20, FLOOR_Y, FLOOR_Y + 2.20),
                 (1.45, 2.00, 1.00, 2.25)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -2.62): rear dock door (+1.10, 1.10 x 2.15) + west lake window (-1.25, 1.60 x 1.15)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, EAVE_Y, m["cedar_shingle"],
           gaps=[(1.10, 1.10, FLOOR_Y, FLOOR_Y + 2.15),
                 (-1.25, 1.60, 1.05, 2.20)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West (-X) and East (+X) side walls with centered side windows
    for side in (-1, 1):
        wx = side * (W / 2.0 - T / 2.0)
        b.wall("z", wx, -D / 2.0 + T, D / 2.0 - T, EAVE_Y, m["cedar_shingle"],
               gaps=[(0.0, 1.30, 1.05, 2.20)], thick=T, bottom=FLOOR_Y, solid=True)
        b.box((wx, 1.625, 0.0), (0.06, 1.11, 1.26), m["glass_dark"], solid=True)
        b.box((wx + side * 0.10, 1.01, 0.0), (0.14, 0.08, 1.46), m["trim_cream"])
        b.box((wx + side * 0.04, 1.625, 0.0), (0.05, 1.11, 0.045), m["trim_cream"])

    # Corner cream trim boards
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * (W / 2.0 + 0.01), EAVE_Y / 2.0, sz * (D / 2.0 + 0.01)),
                  (0.14, EAVE_Y, 0.14), m["trim_cream"])

    # Front window, rear window & framed open doors
    b.box((1.45, 1.625, D / 2.0 - T / 2.0), (1.96, 1.21, 0.06), m["glass_dark"], solid=True)
    b.box((1.45, 0.96, D / 2.0 + 0.03), (2.16, 0.08, 0.14), m["trim_cream"])
    b.box((1.45, 2.29, D / 2.0 + 0.03), (2.16, 0.08, 0.12), m["trim_cream"])
    b.box((1.45, 1.625, D / 2.0 - T / 2.0 + 0.04), (0.045, 1.21, 0.05), m["trim_cream"])
    b.box((-1.25, 1.625, -D / 2.0 + T / 2.0), (1.56, 1.11, 0.06), m["glass_dark"], solid=True)
    b.box((-1.25, 1.01, -D / 2.0 - 0.03), (1.76, 0.08, 0.14), m["trim_cream"])
    # Front navy door surround & swung-in door leaf (-0.90)
    for dx in (-0.64, 0.64):
        b.box((-0.90 + dx, 1.14, D / 2.0 + 0.02), (0.08, 2.24, 0.10), m["navy_trim"])
    b.box((-0.90, 2.29, D / 2.0 + 0.02), (1.38, 0.10, 0.12), m["navy_trim"])
    b.box((-1.44, FLOOR_Y + 1.08, D / 2.0 - 0.72), (0.06, 2.14, 0.96), m["navy_trim"])
    # Rear dockside door surround, swung-in door & short sloped rain hood (+1.10)
    for dx in (-0.59, 0.59):
        b.box((1.10 + dx, 1.11, -D / 2.0 - 0.02), (0.08, 2.18, 0.10), m["navy_trim"])
    b.box((1.10, 2.24, -D / 2.0 - 0.02), (1.28, 0.10, 0.10), m["navy_trim"])
    b.box((1.58, FLOOR_Y + 1.06, -D / 2.0 + 0.70), (0.06, 2.08, 0.92), m["navy_trim"])
    b.beam((1.10, 2.52, -D / 2.0 - 0.02), (1.10, 2.34, -D / 2.0 - 0.80), 1.64, 0.10, m["roof_shingle"], solid=True)

    # --- 3. Pitched Shingle Gable Roof (East-West Ridge at y = 4.65 m) ---
    b.gable((0.0, EAVE_Y, 0.0), (W + 0.64, D + 0.64), RIDGE_Y - EAVE_Y, m["roof_shingle"], ridge="x",
            ends=m["cedar_shingle"], solid=True)

    # --- 4. Covered Timber Front Porch (+Z, z = +2.75..+4.15), Sign Fascia & Props ---
    pz_front = D / 2.0 + PORCH_D  # +4.15
    for px in (-3.05, -1.72, 0.18, 3.05):
        b.box((px, 1.32, pz_front - 0.09), (0.13, 2.56, 0.13), m["trim_cream"], solid=True)
    b.box((0.0, 2.62, pz_front - 0.09), (W + 0.10, 0.18, 0.14), m["navy_trim"], solid=True)
    p_outline = [(-W / 2.0 - 0.12, pz_front + 0.10),
                 (W / 2.0 + 0.12, pz_front + 0.10),
                 (W / 2.0 + 0.12, D / 2.0),
                 (-W / 2.0 - 0.12, D / 2.0)]
    b.slab(p_outline, 2.66, 3.12, m["roof_shingle"], solid=True,
           bottom_y=[2.68, 2.68, 3.00, 3.00],
           top_y=[2.78, 2.78, 3.10, 3.10])
    # Blank front fascia `sign_panel` mounted cleanly proud of porch eave
    b.box((0.0, 2.86, pz_front + 0.14), (4.04, 0.54, 0.08), m["navy_trim"])
    b.box((0.0, 2.86, pz_front + 0.19), (3.80, 0.42, 0.04), m["sign_panel"])
    # Warm porch bulkhead lamp over front door
    b.seen.disc(bl((-0.90, 2.64, D / 2.0 + 0.65)), 0.12, 0.12, m["lamp_glow"], axis="z", sides=8)

    # Porch props: bagged-ice chest (east), catch-report notice board (`sign_panel`, west wall) & cedar bench
    b.box((2.25, FLOOR_Y + 0.44, 3.45), (1.16, 0.88, 0.68), m["ice_white"], solid=True)
    b.box((2.25, FLOOR_Y + 0.90, 3.45), (1.20, 0.06, 0.72), m["navy_trim"])
    b.box((-2.35, 1.62, D / 2.0 + 0.05), (0.96, 0.74, 0.06), m["navy_trim"])
    b.box((-2.35, 1.62, D / 2.0 + 0.09), (0.84, 0.62, 0.04), m["sign_panel"])
    b.box((-2.35, 0.44, 3.45), (1.16, 0.07, 0.42), m["cedar_dark"], solid=True)
    b.box((-2.35, 0.74, 3.27), (1.16, 0.26, 0.06), m["cedar_dark"])
    for lx in (-2.80, -1.90):
        b.box((lx, 0.22, 3.45), (0.07, 0.40, 0.38), m["iron_dark"], solid=True)
        b.box((lx, 0.62, 3.26), (0.05, 0.44, 0.05), m["iron_dark"])

    # --- 5. Walkable Interior: Bait Aerator Tanks, Tackle Counter, Battery Swap Rack & PFD Rack ---
    # 5a. West Live-Bait Minnow Aerator Tanks & Fishing-Rod Wall Rack (x = -2.55, z = -0.35)
    b.box((-2.55, FLOOR_Y + 0.44, -0.35), (0.86, 0.88, 2.20), m["bait_tank"], solid=True)
    b.box((-2.55, FLOOR_Y + 0.88, -0.35), (0.72, 0.05, 2.04), m["water_tank"])
    b.box((-2.85, FLOOR_Y + 1.04, -0.35), (0.18, 0.28, 0.40), m["galv_steel"])  # aerator pump
    for rz in (0.95, 1.20, 1.45, 1.70):
        b.beam((-2.86, FLOOR_Y + 0.08, rz), (-2.94, FLOOR_Y + 2.05, rz), 0.04, 0.04, m["cedar_dark"])

    # 5b. NE Pine Rental & Tackle Counter (x = +1.45, z = +0.55) with lure box & brass register
    b.box((1.45, FLOOR_Y + 0.46, 0.55), (1.90, 0.92, 0.68), m["cedar_dark"], solid=True)
    b.box((1.45, FLOOR_Y + 0.95, 0.55), (1.98, 0.06, 0.74), m["porch_wood"])
    b.box((1.05, FLOOR_Y + 1.08, 0.55), (0.76, 0.20, 0.48), m["glass_dark"])   # lure display case
    b.box((2.05, FLOOR_Y + 1.12, 0.55), (0.34, 0.28, 0.32), m["brass"])        # register

    # 5c. East 2030 Lithium Trolling-Battery Swap Charger Rack (x = +2.58, z = -1.45)
    b.box((2.58, FLOOR_Y + 0.92, -1.45), (0.64, 1.84, 1.24), m["iron_dark"], solid=True)
    for by in (0.38, 0.82, 1.26, 1.62):
        b.box((2.32, FLOOR_Y + by, -1.45), (0.36, 0.24, 0.92), m["battery_yel"])
        b.box((2.12, FLOOR_Y + by + 0.06, -1.45), (0.04, 0.06, 0.76), m["charge_green"])

    # 5d. NW Orange Life-Jacket (PFD) & Kayak-Paddle Rack (x = -1.85, z = -2.28)
    b.box((-1.85, FLOOR_Y + 0.86, -2.28), (1.40, 1.72, 0.44), m["cedar_dark"], solid=True)
    for py in (0.50, 1.02, 1.48):
        b.box((-1.85, FLOOR_Y + py, -2.20), (1.20, 0.24, 0.34), m["pfd_orange"])
    for px in (-0.90, -0.72):
        b.beam((px, FLOOR_Y + 0.08, -2.20), (px, FLOOR_Y + 2.05, -2.38), 0.05, 0.05, m["porch_wood"])

    # Interior ceiling lamp
    b.box((0.0, EAVE_Y - 0.16, 0.0), (1.30, 0.08, 0.22), m["lamp_glow"])

    notes = (
        "Damhead Marina Bait, Tackle & Boat-Rental Shed (`damhead_bait_shack`, 6.5 x 5.5 m + 1.4 m "
        "covered timber porch, +Z marina lane, -Z reservoir dock walk): weathered cedar-shingle shack "
        "with cream trim, navy accents, pitched dark-shingle gable roof (4.65 m ridge), blank porch "
        "fascia `sign_panel`, catch-report notice board (`sign_panel`), bagged-ice chest, cedar bench, "
        "step-free 1.20 x 2.20 m front door & 1.10 x 2.15 m rear dock door, walkable interior with "
        "live-bait minnow aerator tanks & rod rack, pine tackle counter, 2030 marine lithium trolling-"
        "battery swap charger rack, and orange PFD/paddle rack. `solid-colonly` covers walls, roof & fixtures."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
