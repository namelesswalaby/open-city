#!/usr/bin/env python3
"""Oxgate's crossroads (items 29, 22 and 27 of docs/towns/oxgate.md): the highway's strip, the mall and the
hospital, where the highway meets the national road. Detail drawing 6.

    python tools/plan_oxgate_crossroads.py              runs the checks (PLAN_CROSSROADS: PASS / FAIL)
    python tools/make_town_plan.py oxgate_crossroads    draws it, to art/map/plan_oxgate_crossroads.svg

The highway (col_-4_2, x -6450) and Main (row_5_1, z 7950) are on the map already, two lanes each today; the
plan makes the highway four lanes with a raised median. Three signals, 300 m apart: Station Street, Main (the
crossroads), and the mall's drive. Every other side street meets the highway right-in, right-out, with no gap
in the median. A strip business within 60 m of a signal has no driveway on the highway: it is reached from its
side street or the back street. Others share one driveway a row. The hospital's emergency entrance is on
Station Street, behind it, away from Main. x is east, z is south.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_oxgate_downtown as D                            # noqa: E402

ROOT = D.ROOT
BOX = [-6665, 7440, -5925, 8465]
HWY_X, W_HWY = -6450, 40
RAIL2 = [[-6700, 7500], [-6450, 7449], [-4850, 7294]]       # the second railroad (draft 6, item 15); its corner at the highway 11 m north of 7460, clear of the built self-storage (Emmett's ruling (E), 2026-12-23)
W_LANE, W_DRIVE = 6.2, 7.3
SIGNALS = [7650, 7950, 8250]                                # on the highway: Station Street, Main, the mall's drive
CORNER_CLEAR = 60                                           # no driveway on the highway nearer a signal than this
ROWS = list(range(7550, 8450, 100))                         # each strip row runs from this street to the next
SHOP_WIDTHS = (7.5, 12.0, 15.0)
SPACE_M2, MALL_RATIO = 30.0, 4.5                            # a parking space with its aisle; spaces per 100 m2 of shops
TOWER = [-5985, 8415]                                       # the town's water tower (art/kit_water_tower.py), its legs' middle
ER_DOOR = [-6125, 7661]                                     # the ambulance entrance, on Station Street's kerb

# The strip: for each row, (west side, east side): (name, width, depth, forecourt) of the building on its pad.
STRIP = {
    7550: (("tire shop", 24, 18, 22), ("medical supply", 30, 16, 16)),
    7650: (("motel", 60, 12, 30), ("pharmacy", 30, 24, 18)),
    7750: (("car dealer", 34, 20, 26), ("fast food", 12, 20, 24)),
    7850: (("gas station", 18, 17, 20), ("bank", 20, 18, 16)),
    7950: (("drugstore", 30, 22, 18), ("gas station", 18, 17, 22)),
    8050: (("fast food", 12, 20, 28), ("diner", 9, 18, 15)),
    8150: (("strip mall", 36, 14.2, 24), ("muffler shop", 22, 16, 20)),
    8250: (("car wash", 10, 26, 18), ("shoe outlet", 30, 20, 26)),
    8350: (("used cars", 14, 10, 30), ("strip mall", 36, 14.2, 16)),
}


def street_list():
    s = [{"name": "The highway", "line": [[HWY_X, BOX[1]], [HWY_X, BOX[3]]], "w": W_HWY, "kind": "existing"},
         {"name": "Main Street", "line": [[BOX[0], 7950], [BOX[2], 7950]], "w": D.W_MAIN, "kind": "existing"},
         {"name": "Station Street", "line": [[BOX[0], 7650], [-5950, 7650]], "w": D.W_STREET, "kind": "street"}]
    for x, nm in ((-6650, "Eleventh Street"), (-6550, "Twelfth Street"), (-6350, "Thirteenth Street"), (-5950, "Seventeenth Street")):
        s.append({"name": nm, "line": [[x, 7550], [x, 8450]], "w": D.W_STREET, "kind": "street"})
    s.append({"name": "Sixteenth Street", "line": [[-6050, 7550], [-6050, 7950]], "w": D.W_STREET, "kind": "street"})
    names = {7550: "Rail Street", 7750: "Elm Street", 7850: "University Avenue", 8050: "Court Street", 8150: "Walnut Street",
             8250: "Poplar Street", 8350: "Oak Street", 8450: "Maple Street"}
    for z, nm in names.items():                              # west of the highway: every street reaches it
        s.append({"name": nm, "line": [[BOX[0], z], [HWY_X - W_HWY / 2, z]], "w": D.W_STREET, "kind": "street"})
    for z in (7550, 7850, 8050, 8450):                       # east of it: round the hospital and the mall
        s.append({"name": names[z], "line": [[HWY_X + W_HWY / 2, z], [-5950, z]], "w": D.W_STREET, "kind": "street"})
    s.append({"name": "Mall Drive", "line": [[HWY_X - W_HWY / 2, 8250], [-6300, 8250]], "w": D.W_STREET, "kind": "street"})
    s.append({"name": "Mall Drive", "line": [[-6150, 8050], [-6150, 8170]], "w": D.W_STREET, "kind": "street"})
    # the mall's ring road, the hospital's drive, the alleys behind the flats: all fire lanes
    s.append({"name": "", "line": [[-6300, 8170], [-6020, 8170], [-6020, 8320], [-6300, 8320], [-6300, 8170]], "w": W_DRIVE, "kind": "works"})
    s.append({"name": "", "line": [[-6339, 7775], [-6061, 7775]], "w": W_DRIVE, "kind": "works"})
    for z in ROWS:
        s.append({"name": "", "line": [[-6639, z + 50], [-6561, z + 50]], "w": W_LANE, "kind": "alley"})
    return s


def driveways():
    """[x, z, side]: the strip's shared driveways on the highway, one a row, none within 60 m of a signal."""
    out = []
    for z in ROWS:
        if min(abs(z + 50 - sg) for sg in SIGNALS) >= CORNER_CLEAR:
            out += [[HWY_X - W_HWY / 2, z + 50, "west"], [HWY_X + W_HWY / 2, z + 50, "east"]]
    return out


