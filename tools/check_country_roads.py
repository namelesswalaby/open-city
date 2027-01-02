"""Check the written NAM-193 mill roads. Optionally compare with the full draft
and the previous map via --draft and --before. Faults are in memory only."""
import argparse
import heapq
import json
import math
from pathlib import Path

from country_curves import Ground, _off

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    "haul_road": "Haul Road", "south_mill_road": "South Mill Road",
    "north_field_3150": "North field 3150", "north_field_4750": "North field 4750",
    "north_field_6350": "North field 6350", "south_field_2750": "South field 2750",
    "south_field_5150": "South field 5150",
}
# Independent control points, including the two tangent points of each bend.
CONTROL = {
    "haul_road": [[1850, 7950], [1874.748175, 7950], [1924.375234, 7943.404348],
                  [2750, 7720], [3150, 7611.764706], [4750, 7178.823529],
                  [5150, 7070.588235], [6350, 6745.882353], [6932.20736, 6588.343891],
                  [7039.563496, 6511.973539], [7150, 6350]],
    "south_mill_road": [[7150, 5650], [7150, 6350]],
    "north_field_3150": [[3150, 7550], [3150, 7611.764706]],
    "north_field_4750": [[4750, 7150], [4750, 7178.823529]],
    "north_field_6350": [[6350, 6650], [6350, 6745.882353]],
    "south_field_2750": [[2750, 7720], [2750, 9550]],
    "south_field_5150": [[4750, 9550], [4940, 9550], [5150, 9340], [5150, 9300], [5150, 7070.588235]],
}
REMOVED = [(6350, 1550, 6350), (7950, 1874.749, 4750), (9550, 4940, 9550)]
START = (7150, 6350)
TARGET = (581.7, 7950)


def read(path):
    return json.loads(Path(path).read_text())


def pairs(run):
    return zip(run, run[1:])


def reference():
    lines = {k: v[:] for k, v in CONTROL.items()}
    for name, i, x, z, r in (("haul_road", 1, 1874.748175, 7760, 190),
                             ("haul_road", 8, 6882.580301, 6404.939543, 190),
                             ("south_field_5150", 1, 4940, 9340, 210)):
        a, b = CONTROL[name][i:i+2]
        start, stop = (math.atan2(p[1]-z, p[0]-x) for p in (a, b))
        points = [start + (stop-start)*j/20 for j in range(1, 20)]
        lines[name][i+1:i+1] = [[x+r*math.cos(t), z+r*math.sin(t)] for t in points]
    return lines


def cross(a, b, c, d):
    x, z = b[0] - a[0], b[1] - a[1]
    u, v = d[0] - c[0], d[1] - c[1]
    det = x * v - z * u
    if not det:
        return
    dx, dz = c[0] - a[0], c[1] - a[1]
    t, s = (dx * v - dz * u) / det, (dx * z - dz * x) / det
    if 0 <= t <= 1 and 0 <= s <= 1:
        return t, s


def height(p, ground):
    return p[2] if len(p) > 2 else ground.land(p)


def rail_check(m, ground, errors):
    rail = next(l for l in m["lines"] if l["name"] == "quarry_line")
    decks = {n for kind, a, b in rail["lie"] if kind == "deck" for n in range(a, b)}
    for w in m["ways"]:
        for a, b in pairs(w["run"]):
            if max(a[0], b[0]) < 4500 or min(a[1], b[1]) > 5400 or max(a[1], b[1]) < 2500:
                continue
            for n, (c, d) in enumerate(pairs(rail["run"])):
                hit = cross(a, b, c, d)
                if hit is None:
                    continue
                t, s = hit
                gap = c[2] + s * (d[2] - c[2]) - ((1-t)*height(a, ground) + t*height(b, ground))
                print("rail", w["name"], round(a[0]+t*(b[0]-a[0])), round(a[1]+t*(b[1]-a[1])), "%.2f m" % gap)
                if n not in decks or gap < 5:
                    errors.append("rail clearance " + w["name"])


def routes(ways):
    graph = {}
    for w in ways:
        for a, b in pairs(w["run"]):
            p, q = tuple(a[:2]), tuple(b[:2])
            length = math.dist(p, q)
            graph.setdefault(p, []).append((q, length))
            if not w.get("one_way"):
                graph.setdefault(q, []).append((p, length))
    queue = [(0, START)]
    distances = {}
    while queue:
        dist, p = heapq.heappop(queue)
        if p in distances:
            continue
        distances[p] = dist
        for q, length in graph.get(p, []):
            if q not in distances:
                heapq.heappush(queue, (dist + length, q))
    return distances


def spoil(m, ways, fault):
    road = ways.get("haul_road")
    if not road:
        return
    if fault == "missing":
        del ways["haul_road"]
    elif fault == "line":
        road["run"][30][1] += 3
    elif fault == "removed":
        m["ways"].append({"name": "old", "run": [[1850, 7950], [4750, 7950]]})
    elif fault == "radius":
        road["run"][3][1] -= 0.15
    elif fault == "joint":
        del road["run"][2:5]
        road["survey"] = [n if n < 2 else n-3 for n in road["survey"] if n < 2 or n >= 5]
    elif fault == "grade":
        road["run"][30].append(10)
    elif fault == "rail":
        next(l for l in m["lines"] if l["name"] == "quarry_line")["run"][370][2] = 0
    elif fault == "access":
        ways["south_field_2750"]["survey"].remove(0)


