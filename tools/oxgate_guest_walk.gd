extends Node
## Check, both halves: what a GUEST gets on foot in Oxgate's districts (east, south, north, flats, cereal, main; "st" the streets
## between them, on request), square by square, against what the host has.
##     godot --headless --path . tools/oxgate_guest_walk.tscn -- --host --map=base:region --bake=off --port=N
##     godot --headless --path . tools/oxgate_guest_walk.tscn -- --join=127.0.0.1 --map=base:region --bake=off --port=N
## The host's switches: --guestwalk=east,south (the districts; all six by default), --guestwalk-squares=east_a,flats_b (only those,
## without "oxgate_"), --guestwalk-every=K (every Kth square). The host teleports the guest to each square and compares:
##   G1 the square loads on the guest, with ground under it (81 rays; the top surface as the host's, within 10 cm)
##   G2 the square's own pieces: every collision shape, mesh and multimesh under its root, by place and size, as the host's
##   G3 its cars and props: each of the host's in the square is on the guest, within 2 m, and the guest has none the host has not
##   G4 the guest walks by the forward key along a pavement (or across the middle): it does not fall, gets as far as the host's
##      own sweep of the line says it can, and the host's copy of it is within 2.5 m of where the guest says it is
##   G5 no script or engine error printed on either copy
## Ends with OXGATE_GUEST_WALK: PASS or FAIL (n). Made faults, on the host's line, acted on by the guest alone, each must FAIL:
##   --guestwalk-break=ground   the guest's copy of the square has no solid under it (G1, G4)
##   --guestwalk-break=piece    one building of the square is taken out of the guest's copy (G1 or G2)
##   --guestwalk-break=thing    the guest loses its copy of one car or prop (G3)
##   --guestwalk-break=post     a wall stands across the guest's walk, on its screen only (G4)
##   --guestwalk-break=bare     the host's own copy has no ground where the walk starts (G4: it used to pass, not walked)
##   --guestwalk-break=error    the guest prints an error (G5)
## Several at once, comma separated, go one to a square in turn (the first to the first square...): each must show its own FAIL line.
## A square with no car or prop cannot show "thing": break it on a district that has some (flats, north).

const DISTRICTS := {
	"east": ["east_"], "south": ["south_"], "north": ["north_"], "flats": ["flats_"],
	"cereal": ["cereal_", "glass_", "packing_", "mill_", "mills_"], "main": ["main_", "mainsouth_", "mainnorth_"], "st": ["st_"],
}
const SKIP := ["oxgate_st_33_80"]
const FIXED := 1
const WALK := 14.0

var main: Node
var city: Node
var me: Node3D
var failed := 0
var guest := 0
var broke := ""
var _rep = null
var _errors: Array = []
var _lock := Mutex.new()


class ErrLog extends Logger:
	var owner_node: Node

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != Logger.ERROR_TYPE_WARNING:
			owner_node.note_error("%s:%d %s %s" % [file.get_file(), line, function, rationale if rationale != "" else code])


func note_error(s: String) -> void:
	_lock.lock()
	_errors.append(s)
	_lock.unlock()


func _ready() -> void:
	var log := ErrLog.new()
	log.owner_node = self
	OS.add_logger(log)
	call_deferred("run")


