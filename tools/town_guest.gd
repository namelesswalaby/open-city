extends Node
## Check, both halves (Windows 727 and 731's owed guest half): Oxgate's painted town squares on a guest's screen.
##     -- --host --townguest --map=base:region --bake-dir=A --port=N        the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --townguest --map=base:region --bake-dir=B --port=N   the guest, beside it
##     ... --townguest-only=strip      one piece (strip, mall, hospital, medical, clinic)
## For each piece (the squares Windows 727 and 731 landed: the strip x -6500 to -6300 z 7600 to 8500; the mall, hospital,
## medical offices and clinic round x -6300 to -6000 z 7600 to 8400) the host and the guest both stand in it:
##   T1 the same models: within 150 m of the piece's middle, both copies count the same painted surfaces (a surface
##      whose material draws a painted image), the same ones with their own light picture (the lit windows and signs
##      of the night), and the same meshes; and there are painted ones (the piece is not drawn plain)
##   T2 a car: the host spawns a sedan in the piece, the guest rides along as a passenger of nothing: the car is
##      driven 12 s by the host through the lots (straight, as far as it will go); at the end the guest's copy of it
##      is within 3 m of the host's, and neither is under the ground or in the air
##   T3 the guest on foot walks forward 8 s from the piece's middle (not through a painted front): the host has
##      the guest within 2.5 m of where it says it is, on the ground (not through it, not floating)
## Ends with TOWNGUEST: PASS or FAIL (n). Made faults, on the guest alone:
##   --townguest-break=plain   the guest counts 5 painted surfaces fewer (T1 must FAIL)
##   --townguest-break=lift    the guest shows every car and its own body 3 m high (T2 and T3 must FAIL)
##   --townguest-break=frozen-drive   the guest holds the throttle off (the car stands still, the copies agree): the travel line of T2 must FAIL
##   --townguest-break=frozen-walk    the guest never presses forward: the travel line of T3 must FAIL
## (A fault named on the host's line is told to the guest with every command, so the sweep needs only the host's line.)
## Doors: these squares' scenes are painted fronts with no walk-in door (read from the scenes), so "walk through a painted
## door" is not checked here and is said so in the DEVLOG.

const PIECES := {
	"strip": Vector2(-6450.0, 8050.0),
	"mall": Vector2(-6150.0, 8250.0),
	"hospital": Vector2(-6200.0, 7750.0),
	"medical": Vector2(-6200.0, 7600.0),
	"clinic": Vector2(-6000.0, 7750.0),
}
const RADIUS := 150.0
const MIN_DRIVE := 3.0        # a car driven 12 s at 0.6 throttle goes at least this far in any of the five squares (or it is a stand-still)
const MIN_WALK := 3.0          # a person walking 8 s goes at least this far (a painted front may stop them early)

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var guest := 0
var only := ""
var _rep = null
var brk := ""          # the made fault named (on the guest's own line, or told by the host with every command)


func run(m: Node) -> void:
	main = m
	name = "TownGuest"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:fall_harm", false)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--townguest-only="):
			only = a.get_slice("=", 1)
		elif a.begins_with("--townguest-break="):
			brk = a.get_slice("=", 1)
	if not multiplayer.is_server():
		await _guest_half()
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	if multiplayer.get_peers().is_empty():
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	for piece: String in PIECES:
		if only != "" and only != piece:
			continue
		await _piece(piece, PIECES[piece])
	_finish()


