extends Node
## Check: a shop front's glass breaks (core/windows.gd), for the host and for a guest. Main Street in Oxgate, the
## Phone Shop at 1511.
##     -- --host --shopglass --map=base:region                     the host alone
##     -- --host --shopglass=guest --map=base:region --port=N      the host, and then a guest beside it
##     -- --join=127.0.0.1 --shopglass --map=base:region --port=N  that guest
##   G0  a pane broken before the guest came, and before its square was built, is broken for it too
##   G1  both machines have the shop, its glass whole, every pane of it marked
##   G2  the host shoots a pane: that one is out of the glass on both machines, and no other
##   G3  a shot at the wall under it breaks nothing, nor does the same pane again
##   G4  a guest shoots another pane: gone on both, and every look finds the same panes broken on each
##   G5  a blast breaks those near it, on both
##   G6  the broken front still keeps people out: a walker gets to it, and not in through the hole
##   G7  with the rule "Windows break" off nothing breaks
##   G9  a bullet goes on through the hole into the shop, and stops in there (the shop is 31 m deep); the wall under it still stops one
##   G10 somebody aims, as a player does (the view beside the body), at a thing 5 m inside: hit, through the hole and
##       through glass still whole. The shooter's own machine shows the shot ending there too
##   G8  mended, the glass is the model's own again on both
## In a window it saves pictures in .test/shop_glass/. Ends with SHOPGLASS: PASS or FAIL (n).

const PISTOL := "base:pistol"
const CELL := Vector2i(-66, 79)
const SHOP := "Shop1511"

var main: Node
var windows: Node
var me: Node3D
var guest := 0
var failed := 0
var dir := ""
var _there := false
var _said = null
var _number := 0              # the host's last shot, and the guest's, by the number the guest gave it
var _own_number := 0
var _own: Array = []          # where the guest's own machine showed its last shot ending


