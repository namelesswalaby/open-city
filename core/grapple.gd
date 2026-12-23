extends Node
## The grappling hook and winching tether on foot (rule base:grappling; data under "grapple" in
## movement/on_foot.json). One node, "Grapple" under main, the same path on every machine for RPCs.
##
## Three things one gadget key (<grapple>, C as shipped) and its companion (<tether>, H) do:
##   1. Zip and pendulum swing: tap <grapple> on any solid face, roof, crane, vehicle, boat,
##      aircraft or train car to latch a taut cable and swing; hold <grapple> to winch/zip straight
##      to the anchor; hold <crouch> to pay out slack; press <jump> in the air to launch off with
##      momentum, or tap <grapple> again to let go.
##   2. Yank: tap <grapple> on a loose prop (up to yank.mass_limit kg) or a person on foot, or hold
##      <move_back> + <grapple> on a vehicle, to yank it toward you on the host.
##   3. Winching tether: press <tether> on one thing (or world surface) and <tether> on a second to
##      connect them with a live winching steel cable on the host; <unweld> cuts tethers on a thing.
##
## The pure physics sums (swing_step, launch_vel, yank_impulse, tether_force) are static and hold no
## scene state, so tools/grapple.gd checks both the arithmetic and the live host+guest game.

const Movement := preload("res://core/movement.gd")
const Look := preload("res://core/look.gd")
const Aboard := preload("res://core/aboard.gd")
const Controls := preload("res://core/controls.gd")

const DEFAULTS := {
	"range": 48.0,
	"min_length": 1.6,
	"hold_to_zip": 0.2,
	"zip_speed": 22.0,
	"zip_accel": 65.0,
	"zip_lift": 2.2,
	"slack_speed": 10.0,
	"swing_thrust": 14.0,
	"swing_keep": 0.996,
	"taut_pull": 14.0,
	"release_up": 4.6,
	"release_forward": 2.8,
	"break_distance": 95.0,
	"yank": {
		"mass_limit": 300.0,
		"push": 2600.0,
		"speed": 15.0,
		"vehicle_push": 18000.0,
		"vehicle_speed": 10.5,
		"lift": 0.32,
		"npc_damage": 5.0,
	},
	"tether": {
		"reel_speed": 7.5,
		"min_length": 1.4,
		"stiffness": 5500.0,
		"damping": 520.0,
		"max_force": 38000.0,
		"npc_topple_force": 450.0,
		"max_per_player": 6,
		"max_total": 16,
		"break_distance": 110.0,
	},
	"look": {
		"color": "#2b2f36",
		"tether_color": "#3d444f",
		"preview_color": "#e0a63a",
		"hook_color": "#737c88",
		"radius": 0.018,
	},
	"sounds": {
		"fire": "sounds/grapple_fire.wav",
		"hit": "sounds/grapple_hit.wav",
		"winch": "sounds/grapple_winch.wav",
		"release": "sounds/grapple_release.wav",
		"miss": "sounds/grapple_miss.wav",
		"gain_db": -6.0,
	},
	"poses": {
		"grapple": "aim",
		"swing": "fall",
	},
}

## Made faults for tools/grapple.gd (--grapple-break=swing|yank|tether|rule): each must turn its check red.
static var no_swing := false
static var no_yank := false
static var no_tether := false
static var ignore_rule := false

var main: Node
var tethers: Array = []              # host: [{id, by, a_name, a_local, b_name, b_local, rest, min_len}]
var stats := {"yanks": 0, "misses": 0, "tethers": 0, "untethers": 0, "refused": 0, "snapped": 0}
var _next_tether_id := 1
var _snaps: Array = []               # every machine: short whip lines [{by, target, local, hit, t, dur, end_world}]
var _cables_root: Node3D
var _cable_pool: Array = []          # [Node3D] reused cable+hook visual rigs
var _cable_mesh: CylinderMesh
var _hook_mesh: CylinderMesh
var _mats: Dictionary = {}
var _winch_voice: AudioStreamPlayer3D


static func conf() -> Dictionary:
	var out := DEFAULTS.duplicate(true)
	var m := Movement.conf()
	if m.get("grapple") is Dictionary:
		_over(out, m["grapple"])
	if m.has("_dir"):
		out["_dir"] = m["_dir"]
	return out


static func enabled() -> bool:
	return true if ignore_rule else bool(Rules.get_value("base:grappling", true))


