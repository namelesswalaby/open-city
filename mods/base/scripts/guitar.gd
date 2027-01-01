extends Node
## A guitar on a shop's wall that anyone may pick up and play, from data alone (item 795, for Oxgate's slice:
## "a guitar to play"; The Conversation Rule: every key pressed is a note everyone near hears, and people stop).
##
## A place is a Node3D in the group "guitar_places" with the metadata "guitar", the id of a file in
## mods/base/guitars/. In a scene:
##
##     [node name="Guitar" type="Node3D" parent="." groups=["guitar_places"]]
##     transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 4, 0, -6)
##     metadata/guitar = "test_guitar"
##
## An optional "offer" selects a shop's terms from the guitar's offers. A trial is free.
## A priced practice session ends when the player puts the guitar back or the clock runs out.
## The place's origin is the floor under the hook, the wall behind it (-Z), the player standing at "stand" in
## front. Use there picks it up (the host says yes: one holder at a time); held, the keys of "notes" (1 to 8 by
## base) each play one note, a sound file of its own; Use, Crouch or Pause (anything that closes the playing)
## puts it back on its hook. The player stands still while playing. A holder who dies, leaves or is moved off
## more than "keep_near" metres has it put back by the host, and the shop says so.
##
## Every note goes to the host (pluck), which tells every machine (heard), so all hear it from the guitar where
## it is. People the host runs within "hear" metres may stop to listen ("listen_chance" of them, the same ones
## for the same guitar), facing it for "listen_secs" (core/npc.gd's watching, as for a fight).
##
##     Net.shared["guitar"] = {place key: {"holder": peer (0 on its hook), "notes", "last", "line", "listeners": [names]}}
##
## Made faults (tools/arcade.gd): --guitar-break=deaf (a guest's) hears no note it is told; --guitar-break=stuck never
## puts it back; --guitar-break=nobody: nobody stops to listen; --guitar-break=mute (a guest's) is told every note
## but finds no sound file to play; --guitar-break=backwards plays each key's note from the other end.

const SHARED := "guitar"
const GROUP := "guitar_places"
const EVERY := 0.25

var guitars: Dictionary = {}
var places: Dictionary = {}       # place key -> {"node", "conf", "xf", "holder", "body", "sound", "voice", "heard"}
var broke := {}
var cleared: Dictionary = {}    # the same room mesh can be used again when the square comes back
var held := ""                    # this machine's player holds the guitar of this place key
var heard_count: Dictionary = {}  # place key -> notes this machine has heard (for checks)
const KEEP_PLAYED := 32           # how many of a guitar's last notes `played` keeps: it grew for as long as anybody played (Codex, 2026-12-23)
var played: Dictionary = {}       # place key -> [[note, the stream's instance id]] for the last notes really playing here (checks)
var _look := 0.0


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--guitar-break="):
			broke[arg.get_slice("=", 1)] = true
	for id in Mods.data_by_id("guitars"):
		var d: Dictionary = Mods.data_by_id("guitars")[id]
		if d.has("notes") and d.has("hook"):
			guitars[str(id)] = d
	if not guitars.is_empty():
		add_to_group("offer_providers")


static func record() -> Dictionary:
	return Net.shared.get(SHARED, {})


static func key_of(id: String, at: Vector3) -> String:
	return "%s@%d,%d" % [id, roundi(at.x), roundi(at.z)]


static func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


func _find() -> void:
	var seen := {}
	for n in get_tree().get_nodes_in_group(GROUP):
		if not n is Node3D or not n.is_inside_tree() or n.is_queued_for_deletion():
			continue
		var id := str(n.get_meta("guitar", ""))
		if not guitars.has(id):
			continue
		var k := key_of(id, (n as Node3D).global_position)
		seen[k] = true
		if not places.has(k) or places[k]["node"] != n:
			_show(k, n, guitars[id])
	for k in places.keys():
		if not seen.has(k):
			if is_instance_valid(places[k]["holder"]):
				places[k]["holder"].queue_free()
			places.erase(k)


