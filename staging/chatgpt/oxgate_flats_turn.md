# Oxgate | Do drivers turn from Water into Kiln?

**Yes, from both directions.** In a 180-second observation five different cars coming along Water drove at least 20 m east into Kiln. Four came from the south, one from the north. The first confirmed turn was 65.8 seconds into the watch. A quick look can easily miss it.

**Scope.** Host only, two built blocks at `24f68c80`. This test does not show a guest's view, how a turn looks at street level, or what happens after more streets go in. The traffic tool disables police and pedestrians, sets 13:00, asks for 16 cars and lets the roads fill for 8 s (`tools/traffic.gd:65–88`). No traffic or map change proposed.

## Evidence

A separate local clone, headless, one run. Import completed. The standalone load check printed `LOAD fixed=311 roaming=77 (walkers 61, cars 16, other 0) players=1`, no errors, exit 0. The traffic run had a 360 s wall limit and exited 0.

```text
TRAFFIC watched 71 cars for 180 s at (-8000, 8900); 68 got up to speed on a clear road
TRAFFIC: PASS
OXSUMMARY water=50 local=61 kilnMid=28 through=13 choseTurn=5 madeTurn=5
```

The observer excludes buses. The first three numbers count distinct cars with a Water leg, with a local leg on either block, or seen in the middle 60 m of Kiln's first block. The sets overlap. The last three count transitions, not spawns. At the Water/Kiln junction 13 continued along Water, 5 took the east leg and all 5 crossed x −8030 heading east within 7 m of Kiln's centre line z 8850.

| Seconds | Approach | x | z |
|---:|---|---:|---:|
| 65.8 | South | −8029.966 | 8852.743 |
| 99.3 | North | −8029.976 | 8852.854 |
| 120.2 | South | −8029.997 | 8852.760 |
| 134.8 | South | −8029.998 | 8853.342 |
| 175.0 | South | −8029.994 | 8853.639 |

`mods/base/scripts/ambient.gd:47,1739–1759,1779–1789` gives the onward leg on the same way weight 3 and the turn weight 1. The live choices from both approaches were straight and east. Five of 18 transitions is consistent with a one-in-four choice. It is a single sample. Lines 1109–1113 advance the route near the junction, so a route transition alone would be insufficient evidence.

## Reproduce

Use a disposable clone with imports ready and the normal process and load checks. The stock command alone prints the traffic verdict but no individual turns. For the extra measurements put these two temporary files under `staging/chatgpt/` in that clone. The observer reads the stock traffic tool and the [road section](oxgate_mile_roads.md). It does not seed traffic, change a route or write to the project.

```sh
godot --headless --path . res://staging/chatgpt/KilnObserve.tscn -- --host --map=base:region --traffic --at=-8000,8900 --cars=16 --for=180 --port=26871
```

`KilnObserve.tscn`

```ini
[gd_scene load_steps=3 format=3]

[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/KilnObserve.gd" id="2"]

[node name="Main" instance=ExtResource("1")]

[node name="Observer" type="Node" parent="."]
script = ExtResource("2")
```

`KilnObserve.gd`

```gdscript
extends Node

const K := Vector2i(-80,89)
const E := Vector2i(-79,89)
const S := Vector2i(-80,90)
var main
var watch
var old := {}
var pending := {}
var residents := {}
var on_kiln := {}
var water := {}
var chosen := 0
var turns := 0
var passing := 0
var started := false

func _physics_process(_dt):
	if watch == null:
		main = get_parent()
		for n in main.get_children():
			if n.get_script() != null and n.get_script().resource_path == "res://tools/traffic.gd":
				watch = n
		return
	if not watch.watching:
		return
	if not started:
		started = true
		var city = main.city
		var way = city.way_of(K,S)
		print("OXWAY name=",way.name," lanes=",way.lanes," width=",way.width," outside=",city.ways.outside(way.kind)," map=",main.map_id," player=",main.local_player().global_position)
		for k in [K,Vector2i(-81,89)]:
			var m = city._ground_look(k,city.cell_at(k).block)
			print("OXGROUND cell=",k," ring=",m.ring," roadHalf=",m.road_half," lotHalf=",m.lot_half," sides=",m.sides)
		for dx in [3.49,3.51,3.79,3.81,7.1,10.9]:
			print("OXSECTION dx=",dx," part=",city.ways.paved_at(-8050.0+dx,8900.0).get("part","off"))
		for a in [K+Vector2i.UP,S]:
			print("OXOPTIONS from=",a," options=",watch.ambient._choices(city,a,K))
	for c in watch.ambient.cars:
		if not is_instance_valid(c.node) or c.has("bus"):
			continue
		var id = c.node.get_instance_id()
		var p = c.node.global_position
		var a = c.a
		var b = c.b
		var pair = [a,b]
		if a.x == K.x and b.x == K.x:
			water[id] = true
		if a.x >= -80 and b.x >= -80 and a.x <= -78 and b.x <= -78 and a.y in [89,90] and b.y in [89,90] and (a.x != -80 or b.x != -80):
			residents[id] = true
		if a.y == 89 and b.y == 89 and absf(p.z-8850) < 7 and -8030 < p.x and p.x < -7970:
			on_kiln[id] = true
		if old.get(id,[]) != pair:
			pending.erase(id)
			if old.has(id) and old[id][1] == K and old[id][0] in [K+Vector2i.UP,S] and a == K:
				if b == E:
					chosen += 1
					pending[id] = old[id][0]
				elif b.x == K.x:
					passing += 1
			old[id] = pair
		if pending.has(id) and a == K and b == E and c.get("came") == pending[id] and -8030 < p.x and p.x < -7970 and absf(p.z-8850)<7 and c.node.linear_velocity.x>0:
			print("OXTURN from=",pending[id]," at=",snappedf(watch.clock,0.1)," id=",id," xz=",Vector2(p.x,p.z))
			pending.erase(id)
			turns += 1

func _exit_tree():
	if started:
		print("OXSUMMARY water=",water.size()," local=",residents.size()," kilnMid=",on_kiln.size()," through=",passing," choseTurn=",chosen," madeTurn=",turns)
```
