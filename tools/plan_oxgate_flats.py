#!/usr/bin/env python3
"""Oxgate's glass works, the viaduct and the river flats (items 12, 35 and 3 of docs/towns/oxgate.md): detail drawing 3.

    python tools/plan_oxgate_flats.py              runs the checks (PLAN_FLATS: PASS / FAIL)
    --break=foreign | moved | duplicate | missing    wrong block, address, two at one address, or a gap: each must FAIL
    python tools/make_town_plan.py oxgate_flats    draws it, to art/map/plan_oxgate_flats.svg

South of downtown, between Water Street on the bank and the first railroad. The glass and bottling works fill the
ground from downtown's fence to Viaduct Street; Second Street runs through them and stays public. Viaduct Street
(on a square's edge, z 8750) climbs from Second Street over the first railroad: the way round a train stopped
across Main, and the works' lorries' way to the highway. South of it are the flats: narrow lots of kit shotgun
houses and cottages (art/kit_shotgun_house.py, kit_gable_cottage.py) on company streets named for the trade, the
lowest ground by the river left as a park. Bottom Road (row_6_1) is a mile road already on the map.
x is east, z is south. Geometry comes from tools/plan_oxgate_downtown.py.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402

ROOT = D.ROOT
BOX = [-8360, 8240, -7300, 9990]
RAIL = [[-7358, 7950], [-7450, 8300], [-7650, 8800], [-7900, 10400]]   # the first railroad (draft 6, item 14)
SPUR = [[-7492, 8405], [-7570, 8480], [-7640, 8480]]         # the siding into the batch house
W_LANE = 6.2
# The viaduct: 7.0 m clear over the rails (23 ft) and a 1.2 m deck, so 8.2 m up; ramps at 5%.
V_Z, V_CLEAR, V_DECK, V_GRADE = 8750, 7.0, 1.2, 0.05
SHOTGUN, COTTAGE = (5.2, 17.3), (8.1, 15.4)                  # the kit houses' footprints, width and depth
SETBACK = 5.0

ZS = list(range(8750, 9951, 100))                           # Viaduct Street, then the flats' streets
ZNAMES = {8750: "Viaduct Street", 8850: "Kiln Street", 8950: "Sand Street", 9050: "Flint Street", 9150: "Lime Street",
          9250: "Ash Street", 9350: "Cullet Street", 9450: "Bottle Street", 9550: "Bottom Road", 9650: "Soda Street",
          9750: "Potash Street", 9850: "Furnace Street", 9950: "Town Line"}
XS = [-8050, -7950, -7850, -7750]


def rail_x(z):
    for (ax, az), (bx, bz) in zip(RAIL, RAIL[1:]):
        if az <= z <= bz:
            return ax + (bx - ax) * (z - az) / (bz - az)


def viaduct():
    """Where the deck is level over the rails, and where each ramp meets the ground."""
    cx = rail_x(V_Z)
    run = (V_CLEAR + V_DECK) / V_GRADE
    return {"deck": [cx - 15, cx + 15], "west_foot": cx - 15 - run, "east_foot": cx + 15 + run, "height": V_CLEAR + V_DECK}


def viaduct_height(x):
    v = viaduct()
    if x <= v["west_foot"] or x >= v["east_foot"]:
        return 0.0
    if v["deck"][0] <= x <= v["deck"][1]:
        return v["height"]
    return (x - v["west_foot"]) * V_GRADE if x < v["deck"][0] else (v["east_foot"] - x) * V_GRADE


def cols(zn):
    """The blocks between one street (zn) and the next south of it, as (west, east) inside the pavements: Water to
    First, First to Second, then Second to Third and Third to the railroad's fence where Third Street runs."""
    east = rail_x(zn + 100) - 21
    out = [(D.WATER_EAST, -7961), (-7939, -7861)]
    if 8850 <= zn < 9250:
        out.append((-7839, -7761))
        if east + 7739 >= 30:
            out.append((-7739, east))
    elif east + 7839 >= 30:
        out.append((-7839, east))
    return out


