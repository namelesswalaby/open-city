extends "res://tools/oxgate_field_gate.gd"
## Check: on Oxgate's Main Street a person cannot walk through an alley garage (its walls, its big door, its side door) or
## through the things in a back yard, and a garage's roof carries them. In the real game, the player's own body, on every
## thing a square names "Yard...":
##   W0 the square's own file names the painted model of every garage and yard thing that has one (not the raised
##      beds: their painted plants are not good enough yet, tools/make_oxgate_main.py);
##   W1 every yard thing the square's file places as a model is found in the game, and has a solid (painted ground
##      is named "Yard..." too and is not a thing to walk against: it is listed as not looked at);
##      A side whose start would put the body inside a solid (asked with a shape of the body's own, 10 cm thinner) is started
##      from the nearest free place farther out on the same side, up to 1.5 m; with none it is not tried, and is printed with
##      what it met; each square says how many sides were tried and how many not;
##   W5 no square has more sides not tried than its ceiling: the count it landed with, by name, or a third of its sides;
##   W2 each part of a thing's solid that stands in a walker's way (from under 1.2 m to over 0.45 m) is walked at with the walk
##      key, a garage from all four sides and a yard's part from two: the body never crosses a face of the thing's solid...
##   W3 ...and comes up against that part from at least one side (so it was really tried, not stopped short by a neighbor);
##   W4 let go over a garage's roof, both sides of its ridge, the body rests on what is drawn there.
##     godot --headless --path . tools/oxgate_garage_yards.tscn -- --host --map=base:region --port=N
##     ... --yards-at=x,z;x,z      these squares of Main (else the ten whose maker changes only yards and garages)
## Ends GARAGE_YARDS: PASS or FAIL. To see it fail: --yards-break=soft (every one drawn and not solid: W2, W4),
## --yards-break=plain (the square's file is read as naming the plain ones: W0), --yards-break=missing (the first
## yard thing is taken out of the game before it is looked for: W1, by name), --yards-break=walled (a solid stands
## round one part of the first yard thing, so that no side of it can be walked at: W3), --yards-break=ceiling (every other
## start is taken to be inside a solid: W5).

var squares: Array = [Vector2i(-66, 79), Vector2i(-66, 80), Vector2i(-68, 79), Vector2i(-68, 80), Vector2i(-69, 80),
	Vector2i(-70, 79), Vector2i(-71, 79), Vector2i(-71, 80), Vector2i(-72, 79), Vector2i(-80, 79)]
const WAYS := [["from +z", Vector3(0, 0, 1)], ["from +x", Vector3(1, 0, 0)], ["from -z", Vector3(0, 0, -1)], ["from -x", Vector3(-1, 0, 0)]]


func _ready() -> void:
	tag = "GARAGE_YARDS"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--yards-break="):
			broke.append(a.get_slice("=", 1))
		if a.begins_with("--yards-at="):
			squares = []
			for s in a.get_slice("=", 1).split(";"):
				squares.append(Vector2i(int(s.get_slice(",", 0)), int(s.get_slice(",", 1))))
	call_deferred("run")


var sides := [0, 0]                 # tried, and not tried, on the square in hand
## How many sides may go untried: the count the square had when it landed. A square with no number here may have a third of its
## sides; one that needs more is given its number here, with why.
const CEILINGS := {Vector2i(-68, 79): 9, Vector2i(-70, 79): 13, Vector2i(-71, 80): 15, Vector2i(-80, 79): 8}


## What the body would be inside if it were put down there: the names of what it meets.
func _met(at: Vector3) -> Array:
	if "ceiling" in broke and (sides[0] + sides[1]) % 2 == 0:
		return ["nothing (the made fault --yards-break=ceiling)"]
	var ask := PhysicsShapeQueryParameters3D.new()
	var thin: CapsuleShape3D = me.col.shape.duplicate()
	thin.radius -= 0.1                  # a start that only grazes something is still tried: the body slides off it
	thin.height -= 0.2
	ask.shape = thin
	ask.transform = Transform3D(Basis.IDENTITY, at) * me.col.transform
	ask.collision_mask = me.collision_mask
	ask.exclude = [me.get_rid()]
	var out: Array = []
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(ask, 8):
		var node: Node = hit["collider"]
		var names: Array = []
		while node != null and names.size() < 3:
			names.push_front(String(node.name))
			node = node.get_parent()
		if not "/".join(names) in out:
			out.append("/".join(names))
	return out


## The thing's solid faces in its own metres (three corners each).
func _faces(thing: Node3D) -> PackedVector3Array:
	var out := PackedVector3Array()
	for c: CollisionShape3D in thing.find_children("*", "CollisionShape3D", true, false):
		if c.shape is ConcavePolygonShape3D:
			var to := thing.global_transform.affine_inverse() * c.global_transform
			for v in (c.shape as ConcavePolygonShape3D).get_faces():
				out.append(to * v)
	return out


