extends Node
## Check: P72, ten places at night against the bar (the PC's night pass, 2026-12-07). The pictures
## of the ten places at 23:00 are a views file (with a window):
##     -- --host --map=base:region --shots --views=tools/night_ten_views.json --weather=clear --out=night_ten
## and the worst three they showed are mended; this checks those three in the game itself, headless:
##     -- --host --map=base:region --nightten --port=N
## Ends NIGHTTEN: PASS or FAIL.
##   N1 the metro hall (South Ditch, mods/base/blocks/station_under.tscn): stood under the street at
##      23:00, its six lights shown and its ceiling panels glowing (core/blocks/glow.gd lit > 0).
##   N2 a home (the cottage, mods/base/homes/cottage.tscn): at 23:00 its door lamp and room light are
##      on (core/blocks/night_light.gd), and at 13:00 they are off.
##   N3 the quarry's lorry yard ([74, 55], mods/base/blocks/quarry_yard.tscn, written by
##      tools/make_quarry_works.py): its lot lamps stood and lit at 23:00.
## --nightten-break=hall takes the hall's lights away (N1 must FAIL), =home stops the cottage's
## lights following the clock (N2), =yard takes the yard's lamps away (N3).

const NightLight := preload("res://core/blocks/night_light.gd")

var main: Node
var failed := 0
var brk := ""


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--nightten-break="):
			brk = arg.get_slice("=", 1)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	_at(23.0)
	await _wait(1.0)

	# N1 the metro hall at South Ditch
	var hall_at := Vector3(-31.0, 0.0, 30.0)
	var ways = main.city.get("ways")
	if ways != null and ways.lines != null:
		for s: Dictionary in ways.lines.stations:
			if str(s["name"]) == "south_ditch":
				hall_at = (s["xf"] as Transform3D).origin
	await _go(hall_at)
	var station: Node = await _find("Station_south_ditch", 15.0)
	if station != null and brk == "hall":
		var l: Node = station.get_node_or_null("Lights")
		if l:
			l.free()
	var shown := 0
	var glowing := 0
	if station != null:
		for l: OmniLight3D in station.find_children("*", "OmniLight3D", true, false):
			if l.is_visible_in_tree():
				shown += 1
		var hall: Node = station.get_node_or_null("Hall")
		if hall != null and hall.get("lit") != null:
			glowing = int(hall.get("lit")) if brk != "hall" else 0
	_check("N1 the metro hall at 23:00 (%s): %d lights shown, %d ceiling surfaces glowing" % ["found" if station else "not stood", shown, glowing],
		station != null and shown >= 6 and glowing >= 1)

	# N2 a home's lights by the clock
	var home: Node = main.get_node_or_null("Home_cottage_spawn")
	var nl: Node = null
	if home != null:
		for n in home.find_children("*", "Node3D", true, false):
			if n.get_script() == NightLight:
				nl = n
				break
	await _go(home.global_position + Vector3(0, 0, 12) if home else Vector3(300, 0, -588))
	_at(23.0)
	await _wait(1.0)
	var night := _home_lights(nl)
	if nl != null and brk == "home":
		nl.set_process(false)
	_at(13.0)
	await _wait(1.0)
	var day := _home_lights(nl)
	# Every light the house carries, not a fixed 2: Windows 183 (item 336) gave the house a light in each
	# room besides the door and the garage (8). Item 323: the check failed on that count, not on the lights.
	var carried := nl.find_children("*", "Light3D", true, false).size() if nl != null else 0
	_check("N2 the cottage's lights: at 23:00 %d of %d on (lit %s), at 13:00 %d on (lit %s)" % [night[0], carried, night[1], day[0], day[1]],
		nl != null and carried >= 2 and night[0] == carried and night[1] and day[0] == 0 and not day[1])
	_at(23.0)

	# N3 the quarry's lorry yard
	var k := Vector2i(74, 55)
	var size: float = float(main.city.cell_size)
	await _go(Vector3(k.x * size, 0.0, k.y * size + 20.0))
	var root: Node = null
	var until := Time.get_ticks_msec() + 15000
	while Time.get_ticks_msec() < until:
		root = main.city.cell_at(k).get("root")
		if root != null and is_instance_valid(root):
			break
		await _wait(0.5)
	await _wait(1.5)
	var lamps := 0
	var lit_lamps := 0
	if root != null and is_instance_valid(root):
		if brk == "yard":
			var ln: Node = root.get_node_or_null("Lamps")
			if ln:
				ln.free()
		var holder: Node = root.get_node_or_null("Lamps")
		if holder != null:
			for c in holder.get_children():
				if c is OmniLight3D:
					lamps += 1
					if c.visible:
						lit_lamps += 1
	_check("N3 the lorry yard [74, 55] at 23:00 (%s): %d lot lamps' lights, %d lit (the street's lamps on: %s)" % ["stood" if root else "not stood", lamps, lit_lamps, main.city.lamps_lit],
		lamps >= 3 and lit_lamps >= 3)

	print("NIGHTTEN: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


## [how many of the light's Light3D are shown, whether it says it is lit]
func _home_lights(nl: Node) -> Array:
	if nl == null:
		return [0, false]
	var on := 0
	for l: Light3D in nl.find_children("*", "Light3D", true, false):
		if l.is_visible_in_tree():
			on += 1
	return [on, bool(nl.get("lit"))]


func _go(p: Vector3) -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(p.x, 1.0, p.z))
	me.velocity = Vector3.ZERO
	main.city.refresh()
	await _wait(1.0)


func _find(node_name: String, secs: float) -> Node:
	var until := Time.get_ticks_msec() + int(secs * 1000.0)
	while Time.get_ticks_msec() < until:
		var n: Node = main.find_child(node_name, true, false)
		if n != null:
			return n
		await _wait(0.5)
	return null


func _at(hour: float) -> void:
	Rules.set_value("base:time_of_day", hour)


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
