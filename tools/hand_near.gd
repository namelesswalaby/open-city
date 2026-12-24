extends Node
## Check, host and guest: the host's look for far cars to hand over (core/far_crowd.gd hand_overs) walks only the roads near a player's
## ring, and finds the very same cars as a look through all of them. In the region map with its own traffic at 13:00 the host stands at
## Main and Sixth, is carried through the town at 14 m/s, along the motorway at 60 m/s, and is moved 1.5 km at once; the guest stands
## in the town. Some ten times a second both looks are made at the same moment:
##   H1 they give the same list: the same cars, places, speeds and order, so none is handed over later, elsewhere or not at all
##   H2 there was something to hand over: at least LEAST in all, some of them for the guest's ring alone
##   H3 at each moved step too (the first look after the host was moved is one of them)
##   H4 on each machine a car that was handed over stands where that machine last had the far car, within what it drives meanwhile
##     -- --host --autotest=hand_near [--handnear-break=tight] --map=base:region --port=N   and   -- --join=127.0.0.1 --autotest=hand_near --map=base:region --port=N
## --handnear-break=tight: the bound leaves out how far a car and a player come before the next look. It must FAIL.
## It prints what each of the two looks took, in script; a look through all is timed in the same moment. Ends HANDNEAR: PASS or FAIL.

const CORNER := Vector2(-7262, 7962)
const TOWN := [Vector2(-7262, 7962), Vector2(-6600, 7920), Vector2(-6200, 7700), Vector2(-7000, 7750)]
const LEAST := 40
const GAP := 12.0                     # metres: 20 m/s for the 0.3 s between two looks here and the news of a car, and its length

var main: Node
var far: Node
var amb: Node
var who := ""
var fails := PackedStringArray()
var looks := 0
var asked := 0
var other := 0                        # asked for a ring that is not the host's
var wrong := 0
var first_wrong := ""
var usec := [0, 0]                    # all, near
var bits := [0, 0, 0, 0]              # the near look: real cars that came of far ones, streets, ways, who is high up
var roads := [0, 0]                   # lanes in range, and near a ring
var last := {}                        # far car id -> [place, when] as this machine last had it
var twins := {}                       # far car id -> true: its real car has been looked at
var gaps: Array = []
var outs: Array = []                  # metres from the nearest player where a far car became a real one


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	who = "host" if multiplayer.is_server() else "guest"
	far = main.far_crowd
	amb = get_tree().root.get_node("Hooks").get_node("base_ambient")
	if who == "host":
		far.hand_tight = "--handnear-break=tight" in OS.get_cmdline_user_args()
		Rules.set_value("base:day_length", 0.0)
		Rules.set_value("base:time_of_day", 13.0)
		Rules.set_value("base:police", 0)
		_put(main.local_player(), CORNER)
		var t0 := Time.get_ticks_msec()
		while multiplayer.get_peers().is_empty() and Time.get_ticks_msec() - t0 < 90000:
			await _wait(0.5)
		if multiplayer.get_peers().is_empty():
			fails.append("no guest came")
		await _wait(8.0)
		for p: Node3D in main.players.get_children():
			if p != main.local_player():
				_put(p, CORNER + Vector2(300, 0))
		await _wait(12.0)
		await _part("standing", 60.0, [], 0.0)
		await _part("through the town at 14 m/s", 90.0, TOWN, 14.0)
		await _part("the same at 60 m/s", 40.0, TOWN, 60.0)
		for at: Vector2 in [CORNER + Vector2(1500, 0), CORNER, CORNER + Vector2(0, -1500), CORNER]:
			_put(main.local_player(), at)
			await _part("moved to %.0f, %.0f at once" % [at.x, at.y], 8.0, [], 0.0)
		print("HANDNEAR host: %d moments, %d hand-overs asked for, %d of them for the guest's ring alone; %d moments differ" % [looks, asked, other, wrong])
		print("HANDNEAR host: one look through all took %.2f ms, near a ring only %.2f ms (script, the mean)" % [usec[0] / 1000.0 / maxi(1, looks), usec[1] / 1000.0 / maxi(1, looks)])
		print("HANDNEAR host: of the near look: real cars that came of far ones %.2f, streets near %.2f, ways near %.2f, who is high up %.2f ms; %d of %d lanes walked" % (bits.map(func(b: int) -> float: return b / 1000.0 / maxi(1, looks)) + [roads[1] / maxi(1, looks), roads[0] / maxi(1, looks)]))
		print("HANDNEAR host: the street itself handed over %d in this time, %d cars out, %d wanted" % [int(amb.stats.get("handed_over", 0)), amb.cars.size(), int(amb.stats.get("cars_wanted", 0))])
		if wrong > 0:
			fails.append("in %d of %d moments the look near a ring did not find what the look through all does: %s" % [wrong, looks, first_wrong])
		if asked < LEAST or other == 0:
			fails.append("too little to go by: %d asked for, %d for the guest's ring alone" % [asked, other])
	else:
		while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and Time.get_ticks_msec() < 600000 and not _over():
			_watch()
			await _wait(0.1)
	_end()


## The host's own street stops (its rule is 0) when it is done: the guest's sign to end too.
func _over() -> bool:
	return int(Rules.get_value("base:traffic", 16)) == 0


