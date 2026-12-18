"""Standing List Round 3: Damhead Works Board Gauge House & Water Office (`damhead_water_office`).

Design sheet: staging/gemini/design_damhead_water_office.md
Compact 8.0 x 6.5 m 1913 gritstone-and-limestone municipal reservoir gauge house (+Z road front,
-Z dam crest & reservoir walk):
  * Coursed gritstone walls with dressed limestone plinth, corner quoins, and moulded cornice
    eaves (y = 3.45 m), hipped Welsh-slate roof (5.10 m ridge), and louvered verdigris copper
    vent cupola reaching 5.65 m.
  * Completely step-free flush entry (y = 0.04 m floor) through open 1.20 x 2.25 m front navy
    timber door (+Z) beneath a corbelled limestone entrance hood and 1.10 x 2.15 m rear gauge-walk
    door (-Z).
  * Walkable interior: north-west oak contour-map table with 1913 drowned-village chart, brass
    strip-chart level recorder & digital telemetry box; west cast-iron intake standpipe with red
    spoked shutoff wheel & three brass pressure gauges; east slate water-sample lab bench with
    stainless sink, sample bottles & yellow oilskin coat locker.
  * Exterior props: front-apron gritstone-and-timber bench, glazed Works Board reservoir-level
    notice cabinet (`sign_panel`), and carved stone header tablet (`sign_panel`) over front door.

Run with Blender (exports mods/base/models/damhead_water_office.glb and art/data/damhead_water_office.json).
"""
import math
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
    "limestone": "#cfc8b8",
    "limestone_dk": "#b3ab9a",
    "slate_roof": "#3f464d",
    "copper_patina": "#537d6d",
    "navy_door": "#23384e",
    "cast_iron": "#2e3236",
    "valve_red": "#b8322a",
    "brass": "#b89342",
    "oak_table": "#7d5b3b",
    "map_paper": "#dfd6be",
    "lab_slate": "#4d5257",
    "stainless": "#adb5bc",
    "glass_dark": "#354854",
    "glass_bottle": "#a8c7cc",
    "quarry_floor": "#7a6e62",
    "plaster_in": "#dcd6c6",
    "oilskin_yel": "#d4a62a",
    "lamp_glow": "#f5e3a4",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("brass", "stainless", "glass_dark", "glass_bottle", "lamp_glow", "copper_patina")
    m = {k: oc.mat(k, v, rough=0.34 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("damhead_water_office")
    b.first = m["gritstone"]

    W, D = 8.00, 6.50       # X: -4.00..+4.00, Z: -3.25..+3.25
    T = 0.36                # heavy stone wall thickness
    FLOOR_Y = 0.04
    WALL_TOP = 3.45

    # --- 1. Footing Skirt, Flush Concrete Aprons & Quarry-Tile Floor ---
    b.box((0.0, -0.225, 0.0), (W + 0.16, 0.45, D + 0.16), m["limestone_dk"], solid=True)
    # Front (+Z) concrete road apron & rear (-Z) lakeside walk apron (flush at y = 0.03)
    b.box((0.0, 0.015, D / 2.0 + 0.58), (W + 0.20, 0.04, 1.16), m["limestone_dk"], solid=True)
    b.box((1.40, 0.015, -D / 2.0 - 0.48), (2.40, 0.04, 0.96), m["limestone_dk"], solid=True)
    # Walkable interior quarry-tile floor slab (y = 0.00..0.04 m)
    b.box((0.0, FLOOR_Y / 2.0, 0.0), (W - 0.10, FLOOR_Y, D - 0.10), m["quarry_floor"], solid=True)

    # --- 2. Coursed Gritstone Outer Walls (walkable doors + tall 6-pane windows) ---
    # South front wall (+Z, z = +3.07): front door (x = -1.20, 1.20 x 2.25) + east window (x = +1.75, 1.50 x 1.50)
    b.wall("x", D / 2.0 - T / 2.0, -W / 2.0, W / 2.0, WALL_TOP, m["gritstone"],
           gaps=[(-1.20, 1.20, FLOOR_Y, FLOOR_Y + 2.25), (1.75, 1.50, 1.10, 2.60)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -3.07): rear door (x = +1.40, 1.10 x 2.15) + west reservoir-watch window (x = -1.70, 1.80 x 1.50)
    b.wall("x", -D / 2.0 + T / 2.0, -W / 2.0, W / 2.0, WALL_TOP, m["gritstone"],
           gaps=[(1.40, 1.10, FLOOR_Y, FLOOR_Y + 2.15), (-1.70, 1.80, 1.10, 2.60)],
           thick=T, bottom=FLOOR_Y, solid=True)
    # West wall (-X, x = -3.82): centered window (z = 0.0, 1.50 x 1.50)
    b.wall("z", -W / 2.0 + T / 2.0, -D / 2.0 + T, D / 2.0 - T, WALL_TOP, m["gritstone"],
           gaps=[(0.0, 1.50, 1.10, 2.60)], thick=T, bottom=FLOOR_Y, solid=True)
    # East wall (+X, x = +3.82): centered window (z = 0.0, 1.50 x 1.50)
    b.wall("z", W / 2.0 - T / 2.0, -D / 2.0 + T, D / 2.0 - T, WALL_TOP, m["gritstone"],
           gaps=[(0.0, 1.50, 1.10, 2.60)], thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed limestone plinth bands (strictly broken at the two doorways!) & corner quoins
    b.box((-2.90, 0.38, D / 2.0 + 0.02), (2.20, 0.72, 0.05), m["limestone"])
    b.box((1.70, 0.38, D / 2.0 + 0.02), (4.60, 0.72, 0.05), m["limestone"])
    b.box((-1.58, 0.38, -D / 2.0 - 0.02), (4.84, 0.72, 0.05), m["limestone"])
    b.box((2.98, 0.38, -D / 2.0 - 0.02), (2.04, 0.72, 0.05), m["limestone"])
    for side in (-1, 1):
        b.box((side * (W / 2.0 + 0.02), 0.38, 0.0), (0.05, 0.72, D + 0.06), m["limestone"])
    # Alternating dressed limestone corner quoins
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(5):
                qy = 0.98 + k * 0.48
                qw = 0.44 if k % 2 == 0 else 0.32
                qd = 0.32 if k % 2 == 0 else 0.44
                b.box((sx * (W / 2.0 - qw / 2.0 + 0.03), qy, sz * (D / 2.0 - qd / 2.0 + 0.03)),
                      (qw, 0.36, qd), m["limestone"])
    # Continuous projecting limestone cornice frieze beneath eaves
    b.box((0.0, WALL_TOP - 0.10, 0.0), (W + 0.24, 0.22, D + 0.24), m["limestone"])

    # Window glazing, limestone sills/lintels, and dark-iron mullions
    def add_window(along, at, mid, width, sill=1.10, head=2.60):
        h = head - sill
        cy = (sill + head) / 2.0
        if along == "x":
            sign = 1 if at > 0 else -1
            b.box((mid, cy, at), (width - 0.04, h - 0.04, 0.06), m["glass_dark"], solid=True)
            b.box((mid, sill - 0.05, at + sign * 0.14), (width + 0.24, 0.12, 0.22), m["limestone"])
            b.box((mid, head + 0.08, at + sign * 0.10), (width + 0.26, 0.18, 0.20), m["limestone"])
            # 6-pane mullions (>= 4 cm)
            b.box((mid, cy, at + sign * 0.04), (0.045, h, 0.05), m["cast_iron"])
            for ry in (sill + h / 3.0, sill + 2.0 * h / 3.0):
                b.box((mid, ry, at + sign * 0.04), (width, 0.045, 0.05), m["cast_iron"])
        else:
            sign = 1 if at > 0 else -1
            b.box((at, cy, mid), (0.06, h - 0.04, width - 0.04), m["glass_dark"], solid=True)
            b.box((at + sign * 0.14, sill - 0.05, mid), (0.22, 0.12, width + 0.24), m["limestone"])
            b.box((at + sign * 0.10, head + 0.08, mid), (0.20, 0.18, width + 0.26), m["limestone"])
            b.box((at + sign * 0.04, cy, mid), (0.05, h, 0.045), m["cast_iron"])
            for ry in (sill + h / 3.0, sill + 2.0 * h / 3.0):
                b.box((at + sign * 0.04, ry, mid), (0.05, 0.045, width), m["cast_iron"])

    add_window("x", D / 2.0 - T / 2.0, 1.75, 1.50)
    add_window("x", -D / 2.0 + T / 2.0, -1.70, 1.80)
    add_window("z", -W / 2.0 + T / 2.0, 0.0, 1.50)
    add_window("z", W / 2.0 - T / 2.0, 0.0, 1.50)

    # --- 3. Front & Rear Door Frames, Swung-Open Doors, Corbelled Hood & Signs ---
    # Front door (+Z, x = -1.20): limestone jamb surround, corbelled entrance hood, swung-in navy door
    for dx in (-0.64, 0.64):
        b.box((-1.20 + dx, 1.18, D / 2.0 + 0.02), (0.12, 2.28, 0.14), m["limestone"])
    b.box((-1.20, 2.42, D / 2.0 + 0.04), (1.60, 0.24, 0.18), m["limestone"])
    # Corbelled stone entrance hood over front door (z = +3.25..+4.10)
    b.box((-1.20, 2.58, D / 2.0 + 0.44), (1.92, 0.16, 0.90), m["limestone"], solid=True)
    for cx in (-2.04, -0.36):
        b.beam((cx, 2.10, D / 2.0 + 0.06), (cx, 2.52, D / 2.0 + 0.72), 0.14, 0.16, m["limestone"])
    # Swung-open navy timber door leaf inside west jamb (clear of 1.20 m doorway)
    b.box((-1.74, FLOOR_Y + 1.10, D / 2.0 - 0.78), (0.07, 2.18, 1.06), m["navy_door"])
    # Brass wall bulkhead lantern beside front door
    b.box((-2.28, 2.10, D / 2.0 + 0.10), (0.16, 0.24, 0.18), m["brass"])
    b.box((-2.28, 2.04, D / 2.0 + 0.14), (0.10, 0.12, 0.10), m["lamp_glow"])
    # Carved stone header tablet (`sign_panel`) centered over front entrance above hood
    b.box((-1.20, 2.94, D / 2.0 + 0.06), (2.28, 0.42, 0.08), m["limestone"])
    b.box((-1.20, 2.94, D / 2.0 + 0.11), (2.10, 0.32, 0.04), m["sign_panel"])

    # Rear gauge-walk door (-Z, x = +1.40): limestone lintel, jambs & swung-in navy door
    for dx in (-0.59, 0.59):
        b.box((1.40 + dx, 1.12, -D / 2.0 - 0.02), (0.10, 2.18, 0.12), m["limestone"])
    b.box((1.40, 2.28, -D / 2.0 - 0.02), (1.38, 0.20, 0.14), m["limestone"])
    b.box((1.88, FLOOR_Y + 1.06, -D / 2.0 + 0.76), (0.07, 2.08, 0.96), m["navy_door"])

    # Exterior front-apron glazed Works Board notice cabinet (`sign_panel`) & grounded bench
    # Mounted cleanly on twin steel legs on east front apron clear of the east window
    for px in (2.82, 3.84):
        b.box((px, 1.04, D / 2.0 + 0.58), (0.07, 2.08, 0.07), m["cast_iron"], solid=True)
    b.box((3.33, 1.66, D / 2.0 + 0.58), (1.12, 0.84, 0.12), m["navy_door"], solid=True)
    b.box((3.33, 2.11, D / 2.0 + 0.58), (1.20, 0.06, 0.18), m["copper_patina"])
    b.box((3.33, 1.66, D / 2.0 + 0.65), (0.98, 0.70, 0.04), m["sign_panel"])
    # Grounded gritstone-and-oak bench beneath front east window (z = +3.72, x = +1.45)
    b.box((1.45, 0.46, D / 2.0 + 0.46), (1.56, 0.08, 0.44), m["oak_table"], solid=True)
    for lx in (0.86, 2.04):
        b.box((lx, 0.23, D / 2.0 + 0.46), (0.16, 0.42, 0.40), m["limestone"], solid=True)

    # --- 4. Hipped Welsh-Slate Roof & Louvered Verdigris Copper Cupola ---
    # Interior plaster ceiling deck sealing the eaves cleanly
    b.box((0.0, WALL_TOP - 0.08, 0.0), (W - 0.20, 0.12, D - 0.20), m["plaster_in"], solid=True)
    # Four-sided hipped slate roof prism (8.70 x 7.20 m eaves -> 2.10 x 0.40 m ridge at y = 5.10 m)
    b.seen.prism((0.0, 0.0, WALL_TOP, W + 0.70, D + 0.70),
                 (0.0, 0.0, 5.10, 2.10, 0.44), m["slate_roof"])
    b.solid.prism((0.0, 0.0, WALL_TOP, W + 0.70, D + 0.70),
                  (0.0, 0.0, 5.10, 2.10, 0.44), b.first)
    # Copper ridge cap flashing
    b.box((0.0, 5.12, 0.0), (2.16, 0.08, 0.48), m["copper_patina"])
    # Central square louvered verdigris copper vent cupola (seated into ridge y = 4.95..5.65 m)
    b.box((0.0, 5.18, 0.0), (0.92, 0.46, 0.92), m["copper_patina"])
    b.box((0.0, 5.26, 0.0), (0.96, 0.18, 0.96), m["cast_iron"])   # dark louver band
    b.seen.prism((0.0, 0.0, 5.41, 1.06, 1.06), (0.0, 0.0, 5.72, 0.10, 0.10), m["copper_patina"])
    b.box((0.0, 5.80, 0.0), (0.05, 0.22, 0.05), m["brass"])       # brass finial spike

    # --- 5. Walkable Interior: Contour Map Table, Intake Valve Wall & Lab Bench ---
    # 5a. North-West Drowned-Village Contour Map Table & Telemetry Desk (x = -1.95, z = -1.85)
    TX, TZ = -1.95, -1.85
    b.box((TX, FLOOR_Y + 0.80, TZ), (2.10, 0.08, 1.16), m["oak_table"], solid=True)
    for lx in (-0.92, 0.92):
        for lz in (-0.46, 0.46):
            b.box((TX + lx, FLOOR_Y + 0.39, TZ + lz), (0.09, 0.78, 0.09), m["oak_table"], solid=True)
    # 1913 survey chart sheet laid on map table + brass strip-chart recorder case + digital terminal
    b.box((TX - 0.28, FLOOR_Y + 0.86, TZ), (1.16, 0.035, 0.84), m["map_paper"])
    b.box((TX + 0.58, FLOOR_Y + 1.00, TZ - 0.18), (0.42, 0.32, 0.34), m["brass"])
    b.box((TX + 0.58, FLOOR_Y + 1.02, TZ + 0.28), (0.34, 0.36, 0.28), m["cast_iron"])

    # 5b. West Cast-Iron Intake Standpipe, Red Valve Wheel & Brass Pressure Gauges (x = -3.32, z = +0.85)
    VX, VZ = -3.32, 0.85
    b.box((VX, FLOOR_Y + 0.52, VZ), (0.34, 1.04, 0.34), m["cast_iron"], solid=True)
    b.box((VX, FLOOR_Y + 1.12, VZ), (0.24, 0.24, 0.24), m["cast_iron"])
    # Red cast-iron spoked valve wheel facing east (+X) at y = 1.18 m
    b.seen.disc(bl((VX + 0.20, FLOOR_Y + 1.14, VZ)), 0.28, 0.06, m["valve_red"], axis="x", sides=10)
    b.box((VX + 0.10, FLOOR_Y + 1.14, VZ), (0.22, 0.06, 0.06), m["brass"])
    # Brass gauge board & three round pressure dials mounted above standpipe on west wall
    b.box((-W / 2.0 + T + 0.04, 1.92, VZ), (0.06, 0.56, 1.36), m["oak_table"])
    for gz in (VZ - 0.40, VZ, VZ + 0.40):
        b.seen.disc(bl((-W / 2.0 + T + 0.09, 1.92, gz)), 0.14, 0.06, m["brass"], axis="x", sides=10)
        b.seen.disc(bl((-W / 2.0 + T + 0.11, 1.92, gz)), 0.10, 0.04, m["map_paper"], axis="x", sides=10)

    # 5c. East Slate Water-Sample Lab Bench, Stainless Sink & Yellow Oilskin Locker
    b.box((3.22, FLOOR_Y + 0.44, 0.10), (0.82, 0.88, 2.40), m["oak_table"], solid=True)
    b.box((3.22, FLOOR_Y + 0.90, 0.10), (0.86, 0.06, 2.46), m["lab_slate"], solid=True)
    b.box((3.22, FLOOR_Y + 0.94, -0.55), (0.52, 0.05, 0.62), m["stainless"])   # lab sink basin
    b.box((3.52, FLOOR_Y + 1.10, -0.55), (0.06, 0.28, 0.06), m["stainless"])   # gooseneck faucet
    # Rack of glass reservoir water-sample bottles
    for bz in (0.35, 0.52, 0.69, 0.86):
        b.seen.disc(bl((3.18, FLOOR_Y + 1.05, bz)), 0.045, 0.22, m["glass_bottle"], axis="z", sides=6)
    # Yellow oilskin locker in south-east corner (x = +3.24, z = +2.38, clear of front east window)
    b.box((3.24, FLOOR_Y + 0.96, 2.38), (0.62, 1.92, 0.72), m["cast_iron"], solid=True)
    b.box((2.91, FLOOR_Y + 1.24, 2.38), (0.04, 0.86, 0.36), m["oilskin_yel"])  # hanging rain slicker
    # Two interior warm ceiling pendants
    for lx in (-1.40, 1.40):
        b.box((lx, WALL_TOP - 0.28, 0.0), (0.05, 0.26, 0.05), m["cast_iron"])
        b.seen.disc(bl((lx, WALL_TOP - 0.42, 0.0)), 0.18, 0.08, m["lamp_glow"], axis="z", sides=8)

    notes = (
        "Damhead Works Board Gauge House & Water Office (`damhead_water_office`, 8.0 x 6.5 m, +Z "
        "road front, -Z dam crest walk): 1913 coursed gritstone walls with limestone plinth, quoins, "
        "cornice, hipped Welsh-slate roof (5.10 m ridge), and louvered copper cupola (5.65 m). "
        "Step-free open 1.20 x 2.25 m front navy door beneath corbelled stone hood and 1.10 x 2.15 m "
        "rear lakeside door. Walkable interior holds the 1913 drowned-village contour map table, "
        "brass level recorder & digital telemetry terminal, west cast-iron intake standpipe with red "
        "valve wheel & three brass pressure gauges, east slate sample lab bench & oilskin locker. "
        "Exterior front apron carries a grounded stone-and-oak bench, glazed Works Board notice "
        "cabinet (`sign_panel`), and carved doorway header tablet (`sign_panel`)."
    )
    record = oc.export("damhead_water_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT damhead_water_office:", rec["size_m"], "tris:", rec.get("triangles"))
