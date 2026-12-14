"""Midwest Kit: red gambrel-roof barn with white X-braced sliding doors, hay hood and ridge cupolas.

Run with:  python3 art/build.py kit_gambrel_barn
Writes mods/base/models/kit_gambrel_barn.glb and art/data/kit_gambrel_barn.json.

A classic American Midwest red gambrel barn (12.0 m wide x 16.0 m long, eaves 4.60 m,
knuckle 7.70 m, ridge 9.50 m along Z) on a poured-concrete foundation skirt (-0.50 m below
grade). Features barn-red vertical board siding with crisp white corner trim, overhanging
galvanized steel gambrel roof with projecting front hay-fork hood and two louvered ridge
cupolas, open drive-through front (4.2 x 3.8 m) and rear (3.8 x 3.6 m) doorways flanked by
slid-back white X-braced barn doors on iron rails, a walk-in west personnel door (1.15 x 2.20 m),
and an upper haymow door under the hood. Inside: concrete aisle floor, timber posts, side hay
lofts at 4.10 m leaving the central drive-through aisle open to the roof, and stacked hay bales.

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (front gable faces +Z).
Zero on the ground at grade in the centre of the 12.0 x 16.0 m footprint.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "barn_red": "#8f2a22",
    "barn_dark": "#6b1d17",
    "trim": "#f3f1ea",
    "roof": "#7a8388",
    "roof_rib": "#5b6267",
    "concrete": "#84827b",
    "floor": "#7a7770",
    "timber": "#5a412a",
    "hay": "#c4a34c",
    "hay_dark": "#9e7f34",
    "glass": "#253138",
    "iron": "#222426",
}

WX, WZ = 12.0, 16.0                # 12 m wide across gambrel (X), 16 m long along ridge (Z)
W, E, N, S = -WX / 2, WX / 2, -WZ / 2, WZ / 2
T = 0.28                           # exterior timber wall thickness
EAVES = 4.60                       # side-wall eave height
KNUCKLE_X = 3.85                   # gambrel break half-width
KNUCKLE_Y = 7.70                   # gambrel break height
RIDGE_Y = 9.50                     # peak ridge height
FOUND_H = 0.55                     # concrete foundation kerb above grade


def build():
    oc.reset()
    shiny = ("glass", "roof", "iron")
    m = {role: oc.mat(role, c, rough=0.38 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_gambrel_barn")
    b.first = m["barn_red"]

    # --- Concrete foundation & drive-through floor slab (-0.50 .. 0.04 m) ---
    b.box((0.0, -0.25, 0.0), (WX + 0.16, 0.50, WZ + 0.16), m["concrete"], solid=True)
    b.box((0.0, 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])
    # Raised concrete perimeter foundation plinth along sides (broken cleanly at west personnel door)
    b.box((E, FOUND_H / 2, 0.0), (0.34, FOUND_H, WZ + 0.08), m["concrete"])
    b.box((W, FOUND_H / 2, (-WZ / 2 + (1.8 - 0.62)) / 2), (0.34, FOUND_H, (1.8 - 0.62) - (-WZ / 2) + 0.04), m["concrete"])
    b.box((W, FOUND_H / 2, ((1.8 + 0.62) + WZ / 2) / 2), (0.34, FOUND_H, WZ / 2 - (1.8 + 0.62) + 0.04), m["concrete"])

    # --- Lower walls up to EAVES (4.60 m) ---
    FD_W, FD_H = 4.20, 3.80        # front drive-in doorway (+Z)
    BD_W, BD_H = 3.80, 3.60        # back drive-through doorway (-Z)
    SD_W, SD_H = 1.15, 2.20        # west side walk-in personnel door

    b.wall("x", S - T / 2, W, E, EAVES, m["barn_red"], gaps=[(0.0, FD_W, 0.0, FD_H)], thick=T)
    b.wall("x", N + T / 2, W, E, EAVES, m["barn_red"], gaps=[(0.0, BD_W, 0.0, BD_H)], thick=T)

    # Side walls with row of 4 white-framed barn windows (west wall also has walk-in personnel door)
    win_zs = (-5.4, -1.8, 1.8, 5.4)
    east_gaps = [(z, 1.15, 1.35, 2.55) for z in win_zs]
    west_gaps = [(z, 1.15, 1.35, 2.55) for z in (-5.4, -1.8, 5.4)] + [(1.8, SD_W, 0.0, SD_H)]
    b.wall("z", E - T / 2, N + T, S - T, EAVES, m["barn_red"], gaps=east_gaps, thick=T)
    b.wall("z", W + T / 2, N + T, S - T, EAVES, m["barn_red"], gaps=west_gaps, thick=T)

    # Barn windows (white frames, 6-pane muntins, solid glass)
    def side_window(xx, out, z):
        yc, h, w = 1.95, 1.20, 1.15
        face = xx + out * (T / 2 + 0.015)
        b.box((xx, yc, z), (0.05, h, w), m["glass"])
        b.hit((xx, yc, z), (0.12, h, w))
        b.box((face, 1.32, z), (0.08, 0.08, w + 0.18), m["trim"])
        b.box((face, 2.58, z), (0.08, 0.08, w + 0.18), m["trim"])
        for sgn in (-1, 1):
            b.box((face, yc, z + sgn * (w / 2 + 0.04)), (0.06, h + 0.06, 0.08), m["trim"])
        b.box((face - out * 0.02, yc, z), (0.04, 0.04, w), m["trim"])
        for dz in (-0.20, 0.20):
            b.box((face - out * 0.02, yc, z + dz), (0.04, h, 0.04), m["trim"])

    for z in win_zs:
        side_window(E - T / 2, 1, z)
    for z in (-5.4, -1.8, 5.4):
        side_window(W + T / 2, -1, z)
    # West personnel door white casing
    for sgn in (-1, 1):
        b.box((W - 0.02, SD_H / 2, 1.8 + sgn * (SD_W / 2 + 0.05)), (0.08, SD_H, 0.10), m["trim"])
    b.box((W - 0.02, SD_H + 0.06, 1.8), (0.08, 0.12, SD_W + 0.22), m["trim"])

    # --- Gambrel gable end walls (front +Z and back -Z, above EAVES = 4.60 m) ---
    # Built cleanly as two trapezoids (EAVES -> KNUCKLE_Y, then KNUCKLE_Y -> RIDGE_Y)
    for z0, z1 in ((S - T, S), (N, N + T)):
        # Lower gambrel trapezoid: x from +-6.0 at y=4.60 to +-3.85 at y=7.70
        for z_pair in ((z0, z1),):
            # Build as prism along Y (bottom wide, top narrower)
            zc = (z0 + z1) / 2
            b.seen.prism(
                (0.0, -zc, EAVES, WX, T),
                (0.0, -zc, KNUCKLE_Y, 2 * KNUCKLE_X, T),
                m["barn_red"],
            )
            b.solid.prism(
                (0.0, -zc, EAVES, WX, T),
                (0.0, -zc, KNUCKLE_Y, 2 * KNUCKLE_X, T),
                b.first,
            )
            # Upper gambrel triangle: x from +-3.85 at y=7.70 to 0.02 at y=9.50
            b.seen.prism(
                (0.0, -zc, KNUCKLE_Y, 2 * KNUCKLE_X, T),
                (0.0, -zc, RIDGE_Y, 0.04, T),
                m["barn_red"],
            )
            b.solid.prism(
                (0.0, -zc, KNUCKLE_Y, 2 * KNUCKLE_X, T),
                (0.0, -zc, RIDGE_Y, 0.04, T),
                b.first,
            )

    # --- Vertical board-and-batten shadow ribs on side walls ---
    for z_rib in [N + 0.6 + 0.62 * k for k in range(25) if N + 0.6 + 0.62 * k < S - 0.4]:
        # Skip ribs across windows/door on sides
        if all(abs(z_rib - wz) > 0.72 for wz in win_zs):
            b.box((E + 0.008, (FOUND_H + EAVES) / 2, z_rib), (0.014, EAVES - FOUND_H, 0.028), m["barn_dark"])
            b.box((W - 0.008, (FOUND_H + EAVES) / 2, z_rib), (0.014, EAVES - FOUND_H, 0.028), m["barn_dark"])

    # Crisp white corner boards & horizontal belt trim
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx + (0.09 if sx == W else -0.09), EAVES / 2, sz + (0.02 if sz == S else -0.02)),
                  (0.20, EAVES, 0.06), m["trim"])
            b.box((sx + (0.02 if sx == E else -0.02), EAVES / 2, sz + (0.09 if sz == N else -0.09)),
                  (0.06, EAVES, 0.20), m["trim"])

    # --- Slid-back white X-braced sliding barn doors on overhead black iron rails ---
    def sliding_doors(z_face, out, dw, dh):
        # Overhead iron track & doorway jamb trim
        b.box((0.0, dh + 0.16, z_face + out * 0.10), (dw * 2.0 + 0.4, 0.10, 0.10), m["iron"])
        for sgn in (-1, 1):
            b.box((sgn * (dw / 2 + 0.07), dh / 2, z_face + out * 0.02), (0.14, dh, 0.06), m["trim"])
        b.box((0.0, dh + 0.06, z_face + out * 0.02), (dw + 0.28, 0.12, 0.06), m["trim"])
        # Two barn door leaves rolled cleanly open beside the doorway
        leaf_w = dw / 2 + 0.06
        for sgn in (-1, 1):
            lx = sgn * (dw / 2 + leaf_w / 2 + 0.08)
            dz = z_face + out * 0.08
            b.box((lx, dh / 2 + 0.02, dz), (leaf_w, dh - 0.04, 0.09), m["barn_red"], solid=True)
            # Iron hanger straps to rail
            for hx in (-leaf_w * 0.35, leaf_w * 0.35):
                b.box((lx + hx, dh + 0.05, dz + out * 0.03), (0.08, 0.26, 0.05), m["iron"])
            # Crisp white perimeter border + horizontal mid rail + X crossbucks
            tf = dz + out * 0.05
            b.box((lx, dh - 0.07, tf), (leaf_w, 0.14, 0.03), m["trim"])
            b.box((lx, 0.09, tf), (leaf_w, 0.14, 0.03), m["trim"])
            b.box((lx, dh / 2, tf), (leaf_w, 0.13, 0.03), m["trim"])
            for ex in (-1, 1):
                b.box((lx + ex * (leaf_w / 2 - 0.07), dh / 2 + 0.02, tf), (0.14, dh - 0.04, 0.03), m["trim"])
            # Upper and lower white X diagonals
            for y0, y1 in ((0.16, dh / 2 - 0.06), (dh / 2 + 0.06, dh - 0.14)):
                x0, x1 = lx - leaf_w / 2 + 0.14, lx + leaf_w / 2 - 0.14
                b.beam((x0, y0, tf), (x1, y1, tf), 0.11, 0.03, m["trim"])
                b.beam((x0, y1, tf), (x1, y0, tf), 0.11, 0.03, m["trim"])

    sliding_doors(S, 1, FD_W, FD_H)
    sliding_doors(N, -1, BD_W, BD_H)

    # --- Upper haymow doors (both gable ends, framed in white with X-bracing) ---
    for z_face, out in ((S, 1), (N, -1)):
        hy, hw, hh = 5.95, 2.20, 2.30
        tf = z_face + out * 0.05
        b.box((0.0, hy, z_face + out * 0.03), (hw, hh, 0.08), m["barn_dark"])
        b.box((0.0, hy + hh / 2 + 0.06, tf), (hw + 0.24, 0.12, 0.05), m["trim"])
        b.box((0.0, hy - hh / 2 - 0.06, tf), (hw + 0.24, 0.12, 0.05), m["trim"])
        for ex in (-1, 1):
            b.box((ex * (hw / 2 + 0.06), hy, tf), (0.12, hh + 0.12, 0.05), m["trim"])
        b.box((0.0, hy, tf), (0.08, hh, 0.05), m["trim"])
        for ex in (-1, 1):
            cx = ex * (hw / 4)
            x0, x1 = cx - hw / 4 + 0.08, cx + hw / 4 - 0.08
            y0, y1 = hy - hh / 2 + 0.10, hy + hh / 2 - 0.10
            b.beam((x0, y0, tf + out * 0.01), (x1, y1, tf + out * 0.01), 0.10, 0.03, m["trim"])
            b.beam((x0, y1, tf + out * 0.01), (x1, y0, tf + out * 0.01), 0.10, 0.03, m["trim"])

    # --- Four-slope overhanging galvanized gambrel roof (ridge along Z) ---
    ov_z = 0.55                    # front/back gable roof overhang
    ov_eave = 0.45                 # outward lower eave overhang
    slope_lo = (KNUCKLE_Y - EAVES) / (WX / 2 - KNUCKLE_X)
    x_eave_tip = WX / 2 + ov_eave
    y_eave_tip = EAVES - slope_lo * ov_eave
    TH = 0.18                      # roof thickness

    for sgn in (-1, 1):
        # Lower steep roof plane: x from sgn*KNUCKLE_X to sgn*x_eave_tip
        x_hi, x_lo = sgn * KNUCKLE_X, sgn * x_eave_tip
        if sgn == 1:
            lo_pts = [(x_hi, N - ov_z), (x_lo, N - ov_z), (x_lo, S + ov_z), (x_hi, S + ov_z)]
            lo_top = [KNUCKLE_Y + TH, y_eave_tip + TH, y_eave_tip + TH, KNUCKLE_Y + TH]
        else:
            lo_pts = [(x_lo, N - ov_z), (x_hi, N - ov_z), (x_hi, S + ov_z), (x_lo, S + ov_z)]
            lo_top = [y_eave_tip + TH, KNUCKLE_Y + TH, KNUCKLE_Y + TH, y_eave_tip + TH]
        b.slab(lo_pts, y_eave_tip, KNUCKLE_Y + TH, m["roof"], solid=True,
               bottom_y=[t - TH for t in lo_top], top_y=lo_top)

        # Upper gentle roof plane: x from 0.0 to sgn*KNUCKLE_X
        if sgn == 1:
            hi_pts = [(0.0, N - ov_z), (x_hi, N - ov_z), (x_hi, S + ov_z), (0.0, S + ov_z)]
            hi_top = [RIDGE_Y + TH, KNUCKLE_Y + TH, KNUCKLE_Y + TH, RIDGE_Y + TH]
        else:
            hi_pts = [(x_hi, N - ov_z), (0.0, N - ov_z), (0.0, S + ov_z), (x_hi, S + ov_z)]
            hi_top = [KNUCKLE_Y + TH, RIDGE_Y + TH, RIDGE_Y + TH, KNUCKLE_Y + TH]
        b.slab(hi_pts, KNUCKLE_Y, RIDGE_Y + TH, m["roof"], solid=True,
               bottom_y=[t - TH for t in hi_top], top_y=hi_top)

        # Crisp white gable bargeboards tracing the gambrel silhouette on both ends
        for z_end in (S + ov_z, N - ov_z):
            b.beam((0.0, RIDGE_Y + 0.08, z_end), (sgn * KNUCKLE_X, KNUCKLE_Y + 0.08, z_end), 0.08, 0.22, m["trim"])
            b.beam((sgn * KNUCKLE_X, KNUCKLE_Y + 0.08, z_end), (sgn * x_eave_tip, y_eave_tip + 0.08, z_end), 0.08, 0.22, m["trim"])

    # Metal ridge cap & standing roof ribs every 1.6 m along Z
    b.box((0.0, RIDGE_Y + TH + 0.05, 0.0), (0.28, 0.14, WZ + 2 * ov_z + 0.04), m["roof_rib"])
    for zr in [N - 0.2 + 1.64 * k for k in range(11)]:
        for sgn in (-1, 1):
            b.beam((0.0, RIDGE_Y + TH + 0.02, zr), (sgn * KNUCKLE_X, KNUCKLE_Y + TH + 0.02, zr), 0.04, 0.04, m["roof_rib"])
            b.beam((sgn * KNUCKLE_X, KNUCKLE_Y + TH + 0.02, zr), (sgn * x_eave_tip, y_eave_tip + TH + 0.02, zr), 0.04, 0.04, m["roof_rib"])

    # --- Projecting front hay-fork hood (+Z ridge apex, extending 1.15 m past overhang) ---
    hood_z0 = S + ov_z - 0.10
    hood_z1 = S + ov_z + 1.15
    for sgn in (-1, 1):
        hx = sgn * 1.45
        hy = RIDGE_Y - 0.68
        pts = [(0.0, hood_z0), (hx, hood_z0), (hx, hood_z1), (0.0, hood_z1)] if sgn == 1 else \
              [(hx, hood_z0), (0.0, hood_z0), (0.0, hood_z1), (hx, hood_z1)]
        tops = [RIDGE_Y + TH, hy + TH, hy + TH, RIDGE_Y + TH] if sgn == 1 else \
               [hy + TH, RIDGE_Y + TH, RIDGE_Y + TH, hy + TH]
        b.slab(pts, hy, RIDGE_Y + TH, m["roof"], solid=False, bottom_y=[t - TH for t in tops], top_y=tops)
    # Iron hay-track I-beam poking out under the hood
    b.box((0.0, RIDGE_Y - 0.35, S + ov_z + 0.45), (0.10, 0.16, 1.35), m["iron"])

    # --- Two classic louvered square ridge cupolas (z = -3.4 and +3.4) ---
    for cz in (-3.4, 3.4):
        base_y = RIDGE_Y - 0.10
        # White square base & louvered mid-section
        b.box((0.0, base_y + 0.45, cz), (1.28, 0.90, 1.28), m["trim"])
        b.box((0.0, base_y + 1.15, cz), (1.12, 0.72, 1.12), m["trim"])
        for side_x in (-0.57, 0.57):
            b.box((side_x, base_y + 1.15, cz), (0.04, 0.52, 0.78), m["iron"])
        for side_z in (-0.57, 0.57):
            b.box((0.0, base_y + 1.15, cz + side_z), (0.78, 0.52, 0.04), m["iron"])
        # Pyramid galvanized cap + weathervane finial
        b.seen.prism((0.0, -cz, base_y + 1.50, 1.48, 1.48), (0.0, -cz, base_y + 2.18, 0.06, 0.06), m["roof"])
        b.box((0.0, base_y + 2.48, cz), (0.05, 0.60, 0.05), m["iron"])
        b.box((0.0, base_y + 2.66, cz), (0.04, 0.08, 0.72), m["iron"])

    # --- Walkable interior: timber aisle posts, side hay lofts at 4.10 m, stacked hay bales ---
    LOFT_Y = 4.10
    for sgn in (-1, 1):
        px = sgn * 2.45
        for pz in (-5.6, -1.9, 1.9, 5.6):
            b.box((px, LOFT_Y / 2, pz), (0.24, LOFT_Y, 0.24), m["timber"], solid=True)
        # Side hay loft deck (leaves central 4.6 m drive-through aisle open to the roof!)
        lx0, lx1 = (2.45, E - T) if sgn == 1 else (W + T, -2.45)
        b.box(((lx0 + lx1) / 2, LOFT_Y, 0.0), (lx1 - lx0, 0.20, WZ - 2 * T), m["timber"], solid=True)
        # Hay stacked inboard on the upper side lofts (strictly clear of the sloping gambrel roof)
        hx_in, hx_out = (2.65, 4.55) if sgn == 1 else (-4.55, -2.65)
        b.box(((hx_in + hx_out) / 2, LOFT_Y + 0.68, -1.8), (abs(hx_out - hx_in), 1.16, 8.8), m["hay"])
    # Solid ground-floor hay bale stack tucked in the east bay (clear of central drive-through aisle)
    b.box((4.10, 1.05, -2.6), (2.70, 2.10, 6.20), m["hay"], solid=True)
    for k in range(3):
        b.box((4.10, 0.35 + k * 0.70, 0.52), (2.72, 0.04, 0.03), m["hay_dark"])

    notes = (
        "Midwest kit red gambrel barn (12.0 x 16.0 m footprint, eaves 4.60 m, knuckle 7.70 m, "
        "ridge 9.50 m along Z, two ridge cupolas, projecting front hay-fork hood). Open drive-through "
        "front (4.2 x 3.8 m) and rear (3.8 x 3.6 m) doorways with slid-back white X-braced doors on "
        "iron rails, plus a walk-in west personnel door (1.15 x 2.20 m). Inside: concrete drive aisle, "
        "timber posts, side lofts at 4.10 m, stacked hay. Front faces +Z; zero on ground at centre. "
        "Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_gambrel_barn", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_gambrel_barn", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0, 4.8, 0.0)))


if __name__ == "__main__":
    build()