def layout():
    R = D.rect
    B, P = [], []

    def put(poly, use, storeys, label="", name=""):
        rec = {"poly": [[round(a, 1), round(b, 1)] for a, b in poly], "use": use, "storeys": storeys, "label": label, "name": name}
        (P if use in ("parking", "yard") else B).append(rec)
    hz = lambda z: (D.W_MAIN if z == 7950 else D.W_STREET) / 2
    # ---- the strip, both sides of the highway ----
    # Most pads are shopping centers (walaby, 2026-12-15: "the lots are too spacious ... an anchor store and make money
    # renting the rest of it"; Windows 361 to 363): what stands on them is the game's own, tools/make_oxgate_crossroads.py
    # TABLE, so the drawing and the map cannot part. The anchor and its rented bays are one building ("center"), each
    # outparcel a strip business; the two car lots keep one business and a forecourt, as STRIP has them.
    import make_oxgate_crossroads as M                      # (here, not at the top: it reads this file)
    for z in ROWS:
        z0, z1 = z + hz(z), z + 100 - hz(z + 100)
        for side, (name, w, d, fore) in zip(("west", "east"), STRIP[z]):
            x0, x1 = (-6539, HWY_X - W_HWY / 2) if side == "west" else (HWY_X + W_HWY / 2, -6361)
            put(R(x0, z0, x1, z1), "parking", 0, "pad")
            zc = (z0 + z1) / 2
            c = M.center(z, side)
            if c is not None:
                mx = M.square(z, side)[0] * M.CELL
                spec = M.CENTERS[(z, side)]
                back = [b for b in c[0] if not b[0].startswith("Out")]
                bx0 = min(b[6][0] for b in back); bx1 = max(b[6][1] for b in back)
                bz0 = min(b[3] - b[7] / 2 for b in back); bz1 = max(b[3] + b[7] / 2 for b in back)
                put(R(mx + bx0, zc + bz0, mx + bx1, zc + bz1), "shops", 1 if back[0][1][0] != "kit_motor_court" else 2, "center", spec["title"])
                for label, model, x, zz, face, units, (ox0, ox1), w_ in c[0]:
                    if label.startswith("Out"):
                        put(R(mx + ox0, zc + zz - w_ / 2, mx + ox1, zc + zz + w_ / 2), "tavern", 1, "strip", label[3:])
                continue
            if side == "west":
                put(R(x1 - fore - d, zc - w / 2, x1 - fore, zc + w / 2), "tavern", 1 if name != "motel" else 2, "strip", name)
            else:
                put(R(x0 + fore, zc - w / 2, x0 + fore + d, zc + w / 2), "tavern", 1, "strip", name)
    # ---- west of Twelfth Street: flats behind the strip, shops on Main ----
    for z in ROWS:
        z0, z1 = z + hz(z), z + 100 - hz(z + 100)
        for front, za in ((z0, 1), (z1, -1)):
            if front in (D.MAIN_N, D.MAIN_S):                        # Main's two sides: shops at the kit's widths
                x = -6639
                for w in (15.0, 12.0, 12.0, 12.0, 12.0, 7.5, 7.5):
                    put(R(x, min(front, front + za * 34), x + w, max(front, front + za * 34)), "shops", 2, "shops")
                    x += w
            else:
                put(R(-6636, min(front + za * 5, front + za * 19), -6564, max(front + za * 5, front + za * 19)), "flats", 3, "flats")
    # ---- the hospital, north-east of the crossroads ----
    put(R(-6320, 7700, -6160, 7768), "civic", 5, "hospital")
    put(R(-6150, 7668, -6100, 7730), "fire", 2, "emergency")                # the emergency wing, its door on Station Street
    put(R(-6150, 7735, -6080, 7768), "civic", 4, "wing")                    # the wing with Beepis's name on it
    put(R(-6339, 7782, -6160, 7839), "parking", 0, "visitors")
    put(R(-6150, 7782, -6061, 7839), "parking", 0, "staff")
    for k, x in enumerate((-6335, -6240, -6145)):                           # medical offices across Station Street
        put(R(x, 7603, x + 80, 7639), "office", 2, "medical")
    put(R(-6339, 7561, -6061, 7597), "parking", 0, "medpark")
    put(R(-6036, 7664, -5964, 7700), "office", 3, "medical")                # east of Sixteenth: a clinic and a nursing home
    put(R(-6036, 7790, -5964, 7836), "flats", 2, "nursing")
    put(R(-6036, 7706, -5964, 7784), "parking", 0, "clinicpark")
    # ---- Main's north side, between the hospital and the crossroads' east arm ----
    for x, w, d, name in ((-6335, 60, 14, "hotel"), (-6250, 14, 20, "restaurant"), (-6200, 20, 18, "bank"), (-6140, 30, 22, "florist and uniforms")):
        put(R(x, D.MAIN_N - 18 - d, x + w, D.MAIN_N - 18), "tavern", 3 if name == "hotel" else 1, "drag", name)
    put(R(-6339, 7861, -6061, D.MAIN_N), "parking", 0, "dragpark")
    put(R(-6039, 7861, -5961, D.MAIN_N), "parking", 0, "dragpark")
    put(R(-6030, 7885, -5970, 7920), "tavern", 1, "drag", "car dealer")
    # ---- the mall, south-east of the crossroads ----
    put(R(-6280, 8190, -6040, 8300), "shops", 2, "mall")
    put(R(-6339, 8061, -6161, 8164), "parking", 0, "mallpark")
    put(R(-6139, 8061, -5961, 8164), "parking", 0, "mallpark")
    put(R(-6339, 8326, -5961, 8439), "parking", 0, "mallpark")
    put(R(-6339, 8170, -6306, 8239), "parking", 0, "mallpark")
    put(R(-6339, 8261, -6306, 8320), "parking", 0, "mallpark")
    put(R(-6014, 8170, -5961, 8320), "parking", 0, "mallpark")
    for x, w, name in ((-6330, 12, "fast food"), (-6270, 26, "tire centre"), (-6120, 14, "restaurant"), (-6060, 30, "furniture")):   # Main's south side
        put(R(x, 7980, x + w, 8000), "tavern", 1, "drag", name)
    put(R(-6339, D.MAIN_S, -5961, 8039), "parking", 0, "dragpark")
    # Main's two sides packed (walaby, 2026-12-15; Windows 367): the rented shops and the grocery between the businesses
    # above, on their front line, as tools/make_oxgate_hospital.py builds them.
    import make_oxgate_hospital as H                        # (here, not at the top: it reads this file)
    for sb in ("mainnorth", "mainsouth"):
        for nm, kind, x0, count, front, face in H.SUPER[sb].get("fills", []):
            _, w, d, _, _ = H.FILLS[kind]
            sgn = 1 if face == "n" else -1
            put(R(x0, min(front, front + sgn * d), x0 + count * w, max(front, front + sgn * d)), "tavern", 1, "drag",
                "grocery" if kind == "grocery" else "shops")
    put([[TOWER[0] + 6 * __import__("math").cos(k * 0.7854 + 0.3927), TOWER[1] + 6 * __import__("math").sin(k * 0.7854 + 0.3927)] for k in range(8)], "tower", 9, "tower")
    return {"streets": street_list(), "buildings": B, "lots": P, "parks": [],
            "conveyors": [[[x, z], [x + (-12 if side == "west" else 12), z]] for x, z, side in driveways()]}


