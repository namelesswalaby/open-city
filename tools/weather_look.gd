extends Node
## Check: the weather's looks, the PC's first four asks (DEVLOG Iteration 287, Part 12; Windows 100):
##     -- --host --weatherlook [--weatherlook-break] [--weatherlook-shots] --port=N
## Headless is enough for the checks (they read what is set, not what is drawn); with a window
## and --weatherlook-shots it also takes the pictures, into .test/weather/. Ends
## WEATHERLOOK: PASS or FAIL.
##   R1 the rain: a Rain node emits while rain > 0, eased (not all at once), and stops at rain 0
##      and under the land (open 0: the keeper gives it the ear's land, R4).
##   R2 the slant: at wind 1 the streaks lean by the data's slant (within a degree); at wind 0 they fall straight.
##   R3 stopping at roofs: a height field covers the box the streaks fall through, the streaks are
##      hidden on contact, and they splash there (a sub-emitter at collision).
##   G1 the wet road: WetLook.apply sets oc_wet and oc_rain, lays the wet pass on the plain ways'
##      material while wet and takes it off when dry; the laid ways' shader reads both numbers.
##   G3 the squares' ground shader, which draws most streets, carries the wet once it is wet, with
##      wet.json's numbers written in.
##   G2 the kept city untouched (W8): the plain ways' material is still named "ways" to the kept
##      squares while wet; none of the weather's looks are among the stamp's SHAPERS; the shaders
##      are not .gd files the stamp reads.
##   U1 the umbrella: given to a person, it is in the hand, the arm in its pose; once the pose is
##      reached the shaft stands within 15 degrees of upright and the canopy's middle is over the head.
##   U2 two people with the same number carry the same colour; take() empties the hand.
##   C1 cover markers: every cover marker in the blocks' scenes has a dry floor and a kind; at least
##      six of them; the lorry shed is tin (its building and its marker); a station built joins
##      the group "cover", and covers() says yes under it and no beside it.
##   G4 grass stays matt in the wet (Windows 117): the ground's shader asks how grassy each spot is
##      and takes it at most 0.4 of the way to the road's shine (wet.json's grass_gloss).
##   G5 the models' outdoor materials (Windows 117): a material named for a role in wet.json's
##      "surfaces" takes the wet pass while wet, whether it was in the tree before or added during
##      it; a role not listed (a wall) does not; all taken off when dry.
##   G6 the keeper puts the record on the looks: oc_wet and oc_rain are the record's, and its rain
##      node falls by the record's rain (with --weather=storm: in clear all are 0).
##   R4 a roof does not switch the rain off (2026-12-19): with the ear under a roof but above the
##      land (open 0, land 1) the keeper keeps its rain node's open at 1, so the rain beyond an awning,
##      a shelter or a car's roof still falls; under the land (land 0) it goes to 0. Before, the keeper
##      gave it the ear's open, and standing under an awning faded all the rain out.
##   R5 a camera cut (2026-12-19): a jump of 40 m fills the rain's box again at once (one refill) and
##      is not taken for a speed; a camera switched 2 m away is not a speed either and fills nothing;
##      a camera moving at 18 m/s is a speed (the streaks are emitted ahead of it) and fills nothing.
## --weatherlook-break makes the rain ignore the wind, holds the umbrella unturned, gives grass the
## road's shine, lists no surfaces and stops the keeper: R2, U1, G4, G5 (and with --weather=storm
## G6) must FAIL.

const Rain := preload("res://core/rain.gd")
const WetLook := preload("res://core/wet_look.gd")
const Umbrella := preload("res://core/umbrella.gd")
const Cover := preload("res://core/blocks/cover.gd")
const Figure := preload("res://core/figure.gd")
const Baked := preload("res://core/baked.gd")
const SHOTS := ".test/weather"

var main: Node
var failed: Array = []
var said := 0
var breaking := false


