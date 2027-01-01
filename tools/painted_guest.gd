extends Node
## What a second player sees of the painted people (docs/people_painted.md): the host stands one of each on the street, half of them
## with a gun in the hand and the rest walking, and the guest looks at its own copy of them.
##     godot --headless --path . tools/painted_guest.tscn -- --host --draw-bodies --port=N          and, beside it,
##     godot --headless --path . tools/painted_guest.tscn -- --join=127.0.0.1 --draw-bodies --port=N
##   G5  about a third of her carry that shotgun; nobody else does, nor one whose spawn data says unarmed
##       or gives her a hat (she is then drawn as somebody else)
##   G6  another of her is shot dead in the middle of her line: she stops, on both copies
## With a window the guest takes pictures into .test/painted_guest/. Lines, each from both copies:
##   G1  every painted person is there, drawn by the painted skin of its own design
##   G2  their heads are as high as they should be
##   G3  who was given a gun holds it: its grip lies in the palm of the closed right hand
##   G4  an armed older woman is set on the host, called off and set on them again: her line is said once, on both copies, and it is a shotgun. Without a window the
##       line plays to nobody: this shows it was played, not how it sounds
## --no-painted on the guest must FAIL (G1, G4). --painted-guest-break=repeat on the host takes the wait off her line, and =silent takes the line away (as it was before she had one): each must FAIL (G4); =pistol takes her shotgun away: must FAIL (G4, G5).
## --npc-break=chatter on either lets the dead talk on: must FAIL (G6). --painted-guest-break=gun on the guest moves the guns 20 cm off: must FAIL (G3).
## --painted-guest-break=one on the host hands out one gun and not one to every other person: must FAIL (G3).

const Figure := preload("res://core/figure.gd")
const PaintedRig := preload("res://core/painted_rig.gd")
const Npc := preload("res://core/npc.gd")
const OUT := "res://.test/painted_guest"
const IN_HAND := 0.03          # metres from the middle of what the closed fingers hold to the middle of the gun's grip

var main: Node
var fails := 0
var who_talks := 0
var who_dies := 0


func _ready() -> void:
	call_deferred("run")


func say(ok: bool, what: String) -> void:
	fails += 0 if ok else 1
	print("PAINTED_GUEST %s %s" % ["ok  " if ok else "FAIL", what])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


## G5: of a great many townspeople, who has a gun for being who they are.
func count_guns() -> void:
	var walker: Dictionary = Mods.data("npcs")["base:pedestrian"]
	var her := 0
	var hers := 0
	var others := 0
	var told := 0
	for pick in range(1, 40001):
		var gun := Npc.own_gun(walker, {}, pick)
		if Figure.painted_for(Mods.data("figures")["base:person"]["human_rig"], pick).get("name", "") == "town_older_woman":
			her += 1
			hers += int(gun == "base:shotgun")
			told += int(Npc.own_gun(walker, {"armed": false}, pick) != "")
			told += int(Npc.own_gun(walker, {"pieces": {"hair": "hat"}}, pick) != "")
		else:
			others += int(gun != "")
	var share := float(hers) / maxf(1.0, her)
	say(share > 0.27 and share < 0.39 and others == 0 and told == 0, "G5 %d of %d of her (%.2f) carry a shotgun, %d others do, %d who were to be unarmed or have a hat" % [hers, her, share, others, told])


## A second older woman, not the one in the row, one of those with the shotgun.
func grandma(but := 0) -> int:
	var row := picks()
	var walker: Dictionary = Mods.data("npcs")["base:pedestrian"]
	for pick in range(1001, 40000):
		if Npc.own_gun(walker, {}, pick) != "" and not pick in row and pick != but:
			return pick
	for pick in range(1001, 9000):
		if Figure.painted_for(Mods.data("figures")["base:person"]["human_rig"], pick).get("name", "") == "town_older_woman" and not pick in row:
			return pick
	return 1002 + signi(but)          # (--no-painted: nobody is her)


## G6, on either copy: she is heard talking, goes down, and is quiet half a second later with most of the line unsaid.
func cut_short() -> void:
	var spoke := false
	var waited := 0.0
	while waited < 30.0:
		await get_tree().process_frame
		waited += get_process_delta_time()
		for p in get_tree().get_nodes_in_group("npcs"):
			if int(p.person) != who_dies or p.figure == null:
				continue
			spoke = spoke or talks(p)
			if spoke and p.limp:
				await _wait(0.5)
				say(not talks(p), "G6 she was shot while she talked, and half a second later she is %s" % ("still talking" if talks(p) else "quiet"))
				return
	say(false, "G6 she %s" % ("was never down" if spoke else "never spoke"))


func talks(p: Node) -> bool:
	return is_instance_valid(p.figure._saying) and p.figure._saying.playing