func _finish() -> void:
	var want := 6 * (1 if only != "" else PIECES.size())
	print("TOWNGUEST: %s" % ("PASS" if failed == 0 and said >= want else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if failed == 0 and said >= want else 1)


func _piece(piece: String, at: Vector2) -> void:
	var y := float(main.ground(Vector3(at.x, 0.0, at.y)).y) + 1.0
	var top := Vector3(at.x, y, at.y)
	await _put_host(top)
	await _put_guest(top + Vector3(3.0, 0.0, 0.0))
	await _wait(6.0)
	var mine := _signature(at)
	var theirs = await _ask("signature", [at], 40.0)
	if theirs == null:
		_say(false, "%s T1 the guest counted" % piece)
		return
	if int(mine["lit"]) == 0:
		print("TOWNGUEST note: %s has painted surfaces but none with lit windows or a light picture, on the host or the guest (not judged here: it is the same on both)" % piece)
	_say(int(mine["painted"]) > 0, "%s T1 the squares are painted on the host (%d painted surfaces, %d with their own light, of %d meshes)" % [piece, mine["painted"], mine["lit"], mine["meshes"]])
	_say(mine["painted"] == theirs["painted"] and mine["lit"] == theirs["lit"] and mine["meshes"] == theirs["meshes"] and mine["multi"] == theirs["multi"], "%s T1 the guest sees the same: %d painted, %d lit, %d meshes, %d stamped (host %d, %d, %d, %d)" % [piece, theirs["painted"], theirs["lit"], theirs["meshes"], theirs["multi"], mine["painted"], mine["lit"], mine["meshes"], mine["multi"]])
	# T2 a car through the lots
	var before := _names()
	var st := _find_start(top, true, 30.0)
	if st.is_empty():
		_say(false, "%s T2 an open road start was found for the sedan" % piece)
		return
	var cat: Vector3 = st["at"]
	print("TOWNGUEST note: %s sedan starts at (%.0f, %.0f), %.0f m from the middle, facing %.0f degrees" % [piece, cat.x, cat.z, Vector2(cat.x - top.x, cat.z - top.z).length(), rad_to_deg(float(st["yaw"]))])
	await _put_guest(cat + Vector3(0.0, 1.0, 0.0) + Basis(Vector3.UP, float(st["yaw"])) * Vector3(4.0, 0.0, 0.0))
	await _ask("spawn", ["base:sedan", cat + Vector3(0.0, 0.5, 0.0), float(st["yaw"])])
	await _wait(2.0)
	var car := _new_vehicle(before)
	if car == null:
		_say(false, "%s T2 the guest's request made a sedan" % piece)
	else:
		var inn = await _ask("enter", [str(car.name)])
		if inn == null or not inn["in"]:
			_say(false, "%s T2 the guest got in (%s)" % [piece, str(inn)])
		else:
			var host_start := car.global_position
			var res = await _ask("drive", [str(car.name), 12.0], 60.0, str(car.name))
			var p := car.global_position
			if OS.get_cmdline_user_args().has("--townguest-debug"):
				var fw: Vector3 = car.global_basis.z
				for hh in [0.05, 0.15, 0.3, 0.8]:
					var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, hh, 0), p + Vector3(0, hh, 0) + fw * 6.0)
					q.exclude = [car.get_rid(), me.get_rid()]
					var hit := me.get_world_3d().direct_space_state.intersect_ray(q)
					print("TOWNGUEST debug car at (%.1f, %.1f, %.1f) fwd (%.1f, %.1f) h %.1f: %s" % [p.x, p.y, p.z, fw.x, fw.z, hh, str(hit["collider"].get_path()) + " at " + str(hit["position"]) if not hit.is_empty() else "nothing within 6 m"])
			var g := float(main.ground(Vector3(p.x, 0.0, p.z)).y)
			if res == null:
				_say(false, "%s T2 the guest drove" % piece)
			else:
				var their: Vector3 = res["end"]
				var host_went := Vector2(p.x - host_start.x, p.z - host_start.z).length()
				var guest_went := Vector2(their.x - res["start"].x, their.z - res["start"].z).length()
				_say(p.distance_to(their) <= 3.0 and p.y > g - 0.5 and p.y < g + 4.0, "%s T2 the guest drove a car through the lots: the host's copy is %.2f m from the guest's, %.2f m over the ground, up %.2f" % [piece, p.distance_to(their), p.y - g, car.global_basis.y.y])
				_say(host_went >= MIN_DRIVE and guest_went >= MIN_DRIVE, "%s T2 and it went somewhere: %.1f m on the host's copy, %.1f m on the guest's (at least %.0f m of 12 s each)" % [piece, host_went, guest_went, MIN_DRIVE])
		await _ask("exit", [])
		await _wait(1.0)
		car.queue_free()
	# T3 on foot
	var ws := _find_start(top, false, 25.0)
	if ws.is_empty():
		_say(false, "%s T3 an open start was found for the walker" % piece)
		return
	var wat: Vector3 = ws["at"]
	print("TOWNGUEST note: %s walker starts at (%.0f, %.0f), %.0f m from the middle, facing %.0f degrees" % [piece, wat.x, wat.z, Vector2(wat.x - top.x, wat.z - top.z).length(), rad_to_deg(float(ws["yaw"]))])
	await _put_guest(wat + Vector3(0.0, 1.0, 0.0))
	var gp: Node3D = main.players.get_node_or_null(str(guest))
	var walk_from := gp.global_position if gp != null else Vector3.INF
	var walk = await _ask("walk", [8.0, float(ws["yaw"])], 40.0)
	if walk == null or gp == null:
		_say(false, "%s T3 the guest walked" % piece)
		return
	var mine_p := gp.global_position
	var dy := mine_p.y - float(main.ground(Vector3(mine_p.x, 0.0, mine_p.z)).y)
	var their_p: Vector3 = walk["at"]
	_say(mine_p.distance_to(their_p) <= 2.5 and dy > -0.5 and dy < 2.5, "%s T3 on foot: the host has the guest %.2f m from where it says it is, %.2f m over the ground" % [piece, mine_p.distance_to(their_p), dy])
	var host_walked := Vector2(mine_p.x - walk_from.x, mine_p.z - walk_from.z).length()
	_say(float(walk["moved"]) >= MIN_WALK and host_walked >= MIN_WALK, "%s T3 and it walked: %.1f m by the guest's own count, %.1f m as the host saw it (at least %.0f m of 8 s each)" % [piece, walk["moved"], host_walked, MIN_WALK])


