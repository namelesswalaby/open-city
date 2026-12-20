# Can a rider make the pedestrian return check fail? Item 684 follow-up

**Yes. N3 can freeze an always-sent rider on the host while the guest correctly moves the same rider with the vehicle.** Even after correcting the choice of subject, the check can count a properly placed rider as gliding. Both faults were reproduced with one synthetic moving platform and the game's real NPC and networking code. The proposed change affects only the check.

## Evidence and limits

[The earlier measurement](guest_cost_684.md) at 10098552b passed once and failed once before the traffic experiment. The first failing line was

```text
NETINTEREST N3: FAIL (16 people within 60 m of the guest 1.0 s after it came back; 1 off by more than 1.0 m, the worst 3.59 m; the longest glide 51 frames (at most 5), pedestrian24: pedestrian24 3.6 m)
```

That run froze pedestrian24 after a 14.3 m move. Five distant movers were still sent. No log tied those five names to the subject or recorded its aboard state. **The cause of that specific failure remains unconfirmed.** A numbered pedestrian can be a rider. The same name in a fresh world does not identify the same person.

The pass and failure occurred at the same revision, so no regression boundary is established. The selection and freeze date to fa809248b, the check's introduction. Iteration 625 at 25da92d15 records a pass after the far drawing change. Those are the only two commits to the check through 886cffa09.

## Two independent errors

1. `tools/net_interest.gd:187–209` ranks by distance moved. Its list can include people the host sends everywhere (`core/net_body.gd:91–102`). Freezing the selected NPC and disabling physics stops the host's `_ride` at `core/npc.gd:1026`. The guest keeps calling `_pose_aboard` from `_process` at lines 795–799. In the control, pedestrian6 was both always sent and observed moving by the guest. Its host and guest network positions agreed at x=14.01048. The guest drew it at x=17.61048, exactly where its platform carried it.
2. `tools/net_interest.gd:110–119` counts every NPC's distance from `seen_pos`. For riders, `core/net_body.gd:177–182` updates that position but leaves placement to the car. Even with a hidden jogger selected and all final distances within 0.28 m, the original comparison failed on the rider for 28 frames. Running both comparisons on the same guest in the next trial gave a 28-frame streak against the old target and zero against the platform. At the end of that streak the old error was 1.198 m and the platform error was zero.

Keep the one-second return, the 1 m limit, the maximum five consecutive physics frames and the final host comparison. Require a subject currently hidden from that guest and eligible for distance filtering. If none qualifies, N3 still fails. For an aboard NPC with a local car, use its replicated place in that car, including standing height, seat or limp offset (`core/npc.gd:782–792`). Everyone else keeps the existing comparison. N1, N2 and N4 keep their full lists.

## Reproduction

Windows, Godot 4.7.2, 886cffa09. Use an imported, disposable clone and save the script below as `.test/probe_n3c.gd`. Set APPDATA and LOCALAPPDATA independently for each process to a new scratch folder. Give the standalone load 180 s. Give a loopback pair 320 s and start the guest four seconds after the host. For the controlled failure run these commands in their respective scratch environments.

```text
godot --headless --path . -s .test/probe_n3c.gd -- --port=24997 --host --dump=8 --bake-dir=isolated-host
godot --headless --path . -s .test/probe_n3c.gd -- --port=24991 --host --netinterest --fixture-n3 --bake-dir=isolated-host
godot --headless --path . -s .test/probe_n3c.gd -- --port=24991 --join=127.0.0.1 --netinterest --fixture-n3 --bake-dir=isolated-guest
```

The fixture puts a walkable Node3D 82 m above the host, inside the 120 m candidate radius and outside the 60 m final sample unless selected. It carries a spawned pedestrian 30 m during the watch, then another 3.6 m during the return. The platform exists on both peers. No map, vehicle, save or NPC script was edited.

Use a fresh pair and port for each row. Use `--fixture-n3` except on the city-only row. Selection adds `--guard-n3`. Both adds `--guard-n3 --local-n3`. Set the same flags on both processes except for the guest-only snap fault. The first two runs used an earlier copy of this probe without the second comparison or shift. The next three added the second comparison and a late process callback for a displacement trial. The script below replaces that trial with an explicit shift at the sample. The three standalone loads took 41.75, 41.43 and 41.58 s respectively. All printed `LOAD fixed=311 roaming=77`.

