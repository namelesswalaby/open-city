"""Audit C4: curb height, depressed crosswalk curb ramps, and detectable warning surfaces (DWS).

Standards cited:
  - INDOT Standard Drawings (6 in / 0.15 m urban curb; max 7 in / 0.18 m before step-wall hazard).
  - US Access Board PROWAG (36 CFR Part 1190) Section R304.2.2: curb ramp running slope <= 8.33%
    (1:12) at every marked crosswalk mouth on kerbed roadways.
  - PROWAG Section R305.1.4: contrasting Detectable Warning Surface (DWS) strip >= 0.61 m (24 in)
    deep in the direction of pedestrian travel at every curb ramp throat.

Run:
  python3 staging/gemini/checks/check_curb_ramps.py [ways_look.json]
  python3 staging/gemini/checks/check_curb_ramps.py --break=dws|kerb
  python3 staging/gemini/checks/check_curb_ramps.py --selftest
"""
import copy
import json
import os
import sys

KERB_MAX_H = 0.18       # 7 in max (INDOT 6 in / 0.15 m std; flags Oxgate 0.22 m)
RAMP_SLOPE_MAX = 8.33   # % (1:12), PROWAG §R304.2.2
DWS_MIN_DEPTH = 0.61    # 24 in, PROWAG §R305.1.4


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "ways", "ways_look.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def judge(looks):
    lines = []
    bad = 0
    for name, lk in sorted(looks.items()):
        if name.startswith("_") or not isinstance(lk, dict):
            continue
        kerb = lk.get("kerb")
        if not isinstance(kerb, dict):
            continue
        faults = []
        h = float(kerb.get("height", 0.0))
        if h > KERB_MAX_H + 1e-6:
            faults.append("kerb height %.2f m > %.2f m [INDOT 6 in std]" % (h, KERB_MAX_H))

        cw = lk.get("crossings")
        if isinstance(cw, dict):
            ramp = cw.get("curb_ramp") or kerb.get("curb_ramp")
            if not isinstance(ramp, dict):
                faults.append("no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]")
            else:
                slope = float(ramp.get("max_slope_pct", 99.0))
                if slope > RAMP_SLOPE_MAX + 1e-6:
                    faults.append("curb_ramp slope %.2f%% > %.2f%% [PROWAG §R304.2.2]" % (slope, RAMP_SLOPE_MAX))
                dws = float(ramp.get("dws_depth", 0.0))
                if dws < DWS_MIN_DEPTH - 1e-6:
                    faults.append("DWS depth %.2f m < %.2f m [PROWAG §R305.1.4]" % (dws, DWS_MIN_DEPTH))

        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (name, "; ".join(faults)))
        else:
            lines.append("  ok   %s (kerb %.2f m, curb_ramp & DWS compliant)" % (name, h))
    return lines, bad


def clean_fixture():
    return {
        "street": {
            "kerb": {"height": 0.15, "width": 0.3, "pavement": 3.7},
            "crossings": {
                "style": "zebra",
                "curb_ramp": {"max_slope_pct": 8.0, "dws_depth": 0.61, "dws_color": "#d8b420"},
            },
        }
    }


def apply_break(looks, mode):
    looks = copy.deepcopy(looks)
    if mode == "dws":
        looks["street"]["crossings"]["curb_ramp"]["dws_depth"] = 0.0
    elif mode == "kerb":
        looks["street"]["kerb"]["height"] = 0.22
    else:
        raise SystemExit("Unknown --break=%s (use dws, kerb)" % mode)
    return looks


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("dws", "kerb"):
        _, bm = judge(apply_break(base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("CURB_RAMPS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("CURB_RAMPS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "ways", "ways_look.json"))
    looks = json.load(open(path, encoding="utf-8"))
    lines, bad = judge(looks)
    for ln in lines:
        print(ln)
    print("%d kerbed looks judged, %d fail (PROWAG §§R304.2.2, R305.1.4; INDOT 6 in std)" % (len(lines), bad))
    print("CURB_RAMPS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_curb_ramps.py   (exit 1)
# FAIL avenue: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL avenue_suburb: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL boulevard: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_market_street: kerb height 0.22 m > 0.18 m [INDOT 6 in std]; no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_chips: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_estate: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_narrow: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_plain: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_plat: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_setts: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_verge: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL main_street_wide: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL market_street: kerb height 0.22 m > 0.18 m [INDOT 6 in std]; no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_chips: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_estate: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_narrow: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_plain: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_plat: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_setts: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_verge: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
#   FAIL street_wide: no curb_ramp spec at crosswalk mouths [PROWAG §R304.2.2]
# 23 kerbed looks judged, 23 fail (PROWAG §§R304.2.2, R305.1.4; INDOT 6 in std)
# CURB_RAMPS: FAIL
#
# Command: python3 staging/gemini/checks/check_curb_ramps.py --break=dws   (exit 1)
# [BREAK dws on compliant fixture]
#   FAIL street: DWS depth 0.00 m < 0.61 m [PROWAG §R305.1.4]
# CURB_RAMPS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_curb_ramps.py --break=kerb   (exit 1)
# [BREAK kerb on compliant fixture]
#   FAIL street: kerb height 0.22 m > 0.18 m [INDOT 6 in std]
# CURB_RAMPS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_curb_ramps.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=dws: 1 fails (wanted >0)
#   ok   --break=kerb: 1 fails (wanted >0)
# CURB_RAMPS SELFTEST: PASS
