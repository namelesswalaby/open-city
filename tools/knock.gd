extends Node
## Check, both halves: a car knocks a street thing loose (core/knock.gd; docs/objects.md section 4; card B02).
##     -- --host --knock [--knock-kind=base:sign] [--knock-alone] [--knock-break=rule|back]
##     -- --host --knock --knock-count      counts only: the anchored things on each square of the map, by kind
##     -- --host --knock --knock-cost       in a window: the frame in which 1, and in which 10, are knocked loose at once, five times each
##     -- --join=127.0.0.1 --knock=guest      (start it when the host has said K4 to see what a late joiner sees; its K6 line says which it was)
##     -- --host --knock --knock-picture    in a window: one standing and the same one knocked down, saved in .test/knock_pics/
##   K0 the kind is on the list, has a speed it comes loose at, and has a loose twin of its own mass;
##   K1 three of them with a clear run, on squares that have been kept in their files first;
##   K2 a car at 2 m/s runs into one: it stands, and the car is stopped;
##   K3 a car at 10 m/s knocks one down and drives on: its box is gone, one loose thing of its mass lies near, it is in what everyone is told, the car keeps its speed and is unhurt;
##   K4 what the swap costs the step it happens in (printed; not judged);
##   K5 its square built again live, put back from memory, and put back from its kept file, leaves it out; live and from the file the same things stand;
##   K7 of the two that stand closest together on the whole map only the one meant is told and taken, and no box near them is told as another thing;
##   K8 of two people 6 m off, both look round or step back;
##   K6 a guest who joins with one already down sees it gone, and the loose one where the host has it;
##   K12 the loose one of every kind on the list is the thing itself, drawn and solid as its own model is, on the host and on a guest;
##   K13 with its model missing nothing is made: it stands, stops the car, and one error line names it;
##   K9 a guest at the wheel knocks one down and drives on;
##   K15 a car put in and taken away again in the same frame leaves no error line (the engine's "Lambda capture ... was freed").
## Made faults: --knock-break=rule (everything stops the car, as until 2026-12-23), --knock-break=back (it stands again when its square is built again),
## --knock-break=box (the loose one is a stand-in box, as from 0.1.963 until this was found: K12), --knock-break=made (one is made for the kind with no model: K13);
## on the guest --knock-break=guest (its own car waits for the host's word against the post: K9).
## Ends with KNOCK: PASS or FAIL (the guest: KNOCK guest: PASS or FAIL).

const Baked := preload("res://core/baked.gd")
const Batch := preload("res://core/batch.gd")
const Knock := preload("res://core/knock.gd")
const Kinds := preload("res://core/kinds.gd")

const AWAY := Vector3(2500, 0, 0)      # far enough for a square to be put away
var main: Node
var city: Node
var me: Node3D
var failed := 0
var ear := Ear.new()                   # counts the engine's error lines about a function left holding something that is gone
var kind := "base:sign"
var who := "KNOCK"


class Ear extends Logger:
	var heard: Array = []

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _script_backtrace: Array) -> void:
		if (code + " " + rationale).contains("Lambda capture"):
			heard.append((code + " " + rationale).strip_edges().substr(0, 90))


const JOIN_WITHIN := 270      # seconds a guest goes on asking to join


func run(m: Node) -> void:
	main = m
	city = m.city
	OS.add_logger(ear)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--knock-kind="):
			kind = a.get_slice("=", 1)
	if OS.get_cmdline_user_args().has("--knock=guest"):
		if not await _get_in():
			return
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if "--knock-pair" in OS.get_cmdline_user_args():
		name = "PineCheck"
		who = "KNOCK TREES host" if multiplayer.is_server() else "KNOCK TREES guest"
		await _watch_pine()
		_end()
		return
	if OS.get_cmdline_user_args().has("--knock=guest"):
		who = "KNOCK guest"
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	if "--knock-trees" in OS.get_cmdline_user_args():
		who = "KNOCK TREES"
		if "--knock-pine-picture" in OS.get_cmdline_user_args():
			await _pine_picture()
		else:
			await _trees()
		_end()
		return
	var rec: Dictionary = Kinds.of("street/" + kind)
	var twin_def: Dictionary = Mods.defs.get(kind + Knock.LOOSE, {})
	_say(Knock.kinds().has(kind) and float(rec.get("loose_at", 0.0)) > 0.5 and is_equal_approx(float(twin_def.get("mass", -1.0)), float(rec["mass"])),
		"K0 %s: on the list, %.0f kg, comes loose at %.2f m/s, its loose twin %s kg" % [kind, rec.get("mass", 0.0), rec.get("loose_at", 0.0), twin_def.get("mass", "none:")])
	await _there_and_gone()
	if OS.get_cmdline_user_args().has("--knock-count"):
		await _count()
		return
	if OS.get_cmdline_user_args().has("--knock-cost"):
		await _cost()
		return
	var runs := await _runs(3)
	if not _say(runs.size() >= 3, "K1 %d of them with a clear run of %.1f m" % [runs.size(), RUN]):
		_end()
		return
	if OS.get_cmdline_user_args().has("--knock-picture"):
		await _picture(runs[1])
		return
	var slow: Array = runs[0]
	var fast: Array = runs[1]
	var a := await _drive(slow, 2.0, 0.6, true)
	_say(not a["through"] and (a["asked"] or a["past"] > -0.6) and a["speed"] < 0.6 and _stands(slow) and not city.broken_things.has(slow[0]),
		"K2 at 2.0 m/s: touched it %s (or stopped at its face: Godot may not report a touch while the car holds its maximum of contacts, core/vehicle.gd LOOK_BACK), went past %s, its nose %.2f m past the post, its speed after %.2f m/s, the thing stands %s" % [a["asked"], a["through"], a["past"], a["speed"], _stands(slow)])
	print("KNOCK note: K2 step by step: %s" % [a["log"]])
	var side: Vector3 = Vector3.UP.cross(fast[4]) * 6.0
	var folk: Array = []
	for s: float in [1.0, -1.0]:
		var stand: Vector3 = _land(fast[2].origin + side * s) + Vector3.UP
		folk.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, randf() * TAU), stand), "path": [stand], "transient": true, "armed": false}))
	await _wait(1.0)
	var b := await _drive(fast, _fast(), 4.0)
	var twins := _twins()
	var lies := INF
	for t in twins:
		if str(t.get_meta("data", {}).get("knocked", "")) == fast[0]:
			lies = Vector2(t.global_position.x - fast[2].origin.x, t.global_position.z - fast[2].origin.z).length()
	var ones: Array = twins.filter(func(e): return str(e.get_meta("data", {}).get("knocked", "")) == fast[0])
	_say(b["through"] and b["kept"] > minf(0.9, 1100.0 / (1100.0 + float(rec["mass"])) - 0.05) and b["hurt"] < 1.0 and not _stands(fast) and city.broken_things.has(fast[0]) and ones.size() == 1 and lies < 40.0,
		"K3 at %.1f m/s: went past %s with %.0f%% of its speed, hurt %.1f; its box stands %s, everyone told %s, %d loose one(s), %.1f m from where it stood" % [_fast(), b["through"], b["kept"] * 100.0, b["hurt"], _stands(fast), city.broken_things.has(fast[0]), ones.size(), lies])
	if not ones.is_empty():
		_own_shape(ones[0], kind, ", knocked down by that car,")
	print("KNOCK note: K3 step by step: %s" % [b["log"]])
	print("KNOCK note: everything knocked down so far: %s" % [city.knock.told.get("log", [])])
	_say(b["after"] > 4.0, "K3 and it rolls on: %.1f m/s one second after the touch (nobody at its wheel), %.1f m past" % [b["after"], b["past"]])
	var lying: Array = _twins().filter(func(e): return str(e.get_meta("data", {}).get("knocked", "")) == fast[0])
	if not lying.is_empty():
		await _wait(1.5)
		var it: Node3D = lying[0]
		var c := await _drive([fast[0], kind, Transform3D(Basis(), it.global_position), fast[3], fast[4]], _fast(), 4.0)
		print("KNOCK note: a second car at 10 m/s over the one lying there: %.1f m/s a second after its nose reached it, hurt %.1f, moved it %.1f m; %s" % [c["after"], c["hurt"], 0.0, c["log"]])
	var said: Array = folk.map(func(f): return str(f.knocked_answer))
	_say(said.all(func(w): return w in ["look", "back_off"]), "K8 two people 6 m off: %s" % [said])
	for f in folk:
		f.queue_free()
	print("KNOCK K4 the swap: %.2f ms at the most in its step; a square's list made in %.2f ms at the most" % [city.knock.told["swap_ms_most"], city.knock.told["list_ms_most"]])
	if city.broken_things.has(fast[0]):
		# Left and come back to: put back from memory, then, with nothing kept there, from its file.
		var home := me.global_position
		await _be(home + AWAY, fast[3] + Vector2i(25, 0))
		var gone := await _gone(fast[3])
		await _be(home, fast[3])
		_say(gone and _built(fast[3]) and not _stands(fast), "K5 its square put away %s and back from memory, it stands %s" % [gone, _stands(fast)])
		# One that falls while its square is kept in memory here (somebody else knocks it down).
		var home_slow: Vector3 = slow[2].origin + Vector3(3, 0, 0)
		await _be(home_slow, slow[3])
		await _be(home_slow + AWAY, slow[3] + Vector2i(25, 0))
		await _gone(slow[3])
		var kept: bool = city._kept.has(slow[3])
		city.break_thing(slow[0], 0, kind, slow[2].origin)
		await _be(home_slow, slow[3])
		_say(kept and _built(slow[3]) and not _stands(slow), "K5 another falls while its square is kept in memory here %s: come back to, it stands %s" % [kept, _stands(slow)])
		# Live: the maker leaves it out.
		var again := Node3D.new()
		city._stand_street_things(fast[3], again)
		var live := _standing(again, fast[3])
		again.free()
		var keep_mb = city.stream["keep_mb"]
		city.stream["keep_mb"] = 0.0
		for k in city._kept.keys():
			city._unkeep(k).queue_free()
		await _be(home + AWAY, fast[3] + Vector2i(25, 0))
		gone = await _gone(fast[3])
		var had = city.cells[fast[3]].get("building")
		await _be(home, fast[3])
		var filed := _standing(city.cells[fast[3]].get("root"), fast[3])
		city.stream["keep_mb"] = keep_mb
		_say(gone and had == null and city.knock.told.get("from_file", {}).has(fast[3]) and not filed.has(fast[0]) and not live.has(fast[0]) and filed == live and live.size() > 1,
			"K5 built again live it stands %s; put away %s and back from its kept file %s, it stands %s; %d things stand there as from the file, %d as built live, the same ones %s" % [
			live.has(fast[0]), gone, city.knock.told.get("from_file", {}).has(fast[3]), filed.has(fast[0]), filed.size(), live.size(), filed == live])
	else:
		_say(false, "K5 not asked: nothing came loose")
	await _close_pair()
	await _one_of_each(fast[2].origin)
	await _no_model(runs[2])
	if OS.get_cmdline_user_args().has("--knock-alone"):
		print("KNOCK note: K6, the guest's half, NOT RUN (--knock-alone): unknown, not a pass")
		_end()
		return
	Net.share("knock_test", {"key": fast[0], "at": fast[2].origin, "square": fast[3], "kind": kind, "twins": twins.size(), "drive": {"key": runs[2][0], "at": runs[2][2].origin, "way": runs[2][4], "square": runs[2][3]}})
	var t := 0.0
	while main.players.get_child_count() < 2 and t < 240.0:
		await _wait(0.5)
		t += 0.5
	if _say(main.players.get_child_count() >= 2, "K6 a guest joined after %.0f s, with the thing already down (its own log judges what it sees)" % t):
		t = 0.0
		while main.players.get_child_count() >= 2 and t < 200.0:
			for tw in _twins():
				Net.share("knock_twin", {"key": str(tw.get_meta("data", {}).get("knocked", "")), "at": tw.global_position})
			await _wait(1.0)
			t += 1.0
	_end()


