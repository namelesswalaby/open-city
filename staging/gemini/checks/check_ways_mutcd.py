"""Item 660 / 601 (audit C9): MUTCD 11th Edition & INDOT IDM pavement marking and width rules.

Standards cited:
  - MUTCD 11th Ed. Section 3B.01: two-way undivided roadway centerlines must be YELLOW
    (HSV hue 38–58 deg, saturation >= 0.35; never white).
  - MUTCD 11th Ed. Section 3B.09: divided-highway left/inner edge lines (motorway, boulevard)
    must be solid YELLOW.
  - MUTCD 11th Ed. Section 3C.03: longitudinal crosswalk bar width 0.30–0.61 m (12–24 in).
  - MUTCD 11th Ed. Section 3B.19: stop-line setback >= 1.22 m (4 ft) ahead of crosswalk outer edge.
  - MUTCD 11th Ed. Section 3B.19 / Fig. 3B-16: yield markings use US shark's-tooth triangles
    ('yield_triangles'), not UK broken dashed 'give_way' bars.
  - INDOT IDM Chapter 53 Table 53-4: rural collector/arterial paved shoulder >= 1.22 m (4 ft).
  - INDOT IDM Chapter 53 Table 53-2: motorway lane width >= 3.66 m (12 ft).

Run:
  python3 staging/gemini/checks/check_ways_mutcd.py [ways_look.json]
  python3 staging/gemini/checks/check_ways_mutcd.py --break=centerline|crosswalk|stopbar|yield
  python3 staging/gemini/checks/check_ways_mutcd.py --selftest
"""
import colorsys
import copy
import json
import os
import re
import sys

CW_STRIPE_MIN = 0.30
CW_STRIPE_MAX = 0.61
STOPBAR_GAP_MIN = 1.22
RURAL_SHDR_MIN = 1.22
MW_LANE_MIN = 3.66


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "ways", "ways_look.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def read_default_lane(root):
    p = os.path.join(root, "core", "ways.gd")
    if os.path.isfile(p):
        m = re.search(r"const\s+LANE\s*:=\s*([0-9.]+)", open(p, encoding="utf-8").read())
        if m:
            return float(m.group(1))
    return 3.5


def is_yellow(hex_col):
    if not isinstance(hex_col, str) or not re.match(r"^#[0-9a-fA-F]{6}$", hex_col):
        return False
    r = int(hex_col[1:3], 16) / 255.0
    g = int(hex_col[3:5], 16) / 255.0
    b = int(hex_col[5:7], 16) / 255.0
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    return 35.0 <= h_deg <= 65.0 and s >= 0.35 and v >= 0.50


def judge(looks, default_lane):
    lines = []
    bad = 0
    for name, lk in sorted(looks.items()):
        if name.startswith("_") or not isinstance(lk, dict):
            continue
        faults = []

        # 1. Two-way undivided centerlines must be yellow (MUTCD §3B.01)
        for p in lk.get("paint", []):
            if not isinstance(p, dict):
                continue
            if p.get("at") == "centre" and not is_yellow(p.get("color", "")):
                faults.append("centre color %s not yellow [MUTCD §3B.01]" % p.get("color"))
            # 2. Divided-highway inner/left edge line must be yellow (MUTCD §3B.09)
            if p.get("at") == "inner" and not is_yellow(p.get("color", "")):
                faults.append("inner edge color %s not yellow [MUTCD §3B.09]" % p.get("color"))

        # 3. Crosswalk stripe width, stop-bar setback, and US yield triangles
        cw = lk.get("crossings")
        if isinstance(cw, dict):
            stripe = float(cw.get("stripe", 0.0))
            if not (CW_STRIPE_MIN <= stripe <= CW_STRIPE_MAX):
                faults.append("crosswalk stripe %.2f m not in %.2f-%.2f [MUTCD §3C.03]" % (stripe, CW_STRIPE_MIN, CW_STRIPE_MAX))
            cw_outer = float(cw.get("back", 0.0)) + float(cw.get("depth", 0.0))
            sl = cw.get("stop_line")
            if isinstance(sl, dict):
                gap = float(sl.get("back", 0.0)) - cw_outer
                if gap < STOPBAR_GAP_MIN - 1e-6:
                    faults.append("stop_line setback %.2f m < %.2f m [MUTCD §3B.19]" % (gap, STOPBAR_GAP_MIN))
            gw = cw.get("give_way")
            if isinstance(gw, dict) and gw.get("dash") and gw.get("style") != "yield_triangles":
                faults.append("UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]")

        # 4. Rural paved shoulder & motorway lane width
        if name == "country":
            sh = float(lk.get("shoulder", 0.0))
            if sh < RURAL_SHDR_MIN:
                faults.append("rural shoulder %.2f m < %.2f m [IDM Table 53-4]" % (sh, RURAL_SHDR_MIN))
        if name == "motorway":
            lw = float(lk.get("lane_width", default_lane))
            if lw < MW_LANE_MIN:
                faults.append("motorway lane %.2f m < %.2f m [IDM Table 53-2]" % (lw, MW_LANE_MIN))

        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (name, "; ".join(faults)))
        else:
            lines.append("  ok   %s" % name)

    return lines, bad


