"""Item 384 (audit C10): urban & town street intersection corner radii unlocked (no square 90-deg curbs).

Standards cited:
  - Indiana Design Manual (IDM) Chapter 46, Section 46-2.01 (Curb Return Radii): urban and
    town street intersections use 4.5–9.0 m (15–30 ft) curb return radii (4.5 m min passenger
    car / pedestrian urban, 6.0–9.0 m arterial/commercial), never 0.0 m square 90-deg corners.

Inspects:
  1. mods/base/ways/ways_look.json: every kerbed street/avenue/boulevard/main_street look has
     corner_radius in 4.5–9.0 m (not 0).
  2. mods/base/maps/region.json (or tools/map_sections.json corners_gate): every urban/town
     section box in region["junctions"]["corners"] is unlocked (flag == 1, not 0).

Run:
  python3 staging/gemini/checks/check_corners_unlock.py [region.json]
  python3 staging/gemini/checks/check_corners_unlock.py --break=lock
  python3 staging/gemini/checks/check_corners_unlock.py --selftest
"""
import copy
import json
import os
import sys

RADIUS_MIN = 4.5   # 15 ft, IDM §46-2.01
RADIUS_MAX = 9.0   # 30 ft, IDM §46-2.01


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "ways", "ways_look.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def judge(looks, corner_boxes):
    lines = []
    bad = 0
    for name, lk in sorted(looks.items()):
        if name.startswith("_") or not isinstance(lk, dict):
            continue
        if not isinstance(lk.get("kerb"), dict):
            continue
        r = float(lk.get("corner_radius", 0.0))
        ok = RADIUS_MIN <= r <= RADIUS_MAX
        if not ok:
            bad += 1
        lines.append(
            "  %s look %s: corner_radius %.1f m (%.1f-%.1f m) [%s]"
            % ("ok  " if ok else "FAIL", name, r, RADIUS_MIN, RADIUS_MAX, "ok" if ok else "FAIL")
        )

    unlocked = sum(1 for b in corner_boxes if len(b) >= 5 and int(b[4]) == 1)
    locked = len(corner_boxes) - unlocked
    box_ok = len(corner_boxes) == 0 or locked == 0
    if not box_ok:
        bad += 1
    lines.append(
        "  %s corners_gate boxes: %d unlocked, %d locked of %d (0 locked wanted) [%s]"
        % ("ok  " if box_ok else "FAIL", unlocked, locked, len(corner_boxes), "ok" if box_ok else "FAIL")
    )
    return lines, bad


def clean_fixture():
    looks = {
        "street": {"kerb": {"height": 0.15}, "corner_radius": 4.5},
        "avenue": {"kerb": {"height": 0.15}, "corner_radius": 6.0},
    }
    boxes = [[-2, -2, 2, 2, 1], [3, -2, 6, 2, 1]]
    return looks, boxes


def apply_break(looks, boxes, mode):
    looks = copy.deepcopy(looks)
    boxes = copy.deepcopy(boxes)
    if mode == "lock":
        looks["street"]["corner_radius"] = 0.0
        boxes[1][4] = 0
    else:
        raise SystemExit("Unknown --break=%s (use lock)" % mode)
    return looks, boxes


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    _, b1 = judge(*apply_break(*base, "lock"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=lock: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("CORNERS_UNLOCK SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("CORNERS_UNLOCK: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    looks_path = os.path.join(root, "mods", "base", "ways", "ways_look.json")
    looks = json.load(open(looks_path, encoding="utf-8"))
    reg = json.load(open(reg_path, encoding="utf-8"))
    boxes = (reg.get("junctions") or {}).get("corners", [])
    lines, bad = judge(looks, boxes)
    for ln in lines:
        print(ln)
    print("%d checks judged, %d fail (INDOT IDM Ch. 46 §46-2.01, item 384)" % (len(lines), bad))
    print("CORNERS_UNLOCK: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_corners_unlock.py   (exit 1)
# ok   look avenue: corner_radius 6.0 m (4.5-9.0 m) [ok]
#   FAIL look avenue_suburb: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look boulevard: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_market_street: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   ok   look main_street: corner_radius 4.5 m (4.5-9.0 m) [ok]
#   FAIL look main_street_chips: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_estate: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_narrow: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_plain: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_plat: corner_radius 3.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_setts: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_verge: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look main_street_wide: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look market_street: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   ok   look street: corner_radius 4.5 m (4.5-9.0 m) [ok]
#   FAIL look street_chips: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_estate: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_narrow: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_plain: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_plat: corner_radius 3.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_setts: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_verge: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL look street_wide: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL corners_gate boxes: 1 unlocked, 18 locked of 19 (0 locked wanted) [FAIL]
# 24 checks judged, 21 fail (INDOT IDM Ch. 46 §46-2.01, item 384)
# CORNERS_UNLOCK: FAIL
#
# Command: python3 staging/gemini/checks/check_corners_unlock.py --break=lock   (exit 1)
# [BREAK lock on compliant fixture]
#   ok   look avenue: corner_radius 6.0 m (4.5-9.0 m) [ok]
#   FAIL look street: corner_radius 0.0 m (4.5-9.0 m) [FAIL]
#   FAIL corners_gate boxes: 1 unlocked, 1 locked of 2 (0 locked wanted) [FAIL]
# CORNERS_UNLOCK: FAIL (2 fails)
#
# Command: python3 staging/gemini/checks/check_corners_unlock.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=lock: 2 fails (wanted >0)
# CORNERS_UNLOCK SELFTEST: PASS
