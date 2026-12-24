extends Node
## Development tool: how long one shooter by themselves takes, whoever they shoot at (the harm ladder counts a crowd).
## On pads of its own 60 m over the ground, each case set up by the game's own code where it has any:
##   officer    one base:officer, put down as the police put a crew down (mods/base/scripts/police.gd _dismount), 10 m
##              from a god-mode player who stands still; full health to dead by the harm recorder, a new officer each life
##   android    the same with one base:android_officer, as the military's trucks bring them (level six)
##   gate       the police yard's own guard (mods/base/gates/gates.json), struck once by the player from 10 m off
##   security   the Megacorp line's security (mods/base/lines/megacorp.json), sent by core/staff_line.gd itself
##   duel       a pedestrian the game itself armed, set on an officer 10 m away; the officer answers as the game has it
##     godot --headless --path . tools/shot_reach.tscn -- --host [--reach-lives=6] [--reach-most=180]
##     --reach-damage=officer:0.07,android_officer:0.023     another "aim_damage" for these kinds, for a trial
## A report, not a check: ends SHOT_REACH: DONE.

const Figure := preload("res://core/figure.gd")
const APART := 10.0
const DUELS := 8

var main: Node
var me: Node3D
var lives := 6
var most := 180.0
var base := Vector3.ZERO
var rows: Array = []
var duels: Array = []


func _ready() -> void:
	call_deferred("run")


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _pad(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	shape.position.y = -size.y * 0.5
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--reach-lives="):
			lives = int(a.get_slice("=", 1))
		elif a.begins_with("--reach-most="):
			most = float(a.get_slice("=", 1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--reach-damage="):
			for pair in a.get_slice("=", 1).split(","):
				Mods.defs["base:" + pair.get_slice(":", 0)]["aim_damage"] = float(pair.get_slice(":", 1))
	for kind in ["officer", "android_officer", "pedestrian", "megacorp_staff"]:
		print("SHOT_REACH numbers: %s aim_damage %s" % [kind, Mods.defs["base:" + kind].get("aim_damage")])
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)              # (no other police: one shooter is what is measured)
	Rules.set_value("base:debug_menu", 1)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(3.0)
	me = main.local_player()
	main.debug_menu.god[1] = true
	Hooks.on("harm_recorded", func(row: Dictionary): rows.append(row))
	var steps := Engine.get_physics_frames()
	var from := _now()
	await _gate()
	base = me.global_position + Vector3(0, 60, 0)
	_pad(base, Vector3(40, 1, 24))
	me.teleport(base + Vector3(0, 1.0, 0))
	await _wait(1.5)
	_duels_begin()
	await _lives("officer", "base:officer")
	await _lives("android", "base:android_officer")
	await _security()
	while duels.any(func(d): return d["end"] == ""):
		await get_tree().physics_frame
	print("SHOT_REACH the game ran at %d%% of its full speed over %.0f s" % [roundi((Engine.get_physics_frames() - steps) / (_now() - from) / Engine.physics_ticks_per_second * 100.0), _now() - from])
	print("SHOT_REACH: DONE")
	get_tree().quit()


## One shooter after another at the player, each from full health.
func _lives(what: String, kind: String) -> void:
	for i in lives:
		main.harm_recorder.shadow.clear()
		rows.clear()
		me.teleport(base + Vector3(0, 1.0, 0))
		await _wait(0.5)
		var o: Node = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), base + Vector3(APART, 1.0, 0)),
			"transient": true, "fighter": true, "armed": true, "pick": randi() % 100000})
		o.set_meta("police_unit", true)
		o.hold_fire = false
		o.go_after(1, most + 10.0)
		var began := _now()
		while _now() - began < most and not (not rows.is_empty() and rows[-1]["died"]):
			await get_tree().physics_frame
		var dead: bool = not rows.is_empty() and rows[-1]["died"]
		print("SHOT_REACH %s: %s, %d hits of %d shots, %.1f m off at the end" % [what,
			("%.2f s from full to dead" % float(rows[-1]["from_full_s"])) if dead else "not dead in %.0f s (%s of the health left)" % [most, rows[-1]["shadow"] if not rows.is_empty() else "all"],
			rows.size(), int(o.shots), o.global_position.distance_to(me.global_position)])
		o.queue_free()
		await _wait(0.3)


