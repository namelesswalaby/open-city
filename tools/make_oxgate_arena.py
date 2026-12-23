"""Oxgate's arena, its parking and the lumber and coal yard behind: five squares between the works' siding and Sixth Street,
Court Street to Oak's line.

What stands where is the signed drawing's, tools/plan_oxgate_quarter.py (art/map/plan_oxgate_quarter.svg): the arena with its
doors toward Main across the plaza (the plaza is Main's own square, tools/make_oxgate_main.py), its parking across Walnut Street,
the lumber yard across Poplar. Court, Walnut and Poplar Streets stop short of the track; no street crosses it here.

It is written by tools/make_oxgate_county.py's hand; what is this piece's own is here.

    python tools/make_oxgate_arena.py          writes the squares and their checks: OXGATE_ARENA: PASS or FAIL
    --break=place | overlap | drive | door | cell | track | reach      made faults: each must FAIL, and nothing is written

New squares: tools/make_region.py first, then this. The words on the arena's and the yard's own blank boards are
art/oxgate_arena_signs.py's, from BOARDS here.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan_oxgate_quarter as PLAN                          # noqa: E402
import plan_oxgate_town as TOWN                             # noqa: E402

_spec = importlib.util.spec_from_file_location("oxgate_arena_hand", os.path.join(HERE, "make_oxgate_county.py"))
C = importlib.util.module_from_spec(_spec)                  # a copy of that tool, holding these squares in place of its own
_spec.loader.exec_module(C)
D, M, BREAK, LOT, KERB = C.D, C.M, C.BREAK, C.LOT, C.KERB

ARENA, LOT_WEST, LOT_EAST, YARD_WEST, YARD = (-73, 81), (-74, 82), (-73, 82), (-74, 83), (-73, 83)
SQUARES = {"oxgate_arena_%d_%d" % (-i, j): (i, j) for i, j in (ARENA, LOT_WEST, LOT_EAST, YARD_WEST, YARD)}
TITLES = {ARENA: "Beepis Arena", LOT_WEST: "The arena's parking, by the siding", LOT_EAST: "The arena's parking", YARD_WEST: "The coal bins, by the siding", YARD: "The lumber and coal yard"}
# The words on the blank boards: model -> [(x, y, z out from its middle, how wide, how tall, style, face, tint, the words, a second line)].
BOARDS = {"oxgate_arena_boards": [(0, 7.15, 37.72, 40.0, 2.2, "raised", "slab", "red", "Beepis Arena", "")],
          "oxgate_lumber_boards": [(57.0, 3.70, -2.68, 9.8, .92, "painted", "gothic", "green", "Oxgate Lumber & Coal", "")]}
GRAVEL = "Color(0.44, 0.42, 0.38, 1)"
# Where a street stops, as the junction of the map's grid it stops at: Court, Walnut and Poplar, 34 to 87 m short of the track.
ENDS = [[-73, 81], [-73, 82], [-73, 83]]
TREES = {ARENA: [], LOT_WEST: [(-6.0, -28.0, 9.5), (5.4, -9.0, 11.0), (-12.0, 12.0, 8.0), (8.6, 31.0, 10.5), (10.2, 6.0, 7.0)],
         LOT_EAST: [(32.6, -33.0, 9.0), (33.4, -21.0, 11.0), (32.2, -9.4, 8.0), (33.6, 9.6, 10.0), (32.4, 22.0, 9.5), (33.2, 34.0, 8.0)],
         YARD_WEST: [(-18.0, -31.0, 10.0), (-30.0, 6.0, 8.5), (-14.0, 29.0, 11.5)], YARD: [(35.4, 35.0, 9.0), (-26.0, 44.0, 10.0), (-2.0, 45.0, 8.0)]}

for _k, _v in {"SQUARES": SQUARES, "ROWS": {}, "TREES": TREES, "STREET_TREES": {at: "" for at in SQUARES.values()}, "OWN": "oxgate_arena_", "NAME": "OXGATE_ARENA", "SCRIPT": "tools/make_oxgate_arena.py",
               "RING": {at: False for at in SQUARES.values()}, "HYDRANT": {}, "HAND_ROWS": list(C.ROWS.values()), "CIVIC": ("Arena",), "OPEN": ("Lumber",),
               "BOUNDS": {ARENA: (-50.8, -48.0, KERB, 48.0), LOT_EAST: (-50.0, -48.0, KERB, 48.0), YARD: (-105.0, -LOT, LOT, LOT)}}.items():
    setattr(C, _k, _v)
D.SQUARES, D.ROWS = SQUARES, {}
D.STREETS_X.update({-74: ("the siding", "the arena"), -73: ("the siding", "Sixth")})
D.STREETS_Z.update({83: ("Poplar", "Oak")})
cells = C.cells


def roads():
    """Court, Walnut and Poplar, from Sixth Street to where they stop, for the map's "roads"."""
    return [[[x, z], [-72, z]] for x, z in ENDS]


