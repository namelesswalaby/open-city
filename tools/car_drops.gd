extends Node
## Development tool: are cars tough enough (item 176; walaby, 2026-12-07: "Cars should be a little
## tougher. Dropping off of a curb caused damage that totaled the car"). Each land vehicle is driven
## off a 0.15 m kerb, a 0.5 m step, a 1.5 m drop and a 4 m drop at 5, 15 and 30 m/s, up a 0.15 m kerb
## and over a speed bump at the same speeds, and into a wall at 5, 15 and 30 m/s, and its harm is
## written down. All the lanes of one vehicle run side by side on decks of this test's own, 400 m
## over the start (no map in the way, nothing of the map's moving about), one vehicle after another.
##     -- --host --cardrops --port=N
##     ... --cardrops-only=sedan,van       only those vehicles (their file names)
##     ... --cardrops-why                  each blow measured (its ground and side parts, m/s) and the harm after it
##     ... --cardrops-trace=drop4@30       every step of that lane's car for 2 s after the let-go
##     ... --crash-any-contact             the old measure (any touch, any direction): D1 must FAIL
## Each car is held to its lane at its speed until its front is at the edge (or the wall), then let
## go, so what follows is the game's own; it is measured three seconds later.
## Verdicts:
##   K1 every car left its edge (or struck its wall) within 15% of the speed named;
##   D1 a kerb, a step, a kerb driven up and a speed bump cost nothing, at every speed;
##   D2 a 1.5 m drop costs at most scratches: under 3% of the vehicle's health, never a part lost;
##   D3 a 4 m drop at 15 and 30 m/s does real damage: a part dented or lost, or at least 3% of its
##      health or 15, whichever is less (the bar: a big fall hurts; 3% of the army truck's 1200 is 36), and no more than a
##      30 m/s wall;
##   W1 into a wall the harm grows with speed (5 <= 15 < 30) and 30 m/s costs at least 15%.
## A bike is judged on D1 and D2 by the harm it had when it fell over, if it did (a note lists
## them: falling over is the balance's fault); the 4 m drop at 5 m/s, where the car tips over the
## edge and slides down the face nose first, is listed, not judged.
## Ends with CARDROPS: PASS or FAIL, after the table.

const CLASSES := ["sedan", "police_car", "pickup", "van", "ambulance", "police_van", "army_truck", "fire_engine", "motorcycle", "dirtbike"]
const SPEEDS := [5.0, 15.0, 30.0]
const DROPS := {"kerb": 0.15, "step": 0.5, "drop1.5": 1.5, "drop4": 4.0}
const LANE_GAP := 64.0
const ACCEL := 15.0             # m/s2 on the run-up
const AFTER := 3.0              # seconds from the let-go to the measure
const UP := 400.0               # the decks' height over the ground at the start

var main: Node
var failed := 0
var rows: Array = []
var results: Dictionary = {}    # class -> {case label -> {harm, full, lost, speed}}
var _made: Array = []


