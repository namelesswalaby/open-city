extends Node
## Sluices: the use key at a lever stops and starts a mill's wheel (item 107; the lever is
## core/blocks/sluice.gd, the mill's in mods/base/blocks/mill.tscn). One node, "Sluice" under
## main, the same path on every machine for its RPCs.
##
## The host decides. A machine asks (request_flip, the lever's id); the host flips it only if
## the asker's body, as the host sees it, is on foot, alive and within the lever's reach, and
## not more than once a second for each player. Every machine is told which sluices are shut
## in Net.shared["sluices"] (id -> false while shut; a sluice not listed is open, so the wheel
## turns as it always did), which a guest who joins late is sent with the rest.
##
## What follows a sluice is any node with the metadata "sluice" = its id (put in the group
## "sluice_followers" by core/block_scene.gd as the block's pieces are made): a node with a
## `run` value (core/blocks/turn.gd) is given 0 to 1, easing over the lever's ease_seconds; an
## AudioStreamPlayer3D fades by the same amount and is paused once still; particles emit only
## while the water is on.
##
## The mill's drive (item 154, core/blocks/mill_drive.gd) is kept by the clock instead, so that a
## guest's shaft stands at the host's angle: with each flip the host also shares
## Net.shared["sluice_drive"], id -> [open, the host's clock then, the drive's speed then (0 to 1),
## its run then (seconds at full speed since the clock's start), the gate's opening then]. From
## that and the clock (core/trains.gd's, the host's on every machine) drive_at() gives every
## machine the same gate, speed and run at the same instant; nothing else is sent.
##
## The quarry's machines (P55, core/blocks/quarry_drive.gd) are drives too, of the id "quarry",
## with working hours as well as a lever: a drive whose `hours` names a span in
## mods/base/hours/works.json ("works") runs only with its lever on AND the host's hour (the rule
## base:time_of_day) within that span (the rule base:town_hours off: any hour). The host watches
## the hour and writes the same record as a flip when the answer changes, so the machines start
## and stop by the clock on every machine as they do by the lever.

const Controls := preload("res://core/controls.gd")
const Hours := preload("res://core/hours.gd")
const DEFAULT_EASE := 2.5
## The drive's eases when no MillDrive of that id stands on the host (core/blocks/mill_drive.gd has its own).
const DRIVE_DEFAULTS := {"up_seconds": 4.0, "down_seconds": 10.0, "gate_seconds": 1.5}

var main: Node
var no_reach := false           # tools/sluice.gd --sluice-break=reach: the reach check off (S5 must FAIL)
var drive_unlinked := false     # tools/mill_drive.gd --milldrive-break=link (and --quarrydrive-break=link): the drive no longer follows the lever or the hours (must FAIL)
var drive_own_clock := false    # --milldrive-break=clock (and --quarrydrive-break=clock): each machine's drive by its own clock, not the host's (must FAIL)
var hour_flips := 0             # host: drive records written because working hours began or ended (P55; for the checks)
var _hours_look := 0.0
var flips := 0                  # host: sluices flipped (for the checks)
var last_answer: Dictionary = {}    # host: peer -> what it said to their last request ("" = done)
var _asked: Dictionary = {}     # host: peer -> the time of their last request that was heard (ms)
var _tap := false
var _prompt: Label


func setup(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	no_reach = "--sluice-break=reach" in args
	drive_unlinked = "--milldrive-break=link" in args or "--quarrydrive-break=link" in args
	drive_own_clock = "--milldrive-break=clock" in args or "--quarrydrive-break=clock" in args
	var layer := CanvasLayer.new()
	layer.layer = 3
	add_child(layer)
	_prompt = Label.new()
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 150
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)


## Is the water on to this sluice's wheel? (What every machine was last told.)
func running(id: String) -> bool:
	return bool((Net.shared.get("sluices", {}) as Dictionary).get(id, true))


## The levers of this sluice standing in the world on this machine.
func levers(id: String) -> Array:
	return get_tree().get_nodes_in_group("sluice_levers").filter(func(n): return is_instance_valid(n) and n.is_inside_tree() and str(n.id) == id)


## The nearest lever of any sluice within its reach of `at`, or null.
func lever_near(at: Vector3) -> Node3D:
	var best: Node3D = null
	var best_d := INF
	for n in get_tree().get_nodes_in_group("sluice_levers"):
		if not is_instance_valid(n) or not n.is_inside_tree():
			continue
		var d: float = (n as Node3D).global_position.distance_to(at)
		if d <= float(n.reach) and d < best_d:
			best = n
			best_d = d
	return best


## Press the use key at a lever, as this machine's player (the host's own goes the same way).
func press(id: String) -> void:
	request_flip.rpc_id(1, id)


