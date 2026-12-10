extends Node
## Lightning (Ada's design, Iteration 287, Part 10 and Part 4's flash; built in WS7). Node "Lightning",
## a child of the weather keeper (core/weather_keeper.gd), which steps it: the same path on every
## machine, so the host's aimed strike reaches each guest through this node's own call.
##
## - **Worked-out strikes (W1)**: the map in cells of `cell` metres (2 km), the trains' shared clock
##   (core/trains.gd `now()`: the host's, which a guest keeps to within a few milliseconds) in ticks
##   of `tick` seconds (4). For a cell and a tick, Weather.draw("bolt/<seed>/<cx>/<cz>/<tick>") under
##   thunder x tick / 60 says a strike falls (the record's `thunder` is strikes a minute in a cell);
##   the same text with "/x", "/z" and "/t" says where in the cell and when in the tick. This machine
##   works the nine cells round its own eye, a tick ahead, so two players side by side see the same
##   flash at the same moment and count the same seconds to the thunder. Nothing is sent. They hurt
##   nobody.
## - **Never more than `most_a_second` (3) flashes in any second**: a strike that would make one more
##   in some second is dropped (`cap`). The strikes of a tick are taken in the order of their time and
##   cell, so machines that work the same cells drop the same ones.
## - **The look**: each strike within `see` (8 km) of the eye is handed, at the moment it falls, to
##   the PC's core/bolt_look.gd (`strike(place, key)`, Windows 110), which draws the bolt from the
##   key (the same shape on every machine), the flash on the light and the sky, and the scorch. Each
##   player's option "Lightning flashes" (full, soft, off; core/options.gd) is handed to it:
##   flashing light harms some people.
## - **The thunder**: each strike asks the keeper's sound (core/weather_sound.gd `thunder_at`) with
##   the flash's own moment, so the count of seconds is true to the distance.
## - **The aimed strike that hurts is the host's, and off** (the rule base:lightning_strikes; its
##   numbers in mods/base/rules/lightning_strikes.json). On, while it thunders, the host aims one
##   strike at each player under the open sky every `aim_every` seconds: with `odds` it lands on them
##   (within 1 m), else between `reach` and `near` metres off. It casts a ray down from `cloud_base`
##   and the strike lands on what the ray meets first: a roof takes it, and nobody under it is hurt.
##   A person within `radius` of where it lands takes `harm` through the ordinary harm
##   (core/combat.gd `damage`: the blood, the ragdoll and the death are the game's own), to `reach`
##   a part falling to `harm_at_reach`; somebody in a car is kept by its metal, the car takes
##   `vehicle_harm`. The host sends where it landed to every machine (`_aimed`), which flashes and
##   thunders it there.
##
## Every number is mods/base/weather/lightning.json (a mod's laid over key by key) and the rule's
## file. Checked by `--weathers=bolt` (tools/weathers_bolt.gd); `--weathers-break=clock` puts the
## guest's clock a second out, which the check must catch.

const Weather := preload("res://core/weather.gd")
const Options := preload("res://core/options.gd")
const BoltLook := preload("res://core/bolt_look.gd")
const FILE := "lightning"
const RULE := "base:lightning_strikes"
const KEEP := 200                    # strikes kept in `made` (the check reads them)

var keeper: Node
var conf: Dictionary = {}
var made: Array = []                 # strikes this machine has flashed: {key, x, z, t (the clock), unix (when it flashed here), aimed}
var aimed: Array = []                # aimed strikes this machine was told of: {at, t, unix, hurt}
var flash := 0.0                     # the look's flash now, 0 to 1, after the option (core/bolt_look.gd's)
var drawn := 0                       # strikes handed to the look that it drew (it drops a fourth in a second too)
var flash_peak := 0.0                # the most since the check last cleared it
var dropped := 0                     # strikes the cap dropped
var aims := 0                        # the host: aims made
var break_roof := false              # the check's fault (--weathers-break=roof): aim at a player under a roof too
var struck := 0                      # every strike flashed here, all told (tools/soak.gd prints it: WS9)
var _pending: Array = []             # worked strikes not yet flashed, in time order
var _done: Dictionary = {}           # "cx/cz/tick" -> true: worked already
var _kept_t: Array = []              # the clock times of the strikes kept, for the cap (the last few seconds)
var _next_aim: Dictionary = {}       # the host: peer -> the clock time of its next aim


func _ready() -> void:
	name = "Lightning"