## An open start near `centre` for a car (`car` true: heading is the car's forward, +z) or a walker (forward -z): the
## candidates are a grid within 90 m, nearest first; one counts if the ground is under open sky (not a roof or a floor
## inside a box), nothing is within 4 m all round at body height, and some way of eight has `need` m clear ahead, tried at
## two heights and, for a car, a metre either side. Returns {"at": Vector3 on the ground, "yaw": float, "room": float}, or an
## empty one.
func _find_start(centre: Vector3, car: bool, need: float) -> Dictionary:
	var space := me.get_world_3d().direct_space_state
	var cands: Array = []
	for ix in range(-15, 16):
		for iz in range(-15, 16):
			cands.append(Vector2(ix * 6.0, iz * 6.0))
	cands.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.length() < b.length())
	for c: Vector2 in cands:
		var x := centre.x + c.x
		var z := centre.z + c.y
		var g := float(main.ground(Vector3(x, 0.0, z)).y)
		var up := PhysicsRayQueryParameters3D.create(Vector3(x, g + 40.0, z), Vector3(x, g - 2.0, z))
		up.exclude = [me.get_rid()]
		var top := space.intersect_ray(up)
		if top.is_empty() or absf(float(top["position"].y) - g) > 0.6:
			continue
		var base := Vector3(x, g + 0.9, z)
		var boxed := false
		for k in 8:
			var d: Vector3 = Basis(Vector3.UP, k * PI / 4.0) * Vector3(0.0, 0.0, 1.0)
			var q := PhysicsRayQueryParameters3D.create(base, base + d * 4.0)
			q.exclude = [me.get_rid()]
			if not space.intersect_ray(q).is_empty():
				boxed = true
				break
		if boxed:
			continue
		for k in 8:
			var yaw := k * PI / 4.0
			var d: Vector3 = Basis(Vector3.UP, yaw) * Vector3(0.0, 0.0, 1.0 if car else -1.0)
			var side: Vector3 = d.cross(Vector3.UP).normalized()
			var clear := true
			for h: float in [0.05, 0.12, 0.25, 0.7, 1.4]:
				for off: float in ([-1.0, 0.0, 1.0] if car else [0.0]):
					var o := Vector3(x, g + h, z) + side * off
					var q := PhysicsRayQueryParameters3D.create(o, o + d * need)
					q.exclude = [me.get_rid()]
					if not space.intersect_ray(q).is_empty():
						clear = false
			var prev := g
			for st in range(1, int(need / 5.0) + 1):          # and the ground ahead is a road, not a bank or a kerb or a step
				var pp := Vector3(x, 0.0, z) + d * (st * 5.0)
				var gy := float(main.ground(pp).y)
				if absf(gy - prev) > 0.8:
					clear = false
				prev = gy
			if clear:
				return {"at": Vector3(x, g, z), "yaw": yaw, "room": need}
	return {}


