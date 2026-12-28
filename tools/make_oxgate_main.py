"""Oxgate's Main Street west of the highway, a block at a time (docs/towns/oxgate_slice.md, piece C).

A block is the two squares either side of Main between two side streets. What the plan says about it is read from the plan
(tools/plan_oxgate_slice.py: the fronts, the trees, the kerb parking), so the street and the drawing walaby agreed cannot
drift apart. What the plan leaves open is in the block's own file, tools/oxgate_blocks/b<n>.py: how deep its shops are, who
lives behind and in what, where they park, what is in the yards. No two blocks are the same and the two sides of one are not
alike, on purpose (walaby, 2026-12-22, on symmetry). Block 1 is by the highway; they count west, a hundred metres each.

    python tools/make_oxgate_main.py             writes the squares and checks them: OXGATE_MAIN: PASS or FAIL
    --break=block | cars | gap | twin | door | alley | shed | lamp | nosign | mirror   made faults in block 1, each must FAIL (nothing is written)
    --no-glass                                   solid shop fronts, as before the glass ones: it must FAIL

A square is 100 m; its kerbs are 43 m from its middle and its pavements 4 m wide. The shops' names are lettered by
art/oxgate_main_signs.py, Main's crosswalks and parking marks painted by art/oxgate_main_marks.py, and the shops that are
not the kit's 30 m deep built by art/oxgate_shops_short.py: all three read this file.

From Mill Street west the back halves are shops too, on Cherry and Court Streets and facing the green, and some of Main's own
buildings are bigger than a shop: the bank tower, the movie palace, the Beepis head office. Those are BIG below.
"""
import functools
import glob
import itertools
import json
import os
import random
import runpy
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "mods", "base", "blocks")
MODEL_DIR = os.path.join(HERE, "..", "mods", "base", "models")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
# The blocks built so far: number -> its file's names. Main's squares: name -> (square, the plan's block, side of Main).
BLOCKS = {int(os.path.basename(f)[1:-3]): runpy.run_path(f) for f in sorted(glob.glob(os.path.join(HERE, "oxgate_blocks", "b*.py")))}
SQUARES = {"oxgate_main_%d%s" % (n, s): ((b["MID"] // 100, 79 if s == "n" else 80), b["MID"], s) for n, b in sorted(BLOCKS.items()) for s in "ns"}
OF = {b["MID"]: n for n, b in BLOCKS.items()}
WEST, EAST = min(OF) - 50.0, max(OF) + 50.0
LOOK = {"name": "main_street", "within": [(WEST + EAST) / 2, 7950.0, (EAST - WEST) / 2]}     # the road's look along the blocks built: kerbs, the yellow line, crossings
CROSS = 41.0                                                # the crosswalks' middles, from the block's: in line with the side streets' pavements
KIT = "kit_shopfront_"
DEEP, LOT, KERB = 30.0, 39.0, 43.0
DEPTH = {no: d for b in BLOCKS.values() for no, d in b.get("DEEP", {}).items()}      # the shops that are not the kit's 30 m deep: number -> metres
# A home's model: (from its middle to its front wall or porch, its height).
HOME = {"kit_victorian_brick": (8.9, 12.6), "kit_victorian_frame": (8.4, 13.1), "kit_garden_flats": (7.0, 13.3), "kit_garden_flats_b": (7.1, 11.9), "kit_foursquare": (8.5, 10.1), "mill_glebe_duplex": (5.2, 6.9),
        "damhead_hillside_duplex": (5.4, 7.7), "kit_bungalow": (7.0, 7.7), "kit_cape_cod": (5.6, 8.1), "kit_gable_cottage": (8.1, 8.1), "kit_ranch_house": (5.9, 5.9), "kit_shotgun_house": (9.1, 6.2), "oxgate_fourplex": (7.0, 9.0), "oxgate_church_brick": (13.0, 45.0)}
LONG = {"kit_garden_flats": (-27.0, -9.0, 9.0, 27.0), "kit_garden_flats_b": (-24.0, 0.0, 24.0)}                  # an apartment building fills the block: its halls' doors, no yards
FAR = (0.8, 6.8)                                            # the alley past the lamps, behind a building 36 m deep
# Main's big buildings: the plan's letter -> (model, from its middle to its front wall, its middle from the front's west end, the words on its blank boards: (x, y, z out from its middle, how wide, text)).
BIG = {"H": ("oxgate_beepis_head_office", 17.9, 21.0, [(0, 22.55, 17.38, 9.6, "BEEPIS"), (0, 4.3, 17.6, 7.6, "HEAD OFFICE")]), "O": ("oxgate_office_block_1920s", 18.0, 15.0, [(-9.5, 4.55, 18.11, 5.0, "ALDRIDGE PROPERTIES"), (9.5, 4.55, 18.11, 5.0, "CAMPAIGN OFFICE"), (0, 3.48, 20.17, 3.2, "OFFICES")]),
       "B": ("oxgate_bank_tower", 17.5, 12.0, [(0, 7.36, 17.65, 11.0, "OXGATE FIRST NATIONAL")]), "T": ("oxgate_movie_palace", 17.5, 16.0, [(0, 4.5, 21.18, 12.0, "THE OXGATE")]), "F": ("kit_flatiron", 15.0, 13.0, [(-10.7, 3.96, 15.08, 2.8, "TAP")])}
# The blocks whose buildings are painted ones (walaby, 2026-12-22, of the painted hardware store: "yeah those shops look closer"): one
# block at a time, each looked at and measured against the old. --plain writes them all as they were, to measure against.
PAINTED = set(range(1, 16)) if "--plain" not in sys.argv else set()
# Real glass on the ground floor of every shop you can walk into (walaby, 2026-12-22: "Yes, all of them"); a shop to let stays painted.
# --no-glass: every window painted.
GLASS = "--no-glass" not in sys.argv
ALLEY = (-6.8, -0.8) if BREAK != "lamp" else (-3.0, 3.0)     # 6 m wide, on Main's side of the street lamps: the city stands one at the middle of every side

ASPHALT, WALK, LINE = "Color(0.24, 0.24, 0.25, 1)", "Color(0.553, 0.553, 0.533, 1)", "Color(0.86, 0.86, 0.83, 1)"
BLUE, GRASS = "Color(0.16, 0.33, 0.6, 1)", "Color(0.36, 0.42, 0.27, 1)"
TREES = {"models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"], "height": [5.0, 6.5]}
COLOURS = ["Color(0.75, 0.08, 0.1, 1)", "Color(0.15, 0.2, 0.38, 1)", "Color(0.88, 0.86, 0.8, 1)", "Color(0.55, 0.57, 0.6, 1)", "Color(0.2, 0.36, 0.22, 1)", "Color(0.62, 0.5, 0.3, 1)"]
CARS = ["base:sedan", "base:pickup", "base:sedan"]


@functools.lru_cache(1)
def plan():
    """The plan's own rows: (every front dressed, {number: model}, the furniture, the kerb bays)."""
    argv, sys.argv = sys.argv, sys.argv[:1]                 # (the plan reads its own faults from the command line)
    try:
        import plan_oxgate_slice as S
    finally:
        sys.argv = argv
    rows = S.fronts(S.NORTH, "n")[0] + S.fronts(S.SOUTH, "s")[0]
    S.dress(rows)
    things = S.furniture(rows)
    return S, rows, things, S.parking(things)


def models(rows, S, mid):
    """{number: model} for a block's shops, of the fronts that are made: no two alike side by side or facing, as few as can be two doors apart."""
    if mid == -6600:
        return {n: m for n, _, m in S.pilot(rows, mid)}
    mine = sorted((f for f in rows if f["block"] == mid and f["kind"] in "WNC"), key=lambda f: (f["side"], f["x0"]))
    stock = {k: [m for m in v if not m.endswith("*")] for k, v in S.MODELS.items()}
    stock["empty"] = ["vacant"]
    out, facing = {}, []
    for side in "ns":
        row = [f for f in mine if f["side"] == side]
        best = choose(mid, row, stock, [f["kind"] == "C" and (f["x0"] < mid) == (side == "n") for f in row], facing)
        out.update({S.number(f): m for f, m in zip(row, best)})
        facing = [(f["x0"], f["x1"], m) for f, m in zip(row, best)]
    return out


def choose(mid, row, stock, flip, facing=()):
    """The models for one row of fronts, the best of every way there is; `flip`: which corner shops are the other way round."""
    if not row:
        return []
    pools = [stock["empty"] if f["kind"] == "N" and f["trade"] == "empty" else [m + ("_k" if k else "") for m in stock[f["kind"]]] for f, k in zip(row, flip)]
    best = None
    for pick in itertools.product(*pools):
        cost = 100 * sum(a == b for a, b in zip(pick, pick[1:])) + 3 * sum(a == b for a, b in zip(pick, pick[2:])) + sum(pick.count(m) ** 2 for m in set(pick))
        cost += 20 * sum(m == g[2] and f["x0"] < g[1] and g[0] < f["x1"] for f, m in zip(row, pick) for g in facing)
        key = (cost, random.Random("%d%s" % (mid, pick)).random())
        if best is None or key < best[0]:
            best = (key, pick)
    return best[1]


def rear(mid):
    """The rows behind Main: [{"key": its letter, "side": the square, "face": the way they look, "at": the row's front wall, "shops": [as shops() has them, x0 and x1 along the row from its middle]}]."""
    S, rows, _, _ = plan()
    stock = {k: [m for m in v if not m.endswith("*")] for k, v in S.MODELS.items()}
    stock["empty"] = ["vacant"]
    mine = [f for f in S.back_rows()[0] if f["block"] == mid]
    out = []
    for key, side, face, street in (("b", "n", "n", "Cherry Street"), ("b", "s", "s", "Court Street"), ("t", "s", "e", "Fourth Street"), ("t", "s", "w", "Fifth Street")):
        row = sorted((f for f in mine if f["street"] == street), key=lambda f: f["z0"] if key == "t" else f["x0"])
        if not row:
            continue
        a, b = ("z0", "z1") if key == "t" else ("x0", "x1")
        zero = (row[0]["z0"] + row[-1]["z1"]) / 2 if key == "t" else mid
        got = choose(mid + 7, row, stock, [f["kind"] == "C" and (f["x0"] < mid) == (face == "s") for f in row])
        out.append({"key": key, "side": side, "face": face, "at": (LOT if face != "w" else -LOT, zero - 8000.0) if key == "t" else (0.0, LOT if side == "s" else -LOT),
                    "shops": [{"no": S.number(f), "name": f["name"], "model": KIT + m, "x0": f[a] - zero, "x1": f[b] - zero, "trade": f["trade"], "front": f["kind"], "deep": BLOCKS[OF[mid]].get("DEEP_B", {}).get(S.number(f), DEEP)} for f, m in zip(row, got)]})
    return out


STANDS_BACK = 17.2                                          # the point building's front from Main's shop line: clear of Market Road and of the shops on Cherry Street
# Market Road's middle on its square, corner to corner: from Water and Main to Fourth and Cherry, bent a little in the middle to pass
# between the point building and the outfitters' back wall (tools/make_region.py, LINK_LINES).
MARKET_LINE = ((-50.0, 50.0), (-5.0, -4.0), (50.0, -50.0))
MARKET = lambda z: next(ax + (z - az) / (bz - az) * (bx - ax) for (ax, az), (bx, bz) in zip(MARKET_LINE, MARKET_LINE[1:]) if z >= bz or bz == -50.0)


def off_market(x, z):
    """How far a place on Market Road's square is from the road's middle."""
    far = []
    for (ax, az), (bx, bz) in zip(MARKET_LINE, MARKET_LINE[1:]):
        t = min(1.0, max(0.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
        far.append(((x - ax - t * (bx - ax)) ** 2 + (z - az - t * (bz - az)) ** 2) ** .5)
    return min(far)


def market_foot():
    """The way people walk on Market Road's square, there and back: down the pavement by the point building, straight over the road where it comes in to Main,
    and along Main's own. The game's ring runs in the slanting road's lanes and is not used, and without this the point building's side is joined to nothing (tools/walk_net.gd)."""
    def at(z, off):                                         # `off` metres to the side of the road's middle, east being more
        dx = MARKET(z - .5) - MARKET(z + .5)
        n = (dx * dx + 1.0) ** .5
        return round(MARKET(z) + off / n, 2), round(z + dx / n * off, 2)
    line = [at(z, -5.5) for z in (-34, -19, -4, 8, 20)] + [at(30, off) for off in (-5.5, -3.45, 3.45, 5.5)] + [(-34.5, 41.0), (41.0, 41.0)]      # (6.9 m from kerb to kerb: no more than 6 m of it in the lanes)
    return line + line[-2:0:-1]


def bigs(mid, side):
    """Main's own big buildings on a square: [(node, model, x, how far in front of its middle its wall is, name, its boards, its west wall, how far it stands back)]."""
    S, rows, _, _ = plan()
    return [("Big%d" % (k + 1), BIG[f["kind"]][0], f["x0"] - mid + BIG[f["kind"]][2], BIG[f["kind"]][1], f["name"], BIG[f["kind"]][3], f["x0"] - mid, STANDS_BACK if f["kind"] == "F" else 0.0)
            for k, f in enumerate(f for f in rows if f["block"] == mid and f["side"] == side and f["kind"] in BIG)]


def shops(mid=-6600):
    """{side: [shop]}, west to east. A shop: its number, name, model, x0 and x1 from the square's middle, trade."""
    S, rows, _, _ = plan()
    model = models(rows, S, mid)
    out = {}
    for f in sorted((f for f in rows if f["block"] == mid and f["kind"] in "WNC"), key=lambda f: f["x0"]):
        out.setdefault(f["side"], []).append({"no": S.number(f), "name": f["name"], "model": KIT + model[S.number(f)], "do": f["do"], "x0": f["x0"] - mid, "x1": f["x1"] - mid, "trade": f["trade"],
                                              "front": f["kind"], "deep": DEPTH.get(S.number(f), DEEP) if BREAK != "mirror" else DEEP})
    return out


def kerb_marks(mid=-6600):
    """{side: [x of each mark across the kerb parking, from the block's middle]}: the plan's bays and the last one's end."""
    out = {}
    for x, s in plan()[3]:
        if abs(x - mid) < 50:
            out.setdefault(s, []).append(round(x - mid, 2))
    return {s: sorted(v) + [max(v) + 6.7] for s, v in out.items()}


def few(cars):
    """CARS_MOST of a square's parked cars, some at the kerb and some behind, spread along each: the bays keep their paint."""
    kerb, rest = [c for c in cars if abs(c[1]) > LOT], [c for c in cars if abs(c[1]) <= LOT]
    k = min(len(kerb), CARS_MOST - min(len(rest), CARS_MOST // 2))
    n = min(len(rest), CARS_MOST - k)
    return [kerb[int((i + .5) * len(kerb) / k)] for i in range(k)] + [rest[int((i + .5) * len(rest) / n)] for i in range(n)]


def lot(q, lay, out, cars):
    """A car park over the whole back half of a square, in by both side streets: 2 rows, 2 back to back, 2 more."""
    lay("Lot", -LOT, LOT, 2.2, LOT, ASPHALT)
    lay("LotIn", LOT, KERB, 8.6, 14.8, ASPHALT)
    lay("LotOut", -KERB, -LOT, 26.2, 32.4, ASPHALT)
    q["bays"] += [("kit_bay_row_single_12", x, v * out) for x in (-16.2, 16.2) for v in (5.7, 35.3)] + [("kit_bay_rows", x, 20.5 * out) for x in (-16.2, 16.2)]
    lay("LotAccessible", 27.0, 32.4, 2.7, 8.4, BLUE)
    for k, x in enumerate((28.4, 29.4, 30.4)):
        lay("LotAisle%d" % (k + 1), x, x + .3, 2.8, 8.3, LINE)
    rows = (5.7, 17.8, 23.2, 35.3)
    q["lamps"] += [(-35.6, 20.5 * out, 90), (0.0, 3.2 * out, 0 if out > 0 else 180), (35.6, 36.8 * out, -90)]
    q["back_trees"] += [(-36.4, 6.0 * out, 6.0), (36.2, 21.0 * out, 7.5), (-35.0, 36.4 * out, 5.0)]
    for r, n, c, turned in cars:
        q["cars"].append((-32.4 + 2.7 * (n + .5), rows[r] * out, "ns"[turned], c))


def rows_of_cars(q, x0, rows, out, cars):
    for r, n, c, turned in cars:
        q["cars"].append((x0 + 2.7 * (n + .5), rows[r] * out, "ns"[turned], c))


def lot_far(q, lay, out, cars):
    """A car park behind buildings 36 m deep: 2 rows back to back, the first off the alley, a third across an aisle, and trees along the back street."""
    lay("Lot", -LOT, LOT, 6.8, 29.7, ASPHALT)
    lay("LotIn", LOT, KERB, 17.8, 24.0, ASPHALT)
    lay("LotOut", -KERB, -LOT, 17.8, 24.0, ASPHALT)
    q["bays"] += [("kit_bay_rows", x, 12.3 * out) for x in (-16.2, 16.2)] + [("kit_bay_row_single_12", x, 26.9 * out) for x in (-16.2, 16.2)]
    lay("LotAccessible", 33.0, 38.4, 6.9, 12.3, BLUE)
    for k, x in enumerate((34.4, 35.4, 36.4)):
        lay("LotAisle%d" % (k + 1), x, x + .3, 7.0, 12.2, LINE)
    q["lamps"] += [(-35.6, 12.3 * out, 90), (0.0, 31.0 * out, 0 if out < 0 else 180), (35.6, 28.0 * out, -90)]
    rows_of_cars(q, -32.4, (9.6, 15.0, 26.9), out, cars)


def lot_half(q, lay, out, cars, x0, x1):
    """A car park cut short by the rails, in and out by its west end: a row, an aisle, 2 back to back, an aisle, a row, each of whole dozens from the west."""
    lay("Lot", x0, x1, 2.2, LOT, ASPHALT)
    lay("LotIn", -KERB, x0, 8.6, 14.8, ASPHALT)
    lay("LotOut", -KERB, x0, 26.2, 32.4, ASPHALT)
    wide = [x0 + 2.0 + 16.2 + 32.4 * k for k in range(int((x1 - x0 - 1.0) // 32.4))]
    q["bays"] += [("kit_bay_row_single_12", x, v * out) for x in wide for v in (5.7, 35.3)] + [("kit_bay_rows", x, 20.5 * out) for x in wide]
    lay("LotAccessible", x0 + 2.0, x0 + 7.4, 2.7, 8.4, BLUE)
    q["lamps"] += [(x1 - 1.0, 11.0 * out, -90), (x1 - 1.0, 30.0 * out, -90)]
    rows_of_cars(q, x0 + 2.0, (5.7, 17.8, 23.2, 35.3), out, cars)


def square(nm):
    """Everything on one square, in its own metres (+x east, +z south): a dictionary of lists."""
    _, mid, side = SQUARES[nm]
    fault = BREAK if mid == -6600 else ""
    own = BLOCKS[OF[mid]]["S" if side == "s" or fault == "mirror" else "N"]
    out = 1 if side == "s" else -1                          # away from Main
    S, rows, things, _ = plan()
    q = {"shops": shops(mid).get(side, []), "paint": [], "bays": [], "cars": [], "trees": [], "things": [], "models": [], "marks": [], "lamps": [], "back_trees": []}
    if fault == "gap":
        q["shops"][3]["x0"] += 1.5
        q["shops"][3]["x1"] += 1.5
    if fault == "twin":
        q["shops"][2]["model"] = q["shops"][1]["model"]
    face = lambda a, b: (min(a * out, b * out), max(a * out, b * out))
    lay = lambda n, x0, x1, a, b, c: q["paint"].append((n, x0, face(a, b)[0], x1, face(a, b)[1], c))
    alley = FAR if own.get("alley") == "far" else ALLEY
    lane = own.get("lane", (-KERB, KERB))                                            # where the alley runs, from its mouths: None has none
    if q["shops"] and lane:
        lay("Yards", max(-LOT, lane[0]), min(LOT, lane[1]), -9.0, alley[0], WALK)    # behind the shops, to the alley
    for s_ in q["shops"]:                                                            # and further in, behind a shorter one: tarmac to park on, or grass
        if s_["deep"] < DEEP:
            lay("Yard%d" % s_["no"], s_["x0"], s_["x1"], -LOT + s_["deep"], -9.0, WALK if s_["no"] in BLOCKS[OF[mid]].get("PAVED", ()) else ASPHALT)
    if lane:
        lay("Alley", lane[0], lane[1], alley[0], alley[1], ASPHALT)                       # over both pavements
    front, back = ("s", "n") if side == "n" else ("n", "s")
    for s_ in q["shops"]:
        s_["at"] = ((s_["x0"] + s_["x1"]) / 2, -(LOT - s_["deep"] / 2) * out, front)
    q["signs"] = [(nm.replace("oxgate_main_", "oxgate_main_signs_") if fault != "nosign" else "oxgate_main_signs_none", front, 0.0, -LOT * out)] if q["shops"] else []
    q["bigs"] = [(n, g, x, -(LOT - f - back) * out, f, name) for n, g, x, f, name, _, _, back in bigs(mid, side)]
    q["rear"] = []
    for row in rear(mid):
        if row["side"] != side:
            continue
        cx, cz = row["at"]
        for s_ in row["shops"]:
            m, d = (s_["x0"] + s_["x1"]) / 2, s_["deep"] / 2
            s_["at"] = {"n": (m, cz + d, "n"), "s": (m, cz - d, "s"), "e": (cx - d, cz + m, "e"), "w": (cx + d, cz + m, "w")}[row["face"]]
            q["rear"].append(s_)
            if s_["deep"] < DEEP and row["key"] == "b":
                lay("YardB%d" % s_["no"], s_["x0"], s_["x1"], LOT - DEEP, LOT - s_["deep"], ASPHALT)
        q["signs"].append(("oxgate_main_signs_%d%s%s" % (OF[mid], side, row["key"]), row["face"], cx, cz))
        if row["key"] == "b":
            lay("YardsB", row["shops"][0]["x0"], row["shops"][-1]["x1"], alley[1], LOT - DEEP, WALK)
    q["painted"] = 2 * OF[mid] + (side == "s") if OF[mid] in PAINTED else 0
    for s_ in q["shops"] + q["rear"]:
        s_["painted"] = q["painted"]
    q["homes"] = [(h[0], h[1], h[2], h[3] * out) + HOME[h[1]] + ("out",) for h in own.get("homes", [])]
    bay = own.get("bays_z")
    if bay is not None:                                     # the homes' cars, off the alley or in a lot of their own
        near = alley[1] if bay > alley[1] else alley[0]
        lay("Parking", -36.0, 36.0, near, bay + (2.8 + .5 * (bay > 9)) * (1 if bay > near else -1), ASPHALT)
    if len(q["homes"]) == 1 and q["homes"][0][1] in LONG:
        for k, x in enumerate(LONG[q["homes"][0][1]]):
            lay("Path%d" % (k + 1), x - .9, x + .9, 34.0, LOT, WALK)              # the building's halls to the pavement
            lay("Back%d" % (k + 1), x - .9, x + .9, 18.0, 20.0, WALK)             # and to their cars
    else:
        for n, _, x, z, f, _, _ in q["homes"]:
            lay("Path" + n[4:], x - .7, x + .7, abs(z) + f - .3, LOT, WALK)               # each house's front path
            if bay is not None:
                lay("Back" + n[4:], x + 1.0, x + 2.2, max(bay, alley[1] - 2.7) + 2.7, abs(z) - 8.6, WALK)             # and its back one, to the cars
    for n, g, x, z in own.get("fronts", []):                # homes on Main itself, where the plan has them: their paths, to the pavement and to the alley
        f, h = HOME[g]
        q["homes"].append((n, g, x, z * out, f, h, "in"))
        for k, dx in enumerate(LONG.get(g, (0.0,))):
            lay("Path%s%d" % (n, k), x + dx - .8, x + dx + .8, -LOT, z - f + .3, WALK)
            lay("Back%s%d" % (n, k), x + dx - .6, x + dx + .6, z + 6.6, (bay - 2.7) if bay is not None and bay < 0 else alley[0], WALK)
    if bay is not None:
        q["bays"] = [("kit_bay_row_single_12", x, bay * out) for x in (-19.8, 12.6)]         # 24 spaces, and the accessible one with its aisle
        lay("Accessible", 32.4, 35.4, bay - 2.5, bay + 2.5, BLUE)
        for k, x in enumerate((29.4, 30.4, 31.4)):
            lay("Aisle%d" % (k + 1), x, x + .3, bay - 2.7, bay + 2.7, LINE)
    kerb = kerb_marks(mid)[side][:-1]
    if side == "n":
        q["marks"] = [("Marks", "oxgate_main_marks_%d" % OF[mid], 0.0, 50.0)]      # Main's own paint, both sides of it
    faces = {"out": side, "in": "s" if side == "n" else "n", "e": "e", "w": "w"}
    at_kerb = own["kerb_cars"]
    if fault == "mirror":                                   # the south's kerb as the north's is, across the street
        kerb, at_kerb = kerb_marks(mid)["n"][:-1], BLOCKS[OF[mid]]["N"]["kerb_cars"]
    for k, c, off in at_kerb:
        q["cars"].append((kerb[k] + 3.35 + off, -44.3 * out, "e" if side == "s" else "w", c))
    for k, n in enumerate(own.get("lot_cars", ())):
        q["cars"].append((-36.0 + 2.7 * (n + .5) if n < 12 else -3.6 + 2.7 * (n - 12 + .5), bay * out, faces["in" if k in (1, 4) else "out"], (k * 5 + len(q["cars"])) % 6))
    q["cars"] += [(x, z * out, faces[f], c) for x, z, f, c in own.get("yard_cars", [])]
    q["yards"] = [("Yard%d_%s" % (k + 1, g[4:]), g, x, z * out, faces[f]) for k, (g, x, z, f) in enumerate(own.get("yards", []))]
    q["back_trees"] = [(x, z * out, h) for x, z, h in own.get("back_trees", [])]
    for w in own.get("walks", []):                          # any other paint: (name, x0, x1, from, to, WALK or ASPHALT)
        lay(w[0], w[1], w[2], w[3], w[4], {"walk": WALK, "asphalt": ASPHALT}[w[5]])
    if "lot" in own:
        lot(q, lay, out, own["lot"])
    if "lot_far" in own:
        lot_far(q, lay, out, own["lot_far"])
    if "lot_half" in own:
        lot_half(q, lay, out, own["lot_half"], *own["lot_ends"])
    if fault != "cars":
        q["cars"] = few(q["cars"])
    q["streets"] = own.get("streets", True)
    if not q["streets"]:                                    # no side streets round this one (the railroad is in the way): Main's own pavement, and no other
        lay("Pavement", -50.0, 50.0, -KERB, -LOT, WALK)
    q["props"] = [(n, g, x, z * out, faces[f]) for n, g, x, z, f in own.get("props", [])]        # anything else that stands there, by its own name
    q["lane"], q["alley"] = lane, alley
    for x, s, what in things:
        if s != side or not -KERB < x - mid < KERB:
            continue
        x, z = x - mid, -42.4 * out
        if what == "tree":
            q["trees"].append((x, z))
        elif what in ("hydrant", "bin"):
            by = min([door_x(s_, out) for s_ in q["shops"]] or [99.0], key=lambda d: abs(d - x))
            x = round(by + (1.6 if x > by else -1.6), 2) if abs(x - by) < 1.6 else x         # (never in line with a door)
            q["things"].append(["base:" + what, x, z, 0 if side == "n" else 180])
        elif what == "bus stop":
            q["models"].append(("BusStop", "kit_bus_stop_post", x, z))
    if fault == "door":
        q["trees"].append(((q["shops"][4]["x0"] + q["shops"][4]["x1"]) / 2, -42.4 * out))
    if fault == "alley":
        q["cars"].append((10.0, sum(alley) / 2 * out, "e", 1))
    if fault == "shed":
        q["yards"].append(("YardX_shed", "kit_shed", 10.0, sum(alley) / 2 * out, side))
    if fault == "mirror":
        q["trees"] = [(t[0] - mid, -42.4 * out) for t in things if t[1] == "n" and t[2] == "tree" and -KERB < t[0] - mid < KERB]
    q["out"], q["street_trees"] = out, own["street_trees"]
    return q


# What stands behind, across and from front to back (m), as its model measures.
SIZE = {"kit_victorian_brick": (12.0, 17.6), "kit_victorian_frame": (12.1, 17.6), "kit_garden_flats": (72.8, 14.0), "kit_alley_garage_1": (4.2, 7.0), "kit_alley_garage_2": (7.2, 7.0), "kit_shed": (3.6, 4.7),
        "kit_backyard_a": (8.4, 5.6), "kit_backyard_wide_a": (11.8, 8.4), "kit_raised_bed": (2.4, 1.2), "kit_bike_rack": (4.0, .8)}
BIG_TALL = {"oxgate_beepis_head_office": 24.6, "oxgate_office_block_1920s": 34.4, "oxgate_bank_tower": 48.2, "oxgate_movie_palace": 22.9, "kit_flatiron": 14.2}
CARS_MOST = 6                                               # parked on one square, as the strip and the hospital have it (docs/towns/oxgate_traps.md)
PROP = {"oxgate_courthouse": (39.8, 18.0, 9.0)}             # the props that are buildings: height, from the middle to the front steps, how far in its hall is
FACES = {"s": "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %s, %s, %s)", "n": "Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %s, %s, %s)",
         "e": "Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %s, %s, %s)", "w": "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %s, %s, %s)"}
TALL = {"narrow": 8.8, "narrow_b": 11.0, "narrow_c": 9.2, "narrow_d": 5.4, "wide": 13.2, "wide_b": 14.1, "vacant": 8.8, "corner": 17.3, "corner_b": 17.4, "corner_k": 17.3, "corner_b_k": 17.4}


def size(g):
    """A model's width and depth (m), from its own file where the table above does not say."""
    if g not in SIZE:
        raw = open(os.path.join(MODEL_DIR, g + ".glb"), "rb").read()
        doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
        box = [doc["accessors"][p["attributes"]["POSITION"]] for m in doc["meshes"] for p in m["primitives"]]
        SIZE[g] = tuple(max(b["max"][i] for b in box) - min(b["min"][i] for b in box) for i in (0, 2))
    return SIZE[g]


put = lambda f, x, z, y=0: "transform = " + FACES[f] % (round(x, 2), y, round(z, 2))


def model_of(s):
    """A shop's model: the kit's, or the shorter one; in a painted block the painted one, where there is one."""
    g = s["model"] if s["deep"] == DEEP else "%s_%d" % (s["model"], s["deep"])                  # (a corner the other way round is "_k")
    return painted(g, GLASS and s["trade"] != "empty") if s.get("painted") else g


def painted(g, glass=False):
    """The painted model of the same building (art/kit_shopfront_*_painted.py), or the one we have until it is made; glass: the one you see into."""
    for tail in (("_painted_glass",) if glass else ()) + ("_painted",):
        if os.path.isfile(os.path.join(MODEL_DIR, g + tail + ".glb")):
            return g + tail
    return g


def dress(q, kind, k):
    """A house's or a big building's model: in a painted block one of its paintings (up to three), so that two of a kind near each other differ."""
    g = q[kind][k][1]
    if g == "kit_flatiron" and q["painted"]:                # (its bar is seen from the sidewalk, so always the one with real glass)
        return painted(g, True)
    looks = [g + t for t in ("_painted", "_painted_b", "_painted_c") if g != "kit_raised_bed" and os.path.isfile(os.path.join(MODEL_DIR, g + t + ".glb"))] if q["painted"] else []          # (a painted raised bed's plants are not good enough yet)
    return looks[(q["painted"] + sum(m[1] == g for m in q[kind][:k])) % len(looks)] if looks else g


def door_x(s, out):
    """Where one of Main's shops has its door, along the street: a narrow front's is 1.65 m to its own left, the wide one's .75 (Codex, 573), a corner's 6.1 m to its street side."""
    own = -1.65 if s["front"] == "N" else 6.1 * (-1 if s["model"].endswith("_k") else 1) if "corner" in s["model"] else -.75 if s["model"] == KIT + "wide" else 0.0
    return (s["x0"] + s["x1"]) / 2 + own * -out


def signals():
    """The corners of Main that have traffic lights, as the map counts corners: the plan's own list, the highway's corner to Water Street."""
    return [[x // 100 + 1, 80] for x in sorted(plan()[0].SIGNALS, reverse=True)]


def needs(q):
    """Every model a square uses."""
    return {model_of(s) for s in q["shops"] + q["rear"]} | {b[0] for b in q["bays"]} | {m[1] for k in ("models", "marks") for m in q[k]} | {dress(q, kind, k) for kind in ("homes", "bigs", "props", "yards") for k in range(len(q[kind]))} | {g[0] for g in q["signs"]} | ({"oxgate_main_boards"} if any(s["trade"] == "empty" and "vacant" not in s["model"] for s in q["shops"] + q["rear"]) else set())


def write(nm, q):
    _, mid, side = SQUARES[nm]
    streets = [plan()[0].STREETS.get(mid + e, "the railroad").replace(" Street", "").replace(" Avenue", "") for e in (-50, 50)]
    front = "s" if side == "n" else "n"                     # the way the shops look
    back = side
    glbs = sorted(needs(q))
    trees = [(x, z, q["street_trees"][k % len(q["street_trees"])]) for k, (x, z) in enumerate(sorted(q["trees"]))] + q["back_trees"]
    more = {"scatter": [dict(TREES, kind="tree", count=1, height=[h, h + .4], area=[round(x - .1, 2), round(z - .1, 2), round(x + .1, 2), round(z + .1, 2)], gap=.5, seed=70 + k + 40 * (side == "s") + 100 * (OF[mid] - 1), clear=[], anywhere=True)
                        for k, (x, z, h) in enumerate(trees)], "street_things": q["things"], "street_mix": False}
    if not q["streets"]:
        more.update(roads=False, pavement_ring=False)
    if nm.endswith("_15n"):
        more["paths"] = {"pavement": [[x, 0, z] for x, z in market_foot()]}
    o = ['[gd_scene format=3]', ''] + ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (s, s) for s in ("block", "paint", "spawn", "night_glass") + (("lamp",) if q["lamps"] else ())]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in glbs]
    o += ['', '[node name="%s" type="Node3D"]' % nm, 'script = ExtResource("block")', 'title = "Main Street, Oxgate, %s to %s"' % tuple(streets),
          'ground_color = %s' % GRASS, 'more = ' + json.dumps(more),
          'metadata/_about = "Half of a block of Oxgate\'s Main Street (docs/towns/oxgate_slice.md). Written by tools/make_oxgate_main.py from the plan: do not edit by hand."', '',
          *(['metadata/alley = [%s, %s, %s]' % (q["lane"][0], q["lane"][1], sum(q["alley"]) / 2 * q["out"]), ''] if q["lane"] and (q["lane"] != (-KERB, KERB) or q["alley"] != ALLEY) else [] if q["lane"] else ['metadata/alley = []', '']),
          'metadata/holds = [%d, %d]' % (len(q["shops"]) + len(q["rear"]), len(q["homes"]) + len(q["bigs"]) + sum(p[1] in PROP for p in q["props"])), '',      # (the walking check wants every one of them)
          '[node name="Paint" type="Node3D" parent="."]', '']
    for n, x0, z0, x1, z1, c in q["paint"]:
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, put("s", (x0 + x1) / 2, (z0 + z1) / 2), 'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (round(x1 - x0, 2), round(z1 - z0, 2)), 'color = %s' % c, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    lit = lambda parent, role, share, glass, power, name="Lit": ['[node name="%s" type="Node3D" parent="Buildings/%s"]' % (name, parent), 'script = ExtResource("night_glass")', 'target = NodePath("..")',
                                                     'role = "%s"' % role, 'share = %s' % share, 'glass = %s' % glass, 'power = %s' % power, 'by_world = true', '']
    for s in q["shops"] + q["rear"]:
        n, shut = "Shop%d" % s["no"], s["trade"] == "empty"
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, model_of(s)), put(s["at"][2], s["at"][0], s["at"][1]),
              'metadata/pad = "shops"', 'metadata/height = %s' % TALL[s["model"][len(KIT):]], 'metadata/walk_in = %s' % str(not shut).lower(), 'metadata/front = %s' % (s["deep"] / 2), 'metadata/about = "%s"' % (s["name"] or "To let"), '']
        if shut and "vacant" not in s["model"]:                                              # a wide one's door stands open in the kit: boarded over
            o += ['[node name="Boards%d" parent="Buildings" instance=ExtResource("oxgate_main_boards")]' % s["no"], put(*((lambda f, x, z: (f, x + {"n": .75, "s": -.75}.get(f, 0.0), z + s["deep"] / 2 * {"s": 1, "n": -1}.get(f, 0)))(s["at"][2], s["at"][0], s["at"][1]))), 'metadata/pad = false', '']
        if shut:                                                                            # to let: nobody in, so dark
            continue
        if s.get("do") == "arcade":     # The Vault. The shop's +Z faces the street. Its floor is 8 cm above the pad.
            o += ['[node name="Arcade" type="Node3D" parent="Buildings/%s" groups=["arcade_places"]]' % n,
                  'position = Vector3(2.7, 0.08, 9.5)', 'metadata/arcade = "test_arcade"', '']
        if s.get("do") == "play":       # Strickland Guitars. Hook against the painted side wall at x = -5.66.
            o += ['[node name="Guitar" type="Node3D" parent="Buildings/%s" groups=["guitar_places"]]' % n,
                  put("e", -5.56, 8.0, 0.08), 'metadata/guitar = "test_guitar"', '']
        if "_painted" in model_of(s):                                                # its windows are in its image: mods/base/painted.json lights them
            continue
        o += lit(n, "glass", 0.5, "Color(0.14, 0.2, 0.24, 1)", 1.0)
        o += lit(n, "plaster", 1.0, "Color(0.92, 0.9, 0.855, 1)", 0.32, "Room")             # the shop's own walls and ceiling: a lit room behind the open door
    for k, (g, f, x, z) in enumerate(q["signs"]):
        n = "Signs%s" % (k + 1 if k else "")
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(f, x, z), 'metadata/pad = false', '']
    for k, (n, g, x, z, f, name) in enumerate(q["bigs"]):
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, dress(q, "bigs", k)), put(front, x, z), 'metadata/pad = "shops"', 'metadata/height = %s' % BIG_TALL[g], 'metadata/walk_in = true', 'metadata/front = %s' % f, 'metadata/wide = %s' % round(size(g)[0], 1), 'metadata/about = "%s"' % name, '']
        o += [] if "_painted" in dress(q, "bigs", k) else lit(n, "glass", 0.45, "Color(0.14, 0.2, 0.24, 1)", 1.0)
    for k, (n, g, x, z, f) in enumerate(q["props"]):
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, dress(q, "props", k)), put(f, x, z)] + (['metadata/pad = "shops"', 'metadata/height = %s' % PROP[g][0], 'metadata/walk_in = true', 'metadata/front = %s' % PROP[g][1], 'metadata/deep = %s' % PROP[g][2], 'metadata/wide = %s' % round(size(g)[0], 1)] if g in PROP else ['metadata/pad = false']) + ['']
    for k, (n, g, x, z, f, h, way) in enumerate(q["homes"]):
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, dress(q, "homes", k)), put(back if way == "out" else front, x, z), 'metadata/pad = "flats"', 'metadata/height = %s' % h, 'metadata/walk_in = true', 'metadata/front = %s' % f, '']
        o += [] if "_painted" in dress(q, "homes", k) else lit(n, "glass", 0.4, "Color(0.14, 0.2, 0.24, 1)", 1.0)
    for k, (n, g, x, z, f) in enumerate(q["yards"]):
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, dress(q, "yards", k)), put(f, x, z), 'metadata/pad = false', '']
    for n, g, x, z in q["models"] + q["marks"]:
        o += ['[node name="%s" parent="Buildings" instance=ExtResource("%s")]' % (n, g), put(front, x, z), 'metadata/pad = false', '']
    o += ['[node name="Bays" type="Node3D" parent="."]', '']
    for k, (g, x, z) in enumerate(q["bays"]):
        o += ['[node name="Row%d" parent="Bays" instance=ExtResource("%s")]' % (k + 1, g), put(back, x, z), 'metadata/pad = false', '']
    if q["lamps"]:
        o += ['[node name="Lamps" type="Node3D" parent="."]', '']
        for k, (x, z, turn) in enumerate(q["lamps"]):
            o += ['[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (k + 1), put({0: "s", 180: "n", 90: "e", -90: "w"}[turn], x, z), 'script = ExtResource("lamp")', '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for k, (x, z, f, c) in enumerate(q["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (k + 1), put(f, x, z, 0.3), 'script = ExtResource("spawn")', 'thing = "%s"' % CARS[c % 3], 'use_color = true', 'color = %s' % COLOURS[c % 6], '']
    open(os.path.join(OUT, nm + ".tscn"), "w", encoding="utf-8", newline="\n").write("\n".join(o))


def cells():
    """The map's cells for Main's squares (tools/make_region.py)."""
    return [{"at": list(at), "block": "base:" + nm} for nm, (at, _, _) in SQUARES.items() if os.path.exists(os.path.join(OUT, nm + ".tscn"))]


def check():
    bad, made = [], []
    on_map = sorted((str(c.get("block", "")).replace("base:", ""), tuple(c["at"])) for c in json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))["cells"] if str(c.get("block", "")).startswith("base:oxgate_main_"))
    if BREAK == "nocell":
        on_map = [c for c in on_map if c[0] != "oxgate_main_15n"]
    if BREAK == "farcell":
        on_map = [(n, (at[0] - 4, at[1]) if n == "oxgate_main_15n" else at) for n, at in on_map]
    ours = sorted((n, tuple(v[0])) for n, v in SQUARES.items())
    lost = sorted({"%s at %s" % c for c in set(on_map) ^ set(ours)} | {"%s twice" % n for n, _ in on_map if [m for m, _ in on_map].count(n) > 1})
    if BREAK == "block":
        lost = ["oxgate_main_1n"]
    print("  %-46s %s  %s" % ("Main's squares and the map's are the same", "FAIL" if lost else "pass", ", ".join(lost) or "%d" % len(SQUARES)))
    if lost:
        bad.append("Main's squares and the map's are the same")

    def ok(name, good, note):
        print("  %-46s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    for nm in SQUARES:
        q = square(nm)
        row, out = q["shops"], q["out"]
        print(nm)
        want = [f for f in plan()[1] if f["block"] == SQUARES[nm][1] and f["side"] == SQUARES[nm][2] and f["kind"] != "S"]      # ("S" is inside the office block)
        gaps = [round(b["x0"] - a["x1"], 2) for a, b in zip(row, row[1:]) if abs(b["x0"] - a["x1"]) > .01]
        big = bigs(*SQUARES[nm][1:])
        if want:
            astray = [f["name"] or "to let" for f in want if not any(abs(x - (f["x0"] - SQUARES[nm][1])) < .01 for x in [s["x0"] for s in row] + [b[6] for b in big])]
            ok("its shops wall to wall, as the plan has them", len(row) + len(big) == len(want) and not astray and (not gaps or big or SQUARES[nm][1] == -8000), "%d shops%s, %d in the plan%s" % (len(row), " and %d big building" % len(big) if big else "", len(want), ", astray: %s" % astray if astray else ""))
        twin = [b["name"] for line in [row] + [t["shops"] for t in rear(SQUARES[nm][1]) if t["side"] == SQUARES[nm][2]] for a, b in zip(line, line[1:]) if a["model"] == b["model"]]
        solid = [s["model"] for s in row if s.get("painted") and s["trade"] != "empty" and not model_of(s).endswith("_glass")]
        ok("you see into every shop you can walk into", not solid, "%d painted shops, %d of them to let" % (len([s for s in row if s.get("painted")]), len([s for s in row if s["trade"] == "empty"])) if not solid else "solid fronts: %s" % solid)
        ok("no two alike side by side", not twin, "%d models among them" % len({s["model"] for s in row}) if not twin else "twins at %s" % twin)
        doors = [door_x(s, out) for s in row] + [h[2] + dx for h in q["homes"] if h[6] == "in" for dx in LONG.get(h[1], (0.0,))]
        stood = [x for x, _ in q["trees"]] + [t[1] for t in q["things"]] + [m[2] for m in q["models"]]
        doors += [s["at"][0] for s in ()] + [b[2] + d for b in q["bigs"] for d in ((-10.9,) if b[1] == "kit_flatiron" else (-4, 0, 4))]
        boxes = [(s["name"], s["x0"], -LOT, s["x1"], -LOT + s["deep"]) for s in row]
        for n, x, z, w, d in [(s["name"], s["at"][0], s["at"][1] * out) + ((s["x1"] - s["x0"], s["deep"]) if s["at"][2] in "ns" else (s["deep"], s["x1"] - s["x0"])) for s in q["rear"]] + [(b[0], b[2] + (-7.0 if b[1] == "kit_flatiron" else 0), b[3] * out, size(b[1])[0] - (14.0 if b[1] == "kit_flatiron" else .9), 2 * b[4]) for b in q["bigs"]] + [(b[0], b[2], b[3] * out) + size(b[1]) for b in q["props"] if b[1] in PROP or b[1].startswith("oxgate_signal")]:
            boxes.append((n, x - w / 2, z - d / 2, x + w / 2, z + d / 2))
        for n, g, x, z, w, d in [(h[0], h[1], h[2], h[3] * out, 0, 0) for h in q["homes"]] + [(y[0], y[1], y[2], y[3] * out, 0, 0) for y in q["yards"]]:
            w, d = size(g)
            boxes.append((n, x - w / 2, z - d / 2, x + w / 2, z + d / 2))
        boxes += [("a car", x - 1.0, z * out - 2.3, x + 1.0, z * out + 2.3) for x, z, _, _ in q["cars"] if abs(z) < 40]
        into = [(a[0], b[0]) for i, a in enumerate(boxes) for b in boxes[i + 1:] if min(a[3], b[3]) - max(a[1], b[1]) > .05 and min(a[4], b[4]) - max(a[2], b[2]) > .05]
        ok("nothing stands in anything else", not into, "%d buildings, sheds, gardens and cars" % len(boxes) if not into else "%s" % into[:3])
        near = min([abs(a - b) for a in doors for b in stood] or [99.0])
        ok("nothing stands before a door", near >= 1.0, "nearest %.1f m from a door's middle" % near)
        lanes = [(n, x0, z0, x1, z1) for n, x0, z0, x1, z1, _ in q["paint"] if n == "Alley"]
        shut = [c for c in q["cars"] for _, x0, z0, x1, z1 in lanes if x0 < c[0] < x1 and z0 - 2.4 < c[1] < z1 + 2.4]
        shut += [((b[1] + b[3]) / 2, b[0]) for b in boxes for _, x0, z0, x1, z1 in lanes if b[0] != "a car" and min(b[3], x1) - max(b[1], x0) > .05 and min(b[4], max(z0 * out, z1 * out)) - max(b[2], min(z0 * out, z1 * out)) > .05]
        post = any(z0 - .3 < 0.0 < z1 + .3 for _, _, z0, _, z1 in lanes)          # (the city's street lamps stand at x +-42.6, z 0)
        if q["lane"]:
            ok("the alley is open end to end", len(lanes) == 1 and not shut and not post, "a street lamp in its mouth" if post else "6 m wide, %d cars parked off it" % len(q["cars"]) if not shut else "in it: %s" % (shut[0][:2],))
        ok("no more than %d parked cars" % CARS_MOST, len([c for c in q["cars"]]) <= CARS_MOST + (BREAK == "alley"), "%d" % len(q["cars"]))
        if nm.endswith("_15n"):
            on = lambda x, z: off_market(x, z * out) - 5.5
            clear = min([on(x, z) for b in boxes if not b[0].startswith("Big") for x in (b[1], b[3]) for z in (b[2], b[4])] + [on(b[2] + x, b[3] * out + z) for b in q["bigs"] for x, z in ((12.5, 15.2), (-12.5, -15.2))] + [on(x, z * out) for x, z, _ in q["back_trees"]])
            ok("Market Road runs clear", clear >= 1.0 and lanes[0][1] >= MARKET(4.0), "nothing nearer than %.1f m to its edge" % clear)
        need = needs(q)
        gone = sorted(g for g in need if not os.path.isfile(os.path.join(MODEL_DIR, g + ".glb")))
        ok("every model is made", not gone, "%d models" % len(need) if not gone else "missing %s" % gone)
        names = [p[0] for p in q["paint"]]
        ok("no two painted rectangles share a name", len(set(names)) == len(names), "%s" % sorted({n for n in names if names.count(n) > 1}) if len(set(names)) < len(names) else "%d" % len(names))
        ok("no more than 40 painted rectangles", len(q["paint"]) <= 40, "%d" % len(q["paint"]))
        if not BREAK and not gone:
            made.append((nm, q))
    for k, b in sorted(BLOCKS.items()):
        n, s = square("oxgate_main_%dn" % k), square("oxgate_main_%ds" % k)
        print("block %d, the two sides" % k)
        faced = lambda a, b, near: [round(x) for x in a if any(abs(x - y) < near for y in b)]
        trees = faced([t[0] for t in n["trees"]], [t[0] for t in s["trees"]], 3.0)
        cars = faced([c[0] for c in n["cars"] if abs(c[1]) > 40], [c[0] for c in s["cars"] if abs(c[1]) > 40], 3.0)
        ok("trees and parked cars are not in facing pairs", not trees and not cars, "nearest pairs over 3 m apart" if not trees and not cars else "trees at %s, cars at %s" % (trees, cars))
        if n["shops"] and s["shops"]:
            deep = lambda q, x: next((p["deep"] for p in q["shops"] if p["x0"] <= x < p["x1"]), 36.0 if q["bigs"] else 0.0)
            same = sum(deep(n, x + .5) == deep(s, x + .5) for x in range(-39, 39)) / 78.0
            ok("the backs are not the same line", same < .5, "as deep as the shop across the street along %d%% of the block" % round(100 * same))
        if n["homes"] or s["homes"]:
            ok("not the same homes on both", [h[1] for h in n["homes"]] != [h[1] for h in s["homes"]], "%d buildings and %d" % (len(n["homes"]), len(s["homes"])))
    for nm, q in made if not bad else []:
        write(nm, q)
    print("OXGATE_MAIN: %s" % ("PASS (%d squares)" % len(SQUARES) if not bad else "FAIL (%s)" % "; ".join(sorted(set(bad)))))
    return not bad


def short():
    """The shops the kit has to build at another depth, or the other way round: [(model, metres)]."""
    return sorted({(s["model"], s["deep"]) for b in BLOCKS.values() for row in list(shops(b["MID"]).values()) + [t["shops"] for t in rear(b["MID"])] for s in row if s["deep"] != DEEP or s["model"].endswith("_k")})


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
