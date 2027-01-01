"""Checks the Circle as downtown's park (the PC's item 285; walaby, 2026-12-08: "put a fountain in the
middle and turn it into a park, then put shops all around and make the circle one way traffic with
parking on both sides"). Reads what tools/make_region.py and tools/make_green_blocks.py wrote:

  C1  the circle way is one-way, two lanes, with a parking lane each side ("parking"), and bays on
      both sides, the park side and the shop side ("bays");
  C2  no bay reaches into the circle's driving lanes or past its kerb (each corner of each bay,
      measured from the way's middle line), and no bay lies on another way's carriageway;
  C3  no two bays on one side overlap;
  C4  no path crosses a tree, in both park quarters (a trunk TREE_CLEAR m or more from every path's
      paint), and no bench stands on a path or a tree;
  C5  the fountain stands on the circle's middle, its rim clear of every tree, and no tree stands in
      a shop front's footprint.

  C6  the mitred edges stay within 5 cm of their circles and turn at most 3 degrees.
  C7  the park walk and kerb follow every chord, including the mouths and the closing joint.

    python tools/check_circle.py [--break=gaps|--break=round|--break=bays|--break=trees|--break=fronts|--break=reach]

--break shows that each check can fail: "gaps" restores the cuts opposite the avenues (C7),
"bays" moves every bay 1.5 m towards the lanes (C2 must fail),
"trees" plants a tree in the middle of the avenue's path (C4), "fronts" one in a shop front (C5),
"reach" judges the paths against the ground's usual paint reach of 39 m (C4: the fountain's square and
the paths' ends lie past it, and were not drawn until the park's blocks set "paint_reach").
Ends with CIRCLE: PASS or CIRCLE: FAIL.
"""
import json
import math
import os
import re
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REGION = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
LANE = 3.5                      # core/ways.gd LANE
BAY_LONG = 6.0                  # tools/make_region.py BAY_LONG
BAY_CLEAR = 4.0                 # tools/make_region.py BAY_CLEAR
TREE_CLEAR = 1.5                # a trunk this far from a path's paint, at least
BENCH_CLEAR = 0.3
FRONT_SIZE = (36.3, 14.8)       # art/data/city_fronts_36_*.json
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")

faults = []


def say(ok, text):
    print("CIRCLE: %s %s" % ("ok  " if ok else "FAIL", text))
    if not ok:
        faults.append(text)


def seg_dist(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz or 1.0)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def line_dist(p, run, closed=False):
    pts = run + ([run[0]] if closed else [])
    return min(seg_dist(p, pts[n], pts[n + 1]) for n in range(len(pts) - 1))


region = json.load(open(REGION, encoding="utf-8"))
ways = region["ways"]
circle = [w for w in ways if w["name"] == "circle"][0]
run = [tuple(p[:2]) for p in circle["run"]]
bays = circle.get("bays", [])
park_n = sum(1 for b in bays if b[3] == "park")
shop_n = sum(1 for b in bays if b[3] == "shop")
say(circle.get("one_way") and circle.get("lanes") == 2 and circle.get("closed"), "the circle is one-way, closed, two lanes")
say(circle.get("parking", 0) >= 2.0, "a parking lane %.1f m wide each side" % circle.get("parking", 0))
say(park_n >= 10 and shop_n >= 10,     # (a bay never spans a bend of the 19-place run, so 11 a side fit between the eight joining ways)
 "bays on both sides: %d on the park side, %d on the shop side" % (park_n, shop_n))

half_lanes = circle["lanes"] * circle.get("lane_width", LANE) / 2 + circle.get("median", 0.0) / 2
half_width = half_lanes + circle.get("parking", 0.0)
mid = (-250, -450)


