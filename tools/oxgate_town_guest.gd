extends Node
## Check, both halves (the guest halves Windows 727 and Windows 731 landed unchecked): Oxgate's highway strip (18 squares), mall (12),
## hospital (4), medical offices (3) and clinic (2) on a guest's screen, with the painted models they wear since those two landings.
##     -- --host --oxtownguest --map=base:region --bake-dir=A --port=N         the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --oxtownguest --map=base:region --bake-dir=B --port=N   the guest, beside it
## The buildings and doors are read from tools/oxgate_town_doors.json (tools/oxgate_town_doors.py: which painted model stands under
## which node of each block, how many triangles and surfaces it draws, where its doors are). Both copies stand in each square in turn:
##   L1 look: in each of the 39 squares every painted building stands, on the host and on the guest, with the surfaces and triangles of
##      its painted model, windows that light at night where the model has them (the lit material near, and far off where it has a far
##      version); the guest's count of each is the host's
##   L2 night: the host's clock at 23:00 and the guest sees it (night by both clocks)
##   D1 doors: every door of every painted building, ends one step out and one step in, is the same place on both copies (5 cm), and a
##      standing person's capsule goes through it on both or on neither; each square with a door has one that opens on both
##   D2 a walk: the guest stands outside four doors (a strip shop, the hospital, the clinic, the medical offices), walks in at each by
##      the forward key, and ends inside; the host has the guest there too, on the ground
##   C1 a car through each lot (the strip's, the mall's, the hospital's): a clear line is found on the host, and the guest's own world
##      is clear along it too
##   C2 the host drives a sedan along each line with the guest looking on: the guest's copy of the car is within 4 m of the host's
##      at the end, and never goes through the ground or floats on its screen
##   C3 the guest asks for a sedan (the real request_spawn), gets in and drives each line: the host's copy ends within 3 m of the guest's
## Ends with OXTOWNGUEST: PASS or FAIL (n). Made faults, on the guest alone, each must FAIL:
##   --oxtown-break=plain   the guest's census shows no lit window and half of every model (L1)
##   --oxtown-break=shut    a post in the guest's copy of each door (D1 and D2)
##   --oxtown-break=lift    the guest shows every vehicle and its own body 3 m high (C2, C3, D2)

const DOORS := "res://tools/oxgate_town_doors.json"
const FIXED := 1
const STEP := 0.3
const CAR := "base:sedan"
const WALKS := ["oxgate_strip_4e", "oxgate_hospital_b1", "oxgate_clinic_a1", "oxgate_medical_a1"]
## Where a car goes through each lot: the cells (a column or a row of three), tried line by line.
const LOTS := {
	"the strip": {"cells": [[-64, 77], [-64, 78], [-64, 79]], "along": "z"},
	"the mall": {"cells": [[-63, 82], [-62, 82], [-61, 82]], "along": "x", "or": [{"cells": [[-63, 83], [-62, 83], [-61, 83]], "along": "x"}, {"cells": [[-62, 82], [-62, 83], [-62, 84]], "along": "z"}]},
	"the hospital": {"cells": [[-63, 78], [-62, 78], [-61, 78]], "along": "x"},
}

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var guest := 0
var _rep = null
var table: Dictionary = {}
var broke := ""
var notes: Array = []
var lines: Dictionary = {}


func run(m: Node) -> void:
	main = m
	name = "OxTownGuest"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxtown-break="):
			broke = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	table = JSON.parse_string(FileAccess.get_file_as_string(DOORS))
	if not multiplayer.is_server():
		await _guest_half()
		return
	Rules.set_value("base:time_of_day", 23.0)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty():
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxtown-only="):
			only = a.get_slice("=", 1)
	if only in ["", "squares"]:
		await _squares()
	for lot in LOTS:
		if only == "" or only == lot.trim_prefix("the "):
			await _lot(lot)
	_finish()


func only_all() -> bool:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxtown-only="):
			return false
	return true