## The boxes round each joined piece of the faces.
func _parts(faces: PackedVector3Array) -> Array:
	var head: Array = []
	var at := {}
	var find := func(i: int) -> int:
		while head[i] != i:
			head[i] = head[head[i]]
			i = head[i]
		return i
	for t in faces.size() / 3:
		head.append(t)
		for k in 3:
			var key: Vector3 = faces[t * 3 + k].snapped(Vector3.ONE * 0.02)
			if at.has(key):
				head[find.call(t)] = find.call(at[key])
			else:
				at[key] = t
	var boxes := {}
	for t in faces.size() / 3:
		var r: int = find.call(t)
		for k in 3:
			var v: Vector3 = faces[t * 3 + k]
			boxes[r] = (boxes[r] as AABB).expand(v) if boxes.has(r) else AABB(v, Vector3.ZERO)
	return boxes.values()


func _crossed(faces: PackedVector3Array, a: Vector3, b: Vector3) -> bool:
	if a.distance_to(b) < 0.0005:
		return false
	for up in [0.55, 1.0]:
		var o := Vector3(0, up, 0)
		for t in faces.size() / 3:
			if Geometry3D.segment_intersects_triangle(a + o, b + o, faces[t * 3], faces[t * 3 + 1], faces[t * 3 + 2]) != null:
				return true
	return false


## Walks at a part from one side. Whether the body crossed the thing's solid, and how far from the part's box it ended (INF: not tried).
func _at(thing: Node3D, faces: PackedVector3Array, part: AABB, way: Vector3) -> Dictionary:
	var mid := part.get_center()
	mid.y = 0.0
	var half := absf(way.x) * part.size.x / 2.0 + absf(way.z) * part.size.z / 2.0
	var from := Vector3.ZERO
	var met: Array = []
	for out in [0.0, 0.3, 0.6, 0.9, 1.2, 1.5]:
		var at: Vector3 = thing.to_global(mid + way * (half + 1.3 + out))
		at = main.ground(Vector3(at.x, 0, at.z)) + Vector3.UP * 0.15
		var there := _met(at)
		if out == 0.0:
			from = at
			met = there
		if there.is_empty():
			from = at
			met = []
			break
	if not met.is_empty():
		sides[1] += 1
		print("%s note: not tried: %s part %s from %s: the start is inside %s" % [tag, thing.name, part.get_center().snapped(Vector3.ONE * 0.1), way, ", ".join(met)])
		return {"crossed": false, "off": INF}
	sides[0] += 1
	_hold(from)
	await _wait(0.6)
	var goal := _flat(thing.to_global(mid - way * (half + 0.3)))
	var was := thing.to_local(me.global_position)
	var crossed := false
	Input.action_press("move_fwd")
	var t := 0.0
	while t < 1.6:
		var d := goal - _flat(me.global_position)
		if d.length() < 0.3:
			break
		me.rotation.y = atan2(-d.x, -d.y)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		var now := thing.to_local(me.global_position)
		crossed = crossed or _crossed(faces, was, now)
		was = now
	Input.action_release("move_fwd")
	var near := Vector3(clampf(was.x, part.position.x, part.end.x), 0, clampf(was.z, part.position.z, part.end.z))
	return {"crossed": crossed, "off": Vector2(was.x - near.x, was.z - near.z).length()}


## The names of the yard things a square's file places (not its painted ground, some of which is named "Yard..." too);
## and W0, which of them are written plain though a painted model of them is there.
func _named(k: Vector2i) -> Array:
	var names := {-66: 1, -67: 2, -68: 3, -69: 4, -70: 5, -71: 6, -72: 7, -80: 15}
	var block: SceneState = (load("res://mods/base/blocks/oxgate_main_%d%s.tscn" % [names[k.x], "n" if k.y == 79 else "s"]) as PackedScene).get_state()
	var out: Array = []
	var all: Array = []
	var seen := 0
	for i in block.get_node_count():
		var named := String(block.get_node_name(i))
		if not named.begins_with("Yard") or block.get_node_instance(i) == null:
			continue
		all.append(named)
		if "raised_bed" in named:
			continue
		var model: String = block.get_node_instance(i).resource_path.get_file().get_basename()
		if "plain" in broke:
			model = model.get_slice("_painted", 0)
		seen += 1
		if not "_painted" in model and ResourceLoader.exists("res://mods/base/models/%s_painted.glb" % model):
			out.append("%s is %s" % [named, model])
	_say(out.is_empty() and seen > 0, "W0 %s: %d yard things in the square's file, written plain: %s" % [k, seen, "none" if out.is_empty() else ", ".join(out)])
	return all


