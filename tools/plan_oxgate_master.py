#!/usr/bin/env python3
"""Oxgate's development plan: the whole town on one sheet, with the gorge walaby chose (2026-12-21), the layout he agreed
(draft 6, tools/make_town_plan.py "oxgate"), his six signed drawings, item 777's river and railway, and the order to build
it in. A drawing and numbers: nothing in the game reads it. x is east, z is south.

    python tools/plan_oxgate_master.py            the checks (PLAN_MASTER: PASS or FAIL)
    python tools/plan_oxgate_master.py --draw     and art/map/oxgate_master_plan.png
    --break=arm | pinch | park | school | grade | train    made faults, each must FAIL
"""
import contextlib
import io
import json
import math
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_wend as W                # noqa: E402
import make_town_plan as T                  # noqa: E402

BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

# ---- the water ------------------------------------------------------------------------------------------------------
# The Wend is item 777's. The second channel takes the river's own course in the agreed layout, round the outside of the whole
# town: nothing agreed is under it. 777 ran it at z 6440, through the second shopping corner and down row_4_1. Down the west
# side it is 100 m further from Water Street than 777 had it, for the riverside park: the grid's corners are 100 m apart, so
# x -8300 has two of them in the bed and 144 m of water, where x -8260 has one and 44 m.
CHANNEL_777 = W.CHANNEL
WEST = -8260 if BREAK == "pinch" else -8300
W.CHANNEL = CHANNEL_777 if BREAK == "arm" else [[-4390, 5190], [-4800, 5200], [-7600, 5200], [-7950, 5250], [-8190, 5450], [WEST, 5800], [WEST, 9700], [-8240, 9970], [-8090, 10160], [-7900, 10240]]
W.CHANNEL = [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n] for a, b in zip(W.CHANNEL, W.CHANNEL[1:])
             for n in [max(1, round(math.dist(a, b) / 250))] for k in range(n)] + [W.CHANNEL[-1]]       # points close enough that the curve through them does not swing wide
import plan_oxgate_ground as G              # noqa: E402  (after the course: it reads W.CHANNEL as it loads)
G.VIEW = (-8900, 4950, -4200, 10300)

# ---- what moves, and nothing else of the agreed layout does ----------------------------------------------------------
# The Wend's bend lies over two of draft 6's parks with their schools, and over the strip where the highway bridges it.
MOVED = {
    (25, (-7100, 8900)): [-6940, 8560, -6780, 8710], (26, (-6920, 8900)): [-6760, 8560, -6660, 8710],
    (25, (-5220, 5850)): [-6300, 5850, -6120, 6000], (26, (-5020, 5850)): [-6100, 5850, -5980, 6000],
    (22, (-6530, 8100)): [-6530, 8100, -6370, 8700],
}
# Built since, on the ground agreed for them (tools/plan_oxgate_town.py's boxes) and not where this plan would have moved them: the South School, its building 28 m east of
# where it was drawn and still inside its own ground, and Viaduct Park. The move of each is over once its square is on the map where it was agreed: (its square's scene,
# the square, a piece of the scene that stands on that ground, the ground).
SETTLED = {(26, (-6920, 8900)): ("oxgate_south_68_89", (-68, 89), "School", (-6880, 8890, -6780, 9030)),
           (25, (-7100, 8900)): ("oxgate_south_70_89", (-70, 89), None, (-7060, 8890, -6900, 9030))}


def settled_at(cells, block, at, piece, ground):
    """Is that square's scene on the map at that very square, and its piece on the ground agreed for it?"""
    if not any(c.get("block") == "base:" + block and tuple(c["at"]) == at for c in cells):
        return False
    if piece is None:
        return True
    text = open(os.path.join(ROOT, "mods", "base", "blocks", block + ".tscn"), encoding="utf-8").read()
    m = re.search(r'\[node name="%s"[^\]]*\]\ntransform = Transform3D\(([^)]*)\)' % piece, text)
    x, z = (float(v) for v in m.group(1).replace(" ", "").split(",")[9:12:2]) if m else (math.inf, math.inf)
    return ground[0] < at[0] * 100 + x < ground[2] and ground[1] < at[1] * 100 + z < ground[3]


