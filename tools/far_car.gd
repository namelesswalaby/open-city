extends Node
## Check (item 799): a standing car seen from far off is one plain mesh (core/far_car.gd), and goes
## back to its whole model the moment it is driven, hurt or lit.
##     -- --port=24641 --host --farcar          (headless; ends FARCAR: PASS or FAIL)
## FC1: parked cars stand and take their far mesh: one surface, with corners, beginning at FROM, and
##      every part it stands for following it, so the car is never drawn as both or as neither. Prints the draws a far car saves (parts' surfaces,
##      shadow pass left out, against one).
## FC2: its lights on: the far mesh goes and the parts are drawn at every distance; off: it comes back.
## FC3: somebody at the wheel (the host's own player): it goes; gone again: it comes back.
## FC4: pushed along: it goes while it moves.
## FC5: hurt: it goes, and does not come back.
## Guest: host  -- --host --farcar=host  and  -- --join=127.0.0.1 --farcar. The guest runs FC1 to FC4 on its
## own copies; for FC5 the host hurts every standing car once the guest has been in HURT_AFTER seconds,
## and the guest's far mesh must go when the shared health arrives.
## --farcar-break=keep (core/far_car.gd): the far mesh is kept whatever happens: FC2 to FC5 must FAIL.
## --farcar-break=nohurt: the host never hurts the car (FC5 must FAIL, on the host and the guest:
## a car at full health is no proof that hurt drops the far mesh).
## FC7: two cars of one model in one paint share one mesh, one with another finish has its own, and no frame spends
##      more than MELT_MOST on far meshes (listing the parts, melting and making the mesh together).
## --farcar-break=blank: one car's far mesh is not shown (FC1 must FAIL).
## --farcar-break=alone: each car melts its own, all at once, as before Windows 695 (FC7 must FAIL).
## --farcar-break=finish: the shared name leaves out how rough and how metal the parts are (FC7 must FAIL).
## --farcar-break=apart: each part ends by its own distance instead (FC1 must FAIL).
## --farcar-kind=pickup: only cars whose id holds that word.
## FC1 holds every standing sedan to it: all of them must take the far mesh, not half.

const FarCar := preload("res://core/far_car.gd")

