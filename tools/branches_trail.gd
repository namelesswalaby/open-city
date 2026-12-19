extends Node
## East 1. Walk the public trail both ways on the region map.
## godot --headless --path . tools/branches_trail.tscn -- --solo --map=base:region --no-capture
const O := Vector3(6679.303, 0, -5310.527)
const X := Vector3(.985528318, 0, -.169510871)
const Z := Vector3(.169510871, 0, .985528318)
const FLAT := Vector3(1, 0, 1)
var main: Node
var me: CharacterBody3D
var failed := false

func _ready() -> void:
	Net.no_capture = true
	call_deferred("_run")

func _at(u: float, v: float, y: float) -> Vector3:
	return O + X*u + Z*v + Vector3.UP*y

func _check(ok: bool, detail: String) -> void:
	print("BRTRAIL ", "ok " if ok else "FAIL ", detail)
	failed = failed or not ok

func _hit(p: Vector3, delta: Vector3) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(p, p+delta, me.collision_mask, [me.get_rid()])
	return me.get_world_3d().direct_space_state.intersect_ray(ray)

func _on_model(p: Vector3, part: String) -> bool:
	var hit := _hit(p+Vector3.UP*.35, Vector3.DOWN*.8)
	return not hit.is_empty() and ("/"+part+"/") in String(hit.collider.get_path())

func _go(p: Vector3) -> bool:
	var before := me.global_position
	me.set("auto_move", true)
	for tick in range(int(((p-before)*FLAT).length()*44)+180):
		var delta := (p-me.global_position)*FLAT
		if delta.length()<.095:
			me.set("auto_move", false)
			return true
		me.rotation.y = atan2(-delta.x,-delta.z)
		await get_tree().physics_frame
		if tick%120==119:
			if me.global_position.distance_to(before)<.4:
				break
			before = me.global_position
	me.set("auto_move", false)
	_check(false, "stuck at %s going to %s" % [me.global_position, p])
	return false

func _trail() -> void:
	# Walk on to the actual promenade and turn along it. The previous check
	# stopped at x=6590.45, still on the feeder path east of a strip of grass.
	var path := [_at(-14.72,90,0),Vector3(6650,0,-5225),Vector3(6615.5,0,-5229),
			Vector3(6603,0,-5229),Vector3(6585,0,-5230),Vector3(6586,0,-5224)]
	for p in path:
		if not await _go(p):
			return
	_check(_on_model(me.global_position,"EastRiverWalk"), "on EastRiverWalk at %s" % me.global_position)
	for i in range(path.size()-2,-1,-1):
		if not await _go(path[i]):
			return
	if await _go(_at(10,90,17.5)):
		_check(absf(me.global_position.y-17.5)<.08 and _on_model(me.global_position,"Parking"),
				"back on P1 at %s" % me.global_position)

func _run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player()==null or main.city==null:
		await get_tree().physics_frame
	me = main.local_player()
	var start := _at(10,90,17.5)
	var join := Vector3(6588,4.15,-5229.93)
	for i in 100:
		me.global_position = start + Vector3.UP*.3
		me.velocity = Vector3.ZERO
		await get_tree().create_timer(.4).timeout
		if i>5 and main.city.idle() and _on_model(start,"Parking") and _on_model(Vector3(6585,4.15,-5230),"EastRiverWalk"):
			break
	_check(_on_model(start,"Parking"),"P1 loaded")
	_check(_on_model(join,"Parking") or _on_model(join,"EastRiverWalk"),"paved join at x=6588")
	_check(_on_model(Vector3(6585,4.15,-5230),"EastRiverWalk"),"promenade loaded")
	var high := Vector3(6614,6.04,-5229)
	_check(_on_model(high,"Parking") and _hit(high+Vector3.UP*.2,Vector3.UP*2.15).is_empty(),
			"paving and headroom in the passage")
	if not failed:
		await _trail()
	print("BRTRAIL: ", "FAIL" if failed else "PASS")
	main.quit_quietly()