@rpc("any_peer", "call_local", "reliable")
func request_flip(id: String) -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	var now := Time.get_ticks_msec()
	if _asked.has(who) and now - int(_asked[who]) < 1000:
		last_answer[who] = "too often"
		return                  # (once a second at most: not even answered)
	_asked[who] = now
	id = str(id).left(64)
	_answer(who, try_flip(who, id), id)


## The host's ruling: "" when flipped, else why not.
func try_flip(peer: int, id: String) -> String:
	var list := levers(id)
	if list.is_empty():
		return "There is no such sluice here."
	var body: Node3D = main.players.get_node_or_null(str(peer))
	if body == null or main.combat.is_dead(peer) or body.get("vehicle") != null:
		return "You are not there."
	var near := no_reach
	for n in list:
		if (n as Node3D).global_position.distance_to(body.global_position) <= float(n.reach):
			near = true
	if not near:
		return "Stand at the sluice lever."
	_set_drive(id, (not running(id)) and in_hours(id))      # (before the lever's state changes: with no record yet, drive_at reads the lever)
	var all: Dictionary = (Net.shared.get("sluices", {}) as Dictionary).duplicate()
	if running(id):
		all[id] = false
	else:
		all.erase(id)           # (open is the default: not listed)
	Net.share("sluices", all)
	flips += 1
	return ""


## The host writes the drive's record: from now (its clock), towards `on`, from where it stands.
func _set_drive(id: String, on: bool) -> void:
	var t := clock()
	var was := drive_at(id, drive_params(id), t)
	var drives: Dictionary = (Net.shared.get("sluice_drive", {}) as Dictionary).duplicate()
	drives[id] = [on, t, float(was["speed"]), float(was["run"]), float(was["gate"])]
	Net.share("sluice_drive", drives)


## The drives standing here, of this id or ("") of any (the mill's, core/blocks/mill_drive.gd,
## and the quarry's, core/blocks/quarry_drive.gd).
func drives_of(id: String) -> Array:
	var out: Array = []
	for g in ["mill_drives", "quarry_drives"]:
		for n in get_tree().get_nodes_in_group(g):
			if is_instance_valid(n) and n.is_inside_tree() and (id == "" or str(n.id) == id):
				out.append(n)
	return out


## The host's hour (the rule base:time_of_day, sent to every guest).
static func hour_now() -> float:
	return float(Rules.get_value("base:time_of_day", 13.0))


## A drive's working hours, the name of a span in hours/works.json ("" for none).
static func hours_of(n: Node) -> String:
	var h = n.get("hours")
	return "" if h == null else str(h)


## Is the hour within the working hours of this id's drives? A drive with no `hours`, a name not
## in hours/works.json, or the rule base:town_hours off: always.
func in_hours(id: String) -> bool:
	var works = Hours.table("works", "works")
	if not (works is Dictionary):
		return true
	for n in drives_of(id):
		var span = (works as Dictionary).get(hours_of(n))
		if hours_of(n) != "" and span is Array and not Hours.within(span, hour_now()):
			return false
	return true


## The host, four times a second: a drive with working hours whose record no longer says what
## its lever and the hour want is given a new one (the same as a flip, so a guest follows it).
func _watch_hours(delta: float) -> void:
	_hours_look -= delta
	if _hours_look > 0.0 or multiplayer.multiplayer_peer == null or not multiplayer.is_server():
		return
	_hours_look = 0.25
	var ids: Dictionary = {}
	for n in drives_of(""):
		if hours_of(n) != "":
			ids[str(n.id)] = true
	for id: String in ids:
		var rec = (Net.shared.get("sluice_drive", {}) as Dictionary).get(id)
		var now_on: bool = bool(rec[0]) if (rec is Array and (rec as Array).size() >= 5) else running(id)
		var want := running(id) and in_hours(id)
		if now_on != want:
			_set_drive(id, want)
			hour_flips += 1


func _answer(who: int, why: String, id: String) -> void:
	last_answer[who] = why
	var text := why
	if why == "":
		text = "The water is on: the wheel turns." if running(id) else "The sluice is shut: the wheel stops."
		var lever: Node = null if levers(id).is_empty() else levers(id)[0]
		if lever != null and str(lever.get("told_on")) not in ["", "<null>"]:
			text = str(lever.told_on) if running(id) else str(lever.told_off)    # (P55: a lever's own words, the quarry's)
			if running(id) and not in_hours(id):
				text += " " + str(lever.told_waiting)
	if who == multiplayer.get_unique_id():
		if main.has_method("toast"):
			main.toast(text)
	else:
		_told.rpc_id(who, text)


@rpc("authority", "call_remote", "reliable")
func _told(text: String) -> void:
	if main.has_method("toast"):
		main.toast(text)


