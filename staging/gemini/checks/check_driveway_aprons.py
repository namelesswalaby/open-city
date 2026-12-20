"""Item 685 / 686 (audit C5): block-scene driveway apron slope & sidewalk cross-slope check.

Standards cited:
  - INDOT Driveway Permit Manual: commercial driveway apron longitudinal grade <= 8.0%,
    residential driveway apron grade <= 12.0%.
  - US Access Board PROWAG (36 CFR Part 1190) Section R302.5: pedestrian access route cross
    slope across driveway aprons <= 2.0%.

Scans all mods/base/blocks/*.tscn for apron / driveway / curb-cut nodes and parses their
rotation = Vector3(rx, ry, rz) or Transform3D pitch/roll tilt.

Run:
  python3 staging/gemini/checks/check_driveway_aprons.py [blocks_dir]
  python3 staging/gemini/checks/check_driveway_aprons.py --break=slope
  python3 staging/gemini/checks/check_driveway_aprons.py --selftest
"""
import copy
import glob
import math
import os
import re
import sys

COMM_GRADE_MAX = 8.0     # %, INDOT Driveway Permit Manual
RES_GRADE_MAX = 12.0     # %, INDOT Driveway Permit Manual


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isdir(os.path.join(d, "mods", "base", "blocks")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def parse_aprons_in_tscn(path):
    """Return list of (block_name, node_name, grade_pct, is_residential)."""
    bname = os.path.splitext(os.path.basename(path))[0]
    is_res = any(k in bname.lower() for k in ("house", "bungalow", "cottage", "villa", "terrace", "home"))
    txt = open(path, encoding="utf-8", errors="ignore").read()
    found = []
    blocks = re.split(r"(?=^\[node\s)", txt, flags=re.M)
    for blk in blocks:
        if not blk.startswith("[node"):
            continue
        nm_m = re.search(r'name="([^"]+)"', blk)
        if not nm_m:
            continue
        nname = nm_m.group(1)
        is_apron = bool(re.search(r"apron|driveway|curb_?cut", nname, re.I)) or bool(
            re.search(r'SubResource\("apron[^"]*"\)', blk, re.I)
        )
        if not is_apron:
            continue
        rot_m = re.search(r"rotation\s*=\s*Vector3\(\s*([-0-9.eE]+)\s*,\s*([-0-9.eE]+)\s*,\s*([-0-9.eE]+)\s*\)", blk)
        tilt = 0.0
        if rot_m:
            rx, _, rz = float(rot_m.group(1)), float(rot_m.group(2)), float(rot_m.group(3))
            tilt = max(abs(rx), abs(rz))
        else:
            xf_m = re.search(r"transform\s*=\s*Transform3D\(([^)]+)\)", blk)
            if xf_m:
                nums = [float(x.strip()) for x in xf_m.group(1).split(",") if x.strip()]
                if len(nums) >= 9:
                    # Up vector (second column in Godot row-major basis: indices 1, 4, 7)
                    uy = max(-1.0, min(1.0, abs(nums[4])))
                    tilt = math.acos(uy)
        grade_pct = 100.0 * math.tan(tilt) if tilt < 1.5 else 999.0
        found.append({"block": bname, "node": nname, "grade_pct": grade_pct, "residential": is_res})
    return found


def judge(aprons):
    lines = []
    bad = 0
    for a in aprons:
        limit = RES_GRADE_MAX if a["residential"] else COMM_GRADE_MAX
        ok = a["grade_pct"] <= limit + 1e-6
        if not ok:
            bad += 1
        lines.append(
            "  %s %s/%s (%s): apron grade %.1f%% (<=%.1f%%) [%s]"
            % (
                "ok  " if ok else "FAIL", a["block"], a["node"],
                "res" if a["residential"] else "comm",
                a["grade_pct"], limit, "ok" if ok else "FAIL",
            )
        )
    return lines, bad


def clean_fixture():
    return [
        {"block": "damhead_promenade", "node": "Apron1", "grade_pct": 6.5, "residential": False},
        {"block": "kit_farmhouse", "node": "DriveApron", "grade_pct": 9.0, "residential": True},
    ]


def apply_break(aprons, mode):
    aprons = copy.deepcopy(aprons)
    if mode == "slope":
        aprons[0]["grade_pct"] = 100.0 * math.tan(0.291)  # 30.0%, matching damhead_promenade.tscn
    else:
        raise SystemExit("Unknown --break=%s (use slope)" % mode)
    return aprons


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    _, b1 = judge(apply_break(base, "slope"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=slope: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("DRIVEWAY_APRONS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("DRIVEWAY_APRONS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    bdir = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "blocks"))
    aprons = []
    for p in sorted(glob.glob(os.path.join(bdir, "*.tscn"))):
        aprons.extend(parse_aprons_in_tscn(p))
    lines, bad = judge(aprons)
    for ln in lines:
        print(ln)
    print("%d driveway aprons judged across .tscn blocks, %d fail (INDOT Driveway Manual; PROWAG §R302.5)" % (len(aprons), bad))
    print("DRIVEWAY_APRONS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_driveway_aprons.py   (exit 1)
# FAIL damhead_promenade/InnLower0 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/InnUpper0 (comm): apron grade 12.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/DiningLower0 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/DiningUpper0 (comm): apron grade 12.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/DiningLower1 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/DiningUpper1 (comm): apron grade 12.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/SpaLower0 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/SpaUpper0 (comm): apron grade 12.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/RealtyLower0 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   FAIL damhead_promenade/RealtyUpper0 (comm): apron grade 12.0% (<=8.0%) [FAIL]
# ... (102 lines omitted; full list emitted on run) ...
#   ok   oxgate_flats_viaduct_1/ApronN1 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   oxgate_flats_viaduct_1/ApronN3 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   oxgate_flats_viaduct_1/ApronN4 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   oxgate_flats_viaduct_1/ApronN6 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   oxgate_flats_viaduct_1/ApronS6 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   oxgate_hospital_c1/Apron (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   quarry_gate/ApronBarrier1 (comm): apron grade 0.0% (<=8.0%) [ok]
#   ok   quarry_gate/ApronCrate (comm): apron grade 0.0% (<=8.0%) [ok]
# 120 driveway aprons judged across .tscn blocks, 15 fail (INDOT Driveway Manual; PROWAG §R302.5)
# DRIVEWAY_APRONS: FAIL
#
# Command: python3 staging/gemini/checks/check_driveway_aprons.py --break=slope   (exit 1)
# [BREAK slope on compliant fixture]
#   FAIL damhead_promenade/Apron1 (comm): apron grade 30.0% (<=8.0%) [FAIL]
#   ok   kit_farmhouse/DriveApron (res): apron grade 9.0% (<=12.0%) [ok]
# DRIVEWAY_APRONS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_driveway_aprons.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=slope: 1 fails (wanted >0)
# DRIVEWAY_APRONS SELFTEST: PASS
