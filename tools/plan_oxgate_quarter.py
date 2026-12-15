#!/usr/bin/env python3
"""Oxgate's Victorian quarter and the arena (items 21 and 24 of docs/towns/oxgate.md), east of the first railroad
from Main Street down to Viaduct Street: detail drawing 4.

    python tools/plan_oxgate_quarter.py              runs the checks (PLAN_QUARTER: PASS / FAIL)
    python tools/make_town_plan.py oxgate_quarter    draws it, to art/map/plan_oxgate_quarter.svg

Streets on the edges of the map's squares, as everywhere in Oxgate. The quarter is twelve blocks of big houses on
20 m lots, deep lawns to brick streets, a carriage house on the alley behind each, round a park of its own; about
half are flats and student rentals now. South of it the older porch houses (the kit's foursquare, bungalow and
farmhouse, a garage behind two in three) run down to Viaduct Street, where the viaduct's east ramp comes to ground.
Between Sixth Street and the tracks: the arena, its parking, a lumber and coal yard, the old coke works' cleared
site, and a filling station at the viaduct's foot. x is east, z is south.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402
import plan_oxgate_flats as F                               # noqa: E402  (the first railroad south of Main, the viaduct)

ROOT = D.ROOT
BOX = [-7470, 7930, -6930, 8800]
W_LANE = 6.2
CX = [-7250, -7150, -7050, -6950]
XNAMES = ["Sixth Street", "College Avenue", "Seventh Street", "Eighth Street"]
ZS = list(range(7950, 8751, 100))
ZNAMES = ["Main Street", "Court Street", "Walnut Street", "Poplar Street", "Oak Street", "Maple Street", "Locust Street",
          "Hickory Street", "Viaduct Street"]
WEST = {8050: -7345, 8150: -7385, 8250: -7410}             # how far west of Sixth each street runs, toward the tracks
PARK = (1, 8150)                                            # the quarter's park: (column, the street on its north)
QUARTER_SOUTH = 8350                                        # the quarter is north of Oak Street
MANSION, CARRIAGE = (12.0, 17.0), (7.0, 8.0)
KIT = [("foursquare", 10.7, 15.7), ("bungalow", 10.1, 14.8), ("farmhouse", 10.9, 14.6)]   # art/kit_*.py footprints
GARAGE = (4.9, 7.3)


def hw(z):
    return (D.W_MAIN if z == 7950 else D.W_STREET) / 2


def street_list():
    s = [{"name": "Main Street", "line": [[BOX[0], 7950], [BOX[2], 7950]], "w": D.W_MAIN, "kind": "existing"},
         {"name": "Viaduct Street", "line": [[BOX[0], 8750], [BOX[2], 8750]], "w": D.W_STREET, "kind": "street"}]
    for x, nm in zip(CX, XNAMES):
        s.append({"name": nm, "line": [[x, 7950], [x, 8750]], "w": D.W_STREET, "kind": "street"})
    for z, nm in zip(ZS[1:-1], ZNAMES[1:-1]):
        s.append({"name": nm, "line": [[WEST.get(z, -7250), z], [BOX[2], z]], "w": D.W_STREET, "kind": "street"})
    for z in ZS[:-1]:
        for j in range(3):
            if (j, z) != PARK:
                s.append({"name": "", "line": [[CX[j] + D.HS, z + 50], [CX[j + 1] - D.HS, z + 50]], "w": W_LANE, "kind": "alley"})
    return s


def layout():
    R = D.rect
    B, P, parks = [], [], []

    def put(poly, use, storeys, label=""):
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label}
        (P if use in ("parking", "yard", "vacant") else B).append(rec)

    def row(x0, x1, zf, zalley, sgn, n, key, quarter):
        """n lots from x0 to x1; the house's front at zf + sgn*setback, the outbuilding on the alley at zalley."""
        w = (x1 - x0) / n
        for k in range(n):
            cx = x0 + (k + 0.5) * w
            h = D.rng(key[0], key[1], sgn + 2, k)
            if quarter and key == (0, 8050) and sgn == 1 and k == 0:        # the stone church on Court Street
                put(R(x0 + 2, zf + 6, x0 + 18, zf + 6 + 28), "church", 3, "church")
                continue
            if quarter:
                (fw, fd), back, use, st = MANSION, 8.0, ("rental" if h % 2 else "mansion"), 3
                lab = "rental" if h % 2 else "mansion"
                out = CARRIAGE
            else:
                nm, fw, fd = KIT[h % 3]
                back, use, st, lab = 6.0, "house", 2, "porch"
                out = GARAGE if h % 3 != 2 else None
            a, b = zf + sgn * back, zf + sgn * (back + fd)
            put(R(cx - fw / 2, min(a, b), cx + fw / 2, max(a, b)), use, st, lab)
            if out:
                a, b = zalley - sgn * 1.0, zalley - sgn * (1.0 + out[1])
                put(R(cx + w / 2 - 1.5 - out[0], min(a, b), cx + w / 2 - 1.5, max(a, b)), "carriage", 1, "carriage" if quarter else "")
    for z in ZS[:-1]:
        zs, zc = z + 100, z + 50
        quarter = z < QUARTER_SOUTH
        for j in range(3):
            x0, x1 = CX[j] + D.HS, CX[j + 1] - D.HS
            if (j, z) == PARK:
                parks.append(R(x0, z + D.HS, x1, zs - D.HS))
                continue
            n = 4 if quarter else 6
            row(x0, x1, z + hw(z), zc - W_LANE / 2, 1, n, (j, z), quarter)
            row(x0, x1, zs - hw(zs), zc + W_LANE / 2, -1, n, (j, z), quarter)
    # ---- between Sixth Street and the tracks ----
    for k, x in enumerate((-7335, -7309, -7285)):                            # Main's shops, east of the crossing
        put(R(x, D.MAIN_S, x + 24, 7992), "shops", 2 + k % 2, "shops")
    put(R(-7335, 8000, -7261, 8039), "yard", 0, "plaza")                    # the arena's plaza
    put(R(-7350, 8062, -7262, 8138), "civic", 4, "arena")
    put(R(-7385, 8161, -7261, 8239), "parking", 0, "arenaparking")
    put(R(-7300, 8262, -7262, 8300), "works", 1, "lumber")                  # the lumber and coal yard's shed and office
    put(R(-7405, 8261, -7305, 8339), "yard", 0, "lumberyard")
    put(R(-7280, 8722, -7262, 8739), "tavern", 1, "gas")                    # the filling station at the viaduct's foot
    put(R(-7320, 8700, -7285, 8739), "yard", 0, "forecourt")
    put(R(-7430, 8690, -7385, 8739), "yard", 0, "substation")              # the substation's fenced yard
    put(R(-7382, 8725, -7370, 8739), "works", 1, "switchhouse")            # its switch house, door on Viaduct Street
    v = F.viaduct()
    return {"streets": street_list(), "buildings": B, "lots": P, "parks": parks,
            "bridges": [{"line": [[BOX[0], 8750], [v["east_foot"], 8750]], "w": D.W_STREET}]}


