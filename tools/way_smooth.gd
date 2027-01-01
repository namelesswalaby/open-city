extends Node
## Check: no road on the land goes up and down over and over, as the road to Walaby's did (walaby, 2027-01-01: "on a
## really bumpy road"; 2 m up and down every 29 m).
##     godot --headless --path . tools/way_smooth.tscn -- --solo --map=base:region --no-capture
## Along the middle of every way, where it lies on the land, the road's height is read every metre (city.road_height,
## what the cars' paths are laid by). A wave is one turn from up to down or down to up, with RISE metres on both sides
## of it. A way fails with more than WAVES of them in any one kilometre of it (or that rate, on a shorter one) and at
## least three in all: hills are longer than that. Every turn is printed with its place, ramps' too.
## --smooth-break leaves the country's roll in the heights roads are given, as it was, and must FAIL.
## --smooth-way=NAME prints one way's heights. Ends WAY_SMOOTH: PASS or FAIL.

const RISE := 0.5
const WAVES := 6.0
const LEAST := 3

var main: Node


func _ready() -> void:
	call_deferred("run")


func run() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var ways: RefCounted = city.ways
	var bad := 0
	var looked := 0
	var waves_all := 0
	var ways_looked := 0
	var show := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--smooth-way="):
			show = a.get_slice("=", 1)
	for w: Dictionary in ways.list:
		if w["kind"] in ["dirt_track", "levee_trail"]:      # (a track goes with the ground)
			continue
		var keys: Array = (w["keys"] as Array).duplicate()
		if w["closed"]:
			keys.append(keys[0])
		var hs := PackedFloat32Array()
		var at := PackedVector2Array()
		var waves: Array = []
		for n in keys.size() - 1:
			if ways.is_deck(keys[n], keys[n + 1]):
				waves.append_array(_waves(hs, at))       # (each stretch of land by itself)
				looked += hs.size()
				hs.clear()
				at.clear()
				continue
			var a: Vector3 = city.corner_pos(keys[n])
			var b: Vector3 = city.corner_pos(keys[n + 1])
			var long := Vector2(a.x - b.x, a.z - b.z).length()
			for i in maxi(int(long), 1):
				var p := a.lerp(b, i / long)
				hs.append(city.road_height(keys[n], keys[n + 1], p.x, p.z))
				at.append(Vector2(p.x, p.z))
			if w["name"] == show:
				print("WAY_SMOOTH %s at %s: %.2f" % [show, a.round(), a.y])
		looked += hs.size()
		waves.append_array(_waves(hs, at))
		var length := 0
		for n in keys.size() - 1:
			if not ways.is_deck(keys[n], keys[n + 1]):
				length += int(city.corner_pos(keys[n]).distance_to(city.corner_pos(keys[n + 1])))
		if length == 0:
			continue
		ways_looked += 1
		var worst := 0
		for n in waves.size():
			var near := 0
			while n + near < waves.size() and waves[n + near].distance_to(waves[n]) <= 1000.0:
				near += 1
			worst = maxi(worst, near)
		if not waves.is_empty():
			print("WAY_SMOOTH TURNS %s: %d, most in a kilometre %d: %s" % [w["name"], waves.size(), worst, " ".join(waves.map(func(p): return "(%.0f,%.0f)" % [p.x, p.y]))])
		waves_all += waves.size()
		if waves.size() >= LEAST and (worst > WAVES or waves.size() * 1000.0 / length > WAVES):
			bad += 1
			print("WAY_SMOOTH FAIL: %s (%s) turns up or down %d times in %d m, %d of them in one kilometre, first at (%.0f, %.0f)" % [w["name"], w["kind"], waves.size(), length, worst, waves[0].x, waves[0].y])
	print("WAY_SMOOTH: %d ways, %d m of road on the land, %d turns up or down of %.1f m or more, %d ways with more than %.0f a km" % [ways_looked, looked, waves_all, RISE, bad, WAVES])
	print("WAY_SMOOTH: ", "PASS" if bad == 0 and looked > 1000 else "FAIL (%d)" % bad)
	get_tree().quit(0 if bad == 0 and looked > 1000 else 1)


## Where a line of heights turns from climbing to falling or back, with RISE of it on both sides.
func _waves(hs: PackedFloat32Array, at: PackedVector2Array) -> Array:
	var out: Array = []
	if hs.is_empty():
		return out
	var top := 0
	var low := 0
	var going := 0
	for i in hs.size():
		if hs[i] > hs[top]:
			top = i
		if hs[i] < hs[low]:
			low = i
		if going >= 0 and hs[top] - hs[i] >= RISE:
			if going > 0:
				out.append(at[top])
			going = -1
			low = i
			top = i
		elif going <= 0 and hs[i] - hs[low] >= RISE:
			if going < 0:
				out.append(at[low])
			going = 1
			low = i
			top = i
	return out
