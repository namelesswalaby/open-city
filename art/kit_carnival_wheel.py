"""Carnival on the Mall's Far Lot (Item 570): Travelling Ferris Wheel (~16 m tall, 12 gondolas).

`kit_carnival_wheel`: small travelling Ferris wheel mounted on its own tandem-axle trailer with
four telescopic outriggers on stacked timber blocking, folding steel A-frame towers, diamond-plate
loading deck with steps and dual handrails, front queue rail, and ticket podium with blank
`sign_panel` facing +Z midway.

Part hierarchy (for game rotation):
  * `kit_carnival_wheel` (root): trailer, tyres, outriggers on blocking, A-frame towers, deck,
    ticket podium, queue rail, front ride header `sign_panel`.
  * `wheel` (child of root, pivot at hub `(0.0, 9.20, 0.0)` game / `(0.0, 0.0, 9.20)` Blender):
    twin 12-sided steel rims (R = 6.60 m), 24 radial spokes, cross-bars, carnival star & rim bulbs.
    Turns around the game Z axis (Blender Y axis).
  * `gondola_00`..`gondola_11` (children of `wheel`, each pivoted at its rim hanger pin):
    twelve open carnival tubs hanging 1.45 m below their pin so the bottom gondola sits flush with
    the 1.15 m loading deck; counter-rotate to stay level as `wheel` turns.
  * `solid-colonly`: trailer, outriggers/blocking, loading deck, ticket podium, and queue rail.

Run with:  python3 art/build.py kit_carnival_wheel
Writes mods/base/models/kit_carnival_wheel.glb and art/data/kit_carnival_wheel.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "trailer_blue": "#2e4b66",
    "steel_dark": "#31363b",
    "steel_cream": "#ebe4d2",
    "deck_plate": "#6c7278",
    "timber_block": "#705336",
    "rubber": "#232527",
    "carnival_red": "#c4352d",
    "carnival_gold": "#e2b23b",
    "carnival_blue": "#2d7ab0",
    "carnival_teal": "#2d9286",
    "bulb_warm": "#fff1b8",
    "chrome": "#aeb5bc",
    "sign_panel": "#f2eee2",
}

HUB_Y = 9.20        # hub height -> top rim + bulbs reach ~16.05 m
RIM_R = 6.60        # bottom pin at 2.60 m -> gondola floor 1.45 m below = 1.15 m (flush with deck!)
N_GONDOLAS = 12


def add_rail_line(b, p0, p1, mat, h=0.95, solid=True):
    """Tubular carnival queue rail with grounded posts (>= 4 cm thick)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(round(dist / 1.6)) + 1)
    for i in range(n):
        t = i / (n - 1)
        px, py, pz = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        b.box((px, py + h / 2.0, pz), (0.055, h, 0.055), mat)
    if solid:
        mx, my, mz = (x0 + x1) / 2.0, (y0 + y1) / 2.0 + h / 2.0, (z0 + z1) / 2.0
        if abs(x1 - x0) >= abs(z1 - z0):
            b.hit((mx, my, mz), (max(0.12, abs(x1 - x0) + 0.08), h, 0.14))
        else:
            b.hit((mx, my, mz), (0.14, h, max(0.12, abs(z1 - z0) + 0.08)))


