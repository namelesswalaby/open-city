extends Node
## Railroad crossings (item 789, for Oxgate: docs/towns/oxgate_slice.md, "The railroad"). A crossing
## has two half-barrier gates, flashing red lamps and a bell. When it shuts, the lamps flash and the
## bell rings for warn_secs, then the gates come down over the lanes coming towards the track; when it
## opens they go up, and the lamps and bell stop once they are up. Cars stop short of the line
## (mods/base/scripts/ambient.gd asks stop_for) and people on foot wait behind it (core/npc.gd asks
## walker_held); a car or person that hits a lowered arm at speed snaps it off, and it is put back the
## next time the crossing opens. The kinds are data (mods/<mod>/crossings/*.json, "kinds"); a map
## places crossings in its own "crossings" list (mods/base/crossings/README.md says every key).
##
## The host decides: the timer, shut(id) and open(id) (the train, item 790), and the broken arms. Each
## change is sent to every guest whole (_sync), and to a guest who joins later; a guest draws what it
## is sent and decides nothing.
##
## For tools: list (id -> record), closed(id), state_of(id), broken_of(id), shuts (id -> times shut),
## stats. Made faults: --crossing-break=ignore (traffic is never told to stop: tools/crossing.gd's
## "line" verdict must FAIL), --crossing-break=nosync (the guests are never told: its guest must FAIL),
## --crossing-break=spawn (spawn_clear lets a car on anywhere: its "spawn" verdict must FAIL).

const OPEN := "open"
const WARN := "warn"
const LOWER := "lower"
const DOWN := "down"
const RAISE := "raise"

var kinds: Dictionary = {}
var list: Dictionary = {}          # id -> record: id, kind, at (Vector3), t, n (Vector3), width, timer, state, clock, broken [bool, bool], shut_n
var shuts: Dictionary = {}         # id -> times it has shut (host)
var stats := {"held": 0, "ran": 0, "walk_held": 0, "broken": 0, "mended": 0, "synced": 0}
var brk: String = ""
var _nodes: Dictionary = {}        # id -> {root, arms: [pivot, pivot], lamps: [[mat, mat], [mat, mat]], areas, bell}
var _found_map := false
var _bell_stream: AudioStreamWAV = null
var _flash := 0.0
var _walk_seen: Dictionary = {}     # "person:shutting" already counted in stats "walk_held"


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crossing-break="):
			brk = a.get_slice("=", 1)
	var files: Dictionary = Mods.data("crossings")
	for id in files:
		var k = files[id].get("kinds")
		if k is Dictionary:
			kinds.merge(k, true)
	multiplayer.peer_connected.connect(_on_peer)


func any() -> bool:
	return not list.is_empty()


func kind_of(rec: Dictionary) -> Dictionary:
	return kinds.get(str(rec.get("kind", "base:gated")), kinds.get("base:gated", {}))


## Cars must stop and people wait: from the first flash until the gates are up again.
func closed(id: String) -> bool:
	return list.has(id) and str(list[id]["state"]) != OPEN


func state_of(id: String) -> String:
	return str(list.get(id, {}).get("state", ""))


func broken_of(id: String) -> Array:
	return list.get(id, {}).get("broken", [false, false])


## Host: shut it now (lamps and bell, then the gates). The train calls this (item 790).
func shut(id: String) -> void:
	if not _host() or not list.has(id) or str(list[id]["state"]) in [WARN, LOWER, DOWN]:
		return
	list[id]["state"] = WARN
	list[id]["clock"] = 0.0
	shuts[id] = int(shuts.get(id, 0)) + 1
	_send(id)


## Host: open it now (the gates go up; lamps and bell stop once they are).
func open(id: String) -> void:
	if not _host() or not list.has(id) or str(list[id]["state"]) in [OPEN, RAISE]:
		return
	list[id]["state"] = RAISE
	list[id]["clock"] = 0.0
	_send(id)


## Host: adds a crossing from a map's record (see the README). Returns its id, or "".
func add(r: Dictionary) -> String:
	var id := str(r.get("id", "crossing_%d" % list.size()))
	var at = r.get("at", [])
	if not at is Array or at.size() < 2:
		push_warning("Crossing %s: no \"at\"" % id)
		return ""
	var ang := deg_to_rad(float(r.get("track", 0.0)))
	var t := Vector3(cos(ang), 0.0, sin(ang))
	var y = r.get("y")
	if y == null:
		y = _road_y(float(at[0]), float(at[1]))
	list[id] = {"id": id, "kind": str(r.get("kind", "base:gated")), "at": Vector3(float(at[0]), float(y), float(at[1])),
		"t": t, "n": Vector3(-t.z, 0.0, t.x), "width": float(r.get("width", 9.0)), "timer": r.get("timer", []),
		"state": OPEN, "clock": 0.0, "broken": [false, false]}
	shuts[id] = 0
	_build(list[id])
	_send(id)
	return id


