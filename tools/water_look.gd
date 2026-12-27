extends Node
## Check: the water's look (core/water.gdshader, core/water_view.gd; docs/ideas/post_jan1_specs.md).
##     -- --host --waterlook --port=N       (no window; under a minute)
##   W1 sheets   every sheet of water in the city wears core/water.gdshader, compiled, with its ripples and the map's colour
##   W2 ring     a ring asked for is on every sheet, where it was asked for, and grows older; gone when its time is up
##   W3 eight    nine rings at once: eight on the water, the oldest gone
##   W4 splash   the player's own splash leaves a ring where they are
##   W5 wake     a boat under way leaves rings behind it, and one lying still leaves none
##   W6 waver    the view under water wavers, and the water's colour is still on it
## Breaks (each must FAIL its own): --water-plain (W1, and what hangs on it), --waterlook-break=ring (rings asked for and never
## drawn: W2 to W5), =nine (none let go: W3), =wake (boats leave none: W5).
## The pictures (--shots --views=tools/water_look_views.json) are the look; this is the guard. Ends WATERLOOK: PASS or FAIL (n).

const WaterView := preload("res://core/water_view.gd")
const Buoyancy := preload("res://core/buoyancy.gd")

var main: Node
var fails := 0
var seen := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var view: Node = main.water_view
	var sheets := get_tree().get_nodes_in_group("water_sheets")
	var all: Array = main.city.get_children().filter(func(c): return c is MeshInstance3D and str(c.name).begins_with("Water") and c.name != "WaterUnderside")
	var bad: Array = []
	for s: MeshInstance3D in all:
		var mat := s.material_override as ShaderMaterial
		var names: Array = mat.shader.get_shader_uniform_list().map(func(u): return u["name"]) if mat != null else []
		if not sheets.has(s) or not names.has("rings") or not mat.shader.code.contains("hint_depth_texture") or not mat.get_shader_parameter("ripples") is NoiseTexture2D or not mat.get_shader_parameter("albedo") is Color:
			bad.append(str(s.name))
	_check("W1 sheets", bad.is_empty() and not all.is_empty(), "%d sheets, not in the water's own shader: %s" % [all.size(), bad])

	view.ring(Vector3(12, 0, 34), 0.8)
	await _wait(0.4)
	var on := _rings(sheets)
	var ok: bool = on.size() == sheets.size() and on.all(func(r): return r.size() == 1 and r[0].x == 12.0 and r[0].y == 34.0 and r[0].z > 0.2 and is_equal_approx(r[0].w, 0.8))
	await _wait(WaterView.RING_FOR + 0.2)
	var after := _rings(sheets)
	_check("W2 ring", ok and after.all(func(r): return r.is_empty()), "after 0.4 s %s, at the end %s" % [on, after])

	for i in 9:
		view.ring(Vector3(100 + i, 0, 0), 1.0)
	await _wait(0.1)
	on = _rings(sheets)
	_check("W3 eight", view._rings.size() == 8 and not on.is_empty() and on.all(func(r): return r.size() == 8 and r[0].x == 101.0 and r[7].x == 108.0), "%d kept, %d on the water" % [view._rings.size(), on[0].size() if not on.is_empty() else 0])
	await _wait(WaterView.RING_FOR + 0.2)

	var me: Node3D = main.local_player()
	var sea: Vector3 = Buoyancy.find_water(main.city, me.global_position, 2.0, 3000.0)
	me.teleport(sea + Vector3(0, -0.8, 8))
	await _wait(3.0)
	view._rings.clear()
	me._splash()
	await _wait(0.1)
	on = _rings(sheets)
	_check("W4 splash", not on.is_empty() and on[0].size() >= 1 and Vector2(on[0][0].x, on[0][0].y).distance_to(Vector2(me.global_position.x, me.global_position.z)) < 2.0, "%s; they are at %s" % [on, me.global_position])
	await _wait(WaterView.RING_FOR + 0.2)

	var boat: Node3D = main.spawn_entity({"id": "base:motorboat", "xform": Transform3D(Basis(), sea + Vector3.UP * 0.6), "transient": true})
	me.teleport(main.ground(me.global_position + Vector3(0, 0, 40)) + Vector3.UP * 30.0)      # (out of the water: a swimmer leaves rings too)
	me.stance = ""
	await _wait(3.0)
	view._rings.clear()
	await _wait(1.0)
	var still: int = view._rings.filter(func(r): return r[0].distance_to(Vector2(boat.global_position.x, boat.global_position.z)) < 6.0).size()
	var under_way := 0
	for i in 90:
		boat.linear_velocity = -boat.global_basis.z * 6.0
		await get_tree().physics_frame
		under_way = maxi(under_way, _rings(sheets)[0].filter(func(r): return Vector2(r.x, r.y).distance_to(Vector2(boat.global_position.x, boat.global_position.z)) < 14.0).size() if not sheets.is_empty() else 0)
	_check("W5 wake", still == 0 and under_way >= 2, "lying still %d, under way %d (they are %.0f m off)" % [still, under_way, boat.global_position.distance_to(me.global_position)])

	var wash: ColorRect = view._wash
	var code: String = wash.material.shader.code if wash.material is ShaderMaterial else ""
	_check("W6 waver", code.contains("hint_screen_texture") and code.contains("COLOR.a") and wash.color.a > 0.0, "a material %s, colour %s" % [wash.material != null, wash.color])
	print("WATERLOOK: PASS (%d checks)" % seen if fails == 0 else "WATERLOOK: FAIL (%d of %d)" % [fails, seen])
	get_tree().quit(0 if fails == 0 else 1)


## The rings each sheet shows now, the empty places left out.
func _rings(sheets: Array) -> Array:
	return sheets.map(func(s):
		var v = s.material_override.get_shader_parameter("rings")
		return Array(v).filter(func(r): return r.w > 0.0) if v != null else [])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _check(what: String, ok: bool, why: String) -> void:
	seen += 1
	fails += 0 if ok else 1
	print("WATERLOOK %s %s: %s" % ["ok" if ok else "FAIL", what, why])
