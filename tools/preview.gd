extends Node
## Development tool: saves what the game builds as ordinary scenes, to look at in the editor.
##     -- --host --preview                 every kind of block, and the whole map
##     -- --host --preview=hangars,apron   only these blocks (no whole map)
## (tools/preview.ps1 runs the first.)
##
## The city is not in any scene file: core/city.gd builds it from the data files in mods/
## when the game starts, so the editor's viewport is empty. This tool plays the game with
## nobody at the keyboard, visits one cell of each kind of block, and copies what stands
## there (the land, the buildings, the street things, the furniture, the parked cars) into
## a plain scene with no scripts:
##     res://preview/blocks/<name>.scn    one kind of block, as built at one cell of the map
##     res://preview/city.scn             the whole map, as the far view draws it (land,
##                                        buildings as boxes, trees as boxes) and the sea
## They are snapshots: nothing reads them, and editing one changes nothing in the game.
## Change the data file (the scene's root says which) and run this again.
##
## A block that is already a real scene (mods/<mod>/blocks/<name>.tscn, core/block_scene.gd)
## gets no snapshot: open the scene itself. A snapshot left over from when that block was a
## data file is deleted, so that nobody opens the wrong one.
##
## Prints one PREVIEW line per scene and ends with PREVIEW: PASS or FAIL.

const OUT := "res://preview"
const KINDS := ["MeshInstance3D", "MultiMeshInstance3D", "OmniLight3D", "SpotLight3D", "Label3D"]

var main: Node
var failed := 0


func run(m: Node, only: String) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:police", "base:traffic"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	var me: Node3D = main.local_player()
	me.set_physics_process(false)        # the player is only there to make the city build round it
	me.visible = false
	var city: Node = main.city
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + "/blocks"))
	if not ProjectSettings.has_setting("shader_globals/oc_snap"):
		print("PREVIEW warning: project.godot has no [shader_globals] for oc_snap, oc_lines and oc_night. The game adds them as it starts; the editor needs them written there or the previews will not draw.")

	# One cell for each kind of block: one that is not turned, if there is one.
	var pick: Dictionary = {}
	for k: Vector2i in city.cells:
		var id := str(city.cells[k]["block_id"])
		if not pick.has(id) or (int(city.cells[pick[id]]["turn"]) != 0 and int(city.cells[k]["turn"]) == 0):
			pick[id] = k
	var ids: Array = pick.keys()
	ids.sort()
	var wanted: Array = Array(only.split(",", false))
	var bytes := 0
	var made := 0
	var skipped := 0
	for id: String in ids:
		var short := id.get_slice(":", 1)
		if not wanted.is_empty() and not wanted.has(short) and not wanted.has(id):
			continue
		var k: Vector2i = pick[id]
		var cell: Dictionary = city.cells[k]
		if cell["block"].has("scene"):
			var old := "%s/blocks/%s.scn" % [OUT, short]
			var had := FileAccess.file_exists(old)
			if had:
				DirAccess.remove_absolute(ProjectSettings.globalize_path(old))
			skipped += 1
			print("PREVIEW skip: block %s is a real scene, open %s in the editor%s" % [id, cell["block"]["scene"], " (its old snapshot was deleted)" if had else ""])
			continue
		var centre: Vector3 = city.origin(k)
		me.position = centre + Vector3(0, 2, 0)
		city.refresh(true)
		var waited := 0.0
		while waited < 30.0 and (not city.is_live(k) or cell.has("waking")):
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		await get_tree().create_timer(1.5).timeout       # cars settle on their wheels, loose things on the floor
		if cell["root"] == null:
			_say(false, "block %s: cell %s was never built" % [id, k])
			continue
		var top := Node3D.new()
		top.name = short
		var source := "mods/%s/blocks/%s.json" % [id.get_slice(":", 0), short]
		top.editor_description = "A snapshot of the block %s, as the game built it at cell (%d, %d) of the map%s.\nNothing reads this scene. To change the block, edit %s (CONTRIBUTING.md says which blocks are written by a script in tools/ instead) and run tools/preview.ps1 again." % [
			id, k.x, k.y, "" if int(cell["turn"]) == 0 else ", turned back from the %d quarter turns it stands at there" % int(cell["turn"]), source]
		# A cell that stands turned is turned back, so the scene is the block as its file has it.
		var to_local := Transform3D(Basis(Vector3.UP, int(cell["turn"]) * PI * 0.5), Vector3.ZERO) * Transform3D(Basis(), -centre)
		var pieces := _mirror(cell["root"], top, to_local, true)
		var things := Node3D.new()
		things.name = "Things"
		top.add_child(things)
		var half: float = city.cell_size * 0.5
		var count := 0
		for e in main.entities.get_children():
			if e is Node3D and absf(e.global_position.x - centre.x) <= half and absf(e.global_position.z - centre.z) <= half:
				var holder := Node3D.new()
				holder.name = str(e.name)
				holder.transform = to_local * e.global_transform
				things.add_child(holder)
				pieces += _mirror(e, holder, e.global_transform.affine_inverse(), false)
				count += 1
		var size := _save(top, "%s/blocks/%s.scn" % [OUT, short])
		bytes += size
		made += 1
		_say(pieces > 0 and size > 0, "block %s from cell (%d, %d): %d pieces, %d things, %d KB" % [id, k.x, k.y, pieces, count, size / 1024])
		top.free()

	if wanted.is_empty():
		# The whole map: the far view shows every cell once nothing real is built, so the
		# player is taken far out to sea first.
		me.position = Vector3(-1.0e5, 50.0, -1.0e5)
		city.refresh()
		var waited := 0.0
		while waited < 20.0 and city.loaded_count() > 0:
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		await get_tree().create_timer(0.5).timeout
		var whole := Node3D.new()
		whole.name = "city"
		whole.editor_description = "A snapshot of the whole map (%s), as the game draws it from far away: the land, every building as a plain box, trees as boxes, and the sea. %d cells of %d m.\nNothing reads this scene. The map is mods/base/maps/city.json (written by tools/make_map.py); each kind of block is in preview/blocks/. Run tools/preview.ps1 to make these again." % [
			str(city.map.get("name", "?")), city.cells.size(), int(city.cell_size)]
		var pieces := _mirror(city, whole, Transform3D.IDENTITY, true)
		var size := _save(whole, OUT + "/city.scn")
		bytes += size
		_say(pieces > 0 and size > 0 and city.loaded_count() == 0, "the whole map: %d pieces, %d KB" % [pieces, size / 1024])
		whole.free()
	print("PREVIEW: %s, %d blocks, %d more that are real scenes and need none, %.1f MB in %s" % ["PASS" if failed == 0 and made + skipped > 0 else "FAIL (%d)" % failed, made, skipped, bytes / 1048576.0, OUT])
	main.quit_quietly()


