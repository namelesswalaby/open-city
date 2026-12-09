"""Checks the player homes on a map (the PC's item 65): the map's "homes", written by
tools/make_region.py (HOME_PLOTS, HOUSEBOAT) and stood by core/home.gd.

    python tools/check_homes.py [--map=mods/base/maps/region.json]
    python tools/check_homes.py --selftest      (each verdict on made maps: passes when it should, fails when it should)

  H1 every place has a written id, given once, and names a home that is installed
     (mods/base/homes/<name>.json), or a vehicle whose file carries one.
  H2 a home on the land stands on a square whose block is made for it (the map's "cells" give it
     base:home_plot) and that block's buildings keep out of the home's ground: its walls, its drive
     and its door's way out.
  H3 a home afloat lies on a river's water: its hull and its mooring (the motorboat's berth, 4 m to
     its side) at least 8 m in from the river's edge, so the water there is the river's full depth
     (tools/homes_map.gd measures the depth in the game).
  H4 none is within 5 m of a way's strip (core/ways.gd: lanes, median, shoulder, kerb and
     pavement; tools/check_town.py half_width).
  H5 none is within 60 m of the metro's line or on a square of one of its stations (its mouths).
  H6 the map's spawn is in the garden of the home by the start (SPAWN_HOME; the PC's item 314): on
     its path, in front of its door, far enough out that a player joining (put up to 2 m from the
     spawn at random, core/main.gd) is clear of its walls and its porch, and "spawn_yaw" faces away
     from the door, to the street. `--break=spawn` puts the spawn back where it was before (FAIL).

Ends with HOMES: PASS or HOMES: FAIL (n of 6). Exit code 0 on PASS, 1 on FAIL.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_town  # noqa: E402  (half_width, LOOKS)

ROOT = os.path.join(HERE, "..")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
PLOT = "base:home_plot"
WAY_GAP = 5.0
METRO_GAP = 60.0
RIVER_IN = 8.0
# A land home's ground in its own space (x, z; +Z its front): the cottage's walls (7 by 8 m), its
# drive (mods/base/homes/cottage.tscn "Drive", 7.5 m east, a car's length) and its door's way out.
GROUND = (-3.8, -4.3, 9.5, 6.5)
SPAWN_HOME = "cottage_spawn"
SPAWN_FRONT = (8.0, 16.0)        # how far in front of the home's middle (its +Z), in metres: the porch's posts are at 5.15, a join puts a body up to 2 m off
SPAWN_PATH = 1.0                 # how far off the path's middle line (x 0 in the home's space)
JOIN_SCATTER = 2.0
HULL = [(0, -7), (0, 7), (-1.5, 0), (1.5, 0), (4, 0), (4, -3), (4, 3)]    # the houseboat and its mooring


def seg_d(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dz * dz
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def run_d(p, run):
    return min(seg_d(p, run[i], run[i + 1]) for i in range(len(run) - 1))


def turn(local, yaw, at):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x, z = local
    return (at[0] + x * c + z * s, at[1] - x * s + z * c)       # Godot's turn about +Y


def ground_points(h):
    """Points over a home's ground (every 1 m round its edge and across it), in the world."""
    x0, z0, x1, z1 = GROUND if "vehicle" not in h else (-1.5, -7, 4, 7)
    pts = []
    for i in range(int(x1 - x0) + 1):
        for j in range(int(z1 - z0) + 1):
            pts.append((min(x0 + i, x1), min(z0 + j, z1)))
    if "vehicle" in h:
        pts = HULL
    return [turn(p, float(h.get("yaw", 0.0)), h["at"]) for p in pts]


def load_defs(root):
    homes, carriers = set(), {}
    hd = os.path.join(root, "mods", "base", "homes")
    for f in os.listdir(hd):
        if f.endswith(".json"):
            homes.add("base:" + f[:-5])
    vd = os.path.join(root, "mods", "base", "vehicles")
    for f in os.listdir(vd):
        if f.endswith(".json"):
            d = json.load(open(os.path.join(vd, f), encoding="utf-8"))
            if d.get("home"):
                carriers["base:" + f[:-5]] = d["home"]
    blocks = {}
    bd = os.path.join(root, "mods", "base", "blocks")
    if os.path.exists(os.path.join(bd, "home_plot.json")):
        blocks[PLOT] = json.load(open(os.path.join(bd, "home_plot.json"), encoding="utf-8"))
    return homes, carriers, blocks


