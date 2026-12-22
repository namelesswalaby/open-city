#!/usr/bin/env python3
"""The Wend's bend, Oxgate's island and the straight railway to Port Accord (item 777): the design drawing only.

    python tools/plan_oxgate_wend.py                  runs the checks (PLAN_WEND: PASS / FAIL)
    python tools/plan_oxgate_wend.py --break=low_bridge   a made fault: the railway's bridge 3 m too low
    python tools/plan_oxgate_wend.py --break=hospital     a made fault: the channel cut through the hospital
    python tools/plan_oxgate_wend.py --break=vertex_only  a made fault: the first draft's export, turns only (all three
                                                          export checks FAIL: 4.99 m of 6, row_4_1 2.49 m of 5, 1.0303%)
    python tools/plan_oxgate_wend.py --break=export_low   a made fault: the channel bridge's plateau not exported
    python tools/plan_oxgate_wend.py --break=export_road  a made fault: row_4_1's bridge not exported
    python tools/plan_oxgate_wend.py --break=export_steep a made fault: the first ramp's top exported a metre high
    python tools/plan_oxgate_wend.py --break=export_dup   a made fault: a point exported twice, a span of zero length
    python tools/make_town_plan.py oxgate_wend        draws it, to art/map/plan_oxgate_wend.svg

walaby's proposal (2026-12-20 21:56): bring the Wend south-west from Lowside and fit Oxgate to its bend by the
Crossroads and Gully's; a second channel leaves the Wend and rejoins it downstream, so the old centre sits on an
island reached by bridges; an old railway follows the river's bends from Oxgate Union Station to Port Accord Yards
with no stops between. The exact course is fitted, not invented: every line below is placed against the six signed
detail drawings (tools/plan_oxgate_*.py), the map's roads and sections (region.json, tools/map_sections.json), and
the rules checked at the bottom. Nothing here changes the game. inputs() gives the lines in region.json's own shape
(a river's centre line and width, a line's run) as an isolated input for the build, which is not wired in and stays
so until walaby signs the drawing off. x is east, z is south.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402  (geometry, the river's drawn bank)

ROOT = D.ROOT
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

# ---- the rules -----------------------------------------------------------------------------------------------------
W_WEND = 180                 # the Wend, Wabash-wide, as draft 6 set it (docs/towns/oxgate.md)
W_CHANNEL = 120              # the second channel: its west reach centred at x -8200, so its east bank stays x -8140,
                             # the bank downtown's, the works' and the flats' drawings set their riverside park to
BANK_CLEAR = D.BANK_CLEAR    # 20 m: nothing built nearer a bank (the drawings' own rule)
RAIL_CLEAR = D.RAIL_CLEAR    # 20 m: no building nearer a track's centre
CLEAR_WEND = 9.0             # a towboat's clearance under a bridge on the Wend, above the water (the Tolvermill trade)
CLEAR_CHANNEL = 6.0          # under a bridge on the second channel: launches, the houseboat (make_region's HOUSEBOAT)
CLEAR_ROAD = 5.0             # a road under the railway (a lorry's 4.3 m, and room)
CLEAR_TRAIN = 7.0            # the railway under a road (a boxcar's 4.6 m, and the wires' room)
DEPTH = 2.0                  # a bridge's deck: rail to its lowest steel
GROUND = 2.0                 # the banks stand this far above the water (an assumption: the map's heights not read)
GRADE_MAX = 0.010            # the railway's ruling grade, 1 in 100, a heavy old main line's
R_MIN = 400.0                # its tightest curve, metres (about 4.4 degrees: 45 mph)
LEVEL_ENDS = 300.0           # level track this far from each end: the station's and the yards' throats
HOSPITAL = [-6320, 7700, -6160, 7768]                       # the hospital, as the crossroads drawing has it
ER_DOOR = [-6125, 7661]                                     # its ambulance door, on Station Street's kerb
ER_ROUTE = [[-6450, 7650], [-6125, 7650]]                   # the highway's signal at Station Street to the door
FIRE_LANE = [[-6339, 7775], [-6061, 7775]]                  # the hospital's drive, a fire lane, z 7775
UNION = [-7270, 7540]                                       # Oxgate Union Station (draft 6, item 16)
YARDS = [-1690, -790]                                       # Port Accord Yards, in the Yards' squares over the river

# ---- the lines ------------------------------------------------------------------------------------------------------
LEAVE = [-840, 1450]         # where the Wend leaves its present course, south-west of Lowside (below the ferry)
WEND = [LEAVE, [-1600, 2100], [-2700, 3300], [-3900, 4600], [-4900, 5800], [-5450, 6500],   # south-west, past the farms
        [-5580, 7000], [-5560, 7450], [-5560, 8600],          # down past the Crossroads' east edge, 100 m off its blocks
        [-5800, 8880], [-6400, 8960], [-6950, 8960],          # the bend: west round the mall and the quarter's south
        [-7300, 9100], [-7400, 9500], [-7400, 9950],          # south, between the quarter and the flats
        [-7550, 10180], [-7900, 10240], [-8100, 10420]]       # met by the second channel, and off the map
CHANNEL = [[-5450, 6500], [-6000, 6440], [-7000, 6420], [-7700, 6450], [-8080, 6600],   # leaves at the bend's head,
           [-8200, 6950], [-8200, 9900], [-8130, 10120], [-7900, 10240]]                 # round the north, down the west
if BREAK == "hospital":                                     # a made fault: a cut through the Crossroads to the Wend
    CHANNEL = CHANNEL[:1] + [[-5810, 7720], [-6250, 7730], [-6500, 7300], [-6000, 6440]] + CHANNEL[2:]
GIVEN_UP = [[-840, 1450], [-834, 2126], [-902, 3079], [-998, 4030], [-1116, 4978], [-1248, 5924],
            [-1392, 6869], [-1545, 7812], [-1706, 8754], [-1872, 9695], [-2000, 10400]]   # the present course below


def _present_river():
    m = load_map()
    return [r for r in m["rivers"] if r["name"] == "main"][0]["run"]


# ---- geometry -------------------------------------------------------------------------------------------------------
_MAP = []


def load_map():
    if not _MAP:
        _MAP.append(json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8")))
    return _MAP[0]


def length(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def offset(line, d):
    """The line moved d metres to its left (looking along it); corners mitred."""
    out = []
    for i, p in enumerate(line):
        ns = []
        legs = ([(line[i - 1], p)] if i > 0 else []) + ([(p, line[i + 1])] if i < len(line) - 1 else [])
        for a, b in legs:
            L = length(a, b)
            ns.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
        nx, nz = sum(n[0] for n in ns), sum(n[1] for n in ns)
        L = math.hypot(nx, nz)
        nx, nz = nx / L, nz / L
        k = 1.0 / max(0.5, nx * ns[0][0] + nz * ns[0][1])
        out.append([p[0] + nx * d * k, p[1] + nz * d * k])
    return out


def railway_points():
    """The railway's turning points: out of Union Station north-east through the rail yards, over the second channel
    at its mouth, then along the Wend's north-west bank, 170 m from its centre, and up the present river's west bank
    to the Yards. It never crosses the Wend itself."""
    up = list(reversed(WEND[:6]))                           # the Wend from the channel's mouth up to Lowside
    bank = offset(up, 170)                                  # its north-west side, looking upstream
    pr = [p for p in _present_river() if -700 <= p[1] < LEAVE[1] - 50]
    pr = list(reversed(pr))[::5] + [list(reversed(pr))[-1]]  # every fifth point, upstream (north)
    west = offset([LEAVE] + pr, 450)                        # back from the river bridges' ramps
    pts = [UNION, [-6950, 7380], [-6550, 7180], [-6100, 6900], [-5800, 6620]] + bank[1:-1] + west[1:]
    pts.append(YARDS)
    return [[round(x, 1), round(z, 1)] for x, z in pts]


def fillet(pts, r_want=1500.0):
    """Each corner turned on the largest arc up to r_want that fits its two legs; the arcs' radii, and the line
    as points every ~20 m."""
    radii, arcs = [], []
    for i in range(1, len(pts) - 1):
        a, p, b = pts[i - 1], pts[i], pts[i + 1]
        u = [(p[0] - a[0]) / length(a, p), (p[1] - a[1]) / length(a, p)]
        v = [(b[0] - p[0]) / length(p, b), (b[1] - p[1]) / length(p, b)]
        dfl = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))
        if dfl < 1e-4:
            arcs.append(None)
            continue
        room = min(length(a, p) if i == 1 else length(a, p) / 2, length(p, b) if i == len(pts) - 2 else length(p, b) / 2)
        R = min(r_want, room / math.tan(dfl / 2))
        T = R * math.tan(dfl / 2)
        radii.append((round(R), p))
        arcs.append((R, T, u, v, dfl))
    out = [list(pts[0])]
    for i in range(1, len(pts) - 1):
        p, arc = pts[i], arcs[i - 1]
        if arc is None:
            out.append(list(p))
            continue
        R, T, u, v, dfl = arc
        s = [p[0] - u[0] * T, p[1] - u[1] * T]
        turn = 1 if u[0] * v[1] - u[1] * v[0] > 0 else -1
        c = [s[0] - u[1] * R * turn, s[1] + u[0] * R * turn]
        a0 = math.atan2(s[1] - c[1], s[0] - c[0])
        n = max(2, int(R * dfl / 20))
        for k in range(n + 1):
            t = a0 + turn * dfl * k / n
            out.append([c[0] + R * math.cos(t), c[1] + R * math.sin(t)])
    out.append(list(pts[-1]))
    return out, radii


def seg_x(a, b, c, d):
    """Where segment a-b crosses c-d: (t along a-b, the point), or None."""
    den = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0])
    if abs(den) < 1e-9:
        return None
    t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / den
    s = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / den
    if 0 <= t <= 1 and 0 <= s <= 1:
        return t, [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
    return None


def height_at(run, pt):
    """A way's own height where it passes pt (its points are [x, z] or, on a bridge or ramp, [x, z, height])."""
    best = (1e9, 0.0)
    for j in range(len(run) - 1):
        a, b = run[j], run[j + 1]
        d = D.seg_dist(a[:2], b[:2], pt, pt)
        if d < best[0]:
            L = length(a, b) or 1.0
            t = max(0.0, min(1.0, ((pt[0] - a[0]) * (b[0] - a[0]) + (pt[1] - a[1]) * (b[1] - a[1])) / L / L))
            ha, hb = (a[2] if len(a) > 2 else 0.0), (b[2] if len(b) > 2 else 0.0)
            best = (d, ha + t * (hb - ha))
    return best[1]


