extends "res://tools/oxgate_main.gd"
## Check: the two ends of Oxgate's river flats, by the first railroad (tools/make_oxgate_flats.py --ends), in the real game on
## the squares the city builds:
##   E1 every house and the tavern is walked into: a person's own capsule, in through the door to 3 m inside, floor under it
##      all the way and no step over STEP;
##   E2 from each door a person walks straight to the pavement with nothing in the way;
##   E3 a car's nose gets out of every place for a car, to the middle of the alley (of the street, from a drive);
##   E4 a pickup goes the length of each alley and out to the middle of the street it meets;
##   E5 the streets meet as drawn, by the city's own record of each corner (ARMS), and no dead end is a road traffic is sent down;
##   E6 people have somewhere to walk in every square, and nothing solid stands on it;
##   E7 a car does not get through the end of a dead end.
##     godot --headless --path . tools/oxgate_flats.tscn -- --solo --map=base:region
## Ends with OXGATE_FLATS_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across a house, E1 and E2), --break=post (a post
## before a car, E3), --break=alley (one in an alley, E4), --break=arm (E5), --break=foot (one on a pavement, E6), --break=open (no stop at any dead end, E7).

const ARMS := {Vector2i(-78, 89): 4, Vector2i(-78, 90): 4, Vector2i(-78, 91): 4, Vector2i(-77, 89): 2, Vector2i(-77, 90): 3, Vector2i(-77, 91): 3}
const ARMS_SOUTH := {Vector2i(-77, 92): 3, Vector2i(-77, 93): 2, Vector2i(-78, 93): 4, Vector2i(-78, 94): 3, Vector2i(-78, 95): 3, Vector2i(-78, 96): 4, Vector2i(-78, 97): 3}
const ENDS := ["viaduct_2", "viaduct_3", "kiln_2", "kiln_3", "sand_2", "sand_3", "flint_2", "lime_2", "ash_2", "cullet_2", "bottle_2", "bottom_2", "soda_2"]
const TAVERN_DOOR := [[4.7, 7.0], [4.7, 3.85], [2.4, 3.85]]      # the way in, back in its porch, in its own metres


func _say(ok: bool, what: String) -> void:
	print("OXGATE_FLATS_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _person() -> CapsuleShape3D:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	return body


## From a to b on foot, 0 to 1.
func _walks(a: Vector3, b: Vector3) -> float:
	var y := maxf(_floor(a), _floor(b)) + 1.15
	return 0.0 if y < -1000.0 else _goes(_person(), Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z))


func _tavern_in(node: Node3D) -> bool:
	for off in [-0.3, -0.15, 0.0, 0.15, 0.3]:
		var through := true
		for i in TAVERN_DOOR.size() - 1:
			var a := node.global_transform * Vector3(TAVERN_DOOR[i][0] + off, 0, TAVERN_DOOR[i][1] + off)
			var b := node.global_transform * Vector3(TAVERN_DOOR[i + 1][0] + off, 0, TAVERN_DOOR[i + 1][1] + off)
			through = through and _walks(a, b) >= 1.0
		if through:
			return true
	return false


