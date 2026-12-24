"""Standing List Round 19 (4/4, Oxgate): 1904 Railroad Ice House & Cold-Storage Plant (`oxgate_ice_house`).

Design sheet: `staging/gemini/design_oxgate_ice_house.md`.
Canonical lore (`mods/base/lore/city.md:675-689`, `docs/towns/oxgate.md`): Windowless thick-walled
1904 Midwest red-brick railroad ice house & cold-storage vault with elevated reefer icing dock,
louvered rooftop ventilator cupola, open steel-banded insulated freezer portal, and stacked pale-blue
ice blocks inside.

Key dimensions:
  - Overall: ~19.60 m wide (16.40 m brick hall x = -8.20..+8.20 m + west dock stairs & east walk ramp)
    x 13.40 m deep (10.00 m hall z = -5.00..+5.00 m + 2.60 m +Z icing dock to +7.60 m) x 12.65 m tall
    to louvered rooftop ventilator cupola.
  - Windowless stepped-pilaster red-brick masonry cold hall with Indiana-limestone plinth/belt/coping,
    dark-slate gable roof, louvered timber ventilator monitor, and rear steel brine-condenser louver bank.
  - Elevated +Z timber icing dock (y = 1.08 m, boxcar height) under bracketed tin canopy, reached via
    7-step west stair (0.154 m risers <= 7 in) and walkable east timber ramp.
  - Open 2.40 x 2.50 m insulated freezer portal with thick beveled oak/steel door swung wide open into
    a timber-duckboard cold hall stacked with translucent pale-blue ice blocks, overhead steel trolley
    rails, caged lamps, and prominent blank limestone-framed frieze signboard (`sign_panel`, 7.60 x 0.96 m).
  - Two parts: `oxgate_ice_house` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_ice_house
Writes mods/base/models/oxgate_ice_house.glb and art/data/oxgate_ice_house.json.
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
    "brick": "#8c3d30",         # 1904 Midwest red-brick masonry cold hall & stepped pilasters
    "brick_dark": "#6d2e24",    # recessed blind brick bay panels for deep masonry relief
    "stone": "#c5bfb0",         # Indiana-limestone plinth, belt courses, cornice & sign frame
    "concrete": "#8e8c84",      # loading dock foundation piers & interior subfloor
    "timber": "#6d5036",        # heavy timber icing dock planks, rub-rail, freezer door & duckboards
    "roof": "#42464c",          # dark-slate gable roof & cupola cap
    "tin": "#6f777e",           # corrugated-tin dock loading canopy
    "steel": "#31363c",         # freezer door iron straps, canopy tie-rods, trolley rails & condenser
    "louver": "#565a5e",        # louvered rooftop ventilator slats & rear brine cooling bank
    "ice": "#b6dce8",           # stacked translucent pale-blue harvested ice blocks inside vault
    "lamp": "#f5e7b8",          # frosted vapor-proof cold-room & dock canopy lamps
    "sign_panel": "#f2ece0",    # blank limestone-framed upper brick frieze signboard (no text)
}

HX = 8.20            # 16.40 m wide brick hall (x = -8.20 .. +8.20 m)
HZ = 5.00            # 10.00 m deep hall (z = -5.00 .. +5.00 m)
DOCK_Y = 1.08        # standard boxcar / reefer icing platform height
Z_DOCK = 7.60        # +Z front edge of elevated timber icing dock
WALL_TOP = 8.95      # tall windowless cold-storage masonry cornice height
RIDGE_Y = 11.45      # slate gable ridge
WT = 0.42            # thick insulated masonry wall


def add_gable_roof_x(b, x0, x1, half_z, y_eave, y_ridge, thick, mat):
    """Symmetric slate gable roof running along X from x0 to x1."""
    span = half_z + 0.48
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sz in (-1.0, 1.0):
        z_in, y_in = 0.0, y_ridge
        z_out = sz * span
        y_out = y_eave - 0.48 * (rise / span)
        nz = sz * (rise / L) * thick
        ny = (span / L) * thick
        pts = [(z_in, y_in), (z_out, y_out), (z_out + nz, y_out + ny), (z_in + nz, y_in + ny)]
        if sz < 0:
            pts.reverse()
        r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
        r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
        slot = b.seen._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = b.seen.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = b.seen.bm.faces.new(r1)
        f1.material_index = slot


def add_gable_tri_x(b, x, half_z, y_base, y_ridge, thick, mat):
    """Triangular brick gable end perpendicular to X."""
    x0, x1 = x - thick * 0.5, x + thick * 0.5
    pts = [(-half_z, y_base), (half_z, y_base), (0.0, y_ridge)]
    r0 = [b.seen._v(*bl((x0, py, pz))) for pz, py in pts]
    r1 = [b.seen._v(*bl((x1, py, pz))) for pz, py in pts]
    slot = b.seen._slot(mat)
    f0 = b.seen.bm.faces.new(list(reversed(r0)))
    f0.material_index = slot
    f1 = b.seen.bm.faces.new(r1)
    f1.material_index = slot
    for i in range(3):
        j = (i + 1) % 3
        f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
        f.material_index = slot


def add_ramp_z(b, x_center, width, z_low, z_high, y_low, y_high, thick, mat):
    """Watertight sloped walk-up timber ramp along Z with matching collider."""
    hw = width * 0.5
    pts = [
        (z_low, max(0.0, y_low - thick)),
        (z_high, max(0.0, y_high - thick)),
        (z_high, y_high),
        (z_low, y_low),
    ]
    if z_high < z_low:
        pts.reverse()
    for part in (b.seen, b.solid):
        r0 = [part._v(*bl((x_center - hw, py, pz))) for pz, py in pts]
        r1 = [part._v(*bl((x_center + hw, py, pz))) for pz, py in pts]
        slot = part._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = part.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = part.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = part.bm.faces.new(r1)
        f1.material_index = slot


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.14 if role == "ice" else (0.22 if role == "lamp" else (0.45 if role in ("tin", "steel", "sign_panel") else 0.90))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_ice_house", solid_name="solid-colonly")
    b.first = m["brick"]

    # --- 1. Limestone Base Plinth, Concrete Subfloor & Elevated +Z Reefer Icing Dock (y = 1.08 m) ---
    b.box((0.0, DOCK_Y * 0.5, 0.0), (HX * 2.0 + 0.16, DOCK_Y, HZ * 2.0 + 0.16), m["stone"])
    b.box((0.0, DOCK_Y + 0.02, 0.0), (HX * 2.0 - 0.60, 0.06, HZ * 2.0 - 0.60), m["timber"])   # interior duckboard floor
    b.hit((0.0, DOCK_Y * 0.5, 0.0), (HX * 2.0, DOCK_Y, HZ * 2.0))

    # Elevated +Z timber icing dock (z = +5.00 .. +7.60 m, y = 1.08 m) on concrete piers + heavy rub-rail.
    b.box((0.0, DOCK_Y - 0.08, (HZ + Z_DOCK) * 0.5), (HX * 2.0, 0.16, Z_DOCK - HZ), m["timber"])
    b.box((0.0, DOCK_Y - 0.10, Z_DOCK + 0.06), (HX * 2.0 + 0.08, 0.22, 0.12), m["steel"])      # steel bumper rub-rail
    b.hit((0.0, DOCK_Y * 0.5, (HZ + Z_DOCK) * 0.5), (HX * 2.0, DOCK_Y, Z_DOCK - HZ))
    for px in (-7.90, -4.00, 0.0, 4.00, 7.90):
        b.box((px, (DOCK_Y - 0.16) * 0.5, Z_DOCK - 0.28), (0.48, DOCK_Y - 0.16, 0.48), m["concrete"])

    # West 7-step dock stairs (risers 0.154 m <= 7 in, climbing x = -10.16 .. -8.20 up onto west dock end!).
    for i in range(7):
        sy = (i + 1) * (DOCK_Y / 7.0)
        sx = -HX - (7 - i) * 0.28 + 0.14
        b.box((sx, sy * 0.5, 6.30), (0.28, sy, 1.80), m["timber"])
        b.hit((sx, sy * 0.5, 6.30), (0.28, sy, 1.80))
    # East walkable hand-truck/pedestrian timber ramp along east wall (x = +9.05, width 1.60 m, z = -0.80 -> +5.40).
    RX = HX + 0.85
    add_ramp_z(b, RX, 1.60, -0.80, 5.40, 0.04, DOCK_Y, 0.16, m["timber"])
    b.box((RX, DOCK_Y - 0.08, 6.50), (1.60, 0.16, 2.20), m["timber"])   # level east dock turn landing
    b.hit((RX, DOCK_Y * 0.5, 6.50), (1.60, DOCK_Y, 2.20))
    b.box((RX + 0.72, (DOCK_Y - 0.16) * 0.5, 7.38), (0.28, DOCK_Y - 0.16, 0.28), m["concrete"])
    # Steel safety rail along outer edge of east ramp.
    b.beam((RX + 0.74, 0.96, -0.75), (RX + 0.74, DOCK_Y + 0.94, 5.40), 0.055, 0.055, m["steel"])
    b.beam((RX + 0.74, DOCK_Y + 0.94, 5.40), (RX + 0.74, DOCK_Y + 0.94, 7.50), 0.055, 0.055, m["steel"])
    for pz, py0 in ((-0.75, 0.04), (2.30, 0.56), (5.40, DOCK_Y), (7.50, DOCK_Y)):
        b.box((RX + 0.74, py0 + 0.47, pz), (0.055, 0.94, 0.055), m["steel"])

    # --- 2. Monumental Windowless Stepped-Pilaster Red-Brick Cold Hall (y = 1.08 .. 8.95 m) ---
    H_WALL = WALL_TOP - DOCK_Y
    Y_WALL = DOCK_Y + H_WALL * 0.5
    DOOR_W, DOOR_H = 2.40, 2.50

    # Front (+Z) wall with centered 2.40 x 2.50 m open insulated freezer portal.
    for x0, x1 in [(-HX, -DOOR_W * 0.5), (DOOR_W * 0.5, HX)]:
        b.box(((x0 + x1) * 0.5, Y_WALL, HZ - WT * 0.5), (x1 - x0, H_WALL, WT), m["brick"])
        b.hit(((x0 + x1) * 0.5, Y_WALL, HZ - WT * 0.5), (x1 - x0, H_WALL, WT))
    b.box((0.0, (DOCK_Y + DOOR_H + WALL_TOP) * 0.5, HZ - WT * 0.5), (DOOR_W, WALL_TOP - (DOCK_Y + DOOR_H), WT), m["brick"])
    b.hit((0.0, (DOCK_Y + DOOR_H + WALL_TOP) * 0.5, HZ - WT * 0.5), (DOOR_W, WALL_TOP - (DOCK_Y + DOOR_H), WT))

    # Rear (-Z) solid windowless brick wall + West/East gable walls.
    b.box((0.0, Y_WALL, -HZ + WT * 0.5), (HX * 2.0, H_WALL, WT), m["brick"])
    b.hit((0.0, Y_WALL, -HZ + WT * 0.5), (HX * 2.0, H_WALL, WT))
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, Y_WALL, 0.0), (WT, H_WALL, HZ * 2.0), m["brick"])
        b.hit((wx, Y_WALL, 0.0), (WT, H_WALL, HZ * 2.0))
        add_gable_tri_x(b, wx, HZ, WALL_TOP, RIDGE_Y, WT, m["brick"])

    # Deep Stepped Brick Buttress Pilasters & Recessed Blind Bay Relief on all four elevations!
    for sz in (-1.0, 1.0):
        for px in (-7.85, -4.60, -1.65, 1.65, 4.60, 7.85):
            b.box((px, Y_WALL, sz * (HZ + 0.14)), (0.68, H_WALL, 0.30), m["brick"])
            b.box((px, DOCK_Y + 1.40, sz * (HZ + 0.24)), (0.78, 2.80, 0.22), m["brick"])  # lower stepped buttress foot
        # Blind brick recess frames between pilasters (upper masonry rhythm).
        for rx in (-6.22, -3.12, 3.12, 6.22):
            b.box((rx, 6.20, sz * (HZ + 0.02)), (2.10, 3.60, 0.06), m["brick_dark"])
    for sx in (-1.0, 1.0):
        for pz in (-4.65, -1.60, 1.60, 4.65):
            b.box((sx * (HX + 0.14), Y_WALL, pz), (0.30, H_WALL, 0.68), m["brick"])
        for rz in (-3.12, 0.0, 3.12):
            b.box((sx * (HX + 0.02), 5.60, rz), (0.06, 4.40, 2.10), m["brick_dark"])

    # Limestone cornice & mid-wall stringcourse belt wrapping the entire brick hall!
    b.box((0.0, WALL_TOP - 0.12, 0.0), (HX * 2.0 + 0.56, 0.26, HZ * 2.0 + 0.56), m["stone"])
    b.box((0.0, 4.42, 0.0), (HX * 2.0 + 0.44, 0.16, HZ * 2.0 + 0.44), m["stone"])

    # --- 3. Thick Insulated Freezer Doorway, Bracketed Tin Icing Canopy & Prominent Frieze Sign ---
    # Heavy timber & iron cold-vault doorframe + thick 0.24 m insulated door leaf swung wide open (+X)!
    b.box((0.0, DOCK_Y + DOOR_H + 0.12, HZ + 0.04), (DOOR_W + 0.48, 0.24, 0.52), m["timber"])
    for sx in (-1.0, 1.0):
        b.box((sx * (DOOR_W * 0.5 + 0.12), DOCK_Y + DOOR_H * 0.5, HZ + 0.04), (0.24, DOOR_H, 0.52), m["timber"])
    # Swung-open thick beveled insulated oak & iron-strapped freezer door leaf (x = +1.36 .. +3.52 m).
    b.box((2.44, DOCK_Y + DOOR_H * 0.5, HZ + 0.26), (2.10, DOOR_H - 0.08, 0.22), m["timber"])
    for sy in (1.55, 2.33, 3.10):
        b.box((2.44, sy, HZ + 0.38), (2.06, 0.10, 0.05), m["steel"])    # heavy forged freezer hinge straps

    # Bracketed corrugated-tin loading canopy shading the entire +Z icing dock (y = 4.25 m).
    b.box((0.0, 4.18, (HZ + Z_DOCK) * 0.5 + 0.12), (HX * 2.0 + 0.20, 0.14, Z_DOCK - HZ + 0.24), m["tin"], solid=True)
    for tx in (-7.20, -3.60, 0.0, 3.60, 7.20):
        b.beam((tx, 5.55, HZ + 0.06), (tx, 4.24, Z_DOCK - 0.18), 0.07, 0.07, m["steel"])   # diagonal steel tie-rods
    for lx in (-4.8, 0.0, 4.8):
        b.box((lx, 4.02, 6.30), (0.36, 0.16, 0.36), m["lamp"])

    # Prominent blank Indiana-limestone framed frieze signboard (`sign_panel`, 7.60 x 0.96 m) high on +Z wall!
    b.box((0.0, 7.45, HZ + 0.24), (7.92, 1.24, 0.12), m["stone"])
    b.box((0.0, 7.45, HZ + 0.29), (7.60, 0.96, 0.06), m["sign_panel"])

    # Rear (-Z) exterior industrial steel brine-condenser louver cooling bank.
    b.box((-3.80, 2.75, -HZ - 0.65), (5.20, 3.40, 1.10), m["steel"])
    b.box((-3.80, 2.95, -HZ - 1.22), (4.80, 2.70, 0.08), m["louver"])
    b.hit((-3.80, 2.75, -HZ - 0.65), (5.30, 3.40, 1.20))

    # --- 4. Steep Dark-Slate Gable Roof & Louvered Rooftop Ice-House Ventilator Cupola ---
    add_gable_roof_x(b, -HX - 0.45, HX + 0.45, HZ, WALL_TOP, RIDGE_Y, 0.18, m["roof"])
    b.box((0.0, RIDGE_Y + 0.18, 0.0), (HX * 2.0 + 0.96, 0.16, 0.26), m["stone"], solid=True)
    # (solid where it is drawn: each slope a slab as thick as the roof, or people fall through the slates into the cold hall)
    out_z = HZ + 0.48
    low = WALL_TOP - 0.48 * (RIDGE_Y - WALL_TOP) / out_z
    for s in (-1, 1):
        edge = [(-HX - 0.45, 0.0), (HX + 0.45, 0.0), (HX + 0.45, s * out_z), (-HX - 0.45, s * out_z)]
        ys = [RIDGE_Y, RIDGE_Y, low, low]
        if s > 0:
            edge, ys = edge[::-1], ys[::-1]
        b.slab(edge, 0, 0, b.first, solid=True, seen=False, top_y=[y + 0.18 for y in ys], bottom_y=ys)
    # Continuous louvered timber rooftop ventilator penthouse (x = -4.60 .. +4.60 m, y = 11.20 .. 12.65 m).
    b.box((0.0, 11.82, 0.0), (9.20, 1.05, 2.20), m["louver"], solid=True)
    for vx in (-4.60, -1.53, 1.53, 4.60):
        b.box((vx, 11.82, 0.0), (0.18, 1.10, 2.30), m["timber"])
    b.box((0.0, 12.44, 0.0), (9.80, 0.22, 2.76), m["roof"], solid=True)

    # --- 5. Walkable Cold-Storage Interior: Stacked Translucent Ice Blocks & Overhead Trolley Rails ---
    # Two clean rows of harvested pale-blue ice-block stacks flanking the central 3.40 m walk aisle!
    for sx in (-1.0, 1.0):
        for iz in (-2.60, 0.20, 2.60):
            # Timber pallet base + two tiers of pale-blue translucent ice blocks.
            b.box((sx * 4.50, DOCK_Y + 0.10, iz), (3.80, 0.16, 1.90), m["timber"])
            b.box((sx * 4.50, DOCK_Y + 0.66, iz), (3.40, 0.96, 1.60), m["ice"])
            b.box((sx * 4.40, DOCK_Y + 1.54, iz - 0.05), (2.70, 0.80, 1.35), m["ice"])
            b.hit((sx * 4.50, DOCK_Y + 0.95, iz), (3.80, 1.90, 1.90))
    # Overhead steel ice-trolley rail running from center doorway back through the vault + caged lamps.
    b.box((0.0, DOCK_Y + 3.60, 0.0), (0.14, 0.20, HZ * 2.0 - 0.80), m["steel"])
    for lz in (-2.60, 0.0, 2.60):
        b.box((0.0, DOCK_Y + 3.35, lz), (0.34, 0.18, 0.34), m["lamp"])

    notes = (
        "Standing List Round 19 (4/4): 1904 Oxgate Railroad Ice House & Cold-Storage Plant (`oxgate_ice_house`, "
        "20.05 x 14.00 x 12.60 m, +Z icing dock front, 2 parts `oxgate_ice_house` + `solid-colonly`, role `sign_panel`). "
        "Windowless stepped-pilaster red-brick masonry cold hall with recessed blind bays, Indiana-limestone plinth/"
        "cornice & blank frieze signboard (7.60 x 0.96 m), dark-slate gable roof & louvered rooftop ventilator cupola, "
        "rear brine-condenser cooling bank, elevated 1.08 m +Z timber icing dock under tie-rod tin canopy with west "
        "7-step stairs & east walkable ramp, thick swung-open oak/iron freezer door, and stacked pale-blue ice blocks."
    )
    record = oc.export("oxgate_ice_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_ice_house", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 5.40, 0.60)))


if __name__ == "__main__":
    build()
