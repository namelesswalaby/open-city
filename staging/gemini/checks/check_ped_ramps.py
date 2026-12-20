"""Item 685 / 686 / 602 (audit C12): pedestrian earthwork ramps — max rise per continuous run,
intermediate level rest landings, running slope, and bilateral handrails.

Standards cited:
  - US Access Board PROWAG (36 CFR Part 1190) Section R407.2: pedestrian ramp running slope
    <= 8.33% (1:12).
  - PROWAG Sections R407.6 & R407.7: maximum rise for any continuous ramp run <= 0.76 m (30 in),
    separated by level rest landings >= 1.52 m (60 in) long (slope <= 2.0%).
  - PROWAG Section R409: continuous handrails on BOTH sides of any ramp with rise > 0.15 m.

Inspects pedestrian earthwork ramps in mods/base/maps/region.json (narrow width <= 5.0 m, or
named pedestrian/rowing/trail/walk ramps such as damhead_rowing_bank).

Run:
  python3 staging/gemini/checks/check_ped_ramps.py [region.json]
  python3 staging/gemini/checks/check_ped_ramps.py --break=rise
  python3 staging/gemini/checks/check_ped_ramps.py --selftest
"""
import copy
import json
import math
import os
import sys

SLOPE_MAX_PCT = 8.33   # 1:12, PROWAG §R407.2
RISE_PER_RUN_MAX = 0.76  # 30 in, PROWAG §R407.6
LANDING_MIN_LEN = 1.52   # 60 in, PROWAG §R407.7
LANDING_SLOPE_MAX = 2.0  # %, PROWAG §R407.7


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "maps", "region.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def analyze_ped_ramp(ew_name, idx, ramp):
    run = ramp.get("run", [])
    max_slope = 0.0
    max_cont_rise = 0.0
    cur_rise = 0.0
    short_landings = 0
    for a, b in zip(run, run[1:]):
        horiz = math.hypot(b[0] - a[0], b[1] - a[1])
        dz = abs(float(b[2]) - float(a[2])) if (len(a) >= 3 and len(b) >= 3) else 0.0
        if horiz < 1e-4:
            continue
        slope = 100.0 * dz / horiz
        if slope > max_slope:
            max_slope = slope
        if slope <= LANDING_SLOPE_MAX:
            if cur_rise > 0.0 and horiz < LANDING_MIN_LEN - 1e-3:
                short_landings += 1
            cur_rise = 0.0
        else:
            cur_rise += dz
            if cur_rise > max_cont_rise:
                max_cont_rise = cur_rise
    total_rise = abs(float(run[-1][2]) - float(run[0][2])) if (len(run) >= 2 and len(run[0]) >= 3 and len(run[-1]) >= 3) else 0.0
    handrails = bool(ramp.get("handrails"))
    return {
        "name": "%s#%d" % (ew_name, idx),
        "max_slope_pct": max_slope,
        "max_cont_rise_m": max_cont_rise,
        "short_landings": short_landings,
        "total_rise_m": total_rise,
        "handrails": handrails,
    }


def extract_ped_ramps(region):
    out = []
    for ew in region.get("earthworks", []):
        ename = ew.get("name", "")
        for idx, r in enumerate(ew.get("ramps", [])):
            w = float(r.get("width", 10.0))
            if w <= 5.0 or any(k in ename.lower() for k in ("rowing", "walk", "ped", "trail", "foot")):
                out.append(analyze_ped_ramp(ename, idx, r))
    return out


def judge(ramps):
    lines = []
    bad = 0
    for r in ramps:
        faults = []
        if r["max_slope_pct"] > SLOPE_MAX_PCT + 0.05:
            faults.append("slope %.2f%% > %.2f%% [PROWAG §R407.2]" % (r["max_slope_pct"], SLOPE_MAX_PCT))
        if r["max_cont_rise_m"] > RISE_PER_RUN_MAX + 1e-3:
            faults.append("continuous rise %.2f m > %.2f m [PROWAG §R407.6]" % (r["max_cont_rise_m"], RISE_PER_RUN_MAX))
        if r["short_landings"] > 0:
            faults.append("%d rest landing(s) < %.2f m [PROWAG §R407.7]" % (r["short_landings"], LANDING_MIN_LEN))
        if r["total_rise_m"] > 0.15 and not r["handrails"]:
            faults.append("missing bilateral handrails [PROWAG §R409]")
        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (r["name"], "; ".join(faults)))
        else:
            lines.append(
                "  ok   %s: max slope %.2f%%, max rise/run %.2f m, landings >=%.2f m, handrails present"
                % (r["name"], r["max_slope_pct"], r["max_cont_rise_m"], LANDING_MIN_LEN)
            )
    return lines, bad


def clean_fixture():
    # Two 7.2 m sloped runs (rise 0.60 m each, 8.33%) separated by a 1.60 m flat landing, with handrails
    ramp = {
        "width": 3.0,
        "handrails": True,
        "run": [
            [0.0, 0.0, 0.0],
            [7.2, 0.0, 0.60],
            [8.8, 0.0, 0.60],
            [16.0, 0.0, 1.20],
        ],
    }
    return [analyze_ped_ramp("fixture_walk_ramp", 0, ramp)]


def apply_break(ramps, mode):
    ramps = copy.deepcopy(ramps)
    if mode == "rise":
        # Single continuous 18.0 m run with 1.50 m rise (8.33% slope but > 0.76 m rise without landing)
        bad_ramp = {"width": 3.0, "handrails": True, "run": [[0.0, 0.0, 0.0], [18.0, 0.0, 1.50]]}
        ramps[0] = analyze_ped_ramp("fixture_walk_ramp", 0, bad_ramp)
    else:
        raise SystemExit("Unknown --break=%s (use rise)" % mode)
    return ramps


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    _, b1 = judge(apply_break(base, "rise"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=rise: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("PED_RAMPS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("PED_RAMPS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    reg = json.load(open(reg_path, encoding="utf-8"))
    ramps = extract_ped_ramps(reg)
    lines, bad = judge(ramps)
    for ln in lines:
        print(ln)
    print("%d pedestrian earthwork ramps judged, %d fail (PROWAG §§R407.2, R407.6, R407.7, R409)" % (len(ramps), bad))
    print("PED_RAMPS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_ped_ramps.py   (exit 1)
# FAIL damhead_rowing_bank#0: missing bilateral handrails [PROWAG §R409]
# 1 pedestrian earthwork ramps judged, 1 fail (PROWAG §§R407.2, R407.6, R407.7, R409)
# PED_RAMPS: FAIL
#
# Command: python3 staging/gemini/checks/check_ped_ramps.py --break=rise   (exit 1)
# [BREAK rise on compliant fixture]
#   FAIL fixture_walk_ramp#0: continuous rise 1.50 m > 0.76 m [PROWAG §R407.6]
# PED_RAMPS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ped_ramps.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=rise: 1 fails (wanted >0)
# PED_RAMPS SELFTEST: PASS
