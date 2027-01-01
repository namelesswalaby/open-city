extends "res://tools/oxgate_main.gd"
## Check: Oxgate's downtown beside Main Street (tools/make_oxgate_downtown.py, tools/make_oxgate_county.py), in the real game on the squares the city builds:
##   W0 every square stands, with what it was written with, on ground with no hole in it, and each street round it goes on or turns;
##   W1 every shop is walked into from its pavement (one for rent is locked), and every house and church: a person's own
##      capsule goes in at the door, over a floor with no step higher than STEP;
##   W2 from the pavement along the front path to that door there is nothing in the way;
##   W3 a car's width goes in at every carriage house;
##   W4 a pickup drives the length of each alley, its turns too, and in and out of each parking lot.
##   W5 every painted building's windows are ready to light at night, close by and in its far version (mods/base/painted.json).
##   W7 a person walks every line a square lists ("walks"): in off the street to the far end of a big room.
##   W10 a person walks every line a square lists as climbed ("climbs"): up steps or a ramp and in at a door that is not on the street's side.
##   W9 the place's name on the screen: Oxgate University on the campus, Oxgate downtown (mods/base/lore/city.json).
##   W8 a person walks in at each gate of the park, and nowhere through its fence between them.
##   W11 Market Road's corners: no sidewalk there shows its back, which is drawn near black (--tighten-make=cornerback: it must fail).
##   W6 a pickup drives every line a square lists ("drives"): in at a garage door, a yard's gate, a fire house's bays.
##     godot --headless --path . tools/oxgate_downtown.tscn -- --solo --map=base:region      (--piece=big, porch, court, hall, county, campus or arena for one of them)
## Ends with OXGATE_DOWNTOWN_WALK: PASS or FAIL. To see it fail: --break=shut (a pane across a front door, W1), --break=path (a
## box on a front path, W2), --break=dark (one building's lit windows read as missing, W5), --break=post (a post in an alley, W4), --break=drive (a post at a drive's end, W6), --break=still (a drive with no length, W6), --break=dock (a post in the mail trucks' drive, W6), --break=turn (a post on the outside of its bend, W6), --break=wall (a wall across a listed walk, W7), --break=gate (a gate chained shut, W8), --break=name (downtown still called the Crossroads, W9), --break=gone (a house read as missing, W0).

## How far up each of those lines must end, in metres: the library's floor, the chapel's, and its fellowship hall on the ground.
const RISES := {"oxgate_market_79_78": [1.3], "oxgate_market_80_77": [2.0, -0.2]}
const NightGlass := preload("res://core/blocks/night_glass.gd")

const CIVIC := ["Church", "County", "Police", "Fire", "OldMain", "President", "Chapel", "Union", "Agronomy", "Rhetoric", "Prairie", "Dining", "CityHall", "PostOffice", "Arena", "Boatyard"]      # one of each at most to a square, walked into as the churches are

## Painted, with nothing to light (tools/make_painted_json.py's DARK).
const NO_WINDOWS := ["vacant", "bay_row", "alley_garage", "kit_iron_", "kit_shed_", "raised_bed", "compost_bins", "_boards_painted", "campus_bollard", "kit_backyard_", "kit_mailbox_", "bike_rack"]

var piece := ""


