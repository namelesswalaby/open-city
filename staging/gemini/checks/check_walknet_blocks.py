"""Item 542 / 602 / 636 (audit C3): pedestrian walking-network continuity for placed public blocks.

Standards cited:
  - US Access Board PROWAG (36 CFR Part 1190) Section R302.1: continuous pedestrian access route
    connecting public destinations to the surrounding pedestrian circulation network.
  - Engine contract (core/blocks/block.gd): blocks setting "pavement_ring": false are excluded
    from the automatic square perimeter pavement loop and must declare a Path3D named "pavement"
    (in .tscn) or non-empty paths.pavement (in .json) if they are public destinations (commercial,
    civic, transit, or town blocks). Natural/rural/water/airfield-runway blocks are exempt.

Run:
  python3 staging/gemini/checks/check_walknet_blocks.py [region.json]
  python3 staging/gemini/checks/check_walknet_blocks.py --break=strip
  python3 staging/gemini/checks/check_walknet_blocks.py --selftest
"""
import copy
import glob
import json
import os
import re
import sys

EXEMPT_PREFIXES = (
    "air_belt", "airfield", "apron", "crags", "dam_bank", "dam_outfall", "dam_wall",
    "farm", "field", "fields", "forest", "grass", "hill", "lake", "meadow", "pasture",
    "pit", "quarry", "reservoir", "river", "shore", "water", "woods", "empty", "bare",
    "marsh", "scrub", "slope", "cliff", "beach",
)


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isfile(os.path.join(d, "mods", "base", "maps", "region.json")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def placed_block_ids(region):
    """Collect every block short name placed in grid or cells of region.json."""
    legend = region.get("legend", {})
    counts = {}
    grid = region.get("grid", [])
    rows = grid.get("rows", []) if isinstance(grid, dict) else grid
    for row in rows:
        for ch in row:
            bid = legend.get(ch)
            if isinstance(bid, str) and bid:
                short = bid.split(":", 1)[-1]
                counts[short] = counts.get(short, 0) + 1
    cells = region.get("cells", [])
    items = cells.values() if isinstance(cells, dict) else cells
    for v in items:
        bid = v.get("block") if isinstance(v, dict) else v
        if isinstance(bid, str) and bid:
            short = bid.split(":", 1)[-1]
            counts[short] = counts.get(short, 0) + 1
    return counts


def parse_block_file(path):
    """Return dict {ring_off: bool, has_pave_path: bool, kind: str} for a .json or .tscn block."""
    if path.endswith(".json"):
        data = json.load(open(path, encoding="utf-8"))
        ring_off = data.get("pavement_ring") is False
        pave = (data.get("paths") or {}).get("pavement")
        has_path = bool(pave and len(pave) > 0)
        return {"ring_off": ring_off, "has_pave_path": has_path, "kind": "json"}
    txt = open(path, encoding="utf-8").read()
    ring_off = bool(re.search(r'"pavement_ring"\s*:\s*false', txt))
    has_path = bool(
        re.search(r'type="Path3D"', txt)
        and re.search(r'name="[^"]*pave', txt, re.I)
    ) or bool(re.search(r'"pavement"\s*:\s*\[', txt))
    return {"ring_off": ring_off, "has_pave_path": has_path, "kind": "tscn"}


def is_exempt(short):
    low = short.lower()
    return any(low == p or low.startswith(p + "_") for p in EXEMPT_PREFIXES)


def load_block_defs(blocks_dir):
    defs = {}
    for ext in ("*.json", "*.tscn"):
        for p in sorted(glob.glob(os.path.join(blocks_dir, ext))):
            short = os.path.splitext(os.path.basename(p))[0]
            defs[short] = parse_block_file(p)
    return defs


def judge(placed_counts, block_defs):
    lines = []
    bad = 0
    for short in sorted(placed_counts):
        if is_exempt(short):
            continue
        info = block_defs.get(short)
        if not info or not info["ring_off"]:
            continue
        n = placed_counts[short]
        if info["has_pave_path"]:
            lines.append("  ok   %s (%s, %d placed): pavement_ring=false with paths.pavement [PROWAG §R302.1]" % (short, info["kind"], n))
        else:
            bad += 1
            lines.append("  FAIL %s (%s, %d placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]" % (short, info["kind"], n))
    return lines, bad


def clean_fixture():
    placed = {"walabys_store": 1, "oxgate_strip": 1}
    defs = {
        "walabys_store": {"ring_off": True, "has_pave_path": True, "kind": "tscn"},
        "oxgate_strip": {"ring_off": True, "has_pave_path": True, "kind": "tscn"},
    }
    return placed, defs


def apply_break(placed, defs, mode):
    defs = copy.deepcopy(defs)
    if mode == "strip":
        defs["oxgate_strip"]["has_pave_path"] = False
    else:
        raise SystemExit("Unknown --break=%s (use strip)" % mode)
    return placed, defs


def selftest():
    base = clean_fixture()
    _, b0 = judge(*base)
    _, b1 = judge(*apply_break(*base, "strip"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=strip: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("WALKNET_BLOCKS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), None)
    if brk:
        placed, defs = apply_break(*clean_fixture(), brk)
        lines, bad = judge(placed, defs)
        print("[BREAK %s on compliant fixture]" % brk)
        for ln in lines:
            print(ln)
        print("WALKNET_BLOCKS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    reg_path = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "maps", "region.json"))
    region = json.load(open(reg_path, encoding="utf-8"))
    placed = placed_block_ids(region)
    defs = load_block_defs(os.path.join(root, "mods", "base", "blocks"))
    lines, bad = judge(placed, defs)
    for ln in lines:
        print(ln)
    print("%d ring-off public blocks judged, %d fail (PROWAG 36 CFR §R302.1)" % (len(lines), bad))
    print("WALKNET_BLOCKS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_walknet_blocks.py   (exit 1)
# FAIL branches_e1 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_e2 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_e3 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_e4 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_north (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_ramp_flank (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_south (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_w1 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_w1_flank (tscn, 29 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL branches_w2 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
# ... (123 lines omitted; full list emitted on run) ...
#   FAIL wendwater_i1 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_i2 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_i3 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_i4 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_j1 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_j2 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_j3 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   FAIL wendwater_j4 (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
# 141 ring-off public blocks judged, 141 fail (PROWAG 36 CFR §R302.1)
# WALKNET_BLOCKS: FAIL
#
# Command: python3 staging/gemini/checks/check_walknet_blocks.py --break=strip   (exit 1)
# [BREAK strip on compliant fixture]
#   FAIL oxgate_strip (tscn, 1 placed): pavement_ring=false and no paths.pavement loop [PROWAG §R302.1]
#   ok   walabys_store (tscn, 1 placed): pavement_ring=false with paths.pavement [PROWAG §R302.1]
# WALKNET_BLOCKS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_walknet_blocks.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=strip: 1 fails (wanted >0)
# WALKNET_BLOCKS SELFTEST: PASS