## lightning.json, a mod's laid over the base's key by key.
static func read_conf() -> Dictionary:
	var tree := Engine.get_main_loop() as SceneTree
	var mods: Node = tree.root.get_node_or_null("Mods") if tree else null
	var list: Array = []
	if mods:
		var all: Dictionary = mods.data(Weather.FOLDER)
		for k: String in all:
			if k.get_slice(":", 1) == FILE:
				list.append(all[k])
	return Weather.merged(list)


## The strike of one cell in one tick, or {} (pure: the same on every machine).
static func cell_strike(seed: int, cx: int, cz: int, tick: int, thunder: float, c: Dictionary) -> Dictionary:
	var tick_s := float(c.get("tick", 4.0))
	var cell := float(c.get("cell", 2000.0))
	var p := clampf(thunder * tick_s / 60.0, 0.0, 1.0)
	if p <= 0.0:
		return {}
	var base := "bolt/%d/%d/%d/%d" % [seed, cx, cz, tick]
	if Weather.draw(base) >= p:
		return {}
	return {"key": "%d/%d/%d" % [cx, cz, tick], "x": (cx + Weather.draw(base + "/x")) * cell,
		"z": (cz + Weather.draw(base + "/z")) * cell, "t": (tick + Weather.draw(base + "/t")) * tick_s}


## The strikes of the given cells over ticks [from, to], in time order (then by key), the cap applied
## if `cap` (pure: the check works whole minutes with it). Returns {"kept": [...], "dropped": n}.
static func strikes(seed: int, cells: Array, from: int, to: int, thunder: float, c: Dictionary, cap := true) -> Dictionary:
	var all: Array = []
	for tick in range(from, to + 1):
		for k: Vector2i in cells:
			var s := cell_strike(seed, k.x, k.y, tick, thunder, c)
			if not s.is_empty():
				all.append(s)
	all.sort_custom(_earlier)
	if not cap:
		return {"kept": all, "dropped": 0}
	var kept: Array = []
	var times: Array = []
	var n := 0
	for s: Dictionary in all:
		if fits(times, float(s["t"]), int(c.get("most_a_second", 3))):
			times.append(float(s["t"]))
			kept.append(s)
		else:
			n += 1
	return {"kept": kept, "dropped": n}


static func _earlier(a: Dictionary, b: Dictionary) -> bool:
	return a["t"] < b["t"] or (a["t"] == b["t"] and str(a["key"]) < str(b["key"]))


## Would a flash at t keep every second to `most` flashes, with these (sorted) times kept?
static func fits(times: Array, t: float, most: int) -> bool:
	var near: Array = [t]
	for u in times:
		if absf(float(u) - t) < 1.0:
			near.append(float(u))
	if near.size() <= most:
		return true
	near.sort()
	for i in near.size() - most:
		if near[i + most] - near[i] < 1.0:
			return false
	return true


## The most flashes in any one second among these clock times.
static func most_in_a_second(times: Array) -> int:
	var t := times.duplicate()
	t.sort()
	var best := 0
	var j := 0
	for i in t.size():
		while float(t[i]) - float(t[j]) >= 1.0:
			j += 1
		best = maxi(best, i - j + 1)
	return best


func _clock() -> Node:
	var main: Node = keeper.main if keeper else null
	var tr = main.get("trains") if main else null
	if tr == null or not tr.has_method("now"):
		return null
	return tr if tr.clock_known() else null


func _seed() -> int:
	var sd = Net.shared.get("seed", {})
	return int(sd.get("seed", 0)) if sd is Dictionary else 0


## The nine cells round a place on the ground.
func cells_round(at: Vector2) -> Array:
	var cell := float(conf.get("cell", 2000.0))
	var c := Vector2i(floori(at.x / cell), floori(at.y / cell))
	var out: Array = []
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			out.append(c + Vector2i(dx, dz))
	return out


## The keeper's step: called each frame with the pure record.
func step(delta: float, rec: Dictionary) -> void:
	if conf.is_empty():
		conf = read_conf()
	var clock := _clock()
	var thunder := float(rec.get("thunder", 0.0))
	if clock != null:
		var now: float = clock.now()
		if thunder > 0.0:
			_work(now, thunder)
		_fire_due(now)
		if multiplayer.is_server():
			_aim(now, thunder)
	_light()


