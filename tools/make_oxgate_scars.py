#!/usr/bin/env python3
"""The repairs and wear on Oxgate's Main Street, painted on its asphalt (walaby, 2026-12-22: "I like in some of the street
shots that the asphalt is two colors with like square cut outs, makes it look like the street was repaired for some reason.
like a scar on a leg has a story").

    python tools/make_oxgate_scars.py            paints the sheet, places the scars and checks them: OXGATE_SCARS: PASS or FAIL
    --break=line | why | twin | over             made faults, each must FAIL (nothing is written)

Writes mods/base/ways/oxgate_scars.png, one sheet of see-through pictures for the whole town (80 dots a metre), and
mods/base/ways/oxgate_scars.json: each scar's picture, place, size, turn and why it is there. core/ways.gd lays a square's
scars on its road as one draw. A scar with no reason is refused. None lies over the yellow line, a parking mark or a crossing.
"""
import json
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
ARGS, sys.argv = sys.argv, sys.argv[:1]
import make_oxgate_main as M              # noqa: E402

OUT = os.path.join(HERE, "..", "mods", "base", "ways")
MAIN = 7950.0
DOTS, SIDE, PAD, FINE = 80, 1024, 8, 3          # dots a metre; the sheet's side; clear dots round each picture; painted this many times bigger, then made small
# picture: (metres along, metres across)
PICTURES = {"trench_long": (8.0, 1.0), "trench_long_b": (8.0, 1.0), "trench": (5.0, .8), "manhole": (1.6, 1.6), "pothole": (1.2, 1.0), "patch": (3.2, 2.4), "patch_old": (2.8, 2.2), "crazed": (3.2, 2.2),
            "sealed": (5.0, 2.8), "sealed_b": (4.6, 2.4), "brakes": (9.0, 2.2), "oil": (1.8, 1.2), "damp": (4.0, 1.2)}
SOFT = {"brakes", "oil", "damp"}                 # big soft marks: they may lie under another scar
NEW, OLD, SEAL, DARK = (35, 35, 38), (94, 94, 94), (19, 19, 21), (24, 23, 23)
LINE_CLEAR, EDGE, END = .55, 6.95, 38.4          # how near the road's middle, its kerb and the block's crossings a hard scar may come
LIGHTS = {-6450.0, -7150.0, -7450.0, -7650.0, -7850.0, -8050.0}                  # the streets that have traffic lights (region.json, "also")


# ---- the sheet ----
def ragged(rnd, w, h, by, inset):
    """A saw cut's outline (dots): straight sides, never quite true."""
    pts = []
    for (x0, y0), (x1, y1) in (((inset, inset), (w - inset, inset)), ((w - inset, inset), (w - inset, h - inset)), ((w - inset, h - inset), (inset, h - inset)), ((inset, h - inset), (inset, inset))):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / (1.1 * DOTS * FINE)))
        for i in range(n):
            t = i / n
            pts.append((x0 + (x1 - x0) * t + rnd.uniform(-by, by), y0 + (y1 - y0) * t + rnd.uniform(-by, by)))
    return pts


def crack(rnd, a, b, sway, steps):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        k = sway * math.sin(math.pi * t) if 0 < i < steps else 0
        pts.append((a[0] + (b[0] - a[0]) * t + rnd.uniform(-k, k), a[1] + (b[1] - a[1]) * t + rnd.uniform(-k, k)))
    return pts


