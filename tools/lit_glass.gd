extends SceneTree
## Development tool, headless: the glass of Oxgate's mall, the hospital's emergency department and the Motors on Main
## showroom is lit at night, some panes and not others (core/blocks/night_glass.gd), as the frame houses' windows are.
##     godot --headless --path . -s tools/lit_glass.gd [-- --lit-break]
## Stands each block scene up (the tscn the city builds from), lets its NightGlass node run, and holds each building to:
##   L1 it has a NightGlass node naming its own glass, found in the model (panes counted, at least 3);
##   L2 at least one pane is lit (a few panes at a high share may all be: the hospital's and the showroom's are open all night);
##   L3 what is drawn: a surface of the building wears the night shader (it reads the global oc_night), and the vertex
##      colour of at least one of its corners says "lit" (r = 1), so that the emission is more than zero at night;
##   L4 by day nothing glows: the shader's emission is multiplied by oc_night, which is 0 by day (read from the code).
## --lit-break takes the NightGlass node off every building before it runs, as the blocks were until this item: must FAIL L1 and L3.
## Ends with LIT_GLASS: PASS or FAIL.

const PLACES := [
	["res://mods/base/blocks/oxgate_mall_b2.tscn", "Buildings/Mall", "Oxgate Mall"],
	["res://mods/base/blocks/oxgate_hospital_c1.tscn", "Buildings/Emergency", "the emergency department"],
	["res://mods/base/blocks/oxgate_strip_3w.tscn", "Buildings/CarDealer", "the Motors on Main showroom"],
]

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var broke := "--lit-break" in OS.get_cmdline_user_args()
	for p in PLACES:
		var scene := load(p[0]) as PackedScene
		if scene == null:
			_fail("%s: the block scene does not load" % p[2])
			continue
		var block: Node = scene.instantiate()
		var bld := block.get_node_or_null(p[1])
		if bld == null:
			_fail("%s: no building at %s" % [p[2], p[1]])
			block.free()
			continue
		if broke and bld.get_node_or_null("NightGlass") != null:
			bld.get_node("NightGlass").free()
		root.add_child(block)
		for i in 3:
			await process_frame
		var ng = bld.get_node_or_null("NightGlass")
		if ng == null:
			_fail("L1 %s: no NightGlass in %s: its windows stay dark at night" % [p[2], p[1]])
			block.queue_free()
			continue
		var drawn := 0
		var corners := 0
		var code_ok := true
		for mi: MeshInstance3D in bld.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for s in mi.mesh.get_surface_count():
				var m := mi.get_active_material(s) as ShaderMaterial
				if m == null or m.shader == null or not m.shader.code.contains("COLOR.r"):
					continue
				drawn += 1
				code_ok = code_ok and m.shader.code.contains("oc_night") and m.shader.code.contains("EMISSION = lamp * power * oc_night")
				var cols = mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR]
				for c: Color in (cols if cols != null else PackedColorArray()):
					corners += 1 if c.r > 0.5 else 0
		var share := float(ng.lit) / maxf(1.0, float(ng.panes))
		print("LIT_GLASS: %s: %d panes, %d lit (%.0f%%), %d surfaces drawn by the night shader, %d lit corners" % [p[2], ng.panes, ng.lit, share * 100.0, drawn, corners])
		if ng.panes < 3:
			_fail("L1 %s: only %d panes of glass found" % [p[2], ng.panes])
		if ng.lit < 1:
			_fail("L2 %s: %d of %d panes lit (at least one should be)" % [p[2], ng.lit, ng.panes])
		if drawn < 1 or corners < 1:
			_fail("L3 %s: %d surfaces on the night shader with %d lit corners" % [p[2], drawn, corners])
		if not code_ok:
			_fail("L4 %s: the night shader's emission is not tied to oc_night" % p[2])
		block.queue_free()
		await process_frame
	print("LIT_GLASS: %s%s" % ["FAIL: " + "; ".join(fails) if not fails.is_empty() else "PASS", " (broken on purpose)" if broke else ""])
	quit(1 if not fails.is_empty() else 0)


func _fail(what: String) -> void:
	fails.append(what)
	print("LIT_GLASS FAIL: " + what)