func run(m: Node) -> void:
	main = m
	breaking = "--weatherlook-break" in OS.get_cmdline_user_args()
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	Rules.set_value("base:time_of_day", 13.0)
	await _rain_checks()
	_wet_checks()
	await _umbrella_checks()
	await _cover_checks()
	await _keeper_check()
	await _roof_check()
	await _cut_check()
	if "--weatherlook-shots" in OS.get_cmdline_user_args() and DisplayServer.get_name() != "headless":
		await _pictures()
	WetLook.apply(main.city, 0.0, 0.0)
	_end()


func _wait(seconds: float) -> void:
	var until := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < until:
		await get_tree().process_frame


func _rain_checks() -> void:
	var rain: Node3D = Rain.new()
	add_child(rain)
	if breaking:
		rain.data["slant"] = 0.0
	rain.rain = 0.7
	rain.wind = 0.0
	await _wait(0.4)
	var early: float = rain.shown
	await _wait(1.6)
	_verdict("R1", rain.streaks.emitting and absf(rain.streaks.amount_ratio - 0.7) < 0.02 and early > 0.0 and early < 0.5,
		"rain 0.7: emitting %s, the ratio %.2f after 2 s (%.2f at 0.4 s: eased)" % [rain.streaks.emitting, rain.streaks.amount_ratio, early])
	var straight: Vector3 = rain.slant()
	rain.wind = 1.0
	await _wait(0.2)
	var leant: Vector3 = rain.slant()
	var want := rad_to_deg(atan2(float(rain.data.get("slant", 5.0)) if not breaking else 5.0, float(rain.data.get("fall_speed", 11.0))))
	var lean := rad_to_deg(atan2(Vector2(leant.x, leant.z).length(), -leant.y))
	var straight_lean := rad_to_deg(atan2(Vector2(straight.x, straight.z).length(), -straight.y))
	_verdict("R2", absf(lean - want) < 1.0 and straight_lean < 0.1,
		"wind 1: the streaks lean %.1f degrees (the data's slant and fall give %.1f); wind 0: %.2f" % [lean, want, straight_lean])
	var pm := rain.streaks.process_material as ParticleProcessMaterial
	var box: Vector3 = rain.field.size
	var top_of_field: float = rain.field.position.y + box.y * 0.5
	var birth: float = rain.streaks.position.y
	_verdict("R3", rain.field != null and box.x >= 2.0 * float(rain.data.get("radius", 22.0)) and top_of_field > birth and rain.field.position.y - box.y * 0.5 < -10.0
		and pm.collision_mode == ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT and pm.sub_emitter_mode == ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION
		and rain.streaks.get_node_or_null(rain.streaks.sub_emitter) == rain.splashes,
		"the roofs' height field %.0f x %.0f x %.0f m, from %.1f to %.1f m about the eye, the streaks born at %.1f; hidden on contact %s; splashes on contact %s" % [
			box.x, box.y, box.z, rain.field.position.y - box.y * 0.5, top_of_field, birth,
			pm.collision_mode == ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT, pm.sub_emitter_mode == ParticleProcessMaterial.SUB_EMITTER_AT_COLLISION])
	rain.open = 0.0
	await _wait(1.7)
	var under: float = rain.streaks.amount_ratio
	rain.open = 1.0
	rain.rain = 0.0
	await _wait(1.7)
	_verdict("R1b", under < 0.01 and not rain.streaks.emitting,
		"under the land (open 0) the ratio falls to %.2f; at rain 0 emitting %s" % [under, rain.streaks.emitting])
	rain.queue_free()