if BREAK == "park":
    del MOVED[(25, (-7100, 8900))]
PARK = [-8230, 7560, -8150, 8320]           # the riverside park, flat, 2 m over the water; the bank climbs behind it to Water Street
BOULEVARD = [[-7150, 7860], [-7150, 8750]]  # College Avenue, from Old Main's door to Viaduct Street: the design session's proposal
# One railway where there were two side by side: the first railroad (draft 6) goes on up the river as 777's Wend Line, to Port
# Accord with no stops. It is on the ground through the town, as signed, and crosses the channel square.
TOWN_END = [[-7900, 10400], [-7650, 8800], [-7450, 8300], [-7358, 7950], [-7300, 7700], [-7262, 7540], [-7180, 7407], [-6600, 7050], [-6450, 6700], [-6000, 6300]]        # draft 6's, its corner at the station eased
SECOND = next(p["line"] for p in T.TOWNS["oxgate"]["proposed"] if p["n"] == 15)

STAGES = [
    ("The highway strip", "the corner, five lanes, lights, driveways", (-6450, 7690)),
    ("Main Street, down to the river", "shops, the green, the courthouse", (-7800, 7950)),
    ("The river at Main", "the gorge, the bridge, the riverside park", (-8300, 7780)),
    ("The river, south", "Water Street, the flats, their bridge", (-8300, 9250)),
    ("The river, round the north", "four bridges in from the country", (-7200, 5200)),
    ("The Wend, down from Lowside", "boats reach town; seven road bridges", (-4650, 5560)),
    ("The railway and Union Station", "through town, up to Port Accord", (-7262, 7540)),
    ("District by district", "both works, the university, the big houses", (-6990, 8080)),
    ("The streets of houses", "north side, south side, east side", (-7500, 5760)),
]


def boxes(p):
    """An item of the layout as polygons, with what moved moved."""
    out = []
    for r in ([p["rect"]] if "rect" in p else []) + p.get("rects", []):
        r = MOVED.get((p["n"], (r[0], r[1])), r)
        out.append([[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]])
    out += [p["poly"]] if "poly" in p else []
    for x, z, rad in p.get("circles", []):
        out.append([[x + rad * math.cos(a * math.pi / 8), z + rad * math.sin(a * math.pi / 8)] for a in range(16)])
    return out


ITEMS = {p["n"]: p for p in T.TOWNS["oxgate"]["proposed"]}
AREAS = (2, 4, 28, 30)                      # the body of houses, the main drag and the west bank: they lie along the water and stop at it
PLACED = [(n, p, q) for n, p in ITEMS.items() if n not in AREAS + (1, 38) for q in boxes(p)]


def railway():
    """The one line: from the south edge through Union Station and over the channel, then the Wend's bank to the Yards."""
    old = W.railway_points()
    up = [p for p in old if p[1] < 4600]
    return W.fillet(TOWN_END + [[-5480, 5650], [-5150, 5200], [-4780, 4860]] + up, 1500.0)


