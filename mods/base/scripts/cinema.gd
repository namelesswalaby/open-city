extends Node
## A picture house, from data alone (item 796, for Oxgate's slice: "a film"; The Conversation Rule: the booth,
## the screen and the audience answer the player).
##
## A place is a Node3D anywhere in the world (a block's scene, or the theatre's when the PC places it) in the
## group "cinema_places" with the metadata "cinema", the id of a file in mods/base/cinemas/. In a scene:
##
##     [node name="Cinema" type="Node3D" parent="." groups=["cinema_places"]]
##     transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, -6)
##     metadata/cinema = "test_cinema"
##
## Everything else is the file's, in the place's own metres (-Z toward the screen): the showtimes on the game's
## clock, the booth, the door, the rows of seats, the screen, the room, the audience and the words. The film is
## a file in a mod's films/ folder (pictures and a sound beside it), so a modder's film is a JSON and a few PNGs.
## tools/cinema_place.tscn is the test place: a cinema and nothing else.
##
## The day: closed, then "doors" a while before a showtime (the booth sells, people walk in from the door and
## sit), then "playing" from the hour (the film runs shot by shot, its sound from the screen), then "out" (the
## audience gets up and walks out of the door), then closed till the next show. A player buys a ticket at the
## booth (Use: the price leaves the purse) and sits in any free seat (core/seats.gd: these are fixed seats,
## "fixed:cinema:<place key>:<n>"; a seat an audience member holds is not offered). A player sitting with no
## ticket is called out. Standing in the room while the film runs is making a scene: the audience says so, and
## if it goes on they get up and leave. A ticket holder who sat and then walks off before the end walked out,
## and the audience says that too.
##
## The host decides and keeps every place in Net.shared["cinema"], which every machine draws from:
##     {place key: {"stage", "show" (the hour), "shot" (index while playing), "line", "at": [x, z],
##                  "tickets": {peer: {"in": sat during the film, "out": walked out}},
##                  "crowd": [{"seat", "pick", "do" ("come", "sit", "go", "gone")}], "warned": {peer: true}}}
## A place's key is its cinema id and where it stands ("test_cinema@12,-40"). Every machine walks the audience
## itself from "do": in from the door up the aisle to its seat, or back; the host times each walk the same.
##
## Made faults (tools/cinema.gd): --cinema-break=crowd brings nobody; --cinema-break=free takes no money;
## --cinema-break=guest (a guest's) draws no shot after the first; --cinema-break=still (any machine) keeps the
## first picture on the screen while the shot number and the caption go on.

const SHARED := "cinema"
const EVERY := 0.25
const GROUP := "cinema_places"
const Figure := preload("res://core/figure.gd")

var cinemas: Dictionary = {}      # id -> its file
var films: Dictionary = {}        # "<mod>:<name>" -> its file, with "dir" its folder on disk
var places: Dictionary = {}       # place key -> {"node", "conf", "xf", "holder", "voice", "caption", "screen", "sound", "drawn", "crowd": {i: walker}}
var seat_places := {}             # every shown place's free seats, for core/seats.gd
var broke := {}                   # made faults on (tools/cinema.gd)
var _look := 0.0
var _host_t: Dictionary = {}      # host: place key -> {"shot": seconds left, "crowd": {i: seconds left}, "stood": {peer: s}, "leave": s}
var _pics: Dictionary = {}        # picture path -> ImageTexture


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--cinema-break="):
			broke[arg.get_slice("=", 1)] = true
	for id in Mods.data_by_id("cinemas"):
		var d: Dictionary = Mods.data_by_id("cinemas")[id]
		if d.has("shows") and d.has("rows"):
			cinemas[str(id)] = d
	var fs: Dictionary = Mods.data("films")
	for key: String in fs:
		var f: Dictionary = fs[key].duplicate()
		f["dir"] = Mods.dir_of(key.get_slice(":", 0)).path_join("films").path_join(str(f.get("folder", key.get_slice(":", 1))))
		films[key] = f
	if cinemas.is_empty():
		return
	add_to_group("offer_providers")
	add_to_group("fixed_seats")


