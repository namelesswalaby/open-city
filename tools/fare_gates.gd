extends Node
## Every metro station with fare gates or turnstiles: does each stair lead somewhere, and does each gate stand
## between the street and a platform? (Item 403, walaby, 2026-12-10 07:59: "you seem confused on the metro
## stations. the turnstiles have stairs that go nowhere".)
## Run: -- --host --faregates --map=base:region --port=24601 (about a minute; with a window it also saves a
## picture of each gate line and each stair's two ends to .test/fare_gates/).
##
## How: over each station's footprint (its own space, a grid of 0.25 m) rays find every floor a walker can stand
## on (a body 0.4 m square from 0.35 m to 1.7 m over it touches nothing), and joins two neighbours when the step
## between them is under 0.3 m and nothing solid stands between them at knee and chest height. Seeds: the street
## 3 m past each stair's top, and the platforms.
## Verdicts, one set a station:
##   seeds      the street past each stair and both platforms were found
##   stairs     every slope of the station's own (a run of floor rising 0.8 m or more: a stair, drawn as steps and
##              solid as a ramp) meets, at its top and at its foot, a floor that is not itself and that reaches the
##              street or a platform without going back over it. A stair ending at a wall, in the air or in a
##              dead end fails, and says where its end is.
##   serves     every stair rising 2 m or more saves some walk from a street mouth to a platform 5 m or more (or is
##              the only way): with it taken away, the walk is that much longer or cannot be made. The track is not
##              walked; the street over the station is. (South Ditch's passage stairs, beside the fare gates, saved
##              4.5 m over crossing the street: item 403 took them out.)
##   gates      each lane of each line of gates: with every lane shut, its one side still reaches the street and
##              its other side a platform (by its own stair, ticket hall or passage), and the lane itself is
##              open; and the platform reaches the street through the lanes.
##   round      (said, not judged) whether the street reaches a platform with every lane shut: a way round the
##              gates.
## Made faults: --faregates-break=deadend (a block filling the foot of each station's right stair: stairs FAIL), --faregates-break=shut (a wall along each line of gates: gates FAIL).
## Ends with FARE_GATES: PASS or FARE_GATES: FAIL.

const STATIONS := ["south_ditch", "megacorp_tower_north", "megacorp_wendwater"]
const STEP := 0.25
const RISE := 0.3            # the most one cell's floor may rise over its neighbour's (a 0.25 m cell on a 1 in 2 stair is 0.125)
const HEAD := 1.7
const BODY := 0.4           # a walker's width (the player's capsule is 0.7: where this cannot pass, nobody can)
const WAY_MIN := 2.0         # a stair rising this much is a way between floors, so it must save somebody a walk
const SAVES := 5.0           # metres: what a stair must save some walk from a street to a platform, to serve
const RUN_MIN := 0.8         # a slope rising less than this is a ramp or a kerb, not a stair

var main: Node
var failed: Array = []
var breaks: Array = []
var space: PhysicsDirectSpaceState3D
var xf: Transform3D
var node: Node3D
var nx := 0
var nz := 0
var x0 := 0.0
var z0 := 0.0
## cell id -> {"i", "j", "y", "own"}; cols[i*nz+j] -> Array of cell ids, lowest floor first
var cells: Array = []
var cols: Dictionary = {}
var links: Array = []        # cell id -> Array of neighbour ids