def crossings(line, other):
    """Each place `line` crosses `other`: (chainage along line in metres, the point)."""
    out, ch = [], 0.0
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        for j in range(len(other) - 1):
            x = seg_x(a, b, other[j][:2], other[j + 1][:2])
            if x:
                out.append((ch + x[0] * length(a, b), x[1]))
        ch += length(a, b)
    return out


def line_dist(line, pt):
    return min(D.seg_dist(line[i], line[i + 1], pt, pt) for i in range(len(line) - 1))


def poly_dist(line, poly):
    return min(D.poly_line_dist(poly, [line[i], line[i + 1]]) for i in range(len(line) - 1))


def waters():
    return [("the Wend", WEND, W_WEND, CLEAR_WEND), ("the second channel", CHANNEL, W_CHANNEL, CLEAR_CHANNEL)]


# ---- the railway's profile ------------------------------------------------------------------------------------------
def rail_bridges(line):
    """Every crossing of the railway with water or a big road, and the rail height it needs there."""
    br = []
    for name, wline, w, clear in waters():
        for ch, p in crossings(line, wline):
            deck = clear + DEPTH
            if BREAK == "low_bridge":
                deck -= 3.0
            br.append({"over": name, "at": p, "ch": ch, "half": w / 2 + 15, "deck": deck, "clear": clear})
    for way in load_map()["ways"]:
        big = way.get("lanes", 2) > 2 or way["name"] in ("ring", "north_south", "east_west")
        run = way.get("run") or []
        for ch, p in crossings(line, run):
            if height_at(run, p) >= GROUND + CLEAR_ROAD + 1.0:
                continue                                    # the road is up on its own bridge here: the track runs under
            if big:                                         # a motorway is carried over the line: the track stays down
                br.append({"over": way["name"], "at": p, "ch": ch, "half": 0, "deck": GROUND, "clear": CLEAR_TRAIN,
                           "road": True, "road_over": GROUND + CLEAR_TRAIN + DEPTH})
    br.sort(key=lambda b: b["ch"])
    for _ in range(4):                                      # a road met on a ramp is carried under the railway too
        total, h = profile(line, br)
        more = []
        for way in load_map()["ways"]:
            for ch, p in crossings(line, way.get("run") or []):
                if height_at(way["run"], p) >= GROUND + CLEAR_ROAD + 1.0:
                    continue
                if GROUND + 0.05 < h(ch) < GROUND + CLEAR_ROAD + DEPTH - 1e-6 and not any(abs(ch - b["ch"]) < 1 for b in br):
                    more.append({"over": way["name"], "at": p, "ch": ch, "half": 15, "deck": GROUND + CLEAR_ROAD + DEPTH,
                                 "clear": CLEAR_ROAD, "road": True})
        if not more:
            break
        br = sorted(br + more, key=lambda b: b["ch"])
    return br


