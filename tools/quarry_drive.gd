extends Node
## Check: the quarry's machines (P55; core/blocks/quarry_drive.gd, "QuarryDrive" in
## mods/base/blocks/quarry_crusher.tscn, quarry_crane.tscn and quarry_bench.tscn, the lever
## "QuarryLever" in the crusher's, the hours in mods/base/hours/works.json, the clock and the
## record in core/sluice.gd). One command, on the game's own map:
##     -- --host --quarrydrive [--port=N] [--quarrydrive-break=link|clock|part[:name]|pivot]
## The host starts one guest itself and stops it. Since item 165 (the PC's Windows 121 put the
## moving parts in the scenes) the check moves nothing of its own: it judges the PC's parts,
## `quarry_jib` and `quarry_hook` (the crane), `quarry_jaw`, `quarry_flywheel` (two), `quarry_roller`
## (six) and `quarry_belt` (the crusher's head), `quarry_belt` and `quarry_roller` (six; the bench).
##   Q1  the crusher's, the crane's and the bench's squares are built, their three drives stand, the
##       lever stands; each square holds every part its scene names (SCENE_PARTS), each held by a
##       drive of its square and by no other (core/blocks/mill_drive.gd, _another_drives); each block's sounds are the ones its drive names.
##   Q2  every part turns about its own pivot (read from its meshes, in its own frame):
##       a flywheel's or roller's meshes centred on its x axis (0.05 m); the jaw hanging from its
##       origin, which lies on the line through the two flywheels' axles (0.05 m), the jaw's and
##       the flywheels' x along that line (2 degrees); the jib's up axis upright (1 degree) and
##       its meshes reaching out from its origin; the hook's down axis upright (1 degree), so it
##       drops straight; each roller's x level and across its belt's run (2 degrees); each belt
##       has a surface the drive can scroll.
##   Q3  the hour set to 03:00 (outside "quarry" [7, 17]): the host writes a record by the hours
##       within 1 s, the flywheel comes to rest within 25 s, and no drive's sound is playing.
##   Q4  06:54 the record still off; 07:06 it is on within 1 s; then 10:00: 7 s on, the flywheel
##       turns above half its full speed, the jib and the hook have moved, all three sounds play.
##   Q5  at full speed, every part of every drive stands where the drive's own numbers put it at
##       this frame's run (the jib 35 degrees each way per 40 s about its up, the hook 3 m per
##       20 s along its down, the jaw 4 degrees at 3 Hz, the flywheel 90 rpm and the rollers 45 rpm
##       about their x, the belt's uv offset): angles within 0.5 degrees, the hook within 1 cm, a
##       turning part's origin not moved (1 mm). Its numbers are this check's own copy of the
##       drive's header, not the drive's functions.
##   Q6  the host's player throws the lever off at 10:00: the flywheel at rest within 25 s, the
##       host told the lever's own words; thrown on again, above half speed 7 s on.
##   Q7  the rule base:town_hours off at 03:00: the machines run (the hours read as any hour).
##   Q8  the guest's parts, turning steadily, stand where the host's do at the same instant (the
##       same machine's wall clock, read by both): the jib, the jaw and a roller within 10 of their
##       own degrees, the hook within 0.1 m, the flywheel (540 degrees a second) within 0.056 s of
##       its turning, the mill check's 10 degrees of a 30 rpm shaft (Iteration 316); the guest's
##       squares hold every part their scenes name.
##   Q9  16:54 the record on; the hour set to 17:06 by the host, the record off within 1 s, and 3 s
##       into the coast down, the guest's parts as in Q8.
## Ends QUARRYDRIVE: PASS or FAIL. Breaks, each of which must FAIL:
##   =link   (the drives follow neither the lever nor the hours): Q3, Q6 and Q9.
##   =clock  (each machine by its own clock): Q8 and Q9, unless the clocks happen to stand close.
##   =part   (the crusher's quarry_jaw taken out of its square on both machines, as if the scene
##           lacked it; =part:NAME takes out that one): Q1 and Q8.
##   =pivot  (the first flywheel's model moved 0.3 m off its axle inside its node, as a model
##           whose origin is not at its axle would be): Q2.

