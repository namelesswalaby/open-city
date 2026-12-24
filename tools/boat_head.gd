extends Node
## Check, both halves: a guest who drives a boat keeps their head (card Q9).
##     -- --host --boathead --map=base:region --lag=150 --port=28220            and, beside it,
##     -- --join=127.0.0.1 --boathead --map=base:region --lag=150 --port=28220
##     --boathead-break=hide      the driver's head is hidden whenever "first person" is set, whichever
##                                camera is looking (the code before Windows 418): H3 must FAIL
##     --boathead-break=runover   a boat may run over the player at its own wheel: H4 must FAIL
## At Tolvermill's falls (mods/base/blocks/mill_falls.tscn). The guest is at the wheel of a motorboat,
## with the real view key; ten times a second each machine writes down the parts lost, the health,
## whether the driver's head is drawn there, and what is looking.
##   T1 down the river from 40 m above the pool's end, up the inlet, across the pool and at the dam
##   T2 across the pool at its bank, then round over its own wake
##   T3 at another boat, then at a swimmer (the host), who is hurt: a real blow still hurts
##   T4 photo mode, opened from the driver's own eyes
##   T5 the guest takes a boat that is under way, eight times (the lag stands between the host's word
##      and the guest's)
##   H1 nothing is ever cut off the guest, and they live
##   H2 the host always draws the driver's head
##   H3 the guest's own screen leaves the head out only while it looks out through their eyes, and
##      draws it in every other view (behind, cinema, photo)
##   H4 the boat never hurts the player at its wheel
##   H5 the swimmer in its way is hurt
##   H6 every view was really seen, and the boat really went
##   H7 with the guest at the wheel, full throttle, it goes over the dam's crest three times of three
##      and lies afloat below, in the same place on both machines (card Q10)
##   H8 and the guest's own picture of it goes as high as the host's boat did, and never jumps
##      Their faults: --boatdam-break=bow (the old square bow, both machines): H7 must FAIL;
##      --boathead-break=jump (the guest's boat is put 2 m up, once, in each crossing): H8 must FAIL
## Ends with BOATHEAD: PASS or FAIL, and BOATHEAD guest: PASS or FAIL.

const ID := "base:motorboat"
const CELL := Vector2i(-64, -67)
const POOL := 2.62
const TAIL := 0.3

const RAKED := "if rake is Array and rake.size() >= 2 else"

var main: Node
var me: Node3D
var city: Node
var guest := 0
var failed := 0
var zero := Vector3.ZERO
var along := Vector3.FORWARD
var across := Vector3.RIGHT
var stage := "start"
var watching: Node3D = null       # the boat being watched on this machine
var seen: Dictionary = {}         # view -> [samples, samples with the head drawn]
var wrong: Array = []
var hurts: Array = []             # host: every harm to anyone, with who decided it
var cuts: Array = []
var top_speed := 0.0
var lowest := INF
var lost_seen := 0
var head_off := 0
var host_samples := 0
var guest_says: Dictionary = {}
var _clock := 0.0
var _spawned: Array = []
var _steady := 0
var _last_view := ""
var _views_on := false
var _track: Dictionary = {}


func run(m: Node) -> void:
	main = m
	name = "BoatHead"
	if "--boatdam-break=bow" in OS.get_cmdline_user_args():      # (made fault, put into the running script from here, on both machines)
		var hull: GDScript = load("res://core/vehicle.gd")
		if not hull.source_code.contains(RAKED):
			_say(false, "the made fault does not find its place: %s" % RAKED)
		hull.source_code = hull.source_code.replace(RAKED, "if false else")
		print("BOATHEAD the made fault is in: %s" % (hull.reload(true) == OK))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	if not multiplayer.is_server():
		me.make_view()            # (headless makes no view, and without one the player takes no keys)
		guest_word.rpc_id(1, {"here": true})
		await _wait(420.0)        # (the host ends it; this is only a time limit)
		print("BOATHEAD guest: FAIL (the host never ended it)")
		get_tree().quit(1)
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Hooks.on("entity_spawned", func(info): _spawned.append(info["entity"]))
	Hooks.on("player_hurt", func(i): _harm("hurt %.1f, %.1f left, by %s" % [i["amount"], i["health"], i["by"]], i["id"]))
	Hooks.on("player_run_over", func(i): _harm("run over at %.1f m/s by a boat %s" % [i["speed"], "nobody drives" if i["vehicle"].driver_id == 0 else ("they themselves drive" if i["vehicle"].driver_id == i["id"] else "another player drives")], i["id"]))
	Hooks.on("player_killed", func(i): _harm("killed by %s" % i["by"], i["id"]))
	Hooks.on("limb_severed", func(i): cuts.append(i))
	await _host()
	_end()


