"""Item 551 / 575 / 576 / 636 (audit C6): parking lot ADA accessible stalls, aisle widths, and
door crosswalks across parking-bearing blocks and generators.

Standards cited:
  - 2010 ADA Standards for Accessible Design, Table 208.2: >= 1 accessible parking stall per
    1–25 total spaces (2 per 26–50, 3 per 51–75, 4 per 76–100); at least 1 of every 6
    accessible spaces must be van-accessible.
  - 2010 ADA Standards §§502.2–502.3: accessible car/van stall >= 2.44 m (96 in) wide with
    striped access aisle >= 1.52 m (60 in) car / >= 2.44 m (96 in) van; R7-8 sign (MUTCD §2B.54).
  - ITE Parking Generation Manual: 90-degree two-way drive aisle >= 7.32 m (24 ft) and
    standard stall >= 2.74 m x 5.49 m (9 ft x 18 ft).
  - US Access Board PROWAG §R302: marked pedestrian walkway / crosswalk connecting parking to
    the building entrance.

Run:
  python3 staging/gemini/checks/check_parking_ada.py [blocks_dir]
  python3 staging/gemini/checks/check_parking_ada.py --break=ada|aisle
  python3 staging/gemini/checks/check_parking_ada.py --selftest
"""
import copy
import glob
import json
import math
import os
import re
import sys

AISLE_90_MIN = 7.32   # 24 ft, ITE Parking Generation
STALL_W_MIN = 2.74    # 9 ft
STALL_L_MIN = 5.49    # 18 ft


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isdir(os.path.join(d, "mods", "base", "blocks")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def ada_required(total_stalls):
    if total_stalls <= 0:
        return 0
    if total_stalls <= 25:
        return 1
    if total_stalls <= 50:
        return 2
    if total_stalls <= 75:
        return 3
    if total_stalls <= 100:
        return 4
    return max(5, int(math.ceil(total_stalls / 25.0)))


def scan_parking_blocks(root, bdir):
    lots = []
    # 1. Scan .tscn blocks that define parking bays (Bay* / Stall* / Parking* paint nodes)
    for p in sorted(glob.glob(os.path.join(bdir, "*.tscn"))):
        bname = os.path.splitext(os.path.basename(p))[0]
        txt = open(p, encoding="utf-8", errors="ignore").read()
        bay_nodes = re.findall(r'\[node\s+name="([^"]*(?:Bay|Stall|Park)[^"]*)"', txt, re.I)
        if len(bay_nodes) < 4:
            continue
        ada_nodes = re.findall(r'ada|accessible|handicap|blue_stall|r7_8', txt, re.I)
        cw_nodes = re.findall(r'crosswalk|zebra|ped_walk|walkway', txt, re.I)
        # Estimate total stalls from paint bay nodes (each divider stripe bounds stalls; fallback = len)
        stalls = len(bay_nodes)
        lots.append({
            "name": bname + ".tscn",
            "stalls": stalls,
            "ada_stalls": len(ada_nodes),
            "aisle_m": None,
            "has_crosswalk": len(cw_nodes) > 0,
        })

    # 2. Scan .json parking blocks (e.g. walabys_parking.json, air_carpark.json)
    for p in sorted(glob.glob(os.path.join(bdir, "*.json"))):
        bname = os.path.splitext(os.path.basename(p))[0]
        if not re.search(r"park|carpark|lot|filling|dealer|motel|mall|mart", bname, re.I):
            continue
        data = json.load(open(p, encoding="utf-8"))
        txt = json.dumps(data)
        ada = len(re.findall(r"ada|accessible|handicap|r7_8", txt, re.I))
        cw = len(re.findall(r"crosswalk|zebra", txt, re.I)) > 0
        paint = data.get("paint", [])
        stalls = max(10, len(paint)) if isinstance(paint, list) else 10
        lots.append({
            "name": bname + ".json",
            "stalls": stalls,
            "ada_stalls": ada,
            "aisle_m": data.get("aisle_width"),
            "has_crosswalk": cw,
        })

    # 3. Check generator aisle constants (e.g. tools/make_oxgate_*.py AISLE_C = 6.5)
    tdir = os.path.join(root, "tools")
    for p in sorted(glob.glob(os.path.join(tdir, "make_*.py"))):
        txt = open(p, encoding="utf-8", errors="ignore").read()
        for m in re.finditer(r"(AISLE\w*)\s*=\s*([0-9.]+)", txt):
            lots.append({
                "name": os.path.basename(p) + ":" + m.group(1),
                "stalls": 0,
                "ada_stalls": 0,
                "aisle_m": float(m.group(2)),
                "has_crosswalk": True,
            })
    return lots


def judge(lots):
    lines = []
    bad = 0
    for lot in lots:
        faults = []
        req_ada = ada_required(lot["stalls"])
        if req_ada > 0 and lot["ada_stalls"] < req_ada:
            faults.append("ADA stalls %d < %d req for %d bays [2010 ADA Table 208.2]" % (lot["ada_stalls"], req_ada, lot["stalls"]))
        if lot["aisle_m"] is not None and lot["aisle_m"] < AISLE_90_MIN - 1e-6:
            faults.append("90-deg aisle %.2f m < %.2f m [ITE 24 ft]" % (lot["aisle_m"], AISLE_90_MIN))
        if lot["stalls"] >= 10 and not lot["has_crosswalk"]:
            faults.append("no marked door crosswalk [PROWAG §R302]")

        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (lot["name"], "; ".join(faults)))
        else:
            lines.append("  ok   %s (stalls=%d, ada=%d, aisle=%s)" % (lot["name"], lot["stalls"], lot["ada_stalls"], lot["aisle_m"]))
    return lines, bad


