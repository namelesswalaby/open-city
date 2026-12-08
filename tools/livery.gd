extends Node
## Test: a company's livery on a vehicle (item 278; asked by the PC, Windows 163: "a livery or decal
## field on vehicles, so that a driven base:van can wear the mark").
##     host:  -- --host --livery --port=N                    (needs no window)
##     guest: -- --join=127.0.0.1 --livery=guest --port=N    (within 60 s of the host)
## What it holds to is read from the text of mods/base/vehicles/van.json and brands/megacorp.json,
## never asked of the code under test:
##   L1 data     the van's file has a livery: a brand that brands/ has, a traffic share between 0 and 1,
##               a mark model that is a file, at least one place for it
##   L2 worn     a van spawned with "livery": "megacorp" wears it: one mark per place, each where its
##               place says, facing its way, standing on the body (a side mark just outside the
##               chassis's side, within its length and height), its disc, ring and letter in the
##               brand's colours, the body in the livery's paint (not the colour the spawn gave)
##   L3 plain    a van spawned without it wears none and keeps the colour it was given
##   L4 brand    with the brand's disc recoloured (as a mod's brand file would), a new van's disc is
##               that colour: the colours are the brand's, not the model's own
##   L5 share    traffic's roll (ambient.gd livery_roll) over 4000 rolls dresses the van's share of
##               them within 0.03, a kind with no livery never
##   L6 guest    a guest that joins after the spawns sees the same: one van in the livery with as many
##               marks in the brand's colours and the paint, one plain in its own colour
## Ends LIVERY: PASS or LIVERY: FAIL. --livery-break=draw (on the host) leaves a livery asked for
## undrawn (Vehicle.livery_off): L2 must FAIL.

const Vehicle := preload("res://core/vehicle.gd")
const Look := preload("res://core/look.gd")
const Brands := preload("res://core/brands.gd")
const Ambient := preload("res://mods/base/scripts/ambient.gd")

var main: Node
var fails := 0
var verdicts := 0
var _guest_said: Array = []
var liv: Dictionary = {}
var brand_colors: Dictionary = {}


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("LIVERY ", "ok" if ok else "FAIL", ": ", what)


func _text(rel: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join(rel)))


func _near(a: Color, b: Color) -> bool:
	return absf(a.r - b.r) < 0.02 and absf(a.g - b.g) < 0.02 and absf(a.b - b.b) < 0.02


## The colour each mark role has in a mark, role -> Color.
func _roles_of(mark: Node) -> Dictionary:
	var out := {}
	for mi: MeshInstance3D in mark.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var src: Material = mi.mesh.surface_get_material(i)
			var m := mi.get_surface_override_material(i)
			if src and m is ShaderMaterial and str(src.resource_name).begins_with("mark_"):
				out[str(src.resource_name)] = Look.color_of(m)
	return out


func _paint_of(v: Node) -> Color:
	var fig: Node = v.get("figure")
	if fig and fig.roles.has("paint"):
		return Look.color_of(fig.roles["paint"])
	return Color.BLACK