func _host() -> void:
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 120000 and not (city.is_loaded(CELL) and city.is_live(CELL)):
		await get_tree().process_frame
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var set_node: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	if set_node == null:
		_say(false, "H0 the falls' square is built")
		return
	zero = set_node.global_position
	along = set_node.global_basis.z.normalized()
	across = set_node.global_basis.x.normalized()
	var waited := 0.0
	while not guest_says.get("here", false) and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	if not guest_says.get("here", false):
		_say(false, "H0 a guest joins (none after %.0f s)" % waited)
		return
	guest = multiplayer.get_peers()[0]
	_stand(_at(30.0, -60.0, POOL - 0.3))        # (near, so that both see the same water; out of the boat's way)
	guest_do.rpc_id(guest, "stand", _at(3.0, -165.0, TAIL - 0.3), Vector3.ZERO)
	guest_do.rpc_id(guest, "ready", Vector3.ZERO, Vector3.ZERO)
	waited = 0.0
	while not guest_says.get("ready", false) and waited < 120.0:
		await _wait(0.5)
		waited += 0.5
	if not guest_says.get("ready", false):
		_say(false, "H0 the guest's own copy of the falls is built (%.0f s)" % waited)
		return

	# T1: down the river, up the inlet, over the pool, at the dam.
	var v := await _boat(_at(8.0, -165.0, 0.0), along)
	await _wait(2.0)
	if not await _aboard(v):
		_say(false, "H0 the guest is at the wheel (driver %d, guest %d)" % [v.driver_id, guest])
		return
	_stage("T1 the inlet and the dam")
	var from: Vector3 = v.global_position
	guest_do.rpc_id(guest, "views", Vector3.ZERO, Vector3.ZERO)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0, 0))
	var furthest := -INF
	for i in 60 * 24:
		await get_tree().physics_frame
		furthest = maxf(furthest, (v.global_position - zero).dot(along))
	print("BOATHEAD T1 the boat went %.0f m and got to z %.1f m (the dam's crest is z 0), %.1f m/s at most; health %.0f of the guest, %.0f of the boat" % [
		from.distance_to(v.global_position), furthest, top_speed, main.combat.health_of(guest), v.health])
	_say(furthest > -20.0 and top_speed > 8.0, "H6 the guest's boat went up the inlet and over the pool to z %.1f m (the crest is z 0), up to %.1f m/s" % [furthest, top_speed])

	# T1b: over the dam's crest, three times.
	_stage("T1b over the crest")
	var over := 0
	var told7: Array = []
	var smooth := 0
	var told8: Array = []
	for k in 3:
		main.combat.heal(guest)
		v.health = v.full_health
		guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
		_put(v, _at(0.0, -70.0, 0.0), along)
		await _wait(1.5)
		guest_says.erase("at")
		guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0, 0))
		guest_do.rpc_id(guest, "track", Vector3.ZERO, Vector3.ZERO)
		var gone := false
		var top := -INF
		var i := 0
		var last := 60 * 14
		while i < last:
			await get_tree().physics_frame
			i += 1
			top = maxf(top, v.global_position.y)
			if not gone and (v.global_position - zero).dot(along) > 3.0:
				gone = true
				last = i + 60 * 6
				guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
		guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
		guest_do.rpc_id(guest, "where", Vector3.ZERO, Vector3.ZERO)
		var t := 0.0
		while not guest_says.has("at") and t < 5.0:
			await _wait(0.1)
			t += 0.1
		var there: Vector3 = guest_says.get("at", Vector3.INF)
		var apart := there.distance_to(v.global_position) if there != Vector3.INF else INF
		var wet := float(v.afloat_stats.get("wet", 0.0))
		var ok: bool = gone and v.driver_id == guest and wet > 0.5 and v.global_basis.y.y > 0.9 and apart < 0.5 and float(guest_says.get("up", 0.0)) > 0.9
		over += int(ok)
		var high: float = guest_says.get("top", -INF)
		var jump: float = guest_says.get("jump", INF)
		smooth += int(absf(high - top) < 0.5 and jump < 0.6)
		told8.append("y %.2f there, %.2f here, %.2f m in one step at most" % [high - zero.y, top - zero.y, jump])
		told7.append("%s, now z %.1f m, %.0f%% wet; %.2f m apart on the two screens; the guest's own went up to y %.2f and moved %.2f m in one step at most; health %.0f of the guest, %.0f of the boat" % [
			"over" if gone else "NOT over", (v.global_position - zero).dot(along), 100.0 * wet, apart, guest_says.get("top", 0.0) - zero.y, guest_says.get("jump", 0.0), main.combat.health_of(guest), v.health])
	_say(over == 3, "H7 the guest's boat over the crest and afloat below it %d times of 3: %s" % [over, "; ".join(told7)])
	_say(smooth == 3, "H8 the guest's own picture of it as high as the host's boat went, to 0.5 m, and never a jump of 0.6 m or more, %d times of 3: %s" % [smooth, "; ".join(told8)])

	# T2: at the bank, aground, then round over its own wake.
	_stage("T2 the bank and its own wake")
	_put(v, _at(10.0, -60.0, 0.0), -across)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0, 0))
	await _wait(9.0)
	_put(v, _at(4.0, -45.0, 0.0), -along)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 1, 0))
	await _wait(10.0)

	# T3: at another boat, and at a swimmer.
	_stage("T3 another boat")
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
	_put(v, _at(4.0, -72.0, 0.0), along)
	var other := await _boat(_at(4.0, -38.0, 0.0), across)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0, 0))
	await _wait(6.0)
	print("BOATHEAD T3 the other boat's health is %.0f after it, the guest's boat's %.0f" % [other.health, v.health])
	other.queue_free()
	_stage("T3 a swimmer")
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
	_put(v, _at(4.0, -72.0, 0.0), along)
	_stand(_at(4.0, -46.0, POOL - 0.9))
	await _wait(1.0)
	var mine: float = main.combat.health_of(1)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(1, 0, 0))
	var struck := INF
	for i in 60 * 6:
		await get_tree().physics_frame
		struck = minf(struck, main.combat.health_of(1))
	_say(struck < mine - 1.0, "H5 the swimmer in the boat's way is hurt: health %.0f, then %.0f" % [mine, struck])

	# T4: photo mode from the driver's own eyes.
	_stage("T4 photo mode")
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3(0.4, 0.6, 0))
	_put(v, _at(4.0, -60.0, 0.0), along)
	guest_do.rpc_id(guest, "photo", Vector3.ZERO, Vector3.ZERO)
	await _wait(9.0)
	guest_do.rpc_id(guest, "drive", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.0)
	guest_do.rpc_id(guest, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.5)
	v.queue_free()
	_stand(_at(30.0, -60.0, POOL - 0.3))

	# T5: the guest takes a boat that is under way.
	_stage("T5 boarding under way")
	var taken := 0
	for k in 8:
		main.combat.heal(guest)
		var swim := _at(2.0, -46.0, POOL - 0.9)
		guest_do.rpc_id(guest, "stand", swim, Vector3.ZERO)
		# The first four come bow first; the last four drift in broadside, and E is pressed later.
		var broad := k >= 4
		var w := await _boat(_at(2.0, -62.0, 0.0), across if broad else along)
		await _wait(1.5)
		guest_do.rpc_id(guest, "board", Vector3.ZERO, Vector3([2.9, 2.7, 2.5, 2.3][k % 4] if broad else 3.98, 0, 0))      # (E, the moment their own screen has it this near; it is offered within 4 m)
		var speed: float = [4.3, 4.6, 5.0, 5.6][k % 4]
		for i in 60 * 7:
			if w.driver_id == 0:
				w.linear_velocity = along * speed + Vector3.UP * w.linear_velocity.y
			elif i % 60 == 59:
				break
			await get_tree().physics_frame
		taken += int(w.driver_id == guest)
		if w.driver_id == guest:
			guest_do.rpc_id(guest, "use", Vector3.ZERO, Vector3.ZERO)
			await _wait(1.0)
		w.queue_free()
		await _wait(0.3)
	_say(taken >= 4, "H6 the guest took the wheel of a boat under way %d times of 8" % taken)
	_stage("done")
	guest_do.rpc_id(guest, "report", Vector3.ZERO, Vector3.ZERO)
	waited = 0.0
	while not guest_says.has("views") and waited < 10.0:
		await _wait(0.25)
		waited += 0.25

	var told: Dictionary = {}
	for h in hurts:
		told[h["line"]] = int(told.get(h["line"], 0)) + 1
	for l in told:
		print("BOATHEAD harm (%d times): %s" % [told[l], l])
	_say(cuts.is_empty() and lost_seen == 0 and lowest > 0.0,
		"H1 nothing was cut off the guest (%d cuts told of, %d samples with a part gone); their health was never under %.0f" % [cuts.size(), lost_seen, lowest])
	_say(host_samples > 200 and head_off == 0, "H2 the host drew the driver's head in %d of %d samples" % [host_samples - head_off, host_samples])
	var own: Array = hurts.filter(func(h): return h["who"] == guest and h["own"])
	_say(own.is_empty(), "H4 the boat hurt the player at its wheel %d times%s" % [own.size(), "" if own.is_empty() else ": " + str(own[0]["line"])])
	_say(guest_says.get("ok", false), "H3 on the guest's own screen: %s" % guest_says.get("line", "no word from the guest"))


