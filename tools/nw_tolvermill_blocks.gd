extends "res://tools/oxgate_main.gd"
## Check: Tolvermill, Wend County Layer 1 (tools/make_nw_tolvermill.py, docs/towns/nw_tolvermill_blocks.md), in the
## real game on the squares the city builds:
##   N0 its 22 squares and the mill's are on the map, and everything each scene puts under Buildings stands;
##   N1 every public building, both wharf shops and a home in [-61,-69] and [-62,-67] are walked into;
##   N2 the bollards at both ends of the covered bridge stop a sedan's box and let a person between them;
##   N3 the four named roads are clear of anything solid for a pickup, square by square;
##   N4 Launch 2 and the fairground's piers: the water 4 m deep or more, the decks 1 m or less over it, the ramp and
##      gangways walked from the bank with no step over STEP, boats afloat at the berths, the channel out clear;
##   N5 the midway is flat (2 % at most);
##   N6 the church clock stands 4 minutes fast, and the flour counter answers.
##     godot --headless --path . tools/nw_tolvermill_blocks.tscn -- --solo --map=base:region
## --only=62_69,64_66 for those squares alone (not the whole check). Ends with NW_TOLVERMILL_BLOCKS: PASS or FAIL.
## To see it fail: --break=missing (a church's name it looks for is not there, N0), shut (a pane across the church's door, N1),
## bollards (taken out, N2), post (a post on Main Street, N3), step (a block on the launch's gangway, N4), ford (a sill
## across the channel, N4), slope (a sample of the midway read 0.3 m high, N5), clock (set right, N6), flour (no offer, N6),
## float (the benches lifted 1 m, N6).

const ENTER := {"64_66": ["Wharf_Bait", "Wharf_Tap"], "62_69": ["Church", "School"], "61_69": ["Home"],
	"63_68": ["Store", "PostOffice"], "62_68": ["Cafe", "TownshipHall"], "61_68": ["Clinic"], "62_67": ["Home1", "Home2"]}
const ONE_OF := ["62_67"]           # (one enterable home is what was asked there, not both)
const ROADS := ["mill_town_street_ew", "mill_town_street_ns", "mill_town_link", "mill_town_bridge"]