func _process(delta: float) -> void:
	_follow(delta)
	_watch_hours(delta)
	if main == null or not main.in_game:
		_prompt.hide()
		return
	var me: Node3D = main.local_player()
	var n: Node3D = null
	if me != null and me.get("vehicle") == null and not Net.ui_open:
		n = lever_near(me.global_position)
	if n == null:
		_prompt.hide()
		_tap = InputMap.has_action("use") and Input.is_action_pressed("use")
		return
	var on := running(str(n.id))
	_prompt.text = Controls.say_keys("Sluice lever. Press <use> to shut the water off the wheel." if on else "Sluice lever. Press <use> to let the water on to the wheel.")
	if str(n.get("prompt_on")) not in ["", "<null>"]:
		_prompt.text = Controls.say_keys(str(n.prompt_on) if on else str(n.prompt_off))     # (P55: a lever's own words, the quarry's)
	_prompt.show()
	var down := InputMap.has_action("use") and Input.is_action_pressed("use")
	if down and not _tap:
		press(str(n.id))
	_tap = down


## Every follower eases to its sluice's state.
func _follow(delta: float) -> void:
	var eases: Dictionary = {}
	for n in get_tree().get_nodes_in_group("sluice_levers"):
		if is_instance_valid(n):
			eases[str(n.id)] = maxf(0.05, float(n.ease_seconds))
	for node in get_tree().get_nodes_in_group("sluice_followers"):
		if not is_instance_valid(node) or not node.is_inside_tree():
			continue
		var id := str(node.get_meta("sluice", ""))
		var target := 1.0 if running(id) else 0.0
		var f := float(node.get_meta("sluice_run", target))     # (first seen: as the sluice stands, so a late joiner's wheel does not spin down)
		f = move_toward(f, target, delta / float(eases.get(id, DEFAULT_EASE)))
		node.set_meta("sluice_run", f)
		if "run" in node:
			node.set("run", f)
		elif node is AudioStreamPlayer3D:
			var p := node as AudioStreamPlayer3D
			if not node.has_meta("sluice_db"):
				node.set_meta("sluice_db", p.volume_db)
			p.volume_db = float(node.get_meta("sluice_db")) + linear_to_db(maxf(f, 0.001))
			p.stream_paused = f <= 0.001
		elif node is CPUParticles3D or node is GPUParticles3D:
			node.set("emitting", target > 0.5)


# --- the drive's clock (item 154) ---

## Seconds on the host's clock (core/trains.gd keeps a guest's in step with it); this machine's
## own until a guest has heard the host's.
func clock() -> float:
	if not drive_own_clock and main != null and main.get("trains") != null and main.trains.clock_known():
		return main.trains.now()
	return Time.get_ticks_usec() / 1000000.0


## The eases of the drive with this id: a MillDrive's own where one stands here, else the defaults.
func drive_params(id: String) -> Dictionary:
	for n in drives_of(id):
		return {"up_seconds": float(n.up_seconds), "down_seconds": float(n.down_seconds), "gate_seconds": float(n.gate_seconds)}
	return DRIVE_DEFAULTS


## The drive at clock time t: "gate" its opening, "speed" 0 to 1 of full speed, "run" seconds at
## full speed since the clock's start (every part's angle is its rpm times this), "open" the lever.
## The speed eases in a straight line (up over up_seconds, down over down_seconds), so its run
## is that line's area, in closed form: the same on every machine for the same t.
func drive_at(id: String, p: Dictionary, t: float) -> Dictionary:
	var rec = (Net.shared.get("sluice_drive", {}) as Dictionary).get(id)
	if drive_unlinked or not (rec is Array and (rec as Array).size() >= 5):
		var on := drive_unlinked or running(id)
		return {"open": on, "gate": 1.0 if on else 0.0, "speed": 1.0 if on else 0.0, "run": t if on else 0.0}
	var r: Array = rec
	var on := bool(r[0])
	var dt := maxf(0.0, t - float(r[1]))
	var f0 := float(r[2])
	var target := 1.0 if on else 0.0
	var ease := maxf(0.05, float(p.get("up_seconds", 4.0) if on else p.get("down_seconds", 10.0)))
	var rate := 1.0 / ease
	var tau := minf(dt, absf(target - f0) / rate)
	var s := signf(target - f0)
	var run := float(r[3]) + f0 * tau + s * rate * tau * tau / 2.0 + target * (dt - tau)
	var gate := move_toward(float(r[4]), target, dt / maxf(0.05, float(p.get("gate_seconds", 1.5))))
	return {"open": on, "gate": gate, "speed": move_toward(f0, target, dt * rate), "run": run}
