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
##
## --soak-foot (pool P71, "an hour on foot with a guest"; tools/soak.py --foot starts it): one host and
## one guest, both on foot, crossing the city together. The host walks to a street point FOOT_NEAR to
## FOOT_FAR metres off (any way but a motorway, ramp or rail), then the next; both run for RUN_ON
## seconds out of every RUN_EVERY (the sprint key held, stamina spent and won back). The guest follows
## the host, a few metres to its side. Both fight as they go: every SHOT_EVERY seconds a shot at the
## nearest person within 25 m, or a punch when one is within PUNCH_M. Held up (under FOOT_STUCK_M in
## FOOT_STUCK_S seconds) a walker turns aside for a moment, the host picks another point; held up
## FOOT_HOPS times running, or the guest more than FOOT_LOST metres from the host, it is put on the
## nearest street point (a "hop", counted). Beside the minute's sample each copy prints
##     SOAK foot <min> role <r> walked <m> hops <n> goals <n> shots <n> punches <n> deaths <n> x <m> z <m> host_off <m>
## (walked: metres covered on its own feet since the start, hops left out; host_off: on the guest, its
## distance from the host's body as this machine has it).

##
## --soak-motorway (pool P73, "an hour beside the motorway"; tools/soak.py --motorway starts it): the
## host alone, parked PARK_SIDE m off the east-west motorway half way along it, the clock standing at
## the evening rush (soak.py passes --time=17) and the Traffic rule at its most, for an hour. Every
## CAR_EVERY seconds it looks at every traffic car (base_ambient's list) and, with the minute's sample:
##     SOAK cars <min> role 0 alive <n> near <n> born <n> gone <n> sent <n> faded <n> wanted <n>
##          stuck <n> stuck_most <s> stacked <n> stacked_most <n> strays <n> vehicles <n>
## (born/gone: cars that came into the list and left it, counted here; sent/faded: ambient's own
## counts; stuck: cars now standing within STUCK_MOVE m for over CAR_STUCK_S s, not at a light;
## stuck_most: the longest any car has stood so, ever; stacked: pairs of cars now nearer than
## STACK_M across and STACK_UP up, the most at one look this minute in stacked_most; strays: cars
## the game drives that are in no list, so nothing would ever take them away). soak.py judges them.