func _say(ok: bool, what: String) -> void:
	print("NW_TOLVERMILL_BLOCKS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## The highest solid under p, looking from `up` above it down to `down` below.
func _ray(p: Vector3, up: float, down: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p + Vector3.DOWN * down, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


## The floor along a straight walk from a to b (their heights the first guess and the last), every 10 cm, each looked
## for from just above the one before: [the highest step, metres with no floor, the last height].
func _walk(a: Vector3, b: Vector3) -> Array:
	var n := maxi(1, int(Vector2(a.x, a.z).distance_to(Vector2(b.x, b.z)) / 0.1))
	var last := _ray(a, 1.0, 3.0)
	var most := 0.0
	var gone := 0.0
	for i in range(1, n + 1):
		var p := a.lerp(b, float(i) / n)
		var y := _ray(Vector3(p.x, last, p.z), 1.0, 2.0)
		if y == -INF:
			gone += 0.1
			continue
		if OS.get_cmdline_user_args().has("--profile") and absf(y - last) > STEP:
			print("PROFILE step at %.1f, %.1f: %.2f to %.2f" % [p.x, p.z, last, y])
		most = maxf(most, absf(y - last))
		last = y
	return [most, gone, last]


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	for c: Dictionary in map["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if (nm.begins_with("nw_") and not nm.begins_with("nw_outcrop_") and not nm.begins_with("nw_rural_")) or nm == "mill_falls":      # (not the county's other layers)
			var key := nm.trim_prefix("nw_") if nm != "mill_falls" else "64_67"
			squares[key] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only = Array(a.get_slice("=", 1).split(","))
	_say(squares.size() == 23, "N0 %d of Tolvermill's 23 squares are on the map" % squares.size())
	var roads: Array = map["ways"].filter(func(w): return w["name"] in ROADS)
	var road_bad: Array = []
	var road_checked := 0
	var keys: Array = squares.keys()
	keys.sort()
	if not only.is_empty():
		keys = keys.filter(func(k): return k in only)
	for key: String in keys:
		var k: Vector2i = squares[key]
		var began := Time.get_ticks_msec()
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 6.0
		me.velocity = Vector3.ZERO
		var t := 0.0
		while t < 120.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		var root: Node3D = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "N0 %s was not built" % key)
			continue
		await get_tree().create_timer(2.0).timeout
		print("NW_TOLVERMILL_BLOCKS square %s at %d,%d: %.0f s" % [key, k.x, k.y, (Time.get_ticks_msec() - began) / 1000.0])
		if key != "64_67":
			_stands(key, root)
			await _doors(key, root)
		else:
			await _mill(root, me)
		if key == "62_69":
			_clock(root)
		if key == "66_65":
			_midway()
		if key == "65_66":
			await _launch(me)
		if key == "65_65":
			_piers()
		# the roads through this square
		for w: Dictionary in roads:
			var run_: Array = w["run"]
			for i in run_.size() - 1:
				var a := Vector2(run_[i][0], run_[i][1])
				var b := Vector2(run_[i + 1][0], run_[i + 1][1])
				var y := -INF
				var n := int(ceil(a.distance_to(b) / 5.0))
				for s in n:
					var p := a.lerp(b, float(s) / n)
					var q := a.lerp(b, float(s + 1) / n)
					if roundi((p.x + q.x) * 0.005) != k.x or roundi((p.y + q.y) * 0.005) != k.y:
						y = -INF
						continue
					var from := Vector3(p.x, 0, p.y)
					var to := Vector3(q.x, 0, q.y)
					if y == -INF:
						y = _ray(main.ground(from), 3.5, 3.0)
						y = maxf(y, 0.0)
					var next := _ray(Vector3(q.x, y, q.y), 2.0, 3.0)
					if next == -INF:
						next = y
					if broke == "post" and w["name"] == "mill_town_street_ew" and road_checked == 3:
						_block(Transform3D(Basis.IDENTITY, Vector3((p.x + q.x) * 0.5, maxf(y, next) + 1.0, (p.y + q.y) * 0.5)), Vector3(0.4, 2, 0.4))
						await get_tree().physics_frame
						await get_tree().physics_frame
					var box := BoxShape3D.new()
					box.size = Vector3(5.2, 1.3, 2.1)
					var turn := Basis(Vector3.UP, -(b - a).angle())
					from.y = maxf(y, next) + 1.15
					to.y = from.y
					if _goes(box, turn, from, to) < 1.0:
						road_bad.append("%s at (%.0f, %.0f): %s" % [w["name"], p.x, p.y, _met(box, from.lerp(to, 0.5))])
					road_checked += 1
					y = next
	_say(road_bad.is_empty() and (road_checked > 0 or not only.is_empty()), "N3 %d five-metre lengths of the four roads are clear%s" % [road_checked, "" if road_bad.is_empty() else "; not %s" % "; ".join(road_bad.slice(0, 6))])
	print("NW_TOLVERMILL_BLOCKS: %s%s" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, "" if only.is_empty() else " (only %s)" % [only]])
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


## N0: each thing the scene puts under Buildings is in the square.
func _stands(key: String, root: Node3D) -> void:
	var scene: Node = (load("res://mods/base/blocks/nw_%s.tscn" % key) as PackedScene).instantiate()
	var names: Array = []
	for n: Node in scene.get_node("Buildings").get_children():
		names.append(str(n.name).trim_prefix("At"))
	scene.free()
	if broke == "missing" and key == "62_69":
		names.append("Steeple")
	var gone := names.filter(func(n): return root.find_child(n, true, false) == null)
	if not gone.is_empty():
		_say(false, "N0 %s: not standing: %s" % [key, ", ".join(gone)])


## N1: walked into, from in front of its front (+Z).
func _doors(key: String, root: Node3D) -> void:
	var shut: Array = []
	var said: Array = []
	for name_: String in ENTER.get(key, []):
		var node: Node3D = root.find_child(name_, true, false)
		if node == null:
			shut.append("%s is not there" % name_)
			continue
		var box := AABB()
		var first := true
		for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
			if m.mesh == null:
				continue
			var part: AABB = (node.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
			box = part if first else box.merge(part)
			first = false
		var front := box.end.z
		if broke == "shut" and name_ == "Church":
			for z in [front - 0.3, front - 1.8]:
				_block(node.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, z)), Vector3(box.size.x + 2.0, 3, 0.1))
			await get_tree().physics_frame
			await get_tree().physics_frame
		var half := minf(box.end.x, -box.position.x)
		var best := [0.0, 0.0]
		var found := false
		var into := 0.0
		for deep: float in [front - box.get_center().z, 4.5, 3.0]:      # (porches differ: the deepest first)
			var w := _way_in(node, half, front, deep)
			var u := _underfoot(node, w[0], front + 1.2, front - deep, front)
			if w[1] >= 0.8 and u[0] <= STEP and u[1] <= 0.0:
				found = true
				best = w
				into = deep
				break
		if found:
			said.append("%s %.1f m wide, %.1f m in" % [name_, best[1], into])
		else:
			shut.append(name_)
	if ENTER.has(key):
		var ok: bool = shut.is_empty() or (key in ONE_OF and not said.is_empty())
		_say(ok, "N1 %s: walked into %s%s" % [key, ", ".join(said) if not said.is_empty() else "none", "" if shut.is_empty() else "; not %s" % ", ".join(shut)])


