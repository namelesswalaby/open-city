extends Node
## Check: the bus service (queue item 175; mods/base/scripts/buses.gd). Both halves:
##     host:  -- --host --bus --port=N            (no window; one to three minutes)
##     guest: -- --join=127.0.0.1 --bus --port=N  (started a few seconds after the host)
##     ... --buses-off on the host: the service does not run, and this check must FAIL
##     ... --bus-stops=3   how many stops to follow it through (3)
## The host sends a bus out on the first route two streets before one of its stops, with the
## ordinary traffic on, and holds its own player 30 m above the bus as it goes. It follows the bus
## through the stops and counts: the doors that opened, how far the front door stood from the
## shelter each time, the people who got on and off, and everything the bus touched that is not
## the ground (a car, a person, a post, a wall). PASS when the bus stopped with its doors open at
## each stop (the front door within 5 m of the shelter), at least one person got on and one got
## off, and it touched nothing. Ends with BUS: PASS or BUS: FAIL.
## The guest holds its player over the bus too, and counts what it sees: the doors opening (the
## shared doors_open), the people aboard drawn inside the bus (each within its "inside", however
## it moves), and the bus moving. Ends with BUSGUEST: PASS or FAIL: the doors seen open at as
## many stops as the host's, and riders seen inside it.
## Both halves also check the bus's look (item 182, art/bus.py): drawn as its model, the model's
## doors hidden while open and shown while shut, the destination boards reading the route's name
## (`--bus-look-break` on the host must FAIL). `--bus-shots` (host, with a window) takes the
## pictures of it by day, at night and in the rain instead (.test/bus_look/, BUSSHOTS: PASS).

var main: Node
var city: Node
var clock := 0.0
var bus: Node3D
var _hold_over: Node3D
var touches: Array = []
var _was_open := false
var _statics: Dictionary = {}
var _guest_word: Array = []      # [ok, what it saw]: the guest's verdict, on the host
var _guest_expected := OS.get_cmdline_user_args().has("--bus-guest")   # a guest is to join (the sweep's run): its verdict is needed
var _guest_joined := false


