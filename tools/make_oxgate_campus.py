"""Oxgate's university, the row that faces the town: six squares, Sixth Street to Eleventh, Elm's old line to University Avenue.

What stands where is the signed drawing's, tools/plan_oxgate_university.py (art/map/plan_oxgate_university.svg): Old Main at the head
of College Avenue, the president's house and the chapel either side of it, the student union, two lecture halls, a dormitory and
the dining hall, then the fire house and the houses let to students between Tenth and Eleventh. No car crosses the campus: its
streets stop at University Avenue and go on as walks. The quad behind Old Main is the next row, and not built yet.

It is written by tools/make_oxgate_county.py's hand; what is this piece's own is here.

    python tools/make_oxgate_campus.py          writes the squares and their checks: OXGATE_CAMPUS: PASS or FAIL
    --break=axis | overlap | drive | door | cell | street | gap | posts | reach      made faults: each must FAIL, and nothing is written

New squares: tools/make_region.py first, then this. The words on the halls' own blank stone boards are art/oxgate_campus_signs.py's,
from BOARDS here.

A square is 100 m, its own metres run x east and z south from its middle. Old Main stands across the line between two of them,
on College Avenue's middle; it belongs to the eastern one.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_university as PLAN                       # noqa: E402

_spec = importlib.util.spec_from_file_location("oxgate_campus_hand", os.path.join(HERE, "make_oxgate_county.py"))
C = importlib.util.module_from_spec(_spec)                  # a copy of that tool, holding these squares in place of its own
_spec.loader.exec_module(C)
D, M, BREAK, LOT, KERB = C.D, C.M, C.BREAK, C.LOT, C.KERB

PRESIDENT, MAIN, UNION, LECTURES, DORMS, TENTH = [(x, 78) for x in range(-72, -66)]
SQUARES = {"oxgate_campus_%d_%d" % (-i, j): (i, j) for i, j in (PRESIDENT, MAIN, UNION, LECTURES, DORMS, TENTH)}
TITLES = {PRESIDENT: "The president's house", MAIN: "Old Main", UNION: "The student union", LECTURES: "The lecture halls", DORMS: "Prairie Hall and the dining hall", TENTH: "Tenth Street at the university"}
# The words on the halls' blank stone: model -> [(x, y, z out from its middle, how wide, how tall, style, face, tint, the words, a second line)].
BOARDS = {"oxgate_old_main_boards": [(0, 5.25, 20.12, 5.0, .54, "plain", "roman", "brown", "Oxgate University", "")],
          "oxgate_president_boards": [(0, 8.74, 27.69, 5.3, .62, "plain", "light", "navy", "Office of the President", "")],
          "oxgate_chapel_boards": [(0, 6.30, 27.64, 6.6, .70, "plain", "roman", "brown", "University Chapel", "")],
          "oxgate_union_boards": [(0, 5.55, 39.14, 10.8, .92, "plain", "slab", "red", "Student Union", "")],
          "oxgate_agronomy_boards": [(0, 5.45, 16.14, 9.8, .82, "plain", "roman", "green", "Agronomy Hall", "")],
          "oxgate_rhetoric_boards": [(0, 5.45, 16.14, 9.8, .82, "plain", "roman", "navy", "Rhetoric Hall", "")],
          "oxgate_prairie_boards": [(0, 3.32, 12.76, 5.0, .54, "plain", "slab", "brown", "Prairie Hall", "")],
          "oxgate_dining_boards": [(-8, 5.45, 17.14, 10.8, .88, "plain", "slab", "green", "Dining Hall", "")],
          "oxgate_fire2_boards": [(-2.7, 10.48, 11.14, 8.4, .72, "gilt", "slab", "red", "Oxgate Fire House No. 2", "")]}
# Houses let to students: (model, from its middle to its front, its height, how far back, its middle, which street it faces, who).
LET = [("kit_foursquare", 8.5, 10.1, 4.6, -32.4, "n", "seven sophomores and a drum kit"), ("kit_bungalow", 7.0, 7.7, 6.2, -19.4, "n", "the debate team, nobody speaking"),
       ("kit_gable_cottage", 8.1, 8.1, 5.2, -6.6, "n", "four nurses in training, all on nights"), ("kit_foursquare", 8.5, 10.1, 6.4, 6.4, "n", "a band that has had six names"),
       ("kit_bungalow", 7.0, 7.7, 4.8, 19.6, "n", "a graduate student, year nine"), ("kit_gable_cottage", 8.1, 8.1, 6.8, 32.6, "n", "three roommates, two chairs"),
       ("kit_foursquare", 8.5, 10.1, 5.4, 13.4, "s", "the sailing club, who have no boat"), ("kit_bungalow", 7.0, 7.7, 6.0, 30.6, "s", "somebody's cousin, then his friends")]
TREES = {PRESIDENT: [(-42.0, 22.0, 11.0), (-43.5, -8.0, 13.0), (-41.0, -34.0, 10.0), (-20.0, -36.0, 12.0), (6.0, -38.0, 11.0), (8.6, -14.0, 9.5), (8.4, 12.0, 12.5), (7.2, 33.6, 10.0), (24.0, -39.0, 12.0), (44.0, -40.0, 10.5)],
         MAIN: [(-43.6, -40.0, 10.5), (-26.0, -39.0, 12.5), (-8.0, -14.0, 11.5), (-8.0, 14.0, 9.5), (-7.4, 34.0, 12.0), (24.6, -37.5, 11.0), (41.0, -24.0, 9.5), (41.4, -2.0, 12.0), (41.0, 22.0, 10.5)],
         UNION: [(-41.6, -26.0, 10.5), (-41.6, 20.0, 12.0), (41.6, -22.0, 11.5), (41.6, 24.0, 9.5)],
         LECTURES: [(-41.6, -26.0, 10.0), (-41.4, 22.0, 11.0), (41.6, -18.0, 12.0), (41.6, 26.0, 10.5), (-25.0, -3.0, 7.5), (22.0, -3.6, 7.0)],
         DORMS: [(-42.0, -16.0, 11.0), (-41.8, 26.0, 9.5), (-24.0, -.2, 6.5), (6.0, -8.4, 6.0), (26.0, -.3, 6.5)],
         TENTH: [(-1.0, 12.4, 10.0), (22.4, 9.6, 8.5), (-26.0, -9.0, 7.5), (13.0, -8.4, 9.5), (36.4, -9.4, 7.0)]}
STREET_TREES = {PRESIDENT: "s-40 s-28 s-8 s14 s36", MAIN: "s-34 s-6 s34", UNION: "s-32 s-14 s13 s31", LECTURES: "s-31 s-12 s13 s32", DORMS: "s-34 s-19 s12 s30", TENTH: "n-26 n0 n26 s8 s22 s36"}
GRID = {-72: ("Sixth", "College"), -71: ("College", "Seventh"), -70: ("Seventh", "Eighth"), -69: ("Eighth", "Ninth"), -68: ("Ninth", "Tenth"), -67: ("Tenth", "Eleventh")}
AXIS = PLAN.CX[1]                                           # College Avenue's middle, -7150

for _k, _v in {"SQUARES": SQUARES, "ROWS": {}, "TREES": TREES, "STREET_TREES": STREET_TREES, "OWN": "oxgate_campus_", "NAME": "OXGATE_CAMPUS", "SCRIPT": "tools/make_oxgate_campus.py",
               "RING": {at: False for at in SQUARES.values() if at != TENTH}, "HYDRANT": {at: 1 for at in SQUARES.values() if at != TENTH}, "HAND_ROWS": list(C.ROWS.values()),
               "CIVIC": ("OldMain", "President", "Chapel", "Union", "Agronomy", "Rhetoric", "Prairie", "Dining", "Fire"),
               "BOUNDS": {at: (-86.0, -43.0, 43.0, LOT) for at in SQUARES.values() if at != TENTH}}.items():
    setattr(C, _k, _v)
D.SQUARES, D.ROWS = SQUARES, {}
D.STREETS_X.update(GRID)
D.STREETS_Z[78] = ("Elm", "University")
cells = C.cells


def hall(q, n, g, boards, x, z, f, front, high, about, door=0.0, wide=6.0, deep=5.0, foot=None, **more):
    q["buildings"].append((n, g, x, z, f, {"pad": n, "walk_in": True, "height": high, "front": front, "deep": deep, "wide": wide, "about": about, **more}))
    q["extras"].append(("Boards" + n, boards, x, z, f))
    s = 1 if f == "s" else -1
    q["doors"].append((n, x + door * s, s))
    edge = LOT if s > 0 else 46.9                           # out to University Avenue's walk, or to Elm's
    if abs(z + s * front) < edge:
        q["lay"]("Path" + n, max(-50.0, x + door * s - 2.6), z + s * (foot or front), x + door * s + 2.6, s * edge, M.WALK)


def campus(west=True, east=True, street=""):
    """A square of the campus: grass, University Avenue's pavement, and its half of the walks along its edges."""
    q = C.new()
    lay, q_west, q_east = q["lay"], street == "w", street == "e"
    lay("PavementSouth", -KERB if q_west else -50.0, LOT, KERB if q_east else 50.0, KERB, M.WALK)
    lay("WalkElm", -39.0 if q_west else -50.0, -50.0, 39.0 if q_east else 50.0, -46.9, M.WALK)      # 3.1 m of its 6.2: a square paints no further than its edge, so the quad's row lays the rest
    if west:
        lay("WalkWest", -50.0, -46.9, -46.9, LOT, M.WALK)
    if east:
        lay("WalkEast", 46.9, -46.9, 50.0, LOT, M.WALK)
    return q


