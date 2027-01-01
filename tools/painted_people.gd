extends Node3D
## The painted people (core/painted_rig.gd; who they are: human_rig.painted in mods/base/figures/person.json), on a bare
## floor with no city, so it runs on any machine in under a minute.
## Check, headless:
##     godot --headless --path . res://tools/painted_people.tscn -- --draw-bodies
##   P1  each stands where a street design was, and reads as the same sex as the names that design is given
##   P5  a skin that is missing or damaged leaves that design its old body, and is not asked for again
##   P6  one blown apart leaves nothing of the trunk standing
##   P2  each is drawn on the nineteen bones with one image, in no more triangles than NEAR and FAR
##   P3  each stands on the floor, as tall as a grown person, with every part a body is hit and cut by
##   P4  after the game's own warm-up, putting each one down reads no model and works out no skin there and then
##   P7  their fingers close round a gun's grip, and the left hand lies under the front of a long gun; one who loses that arm keeps the gun
##   P8  who gets a gun while their body is still being worked out holds one that is seen
##   P9  who gets up with something in the hand keeps it there on the way up, painted or not
##   --painted-people-break=rise (what is held hangs on the arm that already stands) fails P9
##   --painted-people-break=hands (what they hold lies in an open hand, as it did) must FAIL P7
##   --painted-people-break=cold (no warm-up), =small (each at eight tenths), =none (the cast is ignored): each must FAIL
## --painted-hands with --painted-shots: the first of --painted-only with each weapon and an umbrella, whole and close to each hand.
## Pictures, in a window: --painted-shots (and --painted-street before the shop fronts of Main), and --painted-only=03,16 for some of them; --painted-old puts the design each
## replaced at their side. They go to .test/painted_people/. Ends PAINTED_PEOPLE: PASS or FAIL (n).
const Figure := preload("res://core/figure.gd")
const Umbrella := preload("res://core/umbrella.gd")
const PaintedRig := preload("res://core/painted_rig.gd")
const Bodies := preload("res://core/bodies.gd")
const People := preload("res://core/people.gd")
const NEAR := 8200            # (4,200 until their heads were rounded off for 4K screens; today's 45 are 6,200 on average, 22,300 at most)
const FAR := 1450
const Look := preload("res://core/look.gd")
const MAIN := [["kit_shopfront_narrow", 7.5], ["kit_shopfront_wide", 12.0], ["kit_shopfront_narrow_b", 7.5], ["kit_shopfront_narrow_c", 7.5]]
const OUT := "res://.test/painted_people/"
var failed := 0
var broken := ""
var cast := {}
var count := 0
var cam := Camera3D.new()


func arg(name: String, fallback := "") -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--%s=" % name):
			return a.get_slice("=", 1)
	return fallback


func say(good: bool, what: String) -> void:
	print("PAINTED_PEOPLE %s %s" % ["ok" if good else "FAIL", what])
	failed += int(not good)


## The first pick whose street design is this one.
func pick_for(number: String) -> int:
	for pick in range(1, 20000):
		if "%02d" % (1 + Figure.number_for(pick, "street body") % count) == number:
			return pick
	return -1


func put(pick: int, at: Vector3, old := false) -> Figure:
	Figure.no_painted = old or broken == "none"
	var f := Figure.new()
	f.build("base:person", {}, {"pick": pick, "street_looks": true})
	Figure.no_painted = false
	add_child(f)
	f.position = at
	return f