## The keys of a square's things that have their box under this root.
func _standing(root: Node, k: Vector2i) -> Array:
	var out: Array = []
	var list: Array = city.knock.things(k)
	for n in list.size():
		var one := ["%d,%d,%d" % [k.x, k.y, n], str(list[n]["id"]), list[n]["world"], k]
		if _box_at(root, one) != null:
			out.append(one[0])
	return out


## K7: the two of this kind that stand closest together on the whole map: each box is told as its own thing, and with one
## taken the other stands. And every box on every square built here is told as the thing it is.
func _close_pair() -> void:
	var best := INF
	var pair: Array = []
	var looked := 0
	for c: Vector2i in city.cells:
		var mine: Array = []
		var list: Array = city.street_things(c)
		for t: Dictionary in list:
			t["world"] = (t["xform"] as Transform3D).translated(city.origin(c))
		for n in list.size():
			if list[n]["id"] == kind and not city.broken_things.has("%d,%d,%d" % [c.x, c.y, n]):
				mine.append(["%d,%d,%d" % [c.x, c.y, n], kind, list[n]["world"], c])
		for i in mine.size():
			for j in range(i + 1, mine.size()):
				var d: float = mine[i][2].origin.distance_to(mine[j][2].origin)
				if d < best:
					best = d
					pair = [mine[i], mine[j]]
		looked += 1
		if looked % 60 == 0:
			await get_tree().process_frame
	if not _say(not pair.is_empty(), "K7 two %s on one square" % kind):
		return
	var home := me.global_position
	await _be(pair[0][2].origin + Vector3(3, 1, 0), pair[0][3])
	var asked := 0
	var wrong := 0
	for c: Vector2i in city.cells:
		var body: Node = city.cells[c]["root"].get_node_or_null("Street") if city.cells[c].get("root") != null else null
		if body == null:
			continue
		var list: Array = city.knock.things(c)
		for n in list.size():
			var one := ["%d,%d,%d" % [c.x, c.y, n], str(list[n]["id"]), list[n]["world"], c]
			var cs = _box_at(city.cells[c]["root"], one)
			if cs == null:
				continue
			asked += 1
			var got: Array = _told(body, cs)
			if got.is_empty() or got[0] != one[0]:
				wrong += 1
	var street: Node = city.cells[pair[0][3]]["root"].get_node_or_null("Street") if city.cells[pair[0][3]].get("root") != null else null
	var both: bool = street != null and _stands(pair[0]) and _stands(pair[1])
	var own := both
	if both:
		for one in pair:
			own = own and _told(street, _box_at(city.cells[one[3]]["root"], one))[0] == one[0]
	city.break_thing(pair[0][0], 0, kind, pair[0][2].origin)
	await _wait(0.3)
	_say(both and own and not _stands(pair[0]) and _stands(pair[1]), "K7 the closest two on the map, %.2f m apart on square %s: both stood %s, each told as itself %s; with one taken it stands %s and the other %s" % [
		best, pair[0][3], both, own, _stands(pair[0]), _stands(pair[1])])
	_say(asked > 20 and wrong == 0, "K7 %d boxes on the squares there asked whose they are: %d told wrong" % [asked, wrong])
	await _be(home, city.cell_of(home))


func _told(body: StaticBody3D, cs: Node) -> Array:
	var got: Array = city.knock.thing_of(body, body.shape_owner_get_shape_index(_owner_of(body, cs), 0))
	return got if not got.is_empty() else [""]


func _owner_of(body: StaticBody3D, cs: Node) -> int:
	for id in body.get_shape_owners():
		if body.shape_owner_get_owner(id) == cs:
			return id
	return -1


