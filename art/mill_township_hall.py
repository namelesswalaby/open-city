"""Standing List Round 20 (1/4, Tolvermill): 1874 Township Hall & Polling House (`mill_township_hall`).

Design sheet: `staging/gemini/design_mill_township_hall.md`.
Canonical lore (`mods/base/lore/city.md:592-615`): Red-brick and creek-limestone Greek-Revival rural
Indiana Township Hall with classical pedimented front portico, square white-timber roof belfry with
hanging bronze bell, accessible east 1:12 ramp, and walkable meeting hall with trustee dais & benches.

Key dimensions:
  - Overall: ~13.50 m wide (10.80 m brick hall x = -5.40..+5.40 m + east 1:12 access ramp) x 17.60 m
    deep (13.60 m hall z = -7.20..+6.40 m + 2.20 m portico + 4 front/rear stone steps) x 11.45 m tall.
  - Red-brick masonry on 0.68 m creek-limestone plinth, corner brick pilasters, tall limestone-hooded
    flank windows, steep dark-slate gable roof, white-timber open square belfry cupola with bronze bell.
  - Pedimented 4-column +Z portico with blank carved limestone frieze (`sign_panel`, 4.20 x 0.56 m),
    freestanding front-west civic notice board (`sign_panel`), 4-step stone stairs (0.17 m risers),
    and east 1:12 stone-cheek access ramp with iron handrails.
  - Walk-through +Z/-Z open portals into pine-floored meeting room with raised oak trustee dais,
    ballot-box podium, 6 oak benches, and hanging brass lamps.
  - Two parts: `mill_township_hall` + `solid-colonly`.

Run with:  python3 art/build.py mill_township_hall
Writes mods/base/models/mill_township_hall.glb and art/data/mill_township_hall.json.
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
    "brick": "#8d3f32",         # 1874 Indiana red-brick civic hall masonry
    "stone": "#bcb6a7",         # dressed creek-limestone plinth, steps, sills, lintels & columns
    "trim": "#ede8dc",          # painted white Greek-Revival cornice, pediment & belfry timber
    "roof": "#41464d",          # split Welsh-slate steep gable roof & cupola cap
    "floor": "#9c7a52",         # honey-pine civic meeting hall floor
    "oak": "#69472c",           # trustee dais, speaker podium, ballot box & meeting benches
    "brass": "#c49c48",         # hanging belfry bell, spire finial & hall lamps
    "iron": "#2c3136",          # ramp handrails & notice board frame
    "glass": "#8ca8b2",         # tall multi-pane meeting-hall windows
    "lamp": "#f6e5aa",          # warm brass-globe interior & portico lamps
    "sign_panel": "#f2ece0",    # blank carved frieze tablet & civic ballot notice board
}

FLOOR_Y = 0.68       # 4 risers x 0.170 m (<= 7 in ADA/IBC max)
WALL_TOP = 5.45
RIDGE_Y = 8.45
HX = 5.40            # 10.80 m wide hall (x = -5.40 .. +5.40 m)
Z_BACK = -7.20
Z_FRONT = 6.40       # 13.60 m deep main hall
Z_PORT = 8.60        # 2.20 m projecting pedimented front portico
WT = 0.36


def add_gable_roof_z(b, half_w, z0, z1, y_eave, y_ridge, overhang_x, thick, mat):
    """Symmetric slate gable roof running along Z from z0 to z1."""
    span = half_w + overhang_x
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sx in (-1.0, 1.0):
        x_in, y_in = 0.0, y_ridge
        x_out = sx * span
        y_out = y_eave - overhang_x * (rise / span)
        nx = sx * (rise / L) * thick
        ny = (span / L) * thick
        pts = [(x_in, y_in), (x_out, y_out), (x_out + nx, y_out + ny), (x_in + nx, y_in + ny)]
        if sx < 0:
            pts.reverse()
        r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
        r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
        slot = b.seen._slot(mat)
        for i in range(4):
            j = (i + 1) % 4
            f = b.seen.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = slot
        f0 = b.seen.bm.faces.new(list(reversed(r0)))
        f0.material_index = slot
        f1 = b.seen.bm.faces.new(r1)
        f1.material_index = slot


def add_gable_tri_z(b, half_w, z, y_base, y_ridge, thick, mat):
    """Triangular gable pediment wall perpendicular to Z."""
    z0, z1 = z - thick * 0.5, z + thick * 0.5
    pts = [(-half_w, y_base), (half_w, y_base), (0.0, y_ridge)]
    r0 = [b.seen._v(*bl((px, py, z0))) for px, py in pts]
    r1 = [b.seen._v(*bl((px, py, z1))) for px, py in pts]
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
    """Watertight sloped 1:12 access ramp along Z with matching collider."""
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
        rough = 0.20 if role in ("glass", "lamp") else (0.35 if role == "brass" else (0.48 if role in ("iron", "sign_panel") else (0.65 if role == "trim" else 0.90)))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("mill_township_hall", solid_name="solid-colonly")
    b.first = m["brick"]

    # --- 1. Dressed Creek-Limestone Plinth, Pine Meeting Hall Floor & Front Portico Deck ---
    b.box((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 + 0.16, FLOOR_Y, Z_FRONT - Z_BACK + 0.16), m["stone"])
    b.box((0.0, FLOOR_Y + 0.015, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 - 0.56, 0.04, Z_FRONT - Z_BACK - 0.56), m["floor"])
    # Projecting limestone front portico deck (x = -4.30..+4.30, z = +6.40..+8.60).
    PORT_HW = 4.30
    b.box((0.0, FLOOR_Y * 0.5, (Z_FRONT + Z_PORT) * 0.5), (PORT_HW * 2.0, FLOOR_Y, Z_PORT - Z_FRONT), m["stone"])
    b.hit((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_PORT) * 0.5), (HX * 2.0, FLOOR_Y, Z_PORT - Z_BACK))

    # --- 2. 4-Step Front & Rear Stone Stairs (0.170 m risers <= 7 in) + East 1:12 Access Ramp ---
    for i in range(4):
        sy = (i + 1) * (FLOOR_Y / 4.0)
        sz = Z_PORT + (4 - i) * 0.30 - 0.15
        b.box((0.0, sy * 0.5, sz), (4.80, sy, 0.30), m["stone"])
        b.hit((0.0, sy * 0.5, sz), (4.80, sy, 0.30))
    # Rear 4-step stone stair at -Z = -7.20.
    for i in range(4):
        sy = (i + 1) * (FLOOR_Y / 4.0)
        sz = Z_BACK - (4 - i) * 0.30 + 0.15
        b.box((0.0, sy * 0.5, sz), (2.20, sy, 0.30), m["stone"])
        b.hit((0.0, sy * 0.5, sz), (2.20, sy, 0.30))

    # East 1:12 step-free limestone ramp (x = +6.10, width 1.30 m, z = -1.20 .. +7.00 -> 8.20 m run!).
    RX = HX + 0.70
    add_ramp_z(b, RX, 1.30, -1.20, 7.00, 0.03, FLOOR_Y, 0.22, m["stone"])
    # Level top turn landing connecting ramp straight onto the east end of the front portico!
    b.box((5.52, FLOOR_Y * 0.5, 7.80), (2.46, FLOOR_Y, 1.60), m["stone"])
    b.hit((5.52, FLOOR_Y * 0.5, 7.80), (2.46, FLOOR_Y, 1.60))
    # Dark iron bilateral ramp handrails.
    b.beam((RX + 0.60, 0.94, -1.15), (RX + 0.60, FLOOR_Y + 0.92, 7.00), 0.05, 0.05, m["iron"])
    b.beam((RX + 0.60, FLOOR_Y + 0.92, 7.00), (RX + 0.60, FLOOR_Y + 0.92, 8.54), 0.05, 0.05, m["iron"])
    b.beam((RX + 0.60, FLOOR_Y + 0.92, 8.54), (PORT_HW, FLOOR_Y + 0.92, 8.54), 0.05, 0.05, m["iron"])
    for pz, py0 in ((-1.15, 0.03), (2.90, 0.36), (7.00, FLOOR_Y), (8.54, FLOOR_Y)):
        b.box((RX + 0.60, py0 + 0.46, pz), (0.05, 0.92, 0.05), m["iron"])

    # --- 3. Red-Brick Greek-Revival Hall Walls, Pilasters & Tall Limestone-Hooded Windows ---
    H_WALL = WALL_TOP - FLOOR_Y
    Y_WALL = FLOOR_Y + H_WALL * 0.5

    # Front (+Z) wall with open 2.00 x 2.50 m civic double doorway & rear (-Z) wall with open 1.30 x 2.25 m door.
    for sz, bz, dw, dh in ((1.0, Z_FRONT - WT * 0.5, 2.00, 2.50), (-1.0, Z_BACK + WT * 0.5, 1.30, 2.25)):
        for x0, x1 in [(-HX, -dw * 0.5), (dw * 0.5, HX)]:
            b.box(((x0 + x1) * 0.5, Y_WALL, bz), (x1 - x0, H_WALL, WT), m["brick"])
            b.hit(((x0 + x1) * 0.5, Y_WALL, bz), (x1 - x0, H_WALL, WT))
        b.box((0.0, (FLOOR_Y + dh + WALL_TOP) * 0.5, bz), (dw, WALL_TOP - (FLOOR_Y + dh), WT), m["brick"])
        b.hit((0.0, (FLOOR_Y + dh + WALL_TOP) * 0.5, bz), (dw, WALL_TOP - (FLOOR_Y + dh), WT))
        # Limestone doorway surround & heavy keystone lintel.
        b.box((0.0, FLOOR_Y + dh + 0.14, bz), (dw + 0.52, 0.28, WT + 0.08), m["stone"])
        for sx in (-1.0, 1.0):
            b.box((sx * (dw * 0.5 + 0.10), FLOOR_Y + dh * 0.5, bz), (0.20, dh, WT + 0.06), m["stone"])
        # Solid red-brick main gable triangle above WALL_TOP + limestone oculus/trim.
        add_gable_tri_z(b, HX, bz, WALL_TOP, RIDGE_Y, WT, m["brick"])
        b.box((0.0, 6.75, bz), (0.96, 0.96, WT + 0.06), m["stone"])
        b.box((0.0, 6.75, bz), (0.68, 0.68, WT + 0.09), m["glass"])

    # Side walls (-X and +X) with corner brick pilasters & 4 tall limestone-hooded meeting-hall windows/side!
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK), m["brick"])
        b.hit((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK))
        # Stepped brick corner & bay pilasters cleanly midway between the 4 windows (-4.8, -1.6, +1.6, +4.4).
        for pz in (Z_BACK + 0.24, -3.20, 0.00, 3.00, Z_FRONT - 0.24):
            b.box((sx * (HX + 0.06), Y_WALL, pz), (0.16, H_WALL, 0.48), m["brick"])
        for wz in (-4.80, -1.60, 1.60, 4.40):
            b.box((wx, 1.62, wz), (WT + 0.10, 0.14, 1.44), m["stone"])       # limestone sill
            b.box((wx, 4.30, wz), (WT + 0.12, 0.22, 1.50), m["stone"])       # limestone hood lintel
            b.box((wx, 2.96, wz), (WT + 0.06, 2.52, 1.24), m["trim"])        # white timber window sash
            b.box((wx, 2.96, wz), (WT + 0.09, 2.34, 1.08), m["glass"])
    # Crisp white Greek-Revival entablature cornice wrapping the hall eaves.
    b.box((0.0, WALL_TOP - 0.12, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 + 0.40, 0.26, Z_FRONT - Z_BACK + 0.40), m["trim"])

    # --- 4. Classical 4-Column Pedimented Front Portico (+Z) & Blank Sign Panels ---
    for px in (-3.95, -1.45, 1.45, 3.95):
        b.box((px, FLOOR_Y + 0.16, Z_PORT - 0.26), (0.52, 0.32, 0.52), m["stone"])
        b.box((px, FLOOR_Y + 2.30, Z_PORT - 0.26), (0.38, 4.00, 0.38), m["trim"])
        b.box((px, FLOOR_Y + 4.34, Z_PORT - 0.26), (0.52, 0.22, 0.52), m["trim"])
        b.hit((px, FLOOR_Y + 2.20, Z_PORT - 0.26), (0.52, 4.40, 0.52))
    # Classical portico entablature architrave & blank carved frieze tablet (`sign_panel`, 4.20 x 0.56 m).
    b.box((0.0, 5.38, (Z_FRONT + Z_PORT) * 0.5), (PORT_HW * 2.0 + 0.16, 0.62, Z_PORT - Z_FRONT + 0.16), m["trim"])
    b.box((0.0, 5.40, Z_PORT + 0.10), (4.44, 0.68, 0.08), m["stone"])
    b.box((0.0, 5.40, Z_PORT + 0.13), (4.20, 0.56, 0.05), m["sign_panel"])
    # Portico triangular pediment & slate porch roof.
    add_gable_tri_z(b, PORT_HW + 0.08, Z_PORT - 0.10, 5.68, 7.55, 0.26, m["trim"])
    add_gable_roof_z(b, PORT_HW + 0.08, Z_FRONT - 0.30, Z_PORT + 0.36, 5.68, 7.55, 0.38, 0.16, m["roof"])
    # Warm portico ceiling lantern over the double doors.
    b.box((0.0, 4.86, Z_FRONT + 1.10), (0.36, 0.22, 0.36), m["lamp"])

    # Freestanding roadside civic ballot / meeting notice board at front-west corner (x = -3.90, z = +9.65).
    for sx in (-0.68, 0.68):
        b.box((-3.90 + sx, 1.10, 9.65), (0.08, 2.20, 0.08), m["iron"])
    b.box((-3.90, 1.80, 9.65), (1.72, 1.02, 0.10), m["iron"])
    b.box((-3.90, 1.80, 9.70), (1.56, 0.88, 0.04), m["sign_panel"])

    # --- 5. Steep Dark-Slate Gable Roof & Square White-Timber Belfry Cupola with Bronze Bell ---
    add_gable_roof_z(b, HX, Z_BACK - 0.45, Z_FRONT + 0.45, WALL_TOP, RIDGE_Y, 0.46, 0.18, m["roof"])
    b.box((0.0, RIDGE_Y + 0.20, (Z_BACK + Z_FRONT) * 0.5), (0.24, 0.18, Z_FRONT - Z_BACK + 0.96), m["trim"])

    # Square open white-timber belfry cupola perched near front ridge (z = +2.80, y = 8.10 .. 11.45 m)!
    BZ = 2.80
    b.box((0.0, 8.55, BZ), (2.20, 1.20, 2.20), m["trim"])              # louvered white belfry base pedestal
    b.box((0.0, 9.20, BZ), (2.42, 0.16, 2.42), m["trim"])              # belfry sill cornice
    for sx in (-0.86, 0.86):
        for sz in (-0.86, 0.86):
            b.box((sx, 9.95, BZ + sz), (0.20, 1.38, 0.20), m["trim"])  # 4 open belfry corner posts
    # Hanging bronze bell clearly visible inside the open belfry arcade!
    b.box((0.0, 10.28, BZ), (0.18, 0.34, 0.18), m["iron"])
    b.box((0.0, 9.90, BZ), (0.64, 0.52, 0.64), m["brass"])
    b.box((0.0, 9.64, BZ), (0.78, 0.14, 0.78), m["brass"])
    # Pyramidal slate cupola cap & tall brass spire finial (to y = 11.45 m).
    b.box((0.0, 10.70, BZ), (2.54, 0.18, 2.54), m["roof"])
    b.box((0.0, 10.94, BZ), (1.70, 0.32, 1.70), m["roof"])
    b.box((0.0, 11.18, BZ), (0.86, 0.24, 0.86), m["roof"])
    b.box((0.0, 11.40, BZ), (0.12, 0.38, 0.12), m["brass"])

    # --- 6. Walkable Civic Meeting Room Interior: Raised Trustee Dais, Ballot Box & 6 Oak Benches ---
    # Raised oak trustee dais at north end (z = -6.40 .. -3.80, clear of rear exit path via stepped flanking sides).
    b.box((0.0, FLOOR_Y + 0.14, -5.00), (5.60, 0.28, 2.20), m["oak"])
    b.box((0.0, FLOOR_Y + 0.78, -4.40), (3.80, 1.00, 0.76), m["oak"])      # long trustees' table
    b.box((0.0, FLOOR_Y + 0.78, -2.90), (0.68, 1.12, 0.56), m["oak"])      # wooden speaker podium / ballot box
    b.hit((0.0, FLOOR_Y + 0.60, -4.50), (3.90, 1.20, 1.00))
    # 6 oak public meeting benches (3 west, 3 east, leaving a 2.60 m wide central walk aisle!).
    for sx in (-1.0, 1.0):
        for bz in (-1.00, 1.20, 3.40):
            b.box((sx * 2.95, FLOOR_Y + 0.24, bz), (3.00, 0.44, 0.54), m["oak"])
            b.box((sx * 2.95, FLOOR_Y + 0.64, bz + 0.22), (3.00, 0.44, 0.10), m["oak"])
            b.hit((sx * 2.95, FLOOR_Y + 0.42, bz), (3.00, 0.84, 0.60))
    # Hanging brass-globe interior hall lamps.
    for lz in (-3.2, 0.6, 4.0):
        b.box((0.0, WALL_TOP - 0.55, lz), (0.06, 0.90, 0.06), m["brass"])
        b.box((0.0, WALL_TOP - 1.05, lz), (0.42, 0.32, 0.42), m["lamp"])

    notes = (
        "Standing List Round 20 (1/4): 1874 Tolvermill Township Hall & Polling House (`mill_township_hall`, "
        "13.50 x 17.80 x 11.58 m, +Z classical portico front, 2 parts `mill_township_hall` + `solid-colonly`, "
        "role `sign_panel`). Greek-Revival red-brick & creek-limestone rural civic hall with 4-column pedimented "
        "front portico, blank frieze tablet & roadside ballot notice board, 4-step front/rear stone stairs plus "
        "east 1:12 access ramp, dark-slate gable roof & open white-timber belfry cupola with hanging bronze bell, "
        "and walkable pine-floored meeting hall with oak trustee dais, podium, and 6 public benches."
    )
    record = oc.export("mill_township_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("mill_township_hall", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.20, 4.60, 0.50)))


if __name__ == "__main__":
    build()