const HURT_AFTER := 25.0         # guest: seconds after it joins that the host hurts every standing car
const SETTLE := 10.0             # FC1: seconds every standing sedan is given to take its far mesh
const MELT_MOST := 3000          # microseconds: MELT_USEC and the one step that runs over it
static var NO_HURT := "--farcar-break=nohurt" in OS.get_cmdline_user_args()

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if OS.get_cmdline_user_args().has("--farcar=host"):
		await _host_for_guest()
		return
	if multiplayer.is_server():
		Rules.set_value("base:traffic", 0)
	await _wait(4.0)
	var cars: Array = []
	var kind := ""                       # (--farcar-kind=pickup: only those)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--farcar-kind="):
			kind = a.get_slice("=", 1)
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("far_car") != null and v.driver_id == 0 and not v.autopilot and (kind == "" or str(v.def_id).contains(kind)):
			cars.append(v)
	if cars.size() < (2 if kind == "" else 1):
		_end("FC1 only %d standing cars with a far mesh to try" % cars.size())
		return
	# (Codex, run 3: half was enough before. Every one must take it, given up to SETTLE seconds to stand.)
	var settle := Time.get_ticks_msec() + int(SETTLE * 1000.0)
	while Time.get_ticks_msec() < settle and cars.any(func(v): return not v.far_car.on):
		await get_tree().process_frame
	var on := 0
	var surfaces := 0
	var bad := ""
	for v in cars:
		var f = v.far_car
		if not f.on:
			print("FARCAR FC1: %s at %s did not take its far mesh (spoilt %s, lights %s)" % [v.name, v.global_position.round(), f.spoilt, v.lights_on])
			continue
		on += 1
		if "--farcar-break=blank" in OS.get_cmdline_user_args() and v == cars[-1]:
			f.far.visible = false
		if f.parts.is_empty() or not f.far.is_visible_in_tree():      # (every car, not only the one tried below: Codex)
			bad = "%s has %d parts, its far mesh shown: %s" % [v.name, f.parts.size(), f.far.is_visible_in_tree()]
		var mesh: Mesh = f.far.mesh
		if mesh.get_surface_count() != 1 or mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size() < 24 or f.far.visibility_range_begin != FarCar.FROM:
			bad = "%s far mesh %d surfaces" % [v.name, mesh.get_surface_count()]
		var shines := {}                 # (each part as rough and as metal as its own material: Windows 669)
		for uv: Vector2 in mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]:
			shines[uv.snapped(Vector2(0.01, 0.01))] = true
		if shines.size() < 3:
			bad = "%s far mesh has %d kinds of shine" % [v.name, shines.size()]
		for e in f.parts:
			var g: GeometryInstance3D = e[0]
			if g.get_node_or_null(g.visibility_parent) != f.far:      # (the far mesh decides for them all: never both, never neither)
				bad = "%s part %s does not follow the far mesh" % [v.name, g.name]
			if g is MeshInstance3D and g.mesh:
				surfaces += g.mesh.get_surface_count()
	print("FARCAR FC1: %d of %d standing cars far; their parts are %d surfaces, %.1f a car, drawn past %.0f m as one" % [on, cars.size(), surfaces, float(surfaces) / maxf(on, 1), FarCar.FROM])
	if on < cars.size() or bad != "":
		failed.append("FC1 %d of %d far %s" % [on, cars.size(), bad])
	var car = null
	for v in cars:
		if v.far_car.on:
			car = v
			break
	if car == null:
		_end("FC1 no car took its far mesh")
		return
	# FC7: the melting, on two different cars of one model
	var other = null
	for v in cars:
		if v != car and v.def_id == car.def_id and other == null:
			other = v
	if other == null:
		failed.append("FC7 no second %s to try" % car.def_id)
	else:
		var was: Array = _wear(other, car)      # (the second in the first's paint)
		var a: Mesh = await _melted(car)
		var b: Mesh = await _melted(other)
		var changed := _one_finish(other)
		var c: Mesh = await _melted(other)
		for w: Array in was:
			(w[0] as MeshInstance3D).set_surface_override_material(w[1], w[2])
		var alike: bool = a != null and a == b
		var apart: bool = changed and c != null and c != a
		print("FARCAR FC7: %s and %s in one paint share one mesh: %s; with one part's finish changed, its own: %s; the most a frame spent on far meshes, all of it: %.1f ms, on one surface: %.1f ms" % [car.name, other.name, alike, apart, FarCar.worst / 1000.0, FarCar.worst_melt / 1000.0])
		if not alike or not apart or FarCar.worst > MELT_MOST:
			failed.append("FC7 shared %s, a changed finish its own %s, %.1f ms in a frame" % [alike, apart, FarCar.worst / 1000.0])
	# FC2: lit
	await _hold(car, "lights_on", true, 0.3)      # (held each frame: the host puts a parked car's lamps out itself)
	_expect("FC2 lights on", car, false)
	car.lights_on = false
	await _wait(1.6)
	_expect("FC2 lights off again", car, true)
	# FC3: driven
	await _hold(car, "driver_id", multiplayer.get_unique_id(), 0.3)
	_expect("FC3 at the wheel", car, false)
	car.driver_id = 0
	await _wait(1.6)
	_expect("FC3 left again", car, true)
	# FC4: moved
	for i in 10:
		car.global_position += Vector3(0.0, 0.0, 0.05)
		await get_tree().process_frame
	_expect("FC4 moving", car, false)
	await _wait(2.0)
	# FC5: hurt (a guest waits for the host's hurt to arrive, in the shared health)
	if multiplayer.is_server():
		if not NO_HURT:
			car.hurt(20.0, 0, {})
		await _wait(0.3)
	else:
		var t := Time.get_ticks_msec() + int(HURT_AFTER * 1000.0 + 15000.0)
		while car.health >= car.full_health and Time.get_ticks_msec() < t:
			await get_tree().process_frame
		await _wait(0.3)
		print("FARCAR guest: the host's hurt arrived: health %.0f of %.0f" % [car.health, car.full_health])
	# (Codex, run 3: a car still at full health with its whole model passed. The hurt must be real,
	# and the far mesh must be given up for good because of it, not because the car moved.)
	if car.health >= car.full_health or not car.far_car.spoilt:
		failed.append("FC5 no real hurt: health %.0f of %.0f, spoilt %s" % [car.health, car.full_health, car.far_car.spoilt])
	_expect("FC5 hurt", car, false)
	await _wait(2.0)
	_expect("FC5 still hurt later", car, false)
	_end("")


