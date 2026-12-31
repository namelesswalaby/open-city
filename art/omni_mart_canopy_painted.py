"""Omni Mart's canopy and pump islands, painted (`omni_mart_canopy_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image), sharing the station origin `(0, 0, 0)` with
`omni_mart_forecourt`, `omni_mart_sign_painted` and `omni_mart_shop_painted`. Keeps the exact
solid collision shape of `omni_mart_canopy`.

Run with:  python3 art/build.py omni_mart_canopy_painted
"""
import json
import math
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
import oc_trade as ot

with open(os.path.join(ROOT, "mods", "base", "brands", "omni_mart.json"), encoding="utf-8") as f:
    BRAND = json.load(f)
C = BRAND["colors"]

ISLANDS = (-5.5, 5.5)
CAN_Y, CAN_H, CAN_X, CAN_Z = 5.2, 0.95, 22.0, 11.0


def borrow_omni(want):
    """Borrow the exact solid collision mesh of `want` from art/omni_mart.py without writing its files."""
    class Done(Exception):
        pass

    kept = {}
    was_exp, was_prev = oc.export, oc.preview

    def catch(mname, parts, **_):
        if mname == want:
            kept["parts"] = parts
            raise Done
        for p in parts:
            p.bm.free()
            bpy.data.objects.remove(p.obj)
        return {"size_m": [1.0, 1.0, 1.0]}

    oc.export = catch
    oc.preview = lambda *a, **k: []
    try:
        runpy.run_path(os.path.join(HERE, "omni_mart.py"))
    except Done:
        pass
    finally:
        oc.export, oc.preview = was_exp, was_prev
    seen, solid, *rest = kept["parts"]
    for p in [seen] + rest:
        p.bm.free()
        bpy.data.objects.remove(p.obj)
    solid.finish()
    solid.obj.data.materials.clear()
    solid.obj.name = "solid-colonly"
    return solid.obj


def paint_emblem(r, cx, cy, h):
    """Paint Omni Mart's rounded plum tile, lime ring, and perspective road with plum dashes."""
    half = h * 0.48
    r.shade(r.box(cx - half + 0.02, cy - half - 0.025, cx + half + 0.025, cy + half - 0.01, soft=0.03), "#120816", 0.55)
    tile = r.box(cx - half, cy - half, cx + half, cy + half, soft=0.04)
    r.fill(C["tile"], tile)
    r.raised(cx - half + 0.01, cy - half + 0.01, cx + half - 0.01, cy + half - 0.01, 0.02,
             lit=op.mix(C["tile"], "#ffffff", 0.25), dark=C["trim"], a=0.6)
    ro, ri = h * 0.38, h * 0.265
    ring = np.clip(r.oval(cx, cy, ro, ro) - r.oval(cx, cy, ri, ri), 0, 1)
    r.shade(np.roll(ring, (2, 2), (0, 1)), "#160a1a", 0.45)
    r.fill(C["ring"], ring)
    road = r.poly([
        (cx - h * 0.20, cy - h * 0.31),
        (cx + h * 0.20, cy - h * 0.31),
        (cx + h * 0.018, cy + h * 0.21),
        (cx - h * 0.018, cy + h * 0.21),
    ])
    r.fill(C["road"], road)
    for y0, y1, w0, w1 in ((-0.26, -0.15, 0.024, 0.018), (-0.10, -0.02, 0.016, 0.012), (0.03, 0.095, 0.011, 0.008)):
        dash = r.poly([
            (cx - h * w0, cy + h * y0),
            (cx + h * w0, cy + h * y0),
            (cx + h * w1, cy + h * y1),
            (cx - h * w1, cy + h * y1),
        ])
        r.fill(C["dash"], dash)


def paint_fascia_base(r):
    r.fill(C["tile"])
    r.mottle(1.8, 0.45, 0.07)
    r.fill(C["trim"], r.box(0, 0, r.mw, 0.06))
    r.fill(op.mix(C["tile"], "#ffffff", 0.22), r.box(0, r.mh - 0.05, r.mw, r.mh), 0.55)
    # Lower lime brand ribbon
    r.shade(r.box(0, 0.14, r.mw, 0.17), "#16091a", 0.65)
    r.fill(C["ring"], r.box(0, 0.17, r.mw, 0.33))
    r.light(r.box(0, 0.29, r.mw, 0.33), "#ffffff", 0.25)
    for x in np.arange(2.2, r.mw - 0.2, 2.2):
        r.shade(r.box(x - 0.012, 0, x + 0.012, r.mh), "#150918", 0.48)
    for x in np.linspace(1.4, r.mw - 1.4, max(3, int(r.mw / 4.5))):
        r.drip(float(x), r.mh - 0.04, 0.38, 0.06, op.STAIN, 0.28)


