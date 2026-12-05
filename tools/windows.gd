extends Node
## Development tool: building windows that break (core/windows.gd).
##     -- --host --windows
## Finds a wall with windows near where the player stands, with clear air in front of it.
## A bullet on a pane breaks that pane and no other; one on the wall beside it breaks
## nothing; the same pane shot again is not broken twice; with the rule off nothing breaks;
## a blast breaks several, no more than the most a blast may and none past its reach; the
## list never grows past the most kept; every pane in the list is shown on this machine; a
## pane taken away (as when its block is built again) is put back; mended, none is shown.
## With a window it saves pictures in .test/windows/. Ends with WINDOWS: PASS or FAIL.

const BuildingDetail := preload("res://core/building_detail.gd")
const Windows := preload("res://core/windows.gd")
const PISTOL := "base:pistol"

var main: Node
var combat: Node
var windows: Node
var me: Node3D
var failed := 0
var dir := ""
var shot: Camera3D


func run(m: Node) -> void:
	main = m
	combat = m.combat
	windows = m.windows
	if DisplayServer.get_name() != "headless":
		dir = ProjectSettings.globalize_path("res://.test/windows")
		DirAccess.make_dir_recursive_absolute(dir)
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await _wait(1.5)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	await _wait(1.0)

	var wall := _find_wall()
	_say(Rules.get_value("base:windows_break", null) == true and not wall.is_empty(),
		"the rule 'Windows break' is on and a wall with windows stands near the player (%s)" % [wall.get("says", "none found")])
	if wall.is_empty():
		_end()
		return
	var n: Vector3 = wall["n"]
	var first: Dictionary = wall["panes"][0]
	var mid: Vector3 = first["mid"]
	if dir != "":
		shot = Camera3D.new()
		add_child(shot)
		shot.fov = 50.0
		shot.look_at_from_position(mid + n * 13.0 + wall["along"] * 5.0 + Vector3.UP * -1.0, mid + wall["along"] * 3.0)
		shot.make_current()
		await _wait(0.5)
		await _picture("1_whole")

	# --- a bullet on a pane ---
	var hooks_before := int(Hooks.counts.get("window_broken", 0))
	combat.shoot(PISTOL, mid + n * 6.0, mid, 1, [me.get_rid()])
	await _wait(0.12)
	await _picture("2_shot")
	await _wait(0.5)
	var sent = Net.shared.get(Windows.KEY, PackedVector3Array())
	_say(windows.broken.size() == 1 and windows.is_broken(mid) and windows.shown() == 1 and sent.size() == 1 and int(Hooks.counts.get("window_broken", 0)) == hooks_before + 1 and windows.counts["bursts"] == 1,
		"a bullet on a pane breaks that pane and no other (%d broken, the one aimed at %s, %d shown here, %d in what everyone is sent, heard and seen to burst %d time)" % [
			windows.broken.size(), windows.is_broken(mid), windows.shown(), sent.size(), windows.counts["bursts"]])

	# --- the wall beside it, and the same pane again ---
	var beside: Vector3 = wall["pier"]
	var on_wall: Dictionary = BuildingDetail.window_at(wall["walls"], wall["node"].global_transform.affine_inverse() * beside)
	combat.shoot(PISTOL, beside + n * 6.0, beside, 1, [me.get_rid()])
	combat.shoot(PISTOL, mid + n * 6.0, mid, 1, [me.get_rid()])
	await _wait(0.2)
	_say(on_wall.is_empty() and windows.broken.size() == 1,
		"a bullet on the wall between two windows breaks nothing, and the broken pane shot again is not broken twice (%d broken; a pane where the wall was hit: %s)" % [windows.broken.size(), not on_wall.is_empty()])

	# --- the rule off ---
	var second: Vector3 = wall["panes"][1]["mid"]
	Rules.set_value("base:windows_break", false)
	combat.shoot(PISTOL, second + n * 6.0, second, 1, [me.get_rid()])
	var by_blast_off: int = windows.blast(second + n, 8.0)
	Rules.set_value("base:windows_break", true)
	_say(windows.broken.size() == 1 and by_blast_off == 0, "with the rule off a bullet and a blast break nothing (%d broken, %d by the blast)" % [windows.broken.size(), by_blast_off])

	# --- a blast ---
	var burst_at: Vector3 = second + n * 1.5
	var before: int = windows.broken.size()
	combat.explode(burst_at, {"radius": 7.0, "damage": 0.0}, 1)
	await _wait(0.15)
	await _picture("3_blast")
	await _wait(0.6)
	var by_blast: int = windows.broken.size() - before
	var furthest := 0.0
	for p in windows.broken:
		furthest = maxf(furthest, p.distance_to(burst_at))
	_say(by_blast >= 2 and by_blast <= Windows.MOST_PER_BLAST and furthest <= maxf(7.0, mid.distance_to(burst_at)) + 0.01 and windows.shown() == windows.broken.size(),
		"a blast breaks the windows near it: %d more, the furthest %.1f m from a burst that reaches 7 m, %d shown of %d" % [by_blast, furthest, windows.shown(), windows.broken.size()])
	await _picture("4_after")

	# --- a pane taken away comes back ---
	var bursts_before: int = windows.counts["bursts"]
	var taken := 0
	for node in get_tree().get_nodes_in_group("broken_windows"):
		if taken < 3:
			node.free()
			taken += 1
	var after_taking: int = windows.shown()
	await _wait(0.8)
	var back: int = windows.shown()
	_say(taken == 3 and after_taking == windows.broken.size() - 3 and back == windows.broken.size() and windows.counts["bursts"] == bursts_before,
		"a pane whose block is built again is put back, without the sound of breaking (%d taken away, %d shown then, %d of %d after, %d new bursts)" % [
			taken, after_taking, back, windows.broken.size(), windows.counts["bursts"] - bursts_before])

	# --- the most a blast may, and the most kept ---
	var one_big: int = windows.blast(burst_at, 300.0)
	var most_seen: int = windows.broken.size()
	for i in 14:
		windows.blast(burst_at, 300.0)
		most_seen = maxi(most_seen, windows.broken.size())
	await _wait(0.7)
	_say(one_big > 0 and one_big <= Windows.MOST_PER_BLAST and most_seen <= Windows.MOST and windows.shown() == windows.broken.size(),
		"a blast breaks no more than %d (a huge one broke %d), the list keeps no more than %d (at most %d), and every pane in it is shown here (%d of %d)" % [
			Windows.MOST_PER_BLAST, one_big, Windows.MOST, most_seen, windows.shown(), windows.broken.size()])
	await _picture("5_many")
	if shot != null:
		Rules.set_value("base:time_of_day", 23.0)
		await _wait(1.0)
		await _picture("6_night")
		Rules.set_value("base:time_of_day", 13.0)
		shot.look_at_from_position(mid + n * 3.2 + wall["along"] * 1.2 + Vector3.UP * 0.3, mid)
		await _wait(0.6)
		await _picture("7_close")

	# --- mended, none is left ---
	windows.mend()
	await _wait(0.3)
	_say(windows.broken.is_empty() and windows.shown() == 0 and Net.shared.get(Windows.KEY, null) == PackedVector3Array(),
		"mended, no window is broken and none is shown (%d broken, %d shown)" % [windows.broken.size(), windows.shown()])
	_end()