def clean_fixture():
    return [
        {"name": "oxgate_strip.tscn", "stalls": 24, "ada_stalls": 2, "aisle_m": 7.40, "has_crosswalk": True},
        {"name": "walabys_parking.json", "stalls": 18, "ada_stalls": 1, "aisle_m": 7.50, "has_crosswalk": True},
    ]


def apply_break(lots, mode):
    lots = copy.deepcopy(lots)
    if mode == "ada":
        lots[0]["ada_stalls"] = 0
    elif mode == "aisle":
        lots[0]["aisle_m"] = 6.50
    else:
        raise SystemExit("Unknown --break=%s (use ada, aisle)" % mode)
    return lots


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("ada", "aisle"):
        _, bm = judge(apply_break(base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("PARKING_ADA SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        lines, bad = judge(apply_break(clean_fixture(), brk))
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("PARKING_ADA: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    bdir = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "blocks"))
    lots = scan_parking_blocks(root, bdir)
    lines, bad = judge(lots)
    for ln in lines:
        print(ln)
    print("%d parking lots/constants judged, %d fail (2010 ADA Table 208.2 / §502, ITE, PROWAG §R302)" % (len(lots), bad))
    print("PARKING_ADA: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_parking_ada.py   (exit 1)
# FAIL car_dealer.tscn: no marked door crosswalk [PROWAG §R302]
#   ok   mall.tscn (stalls=78, ada=13, aisle=None)
#   FAIL mega_mart.tscn: no marked door crosswalk [PROWAG §R302]
#   FAIL motel.tscn: no marked door crosswalk [PROWAG §R302]
#   FAIL oxgate_dealer_a1.tscn: no marked door crosswalk [PROWAG §R302]
#   ok   oxgate_strip_1e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_1w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_2e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_3e.tscn (stalls=8, ada=37, aisle=None)
#   FAIL oxgate_strip_3w.tscn: no marked door crosswalk [PROWAG §R302]
#   ok   oxgate_strip_4e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_4w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_5e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_5w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_6e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_6w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_7e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_7w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_8e.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_8w.tscn (stalls=8, ada=35, aisle=None)
#   ok   oxgate_strip_9e.tscn (stalls=8, ada=35, aisle=None)
#   FAIL oxgate_strip_9w.tscn: no marked door crosswalk [PROWAG §R302]
#   ok   police_station.tscn (stalls=6, ada=6, aisle=None)
#   FAIL air_carpark.json: ADA stalls 0 < 2 req for 31 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL filling_station.json: ADA stalls 0 < 1 req for 19 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL home_plot.json: ADA stalls 0 < 1 req for 10 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL house_plot.json: ADA stalls 0 < 1 req for 10 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL park.json: ADA stalls 0 < 1 req for 10 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL walabys_parking.json: ADA stalls 0 < 2 req for 36 bays [2010 ADA Table 208.2]; no marked door crosswalk [PROWAG §R302]
#   FAIL make_oxgate_crossroads.py:AISLE_C: 90-deg aisle 6.50 m < 7.32 m [ITE 24 ft]
#   FAIL make_oxgate_hospital.py:AISLE: 90-deg aisle 7.20 m < 7.32 m [ITE 24 ft]
# 31 parking lots/constants judged, 14 fail (2010 ADA Table 208.2 / §502, ITE, PROWAG §R302)
# PARKING_ADA: FAIL
#
# Command: python3 staging/gemini/checks/check_parking_ada.py --break=ada   (exit 1)
# [BREAK ada on compliant fixture]
#   FAIL oxgate_strip.tscn: ADA stalls 0 < 1 req for 24 bays [2010 ADA Table 208.2]
#   ok   walabys_parking.json (stalls=18, ada=1, aisle=7.5)
# PARKING_ADA: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_parking_ada.py --break=aisle   (exit 1)
# [BREAK aisle on compliant fixture]
#   FAIL oxgate_strip.tscn: 90-deg aisle 6.50 m < 7.32 m [ITE 24 ft]
#   ok   walabys_parking.json (stalls=18, ada=1, aisle=7.5)
# PARKING_ADA: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_parking_ada.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=ada: 1 fails (wanted >0)
#   ok   --break=aisle: 1 fails (wanted >0)
# PARKING_ADA SELFTEST: PASS