def street_list():
    s = [{"name": "Water Street", "line": [[-8050, 8240], [-8050, 9990]], "w": D.W_WATER, "kind": "existing"},
         {"name": "Bottom Road", "line": [[-8360, 9550], [-7300, 9550]], "w": D.W_STREET, "kind": "existing"},
         {"name": "Poplar Street", "line": [[-8050, 8250], [-7550, 8250]], "w": D.W_STREET, "kind": "street"},
         {"name": "Viaduct Street", "line": [[-8050, V_Z], [-7300, V_Z]], "w": D.W_STREET, "kind": "street"},
         {"name": "Second Street", "line": [[-7850, 8250], [-7850, 9950]], "w": D.W_STREET, "kind": "street"},
         {"name": "First Street", "line": [[-7950, V_Z], [-7950, 9950]], "w": D.W_STREET, "kind": "street"},
         {"name": "Third Street", "line": [[-7750, 8850], [-7750, 9250]], "w": D.W_STREET, "kind": "street"}]
    for x in (-7950, -7750, -7650, -7550):                   # downtown's streets end at the works' fence
        s.append({"name": "", "line": [[x, 8250], [x, 8318]], "w": D.W_STREET, "kind": "street"})
    for z in ZS[1:]:
        if z == 9550:
            continue
        s.append({"name": ZNAMES[z], "line": [[-8050, z], [max(rail_x(z) - 28, -7850), z]], "w": D.W_STREET, "kind": "street"})
    for i in range(len(ZS) - 1):                             # alleys
        zc = ZS[i] + 50
        for j, (xa, xb) in enumerate(cols(ZS[i])):
            if (j, ZS[i]) not in WHOLE:
                s.append({"name": "", "line": [[xa, zc], [xb, zc]], "w": W_LANE, "kind": "alley"})
    # the works' own roads, gated
    s += [{"name": "", "line": [[-7650, 8320], [-7650, 8645]], "w": W_LANE, "kind": "works"},
          {"name": "", "line": [[-7839, 8535], [-7650, 8535]], "w": W_LANE, "kind": "works"},
          {"name": "", "line": [[-7839, 8645], [-7650, 8645]], "w": W_LANE, "kind": "works"}]
    return s


# Whole blocks of the flats that are not houses: (column, the street on its north side).
WHOLE = {(0, 9050): "park", (0, 9150): "school", (0, 9650): "park"}
GROCERY = (1, 9450, "S")                                    # First to Second, fronting Bottom Road at Second Street's signal
CORNERS = {(1, 8850, "N"): "tavern", (1, 9250, "S"): "church", (0, 8950, "N"): "store", (1, 9450, "S"): "tavern",
           (0, 9750, "N"): "church", (1, 9650, "N"): "store", (2, 8950, "N"): "tavern"}


def trim(poly, clear):
    """Cut back from the first railroad's centre line by `clear` metres; None if too little is left."""
    z0, z1 = min(q[1] for q in poly), max(q[1] for q in poly)
    for a, b in zip(RAIL[1:], RAIL[2:]):
        if z0 < b[1] and z1 > a[1]:
            poly = D.side_clip(poly, a, b, clear, [-8000, 9000])
            if len(poly) < 3:
                return None
    return poly if D.area(poly) >= 60 else None


