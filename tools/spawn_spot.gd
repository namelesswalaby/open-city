extends Node
## Check (item 716): where a spawned helicopter and a Borg 220 may stand.
##     -- --host --spawn-spot --port=N
## Builds a slab and a wall high over the city. First it asks Vehicle.find_spot (core/vehicle.gd) as
## the spawn menu does: the helicopter aimed at the wall is moved off it with its whole sweep clear,
## the rotor's tips (the radius and hub in its own file) and the tail's end both short of the wall
## face, and the asker outside the rotor; the Borg 220 aimed beside the player keeps its whole length
## (middle at least 3.7 m) from them. Then it stands the host's player there and drives the real
## request (main.request_spawn): a helicopter boxed in is refused with one line to the asker, nothing
## made and nothing moved; a Borg in the open is made, once, with no line, and stays put through a
## refusal after it. Asked for close by with no room just there, it goes on the nearest clear ground
## round the asker (find_near): a Borg at their feet, a helicopter 4 m ahead with nothing in the way,
## a sedan with a lamp post ahead, and with a wall ahead, when they are told where it stands. Never
## through a wall: in a pen too small for it, refused. Clear ground is never refused for
## its shape: on a 10-degree hill, 0.6 m over the open slab and 6 m up in the air a car is given a spot.
## But none is let fall on a rail, a person or a car, nor set down on a car's roof, nor dropped on a
## post that stands under its middle with no ground round it.
## Nor set nose down on a barrier that reads with the ground as one slope. A deck of frozen props is
## ground. The hull of a boat people can walk on is ground for a bike, not for a car. And a sedan and a Borg asked for on a 15-degree hill are made and upright 2 s after.
## Ends with SPAWNSPOT: PASS or FAIL.
## Faults, each must FAIL: --spawn-unclear (a spot is always returned, the old behaviour),
## --spawn-break=quiet (refused in silence), --spawn-break=anyway (told, then made all the same),
## --spawn-break=level (only level ground at the aimed height will do, as items 716 to 0.1.849 had it),
## --spawn-break=drop (what is under the car it lets fall is not looked at, as 1af96f5b1 had it),
## --spawn-break=roof (another car's roof counts as level ground, as 0d53c71b8 had it),
## --spawn-break=post (with no ground under the corners, the middle is not looked at, as 0d53c71b8 had it),
## --spawn-break=frozen (a frozen prop is no ground either, as a700263c5 had it),
## --spawn-break=middle (the ground under the middle is not compared with the corners', as a700263c5 had it),
## --spawn-break=near (no other place is looked for close by: refused in an empty street, as before),
## --spawn-break=through (a wall between the asker and that other place is not looked for),
## --spawn-break=ray (it is looked for with one ray 1.2 m up, over a 1 m wall, as Iteration 1049 had it),
## --spawn-break=skids (an aircraft's skids and engines may stand in something, as Iteration 1049 had it),
## --spawn-break=shallows (that other place may be in the water, as Iteration 1049 had it),
## --spawn-break=short (an aircraft's step falls 3 m short, its rotor back in the wall; item 716 run 3:
## the wall was compared in its local z with the world's z, so a rotor in the wall passed).

const Vehicle := preload("res://core/vehicle.gd")
var main: Node
var fails: Array = []
var told: Array = []

func _ok(cond: bool, what: String) -> void:
	print("SPOT %s: %s" % ["ok" if cond else "FAIL", what])
	if not cond:
		fails.append(what)

func _box(at: Vector3, size: Vector3) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	b.add_child(c)
	b.position = at
	add_child(b)

func _made() -> int:
	var n := 0
	for list in main.spawned_by.values():
		for v in list:
			if is_instance_valid(v) and not v.is_queued_for_deletion():
				n += 1
	return n

