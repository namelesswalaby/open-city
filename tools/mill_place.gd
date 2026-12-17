extends Node
## Development tool: the mill falls placed on the map (Windows 73).
##     -- --host --millplace --map=base:region
## The set at the falls (mods/base/sets/mill_falls.tscn: the dam, its falls, the pool, the
## covered bridge, the mill and its race) stands on the Wend as the block
## mods/base/blocks/mill_falls.tscn, which the map lists under "cells" (tools/make_region.py,
## HAND_CELLS). This keeps that square built (an extra anchor, as a guest far away would) and
## checks, on the pieces the city really stood there, that:
##   - the map lists the block on its square and the city has it;
##   - the set stands at its own height (core/blocks/stand_at.gd): its zero, the creek bed at
##     the crest's foot, 0.3 m under the river's water, so the creek below the dam is the river;
##   - it is turned to the flow: the set's +z lies along the river's run there;
##   - its zero is on the river's middle line, and the dam's crest reaches past both of the
##     river's edges;
##   - the river is still there under it: the ground at the dam's foot and 25 m downstream
##     lies under the water, and the water there is the river's own level (one can swim);
##   - the wheel turns where it stands;
##   - the banks (Windows 74, core/blocks/banks.gd) are solid where the set needs ground (the
##     dam's ends, the mill's street, level along its front, the bridge's approaches coming
##     down to the street, beside the pool) and leave the water open (the creek, the pool,
##     the tailrace, the wheel pit, the race's channel), and sink under the land past their
##     ends. --millplace-nobanks takes them away, to see those checks fail.
## Then prints, as numbers for the DEVLOG, how the banks meet the set: the land at the crest's
## two ends, at the mill's street and at the bridge's two approaches.
##   - what grows and lies on the banks (Windows 75, core/blocks/dress.gd) is all there, stands
##     on the ground the city made (trees on the banks' top, reeds and rocks at the water's
##     edge, ledges solid at their tops below the falls, some dry), and keeps off the bridge,
##     the mill's street, the falls' foot and the creek's open channel, each ledge with its whole
##     turned footprint, not only its middle (item 36). --millplace-nodress takes it away and
##     --millplace-dressoff lifts it 2 m, to see those checks fail; --millplace-ledgecentre puts
##     the ledges again judged by their middles alone (the fault item 36 mended).
##   - the village round the mill (Windows 76, core/blocks/village.gd) is there (houses, the
##     store, the church, the street and the green), every building stands on the ground round
##     it, out of the water, solid, clear of the others, of the street, the bridge's road and
##     the mill; the main street runs level along the bank. --millplace-novillage takes it
##     away and --millplace-villageoff lifts it 2 m, to see those checks fail.
##   - the mill's window glass is lit at night, some panes and not others (Windows 111,
##     core/blocks/night_glass.gd): read from the mill's meshes themselves, its glass drawn by
##     the night shader, with between a fifth and seven tenths of its panes lit.
##     --millplace-noglass puts the model's own glass back, to see that check fail.
##   - the village at night (P58, Windows 118; see _night): the motor room's and the store's
##     windows all lit; the covered bridge's lanterns over its deck; ten street lamps on the
##     banks, clear of the buildings and the main street, lit and dark with the city's lamps; the
##     falls' spray dimmed by the night. --millplace-nonight undoes all of them: five FAILs.
##     --millplace-shots=NAME writes the pictures to .test/millplace_shots/NAME/.
##   - from walaby's reference (Windows 92): a person (a capsule 0.35 m round, walked by
##     move_and_slide) walks up the porch's two front ramps onto the raised
##     porch, in through the main door and down its inside ramp to the ground floor; along the
##     porch onto the deck and the boardwalk to its landing over the creek's bank, never lower
##     than the boards; is held by the boardwalk's rail when walked off its side; the old
##     millstones stood on edge are solid; the yard's wear is drawn over it; and the store is
##     walked into from the street, through its door to the counter, under its ceiling, its
##     counter and shelves solid, three lamps lit. --millplace-boxstore makes the store the old
##     solid box again, to see the store's checks fail.
##   - the mill's works (item 69): the gate, the wheel, the shaft, the belt, the runner and the bed
##     stone are there by their names and move with the water (see _works). --millplace-works-off
##     renames the shaft, --millplace-gate-high lifts the gate 2 m, to see those checks fail.
## Ends with MILLPLACE: PASS or FAIL. --millplace-off stands the set 3 m too high and turned a
## quarter turn off the flow, to see the checks fail.

const CELL := Vector2i(-64, -67)
const BLOCK := "base:mill_falls"
const TAIL := 0.3                    # the creek below the dam stands this far over the set's zero
const CREST := 2.7                   # the crest over the set's zero
const CREST_HALF := 32.0             # the crest runs 32 m each way from the set's middle (art/mill_dam.py)
const Daylight := preload("res://core/daylight.gd")

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	var off := "--millplace-off" in OS.get_cmdline_user_args()
	var nobanks := "--millplace-nobanks" in OS.get_cmdline_user_args()
	while not main.in_game:
		await get_tree().physics_frame
	var city = main.city
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/maps/region.json"))
	var listed := false
	for c in map.get("cells", []):
		if Vector2i(int(c["at"][0]), int(c["at"][1])) == CELL and str(c["block"]) == BLOCK:
			listed = true
	_say(listed, "the map lists %s on square %s" % [BLOCK, CELL])
	_say(city.cells.has(CELL) and str(city.cells[CELL]["block_id"]) == BLOCK, "the city has the block on that square")

	# Keep the square built, as a far guest would.
	city.extra_anchors = [city.origin(CELL)]
	city.refresh(false, false)
	var began := Time.get_ticks_msec()
	while Time.get_ticks_msec() - began < 60000 and not (city.is_loaded(CELL) and city.is_live(CELL)):
		await get_tree().process_frame
	_say(city.is_loaded(CELL) and city.is_live(CELL), "the square is built and alive (%.1f s)" % ((Time.get_ticks_msec() - began) / 1000.0))
	var root: Node3D = city.cells[CELL].get("root") if city.cells.has(CELL) else null
	var set_node: Node3D = root.find_child("MillFalls", true, false) as Node3D if root != null else null
	_say(set_node != null and set_node.is_in_group("scene_pieces"), "the set is one of the square's scene pieces")
	if set_node == null:
		_end()
		return
	for i in 5:
		await get_tree().physics_frame
	if "--millplace-church" in OS.get_cmdline_user_args():
		await _church(set_node)
		_end()
		return
	if off:
		set_node.global_position.y += 3.0
		set_node.rotate_y(PI / 2.0)

	var zero := set_node.global_position
	var along := set_node.global_basis.z.normalized()
	var across := set_node.global_basis.x.normalized()
	_say(absf(zero.y - (-TAIL)) < 0.01, "the set's zero stands %.2f m above the sea (%.2f wanted), so the creek below the dam is at %.2f, the river's water at %.2f" % [zero.y, -TAIL, zero.y + TAIL, city.water_at(zero.x, zero.z)])

	# The river's run near the set.
	var run: Array = []
	for r in map.get("rivers", []):
		if str(r["name"]) == "main":
			run = r["run"]
	var best := INF
	var flow := Vector2.ZERO
	var half_width := 30.0
	for r in map.get("rivers", []):
		if str(r["name"]) == "main":
			half_width = float(r["width"]) * 0.5
	for n in run.size() - 1:
		var a := Vector2(run[n][0], run[n][1])
		var b := Vector2(run[n + 1][0], run[n + 1][1])
		var p := Geometry2D.get_closest_point_to_segment(Vector2(zero.x, zero.z), a, b)
		var d := p.distance_to(Vector2(zero.x, zero.z))
		if d < best:
			best = d
			flow = (b - a).normalized()
	var turn := rad_to_deg(acos(clampf(Vector2(along.x, along.z).normalized().dot(flow), -1.0, 1.0)))
	_say(turn < 5.0, "the set is turned to the flow: its +z is %.1f degrees off the river's run (5 allowed)" % turn)
	_say(best < 5.0, "its zero lies %.1f m off the river's middle line (5 allowed)" % best)
	var ends: Array = []
	for s in [-1.0, 1.0]:
		var e: Vector3 = zero + across * CREST_HALF * s
		ends.append(e)
	var reach := minf(_off_line(run, ends[0]), _off_line(run, ends[1]))
	_say(reach > half_width, "the crest's ends stand %.1f and %.1f m from the river's middle, past its edge at %.1f" % [_off_line(run, ends[0]), _off_line(run, ends[1]), half_width])

	var foot := zero + along * 2.0
	var below := zero + along * 25.0
	var g_foot: float = city.height(foot.x, foot.z)
	var g_below: float = city.height(below.x, below.z)
	var w_below: float = city.water_at(below.x, below.z)
	_say(g_foot < zero.y + TAIL and g_below < zero.y + TAIL and absf(w_below - (zero.y + TAIL)) < 0.05,
		"the river runs on under it: the ground at the dam's foot %.2f, 25 m downstream %.2f, under the water at %.2f" % [g_foot, g_below, w_below])

	# (item 69: the wheel that is seen is mill_wheel, turned by the mill's drive)
	var wheel: Node3D = set_node.find_child("mill_wheel", true, false) as Node3D
	if wheel != null:
		var b0: Basis = wheel.basis
		await get_tree().create_timer(0.5).timeout
		_say(not b0.is_equal_approx(wheel.basis), "the wheel turns where it stands")
	else:
		_say(false, "the wheel is in the placed set")
	await _works(set_node)

	_dam_and_motor(set_node)
	await _grinds(set_node)
	await _banks(set_node, nobanks)
	await _dress(set_node)
	await _village(set_node)
	_night_glass(set_node)
	await _reference(set_node)

	# The banks, as numbers.
	var mill: Node3D = set_node.find_child("Mill", true, false) as Node3D
	var bridge: Node3D = set_node.find_child("Bridge", true, false) as Node3D
	var words: Array = []
	for i in 2:
		var e: Vector3 = ends[i]
		words.append("crest end %s: land %.2f (crest %.2f)" % ["west" if i == 0 else "east", city.height(e.x, e.z), zero.y + CREST])
	if mill != null:
		var street := mill.global_position + mill.global_basis.z * 12.0
		words.append("the mill's street: %.2f, land 12 m out from its front %.2f" % [mill.global_position.y, city.height(street.x, street.z)])
	if bridge != null:
		for s in [-1.0, 1.0]:
			var p: Vector3 = bridge.global_position + bridge.global_basis.x * 44.0 * s
			words.append("bridge approach %s: deck %.2f, land %.2f" % ["-x" if s < 0 else "+x", bridge.global_position.y, city.height(p.x, p.z)])
	print("MILLPLACE banks: ", "; ".join(words))
	# The land across the river, through the set and through open country 300 m upstream.
	for back in [0.0, -300.0]:
		var line: Array = []
		for i in range(-12, 13):
			var p: Vector3 = zero + along * back + across * 10.0 * i
			line.append("%.1f" % city.height(p.x, p.z))
		print("MILLPLACE across the river %s, every 10 m from -120 to +120 along the set's x: %s" % ["at the set" if back == 0.0 else "300 m upstream", " ".join(line)])
	print("MILLPLACE set at (%.1f, %.2f, %.1f), heading %.1f degrees" % [zero.x, zero.y, zero.z, rad_to_deg(atan2(along.x, along.z))])
	for arg in OS.get_cmdline_user_args():
		if arg == "--millplace-shots" or arg.begins_with("--millplace-shots="):
			await _shots(set_node, arg.get_slice("=", 1) if "=" in arg else "")
	_end()


