#!/usr/bin/env python3
"""Oxgate's cereal works (items 10 and 11 of docs/towns/oxgate.md), the second detail drawing.

    python tools/plan_oxgate_works.py              runs the checks (PLAN_WORKS: PASS / FAIL)
    python tools/make_town_plan.py oxgate_works    draws it, to art/map/plan_oxgate_works.svg

The works stand between Water Street on the bank and Mill Street's far side, from Oat Street (the north side's
houses across it) to the second railroad. Two public roads run through them and stay public: Mill Street (36),
from the north side to the subway (17) and downtown, and Market Road, the farmers' diagonal already on the map
(farm_town_link). The works grew up round both and cross them by conveyor bridges. Grain comes in by rail on a
siding at the west end; cereal goes out by truck from a court on Water Street, the mile road, so no lorry needs a
side street or the subway. The geometry and the downtown's own numbers come from tools/plan_oxgate_downtown.py.
x is east, z is south.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402  (the geometry, the railroads, Market Road)

ROOT = D.ROOT
BOX = [-8360, 6900, -7180, 7620]
W_LANE = 6.2                                                # a works road: a fire lane's 20 ft at least (IFC 503.2.1)
SPUR = [[-7770, 7539], [-7840, 7470], [-8020, 7470]]        # the siding off the second railroad, into the elevator
RAIL1_N = [[-6600, 7050], [-7250, 7450], [-7270, 7540]]       # the first railroad north of the station (draft 6)
SPUR_HALF = 3                                               # the siding's own ground either side of its centre


def market_x(z):
    """Market Road's centre line, x at a given z (one straight line through here)."""
    (ax, az), (bx, bz) = D.MARKET[0], D.MARKET[-1]
    return ax + (bx - ax) * (z - az) / (bz - az)


def street_list():
    return [
        {"name": "Water Street", "line": [[-8050, 6900], [-8050, 7620]], "w": D.W_WATER, "kind": "existing"},
        {"name": "Market Road", "line": [[-7175, 6900], [-7737.5, 7575]], "w": D.W_MARKET, "kind": "existing"},
        {"name": "Mill Street", "line": [[-7450, 6900], [-7450, 7620]], "w": D.W_STREET, "kind": "street"},
        {"name": "Oat Street", "line": [[-8050, 7050], [-7180, 7050]], "w": D.W_STREET, "kind": "street"},
        {"name": "Depot Street", "line": [[-8050, 7650], [-7330, 7650]], "w": D.W_STREET, "kind": "street"},
        # the works' own roads, gated: the yard road from Water Street to the gate, a lane between the old mills,
        # and a cross road down the middle of the plant
        {"name": "", "line": [[D.WATER_EAST, 7240], [market_x(7240) - 9, 7240]], "w": W_LANE, "kind": "works"},
        {"name": "", "line": [[D.WATER_EAST, 7145], [-7461, 7145]], "w": W_LANE, "kind": "works"},
        {"name": "", "line": [[-7850, 7243], [-7850, 7395]], "w": W_LANE, "kind": "works"},
        {"name": "", "line": [[-7990, 7395], [market_x(7395) - 9, 7395]], "w": W_LANE, "kind": "works"},
        {"name": "", "line": [[-7439, 7375], [-7300, 7375]], "w": W_LANE, "kind": "works"},
    ]


def octagon(cx, cz, r):
    return [[cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cz + r * math.sin(math.pi / 8 + k * math.pi / 4)] for k in range(8)]


