extends Node
## Check: water is dark at night (item 365; walaby's photo at 02:48 under an overcast sky: a wide water
## read saturated royal blue, brighter than the land and the sky). The water's colour stood in for
## daylight scattered in it but was lit by the night's blue fill like paint; now core/look.gd's "night"
## option leaves only the map's "water_night" share of it at full night (the global oc_night).
##     -- --host --waternight --port=24601       (no window; well under a minute)
##     ... --waternight-break     the water's colour whole at night again: "dims" and "land" must FAIL
## For the sea's sheet ("Water") and every sheet of the map's "waters" ("Water2" ...):
##   follows   its shader reads oc_night, and by day (oc_night 0) its colour is the map's colour, whole
##   dims      at full night at most 0.3 of its colour is left (the map's "water_night")
##   land      at full night its colour (what the night's fill light lights) is no brighter, in its
##             brightest channel, than the map's verge (the land beside it) by day's colour
## The pictures (--shots, the sea at 02:48 clear and overcast, and noon) are the look; this is the guard.
## Ends WATERNIGHT: PASS or WATERNIGHT: FAIL (n).

var main: Node
var fails := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var verge := Color.from_string(str(city.map.get("verge_color", "#5f6e48")), Color.GRAY).srgb_to_linear()
	var land := maxf(verge.r, maxf(verge.g, verge.b))
	var sheets := 0
	for c in city.get_children():
		if not (c is MeshInstance3D and str(c.name).begins_with("Water") and c.name != "WaterUnderside"):
			continue
		sheets += 1
		var mat := c.material_override as ShaderMaterial
		if mat == null:
			_fail("follows", "%s has no shader material" % c.name)
			continue
		var albedo: Color = mat.get_shader_parameter("albedo")
		var reads := mat.shader.code.contains("oc_night")
		var keep_v = mat.get_shader_parameter("night_keep")
		var keep: float = float(keep_v) if keep_v != null and reads else 1.0
		var lin := albedo.srgb_to_linear()
		var night_top := maxf(lin.r, maxf(lin.g, lin.b)) * keep
		print("WATERNIGHT %s: colour %s, reads oc_night %s, left at night %.2f, brightest at night %.3f (land by day %.3f)" % [
			c.name, albedo.to_html(), reads, keep, night_top, land])
		if not reads:
			_fail("follows", "%s: its shader does not read oc_night" % c.name)
		if keep > 0.3:
			_fail("dims", "%s: %.2f of its colour left at full night (at most 0.3)" % [c.name, keep])
		if night_top > land:
			_fail("land", "%s: %.3f at night, brighter than the land's %.3f" % [c.name, night_top, land])
	if sheets == 0:
		_fail("follows", "no water sheet in the city")
	print("WATERNIGHT: PASS (%d sheets)" % sheets if fails == 0 else "WATERNIGHT: FAIL (%d)" % fails)
	get_tree().quit()


func _fail(what: String, why: String) -> void:
	fails += 1
	print("WATERNIGHT FAIL %s: %s" % [what, why])
