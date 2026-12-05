extends Node
## Development tool: what does the OTHER machine see?
##     powershell -File tools/pair.ps1
## runs two copies of the game. The host (no window) puts its player on a stage and takes
## it through a list of steps: out with each gun, look up, look down, fire, fists, lose
## an arm, die, come back, set someone who hits back on the guest, drive past. The guest
## (with a window) stands beside it, and at
## each step takes a picture of the host's player and measures what it has been shown:
## which weapon, whether a model is in the hand, which way it points, whether the body is
## limp, what is missing. The guest also holds a gun and looks up itself, and the host
## reports back what it sees of that, so both directions are checked.
##     -- --host --stage                 the host's half (pair.ps1 starts it without a window)
##     -- --join=127.0.0.1 --watch       the guest's half (needs a window)
## The host announces each step through Net.share("stage", ...), so nothing depends on
## the two copies keeping time. Pictures go to .test/watch/. Ends with WATCH: PASS or FAIL.

const Look := preload("res://core/look.gd")
const STAGE_AT := Vector3(2.2, 0.1, 10.0)
const BUSY_AT := Vector3(38.0, 1.0, 38.0)      # on the pavement at a corner, looking down two streets

var main: Node
var failed := 0
var _steps: Array = []           # the guest's queue of steps announced and not yet looked at
var _done := false
var _car: Node3D                 # the car the host's player drives in the last step
var _fighter: Node3D             # someone who hits back, set on the guest in the step "fight"


# ------------------------------------------------------------------ the host's half