const CRUSHER_CELL := Vector2i(74, 53)
const BENCH_CELL := Vector2i(75, 53)
const CRANE_CELL := Vector2i(77, 53)
const ID := "quarry"
const CHECKS := 9
const TIME_RULE := "base:time_of_day"
const HOURS_RULE := "base:town_hours"
## How many of each part each square's scene names (Windows 121's table).
const SCENE_PARTS := {
	"crusher": {"quarry_jaw": 1, "quarry_flywheel": 2, "quarry_roller": 6, "quarry_belt": 1},
	"crane": {"quarry_jib": 1, "quarry_hook": 1},
	"bench": {"quarry_belt": 1, "quarry_roller": 6},
}
const PART_NAMES := ["quarry_jib", "quarry_hook", "quarry_jaw", "quarry_flywheel", "quarry_roller", "quarry_belt"]

var main: Node
var failed := 0
var checks := 0
var said: Dictionary = {}
var pids: Array = []
var breaking := ""


func run(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--quarrydrive-break="):
			breaking = arg.get_slice("=", 1)
	if not multiplayer.is_server():
		await _guest()
		return
	get_tree().create_timer(330.0).timeout.connect(func():
		_check(false, "the check finished in 330 s")
		_end())
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value(TIME_RULE, 13.0)
	Rules.set_value(HOURS_RULE, 1)
	var city = main.city
	city.extra_anchors = [city.origin(CRUSHER_CELL), city.origin(BENCH_CELL), city.origin(CRANE_CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	await _until(func(): return _crusher() != null and _crane() != null and _bench() != null and not main.sluice.levers(ID).is_empty(), 120.0)
	var cr: Node3D = _crusher()
	var crane: Node3D = _crane()
	var bench: Node3D = _bench()
	if cr == null or crane == null or bench == null:
		for i in CHECKS:
			_check(false, "the quarry's drives stand (crusher %s, crane %s, bench %s in 120 s)" % [cr != null, crane != null, bench != null])
		_end()
		return
	_apply_break(cr)
	await _wait(1.2)
	var drives: Array = main.sluice.drives_of(ID)
	var held := _scene_report({"crusher": cr, "crane": crane, "bench": bench})
	var sounds_ok: bool = cr.crusher != null and cr.belt != null and cr.winch == null and crane.winch != null and crane.crusher == null and crane.belt == null \
		and bench.belt != null and bench.crusher == null and bench.winch == null \
		and cr.crusher.bus == &"Ambience" and crane.winch.bus == &"Ambience" and cr.crusher.stream != null and crane.winch.stream != null
	_check(held["ok"] and int(held["shared"]) == 0 and drives.size() >= 3 and sounds_ok,
		"Q1 the squares built in %.1f s; %d drives of id quarry (3 wanted: crusher, crane, bench); parts in each square (wanted %s): %s; held by two drives at once %s (0 wanted); sounds as named (crusher: rumble and belt; crane: winch; bench: belt; on Ambience) %s" % [
			(Time.get_ticks_msec() - began) / 1000.0, drives.size(), SCENE_PARTS, held["what"], held["shared"], sounds_ok])

	# Q2: the pivots, from the parts' own meshes.
	var piv := _pivots(cr, crane, bench)
	_check(piv["ok"], "Q2 each part about its own pivot: %s" % [piv["what"]])
	var full: float = float(cr.flywheel_rpm) / 60.0 * TAU

	# Q3: 03:00, out of hours.
	var flips0: int = main.sluice.hour_flips
	Rules.set_value(TIME_RULE, 3.0)
	await _wait(1.0)
	var rec_off: bool = _record_open() == false and int(main.sluice.hour_flips) > flips0
	var rest3 := await _rest_within(cr, 25.0)
	var playing3 := _any_playing([cr, crane, bench])
	_check(rec_off and rest3 >= 0.0 and not playing3,
		"Q3 the hour 03:00: the record says off within 1 s %s (hour flips %d to %d); the flywheel at rest after %.1f s (25 allowed, -1 never); any sound playing %s" % [
			rec_off, flips0, main.sluice.hour_flips, rest3, playing3])

	# Q4: the edge of the hours, then 10:00.
	Rules.set_value(TIME_RULE, 6.9)
	await _wait(1.0)
	var before7 = _record_open()
	Rules.set_value(TIME_RULE, 7.1)
	await _wait(1.0)
	var after7 = _record_open()
	var jib_at := func() -> float: return _node_angle(crane.parts["quarry_jib"][0], Vector3.UP) if crane.parts.has("quarry_jib") else 0.0
	var jib_was: float = jib_at.call()
	var swung := 0.0                    # (the jib's travel, summed every half second: two readings alone may stand either side of a swing's end)
	Rules.set_value(TIME_RULE, 10.0)
	for i in 14:
		await _wait(0.5)
		var j: float = jib_at.call()
		swung += absf(angle_difference(jib_was, j))
		jib_was = j
	var sp4 := await _speed(cr)
	var hook := _offset(crane, "quarry_hook")
	var all4: bool = cr.crusher.playing and cr.belt.playing and crane.winch.playing and bench.belt.playing
	_check(before7 == false and after7 == true and sp4 > 0.5 * full and rad_to_deg(swung) > 2.0 and hook > 0.01 and all4,
		"Q4 06:54 the record on %s (false wanted), 07:06 on %s (true wanted); 10:00, 7 s on: the flywheel turns %.2f rad/s (full %.2f, half wanted); the jib travelled %.1f degrees (2 wanted), the hook down %.2f m; rumble, belts and winch playing %s" % [
			before7, after7, sp4, full, rad_to_deg(swung), hook, all4])

	# Q5: every part where the drive's numbers put it.
	await _wait(3.0)
	var way := _the_way([cr, crane, bench])
	_check(way["ok"], "Q5 at full speed, every part where the drive's numbers put it: %s" % [way["what"]])

	# Q6: the lever.
	var lever: Node3D = main.sluice.levers(ID)[0]
	var me: Node3D = main.local_player()
	me.teleport(lever.global_position + lever.global_basis.x.normalized() * 1.0 + Vector3(0, 0.1, 0))
	await _wait(2.0)
	main.sluice.press(ID)
	await _wait(0.5)
	var told: String = str(main.sluice.last_answer.get(multiplayer.get_unique_id(), "?"))
	var rest6 := await _rest_within(cr, 25.0)
	var off6: bool = not main.sluice.running(ID)
	await _wait(1.1)
	main.sluice.press(ID)
	await _wait(7.0)
	var sp6 := await _speed(cr)
	_check(off6 and told == "" and rest6 >= 0.0 and main.sluice.running(ID) and sp6 > 0.5 * full,
		"Q6 the lever off at 10:00 (ruling '%s'): at rest after %.1f s (25 allowed); on again: 7 s on %.2f rad/s (half of %.2f wanted)" % [told, rest6, sp6, full])

	# Q7: the rule off at 03:00.
	Rules.set_value(HOURS_RULE, 0)
	Rules.set_value(TIME_RULE, 3.0)
	await _wait(2.0)
	var sp7 := await _speed(cr)
	var rec7 = _record_open()
	_check(rec7 != false and sp7 > 0.5 * full,
		"Q7 the rule base:town_hours off at 03:00: the record says on %s, the flywheel %.2f rad/s (half of %.2f wanted)" % [rec7, sp7, full])
	Rules.set_value(HOURS_RULE, 1)
	Rules.set_value(TIME_RULE, 10.0)
	await _wait(1.0)

	# Q8 and Q9: the guest.
	var a := await _start_guest()
	if a == 0:
		for i in CHECKS - checks:
			_check(false, "a guest joined (none in 120 s)")
		_end()
		return
	var a_body: Node3D = main.players.get_node_or_null(str(a))
	a_body.teleport.rpc_id(a, lever.global_position + lever.global_basis.z.normalized() * 4.0 + Vector3(0, 0.5, 0))
	var r: Dictionary = await _ask(a, "ready", 100.0)
	print("QUARRYDRIVE guest ready: %s" % [r])
	var worst := await _compare(a, cr, crane, 5)
	_check(bool(r.get("ok", false)) and worst <= 10.0,
		"Q8 the guest's squares hold every part %s (%s); turning steadily, its parts within %.1f of the host's at the same instant (worst of 5 each; 10 allowed; the guest's clock known %s)" % [
			r.get("ok", "?"), r.get("what", "?"), worst, r.get("clock", "?")])

	Rules.set_value(TIME_RULE, 16.9)
	await _wait(1.0)
	var before17 = _record_open()
	Rules.set_value(TIME_RULE, 17.1)
	await _wait(1.0)
	var after17 = _record_open()
	await _wait(2.0)
	var sp9 := await _speed(cr)
	worst = await _compare(a, cr, crane, 3)
	_check(before17 == true and after17 == false and worst <= 10.0 and sp9 > 0.0 and sp9 < full * 0.95,
		"Q9 16:54 the record on %s (true wanted), 17:06 on %s (false wanted); 3 s into the coast down (the host's flywheel at %.2f rad/s of %.2f), the guest's parts within %.1f of the host's (worst of 3 each; 10 allowed)" % [
			before17, after17, sp9, full, worst])
	_end()


## The breaks that take a part out or move a model off its pivot (both machines, before anything is judged).
func _apply_break(cr: Node3D) -> void:
	if breaking.begins_with("part"):
		var part_name := breaking.get_slice(":", 1) if breaking.contains(":") else "quarry_jaw"
		for sq: Node3D in _squares().values():
			for n in _named_in(sq, part_name):
				n.get_parent().remove_child(n)
				n.queue_free()
				print("QUARRYDRIVE break: took %s out of its square" % part_name)
	elif breaking == "pivot":
		for n in _named_in(cr.get_parent(), "quarry_flywheel"):
			for c in n.get_children():
				if c is Node3D:
					(c as Node3D).position += Vector3(0, 0.3, 0)
			print("QUARRYDRIVE break: moved %s's model 0.3 m off its axle" % n.name)
			break
	for d in [_crusher(), _crane(), _bench()]:
		if d != null:
			d.find_parts()


## Each square's parts by name against SCENE_PARTS, and whether a drive of that square holds each.
func _scene_report(sq_drives: Dictionary) -> Dictionary:
	var ok := true
	var what: Array = []
	var holders: Dictionary = {}
	for d in [_crusher(), _crane(), _bench()]:
		for key: String in d.parts:
			for n in d.parts[key]:
				holders[n] = int(holders.get(n, 0)) + 1
	var shared := 0
	for sq_name: String in SCENE_PARTS:
		var d: Node3D = sq_drives[sq_name]
		var want: Dictionary = SCENE_PARTS[sq_name]
		var got: Array = []
		for key: String in want:
			var nodes := _named_in(d.get_parent(), key)
			var by_own := 0
			for n in nodes:
				if (d.parts.get(key, []) as Array).has(n):
					by_own += 1
				if int(holders.get(n, 0)) > 1:
					shared += 1
			got.append("%s %d/%d held %d" % [key.trim_prefix("quarry_"), nodes.size(), want[key], by_own])
			if nodes.size() != int(want[key]) or by_own != nodes.size():
				ok = false
		what.append("%s: %s" % [sq_name, ", ".join(got)])
	return {"ok": ok, "what": "; ".join(what), "shared": shared}


## Nodes under a square whose names make them this part (quarry_roller, quarry_roller_003, ...).
func _named_in(root: Node, key: String) -> Array:
	var out: Array = []
	if root == null:
		return out
	for n in root.find_children("quarry_*", "Node3D", true, false):
		if preload("res://core/blocks/mill_drive.gd").part_of(String(n.name), PART_NAMES) == key:
			out.append(n)
	return out


## The meshes of a part in its own frame (another part inside it, as the hook in the jib, left out).
func _local_aabb(part: Node3D) -> AABB:
	var box := AABB()
	var first := true
	var inv := part.global_transform.affine_inverse()
	var stack: Array = part.get_children()
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		if preload("res://core/blocks/mill_drive.gd").part_of(String(n.name), PART_NAMES) != "":
			continue
		if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
			var b: AABB = (inv * (n as MeshInstance3D).global_transform) * (n as MeshInstance3D).get_aabb()
			box = b if first else box.merge(b)
			first = false
		stack.append_array(n.get_children())
	return box


## A part's rest, in the world (its parent's frame now times the rest the drive keeps).
func _rest_global(n: Node3D) -> Transform3D:
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	var p := n.get_parent() as Node3D
	return rest if p == null else p.global_transform * rest


func _deg_between(a: Vector3, b: Vector3) -> float:
	return rad_to_deg(a.normalized().angle_to(b.normalized()))


func _pivots(cr: Node3D, crane: Node3D, bench: Node3D) -> Dictionary:
	var bad: Array = []
	var notes: Array = []
	var csq := cr.get_parent()
	# turning parts: meshes centred on the x axis
	var worst_c := 0.0
	var worst_name := "all centred"
	for sq in [csq, bench.get_parent()]:
		for key in ["quarry_flywheel", "quarry_roller"]:
			for n: Node3D in _named_in(sq, key):
				var b := _local_aabb(n)
				var c := b.get_center()
				var off := Vector2(c.y, c.z).length()
				if off > worst_c:
					worst_c = off
					worst_name = "%s/%s" % [sq.name, n.name]
				if b.size == Vector3.ZERO or off > 0.05:
					bad.append("%s/%s centred %.2f m off its x axis (size %s)" % [sq.name, n.name, off, b.size])
	notes.append("flywheels and rollers centred on their axles, worst %.3f m (%s; 0.05 allowed)" % [worst_c, worst_name])
	# the jaw on the flywheels' shaft
	var fl := _named_in(csq, "quarry_flywheel")
	var jaws := _named_in(csq, "quarry_jaw")
	if fl.size() >= 2 and not jaws.is_empty():
		var a0: Vector3 = _rest_global(fl[0]).origin
		var a1: Vector3 = _rest_global(fl[1]).origin
		var shaft := (a1 - a0).normalized()
		var jaw: Node3D = jaws[0]
		var jr := _rest_global(jaw)
		var to_line := (jr.origin - a0) - shaft * (jr.origin - a0).dot(shaft)
		var jaw_tilt := minf(_deg_between(jr.basis.x, shaft), _deg_between(-jr.basis.x, shaft))
		var fly_tilt := 0.0
		for f: Node3D in fl:
			var fx := _rest_global(f).basis.x
			fly_tilt = maxf(fly_tilt, minf(_deg_between(fx, shaft), _deg_between(-fx, shaft)))
		var jb := _local_aabb(jaw)
		var hangs: bool = jb.size != Vector3.ZERO and -jb.position.y > 2.0 * maxf(0.0, jb.end.y)
		notes.append("the jaw's origin %.3f m off the flywheels' shaft line, its x %.1f and the flywheels' %.1f degrees off it, its meshes from %.2f to %.2f m about its origin in height (hangs %s)" % [
			to_line.length(), jaw_tilt, fly_tilt, jb.position.y, jb.end.y, hangs])
		if to_line.length() > 0.05 or jaw_tilt > 2.0 or fly_tilt > 2.0 or not hangs:
			bad.append("the jaw or the flywheels off their shaft")
	else:
		bad.append("the jaw (%d) or the two flywheels (%d) not there to judge" % [jaws.size(), fl.size()])
	# the jib and the hook
	var jibs := _named_in(crane.get_parent(), "quarry_jib")
	var hooks := _named_in(crane.get_parent(), "quarry_hook")
	if not jibs.is_empty() and not hooks.is_empty():
		var jr := _rest_global(jibs[0])
		var jb := _local_aabb(jibs[0])
		var up := _deg_between(jr.basis.y, Vector3.UP)
		# reaching out from its origin: the origin within 1 m of one end of the jib's length (its longer level side)
		var along := 0 if jb.size.x > jb.size.z else 2
		var near := minf(absf(jb.position[along]), absf(jb.end[along]))
		var hr := _rest_global(hooks[0])
		var down := _deg_between(hr.basis.y, Vector3.UP)
		notes.append("the jib's up %.2f degrees from upright, its meshes %.1f m long, its origin %.2f m from their near end; the hook's down %.2f degrees from upright" % [
			up, jb.size[along], near, down])
		if up > 1.0 or near > 1.0 or jb.size[along] < 5.0 or down > 1.0:
			bad.append("the jib or the hook")
	else:
		bad.append("the jib (%d) or the hook (%d) not there to judge" % [jibs.size(), hooks.size()])
	# rollers across their belts, belts scrollable
	var worst_r := 0.0
	for sq in [csq, bench.get_parent()]:
		var belts := _named_in(sq, "quarry_belt")
		if belts.is_empty():
			bad.append("%s has no belt" % sq.name)
			continue
		var bx := _rest_global(belts[0]).basis.x
		if not _scrollable(belts[0]):
			bad.append("%s's belt has no surface to scroll" % sq.name)
		for n: Node3D in _named_in(sq, "quarry_roller"):
			var rx := _rest_global(n).basis.x
			var across := absf(90.0 - _deg_between(rx, bx))
			var level := absf(90.0 - _deg_between(rx, Vector3.UP))
			worst_r = maxf(worst_r, maxf(across, level))
			if across > 2.0 or level > 2.0:
				bad.append("%s/%s: its x %.1f degrees off across the belt, %.1f off level" % [sq.name, n.name, across, level])
	notes.append("rollers' x across their belts and level, worst %.2f degrees (2 allowed)" % worst_r)
	if not bad.is_empty():
		notes.append("WRONG: " + "; ".join(bad))
	return {"ok": bad.is_empty(), "what": "; ".join(notes)}


func _scrollable(n: Node) -> bool:
	if n is MeshInstance3D and (n as MeshInstance3D).material_override is BaseMaterial3D:
		return true
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		return true
	for c in n.get_children():
		if _scrollable(c):
			return true
	return false


## The belt's offset now, from its first scrolled surface (-1 with none).
func _belt_offset(n: Node) -> float:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.material_override is BaseMaterial3D and mi.has_meta("drive_own_override"):
			return (mi.material_override as BaseMaterial3D).uv1_offset.x
		if mi.mesh != null and mi.has_meta("drive_own_0"):
			return (mi.get_surface_override_material(0) as BaseMaterial3D).uv1_offset.x
	for c in n.get_children():
		var o := _belt_offset(c)
		if o >= 0.0:
			return o
	return -1.0


## This check's own copy of the drive's header: where a part stands at a run (radians; the hook in metres).
func _want(d: Node, key: String, run: float) -> float:
	match key:
		"quarry_flywheel":
			return fposmod(run * float(d.flywheel_rpm) / 60.0 * TAU, TAU)
		"quarry_roller":
			return fposmod(run * float(d.roller_rpm) / 60.0 * TAU, TAU)
		"quarry_jib":
			return fposmod(deg_to_rad(float(d.jib_swing)) * sin(run * TAU / float(d.jib_period)), TAU)
		"quarry_jaw":
			return fposmod(deg_to_rad(float(d.jaw_swing)) * sin(run * TAU * float(d.jaw_hz)), TAU)
		"quarry_hook":
			return float(d.hook_travel) * (0.5 - 0.5 * cos(run * TAU / float(d.hook_period)))
		"quarry_belt":
			return fposmod(run * float(d.belt_uv_speed), 1.0)
	return 0.0


## What a part's node says now, in the same units as _want.
func _got(key: String, n: Node3D) -> float:
	match key:
		"quarry_jib":
			return _node_angle(n, Vector3.UP)
		"quarry_hook":
			return _offset_of(n)
		"quarry_belt":
			return _belt_offset(n)
	return _node_angle(n, Vector3.RIGHT)


func _the_way(drives: Array) -> Dictionary:
	var bad: Array = []
	var worst := {}
	var counted := 0
	var strays: Array = []
	for d in drives:
		var run := float(d.state["run"])
		for key: String in d.parts:
			for n in d.parts[key]:
				if not is_instance_valid(n):
					continue
				counted += 1
				if not d.get_parent().is_ancestor_of(n):
					strays.append("%s (held by the %s drive)" % [str(d.get_parent().get_parent().get_path_to(n)), d.get_parent().name])
				var want := _want(d, key, run)
				var got := _got(key, n)
				var gap := 0.0
				var unit := "deg"
				if key == "quarry_hook":
					gap = absf(want - got)
					unit = "m"
					var rest: Transform3D = n.get_meta("drive_rest", n.transform)
					var side: Vector3 = (n.position - rest.origin) + rest.basis.y.normalized() * want
					gap = maxf(gap, side.length())
					if gap > 0.01:
						bad.append("%s %.3f m from where it should be" % [n.name, gap])
				elif key == "quarry_belt":
					gap = absf(angle_difference(want * TAU, got * TAU)) / TAU
					unit = "of a cycle"
					if got < 0.0 or gap > 0.002:
						bad.append("%s offset %.3f, %.3f wanted" % [n.name, got, want])
				else:
					gap = rad_to_deg(absf(angle_difference(want, got)))
					var rest: Transform3D = n.get_meta("drive_rest", n.transform)
					var moved: float = n.position.distance_to(rest.origin)
					if gap > 0.5 or moved > 0.001:
						bad.append("%s %.2f degrees from where it should be, its origin moved %.4f m" % [n.name, gap, moved])
				worst[key] = "%.3f %s" % [maxf(float(str(worst.get(key, "0")).get_slice(" ", 0)), gap), unit]
	var want_n := 0
	for sq: String in SCENE_PARTS:
		for k: String in SCENE_PARTS[sq]:
			want_n += int(SCENE_PARTS[sq][k])
	var ok := bad.is_empty() and counted == want_n and strays.is_empty()
	var what := "%d parts judged (%d wanted, each once: SCENE_PARTS), worst gap of each %s; held from outside the drive's square %s; by drive %s" % [counted, want_n, worst, strays, drives.map(func(d): return "%s %s" % [d.get_parent().name, (d.parts.keys().map(func(k): return "%s %d" % [k, d.parts[k].size()]))])]
	if not bad.is_empty():
		what += "; WRONG: " + "; ".join(bad)
	return {"ok": ok, "what": what}


## The record's open (true, false), or null with none.
func _record_open() -> Variant:
	var rec = (Net.shared.get("sluice_drive", {}) as Dictionary).get(ID)
	return bool(rec[0]) if rec is Array else null


func _rest_within(drive: Node3D, limit: float) -> float:
	var t0 := Time.get_ticks_msec()
	while (Time.get_ticks_msec() - t0) / 1000.0 < limit:
		var sp := await _speed(drive)
		if sp >= 0.0 and sp < 0.001:
			return (Time.get_ticks_msec() - t0) / 1000.0
	return -1.0


func _any_playing(list: Array) -> bool:
	for d in list:
		for p in [d.crusher, d.belt, d.winch]:
			if p != null and p.playing:
				return true
	return false


## The host's parts at the guest's wall-clock instant, against the guest's: the worst gap.
func _compare(peer: int, cr: Node3D, crane: Node3D, times: int) -> float:
	var worst := -1.0
	for i in times:
		var r: Dictionary = await _ask(peer, "angle", 5.0)
		if not r.has("quarry_flywheel") or not r.has("quarry_jib"):
			return INF
		var ago := Time.get_unix_time_from_system() - float(r["unix"])
		var st: Dictionary = main.sluice.drive_at(ID, main.sluice.drive_params(ID), main.sluice.clock() - ago)
		var run := float(st["run"])
		var gaps := {}
		var line: Array = []
		for key in ["quarry_flywheel", "quarry_jib", "quarry_jaw", "quarry_roller", "quarry_hook"]:
			if not r.has(key):
				gaps[key] = INF
				continue
			var d: Node3D = crane if key in ["quarry_jib", "quarry_hook"] else cr
			var host := _want(d, key, run)
			var g := float(r[key])
			if key == "quarry_hook":
				gaps[key] = absf(host - g) * 100.0         # (0.1 m allowed, read as 10)
				line.append("hook host %.2f m guest %.2f" % [host, g])
			elif key == "quarry_flywheel":
				# 540 degrees a second, so its gap is read as time: seconds of its turning at full speed,
				# then as the degrees a 30 rpm shaft would turn in that time (the mill check's measure,
				# 10 allowed = 0.056 s).
				gaps[key] = rad_to_deg(absf(angle_difference(host, g))) / (float(cr.flywheel_rpm) * 6.0) * 180.0
				line.append("flywheel host %.1f guest %.1f (%.0f ms)" % [rad_to_deg(host), rad_to_deg(g), gaps[key] / 0.18])
			else:
				gaps[key] = rad_to_deg(absf(angle_difference(host, g)))
				line.append("%s host %.1f guest %.1f" % [key.trim_prefix("quarry_"), rad_to_deg(host), rad_to_deg(g)])
		var gap: float = gaps.values().max()
		print("QUARRYDRIVE compare %d (%.3f s ago): %s; gap %.1f" % [i, ago, ", ".join(line), gap])
		worst = maxf(worst, gap)
		await _wait(0.3)
	return worst


func _start_guest() -> int:
	var had: Array = main.players.get_children().map(func(p): return int(p.peer_id))
	var port := Net.PORT
	var extra: Array = []
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = int(arg.get_slice("=", 1))
		elif arg.begins_with("--quarrydrive-break="):
			extra.append(arg)
	var args := PackedStringArray(["--headless", "--path", ProjectSettings.globalize_path("res://"), "--"])
	args.append_array(["--join=127.0.0.1", "--port=%d" % port, "--quarrydrive", "--bake-dir=quarrydrive_%d" % port])
	args.append_array(extra)
	var pid := OS.create_process(OS.get_executable_path(), args)
	print("QUARRYDRIVE guest started (process %d)" % pid)
	if pid > 0:
		pids.append(pid)
	var found := 0
	var t := 0.0
	while found == 0 and t < 120.0:
		for p in main.players.get_children():
			if not int(p.peer_id) in had:
				found = int(p.peer_id)
		await _wait(0.25)
		t += 0.25
	print("QUARRYDRIVE guest is peer %d after %.1f s" % [found, t])
	return found


func _ask(peer: int, step: String, limit: float) -> Dictionary:
	var key := "%d:%s" % [peer, step]
	said.erase(key)
	guest_step.rpc_id(peer, step)
	await _until(func(): return said.has(key), limit)
	if not said.has(key):
		print("QUARRYDRIVE no report from %d for '%s' in %.0f s" % [peer, step, limit])
	return said.get(key, {})


@rpc("authority", "call_remote", "reliable")
func guest_step(step: String) -> void:
	var r := {}
	match step:
		"ready":
			await _until(func(): return _crusher() != null and _crane() != null and _bench() != null, 95.0)
			if _crusher() != null and _crane() != null and _bench() != null:
				_apply_break(_crusher())
				await _until(func(): return main.trains.clock_known() and _crusher().parts.has("quarry_flywheel") and _crane().parts.has("quarry_jib"), 30.0)
				await _wait(1.2)
				var held := _scene_report({"crusher": _crusher(), "crane": _crane(), "bench": _bench()})
				r = {"ok": held["ok"] and int(held["shared"]) == 0, "what": "%s; held by two drives %d" % [held["what"], held["shared"]], "clock": main.trains.clock_known(), "rtt": main.trains.clock_rtt}
		"angle":
			var cr := _crusher()
			var crane := _crane()
			if cr != null and crane != null and cr.parts.has("quarry_flywheel") and crane.parts.has("quarry_jib"):
				await get_tree().process_frame
				r = {"unix": Time.get_unix_time_from_system()}
				for d in [cr, crane]:
					for key: String in d.parts:
						if key != "quarry_belt" and not (d.parts[key] as Array).is_empty() and is_instance_valid(d.parts[key][0]):
							r[key] = _got(key, d.parts[key][0])
	guest_says.rpc_id(1, step, r)


@rpc("any_peer", "call_remote", "reliable")
func guest_says(step: String, report: Dictionary) -> void:
	if multiplayer.is_server():
		said["%d:%s" % [multiplayer.get_remote_sender_id(), step]] = report


func _guest() -> void:
	get_tree().create_timer(330.0).timeout.connect(func(): get_tree().quit())
	while true:
		await _wait(0.5)
		if main.in_game and (multiplayer.multiplayer_peer == null or multiplayer.multiplayer_peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
	get_tree().quit()


# --- both ---

## The drive standing in a block of this kind (the crusher's has a crusher sound named, the crane's
## a winch, the bench's a belt alone).
func _crusher() -> Node3D:
	return _drive_with(func(n): return str(n.crusher_sound) != "")


func _crane() -> Node3D:
	return _drive_with(func(n): return str(n.winch_sound) != "")


func _bench() -> Node3D:
	return _drive_with(func(n): return str(n.belt_sound) != "" and str(n.crusher_sound) == "")


func _squares() -> Dictionary:
	var out := {}
	for pair in [["crusher", _crusher()], ["crane", _crane()], ["bench", _bench()]]:
		if pair[1] != null:
			out[pair[0]] = (pair[1] as Node).get_parent()
	return out


func _drive_with(test: Callable) -> Node3D:
	for n in get_tree().get_nodes_in_group("quarry_drives"):
		if is_instance_valid(n) and n.is_inside_tree() and str(n.id) == ID and test.call(n):
			return n
	return null


## How far the flywheel turns in 0.1 s, as rad/s, read from its node.
func _speed(drive: Node3D) -> float:
	var list: Array = drive.parts.get("quarry_flywheel", [])
	if list.is_empty():
		return -1.0
	var n: Node3D = list[0]
	var a0 := _node_angle(n, Vector3.RIGHT)
	var t0 := Time.get_ticks_usec()
	await _wait(0.1)
	return absf(angle_difference(a0, _node_angle(n, Vector3.RIGHT))) / maxf(0.001, (Time.get_ticks_usec() - t0) / 1000000.0)


## A part's angle about its axis from where it stood at first (the drive keeps that, drive_rest).
func _node_angle(n: Node3D, axis: Vector3) -> float:
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	var rel: Basis = rest.basis.inverse() * n.basis
	var q := rel.get_rotation_quaternion()
	var a := q.get_angle()
	if q.get_axis().dot(axis.normalized()) < 0.0:
		a = -a
	return fposmod(a, TAU)


func _offset_of(n: Node3D) -> float:
	var rest: Transform3D = n.get_meta("drive_rest", n.transform)
	return n.position.distance_to(rest.origin)


func _offset(drive: Node3D, key: String) -> float:
	var list: Array = drive.parts.get(key, [])
	if list.is_empty():
		return -1.0
	return _offset_of(list[0])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _until(cond: Callable, limit: float) -> void:
	var t := 0.0
	while not cond.call() and t < limit:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": quarrydrive, ", what)


var _ended := false

func _end() -> void:
	if _ended:
		return
	_ended = true
	if checks != CHECKS:
		failed += 1
		print("CHECK FAIL: quarrydrive, %d verdicts, %d expected (a step did not run)" % [checks, CHECKS])
	print("QUARRYDRIVE: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	await _wait(0.5)
	for pid in pids:
		OS.kill(pid)
	get_tree().quit(1 if failed else 0)
