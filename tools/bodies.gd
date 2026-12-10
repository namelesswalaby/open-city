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
## Then, with the blocks built (the Mac's item 56), what comes and goes on top:
##   - a full street of traffic: the traffic and pedestrians rules at their most (they are
##     totals for the whole game, not for each player, so three players do not triple them);
##   - a pile of wrecks: twenty road vehicles dropped in a heap on a floor of the test's own
##     above the host, their panels knocked off and half of them set burning, so they burst;
##   - a minute of gore beside them: a grenade every two seconds, thirty people, one blown
##     apart and the next torn (limbs off), in turn: limbs, chunks, paste and limp bodies;
## all at once, sampled every half second. It fails if the most bodies seen at any moment
## pass a fifth of the limit (LOAD_SHARE; `--bodies-share=0.02` shows it failing), and
## "BODIES load" says what each source added at that moment and at its own most.
## `--bodies-blocks` skips the load and counts only the blocks, as before.

const NORTH := "-500,-2241;900,-1900"
const FIVE := "-500,-2241;900,-1900;-2000,-600;1500,600"      # (OC_ANCHORS=five: five players apart)
const MOST_A_BLOCK := 8.0      # (5.0 a block on the region map after the fold, three or five players apart)
const LOAD_SHARE := 0.2        # the most bodies at once, blocks and everything on top, as a share of the limit
const WRECKS := 20
const WRECK_KINDS := ["base:sedan", "base:pickup", "base:van", "base:police_car", "base:ambulance", "base:police_van", "base:motorcycle"]
const WAIT_MS := 360000        # the longest wait for the blocks round the players to be built (item 416: was 150 s, short on a busy sweep)
const STALL_MS := 30000        # blocks waiting and none built for this long is "never built": the queue is stuck, not slow
const GORE_SECONDS := 60.0
const GORE_EVERY := 2.0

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
	# Item 416: this check counts bodies with every block in reach built; how fast they are built
	# is tools/ahead.gd's to judge. So it waits while the building goes on (a busy sweep built
	# 442 of 672 in 150 s, the machine alone 674 in 124 s), and calls blocks "never built" only
	# when the queue stalls (STALL_MS with none built) or the wait reaches WAIT_MS.
	var quiet := 0
	var last_built := -1
	var last_gain := began
	var stalled := false
	var wait_ms := WAIT_MS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bodies-wait="):   # a shorter wait, to show "never built" fails (sweep.json's break)
			wait_ms = int(float(a.get_slice("=", 1)) * 1000.0)
	while Time.get_ticks_msec() - began < wait_ms:
		await get_tree().create_timer(2.0).timeout
		var now_built: int = city.loaded_count()
		print("BODIES %d s: %d blocks built, %d waiting, %d collision bodies, %d refused" % [(Time.get_ticks_msec() - began) / 1000, now_built, city._to_build.size(), _count(main), refused])
		if now_built != last_built:
			last_built = now_built
			last_gain = Time.get_ticks_msec()
		quiet = quiet + 1 if city._to_build.is_empty() else 0
		if quiet >= 3:
			break
		if Time.get_ticks_msec() - last_gain > STALL_MS:
			stalled = true
			break
	if not city._to_build.is_empty():
		print("BODIES building %s after %d s: %d blocks still waiting, %d built" % ["stalled (none built in %d s)" % (STALL_MS / 1000) if stalled else "cut off at the wait's end", (Time.get_ticks_msec() - began) / 1000, city._to_build.size(), city.loaded_count()])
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
	if not OS.get_cmdline_user_args().has("--bodies-blocks"):
		var share := LOAD_SHARE
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--bodies-share="):
				share = float(a.get_slice("=", 1))
		var load: Dictionary = await _load(in_blocks, built)
		if int(load["refused"]) > 0:
			fails.append("the engine refused %d bodies under the load" % load["refused"])
		if int(load["peak"]) > limit * share:
			fails.append("%d bodies at once under traffic, wrecks and gore is past %.0f%% of the limit (%d); the worst source is %s" % [load["peak"], share * 100.0, int(limit * share), load["worst"]])
		print("BODIES load: the most at once %d against a limit of %d (%.1f%%; the verdict fails past %d, %.0f%%)" % [load["peak"], limit, 100.0 * int(load["peak"]) / limit, int(limit * share), share * 100.0])
	print("BODIES: %s%s" % ["PASS" if fails.is_empty() else "FAIL", "" if fails.is_empty() else " (" + "; ".join(fails) + ")"])
	OS.remove_logger(catch)
	main.quit_quietly()