func _wet_checks() -> void:
	var city: Node = main.city
	var made_here := false
	if city.ways._material == null:
		# Headless, no square builds a ways' mesh, so the plain material is never made: it is
		# made here as core/ways.gd makes it, so that the wet pass has its real target.
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		m.roughness = 0.95
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		city.ways._material = m
		made_here = true
	print("WEATHERLOOK the plain ways' material %s" % ("made by this check (headless: no ways' mesh is built)" if made_here else "the game's own"))
	var plain: BaseMaterial3D = city.ways._material
	var drawn := {}
	for mi: Node in city.find_children("Ways", "MeshInstance3D", true, false):
		var m: Material = (mi as MeshInstance3D).material_override
		var key := "null" if m == null else ("ways._material" if m == plain else m.get_class())
		drawn[key] = int(drawn.get(key, 0)) + 1
	print("WEATHERLOOK the plain ways' meshes and their materials: %s (ways._material %s)" % [drawn, plain])
	if breaking:
		WetLook.data()
		WetLook._data["grass_gloss"] = 1.0       # grass shines like the road again...
		WetLook._data["surfaces"] = {}           # ...and no model's material wets: G4 and G5 must FAIL
	# G5's models: one already in the tree when it turns wet, one added while it is wet, and a wall.
	var before := _model("concrete_dark")
	var wall := _model("wall")
	WetLook.apply(city, 1.0, 0.7)
	while not WetLook._to_walk.is_empty():      # (the walk over the scene is done a little a frame since Windows 856)
		WetLook.step()
	var after := _model("slab")
	var models_on: bool = before.mesh.surface_get_material(0).next_pass != null and after.mesh.surface_get_material(0).next_pass != null
	var wall_dry: bool = wall.mesh.surface_get_material(0).next_pass == null
	var slab_pass: ShaderMaterial = after.mesh.surface_get_material(0).next_pass
	var slab_numbers := "pools %s, gloss %s" % [slab_pass.get_shader_parameter("pools"), slab_pass.get_shader_parameter("gloss")] if slab_pass else "no pass"
	# (the numbers as WetLook set them: reading them back from the renderer is for the editor only)
	var wet_now: float = WetLook.wet
	var rain_now: float = WetLook.rain
	var ground: Shader = city.get("_ground_shader")
	var ground_wet: bool = WetLook.ground_done and ground != null and ground.code.contains("wet_ground(") and ground.code.contains("uniform float wet_darken = %.4f;" % float(WetLook.data().get("darken", -1.0)))
	var laid_on: bool = plain != null and plain.next_pass == WetLook.wet_pass()
	var name_wet: String = Baked._mat_name(city, plain)
	WetLook.apply(city, 0.0, 0.0)
	var models_off: bool = before.mesh.surface_get_material(0).next_pass == null and after.mesh.surface_get_material(0).next_pass == null
	for mi in [before, wall, after]:
		mi.queue_free()
	var grass_gloss := float(WetLook.data().get("grass_gloss", 1.0))
	var grass_matt: bool = ground != null and ground.code.contains("wet_surface(") and ground.code.contains("wet_grassy(col)") \
		and ground.code.contains("uniform float grass_gloss = %.4f;" % grass_gloss) and grass_gloss <= 0.4
	_verdict("G4", grass_matt,
		"grass stays matt in the wet (the squares' ground, verges and lawns): grass_gloss %.2f written in (at most 0.40), the ground asks how grassy each spot is: %s" % [grass_gloss, grass_matt])
	_verdict("G5", models_on and models_off and wall_dry and WetLook.surface_of("concrete_dark") == "concrete" and WetLook.surface_of("slab.001") == "slab",
		"the models' outdoor materials: a concrete in the tree before the wet and a slab added during it take the wet pass %s (the slab's %s), a wall does not (%s), both off when dry %s" % [models_on, slab_numbers, wall_dry, models_off])
	var laid_off: bool = plain != null and plain.next_pass == null
	var pattern := (load("res://core/ways_pattern.gdshader") as Shader).code
	var reads := pattern.contains("wet.gdshaderinc") and FileAccess.get_file_as_string("res://core/wet.gdshaderinc").contains("global uniform float oc_wet")
	_verdict("G1", absf(wet_now - 1.0) < 0.001 and absf(rain_now - 0.7) < 0.001 and laid_on and laid_off and reads,
		"wet 1 rain 0.7: oc_wet %.2f, oc_rain %.2f, the wet pass on the plain ways %s, off when dry %s; the laid ways read both %s" % [wet_now, rain_now, laid_on, laid_off, reads])
	_verdict("G3", ground_wet,
		"the squares' ground shader (the streets' asphalt, paving, lots: core/square.gd) carries the wet, the look's numbers written in: %s (made: %s)" % [ground_wet, ground != null])
	var ours := ["res://core/rain.gd", "res://core/wet_look.gd", "res://core/umbrella.gd", "res://core/blocks/cover.gd", "res://core/wet_pass.gdshader",
		"res://core/wet.gdshaderinc", "res://core/ways_pattern.gdshader"]
	var in_stamp: Array = []
	for p: String in ours:
		if p in Baked.SHAPERS:
			in_stamp.append(p)
	_verdict("G2", name_wet == "ways" and in_stamp.is_empty() and not Baked.SHAPERS.has("res://core/weather.gd"),
		"while wet the kept squares still name the plain material \"%s\"; the weather's looks among the stamp's files: %s" % [name_wet, in_stamp if not in_stamp.is_empty() else "none"])


