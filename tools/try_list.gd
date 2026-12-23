extends Node
## Check: the list "For walaby to try" in staging/PLAYTEST.md says true things (pool P82, the seed, 2026-12-07;
## the list was in NOW.md until Windows 613, and NOW.md keeps its heading with a pointer to the file).
## Every line of that list gives a place, the keys to press and the things to look at; walaby goes by
## it with nobody beside him, so a wrong number there costs him a walk. The host alone, on the region:
##     godot --headless --path . -- --host --trylist --port=24641
## It goes to each place in turn (the player stood there, so the city builds the square), finds the
## thing the line names in the live world and measures it against the line's numbers; then it reads
## the keys, menus and numbers the lines name from the game's own data, as the game has them.
## The places and numbers below are the list's own (staging/PLAYTEST.md, "For walaby to try"): when the list is
## mended, mend PLACES and the facts here to match, and run this again.
##   P  a place: the thing named stands within `near` metres of the coordinates the list gives
##   F  a fact: a key, a menu entry or a number the line gives is the game's
## `--trylist-break` moves every listed place 300 m east and reads every fact against a wrong
## number: every P and F must FAIL, so the break ends FAIL (n of n). Ends TRYLIST: PASS or FAIL.

const Weather := preload("res://core/weather.gd")
const Buoyancy := preload("res://core/buoyancy.gd")

## [list line, what, x, z, node names to find (the nearest of any), metres allowed]
const PLACES := [
	[1, "South Ditch station's stair (the middle of its meshes)", -17.0, 21.0, ["@stair"], 40.0],
	[2, "the Old Hole, Stanehollow's quarry (the gate's weighbridge, the crusher, the crane, the slip)", 7700.0, 5500.0, ["Weighbridge", "Crusher", "Crane", "Slip"], 250.0],
	[2, "the Leap's ledge, at the gap in the rim fence", 7835.0, 5635.0, ["Ledge"], 15.0],
	[6, "the cottage 500 m east of the start", 300.0, -600.0, ["@home:cottage_spawn"], 10.0],
	[6, "the second cottage", -1200.0, -200.0, ["@home:cottage_docks"], 10.0],
	[6, "the third cottage", -200.0, 1000.0, ["@home:cottage_south"], 10.0],
	[6, "the houseboat on the Wend", -1016.0, -239.0, ["@boat:wend_houseboat"], 10.0],
	[7, "the mill village's sluice lever", -6350.0, -6690.0, ["SluiceLever"], 15.0],
	[8, "Stanehollow's cross (where the pub's, the chapel's, the works' and the shops' squares meet)", 7150.0, 5450.0, ["@mid:base:stanehollow_pub,base:stanehollow_chapel,base:stanehollow_works,base:stanehollow_shops"], 25.0],
	[9, "the dirt track in the worked-out pit", 6000.0, 4565.0, ["@root:base:old_pit_track"], 80.0],
]

var main: Node
var failed := 0
var checks := 0
var broken := false
var me: Node3D


func run(m: Node) -> void:
	main = m
	broken = "--trylist-break" in OS.get_cmdline_user_args()
	while not main.in_game:
		await get_tree().physics_frame
	me = main.local_player()
	var spawn: Array = main.map.get("spawn", [0, 0, 0])
	var start := Vector3(float(spawn[0]), 0.0, float(spawn[2]))
	for p in PLACES:
		await _place(p)
	await _leap_water()
	await _swim_out()
	_facts(start)
	_end()


func _go(at: Vector3) -> void:
	me.global_position = main.ground(at) + Vector3(0, 1.0, 0)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO
	var t := 0.0
	var k: Vector2i = main.city.cell_of(at)
	var ring: Array = []                   # this square and the listed ones round it (a place on a
	for dx in [-1, 0, 1]:                  # square's edge belongs to the next one)
		for dz in [-1, 0, 1]:
			var kk := k + Vector2i(dx, dz)
			if kk == k or main.city.cells.has(kk):
				ring.append(kk)
	while not ring.all(func(q): return main.city.is_live(q)) and t < 30.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
	for i in 60:
		await get_tree().physics_frame


func _shift() -> Vector3:
	return Vector3(300, 0, 0) if broken else Vector3.ZERO