## Traffic, wrecks and gore on top of the built blocks, all at once. Returns the most bodies
## seen at one moment, and prints what each source added.
func _load(in_blocks: int, built: int) -> Dictionary:
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	var host: Node3D = main.local_player()
	var before := _count(main)
	# --- a full street of traffic ---
	Rules.set_value("base:traffic", 40)
	Rules.set_value("base:pedestrians", 150)
	var t0 := Time.get_ticks_msec()
	var last := -1
	var still := 0
	while Time.get_ticks_msec() - t0 < 40000 and ambient != null:
		await get_tree().create_timer(2.0).timeout
		var n: int = ambient.cars.size() + ambient.walkers.size()
		still = still + 1 if n == last else 0
		last = n
		if still >= 3:
			break
	print("BODIES traffic: %d cars and %d people about after %.0f s (the rules at 40 and 150), %d bodies in them; %d in the tree, %d before" % [
		ambient.cars.size() if ambient else 0, ambient.walkers.size() if ambient else 0, (Time.get_ticks_msec() - t0) / 1000.0, _traffic(ambient), _count(main), before])
	# --- a floor of the test's own, high above the host: the wrecks at one end, the gore at the other ---
	var spot: Vector3 = host.global_position + Vector3(0, 80, 0)
	var floor_body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(140, 1, 60)
	shape.shape = box
	floor_body.add_child(shape)
	main.add_child(floor_body)
	floor_body.global_position = spot + Vector3.DOWN * 0.5
	await get_tree().physics_frame
	var wrecks: Array = []
	for i in WRECKS:
		var at := spot + Vector3(-60 + (i % 5) * 5.0, 1.0 + (i / 5) * 2.2, -8 + (i % 3) * 4.0)
		var rot := Basis(Vector3.UP, randf() * TAU).rotated(Vector3.FORWARD, randf_range(-0.6, 0.6))
		var car: Node = main.spawn_entity({"id": WRECK_KINDS[i % WRECK_KINDS.size()], "xform": Transform3D(rot, at), "transient": true})
		if car != null:
			wrecks.append(car)
	await get_tree().create_timer(1.5).timeout
	var knocked := 0
	for i in wrecks.size():
		var car: Node = wrecks[i]
		if not is_instance_valid(car) or car.figure == null:
			continue
		var specs: Dictionary = car.figure.def.get("parts", {})
		for part_name in specs.keys():
			var stands := float(specs[part_name].get("health", 0.0))
			if stands > 0.0 and car.figure.parts.has(part_name) and randf() < 0.6:
				car.hurt(stands * 1.2, 0, {"part": part_name})
				knocked += 1
		if i % 2 == 0:
			car.hurt(car.full_health * 2.0, 0, {})      # out of health: it burns, and bursts (core/vehicle.gd _burst)
	print("BODIES wrecks: %d vehicles dropped in a heap, %d parts knocked off, %d burning" % [wrecks.size(), knocked, wrecks.filter(func(c): return is_instance_valid(c) and c.fire == 1).size()])
	# --- a minute of gore, sampled with everything else every half second ---
	var folk: Array = []
	var peak := 0
	var at_peak := {}
	var most := {"traffic": 0, "wrecks": 0, "gore": 0}
	var next_bang := 0.0
	var made := 0
	var t1 := Time.get_ticks_msec()
	while true:
		var t := (Time.get_ticks_msec() - t1) / 1000.0
		if t >= GORE_SECONDS + 5.0:
			break
		if t >= next_bang and t < GORE_SECONDS:
			next_bang += GORE_EVERY
			var where := spot + Vector3(15 + (made % 8) * 5.0, 0.9, -15 + (made / 8) * 8.0)
			var someone: Node = main._server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), where), "path": [where], "transient": true})
			if someone != null:
				folk.append(someone)
				await get_tree().create_timer(0.3).timeout
				# one blown apart (within the grenade's pulps_within), the next torn (limbs off)
				var feet: Vector3 = (someone as Node3D).global_position + Vector3(0, -0.8, 0)
				main.combat.explode(feet + (Vector3(0.3, 0.1, 0) if made % 2 == 0 else Vector3(2.6, 0.3, 0)), {}, 0, "base:grenade_launcher")
			made += 1
		await get_tree().create_timer(0.5).timeout
		var s := _sources(ambient, wrecks, folk)
		var total := _count(main)
		for k in most:
			most[k] = maxi(most[k], s[k])
		if total > peak:
			peak = total
			at_peak = s
			at_peak["at"] = t
	var worst := "traffic"
	for k in most:
		if most[k] > most[worst]:
			worst = k
	var cut_off := 0
	var blown := 0
	for f in folk:
		if is_instance_valid(f):
			cut_off += Array(str(f.lost).split(",", false)).size()
			blown += 1 if f.figure != null and f.figure.pulped else 0
	print("BODIES gore: %d people under %d grenades in %.0f s; of those still about %d blown apart, %d parts off; the most gore bodies at once %d" % [folk.size(), made, GORE_SECONDS, blown, cut_off, most["gore"]])
	var per_block: float = float(in_blocks) / maxf(built, 1)
	var other: int = peak - in_blocks - int(at_peak.get("traffic", 0)) - int(at_peak.get("wrecks", 0)) - int(at_peak.get("gore", 0))
	print("BODIES load at its most (%.1f s in): %d in all = %d in blocks + traffic %d + wrecks %d + gore %d + %d else (players, roads and land, the floor, props); each at its own most: traffic %d, wrecks %d, gore %d; the worst is %s, %.0f blocks' worth (%.1f a block over %d blocks)" % [
		float(at_peak.get("at", 0.0)), peak, in_blocks, int(at_peak.get("traffic", 0)), int(at_peak.get("wrecks", 0)), int(at_peak.get("gore", 0)), other,
		most["traffic"], most["wrecks"], most["gore"], worst, most[worst] / maxf(per_block, 0.1), per_block, built])
	return {"peak": peak, "worst": "%s (%d at its most)" % [worst, most[worst]], "refused": refused}


func _traffic(ambient: Node) -> int:
	if ambient == null:
		return 0
	var n := 0
	for c in ambient.cars:
		n += _own(c.get("node"))
	for w in ambient.walkers:
		n += _own(w.get("node"))
	for f in ambient.on_foot:
		n += _own(f)
	return n


## What each source holds now: traffic's cars and people; the wrecks and the vehicle parts
## lying loose; the test's people and the bloody pieces lying loose.
func _sources(ambient: Node, wrecks: Array, folk: Array) -> Dictionary:
	var w := 0
	var g := 0
	for c in wrecks:
		w += _own(c)
	for f in folk:
		g += _own(f)
	for piece in get_tree().get_nodes_in_group("debris"):
		if piece.has_meta("blood") or piece.has_meta("paste") or piece.has_meta("chunk_of"):
			g += _own(piece)
		else:
			w += _own(piece)
	return {"traffic": _traffic(ambient), "wrecks": w, "gore": g}


## The collision bodies in a node and under it (0 for one already gone).
func _own(n: Variant) -> int:
	if n == null or not is_instance_valid(n):
		return 0
	return (1 if n is CollisionObject3D else 0) + _count(n)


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
