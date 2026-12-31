"""Omni Mart's convenience shop behind the pumps, painted (`omni_mart_shop_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image), standing at the station's shared-origin offset
`x = -8..+8, z = -24..-14` with its open 2.0 x 2.5 m front doorway at `x = 0, z = -14`, walk-in
`inside` room (gondola shelves, 9-door beverage coolers, checkout counter & POS register, coffee
bar), and exterior packaged-ice chest, trash bin, and tire air pedestal. Keeps the exact solid
collision shape of `omni_mart_shop`.

Run with:  python3 art/build.py omni_mart_shop_painted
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

W, E, N, S = -8.0, 8.0, -24.0, -14.0
SH, T = 4.2, 0.3
DOOR_W, DOOR_H = 2.0, 2.5
DOOR_HOLE = [(0.0, DOOR_W, 0.0, DOOR_H)]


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
    half = h * 0.48
    r.shade(r.box(cx - half + 0.025, cy - half - 0.03, cx + half + 0.03, cy + half - 0.01, soft=0.035), "#120816", 0.55)
    r.fill(op.mix(C["tile"], "#ffffff", 0.08), r.box(cx - half, cy - half, cx + half, cy + half, soft=0.045))
    r.raised(cx - half + 0.015, cy - half + 0.015, cx + half - 0.015, cy + half - 0.015, 0.025,
             lit=op.mix(C["tile"], "#ffffff", 0.25), dark=C["trim"], a=0.55)
    ro, ri = h * 0.38, h * 0.265
    ring = np.clip(r.oval(cx, cy, ro, ro) - r.oval(cx, cy, ri, ri), 0, 1)
    r.shade(np.roll(ring, (2, 2), (0, 1)), "#140818", 0.48)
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


def paint_wall_base(r, stripe=False):
    """Cream stucco over split-face buff masonry wainscot."""
    r.fill("#e7e1d3")
    r.mottle(1.8, 1.2, 0.06)
    f = (r.Y / 0.28) % 1.0
    u = (r.X / 0.56 + 0.5 * (np.floor(r.Y / 0.28) % 2)) % 1.0
    r.shade(np.maximum(f < 0.07, u < 0.035), op.SOOT, 0.16)
    # Split-face buff block skirt up to y = 0.62 m
    skirt = r.box(0, 0, r.mw, 0.62)
    r.fill("#b8ae9c", skirt)
    bf = (r.Y / 0.155) % 1.0
    bu = (r.X / 0.40 + 0.5 * (np.floor(r.Y / 0.155) % 2)) % 1.0
    r.shade(skirt * np.maximum(bf < 0.12, bu < 0.05), "#6d6558", 0.45)
    r.fill("#cfc9bc", r.box(0, 0.62, r.mw, 0.69))
    if stripe:
        r.shade(r.box(0, 3.47, r.mw, 3.51), "#1d0f22", 0.5)
        r.fill(C["ring"], r.box(0, 3.51, r.mw, 3.69))
        r.fill(C["tile"], r.box(0, 3.69, r.mw, 3.82))
    ot.foot(r, 0.28)
    ot.under(r, 0.42, 0.45)


def paint_window_bay(r, x0, x1, posters):
    """Paint a 5.8 x 2.5 m aluminum-framed storefront glass bay at y = 0.5..3.0 m."""
    y0, y1 = 0.50, 3.00
    r.fill("#35393f", r.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06))
    r.fill("#b8b4aa", r.box(x0 - 0.10, y0 - 0.12, x1 + 0.10, y0 - 0.04))
    panes = 3
    pw = (x1 - x0) / panes
    for i in range(panes):
        px0, px1 = x0 + i * pw + 0.045, x0 + (i + 1) * pw - 0.045
        op.pane(r, px0, y0 + 0.04, px1, y1 - 0.04, seed_x=x0 + i * 1.7, warm=0.62, lights=True)
        # Warm glimpse of lit beverage coolers and snack gondolas inside
        r.fill("#9fd4e0", r.box(px0 + 0.16, y0 + 0.65, px1 - 0.16, y0 + 1.85), 0.28)
        for sy in (y0 + 0.85, y0 + 1.20, y0 + 1.55):
            r.fill("#282c30", r.box(px0 + 0.16, sy, px1 - 0.16, sy + 0.04), 0.55)
        for k in range(6):
             col = ("#c8382c", "#e0a020", "#2e7d4f", "#3a6fb0", "#ece6d6", "#8a4fa0")[(i + k) % 6]
             bx = px0 + 0.14 + k * ((px1 - px0 - 0.34) / 6.0)
             r.fill(col, r.box(bx, y0 + 0.14, bx + 0.18, y0 + 0.48), 0.72)
    # Taped American convenience posters centered cleanly inside individual glass panes
    for pane_idx, py, bg, ink, line1, line2 in posters:
        cx = x0 + (pane_idx + 0.5) * pw
        r.shade(r.box(cx - 0.56, py - 0.36, cx + 0.58, py + 0.34), "#101418", 0.45)
        r.fill(bg, r.box(cx - 0.54, py - 0.34, cx + 0.54, py + 0.34))
        h1 = sg.fitted(line1, "gothic", 0.94, 0.135)
        h2 = sg.fitted(line2, "gothic", 0.94, 0.105)
        r.fill(ink, sg.write(r, line1, "gothic", cx, py + 0.05, h1, track=0.03))
        r.fill(ink, sg.write(r, line2, "gothic", cx, py - 0.18, h2, track=0.04))


def paint(s, st):
    p = {}

    # Front wall (+Z), 16.0 x 4.4 m (covers wall + 0.2 m roof slab edge; doorway cut at x = 0, w = 2.0, h = 2.5)
    r = p["front"] = s.place(640, 176, 16.0, SH + 0.20, name="shop front wall")
    paint_wall_base(r, stripe=False)
    paint_window_bay(
        r, 0.80, 6.60,
        [
            (0, 1.95, "#f6f0dc", C["tile"], "HOT COFFEE", "FRESH BREWED"),
            (2, 1.25, C["ring"], "#1a2210", "OPEN 24 HRS", "ATM INSIDE"),
        ],
    )
    paint_window_bay(
        r, 9.40, 15.20,
        [
            (0, 1.95, "#f6f0dc", "#a3241c", "COLD DRINKS", "SNACKS & MAPS"),
            (2, 1.25, "#e6eef6", "#1d3f6e", "PACKAGED ICE", "ROAD SUPPLIES"),
        ],
    )
    # Doorway frame & glazed transom above doorway (x = 7.0..9.0 on 0..16 piece)
    r.fill("#35393f", r.box(6.88, 0.0, 9.12, 3.08))
    op.pane(r, 7.04, 2.58, 8.96, 3.00, seed_x=8.0, warm=0.65, lights=True)
    r.fill("#f7f4e8", sg.write(r, "OPEN 24 HOURS", "gothic", 8.0, 2.73, 0.11, track=0.06))

    # Projecting shop fascia (16.4 x 1.30 m)
    r = p["fascia"] = s.place(656, 72, 16.4, 1.30, name="shop front fascia")
    r.fill(C["tile"])
    r.mottle(1.6, 0.5, 0.07)
    r.fill(C["trim"], r.box(0, 0, 16.4, 0.06))
    r.fill(C["ring"], r.box(0, 0.10, 16.4, 0.25))
    r.light(r.box(0, 1.22, 16.4, 1.30), "#ffffff", 0.3)
    for x in np.arange(2.05, 16.4, 2.05):
        r.shade(r.box(x - 0.012, 0, x + 0.012, 1.30), "#140818", 0.45)
    paint_emblem(r, 3.6, 0.74, 0.96)
    m = sg.write(r, "OMNI MART", "gothic", 9.6, 0.53, 0.54, track=0.09, stretch=1.06)
    r.shade(sg.moved(r, m, 0.035, -0.035), "#140818", 0.75)
    r.fill(C["road"], m)
    m2 = sg.write(r, "FOOD MART • COFFEE • ROAD SUPPLIES", "gothic", 9.6, 0.31, 0.12, track=0.08)
    r.fill(C["ring"], m2)
    r.sheet.lamps.append((r, 3.0, 0.26, 14.6, 1.22))

    # Rear wall (-Z), 16.0 x 4.4 m (viewer facing -Z sees +X on left -> x = 5.5 is at u = 8.0 - 5.5 = 2.5)
    r = p["back"] = s.place(512, 144, 16.0, SH + 0.20, name="shop rear wall")
    paint_wall_base(r, stripe=True)
    dx = 8.0 - 5.5
    r.fill("#3a3e44", r.box(dx - 0.58, 0.0, dx + 0.58, 2.28))
    r.fill("#23262b", r.box(dx - 0.50, 0.02, dx + 0.50, 2.20))
    r.raised(dx - 0.50, 0.02, dx + 0.50, 2.20, 0.03)
    r.fill("#c8ccd0", r.box(dx + 0.30, 1.00, dx + 0.42, 1.12))
    r.fill("#ece6d6", sg.write(r, "EMPLOYEES ONLY", "gothic", dx, 1.55, 0.075, track=0.04))
    # Electrical meter & conduit on rear wall
    r.fill("#9aa0a6", r.box(11.4, 0.0, 11.48, 3.6))
    r.fill("#8c9298", r.box(11.2, 1.35, 11.68, 1.85))
    r.fill("#262a2e", r.oval(11.44, 1.60, 0.14, 0.14))

    # Side walls (±X), 10.0 x 4.4 m with lime & plum stripe near top
    r = p["side"] = s.place(360, 158, 10.0, SH + 0.20, name="shop side wall")
    paint_wall_base(r, stripe=True)
    for x in (2.2, 5.4, 8.1):
        r.drip(x, 3.5, 0.85, 0.07, op.STAIN, 0.3)

    # Parapet plum band, roof tar, front concrete walk
    r = p["parapet"] = s.place(256, 32, 10.0, 0.55, name="shop parapet")
    r.fill(C["tile"])
    r.mottle(1.4, 0.25, 0.08)
    r.fill("#9aa0a6", r.box(0, 0.47, 10.0, 0.55))

    r = p["roof"] = s.place(256, 160, 16.0, 10.0, name="shop tar roof")
    op.tar(r)

    r = p["walk"] = s.place(320, 64, 16.0, 2.4, name="shop front walk")
    r.fill("#d5d1c7")
    r.mottle(1.5, 0.8, 0.10)
    for x in np.arange(2.0, 16.0, 2.0):
        r.shade(r.box(x - 0.018, 0, x + 0.018, 2.4), "#6e6a62", 0.42)
    r.shade(r.oval(8.0, 1.2, 1.6, 1.0, soft=0.6), op.SOOT, 0.22)

    # Exterior props: Packaged ICE chest (1.5 x 1.0 m), trash bin (0.6 x 1.0 m), AIR pedestal (0.5 x 1.5 m)
    r = p["ice_front"] = s.place(144, 96, 1.5, 1.0, name="packaged ice chest")
    r.fill("#f2f0e8")
    r.mottle(0.5, 0.4, 0.06)
    r.raised(0.03, 0.03, 1.47, 0.94, 0.03)
    r.fill("#2866a8", r.box(0.10, 0.56, 1.40, 0.88))
    r.fill("#ffffff", sg.write(r, "PACKAGED ICE", "gothic", 0.75, 0.65, 0.15, track=0.05))
    r.fill("#2866a8", sg.write(r, "PURE CUBED WATER ICE", "gothic", 0.75, 0.30, 0.09, track=0.05))
    r.fill("#8c9298", r.box(0, 0.92, 1.5, 1.0))
    r.shade(1 - op.ramp(r.Y, 0, 0.18), op.SOOT, 0.35)

    r = p["bin"] = s.place(64, 96, 0.6, 1.0, name="trash bin")
    r.fill("#26282c")
    r.mottle(0.25, 0.35, 0.08)
    r.fill("#111214", r.box(0.10, 0.66, 0.50, 0.86))
    r.fill(C["ring"], r.box(0.06, 0.52, 0.54, 0.58))
    r.fill("#e8e5dc", sg.write(r, "TRASH", "gothic", 0.30, 0.36, 0.08, track=0.05))

    r = p["air"] = s.place(64, 144, 0.5, 1.5, name="tire air pedestal")
    r.fill(C["tile"])
    r.mottle(0.25, 0.4, 0.07)
    r.fill(C["road"], r.box(0.05, 0.98, 0.45, 1.42))
    r.fill(C["tile"], sg.write(r, "AIR", "gothic", 0.25, 1.18, 0.16, track=0.06))
    r.fill("#23262b", sg.write(r, "TIRES", "gothic", 0.25, 1.04, 0.075, track=0.05))
    r.fill("#1b1c20", r.oval(0.25, 0.58, 0.16, 0.16))
    r.fill(C["tile"], r.oval(0.25, 0.58, 0.08, 0.08))

    # ---------------- Indoors ----------------
    r = p["floor"] = ot.strip(s, "shop tile floor", 3.2, 3.2, px=48)
    r.fill("#d4d6d2")
    r.mottle(0.9, 0.9, 0.06)
    gx = (r.X / 0.40) % 1.0
    gy = (r.Y / 0.40) % 1.0
    r.shade(np.maximum(gx < 0.05, gy < 0.05), "#888c88", 0.38)
    checker = ((np.floor(r.X / 0.40) + np.floor(r.Y / 0.40)) % 2) == 0
    r.shade(checker.astype(np.float32), "#b8bcb6", 0.16)

    r = p["ceil"] = ot.strip(s, "shop acoustic ceiling", 3.6, 3.6, px=36)
    r.fill("#efeee7")
    r.mottle(1.0, 1.0, 0.04)
    r.shade(np.maximum((r.X / 0.60) % 1.0 < 0.04, (r.Y / 0.60) % 1.0 < 0.04), "#b2b0a8", 0.35)

    r = p["light"] = s.place(48, 128, 0.4, 2.4, name="ceiling strip light")
    r.fill("#fcf9ee")
    r.light(r.box(0.04, 0.04, 0.36, 2.36), "#ffffff", 0.6)
    r.sheet.lamps.append((r, 0.02, 0.02, 0.38, 2.38))

    # Interior walls (back wall with brand mark above cooler bank; front wall looking out; side walls)
    r = p["in_back"] = s.place(460, 132, 15.4, 3.95, name="shop inside back wall")
    r.fill("#ece7da")
    r.mottle(1.8, 1.0, 0.05)
    r.fill(C["tile"], r.box(0, 3.45, 15.4, 3.95))
    r.fill(C["ring"], r.box(0, 3.35, 15.4, 3.45))
    paint_emblem(r, 4.7, 3.05, 0.78)
    r.fill(C["tile"], sg.write(r, "COLD DRINKS • WATER • JUICE • ICED TEA", "gothic", 9.4, 2.86, 0.22, track=0.05))

    r = p["in_front"] = s.place(460, 132, 15.4, 3.95, name="shop inside front wall")
    r.fill("#ece7da")
    r.mottle(1.8, 1.0, 0.05)
    r.fill(C["tile"], r.box(0, 0, 15.4, 0.16))
    # Inside view of the two 5.8 x 2.5 m front windows (viewer inside facing +Z sees +X on left!)
    for wx0, wx1 in ((0.60, 6.40), (9.00, 14.80)):
        ot.glazing(r, wx0, 0.50, wx1, 3.00, panes=3, frame="#35393f", lit=False, day=True)

    r = p["in_side"] = s.place(320, 132, 9.4, 3.95, name="shop inside side wall")
    r.fill("#ece7da")
    r.mottle(1.5, 1.0, 0.05)
    r.fill(C["tile"], r.box(0, 0, 9.4, 0.16))
    r.fill(C["ring"], r.box(0, 3.35, 9.4, 3.45))
    r.fill(C["tile"], r.box(0, 3.45, 9.4, 3.95))
    r.fill("#f6f0dc", r.box(1.4, 2.15, 4.2, 2.95))
    r.fill(C["tile"], sg.write(r, "FRESH COFFEE", "gothic", 2.8, 2.58, 0.22, track=0.05))
    r.fill("#7a4b2a", sg.write(r, "REGULAR • DARK ROAST • DECAF", "gothic", 2.8, 2.30, 0.10, track=0.04))

    # 9-door glass beverage cooler bank (14.0 x 2.1 m) — strictly non-dairy beverages!
    r = p["coolers"] = s.place(560, 128, 14.0, 2.1, name="back wall beverage coolers")
    r.fill("#cfd5da")
    r.fill("#23272c", r.box(0.06, 0.10, 13.94, 2.02))
    dw = 13.68 / 9.0
    shelf_cols = ("#c8382c", "#2d6da8", "#2e7d4f", "#e08a1e", "#5b3e96", "#3aa6b8")
    for i in range(9):
        x0 = 0.16 + i * dw
        x1 = x0 + dw - 0.08
        r.fill("#9aa2a8", r.box(x0 - 0.03, 0.14, x1 + 0.03, 1.96))
        r.fill("#1d313a", r.box(x0 + 0.03, 0.20, x1 - 0.03, 1.90))
        r.light(r.box(x0 + 0.05, 0.24, x1 - 0.05, 1.86), "#d6f2fa", 0.30)
        for row, sy in enumerate((0.28, 0.68, 1.08, 1.48)):
            r.fill("#cfd6dc", r.box(x0 + 0.05, sy - 0.03, x1 - 0.05, sy))
            nb = 6
            bw = (x1 - x0 - 0.14) / nb
            for b in range(nb):
                bx = x0 + 0.07 + b * bw
                col = shelf_cols[(i + row + b) % len(shelf_cols)]
                r.fill(col, r.box(bx + 0.01, sy, bx + bw - 0.015, sy + 0.27))
                r.fill("#f7f5ee", r.box(bx + 0.015, sy + 0.10, bx + bw - 0.02, sy + 0.18), 0.8)
        r.fill("#d8dee2", r.box(x1 - 0.09, 0.86, x1 - 0.05, 1.24))
    r.sheet.lamps.append((r, 0.16, 0.20, 13.84, 1.90))

    # Gondola merchandise aisle sides (4.6 x 1.6 m) — chips, snacks, auto oil, water, canned goods
    r = p["shelf_side"] = s.place(276, 112, 4.6, 1.6, name="gondola shelf side")
    r.fill("#c8c3b5")
    r.fill("#2b2927", r.box(0.06, 0.10, 4.54, 1.52))
    pack_cols = ("#c8382c", "#e0a020", "#2e7d4f", "#3a6fb0", "#ece6d6", "#8a4fa0", "#d45d2a")
    for row, sy in enumerate((0.14, 0.58, 1.02)):
        r.fill("#d8d3c6", r.box(0.04, sy - 0.04, 4.56, sy))
        x = 0.08
        idx = row * 5
        while x < 4.42:
            pw = 0.16 + 0.06 * (idx % 3)
            ph = 0.26 + 0.05 * ((idx + 1) % 3)
            col = pack_cols[idx % len(pack_cols)]
            r.fill(col, r.box(x, sy, min(4.48, x + pw), sy + ph))
            r.fill("#fbf7ec", r.box(x + 0.02, sy + ph * 0.42, min(4.46, x + pw - 0.02), sy + ph * 0.68), 0.75)
            x += pw + 0.03
            idx += 1

    p["shelf_end"] = ot.flat(s, "gondola end", "#c8c3b5", 0.06, 48, 64, (0.9, 1.6))
    p["plum_flat"] = ot.flat(s, "plum trim", C["tile"], 0.05, 48, 48, (1.0, 1.0))
    p["dark_flat"] = ot.flat(s, "dark metal", "#22252a", 0.05, 48, 48, (0.6, 0.6))
    p["reveal"] = ot.flat(s, "door reveal", "#35393f", 0.05, 32, 64, (0.4, 2.5))

    # Checkout counter front (3.6 x 1.0 m) & back cigarette/sundries wall (3.6 x 1.8 m)
    r = p["counter"] = s.place(216, 64, 3.6, 1.0, name="checkout counter")
    r.fill(C["tile"])
    r.mottle(0.9, 0.4, 0.06)
    r.fill(C["ring"], r.box(0, 0.78, 3.6, 0.88))
    r.fill("#c8c3b5", r.box(0, 0.94, 3.6, 1.0))
    r.fill(C["road"], sg.write(r, "PAY HERE • FUEL & LOTTERY", "gothic", 1.8, 0.44, 0.14, track=0.05))
    r.shade(1 - op.ramp(r.Y, 0, 0.18), op.SOOT, 0.4)

    r = p["back_rack"] = s.place(180, 96, 3.6, 1.8, name="counter back rack")
    r.fill("#403c38")
    for sy in np.linspace(0.18, 1.52, 6):
        r.fill("#c8c3b5", r.box(0.08, float(sy), 3.52, float(sy) + 0.03))
        for k in range(18):
            bx = 0.12 + k * 0.188
            col = ("#c8382c", "#2d6da8", "#2e7d4f", "#d9b23a", "#ece6d6")[(k + int(sy * 5)) % 5]
            r.fill(col, r.box(bx, float(sy) + 0.03, bx + 0.15, float(sy) + 0.19))

    # Coffee bar cabinet (3.0 x 1.0 m) & POS screen
    r = p["coffee_bar"] = s.place(180, 64, 3.0, 1.0, name="coffee counter")
    r.fill("#855e3c")
    r.mottle(0.8, 0.3, 0.08)
    for i in range(4):
        x0, x1 = 0.08 + i * 0.73, 0.75 + i * 0.73
        r.raised(x0, 0.12, x1, 0.84, 0.03)
    r.fill("#3b3835", r.box(0, 0.92, 3.0, 1.0))

    r = p["pos"] = s.place(48, 36, 0.40, 0.30, name="pos screen")
    r.fill("#1d2024")
    r.fill("#7fd0c0", r.box(0.04, 0.06, 0.36, 0.26))
    r.sheet.lamps.append((r, 0.04, 0.06, 0.36, 0.26))
    return p


def model(t, p, st, far):
    # Front concrete sidewalk step
    t.box((0.0, 0.05, S + 1.20), (E - W, 0.10, 2.40), p["walk"], sides="SNEWU")

    # Outer walls up to roof deck top (SH + 0.20 = 4.40 m, sealing the roof slab edge cleanly)
    wh = SH + 0.20
    if far:
        t.face("south", W, E, 0.0, wh, S, p["front"], whole=True)
    else:
        t.wall("south", S, W, E, 0.0, wh, p["front"], DOOR_HOLE)
        # Doorway jambs & lintel reveal
        t.face("east", S - T, S, 0.0, DOOR_H, -DOOR_W / 2, p["reveal"], whole=True, ground=False)
        t.face("west", S - T, S, 0.0, DOOR_H, DOOR_W / 2, p["reveal"], whole=True, ground=False)
        t.flat_up(-DOOR_W / 2, DOOR_W / 2, S - T, S, DOOR_H, p["reveal"], down=True, whole=True)

    t.face("north", W, E, 0.0, wh, N, p["back"], whole=True)
    t.face("west", N, S, 0.0, wh, W, p["side"], whole=True)
    t.face("east", N, S, 0.0, wh, E, p["side"], whole=True)

    # Projecting road-facing (+Z) fascia at y = 4.10..5.40, z = S..S+0.25
    t.box((0.0, 4.75, S + 0.12), (E - W + 0.40, 1.30, 0.26), p["plum_flat"], sides="SNEWUD",
          per={"S": p["fascia"]})

    # Roof & three-sided parapet (north, east, west; seated flush on roof deck y = 4.40..4.70)
    t.flat_up(W, E, N, S, wh, p["roof"], whole=True)
    t.box((0.0, SH + 0.45, N + 0.15), (E - W - 0.60, 0.50, 0.30), p["parapet"], sides="SNEWU")
    for px in (W + 0.15, E - 0.15):
        t.box((px, SH + 0.45, (N + S) / 2), (0.30, 0.50, S - N), p["parapet"], sides="SNEWU")

    # Out front props (packaged ice chest, trash bin, tire air pedestal — all solid in omni_mart_shop)
    t.box((-6.6, 0.55, S + 0.90), (1.50, 1.00, 0.80), p["ice_front"], sides="SNEWU")
    t.box((6.8, 0.50, S + 0.90), (0.60, 1.00, 0.60), p["bin"], sides="SNEWU", per={"U": p["dark_flat"]})
    t.box((E + 0.60, 0.75, S + 1.20), (0.50, 1.50, 0.40), p["air"], sides="SNEWU", per={"U": p["plum_flat"]})

    if far:
        return

    # Walk-in room (`inside` node)
    t.inside()
    ix0, ix1, iz0, iz1 = W + T, E - T, N + T, S - T
    iy1 = SH - 0.25
    t.flat_up(ix0, ix1, iz0, iz1, 0.04, p["floor"])
    t.flat_up(ix0, ix1, iz0, iz1, iy1, p["ceil"], down=True)
    t.face("south", ix0, ix1, 0.0, iy1, iz0, p["in_back"], whole=True)
    t.wall("north", iz1, ix0, ix1, 0.0, iy1, p["in_front"], DOOR_HOLE)
    t.face("east", iz0, iz1, 0.0, iy1, ix0, p["in_side"], whole=True)
    t.face("west", iz0, iz1, 0.0, iy1, ix1, p["in_side"], whole=True)

    # Three strip lights on ceiling
    for lx in (-4.0, 0.0, 4.0):
        t.box((lx, SH - 0.29, -19.0), (0.40, 0.06, 7.0), p["light"], sides="SNEWD")

    # Three double-sided gondola shelves east of door
    for sx in (1.5, 4.0, 6.5):
        t.box((sx, 0.80, -19.8), (0.94, 1.60, 4.60), p["shelf_end"], sides="SNEW",
              per={"E": p["shelf_side"], "W": p["shelf_side"]})
        t.box((sx, 1.66, -19.8), (0.96, 0.12, 4.64), p["plum_flat"], sides="SNEWU")

    # 9-door glass beverage coolers along the back wall
    t.box((0.5, 1.05, N + T + 0.42), (14.0, 2.10, 0.84), p["shelf_end"], sides="SEWU",
          per={"S": p["coolers"]})

    # Checkout counter, POS register, impulse snack box, back wall rack, and west coffee counter
    t.box((-4.6, 0.52, -16.8), (3.64, 1.04, 0.84), p["counter"], sides="SNEWU", per={"U": p["shelf_end"]})
    t.box((-3.8, 1.20, -16.9), (0.45, 0.32, 0.40), p["dark_flat"], sides="SNEWU", per={"S": p["pos"], "N": p["pos"]})
    t.box((-6.2, 1.24, -16.9), (0.60, 0.40, 0.40), p["back_rack"], sides="SNEWU")
    t.box((-4.6, 1.50, -18.6), (3.60, 1.80, 0.40), p["shelf_end"], sides="SEWU", per={"S": p["back_rack"]})
    t.box((-6.8, 0.50, -21.5), (0.80, 1.00, 3.00), p["coffee_bar"], sides="SNWU", per={"E": p["coffee_bar"]})
    t.box((-6.8, 1.22, -21.0), (0.50, 0.48, 0.40), p["dark_flat"], sides="SNEWU")
    t.box((-6.8, 1.20, -22.2), (0.40, 0.40, 0.30), p["shelf_end"], sides="SNEWU")


def build():
    name = "omni_mart_shop_painted"
    png = os.path.join(HERE, "data", name + "_sheet.png")
    oc.reset()
    solid = borrow_omni("omni_mart_shop")
    st = {"seed": 3763}
    s = op.Sheet(ot.WIDE, 4096, ss=2, seed=st["seed"])
    p = paint(s, st)
    ot.pack(s)
    s.save(png)
    t = ot.T(s, False)
    model(t, p, st, False)
    t.k.make(name, png, part="outside")
    t.k.make("inside", png, part="inside")
    print("OC_BUILD   of which outside %d, inside %d" % (2 * t.k.inner, 2 * (len(t.k.quads) - t.k.inner)))
    bad = ot.uncovered(solid, t.k)
    print("OC_BUILD   solid with nothing drawn within 0.4 m: %d %s" % (len(bad), bad[:12]))
    op.export_painted(
        name,
        ROOT,
        "Omni Mart's 16 x 10 m walk-in convenience shop at station offset (z -24..-14), painted on one sheet. "
        "One role, `painted`, in its own colours: not for a block to tint. The rooms are a part of their own, `inside`. "
        "Same solid shape as omni_mart_shop.",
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
