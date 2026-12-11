extends Node
## A portal's bore is clear, and its ground hole tears no street (item 460, walaby's play fault of 0.614 at the
## Ditch Line's portal by (-215, 55): a wall of Ground across the tunnel mouth, a hole through the road above).
## Run: -- --host --portal-clear --map=base:region --port=24601. For each portal of the map's lines (core/lines.gd
## `portals`; xf's +Z points into the buried box), or only the one nearest --portal-at=x,z:
##   bore   rays along the bore from 15 m inside (+Z) to 25 m outside (-Z), at the rail floor + 1.0 m and + 2.5 m,
##          on the middle line and 1.5 m each side, hit no Ground, WayDecks or WayWalls (nor anything named Ways)
##   hole   no 2 m square the portal's ground hole leaves out lies on a way's carriageway, shoulder, kerb or
##          pavement (ways.paved_at) or within a square street's half width (city.on_road, ROAD_HALF)
## Made faults: --portal-clear-break=hole (the hole put back over the box's roof, +Z, streets and all, as before
## item 460: hole FAILs where a street runs over the tunnel); --portal-clear-break=short (core/lines.gd's slot only
## the portal's `reach` long, as before item 460: the ground pulled up across the approach stands in the bore, bore FAILs);
## --portal-clear-break=round (core/ways.gd's open stretch ends round at a portal, as before item 474: it digs the land over
## the box's roof down into the bore, bore FAILs at (557, -31)); --portal-clear-break=ground (item 474: a slab named Ground
## stood across the mouth, 5 m out, the 0.614 fault's shape; bites at any portal, clear ground or not, so the bore's rays
## are shown to see ground where no street runs).
## --portal-clear-survey prints the land over the rail's floor across the bore, every 4 m from +20 to -60.
## Ends with PORTAL_CLEAR: PASS or PORTAL_CLEAR: FAIL; each portal's verdicts on PORTAL lines.

const BAD := ["Ground", "WayDecks", "WayWalls", "Ways"]
const ROAD_HALF := 7.0

