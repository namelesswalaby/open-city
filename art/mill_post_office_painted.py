"""Tolvermill 1938 New Deal red-brick rural post office, painted (`mill_post_office_painted` + `_far`).

Single painted-sheet material (`painted`, 1 image). Keeps the exact 7.6 x 6.4 m footprint (+ 1.3 m
front limestone apron), step-free open front lobby door (0, 1.30 x 2.25 m) and rear carrier door
(-2.10, 1.10 x 2.15 m), hipped slate roof with louvered white cupola, exterior blue mail drop box
and flagpole, walkable `inside` room (oak service counter with brass teller bars, PO box wall,
writing desk, sorting table & hamper, 24-hour PIN parcel locker bay), and exact solid collision
shape of `mill_post_office`.

Run with:  python3 art/build.py mill_post_office_painted
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, HERE)

import numpy as np
import oc_painter as op
import oc_painter_signs as sg
import oc_shape as sh
import oc_trade as ot

W, D = 7.60, 6.40
X0, X1, Z0, Z1 = -W / 2, W / 2, -D / 2, D / 2
T = 0.28
FLOOR_Y = 0.04
EAVE_Y = 3.60
RIDGE_Y = 4.95
APRON_D = 1.30

FRONT_DOOR = [(0.0, 1.30, FLOOR_Y, FLOOR_Y + 2.25)]
REAR_DOOR = [(-2.10, 1.10, FLOOR_Y, FLOOR_Y + 2.15)]


def paint_brick_wall(r):
    op.brick(r, "#8f4234", lively=0.28)
    # Indiana limestone base plinth up to y = 0.56 m
    lim = r.box(0, 0, r.mw, 0.56)
    r.fill("#cfc9b8", lim)
    r.shade(lim * (((r.X / 0.80) % 1.0) < 0.03), "#8e8878", 0.40)
    r.fill("#ded9ca", r.box(0, 0.54, r.mw, 0.60))
    ot.foot(r, 0.25)
    ot.under(r, 0.38, 0.35)


def paint_sash(r, cx, y0, y1, w):
    r.fill("#cfc9b8", r.box(cx - w / 2 - 0.10, y0 - 0.09, cx + w / 2 + 0.10, y0))
    r.fill("#cfc9b8", r.box(cx - w / 2 - 0.12, y1, cx + w / 2 + 0.12, y1 + 0.14))
    r.fill("#ede7d8", r.box(cx - w / 2 - 0.05, y0, cx + w / 2 + 0.05, y1 + 0.02))
    op.pane(r, cx - w / 2 + 0.04, y0 + 0.04, cx + w / 2 - 0.04, y1 - 0.04, seed_x=cx, warm=0.55, lights=True)
    ym = 0.5 * (y0 + y1)
    r.fill("#ede7d8", r.box(cx - 0.025, y0 + 0.04, cx + 0.025, y1 - 0.04))
    r.fill("#ede7d8", r.box(cx - w / 2 + 0.04, ym - 0.025, cx + w / 2 - 0.04, ym + 0.025))


def paint(s, st):
    p = {}

    # Front wall (+Z, 7.60 x 3.60 m)
    r = p["front"] = s.place(456, 216, W, EAVE_Y, name="post office front")
    paint_brick_wall(r)
    for qy in (0.95, 1.65, 2.35, 3.05):
        r.fill("#cfc9b8", r.box(0, qy - 0.16, 0.24, qy + 0.16) + r.box(W - 0.24, qy - 0.16, W, qy + 0.16))
    for ux in (W / 2 - 2.35, W / 2 + 2.35):
        paint_sash(r, ux, 0.90, 2.45, 1.20)
    # Classical limestone entrance pilasters (around x = 0 -> u = 3.80) + dark open hall for _far LOD
    r.fill("#cfc9b8", r.box(3.80 - 0.96, 0.04, 3.80 + 0.96, 2.82))
    r.fill("#1d2633", r.box(3.80 - 0.65, 0.04, 3.80 + 0.65, 2.29))
    # Limestone-framed POST OFFICE fascia tablet (3.96 x 0.54 m centered at y = 3.20)
    r.fill("#cfc9b8", r.box(3.80 - 1.98, 2.93, 3.80 + 1.98, 3.47))
    r.fill("#f0ece0", r.box(3.80 - 1.88, 2.98, 3.80 + 1.88, 3.42))
    r.raised(3.80 - 1.88, 2.98, 3.80 + 1.88, 3.42, 0.02, sunk=True)
    r.fill("#223b59", sg.write(r, "U.S. POST OFFICE", "roman", 3.80, 3.16, 0.20, track=0.06))
    r.fill("#5c564a", sg.write(r, "TOLVERMILL", "gothic", 3.80, 3.02, 0.095, track=0.10))
    # Community hours notice board beside entry (x = +1.36 -> u = 5.16)
    r.fill("#223b59", r.box(5.16 - 0.32, 1.15, 5.16 + 0.32, 1.97))
    r.fill("#f0ece0", r.box(5.16 - 0.26, 1.21, 5.16 + 0.26, 1.91))
    r.fill("#223b59", sg.write(r, "HOURS", "gothic", 5.16, 1.72, 0.08))
    r.fill("#2b2824", sg.write(r, "24 HR LOCKERS", "gothic", 5.16, 1.50, 0.055))
    # Twin brass wall lanterns at u = 3.80 ± 1.08, y = 2.22
    for lx in (3.80 - 1.08, 3.80 + 1.08):
        r.fill("#c69e3e", r.box(lx - 0.09, 2.08, lx + 0.09, 2.36))
        r.fill("#fff0b8", r.box(lx - 0.06, 2.12, lx + 0.06, 2.31))
        r.sheet.lamps.append((r, lx - 0.06, 2.12, lx + 0.06, 2.31))

    # Rear wall (-Z, 7.60 x 3.60 m; viewer at -Z sees +X on left -> x = 1.35 is u = 3.80 - 1.35 = 2.45)
    r = p["back"] = s.place(420, 200, W, EAVE_Y, name="post office back")
    paint_brick_wall(r)
    paint_sash(r, 3.80 - 1.35, 1.10, 2.35, 1.80)
    r.fill("#ede7d8", r.box(3.80 + 2.10 - 0.63, 0.04, 3.80 + 2.10 + 0.63, 2.28))
    r.fill("#242220", r.box(3.80 + 2.10 - 0.55, 0.04, 3.80 + 2.10 + 0.55, 2.19))

    # Side walls (±X, 6.40 x 3.60 m; window at z = -0.35)
    for way, turn in (("west", False), ("east", True)):
        r = p[way] = s.place(360, 200, D, EAVE_Y, name="post office " + way)
        paint_brick_wall(r)
        uz = (3.20 - (-0.35)) if turn else (-0.35 + 3.20)
        paint_sash(r, uz, 1.00, 2.35, 1.40)

    # Slate hipped roof, cream cornice & cupola, limestone apron & foundation
    r = p["slate"] = ot.strip(s, "slate roof", 3.6, 2.4, px=56)
    op.shingles(r, "#3f464d", 0.18, 0.28)

    r = p["cupola"] = s.place(96, 96, 0.86, 0.86, name="cupola louver side")
    r.fill("#ede7d8")
    r.raised(0.04, 0.04, 0.82, 0.82, 0.03)
    r.fill("#2d3238", r.box(0.16, 0.44, 0.70, 0.74))
    for ly in np.linspace(0.48, 0.70, 5):
        r.fill("#cfc9b8", r.box(0.18, float(ly), 0.68, float(ly) + 0.02))

    p["limestone"] = ot.flat(s, "limestone", "#cfc9b8", 0.06, 64, 64, (1.2, 1.2))
    p["cream"] = ot.flat(s, "cream trim", "#ede7d8", 0.04, 48, 48, (0.8, 0.8))
    p["dark"] = ot.flat(s, "dark iron", "#2d3238", 0.06, 48, 48, (0.8, 0.8))
    p["brass"] = ot.flat(s, "brass", "#c69e3e", 0.06, 32, 32, (0.4, 0.4))
    p["steel"] = ot.flat(s, "steel pole", "#b7bfc7", 0.05, 32, 32, (0.4, 0.4))
    p["navy"] = ot.flat(s, "postal navy", "#223b59", 0.05, 48, 48, (0.8, 0.8))

    # Exterior postal blue mail drop box (0.58 x 1.04 m)
    r = p["mailbox"] = s.place(72, 112, 0.58, 1.04, name="mail drop box")
    r.fill("#27538a")
    r.mottle(0.2, 0.3, 0.07)
    r.fill("#1d3b63", r.box(0.06, 0.76, 0.52, 0.94))
    r.fill("#f0ece0", r.box(0.09, 0.50, 0.49, 0.70))
    r.fill("#223b59", sg.write(r, "U.S. MAIL", "gothic", 0.29, 0.60, 0.065))
    r.fill("#8f4234", sg.write(r, "LETTERS", "gothic", 0.29, 0.52, 0.05))

    # ---------------- Indoors ----------------
    r = p["terrazzo"] = ot.strip(s, "terrazzo floor", 2.8, 2.8, px=52)
    r.fill("#d7d2c6")
    r.mottle(0.7, 0.7, 0.06)
    r.mottle(0.08, 0.08, 0.07)
    r.shade(np.maximum((r.X / 0.70) % 1.0 < 0.03, (r.Y / 0.70) % 1.0 < 0.03), "#9b9588", 0.35)

    p["plaster"] = ot.flat(s, "indoor plaster", "#e8e2d3", 0.05, 64, 64, (2.0, 2.0))
    p["oak"] = ot.flat(s, "oak joinery", "#8f6239", 0.08, 64, 64, (1.2, 1.0))
    p["canvas"] = ot.flat(s, "canvas mail hamper", "#c9ba9a", 0.09, 48, 48, (0.8, 0.8))

    # Oak postal counter front (2.90 x 0.96 m), PO box bronze bank (1.90 x 2.10 m), 24h parcel lockers (2.30 x 2.04 m)
    r = p["counter"] = s.place(216, 76, 2.90, 0.96, name="oak postal counter")
    r.fill("#8f6239")
    r.mottle(0.7, 0.3, 0.09)
    for i in range(4):
        r.raised(0.10 + i * 0.70, 0.12, 0.72 + i * 0.70, 0.82, 0.03)
    r.fill("#cfc9b8", r.box(0, 0.90, 2.90, 0.96))

    r = p["pobox"] = s.place(152, 168, 1.90, 2.10, name="bronze po boxes")
    r.fill("#8f6239")
    r.fill("#b58c38", r.box(0.14, 0.42, 1.76, 1.82))
    for gx in np.linspace(0.14, 1.76, 9):
        r.shade(r.box(float(gx) - 0.01, 0.42, float(gx) + 0.01, 1.82), "#3a2c14", 0.65)
    for gy in np.linspace(0.42, 1.82, 8):
        r.shade(r.box(0.14, float(gy) - 0.01, 1.76, float(gy) + 0.01), "#3a2c14", 0.65)

    r = p["lockers"] = s.place(184, 164, 2.30, 2.04, name="parcel lockers")
    r.fill("#46586b")
    r.fill("#223b59", r.box(0.04, 1.82, 2.26, 1.98))
    r.fill("#f0ece0", sg.write(r, "24-HOUR PARCEL LOCKERS", "gothic", 1.15, 1.86, 0.08, track=0.04))
    r.fill("#45b8a8", r.box(0.06, 1.76, 2.24, 1.81))
    for gx in (0.58, 1.15, 1.72):
        r.shade(r.box(gx - 0.012, 0.12, gx + 0.012, 1.74), "#1d252e", 0.7)
    for gy in (0.48, 0.90, 1.32):
        r.shade(r.box(0.06, gy - 0.012, 2.24, gy + 0.012), "#1d252e", 0.7)
    r.fill("#1e2329", r.box(0.98, 1.02, 1.32, 1.44))
    r.fill("#45b8a8", r.box(1.02, 1.14, 1.28, 1.38))
    r.sheet.lamps.append((r, 1.02, 1.14, 1.28, 1.38))

    r = p["lamp"] = s.place(36, 36, 0.32, 0.32, name="ceiling lamp")
    r.fill("#f7e8aa")
    r.sheet.lamps.append((r, 0.03, 0.03, 0.29, 0.29))
    return p


def model(t, p, st, far):
    # Foundation, front limestone apron & rear carrier pad
    t.box((0.0, -0.225, APRON_D / 2.0), (W + 0.20, 0.45, D + APRON_D + 0.20), p["dark"], sides="SNEWU")
    t.box((0.0, FLOOR_Y / 2.0, Z1 + APRON_D / 2.0), (W + 0.16, FLOOR_Y, APRON_D + 0.08), p["limestone"], sides="SNEWU")
    t.box((-2.10, 0.018, Z0 - 0.55), (2.10, 0.036, 1.10), p["limestone"], sides="SNEWU")

    # Outer brick walls
    if far:
        t.face("south", X0, X1, 0.0, EAVE_Y, Z1, p["front"], whole=True)
        t.face("north", X0, X1, 0.0, EAVE_Y, Z0, p["back"], whole=True)
    else:
        t.wall("south", Z1, X0, X1, 0.0, EAVE_Y, p["front"], FRONT_DOOR)
        t.wall("north", Z0, X0, X1, 0.0, EAVE_Y, p["back"], REAR_DOOR)
        for mid, dw, y0, y1, zf, z_in in ((0.0, 1.30, FLOOR_Y, FLOOR_Y + 2.25, Z1, Z1 - T),
                                          (-2.10, 1.10, FLOOR_Y, FLOOR_Y + 2.15, Z0 + T, Z0)):
            t.face("east", z_in, zf, y0, y1, mid - dw / 2, p["cream"], whole=True, ground=False)
            t.face("west", z_in, zf, y0, y1, mid + dw / 2, p["cream"], whole=True, ground=False)
            t.flat_up(mid - dw / 2, mid + dw / 2, z_in, zf, y1, p["cream"], down=True, whole=True)

    t.face("west", Z0, Z1, 0.0, EAVE_Y, X0, p["west"], whole=True)
    t.face("east", Z0, Z1, 0.0, EAVE_Y, X1, p["east"], whole=True)

    # Pedimented limestone entry hood & rear carrier rain canopy
    t.box((0.0, 2.74, Z1 + 0.14), (2.10, 0.18, 0.32), p["limestone"], sides="SNEWUD")
    t.box((-2.10, FLOOR_Y + 2.50, Z0 - 0.42), (1.60, 0.08, 0.84), p["dark"], sides="SNEWUD")

    # Overhanging cream box cornice & hipped slate roof (frustum from 8.24 x 7.04 at 3.72 to 2.30 x 0.12 at 4.95)
    t.box((0.0, EAVE_Y + 0.06, 0.0), (W + 0.56, 0.14, D + 0.56), p["cream"], sides="SNEWUD")
    sh.frustum(t, p["slate"], 0.0, 0.0, W + 0.64, D + 0.64, EAVE_Y + 0.12, 2.30, 0.12, RIDGE_Y, top=p["cream"])

    # Central white louvered ridge cupola + pyramidal slate cap + brass finial
    t.box((0.0, 5.02, 0.0), (1.06, 0.44, 1.06), p["cream"], sides="SNEWU")
    t.box((0.0, 5.42, 0.0), (0.86, 0.42, 0.86), p["cupola"], sides="SNEW")
    sh.frustum(t, p["slate"], 0.0, 0.0, 1.12, 1.12, 5.64, 0.08, 0.08, 6.04, top=p["brass"], under=p["cream"])
    t.box((0.0, 6.18, 0.0), (0.10, 0.24, 0.10), p["brass"], sides="SNEWU")

    # Exterior front apron props: blue mail drop box (east) & aluminum flagpole on limestone plinth (west)
    mx, mz = 2.85, Z1 + 0.78
    t.box((mx, FLOOR_Y + 0.68, mz), (0.60, 1.12, 0.60), p["mailbox"], sides="SNEWU")
    fx, fz = -3.15, Z1 + 0.82
    t.box((fx, FLOOR_Y + 0.28, fz), (0.56, 0.56, 0.56), p["limestone"], sides="SNEWU")
    t.box((fx, FLOOR_Y + 2.55, fz), (0.09, 3.98, 0.09), p["steel"], sides="SNEWU", per={"U": p["brass"]})
    if not far:
        t.box((fx + 0.44, FLOOR_Y + 4.16, fz), (0.82, 0.46, 0.04), p["navy"], sides="SNEWUD")

    if far:
        return

    # Walkable `inside` room
    t.inside()
    ix0, ix1, iz0, iz1 = X0 + T, X1 - T, Z0 + T, Z1 - T
    iy1 = EAVE_Y - 0.16
    t.flat_up(ix0, ix1, iz0, iz1, FLOOR_Y, p["terrazzo"])
    t.flat_up(ix0, ix1, iz0, iz1, iy1, p["plaster"], down=True)
    t.wall("south", iz0, ix0, ix1, FLOOR_Y, iy1, p["plaster"], REAR_DOOR)
    t.wall("north", iz1, ix0, ix1, FLOOR_Y, iy1, p["plaster"], FRONT_DOOR)
    t.face("east", iz0, iz1, FLOOR_Y, iy1, ix0, p["plaster"], whole=True)
    t.face("west", iz0, iz1, FLOOR_Y, iy1, ix1, p["plaster"], whole=True)

    # Pinned-open front navy door leaf
    t.box((-0.56, FLOOR_Y + 1.11, Z1 - 0.76), (0.06, 2.20, 1.06), p["navy"], sides="SNEWU")

    # NW oak postal counter with limestone top & brass teller bars
    t.box((-1.00, FLOOR_Y + 0.48, -0.65), (2.94, 0.96, 0.78), p["counter"], sides="SNEWU", per={"U": p["limestone"]})
    for gx in (-2.38, -1.55, -0.45, 0.38):
        t.box((gx, FLOOR_Y + 1.54, -0.65), (0.06, 1.12, 0.06), p["oak"], sides="SNEW")
    t.box((-1.00, FLOOR_Y + 2.12, -0.65), (2.90, 0.09, 0.09), p["oak"], sides="SNEWUD")
    for bx in (-2.18, -1.96, -1.74, -0.22, 0.0, 0.22):
        t.box((bx, FLOOR_Y + 1.54, -0.65), (0.04, 1.08, 0.04), p["brass"], sides="SNEW")

    # Rear sorting table & canvas mail hamper
    t.box((1.25, FLOOR_Y + 0.44, -2.42), (2.10, 0.88, 0.76), p["oak"], sides="SNEWU")
    t.box((-0.65, FLOOR_Y + 0.40, -2.20), (0.76, 0.76, 0.62), p["canvas"], sides="SNEWU")

    # West bronze PO box wall & freestanding writing desk
    t.box((-3.30, FLOOR_Y + 1.05, 1.45), (0.44, 2.10, 1.90), p["oak"], sides="SNWU", per={"E": p["pobox"]})
    t.box((-1.65, FLOOR_Y + 1.02, 1.45), (0.64, 0.08, 1.10), p["oak"], sides="SNEWUD")
    for lx in (-1.92, -1.38):
        for lz in (0.98, 1.92):
            t.box((lx, FLOOR_Y + 0.50, lz), (0.06, 0.98, 0.06), p["oak"], sides="SNEW")

    # East 24-hour PIN parcel locker bay & 4 ceiling lamps
    t.box((3.20, FLOOR_Y + 1.02, 1.20), (0.60, 2.04, 2.30), p["steel"], sides="SNEU", per={"W": p["lockers"]})
    for lx in (-1.65, 1.65):
        for lz in (-1.10, 1.20):
            t.box((lx, iy1 - 0.03, lz), (0.32, 0.06, 0.32), p["lamp"], sides="SNEWD")


ot.build(
    __file__,
    "mill_post_office",
    {"": dict(seed=4702)},
    paint,
    model,
    "Tolvermill's 7.6 x 6.4 m 1938 red-brick and limestone rural post office, painted on one sheet.",
)