func _arg(key: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(key + "="):
			return a.get_slice("=", 1)
	return ""


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if not multiplayer.is_server():
		await _guest_half()
		return
	broke = _arg("--guestwalk-break")
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 900.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_fail("no guest joined")
		_finish(0, 0)
		return
	guest = int(multiplayer.get_peers()[0])
	await _wait(2.0)
	var squares := _squares()
	print("OXGATE_GUEST_WALK: %d squares" % squares.size())
	var done := 0
	var bad := 0
	for s: Array in squares:
		var before := failed
		var breaks: Array = broke.split(",", false)
		if not await _square(s[0], s[1], s[2], str(breaks[done]) if done < breaks.size() else ""):
			break
		done += 1
		bad += 1 if failed > before else 0
		if done % 10 == 0:
			print("OXGATE_GUEST_WALK ... %d of %d squares, %d with faults (%s)" % [done, squares.size(), bad, s[2]])
	var theirs = await _ask("errors", [])
	if theirs == null:
		_fail("G5 the guest did not answer")
	elif not theirs["errors"].is_empty():
		_fail("G5 the guest printed %d errors: %s" % [theirs["errors"].size(), str(theirs["errors"].slice(0, 4))])
	if not _errors.is_empty():
		_fail("G5 the host printed %d errors: %s" % [_errors.size(), str(_errors.slice(0, 4))])
	_finish(done, squares.size())


func _finish(done: int, of: int) -> void:
	var ok := failed == 0 and done == of and of > 0
	print("OXGATE_GUEST_WALK: %s (%d of %d squares, %d faults)" % ["PASS" if ok else "FAIL", done, of, failed])
	if guest != 0 and multiplayer.get_peers().has(guest):
		_ans.rpc_id(guest, {"finished": true})
		await _wait(1.0)
	get_tree().quit(0 if ok else 1)


func _fail(what: String) -> void:
	failed += 1
	print("OXGATE_GUEST_WALK FAIL %s" % what)


## [cell, block, district], district by district, each in the map's order.
func _squares() -> Array:
	var want: Array = _arg("--guestwalk").split(",", false) if _arg("--guestwalk") != "" else ["east", "south", "north", "flats", "cereal", "main"]
	var only: Array = _arg("--guestwalk-squares").split(",", false)
	var every := maxi(1, int(_arg("--guestwalk-every"))) if _arg("--guestwalk-every") != "" else 1
	var out := []
	for d: String in want:
		var mine := []
		for c: Dictionary in city.map.get("cells", []):
			var block := str(c.get("block", "")).trim_prefix("base:")
			if block in SKIP or block.contains("sightlines"):
				continue
			if (DISTRICTS.get(d, []) as Array).any(func(p): return block.begins_with("oxgate_" + p)):
				if only.is_empty() or block.trim_prefix("oxgate_") in only:
					mine.append([Vector2i(int(c["at"][0]), int(c["at"][1])), block, d])
		for i in mine.size():
			if i % every == 0:
				out.append(mine[i])
	return out


func _square(k: Vector2i, block: String, district: String, fault: String) -> bool:
	var at := Vector3(k.x * 100.0, 0.0, k.y * 100.0)
	at.y = _h(at.x, at.z) + 0.6
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	if gp == null:
		_fail("%s: the guest is gone" % block)
		return false
	gp.teleport.rpc_id(guest, at)
	var loaded = await _ask("load", [k], 90.0)
	var t := 0.0
	while not (city.is_live(k)) and t < 60.0:
		await _wait(0.25)
		t += 0.25
	if not city.is_live(k):
		_fail("%s: the host never woke the square" % block)
		return true
	if loaded == null:
		_fail("G1 %s: the guest did not answer" % block)
		return true
	if not loaded["loaded"]:
		_fail("G1 %s: the square did not load on the guest in %.0f s" % [block, loaded["after"]])
		return true
	await _wait(0.6)
	if fault == "bare":
		print("OXGATE_GUEST_WALK made fault 'bare' on %s" % block)
	elif fault != "":
		print("OXGATE_GUEST_WALK made fault '%s' on %s" % [fault, block])
		await _ask("break", [fault, k])
		await _wait(0.5)
	var theirs = await _ask("look", [k], 40.0)
	var mine := _look(k)
	if theirs == null:
		_fail("G1 %s: the guest did not answer" % block)
		return true
	_ground(block, mine["floor"], theirs["floor"])
	_pieces(block, mine["pieces"], theirs["pieces"])
	await _things(block, mine["things"], theirs["things"])
	if fault == "bare":
		_break("ground", k)
		await _wait(0.2)
	await _walk(k, block, gp, fault == "post")
	return true


func _ground(block: String, a: PackedFloat32Array, b: PackedFloat32Array) -> void:
	var holes := 0
	var off := 0
	var worst := 0.0
	var where := ""
	for i in a.size():
		if a[i] < -999.0:
			continue
		if b[i] < -999.0:
			holes += 1
			where = "(%d, %d)" % [i % 9, i / 9]
		elif absf(a[i] - b[i]) > 0.1:
			off += 1
			if absf(a[i] - b[i]) > worst:
				worst = absf(a[i] - b[i])
				where = "(%d, %d): host %.2f, guest %.2f" % [i % 9, i / 9, a[i], b[i]]
	if holes > 0 or off > 0:
		_fail("G1 %s: the guest's ground is not the host's: %d places with none, %d at another height, e.g. %s" % [block, holes, off, where])


func _pieces(block: String, a: Dictionary, b: Dictionary) -> void:
	var lack := []
	var extra := []
	for key in a:
		if int(b.get(key, 0)) < int(a[key]):
			lack.append(key)
	for key in b:
		if int(a.get(key, 0)) < int(b[key]):
			extra.append(key)
	if not lack.is_empty() or not extra.is_empty():
		_fail("G2 %s: the guest's square is not the host's: lacks %d %s, has %d more %s" % [block, lack.size(), str(lack.slice(0, 3)), extra.size(), str(extra.slice(0, 3))])


func _things(block: String, a: Dictionary, b: Dictionary) -> void:
	var names := {}
	for n in a:
		names[n] = true
	for n in b:
		names[n] = true
	var other: Array = names.keys()
	# (one on the square's edge can be inside it on one copy and outside on the other: both are asked for every name)
	var ha := _where(other)
	var ga = await _ask("things", [other])
	if ga == null:
		_fail("G3 %s: the guest did not answer" % block)
		return
	var gone := []
	var more := []
	var far := []
	for n in other:
		var h = ha.get(n)
		var g = ga["at"].get(n)
		if h == null and g != null:
			more.append(n)
		elif g == null and h != null:
			gone.append(n)
		elif h != null and g != null and (h as Vector3).distance_to(g) > 2.0:
			far.append("%s %.1f m off" % [n, (h as Vector3).distance_to(g)])
	if not gone.is_empty() or not more.is_empty() or not far.is_empty():
		_fail("G3 %s: of %d things the guest lacks %d %s, has %d the host has not %s, %d out of place %s" % [block, other.size(), gone.size(), str(gone.slice(0, 3)), more.size(), str(more.slice(0, 3)), far.size(), str(far.slice(0, 3))])


func _walk(k: Vector2i, block: String, gp: Node3D, post: bool) -> void:
	var line := _line(k)
	var a: Vector3 = line[0]
	var b: Vector3 = line[1]
	a.y = _top(a)
	b.y = _top(b)
	if a.y < -999.0 or b.y < -999.0:
		_fail("G4 %s: no ground on the host at the walk's %s, (%.0f, %.0f): not walked" % [block, "start" if a.y < -999.0 else "end",
			a.x if a.y < -999.0 else b.x, a.z if a.y < -999.0 else b.z])
		return
	var clear := _sweep(a, b)
	gp.teleport.rpc_id(guest, a + Vector3.UP * 0.4)
	await _wait(0.7)
	var res = await _ask("walk", [a, b, post], 40.0)
	if res == null:
		_fail("G4 %s: the guest did not answer" % block)
		return
	var end: Vector3 = res["end"]
	var want := Vector2(b.x - a.x, b.z - a.z).length()
	var got := Vector2(end.x - a.x, end.z - a.z).dot(Vector2(b.x - a.x, b.z - a.z).normalized())
	if res["fell"] != "":
		_fail("G4 %s: the guest fell walking from (%.0f, %.1f, %.0f): %s" % [block, a.x, a.y, a.z, res["fell"]])
	elif clear >= 1.0 and got < want - 2.0:
		_fail("G4 %s: the guest got %.1f of %.1f m from (%.0f, %.0f) toward (%.0f, %.0f), a line the host's world has clear" % [block, got, want, a.x, a.z, b.x, b.z])
	var seen: Vector3 = gp.global_position
	if seen.distance_to(end) > 2.5:
		_fail("G4 %s: the host has the guest %.1f m from where it says it is" % [block, seen.distance_to(end)])


## A walk in the square: the first stretch of a pavement of at least 6 m, at most WALK of it; with none, across the middle.
func _line(k: Vector2i) -> Array:
	var o := Vector3(k.x * 100.0, 0, k.y * 100.0)
	for loop: Array in city._foot_loops(k, city.cells[k], 41.0):
		for i in loop.size():
			var a: Vector3 = loop[i]
			var b: Vector3 = loop[(i + 1) % loop.size()]
			var long := Vector2(b.x - a.x, b.z - a.z).length()
			if long >= 6.0:
				return [a, a.lerp(b, minf(1.0, WALK / long))]
	return [o + Vector3(-WALK * 0.5, 0, 0), o + Vector3(WALK * 0.5, 0, 0)]


# ---- what a copy has ------------------------------------------------------------------------------------------------

func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


## Everything that moves: not ground.
func _loose() -> Array[RID]:
	var out: Array[RID] = []
	for root: Node in [main.get_node("Entities"), main.players]:
		for n: Node in root.find_children("*", "CollisionObject3D", true, false):
			out.append((n as CollisionObject3D).get_rid())
		for n: Node in root.get_children():
			if n is CollisionObject3D:
				out.append((n as CollisionObject3D).get_rid())
	return out


## The top of what is solid at a place, from 40 m over the land; -1000 with nothing there.
func _down(x: float, z: float, loose: Array[RID]) -> float:
	var y := _h(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, y + 40.0, z), Vector3(x, y - 15.0, z), FIXED, loose)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return float(hit["position"].y) if hit.has("position") else -1000.0


