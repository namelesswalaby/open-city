extends Node
## Check, both halves (the guest half owed by Windows 727 and 731): Oxgate's strip, mall, hospital, medical offices
## and clinic, their painted models, on a guest's screen.
##     -- --host --oxpaintguest --map=base:region --bake-dir=A --port=N        the host (waits up to 90 s for a guest)
##     -- --join=127.0.0.1 --oxpaintguest --map=base:region --bake-dir=B --port=N   the guest, beside it
## The squares are the map's own: every cell whose block is base:oxgate_strip_*, _mall_*, _hospital_*, _medical_* or
## _clinic_* (45 on region.json). The host stands at dusk (an hour after sunset when the night is between 0.3 and
## 0.8, so the lit share is still climbing and a different hour lights different windows).
##   P1 each square, both players stood in it: every painted piece the host's city built there (a model whose surfaces
##      draw its own image) is built on the guest's as well, the same model at the same place and turn (5 cm, 0.01 rad),
##      the same painted surfaces, images and wall tint; and the squares Windows 727 and 731 painted have some
##   P2 the same squares at that hour: every lit surface on the host is lit on the guest (the same mask, lamp and
##      share), the far version there on both, and the windows lit at this hour (NightGlass.window_lit, the shader's own
##      sum, at the mesh's place and the machine's own night) are the same windows on both; some are lit
##   D  a painted door, one on the strip and one in the mall/hospital/clinic group: the host finds a doorway in a
##      walk-in building (a person's capsule goes from 2.5 m outside to 3 m inside with a floor under it all the way,
##      through a face that is wall somewhere else along it: no wall, no door);
##      the guest is stood outside it and walks in by the forward key; the guest says it is 2 m or more inside, and the
##      host has the guest's body there too (within 1 m of where the guest says, inside, on the floor)
##   C  a car through a lot, one on the strip and one at the mall: the host finds a straight aisle in the lot (25 m either side
##      of the square's middle, 40 m long or more) a car's box goes the length of (meeting nothing solid, no step over 0.3 m in a metre); the guest asks for a sedan at one end
##      (request_spawn, as the spawn menu does), gets in and drives it to the other end; while it drives the guest
##      sends where its car is every quarter second and the host's own copy is compared with each (3 m, height 0.6 m);
##      at the end, stopped, both within 1.5 m, and the host's copy stands on the ground
## Doorways looked for and not found, in walk-in buildings of these squares, are printed as OXPAINTGUEST note lines:
## the town's own faults, not this check's.
## Ends with OXPAINTGUEST: PASS or FAIL (n). Made faults, on the guest alone (a list with commas, or one), each must FAIL:
##   --oxpaintguest-break=dark   the first lit building the guest reads wears its plain material: drawn dark (P2)
##   --oxpaintguest-break=bare   the first painted piece the guest reads is taken away (P1)
##   --oxpaintguest-break=door   a pane across each doorway the guest is asked to walk, on its machine only (D)
##   --oxpaintguest-break=lift   the guest shows every vehicle 3 m high (C)

const NightGlass := preload("res://core/blocks/night_glass.gd")
const Daylight := preload("res://core/daylight.gd")
const CAR := "base:sedan"
const FIXED := 1
const STEP := 0.3
const FAMILIES := ["oxgate_strip_", "oxgate_mall_", "oxgate_hospital_", "oxgate_medical_", "oxgate_clinic_"]
## The squares Windows 731 painted (its commit's block files); every strip square is Windows 727's.
const PAINTED_731 := ["mall_a1", "mall_a3", "mall_a4", "mall_b1", "mall_b3", "mall_b4", "mall_c1", "mall_c3", "mall_c4",
	"mall_d1", "mall_d3", "mall_d4", "hospital_a2", "hospital_b1", "hospital_b2", "hospital_c2", "medical_a1",
	"medical_b1", "medical_c1", "clinic_a1", "clinic_a2"]

var main: Node
var city: Node
var me: Node3D
var failed := 0
var said := 0
var guest := 0
var only := ""
var breaks: Array = []
var _rep = null
var squares: Dictionary = {}        # Vector2i -> block name (no "base:")
var hour := 13.0
var _trail: Array = []               # host: [the guest's car's place it sent, the host's copy's place then]
var _trail_car := ""
var _broke_dark := false
var _broke_bare := false
var _mask_ids := {}                  # a mask texture -> its window numbers


