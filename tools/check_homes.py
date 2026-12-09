"""Checks the player homes on a map (the PC's item 65): the map's "homes", written by
tools/make_region.py (HOME_PLOTS, HOUSEBOAT) and stood by core/home.gd.

    python tools/check_homes.py [--map=mods/base/maps/region.json]
    python tools/check_homes.py --selftest      (each verdict on made maps: passes when it should, fails when it should)
    python tools/check_homes.py --only=H7       (only the family house's walk: the sweep's homes_walk)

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
  H6 the map's spawn is in the garden of the home by the start (SPAWN_HOME; the PC's item 314): beside
     its path (SPAWN_SIDE, item 336: so a body joining is not in the way up it), in front of its door, far enough out that a player joining (put up to 2 m from the
     spawn at random, core/main.gd) is clear of its walls and its porch, and "spawn_yaw" faces away
     from the door, to the street. `--break=spawn` puts the spawn back where it was before (FAIL).
  H7 a home whose scene has rooms (the family house, base:house; the PC's item 316) is walked, from
     its scene alone (tools/home_walk.py): every room reached from the front door on two floors by
     a body 0.9 m wide (a carried one, a ragdoll), the stairs 40 degrees or less with 2.1 m clear
     over them, six beds each in a bedroom of its own with a window, the home's bed and wake point in
     the main bedroom, two bathrooms, the garage's two car berths inside it and its roller door in its
     front with the drive reached, and the map's spawn clear and walked to the door.
     `--break=doorway` shuts a bedroom's doorway, `--break=bed` takes a bed away (FAIL).

Ends with HOMES: PASS or HOMES: FAIL (n of m). Exit code 0 on PASS, 1 on FAIL.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_town  # noqa: E402  (half_width, LOOKS)
import home_walk  # noqa: E402  (H7)

ROOT = os.path.join(HERE, "..")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
PLOT = "base:home_plot"
PLOTS = {"base:home_plot": "home_plot.json", "base:house_plot": "house_plot.json"}      # the blocks a land home may stand on
WAY_GAP = 5.0
METRO_GAP = 60.0
RIVER_IN = 8.0
# A land home's ground in its own space (x, z; +Z its front): the cottage's walls (7 by 8 m), its
# drive (mods/base/homes/cottage.tscn "Drive", 7.5 m east, a car's length) and its door's way out.
GROUND = (-3.8, -4.3, 9.5, 6.5)
# The family house's (item 316): its walls, the garage, its porch and the door's way out (art/lib/house_plan.py GROUND).
sys.path.insert(0, os.path.join(HERE, "..", "art", "lib"))
import house_plan  # noqa: E402
GROUNDS = {"base:house": house_plan.GROUND}
SPAWN_HOME = "cottage_spawn"
SPAWN_FRONT = (8.0, 16.0)        # how far in front of the home's middle (its +Z), in metres: the porch's posts are at 5.15, a join puts a body up to 2 m off
SPAWN_SIDE = (3.3, 9.0)          # how far beside the path's middle line (the door's x), in metres: clear of the path (0.8 m) by a join's scatter and a body, so a body joining never stands in the way of one walking up the path to the door (item 336: Vera's homelife FAIL on Windows 181), and still in front of the house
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


def ground_points(h, step=1.0, edge=False):
    """Points over a home's ground (every 1 m round its edge and across it), in the world."""
    x0, z0, x1, z1 = GROUNDS.get(h.get("home"), GROUND) if "vehicle" not in h else (-1.5, -7, 4, 7)
    pts = []
    n = 1.0 / step                                   # (H2 asks every half metre: at 1 m the house's ground stepped over a 0.7 m hedge, item 316)
    for i in range(int(n * (x1 - x0)) + 2):
        for j in range(int(n * (z1 - z0)) + 2):
            pts.append((min(x0 + i * step, x1), min(z0 + j * step, z1)))
    if edge:                                          # (H4, H5: a way or a line outside comes nearest at the edge; item 316's bigger house made the whole ground slow)
        pts = [p for p in pts if p[0] in (x0, x1) or p[1] in (z0, z1)]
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
    for bid, fname in PLOTS.items():
        if os.path.exists(os.path.join(bd, fname)):
            blocks[bid] = json.load(open(os.path.join(bd, fname), encoding="utf-8"))
    scenes = {}                     # home id -> its scene's text (H6's door, H7's walk)
    for hid in homes:
        f = os.path.join(hd, hid.split(":")[1] + ".tscn")
        if os.path.exists(f):
            scenes[hid] = open(f, encoding="utf-8").read()
    return homes, carriers, blocks, scenes


