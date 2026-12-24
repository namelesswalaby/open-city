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
##   K13 with its model missing nothing is made: it stands, stops the car, and one error line names it;
##   K9 a guest at the wheel knocks one down and drives on.
## Made faults: --knock-break=rule (everything stops the car, as until 2026-12-23), --knock-break=back (it stands again when its square is built again),
## --knock-break=box (the loose one is a stand-in box, as from 0.1.963 until this was found: K12), --knock-break=made (one is made for the kind with no model: K13),
## --knock-break=deaf (it is told of 16 touches and no more, as from 0.1.963: K14);
## on the guest --knock-break=guest (its own car waits for the host's word against the post: K9).
## Ends with KNOCK: PASS or FAIL (the guest: KNOCK guest: PASS or FAIL).

const Knock := preload("res://core/knock.gd")
const Kinds := preload("res://core/kinds.gd")

const AWAY := Vector3(2500, 0, 0)      # far enough for a square to be put away
var main: Node
var city: Node
var me: Node3D
var failed := 0
var kind := "base:sign"
var who := "KNOCK"


func run(m: Node) -> void:
	main = m
	city = m.city
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--knock-kind="):
			kind = a.get_slice("=", 1)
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
	if OS.get_cmdline_user_args().has("--knock-count"):
		await _count()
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
	print("KNOCK K4 asking every car whether its list is full: %.3f ms a step for %d vehicles" % [float(city.knock.told.get("ask_us", 0.0)) / 1000.0, int(city.knock.told.get("ask_cars", 0))])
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
	await _told_each_time(slow)
	await _many(10)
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


## K14: every time a car comes to stand against the post it is told of it, though its belly on the ground fills its list.
func _told_each_time(one: Array) -> void:
	await _up_again(one)
	await _be(one[2].origin - one[4] * 9.2, one[3])
	var looked: int = city.knock.told.get("looked_up", 0)
	var deaf: Array = []
	var full := 0
	for i in 12:
		var a := await _drive(one, 2.0, 0.6, true)
		full = maxi(full, int(a["touches"]))
		if not a["asked"] or not _stands(one):
			deaf.append(a["at_it"][-1] if not a["at_it"].is_empty() else "never reached it")
	_say(deaf.is_empty() and full >= 16, "K14 12 times against the same one at 2 m/s: %d times not told of it %s; %d touches at the most, looked for otherwise %d times" % [deaf.size(), deaf, full, int(city.knock.told.get("looked_up", 0)) - looked])


## K11: ten of the kind, each at a steady 9 m/s from wherever a car can come (over a kerb too): none stops it.
func _many(most: int) -> void:
	var runs := await _runs(most)
	var stopped: Array = []
	var fullest := 0
	for one in runs:
		await _be(one[2].origin - one[4] * 9.2, one[3])
		var a := await _drive(one, 9.0, 2.0, true)
		fullest = maxi(fullest, int(a["touches"]))
		if _stands(one) or not a["through"]:
			stopped.append("%s: %s" % [one[0], a["log"]])
	_say(runs.size() >= mini(most, 6) and stopped.is_empty(), "K11 %d of them at a steady 9 m/s: %d stopped the car; %d touches at once at the most %s" % [runs.size(), stopped.size(), fullest, stopped])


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
	var start := _land(at - way * 6.6) + Vector3.UP * 0.6
	main.rpc_id(1, "request_spawn", "base:sedan", Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), start))
	await _wait(2.0)
	var car = main.find_entity("base:sedan", start, 4.0)
	if not _say(car != null, "K9 a car for the guest"):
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


## How often a car is not told of the post it runs into: 20 tries at 2 m/s against one that stands, ten signs at each of
## 5, 10, 20 and 30 m/s; then the other readers of a car's touches in the same run: people run down, a wooden fence, a wall (=fence: only these last two).
func _survey(fence_only := false) -> void:
	var runs := await _runs(2 if fence_only else 41)
	print("KNOCK survey: %d of them with a clear run; a car is told of %s touches at the most" % [runs.size(), "16" if Knock.broke == "deaf" else "16, and looks where its list is full,"])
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
		harms.append(snappedf(a["hurt"], 0.1))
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
	for i in 24:
		var way := Vector3(sin(TAU * i / 24.0), 0, cos(TAU * i / 24.0))
		var what := ""
		for part in [[-0.6, -RUN], [0.6, AFTER]]:
			var box := BoxShape3D.new()
			box.size = Vector3(2.2, 0.9, absf(part[1] - part[0]))
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.exclude = [me.get_rid()]
			q.transform = Transform3D(Basis(Vector3.UP, atan2(way.x, way.z)), at + way * (part[0] + part[1]) * 0.5 + Vector3.UP * 0.95)
			var met := space.intersect_shape(q, 1)
			if not met.is_empty() and what == "":
				what = String((met[0].collider as Node).name).rstrip("0123456789")
		for d in [-RUN, -RUN * 0.5, AFTER]:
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
	var most_on := 0
	var at_it: Array = []
	for i in 180:
		if held and city.knock.told["asked"] == asked and past < 1.0:  # (nobody is at the wheel: it would roll to a stop short of it)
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