ITEMS = [
    (1, "homes", "The Victorian quarter (21): the old money's houses, brick and frame, turrets and deep porches, on "
                 "20 m lots with 8 m lawns to brick streets; twelve blocks round their own park", "mansion"),
    (2, "homes", "About half are flats and student rentals now: the same houses, more doorbells, a fire stair on "
                 "the side", "rental"),
    (3, "dark", "A carriage house on the alley behind each: garages now, some lived in", "carriage"),
    (4, "park", "The quarter's park: old trees, an iron fence, a bandstand; houses face it across Walnut and Poplar", None),
    (5, "civic", "The stone church on Court Street, the grandest in town", "church"),
    (6, "road", "Main Street (8) east of the crossing: the grandest houses face it, a funeral home and law offices "
                "among them. The map's road is straight here; draft 6 drew a bend that is not there", None),
    (7, "civic", "The arena (24), Beepis's name over the door: its door and plaza toward Main, its parking behind on "
                 "Walnut Street", "arena"),
    (8, "retail", "A short row of shops on Main by the crossing", "shops"),
    (9, "works", "The lumber and coal yard by the tracks", "lumber"),
    (10, "dark", "The old coke works' site (23): cleared, fenced, waiting", None),
    (11, "homes", "The older porch houses south of Oak Street: the kit's foursquares, bungalows and farmhouses on "
                  "14 m lots, a garage on the alley behind two in three", "porch"),
    (12, "road", "Viaduct Street (35): the viaduct's east ramp comes to ground west of Sixth Street, and every street "
                 "from Sixth east meets it on the level", None),
    (13, "retail", "A filling station at the viaduct's foot, where the works' lorries pass", "gas"),
    (14, "rail", "The first railroad (14): Main's is the only crossing at grade here (red tick); every building 20 m "
                 "clear", None),
    (15, "road", "College Avenue, north across Main to the university (19)", None),
    (16, "dark", "Alleys down every block: the carriage houses, the bins, the back gates", None),
    (17, "works", "The power substation: a fenced yard of transformers humming at the viaduct's foot, the lines from it "
                  "to both works along the railroad", "switchhouse"),
]
ITEM_AT = {4: [-7100, 8200], 6: [-7000, 7950], 10: [-7350, 8500], 12: [-7420, 8750], 14: [-7400, 8110], 15: [-7150, 8000],
           16: [-7000, 8500]}