def layout():
    R = D.rect
    B, P, parks = [], [], []

    def put(poly, use, storeys, label="", clear=21):
        poly = trim(poly, clear if use not in ("parking", "truck", "yard", "vacant") else D.RAIL_HALF + 1)
        if poly is None:
            return False
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label}
        (P if use in ("parking", "truck", "yard", "vacant") else B).append(rec)
        return True
    # ---- the glass and bottling works ----
    put(R(-8030, 8329, -7869, 8430), "works", 2, "empties")          # the warehouse of empty bottles
    put(R(-8030, 8440, -7869, 8640), "works", 2, "warehouse")        # full goods, docks on the court
    put(R(-8030, 8650, -7869, 8739), "truck", 0, "trucks")           # the truck court, its gate on Viaduct Street
    put(R(-7830, 8339, -7660, 8425), "mill", 4, "furnace")           # the furnace hall
    put(R(-7830, 8435, -7660, 8528), "works", 2, "forming")          # forming machines and the lehrs
    put(R(-7830, 8542, -7700, 8638), "works", 2, "bottling")         # the bottling hall
    put(R(-7690, 8542, -7657, 8638), "yard", 0, "cullet")            # the cullet yard: broken glass to melt again
    put(R(-7640, 8430, -7602, 8462), "silo", 6, "batch")             # sand, soda ash and lime bins
    B.append({"poly": R(-7640, 8468, -7602, 8492), "use": "silo", "storeys": 2, "label": "receiving"})   # over the siding
    put(R(-7830, 8700, -7800, 8739), "works", 1, "gate")             # the gate and time office, on Second Street
    put(R(-7790, 8655, -7660, 8739), "parking", 0, "staff")          # staff parking, beside the ramp
    # ---- the flats ----
    v = viaduct()
    for i in range(len(ZS) - 1):
        zn, zs = ZS[i], ZS[i + 1]
        zc = zn + 50
        for j, (x0, x1) in enumerate(cols(zn)):
            kind = WHOLE.get((j, zn))
            if kind == "park":
                parks.append(R(x0, zn + D.HS, x1, zs - D.HS))
                continue
            if kind == "school":
                put(R(x0 + 14, zn + D.HS + 10, x1 - 14, zc + 6), "civic", 2, "school")
                parks.append(R(x0, zc + 12, x1, zs - D.HS))                 # its yard
                continue
            for side in ("N", "S"):
                if (j, zn, side) == GROCERY:                             # the flats' grocery, a laundromat on its end, its lot
                    put(R(x0 + 2, zs - D.HS - 4 - 30, x0 + 36, zs - D.HS - 4), "grocery", 1, "grocery")
                    put(R(x0 + 36, zs - D.HS - 4 - 14.2, x0 + 42, zs - D.HS - 4), "tavern", 1, "laundromat")
                    put(R(x0 + 46, zc + 3.1, x1, zs - D.HS), "parking", 0, "grocerylot")
                    continue
                if side == "N" and zn == V_Z and j == 2:
                    continue                                             # beside the ramp: the works' staff parking's place
                n = max(1, int((x1 - x0) / 9.75 + 0.01))               # 9.75 m lots: eight to a 78 m row
                w = (x1 - x0) / n
                for k in range(n):
                    lx0 = x0 + k * w
                    h = D.rng(j, zn, ord(side), k)
                    special = CORNERS.get((j, zn, side)) if n >= 2 else None
                    if special and k == 1:
                        continue                                         # the corner building takes the first two lots
                    if special and k == 0:                               # the kit's own footprints (art/kit_corner_tavern.py, kit_country_church.py)
                        fw, fd, use, st = {"tavern": (13.4, 11.4, "tavern", 2), "church": (11.0, 21.4, "church", 2), "store": (13.4, 11.4, "tavern", 2)}[special]
                        back = 0.3 if use == "tavern" else SETBACK       # a tavern or store stands at the pavement's back
                        cx = lx0 + (0.2 + fw / 2 if use == "tavern" else w)
                        if side == "N":
                            put(R(cx - fw / 2, zn + D.HS + back, cx + fw / 2, zn + D.HS + back + fd), use, st, special)
                        else:
                            put(R(cx - fw / 2, zs - D.HS - back - fd, cx + fw / 2, zs - D.HS - back), use, st, special)
                        continue
                    special = None
                    if h % 9 == 0:
                        put(R(lx0 + 0.5, (zn + D.HS) if side == "N" else zc + 3.1, lx0 + w - 0.5, (zc - 3.1) if side == "N" else zs - D.HS), "vacant", 0, "vacant")
                        continue
                    else:
                        (fw, fd), use, st = (COTTAGE if h % 4 == 1 else SHOTGUN), "house", 1
                    cx = lx0 + w / 2
                    if side == "N":
                        put(R(cx - fw / 2, zn + D.HS + SETBACK, cx + fw / 2, zn + D.HS + SETBACK + fd), use, st, special or "")
                    else:
                        put(R(cx - fw / 2, zs - D.HS - SETBACK - fd, cx + fw / 2, zs - D.HS - SETBACK), use, st, special or "")
    return {"streets": street_list(), "buildings": B, "lots": P, "parks": parks,
            "conveyors": [[[-7872, 8590], [-7828, 8590]], [[-7662, 8450], [-7638, 8450]]],
            "bridges": [{"line": [[v["west_foot"], V_Z], [v["east_foot"], V_Z]], "w": D.W_STREET}]}