func _ready() -> void:
	broken = arg("painted-people-break")
	PaintedRig.trust_all = broken == "trust"
	PaintedRig.open_hands = broken == "hands"
	var conf: Dictionary = Mods.data("figures")["base:person"]["human_rig"]
	cast = conf.get("painted", {})
	count = int(conf.count)
	var floor_ := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	floor_.add_child(shape)
	add_child(floor_)
	if broken != "cold":
		Figure.warm()
	for i in 600:
		if Bodies.making.is_empty():
			break
		await get_tree().process_frame
	if "--painted-shots" in OS.get_cmdline_user_args():
		await shots()
	else:
		await check(conf)
		await grips()
		await late()
		await rises()
	Bodies.finish()
	if not cam.is_inside_tree():
		cam.free()
	print("PAINTED_PEOPLE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func check(conf: Dictionary) -> void:
	if not Figure.drawn_here:
		say(false, "no body is drawn on this machine: --draw-bodies is missing")
		return
	say(not cast.is_empty(), "%d painted people of %d street designs" % [cast.size(), count])
	People.learn_map({})
	for number in cast:
		var who: String = cast[number].name
		var pick := pick_for(number)
		var sheet = JSON.parse_string(FileAccess.get_file_as_string("res://art/data/%s.json" % who))
		var sex := str(sheet.get("reads", "")) if sheet is Dictionary else ""
		say(pick > 0 and sex != "" and People.body_of(pick) == sex, "P1 %s, in place of design %s: a %s, named as a %s" % [who, number, sex, People.body_of(pick)])
		var models := int(Mods.model_stats.main)
		var made := int(Bodies.told.made)
		var f := put(pick, Vector3.ZERO)
		say(Mods.model_stats.main == models and Bodies.told.made == made, "P4 %s: put down with everything read before" % who)
		var rig = f.human
		if not rig is PaintedRig:
			say(false, "P2 %s is not drawn by the painted rig" % who)
			f.free()
			continue
		var image = rig.surface.material_override.get_shader_parameter("image")
		var near: int = rig.design.near.surface_get_array_index_len(0) / 3
		var far: int = rig.design.far.surface_get_array_index_len(0) / 3
		say(rig.get_bone_count() == 19 and image is Texture2D and image.get_width() <= 1024 and near <= NEAR and far <= FAR,
			"P2 %s: %d bones, %d triangles near and %d far, image %s" % [who, rig.get_bone_count(), near, far, image.get_size() if image is Texture2D else "none"])
		if broken == "small":
			rig.scale *= 0.8
		await get_tree().physics_frame
		await get_tree().process_frame
		await get_tree().process_frame
		var low := 9.0
		var high := -9.0
		var array: Array = rig.design.near.surface_get_arrays(0)
		var place := []
		for b in 19:
			place.append(rig.global_transform * rig.get_bone_pose(b) * rig.surface.skin.get_bind_pose(b))
		for i in array[Mesh.ARRAY_VERTEX].size():
			var y := 0.0
			for j in range(4 * i, 4 * i + 4):
				y += ((place[array[Mesh.ARRAY_BONES][j]] as Transform3D) * array[Mesh.ARRAY_VERTEX][i]).y * array[Mesh.ARRAY_WEIGHTS][j]
			low = minf(low, y)
			high = maxf(high, y)
		var parts: Array = conf_parts().filter(func(p): return not f.parts.has(p))
		say(absf(low) < 0.03 and high > 1.45 and high < 2.05 and parts.is_empty(), "P3 %s: soles %.3f m, top of the head %.2f m, parts missing: %s" % [who, low, high, parts])
		# P6: blown apart, trunk and all, and nothing of the skin is left standing.
		f = put(pick, Vector3.ZERO)
		await get_tree().process_frame
		f.pulp(Vector3(0, 0.2, 0.6), 9.0, false)
		await get_tree().process_frame
		rig = f.human
		var big := 0.0
		if is_instance_valid(rig):
			for b in 19:
				big = maxf(big, absf(rig.get_bone_pose(b).basis.determinant()))
		var skin := drawn(rig) if is_instance_valid(rig) else 0.0
		say(f.parts.is_empty() and big < 0.001 and skin < 0.0001, "P6 %s: blown apart, %d parts left on, the largest bone still drawn at %.3f, %.0f square cm of skin still drawn" % [who, f.parts.size(), big, skin * 10000.0])
		f.free()
	damaged(conf)


## How much skin is drawn, in square metres: every triangle of the surface where its bones put it. (Bones drawn as nothing are not
## enough: a triangle between two of them is stretched from joint to joint.)
func drawn(rig: Node3D) -> float:
	if not rig.surface.visible or rig.surface.mesh == null or rig.surface.mesh.get_surface_count() == 0:
		return 0.0
	var a: Array = rig.surface.mesh.surface_get_arrays(0)
	var bones = a[Mesh.ARRAY_BONES]
	var weights = a[Mesh.ARRAY_WEIGHTS]
	var each: int = bones.size() / a[Mesh.ARRAY_VERTEX].size()
	var to := []
	for i in rig.surface.skin.get_bind_count():
		to.append(rig.get_bone_global_pose(i) * rig.surface.skin.get_bind_pose(i))
	var at := PackedVector3Array()
	for v in a[Mesh.ARRAY_VERTEX].size():
		var p := Vector3.ZERO
		for k in each:
			p += (to[bones[v * each + k]] * a[Mesh.ARRAY_VERTEX][v]) * weights[v * each + k]
		at.append(p)
	var sum := 0.0
	var index: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	for t in range(0, index.size(), 3):
		sum += (at[index[t + 1]] - at[index[t]]).cross(at[index[t + 2]] - at[index[t]]).length() * 0.5
	return sum


## P5: a skin that is missing or damaged is read once, and that design keeps its old body.
func damaged(conf: Dictionary) -> void:
	var number: String = cast.keys()[0]
	var was: Dictionary = cast[number]
	var dir := Mods.dir_of("base")
	var good := FileAccess.get_file_as_string(dir.path_join("models/people_painted/%s.json" % was.name))
	var half = JSON.parse_string(good)
	half.near.weights.resize(half.near.weights.size() / 2)
	say(PaintedRig._whole(JSON.parse_string(good)) and not PaintedRig._whole(half) and not PaintedRig._whole(null) and not PaintedRig._whole({}), "P5 a whole skin is told from a damaged one")
	conf.painted = cast.duplicate()
	conf.painted[number] = {"name": "nobody_%d" % Time.get_ticks_usec(), "tall": 1.0}
	var fs := [put(pick_for(number), Vector3.ZERO), put(pick_for(number), Vector3.ZERO)]
	say(fs.all(func(f): return f.painted.is_empty() and f.human != null and not f.human is PaintedRig and not f.body_to_come()), "P5 a design whose skin cannot be read is drawn as the old one, at once and the next time")
	for f in fs:
		f.free()
	conf.painted = cast


func conf_parts() -> Array:
	return ["hips", "torso", "head", "upper_arm_l", "upper_arm_r", "forearm_l", "forearm_r", "thigh_l", "thigh_r", "shin_l", "shin_r"]


func frames(n: int) -> void:
	for i in n:
		await RenderingServer.frame_post_draw


func shot(name_: String, wait := 3) -> void:
	await frames(wait)
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + name_ + ".png"))
	print("PAINTED_PEOPLE picture ", name_)


