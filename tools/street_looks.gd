extends Node
## Development tool, windowed: every street look of the districts (DEVLOG, Windows 57, Part 5;
## Windows 69) laid in turn on one stretch of avenue, and a picture of each.
##     godot --path <project> -- --host --map=base:region --streetlooks --port=24611 [--streetlooks-only=street_setts,...]
## The avenue's own look is swapped for each named look (ways.look_of's table) and its square's
## ways drawn again (ways.build), so the road, kerb, verge, pavement and rails are the look's;
## the avenue keeps its own lanes. Pictures go to .test/street_looks/<look>.png, with the HUD
## hidden: the game alone. Prints one LOOK line per look (the patterned triangles drawn) and ends
## with STREETLOOKS: PASS, or FAIL when a look with a pattern drew no patterned triangles (or one
## without drew some), or a look with a verge or rails drew no triangle of its colour.

const LOOKS := ["street", "street_plat", "street_setts", "main_street_setts", "street_narrow", "street_verge",
	"street_plain", "street_estate", "street_wide", "market_street", "main_street_plat", "street_chips", "main_street_chips"]
const MADE := ["Ways", "WaysPatterned", "WayThings", "WayLamps", "WayDecks", "WayWalls"]

var main: Node


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null or main.city == null or main.city.ways == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var ways: RefCounted = city.ways
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--streetlooks-only="):
			only = a.get_slice("=", 1).split(",")
	# A square near the middle with an avenue on the land in it, built.
	var player: Node3D = main.local_player()
	var best := Vector2i.ZERO
	var best_d := INF
	var best_piece: Dictionary = {}
	for k: Vector2i in ways.in_cell:
		for p: Dictionary in ways.strips(k):
			if str(p["kind"]) != "avenue" or p["deck"] or p["cut"] or int(p["median"]) > 0:
				continue
			var line: PackedVector3Array = p["line"]
			if line[0].distance_to(line[1]) < 60.0:
				continue
			var d := Vector2(k.x, k.y).length()
			if d < best_d:
				best_d = d
				best = k
				best_piece = p
	if best_piece.is_empty():
		print("STREETLOOKS: FAIL (no avenue on the land without a median)")
		get_tree().quit(1)
		return
	var line: PackedVector3Array = best_piece["line"]
	var mid := line[0].lerp(line[1], 0.5)
	var dir := (line[1] - line[0]).normalized()
	var side: Vector3 = best_piece["across"][0]
	player.global_position = mid + side * 30.0 + Vector3.UP * 2.0
	if player is CharacterBody3D or player is RigidBody3D:
		player.set_physics_process(false)
	var waited := 0
	while not (city.cells.has(best) and city.cells[best].get("root") != null and city.cells[best].get("building") == null) and waited < 1800:
		waited += 1
		await get_tree().physics_frame
	if not city.cells.has(best) or city.cells[best].get("root") == null:
		print("STREETLOOKS: FAIL (square %s not built)" % best)
		get_tree().quit(1)
		return
	var root: Node3D = city.cells[best]["root"]
	if main.hud != null:
		main.hud.visible = false
	var cam := Camera3D.new()
	city.add_child(cam)
	var eye := mid + side * 9.5 - dir * 12.0
	eye.y = city.height(eye.x, eye.z) + 1.7
	cam.global_position = eye
	cam.look_at(mid + dir * 14.0 + Vector3.UP * 0.2 - side * 1.0, Vector3.UP)
	cam.fov = 60.0
	cam.current = true
	var dir_out := ProjectSettings.globalize_path("res://.test/street_looks")
	DirAccess.make_dir_recursive_absolute(dir_out)
	ways.look_of("avenue")
	var table: Dictionary = ways._looks
	var avenue: Dictionary = table["avenue"]
	var failed := 0
	for name: String in LOOKS:
		if not only.is_empty() and not only.has(name):
			continue
		if not table.has(name):
			print("LOOK %s: not installed" % name)
			failed += 1
			continue
		var look: Dictionary = table[name]
		table["avenue"] = look
		for c in root.get_children():
			if MADE.has(str(c.name)):
				root.remove_child(c)
				c.free()
		ways.build(best, root)
		table["avenue"] = avenue
		var tris := 0
		var ptris := 0
		var w := root.get_node_or_null("Ways") as MeshInstance3D
		if w != null:
			tris = w.mesh.get_faces().size() / 3
		var pw := root.get_node_or_null("WaysPatterned") as MeshInstance3D
		if pw != null:
			ptris = pw.mesh.get_faces().size() / 3
		var patterned: bool = (look.get("surface", {}) as Dictionary).has("pattern") or (look.get("kerb", {}) as Dictionary).has("pavement_pattern") or str((look.get("kerb", {}) as Dictionary).get("profile", "")) == "rough"
		var verdict := "ok"
		var found := ""
		for what in ["verge", "rails"]:
			if look.get(what) is Dictionary:
				var n := _of_colour(w, Color.from_string(str(look[what].get("color", "")), Color.BLACK))
				found += " %s %d triangles" % [what, n]
				if n == 0:
					verdict = "FAIL: a %s, and no triangle of its colour" % what
		if patterned and ptris == 0:
			verdict = "FAIL: a pattern, and no patterned triangles"
		elif not patterned and ptris > 0:
			verdict = "FAIL: no pattern, and patterned triangles"
		if verdict != "ok":
			failed += 1
		for n in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(dir_out.path_join(name + ".png"))
		print("LOOK %s: %d plain triangles, %d patterned;%s; %s" % [name, tris, ptris, found, verdict])
	print("STREETLOOKS: %s (square %s, %d failed)" % ["PASS" if failed == 0 else "FAIL", best, failed])
	get_tree().quit(0 if failed == 0 else 1)


## Triangles of the plain ways' mesh drawn in this colour (within rounding).
static func _of_colour(mi: MeshInstance3D, col: Color) -> int:
	if mi == null:
		return 0
	var cols: PackedColorArray = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
	var n := 0
	for i in range(0, cols.size(), 3):
		var c := cols[i]
		if absf(c.r - col.r) < 0.004 and absf(c.g - col.g) < 0.004 and absf(c.b - col.b) < 0.004:
			n += 1
	return n
