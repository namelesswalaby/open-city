extends Node
## Check (item 809, run 3; Codex rows 711, 743, 754): a painted model in a real placed block keeps its
## painting, as host and as guest, fresh and after two genuine returns read from the kept city.
##     host:  -- --host --map=example:yard --paintedblock --bake-dir=paintedblock --stream-keep_mb=0
##     guest: -- --join=127.0.0.1 --paintedblock --bake-dir=paintedblock_guest --stream-keep_mb=0
## The block is mods/example/blocks/painted_shops.tscn, the third square of the example yard: two
## copies of kit_shopfront_wide_b_painted (wall tints #9e2e1f and #33528c, metadata/wall_tint) and the
## flat kit_shopfront_wide_b. Each copy is held, where it stands in the city, to:
##   the image drawn is the sheet inside the model's own .glb (the 61,688-byte sheet of 23cea5c97,
##   its SHA-1 printed), whole and each window mods/base/painted.json lists (tools/painted_sheet.gd);
##   one material: the two copies wear the very same painted materials;
##   two tints: one copy's meshes wear the red, the other's the blue, and no painted mesh none;
##   the flat model: no painted material, no tint.
## H1 the host, fresh, by day; H2 the host by night (23:00).
## G1 the guest, fresh (its own cache, emptied when it starts: the square built live and kept);
## G2 the guest 1,600 m away until the square is taken down, and back: its buildings put back from
##    its kept file (buildings_kept true), not built live, and held to the same; G3 the same again
##    by night, the host's clock at 23:00.
## Made faults (on the host; the guest is the host's to judge): --painted-break (the image dropped),
## --painted-break=window (the first window blacked out), --painted-break=kept (a kept copy's tint
## lost: the host passes it to the guest when it joins, and G2 must FAIL).
## The host ends PAINTEDBLOCK: PASS or FAIL.

const Sheet := preload("res://tools/painted_sheet.gd")
const Baked := preload("res://core/baked.gd")
const BLOCK := "example:painted_shops"
const MODEL := "kit_shopfront_wide_b_painted"
const RED := Color("#9e2e1f")
const BLUE := Color("#33528c")
const LEAVE_M := 1600.0
const WAIT_CAP_MS := 120000

var main: Node
var city: Node
var me: Node3D
var failed := 0
var sheet: Image
var reports: Array = []        # the guest's: [label, faults, line]
var night_asked := false
var _seen := {}                 # (guest) what the square's buildings piece was read from, the last time it was built


func run(m: Node) -> void:
	main = m
	Net.no_capture = true
	sheet = Sheet.sheet_of(Mods.dir_of("base").path_join("models/%s.glb" % MODEL), "PAINTEDBLOCK")
	if multiplayer.is_server():
		for rule in ["base:pedestrians", "base:traffic", "base:police"]:
			Rules.set_value(rule, 0)
	_empty_cache()
	while not main.in_game or main.local_player() == null:
		await get_tree().process_frame
	Net.ui_open = false
	city = main.city
	me = main.local_player()
	if not multiplayer.is_server():
		await _guest_half()
		return
	var k := _square()
	if k == Vector2i(-9999, -9999):
		_check("the map has the block %s (run with --map=example:yard)" % BLOCK, false)
		return _end()
	await _settle(_at(k))
	var h1: Array = _inspect(k, "H1 host, fresh, day")
	for why in h1:
		_check(why, false)
	_check("H1 the host, fresh, by day: %d faults" % h1.size(), h1.is_empty())
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	print("PAINTEDBLOCK: a guest %s after %.1f s" % ["joined" if main.players.get_child_count() >= 2 else "did not join", waited])
	if Baked.fault_tint:
		for id in multiplayer.get_peers():
			kept_break.rpc_id(id)
	var t0 := Time.get_ticks_msec()
	while not night_asked and Time.get_ticks_msec() - t0 < 300000:
		await _wait(0.25)
	if night_asked:
		Rules.set_value("base:time_of_day", 23.0)
		await _settle(_at(k))
		var h2: Array = _inspect(k, "H2 host, night")
		for why in h2:
			_check(why, false)
		_check("H2 the host by night (23:00): %d faults" % h2.size(), h2.is_empty())
	t0 = Time.get_ticks_msec()
	while reports.size() < 3 and Time.get_ticks_msec() - t0 < 400000:
		await _wait(0.25)
	for label in ["G1", "G2", "G3"]:
		var r = reports.filter(func(x): return str(x[0]).begins_with(label))
		if r.is_empty():
			_check("%s the guest's report (none came)" % label, false)
			continue
		for why in r[0][1]:
			_check(why, false)
		_check("%s: %s" % [r[0][0], r[0][2]], (r[0][1] as Array).is_empty())
	_end()