def paint(name):
    """One picture, FINE times too big: RGBA."""
    rnd = random.Random("oxgate " + name)
    u = DOTS * FINE
    w, h = (int(v * u) for v in PICTURES[name])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if name.startswith("trench") or name in ("patch", "patch_old"):
        body = OLD if name == "patch_old" else NEW
        edge = ragged(rnd, w, h, .02 * u, .09 * u)
        d.polygon(edge, fill=body + (255,))
        if name.startswith("trench"):                # filled a length at a time, no two loads quite the same colour
            x = 0.0
            while x < w:
                run = rnd.uniform(1.3, 2.6) * u
                k = rnd.randint(-5, 6)
                band = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                ImageDraw.Draw(band).polygon([(x, 0), (x + run, 0), (x + run + .1 * u, h), (x + .1 * u, h)], fill=tuple(c + k for c in body) + (255,))
                band.putalpha(ImageChops.multiply(band.getchannel("A"), im.getchannel("A")))
                im.alpha_composite(band)
                x += run
            d = ImageDraw.Draw(im)
        else:
            t = rnd.uniform(.4, .6) * w              # two passes of the roller
            d.line([(t, .12 * u), (t + .06 * u, h - .12 * u)], fill=tuple(c + (-7 if name == "patch_old" else 7) for c in body) + (255,), width=int(.05 * u))
        d.line(edge + edge[:1], fill=SEAL + (255,), width=int(.06 * u), joint="curve")
        for x, y, dx, dy in ((.09, .09, -1, 0), (.09, .09, 0, -1)) if name != "trench_long_b" else ():
            d.line([(x * u, y * u), ((x + dx * .08) * u, (y + dy * .08) * u)], fill=SEAL + (255,), width=int(.03 * u))      # the saw ran past the corner
        if name == "patch_old":                      # and it has cracked since
            d.line(crack(rnd, (.2 * w, .1 * h), (.55 * w, .9 * h), .12 * u, 7), fill=DARK + (230,), width=int(.03 * u))
    elif name == "manhole":
        d.polygon(ragged(rnd, w, h, .02 * u, .06 * u), fill=NEW + (255,))
        c, r = (w / 2, h / 2), .38 * u
        d.ellipse([c[0] - r - .05 * u, c[1] - r - .05 * u, c[0] + r + .05 * u, c[1] + r + .05 * u], fill=SEAL + (255,))
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(88, 84, 80, 255))
        d.ellipse([c[0] - r * .72, c[1] - r * .72, c[0] + r * .72, c[1] + r * .72], outline=(62, 59, 57, 255), width=int(.04 * u))
        for i in range(8):                           # a solid lid, its grip cast in: people's drains run under it, not the rain's
            x, y = c[0] + math.cos(i * math.tau / 8) * r * .4, c[1] + math.sin(i * math.tau / 8) * r * .4
            d.rectangle([x - .035 * u, y - .035 * u, x + .035 * u, y + .035 * u], fill=(62, 59, 57, 255))
    elif name == "pothole":
        pts = [(w / 2 + math.cos(a) * w * .43 * rnd.uniform(.78, 1.05), h / 2 + math.sin(a) * h * .43 * rnd.uniform(.78, 1.05)) for a in (i * math.tau / 11 for i in range(11))]
        d.polygon(pts, fill=NEW + (255,))
        d.line(pts + pts[:1], fill=SEAL + (255,), width=int(.05 * u), joint="curve")
    elif name == "crazed":                           # the crust has let go of what is under it: a net of cracks
        across, down = 7, 5
        at = {(i, j): ((.07 + .86 * (i + rnd.uniform(-.28, .28) * (0 < i < across - 1)) / (across - 1)) * w, (.08 + .84 * (j + rnd.uniform(-.28, .28) * (0 < j < down - 1)) / (down - 1)) * h) for i in range(across) for j in range(down)}
        for (i, j), a in at.items():
            for b in ((i + 1, j), (i, j + 1)):
                rim = i in (0, across - 1) or j in (0, down - 1) or b[0] == across - 1 or b[1] == down - 1
                if b in at and rnd.random() > (.62 if rim else .1):      # (whole in the middle, letting go towards its rim)
                    d.line(crack(rnd, a, at[b], .04 * u, 3), fill=DARK + (235,), width=int(rnd.uniform(.02, .045) * u))
    elif name.startswith("sealed"):                  # tar run along the winter's cracks
        a, b = (.03 * w, rnd.uniform(.3, .7) * h), (.97 * w, rnd.uniform(.3, .7) * h)
        main = crack(rnd, a, b, .3 * u, 9)
        lines = [main] + [crack(rnd, main[i], (main[i][0] + rnd.uniform(-.6, .9) * u, (.05 if k % 2 else .95) * h), .12 * u, 4) for k, i in enumerate((2, 4, 7) if name == "sealed" else (3, 6))]
        for ln in lines:
            d.line(ln, fill=SEAL + (255,), width=int(.085 * u), joint="curve")
            for p in (ln[0], ln[-1]):
                r = .04 * u
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=SEAL + (255,))
    else:                                            # the soft ones
        a = Image.new("L", (w, h), 0)
        q = ImageDraw.Draw(a)
        if name == "brakes":                         # two wheels' tracks, darker towards the line they stop at
            for y in (.16, .84):
                for i in range(24):
                    q.rectangle([w * (.04 + .92 * i / 24), h * y - .15 * u, w * (.04 + .92 * (i + 1) / 24), h * y + .15 * u], fill=int(20 + 105 * (i / 23) ** 1.4))
        elif name == "oil":
            for _ in range(7):
                x, y, r = rnd.uniform(.25, .75) * w, rnd.uniform(.3, .7) * h, rnd.uniform(.08, .26) * u
                q.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(110, 185))
        else:
            q.ellipse([.08 * w, .15 * h, .92 * w, .85 * h], fill=95)
            q.ellipse([.3 * w, .3 * h, .8 * w, .8 * h], fill=130)
        im = Image.new("RGBA", (w, h), DARK + (255,))
        im.putalpha(a.filter(ImageFilter.GaussianBlur(.07 * u)))
    return im