const Mood := preload("res://core/mood.gd")
const DRIVE := 30.0          # m/s along the motorway
const PARK_SIDE := 22.0      # --soak-motorway: metres off the motorway's line, where the host stands
const CAR_EVERY := 1.0       # seconds between looks at the cars
const CAR_STUCK_S := 90.0    # a car standing longer than this, not at a light, is stuck
const STUCK_MOVE := 2.0      # metres a car must move to be going
const STACK_M := 1.5         # two cars' centres nearer than this across ...
const LONG_MS := 100.0     # --soak-motorway: a frame longer than this is said at once (SOAK long)
const STACK_UP := 3.0        # ... and this up are stacked (one in the other, or on it)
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
const FOOT_NEAR := 250.0     # --soak-foot: the next street point at least this far off
const FOOT_FAR := 600.0      # and at most this
const RUN_EVERY := 20.0      # seconds: running RUN_ON of every RUN_EVERY
const RUN_ON := 12.0
const PUNCH_M := 2.2
const FOOT_STUCK_S := 6.0
const FOOT_STUCK_M := 3.0
const FOOT_HOPS := 3
const FOOT_LOST := 90.0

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
var motorway := false        # --soak-motorway
var _park := Vector3.ZERO
var _next_cars := 0.0
var _cars: Dictionary = {}   # --soak-motorway: car instance id -> [still since, where it stood still]
var _born := 0
var _gone := 0
var _stuck_most := 0.0
var _stacked_most := 0
var _car_look := {"alive": 0, "near": 0, "stuck": 0, "stacked": 0, "strays": 0}
var _was := {}              # --soak-motorway: the last frame's counts (_long_frame)
var _stuck_told := {}        # cars already printed as stuck (each once)
var foot := false            # --soak-foot
var _goal := Vector3.ZERO
var _streets := PackedVector3Array()   # --soak-foot: every street point a walker may be sent to
var _rng := RandomNumberGenerator.new()
var _foot := {"walked": 0.0, "hops": 0, "shots": 0, "punches": 0, "deaths": 0, "goals": 0}
var _was_at := Vector3.ZERO
var _held_at := Vector3.ZERO
var _held_clock := 0.0
var _held_times := 0
var _aside := 0.0            # seconds left of turning aside after being held up
var _was_dead := false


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
		elif a == "--soak-motorway":
			motorway = true
		elif a == "--soak-foot":
			foot = true
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	_last_us = Time.get_ticks_usec()
	# (a link that drops says so: Iteration 356's guest went quietly at minute 21, core/main.gd _host_gone)
	multiplayer.peer_disconnected.connect(func(id): print("SOAK host: guest %d left at %.1f min" % [id, _clock / 60.0]))
	multiplayer.server_disconnected.connect(func(): print("SOAK guest: the host's link dropped at %.1f min" % (_clock / 60.0)))
	if OS.get_cmdline_user_args().has("--soak-trim"):
		_trim_check()
		return
	Engine.max_fps = 0 if DisplayServer.get_name() == "headless" else 60
	if multiplayer.is_server():
		Rules.set_value("base:police", 0)
		Rules.set_value("base:fall_harm", false)
		var waited := 0.0
		while multiplayer.get_peers().size() < (0 if motorway else 1 if town or foot else 2) and waited < 150.0:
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
	if motorway:
		line = _motorway()
		if line.size() < 2:
			print("SOAK motorway: no east_west motorway (run with --map=base:region)")
			return
		for i in line.size() - 1:
			length += line[i].distance_to(line[i + 1])
		var mid := _at(length * 0.5)
		var dir := (_at(length * 0.5 + 5.0) - mid) * Vector3(1, 0, 1)
		var side := Vector3(-dir.z, 0.0, dir.x).normalized() if dir.length() > 0.01 else Vector3.RIGHT
		_park = main.ground(mid + side * PARK_SIDE) + Vector3.UP
		me.set_physics_process(false)
		me.global_position = _park
		me.rotation.y = atan2(side.x, side.z)       # (facing the road)
		print("SOAK motorway: parked at %s, %.0f m off the motorway at %s (%.0f m long); hour %.2f, traffic rule %d" % [
			str(_park.snapped(Vector3.ONE * 0.1)), PARK_SIDE, str(mid.snapped(Vector3.ONE * 0.1)), length,
			float(Rules.get_value("base:time_of_day", 13.0)), int(Rules.get_value("base:traffic", 0))])
		return
	if foot:
		_rng.seed = 7100 + role
		for w in city.ways.list:
			if not (str(w["kind"]) in ["motorway", "ramp", "rail"]):
				for k in w["keys"]:
					var p: Vector2 = city.ways.flat(k)       # (grid junctions are not in ways.place: flat() has both)
					_streets.append(Vector3(p.x, 0.0, p.y))
		print("SOAK foot: role %d, %d street points" % [role, _streets.size()])
		me.weapon = "base:pistol"
		me.auto_move = true
		_was_at = me.global_position
		_held_at = me.global_position
		_held_clock = 0.0
		if role == 0:
			_next_goal()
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
	if motorway:
		me.global_position = _park
		me.velocity = Vector3.ZERO
		if _clock >= _next_cars:
			_next_cars += CAR_EVERY
			_look_at_cars()
	elif _carried:
		_along += DRIVE * delta
		_place()
	elif foot:
		_foot_step(delta)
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
	var gap := (now - _last_us) / 1000.0
	_worst = maxf(_worst, gap)
	_last_us = now
	if motorway and _started:
		_long_frame(gap)


