extends Node
## Stanehollow Quarry, the metro quarry branch's station (the PC's item 66; DEVLOG Iteration 228,
## Part 5, Windows 84, Parts 2 and 3): mods/base/blocks/stanehollow_quarry_station.tscn, stood by
## core/lines.gd on the line "quarry_line" on the Old Hole's station bench.
## Run: -- --host --quarrystation --map=base:region --port=24611.
## Verdicts:
##   stood     core/lines.gd took the scene (not a stand-in): the node Station_stanehollow_quarry is
##             there with its solid shapes, turned to the line; two platform markers and a board
##   bench     the land at the station's place is the bench's 58.0 (to 0.3 m), and so is the rail's floor
##   platforms rays down meet both platforms' tops, 1 m over the rail's floor (to 0.1 m), at 25 m
##             either side of the middle and at it
##   drift     the Drift's headwall: rays across its two piers meet it; a ray along the line through
##             the arch, 6 m over the rail's floor, meets nothing of it (the train's way is open);
##             one at 7.8 m meets the wall over the crown
## Made fault: --quarrystation-break=gone (the station's node is taken away before the rays:
## platforms and drift FAIL).
## With a window (not --headless) it also saves pictures to .test/quarry_station/.
## Ends with QUARRY_STATION: PASS or QUARRY_STATION: FAIL.

const NAME := "stanehollow_quarry"
const BENCH := 58.0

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
		print("QUARRY_STATION: FAIL (no lines on this map: run with --map=base:region)")
		get_tree().quit(1)
		return
	lines._make(city.cell_size)
	var s: Dictionary = {}
	for st: Dictionary in lines.stations:
		if st["name"] == NAME:
			s = st
	if s.is_empty():
		print("QUARRY_STATION: FAIL (no station %s on the map's lines)" % NAME)
		get_tree().quit(1)
		return
	var xf: Transform3D = s["xf"]
	var me: Node3D = main.local_player()
	if me != null:
		me.global_position = xf * Vector3(5.7, 1.5, 10.0)       # (on the platform: the squares round it load)
	for c: Vector2i in [s["k"], city.cell_of(xf * Vector3(0, 0, -100)), city.cell_of(xf * Vector3(0, 0, -50)), city.cell_of(xf * Vector3(0, 0, 40))]:
		if not city.is_loaded(c):
			city._load(c)
	var node: Node3D = null
	var waited := 0
	while waited < 1500 and node == null:
		await get_tree().physics_frame
		waited += 1
		if waited % 30 == 0:
			var found := get_tree().root.find_children("Station_" + NAME, "Node3D", true, false)
			node = found[0] as Node3D if not found.is_empty() else null
	for i in 60:
		await get_tree().physics_frame

	# stood
	var shapes := 0
	if node != null:
		shapes = node.find_children("*", "CollisionShape3D", true, false).size()
	var turned := node != null and node.global_transform.basis.z.normalized().dot(xf.basis.z) > 0.999 and node.global_position.distance_to(xf.origin) < 0.05
	var mk: Dictionary = s["markers"]
	_verdict("stood", str(s.get("source", "")).begins_with("scene") and node != null and shapes >= 4 and turned and mk["platform"].size() == 2 and mk["board"].size() == 1,
		"%s; the node %s, %d solid shapes, %s; %d platforms, %d board; at (%.1f, %.2f, %.1f), drop %.2f" % [
		s.get("source", "?"), "there" if node != null else "NOT THERE", shapes, "turned to the line" if turned else "NOT turned",
		mk["platform"].size(), mk["board"].size(), xf.origin.x, xf.origin.y, xf.origin.z, float(s["drop"])])
	if failed.has("stood"):
		_end()
		return
	var drift := node.get_node_or_null("Drift") as Node3D
	if OS.get_cmdline_user_args().has("--quarrystation-break=gone"):
		node.get_parent().remove_child(node)
		node.queue_free()
		for i in 10:
			await get_tree().physics_frame

	# bench
	var land := float(city.height(xf.origin.x, xf.origin.z))
	_verdict("bench", absf(land - BENCH) < 0.3 and absf(xf.origin.y - BENCH) < 0.01,
		"the land at the station %.2f m, the rail's floor %.2f m (the bench %.1f)" % [land, xf.origin.y, BENCH])

	# platforms
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var met := 0
	var bad: Array = []
	for side in [5.7, -5.7]:
		for lz in [-25.0, 0.0, 25.0]:
			var w: Vector3 = xf * Vector3(side, 4.0, lz)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(w, w + Vector3.DOWN * 8.0))
			if not hit.is_empty() and absf(hit["position"].y - (xf.origin.y + 1.0)) < 0.1:
				met += 1
			elif bad.size() < 3:
				bad.append("(%.1f, %.0f): %s" % [side, lz, "nothing" if hit.is_empty() else "%s at %.2f" % [hit["collider"].name, hit["position"].y]])
	_verdict("platforms", met == 6, "%d of 6 rays met a platform's top at %.2f m%s" % [met, xf.origin.y + 1.0, ("; " + "; ".join(bad)) if bad else ""])

	# drift
	var piers := 0
	var open_ok := false
	var crown_ok := false
	var where := "no Drift node"
	if drift != null:
		var d: Transform3D = drift.global_transform
		where = "its face at (%.1f, %.1f), %.1f m back along the line" % [d.origin.x, d.origin.z, -(xf.affine_inverse() * d.origin).z]
		for px in [-6.8, 6.8]:
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(px, 3.0, 1.0), d * Vector3(px, 3.0, -4.0)))
			if not hit.is_empty() and drift.is_ancestor_of(hit["collider"]) and absf((d.affine_inverse() * hit["position"]).z) < 0.3:
				piers += 1
			else:
				where += "; pier %.1f: %s" % [px, "nothing" if hit.is_empty() else "%s at z %.2f" % [hit["collider"].name, (d.affine_inverse() * hit["position"]).z]]
		var through := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(0, 6.0, 4.0), d * Vector3(0, 6.0, -4.0)))
		open_ok = through.is_empty() or absf((d.affine_inverse() * through["position"]).z) > 1.8
		var over := space.intersect_ray(PhysicsRayQueryParameters3D.create(d * Vector3(0, 7.8, 4.0), d * Vector3(0, 7.8, -4.0)))
		crown_ok = not over.is_empty() and absf((d.affine_inverse() * over["position"]).z) < 0.3
	_verdict("drift", piers == 2 and open_ok and crown_ok and node.is_inside_tree(),
		"%s; %d of 2 piers solid, the arch %s at 6 m, the wall %s at 7.8 m" % [where, piers, "open" if open_ok else "SHUT", "met" if crown_ok else "NOT met"])

	if DisplayServer.get_name() != "headless" and node.is_inside_tree():
		await _pictures(xf)
	_end()


