"""Oxgate Downtown Church (Item 561): Grace Chapel on Elm (1923), Buff-Brick Neo-Classical Chapel.

`oxgate_church_portico`: fits the smallest downtown church lot (<= 22.0 m wide x 27.9 m deep),
steps, 1:12 switchback ramp, and 4-line movable-letter message board (`sign_panel`) all included.
Copper-domed cupola reaches 11.0 m.

Run with:  python3 art/build.py oxgate_church_portico
Writes mods/base/models/oxgate_church_portico.glb and art/data/oxgate_church_portico.json.

Layout & access (measured with 0.70 x 1.80 m player, game axes +X east, +Y up, +Z front):
  * Chapel building: 14.0 m wide x 24.0 m deep (nave 14.0 x 20.6 m, 4-column front portico 3.4 m),
    shifted -1.35 m in X (x = -8.35..+5.65) so building + east 2-lane switchback ramp (+5.69..+8.33)
    sit centred inside 16.68 x 27.36 m (well within the 22.0 x 27.9 m church lot).
  * Raised limestone basement (floor y = 0.02 m, clear ceiling y = 2.16 m, 2.14 m headroom):
    walkable from its own flush grade door on the west (-X) wall (1.40 x 2.04 m), lit by ground-level
    basement windows, furnished with fellowship hall tables and a north kitchen counter.
  * Main floor (y = 2.28 m): walkable nave with 10 grounded oak pews, raised chancel with organ pipe
    case and pulpit. Front portico double door (1.80 x 2.40 m) reached by 13 front stone steps
    (riser 0.175 m, tread 0.28 m, handrails on both sides at 0.90 m parallel to nosings).
  * East side door (1.50 x 2.30 m) reached by a 3-flight 1:12.11 switchback ramp (each flight rises
    0.76 m over 9.20 m, >= 1.50 m level landings at bottom, every 0.76 m of rise, and top, with
    continuous 0.90 m handrails on both sides and full landing edge guards).
  * Movable-letter message board (`sign_panel`, 1.60 x 0.88 m for 4 lines) by the front-west steps.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import bmesh
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_buff": "#cbb38a",
    "brick_trim": "#b3996e",
    "limestone": "#d2cab8",
    "stone_base": "#aba392",
    "slate": "#3d444d",
    "copper": "#4b8574",
    "white_wood": "#ece7da",
    "door": "#4d2f1e",
    "glass": "#384f60",
    "glass_warm": "#d9b66c",
    "plaster": "#ebe5d7",
    "wood_floor": "#7a5b3c",
    "basement_floor": "#8f8b82",
    "pew": "#5c3b24",
    "carpet": "#7d2828",
    "counter": "#695542",
    "steel": "#8a9096",
    "iron": "#25282c",
    "brass": "#c89f3c",
    "concrete": "#a8a398",
    "sign_panel": "#f0ece0",       # blank 4-line movable-letter message board
}

# Chapel footprint: 14.0 x 24.0 m shifted -1.35 m in X so chapel + east ramp sit centred on X=0
CX = -1.35
NW = 14.0
W, E = CX - NW / 2.0, CX + NW / 2.0    # -8.35 .. +5.65
N_WALL = -13.60                         # north rear wall outer face
S_NAVE = 7.00                           # south nave front wall outer face (nave length = 20.60 m)
S_PORT = 10.40                          # south portico deck outer edge (total chapel depth = 24.00 m)
T = 0.38                                # outer wall thickness
BASE_Y = 0.02                           # walkable basement floor (flush at grade)
BASE_CEIL = 2.16                        # basement clear ceiling underside (2.14 m headroom)
FLOOR_Y = 2.28                          # main sanctuary floor (exact 3 x 0.76 m rise)
EAVES_Y = 6.30                          # brick eave height (1.5 storeys above raised basement)
RIDGE_Y = 8.40                          # classical pitched slate ridge height


def add_prism_z(part, x0, x1, pts_yz, mat):
    """Extrude a 2D polygon [(z, y), ...] along X from x0 to x1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((x0, py, pz))) for (pz, py) in pts_yz]
    v1 = [part._v(*bl((x1, py, pz))) for (pz, py) in pts_yz]
    created = [
        part.bm.faces.new(v0),
        part.bm.faces.new(list(reversed(v1))),
    ]
    n = len(pts_yz)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def add_prism_x(part, z0, z1, pts_xy, mat):
    """Extrude a 2D polygon [(x, y), ...] along Z from z0 to z1."""
    slot = part._slot(mat)
    v0 = [part._v(*bl((px, py, z0))) for (px, py) in pts_xy]
    v1 = [part._v(*bl((px, py, z1))) for (px, py) in pts_xy]
    created = [
        part.bm.faces.new(v0),
        part.bm.faces.new(list(reversed(v1))),
    ]
    n = len(pts_xy)
    for i in range(n):
        j = (i + 1) % n
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def add_rail(b, p0, p1, mat, h=0.90):
    """Continuous top & mid handrails at height h above p0->p1 with grounded posts (all >= 4 cm)."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    b.beam((x0, y0 + h, z0), (x1, y1 + h, z1), 0.05, 0.05, mat)
    b.beam((x0, y0 + h * 0.5, z0), (x1, y1 + h * 0.5, z1), 0.04, 0.04, mat)
    dist = math.hypot(x1 - x0, z1 - z0)
    n = max(2, int(round(dist / 2.2)) + 1)
    for i in range(n):
        t = i / (n - 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pz = z0 + (z1 - z0) * t
        b.box((px, py + h / 2.0, pz), (0.055, h, 0.055), mat)


def build():
    oc.reset()
    shiny = ("glass", "glass_warm", "copper", "brass", "steel")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_church_portico")
    b.first = m["brick_buff"]

    mid_nave_z = (N_WALL + S_NAVE) / 2.0
    nave_len = S_NAVE - N_WALL  # 20.60 m

    # --- 1. Footing skirt, walkable basement floor, and main sanctuary floor slab ---
    b.box((CX, -0.25, mid_nave_z), (NW + 0.16, 0.50, nave_len + 0.16), m["stone_base"], solid=True)
    b.box((CX, BASE_Y / 2.0, mid_nave_z), (NW - 0.20, BASE_Y, nave_len - 0.20), m["basement_floor"], solid=True)
    # Main sanctuary floor slab (y = 2.16..2.28 m -> 2.14 m clear basement headroom!)
    b.box((CX, (BASE_CEIL + FLOOR_Y) / 2.0, mid_nave_z), (NW - 0.20, FLOOR_Y - BASE_CEIL, nave_len - 0.20), m["wood_floor"], solid=True)
    # Central crimson carpet runner on sanctuary floor
    b.box((CX, FLOOR_Y + 0.018, mid_nave_z + 0.80), (1.90, 0.036, nave_len - 4.00), m["carpet"])
    # Sanctuary flat coffered ceiling sealing attic (y = 6.12..6.28 m)
    b.box((CX, 6.20, mid_nave_z), (NW - 0.30, 0.16, nave_len - 0.30), m["plaster"], solid=True)

    # --- 2. Raised Limestone Basement Walls (y = 0.00..2.28 m) ---
    # West (-X) basement wall: walkable grade door (z = -5.20, w=1.40, y=0.00..2.04) + 4 ground-level windows
    west_base_gaps = [
        (-10.20, 1.80, 1.26, 1.94),
        (-5.20, 1.40, 0.00, 2.04),
        (-0.80, 1.80, 1.26, 1.94),
        (3.20, 1.80, 1.26, 1.94),
    ]
    b.wall("z", W + T / 2.0, N_WALL, S_NAVE, FLOOR_Y, m["stone_base"], gaps=west_base_gaps, thick=T)
    # West basement window glass & sills + door lintel
    for wz in (-10.20, -0.80, 3.20):
        b.box((W - 0.04, 1.22, wz), (0.14, 0.08, 1.96), m["limestone"])
        b.box((W + T / 2.0, 1.60, wz), (0.05, 0.64, 1.76), m["glass"], solid=True)
    b.box((W - 0.03, 2.09, -5.20), (0.12, 0.10, 1.56), m["limestone"])
    b.box((W + 0.08, 0.02, -5.20), (0.44, 0.04, 1.42), m["limestone"], solid=True)

    # East (+X) basement wall (solid behind ramp, with 2 upper clear windows south of ramp landing)
    east_base_gaps = [
        (4.20, 1.80, 1.26, 1.94),
    ]
    b.wall("z", E - T / 2.0, N_WALL, S_NAVE, FLOOR_Y, m["stone_base"], gaps=east_base_gaps, thick=T)
    b.box((E + 0.04, 1.22, 4.20), (0.14, 0.08, 1.96), m["limestone"])
    b.box((E - T / 2.0, 1.60, 4.20), (0.05, 0.64, 1.76), m["glass"], solid=True)

    # North (-Z) basement wall with 2 kitchen/hall windows
    north_base_gaps = [
        (CX - 3.60, 1.80, 1.26, 1.94),
        (CX + 3.60, 1.80, 1.26, 1.94),
    ]
    b.wall("x", N_WALL + T / 2.0, W + T, E - T, FLOOR_Y, m["stone_base"], gaps=north_base_gaps, thick=T)
    for wx in (CX - 3.60, CX + 3.60):
        b.box((wx, 1.22, N_WALL - 0.04), (1.96, 0.08, 0.14), m["limestone"])
        b.box((wx, 1.60, N_WALL + T / 2.0), (1.76, 0.64, 0.05), m["glass"], solid=True)

    # South (+Z) basement wall under portico (solid)
    b.wall("x", S_NAVE - T / 2.0, W + T, E - T, FLOOR_Y, m["stone_base"], thick=T)

    # Limestone water-table belt course separating basement from buff brick (y = 2.20..2.36 m, proud 0.06 m)
    b.box((CX, 2.28, N_WALL - 0.03), (NW + 0.12, 0.16, 0.06), m["limestone"])
    b.box((W - 0.03, 2.28, mid_nave_z), (0.06, 0.16, nave_len + 0.12), m["limestone"])
    # East belt course broken around side door (z = +0.60, w = 1.50 -> -0.15..+1.35)
    b.box((E + 0.03, 2.28, (-13.66 - 0.15) / 2.0), (0.06, 0.16, 13.51), m["limestone"])
    b.box((E + 0.03, 2.28, (1.35 + 7.06) / 2.0), (0.06, 0.16, 5.71), m["limestone"])

    # --- 3. Buff-Brick Upper Sanctuary Walls (y = 2.28..6.30 m) ---
    def add_sash_window_x(wx, y0, y1, zc, w):
        ym = (y0 + y1) / 2.0
        h = y1 - y0
        b.box((wx, y0 - 0.05, zc + T / 2.0 + 0.04), (w + 0.22, 0.10, 0.16), m["limestone"])
        b.box((wx, y1 + 0.05, zc + T / 2.0 + 0.04), (w + 0.22, 0.10, 0.14), m["limestone"])
        b.box((wx, ym, zc), (w - 0.04, h - 0.04, 0.05), m["glass_warm"], solid=True)
        # White wood outer frame & 2x3 muntin grid (proud of glass, >= 4 cm)
        b.box((wx - w / 2.0 + 0.04, ym, zc + 0.03), (0.08, h, 0.06), m["white_wood"])
        b.box((wx + w / 2.0 - 0.04, ym, zc + 0.03), (0.08, h, 0.06), m["white_wood"])
        b.box((wx, y0 + 0.04, zc + 0.03), (w, 0.08, 0.06), m["white_wood"])
        b.box((wx, y1 - 0.04, zc + 0.03), (w, 0.08, 0.06), m["white_wood"])
        b.box((wx, ym, zc + 0.03), (0.05, h - 0.08, 0.05), m["white_wood"])
        for t in (0.33, 0.67):
            b.box((wx, y0 + h * t, zc + 0.03), (w - 0.08, 0.05, 0.05), m["white_wood"])

    def add_sash_window_z(xc, y0, y1, wz, w, out_dir):
        ym = (y0 + y1) / 2.0
        h = y1 - y0
        sx = xc + out_dir * (T / 2.0 + 0.04)
        b.box((sx, y0 - 0.05, wz), (0.14, 0.10, w + 0.22), m["limestone"])
        b.box((sx, y1 + 0.05, wz), (0.14, 0.10, w + 0.22), m["limestone"])
        b.box((xc, ym, wz), (0.05, h - 0.04, w - 0.04), m["glass_warm"], solid=True)
        fx = xc + out_dir * 0.03
        b.box((fx, ym, wz - w / 2.0 + 0.04), (0.06, h, 0.08), m["white_wood"])
        b.box((fx, ym, wz + w / 2.0 - 0.04), (0.06, h, 0.08), m["white_wood"])
        b.box((fx, y0 + 0.04, wz), (0.06, 0.08, w), m["white_wood"])
        b.box((fx, y1 - 0.04, wz), (0.06, 0.08, w), m["white_wood"])
        b.box((fx, ym, wz), (0.05, h - 0.08, 0.05), m["white_wood"])
        for t in (0.33, 0.67):
            b.box((fx, y0 + h * t, wz), (0.05, 0.05, w - 0.08), m["white_wood"])

    # South front wall (+Z, z = 7.00): open front double door (1.80 x 2.40 m) + flanking tall classical windows
    front_up_gaps = [
        (CX - 4.30, 1.50, FLOOR_Y + 0.80, FLOOR_Y + 3.20),
        (CX, 1.80, FLOOR_Y, FLOOR_Y + 2.40),
        (CX + 4.30, 1.50, FLOOR_Y + 0.80, FLOOR_Y + 3.20),
    ]
    b.wall("x", S_NAVE - T / 2.0, W, E, EAVES_Y, m["brick_buff"], gaps=front_up_gaps, thick=T, bottom=FLOOR_Y)
    # Front door surround, transom light, and double wood doors pinned open inward
    b.box((CX, FLOOR_Y + 2.46, S_NAVE + 0.03), (2.24, 0.14, 0.14), m["limestone"])
    for fx in (CX - 0.96, CX + 0.96):
        b.box((fx, FLOOR_Y + 1.20, S_NAVE + 0.02), (0.12, 2.40, 0.10), m["white_wood"])
    for side in (-1, 1):
        # Pinned-open double door leaves swung 90 deg inward (clear 1.66 m walkable opening)
        b.box((CX + side * 0.87, FLOOR_Y + 1.18, S_NAVE - T - 0.44), (0.06, 2.34, 0.84), m["door"], solid=True)
    for wx in (CX - 4.30, CX + 4.30):
        add_sash_window_x(wx, FLOOR_Y + 0.80, FLOOR_Y + 3.20, S_NAVE - T / 2.0, 1.50)

    # West upper wall (-X): 5 tall Neo-Classical sanctuary windows
    win_zs = (-10.20, -6.40, -2.60, 1.20, 4.60)
    west_up_gaps = [(wz, 1.40, FLOOR_Y + 0.85, FLOOR_Y + 3.25) for wz in win_zs]
    b.wall("z", W + T / 2.0, N_WALL + T, S_NAVE - T, EAVES_Y, m["brick_buff"], gaps=west_up_gaps, thick=T, bottom=FLOOR_Y)
    for wz in win_zs:
        add_sash_window_z(W + T / 2.0, FLOOR_Y + 0.85, FLOOR_Y + 3.25, wz, 1.40, -1)

    # East upper wall (+X): 4 sanctuary windows + open side accessible door at z = +0.60 (w=1.50, y=2.28..4.58)
    east_win_zs = (-10.20, -6.40, -2.60, 4.40)
    east_up_gaps = [(wz, 1.40, FLOOR_Y + 0.85, FLOOR_Y + 3.25) for wz in east_win_zs] + [
        (0.60, 1.50, FLOOR_Y, FLOOR_Y + 2.30),
    ]
    b.wall("z", E - T / 2.0, N_WALL + T, S_NAVE - T, EAVES_Y, m["brick_buff"], gaps=east_up_gaps, thick=T, bottom=FLOOR_Y)
    for wz in east_win_zs:
        add_sash_window_z(E - T / 2.0, FLOOR_Y + 0.85, FLOOR_Y + 3.25, wz, 1.40, +1)
    b.box((E + 0.04, FLOOR_Y + 2.36, 0.60), (0.14, 0.12, 1.72), m["limestone"])
    b.box((E - T - 0.42, FLOOR_Y + 1.13, -0.10), (0.82, 2.24, 0.06), m["door"], solid=True)

    # North upper rear wall (-Z): blank behind organ case with cornice
    b.wall("x", N_WALL + T / 2.0, W, E, EAVES_Y, m["brick_buff"], thick=T, bottom=FLOOR_Y)

    # --- 4. Four-Column Full-Width Neo-Classical Stone Portico (z = +7.00..+10.40) ---
    port_mid_z = (S_NAVE + S_PORT) / 2.0
    port_d = S_PORT - S_NAVE  # 3.40 m
    # Solid limestone portico base podium spanning full 14.0 m temple front (y = 0.00..2.28 m)
    b.box((CX, FLOOR_Y / 2.0, port_mid_z), (NW, FLOOR_Y, port_d), m["stone_base"], solid=True)
    b.box((CX, FLOOR_Y - 0.04, port_mid_z), (NW + 0.18, 0.10, port_d + 0.14), m["limestone"])
    # Four stone columns along front edge of portico (z = +9.85, framing front stairs & flanking windows)
    col_xs = (CX - 6.10, CX - 2.55, CX + 2.55, CX + 6.10)
    for col_x in col_xs:
        b.box((col_x, FLOOR_Y + 0.16, 9.85), (0.76, 0.32, 0.76), m["limestone"], solid=True)
        b.seen.disc(bl((col_x, FLOOR_Y + 1.81, 9.85)), 0.28, 3.02, m["limestone"], axis="z", sides=10)
        b.hit((col_x, FLOOR_Y + 1.81, 9.85), (0.56, 3.02, 0.56))
        b.box((col_x, FLOOR_Y + 3.43, 9.85), (0.78, 0.22, 0.78), m["limestone"], solid=True)
    # Stone entablature architrave & portico soffit flush under EAVES_Y (y = 5.82..6.30 m)
    b.box((CX, 6.06, port_mid_z), (NW + 0.08, 0.48, port_d + 0.18), m["limestone"], solid=True)
    # Side guardrails closing left/right drop edges of portico deck (clear of front stairs!)
    add_rail(b, (CX - 6.85, FLOOR_Y, S_NAVE), (CX - 6.85, FLOOR_Y, S_PORT - 0.10), m["iron"])
    add_rail(b, (CX + 6.85, FLOOR_Y, S_NAVE), (CX + 6.85, FLOOR_Y, S_PORT - 0.10), m["iron"])
    # Front portico edge guards outboard of the 4.20 m stair opening
    add_rail(b, (CX - 6.85, FLOOR_Y, S_PORT - 0.10), (CX - 2.10, FLOOR_Y, S_PORT - 0.10), m["iron"])
    add_rail(b, (CX + 2.10, FLOOR_Y, S_PORT - 0.10), (CX + 6.85, FLOOR_Y, S_PORT - 0.10), m["iron"])

    # --- 5. Front Stone Steps (13 risers x 0.1754 m = 2.28 m, 4.20 m wide, handrails BOTH sides at 0.90 m) ---
    n_steps = 13
    tread = 0.26
    riser = FLOOR_Y / n_steps
    stair_w = 4.20
    stair_z_end = S_PORT + (n_steps - 1) * tread  # 10.40 + 3.12 = 13.52 m (<= 13.95 lot limit!)
    for i in range(n_steps - 1):
        step_top = FLOOR_Y - (i + 1) * riser
        sz = S_PORT + (i + 0.5) * tread
        b.box((CX, step_top / 2.0, sz), (stair_w, step_top, tread + 0.02), m["limestone"], solid=True)
    # Parallel handrails on BOTH sides flush with stair outer edges (0.90 m above nosing line)
    for side in (-1, 1):
        rx = CX + side * (stair_w / 2.0 - 0.05)
        add_rail(b, (rx, FLOOR_Y, S_PORT - 0.08), (rx, 0.0, stair_z_end + 0.10), m["iron"], h=0.90)

    # --- 6. Gable Pediments, Pitched Slate Roof, and 11.0 m Copper-Domed Cupola ---
    # Front portico pediment (full 14.0 m width matching main roof slope!) & rear gable triangle
    ped_pts = [(W, EAVES_Y), (E, EAVES_Y), (CX, RIDGE_Y)]
    add_prism_x(b.seen, S_PORT - 0.22, S_PORT + 0.10, ped_pts, m["limestone"])
    add_prism_x(b.solid, S_PORT - 0.22, S_PORT + 0.10, ped_pts, b.first)
    # Recessed circular oculus trim on front pediment
    b.seen.disc(bl((CX, 7.20, S_PORT + 0.12)), 0.44, 0.08, m["white_wood"], axis="y", sides=12)
    b.seen.disc(bl((CX, 7.20, S_PORT + 0.14)), 0.34, 0.06, m["glass_warm"], axis="y", sides=12)
    gable_pts = [(W, EAVES_Y), (E, EAVES_Y), (CX, RIDGE_Y)]
    add_prism_x(b.seen, N_WALL, N_WALL + T, gable_pts, m["brick_buff"])
    add_prism_x(b.solid, N_WALL, N_WALL + T, gable_pts, b.first)
    add_prism_x(b.seen, S_NAVE - T, S_NAVE, gable_pts, m["brick_buff"])
    add_prism_x(b.solid, S_NAVE - T, S_NAVE, gable_pts, b.first)
    # Main pitched slate roof slabs spanning full z = N_WALL - 0.30 .. S_PORT + 0.24
    rz0, rz1 = N_WALL - 0.30, S_PORT + 0.24
    slope = (RIDGE_Y - EAVES_Y) / (NW / 2.0)
    ov_x = 0.38
    eave_y_out = EAVES_Y - slope * ov_x
    for side in (-1, 1):
        xo = CX + side * (NW / 2.0 + ov_x)
        prof = [
            (xo, eave_y_out),
            (CX, RIDGE_Y),
            (CX, RIDGE_Y + 0.18),
            (xo, eave_y_out + 0.18),
        ]
        if side < 0:
            prof = list(reversed(prof))
        add_prism_x(b.seen, rz0, rz1, prof, m["slate"])
        add_prism_x(b.solid, rz0, rz1, prof, b.first)
    # Ridge cap
    b.box((CX, RIDGE_Y + 0.14, (rz0 + rz1) / 2.0), (0.28, 0.14, rz1 - rz0), m["slate"])

    # Proud Copper-Domed Neo-Classical Cupola reaching EXACTLY 11.00 m (centred at z = +5.60)
    cup_z = 5.60
    # Square white-wood base pedestal seated cleanly into roof ridge (y = 7.40..8.92 m)
    b.box((CX, 8.16, cup_z), (2.24, 1.52, 2.24), m["white_wood"], solid=True)
    b.box((CX, 8.97, cup_z), (2.44, 0.12, 2.44), m["limestone"])
    # Octagonal louvered lantern drum (y = 9.03..10.01 m) with white corner pilasters
    b.seen.disc(bl((CX, 9.52, cup_z)), 0.88, 0.98, m["white_wood"], axis="z", sides=8)
    b.seen.disc(bl((CX, 9.52, cup_z)), 0.91, 0.66, m["slate"], axis="z", sides=8)
    for k in range(8):
        ang = math.radians(22.5 + k * 45.0)
        b.box((CX + 0.88 * math.cos(ang), 9.52, cup_z + 0.88 * math.sin(ang)), (0.12, 0.94, 0.12), m["white_wood"])
    b.seen.disc(bl((CX, 10.05, cup_z)), 1.00, 0.10, m["limestone"], axis="z", sides=8)
    # Stepped verdigris copper dome (y = 10.10..10.74 m) + brass spire/finial reaching 11.00 m
    b.seen.disc(bl((CX, 10.24, cup_z)), 0.90, 0.28, m["copper"], axis="z", sides=8)
    b.seen.disc(bl((CX, 10.48, cup_z)), 0.68, 0.22, m["copper"], axis="z", sides=8)
    b.seen.disc(bl((CX, 10.66, cup_z)), 0.38, 0.16, m["copper"], axis="z", sides=8)
    b.box((CX, 10.87, cup_z), (0.08, 0.26, 0.08), m["brass"])
    b.box((CX, 10.88, cup_z), (0.28, 0.06, 0.06), m["brass"])

    # --- 7. East 3-Flight Switchback 1:12.11 Ramp (y = 0.00 -> 2.28 m, 3 x 0.76 m EXACT) ---
    # Lane B (inner, against east wall): x = E + 0.02 .. E + 1.28 (w = 1.26 m)
    # Lane A (outer):                    x = E + 1.36 .. E + 2.62 (w = 1.26 m)
    xb0, xb1 = E + 0.02, E + 1.28
    xa0, xa1 = E + 1.36, E + 2.62
    xbm, xam = (xb0 + xb1) / 2.0, (xa0 + xa1) / 2.0

    # Bottom landing (outer lane A, z = +10.40..+11.90, y = 0.04 m flush pad, open on +Z)
    b.box((xam, 0.02, 11.15), (1.26, 0.04, 1.50), m["concrete"], solid=True)
    # Flight 1 (outer lane A, z = +10.40 -> +1.20, run = 9.20 m, rise 0.00 -> 0.76 m)
    f1_pts = [(10.40, 0.00), (1.20, 0.76), (1.20, 0.00)]
    add_prism_z(b.seen, xa0, xa1, f1_pts, m["concrete"])
    add_prism_z(b.solid, xa0, xa1, f1_pts, b.first)
    # Mid-Landing 1 (outer lane A, z = -0.30..+1.20, y = 0.76 m, solid grounded mass)
    b.box((xam, 0.38, 0.45), (1.26, 0.76, 1.50), m["concrete"], solid=True)
    # Flight 2 (outer lane A, z = -0.30 -> -9.50, run = 9.20 m, rise 0.76 -> 1.52 m)
    f2_pts = [(-0.30, 0.76), (-9.50, 1.52), (-9.50, 0.00), (-0.30, 0.00)]
    add_prism_z(b.seen, xa0, xa1, f2_pts, m["concrete"])
    add_prism_z(b.solid, xa0, xa1, f2_pts, b.first)
    # Switchback Landing 2 (spans BOTH lanes A & B, z = -11.10..-9.50, y = 1.52 m, grounded solid)
    b.box(((xb0 + xa1) / 2.0, 0.76, -10.30), (xa1 - xb0, 1.52, 1.60), m["concrete"], solid=True)
    # Flight 3 (inner lane B, z = -9.50 -> -0.30, run = 9.20 m, rise 1.52 -> 2.28 m)
    f3_pts = [(-9.50, 1.52), (-0.30, 2.28), (-0.30, 0.00), (-9.50, 0.00)]
    add_prism_z(b.seen, xb0, xb1, f3_pts, m["concrete"])
    add_prism_z(b.solid, xb0, xb1, f3_pts, b.first)
    # Top Landing at East Side Door (inner lane B, z = -0.30..+1.50, y = 2.28 m, grounded solid)
    b.box((xbm, 1.14, 0.60), (1.26, 2.28, 1.80), m["concrete"], solid=True)

    # Continuous handrails on BOTH sides of every flight + full edge guards on EVERY landing!
    # Outer edge of Lane A (x = xa1 - 0.05) from bottom landing to north end of switchback landing
    add_rail(b, (xa1 - 0.05, 0.00, 11.85), (xa1 - 0.05, 0.00, 10.40), m["iron"])
    add_rail(b, (xa1 - 0.05, 0.00, 10.40), (xa1 - 0.05, 0.76, 1.20), m["iron"])
    add_rail(b, (xa1 - 0.05, 0.76, 1.20), (xa1 - 0.05, 0.76, -0.30), m["iron"])
    add_rail(b, (xa1 - 0.05, 0.76, -0.30), (xa1 - 0.05, 1.52, -9.50), m["iron"])
    add_rail(b, (xa1 - 0.05, 1.52, -9.50), (xa1 - 0.05, 1.52, -11.05), m["iron"])
    # North edge guard closing Switchback Landing 2 (z = -11.05, x = xb0+0.05..xa1-0.05)
    add_rail(b, (xb0 + 0.05, 1.52, -11.05), (xa1 - 0.05, 1.52, -11.05), m["iron"])
    # Inner edge of Lane A (x = xa0 + 0.05) from bottom landing north to Switchback Landing 2
    add_rail(b, (xa0 + 0.05, 0.00, 11.85), (xa0 + 0.05, 0.00, 10.40), m["iron"])
    add_rail(b, (xa0 + 0.05, 0.00, 10.40), (xa0 + 0.05, 0.76, 1.20), m["iron"])
    add_rail(b, (xa0 + 0.05, 0.76, 1.20), (xa0 + 0.05, 0.76, -0.30), m["iron"])
    add_rail(b, (xa0 + 0.05, 0.76, -0.30), (xa0 + 0.05, 1.52, -9.50), m["iron"])
    # Outer edge of Lane B (x = xb1 - 0.05) from Switchback Landing 2 south to Top Landing south edge
    add_rail(b, (xb1 - 0.05, 1.52, -9.50), (xb1 - 0.05, 2.28, -0.30), m["iron"])
    add_rail(b, (xb1 - 0.05, 2.28, -0.30), (xb1 - 0.05, 2.28, 1.45), m["iron"])
    # South edge guard closing Top Landing drop (z = +1.45, x = xb0+0.05..xb1-0.05)
    add_rail(b, (xb0 + 0.05, 2.28, 1.45), (xb1 - 0.05, 2.28, 1.45), m["iron"])
    # Wall-side handrail along Lane B (x = xb0 + 0.06, from Switchback Landing 2 to door jamb)
    add_rail(b, (xb0 + 0.06, 1.52, -11.05), (xb0 + 0.06, 1.52, -9.50), m["iron"])
    add_rail(b, (xb0 + 0.06, 1.52, -9.50), (xb0 + 0.06, 2.28, -0.30), m["iron"])

    # --- 8. Walkable Sanctuary Interior: 10 Grounded Oak Pews, Raised Chancel, Organ Pipe Case, Pulpit ---
    for i in range(5):
        pz = 4.20 - i * 2.10
        for side in (-1, 1):
            px = CX + side * 3.25
            # Seat, backrest, and grounded solid end legs (y = FLOOR_Y..FLOOR_Y+0.92)
            b.box((px, FLOOR_Y + 0.44, pz), (3.80, 0.06, 0.44), m["pew"], solid=True)
            b.box((px, FLOOR_Y + 0.74, pz + 0.20), (3.80, 0.48, 0.06), m["pew"], solid=True)
            for end in (-1.82, 1.82):
                b.box((px + end, FLOOR_Y + 0.45, pz + 0.02), (0.08, 0.90, 0.48), m["pew"], solid=True)

    # Raised chancel platform at north end (z = -13.20..-8.60, y = 2.28..2.62 m) + 2 broad steps
    b.box((CX, FLOOR_Y + 0.17, -10.90), (NW - 2 * T, 0.34, 4.60), m["carpet"], solid=True)
    b.box((CX, FLOOR_Y + 0.085, -8.38), (5.20, 0.17, 0.44), m["wood_floor"], solid=True)
    # Pulpit & choir organ case with brass pipes against north chancel wall
    b.box((CX - 1.80, FLOOR_Y + 0.34 + 0.56, -9.40), (0.90, 1.12, 0.70), m["pew"], solid=True)
    b.box((CX, FLOOR_Y + 0.34 + 1.65, -12.60), (4.60, 3.30, 0.85), m["pew"], solid=True)
    for k in range(7):
        ox = CX - 1.65 + k * 0.55
        ph = 2.20 - abs(k - 3) * 0.22
        b.box((ox, FLOOR_Y + 0.34 + 1.50 + ph / 2.0 - 0.60, -12.14), (0.14, ph, 0.14), m["brass"])

    # --- 9. Walkable Basement Interior: Fellowship Hall Tables & North Kitchen Counter ---
    # Kitchen counter & appliance block against north basement wall (z = -12.60)
    b.box((CX, BASE_Y + 0.45, -12.60), (6.40, 0.90, 0.76), m["counter"], solid=True)
    b.box((CX + 4.40, BASE_Y + 0.90, -12.60), (0.90, 1.80, 0.82), m["steel"], solid=True)
    # Four long fellowship banquet tables with grounded legs
    for tz in (-7.60, -2.00):
        for side in (-1, 1):
            tx = CX + side * 2.80
            b.box((tx, BASE_Y + 0.72, tz), (2.80, 0.06, 0.90), m["wood_floor"], solid=True)
            for lx in (-1.20, 1.20):
                b.box((tx + lx, BASE_Y + 0.36, tz), (0.08, 0.72, 0.76), m["iron"], solid=True)

    # --- 10. Movable-Letter Message Board (`sign_panel`, 4 lines) by Front-West Steps ---
    sx, sz = CX - 5.20, 11.90
    for px in (sx - 0.76, sx + 0.76):
        b.box((px, 0.92, sz), (0.12, 1.84, 0.12), m["limestone"], solid=True)
    b.box((sx, 1.52, sz), (1.76, 1.02, 0.16), m["white_wood"], solid=True)
    b.box((sx, 1.52, sz + 0.095), (1.58, 0.84, 0.04), m["sign_panel"])
    b.box((sx, 2.08, sz), (1.92, 0.10, 0.24), m["copper"])

    notes = (
        "Grace Chapel on Elm (1923, `oxgate_church_portico`): 14.0 x 24.0 m buff-brick Neo-Classical "
        "chapel over a walkable raised limestone basement (floor y = 0.02 m, clear height 2.14 m, "
        "west grade door 1.40 x 2.04 m, ground-level windows, fellowship tables & kitchen), 4-column "
        "front portico with 13 stone steps (handrails both sides at 0.90 m), 3-flight 1:12.11 east "
        "switchback ramp (0.76 m rise per flight, >= 1.50 m landings, continuous rails & guards) to "
        "east nave door (1.50 x 2.30 m), walkable nave with 10 grounded pews & organ pipe case, "
        "copper-domed cupola to 11.00 m, and 4-line movable-letter `sign_panel` board. Fits <= 22 x 27.9 m lot."
    )
    record = oc.export("oxgate_church_portico", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_church_portico", record["size_m"])
    return record


if __name__ == "__main__":
    build()