func run() -> void:
	main = get_parent()
	get_tree().create_timer(400.0 * squares.size()).timeout.connect(func():
		print("%s: FAIL (timed out)" % tag)
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	me = main.local_player()
	Net.ui_open = false
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	for k: Vector2i in squares:
		var named := _named(k)
		sides = [0, 0]
		var root: Node = await _go(k, Vector2(0, -46 if k.y == 80 else 46))
		if "missing" in broke and root != null and not named.is_empty():
			var gone: Node = root.find_child(named[0], true, false)
			if gone != null:
				gone.get_parent().remove_child(gone)
				gone.free()
		var all: Array = root.find_children("Yard*", "Node3D", true, false) if root != null else []
		var things: Array = all.filter(func(n: Node) -> bool: return String(n.name) in named)
		var left: Array = all.filter(func(n: Node) -> bool: return not String(n.name) in named).map(func(n: Node) -> String: return String(n.name))
		var found: Array = things.map(func(n: Node) -> String: return String(n.name))
		var lost: Array = named.filter(func(n: String) -> bool: return not n in found)
		print("%s note: %s not looked at (painted ground, not a model the file places): %s" % [tag, k, "none" if left.is_empty() else ", ".join(left)])
		_say(not things.is_empty() and lost.is_empty() and things.size() == named.size(), "W1 %d of %d yard things on square %s, missing: %s" % [things.size(), named.size(), k, "none" if lost.is_empty() else ", ".join(lost)])
		if "walled" in broke and not things.is_empty():
			var first: Node3D = things[0]
			var part: AABB = _parts(_faces(first)).filter(func(p: AABB) -> bool: return p.position.y <= 1.2 and p.end.y >= 0.45)[0]
			var wall := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			shape.shape = BoxShape3D.new()
			(shape.shape as BoxShape3D).size = Vector3(part.size.x + 3.4, 2.0, part.size.z + 3.4)
			wall.add_child(shape)
			root.add_child(wall)
			wall.global_transform = first.global_transform * Transform3D(Basis.IDENTITY, Vector3(part.get_center().x, 1.0, part.get_center().z))
			await get_tree().physics_frame
			await get_tree().physics_frame
		for thing: Node3D in things:
			var faces := _faces(thing)
			var what := "%s %s" % [k, thing.name]
			if not _say(not faces.is_empty(), "W1 %s has a solid (%d faces)" % [what, faces.size() / 3]):
				continue
			var garage := "garage" in String(thing.name)
			if "soft" in broke:
				for b: CollisionObject3D in thing.find_children("*", "CollisionObject3D", true, false):
					b.collision_layer = 0
			var tried := 0
			var through: Array = []
			var missed: Array = []
			for part: AABB in _parts(faces):
				if part.position.y > 1.2 or part.end.y < 0.45:
					continue
				tried += 1
				var reached := false
				var words: Array = []
				for i in (4 if garage else 2):
					var got: Dictionary = await _at(thing, faces, part, WAYS[i][1])
					words.append("%s %s" % [WAYS[i][0], "not tried" if got["off"] == INF else "%.2f" % got["off"]])
					if got["crossed"]:
						through.append("%s %s" % [part.get_center().snapped(Vector3.ONE * 0.1), WAYS[i][0]])
					reached = reached or got["off"] < 0.75
				if not reached and not garage:               # (hemmed in on those two sides: the other two)
					for i in [2, 3]:
						var got: Dictionary = await _at(thing, faces, part, WAYS[i][1])
						if got["crossed"]:
							through.append("%s %s" % [part.get_center().snapped(Vector3.ONE * 0.1), WAYS[i][0]])
						reached = reached or got["off"] < 0.75
				if not reached:
					missed.append("%s (%s)" % [part.get_center().snapped(Vector3.ONE * 0.1), ", ".join(words)])
				if garage:
					print("%s note: %s stopped off its walls, m: %s" % [tag, what, ", ".join(words)])
			_say(tried > 0 and through.is_empty(), "W2 %s: %d parts walked at, through: %s" % [what, tried, "none" if through.is_empty() else ", ".join(through)])
			_say(missed.is_empty(), "W3 %s: every part come up against%s" % [what, "" if missed.is_empty() else " but " + ", ".join(missed)])
			if garage:
				var box := AABB()
				for i in faces.size():
					box = AABB(faces[i], Vector3.ZERO) if i == 0 else box.expand(faces[i])
				for side in [-0.5, 0.5]:
					var local := Vector3(box.get_center().x + side * box.size.x / 2.0, box.end.y + 0.35, box.get_center().z)
					_hold(thing.to_global(local))
					await _wait(1.3)
					var here := _flat(me.global_position)
					var feet := me.global_position.y - _drawn(thing, here)
					_say(absf(feet) < NEAR and me.global_position.y - thing.global_position.y > 2.0, "W4 %s: let go over its roof (%+.1f), feet %.2f m from what is drawn, %.2f m up" % [
						what, side, feet, me.global_position.y - thing.global_position.y])
		print("%s note: %s sides tried %d, not tried %d" % [tag, k, sides[0], sides[1]])
		var most: int = CEILINGS.get(k, (sides[0] + sides[1]) / 3)
		_say(sides[1] <= most, "W5 %s: %d of %d sides not tried, at most %d" % [k, sides[1], sides[0] + sides[1], most])
	_done()
