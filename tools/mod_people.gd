extends Node
## Check: people made by a modder from mods/base/npcs/README.md alone (mods/example_people/, the
## Dockhand and the Jogger) walk the street beside the base game's and behave by their own nerve and
## temper (P98).
##     host:  godot --headless --path . -- --host --modpeople --port=24611
##     guest: godot --headless --path . -- --join=127.0.0.1 --modpeople --port=24611
## The host leads and checks; the guest reports what it draws:
##   P1 loaded   both kinds are in the game as people on foot, with their file's nerve and temper
##   P2 share    the street's pick gives each kind its "street_share" of walkers (4000 even rolls),
##               and with the Pedestrians rule up, both are put out on the pavements by the game's
##               own street filler, each with nerve and temper inside its file's range
##   P3 clothes  "own_clothes": a Dockhand handed the wardrobe's clothes in its spawn data still wears
##               its own hi-vis and hard hat; a base pedestrian handed the same wears the wardrobe's
##   P4 guest    the guest draws every one of those the host's way: the same shirt, the hard hat
##   P5 a blow   punched with fists, at least 4 of 5 Dockhands go after the player; all 5 Joggers run
##   P6 a shot   a shot 50 m off (a 55 m noise) sends all 5 Joggers running and none of the Dockhands
## Each prints one MODPEOPLE line; the last is MODPEOPLE: PASS or MODPEOPLE: FAIL (n).
## To show it can fail: --skip-mod=example_people (every verdict fails).

const MOD := "example_people"
const DOCK := "example_people:dockhand"
const JOG := "example_people:jogger"
const Ambient := preload("res://mods/base/scripts/ambient.gd")
const Look := preload("res://core/look.gd")

var main: Node
var failed := 0
var guest := 0
var _guest_report: Dictionary = {}


