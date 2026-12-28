extends Node
## An arcade cabinet, from data alone (item 795, for Oxgate's slice: "an arcade cabinet"; The Conversation Rule:
## the coin clinks, the screen answers every press, the high score names who beat it).
##
## A place is a Node3D anywhere in the world in the group "arcade_places" with the metadata "arcade", the id of a
## file in mods/base/arcades/. In a scene:
##
##     [node name="Arcade" type="Node3D" parent="." groups=["arcade_places"]]
##     transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, -6)
##     metadata/arcade = "test_arcade"
##
## The place's origin is the cabinet's foot, its screen facing +Z, the player standing in front of it. The file
## says the price, the game's numbers, where the screen and the words are, the sounds and the lines.
## tools/arcade_place.tscn is the test place: a cabinet and a guitar and nothing else.
##
## The game, "Cone Run" (original): a car at the foot of a road of `lanes` lanes; cones come down it a row every
## `tick` seconds; Left and Right change lane; each row of cones passed scores its cones; the first cone hit ends
## it. Everything about a game follows from three things, so every machine draws the same game from them alone:
## its seed (which lanes the cones are in: cones()), its moves ([[tick, lane]]) and the tick it has reached.
##
## Who decides: the host. Use at the cabinet asks the host, which takes the coin (core/economy.gd) and starts a
## game for that player. The player's own machine runs the game's clock and predicts it (as it does its own
## body), and sends each tick and lane to the host (step), which takes a tick no faster than the clock allows,
## works the game out itself, and says when it is over and what it scored. A player who stops sending (gone,
## hung) still has the clock run on by the host, so the cones come and the game ends: a cabinet is never left held.
## Use, Crouch or Pause (anything that closes the game's screen) walks away: the game ends where it is.
## The host keeps the best `best_kept` scores, drawn on the cabinet for everyone, and in user://arcade_best.json
## (not while a check runs).
##
##     Net.shared["arcade"] = {place key: {"player": peer (0 none), "seed", "moves": [[tick, lane]], "tick",
##                            "over": tick or -1, "score", "best": [[name, score]], "line", "games"}}
##
## Made faults (tools/arcade.gd): --arcade-break=free takes no coin; --arcade-break=stuck never lets the player
## walk away; --arcade-break=guest (a guest's) never redraws the screen after the first picture; --arcade-break=still
## (a guest's) holds the screen still while a game runs and draws only its game over.

const SHARED := "arcade"
const GROUP := "arcade_places"
const EVERY := 0.25
const SAVE := "user://arcade_best.json"

var arcades: Dictionary = {}      # id -> its file
var places: Dictionary = {}       # place key -> {"node", "conf", "xf", "holder", "screen", "voice", "score", "best", "sig", "drawn"}
var broke := {}
var checking := false             # a check runs: the best scores are neither read nor written
var mine := {}                    # this machine's own game: {"k", "t" (s into the tick), "tick", "moves", "seed", "sent"}
var _look := 0.0
var _host_t: Dictionary = {}      # host: place key -> {"since": s since the game started, "heard": s since the last step}
var _saved: Dictionary = {}       # the best scores read from SAVE: place key -> [[name, score]]


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--arcade-break="):
			broke[arg.get_slice("=", 1)] = true
		if arg.begins_with("--arcade-check"):
			checking = true
	for id in Mods.data_by_id("arcades"):
		var d: Dictionary = Mods.data_by_id("arcades")[id]
		if d.has("game") and d.has("price"):
			arcades[str(id)] = d
	if arcades.is_empty():
		return
	if not checking and FileAccess.file_exists(SAVE):
		var got = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
		if got is Dictionary:
			_saved = got
	add_to_group("offer_providers")


static func record() -> Dictionary:
	return Net.shared.get(SHARED, {})


static func key_of(id: String, at: Vector3) -> String:
	return "%s@%d,%d" % [id, roundi(at.x), roundi(at.z)]


static func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


# --- the game itself: the same on every machine, from the seed, the moves and the tick ---

## The lanes holding a cone in the row that came onto the road at tick k.
static func cones(g: Dictionary, seed: int, k: int) -> Array:
	if k < int(g.get("clear", 6)) or k % int(g.get("row_every", 2)) != 0:
		return []
	var lanes := int(g["lanes"])
	var h: int = absi(hash("%d|%d" % [seed, k]))
	var out := [h % lanes]
	if k >= int(g.get("two_after", 40)) and (h / 7) % 3 == 0:
		out.append((int(out[0]) + 1 + (h / 11) % (lanes - 1)) % lanes)
	return out