func run(m: Node) -> void:
	main = m
	name = "OxPaintGuest"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--oxpaintguest-break="):
			breaks = Array(a.get_slice("=", 1).split(","))
		if a.begins_with("--oxpaintguest-only="):
			only = a.get_slice("=", 1)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	_load()
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	_say(not multiplayer.get_peers().is_empty(), "a guest joined (%.1f s)" % waited)
	_say(squares.size() >= 39, "the map has the town's strip and medical squares (%d)" % squares.size())
	if multiplayer.get_peers().is_empty() or squares.is_empty():
		_finish()
		return
	guest = int(multiplayer.get_peers()[0])
	hour = _dusk()
	Rules.set_value("base:time_of_day", hour)
	await _wait(1.0)
	if only in ["", "paint"]:
		await _paint()
	if only in ["", "door"]:
		await _doors()
	if only in ["", "car"]:
		await _cars()
	_finish()


func _load() -> void:
	city = main.city
	squares = {}
	for c in city.map.get("cells", []):
		var b := str(c.get("block", "")).trim_prefix("base:")
		for f: String in FAMILIES:
			if b.begins_with(f):
				squares[Vector2i(int(c["at"][0]), int(c["at"][1]))] = b


func _finish() -> void:
	var want := 4 if only != "" else 12
	var ok := failed == 0 and said >= want
	print("OXPAINTGUEST: %s" % ("PASS" if ok else "FAIL (%d failed, %d verdicts)" % [failed, said]))
	if guest != 0:
		_ans.rpc_id(guest, {"finished": true})
		await _wait(0.5)
	get_tree().quit(0 if ok else 1)


## An hour after sunset when the night is between 0.3 and 0.8 (about 0.55 if it can be had).
func _dusk() -> float:
	var curve := Daylight.curve(Mods.rules.get("base:time_of_day", {}))
	var best := 21.0
	var best_d := INF
	var h := float(curve["sunset"])
	while h < float(curve["sunset"]) + 3.0:
		var night := 1.0 - Daylight.light(h, curve)
		if night > 0.3 and night < 0.8 and absf(night - 0.55) < best_d:
			best_d = absf(night - 0.55)
			best = h
		h += 0.05
	return snappedf(best, 0.05)


# ---- both machines: the readers ---------------------------------------------------------------------------------------

func _night() -> float:
	var curve := Daylight.curve(Mods.rules.get("base:time_of_day", {}))
	var light := Daylight.light(float(Rules.get_value("base:time_of_day", 13.0)), curve)
	if main.weather_keeper != null:
		light *= float(main.weather_keeper.seen.get("light", 1.0))
	return 1.0 - light


func _ids(mask: Texture2D) -> Array:
	if _mask_ids.has(mask):
		return _mask_ids[mask]
	var out: Array = []
	var img := mask.get_image()
	if img != null:
		var seen := {}
		for b in img.get_data():
			if b > 0:
				seen[b] = true
		out = seen.keys()
		out.sort()
	_mask_ids[mask] = [out, hash(img.get_data()) if img != null else 0]
	return _mask_ids[mask]


func _under_far(mi: Node, top: Node) -> bool:
	var n: Node = mi
	while n != null and n != top:
		if str(n.name) == "Far":
			return true
		n = n.get_parent()
	return false


