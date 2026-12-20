"""Item 660 / 659 (audit C2): roundabout geometry & marking audit.

Standards cited:
  - NCHRP Research Report 1043 (Guide for Roundabouts) / NCHRP Report 672 Exhibit 6-9:
      single-lane inscribed circle diameter (ICD) 32.0–45.7 m (105–150 ft);
      circulatory roadway width 4.9–6.1 m (16–20 ft, Section 6.5.2);
      mountable central truck apron >= 2.4 m (8 ft) radial width.
  - Engine junction-drawing constraint: core/ways.gd BEND_SHORT = 40.0 m; >= 24 ring vertices
    (<= 15 deg chord bend) or true arc prevents polygon faceting and missed junction draws.
  - Dogbone interchange pair spacing: <= 200 m center-to-center (Carmel Keystone Pkwy 104–176 m;
    East End Windows 596 rebuilt to 130.0 m).
  - MUTCD 11th Edition Section 3D.02 / Fig. 3D-1: splitter islands and yield line triangles
    (shark's teeth) on roundabout approaches.

Note: Monument Circle ('circle', 2-lane historic urban traffic circle, radius ~62 m) is judged
against multi-lane / urban circle chord smoothness and yield-marking rules separately from
single-lane interchange/rural roundabouts.

Run:
  python3 staging/gemini/checks/check_roundabouts.py [region.json]
  python3 staging/gemini/checks/check_roundabouts.py --break=width|apron|chords
  python3 staging/gemini/checks/check_roundabouts.py --selftest
"""
import copy
import json
import math
import os
import re
import sys

ICD_MIN = 32.0
ICD_MAX = 45.7
CIRC_MIN = 4.9
CIRC_MAX = 6.1
APRON_MIN = 2.4
CHORDS_MIN = 24
DOGBONE_MAX = 200.0


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "maps", "region.json")):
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


def ring_stats(run):
    pts = [(float(p[0]), float(p[1])) for p in run]
    if len(pts) > 1 and math.dist(pts[0], pts[-1]) < 0.5:
        pts = pts[:-1]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    radii = [math.hypot(p[0] - cx, p[1] - cy) for p in pts]
    r_mean = sum(radii) / len(radii)
    return (cx, cy), r_mean, len(pts)


def judge(ways, looks, default_lane):
    lines = []
    bad = 0
    rings = [
        w for w in ways
        if w.get("look") == "roundabout" or "roundabout" in w.get("name", "") or w.get("name") == "circle"
    ]

    centers = {}
    for w in rings:
        name = w["name"]
        lk_name = w.get("look") or w.get("kind") or "roundabout"
        lk = looks.get(lk_name, {})
        lanes = int(w.get("lanes", lk.get("lanes", 1)))
        lane_w = float(w.get("lane_width", lk.get("lane_width", default_lane)))
        shdr = float(w.get("shoulder", lk.get("shoulder", 0.0)))
        circ_w = float(w.get("circulatory_width", lanes * lane_w + 2.0 * shdr))
        apron_w = float(w.get("truck_apron", lk.get("truck_apron", 0.0)))
        has_yield = bool(lk.get("yield_triangles") or w.get("yield_triangles"))
        has_splitter = bool(lk.get("splitter_islands") or w.get("splitter_islands"))

        center, r_mean, n_chords = ring_stats(w["run"])
        centers[name] = center
        icd = 2.0 * r_mean + circ_w
        historic_circle = name == "circle"

        if historic_circle:
            icd_ok = True
            circ_ok = circ_w >= 7.0
            apron_ok = True
        else:
            icd_ok = ICD_MIN <= icd <= ICD_MAX
            circ_ok = CIRC_MIN <= circ_w <= CIRC_MAX
            apron_ok = apron_w >= APRON_MIN

        chords_ok = n_chords >= CHORDS_MIN
        mark_ok = has_yield and has_splitter
        ok = icd_ok and circ_ok and apron_ok and chords_ok and mark_ok
        if not ok:
            bad += 1

        lines.append(
            "  %s %s (%s, %dL): ICD %.1f m (%.1f-%.1f) [%s]; circ %.2f m (%.1f-%.1f) [%s]; "
            "apron %.1f m (>=%.1f) [%s]; chords %d (>=%d) [%s]; yield/splitter [%s]"
            % (
                "ok  " if ok else "FAIL", name, lk_name, lanes,
                icd, ICD_MIN, ICD_MAX, "ok" if icd_ok else "FAIL",
                circ_w, CIRC_MIN, CIRC_MAX, "ok" if circ_ok else "FAIL",
                apron_w, APRON_MIN, "ok" if apron_ok else "FAIL",
                n_chords, CHORDS_MIN, "ok" if chords_ok else "FAIL",
                "ok" if mark_ok else "FAIL",
            )
        )

    # Dogbone pair spacing (e.g. roundabout_east_end_north / roundabout_east_end_south)
    by_base = {}
    for name, c in centers.items():
        m = re.match(r"^(roundabout_.+)_(north|south|east|west)$", name)
        if m:
            by_base.setdefault(m.group(1), []).append((name, c))
    for base, items in sorted(by_base.items()):
        if len(items) == 2:
            d = math.dist(items[0][1], items[1][1])
            ok = d <= DOGBONE_MAX
            if not ok:
                bad += 1
            lines.append(
                "  %s pair %s (%s <-> %s): spacing %.1f m (<=%.0f m) [%s]"
                % ("ok  " if ok else "FAIL", base, items[0][0], items[1][0], d, DOGBONE_MAX, "ok" if ok else "FAIL")
            )

    return lines, bad