ITEMS = [
    (1, "works", "The Beepis glass and bottling works (12): bottles made at one end, filled in the middle, trucked out "
                 "the other", None),
    (2, "works", "The furnace hall, lit all night; the forming machines and the lehrs behind it", "furnace"),
    (3, "works", "The batch bins (sand, soda ash, lime) and the receiving shed over the siding", "batch"),
    (4, "works", "The bottling hall, and the cullet yard where broken glass waits to be melted again", "bottling"),
    (5, "works", "The warehouse of empty bottles, and the full-goods warehouse joined to bottling by a conveyor "
                 "bridge over Second Street", "warehouse"),
    (6, "works", "The truck court, its gate on Viaduct Street: lorries go east over the viaduct to the highway and "
                 "never enter downtown", "trucks"),
    (7, "civic", "The works' gate and time office on Second Street, staff parking beside the ramp", "gate"),
    (8, "road", "Second Street, public through the works from downtown to the flats", None),
    (9, "road", "Viaduct Street (35), moved 40 m north to a square's edge: level from Water Street to Second, then up "
                "at 1 in 20 and over the first railroad, 7 m clear of the rails. The way round a train stopped across Main", None),
    (10, "rail", "The first railroad (14): no street south of Main crosses it at grade but Bottom Road; every "
                 "building 20 m clear; the works' siding inside the fence", None),
    (11, "dark", "The old coke works' site (23) across the tracks, cleared and fenced", None),
    (12, "homes", "The river flats (3): kit shotgun houses and cottages on 10 m lots, porches to the street, alleys "
                  "behind; about one lot in nine empty now", None),
    (13, "homes", "Company streets named for the trade: Kiln, Sand, Flint, Lime, Ash, Cullet, Bottle, Soda, Potash, "
                  "Furnace", None),
    (14, "park", "The lowest ground left open: the flats' park and ballfield, and a smaller one south of Bottom Road; "
                 "every house within 400 m of one", None),
    (15, "civic", "The flats' school, its yard on Lime Street", "school"),
    (16, "retail", "Corner taverns and stores, on the corners the shifts walk past", "tavern"),
    (17, "civic", "Two small churches", "church"),
    (18, "road", "Bottom Road, a mile road already on the map (row_6_1): over the river to the bottomland, and across "
                 "the first railroad at grade (red tick). Draft 6 drew neither its crossing nor its bridge", None),
    (19, "road", "Water Street (35), the mile road on the bank, the levee beyond it", None),
    (20, "dark", "Where Third Street stops, the railroad's fence closes the blocks: back yards to the track", None),
    (21, "retail", "The flats' grocery, a laundromat on its end, on Bottom Road at Second Street's signal: the one "
                   "place in the flats to buy a week's food", "grocery"),
]
ITEM_AT = {1: [-7950, 8380], 8: [-7850, 8300], 9: [-7740, 8750], 10: [-7560, 8620], 11: [-7390, 8480], 12: [-7900, 9000],
           13: [-7900, 9300], 14: [-8000, 9100], 18: [-8200, 9550], 19: [-8050, 8900], 20: [-7800, 9400]}


