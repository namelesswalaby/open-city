"""The painted Oxgate Beepis Cereal Works boiler house: today's `oxgate_beepis_boiler_house` (98.4 x 34.1 x 20.0 m
footprint) drawn the painted way on `oc_trade` and `oc_shape`.

Warm weathered Midwestern industrial brick with seven semicircular-arched steel-sash boiler windows along both long
faces (glowing warm from the furnace aisle at night), dressed limestone sills, arch rings and keystones, clerestory
monitor glazing, the name on cream fascia boards, East coal pit, elevated steel coal bunker, inclined corrugated conveyor and
flue breeching duct, and West aluminum-jacketed insulated steam main on its steel trestle gantry.

Run with:  python3 art/build.py oxgate_beepis_boiler_house_painted
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

BRICK, BRICK_DARK, MORTAR = "#864135", "#642f25", "#966154"
LIMESTONE, CONCRETE, ROOF = "#cbc3b3", "#969288", "#3d4146"
STEEL, STEEL_LIGHT, STEEL_DARK = "#495057", "#798189", "#2d3238"
PIPE, COAL, DOOR, PANEL = "#bcc0c4", "#232528", "#3f474f", "#efe9dd"

HX0, HX1 = -42.5, 25.5
HCX = (HX0 + HX1) / 2.0
HW = HX1 - HX0          # 68.0 m
HZ0, HZ1 = -16.5, 16.5
HD = HZ1 - HZ0          # 33.0 m
H_WALL = 16.20
PIPE_Z = -0.75


def brick_wall(r, scale_x=2.4, scale_y=1.6):
    r.blocks(BRICK, 0.48, 0.18, 0.024, MORTAR, vary=0.045,
             tints=("#7d3c31", "#8f473a", "#78382e", "#8b4538"), chance=0.32, lip=0.04)
    r.mottle(scale_x, scale_y, 0.075)


def industrial_wear(r, coal_east=0.0, runs=10):
    """Big soft boiler-house grime first, coal-dust drift toward the bunker end, fine grit last and faint."""
    r.shade((1 - op.ramp(r.Y, 0.0, 3.0)) * (0.4 + 0.6 * r.noise(1.6, 1.0)), "#3b2c22", 0.50)
    r.shade(op.ramp(r.Y, r.mh - 1.4, r.mh) * (0.45 + 0.55 * r.noise(1.8, 0.6)), op.SOOT, 0.36)
    if coal_east != 0.0:
        t = (r.X / r.mw) if coal_east > 0 else (1.0 - r.X / r.mw)
        r.shade(op.ramp(t, 0.58, 1.0) * (0.45 + 0.55 * r.noise(2.2, 1.6)), "#1d1e20", 0.38)
    for _ in range(runs):
        x = float(r.rng.uniform(0.04, 0.96) * r.mw)
        r.drip(x, r.mh - 0.15, float(r.rng.uniform(1.5, 4.8)), float(r.rng.uniform(0.16, 0.42)), "#42362d", 0.34)
    r.mottle(0.18, 0.18, 0.025, warm=False)


def arched_boiler_window(r, cx, y0=2.40, y_spring=9.90, half=2.30, warm_fire=0.55, patched=False):
    """Semicircular-arched steel-sash industrial window (y in wall coords above y=1.20 plinth)."""
    # Limestone arch ring (voussoirs), keystone & projecting sill
    ring_o = (r.box(cx - half - 0.34, y0, cx + half + 0.34, y_spring)
              + r.oval(cx, y_spring, half + 0.34, half + 0.34) * r.box(cx - half - 0.4, y_spring, cx + half + 0.4, y_spring + half + 0.4)).clip(0, 1)
    opening = (r.box(cx - half, y0, cx + half, y_spring)
               + r.oval(cx, y_spring, half, half) * r.box(cx - half, y_spring, cx + half, y_spring + half + 0.05)).clip(0, 1)
    r.fill(LIMESTONE, ring_o * (1 - opening))
    for k in range(1, 10):
        ang = math.pi * k / 10
        r.shade(r.line(cx + math.cos(ang) * half, y_spring + math.sin(ang) * half,
                       cx + math.cos(ang) * (half + 0.34), y_spring + math.sin(ang) * (half + 0.34), 0.05) * ring_o, "#5c5448", 0.55)
    # Keystone
    r.fill(op.mix(LIMESTONE, "#ffffff", 0.12), r.box(cx - 0.34, y_spring + half - 0.04, cx + 0.34, y_spring + half + 0.48))
    r.raised(cx - 0.34, y_spring + half - 0.04, cx + 0.34, y_spring + half + 0.48, 0.05)
    # Sill & drip stain
    r.fill(LIMESTONE, r.box(cx - half - 0.24, y0 - 0.28, cx + half + 0.24, y0))
    r.shade(r.box(cx - half - 0.18, y0 - 0.46, cx + half + 0.18, y0 - 0.28), "#3d3128", 0.48)

    # Recessed dark steel frame & glowing industrial glass
    r.fill("#172129", opening)
    # Warm furnace glow deeper near bottom, smoky blue-gray higher up
    h_tot = (y_spring + half) - y0
    t_up = np.clip((r.Y - y0) / h_tot, 0, 1)
    r.fill("#283b48", opening * op.ramp(t_up, 0.25, 0.95), 0.85)
    r.light(opening * (1 - op.ramp(t_up, 0.0, 0.72)) * (0.55 + 0.45 * r.noise(0.9, 0.9)), "#ffb464", warm_fire * 0.52)
    r.light(opening * r.oval(cx - 0.5, y0 + 2.4, 1.4, 2.2, 0.8), "#ffd89e", warm_fire * 0.30)
    if patched:
        # One sheet-metal repaired pane in the lower corner (lived-in asymmetric flaw)
        r.fill(STEEL, r.box(cx + 0.78, y0 + 0.06, cx + 1.50, y0 + 1.80) * opening)

    # Heavy steel sash mullions & transoms + fanlight radial bars
    for mx in (-1.50, -0.75, 0.0, 0.75, 1.50):
        w_bar = 0.11 if mx in (-1.50, 0.0, 1.50) else 0.055
        r.fill(STEEL_DARK, r.box(cx + mx - w_bar / 2, y0, cx + mx + w_bar / 2, y_spring + half) * opening)
    for my in (y0 + 1.80, y0 + 3.60, y0 + 5.40, y0 + 6.90, y_spring):
        h_bar = 0.11 if my == y_spring else 0.07
        r.fill(STEEL_DARK, r.box(cx - half, my - h_bar / 2, cx + half, my + h_bar / 2) * opening)
    for ang_d in (35, 90, 145):
        ang = math.radians(ang_d)
        r.fill(STEEL_DARK, r.line(cx, y_spring, cx + math.cos(ang) * half, y_spring + math.sin(ang) * half, 0.06) * opening)

    # Register lit window rectangle for night mask
    # (to the top of the arch: arch_lights() rounds it in the list the game reads)
    op.glows(r, cx - half + 0.12, y0 + 0.10, cx + half - 0.12, y_spring + half - 0.12)


def arch_lights(name):
    """Rounds the arched windows' tops in art/data/<name>_lit.json: strips as wide as the glass is there, under the window's one
    number, so they light together. One box for each left the top dark, or lit the brick at its corners."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", name + "_lit.json")
    text = open(path, encoding="utf-8").read()
    data = json.loads(text)
    lit = data["models"][name]["lit"]
    out = []
    for n, (x0, y0, x1, y1) in enumerate(lit["windows"]):
        if (y1 - y0) < 1.9 * (x1 - x0):                                          # (a plain window, or the long clerestory)
            out.append([x0, y0, x1, y1, n + 1])
            continue
        rad, mid = (x1 - x0) / 2, (x0 + x1) / 2
        out.append([x0, round(y0 + rad), x1, y1, n + 1])
        cuts = [0.0, 0.25, 0.45, 0.62, 0.76, 0.87, 0.95]                         # up the arch, as shares of its height
        for a, b in zip(cuts, cuts[1:]):
            wide = rad * math.sqrt(1 - b * b)
            out.append([round(mid - wide), round(y0 + rad * (1 - b)), round(mid + wide), round(y0 + rad * (1 - a)), n + 1])
    rows = ",\n".join("          " + json.dumps(q) for q in out)
    text = text[:text.index('"windows": [')] + '"windows": [\n' + rows + "\n        ]\n      }\n    }\n  }\n}\n"
    open(path, "w", encoding="utf-8", newline="\n").write(text)