## The game tries to join once, and a host still building its city may not answer in time: the guest then stood at
## the title for good and wrote no verdict. So it asks again each time it is refused, and says so if it never gets in.
func _get_in() -> bool:
	var address := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--join="):
			address = a.get_slice("=", 1)
	var refused := [0]
	main.multiplayer.connection_failed.connect(func(): refused[0] += 1)
	var asked := 0
	var began := Time.get_ticks_msec()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
		if refused[0] > asked:
			asked = refused[0]
			print("KNOCK guest note: the host did not answer, asking again (%d)" % asked)
			main._join(address)
		if Time.get_ticks_msec() - began > JOIN_WITHIN * 1000:
			who = "KNOCK guest"
			_say(false, "K6 the guest got into the host's game within %d s (refused %d time(s))" % [JOIN_WITHIN, asked])
			_end()
			return false
	return true


func _guest() -> void:
	var at_join: Array = city.broken_things.keys()
	var t := 0.0
	me.global_position = _land(me.global_position + AWAY * -1.0) + Vector3.UP * 0.8      # (out of the way: the host has squares put away that would stay for a guest beside them)
	while not Net.shared.has("knock_twin") and t < 300.0:
		await _wait(0.5)
		t += 0.5
	var told: Dictionary = Net.shared.get("knock_test", {})
	if not _say(not told.is_empty() and Net.shared.has("knock_twin"), "K6 the host says what is down (after %.0f s)" % t):
		_end()
		return
	kind = told["kind"]
	var k: Vector2i = told["square"]
	await _be(told["at"] + Vector3(3, 1, 0), k)
	var one := []
	for r in city.knock.things(k).size():
		if "%d,%d,%d" % [k.x, k.y, r] == told["key"]:
			one = [told["key"], kind, city.knock.things(k)[r]["world"], k]
	await _wait(2.0)
	var host_at: Vector3 = Net.shared["knock_twin"]["at"]
	var off := INF
	for tw in _twins():
		off = minf(off, tw.global_position.distance_to(host_at))
	_say(not one.is_empty() and city.is_loaded(k) and not _stands(one) and city.broken_things.has(told["key"]),
		"K6 its square is built here and it does not stand (box here %s); it was down before this one joined: %s" % [_stands(one) if not one.is_empty() else "not found", at_join.has(told["key"])])
	_say(off < 0.5, "K6 the loose one lies %.2f m from where the host has it" % off)
	for tw in _twins():
		if str(tw.get_meta("data", {}).get("knocked", "")) == told["key"]:
			_own_shape(tw, kind, ", knocked down by the host's car, here")
	for id: String in Knock.kinds():
		var found: Array = main.entities.get_children().filter(func(e): return str(e.get("def_id")) == id + Knock.LOOSE and str(e.get_meta("data", {}).get("knocked", "")) == "")
		_own_shape(found[0] if not found.is_empty() else null, id, " here")
	await _guest_drives(told["drive"])
	_end()


## K9: a guest's own car, at full throttle from 4 m off, knocks one down and keeps its speed as the guest feels it:
## the least in the second after the touch is over 80% of what it had.
func _guest_drives(to: Dictionary) -> void:
	var at: Vector3 = to["at"]
	var way: Vector3 = to["way"]
	await _be(at - way * 18.0, to["square"])                     # (away from where it is put: the host moves a car off the asker)
	await _wait(3.0)                                             # (and the host builds the ground there)
	var start := _land(at - way * 6.6) + Vector3.UP * 0.6
	# Asked again every 6 s: a request made before the host knows this guest has moved here is refused (100 m, core/main.gd guest_may), in silence.
	var car: Node3D = null
	var waited := 0.0
	var asks := 0
	while car == null and waited < 30.0:
		if waited >= asks * 6.0:
			asks += 1
			main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), start))
		await _wait(0.5)
		waited += 0.5
		car = main.find_entity("base:sedan", start, 4.0)
	await _wait(1.5)
	if not _say(is_instance_valid(car), "K9 a car for the guest, after %.1f s, asked for %d time(s)" % [waited, asks]):
		print("KNOCK guest note: cars here: %s, wanted at %s" % [main.entities.get_children().filter(func(e): return e.get("def_id") == "base:sedan").map(func(e): return e.global_position), start])
		return
	me.global_position = car.global_position + Vector3.UP.cross(way) * 2.2 + Vector3.UP * 0.4
	await _wait(0.6)
	me.pending_vehicle = car
	car.rpc_id(1, "request_enter")
	await _wait(1.5)
	Net.ui_open = false
	var half: float = car.body_size.z * 0.5
	var before := 0.0
	var least := INF
	var gone_at := -1.0
	var met_at := -1.0
	var past := -INF
	var trace: Array = []
	var t := 0.0
	while t < 6.0 and past < 4.0:
		me.auto_drive = Vector3(1, 0, 0)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
		past = (car.global_position - at).dot(way) + half
		if past > -0.6 and trace.size() < 40:
			var near: Array = _twins().map(func(e): return snappedf(e.global_position.distance_to(car.global_position), 0.1))
			trace.append("%.1f at %+.2f%s%s" % [car.linear_velocity.length(), past, " let" if int(city.knock.told.get("let", 0)) > 0 else "", " loose %s" % [near.min()] if not near.is_empty() else ""])
		if past < -0.15:
			before = car.linear_velocity.length()
		else:
			if met_at < 0.0:
				met_at = t
			if t < met_at + 1.0:
				least = minf(least, car.linear_velocity.length())
		if gone_at < 0.0 and city.broken_things.has(to["key"]):
			gone_at = t
	me.auto_drive = null
	print("KNOCK guest note: K9 step by step: %s" % [trace])
	_say(me.vehicle == car and gone_at > 0.0 and past >= 4.0 and least > before * 0.8, "K9 the guest at the wheel: at %.1f m/s, the sign gone here %.2f s after the touch, the least speed felt %.1f m/s, %.1f m past it" % [before, gone_at - met_at, least, past])


## In a window: one standing, then knocked down by a car and lying there. .test/knock_pics/.
func _picture(one: Array) -> void:
	if DisplayServer.get_name() == "headless":
		print("KNOCK pictures: none (headless)")
		get_tree().quit()
		return
	var dir := ProjectSettings.globalize_path("res://.test/knock_pics")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1920, 1080)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:time_of_day", 13.0)
	var cam := Camera3D.new()
	cam.fov = 55.0
	main.add_child(cam)
	me.visible = false
	var side: Vector3 = Vector3.UP.cross(one[4])
	for shot in ["standing", "knocked"]:
		var at: Vector3 = one[2].origin
		if shot == "knocked":
			var d := await _drive(one, _fast(), 4.0)
			await _wait(3.0)
			for t in _twins():
				if str(t.get_meta("data", {}).get("knocked", "")) == one[0]:
					at = t.global_position
			print("KNOCK picture: the car went past %s with %.0f%% of its speed; the thing lies %.1f m from where it stood" % [d["through"], d["kept"] * 100.0, at.distance_to(one[2].origin)])
		cam.look_at_from_position(_land(at - one[4] * 3.4 + side * 2.2) + Vector3.UP * 1.9, at + Vector3.UP * (1.2 if shot == "standing" else 0.1), Vector3.UP)
		cam.current = true
		await _wait(3.0)
		await RenderingServer.frame_post_draw
		var err := get_viewport().get_texture().get_image().save_png(dir.path_join("%s_%s.png" % [kind.get_slice(":", 1), shot]))
		print("KNOCK picture %s: %s" % [shot, "saved" if err == OK else "NOT SAVED (%d)" % err])
	get_tree().quit()


