"""Oxgate's railroad crossing signal, painted: the mast, crossbuck, bell, flashers and gate arm in one picture.

Run with:  python3 art/build.py oxgate_crossing_gate_painted
Today's size, parts, markers and solid (art/oxgate_crossing_gate.py): `post`, `arm` (origin at the pivot, +85 degrees about
Blender's Y raises it), `solid-colonly`, markers bell, lamp_a, lamp_b. The lamp faces keep their own materials, lamp_a,
lamp_b and lamp_tip, so they can still be lit in turn. A truck has clipped the arm once and it was taped; the relay case
carries the section crew's chalk tally.
"""
import math
import os
import sys

ART = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ART, "lib"))
import bpy
import mathutils
import oc_build as oc
import oc_painter as op
import oc_shape as sh
import oc_trade as ot

ROOT = os.path.dirname(ART)
NAME = "oxgate_crossing_gate_painted"
MAST_TOP, PIVOT, ARM_LEN, FL, CB = 4.9, (-0.42, 1.05, 0.0), 7.6, 2.6, 4.0       # game axes: x, y up, z to the traffic
TIP = PIVOT[0] - ARM_LEN
METAL, WHITE, RED, DARK = "#9a9c9a", "#ecebe2", "#b3261e", "#1b1c1d"


def paint(s):
    p = {}
    p["metal"] = r = ot.block(s, "metal", 1.0, 1.0, 96)
    r.fill(METAL)
    r.mottle(0.3, 0.5, 0.12)
    r.shade(r.noise(0.2, 0.1).clip(0, 1) ** 3 * (1 - op.ramp(r.Y, 0.2, 0.8)), "#8a5530", 0.7)
    for x in (0.2, 0.7):
        r.drip(x, 0.9, 0.5, 0.06, "#6a5040", 0.4)
    p["mast"] = r = ot.block(s, "mast", 0.6, 4.9, 56)
    r.fill(METAL)
    r.mottle(0.2, 0.8, 0.1)
    r.light(r.box(0.05, 0, 0.11, 4.9) + r.box(0.35, 0, 0.41, 4.9), "#f0f4f4", 0.35)
    r.shade(1 - op.ramp(r.Y, 0, 0.9), "#6a4a30", 0.55)
    for y in (2.55, 3.95):
        r.fill("#5c5e5c", r.box(0, y, 0.6, y + 0.1))
    p["machine"] = r = ot.block(s, "machine", 0.4, 1.0, 120)
    r.fill(METAL)
    r.mottle(0.2, 0.3, 0.1)
    r.shade(r.box(0.05, 0.2, 0.35, 0.85) - r.box(0.065, 0.215, 0.335, 0.835), "#242628", 0.8)
    r.fill("#2b2c2e", r.box(0.27, 0.48, 0.31, 0.58))
    for x in (0.03, 0.37):
        for y in (0.06, 0.94):
            r.fill("#55585a", r.oval(x, y, 0.015, 0.015))
    r.shade(1 - op.ramp(r.Y, 0, 0.35), "#6a4a30", 0.55)
    p["case"] = r = ot.block(s, "relay case", 0.7, 1.3, 110)
    r.fill("#7f8a80")
    r.mottle(0.3, 0.5, 0.11)
    r.shade(r.box(0.1, 0.25, 0.6, 1.15) - r.box(0.115, 0.265, 0.585, 1.135), "#232a24", 0.8)
    r.fill("#c8ccc4", r.box(0.17, 0.68, 0.2, 0.82))
    for k in range(9):
        r.shade(r.box(0.2, 0.34 + 0.035 * k, 0.5, 0.355 + 0.035 * k), "#242a26", 0.7)
    for k in range(4):                                                           # the crew's chalk tally
        r.fill("#e8e6da", r.line(0.3 + 0.04 * k, 0.9, 0.31 + 0.04 * k, 1.04, 0.008), 0.8)
    r.fill("#e8e6da", r.line(0.28, 0.93, 0.45, 1.01, 0.008), 0.8)
    r.drip(0.55, 1.3, 0.7, 0.07, "#4a4030", 0.45)
    r.shade(1 - op.ramp(r.Y, 0, 0.4), "#5a4a30", 0.55)
    p["concrete"] = r = ot.block(s, "footing", 0.9, 0.6, 72)
    r.fill("#a9a59c")
    r.mottle(0.25, 0.25, 0.15)
    r.shade(r.box(0, 0.0, 0.9, 0.4) * r.noise(0.2, 0.1), "#4a4a2c", 0.5)
    p["board"] = r = ot.block(s, "crossbuck board", 2.4, 0.27, 120)
    r.fill(DARK)
    r.fill(WHITE, r.box(0.02, 0.022, 2.38, 0.248))
    r.mottle(0.4, 0.15, 0.08)
    for x in (0.1, 2.3):
        r.fill("#8a8c86", r.oval(x, 0.135, 0.018, 0.018))
    r.shade(r.noise(0.1, 0.06).clip(0, 1) ** 3, "#6a5a44", 0.45)
    p["back"] = r = ot.block(s, "plate backs", 0.92, 0.92, 80)
    r.fill(DARK)
    r.mottle(0.25, 0.25, 0.2)
    r.shade(r.oval(0.46, 0.46, 0.2, 0.2) - r.oval(0.46, 0.46, 0.17, 0.17), "#000000", 0.8)
    r.light(r.oval(0.46, 0.46, 0.44, 0.44) - r.oval(0.46, 0.46, 0.425, 0.425), "#8a8e90", 0.5)
    p["lens"] = r = ot.block(s, "lens face", 0.92, 0.92, 140)
    r.fill(DARK)
    r.mottle(0.25, 0.25, 0.2)
    r.light(r.oval(0.46, 0.46, 0.44, 0.44) - r.oval(0.46, 0.46, 0.425, 0.425), "#8a8e90", 0.4)
    r.fill(METAL, r.oval(0.46, 0.46, 0.21, 0.21))
    r.fill("#63180f", r.oval(0.46, 0.46, 0.165, 0.165))
    r.shade(r.oval(0.46, 0.46, 0.165, 0.165) - r.oval(0.46, 0.46, 0.11, 0.11), "#2a0604", 0.6)
    r.light(r.oval(0.41, 0.52, 0.05, 0.035, 0.03), "#ffd8c8", 0.8)
    p["bulb"] = r = ot.block(s, "arm lamp", 0.5, 0.15, 160)
    r.fill("#7a1c14")
    for k in range(12):
        r.shade(r.box(k / 24, 0, k / 24 + 0.012, 0.15), "#2a0604", 0.5)
    r.light(r.box(0, 0.09, 0.5, 0.115), "#ffc0a8", 0.7)
    p["bell"] = r = ot.block(s, "bell", 1.4, 0.3, 90)
    r.fill("#34363a")
    r.mottle(0.2, 0.1, 0.18)
    r.light(r.box(0, 0.05, 1.4, 0.08), "#c8ccd0", 0.45)
    for x in (0.2, 0.7, 1.15):
        r.light(r.box(x, 0, x + 0.05, 0.3, 0.03), "#dfe4e8", 0.3)
    p["arm"] = r = ot.block(s, "gate arm", ARM_LEN - 0.15, 0.16, 125)             # u from the pivot end to the tip
    r.fill(WHITE)
    for k in range(13):
        if k % 2 == 0:
            r.fill(RED, r.box(0.6 * k, 0, 0.6 * k + 0.6, 0.16))
    r.fill(WHITE, r.box(ARM_LEN - 0.21, 0, ARM_LEN, 0.16))
    r.mottle(0.3, 0.1, 0.1)
    r.light(r.box(0, 0.125, ARM_LEN, 0.16), "#ffffff", 0.25)
    r.shade(r.box(0, 0, ARM_LEN, 0.035), "#201008", 0.35)
    r.fill("#8c8e8a", r.box(5.05, 0, 5.22, 0.16), 0.9)                             # the tape
    p["weights"] = r = ot.block(s, "counterweights", 0.37, 0.42, 120)
    r.fill("#26282a")
    r.mottle(0.15, 0.2, 0.2)
    for x in (0.115, 0.245):
        r.fill("#050505", r.box(x, 0, x + 0.015, 0.42))
    r.shade(r.noise(0.1, 0.1).clip(0, 1) ** 3, "#8a5530", 0.6)
    return p