## --soak-motorway: a frame over LONG_MS is said at once, with what it can be pinned on: the resources
## loaded in it (a first load, read from disk while the game waits), the nodes it added, ambient's
## own time in it (keeping the streets full, driving) and its parts' last pass, the idle bake's time
## in it, and Godot's own process and physics time for the frame (the game's work: a gap far over it
## is the machine not running the game, not the game being slow).
func _long_frame(gap: float) -> void:
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	var bake: Node = city.get("bake_ahead") if city != null else null
	var res := int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT))
	var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var keep := float(amb.stats.get("keep_ms", 0.0)) + float(amb.stats.get("drive_ms", 0.0)) if amb != null else 0.0
	var idle := float(bake.stats.get("idle_ms", 0.0)) if bake != null else 0.0
	if gap > LONG_MS and not _was.is_empty():
		var parts := []
		if amb != null:
			var kp: Dictionary = amb.stats.get("keep_parts", {})
			for k in kp:
				if int(kp[k]) > 5000:
					parts.append("%s %.0f" % [k, kp[k] / 1000.0])
		print("SOAK long %.2f %.0f ms resources %d->%d nodes %d->%d ambient %.1f ms idle_bake %.1f ms process %.1f ms physics %.1f ms people %d vehicles %d; ambient's parts over 5 ms (last pass): %s" % [
			_clock / 60.0, gap, int(_was["res"]), res, int(_was["nodes"]), nodes, keep - float(_was["keep"]), idle - float(_was["idle"]),
			Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0,
			get_tree().get_nodes_in_group("npcs").size(), get_tree().get_nodes_in_group("vehicles").size(), ", ".join(parts) if parts else "none"])
		print("SOAK long %.2f the loader's pieces in its last frame worked (%d frames ago): %s; the idle bake's worst piece %.0f ms (%s), squares baked %d, let go %d" % [
			_clock / 60.0, Engine.get_process_frames() - int(city.frame_logged), ", ".join(city.frame_log), float(bake.stats["idle_most"]) if bake != null else 0.0,
			str(bake.stats["idle_most_at"]) if bake != null else "-", int(bake.stats["idle_baked"]) if bake != null else 0, int(bake.stats.get("idle_dropped", 0)) if bake != null else 0])
	_was = {"res": res, "nodes": nodes, "keep": keep, "idle": idle}


## --soak-foot, every physics step: walk (and run) towards the goal, fight what is near, and count.
func _foot_step(delta: float) -> void:
	var here := me.global_position
	if me.dead:
		if not _was_dead:
			_foot["deaths"] += 1
		_was_dead = true
		Input.action_release("sprint")
		_was_at = here
		return
	_was_dead = false
	var step := (here - _was_at) * Vector3(1, 0, 1)
	if step.length() < 8.0:          # (a respawn or a hop is not walking)
		_foot["walked"] += step.length()
	_was_at = here
	me.auto_move = true
	if fmod(_clock, RUN_EVERY) < RUN_ON:
		Input.action_press("sprint")
	else:
		Input.action_release("sprint")
	var lead: Node3D = null
	if role == 0:
		if (_goal - here * Vector3(1, 0, 1)).length() < 6.0:
			_next_goal()
	else:
		lead = main.players.get_node_or_null("1") as Node3D
		if lead != null:
			_goal = lead.global_position * Vector3(1, 0, 1) + lead.global_basis.x * 3.0 * role
			if (lead.global_position - here).length() > FOOT_LOST:
				_hop(lead.global_position + lead.global_basis.x * 3.0)
	var d := (_goal - here) * Vector3(1, 0, 1)
	if _aside > 0.0:
		_aside -= delta
	elif d.length() > 0.5:
		me.rotation.y = atan2(-d.x, -d.z)
	if role != 0 and lead != null and d.length() < 2.0:
		me.auto_move = false         # (beside the host: wait for it)
	# Held up: turn aside for a moment; the host tries another point; again and again, a hop.
	if _clock - _held_clock >= FOOT_STUCK_S:
		var moved := ((here - _held_at) * Vector3(1, 0, 1)).length()
		var waiting := role != 0 and lead != null and d.length() < 4.0
		if moved < FOOT_STUCK_M and not waiting:
			_held_times += 1
			if _held_times >= FOOT_HOPS:
				_hop(_nearest_street(here + me.global_basis.z * -12.0))
				_held_times = 0
			else:
				me.rotation.y += _rng.randf_range(1.2, 2.0) * (1.0 if _rng.randf() < 0.5 else -1.0)
				_aside = 2.5
				if role == 0:
					_next_goal()
		else:
			_held_times = 0
		_held_at = me.global_position
		_held_clock = _clock
	if _clock >= _next_shot and me.vehicle == null:
		_next_shot = _clock + SHOT_EVERY
		var near := _nearest_person(25.0)
		if near != null:
			if near.global_position.distance_to(here) < PUNCH_M and main.combat.bare != "":
				main.combat.pull_trigger(main.combat.bare, near.global_position + Vector3.UP)
				_foot["punches"] += 1
			else:
				main.combat.pull_trigger("base:pistol", near.global_position + Vector3.UP)
				_foot["shots"] += 1


