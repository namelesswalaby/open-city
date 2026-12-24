extends Node
## Check, both halves: a car knocks a street thing loose (core/knock.gd; docs/objects.md section 4; card B02).
##     -- --host --knock [--knock-kind=base:sign] [--knock-alone] [--knock-break=rule|back]
##     -- --host --knock --knock-count      counts only: the anchored things on each square of the map, by kind
##     -- --host --knock --knock-cost       in a window: the frame in which 1, and in which 10, are knocked loose at once, five times each
##     -- --join=127.0.0.1 --knock=guest      (start it when the host has said K4 to see what a late joiner sees; its K6 line says which it was)
##     -- --host --knock --knock-survey    a measure: how often a car is not told of what it runs into, at 2 to 30 m/s; people and fences too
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
##   K14 twelve times a car comes to stand against one with its belly on the ground, and each time it is told of it;
##   K16 (a run of its own, --knock-survey=worst) no kind of vehicle fills its list of touches, let fall 1.5 m at 9 m/s;
##   K13 with its model missing nothing is made: it stands, stops the car, and one error line names it;
##   K9 a guest at the wheel knocks one down and drives on;
##   K15 a car put in and taken away again in the same frame leaves no error line (the engine's "Lambda capture ... was freed").
## Made faults: --knock-break=rule (everything stops the car, as until 2026-12-23), --knock-break=back (it stands again when its square is built again),
## --knock-break=box (the loose one is a stand-in box, as from 0.1.963 until this was found: K12), --knock-break=made (one is made for the kind with no model: K13),
## --knock-break=deaf (it is told of 16 touches and no more, as from 0.1.963: K14);
## on the guest --knock-break=guest (its own car waits for the host's word against the post: K9).
## Ends with KNOCK: PASS or FAIL (the guest: KNOCK guest: PASS or FAIL).

const Knock := preload("res://core/knock.gd")
const Kinds := preload("res://core/kinds.gd")
const Vehicle := preload("res://core/vehicle.gd")

const AWAY := Vector3(2500, 0, 0)      # far enough for a square to be put away
var main: Node
var city: Node
var me: Node3D
var failed := 0
var ear := Ear.new()                   # counts the engine's error lines about a function left holding something that is gone
var kind := "base:sign"
var with := "base:sedan"              # what is driven at it (--knock-car=)
var who := "KNOCK"


class Ear extends Logger:
	var heard: Array = []

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _script_backtrace: Array) -> void:
		if (code + " " + rationale).contains("Lambda capture"):
			heard.append((code + " " + rationale).strip_edges().substr(0, 90))


func run(m: Node) -> void:
	main = m
	city = m.city
	OS.add_logger(ear)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--knock-kind="):
			kind = a.get_slice("=", 1)
		if a.begins_with("--knock-car="):
			with = a.get_slice("=", 1)
		if a.begins_with("--touches="):                        # (every vehicle put in from here on is told of so many, whatever its file says)
			_told_of(int(a.get_slice("=", 1)))
	if OS.get_cmdline_user_args().has("--knock-break=deaf"):
		_told_of(16)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	if OS.get_cmdline_user_args().has("--knock=guest"):
		who = "KNOCK guest"
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	await _wait(1.0)
	var rec: Dictionary = Kinds.of("street/" + kind)
	var twin_def: Dictionary = Mods.defs.get(kind + Knock.LOOSE, {})
	_say(Knock.kinds().has(kind) and float(rec.get("loose_at", 0.0)) > 0.5 and is_equal_approx(float(twin_def.get("mass", -1.0)), float(rec["mass"])),
		"K0 %s: on the list, %.0f kg, comes loose at %.2f m/s, its loose twin %s kg" % [kind, rec.get("mass", 0.0), rec.get("loose_at", 0.0), twin_def.get("mass", "none:")])
	await _there_and_gone()
	if OS.get_cmdline_user_args().has("--knock-count"):
		await _count()
		return
	if OS.get_cmdline_user_args().has("--knock-survey=table"):
		await _table()
		return
	if OS.get_cmdline_user_args().has("--knock-survey=worst"):
		await _worst()
		return
	if OS.get_cmdline_user_args().has("--knock-survey=ground"):
		await _ground_touches()
		return
	if OS.get_cmdline_user_args().has("--knock-survey=cost"):
		await _touch_cost()
		return
	if OS.get_cmdline_user_args().has("--knock-survey=wall"):
		await _walls()
		return
	if OS.get_cmdline_user_args().has("--knock-survey") or OS.get_cmdline_user_args().has("--knock-survey=fence"):
		await _survey(OS.get_cmdline_user_args().has("--knock-survey=fence"))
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
	_say(a["touched"] and not a["through"] and a["asked"] and a["speed"] < 0.6 and _stands(slow) and not city.broken_things.has(slow[0]),
		"K2 at 2.0 m/s: touched it %s, went past %s, its nose %.2f m past the post, its speed after %.2f m/s, the thing stands %s" % [a["asked"], a["through"], a["past"], a["speed"], _stands(slow)])
	print("KNOCK note: K2 %d touches at once at the most" % a["touches"])
	print("KNOCK note: K2 step by step: %s" % [a["log"]])
	var side: Vector3 = Vector3.UP.cross(fast[4]) * 6.0
	var folk: Array = []
	for s: float in [1.0, -1.0]:
		var stand: Vector3 = _land(fast[2].origin + side * s) + Vector3.UP
		folk.append(main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, randf() * TAU), stand), "path": [stand], "transient": true, "armed": false}))
	await _wait(1.0)
	var b := await _drive(fast, 10.0, 4.0)
	var twins := _twins()
	var lies := INF
	for t in twins:
		if str(t.get_meta("data", {}).get("knocked", "")) == fast[0]:
			lies = Vector2(t.global_position.x - fast[2].origin.x, t.global_position.z - fast[2].origin.z).length()
	var ones: Array = twins.filter(func(e): return str(e.get_meta("data", {}).get("knocked", "")) == fast[0])
	_say(b["through"] and b["kept"] > 0.9 and b["hurt"] < 1.0 and not _stands(fast) and city.broken_things.has(fast[0]) and ones.size() == 1 and lies < 40.0,
		"K3 at 10 m/s: went past %s with %.0f%% of its speed, hurt %.1f; its box stands %s, everyone told %s, %d loose one(s), %.1f m from where it stood" % [b["through"], b["kept"] * 100.0, b["hurt"], _stands(fast), city.broken_things.has(fast[0]), ones.size(), lies])
	if not ones.is_empty():
		_own_shape(ones[0], kind, ", knocked down by that car,")
	print("KNOCK note: K3 step by step: %s" % [b["log"]])
	print("KNOCK note: everything knocked down so far: %s" % [city.knock.told.get("log", [])])
	_say(b["after"] > 4.0, "K3 and it rolls on: %.1f m/s one second after the touch (nobody at its wheel), %.1f m past" % [b["after"], b["past"]])
	var lying: Array = _twins().filter(func(e): return str(e.get_meta("data", {}).get("knocked", "")) == fast[0])
	if not lying.is_empty():
		await _wait(1.5)
		var it: Node3D = lying[0]
		var c := await _drive([fast[0], kind, Transform3D(Basis(), it.global_position), fast[3], fast[4]], 10.0, 4.0)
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
	await _no_model(runs[2])
	await _told_each_time(slow)
	await _many(10, runs[2][0])                    # (not that one: the guest drives at it later, and it must still stand)
	await _be(fast[2].origin + Vector3(3, 0, 0), fast[3])
	await _one_of_each(fast[2].origin)             # (last: put out before those drives they were tidied away, and the guest found none)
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