func run(m: Node, which: String) -> void:
	main = m
	windows = m.windows
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	var at := Vector3(CELL.x * 100.0 - 32.0, 2.0, CELL.y * 100.0 + 45.0)
	if not multiplayer.is_server():
		await _stand(at)
		_ready_here.rpc_id(1)
		return                       # (the host says what to do from here on)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _stand(at)
	if which == "guest":
		var early: Vector3 = _fronts()[0].global_position
		windows.shot(early)
		await _until(func(): return _there, 150.0)
		if _there:
			guest = multiplayer.get_peers()[0]
		_say(_there, "a guest joined and stands by the shop")
		var both := await _both()
		_say(both.all(func(s): return s["holes"] == 1 and s["which"] == both[0]["which"]), "G0 a pane broken before it came: %s" % [both])
		windows.mend()
		await _wait(1.0)
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/shop_glass")
		DirAccess.make_dir_recursive_absolute(dir)
	await _check()
	if guest != 0:
		_end.rpc_id(guest)
		await _wait(0.5)
	print("SHOPGLASS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _check() -> void:
	var panes := _panes()
	var seen := await _both()
	_say(panes.size() > 0 and seen.all(func(s): return s["panes"] == panes.size() and s["left"] == panes.size() and s["holes"] == 0), "G1 the shop's glass is whole: %s" % [seen])
	if panes.is_empty():
		return
	var fronts := _fronts()
	var first: Node3D = fronts[0]
	var n: Vector3 = first.global_basis.z.normalized()
	var mid := first.global_position
	await _look_at_it(mid, n)
	await _picture("1_whole")
	main.combat.shoot(PISTOL, mid + n * 5.0, mid, 1, [me.get_rid()])
	await _pictures("2_shot", 6)
	await _wait(0.7)
	seen = await _both()
	_say(seen.all(func(s): return s["left"] == panes.size() - 1 and s["holes"] == 1), "G2 the host shoots a pane: %s" % [seen])
	await _picture("3_after")
	# the wall under it, and the same pane
	var ends: Array = []
	Hooks.on("weapon_fired", func(shot: Dictionary) -> void:
		ends.append_array(shot["ends"])
		_number = int(shot.get("number", 0)))
	var side: Vector3 = first.global_basis.x.normalized()
	var wall: Vector3 = mid - Vector3.UP * (first.scale.y * 0.5 + 0.3)
	main.combat.shoot(PISTOL, wall + n * 5.0, wall, 1, [me.get_rid()])
	main.combat.shoot(PISTOL, mid + n * 5.0, mid, 1, [me.get_rid()])
	var deep: Array = ends.map(func(e: Vector3) -> float: return snappedf((mid - e).dot(n), 0.01))      # how far behind the glass each shot ended
	await _wait(0.7)
	seen = await _both()
	_say(seen.all(func(s): return s["left"] == panes.size() - 1 and s["holes"] == 1), "G3 the wall under it, and the same pane again: %s" % [seen])
	_say(deep.size() == 2 and deep[0] < 0.5 and deep[1] > 1.0 and deep[1] < 31.0, "G9 the shot at the wall ended %s m behind the glass, the one through the hole %s m" % [deep[0] if deep.size() > 0 else "?", deep[1] if deep.size() > 1 else "?"])
	var broken := 1
	var t := Time.get_ticks_usec()
	var body: Object = fronts[0].get_parent().get_node("solid")
	for i in 1000:
		windows.lets_through(mid, body)
	print("SHOPGLASS a bullet's question to a shop front costs %.3f ms" % ((Time.get_ticks_usec() - t) / 1000000.0))
	_thing(mid - n * 5.0, n)
	ends.clear()
	_aimed(mid, n)
	await _until(func(): return not ends.is_empty(), 5.0)
	_say(_on_thing(ends, mid, n), "G10 the host aims through the hole at a thing 5 m inside: the shot ended %s m behind the glass" % [_behind(ends, mid, n)])
	if guest != 0 and fronts.size() > 1:
		var to: Vector3 = fronts[1].global_position
		_thing(to - n * 5.0, n)
		for how: String in ["whole glass", "the hole"]:
			ends.clear()
			_own = []
			_number = 0
			_shoot.rpc_id(guest, to, n)
			await _until(func(): return not ends.is_empty() and not _own.is_empty(), 10.0)
			_say(_number != 0 and _number == _own_number and _on_thing(ends, to, n) and _on_thing(_own, to, n), "G10 (the same shot on both) the guest aims through %s at a thing 5 m inside: the host's shot ended %s m behind the glass, its own %s m" % [how, _behind(ends, to, n), _behind(_own, to, n)])
			await _wait(1.0)
		broken += 1
		seen = await _both()
		_say(seen.all(func(s): return s["left"] == panes.size() - broken and s["holes"] == broken), "G4 that other pane is broken: %s" % [seen])
	var hole := await _walk_in(mid, n)
	_say(hole > 0.2 and hole < 1.0, "G6 somebody who walks at the hole is stopped %.2f m outside the glass" % hole)
	# a blast
	Rules.set_value("base:windows_break", false)
	var off: int = windows.blast(mid + n, 8.0)
	main.combat.shoot(PISTOL, fronts[-1].global_position + n * 5.0, fronts[-1].global_position, 1, [me.get_rid()])
	Rules.set_value("base:windows_break", true)
	await _wait(0.7)
	seen = await _both()
	_say(off == 0 and seen.all(func(s): return s["holes"] == broken), "G7 with the rule off: %s" % [seen])
	await _look_at_it(mid, n)
	main.combat.explode(mid + n * 2.0 + side * 2.0, {"radius": 7.0, "damage": 0.0}, 1)
	await _pictures("4_blast", 6)
	await _wait(1.5)
	seen = await _both()
	_say(seen.all(func(s): return s["holes"] > broken and s["left"] + s["holes"] == panes.size()) and seen.all(func(s): return s["holes"] == seen[0]["holes"]), "G5 a blast: %s" % [seen])
	await _picture("5_after")
	windows.mend()
	await _wait(1.0)
	seen = await _both()
	_say(seen.all(func(s): return s["left"] == panes.size() and s["holes"] == 0 and s["own"]), "G8 mended: %s" % [seen])


## On the street before the shop until it has stood there three seconds (a guest is put at the start again as it joins).
func _stand(at: Vector3) -> void:
	var well := 0.0
	var t := 0.0
	while well < 3.0 and t < 120.0:
		if me.global_position.distance_to(at) > 30.0:
			if multiplayer.is_server():
				me.teleport(at)
			else:                            # (only the host may send a player somewhere)
				me.global_position = at
				me.velocity = Vector3.ZERO
			well = 0.0
		await _wait(0.5)
		t += 0.5
		well = well + 0.5 if not _panes().is_empty() else 0.0


## The markers of the shop's panes on this machine ([] while it is not built).
func _panes() -> Array:
	if not main.city.is_loaded(CELL):
		return []
	var shop := (main.city.cell_at(CELL)["root"] as Node).find_child(SHOP, true, false)
	return shop.find_children("pane_*", "Node3D", true, false) if shop != null else []


## What this machine shows of the shop: its panes, those still in its glass, the holes, and whether its glass is the model's own mesh.
func _look() -> Dictionary:
	var panes := _panes()
	if panes.is_empty():
		return {"panes": 0, "left": 0, "holes": 0, "own": false, "which": []}
	var shop: Node = panes[0].get_parent()
	var glass: MeshInstance3D = shop.get_node("glass")
	var faces := 0
	for i in range(0, glass.mesh.get_faces().size(), 3):
		var f := glass.mesh.get_faces()
		faces += int((f[i + 1] - f[i]).cross(f[i + 2] - f[i]).length() > 0.0001)
	return {"panes": panes.size(), "left": faces / 2, "holes": shop.get_children().filter(func(c): return c.is_in_group("broken_windows")).size(), "own": glass.mesh.resource_path != "",
		"which": panes.filter(func(p): return windows.is_broken(p.global_position)).map(func(p): return str(p.name))}


func _both() -> Array:
	var out := [_look()]
	if guest != 0:
		_said = null
		_asked.rpc_id(guest)
		await _until(func(): return _said != null, 8.0)
		out.append(_said if _said != null else {"panes": -1, "left": -1, "holes": -1, "own": false, "which": null})
	_say(out.all(func(s): return s["which"] == out[0]["which"]), "the same panes are broken on each machine: %s" % [out.map(func(s): return s["which"])])
	return out


@rpc("authority", "call_remote", "reliable")
func _asked() -> void:
	_answer.rpc_id(1, _look())


@rpc("any_peer", "call_remote", "reliable")
func _answer(said: Dictionary) -> void:
	_said = said


@rpc("any_peer", "call_remote", "reliable")
func _ready_here() -> void:
	_there = true


@rpc("authority", "call_remote", "reliable")
func _end() -> void:
	get_tree().quit()


## The guest's own shot through the pane at `mid`, and where its own machine showed it ending.
@rpc("authority", "call_remote", "reliable")
func _shoot(mid: Vector3, n: Vector3) -> void:
	_thing(mid - n * 5.0, n)
	main.combat.last_own_shot = {}
	await _aimed(mid, n)
	_shown.rpc_id(1, main.combat.last_own_shot.get("ends", PackedVector3Array()), int(main.combat.last_own_shot.get("number", 0)))


@rpc("any_peer", "call_remote", "reliable")
func _shown(ends: PackedVector3Array, number: int) -> void:
	_own_number = number
	_own = Array(ends)


## This machine's player stands 5 m before the pane at `mid`, its crosshair on the middle of the thing 5 m
## behind it, and fires where a player's shot goes (core/player.gd _aim_shot: core/combat.gd aim_along, pull_trigger).
func _aimed(mid: Vector3, n: Vector3) -> void:
	var from := mid + n * 5.0
	from.y = _floor(from) + 0.1
	if multiplayer.is_server():
		me.teleport(from)
	else:
		me.global_position = from
		me.velocity = Vector3.ZERO
	me.weapon = PISTOL
	me.set_hands(true)
	await _wait(1.0)
	# Where the view is: 0.55 m to the side of the body and above it, as with the sights up (weapons/pistol.json "shoulder").
	# There is no camera without a window, so the line is made here in both, and goes the way a player's does.
	var eye: Vector3 = me.global_position + Vector3.UP * 1.75 + n.cross(Vector3.UP).normalized() * 0.55
	var look := (mid - n * 5.0 - eye).normalized()
	main.combat.pull_trigger(PISTOL, main.combat.aim_along(main.combat.weapons[PISTOL], eye, look, [me.get_rid()])["at"])


## A thing the size of a person, its middle at `at`, on this machine.
func _thing(at: Vector3, n: Vector3) -> void:
	var had := get_node_or_null("Thing")
	if had != null:
		had.name = "Old"
		had.free()
	var body := StaticBody3D.new()
	body.name = "Thing"
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.5, 1.8, 0.3)
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.look_at_from_position(at, at + n)


