extends SceneTree
# MEASUREMENT ONLY (never committed): walk a list of stands, wait for squares waiting 0 at each.
#   WALK=S6,S5 PIECE_LOG=1 godot --headless --path . -s res://tools/piece_walk.gd -- --host --map=base:region --port=24686 --bake-dir=piecewalk
const STANDS := {
	"S6": Vector2(-7262, 7962), "S0": Vector2(-6343, 7800), "S1": Vector2(-6900, 7350),
	"MALL": Vector2(-6250, 8350), "HOSP": Vector2(-6250, 7750), "COLL": Vector2(-3000, 7800),
	"FLATS": Vector2(-7950, 9000), "HWY": Vector2(-6650, 5550), "EAST": Vector2(-4950, 7950),
	"BRANCH": Vector2(6150, -5250), "QUARRY": Vector2(7150, 5450), "WEND": Vector2(-600, -8300),
	"MRMC": Vector2(-7000, 50), "YARDS": Vector2(-900, -300), "WALABY": Vector2(700, 5250), "SPAWN": Vector2(-200, -559),
}
const CAP := 200.0


func _initialize() -> void:
	change_scene_to_file("res://core/main.tscn")
	_go()


func _up() -> String:
	var o := []
	OS.execute("/usr/bin/uptime", [], o)
	return str(o[0]).strip_edges() if not o.is_empty() else "?"


func _go() -> void:
	var main: Node = null
	while main == null or not main.get("in_game") or main.local_player() == null:
		await physics_frame
		main = current_scene
	print("WALK in game, version %s | %s" % [ProjectSettings.get_setting("application/config/version"), _up()])
	var me: Node3D = main.local_player()
	var city: Node = main.city
	for name in OS.get_environment("WALK").split(","):
		if not STANDS.has(name):
			continue
		var p: Vector2 = STANDS[name]
		print("WALK begin %s %s | %s" % [name, p, _up()])
		me.teleport.rpc_id(1, Vector3(p.x, maxf(city.height(p.x, p.y), 0.0) + 1.0, p.y))
		var t0 := Time.get_ticks_msec()
		var zero := 0
		while Time.get_ticks_msec() - t0 < CAP * 1000.0:
			var t1 := Time.get_ticks_msec()
			while Time.get_ticks_msec() - t1 < 1000:
				await process_frame
			var w: int = city._to_build.size() + city._to_wake.size() + city._heights_jobs.size()
			zero = zero + 1 if w == 0 else 0
			if zero >= 3:
				break
		print("WALK end %s after %.0f s, waiting %d | %s" % [name, (Time.get_ticks_msec() - t0) / 1000.0, city._to_build.size() + city._to_wake.size() + city._heights_jobs.size(), _up()])
	print("WALK done")
	main.quit_quietly()