## What of one square is drawn here: {piece path: its reading}. Pieces are those placed from a model file.
func _read(k: Vector2i) -> Dictionary:
	var cell = city.cells.get(k)
	var root = cell.get("root") if cell != null else null
	var out := {}
	if root == null or not is_instance_valid(root):
		return out
	var night := _night()
	var pieces: Array = []
	for n: Node in (root as Node).find_children("*", "Node3D", true, false):
		if n.scene_file_path != "" and n.scene_file_path.contains("_painted") and str(n.name) != "Far":
			pieces.append(n)          # (a far version is read as part of its piece: "far", "far_lit")
	if not multiplayer.is_server() and "bare" in breaks and not _broke_bare and not pieces.is_empty():
		_broke_bare = true
		pieces[0].get_parent().remove_child(pieces[0])
		pieces[0].queue_free()
		pieces.remove_at(0)
	for n: Node3D in pieces:
		var r := {"model": n.scene_file_path.get_file(), "at": n.global_position.snapped(Vector3(0.05, 0.05, 0.05)),
			"yaw": snappedf(n.global_rotation.y, 0.01), "painted": 0, "images": [], "tint": "", "lit": [], "far_lit": 0,
			"far": n.has_node("Far"), "on": 0, "windows": 0}
		var images := {}
		var lit_here: Array = []
		for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			var far := _under_far(mi, n)
			for s in mi.mesh.get_surface_count():
				var mat := mi.get_surface_override_material(s)
				if not (mat is ShaderMaterial) or (mat as ShaderMaterial).shader == null:
					continue
				var sm := mat as ShaderMaterial
				var lit: bool = sm.shader.code.contains("oc_window_light")
				if far:
					r["far_lit"] += 1 if lit else 0
					continue
				var img = sm.get_shader_parameter("image")
				if img == null:
					continue
				r["painted"] += 1
				images[str((img as Texture2D).resource_path) if (img as Texture2D).resource_path != "" else "%dx%d" % [(img as Texture2D).get_width(), (img as Texture2D).get_height()]] = true
				var t = mi.get_instance_shader_parameter("wall_tint")
				if t != null:
					r["tint"] = (t as Color).to_html()
				if lit:
					lit_here.append([mi, sm])
		if not multiplayer.is_server() and "dark" in breaks and not _broke_dark and not lit_here.is_empty():
			_broke_dark = true          # (the made fault: this building drawn with its plain material, its windows dark)
			for e in lit_here:
				var base = NightGlass._lit_of.get(e[1])
				for s in (e[0] as MeshInstance3D).mesh.get_surface_count():
					if (e[0] as MeshInstance3D).get_surface_override_material(s) == e[1] and base != null:
						(e[0] as MeshInstance3D).set_surface_override_material(s, base[0])
			lit_here = []
		for e in lit_here:
			var sm: ShaderMaterial = e[1]
			var mask = sm.get_shader_parameter("lit_mask")
			var share := float(sm.get_shader_parameter("lit_share"))
			var ids: Array = _ids(mask)[0] if mask != null else []
			var on := 0
			for id in ids:
				if NightGlass.window_lit(int(id), (e[0] as MeshInstance3D).global_position, share, night):
					on += 1
			r["lit"].append("%s|%s|%.3f|%.3f|%d" % [str(_ids(mask)[1]) if mask != null else "-", str(sm.get_shader_parameter("lit_lamp")), share, float(sm.get_shader_parameter("lit_power")), ids.size()])
			r["on"] += on
			r["windows"] += ids.size()
		r["lit"].sort()
		r["images"] = images.keys()
		r["images"].sort()
		out[str((root as Node).get_path_to(n))] = r
	return out


func _built(k: Vector2i) -> bool:
	return city.is_loaded(k)


## Waits until square k is built here and its pieces stop coming; how long it took.
func _settle(k: Vector2i, secs := 60.0) -> float:
	var t := 0.0
	while not _built(k) and t < secs:
		await _wait(0.25)
		t += 0.25
	var last := -1
	var same := 0
	while same < 3 and t < secs:
		var n := _read_count(k)
		same = same + 1 if n == last else 0
		last = n
		await _wait(0.4)
		t += 0.4
	return t


func _read_count(k: Vector2i) -> int:
	var cell = city.cells.get(k)
	var root = cell.get("root") if cell != null else null
	if root == null or not is_instance_valid(root):
		return -1
	return (root as Node).find_children("*", "MeshInstance3D", true, false).size()


# ---- the host's half --------------------------------------------------------------------------------------------------

func _centre(k: Vector2i) -> Vector3:
	var x := k.x * 100.0
	var z := k.y * 100.0
	return Vector3(x, _h(x, z), z)