## With a window (add --millplace-shots, no --headless): pictures of the placed set on its
## banks, in the game's own light, saved in .test/millplace_shots/. Viewpoints in the set's
## frame, most as tools/mill.gd's on its plain stand-in banks, so the two can be compared.
## --millplace-shots=NAME saves them in .test/millplace_shots/NAME/ instead (P58: a clear night
## and a wet one side by side, with --time= and --weather=).
func _shots(set_node: Node3D, sub := "") -> void:
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 4000.0
	set_node.add_child(cam)
	cam.current = true
	var mill_place := Transform3D(Basis(Vector3.UP, PI / 2), Vector3(56, 4.3, 4.5))
	var views := [
		["pharmacy", Vector3(78, 6.2, -108), Vector3(66, 6, -104)],
		["pharmacy_room", Vector3(69.2, 5.9, -106.45), Vector3(65, 5.55, -103)],
		["works_shelter", Vector3(79, 6, -31.5), Vector3(85.5, 5.6, -29)],
		["garage_bay", Vector3(77, 6.2, 22), Vector3(67, 5.7, 19)],
		["shift_cafe", Vector3(80, 6.2, -17), Vector3(67, 6, -20.75)],
		["laundry_street", Vector3(80, 6.1, -89), Vector3(68, 6, -93)],
		["laundry_inside", Vector3(68.65, 5.95, -93), Vector3(64, 5.38, -93)],
		["frame_and_boarded", Vector3(75, 7, 12), Vector3(89, 6.5, 12)],
		["glebe_duplex", Vector3(74, 6.5, -72), Vector3(90, 7, -80)],
		["mill_dam_and_bridge", Vector3(26, 1.7, 42.5), Vector3(52, 5.5, 4.5)],
		["bridge_and_falls_from_downstream", Vector3(-8, 1.6, 52.5), Vector3(4, 4.5, -9.5)],
		["bridge_from_the_west_bank", Vector3(-51, 6.2, 20.5), Vector3(4, 6.5, -9.5)],
		["pool_and_crest_from_upstream", Vector3(-28, 5.0, -45), Vector3(10, 2.6, -2)],
		["mill_front_and_street", mill_place * Vector3(-1, 1.6, 14), mill_place * Vector3(0, 4.5, 5.5)],
		["race_to_the_wheel", Vector3(42, 6.5, 22), Vector3(51, 2.6, 11)],
		["banks_from_above", Vector3(-110, 45, 95), Vector3(10, 2, -20)],
		["banks_end_downstream", Vector3(10, 14, 150), Vector3(5, 2, 0)],
		["banks_end_upstream", Vector3(-20, 16, -230), Vector3(5, 2, -60)],
		["ledges_below_the_falls", Vector3(-22, 2.2, 36), Vector3(6, 1.0, 4)],
		["west_bank_trees_from_the_creek", Vector3(10, 1.2, 30), Vector3(-45, 7.0, -40)],
		["village_from_the_bridge_road", Vector3(56, 7.6, -9.5), Vector3(90, 6.0, -12)],
		["main_street_north", Vector3(77.5, 6.0, 38), Vector3(78, 6.5, -60)],
		["green_and_church", Vector3(110, 7.0, -18), Vector3(92, 8.0, -58)],
		["village_from_above", Vector3(150, 60, 60), Vector3(80, 4, -30)],
		# Windows 77: the two the item asked for last. In the mill model's own frame (art/mill.py:
		# x east, z to the street; the wheel's axle at WHEEL_AT, the stones at STONES_AT).
		["wheel_close", mill_place * Vector3(-12.5, 1.2, -8.0), mill_place * Vector3(-8.3, -1.7, -2.5)],
		["stones_inside", mill_place * Vector3(1.5, 1.7, 3.2), mill_place * Vector3(-4.5, 1.0, 0.0)],
		# Windows 90: the photograph everyone takes, the mill from across the dam, standing in
		# the shallows below the west end; and the motor tower at the crest's east end.
		["mill_from_across_the_dam", Vector3(-24, 1.4, 22), Vector3(50, 6.0, -1)],
		["motor_tower_at_the_dam_end", Vector3(34, 2.2, 14), Vector3(52, 6.0, -4.5)],
		# Windows 92, from the reference: the porch's ramps and the garden millstones, the deck and
		# boardwalk, and the store from the street and inside (its frame: front to the street, west).
		["porch_ramps_and_garden_stones", mill_place * Vector3(4.0, 1.7, 21.0), mill_place * Vector3(-2.0, 0.8, 9.0)],
		["deck_and_boardwalk", mill_place * Vector3(-19.0, 2.6, 13.0), mill_place * Vector3(-12.0, 0.3, -3.0)],
		["store_from_the_street", Vector3(75.0, 6.0, -0.5), Vector3(89.0, 7.0, -9.5)],
		["store_inside", Vector3(84.5, 5.9, -14.0), Vector3(91.0, 5.3, -6.0)],
		# Item 67: the dam from across the water (the west bank below the falls), and the motor room
		# in the tower's first floor (the mill's frame), looking from its door to the motor.
		["dam_from_across_the_water", Vector3(-40.0, 4.5, 48.0), Vector3(44.0, 3.5, -2.0)],
		["motor_room", mill_place * Vector3(7.75, 1.7, 0.75), mill_place * Vector3(9.6, 0.9, -3.4)],
		# Item 69: the works. The sluice gate low in the dam's upstream face (the set's frame), from
		# over the pool and from under its water; the shaft and belt and the stones on the ground floor.
		["works_gate_through_the_water", Vector3(40.0, 4.0, -6.0), Vector3(40.0, 0.9, -1.3)],
		["works_gate_under_the_water", Vector3(39.0, 1.3, -5.0), Vector3(40.0, 1.0, -1.3)],
		["works_shaft_and_belt", mill_place * Vector3(-2.6, 1.8, 2.8), mill_place * Vector3(-5.6, 1.2, -1.6)],
		["works_stones", mill_place * Vector3(-2.9, 1.7, 1.4), mill_place * Vector3(-4.5, 0.9, 0.0)],
	]
	var dir := ProjectSettings.globalize_path("res://.test/millplace_shots" + ("/" + sub if sub != "" else ""))
	DirAccess.make_dir_recursive_absolute(dir)
	# The two new views stand where they say: the wheel's camera outside the mill's frame walls
	# (14 x 11, art/mill.py) and west of the wheel; the stones' camera inside them, on the ground
	# floor, nearer the stones than any wall.
	var named := {}
	for v in views:
		named[v[0]] = v
	var wc: Vector3 = mill_place.affine_inverse() * named["wheel_close"][1]
	var sc: Vector3 = mill_place.affine_inverse() * named["stones_inside"][1]
	var inside := func(p: Vector3) -> bool: return absf(p.x) < 7.0 - 0.2 and absf(p.z) < 5.5 - 0.2 and p.y > 0.0 and p.y < 3.0
	_say(not inside.call(wc) and wc.x < -8.3, "the wheel's camera stands outside the mill, west of the wheel (%.1f, %.1f, %.1f)" % [wc.x, wc.y, wc.z])
	_say(inside.call(sc) and sc.distance_to(Vector3(-4.5, 1.0, 0.0)) < 7.0, "the stones' camera stands inside the mill's ground floor (%.1f, %.1f, %.1f)" % [sc.x, sc.y, sc.z])
	for v in views:
		cam.look_at_from_position(set_node.to_global(v[1]), set_node.to_global(v[2]), Vector3.UP)
		for i in 30:
			await get_tree().process_frame
		var image := get_viewport().get_texture().get_image()
		var ok := image != null and image.save_png(dir + "/" + v[0] + ".png") == OK
		_say(ok, "picture %s saved in .test/millplace_shots/" % v[0])


