extends Node
## Where a player wakes after an arrest or a death (item 607; walaby, 2026-12-18, the fun audit:
## "right now nothing because we have no money system", so nothing is taken, only the place
## changes). Arrested: outside the nearest police station, which is what the court's terminal
## has always said ("remanded to the nearest police station", police/court.json). Dead, with no
## home: outside the nearest hospital. A player with a home still wakes there after a death.
## The places are data (mods/base/wake/places.json): block ids, read from the map's squares, so
## a station or hospital on any map, or a mod's, counts. The host answers the hook
## player_comes_back (core/main.gd come_back_at); tools/wake_places.gd checks it.
##     rule base:wake_places 0 switches the answers off (a mod, or a check that needs nobody to answer)
##     --wake-break=off   made fault: never answers (tools/wake_places.gd must FAIL)

var places: Dictionary = {}
var last: Dictionary = {}          # host: the newest answer, {id, why, block, at} (for the check)
var _off := OS.get_cmdline_user_args().has("--wake-break=off")


func _ready() -> void:
	for f in Mods.data("wake").values():
		if f is Dictionary:
			for why in f:
				if f[why] is Dictionary:
					places[why] = f[why]
	Hooks.on("player_comes_back", _answer)


func _answer(info) -> void:
	if _off or not multiplayer.is_server() or float(Rules.get_value("base:wake_places", 1.0)) <= 0.0:
		return
	var why := str(info.get("why", ""))
	var rule = places.get(why)
	if not rule is Dictionary:
		return
	var main := get_tree().current_scene
	if main == null or main.get("city") == null or main.get("players") == null:
		return
	var id := int(info.get("id", 0))
	if bool(rule.get("skip_if_home", false)) and main.has_method("_home_wake") and main._home_wake(id) is Vector3:
		return
	var p: Node3D = main.players.get_node_or_null(str(id))
	var near: Vector3 = p.global_position if p != null else Vector3.ZERO
	var spot = spot_for(main, rule, near)
	if spot is Vector3:
		info["at"] = spot
		last = {"id": id, "why": why, "block": _block, "at": spot}


var _block := ""


## The sidewalk outside the nearest square holding one of the rule's blocks, or null.
func spot_for(main: Node, rule: Dictionary, near: Vector3) -> Variant:
	var city = main.city
	var ids: Array = rule.get("blocks", [])
	var best = null
	var best_d := float(rule.get("within", 20000.0))
	for k: Vector2i in city.cells:
		if not ids.has(str(city.cells[k].get("block_id", ""))):
			continue
		var mid := Vector3(k.x * city.cell_size, 0.0, k.y * city.cell_size)
		var d := Vector2(mid.x - near.x, mid.z - near.z).length()
		if d < best_d:
			best_d = d
			best = k
	if best == null:
		return null
	_block = str(city.cells[best]["block_id"])
	var middle := Vector3(best.x * city.cell_size, 0.0, best.y * city.cell_size)
	# The nearest point of a road to the square's middle, then a few steps back towards it: the
	# sidewalk on the building's side of the street.
	var road = null
	var road_d := INF
	for seg in city.road_segments_near([middle], city.cell_size):
		var a: Vector2 = city.corner_flat(seg[0])
		var b: Vector2 = city.corner_flat(seg[1])
		var m := Vector2(middle.x, middle.z)
		var t := clampf((m - a).dot(b - a) / maxf((b - a).length_squared(), 0.001), 0.0, 1.0)
		var q := a + (b - a) * t
		if q.distance_to(m) < road_d:
			road_d = q.distance_to(m)
			road = q
	var flat := Vector2(middle.x, middle.z)
	if road is Vector2:
		var back: Vector2 = (flat - road).normalized() if flat.distance_to(road) > 0.1 else Vector2.ZERO
		flat = road + back * minf(float(rule.get("street_step", 7.0)), road_d)
	return main.ground(Vector3(flat.x, 0.0, flat.y)) + Vector3.UP
