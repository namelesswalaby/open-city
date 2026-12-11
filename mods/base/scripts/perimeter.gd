extends Node
## The perimeter (item 481; walaby, 2026-12-11 12:44, docs/org/ideas.md: "No idle border guards; triggers only near
## the map edge", "Toggleable via game rule"). The map's edge is shut. Every number is in
## mods/base/rules/perimeter.json, the rule "base:perimeter" (on by default).
##
## Nothing runs and nothing stands until a player is within "near" of the edge: until then a physics step costs one
## distance to the edge's rectangle for each player, and nothing else (measured in the DEVLOG, Iteration 633).
##
## Piece 1, roads. Where one of the map's ways ends within roads.end_within of the edge, a closed barrier
## (roads.barrier_in metres in from the edge, along the way) and a spike strip before it (roads.spike_in) are put
## across it. They are made on every machine from the map alone while a player is near, so a guest's own car (which
## it predicts) meets the same barrier with no message; the host decides what the strip does: a vehicle whose
## wheels cross it has its tyres' share of grip (core/vehicle.gd `tyres`, shared) set to roads.tyres, and its
## driver's heat goes up roads.rungs rungs, to at least roads.least_rung (police.gd raise_rungs).
##
## Made faults (tools/perimeter.gd): --perimeter-break=grip (the strip leaves the tyres whole), =heat (it brings no
## police), =idle (it is all made whether anyone is near or not), =rule (the rule's off is not heard).

const RULE := "base:perimeter"

var conf: Dictionary = {}
var roads: Dictionary = {}
var edge := Rect2()                # the map's edge, in metres (x, z)
var sites: Array = []              # one a shut road: {at, out, wide, bar_at, node, prev: {vehicle id: along}}
var awake := false
var stats := {"steps": 0, "awake_steps": 0, "built": 0, "freed": 0, "spiked": 0, "raised": 0}
var breaks: Array = []         # made faults, any of them at once (tools/perimeter.gd)
var _map_for = null                # the map dictionary the sites were found in


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--perimeter-break="):
			breaks.append(a.get_slice("=", 1))
	conf = Mods.rules.get(RULE, {})
	roads = conf.get("roads", {})


func on() -> bool:
	return breaks.has("rule") or bool(Rules.get_value(RULE, true))


## Metres from the map's edge, inward (below 0: outside it).
func edge_dist(p: Vector3) -> float:
	return minf(minf(p.x - edge.position.x, edge.end.x - p.x), minf(p.z - edge.position.y, edge.end.y - p.z))


