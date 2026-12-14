"""Midwest Kit: 1920s Craftsman bungalow with sweeping gable roof, front shed dormer, tapered
porch columns on brick piers, exposed gable knee braces, and walkable interior.

Run with:  python3 art/build.py kit_bungalow
Writes mods/base/models/kit_bungalow.glb and art/data/kit_bungalow.json.

A classic American Midwest 1.5-storey Craftsman bungalow (8.8 m wide x 11.2 m deep including
a 2.5 m full-width recessed front porch under the main roof; eaves 3.35 m, ridge 6.75 m):
  * Raised red-brick basement foundation (-0.50 .. +0.65 m) with basement side windows, wide
    concrete front steps flanked by brick cheek walls, and a solid brick porch parapet with
    limestone coping.
  * Four tapered cream Craftsman columns seated on brick porch piers, sage-olive clapboard
    siding, creamy-white trim, deep overhanging eaves with triangular Craftsman knee braces,
    wide three-window front shed dormer, and an exterior west-gable brick fireplace chimney.
  * Open walk-in front (1.12 x 2.20 m) and rear (1.05 x 2.15 m) doorways, walkable oak-floored
    living and dining rooms with an interior brick hearth and cased dividing arch.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Craftsman porch and
front shed dormer face +Z). Zero on ground at grade in the centre of the 8.8 x 11.2 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl, wall_pieces

COLOURS = {
    "siding": "#7f8a76",
    "siding_line": "#687360",
    "trim": "#f2eee2",
    "timber": "#4f3a27",
    "brick": "#8d4938",
    "brick_dark": "#693224",
    "limestone": "#d2cbba",
    "roof": "#3d4042",
    "glass": "#24333b",
    "porch_floor": "#86827a",
    "floor": "#866442",
    "plaster": "#ede8dc",
    "dark": "#1d1f21",
}

WX, WZ = 8.80, 11.20               # overall width 8.8 m, depth 11.2 m (porch takes front 2.5 m)
W, E = -WX / 2, WX / 2
N, S = -WZ / 2, WZ / 2             # N = -5.60, S = +5.60 (porch front line)
FRONT_WALL_Z = 3.10                # front living-room wall behind the 2.5 m deep porch
T = 0.24
FLOOR_Y = 0.65                     # raised bungalow floor over basement foundation
EAVES = 3.35
RIDGE_Y = 6.75                     # sweeping gable ridge at z = 0.0


def build():
    oc.reset()
    shiny = ("glass",)
    m = {role: oc.mat(role, c, rough=0.34 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_bungalow")
    b.first = m["siding"]

    # --- Red brick raised basement foundation (-0.50 .. +0.65 m) under house & front porch ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2, 0.0), (WX + 0.14, FLOOR_Y + 0.50, WZ + 0.14), m["brick"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX + 0.22, 0.08, WZ + 0.22), m["limestone"])
    # Porch concrete deck (z = +3.10 .. +5.60) & interior oak floor (z = -5.60 .. +3.10)
    b.box((0.0, FLOOR_Y + 0.015, (FRONT_WALL_Z + S) / 2), (WX - 0.08, 0.03, S - FRONT_WALL_Z), m["porch_floor"])
    b.box((0.0, FLOOR_Y + 0.015, (N + FRONT_WALL_Z) / 2), (WX - 2 * T, 0.03, FRONT_WALL_Z - N - 2 * T), m["floor"])
    # Small cellar windows along both side foundations
    for sx in (W - 0.08, E + 0.08):
        for bz in (-3.2, 0.2):
            b.box((sx, 0.34, bz), (0.04, 0.34, 0.86), m["glass"])
            b.box((sx, 0.34, bz), (0.06, 0.38, 0.04), m["trim"])

    # --- Craftsman 3-over-1 window helper ---
    def window(axis, at, out, mid, sill, head, width, panes=1):
        yc, h = (sill + head) / 2, head - sill
        face = at + out * (T / 2 + 0.01)
        if axis == "x":
            b.box((mid, yc, at), (width, h, 0.05), m["glass"])
            b.hit((mid, yc, at), (width, h, 0.12))
            b.box((mid, sill - 0.05, face + out * 0.03), (width + 0.24, 0.10, 0.10), m["trim"])
            b.box((mid, head + 0.07, face + out * 0.03), (width + 0.28, 0.14, 0.10), m["trim"])
            for sgn in (-1, 1):
                b.box((mid + sgn * (width / 2 + 0.06), yc, face + out * 0.015), (0.12, h + 0.04, 0.06), m["trim"])
            # Craftsman high meeting rail with vertical upper muntins
            rail_y = head - h * 0.32
            b.box((mid, rail_y, face - out * 0.02), (width, 0.05, 0.04), m["trim"])
            if panes == 3:
                for dx in (-width / 6, width / 6):
                    b.box((mid + dx, yc, face - out * 0.01), (0.08, h, 0.06), m["trim"])
            else:
                for dx in (-width * 0.22, width * 0.22):
                    b.box((mid + dx, (rail_y + head) / 2, face - out * 0.02), (0.035, head - rail_y, 0.04), m["trim"])
        else:
            b.box((at, yc, mid), (0.05, h, width), m["glass"])
            b.hit((at, yc, mid), (0.12, h, width))
            b.box((face + out * 0.03, sill - 0.05, mid), (0.10, 0.10, width + 0.24), m["trim"])
            b.box((face + out * 0.03, head + 0.07, mid), (0.10, 0.14, width + 0.28), m["trim"])
            for sgn in (-1, 1):
                b.box((face + out * 0.015, yc, mid + sgn * (width / 2 + 0.06)), (0.06, h + 0.04, 0.12), m["trim"])
            rail_y = head - h * 0.32
            b.box((face - out * 0.02, rail_y, mid), (0.04, 0.05, width), m["trim"])
            for dz in (-width * 0.22, width * 0.22):
                b.box((face - out * 0.02, (rail_y + head) / 2, mid + dz), (0.04, head - rail_y, 0.035), m["trim"])

    # --- Main ground-floor walls (z = -5.60 .. +3.10, y = FLOOR_Y .. EAVES) ---
    WIN_SILL, WIN_HEAD = FLOOR_Y + 0.80, FLOOR_Y + 2.20
    # Front wall behind porch (z = +3.10): triple Craftsman living window left + open front door right (x = +1.70)
    f_gaps = [(-1.55, 2.55, WIN_SILL, WIN_HEAD), (1.70, 1.12, FLOOR_Y, FLOOR_Y + 2.20)]
    b.wall("x", FRONT_WALL_Z - T / 2, W, E, EAVES, m["siding"], gaps=f_gaps, thick=T, bottom=FLOOR_Y)
    window("x", FRONT_WALL_Z - T / 2, 1, -1.55, WIN_SILL, WIN_HEAD, 2.55, panes=3)
    for sgn in (-1, 1):
        b.box((1.70 + sgn * 0.62, FLOOR_Y + 1.10, FRONT_WALL_Z + 0.02), (0.12, 2.20, 0.08), m["trim"])
    b.box((1.70, FLOOR_Y + 2.27, FRONT_WALL_Z + 0.02), (1.42, 0.14, 0.08), m["trim"])

    # Back wall (z = -5.60): open back kitchen doorway (x = +1.90, 1.05 x 2.15 m) + two rear windows
    b_gaps = [(-2.10, 1.30, WIN_SILL, WIN_HEAD), (-0.10, 1.05, WIN_SILL + 0.15, WIN_HEAD), (1.90, 1.05, FLOOR_Y, FLOOR_Y + 2.15)]
    b.wall("x", N + T / 2, W, E, EAVES, m["siding"], gaps=b_gaps, thick=T, bottom=FLOOR_Y)
    window("x", N + T / 2, -1, -2.10, WIN_SILL, WIN_HEAD, 1.30)
    window("x", N + T / 2, -1, -0.10, WIN_SILL + 0.15, WIN_HEAD, 1.05)
    for sgn in (-1, 1):
        b.box((1.90 + sgn * 0.58, FLOOR_Y + 1.075, N - 0.02), (0.10, 2.15, 0.08), m["trim"])
    b.box((1.90, FLOOR_Y + 2.21, N - 0.02), (1.28, 0.12, 0.08), m["trim"])
    # Rear concrete stoop & steps down to backyard
    b.box((1.90, FLOOR_Y / 2, N - 0.65), (1.65, FLOOR_Y, 1.25), m["porch_floor"], solid=True)
    for k in range(3):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 3.0)
        b.box((1.90, sy / 2, N - 1.40 - k * 0.30), (1.45, sy + 0.06, 0.32), m["porch_floor"], solid=True)

    # East & West side walls (z = -5.60 .. +3.10)
    e_gaps = [(-3.40, 1.12, WIN_SILL, WIN_HEAD), (-0.80, 1.25, WIN_SILL, WIN_HEAD), (1.45, 1.12, WIN_SILL, WIN_HEAD)]
    w_gaps = [(-3.40, 1.12, WIN_SILL, WIN_HEAD), (1.45, 1.12, WIN_SILL, WIN_HEAD)]   # chimney sits at z = -0.75!
    b.wall("z", E - T / 2, N + T, FRONT_WALL_Z - T, EAVES, m["siding"], gaps=e_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2, N + T, FRONT_WALL_Z - T, EAVES, m["siding"], gaps=w_gaps, thick=T, bottom=FLOOR_Y)
    for z, w, s0, s1 in e_gaps:
        window("z", E - T / 2, 1, z, s0, s1, w)
    for z, w, s0, s1 in w_gaps:
        window("z", W + T / 2, -1, z, s0, s1, w)

    # Broken horizontal clapboard lines on side & back walls
    for cy in [FLOOR_Y + 0.38 + 0.35 * k for k in range(7) if FLOOR_Y + 0.38 + 0.35 * k < EAVES - 0.18]:
        for p0, p1, y0, y1 in wall_pieces(N + 0.2, FRONT_WALL_Z - 0.2, cy - 0.01, cy + 0.01, e_gaps):
            if y1 > y0:
                b.box((E + 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(N + 0.2, FRONT_WALL_Z - 0.2, cy - 0.01, cy + 0.01, w_gaps):
            if y1 > y0:
                b.box((W - 0.008, cy, (p0 + p1) / 2), (0.012, 0.018, p1 - p0), m["siding_line"])
        for p0, p1, y0, y1 in wall_pieces(W + 0.2, E - 0.2, cy - 0.01, cy + 0.01, b_gaps):
            if y1 > y0:
                b.box(((p0 + p1) / 2, cy, N - 0.008), (p1 - p0, 0.018, 0.012), m["siding_line"])

    # --- Signature Craftsman front porch (z = +3.10 .. +5.60): brick piers + tapered wood columns ---
    # Solid brick porch knee wall (broken cleanly at front steps x = +0.75 .. +2.65)
    KNEE_TOP = FLOOR_Y + 0.85
    b.box(((-4.20 + 0.72) / 2, (FLOOR_Y + KNEE_TOP) / 2, S - 0.18), (4.92, 0.85, 0.32), m["brick"], solid=True)
    b.box(((-4.20 + 0.72) / 2, KNEE_TOP + 0.04, S - 0.18), (4.98, 0.08, 0.38), m["limestone"])
    b.box(((2.68 + 4.20) / 2, (FLOOR_Y + KNEE_TOP) / 2, S - 0.18), (1.52, 0.85, 0.32), m["brick"], solid=True)
    b.box(((2.68 + 4.20) / 2, KNEE_TOP + 0.04, S - 0.18), (1.58, 0.08, 0.38), m["limestone"])
    # Side brick porch knee walls
    for sx in (W + 0.18, E - 0.18):
        b.box((sx, (FLOOR_Y + KNEE_TOP) / 2, (FRONT_WALL_Z + S) / 2), (0.32, 0.85, S - FRONT_WALL_Z), m["brick"], solid=True)
        b.box((sx, KNEE_TOP + 0.04, (FRONT_WALL_Z + S) / 2), (0.38, 0.08, S - FRONT_WALL_Z + 0.06), m["limestone"])
    # Four brick piers topped with limestone caps + tapered Craftsman square wood columns!
    PIER_TOP = FLOOR_Y + 1.05
    BEAM_BOT = 3.12
    for px in (-4.14, -1.55, 0.72, 2.68, 4.14):
        # Skip middle-left? Keep 4 crisp columns: (-4.14, -1.55, +0.72, +4.14) — Wait: framing steps at +0.72 and +2.68
        # plus outer corners (-4.14 and +4.14) and mid-left (-1.70) looks super balanced!
        if px == -1.55:
            px = -1.70
        b.box((px, (FLOOR_Y + PIER_TOP) / 2, S - 0.22), (0.52, 1.05, 0.52), m["brick"], solid=True)
        b.box((px, PIER_TOP + 0.04, S - 0.22), (0.60, 0.08, 0.60), m["limestone"])
        # Tapered Craftsman column shaft (prism tapering cleanly from 0.36 at base to 0.24 at header)
        b.seen.prism((px, -(S - 0.22), PIER_TOP + 0.08, 0.36, 0.36), (px, -(S - 0.22), BEAM_BOT, 0.24, 0.24), m["trim"])
        b.solid.prism((px, -(S - 0.22), PIER_TOP + 0.08, 0.36, 0.36), (px, -(S - 0.22), BEAM_BOT, 0.24, 0.24), b.first)
        b.box((px, BEAM_BOT - 0.05, S - 0.22), (0.32, 0.10, 0.32), m["trim"])
    # Porch front header beam
    b.box((0.0, BEAM_BOT + 0.14, S - 0.20), (WX + 0.10, 0.28, 0.32), m["trim"], solid=True)
    # Concrete front steps aligned with front door (x = 1.70, width 1.92 m) flanked by stepped brick cheek walls
    for k in range(4):
        sy = FLOOR_Y - (k + 1) * (FLOOR_Y / 4.0)
        sz = S + 0.20 + k * 0.34
        b.box((1.70, sy / 2, sz), (1.92, sy + 0.06, 0.36), m["porch_floor"], solid=True)
    for sgn in (-1, 1):
        cx = 1.70 + sgn * 1.12
        b.box((cx, 0.36, S + 0.68), (0.34, 0.72, 1.42), m["brick"], solid=True)
        b.box((cx, 0.75, S + 0.68), (0.40, 0.07, 1.48), m["limestone"])

    # --- Sweeping main Craftsman side-gable roof (ridge along X, covers porch & main house) ---
    RISE = RIDGE_Y - EAVES
    # Recessed clapboard gable walls at W and E (z = -5.60 .. +5.60, above EAVES)
    b.gable((0.0, EAVES, 0.0), (WX, WZ), RISE, m["siding"], ridge="x", ends=m["siding"], solid=True)
    # Gable attic windows & Craftsman knee-brace gable brackets on both W and E ends!
    for gx, out in ((W - 0.02, -1), (E + 0.02, 1)):
        b.box((gx, EAVES + 1.45, 0.0), (0.06, 1.05, 1.40), m["glass"])
        b.box((gx + out * 0.03, EAVES + 1.45, 0.0), (0.04, 1.05, 0.06), m["trim"])
        b.box((gx + out * 0.03, EAVES + 0.88, 0.0), (0.08, 0.10, 1.62), m["trim"])
        b.box((gx + out * 0.03, EAVES + 2.02, 0.0), (0.08, 0.12, 1.66), m["trim"])
        # Three signature Craftsman triangular knee braces under the overhanging gable verge
        for bz, by in ((-3.4, EAVES + 1.15), (0.0, RIDGE_Y - 0.35), (3.4, EAVES + 1.15)):
            b.beam((gx, by - 0.50, bz), (gx + out * 0.55, by, bz), 0.12, 0.12, m["trim"])
            b.box((gx + out * 0.28, by, bz), (0.56, 0.12, 0.12), m["trim"])
    # Two deep overhanging roof planes (0.60 m gable overhang, 0.55 m eave overhang)
    ov_x, ov_z = 0.62, 0.55
    y_tip = EAVES - RISE * (ov_z / (WZ / 2))
    for sgn in (-1, 1):
        z_tip = sgn * (WZ / 2 + ov_z)
        pts = [(W - ov_x, 0.0), (E + ov_x, 0.0), (E + ov_x, z_tip), (W - ov_x, z_tip)] if sgn == 1 else \
              [(W - ov_x, z_tip), (E + ov_x, z_tip), (E + ov_x, 0.0), (W - ov_x, 0.0)]
        tops = [RIDGE_Y + 0.16, RIDGE_Y + 0.16, y_tip + 0.16, y_tip + 0.16] if sgn == 1 else \
               [y_tip + 0.16, y_tip + 0.16, RIDGE_Y + 0.16, RIDGE_Y + 0.16]
        b.slab(pts, y_tip, RIDGE_Y + 0.16, m["roof"], solid=True, bottom_y=[t - 0.16 for t in tops], top_y=tops)
    b.box((0.0, RIDGE_Y + 0.18, 0.0), (WX + 2 * ov_x + 0.04, 0.10, 0.22), m["dark"])

    # --- Wide front Craftsman shed dormer with triple 3-over-1 windows (+Z roof slope) ---
    DW = 4.00                      # 4.0 m wide dormer centred at x = 0.0
    DZ_FRONT, DZ_BACK = 3.15, 0.45
    D_BOT_F = EAVES + RISE * (1.0 - DZ_FRONT / (WZ / 2)) - 0.10
    D_TOP_F, D_TOP_B = 5.75, 6.38
    # Dormer front face & sloped side cheeks fitting cleanly beneath the shed dormer roof
    b.box((0.0, (D_BOT_F + D_TOP_F) / 2, DZ_FRONT - 0.12), (DW, D_TOP_F - D_BOT_F, 0.24), m["siding"], solid=True)
    for x0, x1 in ((-DW / 2, -DW / 2 + 0.24), (DW / 2 - 0.24, DW / 2)):
        b.slab(
            [(x0, DZ_BACK), (x1, DZ_BACK), (x1, DZ_FRONT), (x0, DZ_FRONT)],
            D_BOT_F, D_TOP_B, m["siding"], solid=True,
            bottom_y=[D_BOT_F, D_BOT_F, D_BOT_F, D_BOT_F],
            top_y=[D_TOP_B, D_TOP_B, D_TOP_F - 0.02, D_TOP_F - 0.02],
        )
    # Triple Craftsman dormer windows on the front face (y = 4.65 .. 5.55)
    for dx in (-1.12, 0.0, 1.12):
        b.box((dx, 5.10, DZ_FRONT + 0.01), (0.86, 0.88, 0.04), m["glass"])
        b.box((dx, 5.30, DZ_FRONT + 0.03), (0.86, 0.04, 0.03), m["trim"])
    b.box((0.0, 4.62, DZ_FRONT + 0.04), (3.42, 0.09, 0.09), m["trim"])
    b.box((0.0, 5.58, DZ_FRONT + 0.04), (3.46, 0.11, 0.09), m["trim"])
    for mx in (-1.62, -0.56, 0.56, 1.62):
        b.box((mx, 5.10, DZ_FRONT + 0.03), (0.10, 0.96, 0.06), m["trim"])
    # Overhanging shed dormer roof
    b.slab(
        [(-DW / 2 - 0.40, DZ_BACK - 0.20), (DW / 2 + 0.40, DZ_BACK - 0.20),
         (DW / 2 + 0.40, DZ_FRONT + 0.45), (-DW / 2 - 0.40, DZ_FRONT + 0.45)],
        D_TOP_F - 0.05, D_TOP_B + 0.16, m["roof"], solid=True,
        bottom_y=[D_TOP_B, D_TOP_B, D_TOP_F - 0.04, D_TOP_F - 0.04],
        top_y=[D_TOP_B + 0.16, D_TOP_B + 0.16, D_TOP_F + 0.12, D_TOP_F + 0.12],
    )

    # --- Exterior tapered west-gable brick fireplace chimney (x = -4.40, z = -0.75) ---
    b.box((W - 0.30, 1.95, -0.75), (0.64, 3.90, 1.45), m["brick"], solid=True)
    b.seen.prism((W - 0.28, 0.75, 3.90, 0.58, 1.45), (W - 0.24, 0.75, 4.90, 0.52, 0.96), m["brick"])
    b.box((W - 0.24, 6.20, -0.75), (0.58, 2.75, 0.94), m["brick"], solid=True)
    b.box((W - 0.24, 7.62, -0.75), (0.68, 0.12, 1.04), m["limestone"])

    # --- Walkable ground-floor interior: ceiling, living/dining cased archway, brick hearth ---
    b.box((0.0, EAVES - 0.08, (N + FRONT_WALL_Z) / 2), (WX - 2 * T, 0.16, FRONT_WALL_Z - N - 2 * T), m["plaster"], solid=True)
    b.wall("x", -1.40, W + T, E - T, EAVES - 0.16, m["plaster"],
           gaps=[(0.0, 2.60, FLOOR_Y, FLOOR_Y + 2.30)], thick=0.18, bottom=FLOOR_Y)
    # Interior brick fireplace hearth matching west chimney
    b.box((W + T + 0.22, FLOOR_Y + 1.25, -0.75), (0.44, 2.50, 1.50), m["brick"], solid=True)
    b.box((W + T + 0.45, FLOOR_Y + 0.50, -0.75), (0.05, 0.85, 0.86), m["dark"])
    b.box((W + T + 0.48, FLOOR_Y + 1.08, -0.75), (0.14, 0.12, 1.68), m["timber"])

    notes = (
        "Midwest kit 1920s Craftsman bungalow (8.8 x 11.2 m footprint including full-width 2.5 m "
        "recessed front porch under the sweeping side-gable roof; eaves 3.35 m, ridge 6.75 m): "
        "raised red-brick foundation (-0.50 .. +0.65 m), tapered cream Craftsman columns on brick "
        "piers with limestone coping, wide triple-window front shed dormer, exposed gable knee "
        "braces, exterior west-gable brick chimney, open walk-in front (1.12 x 2.20 m) and rear "
        "(1.05 x 2.15 m) doorways, and walkable living/dining interior with hearth. Front faces +Z; "
        "zero on ground at centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_bungalow", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_bungalow", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 3.3, 0.2)))


if __name__ == "__main__":
    build()