func run(m: Node) -> void:
	main = m
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:health_regen"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 40.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != 1:
			guest = int(p.peer_id)
	print("MODPEOPLE a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])

	# --- P1: loaded ---
	var files := {}
	for id in [DOCK, JOG]:
		var path := Mods.dir_of(MOD).path_join("npcs/%s.json" % id.get_slice(":", 1)) if Mods.dir_of(MOD) != "" else ""
		files[id] = JSON.parse_string(FileAccess.get_file_as_string(path)) if path != "" and FileAccess.file_exists(path) else {}
	var loaded := true
	for id in [DOCK, JOG]:
		var d: Dictionary = Mods.defs.get(id, {})
		loaded = loaded and not d.is_empty() and str(d.get("kind", "")) == "npc" and not d.get("no_ambient", false) \
			and not (files[id] as Dictionary).is_empty() and d.get("nerve") == files[id].get("nerve") and d.get("temper") == files[id].get("temper")
	_say(loaded, "P1 loaded: %s and %s are people on foot with their file's nerve and temper (%s, %s)" % [DOCK, JOG, Mods.defs.get(DOCK, {}).get("nerve"), Mods.defs.get(JOG, {}).get("nerve")])

	# --- P2: their share of the street ---
	var kinds: Array = []
	for id in Mods.defs:
		if str(Mods.defs[id].get("kind", "")) == "npc" and not Mods.defs[id].get("no_ambient", false):
			kinds.append(id)
	var total := 0.0
	for id in kinds:
		total += maxf(0.0, float(Mods.defs[id].get("street_share", 1.0)))
	var counts := {}
	var rolls := 4000
	for i in rolls:
		var k := Ambient.walker_kind(kinds, (i + 0.5) / rolls)
		counts[k] = int(counts.get(k, 0)) + 1
	var even := not kinds.is_empty()
	var said: Array = []
	for id in kinds:
		var want := maxf(0.0, float(Mods.defs[id].get("street_share", 1.0))) / maxf(total, 0.001)
		var got := float(counts.get(id, 0)) / rolls
		even = even and absf(got - want) < 0.01
		said.append("%s %.3f of %.3f" % [id, got, want])
	var seen := {DOCK: 0, JOG: 0}
	var in_range := true
	var walkers: Array = []
	if loaded:
		Rules.set_value("base:pedestrians", 60)
		var t := 0.0
		while t < 45.0 and (seen[DOCK] < 2 or seen[JOG] < 2):
			await _wait(1.0)
			t += 1.0
			for n in get_tree().get_nodes_in_group("npcs"):
				if n in walkers or not (str(n.def_id) in [DOCK, JOG]) or n.dead:
					continue
				walkers.append(n)
				seen[str(n.def_id)] += 1
				var d: Dictionary = Mods.defs[n.def_id]
				in_range = in_range and n.nerve >= float(d["nerve"][0]) - 0.001 and n.nerve <= float(d["nerve"][1]) + 0.001 \
					and n.temper >= float(d["temper"][0]) - 0.001 and n.temper <= float(d["temper"][1]) + 0.001
		print("MODPEOPLE street: %d people on foot, after %.0f s" % [get_tree().get_nodes_in_group("npcs").size(), t])
	_say(even and seen[DOCK] >= 1 and seen[JOG] >= 1 and in_range, "P2 share: the pick gives each kind its street_share (%s); in the street %d Dockhands and %d Joggers, nerve and temper in their ranges (%s)" % [", ".join(said), seen[DOCK], seen[JOG], in_range])

	# --- P3: their own clothes ---
	var spot: Vector3 = me.global_position
	var wardrobe := {"colors": {"shirt": "#101010", "trousers": "#101010"}, "pieces": {"hair": "hair_long"}}
	var dock: Node = main.spawn_entity({"id": DOCK, "xform": Transform3D(Basis(), spot + Vector3(6, 0.5, 6)), "path": [spot + Vector3(6, 0, 6)], "transient": true, "armed": false}.merged(wardrobe)) if loaded else null
	var ped: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3(-6, 0.5, 6)), "path": [spot + Vector3(-6, 0, 6)], "transient": true, "armed": false}.merged(wardrobe))
	await _wait(0.5)
	var dock_shirt := _shirt(dock)
	var ped_shirt := _shirt(ped)
	var dock_hat := str(dock.figure.look.get("hair", "")) if dock != null and dock.figure != null else "none"
	var own := dock != null and Array(Mods.defs[DOCK].get("colors", [])).any(func(c): return Color(c).is_equal_approx(Color(dock_shirt)))
	_say(own and dock_hat == "hat" and ped_shirt == Color("#101010").to_html(false), "P3 clothes: a Dockhand handed the wardrobe's clothes wears its own (shirt %s, %s), a base pedestrian the wardrobe's (%s)" % [dock_shirt, dock_hat, ped_shirt])

	# --- P4: the guest draws them the same ---
	var want := {}
	for n in walkers + ([dock] if dock != null else []):
		if is_instance_valid(n) and n.figure != null:
			want[str(n.name)] = [_shirt(n), str(n.figure.look.get("hair", ""))]
	if guest != 0 and not want.is_empty():
		_ask.rpc_id(guest, want.keys())
		var t2 := 0.0
		while _guest_report.is_empty() and t2 < 15.0:
			await _wait(0.5)
			t2 += 0.5
	var same := 0
	var hats := true
	for k in want:
		var theirs: Variant = _guest_report.get(k)
		if theirs is Array and theirs[0] == want[k][0] and theirs[1] == want[k][1]:
			same += 1
		elif theirs is Array:
			print("MODPEOPLE guest differs: %s host %s guest %s" % [k, want[k], theirs])
	_say(guest != 0 and not want.is_empty() and same == want.size(), "P4 guest: the guest draws %d of %d of them as the host does (shirt, hard hat)" % [same, want.size()])

	# --- P5 and P6: a blow and a shot ---
	Rules.set_value("base:pedestrians", 0)
	for n in walkers:
		if is_instance_valid(n):
			n.queue_free()
	var far := spot + Vector3(0, 0, 60)
	var docks: Array = []
	var jogs: Array = []
	if loaded:
		for i in 5:
			for pair in [[DOCK, docks, -8.0], [JOG, jogs, 8.0]]:
				var at: Vector3 = far + Vector3(pair[2] + i * 0.3, 0.5, i * 6.0)
				var n: Node = main.spawn_entity({"id": pair[0], "xform": Transform3D(Basis(), at), "path": [at], "transient": true, "armed": false, "pick": 1000 + i * 37})
				if n:
					pair[1].append(n)
	await _wait(1.0)
	me.global_position = far + Vector3(0, 1, -20)
	for n in docks + jogs:
		n.hurt(4.0, 1, {"weapon": "base:fists", "from": n.global_position + Vector3(0, 0, -1.2)})
	await _wait(0.3)
	var after := docks.filter(func(n): return is_instance_valid(n) and n.angry > 0.0 and n.foe == 1).size()
	var ran := jogs.filter(func(n): return is_instance_valid(n) and n.scared > 0.0 and n.angry <= 0.0).size()
	_say(loaded and after >= 4 and ran == 5, "P5 a blow: punched, %d of 5 Dockhands go after the player, %d of 5 Joggers run" % [after, ran])
	for n in docks + jogs:
		n.calm()
		n.scared = 0.0
	await _wait(0.3)
	var bang := far + Vector3(0, 1, -50)
	for n in docks + jogs:
		n.hear_shot(n.global_position + (bang - far), 55.0, 1)
	var dock_ran := docks.filter(func(n): return is_instance_valid(n) and n.scared > 0.0).size()
	var jog_ran := jogs.filter(func(n): return is_instance_valid(n) and n.scared > 0.0).size()
	_say(loaded and jog_ran == 5 and dock_ran == 0, "P6 a shot: 50 m off with a 55 m noise, %d of 5 Joggers run and %d of 5 Dockhands" % [jog_ran, dock_ran])
	await _end()


func _shirt(n: Node) -> String:
	if n == null or not is_instance_valid(n) or n.figure == null or not n.figure.roles.has("shirt"):
		return "none"
	return Look.color_of(n.figure.roles["shirt"]).to_html(false)


func _end() -> void:
	print("MODPEOPLE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	get_tree().quit(1 if failed else 0)


# --- calls between the two halves ---

@rpc("authority", "reliable")
func _ask(names: Array) -> void:
	await _wait(1.0)       # (the last spawned reaches the guest)
	var out := {}
	for k in names:
		var n: Node = main.entities.get_node_or_null(str(k))
		if n != null and n.get("figure") != null:
			out[k] = [_shirt(n), str(n.figure.look.get("hair", ""))]
	_told.rpc_id(1, out)


@rpc("any_peer", "reliable")
func _told(what: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_report.merge(what, true)


func _guest_half() -> void:
	var waited := 0.0
	while (not main.in_game or main.local_player() == null) and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	print("MODPEOPLE guest: in the game after %.1f s; the Dockhand %s" % [waited, "loaded" if Mods.defs.has(DOCK) else "missing"])
	waited = 0.0
	while multiplayer.multiplayer_peer != null and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and waited < 200.0:
		await _wait(0.5)
		waited += 0.5
	print("MODPEOPLE guest: done")
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("MODPEOPLE %s %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
