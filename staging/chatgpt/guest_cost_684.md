# How much do distant vehicles cost a guest? Item 684

**In two windows at 600 m, the guest received 19.03 KiB/s overall.** Two windows beside the host gave 55.05 KiB/s. A separate comparison at 600 m associated about 5.62 KiB/s with updates from a sampled group of distant traffic cars. Suppressing those updates barely changed the guest's script cost per physics step. Network volume and local work need separate fixes.

## Fix the byte count first

The existing tool reported the following rate during the first far window.

```text
NETINTEREST far: the guest received 3.4 kB/s
```

The guest actually counted 188,473 bytes over 4.895 s, or **37.60 KiB/s**. The lag recorder had already taken 171,311 bytes in four reads. The tool divided only the final 17,162 by the whole interval. This is the initial transition sample, separate from the two later windows in the headline.

- `core/lag_recorder.gd:303,612` reads and resets the same ENet statistic as `tools/net_interest.gd:68–71`. Headless tests still sample it. The probe added each recorder read to the remaining bytes, once per window. Neither loss nor retransmission is inferred from the total.
- The near reading has a second problem. Its numerator restarts after the far read, but its denominator at line 129 still starts at the original watch. In this run that was 6.188 s for a return interval of about 1.29 s. That interval includes teleport and catch-up. Use distinct windows for standing still.
- The requested 13.6 kB/s reference occurs under **Iteration 625, item 471**. Iteration 607, item 446, records 0.1–0.4 kB/s. The recorder preceded both checks (807abeeaa). The far test uses the same shared counter introduced into this check at fa809248b. Do not infer a build-to-build increase from these historical figures. No validated last-good rate is known.

## Same traffic rule, different distances

Windows headless Godot 4.7.2 at 10098552b, city map, default traffic rule 16, host and one guest on loopback. After the original N1–N4 checks the host alternated positions twice, waited five seconds at each, then requested a nominal four-second sample. Use actual elapsed time. Both guest positions stayed fixed in each recorded window. The tool divides by 1,024, so the tables use KiB/s. Counts include all received ENet data.

| Host distance | Seconds | Received bytes | KiB/s | Distant vehicles moving / retained |
| --- | ---: | ---: | ---: | ---: |
| 4.24 m | 4.367 | 249,058 | 55.70 | 0 / 0 |
| 600.36 m | 4.897 | 90,052 | 17.96 | 12 / 34 |
| 4.24 m | 4.323 | 240,802 | 54.40 | 0 / 0 |
| 600.36 m | 5.082 | 104,438 | 20.07 | 11 / 34 |

A retained vehicle was present at both endpoints. Moving means a change over 5 cm in the guest’s received NetBody position. The distance cutoff was 250 m. I saw 26 or 27 Sync properties among retained vehicles. Packet counts were not measured. Vehicles use `nb.attach(self, shared)` at `core/vehicle.gd:881`, so they do not use the people-only distance filter.

## Guest work

Each cell below gives **ms per physics step / ms per process frame**. Totals are divided by actual counts, including steps with no work. At 4.24 m there were 521 steps and 595 frames. At 600 m there were 566 steps and 142 frames. The last column counts only bodies at least 250 m from the stationary guest.

| Callback | Near host | Away from host | Distant subset when away |
| --- | ---: | ---: | ---: |
| NetBody physics, all body types | 2.387 / 2.090 | 3.242 / 12.924 | 2.456 / 9.791 |
| Vehicle guest step | 0.111 / 0.097 | 0.163 / 0.651 | 0.115 / 0.458 |
| Prop guest step | 0.425 / 0.372 | 0.596 / 2.375 | 0.440 / 1.752 |

The far subset averaged 386 NetBody, 37 vehicle and 349 prop callbacks per step. NetBody includes other types, so its entire cost cannot be assigned to cars. Timers surround the original functions and exclude the classification and accumulation afterward. Probe overhead, local CPU contention and batching affect frame counts. This is not a rendered frame or internet latency measurement.