func _count() -> void:
	var by := {}              # kind -> [on each square that has any]
	var all: Array = []
	for c: Vector2i in city.cells:
		var here := {}
		for t in city.street_things(c):
			if str(Kinds.of("street/" + str(t["id"])).get("heft", "")) == "anchored":
				here[t["id"]] = int(here.get(t["id"], 0)) + 1
		var sum := 0
		for id in here:
			if not by.has(id):
				by[id] = []
			by[id].append(here[id])
			sum += here[id]
		all.append(sum)
		if all.size() % 60 == 0:
			await get_tree().process_frame
	all.sort()
	var total: int = all.reduce(func(a, b): return a + b, 0)
	print("KNOCK count: %d squares; anchored things: %d in all, %d on the fullest square, %d on the middle one, %d squares with none" % [all.size(), total, all[-1], all[all.size() / 2], all.count(0)])
	for id: String in by:
		by[id].sort()
		print("KNOCK count: %s: %d in all, on %d squares, %d at the most, %.0f kg, loose at %.2f m/s" % [id, by[id].reduce(func(a, b): return a + b, 0), by[id].size(), by[id][-1], Kinds.of("street/" + id)["mass"], Kinds.of("street/" + id)["loose_at"]])
	print("KNOCK: PASS (a count: nothing judged)")
	get_tree().quit()


## In a window: no cars, the swap alone (the copy shrunk, the box freed, the loose prop made, the sound, people told).
func _cost() -> void:
	var here: Vector2i = city.cell_of(me.global_position)
	var left: Array = []
	for c: Vector2i in city.cells:
		if Vector2(c - here).length() < 6.0 and city.is_loaded(c):
			var list: Array = city.knock.things(c)
			for n in list.size():
				var one := ["%d,%d,%d" % [c.x, c.y, n], str(list[n]["id"]), list[n]["world"], c]
				if Kinds.of("street/" + one[1]).get("heft", "") == "anchored" and _stands(one):
					left.append(one)
	left.sort_custom(func(a, b): return a[2].origin.distance_to(me.global_position) < b[2].origin.distance_to(me.global_position))
	for many in [0, 1, 10]:
		var worst: Array = []
		for i in 5:
			await _wait(1.0)
			var most := 0.0
			for f in 6:
				if f == 1:
					for j in many:
						if not left.is_empty():
							var one: Array = left.pop_front()
							city.break_thing(one[0], 0, one[1], one[2].origin)
							if Mods.defs.has(one[1] + Knock.LOOSE):
								main.spawn_entity({"id": one[1] + Knock.LOOSE, "xform": one[2].orthonormalized().translated(Vector3.UP), "transient": true})
				var a := Time.get_ticks_usec()
				await get_tree().process_frame
				most = maxf(most, (Time.get_ticks_usec() - a) / 1000.0)
			worst.append(most)
		worst.sort()
		print("KNOCK cost: %d at once: the longest frame of the six round it, five times: %s ms" % [many, worst.map(func(w): return snappedf(w, 0.1))])
	print("KNOCK: PASS (a measure: nothing judged; %s)" % DisplayServer.get_name())
	get_tree().quit()


## [key, kind, where, square] for up to `most` of the kind with 14 m clear on their way, their squares built, kept in their files where they can be.
## How fast the car is sent at it: 10 m/s, or 2.5 m/s over what the thing comes loose at (a bench takes 9.0, a field gate 11.2, and a car sent at 10 m/s
## has 1.3 less by the time it arrives, with nobody at the wheel).
func _fast() -> float:
	return maxf(10.0, float(Kinds.of("street/" + kind).get("loose_at", 0.0)) + 2.5)


func _runs(most: int) -> Array:
	var out: Array = []
	var here: Vector2i = city.cell_of(me.global_position)
	var near: Array = []
	var no_box := 0
	for c: Vector2i in city.cells:
		if Vector2(c - here).length() < 14.0:
			near.append(c)
	near.sort_custom(func(x, y): return Vector2(x - here).length() < Vector2(y - here).length())
	for c: Vector2i in near:
		if out.size() >= most:
			break
		var list: Array = city.knock.things(c)
		var mine := []
		for n in list.size():
			if list[n]["id"] == kind:
				mine.append(["%d,%d,%d" % [c.x, c.y, n], kind, list[n]["world"], c])
		if mine.is_empty():
			continue
		await _be(mine[0][2].origin + Vector3(0, 1, 0), c)
		var before := int(city.bake_stats.get("kept", 0))
		await _wait(2.0)
		for one in mine:
			if out.size() >= most:
				break
			if not _stands(one):
				no_box += 1
				continue
			var way := _clear_way(one)
			if way != Vector3.ZERO:
				one.append(way)
				out.append(one)
		print("KNOCK note: square %s has %d, %d usable so far, %d with no box found (%d squares kept meanwhile); in the way: %s" % [c, mine.size(), out.size(), no_box, int(city.bake_stats.get("kept", 0)) - before, _in_way])
	return out


## The way (level) a car can come at it: RUN m clear before and AFTER m behind, on ground that hardly rises. ZERO for none.
const RUN := 9.5
const AFTER := 5.0                # (more for a heavy thing: the car coasts to a stop with nobody at its wheel and a wall at 5 m ended it at 0 m/s, hurt 12.8, with a 96 kg post box: B02)
var _in_way := {}                 # what stopped a way -> how often

func _clear_way(one: Array) -> Vector3:
	var after := AFTER + maxf(0.0, float(Kinds.of("street/" + str(one[1])).get("mass", 0.0)) - 30.0) * 0.08      # (96 kg: 10.3 m, 150 kg: 14.6 m, 205 kg: 19 m)
	var at: Vector3 = one[2].origin
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	for i in 24:
		var way := Vector3(sin(TAU * i / 24.0), 0, cos(TAU * i / 24.0))
		var what := ""
		for part in [[-0.6, -RUN], [0.6, after]]:
			var box := BoxShape3D.new()
			box.size = Vector3(2.2, 0.9, absf(part[1] - part[0]))
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.exclude = [me.get_rid()]
			q.transform = Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), at + way * (part[0] + part[1]) * 0.5 + Vector3.UP * 0.95)
			var met := space.intersect_shape(q, 1)
			if not met.is_empty() and what == "":
				what = String((met[0].collider as Node).name).rstrip("0123456789")
		for d in [-RUN, -RUN * 0.5, after]:
			if absf(_land(at + way * d).y - at.y) > 0.35 and what == "":
				what = "the ground"
		if what == "":
			return way
		_in_way[what] = int(_in_way.get(what, 0)) + 1
	return Vector3.ZERO


func _drive(one: Array, speed: float, gap: float, held := false) -> Dictionary:
	var at: Vector3 = one[2].origin
	var way: Vector3 = one[4]
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), _land(at - way * 9.0) + Vector3.UP * 0.6), "transient": true})
	var half: float = car.body_size.z * 0.5
	car.global_position = _land(at - way * (half + gap + 0.06)) + Vector3.UP * 0.6
	me.global_position = _land(at - way * 9.2) + Vector3.UP * 0.8      # (behind it: looking for the runs left the player on the thing itself, and a slow car was wedged against them, short of it, in one run of three)
	var early: int = city.knock.told["asked"]
	var stood := (car.global_position - at).dot(way) + half
	await _wait(1.0)
	var health: float = car.health
	var asked: int = city.knock.told["asked"]
	var log: Array = ["put at %+.2f, settled at %+.2f, touched it meanwhile %d" % [stood, (car.global_position - at).dot(way) + half, asked - early]]
	car.linear_velocity = way * speed
	car.set("_last_vel", way * speed)
	var before := speed
	var kept := 0.0
	var touched := false
	var past := -INF
	var met := -1
	var after := 0.0
	for i in 180:
		if held and city.knock.told["asked"] == asked and past < 1.0:  # (nobody is at the wheel: it would roll to a stop short of it)
			car.linear_velocity = Vector3(way.x * speed, car.linear_velocity.y, way.z * speed)
		await get_tree().physics_frame
		past = maxf(past, (car.global_position - at).dot(way) + half)
		if met < 0 and past > -0.1:
			met = i
		if met >= 0 and i == met + 60:
			after = car.linear_velocity.length()
		if i % 12 == 0 and log.size() < 16:
			var on: Array = car.get_colliding_bodies().map(func(b): return "%s/%s" % [b.get_parent().name, b.name])
			log.append("%.2f at %+.2f%s" % [car.linear_velocity.length(), (car.global_position - at).dot(way) + half, " on %s" % [on] if not on.is_empty() else ""])
		if float(car.health) < health - 0.05 and not log.has("hurt"):
			log.append("hurt")
			log.append("%.1f harm at %+.2f, going %.1f, on %s" % [health - float(car.health), (car.global_position - at).dot(way) + half, car.linear_velocity.length(), car.get_colliding_bodies().map(func(b): return "%s/%s" % [b.get_parent().name, b.name])])
		if city.knock.told["asked"] == asked and not touched:
			before = car.linear_velocity.length()
		elif kept == 0.0:
			kept = car.linear_velocity.length() / maxf(before, 0.01)
		touched = touched or city.knock.told["asked"] > asked or past > -0.12
	var out := {"asked": city.knock.told["asked"] > asked, "touched": touched, "through": past > half * 2.0 + 0.3, "speed": car.linear_velocity.length(), "past": past, "after": after, "kept": kept, "hurt": health - float(car.health)}
	out["log"] = log
	car.queue_free()
	await _wait(0.3)
	return out


