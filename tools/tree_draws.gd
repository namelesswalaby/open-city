extends Node
## Check: a square's trees are one draw a model, however many "scatter" entries its file plants them with
## (core/square.gd _scatter). On Oxgate's Main Street, where each street tree is an entry of its own:
##   T1 no square draws one tree model twice;
##   T2 every tree its file asks for is drawn, and has its trunk to walk into.
##     godot --headless --path . tools/tree_draws.tscn -- --solo --map=base:region
## On a guest: --join=127.0.0.1 for --solo. It ends with TREE_DRAWS: PASS or FAIL.
## To see it fail: --trees-apart (one batch an entry, as before: T1), --break=lost (one tree read as missing: T2).

var main: Node
var failed := 0


func _ready() -> void:
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("TREE_DRAWS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var squares := 0
	var draws := 0
	var trees := 0
	var twice: Array = []
	var short: Array = []
	for x in [-6800, -7100, -7400, -7700]:
		main.local_player().global_position = main.ground(Vector3(x, 0, 7950)) + Vector3.UP * 0.5
		var near: Array = []
		for i in [x / 100 - 1, x / 100, x / 100 + 1]:
			for j in [79, 80]:
				near.append(Vector2i(i, j))
		var t := 0.0
		while t < 90.0 and near.any(func(k): return city.cells.has(k) and not city.is_loaded(k)):
			await get_tree().create_timer(0.25).timeout
			t += 0.25
		await get_tree().create_timer(1.0).timeout
		for k: Vector2i in near:
			if not city.cells.has(k):
				continue
			var want := 0
			for s: Dictionary in city.cells[k]["block"].get("scatter", []):
				if str(s.get("kind", "tree")) == "tree":
					want += city.scatter_spots(k, s).size()
			if want == 0:
				continue
			squares += 1
			var seen := {}
			var drawn := 0
			var trunks := 0
			for body in city.cells[k]["root"].get_children():
				if not str(body.name).begins_with("Trees"):
					continue
				for c in body.get_children():
					if c is CollisionShape3D:
						trunks += 1
					elif c is MultiMeshInstance3D:
						draws += 1
						drawn += c.multimesh.instance_count
						seen[c.multimesh.mesh] = seen.get(c.multimesh.mesh, 0) + 1
			if "--break=lost" in OS.get_cmdline_user_args():
				drawn -= 1
			trees += drawn
			if seen.values().any(func(n): return n > 1):
				twice.append(k)
			if drawn != want or trunks != want:
				short.append("%s %d drawn, %d trunks of %d" % [k, drawn, trunks, want])
	_say(squares >= 16, "%d squares with trees looked at" % squares)
	_say(twice.is_empty(), "T1: %d trees are %d draws%s" % [trees, draws, "" if twice.is_empty() else "; a model twice at %s" % str(twice.slice(0, 5))])
	_say(short.is_empty() and trees > 0, "T2: every tree drawn, with its trunk%s" % ("" if short.is_empty() else "; not " + ", ".join(short.slice(0, 5))))
	print("TREE_DRAWS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly(0 if failed == 0 else 1)