func stage(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value("base:respawn_time", 2.0)
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await get_tree().create_timer(0.25).timeout
		waited += 0.25
	if main.players.get_child_count() < 2:
		print("STAGE nobody joined")
		get_tree().quit()
		return
	var me: Node3D = main.local_player()
	var guest: Node3D = null
	for p in main.players.get_children():
		if p != me:
			guest = p
	me.position = main.ground(STAGE_AT)
	me.rotation.y = 0.0
	me.pitch = 0.0
	guest.teleport.rpc_id(guest.peer_id, main.ground(STAGE_AT + Vector3(3.4, 0.0, 1.2)))
	main.city.refresh()
	await get_tree().create_timer(4.0).timeout
	var combat: Node = main.combat
	var ahead := Vector3(0, 1.4, -40)
	Hooks.on("npc_struck", func(info):        # each blow of the fight step, for the log
		var them: Node3D = info.entity
		var q := PhysicsRayQueryParameters3D.create(them.global_position + Vector3.UP * 0.4, guest.global_position + Vector3.UP * 0.3)
		q.exclude = [them.get_rid()]
		var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
		print("STAGE blow: hits %d; they are at %s, the guest at %s (layer %d); between them: %s; the guest's health %.0f" % [
			info.hits, them.global_position, guest.global_position, guest.collision_layer, hit.collider.name if hit else "nothing", combat.health_of(guest.peer_id)]))
	var steps := [
		["pistol", func(): me.weapon = "base:pistol"],
		["pistol_up", func(): me.pitch = 0.6],
		["shotgun_down", func():
			me.weapon = "base:shotgun"
			me.pitch = -0.5],
		["smg_level", func():
			me.weapon = "base:smg"
			me.pitch = 0.0],
		["smg_firing", func(): pass],                # (the shots are fired while the guest looks: see below)
		["fists", func(): me.weapon = "base:fists"],
		["hands", func(): me.weapon = ""],
		["arm_off", func():
			me.weapon = "base:pistol"
			await get_tree().create_timer(0.5).timeout
			for n in 3:
				combat.damage(me, 20.0, 0, {"at": me.global_position + Vector3(0.27, 1.0, 0.0), "part": "forearm_r", "sever": true})],
		["dead", func():
			combat.heal(me.peer_id)
			combat.damage(me, 500.0, 0, {})],
		["back", func():
			await get_tree().create_timer(3.0).timeout       # the respawn rule is two seconds
			me.position = main.ground(STAGE_AT)
			me.rotation.y = 0.0
			me.weapon = "base:shotgun"],
		["fight", func():
			# Someone who hits back is set on the guest: they run at them and hit them.
			me.weapon = ""
			var from: Vector3 = main.ground(Vector3(guest.global_position.x, 1.0, guest.global_position.z + 5.0))
			_fighter = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), from), "path": [from], "transient": true, "fighter": true})
			await get_tree().create_timer(0.5).timeout
			_fighter._provoked(guest.peer_id, {"weapon": combat.bare})
			await get_tree().create_timer(2.0).timeout],
		["fight_over", func():
			if is_instance_valid(_fighter):
				_fighter.queue_free()
			combat.heal(guest.peer_id)],
		["busy", func():
			me.weapon = ""
			me.position = main.ground(BUSY_AT)
			me.rotation.y = PI * 0.25
			guest.teleport.rpc_id(guest.peer_id, main.ground(BUSY_AT + Vector3(2.5, 0.0, 1.0)))
			main.city.refresh()
			Rules.set_value("base:pedestrians", 40)
			Rules.set_value("base:traffic", 12)
			await get_tree().create_timer(14.0).timeout],
		["driving", func():
			Rules.set_value("base:pedestrians", 0)
			Rules.set_value("base:traffic", 0)
			me.weapon = ""
			_car = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis.looking_at(Vector3(0, 0, 1), Vector3.UP), main.ground(Vector3(-3.5, 0.5, 30.0))), "color": "#b03a2e", "transient": true})
			await get_tree().create_timer(0.5).timeout
			me.position = _car.global_position + Vector3(2.0, 0.5, 0.0)
			me.pending_vehicle = _car
			_car.request_enter()
			await get_tree().create_timer(0.6).timeout
			me.auto_drive = Vector3(0.7, 0.0, 0.0)],
		["flying", func():
			# The host's player leaves the car for a light aircraft out on the runway, and sits
			# in it with the engine run up against the brakes and the controls held over (half
			# throttle, stick half back and half to the left): what does a guest see and hear of it?
			me.auto_drive = null
			me._use()
			await get_tree().create_timer(0.6).timeout
			var at: Vector3 = main.ground(Vector3(1700.0, 0.6, -400.0))
			me.position = at + Vector3(0.0, 0.5, 4.0)
			guest.teleport.rpc_id(guest.peer_id, main.ground(Vector3(1708.0, 0.2, -391.0)))
			main.city.refresh()
			await get_tree().create_timer(3.0).timeout
			_car = main.spawn_entity({"id": "base:plane", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), at), "transient": true})
			await get_tree().create_timer(1.5).timeout
			me.pending_vehicle = _car
			_car.request_enter()
			await get_tree().create_timer(0.6).timeout
			me.auto_drive = Vector4(0.5, 0.5, 1.0, 0.5)
			await get_tree().create_timer(2.0).timeout],
	]
	for i in steps.size():
		var step: Array = steps[i]
		printerr("STAGE step %s begins" % step[0])      # in the error log, so an error can be placed
		await step[1].call()
		printerr("STAGE step %s set up" % step[0])
		await get_tree().create_timer(0.5).timeout
		var sees := {"weapon": guest.weapon, "pitch": guest.pitch, "at": guest.global_position}
		var told := {"n": i, "name": step[0], "weapon": me.weapon, "pitch": me.pitch, "dead": me.dead, "in_car": me.in_car,
			"lost": combat.lost_of(me.peer_id), "at": me.global_position, "car_at": _car.global_position if _car else Vector3.ZERO, "sees": sees}
		if step[0] == "fight":
			told["fighter"] = str(_fighter.name)
			told["blows"] = _fighter.strikes
			told["guest_health"] = combat.health_of(guest.peer_id)
		if step[0] == "busy":            # who is about, and where a few of them are, for the guest to compare
			var who := {}
			var people := 0
			for n in get_tree().get_nodes_in_group("npcs"):
				if not n.dead:
					people += 1
					if who.size() < 8:
						who[str(n.name)] = n.global_position
			told["people"] = people
			told["cars"] = get_tree().get_nodes_in_group("vehicles").size()
			told["who"] = who
		print("STAGE %d %s: %s" % [i, step[0], told])
		Net.share("stage", told)
		if step[0] == "smg_firing":
			for n in 12:
				await get_tree().create_timer(0.1).timeout
				combat.shoot("base:smg", me.global_position + Vector3.UP * 1.4, me.global_position + ahead, me.peer_id, [me.get_rid()])
		await get_tree().create_timer(9.0 if step[0] == "busy" else 2.2).timeout
	Net.share("stage", {"n": steps.size(), "name": "done"})
	await get_tree().create_timer(3.0).timeout
	print("STAGE done")
	get_tree().quit()


# ------------------------------------------------------------------ the guest's half