STEP = 24.8                                                 # Old Main's lowest step, out from its middle (its model's; check() measures it)
FOOT = STEP - .1 if BREAK != "gap" else 30.0                # its path runs up to there (Codex, Crucible 953: 5.2 m of grass lay between)
# Posts across the mouths of the walks, 1.5 m apart: a walker and a bicycle go between two, a car does not. The Elm walk's north half
# is the quad's row's to lay, and so are its posts.
MOUTHS = {"Seventh": [(-7050 + d, 7838.4) for d in (-3.0, -1.5, 0.0, 1.5, 3.0)], "Eighth": [(-6950 + d, 7838.4) for d in (-3.0, -1.5, 0.0, 1.5, 3.0)],
          "Ninth": [(-6850 + d, 7838.4) for d in (-3.0, -1.5, 0.0, 1.5, 3.0)],
          "Elm at Sixth": [(-7238.4, 7750 + d) for d in (0.0, 1.5, 3.0)], "Elm at Tenth": [(-6761.6, 7750 + d) for d in (0.0, 1.5, 3.0)]}


def posts(q, at):
    n = 0
    for walk, spots in MOUTHS.items():
        for k, (x, z) in enumerate(spots):
            lx, lz = x - at[0] * 100, z - at[1] * 100
            if -50.0 <= lx < 50.0 and -50.0 <= lz < 50.0 and not (BREAK == "posts" and walk == "Eighth" and k == 0)      # (an end one, whose loss leaves a gap no wider than two posts do: Codex 12:
                n += 1
                q["extras"].append(("Post%d" % n, "oxgate_campus_bollard_painted", max(lx, -49.88), max(lz, -49.88), "s"))


