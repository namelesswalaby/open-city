"""Oxgate's library, Market Road and the shops round them: six squares, Water Street to Third, Depot to Cherry.

What stands where is the signed drawing's (tools/plan_oxgate_downtown.py), with one change agreed with the Design chat on
2026-12-22: Market Road was drawn across five streets between their corners, and the game joins roads at a corner only. It
runs at 45 degrees instead, through three corners (IN_TOWN), and there it is dressed as a town street (LOOK).

    python tools/make_oxgate_market.py          writes the squares and their checks: OXGATE_MARKET: PASS or FAIL
    --break=corner | bend | cell | mouth | overlap | road | door | lamp | dark | name | signs | country | brown       made faults: each must FAIL, and nothing is written

The names over the shops, and on the boatyard's and the chapel's own blank boards, are art/oxgate_market_signs.py's, from ROWS
and BOARDS here.

New squares, or a change of LOOK: tools/make_region.py first, then this.

A square is 100 m, its own metres run x east and z south from its middle; its lots end 39 m out, its kerbs are 43 m out.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

_spec = importlib.util.spec_from_file_location("oxgate_market_hand", os.path.join(HERE, "make_oxgate_downtown.py"))
D = importlib.util.module_from_spec(_spec)                  # a copy of that tool, holding these squares in place of its own
_spec.loader.exec_module(D)
M, P = D.M, D.oxgate_painted
BREAK, LOT, KERB = D.BREAK, D.LOT, D.KERB

OWN, NAME = "oxgate_market_", "OXGATE_MARKET"
SQUARES = {OWN + "%d_%d" % (-i, j): (i, j) for i, j in ((-80, 77), (-79, 77), (-78, 77), (-80, 78), (-79, 78), (-78, 78))}
SLANTED = ((-79, 78), (-78, 77))                            # Market Road runs across these from corner to corner (and across Main's own, (-80, 79))
D.SQUARES = SQUARES
D.STREETS_X[-78] = ("Second", "Third")

# ---- Market Road: the map's farm_town_link, from where the drawing's line is left to Water and Main ----
IN_TOWN = [[-7750.0, 7650.0], [-7850.0, 7750.0], [-7950.0, 7850.0]]                                         # from Depot and Third to Cherry and First it is a town street: curbs, sidewalks, crosswalks, and no marker posts (beyond, Main's square draws it)
LOOK = {"name": "market_road", "within": [-7850.0, 7750.0, 120.0]}      # (mods/base/ways/ways_look.json; the pieces whose middle is that near Elm and Second)
MOUTH = {"name": "country_mouth", "within": [-7731.0, 7612.0, 30.0]}        # the country road's last stretch before Third and Depot runs on through the junction, so it wears the junction's gray
WORN = [LOOK, MOUTH]                                                       # (a piece wears the first that fits it: core/districts.gd own_look)
WALK_BACK = 8.3                                             # metres from its middle to the back of its sidewalk, as that look has it
POSTS, POST_EVERY = 5.3, 50.0                               # metres from the road's middle, and along it (mods/base/ways/ways_look.json, base:marker_post)
CORNERS = {(-7750.0, 7650.0): "Depot and Third", (-7850.0, 7750.0): "Elm and Second", (-7950.0, 7850.0): "Cherry and First"}
BEND_MOST = 20.0                                            # degrees at one place of a road (tools/check_ways.py)


def road(ways):
    """Dresses Market Road as a town street between its three corners here (tools/make_region.py)."""
    next(w for w in ways if w["name"] == "farm_town_link")["look"] = WORN


def marker_posts(run):
    """Where the game stands its marker posts along a run in these squares: each side at every place, and every 50 m on from it."""
    out = []
    for (ax, az), (bx, bz) in zip(run, run[1:]):
        long = math.dist((ax, az), (bx, bz))
        ux, uz = (bx - ax) / long, (bz - az) / long
        for k in range(int(long // POST_EVERY) + 1):
            x, z = ax + ux * POST_EVERY * k, az + uz * POST_EVERY * k
            out += [(x - uz * s * POSTS, z + ux * s * POSTS) for s in (-1, 1)]
    return out


def cells():
    """The map's cells for these squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, at in sorted(SQUARES.items())]