## G4, on either copy: watch her take the gun out twice, and count what she said.
func listen() -> void:
	var her: Node = null
	var outs := 0
	var was := ""
	var gun := ""
	var waited := 0.0
	var heard := false
	while waited < 40.0 and outs < 2:
		await get_tree().process_frame
		waited += get_process_delta_time()
		if her == null:
			for p in get_tree().get_nodes_in_group("npcs"):
				if int(p.person) == who_talks:
					her = p
		if her == null or her.figure == null:
			continue
		if was == "" and her.drawn != "":
			outs += 1
			gun = her.drawn
			print("PAINTED_GUEST G4 the gun is out (%d), lines said %d" % [outs, her.figure.lines_said])
		was = her.drawn
		heard = heard or (is_instance_valid(her.figure._saying) and her.figure._saying.playing and her.figure._saying.stream.get_length() > 4.0)
	await _wait(0.5)
	var said: int = her.figure.lines_said if her != null and her.figure != null else -1
	say(outs == 2 and said == 1 and heard and gun == "base:shotgun", "G4 she took her gun (%s) out %d times and said her line %d times (wanted 2 and 1)%s" % [gun, outs, said, "" if heard else ", and nothing was playing"])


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
	if "--painted-guest-break=repeat" in OS.get_cmdline_user_args():
		Mods.data("figures")["base:person"]["human_rig"]["painted"]["24"]["says"]["draws"]["gap"] = 0
	if "--painted-guest-break=silent" in OS.get_cmdline_user_args():
		Mods.data("figures")["base:person"]["human_rig"]["painted"]["24"].erase("says")
	if "--painted-guest-break=pistol" in OS.get_cmdline_user_args():
		Mods.data("figures")["base:person"]["human_rig"]["painted"]["24"].erase("carries")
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
			if i == 0 or not "--painted-guest-break=one" in OS.get_cmdline_user_args():
				one.drawn = gun_of(i)
		i += 1
	await _wait(5.0)
	look()
	who_talks = grandma()
	var her: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, PI), main.ground(mid + Vector3(0, 0, 14)) + Vector3.UP * 0.95), "pick": who_talks,
		"transient": true, "nerve": 0.9, "temper": 0.9})
	count_guns()
	angers(her)
	await listen()
	who_dies = grandma(who_talks)
	her = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(Vector3.UP, PI), main.ground(mid + Vector3(4, 0, 14)) + Vector3.UP * 0.95), "pick": who_dies,
		"transient": true, "nerve": 0.9, "temper": 0.9})
	shoots(her)
	await cut_short()
	waited = 0.0
	while not multiplayer.get_peers().is_empty() and waited < 600.0:          # (the guest looks, and leaves first)
		await _wait(0.5)
		waited += 0.5


## What the one at this place in the row has in the hand: every other one a gun.
func gun_of(i: int) -> String:
	return ["base:pistol", "base:shotgun", "base:smg"][(i / 2) % 3] if i % 2 == 0 else ""


## Set her on the host's player, call her off, set her on them again (npc.gd's own way: nothing here touches `drawn`).
func angers(her: Node) -> void:
	await _wait(12.0)          # (time for the guest to have looked at the row and to have her)
	for i in 2:
		her.go_after(1, 30.0)
		await _wait(2.5)
		her.calm()
		await _wait(2.5)


func shoots(her: Node) -> void:
	await _wait(5.0)
	her.go_after(1, 30.0)
	await _wait(1.2)
	main.combat.damage(her, 9999.0, 0, {"weapon": "base:pistol", "at": her.global_position, "from": her.global_position + Vector3(0, 0, 3), "dir": Vector3(0, 0, -1)})


func guest() -> void:
	var want := picks().size()
	var waited := 0.0
	while get_tree().get_nodes_in_group("npcs").filter(func(p): return p.get("figure") != null).size() < want and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	await _wait(2.0)
	look()
	who_talks = grandma()
	await listen()
	who_dies = grandma(who_talks)
	await cut_short()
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
		var due := gun_of(want.keys().find(int(p.person)))
		if str(p.drawn) != due:
			say(false, "G3 %s should have %s in the hand, and has %s" % [who.name, due if due != "" else "nothing", str(p.drawn) if str(p.drawn) != "" else "nothing"])
		elif due != "":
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
	for v in [["row", Vector3(0.5, 1.8, -8.0)], ["near", Vector3(-1.6, 1.6, -3.4)], ["side", Vector3(6.0, 1.7, -1.5)]]:
		cam.look_at_from_position(mid + v[1], mid + Vector3.UP * 0.9)
		for i in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(OUT + "/%s.png" % v[0])
		print("PAINTED_GUEST picture %s" % v[0])
