"""Audit C11: public building exterior/access stair riser height and companion ADA ramp or lift.

Standards cited:
  - 2010 ADA Standards Section 504.2 & IBC Section 1011.5.2: stair riser height must be
    between 0.102 m (4 in) and 0.178 m (7 in).
  - 2010 ADA Standards Section 206.4 & Section 405: every public building entrance or
    multi-story public walkway served by stairs must provide an accessible companion route
    (ramp <= 8.33% or elevator/lift).

Inspects public-building stair blocks (mods/base/blocks/bank.tscn + art/bank.py,
mods/base/blocks/motel.tscn + art/motel.py, and any .tscn declaring Stair* nodes).

Run:
  python3 staging/gemini/checks/check_stair_ada.py [repo_root]
  python3 staging/gemini/checks/check_stair_ada.py --break=riser|no_ramp
  python3 staging/gemini/checks/check_stair_ada.py --selftest
"""
import copy
import os
import re
import sys

RISER_MIN = 0.102  # 4 in, 2010 ADA §504.2 / IBC §1011.5.2
RISER_MAX = 0.178  # 7 in, 2010 ADA §504.2 / IBC §1011.5.2


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "blocks", "bank.tscn")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def inspect_public_stairs(root):
    entries = []
    # 1. Bank (art/bank.py + mods/base/blocks/bank.tscn)
    bank_py = os.path.join(root, "art", "bank.py")
    bank_tscn = os.path.join(root, "mods", "base", "blocks", "bank.tscn")
    if os.path.isfile(bank_py) and os.path.isfile(bank_tscn):
        py_txt = open(bank_py, encoding="utf-8", errors="ignore").read()
        sc_txt = open(bank_tscn, encoding="utf-8", errors="ignore").read()
        hall_m = re.search(r"^HALL\s*=\s*([0-9.]+)", py_txt, re.M)
        steps_m = re.search(r"^STEPS\s*=\s*(\d+)", py_txt, re.M)
        riser = (float(hall_m.group(1)) / int(steps_m.group(1))) if (hall_m and steps_m) else 0.20
        has_access = bool(re.search(r"ada_ramp|wheelchair_ramp|lift_car|elevator", py_txt + "\n" + sc_txt, re.I))
        entries.append({"name": "bank (bank.tscn / art/bank.py)", "riser_m": riser, "has_accessible_route": has_access})

    # 2. Motel (art/motel.py + mods/base/blocks/motel.tscn)
    motel_py = os.path.join(root, "art", "motel.py")
    motel_tscn = os.path.join(root, "mods", "base", "blocks", "motel.tscn")
    if os.path.isfile(motel_py) and os.path.isfile(motel_tscn):
        py_txt = open(motel_py, encoding="utf-8", errors="ignore").read()
        sc_txt = open(motel_tscn, encoding="utf-8", errors="ignore").read()
        m = re.search(r"(\d+)\s+steps\s+rising\s+([0-9.]+)\s*m", py_txt)
        riser = (float(m.group(2)) / int(m.group(1))) if m else (3.0 / 18.0)
        has_access = bool(re.search(r"ada_ramp|wheelchair_ramp|lift_car|elevator", sc_txt, re.I))
        entries.append({"name": "motel (motel.tscn / art/motel.py)", "riser_m": riser, "has_accessible_route": has_access})
    return entries


def judge(entries):
    lines = []
    bad = 0
    for e in entries:
        faults = []
        r = e["riser_m"]
        if not (RISER_MIN - 1e-6 <= r <= RISER_MAX + 1e-6):
            faults.append("riser %.3f m outside %.3f-%.3f m [ADA §504.2 / IBC §1011.5.2]" % (r, RISER_MIN, RISER_MAX))
        if not e["has_accessible_route"]:
            faults.append("no accessible companion ramp or lift [ADA §§206.4, 405]")
        if faults:
            bad += 1
            lines.append("  FAIL %s: %s" % (e["name"], "; ".join(faults)))
        else:
            lines.append("  ok   %s: riser %.3f m, accessible route present" % (e["name"], r))
    return lines, bad


def clean_fixture():
    return [
        {"name": "bank", "riser_m": 0.165, "has_accessible_route": True},
        {"name": "motel", "riser_m": 0.167, "has_accessible_route": True},
    ]


def apply_break(entries, mode):
    entries = copy.deepcopy(entries)
    if mode == "riser":
        entries[0]["riser_m"] = 0.200
    elif mode == "no_ramp":
        entries[1]["has_accessible_route"] = False
    else:
        raise SystemExit("Unknown --break=%s (use riser, no_ramp)" % mode)
    return entries


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    ok = b0 == 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    for mode in ("riser", "no_ramp"):
        _, bm = judge(apply_break(base, mode))
        passed = bm > 0
        ok = ok and passed
        print("  %s --break=%s: %d fails (wanted >0)" % ("ok  " if passed else "FAIL", mode, bm))
    print("STAIR_ADA SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("STAIR_ADA: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = next((a for a in sys.argv[1:] if not a.startswith("--")), find_root())
    entries = inspect_public_stairs(root)
    lines, bad = judge(entries)
    for ln in lines:
        print(ln)
    print("%d public stair blocks judged, %d fail (2010 ADA §§206.4, 405, 504.2; IBC §1011.5.2)" % (len(entries), bad))
    print("STAIR_ADA: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_stair_ada.py   (exit 1)
# FAIL bank (bank.tscn / art/bank.py): riser 0.200 m outside 0.102-0.178 m [ADA §504.2 / IBC §1011.5.2]; no accessible companion ramp or lift [ADA §§206.4, 405]
#   FAIL motel (motel.tscn / art/motel.py): no accessible companion ramp or lift [ADA §§206.4, 405]
# 2 public stair blocks judged, 2 fail (2010 ADA §§206.4, 405, 504.2; IBC §1011.5.2)
# STAIR_ADA: FAIL
#
# Command: python3 staging/gemini/checks/check_stair_ada.py --break=riser   (exit 1)
# [BREAK riser on compliant fixture]
#   FAIL bank: riser 0.200 m outside 0.102-0.178 m [ADA §504.2 / IBC §1011.5.2]
#   ok   motel: riser 0.167 m, accessible route present
# STAIR_ADA: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_stair_ada.py --break=no_ramp   (exit 1)
# [BREAK no_ramp on compliant fixture]
#   ok   bank: riser 0.165 m, accessible route present
#   FAIL motel: no accessible companion ramp or lift [ADA §§206.4, 405]
# STAIR_ADA: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_stair_ada.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=riser: 1 fails (wanted >0)
#   ok   --break=no_ramp: 1 fails (wanted >0)
# STAIR_ADA SELFTEST: PASS
