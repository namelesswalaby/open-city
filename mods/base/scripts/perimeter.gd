extends Node
## The perimeter (item 481; walaby, 2026-12-11 12:44, docs/org/ideas.md: "No idle border guards; triggers only near
## the map edge", "Toggleable via game rule"). The map's edge is shut. Every number is in
## mods/base/rules/perimeter.json, the rule "base:perimeter" (on by default).
##
## Edge actions sleep until a player is within "near". The west approach streams its scenery
## further out so the advance sign, decks and barrier are visible before the turn (557).
##
## Piece 1, roads. Where one of the map's ways ends within roads.end_within of the edge, a closed barrier
## (roads.barrier_in metres in from the edge, along the way) and a spike strip before it (roads.spike_in) are put
## across it. They are made on every machine from the map alone while a player is near, so a guest's own car (which
## it predicts) meets the same barrier with no message; the host decides what the strip does: a vehicle whose
## wheels cross it has its tyres' share of grip (core/vehicle.gd `tyres`, shared) set to roads.tyres, and its
## driver's heat goes up roads.rungs rungs, to at least roads.least_rung (police.gd raise_rungs).
##
## Piece 2, the treeline (item 486): land off the road, on the stretches of edge in "treeline". A player within its
## warn_at is warned on their own machine (a toast, from the map alone, no message); within rush_at for its "after"
## seconds the host sends "count" people of the kind "npc" out of the trees, between the player and the edge, after
## that player alone, hand to hand. They are freed when that player is dead or back past back_at, or it all sleeps.
##
## Piece 3, the beam (item 487): at sea and in the air. A boat (one shore, the rule's "beam" "kinds" "sea") or an
## aircraft (every side, "air") within lock_at of the edge is locked by the host and drawn "pull" metres back in.
## A boat is turned back along the water (the rule's "beam" "sea"): slowed and brought round over a second or two, never drawn
## where the water is too shallow to float it, slowly when nobody is aboard, and whoever is aboard is told why.
## The host shares what it holds (Net.share "beam"); every machine shows the Planetary ship over each craft held,
## its beam and its hum; the machine that moves the craft (the host, or a guest for its own) draws it in, so a
## guest's own boat, which it predicts, goes the same way the host's copy does.
##
## Made faults (tools/perimeter.gd): --perimeter-break=edges (a boat is held at one strip of the east side alone, as before Iteration 1052), =grip (the strip leaves the tyres whole), =heat (it brings no
## police), =idle (it is all made whether anyone is near or not), =rule (the rule's off is not heard), =warn (the
## treeline warns nobody), =rush (nobody comes out of the trees), =linger (they are never called off), =beam (no
## craft is locked), =pull (a craft locked is not drawn in), =hum (the beam is silent).

const Buoyancy := preload("res://core/buoyancy.gd")
const RULE := "base:perimeter"
const LEAN_ON := 1.0               # m/s (_draw_boat)
const WestCut := preload("res://mods/base/ways/west_cut.gd")
const WestForest := preload("res://mods/base/ways/west_forest.gd")
const EdgeForest := preload("res://mods/base/ways/edge_forest.gd")

var belt: EdgeForest
var west: Dictionary = {}
var approach: WestCut
var forest: WestForest

