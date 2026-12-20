extends Node
## Check: P79, the look of rain on every block (the PC's rain pass, 2026-12-07). The pictures of
## the city and Stanehollow in the rain are a views file (with a window):
##     -- --host --map=base:region --shots --views=tools/rain_look_views.json --weather=rain --out=rain_look
## and the worst three they showed are mended; this checks those three in the game itself, headless:
##     -- --host --map=base:region --rainlook --weather=rain --port=N
## Ends RAINLOOK: PASS or FAIL.
##   R1 the city's walls and roofs: stood at the city's start in the rain, the one shader every
##      generated building is drawn by (core/building_detail.gd) carries the wet (core/wet_look.gd,
##      buildings_wet(): wet_building), it draws ten or more meshes there, and wet.json's
##      wall_gloss, wall_runs and roof_pools are above 0.
##   R2 the sheds' cladding and brick: stood in the quarry's lorry yard ([74, 55]), the models'
##      "sheet" and "brick" materials (wet.json "surfaces") carry the wet pass. (The metal ones by
##      material name: a material picked up with a different first word, metal, is not judged.)
##   R3 the gutters: the squares' ground shader, wet, runs water along the kerb (core/wet_look.gd,
##      GROUND_WET: "oc_gutter"), and wet.json's "gutter" is above 0.
## -- --rainlook-census prints every material name met at each place and whether it is wetted.
## --rainlook-break=walls never makes the buildings' shader wet (R1 must FAIL), =metal takes
## "sheet" and "brick" out of the surfaces (R2), =gutter takes the gutter out of the ground (R3).

const WetLook := preload("res://core/wet_look.gd")
const BuildingDetail := preload("res://core/building_detail.gd")

class _Holder extends Node:
	var _ground_shader: Shader
	func _init(s: Shader) -> void:
		_ground_shader = s