static func lane_at(moves: Array, n: int) -> int:
	var lane := 1
	for m: Array in moves:
		if int(m[0]) <= n:
			lane = int(m[1])
	return lane


## Where a game stands at tick `upto`: {"over": the tick a cone was hit or -1, "score"}.
static func result(g: Dictionary, seed: int, moves: Array, upto: int) -> Dictionary:
	var rows := int(g["rows"])
	var score := 0
	for n in range(rows - 1, upto + 1):
		var cs := cones(g, seed, n - (rows - 1))
		if cs.has(lane_at(moves, n)):
			return {"over": n, "score": score}
		score += cs.size()
	return {"over": -1, "score": score}


## The screen's picture of a game at tick n: a road `lanes` cells wide and `rows` high, cones, the car at the foot.
static func picture(g: Dictionary, seed: int, moves: Array, n: int, over: bool) -> Image:
	var lanes := int(g["lanes"])
	var rows := int(g["rows"])
	var cw := 8
	var ch := 6
	var img := Image.create(lanes * cw, rows * ch, false, Image.FORMAT_RGB8)
	img.fill(Color(0.12, 0.12, 0.14))
	for l in range(1, lanes):
		for y in range(0, rows * ch, 4):
			img.set_pixel(l * cw, y, Color(0.8, 0.8, 0.7))
	if seed >= 0:
		for r in rows:
			for lane in cones(g, seed, n - r):
				img.fill_rect(Rect2i(int(lane) * cw + 2, (rows - 1 - r) * ch + 1, cw - 4, ch - 2), Color(1.0, 0.5, 0.1))
		var me := lane_at(moves, n)
		img.fill_rect(Rect2i(me * cw + 1, (rows - 1) * ch, cw - 2, ch), Color(0.9, 0.15, 0.15) if over else Color(0.2, 0.85, 0.95))
	if over:
		for y in rows * ch:
			for x in lanes * cw:
				img.set_pixel(x, y, img.get_pixel(x, y).lerp(Color(0.6, 0.0, 0.0), 0.35))
	return img


# --- the places in the world, found by their group ---

func _find() -> void:
	var seen := {}
	for n in get_tree().get_nodes_in_group(GROUP):
		if not n is Node3D or not n.is_inside_tree() or n.is_queued_for_deletion():
			continue
		var id := str(n.get_meta("arcade", ""))
		if not arcades.has(id):
			continue
		var k := key_of(id, (n as Node3D).global_position)
		seen[k] = true
		if not places.has(k) or places[k]["node"] != n:
			_show(k, n, arcades[id])
	for k in places.keys():
		if not seen.has(k):
			if is_instance_valid(places[k]["holder"]):
				places[k]["holder"].queue_free()
			places.erase(k)