def crossings():
    out = []
    for s in street_list():
        if s["kind"] in ("alley", "works") or s["name"] == "Viaduct Street":
            continue
        for a, b in zip(RAIL, RAIL[1:]):
            A, Bq = s["line"][0], s["line"][-1]
            if D.seg_dist(A, Bq, a, b) == 0:
                out.append([round(rail_x(A[1]), 1), A[1], s["name"]])
    return out


def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))
    B, P, S, v = L["buildings"], L["lots"], L["streets"], viaduct()
    things = B + P
    ways = {w["name"]: w["run"] for w in m["ways"]}
    wat = all(abs(p[0] + 8050) < 0.1 for p in ways["col_-5_1"] if BOX[1] <= p[1] <= BOX[3])
    bot = all(abs(p[1] - 9550) < 0.1 for p in ways["row_6_1"] if BOX[0] <= p[0] <= BOX[2])
    res("mile roads as on the map", wat and bot, "Water Street x -8050, Bottom Road z 9550")
    # BOX frames the drawing, including the glass works, the riverside park and part
    # of the south side across the rails. Match each builder's exact block AND address.
    import make_oxgate_flats as built
    import make_oxgate_works_west as works
    import make_oxgate_park as park
    import make_oxgate_river as river
    import make_oxgate_south as south

    def inside(c):
        x, z = c["at"]
        return BOX[0] <= x * 100 <= BOX[2] and BOX[1] <= z * 100 <= BOX[3]

    expected, clashes = {}, []
    for maker in (built, works, park, river, south):
        for c in maker.cells():
            if inside(c):
                at = tuple(c["at"])
                if at in expected:
                    clashes.append((at, expected[at], c["block"]))
                expected[at] = c["block"]
    cells = [dict(c) for c in m["cells"] if isinstance(c, dict) and "at" in c and inside(c)]
    if "--break=foreign" in sys.argv:
        cells[0]["block"] = "base:oxgate_flats_impostor"
    if "--break=moved" in sys.argv:
        cells[0]["block"], cells[1]["block"] = cells[1]["block"], cells[0]["block"]
    if "--break=duplicate" in sys.argv:
        cells.append(cells[0])
    if "--break=missing" in sys.argv:
        cells.pop()
    left = expected.copy()
    for c in cells:
        at = tuple(c["at"])
        want = left.pop(at, None)
        if want is None or want != c.get("block"):
            clashes.append((at, want, c.get("block")))
    summary = "%d blocks, %d conflicts, %d missing" % (len(cells), len(clashes), len(left))
    if clashes or left:
        summary += ": %s" % (clashes[:3] or list(left.items())[:3])
    res("each block at its own address", expected and not clashes and not left, summary)
    bad = [(t["label"] or t["use"], s["name"] or s["kind"]) for t in things + [{"poly": p, "label": "park", "use": "park"} for p in L["parks"]]
           for s in S for j in range(len(s["line"]) - 1) if D.poly_line_dist(t["poly"], [s["line"][j], s["line"][j + 1]]) < s["w"] / 2 - 0.05]
    res("clear of every road and alley", not bad, "%d in the way%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    # overlaps: a sweep by z keeps this quick with hundreds of houses
    order = sorted(things, key=lambda t: min(q[1] for q in t["poly"]))
    clash = []
    for i, a in enumerate(order):
        amax = max(q[1] for q in a["poly"])
        for b in order[i + 1:]:
            if min(q[1] for q in b["poly"]) > amax:
                break
            if D.overlap(a["poly"], b["poly"]):
                clash.append((a["label"] or a["use"], b["label"] or b["use"]))
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))
    near = [(b["label"] or b["use"], round(D.poly_line_dist(b["poly"], RAIL), 1)) for b in B if D.poly_line_dist(b["poly"], RAIL) < 20]
    res("20 m clear of the railroad", not near, "%d buildings too near%s" % (len(near), (": %s" % near[:3]) if near else ""))
    onspur = [t["label"] or t["use"] for t in things if t["label"] != "receiving" and D.poly_line_dist(t["poly"], SPUR) < 3]
    spur_road = [s["name"] or s["kind"] for s in S for j in range(len(s["line"]) - 1) for k in range(len(SPUR) - 1)
                 if D.seg_dist(s["line"][j], s["line"][j + 1], SPUR[k], SPUR[k + 1]) < s["w"] / 2 + 3]
    res("the siding crosses nothing", not onspur and not spur_road, "%d on it, %d roads across it" % (len(onspur), len(spur_road)))
    wet = [t for t in things if min(q[0] for q in t["poly"]) < D.BANK + 20 - 0.05]
    res("20 m back from the river's bank", not wet, "%d nearer" % len(wet))
    # Doors: a house, tavern or church fronts a public street at ground level, never an alley, a works road or the ramp.
    public = [s for s in S if s["kind"] in ("street", "existing")]

    def front(b):
        best = 1e9
        for s in public:
            d = D.poly_line_dist(b["poly"], s["line"]) - s["w"] / 2
            if s["name"] == "Viaduct Street" and max(q[0] for q in b["poly"]) > v["west_foot"]:
                continue
            best = min(best, d)
        return best
    blind = [(b["label"] or b["use"], D.centroid(b["poly"])) for b in B if b["use"] in ("house", "tavern", "church") and front(b) > SETBACK + 0.5]
    res("every house door on a street", not blind, "%d with no street front%s" % (len(blind), (": %s" % blind[:2]) if blind else ""))
    far = []
    for b in B:
        for q in b["poly"]:
            d = min(D.poly_line_dist([q, q, q], s["line"]) - s["w"] / 2 for s in S if not (s["name"] == "Viaduct Street" and q[0] > v["west_foot"]))
            if d > 45.7:
                far.append((b["label"] or b["use"], round(d)))
    res("fire access within 45.7 m", not far, "%d corners further from a road at ground level%s" % (len(far), (": %s" % far[:4]) if far else ""))
    # The viaduct: high enough over the rails, no steeper than 1 in 20, and no street meets it on the ramp.
    h_at_rail = viaduct_height(rail_x(V_Z))
    meets = [s["name"] for s in public if s["name"] != "Viaduct Street" and s["line"][0][0] == s["line"][-1][0]
             and min(s["line"][0][1], s["line"][-1][1]) <= V_Z <= max(s["line"][0][1], s["line"][-1][1]) and viaduct_height(s["line"][0][0]) > 0.01]
    res("the viaduct clears the railroad", h_at_rail - V_DECK >= 7.0 - 1e-6 and V_GRADE <= 0.05 and not meets and v["east_foot"] < -7300,
        "%.1f m clear, ramps 1 in %d from x %d to %d, %d streets meeting a ramp" % (h_at_rail - V_DECK, round(1 / V_GRADE), v["west_foot"], v["east_foot"], len(meets)))
    court = [l for l in P if l["label"] == "trucks"]
    gate = court and D.poly_line_dist(court[0]["poly"], [[-8050, V_Z], [v["west_foot"], V_Z]]) <= D.W_STREET / 2 + 0.5 and max(q[0] for q in court[0]["poly"]) < v["west_foot"]
    wh = [b for b in B if b["label"] == "warehouse"]
    docks = court and wh and D.poly_line_dist(wh[0]["poly"], court[0]["poly"] + [court[0]["poly"][0]]) <= 12
    res("lorries out by the viaduct", gate and docks, "the court's gate on Viaduct Street at ground level, the docks on the court")
    cr = crossings()
    res("one level crossing, and marked", [c[2] for c in cr] == ["Bottom Road"] and town()["marks"] == [[c[0], c[1]] for c in cr],
        "%s; Viaduct Street over the top" % ", ".join("%s at x %d" % (c[2], c[0]) for c in cr))
    houses = [b for b in B if b["use"] == "house"]
    lonely = [h for h in houses if min(D.poly_line_dist(h["poly"], p + [p[0]]) for p in L["parks"]) > 400]
    res("a park within 400 m of every house", houses and not lonely, "%d houses, %d further" % (len(houses), len(lonely)))
    res("a pavement on both sides", *D.sidewalk_check(S))
    D.J.check(res, L["junctions"], L["xings"], CLASSES)
    gro = [b for b in B if b["use"] == "grocery"]
    glot = [l for l in P if l["label"] == "grocerylot"]
    reach = max(D.poly_line_dist(h["poly"], gro[0]["poly"] + [gro[0]["poly"][0]]) for h in B if h["use"] == "house") if gro else 1e9
    gsig = any(j["control"] == "signal" and D.poly_line_dist(glot[0]["poly"], [j["at"], j["at"]]) < 30 for j in L["junctions"]) if glot else False
    res("a grocery in reach", len(gro) == 1 and reach <= 800 and gsig and D.area(glot[0]["poly"]) >= D.area(gro[0]["poly"]),
        "the furthest house %d m from it; its lot (%d m2) at a signalled corner" % (reach, D.area(glot[0]["poly"]) if glot else 0))
    # The blocks already on the map are the drawing's: the same number of houses on the same block.
    diff = []
    for name, b in built.BLOCKS.items():
        cx, cz = b["square"][0] * 100, b["square"][1] * 100
        drawn = sum(1 for h in houses if abs(D.centroid(h["poly"])[0] - cx) < 50 and abs(D.centroid(h["poly"])[1] - cz) < 50)
        made = sum(1 for q in built.plan(name)[0] if q[1] in (built.SHOTGUN, built.COTTAGE))
        if drawn != made:
            diff.append((name, drawn, made))
    res("the map's blocks match the drawing", not diff, "%d built; %s" % (len(built.BLOCKS), diff or "each has the houses the drawing gives it"))
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2) and nums[-len(want):] == want, "%d numbers, legend in order" % len(want))
    print("  (%d houses, %d other buildings, %d empty lots, %d parks)" % (len(houses), len(B) - len(houses), sum(1 for l in P if l["use"] == "vacant"), len(L["parks"])))
    print("PLAN_FLATS: %s" % ("PASS" if ok else "FAIL"))
    return ok