func _finish() -> void:
	for n in notes:
		print("OXTOWNGUEST note: %s" % n)
	var ok := failed == 0 and said >= 20 and only_all()
	print("OXTOWNGUEST: %s" % ("PASS" if ok else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if ok else 1)


# ---- the squares ----------------------------------------------------------------------------------------------------

func _cells() -> Array:
	var out := []
	for c: Dictionary in city.map.get("cells", []):
		if table.has(str(c.get("block", "")).trim_prefix("base:")):
			out.append([Vector2i(int(c["at"][0]), int(c["at"][1])), str(c["block"]).trim_prefix("base:")])
	return out


func _squares() -> void:
	var cells := _cells()
	_say(cells.size() == 39, "L0 the map holds the 39 squares (%d)" % cells.size())
	var total := {"buildings": 0, "lit": 0, "far": 0, "doors": 0, "open": 0, "blocked": 0}
	var look_bad: Array = []
	var door_bad: Array = []
	var walks: Dictionary = {}
	var night_ok := false
	for c in cells:
		var k: Vector2i = c[0]
		var at := Vector3(k.x * 100.0, 0.0, k.y * 100.0)
		at.y = _h(at.x, at.z) + 0.6
		await _put_host(at)
		await _put_guest(at)
		var mine := _square(k, c[1])
		var theirs = await _ask("square", [k, c[1]], 60.0)
		if theirs == null:
			look_bad.append("%s: the guest did not answer" % c[1])
			continue
		for key in ["buildings", "lit", "far"]:
			total[key] += int(mine["census"][key])
		# L1
		var why := _same_look(c[1], mine["census"], theirs["census"])
		if why != "":
			look_bad.append(why)
		# D1
		total["doors"] += mine["doors"].size()
		var opens_h := 0
		var opens_g := 0
		for i in mine["doors"].size():
			var dm: Array = mine["doors"][i]
			var dg: Array = theirs["doors"][i] if i < theirs["doors"].size() else []
			if dg.is_empty() or (dm[1] as Vector3).distance_to(dg[1]) > 0.05 or (dm[2] as Vector3).distance_to(dg[2]) > 0.05:
				door_bad.append("%s %s door %d is not in the same place" % [c[1], dm[0], i])
				continue
			if (dm[3] == "") != (dg[3] == ""):
				door_bad.append("%s %s door %d: host %s, guest %s" % [c[1], dm[0], i, "opens" if dm[3] == "" else "shut (%s)" % dm[3], "opens" if dg[3] == "" else "shut (%s)" % dg[3]])
			opens_h += 1 if dm[3] == "" else 0
			opens_g += 1 if dg[3] == "" else 0
			if dm[3] != "":
				total["blocked"] += 1
				notes.append("%s %s door %d is shut on the host: %s" % [c[1], dm[0], i, dm[3]])
		total["open"] += opens_g
		if not mine["doors"].is_empty() and (opens_h == 0 or opens_g == 0):
			door_bad.append("%s: none of its %d doors opens (host %d, guest %d)" % [c[1], mine["doors"].size(), opens_h, opens_g])
		if WALKS.has(c[1]):
			for d: Array in mine["doors"]:
				if d[3] == "" and not walks.has(c[1]):
					walks[c[1]] = [k, d[1], d[2]]
		if not night_ok and theirs["night"] > 0.5 and mine["night"] > 0.5:
			night_ok = true
		if theirs["night"] <= 0.5 or mine["night"] <= 0.5:
			night_ok = false if not night_ok else night_ok
	_say(look_bad.is_empty() and total["buildings"] > 150, "L1 the look: %d painted buildings in 39 squares, %d lit materials near and %d far, the guest's the host's in each%s" % [total["buildings"], total["lit"], total["far"], "" if look_bad.is_empty() else ": " + "; ".join(look_bad.slice(0, 4))])
	_say(total["lit"] > 100 and total["far"] > 0, "L1 windows to light: %d near and %d far materials found" % [total["lit"], total["far"]])
	_say(night_ok, "L2 night: the clock at 23:00 on both copies (oc_night above 0.5)")
	_say(door_bad.is_empty() and total["doors"] > 100, "D1 %d doors: the same place and the same answer on both, %d open on the guest, %d shut on both%s" % [total["doors"], total["open"], total["blocked"], "" if door_bad.is_empty() else ": " + "; ".join(door_bad.slice(0, 4))])
	for nm in WALKS:
		await _walk(nm, walks.get(nm))


## One square as this copy has it: what its painted buildings are, and every door's ends and whether a person goes through.
func _square(k: Vector2i, block: String) -> Dictionary:
	var root = city.cells.get(k, {}).get("root")
	var census := {"buildings": 0, "lit": 0, "far": 0, "missing": [], "wrong": [], "list": {}}
	var doors := []
	if root == null:
		census["missing"].append("the square is not built")
		return {"census": census, "doors": doors, "night": _night()}
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.6
	for b: Dictionary in table[block]:
		var node: Node3D = root.find_child(b["node"], true, false) as Node3D
		if node == null:
			census["missing"].append(b["node"])
			continue
		var s := _look(node)
		census["buildings"] += 1
		census["lit"] += s["lit_near"]
		census["far"] += s["lit_far"]
		if broke == "plain" and not multiplayer.is_server():
			s["lit_near"] = 0
			s["tris"] = s["tris"] / 2
		census["list"][b["node"]] = s
		if s["tris"] < int(b["tris"]) * 0.9 or s["surfaces"] < 1:
			census["wrong"].append("%s draws %d triangles (its model %d)" % [b["node"], s["tris"], b["tris"]])
		for i in (b["doors"] as Array).size():
			var d: Array = b["doors"][i]
			var a := node.to_global(Vector3(d[0][0], d[0][1], d[0][2]))
			var z := node.to_global(Vector3(d[1][0], d[1][1], d[1][2]))
			doors.append([b["node"], a, z, _through(body, a, z, i)])
	return {"census": census, "doors": doors, "night": _night()}


## How dark it is by this copy's clock (the lit windows' own switch is oc_night = 1 - light; a headless copy has no such shader value to read).
func _night() -> float:
	var h := float(Rules.get_value("base:time_of_day", 13.0))
	return 1.0 if h >= 21.0 or h < 5.0 else 0.0


## The mesh surfaces, triangles and lit materials a building draws, near and far (its "Far" child apart).
func _look(node: Node) -> Dictionary:
	var far := node.get_node_or_null("Far")
	var out := {"surfaces": 0, "tris": 0, "lit_near": 0, "lit_far": 0}
	for mi: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		var is_far: bool = far != null and (mi == far or far.is_ancestor_of(mi))
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i)
			if m == null:
				m = mi.mesh.surface_get_material(i)
			if m is ShaderMaterial and m.shader != null and (m.shader.code.contains("oc_window_light") or m.shader.code.contains("uniform vec3 lamp")):
				out["lit_far" if is_far else "lit_near"] += 1
			if not is_far:
				out["surfaces"] += 1
				var arrays := mi.mesh.surface_get_arrays(i)
				var idx = arrays[Mesh.ARRAY_INDEX]
				out["tris"] += (idx.size() if idx != null and idx.size() > 0 else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()) / 3
	return out


