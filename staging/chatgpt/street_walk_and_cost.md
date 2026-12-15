# What stopped the walkers?

**Item 523, 14 December 2026.** The first walking phase failed in both weathers. The sample caught friends intentionally standing beside a seated leader and people stopped to talk. It also caught walkers whose reason for stopping is unresolved. Keep the failed result. No game logic, thresholds or population limits changed.

## Scope

Diagnostic clone at `77fced67` with Living Street 0.2. Seven mods, 68 spawnable things, zero refused. The host load printed `LOAD fixed=311 roaming=77` and exited 0. `--talk --talk-alone --seed=17` printed `TALK: PASS` in 35.69 s. That exercises the talk system, without proving that a particular evening line was heard.

The sweep last passed `walkabout` and `walkabout_rain` at `cee3902` and reported two failures of each at `536e65e` (Iteration 687). No changes to `tools/walkabout.gd`, `core/npc.gd`, `core/seats.gd`, `mods/base/scripts/ambient.gd`, `mods/base/scripts/buses.gd` or the base people hours file in that interval. Those reds predate the trial. The cause of those specific runs is unknown.

## First failure and what people were doing

Host on the default **test city**, hour 13. Walked 70 m out and back over 40 seconds, changed clear to rain and repeated. Looked for another 10 seconds after clearing. The first two lines below are the failures in order. Each phase should have passed the walking check. This is a partial run, not the full sweep or a guest pass.

```
WALK FAIL: on a walk: people keep walking (17 stuck of 61)
WALK FAIL: on a walk: people keep walking (11 stuck of 31)
```

| At the first flag for that person in each window | Clear | Rain |
|---|---:|---:|
| Near a seated leader | 7 | 0 |
| Leader waiting, arrived, at cover or at a kerb | 1 | 2 |
| Talking or facing a talking leader | 3 | 4 |
| Has the bus seat preference | 3 | 2 |
| Going to a seat | 3 | 0 |
| Walking or following without one of the above | 0 | 3 |
| **Recorded as stuck** | **17** | **11** |
| Walked over 1 m after being flagged within that window | 7 | 10 |

The totals count unique flags across a phase. The stock denominator is the number still marked at the end. Over the two phases 101 and 61 different people were observed respectively. These figures are not percentages of one fixed crowd.

* In clear weather, pedestrian46 still had 13.5 s of conversation left when flagged. Pedestrians47 and 48 were facing them, both 0.79 m away. The same trio registered in the rain window and all three advanced over a metre by the next sample, 0.5 s later. The flag alone does not establish a physical jam.
* All seven companions of seated leaders were within 0.88–1.24 m. Three of those companions resumed within the window after 9.5–12.5 s. A leader sitting is evidence to inspect, not proof that every follower is free to move.
* In the rain 11 people showed a rain stand-up reason. The number seen using cover in that window was zero. Do not infer that they all reached shelter. After the extra 10 s the cumulative rain-plus-recovery window had 15 flags and 11 resumptions.
* Followers more than 2.5 m from their leaders accounted for 3 of 871 samples in clear weather and 12 of 661 in rain. After the extra 10 s it was 24 of 874 across rain and recovery, with one recorded loss. These counts concern the host only. The independent guest result in the claims file still stands. See [the capital street observation](capital_friends.md) for visibility and walaby's conversation, and [the bench check](living_street_check.md) for the earlier paired host and guest run.

**Where to look next.** `core/npc.gd` in `_talk_step` deliberately pauses for 8–20 s. In `_party_step` a follower can stand when close to the requested position beside a stopped leader. `tools/walkabout.gd:412–455` resets the 6 s history for several intentional waits but misses these. Even taking all seven seated-leader cases and the three talk cases out of 17 would leave seven flags against a limit of six. A test-only change handling conversation cannot clear the whole problem. Trace whether movement is actually requested, whether the leader is waiting and whether the follower gets going again. Keep a blocked follower who cannot reach a moving friend as a failure. Do not exempt every companion or every trip to a seat.

## Cost sample

Host-only test city. Asked for 10 traffic vehicles. Raised the pedestrian setting in one run. After filling and settling, sampled 12 wall-clock seconds each. Values are physics engine plus physics scripts for the **whole host**, divided by recorded physics steps. The last column uses frames that held exactly one step. Actual counts are the ambient walkers sampled once per second, excluding separately managed riders. They are not a count of every NPC.