## What a van shows: {livery, marks, colours right (every mark), paint right}.
func _seen(v: Node, colors: Dictionary) -> Dictionary:
	var marks: Array = v.get("livery_marks")
	var right := marks.size() > 0
	for mark: Node3D in marks:
		var roles := _roles_of(mark)
		for key in colors:
			if not roles.has("mark_" + key) or not _near(roles["mark_" + key], colors[key]):
				right = false
	return {"livery": str(v.get("livery")), "marks": marks.size(), "colors": right, "paint": _paint_of(v)}


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "LiveryTest"          # (the same path on both copies, for the guest's report)
	if OS.get_cmdline_user_args().has("--livery-break=draw"):
		Vehicle.livery_off = true
	liv = (_text("vehicles/van.json") as Dictionary).get("livery", {})
	var brand_text: Dictionary = _text("brands/megacorp.json")
	for key in brand_text.get("colors", {}):
		brand_colors[str(key)] = Color.from_string(str(brand_text["colors"][key]), Color.BLACK)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	if mode == "guest":
		await _guest_half()
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	await _wait(1.0)

	# L1: the data.
	var at: Array = liv.get("at", [])
	var share := float(liv.get("traffic_share", -1.0))
	var model_file := Mods.dir_of("base").path_join(str(liv.get("model", "")))
	_verdict(str(liv.get("brand", "")) == "megacorp" and brand_text.get("name") == "Megacorp" and not brand_colors.is_empty(),
		"L1 the van's livery is a brand brands/ has (%s, its colours %s)" % [liv.get("brand"), brand_text.get("colors")])
	_verdict(share > 0.0 and share < 1.0 and FileAccess.file_exists(model_file) and at.size() > 0,
		"L1 its traffic share %.2f is between 0 and 1, its mark %s is a file, %d places for it" % [share, liv.get("model"), at.size()])

	# L2, L3: one van worn, one plain.
	var me: Node3D = main.local_player()
	var base := me.global_position + Vector3(0, 40, 0)        # (up out of the way; they are looked at, not driven)
	var worn: Node = main.spawn_entity({"id": "base:van", "xform": Transform3D(Basis(), base + Vector3(6, 0, 0)), "livery": "megacorp", "color": "#ff0000"})
	var plain: Node = main.spawn_entity({"id": "base:van", "xform": Transform3D(Basis(), base + Vector3(-6, 0, 0)), "color": "#ff0000"})
	for v in [worn, plain]:
		if v:
			v.freeze = true
	if worn == null or plain == null:
		_verdict(false, "L2 two vans could be spawned")
	else:
		var s := _seen(worn, brand_colors)
		var paint := Color.from_string(str(liv.get("paint", "")), Color.BLACK)
		_verdict(s["livery"] == "megacorp" and s["marks"] == at.size(), "L2 the van spawned in the livery wears it: %d marks for %d places (livery '%s')" % [s["marks"], at.size(), s["livery"]])
		_verdict(s["colors"], "L2 every mark's disc, ring and letter are the brand's colours")
		_verdict(_near(s["paint"], paint), "L2 its body is the livery's paint %s (it shows %s; the spawn gave #ff0000)" % [liv.get("paint"), s["paint"].to_html(false)])
		_placed(worn, at)
		var p := _seen(plain, brand_colors)
		_verdict(p["livery"] == "" and p["marks"] == 0 and _near(p["paint"], Color("#ff0000")), "L3 the van spawned without it wears none (%d marks) and keeps its own colour (%s)" % [p["marks"], p["paint"].to_html(false)])

	# L4: the brand recoloured, as a mod's file would.
	var magenta := Color("#ff00ff")
	Brands.all()["megacorp"]["colors"]["disc"] = "#ff00ff"
	var dyed: Node = main.spawn_entity({"id": "base:van", "xform": Transform3D(Basis(), base + Vector3(0, 0, 12)), "livery": "megacorp"})
	Brands.forget()
	if dyed:
		dyed.freeze = true
		var discs := 0
		for mark: Node3D in dyed.get("livery_marks"):
			if _near(_roles_of(mark).get("mark_disc", Color.BLACK), magenta):
				discs += 1
		_verdict(discs == at.size(), "L4 with the brand's disc made #ff00ff, a new van's marks have that disc (%d of %d)" % [discs, at.size()])
		dyed.queue_free()
	else:
		_verdict(false, "L4 a third van could be spawned")

	# L5: traffic's share.
	var dressed := 0
	for i in 4000:
		if Ambient.livery_roll(Mods.defs["base:van"], randf()) == "megacorp":
			dressed += 1
	var never := 0
	for i in 1000:
		if Ambient.livery_roll(Mods.defs["base:sedan"], randf()) != "":
			never += 1
	_verdict(absf(dressed / 4000.0 - share) < 0.03 and never == 0, "L5 traffic's roll dresses %.3f of vans (the file says %.2f), %d of 1000 saloons" % [dressed / 4000.0, share, never])

	# L6: the guest.
	var waited := 0.0
	while _guest_said.is_empty() and waited < 120.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
	_verdict(not _guest_said.is_empty(), "L6 a guest joined and looked (%.0f s waited)" % waited)
	for said: Array in _guest_said:
		_verdict(bool(said[0]), "L6 guest: " + str(said[1]))
	print("LIVERY: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## Each mark where its place says, facing its way, standing on the body: a ray from outside, along
## the way it faces, meets the chassis's own surface just behind its middle and behind each of its
## four corners (no corner hanging off an edge, none sunk in the body).
func _placed(v: Node3D, at: Array) -> void:
	var fig: Node3D = v.get("figure")
	var shells: Array = []          # [TriangleMesh, the mesh's transform in the van's space]
	if fig and fig.parts.has("chassis"):
		var part: Node3D = fig.parts["chassis"]
		for mi: MeshInstance3D in part.find_children("*", "MeshInstance3D", true, false) + ([part] if part is MeshInstance3D else []):
			shells.append([mi.mesh.generate_triangle_mesh(), v.global_transform.affine_inverse() * mi.global_transform])
	var faces := {"left": Vector3.RIGHT, "right": Vector3.LEFT, "front": Vector3.BACK, "back": Vector3.FORWARD, "up": Vector3.UP}
	var marks: Array = v.get("livery_marks")
	for i in mini(marks.size(), at.size()):
		var spot: Dictionary = at[i]
		var mark: Node3D = marks[i]
		var p: Array = spot["pos"]
		var want := Vector3(float(p[0]), float(p[1]), float(p[2]))
		var n: Vector3 = faces[str(spot.get("face", "left"))]
		var size := float(spot.get("size", 1.0))
		var facing: Vector3 = mark.transform.basis.z.normalized()
		var where_ok := mark.position.distance_to(want) < 0.01 and facing.dot(n) > 0.99
		var across: Vector3 = mark.transform.basis.x.normalized() * size * 0.45
		var upward: Vector3 = mark.transform.basis.y.normalized() * size * 0.45
		var gaps: Array = []
		for corner in [Vector3.ZERO, across + upward, across - upward, -across + upward, -across - upward]:
			var aim: Vector3 = want + corner
			var best := INF
			for shell: Array in shells:
				var xf: Transform3D = shell[1]
				var hit: Dictionary = (shell[0] as TriangleMesh).intersect_ray(xf.affine_inverse() * (aim + n * 3.0), (xf.basis.inverse() * -n).normalized())
				if not hit.is_empty():
					best = minf(best, (aim - xf * Vector3(hit["position"])).dot(n))
			gaps.append(snappedf(best, 0.001))
		var on := true
		for g in gaps:
			if g == INF or g < -0.005 or g > 0.1:
				on = false
		_verdict(where_ok and on, "L2 mark %d (%s, %.2f m) is at %s facing its way, standing on the body: its middle and corners are %s m off the chassis" % [i, spot.get("face"), size, want, gaps])


@rpc("any_peer", "reliable")
func guest_said(ok: bool, what: String) -> void:
	_guest_said.append([ok, what])


func _guest_half() -> void:
	var said: Array = []
	var paint := Color.from_string(str(liv.get("paint", "")), Color.BLACK)
	var worn: Node = null
	var plain: Node = null
	var t := 0.0
	while t < 30.0 and (worn == null or plain == null):
		for v: Node in get_tree().get_nodes_in_group("vehicles"):
			if v.get("def_id") == "base:van":
				if str(v.get("livery")) != "":
					worn = v
				elif _near(_paint_of(v), Color("#ff0000")):
					plain = v
		await _wait(0.5)
		t += 0.5
	if worn == null:
		said.append([false, "sees the van in the livery"])
	else:
		var s := _seen(worn, brand_colors)
		said.append([s["livery"] == "megacorp" and s["marks"] == Array(liv.get("at", [])).size() and s["colors"] and _near(s["paint"], paint),
			"the van in the livery: '%s', %d marks, in the brand's colours %s, paint %s" % [s["livery"], s["marks"], s["colors"], s["paint"].to_html(false)]])
	if plain == null:
		said.append([false, "sees the plain van"])
	else:
		var p := _seen(plain, brand_colors)
		said.append([p["marks"] == 0 and _near(p["paint"], Color("#ff0000")), "the plain van: %d marks, paint %s" % [p["marks"], p["paint"].to_html(false)]])
	var bad := 0
	for s: Array in said:
		print("LIVERY guest ", "ok" if s[0] else "FAIL", ": ", s[1])
		rpc_id(1, "guest_said", s[0], s[1])
		if not s[0]:
			bad += 1
	print("LIVERY guest: ", "PASS" if bad == 0 else "FAIL (%d)" % bad)
	await _wait(1.5)
	get_tree().quit()


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