## G6: the keeper puts the record on the looks (Windows 117): a few frames on, WetLook's numbers are
## the record's wet and rain, and while it rains the keeper's rain node falls by the record. Run it
## with --weather=storm for it to mean anything (in clear every number is 0); the break stops the keeper.
func _keeper_check() -> void:
	var keeper: Node = main.weather_keeper
	WetLook.apply(main.city, 0.0, 0.0)          # dry, as a keeper that never calls it would leave them...
	if breaking:
		keeper.set_process(false)
	await _wait(0.6)                            # ...and the keeper's own steps put the record back
	var rec: Dictionary = keeper.record
	var wet := float(rec.get("wet", 0.0))
	var rain := float(rec.get("rain", 0.0))
	var node: Node3D = keeper.get("rain_node")
	var rain_ok := (rain <= 0.0 and node == null) or (node != null and absf(float(node.rain) - rain) < 0.001)
	_verdict("G6", absf(WetLook.wet - wet) < 0.001 and absf(WetLook.rain - rain) < 0.001 and rain_ok,
		"the keeper's record %s: wet %.2f, rain %.2f; the looks' oc_wet %.2f, oc_rain %.2f; the rain node %s" % [
			rec.get("state", "?"), wet, rain, WetLook.wet, WetLook.rain, ("falling at %.2f" % float(node.rain)) if node else "not made"])
	keeper.set_process(true)


## R4: the keeper hands its rain node the ear's `land`, not its roof answer `open`. The ear (the
## keeper's WeatherSound) is held still and set by hand: under a roof above the land, then under the land.
func _roof_check() -> void:
	var keeper: Node = main.weather_keeper
	var sound: Node = keeper.get("sound")
	if sound == null:
		_verdict("R4", false, "the keeper has no ear (WeatherSound) to ask")
		return
	var made: Node3D = null
	if keeper.get("rain_node") == null:
		made = Rain.new()
		main.add_child(made)
		keeper.set("rain_node", made)
	var node: Node3D = keeper.get("rain_node")
	# The keeper steps its ear itself every frame (sound.step), which would ease a hand-set land back,
	# so a still ear stands in for it while the check reads the hand-off.
	var still := GDScript.new()
	still.source_code = "extends Node\nvar open := 0.0\nvar land := 1.0\nvar under := false\nfunc step(_delta, _rec) -> void:\n\tpass\n"
	still.reload()
	var ear := Node.new()
	ear.set_script(still)
	keeper.set("sound", ear)
	await _wait(0.3)
	var under_roof := float(node.open)
	ear.set("land", 0.0)
	await _wait(0.3)
	var underground := float(node.open)
	keeper.set("sound", sound)
	ear.free()
	if made:
		keeper.set("rain_node", null)
		made.queue_free()
	_verdict("R4", under_roof > 0.99 and underground < 0.01,
		"under a roof above the land (open 0, land 1) the rain's open is %.2f (wants 1); under the land %.2f (wants 0)" % [under_roof, underground])