static func record() -> Dictionary:
	return Net.shared.get(SHARED, {})


static func key_of(id: String, at: Vector3) -> String:
	return "%s@%d,%d" % [id, roundi(at.x), roundi(at.z)]


static func hour_now() -> float:
	return float(Rules.get_value("base:time_of_day", 13.0))


static func clock_text(h: float) -> String:
	var m := roundi(fposmod(h, 24.0) * 60.0)
	return "%02d:%02d" % [(m / 60) % 24, m % 60]


func _v(a: Array) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))


func film_of(conf: Dictionary) -> Dictionary:
	return films.get(str(conf.get("film", "")), {})


## Every seat of a cinema, in its own metres: [Vector3 (the seat's top)].
func seats_of(conf: Dictionary) -> Array:
	var out: Array = []
	for row: Dictionary in conf["rows"]:
		for i in int(row["count"]):
			out.append(_v(row["from"]) + Vector3(float(row.get("step", 1.0)) * i, 0, 0))
	return out


## The way an audience member walks from the door to seat n (the place's own metres, on the floor).
func path_to(conf: Dictionary, n: int) -> Array:
	var s: Vector3 = seats_of(conf)[n]
	var door := _v(conf["door"])
	var behind := s.z + 0.6
	var aisle := float(conf.get("aisle", door.x))
	return [door, Vector3(aisle, 0, door.z), Vector3(aisle, 0, behind), Vector3(s.x, 0, behind), Vector3(s.x, 0, s.z)]


func path_secs(conf: Dictionary, n: int) -> float:
	var p := path_to(conf, n)
	var d := 0.0
	for i in range(1, p.size()):
		d += (p[i] as Vector3).distance_to(p[i - 1])
	return d / float(conf.get("walk", 1.4))


# --- the places in the world, found by their group ---

func _find() -> void:
	var seen := {}
	for n in get_tree().get_nodes_in_group(GROUP):
		if not n is Node3D or not n.is_inside_tree() or n.is_queued_for_deletion():
			continue
		var id := str(n.get_meta("cinema", ""))
		if not cinemas.has(id):
			continue
		var k := key_of(id, (n as Node3D).global_position)
		seen[k] = true
		if not places.has(k) or places[k]["node"] != n:
			_show(k, n, cinemas[id])
	for k in places.keys():
		if not seen.has(k):
			_hide(k)


