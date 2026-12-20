"""Item 573 (audit C14): bikeway network presence, bike-lane & shared-use path widths, and
off-street connector lighting.

Standards cited:
  - MUTCD 11th Edition Part 9, Section 9E.02: conventional bike lane width >= 1.52 m (5 ft).
  - FHWA Bikeway Selection Guide / AASHTO Bike Guide: two-way shared-use path / greenway
    width >= 3.05 m (10 ft).
  - Map-wide active transport continuity: total bikeway / shared-use path length > 0.0 km;
    paved off-street connectors > 100 m (e.g. North Arrivals 420 m footpath) require lighting
    poles spaced <= 40.0 m.

Run:
  python3 staging/gemini/checks/check_bike_network.py [region.json]
  python3 staging/gemini/checks/check_bike_network.py --break=empty|narrow
  python3 staging/gemini/checks/check_bike_network.py --selftest
"""
import copy
import json
import math
import os
import re
import sys

BIKE_LANE_MIN = 1.52   # 5 ft, MUTCD §9E.02
SHARED_PATH_MIN = 3.05 # 10 ft, FHWA Bikeway Selection Guide
LIGHT_MAX_EVERY = 40.0 # m on paved connectors > 100 m


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "maps", "region.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def polyline_len(run):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:]))


def judge(ways, looks, north_station_path_w=None, north_station_lit=None):
    lines = []
    bad = 0
    bike_km = 0.0

    for w in ways:
        kind = str(w.get("kind") or "").lower()
        raw_look = w.get("look")
        if isinstance(raw_look, dict):
            lk_name = kind
            lk = raw_look
        else:
            lk_name = str(raw_look or kind).lower()
            lk = looks.get(lk_name, {})
        is_bike = "bike" in kind or "bike" in lk_name or "greenway" in kind or "shared_use" in kind or "cycle" in kind
        has_bike_lane = bool(lk.get("bike_lane_width") or w.get("bike_lane_width"))
        if not (is_bike or has_bike_lane):
            continue
        length_m = polyline_len(w.get("run", []))
        bike_km += length_m / 1000.0
        if has_bike_lane:
            bw = float(w.get("bike_lane_width", lk.get("bike_lane_width", 0.0)))
            ok = bw >= BIKE_LANE_MIN - 1e-6
            if not ok:
                bad += 1
            lines.append("  %s bike lane on %s: width %.2f m (>=%.2f m) [MUTCD §9E.02]" % ("ok  " if ok else "FAIL", w["name"], bw, BIKE_LANE_MIN))
        else:
            pw = float(w.get("width", lk.get("width", 0.0)))
            ok = pw >= SHARED_PATH_MIN - 1e-6
            lamps = lk.get("lamps", [])
            lamp_ok = True
            if length_m > 100.0:
                everies = [float(lp.get("every", 999.0)) for lp in lamps if isinstance(lp, dict)]
                lamp_ok = bool(everies and min(everies) <= LIGHT_MAX_EVERY)
            full_ok = ok and lamp_ok
            if not full_ok:
                bad += 1
            lines.append(
                "  %s shared-use path %s (%.0f m): width %.2f m (>=%.2f m) [%s]; lighting <=%.0f m [%s]"
                % ("ok  " if full_ok else "FAIL", w["name"], length_m, pw, SHARED_PATH_MIN, "ok" if ok else "FAIL", LIGHT_MAX_EVERY, "ok" if lamp_ok else "FAIL")
            )

    if bike_km <= 0.0:
        bad += 1
        lines.append("  FAIL map bikeway network: 0.00 km total bike lanes or greenways (>0 km wanted) [FHWA / MUTCD Part 9]")
    else:
        lines.append("  ok   map bikeway network: %.2f km total bike lanes/greenways" % bike_km)

    # Check North Arrivals scripted off-street 420 m connector if supplied
    if north_station_path_w is not None:
        w_ok = north_station_path_w >= SHARED_PATH_MIN - 1e-6
        l_ok = bool(north_station_lit)
        ok = w_ok and l_ok
        if not ok:
            bad += 1
        lines.append(
            "  %s north_station footpath (420 m): width %.2f m (>=%.2f m shared-use) [%s]; path lighting [%s]"
            % ("ok  " if ok else "FAIL", north_station_path_w, SHARED_PATH_MIN, "ok" if w_ok else "FAIL", "ok" if l_ok else "FAIL")
        )
    return lines, bad


