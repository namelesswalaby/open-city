"""NW waterside asset: 4.6 m x 1.65 m flat-bottomed aluminum river/fishing skiff (`aluminum_skiff` + `_far`).

Single painted-sheet material (`painted`, 1 image).
Game axes (matching `motorboat.glb`): bow forward at +Z = +2.30 m, flat transom stern at -Z = -2.30 m
(4.60 m hull length), beam X = -0.825..+0.825 m (1.65 m hull width), flat bottom resting at y = 0.00 m,
plus clamped 15 HP rear outboard motor at -Z with forward-reaching steering tiller arm & twist-grip
throttle over the stern thwart.

Run with:  python3 art/build.py aluminum_skiff
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot
import oc_yard as yd

# 5-station flat-bottomed flared aluminum jon/river skiff hull:
# (z, bottom_y, sheer_y, half_chine_w, half_gunwale_w)
STATIONS = (
    (-2.30, 0.03, 0.56, 0.58, 0.78),   # reinforced flat transom
    (-1.15, 0.00, 0.54, 0.63, 0.825),  # aft-midships (max 1.65 m beam)
    (0.25,  0.00, 0.55, 0.63, 0.825),  # forward-midships (max 1.65 m beam)
    (1.45,  0.04, 0.60, 0.50, 0.71),   # forward flare
    (2.30,  0.24, 0.66, 0.24, 0.38),   # squared raked jon-skiff bow
)
WALL_T = 0.045
SOLE_T = 0.05


def solid_boxes():
    return [
        # Main hull solid footprint (4.60 m x 1.65 m)
        ((0.0, 0.28, -0.10), (1.62, 0.56, 3.80)),
        ((0.0, 0.38, 2.00), (0.95, 0.52, 0.60)),
        # Clamped rear outboard motor solid
        ((0.0, 0.42, -2.50), (0.36, 0.96, 0.44)),
    ]


def paint(s, st):
    p = {}

    # Brushed marine aluminum hull side (4.60 m along Z x 0.68 m tall)
    r = p["hull_side"] = s.place(460, 80, 4.60, 0.68, name="aluminum hull side")
    r.fill("#adb5bc")
    r.mottle(1.2, 0.16, 0.07, warm=False)
    r.mottle(0.25, 0.03, 0.04, warm=False)
    # Pressed longitudinal stiffening strakes & rivet lines
    for ry in (0.18, 0.34, 0.50):
        r.light(r.box(0, ry + 0.012, 4.60, ry + 0.028), "#eef3f7", 0.42)
        r.shade(r.box(0, ry - 0.012, 4.60, ry + 0.008), "#5a626a", 0.55)
    for rx in np.linspace(0.35, 4.25, 11):
        r.shade(r.box(float(rx) - 0.008, 0.06, float(rx) + 0.008, 0.60), "#6d757d", 0.35)
        for ry in np.linspace(0.10, 0.56, 6):
            r.fill("#666e75", r.oval(float(rx), float(ry), 0.009, 0.009))
    # Dark forest-green river registration stripe & generic NW hull number
    r.fill("#28483a", r.box(0.20, 0.44, 4.40, 0.52), 0.88)
    r.fill("#1c2422", sg.write(r, "NW 4182 R", "gothic", 3.62, 0.32, 0.085, track=0.05))
    # Subtle river waterline scum & oxidation along lower chine
    r.shade(1 - op.ramp(r.Y, 0.0, 0.18), "#4c5244", 0.45)

    # Outer flat bottom & transom plate
    r = p["hull_bottom"] = s.place(165, 460, 1.65, 4.60, name="aluminum hull bottom")
    r.fill("#848c92")
    r.mottle(0.5, 1.4, 0.10, warm=False)
    for sx in (0.38, 0.66, 0.99, 1.27):
        r.shade(r.box(sx - 0.02, 0.15, sx + 0.02, 4.40), "#4b5258", 0.55)
        r.light(r.box(sx + 0.02, 0.15, sx + 0.04, 4.40), "#c8d0d6", 0.35)

    # Inner olive-grey non-slip sole with pressed ribs (1.30 x 3.80 m)
    r = p["sole"] = s.place(140, 380, 1.30, 3.80, name="skiff inner sole")
    r.fill("#6f786d")
    r.mottle(0.45, 0.9, 0.10)
    for zy in np.arange(0.28, 3.65, 0.34):
        r.shade(r.box(0.06, float(zy) - 0.02, 1.24, float(zy)), "#3c423b", 0.65)
        r.light(r.box(0.06, float(zy), 1.24, float(zy) + 0.025), "#9ea89c", 0.35)
    r.shade((r.X < 0.10) | (r.X > 1.20), "#333832", 0.40)

    # Aluminum bench thwarts with olive non-slip seat pads (1.50 x 0.40 m)
    r = p["bench"] = s.place(160, 48, 1.50, 0.40, name="aluminum thwart bench")
    r.fill("#9fa8af")
    r.mottle(0.4, 0.15, 0.07, warm=False)
    r.fill("#535e52", r.box(0.14, 0.06, 1.36, 0.34))
    r.raised(0.14, 0.06, 1.36, 0.34, 0.018, a=0.45)
    for rx in np.linspace(0.08, 1.42, 12):
        r.fill("#5b636a", r.oval(float(rx), 0.03, 0.010, 0.010))
        r.fill("#5b636a", r.oval(float(rx), 0.37, 0.010, 0.010))

    p["alu_trim"] = ot.flat(s, "extruded aluminum", "#b9c1c8", 0.05, 48, 48, (0.5, 0.5))
    p["inner_wall"] = ot.flat(s, "skiff inner wall", "#8b948e", 0.08, 64, 64, (1.0, 0.6))

    # Outboard motor cowling (0.42 x 0.34 m)
    r = p["cowling"] = s.place(84, 68, 0.42, 0.34, name="outboard cowling")
    r.fill("#25292e")
    r.mottle(0.2, 0.15, 0.06, warm=False)
    r.fill("#cfd5db", r.box(0.03, 0.12, 0.39, 0.21))
    r.fill("#28483a", r.box(0.03, 0.09, 0.39, 0.12))
    r.fill("#1d2024", sg.write(r, "15", "gothic", 0.10, 0.135, 0.062))
    r.fill("#1d2024", sg.write(r, "4 STROKE", "gothic", 0.28, 0.15, 0.034, track=0.03))
    for vy in (0.25, 0.28, 0.31):
        r.fill("#111316", r.box(0.06, vy, 0.20, vy + 0.014))

    p["motor_dark"] = ot.flat(s, "outboard leg", "#2b3036", 0.06, 48, 48, (0.4, 0.4))
    p["rubber"] = ot.flat(s, "tiller rubber grip", "#191a1d", 0.06, 32, 32, (0.3, 0.3))

    # Portable red 6-gallon fuel tank (0.46 x 0.26 m)
    r = p["fuel_tank"] = s.place(64, 44, 0.46, 0.26, name="portable fuel tank")
    r.fill("#b83228")
    r.mottle(0.2, 0.15, 0.08)
    r.raised(0.04, 0.04, 0.42, 0.22, 0.025)
    r.fill("#f2ede0", sg.write(r, "GASOLINE", "gothic", 0.23, 0.10, 0.055, track=0.04))

    p["oar_wood"] = yd.planks(s, "stowed wood oar", "#9c784c", 0.08, 1.8, 0.16, px=48)
    return p


def quad2(t, r, pts, at=None, light=0.95):
    """Single-sided quad with explicit UVs and light factor."""
    uvs = at or [(0, 0), (r.mw, 0), (r.mw, r.mh), (0, r.mh)]
    sh.shape(t, r, pts, uvs, light=light)


def model(t, p, st, far):
    z_min, z_max = STATIONS[0][0], STATIONS[-1][0]
    span_z = z_max - z_min

    # 1. Lofted flared outer & inner hull panels between the 5 stations
    for i in range(len(STATIONS) - 1):
        z0, by0, sy0, cw0, gw0 = STATIONS[i]
        z1, by1, sy1, cw1, gw1 = STATIONS[i + 1]
        u0 = (z0 - z_min)
        u1 = (z1 - z_min)

        # Outer flat bottom (facing down: normal -Y)
        quad2(t, p["hull_bottom"],
              [(-cw0, by0, z0), (cw0, by0, z0), (cw1, by1, z1), (-cw1, by1, z1)],
              [(0.825 - cw0, u0), (0.825 + cw0, u0), (0.825 + cw1, u1), (0.825 - cw1, u1)],
              light=0.68)

        # Inner sole (facing up: normal +Y)
        ic0, ic1 = max(0.14, cw0 - WALL_T), max(0.14, cw1 - WALL_T)
        iby0, iby1 = by0 + SOLE_T, by1 + SOLE_T
        quad2(t, p["sole"],
              [(-ic0, iby0, z1 if False else z0), (-ic1, iby1, z1), (ic1, iby1, z1), (ic0, iby0, z0)],
              [(0.65 - ic0, min(3.8, u0)), (0.65 - ic1, min(3.8, u1)),
               (0.65 + ic1, min(3.8, u1)), (0.65 + ic0, min(3.8, u0))],
              light=0.92)

        # Starboard (+X) outer hull side (viewer at +X looking -X: left is +Z (z1), right is -Z (z0))
        quad2(t, p["hull_side"],
              [(cw1, by1, z1), (cw0, by0, z0), (gw0, sy0, z0), (gw1, sy1, z1)],
              [(4.60 - u1, by1), (4.60 - u0, by0), (4.60 - u0, sy0), (4.60 - u1, sy1)],
              light=0.94)
        # Port (-X) outer hull side (viewer at -X looking +X: left is -Z (z0), right is +Z (z1))
        quad2(t, p["hull_side"],
              [(-cw0, by0, z0), (-cw1, by1, z1), (-gw1, sy1, z1), (-gw0, sy0, z0)],
              [(u0, by0), (u1, by1), (u1, sy1), (u0, sy0)],
              light=0.94)

        # Inner starboard & port walls + extruded gunwale caps
        ig0, ig1 = gw0 - WALL_T, gw1 - WALL_T
        quad2(t, p["inner_wall"],
              [(ic0, iby0, z0), (ic1, iby1, z1), (ig1, sy1, z1), (ig0, sy0, z0)], light=0.86)
        quad2(t, p["inner_wall"],
              [(-ic1, iby1, z1), (-ic0, iby0, z0), (-ig0, sy0, z0), (-ig1, sy1, z1)], light=0.86)

        # Gunwale top ledges (port & starboard)
        quad2(t, p["alu_trim"],
              [(ig0, sy0, z0), (ig1, sy1, z1), (gw1, sy1, z1), (gw0, sy0, z0)], light=1.0)
        quad2(t, p["alu_trim"],
              [(-gw0, sy0, z0), (-gw1, sy1, z1), (-ig1, sy1, z1), (-ig0, sy0, z0)], light=1.0)

    # 2. Transom (-Z = -2.30 m) outer & inner faces + top cap
    zt, byt, syt, cwt, gwt = STATIONS[0]
    quad2(t, p["hull_side"],
          [(cwt, byt, zt), (-cwt, byt, zt), (-gwt, syt, zt), (gwt, syt, zt)],
          [(0.2, byt), (1.8, byt), (1.8, syt), (0.2, syt)], light=0.92)
    quad2(t, p["inner_wall"],
          [(-(cwt - WALL_T), byt + SOLE_T, zt + WALL_T), (cwt - WALL_T, byt + SOLE_T, zt + WALL_T),
           (gwt - WALL_T, syt, zt + WALL_T), (-(gwt - WALL_T), syt, zt + WALL_T)], light=0.84)
    quad2(t, p["alu_trim"],
          [(-gwt, syt, zt + WALL_T), (gwt, syt, zt + WALL_T), (gwt, syt, zt), (-gwt, syt, zt)], light=1.0)

    # 3. Squared jon-skiff bow plate (+Z = +2.30 m) & raised triangular/trapezoid bow casting cap
    zb, byb, syb, cwb, gwb = STATIONS[-1]
    quad2(t, p["hull_side"],
          [(-cwb, byb, zb), (cwb, byb, zb), (gwb, syb, zb), (-gwb, syb, zb)],
          [(0.2, byb), (0.9, byb), (1.0, syb), (0.1, syb)], light=0.96)
    # Bow deck cap from z = +1.55 to +2.30 m (normal +Y upward, tucked inside flared gunwales)
    z_deck0, y_deck0, w_deck0 = 1.55, 0.59, 0.62
    quad2(t, p["bench"],
          [(-w_deck0, y_deck0, z_deck0), (w_deck0, y_deck0, z_deck0), (gwb - WALL_T, syb, zb), (-(gwb - WALL_T), syb, zb)][::-1],
          [(0.0, 0.0), (0.35, 0.40), (1.15, 0.40), (1.50, 0.0)], light=1.0)
    quad2(t, p["inner_wall"],
          [(w_deck0, y_deck0 - 0.14, z_deck0), (-w_deck0, y_deck0 - 0.14, z_deck0),
           (-w_deck0, y_deck0, z_deck0), (w_deck0, y_deck0, z_deck0)], light=0.80)

    # 4. Three riveted aluminum thwart benches (flared frustums tucked cleanly inside hull chines!)
    benches = (
        (-1.25, 0.36, 1.08, 1.32, 0.40),
        (0.05,  0.37, 1.12, 1.36, 0.40),
        (1.12,  0.39, 0.92, 1.16, 0.36),
    )
    for bz, by_top, bw_bot, bw_top, bd in benches:
        sh.frustum(t, p["inner_wall"], 0.0, bz, bw_bot, bd, 0.07, bw_top, bd, by_top, top=p["bench"])

    # 5. Clamped 15 HP Rear Outboard Motor & Forward-Reaching Tiller Arm
    # Transom mounting bracket
    t.box((0.0, 0.53, -2.31), (0.20, 0.16, 0.14), p["motor_dark"], sides="SNEWUD")
    # Sculpted upper motor cowling
    t.box((0.0, 0.74, -2.49), (0.30, 0.32, 0.42), p["motor_dark"], sides="SNEWUD",
          per={"E": p["cowling"], "W": p["cowling"]})
    # Lower drive shaft leg, anti-cavitation plate, skeg & propeller hub
    t.box((0.0, 0.24, -2.48), (0.11, 0.68, 0.18), p["motor_dark"], sides="SNEWUD")
    t.box((0.0, 0.02, -2.51), (0.24, 0.025, 0.26), p["motor_dark"], sides="SNEWUD")
    if not far:
        t.box((0.0, -0.13, -2.48), (0.03, 0.16, 0.18), p["motor_dark"], sides="SNEWD")
        t.box((0.0, -0.06, -2.58), (0.09, 0.09, 0.14), p["rubber"], sides="SNEWUD")
        # Three propeller blades
        for ang in (0, 120, 240):
            rad = math.radians(ang)
            dx, dy = 0.13 * math.cos(rad), 0.13 * math.sin(rad)
            yd.beam(t, p["rubber"], (0.0, -0.06, -2.62), (dx, -0.06 + dy, -2.63), 0.055, 0.016, ends=True)

    # Forward-reaching aluminum outboard tiller arm + ribbed black rubber twist-grip throttle!
    yd.beam(t, p["alu_trim"], (-0.09, 0.64, -2.28), (-0.15, 0.69, -1.78), 0.048, 0.048)
    yd.beam(t, p["rubber"], (-0.15, 0.69, -1.78), (-0.18, 0.71, -1.52), 0.054, 0.054, ends=True)

    if far:
        return

    # 6. Near props: portable red 6-gal fuel tank in stern well, bow carry handle, and stowed oar
    t.box((-0.32, 0.17, -1.88), (0.44, 0.24, 0.30), p["fuel_tank"], sides="SNEWU")
    t.box((-0.24, 0.31, -1.88), (0.06, 0.05, 0.06), p["rubber"], sides="SNEWU")
    yd.beam(t, p["rubber"], (-0.18, 0.29, -1.88), (-0.04, 0.56, -2.28), 0.025, 0.025)
    # Bow grab handle & corner transom gussets
    t.box((0.0, syb + 0.03, zb - 0.08), (0.22, 0.04, 0.05), p["alu_trim"], sides="SNEWU")
    for sx in (-1, 1):
        quad2(t, p["alu_trim"],
              [(sx * (gwt - 0.24), syt + 0.005, zt), (sx * gwt, syt + 0.005, zt),
               (sx * gwt, syt + 0.005, zt + 0.26), (sx * (gwt - 0.04), syt + 0.005, zt + 0.26)]
              if sx > 0 else
              [(sx * gwt, syt + 0.005, zt), (sx * (gwt - 0.24), syt + 0.005, zt),
               (sx * (gwt - 0.04), syt + 0.005, zt + 0.26), (sx * gwt, syt + 0.005, zt + 0.26)],
              light=1.0)
    # Stowed wooden oar resting along starboard inner sole
    yd.beam(t, p["oar_wood"], (0.46, 0.12, -0.95), (0.42, 0.14, 1.05), 0.045, 0.045, ends=True)
    t.box((0.41, 0.14, 1.24), (0.13, 0.024, 0.42), p["oar_wood"], sides="SNEWUD")


def make_solid(b):
    for c, s in solid_boxes():
        b.hit(c, s)


sys.modules["its own walls"] = sh.own_solid("_own_solid", [], extra=make_solid)
ot.build(
    __file__,
    "its own walls",
    {"": dict(seed=4603)},
    paint,
    model,
    "4.6 m x 1.65 m flat-bottomed welded aluminum river/fishing skiff with 3 riveted thwart "
    "benches, portable fuel tank, stowed oar, and clamped 15 HP rear outboard motor with "
    "forward-reaching tiller handle.",
)