# ---- what stands where: the lot sheet's, each shop by its middle along its street from the square's middle ----
A, B_, F, C, E, P_ = (-80, 77), (-79, 77), (-78, 77), (-80, 78), (-79, 78), (-78, 78)
# (its middle, the front, its name, its sign as art/oxgate_main_signs.py has them); "_20" and "_25" are shops that many metres deep, the rest 30.
ROWS = {
    (A, "s"): [(-10.25, "narrow_b", "Boat Upholstery", "hand:casual | Vinyl, mostly"), (-.5, "wide_c", "Tall Cakes", "script | Next door to the chapel, handy | bow"),
               (9.25, "narrow_f", "Rice & Confetti", "painted:casual | Swept up by noon | flower"), (22.25, "wide_d", "Outboard Swap", "painted:slab | Bring one, take one | anchor"), (35.25, "narrow_d_20", "Crawfish & Fries", "hand | Paper towels free | fish")],
    (B_, "n"): [(-35.25, "narrow_c", "Seed Catalogs", "plain | Spring is coming | flower"), (-25.5, "wide_d", "Scale Repair", "gilt:slab | Honest weight"), (-13.5, "wide_e", "Grain Sacks", "painted:poster | New, and used once | wheat"),
                (-3.75, "narrow", "Rail Pass Photos", "box | Do not smile"), (6, "wide_25", "Crating & Shipping", "painted:gothic | Fragile means fragile"), (18, "wide_c", "Bowling Shoes", "raised | Both feet, usually | boot"), (31.5, "corner_k", "The Caboose", "deco | Last one out, lights | mug")],
    (B_, "s"): [(-31.5, "corner_b_k", "First & Elm Cleaners", "raised:slab | In by nine | button"), (-18, "wide_c", "Ham Radio Exchange", "painted:slab | Over | bolt"), (-6, "wide_b_25", "Quilts & Batting", "script | By the yard or the story | bow"),
                (6, "wide_e", "Globes & Maps", "gilt:roman | Old borders half price | star"), (15.75, "narrow_e", "Spectacle Frames", "plain:light | You look fine | glasses"), (23.25, "narrow_d_20", "Popcorn", "painted:poster | One size, large"), (33, "wide_d", "Elm Street Drums", "box:gothic | The neighbors were asked | note")],
    (C, "n"): [(-35.25, "narrow_c", "Canoes By the Hour", "hand | Back by dark | anchor"), (-25.5, "wide_b_25", "River Insurance", "gilt | It has come up before | drop"), (-13.5, "wide_d", "Sausage House", "painted:slab | Nine kinds"),
               (-3.75, "narrow_f", "Pawn to King", "gilt:roman | Chess sets, clocks | clock"), (6, "wide_c", "Linoleum", "painted:casual | It cannot be killed"), (18, "wide_25", "Practice Pianos", "raised | By the hour, doors shut | piano"), (31.5, "corner_k", "Elm Street Fountain", "deco | One soda, two straws | cup")],
    (C, "s"): [(-31.5, "corner_b_k", "River Savings & Loan", "gilt:roman | Above the high water mark | key"), (-18, "wide_d", "Marine Radios", "box | Say again | bolt"), (-6, "wide_25", "Barbecue Grills", "painted:gothic | Lit on request"),
               (6, "wide_c", "Costume Rental", "painted:poster | Return the mustache | hat"), (20.25, "narrow_d_20", "Snow Cones", "hand:casual | All year, on principle | drop"), (31.5, "corner", "Market Road Grocery", "painted:slab | What the farmers brought | wheat")],
    (P_, "s"): [(-35.25, "narrow_d", "Bus Passes", "plain | Exact change, exact stop"), (-25.5, "wide_b_25", "Prom & Pageant", "script | Sashes while you cry | star"), (-15.75, "narrow_25", "Locksmith School", "hand | The door is the test | key"),
                (-6, "wide_e", "Swivel Chairs", "raised:slab | Sit before you sign | chair"), (6, "wide_d", "Siding & Gutters", "painted:slab | Keep the rain outside | drop"), (18, "wide_c", "Tax Returns", "box | Bring the whole drawer"), (31.5, "corner_b", "The Parking Meter", "deco | Two hours, loosely kept | mug")],
    (E, "n"): [(-33, "wide_e", "Encyclopedias", "gilt:slab | A to Z, no Q"), (-21, "wide_25", "Typewriters", "painted:gothic | No updates, ever | button"), (-9, "wide_b_25", "Book Repair", "gilt:roman | Spines a specialty | glasses")],
    (E, "w"): [(.5, "narrow_d_20", "Fresh Eggs", "hand | Today's, honest")],
    (E, "s"): [(20.25, "narrow_c", "Bookmarks & Cards", "script | Keep your place | bow"), (33, "wide_c", "Used Paperbacks", "painted:casual | The good parts are marked")],
    (E, "e"): [(-1, "narrow_c_20", "Lunch Pails", "plain | Packed or empty | cup")],
    (F, "n"): [(-33, "wide_c", "Oxgate Feed & Seed", "painted:slab | Also chicks, in spring | wheat"), (-13, "wide_d", "Work Gloves", "painted:gothic | Sold in threes"), (-3.25, "narrow_d_20", "Hot Pretzels", "hand:casual | Bring your own mustard")],
    (F, "w"): [(-2.5, "narrow_d_20", "Canning Jars", "painted:casual | Lids too")],
    (F, "s"): [(-1.55, "narrow_b_20", "Honey", "hand | From a man with bees | flower"), (13.5, "wide_b_25", "Tractor Parts", "painted:slab | Green or red | wrench"), (25.5, "wide_25", "Overalls", "raised:slab | One strap or two | button"), (35.25, "narrow", "Elm Street Barber", "gilt | He talks | scissors")],
    (F, "e"): [(0, "narrow_b_20", "Polka & Waltz Lessons", "deco | Partner supplied | note")],
}
# Not shops: (node, model, x, z, the side it looks to, what the game is told).
BIG = {
    A: [("Warehouse", "oxgate_river_warehouse", -19.0, -25.05, "n", {"pad": "shops", "height": 20.2, "walk_in": False, "about": "The river warehouse, older than the railroad"}),
        ("Boatyard", "oxgate_boatyard_store", 20.0, -25.05, "n", {"pad": "shops", "height": 16.9, "walk_in": True, "front": 11.8, "deep": 3.0, "wide": 34.0, "about": "The boatyard's store"}),
        ("Church", "oxgate_church_portico", -26.5, 25.05, "s", {"pad": "shops", "height": 11.0, "walk_in": True, "stairs": True, "front": 13.65, "deep": 9.0, "wide": 8.0, "about": "Grace Chapel on Elm"})],
    E: [("Library", "oxgate_library_painted", -.8, 21.05, "s", {"pad": "shops", "height": 11.1, "walk_in": True, "about": "The public library"})],
}
# The words on their blank boards, as tools/make_oxgate_county.py has them: model -> (the building, [(x, y, z out from its middle, how wide, how tall, style, face, tint, the words, a second line)]).
BOARDS = {"oxgate_boatyard_boards": ("Boatyard", [(0, 5.08, 11.96, 15.0, .9, "painted", "slab", "navy", "Boatyard Marine Supply", "")])}
STAND = ("Stand", "kit_farm_stand_painted", -23.0, -35.5, "n")
# Which way the alley lies off the middle (a street lamp stands there), and where its row of a dozen spaces is.
ALLEY = {A: (3.8, 18.0, -3.0), B_: (-3.8, -13.0, 6.2), C: (-3.8, 14.0, 6.2), P_: (3.8, None, None)}
CARS = {A: [(4.5, -3.0, "n", 2), (26.1, -3.0, "s", 0), (-27.0, -5.4, "e", "base:van")], B_: [(-26.5, 6.2, "n", 4), (-15.7, 6.2, "s", 1), (-7.6, 6.2, "n", 3)], C: [(3.2, 6.2, "s", 5), (19.4, 6.2, "n", 0)],
        E: [(-13.0, -11.2, "w", 3), (30.8, 10.9, "s", 1)][:1], F: [(-23.0, -22.0, "s", 2), (14.0, 11.6, "e", 4)], P_: []}