def inspect_north_station(root):
    p = os.path.join(root, "mods", "base", "scripts", "north_station.gd")
    if not os.path.isfile(p):
        return None, None
    txt = open(p, encoding="utf-8", errors="ignore").read()
    # Path width is typically PATH_HALF * 2 or width = 2.0
    m = re.search(r"PATH_W(?:IDTH)?\s*:=\s*([0-9.]+)", txt)
    if m:
        w = float(m.group(1))
    else:
        m2 = re.search(r"width\s*[:=]\s*([0-9.]+)", txt)
        w = float(m2.group(1)) if m2 else 2.0
    lit = bool(re.search(r"lamp|OmniLight|SpotLight|light_pole", txt, re.I))
    return w, lit


def clean_fixture():
    looks = {
        "shared_use_path": {"width": 3.05, "lamps": [{"every": 35.0}]},
        "avenue": {"bike_lane_width": 1.60},
    }
    ways = [
        {"name": "river_greenway", "kind": "shared_use", "look": "shared_use_path", "run": [[0, 0], [500, 0]]},
        {"name": "main_ave", "kind": "avenue", "look": "avenue", "run": [[0, 100], [500, 100]]},
    ]
    return ways, looks, 3.05, True


def apply_break(ways, looks, nw, nlit, mode):
    ways = copy.deepcopy(ways)
    looks = copy.deepcopy(looks)
    if mode == "empty":
        ways = []
        looks = {}
    elif mode == "narrow":
        looks["shared_use_path"]["width"] = 2.00
    else:
        raise SystemExit("Unknown --break=%s (use empty, narrow)" % mode)
    return ways, looks, nw, nlit


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("empty", "narrow"):
        _, bm = judge(*apply_break(*base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("BIKE_NETWORK SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        lines, bad = judge(*apply_break(*clean_fixture(), brk))
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("BIKE_NETWORK: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    looks_path = os.path.join(root, "mods", "base", "ways", "ways_look.json")
    ways = json.load(open(reg_path, encoding="utf-8")).get("ways", [])
    looks = json.load(open(looks_path, encoding="utf-8"))
    nw, nlit = inspect_north_station(root)
    lines, bad = judge(ways, looks, nw, nlit)
    for ln in lines:
        print(ln)
    print("%d bike/path checks judged, %d fail (MUTCD §9E.02, FHWA Bikeway Selection Guide)" % (len(lines), bad))
    print("BIKE_NETWORK: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_bike_network.py   (exit 1)
# FAIL map bikeway network: 0.00 km total bike lanes or greenways (>0 km wanted) [FHWA / MUTCD Part 9]
# 1 bike/path checks judged, 1 fail (MUTCD §9E.02, FHWA Bikeway Selection Guide)
# BIKE_NETWORK: FAIL
#
# Command: python3 staging/gemini/checks/check_bike_network.py --break=empty   (exit 1)
# [BREAK empty on compliant fixture]
#   FAIL map bikeway network: 0.00 km total bike lanes or greenways (>0 km wanted) [FHWA / MUTCD Part 9]
#   ok   north_station footpath (420 m): width 3.05 m (>=3.05 m shared-use) [ok]; path lighting [ok]
# BIKE_NETWORK: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_bike_network.py --break=narrow   (exit 1)
# [BREAK narrow on compliant fixture]
#   FAIL shared-use path river_greenway (500 m): width 2.00 m (>=3.05 m) [FAIL]; lighting <=40 m [ok]
#   ok   bike lane on main_ave: width 1.60 m (>=1.52 m) [MUTCD §9E.02]
#   ok   map bikeway network: 1.00 km total bike lanes/greenways
#   ok   north_station footpath (420 m): width 3.05 m (>=3.05 m shared-use) [ok]; path lighting [ok]
# BIKE_NETWORK: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_bike_network.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=empty: 1 fails (wanted >0)
#   ok   --break=narrow: 1 fails (wanted >0)
# BIKE_NETWORK SELFTEST: PASS