static func _over(under: Dictionary, top: Dictionary) -> void:
	for k in top:
		if under.get(k) is Dictionary and top[k] is Dictionary:
			_over(under[k], top[k])
		else:
			under[k] = top[k]


# --- Pure physics sums (no scene needed; checked directly and in live play by tools/grapple.gd) ---

## One physics step for a latched player's body. `pos` is feet position, `vel` current velocity,
## `anchor` world anchor point, `anchor_vel` anchor's velocity (moving car/helicopter), `length`
## current rope rest length. Returns {"vel": Vector3, "length": float, "arrived": bool}.
static func swing_step(pos: Vector3, vel: Vector3, anchor: Vector3, anchor_vel: Vector3, length: float,
		steer_dir: Vector3, reel_in: bool, pay_out: bool, on_floor: bool, dt: float, c: Dictionary = {}) -> Dictionary:
	var cfg := conf() if c.is_empty() else c
	var min_len := maxf(0.8, float(cfg["min_length"]))
	var max_len := maxf(min_len + 1.0, float(cfg["range"]))
	var chest := pos + Vector3.UP * 1.1
	var to := anchor - chest
	var dist := to.length()
	var new_vel := vel
	var new_len := clampf(length, min_len, max_len)
	if reel_in:
		var zip_v := float(cfg["zip_speed"])
		new_len = maxf(min_len, minf(new_len, dist) - zip_v * dt)
		if dist <= min_len:
			var keep := anchor_vel + (vel - anchor_vel) * 0.3
			keep.y = maxf(keep.y, anchor_vel.y + 1.6)
			return {"vel": keep, "length": min_len, "arrived": true}
		var dir := to / maxf(0.001, dist)
		var want := anchor_vel + dir * zip_v
		if on_floor and want.y < float(cfg["zip_lift"]):
			want.y = float(cfg["zip_lift"])
		new_vel = vel.move_toward(want, float(cfg["zip_accel"]) * dt)
		return {"vel": new_vel, "length": new_len, "arrived": false}
	if pay_out:
		new_len = minf(max_len, new_len + float(cfg["slack_speed"]) * dt)
	if not on_floor and steer_dir != Vector3.ZERO:
		new_vel += steer_dir.limit_length(1.0) * float(cfg["swing_thrust"]) * dt
	if no_swing:
		return {"vel": new_vel, "length": new_len, "arrived": false}
	var next_chest := chest + new_vel * dt
	var next_anchor := anchor + anchor_vel * dt
	var away := next_chest - next_anchor
	var next_dist := away.length()
	if next_dist > new_len and next_dist > 0.001:
		var out_n := away / next_dist
		var rel_v := new_vel - anchor_vel
		var out_speed := rel_v.dot(out_n)
		if out_speed > 0.0:
			rel_v -= out_n * out_speed
			rel_v *= float(cfg["swing_keep"])
		var stretch := next_dist - new_len
		rel_v -= out_n * minf(stretch * float(cfg["taut_pull"]), float(cfg["zip_speed"]))
		new_vel = anchor_vel + rel_v
	return {"vel": new_vel, "length": new_len, "arrived": false}


## Velocity on jumping off an active grapple line in mid-air.
static func launch_vel(vel: Vector3, forward: Vector3, c: Dictionary = {}) -> Vector3:
	var cfg := conf() if c.is_empty() else c
	var flat := Vector3(forward.x, 0.0, forward.z)
	if flat.length_squared() > 0.0001:
		flat = flat.normalized()
	var out := vel + flat * float(cfg["release_forward"])
	var up := float(cfg["release_up"])
	out.y = maxf(out.y + up * 0.65, up)
	return out


## Impulse applied to a yanked RigidBody3D toward `from`, speed-capped by mass so light props do not orbit.
static func yank_impulse(from: Vector3, hit_pos: Vector3, mass: float, is_vehicle: bool, c: Dictionary = {}) -> Vector3:
	if no_yank:
		return Vector3.ZERO
	var cfg := conf() if c.is_empty() else c
	var yc: Dictionary = cfg["yank"]
	var to_me := from - hit_pos
	var flat_dir := to_me.normalized() if to_me.length() > 0.01 else Vector3.UP
	var dir := (flat_dir + Vector3.UP * float(yc["lift"])).normalized()
	var push := float(yc["vehicle_push"] if is_vehicle else yc["push"])
	var top_speed := float(yc["vehicle_speed"] if is_vehicle else yc["speed"])
	var mag := minf(push, maxf(1.0, mass) * top_speed)
	return dir * mag