## R5: the rain and a camera cut. A camera of the check's own is made current and moved by hand.
func _cut_check() -> void:
	var was: Camera3D = get_viewport().get_camera_3d()
	var rain := Rain.new()
	main.add_child(rain)
	rain.rain = 1.0
	rain.open = 1.0
	rain.shown = 1.0
	var a := Camera3D.new()
	var b := Camera3D.new()
	main.add_child(a)
	main.add_child(b)
	a.global_position = Vector3(0, 30, 0)
	a.make_current()
	for i in 5:
		await get_tree().process_frame
	var r0: int = rain.refills
	a.global_position += Vector3(40, 0, 0)
	await get_tree().process_frame
	await get_tree().process_frame
	var jump_refills: int = rain.refills - r0
	var jump_speed: float = (rain.get("_eye_velocity") as Vector3).length()
	await _wait(1.2)                              # past the refill's wait
	var r1: int = rain.refills
	var t := 0.0
	while t < 1.2:
		await get_tree().process_frame
		var d := get_process_delta_time()
		t += d
		a.global_position += Vector3(0, 0, 18.0 * d)
	var drive_speed: float = (rain.get("_eye_velocity") as Vector3).length()
	var drive_refills: int = rain.refills - r1
	b.global_position = a.global_position + Vector3(2, 0, 0)
	b.make_current()
	await get_tree().process_frame
	await get_tree().process_frame
	var switch_speed: float = (rain.get("_eye_velocity") as Vector3).length()
	var switch_refills: int = rain.refills - r1
	_verdict("R5", jump_refills == 1 and jump_speed < 0.01 and drive_speed > 10.0 and drive_refills == 0 and switch_speed < 0.01 and switch_refills == 0,
		"a 40 m jump: %d refill(s), speed %.1f; driving at 18 m/s: speed %.1f, %d refill(s); another camera 2 m off: speed %.1f, %d refill(s)" % [
			jump_refills, jump_speed, drive_speed, drive_refills, switch_speed, switch_refills])
	if was:
		was.make_current()
	a.queue_free()
	b.queue_free()
	rain.queue_free()


## A box in the world whose one material is named after a model's role, as art/lib/oc_build.py names them.
func _model(role: String) -> MeshInstance3D:
	var box := BoxMesh.new()
	var m := StandardMaterial3D.new()
	m.resource_name = role
	box.material = m
	var mi := MeshInstance3D.new()
	mi.mesh = box
	main.city.add_child(mi)
	return mi


func _figure(number: int, at: Vector3) -> Node3D:
	var f: Node3D = Figure.new()
	if not f.build("base:person", {}, {"pick": number}):
		f.free()
		return null
	add_child(f)
	f.global_position = at
	return f


func _umbrella_checks() -> void:
	var me: Node3D = main.local_player()
	var at := me.global_position + Vector3(3, -0.9, 0)
	if breaking:
		Umbrella.data()["turn_degrees"] = [0.0, 0.0, 0.0]
	var a: Node3D = _figure(5, at)
	var b: Node3D = _figure(5, at + Vector3(2, 0, 0))
	if a == null or b == null:
		_verdict("U1", false, "no person's figure could be built")
		return
	var gave_a: bool = Umbrella.give(a, 5)
	var gave_b: bool = Umbrella.give(b, 5)
	await _wait(1.0)
	if DisplayServer.get_name() == "headless":
		# A figure does not move its limbs headless (core/figure.gd, _process): the pose is put
		# on here as figure.gd would put it once reached (an arm that aims: its basis).
		for f: Node3D in [a, b]:
			var turns: Dictionary = f.pose_turns()
			for p: String in turns:
				f._pose_now[p] = turns[p]
				if f.parts.has(p):
					f.parts[p].basis = Basis.from_euler(f._rest[p] + turns[p])
		await get_tree().process_frame
	var u: Node3D = a.held
	var ok_held: bool = gave_a and is_instance_valid(u) and str(u.name) == "Umbrella" and a.pose == "umbrella"
	var reached: float = a.pose_reached("forearm_r")
	var tip := u.find_child("tip", true, false) as Node3D if ok_held else null
	var up := 0.0
	var over := 99.0
	var head_at := Vector3.ZERO
	if tip != null:
		var shaft: Vector3 = (tip.global_position - u.global_position).normalized()
		up = rad_to_deg(acos(clampf(shaft.dot(Vector3.UP), -1.0, 1.0)))
		var head: Node3D = a.parts.get("head")
		head_at = head.global_position if head != null else a.global_position + Vector3(0, 1.6, 0)
		var rim := u.find_child("rim", true, false) as Node3D
		var rim_up: float = (rim.global_position - u.global_position).dot(shaft) if rim != null else 0.7
		var canopy_middle: Vector3 = u.global_position + shaft * (rim_up + 0.1)
		over = Vector2(canopy_middle.x - head_at.x, canopy_middle.z - head_at.z).length()
		print("WEATHERLOOK umbrella: the shaft %s in the world, the canopy's middle %.2f m above the head" % [shaft, canopy_middle.y - head_at.y])
	_verdict("U1", ok_held and reached > 0.9 and up < 15.0 and over < 0.45,
		"in the hand %s, the pose \"%s\" reached %.2f; the shaft %.1f degrees from upright; the canopy's middle %.2f m across from the head" % [ok_held, a.pose, reached, up, over])
	var colour_of := func(f: Node3D) -> Color:
		for mi: MeshInstance3D in f.held.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				var o := mi.get_surface_override_material(s)
				if o is BaseMaterial3D:
					return (o as BaseMaterial3D).albedo_color
		return Color.BLACK
	var same: bool = gave_b and colour_of.call(a) == colour_of.call(b) and colour_of.call(a) != Color.BLACK
	Umbrella.take(b)
	await get_tree().process_frame
	_verdict("U2", same and b.held == null and b.pose == "",
		"the same number, the same canopy %s (%s); take() empties the hand %s and drops the pose %s" % [same, colour_of.call(a).to_html(false), b.held == null, b.pose == ""])
	if "--weatherlook-shots" in OS.get_cmdline_user_args():
		set_meta("walker", a)
	else:
		a.queue_free()
	b.queue_free()