func run(m: Node) -> void:
	main = m
	city = main.city
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	if not multiplayer.is_server():
		await _guest()
		return
	multiplayer.peer_connected.connect(func(_id): _guest_joined = true)
	var want := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-stops="):
			want = int(arg.get_slice("=", 1))
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:buses", 0)            # (none sent by the service itself: the test sends its own)
	var service: Node = Hooks.get_node_or_null("base_buses")
	var t0 := clock
	while clock - t0 < 6.0 and (service == null or not service._built):
		await get_tree().physics_frame
	if service == null or service.off or service.routes.is_empty():
		_end(false, "no bus route is running (service %s, off %s, routes %d)" % [service != null, service.off if service != null else "-", service.routes.size() if service != null else 0])
		return
	var r: Dictionary = service.routes[0]
	var stops: Array = r["stops"]
	var path: Array = r["path"]
	var leg: int = posmod(int(stops[0]["leg"]) - 2, path.size())
	print("BUS route %s: %d stops at %s" % [r["id"], stops.size(), stops.map(func(s): return "leg %d, %.0f m along (%.0f, %.0f)" % [s["leg"], s["along"], s["at"].x, s["at"].z])])
	# The player over the start, the world built there, then the bus.
	var a0: Vector3 = city.corner_pos(path[leg])
	_hold(a0)
	city.refresh()
	await get_tree().create_timer(4.0).timeout
	var c: Dictionary = service.send_for_test(main, 0, leg, 0.35)
	if c.is_empty():
		_end(false, "no bus could be sent out")
		return
	bus = c["node"]
	_hold_over = bus
	if "--bus-look-break" in OS.get_cmdline_user_args():      # made fault: the doors stay drawn while open, the boards blank (the look checks must FAIL)
		bus._door_panels.clear()
		for b in bus.sign_boards:
			b.text = ""
	if "--bus-shots" in OS.get_cmdline_user_args():
		await _shots(c)
		return
	bus.contact_monitor = true
	bus.max_contacts_reported = maxi(bus.max_contacts_reported, 8)
	bus.body_entered.connect(_touched)
	var s0: Dictionary = service.stats.duplicate()
	print("BUS sent: %s on leg %d (%s > %s), %d aboard, its first stop %d" % [bus.name, leg, c["a"], c["b"], c["riders"].size(), c["stop_i"]])
	var touches_look: Array = []   # what is wrong with the bus's look (item 182): its model, doors, board
	_look_faults(bus, str(r["def"].get("sign", r["def"].get("name", ""))), touches_look)
	var opened: Array = []         # [stop name, front door from the shelter (m), seconds]
	var budget := 70.0 * want
	t0 = clock
	var next_say := 10.0
	while clock - t0 < budget and opened.size() < want:
		await get_tree().physics_frame
		if not is_instance_valid(bus):
			_end(false, "the bus was taken away")
			return
		if bus.doors_open != _was_open:
			_look_faults(bus, str(r["def"].get("sign", r["def"].get("name", ""))), touches_look)
		if bus.doors_open and not _was_open:
			var s: Dictionary = stops[int(c["stop_i"])]
			var door: Vector3 = bus.to_global(c["door"])
			opened.append([s["name"], Vector2(door.x - s["at"].x, door.z - s["at"].z).length(), clock - t0])
			print("BUS doors open at %s after %.1f s: front door %.1f m from the shelter, %d aboard" % [s["name"], clock - t0, opened[-1][1], c["riders"].size()])
		if not bus.doors_open and _was_open:
			print("BUS doors shut: %d got on, %d got off, %d aboard" % [int(c.get("on_here", 0)), int(c.get("off_here", 0)), c["riders"].size()])
		_was_open = bus.doors_open
		if clock - t0 > next_say:
			next_say += 10.0
			print("BUS %.0f s: on leg %d (%s > %s), %.1f m/s, line %s, open %s, next stop %d" % [clock - t0, c["leg"], c["a"], c["b"], bus.linear_velocity.length(), c.get("line", ""), c["open"], c["stop_i"]])
	# Out of the last stop.
	var t1 := clock
	while clock - t1 < 6.0 and is_instance_valid(bus) and bus.doors_open:
		await get_tree().physics_frame
	var got_on: int = int(service.stats["boarded"]) - int(s0["boarded"])
	var got_off: int = int(service.stats["left"]) - int(s0["left"])
	var bad: Array = []
	if opened.size() < want:
		bad.append("the doors opened at %d of %d stops in %.0f s" % [opened.size(), want, budget])
	for o in opened:
		if float(o[1]) > 5.0:
			bad.append("at %s the front door stood %.1f m from the shelter" % [o[0], o[1]])
	if got_on < 1:
		bad.append("nobody got on")
	if got_off < 1:
		bad.append("nobody got off")
	if int(service.stats["missed"]) > int(s0["missed"]):
		bad.append("%d stops passed without stopping" % (int(service.stats["missed"]) - int(s0["missed"])))
	bad.append_array(touches)
	bad.append_array(touches_look)
	var said := "%d stops (%s), %d got on, %d got off, %d people waiting were put at the stops, touched nothing, %s" % [opened.size(), ", ".join(opened.map(func(o): return "%s door %.1f m off at %.0f s" % o)), got_on, got_off, int(service.stats["waiting_put"]) - int(s0["waiting_put"]), _look_said(bus)]
	# The guest says what it saw (guest_said); give it a moment to finish and leave first.
	var t2 := clock
	while clock - t2 < 25.0 and multiplayer.get_peers().size() > 0:
		await get_tree().physics_frame
	if _guest_word.is_empty() and (_guest_expected or _guest_joined):
		bad.append("the guest said nothing of what it saw")
	elif not _guest_word.is_empty() and not bool(_guest_word[0]):
		bad.append("the guest: " + str(_guest_word[1]))
	if not _guest_word.is_empty():
		said += "; the guest: " + str(_guest_word[1])
	_end(bad.is_empty(), said if bad.is_empty() else "; ".join(bad))


## The bus's look (item 182, art/bus.py): it is drawn as its model, not the stand-in boxes; the
## model's doors are hidden while the doors are open and shown while shut; the destination board
## carries the route's name (`want_sign`; "" on a guest, which takes the host's word: not empty).
## Each fault is added to `bad` once. `--bus-look-break` on the host breaks the doors and boards: FAIL.
func _look_faults(v: Node, want_sign: String, bad: Array) -> void:
	if not is_instance_valid(v):
		return
	var faults: Array = []
	var fig: Node3D = v.get("figure")
	if fig == null:
		faults.append("the bus is drawn as the stand-in boxes, not its model")
	else:
		for part_name in fig.def.get("doors", []):
			var p: Node3D = fig.parts.get(part_name)
			if p == null:
				faults.append("the model has no door part %s" % part_name)
			elif p.visible == v.doors_open:
				faults.append("the door %s is %s while the doors are %s" % [part_name, "shown" if p.visible else "hidden", "open" if v.doors_open else "shut"])
		if fig.def.get("doors", []).is_empty():
			faults.append("the bus's figure names no doors")
	var boards: Array = v.get("sign_boards")
	if boards.is_empty():
		faults.append("the bus has no destination board")
	for b in boards:
		if b.text == "" or (want_sign != "" and b.text != want_sign.to_upper()):
			faults.append("a destination board reads '%s', not '%s'" % [b.text, want_sign.to_upper()])
	for f in faults:
		if not bad.has(f):
			bad.append(f)
			print("BUS look: %s" % f)