## Host: one line for every harm, and whether the hurt player was at a boat's wheel.
func _harm(what: String, who: int) -> void:
	var p: Node = main.players.get_node_or_null(str(who))
	var own := false
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not v.boat.is_empty() and v.driver_id == who:
			own = true
	hurts.append({"who": who, "own": own, "line": "%s: %s %s; at a boat's wheel by the host's word: %s, by their own: %s" % [
		stage, "the guest" if who == guest else "the host", what, own, p.in_car if p else "?"]})


func _physics_process(delta: float) -> void:
	if not _track.is_empty() and me != null and me.vehicle != null:      # (the guest's own picture of the boat, every step)
		var now: Vector3 = me.vehicle.global_position
		if "--boathead-break=jump" in OS.get_cmdline_user_args() and not _track.has("put") and _track.has("last"):      # (made fault: 2 m up, once)
			_track["put"] = true
			now += Vector3.UP * 2.0
		_track["top"] = maxf(_track["top"], now.y)
		if _track.has("last"):
			_track["jump"] = maxf(_track["jump"], now.distance_to(_track["last"]))
		_track["last"] = now
	_clock += delta
	if _clock < 0.1 or main == null or me == null or stage == "start" or stage == "done":
		return
	_clock = 0.0
	var who: int = guest if multiplayer.is_server() else multiplayer.get_unique_id()
	watching = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id == who and not v.boat.is_empty():
			watching = v
	var lost: Array = Net.shared.get("lost", {}).get(who, [])
	lost_seen += int(not lost.is_empty())
	if multiplayer.is_server():
		lowest = minf(lowest, float(main.combat.health_of(who)))
	if watching == null or not is_instance_valid(watching._driver) or watching._driver_for != who or not watching._driver.is_inside_tree():
		return
	top_speed = maxf(top_speed, watching.linear_velocity.length())
	var drawn: bool = watching._driver.is_visible_in_tree() and (watching._head_part == null or watching._head_part.is_visible_in_tree())
	if multiplayer.is_server():
		host_samples += 1
		head_off += int(not drawn)
		return
	var view := _view()
	_steady = _steady + 1 if view == _last_view else 0      # (the moment a view changes in is not judged)
	_last_view = view
	if _steady < 2 or me.vehicle != watching:
		return
	var s: Array = seen.get_or_add(view, [0, 0])
	s[0] += 1
	s[1] += int(drawn)
	if drawn == (view == "eyes"):
		wrong.append("%s, %s: the head %s" % [stage, view, "drawn" if drawn else "not drawn"])