## The same people on the pavement before the painted shop fronts of Oxgate's Main (the picture art/ART_DIRECTION.md holds things to).
func street(people: Array) -> void:
	var x := -17.25
	var fronts := []
	for m in MAIN:
		var b: Node3D = Mods.model("res://mods/base/models/%s_painted.glb" % m[0]).duplicate()
		Look.convert(b, {})
		for solid in b.find_children("solid*", "", true, false):       # (what a player bumps into is not drawn)
			solid.visible = false
		b.position = Vector3(x + m[1] * 0.5, 0, -16.9)
		x += m[1]
		add_child(b)
		fronts.append(b)
	var was := cam.global_transform
	var fov := cam.fov
	var spots := []
	for i in people.size():
		spots.append(people[i].position)
		people[i].position = Vector3(people[i].position.x * 1.25 - 2.6, 0, [0.0, -0.9, 0.3, -0.5, 0.2, -0.8][i % 6])
		people[i].rotation.y = [0.5, -0.6, 0.25, -0.3, 0.7, -0.45][i % 6]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(-2.2, 1.6, 6.6), Vector3(-2.5, 1.25, 0))
	await shot("street", 12)
	cam.look_at_from_position(Vector3(-2.0, 1.7, 15.0), Vector3(-2.4, 2.6, 0))
	await shot("street_wide", 6)
	for b in fronts:
		b.queue_free()
	for i in people.size():
		people[i].position = spots[i]
	cam.global_transform = was
	cam.fov = fov


