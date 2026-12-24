"""Oxgate's second college, its ground: writes mods/base/blocks/oxgate_college_<letter><row>.tscn, one block a square, and hands
tools/make_region.py the road, the levelled ground and the squares. Every place, turn, path, lot and gate is read from the agreed
drawing's own script, art/map/plan_oxgate_campus.py, so the ground and the drawing cannot drift apart.

    python3 tools/make_oxgate_college.py            writes the blocks, then says what each holds; ends OXGATE_COLLEGE_BLOCKS: PASS or FAIL
    python3 tools/make_region.py                    then the map

The campus is built a piece at a time (PIECES): a piece's things carry its number, and only those up to PIECE are written. Walks,
drives and lines are laid on the land by mods/base/ways/laid_ground.gd; car parks are plain paint; nothing here has a step.
"""
import functools
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path[:0] = [os.path.join(ROOT, "art", "map")]
import plan_oxgate_campus as P  # noqa: E402
import oxgate_painted  # noqa: E402  (what a model is made of)

OUT = os.path.join(ROOT, "mods", "base", "blocks")
NEAR = json.load(open(os.path.join(ROOT, "art", "map", "oxgate_campus_near.json"), encoding="utf-8"))
REGION = os.path.join(ROOT, "mods", "base", "maps", "region.json")
PIECE = int(os.environ.get("OC_PIECE", 5))                 # how many of the five pieces stand
BREAK = next((a[8:] for a in sys.argv if a.startswith("--break=")), "")     # --break=road, air, mouth, dark, zebra, bars, short, sill, double, fence, yard: a made fault, to see the check fail (nothing is written)
CELL, STEP = 100.0, 2.0   # a square of the map; the ground's own grid
GRASS = "Color(0.36, 0.42, 0.27, 1)"                                     # Oxgate's lawns (tools/make_oxgate_main.py)
ASPHALT = "Color(0.24, 0.24, 0.25, 1)"
LETTERS = {-33: "a", -32: "b", -31: "c", -30: "d", -29: "e", -28: "f", -27: "g", -26: "h"}    # a square's letter, west to east; its row is j - 75, north to south

# the piece each thing comes with
WALK_PIECE = {"front walk": 1, "visitors": 1, "round the hall, east": 1, "round the hall": 1, "back court": 2, "hall, back door": 2, "the coal road": 2, "terrace walk": 2, "across the lawn": 2, "wing, north door": 2, "from the path": 2,
              "gate path": 3, "Lab Street gate": 3, "West hall": 3, "West hall's common room": 3, "to the cars": 4, "shops": 5, "Main, north side": 5}
# until a later piece brings the rest of a walk, the part of it that already goes somewhere: (before this piece, from, to)
PART = {"round the hall, east": (2, 2, None), "round the hall": (2, 3, None), "terrace walk": (4, 0, 5), "from the path": (5, 1, None)}
LOT_PIECE = {0: 1, 1: 3, 2: 4, 3: 4, 4: 4, 5: 5}
DRIVE_PIECE = {0: 1, 1: 3, 2: 4, 3: 4, 4: 4, 5: 4, 6: 5, 7: 4}
CUT_PIECE = {0: 2, 1: 1, 2: 4}
HOUSE_PIECE = {"main_hall": 1, "classroom_wing": 2, "library": 2, "dorm_west": 3, "dorm_north": 3, "workshops": 4, "shops": 5}
SQUARE_PIECE = {(-31, 79): 1, (-30, 79): 1, (-29, 79): 1,
                (-30, 76): 2, (-30, 77): 2, (-29, 77): 2, (-31, 78): 2, (-30, 78): 2, (-29, 78): 2,
                (-32, 77): 3, (-31, 76): 3, (-31, 77): 3,
                (-29, 76): 4, (-28, 76): 4, (-27, 76): 4, (-26, 76): 4, (-28, 77): 4, (-27, 77): 4, (-26, 77): 4, (-28, 78): 4, (-27, 78): 4, (-26, 78): 4, (-28, 79): 4, (-27, 79): 4, (-26, 79): 4,
                (-33, 79): 5, (-32, 78): 5, (-32, 79): 5}
# numbers the drawing keeps inside its own draw(): the shops' lot, the yard's apron and loop, the fire pit, bicycles, crossings, woods
SHOPS_LOT = ("Shops", -3333, 7876, -3279)
ALL_LOTS = P.LOTS + [SHOPS_LOT]
APRON = P.rect(-2822, 7640, -2728, 7649)
GRAVELLED = P.YARD[:-2] + [(-2728, 7648), (-2728, 7640.3), (-2821.7, 7640.3), (-2821.7, 7648), (-2829, 7648)]      # the yard but for the apron, 0.3 m of it under the apron's edge
LOOP = [(-2664 + 18 * math.cos(t / 20 * math.tau), 7678 + 15 * math.sin(t / 20 * math.tau) * (1.2 if t > 10 else .8)) for t in range(21)]
PIT = (-3074, 7735)
WOODS = [((-3174, 7600, -3154, 7772), 26, 2.6, 4.6), ((-3174, 7786, -3140, 7880), 8, 2.5, 4.5), ((-2838, 7712, -2800, 7850), 13, 2.4, 4.4), ((-2793, 7785.6, -2670, 7792), 11, 1.7, 2.6), ((-2793, 7811, -2715, 7818), 6, 1.7, 2.6),
         ((-2722, 7709, -2602, 7764), 38, 2.8, 5.2), ((-2632, 7612, -2602, 7710), 12, 2.6, 4.6), ((-2966, 7598, -2850, 7607), 7, 2.2, 3.4), ((-3140, 7600, -3080, 7632), 7, 2.5, 4.5), ((-3098, 7690, -3040, 7790), 7, 2.2, 4.0),
         ((-2986, 7650, -2966, 7702), 3, 2.4, 3.6), ((-2760, 7850, -2620, 7900), 8, 2.2, 3.8)]          # (where, how many, crowns from, to)

# what is laid: colour, metres over the land (a later one lies over an earlier one)
LAID = {"cut": ("#8a7f58", 0.03), "sill": ("#a9a294", 0.032), "gravel": ("#8f8674", 0.034), "apron": ("#a9a294", 0.036), "drive": ("#454542", 0.038), "coal": ("#857d70", 0.044), "court": ("#a9a294", 0.046), "walk": ("#a9a294", 0.05), "path": ("#2f6f5e", 0.054), "line": ("#d8d6cc", 0.05), "loop": ("#776a52", 0.042),
        "wet": ("#4f6548", 0.03), "soil": ("#6e583e", 0.03), "beans": ("#4e7038", 0.05), "ash": ("#9c8a62", 0.03), "stripe": ("#e7e7e7", 0.10)}
