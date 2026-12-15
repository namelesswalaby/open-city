# How often can you spot friends in the capital?

**Item 525, 14 December 2026.** Walaby found a pair after waiting. They spoke to him, separated during the interruption and caught up. Preserve the reunion. We did not identify which line they used or time the gap. An automated proximity check alone would miss that success.

## What the street sample saw

One host on `77fced67`, Living Street 0.2, 7 mods, clear weather, normal pedestrian rule 60, `base:region`. Stood by the shops at x −62, z −138, near the reported blocks. This is a different corner from the later start by the Circle and from the hitch at −39.5, −167. The game reports a target of 18 at lunch and 15 at 18:00. Six of those places were used by the bus service at the end of lunch. The clock was set directly, then the player was moved away and back to sample fresh arrivals.

| Window | Seconds | Distinct walkers sampled | Distinct followers | Moving together, follower-seconds | Of those, nearby and unobstructed | Longest nearby stretch |
|---|---:|---:|---:|---:|---:|---:|
| 13:00 | 35 | 15 | 4 | 131 | 0 | 0 s |
| 18:00, stayed put | 55 | 17 | 5 | 46 | 9 | 6 s |
| 18:00, came back | 55 | 10 | 3 | 75 | 0 | 0 s |

**One short opportunity in this sample.** A follower and leader within 2.5 m, both moving at least 0.4 m in the last sample interval with directions within about 41 degrees, and both within 30 m of the player without a static obstruction on either ray. Counted once per follower per second. One stretch lasted at least three samples. This looks in all directions, ignores dynamic occluders and does not judge animation, eye contact, appearance or recognition. A trio can count twice. One run cannot establish odds for other corners or seeds.

`mods/base/districts/downtown.json` sets walkers to 0.3. `mods/base/scripts/ambient.gd` in `_keep_population` applies district and hour, then subtracts bus use. In `_party_mates` the 0.55 evening chance only applies for a new resident with space for company. `people.gd:party_for` still needs an available acquaintance. `tools/together.gd` forces 1.0 to exercise the mechanics. That check answers a different question. No population or companion setting changed here.

## Repeat

In a diagnostic clone save the two blocks as `staging/chatgpt/street_trials/Capital.tscn` and `Capital.gd`. Run a separate host load first. It printed `LOAD fixed=311 roaming=77`. Run the sample with a 485 second limit. This one took 211.82 s including startup. The seed switch is recorded for repeatability, not a promise of identical physics timing.

```
godot --headless --path . res://staging/chatgpt/street_trials/Capital.tscn -- --port=26873 --host --map=base:region --seed=17
STREET setup base:region rule=60 override=-1.0
STREET lunch sec=35 seen=15 prior=0 new=15 near=1 groupsAdded=0 followers=4 links=140 walking=131 nearWalking=0 longest=0s runs3=0
STREET wait sec=55 seen=17 prior=9 new=8 near=3 groupsAdded=2 followers=5 links=64 walking=46 nearWalking=9 longest=6s runs3=1
STREET arrive sec=55 seen=10 prior=0 new=10 near=1 groupsAdded=0 followers=3 links=165 walking=75 nearWalking=0 longest=0s runs3=0
```

```ini
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/street_trials/Capital.gd" id="2"]
[node name="Main" instance=ExtResource("1")]
[node name="Street" type="Node" parent="."]
script = ExtResource("2")
```

```gdscript
extends Node
const Weather := preload("res://core/weather.gd")
var main: Node
var ambient: Node
var me: Node3D
var spot := Vector3(-62,0,-138)
var prior := {}

func _ready() -> void:
	call_deferred("_begin")

func _begin() -> void:
	main=get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	ambient=Hooks.get_node("base_ambient")
	me=main.local_player()
	Rules.set_value(Weather.RULE,true)
	Rules.set_value(Weather.HOLD,Weather.hold_number("clear"))
	Rules.set_value("base:time_of_day",13.0)
	print("STREET setup ",main.map_id," rule=",Rules.get_value("base:pedestrians",60)," override=",ambient.together_force)
	await _place(spot)
	await _sample("lunch",35)
	Rules.set_value("base:time_of_day",18.0)
	await _sample("wait",55)
	await _place(Vector3(238,0,-438))
	await _place(spot)
	await _sample("arrive",55)
	get_tree().quit()

func _place(v:Vector3) -> void:
	me.global_position=main.ground(v)+Vector3.UP
	me.rotation.y=PI
	main.city.refresh()
	await get_tree().create_timer(7.0).timeout
	prior.clear()

func _clear(n:Node3D) -> bool:
	if me.global_position.distance_to(n.global_position)>30.0:
		return false
	var q:=PhysicsRayQueryParameters3D.create(me.global_position+Vector3.UP*0.65,n.global_position+Vector3.UP*0.4)
	q.exclude=[me.get_rid()]
	var hit:=me.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)

func _sample(tag:String,seconds:int) -> void:
	var previous := {}
	var unique := {}
	var near := {}
	var seen := {}
	var streak := {}
	var total := 0
	var high := 0
	var moving := 0
	var close := 0
	var legs := 0
	var spawned := 0
	var from_before := 0
	var initial := int(ambient.stats.get("parties_put",0))
	for s in seconds:
		await get_tree().create_timer(1.0).timeout
		var now := {}
		var speed := {}
		var next := {}
		var pairs := 0
		var nearby := 0
		for w in ambient.walkers:
			if not is_instance_valid(w["node"]):
				continue
			var n:Node3D=w["node"]
			var id:=n.get_instance_id()
			var p:=Vector2(n.global_position.x,n.global_position.z)
			now[id]=p
			if previous.has(id):
				speed[id]=p-previous[id]
			unique[id]=true
			if _clear(n):
				near[id]=true
				nearby+=1
		for w in ambient.walkers:
			var n:Node=w["node"]
			if not is_instance_valid(n) or not is_instance_valid(n.party_leader):
				continue
			var a:=n.get_instance_id()
			var b:int=n.party_leader.get_instance_id()
			if not now.has(b):
				continue
			pairs+=1
			seen[a]=true
			var d:Vector2=now[a]-now[b]
			if d.length()>2.5 or not speed.has(a) or not speed.has(b):
				continue
			var v:Vector2=speed[a]
			var u:Vector2=speed[b]
			if minf(u.length(),v.length())<0.4 or u.normalized().dot(v.normalized())<0.75:
				continue
			moving+=1
			if not (_clear(n) and _clear(n.party_leader)):
				continue
			close+=1
			next[a]=int(streak.get(a,0))+1
			high=maxi(high,next[a])
			if next[a]==3:
				legs+=1
		total+=pairs
		if s in [0,10,seconds-1]:
			print("CAP %s %ds at=%s hour=%.2f share=%.3f wanted=%d carried=%d walkers=%d visible30=%d followers=%d groupsCreated=%d" % [tag,s+1,me.global_position,Rules.get_value("base:time_of_day",0.0),ambient.together_share(),ambient.stats.get("people_wanted",-1),ambient._carried(),now.size(),nearby,pairs,ambient.stats.get("parties_put",0)])
		previous=now
		streak=next
	for i in unique:
		if prior.has(i): from_before+=1
		else: spawned+=1
	prior=previous
	print("STREET %s sec=%d seen=%d prior=%d new=%d near=%d groupsAdded=%d followers=%d links=%d walking=%d nearWalking=%d longest=%ds runs3=%d"%[tag,seconds,unique.size(),from_before,spawned,near.size(),int(ambient.stats.get("parties_put",0))-initial,seen.size(),total,moving,close,high,legs])
```