var main: Node
var failed: Array = []
var seen := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var ways = city.ways
	var lines = ways.lines if ways != null else null
	if lines == null:
		print("PORTAL_CLEAR: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit()
		return
	var args := OS.get_cmdline_user_args()
	lines._make(city.cell_size)
	var trains: Node = main.get("trains")
	if trains != null:
		trains.process_mode = Node.PROCESS_MODE_DISABLED
		for key in trains.shown.keys():
			for body: Node in trains.shown[key]:
				body.queue_free()
		trains.shown.clear()
	var only := Vector2.INF
	for a: String in args:
		if a.begins_with("--portal-at="):
			var xz := a.trim_prefix("--portal-at=").split(",")
			only = Vector2(float(xz[0]), float(xz[1]))
	var list: Array = lines.portals.duplicate()
	if only != Vector2.INF:
		list.sort_custom(func(p, q): return Vector2(p["xf"].origin.x, p["xf"].origin.z).distance_to(only) < Vector2(q["xf"].origin.x, q["xf"].origin.z).distance_to(only))
		list = list.slice(0, 1)
	print("PORTAL_CLEAR: %d portals on the map's lines, %d looked at" % [lines.portals.size(), list.size()])
	for p: Dictionary in list:
		await _portal(p, lines, ways, city)
	if seen == 0:
		failed.append("no portal looked at")
	if failed.is_empty():
		print("PORTAL_CLEAR: PASS (%d portals: bores clear, no hole on a street)" % seen)
	else:
		print("PORTAL_CLEAR: FAIL (%s)" % ", ".join(failed))
	get_tree().quit()


func _portal(p: Dictionary, lines, ways, city: Node) -> void:
	var xf: Transform3D = p["xf"]
	var ox: Transform3D = p.get("out", xf)
	var tag := "%s at (%.0f, %.0f)" % [p["line"], xf.origin.x, xf.origin.z]
	seen += 1
	# the squares round the bore built, the player stood by it (the squares round the player stay built)
	var me: Node = main.local_player()
	var near: Vector3 = xf * Vector3(0, 0, -30.0)
	near.y = city.height(near.x, near.z) + 1.0
	for z: float in [-40.0, -25.0, 0.0, 15.0, 30.0]:
		for x: float in [-20.0, 0.0, 20.0]:
			var c: Vector2i = city.cell_of(xf * Vector3(x, 0, z))
			if not city.is_loaded(c):
				city._load(c)
	for i in 240:
		me.global_position = near
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	if OS.get_cmdline_user_args().has("--portal-clear-break=ground"):
		var slab := StaticBody3D.new()
		var holder := Node3D.new()
		holder.name = "PortalClearBreak"
		main.add_child(holder)
		slab.name = "Ground"
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(8.0, 6.0, 1.0)
		shape.shape = box
		slab.add_child(shape)
		holder.add_child(slab)
		slab.global_transform = Transform3D(ox.basis, ox * Vector3(0, 2.0, -5.0))
		for i in 3:
			await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	if OS.get_cmdline_user_args().has("--portal-clear-survey"):
		print("SURVEY %s: right (%.2f, %.2f), into (%.2f, %.2f), floor %.2f; each: land/base over the floor, r way s square street t rail" % [tag, xf.basis.x.x, xf.basis.x.z, xf.basis.z.x, xf.basis.z.z, xf.origin.y])
		for lz in range(20, -62, -4):
			var row: Array = []
			for lx in range(-12, 13, 3):
				var w: Vector3 = (xf if lz >= 0 else ox) * Vector3(lx, 0, lz)
				var pv: Dictionary = ways.paved_at(w.x, w.z)
				var rd: Dictionary = city.on_road(w)
				var tagc := "r" if (not pv.is_empty() and pv["part"] != "rail") else ("s" if (not rd.is_empty() and float(rd["off"]) < ROAD_HALF) else ("t" if not pv.is_empty() else ""))
				row.append("%+.1f/%+.1f%s" % [float(city.height(w.x, w.z)) - xf.origin.y, float(city.base_height(w.x, w.z)) - xf.origin.y, tagc])
			print("SURVEY z %+d: %s" % [lz, " ".join(row)])
	# bore
	var rays := 0
	var bad: Array = []
	for h: float in [1.0, 2.5]:
		for x: float in [-1.5, 0.0, 1.5]:
			var a: Vector3 = xf * Vector3(x, h, 15.0)
			var m: Vector3 = xf * Vector3(x, h, 0.0)
			var b: Vector3 = ox * Vector3(x, h, -25.0)     # (outside, along the open stretch's own way: a line may bend at its portal)
			for dir: Array in [[a, m], [m, a], [m, b], [b, m]]:          # (both ways: a back face is not hit from behind)
				rays += 1
				var q := PhysicsRayQueryParameters3D.create(dir[0], dir[1])
				q.hit_back_faces = false
				var hit := space.intersect_ray(q)
				if hit.is_empty():
					continue
				var nm := str((hit["collider"] as Node).name)
				if nm in BAD:
					var lz: float = (xf.affine_inverse() * (hit["position"] as Vector3)).z
					bad.append("%s at z %+.1f (h %.1f, x %+.1f)" % [nm, lz, h, x])
	_say(tag, "bore", bad.is_empty(), "%d of %d rays along the bore (z +15 to -25, h 1.0 and 2.5) hit no ground or way%s" % [rays - bad.size(), rays, ("; " + "; ".join(bad.slice(0, 4))) if bad else ""])
	# hole
	var on: Array = []
	var quads := 0
	# (the 2 m squares the ground really leaves out, city.ground_holes, in the squares round the portal)
	var cs: float = city.cell_size
	var step: float = city.STEP
	var side := int(cs / step)
	var o := Vector2(xf.origin.x, xf.origin.z)
	var done := {}
	for dz in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			var k: Vector2i = city.cell_of(xf.origin) + Vector2i(dx, dz)
			if done.has(k):
				continue
			done[k] = true
			for q: int in city.ground_holes(k).keys():
				var x: float = k.x * cs - cs * 0.5 + (q % side + 0.5) * step
				var z: float = k.y * cs - cs * 0.5 + (q / side + 0.5) * step
				var hl: Dictionary = lines.hole_at(x, z)
				if hl.is_empty() or hl["kind"] != "portal" or hl["of"] != p["line"] or Vector2(x, z).distance_to(o) > lines.slot_of(p) + 8.0:
					continue
				quads += 1
				var pv: Dictionary = ways.paved_at(x, z)
				var what := ""
				if not pv.is_empty() and pv["part"] != "rail":
					what = "%s's %s" % [pv["kind"], pv["part"]]
				else:
					var rd: Dictionary = city.on_road(Vector3(x, 0, z))
					if not rd.is_empty() and float(rd["off"]) < ROAD_HALF:
						what = "a square street"
				if what != "":
					on.append("(%.0f, %.0f) %s" % [x, z, what])
	_say(tag, "hole", quads > 0 and on.is_empty(), "%d of %d of the hole's 2 m squares on no street%s" % [quads - on.size(), quads, ("; " + "; ".join(on.slice(0, 4))) if on else ""])


func _say(tag: String, what: String, ok: bool, why: String) -> void:
	print("PORTAL %s %s: %s (%s)" % [tag, what, "PASS" if ok else "FAIL", why])
	if not ok:
		failed.append("%s %s" % [tag, what])