def check(m, looks, defs):
    homes_installed, carriers, blocks, scenes = defs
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
        if c is None or c.get("block") not in blocks:
            bad.append("%s: square %s holds %s" % (h.get("id"), list(k), c.get("block") if c else "no set block"))
            continue
        mid = (k[0] * cell, k[1] * cell)
        pts = ground_points(h, 0.5)
        for b in blocks[c["block"]].get("buildings", []):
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
        pts = ground_points(h, 0.5, edge=True)
        cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        reach = max(math.hypot(p[0] - cx, p[1] - cz) for p in pts)
        for w in m.get("ways", []):
            xs, zs = [q[0] for q in w["run"]], [q[1] for q in w["run"]]
            if math.hypot(max(min(xs) - cx, 0, cx - max(xs)), max(min(zs) - cz, 0, cz - max(zs))) > reach + check_town.half_width(w, looks) + WAY_GAP:
                continue                                  # (far off: its gap is surely wide enough; the check took 30 s round the selftest's maps)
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
            pts = ground_points(h, 0.5, edge=True)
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
        door = home_walk.parts(home_walk.parse(scenes.get(h.get("home"), ""))).get("door") or (0.0, 0.0, 0.0)
        lx -= door[0]                                         # the path runs from the door (the house's is 0.55 m west of its middle)
        if not SPAWN_SIDE[0] <= abs(lx) <= SPAWN_SIDE[1] or not SPAWN_FRONT[0] <= lz <= SPAWN_FRONT[1]:
            bad.append("the spawn is at (%.1f, %.1f) from %s's door, not %.1f to %.0f m beside its path, %.0f to %.0f m in front" % (lx, lz, SPAWN_HOME, SPAWN_SIDE[0], SPAWN_SIDE[1], SPAWN_FRONT[0], SPAWN_FRONT[1]))
        elif lz - JOIN_SCATTER < GROUNDS.get(h.get("home"), GROUND)[3]:
            bad.append("a player joining may stand %.1f m in front, in the door's way out" % (lz - JOIN_SCATTER))
        face = (float(m.get("spawn_yaw", 0.0)) - yaw) % 360.0
        if abs(face - 180.0) > 45.0:
            bad.append("spawn_yaw %.0f faces the house, not the street" % float(m.get("spawn_yaw", 0.0)))
    v.append(("H6 the spawn is in %s's garden, beside its path, in front of its door, facing the street%s" % (SPAWN_HOME, ": %s" % bad if bad else ""), not bad))

    # H7
    walked = False
    for hid in sorted(set(h.get("home") for h in homes if "vehicle" not in h)):
        text = scenes.get(hid, "")
        if 'parent="Rooms"' not in text:
            if text:                     # (item 336: a home of one room, the cottage, has its front door's 1 m clear too)
                bad = home_walk.door_blocks(home_walk.parts(home_walk.parse(text)))
                v.append(("H7 %s: its front door has %.1f m clear of solids on both sides%s" % (hid, home_walk.DOOR_CLEAR, ": %s" % bad if bad else ""), not bad))
            continue
        walked = True
        spawn_local = None
        sh = next((h for h in homes if h.get("id") == SPAWN_HOME and h.get("home") == hid), None)
        if sh is not None and isinstance(sp, list) and len(sp) >= 3:
            yaw = float(sh.get("yaw", 0.0))
            dx, dz = sp[0] - sh["at"][0], sp[2] - sh["at"][1]
            c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            spawn_local = (dx * c - dz * s_, 0.0, dx * s_ + dz * c)
        for what, ok in home_walk.verdicts(text, spawn_local):
            v.append(("H7 %s: %s" % (hid, what), ok))
    if not walked:
        v.append(("H7 no home on the map has rooms to walk (the family house, base:house)", False))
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

    # H7, on the house's scene made wrong
    def walked(change, what):
        d2 = (defs[0], defs[1], defs[2], dict(defs[3]))
        d2[3]["base:house"] = change(d2[3]["base:house"])
        v = check(m, looks, d2)
        bad = [w for w, ok in v if w.startswith("H7") and not ok]
        ok = any(what in w for w in bad)
        print("  selftest %s: H7 fails when %s" % ("ok  " if ok else "FAIL", change.__doc__))
        return 0 if ok else 1

    wrong += walked(shut_doorway, "every room")
    wrong += walked(no_bed, "beds")
    wrong += walked(berth_out, "garage")
    wrong += walked(steep, "stairs")
    wrong += walked(chair_in_door, "every doorway")
    wrong += walked(landing_blocked, "landing")
    print("HOMES SELFTEST: %s" % ("PASS" if wrong == 0 else "FAIL (%d)" % wrong))
    return wrong