## How many touches the kind that is driven here has of its own (0: the rule's number).
func _own_list() -> int:
	return int(Mods.defs.get(with, {}).get("touches", 0))


## Every vehicle put in from here on is told of `n` touches, whatever its file says: written into the data as read.
func _told_of(n: int) -> void:
	Mods.rules["base:vehicle_damage"]["touches"] = n
	for id in Mods.defs:
		(Mods.defs[id] as Dictionary).erase("touches")


## K14: every time a car comes to stand against the post it is told of it, though its belly on the ground touches in many places.
func _told_each_time(one: Array) -> void:
	await _up_again(one)
	await _be(one[2].origin - one[4] * 9.2, one[3])
	var deaf: Array = []
	var full := 0
	for i in 12:
		var a := await _drive(one, 2.0, 0.6, true)
		full = maxi(full, int(a["touches"]))
		if not a["asked"] or not _stands(one):
			deaf.append(a["at_it"][-1] if not a["at_it"].is_empty() else "never reached it")
	_say(deaf.is_empty() and full >= 16 and full < Vehicle.touches(_own_list()), "K14 12 times against the same one at 2 m/s: %d times not told of it %s; %d touches at the most, of %d a car is told of" % [deaf.size(), deaf, full, Vehicle.touches(_own_list())])