var main: Node
var failed := 0
var brk := ""
var census := false


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--rainlook-break="):
			brk = arg.get_slice("=", 1)
		elif arg == "--rainlook-census":
			census = true
	if brk == "metal":
		var s: Dictionary = WetLook.data().get("surfaces", {})
		for w in ["sheet", "brick"]:
			s.erase(w)
	if brk == "walls":
		WetLook.buildings_done = true     # (as if done: the buildings' shader is never made wet)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:time_of_day", 14.0)
	await _wait(1.0)

	# R1 the city's walls and roofs (all drawn by core/building_detail.gd's one material)
	await _go(Vector3(-200, 0, -560))
	await _wait(3.0)
	var bmat: ShaderMaterial = BuildingDetail._material
	var bcode: String = bmat.shader.code if bmat != null and bmat.shader != null else ""
	var users := 0
	for mi: MeshInstance3D in main.find_children("*", "MeshInstance3D", true, false):
		if bmat != null and mi.material_override == bmat:
			users += 1
	var compiled := _has_uniform(bmat.shader if bmat else null, "wall_runs")
	_check("R1 the buildings' wet shader compiles (its uniform list, which a failed compile leaves empty, holds wall_runs: %s)" % compiled, compiled)
	var d := WetLook.data()
	var wg := float(d.get("wall_gloss", 0.0))
	var wr := float(d.get("wall_runs", 0.0))
	var rp := float(d.get("roof_pools", 0.0))
	_check("R1 the city's buildings in the rain: their shader wet (%s, wet_building in it: %s), %d meshes drawn by it, wall gloss %.2f, runs %.2f, roof pools %.2f" % [WetLook.buildings_done, bcode.contains("wet_building("), users, wg, wr, rp],
		WetLook.buildings_done and bcode.contains("wet_building(") and users >= 10 and wg > 0.0 and wr > 0.0 and rp > 0.0)
	if census:
		_materials(Vector3(-200, 0, -560), 120.0, "city start")

	# R2 the sheds' metal in the quarry's lorry yard
	var size: float = float(main.city.cell_size)
	var yard := Vector3(74 * size, 0.0, 55 * size)
	await _go(yard + Vector3(0, 0, 20))
	await _wait(4.0)
	var there := _materials(yard, size, "quarry yard")
	var metal: Array = there.filter(func(r): return r[0].get_slice("_", 0) in ["sheet", "brick"])
	var metal_wet := metal.filter(func(r): return r[1])
	_check("R2 the sheds' metal in the quarry yard: %d of %d metal materials wetted (%s)" % [metal_wet.size(), metal.size(), ", ".join(metal.map(func(r): return r[0]))],
		metal.size() >= 1 and metal_wet.size() == metal.size())

	# R3 the gutters
	var shader: Shader = main.city.get("_ground_shader")
	var code := shader.code if shader else ""
	if brk == "gutter":
		code = code.replace("oc_gutter", "oc_no")
	var ground_ok := _has_uniform(shader, "gutter")
	_check("R3 the ground's wet shader compiles (its uniform list holds gutter: %s)" % ground_ok, ground_ok)
	var gutter := float(WetLook.data().get("gutter", 0.0))
	_check("R3 the gutters: the ground's shader wet (%s), runs water by the kerb (%s), wet.json gutter %.2f" % [WetLook.ground_done, code.contains("oc_gutter"), gutter],
		WetLook.ground_done and code.contains("oc_gutter") and gutter > 0.0)

	# R7 a new scene (after a trip to the title) brings a new ground shader: it must get the wet too
	var fresh := Shader.new()
	fresh.code = "shader_type spatial;\nvoid fragment() {\n" + WetLook.GROUND_END
	var again := false
	if brk != "title":
		WetLook.apply(_Holder.new(fresh), WetLook.wet, WetLook.rain)   # through apply(), as the keeper does
		again = fresh.code.contains("oc_wet")
	_check("R7 a new city's ground shader is made wet too (oc_wet in it: %s)" % fresh.code.contains("oc_wet"), again and fresh.code.contains("oc_wet"))

	if census:
		await _go(Vector3(7112, 0, 5470))
		await _wait(4.0)
		_materials(Vector3(7112, 0, 5470), 120.0, "Stanehollow")
		await _go(Vector3(-1350, 0, -450))
		await _wait(4.0)
		_materials(Vector3(-1350, 0, -450), 150.0, "docks")

	print("RAINLOOK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


## Every named BaseMaterial3D on a mesh within `radius` of `at`: [[name, wetted], ...], one per name.
func _materials(at: Vector3, radius: float, label: String) -> Array:
	var by_name := {}
	for mi: MeshInstance3D in main.find_children("*", "MeshInstance3D", true, false):
		if not mi.is_visible_in_tree() or mi.mesh == null:
			continue
		var p := mi.global_position
		if Vector2(p.x - at.x, p.z - at.z).length() > radius:
			continue
		for s in mi.mesh.get_surface_count():
			for mat in [mi.get_surface_override_material(s), mi.mesh.surface_get_material(s)]:
				if mat is BaseMaterial3D:
					var n := str(mat.resource_name)
					var wet: bool = mat.next_pass != null
					by_name[n] = bool(by_name.get(n, false)) or wet
	var out := []
	for n in by_name:
		out.append([n, by_name[n]])
	if census:
		out.sort()
		print("CENSUS %s: %s" % [label, ", ".join(out.map(func(r): return "%s%s" % [r[0] if r[0] != "" else "(unnamed)", "*" if r[1] else ""]))])
	return out


## Whether a shader compiled with a uniform of that name (the server lists none for a shader that failed).
func _has_uniform(shader: Shader, uniform_name: String) -> bool:
	if shader == null:
		return false
	for u: Dictionary in shader.get_shader_uniform_list():
		if str(u.get("name", "")) == uniform_name:
			return true
	return false


func _go(p: Vector3) -> void:
	var me: Node3D = main.local_player()
	me.position = main.ground(Vector3(p.x, 1.0, p.z))
	me.velocity = Vector3.ZERO
	main.city.refresh()
	await _wait(1.0)


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