## Windows 90, from walaby's reference ("the dam is completely straight across the top and the
## first floor ... is right on the shore and that's where the motor is"), on the set as the city
## stood it: the crest found by a ray straight down every 2 m between the wing walls (x -31 to 43, on
## the crest's top at z -0.85, art/mill_dam.py) lies within 2 cm of one height; the mill's motor
## tower (art/mill.py, MOTOR_AT) stands on the east shore beside the crest's end, rising from the
## mill's ground floor to its eaves, with dry ground at its creek face.
func _dam_and_motor(set_node: Node3D) -> void:
	var space := set_node.get_world_3d().direct_space_state
	var tops: Array = []
	var missed := 0
	for i in 38:
		var x := -31.0 + 2.0 * i                # between the wing walls at -32 and 44
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(set_node.to_global(Vector3(x, 6.0, -0.85)), set_node.to_global(Vector3(x, 0.5, -0.85))))
		if hit.is_empty():
			missed += 1
		else:
			tops.append(set_node.to_local(hit["position"]).y)
	var lo: float = tops.min() if not tops.is_empty() else -99.0
	var hi: float = tops.max() if not tops.is_empty() else 99.0
	_say(missed == 0 and hi - lo <= 0.02 and absf(hi - CREST) < 0.05,
		"the dam's crest is straight and level from bank to bank: %d heights along 76 m from %.3f to %.3f m (%.1f cm apart, 2 allowed; the crest %.2f), %d missed" % [tops.size(), lo, hi, (hi - lo) * 100.0, CREST, missed])
	# The motor tower, in the set's frame: the mill model stands at (56, 4.3, 4.5) turned a
	# quarter (as _shots), so the tower's middle (9.25, 0, -2.15 in the mill's frame) is at
	# (53.85, 4.3, -4.75), its creek face at x 50.2 and its far face at z -6.7.
	var mill_place := Transform3D(Basis(Vector3.UP, PI / 2), Vector3(56, 4.3, 4.5))
	var mid: Vector3 = mill_place * Vector3(9.25, 0.0, -2.15)
	var face_x: float = (mill_place * Vector3(9.25, 0.0, -5.8)).x
	var roof := space.intersect_ray(PhysicsRayQueryParameters3D.create(set_node.to_global(mid + Vector3(0, 30, 0)), set_node.to_global(mid)))
	var roof_y: float = set_node.to_local(roof["position"]).y if not roof.is_empty() else -99.0
	var shore := space.intersect_ray(PhysicsRayQueryParameters3D.create(set_node.to_global(Vector3(face_x - 0.4, 20, mid.z)), set_node.to_global(Vector3(face_x - 0.4, -6, mid.z))))
	var shore_y: float = set_node.to_local(shore["position"]).y if not shore.is_empty() else -99.0
	var from_end := Vector2(face_x, -2.8).distance_to(Vector2(44.0, 0.0))
	_say(roof_y > mid.y + 8.5 and shore_y > 2.62 + 0.3 and from_end < 8.0,
		"the mill's motor tower stands on the shore at the dam's end: its creek face %.1f m from the crest's east end (8 allowed), rising from the mill's ground floor (%.2f) to %.2f, the ground at its creek face %.2f (dry: the pool %.2f)" % [from_end, mid.y, roof_y, shore_y, 2.62])


## Windows 90, Part 4 item 4, "the mill grinds, and shows it": the runner stone turns with the
## wheel, meal falls at the spout, and the three sounds (the falls along the crest, the wheel's
## beat, the stones' rumble; tools/make_mill_sounds.py) are in the placed set, playing, looping,
## on the Ambience bus, each fading out by its own reach.
## Item 69: the mill's works, named for its drive (core/blocks/mill_drive.gd): the sluice gate low
## in the dam's upstream face (mill_gate, in the set), the wheel, the upright shaft rising from
## the stone storey through the ground floor, the flat belt from the shaft's pulley to the
## runner's spindle, the runner and the bed stone (mill.tscn). On the set as the city stood it:
## the drive finds each of its five parts once; the gate is under the pool even lifted; the
## shaft stands upright at art/mill.py SHAFT_AT, from under the floor to the floor above; the
## belt's ends are on the shaft's axis and the runner's, at the runner's pulley; the bed stone is
## under the runner; and with the water on each part moves (the wheel, the shaft and the runner
## turn, the gate stands lifted, the belt's surface runs). --millplace-works-off renames the shaft,
## --millplace-gate-high stands the gate 2 m higher (out of the water), to see these checks fail.
const SHAFT_AT := Vector3(-6.1, -2.2, -2.5)   # art/mill.py SHAFT_AT: x, the foot's y, z (the model's frame)
const BELT_Y := 1.28                          # art/mill.py BELT_Y
const BELT_SPAN := 2.968                      # shaft to spindle, along mill_belt's x (mill.tscn)
const GATE_H := 1.0                           # art/mill.py GATE: the leaf's height

func _works(set_node: Node3D) -> void:
	var drive: Node3D = null
	for n in get_tree().get_nodes_in_group("mill_drives"):
		if set_node.is_ancestor_of(n):
			drive = n
	var mill: Node3D = set_node.find_child("Mill", true, false) as Node3D
	if drive == null or mill == null:
		_say(false, "the mill's drive is in the placed set (drive %s, mill %s)" % [drive != null, mill != null])
		return
	if "--millplace-works-off" in OS.get_cmdline_user_args():
		var sh := mill.find_child("mill_shaft", true, false)
		if sh != null:
			sh.name = "Shaft"
	if "--millplace-gate-high" in OS.get_cmdline_user_args():
		var gt := set_node.find_child("mill_gate", true, false) as Node3D
		if gt != null:
			gt.position.y += 2.0
			gt.remove_meta("drive_rest")
	drive.find_parts()
	var counts: Array = []
	var once := true
	for key in ["mill_gate", "mill_wheel", "mill_shaft", "mill_belt", "mill_stone_runner"]:
		var k: int = drive.parts.get(key, []).size()
		counts.append("%s %d" % [key, k])
		once = once and k == 1
	_say(once, "the drive finds each of its parts once: %s" % ", ".join(counts))
	if not once:
		return
	var gate: Node3D = drive.parts["mill_gate"][0]
	var wheel: Node3D = drive.parts["mill_wheel"][0]
	var shaft: Node3D = drive.parts["mill_shaft"][0]
	var belt: Node3D = drive.parts["mill_belt"][0]
	var runner: Node3D = drive.parts["mill_stone_runner"][0]
	var bed: Node3D = mill.find_child("mill_stone_bed", true, false) as Node3D
	var pool: Node3D = set_node.find_child("Pool", true, false) as Node3D
	await get_tree().create_timer(2.0).timeout          # (the drive has posed them all)
	var rest: Transform3D = gate.get_meta("drive_rest", gate.transform)
	var top_rest: float = gate.get_parent().to_global(rest.origin).y + GATE_H
	var top_up: float = top_rest + float(drive.gate_lift)
	var water: float = pool.global_position.y if pool != null else -INF
	_say(pool != null and top_up < water - 0.3, "the sluice gate is under the pool: its top %.2f m at rest, %.2f lifted, the pool's surface %.2f" % [top_rest, top_up, water])
	var frame := mill.global_transform * Transform3D(Basis(), Vector3(0, 0, 28))    # the model's frame (the Mill node in mill.tscn)
	var foot: Vector3 = frame.affine_inverse() * shaft.global_position
	var upright: float = shaft.global_basis.y.normalized().dot(mill.global_basis.y.normalized())
	_say(foot.distance_to(SHAFT_AT) < 0.05 and upright > 0.999, "the shaft stands upright (%.4f) at (%.2f, %.2f, %.2f) in the mill's frame, its foot under the ground floor (art/mill.py SHAFT_AT)" % [upright, foot.x, foot.y, foot.z])
	var b0: Vector3 = frame.affine_inverse() * belt.global_position
	var b1: Vector3 = frame.affine_inverse() * belt.to_global(Vector3(BELT_SPAN, 0, 0))
	var r: Vector3 = frame.affine_inverse() * runner.global_position
	var ends_ok := Vector2(b0.x - foot.x, b0.z - foot.z).length() < 0.05 and Vector2(b1.x - r.x, b1.z - r.z).length() < 0.05 and absf(b0.y - BELT_Y) < 0.03 and absf(b1.y - BELT_Y) < 0.03
	_say(ends_ok, "the belt runs from the shaft's axis (%.2f, %.2f) to the runner's spindle (%.2f, %.2f, the runner at %.2f, %.2f), %.2f m over the floor" % [b0.x, b0.z, b1.x, b1.z, r.x, r.z, b0.y])
	var under: bool = bed != null and Vector2(bed.global_position.x - runner.global_position.x, bed.global_position.z - runner.global_position.z).length() < 0.02 and runner.global_position.y - bed.global_position.y > 0.25
	_say(under, "the bed stone lies under the runner, still")
	var q := [wheel.basis, shaft.basis, runner.basis]
	var uv0 := _belt_offset(belt)
	await get_tree().create_timer(0.3).timeout
	var moved := [not q[0].is_equal_approx(wheel.basis), not q[1].is_equal_approx(shaft.basis), not q[2].is_equal_approx(runner.basis)]
	var uv1 := _belt_offset(belt)
	var lift: float = gate.position.distance_to(rest.origin)
	_say(moved[0] and moved[1] and moved[2] and absf(uv1 - uv0) > 0.0001 and absf(lift - float(drive.gate_lift) * float(drive.state["gate"])) < 0.02,
		"with the water on the works move: the wheel %s, the shaft %s, the runner %s, the belt's surface by %.3f in 0.3 s, the gate lifted %.2f m" % [
			"turns" if moved[0] else "STILL", "turns" if moved[1] else "STILL", "turns" if moved[2] else "STILL", absf(uv1 - uv0), lift])


func _belt_offset(belt: Node) -> float:
	for mi in belt.find_children("*", "MeshInstance3D", true, false):
		var m := (mi as MeshInstance3D).material_override      # (what is drawn: over the game's look, item 69)
		if m is BaseMaterial3D:
			return (m as BaseMaterial3D).uv1_offset.x
	return -1.0


func _grinds(set_node: Node3D) -> void:
	var stones: Node3D = null
	var meal: CPUParticles3D = null
	for n in set_node.find_children("*", "Node3D", true, false):
		if str(n.name) == "mill_stone_runner":
			stones = n
		if n is CPUParticles3D and str(n.name) == "Meal":
			meal = n
	var turning := false
	if stones != null:
		var b0: Basis = stones.basis
		await get_tree().create_timer(0.3).timeout
		turning = not b0.is_equal_approx(stones.basis)
	_say(turning and meal != null and meal.emitting, "the mill grinds: the runner stone %s, meal at the spout %s" % ["turns" if turning else "DOES NOT TURN", "falls" if meal != null and meal.emitting else "MISSING"])
	var words: Array = []
	var good := 0
	for want in ["mill_falls.wav", "mill_wheel.wav", "mill_stones.wav"]:
		var found := 0
		for p in set_node.find_children("*", "AudioStreamPlayer3D", true, false):
			var a := p as AudioStreamPlayer3D
			if a.stream != null and a.stream.resource_path.get_file() == want:
				var looped: bool = a.stream is AudioStreamWAV and (a.stream as AudioStreamWAV).loop_mode != AudioStreamWAV.LOOP_DISABLED
				if a.autoplay and looped and str(a.bus) == "Ambience" and a.max_distance > 0.0:
					found += 1
		words.append("%s x%d" % [want, found])
		if found > 0:
			good += 1
	_say(good == 3, "the mill's sounds are placed, looping, on the Ambience bus, fading by distance: %s" % ", ".join(words))