func _paint() -> void:
	var keys: Array = squares.keys()
	keys.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
	var missing: Array = []
	var differs: Array = []
	var bare: Array = []
	var lit_off: Array = []
	var dark: Array = []
	var pieces := 0
	var lit_pieces := 0
	var on_host := 0
	var windows := 0
	var g_night := -1.0
	var g_hour := -1.0
	for k: Vector2i in keys:
		var at := _centre(k)
		await _put_both(at + Vector3(3, 1, 3), at + Vector3(-3, 1, -3))
		await _settle(k)
		var mine := _read(k)
		var theirs = await _ask("read", [k], 90.0)
		if theirs == null:
			missing.append("%s: the guest did not answer" % squares[k])
			continue
		g_night = float(theirs["night"])
		g_hour = float(theirs["hour"])
		var gr: Dictionary = theirs["r"]
		var name_k: String = str(squares[k]).trim_prefix("oxgate_")
		if mine.is_empty() and (name_k.begins_with("strip_") or name_k in PAINTED_731):
			bare.append(str(squares[k]))
		for p: String in mine:
			var a: Dictionary = mine[p]
			pieces += 1
			if not gr.has(p):
				missing.append("%s/%s (%s) is not on the guest's" % [squares[k], p, a["model"]])
				continue
			var b: Dictionary = gr[p]
			for f in ["model", "at", "yaw", "painted", "images", "tint", "far"]:
				if a[f] != b[f]:
					differs.append("%s/%s %s: host %s, guest %s" % [squares[k], p, f, str(a[f]), str(b[f])])
					break
			if not a["lit"].is_empty():
				lit_pieces += 1
				on_host += int(a["on"])
				windows += int(a["windows"])
			if a["lit"] != b["lit"] or a["far_lit"] != b["far_lit"]:
				dark.append("%s/%s (%s): host %d lit surfaces near, %d far; guest %d and %d" % [squares[k], p, a["model"], a["lit"].size(), a["far_lit"], b["lit"].size(), b["far_lit"]])
			elif a["on"] != b["on"]:
				lit_off.append("%s/%s: host %d windows lit, guest %d" % [squares[k], p, a["on"], b["on"]])
		for p: String in gr:
			if not mine.has(p):
				missing.append("%s/%s (%s) is on the guest's and not the host's" % [squares[k], p, gr[p]["model"]])
		print("OXPAINTGUEST square %s %s: %d painted pieces here, %d on the guest's" % [k, squares[k], mine.size(), gr.size()])
	_say(missing.is_empty() and differs.is_empty() and pieces > 100, "P1 %d squares, %d painted pieces: the guest's are the host's, model, place, turn, images, tint%s" % [keys.size(), pieces, "" if missing.is_empty() and differs.is_empty() else ": " + "; ".join((missing + differs).slice(0, 8))])
	_say(bare.is_empty(), "P1 every square Windows 727 and 731 painted wears painted models on the host%s" % ("" if bare.is_empty() else ": none in " + ", ".join(bare)))
	var my_night := _night()
	_say(absf(g_night - my_night) < 0.01 and absf(g_hour - hour) < 0.01, "P2 the guest's hour is the host's: %.2f and %.2f, night %.2f and %.2f" % [hour, g_hour, my_night, g_night])
	_say(dark.is_empty() and lit_pieces > 50, "P2 %d buildings light their windows on the host; on the guest each wears the same lit surfaces, mask, lamp and share, near and far%s" % [lit_pieces, "" if dark.is_empty() else ": " + "; ".join(dark.slice(0, 8))])
	_say(lit_off.is_empty() and on_host > 0 and on_host < windows, "P2 at %.2f h the same windows are lit on both, %d of %d%s" % [hour, on_host, windows, "" if lit_off.is_empty() else ": " + "; ".join(lit_off.slice(0, 8))])


## The walk-in pieces of square k (on the host, built), each [piece node, its box in its own frame].
func _walk_ins(k: Vector2i) -> Array:
	var cell = city.cells.get(k)
	var root = cell.get("root") if cell != null else null
	var out: Array = []
	if root == null:
		return out
	for n: Node in (root as Node).find_children("*", "Node3D", true, false):
		if n.scene_file_path != "" and n.has_meta("walk_in") and bool(n.get_meta("walk_in")):
			var inv := (n as Node3D).global_transform.affine_inverse()
			var box := AABB()
			var first := true
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				if mi.mesh == null or _under_far(mi, n):
					continue
				var part: AABB = (inv * mi.global_transform) * mi.get_aabb()
				box = part if first else box.merge(part)
				first = false
			if not first:
				out.append([n, box])
	return out


