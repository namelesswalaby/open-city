extends Node
## Check, every half: a long soak, does anything grow? (pool P12; Claudia, 2026-12-06 23:15). Started by
## tools/soak.py: one host and two guests, headless, on the game's own map (the region), the kept city
## on (each copy its own cache), traffic and people at the game's numbers, police off (shots would bring
## them, and their chase is not what is soaked).
##     host     the bot: carried along the east-west motorway and back at DRIVE m/s, a metre over
##              the road (as tools/longdrive.gd carries it), so the city is built ahead of it and
##              let go behind it, again and again: what is let go must really go.
##     guest 1  walks about the spawn and fires every 1.5 s at the nearest person within 25 m, else
##              at the ground ahead: wounds, blood, shells, bodies, ragdolls and limbs, made and tidied.
##     guest 2  carried along the same motorway from its other end, so two places are built at once.
## Every copy samples itself every SAMPLE seconds of game time and prints one line:
##     SOAK sample <min> mem <MB> objects <n> resources <n> nodes <n> orphans <n> bodies <n> shapes <n>
##          build <n> wake <n> sent <kB/s> recv <kB/s> people <n> vehicles <n> worst <ms>
## (mem is Godot's own static memory; tools/soak.py adds the process's resident memory and open files
## from outside), and a census of the script's own lists: for every Array, Dictionary and packed array
## held in a script variable of any node in the tree, its size, added up per script and variable:
##     SOAK list <min> <script>:<var> <size>
## (only those over LIST_LEAST, to keep the log small). The runner says what grows and by how much a
## minute. --mins=N game minutes (30), --sample=S seconds (60).

const DRIVE := 30.0          # m/s along the motorway
const SHOT_EVERY := 1.5
const LIST_LEAST := 16       # lists this small are not printed

var main: Node
var me: Node3D
var city: Node
var role := 0                # 0 the host, 1 guest 1, 2 guest 2
var mins := 30.0
var sample := 60.0
var line := PackedVector3Array()
var length := 0.0
var _along := 0.0
var _carried := false
var _clock := 0.0
var _next_sample := 0.0
var _n := 0
var _worst := 0.0
var _last_us := 0
var _next_shot := 0.0
var _next_turn := 0.0
var _finished := false
var _guests: Array = []
var _started := false


