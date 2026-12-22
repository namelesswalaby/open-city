extends Node
## Development tool (item 633): people look at the player. A passer-by within a few metres, with the
## player in front of them, turns the head (then the shoulders) toward the player and holds it; a nervous
## one looks away sooner than a bold one (data: "regard" in mods/base/figures/person.json).
##     -- --host --regard            ends with REGARD: PASS or FAIL
##     -- --host --regard --regard-break=off   the look unread, to see it fail
const PersonMotion := preload("res://core/person_motion.gd")

const STUB := "extends Node3D\nvar pose := ''\nvar speed := 0.0\nvar _phase := 0.0\nfunc hand() -> Vector3:\n\treturn Vector3.ZERO\n"


func _fig(nerve: float) -> Array:
	var script := GDScript.new()
	script.source_code = STUB
	script.reload()
	var f := Node3D.new()
	f.set_script(script)
	var nerve_script := GDScript.new()
	nerve_script.source_code = "extends Node3D\nvar nerve := %f\n" % nerve
	nerve_script.reload()
	var parent := Node3D.new()
	parent.set_script(nerve_script)
	add_child(parent)
	parent.add_child(f)
	var parts := {}
	for n in PersonMotion.JOINTS:
		var b := Node3D.new()
		f.add_child(b)
		parts[n] = b
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/figures/person.json"))["motion"]
	return [f, PersonMotion.new(parts, cfg, 12345), parts]


## Runs `secs` of frames with the player at `at`: the head's turn at 1 s, its peak, when it let go.
func _run(nerve: float, at: Vector3, secs: float) -> Dictionary:
	var made := _fig(nerve)
	var f: Node3D = made[0]
	var m = made[1]
	var head: Node3D = made[2]["head"]
	var t := 0.0
	var peak := 0.0
	var let_go := -1.0
	var at_1 := 0.0
	while t < secs:
		m.clear(false)
		m.regard_see(f, at, f.global_position.distance_squared_to(at))
		m.sample(f, 1.0 / 30.0, 100.0 + t, 1.0)
		t += 1.0 / 30.0
		var y := absf(head.rotation.y)
		if absf(t - 1.0) < 0.02:
			at_1 = y
		if y > peak:
			peak = y
		elif let_go < 0.0 and peak > 0.2 and y < peak * 0.5:
			let_go = t
	f.get_parent().queue_free()
	return {"peak": peak, "at_1": at_1, "let_go": let_go}


func _ready() -> void:
	if "--regard-break=off" in OS.get_cmdline_user_args():
		PersonMotion.regard_off = true
	var side := Vector3(2.0, 0, 3.0)         # in front, a little to one side
	var bold := _run(0.95, side, 6.0)
	var shy := _run(0.05, side, 6.0)
	var behind := _run(0.5, Vector3(0, 0, -3.0), 3.0)
	var far := _run(0.5, Vector3(0, 0, 20.0), 3.0)
	print("REGARD: bold ", bold, " shy ", shy, " behind ", behind, " far ", far)
	var ok := true
	for what in [["bold turns head toward player", bold.at_1 > 0.35], ["shy turns head toward player", shy.peak > 0.35],
			["shy looks away sooner than bold", shy.let_go > 0.0 and (bold.let_go < 0.0 or shy.let_go < bold.let_go - 0.8)],
			["player behind: no turn", behind.peak < 0.25], ["player far: no turn", far.peak < 0.25]]:
		if not what[1]:
			ok = false
			print("REGARD: FAIL ", what[0])
	print("REGARD: PASS" if ok else "REGARD: FAIL")
	get_tree().quit(0 if ok else 1)
