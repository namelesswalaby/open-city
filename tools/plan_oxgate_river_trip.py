#!/usr/bin/env python3
"""The same boat trip on three rivers: Lowside to the water by downtown Oxgate (New Crucible rows 386, 389, 390: "show the
continuous trip and blocked trip side by side"). Item 777's Wend and second channel, at the sea's level in a gorge, held
up behind four weirs, or held up at the ends of four sloped rapids. Numbers and a drawing: nothing in the game reads it.

    python tools/plan_oxgate_river_trip.py            the numbers and the checks (PLAN_TRIP: PASS or FAIL)
    python tools/plan_oxgate_river_trip.py --draw     and art/map/oxgate_river_trip.png
    --break=weirs | steep | high | early              made faults, each must FAIL

Heights over the sea. The banks are today's land (tools/plan_oxgate_ground.py), read 20, 60 and 110 m beyond each water's
edge, every 10 m of the way.
"""
import json
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_ground as G              # noqa: E402

BREAK = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--break=")), "")
BOAT = json.load(open(os.path.join(ROOT, "mods", "base", "vehicles", "motorboat.json"), encoding="utf-8"))
TOP = next(v["top_speed"] for v in [BOAT] + [x for x in BOAT.values() if isinstance(x, dict)] if "top_speed" in v)
CLIMBED = 2.32 / 48.0                       # the slope a motorboat has driven up in the game, at the mill (DEVLOG, Windows 416)
SLOPE = 1 / 12.0 if BREAK == "steep" else 1 / 25.0
SPARE = 2.0                                 # the least a bank may stand over the water beside it
# The foot of each rise and the level above it: row 386's, the middle two moved about 100 m toward Oxgate (Codex, row 389).
RISES = [((-1669, 2170), 5.0), ((-3020, 3644), 10.0), ((-4544, 5363), 16.0), ((-5115, 6058), 24.0 if BREAK == "high" else 22.0)]
if BREAK == "early":
    RISES[2] = ((-4031, 4750), 16.0)

land = G.Ground()
WEND, W_WEND = G.LINES[0][1], G.LINES[0][2]
CHAN, W_CHAN = G.LINES[1][1], G.LINES[1][2]
FORK = min(range(len(WEND)), key=lambda n: math.dist(WEND[n], CHAN[0]))
MAIN = min(range(len(CHAN)), key=lambda n: math.dist(CHAN[n], (-8200, 7950)))
FEET = [(min(range(len(WEND)), key=lambda n: math.dist(WEND[n], at)) * 10, level) for at, level in RISES]


def banks(line, width, n):
    """The lowest and the highest land beside the water at this sample."""
    a, b = line[max(0, n - 3)], line[min(len(line) - 1, n + 3)]
    d = math.dist(a, b)
    nx, nz = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
    hs = [land.at(line[n][0] + s * nx * (width / 2 + o), line[n][1] + s * nz * (width / 2 + o)) for s in (-1, 1) for o in (20, 60, 110)]
    return min(hs), max(hs)


TRIP = [(n * 10, *banks(WEND, W_WEND, n)) for n in range(FORK + 1)] + [((FORK + n) * 10, *banks(CHAN, W_CHAN, n)) for n in range(1, MAIN + 1)]
REST = [(n * 10, *banks(WEND, W_WEND, n)) for n in range(FORK + 1, len(WEND))] + [(FORK * 10 + 1, *banks(CHAN, W_CHAN, n)) for n in range(MAIN + 1, len(CHAN))]


def water(s, way):
    """The water's height s metres from Lowside."""
    if way == "gorge":
        return 0.0
    h = 0.0
    for foot, level in FEET:
        if s >= foot:
            h = level if way == "weirs" else min(level, h + (s - foot) * SLOPE)
    return h


