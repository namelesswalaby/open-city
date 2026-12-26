"""NW waterside asset: 6 m modular timber private dock (`nw_private_dock_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image).
Game axes: shore along X, landward end at +Z = +3.00 m, waterward end at -Z = -3.00 m (6.00 m
modular deck length), water surface at y = 0.00 m, deck top at y = +0.85 m (<= 1.0 m above water).
Features treated Douglas-fir pilings down to y = -5.50 m with waterline algae staining and iron pile
caps, heavy timber stringers & rub-rails, four cast-iron double-horn mooring cleats, and 7 slatted
water-entry steps on the +X flank descending from y = +0.85 m into the water to y = -0.51 m with
twin handrails.

Run with:  python3 art/build.py nw_private_dock_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

DECK_Y = 0.85
BED_Y = -5.50
HALF_W = 1.20
HALF_L = 3.00

PILE_XS = (-1.06, 1.06)
PILE_ZS = (-2.72, 0.00, 2.72)

# Water-entry steps on +X side: x = +1.20..+2.08 m, descending toward -Z from z = +0.75..-1.35 m
STAIR_X0, STAIR_X1 = 1.20, 2.08
STAIR_Z_START = 0.75
STEP_RUN = 0.30
STEP_DROP = 0.17
N_STEPS = 8  # y = 0.68, 0.51, 0.34, 0.17, 0.00, -0.17, -0.34, -0.51


def solid_boxes():
    boxes = [
        # Main 6.00 x 2.40 m modular deck slab (y = 0.63..0.85)
        ((0.0, DECK_Y - 0.11, 0.0), (2.40, 0.22, 6.00)),
    ]
    # Six main timber pilings down to river/lake bed
    for px in PILE_XS:
        for pz in PILE_ZS:
            boxes.append(((px, 0.5 * (BED_Y + 1.18), pz), (0.26, 1.18 - BED_Y, 0.26)))
    # Four mooring cleats along deck edges
    for cx in (-1.04, 1.04):
        for cz in (-2.05, 1.45):
            boxes.append(((cx, DECK_Y + 0.07, cz), (0.16, 0.14, 0.36)))
    # Water-entry steps (each closed downward to -0.85 m so swimmers never snag under a tread)
    sx = 0.5 * (STAIR_X0 + STAIR_X1)
    sw = STAIR_X1 - STAIR_X0
    for k in range(N_STEPS):
        y_top = round(DECK_Y - (k + 1) * STEP_DROP, 4)
        y_bot = -0.85
        zc = STAIR_Z_START - (k + 0.5) * STEP_RUN
        boxes.append(((sx, 0.5 * (y_bot + y_top), zc), (sw, y_top - y_bot, STEP_RUN + 0.02)))
    # Outer stair support pilings & handrail barriers
    for pz in (STAIR_Z_START - 0.15, STAIR_Z_START - N_STEPS * STEP_RUN + 0.15):
        boxes.append(((STAIR_X1 - 0.11, 0.5 * (BED_Y + 1.75), pz), (0.20, 1.75 - BED_Y, 0.20)))
    boxes.append(((STAIR_X1 - 0.08, DECK_Y + 0.78, STAIR_Z_START - 0.5 * N_STEPS * STEP_RUN),
                  (0.14, 0.24, N_STEPS * STEP_RUN)))
    return boxes


def paint(s, st):
    p = {}

    # Weathered cedar/fir transverse deck planking (2.40 x 6.00 m)
    r = p["deck"] = s.place(240, 600, 2.40, 6.00, name="dock plank deck")
    r.fill("#8e7254")
    r.mottle(0.8, 1.8, 0.14)
    r.mottle(0.45, 0.05, 0.12)
    plank = 0.15
    y = 0.0
    idx = 0
    while y < 6.00 - 1e-4:
        tone = ("#977a5b", "#85694c", "#9e8364", "#7e6347")[idx % 4]
        r.fill(tone, r.box(0, y + 0.008, 2.40, min(6.0, y + plank - 0.008)), 0.45)
        r.shade(r.box(0, y, 2.40, y + 0.014), "#2b1e12", 0.78)
        r.light(r.box(0, y + 0.015, 2.40, y + 0.028), "#cbb598", 0.22)
        # Galvanized deck nail pairs over stringers
        for nx in (0.18, 1.20, 2.22):
            for dy in (0.045, plank - 0.045):
                if y + dy < 5.98:
                    r.fill("#3a3835", r.oval(nx, y + dy, 0.013, 0.013))
        y += plank
        idx += 1
    # Subtle sun-bleached center walking wear & wet edge darkening
    r.light(np.exp(-((r.X - 1.20) / 0.55) ** 2) * np.ones_like(r.Y), "#dfd2be", 0.16)
    r.shade((r.X < 0.14) | (r.X > 2.26), "#3a2a1c", 0.30)

    # Heavy side stringer & rub-rail timber (6.00 x 0.24 m)
    r = p["stringer"] = s.place(360, 32, 6.00, 0.24, name="dock side stringer")
    r.fill("#6a4f36")
    r.mottle(1.2, 0.08, 0.15)
    r.fill("#3b2d22", r.box(0, 0.08, 6.00, 0.16), 0.55)  # dark rubber/creosote rub strip
    for bx in np.linspace(0.35, 5.65, 10):
        r.fill("#aeb3b8", r.oval(float(bx), 0.12, 0.022, 0.022))
    r.shade(1 - op.ramp(r.Y, 0, 0.08), "#22180f", 0.55)

    # Piling texture (0.26 m face x 6.68 m height from BED_Y=-5.50 to +1.18, waterline at y_local = 5.50!)
    p_h = 1.18 - BED_Y
    wl = -BED_Y  # 5.50 m up from bottom of piling
    r = p["piling"] = s.place(48, 320, 0.26, p_h, name="treated timber piling")
    r.fill("#5c442f")
    r.mottle(0.06, 0.9, 0.16)
    # Underwater dark silt & moss zone below waterline
    r.shade(1 - op.ramp(r.Y, wl - 1.2, wl + 0.05), "#1d261c", 0.68)
    # Green-olive algae & tide band around y = -0.35..+0.24 m
    algae = np.exp(-((r.Y - (wl - 0.04)) / 0.24) ** 2) * (0.55 + 0.45 * r.noise(0.08, 0.15))
    r.fill("#3f5632", algae, 0.78)
    # Pale salt/mineral dry tide ring just above high water
    tide = np.exp(-((r.Y - (wl + 0.20)) / 0.08) ** 2)
    r.light(tide * np.ones_like(r.X), "#cfc8b4", 0.28)
    # Weathered iron/copper pile cap band at top
    r.fill("#33383d", r.box(0, p_h - 0.08, 0.26, p_h))

    p["pile_cap"] = ot.flat(s, "pile cap", "#383d42", 0.08, 32, 32, (0.3, 0.3))
    p["brace"] = yd.planks(s, "subdeck brace", "#59412c", 0.14, 2.4, 0.28, px=48)
    p["iron"] = ot.flat(s, "cast iron cleat", "#262a2f", 0.08, 32, 32, (0.4, 0.4))

    # Slatted non-slip water-entry stair tread (0.88 x 0.30 m)
    r = p["step_top"] = s.place(88, 36, 0.88, 0.30, name="water entry step tread")
    r.fill("#7d6246")
    r.mottle(0.3, 0.12, 0.14)
    for sy in (0.09, 0.20):
        r.shade(r.box(0, sy, 0.88, sy + 0.018), "#24190f", 0.8)
    # Non-slip grip strips near nosing
    r.fill("#2c2f30", r.box(0.06, 0.025, 0.82, 0.055))
    r.fill("#2c2f30", r.box(0.06, 0.245, 0.82, 0.275))

    p["rail"] = yd.planks(s, "stair handrail", "#8c6f50", 0.12, 2.6, 0.24, px=48)
    return p


def add_cleat(t, p, cx, y, cz):
    """Cast-iron double-horn mooring cleat along Z."""
    t.box((cx, y + 0.02, cz), (0.12, 0.04, 0.22), p["iron"], sides="SNEWU")
    for dz in (-0.055, 0.055):
        t.box((cx, y + 0.065, cz + dz), (0.06, 0.05, 0.05), p["iron"], sides="SNEW")
    t.box((cx, y + 0.105, cz), (0.08, 0.035, 0.36), p["iron"], sides="SNEWUD")


def model(t, p, st, far):
    # Main 6.00 x 2.40 m deck & perimeter stringers
    t.box((0.0, DECK_Y - 0.11, 0.0), (2.40, 0.22, 6.00), p["stringer"], sides="SNEWUD",
          per={"U": p["deck"], "D": p["brace"]})

    # Six treated timber pilings with iron caps
    p_h = 1.18 - BED_Y
    p_cy = 0.5 * (BED_Y + 1.18)
    for px in PILE_XS:
        for pz in PILE_ZS:
            t.box((px, p_cy, pz), (0.26, p_h, 0.26), p["piling"], sides="SNEWU", per={"U": p["pile_cap"]})

    if not far:
        # Sub-deck transverse cross-beams & diagonal X-braces at each piling bent
        for pz in PILE_ZS:
            t.box((0.0, DECK_Y - 0.26, pz), (2.28, 0.14, 0.16), p["brace"], sides="SNEWD")
            yd.beam(t, p["brace"], (-1.02, -0.35, pz), (1.02, DECK_Y - 0.24, pz), 0.10, 0.06)
            yd.beam(t, p["brace"], (1.02, -0.35, pz), (-1.02, DECK_Y - 0.24, pz), 0.10, 0.06)

        # Four cast-iron double-horn mooring cleats
        for cx in (-1.04, 1.04):
            for cz in (-2.05, 1.45):
                add_cleat(t, p, cx, DECK_Y, cz)

    # Water-entry steps on +X side (y = +0.68 down to -0.51 m)
    sx = 0.5 * (STAIR_X0 + STAIR_X1)
    sw = STAIR_X1 - STAIR_X0
    for k in range(N_STEPS):
        if far and k % 2 == 1:
            continue
        y_top = DECK_Y - (k + 1) * STEP_DROP
        zc = STAIR_Z_START - (k + 0.5) * STEP_RUN
        h_draw = 0.16 if not far else 0.34
        t.box((sx, y_top - 0.5 * h_draw, zc), (sw, h_draw, STEP_RUN + 0.02), p["brace"], sides="SNEWUD",
              per={"U": p["step_top"]})

    # Sloped stair carriage stringers, support pilings, and twin safety handrails
    z_top = STAIR_Z_START
    z_bot = STAIR_Z_START - N_STEPS * STEP_RUN
    y_bot_step = DECK_Y - N_STEPS * STEP_DROP
    for rx in (STAIR_X0 + 0.06, STAIR_X1 - 0.07):
        yd.beam(t, p["brace"], (rx, DECK_Y - 0.14, z_top), (rx, y_bot_step - 0.10, z_bot), 0.08, 0.14)

    for pz, top_h in ((z_top - 0.12, DECK_Y + 0.92), (z_bot + 0.15, y_bot_step + 0.95)):
        ph = top_h - BED_Y
        t.box((STAIR_X1 - 0.10, 0.5 * (BED_Y + top_h), pz), (0.18, ph, 0.18), p["piling"], sides="SNEWU",
              per={"U": p["pile_cap"]})
        if not far:
            t.box((STAIR_X0 + 0.07, 0.5 * (y_bot_step + top_h), pz), (0.10, top_h - y_bot_step, 0.10),
                  p["rail"], sides="SNEWU")

    # Twin sloped handrails guiding swimmers out of the water onto the dock
    yd.beam(t, p["rail"], (STAIR_X1 - 0.10, DECK_Y + 0.90, z_top - 0.12),
            (STAIR_X1 - 0.10, y_bot_step + 0.93, z_bot + 0.15), 0.08, 0.07, ends=True)
    if not far:
        yd.beam(t, p["rail"], (STAIR_X0 + 0.07, DECK_Y + 0.90, z_top - 0.12),
                (STAIR_X0 + 0.07, y_bot_step + 0.93, z_bot + 0.15), 0.08, 0.07, ends=True)
        yd.beam(t, p["rail"], (STAIR_X1 - 0.10, DECK_Y + 0.48, z_top - 0.12),
                (STAIR_X1 - 0.10, y_bot_step + 0.50, z_bot + 0.15), 0.06, 0.06)


def make_solid(b):
    for c, s in solid_boxes():
        b.hit(c, s)


sys.modules["its own walls"] = sh.own_solid("_own_solid", [], extra=make_solid)
ot.build(
    __file__,
    "its own walls",
    {"": dict(seed=4601)},
    paint,
    model,
    "NW 6.0 m modular timber private dock (deck y = 0.85 m above water y = 0, pilings to -5.5 m) "
    "with cast-iron mooring cleats and 8 slatted water-entry steps on the +X side.",
)