HEIGHT = {"main_hall": 15.0, "classroom_wing": 8.0, "library": 9.0, "workshops": 11.0, "dorm_west": 13.0, "dorm_north": 14.0, "shops": 8.5}
# from a door's place on the plan to its sill, by the model's own floor: metres, and which way (in the model)
SILL = {"hall": (-9.5, 17, 0, -1, 2.6), "hall_back": (17.8, -14, 0, 1, 3.4), "wing": (1.4, 37, 0, -1, 3.0), "wing_north": (-2.8, -37, 0, 1, 2.5), "library": (-9.6, 18, 0, -1, 7.0),
        "canteen": (14.6, 18, 0, -1, 4.5), "works": (6.8, -21, 0, 1, 4.5), "west": (9, 10.4, -1, 0, 3.0), "west_common": (-0.6, 31, 0, -1, 1.5), "pass_n": (7.1, -9, 0, 1, 2.0), "pass_s": (7.1, 9, 0, -1, 2.0), "shops": (13.0, 15, 0, -1, 6.0)}
STEPS = {"hall_back": [(17.8, -14), (21.9, -12.2), (21.9, -10.0), (18.0, -10.0)]}     # the main hall's back door is kept shut, by its model; its steps come down to the east
HOUSE_OF = {"hall": "main_hall", "hall_back": "main_hall", "wing": "classroom_wing", "wing_north": "classroom_wing", "library": "library", "canteen": "library", "works": "workshops", "west": "dorm_west", "west_common": "dorm_west", "pass_n": "dorm_north", "pass_s": "dorm_north", "shops": "shops"}
ROOM, FACE = 2.0, 6.0     # level ground kept round a building, and the metres it takes to ease back to the land
CARS_IN = {0: 6, 1: 6, 2: 4, 3: 4, 4: 4, 5: 4}
MOST_OVER = 1.0                                                       # m two panels of the yard's fence may overlap along one line
CARS_MOST = 6                                                         # parked in each lot of the plan's (the game's cars are real ones: docs/towns/oxgate_traps.md)
CARS = ["base:sedan", "base:pickup", "base:sedan", "base:van"]
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
# a truck and trailer: off Workshop Road, in by one gate, past the trailers and the big doors, round, and out by the other
TRUCK_WAY = P.smooth([(-2852, 7581.6), (-2834, 7581.6), (-2822, 7583), (-2814, 7588), (-2811, 7597), (-2810.5, 7606), (-2808, 7617), (-2799, 7625), (-2785, 7628), (-2740, 7629), (-2700, 7630), (-2680, 7629), (-2667, 7624), (-2659, 7615),
                      (-2656.5, 7605), (-2656, 7597), (-2653, 7589), (-2645, 7585.7), (-2630, 7587)])
LIT = ["front walk", "back court", "gate path"]                                                     # the ways lit after dark, as the drawing says
LAMP_APART = 24.0
SHELTERS = [(-3046.5, 7938.2, 0), (-3080.5, 7594.6, 180)]                    # (the drawing's two, on the kerb side of each road; Main's stands behind the sidewalk, on the land: on the sidewalk it stood 23 cm down in it)


# ---- the land -------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(1)
def land():
    """The map's land by its corners alone (tools/check_earth.py, Land)."""
    from check_earth import Land
    return Land(json.load(open(REGION, encoding="utf-8")))


def houses():
    return [m for m, n in HOUSE_PIECE.items() if n <= PIECE]


def level_of(m):
    return round(land().at(P.B[m][:2]), 2)


def earthworks():
    if not houses():
        return []
    return [{"name": "oxgate_college", "kind": "works", "face": FACE, "bare": False, "ways": ["main_street_east", "col_-2_2", "row_5_1"],     # (row_5_1: Main, which the college shops face from 17 m)
             "levels": [{"how": "set", "y": level_of(m), "line": [[round(x, 2), round(z, 2)] for x, z in P.foot(m, ROOM + FACE)]} for m in houses()]}]


# ---- the road: Main Street East and Workshop Road are one way round the campus, both ends on roads that are there ---------------------
def mouths(line):
    """Where walks, drives and trucks come out on the road, all five pieces' (so its places never move): metres along it, from and to. The game stands
    a marker post each side of a country road at every place of its line, so no place may lie there."""
    out, all_, long = [], P.points(line, .5), [0.0]
    for a, b in zip(all_, all_[1:]):
        long.append(long[-1] + math.dist(a, b))
    along = lambda p: long[min(range(len(all_)), key=lambda i: math.dist(p, all_[i]))]
    for wide, q in [(w, q) for _, w, q in P.WALKS] + [(6.0, q) for q in P.DRIVES]:
        out += [(along(e) - wide / 2 - 1, along(e) + wide / 2 + 1) for e in (q[0], q[-1]) if P.to_line(e, line) < 13.0]
    stub = [along(p) for p in P.points(NEAR["roads"][0][2], .5) if p[0] > -2880 and P.to_line(p, line) < 9.0]     # (Main's last stretch, where Workshop Road turns off it)
    out.append((min(stub) - 2, max(stub) + 2))
    by = [along(p) for p in P.points(TRUCK_WAY, .5) if 2.0 < P.to_line(p, line) < 7.0]     # (its trailer cuts inside its own line)
    return out + [(min(m) - 4, max(m) + 4) for m in ([d for d in by if d < sum(by) / len(by)], [d for d in by if d > sum(by) / len(by)])]


@functools.lru_cache(1)
def ways():
    east, back = NEAR["roads"][0][2], NEAR["roads"][1][2]
    line = [tuple(p) for p in east if p[0] <= -2880] + [tuple(p) for p in back[::-1]][1:]
    shut, step = mouths(line), .5
    fine, long = P.points(line, step), 0.0
    run, last = [fine[0]], 0.0
    total = sum(math.dist(a, b) for a, b in zip(fine, fine[1:]))
    free = []                                               # a place about every 21 m, bends stay under 20 degrees a place; never at a mouth
    for a, b in zip(fine, fine[1:]):
        long += math.dist(a, b)
        if not any(m < long < n for m, n in shut):
            free.append((long, b))
    while total - last > 42.0:                              # (the map's rule: 20 m apart at the least)
        last, at = min((f for f in free if 0 < f[0] - last < 45.0 and math.dist(f[1], run[-1]) > 20.2), key=lambda f: abs(f[0] - last - 21.0))
        run.append(at)
    run.append(line[-1])
    return [{"name": "main_street_east", "kind": "country", "run": [[round(x, 1), round(z, 1)] for x, z in run], "lanes": 2, "speed": 13, "rank": 1,
             "look": [{"name": "main_street", "within": [-3120.0, 7950.0, 130.0]}]}]


def join(out_ways):
    """The mile road gets a place where Workshop Road comes out on it."""
    end = ways()[0]["run"][-1]
    for w in out_ways:
        if w["name"] == "col_-2_2" and end not in [p[:2] for p in w["run"]]:
            k = next(i for i, p in enumerate(w["run"]) if p[1] > end[1])
            w["run"].insert(k, list(end))