## A wall of a built block near the player with at least four panes in a row one floor up
## and nothing in front of them: its mesh "node", its "walls", the way it faces "n" and runs
## "along" (in the world), the "panes" (their "mid" in the world) and a spot on the "pier" between the first two.
func _find_wall() -> Dictionary:
	var city = main.city
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var best: Dictionary = {}
	var best_gap := 1e9
	var seen := 0
	for k in city.cells:
		if not city.is_loaded(k):
			continue
		for node in city.cells[k]["root"].get_children():
			if not node.has_meta("walls"):
				continue
			var walls: Array = node.get_meta("walls")
			seen += walls.size()
			for wall: Dictionary in walls:
				if int(wall["bays"]) < 5 or int(wall["floors"]) < 3:
					continue
				var panes: Array = []
				var clear := true
				var n: Vector3 = node.global_basis * wall["n"]
				for ix in range(0, 5):
					var pane: Dictionary = BuildingDetail.pane(wall, ix, 1)
					if pane.is_empty():
						clear = false
						break
					var mid: Vector3 = node.global_transform * pane["mid"]
					var q := PhysicsRayQueryParameters3D.create(mid + n * 14.0, mid - n * 0.5)
					q.exclude = [me.get_rid()]
					var hit: Dictionary = space.intersect_ray(q)
					if hit.is_empty() or hit.position.distance_to(mid) > 0.1 or not hit.collider is StaticBody3D:
						clear = false
						break
					panes.append({"mid": mid})
				if not clear:
					continue
				var gap: float = panes[0]["mid"].distance_to(me.global_position)
				if gap < best_gap:
					best_gap = gap
					var along: Vector3 = (panes[1]["mid"] - panes[0]["mid"]).normalized()
					best = {"node": node, "walls": walls, "n": n, "along": along, "panes": panes, "pier": (panes[0]["mid"] + panes[1]["mid"]) * 0.5,
						"says": "%d walls with windows in the blocks built; the one used is %.0f m off, %d windows by %d floors, facing %s" % [0, gap, int(wall["bays"]), int(wall["floors"]), n.snappedf(0.01)]}
	if not best.is_empty():
		best["says"] = best["says"].replace("0 walls", "%d walls" % seen)
	return best


func _end() -> void:
	print("WINDOWS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


func _say(ok: bool, what: String) -> void:
	print("WINDOWS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _picture(file: String) -> void:
	if dir == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(dir.path_join(file + ".png"))


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