## The floor near a height: what somebody there stands on.
func _top(p: Vector3) -> float:
	var y := _h(p.x, p.z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, y + 1.5, p.z), Vector3(p.x, y - 2.0, p.z), FIXED, _loose())
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return float(hit["position"].y) if hit.has("position") else -1000.0


## How far a person's capsule goes from a to b, knee height up, 0 to 1.
func _sweep(a: Vector3, b: Vector3) -> float:
	var body := CapsuleShape3D.new()
	body.radius = 0.35
	body.height = 1.4
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.collision_mask = FIXED
	q.exclude = _loose()
	var y := maxf(a.y, b.y) + 1.15
	q.transform = Transform3D(Basis.IDENTITY, Vector3(a.x, y, a.z))
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	if not space.intersect_shape(q, 1).is_empty():
		return 0.0
	q.motion = Vector3(b.x - a.x, 0, b.z - a.z)
	return space.cast_motion(q)[0]


func _look(k: Vector2i) -> Dictionary:
	var o := Vector3(k.x * 100.0, 0, k.y * 100.0)
	var floors := PackedFloat32Array()
	var loose := _loose()
	for j in 9:
		for i in 9:
			floors.append(_down(o.x - 46.0 + i * 11.5, o.z - 46.0 + j * 11.5, loose))
	var pieces := {}
	var root: Node = city.cells.get(k, {}).get("root")
	if root != null:
		for n: Node in root.find_children("*", "Node3D", true, false):
			var what := ""
			if n is CollisionShape3D:
				var s: Shape3D = n.shape
				if n.disabled or s == null or _moves(n, root):
					continue
				var size := ""
				if s is BoxShape3D:
					size = str(s.size.snappedf(0.1))
				elif s is ConcavePolygonShape3D:
					size = str(s.get_faces().size())
				elif s is ConvexPolygonShape3D:
					size = str(s.points.size())
				what = "%s %s" % [s.get_class(), size]
			elif n is MeshInstance3D:
				if n.mesh == null or _moves(n, root):
					continue
				what = "mesh %d %s%s" % [n.mesh.get_surface_count(), str(n.mesh.get_aabb().size.snappedf(0.5)), "" if n.is_visible_in_tree() else " hidden"]
			elif n is MultiMeshInstance3D:
				what = "multi %d" % (n.multimesh.instance_count if n.multimesh != null else 0)
			else:
				continue
			var key := "%s at %s" % [what, str((n as Node3D).global_position.snappedf(0.2))]
			pieces[key] = int(pieces.get(key, 0)) + 1
	var things := []
	for n: Node in main.get_node("Entities").get_children():
		if n is Node3D and absf(n.global_position.x - o.x) <= 50.0 and absf(n.global_position.z - o.z) <= 50.0:
			things.append(str(n.name))
	var named := {}
	for n in things:
		named[n] = true
	return {"floor": floors, "pieces": pieces, "things": named}