func _cover_checks() -> void:
	var markers := 0
	var bad: Array = []
	var shed_tin := false
	var marker_tin := false
	var dir := "res://mods/base/blocks"
	for f: String in DirAccess.get_files_at(dir):
		if f.get_extension() != "tscn":
			continue
		var packed := load(dir.path_join(f)) as PackedScene
		if packed == null:
			continue
		var top := packed.instantiate()
		for n: Node in top.find_children("*", "Node3D", true, false):
			if n.get_script() == Cover:
				markers += 1
				if n.size.x <= 0.0 or n.size.y <= 0.0 or str(n.kind) == "":
					bad.append("%s/%s" % [f, n.name])
				if f == "quarry_yard.tscn" and str(n.roof) == "tin":
					marker_tin = true
			if f == "quarry_yard.tscn" and str(n.name) == "Shed" and Cover.roof_of(n) == "tin":
				shed_tin = true
		top.free()
	_verdict("C1", markers >= 6 and bad.is_empty() and shed_tin and marker_tin,
		"%d cover markers in the blocks' scenes, %d without a floor or a kind %s; the lorry shed tin %s, its marker tin %s" % [markers, bad.size(), bad, shed_tin, marker_tin])
	var station := (load("res://mods/base/blocks/station_open.tscn") as PackedScene).instantiate() as Node3D
	add_child(station)
	station.global_position = Vector3(0, -200, 0)
	await get_tree().process_frame
	var cover: Array = get_tree().get_nodes_in_group("cover").filter(func(n): return station.is_ancestor_of(n))
	var under := false
	var beside := true
	if not cover.is_empty():
		var c: Node3D = cover[0]
		under = c.covers(c.global_position + Vector3(0.5, 0.0, 3.0))
		beside = c.covers(c.global_position + Vector3(c.size.x * 0.5 + 1.0, 0.0, 0.0))
	_verdict("C1b", cover.size() == 4 and under and not beside,
		"a station built: %d of its cover points in the group (4 wanted); covers() under %s, a metre beside %s" % [cover.size(), under, beside])
	station.queue_free()