## The banks (Windows 74, core/blocks/banks.gd under the set's node): solid ground, found by
## a ray straight down, where the set needs it, and none where the water must stay open.
## Points are in the set's own frame (x across, z downstream, y up from the creek bed at the
## crest's foot); heights compared there too.
func _banks(set_node: Node3D, nobanks: bool) -> void:
	var banks = set_node.get_node_or_null("Banks")
	_say(banks != null and banks.get_node_or_null("BanksBody") != null, "the banks are drawn and solid under the set's node")
	if nobanks and banks != null:
		banks.get_node("BanksBody").free()
		banks.get_node("BanksMesh").free()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space := set_node.get_world_3d().direct_space_state
	var ground := func(x: float, z: float) -> float:
		var top := set_node.to_global(Vector3(x, 40.0, z))
		var q := PhysicsRayQueryParameters3D.create(top, set_node.to_global(Vector3(x, -20.0, z)))
		var hit := space.intersect_ray(q)
		var land: float = main.city.height(top.x, top.z) - set_node.global_position.y
		if hit.is_empty():
			return land
		var y: float = set_node.to_local(hit["position"]).y
		if "--millplace-why" in OS.get_cmdline_user_args():
			print("MILLPLACE ray (%.1f, %.1f): hit %.2f on %s, land %.2f" % [x, z, y, hit["collider"].get_path() if hit["collider"] else "?", land])
		return maxf(land, y)
	var pool := 2.62
	var water := TAIL
	var w := [ground.call(-36.5, 0.0), ground.call(-36.5, 8.0)]
	var e: float = ground.call(53.0, -20.0)
	_say(minf(w[0], w[1]) >= CREST - 0.05 and e >= CREST - 0.05,
		"the dam's ends are tied into banks: west of the crest the ground stands %.2f and %.2f, east of the pool %.2f (the crest %.2f)" % [w[0], w[1], e, CREST])
	var street: float = ground.call(67.0, 4.5)
	_say(absf(street - 4.3) < 0.4, "the mill's street (12 m out from its front) is ground at %.2f (the street 4.30)" % street)
	# The bridge's approaches end at x -40 and 48 (art/covered_bridge.py, REACH, about the
	# bridge's middle at x 4): the ground goes on from there at the deck's height and comes
	# down to the street's 26 m on, not as a step.
	var ap := [ground.call(-41.0, -9.5), ground.call(49.0, -9.5)]
	var down := [ground.call(-66.0, -9.5), ground.call(74.0, -9.5)]
	_say(absf(ap[0] - 6.5) < 0.3 and absf(ap[1] - 6.5) < 0.3 and absf(down[0] - 4.3) < 0.3 and absf(down[1] - 4.3) < 0.3,
		"the bridge's approaches run on as ground: %.2f west, %.2f east at their ends (the deck 6.50), down to %.2f and %.2f 26 m on (the street 4.30)" % [ap[0], ap[1], down[0], down[1]])
	# Item 595 (walaby's shot at the east end, 2026-12-17): the land across each end, not only on
	# its middle line. Printed for the DEVLOG; the abutment's paving runs z -14.8 to -4.2.
	var worst := {}
	for end_x in [-40.0, 48.0]:
		var out: float = signf(end_x - 4.0)
		var low := 99.0
		for zz in range(-145, -40, 5):       # across the paving (z -14.8 to -4.2), 0.5 m past its end
			low = minf(low, float(ground.call(end_x + out * 0.5, zz / 10.0)))
		worst["west" if out < 0.0 else "east"] = low
		print("MILLPLACE bridge end at x %.0f stands at %s on the map" % [end_x, set_node.to_global(Vector3(end_x, 6.5, -9.5)).snapped(Vector3.ONE * 0.1)])
		for dx in [-1.0, 0.5, 2.0, 5.0]:
			var row := []
			for zz in [-18.0, -16.0, -15.0, -14.5, -13.0, -9.5, -6.0, -4.5, -4.0, -3.0, -1.0]:
				row.append("%.2f" % float(ground.call(end_x + out * dx, zz)))
			print("MILLPLACE   %+.1f m out, z -18 .. -1: %s" % [dx, " ".join(row)])
	_say(worst["west"] >= 6.3 and worst["east"] >= 6.3,
		"the land meets each end of the bridge's paving (6.49) across its width, 0.5 m out: at least %.2f west, %.2f east (6.30 wanted; item 595: before it, 4.14 east, a slot into the pool, and 6.03 west)" % [worst["west"], worst["east"]])
	var porch := [ground.call(66.0, -1.5), ground.call(66.0, 4.5), ground.call(66.0, 10.5)]
	_say(porch.max() - porch.min() < 0.3, "the street along the mill's front is level: %s" % ", ".join(porch.map(func(v): return "%.2f" % v)))
	var held := [ground.call(-40.0, -60.0), ground.call(55.0, -60.0), ground.call(-40.0, -115.0), ground.call(55.0, -115.0)]
	_say(held.min() > pool + 0.3, "the pool is held: the banks beside it stand %s (the pool %.2f)" % [", ".join(held.map(func(v): return "%.2f" % v)), pool])
	var open := [ground.call(0.0, 25.0), ground.call(0.0, -60.0), ground.call(46.0, 14.5), ground.call(53.5, 15.5)]
	_say(open[0] < water and open[1] < pool and open[2] < water and open[3] < water,
		"the water stays open: the creek 25 m below the dam %.2f, the pool's middle %.2f, the tailrace %.2f, the wheel pit %.2f (water %.2f below the dam, %.2f above)" % [open[0], open[1], open[2], open[3], water, pool])
	var race: float = ground.call(46.8, 6.0)
	_say(race <= 2.25, "the race runs in its channel: the ground under it %.2f (its bottom 2.20)" % race)
	# Past the run's ends the banks must sink under the land (measured on the banks' own
	# shape: other squares' things stand there too).
	var low := []
	var sunk := banks != null and not nobanks
	for z in [-170.0, 90.0]:
		for x in [-60.0, 70.0]:
			if sunk:
				var at := set_node.to_global(Vector3(x, 0.0, z))
				var over: float = banks.height_at(x, z) - (main.city.height(at.x, at.z) - set_node.global_position.y)
				low.append(over)
				sunk = sunk and over <= 0.0
	_say(sunk, "past their ends the banks are sunk under the land: they stand %s m over it" % ", ".join(low.map(func(v): return "%.2f" % v)))


## What grows and lies on the banks (Windows 75): rays straight down, past the dressing's own
## solid parts, find the ground each thing should stand on. Feet are in the dressing's frame,
## which is the set's unless --millplace-dressoff lifts it.
func _dress(set_node: Node3D) -> void:
	var args := OS.get_cmdline_user_args()
	var dress: Node3D = set_node.get_node_or_null("Dress") as Node3D
	if dress != null and "--millplace-nodress" in args:
		dress.free()
		dress = null
	if dress != null and "--millplace-dressoff" in args:
		dress.position.y += 2.0
	if dress != null and "--millplace-ledgecentre" in args:
		dress.footprint_check = false        # item 36's fault back: ledges judged by their middle alone
		dress.build()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var body: StaticBody3D = dress.get_node_or_null("DressBody") as StaticBody3D if dress != null else null
	_say(dress != null and body != null and body.get_child_count() > 0, "the banks are dressed, with solid parts (%d)" % (body.get_child_count() if body != null else 0))
	var want := {"Ledges": 10, "Boulders": 12, "EdgeRocks": 10, "Reeds": 50, "WaterTrees": 15, "BankTrees": 8}
	var got: Array = []
	var all_there := true
	for n in want:
		var g: Node = dress.get_node_or_null(n) if dress != null else null
		var c: int = int(g.get_meta("count", 0)) if g != null else 0
		got.append("%s %d" % [n, c])
		all_there = all_there and g != null and c >= want[n] and g.get_child_count() > 0
	_say(all_there, "everything is there (at least %s): %s" % [want, ", ".join(got)])
	if dress == null:
		return
	var space := set_node.get_world_3d().direct_space_state
	var ground := func(x: float, z: float, past_dress: bool) -> float:
		var q := PhysicsRayQueryParameters3D.create(set_node.to_global(Vector3(x, 40.0, z)), set_node.to_global(Vector3(x, -20.0, z)))
		if past_dress and body != null:
			q.exclude = [body.get_rid()]
		var hit := space.intersect_ray(q)
		return -99.0 if hit.is_empty() else set_node.to_local(hit["position"]).y
	var feet := func(n: String) -> Array:
		var g: Node = dress.get_node_or_null(n)
		var out: Array = []
		if g != null:
			var f: PackedVector3Array = g.get_meta("feet", PackedVector3Array())
			var t: PackedFloat32Array = g.get_meta("tops", PackedFloat32Array())
			for i in f.size():
				out.append([dress.transform * f[i], dress.transform.origin.y + t[i]])
		return out
	# Trees stand on the banks' top, out of the water.
	var worst := 0.0
	var wet := 0
	var trees: Array = feet.call("WaterTrees") + feet.call("BankTrees")
	var worst_at := Vector3.ZERO
	for f in trees:
		var g: float = ground.call(f[0].x, f[0].z, true)
		if absf(f[0].y - g) > worst:
			worst_at = Vector3(f[0].x, g, f[0].z)
		worst = maxf(worst, absf(f[0].y - g))
		if g < TAIL + 1.0:
			wet += 1
	_say(trees.size() > 0 and worst < 0.3 and wet == 0, "the %d trees stand on the banks: their feet at most %.2f m off the ground (at %s, the ground there), %d by or in the water" % [trees.size(), worst, worst_at.snapped(Vector3.ONE * 0.01), wet])
	# Reeds and edge rocks stand at the water's edge: at the water's level, or on the ground
	# where that is higher, never up on the bank's top.
	var off := 0.0
	var high := 0
	var edge: Array = feet.call("Reeds") + feet.call("EdgeRocks")
	for f in edge:
		var water := 2.62 if f[0].z < -1.0 else TAIL
		var g: float = ground.call(f[0].x, f[0].z, true)
		off = maxf(off, absf(f[0].y + 0.05 - maxf(g, water)))
		if maxf(g, water) > water + 1.3:
			high += 1
	_say(edge.size() > 0 and off < 0.3 and high == 0, "the %d reeds and rocks stand at the water's edge: their feet at most %.2f m off the water or the ground, %d up on the bank" % [edge.size(), off, high])
	# The ledges below the falls are solid at their tops; some stand dry.
	var miss := 0.0
	var dry := 0
	var ledges: Array = feet.call("Ledges")
	for f in ledges:
		miss = maxf(miss, absf(ground.call(f[0].x, f[0].z, false) - f[1]))
		if f[1] > TAIL + 0.1:
			dry += 1
	_say(ledges.size() > 0 and miss < 0.1 and dry >= 3, "the %d ledges below the falls are solid at their tops (a ray finds them within %.2f m), %d of them dry above the water" % [ledges.size(), miss, dry])
	# Nothing stands where the place must stay open (rectangles in the set's frame, the
	# tool's own, not the scene's list: the bridge's deck and approaches, the mill and its
	# street, the falls' foot, the creek's open channel).
	var keep := [[-66.0, 74.0, -14.0, -5.0, "the bridge"], [44.0, 90.0, -25.0, 30.0, "the mill and its street"],
		[-33.0, 44.0, -2.5, 4.0, "the falls' foot"], [-5.0, 5.0, -125.0, 45.0, "the open channel"]]
	var inside: Array = []
	for n in want:
		for f in feet.call(n):
			for r in keep:
				if f[0].x >= r[0] and f[0].x <= r[1] and f[0].z >= r[2] and f[0].z <= r[3]:
					inside.append("%s in %s" % [n, r[4]])
	_say(inside.is_empty(), "nothing stands on the bridge, the mill's street, the falls' foot or the open channel%s" % ("" if inside.is_empty() else ": " + ", ".join(inside.slice(0, 6))))
	# A ledge is up to 8 x 5 m and turned any way, so its middle being clear says little: each
	# slab's solid box, corner by corner in the set's frame, must keep out of the same places
	# (item 36, Vera's finding on Windows 75).
	var reach: Array = []
	var slabs := 0
	var worst_in := 0.0
	for cs in (body.get_children() if body != null else []):
		if not (cs is CollisionShape3D and str(cs.name).begins_with("Ledge") and cs.shape is BoxShape3D):
			continue
		slabs += 1
		var sz: Vector3 = cs.shape.size
		var poly := PackedVector2Array()
		for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var p: Vector3 = dress.transform * cs.transform * Vector3(c.x * sz.x * 0.5, 0.0, c.y * sz.z * 0.5)
			poly.append(Vector2(p.x, p.z))
		for r in keep:
			var rect := PackedVector2Array([Vector2(r[0], r[2]), Vector2(r[1], r[2]), Vector2(r[1], r[3]), Vector2(r[0], r[3])])
			var cut: Array = Geometry2D.intersect_polygons(poly, rect)
			if not cut.is_empty():
				var deep := 0.0                  # how far the slab reaches in past the place's nearest edge
				for q in cut[0]:
					deep = maxf(deep, minf(minf(q.x - r[0], r[1] - q.x), minf(q.y - r[2], r[3] - q.y)))
				worst_in = maxf(worst_in, deep)
				reach.append("%s reaches %.2f m into %s" % [cs.name, deep, r[4]])
	_say(slabs >= want["Ledges"] and reach.is_empty(), "the %d ledges' whole footprints keep out of those places too%s" % [slabs,
		"" if reach.is_empty() else ": %d reach in, the deepest %.2f m (%s)" % [reach.size(), worst_in, ", ".join(reach.slice(0, 4))]])