def profile(line, br):
    """The rail's height along its chainage: a plateau over each bridge, falling at the ruling grade (a viaduct
    where two ramps meet). Heights above the water."""
    total = sum(length(line[i], line[i + 1]) for i in range(len(line) - 1))

    def h(ch):
        best = GROUND
        for b in br:
            d = max(0.0, abs(ch - b["ch"]) - b["half"])
            best = max(best, b["deck"] - GRADE_MAX * d)
        return best
    return total, h


# The build order, a section at a time (CLAUDE.md, the map). The water is dug from its mouth upward, so nothing is
# opened until what is below it is there: the channel round the island first, then the Wend's new course up to
# Lowside, which is opened there last and the present course below it closed. Then the line, from the Yards out.
BUILD_ORDER = [
    ("oxgate", "the second channel's north arm past the old village, its bridges: the smallest piece, the bank and bridge rules proved"),
    ("country_south_west", "the rest of the channel, the Wend's new course from its mouth up, every road bridge; then the line from the "
                           "channel's mouth up the Wend's bank (Gemini to slice it: it is most of the work)"),
    ("inside_ring", "the Wend opened at Lowside and the present course below closed; the line up the west bank"),
    ("ring", "the line under the ring road's own bridge"),
    ("east_west", "the east-west motorway carried over the line"),
    ("west", "the line's last stretch and Port Accord Yards"),
]