def layout():
    R = D.rect
    B, P = [], []
    W, E = [-8000, 7300], [-7200, 7300]                       # a point west of Market Road, and one east of it

    def put(poly, use, storeys, label="", keep=None):
        if keep is not None:                                 # which side of Market Road it stands on
            poly = D.side_clip(poly, D.MARKET[0], D.MARKET[-1], D.W_MARKET / 2 + 1, keep)
        poly = D.trim(poly)                                  # back from Market Road and the first railroad
        if poly is None:
            return
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label}
        (P if use in ("parking", "truck", "carlot") else B).append(rec)
    # North of the yard road: the old mill wing, two rows of long mills along Oat Street and the lane, dark.
    for (x0, x1) in ((D.WATER_EAST, -7860), (-7852, -7660), (-7652, -7461)):
        put(R(x0, 7061, x1, 7141.9), "dark", 5, "oldmill", W)
        put(R(x0, 7148.1, x1, 7236.9), "dark", 4, "oldmill", W)
    # The plant, south of the yard road and west of Market Road.
    put(R(D.WATER_EAST, 7243.1, -7990, 7391.5), "truck", 0, "trucks")                 # the truck court, its gate on Water Street
    put(R(-7985, 7249, -7860, 7391.5), "works", 2, "warehouse")               # the finished-goods warehouse, docks on the court
    put(R(-7840, 7249, -7550, 7391.5), "mill", 6, "mills", W)                  # the mills
    put(R(-7815, 7398.5, -7550, 7440), "works", 3, "ovens", W)                 # cooking, flaking, toasting
    put(R(-7985, 7398.5, -7880, 7440), "silo", 8, "silos")                    # the grain bins
    put(R(-7870, 7398.5, -7855, 7440), "silo", 8, "")                         # the bins' headhouse stair
    B.append({"poly": R(-8030, 7458, -8000, 7482), "use": "silo", "storeys": 2, "label": "receiving"})   # over the siding
    # The wedge between Market Road and Mill Street: the packaging hall.
    put(R(-7720, 7249, -7461, 7518), "works", 2, "packing", E)
    # East of Mill Street.
    put(R(-7439, 7249, -7408, 7292), "church", 2, "church")                 # older than the works, still on Mill Street
    put(R(-7439, 7300, -7392, 7365), "carlot", 0, "carlot")                 # across from the gate
    put(R(-7380, 7249, -7300, 7365), "parking", 0, "staff")                 # the staff car park
    put(R(-7439, 7381.5, -7340, 7420), "works", 2, "boiler")                  # the boiler house
    B.append({"poly": octagon(-7320, 7400, 5), "use": "dark", "storeys": 12, "label": "stack"})      # the smokestack
    B.append({"poly": octagon(-7420, 7445, 7), "use": "mill", "storeys": 10, "label": "tower"})     # the water tower
    # Between Mill Street and Market Road, north of their meeting: the gate and the time office.
    put(R(-7439, 7061, -7380, 7110), "works", 1, "gate", W)
    put(R(-7400, 7061, -7290, 7230), "parking", 0, "staff", E)
    conveyors = [[[market_x(7320) - 22, 7320], [market_x(7320) + 22, 7320]],   # mills to packing, over Market Road
                 [[-7465, 7400], [-7435, 7400]]]                               # steam from the boiler house, over Mill Street
    return {"streets": street_list(), "buildings": B, "lots": P, "conveyors": conveyors}


ITEMS = [
    (1, "works", "The cereal works, Beepis's giant (10): grain comes in by rail at the west end, cereal leaves by truck "
                 "on Water Street, and the whole north side smells of toasting oats at six in the morning", None),
    (2, "works", "The grain elevator: concrete bins on the siding, the receiving shed over the track where the hopper "
                 "cars empty", "silos"),
    (3, "works", "The mills: six storeys of brick, the oldest part still running", "mills"),
    (4, "works", "Cooking, flaking and toasting: the ovens' hall along the railroad", "ovens"),
    (5, "works", "The packaging hall, in the wedge between Market Road and Mill Street, joined to the mills by a "
                 "conveyor bridge over Market Road", "packing"),
    (6, "works", "The finished-goods warehouse, its docks on a truck court off Water Street: lorries reach the "
                 "national road without a side street or the subway", "warehouse"),
    (7, "dark", "The old mill wing (11): two rows of long brick mills on Oat Street, dark since the layoffs, "
                "broken panes and a faded sign", "oldmill"),
    (8, "works", "The boiler house and the smokestack seen from everywhere; a steam pipe over Mill Street", "stack"),
    (9, "civic", "The water tower with the company's name", "tower"),
    (10, "road", "Mill Street (36), public through the works from the north side to the subway (17) and downtown, "
                 "under the steam pipe", None),
    (11, "road", "Market Road, public, already on the map: the works grew up on both sides of the farmers' road; it "
                 "and Mill Street meet at the works' gate", None),
    (12, "civic", "The gate and time office, where the shifts walk in from the north side", "gate"),
    (13, "civic", "The church that would not sell: older than the works, still on Mill Street", "church"),
    (14, "retail", "A used car lot across from the gate: the works' paydays are its busy weekends", "carlot"),
    (15, "dark", "Staff parking, beyond Mill Street", "staff"),
    (16, "dark", "The works' own roads, gated: the yard road from Water Street to the gate, the lane between the old "
                 "mills, the cross road; a fire lane within 150 ft of every wall", None),
    (17, "rail", "The siding off the second railroad, into the receiving shed", None),
    (18, "road", "Oat Street, the works' north edge; the north side's houses across it", None),
    (19, "trail", "The canal trail (9) along the bank, into the riverside park", None),
    (20, "rail", "The second railroad (15) along the south edge, crossed at grade by Water Street and Market Road; "
                 "the first (14) to the east, past the station (16)", None),
]
ITEM_AT = {1: [-7700, 7200], 10: [-7450, 6980], 11: [-7260, 6990], 16: [-7920, 7145], 17: [-7900, 7470],
           18: [-7700, 7050], 19: [-8100, 7000], 20: [-8160, 7505]}


