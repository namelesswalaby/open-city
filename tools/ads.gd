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
## Ends ADS: PASS or ADS: FAIL (the guest: ADS guest: PASS). --ads-break=road stands frames anywhere
## (A4 must FAIL); --ads-break=same puts a guest's clock a step ahead (A2 must FAIL); --ads-break=still
## picks with the old hash and no phase, so posters never change (A5 must FAIL).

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
	var frames: Array = ads.frames
	# A0
	var wide: Array = ads.choices("roadside")
	var ids := wide.map(func(c): return str(c[0]))
	_verdict(frames.size() >= 10, "A0 %d roadside frames stand on the map (%d places refused)" % [frames.size(), ads.refused.size()])
	_verdict(ids.has("base:discord_wide") and ids.has("base:discord_road"), "A0 the Discord's posters are among the %d choices" % ids.size())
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


@rpc("any_peer", "call_remote", "reliable")
func guest_said(ok: bool, what: String) -> void:
	_guest_said.append([ok, what])


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
