extends Node
## Check: a field gate's open leaf is turned into a hedge piece only where it would stand in a way's lane (Q63; Codex's review of
## Iteration 1031). The rule asks the road alone: a gate on a slope, in water or on bare earth, far from any road, stays open.
##     godot --headless --path . tools/gate_leaf.tscn -- --solo --map=base:region [--gate-break=old|centre]
##   G1 the rule that shut the gate (the hedge scatter's height band: a leaf end at 25 m on a gate at 23 m scored 0.25) does not shut one
##      with no way near, on a place where `where_share` says the leaf is out (a made band that fails everywhere);
##   G2 beside the real road at square (97, -4), both ways the line may run, the leaf's own solid (its middle 3.85 m along, 0.22 to 0.30 m
##      to one side) is sampled finely: where any of it comes within 1.85 m of the way's edge the leaf is shut, and where all of it keeps 2.5 m
##      or more it is not (the scatter's margin is 2 m); both kinds of place are found, in both orientations.
## --gate-break=old   the old rule is asked instead (where_share on the middle line): G1 must FAIL.
## --gate-break=centre   the probes lie on the hedge's middle line, not on the solid: G2 must FAIL.
const Land := preload("res://core/land.gd")
const SQ := Vector2i(97, -4)
const BAND := [2.0, 2.0]
const TURNS := [0.0, PI * 0.5]
var main: Node
var failed := 0
var broke := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--gate-break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("GATE_LEAF %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _ask(city: Node, s: Dictionary, at: Vector2, turn: float) -> bool:
	if broke == "old":
		var along := Vector2(cos(turn), -sin(turn))
		for d in [2.0, 3.85, 5.7]:
			var p: Vector2 = at + along * d
			if city.where_share(s, SQ, p.x, p.y) < 0.5:
				return true
		return false
	if broke == "centre":
		var along := Vector2(cos(turn), -sin(turn))
		for d in [2.0, 3.85, 5.7]:
			var p: Vector2 = at + along * d
			if Land.band(city.way_edge_distance(SQ, p.x, p.y), BAND) < 0.5:
				return true
		return false
	return city._gate_leaf_in_way(s, SQ, at, turn)


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(2.0).timeout
	var city: Node = main.city
	# G1
	var steep := {"where": {"ways": BAND, "height": [-1000.0, -1000.0, -500.0, -400.0]}}      # fails at every height there is
	var far := 0
	var shut := 0
	for turn: float in TURNS:
		for at: Vector2 in [Vector2(40, 40), Vector2(-40, 40), Vector2(40, -40), Vector2(-40, -40)]:
			if city.way_edge_distance(SQ, at.x, at.y) < 30.0:
				continue
			far += 1
			var share: float = city.where_share(steep, SQ, at.x + 3.85, at.y)
			if share < 0.5 and _ask(city, steep, at, turn):
				shut += 1
	_say(far >= 4 and shut == 0, "G1 no way within 30 m, the height band scoring the leaf 0 (%d places, both ways): %d gates were shut" % [far, shut])
	# G2
	var s := {"where": {"ways": BAND, "water": [0.5, 0.5], "height": [-1000.0, -1000.0, 22.0, 26.0]}}
	var bad := 0
	var inside := {0: 0, 1: 0}
	var outside := {0: 0, 1: 0}
	var worst := ""
	var ti := 0
	for turn: float in TURNS:
		var along := Vector2(cos(turn), -sin(turn))
		var across := Vector2(sin(turn), cos(turn))
		for ix in range(-50, 51, 1):
			for iz in range(-50, 51, 1):
				var at := Vector2(ix, iz)
				var dmin := 1e9
				for i in 25:
					var d := 2.0 + 3.7 * i / 24.0
					for z in [-0.30, -0.26, -0.22]:
						var p: Vector2 = at + along * d + across * z
						dmin = minf(dmin, city.way_edge_distance(SQ, p.x, p.y))
				if dmin < 1.85:
					inside[ti] += 1
					if not _ask(city, s, at, turn):
						bad += 1
						worst = "at %s turn %.2f the leaf comes within %.2f m and the gate stays open" % [at, turn, dmin]
				elif dmin >= 2.5 and dmin < 30.0:
					outside[ti] += 1
					if _ask(city, s, at, turn):
						bad += 1
						worst = "at %s turn %.2f the leaf keeps %.2f m and the gate is shut" % [at, turn, dmin]
		ti += 1
	_say(bad == 0 and inside[0] > 20 and inside[1] > 20 and outside[0] > 20 and outside[1] > 20,
		"G2 beside the road at %s, the leaf's own solid sampled: %d shut and %d open places along the line, %d and %d across; %d disagreed %s" % [SQ, inside[0], outside[0], inside[1], outside[1], bad, worst])
	print("GATE_LEAF: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
