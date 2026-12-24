extends Node
## Check: a player who drops onto a roof stands on what is drawn there. The player's own body is let go 0.6 m over each
## place tools/roof_stand.json names, on a building where the city puts it, and falls by the game's own rules; where its feet
## come to rest is held against the height the model draws there. tools/check_roof_solids.py asks the same of the model's file
## over the whole roof; this asks the game.
##     godot --headless --path . tools/roof_stand.tscn -- --solo --map=base:region      (--model=<part of a name> for some of them)
## A row with "near" is held closer than NEAR: where a solid missing under paint would be within it.
## A row with "look": true is measured and said, and fails nothing: a fault that is known and not mended.
## Ends with ROOF_STAND: PASS or FAIL. To see it fail: --break=gone (the first building's solid is taken away).

const NEAR := 0.06                       # m the feet may be off the drawn height

var failed := 0


func _ready() -> void:
	run.call_deferred()


func _say(ok: bool, what: String) -> void:
	print("ROOF_STAND %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


## Which model a square's block puts at a named place. (Asked of the block's own file: a building read back from a square's kept
## file, core/baked.gd, no longer says which scene it came from.)
func _model_of(square: String, node: String) -> String:
	var block: SceneState = (load("res://mods/base/blocks/%s.tscn" % square) as PackedScene).get_state()
	for i in block.get_node_count():
		if block.get_node_name(i) == node and block.get_node_instance(i) != null:
			return block.get_node_instance(i).resource_path.get_file().get_basename()
	return ""


func run() -> void:
	var main = get_parent()
	var want := ""
	var broke := OS.get_cmdline_user_args().has("--break=gone")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--model="):
			want = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for r in ["base:police", "base:pedestrians", "base:traffic"]:
		Rules.set_value(r, 0)
	var me: CharacterBody3D = main.local_player()
	var city: Node = main.city
	var at := {}
	for c: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))["cells"]:
		at[str(c.get("block", "")).trim_prefix("base:")] = Vector2i(int(c["at"][0]), int(c["at"][1]))
	var stood := 0
	for row: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("res://tools/roof_stand.json")):
		if want != "" and not str(row["model"]).contains(want):
			continue
		if not at.has(row["square"]):
			_say(false, "%s: %s is not on the map" % [row["model"], row["square"]])
			continue
		var k: Vector2i = at[row["square"]]
		var over: Vector3 = main.ground(Vector3(k.x * 100.0, 0, k.y * 100.0)) + Vector3.UP * 40.0
		var t := 0.0
		var b: Node3D = null
		me.set_physics_process(false)          # (held up till the building itself is there: a square counts as loaded before its houses all stand)
		while t < 90.0 and (b == null or t < 2.0):
			me.global_position = over
			await get_tree().create_timer(0.5).timeout
			t += 0.5
			var root: Node = city.cells.get(k, {}).get("root")
			b = root.find_child(row["node"], true, false) if root != null else null
		await get_tree().create_timer(1.0).timeout
		if b != null and b.scene_file_path == "":
			print("ROOF_STAND note: %s was read back from its square's kept file" % row["node"])
		if b == null or _model_of(row["square"], row["node"]) != row["model"]:
			_say(false, "%s: %s is not in %s, or is another model, after %d s" % [row["model"], row["node"], row["square"], t])
			continue
		if broke:
			broke = false
			for s: Node in b.find_children("*", "CollisionShape3D", true, false):
				s.set("disabled", true)
			await get_tree().physics_frame
		for place: String in row["places"]:
			var p: Array = row["places"][place]
			var drawn: Vector3 = b.global_transform * Vector3(p[0], p[1], p[2])
			me.global_position = drawn + Vector3.UP * 0.6
			me.velocity = Vector3.ZERO
			me.set_physics_process(true)
			var still := 0
			var n := 0
			while n < 300 and still < 20:           # (5 s at most; still for a third of a second)
				await get_tree().physics_frame
				n += 1
				still = still + 1 if me.is_on_floor() and me.velocity.length() < 0.1 else 0
			var off: float = me.global_position.y - drawn.y
			var aside := Vector2(me.global_position.x - drawn.x, me.global_position.z - drawn.z).length()
			me.set_physics_process(false)
			stood += 1
			var said := "%s, %s: feet %.2f m %s what is drawn%s%s" % [row["model"], place, absf(off), "under" if off < 0 else "over",
				", %.2f m aside" % aside if aside > 0.1 else "", "" if still >= 20 else ", and still moving after 5 s"]
			if row.get("look", false):
				print("ROOF_STAND look: %s" % said)
			else:
				_say(absf(off) <= minf(NEAR, float(row.get("near", NEAR))) and still >= 20, said)
	if stood == 0:
		_say(false, "nothing was stood on")
	print("ROOF_STAND: %s" % ("PASS (%d places)" % stood if failed == 0 else "FAIL (%d of %d places)" % [failed, stood]))
	var quiet := 0
	var waited := 0
	while quiet < 10 and waited < 3600:
		await get_tree().process_frame
		waited += 1
		quiet = quiet + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() + city._to_free.size() == 0 else 0
	main.quit_quietly(0 if failed == 0 else 1)
