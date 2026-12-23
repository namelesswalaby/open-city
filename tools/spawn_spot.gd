extends Node
## Check (item 716): where a spawned helicopter and a Borg 220 may stand.
##     -- --host --spawn-spot --port=N
## Builds a slab and a wall high over the city. First it asks Vehicle.find_spot (core/vehicle.gd) as
## the spawn menu does: the helicopter aimed at the wall is moved off it with its whole sweep clear,
## the rotor's tips (the radius and hub in its own file) and the tail's end both short of the wall
## face, and the asker outside the rotor; the Borg 220 aimed beside the player keeps its whole length
## (middle at least 3.7 m) from them. Then it stands the host's player there and drives the real
## request (main.request_spawn): a helicopter boxed in and a Borg at the player's feet are each
## refused with one line to the asker, nothing made and nothing moved; a Borg in the open is made,
## once, with no line, and stays put through a refusal after it. Clear ground is never refused for
## its shape: on a 10-degree hill, 0.6 m over the open slab and 6 m up in the air a car is given a spot.
## But none is let fall on a rail, a person or a car.
## Ends with SPAWNSPOT: PASS or FAIL.
## Faults, each must FAIL: --spawn-unclear (a spot is always returned, the old behaviour),
## --spawn-break=quiet (refused in silence), --spawn-break=anyway (told, then made all the same),
## --spawn-break=level (only level ground at the aimed height will do, as items 716 to 0.1.849 had it),
## --spawn-break=drop (what is under the car it lets fall is not looked at, as 1af96f5b1 had it),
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

func run(m: Node) -> void:
	main = m
	await get_tree().create_timer(2.0).timeout
	Hooks.on("player_told", func(i): told.append(str(i.get("text", ""))))
	var fault := OS.get_cmdline_user_args().has("--spawn-unclear")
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
			["a 1.5 m car", 2.0, Vector3(1.8, 1.5, 4.2), RigidBody3D.new()],
			["a 1.5 m car, wider than what is asked for", 2.0, Vector3(2.6, 1.5, 6.0), RigidBody3D.new()],
			["a 1.8 m person, asked 6 m up", 6.0, Vector3(0.6, 1.8, 0.6), CharacterBody3D.new()]]:
		asked += 1
		var spot := o + Vector3(-300.0 - 40.0 * asked, 0, 0)
		_box(spot + Vector3(0, -0.5, 0), Vector3(20, 1, 20))
		var under: PhysicsBody3D = one[3]
		var shape := CollisionShape3D.new()
		shape.shape = BoxShape3D.new()
		shape.shape.size = one[2]
		under.add_child(shape)
		if under is RigidBody3D:
			under.freeze = true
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
	await _ask("base:borg_220", Transform3D(Basis(), at + Vector3(0, 1, 1.0)))
	_ok(told.size() - told0 == 1 and told.back().begins_with("No room"), "Borg at the asker's feet: told once (%s)" % str(told.slice(told0)))
	_ok(_made() == made0 and _same(_near(o), near0), "Borg at the asker's feet: nothing made, nothing moved")
	# In the open, to one side: made once, nobody told. (A Borg: a helicopter set down on this slab
	# glides off on its skids at 14 m/s, a fault of its own, so it would not stand to be measured.)
	told0 = told.size()
	await _ask("base:borg_220", Transform3D(Basis(), o + Vector3(22, 1, 22)))
	var now := _near(o)
	_ok(_made() == made0 + 1 and now.size() == near0.size() + 1, "a Borg in the open is made, once (%d made)" % (_made() - made0))
	_ok(told.size() == told0, "and nobody is told anything (%s)" % str(told.slice(told0)))
	# And a refusal after it moves nothing that is out.
	told0 = told.size()
	await _ask("base:borg_220", Transform3D(Basis(), me.global_position + Vector3(0, 1, 1.0)))
	_ok(told.size() - told0 == 1 and _made() == made0 + 1, "a second refusal: told once, nothing made (%s, %d made)" % [str(told.slice(told0)), _made() - made0])
	_ok(_same(_near(o), now), "and the Borg out stays where it is (%s, was %s)" % [str(_near(o).values()), str(now.values())])
	_end()

func _end() -> void:
	print("SPAWNSPOT: %s" % ("PASS" if fails.is_empty() else "FAIL"))
	get_tree().quit(0 if fails.is_empty() else 1)