## Separate comparison at 600 m

After the original verdict, I alternated normal and delayed updates without changing the traffic rule or ENet throttle. In each delayed window the probe temporarily raised only selected Sync delta intervals in memory. It restored every surviving selected synchronizer afterward. Candidates were unoccupied autopilot vehicles at least 250 m away, excluding patrols, sirens, aircraft and boats. This is a measurement switch only.

| Window | KiB/s | Distant vehicles moving / retained on guest |
| --- | ---: | ---: |
| Normal | 17.63 | 11 / 36 |
| Delayed | 9.16 | 0 / 35 |
| Normal | 17.63 | 13 / 34 |
| Delayed | 13.46 | 2 / 31 |
| Normal | 15.63 | 10 / 31 |

Weighted receive rates were 16.94 versus 11.32 KiB/s, about 33% lower. The host still saw 12 of 13 and 8 of 8 surviving selected cars change position across selection and observation. New arrivals were not added to a running selection. Counts and background traffic varied. The difference estimates how much traffic these cars generated. Guest NetBody time changed from 3.260 to 3.215 ms per step, vehicle guest time stayed at 0.164, and prop guest time went from 0.579 to 0.567.

**The original people check was flaky before the extra windows began.** The first pair passed all four. The second passed N1, N2 and N4 and reported the following failure.

```text
NETINTEREST N3: FAIL (16 people within 60 m of the guest 1.0 s after it came back; 1 off by more than 1.0 m, the worst 3.59 m; the longest glide 51 frames (at most 5), pedestrian24: pedestrian24 3.6 m)
```

Expected no person beyond 1 m and at most five frames of glide. The second run failed before any interval changed. The cause is unproven. Check the affected pedestrian’s first update on re-entry before extending interest to cars. Preserve the spawn synchronizer and test reappearance, sirens, aircraft and occupied cars explicitly. Investigate the cost of inactive NetBody callbacks separately.

## Proposed accounting change

This diff is for the builder. It leaves N1–N4 intact, accounts for recorder reads between samples and restarts the clock for the return. I measured the equivalent sum in memory. The diff itself was checked for applicability only. It assumes just these two consumers for this test. The output for return still includes the transition.

```diff
--- a/core/lag_recorder.gd
+++ b/core/lag_recorder.gd
@@ -130,0 +131,1 @@
+var sampled_in_bytes := 0
@@ -612,0 +614,1 @@
+		sampled_in_bytes += _net_in
--- a/tools/net_interest.gd
+++ b/tools/net_interest.gd
@@ -67,0 +68,3 @@
+var _sampled_before := 0
+
+
@@ -71,1 +74,4 @@
-		return int(peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA))
+		var sampled: int = main.lag_recorder.sampled_in_bytes
+		var consumed := sampled - _sampled_before
+		_sampled_before = sampled
+		return consumed + int(peer.host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA))
@@ -100,0 +107,1 @@
+	_kbs_from = Time.get_ticks_msec()
```

## Reproduce

Use an imported isolated clone at the named revision. Put the first script in `.test/probe684.gd`. Use a different disposable user directory for each process. Start the guest four seconds after the host. Allow 180 s for the standalone load and 320 s for the pair. Both load checks printed `LOAD fixed=311 roaming=77` in 42.82 and 41.76 s. Pairs took 104.05 and 105.44 s. Every process exited 0 with empty stderr, including the N3 failure.

```text
godot --headless --path . -s .test/probe684.gd -- --port=24986 --host --dump=8 --bake-dir=isolated-host
godot --headless --path . -s .test/probe684.gd -- --port=24987 --host --netinterest --bake-dir=isolated-host
godot --headless --path . -s .test/probe684.gd -- --port=24987 --join=127.0.0.1 --netinterest --bake-dir=isolated-guest
```

