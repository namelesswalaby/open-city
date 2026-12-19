"""Standing List Round 9: The Old Hole Race-Day Tea Hut & Timing Box (`stanehollow_tea_hut`).

Design sheet: staging/gemini/design_stanehollow_tea_hut.md
1962 motor-club corrugated-tin & quarry-stone race-day tea hut and raised lap-timing
crow's-nest tower for Stanehollow's Old Hole dirt track (`mods/base/lore/city.md:665-671`):
  * `7.6 x 5.2 m` tea hut over a quarry-stone plinth with propped-open `3.20 x 1.15 m`
    serving hatch, covered timber veranda (`z = +2.6..+4.45`), checkered-flag fascia trim,
    step-free front & rear doors, chrome tea urns & pie warmer inside.
  * `3.0 x 3.2 m` elevated east lap-timing crow's nest (`y = 2.75..5.25 m`) on 4 braced
    stilts with wide track-facing observation glass, lap-times leaderboard `sign_panel`,
    walkable exterior stair with handrails, and rooftop twin PA horn speakers (`6.6 m`).
  * Paddock props: two painted oil-drum stand-up tea tables, grounded bench, stacked racing
    tyres. Origin on ground at middle (y = 0.00 m), +Z track paddock front, -Z quarry rear.
  * Blank `sign_panel` faces only (zero text). 2 parts: `stanehollow_tea_hut` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_tea_hut
Writes mods/base/models/stanehollow_tea_hut.glb and art/data/stanehollow_tea_hut_*.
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
    "stone": "#8a8881",
    "tin_olive": "#667164",
    "tin_galv": "#9aa1a6",
    "tin_rust": "#82543d",
    "timber": "#7d5b3c",
    "timber_dark": "#4d3623",
    "trim_cream": "#ebe5d7",
    "check_black": "#22252a",
    "check_white": "#f0ece2",
    "red_club": "#9e2c26",
    "stainless": "#bcc4ca",
    "brass": "#c89f3c",
    "concrete": "#97948d",
    "floor_wood": "#8f6f4c",
    "glass": "#496878",
    "rubber": "#232528",
    "iron": "#2e3238",
    "lamp": "#f7e8b6",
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


def _window(b, axis, fixed, center, y0, y1, width, thick, m, panes=2):
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    fw = 0.055
    fd = thick + 0.05
    if axis == "x":
        b.box((center, ym, fixed), (width - 0.08, yh - 0.08, 0.045), m["glass"], solid=True)
        b.box((center, y1 - fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center, y0 + fw / 2, fixed), (width, fw, fd), m["trim_cream"])
        b.box((center - width / 2 + fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        b.box((center + width / 2 - fw / 2, ym, fixed), (fw, yh - 2 * fw, fd), m["trim_cream"])
        for i in range(1, panes):
            px = center - width / 2 + width * i / panes
            b.box((px, ym, fixed), (0.04, yh - 2 * fw, 0.065), m["trim_cream"])
    else:
        b.box((fixed, ym, center), (0.045, yh - 0.08, width - 0.08), m["glass"], solid=True)
        b.box((fixed, y1 - fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, y0 + fw / 2, center), (fd, fw, width), m["trim_cream"])
        b.box((fixed, ym, center - width / 2 + fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        b.box((fixed, ym, center + width / 2 - fw / 2), (fd, yh - 2 * fw, fw), m["trim_cream"])
        for i in range(1, panes):
            pz = center - width / 2 + width * i / panes
            b.box((fixed, ym, pz), (0.065, yh - 2 * fw, 0.04), m["trim_cream"])


def build():
    oc.reset()
    shiny = ("glass", "stainless", "brass", "lamp")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("lamp", (1.00, 0.90, 0.66, 1.0), 1.65),
        ("glass", (0.45, 0.64, 0.72, 1.0), 0.16),
    ):
        bsdf = m[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = Build("stanehollow_tea_hut")
    b.first = m["tin_olive"]

    # ---- Layout Constants ----
    T = 0.24
    FLOOR_Y = 0.04
    PLINTH_H = 0.48

    # Tea Hut main body: X: -5.20..+2.40 (7.60 m), Z: -2.60..+2.60 (5.20 m)
    HX0, HX1 = -5.20, 2.40
    HCX = 0.5 * (HX0 + HX1)         # -1.40
    HZ0, HZ1 = -2.60, 2.60
    VZ1 = 4.50                      # covered paddock veranda front edge
    EAVE_F = 2.95                   # front wall top at HZ1
    EAVE_R = 3.55                   # rear wall top at HZ0

    # East Raised Timing Crow's Nest Tower: X: +2.40..+5.40 (3.00 m), Z: -2.40..+0.80 (3.20 m)
    BX0, BX1 = 2.40, 5.40
    BCX = 0.5 * (BX0 + BX1)         # +3.90
    BZ0, BZ1 = -2.40, 0.80
    BCZ = 0.5 * (BZ0 + BZ1)         # -0.80
    BOX_FLOOR = 2.75
    BOX_TOP_F = 5.35
    BOX_TOP_R = 4.95

    # ---- Ground Pads & Floors ----
    # Front paddock veranda timber deck & concrete approach strip
    b.box((HCX, 0.02, 3.55), (HX1 - HX0 + 0.40, 0.04, 1.90), m["floor_wood"])
    b.box((0.5 * (BX0 + 6.60), 0.02, 0.50), (4.30, 0.04, 5.80), m["concrete"])
    b.box((HCX, 0.02, HZ0 - 0.50), (2.20, 0.04, 1.00), m["concrete"])
    # Flush tea hut interior floor
    b.box((HCX, FLOOR_Y / 2, 0.0), (HX1 - HX0 - 0.10, FLOOR_Y, HZ1 - HZ0 - 0.10), m["floor_wood"])

    # ---- 1. TEA HUT QUARRY-STONE PLINTH & CORRUGATED-TIN WALLS ----
    b.box((HX0 + T / 2, PLINTH_H / 2, 0.0), (T + 0.06, PLINTH_H, HZ1 - HZ0 + 0.06), m["stone"], solid=True)
    b.box((HX1 - T / 2, PLINTH_H / 2, 0.0), (T + 0.06, PLINTH_H, HZ1 - HZ0 + 0.06), m["stone"], solid=True)
    # Front plinth breaks at paddock door (x = +0.50..+1.70)
    b.box((0.5 * (HX0 + 0.48), PLINTH_H / 2, HZ1 - T / 2), (0.48 - HX0 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((0.5 * (1.72 + HX1), PLINTH_H / 2, HZ1 - T / 2), (HX1 - 1.72 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    # Rear plinth breaks at rear stock door (x = -1.95..-0.85)
    b.box((0.5 * (HX0 - 1.97), PLINTH_H / 2, HZ0 + T / 2), (-1.97 - HX0 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)
    b.box((0.5 * (-0.83 + HX1), PLINTH_H / 2, HZ0 + T / 2), (HX1 + 0.83 + 0.04, PLINTH_H, T + 0.06), m["stone"], solid=True)

    # Front South Wall (z = HZ1 - T/2): wide 3.20 x 1.15 m open serving hatch + open 1.20 x 2.15 m door
    front_ops = [
        (-3.80, -0.60, 1.00, 2.15),     # wide open race-day tea serving hatch
        ( 0.50,  1.70, FLOOR_Y, 2.19),  # open step-free paddock/staff door
    ]
    _wall_with_openings(b, "x", HZ1 - T / 2, HX0, HX1, PLINTH_H, EAVE_F, T, m["tin_olive"], front_ops)
    # Serving hatch stainless exterior counter ledge & propped-open corrugated shutter awning!
    b.box((-2.20, 0.98, HZ1 + 0.16), (3.44, 0.08, 0.44), m["stainless"], solid=True)
    b.beam((-2.20, 2.18, HZ1 + 0.04), (-2.20, 2.48, HZ1 + 1.04), 3.36, 0.07, m["tin_galv"])
    for sx in (-3.65, -0.75):
        b.beam((sx, 1.48, HZ1 + 0.04), (sx, 2.42, HZ1 + 0.94), 0.05, 0.05, m["iron"])
    # Red-framed front door jambs & header
    b.box((0.46, 1.12, HZ1 - T / 2), (0.08, 2.16, T + 0.06), m["red_club"])
    b.box((1.74, 1.12, HZ1 - T / 2), (0.08, 2.16, T + 0.06), m["red_club"])
    b.box((1.10, 2.23, HZ1 - T / 2), (1.36, 0.08, T + 0.06), m["red_club"])

    # Rear North Wall (z = HZ0 + T/2): open 1.10 x 2.10 m stock door + twin flanking windows
    rear_ops = [
        (-4.35, -3.15, 1.15, 2.25),
        (-1.95, -0.85, FLOOR_Y, 2.14),
        ( 0.45,  1.65, 1.15, 2.25),
    ]
    _wall_with_openings(b, "x", HZ0 + T / 2, HX0, HX1, PLINTH_H, EAVE_R, T, m["tin_olive"], rear_ops)
    _window(b, "x", HZ0 + T / 2, -3.75, 1.15, 2.25, 1.20, T, m, panes=2)
    _window(b, "x", HZ0 + T / 2,  1.05, 1.15, 2.25, 1.20, T, m, panes=2)
    b.box((-1.99, 1.10, HZ0 + T / 2), (0.08, 2.12, T + 0.06), m["red_club"])
    b.box((-0.81, 1.10, HZ0 + T / 2), (0.08, 2.12, T + 0.06), m["red_club"])
    b.box((-1.40, 2.28, HZ0 - 0.34), (1.60, 0.09, 0.72), m["tin_galv"])

    # West & East Tea Hut Side Walls (with sloped top spandrels under the mono-pitch tin roof)
    _wall_with_openings(b, "z", HX0 + T / 2, HZ0, HZ1, PLINTH_H, EAVE_F, T, m["tin_olive"], [(-0.70, 0.70, 1.15, 2.25)])
    _window(b, "z", HX0 + T / 2, 0.0, 1.15, 2.25, 1.40, T, m, panes=2)
    _seg(b, "z", HX1 - T / 2, HZ0, HZ1, PLINTH_H, EAVE_F, T, m["tin_olive"])
    # Sloped triangular upper spandrels along west & east walls (watertight slabs!)
    for sx0, sx1 in ((HX0, HX0 + T), (HX1 - T, HX1)):
        b.slab(
            [(sx0, HZ0), (sx1, HZ0), (sx1, HZ1), (sx0, HZ1)],
            EAVE_F - 0.04, EAVE_R, m["tin_olive"], solid=True,
            bottom_y=[EAVE_F - 0.04] * 4,
            top_y=[EAVE_R, EAVE_R, EAVE_F, EAVE_F],
        )

    # Corrugated Galvanized Mono-Pitch Roof extending forward over the paddock veranda!
    b.beam((HCX, EAVE_R + 0.14, HZ0 - 0.36), (HCX, 2.66, VZ1 + 0.24), HX1 - HX0 + 0.72, 0.14, m["tin_galv"], solid=True)
    # Raised standing-seam / corrugated ribs & weathered rust patch accent on roof
    for rx in (-4.80, -3.10, -1.40, 0.30, 2.00):
        b.beam((rx, EAVE_R + 0.22, HZ0 - 0.32), (rx, 2.74, VZ1 + 0.20), 0.06, 0.05, m["tin_rust"])
    # Three timber veranda posts + eaves beam + checkered-flag trim & blank tea-hut `sign_panel`
    for px in (-4.95, -0.45, 2.15):
        b.box((px, 1.32, VZ1 - 0.10), (0.16, 2.64, 0.16), m["timber"], solid=True)
    b.box((HCX, 2.58, VZ1 - 0.10), (HX1 - HX0 + 0.20, 0.18, 0.18), m["timber_dark"])
    # Checkered black-and-white motor-club fascia strip across front veranda eave
    for ci in range(16):
        cx = HX0 + 0.24 + ci * 0.475
        cmat = m["check_black"] if ci % 2 == 0 else m["check_white"]
        b.box((cx, 2.74, VZ1 + 0.26), (0.47, 0.20, 0.06), cmat)
    # Blank veranda header tea-hut name board (`sign_panel`, 4.20 x 0.56 m) above veranda fascia
    b.box((HCX, 3.16, VZ1 + 0.16), (4.36, 0.66, 0.08), m["red_club"])
    b.box((HCX, 3.16, VZ1 + 0.21), (4.20, 0.56, 0.04), m["sign_panel"])
    # Warm veranda bulkhead lamps under canopy
    for lx in (-3.20, -1.20, 1.10):
        b.box((lx, 2.66, 3.55), (0.28, 0.08, 0.28), m["lamp"])

    # ---- 2. EAST RAISED LAP-TIMING CROW'S NEST TOWER (X +2.4..+5.4, Z -2.4..+0.8) ----
    # Four braced structural stilts supporting the elevated booth deck (open sheltered bay below!)
    for sx in (BX0 + 0.18, BX1 - 0.18):
        for sz in (BZ0 + 0.18, BZ1 - 0.18):
            b.box((sx, BOX_FLOOR / 2, sz), (0.20, BOX_FLOOR, 0.20), m["iron"], solid=True)
    # Diagonal X-bracing on rear & east stilts
    b.beam((BX0 + 0.20, 0.30, BZ0 + 0.18), (BX1 - 0.20, BOX_FLOOR - 0.20, BZ0 + 0.18), 0.07, 0.07, m["iron"])
    b.beam((BX1 - 0.20, 0.30, BZ0 + 0.18), (BX0 + 0.20, BOX_FLOOR - 0.20, BZ0 + 0.18), 0.07, 0.07, m["iron"])
    # Elevated timber platform deck & front viewing balcony extending to z = +1.35
    b.box((BCX, BOX_FLOOR, -0.52), (BX1 - BX0 + 0.24, 0.18, 3.84), m["timber_dark"], solid=True)
    # Enclosed race-control booth walls (lower timber wainscot + wide 3-sided track observation glass!)
    BT = 0.18
    # Front track-facing wall (+Z at BZ1): lower timber panel + wide continuous observation glass
    b.box((BCX, BOX_FLOOR + 0.54, BZ1 - BT / 2), (BX1 - BX0, 0.96, BT), m["timber"], solid=True)
    _window(b, "x", BZ1 - BT / 2, BCX, BOX_FLOOR + 1.02, BOX_TOP_F - 0.24, 2.70, BT, m, panes=3)
    b.box((BCX, BOX_TOP_F - 0.12, BZ1 - BT / 2), (BX1 - BX0, 0.24, BT), m["timber"])
    # East & West side booth walls with track observation windows + sloped upper spandrels sealing flush to roof
    for sx, s0, s1 in ((BX0 + BT / 2, BX0, BX0 + BT), (BX1 - BT / 2, BX1 - BT, BX1)):
        b.box((sx, BOX_FLOOR + 0.54, BCZ), (BT, 0.96, BZ1 - BZ0), m["timber"], solid=True)
        _window(b, "z", sx, BCZ + 0.15, BOX_FLOOR + 1.02, BOX_TOP_R - 0.12, 2.20, BT, m, panes=2)
        b.box((sx, BOX_TOP_R, BCZ), (BT, 0.24, BZ1 - BZ0), m["timber"])
        b.slab(
            [(s0, BZ0), (s1, BZ0), (s1, BZ1), (s0, BZ1)],
            BOX_TOP_R - 0.04, BOX_TOP_F + 0.08, m["timber"], solid=True,
            bottom_y=[BOX_TOP_R - 0.04] * 4,
            top_y=[BOX_TOP_R + 0.04, BOX_TOP_R + 0.04, BOX_TOP_F + 0.06, BOX_TOP_F + 0.06],
        )
    # Rear booth wall (-Z at BZ0) with open marshal entry door at east end (x = +4.10..+5.05)
    _wall_with_openings(b, "x", BZ0 + BT / 2, BX0, BX1, BOX_FLOOR + 0.08, BOX_TOP_R, BT, m["timber"],
                        [(4.10, 5.05, BOX_FLOOR + 0.08, BOX_FLOOR + 2.02)])
    # Overhanging sloped corrugated metal roof over the timing box (sloping high toward front track!)
    b.beam((BCX, BOX_TOP_R + 0.08, BZ0 - 0.35), (BCX, BOX_TOP_F + 0.14, BZ1 + 0.65), BX1 - BX0 + 0.68, 0.12, m["tin_galv"], solid=True)
    # Blank trackside lap-times leaderboard (`sign_panel`, 2.20 x 1.10 m) mounted on front balcony rail!
    b.box((BCX, BOX_FLOOR + 0.42, BZ1 + 0.54), (2.34, 1.22, 0.09), m["check_black"], solid=True)
    b.box((BCX, BOX_FLOOR + 0.42, BZ1 + 0.60), (2.20, 1.10, 0.04), m["sign_panel"])
    # Rooftop steel PA mast with twin galvanized trackside loudspeaker horns (6.6 m!)
    b.box((BCX, 5.95, BZ1 - 0.20), (0.09, 1.30, 0.09), m["iron"])
    for hx in (-0.36, 0.36):
        b.box((BCX + hx, 6.42, BZ1 - 0.10), (0.28, 0.26, 0.34), m["tin_galv"])
        b.box((BCX + hx, 6.42, BZ1 + 0.12), (0.40, 0.34, 0.16), m["tin_galv"])
    # Inside timing booth: oak lap-timer desk facing the front observation glass & ceiling lamp
    b.box((BCX, BOX_FLOOR + 0.80, BZ1 - 0.55), (2.50, 0.08, 0.64), m["floor_wood"], solid=True)
    b.box((BCX, BOX_TOP_R - 0.14, BCZ), (0.36, 0.08, 0.36), m["lamp"])

    # ---- 3. EXTERIOR WALKABLE STEEL ACCESS STAIR TO TIMING BOX (X +5.45..+6.45) ----
    # Rear landing deck behind timing box door (x +3.8..+6.45, z -3.15..-2.40, y = 2.75)
    b.box((5.12, BOX_FLOOR, -2.78), (2.70, 0.16, 0.78), m["timber_dark"], solid=True)
    b.box((5.12, BOX_FLOOR + 0.92, -3.12), (2.70, 0.06, 0.06), m["iron"])
    for px in (3.85, 5.15, 6.40):
        b.box((px, BOX_FLOOR + 0.48, -3.12), (0.06, 0.94, 0.06), m["iron"])
    # 11 walkable open-tread steps rising from z = +1.80 (y = 0.25) to z = -2.20 (y = 2.75)
    for st in range(11):
        sy = 0.24 + st * 0.23
        sz = 1.65 - st * 0.38
        b.box((5.98, sy, sz), (0.98, 0.08, 0.34), m["timber"], solid=True)
    # Twin stair stringers & continuous 0.92 m handrails
    for sx in (5.50, 6.46):
        b.beam((sx, 0.10, 1.85), (sx, BOX_FLOOR, -2.40), 0.07, 0.18, m["iron"])
        b.beam((sx, 1.02, 1.85), (sx, BOX_FLOOR + 0.92, -2.40), 0.06, 0.06, m["iron"])
        b.box((sx, 0.56, 1.85), (0.06, 0.94, 0.06), m["iron"])
        b.box((sx, 1.75, -0.30), (0.06, 1.04, 0.06), m["iron"])

    # ---- 4. WALKABLE TEA HUT INTERIOR & TRACKSIDE PADDOCK PROPS ----
    # Front stainless serving counter inside hatch + twin chrome 20L tea urns + glass pie warmer
    b.box((-2.20, 0.50, HZ1 - 0.58), (3.60, 0.92, 0.74), m["stainless"], solid=True)
    for ux in (-3.25, -2.55):
        b.box((ux, 1.24, HZ1 - 0.55), (0.34, 0.56, 0.34), m["stainless"])
        b.box((ux, 1.54, HZ1 - 0.55), (0.28, 0.08, 0.28), m["iron"])
    b.box((-1.35, 1.24, HZ1 - 0.58), (0.92, 0.54, 0.48), m["glass"])          # glass pie warmer
    b.box((-1.35, 1.12, HZ1 - 0.58), (0.76, 0.14, 0.36), m["brass"])          # warm pie tray
    # Rear blank chalkboard menu (`sign_panel`) & mug shelf
    b.box((-3.30, 1.72, HZ0 + T + 0.05), (1.92, 0.96, 0.06), m["timber_dark"])
    b.box((-3.30, 1.72, HZ0 + T + 0.09), (1.80, 0.85, 0.04), m["sign_panel"])
    b.box((-3.30, 0.56, HZ0 + T + 0.36), (2.20, 1.04, 0.62), m["timber"], solid=True)
    b.box((HCX, 2.86, 0.0), (1.80, 0.08, 0.24), m["lamp"])

    # Two painted red-and-black 44-gallon oil-drum stand-up tea tables under front veranda
    for dx in (-3.65, -1.25):
        b.box((dx, 0.48, 3.85), (0.58, 0.92, 0.58), m["red_club"], solid=True)
        b.box((dx, 0.96, 3.85), (0.86, 0.06, 0.86), m["timber"])
    # Grounded paddock bench under timing box shelter bay (x = +3.85, z = +1.85)
    for sx in (3.15, 4.55):
        b.box((sx, 0.23, 1.85), (0.07, 0.46, 0.42), m["iron"])
        b.box((sx, 0.66, 1.66), (0.06, 0.44, 0.06), m["iron"])
    b.box((3.85, 0.47, 1.85), (1.76, 0.06, 0.40), m["timber"], solid=True)
    b.box((3.85, 0.78, 1.69), (1.76, 0.24, 0.05), m["timber"])
    # Stack of black rubber racing tyres beside west stone plinth (x = -5.58, z = +1.10)
    for ty in (0.14, 0.42, 0.70, 0.98):
        b.box((-5.58, ty, 1.10), (0.64, 0.26, 0.64), m["rubber"], solid=True)
    for ty in (0.14, 0.42):
        b.box((-5.58, ty, 0.35), (0.64, 0.26, 0.64), m["rubber"], solid=True)

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Stanehollow 1962 Old Hole Race-Day Tea Hut & raised lap-timing crow's-nest tower with serving hatch, PA horns, exterior stair & racing tyres.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