def benches(q, *at):
    q["things"] += [["base:bench", x, z, turn] for x, z, turn in at]


def president():
    q = campus(west=False, east=False, street="w")
    q["lay"]("PavementWest", -KERB, -50.0, -LOT, LOT, M.WALK)
    hall(q, "President", "oxgate_president_house", "oxgate_president_boards", -18.0, 2.5, "s", 27.5, 14.0, "The president's house: offices now, and one bedroom nobody mentions", wide=14.0, deep=10.0)
    q["lay"]("PathOldMain", 47.4, FOOT, 50.0, LOT, M.WALK)  # the west half of Old Main's, which stands across the line
    q["lay"]("PathGarden", -19.2, -46.9, -16.8, -25.0, M.WALK)
    benches(q, (-10.6, -43.4, 180), (12.0, -43.4, 180))
    q["lamps"] += [(-27.0, 36.6, 180), (5.0, -44.6, 0)]
    return q


def old_main():
    q = campus(west=False)
    x = -50.0 + (6.0 if BREAK == "axis" else 0.0)
    hall(q, "OldMain", "oxgate_old_main", "oxgate_old_main_boards", x, 0.0, "s", 30.0, 22.8, "Old Main, 1884: the clock is right twice a day on each of its four sides", wide=14.0, deep=14.0, stairs=True, foot=FOOT)
    hall(q, "Chapel", "oxgate_campus_chapel", "oxgate_chapel_boards", 18.0 - (20.0 if BREAK == "overlap" else 0.0), 2.5, "s", 27.5, 17.6, "The chapel: weddings booked to 2034", wide=6.0, deep=6.0)
    q["lay"]("PathGarden", 16.8, -46.9, 19.2, -25.0, M.WALK)
    q["extras"] += [("Bikes1", "kit_bike_rack", 41.4, 36.6, "s")]
    benches(q, (-14.6, 37.4, 180), (2.0, -43.4, 180), (30.0, -43.4, 180))
    q["lamps"] += [(-40.6, 37.2, 180), (6.0, 36.8, 180), (-14.0, -44.6, 0)]
    if BREAK == "door":
        q["lamps"].append((x + .3, 37.0, 180))
    return q


