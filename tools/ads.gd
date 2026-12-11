extends Node
## Check: ad spaces (item 330; core/ads.gd, mods/base/ads/).
##     host:  -- --host --map=base:region --ads --mod-root=res://tools/ads_testmods --port=N
##     guest: -- --join=127.0.0.1 --map=base:region --ads=guest --mod-root=res://tools/ads_testmods --port=N
## The test mod (tools/ads_testmods/ads_test/) adds one poster and takes base:bank_wide away.
##   A0 frames      the region map has roadside frames, and the Discord's posters are among the choices
##   A1 picture     every frame shows a poster whose picture loads, at eight steps of the clock; three
##                  frames built show that picture on their board
##   A2 same        a guest works out the same poster for every frame as the host (a digest of all)
##   A3 mod         the test mod's poster is a choice and some frame shows it; the poster it took away
##                  is shown by none; the Discord is shown by some
##   A4 clear       no frame's foot or corner is on paving or rail, within 2 m of a road's edge, in a
##                  listed block (where doors are), by a home, or in water
##   A5 change      over eight steps of the clock most frames (over 60%) show another poster than at the
##                  step before; and frames next to each other change at different times (over 60% of
##                  neighbours a tenth of change_hours or more apart) (item 340)
##   A6 turned      every frame's picture is level within a degree, and seen from 200 m and 50 m back
##                  along its side's carriageway shows 80% or more of its area (item 385)
## Ends ADS: PASS or ADS: FAIL (the guest: ADS guest: PASS). --ads-break=road stands frames anywhere
## (A4 must FAIL); --ads-break=same puts a guest's clock a step ahead (A2 must FAIL); --ads-break=still
## picks with the old hash and no phase, so posters never change (A5 must FAIL); --ads-break=turn
## turns boards the old way, 18 degrees off square to the road (A6 must FAIL); --ads-break=lean tilts
## them with the ground (A6 must FAIL). --ads-break=shelter swaps the panel dimensions (A8 must FAIL).

var main: Node
var fails := 0
var verdicts := 0
var _guest_said: Array = []


func _verdict(ok: bool, what: String) -> void:
	verdicts += 1
	if not ok:
		fails += 1
	print("ADS ", "ok" if ok else "FAIL", ": ", what)


func _digest() -> String:
	var lines := PackedStringArray()
	for f in main.ads.frames:
		lines.append("%s=%s" % [f["id"], main.ads.poster_for(f)])
	return "\n".join(lines).md5_text()


