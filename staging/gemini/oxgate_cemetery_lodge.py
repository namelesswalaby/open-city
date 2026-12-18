"""Standing List Round 3: Oxgate Old Cemetery Gatehouse & Caretaker Lodge (`oxgate_cemetery_lodge`).

Design sheet: staging/gemini/design_oxgate_cemetery_lodge.md
13.0 x 10.0 m 1888 Indiana-limestone Gothic-Revival carriage gatehouse (+Z road out of town,
-Z cemetery drives & headstones; fills docs/towns/oxgate.md item 31):
  * Central drive-through carriage archway (4.20 m clear wide x 3.85 m clear tall, stepped
    limestone voussoirs, twin wrought-iron carriage gates pinned cleanly open along the inner
    arch piers leaving >= 3.96 m clear drive width) beneath a steep slate gatehouse gable
    (7.80 m ridge) carrying a carved blank limestone `sign_panel` (3.60 x 0.56 m) above the arch.
  * West walkable caretaker's lodge & ledger office (4.4 x 8.4 m, steep slate roof to 6.85 m,
    west limestone chimney to 8.10 m): step-free 1.20 x 2.25 m oak doorway opening onto the
    carriage arch and 1.10 x 2.15 m rear cemetery door; interior holds the oak burial-ledger &
    plot-map counter, leather ledger, lookup terminal, west stone hearth with cast-iron potbelly
    stove & flue, and north register bookcase.
  * East arched pedestrian walk (1.80 x 2.85 m clear, with hanging tolling rope) beside a stone
    grounds-tool alcove (open -Z door, workbench, spade, hose), crowned above the arch junction
    by an open Indiana-limestone bellcote (to 10.15 m) housing a weathered bronze tolling bell.
  * Exterior front-west glazed section-map notice cabinet (`sign_panel`) and carved stone bench.

Run with Blender (exports mods/base/models/oxgate_cemetery_lodge.glb and art/data/oxgate_cemetery_lodge.json).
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
    "limestone": "#b8b0a0",
    "limestone_lt": "#d4cdc0",
    "limestone_dk": "#968e7f",
    "slate_roof": "#3d434a",
    "wrought_iron": "#24272b",
    "oak_dark": "#5c412b",
    "oak_mid": "#7d5b3b",
    "bronze_bell": "#7e6844",
    "brass": "#bd9845",
    "flagstone": "#5e5d59",
    "gravel_drive": "#948f84",
    "glass_dark": "#314450",
    "plaster_in": "#dfd9c8",
    "ledger_red": "#7a2c28",
    "map_paper": "#e4dcc6",
    "rope_hemp": "#b49c74",
    "hose_green": "#3a6e4a",
    "lamp_glow": "#f5e3a4",
    "sign_panel": "#f0ece0",
}


def build():
    oc.reset()
    shiny = ("bronze_bell", "brass", "glass_dark", "lamp_glow")
    m = {k: oc.mat(k, v, rough=0.36 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_cemetery_lodge")
    b.first = m["limestone"]

    FLOOR_Y = 0.04
    T = 0.40

    # --- 1. Footing Skirts, Flush Gravel Driveways & Dark Flagstone Floors ---
    # Gravel carriage driveway & pedestrian walk running flush through +Z to -Z
    b.box((0.0, 0.015, 0.0), (4.30, 0.036, 9.80), m["gravel_drive"])
    b.box((3.00, 0.015, 0.0), (1.90, 0.036, 9.20), m["gravel_drive"])
    # West caretaker lodge footing & flagstone floor (X: -6.50..-2.10, Z: -4.20..+4.20)
    b.box((-4.30, -0.225, 0.0), (4.56, 0.45, 8.56), m["limestone_dk"], solid=True)
    b.box((-4.30, FLOOR_Y / 2.0, 0.0), (4.30, FLOOR_Y, 8.30), m["flagstone"], solid=True)
    b.box((-4.30, 0.016, 4.65), (4.40, 0.04, 0.90), m["limestone_dk"], solid=True)   # front bench apron
    # East tool alcove footing & flagstone floor (X: +3.90..+6.50, Z: -3.60..+3.60)
    b.box((5.20, -0.225, 0.0), (2.76, 0.45, 7.36), m["limestone_dk"], solid=True)
    b.box((5.20, FLOOR_Y / 2.0, 0.0), (2.50, FLOOR_Y, 7.10), m["flagstone"], solid=True)
    # Central east arch pier footing (between carriage arch x = +2.10 and ped walk x = +2.10)
    # Actually place a sturdy 0.60 m limestone pier at x = +2.10..+2.70 (carriage arch: -2.10..+2.10;
    # pier: +2.10..+2.70; ped walk: +2.70..+4.50 -> 1.80 m clear; tool room: +4.50..+6.50!)
    b.box((2.40, -0.225, 0.0), (0.76, 0.45, 7.00), m["limestone_dk"], solid=True)

    # --- 2. Central Drive-Through Carriage Archway (X: -2.10..+2.10, Z: -3.40..+3.40) ---
    # Clear opening: 4.20 m wide x 3.85 m high (top soffit at y = 3.85 m, bridge wall 3.85..5.40 m)
    # East freestanding arch pier (x = +2.10..+2.70, z = -3.40..+3.40, y = 0.00..5.40 m)
    b.box((2.40, 2.70, 0.0), (0.60, 5.40, 6.80), m["limestone"], solid=True)
    b.box((2.40, 0.45, 0.0), (0.70, 0.90, 6.92), m["limestone_lt"])   # dressed plinth
    # Bridge ceiling/upper chamber spanning cleanly over carriage arch (x = -2.30..+2.70, y = 3.85..5.40)
    b.box((0.20, 4.625, 0.0), (5.00, 1.55, 6.80), m["limestone"], solid=True)
    # Decorative arched stone spandrel haunches & pale limestone voussoir trim at +Z and -Z arch mouths
    for az in (-3.42, 3.42):
        # Corner spandrel corbels softening the arch corners without intruding below 3.40 m at edges
        for side in (-1, 1):
            b.beam((side * 2.10, 3.30, az), (side * 1.45, 3.88, az), 0.24, 0.24, m["limestone_lt"])
        b.box((0.0, 3.92, az), (3.10, 0.24, 0.22), m["limestone_lt"])
        # Keystone at arch crown
        b.box((0.0, 4.00, az + (0.04 if az > 0 else -0.04)), (0.36, 0.44, 0.16), m["limestone_lt"])
    # Prominent blank carved limestone cemetery name tablet (`sign_panel`) above front (+Z) arch
    b.box((0.0, 4.72, 3.46), (3.76, 0.68, 0.12), m["limestone_lt"])
    b.box((0.0, 4.72, 3.54), (3.54, 0.50, 0.05), m["sign_panel"])

    # Steep Welsh-slate gatehouse bridge gable roof (X: -2.40..+2.85, Z: -3.85..+3.85, y = 5.40..7.80 m)
    b.gable((0.22, 5.40, 0.0), (5.30, 7.70), 2.40, m["slate_roof"], ridge="z",
            ends=m["limestone"], solid=True)
    # Dressed limestone gable verge coping along front & rear bridge gable rakes
    for gz in (-3.86, 3.86):
        for side in (-1, 1):
            b.beam((0.22, 7.84, gz), (0.22 + side * 2.66, 5.38, gz), 0.14, 0.12, m["limestone_lt"])

    # Twin wrought-iron carriage gate leaves pinned cleanly open along the inner arch walls
    # (x = -1.98 and x = +1.98 -> exact 3.96 m clear drive width!)
    for side in (-1, 1):
        gx = side * 1.98
        # Top, mid & bottom horizontal iron rails (2.10 m long along Z: +1.10..+3.20)
        for ry in (0.35, 1.35, 2.35):
            b.box((gx, ry, 2.15), (0.05, 0.06, 2.10), m["wrought_iron"])
        # Vertical iron pickets (>= 4 cm thick, grounded heel & hinge pintles)
        for k in range(7):
            pz = 1.15 + k * 0.33
            b.box((gx, 1.40, pz), (0.045, 2.35, 0.045), m["wrought_iron"])

    # --- 3. West Walkable Caretaker's Lodge & Ledger Office (X: -6.50..-2.10, Z: -4.20..+4.20) ---
    W_EAVE = 3.90
    W_RIDGE = 6.85
    # East wall facing carriage arch (x = -2.30): open 1.20 x 2.25 m oak lodge door at z = +1.10
    b.wall("z", -2.10 - T / 2.0, -4.20, 4.20, W_EAVE, m["limestone"],
           gaps=[(1.10, 1.20, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y, solid=True)
    # North rear wall (-Z, z = -4.00): open 1.10 x 2.15 m rear cemetery door at x = -4.30
    b.wall("x", -4.20 + T / 2.0, -6.50, -2.10, W_EAVE, m["limestone"],
           gaps=[(-4.30, 1.10, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y, solid=True)
    # South front wall (+Z, z = +4.00): tall Gothic-proportioned lodge window at x = -4.30 (1.30 x 1.65 m)
    b.wall("x", 4.20 - T / 2.0, -6.50, -2.10, W_EAVE, m["limestone"],
           gaps=[(-4.30, 1.30, 1.20, 2.85)], thick=T, bottom=FLOOR_Y, solid=True)
    # West outer wall (-X, x = -6.30): flanking window at z = +1.60 (1.20 x 1.50 m)
    b.wall("z", -6.50 + T / 2.0, -4.20 + T, 4.20 - T, W_EAVE, m["limestone"],
           gaps=[(1.60, 1.20, 1.20, 2.70)], thick=T, bottom=FLOOR_Y, solid=True)

    # Dressed corner quoins, plinth, windows & oak doors for West Lodge
    b.box((-4.30, 0.42, 4.22), (4.48, 0.78, 0.06), m["limestone_lt"])
    b.box((-6.52, 0.42, 0.0), (0.06, 0.78, 8.48), m["limestone_lt"])
    for sz in (-1, 1):
        for k in range(5):
            qy = 1.05 + k * 0.54
            b.box((-6.34, qy, sz * 4.04), (0.42, 0.38, 0.36), m["limestone_lt"])
    # Front lodge window glazing, sill, hood & iron mullions
    b.box((-4.30, 2.025, 4.00), (1.26, 1.61, 0.06), m["glass_dark"], solid=True)
    b.box((-4.30, 1.14, 4.18), (1.54, 0.12, 0.22), m["limestone_lt"])
    b.box((-4.30, 2.94, 4.14), (1.58, 0.18, 0.20), m["limestone_lt"])
    b.box((-4.30, 2.025, 4.05), (0.045, 1.61, 0.05), m["wrought_iron"])
    b.box((-4.30, 2.025, 4.05), (1.26, 0.045, 0.05), m["wrought_iron"])
    # West lodge window
    b.box((-6.30, 1.95, 1.60), (0.06, 1.46, 1.16), m["glass_dark"], solid=True)
    b.box((-6.48, 1.14, 1.60), (0.22, 0.12, 1.44), m["limestone_lt"])
    b.box((-6.44, 2.78, 1.60), (0.20, 0.18, 1.48), m["limestone_lt"])
    # Swung-open oak door leaves (arch-side door & rear cemetery door)
    b.box((-2.85, FLOOR_Y + 1.10, 0.56), (1.06, 2.18, 0.06), m["oak_dark"])
    b.box((-3.82, FLOOR_Y + 1.06, -3.44), (0.06, 2.08, 0.98), m["oak_dark"])
    # Steep slate roof on West Lodge (ridge along Z: X -6.86..-1.80, Z -4.55..+4.55)
    b.box((-4.30, W_EAVE - 0.06, 0.0), (4.20, 0.12, 8.10), m["plaster_in"], solid=True)
    b.gable((-4.35, W_EAVE, 0.0), (5.00, 9.10), W_RIDGE - W_EAVE, m["slate_roof"], ridge="z",
            ends=m["limestone"], solid=True)
    # Limestone verge coping on west lodge front & rear gable rakes
    for gz in (-4.56, 4.56):
        for side in (-1, 1):
            b.beam((-4.35, W_RIDGE + 0.04, gz), (-4.35 + side * 2.52, W_EAVE - 0.02, gz),
                   0.13, 0.11, m["limestone_lt"])
    # Tall Indiana-limestone fireplace chimney stack on west gable wall (x = -6.50, z = -1.20, y = 0..8.10)
    b.box((-6.56, 4.05, -1.20), (0.76, 8.10, 1.24), m["limestone"], solid=True)
    b.box((-6.56, 8.14, -1.20), (0.90, 0.18, 1.38), m["limestone_lt"])
    b.box((-6.56, 8.34, -1.20), (0.34, 0.26, 0.34), m["limestone_dk"])

    # Exterior front-west glazed section-map cabinet (`sign_panel`) & carved stone waiting bench
    b.box((-3.05, 1.88, 4.26), (0.96, 0.78, 0.10), m["wrought_iron"], solid=True)
    b.box((-3.05, 1.88, 4.32), (0.84, 0.66, 0.04), m["sign_panel"])
    b.box((-4.65, 0.46, 4.62), (1.60, 0.10, 0.48), m["limestone_lt"], solid=True)
    for lx in (-5.24, -4.06):
        b.box((lx, 0.23, 4.62), (0.18, 0.42, 0.42), m["limestone_dk"], solid=True)

    # Walkable interior of West Caretaker's Lodge: ledger desk, hearth & stove, register bookcase
    # Oak Burial-Ledger & Plot-Map Desk (x = -4.95, z = +1.70)
    b.box((-4.95, FLOOR_Y + 0.80, 1.70), (1.60, 0.08, 0.96), m["oak_mid"], solid=True)
    for lx in (-0.68, 0.68):
        for lz in (-0.38, 0.38):
            b.box((-4.95 + lx, FLOOR_Y + 0.39, 1.70 + lz), (0.08, 0.78, 0.08), m["oak_dark"], solid=True)
    b.box((-5.20, FLOOR_Y + 0.87, 1.65), (0.58, 0.06, 0.42), m["ledger_red"])   # 1888 burial ledger
    b.box((-4.52, FLOOR_Y + 0.86, 1.76), (0.64, 0.035, 0.48), m["map_paper"])   # section map sheet
    b.box((-4.60, FLOOR_Y + 1.00, 1.38), (0.34, 0.28, 0.14), m["wrought_iron"]) # lookup terminal
    b.seen.disc(bl((-5.52, FLOOR_Y + 1.04, 1.42)), 0.10, 0.36, m["brass"], axis="z", sides=8)
    # West Stone Hearth & Cast-Iron Potbelly Stove (x = -5.70, z = -1.20)
    b.box((-5.72, FLOOR_Y + 0.06, -1.20), (0.86, 0.12, 1.36), m["limestone_lt"], solid=True)
    b.seen.disc(bl((-5.68, FLOOR_Y + 0.62, -1.20)), 0.26, 1.00, m["wrought_iron"], axis="z", sides=10)
    b.seen.disc(bl((-5.68, FLOOR_Y + 2.40, -1.20)), 0.09, 2.65, m["wrought_iron"], axis="z", sides=8)
    # North Oak Register Bookcase (x = -5.55, z = -3.55, clear of rear door at x = -4.30)
    b.box((-5.58, FLOOR_Y + 0.96, -3.52), (1.04, 1.92, 0.48), m["oak_dark"], solid=True)
    for sy in (0.65, 1.15, 1.60):
        b.box((-5.58, FLOOR_Y + sy, -3.48), (0.88, 0.24, 0.34), m["ledger_red"])

    # --- 4. East Pedestrian Archway, Grounds-Tool Alcove & Open Stone Bellcote ---
    # Pedestrian arch clear walk: X = +2.70..+4.50 (1.80 m wide x 2.85 m high)
    # Stone bridge over pedestrian walk (y = 2.85..3.90 m, z = -3.60..+3.60)
    b.box((3.60, 3.375, 0.0), (1.90, 1.05, 7.20), m["limestone"], solid=True)
    for az in (-3.62, 3.62):
        b.box((3.60, 2.92, az), (1.96, 0.20, 0.18), m["limestone_lt"])
    # Hanging hemp tolling rope & brass ring beside east arch pier (x = +2.84, z = 0.0)
    b.box((2.84, 2.02, 0.0), (0.045, 1.72, 0.045), m["rope_hemp"])
    b.seen.disc(bl((2.84, 1.16, 0.0)), 0.07, 0.04, m["brass"], axis="y", sides=8)

    # East Stone Grounds-Tool Alcove (X: +4.50..+6.50, Z: -3.60..+3.60, eaves y = 3.90 m)
    b.wall("z", 4.50 + T / 2.0, -3.60, 3.60, 3.90, m["limestone"], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("z", 6.50 - T / 2.0, -3.60, 3.60, 3.90, m["limestone"], thick=T, bottom=FLOOR_Y, solid=True)
    b.wall("x", 3.60 - T / 2.0, 4.50, 6.50, 3.90, m["limestone"],
           gaps=[(5.50, 0.90, 1.35, 2.55)], thick=T, bottom=FLOOR_Y, solid=True)
    b.box((5.50, 1.95, 3.40), (0.86, 1.16, 0.06), m["glass_dark"], solid=True)
    b.box((5.50, 1.30, 3.58), (1.14, 0.10, 0.18), m["limestone_lt"])
    b.box((5.50, 2.62, 3.54), (1.16, 0.16, 0.18), m["limestone_lt"])
    # Open rear (-Z) tool door (x = +5.50, 1.15 x 2.15 m)
    b.wall("x", -3.60 + T / 2.0, 4.50, 6.50, 3.90, m["limestone"],
           gaps=[(5.50, 1.15, FLOOR_Y, FLOOR_Y + 2.15)], thick=T, bottom=FLOOR_Y, solid=True)
    # East wing steep slate gable roof covering pedestrian arch + tool alcove (X: +2.50..+6.85)
    b.gable((4.70, 3.90, 0.0), (4.40, 7.90), 2.50, m["slate_roof"], ridge="z",
            ends=m["limestone"], solid=True)
    for gz in (-3.96, 3.96):
        for side in (-1, 1):
            b.beam((4.70, 6.44, gz), (4.70 + side * 2.22, 3.88, gz), 0.13, 0.11, m["limestone_lt"])
    # Corner quoins & plinth on east facade
    b.box((6.52, 0.42, 0.0), (0.06, 0.78, 7.28), m["limestone_lt"])
    for sz in (-1, 1):
        for k in range(5):
            qy = 1.05 + k * 0.54
            b.box((6.34, qy, sz * 3.44), (0.38, 0.38, 0.36), m["limestone_lt"])
    # Tool alcove interior: workbench, leaning spade, coiled green watering hose
    b.box((5.50, FLOOR_Y + 0.42, 2.75), (1.15, 0.84, 0.62), m["oak_mid"], solid=True)
    b.beam((5.85, FLOOR_Y + 0.06, 1.10), (6.05, FLOOR_Y + 1.55, 1.65), 0.05, 0.05, m["oak_dark"])
    b.seen.disc(bl((5.25, FLOOR_Y + 0.12, 0.85)), 0.28, 0.16, m["hose_green"], axis="z", sides=10)

    # --- 5. Open Gothic Limestone Bellcote & Bronze Tolling Bell (x = +2.40, y = 7.20..10.45 m) ---
    # Oriented facing +Z (road) so daylight and the bronze bell show cleanly through the open arch!
    BCX = 2.40
    # Base stone pedestal emerging solidly from bridge roof (y = 6.20..7.55 m)
    b.box((BCX, 6.88, 0.0), (1.36, 1.36, 0.96), m["limestone"], solid=True)
    b.box((BCX, 7.58, 0.0), (1.52, 0.14, 1.12), m["limestone_lt"])
    # Twin stone bellcote piers spaced along X (x = BCX +- 0.50) framing an open 0.72 m bell arch!
    for bx in (-0.50, 0.50):
        b.box((BCX + bx, 8.34, 0.0), (0.28, 1.44, 0.64), m["limestone"], solid=True)
    # Pointed stone bellcote gable cap (y = 9.05..9.97 m) + wrought-iron cross finial (to 10.48 m)
    b.gable((BCX, 9.05, 0.0), (1.44, 0.82), 0.92, m["limestone_lt"], ridge="z",
            ends=m["limestone"], solid=True)
    b.box((BCX, 10.22, 0.0), (0.06, 0.56, 0.06), m["wrought_iron"])
    b.box((BCX, 10.30, 0.0), (0.34, 0.06, 0.06), m["wrought_iron"])
    # Hanging weathered bronze tolling bell suspended cleanly in daylight inside the open arch
    b.box((BCX, 8.94, 0.0), (0.76, 0.12, 0.12), m["oak_dark"])   # timber bell yoke beam
    b.seen.lathe((BCX, 0.0), [(8.24, 0.28), (8.36, 0.21), (8.62, 0.16), (8.82, 0.12), (8.90, 0.0)],
                 10, m["bronze_bell"])

    notes = (
        "Oxgate Old Cemetery Gatehouse & Caretaker Lodge (`oxgate_cemetery_lodge`, 13.0 x 10.0 m, "
        "+Z road out of town, -Z cemetery grounds; docs/towns/oxgate.md item 31): 1888 Indiana-limestone "
        "Gothic-Revival carriage gatehouse with wide 4.20 x 3.85 m drive-through central arch, pinned-open "
        "wrought-iron carriage gates (3.96 m clear drive width), carved blank arch `sign_panel`, walkable "
        "west caretaker's ledger & plot-map office (oak ledger desk, hearth & potbelly stove, chimney, "
        "register bookcase, front-west section map `sign_panel` & stone bench), east 1.80 x 2.85 m arched "
        "pedestrian passage with tolling rope, stone grounds-tool alcove, and a proud open limestone "
        "bellcote (10.45 m finial) housing a weathered bronze tolling bell."
    )
    record = oc.export("oxgate_cemetery_lodge", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    return record


if __name__ == "__main__":
    rec = build()
    print("BUILT oxgate_cemetery_lodge:", rec["size_m"], "tris:", rec.get("triangles"))