def union():
    q = campus()
    hall(q, "Union", "oxgate_student_union", "oxgate_union_boards", 0.0, -3.0, "s", 39.0, 14.8, "The student union: ten stools, one coffee urn, every cause there is", wide=10.0, deep=6.0)
    q["extras"] += [("Bikes%d" % (k + 1), "kit_bike_rack", x, 37.8, "s") for k, x in enumerate((-22.0, -16.4, 17.0, 22.6))]
    benches(q, (-44.6, -8.0, 90), (44.6, 6.0, -90))
    q["lamps"] += [(-44.4, 34.0, 90), (44.4, -34.0, -90)]
    return q


def lectures():
    q = campus()
    hall(q, "Agronomy", "kit_lecture_hall", "oxgate_agronomy_boards", 0.0, -26.0, "n", 16.0, 17.8, "Agronomy Hall: corn, mostly", wide=8.0, deep=5.0)
    hall(q, "Rhetoric", "kit_lecture_hall", "oxgate_rhetoric_boards", 0.0, 20.0, "s", 16.0, 17.8, "Rhetoric Hall: the argument about its roof is in year six", wide=8.0, deep=5.0)
    q["lay"]("PathCourt", -46.9, -1.4, 46.9, 1.4, M.WALK)
    q["lay"]("PathDoors", -1.8, -10.0, 1.8, 4.0, M.WALK)
    q["extras"] += [("Bikes1", "kit_bike_rack", -14.0, 3.0, "s"), ("Bikes2", "kit_bike_rack", 14.0, 3.0, "s")]
    benches(q, (-32.0, 2.6, 180), (32.0, 2.6, 180))
    q["lamps"] += [(-8.0, -3.4, 0), (44.4, 12.0, -90)]
    return q