## A doorway into a walk-in building: [outside, inside, the way in] in the world, or [] for none.
func _doorway(n: Node3D, box: AABB) -> Array:
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.6
	var c := box.get_center()
	var sides := [[Vector3(0, 0, 1), box.end.z, box.size.x, Vector3(1, 0, 0), box.size.z], [Vector3(0, 0, -1), box.position.z, box.size.x, Vector3(1, 0, 0), box.size.z],
		[Vector3(1, 0, 0), box.end.x, box.size.z, Vector3(0, 0, 1), box.size.x], [Vector3(-1, 0, 0), box.position.x, box.size.z, Vector3(0, 0, 1), box.size.x]]
	for s in sides:
		var nrm: Vector3 = s[0]
		var along: Vector3 = s[3]
		var into := minf(3.0, float(s[4]) * 0.5 - 0.5)
		if into < 2.2:
			continue
		var found: Array = []
		var walled := false
		var off := -float(s[2]) * 0.5 + 0.6
		while off <= float(s[2]) * 0.5 - 0.6:
			var face: Vector3 = Vector3(c.x, 0, c.z) + along * off + nrm * (float(s[1]) - (c.x if nrm.x != 0 else c.z)) * (nrm.x + nrm.z)
			var o := n.to_global(face + nrm * 2.5)
			var i := n.to_global(face - nrm * into)
			var fo := _floor(Vector3(o.x, _h(o.x, o.z), o.z))
			var fi := _floor(Vector3(i.x, fo, i.z))
			var ok := fo > -INF and fi > -INF and absf(fo - fi) <= STEP
			if ok:
				var steps := int(o.distance_to(i) / 0.3) + 1
				var last := fo
				for j in steps + 1:
					var p := o.lerp(i, float(j) / steps)
					var f := _floor(Vector3(p.x, last, p.z))
					if f == -INF or absf(f - last) > STEP or _met(body, Vector3(p.x, f + 0.25 + 0.8, p.z)) != "":
						ok = false
						break
					last = f
			if ok and found.is_empty():
				o.y = fo
				i.y = fi
				found = [o, i, (i - o).normalized()]
			elif not ok:
				walled = true
			off += 0.5
		if not found.is_empty() and walled:      # (a doorway is a way through a wall: a face with no wall anywhere along it is no door)
			return found
	return []


func _doors() -> void:
	var picked := {"strip": [], "group": []}
	var none: Array = []
	var looked := 0
	var keys: Array = squares.keys()
	keys.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
	for k: Vector2i in keys:
		var at := _centre(k)
		me.global_position = at + Vector3(0, 1, 0)
		me.velocity = Vector3.ZERO
		await _settle(k)
		var grp := "strip" if str(squares[k]).begins_with("oxgate_strip_") else "group"
		for e in _walk_ins(k):
			looked += 1
			var d := _doorway(e[0], e[1])
			if d.is_empty():
				none.append("%s/%s (%s)" % [squares[k], (e[0] as Node).name, (e[0] as Node).scene_file_path.get_file()])
			elif picked[grp].is_empty():
				picked[grp] = [k, str((e[0] as Node).name), d, e[0], e[1]]
	for n in none:
		print("OXPAINTGUEST note: no doorway found into %s" % n)
	print("OXPAINTGUEST doors: %d walk-in buildings looked at, %d with no doorway found" % [looked, none.size()])
	for grp in ["strip", "group"]:
		var p: Array = picked[grp]
		if p.is_empty():
			_say(false, "D a doorway into a walk-in painted building in the %s" % ("strip" if grp == "strip" else "mall, hospital, medical offices or clinic"))
			continue
		var d: Array = p[2]
		var o: Vector3 = d[0]
		var i: Vector3 = d[1]
		var dir: Vector3 = d[2]
		await _put_both(o + Vector3(0, 0, 0) - dir * 8.0 + Vector3(0, 1, 0), o + Vector3(0, 0.2, 0))
		await _wait(1.0)
		var res = await _ask("walk", [o, i, dir], 40.0)
		await _wait(1.5)
		var gp: Node3D = main.players.get_node_or_null(str(guest))
		var host_at: Vector3 = gp.global_position if gp != null else Vector3.INF
		var n: Node3D = p[3]
		var box: AABB = p[4]
		if res == null:
			_say(false, "D %s/%s: the guest answered" % [squares[p[0]], p[1]])
			continue
		var theirs: Vector3 = res["at"]
		var past_g := (theirs - o).dot(dir) - 2.5
		var past_h := (host_at - o).dot(dir) - 2.5
		var local := n.to_local(host_at)
		var inside := box.grow(-0.2).has_point(Vector3(local.x, box.get_center().y, local.z))
		var fl := _floor(host_at)
		_say(res["in"] and past_g >= 2.0, "D %s/%s (%s): the guest walked in by the forward key, %.1f m past the doorway after %.1f s" % [squares[p[0]], p[1], n.scene_file_path.get_file(), past_g, res["t"]])
		_say(host_at.distance_to(theirs) <= 1.0 and past_h >= 1.5 and inside and fl > -INF and absf(host_at.y - fl) < 1.2, "D %s/%s: the host has the guest's body %.2f m from where the guest says, %.1f m inside, in the building's box %s, %.2f m over the floor" % [squares[p[0]], p[1], host_at.distance_to(theirs), past_h, inside, host_at.y - fl])
		await _ask("unbreak", [])