func _same_look(block: String, a: Dictionary, b: Dictionary) -> String:
	var bad: Array = []
	for key in ["buildings", "lit", "far"]:
		if int(a[key]) != int(b[key]):
			bad.append("%s %d on the host, %d on the guest" % [key, a[key], b[key]])
	for n in a["list"]:
		var x: Dictionary = a["list"][n]
		var y: Dictionary = b["list"].get(n, {})
		if y.is_empty() or int(x["tris"]) != int(y["tris"]) or int(x["surfaces"]) != int(y["surfaces"]):
			bad.append("%s %s vs %s" % [n, str(x), str(y)])
	if not a["missing"].is_empty():
		bad.append("host lacks " + str(a["missing"]))
	if not b["missing"].is_empty():
		bad.append("guest lacks " + str(b["missing"]))
	if not a["wrong"].is_empty():
		bad.append("host: " + "; ".join(a["wrong"]))
	if not b["wrong"].is_empty():
		bad.append("guest: " + "; ".join(b["wrong"]))
	return "" if bad.is_empty() else "%s: %s" % [block, ", ".join(bad)]


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.2, p + Vector3.DOWN * 1.2, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


func _hit(shape: Shape3D, at: Vector3) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, at)
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 4):
		return str((hit["collider"] as Node).get_path()).get_file()
	return ""


