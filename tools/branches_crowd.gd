extends Node
## Check: the Grand Hall at The Branches has its crowd in normal play, not only in the solo visit.
## Headless is fine:
##     godot --headless --path . res://tools/branches_crowd.tscn -- --solo --map=base:region --no-capture
## Puts the player on the hall's floor, waits for the host to gather the crowd (the W1 block's Hall node,
## mods/base/sets/branches_hall.gd), then moves the player 300 m off and waits for it to clear.
## Ends BRANCHESCROWD: PASS, or FAIL saying which. It fails on a W1 block without the Hall node.
const D6 := Vector3(6198.73744, 0, -5303.72271)
const X := Vector3(0.985528318, 0, -0.169510871)
const Z := Vector3(0.169510871, 0, 0.985528318)
const WANT := 24
var main: Node
var failed := false


func _ready() -> void:
	Net.no_capture = true
	call_deferred("run")


func check(ok: bool, what: String) -> bool:
	print("BRANCHESCROWD ", "ok: " if ok else "FAIL ", what)
	if not ok:
		failed = true
	return ok


func live(hall: Node) -> int:
	var n := 0
	for c in hall.get_children():
		if is_instance_valid(c.get("actor")) and not c.actor.dead:
			n += 1
	return n


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	# The hall's centre, on its deck: the visit tool's _court(0, 90, 59.75).
	var centre := D6 + X * -18.0 + Z * 80.0 + Vector3.UP * 59.75
	var hall: Node = null
	var crowd := 0
	var start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 90000:
		me.global_position = centre + Vector3.UP * 1.0
		me.velocity = Vector3.ZERO
		await get_tree().create_timer(0.5).timeout
		hall = get_tree().get_first_node_in_group("branches_hall")
		if hall != null:
			crowd = live(hall)
			if crowd >= WANT:
				break
	if not check(hall != null, "the W1 block's Hall node loaded"):
		return end()
	check(crowd >= WANT, "the crowd gathers round a player in the hall (%d of %d wanted, in %.0f s)" % [crowd, WANT, (Time.get_ticks_msec() - start) / 1000.0])
	# Away 300 m: the host lets them go.
	me.global_position = centre + X * 300.0 + Vector3.UP * 80.0
	var left := crowd
	start = Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 15000:
		me.global_position = centre + X * 300.0 + Vector3.UP * 80.0
		await get_tree().create_timer(0.5).timeout
		left = hall.get_child_count() if is_instance_valid(hall) else 0
		if left == 0:
			break
	check(left == 0, "the crowd clears when nobody is near (%d left)" % left)
	end()


func end() -> void:
	print("BRANCHESCROWD: ", "FAIL" if failed else "PASS")
	main.quit_quietly()
