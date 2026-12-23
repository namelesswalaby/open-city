extends Node
## Check (item 779): Oxgate's filmed trip, what the camera can see, measured. Headless, on the region map, no picture.
##     -- --host --oxgatesight --map=base:region --port=N [--oxgate-sight-turn]
## The trip: from Oxgate Motors (strip pad 3w, the car dealer) out of its forecourt onto the highway (x -6450), south to
## the Main Street signal (z 7950), round it, and north on the far side to Gully's (strip pad 3e), passing the Station
## Street signal (z 7650) in view. Both legs are driven at eye height 1.2 m in the lane, a point every STEP metres, and
## the camera is held to look along the road: a sign counts only inside HALF_VIEW degrees of the heading.
## For every strip pylon sign (the wayfinding of the strip; Gully's is one of them) it ray-casts from each point to the
## sign's top and its middle, against every body in the world but the sign's own, and reports:
##   last clear stretch  the farthest distance from which the sign is in view and stays in view to the end of the leg
##                (the first glimpse is the farthest point at which it is seen at all; both are reported),
##   blocked by   the body that stops the ray where it is not in view (its block and node),
##   facing       the sign's flat face against the view (an edge-on sign cannot be read),
##   light        at the two frontages (Motors, Gully's): ambient + sun or moon on the face + the street lamps' pools,
##                at 13:00 and 23:00. It is a sum of the game's own lights, not a rendered picture: it says what is dark,
##                not how it looks (a look is judged on the PC), and takes no shadow into account.
## The limits are written here before the first run and are not tuned to it.
## Ends OXGATE_SIGHTLINES: PASS or FAIL, and a list of what fails. --oxgate-sight-turn turns Gully's sign a quarter turn
## (edge-on to the road; --oxgate-sight-dark takes its light at night away): its last clear stretch on leg B falls from 139 m to 76 m and a new line joins the list.

const LIMITS := {
	"gully_clear_stretch_min": 100.0,       # m, Gully's sign must be in view from at least this far on the way in (leg B)
	"way_clear_stretch_min": 60.0,          # m, any other sign ahead, but never more than the way from the leg's start to it
	"face_cos_min": 0.26,                 # the sign's face to the view: at most about 75 degrees off square
	"day_frontage_min": 0.45,             # frontage light at 13:00 (ambient luma 0..1 plus the sun on the face)
	"night_frontage_min": 0.30,           # frontage light at 23:00 (ambient plus the moon plus street lamps)
	"night_sign_lit_min": 1,              # lit panes, or painted faces with their light drawn, on Gully's sign at night
}
const LIT_LEAST := 0.3                     # a night picture's pixel brighter than this is light...
const LIT_SHARE := 0.05                    # ...and a face with this share of them, or more, is lit
const STEP := 5.0
const EYE := 1.2
const HALF_VIEW := 60.0
const PASS := 20.0                         # a sign is no longer asked for once it is this near, ahead
const HWY_X := -6450.0
const LANE := 3.5                          # the lane's middle off the highway's axis
const MAIN_Z := 7950.0
const STATION_Z := 7650.0
const SQ := 100.0
const MOTORS := Vector2i(-65, 78)          # strip pad 3w
const GULLYS := Vector2i(-64, 78)          # strip pad 3e
const ROWS := [76, 77, 78, 79, 80, 81, 82, 83, 84]

var main: Node
var fails: Array = []
var signs: Array = []                      # {name, cell, node, top, mid, normal}
var turn_on := false
var dark_on := false
var c_sampled: Array = []