## K11: ten of the kind, each at a steady 9 m/s from wherever a car can come (over a kerb too): none stops it.
func _many(most: int, not_this := "") -> void:
	var runs := (await _runs(most + 1)).filter(func(one): return one[0] != not_this).slice(0, most)
	var stopped: Array = []
	var fullest := 0
	for one in runs:
		await _be(one[2].origin - one[4] * 9.2, one[3])
		var a := await _drive(one, 9.0, 2.0, true)
		fullest = maxi(fullest, int(a["touches"]))
		if _stands(one) or not a["through"]:
			stopped.append("%s: %s" % [one[0], a["log"]])
	_say(runs.size() >= mini(most, 6) and stopped.is_empty() and fullest < Vehicle.touches(_own_list()), "K11 %d of them at a steady 9 m/s: %d stopped the car; %d touches at once at the most, of %d a car is told of %s" % [runs.size(), stopped.size(), fullest, Vehicle.touches(_own_list()), stopped])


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
	var def: Dictionary = Mods.defs[with]
	var long := float(def.get("body", [2, 1, 4.2])[2])
	var door: float = float(def["entrances"][int(def["drive_doors"][0])][2]) if def.has("drive_doors") else 0.0
	var start := _land(at - way * (6.6 if long < 6.0 else long * 0.5 + 8.0)) + Vector3.UP * 0.6      # (a bus needs the room to get its speed)
	# Asked again every 6 s: a request made before the host knows this guest has moved here is refused (100 m, core/main.gd guest_may), in silence.
	var car: Node3D = null
	var waited := 0.0
	var asks := 0
	while car == null and waited < 30.0:
		if waited >= asks * 6.0:
			asks += 1
			main.rpc_id(1, "request_spawn", with, Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), start))
		await _wait(0.5)
		waited += 0.5
		car = main.find_entity(with, start, 4.0)
	await _wait(1.5)
	if not _say(is_instance_valid(car), "K9 a car for the guest, after %.1f s, asked for %d time(s)" % [waited, asks]):
		print("KNOCK guest note: cars here: %s, wanted at %s" % [main.entities.get_children().filter(func(e): return e.get("def_id") == with).map(func(e): return e.global_position), start])
		return
	me.global_position = car.global_position + Vector3.UP.cross(way) * (2.2 if long < 6.0 else 2.6) + way * door + Vector3.UP * 0.4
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
	var let: int = city.knock.told.get("let", 0)
	_say(not city.broken_things.has(to["key"]), "K9 the sign the guest drives at still stands before it sets off")
	while t < (6.0 if long < 6.0 else 12.0) and past < 4.0:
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
	_say(me.vehicle == car and gone_at > 0.0 and past >= 4.0 and least > before * 0.8 and int(city.knock.told.get("let", 0)) > let, "K9 the guest at the wheel of %s, told of %d touches: at %.1f m/s, its own machine told of the sign %d time(s), the sign gone here %.2f s after the touch, the least speed felt %.1f m/s, %.1f m past it" % [with, car.max_contacts_reported, before, int(city.knock.told.get("let", 0)) - let, gone_at - met_at, least, past])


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
			var d := await _drive(one, 10.0, 4.0)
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


## One row for one length of the list (--touches=N): of 20 tries each at the grounded sign, how many were not told of the sign
## at 2 m/s, stopped by it at 4, stopped by a wooden fence at 10, unhurt by a wall at 5; and the most touches counted.
func _table() -> void:
	var found := await _runs(1)
	if found.is_empty():
		print("KNOCK: FAIL (no sign near here has room for %s)" % with)
		get_tree().quit(1)
		return
	var one: Array = found[0]
	print("KNOCK note: at the sign %s" % one[0])
	await _be(one[2].origin - one[4] * 9.2, one[3])
	var row: Array = []
	var full := 0
	for what: Array in [["sign, 2 m/s, not told of it", 2.0], ["sign, 4 m/s, stopped by it", 4.0], ["fence, 10 m/s, stopped by it", 10.0], ["wall, 5 m/s, no harm", 5.0]]:
		if with != "base:sedan" and what[1] >= 5.0:
			continue
		var missed := 0
		var most := 0
		var came_full := 0
		var came := 0
		if what[1] == 10.0:
			city.break_thing(one[0], 0, kind, one[2].origin)
			await _wait(0.5)
		for i in 20:
			var f: StaticBody3D = null
			if what[1] >= 5.0:
				f = _fence_at(one)
				if what[1] == 5.0:
					f.set_script(null)
			var a := await _drive(one, what[1], 0.6 if what[1] == 2.0 else 1.5 + 0.1 * i, true, -0.15 if what[1] == 5.0 else 1.0)      # (the wall: held at its speed to 15 cm off it, then let go: held through it, no blow is left to measure)
			if a["at_it"].is_empty():                 # (it never got there: nothing learned)
				print("KNOCK note: try %d never reached it, not counted: %s" % [i, a["log"]])
				continue
			came += 1
			most = maxi(most, int(a["touches"]))
			if not a["at_it"].is_empty() and int(a["at_it"][0][0]) >= Vehicle.touches(_own_list()):
				came_full += 1
			match what[1]:
				2.0:
					missed += 0 if a["asked"] else 1
					if not a["asked"]:
						print("KNOCK note: try %d not told of it: its nose came to %+.2f m of it, whose touches there: %s; step by step: %s" % [i, a["past"], a["at_it"][-1] if not a["at_it"].is_empty() else "it never reached it", a["log"]])
				4.0:
					missed += 1 if _stands(one) or a["past"] < 1.0 else 0
					await _up_again(one)
				10.0: missed += 1 if f.health > 0.0 else 0
				5.0: missed += 1 if a["hurt"] < 0.05 else 0
			if f != null:
				f.free()
		full = maxi(full, most)
		row.append("%s: %d of %d (most touches %d; the list full as it came to it in %d)" % [what[0], missed, came, most, came_full])
		print("KNOCK table: a list of %d; %s" % [Vehicle.touches(_own_list()), row[-1]])
	print("KNOCK table: a list of %d, %s: %s" % [Vehicle.touches(_own_list()), with, "; ".join(row)])
	print("KNOCK: PASS (a measure: nothing judged)")
	get_tree().quit()