def plate(t, r, cx, cy, z, rad, front, role=None):
    """A round plate's one face, eight corners, looking +z (front) or -z."""
    pts = [(cx + rad * math.cos(math.tau * (k + 0.5) / 8), cy + rad * math.sin(math.tau * (k + 0.5) / 8)) for k in range(8)]
    if not front:
        pts = pts[::-1]
    for i in (1, 3, 5):
        q = [pts[0]] + pts[i:i + 3]
        sh.shape(t, r, [(x, y, z) for x, y in q], [(0.46 + (x - cx) * 0.46 / rad, 0.46 + (y - cy) * 0.46 / rad) for x, y in q], 0.95)
        if role:
            t.k.quads[-1] = (*t.k.quads[-1][:3], role)


def both(t, r, pts, mw, mh):
    at = [(0, 0), (mw, 0), (mw, mh), (0, mh)]
    sh.shape(t, r, pts, at, 0.9)
    sh.shape(t, r, [pts[1], pts[0], pts[3], pts[2]], at, 0.9)


def post_part(t, p, far):
    t.box((0, -0.2, 0), (0.9, 0.6, 0.9), p["concrete"], sides="SNEW" if far else "SNEWU")
    sh.round_wall(t, p["mast"], 0, 0, 0.11, 0.1, MAST_TOP, 4 if far else 6, turn=0.5)
    for a in (45, -45):                                                           # the crossbuck
        dx, dy = math.cos(math.radians(a)) * 1.2, math.sin(math.radians(a)) * 1.2
        ex, ey = -dy * 0.11, dx * 0.11
        z = 0.14 if a > 0 else 0.15
        q = [(-dx + ex * -1, CB - dy - ey, z), (dx - ex, CB + dy - ey, z), (dx + ex, CB + dy + ey, z), (-dx + ex, CB - dy + ey, z)]
        at = [(0, 0), (2.4, 0), (2.4, 0.27), (0, 0.27)]
        sh.shape(t, p["board"], q, at, 0.97)
        sh.shape(t, p["metal"], [(x, y, z - 0.03) for x, y, _ in (q[1], q[0], q[3], q[2])], [(0, 0), (1, 0), (1, 0.3), (0, 0.3)], 0.6)
    for side in (1, -1):
        for k, x in enumerate((-0.68, 0.68)):
            lamp = "lamp_a" if k == 0 else "lamp_b"
            z = side * 0.12
            plate(t, p["lens"], x, FL, z + side * 0.04, 0.46, side > 0)
            if far:
                continue
            plate(t, p["back"], x, FL, z - side * 0.015, 0.46, side < 0)
            plate(t, p["lens"], x, FL, z + side * 0.07, 0.17, side > 0, lamp)
            hood = [(x - 0.22, FL + 0.2, z + side * 0.04), (x + 0.22, FL + 0.2, z + side * 0.04),
                    (x + 0.22, FL + 0.2, z + side * 0.3), (x - 0.22, FL + 0.2, z + side * 0.3)]
            both(t, p["back"], hood, 0.44, 0.26)
    t.box((0, MAST_TOP + 0.035, 0), (0.18, 0.09, 0.18), p["metal"], sides="SNEW")     # the bell's seat
    bell = ((0.06, 0.24), (0.24, 0.17), (0.34, 0.07))
    if far:
        t.k.quads, t.k.colours = t.k.quads[:-4], t.k.colours[:-4]                     # the seat is too small to see
        bell = (bell[0], bell[2])
    for (y0, r0), (y1, r1) in zip(bell, bell[1:]):
        for i in range(6 if far else 8):
            n = 6 if far else 8
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            q = [(math.sin(c) * rr, MAST_TOP + yy, math.cos(c) * rr) for c, rr, yy in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]
            sh.shape(t, p["bell"], q, [(1.4 * i / n, y0 - 0.06), (1.4 * (i + 1) / n, y0 - 0.06), (1.4 * (i + 1) / n, y1 - 0.06), (1.4 * i / n, y1 - 0.06)])
    sh.cap(t, p["bell"], 0, 0, 0.07, MAST_TOP + 0.34, 6 if far else 8, 0.03)
    t.box((0, FL, 0), (1.9, 0.1, 0.1), p["metal"], sides="SN" if far else "SNEWUD")
    mx = PIVOT[0] - 0.02
    t.box((mx, 0.63, 0), (0.36, 1.02, 0.42), p["machine"], sides="SNEW" if far else "SNEWU", per={"U": p["metal"]})
    t.box((0.55, 0.65, -0.55), (0.7, 1.3, 0.55), p["case"], sides="SNE" if far else "SNEWU", per={"U": p["metal"]})
    if far:
        return
    t.box((0.55, 1.35, -0.55), (0.76, 0.1, 0.61), p["metal"], sides="SNEWUD")
    t.box((0.08, 1.37, -0.08), (0.05, 2.65, 0.05), p["back"], sides="SNEW")
    both(t, p["back"], [(0.3, 0.09, -0.45), (0.08, 0.09, -0.08), (0.08, 0.02, -0.08), (0.3, 0.02, -0.45)], 0.4, 0.08)