## N2 and N6's counter, on the mill's own square.
func _mill(root: Node3D, me: Node3D) -> void:
	var set_: Node3D = root.find_child("MillFalls", true, false)
	var ours: Node3D = root.find_child("NwAdditions", true, false)
	if set_ == null or ours == null:
		_say(false, "N2 the mill's set or our node on it is not there")
		return
	if broke == "bollards":
		for body: Node in ours.find_children("*Bollard*Body", "StaticBody3D", true, false):
			body.free()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var sedan := BoxShape3D.new()
	sedan.size = Vector3(4.5, 1.0, 1.8)
	var person := CapsuleShape3D.new()
	person.radius = 0.3
	person.height = 1.7
	var t := set_.global_transform
	for end: Array in [["East", 50.0], ["West", -41.8]]:
		var x: float = end[1]
		var through: Array = []
		for i in 11:                                  # every 30 cm a sedan's middle could take between the outer posts
			var z := -11.0 + i * 0.3
			var deck := maxf(_ray(t * Vector3(x - 4.0, 6.6, z), 0.6, 3.0), _ray(t * Vector3(x + 4.0, 6.6, z), 0.6, 3.0))
			var a := t * Vector3(x - 4.0, 0, z)
			var b := t * Vector3(x + 4.0, 0, z)
			a.y = deck + 0.85
			b.y = a.y
			if _goes(sedan, t.basis.orthonormalized(), a, b) >= 1.0:
				through.append("%.1f" % z)
		var walked := 0
		for z: float in [-10.4, -8.6]:
			var deck := maxf(_ray(t * Vector3(x - 1.5, 6.6, z), 0.6, 3.0), _ray(t * Vector3(x + 1.5, 6.6, z), 0.6, 3.0))
			var a := t * Vector3(x - 1.5, 0, z)
			var b := t * Vector3(x + 1.5, 0, z)
			a.y = deck + 1.2
			b.y = a.y
			if _goes(person, Basis.IDENTITY, a, b) >= 1.0:
				walked += 1
			else:
				print("NW_TOLVERMILL_BLOCKS in the %s gap: %s" % [end[0], _met(person, a.lerp(b, 0.5))])
		_say(through.is_empty() and walked == 2, "N2 %s end: a sedan is stopped%s, a person goes through %d of 2 gaps" % [end[0], "" if through.is_empty() else " except at set z %s" % ", ".join(through), walked])
	for bench: Node3D in ours.find_children("OverlookBench?", "Node3D", false, false):
		if broke == "float":
			bench.global_position.y += 1.0
		var under := _ray(bench.global_position + Vector3.UP * 1.5, 0.0, 4.0)
		var own := PhysicsRayQueryParameters3D.create(bench.global_position + Vector3.UP * 0.05, bench.global_position + Vector3.DOWN * 2.0, FIXED)
		own.hit_from_inside = false
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(own)
		var gap: float = bench.global_position.y - hit["position"].y if hit.has("position") else INF
		_say(under > -INF and absf(gap) < 0.25, "N6 %s stands on the ground: %.2f m over it" % [bench.name, gap])
	if broke == "flour":
		ours.offer = {}
	var said := ""
	var nodes := get_tree().get_nodes_in_group("offer_providers")
	if ours in nodes and not ours.offer.is_empty():
		var at: Vector3 = ours.to_global(Vector3(ours.offer["at"][0], ours.offer["at"][1], ours.offer["at"][2]))
		me.global_position = at + t.basis.x.normalized() * 0.3 + Vector3.DOWN * 0.8
		var list: Array = ours.offers_for(me)
		if not list.is_empty():
			(list[0]["do"] as Callable).call()
			var answer: Label3D = ours.get_node_or_null("Answer")
			if answer != null and answer.visible:
				said = "%s -> %s" % [list[0]["label"], answer.text]
		var floor_ := _ray(at, 0.5, 3.0)
		_say(floor_ > -INF and at.y - floor_ < 1.6, "N6 the counter stands on something: its offer is %.1f m over the floor" % (at.y - floor_))
	_say(said != "", "N6 the flour counter answers%s" % ["" if said == "" else ": " + said])