def roundness(points):
    # Same bisector and width correction as Ways.mitre. Check the closest point
    # on each chord as well as both ends, including the closing joint.
    pts = [complex(x - mid[0], z - mid[1]) for x, z in points]
    directions = [(b - a) / abs(b - a) for a, b in zip(pts, pts[1:] + pts[:1])]
    normals = [1j * (u + v) / (1 + (u.conjugate() * v).real)
               for u, v in zip(directions[-1:] + directions[:-1], directions)]
    look = json.load(open(os.path.join(ROOT, "mods/base/ways/ways_look.json")))["avenue"]
    kerb = look["kerb"]
    paved = half_width + look["shoulder"]
    offsets = {0, paved, paved + kerb["width"], paved + kerb["width"] + kerb["pavement"]}
    for paint in look["paint"]:
        if paint["at"] == "centre":
            continue
        width = paint["width"]
        at = {"lanes": 0, "outer": half_width - width / 2,
              "parking": half_lanes + width / 2, "bays": (half_lanes + half_width) / 2}[paint["at"]]
        offsets.update((at - width / 2, at + width / 2))
    worst_turn = worst_error = 0
    for offset in offsets | {-o for o in offsets}:
        edge = [p + offset * n for p, n in zip(pts, normals)]
        for i, a in enumerate(edge):
            b = edge[(i + 1) % len(edge)]
            turn = abs(math.degrees(math.atan2(((b - a) / (a - edge[i - 1])).imag,
                                               ((b - a) / (a - edge[i - 1])).real)))
            worst_turn = max(worst_turn, turn)
            for dist in (abs(a), seg_dist((0, 0), (a.real, a.imag), (b.real, b.imag))):
                worst_error = max(worst_error, abs(dist - (62 + offset)))
    say(worst_turn <= 3 and worst_error <= 0.05,
        "roundness: %d chords, worst turn %.3f degrees, worst error %.3f cm" %
        (len(points), worst_turn, worst_error * 100))


roundness([run[i] for i in circle.get("survey", range(len(run)))] if BREAK == "round" else run)
worst_in, worst_out, on_other = 99.0, -99.0, []
others = [w for w in ways if w is not circle and w.get("kind") != "rail"]
for b in bays:
    x, z, head = b[0], b[1], math.radians(b[2])
    u = (math.sin(head), math.cos(head))                 # along the bay
    n = (u[1], -u[0])
    if BREAK == "bays":
        towards = 1.0 if math.hypot(x - mid[0], z - mid[1]) < math.hypot(*(p - q for p, q in zip(run[0], mid))) else -1.0
        r = math.hypot(x - mid[0], z - mid[1])
        x, z = mid[0] + (x - mid[0]) * (r + towards * 1.5) / r, mid[1] + (z - mid[1]) * (r + towards * 1.5) / r
    corners = [(x + u[0] * s * BAY_LONG / 2 + n[0] * t * circle["parking"] / 2, z + u[1] * s * BAY_LONG / 2 + n[1] * t * circle["parking"] / 2)
               for s in (-1, 1) for t in (-1, 1)]
    ds = [line_dist(c, run, True) for c in corners]
    worst_in, worst_out = min(worst_in, min(ds)), max(worst_out, max(ds))
    for w in others:
        wr = [tuple(p[:2]) for p in w["run"]]
        if min(abs(c[0] - wr[0][0]) + abs(c[1] - wr[0][1]) for c in corners) > 400 and min(abs(x - p[0]) + abs(z - p[1]) for p in wr) > 400:
            continue
        carriage = w.get("lanes", 2) * w.get("lane_width", LANE) / 2 + w.get("median", 0.0) / 2 + w.get("parking", 0.0)
        hit = min(line_dist(c, wr, bool(w.get("closed"))) for c in corners)
        if hit < carriage:
            on_other.append("%s %.1f m from its middle (its carriageway %.1f)" % (w["name"], hit, carriage))
say(worst_in >= half_lanes - 0.02, "no bay reaches into the driving lanes: the nearest bay corner %.2f m from the middle line, the lanes end %.2f m out" % (worst_in, half_lanes))
say(worst_out <= half_width + 0.02, "no bay reaches past the kerb: the furthest corner %.2f m out, the road ends %.2f m out" % (worst_out, half_width))
say(not on_other, "no bay on another way's carriageway%s" % (": " + "; ".join(on_other[:4]) if on_other else ""))
close = [(a, b) for i, a in enumerate(bays) for b in bays[i + 1:] if a[3] == b[3] and math.hypot(a[0] - b[0], a[1] - b[1]) < BAY_LONG - 0.05]
say(not close, "no two bays on one side overlap%s" % (": %d pairs, first at (%.1f, %.1f)" % (len(close), close[0][0][0], close[0][0][1]) if close else ""))