func _place(p: Array) -> void:
	var at := Vector3(float(p[2]), 0.0, float(p[3])) + _shift()
	await _go(Vector3(float(p[2]), 0.0, float(p[3])))      # the real place is built either way: the
	var best := INF                                       # break moves only where the list says it is
	var found := ""
	for name in p[4]:
		for w in _find(str(name)):
			var d := Vector2(w.x - at.x, w.z - at.z).length()
			if d < best:
				best = d
				found = "%s at x %.0f, z %.0f" % [name, w.x, w.z]
	_say(best <= float(p[5]), "P item %d: %s at the list's x %.0f, z %.0f: nearest %s, %.0f m off (%.0f allowed)" % [
		p[0], p[1], at.x, at.z, found if found != "" else "(none found)", best, p[5]])


## Where things of a name stand: "@home:ID" a home's node, "@boat:ID" the houseboat's hull,
## "@root:BLOCK" every live square of that block, else every node of that name in the world.
func _find(name: String) -> Array:
	var out: Array = []
	var homes: Node = main.get_node_or_null("Homes")
	if name.begins_with("@home:") and homes:
		var n = homes.places.get(name.get_slice(":", 1), {}).get("node")
		if n is Node3D and is_instance_valid(n):
			out.append((n as Node3D).global_position)
	elif name.begins_with("@boat:") and homes:
		var h = homes.moving.get(name.get_slice(":", 1), {}).get("hull")
		if h is Node3D and is_instance_valid(h):
			out.append((h as Node3D).global_position)
	elif name.begins_with("@mid:"):         # the middle of several blocks' squares (where they meet)
		var sum := Vector3.ZERO
		var n := 0
		for id in name.substr(5).split(","):
			for w in _find("@root:" + id):
				sum += w
				n += 1
		if n > 0:
			out.append(sum / n)
	elif name.begins_with("@stair"):       # the top of South Ditch's stair: the highest middle of its meshes
		for st in main.find_children("Stair", "Node3D", true, false):
			var box := AABB()
			var first := true
			for mi in (st as Node).find_children("*", "MeshInstance3D", true, false):
				var b: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
				box = b if first else box.merge(b)
				first = false
			if not first:
				print("TRYLIST (the stair's meshes run x %.0f to %.0f, y %.1f to %.1f, z %.0f to %.0f)" % [box.position.x, box.end.x, box.position.y, box.end.y, box.position.z, box.end.z])
				out.append(box.get_center())
	elif name.begins_with("@root:"):
		var id := name.substr(6)
		for k in main.city.cells:
			var c: Dictionary = main.city.cells[k]
			if str(c.get("block_id", "")) == id and c.get("root") is Node3D:
				out.append((c["root"] as Node3D).global_position + Vector3(0, 0, 0))
	else:
		for n in main.find_children(name, "Node3D", true, false):
			out.append((n as Node3D).global_position)
	return out


## Line 2: "into 11 m of water 12 m below". Beyond the Leap's ledge, the Sump's top, its bed, and
## the ledge's height over the water (the list rounds: 1.5 m either way is allowed).
func _leap_water() -> void:
	await _go(Vector3(7800, 0, 5600))
	var ledges: Array = main.find_children("Ledge", "Node3D", true, false).filter(func(n): return Vector2((n as Node3D).global_position.x - 7835.0, (n as Node3D).global_position.z - 5635.0).length() < 30.0)
	if ledges.is_empty():
		_say(false, "F item 2: the Leap's ledge is not in the world")
		return
	var ledge: Node3D = ledges[0]
	var lp := ledge.global_position
	var top := -INF
	var bed := INF
	var at := Vector3.ZERO
	for d in [6.0, 8.0, 10.0, 12.0, 15.0, 20.0]:                # out from the ledge, every way, the deepest
		for a in 16:
			var q: Vector3 = lp + Vector3(cos(a * TAU / 16.0), 0, sin(a * TAU / 16.0)) * float(d)
			var w: Vector2 = Buoyancy.water(main.city, q.x, q.z)
			if w.x > -INF and w.x - w.y > top - bed:
				top = w.x
				bed = w.y
				at = q
	var drop := lp.y - top
	var deep := top - bed
	var want_drop := 32.0 + (8.0 if broken else 0.0)
	var want_deep := 11.0 + (8.0 if broken else 0.0)
	_say(absf(drop - want_drop) <= 1.5 and absf(deep - want_deep) <= 1.5,
		"F item 2: from the Leap's ledge (y %.1f) the water is %.1f m below and %.1f m deep at its deepest near it (x %.0f, z %.0f); the list says %.0f below, %.0f deep" % [
		lp.y, drop, deep, at.x, at.z, want_drop, want_deep])