LOT_CARS = [(0, 6, 1, 0), (1, 15, 4, 1), (2, 3, 0, 0), (2, 18, 2, 1), (3, 10, 5, 0), (3, 21, 3, 1)]
TREES = {A: [(-16.0, 34.5, 7.5), (-37.2, 13.0, 9.0), (-15.8, 13.5, 6.0)], B_: [], C: [], P_: [],
         E: [(6.0, -34.0, 11.0), (15.5, -30.5, 8.0), (3.5, -20.0, 9.5), (-34.5, 14.0, 10.5), (-24.0, 11.0, 7.0), (-36.5, 23.5, 8.5), (35.5, -11.5, 9.0), (27.0, -14.0, 6.5)],
         F: [(6.5, -32.5, 9.0), (18.0, -34.0, 7.5), (9.0, -23.0, 6.0), (-34.0, 14.5, 8.5), (-26.0, 13.0, 11.0), (-37.0, 21.5, 7.0), (35.0, -14.5, 10.0), (24.5, -12.0, 7.0)]}
THINGS = {A: [["base:bench", -15.4, 27.6, -90], ["base:bin", -16.6, 36.9, 0]], E: [["base:bench", 1.2, -30.4, 0], ["base:bench", 11.4, -36.2, 200], ["base:bin", 3.6, -36.9, 0], ["base:bench", -30.5, 9.6, -90]],
          F: [["base:bench", 3.6, -36.4, 180], ["base:bin", 12.5, -36.8, 0]]}
STREET_TREES = {A: "n-32 n3 s-20 s17 s30", B_: "n-19 n10 s-26 s1 s28", C: "n-30 n1 n24 s-13 s14", P_: "n-18 n27 s-31 s-9 s13", E: "n-27 n-3 n20 s-25 s-12 s28", F: "n-7 n8 n24 s-26 s8 s31"}
STREETS = {(E, "w"): "First Street", (E, "e"): "Second Street", (F, "w"): "Second Street", (F, "e"): "Third Street"}
D.BIG_ONES = ("Church", "Boatyard")                         # walked into by tools/oxgate_downtown.gd; the library by its own steps (CLIMB), the warehouse by nobody
CLIMB = {E: [[[-7.0, 16.3], [1.8, 23.65], [2.8, 23.75], [6.2, 23.05]]],      # off Market Road, up the library's ten steps, in at its door and round the desk to the reading room
         A: [[[-18.9, 38.6], [-18.9, 14.75], [-20.2, 14.75], [-20.2, 25.95], [-27.5, 25.95]],      # up the chapel's ramp, back along it, in at the side door and between the pews to the aisle
             [[-36.3, 38.6], [-36.3, 19.85], [-32.5, 19.85]]]}      # and into the fellowship hall under it


