extends "res://tools/oxgate_main.gd"

const NightGlass := preload("res://core/blocks/night_glass.gd")
## Check: the walk-in buildings of Oxgate's painted older blocks (card T01: the strip, Windows 727; the mall, hospital, medical
## offices and clinic, 731; the edges, 732; Main's north and south rows, the rows, the sale yard and Steve's, 733), in the real game
## on the squares the city builds. No other walk covers them (tools/oxgate_main.gd walks oxgate_main_*, oxgate_quad.gd the quad,
## oxgate_downtown.gd the downtown squares).
##   P1 (a count, not a verdict: walaby planned no interiors for the new town) every piece marked walk_in has a way in a person's capsule goes through, 1.2 m outside to 3 m inside, over a floor with
##      no step over STEP: on its front (+Z) first, else on a side or the back (said, as it may face the wrong way);
##   P2 no walk-in piece stands more than 0.4 m above the ground at a corner of its footprint (floating);
##   P4 every walk-in piece lights windows at night (but the kinds nobody is in at night, DARK, as tools/make_painted_json.py's): its painted model's window list (mods/base/painted.json), or the panes a
##      NightGlass in it (core/blocks/night_glass.gd) lights; the count is printed for each, the dark ones named;
##   P5 what the use key offers at each piece's way in, standing in the doorway (player.gd use_pick: "" is nothing at all);
##   P3 (a count) no two pieces of these blocks overlap by more than 1 m2 on the ground (shrunk 0.5 m a side first).
##     godot --headless --path . tools/oxgate_painted_walk.tscn -- --solo --map=base:region [--only=mall,hospital]
## Ends with OXGATE_PAINTED_WALK: PASS or FAIL. To see it fail: --break=dark (the mall's lit windows read as none, P4).
## --break=shut stands panes across every side of the first walk-in piece: its P1 line must say it has no way in.

const DARK := ["vacant", "kit_shed_", "kit_garage_", "alley_garage", "kit_house_frame", "derelict", "_boards_painted", "kit_bay_row", "kit_yard_sale", "kit_mailbox_", "oxgate_pylon_", "kit_town_limit", "kit_ditch", "kit_field_gate", "kit_water_tower"]
const FAMILIES := ["strip", "mall", "hospital", "medical", "clinic", "dealer", "edge", "mainnorth", "mainsouth", "row_", "sale_yard", "steves"]


