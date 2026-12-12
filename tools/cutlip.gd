extends Node
## Check: traffic, the bus and a rider by the ditch line's cut and mouth (item 268, walaby's photos,
## 2026-12-08: at night the bus tipped onto two wheels beside a police car and a sedan nose-to-tail on
## the cut's lip; at the tunnel mouth a sedan hung tilted in the air and another sat on the retaining
## wall's edge; on the train the player lay face-down on the floor).
##     -- --host --cutlip --map=base:region --port=24611      (needs no window; about four minutes)
## What was found: the town street from junction (-1, 1) to (-2, 1) (z = 50, x -150 to -250) runs past
## the ditch line's mouth, and the metro cut lies in its north (eastbound) lane: the land falls from
## 7 m to the cut's floor at 0.5 m between x -235 and -210, at x -215 to the street's middle line.
## Traffic and the bus drove it; a wheel over the lip tips a car, and the bus with it. The city then
## found the street broken and kept traffic off it; since Iteration 620 (item 461) the portal is moved
## off the street (the box runs on under it, with a fill), so the street is whole again and driven.
## Verdicts:
##   found    the street is whole (core/city.gd road_broken finds no sheer drop in its carriageway),
##            and no more than BROKEN_MOST stretches on the whole map are broken (the rest drive)
##   traffic  with Traffic 40 and Buses 3, for WATCH s with the player by the mouth, and with a sedan and
##            a bus sent from the west along the street: traffic drives the street, none more than
##            1.5 m below its road, none tipped past 35 degrees; at least 10 cars seen, and one sent
##            one at least driven past the junction
##   bus      no bus route (mods/base/scripts/buses.gd) runs along a broken street
##   ride     a player riding the ditch line's train through its mouth (from RIDE s before to RIDE s
##            after) is aboard at least 95 % of the time, never falls, lands, swims or bails, is never
##            hurt, never dies and never lies down (the body's tilt under 0.3 rad), and passes within
##            20 m of the mouth
## Made faults, each of which must fail:
##     --cutlip-break=ride   the player is never counted aboard (core/aboard.gd off): ride FAILS
## Ends with CUTLIP: PASS or CUTLIP: FAIL.

const Aboard := preload("res://core/aboard.gd")

const BROKEN := [Vector2i(-1, 1), Vector2i(-2, 1)]
const WEST := Vector2i(-3, 1)
const MOUTH := Vector2(-216.93, 56.78)      # the ditch line's place 54 (mods/base/maps/region.json), where it goes under
const BROKEN_MOST := 12
const WATCH := 100.0
const RIDE := 40.0