Read the guest’s PROBE684 GUEST JSON lines in order. The first two are the original far and return samples. Pair the rest with the host’s phase names. The reused g_tell_far helper always prints “far”, even when called beside the host. Compute KiB/s as sum(taken + tail) / (sum(ms) × 1.024). For nb, car and prop, add the close and far microseconds and divide by 1,000 times the total steps or frames. The _n fields are call counts.

```gdscript
extends SceneTree
var held := []
func _init() -> void:
	launch.call_deferred()

func install(path: String, src: String) -> bool:
	var s := GDScript.new()
	s.source_code = src
	if s.reload()!=OK:
		print("PROBE684 compile failed ",path)
		return false
	s.take_over_path(path)
	held.append(s)
	return true

func timed(path: String, method: String, label: String) -> bool:
	var p := "res://core/"+path+".gd"
	var src := FileAccess.get_file_as_string(p)
	var key := "func "+method+"(delta: float) -> void:"
	if not src.contains(key):
		return false
	var body := "body" if label=="nb" else "self"
	var text := key+"""
	var t684 := Time.get_ticks_usec()
	METHOD684(delta)
	var elapsed684 := Time.get_ticks_usec()-t684
	if meter684.get("active",false):
		var far684: bool = BODY684.global_position.distance_squared_to(meter684.at) >= 62500.0
		var k684 := "TAG684"+("_far" if far684 else "_close")
		meter684[k684] = int(meter684.get(k684,0))+elapsed684
		meter684[k684+"_n"] = int(meter684.get(k684+"_n",0))+1

func METHOD684(delta: float) -> void:"""
	src = src.replace(key,text.replace("METHOD684",method+"_original684").replace("BODY684",body).replace("TAG684",label))
	return install(p,src+"\nvar meter684: Dictionary = Engine.get_meta(\"diag684\")\n")

func launch() -> void:
	await process_frame
	Engine.set_meta("diag684",{})
	if not timed("net_body","_physics_process","nb") or not timed("vehicle","_guest_step","car") or not timed("prop","_guest_step","prop"):
		quit(2)
		return
	var lp := "res://core/lag_recorder.gd"
	var lag := FileAccess.get_file_as_string(lp)
	var lk := "_net_in = int(host.pop_statistic(ENetConnection.HOST_TOTAL_RECEIVED_DATA))"
	lag = lag.replace(lk,lk+"""
		var meter684: Dictionary = Engine.get_meta("diag684")
		if meter684.get("active",false):
			meter684.taken += _net_in
			meter684.pops += 1""")
	if not install(lp,lag):
		quit(3)
		return
	var ip := "res://tools/net_interest.gd"
	var src := FileAccess.get_file_as_string(ip)
	var t := "_kbs_from = Time.get_ticks_msec()"
	src = src.replace(t,t+"\n\t_begin684()")
	src = src.replace("var kbs := _bytes() /","var tail684 := _bytes()\n\t_end684(tail684)\n\tvar kbs := tail684 /")
	src = src.replace("h_report.rpc_id(1, {\"moved\":","_begin684()\n\th_report.rpc_id(1, {\"moved\":")
	src = src.replace("\tmain.get_tree().quit(0)\n","""
	for label684 in ["near","far","near_again","far_again"]:
		var at684 := _put_guest(home + (Vector3(3,0,3) if label684.begins_with("near") else Vector3(FAR,0,0)))
		await _wait(5.0)
		print("PROBE684 phase=",label684," host distance=",guest.global_position.distance_to(me.global_position)," target=",at684," traffic=",Rules.get_value("base:traffic",0))
		g_watch.rpc_id(_guest_id)
		await _wait(WINDOW)
		var response684 := await _ask(g_tell_far)
		if response684.is_empty():
			print("PROBE684 missing response")
			break
	await _wait(0.5)
	main.get_tree().quit(0)
""")
	src += """
var start684 := {}
func _begin684() -> void:
	var d: Dictionary = Engine.get_meta("diag684")
	d.clear()
	d.merge({"taken":0,"pops":0,"start":Time.get_ticks_msec(),"step":Engine.get_physics_frames(),"frame":Engine.get_process_frames(),"at":main.local_player().global_position,"active":true})
	start684.clear()
	for v in get_tree().get_nodes_in_group("vehicles"):
		var nb = v.get_node_or_null("NetBody")
		if nb!=null:
			start684[v.get_instance_id()] = nb.net_pos

func _end684(tail: int) -> void:
	var d: Dictionary = Engine.get_meta("diag684")
	d.active = false
	d.ms = Time.get_ticks_msec() - int(d.start)
	d.legacy_ms = Time.get_ticks_msec() - _kbs_from
	d.steps = Engine.get_physics_frames() - int(d.step)
	d.frames = Engine.get_process_frames() - int(d.frame)
	d.tail = tail
	d.end_at = main.local_player().global_position
	d.moved_far = 0
	d.moved_close = 0
	d.held_far = 0
	d.held_close = 0
	d.props = {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		var nb = v.get_node_or_null("NetBody")
		if nb==null or not start684.has(v.get_instance_id()): continue
		var sync = v.get_node_or_null("Sync")
		if sync!=null:
			var size = str(sync.replication_config.get_properties().size())
			d.props[size] = int(d.props.get(size,0))+1
		var side := "far" if d.at.distance_squared_to(start684[v.get_instance_id()])>=62500.0 else "close"
		d["held_"+side] += 1
		if nb.net_pos.distance_to(start684[v.get_instance_id()])>0.05:
			d["moved_"+side] += 1
	print("PROBE684 GUEST ",JSON.stringify(d))
"""
	if not install(ip,src):
		quit(4)
		return
	if change_scene_to_file("res://core/main.tscn")!=OK:
		quit(5)
		return
	await scene_changed
	var c = current_scene.get_script().get_script_constant_map()
	print("PROBE684 installed ",c.Vehicle==held[1]," ",c.Prop==held[2]," ",c.LagRecorder==held[3]," ",c.Vehicle.get_script_constant_map().NetBody==held[0]," ",c.Prop.get_script_constant_map().NetBody==held[0])
```