func run(m: Node) -> void:
	main = m
	while main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police", "base:bleeding"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	var me: Node3D = main.local_player()
	var base: Vector3 = me.global_position
	base.y = main.city.height(base.x, base.z) + UP
	var classes: Array = CLASSES.duplicate()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cardrops-only="):
			classes = Array(a.get_slice("=", 1).split(",", false))
	print("CARDROPS decks at %s; %s" % [base, "the old measure (--crash-any-contact)" if OS.get_cmdline_user_args().has("--crash-any-contact") else "the game's measure"])
	for cls in classes:
		await _course(cls, base)
	_verdicts()
	print("CARDROPS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


## The lanes: [label, kind, height, speed].
func _lanes() -> Array:
	var out: Array = []
	for d in DROPS:
		for v in SPEEDS:
			out.append(["%s %d" % [d, int(v)], "drop", DROPS[d], v])
	for v in SPEEDS:
		out.append(["kerb_up %d" % int(v), "up", 0.15, v])
	for v in SPEEDS:
		out.append(["bump %d" % int(v), "bump", 0.12, v])
	for v in SPEEDS:
		out.append(["wall %d" % int(v), "wall", 0.0, v])
	return out


func _course(cls: String, base: Vector3) -> void:
	var lanes := _lanes()
	var cars: Array = []
	var tps := float(Engine.physics_ticks_per_second)
	for i in lanes.size():
		var lane: Array = lanes[i]
		var z: float = base.z + i * LANE_GAP + (60.0 if lane[1] == "wall" else 0.0)    # (a wreck that bursts is kept away from the rest)
		var h: float = lane[2]
		var v: float = lane[3]
		var x0: float = base.x
		var top: float = base.y + (h if lane[1] == "drop" else 0.0)                    # where the run-up is
		var run_len: float = v * v / (2.0 * ACCEL) + v * 0.6 + 12.0
		_slab(Vector3(x0 - run_len * 0.5 - 5.0, top - 0.5, z), Vector3(run_len + 10.0, 1.0, 60.0))
		match lane[1]:
			"drop":
				_slab(Vector3(x0 + 90.0, base.y - 0.5, z), Vector3(180.0, 1.0, 60.0))
			"up":
				_slab(Vector3(x0 + 90.0, base.y + h - 0.5, z), Vector3(180.0, 1.0, 60.0))
			"bump":
				_slab(Vector3(x0 + 90.0, base.y - 0.5, z), Vector3(180.0, 1.0, 60.0))
				_slab(Vector3(x0 + 0.3, base.y + h * 0.5, z), Vector3(0.6, h, 60.0))
			"wall":
				_slab(Vector3(x0 + 0.5, base.y + 1.5, z), Vector3(1.0, 3.0, 60.0))
		var car: Node3D = main.spawn_entity({"id": "base:" + cls, "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(x0 - run_len, top + 0.6, z)), "transient": true})
		_made.append(car)
		cars.append({"car": car, "lane": lane, "v": 0.0, "go": false, "edge": x0 - (0.0 if lane[1] != "bump" else 2.0), "t": 0.0, "speed": 0.0})
	var me: Node3D = main.local_player()
	me.global_position = Vector3(base.x, base.y + 3.0, base.z - 20.0)     # (the onlooker stands on nothing at the deck's side: kept there)
	var t := 0.0
	while t < 1.4:                 # set down and settled (core/vehicle.gd SETTLE_STEPS)
		await get_tree().physics_frame
		t += 1.0 / tps
		_hold(me, base)
	var full: Dictionary = {}
	for c in cars:
		full[c["car"]] = c["car"].health
	var done := false
	var held := 0.0
	var why := OS.get_cmdline_user_args().has("--cardrops-why")
	var trace := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--cardrops-trace="):
			trace = a.get_slice("=", 1).replace("@", " ")
	while not done and held < 30.0:
		await get_tree().physics_frame
		held += 1.0 / tps
		_hold(me, base)
		done = true
		for c in cars:
			var car: Node3D = c["car"]
			if not is_instance_valid(car):
				continue
			if c["go"]:
				c["t"] += 1.0 / tps
				c["low"] = minf(c.get("low", 0.0), car.linear_velocity.y)
				if trace != "" and c["lane"][0] == trace and c["t"] < 2.0:
					var st := PhysicsServer3D.body_get_direct_state(car.get_rid())
					var won := 0
					for w in car._rear + car._steered:
						won += 1 if w.is_in_contact() else 0
					print("CARDROPS trace %.2f vy %.2f wheels %d touches %d air_low %.2f run %d bumped %d land %.2f hp %.0f" % [c["t"], car.linear_velocity.y, won, st.get_contact_count() if st else -1, car._air_low, car._land_run, car._bumped, car._land_speed, car.health])
				if not c.has("fell") and car.global_basis.y.y < 0.5:
					c["fell"] = full[car] - car.health     # (the harm it had when it went over)
				if why and car.last_blow != c.get("lb", {}):
					c["lb"] = car.last_blow
					if not c.has("blows"):
						c["blows"] = []
					c["blows"].append("t%.2f vy%.1f low%.1f g%.1f s%.1f n%d hp%.0f" % [c["t"], car.linear_velocity.y, c.get("low", 0.0), car.last_blow["ground"], car.last_blow["side"], car.last_blow["normals"], car.health])
				done = done and c["t"] >= AFTER
				continue
			done = false
			var front: float = car.global_position.x + car.body_size.z * 0.5
			if front + c["v"] / tps > c["edge"] - 0.05:
				c["go"] = true
				c["speed"] = car.linear_velocity.x
				continue
			c["v"] = minf(c["lane"][3], c["v"] + ACCEL / tps)
			car.linear_velocity = Vector3(c["v"], car.linear_velocity.y, 0)
			if not car.bike.is_empty():
				car.angular_velocity = Vector3.ZERO
	var r: Dictionary = {}
	var line := "%-11s" % cls
	for c in cars:
		var car: Node3D = c["car"]
		var lane: Array = c["lane"]
		var harm: float = (full[car] - car.health) if is_instance_valid(car) else INF
		r[lane[0]] = {"harm": harm, "full": full[car] if full.has(car) else 1.0, "lost": car.lost if is_instance_valid(car) else "all", "speed": c["speed"], "go": c["go"], "flipped": is_instance_valid(car) and car.global_basis.y.y < 0.3, "fell": c.get("fell", -1.0), "marks": str(car.marks) if is_instance_valid(car) else "", "bike": is_instance_valid(car) and not car.bike.is_empty()}
		line += " %s=%.0f%s" % [lane[0].replace(" ", "@"), harm, "^" if r[lane[0]]["flipped"] else ""]
		if why and is_instance_valid(car):
			var st := PhysicsServer3D.body_get_direct_state(car.get_rid())
			var ns: Array = []
			for k in (st.get_contact_count() if st else 0):
				ns.append(st.get_contact_local_normal(k).snapped(Vector3.ONE * 0.01))
			print("CARDROPS why %s %s: up %s, touching normals now %s" % [cls, lane[0], car.global_basis.y.snapped(Vector3.ONE * 0.01), ns.slice(0, 4)])
			print("CARDROPS why %s %s: harm %.0f, last blow %s, blows %s" % [cls, lane[0], harm, car.get("last_blow"), c.get("blows", [])])
	results[cls] = r
	rows.append(line)
	print("CARDROPS " + line)
	for car in _made:
		if is_instance_valid(car):
			car.queue_free()
	_made.clear()
	for n in get_children():
		n.queue_free()
	await _wait(0.5)


func _hold(me: Node3D, base: Vector3) -> void:
	me.velocity = Vector3.ZERO
	me.global_position = Vector3(base.x, base.y + 3.0, base.z - 20.0)


func _verdicts() -> void:
	var slow: Array = []
	var d1: Array = []
	var d2: Array = []
	var d3: Array = []
	var w1: Array = []
	var fell: Array = []
	var tipped: Array = []
	var seen4: Array = []
	for cls in results:
		var r: Dictionary = results[cls]
		for label in r:
			var e: Dictionary = r[label]
			var want := float(label.get_slice(" ", 1))
			if not e["go"] or absf(e["speed"] - want) > 0.15 * want:
				slow.append("%s %s: %s" % [cls, label, "never let go" if not e["go"] else "%.1f m/s" % e["speed"]])
			var share: float = e["harm"] / maxf(1.0, e["full"])
			if e["bike"] and e["fell"] >= 0.0 and not label.begins_with("wall") and not label.begins_with("drop4"):
				fell.append("%s %s: %.0f harm when it went over, %.0f after" % [cls, label, e["fell"], e["harm"]])
				e = e.duplicate()
				e["harm"] = e["fell"]                  # (what the bump itself cost: the fall is B1's)
				e["lost"] = ""
				share = e["harm"] / maxf(1.0, e["full"])
			if label == "drop4 5":
				tipped.append("%s %.0f" % [cls, e["harm"]])
				continue
			if label.begins_with("kerb") or label.begins_with("step") or label.begins_with("bump"):
				if e["harm"] > 0.0:
					d1.append("%s %s: %.0f of %.0f" % [cls, label, e["harm"], e["full"]])
			elif label.begins_with("drop1.5"):
				if share >= 0.03 or e["lost"] != "":
					d2.append("%s %s: %.0f of %.0f%s" % [cls, label, e["harm"], e["full"], ", lost " + e["lost"] if e["lost"] != "" else ""])
			elif label.begins_with("drop4"):
				var marked: bool = e["marks"] != "" or e["lost"] != ""
				seen4.append("%s %s: %.0f of %.0f, marks '%s', lost '%s'" % [cls, label, e["harm"], e["full"], e["marks"], e["lost"]])
				if (e["harm"] < minf(15.0, 0.03 * e["full"]) and not marked) or e["harm"] > r["wall 30"]["harm"]:
					d3.append("%s %s: %.0f of %.0f (wall 30: %.0f)" % [cls, label, e["harm"], e["full"], r["wall 30"]["harm"]])
		var w5: float = r["wall 5"]["harm"]
		var w15: float = r["wall 15"]["harm"]
		var w30: float = r["wall 30"]["harm"]
		if not (w5 <= w15 and w15 < w30) or w30 < 0.15 * r["wall 30"]["full"]:
			w1.append("%s: %.0f, %.0f, %.0f of %.0f" % [cls, w5, w15, w30, r["wall 30"]["full"]])
	_say(slow.is_empty(), "K1 every car left its edge or struck its wall at the speed named%s" % _list(slow))
	_say(d1.is_empty(), "D1 a kerb, a step, a kerb driven up and a speed bump cost nothing%s" % _list(d1))
	_say(d2.is_empty(), "D2 a 1.5 m drop costs at most scratches (under 3%%, no part lost)%s" % _list(d2))
	_say(d3.is_empty(), "D3 a 4 m drop does real damage (a part dented or lost, or 3%% or 15, the less; no more than a 30 m/s wall)%s" % _list(d3))
	print("CARDROPS note: B1 bikes that fell over after a bump or a drop (counted against D1 and D2 only up to the fall; the fall is the balance's, not the damage rule's): %s" % ("none" if fell.is_empty() else "; ".join(fell)))
	print("CARDROPS note: a 4 m drop at 15 and 30 m/s did: %s" % "; ".join(seen4))
	print("CARDROPS note: a 4 m drop at 5 m/s tips the car over the edge and it slides nose first down the face; not judged (falls short of the bar: it should hurt): %s" % ", ".join(tipped))
	_say(w1.is_empty(), "W1 into a wall the harm grows with speed, 30 m/s costs 15%% or more%s" % _list(w1))


func _list(a: Array) -> String:
	return "" if a.is_empty() else ": " + "; ".join(a.slice(0, 12)) + (" (and %d more)" % (a.size() - 12) if a.size() > 12 else "")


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
	add_child(body)
	body.global_position = center
	return body


func _say(ok: bool, what: String) -> void:
	print("CARDROPS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
