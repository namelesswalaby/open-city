# Living Street 0.1 | Does a player's bench work for a walker and a guest?

**Yes in a controlled scene.** The menu created a movable bench. A willing pedestrian used it, a guest saw the sitting pose, rain cleared the seat and the walker resumed walking. This measures whether the interaction works once a willing walker arrives. It cannot tell how often people stop in street play, or how natural they look.

## What ran

Godot 4.7.2 headless. Diagnostic clone at `3fcba2de`. The paired run took 44.27 s, using the two JSON files in `0ef80dbc` extracted to a separate mod root. The normal single-player run took 29.43 s using the same two files under `mods/living_street/` as in `30c96141`. Each load printed `LOAD fixed=311 roaming=77` and both routes loaded 7 mods with 0 refused. No release build was made for this.

| Observation | Single player | Host with local guest |
|---|---:|---:|
| Willingness drawn for selected walker | 0.6314 | 0.1471 |
| Seated position error on host | 0.00 m | 0.00 m |
| Reason for standing | rain | rain |
| Distance walked in next 5 s after clearing sky | 8.28 m | 8.17 m |

The host selected a pedestrian number whose ordinary draw accepted a seat. It used the menu handler with traffic and ambient walkers turned off so no other walker or car could intervene. The guest required a seat assignment on a loose object, the seated flag, pose and position within 0.10 m of the host. After rain it required no seat, no seated flag or sitting pose and local rain of at least 0.3. Both checks were true on the first sample **after** the host asked. That interval is not network latency. This was a local pair, not the outstanding test on two machines.

```text
STREET guest sit true after 0.01666666666667
STREET guest rise true after 0.01666666666667
STREET rain stood=true reason=rain rain=0.7 released=true
STREET: PASS (seat, rain and recovery)
```

## Delivery

The Windows updater reported the previous commit `9573d96` before the change. After relaunch, it put seven files in place at `1ae091b`, prepared the game in 14.0 seconds and restarted it. The new game reported `Mods: 7 loaded, 68 spawnable things, 3 maps, 0 refused`. Walaby confirmed the listing. A visible version number of 0.697 alone does not distinguish those two builds.

## Reproduce in an isolated clone

Use the normal data files from `30c96141`. Save these two diagnostic files under `staging/chatgpt/street_trials/`. Run from the project root after its load check. Give single player 135 seconds and the pair 200 seconds. For a negative control on an isolated copy, withhold Living Street and expect `STREET: FAIL (settings)`. Keep the original game closed while testing.

```sh
godot --headless --path . res://staging/chatgpt/street_trials/Trial.tscn -- --port=26873 --host --solo
godot --headless --path . res://staging/chatgpt/street_trials/Trial.tscn -- --port=26873 --host --paired
# Start in a second terminal a couple of seconds after the paired host.
godot --headless --path . res://staging/chatgpt/street_trials/Trial.tscn -- --port=26873 --join=127.0.0.1 --player-secret=street-trial-guest
```

### Trial.tscn

```ini
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/street_trials/Probe.gd" id="2"]
[node name="Main" instance=ExtResource("1")]
[node name="Street" type="Node" parent="."]
script = ExtResource("2")
```

### Probe.gd