def sheet():
    """(the sheet, picture -> [u0, v0, u1, v1])"""
    out, rect = Image.new("RGBA", (SIDE, SIDE), SEAL + (0,)), {}
    x = y = PAD
    row = 0
    for name, (l, w) in sorted(PICTURES.items(), key=lambda e: (-e[1][1], -e[1][0])):
        wide, high = int(l * DOTS), int(w * DOTS)
        if x + wide + PAD > SIDE:
            x, y, row = PAD, y + row + PAD * 2, 0
        assert y + high + PAD <= SIDE, "the sheet is full at " + name
        im = paint(name).resize((wide, high), Image.LANCZOS)
        r, g, b, a = im.split()                      # (its colour carried out past its edge, so a small copy has no dark or pale rim)
        solid = Image.new("RGB", im.size, NEW)
        solid.paste(im.convert("RGB"), mask=a.point(lambda v: 255 if v > 8 else 0))
        im = Image.merge("RGBA", solid.split() + (a,))
        out.paste(im, (x, y))
        rect[name] = [round(v / SIDE, 5) for v in (x, y, x + wide, y + high)]
        x += wide + PAD * 2
        row = max(row, high)
    return out, rect


# ---- where they lie ----
WATER_ST, PULL = -8050, 3.4                        # Water Street's corner is longer than the rest: soft marks keep this much further off