func _say(ok: bool, what: String) -> void:
	print("OXGATE_PAINTED_WALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## A piece's box in its own metres, from its meshes.
func _box(node: Node3D) -> AABB:
	var box := AABB()
	var first := true
	var inv := node.global_transform.affine_inverse()
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null or not m.visible:
			continue
		var part: AABB = (inv * m.global_transform) * m.get_aabb()
		box = part if first else box.merge(part)
		first = false
	return box


func run() -> void:
	main = get_parent()
	var fams: Array = FAMILIES
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			fams = Array(a.get_slice("=", 1).split(","))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var squares := {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		for f: String in fams:
			if nm.begins_with("oxgate_" + f):
				squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() > 0, "P0 %d squares of these blocks are on the map" % squares.size())
	var feet: Array = []
	var offers := {}          # [name, Rect2 on the ground]
	var walked := 0
	var first := true
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not city.is_loaded(k):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		await get_tree().create_timer(0.5).timeout
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "P0 %s was not built" % nm)
			continue
		var models := {}                                   # each piece's model, from the block's own scene: a square read back from the bake keeps no file path
		var scene: Node = (load("res://mods/base/blocks/%s.tscn" % nm) as PackedScene).instantiate()
		for n: Node in scene.find_children("*", "Node3D", true, false):
			if n.scene_file_path != "":
				models[str(n.name)] = n.scene_file_path.get_file().get_basename()
		scene.free()
		var pieces: Array = (root as Node).find_children("*", "Node3D", true, false).filter(func(n): return n.has_meta("walk_in") or n.has_meta("height"))
		var shut: Array = []
		var turned: Array = []
		var high: Array = []
		var n_in := 0
		var unlit: Array = []
		var lit_total := 0
		for p: Node3D in pieces:
			var box := _box(p)
			if box.size.x < 3.0 or box.size.z < 3.0:
				continue
			var g := p.global_transform
			var corners := [Vector3(box.position.x, 0, box.position.z), Vector3(box.end.x, 0, box.position.z), Vector3(box.position.x, 0, box.end.z), Vector3(box.end.x, 0, box.end.z)]
			var lo := INF
			var hi := -INF
			for cc: Vector3 in corners:
				var w: Vector3 = g * cc
				lo = minf(lo, w.x)
				hi = maxf(hi, w.x)
			var zs: Array = corners.map(func(cc): return (g * cc).z)
			feet.append(["%s/%s" % [nm, p.name], Rect2(lo + 0.5, zs.min() + 0.5, hi - lo - 1.0, zs.max() - zs.min() - 1.0)])
			if not p.get_meta("walk_in", false):
				continue
			n_in += 1
			var base_y: float = (g * Vector3(0, box.position.y, 0)).y
			var worst := 0.0
			for cc: Vector3 in corners:
				worst = maxf(worst, base_y - main.ground(g * cc).y)
			if worst > 0.4:
				high.append("%s %.2f m" % [p.name, worst])
			var shut_this := broke == "shut" and first          # (a pane across every side's way in, where the walk goes: P1 must FAIL)
			if shut_this:
				first = false
			var lights := 0
			for ng: Node in p.find_children("NightGlass", "", true, false):
				lights += int(ng.get("lit"))
			lights += (NightGlass.painted(str(models.get(str(p.name), p.scene_file_path.get_file().get_basename()))).get("lit", {}).get("windows", []) as Array).size()
			var model := str(models.get(str(p.name), p.scene_file_path.get_file().get_basename()))
			if broke == "dark" and model == "oxgate_mall":
				lights = 0
			if lights == 0 and not DARK.any(func(k): return k in model):
				unlit.append(str(p.name))
			lit_total += lights
			var way := ""
			var offer := "-"
			for s in 4:                                   # front (+Z), then its right, back, left
				var probe := Node3D.new()
				main.add_child(probe)
				var r := Basis(Vector3.UP, -s * PI * 0.5)
				var c := box.get_center()
				probe.global_transform = g * Transform3D(r, Vector3(c.x, 0.0, c.z))
				var half: float = (box.size.x if s % 2 == 0 else box.size.z) * 0.5
				var front: float = (box.size.z if s % 2 == 0 else box.size.x) * 0.5
				if shut_this:
					_block(probe.global_transform * Transform3D(Basis.IDENTITY, Vector3(0.0, 1.5, front + 0.3)), Vector3(half * 2.0 + 2.0, 3.0, 0.2))
					await get_tree().physics_frame
					await get_tree().physics_frame
				var w := _way_in(probe, half, front, 3.0)
				var u := _underfoot(probe, w[0], front + 1.2, front - 3.0, front)
				probe.queue_free()
				if w[1] >= 0.8 and u[0] <= STEP and u[1] <= 0.0:
					way = ["front", "right side", "back", "left side"][s]
					var door: Vector3 = probe.global_transform * Vector3(w[0], 0.0, front - 0.3)
					me.global_position = main.ground(door) + Vector3.UP * 0.1
					await get_tree().physics_frame
					await get_tree().physics_frame
					offer = str(me.use_pick()[0])
					offers[offer] = offers.get(offer, 0) + 1
					me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5      # (out of the next door's way)
					await get_tree().physics_frame
					break
			if way == "":
				shut.append(str(p.name))
			elif way != "front":
				turned.append("%s (in at its %s)" % [p.name, way])
			else:
				walked += 1
		if n_in == 0:
			continue
		print("OXGATE_PAINTED_WALK %s: " % ("note" if shut.is_empty() else "NOTE") + "P1 %s: %d of %d walk-in pieces have a way in%s%s" % [nm, n_in - shut.size(), n_in, "" if shut.is_empty() else "; no way in: " + ", ".join(shut), "" if turned.is_empty() else "; not at the front: " + ", ".join(turned)])
		_say(unlit.is_empty(), "P4 %s: %d windows lit at night over %d walk-in pieces%s" % [nm, lit_total, n_in, "" if unlit.is_empty() else "; none lit: " + ", ".join(unlit)])
		_say(high.is_empty(), "P2 %s: no walk-in piece floats%s" % [nm, "" if high.is_empty() else ": " + ", ".join(high)])
	var over: Array = []
	for i in feet.size():
		for j in range(i + 1, feet.size()):
			var a: Rect2 = feet[i][1]
			var b: Rect2 = feet[j][1]
			if a.intersects(b):
				var x := a.intersection(b)
				if x.get_area() > 1.0:
					over.append("%s and %s (%.0f m2)" % [feet[i][0], feet[j][0], x.get_area()])
	print("OXGATE_PAINTED_WALK note: P3 %d pieces, none overlapping by over 1 m2%s" % [feet.size(), "" if over.is_empty() else ": " + "; ".join(over)])
	print("OXGATE_PAINTED_WALK P5 the use key at the ways in: %s" % JSON.stringify(offers))
	print("OXGATE_PAINTED_WALK: %s (%d walked in at the front)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, walked])
	get_tree().quit(0 if failed == 0 else 1)
