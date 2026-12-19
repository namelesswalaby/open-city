"""Standing List Round 19 (2/4, Damhead): 1909 Works Board Numbered Camp Cabin (`damhead_camp_cabin`).

Design sheet: `staging/gemini/design_damhead_camp_cabin.md`.
Canonical lore (`mods/base/lore/city.md:629-635`): Repeatable 1909 Works Board dam-builder's board hut
sold off after 1913 and fitted with an added shaded front veranda as a Damhead Water holiday cabin,
carrying a blank framed hut-number plaque (`sign_panel`) beside the front door.

Key dimensions:
  - Overall: ~7.40 m wide (x = -3.30..+3.30 m + eaves) x 10.10 m deep (z = -3.80..+2.40 m original
    hut + added +Z veranda to +4.60 m + 3-step front/rear stairs) x 5.95 m tall to brick stove chimney.
  - Game-painted house roles (`siding`, `siding_line`, `roof`, `trim`, `door`) defaulting to the
    Camp's cream/forest-green/verdigris-tin palette so straight ranks of huts can match or vary.
  - Added +Z veranda with separate shed tin roof, spindle railings, two wooden Adirondack chairs,
    porch lantern, and blank framed hut-number plaque (`sign_panel`, 0.48 x 0.36 m).
  - Straight walk-through open +Z/-Z doors into pine-floored cabin with double bunk bed, dining
    table & benches, kitchen counter, cast-iron woodstove, and hanging cabin lamp.
  - Two parts: `damhead_camp_cabin` + `solid-colonly`.

Run with:  python3 art/build.py damhead_camp_cabin
Writes mods/base/models/damhead_camp_cabin.glb and art/data/damhead_camp_cabin.json.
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
    "stone": "#8b887e",         # fieldstone pier footings & under-hut skirting
    "siding": "#e4dcc9",        # game-painted board-and-batten cabin walls (default Camp cream)
    "siding_line": "#cdc3ac",   # vertical board-batten shadow strips
    "trim": "#244734",          # game-painted posts, eaves, railings & casings (default Camp green)
    "door": "#244734",          # game-painted swung-in interior front door leaf
    "roof": "#4f7268",          # game-painted standing-seam tin roof (default verdigris tin)
    "brick": "#8d4637",         # east-side woodstove chimney stack
    "floor": "#9f7b52",         # honey-pine interior cabin floor
    "porch": "#7f654b",         # weathered cedar added veranda deck & stairs
    "oak": "#69472c",           # bunk frame, table, benches, kitchen counter & porch chairs
    "bedding": "#b55a45",       # folded cabin wool blanket on bunk beds
    "iron": "#292d31",          # cast-iron cabin woodstove & stovepipe
    "glass": "#8da9b2",         # cabin sash windows
    "lamp": "#f6e4aa",          # warm porch & interior cabin lamps
    "sign_panel": "#f4ede0",    # blank framed hut-number plaque beside front door (no text)
}

FLOOR_Y = 0.50
WALL_TOP = 3.35
RIDGE_Y = 5.35
HX = 3.30            # 6.60 m wide hut (x = -3.30 .. +3.30 m)
Z_BACK = -3.80
Z_FRONT = 2.40       # original 1909 hut front wall (6.20 m long)
Z_PORCH = 4.60       # added 2.20 m lakeside veranda
WT = 0.20


def add_gable_roof_z(b, half_w, z0, z1, y_eave, y_ridge, thick, mat):
    """Symmetric front-gable tin roof over the original 1909 hut (ridge along Z)."""
    span = half_w + 0.42
    rise = y_ridge - y_eave
    L = math.hypot(span, rise)
    for sx in (-1.0, 1.0):
        x_in, y_in = 0.0, y_ridge
        x_out = sx * span
        y_out = y_eave - 0.42 * (rise / span)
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


def add_shed_roof_x(b, x0, x1, z_high, y_high, z_low, y_low, thick, mat):
    """Shallow shed veranda tin roof grafted onto the +Z front facade."""
    dz = z_low - z_high
    dy = y_low - y_high
    L = math.hypot(dz, dy)
    nz = -dy / L * thick
    ny = abs(dz) / L * thick
    pts = [(z_high, y_high), (z_low, y_low), (z_low + nz, y_low + ny), (z_high + nz, y_high + ny)]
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


def add_gable_tri_z(b, half_w, z, y_base, y_ridge, thick, mat):
    """Solid triangular front/rear gable wall."""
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


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.22 if role in ("glass", "lamp") else (0.45 if role in ("iron", "sign_panel") else (0.65 if role in ("trim", "door", "roof") else 0.88))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_camp_cabin", solid_name="solid-colonly")
    b.first = m["siding"]

    # --- 1. Fieldstone Pier Footings, Pine Cabin Floor & Added Veranda Deck ---
    b.box((0.0, 0.22, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 - 0.16, 0.44, Z_FRONT - Z_BACK - 0.16), m["stone"])
    for px in (-3.15, 0.0, 3.15):
        for pz in (Z_BACK + 0.15, Z_FRONT, Z_PORCH - 0.15):
            b.box((px, 0.24, pz), (0.38, 0.48, 0.38), m["stone"])
    b.box((0.0, FLOOR_Y - 0.04, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0, 0.08, Z_FRONT - Z_BACK), m["floor"])
    b.box((0.0, FLOOR_Y - 0.04, (Z_FRONT + Z_PORCH) * 0.5), (HX * 2.0, 0.08, Z_PORCH - Z_FRONT), m["porch"])
    b.hit((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_PORCH) * 0.5), (HX * 2.0, FLOOR_Y, Z_PORCH - Z_BACK))

    # --- 2. 3-Step Front & Rear Timber Stairs (risers 0.167 m <= 7 in) ---
    DOOR_X = -1.25
    for i in range(3):
        st_y = (i + 1) * (FLOOR_Y / 3.0)
        st_z = Z_PORCH + (3 - i) * 0.28 - 0.14
        b.box((DOOR_X, st_y * 0.5, st_z), (1.90, st_y, 0.28), m["porch"])
        b.hit((DOOR_X, st_y * 0.5, st_z), (1.90, st_y, 0.28))
    for i in range(3):
        st_y = (i + 1) * (FLOOR_Y / 3.0)
        st_z = Z_BACK - (3 - i) * 0.28 + 0.14
        b.box((DOOR_X, st_y * 0.5, st_z), (1.50, st_y, 0.28), m["porch"])
        b.hit((DOOR_X, st_y * 0.5, st_z), (1.50, st_y, 0.28))

    # --- 3. 1909 Board-and-Batten Cabin Walls (`siding` / `siding_line`) & Doorways ---
    H_WALL = WALL_TOP - FLOOR_Y
    Y_WALL = FLOOR_Y + H_WALL * 0.5
    DOOR_W, DOOR_H = 1.15, 2.15

    # Front (+Z) & Rear (-Z) cabin walls with aligned walk-through open doors at x = -1.25.
    for sz, bz, dw, dh in ((1.0, Z_FRONT, DOOR_W, DOOR_H), (-1.0, Z_BACK, 1.05, 2.10)):
        segs = [
            (-HX, DOOR_X - dw * 0.5, FLOOR_Y, WALL_TOP),
            (DOOR_X - dw * 0.5, DOOR_X + dw * 0.5, FLOOR_Y + dh, WALL_TOP),
            (DOOR_X + dw * 0.5, HX, FLOOR_Y, WALL_TOP),
        ]
        for x0, x1, y0, y1 in segs:
            b.box(((x0 + x1) * 0.5, (y0 + y1) * 0.5, bz), (x1 - x0, y1 - y0, WT), m["siding"])
            b.hit(((x0 + x1) * 0.5, (y0 + y1) * 0.5, bz), (x1 - x0, y1 - y0, WT))
        # Door trim & glazed lakeside window on the east half of both walls (x = +1.45).
        for sx in (-1.0, 1.0):
            b.box((DOOR_X + sx * (dw * 0.5 + 0.045), FLOOR_Y + dh * 0.5, bz), (0.09, dh, WT + 0.05), m["trim"])
        b.box((DOOR_X, FLOOR_Y + dh + 0.05, bz), (dw + 0.22, 0.10, WT + 0.05), m["trim"])
        b.box((1.45, 2.05, bz), (1.36, 1.24, WT + 0.04), m["trim"])
        b.box((1.45, 2.05, bz), (1.18, 1.06, WT + 0.07), m["glass"])
        # Solid gable triangle above WALL_TOP + louver vent near peak.
        add_gable_tri_z(b, HX, bz, WALL_TOP, RIDGE_Y, WT, m["siding"])
        b.box((0.0, 4.45, bz), (0.64, 0.52, WT + 0.05), m["trim"])

    # Swung-in game-painted `door` leaf folded cleanly against the west interior front jamb.
    b.box((DOOR_X - DOOR_W * 0.5 + 0.05, FLOOR_Y + 1.05, Z_FRONT - 0.54), (0.055, 2.10, 0.96), m["door"])

    # Blank framed hut-number plaque (`sign_panel`, 0.56 x 0.38 m) mounted cleanly on the front veranda eave over the steps!
    b.box((DOOR_X, FLOOR_Y + 2.66, Z_PORCH + 0.32), (0.66, 0.48, 0.05), m["trim"])
    b.box((DOOR_X, FLOOR_Y + 2.66, Z_PORCH + 0.342), (0.56, 0.38, 0.036), m["sign_panel"])

    # Side walls (-X and +X) with corner trim, batten strips & side sash windows.
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK), m["siding"])
        b.hit((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK))
        for cz in (Z_BACK, Z_FRONT):
            b.box((sx * HX, Y_WALL, cz), (0.12, H_WALL + 0.04, 0.12), m["trim"])
        for wz in (-2.00, 0.60):
            if sx > 0 and wz < 0:
                continue  # reserve east-back wall for brick stove chimney
            b.box((wx, 2.05, wz), (WT + 0.04, 1.18, 1.04), m["trim"])
            b.box((wx, 2.05, wz), (WT + 0.07, 1.00, 0.86), m["glass"])
        for bz in (-3.1, -0.7, 1.7):
            b.box((sx * (HX + 0.014), Y_WALL, bz), (0.034, H_WALL - 0.10, 0.05), m["siding_line"])

    # --- 4. Added 1920s Front Veranda (Separate Shed Tin Roof, Spindle Railings & Porch Chairs) ---
    for px in (-3.22, -2.25, -0.25, 3.22):
        b.box((px, FLOOR_Y + 1.25, Z_PORCH - 0.08), (0.13, 2.50, 0.13), m["trim"])
    b.box((0.0, FLOOR_Y + 2.52, Z_PORCH - 0.08), (HX * 2.0 + 0.10, 0.18, 0.16), m["trim"])
    # Veranda railings (front east & west flanks + both side ends, leaving the 1.90 m stair entry open!).
    for x0, x1 in [(-3.16, -2.31), (-0.19, 3.16)]:
        xc, rl = (x0 + x1) * 0.5, x1 - x0
        b.box((xc, FLOOR_Y + 0.88, Z_PORCH - 0.08), (rl, 0.06, 0.07), m["trim"])
        b.box((xc, FLOOR_Y + 0.15, Z_PORCH - 0.08), (rl, 0.05, 0.05), m["trim"])
        n_bal = max(2, int(rl / 0.42))
        for k in range(1, n_bal):
            b.box((x0 + rl * (k / n_bal), FLOOR_Y + 0.51, Z_PORCH - 0.08), (0.036, 0.68, 0.036), m["trim"])
    for sx in (-1.0, 1.0):
        ex = sx * 3.22
        b.box((ex, FLOOR_Y + 0.88, 3.50), (0.07, 0.06, 2.08), m["trim"])
        b.box((ex, FLOOR_Y + 0.15, 3.50), (0.05, 0.05, 2.08), m["trim"])
        for bz in (2.85, 3.30, 3.75, 4.20):
            b.box((ex, FLOOR_Y + 0.51, bz), (0.036, 0.68, 0.036), m["trim"])

    # Two simple wooden Adirondack lake chairs on the shaded east veranda!
    for cx in (0.95, 2.25):
        b.box((cx, FLOOR_Y + 0.24, 3.35), (0.64, 0.42, 0.58), m["oak"])
        b.box((cx, FLOOR_Y + 0.66, 3.06), (0.64, 0.66, 0.09), m["oak"])
    # Warm veranda porch lantern over the front steps.
    b.box((DOOR_X, FLOOR_Y + 2.38, Z_PORCH - 0.70), (0.24, 0.14, 0.24), m["lamp"])

    # --- 5. Main Front-Gable Tin Roof + Separate Added Shed Veranda Tin Roof + East Chimney ---
    add_gable_roof_z(b, HX, Z_BACK - 0.42, Z_FRONT + 0.42, WALL_TOP, RIDGE_Y, 0.14, m["roof"])
    b.box((0.0, RIDGE_Y + 0.16, (Z_BACK + Z_FRONT) * 0.5), (0.20, 0.14, Z_FRONT - Z_BACK + 0.90), m["trim"])
    # Distinct shallower shed tin roof grafted onto the +Z wall over the added veranda!
    add_shed_roof_x(b, -HX - 0.36, HX + 0.36, Z_FRONT, WALL_TOP + 0.32, Z_PORCH + 0.34, FLOOR_Y + 2.50, 0.13, m["roof"])
    # East exterior brick stove chimney rising cleanly past the tin roof to y = 5.95 m.
    b.box((HX + 0.18, 2.95, -2.05), (0.62, 5.90, 0.76), m["brick"])
    b.box((HX + 0.18, 5.94, -2.05), (0.72, 0.10, 0.86), m["stone"])
    b.hit((HX + 0.18, 1.80, -2.05), (0.66, 3.60, 0.80))

    # --- 6. Walkable Cabin Interior: Bunk Bed, Dining Table, Kitchen Counter & Cast-Iron Stove ---
    # Timber double bunk bed along the east-front corner (x = +1.85, z = +0.55; clear of west walk-through!).
    for dx in (-0.95, 0.95):
        for dz in (-0.52, 0.52):
            b.box((1.85 + dx, FLOOR_Y + 0.92, 0.55 + dz), (0.09, 1.84, 0.09), m["oak"])
    for by in (0.48, 1.38):
        b.box((1.85, FLOOR_Y + by, 0.55), (1.96, 0.18, 1.06), m["bedding"])
    b.hit((1.85, FLOOR_Y + 0.90, 0.55), (2.00, 1.80, 1.12))
    # Compact kitchen counter along rear-east wall & oak dining table + bench on west wall.
    b.box((1.35, FLOOR_Y + 0.46, -3.28), (2.20, 0.92, 0.68), m["oak"])
    b.box((-2.62, FLOOR_Y + 0.38, -0.75), (0.86, 0.76, 1.45), m["oak"])
    # Cast-iron cabin stove beside the east chimney & hanging warm ceiling lamp.
    b.box((2.65, FLOOR_Y + 0.52, -2.05), (0.62, 1.04, 0.62), m["iron"])
    b.box((2.82, FLOOR_Y + 1.80, -2.05), (0.16, 1.60, 0.16), m["iron"])
    b.box((0.0, WALL_TOP - 0.15, -0.60), (0.05, 0.55, 0.05), m["iron"])
    b.box((0.0, WALL_TOP - 0.46, -0.60), (0.36, 0.14, 0.36), m["lamp"])

    notes = (
        "Standing List Round 19 (2/4): 1909 Damhead Works Board Numbered Camp Cabin (`damhead_camp_cabin`, "
        "7.44 x 10.10 x 5.99 m, +Z veranda front, 2 parts `damhead_camp_cabin` + `solid-colonly`, "
        "game-painted `siding`/`siding_line`/`roof`/`trim`/`door` + blank hut-number `sign_panel`). "
        "Board-and-batten front-gable builder's hut on fieldstone piers with visibly added shallower "
        "shed-roofed lakeside veranda, spindle railings, two Adirondack chairs, 3-step front/rear stairs, "
        "east brick stove chimney, and walkable cabin interior with bunk beds, table, counter & woodstove."
    )
    record = oc.export("damhead_camp_cabin", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_camp_cabin", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 2.40, 0.40)))


if __name__ == "__main__":
    build()