func _say(ok: bool, what: String) -> void:
	print("OXGATE_DOWNTOWN_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A pickup's box along a line of places (metres from a square's middle), every 2 m, turned the way it goes: what it meets.
## A line that goes nowhere (one place, or the same place twice) is a fault too: nothing was driven.
func _drive(middle: Vector3, line: Array) -> Array:
	var truck := BoxShape3D.new()
	truck.size = Vector3(2.1, 1.4, 5.2)
	var met: Array = []
	var swept := 0.0
	for n in line.size() - 1:
		var a := Vector3(line[n][0], 0, line[n][1])
		var b := Vector3(line[n + 1][0], 0, line[n + 1][1])
		if a.distance_to(b) < 0.01:
			continue
		swept += a.distance_to(b)
		var basis := Basis.looking_at((b - a).normalized())
		var parts := ceili(a.distance_to(b) / 2.0)
		for i in parts:
			var p: Vector3 = main.ground(middle + a.lerp(b, float(i) / parts))
			var q: Vector3 = main.ground(middle + a.lerp(b, float(i + 1) / parts))
			var y := maxf(p.y, q.y) + 1.1
			if _goes(truck, basis, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
				met.append(_met(truck, Vector3(q.x, y, q.z)))
	if swept < 4.0:
		met.append("nothing: the line is %.1f m long, and nobody drives it" % swept)
	return met


## Market Road's own junctions, drawn once more by themselves: how much of their ground shows its back to somebody standing on it.
func _facing(city: Node) -> void:
	var seen := 0
	var backs := {}
	for rec: Dictionary in city.ways.junctions.records.values():
		if not rec.get("drawn", false) or not [Vector2(-7750, 7650), Vector2(-7850, 7750), Vector2(-7950, 7850)].any(func(c: Vector2): return c.distance_to(rec["at"]) < 1.0):
			continue
		seen += 1
		var m := {"v": PackedVector3Array(), "c": PackedColorArray(), "n": PackedVector3Array()}
		city.ways._draw_junction(rec, m, [], Vector3.ZERO, Color.GRAY)
		var v: PackedVector3Array = m["v"]
		for n in range(0, v.size(), 3):
			var up := (v[n + 2] - v[n]).cross(v[n + 1] - v[n])      # (clockwise from above is the front)
			if up.y < 0.0 and absf(up.y) > up.length() * 0.9:
				backs[rec["at"]] = backs.get(rec["at"], 0.0) - up.y * 0.5
	_say(seen == 3 and backs.is_empty(), "W11 %d of Market Road's 3 corners drawn, ground shown from its back (near black) in square metres: %s" % [seen, backs if not backs.is_empty() else "none"])


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--piece="):
			piece = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		for of: String in ["big", "porch", "court", "hall", "county", "campus", "arena", "market"]:
			if nm.begins_with("oxgate_%s_" % of) and piece in ["", of]:
				squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(not squares.is_empty(), "W0 %d squares on the map" % squares.size())
	if piece in ["", "market"]:
		_facing(city)
	var first := true
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		var middle := Vector3(k.x * 100.0, 0, k.y * 100.0)
		me.global_position = main.ground(middle + Vector3(0, 0, -46)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(1.5).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "W0 %s was not built" % nm)
			continue
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		var alley: Array = scene.get_meta("alley", [])
		var holds: Array = scene.get_meta("holds", [])
		var gates: Array = scene.get_meta("gates", [])
		var drives: Array = scene.get_meta("drives", [])
		var walks: Array = scene.get_meta("walks", [])
		var climbs: Array = scene.get_meta("climbs", [])
		var ends: Array = scene.get_meta("ends", [])            # corners where the plan has a street stop, [x, z] of the junction
		var lanes: Array = scene.find_children("Lot*", "Node3D", true, false).filter(func(n): return n.name.begins_with("LotIn") or n.name.begins_with("LotOut")).map(func(n): return (n as Node3D).position)
		scene.free()
		var of := func(what: String) -> Array: return (root as Node).find_children("*" if what == "Church" else what + "*", "Node3D", true, false).filter(func(n): return n.has_meta("front") and str(n.name).trim_prefix(what).is_valid_int() or what == "Church" and str(n.name) in CIVIC and n.has_meta("front"))
		var shops: Array = of.call("Shop")
		var homes: Array = of.call("Home")
		var barns: Array = of.call("Carriage")
		var churches: Array = of.call("Church")
		var garages: Array = of.call("Garage")
		var here := first and not (homes + shops).is_empty()      # a made fault goes in the first square with a shop or a home to spoil
		if broke == "gone" and here:
			(shops if homes.is_empty() else homes).pop_back()
		var have := [shops.size(), homes.size(), barns.size(), churches.size()]
		if not garages.is_empty():
			have.append(garages.size())
		var holes := 0
		for x in range(-48, 49, 6):
			for z in range(-48, 49, 6):
				var p: Vector3 = main.ground(middle + Vector3(x, 0, z))
				if _floor(p + Vector3.UP * 0.5) == -INF:
					holes += 1
		var stops: Array = []
		for corner: Vector2i in [k, k + Vector2i(1, 0), k + Vector2i(0, 1), k + Vector2i(1, 1)]:
			if (city.roads.get(corner, []) as Array).size() == 1 and not ends.has([corner.x, corner.y]):      # (none at all: no street comes there, as by the rails)
				stops.append(corner)
		_say(have == holds and holes == 0 and stops.is_empty(), "W0 %s: %s shops, houses, carriage houses and churches or public buildings (and garages) stand (written with %s), %d holes in the ground, streets that stop: %s" % [nm, have, holds, holes, "none" if stops.is_empty() else str(stops)])
		var id: String = city.districts.of_square(k)
		var called := str(main.lore.names.get(id, main.lore.names.get(id.get_slice(":", 1), {})).get("name", "nothing"))
		var due := "Oxgate University" if nm.begins_with("oxgate_campus_") else "the Crossroads" if broke == "name" else "Oxgate"
		_say(called == due, "W9 %s: the screen says \"%s\" there" % [nm, called])
		if broke == "shut" and here:
			var h: Node3D = (homes + shops)[0]
			_block(h.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.5, float(h.get_meta("front")) - 1.0)), Vector3(maxf(13.0, float(h.get_meta("wide", 0.0)) + 10.0), 4, 0.2))
		if broke == "path" and here:
			var h: Node3D = (homes + shops)[0]
			_block(h.global_transform * Transform3D(Basis.IDENTITY, Vector3(0, 1.0, float(h.get_meta("front")) + 2.5)), Vector3(maxf(12.0, float(h.get_meta("wide", 0.0)) + 10.0), 2, 0.3))
		if broke == "post" and here:
			_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(12, 0, float(alley[1][1]) if alley.size() == 2 else 0.0)) + Vector3.UP), Vector3(0.3, 2, 0.3))
		first = first and not here
		await get_tree().physics_frame
		await get_tree().physics_frame
		var dark: Array = []
		var lit := 0
		for b: Node in (root as Node).find_children("*", "Node3D", true, false):
			var model := b.scene_file_path.get_file().get_basename()
			if not model.contains("_painted") or not NightGlass.painted(model).has("lit"):
				if model.contains("_painted") and b.name != "Far" and not NO_WINDOWS.any(func(w): return model.contains(w)):
					dark.append("%s (%s, not listed)" % [b.name, model])
				continue
			if b.name == "Far":
				continue
			var near := 0
			var far := 0
			for mi: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false):
				for s in mi.mesh.get_surface_count() if mi.mesh else 0:
					var m := mi.get_active_material(s) as ShaderMaterial
					if m != null and m.shader != null and m.shader.code.contains("oc_window_light"):
						if b.has_node("Far") and (mi == b.get_node("Far") or b.get_node("Far").is_ancestor_of(mi)):
							far += 1
						else:
							near += 1
			if near == 0 or far == 0 or (broke == "dark" and dark.is_empty() and lit == 0):
				dark.append("%s (%s, %d near, %d far)" % [b.name, model, near, far])
			else:
				lit += 1
		if lit + dark.size() > 0:
			_say(dark.is_empty(), "W5 %s: %d painted buildings with windows to light, near and far%s" % [nm, lit, "" if dark.is_empty() else "; dark: %s" % ", ".join(dark.slice(0, 5))])
		var shut: Array = []
		var blocked: Array = []
		var least := INF
		var high := 0.0
		var open := 0
		var body := CapsuleShape3D.new()
		body.radius = 0.3
		body.height = 1.7
		for b: Node3D in shops + homes + churches:
			var front: float = b.get_meta("front")
			var shop: bool = b in shops
			var deep: float = 3.0 if shop else float(b.get_meta("deep", 4.5))
			var w := _way_in(b, _half(b) if shop else float(b.get_meta("wide", 11.0)) * 0.5, front, deep)
			var u := _underfoot(b, w[0], front + 1.2, front - deep, front)
			if b.get_meta("stairs", false):                         # (a floor up a flight of steps: _way_in feels for one within 1.5 m of the ground)
				w = _up_stairs(b, float(b.get_meta("wide", 11.0)) * 0.5, front + 1.2, front - deep)
				u = [w[2], 0.0 if w[1] > 0.0 else INF]
			if shop and not b.get_meta("walk_in", true):
				if w[1] >= 0.8:
					shut.append("%s is for rent, and open" % b.name)
				continue
			if w[1] < 0.8 or u[0] > STEP or u[1] > 0.0:
				shut.append("%s (at x %.1f, %.1f m wide, a step of %.2f m, %.2f m with no floor)" % [b.name, w[0], w[1], u[0], u[1]])
				continue
			open += 1
			least = minf(least, w[1])
			high = maxf(high, u[0])
			var side := signf(b.global_transform.basis.z.z)          # (its front looks north or south: the pavement is 41 m from the middle)
			var door: Vector3 = b.global_transform * Vector3(w[0], 0, front + 0.6)
			var from := Vector3(door.x, 0, middle.z + side * 41.0)
			var looks := b.global_transform.basis.z
			if absf(looks.x) > absf(looks.z):                        # (or east or west)
				from = Vector3(middle.x + signf(looks.x) * 41.0, 0, door.z)
			var parts := maxi(1, ceili(from.distance_to(Vector3(door.x, 0, door.z))))
			for i in parts:
				var p := from.lerp(Vector3(door.x, 0, door.z), float(i) / parts)
				var q := from.lerp(Vector3(door.x, 0, door.z), float(i + 1) / parts)
				var y := maxf(_floor(main.ground(p) + Vector3.UP * 0.5), _floor(main.ground(q) + Vector3.UP * 0.5)) + 1.2
				if _goes(body, Basis.IDENTITY, Vector3(p.x, y, p.z), Vector3(q.x, y, q.z)) < 1.0:
					blocked.append("%s: %s" % [b.name, _met(body, Vector3(q.x, y, q.z))])
					break
		if not (shops + homes + churches).is_empty():
			_say(shut.is_empty(), "W1 %s: %d walked into, the narrowest way in %.1f m, the highest step %.2f m%s" % [nm, open, least, high, "" if shut.is_empty() else "; shut: %s" % "; ".join(shut)])
			_say(blocked.is_empty(), "W2 %s: the way from the pavement to the door is clear at %d%s" % [nm, open - blocked.size(), "" if blocked.is_empty() else "; not %s" % "; ".join(blocked)])
		if not barns.is_empty():
			var narrow: Array = []
			var least_barn := INF
			for b: Node3D in barns:
				var w := _way_in(b, 3.6, b.get_meta("front"), 3.0)
				least_barn = minf(least_barn, w[1])
				if w[1] < 2.2:
					narrow.append("%s %.1f m" % [b.name, w[1]])
			_say(narrow.is_empty(), "W3 %s: %d carriage houses open to the alley, the narrowest %.1f m%s" % [nm, barns.size() - narrow.size(), least_barn, "" if narrow.is_empty() else "; not %s" % ", ".join(narrow)])
		if not alley.is_empty():
			var met := _drive(middle, alley)
			_say(met.is_empty(), "W4 %s: a pickup goes the length of the alley%s" % [nm, "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
		for n in drives.size():
			if broke == "dock" and n == 0 and nm.begins_with("oxgate_hall_"):
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(drives[0][0][0], 0, -39)) + Vector3.UP), Vector3(0.3, 2, 0.3))
				await get_tree().physics_frame
				await get_tree().physics_frame
			if broke == "turn" and n == 0 and nm.begins_with("oxgate_hall_"):      # (clear of both straights: only a truck in the bend meets it)
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(5.06, 0, -36)) + Vector3.UP), Vector3(0.12, 2, 0.12))
				await get_tree().physics_frame
				await get_tree().physics_frame
			if broke == "drive" and n == 0:
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + Vector3(drives[0][-1][0], 0, drives[0][-1][1])) + Vector3.UP), Vector3(3, 2, 0.3))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var met := _drive(middle, [drives[n][0], drives[n][0]] if broke == "still" and n == 0 else drives[n])
			_say(met.is_empty(), "W6 %s: a pickup drives from %s to %s%s" % [nm, drives[n][0], drives[n][-1], "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
		for n in walks.size():
			var from: Vector3 = main.ground(middle + Vector3(walks[n][0][0], 0, walks[n][0][1]))
			var to: Vector3 = main.ground(middle + Vector3(walks[n][-1][0], 0, walks[n][-1][1]))
			if broke == "wall" and n == 0:
				_block(Transform3D(Basis.looking_at(from.direction_to(to)), from.lerp(to, 0.8) + Vector3.UP), Vector3(6, 3, 0.2))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var met: Array = []
			for i in walks[n].size() - 1:
				var a: Vector3 = main.ground(middle + Vector3(walks[n][i][0], 0, walks[n][i][1])) + Vector3.UP * 1.2
				var b: Vector3 = main.ground(middle + Vector3(walks[n][i + 1][0], 0, walks[n][i + 1][1])) + Vector3.UP * 1.2
				var got := _goes(body, Basis.IDENTITY, a, b)
				if got < 1.0:
					met.append(_met(body, a.lerp(b, got + 0.2 / a.distance_to(b))))
			if from.distance_to(to) < 4.0:
				met.append("nothing: the line is %.1f m long, and nobody walks it" % from.distance_to(to))
			_say(met.is_empty(), "W7 %s: a person walks from %s to %s, %.0f m%s" % [nm, walks[n][0], walks[n][-1], from.distance_to(to), "" if met.is_empty() else ": in the way, %s" % "; ".join(met.slice(0, 3))])
		for n in climbs.size():
			if broke == "bar" and n == 0:
				var at := Vector3(climbs[0][0][0], 0, climbs[0][0][1]).lerp(Vector3(climbs[0][1][0], 0, climbs[0][1][1]), 0.5)
				_block(Transform3D(Basis.IDENTITY, main.ground(middle + at) + Vector3.UP), Vector3(6, 3, 6))
				await get_tree().physics_frame
				await get_tree().physics_frame
			var got := _climb_line(middle, climbs[n])
			var floor_up: float = (RISES.get(nm, []) as Array)[n] if n < (RISES.get(nm, []) as Array).size() else -INF
			_say(got[0] == "" and got[1] > 4.0 and got[2] - (9.0 if broke == "flat" else 0.0) >= floor_up, "W10 %s: a person walks %.0f m from %s to %s, ending %.1f m up%s" % [nm, got[1], climbs[n][0], climbs[n][-1], got[2], "" if got[0] == "" else ": stopped by %s" % got[0]])
		var held: Array = []
		for i in gates.size():
			var a: Vector3 = main.ground(middle + Vector3(gates[i][0], 0, gates[i][1])) + Vector3.UP * 1.2
			var b: Vector3 = main.ground(middle + Vector3(gates[i][2], 0, gates[i][3])) + Vector3.UP * 1.2
			if broke == "gate" and i == 0:
				_block(Transform3D(Basis.IDENTITY, (a + b) * 0.5), Vector3(5, 2, 0.2))
				await get_tree().physics_frame
				await get_tree().physics_frame
			if _goes(body, Basis.IDENTITY, a, b) < 1.0:
				held.append("gate %d is shut: %s" % [i + 1, _met(body, b)])
			var beside := (b - a).normalized().cross(Vector3.UP) * 5.0          # five metres along there is fence
			if _goes(body, Basis.IDENTITY, a + beside, b + beside) >= 1.0:
				held.append("the fence beside gate %d stops nobody" % (i + 1))
		if not gates.is_empty():
			_say(held.is_empty(), "W8 %s: %d gates walked in at, and the fence beside each holds%s" % [nm, gates.size(), "" if held.is_empty() else "; %s" % "; ".join(held)])
		for at: Vector3 in lanes:
			var met := _drive(middle, [[signf(at.x) * 45.0, at.z], [-signf(at.x) * 32.0, at.z]])
			_say(met.is_empty(), "W4 %s: a pickup drives in at the lot's way %s%s" % [nm, "(%.0f, %.0f)" % [at.x, at.z], "" if met.is_empty() else ": in it, %s" % "; ".join(met.slice(0, 3))])
	print("OXGATE_DOWNTOWN_WALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)


## A person along a line of places (metres from a square's middle), a tenth of a metre at a time, the floor felt for under every step
## from the ground's own height on: [what stopped them, or "", how far they got, how high over where they began].
func _climb_line(middle: Vector3, line: Array) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4                                           # (its feet STEP up, its head at 1.7 m)
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var last: Vector3 = main.ground(middle + Vector3(line[0][0], 0, line[0][1]))
	last.y = _floor(last)
	var began := last.y
	var gone := 0.0
	for n in line.size() - 1:
		var a := middle + Vector3(line[n][0], 0, line[n][1])
		var b := middle + Vector3(line[n + 1][0], 0, line[n + 1][1])
		var parts := roundi(a.distance_to(b) / 0.1)
		for i in range(1, parts + 1):
			var p := a.lerp(b, float(i) / parts)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, last.y + 0.6, p.z), Vector3(p.x, last.y - 0.6, p.z), FIXED))
			if hit.is_empty() or absf(hit["position"].y - last.y) > STEP:
				return ["a step of %s at (%.1f, %.1f)" % ["more than 0.6 m" if hit.is_empty() else "%.2f m" % (hit["position"].y - last.y), p.x - middle.x, p.z - middle.z], gone, last.y - began]
			p.y = hit["position"].y
			var up := Vector3.UP * (maxf(p.y, last.y) - last.y + STEP + 0.7)
			if _goes(body, Basis.IDENTITY, last + up, Vector3(p.x, last.y, p.z) + up) < 1.0:
				return [_met(body, Vector3(p.x, last.y, p.z) + up) + ", at (%.1f, %.1f)" % [p.x - middle.x, p.z - middle.z], gone, last.y - began]
			gone += 0.1
			last = p
	return ["", gone, last.y - began]