func _box_at(root: Node, one: Array) -> Node:
	var body: Node = root.get_node_or_null("Street") if root != null else null
	if body == null:
		return null
	var own: Transform3D = (one[2] as Transform3D).translated(-city.origin(one[3])).orthonormalized()      # (a box's place is in its square's metres)
	for cs in body.get_children():
		if cs is CollisionShape3D and not cs.is_queued_for_deletion():
			for m: Vector3 in city.knock._middles(one[1]):
				if (own * m).distance_to(cs.transform.origin) < Knock.NEAR:
					return cs
	return null


func _stands(one: Array) -> bool:
	return _box_at(city.cells[one[3]].get("root"), one) != null


func _twins() -> Array:
	return main.entities.get_children().filter(func(e): return str(e.get("def_id")) == kind + Knock.LOOSE)


## The land under a place (main.ground adds the height it is given).
func _land(at: Vector3) -> Vector3:
	return main.ground(Vector3(at.x, 0, at.z))


## Stand somewhere until its square is built (or, far away, until 40 s are up).
func _be(at: Vector3, k: Vector2i) -> void:
	me.global_position = _land(at) + Vector3.UP * 0.8
	city.refresh(true)
	var t := 0.0
	while t < 40.0 and not _built(k):
		await _wait(0.25)
		t += 0.25
	await _wait(1.0)


## K12: every kind on the list, not only the one this run drives at: its loose one is the thing itself, against the
## thing's own model file as this check reads it: solid at its size, drawn with its surfaces, on its mass.
func _own_shape(e: Node, id: String, where: String) -> void:
	var def: Dictionary = Mods.data("street").get(id, {})
	var file: Node3D = Mods.model(Mods.dir_of(id.get_slice(":", 0)).path_join(str(def.get("model", ""))))
	if file == null or e == null:
		_say(false, "K12 %s%s: %s" % [id, where, "no loose one is here" if e == null else "its model file cannot be read"])
		return
	var want := _drawn(file)
	var got := _drawn(e)
	file.free()
	var solid := Vector3.ZERO
	for c in e.get_children():
		if c is CollisionShape3D and c.shape is BoxShape3D:
			solid = (c.shape as BoxShape3D).size
	_say(want[1] > 0 and solid.distance_to(want[0]) < 0.02 and got[0].distance_to(want[0]) < 0.02 and got[1] == want[1],
		"K12 %s%s is the thing itself: solid %s m, drawn %s m with %d corners; its model %s m with %d" % [id, where, solid.snappedf(0.01), got[0].snappedf(0.01), got[1], want[0].snappedf(0.01), want[1]])


## K15: a car put in and taken away in the same frame, each way it can go: put away in the step it came (queue_free), the same
## from a timer's end (as a check that waits does it), and at once (free). First of all the run, because the engine may say its line only once.
func _there_and_gone() -> void:
	var rows: Array = []
	for way in ["put away in the same step", "put away in the same step, after a wait", "freed at once"]:
		var had: int = ear.heard.size()
		if way.contains("wait"):
			await _wait(0.1)
		else:
			await get_tree().physics_frame
		var car: Node = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), me.global_position + Vector3(0, 40, 0)), "transient": true})
		var came := car is RigidBody3D
		if way == "freed at once":
			car.free()
		else:
			car.queue_free()
		for i in 5:
			await get_tree().physics_frame
			await get_tree().process_frame
		rows.append("%s: %s, %d line(s)" % [way, "a car came" if came else "NO CAR", ear.heard.size() - had])
		if not came:
			ear.heard.append("no car was made")
	_say(ear.heard.is_empty(), "K15 a car there and gone in one frame: %s %s" % ["; ".join(rows), ear.heard])


## K13: a kind whose model is not there: no loose one, no box; the thing stands and stops the car, and it is said once.
func _no_model(one: Array) -> void:
	await _be(one[2].origin - one[4] * 9.2, one[3])
	var def: Dictionary = Mods.data("street")[kind]
	var was := str(def["model"])
	var had: Dictionary = Mods.defs[kind + Knock.LOOSE]
	var others: Dictionary = Knock.cannot.duplicate()
	if not OS.get_cmdline_user_args().has("--knock-break=made"):     # (made fault: it is there after all, so it does come loose)
		Mods.defs.erase(kind + Knock.LOOSE)
		def["model"] = "models/not_there.glb"
	Knock.add_props()
	Knock.add_props()
	var none := not Mods.defs.has(kind + Knock.LOOSE)
	var props: int = _twins().size()
	var a := await _drive(one, _fast(), 2.0, true)
	var more: int = _twins().size() - props
	var why := str(Knock.cannot.get(kind, ""))
	def["model"] = was
	Knock.cannot = others
	Mods.defs[kind + Knock.LOOSE] = had
	_say(none and _stands(one) and not city.broken_things.has(one[0]) and not a["through"] and more == 0 and why.contains("not_there.glb"),
		"K13 with its model missing a car at 10 m/s knocks nothing loose: it stands %s, went past %s, %d loose ones made, and it is said: %s" % [_stands(one), a["through"], more, why])


## [the size of all that is drawn under a node, in its own metres, and how many corners].
func _drawn(top: Node) -> Array:
	var box := AABB()
	var corners := 0
	var all: Array = top.find_children("*", "MeshInstance3D", true, false)
	if top is MeshInstance3D:
		all.append(top)
	for mi: MeshInstance3D in all:
		var x := Transform3D()
		var n: Node = mi
		while n != top and n is Node3D:
			x = (n as Node3D).transform * x
			n = n.get_parent()
		var b: AABB = x * mi.mesh.get_aabb()
		box = b if corners == 0 else box.merge(b)
		for i in mi.mesh.get_surface_count():
			corners += mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX].size()
	return [box.size, corners]


## Host: one of each kind on the list, held still over the street, for both halves to look at.
func _one_of_each(at: Vector3) -> void:
	var ids: Array = Knock.kinds()
	var here := {}
	for i in ids.size():
		var e: Node = main.spawn_entity({"id": str(ids[i]) + Knock.LOOSE, "xform": Transform3D(Basis(), at + Vector3(i * 3.0, 14.0, 0)), "transient": true}) if Mods.defs.has(str(ids[i]) + Knock.LOOSE) else null
		if e is RigidBody3D:
			e.freeze = true
		here[ids[i]] = e
	await _wait(0.3)
	for id: String in ids:
		_own_shape(here[id], id, "")
	_say(not ids.is_empty(), "K12 all %d kinds on the list looked at" % ids.size())


func _gone(k: Vector2i) -> bool:
	for i in 120:
		if not city.is_loaded(k):
			return true
		await _wait(0.5)
	return false