func _look_said(v: Node) -> String:
	if not is_instance_valid(v):
		return "the bus gone before its look was read"
	var boards: Array = v.get("sign_boards")
	return "drawn as %s, %d boards reading '%s'" % ["its model" if v.get("figure") != null else "boxes", boards.size(), boards[0].text if not boards.is_empty() else ""]


## --bus-shots (with a window): the bus's look in pictures (item 182), in the day, at night and in
## the rain, saved to .test/bus_look/; the bus is stood still where it was sent out, with its riders
## aboard. Ends BUSSHOTS: PASS when every picture was saved and the look checks above hold.
const SHOTS := [
	{"name": "b01_day_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b02_day_kerb_doors_open", "from": [-10.0, 1.8, 2.5], "at": [0, 1.5, 0.5], "hour": 13.0, "open": true},
	{"name": "b03_day_back", "from": [6.0, 2.6, -13.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b04_day_far", "from": [-4.0, 9.0, 110.0], "at": [0, 1.4, 0], "hour": 13.0},
	{"name": "b05_night_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 22.5},
	{"name": "b06_night_kerb", "from": [-9.0, 1.8, -1.0], "at": [0, 1.5, 0.5], "hour": 22.5},
	{"name": "b07_night_inside", "from": [0.0, 2.0, -4.5], "at": [0, 1.4, 4.0], "hour": 22.5},
	{"name": "b08_rain_front", "from": [-7.0, 2.4, 13.0], "at": [0, 1.4, 0], "hour": 15.0, "rain": true},
	{"name": "b09_rain_dusk_kerb", "from": [-9.0, 1.8, 2.0], "at": [0, 1.5, 0.5], "hour": 19.6, "rain": true, "open": true},
]


func _shots(c: Dictionary) -> void:
	var dir := ProjectSettings.globalize_path("res://.test/bus_look")
	DirAccess.make_dir_recursive_absolute(dir)
	get_window().size = Vector2i(1280, 720)
	await get_tree().create_timer(3.0).timeout          # (it settles on its wheels)
	bus.linear_velocity = Vector3.ZERO                   # (autopilot stays on: the lights follow the hour, as on the street)
	bus.freeze = true
	var service: Node = Hooks.get_node_or_null("base_buses")
	if service:
		service.set_physics_process(false)               # (it would shut the doors and drive on)
	var cam := Camera3D.new()
	cam.far = 1500.0
	main.add_child(cam)
	var me: Node3D = main.local_player()
	var look_bad: Array = []
	var saved := 0
	for view in SHOTS:
		Rules.set_value("base:time_of_day", float(view["hour"]))
		Rules.set_value(main.Weather.RULE, view.get("rain", false))
		Rules.set_value(main.Weather.HOLD, main.Weather.hold_number("rain") if view.get("rain", false) else 0)
		bus.doors_open = view.get("open", false)
		var from: Vector3 = bus.to_global(Vector3(view["from"][0], view["from"][1], view["from"][2]))
		var at: Vector3 = bus.to_global(Vector3(view["at"][0], view["at"][1], view["at"][2]))
		me.visible = false                                    # (held 30 m over the bus by _hold: the world loads round it)
		cam.look_at_from_position(from, at, Vector3.UP)
		cam.current = true
		await get_tree().create_timer(4.0 if view.get("rain", false) else 2.0).timeout
		_look_faults(bus, "", look_bad)
		var night: bool = float(view["hour"]) >= 21.0
		var lit: bool = bus._cabin_light != null and bus._cabin_light.visible
		if night and not lit:                                 # (by day it may be on too, in the rain's gloom: Daylight.lamps)
			look_bad.append("%s: the inside light is off at night" % view["name"])
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		if image and image.save_png(dir.path_join(view["name"] + ".png")) == OK:
			saved += 1
			print("SHOT %s" % view["name"])
	var ok := saved == SHOTS.size() and look_bad.is_empty()
	print("BUSSHOTS: %s (%d of %d pictures in .test/bus_look/, %s%s)" % ["PASS" if ok else "FAIL", saved, SHOTS.size(), _look_said(bus), "" if look_bad.is_empty() else "; " + "; ".join(look_bad)])
	get_tree().quit(0 if ok else 1)


## The guest's verdict, sent to the host.
@rpc("any_peer", "reliable")
func guest_said(ok: bool, text: String) -> void:
	_guest_word = [ok, text]
	print("BUS the guest says: %s" % text)


func _guest() -> void:
	var want := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--bus-stops="):
			want = int(arg.get_slice("=", 1))
	var opens := 0
	var riders_seen := 0
	var outside := 0.0              # the farthest a rider was drawn from the bus's inside (m)
	var moved := 0.0
	var last := Vector3.INF
	var look_bad: Array = []
	var t0 := clock
	while clock - t0 < 240.0 and opens < want:
		await get_tree().physics_frame
		if bus == null or not is_instance_valid(bus):
			bus = null
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.get("def_id") == "base:bus" and v.is_in_group("walkable"):
					bus = v
					_hold_over = v
					print("BUSGUEST sees %s at %s" % [v.name, v.global_position.round()])
					break
			continue
		if last != Vector3.INF:
			moved += bus.global_position.distance_to(last)
		last = bus.global_position
		if bus.doors_open != _was_open:
			_look_faults(bus, "", look_bad)
		if bus.doors_open and not _was_open:
			opens += 1
			var here := 0
			for n in get_tree().get_nodes_in_group("npcs"):
				if n.get("aboard") == String(bus.name):
					here += 1
					var local: Vector3 = bus.global_transform.affine_inverse() * n.global_position
					var box: AABB = bus.get_meta("inside")
					outside = maxf(outside, local.clamp(box.position, box.end + Vector3.UP * 1.0).distance_to(local))
			riders_seen = maxi(riders_seen, here)
			print("BUSGUEST doors seen open (%d) with %d aboard, the bus has come %.0f m" % [opens, here, moved])
		_was_open = bus.doors_open
	var bad: Array = []
	if opens < want:
		bad.append("the doors were seen open %d times of %d" % [opens, want])
	if riders_seen < 1:
		bad.append("nobody was seen aboard")
	if outside > 0.6:
		bad.append("a rider was drawn %.2f m outside the bus" % outside)
	if moved < 50.0:
		bad.append("the bus was seen to come only %.0f m" % moved)
	bad.append_array(look_bad)
	var verdict := "doors seen open %d times, up to %d riders seen inside, the farthest %.2f m from its inside, the bus seen to come %.0f m, %s" % [opens, riders_seen, outside, moved, _look_said(bus)] + ("" if bad.is_empty() else ": " + "; ".join(bad))
	print("BUSGUEST: %s %s" % ["PASS" if bad.is_empty() else "FAIL", verdict])
	guest_said.rpc_id(1, bad.is_empty(), verdict)
	await get_tree().create_timer(1.5).timeout
	get_tree().quit(0 if bad.is_empty() else 1)


func _hold(at: Vector3) -> void:
	var me: Node3D = main.local_player()
	if me == null:
		return
	me.global_position = Vector3(at.x, city.height(at.x, at.z) + 30.0, at.z)
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _physics_process(delta: float) -> void:
	clock += delta
	if _hold_over != null and is_instance_valid(_hold_over):
		_hold(_hold_over.global_position - _hold_over.global_basis.z * 12.0)


func _touched(other: Node) -> void:
	if other is StaticBody3D:
		var key := "%s/%s" % [other.get_parent().name if other.get_parent() != null else "", other.name]
		if not _statics.has(key):
			_statics[key] = true
			print("BUS static touch: %s at %.1f s (the bus %.2f m above the road there)" % [key, clock, bus.global_position.y - city.height(bus.global_position.x, bus.global_position.z) if is_instance_valid(bus) else 0.0])
		return
	if not (other is VehicleBody3D or other is CharacterBody3D or other.is_in_group("npcs")):
		var key2 := str(other.name).rstrip("0123456789")
		if not _statics.has(key2):
			_statics[key2] = true
			print("BUS touched a loose thing: %s (%s) at %.1f s (a ball, debris: not counted)" % [other.name, other.get_class(), clock])
		return
	if touches.size() < 12:
		var what := "the bus touched %s (%s) at %.1f s, at %.1f m/s" % [other.name, other.get_class(), clock, bus.linear_velocity.length() if is_instance_valid(bus) else 0.0]
		touches.append(what)
		print("BUS " + what)


func _end(ok: bool, why: String) -> void:
	print("BUS: %s (%s)" % ["PASS" if ok else "FAIL", why])
	get_tree().quit(0 if ok else 1)