def paint_long_wall(r, is_south):
    """68.0 m x 15.0 m brick boiler wall (y = 1.20..16.20)."""
    brick_wall(r, 3.8, 2.0)
    # 7 arched windows at bay centers: HX0 + 7.0 + i * 9.0 -> local x from HX0 is 7.0 + i * 9.0
    for i in range(7):
        wx_world = HX0 + 7.0 + i * 9.0
        u = (wx_world - HX0) if is_south else (HX1 - wx_world)
        warm = 0.42 + 0.26 * ((i * 3 + (1 if is_south else 2)) % 4) / 3.0
        arched_boiler_window(r, u, warm_fire=warm, patched=(is_south and i == 5))
    # Corbelled brick frieze under limestone cornice
    r.fill(BRICK_DARK, r.box(0, r.mh - 0.42, r.mw, r.mh))
    for k in range(int(r.mw / 0.60)):
        r.shade(r.box(k * 0.60, r.mh - 0.62, k * 0.60 + 0.30, r.mh - 0.42), "#2a1612", 0.45)
    # Shadow behind centered sign panel
    su = (HCX - HX0) if is_south else (HX1 - HCX)
    r.shade(r.box(su - 9.15, 13.05, su + 9.15, 14.65), "#1d120e", 0.50)
    industrial_wear(r, coal_east=(1.0 if is_south else -1.0), runs=14)


