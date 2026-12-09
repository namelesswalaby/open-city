extends RefCounted
## Robots, a kind of person (item 321; mods/base/people/robots.json, tools/robots.gd).
##
## A kind of person on foot (`mods/<mod>/npcs/<name>.json`) is a robot when its file carries
## `"robot": {}`: the record is robots.json's "robots" with the kind's own keys laid over it.
## A robot:
##   - never bleeds, feels no pain, keeps no mood, is never downed and never knocked off its feet
##     by a blow (it reels for "reel" seconds instead);
##   - sheds parts as a person does (the severed-limb system), but its figure has no blood: a hit
##     throws sparks ("sparks", shared as a count so every machine shows them), a part that comes
##     off keeps twitching ("twitch": seconds, and how hard), and nothing is laid open;
##   - stops when its core is hit: a hit on its "core" part does "core_scale" times the harm, and
##     one of "core_stop" or more stops it outright;
##   - has its bad day as a **malfunction**, not a mood: below "below" of its health each hit rolls
##     "chance", and `hack()` starts one at once. A malfunction is a row of "malfunctions": a break
##     of moods.json ("do": sulk, wander, run_off, fight, berserk, smash; "secs"), with the "pose"
##     a figure is asked to take. A mod adds one with a file of the same form ("malfunctions" are
##     folded in one by one: core/people.gd).
##
##     const Robot := preload("res://core/robot.gd")
##     Robot.of(def)            # {} for a person, the robot's settings for a robot
##     Robot.hack(npc, "")      # host: a malfunction now ("" draws one by weight)

const People := preload("res://core/people.gd")

## Test switches (tools/robots.gd --robots-break=...): a robot bleeds and goes down as a person
## does (the break); a robot's sparks are not sent to guests.
static var bleeds := _broken("bleed")
static var unshared := _broken("unshared")


static func _broken(what: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--robots-break=") and str(a).contains(what):
			return true
	return false


## The robot's settings for a kind's file, or {} if it is not a robot.
static func of(def: Dictionary) -> Dictionary:
	if bleeds or not (def.get("robot") is Dictionary):
		return {}
	var out: Dictionary = People.robots.duplicate(true)
	out.erase("about")
	for key in def["robot"]:
		if key == "malfunctions" and def["robot"][key] is Dictionary:
			(out["malfunctions"] as Dictionary).merge(def["robot"][key], true)
		else:
			out[key] = def["robot"][key]
	return out


## A robot's figure: its own copy of the figure's file with no blood, nothing that opens, and
## its severed parts twitching. Every machine.
static func dress(fig: Node, r: Dictionary) -> void:
	if fig == null or r.is_empty():
		return
	var d: Dictionary = fig.def.duplicate(true)
	d["blood"] = ""
	for part_name in d.get("parts", {}):
		if d["parts"][part_name] is Dictionary:
			d["parts"][part_name].erase("opens")
	d["twitch"] = r.get("twitch", [6.0, 0.6])
	fig.def = d


## Host: what a hit does to a robot, after the figure has counted it. `part` the part hit ("" if
## none). Returns the harm to take off its health, and sets "stop" when the core was hit hard.
static func on_hit(n: Node, part: String, amount: float) -> Dictionary:
	var r: Dictionary = n.robot
	n.sparks += 1
	var out := {"amount": amount, "stop": false}
	if part != "" and part == str(r.get("core", "torso")):
		out["amount"] = amount * float(r.get("core_scale", 2.0))
		out["stop"] = amount >= float(r.get("core_stop", 45.0))
	return out


## Host: after a hit a robot still standing may malfunction.
static func after_hit(n: Node) -> void:
	var r: Dictionary = n.robot
	if n.breaking != "" or n.dead:
		return
	if n.health <= float(n.full_health) * float(r.get("below", 0.5)) and randf() < float(r.get("chance", 0.4)):
		hack(n, "")


## Host: a malfunction now. `which` names a row of "malfunctions" ("" draws one by "weight").
## True if one began.
static func hack(n: Node, which: String) -> bool:
	if n.robot.is_empty() or n.dead:
		return false
	var rows: Dictionary = n.robot.get("malfunctions", {})
	if rows.is_empty():
		return false
	if which == "" or not rows.has(which):
		var total := 0.0
		for k in rows:
			total += maxf(0.0, float(rows[k].get("weight", 1.0)))
		var roll := randf() * total
		for k in rows:
			roll -= maxf(0.0, float(rows[k].get("weight", 1.0)))
			which = str(k)
			if roll <= 0.0:
				break
	var row: Dictionary = (rows[which] as Dictionary).duplicate()
	row["malfunction"] = which
	if n.breaking != "":
		n.end_break()
	n.start_break(row)
	n.malfunction = which if n.breaking != "" else ""
	n.malfunctions += 1 if n.breaking != "" else 0
	return n.breaking != ""


## Every machine: a short burst of sparks where the robot was hit (a stand-in; the look is the PC's).
static func spark_fx(n: Node3D) -> void:
	if DisplayServer.get_name() == "headless" or not n.is_inside_tree():
		return
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.amount = 18
	p.lifetime = 0.35
	p.explosiveness = 1.0
	p.direction = Vector3.UP
	p.spread = 70.0
	p.initial_velocity_min = 2.0
	p.initial_velocity_max = 5.0
	p.gravity = Vector3(0, -9.8, 0)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color.from_string(str(n.robot.get("spark_color", "#ffc04a")), Color.ORANGE)
	var q := QuadMesh.new()
	q.size = Vector2(0.03, 0.03)
	q.material = m
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	p.mesh = q
	n.get_tree().current_scene.add_child(p)
	p.global_position = n.global_position + Vector3.UP * 0.4
	p.emitting = true
	n.get_tree().create_timer(1.0).timeout.connect(p.queue_free)