## The village round the mill (Windows 76): feet, rects and rays in the set's frame. Rays down
## past the village's own solid parts find the ground round each building.
func _night_glass(set_node: Node3D) -> void:
	var ng: Node = set_node.get_node_or_null("NightGlass")
	if ng != null and "--millplace-noglass" in OS.get_cmdline_user_args():
		ng.undo()
	var mill: Node3D = set_node.find_child("Mill", true, false) as Node3D
	var panes := 0
	var lit := 0
	var surfaces := 0
	if mill != null:
		for mi: MeshInstance3D in mill.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for i in mi.mesh.get_surface_count():
				var m := mi.get_active_material(i) as ShaderMaterial    # what is drawn: an override wins
				if m == null or m.shader == null or not m.shader.code.contains("oc_night"):
					continue
				surfaces += 1
				var arrays: Array = mi.mesh.surface_get_arrays(i)
				var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				var cols = arrays[Mesh.ARRAY_COLOR]
				if cols == null:
					continue
				# A pane's corners share a colour: count them by where they are, in 0.5 m cells.
				var seen := {}
				for v in verts.size():
					var key := Vector3i((verts[v] * 2.0).floor())
					if not seen.has(key):
						seen[key] = cols[v].r > 0.5
				panes += seen.size()
				for k in seen:
					if seen[k]:
						lit += 1
	var share := float(lit) / maxf(1.0, float(panes))
	_say(surfaces > 0 and panes >= 20 and share > 0.2 and share < 0.7, "the mill's glass is lit at night: %d surfaces drawn by the night shader, %d of %d places on it lit (%.0f%%)%s" % [surfaces, lit, panes, share * 100.0, (", %d panes in all" % ng.panes) if ng != null else ", no NightGlass"])
	await _night(set_node)


## P58, the village at night: the motor room's windows all lit (MotorGlass, role glass_motor);
## street lamps on the banks, lit when the city's lamps are and dark when not, clear of the
## buildings and of the street's carriageway; the falls' spray dimmed by the night (it glowed as
## white blocks). --millplace-nonight undoes all three: each verdict must FAIL.
func _night(set_node: Node3D) -> void:
	var brk := "--millplace-nonight" in OS.get_cmdline_user_args()
	var mg: Node = set_node.get_node_or_null("MotorGlass")
	var sg: Node = set_node.get_node_or_null("StoreGlass")
	var village: Node = set_node.get_node_or_null("Village")
	var banks: Node = set_node.get_node_or_null("Banks")
	var falls: Node = set_node.find_child("Falls", true, false)
	if brk:
		for g in [mg, sg]:
			if g != null:
				g.undo()
				g.panes = 0
				g.lit = 0
		if village != null:
			village.lamps = []
			village.lanterns = []
			village.build()
		if falls != null and falls.mist != null:
			falls.mist.draw_pass_1.material = StandardMaterial3D.new()
	# The motor room's glass: every pane lit, drawn by the night shader.
	var drawn := 0
	if mg != null and set_node.find_child("Mill", true, false) != null:
		for mi: MeshInstance3D in set_node.find_child("Mill", true, false).find_children("*", "MeshInstance3D", true, false):
			for i in (mi.mesh.get_surface_count() if mi.mesh else 0):
				var m := mi.get_active_material(i) as ShaderMaterial
				if m != null and m.shader != null and m.shader.code.contains("oc_night") and m.get_shader_parameter("lamp") == mg.lamp:
					drawn += 1
	_say(mg != null and drawn > 0 and mg.panes >= 3 and mg.lit == mg.panes, "the motor room's windows are lit at night, every one: %s" % (("%d of %d panes, %d surfaces drawn by the night shader" % [mg.lit, mg.panes, drawn]) if mg != null else "no MotorGlass"))
	var store_drawn := 0
	var store: Node = village.get_node_or_null("Buildings/store") if village != null else null
	if sg != null and store != null:
		for mi: MeshInstance3D in store.find_children("*", "MeshInstance3D", true, false):
			for i in (mi.mesh.get_surface_count() if mi.mesh else 0):
				var m := mi.get_active_material(i) as ShaderMaterial
				if m != null and m.shader != null and m.shader.code.contains("oc_night"):
					store_drawn += 1
	_say(sg != null and store_drawn > 0 and sg.panes >= 3 and sg.lit == sg.panes, "the store's windows are lit at night, every one: %s" % (("%d of %d panes, %d surfaces drawn by the night shader" % [sg.lit, sg.panes, store_drawn]) if sg != null else "no StoreGlass"))
	# The street lamps.
	var lamps: Array = []
	var holder: Node = village.get_node_or_null("Lamps") if village != null else null
	if holder != null:
		lamps = holder.get_children()
	var off_banks: Array = []
	var in_way: Array = []
	var glass_ok := 0
	var feet: Array = village.get_meta("feet", []) if village != null else []
	for l: Node3D in lamps:
		var p := l.position
		if banks == null or absf(p.y - float(banks.height_at(p.x, p.z))) > 0.3:
			off_banks.append(str(l.name))
		if p.x > 74.0 and p.x < 81.0 and p.z > -110.0 and p.z < 38.0:
			in_way.append("%s on the main street" % l.name)
		for f in feet:
			if absf(p.x - float(f[1])) < float(f[4]) * 0.5 + 0.3 and absf(p.z - float(f[3])) < float(f[5]) * 0.5 + 0.3:
				in_way.append("%s in %s" % [l.name, f[0]])
		for mi: MeshInstance3D in l.find_children("*", "MeshInstance3D", true, false):
			for i in (mi.mesh.get_surface_count() if mi.mesh else 0):
				var m := mi.get_active_material(i) as ShaderMaterial
				if m != null and m.shader != null and m.shader.code.contains("EMISSION = glow"):
					glass_ok += 1
	var lights: Array = []
	for l in lamps:
		lights.append_array(l.find_children("*", "OmniLight3D", true, false))
	# The covered bridge's lanterns, at its portals and its middle (over the deck, under the roof).
	var hung: Array = village.get_node("Lanterns").get_children() if village != null and village.has_node("Lanterns") else []
	var bridge: Node3D = set_node.find_child("Bridge", true, false) as Node3D
	var under_roof := 0
	for h: Node3D in hung:
		lights.append_array(h.find_children("*", "OmniLight3D", true, false))
		if bridge != null:
			var q := bridge.to_local(h.global_position)
			if absf(q.x) < 40.0 and absf(q.z) < 3.8 and q.y > 3.0 and q.y < 5.2:
				under_roof += 1
	_say(hung.size() >= 3 and under_roof >= 3, "the covered bridge has lanterns: %d, %d of them over its deck under its roof" % [hung.size(), under_roof])
	var on_ok := false
	var off_ok := false
	if village != null and not lights.is_empty():
		village._switch(true)
		on_ok = lights.all(func(x): return x.visible)
		village._switch(false)
		off_ok = lights.all(func(x): return not x.visible)
		village._switch(Daylight.lamps)
	_say(lamps.size() >= 8 and lights.size() == lamps.size() + hung.size() and glass_ok >= lamps.size() and off_banks.is_empty() and in_way.is_empty() and on_ok and off_ok,
		"the village has street lamps on the banks, lit with the city's: %d lamps, %d lights, %d glowing glasses; on with the lamps %s, off without %s%s%s" % [lamps.size(), lights.size(), glass_ok, on_ok, off_ok,
		"" if off_banks.is_empty() else "; not on the banks: " + ", ".join(off_banks), "" if in_way.is_empty() else "; in the way: " + ", ".join(in_way)])
	# The spray.
	var spray_ok := false
	if falls != null and falls.mist != null:
		var sm = falls.mist.draw_pass_1.material
		spray_ok = sm is ShaderMaterial and sm.shader.code.contains("oc_night") and float(sm.get_shader_parameter("night")) < 0.5
	_say(spray_ok, "the falls' spray is dimmed by the night, not unshaded white: %s" % ("its material follows oc_night" if spray_ok else "it does not"))
	await get_tree().process_frame