## "" when a standing person goes through from a to z over a level floor, else why not.
func _through(body: Shape3D, a: Vector3, z: Vector3, i: int) -> String:
	var fa := _floor(a)
	var fz := _floor(z)
	if fa == -INF or fz == -INF:
		return "no floor at an end"
	if absf(fa - fz) > STEP:
		return "a step of %.2f m" % absf(fa - fz)
	var y := maxf(fa, fz)
	if broke == "shut" and not multiplayer.is_server() and i == 0:
		return "a post in the doorway"
	for n in 9:
		var p := a.lerp(z, n / 8.0)
		var met := _hit(body, Vector3(p.x, y + 0.25 + 0.8, p.z))
		if met != "":
			return "meets " + met
	return ""


# ---- walking in -----------------------------------------------------------------------------------------------------

func _walk(block: String, door) -> void:
	if door == null:
		_say(false, "D2 %s: no open door to walk through" % block)
		return
	var k: Vector2i = door[0]
	var a: Vector3 = door[1]
	var z: Vector3 = door[2]
	var fa := _floor(a)
	await _put_guest(Vector3(a.x, (fa if fa > -INF else a.y) + 0.6, a.z))
	var res = await _ask("walk", [a, z], 40.0)
	if res == null:
		_say(false, "D2 %s: the guest did not answer" % block)
		return
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	var mine := gp.global_position if gp != null else Vector3.INF
	var theirs: Vector3 = res["end"]
	var ends := Vector2(theirs.x, theirs.z).distance_to(Vector2(z.x, z.z))
	var dy := mine.y - _floor(Vector3(mine.x, z.y, mine.z)) if mine != Vector3.INF else INF
	_say(res["through"] and ends < 1.2, "D2 %s: the guest walked in at the door at (%.0f, %.0f) and stands %.2f m from the far end (%.1f s)" % [block, a.x, a.z, ends, res["t"]])
	_say(mine != Vector3.INF and mine.distance_to(theirs) <= 2.5 and dy > -0.5 and dy < 2.0, "D2 %s: the host has the guest %.2f m from where it says, %.2f m over the floor" % [block, mine.distance_to(theirs) if mine != Vector3.INF else -1.0, dy])
	await _put_guest(Vector3(a.x, (fa if fa > -INF else a.y) + 0.6, a.z))


# ---- a car through a lot --------------------------------------------------------------------------------------------

func _lot(lot: String) -> void:
	var spec: Dictionary = LOTS[lot]
	var cs: Array = spec["cells"]
	var mid := Vector3(cs[1][0] * 100.0, 0.0, cs[1][1] * 100.0)
	mid.y = _h(mid.x, mid.z) + 0.6
	await _put_host(mid)
	await _put_guest(mid)
	await _wait(2.0)
	var tried := 0
	for nth in 10:
		var path := _find_line(spec, nth)
		if path.is_empty():
			break
		tried += 1
		var theirs = await _ask("clear", [path], 30.0)
		var same: bool = theirs != null and theirs["bad"] == ""
		_say(same, "C1 %s: a clear line for a car through its three squares, and the guest's world clear along it too (%.0f m, %d points, line %d: %s)" % [lot, _length(path), path.size(), nth + 1, "clear" if same else str(theirs)])
		if not same:
			return
		if await _lot_drive(lot, path, mid, nth == 9):
			return
	if tried == 0:
		_say(false, "C1 %s: a clear line for a car through its three squares (none of the lines tried)" % lot)
	elif tried < 10:
		_say(false, "C2 %s: a car drives one of the %d clear lines the whole way" % [lot, tried])