## A weapon in somebody's hands as the game puts it there (core/npc.gd, _show_drawn).
func arm_with(f: Figure, weapon: String) -> void:
	var file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/weapons/%s.json" % weapon))
	var thing: Node3D = Mods.model("res://mods/base/" + str(file.model))
	Look.convert(thing, {}, true)
	thing.set_meta("hands", file.get("hands", {}))
	var turn: Variant = null
	if file.has("held_turn"):
		turn = Basis.from_euler(Vector3(file.held_turn[0], file.held_turn[1], file.held_turn[2]) * (PI / 180.0))
	f.hold(thing, turn)
	f.pose = str(file.get("pose", "aim"))


## How far the ends of a hand's fingers (the thumb too) are from a line in the gun's own space, the furthest of them, in metres.
func fingers_from(rig, side: String, gun: Transform3D, on: Vector3, way: Vector3) -> float:
	var at: Array = rig.design.closed["left" if side == "_l" else "right"]
	var points: PackedVector3Array = rig.surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var bone: Transform3D = rig.global_transform * rig.get_bone_global_pose(rig.find_bone("hand" + side)) * (rig.design.rest["hand" + side] as Transform3D).affine_inverse()
	var far := 0.0
	for i in at:
		var p: Vector3 = gun.affine_inverse() * (bone * points[i]) - on
		far = maxf(far, p.slide(way.normalized()).length())
	return far