# ---- the map's sections ---------------------------------------------------------------------------------------------
def sections_in_order(lines):
    """Every section of tools/map_sections.json the lines run through, in the order first met (the build order)."""
    secs = json.load(open(os.path.join(ROOT, "tools", "map_sections.json"), encoding="utf-8"))["sections"]
    m = load_map()
    order = []

    def add(name, why):
        if name not in [o[0] for o in order]:
            order.append((name, why))
    for what, line, half in lines:
        pts = []
        for i in range(len(line) - 1):
            a, b = line[i], line[i + 1]
            n = max(1, int(length(a, b) / 25))
            ux, uz = (b[1] - a[1]) / length(a, b), -(b[0] - a[0]) / length(a, b)
            for k in range(n + 1):
                cx, cz = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                pts += [(cx + ux * f * half, cz + uz * f * half) for f in (0, -1, 1)]      # the centre, then both banks
        for x, z in pts:
            if True:
                inner = [s for s in secs if s.get("squares") and s["name"].startswith("country_") is False and
                         any(r[0] * 100 - 50 <= x <= r[2] * 100 + 50 and r[1] * 100 - 50 <= z <= r[3] * 100 + 50 for r in s["squares"])]
                inner = [s for s in inner if s["name"] != "inside_ring"] or inner
                outer = [s for s in secs if s.get("squares") and s["name"].startswith("country_") and
                         any(r[0] * 100 - 50 <= x <= r[2] * 100 + 50 and r[1] * 100 - 50 <= z <= r[3] * 100 + 50 for r in s["squares"])]
                for s in (inner or outer)[:1]:
                    add(s["name"], what)
        for s in secs:                                      # a road section is crossed where its road is
            for wn in s.get("ways", []):
                for w in m["ways"]:
                    if w["name"] == wn and crossings(line, w["run"]):
                        add(s["name"], what + " (a crossing)")
    return order


# ---- the checks -----------------------------------------------------------------------------------------------------
def detail_buildings():
    import importlib
    import io
    import contextlib
    out = []
    for n in ("downtown", "works", "flats", "quarter", "university", "crossroads"):
        M = importlib.import_module("plan_oxgate_" + n)
        with contextlib.redirect_stdout(io.StringIO()):
            L = M.layout()
        out += [(n, b) for b in L["buildings"] + L["lots"]]
    return out


def island(cell=25):
    """Flood the dry land from the courthouse green on a 25 m grid: (whether it stays off the frame, its area in
    km², the cells)."""
    x0, z0, x1, z1 = -8700, 6000, -5200, 10420
    nx, nz = int((x1 - x0) / cell), int((z1 - z0) / cell)
    wet = set()
    for _, line, w, _ in waters():
        for i in range(len(line) - 1):
            a, b = line[i], line[i + 1]
            for gx in range(nx):
                for gz in range(nz):
                    p = [x0 + (gx + 0.5) * cell, z0 + (gz + 0.5) * cell]
                    if p[0] < min(a[0], b[0]) - w or p[0] > max(a[0], b[0]) + w:
                        continue
                    if p[1] < min(a[1], b[1]) - w or p[1] > max(a[1], b[1]) + w:
                        continue
                    if D.seg_dist(a, b, p, p) < w / 2:
                        wet.add((gx, gz))
    start = (int((-7650 - x0) / cell), int((7950 - z0) / cell))
    seen, todo, edge = {start}, [start], False
    while todo:
        gx, gz = todo.pop()
        for q in ((gx + 1, gz), (gx - 1, gz), (gx, gz + 1), (gx, gz - 1)):
            if not (0 <= q[0] < nx and 0 <= q[1] < nz):
                if q[1] >= nz:
                    continue                                # the map's south edge is the sea's, not land
                edge = True
                continue
            if q not in wet and q not in seen:
                seen.add(q)
                todo.append(q)
    return (not edge), len(seen) * cell * cell / 1e6, (seen, x0, z0, cell)