func _next_goal() -> void:
	var here := me.global_position * Vector3(1, 0, 1)
	for tries in 200:
		var p: Vector3 = _streets[_rng.randi() % _streets.size()]
		var far := p.distance_to(here)
		if far >= FOOT_NEAR and far <= FOOT_FAR:
			_goal = p
			_foot["goals"] += 1
			return
	_goal = _streets[_rng.randi() % _streets.size()]
	_foot["goals"] += 1


func _nearest_street(to: Vector3) -> Vector3:
	var best := to
	var bd := INF
	for p in _streets:
		var dd := p.distance_squared_to(to * Vector3(1, 0, 1))
		if dd < bd:
			bd = dd
			best = p
	return best


func _hop(to: Vector3) -> void:
	me.global_position = main.ground(to * Vector3(1, 0, 1)) + Vector3.UP
	me.velocity = Vector3.ZERO
	_was_at = me.global_position
	_foot["hops"] += 1
	if role == 0:
		_next_goal()


func _nearest_person(within: float) -> Node3D:
	var best: Node3D = null
	var bd := within
	for p in get_tree().get_nodes_in_group("npcs"):
		if p is Node3D and is_instance_valid(p) and not p.get("dead"):
			var d: float = p.global_position.distance_to(me.global_position)
			if d < bd:
				bd = d
				best = p
	return best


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
	if motorway:
		var amb: Node = Hooks.get_node_or_null("base_ambient")
		var st: Dictionary = amb.stats if amb != null else {}
		print("SOAK cars %.1f role %d alive %d near %d born %d gone %d sent %d faded %d wanted %d stuck %d stuck_most %.0f stacked %d stacked_most %d strays %d vehicles %d worst %.0f" % [
			_clock / 60.0, role, _car_look["alive"], _car_look["near"], _born, _gone, int(st.get("cars_sent", 0)),
			int(st.get("faded_out", 0)), int(st.get("cars_wanted", 0)), _car_look["stuck"], _stuck_most, _car_look["stacked"],
			_stacked_most, _car_look["strays"], get_tree().get_nodes_in_group("vehicles").size(), _worst])
		_stacked_most = 0
	if foot:
		var lead: Node3D = main.players.get_node_or_null("1") as Node3D
		print("SOAK foot %.1f role %d walked %.0f hops %d goals %d shots %d punches %d deaths %d x %.0f z %.0f host_off %.0f" % [
			_clock / 60.0, role, _foot["walked"], _foot["hops"], _foot["goals"], _foot["shots"], _foot["punches"], _foot["deaths"],
			me.global_position.x, me.global_position.z, lead.global_position.distance_to(me.global_position) if lead != null else -1.0])
	_worst = 0.0
	var lists := {}
	var made := {}
	_census(get_tree().root, lists, made)
	for k in lists:
		if int(lists[k]) > LIST_LEAST:
			print("SOAK list %.1f %s %d" % [_clock / 60.0, k, lists[k]])
	if foot:                         # (how many nodes carry each script: soak.py --foot judges a list per node)
		for f in made:
			if int(made[f]) > 1:
				print("SOAK count %.1f %s %d" % [_clock / 60.0, f, made[f]])
	print("SOAK took %.0f ms" % ((Time.get_ticks_usec() - t0) / 1000.0))
	_last_us = Time.get_ticks_usec()       # (the sample's own time is not a frame of the game's)
	_n += 1