func _box(parent: Node3D, name: String, size: Vector3, at: Vector3, c: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var b := BoxMesh.new()
	b.size = size
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.7
	b.material = m
	mi.mesh = b
	mi.position = at
	parent.add_child(mi)
	return mi


func _label(parent: Node3D, name: String, at: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new()
	l.name = name
	l.position = at
	l.font_size = size
	l.pixel_size = 0.003
	l.outline_size = 6
	l.modulate = c
	parent.add_child(l)
	return l


func _show(k: String, n: Node3D, conf: Dictionary) -> void:
	var xf := n.global_transform.orthonormalized()
	var holder := Node3D.new()
	holder.name = "Arcade_" + k.validate_node_name()
	add_child(holder)
	holder.global_transform = xf
	var body: Color = Color.html(str(conf.get("colour", "#2a3a8a")))
	_box(holder, "Cabinet", Vector3(0.75, 1.8, 0.7), Vector3(0, 0.9, 0), body)
	_box(holder, "Panel", Vector3(0.75, 0.08, 0.3), Vector3(0, 1.0, 0.45), body.darkened(0.3))
	var st := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(0.75, 1.8, 0.7)
	shape.shape = bs
	shape.position = Vector3(0, 0.9, 0)
	st.add_child(shape)
	holder.add_child(st)
	var sc: Dictionary = conf["screen"]
	var screen := MeshInstance3D.new()
	screen.name = "Screen"
	var q := QuadMesh.new()
	q.size = Vector2(float(sc["size"][0]), float(sc["size"][1]))
	screen.mesh = q
	screen.position = _v(sc["at"])
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
	var g: Dictionary = conf["game"]
	m.albedo_texture = ImageTexture.create_from_image(picture(g, -1, [], 0, false))
	screen.material_override = m
	holder.add_child(screen)
	var at := _v(sc["at"])
	var top := at + Vector3(0, float(sc["size"][1]) * 0.5 + 0.12, 0.01)
	var title := _label(holder, "Title", _v(conf.get("marquee", [0, 1.95, 0.36])), 40, Color(1.0, 0.85, 0.3))
	title.text = str(conf.get("title", ""))
	var score := _label(holder, "Score", top, 24, Color(0.9, 1.0, 0.9))
	var best := _label(holder, "Best", at + Vector3(0, -float(sc["size"][1]) * 0.5 - 0.15, 0.01), 18, Color(1.0, 0.9, 0.6))
	var voice := _label(holder, "Voice", _v(conf["voice"]), 28, Color(1.0, 0.93, 0.75))
	voice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	# Optional fixed signs in cabinet space. Wrap the drawing only, retaining the
	# original strings for guests. Width and em are in metres, like the screen.
	for lettering: Label3D in [title, score, best, voice]:
		var spec: Dictionary = conf.get("labels", {}).get(str(lettering.name), {})
		if spec.is_empty():
			continue
		if spec.has("at"):
			lettering.position = _v(spec["at"])
		lettering.billboard = BaseMaterial3D.BILLBOARD_DISABLED
		lettering.font_size = 40
		lettering.outline_size = 4
		lettering.pixel_size = float(spec["em"]) / float(lettering.font_size)
		lettering.width = float(spec["width"]) / lettering.pixel_size
		if spec.has("spacing"):
			lettering.line_spacing = float(spec["spacing"])
		lettering.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var sound := AudioStreamPlayer3D.new()
	sound.name = "Sound"
	sound.bus = "Ambience"      # (a machine's own sound: the menu's "Ambience")
	sound.position = at
	sound.unit_size = 6.0
	holder.add_child(sound)
	places[k] = {"node": n, "conf": conf, "xf": xf, "holder": holder, "screen": screen, "voice": voice,
		"score": score, "best": best, "sound": sound, "sig": "", "drawn": "-", "heard": {}}


func _near(k: String, p: Node3D, mult := 1.0) -> bool:
	var pl: Dictionary = places[k]
	var at: Vector3 = pl["xf"] * _v(pl["conf"]["stand"])
	return Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length() <= float(pl["conf"].get("reach", 1.3)) * mult \
		and absf(p.global_position.y - at.y) < 2.0


# --- the coin ---

func offers_for(player: Node3D) -> Array:
	var out: Array = []
	if not mine.is_empty():
		return out
	for k in places:
		var rec: Dictionary = record().get(k, {})
		if int(rec.get("player", 0)) != 0 or not _near(k, player):
			continue
		var conf: Dictionary = places[k]["conf"]
		out.append({"verb": "arcade", "label": "Play %s (%s)" % [str(conf.get("title", "the game")), _price(conf)],
			"at": places[k]["xf"] * _v(conf["stand"]), "thing": self, "do": _ask.bind(k)})
	return out


func _price(conf: Dictionary) -> String:
	var main := get_tree().current_scene
	var e = main.get("economy") if main != null else null
	return e.shown(int(conf["price"])) if e != null and e.has_method("shown") else "$%d" % int(conf["price"])


func _ask(k: String) -> void:
	request_play.rpc_id(1, k)


func _blank(k: String) -> Dictionary:
	return {"player": 0, "seed": -1, "moves": [], "tick": 0, "over": -1, "score": 0, "best": _saved.get(k, []), "line": "", "games": 0}


@rpc("any_peer", "call_local", "reliable")
func request_play(k: String) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var id := Net.sender()
	var main := get_tree().current_scene
	var p := main.players.get_node_or_null(str(id)) as Node3D if main != null else null
	var rec: Dictionary = (record().get(k, _blank(k)) as Dictionary).duplicate(true)
	if p == null or bool(p.get("dead")) or p.get("vehicle") != null or not _near(k, p) or int(rec["player"]) != 0:
		return
	var conf: Dictionary = places[k]["conf"]
	var e = main.get("economy")
	if not broke.has("free") and e != null and not e.charge("peer %d" % id, int(conf["price"]), str(conf.get("till", "town")), "an arcade game"):
		rec["line"] = str(conf["lines"]["short"]) % _price(conf)
		_put(k, rec)
		return
	rec["player"] = id
	rec["seed"] = randi() % 1000000
	rec["moves"] = [[0, 1]]
	rec["tick"] = 0
	rec["over"] = -1
	rec["score"] = 0
	rec["games"] = int(rec.get("games", 0)) + 1
	rec["line"] = str(conf["lines"]["start"])
	_host_t[k] = {"since": 0.0, "heard": 0.0}
	_put(k, rec)


## The player's machine: where its game has got to. The host takes a tick only as far as its own clock allows.
@rpc("any_peer", "call_local", "reliable")
func step(k: String, n: int, lane: int) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var rec: Dictionary = (record().get(k, {}) as Dictionary).duplicate(true)
	if rec.is_empty() or int(rec["player"]) != Net.sender() or int(rec["over"]) >= 0:
		return
	var g: Dictionary = places[k]["conf"]["game"]
	var t: Dictionary = _host_t.get(k, {"since": 0.0, "heard": 0.0})
	var allowed := int(float(t["since"]) / float(g["tick"])) + 3
	n = clampi(n, int(rec["tick"]), allowed)
	lane = clampi(lane, 0, int(g["lanes"]) - 1)
	var moves: Array = rec["moves"]
	if lane != lane_at(moves, n):
		var at := maxi(n, int((moves.back() as Array)[0]))
		moves.append([at, lane])
	rec["tick"] = n
	t["heard"] = 0.0
	_judge(k, rec)
	_put(k, rec)


@rpc("any_peer", "call_local", "reliable")
func walk_away(k: String) -> void:
	if not multiplayer.is_server() or not places.has(k) or broke.has("stuck"):
		return
	var rec: Dictionary = (record().get(k, {}) as Dictionary).duplicate(true)
	if rec.is_empty() or int(rec["player"]) != Net.sender():
		return
	_finish(k, rec, true)
	_put(k, rec)


func _judge(k: String, rec: Dictionary) -> void:
	var g: Dictionary = places[k]["conf"]["game"]
	var r := result(g, int(rec["seed"]), rec["moves"], int(rec["tick"]))
	rec["score"] = int(r["score"])
	if int(r["over"]) >= 0:
		rec["tick"] = int(r["over"])
		_finish(k, rec, false)


func _finish(k: String, rec: Dictionary, walked: bool) -> void:
	var conf: Dictionary = places[k]["conf"]
	var lines: Dictionary = conf["lines"]
	var who := str(lines["name"]) % int(rec["player"])
	if int(rec["over"]) < 0:
		rec["over"] = int(rec["tick"])
	var best: Array = rec["best"]
	var place := best.size()
	for i in best.size():
		if int(rec["score"]) > int(best[i][1]):
			place = i
			break
	if int(rec["score"]) > 0 and place < int(conf.get("best_kept", 5)):
		best.insert(place, [who, int(rec["score"])])
		best.resize(mini(best.size(), int(conf.get("best_kept", 5))))
	if place == 0 and int(rec["score"]) > 0:
		rec["line"] = str(lines["top"]) % [who, int(rec["score"])]
	elif walked:
		rec["line"] = str(lines["walked"]) % int(rec["score"])
	else:
		rec["line"] = str(lines["over"]) % int(rec["score"])
	rec["player"] = 0
	_host_t.erase(k)
	if not checking:
		_saved[k] = best
		var f := FileAccess.open(SAVE, FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify(_saved))


func _put(k: String, rec: Dictionary) -> void:
	var all := record().duplicate()
	all[k] = rec
	Net.share(SHARED, all)


# --- every frame ---

func _process(delta: float) -> void:
	if arcades.is_empty():
		return
	_play(delta)
	_look -= delta
	if _look > 0.0:
		return
	var step_s := EVERY - _look
	_look = EVERY
	_find()
	if multiplayer.is_server():
		_host(step_s)
	for k in places:
		_draw(k)


## The host: runs the clock on for a player who has stopped sending, and ends a game whose player has gone.
func _host(dt: float) -> void:
	var main := get_tree().current_scene
	for k in places:
		var rec: Dictionary = record().get(k, {})
		if rec.is_empty():
			_put(k, _blank(k))
			continue
		if int(rec["player"]) == 0 or not _host_t.has(k):
			continue
		var t: Dictionary = _host_t[k]
		t["since"] = float(t["since"]) + dt
		t["heard"] = float(t["heard"]) + dt
		var p := main.players.get_node_or_null(str(rec["player"])) as Node3D if main != null else null
		var r := rec.duplicate(true)
		if p == null or bool(p.get("dead")) or not _near(k, p, 2.5):
			if not broke.has("stuck"):
				_finish(k, r, true)
				_put(k, r)
			continue
		if float(t["heard"]) > 1.5:
			r["tick"] = maxi(int(r["tick"]), int(float(t["since"]) / float(places[k]["conf"]["game"]["tick"])))
			_judge(k, r)
			_put(k, r)


## This machine's own game: the clock, Left and Right, walking away.
func _play(delta: float) -> void:
	var main := get_tree().current_scene
	var me: Node3D = main.local_player() if main != null and main.has_method("local_player") else null
	if me == null:
		return
	var peer := int(me.get("peer_id"))
	if mine.is_empty():
		for k in places:
			var rec: Dictionary = record().get(k, {})
			if int(rec.get("player", 0)) == peer and int(rec.get("over", -1)) < 0:
				mine = {"k": k, "t": 0.0, "tick": int(rec["tick"]), "moves": (rec["moves"] as Array).duplicate(true), "seed": int(rec["seed"]), "lane": lane_at(rec["moves"], int(rec["tick"]))}
				_sound(k, "coin")
				if main.has_method("_set_ui_open"):
					main.call("_set_ui_open", true)
				else:
					Net.ui_open = true
				break
		return
	var k := str(mine["k"])
	var rec: Dictionary = record().get(k, {})
	if not places.has(k) or int(rec.get("player", 0)) != peer:
		_stop(main)
		return
	var g: Dictionary = places[k]["conf"]["game"]
	var leave: bool = not Net.ui_open or bool(me.get("dead"))
	for a in ["use", "crouch"]:
		if InputMap.has_action(a) and Input.is_action_just_pressed(a):
			leave = true
	if leave:
		walk_away.rpc_id(1, k)
		if not broke.has("stuck"):
			_stop(main)
		return
	if result(g, int(mine["seed"]), mine["moves"], int(mine["tick"]))["over"] >= 0:
		return                        # hit: the host's word ends it
	var lane := int(mine["lane"])
	if InputMap.has_action("move_left") and Input.is_action_just_pressed("move_left"):
		lane -= 1
	if InputMap.has_action("move_right") and Input.is_action_just_pressed("move_right"):
		lane += 1
	press(clampi(lane, 0, int(g["lanes"]) - 1))
	mine["t"] = float(mine["t"]) + delta
	if float(mine["t"]) >= float(g["tick"]):
		mine["t"] = float(mine["t"]) - float(g["tick"])
		mine["tick"] = int(mine["tick"]) + 1
		var before := int(result(g, int(mine["seed"]), mine["moves"], int(mine["tick"]) - 1)["score"])
		var r := result(g, int(mine["seed"]), mine["moves"], int(mine["tick"]))
		if int(r["over"]) >= 0:
			_sound(k, "crash")
		elif int(r["score"]) > before:
			_sound(k, "pass")
		step.rpc_id(1, k, int(mine["tick"]), int(mine["lane"]))


## The lane this machine's player steers to (the keys, or a check).
func press(lane: int) -> void:
	if mine.is_empty() or lane == int(mine["lane"]):
		return
	var moves: Array = mine["moves"]
	moves.append([maxi(int(mine["tick"]), int((moves.back() as Array)[0])), lane])
	mine["lane"] = lane
	_sound(str(mine["k"]), "move")
	step.rpc_id(1, str(mine["k"]), int(mine["tick"]), lane)


func _stop(main: Node) -> void:
	if not mine.is_empty() and places.has(str(mine["k"])):
		var over := int(record().get(str(mine["k"]), {}).get("over", -1))
		if over >= 0:
			_sound(str(mine["k"]), "crash")
	mine = {}
	if Net.ui_open and main != null and main.has_method("_set_ui_open"):
		main.call("_set_ui_open", false)


func _sound(k: String, what: String) -> void:
	var pl: Dictionary = places.get(k, {})
	var file := str(pl.get("conf", {}).get("sounds", {}).get(what, ""))
	if pl.is_empty() or file == "":
		return
	var s: AudioStreamPlayer3D = pl["sound"]
	s.stream = Mods.sound(Mods.dir_of("base").path_join(file))
	if s.stream != null:
		s.play()


# --- what is drawn, on every machine ---

## What the screen should show now: this machine's own game as it predicts it, anyone else's as the host says.
func state_of(k: String) -> Dictionary:
	var rec: Dictionary = record().get(k, {})
	if not mine.is_empty() and str(mine["k"]) == k:
		var g: Dictionary = places[k]["conf"]["game"]
		var r := result(g, int(mine["seed"]), mine["moves"], int(mine["tick"]))
		return {"seed": int(mine["seed"]), "moves": mine["moves"], "tick": int(r["over"]) if int(r["over"]) >= 0 else int(mine["tick"]),
			"over": int(r["over"]) >= 0, "score": int(r["score"])}
	return {"seed": int(rec.get("seed", -1)), "moves": rec.get("moves", []), "tick": int(rec.get("tick", 0)),
		"over": int(rec.get("over", -1)) >= 0, "score": int(rec.get("score", 0))}


func _draw(k: String) -> void:
	var pl: Dictionary = places[k]
	if not is_instance_valid(pl["holder"]):
		return
	var rec: Dictionary = record().get(k, {})
	var conf: Dictionary = pl["conf"]
	var s := state_of(k)
	var key := JSON.stringify([s, rec.get("line", ""), rec.get("best", []), rec.get("player", 0)])
	if key == str(pl["drawn"]):
		return
	if broke.has("still") and not multiplayer.is_server() and int(rec.get("player", 0)) != 0 and not bool(s["over"]):
		return                         # (made fault: the guest's screen stands still until the game is over)
	var first := str(pl["drawn"]) == "-"
	pl["drawn"] = key
	(pl["voice"] as Label3D).text = str(rec.get("line", ""))
	var playing := int(rec.get("player", 0)) != 0
	(pl["score"] as Label3D).text = ("SCORE %d" % int(s["score"])) if int(s["seed"]) >= 0 else str(conf["lines"]["coin"]) % _price(conf)
	if not playing and int(s["seed"]) >= 0:
		(pl["score"] as Label3D).text += "   " + str(conf["lines"]["coin"]) % _price(conf)
	var best: Array = rec.get("best", [])
	var rows: Array = []
	for i in best.size():
		rows.append("%d. %s  %d" % [i + 1, str(best[i][0]), int(best[i][1])])
	(pl["best"] as Label3D).text = "HIGH SCORES\n" + "\n".join(rows) if not rows.is_empty() else "HIGH SCORES\n-"
	if broke.has("guest") and not multiplayer.is_server() and not first:
		return                         # (made fault: the guest's screen keeps its first picture)
	# A new texture each change (a 24 by 54 picture, at most four a second): update() on the one texture is not
	# seen by every renderer (the headless one keeps the first picture), and a check reads what is really drawn.
	var img := picture(conf["game"], int(s["seed"]), s["moves"], int(s["tick"]), bool(s["over"]))
	var m := (pl["screen"] as MeshInstance3D).material_override as StandardMaterial3D
	m.albedo_texture = ImageTexture.create_from_image(img)
	# On a shared display the host's player field controls the signs for everyone.
	# Leave the live picture clear. When idle, keep the crosshair between the
	# result and the five rows and subdue the road behind the lettering.
	var labels: Dictionary = conf.get("labels", {})
	if labels.has("Playing"):
		var board: Label3D = pl["best"]
		var message: Label3D = pl["voice"]
		var spec: Dictionary = labels["Playing"] if playing else labels["Voice"]
		message.position = _v(spec.get("at", conf["voice"]))
		message.width = float(spec["width"]) / message.pixel_size
		board.visible = not playing
		m.albedo_color = Color.WHITE if playing else Color.WHITE.darkened(0.58)
		if not playing:
			# Preserve each rank, name and result on one line, even for a long ID.
			board.autowrap_mode = TextServer.AUTOWRAP_OFF
			var font: Font = board.font if board.font != null else ThemeDB.fallback_font
			var span := font.get_multiline_string_size(board.text, HORIZONTAL_ALIGNMENT_CENTER, -1, board.font_size).x
			board.scale.x = minf(1.0, board.width / maxf(span, 1.0))


## For checks: a fingerprint of the picture the screen's texture really holds now, and of the one a state would make.
func shown_sig(k: String) -> String:
	var pl: Dictionary = places.get(k, {})
	if pl.is_empty():
		return ""
	var m := (pl["screen"] as MeshInstance3D).material_override as StandardMaterial3D
	if m == null or m.albedo_texture == null:
		return "(no picture)"
	return str(hash(m.albedo_texture.get_image().get_data()))


func sig_of(k: String, s: Dictionary) -> String:
	var g: Dictionary = places[k]["conf"]["game"]
	return str(hash(picture(g, int(s["seed"]), s["moves"], int(s["tick"]), bool(s["over"])).get_data()))