## A straight aisle in square k a car's box goes the length of: [from, to] in the world, or [].
func _aisle(k: Vector2i) -> Array:
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 1.2, 2.4)
	var c := _centre(k)
	var best: Array = []
	var best_len := 0.0
	for along in [Vector3(0, 0, 1), Vector3(1, 0, 0)]:
		var across := Vector3(along.z, 0, along.x)
		for off in range(-25, 26, 1):          # (the lot, not the street or verge at the square's edge)
			var run_from := -INF
			var last := INF
			for s in range(-37, 38, 1):
				var p: Vector3 = c + across * off + along * s
				var y := _h(p.x, p.z)
				var clear := (last == INF or absf(y - last) <= STEP) and _met(box, Vector3(p.x, y + 0.4 + 0.6, p.z)) == ""
				last = y
				if clear:
					if run_from == -INF:
						run_from = s
					if s - run_from > best_len:
						best_len = s - run_from
						best = [c + across * off + along * run_from, c + across * off + along * s]
				else:
					run_from = -INF
	if best_len < 40.0:
		return []
	return best


func _cars() -> void:
	var tries := {"strip": ["oxgate_strip_1e", "oxgate_strip_2e", "oxgate_strip_3e", "oxgate_strip_1w"], "mall": ["oxgate_mall_b1", "oxgate_mall_c1", "oxgate_mall_b3", "oxgate_mall_c3"]}
	for grp in tries:
		var lane: Array = []
		var where := ""
		for nm: String in tries[grp]:
			var k := Vector2i(999, 999)
			for kk in squares:
				if squares[kk] == nm:
					k = kk
			if k.x == 999:
				continue
			me.global_position = _centre(k) + Vector3(0, 1, 0)
			me.velocity = Vector3.ZERO
			await _settle(k)
			await _wait(1.0)
			lane = _aisle(k)
			if not lane.is_empty():
				where = nm
				break
			print("OXPAINTGUEST note: no straight aisle 40 m long in %s" % nm)
		if lane.is_empty():
			_say(false, "C a straight aisle through a lot in the %s" % grp)
			continue
		await _drive(grp, where, lane[0], lane[1])


func _drive(grp: String, where: String, a: Vector3, b: Vector3) -> void:
	var dir := (b - a).normalized()
	var start := a + dir * 3.0
	var side := Vector3(dir.z, 0, -dir.x)
	await _put_both(start - dir * 12.0 + Vector3(0, 1, 0), start - side * 3.5 + Vector3(0, 0.5, 0))
	var before := _made_names()
	await _ask("spawn", [CAR, start + Vector3(0, 0.8, 0), atan2(dir.x, dir.z)])
	await _wait(2.0)
	var car := _new_vehicle(before)
	_say(car != null, "C %s (%s): the guest's request made a sedan at the aisle's end (%.0f, %.0f)" % [grp, where, start.x, start.z])
	if car == null:
		return
	var inn = await _ask("enter", [str(car.name)])
	if inn == null or not inn["in"]:
		_say(false, "C %s: the guest got in (%s)" % [grp, str(inn)])
		car.queue_free()
		return
	_trail = []
	_trail_car = str(car.name)
	var dy := {"lo": INF, "hi": -INF}
	var res = await _ask("drive", [str(car.name), start, b - dir * 4.0], 60.0)
	_trail_car = ""
	if res == null:
		_say(false, "C %s: the guest finished its drive" % grp)
		return
	await _wait(1.5)
	var end_g = await _ask("where", [str(car.name)])
	var mine := car.global_position
	var worst := 0.0
	var worst_y := 0.0
	for e in _trail:
		var d := Vector2(e[0].x - e[1].x, e[0].z - e[1].z).length()
		worst = maxf(worst, d)
		worst_y = maxf(worst_y, absf(e[0].y - e[1].y))
		var g := _h(e[1].x, e[1].z)
		dy["lo"] = minf(dy["lo"], e[1].y - g)
		dy["hi"] = maxf(dy["hi"], e[1].y - g)
	var theirs: Vector3 = end_g["vehicle"] if end_g != null else Vector3.INF
	_say(res["reached"], "C %s (%s): the guest drove the aisle, %.0f m in %.1f s, top speed %.1f m/s" % [grp, where, res["gone"], res["t"], res["top"]])
	_say(_trail.size() >= 8 and worst <= 3.0 and worst_y <= 0.6, "C %s: while it drove, %d places the guest sent: the host's copy %.2f m from the guest's at most, %.2f m in height" % [grp, _trail.size(), worst, worst_y])
	_say(mine.distance_to(theirs) <= 1.5 and dy["lo"] > -0.6 and dy["hi"] < 2.0, "C %s: stopped, the host has the car %.2f m from the guest's; the host's copy %.2f to %.2f m over the ground along the way" % [grp, mine.distance_to(theirs), dy["lo"], dy["hi"]])
	await _ask("exit", [])
	await _wait(1.0)
	car.queue_free()


