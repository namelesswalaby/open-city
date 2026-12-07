extends Node
## Development tool: car damage against the bar, every class of car (pool P67). Each class
## (a saloon, a pickup, a van, the army truck, a motorcycle) is run at 10, 20 and 40 m/s into
## a wall, into a parked saloon side on, and into a post (the game's lamp post: a 0.22 m box,
## 5.2 m tall, core/square.gd _stand_lamps), on a floor of its own high over the map. Each crash
## is measured two seconds after the touch: the harm, the dents (marks), the doors and the
## bonnet, the parts lost, the smoke, the fire and the wreck. The cars are left where they
## stopped until every fire is out, and then a guest's picture of every one is set beside the
## host's: the parts still on, the dents and cracks shown, the smoke, the fire, the wreck.
##     host:  -- --host --crashclasses --port=N
##     guest: -- --join=127.0.0.1 --crashclasses=guest --port=N     (within 40 s of the host)
##     ... --crashclasses-only=sedan,van    only those classes (their file names)
##     ... --crashclasses-break=post        the post is not solid: P3 must FAIL
## Verdicts, for each class:
##   C1 into a wall the harm grows with speed (10 < 20 < 40), and so into a post;
##   C2 at 10 m/s into a wall it is marked (a dent or a part gone, the body or the bumper),
##      not wrecked; at 40 m/s it is a wreck (or, for a class with 1000 health or more, it
##      has lost at least a quarter of it);
##   C3 a car with doors and a bonnet: at 20 m/s into a wall the bonnet is dented or gone and
##      the doors are not lost (a wall hit nose first does not take doors off);
##   C4 a car with a bonnet that is wrecked burns (fire 1) and then is burnt out (2);
##   P3 a post stops a car: at 20 m/s into one it takes at least half the harm of a wall
##      at 20 (a post that is not solid, or that the car slides past, does not);
##   R1 the saloon rammed side on: its doors on the struck side dented at 20 m/s, and at 40
##      m/s a door or wheel of that side off or crumpled;
##   G1 (with a guest) the guest shows every car as the host does: parts on, dents, cracks,
##      smoke, fire, wreck. Without a guest G1 fails.
## Ends with CRASHCLASSES: PASS or FAIL, after a table of what was measured.

const FLOOR := 700.0
const SPEEDS := [10.0, 20.0, 40.0]
const TARGETS := ["wall", "car", "post"]
const CLASSES := ["sedan", "pickup", "van", "army_truck", "motorcycle"]

var main: Node
var failed := 0
var rows: Array = []
var cars: Array = []              # [label, car] left on the floor for the guest's look
var set_down: Array = []         # cars harmed by being set down from 0.6 m, before they were driven
var guest := 0
var guest_seen: Dictionary = {}   # the guest's last report: car name -> its picture
var _break := ""


