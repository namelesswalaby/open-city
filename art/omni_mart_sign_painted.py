"""Omni Mart's tall highway sign, painted (`omni_mart_sign_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image), standing at the station's shared-origin offset
`x = -12.0, z = +5.0` (two posts to 17.5 m, double-sided emblem + OMNI MART cabinet at 15.4 m,
double-sided American fuel price panel at 11.6 m). Keeps the exact solid collision shape of
`omni_mart_sign`.

Run with:  python3 art/build.py omni_mart_sign_painted
"""
import json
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

SX, SZ = -12.0, 5.0
POST_H, BOARD_Y, BOARD_H, BOARD_W = 17.5, 15.4, 4.2, 4.4
PRICE_Y, PRICE_H, PRICE_W = 11.6, 2.6, 4.0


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
    half = h * 0.47
    r.shade(r.box(cx - half + 0.04, cy - half - 0.05, cx + half + 0.05, cy + half - 0.02, soft=0.05), "#120816", 0.55)
    r.fill(op.mix(C["tile"], "#ffffff", 0.08), r.box(cx - half, cy - half, cx + half, cy + half, soft=0.06))
    r.raised(cx - half + 0.02, cy - half + 0.02, cx + half - 0.02, cy + half - 0.02, 0.04,
             lit=op.mix(C["tile"], "#ffffff", 0.25), dark=C["trim"], a=0.55)
    ro, ri = h * 0.38, h * 0.265
    ring = np.clip(r.oval(cx, cy, ro, ro) - r.oval(cx, cy, ri, ri), 0, 1)
    r.shade(np.roll(ring, (3, 3), (0, 1)), "#140818", 0.5)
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


def paint(s, st):
    p = {}

    # Main sign cabinet face (4.4 m wide x 4.2 m tall)
    r = p["board"] = s.place(440, 420, BOARD_W, BOARD_H, name="pylon main board")
    r.fill(C["tile"])
    r.mottle(1.2, 1.0, 0.06)
    sg.frame_of(r, C["trim"], 0.14)
    r.fill(C["ring"], r.box(0.16, 0.16, BOARD_W - 0.16, BOARD_H - 0.16) - r.box(0.22, 0.22, BOARD_W - 0.22, BOARD_H - 0.22))
    paint_emblem(r, BOARD_W * 0.5, 2.75, 2.15)
    m = sg.write(r, "OMNI MART", "gothic", BOARD_W * 0.5, 0.56, 0.54, track=0.07, stretch=1.02)
    r.shade(sg.moved(r, m, 0.035, -0.035), "#120716", 0.78)
    r.fill(C["road"], m)
    m_sub = sg.write(r, "GAS • COFFEE • OPEN 24 HRS", "gothic", BOARD_W * 0.5, 0.28, 0.14, track=0.08)
    r.fill(C["ring"], m_sub)
    for x in (0.9, 2.1, 3.5):
        r.drip(x, BOARD_H - 0.12, 0.55, 0.06, op.STAIN, 0.25)
    r.sheet.lamps.append((r, 0.22, 0.22, BOARD_W - 0.22, BOARD_H - 0.22))

    # Price cabinet face (4.0 m wide x 2.6 m tall)
    r = p["price"] = s.place(400, 260, PRICE_W, PRICE_H, name="pylon price board")
    r.fill(C["road"])
    r.mottle(1.0, 0.7, 0.05)
    sg.frame_of(r, C["trim"], 0.11)
    rows = (
        (1.78, C["tile"], "REGULAR", "3.19"),
        (1.04, "#28588a", "PLUS", "3.49"),
        (0.30, "#246440", "DIESEL", "3.69"),
    )
    for ry, badge_col, grade, val in rows:
        r.fill(badge_col, r.box(0.22, ry, 1.92, ry + 0.56))
        r.raised(0.22, ry, 1.92, ry + 0.56, 0.02, a=0.45)
        mg = sg.write(r, grade, "gothic", 1.07, ry + 0.15, 0.25, track=0.05)
        r.fill("#fbf8ef", mg)
        # Digital / flip-digit price window
        r.fill("#191b1f", r.box(2.04, ry - 0.02, 3.78, ry + 0.58))
        r.raised(2.04, ry - 0.02, 3.78, ry + 0.58, 0.025, sunk=True)
        for dx in (2.52, 2.98, 3.42):
            r.shade(r.box(dx - 0.01, ry, dx + 0.01, ry + 0.56), "#0b0c0e", 0.6)
        mp = sg.write(r, val, "gothic", 2.86, ry + 0.09, 0.38, track=0.06)
        r.fill("#f0c93d", mp)
        m9 = sg.write(r, "9", "gothic", 3.63, ry + 0.30, 0.16)
        r.fill("#f0c93d", m9)
    r.sheet.lamps.append((r, 0.16, 0.16, PRICE_W - 0.16, PRICE_H - 0.16))

    # Lime top/bottom sign caps
    r = p["ring_cap"] = s.place(192, 28, 4.6, 0.22, name="sign lime cap")
    r.fill(C["ring"])
    r.mottle(0.8, 0.1, 0.07)
    r.light(r.box(0, 0.15, 4.6, 0.22), "#ffffff", 0.3)
    r.shade(r.box(0, 0, 4.6, 0.05), "#223410", 0.45)

    # Dark plum steel posts & cabinet edge return
    r = p["post"] = s.place(48, 256, 0.35, POST_H, name="pylon steel post")
    r.fill(C["trim"])
    r.mottle(0.25, 2.0, 0.08)
    for y in np.arange(2.5, POST_H, 2.5):
        r.shade(r.box(0, y - 0.03, 0.35, y + 0.03), "#0e0610", 0.6)
        r.light(r.box(0, y + 0.03, 0.35, y + 0.06), "#8a6a92", 0.25)
    r.shade(1 - op.ramp(r.Y, 0, 1.4), op.SOOT, 0.5)

    p["edge"] = ot.flat(s, "cabinet edge", C["trim"], 0.06, 48, 48, (0.6, 0.6))

    # Concrete plinth base (3.6 x 0.6 m)
    r = p["base_side"] = s.place(160, 36, 3.6, 0.6, name="concrete plinth side")
    r.fill("#aba79e")
    r.mottle(0.8, 0.3, 0.14)
    r.fill("#c5c1b7", r.box(0, 0.50, 3.6, 0.60))
    r.shade(1 - op.ramp(r.Y, 0, 0.22), "#3a3832", 0.55)

    r = p["base_top"] = s.place(80, 160, 1.4, 3.6, name="concrete plinth top")
    r.fill("#bcb8ae")
    r.mottle(0.6, 0.8, 0.12)
    for dz in (-1.3, 1.3):
        r.shade(r.box(0.42, 1.8 + dz - 0.28, 0.98, 1.8 + dz + 0.28, soft=0.05), op.SOOT, 0.45)
    return p


