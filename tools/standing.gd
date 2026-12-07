extends Node
## Development tool: can a player stand where the game starts them, untouched, and keep
## their health? The check that a map is fit to be the one the game loads.
##     -- --host --standing                  (the game's own map, two minutes)
##     -- --host --standing=40 --map=base:city
## The host's player is left alone at the spawn, the police and the rest of the world as a
## player finds them. Every hurt is logged as it lands (amount, who, what kind, where the
## player stood, the ground and the water under them), and every 10 s the health and the
## place. It ends with STANDING: PASS when the player is alive, never hurt and still within
## 3 m of where they settled; FAIL otherwise, and quits.

var main: Node
var hurts: Array = []


func run(m: Node) -> void:
	main = m
	var seconds := 120.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--standing="):
			seconds = float(arg.get_slice("=", 1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	# The start's cost, from the program's first moment (tools/cold_start.py reads it).
	print("STANDING in game after %.1f s" % (Time.get_ticks_msec() / 1000.0))
	var city: Node = main.city
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--standing-at="):
			var xyz: PackedStringArray = arg.get_slice("=", 1).split(",")
			me.global_position = city.ground(Vector3(float(xyz[0]), float(xyz[1]), float(xyz[2])))
			me.velocity = Vector3.ZERO
	print("STANDING map %s, spawn %s, %.0f s" % [main.map_id, _v(me.global_position), seconds])
	Hooks.on("player_hurt", func(info):
		if int(info.get("id", 0)) == main.multiplayer.get_unique_id():
			var p: Vector3 = me.global_position
			hurts.append("%.1f by %d at %.2f s, health now %.1f; at %s, ground %.2f, water %.2f, falling %.2f m/s; nearest vehicle %s" % [
				float(info.get("amount", 0.0)), int(info.get("by", 0)), Time.get_ticks_msec() / 1000.0,
				float(info.get("health", 0.0)), _v(p), city.height(p.x, p.z), city.water_at(p.x, p.z), me.velocity.y, _nearest_vehicle(p)]))
	Hooks.on("player_fell", func(info):
		print("STANDING fell: speed %.2f, harm %.1f" % [float(info.get("speed", 0.0)), float(info.get("harm", 0.0))]))
	Hooks.on("player_drowning", func(_info):
		print("STANDING drowning at %s" % _v(me.global_position)))
	var start_health: float = main.combat.health_of(main.multiplayer.get_unique_id())
	await get_tree().create_timer(3.0).timeout          # let the body settle first
	var settled: Vector3 = me.global_position
	var began := Time.get_ticks_msec()
	var next_note := 0.0
	var worst_drift := 0.0
	while (Time.get_ticks_msec() - began) / 1000.0 < seconds:
		await get_tree().create_timer(0.5).timeout
		me = main.local_player()
		if me == null:
			continue
		var p: Vector3 = me.global_position
		worst_drift = maxf(worst_drift, Vector2(p.x - settled.x, p.z - settled.z).length())
		var t := (Time.get_ticks_msec() - began) / 1000.0
		if t >= next_note:
			next_note += 10.0
			print("STANDING %3.0f s: health %.1f, at %s, ground %.2f, water %.2f, stance %s, %d hurts so far" % [
				t, main.combat.health_of(main.multiplayer.get_unique_id()), _v(p), city.height(p.x, p.z), city.water_at(p.x, p.z), str(me.get("stance")), hurts.size()])
	for line in hurts.slice(0, 40):
		print("STANDING hurt: " + line)
	if hurts.size() > 40:
		print("STANDING ... and %d more" % (hurts.size() - 40))
	var end_health: float = main.combat.health_of(main.multiplayer.get_unique_id())
	var ok: bool = hurts.is_empty() and end_health >= start_health and worst_drift < 3.0
	print("STANDING health %.1f at the start, %.1f after %.0f s; %d hurts; drifted %.2f m at most" % [start_health, end_health, seconds, hurts.size(), worst_drift])
	print("STANDING: %s" % ("PASS" if ok else "FAIL"))
	main.quit_quietly()


## The nearest vehicle within 10 m, its name, distance and speed: a car that ran into the
## player is the likeliest harm that nobody is blamed for.
func _nearest_vehicle(p: Vector3) -> String:
	var best := "none within 10 m"
	var best_d := 10.0
	for e in main.entities.get_children():
		if e is RigidBody3D and e.has_method("request_enter"):
			var d: float = e.global_position.distance_to(p)
			if d < best_d:
				best_d = d
				best = "%s at %.1f m, %.1f m/s, driven %s" % [e.name, d, e.linear_velocity.length(), "by the game" if e.get("autopilot") else ("by player %d" % int(e.get("driver_id")) if int(e.get("driver_id")) != 0 else "by nobody")]
	return best


func _v(p: Vector3) -> String:
	return "(%.1f, %.1f, %.1f)" % [p.x, p.y, p.z]