## No kind of vehicle ever fills its own list: each let fall 1.5 m at six places while going 9 m/s, a harder landing than
## driving gives. (--touches=16 must FAIL; with --touches=512 it says the most each kind can have, which is what its number is chosen by.)
func _worst() -> void:
	var one: Array = (await _runs(1))[0]
	await _be(one[2].origin - one[4] * 9.2, one[3])
	var side: Vector3 = Vector3.UP.cross(one[4])
	var rows: Array = []
	for id: String in Mods.defs:
		if str(Mods.defs[id].get("kind", "")) != "vehicle":
			continue
		var most := 0
		for m: float in [-12.0, -8.0, -4.0, 0.0, 6.0, 10.0]:
			var car: Node = main.spawn_entity({"id": id, "xform": Transform3D(Basis(Vector3.UP, atan2(one[4].x, one[4].z)), _land(one[2].origin - one[4] * 6.0 + side * m) + Vector3.UP * 1.5), "transient": true})
			if not car is RigidBody3D:
				continue
			car.linear_velocity = one[4] * 9.0
			for i in 90:
				await get_tree().physics_frame
				var st := PhysicsServer3D.body_get_direct_state(car.get_rid())
				most = maxi(most, st.get_contact_count() if st != null else 0)
			car.queue_free()
			await _wait(0.2)
		rows.append([most, id, Vehicle.touches(int(Mods.defs[id].get("touches", 0)))])
	rows.sort_custom(func(a, b): return a[0] > b[0])
	var full := rows.filter(func(x): return x[0] >= x[2])
	_say(rows.size() >= 20 and full.is_empty(), "K16 %d kinds of vehicle dropped: %d fill their list %s; the most touches at once, of how many each is told of: %s" % [rows.size(), full.size(), full.map(func(x): return x[1]), ", ".join(rows.map(func(x): return "%s %d of %d" % [x[1], x[0], x[2]]))])
	_end()


## Whose are the ground's touches (run it with --touches=128): the car pressed against the sign it is not told of, then let
## fall 1.2 m there and in the middle of the road beside it: by the car's shape and the ground's, and how many of the ground's triangles lie under it.
func _ground_touches() -> void:
	var runs := await _runs(1)
	var one: Array = runs[0]
	await _be(one[2].origin - one[4] * 9.2, one[3])
	for i in 6:
		var a := await _drive(one, 2.0, 0.6, true)
		print("KNOCK ground: against the sign, try %d: %d touches at the most; at the end %s" % [i + 1, a["touches"], a["at_it"][-1] if not a["at_it"].is_empty() else "-"])
	var side: Vector3 = Vector3.UP.cross(one[4])
	var spots := {"at the sign": one[2].origin - one[4] * 1.6}
	for m: float in [-9.0, -6.0, -4.0, 4.0, 6.0, 9.0]:
		spots["%.0f m to the side of it" % m] = one[2].origin - one[4] * 1.6 + side * m
	for name: String in spots:
		var at := _land(spots[name])
		var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, atan2(one[4].x, one[4].z)), at + Vector3.UP * 1.2), "transient": true})
		var most := 0
		var by := {}
		var spread: Array = []
		for i in 120:
			await get_tree().physics_frame
			var st := PhysicsServer3D.body_get_direct_state(car.get_rid())
			if st.get_contact_count() > most:
				most = st.get_contact_count()
				by = {}
				spread = []
				for c in most:
					var o = st.get_contact_collider_object(c)
					var w := "car shape %d on %s shape %d" % [st.get_contact_local_shape(c), String(o.name) if o != null else "?", st.get_contact_collider_shape(c)]
					by[w] = int(by.get(w, 0)) + 1
					var p: Vector3 = car.global_transform.affine_inverse() * st.get_contact_collider_position(c)
					spread.append("%.1f,%.1f" % [p.x, p.z])
		var under := 0
		var kinds_of := {}
		var ground: Node = city.cells[one[3]]["root"].get_node_or_null("Ground")
		if ground != null:
			for cs in ground.get_children():
				if cs is CollisionShape3D:
					var n := String(cs.shape.get_class())
					kinds_of[n] = int(kinds_of.get(n, 0)) + 1
					if cs.shape is ConcavePolygonShape3D:
						var f: PackedVector3Array = cs.shape.get_faces()
						for t in range(0, f.size(), 3):
							var box := AABB(cs.global_transform * f[t], Vector3.ZERO).expand(cs.global_transform * f[t + 1]).expand(cs.global_transform * f[t + 2])
							if box.position.x < at.x + 2.1 and box.end.x > at.x - 2.1 and box.position.z < at.z + 2.1 and box.end.z > at.z - 2.1 and absf(box.get_center().y - at.y) < 1.0:
								under += 1
		print("KNOCK ground: let fall %s: %d touches at the most: %s; %d ground triangles within 2.1 m of its middle; the ground's shapes: %s; at %s" % [name, most, by, under, kinds_of, spread])
		car.queue_free()
		await _wait(0.3)
	print("KNOCK: PASS (a measure: nothing judged)")
	get_tree().quit()



## What a longer list costs the step, in one run so that nothing else differs: 40 cars, the list's length changed on them
## all every 2 s of the game, in turn and then backwards (TURNS), so that the machine's own changes fall on every length
## alike; 16 is there twice: what one 16 differs from the other is what no difference looks like. Three rounds. Two
## scenes: on the road, to and fro at 7 m/s; and a heap, four buses in the middle and 36 cars pushed in on them all the
## time, where the lists fill. Run it with --fixed-fps 60, so that no step waits.
const TURNS := [0, 1, 2, 3, 3, 2, 1, 0]
const LENGTHS := [16, 128, 48, 16]