func _village(set_node: Node3D) -> void:
	var args := OS.get_cmdline_user_args()
	var v: Node3D = set_node.get_node_or_null("Village") as Node3D
	if v != null and "--millplace-novillage" in args:
		v.free()
		v = null
	if v != null and "--millplace-villageoff" in args:
		v.position.y += 2.0
	await get_tree().physics_frame
	await get_tree().physics_frame
	var feet: Array = v.get_meta("feet", []) if v != null else []
	var ids: Array = feet.map(func(f): return str(f[0]))
	var houses := ids.filter(func(i): return i.begins_with("house")).size()
	var solid: StaticBody3D = v.find_child("BuildingSolid", true, false) as StaticBody3D if v != null else null
	var street: Node = v.get_node_or_null("MainStreet") if v != null else null
	var green: Node = v.get_node_or_null("Green") if v != null else null
	_say(houses >= 8 and "store" in ids and "church" in ids and solid != null and street != null and green != null,
		"the village is there: %d houses, %s, %s, %s, the street %s, the green %s" % [houses,
		"the store" if "store" in ids else "NO store", "the church" if "church" in ids else "NO church",
		"solid (%d shapes)" % solid.get_child_count() if solid != null else "NOT solid", street != null, green != null])
	if v == null:
		return
	var space := set_node.get_world_3d().direct_space_state
	var skip: Array = []
	for b in v.find_children("*", "StaticBody3D", true, false):
		skip.append((b as StaticBody3D).get_rid())
	var ground := func(x: float, z: float) -> float:
		var q := PhysicsRayQueryParameters3D.create(set_node.to_global(Vector3(x, 40.0, z)), set_node.to_global(Vector3(x, -20.0, z)))
		q.exclude = skip
		var hit := space.intersect_ray(q)
		return -99.0 if hit.is_empty() else set_node.to_local(hit["position"]).y
	var lift := v.position.y
	# Every building's foot meets the ground round it (a ray 0.6 m out from each corner), none
	# floats or is sunk more than its footing hides, none stands in the water.
	var worst := 0.0
	var worst_id := ""
	var wet := 0
	for f in feet:
		var y: float = f[2] + lift
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				var g: float = ground.call(f[1] + sx * (f[4] * 0.5 + 0.6), f[3] + sz * (f[5] * 0.5 + 0.6))
				var off: float = y - g
				if off > worst:
					worst = off
					worst_id = f[0]
				if g < 2.62 + 0.5:
					wet += 1
	_say(feet.size() > 0 and worst < 0.3 and wet == 0,
		"the %d buildings stand on the ground: a foot at most %.2f m over the ground round it (%s), %d corners by the water" % [feet.size(), worst, worst_id, wet])
	var spread := 0.0
	for f in feet:
		spread = maxf(spread, f[7])
	_say(spread < 1.5, "the ground under each building falls at most %.2f m (its footing hides 2.0)" % spread)
	# Solid: a ray down through each building's middle stops on it, not on the ground.
	var hollow: Array = []
	for f in feet:
		var q := PhysicsRayQueryParameters3D.create(set_node.to_global(Vector3(f[1], 40.0, f[3])), set_node.to_global(Vector3(f[1], -20.0, f[3])))
		var hit := space.intersect_ray(q)
		var top: float = -99.0 if hit.is_empty() else set_node.to_local(hit["position"]).y
		if top < f[2] + lift + f[6] * 0.8:
			hollow.append(f[0])
	_say(hollow.is_empty(), "every building is solid (a ray down its middle stops on it)%s" % ("" if hollow.is_empty() else ": not " + ", ".join(hollow)))
	# Clear of each other (the church's tower may touch its nave), of the street, the bridge's
	# road, the mill (its frame, porch and wing) and the creek.
	var keep := [[74.0, 81.0, -110.0, 42.0, "the street"], [40.0, 74.0, -14.0, -5.0, "the bridge's road"],
		[49.5, 65.5, -9.0, 12.0, "the mill"], [-200.0, 49.0, -200.0, 200.0, "the creek"]]
	var clash: Array = []
	for i in feet.size():
		var a: Array = feet[i]
		var ra := Rect2(a[1] - a[4] * 0.5, a[3] - a[5] * 0.5, a[4], a[5])
		for r in keep:
			if ra.grow(-0.01).intersects(Rect2(r[0], r[2], r[1] - r[0], r[3] - r[2])):
				clash.append("%s on %s" % [a[0], r[4]])
		for j in range(i + 1, feet.size()):
			var b: Array = feet[j]
			if ra.grow(-0.01).intersects(Rect2(b[1] - b[4] * 0.5, b[3] - b[5] * 0.5, b[4], b[5])):
				clash.append("%s on %s" % [a[0], b[0]])
	_say(clash.is_empty(), "the buildings keep clear of each other, the street, the bridge's road, the mill and the creek%s" % ("" if clash.is_empty() else ": " + ", ".join(clash.slice(0, 6))))
	# The main street runs level along the bank, its surface just over the ground.
	var along: Array = []
	var over := 0.0
	for z in [-105.0, -60.0, -20.0, 10.0, 40.0]:
		var g: float = ground.call(77.5, z)
		along.append(g)
	var r: Array = street.get_meta("rect", [])
	var mesh: Mesh = (street as MeshInstance3D).mesh
	var aabb := mesh.get_aabb()
	over = aabb.position.y + lift - (along.min() as float)
	_say(along.max() - along.min() < 0.3 and absf(over - 0.05) < 0.1 and r.size() == 4,
		"the main street runs level along the bank: the ground under it %s, its surface %.2f over it" % [", ".join(along.map(func(x): return "%.2f" % x)), over])


## Windows 92, from walaby's reference photographs: the porch's ramps, the deck and boardwalk with
## rails, the garden millstones, the yard's wear (art/mill.py) and the store walked into
## (art/mill_store.py, put in the village by core/blocks/village.gd). Places in the models' own
## frames, as their scripts give them.
const PY := 0.3                                   # art/mill.py: the porch deck's top
const PZ := 9.0                                   # the porch's front (S + 3.5)
const FRONT_RAMP_X := -3.45
const FRONT_RAMP2_X := 3.45
const DOOR_X := -2.8
const UPRIGHT := [Vector2(-5.6, 9.35), Vector2(5.2, 9.35)]
const STORE_DOOR_Z := 6.0                         # art/mill_store.py: the front wall (S)
const COUNTER_FRONT := Vector2(2.0, 1.0)
const GEN_AT := Vector2(9.45, -3.05)              # art/mill.py: the motor's drum in the tower's first floor (item 67)

var walk_holder: Node3D