def paint(s, st):
    p = {}

    # Road-facing (+Z) canopy fascia, 22.0 x 0.95 m
    r = p["fascia_front"] = s.place(880, 56, CAN_X, CAN_H, name="canopy road fascia")
    paint_fascia_base(r)
    paint_emblem(r, 4.8, 0.58, 0.72)
    m = sg.write(r, "OMNI MART", "gothic", 11.8, 0.41, 0.44, track=0.10, stretch=1.08)
    r.shade(sg.moved(r, m, 0.03, -0.03), "#140818", 0.75)
    r.fill(C["road"], m)
    r.sheet.lamps.append((r, 4.3, 0.18, 16.2, 0.90))

    # Rear (-Z) canopy fascia, 22.0 x 0.95 m
    r = p["fascia_back"] = s.place(528, 44, CAN_X, CAN_H, name="canopy rear fascia")
    paint_fascia_base(r)

    # End (±X) canopy fascia, 11.0 x 0.95 m with centered emblem
    r = p["fascia_end"] = s.place(440, 56, CAN_Z, CAN_H, name="canopy end fascia")
    paint_fascia_base(r)
    paint_emblem(r, CAN_Z * 0.5, 0.58, 0.68)
    r.sheet.lamps.append((r, CAN_Z * 0.5 - 0.45, 0.18, CAN_Z * 0.5 + 0.45, 0.90))

    # Soffit underside with 8 recessed lit panels, 21.8 x 10.8 m
    r = p["soffit"] = s.place(512, 256, 21.8, 10.8, name="canopy soffit")
    r.fill("#dfddd5")
    r.mottle(2.4, 2.4, 0.08)
    for x in np.arange(0.9, 21.8, 0.9):
        r.shade(r.box(x - 0.015, 0, x + 0.015, 10.8), op.SOOT, 0.22)
    r.shade(r.box(0, 0, 21.8, 0.22) + r.box(0, 10.58, 21.8, 10.8), op.SOOT, 0.35)
    for lx in (-7.5, -2.5, 2.5, 7.5):
        for lz in (-2.5, 2.5):
            cx, cy = 10.9 + lx, 5.4 - lz
            r.fill("#7d8184", r.box(cx - 1.14, cy - 0.54, cx + 1.14, cy + 0.54))
            r.fill("#fbf7ea", r.box(cx - 1.05, cy - 0.45, cx + 1.05, cy + 0.45))
            r.light(r.box(cx - 0.92, cy - 0.34, cx + 0.92, cy + 0.34), "#ffffff", 0.45)
            r.sheet.lamps.append((r, cx - 1.05, cy - 0.45, cx + 1.05, cy + 0.45))

    # Canopy top deck, 21.8 x 10.8 m
    r = p["roof"] = s.place(256, 128, 21.8, 10.8, name="canopy roof")
    r.fill("#525559")
    r.mottle(2.8, 2.8, 0.14)
    for x in np.arange(1.1, 21.8, 1.1):
        r.shade(r.box(x - 0.03, 0, x + 0.03, 10.8), "#25272a", 0.42)
    r.shade(r.oval(10.9, 5.4, 7.5, 3.6, soft=0.8), op.SOOT, 0.25)

    # Structural columns, 0.45 x 5.2 m
    r = p["column"] = s.place(48, 208, 0.45, CAN_Y, name="canopy column")
    r.fill("#eae7df")
    r.mottle(0.25, 0.9, 0.07)
    r.fill("#32353a", r.box(0, 0, 0.45, 0.42))
    r.fill(C["tile"], r.box(0, 1.35, 0.45, 1.55))
    r.fill(C["ring"], r.box(0, 1.55, 0.45, 1.63))
    r.shade(1 - op.ramp(r.Y, 0.0, 0.8), op.SOOT, 0.35)
    r.shade(op.ramp(r.Y, CAN_Y - 0.6, CAN_Y), op.SOOT, 0.45)

    # Concrete island kerb & top
    r = p["kerb_top"] = s.place(224, 56, 7.0, 1.5, name="island top")
    r.fill("#d4d1c7")
    r.mottle(1.1, 0.6, 0.12)
    for x in (1.75, 3.5, 5.25):
        r.shade(r.box(x - 0.015, 0, x + 0.015, 1.5), op.SOOT, 0.38)
    r.shade(r.oval(1.6, 0.75, 0.65, 0.45, soft=0.4) + r.oval(5.4, 0.75, 0.65, 0.45, soft=0.4), op.SOOT, 0.32)

    r = p["kerb_side"] = s.place(224, 24, 7.0, 0.24, name="island kerb")
    r.fill("#c7c3b8")
    r.mottle(0.8, 0.15, 0.14)
    r.fill("#d9b23a", r.box(0, 0.15, 7.0, 0.24), 0.75)
    r.shade(1 - op.ramp(r.Y, 0, 0.10), "#2e2c28", 0.55)

    # Yellow hazard bollard blocks at island ends
    r = p["bollard"] = s.place(48, 48, 0.8, 0.5, name="island bollard")
    r.fill("#dfb638")
    r.mottle(0.25, 0.25, 0.10)
    for y in (0.10, 0.28):
        r.fill("#222326", r.box(0, y, 0.8, y + 0.07), 0.88)
    r.shade(1 - op.ramp(r.Y, 0, 0.14), op.SOOT, 0.48)

    # Fuel dispenser front/back face (1.0 x 1.75 m)
    r = p["pump_face"] = s.place(128, 224, 1.0, 1.75, name="fuel pump face")
    r.fill("#e8e5dc")
    r.mottle(0.4, 0.5, 0.06)
    # Lower plum skirt + stainless kick plate
    r.fill(C["tile"], r.box(0.03, 0.14, 0.97, 0.74))
    r.fill("#9aa0a6", r.box(0.0, 0.0, 1.0, 0.14))
    m_sub = sg.write(r, "OMNI MART", "gothic", 0.50, 0.42, 0.10, track=0.06)
    r.fill(C["road"], m_sub)
    r.fill(C["ring"], r.box(0.08, 0.34, 0.92, 0.38))
    # Upper instrument bezel
    r.fill("#22252a", r.box(0.07, 0.78, 0.93, 1.66))
    r.raised(0.07, 0.78, 0.93, 1.66, 0.02, sunk=True)
    # Backlit digital sale & gallon LCD window
    r.fill("#8be0ce", r.box(0.16, 1.32, 0.68, 1.58))
    r.fill("#142824", sg.write(r, "32.50", "gothic", 0.42, 1.46, 0.09))
    r.fill("#142824", sg.write(r, "10.18 GAL", "gothic", 0.42, 1.35, 0.055))
    r.sheet.lamps.append((r, 0.16, 1.32, 0.68, 1.58))
    # Card reader & receipt slot on right
    r.fill("#3a3f47", r.box(0.72, 1.24, 0.89, 1.58))
    r.fill("#66cdaa", r.box(0.75, 1.46, 0.86, 1.54))
    for ky in (1.28, 1.33, 1.38):
        r.fill("#cfd4d8", r.box(0.75, ky, 0.86, ky + 0.03))
    # Three American octane grade selector panels: REGULAR 87, PLUS 89, DIESEL
    grades = (
        (0.12, "#c8382c", "REGULAR", "87"),
        (0.39, "#2d6da8", "PLUS", "89"),
        (0.66, "#2e7d4f", "DIESEL", "D2"),
    )
    for gx, col, label, code in grades:
        r.fill(col, r.box(gx, 0.84, gx + 0.22, 1.18))
        r.fill("#f7f4e8", sg.write(r, label, "gothic", gx + 0.11, 1.10, 0.036))
        r.fill("#f5d442", r.box(gx + 0.03, 0.88, gx + 0.19, 1.04))
        r.fill("#1b1c1f", sg.write(r, code, "gothic", gx + 0.11, 0.92, 0.085))
    r.shade(1 - op.ramp(r.Y, 0, 0.22), op.SOOT, 0.4)

    # Pump side (0.60 x 1.75 m) with nozzle boot recess
    r = p["pump_side"] = s.place(76, 224, 0.60, 1.75, name="fuel pump side")
    r.fill(C["tile"])
    r.mottle(0.3, 0.5, 0.07)
    r.fill("#9aa0a6", r.box(0, 0, 0.60, 0.14))
    r.fill("#1e2024", r.box(0.12, 0.68, 0.48, 1.38))
    r.fill("#9aa0a6", r.box(0.18, 0.82, 0.42, 1.18))

    # Lime pump valance cap & dark hose/holster swatch
    r = p["valance"] = s.place(96, 32, 1.05, 0.20, name="pump valance")
    r.fill(C["ring"])
    r.mottle(0.4, 0.1, 0.06)
    r.fill(C["tile"], sg.write(r, "SELF SERVE", "gothic", 0.525, 0.055, 0.09, track=0.06))

    p["dark"] = ot.flat(s, "nozzle hose", "#1b1c20", 0.05, 32, 32, (0.4, 0.4))
    return p


