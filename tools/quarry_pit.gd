extends Node
## Development tool: Stanehollow's pit inside the rim (DEVLOG Windows 84, Part 2 and Part 3; Part 5,
## item 11; the PC's item 59), four block scenes written by tools/make_quarry_pit.py from
## art/quarry_pit.py's models.
##     -- --host --quarrybench --port=24601   mods/base/blocks/quarry_bench.tscn, [75, 53]
##     -- --host --quarrycrane --port=24601   mods/base/blocks/quarry_crane.tscn, [77, 53]
##     -- --host --quarryslip --port=24601    mods/base/blocks/quarry_slip.tscn,  [76, 55]
##     -- --host --quarryleap --port=24601    mods/base/blocks/quarry_leap.tscn,  [78, 56]
## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the city
## on ground of its own, and checks:
##   P1 (all) the scene is read under its name; its buildings are the ones listed; no streets and no
##      pavement ring; its things installed (a prop or a vehicle); the base map's square holds it;
##      the count of fence pieces;
##   P2 every fence piece solid;
##      the bench: the conveyor's belt solid at its middle and its rails marked for the grind (two
##      lines, rising FOOT_RISE over FOOT_RUN); the Drift's headwall solid across its bricked arch;
##      the cut blocks' top step at 3 m; the drill rig solid;
##      the crane: the mast solid; the block hanging from the jib, its bottom where the jib's tip and
##      the rope put it; the cut blocks;
##      the slip: the pump house's front solid and its door shut; the lorry solid, and on the map's
##      ramp its roof within 0.5 m under the Sump's water; the boat at the water's edge;
##      the Leap: the fence's gap open; a car driven at the fence beside the gap is stopped by it; a
##      car driven at 15 m/s through the gap goes over the ledge and falls into the water: when it
##      meets the Sump's surface (33 m under the rim) it is 3 m or more out from the face and over
##      the sump's hole (11 m of water);
##   P3 the bench: a person walks up the conveyor's belt from its foot to its top, and walks into the
##      magazine through its open door;
##      the crane: a person walks from the land through the fence's gap past the derrick to the bench;
##      the slip: nobody walks into the pump house through its shut door;
##      the Leap: a person walks from the land through the gap onto the ledge's outer end.
## Ends with PIT: PASS or FAIL. To see it fail: --pit-nofence leaves the fence out (P1, P2, the
## car at the fence), --pit-nogap fills the Leap's gap with fence (the car never reaches the water),
## --pit-fat walks a person too wide for the magazine's door and the gaps (P3), --pit-nosolid takes the
## solid out of every piece but the fence (P2, P3).
## --pit-shots (with a window) saves pictures to .test/quarry_pit/.

const BlockScene := preload("res://core/block_scene.gd")
const MAP := "res://mods/base/maps/region.json"
const O := Vector3(0, 600, 0)
# From tools/make_quarry_pit.py and art/quarry_pit.py.
const FOOT := Vector3(-22, 0, 18)
const HEAD := Vector3(-42, 0, 0)
const FOOT_RUN := 26.9
const FOOT_RISE := 4.2
const TAIL_Y := 6.0
const HEADWALL := Vector3(-18, 0, 3)
const HEADWALL_BACK := 9.0
const MAGAZINE := Vector3(30, 0, 12)
const MAG_S := 3.0
const RIG := Vector3(-9, 0, 30)
const STACK := Vector3(8, 0, 10)
const DERRICK := Vector3(0, 0, -37)
const JIB_LEN := 22.0
const JIB_PITCH := 30.0
const JIB_FOOT := 1.5
const HOOK_DROP := 7.0
const SLIP_TOP := Vector3(0, 0, -30)
const SLIP_FALL := 0.1
const LORRY_AT := Vector3(0, 0, 15)
const PUMP := Vector3(-22, 0, -25)
const PH_D := 4.0
const PH_DOOR_X := -1.2
const BOAT := Vector3(0, 0, -13)
const LEAP_A := Vector3(45, 0, 0)
const LEAP_B := Vector3(15, 0, 100)
const GAP := [30.0, 40.0]
const HOLE := [22.0, 82.0]
# The Old Hole's levels (Windows 84, Part 2; OLD_HOLE in tools/make_region.py), used where the map
# has no record yet.
const FLOOR_Y := 38.5
const WATER_Y := 37.0
const LEAP_DROP := 33.0                # from the land at the Leap (70) to the Sump's water (37)