def check(svg_path=None):
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and good
        print("  %-36s %s  %s" % (name, "pass" if good else "FAIL", why))
    m = load_map()
    # 1. Bank setbacks: every building and lot of the six signed drawings dry and 20 m back from every bank.
    wetb = []
    for n, b in detail_buildings():
        for name, line, w, _ in waters():
            d = poly_dist(line, b["poly"]) - w / 2
            if d < BANK_CLEAR:
                wetb.append((n, b.get("label") or b["use"], name, round(d)))
    res("the six drawings 20 m back from a bank", not wetb, "%d too near%s" % (len(wetb), (": %s" % wetb[:3]) if wetb else ""))
    # 2. The island: the old centre (downtown, its green) ringed by water, every downtown building on it.
    ringed, km2, (cells, gx0, gz0, gc) = island()
    dt = [b for n, b in detail_buildings() if n == "downtown"]
    on = all((int((D.centroid(b["poly"])[0] - gx0) / gc), int((D.centroid(b["poly"])[1] - gz0) / gc)) in cells for b in dt)
    res("the old centre is an island", ringed and on, "ringed by water: %s; %.1f km2; all %d downtown buildings on it: %s" % (ringed, km2, len(dt), on))
    # 3. The hospital and its access: the building, the ambulance's way from the highway to its door, the fire lane.
    hp = D.rect(*HOSPITAL)
    near = []
    for name, line, w, _ in waters():
        for what, d in (("the hospital", poly_dist(line, hp)), ("its door", line_dist(line, ER_DOOR)),
                        ("Station Street to the door", min(D.seg_dist(line[i], line[i + 1], *ER_ROUTE) for i in range(len(line) - 1))),
                        ("the fire lane at z 7775", min(D.seg_dist(line[i], line[i + 1], *FIRE_LANE) for i in range(len(line) - 1)))):
            if d - w / 2 < BANK_CLEAR:
                near.append((name, what, round(d - w / 2)))
    rail, radii = fillet(railway_points())
    for what, d in (("the hospital", poly_dist(rail, hp)), ("Station Street to the door", min(D.seg_dist(rail[i], rail[i + 1], *ER_ROUTE) for i in range(len(rail) - 1))),
                    ("the fire lane at z 7775", min(D.seg_dist(rail[i], rail[i + 1], *FIRE_LANE) for i in range(len(rail) - 1)))):
        if d < RAIL_CLEAR:
            near.append(("the railway", what, round(d)))
    res("the hospital and its access untouched", not near, "%d near%s" % (len(near), (": %s" % near[:3]) if near else "; water and track 20 m clear of the hospital, its door, Station Street and the fire lane"))
    # 4. The railway: clear of the drawings' buildings, its curves, no stops, its two ends.
    hit = [(n, b.get("label") or b["use"]) for n, b in detail_buildings()
           if b["poly"] and poly_dist(rail[3:], b["poly"]) < RAIL_CLEAR and not D.overlap(b["poly"], D.STATION)]
    res("the railway 20 m clear of buildings", not hit, "%d too near%s" % (len(hit), (": %s" % hit[:3]) if hit else ""))
    tight = [(r, [round(p[0]), round(p[1])]) for r, p in radii if r < R_MIN]
    res("curves no tighter than %d m" % R_MIN, not tight, "%d corners, the tightest %d m%s" % (len(radii), min(r for r, _ in radii), (": %s" % tight[:3]) if tight else ""))
    ends = length(rail[0], UNION) < 1 and length(rail[-1], YARDS) < 1
    res("Union Station to the Yards, no stops", ends, "from (%d, %d) to (%d, %d); no station between (none is drawn)" % (UNION[0], UNION[1], YARDS[0], YARDS[1]))
    # 5. Boat clearance under every bridge: the railway's, and every road and planned line over the new water.
    br = rail_bridges(rail)
    low = [(b["over"], round(b["deck"] - DEPTH, 1), b["clear"]) for b in br if not b.get("road_over") and
           b["deck"] - DEPTH < b["clear"] - 1e-6 + (GROUND if b.get("road") else 0)]
    low += [(b["over"], "road over at %.1f" % b["road_over"], b["clear"]) for b in br if b.get("road_over") and
            b["road_over"] - DEPTH - b["deck"] < CLEAR_TRAIN - 1e-6]
    road_br = []
    for name, line, w, clear in waters():
        for way in m["ways"]:
            for ch, p in crossings(way.get("run") or [], line):
                road_br.append({"road": way["name"], "over": name, "at": p, "deck": clear + DEPTH + 0.5})
        for rn, rl in (("first railroad (draft 6, 14)", PLANNED[0]), ("second railroad (draft 6, 15)", PLANNED[1])):
            for ch, p in crossings(rl, line):
                road_br.append({"road": rn, "over": name, "at": p, "deck": clear + DEPTH + 0.5})
    low += [(b["road"], round(b["deck"] - DEPTH, 1), "over " + b["over"]) for b in road_br
            if b["deck"] - DEPTH < (CLEAR_WEND if b["over"] == "the Wend" else CLEAR_CHANNEL)]
    res("boat clearance under every bridge", not low, "%d bridges (%d the railway's, %d roads and planned lines); %d too low%s"
        % (len(br) + len(road_br), len(br), len(road_br), len(low), (": %s" % low[:3]) if low else ""))
    # 6. Grades: the ruling grade, level at both ends, a road crossed at grade only where the rail is on the ground.
    total, h = profile(rail, br)
    steps = [h(k * 10.0) for k in range(int(total / 10) + 1)]
    worst = max(abs(steps[k + 1] - steps[k]) / 10.0 for k in range(len(steps) - 1))
    lvl = all(abs(h(c) - GROUND) < 1e-6 for c in [k * 10.0 for k in range(int(LEVEL_ENDS / 10) + 1)] + [total - k * 10.0 for k in range(int(LEVEL_ENDS / 10) + 1)])
    bad_x = []
    level_x = under = 0
    for way in m["ways"]:
        for ch, p in crossings(rail, way.get("run") or []):
            if any(abs(ch - b["ch"]) < 1 and b.get("road_over") for b in br):
                continue                                    # carried over the line, the track on the ground
            ht = h(ch)
            if height_at(way["run"], p) >= GROUND + CLEAR_ROAD + 1.0 and abs(ht - GROUND) < 0.05:
                under += 1
                continue
            if abs(ht - GROUND) < 0.05:
                level_x += 1
            elif ht - DEPTH - GROUND < CLEAR_ROAD:
                bad_x.append((way["name"], round(ht, 1)))
    res("rail grades", worst <= GRADE_MAX + 1e-6 and lvl and not bad_x,
        "steepest 1 in %d (%.2f%%; 1 in 100 allowed); level %d m at both ends: %s; %d level crossings, %d under a road's own bridge, %d roads met on a ramp%s"
        % (round(1 / worst) if worst else 0, worst * 100, LEVEL_ENDS, lvl, level_x, under, len(bad_x), (": %s" % bad_x[:3]) if bad_x else ""))
    # 7. Blocks standing today: none under the new water (the map's cells, read from region.json).
    cell = float(m["cell_size"])
    drowned = []
    for c in m["cells"]:
        if isinstance(c, dict) and "at" in c:
            sq = D.rect(c["at"][0] * cell - cell / 2, c["at"][1] * cell - cell / 2, c["at"][0] * cell + cell / 2, c["at"][1] * cell + cell / 2)
            for name, line, w, _ in waters():
                if poly_dist(line, sq) < w / 2:
                    drowned.append((c["block"].split(":")[-1], name))
    res("no block standing today under water", not drowned, "%d%s" % (len(drowned), (": %s" % drowned[:4]) if drowned else ""))
    # 8. Every map section crossed, in build order.
    order = sections_in_order([("the Wend", WEND, W_WEND / 2), ("the second channel", CHANNEL, W_CHANNEL / 2),
                               ("the railway", list(reversed(rail)), RAIL_CLEAR)])
    known = [s["name"] for s in json.load(open(os.path.join(ROOT, "tools", "map_sections.json"), encoding="utf-8"))["sections"]]
    met, listed = sorted(n for n, _ in order), sorted(n for n, _ in BUILD_ORDER)
    res("every section listed in build order", met == listed and all(n in known for n in listed),
        "%d crossed, %d in the build order%s" % (len(met), len(listed), "" if met == listed else ": crossed %s, listed %s" % (met, listed)))
    for k, (n, why) in enumerate(BUILD_ORDER, 1):
        print("    %d. %s: %s" % (k, n, why))
    # 9. The exported line (inputs()) keeps the profile: read straight between its points, it passes 5 and 6 too.
    check_export(res)
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2), "%d numbers" % len(want))
    print("  (the Wend %.1f km, the second channel %.1f km, the railway %.1f km; %d railway bridges)"
          % (sum(length(WEND[i], WEND[i + 1]) for i in range(len(WEND) - 1)) / 1000,
             sum(length(CHANNEL[i], CHANNEL[i + 1]) for i in range(len(CHANNEL) - 1)) / 1000, total / 1000, len(br)))
    print("PLAN_WEND: %s" % ("PASS" if ok else "FAIL"))
    return ok