## The way in up a flight of steps: [its middle, its width, its highest step], a person going straight in at each x every
## 0.1 m, from z `from` to z `to`, the floor felt for from the last one stood on. Width 0: nobody gets there.
func _up_stairs(node: Node3D, half: float, from: float, to: float) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.4                                           # (its feet STEP up, its head at 1.7 m)
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var best := [0.0, 0.0, INF]
	var began := INF
	var high := 0.0
	var x := -half
	while x <= half + 0.15:
		var ok := x <= half
		var most := 0.0
		var last: Vector3 = node.global_transform * Vector3(x, 0.0, from)
		var y := _floor(last)
		ok = ok and y > -INF
		last.y = y
		for i in range(1, roundi((from - to) / 0.1) + 1):
			if not ok:
				break
			var p: Vector3 = node.global_transform * Vector3(x, 0.0, from - i * 0.1)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, last.y + 0.6, p.z), Vector3(p.x, last.y - 0.6, p.z), FIXED))
			if hit.is_empty() or absf(hit["position"].y - last.y) > STEP:
				ok = false
				break
			p.y = hit["position"].y
			most = maxf(most, absf(p.y - last.y))
			var up := Vector3.UP * (maxf(p.y, last.y) - last.y + STEP + 0.7)
			ok = _goes(body, Basis.IDENTITY, last + up, Vector3(p.x, last.y, p.z) + up) >= 1.0
			last = p
		if ok:
			began = minf(began, x)
			high = maxf(high, most)
		elif began < INF:
			if x - began + 0.5 > best[1]:
				best = [(began + x - 0.1) * 0.5, x - began + 0.5, high]
			began = INF
			high = 0.0
		x += 0.1
	return best
