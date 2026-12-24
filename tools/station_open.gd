extends Node
## The metro's open stations as a scene (Windows 99; the metro's P2b, DEVLOG Iteration 228, Part 5 and 7):
## Yards and College Hill on the region, both from mods/base/blocks/station_open.tscn (art/metro_station_open.py's
## models, L4's platform and board markers). Run: -- --host --station-open --map=base:region --port=24601.
## Verdicts, for each of the two stations:
##   stood     core/lines.gd took the scene and stood it in its square, turned to the line, with its solids
##   platforms rays down from 2 m over each platform marker meet the station at the platform's height
##             (nothing of the map stands on it: a cut's wall, a barrier, a building)
##   tracks    rays down over both tracks the length of the platforms meet nothing above 0.3 m over the
##             rails (the train's way is clear)
##   open      city.under_at says nothing on the platforms: an open station is not under
##   the way in  a bot (the host's own player) walks from the land beside the station onto a platform,
##             along it, over the footbridge to the other platform and back out to the land: every leg
##             reached, never lifted, never wet
## Made fault: --station-open-break=low (the station is stood 1.5 m lower, into the land: platforms and tracks FAIL at both).
## --station-open-survey prints the land across the line at each station, for laying one out.
## With a window (not --headless) it also saves pictures to .test/station_open/.
## Ends with STATION_OPEN: PASS or STATION_OPEN: FAIL.

const NAMES := ["yards", "college_hill"]

var main: Node
var failed: Array = []


