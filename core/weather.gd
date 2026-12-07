extends RefCounted
## The weather: what the sky is doing, worked out, not sent (Ada's design, Iteration 287, rules W1
## to W8; built in WS2). Pure sums, as core/daylight.gd is: the same seed, day, hour and files give
## the same record on every machine, to the last digit.
##
##     const Weather := preload("res://core/weather.gd")
##     Weather.now()                             the record for this machine's day and hour
##     Weather.at(seed, born, day, hour)         the record for any moment (the rules read)
##     Weather.record(files, seed, born, day, hour, hold)   the same, every input given (pure)
##     Weather.day_states(files, seed, born, wd) the twelve spells of weather day wd
##     Weather.draw("weather/1/0/0")             0.927811...: SHA-256, first 8 hex digits / 2^32
##     Weather.sync_text()                       "<state> <wet> <fingerprint>", for SYNC weather
##
## The files are mods/base/weather/states.json and chain.json (their "about"s and the folder's
## README say what each key means). A mod's file of the same name replaces only the keys it names,
## whole, in the order the mods load (base first). Clear's cloud is looks/sky.json's "clouds".
##
## The rule base:weather off is clear for ever (W6), and every test stands there (core/main.gd's
## pin, as at 13:00); base:weather_hold N holds the N-th state of states.json. The keeper
## (core/weather_keeper.gd) and what came after it read the record (WS3 to WS8). Nothing here is sent: the seed, the birth and the day are
## Net.shared's (WS1). Not in core/baked.gd's SHAPERS, and no file in weather/ goes into a
## square's stamp (W8).
##
## What the design left open, settled here (Iteration 300):
##   - the wet rises by the state's "wets" an hour while that is over 0, else falls by its
##     "dries"; each step by the state of the spell it is in (not the turn's blend);
##   - "sight" goes through a turn in its reciprocal (the fog's thickness in a straight line), so
##     a turn from clear's 0 ("none") to drizzle's 650 m never passes through a few metres; "top"
##     is the side with air's own, and 0 when there is no air of the weather's own;
##   - a held state has no turn (blend 1, last the same), and its wet is summed as if held all along.

const FOLDER := "weather"
const RULE := "base:weather"
const HOLD := "base:weather_hold"
const NUMS := ["cloud", "light", "sun", "rain", "sight", "top", "wind", "thunder", "on_foot", "cars", "umbrellas", "seen"]
const CLEAR := {"light": 1.0, "sun": 1.0, "rain": 0.0, "sight": 0.0, "top": 0.0, "wind": 0.0, "wets": 0.0, "dries": 0.5,
	"thunder": 0.0, "on_foot": 1.0, "cars": 1.0, "umbrellas": 0.0, "seen": 1.0, "lamps": false}
const STEP := 0.1          # the wet is summed in tenths of an hour...
const BACK := 6            # ...from six spells back, beginning dry

## Tests only (tools/weathers.gd, --weathers-break=random): Godot's random numbers in place of the
## hash. The worked day, the Python's sums and the guest's record must then all disagree.
static var godot_random := false

static var _files: Dictionary = {}


## The record now, on this machine: the shared seed and day (Net.shared, WS1) and the rule's hour.
static func now() -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var net: Node = tree.root.get_node_or_null("Net") if tree else null
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	var shared: Dictionary = net.shared if net else {}
	var sd = shared.get("seed", {})
	var seed := int(sd.get("seed", 0)) if sd is Dictionary else 0
	var born: Array = sd.get("born", [0, 0.0]) if sd is Dictionary else [0, 0.0]
	var hour := float(rules.get_value("base:time_of_day", 13.0)) if rules else 13.0
	return at(seed, born, int(shared.get("day", 0)), hour)


## The record at a moment, the rules read: off is clear; a hold holds.
static func at(seed: int, born: Array, day: int, hour: float) -> Dictionary:
	var f := files()
	if not on():
		return clear_record(f)
	return record(f, seed, born, day, hour, held())


## Is the rule "The weather turns" on? (No such rule, as with a mod set without base: off.)
static func on() -> bool:
	var tree := Engine.get_main_loop() as SceneTree
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	return rules != null and float(rules.get_value(RULE, 0.0)) != 0.0


## The state the rule "Weather: hold" holds, or "" (0, or past the last state: the chain runs).
static func held() -> String:
	var tree := Engine.get_main_loop() as SceneTree
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	var n := int(rules.get_value(HOLD, 0)) if rules else 0
	return state_named(files(), n)