## Is the square there, down to its street things? (it is "loaded" from its first piece on)
func _built(k: Vector2i) -> bool:
	if not city.is_loaded(k):
		return false
	return city.knock.things(k).is_empty() or city.cells[k]["root"].get_node_or_null("Street") != null


func _say(ok: bool, what: String) -> bool:
	print("%s %s: %s" % [who, "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
	return ok


func _end() -> void:
	if multiplayer.is_server():
		print("KNOCK note: everything knocked down in this run: %s" % [city.knock.told.get("log", [])])
	print("%s: %s" % [who, "PASS" if failed == 0 else "FAIL (%d)" % failed])
	get_tree().quit(0 if failed == 0 else 1)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


# A flat strip high above the map, with its own square number and no traffic.
const STRIP := Vector2i(201, 0)
const PINE := "base:models/tree_pine.glb"
var strip_at: Vector3
var strip: Node3D
var scatter := {"models": [PINE], "leaves": ["#3a5238", "#44583a"]}


func _prepare_strip() -> void:
	Batch.keep_places = true
	# The idle baker can stamp neighboring squares while this one is up.
	city.cells[STRIP] = {"block_id": "strip", "block": {"scatter": [scatter]}, "pad": strip_at.y,
		"level": true, "rough": 0.0, "turn": 0, "root": null, "live": false, "stash": [], "visited": false}


func _strip_floor() -> StaticBody3D:
	var floor_body := StaticBody3D.new()
	var floor_box := CollisionShape3D.new()
	var floor_shape := BoxShape3D.new()
	floor_shape.size = Vector3(60, 1, 240)
	floor_box.shape = floor_shape
	floor_body.add_child(floor_box)
	floor_body.position = strip_at - Vector3.UP * 0.5
	main.world.add_child(floor_body)
	return floor_body


func _trees() -> void:
	strip_at = me.global_position + Vector3.UP * 200.0
	_prepare_strip()
	var floor_body := _strip_floor()
	if "--knock-tree-cost" in OS.get_cmdline_user_args():
		await _pine_line()
	else:
		await _pine_pair()
	city.cells.erase(STRIP)
	if is_instance_valid(strip):
		strip.queue_free()
	floor_body.queue_free()


func _new_strip() -> void:
	strip = Node3D.new()
	strip.position = strip_at
	main.world.add_child(strip)
	city.cells[STRIP]["root"] = strip


func _pine_pair() -> void:
	_new_strip()
	var spots := [[Vector3.ZERO, 4.0, 0.4], [Vector3(3, 0, 0), 4.0, 0.9],
		[Vector3(-8, 0, 0), 4.0, 0.0], [Vector3(8, 0, 0), 10.0, 0.0]]
	city._plant_trees(STRIP, strip, spots, scatter)
	var body := strip.get_node("Trees") as StaticBody3D
	var batch := body.get_node_or_null("Kind0") as MultiMeshInstance3D
	if not _say(batch != null and batch.multimesh.instance_count == 4, "four pines in one batch"):
		return
	var original: PackedFloat32Array = batch.get_meta("places")
	var data = Baked.read_street(city, STRIP, strip, [])
	if not _say(not data is String and Baked.read_trees(city, STRIP, strip, [body], data) == "", "original trees ready to keep"):
		return
	var result := await _pine_drive(0, 10.0)
	var key := "%d,%d,0,0" % [STRIP.x, STRIP.y]
	var falls: Dictionary = Net.shared.get("broken_trees", {})
	if not _say(falls.size() == 1 and falls.has(key), "4 m at 10 m/s leaves one shared break, got %d" % falls.size()):
		return
	if not _say((body.get_child(0) as CollisionShape3D).disabled, "hit box disabled"):
		return
	# A car rolling free loses speed by itself, so the same drive down an empty lane is the measure.
	var clear := await _pine_drive(-4, 10.0)
	_say(result["cross"] > clear["cross"] * 0.9 and result["hurt"] == 0.0 and falls.size() == 1,
		"crossed at %.2f m/s, %.2f with no tree there, harm %.1f" % [result["cross"], clear["cross"], result["hurt"]])
	if not _say(_down(key, original, 0, 1), "one hidden slot and one stump, neighbor intact"):
		return
	var tops: Array = city.knock.tops
	var forward := false
	if tops.size() == 1:
		var top: MultiMeshInstance3D = tops[0]
		var pose := _tree_pose(top, 0)
		forward = pose.basis.y.z > 0.0 and falls[key]["way"].dot(Vector3.BACK) > 0.99
	_say(forward, "top tips forward")
	await _wait(3.0)
	_say(tops.is_empty(), "no falling tops after three seconds")
	city._keep(strip, STRIP)
	city.cells[STRIP]["root"] = null
	var kept_key := "%d,%d,0,1" % [STRIP.x, STRIP.y]
	var fall: Dictionary = falls[key].duplicate()
	fall["at"] = strip_at + Vector3(3, 0, 0)
	var heard: int = city.knock.told.get("heard", 0)
	Net.share_add("broken_trees", kept_key, fall)
	var returned: bool = city._take_kept(STRIP)
	city._up.erase(STRIP)
	city._near_in.erase(STRIP)
	await get_tree().physics_frame
	_say(returned and _down(key, original, 0, 2) and _down(kept_key, original, 1, 2)
		and tops.is_empty() and city.knock.told.get("heard", 0) == heard, "both stumps back from memory, no replay")
	var path := "user://knock_trees_%d.res" % OS.get_process_id()
	if not _say(Baked.save(data, path) == OK, "wrote the original trees"):
		return
	var kept = Baked.load_file(path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	if not _say(kept != null, "read the kept file"):
		return
	strip.queue_free()
	await get_tree().physics_frame
	_new_strip()
	city._trees_from_file(STRIP, strip, kept)
	await get_tree().physics_frame
	if not _say(_down(key, original, 0, 2) and _down(kept_key, original, 1, 2)
		and tops.is_empty() and city.knock.told.get("heard", 0) == heard, "both stumps back from the kept file, no replay"):
		return
	result = await _pine_drive(0, 10.0)
	_say(result["cross"] > clear["cross"] * 0.9 and falls.size() == 2, "drove through again")
	for lane in [-8, 8]:
		var slow: bool = lane < 0
		result = await _pine_drive(lane, 2.0 if slow else 10.0)
		var index := 2 if slow else 3
		var box: CollisionShape3D = strip.get_node("Trees").get_child(index)
		_say(result["nose"] > -0.6 and result["nose"] < 0.0 and result["speed"] < 0.6 and not box.disabled
			and _standing_slot(index, original) and falls.size() == 2,
			"%s stops the sedan, nose %.2f m from the foot, speed %.2f m/s" % ["4 m at 2 m/s" if slow else "10 m at 10 m/s", -result["nose"], result["speed"]])


func _tree_pose(batch: MultiMeshInstance3D, slot: int) -> Transform3D:
	var mm := batch.multimesh
	if DisplayServer.get_name() == "headless":      # a place set by hand is not read back without a window
		return batch.get_meta("tree_poses", {}).get(slot, Transform3D.IDENTITY)
	return mm.get_instance_transform(slot)


func _standing_slot(slot: int, original: PackedFloat32Array) -> bool:
	var batch: MultiMeshInstance3D = strip.get_node("Trees/Kind0")
	var places: PackedFloat32Array = batch.get_meta("places", PackedFloat32Array())
	var i := slot * 16
	if places.slice(i, i + 16) != original.slice(i, i + 16):
		return false
	var mm := batch.multimesh
	if DisplayServer.get_name() == "headless":
		return not batch.get_meta("tree_poses", {}).has(slot)
	var xf := mm.get_instance_transform(slot)
	var tint := Color(original[i + 12], original[i + 13], original[i + 14], original[i + 15])
	var basis := Basis(Vector3(original[i], original[i + 4], original[i + 8]),
		Vector3(original[i + 1], original[i + 5], original[i + 9]), Vector3(original[i + 2], original[i + 6], original[i + 10]))
	var at := Vector3(original[i + 3], original[i + 7], original[i + 11])
	return xf.is_equal_approx(Transform3D(basis, at)) and mm.get_instance_custom_data(slot).is_equal_approx(tint)


func _down(key: String, original: PackedFloat32Array, slot: int, count: int) -> bool:
	var links: Dictionary = strip.get_meta("tree_links", {})
	if not links.has(key) or not links[key]["box"].disabled or links[key]["slot"] != slot:
		return false
	var batch: MultiMeshInstance3D = links[key]["batch"]
	var xf := _tree_pose(batch, slot)
	var stump := strip.get_node_or_null("Stumps") as MultiMeshInstance3D
	if stump == null or stump.multimesh.instance_count != count or xf.basis != Basis().scaled(Vector3.ZERO):
		return false
	var height_m: float = stump.multimesh.mesh.get_aabb().end.y * links[key]["xf"].basis.y.length()
	if count == 1 and (strip.get_node("Trees").get_child(1).disabled or not _standing_slot(1, original)):
		return false
	return is_equal_approx(height_m, 0.24)


func _pine_drive(lane: int, speed: float) -> Dictionary:
	var at := strip_at + Vector3(lane, 0.6, -2.8)
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(), at), "transient": true})
	await _wait(1.0)
	var health: float = car.health
	var asked: int = city.knock.told["asked"]
	car.sleeping = false
	car.linear_velocity = Vector3.BACK * speed
	car.set("_last_vel", car.linear_velocity)
	var nose := -INF
	var cross := 0.0
	for i in 90:
		if speed == 2.0 and city.knock.told["asked"] == asked and nose < -0.2:
			car.linear_velocity = Vector3(0, car.linear_velocity.y, speed)
		await get_tree().physics_frame
		var past := car.global_position.z - strip_at.z
		nose = maxf(nose, past + car.body_size.z * 0.5)
		if past > 0.0:
			cross = car.linear_velocity.z
			break
	var result := {"nose": nose, "cross": cross, "speed": car.linear_velocity.length(), "hurt": health - float(car.health)}
	car.queue_free()
	await _wait(0.2)
	return result


