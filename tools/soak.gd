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
##
## --soak-town (pool P57, "a day in the town, in an hour"; tools/soak.py --town starts it): one host and
## one guest, both walking about Stanehollow's cross, the clock at a day a minute and the weather's
## chain on (soak.py passes the rules). Beside the minute's sample, every TOWN_EVERY seconds the host
## takes the town's numbers and sends them to the guest, who takes its own the moment they land:
##     SOAK town <min> role 0 hour <h> day <n> state <weather> doors <n> open <n> rang <n> ringing <n>
##          people <n> near <n> stuck <n> trains <n> worst <ms>
##     SOAK match <min> hour_off <h> state <same|differ> doors <both> open_differ <n> train_off <m>
##          near <host>/<guest> ringing <host>/<guest>
## (hour_off the guest's hour less the host's, wrapped; open_differ the doors both stand that one
## has open and the other shut; train_off the farthest any train's place is apart, metres, each from
## its own clock). The host breaks one shut shop's lock every BREAK_EVERY seconds, so the bell rings
## and the lock mends at the next opening. stuck: town people, alive and on their feet, with a path to
## walk, who have walked under STUCK_M in the last STUCK_S seconds. soak.py judges these lines.

const DRIVE := 30.0          # m/s along the motorway
const SHOT_EVERY := 1.5
const LIST_LEAST := 16       # lists this small are not printed
const CROSS := Vector3(7150.0, 0.0, 5450.0)      # Stanehollow's cross (tools/town_day.gd)
const TOWN_R := 150.0        # metres from the cross that count as the town
const AREA := Rect2i(66, 49, 16, 12)              # the town and its quarry, in squares (tools/town_day.gd)
const People := preload("res://core/people.gd")
const Weather := preload("res://core/weather.gd")
const KINDS := {"base:stanehollow_shops": "shops", "base:stanehollow_works": "works", "base:stanehollow_pub": "pub",
	"base:stanehollow_chapel": "chapel", "base:quarry_bench": "quarry", "base:quarry_crane": "quarry",
	"base:quarry_crusher": "quarry", "base:quarry_yard": "quarry", "base:quarry_gate": "quarry",
	"base:stone_farm": "fields", "base:walled_field": "fields"}
const TOWN_EVERY := 7.0      # seconds between the town's samples (2.8 game hours at a day a minute: not a
                             # divisor of the day, so the samples walk round every hour)
const BREAK_EVERY := 300.0   # seconds between locks broken by the host (--soak-town)
const STUCK_S := 60.0
const STUCK_M := 1.0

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
var town := false            # --soak-town
var _next_town := 0.0
var _next_break := 120.0
var _townsfolk: Array = []   # --soak-town: [[who, home cell]] of everyone living in AREA (made once)
var _walked: Dictionary = {} # host, --soak-town: npc instance id -> [[clock, walked], ...] over STUCK_S


func run(m: Node) -> void:
	main = m
	name = "Soak"                # (the same path on every machine: the host's word to the guests goes by it)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--mins="):
			mins = float(a.get_slice("=", 1))
		elif a.begins_with("--sample="):
			sample = float(a.get_slice("=", 1))
		elif a == "--soak-town":
			town = true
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
		while multiplayer.get_peers().size() < (1 if town else 2) and waited < 150.0:
			await _wait(0.5)
			waited += 0.5
		_guests = multiplayer.get_peers()
		_guests.sort()
		print("SOAK host: %d guests after %.0f s; %.0f game minutes, a sample every %.0f s" % [_guests.size(), waited, mins, sample])
		for i in _guests.size():
			set_role.rpc_id(_guests[i], i + 1)
		_start_role()
		await _wait(mins * 60.0 + 1.0)
		var ending: Array = _guests.duplicate()
		_guests.clear()                  # (nothing more is sent to a guest that is quitting)
		for p in ending:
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
	if OS.get_cmdline_user_args().has("--soak-break=weather"):
		Weather.godot_random = true      # (this guest's weather from Godot's random numbers: the match must FAIL)
	while me == null:              # (the word can land before this machine's player is made)
		await get_tree().physics_frame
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
	if town:
		me.global_position = main.ground(CROSS + Vector3(4.0 * role, 0.0, 3.0)) + Vector3.UP
		me.velocity = Vector3.ZERO
		me.auto_move = true
		return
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
	elif town:
		if _clock >= _next_turn:
			me.rotation.y += randf_range(-1.5, 1.5)
			_next_turn = _clock + 2.5
		var d := (CROSS - me.global_position) * Vector3(1, 0, 1)
		if d.length() > 50.0:
			me.rotation.y = atan2(-d.x, -d.z)
		if _clock >= _next_town:
			_next_town += TOWN_EVERY
			if multiplayer.is_server():
				var t := _town()
				print(_town_line(t))
				for p in _guests:
					host_town.rpc_id(p, t)
				_last_us = Time.get_ticks_usec()
		if multiplayer.is_server() and _clock >= _next_break:
			_next_break += BREAK_EVERY
			_break_one()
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
	_last_us = Time.get_ticks_usec()       # (the sample's own time is not a frame of the game's)
	_n += 1