@functools.lru_cache(1)
def road_lines():
    """Every road beside the campus: its line, and how far from its middle a walk or a drive stops."""
    main = [tuple(p) for p in ways()[0]["run"]]
    return [(main, lambda p: 10.6 if p[0] < -2990 and p[1] > 7800 else 3.7), ([(-3250.0, 7450.0), (-3250.0, 8050.0)], lambda p: 3.7), ([(-3550.0, 7950.0), (-3250.0, 7950.0)], lambda p: 3.7)]


# ---- shapes ----------------------------------------------------------------------------------------------------------------------
def clip(q, n, c):
    """A convex shape's part where n.p <= c."""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        da, db = n[0] * a[0] + n[1] * a[1] - c, n[0] * b[0] + n[1] * b[1] - c
        if da <= 0:
            out.append(a)
        if da * db < 0:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def area(q):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2


def cut_box(q, x0, z0, x1, z1):
    for n, c in (((1, 0), x1), ((-1, 0), -x0), ((0, 1), z1), ((0, -1), -z0)):
        q = clip(q, n, c) if q else q
    return q if len(q) > 2 and area(q) > 1e-4 else []


def tiles(q, step):
    x0, x1, z0, z1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
    for i in range(math.floor(x0 / step), math.ceil(x1 / step)):
        for j in range(math.floor(z0 / step), math.ceil(z1 / step)):
            t = cut_box(q, i * step, j * step, (i + 1) * step, (j + 1) * step)
            if t:
                yield t, i * step, j * step


def uneven(q):
    """Is the land under it eased by a building's level or a road, so that it bends within a few metres?"""
    mid = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    far = max(math.dist(mid, p) for p in q) + 1.0
    if any(P.to_line(mid, line) < 14.0 + far - 1e-6 for line, _ in road_lines()):     # (a piece exactly on the line is even ground: one Python rounds it under, another over)
        return True
    return any(P.inside(mid, P.foot(m, ROOM + FACE + far)) and not P.inside(mid, P.foot(m, max(ROOM - far, 0.0))) for m in houses())


def fan(q):
    return [(q[0], a, b) for a, b in zip(q[1:], q[2:])]


class Sheet:
    """What is laid on each square: {square: {kind: [corner, ...]}}, three corners a triangle, wound to face up."""
    def __init__(self):
        self.at = {}

    def lay(self, kind, q):
        for t, x, z in tiles(q, CELL / 2):                  # (squares' sides are at odd fifties)
            k = (round((x + CELL / 4) / CELL), round((z + CELL / 4) / CELL))
            if SQUARE_PIECE.get(k, 9) > PIECE:
                continue
            bits = []
            if uneven(t):
                for c, i, j in tiles(t, STEP):               # to the ground's own two triangles a grid square
                    bits += [b for b in (clip(c, (-1, 1), j - i), clip(c, (1, -1), i - j)) if len(b) > 2 and area(b) > 1e-4]
            else:
                bits = [c for c, _, _ in tiles(t, 10.0)] if area(t) > 60 else [t]
            for b in bits:
                for a, b1, c in fan(b):
                    s = (b1[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b1[1] - a[1])
                    if abs(s) > 1e-3:
                        self.at.setdefault(k, {}).setdefault(kind, []).extend((a, b1, c) if s > 0 else (a, c, b1))

    def strip(self, kind, q, wide, keep=lambda mid: True):
        q = [p for i, p in enumerate(q) if i == 0 or math.dist(p, q[i - 1]) > .05]
        side = []
        for i, p in enumerate(q):
            a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
            d = math.dist(a, b)
            nx, nz = (a[1] - b[1]) / d, (b[0] - a[0]) / d
            c, e = (q[i - 1], p) if i else (p, q[1])
            L = math.dist(c, e)
            cos = max(.6, abs(nx * (c[1] - e[1]) / L + nz * (e[0] - c[0]) / L))
            side.append((nx * wide / 2 / cos, nz * wide / 2 / cos))
        for (a, s), (b, t) in zip(zip(q, side), zip(q[1:], side[1:])):
            if keep(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
                self.lay(kind, [(a[0] + s[0], a[1] + s[1]), (b[0] + t[0], b[1] + t[1]), (b[0] - t[0], b[1] - t[1]), (a[0] - s[0], a[1] - s[1])])


def close(q, step=4.0):
    """A line with a place at least every `step` metres."""
    out = [q[0]]
    for a, b in zip(q, q[1:]):
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def off_roads(q, under=0.0):
    """The part of a line that is off the roads' paving: from the place where it leaves one to where it comes to the next. It goes `under` metres in
    below the road's edge, which is drawn over it: a wide way that meets the road aslant has its whole width there."""
    q = close(q, .4)
    on = [any(P.to_line(p, line) < reach(p) - under for line, reach in road_lines()) for p in q]
    first = next((i for i, o in enumerate(on) if not o), None)
    if first is None:
        return []
    last = next((i for i in range(first, len(q)) if on[i]), len(q))
    kept = q[first:last]
    return [p for i, p in enumerate(kept) if i % 8 == 0 or i == len(kept) - 1] if len(kept) > 1 else []


def nearest(p, line):
    best = None
    for a, b in zip(line, line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1)))
        c = (a[0] + dx * t, a[1] + dz * t)
        if best is None or math.dist(p, c) < math.dist(p, best):
            best = c
    return best


def until(q, axis, stop):
    """A line up to where it crosses x (axis 0) or z (axis 1) = stop."""
    for i, (a, b) in enumerate(zip(q, q[1:])):
        if (a[axis] - stop) * (b[axis] - stop) <= 0:
            t = (stop - a[axis]) / (b[axis] - a[axis] or 1)
            return q[:i + 1] + [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)]
    return q


@functools.lru_cache(1)
def walks():
    """[(name, width, line)] as drawn (the plan's own rounding), each end that meets another walk carried on to it."""
    out = []
    if PIECE >= 5:                                              # the students' path where it crosses the campus, from the mile road to Main
        west, south, mid = [[tuple(p) for p in q] for q in (NEAR["path"][0], NEAR["path"][1], NEAR["path"][3])]
        out.append(("the students' path", 3.6, until(west, 0, -3250.0)[::-1] + mid[1:-1] + until(south, 1, 7950.0)))
    for n, w, q in P.WALKS:
        if WALK_PIECE.get(n, 9) > PIECE:
            continue
        before, a, b = PART.get(n, (0, 0, None))
        q = q[a:b] if PIECE < before else q
        out.append((n, w, P.smooth(q, 2) if len(q) > 3 else list(q)))
    doors = [tuple(p) for p in P.DOOR.values()]
    done = []
    for n, w, q in out:
        q = list(q)
        for end in (0, -1):
            if min(math.dist(q[end], d) for d in doors) < .1:
                continue
            beside = [nearest(q[end], line) for line, reach in road_lines() if .1 < P.to_line(q[end], line) < reach(q[end]) + 9.0]
            if beside:                                          # (off_roads cuts it at the road's edge)
                q.insert(0 if end == 0 else len(q), beside[0])
                continue
            near = [nearest(q[end], r) for m, _, r in out if m != n]
            hit = min(near, key=lambda c: math.dist(c, q[end])) if near else None
            if hit and .1 < math.dist(hit, q[end]) < 5.0:
                q.insert(0 if end == 0 else len(q), hit)
        done.append((n, w, q))
    return done