## Damped spring-cable pull force on end A toward end B when stretched past `rest_len` (B gets -force).
static func tether_force(pos_a: Vector3, vel_a: Vector3, pos_b: Vector3, vel_b: Vector3, rest_len: float, c: Dictionary = {}) -> Vector3:
	if no_tether:
		return Vector3.ZERO
	var cfg := conf() if c.is_empty() else c
	var tc: Dictionary = cfg["tether"]
	var ab := pos_b - pos_a
	var dist := ab.length()
	if dist <= rest_len or dist < 0.001:
		return Vector3.ZERO
	var dir := ab / dist
	var stretch := dist - rest_len
	var rel_along := (vel_b - vel_a).dot(dir)
	var f := stretch * float(tc["stiffness"]) + rel_along * float(tc["damping"])
	if f <= 0.0:
		return Vector3.ZERO
	return dir * minf(f, float(tc["max_force"]))


# --- Target encoding & resolution on every machine ---

## Turn a raycast hit into a network-safe anchor {target, local, node}:
##   ""             world point (`local` is world coordinates)
##   "<entity>"     direct child of main.entities (`local` is in entity's local space)
##   "train:<car>"  moving metro car in group "walkable" (`local` is in car's local space)
static func encode_hit(main_node: Node, collider: Object, world_pos: Vector3) -> Dictionary:
	if main_node != null and collider is Node3D:
		var cur := collider as Node3D
		var entities: Node = main_node.get("entities")
		for _depth in 4:
			if cur == null:
				break
			if entities != null and cur.get_parent() == entities:
				return {"target": String(cur.name), "local": cur.to_local(world_pos), "node": cur}
			if cur.is_in_group("walkable"):
				return {"target": "train:" + String(cur.name), "local": cur.to_local(world_pos), "node": cur}
			cur = cur.get_parent() as Node3D
	return {"target": "", "local": world_pos, "node": collider if collider is Node3D else null}


## Resolve an encoded anchor back to {ok, node, pos, vel} on any machine.
static func resolve_anchor(main_node: Node, target_name: String, local_pt: Vector3) -> Dictionary:
	if main_node == null or not Net.finite(local_pt, 1.0e5):
		return {"ok": false}
	if target_name == "":
		return {"ok": true, "node": null, "pos": local_pt, "vel": Vector3.ZERO}
	if target_name.begins_with("train:"):
		var car_name := target_name.substr(6)
		if car_name == "" or car_name.length() > 120 or car_name.contains("/"):
			return {"ok": false}
		var car := Aboard.find(main_node.get_tree(), car_name)
		if car == null or not is_instance_valid(car) or not car.is_inside_tree():
			return {"ok": false}
		return {"ok": true, "node": car, "pos": car.to_global(local_pt), "vel": Vector3.ZERO}
	var entities: Node = main_node.get("entities")
	var ent := Net.child_named(entities, target_name) as Node3D
	if ent == null or not is_instance_valid(ent) or ent.is_queued_for_deletion() or not ent.is_inside_tree():
		return {"ok": false}
	if not Net.finite(local_pt, 250.0):
		return {"ok": false}
	var vel := (ent as RigidBody3D).linear_velocity if ent is RigidBody3D else Vector3.ZERO
	return {"ok": true, "node": ent, "pos": ent.to_global(local_pt), "vel": vel}


# --- Node setup & lifecycle ---

func setup(m: Node) -> void:
	main = m
	_cables_root = Node3D.new()
	_cables_root.name = "Cables"
	add_child(_cables_root)
	_cable_mesh = CylinderMesh.new()
	_cable_mesh.top_radius = 1.0
	_cable_mesh.bottom_radius = 1.0
	_cable_mesh.height = 1.0
	_cable_mesh.radial_segments = 6
	_cable_mesh.rings = 1
	_hook_mesh = CylinderMesh.new()
	_hook_mesh.top_radius = 0.015
	_hook_mesh.bottom_radius = 0.075
	_hook_mesh.height = 0.16
	_hook_mesh.radial_segments = 5
	_hook_mesh.rings = 1
	Hooks.on("player_left", _on_player_left)


func _on_player_left(info: Dictionary) -> void:
	var id := int(info.get("id", 0))
	if id == 0 or Net.hole("left"):
		return
	_snaps = _snaps.filter(func(s: Dictionary) -> bool: return int(s.get("by", 0)) != id)
	if not multiplayer.is_server():
		return
	var before := tethers.size()
	tethers = tethers.filter(func(t: Dictionary) -> bool: return int(t.get("by", 0)) != id)
	if tethers.size() != before:
		_publish_tethers()