func run(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a == "--oxgate-sight-turn":
			turn_on = true
		elif a == "--oxgate-sight-dark":
			dark_on = true
	_go.call_deferred()


func _fail(what: String) -> void:
	fails.append(what)
	print("OXGATE_SIGHTLINES FAIL: ", what)


func _go() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var city: Node = main.city
	var p: Node3D = main.local_player()
	var t0 := Time.get_ticks_msec()
	var near := Vector3(HWY_X, 0.0, 7800.0)
	while Time.get_ticks_msec() - t0 < 120000:
		p.global_position = main.ground(near) + Vector3.UP * 0.3
		await get_tree().process_frame
		if Time.get_ticks_msec() - t0 > 6000 and city._to_build.size() == 0 and _all_loaded(city):
			break
	for i in 90:
		p.global_position = main.ground(near) + Vector3.UP * 0.3
		await get_tree().process_frame
	if not _all_loaded(city):
		_fail("the strip's squares did not all load")
	_find_signs(city)
	print("OXGATE_SIGHTLINES: %d strip signs found" % signs.size())
	if signs.size() < 18:
		_fail("only %d of the strip's 18 pylon signs found" % signs.size())
	if dark_on:
		_dark_gullys(city)
	if turn_on:
		_turn_gullys(city)
		for i in 5:
			await get_tree().physics_frame
		_find_signs(city)
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var skip: Array[RID] = []
	for b in p.find_children("*", "CollisionObject3D", true, false):
		skip.append((b as CollisionObject3D).get_rid())
	if p is CollisionObject3D:
		skip.append((p as CollisionObject3D).get_rid())
	_leg("A  Motors to the Main signal, southbound", Vector3(HWY_X - LANE, 0, 7740.0), Vector3(HWY_X - LANE, 0, MAIN_Z - 25.0), space, skip, "")
	_leg("B  the Main signal to Gully's, northbound", Vector3(HWY_X + LANE, 0, MAIN_Z + 25.0), Vector3(HWY_X + LANE, 0, 7800.0), space, skip, "gully")
	_leg("C  Station signal, stopped, looking south", Vector3(HWY_X + LANE, 0, STATION_Z + 25.0), Vector3(HWY_X + LANE, 0, STATION_Z + 25.0), space, skip, "", Vector3(0, 0, 1))
	if not c_sampled.has(MOTORS) or not c_sampled.has(GULLYS):
		_fail("leg C did not sample both the Motors and Gully's signs (sampled %s)" % [str(c_sampled)])
	_selftest()
	await _light(city, p)
	var verdict := "PASS" if fails.is_empty() else "FAIL"
	if not fails.is_empty():
		print("OXGATE_SIGHTLINES the list that fails (%d):" % fails.size())
		for f in fails:
			print("  - ", f)
	print("OXGATE_SIGHTLINES: ", verdict)
	await get_tree().process_frame
	get_tree().quit(0 if fails.is_empty() else 1)


func _all_loaded(city: Node) -> bool:
	for c in [-65, -64]:
		for r in ROWS:
			if city.cells.get(Vector2i(c, r), {}).get("root") == null:
				return false
	return true


func _root(city: Node, k: Vector2i) -> Node3D:
	return city.cells.get(k, {}).get("root") as Node3D


## The strip's pylons, each with the points to aim at and the flat face's normal.
func _find_signs(city: Node) -> void:
	signs.clear()
	for c in [-65, -64]:
		for r in ROWS:
			var root := _root(city, Vector2i(c, r))
			if root == null:
				continue
			var s := root.find_child("Sign", true, false) as Node3D
			if s == null:
				continue
			var box := AABB()
			var first := true
			for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
				var a: AABB = mi.global_transform * mi.get_aabb()
				box = a if first else box.merge(a)
				first = false
			if first:
				continue
			var centre := box.get_center()
			# the flat face looks along the thinner horizontal axis
			var n := Vector3(1, 0, 0) if box.size.x < box.size.z else Vector3(0, 0, 1)
			signs.append({"name": root.name, "cell": Vector2i(c, r), "node": s, "top": Vector3(centre.x, box.end.y - 0.3, centre.z),
				"mid": Vector3(centre.x, box.position.y + box.size.y * 0.6, centre.z), "normal": n,
				"gully": Vector2i(c, r) == GULLYS, "lit": _lit_panes(s)})


## How much of a sign is lit after dark: the panes a night_glass lights, and, since the signs were painted (Windows 674,
## item 819), each painted surface that draws a night picture (core/look.gd's night_light) with light in it: LIT_SHARE of
## the picture or more brighter than LIT_LEAST. A black picture, or none, is a dark sign.
func _lit_panes(s: Node) -> int:
	var n := 0
	for g in s.find_children("*", "Node3D", true, false):
		if g.get("lit") != null and g.get("panes") != null:
			n += int(g.get("lit"))
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		for i in (mi.mesh.get_surface_count() if mi.mesh != null else 0):
			var m := mi.get_active_material(i) as ShaderMaterial
			var light = m.get_shader_parameter("night_light") if m != null else null
			if light is Texture2D and m.shader.code.contains("night_light") and _picture_lit((light as Texture2D).get_image()):
				n += 1
	return n


func _picture_lit(im: Image) -> bool:
	if im == null or im.is_empty():
		return false
	im = im.duplicate()
	if im.is_compressed() and im.decompress() != OK:
		return false
	var bright := 0
	for y in im.get_height():
		for x in im.get_width():
			if _luma(im.get_pixel(x, y)) > LIT_LEAST:
				bright += 1
	return bright >= LIT_SHARE * im.get_width() * im.get_height()


## The made fault --oxgate-sight-dark: Gully's sign as it was before its night picture.
func _dark_gullys(city: Node) -> void:
	for mi: MeshInstance3D in _root(city, GULLYS).find_child("Sign", true, false).find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m := mi.get_active_material(i) as ShaderMaterial
			if m != null and m.get_shader_parameter("night_light") is Texture2D:
				m = m.duplicate()
				m.set_shader_parameter("night_light", null)
				mi.set_surface_override_material(i, m)
	print("OXGATE_SIGHTLINES: the made fault: Gully's sign has no night picture")


func _turn_gullys(city: Node) -> void:
	var root := _root(city, GULLYS)
	var s := root.find_child("Sign", true, false) as Node3D
	s.rotate_y(PI / 2.0)
	print("OXGATE_SIGHTLINES: the made fault: Gully's sign turned a quarter")


## What stops a ray from `eye` to `to`: "" if nothing does.
func _stops(space: PhysicsDirectSpaceState3D, eye: Vector3, to: Vector3, own: Array, skip: Array[RID]) -> String:
	var ex: Array[RID] = skip.duplicate()
	for b in own:
		ex.append((b as CollisionObject3D).get_rid())
	var q := PhysicsRayQueryParameters3D.create(eye, to)
	q.exclude = ex
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		return ""
	var col: Node = hit["collider"]
	var path := String(col.get_path())
	if "/Lamps" in path or "/WayLamps" in path:
		return ""                           # a lamp post is a thin pole that a driver sees round, not a wall
	var at := path.find("oxgate_strip")
	return "%s at %.0f m" % [path.substr(at if at >= 0 else maxi(0, path.length() - 60)), eye.distance_to(hit["position"])]


func _seen(space: PhysicsDirectSpaceState3D, eye: Vector3, heading: Vector3, sg: Dictionary, skip: Array[RID]) -> Dictionary:
	var own: Array = (sg["node"] as Node).find_children("*", "CollisionObject3D", true, false)
	var d: Vector3 = (sg["mid"] as Vector3) - eye
	var flat := Vector3(d.x, 0, d.z)
	if flat.length() < 1.0:
		return {"ok": false, "why": "under it"}
	if rad_to_deg(flat.angle_to(heading)) > HALF_VIEW:
		return {"ok": false, "why": "outside the view"}
	var face: float = absf(flat.normalized().dot(sg["normal"]))
	if face < float(LIMITS["face_cos_min"]):
		return {"ok": false, "why": "edge-on (%.2f)" % face, "edge": true}
	var s1 := _stops(space, eye, sg["top"], own, skip)
	var s2 := _stops(space, eye, sg["mid"], own, skip)
	if s1 != "" and s2 != "":
		return {"ok": false, "why": s2}
	return {"ok": true, "why": ""}


func _leg(title: String, a: Vector3, b: Vector3, space: PhysicsDirectSpaceState3D, skip: Array[RID], kind: String, fixed_heading := Vector3.ZERO) -> void:
	var heading := fixed_heading if fixed_heading != Vector3.ZERO else (b - a).normalized()
	var n := maxi(1, int(a.distance_to(b) / STEP))
	var pts: Array = []
	for i in n + 1:
		var pt := a.lerp(b, float(i) / float(n))
		pt.y = main.ground(pt).y + EYE
		pts.append(pt)
	print("OXGATE_SIGHTLINES leg %s (%d points, %.0f m)" % [title, pts.size(), a.distance_to(b)])
	for sg in signs:
		var pos: Vector3 = sg["mid"]
		var ahead := (pos - a).dot(heading)
		if ahead < -5.0 or ahead > 260.0:
			continue
		# the last point still short of the sign by PASS m, then back towards the start while the sign stays in view
		var last := -1
		for i in pts.size():
			if (pos - pts[i]).dot(heading) >= PASS:
				last = i
		var first := -1.0
		var why_lost := ""
		var any := false
		var far_any := -1.0                 # the farthest point from which it is seen at all, obstructed or not between
		if last >= 0:
			var ds: Array = []
			var oks: Array = []
			var whys: Array = []
			for i in range(0, last + 1):
				var r := _seen(space, pts[i], heading, sg, skip)
				ds.append(Vector2(pts[i].x - pos.x, pts[i].z - pos.z).length())
				oks.append(r["ok"])
				whys.append(r["why"])
			var res := _stretch(ds, oks, whys)
			any = res["any"]
			first = res["stretch"]
			far_any = res["far_any"]
			why_lost = res["why"]
		if title.begins_with("C") and (sg["cell"] == MOTORS or sg["gully"]):
			c_sampled.append(sg["cell"])
		var from_start := Vector2(a.x - pos.x, a.z - pos.z).length()
		var who := "pad %d,%d%s" % [sg["cell"].x, sg["cell"].y, " (Gully's)" if sg["gully"] else (" (Motors)" if sg["cell"] == MOTORS else "")]
		var line := "  %s: last clear stretch from %s, first glimpse %s" % [who, ("%.0f m" % first) if any else "never", ("%.0f m" % far_any) if far_any >= 0.0 else "never"]
		if why_lost != "":
			line += ", lost to %s" % why_lost
		print("OXGATE_SIGHTLINES", line)
		if kind == "":
			if title.begins_with("C"):
				# stopped at a signal: in view or not, nothing more
				continue
			var need := minf(float(LIMITS["way_clear_stretch_min"]), from_start)
			if not any or first < need - 1.0:
				if ahead > 40.0:
					_fail("leg %s: %s last clear stretch %s, needs %.0f m (%s)" % [title.substr(0, 1), who, ("%.0f m" % first) if any else "never", need, why_lost])
		elif sg["gully"]:
			var need2 := float(LIMITS["gully_clear_stretch_min"])
			if not any or first < need2:
				_fail("leg %s: Gully's sign last clear stretch %s, needs %.0f m (%s)" % [title.substr(0, 1), ("%.0f m" % first) if any else "never", need2, why_lost])
		elif ahead > 40.0:
			var need3 := minf(float(LIMITS["way_clear_stretch_min"]), from_start)
			if not any or first < need3 - 1.0:
				_fail("leg %s: %s last clear stretch %s, needs %.0f m (%s)" % [title.substr(0, 1), who, ("%.0f m" % first) if any else "never", need3, why_lost])


## ds: distance to the sign at each point, start first; oks: in view there. The last clear stretch is the unbroken run of
## clear points ending nearest the sign (where a driver can rely on it); far_any is the farthest point clear at all.
func _stretch(ds: Array, oks: Array, whys: Array) -> Dictionary:
	var stretch := -1.0
	var any := false
	var why := ""
	var far_any := -1.0
	for i in range(ds.size() - 1, -1, -1):
		if oks[i]:
			far_any = maxf(far_any, ds[i])
	for i in range(ds.size() - 1, -1, -1):
		if oks[i]:
			stretch = ds[i]
			any = true
		else:
			why = whys[i]
			break
	return {"stretch": stretch, "any": any, "far_any": far_any, "why": why}


## The made obstructions, on a synthetic approach from 160 to 20 m (the exact 20 m end included), a point every 5 m.
func _selftest() -> void:
	var ds: Array = []
	for d in range(160, 19, -5):
		ds.append(float(d))
	var whys: Array = []
	for d in ds:
		whys.append("wall")
	var at65: Array = []
	var at20: Array = []
	var both: Array = []
	for d in ds:
		at65.append(d != 65.0)
		at20.append(d != 20.0)
		both.append(d != 65.0 and d != 20.0)
	var r := _stretch(ds, at65, whys)
	print("OXGATE_SIGHTLINES selftest: obstruction at 65 m: last clear stretch %.0f m, first glimpse %.0f m" % [r["stretch"], r["far_any"]])
	if r["stretch"] != 60.0 or r["far_any"] != 160.0:
		_fail("selftest: obstruction at 65 m gave stretch %.0f / glimpse %.0f, wanted 60 / 160" % [r["stretch"], r["far_any"]])
	var r2 := _stretch(ds, at20, whys)
	print("OXGATE_SIGHTLINES selftest: obstruction at 20 m (the end): clear stretch any=%s, first glimpse %.0f m" % [r2["any"], r2["far_any"]])
	if r2["any"] or r2["far_any"] != 160.0:
		_fail("selftest: obstruction at the 20 m end gave any=%s / glimpse %.0f, wanted none / 160" % [r2["any"], r2["far_any"]])
	var r3 := _stretch(ds, both, whys)
	if r3["any"] or r3["far_any"] != 160.0:
		_fail("selftest: obstructions at 65 and 20 m gave any=%s / glimpse %.0f, wanted none / 160" % [r3["any"], r3["far_any"]])


func _luma(c: Color) -> float:
	return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b


## The light on the face of a building that looks at the highway: ambient + the sun or moon on it + the lamps near it.
func _frontage(city: Node, k: Vector2i, node_name: String) -> Dictionary:
	var root := _root(city, k)
	var b := root.find_child(node_name, true, false) as Node3D if root != null else null
	if b == null:
		return {"light": -1.0, "lamps": 0.0, "at": Vector3.ZERO}
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in b.find_children("*", "MeshInstance3D", true, false):
		var a: AABB = mi.global_transform * mi.get_aabb()
		box = a if first else box.merge(a)
		first = false
	var west := k.x < -64
	var face_x := box.end.x if west else box.position.x       # the face toward the highway
	var normal := Vector3(1, 0, 0) if west else Vector3(-1, 0, 0)
	var at := Vector3(face_x + normal.x * 2.0, box.position.y + 1.5, box.get_center().z)
	var env: Environment = main.env
	var amb := _luma(env.ambient_light_color) * env.ambient_light_energy
	var direct := 0.0
	for l: DirectionalLight3D in [main.sun, main.moon]:
		if l != null and l.visible:
			var toward := l.global_transform.basis.z           # from the scene to the light
			direct += l.light_energy * maxf(0.0, toward.dot(normal)) * _luma(l.light_color)
	var lamps := 0.0
	var lamps_on := 0
	var lamps_all := get_tree().get_nodes_in_group("street_lights").size()
	for l in get_tree().get_nodes_in_group("street_lights"):
		var o := l as OmniLight3D
		if o == null or not o.is_visible_in_tree():
			continue
		lamps_on += 1
		var d := o.global_position.distance_to(at)
		if d < o.omni_range:
			lamps += o.light_energy * pow(1.0 - d / o.omni_range, o.omni_attenuation) * _luma(o.light_color) * 0.1
	return {"light": amb + direct + lamps, "amb": amb, "direct": direct, "lamps": lamps, "at": at, "on": lamps_on, "all": lamps_all}


func _light(city: Node, p: Node3D) -> void:
	for hour in [13, 23]:
		var hr: float = float(hour)
		Rules.set_value("base:time_of_day", hr)
		main.apply_light(hr)
		var t := 0.0
		while t < 4.0:
			p.global_position = main.ground(Vector3(HWY_X, 0.0, 7800.0)) + Vector3.UP * 0.3
			await get_tree().process_frame
			t += get_process_delta_time()
		var day: bool = hr < 18.0
		for f in [["Motors", MOTORS, "CarDealer"], ["Gully's", GULLYS, "OutFastFood"]]:
			var r := _frontage(city, f[1], f[2])
			var need := float(LIMITS["day_frontage_min"] if day else LIMITS["night_frontage_min"])
			print("OXGATE_SIGHTLINES light %02d:00 %s frontage: %.2f (ambient %.2f, sun/moon %.2f, lamps %.2f; %d of %d street lamps lit), needs %.2f" % [hour, f[0], r["light"], r.get("amb", 0.0), r.get("direct", 0.0), r["lamps"], r.get("on", 0), r.get("all", 0), need])
			if r["light"] < 0.0:
				_fail("%02d:00 %s frontage: the building %s is not there" % [hour, f[0], f[2]])
			elif r["light"] < need:
				_fail("%02d:00 %s frontage dark: %.2f, needs %.2f" % [hour, f[0], r["light"], need])
		if not day:
			for sg in signs:
				if sg["gully"]:
					var lit := _lit_panes(sg["node"])
					print("OXGATE_SIGHTLINES light 23:00 Gully's sign: %d lit panes" % lit)
					if lit < int(LIMITS["night_sign_lit_min"]):
						_fail("23:00 Gully's sign has %d lit panes, needs %d" % [lit, int(LIMITS["night_sign_lit_min"])])