var conf: Dictionary = {}
var roads: Dictionary = {}
var edge := Rect2()                # the map's edge, in metres (x, z)
var sites: Array = []              # one a shut road: {at, out, wide, bar_at, node, prev: {vehicle id: along}}
var awake := false
var stats := {"steps": 0, "awake_steps": 0, "built": 0, "freed": 0, "spiked": 0, "raised": 0, "warned": 0, "rushes": 0, "sent": 0, "called_off": 0}
var tree: Dictionary = {}          # the rule's "treeline"
var rushes: Dictionary = {}        # host: peer -> the people sent after them out of the trees
var _past: Dictionary = {}         # host: peer -> seconds they have been within rush_at
var _warn_next := 0.0              # this machine: when its own player may be warned again (seconds)
var said := ""                     # this machine: the last warning shown (for tools)
var rushed: Dictionary = {}        # host: peer -> how many were sent after them the last time (for tools)
var breaks: Array = []         # made faults, any of them at once (tools/perimeter.gd)
var _map_for = null                # the map dictionary the sites were found in
var beam: Dictionary = {}          # the rule's "beam"
var held: Dictionary = {}          # every machine: what the host says is held, craft path -> {to, y, kind, at}
var _holds: Dictionary = {}        # host: the same, with when each was locked (seconds)
var _free_until: Dictionary = {}   # host: craft path -> not locked again before (seconds)
var _left: Dictionary = {}         # host: a boat let go of within the line (its water ends there) -> how far in: not held again till it goes further out
var _hold_n := 0                   # host: the holds so far, one number each
var _tow := {}                     # this machine: craft path -> [the hold, the way over the water the beam gave the boat in the last step]
var _told := {}                    # this machine: craft path -> the hold its own player has been told of
var _shows: Dictionary = {}        # every machine: craft path -> its ship, beam and hum
var beam_seen := {"shown": 0, "hums": 0, "drawn_steps": 0}     # this machine (for tools)


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--perimeter-break="):
			breaks.append(a.get_slice("=", 1))
	conf = Mods.rules.get(RULE, {})
	roads = conf.get("roads", {})
	tree = conf.get("treeline", {})
	beam = conf.get("beam", {})
	if breaks.has("edges"):        # made fault: the sea's stretch as it was before Iteration 1052, a strip of the east side alone
		beam = beam.duplicate(true)
		beam["kinds"]["sea"]["stretches"] = [{"side": "east", "from": -3500.0, "to": -3300.0}]
	Net.shared_changed.connect(_on_shared)


func on() -> bool:
	return breaks.has("rule") or bool(Rules.get_value(RULE, true))


## Metres from the map's edge, inward (below 0: outside it).
func edge_dist(p: Vector3) -> float:
	return minf(minf(p.x - edge.position.x, edge.end.x - p.x), minf(p.z - edge.position.y, edge.end.y - p.z))


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or not main.get("in_game") or main.get("players") == null:
		return
	if not is_same(_map_for, main.map):
		_find_sites(main)
	stats["steps"] += 1
	if not held.is_empty():
		_draw()
	var near := float(conf.get("near", 120.0)) + (float(conf.get("wake_margin", 30.0)) if awake else 0.0)
	var want := false
	var show_west := false
	var enabled := on()
	# The wood belongs to the region, including when the road is open in sandbox.
	if not west.is_empty():
		_stream_wood(main)
		belt.follow(main.players)
	if not west.is_empty() and west.diverted != enabled:
		west.diverted = enabled
		for segment in west.detour:
			if enabled:
				main.city.traffic_closures[segment] = true
			else:
				main.city.traffic_closures.erase(segment)
	if enabled:
		for p: Node3D in main.players.get_children():
			if edge_dist(p.global_position) <= near:
				want = true
			if not west.is_empty() and absf(p.global_position.x - west.bar_at.x) < 2550.0 and absf(p.global_position.z - west.bar_at.z) < 1200.0:
				show_west = true
				if absf(p.global_position.x - west.at.x) < near and absf(p.global_position.z - west.at.z) < near:
					want = true
	if show_west:
		if not is_instance_valid(approach):
			approach = WestCut.new()
			main.world.add_child(approach)
			approach.build(main.city, conf.west_cut, west)
			_build(main, west)
		approach.sync_road()
	elif is_instance_valid(approach):
		_clear_west()
	if breaks.has("idle"):
		want = true
	if want != awake:
		awake = want
		for s: Dictionary in sites:
			if is_same(s, west):
				continue
			if awake:
				_build(main, s)
			else:
				_free(s)
		if not awake:
			for peer in rushes.keys():
				_call_off(peer)
			_past.clear()
			if multiplayer.is_server() and not _holds.is_empty():
				_holds.clear()
				_share_holds()
	if not awake:
		return
	stats["awake_steps"] += 1
	_warn(main)
	if multiplayer.is_server():
		_spikes(main)
		_treeline(main, delta)
		_lock(main)


