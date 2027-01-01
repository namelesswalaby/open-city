extends SceneTree
## Development tool, headless: a painted face with holes cut in it (art/lib/oc_cutout.py: a fence's bars, a tree's leaves) keeps its holes in the game.
##     godot --headless --path . -s tools/cutout.gd [-- --cutout-break]
## Reads models that have a "painted_cutout" surface, gives them the game's look as a block scene's pieces get it, and holds them to:
##   1. the face wears a material that drops what its image leaves empty, and is drawn from both sides;
##   2. it is drawn with the solid things, not sorted with the glass, and still casts a shadow;
##   3. the model's solid painted surface is as it was;
##   4. kept by the kept city (core/baked.gd) and made again, it wears the very same material.
## --cutout-break draws the face solid, as before: must FAIL. Ends with CUTOUT: PASS or FAIL.

const MODELS := ["kit_iron_fence_5_painted", "tree_street_painted", "tree_street_painted_b"]

var fails: Array = []


func _initialize() -> void:
	await process_frame
	var Look = load("res://core/look.gd")
	var Baked = load("res://core/baked.gd")
	var mods = root.get_node_or_null("Mods")
	for name: String in MODELS:
		var n: Node3D = mods.model(mods.dir_of("base").path_join("models/%s.glb" % name)) if mods else null
		if n == null:
			fails.append("%s is not there" % name)
			continue
		root.add_child(n)
		Look.convert(n, {}, true)
		var cut := 0
		var solid := 0
		for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				var role := str(mi.mesh.surface_get_material(s).resource_name)
				var m: Material = mi.get_active_material(s)
				var code: String = m.shader.code if m is ShaderMaterial and m.shader else ""
				var holes := code.contains("ALPHA_SCISSOR_THRESHOLD") and code.contains("cull_disabled")
				if role != "painted_cutout":
					solid += 1
					if holes or code.contains("ALPHA"):
						fails.append("%s: its solid surface %s is cut too" % [name, role])
					continue
				cut += 1
				if not holes:
					fails.append("%s: the cut face is drawn solid" % name)
				if Look.is_clear(m) or mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
					fails.append("%s: the cut face is taken for glass" % name)
				mi.mesh.take_over_path("res://mods/base/models/%s.glb::cutout_test_%d" % [name, mi.mesh.get_instance_id()])
				var rec = Baked._record(null, mi)
				var again = Baked._make(null, rec) if not rec is String else null
				if not (again is MeshInstance3D) or again.get_active_material(s) != m:
					fails.append("%s: kept and made again, the cut face wears another material (%s)" % [name, rec if rec is String else "made"])
				if again is Node:
					again.free()
		if cut == 0:
			fails.append("%s has no cut face" % name)
		print("CUTOUT: %s: %d cut, %d solid" % [name, cut, solid])
		n.free()
	for f in fails:
		print("CUTOUT: not so: ", f)
	print("CUTOUT: %s" % ("PASS" if fails.is_empty() else "FAIL (%d)" % fails.size()))
	quit(0 if fails.is_empty() else 1)