## Line 6: "The houseboat lies on the Wend ...: swim out 20 m." The nearest dry land to its hull.
func _swim_out() -> void:
	var homes: Node = main.get_node_or_null("Homes")
	var h = homes.moving.get("wend_houseboat", {}).get("hull") if homes else null
	if not (h is Node3D and is_instance_valid(h)):
		_say(false, "F item 6: the houseboat's hull is not in the world")
		return
	var c: Vector3 = (h as Node3D).global_position
	var level: float = main.city.water_at(c.x, c.z)
	var near := INF
	var stand := INF
	for r in range(4, 120, 1):
		for a in 72:
			var q: Vector3 = c + Vector3(cos(a * TAU / 72.0), 0, sin(a * TAU / 72.0)) * float(r)
			if level - main.city.height(q.x, q.z) < 1.2 and stand == INF:
				stand = float(r)
	for r in range(4, 120, 1):
		for a in 72:
			var q: Vector3 = c + Vector3(cos(a * TAU / 72.0), 0, sin(a * TAU / 72.0)) * float(r)
			if main.city.height(q.x, q.z) > level:
				near = float(r)
				break
		if near < INF:
			break
	var want := 40.0 + (40.0 if broken else 0.0)
	_say(absf(near - want) <= 10.0, "F item 6: the nearest bank is %.0f m from the houseboat's middle, water shallow enough to stand in (under 1.2 m) %.0f m (the list says swim out %.0f m; 10 m either way allowed)" % [near, stand, want])


func _keys(action: String) -> Array:
	var out: Array = []
	if not InputMap.has_action(action):
		return out
	for e in InputMap.action_get_events(action):
		if e is InputEventKey:
			out.append(OS.get_keycode_string((e as InputEventKey).physical_keycode if (e as InputEventKey).keycode == 0 else (e as InputEventKey).keycode))
		elif e is InputEventMouseButton:
			out.append("mouse %d" % (e as InputEventMouseButton).button_index)
	return out


func _key_is(item: int, action: String, key: String) -> void:
	var want := ("Y" if broken else key)
	var have := _keys(action)
	_say(want in have, "F item %d: [%s] does \"%s\" (it has %s)" % [item, want, action, have])


func _number(item: int, what: String, have: float, want: float, room: float = 0.01) -> void:
	if broken:
		want += 1000.0
	_say(absf(have - want) <= room, "F item %d: %s is %s (the list: %s)" % [item, what, str(snappedf(have, 0.01)), str(want)])


