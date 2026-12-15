#!/usr/bin/env python3
"""Oxgate's university (item 19 of docs/towns/oxgate.md), between the first railroad and Tenth Street, from the
second railroad down to Main: detail drawing 5.

    python tools/plan_oxgate_university.py              runs the checks (PLAN_UNIVERSITY: PASS / FAIL)
    python tools/make_town_plan.py oxgate_university    draws it, to art/map/plan_oxgate_university.svg

The campus is ten of the map's squares, Sixth to Tenth Street and Station Street to University Avenue. No car
crosses it: the streets that would (Elm, College, Seventh, Eighth, Ninth) stop at its edge and go on as walks
under the old trees, each wide enough to be a fire lane. College Avenue comes north from the Victorian quarter
across Main and ends on Old Main's front door. North of Station Street, along the second railroad: the heating
plant (its coal comes by rail), the field house, the stadium. Between the campus and Main: student rentals on
University Avenue and a row of shops on Main, at the kit shop fronts' widths. x is east, z is south.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402
import plan_oxgate_works as W                               # noqa: E402  (the first railroad north of the station)
import plan_oxgate_quarter as Q                             # noqa: E402  (the street names east of the tracks)

ROOT = D.ROOT
BOX = [-7380, 7480, -6640, 7975]
W_LANE = 6.2
RAIL1 = W.RAIL1_N[:-1] + D.RAIL1                            # the first railroad, through the station
RAIL2 = D.RAIL2 + [[-6450, 7460]]
CX = [-7250, -7150, -7050, -6950, -6850, -6750, -6650]
XNAMES = Q.XNAMES + ["Ninth Street", "Tenth Street", "Eleventh Street"]
CAMPUS = [-7250, 7650, -6750, 7850]                         # Sixth, Station Street, Tenth, University Avenue
SHOP_WIDTHS = (7.5, 12.0, 15.0)                             # kit_shopfront_narrow, _wide, _corner (Gemini's pack)
KIT = Q.KIT
FOOTBRIDGE = [[-7335, 7650], [-7250, 7650]]                 # from the station's forecourt over the first railroad


def rail1_x(z):
    for (ax, az), (bx, bz) in zip(RAIL1, RAIL1[1:]):
        if min(az, bz) <= z <= max(az, bz) and az != bz and ax < -7200 and bx < -7200:
            return ax + (bx - ax) * (z - az) / (bz - az)


def street_list():
    s = [{"name": "Main Street", "line": [[BOX[0], 7950], [BOX[2], 7950]], "w": D.W_MAIN, "kind": "existing"},
         {"name": "University Avenue", "line": [[-7250, 7850], [BOX[2], 7850]], "w": D.W_STREET, "kind": "street"},
         {"name": "Station Street", "line": [[-7250, 7650], [BOX[2], 7650]], "w": D.W_STREET, "kind": "street"},
         {"name": "Elm Street", "line": [[BOX[0], 7750], [-7250, 7750]], "w": D.W_STREET, "kind": "street"},
         {"name": "Elm Street", "line": [[-6750, 7750], [BOX[2], 7750]], "w": D.W_STREET, "kind": "street"},
         {"name": "Sixth Street", "line": [[-7250, 7650], [-7250, 7950]], "w": D.W_STREET, "kind": "street"},
         {"name": "Tenth Street", "line": [[-6750, 7650], [-6750, 7950]], "w": D.W_STREET, "kind": "street"},
         {"name": "Eleventh Street", "line": [[-6650, 7650], [-6650, 7950]], "w": D.W_STREET, "kind": "street"}]
    for x, nm in zip(CX[1:5], XNAMES[1:5]):                  # College to Ninth: from Main to the campus's edge, no further
        s.append({"name": nm, "line": [[x, 7850], [x, 7950]], "w": D.W_STREET, "kind": "street"})
    # the campus walks, on the old streets' lines: fire lanes with bollards
    s.append({"name": "", "line": [[-7239, 7750], [-6761, 7750]], "w": W_LANE, "kind": "works"})
    for x in CX[2:5]:
        s.append({"name": "", "line": [[x, 7661], [x, 7839]], "w": W_LANE, "kind": "works"})
    for j in range(6):                                       # alleys behind Main's shops, and in the houses east of Tenth
        s.append({"name": "", "line": [[CX[j] + D.HS, 7900], [CX[j + 1] - D.HS, 7900]], "w": W_LANE, "kind": "alley"})
    for z in (7700, 7800):
        s.append({"name": "", "line": [[-6739, z], [-6661, z]], "w": W_LANE, "kind": "alley"})
    return s


def layout():
    R = D.rect
    B, P, parks = [], [], []

    def put(poly, use, storeys, label=""):
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label}
        (P if use in ("parking", "yard") else B).append(rec)

    def houses(x0, x1, zf, sgn, n, key):
        w = (x1 - x0) / n
        for k in range(n):
            nm, fw, fd = KIT[D.rng(key, sgn + 2, k) % 3]
            cx = x0 + (k + 0.5) * w
            a, b = zf + sgn * 6.0, zf + sgn * (6.0 + fd)
            put(R(cx - fw / 2, min(a, b), cx + fw / 2, max(a, b)), "rental", 2, "rentals")
    # ---- the campus ----
    parks.append(R(-7235, 7662, -7065, 7744))                               # the quad
    put(R(-7185, 7770, -7115, 7830), "civic", 4, "oldmain")                 # Old Main, on College Avenue's axis
    put(R(-7100, 7775, -7064, 7830), "church", 2, "chapel")
    put(R(-7236, 7775, -7200, 7830), "civic", 2, "president")               # the president's house, offices now
    put(R(-7036, 7664, -6964, 7742), "civic", 3, "library")
    put(R(-7036, 7758, -6964, 7836), "civic", 2, "union")                   # the student union
    put(R(-6936, 7664, -6864, 7742), "civic", 3, "science")
    put(R(-6936, 7758, -6864, 7790), "civic", 3, "lecture")
    put(R(-6936, 7804, -6864, 7836), "civic", 3, "lecture")
    for z0 in (7664, 7712):                                                 # dormitories
        put(R(-6836, z0, -6764, z0 + 30), "hotel", 4, "dorm")
    put(R(-6836, 7758, -6764, 7788), "hotel", 4, "dorm")
    put(R(-6836, 7802, -6764, 7836), "hotel", 2, "dining")                  # the dining hall
    # ---- north of Station Street, along the second railroad ----
    put(R(-7239, 7600, -7180, 7639), "works", 2, "heating")                 # the heating plant
    put(R(-7239, 7562, -7180, 7596), "yard", 0, "coal")                     # its coal yard, by the track
    put(R(-7150, 7600, -7060, 7639), "civic", 2, "fieldhouse")
    parks.append(R(-7039, 7545, -6860, 7624))                               # the stadium's field
    put(R(-7039, 7628, -6860, 7639), "civic", 1, "grandstand")
    put(R(-6839, 7545, -6761, 7639), "parking", 0, "parking")
    # ---- between the campus and Main ----
    for j in range(6):
        x0, x1 = CX[j] + D.HS, CX[j + 1] - D.HS
        if j < 5:
            houses(x0, x1, 7861, 1, 6, j)                                   # student rentals on University Avenue
        x, k = x0, 0
        while x < x1 - 0.1:                                                 # Main's shops, at the kit's widths
            left = x1 - x
            w = 15.0 if k == 0 else next((c for c in (12.0, 7.5) if D.rng(j, k) % 2 == (c == 12.0) and left - c >= 0), None)
            if w is None or left - w < 7.5:
                w = next((c for c in SHOP_WIDTHS[::-1] if c <= left + 0.01), None)
                if w is None:
                    break
            put(R(x, 7903.1, x + w, D.MAIN_N), "shops", 2 + D.rng(j, k, 7) % 2, "shops")
            x += w
            k += 1
    # ---- east of Tenth: the fire house, and houses let to students ----
    put(R(-6739, 7808, -6700, 7839), "fire", 2, "fire")                     # the fire house (37), on University Avenue at Tenth
    houses(-6695, -6661, 7839, -1, 2, 90)
    houses(-6739, -6661, 7761, 1, 6, 91)
    houses(-6739, -6661, 7739, -1, 6, 92)
    houses(-6739, -6661, 7661, 1, 6, 93)
    houses(-6739, -6661, 7861, 1, 6, 94)
    return {"streets": street_list(), "buildings": B, "lots": P, "parks": parks,
            "bridges": [{"line": FOOTBRIDGE, "w": 4}]}


ITEMS = [
    (1, "civic", "The university (19): brick halls round walks under old trees, ten squares with no car across them", None),
    (2, "civic", "Old Main, at the head of College Avenue: the avenue from the Victorian quarter ends on its door", "oldmain"),
    (3, "park", "The quad, behind Old Main", None),
    (4, "civic", "The library and the student union", "library"),
    (5, "civic", "The science hall and the lecture halls", "science"),
    (6, "retail", "The dormitories and their dining hall", "dorm"),
    (7, "civic", "The chapel, and the president's house (offices now)", "chapel"),
    (8, "trail", "The walks: Elm Street's old line and three cross walks, each a fire lane with bollards; the streets "
                 "stop at the campus's edge", None),
    (9, "works", "The heating plant and its coal yard on the second railroad; steam under every walk", "heating"),
    (10, "civic", "The field house, and the stadium with its grandstand on Station Street", "fieldhouse"),
    (11, "rail", "The students' footbridge from the station's forecourt over the first railroad to Station Street", None),
    (12, "road", "Elm Street over the first railroad (red tick), the way in from downtown; it ends at Sixth Street", None),
    (13, "retail", "Campus town: a row of shops on Main at the kit shop fronts' widths, 7.5, 12 and 15 m", "shops"),
    (14, "homes", "Student rentals on University Avenue and east of Tenth Street: the kit's foursquares, bungalows "
                  "and farmhouses, let by the room", "rentals"),
    (15, "road", "The fire house (37), on University Avenue at Tenth: the part of town between the two railroads' "
                 "south sides", "fire"),
    (16, "rail", "The second railroad (15) along the north edge, the first (14) on the west; every building 20 m clear", None),
]
ITEM_AT = {1: [-7000, 7750], 3: [-7150, 7700], 8: [-6950, 7750], 11: [-7290, 7650], 12: [-7340, 7750], 16: [-6900, 7512]}


def crossings():
    out = []
    for s in street_list():
        if s["kind"] in ("alley", "works"):
            continue
        A, Bq = s["line"][0], s["line"][-1]
        for a, b in zip(RAIL1, RAIL1[1:]):
            if D.seg_dist(A, Bq, a, b) == 0 and not any(o[2] == s["name"] for o in out):   # a crossing at a bend counts once
                out.append([round(rail1_x(A[1]), 1), A[1], s["name"]])
    return out


def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))
    B, P, S = L["buildings"], L["lots"], L["streets"]
    things = B + P
    ways = {w["name"]: w["run"] for w in m["ways"]}
    res("Main Street as on the map", all(abs(p[1] - 7950) < 0.1 for p in ways["row_5_1"] if BOX[0] <= p[0] <= BOX[2]), "z 7950")
    cells = [c for c in m["cells"] if isinstance(c, dict) and "at" in c and BOX[0] <= c["at"][0] * 100 <= BOX[2] and BOX[1] <= c["at"][1] * 100 <= BOX[3]]
    res("no block standing there today", not cells, "%d of the map's blocks inside the drawing" % len(cells))
    bad = [(t["label"] or t["use"], s["name"] or s["kind"]) for t in things + [{"poly": p, "label": "green", "use": "park"} for p in L["parks"]]
           for s in S if D.poly_line_dist(t["poly"], s["line"]) < s["w"] / 2 - 0.05]
    res("clear of every street and walk", not bad, "%d in the way%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    clash = [(a["label"], b["label"]) for i, a in enumerate(things) for b in things[i + 1:] if D.overlap(a["poly"], b["poly"])]
    clash += [(b["label"], "green") for b in things for pk in L["parks"] if D.overlap(b["poly"], pk)]
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))

    def rail_d(poly):
        return min(D.poly_line_dist(poly, RAIL1), D.poly_line_dist(poly, RAIL2))
    near = [(b["label"], round(rail_d(b["poly"]), 1)) for b in B if rail_d(b["poly"]) < 20]
    lnear = [l["label"] for l in P if rail_d(l["poly"]) < D.RAIL_HALF]
    res("20 m clear of both railroads", not near and not lnear, "%d buildings, %d lots too near%s" % (len(near), len(lnear), (": %s" % near[:3]) if near else ""))
    public = [s for s in S if s["kind"] in ("street", "existing")]
    blind = [(b["label"], D.centroid(b["poly"])) for b in B if b["use"] in ("rental", "shops", "fire")
             and min(D.poly_line_dist(b["poly"], s["line"]) - s["w"] / 2 for s in public) > 6.5]
    res("every house and shop on a street", not blind, "%d with no street front%s" % (len(blind), (": %s" % blind[:2]) if blind else ""))
    far = [(b["label"], round(d)) for b in B for q in b["poly"]
           for d in [min(D.poly_line_dist([q, q, q], s["line"]) - s["w"] / 2 for s in S)] if d > 45.7]
    res("fire access within 45.7 m", not far, "%d corners further from a street, alley or walk%s" % (len(far), (": %s" % far[:3]) if far else ""))
    # The campus: no car crosses it, and College Avenue ends on Old Main.
    cx0, cz0, cx1, cz1 = CAMPUS
    through = [s["name"] for s in public for a, b in zip(s["line"], s["line"][1:])
               if D.seg_dist(a, b, [cx0 + 10, cz0 + 10], [cx1 - 10, cz1 - 10]) == 0 or D.seg_dist(a, b, [cx0 + 10, cz1 - 10], [cx1 - 10, cz0 + 10]) == 0]
    res("no car crosses the campus", not through, "%d public streets through it; %d walks" % (len(through), sum(1 for s in S if s["kind"] == "works")))
    om = [b for b in B if b["label"] == "oldmain"][0]["poly"]
    axis = abs(D.centroid(om)[0] - CX[1]) < 1
    between = [b["label"] for b in B if b["label"] != "oldmain" and D.poly_line_dist(b["poly"], [[CX[1], 7850], [CX[1], max(q[1] for q in om)]]) < 9]
    ends = any(s["name"] == "College Avenue" and min(q[1] for q in s["line"]) == 7850 for s in public)
    res("College Avenue ends on Old Main", axis and not between and ends, "Old Main centred on x %d, nothing between it and the avenue's end" % CX[1])
    green = sum(D.area(p) for p in L["parks"] if p[0][1] > 7650)
    res("a quad", green >= 0.1 * (cx1 - cx0) * (cz1 - cz0), "%.0f%% of the campus is the quad" % (100 * green / ((cx1 - cx0) * (cz1 - cz0))))
    shops = [b for b in B if b["use"] == "shops"]
    odd = [round(max(q[0] for q in b["poly"]) - min(q[0] for q in b["poly"]), 1) for b in shops]
    odd = [w for w in odd if w not in SHOP_WIDTHS]
    res("shops at the kit's widths", shops and not odd, "%d shops, %d not 7.5, 12 or 15 m wide%s" % (len(shops), len(odd), (": %s" % odd[:4]) if odd else ""))
    cr = crossings()
    dt = {c[2]: c for c in D.level_crossings()}
    res("level crossings as downtown's", sorted(c[2] for c in cr) == ["Elm Street", "Main Street"] and all(abs(c[0] - dt[c[2]][0]) < 1 for c in cr)
        and sorted(town()["marks"]) == sorted([c[0], c[1]] for c in cr), ", ".join("%s at x %d" % (c[2], c[0]) for c in cr))
    fb = any(D.seg_dist(FOOTBRIDGE[0], FOOTBRIDGE[1], a, b) == 0 for a, b in zip(RAIL1, RAIL1[1:]))
    st = D.poly_line_dist(D.STATION, [FOOTBRIDGE[0], FOOTBRIDGE[0]]) < 12
    res("the footbridge reaches the station", fb and st, "over the first railroad, from the station's forecourt to Station Street")
    res("a pavement on both sides", *D.sidewalk_check(S))
    D.J.check(res, L["junctions"], L["xings"], CLASSES)
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2) and nums[-len(want):] == want, "%d numbers, legend in order" % len(want))
    print("  (%d campus buildings, %d shops, %d rented houses)" % (sum(1 for b in B if b["use"] in ("civic", "hotel", "church")), len(shops), sum(1 for b in B if b["use"] == "rental")))
    print("PLAN_UNIVERSITY: %s" % ("PASS" if ok else "FAIL"))
    return ok


def town():
    L = layout()
    D.dress(L["streets"])
    by = {}
    for b in L["buildings"] + L["lots"]:
        if b["label"]:
            by.setdefault(b["label"], b["poly"])
    proposed = [{"n": n, "kind": kind, "what": what, "label": D.centroid(by[lab]) if lab in by else ITEM_AT[n]} for n, kind, what, lab in ITEMS]
    L["buildings"].append({"poly": D.STATION, "use": "station", "storeys": 2, "label": ""})      # for the eye: downtown's drawing has it
    return {
        "title": "Oxgate's university, detail drawing 5 (signed off by walaby, 2026-12-14)",
        "box": BOX, "scale": 1.4, "lake": None, "plain": True,
        "detail": L, "proposed": proposed, "rails": [RAIL1, RAIL2],
        "marks": [[x, z] for x, z, _ in crossings()],
        "names": [[x, 7945, nm] for x, nm in zip(CX, XNAMES)] + [[-6740, 7850, "University Avenue"], [-6740, 7650, "Station Street"],
                                                                 [-7370, 7750, "Elm Street"], [-7370, 7950, "Main Street"]],
        "uses": [("civic", "university buildings"), ("hotel", "dormitories, the dining hall"), ("church", "chapel"),
                 ("works", "heating plant"), ("shops", "shops"), ("rental", "kit houses, let to students"), ("fire", "fire house"),
                 ("station", "the union station (downtown's drawing)"), ("parking", "parking, the coal yard")],
    }


# Street classes for junction control (tools/plan_junctions.py): A the mile road; B the avenue, the way in from downtown, the street to the hospital.
CLASSES = {"Main Street": "A", "College Avenue": "B", "Elm Street": "B", "Station Street": "B"}
_layout_plain = layout


def layout():
    return D.J.add(_layout_plain(), CLASSES, crossings())


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_university.svg")) else 1)
