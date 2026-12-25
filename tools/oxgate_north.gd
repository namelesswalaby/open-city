extends "res://tools/oxgate_main.gd"
## Check: Oxgate's north side (tools/make_oxgate_north.py), in the real game on the squares the city builds:
##   N1 every home and shop is walked into through its front: a person's own capsule, to 3 m inside, floor under it all the way
##      and no step over STEP. A house whose model has no way in (SHUT) is walked up to only;
##   N2 from the street's pavement to that door a person walks straight up with nothing in the way;
##   N3 out of every drive and car park a car's nose gets to the middle of the street;
##   N4 the streets meet the roads they were drawn to meet, by the city's own record of each corner (ARMS);
##   N5 people have somewhere to walk in every square a street passes, and nothing solid stands on it.
##     godot --headless --path . tools/oxgate_north.tscn -- --solo --map=base:region
## --squares=72_64,71_64 for those only. Ends with OXGATE_NORTH_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across
## the first house, N1 and N2), --break=post (a post in the first drive, N3), --break=arm (one road too many asked for, N4),
## --break=foot (a post on the first pavement, N5), --break=dark (the game forgets every window, N6).
##   N6 every painted building with windows lights them at night, near and far.

## (from tools/make_oxgate_north.py --arms: every crossing, corner and end of the plan's streets, with the roads the map has)
const ARMS := {Vector2i(-80, 66): 3, Vector2i(-80, 68): 3, Vector2i(-80, 70): 3, Vector2i(-78, 64): 3, Vector2i(-78, 65): 3, Vector2i(-78, 66): 4, Vector2i(-78, 68): 4, Vector2i(-78, 69): 3, Vector2i(-78, 70): 3, Vector2i(-77, 64): 3, Vector2i(-77, 65): 4, Vector2i(-77, 66): 3, Vector2i(-76, 66): 3, Vector2i(-76, 67): 3, Vector2i(-76, 68): 3, Vector2i(-76, 69): 4, Vector2i(-76, 70): 3, Vector2i(-75, 64): 3, Vector2i(-75, 65): 3, Vector2i(-74, 61): 2, Vector2i(-74, 64): 4, Vector2i(-74, 65): 4, Vector2i(-74, 66): 3, Vector2i(-74, 67): 4, Vector2i(-74, 69): 4, Vector2i(-74, 70): 3, Vector2i(-74, 71): 1, Vector2i(-73, 64): 3, Vector2i(-73, 65): 4, Vector2i(-73, 67): 3, Vector2i(-73, 69): 3, Vector2i(-71, 64): 3, Vector2i(-71, 65): 4, Vector2i(-71, 69): 4, Vector2i(-70, 61): 2, Vector2i(-70, 64): 3, Vector2i(-69, 64): 3, Vector2i(-69, 65): 2}
const WALLS := {"ChurchHall": 16.4, "Grocer": 8.0, "Barber": 7.0, "Cobbler": 6.0, "Tavern": 5.0, "WarpBar": 5.0, "HousingOffice": 7.0,
	"OldMill": 15.0, "OldSchool": 15.6, "MillSchool": 14.0, "OldHospital": 18.0, "WeftFlats": 6.0, "BeamerFlats": 6.0, "SpindleFlats": 6.0}       # from a shop's middle to its front wall
## A door in a corner, not in the front: the way in, place by place, in the shop's own metres (the grocer's is cut across his
## corner; a bar's faces the side, back in a porch).
const NightGlass := preload("res://core/blocks/night_glass.gd")
## The mill, the hospital and the school are here too: a tower stands before the wall, and the hospital's two halves meet at the
## very middle of its door, where a ray falls between them and a body does not (its steps are 0.18 m).
const CORNER_DOOR := {"Grocer": [[-9.9, 7.9], [-6.1, 4.1]], "Tavern": [[-7.6, 7.1], [-3.8, 3.3]],
	"WarpBar": [[4.7, 7.0], [4.7, 3.85], [2.4, 3.85]], "OldMill": [[23.0, 17.0], [23.0, 9.5]], "OldHospital": [[0.3, 21.0], [0.3, 12.0]], "OldSchool": [[0.3, 21.5], [0.3, 10.0]], "MillSchool": [[-7.0, 15.5], [-7.0, 8.0]],
	"ChurchHall": [[-6.2, 21.0], [-6.2, 17.4], [-6.2, 10.0]]}      # (from the pavement, through the porch, into the lobby)