def barricades(q, z):
    """Two striped boards across a street that stops, on the half of it this square has."""
    q["extras"].append(("EndBoard%s" % ("N" if z < 0 else "S"), "kit_type3_barricade", -48.6, z, "e"))


def arena():
    """The arena fills its square: doors to the north, over Court Street to the plaza; a pavement round the other sides."""
    q = C.new()
    lay = q["lay"]
    q["walks"] = []
    x = -6.0 + (5.0 if BREAK == "place" else 0.0)
    C.civic(q, "Arena", "oxgate_arena", "oxgate_arena_boards", x, 0.0, "n", {"height": 26.8, "front": 38.0, "deep": 5.0, "wide": 26.0, "about": "Beepis Arena: hockey, high school graduations, one tractor pull a year"})
    q["doors"].append(("Arena", x, -1))
    lay("PavementNorth", -50.0, -KERB, KERB, -38.0, M.WALK)
    lay("PavementEast", 38.0, -KERB, KERB, KERB, M.WALK)
    lay("PavementSouth", -50.0, 38.0, KERB, KERB, M.WALK)
    q["walks"] += [[[x, -45.0], [x, 0.0]]]                  # in off the street, across the concourse, out on the hall's floor
    q["lamps"] += [(41.0, -33.0, -90), (41.0, 26.0, -90), (-36.0, -41.4, 0), (30.0, -41.4, 0)]
    q["things"] += [["base:bench", 40.0, z, -90] for z in (-12.0, 12.0)]
    for z in (-46.8, 46.8):
        barricades(q, z)
    if BREAK == "door":
        q["lamps"].append((x + .3, -40.2, 0))
    return q


def bays(q, x, *rows):
    """A dozen across, four rows north and four south of the middle aisle."""
    for s in rows:
        q["bays"] += [("kit_bay_row_single_12", x, 5.7 * s), ("kit_bay_rows", x, 20.5 * s), ("kit_bay_row_single_12", x, 35.3 * s)]


def lot_east():
    """The parking, two thirds of it: in from Sixth, Walnut or Poplar, trees along Sixth."""
    q = C.new()
    lay = q["lay"]
    lay("Lot", -50.0, -LOT, 27.0, LOT, M.ASPHALT)
    lay("LotIn", 27.0, -3.0, KERB, 3.0, M.ASPHALT)
    lay("PavementNorth", -50.0, -KERB, KERB, -LOT, M.WALK)
    lay("PavementSouth", -50.0, LOT, KERB, KERB, M.WALK)
    lay("PavementEast1", LOT, -KERB, KERB, -3.0, M.WALK)
    lay("PavementEast2", LOT, 3.0, KERB, KERB, M.WALK)
    lay("MouthNorth", 20.0, -KERB, 26.4, -LOT, M.ASPHALT)
    lay("MouthSouth", 20.0, LOT, 26.4, KERB, M.ASPHALT)
    for x in (-29.4, 3.0):
        bays(q, x, -1, 1)
    # Eight spaces for people who can't walk far, two to a striped aisle, in the row nearest the arena.
    lay("LotAccessible", 3.0 - 16.2, -38.0, 3.0 + 16.2, -32.6, M.BLUE)
    for k in range(4):
        x = 3.0 - 16.2 + 2.7 * (3 * k + 1)
        lay("LotAisle%d" % (k + 1), x, -38.0, x + 2.7, -32.6, M.ASPHALT)
        for n in range(3):
            lay("LotAisle%d%s" % (k + 1, "abc"[n]), x + .4 + .8 * n, -37.8, x + .7 + .8 * n, -32.8, M.LINE)
    q["drives"] += [[[47.0, 0.0], [-40.0, 0.0]], [[23.2, -47.0], [23.2, 47.0]]]
    q["lamps"] += [(-13.2, -20.5, 90), (-13.2, 20.5, 90), (19.8, -20.5, 90), (19.8, 20.5, 90)]
    q["cars"] += [(-29.4 + 2.7 * 2.5, 5.7, "n", 2), (3.0 - 2.7 * 3.5, -17.8, "s", 4), (3.0 + 2.7 * 1.5, 23.2, "n", 0), (3.0 + 2.7 * 4.5, -5.7, "s", 5)]
    for z in (-46.8, 46.8):
        barricades(q, z)
    if BREAK == "drive":
        q["cars"].append((0.0, 0.0, "e", 1))
    return q