var main: Node
var ambient: Node
var city: Node
var failed: Array = []
var said := 0
var watching := false
var riding := false
var events := {}
var seen := {}
var frames := 0
var on_broken := 0
var sent: Array = []        # the sedan and the bus sent towards the broken street
var passed := {}            # sent node -> true once it has gone past (-2, 1)
var ride := {"frames": 0, "aboard": 0, "stances": {}, "hurt": 0.0, "dead": false, "tilt": 0.0, "near": INF}
var hp0 := 0.0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	city = main.city
	ambient = Hooks.get_node("base_ambient")
	if OS.get_cmdline_user_args().has("--cutlip-break=ride"):
		Aboard.off = true

	# found
	var broken: Array = []
	for seg in city.road_segments():
		if city.road_broken(seg[0], seg[1]):
			broken.append("%s-%s at %s" % [seg[0], seg[1], city._find_drop(seg[0], seg[1]).round()])
	var the_street: bool = city.road_broken(BROKEN[0], BROKEN[1])
	_verdict("found", not the_street and broken.size() <= BROKEN_MOST,
		"the street %s-%s broken (whole since Iteration 620): %s; %d broken stretches on the map of %d: %s" % [BROKEN[0], BROKEN[1], the_street, broken.size(), city.road_segments().size(), broken])

	# traffic
	Rules.set_value("base:traffic", 40)
	Rules.set_value("base:buses", 3)
	var me: Node3D = main.local_player()
	var at := Vector3(-240.0, 0.0, 30.0)
	me.global_position = Vector3(at.x, float(city.height(at.x, at.z)) + 1.0, at.z)
	await get_tree().create_timer(8.0).timeout
	_send("base:sedan", 0.7)
	_send("base:bus", 0.3)
	watching = true
	await get_tree().create_timer(WATCH).timeout
	watching = false
	var low_tip: Array = events.values()
	_verdict("traffic", on_broken > 0 and low_tip.is_empty() and seen.size() >= 10 and sent.size() == 2 and passed.size() >= 1,
		"%d frames, %d cars seen, %d car-frames on the street by the mouth, %d low or tipped%s; sent %d, past the junction %d" % [frames, seen.size(), on_broken, low_tip.size(), (": " + "; ".join(low_tip.slice(0, 8))) if not low_tip.is_empty() else "", sent.size(), passed.size()])

	# bus
	var bad_legs: Array = []
	var buses: Node = Hooks.get_node_or_null("base_buses")
	var routes: Array = buses.routes if buses != null else []
	for r: Dictionary in routes:
		var path: Array = r.get("path", [])
		for i in path.size():
			if city.road_broken(path[i], path[(i + 1) % path.size()]):
				bad_legs.append("%s: %s-%s" % [r.get("id", "?"), path[i], path[(i + 1) % path.size()]])
	_verdict("bus", not routes.is_empty() and bad_legs.is_empty(), "%d routes; legs along a broken street: %s" % [routes.size(), bad_legs])

	# ride
	await _ride()
	_verdict("ride", int(ride["frames"]) > 60 and float(ride["aboard"]) >= 0.95 * float(ride["frames"]) and ride["stances"].is_empty() and float(ride["hurt"]) < 0.01 \
			and not ride["dead"] and float(ride["tilt"]) < 0.3 and float(ride["near"]) < 20.0,
		"%d frames, aboard %d, stances %s, health lost %.1f, dead %s, most tilt %.2f rad, nearest the mouth %.1f m" % [ride["frames"], ride["aboard"], ride["stances"], ride["hurt"], ride["dead"], ride["tilt"], ride["near"]])

	print("CUTLIP: %s (%d verdicts)" % ["PASS" if failed.is_empty() and said == 4 else "FAIL " + ", ".join(failed), said])
	get_tree().quit()