def cuts():
    return [P.smooth(q) for i, q in enumerate(P.SHORT_CUTS) if CUT_PIECE.get(i, 9) <= PIECE]


def lots():
    return [(i, l) for i, l in enumerate(ALL_LOTS) if LOT_PIECE.get(i, 9) <= PIECE]


def to_road(q):
    """A drive with each end that comes near a road carried on to its middle, as walks() does with a walk: the drawing stops two of them short of its edge."""
    q = list(q)
    for end in (0, -1):
        beside = [nearest(q[end], line) for line, reach in road_lines() if .1 < P.to_line(q[end], line) < reach(q[end]) + 9.0]
        if beside and BREAK != "short":
            q.insert(0 if end == 0 else len(q), beside[0])
    return q


def drives():
    """The drives, and the last of Main Street East, which runs on past the turn into the students' car park (nobody drives there but to park, so it is
    ground and not one of the map's roads)."""
    return [to_road(q) for i, q in enumerate(P.DRIVES) if DRIVE_PIECE.get(i, 9) <= PIECE] + ([[tuple(p) for p in NEAR["roads"][0][2] if p[0] >= -2880]] if PIECE >= 4 else [])


def in_house(p, grow=0.0):
    return any(P.inside(p, P.foot(m, grow)) for m in P.B)


def doors():
    return {d: P.DOOR[d] for d in P.DOOR if HOUSE_OF[d] in houses()}


def laid():
    s = Sheet()
    if PIECE >= 1:                                              # the kickabout pitch: its lines
        s.strip("line", close(P.FIELD + P.FIELD[:1]), .12)
        s.strip("line", close([(-3104, 7890.6), (-3104, 7932.5)]), .12)
    if PIECE >= 3:
        ring = [(PIT[0] + 8 * math.cos(i / 12 * math.tau), PIT[1] + 8 * math.sin(i / 12 * math.tau)) for i in range(12)]
        s.lay("ash", ring)
    if PIECE >= 4:
        for q in earclip(GRAVELLED):
            s.lay("gravel", list(q))
        for q in earclip(P.WET):
            s.lay("wet", list(q))
        for q in earclip(P.PLOT):
            s.lay("soil", list(q))
        for i in range(34):                                     # the farm class's rows, three of them missing, as drawn
            if i in (12, 13, 25):
                continue
            x = -2943 + i * 2.6
            row = [p for p in P.points([(x, 7606), (x - 4, 7718)], 2) if P.inside(p, P.PLOT)]
            if len(row) > 1:
                s.strip("beans", row[::5] + row[-1:], 1.3)
        s.lay("apron", APRON)
        s.strip("loop", LOOP, 4.4)
        for g in P.GATES:
            s.strip("drive", close(off_roads([(g[0], 7580), (g[0], g[1] + 5)])), 7.0)
    for q in cuts():
        s.strip("cut", close(off_roads(q)), 1.2, lambda p: not in_house(p))
    for d in doors():
        x, z, dx, dz, far = SILL[d]
        m = HOUSE_OF[d]
        s.strip("sill", close([P.at(m, *p) for p in STEPS[d][:-1]] if d in STEPS else [P.at(m, x - dx * .5, z - dz * .5), P.at(m, x + dx * far, z + dz * far)]), 1.6 if d in STEPS else 2.4)
    for q in drives():
        s.strip("drive", close(off_roads(q, 2.0)), 6.0)
    for n, w, q in walks():
        s.strip({"the coal road": "coal", "the students' path": "path"}.get(n, "walk"), close(off_roads(q)), w, lambda p: not in_house(p))
    for m, need, q in COURTS:
        if need <= PIECE:
            s.lay("court", q)
    for _, l in lots():
        for za in (l[2], l[2] + P.DEEP + P.LANE):
            for i in range(P.bays(l) // 2 + 1):
                x = l[1] + i * P.BAY
                s.lay("line", P.rect(x - .05, za, x + .05, za + P.DEEP))
    for need, x, z, w in CROSSINGS:                              # zebra stripes over the mile road, laid by the square east of it
        if need <= PIECE:
            for i in range(6):
                a = -3254.4 + i * 1.65
                s.at.setdefault(square_of(-3249, z), {}).setdefault("stripe", []).extend(p for t in fan(P.rect(a, z - w / 2, a + .8, z + w / 2)[::-1]) for p in up(t))
    if PIECE >= 5:
        x, w, z0, z1 = MAIN_CROSSING
        for i in range(int((z1 - z0 - .8) / 1.65 + .5) + 1):
            z = z0 + i * 1.65
            s.at.setdefault(MAIN_SQUARE, {}).setdefault("stripe", []).extend(p for t in fan(P.rect(x - w / 2, z, x + w / 2, z + .8)) for p in up(t))
    return s.at


CROSSINGS = [(3, -3250, 7703, 3.0), (5, -3250, 7818, 4.0), (5, -3250, 7942, 3.0)]
# over Main Street East where the students' path meets it: its middle, its width, curb to curb. Square (-32, 79) lays all of it,
# 7.3 m of it past that square's side: the laid ground carries its last heights on out there (mods/base/ways/laid_ground.gd).
MAIN_CROSSING = (-3210.0, 4.0, 7943.3, 7957.3)
MAIN_SQUARE = (-32, 79)


def up(t):
    a, b, c = t
    return (a, b, c) if (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]) > 0 else (a, c, b)


def earclip(q):
    """A shape's triangles."""
    q = list(q)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
        q.reverse()
    out = []
    while len(q) > 3:
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
            if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0 and not any(P.inside(p, [a, b, c]) for p in q if p not in (a, b, c)):
                out.append((a, b, c))
                q.pop(i)
                break
    return out + [tuple(q)]


# paved corners the drawing has beside doors (all convex), kept off the building's own floor
COURTS = [("main_hall", 1, [P.at("main_hall", x, z) for x, z in ((-17, 14.6), (-2, 14.6), (-3, 21), (-15, 20))]),
          ("classroom_wing", 2, [(-3032, 7796), (-2990, 7792), (-2986, 7806), (-3008, 7815), (-3030, 7812)]),
          ("library", 2, [P.at("library", x, z) for x, z in ((4, 17.1), (30, 17.1), (32, 26), (6, 26))])]


# ---- what stands -------------------------------------------------------------------------------------------------------------------
def square_of(x, z):
    return (math.floor(x / CELL + .5), math.floor(z / CELL + .5))


def free(p, r):
    """May a tree stand here? The drawing's rule (plan_oxgate_campus.py, draw): off buildings, lots, the yard, beans and pitch, clear of every way."""
    if any(P.inside(p, q) for q in FULL):
        return False
    return all(P.to_line(p, q) > w + r * .35 for w, q in CLEAR)