def lot_west():
    """The last third of the parking, and grass from there to the siding's track."""
    q = C.new()
    lay = q["lay"]
    lay("Lot", 15.0, -LOT, 50.0, LOT, M.ASPHALT)
    lay("PavementNorth", 15.0, -KERB, 50.0, -LOT, M.WALK)
    lay("PavementSouth", 15.0, LOT, 50.0, KERB, M.WALK)
    bays(q, 38.2, -1, 1)
    q["drives"] += [[[48.0, 0.0], [18.6, 0.0], [18.6, 34.0]]]
    q["lamps"] += [(21.0, -20.5, 90), (21.0, 20.5, 90)]
    q["cars"] += [(38.2 - 2.7 * 1.5, 35.3, "s", 3)]
    return q


def yard():
    """The lumber and coal yard: sheds along Poplar, the office and the truck scale, in from Sixth. Its west end stands on the next square."""
    q = C.new()
    lay = q["lay"]
    q["buildings"].append(("Lumber", "oxgate_lumber_yard", -33.5 + (12.0 if BREAK == "overlap" else 0.0), 0.0, "s", {"pad": "shops", "height": 6.4, "about": "Oxgate Lumber & Coal: they still deliver coal, to one house"}))
    q["extras"].append(("BoardsLumber", "oxgate_lumber_boards", -33.5, 0.0, "s"))
    lay("PavementNorth", -50.0, -KERB, KERB, -LOT, M.WALK)
    lay("PavementEast1", LOT, -KERB, KERB, 12.0, M.WALK)
    lay("PavementEast2", LOT, 20.0, KERB, 50.0, M.WALK)
    lay("Ground", -50.0, -38.0, 38.0, 38.0, GRAVEL)
    lay("YardIn", 14.0, 12.0, KERB, 20.0, M.ASPHALT)
    lay("PathOffice", 22.0, -3.0, 25.0, 12.0, M.WALK)
    q["drives"] += [[[47.0, 16.0], [-4.0, 16.0]], [[-12.5, 36.0], [-12.5, -4.0]]]      # in from Sixth; up over the scale
    q["walks"] = [[[23.5, 14.0], [23.5, -5.4]]]             # in at the office's door, to its counter
    q["lamps"] += [(12.4, 8.0, 180), (36.4, 24.4, -90)]
    q["cars"] += [(30.6, 6.8, "n", 1), (34.0, 6.6, "s", 4)]
    q["props"] += [("Truck", "base:pickup", 2.6, 27.0, "e", .3, "")]
    return q


def yard_west():
    """The yard's coal bins stand here, on the model's own ground; then grass to the track."""
    q = C.new()
    q["lay"]("Ground", -5.0, -38.0, 50.0, 38.0, GRAVEL)
    q["lay"]("PavementNorth", -5.0, -KERB, 50.0, -LOT, M.WALK)
    return q