func _host() -> bool:
	return multiplayer.has_multiplayer_peer() and multiplayer.is_server()


func _road_y(x: float, z: float) -> float:
	var main := get_tree().current_scene
	var space := get_viewport().world_3d.direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 400.0, z), Vector3(x, -100.0, z), 1))
	if not hit.is_empty():
		return hit.position.y
	return main.city.height(x, z) if main != null and main.get("city") != null else 0.0


# ---------------------------------------------------------------- the host's clock

func _physics_process(delta: float) -> void:
	_flash += delta
	if _host():
		_find_map()
		for id in list:
			_step(list[id], delta)
	for id in list:
		_draw(list[id], delta)


func _find_map() -> void:
	if _found_map:
		return
	var main := get_tree().current_scene
	if main == null or main.get("in_game") != true or main.get("city") == null:
		return
	var recs = main.map.get("crossings")
	if not recs is Array:
		_found_map = true
		return
	for r in recs:
		if r is Dictionary and r.has("at"):
			if not main.city.ground_ready(Vector3(float(r["at"][0]), 0.0, float(r["at"][1]))):
				return                   # (not yet: the road under it is being built)
	_found_map = true
	for r in recs:
		if r is Dictionary:
			add(r)


func _step(rec: Dictionary, delta: float) -> void:
	var k := kind_of(rec)
	rec["clock"] = float(rec["clock"]) + delta
	var c: float = rec["clock"]
	var id: String = rec["id"]
	var timer = rec.get("timer", [])
	match str(rec["state"]):
		OPEN:
			if timer is Array and timer.size() == 2 and c >= float(timer[0]):
				shut(id)
		WARN:
			if c >= float(k.get("warn_secs", 4.0)):
				_to(rec, LOWER)
		LOWER:
			if c >= float(k.get("gate_secs", 3.0)):
				_to(rec, DOWN)
		DOWN:
			var whole := float(timer[1]) if timer is Array and timer.size() == 2 else INF
			if c + float(k.get("warn_secs", 4.0)) + float(k.get("gate_secs", 3.0)) >= whole:
				open(id)
		RAISE:
			if c >= float(k.get("gate_secs", 3.0)):
				var mend := false
				for s in 2:
					if rec["broken"][s]:
						rec["broken"][s] = false     # (the railroad's crew puts a new arm on while it is up)
						stats["mended"] += 1
						mend = true
				_to(rec, OPEN)
				if mend:
					_send(id)


func _to(rec: Dictionary, state: String) -> void:
	rec["state"] = state
	rec["clock"] = 0.0
	_send(rec["id"])


## Host: a body went into a lowered arm (side s). Fast enough, or a person at a run: it snaps.
func _hit(body: Node, id: String, s: int) -> void:
	if not _host() or not list.has(id):
		return
	var rec: Dictionary = list[id]
	if rec["broken"][s] or str(rec["state"]) == OPEN:
		return
	var v: Vector3 = body.get("linear_velocity") if body.get("linear_velocity") is Vector3 else Vector3.ZERO
	if body is CharacterBody3D:
		v = body.velocity
	if v.length() < float(kind_of(rec).get("break_speed", 2.0)):
		return
	rec["broken"][s] = true
	stats["broken"] += 1
	_send(id)


# ---------------------------------------------------------------- guests: told everything

func _send(id: String) -> void:
	if not _host() or brk == "nosync":
		return
	rpc("_sync", _packed(list[id]))


func _packed(rec: Dictionary) -> Array:
	return [rec["id"], rec["kind"], rec["at"], rec["t"], rec["width"], rec["state"], rec["clock"], rec["broken"].duplicate(), int(shuts.get(rec["id"], 0))]


func _on_peer(peer: int) -> void:
	if not _host() or brk == "nosync":
		return
	for id in list:
		rpc_id(peer, "_sync", _packed(list[id]))