## Work the strikes of this tick and the next in the nine cells round the eye (each cell and tick once).
func _work(now: float, thunder: float) -> void:
	var at = keeper.eye() if keeper else null
	if at == null:
		return
	var tick_s := float(conf.get("tick", 4.0))
	var tick := floori(now / tick_s)
	var fresh: Array = []
	var seed := _seed()
	for t in [tick, tick + 1]:
		for k: Vector2i in cells_round(at):
			var key := "%d/%d/%d" % [k.x, k.y, t]
			if _done.has(key):
				continue
			_done[key] = true
			var s := cell_strike(seed, k.x, k.y, t, thunder, conf)
			if not s.is_empty() and float(s["t"]) >= now:
				fresh.append(s)
	if _done.size() > 400:
		for key: String in _done.keys():
			if int(key.get_slice("/", 2)) < tick - 1:
				_done.erase(key)
	if fresh.is_empty():
		return
	fresh.sort_custom(_earlier)
	var most := int(conf.get("most_a_second", 3))
	for s: Dictionary in fresh:
		if fits(_kept_t, float(s["t"]), most):
			_kept_t.append(float(s["t"]))
			_pending.append(s)
		else:
			dropped += 1
	_kept_t = _kept_t.filter(func(u): return float(u) > now - 2.0)
	_pending.sort_custom(_earlier)


func _fire_due(now: float) -> void:
	while not _pending.is_empty() and float(_pending[0]["t"]) <= now:
		var s: Dictionary = _pending.pop_front()
		var late := now - float(s["t"])
		var e := {"key": s["key"], "x": s["x"], "z": s["z"], "t": s["t"], "late": late,
			"unix": Time.get_unix_time_from_system() - late, "aimed": false}
		_strike_here(Vector3(float(s["x"]), 0.0, float(s["z"])), str(s["key"]), late)
		_keep(e)


func _keep(e: Dictionary) -> void:
	struck += 1
	made.append(e)
	if made.size() > KEEP:
		made.pop_front()


## A strike seen here: its look (the PC's core/bolt_look.gd draws the bolt, the flash on the light
## and the scorch, for a strike within `see` of the eye) and its thunder.
func _strike_here(place: Vector3, key: String, late := 0.0) -> void:
	var usec := Time.get_ticks_usec() - int(late * 1e6)
	var at = keeper.eye() if keeper else null
	var d := Vector2(place.x, place.z).distance_to(at) if at != null else INF
	var main: Node = keeper.main if keeper else null
	var look = main.get("bolt_look") if main else null
	if d < float(conf.get("see", 8000.0)) and look != null and look.has_method("strike"):
		if look.strike(place, key):
			drawn += 1
	var snd = keeper.sound if keeper else null
	if snd != null and snd.has_method("thunder_at"):
		snd.thunder_at(place, usec)


## The option "Lightning flashes" handed to the look, and the look's flash read back (for the check).
func _light() -> void:
	if BoltLook.flashes != Options.flashes:
		BoltLook.flashes = Options.flashes
	var main: Node = keeper.main if keeper else null
	var look = main.get("bolt_look") if main else null
	flash = float(look.get("flash")) if look != null else 0.0
	flash_peak = maxf(flash_peak, flash)


# --- the aimed strike: the host's ---

func rule() -> Dictionary:
	return Mods.rules.get(RULE, {})


func _aim(now: float, thunder: float) -> void:
	if thunder <= 0.0 or float(Rules.get_value(RULE, 0.0)) == 0.0:
		_next_aim.clear()
		return
	var r := rule()
	var every := maxf(float(r.get("aim_every", 40.0)), 0.5)
	var main: Node = keeper.main if keeper else null
	var players: Node = main.get("players") if main else null
	if players == null:
		return
	for p in players.get_children():
		if not (p is Node3D) or p.get("peer_id") == null:
			continue
		var peer := int(p.peer_id)
		if not _next_aim.has(peer):
			_next_aim[peer] = now + randf() * every         # (the first aim at a player comes some time within the first period)
			continue
		if now < float(_next_aim[peer]):
			continue
		_next_aim[peer] = now + every
		if main.combat != null and main.combat.is_dead(peer):
			continue
		var feet: Vector3 = p.global_position
		var v = p.get("vehicle")
		var flying: bool = v != null and is_instance_valid(v) and not (v.get("fly") as Dictionary).is_empty()
		if Weather.open_at(feet, [p.get_rid()]) <= 0.0 and not break_roof:
			continue                                           # (under a roof: nothing is aimed)
		var odds := float(r.get("odds", 0.1)) * (float(r.get("aircraft", 3.0)) if flying else 1.0)
		var place: Vector3
		if randf() < odds:
			var a := randf() * TAU
			place = feet + Vector3(cos(a), 0.0, sin(a)) * randf() * 1.0
		else:
			var a := randf() * TAU
			var reach := float(r.get("reach", 6.0))
			place = feet + Vector3(cos(a), 0.0, sin(a)) * lerpf(reach + 1.0, maxf(float(r.get("near", 30.0)), reach + 1.0), randf())
		aim_at(place, now)