func _moves(n: Node, root: Node) -> bool:
	var at := n
	while at != null and at != root:
		if at is RigidBody3D:
			return true
		at = at.get_parent()
	return false


func _where(names: Array) -> Dictionary:
	var out := {}
	for n: String in names:
		var e: Node = main.get_node("Entities").get_node_or_null(NodePath(n))
		if e is Node3D and not e.is_queued_for_deletion():
			out[n] = (e as Node3D).global_position
	return out


# ---- the guest ------------------------------------------------------------------------------------------------------

func _do(what: String, a: Array) -> Dictionary:
	match what:
		"load":
			var k: Vector2i = a[0]
			var waited := 0.0
			await _wait(0.3)
			city.refresh()
			while not city.is_loaded(k) and waited < 60.0:
				await get_tree().physics_frame
				waited += 1.0 / 60.0
			var rest := 0.0
			while not city.idle() and rest < 8.0:
				await _wait(0.25)
				rest += 0.25
			return {"loaded": city.is_loaded(k), "after": waited}
		"look":
			return _look(a[0])
		"things":
			return {"at": _where(a[0])}
		"walk":
			return await _guest_walk(a[0], a[1], a[2])
		"errors":
			return {"errors": _errors.duplicate()}
		"break":
			_break(a[0], a[1])
			return {}
	return {}