## One line driven by the host (the guest looking on), then by the guest. False when the host's car stops short on a line the physics
## query calls clear (a low edge a car's wheels meet): noted as the town's, and the next line is tried.
func _lot_drive(lot: String, path: Array, mid: Vector3, last: bool) -> bool:
	# C2: the host drives with the guest looking on
	var start := Vector3(path[0].x, _h(path[0].x, path[0].y) + 0.8, path[0].y)
	var head: Vector2 = ((path[1] as Vector2) - (path[0] as Vector2)).normalized()
	await _put_host(start + Vector3(head.y, 0, -head.x) * 3.0)
	await _put_guest(mid)
	var car: Node3D = main.spawn_entity({"id": CAR, "xform": Transform3D(Basis(Vector3.UP, atan2(head.x, head.y)), start), "transient": true})
	await _wait(2.0)
	var seated := false
	for side in [-2.0, 2.0, -2.6, 2.6]:
		me.velocity = Vector3.ZERO
		me.global_position = car.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(0.8)
		if me.vehicle == car:
			seated = true
			break
	_say(seated, "C2 %s: the host is at the wheel of a sedan" % lot)
	if seated:
		var res := await _drive(car, path, true, "", {})
		await _wait(2.0)
		if not res["reached"]:
			var sph := SphereShape3D.new()
			sph.radius = 2.2
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = sph
			q.collision_mask = FIXED
			q.exclude = [car.get_rid()]
			q.transform = Transform3D(Basis.IDENTITY, car.global_position + car.global_basis.z * 3.0 + Vector3(0, 0.6, 0))
			var hits := []
			for h: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 6):
				hits.append(str((h["collider"] as Node).get_path()))
			notes.append("%s: the car stopped at (%.0f, %.0f) with these ahead: %s" % [lot, car.global_position.x, car.global_position.z, str(hits)])
		var seen = await _ask("where", [str(car.name)])
		if not res["reached"] and not last:
			notes.append("%s: a sedan stopped short at (%.0f, %.0f) on a line the physics calls clear (line from (%.0f, %.0f))" % [lot, res["end"].x, res["end"].z, path[0].x, path[0].y])
			me._use()
			await _wait(1.0)
			if is_instance_valid(car):
				car.queue_free()
			return false
		_say(res["reached"], "C2 %s: the host drove it the whole line (%.0f m in %.1f s, slowest %.1f m/s; line (%.0f, %.0f) to (%.0f, %.0f), the car ends at (%.0f, %.0f))" % [lot, _length(path), res["t"], res["slowest"], path[0].x, path[0].y, path[-1].x, path[-1].y, res["end"].x, res["end"].z])
		if seen != null:
			var far: float = car.global_position.distance_to(seen["vehicle"])
			_say(far <= 4.0 and seen["found"], "C2 %s: the guest's copy of the car is %.2f m from the host's, %.2f m over the ground on the guest's screen" % [lot, far, seen["dy"]])
			_say(seen["dy"] > -0.6 and seen["dy"] < 2.5, "C2 %s: on the guest's screen the car neither sinks nor floats (%.2f m)" % [lot, seen["dy"]])
		else:
			_say(false, "C2 %s: the guest answered where the car is" % lot)
		me._use()
		await _wait(1.0)
	if is_instance_valid(car):
		car.queue_free()
	# C3: the guest drives its own
	await _put_host(mid)
	await _put_guest(Vector3(start.x, start.y, start.z) + Vector3(head.y, 0, -head.x) * 3.0)
	var before := _made_names()
	await _ask("spawn", [CAR, start, atan2(head.x, head.y)])
	await _wait(2.0)
	var mine := _new_vehicle(before)
	_say(mine != null, "C3 %s: the guest's request made a sedan" % lot)
	if mine == null:
		return true
	var inn = await _ask("enter", [str(mine.name)])
	_say(inn != null and inn["in"], "C3 %s: the guest got in (%s)" % [lot, str(inn)])
	if inn == null or not inn["in"]:
		return true
	var watch := {"dy_min": INF, "dy_max": -INF}
	var out = await _ask("drive", [str(mine.name), path], 90.0, str(mine.name), watch)
	if out == null:
		_say(false, "C3 %s: the guest finished its drive" % lot)
		return true
	var there: Vector3 = out["end"]
	_say(out["reached"], "C3 %s: the guest drove the whole line (%.1f s, slowest %.1f m/s)" % [lot, out["t"], out["slowest"]])
	_say(mine.global_position.distance_to(there) <= 3.0, "C3 %s: the host's copy ends %.2f m from the guest's" % [lot, mine.global_position.distance_to(there)])
	_say(watch["dy_min"] > -0.6 and watch["dy_max"] < 2.5, "C3 %s: the host's copy stands on the ground all along (%.2f to %.2f m over it)" % [lot, watch["dy_min"], watch["dy_max"]])
	await _ask("exit", [])
	await _wait(1.0)
	if is_instance_valid(mine):
		mine.queue_free()
	return true


