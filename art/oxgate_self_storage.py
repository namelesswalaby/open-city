"""Midwest Edge Landmark: Oxgate Self Storage (`oxgate_self_storage`, 73.0 x 61.0 m fenced compound;
three 60.0 x 9.0 m steel roll-door unit rows with 3.0 m bays on both sides, 9.0 m gravel drive aisles,
small walkable rental office at the gate, chain-link perimeter fence with open 6.0 m sliding gate).

Run with:  python3 art/build.py oxgate_self_storage
Writes mods/base/models/oxgate_self_storage.glb and art/data/oxgate_self_storage.json.

Built to stand on gravel or grass at any angle (zero on ground at compound middle; foundations extend
to -0.25 m; no painted lot). Gate & rental office face +Z.
  * Three 60.0 x 9.0 m steel rows (z = -20.5, -2.5, +15.5; 20 x 3.0 m roll-door bays on both faces =
    120 units) separated by 9.0 m drive aisles (Borg 220 clear at 0.00 & +/-0.10 m). Two ground-level
    units on the Middle Row stand open (2.50 x 2.35 m) with shelving/boxes inside so a player can enter.
  * Small walkable Rental Office (8.0 x 6.0 m at x = +24.0, z = +27.5) with open 1.20 x 2.20 m front
    door, glazed window, check-in counter, and blank `sign_panel` (5.60 x 0.72 m).
  * Galvanized chain-link fence (2.40 m high + angled security top wire) enclosing 73 x 61 m, with
    an open 6.00 m sliding steel gate (x = +10.0..+16.0, z = +31.0; gate leaf slid open to x = +4..+10)
    and keypad bollard. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel_wall": "#dcd7cc",
    "steel_roof": "#7c838a",
    "door_orange": "#c95f28",
    "door_rib": "#9e481b",
    "fascia_orange": "#b85220",
    "concrete": "#9c9890",
    "fence_post": "#9ca4ac",
    "fence_mesh": "#b0b8c0",
    "glass": "#29404d",
    "sign_panel": "#ede7d9",
    "wood_oak": "#8c603c",
    "cardboard": "#a8875a",
    "plaster": "#ece7dc",
    "safety_yellow": "#dba92a",
    "door": "#424a52",
    "lamp_warm": "#f5e3ba",
}

FLOOR_Y = 0.06
ROW_W, ROW_D = 60.00, 9.00
ROW_EAVE = 2.86
ROW_RIDGE = 3.46
FENCE_W, FENCE_E = -36.50, 36.50
FENCE_N, FENCE_S = -30.00, 31.00


def _storage_row(b, m, cz, open_bays=()):
    """Build one 60.0 x 9.0 m self-storage building with 20 x 3.0 m roll-up doors on BOTH sides."""
    x0, x1 = -ROW_W / 2.0, ROW_W / 2.0
    zn, zs = cz - ROW_D / 2.0, cz + ROW_D / 2.0
    # Concrete slab foundation (-0.25 .. +0.06 m)
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, cz), (ROW_W, FLOOR_Y + 0.25, ROW_D), m["concrete"], solid=True)

    # Outer walls: if open_bays is empty, a single clean solid core; otherwise build open walk-in bay recesses!
    if not open_bays:
        b.box((0.0, (FLOOR_Y + ROW_EAVE) / 2.0, cz), (ROW_W, ROW_EAVE - FLOOR_Y, ROW_D), m["steel_wall"], solid=True)
    else:
        # Solid North half (cz - 4.5 .. cz) + South wall with open bay cutouts into walkable 3.0 x 4.4 m lockers!
        b.box((0.0, (FLOOR_Y + ROW_EAVE) / 2.0, cz - ROW_D / 4.0), (ROW_W, ROW_EAVE - FLOOR_Y, ROW_D / 2.0), m["steel_wall"], solid=True)
        gaps = [(-ROW_W / 2.0 + (idx + 0.5) * 3.0, 2.50, FLOOR_Y, FLOOR_Y + 2.35) for idx in open_bays]
        b.wall("x", zs - 0.14, x0, x1, ROW_EAVE, m["steel_wall"], gaps=gaps, thick=0.28, bottom=FLOOR_Y)
        # Solid infill blocks between open bays on South half
        cur = x0
        for idx in sorted(open_bays):
            bx0 = -ROW_W / 2.0 + idx * 3.0
            bx1 = bx0 + 3.0
            if bx0 - cur > 0.1:
                b.box(((cur + bx0) / 2.0, (FLOOR_Y + ROW_EAVE) / 2.0, cz + ROW_D / 4.0),
                      (bx0 - cur, ROW_EAVE - FLOOR_Y, ROW_D / 2.0), m["steel_wall"], solid=True)
            # Inside the open storage locker: side demising walls & stored boxes/shelf at back!
            b.box((bx0 + 0.08, (FLOOR_Y + ROW_EAVE) / 2.0, cz + ROW_D / 4.0), (0.16, ROW_EAVE - FLOOR_Y, ROW_D / 2.0 - 0.2), m["steel_wall"], solid=True)
            b.box((bx1 - 0.08, (FLOOR_Y + ROW_EAVE) / 2.0, cz + ROW_D / 4.0), (0.16, ROW_EAVE - FLOOR_Y, ROW_D / 2.0 - 0.2), m["steel_wall"], solid=True)
            # Stacked moving boxes against back wall of open unit (cz + 0.70)
            b.box((bx0 + 1.10, FLOOR_Y + 0.45, cz + 0.70), (0.90, 0.90, 0.80), m["cardboard"], solid=True)
            b.box((bx0 + 2.05, FLOOR_Y + 0.35, cz + 0.75), (0.75, 0.70, 0.70), m["cardboard"], solid=True)
            b.box((bx0 + 1.45, FLOOR_Y + 1.15, cz + 0.70), (0.70, 0.50, 0.65), m["cardboard"])
            cur = bx1
        if x1 - cur > 0.1:
            b.box(((cur + x1) / 2.0, (FLOOR_Y + ROW_EAVE) / 2.0, cz + ROW_D / 4.0),
                  (x1 - cur, ROW_EAVE - FLOOR_Y, ROW_D / 2.0), m["steel_wall"], solid=True)

    # Low-pitched ribbed steel gable roof & orange fascia stripe
    b.box((0.0, ROW_EAVE + 0.14, cz), (ROW_W + 0.40, 0.28, ROW_D + 0.50), m["steel_roof"], solid=True)
    b.box((0.0, ROW_EAVE + 0.42, cz), (ROW_W + 0.24, 0.30, ROW_D * 0.54), m["steel_roof"], solid=True)
    b.box((0.0, ROW_EAVE + 0.06, zs + 0.26), (ROW_W + 0.44, 0.26, 0.06), m["fascia_orange"])
    b.box((0.0, ROW_EAVE + 0.06, zn - 0.26), (ROW_W + 0.44, 0.26, 0.06), m["fascia_orange"])

    # 20 x 3.0 m Corrugated Orange Roll-Up Doors on BOTH sides (skipping open South bays!)
    for idx in range(20):
        bx = -ROW_W / 2.0 + (idx + 0.5) * 3.0
        for sgn, zf in ((1, zs), (-1, zn)):
            if sgn == 1 and idx in open_bays:
                # Rolled-up door drum tucked above open portal
                b.box((bx, FLOOR_Y + 2.48, zf - 0.32), (2.50, 0.26, 0.26), m["door_orange"])
                continue
            b.box((bx, FLOOR_Y + 1.16, zf + sgn * 0.03), (2.42, 2.28, 0.06), m["door_orange"])
            b.box((bx, FLOOR_Y + 0.65, zf + sgn * 0.05), (2.42, 0.05, 0.04), m["door_rib"])
            b.box((bx, FLOOR_Y + 1.45, zf + sgn * 0.05), (2.42, 0.05, 0.04), m["door_rib"])


def _diamond_panel(b, axis, coord, p0, p1, y0, y1, wire_mat, thick=0.020, step=0.88):
    """Open see-through diamond wire-frame lattice matching `kit_chain_link_10` along X or Z."""
    lo, hi = min(p0, p1), max(p0, p1)
    span = hi - lo
    h = y1 - y0
    if span < 0.2:
        return
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.16:
            a0, a1 = lo + t + u0, lo + t + u1
            if axis == "x":
                b.beam((a0, y0 + u0, coord), (a1, y0 + u1, coord), thick, thick, wire_mat)
                b.beam((a0, y1 - u0, coord), (a1, y1 - u1, coord), thick, thick, wire_mat)
            else:
                b.beam((coord, y0 + u0, a0), (coord, y0 + u1, a1), thick, thick, wire_mat)
                b.beam((coord, y1 - u0, a0), (coord, y1 - u1, a1), thick, thick, wire_mat)
        t += step


def _fence_run(b, m, axis, coord, p0, p1):
    """See-through galvanized chain-link fence run (2.40 m high, posts every 4.5 m, invisible solid collider)."""
    lo, hi = min(p0, p1), max(p0, p1)
    length = hi - lo
    mid = (lo + hi) / 2.0
    if length < 0.2:
        return
    if axis == "x":
        b.hit((mid, 1.20, coord), (length, 2.40, 0.10))
        b.box((mid, 2.38, coord), (length, 0.06, 0.08), m["fence_post"])
        b.box((mid, 1.20, coord), (length, 0.024, 0.024), m["fence_mesh"])
        b.box((mid, 0.08, coord), (length, 0.028, 0.028), m["fence_mesh"])
        b.box((mid, 2.66, coord), (length, 0.04, 0.04), m["fence_post"])
        x = lo
        while x <= hi + 0.1:
            px = min(x, hi)
            b.box((px, 1.32, coord), (0.09, 2.68, 0.09), m["fence_post"])
            nxt = min(x + 4.5, hi)
            if nxt - px > 0.25:
                _diamond_panel(b, "x", coord, px + 0.04, nxt - 0.04, 0.08, 2.36, m["fence_mesh"])
            x += 4.5
    else:
        b.hit((coord, 1.20, mid), (0.10, 2.40, length))
        b.box((coord, 2.38, mid), (0.08, 0.06, length), m["fence_post"])
        b.box((coord, 1.20, mid), (0.024, 0.024, length), m["fence_mesh"])
        b.box((coord, 0.08, mid), (0.028, 0.028, length), m["fence_mesh"])
        b.box((coord, 2.66, mid), (0.04, 0.04, length), m["fence_post"])
        z = lo
        while z <= hi + 0.1:
            pz = min(z, hi)
            b.box((coord, 1.32, pz), (0.09, 2.68, 0.09), m["fence_post"])
            nxt = min(z + 4.5, hi)
            if nxt - pz > 0.25:
                _diamond_panel(b, "z", coord, pz + 0.04, nxt - 0.04, 0.08, 2.36, m["fence_mesh"])
            z += 4.5


def build():
    oc.reset()
    shiny = ("glass", "fence_post", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.86) for role, c in COLOURS.items()}
    b = Build("oxgate_self_storage")
    b.first = m["steel_wall"]

    # --- 1. Three Parallel 60 x 9 m Roll-Door Self-Storage Rows (9.0 m gravel drive aisles between!) ---
    _storage_row(b, m, -20.50, open_bays=())
    _storage_row(b, m, -2.50, open_bays=(8, 12))     # Two walkable open units on Middle Row South face!
    _storage_row(b, m, 15.50, open_bays=())

    # --- 2. Small Walkable Rental Office at the Gate (x = +20..+28, z = +24.5..+30.5, 8.0 x 6.0 m) ---
    ox, oz = 24.00, 27.50
    ow, od = 8.00, 6.00
    oh = 3.20
    b.box((ox, (FLOOR_Y - 0.25) / 2.0, oz), (ow, FLOOR_Y + 0.25, od), m["concrete"], solid=True)
    # South front wall (+Z = +30.50) with OPEN 1.20 x 2.20 m walk-in door at x = +22.50
    b.wall("x", oz + od / 2.0 - 0.14, ox - ow / 2.0, ox + ow / 2.0, oh, m["steel_wall"],
           gaps=[(22.50, 1.20, FLOOR_Y, FLOOR_Y + 2.20)], thick=0.28, bottom=FLOOR_Y)
    b.wall("x", oz - od / 2.0 + 0.14, ox - ow / 2.0, ox + ow / 2.0, oh, m["steel_wall"], thick=0.28, bottom=FLOOR_Y)
    b.wall("z", ox - ow / 2.0 + 0.14, oz - od / 2.0 + 0.28, oz + od / 2.0 - 0.28, oh, m["steel_wall"], thick=0.28, bottom=FLOOR_Y)
    b.wall("z", ox + ow / 2.0 - 0.14, oz - od / 2.0 + 0.28, oz + od / 2.0 - 0.28, oh, m["steel_wall"], thick=0.28, bottom=FLOOR_Y)
    b.box((ox, oh + 0.14, oz), (ow + 0.40, 0.28, od + 0.40), m["steel_roof"], solid=True)
    # Office glazing, swung-in door, orange fascia & BLANK `sign_panel` (5.60 x 0.72 m)!
    b.box((25.80, FLOOR_Y + 1.35, oz + od / 2.0 + 0.03), (3.20, 1.40, 0.08), m["glass"])
    b.box((21.95, FLOOR_Y + 1.08, oz + od / 2.0 - 0.28 - 0.50), (0.06, 2.16, 0.96), m["door"])
    b.box((ox, oh + 0.08, oz + od / 2.0 + 0.22), (ow + 0.44, 0.42, 0.08), m["fascia_orange"])
    b.box((ox, oh + 0.62, oz + od / 2.0 + 0.18), (5.60, 0.72, 0.10), m["sign_panel"])
    # Walkable office interior: reception counter & warm ceiling light
    b.box((25.00, FLOOR_Y + 0.48, 26.20), (3.80, 0.96, 0.75), m["wood_oak"], solid=True)
    b.box((24.00, oh - 0.14, 27.50), (2.40, 0.06, 1.00), m["lamp_warm"])

    # --- 3. Perimeter Chain-Link Security Fence (73 x 61 m) + Open 6.00 m Sliding Gate (+Z = +31.0) ---
    _fence_run(b, m, "x", FENCE_N, FENCE_W, FENCE_E)
    _fence_run(b, m, "z", FENCE_W, FENCE_N, FENCE_S)
    _fence_run(b, m, "z", FENCE_E, FENCE_N, FENCE_S)
    # South fence splits cleanly around the OPEN 6.00 m sliding gate (x = +10.0..+16.0) & rental office (+20..+28)!
    _fence_run(b, m, "x", FENCE_S, FENCE_W, 10.00)
    _fence_run(b, m, "x", FENCE_S, 16.00, 20.00)
    _fence_run(b, m, "x", FENCE_S, 28.00, FENCE_E)
    # Heavy sliding steel gate frame rolled cleanly OPEN behind the fence at x = +3.6..+9.8, z = +30.72!
    b.hit((6.70, 1.22, FENCE_S - 0.28), (6.10, 2.36, 0.12))
    b.box((6.70, 2.38, FENCE_S - 0.28), (6.20, 0.09, 0.10), m["fence_post"])
    b.box((6.70, 0.12, FENCE_S - 0.28), (6.20, 0.09, 0.10), m["fence_post"])
    for gx in (3.65, 6.70, 9.75):
        b.box((gx, 1.25, FENCE_S - 0.28), (0.08, 2.30, 0.10), m["fence_post"])
    _diamond_panel(b, "x", FENCE_S - 0.28, 3.70, 6.66, 0.16, 2.34, m["fence_mesh"], thick=0.020, step=0.62)
    _diamond_panel(b, "x", FENCE_S - 0.28, 6.74, 9.70, 0.16, 2.34, m["fence_mesh"], thick=0.020, step=0.62)
    # Protective yellow steel gate bollards & keypad pedestal OUTSIDE the 6.00 m clear opening!
    for gx in (9.75, 16.25):
        b.box((gx, 0.60, FENCE_S + 0.35), (0.22, 1.20, 0.22), m["safety_yellow"], solid=True)
    b.box((16.70, 0.68, FENCE_S + 1.10), (0.26, 1.36, 0.26), m["door"], solid=True)

    notes = (
        "Midwest Edge Landmark: Oxgate Self Storage (`oxgate_self_storage`, 73.0 x 61.0 m fenced "
        "compound; zero on ground at middle, built to sit on gravel at any angle). Three parallel "
        "60.0 x 9.0 m steel roll-door rows (20 x 3.0 m bays on both sides = 120 orange corrugated "
        "doors) separated by 9.0 m drive aisles clear for Borg 220; two ground-level units on the "
        "Middle Row stand open (2.50 x 2.35 m) with stored moving boxes inside. Small walkable "
        "8.0 x 6.0 m Rental Office at the gate (open 1.20 x 2.20 m door, counter, blank 5.60 x 0.72 m "
        "`sign_panel`). Full galvanized chain-link perimeter fence (2.40 m) with open 6.00 m sliding "
        "steel gate (slid open to +3.6..+9.8) and keypad bollard. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_self_storage", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_self_storage", record["size_m"], shots=(("front", 34, 22), ("back", 214, 22)), middle=bl((0.0, 2.0, 0.0)))


if __name__ == "__main__":
    build()