## The town's numbers on this machine, now.
func _town() -> Dictionary:
	var hk: Node = main.hours_keeper
	var open_keys: Array = []
	var shut_keys: Array = []
	for k in hk.doors:
		if hk.is_shut(hk.doors[k]):
			shut_keys.append(k)
		else:
			open_keys.append(k)
	var near := 0
	var stuck := 0
	var people := get_tree().get_nodes_in_group("npcs")
	var seen := {}
	for p in people:
		if not (p is Node3D) or not is_instance_valid(p):
			continue
		if (p.global_position * Vector3(1, 0, 1)).distance_to(CROSS) < TOWN_R:
			near += 1
			if multiplayer.is_server() and not p.dead and p.knocked <= 0.0 and p.path.size() > 1:
				var id := p.get_instance_id()
				seen[id] = true
				var h: Array = _walked.get(id, [])
				h.append([_clock, float(p.walked)])
				while h.size() > 1 and _clock - float(h[1][0]) >= STUCK_S:
					h.pop_front()
				_walked[id] = h
				if _clock - float(h[0][0]) >= STUCK_S and float(h[-1][1]) - float(h[0][1]) < STUCK_M:
					stuck += 1
					if stuck <= 3:
						print("SOAK stuck %.1f %s at %s, path %d, walked %.2f m in %.0f s, manner %s" % [_clock / 60.0, p.name,
							str(p.global_position.snapped(Vector3.ONE * 0.1)), p.path.size(), float(h[-1][1]) - float(h[0][1]),
							_clock - float(h[0][0]), str(p.manner)])
	for id in _walked.keys():
		if not seen.has(id):
			_walked.erase(id)
	var trains := {}
	var tr: Node = main.trains
	if tr != null and (multiplayer.is_server() or tr.clock_known()):
		for line in tr.circuits:
			var c: Dictionary = tr.circuits[line]
			var n := maxi(1, int(round(float(c["period"]) / maxf(1.0, float(c["headway"])))))
			for i in n:
				var at: Dictionary = tr.train_at(line, i)
				trains["%s/%d" % [line, i]] = tr.track_point(line, str(at["leg"]), float(at["x"]))
	# Where the town's own people are at this hour, by the census (People.place): at home, at the
	# shops, the works, the pub, the chapel, the quarry, the fields, or elsewhere.
	if _townsfolk.is_empty():
		for cell: Vector2i in People.home_cells():
			if AREA.has_point(cell):
				for slot in People.residents_of(cell):
					_townsfolk.append([People.number(cell, slot), cell])
	var at := {"home": 0, "shops": 0, "works": 0, "pub": 0, "chapel": 0, "quarry": 0, "fields": 0, "other": 0}
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	for f in _townsfolk:
		var c: Variant = People.place(int(f[0]), hour)
		var k := "other"
		if c == f[1]:
			k = "home"
		elif c != null:
			k = str(KINDS.get(str(main.city.cells.get(c, {}).get("block_id", "")), "other"))
		at[k] += 1
	var rec: Dictionary = main.weather_keeper.record if main.weather_keeper != null else {}
	return {"hour": float(Rules.get_value("base:time_of_day", 13.0)), "day": int(Net.shared.get("day", 0)),
		"state": str(rec.get("state", "-")), "open": open_keys, "shut": shut_keys, "rang": int(hk.stats["break_ins"]),
		"ringing": hk._ringing.size(), "people": people.size(), "near": near, "stuck": stuck, "trains": trains, "at": at, "worked": str(Weather.now().get("state", "-"))}