# The draft-6 railroads (docs/towns/oxgate.md items 14 and 15), whose crossings of the new water need bridges too.
PLANNED = [[[-4350, 5000], [-6000, 6300], [-6450, 6700], [-6600, 7050], [-7250, 7450], [-7270, 7540], [-7300, 7700],
            [-7358, 7950], [-7450, 8300], [-7650, 8800], [-7900, 10400]],
           [[-10000, 7250], [-8500, 7450], [-8230, 7500], [-7780, 7540], [-7270, 7540], [-6700, 7500], [-6450, 7460],
            [-4850, 7294], [-3250, 7169], [-2400, 7100]]]


def profile_breaks(total, br):
    """Every chainage where the profile may change its slope, with the bridge it belongs to: each bridge's plateau
    edges, each ramp's foot, and every place two ramps meet (a viaduct's crown). Between two neighbours the rail's
    height is a straight line, so a run with a point at each of them is the profile itself."""
    G, cand = GRADE_MAX, []
    for b in br:
        run = (b["deck"] - GROUND) / G
        cand += [(b["ch"] - b["half"] - run, b, "foot"), (b["ch"] - b["half"], b, "edge"),
                 (b["ch"] + b["half"], b, "edge"), (b["ch"] + b["half"] + run, b, "foot")]
    for i in br:                                            # i's falling ramp meets j's rising one
        for j in br:
            if i is not j and i["ch"] < j["ch"]:
                cand.append(((i["deck"] - j["deck"] + G * (i["ch"] + i["half"] + j["ch"] - j["half"])) / (2 * G), i, "crown"))
            if i is not j and j["deck"] > i["deck"]:        # j's ramps reach i's plateau's height
                d = (j["deck"] - i["deck"]) / G
                cand += [(j["ch"] - j["half"] - d, i, "shoulder"), (j["ch"] + j["half"] + d, i, "shoulder")]
    return sorted((c for c in cand if 0.0 < c[0] < total), key=lambda c: c[0])