## P7: everybody with each gun in turn.
func grips() -> void:
	var people := {}
	for number in cast:
		people[number] = put(pick_for(number), Vector3(people.size() * 1.5, 0, 30))
		if not people[number].human is PaintedRig or not people[number].human.design.has("closed"):
			say(false, "P7 %s has no closed hands" % number)
			people.erase(number)
	# The frame a gun is put in the hand, before any pose has begun, the other hand is still where it hung.
	var hung := {}
	for number in people:
		hung[number] = people[number].human.frames[8].origin
		arm_with(people[number], "shotgun")
		people[number].pose = ""
	await get_tree().process_frame
	await get_tree().process_frame
	var jumped := 0.0
	for number in people:
		jumped = maxf(jumped, people[number].human.frames[8].origin.distance_to(hung[number]))
	# (0.13 m of it is the step everybody makes from the walk to a pose; a hand already at the gun is 0.38 m away.)
	say(jumped < 0.2, "P7 a gun just put in the hand: the front hand has moved %.3f m in that frame" % jumped)
	for weapon in ["pistol", "shotgun", "smg", "grenade_launcher", "pistol"]:          # (the pistol again: the long guns must not have left the empty hand shut)
		var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/weapons/%s.json" % weapon)).get("hands", {})
		for number in people:
			arm_with(people[number], weapon)
		for i in 60:
			await get_tree().process_frame
		var back := 0.0
		var worst := [0.0, "", 0.0, "", 0.0, ""]       # the right fingers from the grip, the left palm from the front, the left fingers from it
		for number in people:
			var rig = people[number].human
			var gun: Transform3D = people[number].held.global_transform
			var grip := Vector3(spec.grip[0], spec.grip[1], spec.grip[2])
			var lean := deg_to_rad(float(spec.lean))
			var got := [fingers_from(rig, "_r", gun, grip, Vector3(0, cos(lean), sin(lean))), 0.0, 0.0]
			if spec.has("front"):
				var front := Vector3(spec.front[0], spec.front[1], spec.front[2])
				var h: Array = rig.design.closed.holds[spec.get("front_hold", "fore")].at
				var half := float(spec.front_half)
				var palm: Vector3 = gun.affine_inverse() * (rig.global_transform * rig.get_bone_global_pose(rig.find_bone("hand_l")) * Vector3(h[0], h[1], h[2])) - front
				back = minf(back, palm.z)
				got[1] = absf(Vector2(palm.x, palm.y).length() - half) + maxf(0.0, maxf(palm.z - 0.005, -float(spec.along) - 0.005 - palm.z))
				got[2] = fingers_from(rig, "_l", gun, front, Vector3.BACK) - half
			for k in 3:
				if got[k] >= worst[2 * k]:
					worst[2 * k] = got[k]
					worst[2 * k + 1] = number
		say(worst[0] < 0.10, "P7 %s: the right fingers go round its grip, the furthest point %.3f m from the middle of it (%s)" % [weapon, worst[0], worst[1]])
		if not spec.has("front"):
			var shut := []
			for number in people:
				var rig = people[number].human
				var now: PackedVector3Array = rig.surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				var open: PackedVector3Array = rig.design.near.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				if rig.design.closed.left.any(func(i): return now[i] != open[i]):
					shut.append(number)
			say(shut.is_empty(), "P7 %s: the empty left hand hangs open (shut: %s)" % [weapon, shut])
		if spec.has("front"):
			say(worst[2] < 0.01 and worst[4] < 0.065, "P7 %s: the left palm is %.3f m from its front (%s), the fingers within %.3f m of it (%s); the shortest arm %.3f m behind the best place" % [weapon, worst[2], worst[3], worst[4], worst[5], -back])
	for number in people:
		arm_with(people[number], "shotgun")
	for i in 60:
		await get_tree().process_frame
	for number in people:
		var f: Figure = people[number]
		var before: int = f.human.surface.mesh.surface_get_array_index_len(0)
		f.sever("forearm_l", true)
		for i in 2:
			await get_tree().process_frame
		say(is_instance_valid(f.held) and f.held.position.distance_to(f.hand()) < 0.001 and f.human.surface.mesh.surface_get_array_index_len(0) < before and (broken == "hands" or f.human.gripped[1] == "trigger"), "P7 %s loses the left arm and keeps the gun in the right, where one hand holds it" % number)
		f.hold(null)
		f.queue_free()
	for i in 4:
		await get_tree().process_frame


## P8: somebody whose body is still being worked out is given a gun at once. It is there when the body comes, painted or not.
func late() -> void:
	Bodies.cache.clear()                   # (so that nobody's body is ready)
	var plain := ""
	for k in range(1, count + 1):
		if not "%02d" % k in cast:
			plain = "%02d" % k
			break
	for number in [cast.keys()[0], plain]:
		var f := Figure.new()
		f.build("base:person", {}, {"pick": pick_for(number), "street_looks": true, "later": true})
		add_child(f)
		f.position = Vector3(0, 0, 50)
		var waited := f.body_to_come()
		arm_with(f, "shotgun")
		var still := f.body_to_come()
		for i in 600:
			if not f.body_to_come():
				break
			await get_tree().process_frame
		await get_tree().process_frame
		var seen: bool = is_instance_valid(f.held) and f.held.is_visible_in_tree() and f.held.find_children("*", "MeshInstance3D", true, false).any(func(m): return m.layers != 0)
		say(waited and still and not f.body_to_come() and f.human != null, "P8 design %s: its body came after the gun, and the gun did not wait for it" % number)
		say(seen, "P8 design %s: the gun is seen once the body is there" % number)
		f.hold(null)
		f.queue_free()
	for i in 4:
		await get_tree().process_frame