func run(m: Node, mode: String) -> void:
	main = m
	name = "CrashClasses"        # (the same path on both copies, for the guest's report)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crashclasses-break="):
			_break = a.get_slice("=", 1)
	if mode == "guest":
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var me: Node3D = main.local_player()
	_slab(Vector3(0, FLOOR - 0.5, 0), Vector3(440, 1, 440))
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(-210, FLOOR + 0.1, -210)
	var classes: Array = CLASSES.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--crashclasses-only="):
			classes = Array(a.get_slice("=", 1).split(",", false))
	# The guest: wait for one to join (up to 40 s); G1 fails without one.
	var waited := 0.0
	while guest == 0 and waited < 40.0:
		for p in main.players.get_children():
			if int(p.get("peer_id")) > 1:
				guest = int(p.get("peer_id"))
		await _wait(0.5)
		waited += 0.5
	print("CRASHCLASSES a guest %s after %.1f s" % ["joined (%d)" % guest if guest else "did not join", waited])
	await _wait(2.0 if guest else 0.0)

	var res := {}
	var i := 0
	for cls in classes:
		for what in TARGETS:
			for v in SPEEDS:
				var at := Vector3(-190 + (i % 9) * 46.0, FLOOR, -190 + int(i / 9) * 62.0)
				res["%s %s %d" % [cls, what, int(v)]] = await _crash(cls, what, v, at)
				i += 1
	print("CRASHCLASSES %-20s %6s %6s %-24s %-28s %5s %5s %5s  %s" % ["crash", "harm", "health", "dents", "doors / bonnet", "smoke", "wreck", "fire", "parts lost"])
	for line in rows:
		print("CRASHCLASSES " + line)

	for cls in classes:
		var w: Array = [res["%s wall 10" % cls], res["%s wall 20" % cls], res["%s wall 40" % cls]]
		var p: Array = [res["%s post 10" % cls], res["%s post 20" % cls], res["%s post 40" % cls]]
		_say(w[0]["harm"] < w[1]["harm"] and w[1]["harm"] < w[2]["harm"] and p[0]["harm"] <= p[1]["harm"] and p[1]["harm"] < p[2]["harm"],
			"C1 %s: the harm grows with speed, into a wall %.0f, %.0f, %.0f; into a post %.0f, %.0f, %.0f" % [cls, w[0]["harm"], w[1]["harm"], w[2]["harm"], p[0]["harm"], p[1]["harm"], p[2]["harm"]])
		var tough: bool = w[2]["full"] >= 1000.0
		_say(not w[0]["wrecked"] and (w[0]["dents"] > 0 or w[0]["lost"].size() > 0) and (w[2]["wrecked"] or (tough and w[2]["harm"] >= 0.25 * w[2]["full"])),
			"C2 %s: at 10 m/s into a wall marked (%d dents, lost %s), not wrecked; at 40 m/s wrecked %s (harm %.0f of %.0f health)" % [cls, w[0]["dents"], w[0]["lost"], w[2]["wrecked"], w[2]["harm"], w[2]["full"]])
		if w[1]["has_bonnet"]:
			_say(w[1]["bonnet"] != "" and w[1]["doors_lost"] == 0, "C3 %s: at 20 m/s into a wall the bonnet is %s, %d doors lost" % [cls, w[1]["bonnet"] if w[1]["bonnet"] != "" else "untouched", w[1]["doors_lost"]])
			var wrecks: Array = []
			var burnt := true
			for r in [w[2], p[2], res["%s car 40" % cls]]:
				if r["wrecked"]:
					wrecks.append(r["fire_seen"])
					burnt = burnt and r["fire_seen"] == [1, 2]
			_say(burnt, "C4 %s: every wreck burns and burns out: fire seen %s" % [cls, wrecks])
		_say(p[1]["harm"] >= 0.5 * w[1]["harm"], "P3 %s: a post at 20 m/s stops it as a wall nearly does: harm %.0f against %.0f" % [cls, p[1]["harm"], w[1]["harm"]])
	_say(set_down.is_empty(), "S1 a car set down from 0.6 m takes no harm: %s" % ("none did" if set_down.is_empty() else str(set_down.slice(0, 4))))
	if classes.has("sedan"):
		var r20: Dictionary = res["sedan car 20"]
		var r40: Dictionary = res["sedan car 40"]
		_say(r20["struck_doors_dented"] >= 1 and r40["struck_side_off_or_crumpled"] >= 1,
			"R1 the saloon rammed side on: struck-side doors dented at 20 m/s (%d), a door or wheel off or crumpled at 40 (%d)" % [r20["struck_doors_dented"], r40["struck_side_off_or_crumpled"]])

	# Every fire out, then the guest's picture beside the host's.
	await _wait(9.0)
	var host_pics := {}
	for entry in cars:
		if is_instance_valid(entry[1]):
			host_pics[str(entry[1].name)] = _picture(entry[1], true)
	var same := 0
	var differ: Array = []
	var tries := 0
	while tries < 10:
		await _wait(1.0)
		tries += 1
		same = 0
		differ = []
		for nm in host_pics:
			if guest_seen.get(nm, "") == host_pics[nm]:
				same += 1
			else:
				differ.append(nm)
		if differ.is_empty():
			break
	for nm in differ.slice(0, 4):
		print("CRASHCLASSES guest differs on %s:\n    host  %s\n    guest %s" % [_label(nm), host_pics[nm], guest_seen.get(nm, "(not seen)")])
	_say(guest != 0 and differ.is_empty() and same > 0, "G1 the guest shows every car as the host does: %d of %d the same" % [same, host_pics.size()])
	print("CRASHCLASSES: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _label(nm: String) -> String:
	for entry in cars:
		if is_instance_valid(entry[1]) and str(entry[1].name) == nm:
			return "%s (%s)" % [entry[0], nm]
	return nm


## One crash in its own lane: the car starts 14 m back, is held at `speed` until it touches,
## then left alone; measured two seconds on, and watched for fire for nine more.
func _crash(cls: String, what: String, speed: float, at: Vector3) -> Dictionary:
	var target: Node3D = null
	var hit_z := at.z + 16.0
	if what == "wall":
		target = _slab(Vector3(at.x, FLOOR + 1.5, hit_z + 0.5), Vector3(8, 3, 1))
	elif what == "post":
		target = _slab(Vector3(at.x, FLOOR + 2.6, hit_z + 0.11), Vector3(0.22, 5.2, 0.22))
		if _break == "post":
			target.collision_layer = 0
	else:
		target = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(at.x, FLOOR + 0.6, hit_z + 1.0)), "transient": true})
	var car: Node3D = main.spawn_entity({"id": "base:" + cls, "xform": Transform3D(Basis(), Vector3(at.x, FLOOR + 0.6, at.z)), "transient": true})
	await _wait(1.2)
	var full: float = car.health
	if car.full_health - car.health > 0.0 or car.marks != "":
		set_down.append("%s %s %d: %.1f harm, marks '%s'" % [cls, what, int(speed), car.full_health - car.health, car.marks])
	var struck_full: float = float(target.health) if what == "car" else 0.0
	var held := 0.0
	while held < 4.0:
		await get_tree().physics_frame
		held += 1.0 / Engine.physics_ticks_per_second
		if car.global_position.z + car.body_size.z * 0.5 + speed / Engine.physics_ticks_per_second > hit_z - 0.05:      # (it touches within the next step: let go, so the blow is the game's own)
			break
		car.linear_velocity = Vector3(0, car.linear_velocity.y, speed)
		if not car.bike.is_empty():
			car.angular_velocity = Vector3.ZERO
	var fire_seen: Array = []
	var t := 0.0
	var r := {}
	var why := OS.get_cmdline_user_args().has("--crashclasses-why")
	var step := 0
	while t < 11.0:
		await get_tree().physics_frame
		t += 1.0 / Engine.physics_ticks_per_second
		step += 1
		if why and step <= 14:
			print("CRASHCLASSES why %s %s %d step %d: front %.2f to the face, speed %.1f, bumped %d, touch_from %s, health %.0f" % [cls, what, int(speed), step, car.global_position.z + car.body_size.z * 0.5 - hit_z, car.linear_velocity.length(), car._bumped, car._touch_from, car.health])
		if car.fire > 0 and not fire_seen.has(car.fire):
			fire_seen.append(car.fire)
		if r.is_empty() and t >= 2.0:
			r = _measure(car, full)
		if t >= 2.0 and (not car.wrecked or car.fire == 2 or not car.burns):
			break
	r["fire_seen"] = fire_seen
	if what == "car":
		var struck_dented := 0
		var struck_off := 0
		var marks: String = target.marks
		var facing: Vector3 = target.global_basis.inverse() * Vector3(0, 0, -1)       # towards the hitter, in the struck car's space
		var side := "_l" if facing.x > 0.0 else "_r"
		var side_parts: Array = ["door_f", "door_r", "wheel_f", "wheel_r"]
		for base in side_parts:
			var part: String = base + side.substr(1)
			if (base.begins_with("door")) and (marks.contains(part + ":1") or marks.contains(part + ":2")):
				struck_dented += 1
			if target.lost.contains(part) or marks.contains(part + ":2"):
				struck_off += 1
		r["struck_doors_dented"] = struck_dented
		r["struck_side_off_or_crumpled"] = struck_off
		r["struck"] = "struck %.0f harm, marks %s, lost %s" % [struck_full - target.health, marks if marks != "" else "-", target.lost if target.lost != "" else "-"]
	var label := "%s %s %d" % [cls, what, int(speed)]
	rows.append("%-20s %6.0f %6.0f %-24s %-28s %5d %5s %5s  %s%s" % [label, r["harm"], car.health, r["marks_short"], "%d lost, %s" % [r["doors_lost"], r["bonnet"] if r["bonnet"] != "" else "bonnet -"] if r["has_bonnet"] else "-",
		r["smoke"], r["wrecked"], str(fire_seen), car.lost if car.lost != "" else "-", ("  / " + r["struck"]) if r.has("struck") else ""])
	cars.append([label, car])
	if target is RigidBody3D:
		cars.append([label + " (struck)", target])
	return r


