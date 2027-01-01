extends Node
## What a second player sees of the painted people (docs/people_painted.md): the host stands one of each on the street, half of them
## with a gun in the hand and the rest walking, and the guest looks at its own copy of them.
##     godot --headless --path . tools/painted_guest.tscn -- --host --draw-bodies --port=N          and, beside it,
##     godot --headless --path . tools/painted_guest.tscn -- --join=127.0.0.1 --draw-bodies --port=N
## With a window the guest takes pictures into .test/painted_guest/. Lines, each from both copies:
##   G1  every painted person is there, drawn by the painted skin of its own design
##   G2  their heads are as high as they should be
##   G3  who was given a gun holds it: its grip lies in the palm of the closed right hand
## --no-painted on the guest must FAIL (G1). --painted-guest-break=gun on the guest moves the guns 20 cm off: must FAIL (G3).

const Figure := preload("res://core/figure.gd")
const PaintedRig := preload("res://core/painted_rig.gd")
const OUT := "res://.test/loose_line"
const IN_HAND := 0.03          # metres from the middle of what the closed fingers hold to the middle of the gun's grip

var main: Node
var fails := 0


func _ready() -> void:
	call_deferred("run")


func say(ok: bool, what: String) -> void:
	fails += 0 if ok else 1
	print("PAINTED_GUEST %s %s" % ["ok  " if ok else "FAIL", what])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


## The first pick whose street design each painted person has taken.
func picks() -> Dictionary:
	var out := {}
	var conf: Dictionary = Mods.data("figures")["base:person"]["human_rig"]
	for number in conf.get("painted", {}):
		for pick in range(1001, 9000):
			if "%02d" % (1 + Figure.number_for(pick, "street body") % int(conf.count)) == number:
				out[pick] = conf.painted[number]
				break
	return out


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Net.ui_open = false
	if multiplayer.is_server():
		await host()
	else:
		await guest()
	print("PAINTED_GUEST %s: %s" % ["host" if multiplayer.is_server() else "guest", "PASS" if fails == 0 else "FAIL (%d)" % fails])
	get_tree().quit(0 if fails == 0 else 1)


func host() -> void:
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 400.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		say(false, "a guest joined")
		return
	var mid: Vector3 = main.local_player().global_position + Vector3(0, 0, 7)
	var i := 0
	for pick in picks():
		var at: Vector3 = main.ground(mid + Vector3((i - 4) * 1.1, 0, 0))
		var gun := i % 2 == 0
		var one: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, PI), at + Vector3.UP * 0.95), "pick": pick, "transient": true,
			"path": [at] if gun else [at, main.ground(at + Vector3(0, 0, 5))], "nerve": 0.9, "temper": 0.0, "fighter": false, "armed": false})
		if gun:
			one.drawn = ["base:pistol", "base:shotgun", "base:smg"][(i / 2) % 3]
		i += 1
	await _wait(5.0)
	look()
	waited = 0.0
	while not multiplayer.get_peers().is_empty() and waited < 600.0:          # (the guest looks, and leaves first)
		await _wait(0.5)
		waited += 0.5


func guest() -> void:
	var want := picks().size()
	var waited := 0.0
	while get_tree().get_nodes_in_group("npcs").filter(func(p): return p.get("figure") != null).size() < want and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	await _wait(2.0)
	look()
	if DisplayServer.get_name() != "headless":
		await pictures()


func look() -> void:
	var want := picks()
	var left := want.keys()
	var held := 0
	for p in get_tree().get_nodes_in_group("npcs"):
		if not int(p.person) in want or p.figure == null:
			continue
		left.erase(int(p.person))
		var who: Dictionary = want[int(p.person)]
		var rig = p.figure.human
		if not rig is PaintedRig:
			say(false, "G1 %s is drawn as somebody else" % who.name)
			continue
		say(str(p.figure.painted.get("name", "")) == str(who.name) and PaintedRig.path_of(p.figure).contains(str(who.name)) and rig.is_visible_in_tree(), "G1 %s is there in their own skin" % who.name)
		var head: float = (rig.global_transform * rig.get_bone_global_pose(4).origin).y - main.ground(Vector3(p.global_position.x, 0, p.global_position.z)).y
		say(absf(head - 1.551 * float(who.tall)) < 0.12, "G2 %s: head joint %.2f m up, standing %.2f" % [who.name, head, 1.551 * float(who.tall)])
		if str(p.drawn) != "":
			held += 1
			var thing = p.figure.held
			var at := 9.0
			if is_instance_valid(thing):
				if "--painted-guest-break=gun" in OS.get_cmdline_user_args():
					thing.position += Vector3(0, 0, 0.2)
				var grip: Array = thing.get_meta("hands", {}).get("grip", [9, 9, 9])
				if rig.gripped[1] != "":
					at = (rig.global_transform * rig.get_bone_global_pose(rig.find_bone("hand_r")) * rig.hold_at(1)).distance_to(thing.global_transform * Vector3(grip[0], grip[1], grip[2]))
			say(at < IN_HAND, "G3 %s holds %s, its grip %.3f m from the middle of the closed hand" % [who.name, p.drawn, at])
	for pick in left:
		say(false, "G1 %s is not there" % want[pick].name)
	say(held > 0, "G3 %d of them hold a gun" % held)


func pictures() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.current = true
	cam.fov = 45.0
	var mid := Vector3.ZERO
	var n := 0
	for p in get_tree().get_nodes_in_group("npcs"):
		if str(p.get("drawn")) != "" and p.figure != null:
			mid += p.figure.global_position
			n += 1
	mid /= maxf(n, 1)
	var list := [["row", mid + Vector3(0.5, 1.8, -8.0), mid + Vector3.UP * 0.9], ["side", mid + Vector3(6.0, 1.7, -1.5), mid + Vector3.UP * 0.9], ["side_other", mid + Vector3(-6.0, 1.7, -1.5), mid + Vector3.UP * 0.9]]
	for p in get_tree().get_nodes_in_group("npcs"):
		if str(p.get("drawn")) != "" and p.figure != null:
			var who: String = "%s_%s" % [str(p.figure.painted.get("name", "x")), str(p.drawn).get_slice(":", 1)]
			var at: Vector3 = p.figure.global_position
			print("LOOSE %s at %s, looks along %s" % [who, at - mid, p.figure.global_transform.basis.z])
			list.append(["close_%s_from_left" % who, at + Vector3(-1.25, 1.5, -1.55), at + Vector3(0, 1.2, -0.15)])
			list.append(["close_%s_from_right" % who, at + Vector3(1.25, 1.5, -1.55), at + Vector3(0, 1.2, -0.15)])
			list.append(["close_%s_from_under" % who, at + Vector3(-0.7, 0.45, -1.3), at + Vector3(0, 1.25, -0.35)])
	for v in list:
		cam.look_at_from_position(v[1], v[2])
		for i in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OUT + "/%s.png" % v[0])
		print("LOOSE picture %s" % v[0])