## The n-th state of states.json (1 the first), or "".
static func state_named(f: Dictionary, n: int) -> String:
	var names: Array = (f["states"].get("states", {}) as Dictionary).keys()
	return str(names[n - 1]) if n >= 1 and n <= names.size() else ""


## The number "Weather: hold" takes for a state's name (0 if there is none).
static func hold_number(name: String) -> int:
	var names: Array = (files()["states"].get("states", {}) as Dictionary).keys()
	return names.find(name) + 1


## The files as the mods leave them: {"states", "chain", "clouds"} (read once; reload() reads again).
static func files() -> Dictionary:
	if _files.is_empty():
		var tree := Engine.get_main_loop() as SceneTree
		var mods: Node = tree.root.get_node_or_null("Mods") if tree else null
		var st: Array = []
		var ch: Array = []
		var sky: Array = []
		if mods:
			var all: Dictionary = mods.data(FOLDER)
			for k: String in all:            # (in mod order: Mods.data reads base first)
				if k.get_slice(":", 1) == "states":
					st.append(all[k])
				elif k.get_slice(":", 1) == "chain":
					ch.append(all[k])
			var looks: Dictionary = mods.data("looks")
			for k: String in looks:
				if k.get_slice(":", 1) == "sky":
					sky.append(looks[k])
		_files = make_files(merged(st), merged(ch), float(merged(sky).get("clouds", 0.28)))
	return _files


static func reload() -> void:
	_files = {}
	_wet_key = []


## A set of files from their parts (the check builds one with a mod's key laid over).
static func make_files(states: Dictionary, chain: Dictionary, clouds: float) -> Dictionary:
	return {"states": states, "chain": chain, "clouds": clouds, "_days": {}}


## Files of one name, in mod order, laid over each other key by key ("about" kept from the first).
static func merged(list: Array) -> Dictionary:
	var out: Dictionary = {}
	for f: Dictionary in list:
		for k in f:
			if k == "about" and out.has("about"):
				continue
			out[k] = f[k]
	return out


## W4: the first eight hex digits of the SHA-256 of `text`, over 2^32.
static func draw(text: String) -> float:
	if godot_random:
		return randf()
	return text.sha256_text().substr(0, 8).hex_to_int() / 4294967296.0


## Is `hour` inside the span [from, until] (a pair past midnight is a night span)? The hours' shape.
static func inside(span: Array, hour: float) -> bool:
	if span.size() < 2:
		return true
	var a := float(span[0])
	var b := float(span[1])
	hour = fposmod(hour, 24.0)
	if b - a >= 24.0:
		return true
	if a < b:
		return hour >= a and hour < b
	return a > b and (hour >= a or hour < b)


static func _num(f: Dictionary, key: String, fallback: float) -> float:
	return float(f["chain"].get(key, fallback))


static func spells(f: Dictionary) -> int:
	return int(ceil(24.0 / _num(f, "spell", 2.0) - 1e-9))


## One state's value of `key`, clear's where the state does not say.
static func value(f: Dictionary, state: String, key: String) -> Variant:
	var st: Dictionary = (f["states"].get("states", {}) as Dictionary).get(state, {})
	if st.has(key):
		return st[key]
	if key == "cloud":
		return f["clouds"]
	return CLEAR[key]


## A weighted pick from [[state, weight], ...] by the draw d, at the spell's first hour.
static func pick(f: Dictionary, pairs: Array, hour: float, d: float) -> String:
	var hours: Dictionary = f["chain"].get("hours", {})
	var fair := str(f["chain"].get("fair", "clear"))
	var weights: Array = []
	var total := 0.0
	for p: Array in pairs:
		var w := float(p[1])
		if hours.has(p[0]) and not inside(hours[p[0]], hour):
			w = 0.0
		weights.append(w)
		total += w
	if total <= 0.0:
		return fair
	var x := d * total
	var run := 0.0
	for i in pairs.size():
		run += weights[i]
		if weights[i] > 0.0 and run > x:
			return str(pairs[i][0])
	for i in range(pairs.size() - 1, -1, -1):
		if weights[i] > 0.0:
			return str(pairs[i][0])
	return fair