func _touch_cost() -> void:
	var one: Array = (await _runs(1))[0]
	await _be(one[2].origin - one[4] * 9.2, one[3])
	Rules.set_value("base:vehicle_damage", false)                    # (nothing comes off: loose doors would cost, not lists)
	me.set_physics_process(false)                                    # (they hang over it all, touched by nothing: on the ground they were run down)
	me.collision_layer = 0
	me.collision_mask = 0
	me.global_position = one[2].origin + Vector3.UP * 30.0
	var side: Vector3 = Vector3.UP.cross(one[4])
	var facing := Basis(Vector3.UP, atan2(one[4].x, one[4].z))
	var road: Array = []
	for i in 40:
		road.append(["base:sedan", Transform3D(facing, _land(one[2].origin + one[4] * (float(i % 8) * 7.0 - 24.0) + side * (float(i / 8) * 3.0 + 1.0)) + Vector3.UP * 0.6)])
	await _cost_of("road", road, func(car, i): return one[4] * (7.0 if (i / 60) % 2 == 0 else -7.0) if i % 60 == 0 else null)
	var mid := Vector3.INF
	for near: Vector3 in [one[2].origin, Vector3(100, 0, -343), Vector3(-6000, 0, 8471), Vector3(-7084, 0, 8390)]:
		if mid == Vector3.INF:
			await _be(near, city.cell_of(near))
			await _wait(4.0)
			mid = _open_place(40.0)
	if mid == Vector3.INF:
		print("KNOCK: FAIL (no open place 40 m across for the heap)")
		get_tree().quit(1)
		return
	print("KNOCK note: the heap is at %s" % mid)
	me.global_position = mid + Vector3.UP * 30.0
	var heap: Array = []
	for i in 4:
		heap.append(["base:bus", Transform3D(Basis(), _land(mid + Vector3(i * 3.0 - 4.5, 0, 0)) + Vector3.UP * 0.6)])
	for i in 36:
		var turn := TAU * (i % 12) / 12.0 + 0.26 * int(i / 12)
		var out := Vector3(sin(turn), 0, cos(turn))
		heap.append(["base:sedan", Transform3D(Basis(Vector3.UP, atan2(-out.x, -out.z)), _land(mid + out * (9.5 + 4.2 * int(i / 12))) + Vector3.UP * 0.6)])
	await _cost_of("heap", heap, func(car, i): return (mid - car.global_position).normalized() * Vector3(3, 0, 3) if i % 10 == 0 else null)
	print("KNOCK: PASS (a measure: nothing judged)")
	get_tree().quit()


## The nearest level, empty square of ground so many metres across, or INF.
func _open_place(across: float) -> Vector3:
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var from: Vector3 = me.global_position
	var best := Vector3.INF
	for x in range(-150, 151, 10):
		for z in range(-150, 151, 10):
			var at := _land(from + Vector3(x, 0, z))
			if best != Vector3.INF and at.distance_to(from) > best.distance_to(from):
				continue
			var level := true
			for c in [Vector3(-0.5, 0, -0.5), Vector3(-0.5, 0, 0.5), Vector3(0.5, 0, -0.5), Vector3(0.5, 0, 0.5)]:
				level = level and absf(_land(at + c * across).y - at.y) < 1.2
			if not level:
				continue
			var box := BoxShape3D.new()
			box.size = Vector3(across, 1.6, across)
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.exclude = [me.get_rid()]
			q.transform = Transform3D(Basis(), at + Vector3.UP * 2.1)
			var floor_ray := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.0, at - Vector3.UP * 1.0)
			if space.intersect_shape(q, 1).is_empty() and not space.intersect_ray(floor_ray).is_empty():
				best = at
	return best


func _cost_of(scene: String, places: Array, push: Callable) -> void:
	var cars: Array = []
	for p in places:
		cars.append(main.spawn_entity({"id": p[0], "xform": p[1], "transient": true}))
	await _wait(3.0)
	for r in 3:
		var times := [[], [], [], []]
		var full := [0, 0, 0, 0]
		var most := [0, 0, 0, 0]
		for c in cars.size():
			var car: RigidBody3D = cars[c]
			car.health = 1000000.0
			car.global_transform = places[c][1]
			car.linear_velocity = Vector3.ZERO
			car.angular_velocity = Vector3.ZERO
		for i in 120 * TURNS.size() * 4 + 120:
			var turn: int = TURNS[maxi(i / 120 - 1, 0) % TURNS.size()]
			for car in cars:
				if i % 120 == 0:
					car.max_contacts_reported = LENGTHS[turn]
				var v = push.call(car, i)
				if v != null:
					car.linear_velocity = Vector3(v.x, car.linear_velocity.y, v.z)
			var from := Time.get_ticks_usec()
			await get_tree().physics_frame
			if i >= 120 and i % 120 >= 5:                       # (the first 2 s: they settle)
				times[turn].append((Time.get_ticks_usec() - from) / 1000.0)
			if i >= 120 and i % 30 == 29:
				var now_full := 0
				for car in cars:
					var on: int = PhysicsServer3D.body_get_direct_state(car.get_rid()).get_contact_count()
					most[turn] = maxi(most[turn], on)
					now_full += 1 if on >= LENGTHS[turn] else 0
				full[turn] = maxi(full[turn], now_full)
		var row: Array = []
		for n in 4:
			times[n].sort()
			row.append("%d%s: %.3f ms, one in a hundred over %.3f (%d steps; full at once at the most %d of %d, most touches %d)" % [LENGTHS[n], " again" if n == 3 else "", times[n][times[n].size() / 2], times[n][int(times[n].size() * 0.99)], times[n].size(), full[n], cars.size(), most[n]])
		print("KNOCK cost: %s, round %d: %s" % [scene, r + 1, "; ".join(row)])
	print("KNOCK note: %s: %d of %d still there; the first is at %s" % [scene, cars.filter(func(c): return is_instance_valid(c)).size(), cars.size(), cars[0].global_position])
	for car in cars:
		if is_instance_valid(car):
			car.queue_free()
	await _wait(1.0)