func _stream_wood(main: Node) -> void:
	var reach := 3000.0 if is_instance_valid(forest) else 2700.0
	for p: Node3D in main.players.get_children():
		var pos := Vector2(p.global_position.x, p.global_position.z)
		if WestForest.SITE.grow(reach).has_point(pos):
			if not is_instance_valid(forest):
				forest = WestForest.new()
				main.world.add_child(forest)
				forest.begin(main.city, conf.west_cut, pos)
			return
	if is_instance_valid(forest):
		forest.queue_free()
		forest = null


func _clear_west() -> void:
	if is_instance_valid(approach):
		approach.restore_road()
		approach.queue_free()
		approach = null
	if not west.is_empty():
		_free(west)


## The map's edge, and each shut road's place on it.
func _find_sites(main: Node) -> void:
	_clear_west()
	if is_instance_valid(belt):
		belt.queue_free()
		belt = null
	if is_instance_valid(forest):
		forest.queue_free()
		forest = null
	for segment in west.get("detour", {}):
		main.city.traffic_closures.erase(segment)
	west = {}
	var cut: Dictionary = conf.get("west_cut", {})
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
			# A04 chainage starts at the pavement, 50 m inside the region's outer cell edge.
			var special: bool = from_end and main.map_id == cut.get("map") and w.get("name") == cut.get("way") and run[0] == cut.get("start")
			var offset := edge_dist(_flat(pts[0])) if special else 0.0
			var strip = _along(pts, offset + float(roads.get("spike_in", 100.0)))
			var bar = _along(pts, offset + float(roads.get("barrier_in", 88.0)))
			if strip == null or bar == null:
				continue
			var widths: Dictionary = roads.get("wide", {})
			sites.append({"at": strip[0], "out": strip[1], "bar_at": bar[0], "kind": str(w.get("kind", "")),
				"wide": float(widths.get(str(w.get("kind", "")), widths.get("other", 12.0))), "node": null, "prev": {}})
			if special:
				west = sites.back()
				west.wide = 31.0
	if not west.is_empty():
		belt = EdgeForest.new()
		main.world.add_child(belt)
		belt.begin(main.city)
		west.detour = WestCut.detour(main.city.ways.list, cut)
		west.diverted = false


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
	s["node"] = root
	stats["built"] += 1
	if is_same(s, west):
		approach.barricades(body, box.size)
		return
	var colours: Array = roads.get("barrier_colors", ["#c8202a", "#eeeeea"])
	var bands := maxi(1, int(roads.get("barrier_bands", 8)))
	for i in bands:
		var x := -wide * 0.5 + wide * (i + 0.5) / bands
		_box(body, Transform3D(Basis(), Vector3(x, 0.0, 0.0)), Vector3(wide / bands, high, thick), Color(str(colours[i % colours.size()])))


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


## Where a point is on the treeline: {"in": metres in from the stretch's side, "out": the way to the edge (flat)},
## or {} when it is on no stretch, or near a shut road (the road's barrier guards that place).
func tree_where(p: Vector3) -> Dictionary:
	var best := where_on(p, tree.get("stretches", []))
	if best.is_empty():
		return best
	var clear := float(tree.get("road_clear", 60.0))
	for s: Dictionary in sites:
		var a: Vector3 = s["at"]
		if Vector2(p.x - a.x, p.z - a.z).length() < clear + float(s["wide"]) * 0.5:
			return {}
	return best


## Where a point is on a list of stretches of edge (each a side and its span along it): {"in": metres in from the
## nearest such side (below 0: past it), "out": the way to that edge (flat)}, or {} when it is on none.
func where_on(p: Vector3, stretches: Array) -> Dictionary:
	var best := {}
	for st in stretches:
		var side := str(st.get("side", ""))
		var along := p.x if side == "north" or side == "south" else p.z
		if along < float(st.get("from", 0.0)) or along > float(st.get("to", 0.0)):
			continue
		var d := INF
		var out := Vector3.ZERO
		match side:
			"north":
				d = p.z - edge.position.y
				out = Vector3.FORWARD
			"south":
				d = edge.end.y - p.z
				out = Vector3.BACK
			"west":
				d = p.x - edge.position.x
				out = Vector3.LEFT
			"east":
				d = edge.end.x - p.x
				out = Vector3.RIGHT
		if d < float(best.get("in", INF)):
			best = {"in": d, "out": out}
	return best