func _box(parent: Node3D, size: Vector3, at: Vector3, c: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.5
	b.material = m
	mi.mesh = b
	mi.position = at
	parent.add_child(mi)
	return mi


func _show(k: String, n: Node3D, conf: Dictionary) -> void:
	var offer: Dictionary = conf.get("offers", {}).get(n.get_meta("offer", ""), {})
	if n.has_meta("offer") and offer.is_empty():
		push_error("Unknown guitar offer: " + str(n.get_meta("offer")))
		return
	if not offer.is_empty():
		conf = conf.duplicate(true)
		conf["offer"] = offer
		conf["lines"]["take"] = offer["take"]
		_clear_display(n.get_parent())
	var xf := n.global_transform.orthonormalized()
	var holder := Node3D.new()
	holder.name = "Guitar_" + k.validate_node_name()
	add_child(holder)
	holder.global_transform = xf
	var body := Node3D.new()                  # the guitar: its neck up, its face to +Z
	body.name = "Body"
	var model := str(conf.get("model", ""))
	if model.is_empty():
		_box(holder, Vector3(0.2, 0.06, 0.1), _v(conf["hook"]) + Vector3(0, 0.02, -0.05), Color(0.3, 0.3, 0.32))      # the hook
		var wood := Color.html(str(conf.get("colour", "#a0522d")))
		_box(body, Vector3(0.36, 0.44, 0.09), Vector3(0, -0.45, 0), wood)
		_box(body, Vector3(0.06, 0.5, 0.04), Vector3(0, 0.0, 0.01), Color(0.25, 0.15, 0.08))
		_box(body, Vector3(0.09, 0.1, 0.04), Vector3(0, 0.29, 0.01), Color(0.15, 0.1, 0.05))
	else:
		var instrument := Mods.model(Mods.dir_of("base").path_join(model))
		if instrument != null:
			body.add_child(instrument)
			# The optional Hook mesh shares the guitar's origin but stays on the wall.
			var hook := instrument.get_node_or_null("Hook") as Node3D
			if hook != null:
				hook.reparent(holder, false)
				hook.position += _v(conf["hook"])
		else:
			push_error("Cannot load guitar model " + model)
	holder.add_child(body)
	var voice := Label3D.new()
	voice.name = "Voice"
	voice.position = _v(conf["voice"])
	voice.font_size = 28
	voice.pixel_size = 0.003
	voice.outline_size = 6
	voice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	holder.add_child(voice)
	var sound := AudioStreamPlayer3D.new()
	sound.name = "Sound"
	sound.bus = "Ambience"      # (played in the world, not on the radio: the menu's "Ambience")
	sound.unit_size = float(conf.get("unit_size", 5.0))
	sound.max_polyphony = 6
	body.add_child(sound)
	places[k] = {"node": n, "conf": conf, "xf": xf, "holder": holder, "body": body, "sound": sound, "voice": voice}
	_place_body(k)


## The shop kit's window goods alone have alternate UVs (art/lib/oc_painter_main.py,
## more_goods). Leave the shelves, walls and glass in place and draw only the room.
func _clear_display(shop: Node) -> void:
	var room := shop.get_node_or_null("inside") as MeshInstance3D
	if room == null or room.mesh == null or room.mesh.get_surface_count() != 1:
		return
	var source := room.mesh
	if source in cleared.values():
		return
	if not cleared.has(source):
		var arrays := source.surface_get_arrays(0)
		if arrays[Mesh.ARRAY_TEX_UV2] == null or arrays[Mesh.ARRAY_INDEX] == null:
			return
		var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var alternate: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if alternate.size() != uv.size():
			return
		var keep := PackedInt32Array()
		for i in range(0, indices.size(), 3):
			var a := indices[i]
			if uv[a].is_equal_approx(alternate[a]):
				keep.append_array(indices.slice(i, i + 3))
		if keep.is_empty() or keep.size() == indices.size():
			return
		arrays[Mesh.ARRAY_INDEX] = keep
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(0, source.surface_get_material(0))
		cleared[source] = mesh
	room.mesh = cleared[source]


func _near(k: String, p: Node3D, metres: float) -> bool:
	var pl: Dictionary = places[k]
	var at: Vector3 = pl["xf"] * _v(pl["conf"]["stand"])
	return Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length() <= metres and absf(p.global_position.y - at.y) < 2.0


func offers_for(player: Node3D) -> Array:
	var out: Array = []
	if held != "":
		return out
	for k in places:
		var conf: Dictionary = places[k]["conf"]
		if int(record().get(k, {}).get("holder", 0)) != 0 or not _near(k, player, float(conf.get("reach", 1.3))):
			continue
		var label := str(conf["lines"]["offer"])
		if conf.has("offer"):
			var offer: Dictionary = conf["offer"]
			label = str(offer["label"])
			if offer.has("price"):
				var economy = get_tree().current_scene.economy
				var price := int(offer["price"])
				label = label % (economy.shown(price) if economy != null else "$%d" % price)
		out.append({"verb": "guitar", "label": label, "at": places[k]["xf"] * _v(conf["hook"]),
			"thing": self, "do": _ask.bind(k)})
	return out


func _ask(k: String) -> void:
	request_take.rpc_id(1, k)


func _put(k: String, rec: Dictionary) -> void:
	var all := record().duplicate()
	all[k] = rec
	Net.share(SHARED, all)


func _rec(k: String) -> Dictionary:
	return (record().get(k, {"holder": 0, "notes": 0, "last": -1, "line": "", "listeners": []}) as Dictionary).duplicate(true)


func _player(id: int) -> Node3D:
	var main := get_tree().current_scene
	return main.players.get_node_or_null(str(id)) as Node3D if main != null and main.get("players") != null else null


@rpc("any_peer", "call_local", "reliable")
func request_take(k: String) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var id := Net.sender()
	var p := _player(id)
	var rec := _rec(k)
	var conf: Dictionary = places[k]["conf"]
	if p == null or bool(p.get("dead")) or p.get("vehicle") != null or int(rec["holder"]) != 0 or not _near(k, p, float(conf.get("reach", 1.3))):
		return
	var offer: Dictionary = conf.get("offer", {})
	if offer.has("price"):
		var economy = get_tree().current_scene.economy
		if economy == null or not economy.charge("peer %d" % id, int(offer["price"]), "town", str(offer["goods"])):
			rec["line"] = offer["short"]
			_put(k, rec)
			return
		rec["until"] = _hour() + float(offer["hours"])
	rec["holder"] = id
	rec["line"] = str(conf["lines"]["take"])
	rec["listeners"] = []
	_put(k, rec)


@rpc("any_peer", "call_local", "reliable")
func request_back(k: String) -> void:
	if not multiplayer.is_server() or not places.has(k) or broke.has("stuck"):
		return
	var rec := _rec(k)
	if int(rec["holder"]) != Net.sender():
		return
	rec["holder"] = 0
	rec["line"] = str(places[k]["conf"]["lines"]["back"])
	_put(k, rec)


@rpc("any_peer", "call_local", "reliable")
func pluck(k: String, i: int) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var rec := _rec(k)
	var conf: Dictionary = places[k]["conf"]
	if int(rec["holder"]) != Net.sender() or i < 0 or i >= (conf["notes"] as Array).size():
		return
	rec["notes"] = int(rec["notes"]) + 1
	rec["last"] = i
	heard.rpc(k, i, Net.sender())
	_listen(k, rec)
	_put(k, rec)


## Every machine: a note played on the guitar of place k (the player who played it heard it already).
@rpc("authority", "call_local", "reliable")
func heard(k: String, i: int, by: int) -> void:
	if not places.has(k) or (broke.has("deaf") and not multiplayer.is_server()):
		return                        # (made fault: a guest hears nothing)
	heard_count[k] = int(heard_count.get(k, 0)) + 1
	if by != multiplayer.get_unique_id():
		_note(k, i)


func _note(k: String, i: int) -> void:
	var conf: Dictionary = places[k]["conf"]
	var s: AudioStreamPlayer3D = places[k]["sound"]
	if broke.has("backwards"):
		i = (conf["notes"] as Array).size() - 1 - i       # (made fault: the keys play the wrong notes)
	var file := str(conf["notes"][i]["sound"])
	if broke.has("mute") and not multiplayer.is_server():
		file += ".missing"                                 # (made fault: a guest finds no sound to play)
	s.stream = Mods.sound(Mods.dir_of("base").path_join(file))
	if s.stream != null:
		s.play()
		if s.playing:
			if not played.has(k):
				played[k] = []
			played[k].append([i, s.stream.get_instance_id()])
			if (played[k] as Array).size() > KEEP_PLAYED and not broke.has("hoard"):      # (made fault: every note kept, as before)
				(played[k] as Array).pop_front()


## For checks: did this machine really play notes 0 .. n-1 of place k, in order, each from its own file?
func played_ok(k: String, n: int) -> bool:
	if not places.has(k):
		return false
	var want: Array = []
	for i in n:
		var st: AudioStream = Mods.sound(Mods.dir_of("base").path_join(str(places[k]["conf"]["notes"][i]["sound"])))
		if st == null:
			return false
		want.append([i, st.get_instance_id()])
	return played.get(k, []) == want


## The host: people near enough stop to listen, the same ones for the same guitar.
func _listen(k: String, rec: Dictionary) -> void:
	if broke.has("nobody"):
		return
	var main := get_tree().current_scene
	if main == null or main.get("entities") == null:
		return
	var conf: Dictionary = places[k]["conf"]
	var at: Vector3 = (places[k]["body"] as Node3D).global_position
	var ls: Array = rec["listeners"]
	var span: Array = conf.get("listen_secs", [6, 10])
	for e in main.entities.get_children():
		if not e is Node3D or not "watching" in e or bool(e.get("dead")) or float(e.get("scared")) > 0.0 or float(e.get("angry")) > 0.0:
			continue
		if (e as Node3D).global_position.distance_to(at) > float(conf.get("hear", 12.0)):
			continue
		if absi(hash("%s|%s" % [k, e.name])) % 100 >= int(float(conf.get("listen_chance", 0.6)) * 100.0):
			continue
		e.set("watching", maxf(float(e.get("watching")), lerpf(float(span[0]), float(span[1]), float(absi(hash(e.name)) % 100) / 100.0)))
		e.set("_watch_at", at)
		if not ls.has(str(e.name)):
			ls.append(str(e.name))
			rec["line"] = str(conf["lines"]["listen"]) % ls.size() if ls.size() > 1 else str(conf["lines"]["listen_one"])
			Hooks.emit("npc_listening", {"entity": e, "at": at})


func _process(delta: float) -> void:
	if guitars.is_empty():
		return
	_play()
	for k in places:
		_place_body(k)
	_look -= delta
	if _look > 0.0:
		return
	_look = EVERY
	_find()
	if multiplayer.is_server():
		_host()
	for k in places:
		var notice: String = places[k]["conf"].get("offer", {}).get("notice", "")
		(places[k]["voice"] as Label3D).text = str(record().get(k, {}).get("line", notice))


## Where the guitar is drawn, on every machine: on its hook, or held up in front of whoever the host says holds it.
func _place_body(k: String) -> void:
	var pl: Dictionary = places[k]
	if not is_instance_valid(pl["body"]):
		return
	var body: Node3D = pl["body"]
	var p := _player(int(record().get(k, {}).get("holder", 0)))
	if p != null:
		var b := p.global_basis.orthonormalized()
		body.global_transform = Transform3D(b.rotated(b.z, -1.1), p.global_position + b * Vector3(0.0, 1.15, -0.35))
	else:
		body.transform = Transform3D(Basis(), _v(pl["conf"]["hook"]))


func _hour() -> float:
	return 24.0 * int(Net.shared.get("day", 0)) + float(Rules.get_value("base:time_of_day", 13.0))


## The host: a guitar is never left held by nobody, nor carried out of the shop.
func _host() -> void:
	for k in places:
		var rec := _rec(k)
		var id := int(rec["holder"])
		if id == 0 or broke.has("stuck"):
			continue
		var p := _player(id)
		var conf: Dictionary = places[k]["conf"]
		if rec.has("until") and _hour() >= float(rec["until"]):
			rec["holder"] = 0
			rec["line"] = conf["offer"]["expired"]
			_put(k, rec)
			continue
		if p == null or bool(p.get("dead")) or not _near(k, p, float(conf.get("keep_near", 3.0))):
			rec["holder"] = 0
			rec["line"] = str(conf["lines"]["stays"])
			_put(k, rec)


## This machine's own player: picking up starts the playing, the note keys, putting it back.
func _play() -> void:
	var main := get_tree().current_scene
	var me: Node3D = main.local_player() if main != null and main.has_method("local_player") else null
	if me == null:
		return
	var peer := int(me.get("peer_id"))
	if held == "":
		for k in places:
			if int(record().get(k, {}).get("holder", 0)) == peer:
				held = k
				if main.has_method("_set_ui_open"):
					main.call("_set_ui_open", true)
				return
		return
	if not places.has(held) or int(record().get(held, {}).get("holder", 0)) != peer:
		_stop(main)
		return
	var leave: bool = not Net.ui_open or bool(me.get("dead"))
	for a in ["use", "crouch"]:
		if InputMap.has_action(a) and Input.is_action_just_pressed(a):
			leave = true
	if leave:
		request_back.rpc_id(1, held)
		if not broke.has("stuck"):
			_stop(main)
		return
	var notes: Array = places[held]["conf"]["notes"]
	for i in notes.size():
		var a := str(notes[i]["action"])
		if InputMap.has_action(a) and Input.is_action_just_pressed(a):
			play_note(i)


## Plays note i on the guitar this machine's player holds (the keys, or a check).
func play_note(i: int) -> void:
	if held == "":
		return
	_note(held, i)
	pluck.rpc_id(1, held, i)


func _stop(main: Node) -> void:
	held = ""
	if Net.ui_open and main != null and main.has_method("_set_ui_open"):
		main.call("_set_ui_open", false)