def crossings():
    out = []
    for s in street_list():
        if s["kind"] == "alley" or s["name"] == "Viaduct Street":
            continue
        A, Bq = s["line"][0], s["line"][-1]
        if any(D.seg_dist(A, Bq, a, b) == 0 for a, b in zip(F.RAIL, F.RAIL[1:])):
            out.append([round(F.rail_x(A[1]), 1), A[1], s["name"]])
    return out


def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))
    B, P, S, v = L["buildings"], L["lots"], L["streets"], F.viaduct()
    things = B + P
    ways = {w["name"]: w["run"] for w in m["ways"]}
    res("Main Street as on the map", all(abs(p[1] - 7950) < 0.1 for p in ways["row_5_1"] if BOX[0] <= p[0] <= BOX[2]), "z 7950, straight")
    cells = [c for c in m["cells"] if isinstance(c, dict) and "at" in c and BOX[0] <= c["at"][0] * 100 <= BOX[2] and BOX[1] <= c["at"][1] * 100 <= BOX[3]]
    res("no block standing there today", not cells, "%d of the map's blocks inside the drawing" % len(cells))
    bad = [(t["label"] or t["use"], s["name"] or s["kind"]) for t in things + [{"poly": p, "label": "park", "use": "park"} for p in L["parks"]]
           for s in S if D.poly_line_dist(t["poly"], s["line"]) < s["w"] / 2 - 0.05]
    res("clear of every street and alley", not bad, "%d in the way%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    order = sorted(things, key=lambda t: min(q[1] for q in t["poly"]))
    clash = []
    for i, a in enumerate(order):
        amax = max(q[1] for q in a["poly"])
        for b in order[i + 1:]:
            if min(q[1] for q in b["poly"]) > amax:
                break
            if D.overlap(a["poly"], b["poly"]):
                clash.append((a["label"] or a["use"], b["label"] or b["use"]))
    clash += [(b["label"] or b["use"], "park") for b in things for pk_ in L["parks"] if D.overlap(b["poly"], pk_)]
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))
    near = [(b["label"] or b["use"], round(D.poly_line_dist(b["poly"], F.RAIL), 1)) for b in B if D.poly_line_dist(b["poly"], F.RAIL) < 20]
    lnear = [l["label"] for l in P if D.poly_line_dist(l["poly"], F.RAIL) < D.RAIL_HALF]
    res("20 m clear of the railroad", not near and not lnear, "%d buildings, %d lots too near%s" % (len(near), len(lnear), (": %s" % near[:3]) if near else ""))
    public = [s for s in S if s["kind"] != "alley"]

    def kerb(poly, roads):
        return min(D.poly_line_dist(poly, s["line"]) - s["w"] / 2 for s in roads
                   if not (s["name"] == "Viaduct Street" and min(q[0] for q in poly) < v["east_foot"]))
    homes = [b for b in B if b["use"] in ("mansion", "rental", "house", "church", "shops", "tavern")]
    blind = [(b["label"], D.centroid(b["poly"])) for b in homes if kerb(b["poly"], public) > 8.5]
    res("every door on a street", not blind, "%d with no street front%s" % (len(blind), (": %s" % blind[:2]) if blind else ""))
    far = [(b["label"] or b["use"], round(kerb([q, q, q], S))) for b in B for q in b["poly"] if kerb([q, q, q], S) > 45.7]
    res("fire access within 45.7 m", not far, "%d corners further from a street or alley%s" % (len(far), (": %s" % far[:3]) if far else ""))
    # The quarter: big lots, a carriage house behind every house, about half of them flats now.
    big = [b for b in B if b["use"] in ("mansion", "rental")]
    carr = [b for b in B if b["label"] == "carriage"]
    share = sum(1 for b in big if b["use"] == "rental") / max(len(big), 1)
    res("the quarter's houses", len(big) >= 80 and len(carr) == len(big) and 0.4 <= share <= 0.6,
        "%d big houses, %d carriage houses, %.0f%% flats now" % (len(big), len(carr), 100 * share))
    pk = L["parks"][0]
    facing = [b for b in big if D.poly_line_dist(b["poly"], pk + [pk[0]]) < 8 + D.W_STREET + 1]
    res("houses face the park", len(facing) >= 8, "%d big houses across Walnut and Poplar from it" % len(facing))
    lonely = [b for b in B if b["use"] in ("mansion", "rental", "house") and D.poly_line_dist(b["poly"], pk + [pk[0]]) > 600]
    res("the park within 600 m of every house", not lonely, "%d further (the south side's own park, item 25, is the nearer one for the last rows)" % len(lonely))
    # The viaduct comes to ground before the first street that meets it, and matches the flats' drawing.
    meets = [s["name"] for s in public if s["line"][0][0] == s["line"][-1][0] and F.viaduct_height(s["line"][0][0]) > 0.01]
    res("the viaduct lands before Sixth", v["east_foot"] < CX[0] - D.HS and not meets and BOX[0] < v["east_foot"],
        "its east ramp ends at x %d, %d m short of Sixth Street; %d streets meet a ramp" % (v["east_foot"], CX[0] - v["east_foot"], len(meets)))
    cr = crossings()
    same = [c for c in D.level_crossings() if c[2] == "Main Street"]
    res("one level crossing, as downtown's", [c[2] for c in cr] == ["Main Street"] and same and abs(cr[0][0] - same[0][0]) < 1 and town()["marks"] == [[cr[0][0], cr[0][1]]],
        "Main Street at x %d" % cr[0][0] if cr else "none found")
    arena = [b for b in B if b["label"] == "arena"][0]
    lot = [l for l in P if l["label"] == "arenaparking"][0]
    res("the arena has its parking", D.poly_line_dist(arena["poly"], lot["poly"] + [lot["poly"][0]]) <= D.W_STREET + 4 and D.area(lot["poly"]) >= D.area(arena["poly"]),
        "%d m2 of parking across Walnut Street from a %d m2 arena" % (D.area(lot["poly"]), D.area(arena["poly"])))
    res("a pavement on both sides", *D.sidewalk_check(S))
    D.J.check(res, L["junctions"], L["xings"], CLASSES)
    sub = [l for l in P if l["label"] == "substation"]
    home = min(D.poly_line_dist(b["poly"], sub[0]["poly"] + [sub[0]["poly"][0]]) for b in B if b["use"] in ("mansion", "rental", "house")) if sub else 0
    ground = sub and min(q[0] for q in sub[0]["poly"]) > v["east_foot"] and abs(max(q[1] for q in sub[0]["poly"]) - (8750 - D.W_STREET / 2)) < 0.1
    res("the substation", len(sub) == 1 and home >= 30 and ground and D.poly_line_dist(sub[0]["poly"], F.RAIL) >= 20,
        "on Viaduct Street at ground level, %d m from the nearest house, %d m from the track" % (home, D.poly_line_dist(sub[0]["poly"], F.RAIL) if sub else 0))
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2) and nums[-len(want):] == want, "%d numbers, legend in order" % len(want))
    print("  (%d big houses, %d porch houses, %d outbuildings)" % (len(big), sum(1 for b in B if b["use"] == "house"), sum(1 for b in B if b["use"] == "carriage")))
    print("PLAN_QUARTER: %s" % ("PASS" if ok else "FAIL"))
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
        if n == 10:
            p.update({"rect": [-7440, 8361, -7261, 8639], "hollow": True})
        proposed.append(p)
    return {
        "title": "Oxgate's Victorian quarter and the arena, detail drawing 4 (signed off by walaby, 2026-12-14)",
        "box": BOX, "scale": 1.2, "lake": None, "plain": True,
        "detail": L, "proposed": proposed, "rails": [F.RAIL],
        "marks": [[x, z] for x, z, _ in crossings()],
        "names": [[x, 8745, nm] for x, nm in zip(CX, XNAMES)] + [[-7240 if z > 8250 else -7140, z, nm] for z, nm in zip(ZS, ZNAMES)],
        "uses": [("mansion", "big Victorian house, one family"), ("rental", "the same, flats and student rentals now"),
                 ("carriage", "carriage house or garage"), ("house", "kit porch house: foursquare, bungalow, farmhouse"),
                 ("church", "church"), ("civic", "the arena"), ("shops", "shops"), ("tavern", "filling station"),
                 ("works", "lumber yard's shed"), ("parking", "parking, yards, the plaza")],
    }


# Street classes for junction control (tools/plan_junctions.py): A the mile road; B the way over the tracks and the avenue to the university.
CLASSES = {"Main Street": "A", "Viaduct Street": "B", "College Avenue": "B"}
_layout_plain = layout


def layout():
    return D.J.add(_layout_plain(), CLASSES, crossings())


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_quarter.svg")) else 1)