## Pictures: a street in daylight and at night, dry and in rain on a soaked road; a roof put up
## over the camera's view to show the streaks stopping on it; the umbrella on a walker.
func _pictures() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	var me: Node3D = main.local_player()
	var eye: Vector3 = me.global_position + Vector3(0, 0.8, 0)
	var ahead: Vector3 = -me.global_basis.z
	ahead.y = 0
	ahead = ahead.normalized() if ahead.length() > 0.1 else Vector3.FORWARD
	var rain: Node3D = Rain.new()
	add_child(rain)
	rain.wind = 0.5
	var roof := StaticBody3D.new()
	var roof_mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(5, 0.2, 5)
	roof_mesh.mesh = bm
	roof.add_child(roof_mesh)
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	var walker: Node3D = get_meta("walker", null)
	me.visible = false
	# What draws the road ahead: the meshes of the square under it, and their materials.
	var spot := eye + ahead * 8.0
	var sq: Node = null
	var ray := PhysicsRayQueryParameters3D.create(spot + Vector3(0, 5, 0), spot + Vector3(0, -10, 0))
	var hit := me.get_world_3d().direct_space_state.intersect_ray(ray)
	if not hit.is_empty():
		sq = (hit.collider as Node).get_parent()
		print("WEATHERLOOK the road ahead is %s, under %s" % [(hit.collider as Node).get_path(), sq.get_path()])
	var listed := 0
	for mi: MeshInstance3D in (sq.find_children("*", "MeshInstance3D", true, false) if sq != null else []):
		if listed >= 30 or mi.mesh == null:
			continue
		var m: Material = mi.material_override if mi.material_override else mi.mesh.surface_get_material(0)
		var what: String = "null" if m == null else (m.shader.resource_path + " " + str(m.shader.code.length()) if m is ShaderMaterial and m.shader else m.get_class() + " " + m.resource_name)
		print("WEATHERLOOK in the square %s: %s  %s" % [sq.name, mi.name, what])
		listed += 1
	for hour: float in [13.0, 0.5]:
		Rules.set_value("base:time_of_day", hour)
		var when := "day" if hour > 6.0 else "night"
		for wet: float in [0.0, 1.0]:
			WetLook.apply(main.city, wet, wet * 0.8)
			rain.rain = wet * 0.8
			rain.shown = wet * 0.8
			cam.global_position = eye + Vector3(0, 0.9, 0)
			cam.look_at(eye + ahead * 30.0 + Vector3(0, -2.0, 0), Vector3.UP)
			cam.make_current()
			await _wait(2.5)
			await _shot("%s_%s" % [when, "rain" if wet > 0.0 else "dry"])
		# The roof: 4 m up, 6 m ahead, beside the line of sight; the streaks should stop on it.
		add_child(roof)
		roof.global_position = eye + ahead * 6.0 + Vector3(0, 3.2, 0)
		WetLook.apply(main.city, 1.0, 0.8)
		rain.rain = 0.8
		cam.global_position = eye + ahead * 1.0 + Vector3(0, 0.4, 0) - ahead.cross(Vector3.UP) * 3.0
		cam.look_at(roof.global_position + Vector3(0, -1.6, 0), Vector3.UP)
		await _wait(2.5)
		await _shot("%s_roof" % when)
		remove_child(roof)
		if walker != null:
			walker.global_position = eye + ahead * 3.0 + Vector3(0, -1.7, 0)
			walker.look_at(walker.global_position - ahead, Vector3.UP)
			cam.global_position = eye + ahead * 0.2 + Vector3(0, 0.2, 0)
			cam.look_at(walker.global_position + Vector3(0, 1.3, 0), Vector3.UP)
			await _wait(1.5)
			await _shot("%s_umbrella" % when)
	roof.free()
	rain.queue_free()
	cam.queue_free()


func _shot(name: String) -> void:
	for i in 6:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path := "%s/%s.png" % [SHOTS, name]
	get_viewport().get_texture().get_image().save_png("res://" + path)
	print("WEATHERLOOK picture %s" % path)


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	print("WEATHERLOOK %s: %s. %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed.append(name)


func _end() -> void:
	print("WEATHERLOOK: %s (%d verdicts%s)" % ["PASS" if failed.is_empty() else "FAIL", said, "" if failed.is_empty() else ", failed: " + ", ".join(failed)])
	get_tree().quit(0 if failed.is_empty() else 1)
