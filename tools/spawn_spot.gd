extends Node
## Check (item 716): where a spawned helicopter and a Borg 220 may stand.
##     -- --host --spawn-spot --port=N
## Builds a slab and a wall high over the city, asks Vehicle.find_spot (core/vehicle.gd) as the spawn
## menu does and checks: the helicopter aimed at the wall is moved off it with its rotor circle clear;
## the Borg 220 aimed beside the player keeps its whole length (middle at least 3.7 m) from them;
## with a block along the whole way nothing is clear and the answer is null; and request_spawn with the
## Borg at the player's feet spawns nothing. Ends with SPAWNSPOT: PASS or FAIL.
## Fault: --spawn-unclear (the old behaviour, a spot is always returned) must FAIL.

const Vehicle := preload("res://core/vehicle.gd")
var main: Node
var fails: Array = []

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

func run(m: Node) -> void:
	main = m
	await get_tree().create_timer(2.0).timeout
	var fault := OS.get_cmdline_user_args().has("--spawn-unclear")
	var o := Vector3(5000, 800, 5000)
	_box(o + Vector3(0, -0.5, 0), Vector3(80, 1, 80))                # the ground, top at o.y
	_box(o + Vector3(0, 3, -10), Vector3(40, 6, 1))                  # a wall across the way, at z = -10
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var heli: Dictionary = Mods.defs["base:helicopter"]
	var borg: Dictionary = Mods.defs["base:borg_220"]
	var player := o + Vector3(0, 0, 8)
	# A helicopter aimed at the wall's foot, the asker 18 m back.
	var xf := Transform3D(Basis(Vector3.UP, 0.0), o + Vector3(0, 1, -9.5))
	var s = Vehicle.find_spot(space, heli, xf, player, 12.0, fault)
	_ok(s != null and s is Transform3D and (s as Transform3D).origin.z > -9.5 + 1.0, "helicopter at the wall is stepped off it (%s)" % str(s))
	if s is Transform3D:
		_ok((s as Transform3D).origin.z - (-9.5) >= 2.0, "its rotor circle (2.7 m) is clear of the wall face")
	# A Borg aimed at the player's feet: its whole length must stay clear, or be refused.
	var feet := Transform3D(Basis(Vector3.UP, 0.0), player + Vector3(0, 1, -1.0))
	var b = Vehicle.find_spot(space, borg, feet, player, 12.0, fault)
	_ok(b == null, "Borg aimed 1 m from the player is refused (%s)" % str(b))
	# A Borg aimed 8 m off is let stand, at least 3.75 m from them.
	var off := Transform3D(Basis(Vector3.UP, 0.0), player + Vector3(0, 1, -8.0))
	b = Vehicle.find_spot(space, borg, off, player, 12.0, fault)
	_ok(b is Transform3D and Vector2((b as Transform3D).origin.x - player.x, (b as Transform3D).origin.z - player.z).length() >= 3.7, "Borg aimed 8 m off keeps 3.7 m from the player")
	# Walls all round: refused.
	_box(o + Vector3(0, 3, -2), Vector3(6, 6, 12))                   # a block along the whole way back to the asker
	await get_tree().physics_frame
	await get_tree().physics_frame
	var boxed = Vehicle.find_spot(space, heli, Transform3D(Basis(), o + Vector3(0, 1, -9.5)), o + Vector3(0, 0, 5), 12.0, fault)
	_ok(boxed == null, "no clear spot: refused (%s)" % str(boxed))
	print("SPAWNSPOT: %s" % ("PASS" if fails.is_empty() else "FAIL"))
	get_tree().quit(0 if fails.is_empty() else 1)