# The guest builds the same strip locally. Only the host drives and sends the fall.
const WATCH_KEY := "201,0,0,0"
var reports := {}


@rpc("any_peer", "call_remote", "reliable")
func pine_report(step: String, ok: bool) -> void:
	if multiplayer.is_server():
		reports[step] = [multiplayer.get_remote_sender_id(), ok]


func _until_pine(test: Callable, seconds: float, step: String) -> bool:
	var deadline := Time.get_ticks_msec() + int(seconds * 1000)
	while not test.call():
		if Time.get_ticks_msec() >= deadline:
			return _say(false, "timed out waiting for " + step)
		await get_tree().physics_frame
	return true


func _watch_pine() -> void:
	var host := multiplayer.is_server()
	var back := "--knock-rejoin" in OS.get_cmdline_user_args()
	if host:
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
		strip_at = me.global_position + Vector3.UP * 200.0
		Net.share("pine_strip", strip_at)
	elif not await _until_pine(func(): return Net.shared.has("pine_strip"), 200, "strip position"):
		return
	strip_at = Net.shared["pine_strip"]
	_prepare_strip()
	_new_strip()
	city._plant_trees(STRIP, strip, [[Vector3.ZERO, 4.0, 0.4], [Vector3(3, 0, 0), 4.0, 0.9]], scatter)
	var original: PackedFloat32Array = strip.get_node("Trees/Kind0").get_meta("places")
	if host:
		var floor_body := _strip_floor()
		await _host_pine(original)
		floor_body.queue_free()
	else:
		city.restore_trees(STRIP, strip)
		await _guest_pine(original, back)
	strip.queue_free()
	city.cells.erase(STRIP)


func _host_pine(original: PackedFloat32Array) -> void:
	if not await _until_pine(func(): return reports.has("ready"), 200, "guest at the standing pine"):
		return
	if not _say(reports.ready[1], "guest saw the standing pine"):
		return
	var drive := await _pine_drive(0, 10.0)
	_say(drive.cross > 0.0 and _down(WATCH_KEY, original, 0, 1), "sedan crossed and host has one stump")
	if not await _until_pine(func(): return reports.has("fall"), 30, "guest's fall report"):
		return
	_say(reports.fall[1], "guest saw the fall and stump")
	var peer: int = reports.fall[0]
	if not await _until_pine(func(): return not multiplayer.get_peers().has(peer), 30, "guest leaving"):
		return
	var falls: Dictionary = Net.shared["broken_trees"]
	if "--knock-break=tree-join" in OS.get_cmdline_user_args():
		Net.shared["broken_trees"] = {}
	var got := await _until_pine(func(): return reports.has("back"), 200, "returning guest's report")
	Net.shared["broken_trees"] = falls
	if got:
		_say(reports.back[0] != peer and reports.back[1] and _down(WATCH_KEY, original, 0, 1),
			"guest rejoined with one stump and no replay")
		await _until_pine(func(): return not multiplayer.get_peers().has(reports.back[0]), 30, "returning guest leaving")


func _guest_pine(original: PackedFloat32Array, back: bool) -> void:
	var tops: Array = city.knock.tops
	if back:
		await get_tree().physics_frame
		await get_tree().physics_frame
		_say(_down(WATCH_KEY, original, 0, 1) and tops.is_empty() and city.knock.told.get("heard", 0) == 0,
			"rejoined with one stump and no replay")
		pine_report.rpc_id(1, "back", failed == 0)
	else:
		_say(_standing_slot(0, original) and not strip.get_node("Trees").get_child(0).disabled, "pine standing before impact")
		pine_report.rpc_id(1, "ready", failed == 0)
		var tipped := await _until_pine(func(): return tops.size() == 1 and _tree_pose(tops[0], 0).basis.y.z > 0.0,
			30, "top tipping forward")
		if tipped:
			_say(_down(WATCH_KEY, original, 0, 1) and city.knock.told.get("heard", 0) == 1, "top tipped forward, one stump and one snap")
			# The fall and fade run on physics ticks, even when rendering falls behind.
			var life: float = strip.get_meta("tree_links")[WATCH_KEY]["rule"]["life_s"]
			await get_tree().create_timer(life, true, true).timeout
			var stump := _down(WATCH_KEY, original, 0, 1)
			_say(tops.is_empty() and stump, "top gone, stump stayed (tops %d, stump %s)" % [tops.size(), stump])
		pine_report.rpc_id(1, "fall", failed == 0)
	await _wait(0.5)


# Find a real pine with a clear run on the region, then film the same drive as the check.
func _pine_picture() -> void:
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:day_length", 0.0)
	Rules.set_value("base:weather", 0.0)
	main.hud.hide()
	me.hide()
	var entry: Dictionary = {}
	for s: Dictionary in city.country["scatter"]:
		if s.get("seed") == 14:
			entry = s
	var start: Vector2i = city.cell_of(me.global_position)
	var places := []
	for x in range(-15, 16):
		for z in range(-15, 16):
			var k := start + Vector2i(x, z)
			if not city.is_open_country(k):
				continue
			for spot in city.scatter_spots(k, entry):
				if spot[1] <= 4.0:
					places.append(k)
					break
	places.sort_custom(func(a, b): return (a - start).length_squared() < (b - start).length_squared())
	for k: Vector2i in places:
		await _be(city.origin(k), k)
		await _wait(2.0)
		var root: Node3D = city.cell_at(k)["root"]
		if root == null:
			continue
		for key: String in root.get_meta("tree_links", {}):
			var link: Dictionary = root.get_meta("tree_links")[key]
			var at: Vector3 = root.global_transform * link.xf.origin
			var way := _clear_way([key, kind, Transform3D(Basis(), at)])
			if way != Vector3.ZERO:
				await _film_pine(key, at, way)
				return
	_say(false, "no clear run to a young pine")