def shops(at, side):
    """A row's shops as tools/make_oxgate_downtown.py has them, x0 and x1 along the street from the square's middle."""
    out = []
    first = (at[0] + 81) * 100 if side in "ns" else (at[1] - 76) * 100      # odd on the north and the east side, as on Main
    for x, front, name, sign in ROWS[(at, side)]:
        kit, deep = (front[:-3], int(front[-2:])) if front[-2:] in ("20", "25") else (front, 30)
        wide = 7.5 if kit.startswith("narrow") else 12.0 if kit.startswith("wide") else 15.0
        if BREAK == "overlap" and name == "Quilts & Batting":
            x += 2.0
        out.append({"no": int(first + 50 + x) // 2 * 2 + (side in "nw"), "name": name if BREAK != "name" or name != "Honey" else "Popcorn", "model": D.KIT + kit, "x0": x - wide / 2, "x1": x + wide / 2, "trade": "shop",
                    "front": "C" if wide == 15 else "W" if wide == 12 else "N", "deep": deep, "sign": sign})
    return out


def rows():
    """Every row of shops, for the names over them: [(the model's name, its shops, is it read from its other end, where it is)]."""
    return [("oxgate_market_signs_%d_%d%s" % (-at[0], at[1], side), shops(at, side), side in "ne", STREETS.get((at, side)) or "%s Street, %s to %s" % ((D.STREETS_Z[at[1]][side == "s"],) + D.STREETS_X[at[0]])) for at, side in sorted(ROWS)]


def spot(side, along, out):
    """A place `along` a side's street from the square's middle and `out` toward it."""
    return (along, -out) if side == "n" else (along, out) if side == "s" else (-out, along) if side == "w" else (out, along)