func _post(at: Vector3) -> void:      # (on the ground there, whatever height "at" carries)
	_block(Transform3D(Basis.IDENTITY, main.ground(Vector3(at.x, 0, at.z)) + Vector3.UP), Vector3(0.6, 2, 0.6))


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:oxgate_flats_")
		if nm in ENDS:
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() == 13 or squares.size() == 7, "E0 %d of the flats' ends are on the map" % squares.size())
	var drawn := ARMS.duplicate()
	if squares.has("soda_2"):
		drawn.merge(ARMS_SOUTH)
	for j: Vector2i in drawn:
		var got: int = city.arms(j).size()
		_say(got == drawn[j] + (1 if broke == "arm" else 0), "E5 %d roads meet at (%d, %d), %d drawn" % [got, (j.x - 0.5) * 100, (j.y - 0.5) * 100, drawn[j]])
	var spoilt := broke
	var homes := 0
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		var here := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(here) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.0).timeout
		me.global_position += Vector3.UP * 60.0                  # out of the way of the sweeps
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "%s was not built" % nm)
			continue
		var scene: Node = (load("res://mods/base/blocks/oxgate_flats_%s.tscn" % nm) as PackedScene).instantiate()
		var outs: Array = scene.get_meta("ways_out", [])
		var alley: Array = scene.get_meta("alley", [])
		var stops: Array = scene.find_children("Stop?", "StaticBody3D", true, false).map(func(n): return (n as Node3D).position)
		var want: int = scene.find_children("House*", "Node3D", true, false).size()
		scene.free()
		var houses: Array = (root as Node).find_children("House*", "Node3D", true, false).filter(func(n): return str(n.name).trim_prefix("House").is_valid_int())
		homes += houses.size()
		if houses.size() != want:
			_say(false, "E1 %s: %d houses stand, %d were written" % [nm, houses.size(), want])
		if spoilt == "shut" and not houses.is_empty():
			var n: Node3D = houses[0]
			_block(n.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, _bounds(n).end.z + 0.2)), Vector3(9, 3, 0.2))
			spoilt = ""
		if spoilt == "post" and not outs.is_empty():
			_post(here + Vector3((outs[0][1] + outs[0][3]) * 0.5, 0, (outs[0][2] + outs[0][4]) * 0.5))
			spoilt = ""
		if broke == "open":                                       # (every dead end left open)
			for n in (root as Node).find_children("Stop?", "StaticBody3D", true, false):
				n.free()
		if spoilt == "alley" and not alley.is_empty():
			_post(here + Vector3((alley[0] + alley[1]) * 0.5, 0, 0.5))
			spoilt = ""
		var loops: Array = city._foot_loops(k, city.cells[k], 41.0)
		if spoilt == "foot" and not loops.is_empty():
			_post(loops[0][0].lerp(loops[0][1], 0.4))
			spoilt = ""
		await get_tree().physics_frame
		await get_tree().physics_frame
		var shut: Array = []
		var barred: Array = []
		var narrowest := INF
		var highest := 0.0
		for n: Node3D in houses:
			var box := _bounds(n)
			var front := box.end.z
			var w := _way_in(n, maxf(absf(box.position.x), box.end.x), front, 5.0)
			var u := _underfoot(n, w[0], front + 1.2, front - 5.0, front)
			if w[1] < 0.7 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s, %s (%.1f m wide, a step of %.2f m, %.2f m with no floor)" % [n.name, str(n.scene_file_path).get_file(), w[1], u[0], u[1]])
				continue
			narrowest = minf(narrowest, w[1])
			highest = maxf(highest, u[0])
			var a := n.global_transform * Vector3(w[0], 0, front + 1.0)
			var out := (n.global_transform.basis * Vector3(0, 0, 1)).normalized()
			var far := 41.0 - absf((a - here).dot(out))           # to the middle of the pavement, 41 m from the square's
			if far > 0.5 and _walks(a, a + out * far) < 1.0:
				barred.append(str(n.name))
		for n: Node3D in (root as Node).find_children("Tavern", "Node3D", true, false):
			if not _tavern_in(n):
				shut.append("the tavern")
		if not houses.is_empty():
			_say(shut.is_empty(), "E1 %s: %d of %d houses walked into, the narrowest way in %.1f m, the highest step %.2f m%s" % [nm, houses.size() - shut.size(), houses.size(), narrowest, highest, "" if shut.is_empty() else "; shut: " + ", ".join(shut)])
			_say(barred.is_empty(), "E2 %s: a straight walk from the pavement to each door%s" % [nm, "" if barred.is_empty() else "; barred: " + ", ".join(barred)])
		var nose := BoxShape3D.new()
		nose.size = Vector3(1.9, 1.2, 1.9)
		var stuck: Array = []
		for w: Array in outs:
			var a: Vector3 = main.ground(here + Vector3(w[1], 0, w[2]))
			var b: Vector3 = main.ground(here + Vector3(w[3], 0, w[4]))
			if _goes(nose, Basis.IDENTITY, a + Vector3.UP * 1.0, b + Vector3.UP * 1.0) < 1.0:
				stuck.append(w[0])
		if not outs.is_empty():
			_say(stuck.is_empty(), "E3 %s: a car gets out of its %d places%s" % [nm, outs.size(), "" if stuck.is_empty() else "; stuck: " + ", ".join(stuck)])
		if not alley.is_empty():
			var truck := BoxShape3D.new()
			truck.size = Vector3(5.2, 1.4, 2.1)
			var from: float = alley[0] - (11.0 if alley[0] > -49.0 else 0.0)
			var to: float = alley[1] - 2.7
			# where the game rings a block with its own lamps, one stands in the middle of each alley's mouth: a car goes by to the south of it
			var side := 1.7 if city.cells[k]["block"].get("pavement_ring", true) else 0.0
			var met: Array = []
			var parts := int(ceil((to - from) / 10.0))
			for i in parts:                                       # ten metres at a time, so the box follows the ground
				var a: Vector3 = main.ground(here + Vector3(lerpf(from, to, float(i) / parts), 0, side))
				var b: Vector3 = main.ground(here + Vector3(lerpf(from, to, float(i + 1) / parts), 0, side))
				var y := maxf(a.y, b.y) + 1.1
				if _goes(truck, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z)) < 1.0:
					met.append(_met(truck, Vector3(a.x, y, a.z).lerp(Vector3(b.x, y, b.z), 0.5)))
			_say(met.is_empty(), "E4 %s: a pickup goes the %.0f m of the alley and out to the street%s" % [nm, to - from, "" if met.is_empty() else "; in it: " + "; ".join(met)])
		var on: Array = []
		var off := 0.0                                        # how far a path's own height is from the ground's
		for loop: Array in loops:                             # (a path's points carry their height: ground() is asked without it)
			for i in loop.size():
				var p: Vector3 = loop[i]
				var q: Vector3 = loop[(i + 1) % loop.size()]
				var parts := maxi(1, int(ceil(Vector2(q.x - p.x, q.z - p.z).length() / 10.0)))
				for j in parts:                               # ten metres at a time, so the person follows the ground
					var from := p.lerp(q, float(j) / parts)
					var to := p.lerp(q, float(j + 1) / parts)
					var a: Vector3 = main.ground(Vector3(from.x, 0, from.z))
					var b: Vector3 = main.ground(Vector3(to.x, 0, to.z))
					off = maxf(off, absf(a.y - from.y))
					var lift := Vector3.UP * 1.3
					if a.distance_to(b) <= 0.01:
						continue
					var got := _goes(_person(), Basis.IDENTITY, a + lift, b + lift)
					if got < 1.0:
						on.append("(%.0f, %.0f) to (%.0f, %.0f): %s" % [a.x, a.z, b.x, b.z, _met(_person(), (a + lift).lerp(b + lift, minf(got + 0.03, 1.0)))])
		_say(not loops.is_empty() and on.is_empty() and off <= 0.5, "E6 %s: people walk %d of its pavements (their heights within %.2f m of the ground)%s" % [nm, loops.size(), off, "" if on.is_empty() else "; in the way from " + "; ".join(on)])
		for s: Vector3 in stops:
			var lane := here + Vector3(s.x, 0, s.z)
			var a: Vector3 = main.ground(lane + Vector3(-6, 0, 0)) + Vector3.UP
			var got := _goes(nose, Basis.IDENTITY, a, a + Vector3(9.0, 0, 0))
			_say(got < 1.0, "E7 %s: a car is stopped at the end of the street" % nm)
	print("OXGATE_FLATS_WALK: %s (%d squares, %d houses, %d failed)" % ["PASS" if failed == 0 else "FAIL", squares.size(), homes, failed])
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


## A building's own bounds, in its own metres.
func _bounds(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = (n.global_transform.affine_inverse() * m.global_transform) * m.get_aabb()
		out = b if first else out.merge(b)
		first = false
	return out