## This machine's own player, at the treeline: the warning.
func _warn(main: Node) -> void:
	var me: Node3D = main.local_player()
	if me == null or bool(me.get("dead")) or breaks.has("warn"):
		return
	var w := tree_where(me.global_position)
	var now := Time.get_ticks_msec() / 1000.0
	if w.is_empty() or float(w["in"]) > float(tree.get("warn_at", 110.0)) or now < _warn_next:
		return
	_warn_next = now + float(tree.get("warn_every", 4.0))
	stats["warned"] += 1
	said = str(tree.get("warning", ""))
	if main.has_method("toast"):
		main.toast(str(tree.get("warning", "")))
	Hooks.emit("perimeter_warned", {"in": w["in"]})


## Host: who has gone on past the warning, and whom to call off.
func _treeline(main: Node, delta: float) -> void:
	for peer in rushes.keys():
		if main.players.get_node_or_null(str(peer)) == null:
			_call_off(peer)
	for p: Node3D in main.players.get_children():
		var pid := int(p.peer_id)
		var w := tree_where(p.global_position)
		var depth := float(w.get("in", INF))
		if rushes.has(pid):
			if (bool(p.dead) or depth > float(tree.get("back_at", 115.0))) and not breaks.has("linger"):
				_call_off(pid)
			else:
				for o in rushes[pid]:
					if is_instance_valid(o) and not o.dead and o.angry < 60.0:
						o.go_after(pid, 600.0)
			continue
		if bool(p.dead) or depth > float(tree.get("rush_at", 90.0)):
			_past.erase(pid)
			continue
		_past[pid] = float(_past.get(pid, 0.0)) + delta
		if float(_past[pid]) >= float(tree.get("after", 1.0)):
			_rush(main, p, w)


## Host: out of the trees, between the player and the edge, after them.
func _rush(main: Node, p: Node3D, w: Dictionary) -> void:
	var pid := int(p.peer_id)
	_past.erase(pid)
	var out: Vector3 = w["out"]
	var across := Vector3.UP.cross(out)
	var back := minf(float(tree.get("come_from", 35.0)), maxf(0.0, float(w["in"]) - float(tree.get("least_in", 4.0))))
	var n := int(tree.get("count", 4))
	var spread := float(tree.get("spread", 6.0))
	var sent: Array = []
	for i in (0 if breaks.has("rush") else n):
		var at: Vector3 = p.global_position + out * back + across * ((i - (n - 1) * 0.5) * spread)
		at = main.ground(Vector3(at.x, 0.0, at.z)) + Vector3.UP * 1.0
		var o: Node = main.spawn_entity({"id": str(tree.get("npc", "base:treeline_sentinel")), "xform": Transform3D(Basis.looking_at(-out, Vector3.UP), at),
			"transient": true, "fighter": true, "pick": randi() % 100000})
		if o == null:
			continue
		o.set_meta("perimeter_rush", pid)
		o.hold_fire = false
		o.go_after(pid, 600.0)
		sent.append(o)
	rushes[pid] = sent
	rushed[pid] = sent.size()
	stats["rushes"] += 1
	stats["sent"] += sent.size()
	Hooks.emit("perimeter_rush", {"peer": pid, "npcs": sent})


func _call_off(peer) -> void:
	for o in rushes.get(peer, []):
		if is_instance_valid(o) and not o.is_queued_for_deletion():
			o.queue_free()
	rushes.erase(peer)
	stats["called_off"] += 1


## A craft's kind for the beam: "sea" (its file has "boat"), "air" ("flight"), or "".
func craft_kind(v: Node) -> String:
	if not (v is VehicleBody3D) or v.get("boat") == null:
		return ""
	if not (v.boat as Dictionary).is_empty():
		return "sea"
	if not (v.fly as Dictionary).is_empty():
		return "air"
	return ""