def inputs():
    """The lines in region.json's own shapes, for the build once walaby signs off; not read by anything yet. The
    railway's run carries a point at every turn and at every break of its profile (item 777, run 2: the first draft
    kept only the turns, and straight between two of them the line ran 0.66 m too low over the channel, 2.5 m too
    low over row_4_1 and at 1.03% elsewhere), so read straight between its points it is the profile itself."""
    rail, _ = fillet(railway_points())
    br = rail_bridges(rail)
    total, h = profile(rail, br)
    breaks = profile_breaks(total, br)
    if BREAK == "vertex_only":                              # a made fault: the first draft's export, its turns only
        breaks = []
    elif BREAK == "export_low":                             # a made fault: the channel bridge's plateau not exported
        breaks = [c for c in breaks if not (c[1]["over"] == "the second channel" and c[2] == "edge")]
    elif BREAK == "export_road":                            # a made fault: row_4_1's bridge not exported
        breaks = [c for c in breaks if c[1]["over"] != "row_4_1"]
    pts, ch = [], 0.0                                       # (chainage, x, z) at every turn and every break
    for i, p in enumerate(rail):
        if i:
            L = length(rail[i - 1], p)
            for c, _, _ in breaks:
                if ch + 0.5 < c < ch + L - 0.5:             # a break within half a metre of a turn is the turn's own
                    t = (c - ch) / L
                    pts.append((c, rail[i - 1][0] + t * (p[0] - rail[i - 1][0]), rail[i - 1][1] + t * (p[1] - rail[i - 1][1])))
            ch += L
        pts.append((ch, p[0], p[1]))
    if BREAK != "export_dup":                               # two breaks at one chainage (a ramp's foot that is another's
        pts = [q for k, q in enumerate(pts) if not k or q[0] - pts[k - 1][0] > 0.01]   # crown, a shoulder on an edge)
    nd = (2, 2) if BREAK == "vertex_only" else (3, 4)       # the first draft rounded to the centimetre
    run = [[round(x, nd[0]), round(z, nd[0]), round(h(c), nd[1])] for c, x, z in pts]
    if BREAK == "export_steep":                             # a made fault: the first ramp's foot exported a metre high
        k = next(k for k in range(1, len(run)) if run[k][2] > GROUND + 1.0)
        run[k][2] += 1.0
    return {"rivers": [{"name": "wend", "width": W_WEND, "run": WEND}, {"name": "wend_channel", "width": W_CHANNEL, "run": CHANNEL}],
            "lines": [{"name": "wend_line", "title": "The Wend Line", "kind": "rail", "run": run, "stations": []}]}


def check_export(res):
    """The exported run (inputs()) read as the build will read it, straight between its points: the boat's clearance
    over the water across its whole width, a road's under the line where the profile is up and the ground where it
    is down, and the ruling grade on every span. Each must hold as the profile's own checks (5 and 6) do."""
    rail, _ = fillet(railway_points())
    br = rail_bridges(rail)
    total, h = profile(rail, br)
    run = inputs()["lines"][0]["run"]
    m = load_map()
    samples = []                                            # every 5 m or less, straight between the run's points
    for i in range(len(run) - 1):
        a, b = run[i], run[i + 1]
        n = max(1, int(math.ceil(length(a, b) / 5.0)))
        for k in range(n + (1 if i == len(run) - 2 else 0)):
            t = k / n
            samples.append([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2])])
    worst = {}
    for name, line, w, clear in waters():
        for q in samples:
            if line_dist(line, q[:2]) <= w / 2:
                c = q[2] - DEPTH
                if name not in worst or c < worst[name][0]:
                    worst[name] = (c, clear, q)
    low = ["%s %.2f m of %g at (%.2f, %.2f)" % (n, c, cl, q[0], q[1]) for n, (c, cl, q) in sorted(worst.items()) if c < cl - 1e-6]
    res("export: boat clearance, spans", bool(worst) and not low, "the lowest over each: %s%s" % (
        "; ".join("%s %.2f m of %g" % (n, c, cl) for n, (c, cl, q) in sorted(worst.items())), ("; too low: " + "; ".join(low)) if low else ""))
    bad, n_up, n_level = [], 0, 0
    for way in m["ways"]:
        for ch, p in crossings(rail, way.get("run") or []):
            if any(abs(ch - b["ch"]) < 1 and b.get("road_over") for b in br):
                continue                                    # a motorway carried over the line
            if height_at(way["run"], p) >= GROUND + CLEAR_ROAD + 1.0 and abs(h(ch) - GROUND) < 0.05:
                continue                                    # under the road's own bridge
            xs = crossings(run, way["run"])
            he = height_at(run, min(xs, key=lambda x: length(x[1], p))[1]) if xs else height_at(run, p)
            if abs(h(ch) - GROUND) < 0.05:
                n_level += 1
                if abs(he - GROUND) > 0.05:
                    bad.append("%s, a level crossing, at %.2f m" % (way["name"], he))
            else:
                n_up += 1
                if he - DEPTH - GROUND < CLEAR_ROAD - 1e-6:
                    bad.append("%s %.2f m of %g" % (way["name"], he - DEPTH - GROUND, CLEAR_ROAD))
    res("export: road clearance, spans", not bad, "%d roads under the line, %d level crossings%s"
        % (n_up, n_level, ("; wrong: " + "; ".join(bad[:3])) if bad else ""))
    flat = [i for i in range(len(run) - 1) if length(run[i], run[i + 1]) <= 0.0]
    res("export: every span longer than zero", not flat, "%d spans, %d of zero length%s" % (
        len(run) - 1, len(flat), (" (from points %s)" % ", ".join(map(str, flat[:8]))) if flat else ""))
    steep, g_max = 0, 0.0
    for i in range(len(run) - 1):
        L = length(run[i], run[i + 1])
        g = abs(run[i + 1][2] - run[i][2]) / L if L > 0 else 0.0
        g_max = max(g_max, g)
        steep += g > GRADE_MAX + 1e-5
    res("export: grade, every span", not steep, "%d points, the steepest span %.4f%% (1%% allowed)%s"
        % (len(run), g_max * 100, ("; %d spans over" % steep) if steep else ""))