var main: Node
var failed := 0
var holder: Node3D
var fat := false
var space: PhysicsDirectSpaceState3D
var kind := "bench"
var leap_u := (LEAP_B - LEAP_A).normalized()
var leap_n := Vector3(leap_u.z, 0, -leap_u.x)      # out of the pit (east)


func run(m: Node) -> void:
	main = m
	var args := OS.get_cmdline_user_args()
	fat = "--pit-fat" in args
	var no_fence := "--pit-nofence" in args
	var no_gap := "--pit-nogap" in args
	var no_solid := "--pit-nosolid" in args
	kind = "crane" if "--quarrycrane" in args else ("slip" if "--quarryslip" in args else ("leap" if "--quarryleap" in args else "bench"))
	while not main.in_game:
		await get_tree().physics_frame
	holder = Node3D.new()
	holder.name = "PitTest"
	main.add_child(holder)
	holder.global_position = O

	# --- P1
	var bname: String = {"bench": "quarry_bench", "crane": "quarry_crane", "slip": "quarry_slip", "leap": "quarry_leap"}[kind]
	var title: String = {"bench": "The Top Bench", "crane": "The Derrick", "slip": "The Slip", "leap": "The Leap"}[kind]
	var square: Array = {"bench": [75, 53], "crane": [77, 53], "slip": [76, 55], "leap": [78, 56]}[kind]
	var wanted: Array = {"bench": ["Magazine"], "crane": [], "slip": ["PumpHouse"], "leap": []}[kind]
	var scene := "res://mods/base/blocks/%s.tscn" % bname
	var block: Dictionary = BlockScene.read(scene)
	_say(not block.is_empty() and str(block.get("name", "")) == title, "P1 the block scene %s is read, its name %s" % [scene, block.get("name", "?")])
	var builds := {}
	for b in block.get("buildings", []):
		builds[str(b.get("id", ""))] = b
	var all_there: bool = builds.size() == wanted.size()
	for w in wanted:
		all_there = all_there and builds.has(w)
	_say(all_there, "P1 the buildings (level ground and a far box each) are [%s]: [%s]" % [", ".join(wanted), ", ".join(builds.keys())])
	_say(block.get("pavement_ring", true) == false and block.get("roads", true) == false, "P1 no streets of its own and no pavement ring")
	var things := {}
	for e in block.get("entities", []):
		var id := str(e.get("id", ""))
		things[id] = int(things.get(id, 0)) + 1
		var f := id.get_slice(":", 1)
		if not ResourceLoader.exists("res://mods/base/props/%s.json" % f) and not ResourceLoader.exists("res://mods/base/vehicles/%s.json" % f):
			_say(false, "P1 the thing %s is installed" % id)
	_say(things.size() >= 3, "P1 as data: things %s" % things)
	var map: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	var on_square := false
	for c in map.get("cells", []):
		var sq: Array = c.get("at", [])
		if sq.size() == 2 and int(sq[0]) == square[0] and int(sq[1]) == square[1]:
			on_square = str(c.get("block", "")) == "base:" + bname
	_say(on_square, "P1 the base map's square %s holds base:%s" % [square, bname])
	var hole := {}
	for ew in map.get("earthworks", []):
		if str(ew.get("name", "")) == "stanehollow_quarry":
			hole = ew

	var fence: Array = []      # [position, along (unit)]
	var conveyor: Node3D = null
	var turns := {}            # a piece's id -> its basis, as the scene turns it
	for pair in BlockScene.pieces(block):
		var entry: Dictionary = pair[0]
		var node: Node3D = pair[1]
		var fenced := str(entry["path"]).begins_with("Fence/")
		if fenced and no_fence:
			node.free()
			continue
		if no_solid and not fenced:
			for body in node.find_children("*", "CollisionObject3D", true, false):
				body.free()
		holder.add_child(node)
		node.transform = Transform3D(entry["basis"], Vector3(entry["pos"][0], entry["pos"][1], entry["pos"][2]))
		if fenced:
			fence.append([node.position, (entry["basis"] as Basis).x.normalized()])
		if str(entry["id"]) == "ConveyorFoot":
			conveyor = node
		turns[str(entry["id"])] = entry["basis"]
	if no_gap and kind == "leap":       # the made fault: two more fence pieces across the gap
		for s in [GAP[0] + 2.5, GAP[0] + 7.5]:
			var plug := (load("res://mods/base/models/quarry_fence.glb") as PackedScene).instantiate() as Node3D
			holder.add_child(plug)
			plug.transform = Transform3D(Basis(leap_u, Vector3.UP, leap_u.cross(Vector3.UP)), _leap(s, 2.5))
	var fence_wanted: int = {"bench": 13, "crane": 16, "slip": 0, "leap": 18}[kind]     # (the bench's 21 less the 8 over the quarry branch's cut: the PC's item 66)
	_say(no_fence or fence.size() == fence_wanted, "P1 the fence pieces: %d (%d wanted)" % [fence.size(), fence_wanted])
	if kind == "leap":
		_leap_ground()
	else:
		_ground(Vector3(0, -0.5, 0), Vector3(130, 1, 130), Basis.IDENTITY)
	for i in 10:
		await get_tree().physics_frame
	space = holder.get_world_3d().direct_space_state

	# --- P2: the fence first.
	if fence_wanted > 0:
		var hits := 0
		var looked := 0
		for f in fence:
			var at: Vector3 = f[0]
			var along: Vector3 = f[1]
			var across := along.cross(Vector3.UP).normalized()
			for u in [-1.8, 0.0, 1.8]:
				looked += 1
				hits += 1 if _hit(at + along * u + across * 1.5 + Vector3(0, 1.0, 0), at + along * u - across * 1.5 + Vector3(0, 1.0, 0)) else 0
		_say(looked >= fence_wanted * 3 and hits == looked, "P2 every piece of the fence is solid: %d of %d places" % [hits, looked])

	if kind == "bench":
		var dir := (HEAD - FOOT).normalized()
		var mid := FOOT + dir * (FOOT_RUN / 2)
		var belt := _down(mid, 40.0)
		var belt_want := TAIL_Y + FOOT_RISE / 2 + 0.06 / cos(atan(FOOT_RISE / FOOT_RUN))
		_say(absf(belt - belt_want) < 0.2, "P2 the conveyor's belt is solid at its middle: at %.2f m (%.2f wanted)" % [belt, belt_want])
		var lines: Array = conveyor.get_meta("grind", []) if conveyor != null else []
		var grind_ok := lines.size() == 2 and conveyor.is_in_group("grinds")
		for line in lines:
			var a: Vector3 = conveyor.transform * (line[0] as Vector3)
			var b: Vector3 = conveyor.transform * (line[line.size() - 1] as Vector3)
			grind_ok = grind_ok and absf((b.y - a.y) - FOOT_RISE) < 0.05 and absf(Vector2(b.x - a.x, b.z - a.z).length() - FOOT_RUN) < 0.05 and Vector2(b.x - HEAD.x, b.z - HEAD.z).length() < 1.2
		_say(grind_ok, "P2 the conveyor's two rails are marked for the grind, rising %.1f m over %.1f m to the crusher's head (%d lines)" % [FOOT_RISE, FOOT_RUN, lines.size()])
		var face_x := HEADWALL.x - HEADWALL_BACK
		var hits := 0
		var looked := 0
		for z in [-2.5, 0.0, 2.5]:
			for y in [1.0, 3.0, 5.0]:
				looked += 1
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(face_x + 4.0, y, HEADWALL.z + z), O + Vector3(face_x - 4.0, y, HEADWALL.z + z)))
				hits += 1 if not hit.is_empty() and absf(hit["position"].x - O.x - face_x) < 0.3 else 0
		# (the bricked-up headwall was taken down when the metro reached the pit: the Drift is the quarry station's now, open over the line's cut; the PC's item 66)
		_say(hits == 0, "P2 the bricked-up headwall is gone from the bench (the Drift is the quarry station's, item 66): %d of %d places at its old face, x %.1f, are solid" % [hits, looked, face_x])
		var top := _down(STACK + Vector3(1.0, 0, 0.6), 20.0)          # (0.6 m off the joint between its two rows)
		_say(absf(top - 3.0) < 0.05, "P2 the cut blocks' top step is at %.2f m (3.0 wanted)" % top)
		_say(_hit(RIG + Vector3(0, 1.2, 4), RIG + Vector3(0, 1.2, -4)), "P2 the drill rig is solid")
	elif kind == "crane":
		_say(_hit(DERRICK + Vector3(-3, 9, 0), DERRICK + Vector3(3, 9, 0)), "P2 the derrick's mast is solid")
		var tip := DERRICK + Vector3(0, JIB_FOOT + JIB_LEN * sin(deg_to_rad(JIB_PITCH)), JIB_LEN * cos(deg_to_rad(JIB_PITCH)))
		# (the PC's item 73: the jib and the hook are moving parts now, quarry_jib with quarry_hook its child, not solid; so the hook
		# node is looked for where the block used to be hit, and its block's bottom is 2.5 m under it, art/quarry_machines.py)
		var hook := holder.find_child("quarry_hook", true, false) as Node3D
		var jib := holder.find_child("quarry_jib", true, false) as Node3D
		var at := Vector3(0, -99, 0)
		if hook != null and jib != null:     # (at rest: the drive may already be turning them, and keeps each rest as "drive_rest")
			var jib_rest: Transform3D = jib.get_meta("drive_rest", jib.transform)
			var hook_rest: Transform3D = hook.get_meta("drive_rest", hook.transform)
			at = holder.global_transform.affine_inverse() * (jib.get_parent() as Node3D).global_transform * jib_rest * hook_rest.origin
		var under := at.y - 2.5
		var want := tip.y - HOOK_DROP - 2.2
		_say(jib != null and hook != null and hook.get_parent() == jib and absf(under - want) < 0.1 and Vector2(at.x - tip.x, at.z - tip.z).length() < 0.1,
			"P2 the block hangs from the jib's tip: quarry_hook (a child of quarry_jib) at %s, the block's bottom at %.2f m (%.2f wanted), %.1f m out from the mast" % [str(at), under, want, at.z - DERRICK.z])
		var jib_at := (jib.global_position - holder.global_position) if jib != null else Vector3(0, -99, 0)
		_say(Vector2(jib_at.x - DERRICK.x, jib_at.z - DERRICK.z).length() < 0.05 and absf(jib_at.y - JIB_FOOT) < 0.05,
			"P2 the jib's origin, its slewing pivot, is on the mast's line at its foot: %s (the mast at %s, the foot %.1f m up)" % [str(jib_at), str(DERRICK), JIB_FOOT])
		_say(absf(_down(Vector3(-12, 0, -14) + Vector3(1, 0, 0.6), 20.0) - 3.0) < 0.05, "P2 the cut blocks on the bench: the top step at 3 m")
	elif kind == "slip":
		var nose: Vector3 = (turns.get("DrownedLorry", Basis()) as Basis).z
		_say(nose.y < -0.05 and nose.z > 0.99, "P2 the drowned lorry lies down the slip, its nose to the south and down (%.3f, %.3f, %.3f)" % [nose.x, nose.y, nose.z])
		var hits := 0
		var looked := 0
		for x in [-2.5, PH_DOOR_X, 0.3, 1.4, 2.5]:
			looked += 1
			hits += 1 if _hit(PUMP + Vector3(x, 1.4, PH_D / 2 + 1.5), PUMP + Vector3(x, 1.4, PH_D / 2 - 1.0)) else 0
		_say(hits == looked, "P2 the pump house's front is solid, its door shut: %d of %d places" % [hits, looked])
		var roof := _down(LORRY_AT, 20.0)
		var ramp := _ramp_y(hole, LORRY_AT)
		_say(roof > 2.0 and ramp[0] + roof < WATER_Y and ramp[0] + roof > WATER_Y - 0.5, "P2 the lorry is solid, and on the map's ramp (%.2f m there, %s) its roof is at %.2f, under the Sump's %.1f by %.2f m" % [ramp[0], ramp[1], ramp[0] + roof, WATER_Y, WATER_Y - ramp[0] - roof])
		var boat_y: float = _ramp_y(hole, BOAT)[0]
		_say(things.has("base:motorboat") and boat_y < WATER_Y and boat_y > WATER_Y - 0.6, "P2 the motorboat waits at the water's edge on the slip: the slip at %.2f there, the water %.1f" % [boat_y, WATER_Y])
	else:
		var gap_open := true
		for s in [GAP[0] + 1.0, (GAP[0] + GAP[1]) / 2, GAP[1] - 1.0]:
			gap_open = gap_open and not _hit(_leap(s, 4.5) + Vector3(0, 1.0, 0), _leap(s, 0.5) + Vector3(0, 1.0, 0))
		_say(gap_open, "P2 the fence's gap at the Leap is open, %.0f to %.0f m along it" % [GAP[0], GAP[1]])
		var look: Vector3 = (turns.get("Ledge", Basis()) as Basis).x
		var runs := 0
		for f in fence:
			runs += 1 if absf((f[1] as Vector3).dot(leap_u)) > 0.999 or absf((f[1] as Vector3).z) > 0.999 else 0
		_say(look.dot(leap_n) > 0.999 and runs == fence.size(), "P2 the ledge faces out of the pit (%.3f) and each fence piece runs along the rim (%d of %d)" % [look.dot(leap_n), runs, fence.size()])
		var at_fence := _sweep(_leap(15.0, 20.0), -leap_n, 25.0, Vector3(2.0, 1.5, 4.6))
		var out := 20.0 - at_fence
		_say(at_fence < 25.0 and out > 2.5 + 2.2 and out < 2.5 + 2.6, "P2 a car driven at the fence beside the gap is stopped by it: its middle %.2f m out from the rim (the fence at 2.5)" % out)
		var fell: Dictionary = await _car_off_the_leap()
		var over: bool = fell.get("in", 0.0) >= 3.0 and fell.get("along", 0.0) >= HOLE[0] and fell.get("along", 0.0) <= HOLE[1]
		_say(fell.get("wet", false) and over, "P2 a car driven through the gap at 15 m/s goes off the ledge into the water: it meets the surface %.1f m out from the face, %.1f m along the Leap (the hole %d to %d), crossing the rim at %.1f m/s" % [fell.get("in", -1.0), fell.get("along", -1.0), HOLE[0], HOLE[1], fell.get("speed", 0.0)])
		if not hole.is_empty():
			var lvl := []
			for l in hole.get("levels", []):
				lvl.append(float(l.get("y", 0)))
			_say(26.0 in lvl, "P2 the map's Old Hole has the sump's hole at 26.0 under the Leap: levels %s" % [lvl])

	# --- P3
	if kind == "bench":
		var dir := (HEAD - FOOT).normalized()
		var walker := _person(FOOT + dir * 0.4 + Vector3(0, TAIL_Y + 0.2, 0))
		var up := await _walk(walker, FOOT + dir * (FOOT_RUN - 2.5), 16.0)
		var at := walker.global_position - O
		var feet := at.y - (7.05 if fat else 0.95)
		var want := TAIL_Y + FOOT_RISE * (FOOT_RUN - 2.5) / FOOT_RUN
		_say(up and absf(feet - want) < 0.4, "P3 a person walks up the conveyor's belt from its foot: feet at %.2f m near its top (%.2f wanted)%s" % [feet, want, "" if up else " (blocked)"])
		walker.queue_free()
		# the stair beside the tail's trestle (Windows 115): up from the bench to the landing by the belt
		var across := Vector3(-dir.z, 0, dir.x)              # the model's +z, as make_quarry_pit.py's yaw turns it
		var climber := _person(FOOT - dir * (TAIL_Y / 0.25 * 0.4 + 0.8) + across * 2.8 + Vector3(0, 0.2, 0))
		var climbed := await _walk(climber, FOOT + dir * 0.4 + across * 2.8, 16.0)
		var cfeet := (climber.global_position - O).y - (7.05 if fat else 0.95)
		_say(climbed and absf(cfeet - TAIL_Y) < 0.4, "P3 a person climbs the stair from the bench to the belt's tail: feet at %.2f m (%.2f wanted)%s" % [cfeet, TAIL_Y, "" if climbed else " (blocked)"])
		climber.queue_free()
		var visitor := _person(MAGAZINE + Vector3(0, 0, 4.0))
		var inside := await _walk(visitor, MAGAZINE + Vector3(0, 0, -0.2), 6.0)
		var vat := visitor.global_position - O
		var vfeet := vat.y - (7.05 if fat else 0.95)
		_say(inside and vfeet < 0.3, "P3 a person walks into the magazine through its open door: at (%.2f, %.2f), feet at %.2f m (on its floor, not its roof)%s" % [vat.x, vat.z, vfeet, "" if inside else " (blocked)"])
		visitor.queue_free()
	elif kind == "crane":
		var walker := _person(DERRICK + Vector3(4, 0, -9))
		var reached := await _walk(walker, DERRICK + Vector3(4, 0, 12), 10.0)
		var at := walker.global_position - O
		_say(reached, "P3 a person walks from the land through the fence's gap past the derrick to the bench: at (%.2f, %.2f)%s" % [at.x, at.z, "" if reached else " (blocked)"])
		walker.queue_free()
	elif kind == "slip":
		var knocker := _person(PUMP + Vector3(PH_DOOR_X, 0, PH_D / 2 + 2.5))
		await _walk(knocker, PUMP + Vector3(PH_DOOR_X, 0, 0), 4.0)
		var kat := knocker.global_position - O
		_say(kat.z > PUMP.z + PH_D / 2 - 0.2 and kat.z < PUMP.z + PH_D / 2 + 0.6, "P3 nobody walks into the pump house through its shut door: stopped at z %.2f (its front at %.1f)" % [kat.z, PUMP.z + PH_D / 2])
		knocker.queue_free()
	else:
		var mid := (GAP[0] + GAP[1]) / 2
		var walker := _person(_leap(mid, 12.0))
		var reached := await _walk(walker, _leap(mid, -3.2), 10.0)
		var at := walker.global_position - O
		var feet := at.y - (7.05 if fat else 0.95)
		_say(reached and feet > 0.1, "P3 a person walks from the land through the gap onto the ledge's outer end: %.1f m out over the face, feet at %.2f m%s" % [3.2, feet, "" if reached else " (blocked)"])
		walker.queue_free()

	if "--pit-shots" in args:
		await _shots()
	print("PIT: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## A point s metres along the Leap from its north place, `out` metres out of the pit.
func _leap(s: float, out: float) -> Vector3:
	return LEAP_A + leap_u * s + leap_n * out


## The ramp's height at a block point of the slip's square [76, 55]: from the map's Old Hole when
## it has one (its last ramp, the one into the water), else from the design's numbers.
func _ramp_y(hole: Dictionary, p: Vector3) -> Array:
	var world := Vector2(7600 + p.x, 5500 + p.z)
	for r in hole.get("ramps", []):
		var run: Array = r.get("run", [])
		if run.size() == 2 and float(run[1][2]) < float(run[0][2]) and float(run[1][2]) < WATER_Y:
			var a := Vector2(run[0][0], run[0][1])
			var b := Vector2(run[1][0], run[1][1])
			var t := clampf((world - a).dot(b - a) / (b - a).length_squared(), 0.0, 1.0)
			return [lerpf(float(run[0][2]), float(run[1][2]), t), "the map's ramp"]
	return [FLOOR_Y - (p.z - SLIP_TOP.z) * SLIP_FALL, "the design's ramp: the map has no Old Hole yet"]


## A car (a capsule 4.6 m long, friction none) set going at 15 m/s from 30 m out on the land
## straight at the gap's middle; watched until it meets the Sump's surface (LEAP_DROP under the
## land). The land is the check's own (_leap_ground), the pit open under the rim.
func _car_off_the_leap() -> Dictionary:
	var mid := (GAP[0] + GAP[1]) / 2
	var car := RigidBody3D.new()
	var shape := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.75
	cap.height = 4.6
	shape.shape = cap
	shape.basis = Basis(Vector3.RIGHT, PI / 2)            # lying along the car's z
	car.add_child(shape)
	car.mass = 1200.0
	car.continuous_cd = true
	var pm := PhysicsMaterial.new()
	pm.friction = 0.0
	car.physics_material_override = pm
	holder.add_child(car)
	car.transform = Transform3D(Basis.looking_at(-leap_n, Vector3.UP), _leap(mid, 30.0) + Vector3(0, 0.8, 0))
	car.linear_velocity = -leap_n * 15.0
	car.lock_rotation = true
	var out := {"wet": false, "speed": 0.0}
	var crossed := false
	for i in 600:
		await get_tree().physics_frame
		var p := car.global_position - O
		var d_out := (p - LEAP_A).dot(leap_n)
		if not crossed and d_out < 0.0:
			crossed = true
			out["speed"] = car.linear_velocity.length()
		if p.y < -LEAP_DROP:
			out["wet"] = crossed
			out["in"] = -d_out
			out["along"] = (p - LEAP_A).dot(leap_u)
			break
	car.queue_free()
	return out


## Sweeps a box (its z along `dir`) from `from` along `dir`: how far it went before touching
## something (`most` if never).
func _sweep(from: Vector3, dir: Vector3, most: float, size: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	box.size = size
	q.shape = box
	var basis := Basis.looking_at(dir, Vector3.UP)
	for i in int(most / 0.1):
		var p := from + dir * (0.1 * i) + Vector3(0, 0.1 + size.y / 2, 0)
		q.transform = Transform3D(basis, O + p)
		if not space.intersect_shape(q, 1).is_empty():
			return 0.1 * i
	return most


func _hit(a: Vector3, b: Vector3) -> bool:
	return not space.intersect_ray(PhysicsRayQueryParameters3D.create(O + a, O + b)).is_empty()


func _down(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + Vector3(at.x, top, at.z), O + Vector3(at.x, -1.0, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _up(at: Vector3, top: float) -> float:
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(O + at, O + Vector3(at.x, top, at.z)))
	return hit["position"].y - O.y if not hit.is_empty() else -1.0


func _person(at: Vector3) -> CharacterBody3D:
	var body := CharacterBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 7.0 if fat else 0.35
	capsule.height = 1.8 if not fat else 14.0
	shape.shape = capsule
	body.add_child(shape)
	body.floor_snap_length = 0.35
	body.floor_max_angle = deg_to_rad(46.0)
	holder.add_child(body)
	body.global_position = O + at + Vector3(0, 0.95 if not fat else 7.05, 0)
	return body


## Walks the body towards a point (its height ignored) at 3 m/s; true if it gets within 0.3 m.
func _walk(body: CharacterBody3D, to: Vector3, seconds: float) -> bool:
	var left := seconds
	var goal := O + to
	while left > 0.0:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		left -= dt
		var flat := Vector3(goal.x - body.global_position.x, 0, goal.z - body.global_position.z)
		if flat.length() < 0.3:
			return true
		var v := flat.normalized() * 3.0
		body.velocity = Vector3(v.x, body.velocity.y - 9.8 * dt if not body.is_on_floor() else 0.0, v.z)
		body.move_and_slide()
	return false


func _ground(centre: Vector3, size: Vector3, basis: Basis) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.42, 0.41, 0.37)
	bm.material = mat
	mesh.mesh = bm
	body.add_child(mesh)
	holder.add_child(body)
	body.transform = Transform3D(basis, centre)


## The Leap's ground: the land east of the rim (its edge on the rim line), nothing under the rim
## to LEAP_DROP + 11 m down, where the hole's floor is; and a plate of water drawn at the surface.
func _leap_ground() -> void:
	var b := Basis(leap_n, Vector3.UP, leap_n.cross(Vector3.UP))
	_ground(_leap(50.0, 30.0) + Vector3(0, -0.5, 0), Vector3(60, 1, 160), b)
	_ground(Vector3(0, 0, -25) + Vector3(LEAP_A.x + 2.5 + 30.0, -0.5, 0), Vector3(60, 1, 50), Basis.IDENTITY)
	_ground(_leap(50.0, -40.0) + Vector3(0, -LEAP_DROP - 11.5, 0), Vector3(80, 1, 160), b)
	var water := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(80, 160)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.12, 0.2, 0.22, 0.85)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm.material = mat
	water.mesh = pm
	holder.add_child(water)
	water.transform = Transform3D(b, _leap(50.0, -40.0) + Vector3(0, -LEAP_DROP, 0))


## Pictures (the pit's ground is the map's to draw: here it is the check's own plain ground).
func _shots() -> void:
	get_window().size = Vector2i(1280, 720)
	for c in main.find_children("*", "CanvasLayer", true, false):
		(c as CanvasLayer).visible = false
	var dir := ProjectSettings.globalize_path("res://.test/quarry_pit")
	DirAccess.make_dir_recursive_absolute(dir)
	var cam := Camera3D.new()
	cam.fov = 60.0
	cam.far = 2000.0
	holder.add_child(cam)
	var views := []
	if kind == "bench":
		views = [["bench_01_the_conveyor_and_headwall", Vector3(5, 3.0, 30), Vector3(-30, 4.0, 5)],
			["bench_06_belt_at_rest", Vector3(-26, 4.0, 22), Vector3(-34, 8.0, 10), "rest"],     # (the PC's item 73: quarry_belt and its rollers, by hand)
			["bench_07_belt_moved", Vector3(-26, 4.0, 22), Vector3(-34, 8.0, 10), "moved"],
			["bench_02_the_magazine", Vector3(36, 2.0, 22), Vector3(30, 1.5, 12)],
			["bench_05_from_the_air", Vector3(40, 45, 70), Vector3(-5, 0, 10)]]
	elif kind == "crane":
		views = [["crane_01_from_the_bench", Vector3(14, 2.0, -2), Vector3(0, 9.0, -30)],
			["crane_05_from_the_air", Vector3(40, 40, 30), Vector3(0, 5, -25)],
			["crane_06_parts_at_rest", Vector3(22, 9.0, -6), Vector3(0, 8.0, -26), "rest"],     # (the PC's item 73: quarry_jib and quarry_hook, by hand)
			["crane_07_parts_moved", Vector3(22, 9.0, -6), Vector3(0, 8.0, -26), "moved"]]
	elif kind == "slip":
		views = [["slip_01_from_the_floor", Vector3(-30, 2.0, -40), Vector3(0, 0.5, 5)],
			["slip_05_from_the_air", Vector3(35, 35, -45), Vector3(-5, 0, 0)]]
	else:
		views = [["leap_01_the_gap_from_the_land", _leap(35.0, 25.0) + Vector3(0, 2.0, 0), _leap(35.0, -10.0) + Vector3(0, -3.0, 0)],
			["leap_02_from_the_water", _leap(35.0, -45.0) + Vector3(0, -LEAP_DROP + 1.5, 0), _leap(35.0, 0.0) + Vector3(0, -8.0, 0)],
			["leap_05_from_the_air", _leap(10.0, 45.0) + Vector3(0, 35, 0), _leap(30.0, 0.0)]]
	for v in views:
		Rules.set_value("base:time_of_day", 13.0)
		if v.size() > 3:                     # (the PC's item 73: the moving parts at rest or moved by hand, tools/quarry_parts_pose.gd)
			var posed: int = load("res://tools/quarry_parts_pose.gd").pose(get_tree(), holder, v[3] == "moved")
			_say(posed > 0, "%d moving parts posed %s for %s" % [posed, v[3], v[0]])
		cam.look_at_from_position(O + v[1], O + v[2], Vector3.UP)
		cam.current = true
		for i in 40:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		_say(image != null and image.save_png(dir.path_join(str(v[0]) + ".png")) == OK, "picture %s saved in .test/quarry_pit/" % v[0])


func _say(ok: bool, what: String) -> void:
	print("PIT %s %s: %s" % [kind.to_upper(), "ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