## Host: a boat or an aircraft at the edge is locked; one drawn in far enough (or held too long) is let go.
func _lock(main: Node) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	var kinds: Dictionary = beam.get("kinds", {})
	var changed := false
	for path in _holds.keys():
		var h: Dictionary = _holds[path]
		var v := get_node_or_null(NodePath(path)) as Node3D
		var to: Vector3 = h["to"]
		var done := v == null or v.is_queued_for_deletion() or now - float(h["since"]) > float(beam.get("most", 25.0))
		if not done and Vector2(v.global_position.x - to.x, v.global_position.z - to.z).length() <= float(beam.get("let_go", 3.0)):
			done = true
		if done:
			_holds.erase(path)
			if h["kind"] == "sea":        # (no rest for a boat: turned straight back at the edge, it meets the same again)
				if v != null:
					_left[path] = maxf(edge_dist(v.global_position), float(_left.get(path, -INF)))
			else:
				_free_until[path] = now + float(beam.get("free_for", 3.0))
			stats["let_go"] = int(stats.get("let_go", 0)) + 1
			changed = true
		elif h["kind"] == "sea" and h["manned"] != _manned(main, v):
			h["manned"] = not h["manned"]
			changed = true
	if not breaks.has("beam"):
		for v in main.entities.get_children():
			var kind := craft_kind(v)
			if kind == "" or not (kinds.get(kind) is Dictionary) or v.is_queued_for_deletion() or bool(v.get("wrecked")):
				continue
			var path := str(v.get_path())
			if _holds.has(path) or now < float(_free_until.get(path, 0.0)):
				continue
			var w := where_on(v.global_position, kinds[kind].get("stretches", []))
			if w.is_empty() or float(w["in"]) > float(beam.get("lock_at", 15.0)):
				_left.erase(path)
				continue
			var p: Vector3 = v.global_position
			var to: Vector3 = p - Vector3(w["out"]) * float(beam.get("pull", 150.0))
			if kind == "sea":
				if edge_dist(p) > float(_left.get(path, INF)) - 2.0 or not _floats(main, v, p):
					continue
				to = _way_home(main, v, p, w)
			_hold_n += 1
			_holds[path] = {"to": Vector3(to.x, 0.0, to.z), "y": p.y if kind == "air" else NAN, "kind": kind, "at": p, "since": now,
				"manned": kind != "sea" or _manned(main, v), "n": _hold_n}
			stats["locked"] = int(stats.get("locked", 0)) + 1
			var by := "locked_%d" % int(v.get("driver_id"))
			stats[by] = int(stats.get(by, 0)) + 1
			changed = true
			Hooks.emit("perimeter_beam", {"vehicle": v, "kind": kind, "by": int(v.get("driver_id"))})
	if changed:
		_share_holds()


## Host: whether a boat has somebody aboard: at the wheel (the game too), in a seat or on its deck.
func _manned(main: Node, v: Node) -> bool:
	if int(v.driver_id) != 0 or bool(v.autopilot) or Array(v.riders).any(func(r): return r != 0):
		return true
	return main.players.get_children().any(func(p): return p.aboard == String(v.name))


## Whether there is water enough at a place for a boat to float with "water_under" metres to spare.
func _floats(main: Node, v: Node, at: Vector3) -> bool:
	var w: Vector2 = Buoyancy.water(main.city, at.x, at.z)
	return w.x != -INF and w.x - w.y >= float(v.boat.get("draft", 0.3)) + float(beam.get("sea", {}).get("water_under", 0.5))


