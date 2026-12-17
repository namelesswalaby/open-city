extends Node
## Check: a weapon made by a modder from mods/base/weapons/README.md alone (mods/example_weapon/, the
## Flamethrower) loads beside the base game and is fired by a host and by a guest (P97).
##     host:  godot --headless --path . -- --host --modweapon --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --modweapon --port=24611
## The guest fires when told and reports what it saw; the host leads and checks:
##   W1 loaded   example_weapon:rivet_gun is in the game with the numbers of its file, in the list
##               one picks from, and no file it names is missing (combat.missing)
##   W2 sound    its jet sound loads, from the mod's own folder (not the base game's)
##   W3 model    the base game's flamethrower model it borrows ("base:models/flamethrower.glb") loads
##   W4 host     the host fires it at the guest: the shot is the Flamethrower's, it hits, the guest is
##               hurt, by no more than the file's damage a hit (times the figure's largest part
##               share, the head's), and the guest sees its own health fall
##   W5 guest    the guest fires it at the host: the host takes the guest's shot as the Flamethrower's,
##               it hits and the host is hurt; the guest showed the shot at once on its own machine
## Each prints one MODWEAPON line; the last is MODWEAPON: PASS or MODWEAPON: FAIL (n).
## To show it can fail: --skip-mod=example_weapon (W1 to W5 fail).

const ID := "example_weapon:rivet_gun"
const GAP := 4.0                 # metres between the two players
const CHEST := 1.15              # where each aims, above the other's feet (1.4, the shot height, is the head)

var main: Node
var combat: Node
var failed := 0
var guest := 0
var spot := Vector3.ZERO
var _ready_at := false
var _host_shots: Array = []      # weapon_fired seen on the host: [by, weapon, hits]
var _guest_report: Dictionary = {}


