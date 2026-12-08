extends Node
## Development tool: Stanehollow at dusk (Windows 112, pool item P38).
##     -- --port=24611 --host --stanehollowdusk --map=base:region --time=19.5
## The town keeps its squares built (extra anchors, as a far guest would) and checks, on the
## pieces the city really stood there, that:
##   D1 every stone building in the town has its window glass lit at night: each building the
##      block scenes give a NightGlass (core/blocks/night_glass.gd, written in by the
##      tools/make_*.py through tools/night_glass_tscn.py) is there, has found panes, and its
##      glass is drawn by the night shader (what is drawn: get_active_material, as the game's
##      look puts overrides on every model);
##   D2 the windows are not all lit alike: between three tenths and three quarters of the panes
##      lit, and the cottages (one model, eighty-odd times) light at least three different
##      numbers of panes, because which is lit is hashed from where each stands in the world;
##   D3 the cross has its four lamps (one in each of the four centre scenes): each of those
##      squares stands one lot lamp (city.lamp_spots), so J6 has not taken it off the paving.
## Made faults, each must FAIL its verdict:
##   --dusk-break=glass  every NightGlass undone (the glass as the model has it): D1
##   --dusk-break=same   every NightGlass lit again in its model's own frame: D2
##   --dusk-break=lamps  the four lamps moved back to 40 m out, where they were: D3
## Prints DUSK ok/FAIL lines and `DUSK: PASS` or `DUSK: FAIL (n)`.

const ROW := [Vector2i(71, 53), Vector2i(72, 53), Vector2i(70, 54), Vector2i(73, 54), Vector2i(73, 55), Vector2i(71, 56), Vector2i(72, 56)]
const CROSS := [Vector2i(71, 54), Vector2i(72, 54), Vector2i(71, 55), Vector2i(72, 55)]
const CROSS_AT := Vector2(7150.0, 5450.0)     # where the two streets meet
const FARM := Vector2i(70, 55)
const SCENES := {   # the block on each square, for counting the NightGlass its scene holds
	"base:stone_row": "res://mods/base/blocks/stone_row.tscn",
	"base:stanehollow_pub": "res://mods/base/blocks/stanehollow_pub.tscn",
	"base:stanehollow_chapel": "res://mods/base/blocks/stanehollow_chapel.tscn",
	"base:stanehollow_works": "res://mods/base/blocks/stanehollow_works.tscn",
	"base:stanehollow_shops": "res://mods/base/blocks/stanehollow_shops.tscn",
	"base:stone_farm": "res://mods/base/blocks/stone_farm.tscn",
}

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	var brk := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--dusk-break="):
			brk = arg.get_slice("=", 1)
	while not main.in_game:
		await get_tree().physics_frame
	var city = main.city
	var squares: Array = ROW + CROSS + [FARM]
	city.extra_anchors = squares.map(func(k): return city.origin(k))
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 90000 and not squares.all(func(k): return city.is_loaded(k) and city.is_live(k)):
		await get_tree().process_frame
	var built: Array = squares.filter(func(k): return city.is_loaded(k) and city.is_live(k))
	_say(built.size() == squares.size(), "the town's squares are built and alive: %d of %d (%.1f s)" % [built.size(), squares.size(), (Time.get_ticks_msec() - began) / 1000.0])
	for i in 10:
		await get_tree().process_frame

	# D1, D2: the glass.
	var wanted := 0
	var glasses: Array = []
	for k in squares:
		var id := str(city.cells[k]["block_id"]) if city.cells.has(k) else ""
		if SCENES.has(id):
			wanted += FileAccess.get_file_as_string(SCENES[id]).count('[node name="NightGlass"')
		var root: Node3D = city.cells[k].get("root") if city.cells.has(k) else null
		if root != null:
			glasses.append_array(root.find_children("NightGlass", "", true, false))
	if brk == "glass":
		for ng in glasses:
			ng.undo()
	elif brk == "same":
		for ng in glasses:
			ng.undo()
			ng.by_world = false
			ng.panes = 0
			ng.lit = 0
			ng._light()
	var drawn := 0
	var panes := 0
	var lit := 0
	var cottage_lit := {}
	var bare: Array = []
	for ng in glasses:
		var model: Node = ng.get_parent()
		var shaded := false
		for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			for i in (mi.mesh.get_surface_count() if mi.mesh else 0):
				var mat := mi.get_active_material(i) as ShaderMaterial
				if mat != null and mat.shader != null and mat.shader.code.contains("oc_night"):
					shaded = true
		if shaded and ng.panes > 0:
			drawn += 1
		elif bare.size() < 4:
			bare.append(str(model.name))
		panes += ng.panes
		lit += ng.lit
		if str(model.name).begins_with("Cottage"):
			cottage_lit[ng.lit] = int(cottage_lit.get(ng.lit, 0)) + 1
	_say(wanted > 0 and glasses.size() == wanted and drawn == wanted, "every stone building's glass is lit at night: %d NightGlass in the scenes, %d stood, %d drawn by the night shader with panes%s" % [wanted, glasses.size(), drawn, "" if bare.is_empty() else "; not: " + ", ".join(bare)])
	var share := float(lit) / maxf(1.0, float(panes))
	var cottages := 0
	for n in cottage_lit:
		cottages += int(cottage_lit[n])
	_say(share > 0.3 and share < 0.75 and cottage_lit.size() >= 3, "not all lit alike: %d of %d panes lit (%.0f%%); %d cottages light %d different numbers of panes %s" % [lit, panes, share * 100.0, cottages, cottage_lit.size(), str(cottage_lit)])

	# D3: the cross's lamps.
	var lamps: Array = []
	for k in CROSS:
		if brk == "lamps" and city.cells.has(k):
			for p in city.cell_at(k)["block"].get("lamps", []):
				p[0] = signf(float(p[0])) * 40.0
				p[1] = signf(float(p[1])) * 40.0
		# (item 217 gave each centre square a second lamp, out along its street: only the one by the cross is counted)
		var by_cross := 0
		if city.cells.has(k):
			var o: Vector3 = city.origin(k)
			for xf: Transform3D in city.lamp_spots(k)[1]:
				if Vector2(o.x + xf.origin.x, o.z + xf.origin.z).distance_to(CROSS_AT) < 20.0:
					by_cross += 1
		lamps.append(by_cross)
	_say(lamps == [1, 1, 1, 1], "the cross has its four lamps, one on each centre square within 20 m of the cross: %s" % str(lamps))
	_end()


func _end() -> void:
	main.city.extra_anchors = []
	print("DUSK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("DUSK %s: %s" % ["ok" if ok else "FAIL", what])