ITEMS = [
    (1, "road", "The crossroads (29): the highway and the national road meet at signals, crossings on all four arms "
                "with a refuge in the highway's median", None),
    (2, "road", "The highway (40), four lanes and a raised median through town; signals at Station Street, Main and "
                "the mall's drive, 300 m apart (rings); every other side street is right-in, right-out", None),
    (3, "retail", "The strip (22): shopping centers on the pads, an anchor and rented bays across the back, shared "
                  "parking, outparcels facing the highway behind a planted strip and their tall signs; two car lots", "strip"),
    (4, "retail", "Shared driveways (short bars): one a row, and none within 60 m of a signal, where the pad is "
                  "entered from its side street instead", None),
    (5, "homes", "Flats behind the strip, three storeys, on Eleventh and Twelfth Streets", "flats"),
    (6, "civic", "The hospital (27), five storeys, its front to University Avenue's side and its car parks", "hospital"),
    (7, "road", "The emergency entrance, on Station Street behind the hospital: an ambulance turns off the highway "
                "at its own signal and never meets Main's queue", "emergency"),
    (8, "civic", "The wing with Beepis's name on it", "wing"),
    (9, "civic", "Medical offices across Station Street, a clinic and a nursing home east of Sixteenth", "medical"),
    (10, "retail", "The mall (22): one long building, its ring road round it, entered from the highway's signal by "
                   "Mall Drive and from Court Street", "mall"),
    (11, "dark", "The mall's parking, nearly three times what its shops need: built for a boom, half of it empty; "
                 "the far lot is where the carnival sets up", None),
    (12, "retail", "The main drag's first blocks (28): a hotel, a bank, restaurants, a tire centre, their parking "
                   "to the road", "drag"),
    (13, "retail", "Main's shops west of Twelfth Street, at the kit shop fronts' widths", "shops"),
    (14, "rail", "The second railroad (15) across the highway at grade (red tick): the one place a train stops the "
                 "highway, 190 m north of the hospital's signal", None),
    (15, "civic", "The town's water tower, in the corner of the mall's far lot: the town's name on its tank, read from "
                  "the highway", "tower"),
]
ITEM_AT = {1: [-6450, 7950], 2: [-6450, 8400], 4: [-6410, 7800], 11: [-6150, 8390], 14: [-6520, 7470]}