func run(m: Node) -> void:
	main = m
	while not main.in_game:
		await get_tree().physics_frame
	for i in 10:
		await get_tree().physics_frame
	var city: Node = main.city
	var lines = city.ways.lines if city.ways != null and city.ways.lines != null else null
	if lines == null:
		print("STATION_OPEN: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit(1)
		return
	var args := OS.get_cmdline_user_args()
	lines._make(city.cell_size)
	# (no trains: the tracks' rays and the walk are about the station, and a train standing in it meets them)
	var trains: Node = main.get("trains")
	if trains != null:
		trains.process_mode = Node.PROCESS_MODE_DISABLED
		for key in trains.shown.keys():
			for body: Node in trains.shown[key]:
				body.queue_free()
		trains.shown.clear()
	if args.has("--station-open-break=low"):
		for st: Dictionary in lines.stations:
			if st["name"] in NAMES:
				st["xf"].origin.y -= 1.5
	for nm: String in NAMES:
		var s: Dictionary = {}
		for st: Dictionary in lines.stations:
			if st["name"] == nm:
				s = st
		if s.is_empty():
			_verdict(nm, "stood", false, "no station %s on the map's lines" % nm)
			continue
		if args.has("--station-open-survey"):
			_survey(nm, s, lines, city)
			continue
		await _station(nm, s, lines, city)
	_end()


func _survey(nm: String, s: Dictionary, lines, city: Node) -> void:
	var xf: Transform3D = s["xf"]
	print("SURVEY %s at (%.1f, %.1f, %.1f), along (%.2f, %.2f), right (%.2f, %.2f), source %s" % [nm, xf.origin.x, xf.origin.y, xf.origin.z,
		xf.basis.z.x, xf.basis.z.z, xf.basis.x.x, xf.basis.x.z, s.get("source", "?")])
	for lz: float in [-50.0, -30.0, 0.0, 30.0, 50.0]:
		var row: Array = []
		var lx := -40.0
		while lx <= 40.0:
			var w: Vector3 = xf * Vector3(lx, 0, lz)
			row.append("%+.0f:%.1f" % [lx, float(lines.land.call(w.x, w.z)) - xf.origin.y])
			lx += 2.0
		print("SURVEY %s z %+.0f land over rails: %s" % [nm, lz, " ".join(row)])


func _station(nm: String, s: Dictionary, lines, city: Node) -> void:
	var xf: Transform3D = s["xf"]
	var k: Vector2i = s["k"]
	var me: Node = main.local_player()
	var near: Vector3 = xf * Vector3(-9.0, 0, -44.0)          # (the squares round the player stay built: stand by the station first)
	near.y = city.height(near.x, near.z) + 1.0
	me.global_position = near
	me.velocity = Vector3.ZERO
	for c: Vector2i in [k, city.cell_of(xf * Vector3(0, 0, -40)), city.cell_of(xf * Vector3(0, 0, 40)), city.cell_of(xf * Vector3(-20, 0, 0)), city.cell_of(xf * Vector3(20, 0, 0))]:
		if not city.is_loaded(c):
			city._load(c)
	var node: Node3D = null
	var waited := 0
	while waited < 1200 and node == null:
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			var found := get_tree().root.find_children("Station_" + nm, "Node3D", true, false)
			node = found[0] as Node3D if not found.is_empty() else null
	for i in 30:
		await get_tree().physics_frame
	var shapes := 0
	if node != null:
		shapes = node.find_children("*", "CollisionShape3D", true, false).size()
	var turned := node != null and node.global_transform.basis.z.normalized().dot(xf.basis.z) > 0.999 and node.global_position.distance_to(xf.origin) < 0.05
	var plats: Array = s["markers"]["platform"]
	_verdict(nm, "stood", str(s.get("source", "")).begins_with("scene") and node != null and shapes >= 1 and turned and plats.size() == 2,
		"%s; the node %s, %d solid shapes, %s, %d platform markers, %d boards; at (%.1f, %.1f, %.1f)" % [s.get("source", "?"), "there" if node != null else "NOT THERE",
		shapes, "turned to the line" if turned else "NOT turned", plats.size(), s["markers"]["board"].size(), xf.origin.x, xf.origin.y, xf.origin.z])
	if node == null:
		return
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var ray := func(from: Vector3, to: Vector3) -> Dictionary:
		return space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))
	# platforms
	var on := 0
	var of := 0
	var bad: Array = []
	for p: Dictionary in plats:
		var at: Transform3D = p["at"]
		var size: Vector2 = p["size"]
		var lz := -size.x * 0.5 + 1.0
		while lz <= size.x * 0.5 - 1.0:
			var lx := 0.4
			while lx <= size.y - 0.4:
				var lp: Vector3 = at * Vector3(lx, 0, lz)
				var w: Vector3 = xf * lp
				of += 1
				var hit: Dictionary = ray.call(w + Vector3.UP * 2.0, w + Vector3.DOWN * 2.0)
				# (the station's own: its top, or a bench, a post or a stair on it; never the map's)
				if not hit.is_empty() and node.is_ancestor_of(hit["collider"]) and hit["position"].y - w.y > -0.1:
					on += 1
				elif bad.size() < 4:
					bad.append("(%.1f, %.1f): %s" % [lp.x, lp.z, "nothing" if hit.is_empty() else "%s at %+.2f" % [hit["collider"].name, hit["position"].y - w.y]])
				lx += 1.0
			lz += 2.0
	_verdict(nm, "platforms", of > 0 and on == of, "%d of %d rays from 2 m over the platforms meet the station on the platform's top%s" % [on, of, ("; " + "; ".join(bad)) if bad else ""])
	# tracks
	var clear := 0
	var clear_of := 0
	var tbad: Array = []
	for tx: float in [-1.8, 1.8]:
		var lz := -36.0
		while lz <= 36.0:
			var w: Vector3 = xf * Vector3(tx, 0, lz)
			clear_of += 1
			var hit: Dictionary = ray.call(w + Vector3.UP * 4.4, w + Vector3.DOWN * 0.5)
			if hit.is_empty() or hit["position"].y - w.y < 0.3:
				clear += 1
			elif tbad.size() < 4:
				tbad.append("(%.1f, %.1f): %s at %+.2f" % [tx, lz, hit["collider"].name, hit["position"].y - w.y])
			lz += 2.0
	_verdict(nm, "tracks", clear == clear_of, "%d of %d rays down over the tracks meet nothing above 0.3 m over the rails%s" % [clear, clear_of, ("; " + "; ".join(tbad)) if tbad else ""])
	# open
	var und := 0
	for lp: Vector3 in [Vector3(6.0, 1.2, 0.0), Vector3(-6.0, 1.2, -10.0), Vector3(0.0, 0.2, 0.0)]:
		if not city.under_at(xf * lp).is_empty():
			und += 1
	_verdict(nm, "open", und == 0, "under_at says under at %d of 3 places on the platforms and the track" % und)
	# the way in
	var way: Array = node.get_meta("way", [])
	await _walk(nm, xf, way, city)
	if DisplayServer.get_name() != "headless":
		await _pictures(nm, xf)