## P9: somebody who lay on their back gets up. What they hold keeps its place in the right hand all the way, and is where it was after.
func rises() -> void:
	const Human := preload("res://core/human_rig.gd")
	Human.stays_on_arm = broken == "rise"
	var plain := ""
	for k in range(1, count + 1):
		if not "%02d" % k in cast:
			plain = "%02d" % k
			break
	for number in [cast.keys()[0], plain]:
		for weapon in ["smg", "shotgun", "pistol", "bat"]:
			var f := put(pick_for(number), Vector3(0, 0, 60))
			arm_with(f, weapon)
			for i in 90:
				await get_tree().process_frame
			var rig = f.human
			var held := func() -> Vector3: return (rig.global_transform * rig.frames[rig.find_bone("hand_r")]).affine_inverse() * f.held.global_position
			var was: Vector3 = held.call()
			var home: Transform3D = f.held.transform
			rig.last_down = rig.global_transform * Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(0, 0.15, 0))
			rig.was_down = true
			var worst := 0.0
			var rose := 0
			for i in 240:
				await get_tree().process_frame
				if not rig.rise_from.is_empty():
					rose += 1
					worst = maxf(worst, was.distance_to(held.call()))
				elif rose > 0:
					break
			for i in 5:
				await get_tree().process_frame
			say(rose > 10 and worst < 0.03, "P9 design %s gets up with a %s: it is at most %.2f m out of its place in the hand, over %d frames" % [number, weapon, worst, rose])
			say(was.distance_to(held.call()) < 0.02 and home.origin.distance_to(f.held.position) < 0.02, "P9 design %s stands again, and the %s is where it was" % [number, weapon])
			# And the arm shot off half way up takes the thing with it, at its own place on that arm.
			var thing: Node3D = f.held
			rig.last_down = rig.global_transform * Transform3D(Basis(Vector3.RIGHT, -PI * 0.5), Vector3(0, 0.15, 0))
			rig.was_down = true
			for i in 30:
				await get_tree().process_frame
			var rising: bool = not rig.rise_from.is_empty()
			f.sever("forearm_r", true)
			say(rising and is_instance_valid(thing) and home.origin.distance_to(thing.position) < 0.15, "P9 design %s loses that arm on the way up, and the %s is %.2f m from its place on it" % [number, weapon, home.origin.distance_to(thing.position) if is_instance_valid(thing) else 9.0])
			f.queue_free()
	Human.stays_on_arm = false


func hands(number: String) -> void:
	var f := put(pick_for(number), Vector3.ZERO)
	for weapon in ["pistol", "shotgun", "smg", "grenade_launcher", "bat", "knife", "umbrella"]:
		if weapon == "umbrella":
			Umbrella.give(f, 3)
		else:
			arm_with(f, weapon)
		await frames(50)
		var rig = f.human
		for view in [["all", Vector3(-1.9, 1.5, 2.3), Vector3(0, 1.1, 0.1), 32.0], ["front", Vector3(-0.5, 1.5, 2.9), Vector3(0, 1.2, 0.1), 22.0], ["back", Vector3(-2.0, 1.6, -1.6), Vector3(0, 1.2, 0.1), 24.0], ["left", Vector3(0.9, 0.15, 0.75), "hand_l", 22.0], ["right", Vector3(-0.9, 0.15, 0.55), "hand_r", 22.0], ["under", Vector3(-0.75, -0.35, 0.75), "hand_l", 22.0]]:
			var at: Vector3 = view[2] if view[2] is Vector3 else (rig.global_transform * rig.get_bone_global_pose(rig.find_bone(view[2]))).origin
			cam.fov = view[3]
			cam.look_at_from_position(view[1] if view[2] is Vector3 else at + view[1], at)
			await shot("hands_%s_%s" % [weapon, view[0]], 3)
	f.queue_free()


