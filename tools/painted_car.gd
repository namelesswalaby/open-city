extends Node
## Check (item 833): the game can draw a painted car. The sample, models/sedan_painted.glb (art/sedan_painted.py
## on oxgate/car-sedan), holds body, roof and bare trim in one surface, role "paint": a corner's alpha 1 takes the
## car's body colour, 0.5 its roof colour, 0 none (core/look.gd, PAINT_MASK_ALBEDO). The saloon's figure wears it
## now; this check still makes its own definitions from the saloon's and the police car's, and one with the old
## models/sedan.glb to hold them against, and spawns them:
##     -- --host --paintedcar [--paintmask-break]
##   P1 three cars, red, blue and two-tone (the police car's navy body, white roof): the paint material draws by
##      the mask, its body colour, roof colour and bare white the right ones; each corner of the shell tallied by
##      the colour it takes (body, roof, bare; set, not drawn: headless draws no pixels)
##   P2 surfaces: the painted car 24, the old saloon 49
##   P3 every other car's figure: no material of theirs draws by the mask (counted)
##   P4 on the painted car: the doors open, glass breaks, a panel dents, a door comes off, the lamps
##      have their cones, the paint goes glossy in the wet (CarLights holds its material)
##   P5 a wreck: the two-tone car's body, roof and bare trim all go to soot (the white roof too)
## --paintmask-break ignores the mask (the body colour everywhere, as before item 833): P1 and P5 must FAIL.
## Ends PAINTEDCAR: PASS or FAIL.

