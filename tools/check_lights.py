"""Check every lit junction in a temporary Godot project.

Python mirrors the grid, block streets, road runs and way joins from
city_shape.gd and ways.gd. Godot runs the game's light selection, phase
and colour code, with the helpers from square.gd and ways.gd. The check
uses the incoming roads, whole round and dot limit of main.gd's _road_lines.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "mods/base"
ROW = 1 << 20


def streets(block):
    name = block.split(":")[-1]
    path = BASE / "blocks" / name
    scene = path.with_suffix(".tscn")
    if scene.exists():
        more = re.search(r"^more = (.*)$", scene.read_text(encoding="utf8"), re.M)
        return not more or not re.search(r'"roads"\s*:\s*false\b', more[1])
    data = path.with_suffix(".json")
    if data.exists():
        return json.loads(data.read_text(encoding="utf8")).get("roads", True)
    raise ValueError("no block file for " + block)


def grid_points(grid):
    x, z = grid.get("origin", (0, 0))
    for j, row in enumerate(grid.get("rows", [])):
        for i, value in enumerate(row):
            yield (x + i, z + j), value


def graph(path):
    data = json.loads(path.read_text(encoding="utf8"))
    legend = data.get("legend", {})
    cells = {k: legend[v] for k, v in grid_points(data.get("grid", {})) if v in legend}
    cells.update((tuple(c["at"]), c["block"]) for c in data.get("cells", []))
    wants = {name: streets(name) for name in set(cells.values())}
    edges = {}

    def add(a, b, name="street", kind="", one_way=False):
        key = tuple(sorted((a, b)))
        if kind == "way" and key in edges and edges[key][3] == "way":
            return
        if kind or key not in edges:
            edges[key] = [a, b, name, kind, one_way and key not in edges]

    for (x, z), name in cells.items():
        if wants[name]:
            for a, b in [((x, z), (x, z + 1)), ((x + 1, z), (x + 1, z + 1)),
                         ((x, z), (x + 1, z)), ((x, z + 1), (x + 1, z + 1))]:
                add(a, b)
    for kind in ("roads", "main_roads"):
        for entry in data.get(kind, []):
            run = entry["run"] if isinstance(entry, dict) else entry
            for (x, z), (u, v) in zip(run, run[1:]):
                if x != u and z != v:
                    continue
                while (x, z) != (u, v):
                    nxt = (x + (u > x) - (u < x), z + (v > z) - (v < z))
                    add((x, z), nxt, kind, "main" if kind == "main_roads" else "")
                    x, z = nxt

    size = data.get("cell_size", 100)
    heights = dict(grid_points(data.get("heights", {})))
    seabed = data.get("seabed", data.get("water_level", 0))
    places = []
    buckets = {}

    def key_at(point):
        x, z = point[:2]
        i, j = math.floor(x / size + 1), math.floor(z / size + 1)
        if math.hypot(x - (i - .5) * size, z - (j - .5) * size) <= 1:
            if len(point) < 3 or abs(point[2] - heights.get((i, j), seabed)) <= .05:
                return i, j
        bx, bz = math.floor(x), math.floor(z)
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for index in buckets.get((bx + dx, bz + dz), []):
                    if math.dist(places[index], (x, z)) <= 1:
                        return index, ROW
        index = len(places)
        places.append((x, z))
        buckets.setdefault((bx, bz), []).append(index)
        return index, ROW

    runs = {}
    for way in data.get("ways", []):
        name = way.get("name", f"way {len(runs)}")
        keys = [key_at(p) for p in way["run"]]
        runs[name] = keys
        if way.get("closed") and len(keys) > 2:
            keys.append(keys[0])
        for a, b in zip(keys, keys[1:]):
            if a != b:
                add(a, b, name, "way", way.get("one_way", False))
    for way in data.get("ways", []):
        for join in way.get("joins", []):
            first = join["end"] == "first"
            mine = runs[way["name"]][0 if first else -1]
            other = runs[join["way"]][join["place"]]
            a, b = (other, mine) if first else (mine, other)
            add(a, b, way["name"], "join", True)
    return [path.stem, size, data.get("traffic_lights"), places, list(edges.values())]


def function(source, name):
    return re.search(r"^func " + name + r"\(.*(?:\n\t.*)*", source, re.M)[0]


def script(broken, listing):
    def read(name):
        return (ROOT / "core" / (name + ".gd")).read_text(encoding="utf8")

    city, shape, square, ways = map(read, ("city", "city_shape", "square", "ways"))
    selection = shape[shape.index("\tsignals.clear()"):shape.index("\tsignal_posts.clear()")]
    if not broken and "func _set_signal_phases(" in city:
        selection += "\t_set_signal_phases()\n"
    parts = ["extends SceneTree", """
class Ways:
	var city
	var edges := {}
	var joined := {}
	var joins := {}
	var into := {}
	var place := {}
""", "\t" + re.search(r"^const ROW .*", ways, re.M)[0],
             "\t" + function(ways, "flat").replace("\n", "\n\t"),
             """
var roads := {}
var _ranks := {}
var signals := {}
var signal_ways := {}
var _signal_phases := {}
var ways := Ways.new()
var cell_size: float
var map := {}
var signal_step := 0
var signal_third := true

func corner_pos(n: Vector2i) -> Vector3:
	var flat := corner_flat(n)
	return Vector3(flat.x, 0, flat.y)