func _guest_half() -> void:
	await _settle(me.global_position)      # (a guest's city knows a square once it is near: the spawn's built first)
	var k := _square()
	if k == Vector2i(-9999, -9999):
		_report(["G1 the guest, fresh", ["G1 the guest's city has no square of %s near its spawn" % BLOCK], "1 fault"])
		await _wait(2.0)
		main.quit_quietly()
		return
	var home := _at(k)
	await _settle(home)
	var g1: Array = _inspect(k, "G1 guest, fresh")
	var read1: Dictionary = city.bake_stats.duplicate(true)
	await _wait(1.0)        # (the square's file written, a slice after its trees)
	var p: String = Baked.path_of(city, k)
	var kept_file := FileAccess.file_exists(p)
	if not kept_file:
		g1.append("G1 the guest kept no file for the square (%s); refused: %s" % [p.get_file(), city.bake_stats["refused"]])
	_report(["G1 the guest, fresh: built live %s, kept file %s" % [_seen.get(k, "?"), kept_file], g1, "%d faults" % g1.size()])
	for i in 2:
		if i == 1:
			ask_night.rpc_id(1)
			var t0 := Time.get_ticks_msec()
			while float(Rules.get_value("base:time_of_day")) < 22.0 and Time.get_ticks_msec() - t0 < 30000:
				await _wait(0.25)
		var away: Vector3 = main.ground(home + Vector3(LEAVE_M, 0, 0)) + Vector3.UP
		await _settle(away)
		var t1 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t1 < WAIT_CAP_MS and (city.cells[k].get("root") != null or city.cells[k].has("building")):
			await get_tree().process_frame
			_put(away)
		var down: bool = city.cells[k].get("root") == null
		var before := int(city.bake_stats.get("buildings_read", 0))
		_seen.erase(k)
		await _settle(home)
		var label := "G%d the guest's return %d%s" % [i + 2, i + 1, ", night %.1f" % float(Rules.get_value("base:time_of_day")) if i == 1 else ""]
		var faults: Array = _inspect(k, label)
		var how: String = _seen.get(k, "never seen building")
		var read := int(city.bake_stats.get("buildings_read", 0)) - before
		if not down:
			faults.append("%s: the square was not taken down 1,600 m away" % label)
		if how != "kept file, buildings_kept":
			faults.append("%s: the buildings were not put back from the kept file (%s; refused %s, files refused %s)" % [label, how, city.bake_stats["refused"], Baked.refused])
		if read < 1:
			faults.append("%s: no buildings piece read from a file (%d)" % [label, read])
		_report([label + ": taken down %s, the buildings from %s, %d read" % [down, how, read], faults, "%d faults" % faults.size()])
	print("PAINTEDBLOCK guest: done (fresh: %s)" % [read1.get("buildings_read", 0)])
	await _wait(2.0)
	main.quit_quietly()


func _report(r: Array) -> void:
	print("PAINTEDBLOCK guest: %s: %s %s" % [r[0], r[2], r[1]])
	tell_host.rpc_id(1, r)


@rpc("any_peer", "call_remote", "reliable")
func tell_host(r: Array) -> void:
	if multiplayer.is_server():
		reports.append(r)


@rpc("authority", "call_remote", "reliable")
func kept_break() -> void:
	Baked.fault_tint = true
	print("PAINTEDBLOCK guest: with a fault made on purpose: a kept copy's wall tint lost")


@rpc("any_peer", "call_remote", "reliable")
func ask_night() -> void:
	if multiplayer.is_server():
		night_asked = true


## The faults of the block as it stands in square k: the painted copies, their art, material and
## tints, and the flat model; prints what it found.
func _inspect(k: Vector2i, label: String) -> Array:
	var out: Array = []
	var root = city.cells.get(k, {}).get("root")
	if root == null:
		return ["%s: the square is not up" % label]
	var red: Array = []         # [mesh, its painted materials]
	var blue: Array = []
	var bare := 0               # painted meshes with no tint, or one not either copy's
	var flat_tinted := 0
	var flat := 0
	var mats := {}
	for g: GeometryInstance3D in (root as Node).find_children("*", "GeometryInstance3D", true, false):
		if not g is MeshInstance3D or (g as MeshInstance3D).mesh == null or not g.is_visible_in_tree():
			continue
		var mi := g as MeshInstance3D
		var painted: Array = []
		for s in mi.mesh.get_surface_count():
			var m := mi.get_active_material(s)
			if m is ShaderMaterial and m.get_shader_parameter("image") is Texture2D:
				painted.append(m)
				mats[m] = true
		var tint = mi.get_instance_shader_parameter("wall_tint")
		if painted.is_empty():
			if _from_flat(mi):
				flat += 1
				if tint != null:
					flat_tinted += 1
			continue
		if tint is Color and tint.is_equal_approx(Color(RED, 1.0)):
			red.append([mi, painted])
		elif tint is Color and tint.is_equal_approx(Color(BLUE, 1.0)):
			blue.append([mi, painted])
		elif _takes_tint(painted):
			bare += 1
	var set_red := {}
	var set_blue := {}
	for e in red:
		for m in e[1]:
			set_red[m] = true
	for e in blue:
		for m in e[1]:
			set_blue[m] = true
	var shared: bool = not set_red.is_empty() and set_red.keys().all(func(m): return set_blue.has(m)) and set_blue.keys().all(func(m): return set_red.has(m))
	print("PAINTEDBLOCK: %s: %d red and %d blue painted meshes, %d untinted, %d painted materials (shared %s), %d flat meshes (%d tinted), hour %.1f" % [label, red.size(), blue.size(), bare, mats.size(), shared, flat, flat_tinted, float(Rules.get_value("base:time_of_day"))])
	if red.is_empty() or blue.is_empty():
		out.append("%s: the two copies do not wear their two tints (%d red, %d blue meshes)" % [label, red.size(), blue.size()])
	if bare > 0:
		out.append("%s: %d painted meshes that take a tint wear neither copy's" % [label, bare])
	if not shared:
		out.append("%s: the two copies do not share their painted materials (%d and %d)" % [label, set_red.size(), set_blue.size()])
	if mats.is_empty() or mats.size() > 2:
		out.append("%s: %d painted materials in the block (the model's two roles, shared, wanted)" % [label, mats.size()])
	if flat == 0:
		out.append("%s: the flat model is not drawn" % label)
	if flat_tinted > 0:
		out.append("%s: the flat model took a wall tint" % label)
	if sheet == null:
		out.append("the model's file holds no sheet")
	else:
		for m: ShaderMaterial in mats:
			var im: Image = (m.get_shader_parameter("image") as Texture2D).get_image()
			if im == null:
				out.append("%s: a painted material's image cannot be read" % label)
				continue
			for why in Sheet.faults(im, sheet, MODEL, "PAINTEDBLOCK", "%s, role %s" % [label, m.resource_name if m.resource_name != "" else str(m.get_instance_id())]):
				out.append(why)
	return out


