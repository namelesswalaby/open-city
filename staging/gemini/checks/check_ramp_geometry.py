"""Item 660 / 708 / 659 (audit C1): ramp geometry beyond T1–T3 terminals — lane width, right/left
shoulders, crossroad diamond termini spacing, vertical grade, gore chevron marking spec, and
interchange 4-movement continuity.

Standards cited:
  - Indiana Design Manual (IDM) Chapter 48, Table 48-4A & Fig. 48-4: single-lane ramp traveled
    way >= 4.88 m (16 ft), right shoulder >= 2.44 m (8 ft), left shoulder >= 1.22 m (4 ft).
  - IDM Section 48-5.04(01): ramp maximum upgrade <= 5.0% (downgrade <= 6.0%).
  - MoDOT Engineering Policy Guide (EPG) Section 234.2: diamond ramp termini spacing along the
    crossroad <= 305 m (1,000 ft; target 244 m / 800 ft).
  - MUTCD 11th Edition Section 3B.05 / Fig. 3B-8: exit/entrance gore neutral-area chevrons /
    channelizing line spec on ramp/motorway looks.
  - IDM Chapter 48: full-access motorway-to-arterial interchanges provide 4 movements (2 exits,
    2 entrances), unless intentionally a terminal/partial interchange (flagged for review).

Run:
  python3 staging/gemini/checks/check_ramp_geometry.py [region.json]
  python3 staging/gemini/checks/check_ramp_geometry.py --break=width|grade|partial
  python3 staging/gemini/checks/check_ramp_geometry.py --selftest
"""
import copy
import json
import math
import os
import re
import sys

LANE_MIN = 4.88        # 16 ft, IDM Table 48-4A
SHDR_RIGHT_MIN = 2.44  # 8 ft, IDM Table 48-4A
SHDR_LEFT_MIN = 1.22   # 4 ft, IDM Table 48-4A
TERMINI_MAX = 305.0    # 1,000 ft, MoDOT EPG §234.2
GRADE_UP_MAX = 5.0     # %, IDM §48-5.04(01)
GRADE_DN_MAX = 6.0     # %, IDM §48-5.04(01)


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


def xy(pt):
    return (float(pt[0]), float(pt[1]))


def max_run_grades(run):
    """Return (max_up_pct, max_down_pct) across explicit 3D elevation vertices (len >= 3)."""
    up, dn = 0.0, 0.0
    for a, b in zip(run, run[1:]):
        if len(a) >= 3 and len(b) >= 3:
            horiz = math.hypot(b[0] - a[0], b[1] - a[1])
            if horiz < 1.0:
                continue
            g = 100.0 * (float(b[2]) - float(a[2])) / horiz
            if g > up:
                up = g
            if -g > dn:
                dn = -g
    return up, dn


def ic_key(name):
    """Group ramp names like col_-3_1_to_east_west_1 / east_west_to_col_-3_1_2 by unordered road pair."""
    m = re.match(r"^(.+?)_to_(.+?)_\d+$", name)
    if not m:
        return None
    a, b = m.group(1), m.group(2)
    return tuple(sorted((a, b)))