func _clock(root: Node3D) -> void:
	var clock: Node3D = root.find_child("Clock", true, false)
	if clock == null:
		_say(false, "N6 the church has no clock")
		return
	if broke == "clock":
		clock.ahead = 0.0
	Rules.set_value("base:time_of_day", 9.5)
	clock.show_time()
	var hand: Node3D = clock.get_node("MinuteHand")
	var minute := roundi(fposmod(-hand.rotation.z / TAU * 60.0, 60.0))
	_say(minute == 34, "N6 at half past nine the church clock's minute hand says %d (34 wanted)" % minute)


func _midway() -> void:
	var most := 0.0
	for x in range(-6630, -6570, 5):                 # (the midway's gravel)
		for z in range(-6532, -6472, 5):
			var y: float = main.ground(Vector3(x, 0, z)).y
			if broke == "slope" and x == -6600 and z == -6502:
				y += 0.3
			for d: Vector3 in [Vector3(5, 0, 0), Vector3(0, 0, 5)]:
				most = maxf(most, absf(main.ground(Vector3(x, 0, z) + d).y - y) / 5.0)
	_say(most <= 0.02, "N5 the midway slopes %.1f %% at most" % (most * 100.0))


## The water at (x, z): how far its bed is under it, looked for from just under the surface.
func _depth(x: float, z: float) -> float:
	var y := _ray(Vector3(x, -0.3, z), 0.0, 12.0)
	return INF if y == -INF else -y


func _deck(x: float, z: float) -> float:
	return _ray(Vector3(x, 1.4, z), 0.0, 1.4)