func _part(what: String, secs: float, round_: Array, pace: float) -> void:
	var t0 := Time.get_ticks_msec()
	var was := [looks, asked, wrong]
	var leg := 0
	var gone := 0.0
	var n := 0
	var me: Node3D = main.local_player()
	while Time.get_ticks_msec() - t0 < secs * 1000.0:
		if n % 6 == 0:
			_both()
			_watch()
		n += 1
		await get_tree().physics_frame
		if pace > 0.0:
			var a: Vector2 = round_[leg]
			var b: Vector2 = round_[(leg + 1) % round_.size()]
			gone += pace / Engine.physics_ticks_per_second
			var p := a.lerp(b, minf(1.0, gone / a.distance_to(b)))
			me.global_position = Vector3(p.x, main.city.height(p.x, p.y) + 1.0, p.y)
			me.velocity = Vector3((b - a).normalized().x, 0, (b - a).normalized().y) * pace
			if gone >= a.distance_to(b):
				leg = (leg + 1) % round_.size()
				gone = 0.0
	print("HANDNEAR host: %s: %d moments, %d asked for, %d differ" % [what, looks - was[0], asked - was[1], wrong - was[2]])


## The same question asked both ways at the same moment.
func _both() -> void:
	var anchors: Array = []
	var going: Array = []
	for p: Node3D in main.players.get_children():
		anchors.append(p.global_position)
		going.append(amb._moving.get(p, Vector3.ZERO))
	var t: float = main.radio.now()
	var got: Array = []
	for all in [true, false]:
		far.hand_all = all
		var was := int(far.stats.get("hand_usec", 0))
		got.append(far.hand_overs(anchors, t, going))
		usec[0 if all else 1] += int(far.stats["hand_usec"]) - was
	var at := [Time.get_ticks_usec()]     # (what the near look is made of)
	far._gather_twins()
	at.append(Time.get_ticks_usec())
	var streets: int = far._lanes_near(anchors).size()
	at.append(Time.get_ticks_usec())
	var ways: int = far._way_lanes_near(anchors).size()
	at.append(Time.get_ticks_usec())
	far._gather_real(anchors)
	at.append(Time.get_ticks_usec())
	for i in 4:
		bits[i] += at[i + 1] - at[i]
	roads[0] += far._lanes.size() + far._way_lanes.size()
	roads[1] += streets + ways
	looks += 1
	asked += got[0].size()
	for h: Array in got[0]:
		if far._flat2(h[1], anchors[0]) > 200.0 * 200.0:
			other += 1
	if got[0] != got[1]:
		wrong += 1
		if first_wrong == "":
			var names: Array = got[1].map(func(h: Array) -> String: return h[0])
			var lost: Array = got[0].filter(func(h: Array) -> bool: return not names.has(h[0]))
			first_wrong = "%d against %d, the first left out %s" % [got[1].size(), got[0].size(), lost[0].slice(0, 2) if not lost.is_empty() else "none, but one differs"]


## Where this machine has its far cars, and each real car that has come of one since the last look.
func _watch() -> void:
	var me: Vector3 = main.local_player().global_position
	var anchors: Array = main.players.get_children().map(func(p: Node3D) -> Vector3: return p.global_position)
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		var id := str(v.get("far_id"))
		if id == "" or id == "<null>" or twins.has(id):
			continue
		twins[id] = true
		if last.has(id) and Time.get_ticks_msec() - last[id][1] < 400:
			gaps.append(Vector2(v.global_position.x - last[id][0].x, v.global_position.z - last[id][0].z).length())
			outs.append(sqrt(anchors.map(func(a: Vector3) -> float: return far._flat2(a, v.global_position)).min()))
	var shown: Dictionary = far._shown
	var ready: bool = far._shown_ready
	far._look_round(me)
	far._place_cars(me, main.radio.now(), [], false, [])
	far._shown = shown
	far._shown_ready = ready
	for s: Array in far.sky_lines:
		last[s[0]] = [s[2], Time.get_ticks_msec()]


func _put(p: Node3D, at: Vector2) -> void:
	p.teleport.rpc_id(int(str(p.name)), Vector3(at.x, maxf(main.city.height(at.x, at.y), 0.0) + 1.0, at.y))


func _wait(secs: float) -> void:
	await get_tree().create_timer(secs).timeout


func _end() -> void:
	gaps.sort()
	outs.sort()
	if gaps.is_empty():
		fails.append("no far car became a real one before this machine's eyes")
	else:
		print("HANDNEAR %s: %d far cars became real ones here, %.0f to %.0f m from the nearest player (middle %.0f); each stood within %.1f m of where the far car was last seen (middle %.1f)" % [who, gaps.size(), outs[0], outs[-1], outs[outs.size() / 2], gaps[-1], gaps[gaps.size() / 2]])
		if gaps[-1] > GAP:
			fails.append("a real car stood %.1f m from the far car it came of" % gaps[-1])
	print("HANDNEAR: %s" % ("PASS" if fails.is_empty() else "FAIL (%s)" % "; ".join(fails)))
	if who == "host":
		Rules.set_value("base:traffic", 0)
		await _wait(6.0)
	main.quit_quietly()