func run(m: Node) -> void:
	main = m
	combat = m.combat
	if not multiplayer.is_server():
		await _guest_half()
		return
	# (base:bleeding: since Iteration 506 a bullet wound bleeds, so health drifted between the guest's
	# report and the host's reading; this check counts hits, tools/body_health.gd bleeding)
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:health_regen", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	Hooks.on("weapon_fired", func(info):
		_host_shots.append([int(info.get("by", 0)), str(info.get("weapon", "")), int(info.get("hits", 0))]))
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("MODWEAPON a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])

	# --- W1 to W3: what loaded ---
	var def: Dictionary = combat.weapons.get(ID, {})
	var file: Dictionary = {}
	var path := Mods.dir_of("example_weapon").path_join("weapons/rivet_gun.json")
	if FileAccess.file_exists(path):
		file = JSON.parse_string(FileAccess.get_file_as_string(path))
	var same := not def.is_empty() and not file.is_empty()
	for k in ["name", "damage", "range", "rate", "spread", "push", "auto", "noise", "loudness"]:
		same = same and file.has(k) and def.get(k) == file[k]
	var m4: Dictionary = combat.weapons.get("base:smg", {})
	_say(m4.get("name") == "M4" and m4.get("auto") and m4.get("pose") == "aim_long"
		and combat.order.find(ID) == combat.order.find("base:smg") + 1 and def.get("kind") == "flame",
		"automatic M4 followed by flame weapon in the original slots")
	var its_missing: Array = combat.missing.filter(func(e): return str(e[0]) == ID)
	_say(same and ID in combat.order and its_missing.is_empty(), "W1 loaded: %s is in the game (%s), with its file's numbers (%s: damage %s, rate %s, range %s), in the list one picks from (%s), every file it names there (%s missing)" % [
		ID, not def.is_empty(), same, def.get("damage"), def.get("rate"), def.get("range"), ID in combat.order, its_missing.size()])
	var sound_at: String = combat.file_of(def, "sound") if not def.is_empty() else ""
	var stream: AudioStream = Mods.sound(sound_at) if sound_at != "" else null
	var own_dir := Mods.dir_of("example_weapon")
	_say(stream != null and own_dir != "" and sound_at.begins_with(own_dir) and stream.get_length() > 0.05,
		"W2 sound: its stand-in sound loads from the mod's own folder (%s, %.2f s)" % [sound_at.get_file(), stream.get_length() if stream else 0.0])
	var model_at: String = combat.file_of(def, "model") if not def.is_empty() else ""
	var model: Node3D = Mods.model(model_at) if model_at != "" else null
	_say(model != null and model_at.begins_with(Mods.dir_of("base")), "W3 model: the base game's model it borrows loads (%s, %s)" % [def.get("model", "none"), model != null])
	if model:
		model.free()

	if guest == 0 or def.is_empty():
		_say(false, "W4 host: no guest joined, or no Flamethrower" if guest == 0 else "W4 host: no Flamethrower to fire")
		_say(false, "W5 guest: no guest joined, or no Flamethrower")
		await _end()
		return

	# --- the stage: a floor in the air, the two players GAP apart, facing each other ---
	spot = main.ground(Vector3(40, 1, 44)) + Vector3.UP * 60.0
	_stage(spot)
	me.global_position = spot
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0                         # facing -z, the guest
	me.auto_move = false
	_go.rpc_id(guest, spot)
	waited = 0.0
	while not _ready_at and waited < 20.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.5)                            # (the host has where the guest stands)
	var them: Node3D = main.players.get_node_or_null(str(guest))

	# --- W4: the host fires at the guest ---
	var full: float = combat.health_of(guest)
	me.weapon = ID
	# The whole cone should stop on a wall, including the edges.
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4, 4, .2)
	shape.shape = box
	wall.add_child(shape)
	main.world.add_child(wall)
	wall.global_position = me.global_position.lerp(them.global_position, .5) + Vector3.UP
	await _wait(.2)
	combat.pull_trigger(ID, them.global_position + Vector3.UP * CHEST)
	await _wait(.25)
	_say(is_equal_approx(full, combat.health_of(guest)), "no flame damage through cover")
	wall.queue_free()
	await _wait(.25)
	_host_shots.clear()
	for i in 5:
		combat._next_shot[1] = 0.0
		combat.pull_trigger(ID, them.global_position + Vector3.UP * CHEST)
		await _wait(0.3)
	await _wait(1.0)
	var mine := _host_shots.filter(func(s): return int(s[0]) == 1 and str(s[1]) == ID)
	var hits := 0
	for s in mine:
		hits += int(s[2])
	var lost: float = full - combat.health_of(guest)
	_guest_report.clear()
	_ask_health.rpc_id(guest)
	waited = 0.0
	while _guest_report.is_empty() and waited < 5.0:
		await _wait(0.25)
		waited += 0.25
	var guest_sees := float(_guest_report.get("health", -1.0))
	var most := 1.0                             # the largest share of a hit a part takes (the head's 2.0)
	if them.get("figure") != null:
		for part in them.figure.def.get("parts", {}).values():
			most = maxf(most, float(part.get("scale", 1.0)))
	_say(mine.size() == 5 and hits >= 1 and lost > 0.0 and lost <= float(def["damage"]) * most * mine.size() + 0.01 and is_equal_approx(guest_sees, combat.health_of(guest)),
		"W4 host: the host fired it 5 times at the guest (%d shots seen as the Flamethrower, %d hits); the guest lost %.1f health (at most %.0f a hit: the file's damage, by the part's share up to %.1f), and sees %.1f of the host's %.1f" % [mine.size(), hits, lost, float(def["damage"]) * most, most, guest_sees, combat.health_of(guest)])
	combat.heal(guest)
	me.weapon = ""

	# --- W5: the guest fires at the host ---
	var host_full: float = combat.health_of(1)
	_host_shots.clear()
	_guest_report.clear()
	_fire.rpc_id(guest, me.global_position + Vector3.UP * CHEST)
	waited = 0.0
	while not _guest_report.has("shown") and waited < 20.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(1.0)
	var theirs := _host_shots.filter(func(s): return int(s[0]) == guest and str(s[1]) == ID)
	var their_hits := 0
	for s in theirs:
		their_hits += int(s[2])
	var host_lost: float = host_full - combat.health_of(1)
	var shown := int(_guest_report.get("shown", 0))
	_say(theirs.size() == 5 and their_hits >= 1 and host_lost > 0.0 and shown == 5,
		"W5 guest: the guest fired it 5 times at the host (the host took %d as the Flamethrower's, %d hits; the host lost %.1f health); the guest showed %d of its own shots at once" % [theirs.size(), their_hits, host_lost, shown])
	combat.heal(1)
	await _end()


func _end() -> void:
	print("MODWEAPON: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


func _stage(at: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(40, 1, 40)
	shape.shape = box
	body.add_child(shape)
	main.add_child(body)
	body.global_position = at + Vector3(0, -0.5, 0)


# --- calls between the two halves ---

@rpc("authority", "reliable")
func _go(at: Vector3) -> void:
	spot = at
	_stage(spot)
	var p: Node3D = main.local_player()
	p.global_position = spot + Vector3(0, 0, -GAP)
	p.velocity = Vector3.ZERO
	p.rotation.y = PI                           # facing +z, the host
	_placed.rpc_id(1)


@rpc("any_peer", "reliable")
func _placed() -> void:
	_ready_at = true


@rpc("authority", "reliable")
func _ask_health() -> void:
	_told.rpc_id(1, {"health": combat.health_of(multiplayer.get_unique_id())})


@rpc("authority", "reliable")
func _fire(at: Vector3) -> void:
	var p: Node3D = main.local_player()
	p.weapon = ID
	var before := int(combat.stats["own_at_once"])
	for i in 5:
		combat.pull_trigger(ID, at)
		await _wait(0.3)
	_told.rpc_id(1, {"shown": int(combat.stats["own_at_once"]) - before})


@rpc("any_peer", "reliable")
func _told(what: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_report.merge(what, true)


func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.local_player() == null) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	print("MODWEAPON guest: in the game after %.1f s; the Flamethrower %s" % [waited, "loaded" if combat.weapons.has(ID) else "missing"])
	waited = 0.0
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and waited < 200.0:
		await _wait(0.5)
		waited += 0.5
	print("MODWEAPON guest: done")
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("MODWEAPON %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