func _mat(c: Color, unshaded := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.8
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m


func _box(parent: Node3D, name: String, size: Vector3, at: Vector3, c: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var b := BoxMesh.new()
	b.size = size
	b.material = _mat(c)
	mi.mesh = b
	mi.position = at
	parent.add_child(mi)
	return mi


func _label(parent: Node3D, name: String, at: Vector3, size: int, billboard: bool) -> Label3D:
	var l := Label3D.new()
	l.name = name
	l.position = at
	l.font_size = size
	l.pixel_size = 0.004
	l.outline_size = 8
	l.modulate = Color(1.0, 0.93, 0.75)
	if billboard:
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(l)
	return l


func _show(k: String, n: Node3D, conf: Dictionary) -> void:
	_hide(k)
	var xf := n.global_transform.orthonormalized()
	var holder := Node3D.new()
	holder.name = "Cinema_" + k.validate_node_name()
	add_child(holder)
	holder.global_transform = xf
	var sc: Dictionary = conf["screen"]
	var size := Vector2(float(sc["size"][0]), float(sc["size"][1]))
	var screen := MeshInstance3D.new()
	screen.name = "Screen"
	var q := QuadMesh.new()
	q.size = size
	screen.mesh = q
	screen.material_override = _mat(Color(0.08, 0.08, 0.09), true)
	screen.position = _v(sc["at"])
	holder.add_child(screen)
	var caption := _label(holder, "Caption", _v(sc["at"]) + Vector3(0, -size.y * 0.5 - 0.3, 0.05), 48, false)
	var sound := AudioStreamPlayer3D.new()
	sound.name = "Sound"
	sound.bus = "Ambience"      # (the film in its hall: the menu's "Ambience")
	sound.position = _v(sc["at"])
	sound.unit_size = 12.0
	holder.add_child(sound)
	var seats := seats_of(conf)
	for i in seats.size():
		var s: Vector3 = seats[i]
		var seat := _box(holder, "Seat%d" % (i + 1), Vector3(0.6, 0.12, 0.55), s - Vector3(0, 0.06, 0), Color(0.45, 0.08, 0.1))
		_box(seat, "Back", Vector3(0.6, 0.6, 0.1), Vector3(0, 0.3, 0.28), Color(0.45, 0.08, 0.1))
	_box(holder, "Booth", Vector3(1.2, 1.1, 0.6), _v(conf["booth"]) + Vector3(0, 0.55, -0.6), Color(0.75, 0.6, 0.25))
	var voice := _label(holder, "Voice", _v(conf["voice"]), 30, true)
	places[k] = {"node": n, "conf": conf, "xf": xf, "holder": holder, "voice": voice, "caption": caption, "screen": screen,
		"sound": sound, "drawn": "-", "shot_drawn": -1, "crowd": {}}
	_seats_for(k, {})


func _hide(k: String) -> void:
	if not places.has(k):
		return
	var p: Dictionary = places[k]
	if is_instance_valid(p["holder"]):
		p["holder"].queue_free()
	places.erase(k)
	for s in seat_places.keys():
		if str(s).begins_with("fixed:cinema:%s:" % k):
			seat_places.erase(s)


## The seats offered to players: every seat no audience member is walking to or sitting in.
func _seats_for(k: String, rec: Dictionary) -> void:
	var pl: Dictionary = places[k]
	var held := {}
	for c: Dictionary in rec.get("crowd", []):
		if str(c["do"]) in ["come", "sit"]:
			held[int(c["seat"])] = true
	var seats := seats_of(pl["conf"])
	for i in seats.size():
		var key := "fixed:cinema:%s:%d" % [k, i]
		if held.has(i):
			seat_places.erase(key)
		else:
			seat_places[key] = pl["xf"] * Transform3D(Basis(), seats[i])


# --- the booth ---

func _at_booth(k: String, p: Node3D) -> bool:
	var pl: Dictionary = places[k]
	var at: Vector3 = pl["xf"] * _v(pl["conf"]["booth"])
	return Vector2(p.global_position.x - at.x, p.global_position.z - at.z).length() <= float(pl["conf"].get("booth_reach", 1.4)) and absf(p.global_position.y - at.y) < 2.0


func offers_for(player: Node3D) -> Array:
	var out: Array = []
	for k in places:
		var stage := str(record().get(k, {}).get("stage", "closed"))
		if not stage in ["doors", "playing"] or not _at_booth(k, player):
			continue
		var conf: Dictionary = places[k]["conf"]
		out.append({"verb": "ticket", "label": "Ticket for %s (%s)" % [str(film_of(conf).get("title", "the film")), _price(conf)],
			"at": places[k]["xf"] * _v(conf["booth"]), "thing": self, "do": _ask.bind(k)})
	return out


func _price(conf: Dictionary) -> String:
	var main := get_tree().current_scene
	var e = main.get("economy") if main != null else null
	return e.shown(int(conf["price"])) if e != null and e.has_method("shown") else "$%d" % int(conf["price"])


func _ask(k: String) -> void:
	request.rpc_id(1, k)


@rpc("any_peer", "call_local", "reliable")
func request(k: String) -> void:
	if not multiplayer.is_server() or not places.has(k):
		return
	var id := Net.sender()
	var main := get_tree().current_scene
	var p := main.players.get_node_or_null(str(id)) as Node3D if main != null else null
	var rec: Dictionary = (record().get(k, {}) as Dictionary).duplicate(true)
	if p == null or bool(p.get("dead")) or not _at_booth(k, p) or not str(rec.get("stage", "")) in ["doors", "playing"]:
		return
	var conf: Dictionary = places[k]["conf"]
	var lines: Dictionary = conf["lines"]
	var tickets: Dictionary = rec["tickets"]
	if tickets.has(str(id)):
		rec["line"] = str(lines["have"])
	else:
		var e = main.get("economy")
		if not broke.has("free") and e != null and not e.charge("peer %d" % id, int(conf["price"]), str(conf.get("till", "town")), "a film"):
			rec["line"] = str(lines["short"]) % _price(conf)
		else:
			tickets[str(id)] = {"in": false, "out": false}
			rec["line"] = str(lines["sold"]) % str(film_of(conf).get("title", "the film"))
	_put(k, rec)


func _put(k: String, rec: Dictionary) -> void:
	var all := record().duplicate()
	all[k] = rec
	Net.share(SHARED, all)


# --- the host's clock ---

func _process(delta: float) -> void:
	if cinemas.is_empty():
		return
	for k in places:
		_walk(k, delta)
	_look -= delta
	if _look > 0.0:
		return
	var step := EVERY - _look
	_look = EVERY
	_find()
	if multiplayer.is_server():
		for k in places:
			_host(str(k), step)
	for k in places:
		_draw(k)


## The show due now at this place: the showtime whose doors are open (hour in [show - doors, show)), or -1.
func _due(conf: Dictionary, hour: float) -> float:
	for s in conf["shows"]:
		var before := fposmod(float(s) - hour, 24.0)
		if before > 0.0 and before <= float(conf.get("doors", 0.5)):
			return float(s)
	return -1.0


func _next(conf: Dictionary, hour: float) -> float:
	var best := -1.0
	var best_d := INF
	for s in conf["shows"]:
		var d := fposmod(float(s) - hour, 24.0)
		if d > 0.0 and d < best_d:
			best = float(s)
			best_d = d
	return best


func _host(k: String, step: float) -> void:
	var pl: Dictionary = places[k]
	var conf: Dictionary = pl["conf"]
	var lines: Dictionary = conf["lines"]
	var film := film_of(conf)
	var shots: Array = film.get("shots", [])
	var rec: Dictionary = (record().get(k, {}) as Dictionary).duplicate(true)
	if rec.is_empty():
		var at: Vector3 = pl["xf"].origin
		rec = {"stage": "closed", "show": -1.0, "shot": -1, "line": "", "at": [at.x, at.z], "tickets": {}, "crowd": [], "warned": {}}
	var before := JSON.stringify(rec)
	var t: Dictionary = _host_t.get(k, {"shot": 0.0, "crowd": {}, "stood": {}, "leave": 0.0})
	_host_t[k] = t
	var hour := hour_now()
	var crowd: Array = rec["crowd"]
	# The audience's walks, timed the same as every machine walks them.
	for i in crowd.size():
		var c: Dictionary = crowd[i]
		if not str(c["do"]) in ["come", "go"]:
			continue
		t["crowd"][i] = float(t["crowd"].get(i, path_secs(conf, int(c["seat"])) + 0.5)) - step
		if t["crowd"][i] <= 0.0:
			c["do"] = "sit" if str(c["do"]) == "come" else "gone"
			t["crowd"].erase(i)
	match str(rec["stage"]):
		"closed":
			var due := _due(conf, hour)
			if due >= 0.0 and not shots.is_empty():
				rec["stage"] = "doors"
				rec["show"] = due
				rec["line"] = str(lines["open"]) % str(film.get("title", "a film"))
				rec["crowd"] = _audience(k, conf, due)
				t["crowd"] = {}
			else:
				rec["line"] = str(lines["closed"]) % clock_text(_next(conf, hour))
		"doors":
			var to_show := fposmod(float(rec["show"]) - hour, 24.0)
			if to_show == 0.0 or to_show > float(conf.get("doors", 0.5)):
				rec["stage"] = "playing"
				rec["shot"] = 0
				t["shot"] = float(shots[0].get("secs", 4.0))
				t["stood"] = {}
				t["leave"] = 0.0
				rec["line"] = str(lines["starting"])
		"playing":
			t["shot"] = float(t["shot"]) - step
			if t["shot"] <= 0.0:
				rec["shot"] = int(rec["shot"]) + 1
				if int(rec["shot"]) >= shots.size():
					_end(rec, t, conf)
				else:
					t["shot"] = float(shots[int(rec["shot"])].get("secs", 4.0))
			if str(rec["stage"]) == "playing":
				_watch(k, rec, t, step)
		"out":
			var left := 0
			for c: Dictionary in crowd:
				if str(c["do"]) != "gone":
					left += 1
			if left == 0:
				rec["stage"] = "closed"
				rec["crowd"] = []
				rec["tickets"] = {}
				rec["warned"] = {}
				rec["shot"] = -1
				rec["line"] = str(lines["closed"]) % clock_text(_next(conf, hour))
	if JSON.stringify(rec) != before:
		_put(k, rec)


func _end(rec: Dictionary, t: Dictionary, conf: Dictionary) -> void:
	rec["stage"] = "out"
	rec["shot"] = -1
	rec["line"] = str(conf["lines"]["ended"])
	for c: Dictionary in rec["crowd"]:
		if str(c["do"]) != "gone":
			c["do"] = "go"
	t["crowd"] = {}


## Who comes to a show: so many people, each to a seat no player sits in, picked the same way for one show.
func _audience(k: String, conf: Dictionary, show: float) -> Array:
	if broke.has("crowd"):
		return []
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%s|%s" % [k, show])
	var taken: Dictionary = Net.shared.get("seats", {})
	var free: Array = []
	for i in seats_of(conf).size():
		if not taken.has("fixed:cinema:%s:%d" % [k, i]):
			free.append(i)
	var out: Array = []
	for j in mini(int(conf.get("audience", 6)), free.size()):
		var n := rng.randi_range(0, free.size() - 1)
		out.append({"seat": free[n], "pick": rng.randi() % 100000, "do": "come"})
		free.remove_at(n)
	return out


## While the film runs: who sits with no ticket, who stands in the room (a scene), who walked out.
func _watch(k: String, rec: Dictionary, t: Dictionary, step: float) -> void:
	var pl: Dictionary = places[k]
	var conf: Dictionary = pl["conf"]
	var lines: Dictionary = conf["lines"]
	var main := get_tree().current_scene
	if main == null or main.get("players") == null:
		return
	var inv: Transform3D = pl["xf"].affine_inverse()
	var room_at := _v(conf["room_at"])
	var half := _v(conf["room"])
	var mid: Vector3 = pl["xf"] * room_at
	var tickets: Dictionary = rec["tickets"]
	var standing := false
	for p in main.players.get_children():
		if not p is Node3D or bool(p.get("dead")):
			continue
		var who := str(p.name)
		var seat := str(p.get("seat"))
		var mine := seat.begins_with("fixed:cinema:%s:" % k)
		if mine:
			t["stood"].erase(who)
			if tickets.has(who):
				tickets[who]["in"] = true
			elif not rec["warned"].has(who):
				rec["warned"][who] = true
				rec["line"] = str(lines["no_ticket"]) % (int(seat.get_slice(":", 3)) + 1)
			continue
		var local: Vector3 = inv * (p as Node3D).global_position - room_at
		if absf(local.x) <= half.x and absf(local.z) <= half.z and absf(local.y) <= half.y:
			standing = true
			t["stood"][who] = float(t["stood"].get(who, 0.0)) + step
			var stood: float = t["stood"][who]
			if stood >= float(conf.get("fed_up_after", 10.0)):
				if str(rec["line"]) != str(lines["fed_up"]):
					rec["line"] = str(lines["fed_up"])
				t["leave"] = float(t["leave"]) - step
				if t["leave"] <= 0.0:
					t["leave"] = 1.0              # one gets up each second
					for c: Dictionary in rec["crowd"]:
						if str(c["do"]) == "sit":
							c["do"] = "go"
							break
			elif stood >= float(conf.get("scene_after", 4.0)) and str(rec["line"]) != str(lines["scene"]):
				rec["line"] = str(lines["scene"])
		else:
			t["stood"].erase(who)
		if tickets.has(who) and bool(tickets[who]["in"]) and not bool(tickets[who]["out"]) \
				and (p as Node3D).global_position.distance_to(mid) > float(conf.get("away", 14.0)):
			tickets[who]["out"] = true
			rec["line"] = str(lines["walked_out"]) % _last_seat(k, who)
	if not standing:
		t["leave"] = 0.0


## The seat (counted from 1) a ticket holder last sat in, for the line said when they walk out.
var _sat: Dictionary = {}
func _last_seat(k: String, who: String) -> int:
	return int(_sat.get("%s|%s" % [k, who], 0)) + 1


# --- what is drawn, on every machine ---

func _draw(k: String) -> void:
	var pl: Dictionary = places[k]
	if not is_instance_valid(pl["holder"]):
		return
	var main := get_tree().current_scene
	if main != null and main.get("players") != null:          # (who sat where, for the walked-out line)
		for p in main.players.get_children():
			var seat := str(p.get("seat"))
			if seat.begins_with("fixed:cinema:%s:" % k):
				_sat["%s|%s" % [k, p.name]] = int(seat.get_slice(":", 3))
	var rec: Dictionary = record().get(k, {})
	var key := JSON.stringify(rec)
	if key == pl["drawn"]:
		return
	pl["drawn"] = key
	(pl["voice"] as Label3D).text = str(rec.get("line", ""))
	_seats_for(k, rec)
	var conf: Dictionary = pl["conf"]
	var film := film_of(conf)
	var shots: Array = film.get("shots", [])
	var shot := int(rec.get("shot", -1))
	if broke.has("guest") and not multiplayer.is_server() and shot > 0:
		shot = int(pl["shot_drawn"])          # (made fault: the guest's screen sticks)
	if shot != int(pl["shot_drawn"]):
		var screen: MeshInstance3D = pl["screen"]
		var sound: AudioStreamPlayer3D = pl["sound"]
		if shot >= 0 and shot < shots.size():
			var m := _mat(Color.WHITE, true)
			m.albedo_texture = _picture(str(film["dir"]).path_join(str(shots[shot]["picture"])))
			var was := screen.material_override as StandardMaterial3D
			if broke.has("still") and was != null and was.albedo_texture != null:
				m.albedo_texture = was.albedo_texture   # (made fault: the picture holds still, the rest goes on)
			screen.material_override = m
			(pl["caption"] as Label3D).text = str(shots[shot].get("caption", ""))
			if int(pl["shot_drawn"]) < 0 and film.has("sound"):
				var into := 0.0
				for j in shot:
					into += float(shots[j].get("secs", 4.0))
				sound.stream = Mods.sound(str(film["dir"]).path_join(str(film["sound"])))
				if sound.stream != null:
					sound.play(into)
		else:
			screen.material_override = _mat(Color(0.08, 0.08, 0.09), true)
			(pl["caption"] as Label3D).text = ""
			sound.stop()
		pl["shot_drawn"] = shot
	# The audience: one walker for each who is not gone.
	var crowd: Array = rec.get("crowd", [])
	var walkers: Dictionary = pl["crowd"]
	for i in walkers.keys():
		if i >= crowd.size() or str(crowd[i]["do"]) == "gone":
			if is_instance_valid(walkers[i]["body"]):
				walkers[i]["body"].queue_free()
			walkers.erase(i)
	for i in crowd.size():
		var c: Dictionary = crowd[i]
		if str(c["do"]) == "gone":
			continue
		if not walkers.has(i) or int(walkers[i]["seat"]) != int(c["seat"]):
			if walkers.has(i) and is_instance_valid(walkers[i]["body"]):
				walkers[i]["body"].queue_free()
			var body := _person(int(c["pick"]))
			body.name = "Crowd%d" % i
			pl["holder"].add_child(body)
			walkers[i] = {"body": body, "seat": int(c["seat"]), "do": "", "t": 0.0}
			if str(c["do"]) == "sit" or str(c["do"]) == "go":
				walkers[i]["do"] = "sit"     # (a late joiner: they are already in their seat)
		var w: Dictionary = walkers[i]
		if str(w["do"]) != str(c["do"]):
			w["do"] = str(c["do"])
			w["t"] = 0.0
		_walk_one(conf, w, 0.0)


func _person(pick: int) -> Node3D:
	var f = Figure.new()
	var tones := [Color(0.25, 0.3, 0.5), Color(0.5, 0.2, 0.2), Color(0.3, 0.4, 0.25), Color(0.55, 0.5, 0.35), Color(0.2, 0.2, 0.22)]
	if f.build("base:person", {"shirt": tones[pick % tones.size()], "trousers": tones[(pick / 7) % tones.size()]}, {"pick": pick}):
		return f
	f.free()
	return Node3D.new()


func _walk(k: String, delta: float) -> void:
	var pl: Dictionary = places[k]
	for i in pl["crowd"]:
		_walk_one(pl["conf"], pl["crowd"][i], delta)


## Puts one audience member where their walk has got to (the place's own metres): in from the door, sat, or out.
func _walk_one(conf: Dictionary, w: Dictionary, delta: float) -> void:
	var body: Node3D = w["body"]
	if not is_instance_valid(body):
		return
	w["t"] = float(w["t"]) + delta
	var path := path_to(conf, int(w["seat"]))
	var seat: Vector3 = seats_of(conf)[int(w["seat"])]
	match str(w["do"]):
		"sit":
			body.position = Vector3(seat.x, seat.y - 0.45, seat.z)
			body.rotation.y = 0.0
			body.set("pose", "sit")
			return
		"go":
			path.reverse()
	body.set("pose", "")
	var d := float(w["t"]) * float(conf.get("walk", 1.4))
	for j in range(1, path.size()):
		var a: Vector3 = path[j - 1]
		var b: Vector3 = path[j]
		var len := a.distance_to(b)
		if d <= len or j == path.size() - 1:
			var at := a.lerp(b, clampf(d / maxf(len, 0.01), 0.0, 1.0))
			var dir := b - a
			body.position = at
			if dir.length() > 0.01:
				body.rotation.y = atan2(-dir.x, -dir.z)
			return
		d -= len


## A picture read straight from its file (a mod's PNG needs no import), kept once read.
func _picture(path: String) -> Texture2D:
	path = Mods.replaced(path)
	if _pics.has(path):
		return _pics[path]
	var tex: Texture2D = null
	var disk := ProjectSettings.globalize_path(path)
	if FileAccess.file_exists(disk):
		var img := Image.load_from_file(disk)
		if img != null and not img.is_empty():
			tex = ImageTexture.create_from_image(img)
	_pics[path] = tex
	return tex


## For checks: the picture shown on a place's screen now ("" for none): the file whose cached texture is the very
## texture the screen draws (item 796), so a picture that holds still while the shot number and caption move on
## names the shot it really came from, not the one expected.
func showing(k: String) -> String:
	var pl: Dictionary = places.get(k, {})
	if pl.is_empty():
		return ""
	var shot := int(pl["shot_drawn"])
	var film := film_of(pl["conf"])
	var shots: Array = film.get("shots", [])
	if shot < 0 or shot >= shots.size():
		return ""
	var m := (pl["screen"] as MeshInstance3D).material_override as StandardMaterial3D
	if m == null or m.albedo_texture == null:
		return "(no picture)"
	var order := [shot]
	for i in shots.size():
		if i != shot:
			order.append(i)
	for i: int in order:
		var tex := _picture(str(film["dir"]).path_join(str(shots[i]["picture"])))
		if tex != null and tex == m.albedo_texture:
			return str(shots[i]["picture"])
	return "(another picture)"