""", re.search(r"^const SIGNAL_ROUND .*", city, re.M)[0],
             "func select_lights() -> void:\n" + selection,
             function(shape, "six_arm_corners"), function(city, "light_for")]
    for name in ("arms", "is_way", "_road_key", "road_rank", "corner_flat"):
        parts.append(function(square, name))
    if not broken and "func _set_signal_phases(" in city:
        parts.append(function(city, "_set_signal_phases"))
    parts.append(OLD_PHASE if broken else function(city, "signal_phase"))
    parts.append(CHECK.replace("LISTING", str(listing).lower()))
    return "\n\n".join(parts)


OLD_PHASE = """func signal_phase(a: Vector2i, b: Vector2i) -> int:
	var north_south := a.x == b.x
	if signal_ways.has(b):
		if is_way(a, b):
			if signal_third:
				return 0
			var d := corner_flat(b) - corner_flat(a)
			north_south = absf(d.y) >= absf(d.x)
		return 1 if north_south else 2
	return 0 if north_south != signals[b] else 1"""


CHECK = """
func _initialize() -> void:
	var faults := 0
	var count := 0
	var names := {}
	for data in JSON.parse_string(FileAccess.get_file_as_string("res://roads.json")):
		roads.clear()
		_ranks.clear()
		ways = Ways.new()
		ways.city = self
		names.clear()
		cell_size = data[1]
		map = {"traffic_lights": data[2]}
		for i in data[3].size():
			ways.place[Vector2i(i, Ways.ROW)] = Vector3(data[3][i][0], 0, data[3][i][1])
		for edge in data[4]:
			var a := Vector2i(edge[0][0], edge[0][1])
			var b := Vector2i(edge[1][0], edge[1][1])
			var key := _road_key(a, b)
			names[key] = edge[2]
			for n in [a, b]:
				if not roads.has(n):
					roads[n] = []
			roads[a].append(b)
			if not edge[4]:
				roads[b].append(a)
			elif edge[3] == "way":
				if not ways.into.has(b):
					ways.into[b] = []
				ways.into[b].append(a)
			if edge[3] != "":
				_ranks[key] = {"rank": 1}
			if edge[3] == "way":
				ways.edges[key] = true
			elif edge[3] == "join":
				ways.joins[key] = true
				ways.joined[a] = true
				ways.joined[b] = true
		select_lights()
		count += signals.size()
		print(data[0], " lights=", signals.size(), " three_phase=", signal_ways.size())
		for j: Vector2i in signals:
			var place := "%s %s key %s" % [data[0], corner_flat(j), j]
			var incoming: Array = roads[j].filter(func(n): return roads[n].has(j)) + ways.into.get(j, [])
			var labels := []
			var directions := []
			var went := {}
			var clashes := {}
			var order := []
			for n: Vector2i in incoming:
				var label := "%s %s" % [names[_road_key(n, j)], corner_flat(n)]
				labels.append(label)
				directions.append((corner_flat(j) - corner_flat(n)).normalized())
				order.append("%s=%d" % [label, signal_phase(n, j)])
			if LISTING:
				print("ORDER ", place, " ", 3 if signal_ways.has(j) else 2, " phases ", ", ".join(order))
			for step in SIGNAL_ROUND:
				var going := []
				for p in incoming.size():
					if light_for(incoming[p], j, step) in ["green", "amber"]:
						went[p] = true
						going.append(p)
				for p in going:
					for q in going:
						if p < q and absf(directions[p].dot(directions[q])) < 0.9:
							clashes[Vector2i(p, q)] = true
			for pair in clashes:
				print("CLASH ", place, " ", labels[pair.x], " with ", labels[pair.y])
				faults += 1
			for p in incoming.size():
				if not went.has(p):
					print("NEVER ", place, " ", labels[p])
					faults += 1
	print("LIGHTS: %s lights=%d faults=%d" % ["PASS" if faults == 0 and count else "FAIL", count, faults])
	quit(0 if faults == 0 and count else 1)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maps", nargs="*", type=Path, default=[BASE / "maps/region.json", BASE / "maps/city.json"])
    parser.add_argument("--break", dest="broken", choices=["keys"])
    parser.add_argument("--list", action="store_true", help="print each junction's phases")
    parser.add_argument("--godot", default="godot", help="the Godot program to run the check with")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder)
        (project / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Lights"\n')
        (project / "check.gd").write_text(script(args.broken, args.list), encoding="utf8")
        (project / "roads.json").write_text(json.dumps([graph(path) for path in args.maps]), encoding="utf8")
        env = dict(os.environ, HOME=folder, TMPDIR=folder, TEMP=folder, TMP=folder,
                   XDG_DATA_HOME=folder, XDG_CONFIG_HOME=folder, XDG_CACHE_HOME=folder)
        run = subprocess.run([args.godot, "--headless", "--audio-driver", "Dummy", "--path", folder,
                              "--script", "res://check.gd"], env=env, timeout=60,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(run.stdout, end="")
        # The headless check needs no network or system certificates.
        errors = re.sub(r'ERROR: Condition "ret != noErr".*\n +at: get_system_ca_certificates .*', "", run.stdout)
        if run.returncode or "ERROR" in errors or "LIGHTS: PASS" not in run.stdout:
            if "LIGHTS: FAIL" not in run.stdout:
                print("LIGHTS: FAIL Godot did not finish the check cleanly")
            return 1
        return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(f"LIGHTS: FAIL {error}")