## The far mesh a car would be given now, made by the game's own steps, a frame at a time.
func _melted(car: Node3D) -> Mesh:
	var twin = FarCar.new(car)
	for i in 600:
		if twin._build():
			break
		await get_tree().process_frame
	if twin.far == null:
		return null
	var mesh: Mesh = twin.far.mesh
	twin.far.free()
	return mesh


## Puts `from`'s materials on `on`, part by part; returns what was there: [part, surface, material].
func _wear(on: Node, from: Node) -> Array:
	var was: Array = []
	var theirs: Dictionary = from.figure.parts
	for n in on.figure.parts:
		var mi := on.figure.parts[n] as MeshInstance3D
		var src := theirs.get(n) as MeshInstance3D
		if mi == null or mi.mesh == null or src == null:
			continue
		for i in mi.mesh.get_surface_count():
			was.append([mi, i, mi.get_surface_override_material(i)])
			mi.set_surface_override_material(i, FarCar._material_of(src, i))
	return was


## Makes one seen part half a metal, its paint left alone. False: no part could be.
func _one_finish(car: Node) -> bool:
	for n in car.figure.parts.values():
		var mi := n as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.is_visible_in_tree() or (mi.visibility_range_end > 0.0 and mi.visibility_range_end < FarCar.FROM):
			continue
		var m := FarCar._material_of(mi, 0)
		if m is ShaderMaterial and m.get_shader_parameter("rough") != null:
			var d := m.duplicate() as ShaderMaterial
			d.set_shader_parameter("metal", 0.5 if FarCar._feel_of(m).y < 0.3 else 0.0)
			mi.set_surface_override_material(0, d)
			return true
	return false


func _host_for_guest() -> void:
	Rules.set_value("base:traffic", 0)
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	if main.players.get_child_count() < 2:
		print("FARCAR host: FAIL (no guest)")
		main.quit_quietly()
		return
	await _wait(HURT_AFTER)
	var hurt := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("figure") != null and v.driver_id == 0 and not v.autopilot:      # (a headless host makes no far meshes of its own)
			if not NO_HURT:
				v.hurt(20.0, 0, {})
				hurt += 1
	print("FARCAR host: hurt %d standing cars" % hurt)
	waited = 0.0
	while main.players.get_child_count() >= 2 and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	print("FARCAR host: %s" % ("done (the guest judges)" if waited < 120.0 else "FAIL (the guest never left)"))
	main.quit_quietly()


func _expect(what: String, car: Node, far_on: bool) -> void:
	var f = car.far_car
	var whole := true
	for e in f.parts:
		var g: GeometryInstance3D = e[0]
		if is_instance_valid(g) and (g.visibility_range_end != float(e[1]) or not g.visibility_parent.is_empty()):
			whole = false
	var ok: bool = f.on == far_on and (f.far.visible == far_on) and (whole != far_on)
	print("FARCAR %s: far %s, parts whole %s: %s" % [what, f.on, whole, "ok" if ok else "WRONG"])
	if not ok:
		failed.append(what)


## Sets `prop` just before every frame's _process for `secs`, so whatever the host does in between, the
## car's own look sees it as a guest's copy would, from the shared value.
func _hold(car: Node, prop: String, value, secs: float) -> void:
	var t := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < t:
		await get_tree().process_frame
		car.set(prop, value)


func _wait(secs: float) -> void:
	var t := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < t:
		await get_tree().process_frame


func _end(why: String) -> void:
	if why != "":
		failed.append(why)
	print("FARCAR: %s" % ("PASS" if failed.is_empty() else "FAIL (%d): %s" % [failed.size(), "; ".join(failed)]))
	main.quit_quietly()