func _signature(at: Vector2) -> Dictionary:
	var out := {"painted": 0, "lit": 0, "meshes": 0, "multi": 0}
	var skip := brk == "plain" and not multiplayer.is_server()
	_scan(get_tree().root, at, out)
	if OS.get_cmdline_user_args().has("--townguest-debug"):
		var h := {}
		_hist(get_tree().root, at, h)
		print("TOWNGUEST debug near (%.0f, %.0f): %s" % [at.x, at.y, str(h)])
	if skip:
		out["painted"] = maxi(0, int(out["painted"]) - 5)
	return out


func _scan(node: Node, at: Vector2, out: Dictionary) -> void:
	if node is MeshInstance3D and (node as Node3D).visible:
		var p := (node as Node3D).global_position
		if Vector2(p.x, p.z).distance_to(at) <= RADIUS and (node as MeshInstance3D).mesh != null:
			out["meshes"] += 1
			var mi := node as MeshInstance3D
			_count(mi.mesh, mi.material_override, mi, out)
	elif node is MultiMeshInstance3D and (node as Node3D).visible:
		var mm := node as MultiMeshInstance3D
		var p2 := mm.global_position
		if Vector2(p2.x, p2.z).distance_to(at) <= RADIUS and mm.multimesh != null and mm.multimesh.mesh != null:
			out["multi"] += mm.multimesh.instance_count
			_count(mm.multimesh.mesh, mm.material_override, null, out)
	for c in node.get_children():
		_scan(c, at, out)


## The surfaces of a mesh whose material draws a painted image, and those with their own light picture.
func _count(mesh: Mesh, over: Material, mi: MeshInstance3D, out: Dictionary) -> void:
	for i in mesh.get_surface_count():
		var mat: Material = over
		if mat == null and mi != null:
			mat = mi.get_surface_override_material(i)
		if mat == null:
			mat = mesh.surface_get_material(i)
		if mat is ShaderMaterial:
			if (mat as ShaderMaterial).get_shader_parameter("image") != null:
				out["painted"] += 1
				if (mat as ShaderMaterial).get_shader_parameter("night_light") != null or (mat as ShaderMaterial).get_shader_parameter("lit_mask") != null:
					out["lit"] += 1       # (its own light picture, or the window mask core/blocks/night_glass.gd lights at night)


func _hist(node: Node, at: Vector2, h: Dictionary) -> void:
	if node is Node3D:
		var p := (node as Node3D).global_position
		if Vector2(p.x, p.z).distance_to(at) <= RADIUS:
			var k := "%s%s" % [node.get_class(), (" " + str(node.get_path().get_name(min(3, node.get_path().get_name_count() - 1)))) if node.get_path().get_name_count() > 1 else ""]
			h[k] = int(h.get(k, 0)) + 1
	for c in node.get_children():
		_hist(c, at, h)