## Pictures from a camera of our own: along the platform, the Drift from the platform, and the pit's rim.
func _pictures(xf: Transform3D) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.test/quarry_station"))
	var cam := Camera3D.new()
	cam.fov = 65.0
	cam.far = 3000.0
	add_child(cam)
	cam.current = true
	var hud: Array = []
	for c in main.get_children():
		if c is CanvasLayer and c.visible:
			c.visible = false
			hud.append(c)
	var views := {
		"platform": [xf * Vector3(6.0, 2.7, 28.0), xf * Vector3(3.0, 1.5, -60.0)],
		"drift": [xf * Vector3(-5.5, 2.6, -20.0), xf * Vector3(2.0, 3.5, -98.0)],
		"rim_east": [Vector3(7842.0, 74.0, 5420.0), xf * Vector3(0, 2.0, -20.0)],
		"rim_north": [Vector3(7640.0, 72.0, 5240.0), xf * Vector3(-4.0, 0.0, -10.0)],
	}
	for key: String in views:
		cam.global_transform = Transform3D(Basis(), views[key][0]).looking_at(views[key][1], Vector3.UP)
		for i in 60:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		img.save_png("res://.test/quarry_station/%s.png" % key)
		print("QUARRY_STATION picture: .test/quarry_station/%s.png" % key)
	for c in hud:
		c.visible = true
	cam.queue_free()


func _verdict(name: String, ok: bool, text: String) -> void:
	if not ok:
		failed.append(name)
	print("QUARRY_STATION %s: %s %s" % [name, "ok." if ok else "FAILED.", text])


func _end() -> void:
	print("QUARRY_STATION: PASS" if failed.is_empty() else "QUARRY_STATION: FAIL: " + "; ".join(failed))
	get_tree().quit(0 if failed.is_empty() else 1)