def paint_west_wall(r):
    """West Mill Street gable/end wall (33.0 x 15.0 m, z = -16.5..+16.5 -> u = 0..33.0)."""
    brick_wall(r, 2.6, 1.8)
    # Grade-level double industrial service door at z = -10.5 -> u = 6.0 (wall starts at y=1.20, door cut/painted down)
    # Notice plinth is interrupted around z = -10.5, so we also paint upper door leaf & limestone lintel here,
    # and a dedicated 3D door leaf box covers y = 0.04..4.04!
    du = -10.5 - HZ0  # 6.0
    r.fill(LIMESTONE, r.box(du - 2.15, 2.84, du + 2.15, 3.16))
    r.fill(DOOR, r.box(du - 1.90, 0.0, du + 1.90, 2.84))
    r.raised(du - 1.76, 0.04, du - 0.06, 2.74, 0.05, sunk=True)
    r.raised(du + 0.06, 0.04, du + 1.76, 2.74, 0.05, sunk=True)
    # Steam pipe wall penetration collar at z = -0.75 -> u = 15.75, y_world = 7.0 (local y = 5.80) and 5.7 (local 4.50)
    pu = PIPE_Z - HZ0  # 15.75
    for py, rad in ((5.80, 0.88), (4.50, 0.50)):
        r.shade(r.oval(pu, py, rad + 0.14, rad + 0.18), "#1e1a18", 0.60)
        r.fill(STEEL_DARK, r.oval(pu, py, rad, rad))
        r.drip(pu, py - rad, 1.8, 0.28, op.RUST, 0.48)
    # Two high round-headed or rectangular boiler-aisle vents on the upper south half (u = 22.5, 27.5)
    for vu in (22.5, 27.5):
        r.fill(LIMESTONE, r.box(vu - 1.35, 8.20, vu + 1.35, 8.44))
        ot.glazing(r, vu - 1.20, 8.44, vu + 1.20, 12.10, panes=2, frame=STEEL_DARK, lit=True)
    r.fill(BRICK_DARK, r.box(0, r.mh - 0.42, r.mw, r.mh))
    industrial_wear(r, runs=8)


def paint_east_wall(r):
    """East coal-yard end wall (33.0 x 15.0 m, seen from +X: left is +Z=+16.5, right is -Z=-16.5 -> u = HZ1 - z)."""
    brick_wall(r, 2.6, 1.8)
    # Flue breeching collar at z = +0.75 -> u = 15.75, y_world = 4.2..7.4 -> local y = 3.0..6.2
    fu = HZ1 - 0.75
    r.fill(STEEL_DARK, r.box(fu - 2.0, 2.85, fu + 2.0, 6.35))
    r.shade(r.oval(fu, 6.6, 2.4, 1.5, 0.8), op.SOOT, 0.65)
    # Coal bunker shadow & coal-chute framing at z = -11..-3 -> u = 19.5..27.5
    r.shade(r.box(19.2, 6.4, 27.8, 14.2), "#151618", 0.55)
    # Upper south window away from bunker (z = +9.5 -> u = 7.0)
    r.fill(LIMESTONE, r.box(5.65, 8.20, 8.35, 8.44))
    ot.glazing(r, 5.80, 8.44, 8.20, 12.10, panes=2, frame=STEEL_DARK, lit=True)
    r.fill(BRICK_DARK, r.box(0, r.mh - 0.42, r.mw, r.mh))
    r.shade(r.box(16.0, 0.0, 33.0, r.mh) * (0.4 + 0.6 * r.noise(2.0, 1.5)), "#1b1c1e", 0.35)
    industrial_wear(r, runs=9)