def place():
    """Every scar: {picture, at [x, z], size [along, across], turn (degrees), flip, why}."""
    out = []

    def add(mid, pic, x, o, why, turn=0.0, grow=1.0, size=None, flip=False):
        l, w = size or PICTURES[pic]
        out.append({"picture": pic, "at": [round(mid + x, 2), round(MAIN + o, 2)], "size": [round(l * grow, 2), round(w * grow, 2)], "turn": round(turn, 1), "flip": flip, "why": why, "_mid": mid})

    for n, block in sorted(M.BLOCKS.items()):
        mid, rnd = float(block["MID"]), random.Random("scars of block %d" % n)
        marks = M.kerb_marks(block["MID"])          # (from the middle of the block)
        square = {s: M.square("oxgate_main_%d%s" % (n, s)) for s in "ns"}
        way = {"n": -1.0, "s": 1.0}

        def between(s, x, half):
            """The nearest x to this one where a cut this wide passes between two parking marks."""
            for step in range(0, 60):
                for g in (x + step * .1, x - step * .1):
                    if abs(g) + half < END and all(abs(g - m) > half + .15 for m in marks[s]):
                        return g
            return None

        # Soft marks first, where wheels and water leave them.
        for end, s in ((-1.0, "n"), (1.0, "s")):     # you drive west on the north side, east on the south
            if mid + end * 50.0 in LIGHTS:
                add(mid, "brakes", end * (END - 4.7 - rnd.uniform(0, 1.2) - (PULL if mid + end * 50 == WATER_ST else 0)), way[s] * 1.95, "everyone brakes here for the light", turn=0.0 if end > 0 else 180.0, grow=rnd.uniform(.92, 1.0))
        for s in "ns":
            bays = [(a + b) / 2 for a, b in zip(marks[s], marks[s][1:])]
            for x in rnd.sample(bays, min(len(bays), rnd.randint(1, 3))):
                add(mid, "oil", x + rnd.uniform(-1.4, 1.4), way[s] * rnd.uniform(5.1, 5.6), "somebody's engine drips where they park", turn=rnd.uniform(-20, 20), grow=rnd.uniform(.7, 1.1), flip=rnd.random() < .5)
        if n % 3 != 1:
            s = "ns"[n % 2]
            end = rnd.choice((-1, 1))
            add(mid, "damp", end * (35.6 - (PULL if mid + end * 50 == WATER_ST else 0)), way[s] * 6.25, "rain runs to the foot of the ramp and stands", grow=rnd.uniform(.85, 1.1))

        # Water: a pipe burst between the main and the hydrant.
        for s in "ns":
            for what, x, z, _ in square[s]["things"]:
                if what == "base:hydrant" and n in (2, 5, 9, 12, 15):
                    g = between(s, x + rnd.uniform(.4, 1.4), .45)
                    if g is not None:
                        add(mid, "trench", g, way[s] * 4.35, "the pipe to this hydrant froze and burst", turn=90.0, size=(5.0, .8), flip=s == "n")
        # Gas: one long main, laid down the south lane of three blocks and tied in at the end.
        if n in (3, 4, 5):
            x, last = (-37.4, 37.4) if n < 5 else (4.0, 37.4)
            k = 0
            while x < last - 3.0:
                run = min(rnd.uniform(7.4, 8.6), last - x)
                add(mid, "trench_long" if k % 2 else "trench_long_b", x + run / 2, 3.55, "the new gas main, blocks 3 to 5", size=(round(run + .12, 2), 1.0), flip=k % 3 == 0)
                x, k = x + run, k + 1
            if n == 5:
                add(mid, "patch", 1.9, 3.3, "where the new gas main joins the old one", size=(4.2, 2.9))
        # Sewer: a trade that blocks its own drain, dug from its door to the manhole.
        trades = {2: "Donut Robot", 7: "Suds", 8: "Ramen", 11: "Courthouse Cafe", 13: "Tamales", 14: "Market Laundry"}
        for s in "ns":
            for f in square[s]["shops"]:
                if n in trades and f["name"] == trades[n]:
                    g = between(s, (f["x0"] + f["x1"]) / 2, .5)
                    if g is not None:
                        add(mid, "manhole", g, way[s] * 1.7, "the sewer %s blocked" % f["name"], turn=rnd.choice((0, 90)))
                        add(mid, "trench", g, way[s] * 4.72, "dug from %s to the sewer" % f["name"], turn=90.0, size=(4.4, .95), flip=s == "s")
        # A bus stands here all day.
        for s in "ns":
            if any(m[0] == "BusStop" for m in square[s]["models"]) and n in (1, 9, 13):
                x = [m[2] for m in square[s]["models"] if m[0] == "BusStop"][0]
                g = between(s, x, 1.9)
                if g is not None:
                    add(mid, "patch_old" if rnd.random() < .5 else "crazed", g, way[s] * 5.2, "the buses stand here and the road gives", grow=rnd.uniform(1.0, 1.15), flip=s == "n")
        # Winter: water in, ice, and a man with a tar pot in spring.
        for k in range((2, 1, 3, 0, 1, 2, 1, 3, 1, 2, 0, 2, 1, 1, 3)[n - 1]):
            pic = ("sealed", "sealed_b", "pothole", "patch_old", "crazed", "patch")[(n * 5 + k * 2) % 6]
            why = {"sealed": "a winter's cracks, tarred in spring", "sealed_b": "a winter's cracks, tarred in spring", "pothole": "a pothole, filled in a hurry", "patch_old": "an old repair, cracked again",
                   "crazed": "frost got under it", "patch": "three potholes became one, so they cut it square"}[pic]
            for _ in range(80):
                s, grow = rnd.choice("ns"), rnd.uniform(.85, 1.15)
                l, w = (v * grow for v in PICTURES[pic])
                turn = rnd.uniform(-9, 9) if pic.startswith("sealed") else rnd.uniform(-2, 2)
                o = way[s] * rnd.uniform(LINE_CLEAR + w * .62 + .1, 4.35 - w * .6)
                one = {"picture": pic, "at": [mid + rnd.uniform(-33, 33), MAIN + o], "size": [l, w], "turn": turn}
                if abs(o) >= LINE_CLEAR + w * .5 + .1 and all(not over(one, b) for b in out if b["_mid"] == mid and b["picture"] not in SOFT) and all(math.dist(one["at"], b["at"]) > 9 for b in out if b["_mid"] == mid and b["picture"] not in SOFT):
                    add(mid, pic, one["at"][0] - mid, o, why, turn, grow, flip=rnd.random() < .5)
                    break
    if BREAK == "line":
        out[0]["at"][1] = MAIN + .3
        out[0]["picture"] = "patch"
    if BREAK == "why":
        out[3]["why"] = ""
    if BREAK == "twin":
        out.append(dict(next(e for e in out if e["picture"].startswith("sealed")), at=[out[-1]["at"][0] - 20.0, out[-1]["at"][1]]))
    if BREAK == "over":
        out.append(dict(next(e for e in out if e["picture"] == "manhole"), flip=True))
    return out