func _town_line(t: Dictionary) -> String:
	var at: Dictionary = t["at"]
	return "SOAK town %.1f role %d hour %.2f day %d state %s doors %d open %d rang %d ringing %d people %d near %d stuck %d trains %d at_home %d at_shops %d at_works %d at_pub %d at_chapel %d at_quarry %d at_fields %d at_other %d worst %.0f" % [
		_clock / 60.0, role, t["hour"], t["day"], t["state"], t["open"].size() + t["shut"].size(), t["open"].size(), t["rang"],
		t["ringing"], t["people"], t["near"], t["stuck"], t["trains"].size(), at["home"], at["shops"], at["works"], at["pub"],
		at["chapel"], at["quarry"], at["fields"], at["other"], _worst]


## Guest, --soak-town: the host's numbers have landed; take this machine's now and say how far apart.
@rpc("authority", "call_remote", "reliable")
func host_town(h: Dictionary) -> void:
	var g := _town()
	print(_town_line(g))
	_last_us = Time.get_ticks_usec()
	var off := fposmod(float(g["hour"]) - float(h["hour"]) + 12.0, 24.0) - 12.0
	var both := 0
	var differ := 0
	for k in h["open"]:
		if g["open"].has(k):
			both += 1
		elif g["shut"].has(k):
			both += 1
			differ += 1
	for k in h["shut"]:
		if g["shut"].has(k):
			both += 1
		elif g["open"].has(k):
			both += 1
			differ += 1
	var far := 0.0
	var missing := 0
	for k in h["trains"]:
		if g["trains"].has(k):
			far = maxf(far, (g["trains"][k] as Vector3).distance_to(h["trains"][k]))
		else:
			missing += 1
	# The weather worked out here for the host's own day and hour, from this machine's shared seed:
	# it must be the host's (the keeper's state above may differ by the moments the two were read).
	var sd = Net.shared.get("seed", {})
	var seed := int(sd.get("seed", 0)) if sd is Dictionary else 0
	var born: Array = sd.get("born", [0, 0.0]) if sd is Dictionary else [0, 0.0]
	var worked := str(Weather.at(seed, born, int(h["day"]), float(h["hour"])).get("state", "-"))
	print("SOAK match %.1f worked %s (%s/%s)" % [_clock / 60.0, "same" if worked == str(h["worked"]) else "differ", h["worked"], worked])
	print("SOAK match %.1f hour_off %.3f state %s doors %d open_differ %d train_off %.2f trains_missing %d near %d/%d ringing %d/%d" % [
		_clock / 60.0, off, "same" if g["state"] == h["state"] else "differ", both, differ, far, missing,
		h["near"], g["near"], h["ringing"], g["ringing"]])


## Host, --soak-town: one shut shop's lock broken (the bell rings on every machine), if one is stood.
func _break_one() -> void:
	var hk: Node = main.hours_keeper
	for k in hk.doors:
		if hk.is_shut(hk.doors[k]) and not hk.is_broken(k):
			hk.break_lock(k, 1)
			print("SOAK town %.1f broke %s (%s) at hour %.2f" % [_clock / 60.0, k, hk.doors[k]["trade"], float(Rules.get_value("base:time_of_day", 13.0))])
			return
	print("SOAK town %.1f no shut door to break at hour %.2f" % [_clock / 60.0, float(Rules.get_value("base:time_of_day", 13.0))])
	_next_break = _clock + 20.0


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