def build():
    oc.reset()
    shiny = ("chrome", "bulb_warm", "carnival_gold")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.85) for k, v in COLOURS.items()}
    b = Build("kit_carnival_wheel")
    b.first = m["trailer_blue"]

    # --- 1. Tandem-Axle Travelling Trailer Chassis (x = -5.6..+5.6, z = -1.25..+1.25, deck y = 1.05) ---
    b.box((0.0, 0.88, 0.0), (11.20, 0.34, 2.50), m["trailer_blue"], solid=True)
    b.box((0.0, 0.90, 1.26), (11.20, 0.12, 0.04), m["carnival_gold"])
    b.box((0.0, 0.90, -1.26), (11.20, 0.12, 0.04), m["carnival_gold"])
    # Fifth-wheel gooseneck / front hitch tongue on east (+X) end (x = +5.6..+6.85)
    b.beam((5.60, 0.84, 0.65), (6.80, 0.62, 0.0), 0.14, 0.14, m["steel_dark"])
    b.beam((5.60, 0.84, -0.65), (6.80, 0.62, 0.0), 0.14, 0.14, m["steel_dark"])
    b.box((6.78, 0.31, 0.0), (0.18, 0.62, 0.18), m["steel_dark"], solid=True)
    # Tandem dual rubber tyres on west end (x = -3.70, -4.90)
    for ax in (-3.70, -4.90):
        b.box((ax, 0.46, 0.0), (0.14, 0.14, 2.38), m["steel_dark"])
        for side in (-1, 1):
            b.seen.disc(bl((ax, 0.46, side * 1.12)), 0.46, 0.34, m["rubber"], axis="y", sides=10)
            b.seen.disc(bl((ax, 0.46, side * 1.14)), 0.22, 0.36, m["chrome"], axis="y", sides=8)
    b.hit((-4.30, 0.46, 0.0), (2.20, 0.92, 2.58))

    # --- 2. Four Telescopic Steel Outriggers on Stacked Timber Cribbing Blocking ---
    for sx in (-4.40, 4.40):
        for sz in (-2.75, 2.75):
            # Outrigger I-beam arm from trailer edge out to jack pad
            z_in = 1.20 if sz > 0 else -1.20
            b.box((sx, 0.80, (z_in + sz) / 2.0), (0.24, 0.22, abs(sz - z_in) + 0.24), m["steel_dark"], solid=True)
            # Screw jack cylinder down onto cribbing
            b.box((sx, 0.56, sz), (0.18, 0.34, 0.18), m["chrome"], solid=True)
            # Two cross-stacked weathered timber blocking cribs grounded at y = 0.00..0.40
            b.box((sx, 0.10, sz), (0.90, 0.20, 0.58), m["timber_block"], solid=True)
            b.box((sx, 0.30, sz), (0.62, 0.20, 0.88), m["timber_block"], solid=True)

    # --- 3. Folding Twin Steel A-Frame Support Towers Up to Hub (y = 9.20 m) ---
    # Splayed wide (x = +-3.60 at trailer) so riders walk cleanly between front legs onto loading deck!
    for sz in (-1.30, 1.30):
        for sx in (-3.60, 3.60):
            b.beam((sx, 1.05, sz), (0.0, HUB_Y, sz), 0.26, 0.26, m["steel_cream"], 0.22, 0.22)
        # Horizontal tie-braces & bearing pillow block at hub
        b.beam((-1.80, 5.10, sz), (1.80, 5.10, sz), 0.16, 0.16, m["carnival_red"])
        b.box((0.0, HUB_Y, sz), (0.68, 0.62, 0.34), m["carnival_red"])
    # Central steel axle shaft through hub
    b.seen.disc(bl((0.0, HUB_Y, 0.0)), 0.22, 2.95, m["steel_dark"], axis="y", sides=10)
    # Front carnival ride header board (blank `sign_panel`) spanning front A-frame at y = 3.20 m (clear of boarding!)
    b.box((0.0, 3.65, 1.56), (4.60, 0.78, 0.14), m["carnival_red"])
    b.box((0.0, 3.65, 1.64), (4.24, 0.58, 0.04), m["sign_panel"])
    for lx in (-2.0, -1.0, 0.0, 1.0, 2.0):
        b.box((lx, 4.10, 1.62), (0.12, 0.12, 0.10), m["bulb_warm"])

    # --- 4. Loading Deck, Steps, Queue Rail & Ticket Podium (+Z Midway) ---
    # Diamond-plate boarding platform (x = -2.20..+2.20, z = +1.25..+2.75, y = 1.15 m)
    b.box((0.0, 1.08, 2.00), (4.40, 0.14, 1.50), m["deck_plate"], solid=True)
    for px in (-2.05, 2.05):
        b.box((px, 0.54, 2.62), (0.14, 1.08, 0.14), m["steel_dark"], solid=True)
    # Side guardrails on loading deck
    add_rail_line(b, (-2.12, 1.15, 1.35), (-2.12, 1.15, 2.68), m["chrome"], h=0.92, solid=True)
    add_rail_line(b, (2.12, 1.15, 1.35), (2.12, 1.15, 2.68), m["chrome"], h=0.92, solid=True)
    # 5 metal boarding steps descending from z = +2.75 to z = +4.15 (width 2.00 m, dual handrails)
    for i in range(5):
        sy = 1.15 - (i + 1) * 0.21
        sz = 2.75 + (i + 0.5) * 0.28
        b.box((0.0, sy / 2.0, sz), (2.00, max(0.08, sy), 0.30), m["deck_plate"], solid=True)
    for side in (-1, 1):
        add_rail_line(b, (side * 0.96, 1.15, 2.72), (side * 0.96, 0.0, 4.18), m["chrome"], h=0.90, solid=True)
    # Short carnival queue corral rails guiding midway riders past ticket podium
    add_rail_line(b, (-1.10, 0.0, 4.20), (-1.10, 0.0, 5.45), m["carnival_gold"], h=0.92, solid=True)
    add_rail_line(b, (1.10, 0.0, 4.20), (3.40, 0.0, 4.20), m["carnival_gold"], h=0.92, solid=True)
    add_rail_line(b, (3.40, 0.0, 4.20), (3.40, 0.0, 5.45), m["carnival_gold"], h=0.92, solid=True)
    add_rail_line(b, (-1.10, 0.0, 5.45), (2.20, 0.0, 5.45), m["carnival_gold"], h=0.92, solid=True)

    # Ticket podium at front-west of queue (-2.45, z = +4.65) with blank `sign_panel`
    tx, tz = -2.45, 4.65
    b.box((tx, 0.56, tz), (1.15, 1.12, 0.96), m["carnival_red"], solid=True)
    b.box((tx, 1.15, tz + 0.04), (1.28, 0.08, 1.06), m["steel_cream"])
    for cx_p in (tx - 0.50, tx + 0.50):
        b.box((cx_p, 1.72, tz - 0.38), (0.08, 1.12, 0.08), m["chrome"])
        b.box((cx_p, 1.72, tz + 0.38), (0.08, 1.12, 0.08), m["chrome"])
    b.box((tx, 2.34, tz), (1.42, 0.16, 1.22), m["carnival_gold"])
    b.box((tx, 0.64, tz + 0.50), (0.92, 0.52, 0.04), m["sign_panel"])

    # --- 5. Rotating `wheel` Part (Pivot at Hub (0.0, 9.20, 0.0) game) ---
    hub_bl = bl((0.0, HUB_Y, 0.0))
    wheel = oc.Part("wheel", origin=hub_bl, parent=b.seen)

    # Central glowing carnival hub star disc on front & back faces of wheel
    wheel.disc(bl((0.0, HUB_Y, 0.0)), 0.92, 1.76, m["carnival_red"], axis="y", sides=12)
    wheel.disc(bl((0.0, HUB_Y, 0.0)), 0.56, 1.84, m["carnival_gold"], axis="y", sides=12)
    wheel.disc(bl((0.0, HUB_Y, 0.0)), 0.24, 1.90, m["bulb_warm"], axis="y", sides=8)

    rim_z = 0.80  # twin steel rims at z = +-0.80 m (gondola hangs between them!)
    pin_coords = []
    for i in range(N_GONDOLAS):
        ang = -math.pi / 2.0 + i * (math.tau / N_GONDOLAS)  # i=0 at exact bottom (0, 2.60)
        ang_next = -math.pi / 2.0 + (i + 1) * (math.tau / N_GONDOLAS)
        px, py = RIM_R * math.cos(ang), HUB_Y + RIM_R * math.sin(ang)
        nx, ny = RIM_R * math.cos(ang_next), HUB_Y + RIM_R * math.sin(ang_next)
        pin_coords.append((px, py))
        # Inner bracing ring at 0.58 * R
        ix, iy = RIM_R * 0.58 * math.cos(ang), HUB_Y + RIM_R * 0.58 * math.sin(ang)
        inx, iny = RIM_R * 0.58 * math.cos(ang_next), HUB_Y + RIM_R * 0.58 * math.sin(ang_next)

        for side in (-1, 1):
            sz = side * rim_z
            # Radial spoke from hub to rim pin
            wheel.beam(bl((0.0, HUB_Y, sz)), bl((px, py, sz)), 0.09, 0.09, m["steel_cream"])
            # Outer polygonal steel rim chord
            wheel.beam(bl((px, py, sz)), bl((nx, ny, sz)), 0.11, 0.11, m["carnival_red"])
            # Inner stiffening ring chord
            wheel.beam(bl((ix, iy, sz)), bl((inx, iny, sz)), 0.07, 0.07, m["carnival_gold"])
            # Warm carnival rim light bulb pod at each spoke tip
            wheel.box(bl((px * 1.02, HUB_Y + (py - HUB_Y) * 1.02, sz + side * 0.09)), (0.14, 0.08, 0.14), m["bulb_warm"])
        # Horizontal gondola hanger axle bar spanning between the two rims
        wheel.beam(bl((px, py, -rim_z)), bl((px, py, rim_z)), 0.07, 0.07, m["steel_dark"])

    # --- 6. Twelve Individual Gondola Parts Hung from Rim (`gondola_00`..`gondola_11`) ---
    gondola_mats = [m["carnival_red"], m["carnival_gold"], m["carnival_blue"], m["carnival_teal"]]
    gondolas = []
    for i, (px, py) in enumerate(pin_coords):
        pin_bl = bl((px, py, 0.0))
        g = oc.Part(f"gondola_{i:02d}", origin=pin_bl, parent=wheel)
        gmat = gondola_mats[i % len(gondola_mats)]
        # Twin vertical steel hanger struts descending 1.45 m from pivot pin to tub floor
        for side in (-1, 1):
            g.beam(bl((px, py, side * 0.68)), bl((px, py - 1.40, side * 0.64)), 0.05, 0.05, m["chrome"])
        # Open carnival gondola tub (floor at py - 1.45 -> bottom gondola sits flush at y = 1.15 m!)
        g.box(bl((px, py - 1.42, 0.0)), (0.98, 1.24, 0.08), m["steel_dark"])
        # Low wraparound colourful tub sides (back, front, left, right) + bench seat & lap bar
        g.box(bl((px - 0.45, py - 1.04, 0.0)), (0.08, 1.24, 0.72), gmat)
        g.box(bl((px + 0.45, py - 1.04, 0.0)), (0.08, 1.24, 0.72), gmat)
        g.box(bl((px, py - 1.14, -0.58)), (0.90, 0.08, 0.52), gmat)
        g.box(bl((px, py - 1.14, 0.58)), (0.90, 0.08, 0.52), gmat)
        # Bench seat & central safety lap-bar post
        g.box(bl((px - 0.24, py - 1.08, 0.0)), (0.38, 1.10, 0.08), m["steel_cream"])
        g.box(bl((px + 0.14, py - 1.02, 0.0)), (0.06, 0.06, 0.74), m["chrome"])
        g.disc(bl((px + 0.14, py - 0.68, 0.0)), 0.18, 0.05, m["carnival_gold"], axis="z", sides=8)
        gondolas.append(g)

    notes = (
        "Travelling carnival Ferris wheel (`kit_carnival_wheel`, ~16.1 m tall, +Z to midway): "
        "tandem-axle trailer with 4 telescopic outriggers on stacked timber blocking, twin folding "
        "steel A-frame towers, 1.15 m loading deck with 5 steps & dual handrails, front queue rail, "
        "and ticket podium + ride header with blank `sign_panel`s. Separate rotating `wheel` part "
        "(pivot at hub `(0.0, 9.20, 0.0)` game) with 12 child gondola parts (`gondola_00`..`gondola_11`, "
        "each pivoted at its rim hanger pin so they stay level while turning). `solid-colonly` covers "
        "trailer, outriggers/blocking, loading deck, ticket podium, and queue rail."
    )
    parts = [b.seen, b.solid, wheel] + gondolas
    record = oc.export("kit_carnival_wheel", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carnival_wheel", record["size_m"])
    return record


if __name__ == "__main__":
    build()