## Is a crash's harm missed where the ground fills the list? A wall at the sign K2 drives at, and at one on level ground.
func _walls() -> void:
	var runs := await _runs(8)
	var spots: Array = [runs[0]]
	var least := INF
	for one in runs.slice(1):                     # (the one where the belly touches least)
		await _be(one[2].origin - one[4] * 9.2, one[3])
		var a := await _drive(one, 2.0, 0.6, true)
		if int(a["touches"]) < least:
			least = int(a["touches"])
			if spots.size() > 1:
				spots.pop_back()
			spots.append(one)
	for n in 2:
		var one: Array = spots[n]
		await _be(one[2].origin - one[4] * 9.2, one[3])
		city.break_thing(one[0], 0, kind, one[2].origin)
		await _wait(0.5)
		for speed: float in ([5.0, 7.0] if OS.get_cmdline_user_args().has("--knock-slow") else [10.0, 15.0, 25.0]):
			var harms: Array = []
			var none := 0
			var full := 0
			var deafs := 0
			for i in 10:
				var w := _fence_at(one)
				w.set_script(null)
				w.name = "WallTry"
				var a := await _drive(one, speed, 1.5 + 0.2 * i if speed >= 10.0 else 0.4 + 0.05 * i)
				full = maxi(full, int(a["touches"]))
				harms.append(snappedf(a["hurt"], 0.01))
				none += 1 if a["hurt"] < 0.05 and a["past"] < 1.0 else 0
				deafs += 1 if not a["at_it"].any(func(s): return s[1].has("WallTry")) else 0
				w.free()
				await _wait(0.2)
			print("KNOCK survey: a wall %s at %.0f m/s: %d of 10 with no harm at all, %d never told of the wall; harm %s; %d touches at the most" % ["where the ground fills the list" if n == 0 else "on level ground", speed, none, deafs, harms, full])
	print("KNOCK: PASS (a measure: nothing judged)")
	get_tree().quit()


