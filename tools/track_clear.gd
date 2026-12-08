extends Node
## Check: nobody on the rails (item 208; walaby, playing, 2026-12-07 17:50: "pedestrians are
## spawning in groups in the middle of the train track"). On the region map, with its walkers on:
##     -- --host --trackclear --map=base:region --port=24611
## The host's player is stood beside every ride (core/trains.gd's circuits: the city line, the
## quarry branch) every `STEP` metres along it, in the open and over its tunnels, for `STAY`
## seconds, so that trains, their riders, the walkers and the station police are made and put
## away around it as in play; then the whole run again, so every train has been made and freed
## more than once. Twice a second every person of any kind (the group "npcs") is looked at.
## Verdicts:
##   gauge     no person who is not standing in a train's car that exists is ever within a
##             train's gauge of a track: sideways within the car's half-width (+ a body's
##             half-width) of either leg's track, feet between the rail's floor and the car's roof
##   riders    riders were made and seen (the check saw trains with people aboard)
##   looked    the looks covered every ride (at least one look near each)
## Made fault: --trackclear-break=stash (the host): riders and station police made as before item
## 208 (not transient: a block put to sleep keeps them and brings them back where their car was)
## and nobody clears a rider whose car is gone (core/trains.gd); gauge FAILS.
## --trackclear-quick: the first 300 m only, away to the far end and back (a short look; looked FAILS).
## Ends with TRACKCLEAR: PASS or TRACKCLEAR: FAIL.

const Aboard := preload("res://core/aboard.gd")
const STEP := 120.0
const STAY := 2.0
const BODY := 0.3            # a body's half-width
const FEET := 0.95

var main: Node
var trains: Node
var failed: Array = []
var said := 0
var watching := false
var looks := 0
var aboard_seen := 0
var near_ride := {}          # ride -> looks made near it
var bad := {}                # a person's instance id -> the first word of them on the rails
var bad_looks := 0
var quick := false


func run(m: Node) -> void:
	main = m
	trains = main.trains
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	Rules.set_value("base:pedestrians", maxi(int(Rules.get_value("base:pedestrians", 0)), 30))
	await _until(func(): return not trains.circuits.is_empty(), 60.0)
	if trains.circuits.is_empty():
		print("TRACKCLEAR: FAIL (no line came up)")
		get_tree().quit()
		return
	if "--trackclear-break=stash" in OS.get_cmdline_user_args():
		trains.break_stash = true
	quick = "--trackclear-quick" in OS.get_cmdline_user_args()
	var me: Node3D = main.local_player()
	var rides: Array = trains.circuits.keys()
	print("TRACKCLEAR: rides %s" % [rides])
	watching = true
	for round in 2:
		for ride: String in rides:
			var c: Dictionary = trains.circuits[ride]
			var length := float(c["length"])
			var x := 30.0
			while x < (300.0 if quick else length - 30.0):
				var p: Vector3 = trains.lines.place_at(ride, x)
				var q: Vector3 = trains.lines.place_at(ride, minf(x + 1.0, length))
				var f := Vector2(q.x - p.x, q.z - p.z).normalized()
				var side := Vector3(-f.y, 0.0, f.x) * 14.0
				var at := p + side
				at.y = float(main.city.height(at.x, at.z)) + 0.3
				me.global_position = at
				me.velocity = Vector3.ZERO
				await _wait(STAY)
				near_ride[ride] = int(near_ride.get(ride, 0)) + 1
				x += STEP
		if quick and round == 0:             # (away to the far end and back: every train near the start put away, then made again)
			var far: Vector3 = trains.lines.place_at(rides[0], float(trains.circuits[rides[0]]["length"]) - 40.0)
			far.y = float(main.city.height(far.x, far.z)) + 30.0
			me.global_position = far
			me.velocity = Vector3.ZERO
			await _wait(4.0)
		print("TRACKCLEAR: round %d done, %d looks, %d on the rails so far" % [round + 1, looks, bad.size()])
	watching = false
	_verdict("gauge", bad.is_empty(), "%d looks; %d people seen within a train's gauge of a track (in %d looks)" % [looks, bad.size(), bad_looks])
	var shown := 0
	for id in bad:
		if shown < 12:
			print("TRACKCLEAR:   %s" % bad[id])
		shown += 1
	_verdict("riders", aboard_seen > 0, "%d looks at people standing in a train's car; %d people cleared because their car was gone" % [aboard_seen, trains.stranded_cleared])
	var all_rides := rides.all(func(r): return int(near_ride.get(r, 0)) > 0)
	_verdict("looked", all_rides and looks > 20, "looks near each ride: %s" % [near_ride])
	print("TRACKCLEAR: %s (%d verdicts)" % ["PASS" if failed.is_empty() and said == 3 else "FAIL " + ", ".join(failed), said])
	get_tree().quit()


var _look_in := 0.0
var _was_shown := {}
var events := {}             # "line/n" -> ["made @frame", "freed @frame", ...] (to say why when one is on the rails)