def check(m, draft, before, fault):
    errors = []
    ways = {w["name"]: w for w in m["ways"]}
    spoil(m, ways, fault)
    ground = Ground(m)
    refs = reference()
    if draft:
        lines = {r["name"]: r["run"] for r in draft["roads"] if r["corner"] == "se"}
        refs = {k: lines[v] for k, v in NAMES.items()}
        refs["south_field_5150"] = lines["South field end"] + refs["south_field_5150"][-2::-1]
    for name, points in refs.items():
        if name.startswith("north_field"):
            refs[name] = [[points[0][0], 4750]] + points
    worst, steep, sharp, tight = 0, 0, 0, math.inf
    for name, ref in refs.items():
        if name not in ways:
            errors.append("missing " + name)
            continue
        w = ways[name]
        if name == "haul_road":
            if (w.get("speed"), w.get("lane_width"), w.get("shoulder")) != (20, 4.25, 1.5):
                errors.append("width " + name)
        elif (w.get("speed"), w.get("lane_width"), w.get("shoulder", .3)) != (14, 3.5, .3):
            errors.append("width " + name)
        run = w["run"]
        surveyed = [run[i][:2] for i in w.get("survey", range(len(run)))]
        if any(min(math.dist(p, q) for q in surveyed) > 0.01 for p in CONTROL[name]
               if p[0] in (2750, 3150, 4750, 5150, 6350, 7150, 1850)):
            errors.append("access " + name)
        for source, target in ((run, ref), (ref, run)):
            for p in source:
                off = min(_off(p, a, b) for a, b in pairs(target))
                worst = max(worst, off)
                if off > 2:
                    errors.append("line " + name)
        for a, b in pairs(run):
            grade = abs(height(a, ground) - height(b, ground)) / math.dist(a[:2], b[:2])
            steep = max(steep, grade)
            if grade > .06:
                errors.append("grade " + name)
        for a, b, c in zip(run, run[1:], run[2:]):
            dx, dz = b[0]-a[0], b[1]-a[1]
            ex, ez = c[0]-b[0], c[1]-b[1]
            det = abs(dx*ez - dz*ex)
            turn = math.degrees(math.atan2(det, dx*ex + dz*ez))
            sharp = max(sharp, turn)
            if turn > 3:
                errors.append("joint " + name)
            if det > 1e-4:
                radius = math.hypot(dx, dz)*math.hypot(ex, ez)*math.dist(a[:2], c[:2])/(2*det)
                tight = min(tight, radius)
                if radius < 180:
                    errors.append("radius " + name)
    for name in ("row_4_2", "row_4_2_east", "row_5_2", "row_5_2_east", "east_field_approach"):
        w = ways.get(name, {})
        if (w.get("speed"), w.get("lane_width"), w.get("shoulder")) != (20, 4.25, 1.5):
            errors.append("width " + name)
    for w in m["ways"]:
        for a, b in pairs(w["run"]):
            for z, lo, hi in REMOVED:
                if a[1] == b[1] == z and max(lo, min(a[0], b[0])) < min(hi, max(a[0], b[0])):
                    errors.append("removed " + w["name"])
    rail_check(m, ground, errors)
    distances = routes(m["ways"])
    print("trip %.1f m, offset %.3f m, grade %.2f%%, joint %.2f°, radius %.2f m" %
          (distances.get(TARGET, math.inf), worst, steep*100, sharp, tight))
    if TARGET not in distances:
        errors.append("access to motorway")
    for name in NAMES:
        if name in ways and any(tuple(p[:2]) not in distances for p in ways[name]["run"]):
            errors.append("access " + name)
    # A crossing at a sample that is not a place cannot carry traffic.
    joins = {}
    for w in ways.values():
        for i in w.get("survey", range(len(w["run"]))):
            joins.setdefault(tuple(w["run"][i][:2]), set()).add(w["name"])
    for name in NAMES:
        if name in ways:
            for p in (ways[name]["run"][0], ways[name]["run"][-1]):
                if len(joins.get(tuple(p[:2]), ())) < 2:
                    errors.append("access " + name)
    for p, expected in (
        ((5150, 7950), {"south_field_5150", "row_5_2_east"}),
        ((7150, 6350), {"haul_road", "south_mill_road", "row_4_2_east"}),
        ((7150, 5650), {"quarry_town_street_ns", "south_mill_road"}),
        ((1850, 7950), {"haul_road", "row_5_2"}),
        ((2750, 9550), {"row_6_2", "south_field_2750"}),
        ((9550, 7750), {"row_5_2_east", "east_field_approach"}),
    ):
        if not expected <= joins.get(p, set()):
            errors.append("access %s" % (p,))
    for name in ("row_4_2", "row_5_2", "row_4_2_east", "row_5_2_east", "east_field_approach"):
        if name in ways:
            for a, b in pairs(ways[name]["run"]):
                if abs(height(a, ground)-height(b, ground)) > .06 * math.dist(a[:2], b[:2]):
                    errors.append("grade " + name)
    if before:
        if m["lines"] != before["lines"]:
            errors.append("rail changed")
        if any(m[k] != before[k] for k in ("cells", "grid", "homes", "roads", "main_roads", "earthworks")):
            errors.append("building changed")
        for w in before["ways"]:
            if w["name"] not in ("row_4_2", "row_5_2", "row_6_2", "col_2_2", "col_3_2",
                                 "col_4_3", "col_5_2", "col_6_2_south") and ways.get(w["name"]) != w:
                errors.append("access " + w["name"])
    return sorted(set(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("map", nargs="?", default=ROOT / "mods/base/maps/region.json")
    parser.add_argument("--draft")
    parser.add_argument("--before")
    parser.add_argument("--break", dest="fault", choices=["missing", "line", "removed", "radius", "joint", "grade", "rail", "access"])
    args = parser.parse_args()
    errors = check(read(args.map), read(args.draft) if args.draft else None,
                   read(args.before) if args.before else None, args.fault)
    print("COUNTRY_ROADS: " + ("FAIL " + ", ".join(errors) if errors else "PASS"))
    raise SystemExit(bool(errors))