## How often a car is not told of the post it runs into: 20 tries at 2 m/s against one that stands, ten signs at each of
## 5, 10, 20 and 30 m/s; then the other readers of a car's touches in the same run: people run down, a wooden fence, a wall (=fence: only these last two).
func _survey(fence_only := false) -> void:
	var runs := await _runs(2 if fence_only else 41)
	print("KNOCK survey: %d of them with a clear run; a car is told of %s touches at the most" % [runs.size(), str(Vehicle.touches(_own_list()))])
	var slow: Array = runs.pop_front()             # (the one K2 drives at: the ground rises to the belly just before it)
	await _be(slow[2].origin - slow[4] * 9.2, slow[3])
	var deaf := 0
	var full := 0
	for i in (0 if fence_only else 20):
		var a := await _drive(slow, 2.0, 0.6, true)
		var end: Array = a["at_it"][-1] if not a["at_it"].is_empty() else [0, {}]
		full = maxi(full, int(a["touches"]))
		if not a["asked"]:
			deaf += 1
			print("KNOCK survey: at 2 m/s, try %d: not told of it; standing against it, %d touches, whose: %s" % [i + 1, end[0], end[1]])
		elif i < 3:
			print("KNOCK survey: at 2 m/s, try %d: told of it; standing against it, %d touches, whose: %s" % [i + 1, end[0], end[1]])
	if not fence_only:
		print("KNOCK survey: at 2 m/s %d of 20 not told of it; %d touches at the most" % [deaf, full])
	# The same one, put up again after each try: the car comes at it with its belly on the ground.
	for speed: float in ([] if fence_only else [4.0, 5.0, 10.0, 20.0, 30.0]):
		var dead := 0
		var unheard := 0
		full = 0
		for i in 10:
			var a := await _drive(slow, speed, 2.0 + 0.2 * i, true)
			full = maxi(full, int(a["touches"]))
			if not a["asked"]:
				unheard += 1
			if _stands(slow) or a["past"] < 1.0:
				dead += 1
				print("KNOCK survey: at %.0f m/s, try %d at the same one, stopped the car: told of it %s, hurt %.1f; its touches there: %s; %s" % [speed, i + 1, a["asked"], a["hurt"], a["at_it"].slice(0, 5), a["log"]])
			await _up_again(slow)
		print("KNOCK survey: at %.0f m/s at the same one %d of 10 stopped the car, %d not told of it; %d touches at the most" % [speed, dead, unheard, full])
	for speed: float in ([] if fence_only else [5.0, 10.0, 20.0, 30.0]):
		var tries := 0
		var dead := 0
		full = 0
		for i in 10:
			if runs.is_empty():
				break
			var one: Array = runs.pop_front()
			if not _stands(one):
				await _be(one[2].origin - one[4] * 9.2, one[3])
			if not _stands(one):
				continue
			await _be(one[2].origin - one[4] * 9.2, one[3])
			var a := await _drive(one, speed, 2.0, true)
			tries += 1
			full = maxi(full, int(a["touches"]))
			if _stands(one) or a["past"] < 1.0:
				dead += 1
				print("KNOCK survey: at %.0f m/s %s stopped the car: told of it %s, hurt %.1f; its touches there: %s; %s" % [speed, one[0], a["asked"], a["hurt"], a["at_it"].slice(0, 6), a["log"]])
		print("KNOCK survey: at %.0f m/s %d of %d stopped the car; %d touches at the most" % [speed, dead, tries, full])
	# People: is somebody on the pavement run down each time?
	var missed := 0
	full = 0
	for i in (0 if fence_only else 10):
		var stand: Vector3 = _land(slow[2].origin - slow[4] * 1.2) + Vector3.UP
		var n: Node3D = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), stand), "path": [stand], "transient": true, "armed": false})
		n.set("_dive_till", INF)
		var a := await _drive([slow[0], kind, Transform3D(Basis(), n.global_position - Vector3.UP), slow[3], slow[4]], 10.0, 4.0)
		full = maxi(full, int(a["touches"]))
		if is_instance_valid(n):
			if float(n.last_run_down) <= 0.0 and not n.dead:
				missed += 1
			n.queue_free()
		await _wait(0.2)
	if not fence_only:
		print("KNOCK survey: people run down at 10 m/s: %d of 10 not hurt; %d touches at the most" % [missed, full])
	# A wooden fence, the one other thing that has to be heard to give way: a length of one put up at the same place.
	if _stands(slow):
		city.break_thing(slow[0], 0, kind, slow[2].origin)
	await _wait(0.5)
	for speed: float in [5.0, 10.0]:
		missed = 0
		full = 0
		for i in 10:
			var f := _fence_at(slow)
			var a := await _drive(slow, speed, 2.0, true)
			full = maxi(full, int(a["touches"]))
			if f.health > 0.0:
				missed += 1
				print("KNOCK survey: a fence stopped the car at %.0f m/s, try %d: %s" % [speed, i + 1, a["at_it"].slice(0, 4)])
			f.free()
		print("KNOCK survey: a wooden fence at %.0f m/s: %d of 10 stopped the car; %d touches at the most" % [speed, missed, full])
	# And a wall there: a crash's harm is measured from the same touches.
	missed = 0
	full = 0
	var harms: Array = []
	for i in 10:
		var f := _fence_at(slow)
		f.set_script(null)
		var a := await _drive(slow, 12.0, 2.0)
		full = maxi(full, int(a["touches"]))
		harms.append(snappedf(a["hurt"], 0.01))
		if a["hurt"] < 0.5 and a["past"] < 1.0:
			missed += 1
		f.free()
	print("KNOCK survey: a wall there at 12 m/s: %d of 10 stopped the car dead with no harm; the harm each time %s; %d touches at the most" % [missed, harms, full])
	print("KNOCK: PASS (a measure: nothing judged)")
	get_tree().quit()


## Puts one that was knocked down up again, and takes its loose one away.
func _up_again(one: Array) -> void:
	for t in _twins():
		if str(t.get_meta("data", {}).get("knocked", "")) == one[0]:
			t.queue_free()
	if not _stands(one):
		city.broken_things.erase(one[0])
		var body: Node = city.cells[one[3]]["root"].get_node("Street")
		for s in Mods.data("street")[kind].get("solid", []):
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = Vector3(s["size"][0], s["size"][1], s["size"][2])
			cs.shape = b
			var pos: Array = s.get("pos", [0, float(s["size"][1]) * 0.5, 0])
			cs.transform = (one[2] as Transform3D).translated(-city.origin(one[3])).orthonormalized() * Transform3D(Basis(), Vector3(pos[0], pos[1], pos[2]))
			body.add_child(cs)
	await _wait(0.2)


## A length of wooden fence put up across the way at one's place, as core/square.gd puts its own up.
func _fence_at(one: Array) -> StaticBody3D:
	var f := StaticBody3D.new()
	f.set_script(preload("res://core/street_piece.gd"))
	f.name = "FenceTry"
	f.key = "0,0,99999"
	f.thing_id = "base:fence"
	f.health = 45.0
	f.city = city
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(2.4, 1.1, 0.1)
	cs.shape = b
	cs.position.y = 0.55
	f.add_child(cs)
	main.add_child(f)
	f.global_transform = Transform3D(Basis(Vector3.UP, atan2(one[4].x, one[4].z)), one[2].origin)
	return f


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
const AFTER := 5.0
var _in_way := {}                 # what stopped a way -> how often