def model(t, p, st, far):
    # Concrete base at (SX, 0.3, SZ)
    t.box((SX, 0.30, SZ), (1.40, 0.60, 3.60), p["base_side"], sides="SNEWU", per={"U": p["base_top"]})
    # Twin tall steel posts
    for dz in (-1.30, 1.30):
        t.box((SX, POST_H / 2, SZ + dz), (0.35, POST_H, 0.35), p["post"], sides="SNEWU", per={"U": p["edge"]})
    # Main sign cabinet facing ±X
    t.box((SX, BOARD_Y, SZ), (0.56, BOARD_H, BOARD_W), p["edge"], sides="SNEWUD",
          per={"E": p["board"], "W": p["board"]})
    # Lime accent caps above and below main cabinet
    for sy in (BOARD_Y + BOARD_H / 2 + 0.10, BOARD_Y - BOARD_H / 2 - 0.10):
        t.box((SX, sy, SZ), (0.62, 0.20, BOARD_W + 0.20), p["ring_cap"], sides="SNEWUD")
    # Fuel price cabinet below main board facing ±X
    t.box((SX, PRICE_Y, SZ), (0.46, PRICE_H, PRICE_W), p["edge"], sides="SNEWUD",
          per={"E": p["price"], "W": p["price"]})


def build():
    name = "omni_mart_sign_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    oc.reset()
    solid = borrow_omni("omni_mart_sign")
    st = {"seed": 3762}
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
        "Omni Mart's 17.5 m tall double-sided highway pylon sign at station offset (-12, +5), painted on one sheet. "
        "One role, `painted`, in its own colours: not for a block to tint. Same solid shape as omni_mart_sign.",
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