def model(t, p, st, far):
    fy0, fy1 = CAN_Y, CAN_Y + CAN_H
    x0, x1 = -CAN_X / 2 - 0.06, CAN_X / 2 + 0.06
    z0, z1 = -CAN_Z / 2 - 0.06, CAN_Z / 2 + 0.06

    # Canopy deck, soffit, roof, and 4 fascia faces
    t.face("south", x0, x1, fy0, fy1, z1, p["fascia_front"], whole=True, ground=False)
    t.face("north", x0, x1, fy0, fy1, z0, p["fascia_back"], whole=True, ground=False)
    t.face("east", z0, z1, fy0, fy1, x1, p["fascia_end"], whole=True, ground=False)
    t.face("west", z0, z1, fy0, fy1, x0, p["fascia_end"], whole=True, ground=False)
    t.flat_up(x0, x1, z0, z1, fy0, p["soffit"], down=True, whole=True)
    t.flat_up(x0, x1, z0, z1, fy1, p["roof"], whole=True)

    # Islands, columns, bollards, and 4 fuel dispensers
    for ix in ISLANDS:
        t.box((ix, 0.12, 0.0), (7.0, 0.24, 1.5), p["kerb_side"], sides="SNEWU", per={"U": p["kerb_top"]})
        t.box((ix, CAN_Y / 2, 0.0), (0.45, CAN_Y, 0.45), p["column"], sides="SNEW")
        for e in (-1, 1):
            t.box((ix + e * 3.4, 0.25, 0.0), (0.35, 0.50, 1.60), p["bollard"], sides="SNEWU")
        for px in (ix - 1.9, ix + 1.9):
            t.box((px, 1.10, 0.0), (1.0, 1.75, 0.60), p["pump_face"], sides="SNEWU",
                  per={"E": p["pump_side"], "W": p["pump_side"], "U": p["dark"]})
            t.box((px, 2.05, 0.0), (1.05, 0.20, 0.65), p["valance"], sides="SNEWUD",
                  per={"U": p["valance"], "D": p["dark"]})
            if not far:
                for side in (-1, 1):
                    t.box((px + 0.44, 1.00, side * 0.34), (0.10, 0.34, 0.08), p["dark"], sides="SNEWUD")
                    t.box((px + 0.42, 0.58, side * 0.38), (0.05, 0.56, 0.05), p["dark"], sides="SNEW")


def build():
    name = "omni_mart_canopy_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    oc.reset()
    solid = borrow_omni("omni_mart_canopy")
    st = {"seed": 3761}
    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=st["seed"])
    p = paint(s, st)
    ot.pack(s)
    s.save(png)
    t = ot.T(s, False)
    model(t, p, st, False)
    t.k.make(name, png)
    bad = ot.uncovered(solid, t.k)
    print("OC_BUILD   solid with nothing drawn within 0.4 m: %d %s" % (len(bad), bad[:12]))
    op.export_painted(
        name,
        ROOT,
        "Omni Mart's canopy and two pump islands (22 x 11 m at 5.2 m), painted on one sheet. "
        "One role, `painted`, in its own colours: not for a block to tint. Same solid shape as omni_mart_canopy.",
    )
    oc.reset()
    small = png.replace("_sheet", "_far_sheet")
    s.save(small, shrink=4)
    tf = ot.T(s, True)
    model(tf, p, st, True)
    tf.k.make(name + "_far", small)
    op.export_painted(name + "_far", ROOT, "From far off: the same picture a quarter the size, one surface. No solid shape.")
    oc.reset()


if __name__ == "__main__":
    build()