## Guest: what is looking, judged by the camera that is really in use.
func _view() -> String:
	if main.photo != null and main.photo.active:
		return "photo"
	if get_viewport().get_camera_3d() != me.cam:
		return "cinema"
	return "eyes" if me.first_person else "behind"


## Guest: the host's word.
@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3, controls: Vector3) -> void:
	match what:
		"stand":
			_stand(at)
		"use":
			me._use()
		"drive":
			me.auto_drive = controls
		"board":
			for i in 60 * 7:
				for v in get_tree().get_nodes_in_group("vehicles"):
					if not v.boat.is_empty() and v.driver_id == 0 and v.reach_from(me.global_position) < controls.x:
						me._use()
						return
				await get_tree().physics_frame
		"ready":
			var t := 0.0
			while t < 110.0 and not city.is_loaded(CELL):      # (is_live is the host's alone)
				await _wait(0.5)
				t += 0.5
			guest_word.rpc_id(1, {"ready": city.is_loaded(CELL)})
		"views":
			_cycle_views()
		"track":
			_track = {"top": -INF, "jump": 0.0}
		"where":
			var mine: Node3D = me.vehicle
			var d := _track.duplicate()
			_track = {}
			d.merge({"at": mine.global_position if mine else Vector3.INF, "up": mine.global_basis.y.y if mine else 0.0})
			guest_word.rpc_id(1, d)
		"photo":
			_views_on = false
			await _wait(0.4)
			var tries := 0
			while _view() != "eyes" and tries < 6:
				_press("view")
				tries += 1
				await _wait(0.4)
			await _wait(1.5)
			var got: bool = main.photo.enter()
			await _wait(3.0)
			if got:
				main.photo.leave()
			await _wait(1.0)
			print("BOATHEAD guest photo mode from the driver's eyes: %s" % ("opened and left" if got else "did not open"))
		"report":
			var line := ""
			for k in seen:
				line += "%s%s %d of %d" % [", " if line != "" else "", k, seen[k][1], seen[k][0]]
			var all := true
			for k in ["eyes", "behind", "cinema", "photo"]:
				all = all and int(seen.get(k, [0, 0])[0]) >= 8
			line = "the head drawn, by view: %s; %d samples wrong%s%s" % [line, wrong.size(), "" if wrong.is_empty() else " (%s)" % wrong[0], "" if all else "; not every view was seen"]
			var ok := wrong.is_empty() and all and lost_seen == 0
			print("BOATHEAD guest %s: %s" % ["ok" if ok else "FAIL", line])
			print("BOATHEAD guest: %s" % ("PASS" if ok else "FAIL"))
			guest_word.rpc_id(1, {"views": true, "ok": ok, "line": line})
		"end":
			await _wait(0.2)
			get_tree().quit(0)