C.FILL = {ARENA: arena, LOT_EAST: lot_east, LOT_WEST: lot_west, YARD: yard, YARD_WEST: yard_west}
_write = C.write


def write(nm, q):
    cost = _write(nm, q)
    path = os.path.join(D.OUT, nm + ".tscn")
    text = open(path, encoding="utf-8").read()
    at = SQUARES[nm]
    old = 'title = "%s Street, Oxgate, %s to %s"' % ((D.STREETS_Z[at[1]][0],) + D.STREETS_X[at[0]])
    if old not in text:
        raise SystemExit("make_oxgate_arena: no title to change in " + nm)
    text = text.replace(old, 'title = "%s"' % TITLES[at])
    text = text.replace("\nmetadata/drives = ", "\nmetadata/ends = %s\nmetadata/walks = %s\nmetadata/drives = " % (json.dumps(ENDS), json.dumps(q.get("walks", []))), 1)
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return cost


C.write = write


def track(z):
    """Where the siding's middle is, west to east, at a place north to south."""
    return next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(TOWN.SPUR, TOWN.SPUR[1:]) if min(a[1], b[1]) <= z <= max(a[1], b[1]))


def check():
    """The drawing and the track first, then every square by the county's checks."""
    ok = True

    def say(name, good, note):
        nonlocal ok
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        ok = ok and good
    print("the drawing")
    want = {b["label"]: (min(p[0] for p in b["poly"]), min(p[1] for p in b["poly"]), max(p[0] for p in b["poly"]), max(p[1] for p in b["poly"])) for k in ("buildings", "lots") for b in PLAN.layout()[k] if b["label"] in ("arena", "arenaparking", "lumber", "lumberyard")}
    have, close = {}, []
    for nm, at in SQUARES.items():
        q = C.square(nm)
        for b in q["buildings"]:
            x0, z0, x1, z1 = D.box(b[1], b[2], b[3], b[4])
            have[b[0]] = (at[0] * 100 + x0, at[1] * 100 + z0, at[0] * 100 + x1, at[1] * 100 + z1)
        lot = [p for p in q["paint"] if p[0] == "Lot"]
        for p in lot:
            have[at] = tuple(v + at[n % 2] * 100 for n, v in enumerate(p[1:5]))
        for n, x, z in [(b[0],) + ((x0, z) if b[0] else ()) for b in q["buildings"] for x0, z0, x1, z1 in [D.box(b[1], b[2], b[3], b[4])] for z in (z0, z1)] + [(p[0], p[1], z) for p in q["paint"] for z in (p[2], p[4])]:
            gap = at[0] * 100 + x - track(at[1] * 100 + z) - (TOWN_HALF + (30.0 if BREAK == "track" else 0.0))
            close.append((round(gap, 1), n))
    a, b = have["Arena"], want["arena"]
    say("the arena is where the drawing has it", max(abs((a[0] + a[2] - b[0] - b[2]) / 2), abs((a[1] + a[3] - b[1] - b[3]) / 2)) < .6, "%.0f to %.0f, %.0f to %.0f" % a)
    a, b = have["Lumber"], (want["lumberyard"][0], want["lumberyard"][1], want["lumber"][2], want["lumberyard"][3])
    say("the lumber yard is within the drawing's", all(v >= -.6 for v in (a[0] - b[0], a[1] - b[1], b[2] - a[2], b[3] - a[3])), "%.0f to %.0f, %.0f to %.0f" % a)
    a, b = [have[LOT_WEST], have[LOT_EAST]], want["arenaparking"]
    say("so is the parking", all(p[0] >= b[0] - .1 and p[1] >= b[1] - .1 and p[2] <= b[2] + .1 and p[3] <= b[3] + .1 for p in a) and a[0][2] == a[1][0], "%.0f to %.0f" % (a[0][0], a[1][2]))
    say("clear of the siding's track", min(close)[0] > 20.0, "%.1f m at the nearest, %s" % min(close))
    good = C.check()
    if good and not ok:                                     # (the last line is the one that counts)
        print("OXGATE_ARENA: FAIL (the drawing)")
    return good and ok


TOWN_HALF = 3.0                                             # half the siding's own ground

if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