| Test | Seconds | N3 | Worst distance in final sample | Longest streak |
| --- | ---: | --- | ---: | ---: |
| Original logic | 59.29 | FAIL | 3.60 m | 66 |
| Selection only | 59.35 | FAIL | 0.28 m | 28 |
| Both | 58.32 | PASS | 0.46 m | 2 |
| Both plus guest `--netinterest-break=snap` | 59.05 | FAIL | 0.63 m | 7 |
| Both with inconclusive late displacement trial | 60.78 | PASS | 0.43 m | 0 |
| Both plus `--shift-n3` | 58.55 | FAIL | 0.26 m | 70 |
| Both, city only | 58.76 | PASS | 0.43 m | 2 |

N1, N2 and N4 passed in all seven pairs. In the city-only run the guest received none of the 48 distant movers' changes. The host froze jogger14 and both peers agreed on the final position.

The first displacement trial used `--offset-n3` to add two metres to the rider in a late guest `_process`. No sustained displacement was verified at the physics sample. It cannot establish detection. The replacement `--shift-n3` put the rider two metres off the platform target immediately before each physics measurement. Both error readings at the end of the 70-frame streak were 2.0 m. The guest's normal placement subsequently restored the pose. This is a detector test. The snap fault independently exercises the existing guest movement path.

All processes exited zero with empty stderr. Read the verdict even on exit zero. The controlled failure and the expected result with both changes were

```text
NETINTEREST N3: FAIL (18 people within 60 m of the guest 1.0 s after it came back; 1 off by more than 1.0 m, the worst 3.60 m; the longest glide 66 frames (at most 5), pedestrian6: pedestrian6 3.6 m)
NETINTEREST N3: PASS (19 people within 60 m of the guest 1.0 s after it came back; 0 off by more than 1.0 m, the worst 0.46 m; the longest glide 2 frames (at most 5), dockhand2)
```

## Proposed test change

Checked with `git apply --check --unidiff-zero` and exercised in memory only. The selection tests visibility at freeze time. It does not prove the entire history of visibility. The fallback without a local car, a moving real train with seated and limp riders, different frame rates and a remote connection still need coverage. The existing final comparison uses world positions sampled on different machines at different times. The proposal leaves that timing unchanged.

```diff
--- a/tools/net_interest.gd
+++ b/tools/net_interest.gd
@@ -118,1 +118,7 @@
-		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(nb.seen_pos) > OFF else 0
+		var target: Vector3 = nb.seen_pos
+		if n.aboard != "":
+			var car: Node3D = preload("res://core/aboard.gd").find(get_tree(), n.aboard)
+			if car != null:
+				var up: float = n.aboard_sit if n.sitting and n.aboard_sit > 0.0 else n._half
+				target = car.global_transform * (n.aboard_at + Vector3.UP * (0.25 if n.limp else up))
+		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(target) > OFF else 0
@@ -203,1 +209,4 @@
-		if n != null and n.global_position.distance_to(start[x]) > walked:
+		if n == null or n.global_position.distance_to(start[x]) <= walked:
+			continue
+		var nb: Node = n.get_node_or_null("NetBody")
+		if nb != null and nb.move != null and not nb._always_sent() and not nb._sent_to(_guest_id):
```

## Disposable probe