func _publish_tethers() -> void:
	if not multiplayer.is_server():
		return
	var wire: Array = []
	for t: Dictionary in tethers:
		wire.append({
			"id": int(t["id"]),
			"a_name": str(t["a_name"]),
			"a_local": t["a_local"],
			"b_name": str(t["b_name"]),
			"b_local": t["b_local"],
		})
	Net.share("grapple_tethers", wire)


func shared_tethers() -> Array:
	if multiplayer.is_server():
		return tethers
	var s = Net.shared.get("grapple_tethers", [])
	return s if s is Array else []


# --- Host RPCs (validated against hostile guests: tools/troll.gd & tools/grapple.gd) ---

func _valid_asker(who: int) -> Node3D:
	if main == null or main.get("players") == null:
		return null
	var p := main.players.get_node_or_null(str(who)) as Node3D
	if p == null or not is_instance_valid(p) or bool(p.get("dead")) or bool(p.get("in_car")):
		return null
	return p


@rpc("any_peer", "call_local", "reliable")
func request_yank(entity_name: String, local_pt: Vector3, heavy: bool) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if not enabled():
		return
	var c := conf()
	var p := _valid_asker(who)
	var ent: RigidBody3D = (main.entities.get_node_or_null(entity_name) if Net.hole("names") else Net.child_named(main.entities, entity_name)) as RigidBody3D if main != null else null
	if p == null or ent == null or ent.is_queued_for_deletion() or ent.freeze:
		stats["refused"] += 1
		Net.refuse("grapple")
		return
	if not Net.hole("grapple"):
		if not Net.finite(local_pt, 120.0):
			stats["refused"] += 1
			Net.refuse("grapple")
			return
		if not Net.hole("others") and who != multiplayer.get_unique_id() and main.in_use_by_other(ent, who):
			stats["refused"] += 1
			Net.refuse("grapple")
			return
		var hit_check := ent.to_global(local_pt)
		if not main.guest_may(who, hit_check, float(c["range"]) + 15.0, "grapple", 10):
			stats["refused"] += 1
			Net.refuse("grapple")
			return
	var is_veh := ent.is_in_group("vehicles")
	var is_npc := ent.is_in_group("npcs")
	if is_veh and not heavy and not Net.hole("grapple"):
		stats["refused"] += 1
		return
	if not is_veh and not is_npc and not heavy and ent.mass > float(c["yank"]["mass_limit"]) and not Net.hole("grapple"):
		stats["refused"] += 1
		return
	var hit_world := ent.to_global(local_pt)
	var from := p.global_position + Vector3.UP * 1.1
	var imp := yank_impulse(from, hit_world, ent.mass, is_veh, c)
	if is_npc and main.get("combat") != null:
		var dmg := float(c["yank"].get("npc_damage", 5.0))
		if dmg > 0.0:
			main.combat.damage(ent, dmg, who, {"from": p.global_position, "floors": true})
	ent.sleeping = false
	ent.apply_impulse(imp, hit_world - ent.global_position)
	stats["yanks"] += 1
	Hooks.emit("grapple_yanked", {"by": who, "entity": ent, "impulse": imp, "heavy": heavy})
	_show_snap.rpc(who, String(ent.name), local_pt, true)


@rpc("any_peer", "call_local", "reliable")
func request_miss(world_end: Vector3) -> void:
	if not multiplayer.is_server() or not enabled():
		return
	var who := Net.sender()
	var p := _valid_asker(who)
	if p == null or not Net.finite(world_end, 1.0e5):
		stats["refused"] += 1
		Net.refuse("grapple")
		return
	var c := conf()
	if not Net.hole("grapple") and not main.guest_may(who, Vector3.ZERO, 0.0, "grapple_miss", 10):
		stats["refused"] += 1
		Net.refuse("grapple")
		return
	var from := p.global_position + Vector3.UP * 1.25
	var to_end := world_end - from
	var max_r := float(c["range"])
	var clamped := from + (to_end.normalized() * minf(to_end.length(), max_r) if to_end.length() > 0.05 else -p.global_basis.z * max_r)
	stats["misses"] += 1
	Hooks.emit("grapple_missed", {"by": who, "to": clamped})
	_show_snap.rpc(who, "", clamped, false)


