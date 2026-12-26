"""The 1968 strip's four-bay coin car wash, painted: glazed block, the aqua canopy, the highway sign, the vacuums.

Run with:  python3 art/build.py oxgate_car_wash_painted
Today's shape and solid (art/oxgate_car_wash.py). Somebody has just been through bay two and left suds round the drain;
the change machine's lamp is on and the man who empties the coin boxes has chalked the date on the boiler door.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_home_paint as hm
import oc_painter as op
import oc_trade as ot

X0, X1, BW, ZW, CL, TOP = -11.40, -8.20, 4.35, 4.20, 3.50, 4.55
DIVS = [X1 + BW * i for i in range(5)]
C0, C1, CZ = -11.85, 9.65, 5.05
MX = (X0 + X1) / 2
CREAM, AQUA, CORAL, YELLOW, CHROME = "#e5dfd0", "#1f8f9b", "#d64e39", "#e0b02c", "#c4cbd0"


def glazed(r):
    r.blocks(CREAM, 0.40, 0.20, 0.014, "#a8a190", vary=0.035, chance=0.2, tints=("#dcd5c4", "#ece7da"))
    r.mottle(2.0, 1.4, 0.06)


def splash(r):
    r.fill(AQUA, r.box(0, 1.43, r.mw, 1.87))
    k = 0.2
    while k < r.mw:
        r.fill("#9cc4c6", r.box(k, 1.43, k + 0.015, 1.87))
        k += 0.2
    r.shade((1 - op.ramp(r.Y, 0.0, 1.0)) * (0.4 + 0.6 * r.noise(0.6, 0.4)), "#5a5446", 0.55)
    r.light((1 - op.ramp(r.Y, 0.3, 1.3)) * op.ramp(r.noise(0.25, 0.25), 0.62, 0.85), "#ffffff", 0.4)
    for _ in range(int(r.mw)):
        r.drip(float(r.rng.uniform(0.2, r.mw - 0.2)), 3.5, float(r.rng.uniform(0.5, 2.0)), 0.16, "#8a7a5a", 0.3)


def paint(s, st):
    p = {}
    p["bay"] = r = ot.block(s, "bay wall", 2 * ZW, CL, 48)
    glazed(r)
    splash(r)
    r.fill(CORAL, r.box(3.5, 1.15, 4.35, 1.95))                                  # the coin selector
    r.fill(CHROME, r.box(3.62, 1.3, 4.22, 1.72))
    r.letters("75c", 3.92, 1.78, 0.14, "#f5f1e6", thick=0.22, thin=0.18, serif=False)
    for k in range(5):
        r.fill("#2e3338", r.oval(3.72 + 0.1 * k, 1.42, 0.035, 0.035))
    r.fill("#2e3338", r.line(4.45, 1.9, 4.9, 0.55, 0.05))
    r.fill("#2e3338", r.line(4.9, 0.55, 5.15, 1.2, 0.05))
    r.fill(CHROME, r.box(5.08, 0.75, 5.2, 1.6))
    p["end"] = r = ot.block(s, "wall end", 0.34, CL, 60)
    glazed(r)
    r.fill(AQUA, r.box(0, 1.43, 0.34, 1.87))
    hm.old(r, 0.8, 1)
    p["west"] = r = ot.block(s, "west", 2 * ZW, CL, 44)
    glazed(r)
    r.fill(AQUA, r.box(0, 1.54, 2 * ZW, 2.06))
    r.fill(CORAL, r.box(0, 2.09, 2 * ZW, 2.23))
    hm.old(r, 1.2, 8)
    p["back"] = r = ot.block(s, "boiler back", X1 - X0, CL, 48)
    glazed(r)
    u = X1 - MX
    hm.doorframe(r, u, 1.1, 2.21, "#4a5056")
    r.fill("#2e3338", r.box(u - 0.55, 0, u + 0.55, 2.21))
    r.raised(u - 0.45, 0.15, u + 0.45, 1.0, 0.04, sunk=True)
    r.fill("#c4cbd0", r.oval(u + 0.36, 1.1, 0.05, 0.05))
    r.letters("KEEP OUT", u, 1.55, 0.13, "#e0b02c", thick=0.22, thin=0.18, serif=False)
    hm.old(r, 1.0, 5)
    p["front"] = r = ot.block(s, "mech front", 0.32, CL, 60)
    glazed(r)
    hm.old(r, 0.8, 1)
    p["alcove"] = r = ot.block(s, "alcove", X1 - X0 - 0.64, CL, 56)
    glazed(r)
    r.shade(op.ramp(r.Y, 2.2, 3.5), "#4a4438", 0.3)
    r.light(r.oval(1.3, 3.4, 1.4, 0.9, 0.6), "#fff0c0", 0.5)
    op.glows(r, 0.15, 3.3, 2.4, 3.45)
    r.fill("#fbf0be", r.box(0.15, 3.3, 2.4, 3.45))
    for k, (name, c, word) in enumerate((("changer", CHROME, "CHANGE"), ("towels", CORAL, "TOWELS"), ("wax", YELLOW, "WAX"))):
        p[name] = r = ot.block(s, name, 0.7, 1.45, 60)
        r.fill(c)
        r.mottle(0.3, 0.5, 0.08)
        r.fill("#262c32", r.box(0.1, 0.62, 0.6, 1.08))
        r.letters(word, 0.35, 1.18, 0.11, "#262c32", thick=0.22, thin=0.18, serif=False)
        for i in range(3):
            r.fill(("#8fd0a0", "#f5f1e6", "#e8c04a")[i], r.box(0.16 + 0.15 * i, 0.74, 0.27 + 0.15 * i, 0.98))
        r.fill(CHROME, r.box(0.18, 0.3, 0.52, 0.46))
        r.drip(0.5, 0.28, 0.25, 0.08, "#8a4a26", 0.5)
    p["canopy"] = r = ot.strip(s, "fascia", 4.3, TOP - CL, 56)
    r.fill(AQUA)
    r.mottle(1.0, 0.5, 0.1)
    r.fill(CORAL, r.box(0, 0.05, 4.3, 0.19))
    r.fill(CORAL, r.box(0, 0.89, 4.3, 1.05))
    r.drip(1.1, 0.89, 0.6, 0.16, "#8a5a32", 0.4)
    r.drip(3.2, 0.89, 0.5, 0.12, "#8a5a32", 0.35)
    for name, w, h in (("board_s", 14.8, 0.84), ("board_n", 11.4, 0.78)):
        p[name] = r = ot.block(s, name, w, h, 40)
        r.fill(CREAM)
        r.fill("#f5f1e6", r.box(0.1, 0.06, w - 0.1, h - 0.06))
        r.raised(0.1, 0.06, w - 0.1, h - 0.06, 0.04, sunk=True)
        for k in range(int(w)):
            r.drip(0.5 + k, h - 0.07, float(r.rng.uniform(0.1, 0.4)), 0.09, "#8a7a5a", 0.3)
    p["soffit"] = r = ot.block(s, "soffit", C1 - C0, 2 * CZ, 24)
    r.fill("#ded8c8")
    r.mottle(2.0, 1.5, 0.1)
    for k in range(1, 22):
        r.shade(r.box(k, 0, k + 0.04, 2 * CZ), "#6a6456", 0.45)
    for d in DIVS[:4]:
        x = d + BW / 2 - C0
        for z in (CZ - 2.2, CZ + 2.2):
            r.light(r.oval(x, z, 0.9, 1.5, 0.6), "#fff0c0", 0.5)
            r.fill(CHROME, r.box(x - 0.23, z - 0.8, x + 0.23, z + 0.8))
            r.fill("#fbf0be", r.box(x - 0.18, z - 0.75, x + 0.18, z + 0.75))
            op.glows(r, x - 0.18, z - 0.75, x + 0.18, z + 0.75)
    r.light(r.oval(MX - C0, CZ - 3.78, 1.3, 0.5, 0.4), "#fff0c0", 0.5)
    p["roof"] = hm.tar(s, "roof", C1 - C0, 2 * CZ)
    p["slab"] = r = ot.block(s, "slab", 24.4, 10.8, 32)
    r.fill("#9c9a92")
    r.mottle(2.5, 2.0, 0.14)
    r.mottle(0.5, 0.5, 0.08)
    for k in range(1, 8):
        r.shade(r.box(3.05 * k, 0, 3.05 * k + 0.04, 10.8), "#45423a", 0.6)
    for d in DIVS[:4]:
        u = d + BW / 2 + 12.0
        r.shade(r.oval(u, 5.4, 1.2, 4.2, 1.0), "#4c5258", 0.3)                   # wet
        r.fill("#353a40", r.box(u - 0.24, 2.0, u + 0.24, 8.8))
        y = 2.1
        while y < 8.7:
            r.fill("#15181c", r.box(u - 0.18, y, u + 0.18, y + 0.07))
            y += 0.18
    u = DIVS[1] + BW / 2 + 12.0
    r.fill("#eef2f2", r.oval(u - 0.5, 4.6, 0.7, 1.1, 0.3) * op.ramp(r.noise(0.2, 0.2), 0.45, 0.65))
    p["yellow"] = r = ot.block(s, "bollard", 0.2, 1.08, 90)
    r.fill(YELLOW)
    r.fill(CORAL, r.box(0, 0.8, 0.2, 0.95))
    r.shade(r.box(0, 0, 0.2, 0.25) * r.noise(0.1, 0.1), "#2a2418", 0.8)
    p["chrome"] = ot.flat(s, "chrome", CHROME, 0.1)
    p["steel"] = ot.flat(s, "steel", "#2e3338", 0.15)
    p["coral"] = ot.flat(s, "coral", CORAL, 0.12)
    p["lamp"] = r = ot.flat(s, "lamp", "#fbf0be", 0.02)
    op.glows(r, 0.05, 0.05, 0.95, 0.65)
    p["vent"] = hm.vent(s, "boiler vent", "#b4bcc0", 1.9, 0.76)
    p["sign"] = r = ot.block(s, "pylon sign", 2.64, 1.90, 56)
    r.fill(AQUA)
    r.fill(CORAL, r.box(0.05, 0.04, 2.59, 1.86))
    r.fill("#f5f1e6", r.box(0.18, 0.17, 2.46, 1.73))
    r.raised(0.18, 0.17, 2.46, 1.73, 0.05, sunk=True)
    for x in (0.5, 1.4, 2.1):
        r.drip(x, 1.72, float(r.rng.uniform(0.4, 1.0)), 0.12, "#8a6a4a", 0.3)
    p["vac"] = r = ot.block(s, "vacuum", 0.64, 1.32, 70)
    r.fill(CHROME)
    r.mottle(0.2, 0.6, 0.14)
    r.fill(AQUA, r.box(0.17, 0.62, 0.47, 1.04))
    r.fill("#262c32", r.box(0.26, 0.86, 0.38, 0.92))
    r.letters("VAC", 0.32, 1.1, 0.13, CORAL, thick=0.24, thin=0.2, serif=False)
    r.shade(r.box(0, 0, 0.64, 0.2), "#3a3428", 0.5)
    p["curb"] = r = ot.block(s, "curb", 1.48, 7.24, 30)
    r.fill(YELLOW)
    r.fill("#9c9a92", r.box(0.12, 0.12, 1.36, 7.12))
    r.mottle(0.5, 0.8, 0.14)
    p["curbside"] = r = ot.strip(s, "curb side", 4.0, 0.22, 40)
    r.fill(YELLOW)
    r.mottle(0.5, 0.2, 0.2)
    return p


def model(t, p, st, far):
    # the slab, the boiler room with its alcove, the dividers
    t.flat_up(-12.0, 12.4, -5.4, 5.4, 0.04, p["slab"], whole=True)
    t.face("west", -ZW, ZW, 0, CL, X0, p["west"])
    t.face("east", -ZW, ZW, 0, CL, X1, p["bay"])
    t.face("north", X0, X1, 0, CL, -ZW, p["back"])
    back = 3.30
    t.face("south", X0 + 0.32, X1 - 0.32, 0, CL, back, p["alcove"])
    for a, b in ((X0, X0 + 0.32), (X1 - 0.32, X1)):
        t.face("south", a, b, 0, CL, ZW, p["front"], whole=True)
    if not far:
        t.face("east", back, ZW, 0, CL, X0 + 0.32, p["front"], whole=True)
        t.face("west", back, ZW, 0, CL, X1 - 0.32, p["front"], whole=True)
        for x, w, name in ((-10.55, 0.76, "changer"), (-9.70, 0.64, "towels"), (-8.95, 0.60, "wax")):
            t.box((x, 1.22, 3.55), (w, 1.46, 0.44), p[name], sides="SEWU", per={"E": p["steel"], "W": p["steel"], "U": p["steel"]})
    for i, x in enumerate(DIVS):
        if i:
            for way, at in (("west", x - 0.17), ("east", x + 0.17)):
                if not (far and ((i < 4 and way == "east") or (i < 4 and i > 1))):
                    t.face(way, -ZW, ZW, 0, CL, at, p["bay"])
            if far and 1 < i < 4:
                t.face("west", -ZW, ZW, 0, CL, x, p["bay"])
            for way, z in (("south", ZW), ("north", -ZW)):
                t.face(way, x - 0.17, x + 0.17, 0, CL, z, p["end"], whole=True)
        for z in (-ZW - 0.36, ZW + 0.36):
            if not far:
                t.box((x, 0.56, z), (0.21, 1.08, 0.21), p["yellow"], sides="SNEWU")
    # the canopy
    for way, at, a, b in (("south", CZ, C0, C1), ("north", -CZ, C0, C1), ("east", C1, -CZ, CZ), ("west", C0, -CZ, CZ)):
        t.face(way, a, b, CL, TOP, at, p["canopy"], ground=False)
    t.flat_up(C0, C1, -CZ, CZ, CL, p["soffit"], down=True, whole=True, light=1.15)
    t.flat_up(C0, C1, -CZ, CZ, TOP, p["roof"], whole=True)
    t.face("south", -7.2, 7.6, 3.61, 4.45, CZ + 0.09, p["board_s"], whole=True, ground=False)
    t.face("north", -5.5, 5.9, 3.64, 4.42, -CZ - 0.09, p["board_n"], whole=True, ground=False)
    # the highway sign
    for x in (MX - 0.84, MX + 0.84):
        t.box((x, 4.84, 3.85), (0.14, 0.60, 0.14), p["chrome"], sides="S" if far else "SNEW")
    t.box((MX, 6.03, 3.85), (2.64, 1.90, 0.30), p["sign"], sides="SNE" if far else "SNEWUD", per={q: p["coral"] for q in "EWUD"})
    t.box((MX, TOP + 0.40, -1.65), (1.80, 0.72, 1.94), p["vent"], sides="SEU" if far else "SNEWU", per={"U": p["chrome"]})
    for z in (0.35, 1.25):
        if far:
            continue
        t.box((MX - 0.45, TOP + 0.55, z), (0.24, 1.10, 0.24), p["chrome"], sides="SNEW")
        t.box((MX - 0.45, TOP + 1.08, z), (0.34, 0.08, 0.34), p["steel"], sides="SNEWU")
    # the vacuum island
    vx = 11.40
    t.box((vx, 0.12, 0.0), (1.47, 0.22, 7.24), p["curbside"], sides="SNEWU", per={"U": p["curb"]})
    for z in (-2.05, 1.65):
        t.box((vx, 0.88, z), (0.64, 1.32, 0.64), p["vac"], sides="SE" if far else "SNEW")
        if far:
            continue
        t.box((vx, 1.62, z), (0.68, 0.22, 0.68), p["coral"], sides="SNEWU")
        t.box((vx, 2.05, z), (0.07, 0.66, 0.07), p["chrome"], sides="SNEW")
        t.box((vx - 0.34, 2.36, z), (0.72, 0.07, 0.07), p["chrome"], sides="SNUD")
        t.box((vx - 0.66, 1.58, z), (0.07, 1.50, 0.07), p["steel"], sides="SNEW")
        t.box((vx, 0.60, z + 0.84), (0.52, 0.76, 0.52), p["steel"], sides="SNEWU")
    t.box((vx, 2.95, 0.0), (0.14, 5.50, 0.14), p["steel"], sides="EW" if far else "SNEW")
    if not far:
        t.box((vx, 5.72, 0.0), (0.44, 0.14, 1.18), p["chrome"], sides="SNEWU")
        t.box((vx, 5.63, 0.0), (0.40, 0.05, 1.10), p["lamp"], sides="SNEWD")
        # the wash booms
        for d in DIVS[:4]:
            x = d + BW / 2
            t.box((x, CL - 0.14, 0.0), (0.18, 0.26, 0.18), p["chrome"], sides="SNEW")
            t.box((x + 0.55, CL - 0.26, 0.10), (1.35, 0.07, 0.07), p["chrome"], sides="SNUD")


ot.build(__file__, "oxgate_car_wash", {"": {"seed": 644}}, paint, model,
         "The 1968 strip's coin car wash, painted: four drive-through bays of glazed block with trench drains and booms, "
         "boiler room with vending alcove, aqua canopy and highway sign with blank boards, the vacuum island.")