func _length(path: Array) -> float:
	var n := 0.0
	for i in range(1, path.size()):
		n += (path[i] as Vector2).distance_to(path[i - 1])
	return n


## The first straight line through a lot's three squares along which a car's width goes clear, over ground that does not step.
func _find_line(spec: Dictionary, nth: int) -> Array:
	var cs: Array = spec["cells"]
	var along: String = spec["along"]
	var lo := Vector2(cs[0][0] * 100.0, cs[0][1] * 100.0)
	var offs := []
	for i in 10:
		offs.append(-38.0 + i * 8.0)
	var seen := 0
	for o: float in offs:
		var path: Array = []
		var d := -30.0
		while d <= 130.0:
			path.append(Vector2(lo.x + o, lo.y + d) if along == "z" else Vector2(lo.x + d, lo.y + o))
			d += 6.0
		if _along(path, 1.0, 1.1, 0.12) == "":
			if seen == nth:
				return path
			seen += 1
	return []


func _along(way: Array, radius: float, height: float, over: float) -> String:
	var body := CylinderShape3D.new()
	body.radius = radius
	body.height = height
	var last := INF
	for p: Vector2 in way:
		var y := _h(p.x, p.y)
		if last < INF and absf(y - last) > STEP * 2.0:
			return "a step of %.2f m at (%.1f, %.1f)" % [absf(y - last), p.x, p.y]
		last = y
		var met := _hit(body, Vector3(p.x, y + over + height * 0.5, p.y))
		if met != "":
			return "%s at (%.1f, %.1f)" % [met, p.x, p.y]
	return ""