func _h(x: float, z: float) -> float:
	return float(main.ground(Vector3(x, 0.0, z)).y)


func _met(shape: Shape3D, at: Vector3) -> String:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = FIXED
	q.transform = Transform3D(Basis.IDENTITY, at)
	for hit: Dictionary in main.get_world_3d().direct_space_state.intersect_shape(q, 4):
		if hit["collider"] is CharacterBody3D:
			continue
		return "%s at (%.1f, %.1f)" % [(hit["collider"] as Node).get_path(), at.x, at.z]
	return ""


func _floor(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.2, p + Vector3.DOWN * 1.2, FIXED)
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"].y if hit.has("position") else -INF


func _put_both(host_at: Vector3, guest_at: Vector3) -> void:
	if me.vehicle != null:
		me._use()
		await _wait(0.5)
	me.global_position = host_at
	me.velocity = Vector3.ZERO
	await _ask("exit", [])
	var gp: Node = main.players.get_node_or_null(str(guest))
	gp.teleport.rpc_id(guest, guest_at)
	city.refresh()
	await _wait(1.0)
	await _ask("ground", [guest_at], 60.0)
	gp.teleport.rpc_id(guest, guest_at)
	var waited := 0.0
	while not city.ground_ready(host_at) and waited < 30.0:
		me.global_position = host_at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	await _wait(1.0)


func _made_names() -> Array:
	var out := []
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v):
			out.append(str(v.name))
	return out


func _new_vehicle(before: Array) -> Node3D:
	for v in main.spawned_by.get(guest, []):
		if is_instance_valid(v) and not v.is_queued_for_deletion() and not before.has(str(v.name)):
			return v
	return null


## Asks the guest to do `what`; the answer, or null when it does not come in `secs`.
func _ask(what: String, args: Array, secs := 20.0):
	_rep = null
	_cmd.rpc_id(guest, what, args)
	var t := 0.0
	while _rep == null and t < secs:
		await _wait(0.25)
		t += 0.25
	return _rep


## The guest's car, where its screen has it just now; the host notes its own copy's place beside it.
@rpc("any_peer", "unreliable_ordered")
func _seen(vname: String, at: Vector3) -> void:
	if not multiplayer.is_server() or vname != _trail_car:
		return
	var v := _find(vname)
	if v != null:
		_trail.append([at, v.global_position])


# ---- the guest's half --------------------------------------------------------------------------------------------------

func _lift() -> float:
	return 3.0 if (not multiplayer.is_server() and "lift" in breaks) else 0.0


func _find(vname: String) -> Node3D:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if str(v.name) == vname and is_instance_valid(v):
			return v
	return null


var _panes: Array = []