For the second pair, save a copy as `.test/ctrl684.gd` with the following substituted for the loop starting `for label684` up to, but excluding, the final `await _wait(0.5)`. Use ports 24988 for load and 24989 for both peers.

```gdscript
	var at684 := _put_guest(home+Vector3(FAR,0,0))
	await _wait(7.0)
	for label684 in ["normal_1","pause_1","normal_2","pause_2","normal_3"]:
		var selected684 := {}
		var intervals684 := {}
		for v in get_tree().get_nodes_in_group("vehicles"):
			if not v.autopilot or v.siren or v.driver_id != 0 or v.has_meta("patrol") or not v.fly.is_empty() or not v.boat.is_empty() or v.global_position.distance_to(guest.global_position) < 250.0:
				continue
			if Array(v.riders).any(func(pid): return pid!=0): continue
			var sync = v.get_node_or_null("Sync")
			if sync == null: continue
			selected684[v] = v.global_position
			intervals684[sync] = sync.delta_interval
			if label684.begins_with("pause"): sync.delta_interval = 3600.0
		await _wait(1.5)
		print("PROBE684 phase=",label684," host distance=",guest.global_position.distance_to(me.global_position)," target=",at684," traffic=",Rules.get_value("base:traffic",0))
		g_watch.rpc_id(_guest_id)
		await _wait(WINDOW)
		var response684 := await _ask(g_tell_far)
		var live684 := 0
		var moved684 := 0
		for car in selected684:
			if is_instance_valid(car):
				live684 += 1
				if car.global_position.distance_to(selected684[car]) > 0.05: moved684 += 1
		for sync in intervals684:
			if is_instance_valid(sync): sync.delta_interval = intervals684[sync]
		print("PROBE684 cohort=",selected684.size()," surviving=",live684," changed=",moved684)
		if response684.is_empty():
			print("PROBE684 missing response")
			break
```

Next independent question is why one pedestrian sometimes stays behind when the guest returns, subject to current claims.
