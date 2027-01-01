extends Node
## Development tool (item 633): people look at the player. A passer-by within a few metres, with the
## player in front of them, turns the head (then the shoulders) toward the player and holds it; a nervous
## one looks away sooner than a bold one (data: "regard" in mods/base/figures/person.json).
## Run 2 (Codex 848, Gemini 851): every case goes through draw(), with the game's own local player and a
## camera of its own placed on the other side, so a look aimed at the camera turns the wrong way and fails;
## the turn is signed, on both sides; the shoulders follow; the look is let go; a player's figure never looks.
##     -- --host --regard            ends with REGARD: PASS or FAIL
##     -- --host --regard --regard-break=off   the look unread, to see it fail
##     -- --host --regard --regard-break=glance   caught in the middle of an idle glance, to see it fail
const PersonMotion := preload("res://core/person_motion.gd")

const STUB := "extends Node3D\nvar pose := ''\nvar under := ''\nvar held: Node3D\nvar lost: Array = []\nvar pulped := false\nvar speed := 0.0\nvar _phase := 0.0\nfunc hand() -> Vector3:\n\treturn Vector3.ZERO\n"
const HERE := Vector3(400.0, 60.0, 400.0)     # out of everybody's way; nothing here is physical
var cam: Camera3D
var me: Node3D


func _fig(nerve: float, person: bool) -> Array:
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
	if person:
		parent.add_to_group("npcs")
	add_child(parent)
	parent.global_position = HERE
	parent.add_child(f)
	var parts := {}
	for n in PersonMotion.JOINTS:
		var b := Node3D.new()
		f.add_child(b)
		parts[n] = b
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/figures/person.json"))["motion"]
	return [f, PersonMotion.new(parts, cfg, 12345), parts]


## `secs` of frames through draw(), the player at `at` and the camera at `eye` (both from the person, who
## faces +z): the head's signed turn at its widest, the shoulders' then, when it let go, and the turn left.
func _run(nerve: float, at: Vector3, eye: Vector3, secs: float, person: bool = true) -> Dictionary:
	var made := _fig(nerve, person)
	var f: Node3D = made[0]
	var m = made[1]
	var head: Node3D = made[2]["head"]
	var torso: Node3D = made[2]["torso"]
	cam.global_position = HERE + eye
	var t := 0.0
	var peak := 0.0
	var shoulders := 0.0
	var let_go := -1.0
	# People also glance about by themselves, by the city's clock: 2.4 s in every 11 to 15. Each run is set between two
	# glances, or it finds whichever it happens to fall in (--regard-break=glance sets it in the middle of one).
	var trains: Node = get_tree().current_scene.get("trains")
	var now: float = trains.now() if trains != null and trains.clock_known() else Time.get_ticks_msec() * 0.001
	m.offset = (1.0 if "--regard-break=glance" in OS.get_cmdline_user_args() else 3.5) - now
	while t < secs:
		me.global_position = HERE + at
		m.clear(false)
		m.draw(f, 1.0 / 30.0, false)
		t += 1.0 / 30.0
		var y := head.rotation.y
		if absf(y) > absf(peak):
			peak = y
			shoulders = torso.rotation.y
		elif let_go < 0.0 and absf(peak) > 0.2 and absf(y) < absf(peak) * 0.5:
			let_go = t
	var left: float = m.regard_amount
	f.get_parent().queue_free()
	return {"peak": snappedf(peak, 0.001), "shoulders": snappedf(shoulders, 0.001), "let_go": snappedf(let_go, 0.01), "left": snappedf(left, 0.01)}


func _ready() -> void:
	if "--regard-break=off" in OS.get_cmdline_user_args():
		PersonMotion.regard_off = true
	var main := get_parent()
	for i in 600:
		me = main.local_player()
		if me != null:
			break
		await get_tree().process_frame
	if me == null:
		print("REGARD: FAIL no local player")
		get_tree().quit(1)
		return
	cam = Camera3D.new()
	add_child(cam)
	cam.make_current()
	await get_tree().process_frame
	# The player to one side, the camera to the other: the look must go to the player.
	var right := _run(0.95, Vector3(2, 0, 3), Vector3(-2, 1.6, 3), 6.0)
	var left := _run(0.95, Vector3(-2, 0, 3), Vector3(2, 1.6, 3), 6.0)
	var shy := _run(0.05, Vector3(2, 0, 3), Vector3(-2, 1.6, 3), 6.0)
	var behind := _run(0.5, Vector3(0, 0, -3), Vector3(0, 1.6, 3), 3.0)
	var far := _run(0.5, Vector3(0, 0, 20), Vector3(0, 1.6, 3), 3.0)
	var player_fig := _run(0.5, Vector3(2, 0, 3), Vector3(0, 1.6, 2), 3.0, false)
	print("REGARD: right ", right, " left ", left, " shy ", shy, " behind ", behind, " far ", far, " player's figure ", player_fig)
	var ok := true
	for what in [["player on the right: head turns right (+)", right.peak > 0.35],
			["player on the left: head turns left (-)", left.peak < -0.35],
			["shoulders follow, the same way", right.shoulders > 0.05 and left.shoulders < -0.05],
			["the look is let go (bold, within 6 s)", right.let_go > 0.0 and right.left < 0.01],
			["shy turns head toward player", shy.peak > 0.35],
			["shy looks away sooner than bold", shy.let_go > 0.0 and shy.let_go < right.let_go - 0.8],
			["player behind: no turn", absf(behind.peak) < 0.25], ["player far: no turn", absf(far.peak) < 0.25],
			["a player's own figure does not look", absf(player_fig.peak) < 0.25]]:
		if not what[1]:
			ok = false
			print("REGARD: FAIL ", what[0])
	print("REGARD: PASS" if ok else "REGARD: FAIL")
	get_tree().quit(0 if ok else 1)