func run(m: Node, mode: String = "") -> void:
	main = m
	name = "AdsTest"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	if mode == "guest":
		while not Net.shared.has("ads_test_digest"):
			await _wait(0.5)
		var mine := _digest()
		var theirs := str(Net.shared["ads_test_digest"])
		var ok: bool = mine == theirs and main.ads.frames.size() > 0
		var what := "A2 the guest's %d frames show what the host's do (digest %s, the host's %s)" % [main.ads.frames.size(), mine.left(8), theirs.left(8)]
		print("ADS guest ", "ok" if ok else "FAIL", ": ", what)
		rpc_id(1, "guest_said", ok, what)
		print("ADS guest: ", "PASS" if ok else "FAIL")
		await _wait(1.5)
		get_tree().quit()
		return
	var ads = main.ads
	# The roadside checks measure carriageway sight lines and post clearance.
	var frames: Array = ads.frames.filter(func(f): return f.kind != "shelter")
	# A0
	var wide: Array = ads.choices("roadside")
	var ids := wide.map(func(c): return str(c[0]))
	_verdict(frames.size() >= 10, "A0 %d roadside frames stand on the map (%d places refused)" % [frames.size(), ads.refused.size()])
	_verdict(ids.has("base:discord_wide") and ids.has("base:discord_road"), "A0 the Discord's posters are among the %d choices" % ids.size())
	# A7 (item 448): the posters' PNGs are read off the main thread from the mod's load
	var waited7 := 0.0
	while not ads.cached() and waited7 < 20.0:
		await get_tree().process_frame
		waited7 += get_process_delta_time()
	_verdict(ads.cached(), "A7 every poster's picture is cached %.1f s after the start" % waited7)
	var sync_before: int = ads.sync_reads
	var panels := 0
	var fitted := 0
	for i in ads.frames.size():
		var f: Dictionary = ads.frames[i]
		if f.kind != "shelter":
			continue
		panels += 1
		var panel: Node3D = ads.build(i)
		var face: MeshInstance3D = panel.get_node("Poster")
		var picture: String = ads.poster_for(f)
		var tex: Texture2D = face.material_override.albedo_texture
		if face.mesh.size.is_equal_approx(Vector2(0.8, 1.2)) and panel.get_child_count() == 2 \
				and face.global_position.distance_to(Vector3(177.8484, 9.32, -957.65)) < 0.05 \
				and face.global_basis.z.dot(Vector3.LEFT) > 0.99 and tex != null \
				and tex == ads.texture_of(picture) and ads.posters[picture]["fits"] == "tall":
			fitted += 1
	_verdict(panels == 1 and fitted == 1, "A8 one tall poster on the shelter end (%d of %d fit)" % [fitted, panels])
	# A1
	var missing := 0
	var seen := {}
	for s in 8:
		for f in frames:
			var id: String = ads.poster_for(f, ads.slot("roadside") + s)
			if id == "" or ads.texture_of(id) == null:
				missing += 1
			seen[id] = int(seen.get(id, 0)) + 1
	_verdict(missing == 0 and frames.size() > 0, "A1 every frame shows a picture at eight steps of the clock (%d without)" % missing)
	var shown := 0
	for i in mini(3, frames.size()):
		var root: Node3D = ads.build(i)
		var mat: StandardMaterial3D = (root.get_node("Poster") as MeshInstance3D).material_override
		if mat.albedo_texture != null and mat.albedo_texture == ads.texture_of(ads.poster_for(frames[i])):
			shown += 1
	_verdict(shown == mini(3, frames.size()), "A1 %d of %d frames built show their poster's picture on the board" % [shown, mini(3, frames.size())])
	_verdict(ads.sync_reads == sync_before, "A7 no picture read on the main thread once cached (%d read while every frame was shown at eight steps)" % (ads.sync_reads - sync_before))
	_verdict(ads.process_reads == 0, "A7 no picture read in a _process pass (%d were)" % ads.process_reads)
	_verdict(ads.most_builds <= ads.BUILDS_PER_PASS, "A7 at most %d frames built in one pass (%d were)" % [ads.BUILDS_PER_PASS, ads.most_builds])
	# A3
	_verdict(ids.has("ads_test:test_poster"), "A3 the test mod's poster is a choice")
	_verdict(int(seen.get("ads_test:test_poster", 0)) > 0, "A3 the test mod's poster is shown (%d frame-steps)" % int(seen.get("ads_test:test_poster", 0)))
	_verdict(not ids.has("base:bank_wide") and int(seen.get("base:bank_wide", 0)) == 0, "A3 the poster the mod took away (base:bank_wide) is shown by none")
	var discord := int(seen.get("base:discord_wide", 0)) + int(seen.get("base:discord_road", 0))
	_verdict(discord > 0, "A3 the Discord is shown (%d frame-steps of %d)" % [discord, frames.size() * 8])
	# A5
	var changed := 0
	var pairs := 0
	var base_step: int = ads.slot("roadside")
	for f in frames:
		var before: String = ads.poster_for(f, base_step)
		for s in range(1, 9):
			var now: String = ads.poster_for(f, base_step + s)
			pairs += 1
			if now != before:
				changed += 1
			before = now
	var share := float(changed) / maxf(1.0, float(pairs))
	_verdict(share > 0.6, "A5 %d of %d frame-steps show another poster than the step before (%.0f%%, over 60%% wanted)" % [changed, pairs, share * 100.0])
	var every := maxf(0.25, float(ads.kinds.get("roadside", {}).get("change_hours", 6.0)))
	var apart := 0
	for i in range(1, frames.size()):
		var d := absf(float(ads.phase(frames[i])) - float(ads.phase(frames[i - 1])))
		if minf(d, every - d) >= every * 0.1:
			apart += 1
	var nshare := float(apart) / maxf(1.0, float(frames.size() - 1))
	_verdict(nshare > 0.6, "A5 %d of %d neighbouring frames change at times %.1f h or more apart (%.0f%%)" % [apart, frames.size() - 1, every * 0.1, nshare * 100.0])
	# A4
	var homes: Array = []
	for h in main.city.map.get("homes", []):
		homes.append(Vector2(float(h["at"][0]), float(h["at"][1])))
	var bad := 0
	for f in frames:
		var why: String = ads.clear_of(main.city, f["corners"] + f["feet"], 2.0, 20.0, homes)
		if why != "":
			bad += 1
			if bad <= 5:
				print("ADS  %s: %s" % [f["id"], why])
	_verdict(bad == 0, "A4 no frame stands in a road, a block's doors, by a home or in water (%d do)" % bad)
	_level_and_seen(ads, frames)
	# A2
	Net.share("ads_test_digest", _digest())
	var waited := 0.0
	while _guest_said.is_empty() and waited < 120.0:
		await get_tree().physics_frame
		waited += get_physics_process_delta_time()
	_verdict(not _guest_said.is_empty(), "A2 a guest joined and looked (%.0f s waited)" % waited)
	for said: Array in _guest_said:
		_verdict(bool(said[0]), "A2 guest: " + str(said[1]))
	print("ADS: %s (%d verdicts, %d failed)" % ["PASS" if fails == 0 else "FAIL", verdicts, fails])
	main.quit_quietly()