def shut_doorway(text):
    """a bedroom's doorway is shut (a box in Bedroom1's doorway)"""
    return text + ('\n[sub_resource type="BoxShape3D" id="broke"]\nsize = Vector3(0.3, 2, 1.3)\n\n'
                   '[node name="Broke" type="CollisionShape3D" parent="Solids"]\n'
                   'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -2, 4.5, 4.2)\nshape = SubResource("broke")\n')


def chair_in_door(text):
    """a chair stands 0.6 m inside the front door, in its swing (item 336)"""
    return text + ('\n[sub_resource type="BoxShape3D" id="broke"]\nsize = Vector3(0.6, 0.9, 0.6)\n\n'
                   '[node name="Chair" type="CollisionShape3D" parent="Solids"]\n'
                   'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -0.5, 0.65, 5.2)\nshape = SubResource("broke")\n')


def landing_blocked(text):
    """a chest stands on the landing at the stairs' foot (item 336)"""
    return text + ('\n[sub_resource type="BoxShape3D" id="broke"]\nsize = Vector3(0.6, 0.9, 0.5)\n\n'
                   '[node name="Chest2" type="CollisionShape3D" parent="Solids"]\n'
                   'transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, -1.4, 0.65, -4.7)\nshape = SubResource("broke")\n')


def no_bed(text):
    """a bed is taken away"""
    assert '[node name="Bed6"' in text
    return text.replace('[node name="Bed6"', '[node name="Crate6"')


def berth_out(text):
    """a car berth is outside the garage"""
    a = text.index('[node name="Berth_garage"')
    i = text.index("transform = ", a)
    j = text.index("\n", i)
    return text[:i] + "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 13.4, 0.1, 9)" + text[j:]


def steep(text):
    """the stairs are steeper than 40 degrees (turned to 50)"""
    a = text.index('[node name="Stairs"')
    i = text.index("transform = ", a)
    j = text.index("\n", i)
    c, s_ = math.cos(math.radians(50)), math.sin(math.radians(50))
    return text[:i] + "transform = Transform3D(1, 0, 0, 0, %.4f, %.4f, 0, %.4f, %.4f, 0.85, 1.8, 2)" % (c, -s_, s_, c) + text[j:]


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
    if "--break=doorway" in sys.argv:
        defs[3]["base:house"] = shut_doorway(defs[3]["base:house"])
    if "--break=bed" in sys.argv:
        defs[3]["base:house"] = no_bed(defs[3]["base:house"])
    if "--selftest" in sys.argv:
        sys.exit(1 if selftest(m, looks, defs) else 0)
    v = check(m, looks, defs)
    for a in sys.argv[1:]:
        if a.startswith("--only="):           # one verdict's lines (the sweep's homes_walk: --only=H7)
            v = [x for x in v if x[0].startswith(a.split("=", 1)[1] + " ")]
    sys.exit(1 if report(v, os.path.relpath(path, ROOT)) else 0)


if __name__ == "__main__":
    main()