## A sedan along a line by the pedals and wheel a player has; `me` is the driver on this copy.
func _drive(car: Node3D, path: Array, host: bool, watch_name: String, into: Dictionary) -> Dictionary:
	var next := 1
	var t := 0.0
	var slowest := INF
	var still := 0.0
	while t < 80.0:
		var pos := Vector2(car.global_position.x, car.global_position.z)
		while next < path.size() - 1 and pos.distance_to(path[next]) < 7.0:
			next += 1
		if next >= path.size() - 1 and pos.distance_to(path[path.size() - 1]) < 8.0:
			break
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var side := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want: Vector2 = ((path[next] as Vector2) - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		me.auto_drive = Vector3(0.6 if speed < 7.0 else 0.0, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if t > 4.0:
			slowest = minf(slowest, speed)
		still = still + 1.0 / 60.0 if speed < 0.4 and t > 3.0 else 0.0
		if still > 8.0:
			break
	me.auto_drive = Vector3.ZERO
	var end := Vector2(car.global_position.x, car.global_position.z)
	return {"reached": end.distance_to(path[path.size() - 1]) < 9.0, "t": t, "slowest": slowest if slowest < INF else 0.0, "end": car.global_position + Vector3(0, _lift(), 0)}


# ---- helpers on both sides ------------------------------------------------------------------------------------------

func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _lift() -> float:
	return 3.0 if (not multiplayer.is_server() and broke == "lift") else 0.0


func _put_host(at: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 40.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	await _wait(1.0)


func _put_guest(at: Vector3) -> void:
	await _ask("exit", [])
	var gp: Node = main.players.get_node_or_null(str(guest))
	gp.teleport.rpc_id(guest, at)
	await _wait(1.0)
	await _ask("ground", [at], 60.0)
	gp.teleport.rpc_id(guest, at)
	await _wait(1.5)


func _made_names() -> Array:
	var out := []
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v):
			out.append(str(v.name))
	return out


func _new_vehicle(before: Array) -> Node3D:
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and not before.has(str(v.name)):
			return v
	return null


func _find(vname: String) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if str(v.name) == vname and is_instance_valid(v):
			return v
	return null


## Asks the guest to do `what`; the answer, or null when it does not come in `secs`. `watch`: the host's copy of the vehicle of that
## name is looked at every 0.25 s meanwhile, its height over the ground noted in `into`.
func _ask(what: String, args: Array, secs := 20.0, watch := "", into := {}):
	_rep = null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.25)
		t += 0.25
		if watch != "":
			var v := _find(watch)
			if v != null:
				var p := v.global_position
				var g := _h(p.x, p.z)
				into["dy_min"] = minf(into.get("dy_min", INF), p.y - g)
				into["dy_max"] = maxf(into.get("dy_max", -INF), p.y - g)
	return _rep


func _do(what: String, a: Array) -> Dictionary:
	match what:
		"square":
			return _square(a[0], a[1])
		"ground":
			var at: Vector3 = a[0]
			city.refresh()
			var waited := 0.0
			while not city.ground_ready(at) and waited < 50.0:
				await get_tree().physics_frame
				waited += 1.0 / 60.0
			return {"ready": city.ground_ready(at), "after": waited}
		"clear":
			return {"bad": _along(a[0], 1.0, 1.1, 0.12)}
		"spawn":
			main.request_spawn.rpc(str(a[0]), Transform3D(Basis(Vector3.UP, float(a[2])), a[1]))
			return {"ok": true}
		"enter":
			var v := _find(str(a[0]))
			var waited := 0.0
			while v == null and waited < 8.0:
				await _wait(0.25)
				waited += 0.25
				v = _find(str(a[0]))
			if v == null:
				return {"in": false, "why": "no such vehicle here"}
			for side in [-1.8, 1.8, -2.4, 2.4, -2.6, 2.6, -3.5, 3.5]:
				me.velocity = Vector3.ZERO
				me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
				await _wait(0.5)
				me._use()
				await _wait(1.0)
				if me.vehicle == v:
					return {"in": true}
			return {"in": false, "why": "stayed outside"}
		"exit":
			if me.vehicle != null:
				me._use()
				await _wait(0.8)
			return {"in": me.vehicle != null}
		"where":
			var v2 := _find(str(a[0]))
			if v2 == null:
				return {"found": false, "vehicle": Vector3.INF, "dy": 0.0}
			var p := v2.global_position
			return {"found": true, "vehicle": p + Vector3(0, _lift(), 0), "dy": p.y + _lift() - _h(p.x, p.z)}
		"drive":
			var car := _find(str(a[0]))
			if car == null or me.vehicle != car:
				return {"reached": false, "t": 0.0, "slowest": 0.0, "end": Vector3.INF}
			return await _drive(car, a[1], false, "", {})
		"walk":
			var from: Vector3 = a[0]
			var to: Vector3 = a[1]
			var dir := Vector2(to.x - from.x, to.z - from.z).normalized()
			me.rotation.y = atan2(-dir.x, -dir.y)
			me.velocity = Vector3.ZERO
			if broke == "shut":
				var post := StaticBody3D.new()
				post.collision_layer = FIXED
				var cs := CollisionShape3D.new()
				cs.shape = BoxShape3D.new()
				cs.shape.size = Vector3(0.4, 2.4, 0.4)
				post.add_child(cs)
				main.add_child(post)
				post.global_position = from.lerp(to, 0.5) + Vector3(0, 1.2, 0)
			await _wait(0.5)
			Input.action_press("move_fwd")
			var t := 0.0
			var got := false
			while t < 25.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
				var here := Vector2(me.global_position.x, me.global_position.z)
				if here.distance_to(Vector2(from.x, from.z)) >= Vector2(from.x, from.z).distance_to(Vector2(to.x, to.z)) - 0.3:
					got = true
					break
			Input.action_release("move_fwd")
			await _wait(2.0)
			return {"through": got, "t": t, "end": me.global_position + Vector3(0, _lift(), 0)}
	return {}


# ---- the guest's half -----------------------------------------------------------------------------------------------

@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("OXTOWNGUEST guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _guest_half() -> void:
	print("OXTOWNGUEST guest: in")
	var t := 0.0
	while t < 2400.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("OXTOWNGUEST guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("OXTOWNGUEST %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