@rpc("authority", "call_remote", "reliable")
func _sync(p: Array) -> void:
	var id := str(p[0])
	var t: Vector3 = p[3]
	if not list.has(id):
		list[id] = {"id": id, "kind": str(p[1]), "at": p[2], "t": t, "n": Vector3(-t.z, 0.0, t.x), "width": float(p[4]),
			"timer": [], "state": OPEN, "clock": 0.0, "broken": [false, false]}
		_build(list[id])
	var rec: Dictionary = list[id]
	shuts[id] = int(p[8])
	rec["state"] = str(p[5])
	rec["clock"] = float(p[6])
	rec["broken"] = p[7]
	stats["synced"] += 1


# ---------------------------------------------------------------- traffic and people

## How far the nose of this car is from a shut crossing's stop line ahead of it, or INF. A car that is
## too near to stop when the lamps start (as on amber, ambient.gd) is let through, and the choice is
## kept in its record `c` for that shutting: it does not stop a metre short, nor go once it has begun
## to stop.
func stop_for(v: Node3D, half: float, speed: float, c: Dictionary) -> float:
	if brk == "ignore":
		return INF
	var best := INF
	var f: Vector3 = v.global_basis.z * Vector3(1, 0, 1)
	if f.length() < 0.1:
		return INF
	f = f.normalized()
	for id in list:
		var rec: Dictionary = list[id]
		var rel: Vector3 = (v.global_position - rec["at"]) * Vector3(1, 0, 1)
		if rel.length() > 90.0:
			continue
		var k := kind_of(rec)
		var s: float = rel.dot(rec["n"])
		var along: float = rel.dot(rec["t"])
		var fn: float = f.dot(rec["n"])
		var mine: String = "x_" + str(id)
		if not closed(id):
			c.erase(mine)
			continue
		if absf(along) > float(rec["width"]) * 0.5 + 1.5 or fn * s >= 0.0 or absf(fn) < 0.4:
			continue                     # (not on this road, or going away from the track)
		var line: float = float(k.get("zone_half", 2.6)) + float(k.get("stop_back", 3.0))
		var d: float = (absf(s) - half - line) / absf(fn)
		if absf(s) - half < float(k.get("zone_half", 2.6)):
			continue                     # (its nose is on the track already: on across)
		var key: String = "%s:%d" % [id, int(shuts.get(id, 0))]
		var choice: String = str(c.get(mine, ""))
		if not choice.begins_with(key):
			var must: bool = d > speed * speed / (2.0 * 3.5) + 0.5 or str(rec["state"]) != WARN      # (too near to stop only as the lamps first flash: one first seen later stops however it can)
			choice = key + ("|stop" if must else "|go")
			c[mine] = choice
			stats["held" if must else "ran"] += 1
		if choice.ends_with("|stop"):
			best = minf(best, d)
	return best


## Whether a car may be put on the road at `at`, heading `dir` at `speed` (ambient.gd's two places that
## put traffic on: the spawn and the far crowd's hand-over). Never on the danger strip or between a
## line and its track; and, while the crossing is shut, never so near before its line that it could
## not stop there braking as for a red light (item 789, run 2).
func spawn_clear(at: Vector3, dir: Vector3, speed: float, half: float = 2.2) -> bool:
	if brk == "spawn":
		return true
	var f: Vector3 = dir * Vector3(1, 0, 1)
	if f.length() < 0.01:
		return true
	f = f.normalized()
	for id in list:
		var rec: Dictionary = list[id]
		var rel: Vector3 = (at - rec["at"]) * Vector3(1, 0, 1)
		if rel.length() > 120.0 or absf(rel.dot(rec["t"])) > float(rec["width"]) * 0.5 + 6.0:
			continue
		var k := kind_of(rec)
		var line: float = float(k.get("zone_half", 2.6)) + float(k.get("stop_back", 3.0))
		var s: float = rel.dot(rec["n"])
		if absf(s) - half < line + 1.0:
			return false                 # (on the track, or between its lines: open or shut)
		var fn: float = f.dot(rec["n"])
		if closed(id) and fn * s < 0.0 and absf(s) - half - line < speed * speed / (2.0 * 3.0) + 15.0:
			return false                 # (coming at it, shut, too near to stop at the line)
	return true


## Somebody on foot began to wait: counted once a person a shutting (stats "walk_held").
func note_walker(who: Node) -> void:
	var n := 0
	for id in shuts:
		n += int(shuts[id])
	var key := "%d:%d" % [who.get_instance_id(), n]
	if not _walk_seen.has(key):
		_walk_seen[key] = true
		stats["walk_held"] += 1