func _physics_process(delta: float) -> void:
	if not watching:
		return
	var f := Engine.get_physics_frames()
	for key in trains.shown:
		if not _was_shown.has(key):
			events[key] = (events.get(key, []) as Array) + ["made @%d" % f]
	for key in _was_shown:
		if not trains.shown.has(key):
			events[key] = (events.get(key, []) as Array) + ["freed @%d" % f]
	_was_shown = trains.shown.duplicate()
	_look_in -= delta
	if _look_in > 0.0:
		return
	_look_in = 0.5
	looks += 1
	var any := false
	for npc in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(npc) or not (npc is Node3D) or npc.is_queued_for_deletion():
			continue
		var on := str(npc.get("aboard")) if npc.get("aboard") != null else ""
		if on.begins_with("Train_") and Aboard.find(get_tree(), on) != null:
			aboard_seen += 1
			continue
		var feet: Vector3 = (npc as Node3D).global_position - Vector3.UP * FEET
		var hit := in_gauge(trains, feet)
		if hit.is_empty():
			continue
		any = true
		var id: int = npc.get_instance_id()
		if not bad.has(id):
			bad[id] = "%s (%s) at %s: %s %.0f m along, %.2f m off its track, feet %.2f m over the rail; aboard '%s', frozen %s, dead %s" % [
				npc.name, npc.get("def_id") if npc.get("def_id") != null else "?", (feet * 10.0).round() / 10.0, hit["ride"], hit["along"], hit["off"], hit["up"], on, npc.get("freeze"), npc.get("dead")]
			print("TRACKCLEAR: on the rails: %s" % bad[id])
			if bad.size() <= 4:
				var named: Node = trains.get_node_or_null(NodePath(on)) if on != "" else null
				var same := []
				for ch in trains.get_children():
					if str(ch.name).begins_with(on.rsplit("_", true, 1)[0]) or str(ch.name).begins_with("@"):
						same.append("%s%s" % [ch.name, "(walkable)" if ch.is_in_group("walkable") else ""])
				print("TRACKCLEAR:   why: child named so: %s; trains' like it: %s; can_process %s, mode %d, physics on %s, parent %s, shown %s" % [named != null, same, npc.can_process(), npc.process_mode, npc.is_physics_processing(), npc.get_parent().name, trains.shown.keys()])
				var held := false
				for k in trains.riders:
					held = held or (trains.riders[k] as Array).has(npc)
				var bits := on.trim_prefix("Train_").rsplit("_", true, 2)
				var rk := "%s/%s" % [bits[0], bits[1]] if bits.size() == 3 else "?"
				print("TRACKCLEAR:   in a train's riders now %s; back from a sleeping block %s; now @%d; that train while watched: %s" % [held, bool(npc.get_meta("data", {}).get("asleep", false)), Engine.get_physics_frames(), events.get(rk, [])])
	if any:
		bad_looks += 1


## {} if `feet` is clear of every ride's trains, else {ride, along, off (from the nearer track),
## up (over the rail's floor)}.
static func in_gauge(tr: Node, feet: Vector3) -> Dictionary:
	for ride: String in tr.circuits:
		var c: Dictionary = tr.circuits[ride]
		var car: Dictionary = c["car"]
		var line: Dictionary = tr.lines._line(ride)
		var run: PackedVector3Array = line["run"]
		var dist: PackedFloat32Array = line["dist"]
		var q := Vector2(feet.x, feet.z)
		var best_d := INF
		var best := {}
		for n in run.size() - 1:
			var a := Vector2(run[n].x, run[n].z)
			var b := Vector2(run[n + 1].x, run[n + 1].z)
			var ab := b - a
			var t := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
			var d := q.distance_to(a + ab * t)
			if d < best_d:
				best_d = d
				var side := signf(ab.cross(q - a))
				best = {"along": dist[n] + (dist[n + 1] - dist[n]) * t, "off": d * (side if side != 0.0 else 1.0), "floor": lerpf(run[n].y, run[n + 1].y, t)}
		if best_d > float(c["apart"]) + float(car["width"]):
			continue
		var along := float(best["along"])
		if along < float(c["a0"]) - 1.0 or along > float(c["a1"]) + 1.0:
			continue                   # (past where the trains run)
		var up := feet.y - float(best["floor"])
		if up < -0.6 or up > float(car["height"]):
			continue
		var reach := float(car["width"]) / 2.0 + BODY
		for leg in ["out", "back"]:
			var off := absf(float(best["off"]) - tr.offset_at(c, leg, along))
			if off < reach:
				return {"ride": ride, "along": along, "off": off, "up": up}
	return {}


func _verdict(what: String, ok: bool, text: String) -> void:
	said += 1
	if not ok:
		failed.append(what)
	print("TRACKCLEAR: %s %s: %s" % [what, "PASS" if ok else "FAIL", text])


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