## Host: where a boat held at `p` is drawn to: "pull" metres straight in, or as far as there is water to float it, "off_shore"
## metres short of the shallows if that is still "clear" metres inside the line. Where the water straight in ends sooner than
## that, the way nearest to straight in along which it does not; where there is none, as far in as the water goes.
func _way_home(main: Node, v: Node, p: Vector3, w: Dictionary) -> Vector3:
	var sea: Dictionary = beam.get("sea", {})
	var pull := float(beam.get("pull", 150.0))
	var home := float(beam.get("lock_at", 15.0)) + float(sea.get("clear", 10.0))
	var half: float = float(v.body_size.z) * 0.5 + 2.0
	var best := p
	var most := -INF
	for turn: float in [0.0, 25.0, -25.0, 50.0, -50.0, 75.0, -75.0]:
		var way := (-Vector3(w["out"])).rotated(Vector3.UP, deg_to_rad(turn))
		var far := 0.0
		while far < pull and _floats(main, v, p + way * (far + half)):
			far += 2.0
		far = minf(far, pull)
		var gain := cos(deg_to_rad(turn))
		if far < pull:
			far = maxf(far - float(sea.get("off_shore", 15.0)), minf(far, (home - float(w["in"])) / gain))
		if float(w["in"]) + far * gain >= home - 0.1:
			return p + way * far
		if float(w["in"]) + far * gain > most:
			most = float(w["in"]) + far * gain
			best = p + way * far
	return best


func _share_holds() -> void:
	var out := {}
	for path in _holds:
		var h: Dictionary = _holds[path]
		out[path] = {"to": h["to"], "y": h["y"], "kind": h["kind"], "at": h["at"], "manned": h["manned"], "n": h["n"]}
	Net.share("beam", out)


func _on_shared(key: String, value) -> void:
	if key != "beam" or not (value is Dictionary):
		return
	held = value
	for path in _shows.keys():
		if not held.has(path):
			if is_instance_valid(_shows[path]):
				_shows[path].queue_free()
			_shows.erase(path)
			_tow.erase(path)
			_told.erase(path)
	var main := get_tree().current_scene
	if main == null or main.get("world") == null:
		return
	for path in held:
		if not _shows.has(path):
			_shows[path] = _show_beam(main)


## The ship over a held craft, its beam down to it and its hum (every machine). Plain shapes: no model.
func _show_beam(main: Node) -> Node3D:
	var root := Node3D.new()
	root.name = "PerimeterBeam"
	root.top_level = true
	main.world.add_child(root)
	var high := float(beam.get("ship_high", 45.0))
	var wide := float(beam.get("ship_wide", 26.0))
	var thick := float(beam.get("ship_thick", 4.0))
	var ray := float(beam.get("beam_wide", 7.0)) * 0.5
	var hull := StandardMaterial3D.new()
	hull.albedo_color = Color(str(beam.get("ship_color", "#2a2f3a")))
	hull.metallic = 0.7
	_disc(root, "Ship", wide * 0.3, wide * 0.5, thick, high, hull)
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color(str(beam.get("lamp_color", "#9fe8ff")))
	_disc(root, "Lamp", ray, ray, 0.3, high - thick * 0.5 - 0.1, glow)
	var see := StandardMaterial3D.new()
	see.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	see.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	see.cull_mode = BaseMaterial3D.CULL_DISABLED
	see.albedo_color = Color(str(beam.get("beam_color", "#8fe3ff55")))
	var col := _disc(root, "Beam", ray, ray * 1.2, high, high * 0.5, see)
	col.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(col.mesh as CylinderMesh).cap_top = false
	(col.mesh as CylinderMesh).cap_bottom = false
	var hum := AudioStreamPlayer3D.new()
	hum.name = "Hum"
	if not breaks.has("hum"):
		hum.stream = Mods.sound(Mods.dir_of("base").path_join(str(beam.get("hum", "sounds/beam_hum.wav"))))
	hum.unit_size = float(beam.get("loudness", 20.0))
	hum.max_distance = float(beam.get("hum_reach", 300.0))
	hum.bus = "Effects"                        # (never Master, which only the first slider turns down: tools/options.gd)
	root.add_child(hum)
	if hum.stream != null:
		hum.finished.connect(hum.play)         # (again and again while held)
		hum.play()
		beam_seen["hums"] += 1
	beam_seen["shown"] += 1
	return root