ITEMS = [
    (1, "lake", "The Wend, 180 m wide, brought south-west from Lowside across the farms: where it leaves its present course"),
    (2, "lake", "The Wend's bend by the Crossroads: down past the strip's east side, 60 m or more off it, then west round "
                "the mall and the Victorian quarter, and south between the quarter and the flats"),
    (3, "lake", "The second channel, 120 m: it leaves the Wend at the bend's head, runs north of the old village, down "
                "the west side of downtown (the bank the riverside park was drawn to) and rejoins the Wend at the south"),
    (4, "civic", "The island: the old centre and the districts round it, all six signed drawings, ringed by water"),
    (5, "road", "Bridges: every road and both draft-6 railroads over the new water, decks high enough for a towboat on the "
                "Wend (9 m) and a launch on the channel (6 m)"),
    (6, "rail", "The Wend Line, the old railway: from Oxgate Union Station through the rail yards, over the channel at its "
                "mouth, along the Wend's north-west bank to Lowside and up the river to Port Accord Yards; no stops"),
    (7, "rail", "Oxgate Union Station (draft 6, 16), where it starts"),
    (8, "rail", "Port Accord Yards, where it ends"),
    (9, "civic", "The hospital, its door on Station Street and the fire lane at z 7775: untouched, 20 m clear of water and track"),
    (10, "dark", "The Wend's present course below Lowside, given up, and draft 6's northern reach, not built"),
    (11, "retail", "Gully's, on the strip"),
]


def town():
    rail, _ = fillet(railway_points())
    br = rail_bridges(rail)
    m = load_map()
    bridge_pts = [[b["at"][0], b["at"][1], 60] for b in br]
    for name, line, w, clear in waters():
        for way in m["ways"]:
            for ch, p in crossings(way.get("run") or [], line):
                bridge_pts.append([p[0], p[1], 60])
        for rl in PLANNED:
            for ch, p in crossings(rl, line):
                bridge_pts.append([p[0], p[1], 60])
    proposed = [
        {"n": 1, "kind": "lake", "what": ITEMS[0][2], "line": WEND[:6], "band": W_WEND, "label_at": [-2700, 3300]},
        {"n": 2, "kind": "lake", "what": ITEMS[1][2], "line": WEND[5:], "band": W_WEND, "label_at": [-6400, 8960]},
        {"n": 3, "kind": "lake", "what": ITEMS[2][2], "line": CHANNEL, "band": W_CHANNEL, "label_at": [-8200, 8400]},
        {"n": 4, "kind": "civic", "what": ITEMS[3][2], "rect": [-8039, 7061, -5961, 9939], "hollow": True},
        {"n": 5, "kind": "road", "what": ITEMS[4][2], "circles": bridge_pts},
        {"n": 6, "kind": "rail", "what": ITEMS[5][2], "line": rail, "label_at": [-3400, 3700]},
        {"n": 7, "kind": "rail", "what": ITEMS[6][2], "circle": [UNION[0], UNION[1], 40]},
        {"n": 8, "kind": "rail", "what": ITEMS[7][2], "circle": [YARDS[0], YARDS[1], 60]},
        {"n": 9, "kind": "civic", "what": ITEMS[8][2], "circle": [-6240, 7734, 50]},
        {"n": 10, "kind": "dark", "what": ITEMS[9][2], "line": GIVEN_UP, "label_at": [-1392, 6869]},
        {"n": 11, "kind": "retail", "what": ITEMS[10][2], "circle": [-6400, 7800, 30]},
    ]
    return {
        "title": "The Wend's bend, Oxgate's island and the Wend Line to Port Accord, draft 1 (item 777; not signed off)",
        "box": [-9000, -1400, -300, 10420], "scale": 0.075, "lake": None, "plain": True,
        "proposed": proposed,
        "notes": [[-1300, 700, "Lowside"], [-2100, -800, "the Yards"], [-6300, 9300, "the Crossroads"], [-8600, 6200, "Oxgate"]],
    }


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_wend.svg")) else 1)