def corners(e):
    t = math.radians(e["turn"])
    c, s = math.cos(t), math.sin(t)
    l, w = e["size"][0] / 2, e["size"][1] / 2
    return [(e["at"][0] + a * c - b * s, e["at"][1] + a * s + b * c) for a, b in ((-l, -w), (l, -w), (l, w), (-l, w))]


def over(a, b):
    """Do two scars overlap by more than a hand's width? (separating axes)"""
    A, B = corners(a), corners(b)
    for P in (A, B):
        for i in range(2):
            ax = (P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])
            k = math.hypot(*ax)
            pa = [(p[0] * ax[0] + p[1] * ax[1]) / k for p in A]
            pb = [(p[0] * ax[0] + p[1] * ax[1]) / k for p in B]
            if max(pa) < min(pb) + .16 or max(pb) < min(pa) + .16:
                return False
    return True


def check(scars):
    bad = []
    mids = {float(b["MID"]): {s: [b["MID"] + x for x in xs] for s, xs in M.kerb_marks(b["MID"]).items()} for b in M.BLOCKS.values()}
    for i, e in enumerate(scars):
        name = "%s at %.0f, %.1f" % (e["picture"], e["at"][0], e["at"][1] - MAIN)
        pts = corners(e)
        off = [p[1] - MAIN for p in pts]
        if not e["why"].strip():
            bad.append(name + ": no reason for it")
        if min(off) < LINE_CLEAR and max(off) > -LINE_CLEAR:
            bad.append(name + ": over the yellow line")
        if max(map(abs, off)) > EDGE + .05:
            bad.append(name + ": up the kerb")
        if max(abs(p[0] - e["_mid"]) for p in pts) > END:
            bad.append(name + ": over a crossing")
        side = "s" if e["at"][1] > MAIN else "n"
        if e["picture"] not in SOFT and max(map(abs, off)) > 4.5:
            for x in mids[e["_mid"]][side]:
                if min(p[0] for p in pts) < x + .06 and max(p[0] for p in pts) > x - .06:
                    bad.append(name + ": over a parking mark at %.1f" % x)
        for f in scars[:i]:
            if f["picture"] == e["picture"] and f["size"] == e["size"] and f["turn"] == e["turn"] and f["flip"] == e["flip"] and not e["picture"].startswith(("trench", "manhole")) and e["picture"] not in SOFT:
                bad.append(name + ": the twin of the one at %.0f" % f["at"][0])
            if not {e["picture"], f["picture"]} & SOFT and e["_mid"] == f["_mid"] and over(e, f):
                bad.append(name + ": over the %s at %.0f" % (f["picture"], f["at"][0]))
    per = {}
    for e in scars:
        per.setdefault(e["_mid"], []).append(e["picture"])
    sets = [tuple(sorted(p for p in v if p not in SOFT)) for v in per.values()]
    if len(per) != len(M.BLOCKS):
        bad.append("%d of %d blocks have any" % (len(per), len(M.BLOCKS)))
    if any(sets.count(s) > 2 for s in sets if s):
        bad.append("three blocks have the same repairs")
    return bad, per


if __name__ == "__main__":
    scars = place()
    bad, per = check(scars)
    for n, b in sorted(M.BLOCKS.items()):
        print("  block %2d: %s" % (n, ", ".join(per.get(float(b["MID"]), []))))
    for b in bad:
        print("  WRONG " + b)
    if not bad and not BREAK:
        im, rect = sheet()
        im.save(os.path.join(OUT, "oxgate_scars.png"), optimize=True)
        rows = ",\n".join("  " + json.dumps({k: v for k, v in e.items() if k[0] != "_" and not (k == "flip" and not v)}) for e in scars)
        with open(os.path.join(OUT, "oxgate_scars.json"), "w", encoding="utf8", newline="\n") as f:
            f.write('{\n"_about": "The repairs and wear on Oxgate\'s Main Street, written by tools/make_oxgate_scars.py: change that and run it. core/ways.gd says what each number is.",\n"_scars": {\n "sheet": "oxgate_scars.png",\n "pictures": %s,\n "scars": [\n%s\n ]}\n}\n' % (json.dumps(rect), rows))
        print("  %d scars, the sheet %d KB" % (len(scars), os.path.getsize(os.path.join(OUT, "oxgate_scars.png")) // 1024))
    print("OXGATE_SCARS: " + ("FAIL (%d)" % len(bad) if bad else "PASS"))
    sys.exit(1 if bad else 0)