def dorms():
    q = campus(east=False, street="e")
    lay = q["lay"]
    hall(q, "Prairie", "kit_dormitory", "oxgate_prairie_boards", 0.0, -27.0, "n", 12.6, 14.4, "Prairie Hall: four floors, one working dryer", wide=8.0, deep=5.0)
    hall(q, "Dining", "oxgate_dining_hall", "oxgate_dining_boards", 0.0, 19.0, "s", 17.0, 14.0, "The dining hall: Tuesday is what Monday was", door=-8.0, wide=22.0, deep=5.0)
    lay("PavementEast", LOT, -50.0, KERB, LOT, M.WALK)
    lay("PathCourt", -46.9, -5.0, LOT, -2.2, M.WALK)
    lay("Service", 36.2, 12.0, KERB, 17.0, M.ASPHALT)      # Tenth Street's side: the kitchen's own bay
    q["drives"] += [[[47.0, 14.5], [40.6, 14.5]]]
    q["extras"] += [("Bikes1", "kit_bike_rack", -20.0, -8.6, "s"), ("Bikes2", "kit_bike_rack", 18.0, -8.6, "s")]
    benches(q, (-32.0, -1.2, 180), (12.0, -1.2, 180))
    q["lamps"] += [(-12.0, -7.0, 0), (-44.4, 6.0, 90)]
    if BREAK == "drive":
        q["cars"].append((40.0, 14.5, "n", 1))
    return q


def tenth():
    """Tenth Street to Eleventh: the fire house at the campus's corner, and the houses let to students."""
    q = C.new()
    lay = q["lay"]
    C.alley(q, -3.8)
    hall(q, "Fire", "kit_fire_house", "oxgate_fire2_boards", -21.6, 24.4, "s", 11.0, 11.2, "Oxgate's second fire house: the students' kitchens keep it busy", door=10.4, wide=28.0, deep=4.0)
    lay("Apron", -31.4, 35.4, -16.0, KERB, M.ASPHALT)
    lay("FireYard", -36.6, -.8, -12.0, 13.4, M.ASPHALT)
    q["drives"] += [[[-28.4, 47.0], [-28.4, 36.0]], [[-20.2, 47.0], [-20.2, 36.0]]]
    q["props"] += [("Engine", "base:fire_engine", -20.2, 24.2, "s", .4, "")]
    for k, (g, front, high, lawn, x, f, who) in enumerate(LET):
        s = 1 if f == "s" else -1
        z = s * (LOT - lawn - front)
        q["buildings"].append(("Home%d" % (k + 1), g, x, z, f, {"pad": "flats", "height": high, "walk_in": True, "front": front, "about": who, "homes": 1}))
        q["doors"].append(("Home%d" % (k + 1), x, s))
        lay("Path%d" % (k + 1), x - .8, s * (LOT - lawn - .3), x + .8, s * LOT, M.WALK)
    for k, x in enumerate((-12.9, 0.0, 26.2)):              # rough pads off the alley: students' cars
        lay("Pad%d" % (k + 1), x - 1.6, -12.4, x + 1.6, -6.8, "Color(0.42, 0.4, 0.36, 1)")
    q["cars"] += [(-12.9, -9.8, "n", 4), (26.2, -9.6, "s", 2), (4.6, 2.4, "e", 5)]
    lay("PadShared", .6, -.8, 8.8, 4.0, "Color(0.42, 0.4, 0.36, 1)")
    return q


def roads():
    """Sixth Street, University Avenue to the campus's corner, for the map's "roads". The quad's row (z 77) takes it on north."""
    return [[[-72, 78], [-72, 79]]]


def with_posts(at, fill):
    def square():
        q = fill()
        posts(q, at)
        return q
    return square


C.FILL = {at: with_posts(at, fill) for at, fill in {PRESIDENT: president, MAIN: old_main, UNION: union, LECTURES: lectures, DORMS: dorms, TENTH: tenth}.items()}
_write = C.write


def write(nm, q):
    cost = _write(nm, q)
    path = os.path.join(D.OUT, nm + ".tscn")
    text = open(path, encoding="utf-8").read()
    text = text.replace('title = "%s Street, Oxgate, %s to %s"' % (("Elm",) + GRID[SQUARES[nm][0]]), 'title = "%s"' % TITLES[SQUARES[nm]])
    if SQUARES[nm] == PRESIDENT:                            # Sixth Street stops at the Elm walk until the quad's row takes it on
        text = text.replace("\nmetadata/drives = ", "\nmetadata/ends = [[-72, 78]]\nmetadata/drives = ", 1)
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return cost