func _disc(parent: Node3D, called: String, top: float, bottom: float, high: float, y: float, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = called
	var mesh := CylinderMesh.new()
	mesh.top_radius = top
	mesh.bottom_radius = bottom
	mesh.height = high
	mesh.material = mat
	mi.mesh = mesh
	mi.position = Vector3.UP * y
	parent.add_child(mi)
	return mi


## Every machine: each held craft's ship and beam follow it; the craft is drawn in where this machine moves it.
func _draw() -> void:
	var speed := float(beam.get("speed", 14.0))
	for path in held:
		var v := get_node_or_null(NodePath(path)) as VehicleBody3D
		if v == null:
			continue
		var show = _shows.get(path)
		if show != null and is_instance_valid(show):
			show.global_position = v.global_position
		if held[path]["kind"] == "sea":
			_tell(path, v)
		if not (multiplayer.is_server() or bool(v.get("predicting"))) or breaks.has("pull"):
			continue
		var h: Dictionary = held[path]
		var to: Vector3 = h["to"]
		var flat := Vector3(to.x - v.global_position.x, 0.0, to.z - v.global_position.z)
		if h["kind"] == "sea":
			_draw_boat(path, v, flat, bool(h["manned"]))
			beam_seen["drawn_steps"] += 1
			continue
		var go := flat.normalized() * minf(speed, flat.length() * 2.0)
		var y := float(h["y"])
		go.y = v.linear_velocity.y if is_nan(y) else clampf((y - v.global_position.y) * 2.0, -speed, speed)
		v.linear_velocity = go
		v.angular_velocity *= 0.5
		beam_seen["drawn_steps"] += 1


## This machine's own player, aboard a boat that is held: told why, once a hold.
func _tell(path: String, v: Node) -> void:
	var main := get_tree().current_scene
	var me: Node3D = main.local_player()
	var line := str(beam.get("sea", {}).get("line", ""))
	if me == null or line == "" or _told.get(path, 0) == held[path]["n"] or bool(me.get("dead")):
		return
	if me.vehicle != v and v.seat_of(int(me.peer_id)) < 0 and me.aboard != String(v.name):
		return
	_told[path] = held[path]["n"]
	said = line
	main.tell(line)


## A held boat, one step: its way over the water is slowed and turned towards home by "turn" metres a second every second (more,
## if it would pass the edge first), and with somebody aboard its bow comes round to it at "bow" degrees a second, so that it is
## let go of heading in. Its height, lean and trim are the water's own.
## Its engine and whatever pushes it do not count against the beam (it goes on from the way it gave the boat itself), but a boat
## stopped by something is only leant on: the beam asks for no more than LEAN_ON over the speed it has.
func _draw_boat(path: String, v: VehicleBody3D, flat: Vector3, manned: bool) -> void:
	var sea: Dictionary = beam.get("sea", {})
	var step := get_physics_process_delta_time()
	var way := flat.normalized()
	var now := Vector3(v.linear_velocity.x, 0.0, v.linear_velocity.z)
	var last: Array = _tow.get(path, [])
	if not last.is_empty() and last[0] == held[path]["n"]:
		now += (Vector3(last[1]) - now).limit_length(LEAN_ON)
	var top := float(beam.get("speed", 14.0)) if manned else float(sea.get("empty_speed", 3.0))
	var turn := float(sea.get("turn", 14.0))
	var off := -now.dot(way)
	if off > 0.0:
		turn = maxf(turn, off * off / (2.0 * maxf(edge_dist(v.global_position) - 3.0, 1.0)))
	now = now.move_toward(way * minf(top, flat.length() * 2.0), turn * step)
	_tow[path] = [held[path]["n"], now]
	v.linear_velocity = Vector3(now.x, v.linear_velocity.y, now.z)
	if not manned or flat.length() < 5.0:
		return
	var bow := -v.global_basis.z
	var about := Vector3(bow.x, 0.0, bow.z).signed_angle_to(way, Vector3.UP)
	if absf(about) > 2.8 and absf(v.angular_velocity.y) > 0.01:
		about = absf(about) * signf(v.angular_velocity.y)      # (stern on: the way it already swings)
	var rate := deg_to_rad(float(sea.get("bow", 75.0)))
	v.angular_velocity.y = move_toward(v.angular_velocity.y, clampf(about * 2.0, -rate, rate), rate * 2.0 * step)