def town():
    L = layout()
    D.dress(L["streets"])
    by = {}
    for b in L["buildings"] + L["lots"]:
        if b["label"]:
            by.setdefault(b["label"], b["poly"])
    proposed = []
    for n, kind, what, lab in ITEMS:
        p = {"n": n, "kind": kind, "what": what, "label": D.centroid(by[lab]) if lab in by else ITEM_AT[n]}
        if n == 11:
            p.update({"rect": [-7430, 8350, -7300, 8620], "hollow": True})
        proposed.append(p)
    return {
        "title": "Oxgate's glass works, viaduct and river flats, detail drawing 3 (signed off by walaby, 2026-12-14)",
        "box": BOX, "scale": 0.7, "lake": None, "plain": True,
        "new_river": {"w": D.RIVER_W, "run": [[-8230, 8240], [-8230, 9950], [-8236, 9990]]},
        "detail": L, "proposed": proposed, "rails": [RAIL, SPUR],
        "marks": [[x, z] for x, z, _ in crossings()],
        "names": [[-8040, z, nm] for z, nm in ZNAMES.items()] + [[-7850, 8640, "Second Street"], [-7950, 9930, "First Street"],
                                                                 [-8050, 9930, "Water Street"], [-7750, 9240, "Third Street"]],
        "uses": [("house", "kit houses: shotgun (narrow) and cottage"), ("tavern", "corner tavern, store or laundromat"), ("grocery", "grocery"), ("church", "church"),
                 ("civic", "school"), ("mill", "the furnace hall"), ("works", "works buildings"), ("silo", "batch bins and receiving"),
                 ("parking", "parking, truck court, cullet yard, empty lots")],
    }


# Street classes for junction control (tools/plan_junctions.py): A the two mile roads; B the way over the tracks and the street through the works.
CLASSES = {"Water Street": "A", "Bottom Road": "A", "Viaduct Street": "B", "Second Street": "B"}
_layout_plain = layout


def layout():
    return D.J.add(_layout_plain(), CLASSES, crossings())


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_flats.svg")) else 1)