func _film_pine(key: String, at: Vector3, way: Vector3) -> void:
	var side := Vector3.UP.cross(way)
	me.global_position = _land(at - side * 6.0) + Vector3.UP
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(
		Basis(Vector3.UP, atan2(way.x, way.z)), _land(at - way * 8.0) + Vector3.UP * 0.6), "transient": true})
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 49.0
	cam.current = true
	cam.look_at_from_position(at + side * 7.8 - way * 1.1 + Vector3.UP * 2.2, at - way * 1.2 + Vector3.UP * 1.75)
	await _wait(2.0)
	print("KNOCK TREES film %s at %s, frame %d" % [key, at, Engine.get_process_frames()])
	var hit := -1
	var before := false
	for frame in 300:
		await get_tree().process_frame
		if frame == 45:
			car.sleeping = false
			car.linear_velocity = way * 10.0
			car.set("_last_vel", car.linear_velocity)
		if hit < 0 and city.broken_trees.has(key):
			hit = frame
		var nose: float = (car.global_position - at).dot(way) + car.body_size.z * 0.5
		if hit < 0 and nose > -1.0 and not before:
			before = true
			await _pine_shot("before")
		if hit >= 0 and frame == hit + 10:
			await _pine_shot("during")
		if hit >= 0 and frame == hit + 95:
			await _pine_shot("after")
	_say(hit > 0 and before and city.knock.tops.is_empty(), "filmed the break at frame %d" % hit)


func _pine_shot(shot: String) -> void:
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	_say(image.get_size() == Vector2i(1920, 1080) and image.save_png("res://.test/pictures/" + shot + ".png") == OK,
		"saved " + shot)


func _pine_line() -> void:
	_new_strip()
	var spots := []
	for i in 50:
		spots.append([Vector3(0, 0, (i - 25) * 3.048), 4.0, 0.0])
	var began := Time.get_ticks_usec()
	city._plant_trees(STRIP, strip, spots, scatter)
	print("KNOCK TREES planted 50 in %.3f ms" % ((Time.get_ticks_usec() - began) / 1000.0))
	if not _say(strip.has_node("Trees/Kind0") and city.has_method("tree_rules")
		and city.tree_rules().has(city.model_path(PINE, Mods.dir_of("base"))), "pine model and break rule"):
		return
	var clear_off := await _line_drive(spots, 4.0, true)
	var clear_on := await _line_drive(spots, 4.0, false)
	var hit := await _line_drive(spots, 0.0, false)
	var bodies := strip.find_children("*", "PhysicsBody3D", true, false).size()
	var limit: int = city.tree_rules()[city.model_path(PINE, Mods.dir_of("base"))]["max_falling"]
	await _wait(3.0)
	var left: int = city.knock.tops.size()
	var stump := strip.get_node_or_null("Stumps") as MultiMeshInstance3D
	var stumps := stump.multimesh.instance_count if stump != null else 0
	var back := await _line_drive(spots, 0.0, false, true)
	strip.queue_free()
	await get_tree().physics_frame
	var unloaded := not is_instance_valid(strip)
	city.cells[STRIP]["root"] = null
	var bytes := 0
	var falls: Dictionary = Net.shared.get("broken_trees", {})
	for key: String in falls:
		bytes += var_to_bytes([key, falls[key]]).size()
	print(("KNOCK TREES line hits=%d entry=%.2f exit=%.2f stops=%d tops=%d limit=%d bodies=%d draws=%d " +
		"physics_ms=%.3f frame_gap_ms=%.3f clear_off_ms=%.3f clear_on_ms=%.3f swap_ms=%.3f " +
		"stumps=%d tops_left=%d return_ms=%.3f unloaded=%s payload_bytes=%d hit_speeds=%s") %
		[hit.hits, hit.entry, hit.exit, hit.stops, hit.peak, limit, bodies, hit.draws, hit.worst, hit.gap,
		clear_off.worst, clear_on.worst, city.knock.told["swap_ms_most"], stumps, left, back.worst, unloaded, bytes, hit.speeds])
	_say(clear_off.exit > 0.0 and clear_on.exit > 0.0 and clear_off.hits == 0 and clear_on.hits == 0,
		"both clear runs finished with no hits")
	_say(hit.hits == 50 and hit.stops == 0 and hit.exit > 0.0 and hit.peak > 0 and hit.peak <= limit and bodies == 1
		and hit.draws <= limit + 2 and stumps == hit.hits and left == 0 and back.exit > 0.0 and back.hits == 0
		and unloaded, "a row of 50 pines at full throttle: %d down, no stop, clear return and unload" % hit.hits)


func _line_drive(spots: Array, lane: float, off: bool, reverse := false) -> Dictionary:
	var flag := Knock.broke
	if off:
		Knock.broke = "rule"
	var way := Vector3.FORWARD if reverse else Vector3.BACK
	var first: Vector3 = spots.back()[0] if reverse else spots[0][0]
	var last: Vector3 = spots[0][0] if reverse else spots.back()[0]
	var start := strip_at + first + Vector3(lane, 0.6, 0) - way * 12.0
	var turn := Basis(Vector3.UP, PI if reverse else 0.0)
	var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(turn, start), "transient": true})
	await _wait(1.0)
	car.set("autopilot", true)
	car.set("in_throttle", 1.0)
	car.sleeping = false
	car.linear_velocity = way * 25.0
	var peak := 0
	var draws := 0
	var standing: int = strip.get_node("Trees").find_children("*", "MultiMeshInstance3D", false, false).size()
	var worst := 0.0
	var entry := 0.0
	var exit := 0.0
	var hits := 0
	var stops := 0
	var speeds := []
	var before: int = Net.shared.get("broken_trees", {}).size()
	var frame := Engine.get_process_frames()
	var stamp := Time.get_ticks_usec()
	var gap := 0.0
	for i in 900:
		await get_tree().physics_frame
		# Writing the velocity each frame also overwrites the wheels' impulses.
		var aim := way * 12.0 + Vector3.RIGHT * (start.x - car.global_position.x)
		var angle := wrapf(atan2(aim.x, aim.z) - car.global_rotation.y, -PI, PI)
		car.set("in_steer", clampf(angle * 1.6, -1.0, 1.0))
		if Engine.get_process_frames() != frame:
			var now := Time.get_ticks_usec()
			gap = maxf(gap, (now - stamp) / 1000.0)
			stamp = now
			frame = Engine.get_process_frames()
		var live: int = city.knock.tops.size()
		peak = maxi(peak, live)
		var drawn := 0
		for child in strip.get_children():
			if child is MultiMeshInstance3D and child.visible:
				drawn += 1
		draws = maxi(draws, drawn + standing)
		worst = maxf(worst, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
		var count: int = Net.shared.get("broken_trees", {}).size() - before
		var speed := car.linear_velocity.dot(way)
		if i % 120 == 0 or speed < 0.6:
			print("KNOCK TREES step %d lane %.1f along %.2f speed %.2f pedal %s force %s brake %s wheels %d y %.2f pitch %.2f health %s" %
				[i, lane, (car.global_position - start).dot(way), speed, car.in_throttle, car.engine_force, car.brake,
				(car._rear + car._steered).filter(func(w): return w.is_in_contact()).size(),
				car.global_position.y - strip_at.y, car.global_rotation.x, car.health])
		if count > hits:
			if hits == 0:
				entry = speed
			speeds.append(snappedf(speed, 0.01))
			hits = count
		if (car.global_position - strip_at - last).dot(way) > 0.0:
			exit = speed
			break
		if speed < 0.6:
			print("KNOCK TREES stopped after %d hits, next tree %d, speed %.3f m/s, offset %.2f m" %
				[hits, hits + 1, speed, car.global_position.x - start.x])
			stops += 1
			break
	car.queue_free()
	Knock.broke = flag
	await _wait(0.2)
	return {"hits": hits, "entry": entry, "exit": exit, "stops": stops, "peak": peak, "draws": draws,
		"worst": worst, "gap": gap, "speeds": speeds}