## Whether somebody on foot at `p`, walking to `goal`, waits here now: a shut crossing whose danger
## strip lies between, and they are not on it already, and within walk_wait of its line.
func walker_held(p: Vector3, goal: Vector3) -> bool:
	if brk == "ignore":
		return false
	for id in list:
		if not closed(id):
			continue
		var rec: Dictionary = list[id]
		var k := kind_of(rec)
		var rel: Vector3 = (p - rec["at"]) * Vector3(1, 0, 1)
		var along: float = rel.dot(rec["t"])
		if absf(along) > float(rec["width"]) * 0.5 + 4.0:
			continue
		var zone := float(k.get("zone_half", 2.6))
		var s: float = rel.dot(rec["n"])
		if absf(s) < zone + 0.3 or absf(s) > zone + float(k.get("stop_back", 3.0)) + float(k.get("walk_wait", 4.5)):
			continue
		var g: float = ((goal - rec["at"]) * Vector3(1, 0, 1)).dot(rec["n"])
		if signf(g) != signf(s) or absf(g) < zone + 0.3:
			return true
	return false


# ---------------------------------------------------------------- the look and the sound

func _build(rec: Dictionary) -> void:
	var k := kind_of(rec)
	var root := Node3D.new()
	root.name = "Crossing_" + str(rec["id"])
	var main := get_tree().current_scene
	(main.get("world") if main != null and main.get("world") != null else self).add_child(root)
	root.global_position = rec["at"]
	var n: Vector3 = rec["n"]
	var t: Vector3 = rec["t"]
	var half_w: float = float(rec["width"]) * 0.5
	var line: float = float(k.get("zone_half", 2.6)) + float(k.get("stop_back", 3.0))
	var arms := []
	var lamps := []
	var areas := []
	var arm_len: float = half_w + 0.2
	var h: float = float(k.get("arm_height", 1.05))
	var cols: Array = k.get("arm_colors", ["#ffffff", "#c8202a"])
	for s in 2:
		var side: float = 1.0 if s == 0 else -1.0
		var d: Vector3 = -n * side                       # the way traffic on this side comes towards the track
		var right: Vector3 = d.cross(Vector3.UP)
		var post := Node3D.new()
		root.add_child(post)
		post.position = n * side * line + right * (half_w + 0.5)
		post.basis = Basis(right, Vector3.UP, right.cross(Vector3.UP))   # (x along to the road's edge: the arm reaches back over the lane, -x)
		var pole := MeshInstance3D.new()
		var pm := CylinderMesh.new()
		pm.top_radius = 0.08
		pm.bottom_radius = 0.1
		pm.height = 3.2
		pole.mesh = pm
		pole.position = Vector3(0, 1.6, 0)
		pole.material_override = _mat(str(k.get("post_color", "#d8d6d0")))
		post.add_child(pole)
		var pair := []
		for i in 2:                                       # two lamps on a bar, facing the traffic
			var lamp := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = 0.15
			sm.height = 0.3
			lamp.mesh = sm
			lamp.position = Vector3(-0.35 + 0.7 * i, 2.5, 0.12)
			var m := _mat(str(k.get("lamp_off", "#3a0a06")))
			m.emission_enabled = true
			m.emission = Color(str(k.get("lamp_color", "#ff2a14")))
			m.emission_energy_multiplier = 0.0
			lamp.material_override = m
			post.add_child(lamp)
			pair.append(m)
		lamps.append(pair)
		var pivot := Node3D.new()
		pivot.position = Vector3(0, h, 0)
		post.add_child(pivot)
		var stripes := 6
		for i in stripes:
			var bar := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(arm_len / stripes, float(k.get("arm_thick", 0.12)), 0.1)
			bar.mesh = bm
			bar.position = Vector3(-(i + 0.5) * arm_len / stripes, 0, 0)
			bar.material_override = _mat(str(cols[i % cols.size()]))
			pivot.add_child(bar)
		var area := Area3D.new()
		area.collision_layer = 0
		area.collision_mask = 0xFFFF
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(arm_len, 0.6, 0.6)
		cs.shape = box
		cs.position = Vector3(-arm_len * 0.5, 0, 0)
		area.add_child(cs)
		pivot.add_child(area)
		var id: String = rec["id"]
		area.body_entered.connect(func(b): _hit(b, id, s))
		arms.append(pivot)
		areas.append(area)
	var bell := AudioStreamPlayer3D.new()
	bell.stream = _bell(k)
	bell.bus = "Ambience"      # (machines and bells: the menu's "Ambience"; never Master, tools/options.gd)
	bell.volume_db = float(k.get("bell_db", -4.0))
	bell.unit_size = 12.0
	bell.position = Vector3(0, 2.6, 0)
	root.add_child(bell)
	var crack := AudioStreamPlayer3D.new()
	crack.bus = "Crashes"      # (a gate broken by a car)
	var snd := "res://mods/base/sounds/" + str(k.get("break_sound", ""))
	if ResourceLoader.exists(snd):
		crack.stream = load(snd)
	root.add_child(crack)
	_nodes[rec["id"]] = {"root": root, "arms": arms, "lamps": lamps, "areas": areas, "bell": bell, "crack": crack, "drawn_broken": [false, false], "angle": [PI * 0.47, PI * 0.47]}