func _facts(start: Vector3) -> void:
	var mods := get_node("/root/Mods")
	# The heading: "A game starts at 16:30 and a day of the game takes an hour"; [M] the big map.
	_number(0, "the hour a game starts at (the rule's default)", float(mods.rules["base:time_of_day"].get("default", 0)), 16.5)
	_number(0, "real minutes in a game's day", float(mods.rules["base:day_length"].get("default", 0)), 60.0)
	_key_is(0, "map", "M")
	# 1: the metro.
	var sd := Vector3(-17, 0, 21)
	# The list's own "some 600 m from the start". Iteration 689 made this 9,700 m while the start was at Damhead (7f5d1f08);
	# walaby moved it back to the city centre (NOW.md item 527, 629d9a15), so the list is right again (Windows 410). When the
	# start moves (North Arrivals, item 573), the list's line and this number change together.
	_number(1, "the straight-line distance from the start to South Ditch, in metres (100 either way)", Vector2(sd.x - start.x, sd.z - start.z).length(), 600.0, 100.0)
	var lines: Array = main.map.get("lines", [])
	var ditch: Dictionary = {}
	var branch: Dictionary = {}
	for l in lines:
		if str(l.get("name")) == "ditch_line":
			ditch = l
		elif str(l.get("name")) == "quarry_line":
			branch = l
	_number(1, "seconds between Ditch Line trains", float(ditch.get("headway", 0)), 40.0)
	_number(1, "the Quarry Branch's speed, m/s", float(branch.get("speed", 0)), 40.0)
	var names: Array = []
	for l in [ditch, branch]:
		for s in l.get("stations", []):
			names.append(str(s.get("title", "")))
	# Windows 143 (2026-12-07 18:42) gave the branch Stanehollow's village station and made the pit's
	# platform a workmen's halt, the Old Hole Halt (tools/make_region.py, the quarry branch).
	var want_names := ["Yards", "South Ditch", "College Hill", "Stanehollow", "Old Hole Halt"]
	if broken:
		want_names.reverse()
	_say(names == want_names, "F item 1: the ride's stations in order: %s" % [names])
	var cj: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/trains/metro_car.json"))
	var model := str(cj.get("model", ""))
	var drawn := model != "" and ResourceLoader.exists("res://mods/base/" + model)
	_say(drawn != broken, "F item 1: the metro car has a model of its own (%s): it is no grey box" % model)
	# 3: weather.
	_number(3, "Weather: hold for rain", Weather.hold_number("rain"), 4)
	_number(3, "Weather: hold for storm", Weather.hold_number("storm"), 5)
	_number(3, "Weather: hold for fog", Weather.hold_number("fog"), 6)
	_say(mods.rules.has("base:lightning_strikes") != broken, "F item 3: lightning is built (the rule \"Lightning strikes\", off by default, hurts)")
	# 5: the motorboat in the spawn menu's Rides, put on water within 400 m.
	var boat: Dictionary = mods.defs.get("base:motorboat", {})
	var group: String = mods.menu_group(boat) if not boat.is_empty() else ""
	_say((group == "ride") != broken and not boat.get("hidden", false), "F item 5: the motorboat is in the spawn menu's group \"%s\" (Rides is \"ride\")" % group)
	var reach := FileAccess.get_file_as_string("res://core/buoyancy.gd").get_slice("reach: float = ", 1).to_float()
	_number(5, "how far it looks for deep enough water, m (core/buoyancy.gd find_water)", reach, 400.0)
	# 6: homes: use key.
	_key_is(6, "use", "E")
	# 7: the sluice: 4 s up, 10 s down.
	var sl := preload("res://core/sluice.gd")
	_number(7, "the wheel's run up, s", float(sl.DRIVE_DEFAULTS["up_seconds"]), 4.0)
	_number(7, "the wheel's run down, s", float(sl.DRIVE_DEFAULTS["down_seconds"]), 10.0)
	# 8: the pub's name.
	var pub := FileAccess.get_file_as_string("res://mods/base/blocks/stanehollow_pub.tscn")
	_say(pub.contains("title = \"The Plug and Feather\"") != broken, "F item 8: the pub is the Plug and Feather")
	var sq := 0
	for k in main.city.cells:
		if k.x >= 70 and k.x <= 73 and k.y >= 53 and k.y <= 56:
			sq += 1
	_number(8, "Stanehollow's built squares", sq, 16)
	# 10: chased and hit.
	var pol: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/police/response.json"))
	_number(10, "the stars roadblocks start at", float(pol.get("roadblock", {}).get("from_level", 0)), 3)
	var rd: Dictionary = mods.rules.get("base:run_down", {})
	var at20 := (20.0 - float(rd.get("from", 4.0)) + 1.0) * float(rd.get("harm", 6.0))
	_say((at20 >= float(mods.rules["base:player_health"].get("default", 100))) != broken and (float(rd.get("limbs_from", 99)) <= 20.0) != broken,
		"F item 10: a car at 20 m/s does %.0f harm against %s health, and takes a limb from %s m/s" % [at20, mods.rules["base:player_health"].get("default"), rd.get("limbs_from")])
	# 12 to 15: the keys and menus.
	_key_is(12, "help", "F1")
	_key_is(12, "pause", "Escape")
	var opts := FileAccess.get_file_as_string("res://core/options.gd")
	_say(opts.contains("\"Keys\"") != broken and opts.contains("\"Report a bug\"") != broken, "F items 12, 15: options has a Keys tab and a Report a bug button")
	_key_is(13, "who", "I")
	_number(13, "how far the person's card looks, m", preload("res://core/person_card.gd").FAR, 30.0)
	_key_is(5, "menu", "Q")
	var air: Dictionary = mods.defs.get("base:airliner", {})
	_say((not air.is_empty() and not air.get("hidden", false)) != broken, "F item 14: the airliner is in the spawn menu (group \"%s\")" % mods.menu_group(air))
	_say(mods.rules.has("base:health_regen") != broken, "F item 14: health comes back (the rule \"%s\")" % mods.rules.get("base:health_regen", {}).get("name", "?"))
	_key_is(14, "hands", "K")


func _say(ok: bool, what: String) -> void:
	checks += 1
	print("TRYLIST %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("TRYLIST: %s" % ("PASS (%d checks)" % checks if failed == 0 else "FAIL (%d of %d)" % [failed, checks]))
	get_tree().quit(0 if failed == 0 else 1)