## The real guard at the police yard's gate: struck once, and what they do about it.
func _gate() -> void:
	var gates: Node = Hooks.get_node_or_null("base_gates")
	var g: Node3D = null
	var until := _now() + 20.0
	while g == null and _now() < until:
		await _wait(0.5)
		for key in gates.guards:
			if is_instance_valid(gates.guards[key]):
				g = gates.guards[key]
	if g == null:
		print("SHOT_REACH gate: no guard stood within 20 s")
		return
	var home: Vector3 = me.global_position
	var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
	var spot = null
	for i in 16:
		var at: Vector3 = g.global_position + Vector3(APART, 0, 0).rotated(Vector3.UP, i * TAU / 16.0)
		var q := PhysicsRayQueryParameters3D.create(g.global_position + Vector3.UP * 0.3, at + Vector3.UP * 0.3)
		q.exclude = [g.get_rid()]
		var room := PhysicsShapeQueryParameters3D.new()
		room.shape = CapsuleShape3D.new()
		room.shape.radius = 0.4
		room.shape.height = 1.6
		room.transform = Transform3D(Basis(), at + Vector3.UP * 0.2)
		if space.intersect_ray(q).is_empty() and space.intersect_shape(room, 1).is_empty():
			spot = at
			break
	print("SHOT_REACH gate: guard %s, fights with '%s', carries '%s', hold_fire %s, a clear spot 10 m off: %s" % [g.def_id, g.fights_with, g.carries, g.hold_fire, spot != null])
	if spot == null:
		return
	me.teleport(spot + Vector3.UP * 0.3)
	await _wait(0.5)
	rows.clear()
	main.combat.damage(g, 5.0, 1, {"weapon": "base:fists", "from": me.global_position, "dir": (g.global_position - me.global_position).normalized()})
	await get_tree().physics_frame
	await get_tree().physics_frame
	print("SHOT_REACH gate: struck: after the player %s, hold_fire %s" % [int(g.foe) == 1 and g.angry > 0.0, g.hold_fire])
	var nearest := INF
	var began := _now()
	while _now() - began < 45.0 and is_instance_valid(g):
		nearest = minf(nearest, g.global_position.distance_to(me.global_position))
		await get_tree().physics_frame
	print("SHOT_REACH gate: in 45 s %d shots, %d blows, %d hits on the player, nearest %.1f m, still after them %s" % [int(g.shots), int(g.strikes), rows.size(), nearest, int(g.foe) == 1])
	me.teleport(home + Vector3.UP * 0.5)
	await _wait(0.5)


## The Megacorp line's security, sent by the game's own function with the line's own record.
func _security() -> void:
	var sec: Dictionary = Mods.data("lines")["base:megacorp"]["staff_only"]["security"]
	me.teleport(base + Vector3(0, 1.0, 0))
	await _wait(0.5)
	rows.clear()
	var c := {"guards": []}
	main.staff_line._send_guards(me, 1, sec, c)
	var nearest := INF
	var began := _now()
	while _now() - began < 45.0:
		for g in c["guards"]:
			nearest = minf(nearest, g.global_position.distance_to(me.global_position))
		await get_tree().physics_frame
	for g in c["guards"]:
		print("SHOT_REACH security: %s, hold_fire %s: in 45 s %d shots, %d blows; %d hits on the player by both, nearest %.1f m" % [g.def_id, g.hold_fire, int(g.shots), int(g.strikes), rows.size(), nearest])
		g.queue_free()


## Somebody the game armed (their own number says so, as on a street), set on an officer; the officer answers by themselves.
func _duels_begin() -> void:
	for i in DUELS:
		var at := base + Vector3(0, 0, 60.0 + 45.0 * i)
		_pad(at, Vector3(44, 1, 24))
		var pick := randi() % 100000
		while Figure.number_for(pick, "armed") % 1000 >= int(float(Mods.defs["base:pedestrian"]["armed"]) * 1000.0):
			pick = randi() % 100000
		var ped: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3(-APART * 0.5, 1.0, 0)), "pick": pick, "path": [at + Vector3(-APART * 0.5, 0, 0)], "transient": true})
		var cop: Node = main.spawn_entity({"id": "base:officer", "xform": Transform3D(Basis(), at + Vector3(APART * 0.5, 1.0, 0)),
			"transient": true, "fighter": true, "armed": true, "pick": randi() % 100000})
		cop.set_meta("police_unit", true)
		cop.hold_fire = false
		duels.append({"ped": ped, "cop": cop, "end": "", "hit": -1.0, "began": _now(), "i": i, "carries": ped.carries})
	await _wait(1.0)
	for d in duels:
		d["began"] = _now()
		d["ped"].go_after_body(d["cop"], 120.0)


func _physics_process(_delta: float) -> void:
	for d in duels:
		if d["end"] != "":
			continue
		var ped = d["ped"]
		var cop = d["cop"]
		if not is_instance_valid(ped) or not is_instance_valid(cop):
			d["end"] = "gone"
		else:
			if d["hit"] < 0.0 and ped.health < ped.full_health:
				d["hit"] = _now()
			if ped.dead or ped.downed:
				d["end"] = "the pedestrian %s" % ("dead" if ped.dead else "down, out of the fight")
			elif cop.dead or cop.downed:
				d["end"] = "THE OFFICER %s" % ("dead" if cop.dead else "down, out of the fight")
			elif cop.routed():
				d["end"] = "THE OFFICER ran"
			elif _now() - d["began"] > 110.0:
				d["end"] = "neither"
		if d["end"] != "":
			var said := "SHOT_REACH duel %d (carries '%s'): %s after %.1f s" % [d["i"], d["carries"], d["end"], _now() - d["began"]]
			if is_instance_valid(ped) and is_instance_valid(cop):
				said += "; %s from the officer's first hit; shots %d by the officer, %d by the pedestrian; health left %.0f of %.0f and %.0f of %.0f; the pedestrian scared %.0f, their foe the officer %s" % [
					("%.1f s" % (_now() - d["hit"])) if d["hit"] >= 0.0 else "never hit", int(cop.shots), int(ped.shots), cop.health, cop.full_health, ped.health, ped.full_health, ped.scared, ped.foe_body == cop]
			print(said)