## The way in: the scene's meta "way" is a list of [name, x, z, secs] in the station's space; the first
## is where the bot starts (on the land, its height read there), the last where it must end, on the land.
func _walk(nm: String, xf: Transform3D, way: Array, city: Node) -> void:
	if way.size() < 2:
		_verdict(nm, "the way in", false, "the scene says no way in (meta \"way\")")
		return
	var me: Node = main.local_player()
	var s0: Vector3 = xf * Vector3(float(way[0][1]), 0, float(way[0][2]))
	s0.y = city.height(s0.x, s0.z) + 0.4
	for i in 30:
		me.global_position = s0
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
	var lifted0: int = me.lifted
	var wet := 0
	var ok := true
	var said: Array = []
	for n in range(1, way.size()):
		var leg: Array = way[n]
		var target: Vector3 = xf * Vector3(float(leg[1]), 0, float(leg[2]))
		var frames := 0
		var reached := false
		var t0 := Time.get_ticks_msec()
		Input.action_press("move_fwd")
		while frames < int(float(leg[3]) * 60.0):
			var p: Vector3 = me.global_position
			var to := Vector2(target.x - p.x, target.z - p.z)
			if to.length() < 0.6:
				reached = true
				break
			me.rotation.y = atan2(-to.x, -to.y)
			me.stamina = 1.0
			await get_tree().physics_frame
			frames += 1
			if str(me.stance) in ["swim", "dive"]:
				wet += 1
			if me.lifted != lifted0 or me.global_position.y < xf.origin.y - 3.0:
				break
		Input.action_release("move_fwd")
		for i in 3:
			me.velocity = Vector3.ZERO
			await get_tree().physics_frame
		var p2: Vector3 = me.global_position
		said.append("%s %s in %.1f s (%.2f m over the rails)" % [leg[0], "reached" if reached else "NOT REACHED (%.1f m short)" % Vector2(target.x - p2.x, target.z - p2.z).length(),
			(Time.get_ticks_msec() - t0) / 1000.0, p2.y - xf.origin.y])
		if not reached or me.lifted != lifted0:
			ok = false
			break
	var end: Vector3 = me.global_position
	var on_land: bool = absf(end.y - city.height(end.x, end.z)) < 0.7
	_verdict(nm, "the way in", ok and wet == 0 and on_land, "%s; lifted %d, wet %d frames; ends %s" % ["; ".join(said), me.lifted - lifted0, wet,
		"on the land" if on_land else "NOT on the land (%.2f m over it)" % (end.y - city.height(end.x, end.z))])


func _pictures(nm: String, xf: Transform3D) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/station_open"))
	var me: Node = main.local_player()
	me.global_position = xf * Vector3(-30.0, 30.0, 60.0)
	var cam := Camera3D.new()
	cam.fov = 70.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var views := {
		"above": [Vector3(0.5, 70.0, 0.0), Vector3(0.0, 0.0, 0.0)],
		"street": [Vector3(-28.0, 9.0, -48.0), Vector3(0.0, 2.0, 0.0)],
		"platform": [Vector3(6.5, 2.7, -34.0), Vector3(5.0, 1.8, 20.0)],
		"bridge": [Vector3(0.0, 9.5, 10.0), Vector3(0.0, 1.0, -30.0)],
	}
	for key: String in views:
		cam.global_transform = Transform3D(Basis(), xf * views[key][0]).looking_at(xf * views[key][1], Vector3.UP)
		for i in 40:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png("res://.test/station_open/%s_%s.png" % [nm, key])
		print("STATION_OPEN picture: .test/station_open/%s_%s.png" % [nm, key])
	for c in hud:
		c.visible = true
	cam.queue_free()


func _verdict(nm: String, name: String, ok: bool, text: String) -> void:
	if not ok:
		failed.append(nm + " " + name)
	print("STATION_OPEN %s %s: %s %s" % [nm, name, "ok." if ok else "FAILED.", text])


func _end() -> void:
	print("STATION_OPEN: PASS" if failed.is_empty() else "STATION_OPEN: FAIL: " + "; ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)