FULL = [P.foot(m, 2.5) for m in P.B] + [P.rect(l[1] - 1, l[2] - 1, l[3] + 1, P.box(l)[2][1] + 1) for l in ALL_LOTS] + [P.YARD, P.PLOT, P.FIELD]
CLEAR = [(w / 2 + 1.5, q) for _, w, q in P.WALKS] + [(5.5, q) for q in P.DRIVES] + [(w, q) for w, (n, _, q) in zip((11.0, 6.5, 6.5, 11.0, 6.5), NEAR["roads"])] + [(3.5, q) for q in NEAR["path"]]


def trees():
    """The oaks where the drawing has them: (x, z, metres of crown)."""
    out = [t for t in P.OAKS if free(t[:2], t[2] * .3)]
    return [t for t in out if SQUARE_PIECE.get(square_of(*t[:2]), 9) <= PIECE]


def woods(k):
    """The drawing's scattered trees on a square, for the game to scatter: its areas and counts, kept off every way, building and lot."""
    out = []
    for n, (b, count, r0, r1) in enumerate(WOODS):
        x0, z0, x1, z1 = max(b[0], k[0] * CELL - 50), max(b[1], k[1] * CELL - 50), min(b[2], k[0] * CELL + 50), min(b[3], k[1] * CELL + 50)
        if x1 - x0 < 1 or z1 - z0 < 1:
            continue
        here = round(count * (x1 - x0) * (z1 - z0) / ((b[2] - b[0]) * (b[3] - b[1])))
        if not here:
            continue
        clear = []
        rel = lambda x, z, r: [round(x - k[0] * CELL, 1), round(z - k[1] * CELL, 1), round(r, 1)]
        for w, q in CLEAR:
            for p in P.points(q, 2.0):
                if x0 - w - 1 < p[0] < x1 + w + 1 and z0 - w - 1 < p[1] < z1 + w + 1:
                    clear.append(rel(*p, w + 1.0))
        for q in FULL + [P.rect(PIT[0] - 9, PIT[1] - 9, PIT[0] + 9, PIT[1] + 9)]:
            for t, x, z in tiles(q, 5.0):
                if x0 - 6 < x < x1 + 1 and z0 - 6 < z < z1 + 1:
                    clear.append(rel(x + 2.5, z + 2.5, 4.0))
        clear += [rel(x, z, r + 1) for x, z, r in P.OAKS if x0 - r < x < x1 + r and z0 - r < z < z1 + r]
        out.append({"kind": "tree", "count": here, "models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [round(1.7 * r0, 1), round(1.7 * r1, 1)],
                    "area": [round(x0 - k[0] * CELL, 1), round(z0 - k[1] * CELL, 1), round(x1 - k[0] * CELL, 1), round(z1 - k[1] * CELL, 1)], "gap": round(1.0 * (r0 + r1) / 2, 1), "seed": 1936 + n, "clear": clear})
    return out


def things():
    """Street things, one draw a kind a square: [id, x, z, turn, the piece it comes with]."""
    out = [["base:bus_shelter", *t, n] for t, n in zip(SHELTERS, (1, 3))]
    out += [["base:bike_rack", -3052 + 2.0 + i * 4.0, 7813.6, 0, 2] for i in range(5)]
    out += [["base:bench", PIT[0] + 6.2 * math.cos(i * .7), PIT[1] + 6.2 * math.sin(i * .7), 270 - math.degrees(i * .7), 3] for i in range(9)]
    fence = P.YARD + P.YARD[:1]
    for a, b in zip(fence, fence[1:]):                            # the yard's fence, where the drawing has it: not at a gate, nor behind the buildings
        run = []
        for p in P.points([a, b], .25)[:-1] + [b, None]:
            if p is not None and min(math.dist(p, g) for g in P.GATES) > 6.5 and not (p[1] > 7647.9 and p[0] < -2727) and not (p[0] < -2720 and 7649 < p[1] < 7690):
                run.append(p)
                continue
            L = math.dist(run[0], run[-1]) if len(run) > 1 else 0
            if L > 2:
                n, (x0, z0), (x1, z1) = max(1, math.ceil(L / 10.55)), run[0], run[-1]      # (a panel is 10 m: up to half a metre open between two, which nobody fits through)
                past = n > 1 and (10.0 * n - L) / (n - 1) > MOST_OVER      # (squeezed in, two would stand through each other: end to end from the run's start, on past its end toward the workshops, where nothing joins it)
                if past and b == P.YARD[0] and math.dist(run[-1], b) < .3:      # (the west side ends at the corner where the south side starts: laid from that corner, and past its open end)
                    (x0, z0), (x1, z1) = (x1, z1), (x0, z0)
                for i in range(n):
                    t = (5.0 + 10.0 * i) / L if past and BREAK != "fence" else (i + .5) / n if L > 10.0 * n else .5 if n == 1 else (5.0 + i * (L - 10.0) / (n - 1)) / L
                    out.append(["base:oxgate_yard_fence", x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, -math.degrees(math.atan2(z1 - z0, x1 - x0)), 4])
            run = []
    return [t for t in out if t[4] <= PIECE]


PROPS = [("oxgate_college_firepit", *PIT, 0, 3), ("oxgate_college_yard_things", -2745, 7610, 0, 4)]

def cars():
    out, rnd, on = [], random.Random(1936), {}
    for i, l in lots():
        n, stood = P.bays(l) // 2, 0
        for b in rnd.sample(range(2 * n), 2 * n):
            row, bay = divmod(b, n)
            x, z = l[1] + (bay + .5) * P.BAY, l[2] + P.DEEP / 2 + (P.DEEP + P.LANE) * row
            k = square_of(x, z)
            if stood < CARS_IN[i] and on.get(k, 0) < CARS_MOST:
                stood, on[k] = stood + 1, on.get(k, 0) + 1
                out.append((x, z, 180 * row, rnd.choice(CARS), rnd.choice(COLOURS)))
    return out


def lamps():
    out = []
    for n, w, q in walks():
        if n not in LIT:
            continue
        q, since, side = close(off_roads(q), 1.0), LAMP_APART / 2, 1
        for a, b in zip(q, q[1:]):
            since += math.dist(a, b)
            if since >= LAMP_APART and not in_house(b, 4.0):
                d = math.dist(a, b)
                nx, nz = (a[1] - b[1]) / d * side, (b[0] - a[0]) / d * side
                at = (b[0] + nx * (w / 2 + .6), b[1] + nz * (w / 2 + .6))
                if any(P.to_line(at, r) < w2 / 2 + .5 for _, w2, r in walks()) or any(P.to_line(at, r) < 1.1 for r in cuts()):
                    side = -side                                # (a post never stands in another walk)
                    continue
                out.append((*at, math.degrees(math.atan2(-nx, -nz))))
                since, side = 0.0, -side
    return out