def crossings():
    out = []
    for s in street_list():
        if s["kind"] != "existing":
            continue
        for k in range(len(D.RAIL2) - 1):
            A, Bq = s["line"][0], s["line"][-1]
            C, E = D.RAIL2[k], D.RAIL2[k + 1]
            if D.seg_dist(A, Bq, C, E) == 0:
                d = (Bq[0] - A[0]) * (E[1] - C[1]) - (Bq[1] - A[1]) * (E[0] - C[0])
                t = ((C[0] - A[0]) * (E[1] - C[1]) - (C[1] - A[1]) * (E[0] - C[0])) / d
                out.append([round(A[0] + t * (Bq[0] - A[0]), 1), round(A[1] + t * (Bq[1] - A[1]), 1), s["name"]])
    return out


def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and good
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))
    B, P, S = L["buildings"], L["lots"], L["streets"]
    things = B + P
    ways = {w["name"]: w["run"] for w in m["ways"]}
    wat = all(abs(p[0] + 8050) < 0.1 for p in ways["col_-5_1"] if BOX[1] <= p[1] <= BOX[3])
    ftl = ways["farm_town_link"]
    mk = all(abs(market_x(p[1]) - p[0]) < 0.1 for p in ftl if BOX[1] <= p[1] <= BOX[3])
    res("Water St, Market Rd as on the map", wat and mk, "Water x -8050; Market Road on farm_town_link's points")
    cells = [c for c in m["cells"] if isinstance(c, dict) and "at" in c and BOX[0] <= c["at"][0] * 100 <= BOX[2] and BOX[1] <= c["at"][1] * 100 <= BOX[3]]
    res("no block standing there today", not cells, "%d of the map's blocks inside the drawing" % len(cells))
    bad = []
    for t in things:
        for s in S:
            ln = s["line"]
            for j in range(len(ln) - 1):
                if D.poly_line_dist(t["poly"], [ln[j], ln[j + 1]]) < s["w"] / 2 - 0.05:
                    bad.append((t["label"] or t["use"], s["name"] or "works road"))
    res("public roads kept open", not bad, "%d buildings or lots in a road%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    clash = [(a["label"] or a["use"], b["label"] or b["use"]) for i, a in enumerate(things) for b in things[i + 1:] if D.overlap(a["poly"], b["poly"])]
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))
    def rail_d(t):
        return min(D.poly_line_dist(t["poly"], r) for r in (RAIL1_N, D.RAIL1, D.RAIL2))
    near = [(b["label"] or b["use"], round(rail_d(b), 1)) for b in B if rail_d(b) < 20]
    res("20 m clear of the main lines", not near, "%d too near%s" % (len(near), (": %s" % near[:3]) if near else ""))
    onspur = [t["label"] or t["use"] for t in things if t["label"] != "receiving" and D.poly_line_dist(t["poly"], SPUR) < SPUR_HALF]
    spur_road = [s["name"] or "works road" for s in S if any(D.seg_dist(s["line"][j], s["line"][j + 1], SPUR[k], SPUR[k + 1]) < s["w"] / 2 + SPUR_HALF
                 for j in range(len(s["line"]) - 1) for k in range(len(SPUR) - 1))]
    res("the siding crosses nothing", not onspur and not spur_road, "%d on it, %d roads across it" % (len(onspur), len(spur_road)))
    wet = [t for t in things if min(q[0] for q in t["poly"]) < D.BANK + 20 - 0.05]
    res("20 m back from the river's bank", not wet, "%d nearer" % len(wet))
    far = []
    for b in B:
        for q in b["poly"]:
            d = min(D.poly_line_dist([q, q, q], s["line"]) - s["w"] / 2 for s in S)
            if d > 45.7:
                far.append((b["label"] or b["use"], round(d)))
    res("fire access within 45.7 m", not far, "%d corners further from a road or works road%s" % (len(far), (": %s" % far[:6]) if far else ""))
    # The lorries: the truck court opens on Water Street, the mile road; the warehouse's docks open on the court.
    court = [l for l in P if l["label"] == "trucks"]
    wh = [b for b in B if b["label"] == "warehouse"]
    on_water = court and D.poly_line_dist(court[0]["poly"], [[-8050, 6900], [-8050, 7620]]) <= D.W_WATER / 2 + 0.5
    docks = court and wh and D.poly_line_dist(wh[0]["poly"], court[0]["poly"] + [court[0]["poly"][0]]) <= 6
    res("lorries out by Water Street", bool(on_water and docks), "the court on Water Street, the warehouse's docks on the court")
    cr = crossings()
    names = sorted(c[2] for c in cr)
    res("level crossings as downtown's", names == ["Market Road", "Water Street"] and
        all(any(abs(c[0] - d[0]) < 1 and abs(c[1] - d[1]) < 1 for d in D.level_crossings()) for c in cr),
        "%s over the second railroad, the same points as the downtown drawing" % " and ".join(names))
    res("a pavement on both sides", *D.sidewalk_check(S))
    D.J.check(res, L["junctions"], L["xings"], CLASSES)
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2) and nums[-len(want):] == want, "%d numbers, legend in order" % len(want))
    print("  (%d buildings, %d lots; %d roads, %d of them the works' own)" % (len(B), len(P), len(S), sum(1 for s in S if s["kind"] == "works")))
    print("PLAN_WORKS: %s" % ("PASS" if ok else "FAIL"))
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
        p = {"n": n, "kind": kind, "what": what}
        p["label"] = D.centroid(by[lab]) if lab in by else ITEM_AT[n]
        if n == 19:
            p["line"] = [[-8100, 6900], [-8100, 7620]]
        proposed.append(p)
    return {
        "title": "Oxgate's cereal works, detail drawing 2 (signed off by walaby, 2026-12-14): Beepis between the bank and Mill Street",
        "box": BOX, "scale": 1.0, "lake": None, "plain": True,
        "new_river": {"w": D.RIVER_W, "run": [[-8230, 6900], [-8230, 7620]]},
        "detail": L, "proposed": proposed,
        "rails": [RAIL1_N, D.RAIL1, D.RAIL2, SPUR],
        "marks": [[x, z] for x, z, _ in crossings()],
        "subway": [-7450, 7540],
        "names": [[-8040, 7050, "Oat Street"], [-7440, 6960, "Mill Street"], [-8040, 6960, "Water Street"], [-7240, 6975, "Market Road"]],
        "uses": [("mill", "mills, the water tower"), ("works", "works buildings"), ("silo", "grain bins and receiving"),
                 ("dark", "dark since the layoffs; the smokestack"), ("church", "church"), ("parking", "parking, truck court, car lot")],
    }


# Street classes for junction control (tools/plan_junctions.py): A the mile road; B the two public roads through the works.
CLASSES = {"Water Street": "A", "Market Road": "B", "Mill Street": "B"}
_layout_plain = layout


def layout():
    return D.J.add(_layout_plain(), CLASSES, crossings())


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_works.svg")) else 1)