## Copies everything under `src` that can be seen into `into`: each mesh, batch of meshes
## and lamp, where it stands, with no scripts and no children. Grouped (if asked) under
## plain nodes named after what they belonged to (a building, the street, the ground).
func _mirror(src: Node, into: Node3D, to_local: Transform3D, grouped: bool) -> int:
	var count := 0
	var groups: Dictionary = {}
	var found: Array = [src]
	for kind: String in KINDS:
		found += src.find_children("*", kind, true, false)
	for n in found:
		if not (n is VisualInstance3D) or not n.is_visible_in_tree() or not KINDS.has(n.get_class()):
			continue
		if n is MeshInstance3D and n.mesh == null:
			continue
		var copy: Node3D = n.duplicate(0)
		for child in copy.get_children():
			copy.remove_child(child)
			child.free()
		copy.set_script(null)
		copy.transform = to_local * n.global_transform
		var parent: Node3D = into
		var path := str(src.get_path_to(n))
		if grouped and path.contains("/"):
			var first := path.get_slice("/", 0)
			if not groups.has(first):
				var g := Node3D.new()
				g.name = first
				into.add_child(g)
				groups[first] = g
			parent = groups[first]
		parent.add_child(copy, true)
		count += 1
	return count


func _save(top: Node3D, path: String) -> int:
	_own(top, top)
	var scene := PackedScene.new()
	if scene.pack(top) != OK or ResourceSaver.save(scene, path, ResourceSaver.FLAG_COMPRESS) != OK:
		return 0
	var f := FileAccess.open(path, FileAccess.READ)
	return int(f.get_length()) if f else 0


func _own(n: Node, top: Node) -> void:
	for child in n.get_children():
		child.owner = top
		_own(child, top)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("PREVIEW ", "ok" if ok else "FAIL", ": ", what)
