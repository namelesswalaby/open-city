"""Midwest Kit: 1.5-Storey Cape Cod House (`kit_cape_cod`, 9.00 x 8.00 m footprint, steep gable roof
with two front dormers, central front door, walkable ground floor). Game-painted by role colour
(`siding`, `siding_line`, `roof`, `trim`, `door`) matching `kit_bungalow` and `kit_gable_cottage`.

Run with:  python3 art/build.py kit_cape_cod
Writes mods/base/models/kit_cape_cod.glb and art/data/kit_cape_cod.json.

Built to stand on gravel, grass, or suburban lots at any angle (concrete foundation extends to
-0.45 m; zero on ground at house middle; front door and twin dormers face +Z). Solid collider:
`solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Game-painted kit house roles
    "siding": "#e6e1d3",
    "siding_line": "#cbc4b2",
    "roof": "#3d4248",
    "trim": "#f6f5ef",
    "door": "#324f69",
    # Fixed-colour materials
    "concrete": "#96948c",
    "concrete_dark": "#76746c",
    "brick": "#8d4736",
    "glass": "#253640",
    "shutter": "#2a3b34",
    "floor": "#886643",
    "plaster": "#ede8dc",
    "lamp_warm": "#f5e3ba",
}

WX, WZ = 9.00, 8.00
W, E = -WX / 2.0, WX / 2.0     # -4.50 .. +4.50
N, S = -WZ / 2.0, WZ / 2.0     # -4.00 .. +4.00
T = 0.24
FLOOR_Y = 0.48
EAVES_Y = 3.25
RIDGE_Y = 7.05                  # Steep ~43 deg Cape Cod roof (rise 3.80 m over 4.00 m run)


def _window_x(b, m, x, z_wall, sgn, y0, y1, w=1.08, shutters=True):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    face = z_wall + sgn * (T / 2.0 + 0.01)
    b.box((x, yc, z_wall), (w, h, 0.05), m["glass"])
    b.hit((x, yc, z_wall), (w, h, 0.14))
    b.box((x, y0 - 0.045, face + sgn * 0.03), (w + 0.22, 0.08, 0.09), m["trim"])
    b.box((x, y1 + 0.055, face + sgn * 0.025), (w + 0.24, 0.10, 0.08), m["trim"])
    for sx in (-1, 1):
        b.box((x + sx * (w / 2.0 + 0.045), yc, face + sgn * 0.015), (0.09, h + 0.04, 0.05), m["trim"])
        if shutters:
            b.box((x + sx * (w / 2.0 + 0.27), yc, face + sgn * 0.015), (0.34, h + 0.02, 0.04), m["shutter"])
    b.box((x, yc, face - sgn * 0.015), (w, 0.04, 0.04), m["trim"])
    b.box((x, yc, face - sgn * 0.015), (0.035, h, 0.04), m["trim"])


def _window_z(b, m, z, x_wall, sgn, y0, y1, w=0.96):
    yc, h = (y0 + y1) / 2.0, y1 - y0
    face = x_wall + sgn * (T / 2.0 + 0.01)
    b.box((x_wall, yc, z), (0.05, h, w), m["glass"])
    b.hit((x_wall, yc, z), (0.14, h, w))
    b.box((face + sgn * 0.03, y0 - 0.045, z), (0.09, 0.08, w + 0.20), m["trim"])
    b.box((face + sgn * 0.025, y1 + 0.055, z), (0.08, 0.10, w + 0.22), m["trim"])
    for sz in (-1, 1):
        b.box((face + sgn * 0.015, yc, z + sz * (w / 2.0 + 0.045)), (0.05, h + 0.04, 0.09), m["trim"])
    b.box((face - sgn * 0.015, yc, z), (0.04, 0.04, w), m["trim"])


def _front_dormer(b, m, dx):
    """Symmetrical Cape Cod gabled front dormer projecting from the steep +Z roof slope."""
    dw = 1.48
    # Roof slope at z = +2.50 is y = RIDGE_Y - (2.50 / 4.00) * 3.80 = 4.675 m
    # Dormer cheeks sit cleanly into the main roof from z = +0.70 to +2.85, eave at y = 5.42, ridge at 6.18
    dz_front = 2.85
    dz_back = 0.70
    dd = dz_front - dz_back
    dz_mid = (dz_front + dz_back) / 2.0
    # Dormer body recessed cleanly into roof slope
    b.box((dx, 4.78, dz_mid), (dw, 1.32, dd), m["siding"], solid=True)
    # Front dormer window (0.86 x 1.06 m)
    b.box((dx, 4.78, dz_front + 0.01), (0.86, 1.06, 0.05), m["glass"])
    b.box((dx, 4.22, dz_front + 0.04), (1.04, 0.07, 0.09), m["trim"])
    b.box((dx, 5.34, dz_front + 0.03), (1.06, 0.08, 0.07), m["trim"])
    for sx in (-1, 1):
        b.box((dx + sx * 0.47, 4.78, dz_front + 0.025), (0.08, 1.08, 0.05), m["trim"])
    b.box((dx, 4.78, dz_front + 0.02), (0.86, 0.035, 0.04), m["trim"])
    b.box((dx, 4.78, dz_front + 0.02), (0.035, 1.06, 0.04), m["trim"])
    # Dormer gable triangle & pitched roof slopes
    for k in range(5):
        f0 = k / 5.0
        y = 5.44 + f0 * 0.72
        w = max(0.18, dw * (1.0 - f0))
        b.box((dx, y, dz_mid), (w, 0.16, dd), m["siding"])
    # Two pitched dormer roof planes overhanging front + sides
    for sx in (-1, 1):
        b.beam((dx, 6.22, dz_mid + 0.12), (dx + sx * (dw / 2.0 + 0.16), 5.36, dz_mid + 0.12),
               dd + 0.34, 0.12, m["roof"], solid=True)
        b.beam((dx, 6.16, dz_front + 0.24), (dx + sx * (dw / 2.0 + 0.14), 5.33, dz_front + 0.24),
               0.07, 0.09, m["trim"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("glass", "lamp_warm") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_cape_cod")
    b.first = m["siding"]

    # --- 1. Concrete Foundation (-0.45..+0.48 m) & Walkable Oak Interior Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX + 0.12, FLOOR_Y + 0.45, WZ + 0.12), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y - 0.02, 0.0), (WX + 0.18, 0.06, WZ + 0.18), m["concrete_dark"])
    b.box((0.0, FLOOR_Y + 0.015, 0.0), (WX - 2 * T, 0.03, WZ - 2 * T), m["floor"])

    # --- 2. Ground-Floor Exterior Walls (open front door at x = 0, z = +4.00; open back door at x = +1.8, z = -4.00) ---
    # South front wall (+Z = +4.00)
    b.wall("x", S - T / 2.0, W, E, EAVES_Y, m["siding"],
           gaps=[(0.0, 1.08, FLOOR_Y, FLOOR_Y + 2.15),
                 (-2.65, 1.08, FLOOR_Y + 0.82, FLOOR_Y + 2.18),
                 (2.65, 1.08, FLOOR_Y + 0.82, FLOOR_Y + 2.18)],
           thick=T, bottom=FLOOR_Y)
    # North rear wall (-Z = -4.00)
    b.wall("x", N + T / 2.0, W, E, EAVES_Y, m["siding"],
           gaps=[(1.80, 1.00, FLOOR_Y, FLOOR_Y + 2.10),
                 (-2.20, 1.08, FLOOR_Y + 0.82, FLOOR_Y + 2.18),
                 (-0.20, 1.08, FLOOR_Y + 0.96, FLOOR_Y + 2.10)],
           thick=T, bottom=FLOOR_Y)
    # West (-X) and East (+X) side walls
    b.wall("z", W + T / 2.0, N + T, S - T, EAVES_Y, m["siding"],
           gaps=[(-1.60, 0.96, FLOOR_Y + 0.85, FLOOR_Y + 2.12),
                 (1.60, 0.96, FLOOR_Y + 0.85, FLOOR_Y + 2.12)],
           thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, EAVES_Y, m["siding"],
           gaps=[(-1.60, 0.96, FLOOR_Y + 0.85, FLOOR_Y + 2.12),
                 (1.60, 0.96, FLOOR_Y + 0.85, FLOOR_Y + 2.12)],
           thick=T, bottom=FLOOR_Y)

    # Interior ceiling slab + subtle oak room divider (open doorway between front hall and back kitchen)
    b.box((0.0, EAVES_Y - 0.10, 0.0), (WX - 2 * T, 0.20, WZ - 2 * T), m["plaster"], solid=True)
    b.wall("x", -0.35, W + T, E - T, EAVES_Y - 0.20, m["plaster"],
           gaps=[(0.0, 1.60, FLOOR_Y, FLOOR_Y + 2.25)], thick=0.14, bottom=FLOOR_Y)

    # Corner trim boards & horizontal clapboard shadow bands (`siding_line`, split cleanly around doors/windows!)
    for sx in (W, E):
        for sz in (N, S):
            b.box((sx, (FLOOR_Y + EAVES_Y) / 2.0, sz), (0.14, EAVES_Y - FLOOR_Y, 0.14), m["trim"])
    for ly in (0.95, 1.45, 1.95, 2.45, 2.95):
        # South front wall: split cleanly around central front doorway (x = -0.70..+0.70) & front windows!
        if ly > FLOOR_Y + 2.25:
            b.box((0.0, ly, S + 0.015), (WX - 0.14, 0.035, 0.025), m["siding_line"])
        else:
            for x0, x1 in ((W + 0.08, -3.55), (-1.75, -0.72), (0.72, 1.75), (3.55, E - 0.08)):
                b.box(((x0 + x1) / 2.0, ly, S + 0.015), (x1 - x0, 0.035, 0.025), m["siding_line"])
        # North rear wall: split around back door (+1.80) and rear windows
        if ly > FLOOR_Y + 2.25:
            b.box((0.0, ly, N - 0.015), (WX - 0.14, 0.035, 0.025), m["siding_line"])
        else:
            for x0, x1 in ((W + 0.08, -2.90), (-1.50, -0.90), (0.50, 1.22), (2.38, E - 0.08)):
                b.box(((x0 + x1) / 2.0, ly, N - 0.015), (x1 - x0, 0.035, 0.025), m["siding_line"])
        # West & East side walls: split around side windows (-1.60, +1.60)
        if ly > FLOOR_Y + 2.20 or ly < FLOOR_Y + 0.78:
            b.box((W - 0.015, ly, 0.0), (0.025, 0.035, WZ - 0.14), m["siding_line"])
            b.box((E + 0.015, ly, 0.0), (0.025, 0.035, WZ - 0.14), m["siding_line"])
        else:
            for z0, z1 in ((N + 0.08, -2.20), (-1.00, 1.00), (2.20, S - 0.08)):
                b.box((W - 0.015, ly, (z0 + z1) / 2.0), (0.025, 0.035, z1 - z0), m["siding_line"])
                b.box((E + 0.015, ly, (z0 + z1) / 2.0), (0.025, 0.035, z1 - z0), m["siding_line"])

    # --- 3. Windows & Swung-In Front/Back Doors ---
    _window_x(b, m, -2.65, S - T / 2.0, 1, FLOOR_Y + 0.82, FLOOR_Y + 2.18, w=1.08, shutters=True)
    _window_x(b, m, 2.65, S - T / 2.0, 1, FLOOR_Y + 0.82, FLOOR_Y + 2.18, w=1.08, shutters=True)
    _window_x(b, m, -2.20, N + T / 2.0, -1, FLOOR_Y + 0.82, FLOOR_Y + 2.18, w=1.08, shutters=False)
    _window_x(b, m, -0.20, N + T / 2.0, -1, FLOOR_Y + 0.96, FLOOR_Y + 2.10, w=1.08, shutters=False)
    for sz in (-1.60, 1.60):
        _window_z(b, m, sz, W + T / 2.0, -1, FLOOR_Y + 0.85, FLOOR_Y + 2.12)
        _window_z(b, m, sz, E - T / 2.0, 1, FLOOR_Y + 0.85, FLOOR_Y + 2.12)

    # Colonial front doorway surround at (0.0, +4.00) + swung-in painted `door` + concrete stoop & 3 steps
    for sx in (-0.64, 0.64):
        b.box((sx, FLOOR_Y + 1.10, S + 0.05), (0.16, 2.22, 0.10), m["trim"])
    b.box((0.0, FLOOR_Y + 2.28, S + 0.07), (1.56, 0.18, 0.14), m["trim"])
    b.box((0.0, FLOOR_Y + 2.42, S + 0.09), (1.72, 0.10, 0.18), m["trim"])
    b.box((-0.49, FLOOR_Y + 1.07, S - T - 0.46), (0.06, 2.12, 0.92), m["door"])
    b.box((0.76, FLOOR_Y + 1.85, S + 0.10), (0.12, 0.20, 0.12), m["lamp_warm"])
    # Walkable front stoop + 2 lower steps (z = +4.00..+5.30)
    b.box((0.0, FLOOR_Y / 2.0, S + 0.45), (1.70, FLOOR_Y, 0.90), m["concrete"], solid=True)
    b.box((0.0, 0.16, S + 1.08), (1.54, 0.32, 0.36), m["concrete"], solid=True)
    b.box((0.0, 0.08, S + 1.40), (1.54, 0.16, 0.30), m["concrete"], solid=True)

    # Rear walk-in back door at (+1.80, -4.00) + swung-in door + steps
    b.box((1.34, FLOOR_Y + 1.05, N + T + 0.44), (0.06, 2.08, 0.88), m["door"])
    b.box((1.80, FLOOR_Y / 2.0, N - 0.38), (1.40, FLOOR_Y, 0.76), m["concrete"], solid=True)
    b.box((1.80, 0.12, N - 0.92), (1.30, 0.24, 0.32), m["concrete"], solid=True)

    # --- 4. Steep Side-Gable Roof (Eaves 3.25 m -> Ridge 7.05 m along X) + Flush Triangular Gable Ends ---
    gable_tri = [(-WZ / 2.0, EAVES_Y), (WZ / 2.0, EAVES_Y), (0.0, RIDGE_Y)]
    b.seen.plate(W, gable_tri, T, m["siding"], side=-1)
    b.seen.plate(E, gable_tri, T, m["siding"], side=1)
    b.solid.plate(W, gable_tri, T, m["siding"], side=-1)
    b.solid.plate(E, gable_tri, T, m["siding"], side=1)
    # Upper attic gable windows on West & East ends
    _window_z(b, m, 0.0, W + T / 2.0, -1, 4.15, 5.25, w=0.88)
    _window_z(b, m, 0.0, E - T / 2.0, 1, 4.15, 5.25, w=0.88)

    # Main roof planes (South +Z slope & North -Z slope, 0.34 m gable overhang, 0.30 m eave overhang)
    roof_w = WX + 0.68
    for sz in (-1, 1):
        b.beam((0.0, RIDGE_Y + 0.06, 0.0), (0.0, EAVES_Y - 0.22, sz * (WZ / 2.0 + 0.30)),
               roof_w, 0.20, m["roof"], solid=True)
        # Eave fascia trim
        b.box((0.0, EAVES_Y - 0.16, sz * (WZ / 2.0 + 0.32)), (roof_w + 0.04, 0.16, 0.08), m["trim"])
    b.box((0.0, RIDGE_Y + 0.14, 0.0), (roof_w + 0.04, 0.12, 0.16), m["roof"])

    # --- 5. Two Symmetrical Gabled Front Dormers (x = -2.25 and +2.25) ---
    _front_dormer(b, m, -2.25)
    _front_dormer(b, m, 2.25)

    # --- 6. Exterior Brick Fireplace Chimney on West End (x = -4.78) ---
    b.box((W - 0.30, 3.85, 0.0), (0.64, 8.15, 1.24), m["brick"], solid=True)
    b.box((W - 0.30, 7.98, 0.0), (0.76, 0.14, 1.36), m["concrete"])

    notes = (
        "Midwest Kit: 1.5-Storey Cape Cod House (`kit_cape_cod`, 9.00 x 8.00 m main shell, overall "
        "9.72 x 9.55 x 8.05 m with west brick chimney & front steps, zero on ground at middle, front "
        "facing +Z). Steep side-gable roof (eaves 3.25 m, ridge 7.05 m) with two symmetrical gabled "
        "front dormers, central open walk-in front doorway (1.08 x 2.15 m) with colonial trim surround "
        "and concrete steps, walkable oak ground floor, and rear doorway. Game-painted roles: `siding`, "
        "`siding_line`, `roof`, `trim`, `door`. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_cape_cod", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_cape_cod", record["size_m"], shots=(("front", 35, 22), ("back", 215, 22)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