func _clear_way(one: Array) -> Vector3:
	var at: Vector3 = one[2].origin
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var body: Array = Mods.defs[with].get("body", [2, 1, 4.2])
	var long := float(body[2])
	var run := RUN if long < 6.0 else long + 4.0      # (a bus's tail came in inside a wall, and it was thrown 20 m up)
	var tall := 0.9 if long < 6.0 else 2.3
	for i in 24:
		var way := Vector3(sin(TAU * i / 24.0), 0, cos(TAU * i / 24.0))
		var what := ""
		for part in [[-0.6, -run], [0.6, AFTER]]:
			var box := BoxShape3D.new()
			box.size = Vector3(maxf(2.2, float(body[0]) + 0.3), tall, absf(part[1] - part[0]))
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.exclude = [me.get_rid()]
			q.transform = Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), at + way * (part[0] + part[1]) * 0.5 + Vector3.UP * (0.5 + tall * 0.5))
			var met := space.intersect_shape(q, 1)
			if not met.is_empty() and what == "":
				what = String((met[0].collider as Node).name).rstrip("0123456789")
		for d in [-run, -run * 0.5, AFTER]:
			if absf(_land(at + way * d).y - at.y) > 0.35 and what == "":
				what = "the ground"
		if what == "":
			return way
		_in_way[what] = int(_in_way.get(what, 0)) + 1
	return Vector3.ZERO


func _drive(one: Array, speed: float, gap: float, held := false, till := 1.0) -> Dictionary:
	var at: Vector3 = one[2].origin
	var way: Vector3 = one[4]
	var long: float = float(Mods.defs[with].get("body", [2, 1, 4.2])[2])
	me.global_position = _land(at - way * maxf(9.2, long + gap + (3.0 if long < 5.0 else 7.0))) + Vector3.UP * 0.8      # (behind it: looking for the runs left the player on the thing itself, and a slow car was wedged against them, short of it, in one run of three. Before it comes: a bus put down on them killed them, and with them gone its street was put away)
	for i in 3:
		await get_tree().physics_frame                 # (so that they are gone from there before it comes: a bus was thrown 30 m off once)
	var car: RigidBody3D = main.spawn_entity({"id": with, "xform": Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), _land(at - way * (long * 0.5 + gap + 0.06)) + Vector3.UP * 0.6), "transient": true})
	var half: float = car.body_size.z * 0.5
	car.global_position = _land(at - way * (half + gap + 0.06)) + Vector3.UP * 0.6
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
	var most_on := 0
	var at_it: Array = []
	for i in 180:
		if held and city.knock.told["asked"] == asked and past < till:  # (nobody is at the wheel: it would roll to a stop short of it)
			car.linear_velocity = Vector3(way.x * speed, car.linear_velocity.y, way.z * speed)
		await get_tree().physics_frame
		past = maxf(past, (car.global_position - at).dot(way) + half)
		var state := PhysicsServer3D.body_get_direct_state(car.get_rid())
		var now_on: int = state.get_contact_count() if state != null else 0
		most_on = maxi(most_on, now_on)
		if past > -0.12 and past < 0.3 and state != null:      # (its nose is at it: whose touches is it told of?)
			var whose := {}
			for c in now_on:
				var other = state.get_contact_collider_object(c)
				var called: String = String(other.name) if other != null else "?"
				whose[called] = int(whose.get(called, 0)) + 1
			at_it.append([now_on, whose])
		if met < 0 and past > -0.1:
			met = i
		if met >= 0 and i == met + 60:
			after = car.linear_velocity.length()
		if i % 12 == 0 and log.size() < 16:
			var on: Array = car.get_colliding_bodies().map(func(b): return "%s/%s" % [b.get_parent().name, b.name])
			log.append("%d touches, %.2f at %+.2f%s" % [now_on, car.linear_velocity.length(), (car.global_position - at).dot(way) + half, " on %s" % [on] if not on.is_empty() else ""])
		if float(car.health) < health - 0.05 and not log.has("hurt"):
			log.append("hurt")
			log.append("%.1f harm at %+.2f, going %.1f, on %s" % [health - float(car.health), (car.global_position - at).dot(way) + half, car.linear_velocity.length(), car.get_colliding_bodies().map(func(b): return "%s/%s" % [b.get_parent().name, b.name])])
		if city.knock.told["asked"] == asked and not touched:
			before = car.linear_velocity.length()
		elif kept == 0.0:
			kept = car.linear_velocity.length() / maxf(before, 0.01)
		touched = touched or city.knock.told["asked"] > asked or past > -0.12
	var out := {"asked": city.knock.told["asked"] > asked, "touched": touched, "through": past > half * 2.0 + 0.3, "speed": car.linear_velocity.length(), "past": past, "after": after, "touches": most_on, "kept": kept, "hurt": health - float(car.health)}
	out["log"] = log
	out["at_it"] = at_it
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
	var a := await _drive(one, 10.0, 2.0, true)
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