## Every vehicle within 60 m of `o`: instance id -> where it stands (the traffic is far off).
func _near(o: Vector3) -> Dictionary:
	var out := {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and (v as Node3D).global_position.distance_to(o) < 60.0:
			out[v.get_instance_id()] = (v as Node3D).global_position
	return out

func _same(a: Dictionary, b: Dictionary) -> bool:
	if a.size() != b.size():
		return false
	for k in a:
		if not b.has(k) or Vector2(a[k].x - b[k].x, a[k].z - b[k].z).length() > 0.3:
			return false
	return true

func _ask(id: String, xf: Transform3D) -> void:
	main.request_spawn(id, xf)            # (the host asking itself: Net.sender() is its own id)
	for i in 10:
		await get_tree().physics_frame

func _put(me: Node3D, at: Vector3) -> void:
	me.global_position = at + Vector3.UP * 0.2
	if "velocity" in me:
		me.velocity = Vector3.ZERO
	for i in 6:
		await get_tree().physics_frame

## Asked for at `at` by the asker facing -z, with room near: made once, all of it clear of them (`clear` m from
## its middle, an aircraft's whole sweep), upright, on the asker's side of what is ahead, and they are
## told `line` (its beginning) or nothing. `face` is where a wall ahead begins (its near face's z): the whole
## body must be on the asker's side of it. Nothing it is made of may stand in a solid. Then taken away.
func _near_ask(id: String, what: String, me: Node3D, at: Vector3, clear: float, line: String, face := -INF) -> void:
	var had := {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		had[v] = true
	var made0 := _made()
	var told0 := told.size()
	main.request_spawn(id, Transform3D(Basis(), at))
	var stuck: Array = []
	var ends := Vector2(INF, -INF)
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not had.has(v) and v.has_meta("spawned_by"):       # (as it is made, before it falls)
			stuck = _stands_in(v, Mods.defs[id])
			ends = _ends(v, Mods.defs[id])
	for i in 3:
		await get_tree().physics_frame
	var got: Node3D = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not had.has(v) and v.has_meta("spawned_by"):
			got = v
	var said: Array = told.slice(told0)
	var heard: bool = said.is_empty() if line == "" else said.size() == 1 and str(said[0]).begins_with(line)
	if got == null:
		_ok(false, "%s: made (none; told %s)" % [what, str(said)])
		return
	var to := got.global_position - me.global_position
	var free := Vector2(to.x, to.z).length() >= clear and to.length() < 16.0
	if not Mods.defs[id].get("flight", {}).is_empty():
		var sweep: AABB = Vehicle.air_reach(Mods.defs[id])
		var mine: Vector3 = got.global_transform.affine_inverse() * me.global_position
		free = free and (absf(mine.x - sweep.get_center().x) > sweep.size.x * 0.5 or absf(mine.z - sweep.get_center().z) > sweep.size.z * 0.5)
	_ok(_made() == made0 + 1 and free and got.global_basis.y.y > 0.9 and heard, "%s: made once (%d), %.1f m ahead and %.1f m to the side, clear of the asker (%s), told %s" % [what, _made() - made0, -to.z, absf(to.x), free, str(said)])
	_ok(stuck.is_empty(), "%s: no part of it is made inside a solid (%s)" % [what, str(stuck)])
	if face > -INF:
		_ok(ends.x > face, "%s: all of it on the asker's side of the wall (its far edge %.2f m short of the face, its near edge %.2f m)" % [what, ends.x - face, ends.y - face])
	if line == "":
		_ok(-to.z > 0.0, "%s: it stands in front (%.1f m ahead)" % [what, -to.z])
	got.queue_free()
	for i in 3:
		await get_tree().physics_frame

## Which of a vehicle's boxes (its body, and the "solid" list of its file: skids, engines, tail) stand in something.
func _stands_in(v: Node3D, def: Dictionary) -> Array:
	var body := _v3(def["body"])
	var parts: Array = [["body", body, Vector3(0, float(def.get("body_at", 0.25)) + body.y * 0.5, 0)]]
	for sb in def.get("solid", []):
		parts.append(["solid at %s" % str(sb["pos"]), _v3(sb["size"]), _v3(sb["pos"])])
	var out: Array = []
	for p in parts:
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = BoxShape3D.new()
		q.shape.size = p[1]
		q.transform = v.global_transform * Transform3D(Basis(), p[2])
		q.exclude = [(v as CollisionObject3D).get_rid()]
		if not main.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			out.append(p[0])
	return out

## The farthest and nearest z of a vehicle's body, by its four corners (the asker looks along -z).
func _ends(v: Node3D, def: Dictionary) -> Vector2:
	var half := _v3(def["body"]) * 0.5
	var out := Vector2(INF, -INF)
	for c in [Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]:
		var z: float = (v.global_transform * (half * c)).z
		out = Vector2(minf(out.x, z), maxf(out.y, z))
	return out

func _v3(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

## A fresh piece of level ground of its own, 60 m across: its middle.
var _yards := 0
func _yard() -> Vector3:
	_yards += 1
	var y := Vector3(5000, 800, 5000) + Vector3(-300 - 90 * _yards, 0, 600)
	_box(y + Vector3(0, -0.5, 0), Vector3(60, 1, 60))
	return y

## Close by, but not there (Codex on 86bc8370f): a railing under one skid, a wall lower than the asker's
## chest, the shallows; and what a refusal costs.
func _codex(me: Node3D) -> void:
	for side in [-1.0, 1.0]:                          # a 1.15 m railing where one skid would stand, the menu's place and an aimed one
		for ahead in [[4.0, 1.5, "the menu's place"], [8.0, 1.0, "aimed at 8 m"]]:
			var y := _yard()
			_box(y + Vector3(side, 0.575, -7.5), Vector3(0.1, 1.15, 9.0))
			await _put(me, y)
			await _near_ask("base:helicopter", "a helicopter, a railing where its %s skid would be, %s" % ["left" if side < 0 else "right", ahead[2]], me, y + Vector3(0, ahead[1], -ahead[0]), 4.5, "")
	var low := _yard()
	_box(low + Vector3(0, 0.5, -2.5), Vector3(50, 1.0, 0.4))
	await _put(me, low)
	await _near_ask("base:sedan", "a sedan, a long wall 1 m high 2.3 m ahead", me, low + Vector3(0, 1.5, -4), 2.8, "No room ahead: the Sedan is ", low.z - 2.3)
	var pen := _yard()
	for side in 4:
		var way := Vector3(0, 0, -2.7).rotated(Vector3.UP, side * PI * 0.5)
		_box(pen + way + Vector3.UP * 0.5, Vector3(5.8, 1.0, 0.4) if side % 2 == 0 else Vector3(0.4, 1.0, 5.8))
	await _put(me, pen)
	var made0 := _made()
	var told0 := told.size()
	await _ask("base:sedan", Transform3D(Basis(), pen + Vector3(0, 1.5, -2)))
	var out := 0
	for v in main.spawned_by.get(multiplayer.get_unique_id(), []).duplicate():
		if is_instance_valid(v) and v.is_in_group("vehicles") and v.global_position.distance_to(pen) < 30.0:
			var e: Vector3 = (v as Node3D).global_position - pen
			if maxf(absf(e.x), absf(e.z)) > 2.5:
				out += 1
			v.free()
	_ok(out == 0 and (_made() > made0 or (told.size() - told0 == 1 and told.back().begins_with("No room for"))), "a sedan asked for in a pen of 1 m walls: not made beyond them (%d outside, told %s)" % [out, str(told.slice(told0))])
	# Under a low ceiling nothing that flies fits anywhere: every place is tried. What that costs the host.
	var hall := _yard()
	_box(hall + Vector3(0, 3.5, 0), Vector3(60, 1, 60))
	await _put(me, hall)
	for one in [["base:helicopter", hall + Vector3(0, 1.5, -4)], ["base:airliner", hall + Vector3(0, 1.5, -4)]]:
		var took: Array = []
		told0 = told.size()
		for i in 15:
			var t := Time.get_ticks_usec()
			main.request_spawn(one[0], Transform3D(Basis(), one[1]))
			took.append((Time.get_ticks_usec() - t) / 1000.0)
			await get_tree().physics_frame
		took.sort()
		_ok(told.size() - told0 == 15, "%s under a 3 m ceiling: refused (%d of 15 told)" % [one[0], told.size() - told0])
		print("SPOT cost: one refused %s: %.2f ms median, %.2f most, of 15" % [one[0], took[7], took[14]])
	await _shore(me)

## Where a player starts, 25 places in 4 m by 8 headings, asked for 4 m ahead as the menu does when the aim
## hits nothing: a car and a helicopter have somewhere to go (before Iteration 1049: 159 and 3 of 200).
func _street(me: Node3D) -> void:
	var sp: Array = main.map.get("spawn", [0, 1, 6])
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var got := {"base:sedan": 0, "base:helicopter": 0}
	for gx in range(-2, 3):
		for gz in range(-2, 3):
			me.global_position = main.ground(Vector3(float(sp[0]) + gx, float(sp[1]), float(sp[2]) + gz))
			for i in 2:
				await get_tree().physics_frame
			for k in 8:
				var turned := Basis(Vector3.UP, k * TAU / 8.0)
				var ask := Transform3D(turned, me.global_position - turned.z * 4.0 + Vector3.UP * 1.5)
				for id in got:
					var spot = Vehicle.find_spot(space, Mods.defs[id], ask, me.global_position, 12.0, false)
					if spot == null:
						spot = Vehicle.find_near(space, Mods.defs[id], ask, me.global_position, 0.5, main.city.water_at)
					got[id] += 1 if spot != null else 0
	for id in got:
		_ok(got[id] >= 190, "%s asked for in the street where a player starts: %d of 200 have a place (at least 190)" % [id, got[id]])

## On a shore, asked for at the asker's own feet as they face the water: not in it. Real shores of the map.
func _shore(me: Node3D) -> void:
	var city = main.city
	var found := 0
	var made := 0
	for way in 16:
		var d := Vector3(sin(way * TAU / 16.0), 0, cos(way * TAU / 16.0))
		var line := Vector3.INF
		var was := false
		for i in range(20, 4000):                    # (outwards: the last dry metre before water that gets 0.3 to 1 m deep in 3.5 m)
			var p := d * float(i)
			var dry: bool = city.surface(p.x, p.z) > city.water_at(p.x, p.z) + 0.05
			var q := p + d * 3.5
			var deep: float = city.water_at(q.x, q.z) - city.surface(q.x, q.z)
			if dry and deep > 0.3 and deep < 1.0:
				line = p
				was = true
				break
		if not was:
			continue
		found += 1
		me.global_position = Vector3(line.x, city.surface(line.x, line.z) + 0.3, line.z)
		if "velocity" in me:
			me.velocity = Vector3.ZERO
		await get_tree().create_timer(3.0).timeout
		var had := {}
		for v in get_tree().get_nodes_in_group("vehicles"):
			had[v] = true
		var told0 := told.size()
		main.request_spawn("base:sedan", Transform3D(Basis.looking_at(d, Vector3.UP), me.global_position + d * 0.5 + Vector3.UP))
		var got: Node3D = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			if not had.has(v) and v.has_meta("spawned_by"):
				got = v
		var wet := -INF
		if got != null:
			made += 1
			var half := _v3(Mods.defs["base:sedan"]["body"]) * 0.5
			for c in [Vector3.ZERO, Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]:
				var p: Vector3 = got.global_transform * (half * c)
				wet = maxf(wet, city.water_at(p.x, p.z) - city.surface(p.x, p.z))
			for i in 3:                                  # (its first frame is done with it before it goes)
				await get_tree().physics_frame
			got.queue_free()
		_ok(got == null or wet <= 0.0, "a sedan on the shore at (%.0f, %.0f), facing the water: %s (told %s)" % [line.x, line.z, "refused" if got == null else "in water %.2f m deep" % wet if wet > 0.0 else "on dry land", str(told.slice(told0))])
		if found >= 5:
			break
	_ok(found > 0 and made > 0, "shores tried: %d, cars made: %d" % [found, made])

func run(m: Node) -> void:
	main = m
	await get_tree().create_timer(2.0).timeout
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	var fault := OS.get_cmdline_user_args().has("--spawn-unclear")
	await _street(main.local_player())
	var o := Vector3(5000, 800, 5000)
	_box(o + Vector3(0, -0.5, 0), Vector3(80, 1, 80))                # the ground, top at o.y
	_box(o + Vector3(0, 3, -10), Vector3(40, 6, 1))                  # a wall across the way, its face at z = -9.5
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var borg: Dictionary = Mods.defs["base:borg_220"]
	var player := o + Vector3(0, 0, 8)
	var face := o.z - 9.5                                             # the wall's face, in the world (Dave, run 3: not the local -9.5)
	for id in ["base:helicopter", "base:police_helicopter"]:
		var d: Dictionary = Mods.defs[id]
		var rotor: Dictionary = d["flight"]["rotor"]
		var rad := float(rotor.get("radius", 0.0))
		var hub_z := float(rotor.get("hub", [0, 0, 0])[2])
		var tail := 0.0                                               # how far the tail reaches back (-z), from the file's solid boxes
		for sb in d.get("solid", []):
			tail = minf(tail, float(sb["pos"][2]) - float(sb["size"][2]) * 0.5)
		_ok(rad >= 4.0 and tail < -2.0, "%s: its file gives the rotor (%.1f m of blade) and the tail (%.1f m back)" % [id, rad, tail])
		# Aimed at the wall's foot, the asker 18 m back.
		var xf := Transform3D(Basis(Vector3.UP, 0.0), o + Vector3(0, 1, -9.5))
		var s = Vehicle.find_spot(space, d, xf, player, 12.0, fault)
		_ok(s is Transform3D, "%s at the wall is given a spot (%s)" % [id, str(s)])
		if s is Transform3D:
			var z: float = (s as Transform3D).origin.z
			_ok(z + hub_z - rad > face, "%s: its rotor tips (%.2f m clear) are short of the wall face" % [id, z + hub_z - rad - face])
			_ok(z + tail > face, "%s: its tail's end (%.2f m clear) is short of the wall face" % [id, z + tail - face])
			_ok(player.z - (z + hub_z) > rad, "%s: the asker (%.2f m from the hub) is outside the rotor" % [id, player.z - (z + hub_z)])
	# A Borg aimed at the player's feet: its whole length must stay clear, or be refused.
	var feet := Transform3D(Basis(Vector3.UP, 0.0), player + Vector3(0, 1, -1.0))
	var b = Vehicle.find_spot(space, borg, feet, player, 12.0, fault)
	_ok(b == null, "Borg aimed 1 m from the player is refused (%s)" % str(b))
	# A Borg aimed 8 m off is let stand, at least 3.75 m from them.
	var off := Transform3D(Basis(Vector3.UP, 0.0), player + Vector3(0, 1, -8.0))
	b = Vehicle.find_spot(space, borg, off, player, 12.0, fault)
	_ok(b is Transform3D and Vector2((b as Transform3D).origin.x - player.x, (b as Transform3D).origin.z - player.z).length() >= 3.7, "Borg aimed 8 m off keeps 3.7 m from the player")

	# Clear of every wall and of the asker, only the ground is not level at the aimed height: still a spot.
	var hill := StaticBody3D.new()
	var hill_shape := CollisionShape3D.new()
	var hill_box := BoxShape3D.new()
	hill_box.size = Vector3(60, 1, 60)
	hill_shape.shape = hill_box
	hill.add_child(hill_shape)
	add_child(hill)
	hill.global_transform = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(10.0)), o + Vector3(200, 0, 0))
	await get_tree().physics_frame
	await get_tree().physics_frame
	var up := Vector3(0, 0.5 / cos(deg_to_rad(10.0)), 0)                # from the hill's middle to its top
	b = Vehicle.find_spot(space, borg, Transform3D(Basis(), hill.global_position + up + Vector3.UP), hill.global_position + Vector3(0, -2.5, 14), 12.0, fault)
	_ok(b is Transform3D, "a Borg on a 10-degree hill, nothing near it, is given a spot (%s)" % str(b))
	var sedan: Dictionary = Mods.defs["base:sedan"]
	for high in [0.6, 6.0]:
		var ask := Transform3D(Basis(), o + Vector3(22, high, 22))
		b = Vehicle.find_spot(space, sedan, ask, player, 12.0, fault)
		_ok(b is Transform3D and (b as Transform3D).origin.distance_to(ask.origin) < 0.01, "a sedan asked for %.1f m over open ground is put there (%s)" % [high, str(b)])

	# And its fall is looked at (Codex on 1af96f5b1: the sill cleared a rail, no second step fitted, and
	# the car was let down on the rail). A car of the default size with the asker 3.4 m off, so that
	# there is one step or two; `under` stands beneath it. Each alone, on its own ground.
	var asked := 0
	for one: Array in [
			["a 0.9 m rail", 1.0, Vector3(3, 0.9, 0.1), StaticBody3D.new()],
			["a 0.6 m rail, asked 0.6 m up", 0.6, Vector3(3, 0.6, 0.1), StaticBody3D.new()],
			["a 1.8 m person", 2.0, Vector3(0.6, 1.8, 0.6), CharacterBody3D.new()],
			["a 1.5 m car", 2.0, Vector3(1.8, 1.5, 4.2), VehicleBody3D.new()],
			["a 1.5 m car, wider than what is asked for", 2.0, Vector3(2.6, 1.5, 6.0), VehicleBody3D.new()],
			["a loose 1.5 m crate", 2.0, Vector3(1.8, 1.5, 4.2), RigidBody3D.new()],
			["a 1.8 m person, asked 6 m up", 6.0, Vector3(0.6, 1.8, 0.6), CharacterBody3D.new()]]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		_box(spot + Vector3(0, -0.5, 0), Vector3(20, 1, 20))
		var under: PhysicsBody3D = one[3]
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = one[2]
		under.add_child(shape)
		if under is VehicleBody3D:
			under.freeze = true                      # (as one the network or the traffic holds still: a car all the same)
		elif under is RigidBody3D:
			under.gravity_scale = 0.0                # (it could move; it just does not fall)
		under.position = spot + Vector3(0, one[2].y * 0.5, 0)
		var ask := Transform3D(Basis(), spot + Vector3(0, one[1], 0))
		await get_tree().physics_frame
		await get_tree().physics_frame
		b = Vehicle.find_spot(space, {}, ask, spot + Vector3(0, 0, 3.4), 12.0, fault)
		_ok(b is Transform3D, "%s: the same place with nothing there is given (%s)" % [one[0], str(b)])
		add_child(under)
		await get_tree().physics_frame
		await get_tree().physics_frame
		b = Vehicle.find_spot(space, {}, ask, spot + Vector3(0, 0, 3.4), 12.0, fault)
		_ok(b == null, "%s underneath: refused, not dropped on it (%s)" % [one[0], str(b)])

	# Aimed at a car's roof (the menu asks 1 m over the point it hits): the roof is level and wide, and is
	# not ground (Codex on 0d53c71b8). With room to step back, the car is put on the ground beside it.
	for back in [3.4, 12.0]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		_box(spot + Vector3(0, -0.5, 0), Vector3(30, 1, 30))
		var other := VehicleBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(2.6, 1.5, 6.0)
		other.add_child(shape)
		other.freeze = true
		other.position = spot + Vector3(0, 0.75, 0)
		add_child(other)
		await get_tree().physics_frame
		await get_tree().physics_frame
		b = Vehicle.find_spot(space, {}, Transform3D(Basis(), spot + Vector3(0, 2.5, 0)), spot + Vector3(0, 0, back), 12.0, fault)
		if back < 5.0:
			_ok(b == null, "aimed at a car's roof, no room beside it: refused, not set on the roof (%s)" % str(b))
		else:
			_ok(b is Transform3D and (b as Transform3D).origin.y < spot.y + 0.7 and (b as Transform3D).origin.z - spot.z > 3.0 + 2.1, "aimed at a car's roof, 12 m of room: put on the ground clear of it (%s)" % str((b as Transform3D).origin - spot if b is Transform3D else b))

	# A stage of frozen props is ground (Emmett, 2026-12-23): asked for over it, a car is set on it.
	asked += 1
	var deck_at := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
	_box(deck_at + Vector3(0, -0.5, 0), Vector3(30, 1, 30))
	for i in 4:
		var plank := RigidBody3D.new()
		var plank_shape := CollisionShape3D.new()
		plank_shape.shape = BoxShape3D.new()
		plank_shape.shape.size = Vector3(8, 0.4, 2)
		plank.add_child(plank_shape)
		plank.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		plank.freeze = true
		plank.position = deck_at + Vector3(0, 1.3, -3 + 2 * i)      # (their tops at 1.5 m)
		add_child(plank)
	await get_tree().physics_frame
	await get_tree().physics_frame
	b = Vehicle.find_spot(space, {}, Transform3D(Basis(), deck_at + Vector3(0, 2.5, 0)), deck_at + Vector3(0, 0, 3.0), 12.0, fault)
	_ok(b is Transform3D and (b as Transform3D).origin.y > deck_at.y + 1.5 and (b as Transform3D).origin.y < deck_at.y + 2.6, "a car asked for on a deck of frozen planks is set on it (%s)" % str(b))

	# The hull of a boat people can walk on is ground for a bike, and for a bike alone; a boat nobody walks on
	# and a bus, which is walked in, are ground for nothing (Emmett, 2026-12-23).
	var with_boat := GDScript.new()
	with_boat.source_code = "extends VehicleBody3D\nvar boat := {}\n"
	with_boat.reload()
	var bike: Dictionary = Mods.defs["base:motorcycle"]
	b = Vehicle.find_spot(space, {"bike": null}, Transform3D(Basis(), o + Vector3(-300, 1, 0)), o + Vector3(-300, 0, 5), 12.0, fault)
	_ok(b is Transform3D, "a mod's vehicle whose file says \"bike\": null is put down like any other (%s)" % str(b))
	for one: Array in [["a walkable boat", true, true, bike, true], ["a walkable boat", true, true, sedan, false], ["a boat nobody walks on", true, false, bike, false], ["a bus", false, true, bike, false]]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		var hull: VehicleBody3D = with_boat.new()
		hull.boat = {"draft": 0.5} if one[1] else {}
		if one[2]:
			hull.add_to_group("walkable")
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(12, 1, 12)
		hull.add_child(shape)
		hull.freeze = true
		hull.position = spot + Vector3(0, -0.5, 0)
		add_child(hull)
		await get_tree().physics_frame
		await get_tree().physics_frame
		for high in [1.0, 3.0]:                   # (set down on it; let fall on it)
			b = Vehicle.find_spot(space, one[3], Transform3D(Basis(), spot + Vector3(0, high, 0)), spot + Vector3(0, 0, 3.4), 12.0, fault)
			_ok((b is Transform3D) == one[4], "%s, %.0f m over the hull of %s: %s (%s)" % ["a motorcycle" if one[3] == bike else "a sedan", high, one[0], "given" if one[4] else "refused", str(b)])

	# A barrier 0.8 m high and 0.3 m thick under both front corners, the ground rising 6 degrees to the
	# asker: top and slope read as one plane. With no room to step back, refused; with room, put clear of it.
	for one: Array in [[1.0, 3.0], [1.5, 3.0], [1.0, 12.0], [1.5, 12.0]]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		var ramp := StaticBody3D.new()
		var ramp_shape := CollisionShape3D.new()
		ramp_shape.shape = BoxShape3D.new()
		ramp_shape.shape.size = Vector3(30, 1, 36)
		ramp.add_child(ramp_shape)
		add_child(ramp)
		var lean := Basis(Vector3.RIGHT, deg_to_rad(-6.0))
		ramp.global_transform = Transform3D(lean, spot - lean.y * 0.5)      # (the ground under the middle at `spot`)
		var foot := -2.15 * tan(deg_to_rad(6.0))
		_box(spot + Vector3(0, foot + 0.3, -2.15), Vector3(6, 1.0, 0.3))     # (its top 0.8 m over the ground at its foot)
		await get_tree().physics_frame
		await get_tree().physics_frame
		b = Vehicle.find_spot(space, {}, Transform3D(Basis(), spot + Vector3(0, one[0], 0)), spot + Vector3(0, 0, one[1]), 12.0, fault)
		if one[1] < 5.0:
			_ok(b == null, "a barrier under the nose on a slope, asked %.1f m up, no room: refused (%s)" % [one[0], str(b)])
		else:
			_ok(b is Transform3D and (b as Transform3D).origin.z - spot.z > 0.1, "a barrier under the nose on a slope, asked %.1f m up, room to step back: put clear of it (%s)" % [one[0], str(b)])

	# Over nothing at all but what stands under its middle: no corner finds it (Codex on 0d53c71b8).
	for one: Array in [["a post", Vector3(0.4, 30, 0.4), StaticBody3D.new(), 1.0], ["a narrow wall, 40 m down", Vector3(0.3, 2, 3.0), StaticBody3D.new(), 41.0], ["a person", Vector3(0.6, 1.8, 0.6), CharacterBody3D.new(), 1.0]]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		var ask := Transform3D(Basis(Vector3.UP, 0.6), spot)
		b = Vehicle.find_spot(space, {}, ask, spot + Vector3(0, 0, 3.0), 12.0, fault)
		_ok(b is Transform3D, "%s, over nothing: the same place with nothing there is given (%s)" % [one[0], str(b)])
		var under: PhysicsBody3D = one[2]
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = one[1]
		under.add_child(shape)
		under.position = spot - Vector3(0, float(one[3]) + one[1].y * 0.5, 0)
		add_child(under)
		await get_tree().physics_frame
		await get_tree().physics_frame
		b = Vehicle.find_spot(space, {}, ask, spot + Vector3(0, 0, 3.0), 12.0, fault)
		_ok(b == null, "%s under the middle, no ground at the corners: refused (%s)" % [one[0], str(b)])

	# The real request. The host's player stands on the slab; a block runs from the wall back to them.
	var me := main.players.get_node_or_null(str(multiplayer.get_unique_id())) as Node3D
	_ok(me != null, "the host's player is there to ask")
	if me == null:
		_end()
		return
	_box(o + Vector3(0, 3, -2), Vector3(6, 6, 12))                   # a block along the whole way back to the asker
	me.global_position = o + Vector3(0, 0.2, 5)
	if "velocity" in me:
		me.velocity = Vector3.ZERO
	for i in 6:
		await get_tree().physics_frame
	var made0 := _made()
	var near0 := _near(o)
	var told0 := told.size()
	await _ask("base:helicopter", Transform3D(Basis(), o + Vector3(0, 1, -9.5)))
	_ok(told.size() - told0 == 1 and told.back().begins_with("No room"), "boxed-in helicopter: the asker is told once (%s)" % str(told.slice(told0)))
	_ok(_made() == made0 and _same(_near(o), near0), "boxed-in helicopter: nothing made, nothing moved (%d made, %d near)" % [_made() - made0, _near(o).size()])
	told0 = told.size()
	var at: Vector3 = me.global_position
	await _near_ask("base:borg_220", "a Borg at the asker's feet, a wall behind it", me, at + Vector3(0, 1, 1.0), 3.7, "No room ahead: the Borg 220 is behind you.")
	# Close by, on ground of its own: what the menu asks with nothing aimed at, 4 m ahead and 1.5 m up.
	var yard := o + Vector3(-200, 0, 300)
	_box(yard + Vector3(0, -0.5, 0), Vector3(80, 1, 80))
	await _put(me, yard)
	var menu_at := yard + Vector3(0, 1.5, -4)
	await _near_ask("base:helicopter", "a helicopter from the menu in the open", me, menu_at, 4.5, "")
	_box(yard + Vector3(0, 3, -3.2), Vector3(0.3, 6, 0.3))
	await _put(me, yard)
	await _near_ask("base:sedan", "a sedan, a lamp post 3 m ahead", me, menu_at, 2.8, "")
	_box(yard + Vector3(0, 3, -2.5), Vector3(40, 6, 0.4))
	await _put(me, yard)
	await _near_ask("base:sedan", "a sedan, a long wall 2.3 m ahead", me, menu_at, 2.8, "No room ahead: the Sedan is ", yard.z - 2.3)
	# A pen 5 m across: no room in it, all the room in the world outside.
	var pen := yard + Vector3(25, 0, 25)
	for side in 4:
		var way := Vector3(0, 0, -2.7).rotated(Vector3.UP, side * PI * 0.5)
		_box(pen + way + Vector3.UP * 2.0, Vector3(5.8, 4, 0.4) if side % 2 == 0 else Vector3(0.4, 4, 5.8))
	await _put(me, pen)
	for id in ["base:borg_220", "base:helicopter"]:
		told0 = told.size()
		await _ask(id, Transform3D(Basis(), pen + Vector3(0, 1.5, -2)))
		_ok(told.size() - told0 == 1 and told.back().begins_with("No room for") and _made() == made0, "%s asked for in a pen 5 m across: told once, nothing made outside it (%s, %d made)" % [id, str(told.slice(told0)), _made() - made0])
		for v in main.spawned_by.get(multiplayer.get_unique_id(), []):
			if is_instance_valid(v) and v.is_in_group("vehicles"):
				v.free()
	await _put(me, o + Vector3(0, 0, 5))
	# In the open, to one side: made once, nobody told. (A Borg: a helicopter set down on this slab
	# glides off on its skids at 14 m/s, a fault of its own, so it would not stand to be measured.)
	told0 = told.size()
	await _ask("base:borg_220", Transform3D(Basis(), o + Vector3(22, 1, 22)))
	var now := _near(o)
	_ok(_made() == made0 + 1 and now.size() == near0.size() + 1, "a Borg in the open is made, once (%d made)" % (_made() - made0))
	_ok(told.size() == told0, "and nobody is told anything (%s)" % str(told.slice(told0)))
	# And a refusal after it moves nothing that is out.
	told0 = told.size()
	await _ask("base:helicopter", Transform3D(Basis(), o + Vector3(0, 1, -9.5)))
	_ok(told.size() - told0 == 1 and _made() == made0 + 1, "a second refusal: told once, nothing made (%s, %d made)" % [str(told.slice(told0)), _made() - made0])
	_ok(_same(_near(o), now), "and the Borg out stays where it is (%s, was %s)" % [str(_near(o).values()), str(now.values())])
	# A car asked for on a hill of 15 degrees is made, and stands: the real request, the real car.
	var steep := StaticBody3D.new()
	var steep_shape := CollisionShape3D.new()
	steep_shape.shape = BoxShape3D.new()
	steep_shape.shape.size = Vector3(80, 1, 80)
	steep.add_child(steep_shape)
	add_child(steep)
	var tilt := Basis(Vector3.RIGHT, deg_to_rad(15.0))
	var top := o + Vector3(400, 0, 0)
	steep.global_transform = Transform3D(tilt, top - tilt.y * 0.5)
	for one: Array in [["base:sedan", 0.0], ["base:sedan", PI * 0.5], ["base:borg_220", 0.0]]:
		me.global_position = top + Vector3(0, -12.0 * tan(deg_to_rad(15.0)) + 0.2, 12)
		if "velocity" in me:
			me.velocity = Vector3.ZERO
		for i in 6:
			await get_tree().physics_frame
		var were := _near(top)
		told0 = told.size()
		main.request_spawn(one[0], Transform3D(Basis(Vector3.UP, one[1]), top + Vector3.UP))
		await get_tree().create_timer(2.0).timeout
		var car: Node3D = null
		for v in get_tree().get_nodes_in_group("vehicles"):
			if not were.has(v.get_instance_id()) and (v as Node3D).global_position.distance_to(top) < 60.0:
				car = v
		var straight := car.global_basis.y.y if car != null else -1.0
		_ok(car != null and told.size() == told0 and straight > 0.9, "%s facing %s a 15-degree hill is made, and upright after 2 s (up %.2f; %s; %s)" % [one[0], "along" if one[1] == 0.0 else "across", straight, str(car.global_position - top) if car else "none", str(told.slice(told0))])
		if car != null:
			car.queue_free()
			await get_tree().physics_frame
			await get_tree().physics_frame
	await _codex(me)
	_end()

func _end() -> void:
	print("SPAWNSPOT: %s" % ("PASS" if fails.is_empty() else "FAIL"))
	get_tree().quit(0 if fails.is_empty() else 1)