@rpc("any_peer", "call_local", "reliable")
func request_tether(a_name: String, a_local: Vector3, b_name: String, b_local: Vector3) -> void:
	if not multiplayer.is_server() or not enabled():
		return
	var who := Net.sender()
	var p := _valid_asker(who)
	if p == null or a_name.length() > 128 or b_name.length() > 128:
		stats["refused"] += 1
		Net.refuse("tether")
		return
	var c := conf()
	var end_a := resolve_anchor(main, a_name, a_local)
	var end_b := resolve_anchor(main, b_name, b_local)
	if not bool(end_a.get("ok", false)) or not bool(end_b.get("ok", false)):
		stats["refused"] += 1
		Net.refuse("tether")
		return
	var node_a: Node = end_a.get("node")
	var node_b: Node = end_b.get("node")
	var body_a := node_a as RigidBody3D if node_a is RigidBody3D and not (node_a as RigidBody3D).freeze else null
	var body_b := node_b as RigidBody3D if node_b is RigidBody3D and not (node_b as RigidBody3D).freeze else null
	if (body_a == null and body_b == null) or (node_a != null and node_a == node_b):
		stats["refused"] += 1
		Net.refuse("tether")
		return
	var pos_a: Vector3 = end_a["pos"]
	var pos_b: Vector3 = end_b["pos"]
	if not Net.hole("grapple"):
		var max_r := float(c["range"]) + 20.0
		if p.global_position.distance_to(pos_a) > max_r or p.global_position.distance_to(pos_b) > max_r:
			stats["refused"] += 1
			Net.refuse("tether")
			return
		if not main.guest_may(who, pos_b, max_r, "tether", 8):
			stats["refused"] += 1
			Net.refuse("tether")
			return
		if who != multiplayer.get_unique_id() and not Net.hole("others"):
			if (node_a != null and node_a.get_parent() == main.entities and main.in_use_by_other(node_a, who)) \
					or (node_b != null and node_b.get_parent() == main.entities and main.in_use_by_other(node_b, who)):
				stats["refused"] += 1
				Net.refuse("tether")
				return
		for existing: Dictionary in tethers:
			var same_fwd := str(existing["a_name"]) == a_name and str(existing["b_name"]) == b_name \
				and (existing["a_local"] as Vector3).distance_to(a_local) < 0.25 and (existing["b_local"] as Vector3).distance_to(b_local) < 0.25
			var same_rev := str(existing["a_name"]) == b_name and str(existing["b_name"]) == a_name \
				and (existing["a_local"] as Vector3).distance_to(b_local) < 0.25 and (existing["b_local"] as Vector3).distance_to(a_local) < 0.25
			if same_fwd or same_rev:
				return
	var tc: Dictionary = c["tether"]
	var per_cap := maxi(1, int(tc["max_per_player"]))
	var mine := 0
	for t: Dictionary in tethers:
		if int(t["by"]) == who:
			mine += 1
	while mine >= per_cap:
		var idx := -1
		for i in tethers.size():
			if int(tethers[i]["by"]) == who:
				idx = i
				break
		if idx < 0:
			break
		tethers.remove_at(idx)
		mine -= 1
	var total_cap := maxi(1, int(tc["max_total"]))
	while tethers.size() >= total_cap:
		tethers.pop_front()
	var tid := _next_tether_id
	_next_tether_id += 1
	var start_len := maxf(float(tc["min_length"]), pos_a.distance_to(pos_b))
	tethers.append({
		"id": tid,
		"by": who,
		"a_name": a_name,
		"a_local": a_local,
		"b_name": b_name,
		"b_local": b_local,
		"rest": start_len,
		"min_len": float(tc["min_length"]),
	})
	if body_a != null:
		body_a.sleeping = false
	if body_b != null:
		body_b.sleeping = false
	stats["tethers"] += 1
	_publish_tethers()
	Hooks.emit("grapple_tethered", {"id": tid, "by": who, "a": node_a, "b": node_b})
	_play_3d.rpc("hit", pos_b)