def arm_part(t, p, far):
    px, py, pz = PIVOT
    x0, x1 = px - 0.15, TIP - 0.02
    h0, h1 = (0.16 - 0.08 * 0.15 / ARM_LEN) / 2, 0.04
    L = ARM_LEN - 0.15
    at = [(0, 0), (L, 0), (L, 0.16), (0, 0.16)]
    w0, w1 = 0.05, 0.045
    # seen from +z the pivot is on the right: the picture runs from the pivot (u 0) to the tip
    front = [(x1, py - h1, pz + w1), (x0, py - h0, pz + w0), (x0, py + h0, pz + w0), (x1, py + h1, pz + w1)]
    back = [(x0, py - h0, pz - w0), (x1, py - h1, pz - w1), (x1, py + h1, pz - w1), (x0, py + h0, pz - w0)]
    sh.shape(t, p["arm"], front, [(L, 0), (0, 0), (0, 0.16), (L, 0.16)], 1.0)
    sh.shape(t, p["arm"], back, at, 0.95)
    sh.shape(t, p["arm"], [(x1, py + h1, pz + w1), (x0, py + h0, pz + w0), (x0, py + h0, pz - w0), (x1, py + h1, pz - w1)], [(L, 0.1), (0, 0.1), (0, 0.16), (L, 0.16)], 1.0)
    sh.shape(t, p["arm"], [(x0, py - h0, pz + w0), (x1, py - h1, pz + w1), (x1, py - h1, pz - w1), (x0, py - h0, pz - w0)], [(0, 0), (L, 0), (L, 0.06), (0, 0.06)], 0.62)
    sh.shape(t, p["arm"], [(x1, py - h1, pz - w1), (x1, py - h1, pz + w1), (x1, py + h1, pz + w1), (x1, py + h1, pz - w1)], [(L - 0.1, 0), (L, 0), (L, 0.16), (L - 0.1, 0.16)], 0.9)
    if not far:
        t.box((px - 0.05, py, pz), (0.3, 0.22, 0.14), p["metal"], sides="SNEWUD")
    t.box((px + 0.75, py + 0.07, pz - 0.18), (0.37, 0.42, 0.18), p["weights"], sides="SNEWUD", per={q: p["back"] for q in "EWUD"})
    both(t, p["metal"], [(px + 0.1, py - 0.05, pz - 0.18), (px + 0.6, py + 0.01, pz - 0.18), (px + 0.6, py + 0.11, pz - 0.18), (px + 0.1, py + 0.05, pz - 0.18)], 0.5, 0.1)
    if far:
        return
    t.box((px + 0.05, py, pz), (0.12, 0.12, 0.5), p["metal"], sides="SNEWUD")
    for x, lamp in ((px - 1.4, "lamp_a"), (px - 3.6, "lamp_b"), (TIP + 0.25, "lamp_tip")):
        top = (0.16 - 0.08 * (px - x) / ARM_LEN) / 2 - 0.01
        t.box((x, py + (top + 0.165) / 2, pz), (0.08, 0.165 - top, 0.08), p["metal"], sides="SNEW")
        first = len(t.k.quads)
        sh.round_wall(t, p["bulb"], x, pz, 0.08, py + 0.16, py + 0.3, 6)
        sh.cap(t, p["bulb"], x, pz, 0.08, py + 0.3, 6, 0.02)
        for i in range(first, len(t.k.quads)):
            t.k.quads[i] = (*t.k.quads[i][:3], lamp)