def judge(ways, looks, default_lane):
    lines = []
    bad = 0
    ramps = [w for w in ways if w.get("kind") == "ramp"]

    # 1. Per-ramp width, shoulder, gore spec, and explicit 3D grade
    for r in ramps:
        look_name = r.get("look") or "ramp"
        lk = looks.get(look_name, looks.get("ramp", {}))
        lane_w = float(r.get("lane_width", lk.get("lane_width", default_lane)))
        shdr_r = float(r.get("shoulder_right", lk.get("shoulder_right", lk.get("shoulder", 0.0))))
        shdr_l = float(r.get("shoulder_left", lk.get("shoulder_left", lk.get("shoulder", 0.0))))
        paint_ats = {p.get("at") for p in lk.get("paint", []) if isinstance(p, dict)}
        has_gore = bool(lk.get("gore_chevrons") or "gore" in paint_ats or "gore_chevrons" in paint_ats)
        up, dn = max_run_grades(r.get("run", []))

        w_ok = lane_w >= LANE_MIN
        s_ok = shdr_r >= SHDR_RIGHT_MIN and shdr_l >= SHDR_LEFT_MIN
        g_ok = up <= GRADE_UP_MAX and dn <= GRADE_DN_MAX
        gore_ok = has_gore
        ok = w_ok and s_ok and g_ok and gore_ok
        if not ok:
            bad += 1
        lines.append(
            "  %s ramp %s (%s): lane %.2f m (>=%.2f) [%s]; shdr R/L %.2f/%.2f m (>=%.2f/%.2f) [%s]; "
            "grade +%.2f/-%.2f%% (<=%.1f/%.1f%%) [%s]; gore_chevrons [%s]"
            % (
                "ok  " if ok else "FAIL", r["name"], look_name,
                lane_w, LANE_MIN, "ok" if w_ok else "FAIL",
                shdr_r, shdr_l, SHDR_RIGHT_MIN, SHDR_LEFT_MIN, "ok" if s_ok else "FAIL",
                up, dn, GRADE_UP_MAX, GRADE_DN_MAX, "ok" if g_ok else "FAIL",
                "ok" if gore_ok else "FAIL",
            )
        )

    # 2. Interchange grouping: 4-movement continuity & crossroad termini spacing
    groups = {}
    for r in ramps:
        k = ic_key(r["name"])
        if k:
            groups.setdefault(k, []).append(r)

    motorway_names = {w["name"] for w in ways if w.get("kind") == "motorway"}
    for pair in sorted(groups):
        grp = groups[pair]
        # Skip motorway-to-motorway system interchanges for crossroad termini check
        is_system = pair[0] in motorway_names and pair[1] in motorway_names
        # Count exits vs entrances
        exits = [r for r in grp if r["name"].split("_to_")[0] in motorway_names]
        ents = [r for r in grp if r["name"].split("_to_")[0] not in motorway_names]
        # Crossroad termini: the end of each ramp NOT on the motorway
        termini = []
        for r in grp:
            run = r.get("run", [])
            if len(run) < 2:
                continue
            src = r["name"].split("_to_")[0]
            end_pt = xy(run[-1]) if src in motorway_names else xy(run[0])
            termini.append(end_pt)
        max_span = 0.0
        for i in range(len(termini)):
            for j in range(i + 1, len(termini)):
                d = math.dist(termini[i], termini[j])
                if d > max_span:
                    max_span = d

        if is_system:
            cont_ok = len(grp) >= 4
            span_ok = True
        else:
            cont_ok = len(grp) >= 4 and len(exits) >= 2 and len(ents) >= 2
            span_ok = max_span <= TERMINI_MAX
        ok = cont_ok and span_ok
        if not ok:
            bad += 1
        lines.append(
            "  %s ic %s <-> %s: %d ramps (%d exit, %d ent; >=4 full IC) [%s]; termini span %.1f m (<=%.0f m) [%s]"
            % (
                "ok  " if ok else "FAIL", pair[0], pair[1], len(grp), len(exits), len(ents),
                "ok" if cont_ok else "FAIL",
                max_span, TERMINI_MAX, "ok" if span_ok else "FAIL",
            )
        )

    return lines, bad


def clean_fixture():
    looks = {
        "ramp": {
            "lane_width": 4.88,
            "shoulder_right": 2.44,
            "shoulder_left": 1.22,
            "gore_chevrons": True,
            "paint": [{"at": "gore_chevrons", "width": 0.45, "color": "#e8e6df"}],
        }
    }
    ways = [
        {"name": "mw", "kind": "motorway", "lanes": 6, "run": [[0, 0, 0], [2000, 0, 0]]},
        {"name": "cr", "kind": "country", "lanes": 2, "run": [[1000, -400, 8], [1000, 400, 8]]},
        {"name": "mw_to_cr_1", "kind": "ramp", "run": [[600, 14, 0], [990, 90, 8]]},
        {"name": "mw_to_cr_2", "kind": "ramp", "run": [[1400, -14, 0], [1010, -90, 8]]},
        {"name": "cr_to_mw_1", "kind": "ramp", "run": [[1010, 90, 8], [1400, 14, 0]]},
        {"name": "cr_to_mw_2", "kind": "ramp", "run": [[990, -90, 8], [600, -14, 0]]},
    ]
    return ways, looks, 4.88