func _reference(set_node: Node3D) -> void:
	var args := OS.get_cmdline_user_args()
	var v: Node3D = set_node.get_node_or_null("Village") as Node3D
	if v != null and "--millplace-boxstore" in args:
		var list: Array = v.buildings.duplicate(true)
		for b in list:
			if str(b.get("id", "")) == "store":
				b.erase("model")
				b["color"] = "#e8dcc0"
				b["door"] = "west"
		v.buildings = list
		v.build()
		for i in 3:
			await get_tree().physics_frame
	var mill: Node3D = set_node.find_child("Mill", true, false) as Node3D
	if mill == null:
		_say(false, "the mill is in the placed set")
		return
	var mt := mill.global_transform * Transform3D(Basis(), Vector3(0, 0, 28))      # the block puts the model 28 m along its z
	var floor_y := mt.origin.y
	walk_holder = Node3D.new()
	walk_holder.name = "RefWalkers"
	set_node.add_child(walk_holder)
	var space := set_node.get_world_3d().direct_space_state

	# Up the front ramp onto the porch, in through the main door and down its inside ramp.
	var p := _walker(mt * Vector3(FRONT_RAMP_X, 0.2, PZ + 5.0))
	var r1 := await _go(p, mt * Vector3(FRONT_RAMP_X, 0, PZ - 1.2), 8.0)
	var on_porch := _feet(p) - floor_y
	var r2 := await _go(p, mt * Vector3(DOOR_X, 0, 6.5), 4.0)
	var r3 := await _go(p, mt * Vector3(DOOR_X, 0, 1.9), 6.0)
	var inside := _feet(p) - floor_y
	_say(r1 and r2 and r3 and absf(on_porch - PY) < 0.08 and absf(inside) < 0.08,
		"up the porch's front ramp (feet %.2f over the street on the porch, %.2f wanted) and in by the main door down its ramp to the ground floor (feet %.2f)%s" % [on_porch, PY, inside, "" if r1 and r2 and r3 else " BLOCKED at %s" % ["the ramp" if not r1 else ("the door" if not r2 else "the inside ramp")]])
	p.free()
	# The second front ramp, east of the door.
	var q := _walker(mt * Vector3(FRONT_RAMP2_X, 0.2, PZ + 5.0))
	var r4 := await _go(q, mt * Vector3(FRONT_RAMP2_X, 0, PZ - 1.2), 8.0)
	var east := _feet(q) - floor_y
	_say(r4 and absf(east - PY) < 0.08, "up the porch's second front ramp, east of the door: feet %.2f over the street%s" % [east, "" if r4 else " BLOCKED"])
	q.free()
	# Along the porch onto the deck, the boardwalk, out to its landing; never lower than the boards.
	var w := _walker(mt * Vector3(-5.5, PY + 0.2, 7.5))
	var lows := [INF]                  # an array: a lambda keeps its own copy of a plain local
	var reached := true
	for goal in [Vector3(-10.0, 0, 6.5), Vector3(-12.3, 0, 1.0), Vector3(-12.3, 0, -10.3)]:
		var ok: bool = await _go(w, mt * goal, 8.0, func(): lows[0] = minf(lows[0], _feet(w) - floor_y))
		reached = reached and ok
	var landing := mt.affine_inverse() * w.global_position
	var low: float = lows[0]
	_say(reached and absf(low - PY) < 0.08 and landing.z < -9.2,
		"along the porch, the deck and the boardwalk to its landing over the bank (%.1f, %.1f): the feet never lower than %.2f over the street (the boards %.2f), the tailrace under it%s" % [landing.x, landing.z, low, PY, "" if reached else " BLOCKED"])
	# The rail: walked off the boardwalk's side, it holds.
	await _go(w, mt * Vector3(-12.3, 0, -4.0), 5.0)
	await _go(w, mt * Vector3(-17.0, 0, -4.0), 3.0)
	var held := mt.affine_inverse() * w.global_position
	_say(held.x > -13.3 and absf(_feet(w) - floor_y - PY) < 0.08, "the boardwalk's rail holds a person walked off its side: at x %.2f (the rail at -13.3), feet %.2f" % [held.x, _feet(w) - floor_y])
	w.free()
	# The old millstones stood on edge are solid; the stack by the east ramp too.
	var tops: Array = []
	for u in UPRIGHT + [Vector2(7.9, 12.0)]:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(mt * Vector3(u.x, 3.0, u.y), mt * Vector3(u.x, -1.0, u.y)))
		tops.append(-1.0 if hit.is_empty() else hit["position"].y - floor_y)
	_say(tops[0] > 0.9 and tops[1] > 0.9 and tops[2] > 0.4, "the old millstones in the yard are solid: on edge %.2f and %.2f m tall, the stack %.2f" % [tops[0], tops[1], tops[2]])
	# The yard's wear, drawn over the gravel.
	var yard: MeshInstance3D = v.get_node_or_null("MillYard") as MeshInstance3D if v != null else null
	var worn: Array = []
	for n in ["YardWorn", "YardPath", "YardPathEast", "YardRutNorth", "YardRutSouth"]:
		var g: Node = v.get_node_or_null(n) if v != null else null
		if g != null and yard != null and float(g.get_meta("lift", 0.0)) > float(yard.get_meta("lift", 0.0)):
			worn.append(n)
	_say(worn.size() == 5, "the gravel yard's wear is drawn over it: %s" % ", ".join(worn))

	# Item 67: the motor tower's first floor, on the shore at the dam's end, is the motor room,
	# walked into from the mill's ground floor through the door in its east wall; the motor (the
	# generator, art/mill.py GEN_AT) stands in it, under a ceiling, with its lamp lit.
	var mw := _walker(mt * Vector3(4.0, 0.2, -2.2))
	var m1 := await _go(mw, mt * Vector3(6.2, 0, -2.2), 4.0)
	var m2 := await _go(mw, mt * Vector3(7.9, 0, -2.2), 4.0) and await _go(mw, mt * Vector3(8.4, 0, -0.6), 4.0)
	var in_room := mt.affine_inverse() * mw.global_position
	var mfeet := _feet(mw) - floor_y
	var to_motor := space.intersect_ray(PhysicsRayQueryParameters3D.create(mt * Vector3(in_room.x, 1.0, in_room.z), mt * Vector3(GEN_AT.x, 1.0, GEN_AT.y), 0xFFFFFFFF, [mw.get_rid()]))
	var motor_d: float = 99.0 if to_motor.is_empty() else mw.global_position.distance_to(to_motor["position"])
	var mup := space.intersect_ray(PhysicsRayQueryParameters3D.create(mt * Vector3(in_room.x, 1.0, in_room.z), mt * Vector3(in_room.x, 12.0, in_room.z), 0xFFFFFFFF, [mw.get_rid()]))
	var mceil: float = -1.0 if mup.is_empty() else (mt.affine_inverse() * mup["position"]).y
	var mlamp: Node = mill.find_child("MotorLamp", true, false)
	_say(m1 and m2 and in_room.x > 7.4 and absf(mfeet) < 0.08 and motor_d < 2.5 and absf(mceil - 3.0) < 0.15 and mlamp is OmniLight3D,
		"the motor room, the tower's first floor on the shore, is walked into from the mill's ground floor: at (%.2f, %.2f) in the mill's frame (the tower from x 7.3), feet %.2f; the motor %.2f m off, the ceiling at %.2f m (3.0), its lamp %s%s" % [in_room.x, in_room.z, mfeet, motor_d, mceil, "lit" if mlamp is OmniLight3D else "MISSING", "" if m1 and m2 else " BLOCKED at %s" % ("the mill's door" if not m1 else "the room")])
	mw.free()

	# The store, walked into from the street to the counter.
	var store: Node3D = v.find_child("store", true, false) as Node3D if v != null else null
	if store == null or not store.has_meta("walk_in"):
		_say(false, "the store is a model walked into (it is %s)" % ("missing" if store == null else "a solid box"))
		_say(false, "the store's room: no model")
		walk_holder.queue_free()
		return
	var st := store.global_transform
	var c := _walker(st * Vector3(0, 0.2, STORE_DOOR_Z + 5.0))
	var s1 := await _go(c, st * Vector3(0, 0, STORE_DOOR_Z - 1.0), 6.0)
	var s2 := await _go(c, st * Vector3(COUNTER_FRONT.x, 0, COUNTER_FRONT.y), 6.0)
	var at := st.affine_inverse() * c.global_position
	var foot := at.y - 0.9
	_say(s1 and s2 and absf(foot) < 0.08, "the store is walked into from the street, through its door to the counter: at (%.2f, %.2f) in the store, feet %.2f%s" % [at.x, at.z, foot, "" if s1 and s2 else " BLOCKED"])
	c.free()
	var from := st * Vector3(COUNTER_FRONT.x, 1.2, COUNTER_FRONT.y)
	var up := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, st * Vector3(COUNTER_FRONT.x, 12.0, COUNTER_FRONT.y)))
	var ceiling: float = -1.0 if up.is_empty() else (st.affine_inverse() * up["position"]).y
	var counter := space.intersect_ray(PhysicsRayQueryParameters3D.create(st * Vector3(COUNTER_FRONT.x, 0.8, COUNTER_FRONT.y), st * Vector3(COUNTER_FRONT.x + 4.0, 0.8, COUNTER_FRONT.y)))
	var cd: float = 99.0 if counter.is_empty() else from.distance_to(counter["position"] + Vector3(0, 0.4, 0))
	var back := space.intersect_ray(PhysicsRayQueryParameters3D.create(st * Vector3(-0.5, 1.5, 0.0), st * Vector3(-0.5, 1.5, -8.0)))
	var bz: float = 99.0 if back.is_empty() else (st.affine_inverse() * back["position"]).z
	var lamps := store.find_children("*", "OmniLight3D", false, false).size()
	_say(absf(ceiling - 3.6) < 0.1 and cd < 1.6 and bz > -5.8 and bz < -5.0 and lamps == 3,
		"the store's room: its ceiling at %.2f m (3.6), the counter %.2f m in front of a customer, the back wall's shelves at z %.2f, %d lamps lit" % [ceiling, cd, bz, lamps])
	await _main_street(v)
	walk_holder.queue_free()


## Check each side of the duplex independently. Coordinates are in each model's frame.
func _main_street(v: Node3D) -> void:
	for row in [["pharmacy", 4], ["works_shelter", 1], ["garage", 3], ["cafe", 3], ["laundromat", 4], ["house_1", 3], ["house_4", 4], ["house_2", 0]]:
		var model := v.get_node_or_null("Buildings/" + str(row[0])) as Node3D
		var enterable := int(row[1]) > 0
		if model == null:
			_say(false, "missing village model " + str(row[0]))
			continue
		var lamps := model.find_children("*", "OmniLight3D", false, false).size()
		_say(lamps == row[1] and model.has_meta("walk_in") == enterable, "%s has %d lamps and walk_in %s" % [row[0], lamps, enterable])
		match str(row[0]):
			"pharmacy":
				# From the apron to the till and pickup window, then into the private room.
				await _through(model, [Vector2(1.45, 10), Vector2(1.15, -0.05),
					Vector2(-0.8, -0.05), Vector2(-2.48, 0.18), Vector2(-2.48, -1.3)])
				# Check the delivery entrance independently of the shop.
				await _through(model, [Vector2(3.02, -5.2), Vector2(3.02, -3.25)])
			"works_shelter":
				# Enter the standing bay, cross the reserved seat bay, leave for the Green.
				await _through(model, [Vector2(0.9, 8), Vector2(0.9, -0.32),
					Vector2(0.9, 0.57), Vector2(-0.9, 0.57), Vector2(-0.9, 2.5), Vector2(-4, 2.5)])
			"garage":
				# Walk the vehicle bay, turn back and leave through the side door.
				await _through(model, [Vector2(-0.35, 10), Vector2(-0.35, -1.9),
					Vector2(-0.35, 2.18), Vector2(3.8, 2.18)])
			"laundromat":
				# Pass either side of the folding table, then leave by the service door.
				for x in [-1.5, 1.45]:
					await _through(model, [Vector2(0, 10), Vector2(0, 2.1), Vector2(x, 2.1),
						Vector2(x, -2.4), Vector2(0, -2.4), Vector2(0, -5)])
			"cafe":
				await _through(model, [Vector2(0, 10), Vector2(0, -0.3), Vector2(2.45, -0.3), Vector2(2.45, -5)])
			"house_1":
				await _through(model, [Vector2(0, 11), Vector2(0, 1), Vector2(1.55, 1), Vector2(1.55, -6)])
			"house_4":
				for x in [-4.35, 4.35]:
					await _through(model, [Vector2(x, 12), Vector2(x, -6)])
			"house_2":
				for door: Vector3 in [Vector3(0, 0, 4), Vector3(1.55, 0, -5.35)]:
					var side := signf(door.z)
					var walker := _walker(model.to_global(door + Vector3(0, 0, 3 * side)))
					var crossed := await _go(walker, model.to_global(door - Vector3(0, 0, side)), 2.0)
					var gap := (model.to_local(walker.global_position).z - door.z) * side
					_say(not crossed and absf(gap - 0.35) < 0.12, "boarded door at %.2f stops the walker %.2f m outside" % [door.z, gap])
					walker.free()


func _through(model: Node3D, route: Array) -> void:
	var walker := _walker(model.to_global(Vector3(route[0].x, 0, route[0].y)))
	var reached := 0
	for point: Vector2 in route.slice(1):
		if not await _go(walker, model.to_global(Vector3(point.x, 0, point.y)), 8.0):
			break
		reached += 1
	_say(reached == route.size() - 1, "%s route from %s, %d stops, ended at %s" % [model.name, route[0], reached, model.to_local(walker.global_position)])
	walker.free()