func _guest_walk(a: Vector3, b: Vector3, post: bool) -> Dictionary:
	var dir := Vector2(b.x - a.x, b.z - a.z).normalized()
	var want := Vector2(b.x - a.x, b.z - a.z).length()
	var wall: StaticBody3D = null
	if post:
		wall = StaticBody3D.new()
		wall.collision_layer = FIXED
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		cs.shape.size = Vector3(8.0, 3.0, 0.4)
		wall.add_child(cs)
		main.add_child(wall)
		wall.global_transform = Transform3D(Basis(Vector3.UP, atan2(dir.x, dir.y)), a.lerp(b, 0.4) + Vector3.UP * 1.5)
	me.rotation.y = atan2(-dir.x, -dir.y)
	me.velocity = Vector3.ZERO
	Input.action_press("move_fwd")
	var t := 0.0
	var fell := ""
	while t < 8.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var p := me.global_position
		var land := _h(p.x, p.z)
		if p.y < minf(land, minf(a.y, b.y)) - 1.5:
			fell = "at (%.1f, %.1f, %.1f), the land there %.1f" % [p.x, p.y, p.z, land]
			break
		if Vector2(p.x - a.x, p.z - a.z).dot(dir) >= want - 0.3:
			break
	Input.action_release("move_fwd")
	await _wait(0.8)
	if wall != null:
		wall.queue_free()
	return {"end": me.global_position, "fell": fell}


## The made faults, in the guest's own world.
func _break(what: String, k: Vector2i) -> void:
	var root: Node = city.cells.get(k, {}).get("root")
	match what:
		"ground":
			for n: Node in root.find_children("*", "CollisionShape3D", true, false):
				(n as CollisionShape3D).disabled = true
		"piece":
			var list: Node = root.get_node_or_null("Buildings")
			var gone: Node = list.get_child(0) if list != null and list.get_child_count() > 0 else null
			if gone == null:
				var meshes := root.find_children("*", "MeshInstance3D", true, false)
				gone = meshes[meshes.size() / 2]
			gone.free()
		"thing":
			var o := Vector3(k.x * 100.0, 0, k.y * 100.0)
			for n: Node in main.get_node("Entities").get_children():
				if n is Node3D and absf(n.global_position.x - o.x) <= 50.0 and absf(n.global_position.z - o.z) <= 50.0:
					main.get_node("Entities").remove_child(n)      # (kept, so that the host's news of it has nothing to trip on)
					return
		"error":
			push_error("guestwalk: made error")


@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("OXGATE_GUEST_WALK guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _ask(what: String, args: Array, secs := 20.0):
	_rep = null
	if not multiplayer.get_peers().has(guest):
		return null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.05)
		t += 0.05
	return _rep


func _guest_half() -> void:
	print("OXGATE_GUEST_WALK guest: in")
	var t := 0.0
	while t < 20000.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("OXGATE_GUEST_WALK guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