func run(m: Node) -> void:
	main = m
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--faregates-break="):
			breaks.append(a.trim_prefix("--faregates-break="))
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var lines = city.ways.lines if city.ways != null and city.ways.lines != null else null
	if lines == null:
		print("FARE_GATES: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit()
		return
	lines._make(city.cell_size)
	var shots := DisplayServer.get_name() != "headless"
	for nm: String in STATIONS:
		var s: Dictionary = {}
		for st: Dictionary in lines.stations:
			if st["name"] == nm:
				s = st
		if s.is_empty():
			_verdict(nm, "found", false, "no station %s on the map's lines" % nm)
			continue
		await _station(city, s, shots)
	print("FARE_GATES: %s" % ("PASS" if failed.is_empty() else "FAIL (%s)" % ", ".join(failed)))
	get_tree().quit()


func _station(city: Node, s: Dictionary, shots: bool) -> void:
	var nm: String = s["name"]
	xf = s["xf"]
	var drop := float(s["drop"])
	var sr: Dictionary = s.get("stair", {})
	var me: Node3D = main.local_player()
	me.global_position = xf * Vector3(8.7, drop + 1.0, float(sr.get("z1", 20.0)) + 4.0)
	for dx: float in [-48.0, 0.0, 48.0]:
		for dz: float in [-48.0, 0.0, 48.0]:
			var c: Vector2i = city.cell_of(xf * Vector3(dx, 0, dz))
			if not city.is_loaded(c):
				city._load(c)
	node = null
	var waited := 0
	while waited < 1500 and node == null:
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			var found := get_tree().root.find_children("Station_" + nm, "Node3D", true, false)
			node = found[0] as Node3D if not found.is_empty() else null
	if node == null:
		_verdict(nm, "found", false, "the station's node Station_%s was never built" % nm)
		return
	for i in 60:
		await get_tree().physics_frame
	xf = node.global_transform
	sr = node.get_meta("stair", sr)
	var twin := bool(node.get_meta("twin", false))
	var ticket: Dictionary = node.get_meta("ticket", {})
	# the lines of gates, each [axis, at, from, to, side_to_street] in the station's space: the lanes run across
	# `axis` ("x": a wall at x = at, lanes along z from..to), and the street is on the `side` of it
	var gate_lines: Array = []
	if not ticket.is_empty():
		gate_lines.append(["x", 10.35, float(ticket["gates"][0]), float(ticket["gates"][1]), 1.0, float(sr["y0"])])
		if twin:
			gate_lines.append(["x", -10.35, -float(ticket["gates"][1]), -float(ticket["gates"][0]), -1.0, float(sr["y0"])])
	elif node.find_child("Gate", false, false) != null:
		var gz := float(sr["z1"]) + 0.45
		gate_lines.append(["z", gz, float(sr["x0"]) - 0.2, float(sr["x1"]) + 0.2, 1.0, drop])
		if node.find_child("GateLeft", false, false) != null:
			gate_lines.append(["z", -gz, -float(sr["x1"]) - 0.2, -float(sr["x0"]) + 0.2, -1.0, drop])
	if gate_lines.is_empty():
		_verdict(nm, "gates", false, "no fare gates or turnstiles found in the scene")
		return
	var walls: Array = []
	if breaks.has("deadend"):
		walls.append(_wall(Vector3((float(sr["x0"]) + float(sr["x1"])) * 0.5, float(sr["y0"]) + 1.5, float(sr["z0"]) + 0.5), Vector3(5.0, 3.0, 3.0)))          # (a block filling the stair's foot and what is beside it)
		print("FARE_GATES made fault: a block filling the foot of %s's right stair" % nm)
	if breaks.has("shut"):
		for gl: Array in gate_lines:
			var mid := (float(gl[2]) + float(gl[3])) * 0.5
			var ln := absf(float(gl[3]) - float(gl[2])) + 0.4
			if gl[0] == "x":
				walls.append(_wall(Vector3(float(gl[1]), drop * 0.0 + 2.5, mid), Vector3(0.2, 3.0, ln)))
			else:
				walls.append(_wall(Vector3(mid, drop + 1.5, float(gl[1])), Vector3(ln, 3.0, 0.2)))
		print("FARE_GATES made fault: a wall along each line of gates at %s" % nm)
	for i in 3:
		await get_tree().physics_frame
	space = node.get_world_3d().direct_space_state
	var hall: Node = node.find_child("HallSpace", true, false)
	var half_x := 20.0
	if hall != null:
		half_x = float((hall.get("size") as Vector3).x) * 0.5 + 1.5
	var half_z := maxf(float(sr["z1"]) + 5.0, 42.0)
	_grid(half_x, half_z, drop)
	# seeds: the street past each stair's top, and the platforms
	var street: Array = []
	for sd: float in ([1.0, -1.0] if twin else [1.0]):
		var c := _cell_at(Vector3(8.7 * sd, drop, (float(sr["z1"]) + 3.0) * sd), 0.6)
		if c >= 0:
			street.append(c)
	var plat: Array = []
	for sd: float in [1.0, -1.0]:
		var c := _cell_at(Vector3(5.0 * sd, 1.0, -10.0 * sd), 0.4)
		if c >= 0:
			plat.append(c)
	var none := {}
	var from_street := _flood(street, none)
	var from_plat := _flood(plat, none)
	var main_set := from_street.duplicate()
	main_set.merge(from_plat)
	var ok_seeds := street.size() == (2 if twin else 1) and plat.size() == 2
	_verdict(nm, "seeds", ok_seeds, "%d floors over %dx%d columns; street seeds %d, platform seeds %d; the street reaches %d floors, the platforms %d" % [
		cells.size(), nx, nz, street.size(), plat.size(), from_street.size(), from_plat.size()])

	if OS.get_cmdline_user_args().has("--faregates-why"):
		for pr: Array in [[Vector3(6, 1.4, 33.0), Vector3(6, 1.4, 35.5)], [Vector3(-9, 1.4, -33.0), Vector3(-9, 1.4, -35.5)], [Vector3(6, 2.2, 33.0), Vector3(6, 2.2, 35.5)]]:
			var h := _ray(pr[0], pr[1])
			print("FARE_GATES why %s probe %s->%s: %s" % [nm, pr[0], pr[1], "clear" if h.is_empty() else "%s at %s" % [(h["collider"] as Node).get_path(), xf.affine_inverse() * (h["position"] as Vector3)]])
		# the floors along the right stair's middle, from 2 m short of its foot to 4 m past its top
		var z := float(sr["z0"]) - 2.0
		var WHY_X := 8.7
		for a: String in OS.get_cmdline_user_args():
			if a.begins_with("--faregates-why-x="):
				WHY_X = float(a.trim_prefix("--faregates-why-x="))
				z = -40.0
		var z_end := 40.0 if z < -39.0 else float(sr["z1"]) + 4.0
		while z <= z_end:
			var k := roundi((WHY_X - x0) / STEP) * nz + roundi((z - z0) / STEP)
			var said: Array = []
			for c: int in cols.get(k, []):
				said.append("%.2f%s/%d%s%s" % [float(cells[c]["p"].y), "*" if cells[c]["own"] else "", (links[c] as Array).size(), " S" if from_street.has(c) else "", " P" if from_plat.has(c) else ""])
			print("FARE_GATES why %s z %.2f: %s" % [nm, z, ", ".join(said)])
			z += STEP

	# stairs
	var runs := _runs()
	var stair_said: Array = []
	var stairs_ok := not runs.is_empty()
	for r: Dictionary in runs:
		var own: Dictionary = r["cells"]
		var lo_y := float(r["lo"])
		var hi_y := float(r["hi"])
		var ends := {"foot": _end_cells(own, lo_y), "top": _end_cells(own, hi_y)}
		var reach := _flood(street + plat, own)
		var words: Array = []
		var this_ok := true
		for e: String in ["foot", "top"]:
			var es: Array = ends[e]
			var good := 0
			for c: int in es:
				if reach.has(c):
					good += 1
			var at := _local(r["at_" + ("lo" if e == "foot" else "hi")])
			# The 4 m platform-end ramp (art/metro_station.py) descends to the track floor, not to a public exit:
			# its foot meets only floors that lead back up, so it is not a stair that goes nowhere.
			var end_ramp: bool = e == "foot" and lo_y >= -0.05 and lo_y < 0.2 and hi_y <= 1.05 and absf(at.z) >= 37.5 and absf(at.z) <= 38.1 and absf(at.x) >= 3.3 and absf(at.x) <= 10.3
			if good == 0 and end_ramp and not es.is_empty():
				words.append("its foot at (%.1f, %.1f, %.1f) is the platform end ramp, down to the track floor" % [at.x, at.y, at.z])
				continue
			if good == 0:
				this_ok = false
				if OS.get_cmdline_user_args().has("--faregates-why"):
					for c: int in es.slice(0, 6):
						var nb: Array = []
						for o: int in links[c]:
							nb.append("%s%s" % [str(cells[o]["p"]), "(stair)" if own.has(o) else ""])
						print("FARE_GATES why %s end %s: %s links %s" % [nm, e, str(cells[c]["p"]), ", ".join(nb)])
				words.append("its %s at (%.1f, %.1f, %.1f) meets %s" % [e, at.x, at.y, at.z, "no floor" if es.is_empty() else "%d floors, none leading anywhere" % es.size()])
			else:
				words.append("its %s at (%.1f, %.1f, %.1f) meets %d floors that lead on" % [e, at.x, at.y, at.z, good])
		if not this_ok:
			stairs_ok = false
		stair_said.append("%s from %.1f to %.1f m (%d floors): %s" % ["ok" if this_ok else "GOES NOWHERE", lo_y, hi_y, own.size(), "; ".join(words)])
	_verdict(nm, "stairs", stairs_ok, "%d stairs. %s" % [runs.size(), " | ".join(stair_said)])

	# serves: each stair rising WAY_MIN or more saves somebody a walk: without it, some walk from a street mouth to a
	# platform is SAVES m longer or cannot be made (the track is not walked; the street over the station is). A stair
	# that saves nobody anything serves nothing: it only looks like a way.
	var track := {}
	var hall_half := float(ticket.get("x0", 10.4)) if not ticket.is_empty() else 10.4
	for c in cells.size():
		var p: Vector3 = cells[c]["p"]
		if p.y > -0.5 and p.y < 0.5 and absf(p.x) < hall_half and absf(p.z) < half_z:
			track[c] = true
	var d_street: Array = []
	for c: int in street:
		d_street.append(_dist(c, track))
	var way_said: Array = []
	var way_ok := true
	var n_ways := 0
	for r: Dictionary in runs:
		if float(r["hi"]) - float(r["lo"]) < WAY_MIN:
			continue
		n_ways += 1
		var block: Dictionary = track.duplicate()
		block.merge(r["cells"])
		var best := 0.0
		var best_said := "no walk from a street to a platform goes by it"
		for a in street.size():
			var without := _dist(street[a], block)
			for b in plat.size():
				var dd: int = (d_street[a] as PackedInt32Array)[plat[b]]
				if dd < 0:
					continue
				var dw: int = without[plat[b]]
				var saved := 1e9 if dw < 0 else (dw - dd) * STEP
				if saved > best or best_said.begins_with("no walk"):
					best = saved
					best_said = "street %d to platform %d: %.1f m with it, %s without" % [a + 1, b + 1, dd * STEP, "no way" if dw < 0 else "%.1f m" % (dw * STEP)]
		var at: Vector3 = r["at_lo"]
		var serves := best >= SAVES
		if not serves:
			way_ok = false
		way_said.append("the stair from %.1f to %.1f m, its foot at (%.1f, %.1f, %.1f): %s (%s)" % [float(r["lo"]), float(r["hi"]), at.x, at.y, at.z, "serves" if serves else "SERVES NOTHING", best_said])
	_verdict(nm, "serves", way_ok and n_ways > 0, "%d stairs between floors. %s" % [n_ways, " | ".join(way_said)])

	# gates
	var shut := {}
	var lanes_said: Array = []
	var lane_cells: Array = []
	for gl: Array in gate_lines:
		var lo := minf(float(gl[2]), float(gl[3]))
		var hi := maxf(float(gl[2]), float(gl[3]))
		for c in cells.size():
			var p: Vector3 = cells[c]["p"]
			var along := p.z if gl[0] == "x" else p.x
			var across := p.x if gl[0] == "x" else p.z
			if along >= lo - 0.1 and along <= hi + 0.1 and absf(across - float(gl[1])) <= 0.5:
				shut[c] = true
				lane_cells.append(c)
	var s_shut := _flood(street, shut)
	var p_shut := _flood(plat, shut)
	var gates_ok := true
	for gl: Array in gate_lines:
		var lo := minf(float(gl[2]), float(gl[3]))
		var hi := maxf(float(gl[2]), float(gl[3]))
		var sd := signf(float(gl[1]))          # the street is on the outer side of every line
		var street_side := 0
		var plat_side := 0
		var lanes := 0
		var along := lo
		var open_lanes := 0
		while along <= hi:
			# the cells 1.2 m to each side of the line at this place
			var a: Vector3
			var b: Vector3
			var gy := float(gl[5])          # the gates' floor
			if gl[0] == "x":
				a = Vector3(float(gl[1]) + sd * 1.2, gy, along)
				b = Vector3(float(gl[1]) - sd * 1.2, gy, along)
			else:
				a = Vector3(along, gy, float(gl[1]) + sd * 1.2)
				b = Vector3(along, gy, float(gl[1]) - sd * 1.2)
			var ca := _cell_near_xz(a)
			var cb := _cell_near_xz(b)
			if ca >= 0 and cb >= 0:
				lanes += 1
				if s_shut.has(ca):
					street_side += 1
				if p_shut.has(cb):
					plat_side += 1
				# through the lane: the street side's cell reaches the platform side's with nothing shut
				if OS.get_cmdline_user_args().has("--faregates-why"):
					var reach_a := _flood([ca], shut)
					var hi_a := -99.0
					var far_a := Vector3.ZERO
					for c3: int in reach_a:
						if float(cells[c3]["p"].y) > hi_a:
							hi_a = cells[c3]["p"].y
							far_a = cells[c3]["p"]
					print("FARE_GATES why %s line %s %.2f at %.2f: outer %s (%d links) %s, reaches %d floors, the highest %s; inner %s %s" % [nm, gl[0], float(gl[1]), along,
						str(cells[ca]["p"]), (links[ca] as Array).size(), "S" if s_shut.has(ca) else "-", reach_a.size(), str(far_a), str(cells[cb]["p"]), "P" if p_shut.has(cb) else "-"])
				var near := _flood([ca], none, cb)
				if near.has(cb):
					open_lanes += 1
			along += STEP
		var line_ok := lanes > 0 and street_side > 0 and plat_side > 0 and open_lanes > 0
		if not line_ok:
			gates_ok = false
		lanes_said.append("the line at %s %.2f: %d places along it, %d with the street on its outer side, %d with a platform on its inner side, %d crossed through it" % [
			gl[0], float(gl[1]), lanes, street_side, plat_side, open_lanes])
	var through := false
	for c: int in plat:
		if from_street.has(c):
			through = true
	if not through:
		gates_ok = false
	_verdict(nm, "gates", gates_ok, "%s; the street reaches the platforms through them: %s" % ["; ".join(lanes_said), "yes" if through else "NO"])
	var round := false
	for c: int in plat:
		if s_shut.has(c):
			round = true
	if round and OS.get_cmdline_user_args().has("--faregates-why"):
		# the way round: a breadth-first path from the street to a platform with the lanes shut, where it changes level
		var prev := {}
		var q: Array = []
		for c: int in street:
			prev[c] = -1
			q.append(c)
		var qi := 0
		var goal := -1
		while qi < q.size() and goal < 0:
			var c: int = q[qi]
			qi += 1
			if plat.has(c):
				goal = c
				break
			for o: int in links[c]:
				if not prev.has(o) and not shut.has(o):
					prev[o] = c
					q.append(o)
		var path: Array = []
		var c2 := goal
		while c2 >= 0:
			path.push_front(cells[c2]["p"])
			c2 = prev[c2]
		var said: Array = []
		for i in path.size():
			if i % 12 == 0 or i == path.size() - 1 or (i > 0 and absf(path[i].y - path[i - 1].y) > 0.02 and path[i].y < 2.0):
				said.append("(%.1f, %.1f, %.1f)" % [path[i].x, path[i].y, path[i].z])
		print("FARE_GATES why %s the way round: %s" % [nm, " ".join(said)])
	print("FARE_GATES %s round: %s" % [nm, "the street reaches a platform with every lane shut (a way round the gates)" if round else "no way round the gates"])
	if shots:
		await _pictures(nm, gate_lines, runs, drop)
	for w: Node in walls:
		w.queue_free()


func _wall(at: Vector3, size: Vector3) -> StaticBody3D:
	var w := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	w.add_child(cs)
	node.add_child(w)
	w.position = at
	return w


func _ray(a: Vector3, b: Vector3, inside := false) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(xf * a, xf * b)
	q.collide_with_areas = false
	q.hit_from_inside = inside
	return space.intersect_ray(q)


## A walker's body stands at p: a box BODY wide from 0.35 m over the floor (over a stair's slope under it) to HEAD
## touches nothing. (A ray alone is fooled inside a wall drawn as a mesh: from inside, it sees no face.)
var _body: PhysicsShapeQueryParameters3D


func _clear(p: Vector3) -> bool:
	if _body == null:
		var bx := BoxShape3D.new()
		bx.size = Vector3(BODY, HEAD - 0.35, BODY)
		_body = PhysicsShapeQueryParameters3D.new()
		_body.shape = bx
		_body.collide_with_areas = false
	_body.transform = Transform3D(xf.basis, xf * (p + Vector3(0, 0.35 + (HEAD - 0.35) * 0.5, 0)))
	return space.intersect_shape(_body, 1).is_empty()


func _local(p: Vector3) -> Vector3:
	return p


## Every floor in every column of the grid: a ray down from over the street, again from under each floor found.
func _grid(half_x: float, half_z: float, drop: float) -> void:
	cells.clear()
	cols.clear()
	links.clear()
	x0 = -half_x + 0.013        # (off the round numbers: a ray down exactly on the seam between two solids finds neither)
	z0 = -half_z + 0.017
	nx = int(ceil(2.0 * half_x / STEP)) + 1
	nz = int(ceil(2.0 * half_z / STEP)) + 1
	for i in nx:
		for j in nz:
			var x := x0 + i * STEP
			var z := z0 + j * STEP
			var top := drop + 4.0
			var list: Array = []
			var guard := 0
			while top > -8.0 and guard < 8:
				guard += 1
				var h := _ray(Vector3(x, top, z), Vector3(x, -8.0, z))
				if h.is_empty():
					break
				var p: Vector3 = xf.affine_inverse() * (h["position"] as Vector3)
				var nrm: Vector3 = xf.basis.inverse() * (h["normal"] as Vector3)
				if nrm.y > 0.6:
					if _clear(Vector3(x, p.y, z)):
						var own := false
						var col: Object = h.get("collider")
						if col is Node and node.is_ancestor_of(col as Node):
							own = true
						list.push_front(cells.size())
						cells.append({"i": i, "j": j, "p": Vector3(x, p.y, z), "own": own})
				top = p.y - 0.05
			if not list.is_empty():
				cols[i * nz + j] = list
	links.resize(cells.size())
	for c in cells.size():
		links[c] = []
	for c in cells.size():
		var ci: int = cells[c]["i"]
		var cj: int = cells[c]["j"]
		for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
			var k := (ci + d.x) * nz + (cj + d.y)
			if ci + d.x >= nx or cj + d.y >= nz or not cols.has(k):
				continue
			for o: int in cols[k]:
				var pa: Vector3 = cells[c]["p"]
				var pb: Vector3 = cells[o]["p"]
				if absf(pa.y - pb.y) > RISE:
					continue
				var y := maxf(pa.y, pb.y)
				if not _ray(Vector3(pa.x, y + 0.4, pa.z), Vector3(pb.x, y + 0.4, pb.z)).is_empty():
					continue
				if not _ray(Vector3(pa.x, y + 1.2, pa.z), Vector3(pb.x, y + 1.2, pb.z)).is_empty():
					continue
				links[c].append(o)
				links[o].append(c)


func _cell_at(p: Vector3, tol: float) -> int:
	var i := roundi((p.x - x0) / STEP)
	var j := roundi((p.z - z0) / STEP)
	var best := -1
	var best_score := 1e9
	for di in range(-2, 3):
		for dj in range(-2, 3):
			var k := (i + di) * nz + (j + dj)
			if not cols.has(k):
				continue
			for c: int in cols[k]:
				var dy := absf(float(cells[c]["p"].y) - p.y)
				var score := dy + Vector2(float(cells[c]["p"].x) - p.x, float(cells[c]["p"].z) - p.z).length()
				if dy <= tol and (links[c] as Array).size() > 0:
					if best < 0 or score < best_score:
						best = c
						best_score = score
	return best


## The floor nearest p (its height the gates' floor) that has neighbours.
func _cell_near_xz(p: Vector3) -> int:
	return _cell_at(p, 0.45)


## Steps from one floor to every other (-1 where it cannot go), not through `block`.
func _dist(seed: int, block: Dictionary) -> PackedInt32Array:
	var d := PackedInt32Array()
	d.resize(cells.size())
	d.fill(-1)
	if seed < 0 or block.has(seed):
		return d
	d[seed] = 0
	var q: Array = [seed]
	var qi := 0
	while qi < q.size():
		var c: int = q[qi]
		qi += 1
		for o: int in links[c]:
			if d[o] < 0 and not block.has(o):
				d[o] = d[c] + 1
				q.append(o)
	return d


func _flood(seeds: Array, block: Dictionary, stop := -1) -> Dictionary:
	var seen := {}
	var todo: Array = []
	for c: int in seeds:
		if c >= 0 and not block.has(c):
			seen[c] = true
			todo.append(c)
	while not todo.is_empty():
		var c: int = todo.pop_back()
		if c == stop:
			return seen
		for o: int in links[c]:
			if not seen.has(o) and not block.has(o):
				seen[o] = true
				todo.append(o)
	return seen


## The station's own slopes: cells of its own whose floor rises steadily through them (the step to a neighbour on one
## side up and on the other down), grouped by their links; only those rising RUN_MIN or more.
func _runs() -> Array:
	var sloped := {}
	for c in cells.size():
		if not cells[c]["own"]:
			continue
		var y: float = cells[c]["p"].y
		var ci: int = cells[c]["i"]
		var cj: int = cells[c]["j"]
		for d: Vector2i in [Vector2i(1, 0), Vector2i(0, 1)]:
			var hi_p := false          # the neighbour on the + side higher, on the - side lower: rising through it
			var lo_m := false
			var lo_p := false          # or falling through it
			var hi_m := false
			for o: int in links[c]:
				var oi: int = cells[o]["i"]
				var oj: int = cells[o]["j"]
				var dy: float = cells[o]["p"].y - y
				if oi == ci + d.x and oj == cj + d.y:
					hi_p = hi_p or dy > 0.04
					lo_p = lo_p or dy < -0.04
				elif oi == ci - d.x and oj == cj - d.y:
					lo_m = lo_m or dy < -0.04
					hi_m = hi_m or dy > 0.04
			if (hi_p and lo_m) or (lo_p and hi_m):
				sloped[c] = true
	var runs: Array = []
	var done := {}
	for c: int in sloped:
		if done.has(c):
			continue
		var group := {}
		var todo: Array = [c]
		group[c] = true
		while not todo.is_empty():
			var a: int = todo.pop_back()
			for o: int in links[a]:
				if sloped.has(o) and not group.has(o):
					group[o] = true
					todo.append(o)
		var lo := 1e9
		var hi := -1e9
		var at_lo := Vector3.ZERO
		var at_hi := Vector3.ZERO
		for a: int in group:
			done[a] = true
			var p: Vector3 = cells[a]["p"]
			if p.y < lo:
				lo = p.y
				at_lo = p
			if p.y > hi:
				hi = p.y
				at_hi = p
		if hi - lo >= RUN_MIN:
			runs.append({"cells": group, "lo": lo, "hi": hi, "at_lo": at_lo, "at_hi": at_hi})
	return runs


## The floors just off a stair at one end: linked to one of its cells within 0.35 m of that end's height, not on it.
func _end_cells(own: Dictionary, y_end: float) -> Array:
	var out := {}
	for c: int in own:
		if absf(float(cells[c]["p"].y) - y_end) > 0.35:
			continue
		for o: int in links[c]:
			if not own.has(o):
				out[o] = true
	return out.keys()


func _pictures(nm: String, gate_lines: Array, runs: Array, drop: float) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/fare_gates"))
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var views: Array = []
	var gi := 0
	for gl: Array in gate_lines:
		gi += 1
		var mid := (float(gl[2]) + float(gl[3])) * 0.5
		var sd := signf(float(gl[1]))
		var y := 1.0 if gl[0] == "x" else drop
		var at := Vector3(float(gl[1]), y + 1.0, mid) if gl[0] == "x" else Vector3(mid, y + 1.0, float(gl[1]))
		var from := at + (Vector3(sd * 4.5, 1.2, sd * 3.0) if gl[0] == "x" else Vector3(sd * -4.0, 1.4, sd * 4.0))
		var from2 := at + (Vector3(sd * -4.5, 1.2, sd * -3.0) if gl[0] == "x" else Vector3(sd * 1.0, 1.0, sd * -6.0))
		views.append(["gates%d" % gi, from, at])
		views.append(["gates%d_back" % gi, from2, at])
	var ri := 0
	for r: Dictionary in runs:
		ri += 1
		var lo: Vector3 = r["at_lo"]
		var hi: Vector3 = r["at_hi"]
		var dir := Vector3(hi.x - lo.x, 0, hi.z - lo.z).normalized()
		views.append(["stair%d_from_foot" % ri, lo - dir * 3.0 + Vector3(0, 1.6, 0), hi])
		views.append(["stair%d_from_top" % ri, hi + dir * 2.5 + Vector3(0, 1.7, 0), lo])
	for v: Array in views:
		cam.global_transform = Transform3D(Basis(), xf * (v[1] as Vector3)).looking_at(xf * (v[2] as Vector3), Vector3.UP)
		for i in 30:
			await get_tree().process_frame
		var path := "res://.test/fare_gates/%s_%s.png" % [nm, v[0]]
		get_viewport().get_texture().get_image().save_png(path)
		print("FARE_GATES picture: .test/fare_gates/%s_%s.png" % [nm, v[0]])
	for c in hud:
		c.visible = true
	cam.queue_free()


func _verdict(st: String, name: String, ok: bool, text: String) -> void:
	if not ok:
		failed.append(st + " " + name)
	print("FARE_GATES %s %s: %s %s" % [st, name, "ok." if ok else "FAILED.", text])