func shots() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 32, 0)
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	add_child(sun)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color(0.62, 0.68, 0.74)
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color(0.62, 0.66, 0.74)
	we.environment.ambient_light_energy = 0.8
	add_child(we)
	var ground := MeshInstance3D.new()
	ground.mesh = PlaneMesh.new()
	ground.mesh.size = Vector2(60, 60)
	var grey := StandardMaterial3D.new()
	grey.albedo_color = Color(0.47, 0.47, 0.46)
	ground.material_override = grey
	add_child(ground)
	add_child(cam)
	cam.current = true
	var only := arg("painted-only").split(",", false)
	var row := []
	for number in cast:
		if only.is_empty() or number in only:
			if "--painted-old" in OS.get_cmdline_user_args():
				row.append([number, true])
			row.append([number, false])
	if "--painted-hands" in OS.get_cmdline_user_args():
		await hands(only[0] if not only.is_empty() else str(cast.keys()[0]))
		return
	var gap := 0.95
	var people := []
	for i in row.size():
		people.append(put(pick_for(row[i][0]), Vector3((i - (row.size() - 1) * 0.5) * gap, 0, 0), row[i][1]))
	var wide := maxf(row.size() * gap, 1.6)
	var aspect := float(get_viewport().get_visible_rect().size.x) / get_viewport().get_visible_rect().size.y
	cam.fov = 30.0
	var back := maxf(wide / aspect, 2.05) * 0.5 / tan(deg_to_rad(15.0)) + 0.3
	cam.look_at_from_position(Vector3(0, 1.25, back), Vector3(0, 0.93, 0))
	await frames(8)
	for turn in [["front", 0.0], ["quarter", -0.7], ["side", PI * 0.5], ["back", PI]]:
		for f in people:
			f.rotation.y = turn[1]
		await shot(turn[0])
	for f in people:
		f.rotation.y = PI * 0.5
	if "--painted-street" in OS.get_cmdline_user_args():
		await street(people)
	for f in people:
		f.rotation.y = PI * 0.5
	# what they hold: a gun aimed, an umbrella up, a phone at the ear (--painted-old shows how the body before held it)
	var each := 2 if "--painted-old" in OS.get_cmdline_user_args() else 1
	for i in people.size():
		arm_with(people[i], ["pistol", "shotgun", "smg"][(i / each) % 3])
		people[i].rotation.y = -0.9
	await shot("held_gun", 40)
	for i in people.size():
		people[i].hold(null)
		Umbrella.give(people[i], i + 1)
		people[i].pose = str(Umbrella.data().get("pose", "umbrella"))
		people[i].rotation.y = -0.6
	await shot("held_umbrella", 40)
	for f in people:
		Umbrella.take(f)
		f.pose = "phone"
		f.rotation.y = 0.5
	await shot("held_phone", 90)
	for f in people:
		f.pose = ""
		f.rotation.y = PI * 0.5
	await frames(40)
	var left := 1.2                       # seconds of walking past, the camera beside them
	while left > 0.0:
		await get_tree().process_frame
		var step := minf(get_process_delta_time(), 0.05)
		left -= step
		for f in people:
			f.position.x += 1.5 * step
		cam.position.x += 1.5 * step
	await shot("walk", 1)          # (standing still for longer ends the stride)
	for i in people.size():
		people[i].rotation.y = -0.35
	await frames(4)
	cam.fov = 24.0
	for i in people.size():
		if not row[i][1]:
			var h: Vector3 = people[i].human.global_transform * people[i].human.get_bone_pose(4).origin + Vector3.UP * 0.07
			cam.look_at_from_position(h + Vector3(0.05, 0.03, 1.15), h)
			await shot("face_" + str(cast[row[i][0]].name))
	# the moment after a grenade at the feet of the first of them, then a second later: pieces, and nobody standing
	cam.fov = 45.0
	var spot: Vector3 = people[0].global_position
	for p in people:
		p.visible = p == people[0]
	people[0].pulp(spot + Vector3(0, 0.2, 0.6), 5.0, false)
	cam.look_at_from_position(spot + Vector3(0.6, 1.5, 3.6), spot + Vector3.UP * 0.8)
	await shot("grenade", 3)
	await frames(45)
	await shot("grenade_after", 1)
