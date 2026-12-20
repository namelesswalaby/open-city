"""Audit C7: block paint-slab count vs core/square.gd MAX_PAINT runtime cap.

Standards cited:
  - MUTCD 11th Edition Part 3: continuous, legible pavement markings (no silent truncation of
    stalls, crosswalks, or directional arrows).
  - Engine invariant (core/square.gd MAX_PAINT): any block declaring more paint slabs than
    MAX_PAINT has its excess slabs silently dropped at runtime (e.g. mega_mart.tscn & mall.tscn
    declare 78 paint slabs vs MAX_PAINT = 40, dropping 48.7% of markings).

Run:
  python3 staging/gemini/checks/check_paint_cap.py [blocks_dir]
  python3 staging/gemini/checks/check_paint_cap.py --break=cap
  python3 staging/gemini/checks/check_paint_cap.py --selftest
"""
import copy
import glob
import json
import os
import re
import sys


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "core", "square.gd")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def read_max_paint(root):
    p = os.path.join(root, "core", "square.gd")
    if os.path.isfile(p):
        m = re.search(r"const\s+MAX_PAINT\s*:=\s*(\d+)", open(p, encoding="utf-8").read())
        if m:
            return int(m.group(1))
    return 40


def count_paint_slabs(blocks_dir):
    counts = {}
    for p in sorted(glob.glob(os.path.join(blocks_dir, "*.json"))):
        name = os.path.basename(p)
        data = json.load(open(p, encoding="utf-8"))
        paint = data.get("paint", [])
        if isinstance(paint, list) and len(paint) > 0:
            counts[name] = len(paint)
    for p in sorted(glob.glob(os.path.join(blocks_dir, "*.tscn"))):
        name = os.path.basename(p)
        txt = open(p, encoding="utf-8", errors="ignore").read()
        # Count nodes using core/blocks/paint.gd (script = ExtResource("paint"))
        pid_m = re.search(r'path="res://core/blocks/paint\.gd"\s+id="([^"]+)"', txt)
        if not pid_m:
            continue
        pid = re.escape(pid_m.group(1))
        n = len(re.findall(r'script\s*=\s*ExtResource\("%s"\)' % pid, txt))
        if n > 0:
            counts[name] = n
    return counts


def judge(counts, max_paint):
    lines = []
    bad = 0
    for name in sorted(counts):
        n = counts[name]
        ok = n <= max_paint
        if not ok:
            bad += 1
        lines.append(
            "  %s %s: %d paint slabs (MAX_PAINT=%d) [%s]"
            % ("ok  " if ok else "FAIL", name, n, max_paint, "ok" if ok else "FAIL — %d dropped" % (n - max_paint))
        )
    return lines, bad


def clean_fixture():
    return {"oxgate_strip.tscn": 28, "walabys_parking.json": 12}, 40


def apply_break(counts, max_paint, mode):
    counts = copy.deepcopy(counts)
    if mode == "cap":
        counts["fixture_lot.tscn"] = max_paint + 5
    else:
        raise SystemExit("Unknown --break=%s (use cap)" % mode)
    return counts, max_paint


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    _, b1 = judge(*apply_break(*base, "cap"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=cap: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("PAINT_CAP SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        counts, mp = apply_break(*clean_fixture(), brk)
        lines, bad = judge(counts, mp)
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("PAINT_CAP: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    bdir = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "blocks"))
    mp = read_max_paint(root)
    counts = count_paint_slabs(bdir)
    lines, bad = judge(counts, mp)
    for ln in lines:
        print(ln)
    print("%d painted blocks judged against MAX_PAINT=%d, %d fail (MUTCD Part 3)" % (len(counts), mp, bad))
    print("PAINT_CAP: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_paint_cap.py   (exit 1)
# ok   air_belt.json: 1 paint slabs (MAX_PAINT=40) [ok]
#   ok   air_carpark.json: 31 paint slabs (MAX_PAINT=40) [ok]
#   ok   air_terminal.json: 10 paint slabs (MAX_PAINT=40) [ok]
#   ok   airfield.json: 2 paint slabs (MAX_PAINT=40) [ok]
#   ok   apron.json: 14 paint slabs (MAX_PAINT=40) [ok]
#   ok   block_one.json: 7 paint slabs (MAX_PAINT=40) [ok]
#   ok   bungalows.json: 10 paint slabs (MAX_PAINT=40) [ok]
#   ok   car_dealer.tscn: 12 paint slabs (MAX_PAINT=40) [ok]
#   ok   crags.json: 22 paint slabs (MAX_PAINT=40) [ok]
#   ok   dam_bank.json: 2 paint slabs (MAX_PAINT=40) [ok]
# ... (133 lines omitted; full list emitted on run) ...
#   ok   town_hall.json: 19 paint slabs (MAX_PAINT=40) [ok]
#   ok   viewpoint.json: 28 paint slabs (MAX_PAINT=40) [ok]
#   ok   village_green.json: 4 paint slabs (MAX_PAINT=40) [ok]
#   ok   walabys_crossing.json: 29 paint slabs (MAX_PAINT=40) [ok]
#   ok   walabys_parking.json: 36 paint slabs (MAX_PAINT=40) [ok]
#   ok   warehouses.json: 14 paint slabs (MAX_PAINT=40) [ok]
#   ok   woods.json: 2 paint slabs (MAX_PAINT=40) [ok]
#   ok   works.json: 14 paint slabs (MAX_PAINT=40) [ok]
# 151 painted blocks judged against MAX_PAINT=40, 2 fail (MUTCD Part 3)
# PAINT_CAP: FAIL
#
# Command: python3 staging/gemini/checks/check_paint_cap.py --break=cap   (exit 1)
# [BREAK cap on compliant fixture]
#   FAIL fixture_lot.tscn: 45 paint slabs (MAX_PAINT=40) [FAIL — 5 dropped]
#   ok   oxgate_strip.tscn: 28 paint slabs (MAX_PAINT=40) [ok]
#   ok   walabys_parking.json: 12 paint slabs (MAX_PAINT=40) [ok]
# PAINT_CAP: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_paint_cap.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=cap: 1 fails (wanted >0)
# PAINT_CAP SELFTEST: PASS