def square(nm):
    at = SQUARES[nm]
    q = D.new()
    lay = lambda n, x0, z0, x1, z1, c: q["paint"].append((n, min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1), c))
    tar, walk = M.ASPHALT, M.WALK
    if at in ALLEY:
        off, bx, bz = ALLEY[at]
        lay("Alley", -KERB, off - 3.1, KERB, off + 3.1, tar)
        q["alley"] = [[-45.0, off], [45.0, off]]
        if bx is not None:
            q["bays"].append(("kit_bay_row_single_12", bx, bz))
            lay("Bays", bx - 17.4, (off + 3.1) if bz > off else bz - 2.75, bx + 17.4, bz + 2.75 if bz > off else off - 3.1, tar)
    if at == A:
        lay("YardDocks", -LOT, -11.4, LOT, -5.75, tar)      # the warehouse's and the boatyard's trucks turn here
        lay("YardWest", -LOT, -5.75, .6, .7, tar)
        lay("YardSouth", -13.9, 6.9, LOT, 9.0, walk)
        lay("PathChurch", -35.6, 33.0, -17.4, LOT, walk)
        lay("PathHall", -37.3, 18.5, -35.0, LOT, walk)      # to the fellowship hall's own door, under the chapel
    elif at == B_:
        lay("YardNorth", -LOT, -9.0, LOT, -6.9, walk)
        lay("YardSouth", 4.4, -.7, LOT, 9.0, walk)
        lay("YardWest", -LOT, -.7, -30.4, 9.0, walk)
    elif at == C:
        lay("YardNorth", -LOT, -9.0, LOT, -6.9, walk)
        lay("YardSouth", -LOT, -.7, -3.4, 9.0, walk)
        lay("YardEast", 31.4, -.7, LOT, 9.0, walk)
    elif at == P_:
        h = {"paint": [], "bays": [], "cars": [], "lamps": [], "back_trees": []}
        M.lot(h, lambda n, x0, x1, a, b, c: h["paint"].append((n + "North", x0, min(-a, -b), x1, max(-a, -b), c)), -1, LOT_CARS)
        for k in ("paint", "bays", "cars", "lamps"):
            q[k] += h[k]
        q["trees"] += h["back_trees"][:0]
        lay("Walk", -LOT, -2.1, LOT, .7, walk)
        lay("YardSouth", -LOT, 6.9, LOT, 9.0, walk)
    elif at == E:
        lay("YardWay1", -KERB, -8.75, -15.0, -3.25, tar)    # in from First, behind the shops on Elm
        lay("YardNorth", -27.0, -14.0, -3.2, -8.75, tar)
        lay("YardWay2", 15.0, 3.25, KERB, 8.75, tar)        # in from Second, behind the library and the shops on Cherry
        q["drives"] = [[[-45.5, -6.0], [-17.8, -6.0]], [[45.5, 6.0], [17.8, 6.0]]]
        for k in range(8):                                  # the paving before the library's steps, up to Market Road
            z = 3.0 + 3.0 * k
            lay("PathLibrary%d" % (k + 1), -z + 6.8, z, -z + 16.8, z + 3.0, walk)
        lay("PathBench", -3.0, -LOT, 5.0, -29.4, walk)
    elif at == F:
        lay("YardFeed", -27.0, -LOT, -19.0, -9.0, walk)
        lay("YardWest", -20.0, -9.0, -10.0, 1.5, tar)
        lay("YardWay1", -KERB, 3.25, -14.2, 6.75, tar)      # in from Second, to the feed store's back
        lay("YardTurn", -20.0, 1.5, -14.2, 3.25, tar)
        lay("YardWay2", 10.0, 4.0, KERB, 9.0, tar)          # in from Third
        lay("PathBench", .6, -LOT, 7.0, -35.0, walk)
        q["drives"] = [[[-45.5, 5.0], [-22.6, 5.0]], [[45.5, 6.5], [12.8, 6.5]]]
        q["extras"].append(STAND)
    for (a, side), _ in ROWS.items():
        if a != at:
            continue
        row = shops(at, side)
        for r in row:
            x, z = spot(side, (r["x0"] + r["x1"]) / 2, LOT - r["deep"] / 2)
            q["buildings"].append(("Shop%d" % r["no"], M.model_of(dict(r, painted=False)), x, z, side, {"pad": "shops", "height": D.TALL[r["model"][len(D.KIT):]], "walk_in": True, "front": r["deep"] / 2, "about": r["name"]}))
            if side in "ns":
                q["doors"].append(("Shop%d" % r["no"], M.door_x(r, 1 if side == "n" else -1), -1 if side == "n" else 1))
                if r["deep"] < 30 and at not in SLANTED:
                    lay("Behind%d" % r["no"], r["x0"], (1 if side == "s" else -1) * 9.0, r["x1"], (1 if side == "s" else -1) * (LOT - r["deep"]), walk if r["no"] % 4 < 2 else tar)
        if side == "s":
            for k, (a_, b_) in enumerate(zip(row, row[1:])):
                if b_["x0"] - a_["x1"] > .3:
                    lay("Passage%d" % k, a_["x1"], 9.0, b_["x0"], LOT, walk)
        q["signs"].append(("oxgate_market_signs_%d_%d%s" % (-at[0], at[1], side), side))
    if at == F:
        lay("YardSouth", 7.5, 9.0, 31.5, 14.0, tar)
    for n, g, x, z, f, meta in BIG.get(at, []):
        q["buildings"].append((n, g, x, z, f, dict(meta)))
        if n in D.BIG_ONES:
            q["doors"].append((n, x + (-1.35 if n == "Church" else 8.2), -1 if f == "n" else 1))
        for b, (of, _) in BOARDS.items():
            if of == n:
                q["extras"].append((n + "Boards", b, x, z, f))
    q["cars"] += CARS[at]
    q["things"] = [list(t) for t in THINGS.get(at, [])]
    q["trees"] += TREES[at]

    def aside(x, s):                                        # the nearest place to x on that pavement that is before no door
        return next(v for d in range(40) for v in (x + d * .4, x - d * .4) if abs(v) < 39.5 and all(abs(v - dx) > 2.0 for _, dx, side in q["doors"] if side == s))
    for w in STREET_TREES[at].split():
        s = -1 if w[0] == "n" else 1
        q["trees"].append((round(aside(float(w[1:]), s), 1), 42.3 * s, 5.5 + (len(q["trees"]) * 7 % 5) * .5))
    q["things"].append(["base:hydrant", round(aside(37.0 if at == B_ else -36.2, -1), 1), -42.4, 0])
    if BREAK == "road" and at == E:
        q["trees"].append((12.0, -14.0, 7.0))
    if BREAK == "door" and at == C:
        q["trees"].append((q["doors"][2][1], -42.3, 6.0))
    if BREAK == "lamp" and at == F:
        lay("YardWay3", -KERB, -2.0, -39.0, 1.0, tar)
    return q


def write(nm, q):
    """The scene, by tools/make_oxgate_downtown.py's hand, and this piece's own additions."""
    cost = D.write(nm, q)
    path = os.path.join(D.OUT, nm + ".tscn")
    text = open(path, encoding="utf-8").read()
    text = text.replace("tools/make_oxgate_downtown.py: do not edit", "tools/make_oxgate_market.py: do not edit")
    assert text.count('"street_mix": false}') == 1
    text = text.replace('"street_mix": false}', '"street_mix": false%s}' % (', "ways_through": true' if SQUARES[nm] in SLANTED else ""))
    if SQUARES[nm] in CLIMB:
        text = text.replace("\nmetadata/alley = ", "\nmetadata/climbs = %s\nmetadata/alley = " % json.dumps(CLIMB[SQUARES[nm]]), 1)
    open(path, "w", encoding="utf-8", newline="\n").write(text)
    return cost


