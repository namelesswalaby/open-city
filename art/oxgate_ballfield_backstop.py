"""Oxgate municipal ballfield angled galvanized pipe and chain-link backstop (oxgate_ballfield_backstop).

Asymmetrical small-town American baseball and softball diamond backstop (~11.7 x 4.2 m, +Z infield front):
  * Central two-bay home-plate screen (4.20 m vertical posts plus 5.30 m forward-angled foul-ball
    overhang hood) with dark-green painted heavy timber base kickboards and open diagonal chain-link
    wire mesh.
  * Longer west (-X) first-base angled wing stepping down to a lower 2.85 m outer foul-line bay with
    an on-deck bat and helmet rack and a blank league-rules sign_panel placard.
  * Shorter east (+X) third-base angled wing ending in a walk-through umpire and groundskeeper
    gateway with its chain-link gate leaf swung open behind the wing, plus an umpire ball bucket.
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
    "pipe_galv": "#9aa3ac",
    "wire_galv": "#b3bcc4",
    "kick_green": "#224a35",
    "wood_bat": "#c89656",
    "helmet_red": "#bd3226",
    "bucket_blue": "#2e638c",
    "concrete": "#9a968e",
    "steel_dark": "#343a40",
    "sign_panel": "#f2eee2",
}


def add_panel_mesh(b, p0, p1, y0, y1, wire_mat, thick=0.020, step=0.52):
    """Open diagonal diamond wire lattice between 2D ground points p0=(x0,z0) and p1=(x1,z1)."""
    x0, z0 = p0
    x1, z1 = p1
    span = math.hypot(x1 - x0, z1 - z0)
    if span < 0.2:
        return
    ux, uz = (x1 - x0) / span, (z1 - z0) / span
    h = y1 - y0
    t = -h
    while t < span + 0.01:
        u0 = max(0.0, -t)
        u1 = min(h, span - t)
        if u1 - u0 > 0.14:
            a_up = (x0 + ux * (t + u0), y0 + u0, z0 + uz * (t + u0))
            b_up = (x0 + ux * (t + u1), y0 + u1, z0 + uz * (t + u1))
            b.beam(a_up, b_up, thick, thick, wire_mat)
            a_dn = (x0 + ux * (t + u0), y1 - u0, z0 + uz * (t + u0))
            b_dn = (x0 + ux * (t + u1), y1 - u1, z0 + uz * (t + u1))
            b.beam(a_dn, b_dn, thick, thick, wire_mat)
        t += step


def add_hood_mesh(b, b0, b1, t0, t1, wire_mat, pipe_mat):
    """Angled overhead foul-ball hood bay between bottom-rail points b0,b1 and top-lip points t0,t1."""
    b.beam(b0, t0, 0.075, 0.075, pipe_mat, solid=True)
    b.beam(b1, t1, 0.075, 0.075, pipe_mat, solid=True)
    b.beam(t0, t1, 0.075, 0.075, pipe_mat, solid=True)
    # Mid purlin + 5 longitudinal rafters + cross wires
    m0 = tuple((b0[i] + t0[i]) * 0.5 for i in range(3))
    m1 = tuple((b1[i] + t1[i]) * 0.5 for i in range(3))
    b.beam(m0, m1, 0.045, 0.045, pipe_mat, solid=True)
    steps = 6
    for k in range(1, steps):
        f = k / float(steps)
        pa = tuple(b0[i] + (b1[i] - b0[i]) * f for i in range(3))
        pb = tuple(t0[i] + (t1[i] - t0[i]) * f for i in range(3))
        b.beam(pa, pb, 0.022, 0.022, wire_mat)
    for k in range(1, 4):
        f = k / 4.0
        pa = tuple(b0[i] + (t0[i] - b0[i]) * f for i in range(3))
        pb = tuple(b1[i] + (t1[i] - b1[i]) * f for i in range(3))
        b.beam(pa, pb, 0.022, 0.022, wire_mat)


def add_kick_and_wall_hit(b, p0, p1, top_y, kick_mat):
    """Green painted heavy timber base kickboard (y = 0.04..0.68) plus invisible solid fence collider."""
    mx, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
    b.beam((p0[0], 0.20, p0[1]), (p1[0], 0.20, p1[1]), 0.09, 0.30, kick_mat, solid=True)
    b.beam((p0[0], 0.52, p0[1]), (p1[0], 0.52, p1[1]), 0.09, 0.30, kick_mat, solid=True)
    # Invisible full-height solid wall collider for this bay
    b.beam((p0[0], top_y * 0.5, p0[1]), (p1[0], top_y * 0.5, p1[1]), 0.12, top_y, kick_mat, solid=True, seen=False)


def build():
    oc.reset()
    shiny = ("pipe_galv", "wire_galv", "helmet_red", "bucket_blue")
    m = {k: oc.mat(k, v, rough=0.32 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_ballfield_backstop")
    b.first = m["pipe_galv"]

    # Asymmetrical post polyline from West (-X, 1st-base side) to East (+X, 3rd-base side):
    # P0: outer stepped-down west wing post (-5.75, +1.35), height 2.85 m (no hood)
    # P1: main west wing post              (-4.35, +0.20), height 4.20 m (hood starts)
    # P2: west home-plate corner post      (-2.45, -1.35), height 4.20 m (hood)
    # P3: center home-plate post           ( 0.00, -1.35), height 4.20 m (hood)
    # P4: east home-plate corner post      (+2.45, -1.35), height 4.20 m (hood)
    # P5: east wing hinge post             (+4.55, +0.35), height 4.20 m (hood ends)
    # P6: east walk-through latch post     (+5.65, +1.25), height 2.25 m (open 1.42 m clear gateway P5..P6!)
    posts = [
        (-5.75, 1.35, 2.85),
        (-4.35, 0.20, 4.20),
        (-2.45, -1.35, 4.20),
        (0.00, -1.35, 4.20),
        (2.45, -1.35, 4.20),
        (4.55, 0.35, 4.20),
        (5.65, 1.25, 2.25),
    ]

    # --- 1. Galvanized Pipe Posts & Sunken Concrete Footing Collars ---
    for px, pz, ph in posts:
        b.box((px, -0.13, pz), (0.32, 0.34, 0.32), m["concrete"], solid=True)
        b.box((px, ph * 0.5, pz), (0.11, ph, 0.11), m["pipe_galv"], solid=True)
        b.box((px, ph + 0.03, pz), (0.14, 0.06, 0.14), m["steel_dark"])

    # Rear diagonal pipe brace struts behind main home-plate posts P2 and P4
    for px, pz, bx_off in ((-2.45, -1.35, -0.30), (2.45, -1.35, 0.30)):
        b.box((px + bx_off, -0.13, pz - 1.15), (0.28, 0.34, 0.28), m["concrete"], solid=True)
        b.beam((px + bx_off, 0.02, pz - 1.15), (px, 2.65, pz), 0.08, 0.08, m["pipe_galv"], solid=True)

    # --- 2. Closed Fence Bays (P0..P1 stepped-down 2.85 m, and P1..P2..P3..P4..P5 full 4.20 m) ---
    bays = [
        ((posts[0][0], posts[0][1]), (posts[1][0], posts[1][1]), 2.85),
        ((posts[1][0], posts[1][1]), (posts[2][0], posts[2][1]), 4.20),
        ((posts[2][0], posts[2][1]), (posts[3][0], posts[3][1]), 4.20),
        ((posts[3][0], posts[3][1]), (posts[4][0], posts[4][1]), 4.20),
        ((posts[4][0], posts[4][1]), (posts[5][0], posts[5][1]), 4.20),
    ]
    for p0, p1, top_h in bays:
        add_kick_and_wall_hit(b, p0, p1, top_h, m["kick_green"])
        # Horizontal galvanized mid-rail(s) and top rail
        b.beam((p0[0], 0.71, p0[1]), (p1[0], 0.71, p1[1]), 0.06, 0.06, m["pipe_galv"])
        b.beam((p0[0], 2.42, p0[1]), (p1[0], 2.42, p1[1]), 0.065, 0.065, m["pipe_galv"])
        b.beam((p0[0], top_h - 0.03, p0[1]), (p1[0], top_h - 0.03, p1[1]), 0.075, 0.075, m["pipe_galv"])
        add_panel_mesh(b, p0, p1, 0.74, 2.39, m["wire_galv"])
        if top_h > 3.0:
            add_panel_mesh(b, p0, p1, 2.45, top_h - 0.06, m["wire_galv"])
        else:
            add_panel_mesh(b, p0, p1, 2.45, top_h - 0.06, m["wire_galv"], step=0.44)

    # --- 3. Forward-Cantilevered Foul-Ball Overhang Hood across P1..P2..P3..P4..P5 ---
    # Hood tips project ~1.35 m toward home plate (+Z / inward to infield) at y = 5.28 m
    hood_tips = [
        (-3.55, 5.28, 1.15),   # above P1
        (-1.95, 5.28, 0.05),   # above P2
        (0.00, 5.28, 0.12),    # above P3
        (1.95, 5.28, 0.05),    # above P4
        (3.72, 5.28, 1.28),    # above P5
    ]
    hood_bases = [(posts[i][0], 4.20, posts[i][1]) for i in range(1, 6)]
    for i in range(4):
        add_hood_mesh(b, hood_bases[i], hood_bases[i + 1], hood_tips[i], hood_tips[i + 1], m["wire_galv"], m["pipe_galv"])

    # --- 4. East (+X) Walk-Through Groundskeeper Gateway (P5..P6 open; gate leaf swung back outside!) ---
    # Overhead transom pipe at y = 2.25 m above gateway (clear headroom 2.21 m, clear width 1.30 m!)
    b.beam((4.55, 2.22, 0.35), (5.65, 2.22, 1.25), 0.075, 0.075, m["pipe_galv"], solid=True)
    # Gate leaf (1.28 m wide x 2.05 m tall) swung open backward (-Z/+X) from P5 to (5.45, -0.45)
    gp0, gp1 = (4.60, 0.31), (5.48, -0.48)
    b.beam((gp0[0], 0.12, gp0[1]), (gp1[0], 0.12, gp1[1]), 0.06, 0.06, m["pipe_galv"], solid=True)
    b.beam((gp0[0], 2.08, gp0[1]), (gp1[0], 2.08, gp1[1]), 0.06, 0.06, m["pipe_galv"], solid=True)
    b.box((gp1[0], 1.10, gp1[1]), (0.06, 2.02, 0.06), m["pipe_galv"], solid=True)
    add_panel_mesh(b, gp0, gp1, 0.15, 2.05, m["wire_galv"], step=0.42)
    b.beam((gp0[0], 1.10, gp0[1]), (gp1[0], 1.10, gp1[1]), 0.08, 1.96, m["pipe_galv"], solid=True, seen=False)

    # --- 5. Asymmetrical Small-Town Ballfield Details (Bat/Helmet Rack, Rules Board & Umpire Bucket) ---
    # West outer wing (-X): welded steel bat & batting-helmet shelf + blank rules sign_panel
    b.beam((-4.65, 1.15, 0.56), (-5.50, 1.15, 1.26), 0.28, 0.06, m["steel_dark"], solid=True)
    for bx_bat, bz_bat in ((-4.88, 0.78), (-5.18, 1.02)):
        b.beam((bx_bat, 0.24, bz_bat + 0.06), (bx_bat + 0.04, 1.12, bz_bat - 0.02), 0.055, 0.055, m["wood_bat"])
    # Two red batting helmets resting on the rack shelf
    for hx_h, hz_h in ((-4.85, 0.72), (-5.32, 1.10)):
        b.box((hx_h, 1.26, hz_h), (0.24, 0.18, 0.26), m["helmet_red"], solid=True)

    # Blank field-rules sign_panel mounted on outer face of west wing
    b.beam((-4.80, 1.72, 0.45), (-5.52, 1.72, 1.04), 0.06, 0.62, m["kick_green"])
    b.beam((-4.83, 1.72, 0.41), (-5.49, 1.72, 0.96), 0.04, 0.48, m["sign_panel"])

    # Umpire's blue ball bucket behind east corner post (x = +2.85, z = -1.68)
    b.seen.disc(bl((2.85, 0.24, -1.68)), 0.19, 0.44, m["bucket_blue"], axis="z", sides=10)
    b.seen.disc(bl((2.85, 0.47, -1.68)), 0.20, 0.05, m["sign_panel"], axis="z", sides=10)
    b.box((2.85, 0.24, -1.68), (0.24, 0.44, 0.24), m["bucket_blue"], solid=True, seen=False)

    notes = (
        "Oxgate municipal ballfield diamond backstop (oxgate_ballfield_backstop, asymmetrical 11.5 x 3.4 m "
        "span, 5.31 m hood height, +Z infield front): angled galvanized steel-pipe and open chain-link "
        "home-plate screen with forward foul-ball hood and painted green heavy timber kickboards, paired "
        "with a longer stepped-down west wing holding an on-deck bat and batting-helmet rack and blank "
        "sign_panel rules board, plus a shorter east wing with a walk-through groundskeeper gateway and "
        "swung-open gate leaf and umpire ball bucket. Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_ballfield_backstop", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_ballfield_backstop", record["size_m"])
    return record


if __name__ == "__main__":
    build()