## The states of every spell of weather day wd, and the draws: {"states": [...], "draws": [...]}.
static func day_states(f: Dictionary, seed: int, born: Array, wd: int) -> Dictionary:
	var key := "%d/%s/%s/%d" % [seed, str(born[0]), str(born[1]), wd]
	var cache: Dictionary = f["_days"]
	if cache.has(key) and not godot_random:
		return cache[key]
	var spell := _num(f, "spell", 2.0)
	var anchor := _num(f, "anchor", 4.0)
	var first := _num(f, "clear_first", 4.0)
	var fair := str(f["chain"].get("fair", "clear"))
	var born_t := float(born[0]) * 24.0 + float(born[1])
	var out: Array = []
	var draws: Array = []
	var prev := ""
	for k in spells(f):
		var s := wd * 24.0 + anchor + k * spell
		var d := draw("weather/%d/%d/%d" % [seed, wd, k])
		draws.append(d)
		var st := fair
		if not (s < born_t + first and s + spell > born_t):
			var pairs: Array = f["chain"].get("start", []) if k == 0 else (f["chain"].get("then", {}) as Dictionary).get(prev, [])
			st = pick(f, pairs, fposmod(anchor + k * spell, 24.0), d)
		out.append(st)
		prev = st
	var got := {"states": out, "draws": draws}
	if cache.size() > 64:
		cache.clear()
	cache[key] = got
	return got


## The state of spell k of weather day wd (k may be negative: the days before).
static func state_of(f: Dictionary, seed: int, born: Array, wd: int, k: int, hold: String) -> String:
	if hold != "":
		return hold
	var n := spells(f)
	while k < 0:
		wd -= 1
		k += n
	return day_states(f, seed, born, wd)["states"][k]


## The record at a moment, every input given (Part 3): state, last, blend, the numbers, lamps,
## wipers and wet.
static func record(f: Dictionary, seed: int, born: Array, day: int, hour: float, hold := "") -> Dictionary:
	var spell := _num(f, "spell", 2.0)
	var anchor := _num(f, "anchor", 4.0)
	var turn := _num(f, "turn", 0.5)
	var n := spells(f)
	var t := day * 24.0 + hour
	var wd := int(floor((t - anchor) / 24.0))
	var k := mini(int(floor((t - anchor - wd * 24.0) / spell)), n - 1)
	var start := wd * 24.0 + anchor + k * spell
	var state := state_of(f, seed, born, wd, k, hold)
	var last := state_of(f, seed, born, wd, k - 1, hold)
	var blend := 1.0 if (hold != "" or turn <= 0.0) else clampf((t - start) / turn, 0.0, 1.0)
	var r := {"state": state, "last": last, "blend": blend}
	for key: String in NUMS:
		var a := float(value(f, last, key))
		var b := float(value(f, state, key))
		if key == "sight":
			var ia := 1.0 / a if a > 0.0 else 0.0
			var ib := 1.0 / b if b > 0.0 else 0.0
			var i := ia + (ib - ia) * blend
			r[key] = 1.0 / i if i > 0.0 else 0.0
		elif key == "top":
			if float(value(f, last, "sight")) <= 0.0:
				a = b
			if float(value(f, state, "sight")) <= 0.0:
				b = a
			r[key] = a + (b - a) * blend
			if float(r["sight"]) <= 0.0:
				r[key] = 0.0
		else:
			r[key] = a + (b - a) * blend
	r["lamps"] = bool(value(f, state if blend >= 0.5 else last, "lamps"))
	r["wipers"] = 0 if r["rain"] < 0.15 else (1 if r["rain"] < 0.6 else 2)
	var wet := 0.0
	var per := roundi(spell / STEP)
	for back in range(BACK, 0, -1):
		var st := state_of(f, seed, born, wd, k - back, hold)
		for _i in per:
			wet = _wet_step(f, wet, st, STEP)
	var done := t - start
	var full := int(floor(done / STEP))
	for _i in full:
		wet = _wet_step(f, wet, state, STEP)
	wet = _wet_step(f, wet, state, done - full * STEP)
	r["wet"] = wet
	return r


static func _wet_step(f: Dictionary, wet: float, st: String, dt: float) -> float:
	var wets := float(value(f, st, "wets"))
	var rate := wets if wets > 0.0 else -float(value(f, st, "dries"))
	return clampf(wet + rate * dt, 0.0, 1.0)


## Clear, exactly (W6): every number the one that changes nothing.
static func clear_record(f: Dictionary) -> Dictionary:
	var r := {"state": "clear", "last": "clear", "blend": 1.0}
	for key: String in NUMS:
		r[key] = float(f["clouds"]) if key == "cloud" else float(CLEAR[key])
	r["lamps"] = false
	r["wipers"] = 0
	r["wet"] = 0.0
	return r


## Tests only (tools/weathers_car.gd, --weathers-break=open): every place is open, roofs or not (WS8).
static var open_ignored := false


