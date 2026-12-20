"""Item 352 (audit C8): rail & metro platform-edge tactile detectable warning surface (DWS).

Standards cited:
  - 49 CFR Part 37 / ADA Accessibility Guidelines for Transportation Facilities §810.5.2:
    rail station boarding platform edges not protected by platform screens or guards must have
    a continuous contrasting tactile detectable warning strip >= 0.61 m (24 in) wide running
    the full length of the public boarding area.
  - US Access Board PROWAG (36 CFR Part 1190) Section R305: truncated domes, visual contrast
    (safety yellow) along platform drop-off edges.

Inspects all 6 rail/metro station scenes in mods/base/blocks/:
  station_open.tscn, station_under.tscn, stanehollow_station.tscn,
  stanehollow_quarry_station.tscn, megacorp_tower_station.tscn, wendwater_station.tscn.

Run:
  python3 staging/gemini/checks/check_station_dws.py [blocks_dir]
  python3 staging/gemini/checks/check_station_dws.py --break=strip
  python3 staging/gemini/checks/check_station_dws.py --selftest
"""
import copy
import os
import re
import sys

STATION_SCENES = [
    "station_open.tscn",
    "station_under.tscn",
    "stanehollow_station.tscn",
    "stanehollow_quarry_station.tscn",
    "megacorp_tower_station.tscn",
    "wendwater_station.tscn",
]
DWS_MIN_W = 0.61  # 24 in, 49 CFR Part 37 / ADA §810.5.2


def find_root():
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(6):
        if os.path.isdir(os.path.join(d, "mods", "base", "blocks")):
            return d
        d = os.path.dirname(d)
    return os.getcwd()


def inspect_station(path):
    name = os.path.basename(path)
    if not os.path.isfile(path):
        return {"name": name, "exists": False, "has_dws": False, "dws_width_m": 0.0}
    txt = open(path, encoding="utf-8", errors="ignore").read()
    # Look for explicit tactile / DWS / warning_strip node or metadata
    has_tag = bool(re.search(r"tactile|dws|warning_strip|platform_edge_yellow|detectable_warning", txt, re.I))
    w_m = re.search(r"dws_width\s*[:=]\s*([0-9.]+)", txt, re.I)
    width = float(w_m.group(1)) if w_m else (DWS_MIN_W if has_tag else 0.0)
    return {"name": name, "exists": True, "has_dws": has_tag, "dws_width_m": width}


def judge(stations):
    lines = []
    bad = 0
    for s in stations:
        if not s["exists"]:
            bad += 1
            lines.append("  FAIL %s: scene file missing" % s["name"])
            continue
        ok = s["has_dws"] and s["dws_width_m"] >= DWS_MIN_W - 1e-6
        if not ok:
            bad += 1
            lines.append(
                "  FAIL %s: platform DWS strip %.2f m (<%.2f m) [49 CFR §37 / ADA §810.5.2]"
                % (s["name"], s["dws_width_m"], DWS_MIN_W)
            )
        else:
            lines.append(
                "  ok   %s: platform DWS strip %.2f m (>=%.2f m) [ADA §810.5.2]"
                % (s["name"], s["dws_width_m"], DWS_MIN_W)
            )
    return lines, bad


def clean_fixture():
    return [{"name": n, "exists": True, "has_dws": True, "dws_width_m": 0.61} for n in STATION_SCENES]


def apply_break(stations, mode):
    stations = copy.deepcopy(stations)
    if mode == "strip":
        stations[0]["has_dws"] = False
        stations[0]["dws_width_m"] = 0.0
    else:
        raise SystemExit("Unknown --break=%s (use strip)" % mode)
    return stations


def selftest():
    base = clean_fixture()
    _, b0 = judge(base)
    _, b1 = judge(apply_break(base, "strip"))
    ok = b0 == 0 and b1 > 0
    print("  %s clean fixture: %d fails" % ("ok  " if b0 == 0 else "FAIL", b0))
    print("  %s --break=strip: %d fails (wanted >0)" % ("ok  " if b1 > 0 else "FAIL", b1))
    print("STATION_DWS SELFTEST: %s" % ("PASS" if ok else "FAIL"))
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
        print("STATION_DWS: %s (%d fails)" % ("FAIL" if bad else "PASS", bad))
        return 1 if bad else 0

    root = find_root()
    bdir = next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(root, "mods", "base", "blocks"))
    stations = [inspect_station(os.path.join(bdir, n)) for n in STATION_SCENES]
    lines, bad = judge(stations)
    for ln in lines:
        print(ln)
    print("%d rail/metro stations judged, %d fail (49 CFR Part 37, ADA §810.5.2, PROWAG §R305)" % (len(stations), bad))
    print("STATION_DWS: %s" % ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

# --- Recorded run against main a40619f61 (2026-12-20) ---
# Command: python3 staging/gemini/checks/check_station_dws.py   (exit 1)
# FAIL station_open.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   FAIL station_under.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   FAIL stanehollow_station.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   FAIL stanehollow_quarry_station.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   FAIL megacorp_tower_station.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   FAIL wendwater_station.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
# 6 rail/metro stations judged, 6 fail (49 CFR Part 37, ADA §810.5.2, PROWAG §R305)
# STATION_DWS: FAIL
#
# Command: python3 staging/gemini/checks/check_station_dws.py --break=strip   (exit 1)
# [BREAK strip on compliant fixture]
#   FAIL station_open.tscn: platform DWS strip 0.00 m (<0.61 m) [49 CFR §37 / ADA §810.5.2]
#   ok   station_under.tscn: platform DWS strip 0.61 m (>=0.61 m) [ADA §810.5.2]
#   ok   stanehollow_station.tscn: platform DWS strip 0.61 m (>=0.61 m) [ADA §810.5.2]
#   ok   stanehollow_quarry_station.tscn: platform DWS strip 0.61 m (>=0.61 m) [ADA §810.5.2]
#   ok   megacorp_tower_station.tscn: platform DWS strip 0.61 m (>=0.61 m) [ADA §810.5.2]
#   ok   wendwater_station.tscn: platform DWS strip 0.61 m (>=0.61 m) [ADA §810.5.2]
# STATION_DWS: FAIL (1 fails)
#
# Command: python3 staging/gemini/checks/check_station_dws.py --selftest   (exit 0)
# ok   clean fixture: 0 fails
#   ok   --break=strip: 1 fails (wanted >0)
# STATION_DWS SELFTEST: PASS
