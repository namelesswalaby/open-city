"""Standing List Round 20 (2/4, Damhead): 1929 Promenade White-Board Lakeside Hotel (`damhead_boardwalk_hotel`).

Design sheet: `staging/gemini/design_damhead_boardwalk_hotel.md`.
Canonical lore (`mods/base/lore/city.md:637-643`): Classic three-storey white-board 1929 Damhead
Promenade resort hotel obeying the town's three-floor white-paint waterfront ordinance, with stacked
double-tier lake-facing verandas, blue-shuttered windows, hipped roof with dormers & widow's walk.

Key dimensions:
  - Overall: ~18.60 m wide (16.40 m hotel body x = -8.20..+8.20 m + west 1:12 ramp) x 14.80 m deep
    (10.20 m body z = -5.40..+4.80 m + 2.60 m double-tier +Z verandas + 4-step front/rear stairs)
    x 12.65 m tall to widow's-walk flagpole.
  - Three storeys of crisp white timber siding over a fieldstone lakefront plinth, slate-blue window
    shutters, hipped slate-blue roof with 3 front gable dormers & rooftop white widow's-walk railing.
  - Double-tier +Z verandas on floors 1 & 2 with 6 white columns, spindle railings, resort chairs,
    blank navy-framed hotel signboard (`sign_panel`, 6.80 x 0.78 m), 4-step stairs + west 1:12 ramp.
  - Walk-through +Z/-Z open portals into honey-oak hotel lobby with mahogany reception desk, parlor
    seating, brass luggage cart, and warm ceiling globes.
  - Two parts: `damhead_boardwalk_hotel` + `solid-colonly`.

Run with:  python3 art/build.py damhead_boardwalk_hotel
Writes mods/base/models/damhead_boardwalk_hotel.glb and art/data/damhead_boardwalk_hotel.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#8f8c82",         # fieldstone lakefront plinth & veranda pier footings
    "wall": "#f2f0ea",          # crisp white-board Promenade resort clapboard & columns
    "trim": "#e0ddd4",          # subtle white cornice, belt bands & dormer casings
    "shutter": "#3b5a73",       # lakeside slate-blue painted wooden shutters & sign frame
    "roof": "#364654",          # deep maritime slate-blue standing-seam hipped roof
    "porch": "#867058",         # weathered cedar veranda decking & stairs
    "floor": "#a6855c",         # honey-oak hotel lobby floor
    "oak": "#694128",           # mahogany reception desk, parlor benches & porch chairs
    "brass": "#c8a24e",         # luggage cart, flagpole finial & lobby sconces
    "glass": "#92b3be",         # guestroom & resort lobby glazing
    "lamp": "#f7e8b4",          # warm lobby chandeliers & veranda porch globes
    "sign_panel": "#f5f1e6",    # blank navy-framed hotel veranda signboard (no text)
}

FLOOR_Y = 0.68       # 4 risers x 0.170 m (<= 7 in)
FL2_Y = 3.68         # second floor veranda deck
FL3_Y = 6.68         # third floor level
WALL_TOP = 9.55      # strict three-storey Promenade height limit
HX = 8.20            # 16.40 m wide hotel body (x = -8.20 .. +8.20 m)
Z_BACK = -5.40
Z_FRONT = 4.80       # 10.20 m deep main block
Z_VER = 7.40         # 2.60 m deep stacked lake-facing verandas
WT = 0.28


def add_hipped_roof(b, x0, x1, z0, z1, y_eave, y_top, inset, mat):
    """Watertight truncated pyramidal hipped roof (classic resort hip roof topped by widow's walk)."""
    b0 = (x0, y_eave, z0)
    b1 = (x1, y_eave, z0)
    b2 = (x1, y_eave, z1)
    b3 = (x0, y_eave, z1)
    t0 = (x0 + inset, y_top, z0 + inset)
    t1 = (x1 - inset, y_top, z0 + inset)
    t2 = (x1 - inset, y_top, z1 - inset)
    t3 = (x0 + inset, y_top, z1 - inset)
    v = [b.seen._v(*bl(pt)) for pt in (b0, b1, b2, b3, t0, t1, t2, t3)]
    slot = b.seen._slot(mat)
    faces = [
        [v[0], v[3], v[2], v[1]],  # bottom soffit
        [v[4], v[5], v[6], v[7]],  # flat widow's-walk top deck
        [v[0], v[1], v[5], v[4]],  # -Z slope
        [v[1], v[2], v[6], v[5]],  # +X slope
        [v[2], v[3], v[7], v[6]],  # +Z slope
        [v[3], v[0], v[4], v[7]],  # -X slope
    ]
    for fv in faces:
        f = b.seen.bm.faces.new(fv)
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


def add_shuttered_window(b, cx, cy, cz, axis, wall_t, m):
    """Crisp resort sash window flanked by slate-blue wooden shutters."""
    if axis == "z":
        b.box((cx, cy, cz), (1.16, 1.56, wall_t + 0.04), m["trim"])
        b.box((cx, cy, cz), (0.98, 1.38, wall_t + 0.07), m["glass"])
        for sx in (-1.0, 1.0):
            b.box((cx + sx * 0.78, cy, cz), (0.36, 1.52, wall_t + 0.06), m["shutter"])
    else:
        b.box((cx, cy, cz), (wall_t + 0.04, 1.56, 1.16), m["trim"])
        b.box((cx, cy, cz), (wall_t + 0.07, 1.38, 0.98), m["glass"])
        for sz in (-1.0, 1.0):
            b.box((cx, cy, cz + sz * 0.78), (wall_t + 0.06, 1.52, 0.36), m["shutter"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.20 if role in ("glass", "lamp") else (0.35 if role == "brass" else (0.48 if role == "sign_panel" else (0.62 if role in ("shutter", "roof") else 0.85)))
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("damhead_boardwalk_hotel", solid_name="solid-colonly")
    b.first = m["wall"]

    # --- 1. Fieldstone Plinth, Honey-Oak Lobby Floor & Stacked Veranda Decks ---
    b.box((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0, FLOOR_Y, Z_FRONT - Z_BACK), m["stone"])
    b.box((0.0, FLOOR_Y + 0.015, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 - 0.50, 0.04, Z_FRONT - Z_BACK - 0.50), m["floor"])
    # Main ground-floor +Z veranda deck on fieldstone piers.
    b.box((0.0, FLOOR_Y - 0.06, (Z_FRONT + Z_VER) * 0.5), (HX * 2.0, 0.14, Z_VER - Z_FRONT), m["porch"])
    for px in (-7.95, -4.75, -1.65, 1.65, 4.75, 7.95):
        b.box((px, (FLOOR_Y - 0.12) * 0.5, Z_VER - 0.20), (0.44, FLOOR_Y - 0.12, 0.44), m["stone"])
    b.hit((0.0, FLOOR_Y * 0.5, (Z_BACK + Z_VER) * 0.5), (HX * 2.0, FLOOR_Y, Z_VER - Z_BACK))

    # --- 2. 4-Step Front & Rear Stairs (0.170 m risers <= 7 in) + West 1:12 Access Ramp ---
    for i in range(4):
        sy = (i + 1) * (FLOOR_Y / 4.0)
        sz = Z_VER + (4 - i) * 0.30 - 0.15
        b.box((0.0, sy * 0.5, sz), (3.60, sy, 0.30), m["porch"])
        b.hit((0.0, sy * 0.5, sz), (3.60, sy, 0.30))
    for i in range(4):
        sy = (i + 1) * (FLOOR_Y / 4.0)
        sz = Z_BACK - (4 - i) * 0.30 + 0.15
        b.box((0.0, sy * 0.5, sz), (2.00, sy, 0.30), m["porch"])
        b.hit((0.0, sy * 0.5, sz), (2.00, sy, 0.30))

    # West 1:12 step-free timber ramp along west flank (x = -8.90, width 1.30 m, z = -2.20 .. +6.00 -> 8.20 m run!).
    RX = -HX - 0.70
    add_ramp_z(b, RX, 1.30, -2.20, 6.00, 0.03, FLOOR_Y, 0.14, m["porch"])
    b.box((RX, FLOOR_Y - 0.06, 6.70), (1.30, 0.14, 1.40), m["porch"])
    b.hit((RX, FLOOR_Y * 0.5, 6.70), (1.30, FLOOR_Y, 1.40))
    b.beam((RX - 0.60, 0.94, -2.15), (RX - 0.60, FLOOR_Y + 0.92, 6.00), 0.055, 0.055, m["wall"])
    b.beam((RX - 0.60, FLOOR_Y + 0.92, 6.00), (RX - 0.60, FLOOR_Y + 0.92, 7.34), 0.055, 0.055, m["wall"])
    b.beam((RX - 0.60, FLOOR_Y + 0.92, 7.34), (-HX, FLOOR_Y + 0.92, 7.34), 0.055, 0.055, m["wall"])
    for pz, py0 in ((-2.15, 0.03), (1.90, 0.36), (6.00, FLOOR_Y), (7.34, FLOOR_Y)):
        b.box((RX - 0.60, py0 + 0.46, pz), (0.055, 0.92, 0.055), m["wall"])

    # --- 3. Three-Storey White-Board Hotel Walls (y = 0.68 .. 9.55 m) & Shuttered Windows ---
    H_WALL = WALL_TOP - FLOOR_Y
    Y_WALL = FLOOR_Y + H_WALL * 0.5
    FD_W, FD_H = 2.20, 2.50
    RD_W, RD_H = 1.40, 2.30

    # Front (+Z) & Rear (-Z) walls with open ground-floor lobby walk-through portals.
    for sz, bz, dw, dh in ((1.0, Z_FRONT - WT * 0.5, FD_W, FD_H), (-1.0, Z_BACK + WT * 0.5, RD_W, RD_H)):
        for x0, x1 in [(-HX, -dw * 0.5), (dw * 0.5, HX)]:
            b.box(((x0 + x1) * 0.5, Y_WALL, bz), (x1 - x0, H_WALL, WT), m["wall"])
            b.hit(((x0 + x1) * 0.5, Y_WALL, bz), (x1 - x0, H_WALL, WT))
        b.box((0.0, (FLOOR_Y + dh + WALL_TOP) * 0.5, bz), (dw, WALL_TOP - (FLOOR_Y + dh), WT), m["wall"])
        b.hit((0.0, (FLOOR_Y + dh + WALL_TOP) * 0.5, bz), (dw, WALL_TOP - (FLOOR_Y + dh), WT))
        # Crisp shutter-blue doorway trim.
        b.box((0.0, FLOOR_Y + dh + 0.07, bz), (dw + 0.28, 0.14, WT + 0.06), m["shutter"])
        for sx in (-1.0, 1.0):
            b.box((sx * (dw * 0.5 + 0.06), FLOOR_Y + dh * 0.5, bz), (0.12, dh, WT + 0.06), m["shutter"])
        # Five-bay shuttered hotel windows across floors 1, 2 & 3!
        for fl_y in (FLOOR_Y + 1.55, FL2_Y + 1.50, FL3_Y + 1.45):
            for wx in (-6.20, -3.10, 0.0, 3.10, 6.20):
                if fl_y < 3.0 and abs(wx) < 1.5:
                    continue  # skip ground-floor lobby doorway bay
                add_shuttered_window(b, wx, fl_y, bz, "z", WT, m)

    # Side walls (-X and +X) with horizontal storey trim bands & 3 shuttered windows per floor.
    for sx in (-1.0, 1.0):
        wx = sx * (HX - WT * 0.5)
        b.box((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK), m["wall"])
        b.hit((wx, Y_WALL, (Z_BACK + Z_FRONT) * 0.5), (WT, H_WALL, Z_FRONT - Z_BACK))
        for fl_y in (FLOOR_Y + 1.55, FL2_Y + 1.50, FL3_Y + 1.45):
            for wz in (-3.20, -0.30, 2.60):
                add_shuttered_window(b, wx, fl_y, wz, "x", WT, m)

    # Horizontal floor belt moldings & deep upper white cornice wrapping all four faces.
    for by in (FL2_Y, FL3_Y):
        b.box((0.0, by, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 + 0.16, 0.14, Z_FRONT - Z_BACK + 0.16), m["trim"])
    b.box((0.0, WALL_TOP - 0.12, (Z_BACK + Z_FRONT) * 0.5), (HX * 2.0 + 0.44, 0.26, Z_FRONT - Z_BACK + 0.44), m["trim"])

    # --- 4. Double-Tier Lakeside Verandas (+Z, Floors 1 & 2) + Columns, Balustrades & Blank Sign ---
    # Second-floor veranda deck (y = FL2_Y = 3.68 m) & veranda roof deck (y = FL3_Y = 6.68 m).
    b.box((0.0, FL2_Y, (Z_FRONT + Z_VER) * 0.5), (HX * 2.0 + 0.10, 0.22, Z_VER - Z_FRONT + 0.10), m["wall"])
    b.box((0.0, FL3_Y, (Z_FRONT + Z_VER) * 0.5), (HX * 2.0 + 0.26, 0.24, Z_VER - Z_FRONT + 0.26), m["roof"])
    b.box((0.0, FL3_Y - 0.16, Z_VER - 0.06), (HX * 2.0 + 0.14, 0.22, 0.18), m["wall"])
    # Six stacked white classical columns along front veranda edge (both tiers!).
    COL_XS = (-8.04, -4.85, -1.85, 1.85, 4.85, 8.04)
    for px in COL_XS:
        b.box((px, FLOOR_Y + 1.48, Z_VER - 0.12), (0.20, 2.96, 0.20), m["wall"])
        b.box((px, FL2_Y + 1.48, Z_VER - 0.12), (0.20, 2.96, 0.20), m["wall"])
        b.hit((px, FLOOR_Y + 1.50, Z_VER - 0.12), (0.24, 3.00, 0.24))

    # Crisp white veranda balustrades on Floor 1 (leaving center 3.60 m stairs & west ramp clear!) & full Floor 2.
    def add_rail(x0, x1, y_base, z_pos):
        xc, rl = (x0 + x1) * 0.5, x1 - x0
        b.box((xc, y_base + 0.92, z_pos), (rl, 0.08, 0.10), m["wall"])
        b.box((xc, y_base + 0.14, z_pos), (rl, 0.06, 0.08), m["wall"])
        n_bal = max(3, int(rl / 0.48))
        for k in range(1, n_bal):
            b.box((x0 + rl * (k / n_bal), y_base + 0.53, z_pos), (0.04, 0.72, 0.04), m["wall"])

    for x0, x1 in [(-7.94, -4.95), (-4.75, -1.95), (1.95, 4.75), (4.95, 7.94)]:
        add_rail(x0, x1, FLOOR_Y, Z_VER - 0.12)
    for x0, x1 in [(-7.94, -4.95), (-4.75, -1.95), (-1.75, 1.75), (1.95, 4.75), (4.95, 7.94)]:
        add_rail(x0, x1, FL2_Y + 0.10, Z_VER - 0.12)
    # East end railing on Floor 1 & both end railings on Floor 2.
    for ex, yb in ((8.04, FLOOR_Y), (8.04, FL2_Y + 0.10), (-8.04, FL2_Y + 0.10)):
        b.box((ex, yb + 0.92, 6.05), (0.10, 0.08, 2.40), m["wall"])
        b.box((ex, yb + 0.14, 6.05), (0.08, 0.06, 2.40), m["wall"])
        for bz in (5.25, 5.75, 6.25, 6.75):
            b.box((ex, yb + 0.53, bz), (0.04, 0.72, 0.04), m["wall"])

    # Four wooden resort veranda chairs & warm porch ceiling globes!
    for cx in (-6.40, -3.40, 3.40, 6.40):
        b.box((cx, FLOOR_Y + 0.24, 5.85), (0.64, 0.42, 0.58), m["oak"])
        b.box((cx, FLOOR_Y + 0.66, 5.56), (0.64, 0.66, 0.09), m["oak"])
    for lx in (-4.80, 0.0, 4.80):
        b.box((lx, FL2_Y - 0.24, 6.10), (0.28, 0.20, 0.28), m["lamp"])

    # Prominent navy-framed blank hotel signboard (`sign_panel`, 6.80 x 0.78 m) centered over Floor 2 veranda!
    b.box((0.0, FL3_Y + 0.44, Z_VER + 0.12), (7.04, 0.92, 0.08), m["shutter"])
    b.box((0.0, FL3_Y + 0.44, Z_VER + 0.155), (6.80, 0.78, 0.05), m["sign_panel"])

    # --- 5. Hipped Maritime Slate-Blue Roof, 3 Front Gable Dormers & Rooftop Widow's Walk ---
    add_hipped_roof(b, -HX - 0.45, HX + 0.45, Z_BACK - 0.45, Z_FRONT + 0.45, WALL_TOP, 11.75, 3.20, m["roof"])
    # Three crisp white lakeside gable dormers projecting out of the +Z hipped roof slope!
    for dx in (-4.50, 0.0, 4.50):
        b.box((dx, 10.35, 3.65), (1.76, 1.38, 1.90), m["wall"])
        b.box((dx, 10.42, 4.62), (1.10, 1.06, 0.08), m["glass"])
        b.box((dx, 11.12, 3.65), (2.06, 0.22, 2.20), m["roof"])
    # Rooftop white spindle widow's-walk balustrade + central brass flagpole finial (to y = 12.65 m)!
    WX, WZ0, WZ1 = 5.35, -2.55, 1.95
    for sx in (-1.0, 1.0):
        b.box((sx * WX, 12.48, (WZ0 + WZ1) * 0.5), (0.09, 0.09, WZ1 - WZ0 + 0.10), m["wall"])
        for pz in (WZ0, -1.05, 0.45, WZ1):
            b.box((sx * WX, 12.12, pz), (0.12, 0.76, 0.12), m["wall"])
    for sz in (WZ0, WZ1):
        b.box((0.0, 12.48, sz), (WX * 2.0 + 0.10, 0.09, 0.09), m["wall"])
        for px in (-2.65, 0.0, 2.65):
            b.box((px, 12.12, sz), (0.10, 0.76, 0.10), m["wall"])
    b.box((0.0, 12.22, -0.30), (0.10, 0.90, 0.10), m["brass"])

    # --- 6. Walkable Resort Lobby Interior: Mahogany Reception Desk, Parlor Seating & Luggage Cart ---
    # Mahogany front desk along east lobby flank (x = +4.40, z = +0.40; leaving wide center walk-through clear!).
    b.box((4.40, FLOOR_Y + 0.56, 0.40), (0.86, 1.12, 4.40), m["oak"])
    b.hit((4.40, FLOOR_Y + 0.56, 0.40), (0.90, 1.12, 4.40))
    # Parlor lounge benches & low coffee table on west lobby side.
    b.box((-5.20, FLOOR_Y + 0.26, 0.40), (0.72, 0.48, 3.20), m["oak"])
    b.box((-3.80, FLOOR_Y + 0.24, 0.40), (0.95, 0.44, 1.60), m["oak"])
    # Brass hotel bellhop luggage cart beside east lobby pillar.
    b.box((2.40, FLOOR_Y + 0.12, 2.60), (0.76, 0.14, 1.16), m["brass"])
    b.box((2.40, FLOOR_Y + 0.95, 2.08), (0.72, 1.65, 0.06), m["brass"])
    b.box((2.40, FLOOR_Y + 0.95, 3.12), (0.72, 1.65, 0.06), m["brass"])
    b.box((2.40, FLOOR_Y + 1.76, 2.60), (0.72, 0.06, 1.08), m["brass"])
    # Warm lobby chandelier globes.
    for lz in (-2.0, 1.8):
        b.box((0.0, FL2_Y - 0.55, lz), (0.58, 0.34, 0.58), m["lamp"])

    notes = (
        "Standing List Round 20 (2/4): 1929 Damhead Promenade White-Board Lakeside Hotel (`damhead_boardwalk_hotel`, "
        "18.60 x 14.80 x 12.67 m, +Z double-tier veranda front, 2 parts `damhead_boardwalk_hotel` + `solid-colonly`, "
        "role `sign_panel`). Classic three-storey white-painted timber lakeside resort hotel obeying Damhead's "
        "Promenade ordinance, with slate-blue shutters, hipped roof with 3 gable dormers & rooftop widow's walk, "
        "double-tier white-columned verandas with spindle balustrades, resort chairs, 4-step front/rear stairs "
        "+ west 1:12 ramp, blank navy-framed hotel signboard (6.80 x 0.78 m), and walkable lobby with desk & luggage cart."
    )
    record = oc.export("damhead_boardwalk_hotel", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("damhead_boardwalk_hotel", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((-0.20, 5.40, 0.60)))


if __name__ == "__main__":
    build()