| Asked | Observed | Steps | Mean ms/step | Single-step frames | 95th percentile ms |
|---:|---:|---:|---:|---:|---:|
| 30 | 21–24 | 300 | 4.818 | 300 | 6.36 |
| 60 | 51 | 521 | 12.466 | 483 | 22.81 |
| 120 | 112–113 | 281 | 8.645 | 281 | 10.67 |

The middle run exceeded the project's 10 ms mean target. The figures vary out of order and include different numbers of steps. They do not isolate the cost of Living Street, measure rendered FPS or show that 120 is cheaper. The first two counts fall short of 90% of the requested number if only walkers count. The custom capacity branch does not run the sweep's crowd assertions. Its final PASS string is not a capacity verdict. No grounds here to raise the population limit.

## Reproduction

In a diagnostic clone put the two blocks in `staging/chatgpt/street_trials/Walk.tscn` and `Walk.gd`. Run the normal load separately first. Use the two commands separately with 265 s and 235 s time limits. They took 168.53 s and 141.21 s. Read the printed failures even if the tool exits 0.

```
godot --headless --path . res://staging/chatgpt/street_trials/Walk.tscn -- --port=26873 --host --seed=17
godot --headless --path . res://staging/chatgpt/street_trials/Walk.tscn -- --port=26873 --host --capacity --seed=17
```

```ini
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/street_trials/Walk.gd" id="2"]
[node name="Main" instance=ExtResource("1")]
[node name="Street" type="Node" parent="."]
script = ExtResource("2")
```