```gdscript
extends "res://tools/sit_people.gd"

const Weather := preload("res://core/weather.gd")

func _ready() -> void:
	call_deferred("_trial")

func _trial() -> void:
	main = get_parent()
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	seats = main.seats
	if not multiplayer.is_server():
		await _observe()
		return
	var paired := "--paired" in OS.get_cmdline_user_args()
	var c := Seats.people_conf()
	print("STREET config ", c.sits, " waiting=", c.waiting)
	if not c.sits is Array or c.waiting != 1.0:
		_endcase(false, "settings")
		return
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value(Weather.RULE, true)
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	var me: CharacterBody3D = main.local_player()
	me.global_position = main.ground(Vector3(50,2,54)) + Vector3.UP * 0.3
	me.rotation.y = 0.0
	await _wait(4.0)
	if paired:
		await _until(func(): return main.players.get_child_count() > 1, 35.0)
		await _wait(2.0)
	main._spawn_from_menu("base:bench")
	await _wait(3.5)
	var bench: Node3D
	for obj in main.entities.get_children():
		if str(obj.get("def_id")) == "base:bench" and obj.has_meta("spawned_by"):
			bench = obj
			break
	if bench == null:
		_endcase(false, "menu spawn")
		return
	var s := "p:%s:0" % bench.name
	var xf = seats.place(s)
	print("STREET menu ",s," ",bench.global_position," speed ",bench.linear_velocity.length())
	if xf == null:
		_endcase(false, "seat data")
		return
	var ax: Transform3D = xf
	var pick := 1200000001
	while pick < 1200000200:
		var score := lerpf(float(c.sits[0]),float(c.sits[1]),(Figure_number(pick,"sits") % 1000)/999.0)
		if Figure_number(pick,"sit "+s) % 1000 < int(score*1000.0):
			break
		pick += 1
	var x: Node = _person(ax.origin - ax.basis.z*1.6, ax.basis.x, pick, 0.9)
	await _until(func(): return x.sitting, 12.0)
	await _wait(1.0)
	var ok: bool = x.sitting and str(x.seat).begins_with("p:%s:" % bench.name) and Seats.seat_of_person(str(x.name)) == str(x.seat) and _off(x)<0.10
	print("STREET dry on loose bench=",ok," pick=",pick," sits=",x.sits," seat=",x.seat," dist=",_off(x)," reason=",x.stood_for," at=",x.global_position)
	if not ok:
		_endcase(false,"sit")
		return
	if paired:
		var guest = await _step("sit",{"who":[str(x.name)],"at":[x.global_position]})
		print("STREET guest sit ",guest)
		ok = ok and guest != null and guest.ok
	Rules.set_value(Weather.HOLD, Weather.hold_number("rain"))
	await _until(func(): return not x.sitting, 6.0)
	var up: bool = not x.sitting and x.stood_for=="rain" and Seats.seat_of_person(str(x.name))==""
	print("STREET rain stood=",up," reason=",x.stood_for," rain=",Weather.now().get("rain")," released=",Seats.seat_of_person(str(x.name))=="")
	if paired:
		var guest = await _step("rise",{"who":[str(x.name)],"at":[x.global_position]})
		print("STREET guest rise ",guest)
		ok = ok and guest != null and guest.ok
	Rules.set_value(Weather.HOLD, Weather.hold_number("clear"))
	var old: float = x.walked
	await _wait(5.0)
	print("STREET next 5s walked=",x.walked-old)
	if paired:
		Net.share("sitpeoplecheck",{"n":3,"step":"done"})
		await _wait(0.5)
	_endcase(ok and up and x.walked-old>1.0,"seat, rain and recovery")

func _endcase(ok:bool,why:String) -> void:
	print("STREET: %s (%s)" % ["PASS" if ok else "FAIL",why])
	get_tree().quit(0 if ok else 1)

func _observe() -> void:
	var me: Node3D = main.local_player()
	me.global_position = main.ground(Vector3(54,2,54)) + Vector3.UP
	var done := 0
	while true:
		await get_tree().physics_frame
		var st: Dictionary = Net.shared.get("sitpeoplecheck",{})
		if st.is_empty() or int(st.get("n",0)) <= done:
			continue
		done = int(st.n)
		if st.step=="done":
			get_tree().quit()
			return
		var who := str(st.who[0])
		var ok := false
		var elapsed := 0.0
		while elapsed<3.0 and not ok:
			await get_tree().physics_frame
			elapsed+=get_physics_process_delta_time()
			var p: Node3D = main.entities.get_node_or_null(NodePath(who))
			if p == null or p.figure==null:
				continue
			var on: String = Seats.seat_of_person(who)
			if st.step=="sit":
				ok = on.begins_with("p:") and p.sitting and p.figure.pose=="sit" and p.global_position.distance_to(st.at[0])<0.1
			else:
				ok = on=="" and not p.sitting and p.figure.pose!="sit" and float(Weather.now().get("rain",0.0))>=0.3
		print("STREET guest ",st.step," ",ok," after ",elapsed)
		guest_says.rpc_id(1,str(st.step),{"ok":ok,"s":elapsed})
```

Next — follow ordinary walkers in clear weather and rain to distinguish voluntary stops from jams.