## Part 7's spray: wet x open x the speed's share between states.json's "spray" [slow, fast] m/s
## (6 and 25 if it names none).
static func spray_for(wet: float, open: float, speed: float) -> float:
	var band = (files()["states"] as Dictionary).get("spray", [6.0, 25.0])
	var slow := float(band[0]) if band is Array and band.size() == 2 else 6.0
	var fast := float(band[1]) if band is Array and band.size() == 2 else 25.0
	return clampf(wet, 0.0, 1.0) * clampf(open, 0.0, 1.0) * clampf((speed - slow) / maxf(fast - slow, 0.01), 0.0, 1.0)


## "<state> <wet> <fingerprint>" for SYNC weather: the fingerprint is the first eight hex digits of
## the SHA-256 of the seed, the birth and today's weather day, so two machines with different
## files or seeds differ even while the rule holds the sky clear.
static func sync_text() -> String:
	var tree := Engine.get_main_loop() as SceneTree
	var net: Node = tree.root.get_node_or_null("Net") if tree else null
	var shared: Dictionary = net.shared if net else {}
	var sd = shared.get("seed")
	if not (sd is Dictionary):
		return "none"
	var r := now()
	var f := files()
	var rules: Node = tree.root.get_node_or_null("Rules")
	var t := int(shared.get("day", 0)) * 24.0 + float(rules.get_value("base:time_of_day", 13.0))
	var wd := int(floor((t - _num(f, "anchor", 4.0)) / 24.0))
	var born: Array = sd.get("born", [0, 0.0])
	var text := "%d/%s/%s/%s" % [int(sd.get("seed", 0)), str(born[0]), str(born[1]), ",".join(day_states(f, int(sd.get("seed", 0)), born, wd)["states"])]
	return "%s %.3f %s" % [r["state"], float(r["wet"]), text.sha256_text().substr(0, 8)]


# --- WS4: what a car reads (Iteration 287, Part 7 and rules W5, W10) ---

static var _wet_key: Array = []
static var _wet := 0.0


## How wet the open ground is now on this machine (the record's "wet", the pure sum: W5), worked
## out again only when the hour, the day, the seed, the rule or the hold has changed, since every
## driven car asks. 0 with the rule off (W6).
static func wet_now() -> float:
	var tree := Engine.get_main_loop() as SceneTree
	var rules: Node = tree.root.get_node_or_null("Rules") if tree else null
	if rules == null or float(rules.get_value(RULE, 0.0)) == 0.0:
		return 0.0
	var net: Node = tree.root.get_node_or_null("Net")
	var shared: Dictionary = net.shared if net else {}
	var sd = shared.get("seed", {})
	var key := [float(rules.get_value("base:time_of_day", 13.0)), int(shared.get("day", 0)), int(rules.get_value(HOLD, 0)),
		var_to_str(sd)]
	if key != _wet_key:             # (reload() forgets it too)
		_wet = float(now()["wet"])
		_wet_key = key
	return _wet


## A car's grip on open road wet through, as a share (states.json's "wet_grip"; a vehicle's own
## file may say another).
static func wet_grip() -> float:
	return float(files()["states"].get("wet_grip", 1.0))


## W10: is this place under the sky? 0 under the land (city.under_at: the metro's box and its
## halls) or with a solid within 40 m straight above it (a deck, a roof), else 1. Bodies that move
## are no roof (cars, people, crates). `except`: RIDs to look through (the asker's own body).
## Each thing that needs it asks at most four times a second.
static func open_at(place: Vector3, except: Array = []) -> float:
	if open_ignored:
		return 1.0
	var tree := Engine.get_main_loop() as SceneTree
	var scene: Node = tree.current_scene if tree else null
	if scene == null:
		return 1.0
	var city = scene.get("city")
	if city != null and city.has_method("under_at") and not (city.under_at(place) as Dictionary).is_empty():
		return 0.0
	var world: World3D = scene.get_viewport().find_world_3d()
	if world == null:
		return 1.0
	var q := PhysicsRayQueryParameters3D.create(place + Vector3.UP * 0.3, place + Vector3.UP * 40.0)
	q.exclude = except.duplicate()
	for i in 6:
		var hit := world.direct_space_state.intersect_ray(q)
		if hit.is_empty():
			return 1.0
		if not (hit["collider"] is RigidBody3D or hit["collider"] is CharacterBody3D):
			return 0.0
		var ex: Array[RID] = q.exclude
		ex.append(hit["rid"])
		q.exclude = ex
	return 1.0