func _physics_process(_delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or not main.get("in_game") or main.get("players") == null:
		return
	if not is_same(_map_for, main.map):
		_find_sites(main)
	stats["steps"] += 1
	var near := float(conf.get("near", 120.0)) + (float(conf.get("wake_margin", 30.0)) if awake else 0.0)
	var want := false
	if on():
		for p: Node3D in main.players.get_children():
			if edge_dist(p.global_position) <= near:
				want = true
				break
	if breaks.has("idle"):
		want = true
	if want != awake:
		awake = want
		for s: Dictionary in sites:
			if awake:
				_build(main, s)
			else:
				_free(s)
	if not awake:
		return
	stats["awake_steps"] += 1
	if multiplayer.is_server():
		_spikes(main)


## The map's edge, and each shut road's place on it.
func _find_sites(main: Node) -> void:
	for s: Dictionary in sites:
		_free(s)
	sites.clear()
	awake = false
	_map_for = main.map
	var m: Dictionary = main.map
	var cs := float(m.get("cell_size", 100))
	if m.get("extent") is Array:
		var e: Array = m["extent"]
		edge = Rect2((float(e[0]) - 0.5) * cs, (float(e[1]) - 0.5) * cs, (float(e[2]) - float(e[0]) + 1.0) * cs, (float(e[3]) - float(e[1]) + 1.0) * cs)
	elif m.get("grid") is Dictionary:
		var g: Dictionary = m["grid"]
		var rows: Array = g.get("rows", [])
		var o: Array = g.get("origin", [0, 0])
		var wide := 0
		for r in rows:
			wide = maxi(wide, str(r).length())
		edge = Rect2((float(o[0]) - 0.5) * cs, (float(o[1]) - 0.5) * cs, wide * cs, rows.size() * cs)
	for w in m.get("ways", []):
		var run: Array = w.get("run", [])
		if run.size() < 2:
			continue
		for from_end in [true, false]:
			var pts: Array = []
			for q in run:
				pts.append(Vector3(float(q[0]), float(q[2]) if q.size() > 2 else NAN, float(q[1])))
			if not from_end:
				pts.reverse()
			if edge_dist(_flat(pts[0])) > float(roads.get("end_within", 150.0)):
				continue
			var strip = _along(pts, float(roads.get("spike_in", 100.0)))
			var bar = _along(pts, float(roads.get("barrier_in", 88.0)))
			if strip == null or bar == null:
				continue
			var widths: Dictionary = roads.get("wide", {})
			sites.append({"at": strip[0], "out": strip[1], "bar_at": bar[0], "kind": str(w.get("kind", "")),
				"wide": float(widths.get(str(w.get("kind", "")), widths.get("other", 12.0))), "node": null, "prev": {}})


func _flat(p: Vector3) -> Vector3:
	return Vector3(p.x, 0.0, p.z)


## From the end of the way (pts[0], at the edge) inward: where it is `metres` in from the edge, and the way out
## there (flat, towards the end). Null if the way never gets so far in.
func _along(pts: Array, metres: float):
	for i in range(pts.size() - 1):
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var da := edge_dist(_flat(a))
		var db := edge_dist(_flat(b))
		if da < metres and db >= metres:
			var t := (metres - da) / maxf(0.001, db - da)
			var at := a.lerp(b, t) if not is_nan(a.y) and not is_nan(b.y) else _flat(a).lerp(_flat(b), t)
			if is_nan(a.y) or is_nan(b.y):
				at.y = NAN
			return [at, _flat(a - b).normalized()]
	return null


func _build(main: Node, s: Dictionary) -> void:
	if s["node"] != null:
		return
	var at: Vector3 = s["at"]
	if is_nan(at.y):
		at.y = main.ground(Vector3(at.x, 0.0, at.z)).y
	s["at"] = at
	var bar: Vector3 = s["bar_at"]
	if is_nan(bar.y):
		bar.y = main.ground(Vector3(bar.x, 0.0, bar.z)).y
	s["bar_at"] = bar
	var root := Node3D.new()
	root.name = "PerimeterRoad"
	main.world.add_child(root)
	var out: Vector3 = s["out"]
	var basis := Basis.looking_at(out, Vector3.UP)        # -z out, x across
	var wide: float = s["wide"]
	var depth := float(roads.get("depth", 0.9))
	_box(root, Transform3D(basis, at + Vector3.UP * 0.03), Vector3(wide, 0.06, depth), Color(str(roads.get("strip_color", "#1c1d20"))))
	var teeth := Color(str(roads.get("teeth_color", "#b8bcc2")))
	for i in 2:
		_box(root, Transform3D(basis, at + basis.z * (depth * (0.25 if i == 0 else -0.25)) + Vector3.UP * 0.09), Vector3(wide, 0.06, 0.08), teeth)
	var body := StaticBody3D.new()
	body.name = "Barrier"
	var high := float(roads.get("barrier_high", 1.3))
	var thick := float(roads.get("barrier_thick", 0.7))
	body.transform = Transform3D(basis, bar + Vector3.UP * high * 0.5)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(wide, high, thick)
	shape.shape = box
	body.add_child(shape)
	root.add_child(body)
	var colours: Array = roads.get("barrier_colors", ["#c8202a", "#eeeeea"])
	var bands := maxi(1, int(roads.get("barrier_bands", 8)))
	for i in bands:
		var x := -wide * 0.5 + wide * (i + 0.5) / bands
		_box(body, Transform3D(Basis(), Vector3(x, 0.0, 0.0)), Vector3(wide / bands, high, thick), Color(str(colours[i % colours.size()])))
	s["node"] = root
	stats["built"] += 1


func _box(parent: Node3D, xf: Transform3D, size: Vector3, colour: Color) -> void:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mesh.material = mat
	mi.mesh = mesh
	mi.transform = xf
	parent.add_child(mi)


func _free(s: Dictionary) -> void:
	if s["node"] != null and is_instance_valid(s["node"]):
		s["node"].queue_free()
		stats["freed"] += 1
	s["node"] = null
	s["prev"] = {}


## Host: a vehicle's wheels over a strip.
func _spikes(main: Node) -> void:
	var low := float(roads.get("low", 1.6))
	for s: Dictionary in sites:
		if s["node"] == null:
			continue
		var at: Vector3 = s["at"]
		var out: Vector3 = s["out"]
		var across := Vector3.UP.cross(out)
		var half: float = float(s["wide"]) * 0.5
		var prev: Dictionary = s["prev"]
		for v in main.entities.get_children():
			if not (v is VehicleBody3D) or v.get("tyres") == null:
				continue
			var d: Vector3 = v.global_position - at
			if absf(d.x) > 80.0 or absf(d.z) > 80.0:
				prev.erase(v.get_instance_id())
				continue
			var along := d.dot(out)
			var key: int = v.get_instance_id()
			var was = prev.get(key)
			prev[key] = along
			if absf(d.dot(across)) > half or absf(d.y) > low:
				continue
			var depth := float(roads.get("depth", 0.9)) * 0.5
			var over := absf(along) <= depth or (was != null and signf(float(was)) != signf(along))
			if over:
				_spike(v)


func _spike(v: Node) -> void:
	var share := float(roads.get("tyres", 0.22))
	if float(v.tyres) <= share:
		return
	stats["spiked"] += 1
	if not breaks.has("grip"):
		v.tyres = share
	var who := int(v.get("driver_id"))
	var cops: Node = Hooks.get_node_or_null("base_police")
	if who > 0 and cops != null and not breaks.has("heat"):
		cops.raise_rungs(who, int(roads.get("rungs", 2)), int(roads.get("least_rung", 3)), str(roads.get("charge", "")))
		stats["raised"] += 1
	Hooks.emit("perimeter_spiked", {"vehicle": v, "by": who})