## The host: an aimed strike at a place on the ground (the check calls it by hand too). The ray from
## the cloud's base down; what it meets first is struck. Returns {at, hit (the collider's name),
## hurt: [names]}.
func aim_at(place: Vector3, now := NAN) -> Dictionary:
	if not multiplayer.is_server():
		return {}
	if conf.is_empty():
		conf = read_conf()
	aims += 1
	var r := rule()
	var top := float(conf.get("cloud_base", 600.0))
	var land := Vector3(place.x, place.y, place.z)
	var hit_name := ""
	var world: World3D = get_viewport().find_world_3d() if is_inside_tree() else null
	if world != null:
		var q := PhysicsRayQueryParameters3D.create(Vector3(place.x, place.y + top, place.z), Vector3(place.x, place.y - 50.0, place.z))
		var hit := world.direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			land = hit["position"]
			hit_name = str((hit["collider"] as Node).name) if hit["collider"] is Node else ""
	var hurt := _harm(land, r)
	var clock := _clock()
	var t: float = now if not is_nan(now) else (clock.now() if clock != null else 0.0)
	_aimed.rpc(land, t, hurt)
	return {"at": land, "hit": hit_name, "hurt": hurt}


## The host: the harm where an aimed strike lands. Names of who and what took it.
func _harm(land: Vector3, r: Dictionary) -> Array:
	var main: Node = keeper.main if keeper else null
	if main == null or main.combat == null:
		return []
	var radius := float(r.get("radius", 3.0))
	var reach := float(r.get("reach", 6.0))
	var harm := float(r.get("harm", 200.0))
	var at_reach := float(r.get("harm_at_reach", 40.0))
	var out: Array = []
	var people: Array = []
	var players: Node = main.get("players")
	if players:
		people.append_array(players.get_children())
	people.append_array(get_tree().get_nodes_in_group("npcs"))
	for p in people:
		if not (p is Node3D) or not is_instance_valid(p) or p.get("dead") == true:
			continue
		if p.get("in_car") == true or p.get("vehicle") != null:
			continue                                           # (a car's metal keeps them: the car takes it)
		var feet: Vector3 = p.global_position
		var d := Vector2(feet.x - land.x, feet.z - land.z).length()
		var above := land.y - feet.y
		if d > reach or above > 3.0 or above < -2.0:
			continue                                           # (a roof's strike lands well over the heads under it)
		if Weather.open_at(feet, [p.get_rid()]) <= 0.0:
			continue
		var amount := harm if d <= radius else lerpf(harm, at_reach, (d - radius) / maxf(reach - radius, 0.01))
		main.combat.damage(p, amount, 0, {"at": feet + Vector3.UP * 1.6, "from": land + Vector3.UP * 5.0, "dir": Vector3.DOWN, "lightning": true})
		out.append(str(p.name))
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not (v is Node3D) or not is_instance_valid(v):
			continue
		var at: Vector3 = (v as Node3D).global_position
		var above := land.y - at.y
		if Vector2(at.x - land.x, at.z - land.z).length() > radius + 2.0 or above > 4.0 or above < -3.0:
			continue                                           # (a car under a roof is as safe as a person: the roof took it)
		if Weather.open_at(at, [v.get_rid()]) <= 0.0:
			continue
		main.combat.damage(v, float(r.get("vehicle_harm", 400.0)), 0, {"from": land, "lightning": true})
		out.append(str(v.name))
	return out


## Every machine: the host's aimed strike, where it put it.
@rpc("authority", "call_local", "reliable")
func _aimed(at: Vector3, t: float, hurt: Array) -> void:
	if conf.is_empty():
		conf = read_conf()
	if not Net.finite(at) or not Net.finite(t):
		return
	var e := {"at": at, "t": t, "unix": Time.get_unix_time_from_system(), "hurt": hurt}
	aimed.append(e)
	if aimed.size() > KEEP:
		aimed.pop_front()
	var key := "aimed/%.2f/%.1f/%.1f" % [t, at.x, at.z]
	_keep({"key": key, "x": at.x, "z": at.z, "t": t, "late": 0.0, "unix": e["unix"], "aimed": true})
	_strike_here(at, key)


## The check: forget what has been made and seen.
func clear_seen() -> void:
	made.clear()
	aimed.clear()
	flash_peak = 0.0
	dropped = 0