def study():
    bad = []

    def ok(name, good, why):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    far = TRIP[-1][0]
    print("  Lowside to downtown by boat: %.1f km, %.0f minutes at the motorboat's %.0f m/s" % (far / 1000, far / TOP / 60, TOP))
    for way in ("gorge", "weirs", "rapids"):
        up = sorted(hi - water(s, way) for s, lo, hi in TRIP)
        print("  %-7s from the boat, the banks stand %.0f m over you half the time, %.0f m at most" % (way, up[len(up) // 2], up[-1]))
    way = "weirs" if BREAK == "weirs" else "rapids"
    steepest = max((water(s + 1, way) - water(s, way)) for s in range(0, far))
    ok("no rise steeper than a boat has driven up", steepest <= CLIMBED, "%s; one has driven up 1 in %.0f in the game" % ("steepest 1 in %.0f" % (1 / steepest) if steepest < 1 else "a wall of water %.0f m high" % steepest, 1 / CLIMBED))
    held = [r for r in TRIP + REST if r[0] >= FEET[0][0]]
    least = min(held, key=lambda r: r[1] - water(r[0], way))
    ok("no bank is lower than %.0f m over the water" % SPARE, least[1] - water(least[0], way) >= SPARE, "least %.2f m, %.1f km from Lowside" % (least[1] - water(least[0], way), least[0] / 1000))
    top = water(far, way)
    ok("the town stays above it", 4 <= land.at(-8057, 7950) - top <= 10, "Main at Water Street is %.1f m over the water" % (land.at(-8057, 7950) - top))
    ok("the rapids do not run into each other", all(b[0] - a[0] >= 500 for a, b in zip(FEET, FEET[1:])), ", ".join("%.0f m long at %.1f km" % ((l - p) / SLOPE, f / 1000) for (f, l), p in zip(FEET, [0.0] + [x[1] for x in FEET])))
    return bad


def draw():
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", n)
    INK, SOFT, PAGE, WET, EARTH, FAST = (255, 255, 255), (195, 194, 183), (26, 26, 25), (57, 135, 229), (150, 126, 82), (235, 104, 52)
    im = Image.new("RGB", (1600, 1280), PAGE)
    d = ImageDraw.Draw(im)
    far = TRIP[-1][0]
    d.text((20, 12), "One boat trip, three rivers", INK, font(40, True))
    d.text((20, 66), "Lowside (left) to downtown Oxgate (right): %.0f km, about %.0f minutes flat out. Brown is the higher bank beside you." % (far / 1000, far / TOP / 60), SOFT, font(23))
    kinds = [("gorge", "Gorge", "You can drive all the way, both ways, with the banks high above you."),
             ("weirs", "Held up, with four weirs", "Coming from Lowside, you are stopped at the first one."),
             ("rapids", "Held up, with four rapids", "The river slopes. A boat has driven up a slope like these at the mill. Driving down one has not been tried.")]
    for i, (way, name, say) in enumerate(kinds):
        y = 122 + i * 375
        d.text((20, y), name, INK, font(30, True))
        d.text((20, y + 40), say, SOFT, font(21))
        K, T, base = 1460 / far, 6.0, y + 334
        Q = lambda s, h: (90 + s * K, base - (h + 4) * T)
        for h in (0, 10, 20, 30):
            d.line([Q(0, h), Q(far, h)], fill=(58, 58, 55))
            d.text((82, Q(0, h)[1]), "%d m" % h, SOFT, font(18), anchor="rm")
        d.polygon([Q(s, hi) for s, lo, hi in TRIP] + [Q(far, -4), Q(0, -4)], fill=EARTH)
        d.polygon([Q(s, water(s, way)) for s in range(0, far + 1, 5)] + [Q(far, -4), Q(0, -4)], fill=WET)
        if way != "gorge":
            for (foot, level), p in zip(FEET, [0.0] + [x[1] for x in FEET]):
                a, b = Q(foot, p), Q(foot + ((level - p) / SLOPE if way == "rapids" else 0), level)
                d.line([a, b], fill=FAST, width=7)
                d.text((b[0], Q(0, 34)[1]), ("rapid" if way == "rapids" else "weir") + ", %.0f m" % (level - p), INK, font(19, True), anchor="mb")
    d.text((1580, 1244), "Heights drawn 45 times too tall. The land is today's; no rapid has been built or tried here.", SOFT, font(19), anchor="ra")
    im.quantize(128).save(os.path.join(ROOT, "art", "map", "oxgate_river_trip.png"), optimize=True)
    print("  drawn: art/map/oxgate_river_trip.png, heights %.0f times" % (6.0 / (1460 / far)))


if __name__ == "__main__":
    faults = study()
    if "--draw" in sys.argv:
        draw()
    print("PLAN_TRIP: %s" % ("PASS" if not faults else "FAIL " + ", ".join(faults)))
    sys.exit(1 if faults else 0)