func _put_host(at: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	main.city.refresh()
	me.global_position = at
	me.velocity = Vector3.ZERO
	var waited := 0.0
	while not main.city.ground_ready(at) and waited < 40.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0


func _put_guest(at: Vector3) -> void:
	await _ask("exit", [])
	var gp: Node = main.players.get_node_or_null(str(guest))
	gp.teleport.rpc_id(guest, at)
	await _wait(1.0)
	await _ask("ground", [at], 50.0)
	gp.teleport.rpc_id(guest, at)
	await _wait(1.0)


func _names() -> Array:
	var out := []
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v):
			out.append(str(v.name))
	return out


func _new_vehicle(before: Array) -> Node3D:
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and not before.has(str(v.name)):
			return v
	return null


func _ask(what: String, args: Array, secs := 20.0, watch := "", _into := {}):
	_rep = null
	_cmd.rpc_id(guest, what, args, brk)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.25)
		t += 0.25
	return _rep


func _lift() -> float:
	return 3.0 if (not multiplayer.is_server() and brk == "lift") else 0.0


func _find(vname: String) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if str(v.name) == vname and is_instance_valid(v):
			return v
	return null


func _do(what: String, a: Array) -> Dictionary:
	city = main.city
	match what:
		"signature":
			return _signature(a[0])
		"spawn":
			main.request_spawn.rpc(str(a[0]), Transform3D(Basis(Vector3.UP, float(a[2])), a[1]))
			return {"ok": true}
		"ground":
			var at: Vector3 = a[0]
			city.refresh()
			var waited := 0.0
			while not city.ground_ready(at) and waited < 40.0:
				await get_tree().physics_frame
				waited += 1.0 / 60.0
			return {"ready": city.ground_ready(at)}
		"enter":
			var v := _find(str(a[0]))
			var waited := 0.0
			while v == null and waited < 8.0:
				await _wait(0.25)
				waited += 0.25
				v = _find(str(a[0]))
			if v == null:
				return {"in": false}
			for side in [-1.8, 1.8, -2.4, 2.4]:
				me.velocity = Vector3.ZERO
				me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
				await _wait(0.5)
				me._use()
				await _wait(1.0)
				if me.vehicle == v:
					return {"in": true}
			return {"in": false}
		"exit":
			if me.vehicle != null:
				me._use()
				await _wait(0.8)
			return {"in": me.vehicle != null}
		"drive":
			var car := _find(str(a[0]))
			if car == null or me.vehicle != car:
				return {"end": Vector3.INF}
			var start := car.global_position
			var t := 0.0
			while t < float(a[1]):
				me.auto_drive = Vector3(0.0, 0.0, 0.0) if brk == "frozen-drive" else Vector3(0.6, 0.0, 0.0)
				await get_tree().physics_frame
				t += 1.0 / 60.0
			me.auto_drive = Vector3.ZERO
			await _wait(1.5)
			return {"end": car.global_position + Vector3(0, _lift(), 0), "start": start + Vector3(0, _lift(), 0)}
		"walk":
			var from := me.global_position
			me.rotation.y = float(a[1])
			await get_tree().physics_frame
			if brk != "frozen-walk":
				Input.action_press("move_fwd")
			await _wait(float(a[0]))
			Input.action_release("move_fwd")
			await _wait(1.5)
			return {"at": me.global_position + Vector3(0, _lift(), 0), "moved": Vector2(me.global_position.x - from.x, me.global_position.z - from.z).length()}
	return {}


@rpc("authority", "reliable")
func _cmd(what: String, args: Array, fault := "") -> void:
	if fault != "":
		brk = fault
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("TOWNGUEST guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _guest_half() -> void:
	print("TOWNGUEST guest: in")
	var t := 0.0
	while t < 2400.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("TOWNGUEST guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("TOWNGUEST %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