C.write = write


def check():
    """The drawing first, then every square by the county's checks."""
    ok = True

    def say(name, good, note):
        nonlocal ok
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        ok = ok and good
    print("the drawing")
    want = {"oldmain": "OldMain", "president": "President", "chapel": "Chapel", "union": "Union", "lecture": ("Agronomy", "Rhetoric"), "dining": "Dining", "fire": "Fire"}
    have = {b[0]: (b[1], at[0] * 100 + b[2], at[1] * 100 + b[3]) for nm, at in SQUARES.items() for b in C.square(nm)["buildings"]}
    far = []
    for b in PLAN.layout()["buildings"]:
        xs, zs = [p[0] for p in b["poly"]], [p[1] for p in b["poly"]]
        mid = ((min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2)
        if b["label"] not in want or not 7750 < mid[1] < 7850:
            continue
        names = want[b["label"]] if isinstance(want[b["label"]], tuple) else (want[b["label"]],)
        off = min(max(abs(have[n][1] - mid[0]), abs(have[n][2] - mid[1])) for n in names)
        if off > (3.0 if b["label"] == "fire" else .6):
            far.append("%s %.1f m" % (b["label"], off))
    say("every hall is where the drawing has it", not far, "%d halls" % (len(have) - len(LET)) if not far else "%s" % far)
    g, x, z = have["OldMain"]
    say("College Avenue ends on Old Main's door", abs(x - AXIS) < .01, "x %.0f and the avenue %.0f" % (x, AXIS))
    asked = [at for at in SQUARES.values() if C.RING.get(at, True) or (BREAK == "street" and at == UNION)]
    say("no street crosses the campus", asked == [TENTH], "only %s has streets of its own" % asked)
    step = max(p[2] for t in C.WEST.oxgate_painted.model("oxgate_old_main_painted")["solid"] if any(q[1] > .1 for q in t) and max(q[1] for q in t) < .2 and any(q[0] < -2 for q in t) and any(q[0] > 2 for q in t) for p in t)
    halves = [p for nm in ("oxgate_campus_72_78", "oxgate_campus_71_78") for p in C.square(nm)["paint"] if p[0] == "PathOldMain"]
    say("Old Main's path runs up to its first step", len(halves) == 2 and all(p[2] <= step and p[4] == LOT for p in halves), "the step %.1f m out, the path from %s" % (step, sorted(round(p[2], 1) for p in halves)))
    stand = [(at[0] * 100 + e[2], at[1] * 100 + e[3]) for nm, at in SQUARES.items() for e in C.square(nm)["extras"] if "bollard" in e[1]]
    bad = []
    for walk, spots in MOUTHS.items():
        i = 0 if spots[0][1] == spots[-1][1] else 1
        lo, hi = {0: (min(p[0] for p in spots) - .1, max(p[0] for p in spots) + .1), 1: (7750.0, 7753.1)}[i]
        got = sorted(p[i] for p in stand if abs(p[1 - i] - spots[0][1 - i]) < .2 and lo - .2 <= p[i] <= hi + .2)
        gaps = [b - a for a, b in zip([lo] + got, got + [hi])]
        if len(got) != len(spots) or max(gaps) > 1.7 or min(gaps[1:-1]) < 1.1:
            bad.append("%s: %s" % (walk, [round(g, 1) for g in gaps]))
    say("posts keep cars off the walks", not bad, "%d posts at %d mouths, 1.5 m apart" % (len(stand), len(MOUTHS)) if not bad else "; ".join(bad))
    if not ok and not BREAK:
        print("OXGATE_CAMPUS: FAIL (the drawing)")
        return False
    good = C.check()
    if good and not ok:                                     # (the last line is the one that counts)
        print("OXGATE_CAMPUS: FAIL (the drawing)")
    return good and ok


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