```gdscript
extends SceneTree
var probe := GDScript.new()
func _init() -> void:
	launch.call_deferred()

func launch() -> void:
	await process_frame
	var path := "res://tools/net_interest.gd"
	var s := FileAccess.get_file_as_string(path)
	if OS.get_cmdline_user_args().has("--guard-n3"):
		s = s.replace("if n != null and n.global_position.distance_to(start[x]) > walked:", """if n == null or n.global_position.distance_to(start[x]) <= walked:
			continue
		var nb: Node = n.get_node_or_null("NetBody")
		if nb != null and nb.move != null and not nb._always_sent() and not nb._sent_to(_guest_id):""")
	if OS.get_cmdline_user_args().has("--local-n3"):
		s = s.replace("\t\t_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(nb.seen_pos) > OFF else 0", """		var target: Vector3 = nb.seen_pos
		if n.aboard != "":
			var car: Node3D = preload("res://core/aboard.gd").find(get_tree(), n.aboard)
			if car != null:
				var up: float = n.aboard_sit if n.sitting and n.aboard_sit > 0.0 else n._half
				target = car.global_transform * (n.aboard_at + Vector3.UP * (0.25 if n.limp else up))
		if n.aboard == "CarN3" and OS.get_cmdline_user_args().has("--shift-n3"):
			n.global_position = car_n3.global_position + Vector3(2.0,0.85,0.0)
		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(target) > OFF else 0
		if n.aboard == "CarN3":
			var old_error: float = n.position.distance_to(nb.seen_pos)
			old_n3 = old_n3+1 if old_error>OFF else 0
			if old_n3>max_n3:
				max_n3 = old_n3
				record_n3 = [old_error,n.position.distance_to(target),n.global_position,nb.seen_pos,target]""")
	s = s.replace("var far_at := _put_guest", """if OS.get_cmdline_user_args().has("--fixture-n3"):
		create_car_n3.rpc(home + Vector3(-15, 82, 0))
		var rider: Node3D = main.spawn_entity({"id":"base:pedestrian", "xform":Transform3D(Basis(), car_n3.global_position + Vector3.UP), "path":[], "pick":700000015, "aboard":str(car_n3.name), "aboard_at":Vector3.ZERO, "transient":true})
		print("TRACE rider ",rider.name)
	var far_at := _put_guest""")
	s = s.replace("g_watch.rpc_id(_guest_id)", """if car_n3 != null:
		advance_n3.rpc(30.0, 3.5)
	g_watch.rpc_id(_guest_id)""")
	s = s.replace("if subject != null:\n\t\tsubject.freeze", """if subject != null:
		var chosen: Node = subject.get_node("NetBody")
		print("TRACE chosen ",subject.name," aboard=",subject.get("aboard")," always=",chosen._always_sent()," sent=",chosen._sent_to(_guest_id)," at=",subject.global_position)
		subject.freeze""")
	s = s.replace("g_follow.rpc_id(_guest_id)", """print("TRACE sent moves=",seen," subject moved on guest=",subject != null and seen.has(str(subject.name)))
	if car_n3 != null:
		advance_n3.rpc(3.6, 0.5)
	g_follow.rpc_id(_guest_id)""")
	s = s.replace("var me: Node3D = main.local_player()\n\tvar at := {}", """print("TRACE original rider streak=",max_n3," [old error, new error, pose, seen, target]=",record_n3)
	for n in _people():
		if str(n.name)==subject or int(_longest.get(str(n.name),0))>5 or str(n.aboard)=="CarN3":
			var body: Node = n.get_node("NetBody")
			print("TRACE guest ",n.name," aboard=",n.aboard," visible=",n.visible," at=",n.global_position," seen=",body.seen_pos," net=",body.net_pos," longest=",_longest.get(str(n.name),0))
	var me: Node3D = main.local_player()
	var at := {}""")
	s = s.replace("var near: Dictionary = _report", """var near: Dictionary = _report
	if is_instance_valid(subject):
		print("TRACE host final ",subject.name," at=",subject.global_position," net=",subject.get_node("NetBody").net_pos," guest=",near.get("at",{}).get(str(subject.name)))
	if car_n3 != null:
		print("TRACE host final car=",car_n3.global_position)""")
	probe.source_code = s + """
var car_n3: Node3D
var old_n3 := 0
var max_n3 := 0
var record_n3 := []

@rpc("authority", "call_local", "reliable")
func create_car_n3(at: Vector3) -> void:
	car_n3 = Node3D.new()
	car_n3.name = "CarN3"
	add_child(car_n3)
	car_n3.add_to_group("walkable")
	car_n3.set_meta("inside",AABB(Vector3(-1,0,-3),Vector3(2,2.5,6)))
	car_n3.global_position = at

@rpc("authority", "call_local", "reliable")
func advance_n3(dx: float, seconds: float) -> void:
	create_tween().tween_property(car_n3,"global_position",car_n3.global_position + Vector3.RIGHT * dx,seconds)
"""
	if probe.reload()!=OK:
		quit(2)
		return
	probe.take_over_path(path)
	if change_scene_to_file("res://core/main.tscn")!=OK:
		quit(3)
```