def empty(name, at, parent):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (at[0], -at[2], at[1])
    e.parent = parent


def build(png, name, far):
    ts = [ot.T(SHEET, far), ot.T(SHEET, far)]
    post_part(ts[0], PIECES, far)
    arm_part(ts[1], PIECES, far)
    post = ts[0].k.make("post", png)
    arm = ts[1].k.make("arm", png)
    at = mathutils.Vector((PIVOT[0], -PIVOT[2], PIVOT[1]))
    arm.data.transform(mathutils.Matrix.Translation(-at))
    arm.location = at
    arm.parent = post
    if not far:
        solid = oc.Part("solid-colonly", (0, 0, 0))
        blank = oc.mat("solid", "#808080")
        for c, size in (((0, 0, -0.2), (0.9, 0.9, 0.6)), ((0, 0, MAST_TOP / 2), (0.2, 0.2, MAST_TOP)),
                        ((PIVOT[0] - 0.02, 0.0, 0.62), (0.36, 0.42, 1.0)), ((0.55, 0.55, 0.65), (0.7, 0.55, 1.3))):   # today's, in Blender's axes
            solid.box(c, size, blank)
        solid.finish()
        solid.obj.data.materials.clear()
        solid.obj.parent = post
        empty("bell", (0, MAST_TOP + 0.2, 0), post)
        empty("lamp_a", (-0.68, FL, 0.19), post)
        empty("lamp_b", (0.68, FL, 0.19), post)
    op.export_painted(name, ROOT, "Oxgate's railroad crossing signal, painted: parts post and arm (origin at the pivot; +85 degrees about "
                      "Blender's Y raises it). " + ("From far off, one image, no lamps or solid." if far else
                      "Lamp materials lamp_a, lamp_b, lamp_tip; markers bell, lamp_a, lamp_b; today's solid shape."))


png = os.path.join(ART, "data", NAME + "_sheet.png")
oc.reset()
SHEET = op.Sheet(ot.WIDE, 4096, ss=2, seed=1881)
PIECES = paint(SHEET)
ot.pack(SHEET)
SHEET.save(png)
build(png, NAME, False)
oc.reset()
small = png.replace("_sheet", "_far_sheet")
SHEET.save(small, shrink=4)
build(small, NAME + "_far", True)