## Whether a painted mesh is the wall's (its tinted role), so must wear a copy's tint.
func _takes_tint(mats: Array) -> bool:
	return mats.any(func(m): return m.get_shader_parameter("take_tint") == 1.0)


## Whether a mesh is the flat model's: its mesh comes from kit_shopfront_wide_b.glb (fresh: the
## piece's node; kept: the mesh resource's own path).
func _from_flat(mi: MeshInstance3D) -> bool:
	var p := mi.mesh.resource_path
	if p.contains("kit_shopfront_wide_b.glb"):
		return true
	var n: Node = mi
	while n != null:
		if n.scene_file_path.ends_with("kit_shopfront_wide_b.glb"):
			return true
		n = n.get_parent()
	return false


func _square() -> Vector2i:
	var seen: Array = []
	for x in range(-4, 6):
		for z in range(-4, 5):
			var c = city.cell_at(Vector2i(x, z))
			if c is Dictionary:
				seen.append(str(c.get("block_id", "?")))
				if str(c.get("block_id", "")) == BLOCK:
					return Vector2i(x, z)
	print("PAINTEDBLOCK: no %s among %d squares near the spawn: %s" % [BLOCK, seen.size(), seen.slice(0, 12)])
	return Vector2i(-9999, -9999)


func _at(k: Vector2i) -> Vector3:
	return main.ground(Vector3(k.x, 0, k.y) * float(city.cell_size) + Vector3(0, 0, 45)) + Vector3.UP


func _empty_cache() -> void:
	var tag := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bake-dir="):
			tag = a.get_slice("=", 1)
	if not tag.begins_with("paintedblock"):
		return
	for sub in DirAccess.get_directories_at("user://baked"):
		if sub.ends_with("_" + tag):
			for f in DirAccess.get_files_at("user://baked".path_join(sub)):
				DirAccess.remove_absolute(ProjectSettings.globalize_path("user://baked".path_join(sub).path_join(f)))


func _process(_d: float) -> void:
	if city == null:
		return
	for k in city.cells:
		var b = city.cells[k].get("building")
		if b != null and b.has("file") and not _seen.has(k):
			var f = b["file"]
			_seen[k] = "live" if f == null else ("kept file, buildings_kept" if f.buildings_kept else "kept file, buildings built live")


func _put(at: Vector3) -> void:
	me.global_position = at
	if "velocity" in me:
		me.velocity = Vector3.ZERO


## Stands the player at `at` until nothing waits to be built for a second (or WAIT_CAP_MS).
func _settle(at: Vector3) -> void:
	_put(at)
	var t0 := Time.get_ticks_msec()
	var calm := 0
	city.refresh(false, true)
	while Time.get_ticks_msec() - t0 < WAIT_CAP_MS and calm < 60:
		await get_tree().process_frame
		_put(at)
		calm = calm + 1 if city._to_build.size() + city._to_wake.size() + city._heights_jobs.size() == 0 and Time.get_ticks_msec() - t0 > 1000 else 0


func _check(label: String, ok: bool) -> void:
	if not ok:
		failed += 1
	print("PAINTEDBLOCK %s: %s" % ["ok" if ok else "FAIL", label])


func _end() -> void:
	print("PAINTEDBLOCK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.5)
	main.quit_quietly()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
