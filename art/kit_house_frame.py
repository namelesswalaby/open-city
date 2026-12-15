"""Midwest Edge Kit: House Under Construction (`kit_house_frame`, 9.00 x 14.00 m slab, framed stud
walls with partial OSB sheathing, exposed triangular roof trusses half-sheathed, banded stack of
lumber & plywood, and a blue portable toilet beside it).

Run with:  python3 art/build.py kit_house_frame
Writes mods/base/models/kit_house_frame.glb and art/data/kit_house_frame.json.

Built to stand on grass, dirt, or gravel at any rotation angle (zero on ground at slab middle;
concrete foundation stem wall extends to -0.25 m). Walkable open slab & framed interior rooms
(open 1.40 x 2.20 m framed front door + open 2.80 x 2.30 m framed garage opening on +Z).
Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9f9b93",
    "concrete_dark": "#7d7972",
    "pine": "#d4ad73",
    "pine_dark": "#b48a52",
    "osb": "#c49b5c",
    "tyvek": "#ebeae4",
    "porta_blue": "#2b6ca3",
    "porta_white": "#eef0f2",
    "steel": "#4c5258",
    "strap_black": "#222528",
    "tarpaulin": "#395c78",
}

WX, WZ = 9.00, 14.00
W, E = -WX / 2.0, WX / 2.0        # -4.50 .. +4.50
N, S = -WZ / 2.0, WZ / 2.0        # -7.00 .. +7.00
SLAB_Y = 0.18
PLATE_Y = 2.88                    # 2.70 m framed wall height
RIDGE_Y = 5.38                    # Gable peak height


def _stud_wall_x(b, m, z, x0, x1, gaps=()):
    """Framed 2x4 stud wall along X with bottom & double top plates and header beams over openings."""
    # Bottom plate (skip door/garage gaps) & double top plate (continuous!)
    b.box(((x0 + x1) / 2.0, PLATE_Y - 0.05, z), (x1 - x0, 0.10, 0.14), m["pine"], solid=True)
    # Bottom plate segments & studs
    x = x0
    while x <= x1 + 0.02:
        in_gap = False
        for gx, gw, gh in gaps:
            if abs(x - gx) < gw / 2.0 - 0.06:
                in_gap = True
                break
        if not in_gap:
            b.box((x, (SLAB_Y + PLATE_Y) / 2.0, z), (0.09, PLATE_Y - SLAB_Y, 0.14), m["pine"], solid=True)
        x += 0.65
    # Door/window headers & king studs
    for gx, gw, gh in gaps:
        b.box((gx, SLAB_Y + gh + 0.12, z), (gw + 0.18, 0.24, 0.14), m["pine_dark"], solid=True)
        for sx in (-1, 1):
            b.box((gx + sx * (gw / 2.0 + 0.05), (SLAB_Y + PLATE_Y) / 2.0, z), (0.10, PLATE_Y - SLAB_Y, 0.14), m["pine_dark"], solid=True)
    # Continuous solid sole plate outside gaps
    cuts = sorted([(gx - gw / 2.0, gx + gw / 2.0) for gx, gw, _ in gaps])
    cur = x0
    for c0, c1 in cuts:
        if c0 - cur > 0.1:
            b.box(((cur + c0) / 2.0, SLAB_Y + 0.04, z), (c0 - cur, 0.08, 0.14), m["pine_dark"], solid=True)
        cur = max(cur, c1)
    if x1 - cur > 0.1:
        b.box(((cur + x1) / 2.0, SLAB_Y + 0.04, z), (x1 - cur, 0.08, 0.14), m["pine_dark"], solid=True)


def _stud_wall_z(b, m, x, z0, z1, win_zs=()):
    """Framed 2x4 stud wall along Z with bottom & double top plates and framed window openings."""
    b.box((x, PLATE_Y - 0.05, (z0 + z1) / 2.0), (0.14, 0.10, z1 - z0), m["pine"], solid=True)
    b.box((x, SLAB_Y + 0.04, (z0 + z1) / 2.0), (0.14, 0.08, z1 - z0), m["pine_dark"], solid=True)
    z = z0
    while z <= z1 + 0.02:
        in_win = any(abs(z - wz) < 0.72 for wz in win_zs)
        if not in_win:
            b.box((x, (SLAB_Y + PLATE_Y) / 2.0, z), (0.14, PLATE_Y - SLAB_Y, 0.09), m["pine"], solid=True)
        else:
            # Cripple stud below window sill
            b.box((x, SLAB_Y + 0.45, z), (0.14, 0.90, 0.09), m["pine"])
        z += 0.65
    for wz in win_zs:
        b.box((x, SLAB_Y + 0.92, wz), (0.14, 0.08, 1.50), m["pine_dark"])
        b.box((x, SLAB_Y + 2.25, wz), (0.14, 0.20, 1.60), m["pine_dark"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role in ("porta_blue", "porta_white", "steel") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_house_frame")
    b.first = m["pine"]

    # --- 1. Fresh Concrete Foundation Slab (-0.25 .. +0.18 m, 9.00 x 14.00 m) ---
    b.box((0.0, (SLAB_Y - 0.25) / 2.0, 0.0), (WX, SLAB_Y + 0.25, WZ), m["concrete"], solid=True)
    # Anchor bolt sill strip around perimeter
    b.box((0.0, SLAB_Y + 0.01, 0.0), (WX - 0.30, 0.02, WZ - 0.30), m["concrete_dark"])

    # --- 2. Framed 2x4 Exterior & Interior Stud Walls (Walkable Interior!) ---
    # South Front Wall (+Z = +6.93): open 1.40 x 2.20 m front entry (-2.20) + open 2.80 x 2.30 m garage (+1.80)!
    _stud_wall_x(b, m, S - 0.07, W, E, gaps=[(-2.20, 1.40, 2.20), (1.80, 2.80, 2.30)])
    # North Rear Wall (-Z = -6.93): open 1.60 x 2.10 m patio slider framing (+0.80)
    _stud_wall_x(b, m, N + 0.07, W, E, gaps=[(0.80, 1.60, 2.10)])
    # West (-4.43) & East (+4.43) Stud Walls with framed window openings
    _stud_wall_z(b, m, W + 0.07, N + 0.14, S - 0.14, win_zs=(-4.2, 0.5, 4.4))
    _stud_wall_z(b, m, E - 0.07, N + 0.14, S - 0.14, win_zs=(-4.2, -0.5))
    # Interior central bearing stud wall (z = -0.80, leaving a wide 1.80 m hallway opening at x = -1.6!)
    _stud_wall_x(b, m, -0.80, W + 0.20, E - 0.20, gaps=[(-1.60, 1.80, 2.25)])

    # Partial OSB Plywood Wall Sheathing on West-North Corner & Back Wall (half-finished look!)
    b.box((W - 0.02, SLAB_Y + 1.35, -4.50), (0.04, 2.66, 4.90), m["osb"], solid=True)
    b.box((-2.25, SLAB_Y + 1.35, N - 0.02), (4.40, 2.66, 0.04), m["osb"], solid=True)
    # Single starter strip of white house-wrap on NW corner
    b.box((W - 0.045, SLAB_Y + 1.35, -5.80), (0.02, 2.50, 2.20), m["tyvek"])

    # --- 3. 12 Exposed Triangular Timber Roof Trusses (Spacing 1.25 m) + HALF-SHEATHED OSB Roof Deck! ---
    truss_zs = [N + 0.12 + k * 1.25 for k in range(12)]
    for tz in truss_zs:
        # Bottom chord (ceiling joist)
        b.box((0.0, PLATE_Y + 0.07, tz), (WX + 0.40, 0.14, 0.08), m["pine"])
        # Central king post & 2 angled web braces
        b.box((0.0, (PLATE_Y + RIDGE_Y) / 2.0, tz), (0.10, RIDGE_Y - PLATE_Y, 0.08), m["pine_dark"])
        for sx in (-1, 1):
            b.box((sx * 1.95, PLATE_Y + 0.68, tz), (0.09, 1.30, 0.08), m["pine_dark"])
            # Sloped top rafter chord built with crisp angled beam via slab!
            b.slab([(0.0, tz - 0.04), (sx * (WX / 2.0 + 0.35), tz - 0.04),
                    (sx * (WX / 2.0 + 0.35), tz + 0.04), (0.0, tz + 0.04)] if sx > 0 else
                   [(sx * (WX / 2.0 + 0.35), tz - 0.04), (0.0, tz - 0.04),
                    (0.0, tz + 0.04), (sx * (WX / 2.0 + 0.35), tz + 0.04)],
                   PLATE_Y, RIDGE_Y, m["pine"], solid=False,
                   bottom_y=[RIDGE_Y - 0.14, PLATE_Y - 0.12, PLATE_Y - 0.12, RIDGE_Y - 0.14] if sx > 0 else
                            [PLATE_Y - 0.12, RIDGE_Y - 0.14, RIDGE_Y - 0.14, PLATE_Y - 0.12],
                   top_y=[RIDGE_Y, PLATE_Y + 0.04, PLATE_Y + 0.04, RIDGE_Y] if sx > 0 else
                         [PLATE_Y + 0.04, RIDGE_Y, RIDGE_Y, PLATE_Y + 0.04])
    # Continuous timber ridge board
    b.box((0.0, RIDGE_Y - 0.08, 0.0), (0.10, 0.22, WZ + 0.30), m["pine_dark"])

    # HALF-SHEATHED OSB Roof Decking (covers full West slope -4.8..0 on North half z=-7.1..+1.5 + partial East slope z=-7.1..-1.5!)
    # West sloped OSB deck panel (z = -7.1..+1.6)
    b.slab([(W - 0.35, -7.10), (0.0, -7.10), (0.0, 1.60), (W - 0.35, 1.60)],
           PLATE_Y, RIDGE_Y + 0.06, m["osb"], solid=True,
           bottom_y=[PLATE_Y + 0.04, RIDGE_Y, RIDGE_Y, PLATE_Y + 0.04],
           top_y=[PLATE_Y + 0.09, RIDGE_Y + 0.05, RIDGE_Y + 0.05, PLATE_Y + 0.09])
    # East partial OSB starter course (z = -7.1..-1.8, lower half of roof only -> unmistakable half-sheathed build!)
    b.slab([(1.20, -7.10), (E + 0.35, -7.10), (E + 0.35, -1.80), (1.20, -1.80)],
           PLATE_Y, RIDGE_Y, m["osb"], solid=True,
           bottom_y=[4.70, PLATE_Y + 0.04, PLATE_Y + 0.04, 4.70],
           top_y=[4.75, PLATE_Y + 0.09, PLATE_Y + 0.09, 4.75])

    # --- 4. Banded Stack of Fresh Lumber & Plywood Sheets Beside the Slab (x = +6.40, z = +0.50) ---
    lx, lz = 6.30, 0.50
    for sz in (-1.6, 0.0, 1.6):
        b.box((lx, 0.07, lz + sz), (1.50, 0.14, 0.14), m["pine_dark"], solid=True)
    # Bottom lift: 2x4 framing lumber bundle (1.35 x 0.72 x 4.60 m) with black steel strapping bands
    b.box((lx, 0.50, lz), (1.35, 0.72, 4.60), m["pine"], solid=True)
    for sz in (-1.4, 1.4):
        b.box((lx, 0.50, lz + sz), (1.38, 0.75, 0.06), m["strap_black"])
    # Top lift: stacked 4x8 OSB plywood sheets (1.22 x 0.44 x 2.44 m)
    b.box((lx, 1.08, lz - 0.40), (1.24, 0.44, 2.46), m["osb"], solid=True)
    # Folded blue site tarp draped over one end
    b.box((lx, 1.32, lz - 1.00), (1.28, 0.06, 1.20), m["tarpaulin"])

    # --- 5. Blue Plastic Portable Construction Toilet Beside the Drive (x = +6.55, z = +5.40) ---
    px, pz = 6.55, 5.40
    # Skid base (-0.10..+0.08), blue molded body (1.16 x 1.16 x 2.18 m), translucent white roof dome & vent pipe
    b.box((px, 0.04, pz), (1.24, 0.12, 1.24), m["strap_black"], solid=True)
    b.box((px, 1.18, pz), (1.16, 2.16, 1.16), m["porta_blue"], solid=True)
    b.box((px, 2.30, pz), (1.22, 0.14, 1.22), m["porta_white"], solid=True)
    b.box((px, 1.16, pz + 0.59), (0.76, 1.88, 0.05), m["porta_blue"])
    b.box((px + 0.30, 1.10, pz + 0.63), (0.08, 0.18, 0.06), m["steel"])     # Door handle/latch
    b.box((px - 0.32, 2.52, pz - 0.28), (0.11, 0.44, 0.11), m["porta_white"])  # Roof vent stack

    notes = (
        "Midwest Edge Kit: House Under Construction (`kit_house_frame`, 9.00 x 14.00 m concrete slab, "
        "overall 11.70 x 14.40 x 5.43 m including banded lumber stack and blue portable toilet beside "
        "it; zero on ground at slab middle, foundation to -0.25 m for uneven grass/gravel at any angle). "
        "Walkable framed 2x4 pine stud walls (open 1.40 x 2.20 m front door, open 2.80 x 2.30 m garage "
        "header, partial OSB sheathing & house-wrap), 12 exposed triangular timber roof trusses with "
        "half-sheathed OSB roof decking, banded framing lumber & OSB stack on sleepers, and a molded "
        "blue construction portable toilet with white roof dome & vent stack. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_house_frame", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_house_frame", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)), middle=bl((0.8, 2.4, 0.0)))


if __name__ == "__main__":
    build()