def check(m, looks, defs):
    homes_installed, carriers, blocks = defs
    homes = m.get("homes", [])
    cell = float(m.get("cell_size", 100))
    cells = {tuple(c.get("at", [0, 0])): c for c in m.get("cells", [])}
    v = []

    # H1
    bad, seen = [], set()
    for h in homes:
        hid = str(h.get("id", ""))
        what = h.get("home") or carriers.get(h.get("vehicle", ""), "")
        if hid == "" or hid in seen or what not in homes_installed or not isinstance(h.get("at"), list):
            bad.append(hid or "?")
        seen.add(hid)
    v.append(("H1 %d places, each with its own id and an installed home%s" % (len(homes), ": not %s" % bad if bad else ""),
              not bad and len(homes) > 0))

    # H2
    bad = []
    for h in [h for h in homes if "vehicle" not in h]:
        k = (int(math.floor(h["at"][0] / cell + 0.5)), int(math.floor(h["at"][1] / cell + 0.5)))
        c = cells.get(k)
        if c is None or c.get("block") != PLOT or PLOT not in blocks:
            bad.append("%s: square %s holds %s" % (h.get("id"), list(k), c.get("block") if c else "no set block"))
            continue
        mid = (k[0] * cell, k[1] * cell)
        pts = ground_points(h)
        for b in blocks[PLOT].get("buildings", []):
            bx, bz, sx, sz = b["pos"][0] + mid[0], b["pos"][2] + mid[1], b["size"][0] / 2, b["size"][2] / 2
            if any(abs(p[0] - bx) <= sx and abs(p[1] - bz) <= sz for p in pts):
                bad.append("%s: the plot's %s stands in its ground" % (h.get("id"), b.get("id")))
    v.append(("H2 every home on the land stands on a home plot, clear of its buildings%s" % (": %s" % bad if bad else ""), not bad))

    # H3
    bad = []
    for h in [h for h in homes if "vehicle" in h]:
        worst = min(max(r["width"] / 2.0 - run_d(p, r["run"]) for r in m.get("rivers", [])) for p in ground_points(h))
        if worst < RIVER_IN:
            bad.append("%s: %.1f m in from the river's edge" % (h.get("id"), worst))
    v.append(("H3 every home afloat is %.0f m or more in from a river's edge%s" % (RIVER_IN, ": %s" % bad if bad else ""),
              not bad and any("vehicle" in h for h in homes)))

    # H4
    bad = []
    for h in homes:
        pts = ground_points(h)
        for w in m.get("ways", []):
            gap = min(run_d(p, w["run"]) for p in pts) - check_town.half_width(w, looks)
            if gap < WAY_GAP:
                bad.append("%s: %.1f m from %s" % (h.get("id"), gap, w.get("name")))
    v.append(("H4 every home is %.0f m or more from every way's strip%s" % (WAY_GAP, ": %s" % bad if bad else ""), not bad))

    # H5
    bad = []
    for line in m.get("lines", []):
        run = line["run"]
        mouths = set()
        for st in line.get("stations", []):
            p = run[int(st["at"])]
            mouths.add((int(math.floor(p[0] / cell + 0.5)), int(math.floor(p[1] / cell + 0.5))))
        for h in homes:
            pts = ground_points(h)
            gap = min(run_d(p, run) for p in pts)
            k = (int(math.floor(h["at"][0] / cell + 0.5)), int(math.floor(h["at"][1] / cell + 0.5)))
            if gap < METRO_GAP or k in mouths:
                bad.append("%s: %.0f m from %s%s" % (h.get("id"), gap, line.get("name"), ", on a station's square" if k in mouths else ""))
    v.append(("H5 every home is %.0f m or more from the metro and off its stations' squares%s" % (METRO_GAP, ": %s" % bad if bad else ""), not bad))

    # H6
    bad = []
    h = next((h for h in homes if h.get("id") == SPAWN_HOME), None)
    sp = m.get("spawn")
    if h is None or not isinstance(sp, list) or len(sp) < 3:
        bad.append("no %s, or no spawn" % SPAWN_HOME)
    else:
        yaw = float(h.get("yaw", 0.0))
        dx, dz = sp[0] - h["at"][0], sp[2] - h["at"][1]
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        lx, lz = dx * c - dz * s_, dx * s_ + dz * c          # into the home's own space (turn()'s inverse)
        if abs(lx) > SPAWN_PATH or not SPAWN_FRONT[0] <= lz <= SPAWN_FRONT[1]:
            bad.append("the spawn is at (%.1f, %.1f) in %s's space, not on its path %.0f to %.0f m in front" % (lx, lz, SPAWN_HOME, SPAWN_FRONT[0], SPAWN_FRONT[1]))
        elif lz - JOIN_SCATTER < GROUND[3]:
            bad.append("a player joining may stand %.1f m in front, in the door's way out" % (lz - JOIN_SCATTER))
        face = (float(m.get("spawn_yaw", 0.0)) - yaw) % 360.0
        if abs(face - 180.0) > 45.0:
            bad.append("spawn_yaw %.0f faces the house, not the street" % float(m.get("spawn_yaw", 0.0)))
    v.append(("H6 the spawn is on the path of %s's garden, in front of its door, facing the street%s" % (SPAWN_HOME, ": %s" % bad if bad else ""), not bad))
    return v