def check(svg_path=None):
    L = layout()
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-34s %s  %s" % (name, "pass" if good else "FAIL", why))
    B, P, S = L["buildings"], L["lots"], L["streets"]
    ways = {w["name"]: w["run"] for w in m["ways"]}
    res("the two roads as on the map", all(abs(p[0] - HWY_X) < 0.1 for p in ways["col_-4_2"] if BOX[1] <= p[1] <= BOX[3]) and
        all(abs(p[1] - 7950) < 0.1 for p in ways["row_5_1"] if BOX[0] <= p[0] <= BOX[2]), "the highway x %d, Main z 7950" % HWY_X)
    # (the strip's own pads and the hospital's squares, built from this drawing by tools/make_oxgate_crossroads.py and
    # make_oxgate_hospital.py, are not "standing there before it",
    # as the flats' drawing leaves out its blocks: Windows 362)
    cells = [c for c in m["cells"] if isinstance(c, dict) and "at" in c and not str(c.get("block", "")).startswith(("base:oxgate_strip_", "base:oxgate_hospital_", "base:oxgate_medical_", "base:oxgate_clinic_",
                                                                                    "base:oxgate_mainnorth_", "base:oxgate_mainsouth_", "base:oxgate_dealer_",
                                                                                    "base:oxgate_mall_",
                                                                                    # the town's ragged edge, built beside this drawing to its own
                                                                                    # (tools/make_oxgate_edge.py, which checks that none of its
                                                                                    # squares is one of this drawing's: Windows 383)
                                                                                    "base:oxgate_edge_",
                                                                                    # Main Street west of the highway, built to the whole-town plan
                                                                                    # (tools/make_oxgate_main.py: Windows 659)
                                                                                    "base:oxgate_main_"))
             and BOX[0] <= c["at"][0] * 100 <= BOX[2] and BOX[1] <= c["at"][1] * 100 <= BOX[3]]
    res("no block standing there today", not cells, "%d of the map's blocks inside the drawing" % len(cells))
    bad = [(t["name"] or t["label"], s["name"] or s["kind"]) for t in B + P for s in S for a, b in zip(s["line"], s["line"][1:])
           if D.poly_line_dist(t["poly"], [a, b]) < s["w"] / 2 - 0.05]
    res("clear of every road and lane", not bad, "%d in the way%s" % (len(bad), (": %s" % bad[:3]) if bad else ""))
    clash = [(a["name"] or a["label"], b["name"] or b["label"]) for i, a in enumerate(B) for b in B[i + 1:] if D.overlap(a["poly"], b["poly"])]
    clash += [(a["label"], b["label"]) for i, a in enumerate(P) for b in P[i + 1:] if D.overlap(a["poly"], b["poly"])]
    res("no two on the same ground", not clash, "%d overlaps%s" % (len(clash), (": %s" % clash[:3]) if clash else ""))
    near = [(b["name"] or b["label"], round(D.poly_line_dist(b["poly"], RAIL2), 1)) for b in B if D.poly_line_dist(b["poly"], RAIL2) < 20]
    res("20 m clear of the railroad", not near, "%d buildings too near%s" % (len(near), (": %s" % near[:3]) if near else ""))
    far = [(b["name"] or b["label"], round(d)) for b in B for q in b["poly"]
           for d in [min(D.poly_line_dist([q, q, q], [a, c]) - s["w"] / 2 for s in S for a, c in zip(s["line"], s["line"][1:]))] if d > 45.7]
    res("fire access within 45.7 m", not far, "%d corners further from a road or fire lane%s" % (len(far), (": %s" % far[:3]) if far else ""))
    # Signals and driveways on the highway.
    gaps = [b - a for a, b in zip(SIGNALS, SIGNALS[1:])]
    res("signals on the highway", 7950 in SIGNALS and all(g >= 300 for g in gaps), "%d, %s m apart, Main's among them" % (len(SIGNALS), "/".join(str(g) for g in gaps)))
    dw = driveways()
    close = [d for d in dw if min(abs(d[1] - sg) for sg in SIGNALS) < CORNER_CLEAR]
    streets_at = sorted(set(s["line"][0][1] for s in S if s["kind"] == "street" and s["line"][0][1] == s["line"][-1][1]))
    tight = [d for d in dw if min(abs(d[1] - z) for z in streets_at) < 45]
    res("driveways clear of the signals", dw and not close and not tight, "%d shared driveways, none within %d m of a signal or 45 m of a side street" % (len(dw), CORNER_CLEAR))
    pads = [l for l in P if l["label"] == "pad"]
    served = [l for l in pads if any(D.poly_line_dist(l["poly"], s["line"]) <= s["w"] / 2 + 0.5 for s in S if s["name"] in ("Twelfth Street", "Thirteenth Street"))]
    strip = [b for b in B if b["label"] == "strip"]
    on_pad = [b for b in strip if any(all(D.inside([q[0] + 0.01, q[1] + 0.01], l["poly"]) for q in b["poly"]) for l in pads)]
    res("every pad reached from behind", len(pads) == 2 * len(ROWS) and len(served) == len(pads) and len(on_pad) == len(strip),
        "%d pads, %d on a back street, %d businesses" % (len(pads), len(served), len(strip)))
    # (Until Windows 363: "uneven forecourts", every business 14 m or more back and six depths. The strip is now packed
    # centers, its outparcels nearer the road behind a planted strip with their signs: looser, on walaby's word.)
    fores = [round(D.poly_line_dist(b["poly"], [[HWY_X, BOX[1]], [HWY_X, BOX[3]]]) - W_HWY / 2, 1) for b in strip]
    centers = [b for b in B if b["label"] == "center"]
    res("outparcels behind a planted strip", min(fores) >= 3 and len(centers) == 16,
        "%d centers; %d businesses from %.1f to %.1f m back from the highway's planned edge" % (len(centers), len(strip), min(fores), max(fores)))
    # The hospital: the emergency door is on Station Street, on the emergency wing, well clear of the highway's junction.
    er = [b for b in B if b["label"] == "emergency"][0]["poly"]
    on_station = abs(ER_DOOR[1] - (7650 + D.W_STREET / 2)) < 0.1 and D.poly_line_dist(er, [ER_DOOR, ER_DOOR]) <= 10
    res("the emergency entrance", on_station and ER_DOOR[0] - HWY_X >= 100 and 7650 in SIGNALS,
        "on Station Street, %d m from the highway, which has a signal there; %d m from Main" % (ER_DOOR[0] - HWY_X, 7950 - ER_DOOR[1]))
    mall = [b for b in B if b["label"] == "mall"][0]["poly"]
    spaces = sum(D.area(l["poly"]) for l in P if l["label"] == "mallpark") / SPACE_M2
    need = D.area(mall) / 100 * MALL_RATIO
    res("the mall's parking", spaces >= need, "%d spaces for a need of %d (%.1f times)" % (spaces, need, spaces / need))
    shops = [b for b in B if b["label"] == "shops"]
    odd = [w for w in (round(max(q[0] for q in b["poly"]) - min(q[0] for q in b["poly"]), 1) for b in shops) if w not in SHOP_WIDTHS]
    res("shops at the kit's widths", shops and not odd, "%d shops, %d odd" % (len(shops), len(odd)))
    cross = [[HWY_X, RAIL2[1][1]]]
    res("the highway's level crossing", town()["marks"] == cross and D.seg_dist([HWY_X, BOX[1]], [HWY_X, BOX[3]], RAIL2[0], RAIL2[2]) < 1,
        "the second railroad at z %d, as draft 6 marks it" % cross[0][1])
    res("a pavement on both sides", *D.sidewalk_check(S))
    D.J.check(res, L["junctions"], L["xings"], CLASSES)
    tw = [b for b in B if b["use"] == "tower"]
    in_lot = tw and any(all(D.inside(q, l["poly"]) for q in tw[0]["poly"]) for l in P if l["label"] == "mallpark")
    res("the town's water tower", len(tw) == 1 and in_lot and abs(TOWER[0] - HWY_X) <= 500, "in the mall's lot, %d m from the highway" % abs(TOWER[0] - HWY_X))
    if svg_path and os.path.exists(svg_path):
        import re
        nums = [int(n) for n in re.findall(r'font-weight="bold">(\d+)</text>', open(svg_path, encoding="utf-8").read())]
        want = list(range(1, len(ITEMS) + 1))
        res("numbers on the map and the legend", sorted(nums) == sorted(want * 2) and nums[-len(want):] == want, "%d numbers, legend in order" % len(want))
    print("  (%d strip businesses, %d blocks of flats, %d shops, %d main-drag businesses)" % (len(strip), sum(1 for b in B if b["label"] == "flats"), len(shops), sum(1 for b in B if b["label"] == "drag")))
    print("PLAN_CROSSROADS: %s" % ("PASS" if ok else "FAIL"))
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
        if n == 2:
            p["circles"] = [[HWY_X, z, 16] for z in SIGNALS]
        proposed.append(p)
    return {
        "title": "Oxgate's crossroads, detail drawing 6 (signed off by walaby, 2026-12-14): the strip, the mall and the hospital",
        "box": BOX, "scale": 1.0, "lake": None, "plain": True,
        "detail": L, "proposed": proposed, "rails": [RAIL2],
        "marks": [[HWY_X, RAIL2[1][1]]],
        "names": [[-6650, 8445, "Eleventh Street"], [-6550, 8445, "Twelfth Street"], [-6350, 8445, "Thirteenth Street"], [-5950, 8445, "Seventeenth Street"],
                  [-6050, 7640, "Sixteenth Street"], [-6660, 7650, "Station Street"], [-6660, 7950, "Main Street"], [-6340, 8250, "Mall Drive"],
                  [-6240, 7850, "University Avenue"], [-6240, 8050, "Court Street"], [-6450, 7545, "The highway"]],
        "uses": [("tavern", "a strip or main-drag business"), ("shops", "the mall; Main's shops"), ("flats", "flats, the nursing home"),
                 ("civic", "the hospital"), ("fire", "its emergency wing"), ("office", "medical offices"), ("tower", "the town's water tower"), ("parking", "parking and forecourts")],
    }


# Street classes for junction control (tools/plan_junctions.py): A the two mile roads; B the hospital's street and the mall's drive.
CLASSES = {"The highway": "A", "Main Street": "A", "Station Street": "B", "Mall Drive": "B"}
_layout_plain = layout


def layout():
    return D.J.add(_layout_plain(), CLASSES, [[HWY_X, RAIL2[1][1], "The highway"]])


if __name__ == "__main__":
    sys.exit(0 if check(os.path.join(ROOT, "art", "map", "plan_oxgate_crossroads.svg")) else 1)