const SIDE_DOOR := {"Tavern": [[-8.6, 0.6], [-5.8, 0.6]]}      # the flat over the bar has its own, on Corner Street


func _say(ok: bool, what: String) -> void:
	print("OXGATE_NORTH_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A corner door: how much of the way in a person gets, 0 to 1 a leg, the best of five a little apart.
func _corner_in(node: Node3D, way: Array) -> float:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.7
	var best := 0.0
	for off in [-0.3, -0.15, 0.0, 0.15, 0.3]:
		var gone := 0.0
		for i in way.size() - 1:
			var a := node.global_transform * Vector3(way[i][0] + off, 0, way[i][1] + off)
			var b := node.global_transform * Vector3(way[i + 1][0] + off, 0, way[i + 1][1] + off)
			var y := maxf(_floor(a), _floor(b)) + 1.15
			var got := _goes(body, Basis.IDENTITY, Vector3(a.x, y, a.z), Vector3(b.x, y, b.z))
			gone += got
			if got < 1.0:
				break
		best = maxf(best, gone / (way.size() - 1))
	return best


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	main.city.bake = false                                          # (every square built live: one read from the kept city has no model names to judge by)
	if broke == "dark":                                          # the game forgets every window
		NightGlass._read_painted()
		NightGlass._painted_data.clear()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--squares="):
			only = Array(a.get_slice("=", 1).split(","))
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var drawn: Dictionary = ARMS
	for j: Vector2i in drawn:
		var got: int = city.arms(j).size()
		_say(got == drawn[j] + (1 if broke == "arm" else 0), "N4 %d roads meet at (%d, %d), %d drawn" % [got, (j.x - 0.5) * 100, (j.y - 0.5) * 100, drawn[j]])
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if nm.begins_with("oxgate_north_") and (only.is_empty() or nm.trim_prefix("oxgate_north_") in only):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() > 0, "N0 %d of the north side's squares are on the map" % squares.size())
	var spoilt := broke
	var told := false
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5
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
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var ways: Array = scene.get_meta("ways_out", [])
		scene.free()
		var fronts: Array = (root as Node).find_children("*", "Node3D", true, false).filter(func(n):
			return WALLS.has(str(n.name)) or (str(n.name).begins_with("Home") and not str(n.name).contains("Yard") and str(n.name).trim_prefix("Home").is_valid_int()))
		var here := Vector3(k.x * 100.0, 0, k.y * 100.0)
		var houses := fronts.filter(func(n): return str(n.name).begins_with("Home"))
		if spoilt == "shut" and not houses.is_empty():             # (a house: a pane before a shop leaves its corner door open)
			var n: Node3D = houses[0]
			_block(n.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, _bounds(n).end.z + 0.2)), Vector3(16, 3, 0.2))
			spoilt = ""
		if spoilt == "post" and not ways.is_empty():
			var w: Array = ways[0]
			_block(Transform3D(Basis.IDENTITY, main.ground(here + Vector3((w[1] + w[3]) * 0.5, 0, (w[2] + w[4]) * 0.5)) + Vector3.UP), Vector3(0.6, 2, 0.6))
			spoilt = ""
		var loops: Array = city._foot_loops(k, city.cells[k], 41.0)
		if spoilt == "foot" and not loops.is_empty():
			var post: Vector3 = loops[0][0].lerp(loops[0][1], 0.4)      # (on the ground there, whatever height the path carries)
			_block(Transform3D(Basis.IDENTITY, main.ground(Vector3(post.x, 0, post.z)) + Vector3.UP), Vector3(0.5, 2, 0.5))
			spoilt = ""
		await get_tree().physics_frame
		await get_tree().physics_frame
		var body := CapsuleShape3D.new()
		body.radius = 0.3
		body.height = 1.7
		var shut: Array = []
		var barred: Array = []
		var narrowest := INF
		for n: Node3D in fronts:
			var bounds: AABB = _bounds(n)
			var half: float = maxf(absf(bounds.position.x), bounds.end.x)
			if CORNER_DOOR.has(str(n.name)):
				var got := _corner_in(n, CORNER_DOOR[str(n.name)])
				if got < 1.0:
					shut.append("%s (its corner door, %.0f%% of the way)" % [n.name, got * 100])
				if SIDE_DOOR.has(str(n.name)):
					got = _corner_in(n, SIDE_DOOR[str(n.name)])
					_say(got == 1.0, "N1 %s: the flat's own door at the side of %s, %.0f%% of the way in" % [nm, n.name, got * 100])
				continue
			var front: float = WALLS.get(str(n.name), bounds.end.z)
			var w := _way_in(n, half, front, 5.0)
			var u := _underfoot(n, w[0], front + 1.2, front - 5.0, front)
			if w[1] < 0.7 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s, %s (%.1f m wide, a step of %.2f m, %.2f m with no floor)" % [n.name, str(n.scene_file_path).get_file(), w[1], u[0], u[1]])
				continue
			narrowest = minf(narrowest, w[1])
			var a := n.global_transform * Vector3(w[0], 0, front + 1.0)
			var out := (n.global_transform.basis * Vector3(0, 0, 1)).normalized()
			var far := 0.0                                        # to the middle of the pavement, 41 m from the square's
			far = 41.0 - absf((a - here).dot(out))
			if far > 0.5:
				var b := a + out * far
				var ya := _floor(a) + 1.25
				var yb := _floor(b) + 1.25
				if _goes(body, Basis.IDENTITY, Vector3(a.x, ya, a.z), Vector3(b.x, yb, b.z)) < 1.0:
					var met := _met(body, Vector3(a.x, ya, a.z).lerp(Vector3(b.x, yb, b.z), minf(1.0, _goes(body, Basis.IDENTITY, Vector3(a.x, ya, a.z), Vector3(b.x, yb, b.z)) + 0.03)))
					barred.append("%s (its way in at %.1f, from (%.1f, %.1f) to (%.1f, %.1f), by %s)" % [n.name, w[0], a.x, a.z, b.x, b.z, met])
		# N6: every painted building with windows wears the night light, near and far (core/blocks/night_glass.gd)
		var dark: Array = []
		var shine := 0
		for n: Node3D in fronts:
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				var model := str(n.scene_file_path).get_file().get_basename()
				if n.has_node("Far") and (mi == n.get_node("Far") or n.get_node("Far").is_ancestor_of(mi)):
					model += "_far"
				if mi.mesh == null or (NightGlass.painted(model).get("lit", {}) as Dictionary).get("windows", []).is_empty() and broke != "dark":
					dark.append(model)
					continue
				for s in mi.mesh.get_surface_count():
					var m := mi.get_surface_override_material(s)
					# a room behind the glass is lit only from a list of its goods; with none the game leaves it dark (core/blocks/night_glass.gd)
					if NightGlass._is_inside(mi, n) and (NightGlass.painted(model).get("lit", {}) as Dictionary).get("rooms", []).is_empty():
						if m is ShaderMaterial and m.get_shader_parameter("lit_mask") != null:
							dark.append(model + " (a room lit with no list)")
						continue
					if m is ShaderMaterial and m.get_shader_parameter("lit_mask") != null:
						shine += 1
					elif m is ShaderMaterial and m.get_shader_parameter("image") != null:
						dark.append(model)
			if n.find_children("*", "MeshInstance3D", true, false).is_empty():
				dark.append("%s has no mesh" % n.name)
		_say(dark.is_empty() and (shine >= fronts.size() * 2 or fronts.is_empty()), "N6 %s: %d painted surfaces light at night, near and far, on %d buildings%s" % [nm, shine, fronts.size(), "" if dark.is_empty() else "; dark: " + ", ".join(dark.slice(0, 6))])
		_say(shut.is_empty(), "N1 %s: %d of %d buildings walked into, the narrowest way in %.1f m%s" % [nm, fronts.size() - shut.size(), fronts.size(), narrowest, "" if shut.is_empty() else "; shut: " + ", ".join(shut)])
		_say(barred.is_empty(), "N2 %s: a straight walk from the pavement to each door%s" % [nm, "" if barred.is_empty() else "; barred: " + ", ".join(barred)])
		var stuck: Array = []
		for w: Array in ways:
			var nose := BoxShape3D.new()
			nose.size = Vector3(1.9, 1.2, 1.9)
			var a: Vector3 = main.ground(here + Vector3(w[1], 0, w[2]))
			var b: Vector3 = main.ground(here + Vector3(w[3], 0, w[4]))
			var got := _goes(nose, Basis.IDENTITY, a + Vector3.UP * 1.0, b + Vector3.UP * 1.0)
			if got < 1.0:
				var p := (a + Vector3.UP).lerp(b + Vector3.UP, minf(1.0, got + 0.04))
				stuck.append("%s at (%.1f, %.1f), by %s" % [w[0], p.x, p.z, _met(nose, p)])
		_say(stuck.is_empty(), "N3 %s: a car gets out of its %d drives and car parks%s" % [nm, ways.size(), "" if stuck.is_empty() else "; stuck: " + ", ".join(stuck)])
		var on: Array = []
		var off := 0.0                                         # how far a path's own height is from the ground's
		for loop: Array in loops:                              # (a path's points carry their height, and ground() adds the land's: it is asked without)
			for i in loop.size():
				var p: Vector3 = loop[i]
				var q: Vector3 = loop[(i + 1) % loop.size()]
				var parts := maxi(1, int(ceil(Vector2(q.x - p.x, q.z - p.z).length() / 10.0)))
				for part in parts:                             # ten metres at a time, so the person follows the ground
					var from := p.lerp(q, float(part) / parts)
					var to := p.lerp(q, float(part + 1) / parts)
					var a: Vector3 = main.ground(Vector3(from.x, 0, from.z))
					var b: Vector3 = main.ground(Vector3(to.x, 0, to.z))
					if not told:
						told = true
						print("OXGATE_NORTH_WALK heights at (%.0f, %.0f): the path says %.2f, the ground is %.2f, ground() given the path's point says %.2f, a ray finds %.2f; the sweep goes at %.2f" % [
							from.x, from.z, from.y, a.y, main.ground(from).y, _floor(a), a.y + 1.3])
					off = maxf(off, absf(a.y - from.y))
					if a.distance_to(b) <= 0.01:
						continue
					var lift := Vector3.UP * 1.3
					var got := _goes(body, Basis.IDENTITY, a + lift, b + lift)
					if got < 1.0:
						on.append("(%.0f, %.0f) to (%.0f, %.0f): %s" % [a.x, a.z, b.x, b.z, _met(body, (a + lift).lerp(b + lift, minf(got + 0.03, 1.0)))])
		_say(not loops.is_empty() and on.is_empty() and off <= 0.5, "N5 %s: people walk %d of its pavements (their heights within %.2f m of the ground)%s" % [nm, loops.size(), off, "" if on.is_empty() else "; in the way from " + ", ".join(on)])
	print("OXGATE_NORTH_WALK: %s (%d squares, %d failed)" % ["PASS" if failed == 0 else "FAIL", squares.size(), failed])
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