const PAINTED_FIG := "base:sedan_painted_test"
const SEDAN := "base:sedan_painted_test"
const POLICE := "base:police_painted_test"
const OLD := "base:sedan_old_test"
const RED := Color("#c0392b")
const BLUE := Color("#2050c0")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	# The test definitions: the saloon's and the police car's, with the painted model as their figure.
	var figs: Dictionary = Mods.data("figures")
	var fig_def: Dictionary = (figs.get("base:sedan", {}) as Dictionary).duplicate(true)
	fig_def["model"] = "models/sedan_painted.glb"
	figs[PAINTED_FIG] = fig_def
	var old_fig: Dictionary = fig_def.duplicate(true)
	old_fig["model"] = "models/sedan.glb"
	old_fig.erase("one_body")
	figs[OLD] = old_fig
	var old_def: Dictionary = (Mods.defs.get("base:sedan", {}) as Dictionary).duplicate(true)
	old_def["figure"] = OLD
	Mods.defs[OLD] = old_def
	for pair in [[SEDAN, "base:sedan"], [POLICE, "base:police_car"]]:
		var d: Dictionary = (Mods.defs.get(pair[1], {}) as Dictionary).duplicate(true)
		d["figure"] = PAINTED_FIG
		Mods.defs[pair[0]] = d
	_check("the test figure is registered (%s)" % Mods.data("figures").has(PAINTED_FIG), Mods.data("figures").has(PAINTED_FIG))
	var me: Node3D = main.local_player()
	var home := me.global_position
	for body in get_tree().current_scene.find_children("*", "VehicleBody3D", true, false):
		if body.global_position.distance_to(home) < 40.0:
			body.queue_free()
	await _wait(0.3)
	var red: Node = _spawn(SEDAN, home + Vector3(7, 0, 0), "#c0392b")
	var blue: Node = _spawn(SEDAN, home + Vector3(7, 0, 7), "#2050c0")
	var two: Node = _spawn(POLICE, home + Vector3(-7, 0, 0), "")
	var old: Node = _spawn(OLD, home + Vector3(-7, 0, 7), "#c0392b")
	await _wait(1.5)
	var pol: Dictionary = Mods.defs[POLICE]
	var navy := Color(str(pol.get("color", "#1f2a44")))
	var white := Color(str(pol.get("roof_color", "#e8e8e8")))

	# P1: three colours each
	for c in [[red, "red", RED, RED], [blue, "blue", BLUE, BLUE], [two, "two-tone", navy, white]]:
		_colours(c[0], c[1], c[2], c[3])

	# P2: surfaces
	var n_painted := _surfaces(red)
	var n_old := _surfaces(old)
	_check("P2 surfaces drawn: painted %d (24 wanted), old saloon %d (49 wanted)" % [n_painted, n_old], n_painted == 24 and n_old == 49)

	# P3: every other car's figure keeps its materials
	_others()

	# P4: what a car does, on the red one
	await _works(red, old)

	# P5: a wreck burns all three colours
	two.wrecked = true
	await _wait(1.0)
	var pm: ShaderMaterial = two.figure.roles.get("paint")
	var body_c: Color = pm.get_shader_parameter("albedo")
	var roof_c = pm.get_shader_parameter("roof")
	var bare_c = pm.get_shader_parameter("bare")
	var dark := func(c) -> bool: return c is Color and (c as Color).get_luminance() < 0.2
	_check("P5 the two-tone wreck: body %s, roof %s, bare %s (each under 0.2 bright; white burnt is 0.18)" % [_hex(body_c), _hex(roof_c), _hex(bare_c)],
		dark.call(body_c) and dark.call(roof_c) and dark.call(bare_c))

	print("PAINTEDCAR: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _spawn(id: String, at: Vector3, colour: String) -> Node:
	var data := {"id": id, "xform": Transform3D(Basis(), main.ground(Vector3(at.x, 0.6, at.z))), "transient": true}
	if colour != "":
		data["color"] = colour
	return main.spawn_entity(data)


## P1: the paint material draws by the mask, and its three colours are the car's.
func _colours(car: Node, label: String, body: Color, roof: Color) -> void:
	var m = car.figure.roles.get("paint") if car != null and car.figure != null else null
	if not (m is ShaderMaterial):
		_check("P1 %s: no paint material" % label, false)
		return
	var masked: bool = m.shader.code.contains("COLOR.a > 0.75") and m.shader.code.contains("roof.rgb")
	var got_body: Color = m.get_shader_parameter("albedo")
	var got_roof = m.get_shader_parameter("roof")
	var got_bare = m.get_shader_parameter("bare")
	# each corner of the shell, by the colour the shader gives it (the same three-way choice, read from the mesh)
	var tally := {"body": 0, "roof": 0, "bare": 0}
	var shell: MeshInstance3D = car.figure.parts.get("chassis") as MeshInstance3D
	if shell != null:
		for i in shell.mesh.get_surface_count():
			if shell.get_active_material(i) != m:
				continue
			for c: Color in shell.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
				tally["body" if c.a > 0.75 else ("roof" if c.a > 0.25 else "bare")] += 1
	var ok: bool = masked and _near(got_body, body) and _near(got_roof, roof) and _near(got_bare, Color.WHITE) \
		and tally["body"] > 0 and tally["roof"] > 0 and tally["bare"] > 0
	_check("P1 %s: by the mask %s; body %s (want %s), roof %s (want %s), bare %s (want #ffffff); shell corners body %d, roof %d, bare %d" % [
		label, masked, _hex(got_body), _hex(body), _hex(got_roof), _hex(roof), _hex(got_bare), tally["body"], tally["roof"], tally["bare"]], ok)


## The model's surfaces, wherever the car has put its parts (the wheels go to the car's own wheel nodes).
func _surfaces(car: Node) -> int:
	var n := 0
	for part_name in (car.figure.def.get("parts", {}) as Dictionary):
		var mi := car.find_child(str(part_name), true, false) as MeshInstance3D
		if mi != null and mi.mesh != null:
			n += mi.mesh.get_surface_count()
	return n


## P3: every car figure in the game, built as a car builds it: none draws by the mask.
func _others() -> void:
	const Figure := preload("res://core/figure.gd")
	var seen := {}
	var figures := 0
	var mats := 0
	var masked: Array = []
	for id in Mods.defs:
		var d = Mods.defs[id]
		if not (d is Dictionary) or not d.has("figure") or str(id).ends_with("_painted_test") or str(id) == OLD or str(d.get("figure", "")) == "base:sedan" or seen.has(str(d["figure"])):
			continue
		seen[str(d["figure"])] = true
		var f = Figure.new()
		if not f.build(str(d["figure"]), {"paint": RED, "roof": BLUE}, {"mechanical": true}):
			f.free()
			continue
		figures += 1
		for role in f.roles:
			mats += 1
			var m = f.roles[role]
			if m is ShaderMaterial and m.shader.code.contains("COLOR.a > 0.75"):
				masked.append("%s:%s" % [d["figure"], role])
		f.free()
	_check("P3 every other car figure: %d figures, %d materials, %d by the mask %s" % [figures, mats, masked.size(), masked], figures > 5 and masked.is_empty())


## P4: doors, glass, dents, a door off, lamps and wet paint on the painted car.
func _works(car: Node, old: Node) -> void:
	var fig: Node = car.figure
	# The saloon's figure names no "doors" to hide while open, and nothing swings a saloon's door: the painted
	# car must do what the old one does when doors_open is set (both: nothing moves or hides).
	var seen := []
	for c in [car, old]:
		var door: Node3D = c.figure.parts.get("door_fl")
		var shut := door.transform
		c.doors_open = true
		await _wait(0.8)
		seen.append("%s %s" % ["moved" if not door.transform.is_equal_approx(shut) else "still", "shown" if door.visible else "hidden"])
		c.doors_open = false
	_check("P4 doors_open: painted door %s, old saloon's door %s (the same)" % [seen[0], seen[1]], seen[0] == seen[1])
	car.hurt(45.0, 1, {"part": "door_fl"})
	await _wait(0.3)
	_check("P4 a door's pane breaks and the door stays: marks '%s', door on %s" % [car.marks, fig.parts.has("door_fl")], car.marks.contains("door_fl") and fig.parts.has("door_fl"))
	car.hurt(60.0, 1, {"part": "windscreen"})
	await _wait(0.4)
	_check("P4 the windscreen breaks: lost '%s', burst %d" % [car.lost, fig.shattered], not fig.parts.has("windscreen") and fig.shattered >= 1)
	car.hurt(35.0, 1, {"part": "bonnet"})
	await _wait(0.3)
	_check("P4 the bonnet dents: marks '%s'" % car.marks, car.marks.contains("bonnet"))
	car.hurt(400.0, 1, {"part": "door_fr"})
	await _wait(0.4)
	_check("P4 a door comes off: lost '%s'" % car.lost, car.lost.contains("door_fr") or not fig.parts.has("door_fr"))
	var cl = car.get("lights_look")
	var cones: int = (cl.cones as Array).size() if cl != null else -1
	var wet_paint: bool = cl != null and (cl._wet_roles as Dictionary).has(fig.roles.get("paint"))
	_check("P4 lamps: %d headlight cones; the wet look holds the paint material %s" % [cones, wet_paint], cones >= 2 and wet_paint)


func _near(a, b: Color) -> bool:
	return a is Color and absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.02


func _hex(c) -> String:
	return "#" + (c as Color).to_html(false) if c is Color else str(c)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _check(label: String, good: bool) -> void:
	if not good:
		failed += 1
	print("CHECK %s: %s" % ["ok" if good else "FAIL", label])