func _launch(me: Node3D) -> void:
	var city: Node = main.city
	if broke == "step":
		_block(Transform3D(Basis.IDENTITY, Vector3(-6512, 2.4, -6549)), Vector3(1.0, 1.0, 3.0))
	if broke == "ford":
		_block(Transform3D(Basis.IDENTITY, Vector3(-6430, -0.5, -6520)), Vector3(2.0, 1.0, 34.0))
	await get_tree().physics_frame
	await get_tree().physics_frame
	var shallow: Array = []
	for p: Vector2 in [Vector2(-6492, -6560), Vector2(-6492, -6570), Vector2(-6486, -6558), Vector2(-6478, -6558), Vector2(-6512, -6560), Vector2(-6500, -6540)]:
		var d := _depth(p.x, p.y)
		if d < 4.0 or city.water_over(Vector3(p.x, -1.0, p.y)) < -0.5:
			shallow.append("(%.0f, %.0f) %.1f m" % [p.x, p.y, d])
	_say(shallow.is_empty(), "N4 Launch 2's water is 4 m deep or more%s" % ["" if shallow.is_empty() else "; not at %s" % ", ".join(shallow)])
	var high := _deck(-6497.0, -6560.0)
	_say(high > 0.3 and high <= 1.05, "N4 the boardwalk's deck is %.2f m over the water" % high)
	var ramp := _walk(Vector3(-6530, main.ground(Vector3(-6530, 0, -6575)).y, -6575), Vector3(-6508, -0.8, -6575))
	_say(ramp[0] <= STEP and ramp[1] <= 0.0 and ramp[2] < -0.4, "N4 the ramp goes from the bank under the water: highest step %.2f m, %.1f m with no floor, ends at %.2f" % [ramp[0], ramp[1], ramp[2]])
	var gang := _walk(Vector3(-6530, main.ground(Vector3(-6530, 0, -6549)).y, -6549), Vector3(-6497, 1.0, -6549))
	_say(gang[0] <= STEP and gang[1] <= 0.0 and absf(gang[2] - 1.0) < 0.15, "N4 the gangway goes from the bank to the boardwalk: highest step %.2f m, %.1f m with no floor, ends at %.2f" % [gang[0], gang[1], gang[2]])
	# boats: the channel out to the river, a motorboat's box along it, and water under it
	var boat := BoxShape3D.new()
	boat.size = Vector3(2.4, 1.4, 5.5)
	var course := [Vector3(-6482, 0.45, -6554), Vector3(-6482, 0.45, -6520), Vector3(-6360, 0.45, -6520)]
	var stuck: Array = []
	for i in course.size() - 1:
		var a: Vector3 = course[i]
		var b: Vector3 = course[i + 1]
		var turn := Basis(Vector3.UP, atan2(b.x - a.x, b.z - a.z))
		var part := _goes(boat, turn, a, b)
		if part < 1.0:
			stuck.append(_met(boat, a.lerp(b, minf(part + 0.05, 1.0))))
		var n := int(a.distance_to(b) / 3.0)
		for s in n + 1:
			var p := a.lerp(b, float(s) / n)
			if _ray(Vector3(p.x, 0.0, p.z), 0.0, 0.7) > -INF:
				stuck.append("ground at (%.0f, %.0f)" % [p.x, p.z])
				break
	_say(stuck.is_empty(), "N4 the channel from the berths to the river is clear%s" % ["" if stuck.is_empty() else "; %s" % "; ".join(stuck.slice(0, 4))])
	me.global_position = Vector3(-6497, 1.3, -6555)
	await get_tree().create_timer(4.0).timeout
	var afloat: Array = []
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		var p := v.global_position
		if p.x > -6492 and p.x < -6472 and p.z > -6575 and p.z < -6540:
			afloat.append("%.2f" % p.y)
	var sunk := afloat.filter(func(y): return absf(float(y)) > 0.9)
	_say(afloat.size() >= 3 and sunk.is_empty(), "N4 %d boats at the berths, at heights %s" % [afloat.size(), ", ".join(afloat)])


func _piers() -> void:
	for n in 2:
		var x: float = [-6512.0, -6486.0][n]
		var high := _deck(x, -6519.0)
		var deep := _depth(x + 2.5, -6518.0)
		var path := _walk(Vector3(x, main.ground(Vector3(x, 0, -6501)).y, -6501), Vector3(x, 0.9, -6521))
		_say(high > 0.3 and high <= 1.05 and deep >= 4.0 and path[0] <= STEP and path[1] <= 0.0 and absf(path[2] - 0.9) < 0.15,
			"N4 pier %d: deck %.2f m over %.1f m of water, walked from the bank with a highest step of %.2f m, %.1f m with no floor" % [n + 1, high, deep, path[0], path[1]])
