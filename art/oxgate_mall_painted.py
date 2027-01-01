"""Oxgate Regional Enclosed Mall, painted. Today's shape and solid (art/oxgate_mall.py), drawn as long faces.

Run with:  python3 art/build.py oxgate_mall_painted
Everything a player walks in today stays: both department stores, the 20 shops, the food court, both entry galleries
and the four lorry docks. The upper floor is a closed shell, painted.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oc_painter as op
import oc_trade as ot

F = 0.04
H = 10.6                                        # the roof of the middle
WIDTHS = (8.0, 10.0, 12.0, 10.0, 8.0)
ACCENTS = ("#355847", "#2f445c", "#6e3338", "#a8793d", "#385e64")
GOODS = ("#b4533f", "#d8b24a", "#4f7d8c", "#7a9a57", "#e8ddc4", "#8c5f86", "#3f4f6e", "#c97f4a")
# the two department stores: x0, x1, the outer wall, which way it faces, parapet, paints
ANCHORS = (dict(x0=-120.0, x1=-70.0, out=-120.0, sgn=-1, top=13.2, wall="#d9d2c5", trim="#b8b0a2", band="#a3563c", k="west"),
           dict(x0=70.0, x1=120.0, out=120.0, sgn=1, top=12.8, wall="#8d4b3a", trim="#dfd8ca", band="#6c372a", k="east"))


def goods(r, x0, y0, x1, y1, shelves=4, wide=0.34):
    """Shelves of boxes and bottles."""
    r.fill("#3a2a20", r.box(x0, y0, x1, y1))
    step = (y1 - y0) / shelves
    for j in range(shelves):
        y, x = y0 + j * step + 0.05, x0 + 0.06
        while x < x1 - 0.12:
            w = r.rng.uniform(0.4, 1.3) * wide
            r.fill(GOODS[r.rng.integers(len(GOODS))], r.box(x, y, min(x + w, x1 - 0.05), y + step * r.rng.uniform(0.45, 0.8)), 0.9)
            x += w + 0.05
        r.fill("#c9b896", r.box(x0, y0 + j * step, x1, y0 + j * step + 0.05))


def mottled(r, colour, amount=0.06, size=1.5):
    r.fill(colour)
    r.mottle(size, size * 0.7, amount)


def foot(r, a=0.3):
    r.shade(1 - op.ramp(r.Y, 0.0, 0.9), "#6a5a48", a)


def sign(r, cx, cy, w, h, frame="#8a8276", lit=False):
    """A blank board, for a name that is stood on it later. lit: it lights at night, as the plain mall's outside boards do."""
    if lit:
        op.glows(r, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    r.fill(frame, r.box(cx - w / 2 - 0.1, cy - h / 2 - 0.1, cx + w / 2 + 0.1, cy + h / 2 + 0.1))
    r.fill("#ebe5d8", r.box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    r.shade(r.box(cx - w / 2, cy + h / 2 - 0.12, cx + w / 2, cy + h / 2), "#8a7a68", 0.5)


def glazing(r, x0, y0, x1, y1, pane=1.3, lit=False):
    r.fill("#3e464e", r.box(x0, y0, x1, y1))
    n = max(1, int(round((x1 - x0) / pane)))
    for i in range(n):
        a = x0 + i * (x1 - x0) / n
        op.pane(r, a + 0.07, y0 + 0.08, a + (x1 - x0) / n - 0.07, y1 - 0.08, seed_x=i, lights=lit)


def bronze_wall(r, mid, width, head, high):
    """The vestibule's wall: bronze frame, glass each side of the doorway."""
    mottled(r, "#4a3f34", 0.08, 0.8)
    for s in (-1, 1):
        c = mid + s * (width / 2 + 1.7)
        if 0 < c < r.mw:
            glazing(r, max(0.1, c - 1.6), F + 0.1, min(r.mw - 0.1, c + 1.6), F + 3.1, 1.6, lit=True)
    r.fill("#c29b48", r.box(mid - width / 2 - 0.15, F + head, mid + width / 2 + 0.15, F + head + 0.14))
    glazing(r, mid - width / 2, F + head + 0.3, mid + width / 2, min(high - 0.3, F + head + 1.2), 1.2, lit=True)


def paint(s, st):
    p = {}
    # ---- outside
    for a in ANCHORS:
        k, top = a["k"], a["top"]
        front = p[k + " front"] = ot.block(s, k + " store front", 50.0, top, 14)
        side = p[k + " side"] = ot.strip(s, k + " store side", 50.0, top, 16)
        for r, piers in ((front, (5, 15, 35, 45)), (side, (5, 15, 25, 35, 45))):
            if a["k"] == "east":
                r.blocks(a["wall"], 0.9, 0.32, 0.04, "#b9a392", vary=0.07)
            else:
                mottled(r, a["wall"], 0.05, 3.0)
                for y in (2.7, 5.4, 8.1):
                    r.shade(r.box(0, y, r.mw, y + 0.08), "#8a7a68", 0.45)
                for i in range(1, 20):
                    r.shade(r.box(i * 2.5, 0, i * 2.5 + 0.07, top), "#8a7a68", 0.3)
            r.fill(a["band"], r.box(0, top - 1.68, r.mw, top - 1.02))
            r.fill(a["trim"], r.box(0, top - 0.45, r.mw, top))
            for x in piers:
                r.shade(r.box(x + 0.45, 0, x + 1.0, top - 0.4), "#4a3a30", 0.35)
                r.fill(a["trim"], r.box(x - 0.45, 0, x + 0.45, top - 0.4))
                r.light(r.box(x - 0.45, 0, x - 0.3, top - 0.4), alpha=0.3)
            foot(r, 0.35)
        sign(front, 25.0, 8.8, 18.0, 1.9, lit=True)
    p["vitrine"] = r = ot.block(s, "store window", 12.0, 3.0, 24)
    glazing(r, 0, 0, 12, 3.0, 2.0, lit=True)
    for i in range(5):
        x = 1.2 + 2.4 * i
        r.fill(GOODS[i], r.poly([(x - 0.25, 0.5), (x + 0.25, 0.5), (x + 0.12, 1.5), (x - 0.12, 1.5)]), 0.8)
        r.fill("#d8c4a8", r.oval(x, 1.68, 0.14, 0.16), 0.8)
    p["sign"] = r = ot.block(s, "store sign", 16.0, 1.9, 24)
    sign(r, 8.0, 0.95, 15.8, 1.7, lit=True)

    p["stucco"] = r = ot.strip(s, "stucco wall", 24.0, H, 18)
    mottled(r, "#d3cabd", 0.06, 2.0)
    r.fill("#8d4b3a", r.box(0, 0, 24, 2.65))
    for j in range(10):
        r.fill("#b9a392", r.box(0, j * 0.265, 24, j * 0.265 + 0.035), 0.6)
        for i in range(32):
            r.fill("#b9a392", r.box(i * 0.75 + (j % 2) * 0.375, j * 0.265, i * 0.75 + (j % 2) * 0.375 + 0.035, (j + 1) * 0.265), 0.6)
    r.fill("#dfd8ca", r.box(0, 2.62, 24, 2.8))
    r.fill("#b8b0a2", r.box(0, H - 0.7, 24, H))
    for i in range(4):
        r.shade(r.box(i * 6.0, 2.8, i * 6.0 + 0.12, H - 0.7), "#8a7a68", 0.45)
    foot(r)

    for name, turned in (("dock", False), ("dock north", True)):       # the truck's way in is the west half on both faces: on the right, seen from the north
        box = lambda x0, y0, x1, y1: r.box(14 - x1, y0, 14 - x0, y1) if turned else r.box(x0, y0, x1, y1)
        p[name] = r = ot.block(s, name + " face", 14.0, H, 20)
        mottled(r, "#d3cabd", 0.06, 2.0)
        r.fill("#9a9791", r.box(0, 0, 14, 4.6))
        r.mottle(1.2, 0.8, 0.05)
        r.fill("#454c54", box(2.35, 4.24, 7.25, 4.50))
        r.fill("#3e464e", box(9.5, 1.15, 12.9, 3.75))
        for j in range(12):
            r.light(box(9.5, 1.2 + 0.21 * j, 12.9, 1.26 + 0.21 * j), alpha=0.18)
        r.fill("#2c3036", box(9.3, 0.88, 13.1, 1.16))
        for i in range(10):
            r.fill("#d9a928", box(9.35 + 0.38 * i, 0.9, 9.52 + 0.38 * i, 1.14))
        r.fill("#b8b0a2", r.box(0, H - 0.7, 14, H))
        foot(r, 0.4)

    p["porch"] = r = ot.block(s, "entrance front", 24.0, 12.6, 18)
    mottled(r, "#d9d2c5", 0.05, 2.0)
    for y in (2.6, 5.2, 10.6):
        r.shade(r.box(0, y, 24, y + 0.08), "#8a7a68", 0.45)
    for x in (6.0, 18.0):
        r.shade(r.box(x, 0, x + 0.1, 12.6), "#8a7a68", 0.55)
    sign(r, 12.0, 8.6, 14.0, 1.6, lit=True)
    r.fill("#3a332c", r.box(6.0, 0, 18.0, 5.2))                                  # the porch: cut away up close, and far off its doors are laid on it
    r.fill("#a3563c", r.box(0, 11.82, 24, 12.6))
    foot(r)
    p["bronze"] = r = ot.block(s, "entrance doors", 12.0, 5.2, 32)
    bronze_wall(r, 6.0, 4.8, 3.2, 5.2)
    r.fill("#3a332c", r.box(3.6, 0, 8.4, F + 3.2))                                # the open doorway, as the store doors' below
    p["vestibule"] = r = ot.block(s, "store doors", 10.0, 5.4, 32)
    bronze_wall(r, 5.0, 4.2, 3.2, 4.4)
    r.fill("#3a332c", r.box(2.9, 0, 7.1, F + 3.2))                                # the open doorway: cut away up close, seen far off

    p["roof"] = r = ot.strip(s, "roof", 40.0, 24.0, 7)
    mottled(r, "#494d52", 0.12, 4.0)
    for i in range(10):
        r.shade(r.box(i * 4.0, 0, i * 4.0 + 0.15, 24), "#2a2c30", 0.5)
    p["glass roof"] = r = ot.strip(s, "skylight", 24.0, 8.0, 14)
    mottled(r, "#6d92a8", 0.08, 3.0)
    r.light(r.noise(5.0, 3.0) * 0.6, "#dceaf2", 0.35)
    for i in range(16):
        r.fill("#454c54", r.box(i * 1.5, 0, i * 1.5 + 0.09, 8))
    r.fill("#454c54", r.box(0, 0, 24, 0.3))
    r.fill("#454c54", r.box(11.83, 0, 12.17, 8))
    p["glazed"] = r = ot.block(s, "glazed ceiling", 16.0, 16.0, 10)
    mottled(r, "#b9d2df", 0.07, 3.0)
    for i in range(9):
        r.fill("#565e66", r.box(i * 2.0 - 0.09, 0, i * 2.0 + 0.09, 16))
        r.fill("#565e66", r.box(0, i * 2.0 - 0.09, 16, i * 2.0 + 0.09))
    p["plant room"] = r = ot.block(s, "roof plant", 10.0, 1.9, 24)
    mottled(r, "#b8b0a2", 0.08, 1.0)
    for x0 in (0.8, 5.4):
        for j in range(8):
            r.fill("#5f5a52", r.box(x0, 0.3 + 0.16 * j, x0 + 3.6, 0.37 + 0.16 * j))
    foot(r)

    # ---- the concourse
    for i, w in enumerate(WIDTHS):
        r = p["shop%d" % i] = ot.block(s, "shopfront %d" % (i + 1), w, 4.6, 32)
        acc = ACCENTS[i]
        mottled(r, "#ebe6dc", 0.04, 1.0)
        for x0, x1 in ((0.28, w / 2 - 1.8), (w / 2 + 1.8, w - 0.28)):
            r.fill("#3e464e", r.box(x0, 0.7, x1, 2.8))
            goods(r, x0 + 0.1, 0.78, x1 - 0.1, 2.35, 2, 0.5)
            r.light(r.box(x0 + 0.1, 0.78, x1 - 0.1, 2.72), "#cfe6e6", 0.18)
            op.glows(r, x0 + 0.1, 0.78, x1 - 0.1, 2.72)
            for x in (x0 + (x1 - x0) * 0.45, x0 + (x1 - x0) * 0.56):
                r.light(r.line(x, 0.8, x + 0.5, 2.7, 0.12, 0.05) * r.box(x0, 0.78, x1, 2.72), "#ffffff", 0.3)
            r.fill(acc, r.box(x0 - 0.08, 0, x1 + 0.08, 0.7))
            r.raised(x0 + 0.1, 0.12, x1 - 0.1, 0.58, 0.05)
        r.fill(op.mix(acc, "#000000", 0.4), r.box(w / 2 - 1.72, 0, w / 2 + 1.72, 2.96))
        r.fill(acc, r.box(0.1, 3.02, w - 0.1, 4.17))
        sign(r, w / 2, 3.59, min(w - 1.4, 6.2), 0.62, "#c29b48", lit=True)
        r.shade(r.box(0, 2.82, w, 3.02), "#3a2a20", 0.35)
        foot(r, 0.2)
    p["gallery"] = r = ot.strip(s, "upper gallery", 24.0, 6.0, 20)
    mottled(r, "#ebe6dc", 0.04, 1.5)
    glazing(r, 0.3, 1.4, 23.7, 4.2, 2.0)
    r.shade(r.box(0.3, 1.4, 23.7, 4.2), "#8a8a90", 0.3)
    r.fill("#c29b48", r.box(0, 0, 24, 1.1))
    for i in range(80):
        r.shade(r.box(i * 0.3, 0.14, i * 0.3 + 0.13, 0.92), "#5a4020", 0.55)
    for i in range(5):
        r.fill("#d8d1c5", r.box(i * 6.0 - 0.2, 1.1, i * 6.0 + 0.2, 6.0))
    r.shade(r.box(0, 5.4, 24, 6.0) * op.ramp(r.Y, 5.4, 6.0), "#8a7a68", 0.5)
    p["court low"] = r = ot.block(s, "court lower wall", 16.0, 4.6, 20)
    mottled(r, "#d3cabd", 0.07, 1.0)
    for x in (3.0, 11.0):
        r.fill("#3e464e", r.box(x, F, x + 2.0, 2.4))
        r.fill("#565e66", r.box(x + 0.1, F, x + 1.9, 2.3))
    r.fill("#b99c7c", r.box(0, 0, 16, 0.5))
    foot(r)
    p["plaster"] = r = ot.strip(s, "plaster wall", 12.0, H, 16)
    mottled(r, "#ebe6dc", 0.04, 1.5)
    r.fill("#b99c7c", r.box(0, 0, 12, 0.3))
    r.fill("#c29b48", r.box(0, 4.6, 12, 5.1))
    r.shade(r.box(0, H - 0.8, 12, H) * op.ramp(r.Y, H - 0.8, H), "#8a7a68", 0.5)
    for i in range(3):
        r.fill("#d8d1c5", r.box(i * 4.0, 0.3, i * 4.0 + 0.25, H))
    p["gate"] = r = ot.block(s, "store arch", 16.0, H, 16)
    mottled(r, "#ebe6dc", 0.04, 1.5)
    r.fill("#c29b48", r.box(2.7, F + 4.6, 13.3, F + 5.04))
    r.fill("#c29b48", r.box(0, 4.6, 2.7, 5.1))
    r.fill("#c29b48", r.box(13.3, 4.6, 16, 5.1))
    r.shade(r.box(0, H - 0.8, 16, H) * op.ramp(r.Y, H - 0.8, H), "#8a7a68", 0.5)
    for name, size, base, joint in (("aisle", 16.0, "#e3dcd0", True), ("court floor", 44.0, "#e3dcd0", False)):
        r = p[name] = (ot.strip if joint else ot.block)(s, name, size, 16.0 if joint else 40.0, 12 if joint else 6)
        mottled(r, base, 0.05, 1.0)
        for i in range(int(r.mw / 2) + 1):
            r.shade(r.box(i * 2.0, 0, i * 2.0 + 0.05, r.mh), "#8a7a68", 0.25)
        for i in range(int(r.mh / 2) + 1):
            r.shade(r.box(0, i * 2.0, r.mw, i * 2.0 + 0.05), "#8a7a68", 0.25)
    p["aisle"].fill("#b99c7c", p["aisle"].box(0, 6.3, 16, 9.7))
    r = p["court floor"]
    r.fill("#b99c7c", r.box(20.3, 0, 23.7, 40))
    r.fill("#b99c7c", r.box(0, 18.3, 44, 21.7))

    # ---- the shops inside
    p["shop wall"] = r = ot.strip(s, "shop wall", 10.0, 4.6, 24.0)
    mottled(r, "#e4dccb", 0.05, 1.0)
    r.fill("#8c5c38", r.box(0, 0, 10, 0.14))
    r.shade(r.box(0, 3.9, 10, 4.6) * op.ramp(r.Y, 3.9, 4.6), "#8a7a68", 0.55)
    for x in (1.4, 6.6):
        r.fill("#c9b896", r.box(x, 2.2, x + 2.0, 3.4))
        r.fill(GOODS[int(x) % 8], r.box(x + 0.15, 2.35, x + 1.85, 3.25), 0.75)
    p["shop floor"] = r = ot.block(s, "shop floor", 10.0, 18.0, 12)
    mottled(r, "#cfc3b1", 0.06, 0.8)
    for i in range(13):
        r.shade(r.box(i * 0.8, 0, i * 0.8 + 0.06, 18), "#8a7a68", 0.3)
    for i in range(23):
        r.shade(r.box(0, i * 0.8, 10, i * 0.8 + 0.06), "#8a7a68", 0.3)
    p["shop ceiling"] = r = ot.block(s, "shop ceiling", 10.0, 18.0, 10)
    mottled(r, "#d8d2c4", 0.04, 2.0)
    r.light(r.box(2.2, 5.6, 7.8, 12.4, 0.5), "#fff0c0", 0.5)
    r.fill("#fff4d0", r.box(2.75, 6.0, 7.25, 12.0))
    op.glows(r, 2.75, 6.0, 7.25, 12.0)
    p["shelves"] = r = ot.block(s, "shop shelves", 10.5, 2.1, 28)
    goods(r, 0, 0, 10.5, 2.1, 4)
    for i in range(5):
        r.fill("#4e3322", r.box(i * 2.6, 0, i * 2.6 + 0.09, 2.1))
    p["counter"] = r = ot.block(s, "shop counter", 3.4, 1.0, 48)
    mottled(r, "#8c5c38", 0.1, 0.5)
    for i in range(4):
        r.raised(0.1 + 0.82 * i, 0.14, 0.82 * i + 0.84, 0.82, 0.04, sunk=True)
    r.fill("#d8d1c5", r.box(0, 0.9, 3.4, 1.0))
    p["counter top"] = ot.flat(s, "counter top", "#d8d1c5", 0.06)
    p["dark wood"] = ot.flat(s, "dark wood", "#4e3322", 0.1)
    for i, c in enumerate(ACCENTS):
        r = p["table%d" % i] = ot.block(s, "display %d" % (i + 1), 2.2, 0.9, 40)
        mottled(r, c, 0.08, 0.5)
        r.raised(0.1, 0.1, 2.1, 0.68, 0.05, sunk=True)
        r.fill("#d8d1c5", r.box(0, 0.8, 2.2, 0.9))

    # ---- food court, furniture
    for i, c in enumerate(ACCENTS):
        r = p["menu%d" % i] = ot.block(s, "food stall sign %d" % (i + 1), 4.8, 1.3, 40)
        mottled(r, c, 0.08, 0.6)
        sign(r, 2.4, 0.65, 3.8, 0.72, "#c29b48", lit=True)
    p["kitchen"] = r = ot.block(s, "stall kitchen", 4.8, 4.1, 32)
    mottled(r, "#ebe6dc", 0.04, 0.8)
    for i in range(20):
        r.shade(r.box(i * 0.25, 0, i * 0.25 + 0.02, 1.9), "#8a8a90", 0.4)
    r.fill("#8f969c", r.box(0.4, 0, 2.2, 1.1))
    r.fill("#454c54", r.box(0.6, 1.1, 2.0, 1.25))
    r.fill("#8f969c", r.box(0.3, 2.0, 2.4, 2.7))
    r.fill("#c9ced2", r.box(3.0, 0, 4.2, 2.2))
    r.fill("#454c54", r.box(3.55, 0.3, 3.63, 1.9))
    p["oak"] = r = ot.flat(s, "oak", "#8c5c38", 0.12, 96, 64)
    p["red seat"] = ot.flat(s, "stool", "#a3563c", 0.1)
    p["steel"] = ot.flat(s, "steel", "#454c54", 0.08)
    p["brick"] = r = ot.block(s, "planter", 5.4, 0.86, 48)
    r.blocks("#8d4b3a", 0.45, 0.19, 0.03, "#b9a392", vary=0.08)
    r.fill("#dfd8ca", r.box(0, 0.76, 5.4, 0.86))
    p["leaves"] = r = ot.block(s, "planting", 3.8, 0.9, 40)
    mottled(r, "#3d6b3c", 0.25, 0.2)
    r.fill("#27472a", r.noise(0.16, 0.14) > 0.62)
    r.fill("#6f9a4e", r.noise(0.13, 0.11) > 0.68)

    # ---- the department stores inside
    for a, inner, floor in ((ANCHORS[0], "#ddd3c0", "#b7a58c"), (ANCHORS[1], "#d8cbb8", "#94715e")):
        k = a["k"]
        r = p[k + " wall in"] = ot.strip(s, k + " store inside wall", 24.0, 5.4, 20)
        mottled(r, inner, 0.05, 1.5)
        r.fill(a["band"], r.box(0, 3.7, 24, 4.1))
        for i in range(4):
            goods(r, i * 6.0 + 1.0, 0.3, i * 6.0 + 5.0, 2.6, 4, 0.45)
        r.shade(r.box(0, 4.6, 24, 5.4) * op.ramp(r.Y, 4.6, 5.4), "#8a7a68", 0.55)
        r = p[k + " floor"] = ot.strip(s, k + " store floor", 24.0, 8.0, 20)
        mottled(r, floor, 0.09, 0.8)
        for i in range(13):
            r.shade(r.box(i * 2.0, 0, i * 2.0 + 0.06, 8), "#5a4636", 0.25)
        r = p[k + " rack"] = ot.block(s, k + " clothes rack", 6.4, 1.36, 40)
        r.fill("#3a2a20", r.box(0, 0, 6.4, 1.36))
        x = 0.08
        while x < 6.3:
            w = r.rng.uniform(0.07, 0.16)
            r.fill(GOODS[r.rng.integers(len(GOODS))], r.box(x, r.rng.uniform(0.18, 0.42), x + w, 1.2))
            x += w + 0.015
        r.fill("#c9ced2", r.box(0, 1.2, 6.4, 1.27))
        r.fill(a["band"], r.box(0, 1.27, 6.4, 1.36))
    p["ceiling"] = r = ot.block(s, "store ceiling", 50.0, 110.0, 2.4)
    mottled(r, "#d8d2c4", 0.04, 6.0)
    for dx in (-15.0, 0.0, 15.0):
        for dz in (-16.0, 0.0, 16.0):
            r.light(r.box(21 + dx, 52 + dz, 29 + dx, 58 + dz, 1.0), "#fff0c0", 0.4)
            r.fill("#fff4d0", r.box(22 + dx, 53.4 + dz, 28 + dx, 56.6 + dz))
            op.glows(r, 22 + dx, 53.4 + dz, 28 + dx, 56.6 + dz)
    p["concrete"] = r = ot.strip(s, "concrete", 12.0, 4.6, 24)
    mottled(r, "#9a9791", 0.09, 1.0)
    r.fill("#d9a928", r.box(0, 0, 12, 0.16))
    foot(r, 0.4)
    p["yellow"] = ot.flat(s, "bollard", "#d9a928", 0.1)
    p["door leaf"] = r = ot.block(s, "swung door", 0.96, 3.12, 40)
    op.door(r, 0.04, 0.02, 0.92, 3.08, colour="#3e464e", lights=False)
    return p


def both(t, x, z0, z1, y0, y1, r):
    """A thin upright thing seen from both sides, running north to south."""
    t.face("east", z0, z1, y0, y1, x, r, whole=True)
    t.face("west", z0, z1, y0, y1, x, r, whole=True)


def jambs(t, r, way, a, b, head, c0, c1):
    """The reveal of an opening a..b through a wall c0..c1. way "x": the wall runs along x; "z": along z."""
    if way == "x":
        t.face("east", c0, c1, F, head, a, r, whole=True)
        t.face("west", c0, c1, F, head, b, r, whole=True)
        t.flat_up(a, b, c0, c1, head, r, down=True, whole=True)
    else:
        t.face("south", c0, c1, F, head, a, r, whole=True)
        t.face("north", c0, c1, F, head, b, r, whole=True)
        t.flat_up(c0, c1, a, b, head, r, down=True, whole=True)


def anchor(t, p, a, far):
    t.stretch = True                                          # floors and roofs: their lines run north to south
    x0, x1, out, sgn, top, k = a["x0"], a["x1"], a["out"], a["sgn"], a["top"], a["k"]
    cx = (x0 + x1) / 2
    outward = "east" if sgn > 0 else "west"
    inward = "west" if sgn > 0 else "east"
    inner = x0 if sgn > 0 else x1
    hole = [] if far else [(0.0, 10.0, 0.0, F + 4.4)]
    t.wall("south", 55.0, x0, x1, 0, top, p[k + " front"])
    t.wall("north", -55.0, x0, x1, 0, top, p[k + " front"])
    t.wall(outward, out, -55.0, 55.0, 0, top, p[k + " side"], hole)
    t.face(inward, -55.0, 55.0, H - 0.2, top, inner, p[k + " side"], ground=False)
    if far:
        t.flat_up(x0, x1, -55, 55, top, p["roof"])
        # the entrance, its board and the store windows, flat on the wall: this wall is a street's view from two blocks off
        t.face(outward, -8.0, 8.0, 6.85, 8.75, out + sgn * 0.1, p["sign"], whole=True, ground=False)
        t.face(outward, -5.0, 5.0, 0.0, F + 4.4, out + sgn * 0.1, p["vestibule"], whole=True)
        for z in (-15.0, 15.0):
            t.face(outward, z - 6, z + 6, F + 0.5, F + 3.5, out + sgn * 0.1, p["vitrine"], whole=True)
        return
    deck = top - 0.18                                         # the roof lies inside a low edge wall, and is what you stand on
    t.flat_up(x0, x1, -55, 55, deck, p["roof"])
    for a0, a1, b0, b1 in ((x0, x1, -55.0, -54.56), (x0, x1, 54.56, 55.0), (x0, x0 + 0.44, -54.56, 54.56), (x1 - 0.44, x1, -54.56, 54.56)):
        t.flat_up(a0, a1, b0, b1, top, p["counter top"], whole=True)
    for way, a0, a1, at in (("south", x0 + 0.44, x1 - 0.44, -54.56), ("north", x0 + 0.44, x1 - 0.44, 54.56), ("east", -54.56, 54.56, x0 + 0.44), ("west", -54.56, 54.56, x1 - 0.44)):
        t.face(way, a0, a1, deck, top, at, p["counter top"], whole=True, ground=False)
    for hz in (-24.0, 24.0):
        t.box((cx, top + 0.85, hz), (14.0, 1.9, 10.0), p["plant room"])
    t.face(outward, -8.0, 8.0, 6.85, 8.75, out + sgn * 0.1, p["sign"], whole=True, ground=False)
    for z in (-15.0, 15.0):
        t.face(outward, z - 6, z + 6, F + 0.5, F + 3.5, out + sgn * 0.05, p["vitrine"], whole=True)
    # the vestibule: side walls, lid, the doors' wall 2.8 m in, the leaves swung in
    vx = out - sgn * 2.8
    lo, hi = min(out, vx), max(out, vx)
    t.face("south", lo, hi, F, F + 4.4, -4.89, p["plaster"])
    t.face("north", lo, hi, F, F + 4.4, 4.89, p["plaster"])
    t.flat_up(lo, hi, -4.89, 4.89, F + 4.4, p["steel"], down=True, whole=True)
    t.wall(outward, vx + sgn * 0.11, -5.0, 5.0, F, F + 4.4, p["vestibule"], [(0.0, 4.2, F, F + 3.2)], Y0=0)
    jambs(t, p["steel"], "z", -2.1, 2.1, F + 3.2, min(vx - 0.11, vx + 0.11), max(vx - 0.11, vx + 0.11))
    for z in (-2.0, 2.0):
        c = vx - sgn * 0.55
        for way in ("south", "north"):
            t.face(way, c - 0.48, c + 0.48, F, F + 3.12, z, p["door leaf"], whole=True)
    # the arch to the concourse
    t.wall(outward, inner + sgn * 0.44, -54.56, 54.56, F, 5.16, p[k + " wall in"], [(0.0, 10.0, F, F + 4.6)], Y0=0)


def anchor_inside(t, p, a):
    x0, x1, out, sgn, k = a["x0"], a["x1"], a["out"], a["sgn"], a["k"]
    cx = (x0 + x1) / 2
    outward = "east" if sgn > 0 else "west"
    inward = "west" if sgn > 0 else "east"
    inner = x0 if sgn > 0 else x1
    ix0, ix1 = x0 + 0.44, x1 - 0.44
    t.flat_up(x0, x1, -54.56, 54.56, F, p[k + " floor"])
    t.flat_up(ix0, ix1, -4, 4, F + 0.01, p["aisle"])
    t.flat_up(ix0, ix1, -54.56, 54.56, 5.16, p["ceiling"], down=True, whole=True)
    wall = p[k + " wall in"]
    t.wall("south", -54.56, ix0, ix1, F, 5.16, wall, Y0=0)
    t.wall("north", 54.56, ix0, ix1, F, 5.16, wall, Y0=0)
    t.wall(inward, out - sgn * 0.44, -54.56, 54.56, F, 5.16, wall, [(0.0, 10.0, F, F + 4.4)], Y0=0)
    # the vestibule stands in the room as a box up to the ceiling: its doors' wall and its two sides, from in here
    vx = out - sgn * 2.8
    lo, hi = min(out - sgn * 0.44, vx - sgn * 0.11), max(out - sgn * 0.44, vx - sgn * 0.11)
    t.wall(inward, vx - sgn * 0.11, -5.0, 5.0, F, 5.16, p["vestibule"], [(0.0, 4.2, F, F + 3.2)], Y0=0)      # (the store's own 10 m picture, its doorway on the real one)
    for z in (-5.11, 5.0):
        t.face(inward, z, z + 0.11, F, 5.16, vx - sgn * 0.11, p["plaster"])
    t.face("north", lo, hi, F, 5.16, -5.11, p["plaster"])
    t.face("south", lo, hi, F, 5.16, 5.11, p["plaster"])
    jambs(t, p["steel"], "z", -5.0, 5.0, F + 4.6, min(inner, inner + sgn * 0.44), max(inner, inner + sgn * 0.44))
    for sz in (-1, 1):
        t.box((cx, F + 0.55, sz * 10.5), (8.2, 1.1, 2.4), p["oak"], per={"U": p["counter top"]})
        for dx in (-14.0, 0.0, 14.0):
            t.box((cx + dx, F + 0.68, sz * 18.0), (6.4, 1.36, 1.6), p[k + " rack"], per={"U": p["steel"]})
            t.box((cx + dx, F + 0.68, sz * 26.0), (6.4, 1.36, 1.6), p[k + " rack"], per={"U": p["dark wood"]})


def shops():
    """(number, x0, x1, the side: +1 south of the concourse)"""
    n = 0
    for wing in (-70.0, 22.0):
        for sgn in (1, -1):
            x = wing
            for w in WIDTHS:
                yield n, x, x + w, sgn
                x += w
                n += 1


def docks():
    for sgn in (1, -1):
        for cx in (-56.0, 56.0):
            yield cx, sgn


def middle(t, p, far):
    """The outside of the middle: walls, entrances, docks, roofs, skylights."""
    for sgn, way, back in ((1, "south", "north"), (-1, "north", "south")):
        z = sgn * 55.0
        segs = ((-70.0, -12.0), (12.0, 70.0)) if far else ((-70.0, -63.0), (-49.0, -12.0), (12.0, 49.0), (63.0, 70.0))
        for a0, a1 in segs:
            t.wall(way, z, a0, a1, 0, H, p["stucco"])
        hole = [] if far else [(0.0, 12.0, 0.0, 5.2)]
        t.wall(way, z, -12.0, 12.0, 0, 12.6, p["porch"], hole)
        za, zb = min(z, z - sgn * 2.8), max(z, z - sgn * 2.8)
        for ew, x in (() if far else (("east", 12.0), ("west", -12.0))):
            t.face(ew, za, zb, H - 0.2, 12.6, x, p["stucco"], ground=False)
        if far:
            t.face(way, -6.0, 6.0, 0.0, 5.2, z + sgn * 0.1, p["bronze"], whole=True)
            t.face(back, -12.0, 12.0, H - 0.2, 12.6, z - sgn * 2.8, p["stucco"], ground=False)
            t.flat_up(-12, 12, za, zb, 12.6, p["counter top"], whole=True)
            continue
        # two tall piers and a head between them; the entry's skylight runs in behind the head
        zh = z - sgn * 0.8
        for x0, x1, ew, x in ((-12.0, -6.0, "east", -6.0), (6.0, 12.0, "west", 6.0)):
            t.flat_up(x0, x1, za, zb, 12.6, p["counter top"], whole=True)
            t.face(back, x0, x1, H - 0.2, 12.6, z - sgn * 2.8, p["stucco"], ground=False)
            t.face(ew, min(zh, z - sgn * 2.8), max(zh, z - sgn * 2.8), H - 0.2, 12.6, x, p["stucco"], ground=False)
            t.face(ew, min(zh, z), max(zh, z), 12.4, 12.6, x, p["stucco"], ground=False)
        t.face(back, -6.0, 6.0, H - 0.2, 12.4, zh, p["stucco"], ground=False)
        t.flat_up(-6, 6, min(zh, z), max(zh, z), 12.4, p["counter top"], whole=True)
        t.face(back, -6.0, 6.0, 12.4, 12.6, z - sgn * 0.02, p["counter top"], whole=True, ground=False)
        t.flat_up(-6, 6, min(z - sgn * 2.6, zh), max(z - sgn * 2.6, zh), H - 0.12, p["roof"], whole=True)
        for a0, a1 in ((-70.0, -63.0), (-49.0, -12.0), (12.0, 49.0), (63.0, 70.0)):       # the long walls' tops stand a hand above the roof
            t.flat_up(a0, a1, min(z, z - sgn * 0.44), max(z, z - sgn * 0.44), H, p["counter top"], whole=True)
            t.face(back, a0, a1, H - 0.12, H, z - sgn * 0.44, p["counter top"], whole=True, ground=False)
        for cx in (-56.0, 56.0):
            t.wall(way, z, cx - 7, cx + 7, 0, H, p["dock" if sgn > 0 else "dock north"], [(cx - 2.2, 4.6, 0.0, F + 4.2)])
            bay = cx - 2.2              # (the west half on both sides, as the solid is)
            jambs(t, p["steel"], "x", bay - 2.3, bay + 2.3, F + 4.2, min(z, z - sgn * 0.44), max(z, z - sgn * 0.44))
            for s in (-1, 1):
                t.box((bay + s * 2.58, F + 0.52, z + sgn * 0.14), (0.20, 1.04, 0.20), p["yellow"], sides=("S" if sgn > 0 else "N") + "EW")
        # the porch: its sides, its lid, the doors' wall
        t.face("east", za, zb, F, 5.2, -6.0, p["plaster"])
        t.face("west", za, zb, F, 5.2, 6.0, p["plaster"])
        t.flat_up(-6, 6, za, zb, 5.2, p["steel"], down=True, whole=True)
        vz = z - sgn * 2.6
        t.flat_up(-6, 6, min(z, z - sgn * 2.7), max(z, z - sgn * 2.7), F, p["court floor"], whole=True)
        t.wall(way, vz + sgn * 0.11, -6.0, 6.0, F, 5.2, p["bronze"], [(0.0, 4.8, F, F + 3.2)], Y0=0)
        jambs(t, p["steel"], "x", -2.4, 2.4, F + 3.2, vz - 0.11, vz + 0.11)
        for s in (-1, 1):
            both(t, s * 2.30, min(vz - sgn * 1.06, vz - sgn * 0.06), max(vz - sgn * 1.06, vz - sgn * 0.06), F, F + 3.12, p["door leaf"])
    if far:
        t.flat_up(-70, 70, -55, 55, H - 0.12, p["roof"])
    else:
        t.flat_up(-70, 70, -52.4, 52.4, H - 0.12, p["roof"])
        for x0, x1 in ((-70.0, -12.0), (12.0, 70.0)):
            t.flat_up(x0, x1, -55, -52.4, H - 0.12, p["roof"], whole=True)
            t.flat_up(x0, x1, 52.4, 55, H - 0.12, p["roof"], whole=True)
    # skylights: stepped boxes, as today
    for x0, x1 in ((-70.0, -22.0), (22.0, 70.0)):
        for y, h, d in (((1.6, 3.2, 10.4),) if far else ((0.65, 1.3, 15.6), (1.85, 1.1, 10.4), (2.80, 0.8, 5.2))):
            t.box(((x0 + x1) / 2, H + y, 0), (x1 - x0, h, d), p["glass roof"], sides="SNU" if far else "SNU" + ("E" if x0 < 0 else "W"))
        if not far:
            t.box(((x0 + x1) / 2, H + 3.28, 0), (x1 - x0 + 0.2, 0.2, 0.6), p["steel"], sides="SNU" + ("E" if x0 < 0 else "W"))
    for sz in (-1, 1):
        for y, h, w in (((1.0, 2.0, 9.6),) if far else ((0.65, 1.3, 12.0), (1.60, 0.8, 7.2))):
            t.box((0, H + y, sz * 37.0), (w, h, 33.6), p["glass roof"], sides="EWU" if far else "EWU" + ("S" if sz > 0 else "N"))
        if not far:
            t.box((0, H + 2.08, sz * 37.0), (0.5, 0.2, 33.6), p["steel"], sides="EWU" + ("S" if sz > 0 else "N"))
    lantern = ((0.90, 1.8, 44, 40, "steel"), (2.55, 1.5, 36, 32, "glass roof"), (4.05, 1.5, 24, 20, "glass roof"), (5.25, 0.9, 12, 10, "glass roof"), (5.78, 0.18, 12.4, 10.4, "red seat"))
    for y, h, w, d, r in (((0.90, 1.8, 44, 40, "steel"), (3.9, 4.2, 26, 22, "glass roof")) if far else lantern):
        t.box((0, H + y, 0), (w, h, d), p[r])
    if not far:
        for sx in (-46.0, 46.0):
            for sz in (-32.0, 32.0):
                t.box((sx, H + 0.75, sz), (10.0, 1.5, 7.0), p["plant room"])


def docks_inside(t, p):
    for cx, sgn in docks():
        z, back = sgn * 55.0, sgn * 44.19
        za, zb = min(z - sgn * 0.44, back), max(z - sgn * 0.44, back)
        t.flat_up(cx - 6.82, cx + 6.82, min(z, back), max(z, back), F, p["roof"])
        way, rev = ("south", "north") if sgn > 0 else ("north", "south")
        t.face("east", za, zb, F, 4.6, cx - 6.82, p["concrete"])
        t.face("west", za, zb, F, 4.6, cx + 6.82, p["concrete"])
        t.face(way, cx - 6.82, cx + 6.82, F, 4.6, back, p["concrete"])
        t.wall(rev, z - sgn * 0.44, cx - 6.82, cx + 6.82, F, 4.6, p["concrete"], [(cx - 2.2, 4.6, F, F + 4.2)])
        t.flat_up(cx - 6.82, cx + 6.82, za, zb, 4.6, p["steel"], down=True, whole=True)
        plat = cx + 4.2
        pz = back + sgn * 3.0
        t.box((plat, F + 0.55, pz), (4.6, 1.1, 5.6), p["concrete"], per={"U": p["counter top"]})


def inside(t, p):
    # ---- floors and ceilings
    for x0, x1 in ((-70.0, -22.0), (22.0, 70.0)):
        t.flat_up(x0, x1, -8, 8, F + 0.01, p["aisle"])
        t.flat_up(x0, x1, -7.8, 7.8, H, p["glazed"], down=True, whole=True)
        for way, z in (("south", -8.0), ("north", 8.0)):
            t.wall(way, z, x0, x1, 4.6, H, p["gallery"])
    t.flat_up(-22, 22, -23.9, 23.9, F + 0.012, p["court floor"], whole=True)
    t.flat_up(-22, 22, -20, 20, H, p["glazed"], down=True, whole=True)
    for sz in (-1, 1):
        z0, z1 = (20.0, 52.29) if sz > 0 else (-52.29, -20.0)
        t.flat_up(-6, 6, z0 if sz < 0 else 23.9, z1 if sz > 0 else -23.9, F + 0.012, p["court floor"], whole=True)
        t.flat_up(-6, 6, z0, z1, H, p["glazed"], down=True, whole=True)
        za, zb = (20.0, 54.56) if sz > 0 else (-54.56, -20.0)
        t.wall("east", -6.0, za, zb, F, H, p["plaster"], Y0=0)
        t.wall("west", 6.0, za, zb, F, H, p["plaster"], Y0=0)
        vz = sz * 52.4
        way = "north" if sz > 0 else "south"
        t.wall(way, vz - sz * 0.11, -6.0, 6.0, F, 5.2, p["bronze"], [(0.0, 4.8, F, F + 3.2)], Y0=0)
        t.face(way, -6.0, 6.0, 5.2, H, vz - sz * 0.11, p["plaster"], Y0=0)
    # ---- the concourse ends and the court's sides
    for x, way in ((-70.0, "east"), (70.0, "west")):
        t.wall(way, x, -8.0, 8.0, F, H, p["gate"], [(0.0, 10.0, F, F + 4.6)], Y0=0)
    for x, way in ((-22.0, "east"), (22.0, "west")):
        for za, zb in ((-20.0, -8.0), (8.0, 20.0)):
            t.wall(way, x, za, zb, F, H, p["plaster"], Y0=0)
    for sx in (-1, 1):
        x0, x1 = (6.0, 22.0) if sx > 0 else (-22.0, -6.0)
        for sz, way in ((1, "north"), (-1, "south")):
            t.face(way, x0, x1, 4.6, H, sz * 20.0, p["gallery"], Y0=4.6, ground=False)
            t.flat_up(x0, x1, min(sz * 20.0, sz * 23.9), max(sz * 20.0, sz * 23.9), 4.6, p["counter top"], down=True, whole=True)
            t.face(way, x0, x1, F, 4.6, sz * 23.9, p["court low"], whole=True)
            za, zb = min(sz * 20.0, sz * 23.9), max(sz * 20.0, sz * 23.9)               # the two ends of the kitchens' recess
            x = 6.0 if sx > 0 else -6.12
            t.face(way, x, x + 0.12, F, 4.6, sz * 20.0, p["plaster"], whole=True)
            t.face("east", za, zb, F, 4.6, x0 + (0.12 if sx > 0 else 0), p["plaster"])
            t.face("west", za, zb, F, 4.6, x1 - (0.12 if sx < 0 else 0), p["plaster"])
    # ---- the shops
    for n, x0, x1, sgn in shops():
        i, w, cx = n % 5, x1 - x0, (x0 + x1) / 2
        front, into = ("north", "south") if sgn > 0 else ("south", "north")
        door = [(cx, 3.2, F, F + 2.8)]
        t.wall(front, sgn * 8.0, x0, x1, F, 4.6, p["shop%d" % i], door, Y0=0)
        za, zb = sgn * 8.28, sgn * 25.72
        lo, hi = min(za, zb), max(za, zb)
        a, b = x0 + 0.12, x1 - 0.12
        for x, way in ((cx - 1.6, "east"), (cx + 1.6, "west")):          # the doorway's sides and its head
            t.face(way, min(sgn * 8.0, za), max(sgn * 8.0, za), F, F + 2.8, x, p["dark wood"], whole=True)
        t.flat_up(cx - 1.6, cx + 1.6, min(sgn * 8.0, za), max(sgn * 8.0, za), F + 2.8, p["dark wood"], down=True, whole=True)
        if i == 0:                                            # one back wall and one front wall for a row of five
            end = x0 + 47.88
            t.face(front, a, end, F, 4.6, zb, p["shop wall"], Y0=0)
            mids = [x0 + sum(WIDTHS[:j]) + WIDTHS[j] / 2 for j in range(5)]
            edges = [a] + [v for m in mids for v in (m - 1.6, m + 1.6)] + [end]
            for u0, u1 in zip(edges[::2], edges[1::2]):
                t.face(into, u0, u1, F, F + 2.8, za, p["shop wall"], Y0=0)
            t.face(into, a, end, F + 2.8, 4.6, za, p["shop wall"], Y0=0)
        t.face("east", lo, hi, F, 4.6, a, p["shop wall"], whole=True)
        t.face("west", lo, hi, F, 4.6, b, p["shop wall"], whole=True)
        if i == 0:                                            # one floor and one lid for a row of five
            t.flat_up(x0 + 0.12, x0 + 47.88, min(sgn * 8.0, zb), max(sgn * 8.0, zb), F + 0.02, p["shop floor"], whole=True)
            t.flat_up(x0 + 0.12, x0 + 47.88, lo, hi, 4.6, p["shop ceiling"], down=True, whole=True)
        zm, zc = sgn * 17.0, sgn * 22.8
        t.box((cx, F + 0.53, zc), (3.46, 1.06, 0.9), p["counter"], per={"E": p["dark wood"], "W": p["dark wood"], "U": p["counter top"]})
        for x, side in ((x0 + 0.55, "E"), (x1 - 0.55, "W")):
            t.box((x, F + 1.05, zm), (0.65, 2.1, 10.5), p["dark wood"], sides="SN" + side, per={side: p["shelves"]})
        if w >= 10.0:
            t.box((cx, F + 0.45, sgn * 15.8), (2.2, 0.9, 1.4), p["table%d" % i], per={"U": p["counter top"]})
    # ---- food stalls
    n = 0
    for sgn, z in ((1, 20.0), (-1, -20.0)):
        way = "north" if sgn > 0 else "south"
        for x in (-18.5, -13.5, 13.5, 18.5):
            i = n % 5
            n += 1
            front = "N" if sgn > 0 else "S"
            colour = p["table%d" % i]
            t.box((x, F + 0.55, z + sgn * 0.45), (4.4, 1.1, 0.9), colour, per={"U": p["counter top"]})
            t.box((x, F + 3.45, z + sgn * 0.20), (4.8, 1.3, 0.35), colour, sides="SNEWD", per={front: p["menu%d" % i]})
            face = z + sgn * 3.27
            t.face(way, x - 2.4, x + 2.4, F + 0.5, F + 4.6, face, p["kitchen"], whole=True)
    # ---- tables, planter, benches
    for qx in (-15.0, -9.5, 9.5, 15.0):
        for qz in (-13.5, -8.0, 8.0, 13.5):
            if abs(qx) == 9.5 and abs(qz) == 8.0:
                continue
            t.flat_up(qx - 0.575, qx + 0.575, qz - 0.575, qz + 0.575, F + 0.81, p["oak"], whole=True)
            for way in ("south", "north"):
                t.face(way, qx - 0.08, qx + 0.08, F, F + 0.8, qz, p["steel"], whole=True)
            for dx, dz in ((-0.78, 0.0), (0.78, 0.0), (0.0, -0.78), (0.0, 0.78)):
                x, z = qx + dx, qz + dz
                t.flat_up(x - 0.21, x + 0.21, z - 0.21, z + 0.21, F + 0.48, p["red seat"], whole=True)
                if dx:
                    both(t, x, z - 0.15, z + 0.15, F, F + 0.48, p["steel"])
                else:
                    for way in ("south", "north"):
                        t.face(way, x - 0.15, x + 0.15, F, F + 0.48, z, p["steel"], whole=True)
    t.box((0, F + 0.43, 0), (5.5, 0.86, 5.5), p["brick"], per={"U": p["counter top"]})
    t.box((0, F + 1.28, 0), (3.8, 0.86, 3.8), p["leaves"])
    for bx in (-56.0, -38.0, 38.0, 56.0):
        for sz in (-1, 1):
            t.box((bx, F + 0.28, sz * 5.2), (3.2, 0.56, 0.7), p["oak"])


def model(t, p, st, far):
    for a in ANCHORS:
        anchor(t, p, a, far)
    middle(t, p, far)
    if far:
        return
    t.inside()
    for a in ANCHORS:
        anchor_inside(t, p, a)
    docks_inside(t, p)
    inside(t, p)


ot.build(__file__, "oxgate_mall", {"": {"seed": 43}}, paint, model,
         "Oxgate Regional Enclosed Mall, painted: both department stores, twenty shops, the food court, the entry galleries and the lorry docks.")