def profile(g, line):
    """The least the rail need be cut or lifted from the land at 1 in 100, every road it meets level but the ring (over it) and
    the motorway (carried over it, as 777 has it). Returns (metres, its length, the level crossings, the bridge's length)."""
    at, ch = [], 0.0
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.dist(a, b) // 20))
        at += [(ch + math.dist(a, b) * k / n, a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        ch += math.dist(a, b)
    level, under = [], []
    for w in W.load_map()["ways"]:
        for c, p in W.crossings(line, w.get("run") or []):
            (under if w["name"] == "ring" else level).append((c, w["name"], p))
    before = G.Ground()
    steep = 0.001 if BREAK == "grade" else W.GRADE_MAX

    def fits(cut):
        lo, hi = [], []
        for c, x, z in at:
            wet = min(math.dist((x, z), q) for q in G.LINES[1][1]) < 160        # the channel's bed and both banks: a bridge
            h = before.at(x, z)
            near = any(abs(c - q[0]) < 15 for q in level)
            room = min(cut, 0.5) if near else cut
            lo.append(h - cut if wet else h - room)
            hi.append(h + cut if wet else min(h + room, 17.7 - W.DEPTH - W.CLEAR_TRAIN if any(abs(c - q[0]) < 40 for q in under) else 1e9))
        for rng in (range(1, len(at)), range(len(at) - 2, -1, -1)):
            for i in rng:
                j = i - 1 if rng.step > 0 else i + 1
                d = abs(at[i][0] - at[j][0]) * steep
                lo[i], hi[i] = max(lo[i], lo[j] - d), min(hi[i], hi[j] + d)
        return all(a <= b + 1e-9 for a, b in zip(lo, hi))
    cut = next((k / 4 for k in range(1, 161) if fits(k / 4)), 99.0)
    bridge = 20 * sum(g.wet(x, z) for _, x, z in at)
    return cut, ch, level, bridge


def passing(edges, run, way):
    """Where the hospital can be reached from with a train the length of `run`: `way`, a bridge or a subway, stays open."""
    run = [q for q in run if q[1] > 6000 and q[0] < -3000]
    left = G.reach(edges, G.HOSPITAL_AT, (), run)
    for _ in range(3 if way else 0):
        for a, b in (way, way[::-1]):
            if a in left and b not in left:
                left.update(G.reach(edges, (b[0] * 5.0, b[1] * 5.0), (), run))
    return left


def study():
    bad = []

    def ok(name, good, why):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    waters = [("the Wend", G.LINES[0][1], W.W_WEND), ("the channel", G.LINES[1][1], W.W_CHANNEL)]
    words = io.StringIO()
    with contextlib.redirect_stdout(words):
        r, faults = G.lay("gorge", 0.0, [])
    faults = [f for f in faults if "railway" not in f and "raised road" not in f]        # that study's own railway, which this plan replaces
    g = r["g"]
    ok("the gorge is laid in the game's ground", not faults, "the channel is %.0f m wide at its narrowest, by (%.0f, %.0f); %d road bridges" % (G.passage(g)[0], *G.passage(g)[1], len(r["bridges"])) if not faults else ", ".join(faults))
    lowered = sum(v[0] for v in r["cut"].values())
    ok("nothing already built is lowered", lowered == 0, "%d of %d blocks" % (lowered, sum(v[1] for v in r["cut"].values())))
    def bank(poly):                                         # from a place's edge, every corner and halfway between, to the nearest bank
        pts = [p for a, b in zip(poly, poly[1:] + poly[:1]) for k in range(max(1, int(math.dist(a, b) // 25))) for t in [k / max(1, int(math.dist(a, b) // 25))] for p in [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)]]
        return min(G.near(p, ln) - w / 2 for p in pts for _, ln, w in waters)
    near = sorted((bank(q), n, q[0]) for n, p, q in PLACED if n not in (5, 7))
    ok("every agreed place is dry, 20 m from a bank", near[0][0] >= 20, "%d places; nearest is item %d, %.0f m" % (len(near), near[0][1], near[0][0]))
    lots = sorted((bank(b["poly"]), d) for d, b in W.detail_buildings())
    ok("every signed building and lot is dry, 20 m from a bank", lots[0][0] >= 20, "%d of them; the nearest is %.0f m, %s" % (len(lots), lots[0][0], lots[0][1]))
    cells = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))["cells"]
    if BREAK == "school":                       # the school's square, somewhere else on the map
        cells = [dict(c, at=[-68, 60]) if c.get("block") == "base:oxgate_south_68_89" else c for c in cells]
    settled = [k for k in MOVED if k in SETTLED and settled_at(cells, *SETTLED[k])]
    shut = [q for q in MOVED.items() if q[0][0] != 22 and q[0] not in settled]
    hit = [(k, n) for k, m in shut for n, p, q in PLACED if n not in (3, 25, 26) for c in [[[m[0], m[1]], [m[2], m[1]], [m[2], m[3]], [m[0], m[3]]]]
           if min(p2[0] for p2 in q) < m[2] and max(p2[0] for p2 in q) > m[0] and min(p2[1] for p2 in q) < m[3] and max(p2[1] for p2 in q) > m[1]]
    over = [d for _, m in shut for d, b in W.detail_buildings() if m[0] < sum(p[0] for p in b["poly"]) / len(b["poly"]) < m[2] and m[1] < sum(p[1] for p in b["poly"]) / len(b["poly"]) < m[3]]
    built = {q for v in G.blocks().values() for q in v}
    over += ["a built block" for _, m in shut for i, j in built if i * 100 - 50 < m[2] and i * 100 + 50 > m[0] and j * 100 - 50 < m[3] and j * 100 + 50 > m[1]]
    ok("what moved stands on nothing else", not hit and not over, "2 parks and 2 schools moved%s" % ("; %d of them built since where first agreed" % len(settled) if settled else "") if not hit and not over else str((hit, sorted(set(over)))))
    ok("the riverside park has its room", PARK[0] - (WEST + W.W_CHANNEL / 2) >= 10 and -8057 - PARK[2] >= 80, "%.0f m wide and flat, then a bank %.0f m long up %.0f m to Water Street" % (PARK[2] - PARK[0], -8057 - PARK[2], g.at(-8057, 7950) - 2))
    line, radii = railway()
    cut, long, level, bridge = profile(g, line)
    ok("one railway, on the land at 1 in 100", cut <= 5, "%.1f km, cut or lifted %.2f m at most, a bridge of %.0f m of water over the channel" % (long / 1000, cut, bridge))
    ok("the railway's curves", min(q[0] for q in radii) >= 300, "tightest %d m, by (%.0f, %.0f), at the station" % (min(radii)[0], *min(radii)[1]))
    clear = min((min((W.D.seg_dist(a, b, p, p) for a, b in zip(line, line[1:]) if abs(a[0] - p[0]) < 400 and abs(a[1] - p[1]) < 400), default=999.0), d) for d, b2 in W.detail_buildings() for p in b2["poly"] if -7950 < p[0] < -5900)
    ok("the railway is clear of every signed building", clear[0] >= 19.5, "nearest %.0f m, %s" % clear)
    dry = min(((G.near(p, ln) - w / 2), n) for _, n, p in level for _, ln, w in waters)
    ok("every level crossing is on dry land", dry[0] >= 20, "nearest a bank is %s, %.0f m" % (dry[1], dry[0]))
    wend = W.crossings(line, G.LINES[0][1])
    ok("the railway crosses the Wend once, at the south", len(wend) == 1 and wend[0][1][1] > 10000, ", ".join("(%.0f, %.0f)" % tuple(p) for _, p in wend))
    ok("the hospital is reached with any bridge shut", not r["net"][1], "%d bridges, the longest way round %.1f km more" % (r["net"][0], r["net"][2][0] / 1000))
    edges, _ = G.net(g)                                     # every road on the map now, the river's bridges in; the two signed ways past a stopped train: Viaduct Street over the first line, Mill Street under the second
    vd = [(round(x / 5), round(8750 / 5)) for x in (-8050, -6450)]
    mill = [(round(-7450 / 5), round(z / 5)) for z in (6350, 7950)]
    if BREAK != "train":
        for m, n in (vd, vd[::-1], mill, mill[::-1]):
            edges[m].append((n, 1600.0, None))
    town = {"downtown": (-8050, 7950), "the flats": (-8050, 9550), "the north side": (-8050, 6350), "the east side": (-4850, 7950), "the south side": (-6450, 9550)}
    for tn, run in (("the river line", line), ("the second line", SECOND)):
        left = passing(edges, run, (vd if tn == "the river line" else mill) if BREAK != "train" else None)
        cut_off = [n for n, p in town.items() if (round(p[0] / 5), round(p[1] / 5)) not in left]
        ok("a train stopped on %s cuts nobody off" % tn, not cut_off, "hospital reached from all five parts of town" if not cut_off else "CUT OFF: " + ", ".join(cut_off))
    pads = sorted((min(abs(p[0] + 6450) for p in b["poly"]), b.get("label", "")) for d, b in W.detail_buildings() if d == "crossroads" and all(abs(p[0] + 6450) < 200 for p in b["poly"]))
    ok("the five-lane highway fits between its pads", pads[0][0] >= 14.05, "the road, grass and walk reach 14.05 m from the middle; the nearest lot stands at %.1f m" % pads[0][0])
    print("  level crossings: " + ", ".join("%s (%.0f, %.0f)" % (n, *p) for _, n, p in level))
    for b in r["bridges"]:
        print("    bridge: %-9s over %-11s at (%.0f, %.0f), %.0f m of water, the road %.0f m over it, a boat's room under it %.0f m" % (b[0], b[1], *b[2], b[3], b[4], b[4] - W.DEPTH))
    low = min((b[4] - W.DEPTH - (W.CLEAR_WEND if b[1] == "the Wend" else W.CLEAR_CHANNEL), b[0]) for b in r["bridges"])
    ok("a boat fits under every road bridge", low[0] >= 0, "the tightest is %s, %.0f m to spare" % (low[1], low[0]))
    ring = [p for p in G.LINES[1][1]] + [p for p in reversed(G.LINES[0][1]) if p[1] > 5190 and p[1] < 10240]
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2e6
    print("  the island: %.1f square km, water to water" % area)
    return bad, g, line


# ---- the picture ----------------------------------------------------------------------------------------------------
def draw(g, line):
    from PIL import Image, ImageDraw, ImageFont
    S = 2
    X0, Z0, X1, Z1, K = -9250, 4950, -2500, 10400, 0.31
    MW, H = int((X1 - X0) * K), int((Z1 - Z0) * K)
    PANEL, TOP = 660, 96
    im = Image.new("RGB", ((MW + PANEL) * S, (H + TOP) * S), (250, 248, 242))
    d = ImageDraw.Draw(im)
    font = lambda n, b=False: ImageFont.truetype("segoeuib.ttf" if b else "segoeui.ttf", n * S)
    Q = lambda p: ((p[0] - X0) * K * S, (TOP + (p[1] - Z0) * K) * S)
    INK, SOFT = (38, 38, 36), (98, 97, 90)
    LAND, HOUSE, LINEC, WATER, GREEN, ROAD, TRACK = (233, 226, 204), (246, 214, 150), (222, 184, 116), (96, 160, 214), (120, 176, 104), (120, 116, 108), (60, 52, 48)
    KIND = {"civic": (150, 104, 176), "retail": (214, 116, 72), "farm": (196, 150, 84), "works": (164, 148, 128), "dark": (150, 144, 138), "park": GREEN, "homes": (240, 196, 112)}
    d.rectangle([0, TOP * S, MW * S, (TOP + H) * S], fill=LAND)
    def band(pts, w, c):
        k = w * K * S / 2
        for p in pts:
            x, y = Q(p)
            d.ellipse([x - k, y - k, x + k, y + k], fill=c)
    for n in (2, 4):                                       # the streets of houses
        x0, z0, x1, z1 = ITEMS[n]["rect"]
        if n == 2:
            z0 = 5400
        x0, x1 = (x0, -6450) if n == 2 else (-6450, x1)
        d.rectangle([*Q((x0, z0)), *Q((x1, z1))], fill=HOUSE)
        for x in range(int(x0 // 100) * 100 + 50, int(x1), 100):
            if x > x0:
                d.line([Q((x, z0)), Q((x, z1))], fill=LINEC, width=S)
        for z in range(int(z0 // 100) * 100 + 50, int(z1), 100):
            if z > z0:
                d.line([Q((x0, z)), Q((x1, z))], fill=LINEC, width=S)
    for ln, w in ((G.LINES[0][1], W.W_WEND), (G.LINES[1][1], W.W_CHANNEL)):       # the gorge's banks, then the water
        band(ln, w + 90, (176, 158, 116))
    for ln, w in ((G.LINES[0][1], W.W_WEND), (G.LINES[1][1], W.W_CHANNEL)):
        band(ln, w, WATER)
    d.rectangle([*Q(PARK[:2]), *Q(PARK[2:])], fill=GREEN)
    signed = {3, 6, 10, 11, 12, 13, 19, 21, 24, 27}        # drawn lot by lot below
    for n, p, q in PLACED:
        if n in signed or n in (7, 8, 9, 14, 15, 16, 17, 29, 35, 36, 40, 41) or p["kind"] not in KIND:
            continue
        d.polygon([Q(v) for v in q], fill=None if p.get("hollow") else KIND[p["kind"]], outline=(110, 90, 50) if p.get("hollow") else None)
    x0, z0, x1, z1 = ITEMS[28]["rect"]
    d.rectangle([*Q((-5930, z0)), *Q((-5700, z1))], fill=KIND["retail"])
    d.rectangle([*Q((-5400, z0)), *Q((x1, z1))], fill=KIND["retail"])
    ways = {w["name"]: [p[:2] for p in w["run"]] for w in W.load_map()["ways"]}
    for name, wide in (("row_3_1", 14), ("row_4_1", 14), ("row_5_1", 22), ("row_6_1", 14), ("col_-5_1", 20), ("col_-4_2", 34), ("col_-3_2", 14), ("col_-2_2", 14)):
        d.line([Q(p) for p in ways[name]], fill=ROAD, width=int(max(4, wide * K) * S))
    d.line([Q(p) for p in ([-8050, 8750], [-6450, 8750])], fill=ROAD, width=5 * S)
    use = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in T.USE_COLOUR.items()}
    for _, b in W.detail_buildings():
        d.polygon([Q(p) for p in b["poly"]], fill=use.get(b["use"], (176, 120, 84)))
    d.line([Q(p) for p in BOULEVARD], fill=(66, 128, 60), width=9 * S)
    for run, w in ((SECOND, 3), (line, 5)):
        d.line([Q(p) for p in run], fill=TRACK, width=w * S, joint="curve")
    x, y = Q(W.UNION)
    d.rectangle([x - 9 * S, y - 9 * S, x + 9 * S, y + 9 * S], fill=(255, 255, 255), outline=TRACK, width=3 * S)
    built = {q for v in G.blocks().values() for q in v}
    for i, j in built:                                     # what is already in the game, outlined together
        for di, dj, a, b in ((-1, 0, (0, 0), (0, 1)), (1, 0, (1, 0), (1, 1)), (0, -1, (0, 0), (1, 0)), (0, 1, (0, 1), (1, 1))):
            if (i + di, j + dj) not in built:
                d.line([Q(((i - .5 + a[0]) * 100, (j - .5 + a[1]) * 100)), Q(((i - .5 + b[0]) * 100, (j - .5 + b[1]) * 100))], fill=(200, 30, 60), width=3 * S)

    def say(p, words, n=22, bold=True, c=INK, anchor="mm", halo=(255, 255, 255)):
        d.multiline_text(Q(p), words, c, font(n, bold), anchor=anchor, align="center", spacing=0, stroke_width=3 * S, stroke_fill=halo)
    for p, words in (((-7680, 8075), "Downtown"), ((-7690, 7230), "Cereal works"), ((-7800, 8560), "Glass works"), ((-7940, 9330), "River\nflats"),
                     ((-6965, 7700), "University"), ((-6910, 8330), "Big old\nhouses"), ((-6140, 8250), "Mall"), ((-6130, 7600), "Hospital"),
                     ((-6850, 6750), "Old village"), ((-7250, 5760), "North side"), ((-6900, 9700), "South side"), ((-4500, 6700), "East side"), ((-8820, 7830), "Village"),
                     ((-8610, 9150), "Dump"), ((-6180, 10290), "Fairgrounds"), ((-4025, 8420), "Cemetery"), ((-4580, 7600), "City park"), ((-2875, 7760), "College"), ((-6270, 5420), "Truck stop\nand yards")):
        say(p, words)
    say((-6270, 6420), "Grain elevator", 18)
    say((-8420, 7560), "Riverside park", 20, c=(30, 92, 34), anchor="rm")
    say((-7180, 7610), "Union Station", 18, anchor="lm")
    say((-7180, 8700), "Boulevard", 18, c=(30, 92, 34), anchor="rm")
    say((-3340, 8060), "Main Street", 18, False, anchor="rm")
    say((-6400, 9480), "Highway", 18, False, anchor="lm")
    for p, words, a in (((-5420, 7280), "The Wend", "lm"), ((-9180, 6700), "Second\nchannel", "lm"), ((-3960, 5120), "to Lowside", "lm"), ((-4980, 5020), "to Port Accord", "rm")):
        say(p, words, 22, True, (18, 74, 128) if "Port" not in words else TRACK, a)
    d.line([Q((-8860, 6700)), Q((-8380, 6700))], fill=(18, 74, 128), width=2 * S)
    for k, (_, _, p) in enumerate(STAGES):
        x, y = Q(p)
        d.ellipse([x - 17 * S, y - 17 * S, x + 17 * S, y + 17 * S], fill=(24, 24, 24), outline=(255, 255, 255), width=3 * S)
        d.text((x, y), str(k + 1), (255, 255, 255), font(21, True), anchor="mm")
    d.rectangle([0, 0, (MW + PANEL) * S, TOP * S], fill=(250, 248, 242))
    d.text((24 * S, 10 * S), "Oxgate: the development plan", INK, font(38, True))
    d.text((24 * S, 58 * S), "The gorge you chose, round the whole town you agreed on 14 December. North is up.", SOFT, font(23))
    d.rectangle([MW * S, 0, (MW + PANEL) * S, (H + TOP) * S], fill=(250, 248, 242))
    x, y = (MW + 34) * S, (TOP + 4) * S
    d.text((x, y), "Build it in this order: 1 to 3 are the slice", INK, font(28, True))
    y += 52 * S
    for k, (name, what, _) in enumerate(STAGES):
        if k == 0:
            d.rounded_rectangle([x - 14 * S, y - 12 * S, x + 604 * S, y + 200 * S], 10 * S, outline=(30, 92, 34), width=3 * S)
        if k == 3:
            y += 14 * S
        d.ellipse([x, y + 4 * S, x + 38 * S, y + 42 * S], fill=(24, 24, 24))
        d.text((x + 19 * S, y + 23 * S), str(k + 1), (255, 255, 255), font(21, True), anchor="mm")
        d.text((x + 54 * S, y - 3 * S), name, INK, font(23, True))
        d.text((x + 54 * S, y + 26 * S), what, SOFT, font(20))
        y += 70 * S
    y += 20 * S
    d.text((x, y), "What the marks mean", INK, font(28, True))
    y += 50 * S
    for kind, words in (("built", "Already in the game"), ("bank", "The gorge's sides, about 28 m down"), ("house", "Streets of houses"), ("rail", "Railways"), ("road", "Main roads")):
        box = [x, y + 3 * S, x + 38 * S, y + 27 * S]
        if kind == "built":
            d.rectangle(box, outline=(200, 30, 60), width=3 * S)
        elif kind in ("rail", "road"):
            d.line([(x, y + 15 * S), (x + 38 * S, y + 15 * S)], fill=TRACK if kind == "rail" else ROAD, width=(5 if kind == "rail" else 8) * S)
        else:
            d.rectangle(box, fill=(176, 158, 116) if kind == "bank" else HOUSE)
        d.text((x + 54 * S, y), words, INK, font(20))
        y += 38 * S
    y += 26 * S
    d.text((x, y), "What I moved to make it fit", INK, font(28, True))
    y += 48 * S
    for words in ("The river goes round the outside of the town,", "so nothing you agreed is under water.", "It sits 100 m further west, for the park.", "Two parks and two schools shift off the Wend.", "The town's first railway runs on to Port Accord."):
        d.text((x, y), words, INK, font(20))
        y += 31 * S
    d.text(((MW + PANEL - 24) * S, (TOP + H - 34) * S), "A plan. Nothing here is dug yet.", SOFT, font(19), anchor="ra")
    im = im.resize((MW + PANEL, H + TOP), Image.LANCZOS)
    im.save(os.path.join(ROOT, "art", "map", "oxgate_master_plan.png"), optimize=True)
    print("  drawn: art/map/oxgate_master_plan.png, %d by %d" % im.size)


if __name__ == "__main__":
    faults, ground, track = study()
    if "--draw" in sys.argv:
        draw(ground, track)
    print("PLAN_MASTER: %s" % ("PASS" if not faults else "FAIL " + ", ".join(faults)))
    sys.exit(1 if faults else 0)