## Item 218 (walaby, 2026-12-07: "I would like an interior on the church at the old mill, please"):
## the church (art/mill_church.py, a model in the village) walked into. --millplace-church runs this
## alone; --millplace-boxchurch makes it a solid box again, to see these fail.
const CH_DOOR_Z := 10.0                           # art/mill_church.py: the tower's front (TF)
const CH_ARCH_Z := 5.0                            # the nave's front wall (NF)
const CH_CHANCEL_Z := -7.0
const CH_CHANCEL_H := 0.3
const CH_ALTAR := Vector3(0.0, 0.0, -9.35)        # 2.2 wide, 0.9 deep, 1.0 high, on the chancel against the east wall
const CH_PEWS := [3.0, 1.7, 0.4, -0.9, -2.2, -3.5, -4.8]
const CH_WINDOWS := [-8.2, -5.0, -1.6, 1.9]
const CH_EAVES := 6.5
const WallWalk := preload("res://tools/wall_walk.gd")


func _church(set_node: Node3D) -> void:
	var args := OS.get_cmdline_user_args()
	var v: Node3D = set_node.get_node_or_null("Village") as Node3D
	if v != null and "--millplace-boxchurch" in args:
		var list: Array = v.buildings.duplicate(true)
		for b in list:
			if str(b.get("id", "")) == "church":
				b.erase("model")
				b["color"] = "#f0ece2"
				b["door"] = "west"
		v.buildings = list
		v.build()
		for i in 3:
			await get_tree().physics_frame
	var church: Node3D = v.find_child("church", true, false) as Node3D if v != null else null
	var ids: Array = (v.get_meta("feet", []) as Array).map(func(f): return str(f[0])) if v != null else []
	_say(church != null and church.has_meta("walk_in") and not "church_nave" in ids and not "church_tower" in ids,
		"C1 the church is one model walked into, tower and nave (it is %s)" % ("missing" if church == null else ("the model" if church.has_meta("walk_in") else "a solid box")))
	var me: Node3D = main.local_player()
	if church == null or not church.has_meta("walk_in") or me == null:
		_say(false, "C2 the church's inside: no model or no player")
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var ct := church.global_transform.orthonormalized()
	var back := ct.affine_inverse()
	var space := church.get_world_3d().direct_space_state
	for i in 30:
		me.global_position = ct * Vector3(0, 0.3, CH_DOOR_Z + 6.0)
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	# C2: in from the street, through the tower's door and porch, down the aisle, up onto the chancel.
	var route := [Vector3(0, 0, CH_DOOR_Z + 1.0), Vector3(0, 0, CH_DOOR_Z - 1.5), Vector3(0, 0, CH_ARCH_Z - 1.0), Vector3(0, 0, CH_CHANCEL_Z + 0.8), Vector3(0, 0, -8.1)]
	var got := 0
	for p: Vector3 in route:
		if await _player_go(me, ct, p, 8.0):
			got += 1
		else:
			break
	var at: Vector3 = back * me.global_position
	_say(got == route.size() and absf(at.y - CH_CHANCEL_H) < 0.1, "C2 the player walks in from the street through the tower's door and porch, down the aisle and up onto the chancel before the altar: at (%.2f, %.2f), feet %.2f m (%.2f wanted)%s" % [at.x, at.z, at.y, CH_CHANCEL_H, "" if got == route.size() else " BLOCKED before stop %d" % (got + 1)])
	# C3: what is drawn is solid where it stands.
	var ray := func(a: Vector3, b: Vector3) -> Vector3:
		var q := PhysicsRayQueryParameters3D.create(ct * a, ct * b)
		q.exclude = [me.get_rid()]
		var hit := space.intersect_ray(q)
		return Vector3(99, 99, 99) if hit.is_empty() else back * hit["position"]
	var altar: Vector3 = ray.call(Vector3(0, 0.9, -7.5), Vector3(0, 0.9, -11.0))
	var pew_hits := 0
	for z: float in CH_PEWS:
		for s in [-1.0, 1.0]:
			var h: Vector3 = ray.call(Vector3(0, 0.25, z + 0.22), Vector3(s * 4.0, 0.25, z + 0.22))
			pew_hits += 1 if absf(absf(h.x) - 0.8) < 0.06 else 0
	var ceiling: Vector3 = ray.call(Vector3(0, 1.5, -2.0), Vector3(0, 12.0, -2.0))
	var panes := 0
	for z: float in CH_WINDOWS:
		for s in [-1.0, 1.0]:
			var h: Vector3 = ray.call(Vector3(s * 3.6, 2.8, z), Vector3(s * 6.0, 2.8, z))
			panes += 1 if absf(absf(h.x) - 4.35) < 0.08 else 0
	var east: Vector3 = ray.call(Vector3(0, 4.0, -8.0), Vector3(0, 4.0, -12.0))
	panes += 1 if absf(east.z + 9.85) < 0.08 else 0
	var pulpit: Vector3 = ray.call(Vector3(-1.0, 0.9, -6.1), Vector3(-5.0, 0.9, -6.1))
	_say(absf(altar.z + 8.9) < 0.08 and pew_hits == CH_PEWS.size() * 2 and absf(ceiling.y - (CH_EAVES - 0.2)) < 0.1 and panes == 9 and absf(pulpit.x + 2.8) < 0.08,
		"C3 solid where drawn: the altar's front at z %.2f (-8.9), %d of %d pews, the ceiling at %.2f m (%.1f), %d of 9 windows' glass, the pulpit at x %.2f (-2.8)" % [altar.z, pew_hits, CH_PEWS.size() * 2, ceiling.y, CH_EAVES - 0.2, panes, pulpit.x])
	var lamps := church.find_children("*", "OmniLight3D", false, false).size()
	_say(lamps == 4, "C4 the church's four lamps are lit: %d" % lamps)
	# C5: every wall of the nave and the tower walked, inside and out (tools/wall_walk.gd).
	var walk = WallWalk.new()
	walk.verbose = "--millplace-why" in args
	var pews_keep := [Rect2(0.8, -4.8, 2.6, 8.35), Rect2(-3.4, -4.8, 2.6, 8.35)]
	var nave: Dictionary = await walk.run(self, me, ct, {"w": -4.5, "e": 4.5, "n": -10.0, "s": 5.0, "t": 0.2,
		"outside": ["back", "west", "east"], "doors": [["front", 0.0, 1.8]], "drop": 1.45,
		"keep_out": pews_keep + [Rect2(-1.1, -9.8, 2.2, 0.9), Rect2(-4.3, -6.95, 1.5, 1.4), Rect2(2.7, -6.6, 0.6, 0.6),
			Rect2(-3.5, -7.2, 0.1, 0.1), Rect2(-1.4, -7.2, 0.1, 0.1), Rect2(1.3, -7.2, 0.1, 0.1), Rect2(3.4, -7.2, 0.1, 0.1)]})
	var tower: Dictionary = await walk.run(self, me, ct, {"w": -2.5, "e": 2.5, "n": 5.0, "s": 10.0, "t": 0.2,
		"outside": ["front", "west", "east"], "doors": [["front", 0.0, 1.6], ["back", 0.0, 1.8]],
		"keep_out": [Rect2(-0.86, 9.0, 0.06, 0.8), Rect2(0.8, 9.0, 0.06, 0.8)]})
	var stuck: Array = nave["stuck"] + tower["stuck"]
	var stalls: Array = nave["stalls"] + tower["stalls"]
	var risen: Array = nave["risen"] + tower["risen"]
	_say(stuck.is_empty() and risen.is_empty() and nave["pushes"] + tower["pushes"] > 80, "C5 the player walks into each of the church's walls, inside and out, and away again: %d of %d places stuck, %d lifted%s" % [stuck.size(), nave["pushes"] + tower["pushes"], risen.size(), (": " + "; ".join((stuck + risen).slice(0, 6))) if not (stuck + risen).is_empty() else ""])
	_say(nave["wedged"].is_empty() and nave["drops"] > 20, "C5 let fall by every wall of the nave (over the altar, the pulpit, the pews' ends), the player comes to rest standing, never held up in a gap narrower than itself: %d of %d held%s" % [nave["wedged"].size(), nave["drops"], (": " + "; ".join(nave["wedged"].slice(0, 6))) if not nave["wedged"].is_empty() else ""])
	_say(stalls.is_empty() and nave["hugs"] + tower["hugs"] >= 8, "C5 the player walks along each of the church's walls, inside and out, without being held: %d of %d stalled%s" % [stalls.size(), nave["hugs"] + tower["hugs"], (": " + "; ".join(stalls)) if not stalls.is_empty() else ""])


## The host's own player walked (move_fwd held, turned toward it) to a point in a frame; true if within 0.4 m.
func _player_go(me: Node3D, frame: Transform3D, local_goal: Vector3, seconds: float) -> bool:
	var goal := frame * local_goal
	var t := 0.0
	Input.action_press("move_fwd")
	var ok := false
	while t < seconds:
		var d := Vector3(goal.x - me.global_position.x, 0, goal.z - me.global_position.z)
		if d.length() < 0.4:
			ok = true
			break
		me.rotation.y = atan2(-d.x, -d.z)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	Input.action_release("move_fwd")
	for i in 6:
		await get_tree().physics_frame
	return ok


func _walker(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	walk_holder.add_child(body)
	body.global_position = at + Vector3(0, 0.95, 0)
	return body


func _feet(body: CharacterBody3D) -> float:
	return body.global_position.y - 0.9


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _go(body: CharacterBody3D, goal: Vector3, seconds: float, each: Callable = Callable()) -> bool:
	var left := seconds
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(goal.x - body.global_position.x, 0, goal.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var vel := flat.normalized() * 3.0
		body.velocity = Vector3(vel.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, vel.z)
		body.move_and_slide()
		if each.is_valid() and body.is_on_floor():
			each.call()
	return false


func _off_line(run: Array, p: Vector3) -> float:
	var best := INF
	for n in run.size() - 1:
		var q := Geometry2D.get_closest_point_to_segment(Vector2(p.x, p.z), Vector2(run[n][0], run[n][1]), Vector2(run[n + 1][0], run[n + 1][1]))
		best = minf(best, q.distance_to(Vector2(p.x, p.z)))
	return best


func _end() -> void:
	main.city.extra_anchors = []
	print("MILLPLACE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("MILLPLACE %s: %s" % ["ok" if ok else "FAIL", what])
