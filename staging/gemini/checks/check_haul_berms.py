"""Audit C13: quarry and pit elevated haul-ramp outer safety berms and maximum haul grade.

Standards cited:
  - MSHA 30 CFR §56.9300(a)–(b): berms or guardrails must be provided on the outer bank of
    every elevated roadway where a drop-off exists (> 1.5 m), at least mid-axle height of the
    largest self-propelled mobile equipment (>= 0.90 m for quarry haul trucks).
  - MSHA / surface-mine haul-road design standard: sustained haul-ramp grade <= 10.0% (1 in 10).

Inspects quarry and pit earthworks ramps in mods/base/maps/region.json (stanehollow_quarry,
old_pit, and any earthwork with quarry/pit/mine in its name).

Run:
  python3 staging/gemini/checks/check_haul_berms.py [region.json]
  python3 staging/gemini/checks/check_haul_berms.py --break=berm
  python3 staging/gemini/checks/check_haul_berms.py --selftest
"""
import copy
import json
import math
import os
import sys

BERM_MIN_H = 0.90    # m (mid-axle height), MSHA 30 CFR §56.9300
DROP_TRIGGER = 1.50  # m vertical drop-off requiring outer berm
GRADE_MAX_PCT = 10.5 # % (10% design + 0.5% endpoint rounding tolerance; flags > 10.5%)


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "maps", "region.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def extract_haul_ramps(region):
    out = []
    for ew in region.get("earthworks", []):
        ename = ew.get("name", "")
        if not any(k in ename.lower() for k in ("quarry", "pit", "mine")):
            continue
        levels = ew.get("levels", [])
        min_y = min((float(lv.get("y", 0.0)) for lv in levels), default=0.0)
        for idx, r in enumerate(ew.get("ramps", [])):
            run = r.get("run", [])
            max_grade = 0.0
            max_drop = 0.0
            for a, b in zip(run, run[1:]):
                horiz = math.hypot(b[0] - a[0], b[1] - a[1])
                if horiz > 0.1 and len(a) >= 3 and len(b) >= 3:
                    g = 100.0 * abs(float(b[2]) - float(a[2])) / horiz
                    if g > max_grade:
                        max_grade = g
            for pt in run:
                if len(pt) >= 3:
                    drop = float(pt[2]) - min_y
                    if drop > max_drop:
                        max_drop = drop
            berm_h = float(r.get("berm_height", ew.get("berm_height", 0.0)))
            out.append({
                "name": "%s#ramp%d" % (ename, idx),
                "grade_pct": max_grade,
                "drop_m": max_drop,
                "berm_h": berm_h,
            })
    return out


def judge(ramps):
    lines = []
    bad = 0
    for r in ramps:
        faults = []
        if r["grade_pct"] > GRADE_MAX_PCT:
            faults.append("grade %.1f%% > %.1f%%" % (r["grade_pct"], GRADE_MAX_PCT))
        if r["drop_m"] > DROP_TRIGGER and r["berm_h"] < BERM_MIN_H - 1e-6:
            faults.append("drop %.1f m has outer berm %.2f m (<%.2f m) [MSHA 30 CFR §56.9300]" % (r["drop_m"], r["berm_h"], BERM_MIN_H))
        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (r["name"], "; ".join(faults)))
        else:
            lines.append("  ok   %s: grade %.1f%%, drop %.1f m, berm %.2f m [MSHA §56.9300]" % (r["name"], r["grade_pct"], r["drop_m"], r["berm_h"]))
    return lines, bad


def clean_fixture():
    return [
        {"name": "stanehollow_quarry#ramp0", "grade_pct": 9.8, "drop_m": 12.0, "berm_h": 1.00},
        {"name": "stanehollow_quarry#ramp1", "grade_pct": 9.2, "drop_m": 10.0, "berm_h": 0.95},
    ]


def apply_break(ramps, mode):
    ramps = copy.deepcopy(ramps)
    if mode == "berm":
        ramps[1]["berm_h"] = 0.0
    else:
        raise SystemExit("Unknown --break=%s (use berm)" % mode)
    return ramps


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    _, b1 = judge(apply_break(base, "berm"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=berm: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("HAUL_BERMS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("HAUL_BERMS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    reg = json.load(open(reg_path, encoding="utf-8"))
    ramps = extract_haul_ramps(reg)
    lines, bad = judge(ramps)
    for ln in lines:
        print(ln)
    print("%d quarry/pit haul ramps judged, %d fail (MSHA 30 CFR §56.9300)" % (len(ramps), bad))
    print("HAUL_BERMS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_haul_berms.py   (exit 1)
# FAIL old_pit#ramp0: grade 10.7% > 10.5%; drop 10.1 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
#   FAIL stanehollow_quarry#ramp0: drop 40.1 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
#   FAIL stanehollow_quarry#ramp1: drop 32.0 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
#   FAIL stanehollow_quarry#ramp2: drop 20.0 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
#   FAIL stanehollow_quarry#ramp3: drop 12.5 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
# 5 quarry/pit haul ramps judged, 5 fail (MSHA 30 CFR §56.9300)
# HAUL_BERMS: FAIL
#
# Command: python3 staging/gemini/checks/check_haul_berms.py --break=berm   (exit 1)
# [BREAK berm on compliant fixture]
#   ok   stanehollow_quarry#ramp0: grade 9.8%, drop 12.0 m, berm 1.00 m [MSHA §56.9300]
#   FAIL stanehollow_quarry#ramp1: drop 10.0 m has outer berm 0.00 m (<0.90 m) [MSHA 30 CFR §56.9300]
# HAUL_BERMS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_haul_berms.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=berm: 1 fails (wanted >0)
# HAUL_BERMS SELFTEST: PASS