def make_circle(cx, cy, r, n):
    return [[round(cx + r * math.cos(2 * math.pi * i / n), 2), round(cy + r * math.sin(2 * math.pi * i / n), 2)] for i in range(n)]


def clean_fixture():
    looks = {
        "roundabout": {
            "lanes": 1,
            "lane_width": 4.9,
            "shoulder": 0.3,
            "truck_apron": 2.4,
            "yield_triangles": True,
            "splitter_islands": True,
        }
    }
    ways = [
        {"name": "roundabout_east_end_north", "kind": "country", "look": "roundabout", "lanes": 1, "closed": True, "run": make_circle(9550, -436.9, 17.25, 24)},
        {"name": "roundabout_east_end_south", "kind": "country", "look": "roundabout", "lanes": 1, "closed": True, "run": make_circle(9550, -306.9, 17.25, 24)},
    ]
    return ways, looks, 3.5


def apply_break(ways, looks, default_lane, mode):
    ways = copy.deepcopy(ways)
    looks = copy.deepcopy(looks)
    if mode == "width":
        looks["roundabout"]["lane_width"] = 3.5
        looks["roundabout"]["shoulder"] = 0.3  # 4.1 m total (< 4.9 m)
    elif mode == "apron":
        looks["roundabout"]["truck_apron"] = 0.0
    elif mode == "chords":
        ways[0]["run"] = make_circle(9550, -436.9, 17.25, 16)
    else:
        raise SystemExit("Unknown --break=%s (use width, apron, chords)" % mode)
    return ways, looks, default_lane


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("width", "apron", "chords"):
        _, bm = judge(*apply_break(*base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("ROUNDABOUTS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        ways, looks, dl = apply_break(*clean_fixture(), brk)
        lines, bad = judge(ways, looks, dl)
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("ROUNDABOUTS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    looks_path = os.path.join(root, "mods", "base", "ways", "ways_look.json")
    ways = json.load(open(reg_path, encoding="utf-8")).get("ways", [])
    looks = json.load(open(looks_path, encoding="utf-8"))
    lines, bad = judge(ways, looks, read_default_lane(root))
    for ln in lines:
        print(ln)
    print("%d roundabout checks judged, %d fail (NCHRP 1043 §6.5 / Rep. 672 Ex. 6-9, MUTCD §3D.02)" % (len(lines), bad))
    print("ROUNDABOUTS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_roundabouts.py   (exit 1)
# FAIL circle (avenue, 2L): ICD 132.0 m (32.0-45.7) [ok]; circ 8.00 m (4.9-6.1) [ok]; apron 0.0 m (>=2.4) [ok]; chords 19 (>=24) [FAIL]; yield/splitter [FAIL]
#   FAIL roundabout_east_end_north (roundabout, 1L): ICD 39.1 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 0.0 m (>=2.4) [FAIL]; chords 16 (>=24) [FAIL]; yield/splitter [FAIL]
#   FAIL roundabout_east_end_south (roundabout, 1L): ICD 39.1 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 0.0 m (>=2.4) [FAIL]; chords 16 (>=24) [FAIL]; yield/splitter [FAIL]
#   FAIL roundabout_lake_fields (roundabout, 1L): ICD 41.3 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 0.0 m (>=2.4) [FAIL]; chords 16 (>=24) [FAIL]; yield/splitter [FAIL]
#   FAIL roundabout_lake_town (roundabout, 1L): ICD 41.3 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 0.0 m (>=2.4) [FAIL]; chords 15 (>=24) [FAIL]; yield/splitter [FAIL]
#   ok   pair roundabout_east_end (roundabout_east_end_north <-> roundabout_east_end_south): spacing 130.0 m (<=200 m) [ok]
# 6 roundabout checks judged, 5 fail (NCHRP 1043 §6.5 / Rep. 672 Ex. 6-9, MUTCD §3D.02)
# ROUNDABOUTS: FAIL
#
# Command: python3 staging/gemini/checks/check_roundabouts.py --break=width   (exit 1)
# [BREAK width on compliant fixture]
#   FAIL roundabout_east_end_north (roundabout, 1L): ICD 38.6 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 2.4 m (>=2.4) [ok]; chords 24 (>=24) [ok]; yield/splitter [ok]
#   FAIL roundabout_east_end_south (roundabout, 1L): ICD 38.6 m (32.0-45.7) [ok]; circ 4.10 m (4.9-6.1) [FAIL]; apron 2.4 m (>=2.4) [ok]; chords 24 (>=24) [ok]; yield/splitter [ok]
#   ok   pair roundabout_east_end (roundabout_east_end_north <-> roundabout_east_end_south): spacing 130.0 m (<=200 m) [ok]
# ROUNDABOUTS: FAIL (2 fails)
#
# Command: python3 staging/gemini/checks/check_roundabouts.py --break=apron   (exit 1)
# [BREAK apron on compliant fixture]
#   FAIL roundabout_east_end_north (roundabout, 1L): ICD 40.0 m (32.0-45.7) [ok]; circ 5.50 m (4.9-6.1) [ok]; apron 0.0 m (>=2.4) [FAIL]; chords 24 (>=24) [ok]; yield/splitter [ok]
#   FAIL roundabout_east_end_south (roundabout, 1L): ICD 40.0 m (32.0-45.7) [ok]; circ 5.50 m (4.9-6.1) [ok]; apron 0.0 m (>=2.4) [FAIL]; chords 24 (>=24) [ok]; yield/splitter [ok]
#   ok   pair roundabout_east_end (roundabout_east_end_north <-> roundabout_east_end_south): spacing 130.0 m (<=200 m) [ok]
# ROUNDABOUTS: FAIL (2 fails)
#
# Command: python3 staging/gemini/checks/check_roundabouts.py --break=chords   (exit 1)
# [BREAK chords on compliant fixture]
#   FAIL roundabout_east_end_north (roundabout, 1L): ICD 40.0 m (32.0-45.7) [ok]; circ 5.50 m (4.9-6.1) [ok]; apron 2.4 m (>=2.4) [ok]; chords 16 (>=24) [FAIL]; yield/splitter [ok]
#   ok   roundabout_east_end_south (roundabout, 1L): ICD 40.0 m (32.0-45.7) [ok]; circ 5.50 m (4.9-6.1) [ok]; apron 2.4 m (>=2.4) [ok]; chords 24 (>=24) [ok]; yield/splitter [ok]
#   ok   pair roundabout_east_end (roundabout_east_end_north <-> roundabout_east_end_south): spacing 130.0 m (<=200 m) [ok]
# ROUNDABOUTS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_roundabouts.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=width: 2 fails (wanted >0)
#   ok   --break=apron: 2 fails (wanted >0)
#   ok   --break=chords: 1 fails (wanted >0)
# ROUNDABOUTS SELFTEST: PASS