```gdscript
extends "res://tools/walkabout.gd"
const Weather := preload("res://core/weather.gd")
const Seats := preload("res://core/seats.gd")
var track := {}
var lost := {}
var distances := {}
var worst := {}
var observed := {}
var why_far := {}
var walk_looks := 0
var far_looks := 0
var sat := {}
var seen := {}
var leave_wet := {}
var wet_people := {}
var start_at := 0.0

func _ready() -> void:
	call_deferred("_begin_trial")

func _begin_trial() -> void:
	var parent := get_parent()
	while not parent.in_game or parent.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value(Weather.RULE,true)
	Rules.set_value(Weather.HOLD,Weather.hold_number("clear"))
	print("STREET seating=",Seats.people_conf().sits)
	await run(parent)

func _state(n: Node) -> String:
	if n.sitting:
		return "seated"
	if n.sit_first:
		return "bus_preference"
	if n.aboard != "":
		return "rider"
	if n.talking > 0.0:
		return "talking"
	if is_instance_valid(n.party_leader):
		var lead: Node = n.party_leader
		if lead.talking > 0.0:
			return "listening" if n.pose=="talk" else "leader_talking"
		if lead.sitting:
			return "leader_seated"
		if lead.arrived or lead.at_kerb() or lead.cover!=null or _errand_wait(lead):
			return "leader_wait"
		return "following"
	if n.cover != null:
		return "under_cover" if n.sheltered>0.0 and Vector2(n.cover.x-n.global_position.x,n.cover.z-n.global_position.z).length()<0.46 else "going_to_cover"
	if n.seat != "":
		return "going_to_seat"
	if n.at_kerb():
		return "kerb"
	if n._stop_left>0:
		return "manner"
	if not n.errand.is_empty():
		return "errand"
	if n.arrived:
		return "arrived"
	if n._back_to!=null:
		return "back"
	return "walk"

func _why_stuck(n:Node) -> String:
	var lead = n.party_leader
	var extra := " focus=%s talk=%.1f seat=%s pose=%s stuck=%.1f friends=%.1f" % [_state(n), n.talking, n.seat, n.pose, n._stuck,n._party_stuck]
	if is_instance_valid(lead):
		extra += " lead=%s distance=%.2f talk=%.1f" % [lead.name,n.global_position.distance_to(lead.global_position),lead.talking]
	return super._why_stuck(n)+extra

func _look() -> void:
	await super._look()
	for n in _on_foot():
		var id: int = n.get_instance_id()
		var state := _state(n)
		observed[id]=true
		if n.sitting and n.aboard=="":
			sat[id]=str(n.seat)
		if n.stood_for=="rain":
			leave_wet[id]=true
		if n.cover!=null:
			wet_people[id]=true
		if n.stats_lost>0:
			lost[id]=true
		if is_instance_valid(n.party_leader):
			var lead = n.party_leader
			var gap := Vector2(n.global_position.x-lead.global_position.x,n.global_position.z-lead.global_position.z).length()
			walk_looks+=1
			distances[id]=true
			if gap>2.5:
				far_looks+=1
				var reason := _state(lead)+"-"+state
				why_far[reason]=int(why_far.get(reason,0))+1
				if gap>float(worst.get(id,2.5))+2.0:
					worst[id]=gap
					print("FAR %.1f %s gap %.1f %s lead=%s %s" % [t-start_at,n.name,gap,reason,lead.name,super._why_stuck(n)])
		if stuck_ones.has(n) and not track.has(id):
			track[id]=[state,n.walked,t,n.name]
		if track.has(id) and not seen.has(id) and n.walked-float(track[id][1])>1.0:
			seen[id]=true
			print("RESUMED %s %s after %.1fs" % [n.name,track[id][0],t-float(track[id][2])])

func _summary(tag:String) -> void:
	var reasons := {}
	for id in track:
		var why: String = track[id][0]
		reasons[why]=int(reasons.get(why,0))+1
	print("STREET %s failures=%d observed=%d active=%d stuck=%d recovered=%d reasons=%s" % [tag,failed,observed.size(),marks.size(),track.size(),seen.size(),reasons])
	print("STREET %s outside2.5=%d/%d followers=%d lost=%d far=%s seated=%d stood_rain=%d cover=%d" % [tag,far_looks,walk_looks,distances.size(),lost.size(),why_far,sat.size(),leave_wet.size(),wet_people.size()])

func _audit() -> void:
	if "--capacity" in OS.get_cmdline_user_args():
		await _cost()
		return
	var me: Node3D = main.local_player()
	var want := int(Rules.get_value("base:pedestrians",60))
	await _fill(want,30.0)
	var origin0: Vector3 = me.global_position
	var to: Vector3 = main.ground(origin0 + Vector3(70,0,0)) + Vector3.UP
	for tag in ["clear","rain"]:
		if tag=="rain":
			Rules.set_value(Weather.HOLD,Weather.hold_number(tag))
			_reset_marks()
			for group in [track,lost,distances,worst,observed,why_far,sat,seen,leave_wet,wet_people]:
				group.clear()
			walk_looks=0
			far_looks=0
		start_at=t
		while t-start_at<40.0:
			me.global_position=origin0.lerp(to,pingpong((t-start_at)/20.0,1.0))
			me.rotation.y=atan2(-(to-origin0).x,-(to-origin0).z) if t-start_at<20.0 else atan2(-(origin0-to).x,-(origin0-to).z)
			await _look()
		_report_walk("on a walk")
		_summary(tag)
	Rules.set_value(Weather.HOLD,Weather.hold_number("clear"))
	for i in 20:
		await _look()
	_summary("recovery")
	print("STREET sample ended. Only the walking phase was exercised.")

func _cost() -> void:
	Rules.set_value("base:traffic",10)
	var meter: Node = FrameMarks.new()
	add_child(meter)
	for target in [30,60,120]:
		Rules.set_value("base:pedestrians",target)
		await _fill(target,22.0)
		await _wait(5.0)
		var total := 0.0
		var nsteps := 0
		var one: Array = []
		var counts0: Array = []
		var sat0 := 0
		var began := Time.get_ticks_msec()
		var prev := -1
		while Time.get_ticks_msec()-began<12000:
			await get_tree().process_frame
			if meter.frames.is_empty():
				continue
			var f: Dictionary=meter.frames[-1]
			var steps := int(f.get("steps",0))
			if steps>0:
				var phys := float(f.get("physics_engine",0.0))+float(f.get("physics_scripts",0.0))
				total+=phys
				nsteps+=steps
				if steps==1:
					one.append(phys)
			var second := int((Time.get_ticks_msec()-began)/1000.0)
			if second!=prev:
				prev=second
				counts0.append(ambient.walkers.size())
				sat0=maxi(sat0,_on_foot().filter(func(o): return o.sitting and o.aboard=="").size())
		one.sort()
		print("STREET capacity want=%d actual=%d..%d steps=%d mean=%.3fms one=%d p95=%.2fms peak_sitting=%d" % [target,counts0.min(),counts0.max(),nsteps,total/maxi(1,nsteps),one.size(),one[int(0.95*one.size())] if one.size()>0 else -1,sat0])
```