func _behind(ends: Array, mid: Vector3, n: Vector3) -> Array:
	return ends.map(func(e: Vector3) -> float: return snappedf((mid - e).dot(n), 0.01))


func _on_thing(ends: Array, mid: Vector3, n: Vector3) -> bool:
	return ends.size() == 1 and absf(_behind(ends, mid, n)[0] - 4.85) < 0.1


func _fronts() -> Array:
	return _panes().filter(func(p): return str(p.name).begins_with("pane_front"))


func _floor(at: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 8.0)
	q.exclude = [me.get_rid()]
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if not hit.is_empty() else at.y - 2.0


## Walks straight at a pane for three seconds. How far outside its glass the walker ends.
func _walk_in(mid: Vector3, n: Vector3) -> float:
	var from := mid + n * 3.0
	from.y = _floor(from) + 0.1
	me.teleport(from)
	me.rotation.y = atan2(n.x, n.z)
	await _wait(0.5)
	Input.action_press("move_fwd")
	await _wait(3.0)
	Input.action_release("move_fwd")
	return (me.global_position - mid).dot(n)


func _look_at_it(mid: Vector3, n: Vector3) -> void:
	if dir == "":
		return
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 34.0
	cam.look_at_from_position(mid + n * 7.0 + n.cross(Vector3.UP) * 3.0, mid + n.cross(Vector3.UP) * -0.8 + Vector3.DOWN * 0.3)
	cam.make_current()
	await _wait(0.5)


func _pictures(name_is: String, count: int) -> void:
	for i in count:
		await _wait(0.06)
		await _picture("%s_%d" % [name_is, i])


func _picture(name_is: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(name_is + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _say(ok: bool, what: String) -> void:
	print("SHOPGLASS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
