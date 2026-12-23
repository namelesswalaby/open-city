extends Node
## Check: Oxgate's mall, the hospital's emergency department and Motors on Main's showroom light their windows at
## night (tools/make_oxgate_hospital.py puts core/blocks/night_glass.gd in each model with glass). Before, those three,
## the only models in the medical quarter left unpainted, stood black while every painted building round them lit.
## In the real game, on the squares the city builds:
##   L1 each of the three stands, holds a NightGlass, and it found panes and lit some of them;
##   L2 its glass is drawn by the night shader (get_active_material: the game's look puts overrides on every model), and
##      the lit panes' corners carry the mark the shader lights (COLOR.r = 1);
##   L3 no surface in those squares still wears the model's own "glass" material: no dark glass left beside the lit.
##     godot --headless --path . tools/oxgate_night_lit.tscn -- --solo --map=base:region
## Ends with OXGATE_NIGHT_LIT: PASS or FAIL. To see it fail: --break=dark (every NightGlass there undone, the glass as
## the model has it: the fault as it was).

const NightGlass := preload("res://core/blocks/night_glass.gd")
const WANT := {"oxgate_mall_b2": "Mall", "oxgate_hospital_c1": "Emergency", "oxgate_dealer_a1": "Showroom"}

var main: Node
var failed := 0
var broke := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--break="):
			broke = a.get_slice("=", 1)
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	print("OXGATE_NIGHT_LIT %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: Node3D = main.local_player()
	var city: Node = main.city
	var squares := {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		var nm := str(c.get("block", "")).trim_prefix("base:")
		if WANT.has(nm):
			squares[nm] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	_say(squares.size() == WANT.size(), "L0 %d of the %d squares are on the map" % [squares.size(), WANT.size()])
	for nm: String in squares:
		var k: Vector2i = squares[nm]
		me.global_position = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 0.5
		var t := 0.0
		while t < 90.0 and not (city.is_loaded(k) and city.is_live(k)):
			await get_tree().create_timer(0.5).timeout
			t += 0.5
		for i in 10:
			await get_tree().process_frame
		var root = city.cells.get(k, {}).get("root")
		if root == null:
			_say(false, "L1 %s was not built" % nm)
			continue
		var glasses: Array = (root as Node).find_children("NightGlass", "", true, false)
		if broke == "dark":
			for ng in glasses:
				ng.undo()
		var mine: Array = glasses.filter(func(ng): return str(ng.get_parent().name) == WANT[nm])
		var ng = mine[0] if mine.size() == 1 else null
		_say(ng != null and ng.panes > 0 and ng.lit > 0, "L1 %s: the %s's NightGlass: %d found, %d panes, %d lit at night"
				% [nm, WANT[nm], mine.size(), ng.panes if ng else 0, ng.lit if ng else 0])
		var shaded := 0
		var marked := 0
		var dark := 0
		for mi: MeshInstance3D in (root as Node).find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for i in mi.mesh.get_surface_count():
				var own: Material = mi.mesh.surface_get_material(i)
				if own != null and str(own.resource_name) == "glass":
					dark += 1
				var mat := mi.get_active_material(i) as ShaderMaterial
				if ng != null and mi.is_ancestor_of(ng) == false and ng.get_parent().is_ancestor_of(mi) and mat != null \
						and mat.shader != null and mat.shader.code.contains("oc_night") and mat.shader.code.contains("COLOR.r"):
					shaded += 1
					var colours = mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
					if colours != null and Array(colours).any(func(c): return c.r > 0.5):
						marked += 1
		_say(shaded > 0 and marked > 0, "L2 %s: %d glass surfaces drawn by the night shader, %d with lit panes marked" % [nm, shaded, marked])
		_say(dark == 0, "L3 %s: %d surfaces still wear the model's own dark glass" % [nm, dark])
	print("OXGATE_NIGHT_LIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	var quiet := 0                       # (a square still being built as the program ends is reported as leaked: tools/oxgate_main.gd)
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