@rpc("any_peer", "call_local", "reliable")
func request_untether(entity_name: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	if entity_name.length() > 128:
		stats["refused"] += 1
		Net.refuse("tether")
		return
	if entity_name != "" and not Net.hole("grapple"):
		var ent = main.entity_for(who, entity_name, "weld")
		if ent == null:
			stats["refused"] += 1
			return
	var cut_at := Vector3.INF
	var kept: Array = []
	for t: Dictionary in tethers:
		var matches := (entity_name == "" and int(t["by"]) == who) \
			or (entity_name != "" and (str(t["a_name"]) == entity_name or str(t["b_name"]) == entity_name))
		if matches:
			stats["untethers"] += 1
			if cut_at == Vector3.INF:
				var ea := resolve_anchor(main, str(t["a_name"]), t["a_local"])
				if bool(ea.get("ok", false)):
					cut_at = ea["pos"]
			var na = resolve_anchor(main, str(t["a_name"]), t["a_local"]).get("node")
			var nb = resolve_anchor(main, str(t["b_name"]), t["b_local"]).get("node")
			if na is RigidBody3D:
				(na as RigidBody3D).sleeping = false
			if nb is RigidBody3D:
				(nb as RigidBody3D).sleeping = false
		else:
			kept.append(t)
	if kept.size() != tethers.size():
		tethers = kept
		_publish_tethers()
		Hooks.emit("grapple_untethered", {"entity_name": entity_name, "by": who})
		if cut_at != Vector3.INF:
			_play_3d.rpc("release", cut_at)


@rpc("authority", "call_local", "reliable")
func _show_snap(by_peer: int, target_name: String, local_or_world: Vector3, was_hit: bool) -> void:
	var dur := 0.28 if was_hit else 0.20
	_snaps.append({
		"by": by_peer,
		"target": target_name,
		"local": local_or_world,
		"hit": was_hit,
		"t": 0.0,
		"dur": dur,
	})
	var p := main.players.get_node_or_null(str(by_peer)) as Node3D if main and main.get("players") else null
	if p != null:
		play_sound("fire" if was_hit else "miss", p.global_position + Vector3.UP * 1.2)
	var end := resolve_anchor(main, target_name, local_or_world)
	if was_hit and bool(end.get("ok", false)):
		play_sound("hit", end["pos"])


@rpc("authority", "call_local", "unreliable")
func _play_3d(kind: String, at: Vector3) -> void:
	play_sound(kind, at)


## Notify every local machine when a player latches or releases their personal grapple line.
func notify_sound(kind: String, at: Vector3) -> void:
	play_sound(kind, at)


# --- Host physics step for winching tethers ---

func _physics_process(delta: float) -> void:
	if main == null or not multiplayer.is_server() or tethers.is_empty():
		return
	if not enabled():
		tethers.clear()
		_publish_tethers()
		return
	var c := conf()
	var tc: Dictionary = c["tether"]
	var reel_v := float(tc["reel_speed"])
	var break_d := float(tc["break_distance"])
	var npc_topple := float(tc["npc_topple_force"])
	var changed := false
	var kept: Array = []
	for t: Dictionary in tethers:
		var ea := resolve_anchor(main, str(t["a_name"]), t["a_local"])
		var eb := resolve_anchor(main, str(t["b_name"]), t["b_local"])
		if not bool(ea.get("ok", false)) or not bool(eb.get("ok", false)):
			changed = true
			continue
		var pos_a: Vector3 = ea["pos"]
		var pos_b: Vector3 = eb["pos"]
		var dist := pos_a.distance_to(pos_b)
		if dist > break_d:
			stats["snapped"] += 1
			changed = true
			_play_3d.rpc("release", (pos_a + pos_b) * 0.5)
			continue
		var min_l := float(t["min_len"])
		t["rest"] = maxf(min_l, minf(float(t["rest"]), dist) - reel_v * delta)
		var node_a: Node = ea.get("node")
		var node_b: Node = eb.get("node")
		var body_a := node_a as RigidBody3D if node_a is RigidBody3D and not (node_a as RigidBody3D).freeze else null
		var body_b := node_b as RigidBody3D if node_b is RigidBody3D and not (node_b as RigidBody3D).freeze else null
		if body_a == null and body_b == null:
			changed = true
			continue
		var vel_a := body_a.linear_velocity + body_a.angular_velocity.cross(pos_a - body_a.global_position) if body_a != null else (ea["vel"] as Vector3)
		var vel_b := body_b.linear_velocity + body_b.angular_velocity.cross(pos_b - body_b.global_position) if body_b != null else (eb["vel"] as Vector3)
		var force := tether_force(pos_a, vel_a, pos_b, vel_b, float(t["rest"]), c)
		if force != Vector3.ZERO:
			var f_mag := force.length()
			if body_a != null:
				if body_a.is_in_group("npcs") and f_mag >= npc_topple and body_a.get("robot") is Dictionary and (body_a.get("robot") as Dictionary).is_empty():
					if body_a.has_method("_upright"):
						body_a.call("_upright", false)
					if body_a.get("knocked") != null:
						body_a.set("knocked", maxf(float(body_a.get("knocked")), 1.2))
				body_a.sleeping = false
				body_a.apply_force(force, pos_a - body_a.global_position)
			if body_b != null:
				if body_b.is_in_group("npcs") and f_mag >= npc_topple and body_b.get("robot") is Dictionary and (body_b.get("robot") as Dictionary).is_empty():
					if body_b.has_method("_upright"):
						body_b.call("_upright", false)
					if body_b.get("knocked") != null:
						body_b.set("knocked", maxf(float(body_b.get("knocked")), 1.2))
				body_b.sleeping = false
				body_b.apply_force(-force, pos_b - body_b.global_position)
		kept.append(t)
	if changed:
		tethers = kept
		_publish_tethers()


# --- Visual cables & foley sound on every machine ---

func _hand_point(p: Node3D) -> Vector3:
	if p == null:
		return Vector3.ZERO
	var right := p.global_basis.x * 0.28
	var fwd := -p.global_basis.z * 0.32
	var up := Vector3.UP * (0.78 if str(p.get("stance")) == "crouch" else 1.28)
	return p.global_position + up + right + fwd


func _mat_for(hex: String) -> Material:
	if not _mats.has(hex):
		_mats[hex] = Look.mat(Color.from_string(hex, Color(0.2, 0.22, 0.25)), {"rough": 0.45})
	return _mats[hex]


func _ensure_rig(idx: int) -> Node3D:
	while _cable_pool.size() <= idx:
		var rig := Node3D.new()
		rig.name = "Cable_%d" % _cable_pool.size()
		var line := MeshInstance3D.new()
		line.name = "Line"
		line.mesh = _cable_mesh
		line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rig.add_child(line)
		var hook := MeshInstance3D.new()
		hook.name = "Hook"
		hook.mesh = _hook_mesh
		hook.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rig.add_child(hook)
		_cables_root.add_child(rig)
		_cable_pool.append(rig)
	return _cable_pool[idx]


func _place_cable(idx: int, from: Vector3, to: Vector3, radius: float, line_hex: String, hook_hex: String, show_hook := true) -> void:
	var rig := _ensure_rig(idx)
	var span := to - from
	var dist := span.length()
	if dist < 0.02 or not Net.finite(from, 1.0e5) or not Net.finite(to, 1.0e5):
		rig.visible = false
		return
	rig.visible = true
	var dir := span / dist
	var ref := Vector3.FORWARD if absf(dir.dot(Vector3.UP)) > 0.96 else Vector3.UP
	var side := ref.cross(dir).normalized()
	var back := dir.cross(side).normalized()
	var basis := Basis(side, dir, back)
	var line := rig.get_node("Line") as MeshInstance3D
	line.global_transform = Transform3D(basis.scaled(Vector3(radius, dist, radius)), (from + to) * 0.5)
	line.material_override = _mat_for(line_hex)
	var hook := rig.get_node("Hook") as MeshInstance3D
	hook.visible = show_hook
	if show_hook:
		hook.global_transform = Transform3D(basis, to - dir * 0.07)
		hook.material_override = _mat_for(hook_hex)


## Active cables drawn right now (read by tools/grapple.gd on host and guest).
func cables_drawn() -> int:
	var n := 0
	for rig: Node3D in _cable_pool:
		if rig.visible:
			n += 1
	return n


func _process(delta: float) -> void:
	if main == null or _cables_root == null:
		return
	var c := conf()
	var lk: Dictionary = c["look"]
	var rad := maxf(0.005, float(lk["radius"]))
	var used := 0
	var winching_at := Vector3.INF

	# 1. Every player's active self-grapple cable + local pending tether preview
	if main.get("players") != null:
		for p in main.players.get_children():
			if not (p is Node3D) or bool(p.get("dead")) or bool(p.get("in_car")):
				continue
			if bool(p.get("grapple_on")):
				var end := resolve_anchor(main, str(p.get("grapple_target")), p.get("grapple_local"))
				if bool(end.get("ok", false)):
					var hand := _hand_point(p)
					_place_cable(used, hand, end["pos"], rad, str(lk["color"]), str(lk["hook_color"]), true)
					used += 1
					if bool(p.get("grapple_zip")) and winching_at == Vector3.INF:
						winching_at = hand
			if bool(p.get("is_local")):
				var tf = p.get("tether_first")
				if tf is Dictionary and not (tf as Dictionary).is_empty():
					var pend := resolve_anchor(main, str(tf.get("target", "")), tf.get("local", Vector3.ZERO))
					if bool(pend.get("ok", false)):
						_place_cable(used, _hand_point(p), pend["pos"], rad * 0.85, str(lk["preview_color"]), str(lk["hook_color"]), true)
						used += 1

	# 2. Shared world winching tethers
	for t in shared_tethers():
		if not (t is Dictionary):
			continue
		var ea := resolve_anchor(main, str(t.get("a_name", "")), t.get("a_local", Vector3.ZERO))
		var eb := resolve_anchor(main, str(t.get("b_name", "")), t.get("b_local", Vector3.ZERO))
		if bool(ea.get("ok", false)) and bool(eb.get("ok", false)):
			_place_cable(used, ea["pos"], eb["pos"], rad * 1.1, str(lk["tether_color"]), str(lk["hook_color"]), true)
			used += 1
			if winching_at == Vector3.INF and (ea["pos"] as Vector3).distance_to(eb["pos"]) > float(c["tether"]["min_length"]) + 0.25:
				winching_at = ((ea["pos"] as Vector3) + (eb["pos"] as Vector3)) * 0.5

	# 3. Brief whip-snap lines (yanks and misses: the Conversation Rule)
	var live_snaps: Array = []
	for s: Dictionary in _snaps:
		s["t"] = float(s["t"]) + delta
		var u := clampf(float(s["t"]) / maxf(0.05, float(s["dur"])), 0.0, 1.0)
		if u >= 1.0:
			continue
		live_snaps.append(s)
		var p := main.players.get_node_or_null(str(s["by"])) as Node3D if main.get("players") else null
		var end := resolve_anchor(main, str(s["target"]), s["local"])
		if p != null and bool(end.get("ok", false)):
			var hand := _hand_point(p)
			var reach_share := sin(u * PI) if not bool(s["hit"]) else (1.0 - smoothstep(0.45, 1.0, u))
			var tip := hand.lerp(end["pos"], clampf(reach_share, 0.05, 1.0))
			_place_cable(used, hand, tip, rad * 0.9, str(lk["color"]), str(lk["hook_color"]), bool(s["hit"]))
			used += 1
	_snaps = live_snaps

	for i in range(used, _cable_pool.size()):
		(_cable_pool[i] as Node3D).visible = false

	_update_winch_audio(winching_at, c)


func play_sound(kind: String, at: Vector3) -> void:
	if main == null or not is_inside_tree() or DisplayServer.get_name() == "headless":
		return
	var c := conf()
	var sc: Dictionary = c.get("sounds", {})
	var file := str(sc.get(kind, ""))
	if file == "":
		return
	var dir := str(c.get("_dir", Mods.dir_of("base")))
	var stream: AudioStream = Mods.sound(dir.path_join(file))
	if stream == null:
		return
	var voice := AudioStreamPlayer3D.new()
	voice.stream = stream
	voice.volume_db = float(sc.get("gain_db", -6.0))
	voice.bus = "Foley"
	voice.unit_size = 6.0
	voice.max_distance = 75.0
	main.add_child(voice)
	voice.global_position = at
	voice.finished.connect(voice.queue_free)
	voice.play()


func _update_winch_audio(at: Vector3, c: Dictionary) -> void:
	if DisplayServer.get_name() == "headless":
		return
	if at == Vector3.INF:
		if _winch_voice != null and _winch_voice.playing:
			_winch_voice.stop()
		return
	if _winch_voice == null:
		var sc: Dictionary = c.get("sounds", {})
		var file := str(sc.get("winch", ""))
		if file == "":
			return
		var dir := str(c.get("_dir", Mods.dir_of("base")))
		var stream: AudioStream = Mods.sound(dir.path_join(file))
		if stream == null:
			return
		if stream is AudioStreamWAV:
			var dup := (stream as AudioStreamWAV).duplicate() as AudioStreamWAV
			dup.loop_mode = AudioStreamWAV.LOOP_FORWARD
			dup.loop_begin = 0
			dup.loop_end = int(dup.mix_rate * dup.get_length())
			stream = dup
		_winch_voice = AudioStreamPlayer3D.new()
		_winch_voice.name = "WinchVoice"
		_winch_voice.stream = stream
		_winch_voice.volume_db = float(sc.get("gain_db", -6.0)) - 2.0
		_winch_voice.bus = "Foley"
		_winch_voice.unit_size = 5.0
		_winch_voice.max_distance = 65.0
		add_child(_winch_voice)
	_winch_voice.global_position = at
	if not _winch_voice.playing:
		_winch_voice.play()