def more_of(name):
    text = open(os.path.join(BLOCKS, name + ".tscn"), encoding="utf-8").read()
    more = json.loads(re.search(r"^more = (\{.*\})$", text, re.M).group(1))
    fronts = []
    for m in re.finditer(r'\[node name="(Front\d+)" parent="Buildings"[^\n]*\]\ntransform = Transform3D\(([^)]*)\)', text):
        v = [float(t) for t in m.group(2).split(",")]
        fronts.append((m.group(1), (v[9], v[11]), (v[2], v[8])))      # its place and its front (basis z: rows' third column)
    return more, fronts, text


def check_mouths():
    # The arms' first surveyed places are fixed. Measure from the actual
    # scene transforms in all four turns, including the arcade's end posts.
    corners = []
    for turn in range(4):
        name = "circle_monument" if turn == 0 else "circle_green"
        for _, at, d in more_of(name)[1]:
            front = complex(*d)
            for side in (-1, 1):
                for depth in (0, FRONT_SIZE[1]):
                    point = complex(*at) - complex(50, 50) - front * (depth + 1j * side * FRONT_SIZE[0] / 2)
                    p = complex(*mid) + point * 1j ** turn
                    corners.append((p.real, p.imag))
    mouths = {"axis_east": (-188, -450), "axis_north": (-255.1, -511.8),
              "axis_west": (-311.6, -457.4), "axis_south": (-254.1, -388.1),
              "avenue_north_east": (-201.1, -488.1), "avenue_south_east": (-201.1, -411.9),
              "avenue_north_west": (-293, -494.7), "avenue_south_west": (-290.7, -403.2)}
    gaps = {}
    bay_clearance = math.inf
    for w in others:
        if w["name"] not in mouths:
            continue
        path = [tuple(p[:2]) for p in w["run"]]
        say(path[0] == mouths[w["name"]] and path[0] in run and "crossing" in w,
            "%s: fixed mouth and crossing" % w["name"])
        width = w["lanes"] * LANE / 2 + 3.8
        gaps[w["name"]] = min(line_dist(p, path) for p in corners) - width
        # Measure along the shorter park-side arc, including the bay's ends.
        mouth = complex(*path[0]) - complex(*mid)
        for bay in bays:
            delta = (complex(*bay[:2]) - complex(*mid)) / mouth
            angle = abs(math.atan2(delta.imag, delta.real))
            arc = angle * (62 - half_lanes - circle["parking"] / 2)
            bay_clearance = min(bay_clearance, arc - BAY_LONG / 2 - width)
    say(bay_clearance >= BAY_CLEAR, "bays clear all mouths on both sides by %.2f m" % bay_clearance)
    say(len(gaps) == 8 and min(gaps.values()) >= 1.2,
        "shop clearance by approach (m): " + ", ".join("%s %.3f" % item for item in gaps.items()))


check_mouths()
if BREAK in ("", "gaps"):
    # Use the game's actual cuts, including its treatment of the ends of the joining roads.
    command = [os.environ.get("OC_GODOT", "godot"), "--headless", "--audio-driver", "Dummy",
               "--path", ".", "--script", "tools/check_circle.gd",
               "--", "--bake=off"]
    if BREAK == "gaps":
        command.append("--break=gaps")
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=25)
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if result.returncode or "CIRCLE: ok park walk" not in result.stdout:
        faults.append("park walk and kerb")