def clean_fixture():
    looks = {
        "motorway": {
            "lane_width": 3.66,
            "shoulder": 3.0,
            "paint": [
                {"at": "outer", "color": "#e8e6df"},
                {"at": "inner", "color": "#e0b828"},
                {"at": "lanes", "color": "#e8e6df", "dash": [3.0, 9.0]},
            ],
            "crossings": None,
        },
        "country": {
            "shoulder": 1.22,
            "paint": [
                {"at": "centre", "color": "#d6b830", "dash": [3.0, 9.0]},
                {"at": "outer", "color": "#e8e6df"},
            ],
            "crossings": None,
        },
        "street": {
            "shoulder": 3.5,
            "paint": [{"at": "centre", "color": "#c9b037"}],
            "crossings": {
                "back": 0.7,
                "depth": 2.6,
                "stripe": 0.50,
                "stop_line": {"back": 4.6, "width": 0.45, "color": "#e7e7e7"},
                "give_way": {"style": "yield_triangles", "back": 4.6, "color": "#e7e7e7"},
            },
        },
    }
    return looks, 3.66


def apply_break(looks, default_lane, mode):
    looks = copy.deepcopy(looks)
    if mode == "centerline":
        looks["country"]["paint"][0]["color"] = "#e8e6df"
    elif mode == "crosswalk":
        looks["street"]["crossings"]["stripe"] = 0.70
    elif mode == "stopbar":
        looks["street"]["crossings"]["stop_line"]["back"] = 4.30  # 1.00 m gap (< 1.22 m)
    elif mode == "yield":
        looks["street"]["crossings"]["give_way"] = {"back": 4.6, "dash": [0.7, 0.6], "color": "#e7e7e7"}
    else:
        raise SystemExit("Unknown --break=%s (use centerline, crosswalk, stopbar, yield)" % mode)
    return looks, default_lane


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("centerline", "crosswalk", "stopbar", "yield"):
        _, bm = judge(*apply_break(*base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("WAYS_MUTCD SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        looks, dl = apply_break(*clean_fixture(), brk)
        lines, bad = judge(looks, dl)
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("WAYS_MUTCD: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "ways", "ways_look.json"))
    looks = json.load(open(path, encoding="utf-8"))
    lines, bad = judge(looks, read_default_lane(root))
    for ln in lines:
        print(ln)
    print("%d looks judged, %d fail (MUTCD 11th Ed. §§3B.01, 3B.09, 3B.19, 3C.03; IDM Ch. 53)" % (len(lines), bad))
    print("WAYS_MUTCD: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_ways_mutcd.py   (exit 1)
# FAIL avenue: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL avenue_suburb: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL boulevard: inner edge color #e8e6df not yellow [MUTCD §3B.09]; crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL country: centre color #dedad0 not yellow [MUTCD §3B.01]; rural shoulder 0.30 m < 1.22 m [IDM Table 53-4]
#   ok   dirt_track
#   FAIL main_market_street: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_chips: centre color #e4e0d0 not yellow [MUTCD §3B.01]; crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_estate: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_narrow: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_plain: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_plat: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_setts: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_verge: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL main_street_wide: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL market_street: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL motorway: inner edge color #e8e6df not yellow [MUTCD §3B.09]; motorway lane 3.50 m < 3.66 m [IDM Table 53-2]
#   ok   ramp
#   ok   ramp_roundabout
#   ok   roundabout
#   FAIL street: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_chips: centre color #e0dccd not yellow [MUTCD §3B.01]; crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_estate: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_narrow: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_plain: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_plat: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_setts: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_verge: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
#   FAIL street_wide: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]; stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]; UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
# 29 looks judged, 25 fail (MUTCD 11th Ed. §§3B.01, 3B.09, 3B.19, 3C.03; IDM Ch. 53)
# WAYS_MUTCD: FAIL
#
# Command: python3 staging/gemini/checks/check_ways_mutcd.py --break=centerline   (exit 1)
# [BREAK centerline on compliant fixture]
#   FAIL country: centre color #e8e6df not yellow [MUTCD §3B.01]
#   ok   motorway
#   ok   street
# WAYS_MUTCD: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ways_mutcd.py --break=crosswalk   (exit 1)
# [BREAK crosswalk on compliant fixture]
#   ok   country
#   ok   motorway
#   FAIL street: crosswalk stripe 0.70 m not in 0.30-0.61 [MUTCD §3C.03]
# WAYS_MUTCD: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ways_mutcd.py --break=stopbar   (exit 1)
# [BREAK stopbar on compliant fixture]
#   ok   country
#   ok   motorway
#   FAIL street: stop_line setback 1.00 m < 1.22 m [MUTCD §3B.19]
# WAYS_MUTCD: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ways_mutcd.py --break=yield   (exit 1)
# [BREAK yield on compliant fixture]
#   ok   country
#   ok   motorway
#   FAIL street: UK dashed give_way instead of US yield_triangles [MUTCD §3B.19 Fig. 3B-16]
# WAYS_MUTCD: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ways_mutcd.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=centerline: 1 fails (wanted >0)
#   ok   --break=crosswalk: 1 fails (wanted >0)
#   ok   --break=stopbar: 1 fails (wanted >0)
#   ok   --break=yield: 1 fails (wanted >0)
# WAYS_MUTCD SELFTEST: PASS