## A6 (item 385): every frame built stands level (its picture's edges within a degree of the
## horizontal and the vertical), and seen by a driver 200 m and 50 m back along its side's
## carriageway (worked out here, not by the placer) its picture shows at least 80% of its area
## (the cosine between the face's normal and the way to the driver's eye).
func _level_and_seen(ads, frames: Array) -> void:
	var city = main.city
	var leaning := 0
	var worst_lean := 0.0
	for i in frames.size():
		var root: Node3D = ads.build(i)
		var b: Basis = (root.get_node("Poster") as Node3D).global_transform.basis.orthonormalized()
		var lean := maxf(rad_to_deg(asin(clampf(absf(b.x.y), 0.0, 1.0))), rad_to_deg(b.y.angle_to(Vector3.UP)))
		worst_lean = maxf(worst_lean, lean)
		if lean > 1.0:
			leaning += 1
			if leaning <= 3:
				print("ADS  %s leans %.1f degrees" % [frames[i]["id"], lean])
	_verdict(leaning == 0 and frames.size() > 0, "A6 every frame's picture is level within a degree (%d lean; the most %.2f degrees)" % [leaning, worst_lean])
	for back in [200.0, 50.0]:
		var poor := 0
		var worst := 1.0
		var looked := 0
		for f in frames:
			var w: Dictionary = city.ways.list[int(f["way"])]
			var run: Array = []
			for key in w["keys"]:
				run.append(city.ways.flat(key))
			# The run's length up to each place, and the nearest place on it to the frame.
			var acc: Array = [0.0]
			for j in range(1, run.size()):
				acc.append(float(acc[-1]) + (run[j] as Vector2).distance_to(run[j - 1]))
			var foot := Vector2(f["at"].x, f["at"].z)
			var best := INF
			var s_at := 0.0
			var side := Vector2.ZERO
			for j in run.size() - 1:
				var q: Vector2 = Geometry2D.get_closest_point_to_segment(foot, run[j], run[j + 1])
				if q.distance_to(foot) < best:
					best = q.distance_to(foot)
					s_at = float(acc[j]) + q.distance_to(run[j])
					side = (foot - q).normalized()
			var total: float = float(acc[-1])
			var s: float = s_at - float(f["traffic"]) * float(back)
			if bool(w.get("closed", false)):
				s = fposmod(s, total)
			elif s < 0.0 or s > total:
				continue                 # (the road does not go that far back)
			var p := Vector2.ZERO
			var dir := Vector2.ZERO
			for j in run.size() - 1:
				if s <= float(acc[j + 1]) or j == run.size() - 2:
					var seg := maxf(0.001, float(acc[j + 1]) - float(acc[j]))
					p = (run[j] as Vector2).lerp(run[j + 1], clampf((s - float(acc[j])) / seg, 0.0, 1.0))
					dir = ((run[j + 1] as Vector2) - (run[j] as Vector2)).normalized()
					break
			var n := Vector2(-dir.y, dir.x)
			if n.dot(side) < 0.0:
				n = -n
			var eye2 := p + n * float(w["width"]) * 0.25
			var eye := Vector3(eye2.x, city.height(eye2.x, eye2.y) + 1.2, eye2.y)
			var face: Vector3 = f["at"] + Vector3(0.0, float(f["height"]) + f["size"].y * 0.5, 0.0)
			var seen: float = (f["facing"] as Vector3).normalized().dot((eye - face).normalized())
			looked += 1
			worst = minf(worst, seen)
			if str(f["id"]).ends_with(":1"):         # (one a way, for pictures: tools/mapshots.gd's ads_ views)
				print("ADS  view %s from %.0f m: eye (%.0f, %.1f, %.0f), face (%.0f, %.1f, %.0f), %.0f%%" % [f["id"], back, eye.x, eye.y, eye.z, face.x, face.y, face.z, seen * 100.0])
			if seen < 0.8:
				poor += 1
				if poor <= 3:
					print("ADS  %s shows %.0f%% of its picture from %.0f m back" % [f["id"], seen * 100.0, back])
		_verdict(poor == 0 and looked > 0, "A6 from %.0f m back along its road every frame shows 80%% or more of its picture (%d of %d do not; the least %.0f%%)" % [back, poor, looked, worst * 100.0])


@rpc("any_peer", "call_remote", "reliable")
func guest_said(ok: bool, what: String) -> void:
	_guest_said.append([ok, what])


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