def apply_break(ways, looks, default_lane, mode):
    ways = copy.deepcopy(ways)
    looks = copy.deepcopy(looks)
    if mode == "width":
        looks["ramp"]["lane_width"] = 3.50
    elif mode == "grade":
        # 100 m run with 6.0 m climb => 6.0% upgrade (> 5.0% limit)
        ways[2]["run"] = [[900, 14, 0.0], [1000, 14, 6.0]]
    elif mode == "partial":
        ways = [w for w in ways if w["name"] not in ("mw_to_cr_2", "cr_to_mw_2")]
    else:
        raise SystemExit("Unknown --break=%s (use width, grade, partial)" % mode)
    return ways, looks, default_lane


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("width", "grade", "partial"):
        _, bm = judge(*apply_break(*base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("RAMP_GEOM SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("RAMP_GEOM: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    looks_path = os.path.join(root, "mods", "base", "ways", "ways_look.json")
    ways = json.load(open(reg_path, encoding="utf-8")).get("ways", [])
    looks = json.load(open(looks_path, encoding="utf-8"))
    lines, bad = judge(ways, looks, read_default_lane(root))
    for ln in lines:
        print(ln)
    print("%d checks judged, %d fail (IDM Ch. 48 Table 48-4A / §48-5.04, MoDOT EPG §234.2, MUTCD §3B.05)" % (len(lines), bad))
    print("RAMP_GEOM: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_ramp_geometry.py   (exit 1)
# FAIL ramp col_-3_1_to_east_west_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp col_-3_1_to_east_west_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp east_west_to_col_-3_1_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp east_west_to_col_-3_1_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp col_-4_2_to_east_west_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp col_-4_2_to_east_west_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp east_west_to_col_-4_2_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp east_west_to_col_-4_2_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp north_south_to_east_west_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
#   FAIL ramp north_south_to_east_west_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 1.50/1.50 m (>=2.44/1.22) [FAIL]; grade +0.00/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [FAIL]
# ... (58 lines omitted; full list emitted on run) ...
#   FAIL ic north_south <-> plat: 2 ramps (1 exit, 1 ent; >=4 full IC) [FAIL]; termini span 100.0 m (<=305 m) [ok]
#   ok   ic north_south <-> ring: 6 ramps (6 exit, 0 ent; >=4 full IC) [ok]; termini span 5760.4 m (<=305 m) [ok]
#   FAIL ic north_south <-> row_-3_1: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 480.0 m (<=305 m) [FAIL]
#   FAIL ic north_south <-> row_-5_1: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 480.0 m (<=305 m) [FAIL]
#   FAIL ic north_south <-> row_3_1: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 480.0 m (<=305 m) [FAIL]
#   FAIL ic north_south <-> row_5_2: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 480.0 m (<=305 m) [FAIL]
#   FAIL ic old_highway <-> ring: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 479.9 m (<=305 m) [FAIL]
#   FAIL ic quarry_road <-> ring: 2 ramps (1 exit, 1 ent; >=4 full IC) [FAIL]; termini span 0.0 m (<=305 m) [ok]
# 76 checks judged, 73 fail (IDM Ch. 48 Table 48-4A / §48-5.04, MoDOT EPG §234.2, MUTCD §3B.05)
# RAMP_GEOM: FAIL
#
# Command: python3 staging/gemini/checks/check_ramp_geometry.py --break=width   (exit 1)
# [BREAK width on compliant fixture]
#   FAIL ramp mw_to_cr_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +2.01/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   FAIL ramp mw_to_cr_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +2.01/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   FAIL ramp cr_to_mw_1 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +0.00/-2.01% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   FAIL ramp cr_to_mw_2 (ramp): lane 3.50 m (>=4.88) [FAIL]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +0.00/-2.01% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   ok   ic cr <-> mw: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 181.1 m (<=305 m) [ok]
# RAMP_GEOM: FAIL (4 fails)
#
# Command: python3 staging/gemini/checks/check_ramp_geometry.py --break=grade   (exit 1)
# [BREAK grade on compliant fixture]
#   FAIL ramp mw_to_cr_1 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +6.00/-0.00% (<=5.0/6.0%) [FAIL]; gore_chevrons [ok]
#   ok   ramp mw_to_cr_2 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +2.01/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   ok   ramp cr_to_mw_1 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +0.00/-2.01% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   ok   ramp cr_to_mw_2 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +0.00/-2.01% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   ok   ic cr <-> mw: 4 ramps (2 exit, 2 ent; >=4 full IC) [ok]; termini span 181.1 m (<=305 m) [ok]
# RAMP_GEOM: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ramp_geometry.py --break=partial   (exit 1)
# [BREAK partial on compliant fixture]
#   ok   ramp mw_to_cr_1 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +2.01/-0.00% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   ok   ramp cr_to_mw_1 (ramp): lane 4.88 m (>=4.88) [ok]; shdr R/L 2.44/1.22 m (>=2.44/1.22) [ok]; grade +0.00/-2.01% (<=5.0/6.0%) [ok]; gore_chevrons [ok]
#   FAIL ic cr <-> mw: 2 ramps (1 exit, 1 ent; >=4 full IC) [FAIL]; termini span 20.0 m (<=305 m) [ok]
# RAMP_GEOM: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_ramp_geometry.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=width: 4 fails (wanted >0)
#   ok   --break=grade: 1 fails (wanted >0)
#   ok   --break=partial: 1 fails (wanted >0)
# RAMP_GEOM SELFTEST: PASS