## Host, --soak-motorway: every traffic car, once a CAR_EVERY: which came and went, which stand
## stuck, which are stacked, and which cars the game drives that are in no list (strays).
func _look_at_cars() -> void:
	var t0 := Time.get_ticks_usec()
	var amb: Node = Hooks.get_node_or_null("base_ambient")
	if amb == null:
		return
	var now := {}
	var nodes: Array = []
	var stuck := 0
	var near := 0
	var lost: Array = []
	for c in amb.cars:
		var v: Node3D = c["node"]
		if not is_instance_valid(v) or v.is_queued_for_deletion():
			continue
		var id := v.get_instance_id()
		now[id] = true
		nodes.append(v)
		var p := v.global_position
		if p.distance_to(_park) < 150.0:
			near += 1
		if not _cars.has(id):
			_cars[id] = [_clock, p]
			_born += 1
			if _born % 10 == 0 and OS.get_cmdline_user_args().has("--soak-break=cars"):
				lost.append(c)             # (the break: taken out of the list and left driving, a stray)
			continue
		var h: Array = _cars[id]
		if p.distance_to(h[1]) > STUCK_MOVE or amb._at_lights.has(v):
			h[0] = _clock
			h[1] = p
		elif _clock - float(h[0]) > CAR_STUCK_S:
			stuck += 1
			_stuck_most = maxf(_stuck_most, _clock - float(h[0]))
			if not _stuck_told.has(id):
				_stuck_told[id] = true
				print("SOAK stuck %.1f car %s at %s, stood %.0f s, %.0f m from the host, wait %.1f still %.1f" % [_clock / 60.0, v.name,
					str(p.snapped(Vector3.ONE * 0.1)), _clock - float(h[0]), p.distance_to(_park), float(c.get("wait", 0.0)), float(c.get("still", 0.0))])
	for c in lost:
		amb.cars.erase(c)
	for id in _cars.keys():
		if not now.has(id):
			_cars.erase(id)
			_stuck_told.erase(id)
			_gone += 1
	var stacked := 0
	for i in nodes.size():
		for j in range(i + 1, nodes.size()):
			var d: Vector3 = nodes[i].global_position - nodes[j].global_position
			if Vector2(d.x, d.z).length() < STACK_M and absf(d.y) < STACK_UP:
				stacked += 1
				if stacked <= 2:
					print("SOAK stacked %.1f %s and %s at %s" % [_clock / 60.0, nodes[i].name, nodes[j].name, str(nodes[i].global_position.snapped(Vector3.ONE * 0.1))])
	var strays := 0
	for v in get_tree().get_nodes_in_group("vehicles"):
		if is_instance_valid(v) and not now.has(v.get_instance_id()) and bool(v.get("autopilot")) and int(v.get("driver_id")) == 0 \
				and not bool(v.get("wrecked")) and float(v.get("fade")) <= 0.0 and not v.is_queued_for_deletion():
			strays += 1
	_stacked_most = maxi(_stacked_most, stacked)
	_car_look = {"alive": nodes.size(), "near": near, "stuck": stuck, "stacked": stacked, "strays": strays}
	_last_us += Time.get_ticks_usec() - t0       # (the look's own time is not a frame of the game's)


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
func _census(n: Node, lists: Dictionary, made: Dictionary = {}) -> void:
	var s: Script = n.get_script()
	if s != null and n != self:
		var file := str(s.resource_path).get_file()
		made[file] = int(made.get(file, 0)) + 1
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
		_census(k, lists, made)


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
##   T2 kept thoughts (core/mood.gd keep; item 456): 2000 thoughts felt over 100 game hours into one
##      record: at most "kept"."most" kept, their push on nerve and temper inside its bound.
## Ends SOAK TRIM: PASS or FAIL. --soak-break=knew puts the old way back (never trimmed): T1 must FAIL;
## --soak-break=thoughts takes away the cap and the limit: T2 must FAIL.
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
		# T2 kept thoughts (item 456): a long game feels every kept thought over and over; a cast
		# record holds at most "kept"."most" of them, and their push stays inside its bound.
		if OS.get_cmdline_user_args().has("--soak-break=thoughts"):
			Mood.kept_break = "unbounded"            # (no cap, no limit: T2 must FAIL)
		var waited := 0.0
		while not people._census() and waited < 60.0:     # (moods.json is folded in with the census)
			await _wait(0.5)
			waited += 0.5
		var c := Mood.kept_conf()
		var list: Array = []
		var marked: Array = ["saw_fight"]          # (one not marked: felt, never kept)
		for what in Mood.conf().get("thoughts", {}):
			if Mood.keep_hours(str(what)) > 0.0:
				marked.append(str(what))
		var hour := 0.0
		for i in 2000:
			Mood.keep(list, str(marked[i % marked.size()]), -40.0, hour)
			hour += 0.05
		var push := Mood.kept_offset(list, hour)
		var ok2: bool = marked.size() > 4 and list.size() <= int(c.get("most", 4)) and absf(push.x) <= float(c.get("nerve", 0.0)) + 0.0001 and absf(push.y) <= float(c.get("temper", 0.0)) + 0.0001
		print("SOAK TRIM T2 kept thoughts: %s (%d kept after 2000 felt over %.0f hours of %s; push %s)" % ["ok" if ok2 else "FAILED", list.size(), hour, marked, push])
		if not ok2:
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