def paint(s, st):
    p = {}
    p["south"] = r = ot.block(s, "south boiler wall", HW, H_WALL - 1.20, px=14.8)
    paint_long_wall(r, is_south=True)
    p["north"] = r = ot.block(s, "north boiler wall", HW, H_WALL - 1.20, px=14.8)
    paint_long_wall(r, is_south=False)
    p["west"] = r = ot.block(s, "west mill street wall", HD, H_WALL - 1.20, px=18)
    paint_west_wall(r)
    p["east"] = r = ot.block(s, "east coal yard wall", HD, H_WALL - 1.20, px=18)
    paint_east_wall(r)

    # Clerestory monitor side (58.0 x 2.70 m): corrugated steel + continuous lit clerestory sash
    p["monitor"] = r = ot.block(s, "clerestory monitor", 58.0, 2.70, px=16)
    r.fill(STEEL)
    for k in range(int(58.0 / 0.35)):
        r.shade(r.box(k * 0.35, 0, k * 0.35 + 0.12, 2.70), "#25292e", 0.32)
    ot.glazing(r, 1.0, 0.62, 57.0, 2.08, panes=14, frame=STEEL_DARK, lit=True)
    r.shade(r.box(0, 2.35, 58.0, 2.70), "#1b1e22", 0.48)

    # Service door on West Mill Street (3.80 x 4.00 m): heavy steel double leaf + wicket personnel door
    p["door"] = r = ot.block(s, "west service door", 3.80, 4.00, px=36)
    r.fill(DOOR)
    r.mottle(0.6, 0.9, 0.09, warm=False)
    r.raised(0.14, 0.08, 1.84, 3.86, 0.06, sunk=True)
    r.raised(1.96, 0.08, 3.66, 3.86, 0.06, sunk=True)
    # Inset personnel wicket door in right leaf + small wired-glass vision pane
    r.raised(2.25, 0.08, 3.25, 2.18, 0.04)
    op.pane(r, 2.48, 1.38, 3.02, 1.92, lights=False)
    r.fill("#c59c34", r.box(0.08, 0.0, 3.72, 0.12), 0.75)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.65), op.SOOT, 0.45)

    # Cream industrial sign panel (18.0 x 1.40 m): recessed molding, corner bolts, faint rust runs, and whose it is
    p["sign"] = r = ot.block(s, "blank sign panel", 18.0, 1.40, px=24)
    r.fill(PANEL)
    r.mottle(1.8, 0.4, 0.07)
    r.fill(STEEL_DARK, r.box(0, 0, 18.0, 0.09) + r.box(0, 1.31, 18.0, 1.40)
           + r.box(0, 0, 0.10, 1.40) + r.box(17.90, 0, 18.0, 1.40))
    r.raised(0.18, 0.16, 17.82, 1.24, 0.05, sunk=True)
    for bx in (0.45, 6.0, 12.0, 17.55):
        for by in (0.24, 1.16):
            r.fill(STEEL, r.oval(bx, by, 0.05, 0.05))
            r.drip(bx, by - 0.05, 0.22, 0.05, op.RUST, 0.35)
    r.letters("BEEPIS CEREAL WORKS", 9.0, 0.36, 0.68, "#7a2f26", thick=0.22, thin=0.14, gap=0.26, serif=False)

    # Steel coal bunker & flue breeching plates: riveted dark boiler-plate steel with rust & coal dust
    p["bunker"] = r = ot.block(s, "coal bunker steel", 8.0, 7.20, px=20)
    r.fill(STEEL)
    r.mottle(1.2, 1.0, 0.11, warm=False)
    for sx in (2.0, 4.0, 6.0):
        r.shade(r.box(sx - 0.05, 0, sx + 0.05, 7.20), "#1f2328", 0.55)
    for sy in (1.8, 3.6, 5.4):
        r.shade(r.box(0, sy - 0.04, 8.0, sy + 0.04), "#1f2328", 0.50)
    r.fill(op.RUST, op.ramp(r.noise(0.7, 0.5), 0.56, 0.82), 0.45)
    r.shade(1 - op.ramp(r.Y, 0.0, 2.2), "#161719", 0.48)

    p["conveyor"] = r = ot.block(s, "conveyor gallery", 16.9, 1.80, px=18)
    r.fill(STEEL_LIGHT)
    for k in range(int(16.9 / 0.28)):
        r.shade(r.box(k * 0.28, 0, k * 0.28 + 0.10, 1.80), STEEL, 0.40)
    for wx in (2.8, 7.8, 12.8):
        op.pane(r, wx, 0.72, wx + 1.40, 1.36, lights=False)
    r.fill(op.RUST, (1 - op.ramp(r.Y, 0.0, 0.5)) * op.ramp(r.noise(0.6, 0.3), 0.55, 0.80), 0.45)

    p["flue"] = r = ot.block(s, "flue breeching", 23.7, 3.20, px=16)
    r.fill(STEEL_DARK)
    r.mottle(1.8, 0.8, 0.12, warm=False)
    for sx in range(2, 23, 3):
        r.fill(STEEL, r.box(sx - 0.08, 0, sx + 0.08, 3.20))
        r.shade(r.box(sx + 0.08, 0, sx + 0.18, 3.20), "#121417", 0.60)
    r.fill(op.RUST, op.ramp(r.noise(0.9, 0.5), 0.54, 0.80), 0.48)

    p["pipe"] = r = ot.block(s, "insulated steam pipe", 7.0, 1.15, px=28)
    r.fill(PIPE)
    r.mottle(0.8, 0.3, 0.07, warm=False)
    # Aluminum jacketing bands & expansion collar shadow
    for jx in (1.1, 2.3, 3.5, 4.7, 5.9):
        r.shade(r.box(jx - 0.03, 0, jx + 0.03, 1.15), "#545a60", 0.65)
        r.light(r.box(jx + 0.03, 0, jx + 0.08, 1.15), "#eef2f5", 0.35)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.38), "#5a6066", 0.45)

    p["pilaster"] = r = ot.block(s, "brick pilaster", 1.10, 15.0, px=18)
    brick_wall(r, 0.6, 1.6)
    r.shade(r.box(0, 0, 1.10, 15.0), "#4a241c", 0.24)
    industrial_wear(r, runs=2)

    p["plinth"] = r = ot.block(s, "concrete plinth", 12.0, 1.25, px=24)
    r.fill(CONCRETE)
    r.mottle(1.4, 0.4, 0.12, warm=False)
    for jx in (3.0, 6.0, 9.0):
        r.shade(r.box(jx, 0, jx + 0.05, 1.25), "#58554e", 0.6)
    r.shade(1 - op.ramp(r.Y, 0.0, 0.45), "#3e372e", 0.50)

    p["roof"] = r = ot.block(s, "tar roof", 34.0, 16.5, px=8)
    r.fill(ROOF)
    r.mottle(3.5, 2.5, 0.14, warm=False)
    for sy in range(2, 16, 2):
        r.shade(r.box(0, sy, 34.0, sy + 0.10), "#222528", 0.45)

    p["coal"] = r = ot.block(s, "coal heap", 7.6, 8.4, px=16)
    r.fill(COAL)
    r.mottle(0.45, 0.45, 0.22, warm=False)
    r.light(op.ramp(r.noise(0.25, 0.25), 0.62, 0.88), "#565b62", 0.30)

    p["limestone"] = ot.flat(s, "limestone coping", LIMESTONE, 0.10)
    p["parapet"] = ot.flat(s, "dark brick parapet", BRICK_DARK, 0.12)
    p["steel_d"] = ot.flat(s, "dark steel", STEEL_DARK, 0.10)
    p["steel_m"] = ot.flat(s, "medium steel", STEEL, 0.10)
    p["conc_f"] = ot.flat(s, "plain concrete", CONCRETE, 0.12)
    return p


