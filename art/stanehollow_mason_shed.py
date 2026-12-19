"""Standing List Round 18 (3/4, Stanehollow): 1865 Stone-Cutters' & Masons' Dressing Shed (`stanehollow_mason_shed`).

Design sheet: `staging/gemini/design_stanehollow_mason_shed.md`.
Canonical lore (`mods/base/lore/city.md:647-664`): Sheltered quarry-stone banker shed where
Stanehollow masons hand-dressed ashlar blocks, lintels, copings, and monuments under cover.

Key dimensions:
  - Overall: ~18.20 m wide (16.40 m stone shed x = -8.20..+8.20 m + projecting east steel monorail
    crane beam to +9.60 m + west stone chimney) x 9.20 m deep x 7.65 m tall to chimney.
  - Enclosed west Master Mason's cubby (x = -8.20..-4.20 m) with open +Z doorway (1.30 x 2.25 m),
    yard viewing window, pattern bench & west tapered stone chisel-hearth chimney stack.
  - Open 3-bay +Z heavy-timber dressing arcade (x = -4.20..+8.20 m) with step-free flagstone floor,
    coursed grey quarry-limestone rear & end walls with pale dressed corner quoins, raised glazed
    clerestory skylight ridge, yellow/black overhead steel monorail gantry projecting out the east
    gable carrying a suspended dressed limestone block, three oak banker trestles with carved blocks,
    stacked ashlar pallets, hanging enamel lamps, and blank framed yard sign board (`sign_panel`).
  - Two parts: `stanehollow_mason_shed` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_mason_shed
Writes mods/base/models/stanehollow_mason_shed.glb and art/data/stanehollow_mason_shed.json.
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
    "stone": "#7c7b74",         # coursed grey Stanehollow quarry limestone walls
    "quoin": "#b7b2a4",         # dressed pale-limestone corner quoins, sills & carved blocks
    "flagstone": "#6b6a64",     # worn quarry-flagstone dressing shed floor
    "timber": "#664a32",        # heavy oak arcade posts, trusses & banker trestles
    "roof": "#41474e",          # split Welsh-slate gable roof & skylight cap
    "steel": "#2e3338",         # dark steel monorail hanger, chain trolley & chimney iron
    "crane": "#d4a428",         # weathered industrial safety-yellow overhead hoist I-beam
    "glass": "#92aeb5",         # glazed ridge clerestory skylight & office windows
    "lamp": "#f6e4ab",          # warm industrial enamel hanging work lamps
    "sign_panel": "#ece6d6",    # blank dark-slate framed yard sign board (no text)
}

HX = 8.20            # shed x = -8.20 .. +8.20 m (16.40 m)
HZ = 4.20            # shed z = -4.20 .. +4.20 m (8.40 m)
WALL_TOP = 4.05
RIDGE_Y = 6.35
WT = 0.36            # thick coursed quarry-limestone masonry wall


def add_roof_slopes_x(b, x0, x1, half_z, y_eave, y_ridge, thick, mat):
    """Pitched gable roof running along X from x0 to x1 with symmetric +/-Z eaves."""
    span = half_z + 0.55
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sz in (-1.0, 1.0):
        z_in, y_in = 0.0, y_ridge
        z_out = sz * span
        y_out = y_eave - 0.55 * (rise / span)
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


def add_gable_x(b, x, half_z, y_base, y_ridge, thick, mat):
    """Solid triangular gable end wall perpendicular to X."""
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


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.22 if role in ("glass", "lamp") else (0.45 if role in ("steel", "crane", "sign_panel") else 0.90)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("stanehollow_mason_shed", solid_name="solid-colonly")
    b.first = m["stone"]

    # --- 1. Step-Free Quarry-Flagstone Yard Floor Slab (y = 0.00 .. 0.06 m) ---
    b.box((0.0, 0.03, 0.0), (HX * 2.0 + 0.40, 0.06, HZ * 2.0 + 0.40), m["flagstone"])
    b.hit((0.0, 0.03, 0.0), (HX * 2.0 + 0.40, 0.06, HZ * 2.0 + 0.40))

    # --- 2. Coursed Grey Quarry-Limestone Rear (-Z), West (-X) & East (+X) Walls + Quoins ---
    # Rear wall (-Z) spanning full 16.40 m length with 3 high glazed quarry windows.
    b.box((0.0, 1.20, -HZ + WT * 0.5), (HX * 2.0, 2.40, WT), m["stone"])
    b.box((0.0, 3.70, -HZ + WT * 0.5), (HX * 2.0, 0.70, WT), m["stone"])
    # Solid piers between 3 high rear windows (x = -2.20, +2.00, +6.00; width 1.60 m, y = 2.40..3.35).
    for x0, x1 in [(-HX, -3.00), (-1.40, 1.20), (2.80, 5.20), (6.80, HX)]:
        b.box(((x0 + x1) * 0.5, 2.875, -HZ + WT * 0.5), (x1 - x0, 0.95, WT), m["stone"])
    for wx in (-2.20, 2.00, 6.00):
        b.box((wx, 2.36, -HZ + WT * 0.5), (1.76, 0.12, WT + 0.08), m["quoin"])
        b.box((wx, 3.40, -HZ + WT * 0.5), (1.80, 0.14, WT + 0.08), m["quoin"])
        b.box((wx, 2.875, -HZ + WT * 0.5), (1.60, 0.94, 0.06), m["glass"])
    b.hit((0.0, WALL_TOP * 0.5, -HZ + WT * 0.5), (HX * 2.0, WALL_TOP, WT))

    # West gable end wall (-X = -8.20) & East gable end wall (+X = +8.20).
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, WALL_TOP * 0.5, 0.0), (WT, WALL_TOP, HZ * 2.0), m["stone"])
        b.hit((wx, WALL_TOP * 0.5, 0.0), (WT, WALL_TOP, HZ * 2.0))
        add_gable_x(b, wx, HZ, WALL_TOP, RIDGE_Y, WT, m["stone"])
        # Alternating pale dressed-limestone corner quoins on all four corners!
        for sz in (-1.0, 1.0):
            for qi in range(7):
                qy = 0.30 + qi * 0.54
                qx_w = 0.56 if qi % 2 == 0 else 0.38
                qz_w = 0.38 if qi % 2 == 0 else 0.56
                b.box((sx * (HX - qx_w * 0.5 + 0.03), qy, sz * (HZ - qz_w * 0.5 + 0.03)), (qx_w, 0.42, qz_w), m["quoin"])

    # --- 3. Enclosed West Master Mason's Office & Chisel-Hearth Chimney (x = -8.20 .. -4.20 m) ---
    PART_X = -4.20
    # Internal stone partition wall with glazed yard window (z = -0.20..+1.80, y = 1.25..2.45).
    b.box((PART_X, WALL_TOP * 0.5, -2.30), (0.28, WALL_TOP, 3.80), m["stone"])
    b.box((PART_X, 0.62, 0.80), (0.28, 1.24, 2.40), m["stone"])
    b.box((PART_X, 3.25, 0.80), (0.28, 1.60, 2.40), m["stone"])
    b.box((PART_X, WALL_TOP * 0.5, 3.10), (0.28, WALL_TOP, 2.20), m["stone"])
    b.box((PART_X, 1.85, 0.80), (0.06, 1.20, 2.36), m["glass"])
    b.hit((PART_X, WALL_TOP * 0.5, 0.0), (0.30, WALL_TOP, HZ * 2.0))

    # Front wall (+Z) of enclosed west office (x = -8.20 .. -4.20) with step-free open doorway (x = -6.20, 1.30 x 2.25 m).
    b.box((-7.52, WALL_TOP * 0.5, HZ - WT * 0.5), (1.36, WALL_TOP, WT), m["stone"])
    b.box((-4.88, WALL_TOP * 0.5, HZ - WT * 0.5), (1.36, WALL_TOP, WT), m["stone"])
    b.box((-6.20, 3.16, HZ - WT * 0.5), (1.36, 1.78, WT), m["stone"])
    # Dressed pale-limestone lintel & jambs framing the open mason's office doorway.
    b.box((-6.20, 2.33, HZ - WT * 0.5), (1.68, 0.22, WT + 0.08), m["quoin"])
    for sx in (-1.0, 1.0):
        b.box((-6.20 + sx * 0.72, 1.15, HZ - WT * 0.5), (0.16, 2.26, WT + 0.06), m["quoin"])
    b.hit((-7.52, WALL_TOP * 0.5, HZ - WT * 0.5), (1.36, WALL_TOP, WT))
    b.hit((-4.88, WALL_TOP * 0.5, HZ - WT * 0.5), (1.36, WALL_TOP, WT))

    # Tapered exterior quarry-stone chisel-sharpening hearth chimney on west gable (-X = -8.42, y = 0..7.65 m).
    b.box((-HX - 0.26, 2.10, -1.30), (0.86, 4.20, 1.36), m["stone"])
    b.box((-HX - 0.20, 5.85, -1.30), (0.68, 3.50, 0.96), m["stone"])
    b.box((-HX - 0.20, 7.64, -1.30), (0.80, 0.14, 1.08), m["quoin"])
    b.hit((-HX - 0.26, 2.00, -1.30), (0.88, 4.00, 1.38))

    # --- 4. Open 3-Bay Heavy-Timber Dressing Arcade Front (+Z, x = -4.20 .. +8.20 m) ---
    # Heavy oak arcade header beam at y = 3.85 m carried on 3 oak posts with stone bases & knee braces.
    b.box((2.00, 3.88, HZ - 0.18), (12.40, 0.34, 0.32), m["timber"])
    for px in (-0.10, 4.00):
        b.box((px, 0.24, HZ - 0.18), (0.44, 0.48, 0.44), m["quoin"])     # dressed stone plinth shoe
        b.box((px, 2.10, HZ - 0.18), (0.26, 3.30, 0.26), m["timber"])    # heavy oak column
        b.hit((px, 1.90, HZ - 0.18), (0.44, 3.80, 0.44))
        for sx in (-1.0, 1.0):
            b.beam((px, 3.05, HZ - 0.18), (px + sx * 0.78, 3.80, HZ - 0.18), 0.14, 0.14, m["timber"])
    # End knee braces off partition and east masonry wall.
    b.beam((PART_X + 0.16, 3.05, HZ - 0.18), (PART_X + 0.92, 3.80, HZ - 0.18), 0.14, 0.14, m["timber"])
    b.beam((HX - WT, 3.05, HZ - 0.18), (HX - WT - 0.78, 3.80, HZ - 0.18), 0.14, 0.14, m["timber"])

    # Exposed interior oak roof tie-beams & rafters across the 3 dressing bays.
    for tx in (-0.10, 4.00):
        b.box((tx, 3.92, 0.0), (0.24, 0.26, HZ * 2.0 - 0.30), m["timber"])
        b.box((tx, 5.15, 0.0), (0.20, 2.20, 0.20), m["timber"])

    # Blank framed yard sign board (`sign_panel`, 4.40 x 0.56 m) centered over the +Z open arcade beam.
    b.box((2.00, 4.18, HZ + 0.06), (4.56, 0.68, 0.06), m["steel"])
    b.box((2.00, 4.18, HZ + 0.085), (4.40, 0.56, 0.04), m["sign_panel"])

    # --- 5. Overhead Travelling Yellow Steel Monorail Hoist Beam Projecting Out East Gable ---
    # Runs full length of open dressing shed (x = -3.90 .. +9.75 m -> cantilevers 1.55 m outside east wall!).
    HOIST_Y = 3.68
    HOIST_Z = 0.60
    b.box((2.92, HOIST_Y, HOIST_Z), (13.65, 0.24, 0.14), m["crane"])     # main I-beam web
    b.box((2.92, HOIST_Y + 0.12, HOIST_Z), (13.65, 0.05, 0.24), m["crane"])
    b.box((2.92, HOIST_Y - 0.12, HOIST_Z), (13.65, 0.05, 0.24), m["crane"])
    # Exterior diagonal steel tie rod bracing the cantilevered east monorail tip up to the east gable.
    b.beam((HX, 5.15, HOIST_Z), (HX + 1.35, HOIST_Y + 0.14, HOIST_Z), 0.08, 0.08, m["steel"])
    # Travelling chain-hoist trolley on cantilevered east end suspending a dressed limestone block!
    TX = HX + 0.90
    b.box((TX, HOIST_Y - 0.22, HOIST_Z), (0.44, 0.28, 0.34), m["steel"])
    b.box((TX, 2.55, HOIST_Z), (0.06, 1.85, 0.06), m["steel"])           # hoist chain
    b.box((TX, 1.45, HOIST_Z), (0.96, 0.58, 0.64), m["quoin"])           # suspended dressed ashlar block

    # --- 6. Split Welsh-Slate Gable Roof & Continuous Glazed Clerestory Ridge Skylight ---
    add_roof_slopes_x(b, -HX - 0.45, HX + 0.45, HZ, WALL_TOP, RIDGE_Y, 0.18, m["roof"])
    # Raised continuous glazed skylight monitor over the dressing bays (x = -4.00 .. +7.80 m, y = 6.25..6.95 m).
    b.box((1.90, 6.52, 0.0), (11.80, 0.58, 1.48), m["glass"])
    b.box((1.90, 6.86, 0.0), (12.10, 0.14, 1.82), m["roof"])
    for sx in (-4.00, -1.05, 1.90, 4.85, 7.80):
        b.box((sx, 6.52, 0.0), (0.12, 0.62, 1.56), m["steel"])

    # --- 7. Walkable Dressing Floor: 3 Banker Trestles, Carved Blocks, Ashlar Stacks & Office Bench ---
    # Three heavy oak stone-cutter banker trestles with freshly carved pale limestone workpieces.
    bankers = [
        (-2.05, 0.60, 1.70, 0.52, 0.72),   # dressed window lintel block
        (1.95,  0.60, 1.45, 0.64, 0.80),   # half-cut ashlar coping block
        (5.85,  0.60, 1.25, 0.88, 0.52),   # tall blank arched village headstone slab
    ]
    for bx, bz, bw, bh, bd in bankers:
        # Timber trestle legs & thick plank top (y = 0.06 .. 0.82 m).
        for dx in (-0.58, 0.58):
            b.box((bx + dx, 0.44, bz), (0.14, 0.76, 0.84), m["timber"])
        b.box((bx, 0.86, bz), (1.75, 0.10, 0.96), m["timber"])
        # Carved pale limestone block resting on top of the banker trestle.
        b.box((bx, 0.91 + bh * 0.5, bz), (bw, bh, bd), m["quoin"])
        b.hit((bx, 0.65, bz), (1.75, 1.20, 0.96))

    # Stacked finished pale-limestone ashlar pallets against rear quarry wall (z = -3.10 m).
    for sx in (-2.40, 0.80, 3.60, 6.40):
        b.box((sx, 0.42, -3.20), (1.50, 0.74, 0.96), m["quoin"])
        b.box((sx, 1.02, -3.25), (1.28, 0.46, 0.82), m["quoin"])
        b.hit((sx, 0.65, -3.20), (1.50, 1.24, 0.96))

    # West office drafting/pattern workbench & interior hearth breast.
    b.box((-6.20, 0.52, -3.25), (2.60, 0.92, 0.82), m["timber"])
    b.box((-7.55, 0.95, -1.30), (0.70, 1.80, 1.30), m["stone"])

    # Hanging industrial enamel work lamps over the 3 banker bays.
    for lx in (-2.05, 1.95, 5.85):
        b.box((lx, 3.65, 1.50), (0.05, 0.50, 0.05), m["steel"])
        b.box((lx, 3.36, 1.50), (0.42, 0.16, 0.42), m["lamp"])

    notes = (
        "Standing List Round 18 (3/4): 1865 Stanehollow Stone-Cutters' Dressing Shed (`stanehollow_mason_shed`, "
        "18.20 x 9.50 x 7.71 m, +Z open arcade front, 2 parts `stanehollow_mason_shed` + `solid-colonly`, "
        "role `sign_panel`). Coursed grey quarry-limestone rear/end walls with dressed pale-limestone corner "
        "quoins, enclosed west master mason's office with chisel-hearth chimney, 3-bay open timber arcade, "
        "split Welsh-slate roof with glazed clerestory skylight, cantilevered yellow steel monorail hoist "
        "carrying a suspended ashlar block, three oak banker trestles, ashlar stacks, and blank yard signboard."
    )
    record = oc.export("stanehollow_mason_shed", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("stanehollow_mason_shed", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.50, 2.80, 0.0)))


if __name__ == "__main__":
    build()
