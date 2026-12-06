extends Node
## Check: does the host have room for every solid thing when players are far apart?
##     -- --host --map=base:region --bodies          (needs no window; a minute or two)
##     -- --host --map=base:region --bodies --five   (five players apart: FIVE below; or OC_ANCHORS=five)
## The physics engine (Jolt) holds at most `physics/jolt_physics_3d/limits/max_bodies`
## bodies (10,240 as shipped). Past that it prints "Failed to create underlying Jolt Physics
## body" and whatever is built next is drawn but holds nothing up: the ground, a building
## front, so people, cars and players fall through (iteration 103 on, "falling through the
## ground"). This pretends two more players stand far apart on the map's north side
## (OC_ANCHORS="x,z;x,z" in the environment changes where), waits until every block round
## the three is built, and fails if:
##   - the engine refused any body (its error is caught as it is printed);
##   - a built block has no collision body at all;
##   - the bodies in the tree come within a fifth of the limit (the room that is left is
##     for traffic, people, wrecks and gore, which come and go);
##   - the built blocks average more than MOST_A_BLOCK bodies each (Iteration 182: they had
##     grown from 19.8 to 30.4 in a day, a body for every piece of hedge and washing line,
##     before those were folded into one body a block; map_builder.gd _fold). Over it,
##     "BODIES kinds" names what the bodies are, so the growth is pinned the day it lands.

const NORTH := "-500,-2241;900,-1900"
const FIVE := "-500,-2241;900,-1900;-2000,-600;1500,600"      # (OC_ANCHORS=five: five players apart)
const MOST_A_BLOCK := 8.0      # (5.0 a block on the region map after the fold, three or five players apart)

var main: Node
var refused := 0
var refused_names: Array = []


class Catch extends Logger:
	var owner_tool: Node

	func _log_error(_function: String, _file: String, _line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _script_backtrace: Array) -> void:
		var text := code + " " + rationale
		if text.contains("Failed to create underlying Jolt Physics body"):
			owner_tool.call_deferred("_refused", text)

	func _log_message(_message: String, _error: bool) -> void:
		pass


func _refused(text: String) -> void:
	refused += 1
	if refused_names.size() < 5:
		refused_names.append(text.substr(0, 160))


func run(m: Node) -> void:
	main = m
	var catch := Catch.new()
	catch.owner_tool = self
	OS.add_logger(catch)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var limit: int = int(ProjectSettings.get_setting("physics/jolt_physics_3d/limits/max_bodies", 10240))
	var at := OS.get_environment("OC_ANCHORS")
	if at == "":
		at = NORTH
	if at == "five" or OS.get_cmdline_user_args().has("--five"):
		at = FIVE
	for pair in at.split(";"):
		city.extra_anchors.append(Vector3(float(pair.get_slice(",", 0)), 0, float(pair.get_slice(",", 1))))
	print("BODIES limit %d; the host at %s and %d more players at %s; static memory %.1f MB" % [limit, main.local_player().global_position.round(), city.extra_anchors.size(), at, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0])
	var began := Time.get_ticks_msec()
	var quiet := 0
	while Time.get_ticks_msec() - began < 150000:
		await get_tree().create_timer(2.0).timeout
		print("BODIES %d s: %d blocks built, %d waiting, %d collision bodies, %d refused" % [(Time.get_ticks_msec() - began) / 1000, city.loaded_count(), city._to_build.size(), _count(main), refused])
		quiet = quiet + 1 if city._to_build.is_empty() else 0
		if quiet >= 3:
			break
	await get_tree().create_timer(1.0).timeout
	var bodies := _count(main)
	var bare: Array = []
	var built := 0
	for k in city._up:
		var cell: Dictionary = city.cell_at(k)
		if cell["root"] == null:
			continue
		built += 1
		if _count(cell["root"]) == 0:
			bare.append("%s %s" % [k, cell.get("block_id", "?")])
	print("BODIES done after %.0f s: %d blocks built (%d still waiting), %d with no body %s; %d collision bodies against a limit of %d (%.0f%%); %d refused by the engine %s; static memory %.1f MB" % [
		(Time.get_ticks_msec() - began) / 1000.0, built, city._to_build.size(), bare.size(), bare.slice(0, 5), bodies, limit, 100.0 * bodies / limit, refused, refused_names, Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0])
	# What the blocks' bodies are: grouped by the body's class and its name without digits,
	# so a growth can be pinned on the thing that grew.
	var kinds := {}
	var in_blocks := 0
	for k in city._up:
		var cell2: Dictionary = city.cell_at(k)
		if cell2["root"] == null:
			continue
		for b in cell2["root"].find_children("*", "CollisionObject3D", true, false):
			in_blocks += 1
			var key := "%s %s" % [b.get_class(), _kind(b)]
			kinds[key] = kinds.get(key, 0) + 1
	var keys := kinds.keys()
	keys.sort_custom(func(a, b): return kinds[a] > kinds[b])
	var top: Array = []
	for key in keys.slice(0, 14):
		top.append("%s=%d" % [key, kinds[key]])
	var per_block: float = float(in_blocks) / max(built, 1)
	print("BODIES kinds: %d in blocks, %.1f a block; %s" % [in_blocks, per_block, ", ".join(top)])
	var fails: Array = []
	if refused > 0:
		fails.append("the engine refused %d bodies" % refused)
	if not bare.is_empty():
		fails.append("%d built blocks have no body" % bare.size())
	if bodies > limit * 0.8:
		fails.append("%d bodies is within a fifth of the limit %d" % [bodies, limit])
	if per_block > MOST_A_BLOCK:
		fails.append("a built block has %.1f bodies on average, over the %.1f allowed (BODIES kinds says which grew)" % [per_block, MOST_A_BLOCK])
	if not city._to_build.is_empty():
		fails.append("%d blocks never built" % city._to_build.size())
	print("BODIES: %s%s" % ["PASS" if fails.is_empty() else "FAIL", "" if fails.is_empty() else " (" + "; ".join(fails) + ")"])
	OS.remove_logger(catch)
	main.quit_quietly()


func _kind(b: Node) -> String:
	var n := String(b.name)
	var out := ""
	for c in n:
		if not (c >= "0" and c <= "9") and c != "@":
			out += c
	if out.begins_with("StaticBody") or out == "":
		out = "(" + String(b.get_parent().name).rstrip("0123456789@") + ")"
	return out


func _count(n: Node) -> int:
	return n.find_children("*", "CollisionObject3D", true, false).size()