func run(m: Node) -> void:
	main = m
	name = "Soak"                # (the same path on every machine: the host's word to the guests goes by it)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--mins="):
			mins = float(a.get_slice("=", 1))
		elif a.begins_with("--sample="):
			sample = float(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	_last_us = Time.get_ticks_usec()
	if OS.get_cmdline_user_args().has("--soak-trim"):
		_trim_check()
		return
	Engine.max_fps = 0 if DisplayServer.get_name() == "headless" else 60
	if multiplayer.is_server():
		Rules.set_value("base:police", 0)
		Rules.set_value("base:fall_harm", false)
		var waited := 0.0
		while multiplayer.get_peers().size() < 2 and waited < 150.0:
			await _wait(0.5)
			waited += 0.5
		_guests = multiplayer.get_peers()
		_guests.sort()
		print("SOAK host: %d guests after %.0f s; %.0f game minutes, a sample every %.0f s" % [_guests.size(), waited, mins, sample])
		for i in _guests.size():
			set_role.rpc_id(_guests[i], i + 1)
		_start_role()
		await _wait(mins * 60.0 + 1.0)
		for p in _guests:
			finish.rpc_id(p)
		await _wait(3.0)
		print("SOAK host: done")
		_quit(0)
	else:
		await _wait(mins * 60.0 + 200.0)
		if not _finished:
			print("SOAK guest: the host never ended it")
			_quit(1)


@rpc("authority", "call_remote", "reliable")
func set_role(r: int) -> void:
	role = r
	print("SOAK guest: role %d" % r)
	_start_role()


@rpc("authority", "call_remote", "reliable")
func finish() -> void:
	_finished = true
	print("SOAK guest %d: done" % role)
	_quit(0)


func _start_role() -> void:
	_started = true
	_clock = 0.0
	_next_sample = 0.0
	if role == 0 or role == 2:
		line = _motorway()
		for i in line.size() - 1:
			length += line[i].distance_to(line[i + 1])
		if line.size() < 2:
			print("SOAK %d: no east_west motorway (run with --map=base:region)" % role)
			return
		_along = 0.0 if role == 0 else length
		me.set_physics_process(false)
		_carried = true
	else:
		me.weapon = "base:pistol"
		me.auto_move = true


func _physics_process(delta: float) -> void:
	if not _started:
		return
	_clock += delta
	if _carried:
		_along += DRIVE * delta
		_place()
	elif role == 1:
		if _clock >= _next_turn:
			me.rotation.y += randf_range(-1.5, 1.5)
			_next_turn = _clock + 2.5
		var s: Array = main.map.get("spawn", [0, 1, 6])
		var home := Vector3(float(s[0]), me.global_position.y, float(s[2]))
		if me.global_position.distance_to(home) > 60.0:          # (keep about the spawn: turn back towards it)
			var d := home - me.global_position
			me.rotation.y = atan2(-d.x, -d.z)
		if _clock >= _next_shot and me.vehicle == null and not me.dead:
			main.combat.pull_trigger("base:pistol", _target())
			_next_shot = _clock + SHOT_EVERY
	if _clock >= _next_sample:
		_next_sample += sample
		_sample()


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	_worst = maxf(_worst, (now - _last_us) / 1000.0)
	_last_us = now


## The nearest person within 25 m, else the ground 6 m ahead.
func _target() -> Vector3:
	var best: Node3D = null
	var bd := 25.0
	for p in get_tree().get_nodes_in_group("npcs"):
		if p is Node3D and is_instance_valid(p):
			var d: float = p.global_position.distance_to(me.global_position)
			if d < bd:
				bd = d
				best = p
	if best != null:
		return best.global_position + Vector3.UP
	return me.global_position - me.global_basis.z * 6.0 + Vector3.DOWN * 0.8


func _sample() -> void:
	var t0 := Time.get_ticks_usec()
	var sent := 0.0
	var recv := 0.0
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if link != null and link.host != null:
		sent = link.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA)
		recv = link.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA)
	var secs := sample if _n > 0 else 1.0
	var c := _count(get_tree().root, {"bodies": 0, "shapes": 0})
	print("SOAK sample %.1f role %d mem %.1f objects %d resources %d nodes %d orphans %d bodies %d shapes %d build %d wake %d sent %.1f recv %.1f people %d vehicles %d worst %.0f" % [
		_clock / 60.0, role, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		int(Performance.get_monitor(Performance.OBJECT_COUNT)), int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)),
		int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)),
		c["bodies"], c["shapes"], city._to_build.size(), city._to_wake.size(), sent / 1000.0 / secs, recv / 1000.0 / secs,
		get_tree().get_nodes_in_group("npcs").size(), get_tree().get_nodes_in_group("vehicles").size(), _worst])
	# The weather on this copy since the last sample (WS9, Iteration 325): the keeper's step (mean and
	# worst, microseconds), the day, the state, and whether the flash is lit (WS7) right now.
	var keeper: Node = main.weather_keeper
	if keeper != null:
		var mean := float(keeper.total_usec) / maxf(1.0, float(keeper.steps))
		var rec: Dictionary = keeper.record
		print("SOAK weather %.1f role %d keeper_us %.1f keeper_worst_us %d steps %d day %d hour %.2f state %s wet %.3f rain %.2f sight %.0f strikes %d" % [
			_clock / 60.0, role, mean, keeper.worst_usec, keeper.steps, int(Net.shared.get("day", 0)),
			float(Rules.get_value("base:time_of_day", 13.0)), str(rec.get("state", "-")), float(rec.get("wet", 0.0)),
			float(rec.get("rain", 0.0)), float(rec.get("sight", 0.0)), int(keeper.lightning.struck) if keeper.lightning != null else 0])
		var parts: Dictionary = keeper.parts_usec
		print("SOAK keeper %.1f role %d record_us %.1f sound_us %.1f lightning_us %.1f light_us %.1f hide_us %.1f lit %d" % [
			_clock / 60.0, role, parts["record"] / maxf(1.0, float(keeper.steps)), parts["sound"] / maxf(1.0, float(keeper.steps)),
			parts["lightning"] / maxf(1.0, float(keeper.steps)), parts["light"] / maxf(1.0, float(keeper.steps)),
			parts["hide"] / maxf(1.0, float(keeper.steps)), int(parts["lit"])])
		keeper.reset_cost()
	_worst = 0.0
	var lists := {}
	_census(get_tree().root, lists)
	for k in lists:
		if int(lists[k]) > LIST_LEAST:
			print("SOAK list %.1f %s %d" % [_clock / 60.0, k, lists[k]])
	print("SOAK took %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	_n += 1


## Every list a script holds, under `n`: lists[script file:var] += its size.
func _census(n: Node, lists: Dictionary) -> void:
	var s: Script = n.get_script()
	if s != null and n != self:
		var file := str(s.resource_path).get_file()
		for p in n.get_property_list():
			if not (int(p["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE):
				continue
			var t := int(p["type"])
			if t == TYPE_ARRAY or t == TYPE_DICTIONARY or (t >= TYPE_PACKED_BYTE_ARRAY and t <= TYPE_PACKED_VECTOR4_ARRAY):
				var v = n.get(p["name"])
				if v != null:
					var key := "%s:%s" % [file, p["name"]]
					lists[key] = int(lists.get(key, 0)) + v.size()
	for k in n.get_children():
		_census(k, lists)


func _count(n: Node, c: Dictionary) -> Dictionary:
	if n is PhysicsBody3D:
		c["bodies"] += 1
	elif n is CollisionShape3D:
		c["shapes"] += 1
	for k in n.get_children():
		_count(k, c)
	return c


func _place() -> void:
	var p := _at(_along)
	var dir := (_at(_along + 1.0) - p) * Vector3(1, 0, 1)
	me.global_position = p + Vector3.UP
	if dir.length() > 0.01:
		me.rotation.y = atan2(-dir.x, -dir.z)
	me.velocity = Vector3.ZERO


func _at(along: float) -> Vector3:
	var d := fmod(along, 2.0 * length)
	if d > length:
		d = 2.0 * length - d
	var i := 0
	while i < line.size() - 2 and d > line[i].distance_to(line[i + 1]):
		d -= line[i].distance_to(line[i + 1])
		i += 1
	var a: Vector3 = line[i]
	var b: Vector3 = line[i + 1]
	return main.ground(a.lerp(b, clampf(d / maxf(0.01, a.distance_to(b)), 0.0, 1.0)))


func _motorway() -> PackedVector3Array:
	var out := PackedVector3Array()
	for w in city.ways.list:
		if str(w["name"]) == "east_west":
			for k in w["keys"]:
				var p: Vector3 = city.ways.pos(k)
				out.append(Vector3(p.x, 0.0, p.z))
	if out.size() >= 2 and out[0].x > out[-1].x:
		out.reverse()
	return out


## --soak-trim, the host alone, a few seconds: the lists the soak found growing are trimmed. Each
## is filled as a long game would fill it, then given one tick of its own:
##   T1 people.gd _knew (who:peer -> when they last reacted): 500 reactions a minute old and one
##      just now; after a tick, the old ones are gone and the new one kept.
## Ends SOAK TRIM: PASS or FAIL. --soak-break=knew puts the old way back (never trimmed): T1 must FAIL.
func _trim_check() -> void:
	var bad := 0
	var people: Node = Hooks.get_node_or_null("base_people")
	if people == null:
		print("SOAK TRIM T1: FAILED (no base_people)")
		bad += 1
	else:
		if OS.get_cmdline_user_args().has("--soak-break=knew"):
			people.knew_trim_over = 1 << 30          # (the trim put back to never: T1 must FAIL)
		var knew: Dictionary = people.get("_knew")
		knew.clear()
		var now: float = people.now
		for i in 500:
			knew["%d:1" % (900000 + i)] = now - 60.0
		knew["1:1"] = now
		people._know_again(main)
		var ok: bool = knew.size() == 1 and knew.has("1:1")
		print("SOAK TRIM T1 people's reactions: %s (%d left of 501; the newest kept: %s)" % ["ok" if ok else "FAILED", knew.size(), knew.has("1:1")])
		if not ok:
			bad += 1
	print("SOAK TRIM: %s" % ("PASS" if bad == 0 else "FAIL (%d)" % bad))
	_quit(1 if bad else 0)


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _quit(code: int) -> void:
	await _wait(0.3)
	get_tree().quit(code)