func watch(m: Node) -> void:
	main = m
	get_window().size = Vector2i(1280, 720)
	var dir := ProjectSettings.globalize_path("res://.test/watch")
	DirAccess.make_dir_recursive_absolute(dir)
	var waited := 0.0
	while (not main.in_game or main.local_player() == null or main.players.get_child_count() < 2) and waited < 60.0:
		await get_tree().create_timer(0.25).timeout
		waited += 0.25
	var me: Node3D = main.local_player()
	if me == null:
		print("WATCH never got into the game")
		print("WATCH: FAIL")
		get_tree().quit()
		return
	var host: Node3D = main.players.get_node_or_null("1")
	me.weapon = "base:smg"            # for the host to see
	me.pitch = 0.45
	me.set_process_unhandled_input(false)      # the real mouse, moved across this window, would turn this player's head
	var cam := Camera3D.new()
	cam.fov = 45.0
	cam.far = 2000.0
	main.add_child(cam)
	cam.current = true
	Net.shared_changed.connect(func(key: String, value):
		if key == "stage":
			_steps.append(value))
	if Net.shared.has("stage"):
		_steps.append(Net.shared["stage"])
	var combat: Node = main.combat
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)      # measure what the game can do, not what the screen shows
	var frames_first := Engine.get_frames_drawn()
	var began := Time.get_ticks_msec()
	var last_sees := {}
	var car_first := Vector3.INF
	var idle := 0.0
	while not _done and idle < 60.0:
		await get_tree().process_frame
		idle += get_process_delta_time()
		if is_instance_valid(host):
			var at: Vector3 = host.global_position
			cam.look_at_from_position(at + Vector3(2.4, 1.5, -3.2), at + Vector3(0.0, 1.15, -0.2), Vector3.UP)
		if _steps.is_empty():
			continue
		idle = 0.0
		var step: Dictionary = _steps.pop_front()
		var what := str(step["name"])
		if what == "done":
			_done = true
			break
		last_sees = step.get("sees", {})
		var seen_before: int = combat.stats["seen"]
		await get_tree().create_timer(1.0).timeout
		if what == "busy":            # from behind the host's player, over the junction and down its streets
			cam.look_at_from_position(host.global_position + Vector3(-3.0, 3.2, -3.0), host.global_position + Vector3(14.0, 0.3, 14.0), Vector3.UP)
		if what == "driving":         # stand back for a moving car
			cam.look_at_from_position(host.global_position + Vector3(7.0, 3.5, -9.0), host.global_position, Vector3.UP)
		if what == "flying":          # ...and further for an aircraft: from ahead of its left wing
			cam.look_at_from_position(host.global_position + Vector3(9.0, 2.6, -8.0), host.global_position + Vector3(0.0, 0.4, 0.0), Vector3.UP)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s.png" % [int(step["n"]), what]))
		# --- what this machine has been shown of the host's player ---
		var def: Dictionary = combat.weapons.get(host.weapon, {})
		var gun: Node3D = host._gun if is_instance_valid(host._gun) else null
		var rise := 0.0
		var ahead := Vector3.ZERO
		if gun != null and gun.is_inside_tree():
			var way: Vector3 = host.global_basis.inverse() * gun.global_basis.z
			rise = asin(clampf(way.y, -1.0, 1.0))
			ahead = host.global_transform.affine_inverse() * host.muzzle()
		print("WATCH %s: weapon '%s', pose '%s', in hand %s, the gun points %.2f (told %.2f), muzzle %.2f m ahead; dead %s, limp %s, lost %s, in car %s, body shown %s" % [
			what, host.weapon, host.figure.pose if host.figure else "?", gun != null, rise, float(step["pitch"]), -ahead.z,
			host.dead, host.figure.limp if host.figure else false, host.figure.cuts if host.figure else [], host.in_car, host.body_mesh.visible])
		_say(host.weapon == str(step["weapon"]), "%s: the weapon the host says (%s)" % [what, step["weapon"]])
		_say(host.global_position.distance_to(step["at"]) < (30.0 if what == "driving" else (3.0 if what == "flying" else 1.0)), "%s: the host's player is where the host says" % what)
		match what:
			"pistol", "pistol_up", "shotgun_down", "smg_level", "back":
				_say(gun != null and host.figure != null and is_same(host.figure.held, gun), "%s: the gun's model is in the hand" % what)
				_say(host.figure != null and host.figure.pose == str(def.get("pose", "")), "%s: the body takes the weapon's pose (%s)" % [what, def.get("pose", "")])
				_say(absf(rise - float(step["pitch"])) < 0.08, "%s: the gun points as far up or down as the host looks (%.2f, told %.2f)" % [what, rise, float(step["pitch"])])
				_say(ahead.z < -0.4 and absf(ahead.x) < 0.4, "%s: the muzzle is out in front" % what)
			"smg_firing":
				await get_tree().create_timer(1.0).timeout
				var shots: int = combat.stats["seen"] - seen_before
				_say(shots >= 8, "smg_firing: the shots are shown here (%d)" % shots)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s_b.png" % [int(step["n"]), what]))
			"fists":
				_say(gun == null and host.figure.pose == "guard", "fists: nothing in the hand, fists up")
			"hands":
				_say(gun == null and host.figure.pose == "", "hands: nothing in the hand, arms down")
			"fight":
				# Someone the host set on this player: seen here with fists up and swinging, and felt.
				var them: Node3D = main.entities.get_node_or_null(str(step.get("fighter", "")))
				var guard_seen := false
				var swing_seen := false
				var t := 0.0
				# At least 0.7 s, and up to 1.5 s for a swing: blows come 0.54 to 1.46 s apart (the
				# fighter's temper and a throw of the dice), and a swing shows for 0.18 s, so 0.7 s
				# alone could fall between two blows. (The host moves on 2 s after it spoke.)
				while (t < 0.7 or (t < 1.5 and not swing_seen)) and them != null and is_instance_valid(them):
					await get_tree().process_frame
					t += get_process_delta_time()
					guard_seen = guard_seen or (them.guard and them.figure.pose == "guard")
					swing_seen = swing_seen or them.figure.pose == "punch"
					cam.look_at_from_position(me.global_position + Vector3(3.2, 1.2, 2.6), me.global_position + Vector3(0.0, 0.2, 0.6), Vector3.UP)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s_b.png" % [int(step["n"]), what]))
				var ok_them: bool = them != null and is_instance_valid(them)
				var apart: float = them.global_position.distance_to(me.global_position) if ok_them else 99.0
				var blows_here: int = them.strikes if ok_them else -1
				var mine: float = combat.health_of(me.peer_id)
				print("WATCH fight: %s is %.1f m from this player, fists up seen %s, a swing seen %s, %d blows here (%d there a moment ago); this player's health %.0f here (%.0f there a moment ago), blows shown here %d" % [
					step.get("fighter", "?"), apart, guard_seen, swing_seen, blows_here, int(step.get("blows", -1)), mine, float(step.get("guest_health", -1.0)), combat.stats["seen"] - seen_before])
				_say(ok_them and apart < 2.6, "fight: the one the host set on this player is here and has come up to it (%.1f m)" % apart)
				_say(guard_seen and swing_seen, "fight: seen here with fists up, and swinging")
				_say(blows_here >= int(step.get("blows", 99)) and blows_here >= 2, "fight: the blows are counted here as the host counts them")
				_say(mine < 100.0 and mine <= float(step.get("guest_health", 0.0)) and not me.dead, "fight: this player's health goes down here (%.0f)" % mine)
				_say(combat.stats["seen"] - seen_before >= 1, "fight: each blow is shown and heard here (%d)" % (combat.stats["seen"] - seen_before))
				var hv: Node = main.hurt_view
				var felt_off: float = hv.last["from"].distance_to(them.global_position) if ok_them and hv.last.has("from") else 99.0
				print("WATCH fight: hurts felt here %d (%d with a sound), the last %d ms ago from %.1f m off where they stand, side %s" % [
					hv.stats["felt"], hv.stats["sounds"], Time.get_ticks_msec() - int(hv.last.get("at", 0)), felt_off, hv.last.get("side", "?")])
				_say(int(hv.stats["felt"]) >= 1 and hv.last.get("known", false) and felt_off < 3.0 and Time.get_ticks_msec() - int(hv.last.get("at", 0)) < 3000 and int(hv.stats["sounds"]) >= 1,
					"fight: this player is told it was hurt, and where from (%d times, the last from %.1f m off where they stand)" % [hv.stats["felt"], felt_off])
			"fight_over":
				var up: Array = []
				for e in main.entities.get_children():
					if e.get("guard") == true:
						up.append(str(e.name))
				_say(up.is_empty() and is_equal_approx(combat.health_of(me.peer_id), combat.max_health()), "fight_over: nobody has their fists up, and this player is whole again (%s, %.0f)" % [up, combat.health_of(me.peer_id)])
			"arm_off":
				_say(host.figure.cuts.has("forearm_r") and step["lost"].has("forearm_r"), "arm_off: the arm is gone here too (%s)" % [host.figure.cuts])
				_say(host.weapon == "" and (host.figure.held == null), "arm_off: the gun went with it")
			"dead":
				var chest: Node3D = host.figure.parts.get("torso")
				var low: float = chest.global_position.y - main.city.height(chest.global_position.x, chest.global_position.z) if chest else 9.0
				_say(host.dead and host.figure.limp, "dead: the body is limp here")
				_say(low < 0.7, "dead: it is lying down (chest %.2f m off the ground)" % low)
				_say(host.figure.cuts.is_empty() or host.figure.cuts == step["lost"], "dead: missing the same parts as the host says")
			"busy":
				# The same people and cars, in the same places, moving, and how fast this machine draws them.
				var here := {}
				var people := 0
				for n in get_tree().get_nodes_in_group("npcs"):
					if not n.dead:
						people += 1
						here[str(n.name)] = n
				var cars: int = get_tree().get_nodes_in_group("vehicles").size()
				var told_people := int(step.get("people", 0))
				var told_cars := int(step.get("cars", 0))
				_say(told_people >= 30 and absi(people - told_people) <= 5, "busy: the people the host has are here (%d here, %d there)" % [people, told_people])
				_say(told_cars >= 6 and absi(cars - told_cars) <= 3, "busy: and its cars (%d here, %d there)" % [cars, told_cars])
				var driven := 0
				var with_driver := 0
				for v in get_tree().get_nodes_in_group("vehicles"):
					if v.autopilot:
						driven += 1
						if int(v.driver_seen()["who"]) == 0:
							with_driver += 1
				_say(driven >= 5 and with_driver == driven, "busy: every car in traffic has someone at the wheel here (%d of %d)" % [with_driver, driven])
				# The traffic lights: this machine's lamps show what the host's clock says.
				var round_at := int(Net.shared.get("signals", -1))
				var names := ["green", "amber", "red", "red", "red", "red"]
				var should := [names[round_at % 6], names[(round_at + 3) % 6]] if round_at >= 0 else []
				_say(main.city.signals.size() >= 4 and get_tree().get_nodes_in_group("traffic_lights").size() >= 12 and main.city.signals_shown() == should,
					"busy: the traffic lights here show what the host's clock says (%d junctions, %d posts; the clock is at %d, the lamps show %s)" % [
						main.city.signals.size(), get_tree().get_nodes_in_group("traffic_lights").size(), round_at, main.city.signals_shown()])
				var who: Dictionary = step.get("who", {})
				var found := 0
				var worst := 0.0
				for id in who:
					if here.has(id):
						found += 1
						worst = maxf(worst, here[id].global_position.distance_to(who[id]))
				_say(found >= who.size() - 1 and worst < 6.0, "busy: %d of the %d people the host named are here, the furthest %.1f m from where it said a second ago" % [found, who.size(), worst])
				var was := {}
				for id in here:
					was[id] = here[id].global_position
				var f0 := Engine.get_frames_drawn()
				var t0 := Time.get_ticks_msec()
				var slowest := 0.0
				while Time.get_ticks_msec() - t0 < 5000:
					await get_tree().process_frame
					slowest = maxf(slowest, get_process_delta_time())
				var rate: float = (Engine.get_frames_drawn() - f0) / ((Time.get_ticks_msec() - t0) / 1000.0)
				var moved := 0
				var still_here := 0
				for id in here:
					if is_instance_valid(here[id]):
						still_here += 1
						if here[id].global_position.distance_to(was[id]) > 1.0:
							moved += 1
				_say(moved >= int(still_here * 0.7), "busy: they walk here (%d of %d moved in 5 s)" % [moved, still_here])
				print("WATCH busy: %.0f frames a second on the guest with %d people and %d cars about, the slowest frame %.0f ms" % [rate, people, cars, slowest * 1000.0])
				_say(rate >= 30.0, "busy: the guest draws it at %.0f frames a second" % rate)
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s_b.png" % [int(step["n"]), what]))
			"driving":
				var car: Node3D = host.vehicle if host.get("vehicle") != null else null
				for v in get_tree().get_nodes_in_group("vehicles"):
					if v.driver_id == 1:
						car = v
				_say(host.in_car and not host.body_mesh.visible, "driving: the host's player is in a car, body hidden")
				_say(car != null, "driving: a car here has the host as its driver")
				if car != null:
					var seen: Dictionary = car.driver_seen()
					var shirt: String = Look.color_of(host.figure.roles["shirt"]).to_html(false) if host.figure and host.figure.roles.has("shirt") else "?"
					_say(int(seen["who"]) == 1 and seen["colors"].get("shirt", "-") == shirt, "driving: the host's player is seen at the wheel, in its own shirt (%s)" % seen["colors"].get("shirt", "-"))
				if car != null:
					var first: Vector3 = car.global_position
					await get_tree().create_timer(1.5).timeout
					_say(car.global_position.distance_to(first) > 4.0, "driving: the car is moving here (%.1f m in 1.5 s)" % car.global_position.distance_to(first))
					cam.look_at_from_position(car.global_position + Vector3(7.0, 3.5, -9.0), car.global_position, Vector3.UP)
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s_b.png" % [int(step["n"]), what]))
			"flying":
				var craft: Node3D = null
				for v in get_tree().get_nodes_in_group("vehicles"):
					if v.driver_id == 1 and not v.fly.is_empty():
						craft = v
				_say(craft != null and host.in_car and not host.body_mesh.visible, "flying: an aircraft here has the host's player at its controls, body hidden")
				if craft != null:
					var seen: Dictionary = craft.driver_seen()
					_say(int(seen["who"]) == 1, "flying: the host's player is seen in the pilot's seat")
					_say(craft.global_position.distance_to(step["car_at"]) < 3.0, "flying: the aircraft is where the host says (%.2f m off)" % craft.global_position.distance_to(step["car_at"]))
					_say(craft.air_seen == Vector3(2, 2, 2), "flying: the controls the host holds are known here (throttle, pitch and roll in quarters: %s)" % craft.air_seen)
					_say(craft._blurred and is_instance_valid(craft._blur) and craft._blur.visible, "flying: the propeller is drawn as a blur (turning %.0f radians a second)" % craft._prop_speed)
					var turned := {}
					for part_name in ["elevator", "aileron_l", "aileron_r"]:
						var part: Node3D = craft._air_parts[part_name][0]
						var rest: Transform3D = craft._air_parts[part_name][1]
						turned[part_name] = (rest.basis.inverse() * part.transform.basis).get_euler().x
					_say(absf(turned["elevator"] - 0.2) < 0.03 and absf(turned["aileron_l"] - 0.175) < 0.03 and absf(turned["aileron_r"] + 0.175) < 0.03,
						"flying: the elevator is up and the ailerons are over, one up and one down (%.2f, %.2f and %.2f radians)" % [turned["elevator"], turned["aileron_l"], turned["aileron_r"]])
					var voice: Dictionary = main.car_sound.voice_of(craft)
					_say(str(voice.get("set", "")) == "base:plane" and bool(voice.get("engine", false)) and float(voice.get("rpm", 0.0)) > 1200.0 and int(voice.get("gear", 0)) == 0,
						"flying: its engine is heard here, an aircraft's and not a car's (%s, %.0f revs a minute, no gears)" % [voice.get("set", "nothing"), float(voice.get("rpm", 0.0))])
					_say(main.flight_view != null and not main.flight_view.showing, "flying: the flying instruments are not shown to someone who is only watching")
					cam.look_at_from_position(craft.global_position + Vector3(-7.0, 2.2, -6.0), craft.global_position + Vector3(0.0, 1.1, 0.0), Vector3.UP)
					await get_tree().create_timer(0.3).timeout
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png(dir.path_join("watch_%02d_%s_b.png" % [int(step["n"]), what]))
		if what == "back":
			_say(not host.dead and not host.figure.limp and host.figure.cuts.is_empty(), "back: alive, standing and whole again")
	# The other direction: what the host said it sees of this player.
	_say(not last_sees.is_empty() and str(last_sees.get("weapon", "")) == "base:smg", "the host sees this player's weapon (%s)" % last_sees.get("weapon", "?"))
	_say(not last_sees.is_empty() and absf(float(last_sees.get("pitch", -9.0)) - 0.45) < 0.02, "the host sees how far up this player looks (%.2f, really 0.45)" % float(last_sees.get("pitch", -9.0)))
	_say(not last_sees.is_empty() and me.global_position.distance_to(last_sees.get("at", Vector3.INF)) < 1.0, "the host sees where this player stands")
	_say(_done, "the host got to the end of its list")
	print("WATCH %.0f frames a second on the guest over the whole watch" % ((Engine.get_frames_drawn() - frames_first) / maxf(0.001, (Time.get_ticks_msec() - began) / 1000.0)))
	print("WATCH: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("WATCH %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