## A car of `kind` on the street west of the one by the mouth, heading east into (-2, 1), told to go on
## along that street if the traffic's own choices there allow it (they did not while it was broken).
func _send(kind: String, share: float) -> void:
	var a: Vector2i = WEST
	var b: Vector2i = BROKEN[1]
	var flat: Vector3 = (city.corner_pos(b) - city.corner_pos(a)) * Vector3(1, 0, 1)
	var dir := flat.normalized()
	var spot: Vector3 = Vector3(1, 0, 1) * city.corner_pos(a) + flat * share + ambient._right(dir) * ambient._lane_off(city, a, b, 0)
	var p := Vector3(spot.x, city.road_height(a, b, spot.x, spot.z) + 0.1, spot.z)
	var node: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(-dir, Vector3.UP), p), "transient": true})
	if node == null:
		print("CUTLIP: could not send a %s" % kind)
		return
	node.autopilot = true
	node.linear_velocity = dir * ambient.CAR_STARTS_AT
	var choices: Array = ambient._choices(city, a, b)
	var nxt: Vector2i = BROKEN[0] if choices.has(BROKEN[0]) else ambient._pick_next(city, a, b)
	var c := {"node": node, "a": a, "b": b, "next": nxt, "from": p, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	c.merge(ambient._new_driver(node))
	ambient.cars.append(c)
	sent.append(node)
	print("CUTLIP: sent a %s at %s, on at (-2, 1) to %s (the traffic's choices there %s)" % [kind, p.round(), nxt, choices])


## Board the ditch line's train RIDE s before its first car is nearest the mouth, and ride to RIDE s after.
func _ride() -> void:
	var trains: Node = main.trains
	var me: Node3D = main.local_player()
	var line := "ditch_line"
	if not trains.circuits.has(line):
		print("CUTLIP: no %s circuit (%s)" % [line, trains.circuits.keys()])
		return
	var n := 0
	var t0: float = trains.now() + 20.0 + RIDE
	var best_t := -1.0
	var best_d := INF
	var t := t0
	while t < t0 + float(trains.circuits[line]["period"]) and best_t < 0.0:      # (the first train of any to pass within 10 m of the mouth, moving)
		for k in int(trains.circuits[line]["n"]):
			var at: Dictionary = trains.train_at(line, k, t)
			var o: Vector3 = trains.car_transform(line, at, 0).origin
			var d := Vector2(o.x, o.z).distance_to(MOUTH)
			if d < 10.0 and absf(float(at["v"])) > 3.0:
				best_d = d
				best_t = t
				n = k
				break
		t += 0.5
	if best_t < 0.0:
		print("CUTLIP: the train never passes the mouth moving")
		return
	print("CUTLIP: riding %s train %d, nearest the mouth (%.1f m) at %.0f s from now" % [line, n, best_d, best_t - trains.now()])
	var board_t := best_t - RIDE
	var name0 := "Train_%s_%d_0" % [line, n]
	while trains.now() < board_t or Aboard.find(get_tree(), name0) == null:
		var at: Dictionary = trains.train_at(line, n, maxf(trains.now(), board_t))
		_put(me, trains.car_transform(line, at, 0).origin + Vector3.UP * 8.0, 0.0)
		await get_tree().physics_frame
		if trains.now() > board_t + 30.0:
			print("CUTLIP: the train's car never came")
			return
	var b0: Node3D = Aboard.find(get_tree(), name0)
	var box: AABB = b0.get_meta("inside")
	_put(me, b0.global_transform * Vector3(0.0, box.position.y + 0.05, box.get_center().z), Aboard.yaw_of(b0.global_basis))
	me._aboard_state["body"] = b0          # (riding it, as one who boarded at a station: carried from this step)
	me._aboard_state["prev"] = b0.global_transform
	me._aboard_state["v"] = Vector3.ZERO
	hp0 = float(main.combat.health_of(me.peer_id))
	riding = true
	while trains.now() < best_t + RIDE:
		await get_tree().physics_frame
	riding = false


func _put(me: Node3D, at: Vector3, yaw: float) -> void:
	me.global_position = at
	me.rotation.y = yaw
	me.velocity = Vector3.ZERO
	me._ride_v = Vector3.ZERO
	me._aboard_state.erase("body")
	me._aboard_state.erase("v_seen")


func _physics_process(_delta: float) -> void:
	if riding:
		var me: Node3D = main.local_player()
		ride["frames"] += 1
		if str(me.aboard) != "":
			ride["aboard"] += 1
		if me.stance in ["fall", "land", "swim", "dive", "bail"]:
			ride["stances"][me.stance] = int(ride["stances"].get(me.stance, 0)) + 1
		ride["hurt"] = maxf(float(ride["hurt"]), hp0 - float(main.combat.health_of(me.peer_id)))
		ride["dead"] = ride["dead"] or me.dead
		ride["tilt"] = maxf(float(ride["tilt"]), absf(me.body_mesh.rotation.x))
		ride["near"] = minf(float(ride["near"]), Vector2(me.global_position.x, me.global_position.z).distance_to(MOUTH))
	if not watching:
		return
	frames += 1
	var pl: Node3D = main.local_player()
	pl.velocity = Vector3.ZERO
	var by_node := {}
	for c in ambient.cars:
		by_node[c["node"]] = c
	for v in sent:
		if is_instance_valid(v) and by_node.has(v) and by_node[v]["a"] == BROKEN[1]:
			passed[v] = true
	for v in by_node:
		if not is_instance_valid(v) or not (v is RigidBody3D) or not v.autopilot:
			continue
		var c: Dictionary = by_node[v]
		seen[v.get_instance_id()] = true
		var p: Vector3 = v.global_position
		var key := "%d" % v.get_instance_id()
		var ab := [c["a"], c["b"]]
		if ab == BROKEN or ab == [BROKEN[1], BROKEN[0]]:
			on_broken += 1
		var up: Vector3 = v.global_transform.basis.y
		if up.y < cos(deg_to_rad(35.0)) and not events.has(key + "t"):
			events[key + "t"] = "%s tipped at %s (up %.2f, on %s-%s)" % [v.def_id, p.round(), up.y, c["a"], c["b"]]
		var road: float = ambient._road_y(city, c, p)
		if p.y - road < -1.5 and not events.has(key + "l"):
			events[key + "l"] = "%s %.1f m below its road at %s (on %s-%s)" % [v.def_id, road - p.y, p.round(), c["a"], c["b"]]


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("CUTLIP: %s %s: %s" % [what, "PASS" if ok else "FAIL", text])
