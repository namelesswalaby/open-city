"""Standing List Round 10: Damhead Midtown Brick Brewery & Rail-Trail Taproom (`damhead_brewery`).

Design sheet: staging/gemini/design_damhead_brewery.md
1910 red-brick industrial factory converted into Damhead Midtown's craft brewery, taproom &
string-lit rail-trail beer garden (`docs/towns/damhead.md:44, 57`):
  * `17.6 x 9.6 m` red-brick industrial hall with limestone belt course & parapet coping
    (`5.85 m`), raised glazed steel factory clerestory roof monitor (`7.75 m`), tall black-steel
    multi-pane factory sash windows, and an `11.4 m` weathered NW brick boiler smokestack.
  * `17.6 x 4.4 m` concrete & cedar rail-trail beer garden (+Z) with low brick/steel planter
    walls, overhead festoon string-light frames, 3 picnic tables, oak barrels & 4-loop bike rack.
  * Step-free flush polished-concrete floor (`FLOOR_Y = 0.04 m`): two wide open 3.60 x 2.85 m
    glazed roll-up patio doors (+Z) and a flush 1.40 x 2.30 m rear keg door (-Z).
  * Walkable interior: 4 gleaming stainless-steel conical fermenter tanks with copper piping
    visible through the tall west windows, east oak-and-steel bar with brass tap tower & 6
    stools, blank chalkboard tap list, and communal oak trestle tables under steel roof trusses.
  * Blank `sign_panel` faces only (zero text). 2 parts: `damhead_brewery` + `solid-colonly`.

Run with:  python3 art/build.py damhead_brewery
Writes mods/base/models/damhead_brewery.glb and art/data/damhead_brewery_*.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "brick": "#8d4335",
    "brick_dark": "#6d3227",
    "limestone": "#d2cab9",
    "steel_black": "#2b3036",
    "steel_roof": "#3c4248",
    "stainless": "#c3cbd0",
    "copper": "#b86b3a",
    "brass": "#c89f3c",
    "oak": "#8d613b",
    "cedar": "#9a6b42",
    "concrete": "#9c9991",
    "floor_polish": "#7c7b78",
    "glass": "#4b6978",
    "lamp": "#f9ebb8",
    "planter_green": "#456845",
    "sign_panel": "#f2eee2",
}


def _seg(b, axis, fixed, a0, a1, y0, y1, thick, mat, solid=True):
    am = 0.5 * (a0 + a1)
    al = a1 - a0
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    if al < 0.03 or yh < 0.03:
        return
    if axis == "x":
        b.box((am, ym, fixed), (al, yh, thick), mat, solid=solid)
    else:
        b.box((fixed, ym, am), (thick, yh, al), mat, solid=solid)


def _wall_with_openings(b, axis, fixed, lo, hi, y0, y1, thick, mat, openings, solid=True):
    ops = sorted(openings, key=lambda o: o[0])
    cur = lo
    for a0, a1, oy0, oy1 in ops:
        if a0 > cur + 0.01:
            _seg(b, axis, fixed, cur, a0, y0, y1, thick, mat, solid)
        if oy0 > y0 + 0.01:
            _seg(b, axis, fixed, a0, a1, y0, oy0, thick, mat, solid)
        if oy1 < y1 - 0.01:
            _seg(b, axis, fixed, a0, a1, oy1, y1, thick, mat, solid)
        cur = a1
    if hi > cur + 0.01:
        _seg(b, axis, fixed, cur, hi, y0, y1, thick, mat, solid)


def _factory_window(b, axis, fixed, center, y0, y1, width, thick, m, panes_v=3, panes_h=3):
    """Black-steel industrial factory-sash multi-pane window with limestone sill."""
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.07
    fd = thick + 0.06
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.10, yh - 0.10, 0.045), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["steel_black"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["steel_black"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["steel_black"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["steel_black"])
        for i in range(1, panes_v):
            px = center - width / 2 + width * i / panes_v
            b.box((px, ym, fixed), (0.045, yh - 2 * fw, 0.08), m["steel_black"])
        for j in range(1, panes_h):
            py = y0 + yh * j / panes_h
            b.box((center, py, fixed), (width - 2 * fw, 0.045, 0.08), m["steel_black"])
        b.box((center, y0 - 0.06, fixed), (width + 0.22, 0.12, fd + 0.08), m["limestone"])
    else:
        b.box((fixed, ym, center), (0.045, yh - 0.10, width - 0.10), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["steel_black"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["steel_black"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["steel_black"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["steel_black"])
        for i in range(1, panes_v):
            pz = center - width / 2 + width * i / panes_v
            b.box((fixed, ym, pz), (0.08, yh - 2 * fw, 0.045), m["steel_black"])
        for j in range(1, panes_h):
            py = y0 + yh * j / panes_h
            b.box((fixed, py, center), (0.08, 0.045, width - 2 * fw), m["steel_black"])
        b.box((fixed, y0 - 0.06, center), (fd + 0.08, 0.12, width + 0.22), m["limestone"])


def _picnic_table(b, cx, cz, m):
    b.box((cx, 0.76, cz), (2.05, 0.07, 0.84), m["cedar"], solid=True)
    for sz in (-0.64, 0.64):
        b.box((cx, 0.44, cz + sz), (2.05, 0.06, 0.30), m["cedar"], solid=True)
    for lx in (-0.78, 0.78):
        b.box((cx + lx, 0.38, cz), (0.08, 0.72, 1.40), m["steel_black"])


def build():
    oc.reset()
    shiny = ("glass", "stainless", "copper", "brass", "lamp")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("lamp", (1.00, 0.90, 0.64, 1.0), 1.85),
        ("glass", (0.45, 0.64, 0.74, 1.0), 0.18),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("damhead_brewery")
    b.first = m["brick"]

    # ---- Layout Constants ----
    T = 0.40
    FLOOR_Y = 0.04
    WALL_H = 5.65
    PARA_H = 6.20

    # Converted Brick Factory Hall: X: -8.80..+8.80 (17.6 m), Z: -4.80..+4.80 (9.6 m)
    HX0, HX1 = -8.80, 8.80
    HZ0, HZ1 = -4.80, 4.80
    PAT_Z1 = 9.20                   # Rail-trail beer garden patio front edge

    # ---- Ground Floors & Beer Garden Terrace ----
    b.box((0.0, FLOOR_Y / 2, 0.0), (HX1 - HX0 - 0.14, FLOOR_Y, HZ1 - HZ0 - 0.14), m["floor_polish"])
    b.box((0.0, 0.02, 0.5 * (HZ1 + PAT_Z1)), (HX1 - HX0 + 0.40, 0.04, PAT_Z1 - HZ1), m["concrete"])
    b.box((-5.60, 0.02, HZ0 - 0.65), (3.00, 0.04, 1.30), m["concrete"])  # rear keg dock apron

    # ---- 1. RED-BRICK INDUSTRIAL WALLS, STEEL-SASH WINDOWS & ROLL-UP PATIO DOORS ----
    # Front South Wall (z = HZ1 - T/2): tall west brewhouse window + 2 wide open 3.60 x 2.85 m patio doors!
    south_ops = [
        (-7.90, -5.00, 0.95, 4.35),     # tall brewhouse showcase factory window (fermenters visible!)
        (-4.00, -0.40, FLOOR_Y, 2.89),  # West open roll-up glazed patio door
        ( 2.60,  6.20, FLOOR_Y, 2.89),  # East open roll-up glazed patio door
    ]
    _wall_with_openings(b, "x", HZ1 - T / 2, HX0, HX1, 0.0, WALL_H, T, m["brick"], south_ops)
    _factory_window(b, "x", HZ1 - T / 2, -6.45, 0.95, 4.35, 2.90, T, m, panes_v=3, panes_h=4)
    # Rolled-up glazed sectional door headers & steel I-beam lintels over both open patio bays
    for dx in (-2.20, 4.40):
        b.box((dx - 1.85, 1.46, HZ1 - T / 2), (0.10, 2.88, T + 0.08), m["steel_black"])
        b.box((dx + 1.85, 1.46, HZ1 - T / 2), (0.10, 2.88, T + 0.08), m["steel_black"])
        b.box((dx, 2.98, HZ1 + 0.04), (3.94, 0.24, T + 0.14), m["steel_black"])
        # Open raised glass garage door leaf tucked cleanly inside ceiling overhead
        b.box((dx, 3.16, HZ1 - 1.15), (3.50, 0.08, 1.80), m["glass"])
    # Upper clerestory factory transoms proudly mounted above both patio doors (zero brick bleed!)
    for tx in (-2.20, 4.40):
        tw, ty0, ty1 = 3.40, 3.45, 4.55
        tym, tyh = 0.5 * (ty0 + ty1), ty1 - ty0
        b.box((tx, tym, HZ1 + 0.045), (tw - 0.12, tyh - 0.12, 0.045), m["glass"])
        b.box((tx, ty1 - 0.035, HZ1 + 0.06), (tw, 0.07, 0.08), m["steel_black"])
        b.box((tx, ty0 + 0.035, HZ1 + 0.06), (tw, 0.07, 0.08), m["steel_black"])
        b.box((tx - tw / 2 + 0.035, tym, HZ1 + 0.06), (0.07, tyh - 0.14, 0.08), m["steel_black"])
        b.box((tx + tw / 2 - 0.035, tym, HZ1 + 0.06), (0.07, tyh - 0.14, 0.08), m["steel_black"])
        for i in range(1, 4):
            b.box((tx - tw / 2 + tw * i / 4, tym, HZ1 + 0.07), (0.045, tyh - 0.14, 0.05), m["steel_black"])
        b.box((tx, ty0 - 0.055, HZ1 + 0.07), (tw + 0.22, 0.11, 0.14), m["limestone"])

    # Rear North Wall (z = HZ0 + T/2): open 1.40 x 2.30 m keg delivery door + 3 high factory windows
    north_ops = [
        (-6.30, -4.90, FLOOR_Y, 2.34),
        (-3.20, -0.40, 2.25, 4.45),
        ( 1.20,  4.00, 2.25, 4.45),
        ( 5.40,  7.80, 2.25, 4.45),
    ]
    _wall_with_openings(b, "x", HZ0 + T / 2, HX0, HX1, 0.0, WALL_H, T, m["brick"], north_ops)
    for wx, ww in ((-1.80, 2.80), (2.60, 2.80), (6.60, 2.40)):
        _factory_window(b, "x", HZ0 + T / 2, wx, 2.25, 4.45, ww, T, m, panes_v=3, panes_h=2)
    b.box((-5.60, 2.48, HZ0 - 0.55), (2.20, 0.12, 1.15), m["steel_black"], solid=True)  # rear dock hood

    # West & East Side Walls: tall industrial windows + vertical brick pilasters
    side_ops = [(-3.30, -0.70, 1.15, 4.35), (0.70, 3.30, 1.15, 4.35)]
    _wall_with_openings(b, "z", HX0 + T / 2, HZ0, HZ1, 0.0, WALL_H, T, m["brick"], side_ops)
    _wall_with_openings(b, "z", HX1 - T / 2, HZ0, HZ1, 0.0, WALL_H, T, m["brick"], side_ops)
    for wz in (-2.00, 2.00):
        _factory_window(b, "z", HX0 + T / 2, wz, 1.15, 4.35, 2.60, T, m, panes_v=3, panes_h=3)
        _factory_window(b, "z", HX1 - T / 2, wz, 1.15, 4.35, 2.60, T, m, panes_v=3, panes_h=3)

    # Brick corner & bay pilasters, limestone watertable & stepped front parapet
    for px in (-8.80, -4.50, 1.10, 8.80):
        b.box((px, WALL_H / 2, HZ1 + 0.05), (0.56, WALL_H, 0.22), m["brick_dark"])
    for px in (-8.80, 8.80):
        b.box((px, WALL_H / 2, HZ0 - 0.05), (0.56, WALL_H, 0.22), m["brick_dark"])
    # Flat factory roof deck + perimeter brick parapet + limestone coping
    b.box((0.0, WALL_H - 0.14, 0.0), (HX1 - HX0 - 0.20, 0.28, HZ1 - HZ0 - 0.20), m["steel_roof"], solid=True)
    for sz in (-1.0, 1.0):
        b.box((0.0, 0.5 * (WALL_H + PARA_H), sz * (HZ1 - 0.18)), (HX1 - HX0 + 0.10, PARA_H - WALL_H, 0.40), m["brick"], solid=True)
        b.box((0.0, PARA_H + 0.08, sz * (HZ1 - 0.18)), (HX1 - HX0 + 0.24, 0.16, 0.52), m["limestone"])
    for sx in (-1.0, 1.0):
        b.box((sx * (HX1 - 0.18), 0.5 * (WALL_H + PARA_H), 0.0), (0.40, PARA_H - WALL_H, HZ1 - HZ0), m["brick"], solid=True)
        b.box((sx * (HX1 - 0.18), PARA_H + 0.08, 0.0), (0.52, 0.16, HZ1 - HZ0 + 0.24), m["limestone"])
    # Stepped front center parapet crest framing the blank brewery name `sign_panel` (6.40 x 0.88 m)
    b.box((1.10, PARA_H + 0.42, HZ1 - 0.18), (7.60, 0.88, 0.42), m["brick"], solid=True)
    b.box((1.10, PARA_H + 0.92, HZ1 - 0.18), (7.86, 0.16, 0.54), m["limestone"])
    b.box((1.10, PARA_H + 0.02, HZ1 + 0.06), (6.60, 1.02, 0.08), m["steel_black"])
    b.box((1.10, PARA_H + 0.02, HZ1 + 0.11), (6.40, 0.88, 0.04), m["sign_panel"])

    # ---- 2. RAISED FACTORY CLERESTORY ROOF MONITOR & 11.4 m NW BRICK SMOKESTACK ----
    # Glazed steel clerestory monitor running down center of roof (X: -6.4..+6.4, Z: -2.2..+2.2, Y: 5.65..7.65)
    b.box((0.0, 6.65, 0.0), (12.8, 1.95, 4.40), m["steel_roof"], solid=True)
    for sz in (-2.22, 2.22):
        b.box((0.0, 6.65, sz), (11.8, 1.15, 0.08), m["glass"])
        for mx in (-4.4, -2.2, 0.0, 2.2, 4.4):
            b.box((mx, 6.65, sz + (0.04 if sz > 0 else -0.04)), (0.08, 1.20, 0.08), m["steel_black"])
    b.box((0.0, 7.68, 0.0), (13.4, 0.18, 5.00), m["steel_black"], solid=True)

    # Tall tapered NW historic red-brick boiler smokestack rising to 11.4 m!
    STX, STZ = -8.10, -4.10
    b.box((STX, 2.85, STZ), (1.76, 5.70, 1.76), m["brick_dark"], solid=True)
    b.seen.prism((STX, -STZ, 5.70, 1.56, 1.56), (STX, -STZ, 11.05, 1.04, 1.04), m["brick"])
    b.solid.prism((STX, -STZ, 5.70, 1.56, 1.56), (STX, -STZ, 11.05, 1.04, 1.04), b.first)
    b.box((STX, 11.18, STZ), (1.28, 0.28, 1.28), m["limestone"])           # corbelled brick/stone crown
    b.box((STX, 11.34, STZ), (0.76, 0.08, 0.76), m["steel_black"])         # flue opening

    # ---- 3. RAIL-TRAIL BEER GARDEN PATIO (+Z: Z = +4.80..+9.20) ----
    # Low brick & cedar planter perimeter walls with wide 3.4 m trail entrance at x = +1.10!
    for x0, x1 in ((-8.80, -0.60), (2.80, 8.80)):
        xm = 0.5 * (x0 + x1)
        b.box((xm, 0.46, PAT_Z1 - 0.18), (x1 - x0, 0.92, 0.36), m["brick"], solid=True)
        b.box((xm, 0.95, PAT_Z1 - 0.18), (x1 - x0 + 0.08, 0.08, 0.44), m["limestone"])
        b.box((xm, 1.06, PAT_Z1 - 0.18), (x1 - x0 - 0.30, 0.22, 0.26), m["planter_green"])
    for sx in (-8.62, 8.62):
        b.box((sx, 0.46, 0.5 * (HZ1 + PAT_Z1)), (0.36, 0.92, PAT_Z1 - HZ1), m["brick"], solid=True)
        b.box((sx, 0.95, 0.5 * (HZ1 + PAT_Z1)), (0.44, 0.08, PAT_Z1 - HZ1), m["limestone"])
    # Black-steel trailhead entry arch at x = +1.10 with blank patio arch `sign_panel` (2.80 x 0.46 m)
    for ax in (-0.60, 2.80):
        b.box((ax, 1.72, PAT_Z1 - 0.18), (0.18, 3.44, 0.18), m["steel_black"], solid=True)
    b.box((1.10, 3.42, PAT_Z1 - 0.18), (3.60, 0.18, 0.18), m["steel_black"])
    b.box((1.10, 3.16, PAT_Z1 - 0.16), (2.94, 0.56, 0.09), m["steel_black"])
    b.box((1.10, 3.16, PAT_Z1 - 0.10), (2.80, 0.46, 0.04), m["sign_panel"])
    # Overhead steel string-light posts (grounded at BOTH z = 6.80 side walls & z = 9.02 front wall!)
    for px in (-8.60, -4.40, 5.60, 8.60):
        b.box((px, 1.72, PAT_Z1 - 0.18), (0.14, 3.44, 0.14), m["steel_black"], solid=True)
    for px in (-8.62, 8.62):
        b.box((px, 2.15, 6.80), (0.14, 2.45, 0.14), m["steel_black"], solid=True)
    for sz in (6.80, PAT_Z1 - 0.18):
        b.box((0.0, 3.34, sz), (17.2, 0.05, 0.05), m["steel_black"])
        for lx in (-7.2, -5.0, -2.8, -0.6, 1.6, 3.8, 6.0, 7.8):
            b.box((lx, 3.22, sz), (0.14, 0.16, 0.14), m["lamp"])
    # 3 cedar picnic tables, 2 oak barrel stand-up tables & 4-loop bike rack on patio
    for px in (-6.20, -2.40, 5.80):
        _picnic_table(b, px, 7.15, m)
    for bx in (-4.40, 3.40):
        b.box((bx, 0.48, 5.80), (0.64, 0.92, 0.64), m["oak"], solid=True)
        b.box((bx, 0.96, 5.80), (0.86, 0.06, 0.86), m["cedar"])
    # 4-loop trailside bike rack along front-west outer curb (x = -6.60, z = +9.45)
    b.box((-6.60, 0.06, 9.45), (2.40, 0.05, 0.46), m["steel_black"])
    for ix in range(4):
        ux = -7.56 + ix * 0.64
        b.box((ux, 0.40, 9.26), (0.05, 0.68, 0.05), m["steel_black"])
        b.box((ux, 0.40, 9.64), (0.05, 0.68, 0.05), m["steel_black"])
        b.box((ux, 0.72, 9.45), (0.05, 0.05, 0.44), m["steel_black"], solid=True)

    # ---- 4. WALKABLE INTERIOR: STAINLESS FERMENTERS, OAK BAR & COMMUNAL TABLES ----
    # Exposed dark-steel ceiling trusses & warm Edison pendant globes
    for tx in (-4.40, 0.0, 4.40):
        b.box((tx, WALL_H - 0.44, 0.0), (0.18, 0.24, HZ1 - HZ0 - 0.80), m["steel_black"])
        for lz in (-1.80, 1.80):
            b.box((tx, WALL_H - 1.05, lz), (0.05, 1.05, 0.05), m["steel_black"])
            b.box((tx, WALL_H - 1.62, lz), (0.28, 0.22, 0.28), m["lamp"])

    # West Brewhouse Showcase: 4 gleaming stainless-steel conical fermenter tanks + copper pipe bridge!
    for fx, fz in ((-7.10, -2.00), (-4.90, -2.00), (-7.10, 1.40), (-4.90, 1.40)):
        # Tank legs, conical hopper bottom, tall stainless cylinder & domed top
        b.box((fx, 0.42, fz), (1.10, 0.76, 1.10), m["steel_black"], solid=True)
        b.seen.prism((fx, -fz, 0.78, 0.44, 0.44), (fx, -fz, 1.55, 1.42, 1.42), m["stainless"])
        b.box((fx, 2.95, fz), (1.42, 2.80, 1.42), m["stainless"], solid=True)
        b.seen.prism((fx, -fz, 4.35, 1.42, 1.42), (fx, -fz, 4.82, 0.56, 0.56), m["stainless"])
    # Gleaming copper transfer pipe linking the fermenters overhead
    b.box((-6.00, 4.92, -0.30), (2.40, 0.14, 3.60), m["copper"])
    # Low dark-steel railing separating taproom guests from the active brewhouse floor
    b.box((-3.75, 0.96, -0.40), (0.08, 0.08, 5.40), m["steel_black"], solid=True)
    for rz in (-3.00, -0.40, 2.20):
        b.box((-3.75, 0.50, rz), (0.08, 0.96, 0.08), m["steel_black"])

    # East Taproom Live-Edge Oak & Steel Bar (x = +0.5..+7.9, z = -2.2) + brass 10-tap tower + 6 stools
    b.box((4.20, 0.54, -2.20), (7.40, 1.00, 0.86), m["steel_black"], solid=True)
    b.box((4.20, 1.08, -2.20), (7.56, 0.10, 1.04), m["oak"])
    b.box((4.20, 1.38, -2.20), (1.60, 0.52, 0.22), m["brass"])              # gleaming brass tap tower
    for sx in (1.20, 2.40, 3.60, 4.80, 6.00, 7.20):
        b.box((sx, 0.38, -1.35), (0.10, 0.68, 0.10), m["steel_black"])
        b.box((sx, 0.74, -1.35), (0.36, 0.08, 0.36), m["oak"], solid=True)
    # Blank behind-bar chalkboard tap list (`sign_panel`, 3.60 x 1.05 m) on north interior wall
    b.box((4.20, 2.25, HZ0 + T + 0.05), (3.76, 1.18, 0.07), m["oak"])
    b.box((4.20, 2.25, HZ0 + T + 0.10), (3.60, 1.05, 0.04), m["sign_panel"])
    # Two communal oak taproom tables with benches (clear of both open patio doors!)
    for tx in (0.60, 6.40):
        b.box((tx, 0.76, 1.35), (2.40, 0.08, 0.96), m["oak"], solid=True)
        for lx in (-0.95, 0.95):
            b.box((tx + lx, 0.39, 1.35), (0.10, 0.70, 0.82), m["steel_black"])
        for sz in (-0.72, 0.72):
            b.box((tx, 0.45, 1.35 + sz), (2.30, 0.06, 0.32), m["oak"], solid=True)

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Damhead Midtown 1910 Converted Brick Brewery & Rail-Trail Taproom: factory clerestory, 11.4 m brick smokestack, stainless fermenters, open patio doors & string-lit beer garden.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
