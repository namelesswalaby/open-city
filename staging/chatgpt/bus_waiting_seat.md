# When does a rider stop looking for a bus seat?

**Item 523.** A passenger with zero ordinary willingness to sit was still using the waiting preference at 03:00 after getting off. At a different bench the real seat chooser offered them a place. This is separate from the side test's two-stop destination problem.

## Observed and proposed

The first failing run on `77fced67` exited 1 in 20.25 seconds. Expected BOARD to pass with the flag off after boarding. The controlled check supplies one waiting resident at a real shelter and calls the bus's actual door, board and alight methods. It moves the rider to another bench for the final choice. It does not test a driven route, pathfinding to the door, or a guest.

```
STREET shelter=s:0,0,6:0 waited=true sat=s:0,0,6:1 at 03:00 flag=true
STREET doors open freed=true waiting flag=true
STREET boarded=true alighted=true still waiting=true another seat at 03:00=p:bench25:1
BOARD: FAIL (shelter, boarding and return to ordinary hours)
```

`mods/base/scripts/buses.gd:705–706` sets `sit_first` in `_put_waiting` (introduced in `9e4c3cb4`). The flag survives removal from the waiting list. `core/seats.gd:659–664` raises willingness and bypasses hours for someone still marked waiting. No earlier passing run of this diagnostic is known.

Tested only in the private clone at `629d9a15`. The bus, person and seat code was unchanged between those two commits. In `_open` at the loop over `s["waiting"]`, clear the waiting preference for each valid person as the bus takes over, including anyone handed back to the street. Leave the existing hand-back branch in place.

```gdscript
	for n in s["waiting"]:
		if is_instance_valid(n):
			n.sit_first = false
		if is_instance_valid(n) and not coming.has(n):
			_hand_back(ambient, n)
```

With this change the independent load printed `LOAD fixed=311 roaming=77`, exit 0. The same diagnostic exited 0 in 19.58 s. Restored the original file afterwards.

```
STREET shelter=s:0,0,6:0 waited=true sat=s:0,0,6:1 at 03:00 flag=true
STREET doors open freed=true waiting flag=false
STREET boarded=true alighted=true still waiting=false another seat at 03:00=
BOARD: PASS (shelter, boarding and return to ordinary hours)
```

## Repeat

Save the blocks as `staging/chatgpt/street_trials/Board.tscn` and `Board.gd` in a diagnostic clone. Run the load separately. Give this 120 seconds. Test the original and the change. Check the door still releases the shelter seat. A normal daytime choice must still work for a willing walker. Do not extend the exemption to other seating rules.

```
godot --headless --path . res://staging/chatgpt/street_trials/Board.tscn -- --port=26873 --host --seed=17
```

```ini
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/street_trials/Board.gd" id="2"]
[node name="Main" instance=ExtResource("1")]
[node name="Street" type="Node" parent="."]
script = ExtResource("2")
```

```gdscript
extends "res://tools/sit_people.gd"
const Weather := preload("res://core/weather.gd")

func _ready() -> void:
	call_deferred("_board_trial")

func _board_trial() -> void:
	main=get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	seats=main.seats
	var transit: Node = Hooks.get_node("base_buses")
	var ambient: Node = Hooks.get_node("base_ambient")
	Rules.set_value("base:police",0)
	Rules.set_value("base:pedestrians",0)
	Rules.set_value("base:traffic",0)
	Rules.set_value("base:buses",0)
	Rules.set_value("base:time_of_day",3.0)
	Rules.set_value(Weather.HOLD,Weather.hold_number("clear"))
	var me: Node3D = main.local_player()
	var s: Array = main.map.get("spawn",[0,1,6])
	var spawn := Vector3(float(s[0]),float(s[1]),float(s[2]))
	var shelter := str(_thing_near(spawn,"base:bus_shelter",1,8)[0])
	if shelter=="":
		print("BOARD: FAIL (no shelter)")
		get_tree().quit(1)
		return
	me.global_position=_before(shelter,9.0)
	await _wait(3.5)
	var sx: Transform3D = seats.place(shelter)
	var at := sx.origin - sx.basis.z*2.0
	var w := _person(at,sx.basis.x*0.3,1200000004,0.9,{"sits":0.0})
	w.sit_first=true
	await _until(func(): return w.sitting,10.0)
	var was_seated: bool=w.sitting and str(w.seat).begins_with(shelter.get_slice(":",0)+":"+shelter.get_slice(":",1)+":")
	print("STREET shelter=",shelter," waited=",was_seated," sat=",w.seat," at 03:00 flag=",w.sit_first)
	var at_bus := at-sx.basis.z*4.0
	var bus: Node3D = main.spawn_entity({"id":"base:bus","xform":Transform3D(Basis(),main.city.ground(Vector3(at_bus.x,0,at_bus.z))+Vector3.UP*1.6),"transient":true})
	var c := {"node":bus,"door":bus.entrances[0],"dwell":5.0,"riders":[],"boarding":[],"route":{"def":{"off_after":[1,1]}}}
	var origin_stop := {"waiting":[w],"filled":true}
	transit._open(main,ambient,c,origin_stop)
	var rose: bool=not w.sitting and w.stood_for=="bus" and Seats.seat_of_person(str(w.name))=="" and c.boarding.has(w)
	print("STREET doors open freed=",rose," waiting flag=",w.sit_first)
	c.boarding.erase(w)
	transit._board(ambient,c,w)
	var boarded: bool=w.aboard==str(bus.name) and c.riders.size()==1
	transit._open(main,ambient,c,{"waiting":[],"filled":true})
	var returned: bool=w.aboard=="" and c.riders.is_empty() and int(c["off_here"])==1 and w.path.size()==2
	var sticky: bool=w.sit_first
	var same: Node3D=main.local_player()
	var site: Vector3 = same.global_position
	var spare: Node3D = main.spawn_entity({"id":"base:bench","xform":Transform3D(Basis(),site+Vector3.UP*1.3+Vector3.RIGHT*3.0)})
	w.global_position=spare.global_position+Vector3.FORWARD
	var preference: String=seats.choose_for(w)
	print("STREET boarded=",boarded," alighted=",returned," still waiting=",sticky," another seat at 03:00=",preference)
	var ok := was_seated and rose and boarded and returned and not sticky and preference==""
	print("BOARD: %s (shelter, boarding and return to ordinary hours)" % ["PASS" if ok else "FAIL"])
	get_tree().quit(0 if ok else 1)
```