# where a square's walkers go on from their own walk: along Main's north sidewalk, so that nobody is left on a patch joined to nothing (tools/walk_net.gd).
# The shops' go over the mile road by its zebra, straight across and no further in its lanes than 6 m; the students' path comes to meet them.
ALONG_MAIN = {(-33, 79): [(-3264.0, 7942.0), (-3253.45, 7942.0), (-3246.55, 7942.0)], (-32, 79): [(-3209.0, 7941.5), (-3226.0, 7941.5), (-3243.5, 7941.5)]}


def footway(k):
    """The line people walk up and down on a square: its longest walk there, and on along Main where that joins it to the next."""
    best = []
    mine = lambda p: square_of(*p) == k and not in_house(p, 1.0)
    for n, w, q in walks():
        got = []
        for p in close(off_roads(q), 4.0) + [None]:
            if p is not None and mine(p):
                got.append(p)
                continue
            if len(got) > len(best):
                best = got
            got = []
    if len(best) < 4:
        return []
    best = best[::2] + [best[-1]] * (len(best) % 2 == 0)
    if PIECE >= 5 and k in ALONG_MAIN:
        best = [p for p in best if p[1] <= ALONG_MAIN[k][0][1]] + ALONG_MAIN[k]
    return best + best[-2:0:-1]                              # (a path is walked round and round: there, and back the same way)


