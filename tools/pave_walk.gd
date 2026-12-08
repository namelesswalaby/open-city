extends Node
## Check: in Stanehollow people walk on the pavements its streets draw, not at the side of the road
## (item 249; walaby, playing, 2026-12-07: "npcs in stanehollow walk on the side of the road instead
## of the sidewalks").
##     -- --host --pavewalk --map=base:region          (no window; about four minutes)
##     ... --pavewalk-old                              the footways back at 1.2 m past the lanes
##                                                     (city.footway_on_flags false): must FAIL
## On region.json, at PLACES squares of the blocks walked along their roads (mods/base/people/
## footways.json: Stanehollow, the quarry), spaced SPACED m apart, the player stands WATCH seconds
## with the town's walkers out (the clock at 13:00). Every step, every walker who is up and calm,
## whose feet are on a way's ground (core/ways.gd, paved_at: its lanes, its shoulder or its kerbed
## pavement): the share of that time on the pavement must be at least PAVE_SHARE, over at least
## LEAST_SECS walker-seconds. (A walker off every way, in a yard or on a country lane's verge, is
## not counted: where a lane has no pavement the edge is right, Iteration 421.)
## Ends PAVEWALK: PASS or FAIL.

const WATCH := 60.0
const PLACES := 3
const SPACED := 150.0
const PAVE_SHARE := 0.8
const LEAST_SECS := 2000.0       # (item 249: 4,048 before the change, 4,280 after; 280 when the main streets' footways were lost to rounding and only the back streets' were left)

var main: Node
var me: Node3D
var city: Node
var ambient: Node
var _stand := Vector3.INF
var _watching := false
var _t := 0.0
var _parts := {}                 # the part of a way under walkers' feet -> walker seconds


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	ambient = Hooks.get_node_or_null("base_ambient")
	if main.map_id != "base:region" or ambient == null or city.ways == null:
		print("PAVEWALK: FAIL: needs --map=base:region and the ambient script (on %s)" % main.map_id)
		get_tree().quit(1)
		return
	if OS.get_cmdline_user_args().has("--pavewalk-old"):
		city.footway_on_flags = false
	Rules.set_value("base:police", 0)
	Rules.set_value("base:time_of_day", 13.0)
	print("PAVEWALK rules: pedestrians %s; footways on the flags %s" % [Rules.get_value("base:pedestrians", 0), city.footway_on_flags])
	var kinds: Array = city._footway_kinds()
	var watched: Array = []
	var done := 0
	for cell in city.map.get("cells", []):
		if done >= PLACES:
			break
		if not kinds.has(str(cell.get("block", ""))):
			continue
		var at: Vector3 = city.origin(Vector2i(int(cell["at"][0]), int(cell["at"][1])))
		var far := true
		for w: Vector3 in watched:
			if Vector2(at.x - w.x, at.z - w.z).length() < SPACED:
				far = false
		if not far:
			continue
		watched.append(at)
		if await _watch_at(at, "%s at %s" % [cell["block"], cell["at"]]) > 20.0:
			done += 1
	var on_way := 0.0
	for part in _parts:
		if part != "off":
			on_way += float(_parts[part])
	var share := float(_parts.get("pavement", 0.0)) / maxf(on_way, 0.001)
	var ok := on_way >= LEAST_SECS and share >= PAVE_SHARE
	print("PAVEWALK pavement: %s: %.1f walker-seconds on a way's ground, %.1f%% of them on its pavement (at least %.0f%%); by part: %s" % ["ok" if ok else "FAIL", on_way, share * 100.0, PAVE_SHARE * 100.0, _rounded(_parts)])
	print("PAVEWALK: %s" % ("PASS" if ok else "FAIL: pavement"))
	get_tree().quit(0 if ok else 1)


func _watch_at(at: Vector3, what: String) -> float:
	_put_me(at)
	city.refresh()
	for i in 120:
		await get_tree().physics_frame
	var was := _parts.duplicate()
	_watching = true
	var until := _t + WATCH
	while _t < until:
		await get_tree().physics_frame
	_watching = false
	var here := 0.0
	var pave := 0.0
	for part in _parts:
		var d := float(_parts[part]) - float(was.get(part, 0.0))
		if part != "off":
			here += d
		if part == "pavement":
			pave += d
	# (the square's own footways, for reading a failure: how many, and how many lie on a pavement)
	var k: Vector2i = city.cell_of(at)
	var loops: Array = city.pavement_loops().filter(func(l): return city.cell_of(l[0]) == k)
	var on_flags := 0
	for l: Array in loops:
		var mid: Vector3 = (l[0] + l[1]) * 0.5
		if str(city.ways.paved_at(mid.x, mid.z).get("part", "")) == "pavement":
			on_flags += 1
	print("PAVEWALK place %s at (%.0f, %.0f): %.1f walker-seconds on a way, %.1f on its pavement; %d walkers now; the square's loops %d, %d of them on a pavement" % [what, at.x, at.z, here, pave, ambient.walkers.size(), loops.size(), on_flags])
	return here


func _physics_process(delta: float) -> void:
	_t += delta
	_hold_me()
	if not _watching:
		return
	for w in ambient.walkers:
		var n: Node = w["node"]
		if not is_instance_valid(n) or n.dead or n.knocked > 0.0 or n.get("aboard") not in [null, ""]:
			continue
		if n.scared > 0.0 or n.angry > 0.0:
			continue
		var feet: Vector3 = n.global_position
		var under: Dictionary = city.ways.paved_at(feet.x, feet.z)
		var part := str(under.get("part", "off")) if not under.is_empty() else "off"
		_parts[part] = float(_parts.get(part, 0.0)) + delta


static func _rounded(d: Dictionary) -> Dictionary:
	var out := {}
	for k in d:
		out[k] = snappedf(float(d[k]), 0.1)
	return out


func _put_me(at: Vector3) -> void:
	_stand = Vector3(at.x, city.height(at.x, at.z) + 1.0, at.z)
	me.global_position = _stand
	if me.get("velocity") != null:
		me.velocity = Vector3.ZERO


func _hold_me() -> void:
	if _stand != Vector3.INF and me != null and me.global_position.distance_to(_stand) > 1.5:
		me.global_position = _stand
		if me.get("velocity") != null:
			me.velocity = Vector3.ZERO