func _mat(col: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(col)
	return m


## The bell, made here: one strike of a small bell (a few partials, ringing down), struck bell_strikes
## times a second, looped.
func _bell(k: Dictionary) -> AudioStreamWAV:
	if _bell_stream != null:
		return _bell_stream
	var rate := 22050
	var per: float = 1.0 / maxf(0.5, float(k.get("bell_strikes", 2.4)))
	var count := int(rate * per)
	var hz := float(k.get("bell_hz", 1180.0))
	var data := PackedByteArray()
	data.resize(count * 2)
	for i in count:
		var tt := float(i) / rate
		var env := exp(-tt * 9.0) * minf(1.0, tt * 800.0)
		var v := env * (0.6 * sin(TAU * hz * tt) + 0.25 * sin(TAU * hz * 2.76 * tt) + 0.15 * sin(TAU * hz * 5.4 * tt) * exp(-tt * 20.0))
		data.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 26000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = rate
	w.data = data
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = count
	_bell_stream = w
	return w


func _draw(rec: Dictionary, delta: float) -> void:
	var nd: Dictionary = _nodes.get(rec["id"], {})
	if nd.is_empty():
		return
	var k := kind_of(rec)
	var st: String = rec["state"]
	var gate: float = maxf(0.1, float(k.get("gate_secs", 3.0)))
	var up := PI * 0.47
	var want: float = up if st in [OPEN, WARN] else 0.0
	for s in 2:
		var a: float = nd["angle"][s]
		a = move_toward(a, want, up / gate * delta)
		nd["angle"][s] = a
		var pivot: Node3D = nd["arms"][s]
		pivot.rotation = Vector3(0, 0, -a)               # (the arm reaches along -x: up is a turn about z)
		nd["areas"][s].monitoring = _host() and st in [LOWER, DOWN]
		var b: bool = rec["broken"][s]
		if b != nd["drawn_broken"][s]:
			nd["drawn_broken"][s] = b
			pivot.visible = not b
			if b:
				_snap(nd, pivot)
	var lit: bool = st != OPEN
	var phase: int = int(_flash * float(k.get("flash_hz", 1.1)) * 2.0) % 2
	for pair in nd["lamps"]:
		for i in 2:
			pair[i].emission_energy_multiplier = (4.0 if (lit and i == phase) else 0.0)
	var bell: AudioStreamPlayer3D = nd["bell"]
	if lit and not bell.playing:
		bell.play()
	elif not lit and bell.playing:
		bell.stop()


## A lowered arm snapped off: a crack, and the arm on the road (it lies there until put back).
func _snap(nd: Dictionary, pivot: Node3D) -> void:
	var crack: AudioStreamPlayer3D = nd["crack"]
	if crack.stream != null:
		crack.global_position = pivot.global_position
		crack.play()
	var bit := RigidBody3D.new()
	bit.collision_layer = 0
	bit.collision_mask = 1
	var mesh := MeshInstance3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	var span: float = 0.0
	for c in pivot.get_children():
		if c is MeshInstance3D:
			span += (c.mesh as BoxMesh).size.x
	box.size = Vector3(span * 0.6, 0.12, 0.1)
	shape.shape = box
	var bm := BoxMesh.new()
	bm.size = box.size
	mesh.mesh = bm
	mesh.material_override = _mat("#e8e4dc")
	bit.add_child(mesh)
	bit.add_child(shape)
	nd["root"].add_child(bit)
	bit.global_transform = pivot.global_transform.translated_local(Vector3(-span * 0.6, 0, 0))
	bit.linear_velocity = Vector3(randf_range(-2, 2), 2.0, randf_range(-2, 2))
	get_tree().create_timer(40.0).timeout.connect(bit.queue_free)