# ---- the scenes ---------------------------------------------------------------------------------------------------------------------
def put(deg, x, z, y=0.0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    c, s = round(c, 5) + 0.0, round(s, 5) + 0.0
    return "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (c, s, -s + 0.0, c, round(x, 2), y, round(z, 2))


def name_of(k):
    return "oxgate_college_%s%d" % (LETTERS[k[0]], k[1] - 75)


def scenes():
    sheet, all_cars, all_trees, all_lamps, all_things = laid(), cars(), trees(), lamps(), things()
    out = {}
    for k, need in SQUARE_PIECE.items():
        if need > PIECE:
            continue
        ox, oz = k[0] * CELL, k[1] * CELL
        here = lambda x, z: square_of(x, z) == k
        rel = lambda x, z: (x - ox, z - oz)
        oaks = [t for t in all_trees if here(*t[:2])]
        scatter = [{"kind": "tree", "count": 1, "models": ["models/tree_oak.glb"], "leaves": [["#5a8a4c", "#66944f", "#4f7e45"][n % 3]], "height": [round(1.55 * r, 1), round(1.55 * r + .4, 1)], "area": [round(x - ox - .1, 2), round(z - oz - .1, 2), round(x - ox + .1, 2), round(z - oz + .1, 2)],
                    "gap": .5, "seed": 70 + n, "clear": [], "anywhere": True} for n, (x, z, r) in enumerate(oaks)]
        scatter += woods(k)
        street = [[t[0], round(t[1] - ox, 2), round(t[2] - oz, 2), round(t[3] % 360, 1)] for t in all_things if here(t[1], t[2])]
        props = [p for p in PROPS if p[4] <= PIECE and here(p[1], p[2])]
        more = {"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter, "street_things": street, "street_mix": False}
        mine = [m for m in houses() if here(*P.B[m][:2])]
        parked = [c for c in all_cars if here(c[0], c[1])]
        lit = [l for l in all_lamps if here(l[0], l[1])]
        paint = []
        for _, l in lots():
            q = cut_box(P.rect(l[1] - 1, l[2] - 1, l[3] + 1, P.box(l)[2][1] + 1), ox - 50, oz - 50, ox + 50, oz + 50)
            if q:
                xs, zs = [p[0] - ox for p in q], [p[1] - oz for p in q]
                paint.append(("Lot%d" % (len(paint) + 1), min(xs), min(zs), max(xs), max(zs), ASPHALT))
        foot = footway(k)
        flat = sheet.get(k, {})
        o = ["[gd_scene format=3]", ""]
        o += ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ["block"] + ["paint"] * bool(paint) + ["spawn"] * bool(parked) + ["lamp"] * bool(lit)]
        o += ['[ext_resource type="Script" path="res://mods/base/ways/laid_ground.gd" id="laid"]'] * bool(flat)
        o += ['[ext_resource type="PackedScene" path="res://mods/base/models/oxgate_college_%s.glb" id="%s"]' % (m, m) for m in mine]
        o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (p[0], p[0]) for p in props]
        if foot:
            pts = ", ".join("0, 0, 0, 0, 0, 0, %s, 0, %s" % tuple(round(v, 2) for v in rel(*p)) for p in foot)
            o += ["", '[sub_resource type="Curve3D" id="pavement"]', '_data = {\n"points": PackedVector3Array(%s),\n"tilts": PackedFloat32Array(%s)\n}' % (pts, ", ".join(["0"] * len(foot))), "point_count = %d" % len(foot)]
        o += ["", '[node name="%s" type="Node3D"]' % name_of(k), 'script = ExtResource("block")', 'title = "The college, Oxgate"', "ground_color = %s" % GRASS, "more = " + json.dumps(more),
              'metadata/_about = "A square of the second college\'s ground (art/map/oxgate_campus.png). Written by tools/make_oxgate_college.py from the drawing\'s script: do not edit by hand."', ""]
        if paint:
            o += ['[node name="Paint" type="Node3D" parent="."]', ""]
            for n, x0, z0, x1, z1, c in paint:
                o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, put(0, (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', "size = Vector2(%s, %s)" % (round(x1 - x0, 2), round(z1 - z0, 2)), "color = %s" % c, ""]
        if flat:
            o += ['[node name="Laid" type="Node3D" parent="."]', 'script = ExtResource("laid")', "laid = [" + ", ".join('{\n"color": "%s",\n"lift": %s,\n"at": PackedVector2Array(%s)\n}' % (*LAID[n], ", ".join("%s, %s" % (round(x - ox, 2), round(z - oz, 2)) for x, z in flat[n])) for n in LAID if n in flat) + "]", ""]
        if mine or props:
            o += ['[node name="Buildings" type="Node3D" parent="."]', ""]
            for m in mine:
                x, z, t, _ = P.B[m]
                o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (m.title().replace("_", ""), m), put(t, x - ox, z - oz), 'metadata/pad = "%s"' % m, "metadata/height = %s" % HEIGHT[m], "metadata/walk_in = true", ""]
            for p in props:
                o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (p[0].replace("oxgate_college_", "").title().replace("_", ""), p[0]), put(p[3], p[1] - ox, p[2] - oz), "metadata/pad = false", ""]
        if lit:
            o += ['[node name="Lamps" type="Node3D" parent="."]', ""]
            for n, (x, z, t) in enumerate(lit):
                o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (n + 1), put(t, x - ox, z - oz), 'script = ExtResource("lamp")', ""]
        if parked:
            o += ['[node name="Vehicles" type="Node3D" parent="."]', ""]
            for n, (x, z, t, thing, c) in enumerate(parked):
                o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), put(t, x - ox, z - oz, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, "use_color = true", "color = %s" % c, ""]
        if foot:
            o += ['[node name="Pavement" type="Path3D" parent="."]', 'curve = SubResource("pavement")', ""]
        out[k] = ("\n".join(o), {"laid": sum(len(v) for v in flat.values()) // 3, "buildings": mine, "cars": len(parked), "oaks": len(oaks), "woods": sum(w["count"] for w in scatter[len(oaks):]), "things": len(street), "lamps": len(lit), "paint": len(paint), "walked": len(foot)})
    return out


def cells():
    """The map's cells for the college's squares (tools/make_region.py)."""
    return [{"at": list(k), "block": "base:" + name_of(k)} for k, need in SQUARE_PIECE.items() if need <= PIECE]


# the other doors that stand open in the models (art/oxgate_college_*.py), with no walk of their own on the drawing: the house, the door's middle, which way is in
MORE_DOORS = {"hall_east": ("main_hall", 28.4, 15.0, 0, -1), "assembly_out": ("main_hall", -17.6, -14.9, 0, 1), "shops_west": ("shops", -14.0, 12.5, 0, -1), "shops_middle": ("shops", 0.6, 12.5, 0, -1),
              "students_hall_east": ("library", 28.0, 17.1, 0, -1), "dorm_north_front": ("dorm_north", 1.3, 8.0, 0, -1), "hangar_side": ("workshops", -15.0, 20.0, 0, -1), "carpentry": ("workshops", 40.4, 20.0, 0, -1)}
INSIDE = 3.0                                                # m past the wall's outer face that a door is walked to


def face(m, x, z, dx, dz):
    """How far in from (x, z) the wall stands that a door is in, off the model's own solid: the first solid thing at a person's head
    1.1 to 2.1 m to each side of the door's middle, on the side where that is further in; -1 if the way straight in is no deeper than that."""
    tris = [[p for p in t if not isinstance(p, (str, int, float))][-3:] for t in oxgate_painted.model("oxgate_college_" + m)["solid"]]

    def ahead(off, y):
        """The first thing met going in, `off` metres to one side of the door's middle."""
        o, best = (x + off * abs(dz), z + off * abs(dx)), 99.0
        for t in tris:
            q = [(p[0] - o[0], p[1] - y, p[2] - o[1]) for p in t]
            side = [(p[0] * abs(dz) + p[2] * abs(dx), p[1], p[0] * dx + p[2] * dz) for p in q]      # (across, up, in)
            (a, b, _), (c, d, _), (e, f, _) = side
            det = (c - a) * (f - b) - (e - a) * (d - b)
            if abs(det) < 1e-9:
                continue
            u, v = (-a * (f - b) + b * (e - a)) / det, (-(c - a) * b + (d - b) * a) / det
            if u >= 0 and v >= 0 and u + v <= 1:
                deep = side[0][2] + u * (side[1][2] - side[0][2]) + v * (side[2][2] - side[0][2])
                best = min(best, deep) if deep > 0 else best
        return best
    straight = ahead(0.0, 1.6)
    sides = [min(ahead(k * off, 1.6) for off in (1.1, 1.4, 1.7, 2.1)) for k in (-1, 1)]      # (a wall in front of the door on one side alone is another building's)
    return round(max((b for b in sides if b < straight - 1.0), default=-1.0), 2)


@functools.lru_cache(1)
def ways_in():
    """Every door walked: {its name: [house, the line in the model's metres, how far in the wall's outer face is on it, or None for steps]}."""
    out = {}
    for d in doors():
        x, z, dx, dz, far = SILL[d]
        at = face(HOUSE_OF[d], x, z, dx, dz) if d not in STEPS and not d.startswith("pass") else None
        to = far + 10.0 if d.startswith("pass") else (at if at is not None else far) + INSIDE - (3.0 if BREAK == "sill" else 0.0)
        out[d] = [HOUSE_OF[d], STEPS.get(d) or [(x + dx * t, z + dz * t) for t in (-.4, to)], at]
    for d, (m, x, z, dx, dz) in MORE_DOORS.items():
        if m in houses():
            at = face(m, x - dx, z - dz, dx, dz) - 1.0
            out[d] = [m, [(x + dx * t, z + dz * t) for t in (at - 1.5, at + INSIDE)], at]
    return out


def record():
    """What tools/oxgate_college.gd walks and drives in the game: every way as built, and the way in at every door to 3 m past the wall it is in."""
    ins = {d: [P.at(m, *p) for p in q] for d, (m, q, _) in ways_in().items()}
    line = lambda q: [[round(x, 2), round(z, 2)] for x, z in q]
    outside = lambda q: [p for p in close(q, 1.0) if not in_house(p, -.1)]
    return {"_about": "Written by tools/make_oxgate_college.py for tools/oxgate_college.gd: the college's ways as built, world metres.", "piece": PIECE, "squares": [list(k) for k, n in SQUARE_PIECE.items() if n <= PIECE], "houses": [m.title().replace("_", "") for m in houses()],
            "walks": {n: line(outside(off_roads(q))) for n, _, q in walks()}, "cuts": [line(outside(off_roads(q))) for q in cuts()], "doors": {d: {"square": list(square_of(*P.B[ways_in()[d][0]][:2])), "line": line(q)} for d, q in ins.items()}, "drives": [line(close(off_roads(q, 2.0), 1.0)) for q in drives()], "truck": line(TRUCK_WAY) if PIECE >= 4 else []}


def main():
    made = scenes()
    BREAK or json.dump(record(), open(os.path.join(HERE, "oxgate_college_ways.json"), "w", encoding="utf-8", newline="\n"), separators=(",", ":"))
    bad = []
    for k, (text, holds) in made.items():
        BREAK or open(os.path.join(OUT, name_of(k) + ".tscn"), "w", encoding="utf-8", newline="\n").write(text)
        print("  %-20s %-10s %s" % (name_of(k), k, ", ".join("%s %s" % (n, v) for n, v in holds.items() if v)))
        if holds["paint"] > 40 or holds["cars"] > CARS_MOST:
            bad.append("%s: too much paint or too many cars" % name_of(k))
    for n, w, q in walks():                                  # no end in the air: at a door, on a road's pavement or on another walk
        for e in (q[0], q[-1]):
            near = min([math.dist(e, d) for d in P.DOOR.values()] + [P.to_line(e, r) - w2 / 2 for m, w2, r in walks() if m != n] + [P.to_line(e, line) - reach(e) for line, reach in road_lines()]
                       + [P.to_line(e, q2) for q2 in cuts()] + [P.to_line(e, P.box(l) + P.box(l)[:1]) - 1.5 for _, l in lots()] + [P.to_line(e, q2) - 3.0 for q2 in drives()])
            if near > (.6 if BREAK != "air" else -9.0):
                bad.append("%s ends in the air at %s" % (n, (round(e[0]), round(e[1]))))
    road = [tuple(p) for p in ways()[0]["run"]]
    for n, q in [(m, P.foot(m)) for m in houses()] + [("%s' lot" % l[0], P.box(l)) for _, l in lots()]:
        near = min(P.to_line(p, road) for p in P.points(q + q[:1], .5)) - (7.0 if BREAK != "road" else 60.0)
        if near < 0:
            bad.append("%s stands %.1f m into the road's room" % (n, -near))
    for i, q in enumerate(drives()):                        # a drive that comes to a road reaches its edge, over its whole width
        for e, d in ((off_roads(q, 2.0)[0], 0), (off_roads(q, 2.0)[-1], -1)):
            near = min((P.to_line(e, line) - reach(e) for line, reach in road_lines()), default=99.0)
            own = PIECE >= 4 and i == len(drives()) - 1 and d == 0      # (the last of Main Street East starts on the road's own bend: it runs on from the road, it does not come to it)
            if near < 9.0 and not own:
                line = off_roads(q, 2.0)
                f = line[1 if d == 0 else -2]                     # (the place before the end: which way the drive runs into the road)
                long = math.dist(e, f)
                for side in (-3.0, 3.0):                          # both corners of the drive as it is laid, 6 m wide, not its middle alone
                    c = (e[0] - (f[1] - e[1]) / long * side, e[1] + (f[0] - e[0]) / long * side)
                    short = min(P.to_line(c, way) - reach(c) for way, reach in road_lines())
                    if short > .05:
                        bad.append("drive %d stops %.1f m short of the road at (%d, %d)" % (i, short, *c))
    for d, (m, q, at) in ways_in().items():                 # a door's walk goes on into the room
        if at is not None and (at < 0 or math.dist(q[0], q[-1]) - (.4 if d in SILL else 1.5 - at) - at < INSIDE - .05):
            bad.append("the way in at %s ends in its doorway, or has no wall beside it (%.1f m)" % (d, at))
    for g, x, z, _, need in PROPS:                          # what stands in the yard stands on its gravel, each thing by itself
        if g == "oxgate_college_yard_things" and need <= PIECE:
            under = land().at((x, z)) - LAID["gravel"][1] + (.05 if BREAK == "yard" else 0.0)
            for lo, hi in oxgate_painted.lumps(oxgate_painted.model(g)["solid"]):
                off = lo[1] + under - land().at((x + (lo[0] + hi[0]) / 2, z + (lo[2] + hi[2]) / 2))
                if off < .5 and min(abs(off - own) for own in (0.0, .1, .21)) > .025:      # (a trailer's axles are 0.1 m up, the timber 0.2 on its bearers)
                    bad.append("a thing in the yard at (%d, %d) stands %.2f m off the gravel" % (x + lo[0], z + lo[2], off))
    panels = [t for t in things() if t[0] == "base:oxgate_yard_fence"]
    double = [(round(a[1]), round(a[2])) for n, a in enumerate(panels) for b in panels[n + 1:] if a[3] == b[3] and math.dist(a[1:3], b[1:3]) < (10.0 - MOST_OVER - .01 if BREAK != "double" else 11.0)
              and abs((b[1] - a[1]) * math.sin(math.radians(a[3])) + (b[2] - a[2]) * math.cos(math.radians(a[3]))) < 1.0]
    bad += ["two panels of the yard's fence stand in one place at %s" % (c,) for c in double]
    posts = []                                              # (the game's marker posts: 4.5 m each side of a country road's places)
    for p, q, r in zip(road, road[1:], road[2:]):
        if q[0] > -2990 or q[1] < 7800:
            d = math.dist(p, r)
            posts += [(q[0] + (r[1] - p[1]) / d * f, q[1] - (r[0] - p[0]) / d * f) for f in (-4.5, 4.5)]
    if BREAK == "mouth":
        posts.append((-2951.7, 7587.1))
    for n, w, q in walks() + [("drive %d" % i, 5.0, q) for i, q in enumerate(drives())] + ([("the truck's way", 4.2, TRUCK_WAY)] if PIECE >= 4 else []):
        bad += ["a marker post stands in %s at (%.1f, %.1f)" % (n, *c) for c in posts if P.to_line(c, q) < w / 2 + .3]
    lights = json.load(open(os.path.join(ROOT, "mods", "base", "painted.json"), encoding="utf-8"))["models"]     # (tools/make_painted_json.py --add puts them there)
    bad += ["%s has no windows in mods/base/painted.json: dark at night" % g for m in houses() for g in ("oxgate_college_" + m, "oxgate_college_%s_far" % m)
            if BREAK == "dark" or not lights.get(g, {}).get("lit", {}).get("windows")]
    if PIECE >= 5:                                           # Main's crossing: striped curb to curb, nothing standing on it, the path comes to it
        x, w, z0, z1 = MAIN_CROSSING
        on = lambda p, grow=0.0: x - w / 2 - grow <= p[0] <= x + w / 2 + grow and z0 - grow <= p[1] <= z1 + grow
        paint = [p for p in ([] if BREAK == "zebra" else laid().get(MAIN_SQUARE, {}).get("stripe", [])) if on(p, .01)]
        bars = sorted({(round(min(p[1] for p in t), 2), round(max(p[1] for p in t), 2)) for t in zip(paint[::3], paint[1::3], paint[2::3])})
        if BREAK == "bars":
            bars = bars[:1] + bars[-1:]
        gaps = [round(b[0] - a[1], 2) for a, b in zip([(0, z0)] + bars, bars + [(z1, 0)])]
        if not bars or max(gaps) > .9:
            bad.append("Main's crossing is not striped from curb to curb: %d stripes, %.2f m between two" % (len(bars), max(gaps)))
        inside = [(t[0], round(P.to_line(t[1:3], road) - .8, 1)) for t in things() if t[0] == "base:bus_shelter" and t[1] < -2990 and t[2] > 7800 and P.to_line(t[1:3], road) - .8 < 11.0]
        bad += ["%s stands on Main's sidewalk, %.1f m from its middle: its floor is the land, 0.23 m down" % t for t in inside]
        bad += ["%s stands on Main's crossing" % n for n, p in [("a lamp", l) for l in lamps()] + [(t[0], t[1:3]) for t in things()] + [("a tree", t) for t in trees()] if on(p, .5)]
        end = [e for n, _, q in walks() if n == "the students' path" for e in (off_roads(q)[0], off_roads(q)[-1])]
        if not any(math.dist(e, (x, z0)) < 6.0 for e in end):
            bad.append("the students' path does not come to Main's crossing: its ends %s" % [(round(e[0], 1), round(e[1], 1)) for e in end])
    print("  squares %d, buildings %d, homes 0, parking %d bays" % (len(made), len(houses()), sum(P.bays(l) for _, l in lots())))
    print("  cars parked: %d; piece %d of 5" % (len(cars()), PIECE))
    print("OXGATE_COLLEGE_BLOCKS: %s" % ("PASS" if not bad else "FAIL (%s)" % "; ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