def check():
    bad, made = [], []

    def ok(name, good, note):
        print("  %-44s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    region = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
    print("the map")
    on_map = {(str(c["block"])[5:], tuple(c["at"])) for c in region["cells"] if str(c.get("block", "")).startswith("base:" + OWN)}
    ours = set(SQUARES.items()) - ({(OWN + "79_78", (-79, 78))} if BREAK == "cell" else set())
    ok("these squares and the map's are the same", on_map == ours, "%d" % len(ours) if on_map == ours else "%s: run tools/make_region.py" % sorted(n for n, _ in on_map ^ ours))
    hung = []                                               # the names over each row lie along its own shops' fronts
    for at, side in sorted(ROWS):
        g = "oxgate_market_signs_%d_%d%s" % (-at[0], at[1], side)
        q = D.sign_spot(side) if BREAK != "signs" else (0, LOT if side == "s" else -LOT)      # (as they first hung, 55 m off on First, Second and Third)
        t = [float(v) for v in D.M.put(side, *q).split("(")[1].split(")")[0].split(",")]
        lo, hi = D.oxgate_painted.model(g)["box"]
        ends = [(x * t[0] + z * t[2] + t[9], x * t[6] + z * t[8] + t[11]) for x in (lo[0], hi[0]) for z in (0.0, 0.3)]
        for r in shops(at, side):
            x, z = spot(side, (r["x0"] + r["x1"]) / 2, LOT)
            if not (min(e[0] for e in ends) - .6 <= x <= max(e[0] for e in ends) + .6 and min(e[1] for e in ends) - .6 <= z <= max(e[1] for e in ends) + .6):
                hung.append("%s not over %s" % (g, r["name"]))
    ok("the signs hang over their own shops", not hung, "%d rows" % len(ROWS) if not hung else "%s" % hung[:4])
    wide = [c["at"] for c in region["cells"] if isinstance(c, dict) and "at" in c and tuple(c["at"]) in SQUARES.values() and str(c.get("block"))[5:] not in SQUARES]
    ok("nobody else's block on one of them", not wide, "%s" % (wide or "none"))
    run = [list(p) for p in next(w["run"] for w in region["ways"] if w["name"] == "farm_town_link")]
    k0, k1 = ([p[:2] for p in run].index(IN_TOWN[e]) for e in (0, -1))
    if BREAK == "corner":
        run[k0 + 2] = [-7862.5, 7737.5]                         # Elm and Second missed by 18 m
    if BREAK == "bend":
        run[k0 - 1] = [-7737.5, 7575.0]
    missed = []                                             # where the road crosses the middle of a street, and is not at a corner
    for (ax, az), (bx, bz) in zip([p[:2] for p in run], [p[:2] for p in run][1:]):
        if min(az, bz) < 7550.0:
            continue
        for lines, a, b, c, d in (((-7750, -7850, -7950, -8050), ax, bx, az, bz), ((7650, 7750, 7850, 7950), az, bz, ax, bx)):
            for v in lines:
                if min(a, b) <= v <= max(a, b) and a != b:
                    o = c + (d - c) * (v - a) / (b - a)
                    if abs((o - 50) / 100 - round((o - 50) / 100)) > .001:
                        missed.append((v, round(o, 1)))
    ok("Market Road meets a street only at a corner", not missed and all(list(c) in [p[:2] for p in run] for c in CORNERS), "%s" % ", ".join(CORNERS.values()) if not missed else "it crosses at %s" % missed[:4])
    way = [math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) for a, b in zip(run, run[1:])]
    bend = max(abs(b - a) for a, b in zip(way, way[1:]))
    ok("no bend sharper than %.0f degrees" % BEND_MOST, bend <= BEND_MOST, "%.1f at most" % bend)
    alley = next((-8000 + p[1], 7900 + p[2], -8000 + p[3], 7900 + p[4]) for p in M.square("oxgate_main_15n")["paint"] if p[0] == "Alley")
    country = marker_posts([p[:2] for p in run[:k0 + 1]]) + marker_posts([p[:2] for p in run[k1:]])
    posts = country if BREAK != "mouth" else marker_posts([[-7950.0, 7850.0], [-8000.0, 7900.0], [-8050.0, 7950.0]])
    stood = [(round(x, 1), round(z, 1)) for x, z in posts if alley[0] - .5 < x < alley[2] + .5 and alley[1] - .3 < z < alley[3] + .3]
    ok("no marker post in the mouth of an alley", not stood, "%d posts along the road" % len(posts) if not stood else "at %s" % stood)
    its = [w.get("look") for w in region["ways"] if w["name"] == "farm_town_link"]
    dressed = json.load(open(os.path.join(HERE, "..", "mods", "base", "ways", "ways_look.json"), encoding="utf-8")).get(LOOK["name"], {})
    back = 7.0 / 2 + dressed.get("shoulder", 0) + dressed.get("kerb", {}).get("width", 0) + dressed.get("kerb", {}).get("pavement", 0)
    ok("in town it has curbs and sidewalks", its == [WORN] and abs(back - WALK_BACK) < .01 and BREAK != "country", "to %.1f m from its middle" % back if its == [WORN] else "the map has %s" % its)
    # What Windows showed (2027-01-01): the country road's last stretch lay brown over the middle of Third and Depot, whose ground is the town's gray.
    looks = json.load(open(os.path.join(HERE, "..", "mods", "base", "ways", "ways_look.json"), encoding="utf-8"))
    worn = its[0] if len(its) == 1 and isinstance(its[0], list) else its
    worn = [q for q in worn if q and not (BREAK == "brown" and q["name"] == MOUTH["name"])]
    gray, brown = looks[LOOK["name"]]["surface"]["color"], []
    for a, b in zip(run, run[1:]):
        name = next((q["name"] for q in worn if math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), q["within"][:2]) <= q["within"][2]), "country")
        if (k0 <= run.index(a) < k1 or b[:2] == run[k0][:2]) and looks[name]["surface"]["color"] != gray:
            brown.append((name, a[:2], b[:2]))
    ok("no brown road over the middle of a gray junction", not brown, "Third and Depot" if not brown else "%s" % brown)
    listed = json.load(open(os.path.join(HERE, "map_sections.json"), encoding="utf-8"))["carry_ways"]
    lost = [n for n in ["oxgate_main_15n"] + [n for n, at in SQUARES.items() if at in SLANTED] if "base:" + n not in listed]
    ok("the squares it crosses are listed for it", not lost, "tools/map_sections.json, carry_ways" if not lost else "not in carry_ways: %s" % lost)
    hit = lambda a, b, by=.05: min(a[2], b[2]) - max(a[0], b[0]) > by and min(a[3], b[3]) - max(a[1], b[1]) > by
    seen = {}
    for nm, at in SQUARES.items():
        q = square(nm)
        print("%s %s" % (nm, at))
        own = {}
        for (a, side), _ in ROWS.items():
            if a == at:
                for r in shops(at, side):                   # (a shop's cornice hangs over its neighbor's wall and the pavement: its own lot counts)
                    p, w = spot(side, r["x0"], LOT), spot(side, r["x1"], LOT - r["deep"])
                    own["Shop%d" % r["no"]] = (min(p[0], w[0]), min(p[1], w[1]), max(p[0], w[0]), max(p[1], w[1]))
                    seen.setdefault(r["name"], []).append(nm)
        solid = [(b[0], own.get(b[0]) or D.box(*b[1:5])) for b in q["buildings"]] + [(e[0], D.box(*e[1:5])) for e in q["extras"] if not e[0].endswith("Boards")]
        parked = [("a car", (x - (1.0 if f in "ns" else 2.4), z - (2.4 if f in "ns" else 1.0), x + (1.0 if f in "ns" else 2.4), z + (2.4 if f in "ns" else 1.0))) for x, z, f, _ in q["cars"]]
        trunks = [("a tree", (x - .3, z - .3, x + .3, z + .3)) for x, z, _ in q["trees"]]
        posts = [("a lamp", (x - .2, z - .2, x + .2, z + .2)) for x, z, _ in q["lamps"]] + [(t[0][5:], (t[1] - .5, t[2] - .5, t[1] + .5, t[2] + .5)) for t in q["things"]]
        small = [("a marker post", (x - at[0] * 100 - .15, z - at[1] * 100 - .15, x - at[0] * 100 + .15, z - at[1] * 100 + .15)) for x, z in country if abs(x - at[0] * 100) < 50 and abs(z - at[1] * 100) < 50]
        if at in SLANTED:                                   # the library is a wedge: the corners of its lot, not its box
            solid = [s for s in solid if s[0] != "Library"]
        all_ = solid + parked + trunks + posts + small
        into = [(a[0], b[0]) for i, a in enumerate(all_) for b in all_[i + 1:] if hit(a[1], b[1])]
        ok("nothing stands in anything else", not into, "%d things" % len(all_) if not into else "%s" % into[:4])
        over = [n for n, b in solid if min(b[0], b[1]) < -LOT - .3 or max(b[2], b[3]) > LOT + .3]
        ok("all of it inside its lot lines", not over, "%s" % (over[:4] or "39 m"))
        if at in SLANTED:
            near = [(round(min(abs(x + z) for x in (b[0], b[2]) for z in (b[1], b[3])) * .7071 if (b[0] + b[1]) * (b[2] + b[3]) > 0 else 0.0, 1), n) for n, b in solid + parked + trunks + posts]
            ok("Market Road runs clear", min(near)[0] >= WALK_BACK, "nothing nearer than %.1f m to its middle, off its sidewalks" % min(near)[0] if min(near)[0] >= WALK_BACK else "%s" % sorted(near)[:3])
        lanes = [p for p in q["paint"] if p[0].startswith(("Alley", "YardWay", "LotIn", "LotOut"))]
        shut = sorted({(n, p[0]) for n, b in all_ for p in lanes if hit(b, p[1:5])})
        ok("the alley and the ways in are clear", not shut and lanes, "%d of them" % len(lanes) if not shut else "%s" % shut[:4])
        lamp = [p[0] for p in q["paint"] if p[0].startswith(("Alley", "YardWay", "Lot", "Path")) and any(p[1] - .4 < x < p[3] + .4 and p[2] - .4 < z < p[4] + .4 for x, z in ((-42.6, 0), (42.6, 0), (0, -42.6), (0, 42.6)))]
        ok("no street lamp in the mouth of one", not lamp, "%s" % (lamp or "none"))
        walks = [p for p in q["paint"] if p[0].startswith(("Path", "Passage", "Walk"))]
        in_way = sorted({(n, p[0]) for n, b in solid + parked + trunks + small for p in walks if hit(b, p[1:5]) and n != "Church" and not (n == "a marker post" and p[0].startswith("PathLibrary"))})      # (that is the road's own pavement)
        ok("the paths are clear", not in_way, "%d of them" % len(walks) if not in_way else "%s" % in_way[:4])
        near = [(n, w) for n, x, s in q["doors"] for w, b in trunks + posts + small if b[1] * s > LOT - 6 and b[0] - 1.0 < x < b[2] + 1.0]
        ok("nothing stands before a door", not near, "%d doors" % len(q["doors"]) if not near else "%s" % near[:4])
        ok("at most %d parked cars" % D.CARS_MOST, len(q["cars"]) <= D.CARS_MOST, "%d" % len(q["cars"]))
        names = [p[0] for p in q["paint"]]
        ok("at most 40 painted rectangles, all named apart", len(names) <= 40 and len(set(names)) == len(names), "%d" % len(names))
        nodes = [b[0] for b in q["buildings"]]
        ok("no two shops with one number", len(set(nodes)) == len(nodes), "%d" % len(nodes) if len(set(nodes)) == len(nodes) else "%s" % sorted(n for n in set(nodes) if nodes.count(n) > 1))
        for (a, side), _ in ROWS.items():
            if a == at:
                r = shops(at, side)
                twin = [y["name"] for x, y in zip(r, r[1:]) if x["model"] == y["model"]]
                if twin:
                    ok("row %s: no two alike side by side" % side, False, "%s" % twin)
        gone = sorted({b[1] for b in q["buildings"]} | {e[1] for e in q["extras"]} | {b[0] for b in q["bays"]} | {s[0] for s in q["signs"]})
        gone = [g for g in gone if not P.has(g)]
        ok("every model is made", not gone, "%s" % (gone or "yes"))
        made.append((nm, q))
    print("all of them")
    plan = M.plan()
    taken = {f["name"] for f in plan[1]} | {f["name"] for f in plan[0].back_rows()[0]}
    import make_oxgate_county as COUNTY
    import make_oxgate_downtown as WEST
    taken |= {r[1] for t in (COUNTY, WEST) for v in t.ROWS.values() for r in v if isinstance(r, tuple)}
    again = sorted(n for n, w in seen.items() if len(w) > 1 or n in taken)
    ok("no shop's name used twice, here or in the rows round it", not again, "%d names" % len(seen) if not again else "%s" % again)
    ok("the lot sheet's 55 shops", sum(len(v) for v in ROWS.values()) == 55, "54 and the feed store")
    if not bad and not BREAK:
        cost = [write(nm, q) for nm, q in made]
        b = [b for _, q in made for b in q["buildings"]]
        print("%d squares, %d buildings (%d shops), %d marked spaces; %d triangles in %d surfaces as first made, %d in %d painted" % (len(made), len(b), sum(x[0].startswith("Shop") for x in b), sum({"kit_bay_rows": 24, "kit_bay_row_single_12": 12}[y[0]] for _, q in made for y in q["bays"]),
              sum(c[0][0] for c in cost), sum(c[0][1] for c in cost), sum(c[1][0] for c in cost), sum(c[1][1] for c in cost)))
        for n, why in P.LEFT.items():
            print("  not painted: %s, %s" % (n, why))
    if not bad:                                             # as the scenes are on disk: every painting's windows light at night, near and far
        placed = {b[1] for nm in SQUARES for b in P.buildings(P.read(nm)) if "_painted" in b[1] and not any(d in b[1] for d in D.NO_WINDOWS + ("kit_farm_stand",))}
        lights = json.load(open(os.path.join(HERE, "..", "mods", "base", "painted.json"), encoding="utf-8"))["models"]
        if BREAK == "dark":
            lights.pop("oxgate_library_painted_far")
        dark = sorted(g for p in placed for g in (p, p + "_far") if not lights.get(g, {}).get("lit", {}).get("windows"))
        ok("every painting's windows are listed", not dark and placed, "%d paintings, near and far" % len(placed) if not dark else "%s: run tools/make_painted_json.py --add" % dark)
    print("%s: %s" % (NAME, "PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