func _measure(car: Node3D, full: float) -> Dictionary:
	var marks: String = car.marks
	var lost: Array = car.lost.split(",", false)
	var dents := 0
	var short: Array = []
	for e in marks.split(",", false):
		var stage := e.get_slice(":", 1)
		if stage == "1" or stage == "2":
			dents += 1
		short.append(e.replace("windscreen", "ws").replace("headlight", "hl").replace("bumper", "bp"))
	var doors_lost := 0
	for p in lost:
		if p.begins_with("door"):
			doors_lost += 1
	var specs: Dictionary = car.figure.def.get("parts", {}) if car.figure else {}
	var bonnet := ""
	if lost.has("bonnet"):
		bonnet = "bonnet off"
	elif marks.contains("bonnet:2"):
		bonnet = "bonnet crumpled"
	elif marks.contains("bonnet:1"):
		bonnet = "bonnet dented"
	return {"harm": full - car.health, "full": full, "lost": lost, "dents": dents, "marks_short": ",".join(short) if short.size() else "-",
		"doors_lost": doors_lost, "bonnet": bonnet, "has_bonnet": specs.has("bonnet"), "smoke": car.smoke, "wrecked": car.wrecked, "fire": car.fire}


## What a copy shows of a car: the parts still on, the dents and cracks shown, the smoke, the
## fire, the wreck. On the host, the shared values too (`host`).
func _picture(car: Node3D, host: bool) -> String:
	var fig = car.figure
	var on: Array = fig.parts.keys() if fig else []
	on.sort()
	var dents: Array = []
	if fig:
		for k in fig.dented:
			dents.append("%s:%d" % [k, int(fig.dented[k])])
		for k in fig.cracked:
			dents.append(str(k) + ":c")
	dents.sort()
	return "on=%s dents=%s smoke=%d fire=%d wreck=%s marks=%s" % [",".join(on), ",".join(dents), car._smoke_shown, car._fire_shown, car._wreck_shown, car.marks if host else car._marks_shown]


# --- the guest's half: report what it shows, until the host goes ---

func _guest_half() -> void:
	var waited := 0.0
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
		waited += 1.0 / Engine.physics_ticks_per_second
	print("CRASHCLASSES guest: in the game after %.1f s" % waited)
	while multiplayer.has_multiplayer_peer() and multiplayer.get_peers().has(1):
		await _wait(1.0)
		var seen := {}
		for body in get_tree().get_nodes_in_group("vehicles"):
			if body.global_position.y > FLOOR - 20.0 and body.get("figure") != null:
				seen[str(body.name)] = _picture(body, false)
		report.rpc_id(1, seen)
	print("CRASHCLASSES guest: done")
	get_tree().quit()


@rpc("any_peer", "reliable")
func report(seen: Dictionary) -> void:
	if multiplayer.is_server():
		guest_seen = seen


func _slab(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var looks := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	looks.mesh = mesh
	looks.material_override = preload("res://core/look.gd").mat("#6b6b60")
	body.add_child(looks)
	main.add_child(body)
	body.global_position = center
	return body


func _say(ok: bool, what: String) -> void:
	print("CRASHCLASSES %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