def report(v, where):
    failed = 0
    for what, ok in v:
        print("  %s  %s" % ("ok  " if ok else "FAIL", what))
        failed += 0 if ok else 1
    print("HOMES: %s (%s)" % ("PASS" if failed == 0 else "FAIL (%d of %d)" % (failed, len(v)), where))
    return failed


def selftest(m, looks, defs):
    """Each verdict on the real map passes; on a map made wrong for it, it fails."""
    wrong = 0
    good = check(m, looks, defs)
    if not all(ok for _, ok in good):
        print("  selftest: the real map does not pass")
        wrong += 1
    land = next(i for i, h in enumerate(m["homes"]) if "vehicle" not in h)
    boat = next(i for i, h in enumerate(m["homes"]) if "vehicle" in h)
    w0 = m["ways"][0]["run"][len(m["ways"][0]["run"]) // 2]
    l0 = m["lines"][0]["run"][len(m["lines"][0]["run"]) // 3]

    def made(n, change):
        mm = copy.deepcopy(m)
        change(mm)
        v = check(mm, looks, defs)
        ok = not v[n][1]
        print("  selftest %s: %s" % ("ok  " if ok else "FAIL", "H%d fails when %s" % (n + 1, change.__doc__)))
        return 0 if ok else 1

    def unknown(mm):
        """a place names a home nobody has"""
        mm["homes"][land]["home"] = "base:castle"

    def twice(mm):
        """an id is given twice"""
        mm["homes"].append(copy.deepcopy(mm["homes"][land]))

    def no_plot(mm):
        """a cottage's square holds another block"""
        k = [int(math.floor(c / 100 + 0.5)) for c in mm["homes"][land]["at"]]
        for c in mm["cells"]:
            if c["at"] == k:
                c["block"] = "base:houses"

    def hedge(mm):
        """a cottage stands on its plot's hedge"""
        mm["homes"][land]["at"] = [mm["homes"][land]["at"][0] + 26.0, mm["homes"][land]["at"][1]]

    def ashore(mm):
        """the houseboat is moored on the bank"""
        h = mm["homes"][boat]
        h["at"] = list(turn((-26.0, 0.0), h["yaw"], h["at"]))

    def on_way(mm):
        """a cottage stands on a way"""
        mm["homes"][land]["at"] = [w0[0], w0[1]]

    def by_metro(mm):
        """a cottage stands by the metro"""
        mm["homes"][land]["at"] = [l0[0] + 30.0, l0[1]]

    def old_spawn(mm):
        """the spawn is where it was before item 314"""
        mm["spawn"] = [-200.0, 1.0, -559.0]

    def faces_in(mm):
        """the spawn faces the house"""
        mm["spawn_yaw"] = 0.0

    for n, ch in [(0, unknown), (0, twice), (1, no_plot), (1, hedge), (2, ashore), (3, on_way), (4, by_metro), (5, old_spawn), (5, faces_in)]:
        wrong += made(n, ch)
    print("HOMES SELFTEST: %s" % ("PASS" if wrong == 0 else "FAIL (%d)" % wrong))
    return wrong


def main():
    path = MAP
    for a in sys.argv[1:]:
        if a.startswith("--map="):
            path = a.split("=", 1)[1]
    m = json.load(open(path, encoding="utf-8"))
    looks = json.load(open(check_town.LOOKS, encoding="utf-8"))
    defs = load_defs(ROOT)
    if "--break=spawn" in sys.argv:
        m["spawn"] = [-200.0, 1.0, -559.0]
    if "--selftest" in sys.argv:
        sys.exit(1 if selftest(m, looks, defs) else 0)
    sys.exit(1 if report(check(m, looks, defs), os.path.relpath(path, ROOT)) else 0)


if __name__ == "__main__":
    main()