@rpc("authority", "call_remote", "reliable")
func guest_stage(s: String) -> void:
	stage = s


@rpc("any_peer", "call_remote", "reliable")
func guest_word(d: Dictionary) -> void:
	guest_says.merge(d, true)


## Guest: the view key, every second and a half, as a player pressing it (behind, eyes, cinema, round).
func _cycle_views() -> void:
	_views_on = true
	while _views_on:
		await _wait(1.5)
		if _views_on and me.vehicle != null:
			_press("view")


func _press(action: String) -> void:
	for ev: InputEvent in InputMap.action_get_events(action):
		if ev is InputEventKey:
			var e: InputEventKey = ev.duplicate()
			e.pressed = true
			Input.parse_input_event(e)      # (all the way in, so the idle camera wakes on it as in play)
			await get_tree().process_frame
			e = e.duplicate()
			e.pressed = false
			Input.parse_input_event(e)
			return


func _stage(s: String) -> void:
	stage = s
	guest_stage.rpc_id(guest, s)


func _aboard(v: Node3D) -> bool:
	guest_do.rpc_id(guest, "stand", v.to_global(Vector3(-2.6, 0.3, 0.0)), Vector3.ZERO)
	await _wait(1.5)
	guest_do.rpc_id(guest, "use", Vector3.ZERO, Vector3.ZERO)
	await _wait(1.5)
	return v.driver_id == guest


func _at(x: float, z: float, y: float) -> Vector3:
	var p := zero + across * x + along * z
	p.y = zero.y + y
	return p


func _boat(at: Vector3, dir: Vector3) -> Node3D:
	_spawned.clear()
	var v: Node3D = main.spawn_entity({"id": ID, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.z)) + 0.3, at.z)), "transient": true})
	await _wait(0.5)
	return v


func _put(v: Node3D, at: Vector3, dir: Vector3) -> void:
	v.global_transform = Transform3D(Basis.looking_at(-dir, Vector3.UP), Vector3(at.x, float(city.water_at(at.x, at.z)) - 0.2, at.z))
	v.linear_velocity = Vector3.ZERO
	v.angular_velocity = Vector3.ZERO


func _stand(at: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = at


func _say(ok: bool, what: String) -> void:
	print("BOATHEAD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	if guest != 0:
		guest_do.rpc_id(guest, "end", Vector3.ZERO, Vector3.ZERO)
	print("BOATHEAD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.6)
	get_tree().quit(1 if failed else 0)