for name in ("circle_green", "circle_monument"):
    more, fronts, text = more_of(name)
    park = more.get("park", {})
    paths = park.get("paths", [])
    trees = [((t["area"][0] + t["area"][2]) / 2, (t["area"][1] + t["area"][3]) / 2) for t in more.get("scatter", []) if t.get("kind") == "tree"]
    if BREAK == "trees":
        trees.append((30.0, 30.0))                  # on the avenue's path
    if BREAK == "fronts" and fronts:
        trees.append((fronts[0][1][0] - fronts[0][2][0] * 7.0, fronts[0][1][1] - fronts[0][2][1] * 7.0))
    say(len(paths) >= 4 and len(trees) >= 8 and len(park.get("benches", [])) >= 4,
        "%s: %d path pieces, %d trees, %d benches" % (name, len(paths), len(trees), len(park.get("benches", []))))

    def on_path(p, clear):
        for r in paths:
            x, z = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            angle = math.radians(r[4] if len(r) == 5 else 0)
            u = (p[0] - x) * math.cos(angle) + (p[1] - z) * math.sin(angle)
            v = (p[1] - z) * math.cos(angle) - (p[0] - x) * math.sin(angle)
            if abs(u) <= (r[2] - r[0]) / 2 + clear and abs(v) <= (r[3] - r[1]) / 2 + clear:
                return True
        return False

    crossed = [t for t in trees if on_path(t, TREE_CLEAR)]
    say(not crossed, "%s: no path crosses a tree%s" % (name, ": a tree at (%.1f, %.1f)" % crossed[0] if crossed else ""))
    benched = [b for b in park.get("benches", []) if on_path(b, BENCH_CLEAR) or any(math.hypot(b[0] - t[0], b[1] - t[1]) < 1.5 for t in trees)]
    say(not benched, "%s: no bench on a path or a tree%s" % (name, ": one at (%.1f, %.1f)" % tuple(benched[0][:2]) if benched else ""))
    paint = more.get("paint", [])
    say(len(paint) >= len(paths) and len(paint) <= 40, "%s: the paths are the block's paint (%d rectangles; the ground draws 40)" % (name, len(paint)))
    # The ground draws a block's paint only inside its "paint_reach" (core/square.gd lot_half, 39 m
    # unless set): past it the pavement ring wins, and the fountain's square, at the block's corner, vanished.
    reach = float(more.get("paint_reach", 39.0))
    if BREAK == "reach":
        reach = 39.0
    def extends_past(q):
        a = math.radians(q.get("angle", 0))
        c, s = abs(math.cos(a)), abs(math.sin(a))
        x, z = q["size"][0] / 2, q["size"][2] / 2
        return max(abs(q["pos"][0]) + x * c + z * s, abs(q["pos"][2]) + x * s + z * c) > reach + 0.01

    beyond = [q for q in paint if extends_past(q)]
    say(not beyond, "%s: every path is drawn: none past the block's paint reach (%.0f m)%s" % (name, reach, ": %d past it" % len(beyond) if beyond else ""))
    f = park.get("fountain", [0, 0, 0, 0])
    say(abs(f[0] - 50) < 0.01 and abs(f[1] - 50) < 0.01 and f[3] >= 0.4 and f[3] <= 0.55,
        "%s: the fountain's middle on the circle's middle, its rim %.2f m high (a seat)" % (name, f[3]))
    near = [t for t in trees if math.hypot(t[0] - f[0], t[1] - f[1]) < f[2] + 4.0]
    say(not near, "%s: no tree within 4 m of the fountain's rim" % name)
    say(len(fronts) == 2, "%s: two shop fronts face the circle" % name)
    for node, at, d in fronts:
        r = math.hypot(at[0] - 50, at[1] - 50)
        towards = ((50 - at[0]) / r, (50 - at[1]) / r)
        say(d[0] * towards[0] + d[1] * towards[1] > 0.99, "%s: %s's front (its shops) faces the circle's middle" % (name, node))
        side = (d[1], -d[0])
        inside = [t for t in trees if abs((t[0] - at[0]) * side[0] + (t[1] - at[1]) * side[1]) < FRONT_SIZE[0] / 2 + 1.0
                  and -1.0 < -((t[0] - at[0]) * d[0] + (t[1] - at[1]) * d[1]) < FRONT_SIZE[1] + 1.0]
        say(not inside, "%s: no tree in %s's footprint%s" % (name, node, ": one at (%.1f, %.1f)" % inside[0] if inside else ""))
    if name == "circle_monument":
        say('instance=ExtResource("fountain")' in text and "CPUParticles3D" in text and "ParticleProcessMaterial" not in text and 'id="water_mat"' in text and text.count('mesh = SubResource("water') == 3,
            "%s: the fountain's stone, its three waters and its jets (particles) are in the scene" % name)

print("CIRCLE: %s%s" % ("PASS" if not faults else "FAIL", "" if not faults else " (%d: %s)" % (len(faults), faults[0])))
sys.exit(0 if not faults else 1)