def add_conveyor(t, p, far):
    """Inclined enclosed coal conveyor from coal pit (42.5, 3.40, -7.0) up to bunker top (29.5, 14.20, -7.0)."""
    ax, ay, bx, by = 42.5, 3.40, 29.5, 14.20
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L * 0.90, (ax - bx) / L * 0.90   # upward perpendicular half-height (0.90 m)
    ab = (ax - nx, ay - ny)
    at = (ax + nx, ay + ny)
    bb = (bx - nx, by - ny)
    bt = (bx + nx, by + ny)
    z0, z1 = -7.90, -6.10
    r = p["conveyor"]
    sh.shape(t, r, [(bb[0], bb[1], z1), (ab[0], ab[1], z1), (at[0], at[1], z1), (bt[0], bt[1], z1)],
             [(0, 0), (L, 0), (L, 1.8), (0, 1.8)])
    sh.shape(t, r, [(ab[0], ab[1], z0), (bb[0], bb[1], z0), (bt[0], bt[1], z0), (at[0], at[1], z0)],
             [(0, 0), (L, 0), (L, 1.8), (0, 1.8)])
    sh.shape(t, p["steel_m"], [(bt[0], bt[1], z1), (at[0], at[1], z1), (at[0], at[1], z0), (bt[0], bt[1], z0)],
             [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
    if not far:
        sh.shape(t, p["steel_d"], [(ab[0], ab[1], z1), (bb[0], bb[1], z1), (bb[0], bb[1], z0), (ab[0], ab[1], z0)],
                 [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])
        sh.shape(t, p["steel_d"], [(bb[0], bb[1], z0), (bb[0], bb[1], z1), (bt[0], bt[1], z1), (bt[0], bt[1], z0)],
                 [(0, 0), (1, 0), (1, 0.7), (0, 0.7)])


def model(t, p, st, far):
    # 1. Foundation plinth (x = -42.8..25.8, y = 0..1.20, z = -16.8..16.8) & main brick hall (y = 1.20..16.20)
    t.box((HCX, 0.60, 0.0), (HW + 0.60, 1.20, HD + 0.60), p["plinth"],
          sides="SNEW" if far else "SNEWU", per={"U": p["conc_f"]})
    t.face("south", HX0, HX1, 1.20, H_WALL, HZ1, p["south"], whole=True)
    t.face("north", HX0, HX1, 1.20, H_WALL, HZ0, p["north"], whole=True)
    t.face("west", HZ0, HZ1, 1.20, H_WALL, HX0, p["west"], whole=True)
    t.face("east", HZ0, HZ1, 1.20, H_WALL, HX1, p["east"], whole=True)

    # Projecting limestone cornice belt (y = 16.20..16.68) + dark brick parapet (y = 16.68..17.50) & roof
    if far:
        t.box((HCX, 16.85, 0.0), (HW + 0.40, 1.30, HD + 0.40), p["parapet"], sides="SNEWU", per={"U": p["roof"]})
    else:
        t.box((HCX, 16.44, 0.0), (HW + 0.50, 0.48, HD + 0.50), p["limestone"], sides="SNEWUD")
        t.box((HCX, 17.09, 0.0), (HW, 0.82, HD), p["parapet"], sides="SNEW")
        ot.parapet(t, p, HX0, HX1, HZ0, HZ1, 16.76, 17.50, 0.64, p["roof"], p["parapet"], p["limestone"])

    # Clerestory roof monitor (x = -37.5..20.5, y = 16.70..19.20, z = -5.5..5.5) + overhanging cap
    t.box((HCX, 17.95, 0.0), (HW - 10.0, 2.50, 11.0), p["monitor"],
          sides="SNEWU" if far else "SNEW",
          per={"E": p["steel_m"], "W": p["steel_m"], "U": p["roof"]})
    if not far:
        t.box((HCX, 19.35, 0.0), (HW - 9.0, 0.30, 11.8), p["roof"], sides="SNEWUD",
              per={"S": p["steel_d"], "N": p["steel_d"], "E": p["steel_d"], "W": p["steel_d"], "D": p["steel_d"]})

    # 2. Pilasters along both long faces, West Mill Street service door & blank sign panels (near only)
    if not far:
        for i in range(8):
            px = HX0 + 2.5 + i * 9.0
            t.box((px, (1.20 + H_WALL) / 2.0, HZ1 + 0.22), (1.10, H_WALL - 1.20, 0.44), p["pilaster"], sides="SEW")
            t.box((px, (1.20 + H_WALL) / 2.0, HZ0 - 0.22), (1.10, H_WALL - 1.20, 0.44), p["pilaster"], sides="NEW")
        # West grade-level service door leaf, limestone lintel & concrete threshold pad (z = -10.5)
        t.box((HX0 - 0.32, 2.04, -10.50), (0.24, 4.00, 3.80), p["door"], sides="SNWU",
              per={"S": p["steel_d"], "N": p["steel_d"], "U": p["steel_d"]})
        t.box((HX0 - 0.38, 4.18, -10.50), (0.34, 0.28, 4.20), p["limestone"], sides="SNWUD")
        t.box((HX0 - 0.70, 0.04, -10.50), (1.00, 0.08, 4.40), p["conc_f"], sides="SNWU")
        # Blank cream sign panels proud of pilasters on +Z and -Z
        t.box((HCX, 15.10, HZ1 + 0.48), (18.0, 1.40, 0.14), p["sign"], sides="SEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})
        t.box((HCX, 15.10, HZ0 - 0.48), (18.0, 1.40, 0.14), p["sign"], sides="NEWUD",
              per={"E": p["steel_d"], "W": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})

    # 3. East coal yard: concrete coal pit, coal heap, elevated steel bunker, inclined conveyor & flue duct
    t.box((42.5, 1.60, -7.0), (9.0, 3.20, 10.0), p["plinth"], sides="SNEWU", per={"U": p["coal"] if far else p["conc_f"]})
    if not far:
        t.box((42.5, 3.55, -7.0), (7.6, 0.75, 8.4), p["coal"], sides="SNEWU")
    t.box((29.0, 11.60, -7.0), (7.0, 7.20, 8.0), p["bunker"], sides="SNEWU" if far else "SNEWUD",
          per={"U": p["steel_d"], "D": p["steel_d"]})
    if not far:
        t.box((29.0, 15.38, -7.0), (7.4, 0.36, 8.4), p["steel_d"], sides="SNEWU")
        for sx in (26.2, 31.8):
            for sz in (-10.4, -3.6):
                t.box((sx, 4.00, sz), (0.50, 8.00, 0.50), p["steel_d"], sides="SNEW")
        t.box((36.5, 4.20, -7.0), (0.45, 8.40, 2.40), p["steel_d"], sides="SNEWU")
    add_conveyor(t, p, far)

    # East steel flue breeching duct (x = +25.5..+49.2) & 3 concrete piers
    t.box((37.35, 5.80, 0.75), (23.70, 3.20, 3.60), p["flue"], sides="SNEWU" if far else "SNEUD",
          per={"E": p["steel_d"], "U": p["steel_d"], "D": p["steel_d"]})
    if not far:
        for fx in (32.0, 40.5, 48.6):
            t.box((fx, 2.10, 0.75), (0.65, 4.20, 3.20), p["conc_f"], sides="SNEW")

    # 4. West insulated main steam pipe & steel trestle gantry (x = -49.2..-42.5, z = -0.75)
    t.box((-45.7, 7.00, PIPE_Z), (7.00, 1.15, 1.15), p["pipe"], sides="SNWU" if far else "SNWUD",
          per={"W": p["steel_d"]})
    if not far:
        t.box((-45.7, 5.70, PIPE_Z), (7.00, 0.55, 0.55), p["pipe"], sides="SNWUD", per={"W": p["steel_d"]})
        for pz in (PIPE_Z - 1.40, PIPE_Z + 1.40):
            t.box((-47.8, 3.80, pz), (0.36, 7.60, 0.36), p["steel_d"], sides="SNEWU")
        t.box((-47.8, 5.20, PIPE_Z), (0.36, 0.32, 3.10), p["steel_d"], sides="EWUD")
        t.box((-47.8, 7.60, PIPE_Z), (0.36, 0.32, 3.10), p["steel_d"], sides="EWUD")


ot.build(
    __file__,
    "oxgate_beepis_boiler_house",
    {"": {"seed": 7101}},
    paint,
    model,
    "Painted Oxgate Beepis Cereal Works boiler house: 16.2 m brick boiler hall (19.5 m clerestory monitor) with seven "
    "semicircular-arched steel-sash windows per long side, West Mill Street service door and insulated steam main on "
    "its trestle gantry, East coal pit, elevated steel coal bunker, inclined conveyor and flue breeching duct, and "
    "the works' name on a long sign each side.",
)
for _far in ("", "_far"):
    arch_lights("oxgate_beepis_boiler_house_painted" + _far)