func _steer(car: Node3D, from: Vector3, to: Vector3) -> Dictionary:
	var t := 0.0
	var top := 0.0
	var send := 0.0
	var reached := false
	var still := 0.0
	var last := car.global_position
	while t < 45.0:
		var pos := Vector2(car.global_position.x, car.global_position.z)
		var goal := Vector2(to.x, to.z)
		var line := (goal - Vector2(from.x, from.z)).normalized()
		if (pos - goal).dot(line) >= 0.0:
			reached = true
			break
		var ahead := pos + line * 8.0
		var on_line := Vector2(from.x, from.z) + line * (ahead - Vector2(from.x, from.z)).dot(line)
		var fwd := Vector2(car.global_basis.z.x, car.global_basis.z.z).normalized()
		var sidev := Vector2(car.global_basis.x.x, car.global_basis.x.z).normalized()
		var want := (on_line - pos).normalized()
		var err := atan2(want.dot(sidev), want.dot(fwd))
		var speed: float = car.linear_velocity.length()
		top = maxf(top, speed)
		var left := (goal - pos).dot(line)
		me.auto_drive = Vector3((0.5 if speed < 8.0 else 0.0) if left > 12.0 else (0.2 if speed < 3.0 else 0.0), clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		send += 1.0 / 60.0
		if send >= 0.25:
			send = 0.0
			_seen.rpc_id(1, str(car.name), car.global_position + Vector3(0, _lift(), 0))
			if car.global_position.distance_to(last) < 0.05:
				still += 0.25
				if still > 6.0:
					break
			else:
				still = 0.0
			last = car.global_position
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _wait(2.0)
	me.auto_drive = Vector3.ZERO
	return {"reached": reached, "t": t, "top": top, "gone": car.global_position.distance_to(from)}


func _do(what: String, a: Array) -> Dictionary:
	if main.city != city:
		_load()
	match what:
		"read":
			var k: Vector2i = a[0]
			var after := await _settle(k)
			return {"r": _read(k), "after": after, "night": _night(), "hour": float(Rules.get_value("base:time_of_day", 13.0))}
		"spawn":
			main.request_spawn.rpc(str(a[0]), Transform3D(Basis(Vector3.UP, float(a[2])), a[1]))
			return {"ok": true}
		"ground":
			var at: Vector3 = a[0]
			city.refresh()
			var waited := 0.0
			while not city.ground_ready(at) and waited < 50.0:
				await get_tree().physics_frame
				waited += 1.0 / 60.0
			return {"ready": city.ground_ready(at), "after": waited}
		"enter":
			var v := _find(str(a[0]))
			var waited := 0.0
			while v == null and waited < 8.0:
				await _wait(0.25)
				waited += 0.25
				v = _find(str(a[0]))
			if v == null:
				return {"in": false, "why": "no such vehicle here"}
			for side in [-1.8, 1.8, -2.4, 2.4]:
				me.velocity = Vector3.ZERO
				me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
				await _wait(0.5)
				me._use()
				await _wait(1.0)
				if me.vehicle == v:
					return {"in": true}
			return {"in": false, "why": "stayed outside"}
		"exit":
			if me.vehicle != null:
				me._use()
				await _wait(0.8)
			return {"in": me.vehicle != null}
		"where":
			var v2 := _find(str(a[0]))
			return {"vehicle": (v2.global_position + Vector3(0, _lift(), 0)) if v2 != null else Vector3.INF}
		"drive":
			var car := _find(str(a[0]))
			if car == null or me.vehicle != car:
				return {"reached": false, "t": 0.0, "top": 0.0, "gone": 0.0}
			return await _steer(car, a[1], a[2])
		"walk":
			var o: Vector3 = a[0]
			var i: Vector3 = a[1]
			var dir: Vector3 = a[2]
			if "door" in breaks:     # (the made fault: a pane across the doorway, on this machine only)
				var pane := StaticBody3D.new()
				pane.collision_layer = FIXED
				var cs := CollisionShape3D.new()
				cs.shape = BoxShape3D.new()
				cs.shape.size = Vector3(1.6, 2.6, 1.6)
				pane.add_child(cs)
				main.add_child(pane)
				pane.global_position = o + dir * 2.5 + Vector3(0, 1.3, 0)
				_panes.append(pane)
			me.velocity = Vector3.ZERO
			me.global_position = o + Vector3(0, 0.1, 0)
			me.rotation.y = atan2(-dir.x, -dir.z)
			await _wait(0.6)
			Input.action_press("move_fwd")
			var t := 0.0
			var got := false
			while t < 15.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
				me.rotation.y = atan2(-dir.x, -dir.z)
				if (me.global_position - o).dot(dir) >= 2.5 + 2.2:
					got = true
					break
			Input.action_release("move_fwd")
			await _wait(1.0)
			return {"in": got, "t": t, "at": me.global_position}
		"unbreak":
			for p in _panes:
				if is_instance_valid(p):
					p.queue_free()
			_panes = []
			return {"ok": true}
	return {}


@rpc("authority", "reliable")
func _cmd(what: String, args: Array) -> void:
	var r: Dictionary = await _do(what, args)
	_ans.rpc_id(1, r)


@rpc("any_peer", "reliable")
func _ans(r: Dictionary) -> void:
	if r.has("finished") and not multiplayer.is_server():
		print("OXPAINTGUEST guest: done")
		get_tree().quit(0)
		return
	_rep = r


func _guest_half() -> void:
	print("OXPAINTGUEST guest: in%s" % ("" if breaks.is_empty() else " (made faults: %s)" % ", ".join(breaks)))
	var t := 0.0
	while t < 1500.0:
		var peer := multiplayer.multiplayer_peer
		if t > 30.0 and (peer == null or peer is OfflineMultiplayerPeer or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED):
			break
		await _wait(0.5)
		t += 0.5
	print("OXPAINTGUEST guest: the host went (%.0f s)" % t)
	get_tree().quit(0)


func _say(ok: bool, what: String) -> void:
	print("OXPAINTGUEST %s %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
