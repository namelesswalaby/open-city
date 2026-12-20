# Does a 2D grid beat strips in downtown traffic, and where does the handover time go? Item 654, Round 11

**Keep the simpler strips as the comparison for now.** On the same 23,060 calls, the grid visited 65.1% fewer candidates than the full scan. After rebuilding each index, the grid saved just 8.244 ms over strips across 1,319 physics steps (0.0063 ms/step). This one ordered comparison cannot establish a reliable speed difference between the two indexes. The 85–90% reduction in visits proposed in Round 11 did not occur on this route.

## Same inputs, same answer

Windows headless Godot 4.7.2 at 97e6e644e. This extends [the strip comparison](traffic_cost_654.md) with a third scan in the same decision. Only the original drove the cars. The moving leg began at 233 loaded squares, zero queued, after 16.3 s. The earlier run had a different queue at arrival and different traffic. Compare columns within this run.

| Moving leg | Full scan | X strips | X and Z cells |
| --- | ---: | ---: | ---: |
| Candidates visited | 695,025 | 424,997 | 242,291 |
| Lookup and blocker, ms | 1,063.033 | 900.974 | 836.708 |
| Extra index build, ms | 0 | 38.294 | 94.316 |
| Total, ms | 1,063.033 | 939.268 | 931.024 |
| Different answers vs full | 0 | 0 | 0 |

All three share the stopped list (119.835 ms). The scans ran in that order, so later scans may benefit from caching. There were no positive live hits. The independent straight-road fixture below exercised the real blocker with positive and negative coordinates, six directions, ties, clearance and height. The last count identifies winners outside the driver's own cell.

```text
CELLS654 cases=480 hits=240 mismatches=0 wrong=0 hits missed if neighbors omitted=120
```

The trial builds 77 m cells, appending each obstacle to its cell and eight neighbors in the source order. The driver looks in one cell. This keeps the 76 m rejection limit at `mods/base/scripts/ambient.gd:2303` and preserves the winner on ties. Reversing that procedure to concatenate nine unsorted lists on lookup could change a tie. Real moving wrecks, multiplayer and a replacement-only flight remain unchecked.

## Where the handover time went

Of 322.877 ms inside `_hand_over` across 42 calls, 277.257 ms (85.9%, 6.60 ms/call) was in the call to `far.hand_overs` including argument evaluation. Inside that, `core/far_crowd.gd:696` spent 179.344 ms in `_look_round` and line 702 spent 96.817 ms in `_place_cars`. These times overlap the outer total. The headless condition at line 695 forces the look. Compare a rendered run before changing that path. The old unaccounted remainder cannot be assigned retrospectively.

## Reproduce

In an imported disposable clone, save the two scripts below in order, then run each with fresh user and bake folders. The load and fixture had 180 s deadlines and the flight 420 s. Elapsed seconds were 23.89, 3.59 and 67.91. All exited zero. Load printed `LOAD fixed=311 roaming=77`. The flight warned about mega_mart paint slabs. It failed the unchanged 33 ms threshold with all three scans active. The moving leg averaged 18.8 ms over 1,181 frames, worst 191.7 ms. No production change was tested or made.

```text
godot --headless --path . -s .test/cellProbe654.gd -- --port=24975 --host --dump=8 --bake-dir=isolated-probe
godot --headless --path . -s .test/cellFixture654.gd -- --bake-dir=isolated-probe
godot --headless --path . -s .test/cellProbe654.gd -- --port=24976 --host --heliframes --heliframes-out=cellLive654 --heliframes-only=downtown --map=base:region --bake-dir=isolated-probe
HELIFRAMES: FAIL (55 frames over 33 ms in the flight, 151 over 25 ms; the SPIKE lines say what each held)
```

The expected verdict is HELIFRAMES: PASS. The [earlier report](traffic_cost_654.md) also failed. The first bad revision remains unknown. Read the JSON on the `DIAG654 31 at 46` line. Times are summed microseconds and missing counters mean zero. Compare blocker against paired + build and cells + cellBuild. Compare handFar with handoff. The probes rely on line numbers at this revision.

### .test/cellProbe654.gd

```gdscript
extends SceneTree
var cache := []
func _init() -> void:
	setup654.call_deferred()

func install(path: String, before: Dictionary, after: Dictionary, wrapped: Dictionary) -> bool:
	var lines := FileAccess.get_file_as_string(path).split("\n")
	var out := ""
	for i in lines.size():
		var n := i+1
		var line := lines[i]
		var indent := line.left(line.length()-line.lstrip("\t").length())
		if before.has(n):
			out += indent+before[n]+"\n"
		if wrapped.has(n):
			out += indent+"var stamp654_"+str(n)+" := Time.get_ticks_usec()\n"
		if path.ends_with("vehicle.gd") and n in [999,2037]:
			var method := "_process" if n==999 else "_physics_process"
			out += "func "+method+"(dt654: float) -> void:\n\tvar begin654 := Time.get_ticks_usec()\n\t"+method+"654(dt654)\n\tif has_meta(\"fleet654\"):\n\t\t_record654(\""+method+"\",Time.get_ticks_usec()-begin654)\n\n"
			line = line.replace(method+"(",method+"654(")
		out += line+"\n"
		if wrapped.has(n):
			out += indent+"_record654(\""+wrapped[n]+"\", Time.get_ticks_usec()-stamp654_"+str(n)+")\n"
		if after.has(n):
			out += indent+after[n]+"\n"
	out += "\nvar _d654: Dictionary = Engine.get_meta(\"fleet654\")\nfunc _record654(k: String, us: int) -> void:\n\t_d654[k] = int(_d654.get(k,0))+us\n\t_d654[k+\"_n\"] = int(_d654.get(k+\"_n\",0))+1\n\t_d654[k+\"_peak\"] = maxi(int(_d654.get(k+\"_peak\",0)),us)\n"
	if path.ends_with("ambient.gd"):
		out += "\n"+"func _wreck_bands(obstacles: Array) -> Dictionary:\n\tvar bands := {}\n\tfor o in obstacles:\n\t\tif not is_instance_valid(o):\n\t\t\tcontinue\n\t\tvar ix := floori(o.global_position.x / (WRECK_LOOK + 7.0))\n\t\tfor k in range(ix - 1, ix + 2):\n\t\t\tif not bands.has(k):\n\t\t\t\tbands[k] = []\n\t\t\tbands[k].append(o)\n\treturn bands"+"\n"
	if path.ends_with("ambient.gd"):
		out += "\nfunc _cell654(at: Vector3) -> Vector2i:\n\treturn Vector2i(floori(at.x / (WRECK_LOOK+7.0)),floori(at.z / (WRECK_LOOK+7.0)))\n\nfunc _cells654(obstacles: Array) -> Dictionary:\n\tvar grid := {}\n\tfor o in obstacles:\n\t\tif not is_instance_valid(o):\n\t\t\tcontinue\n\t\tvar src := _cell654(o.global_position)\n\t\tfor ix in range(src.x-1,src.x+2):\n\t\t\tfor iz in range(src.y-1,src.y+2):\n\t\t\t\tvar k := Vector2i(ix,iz)\n\t\t\t\tif not grid.has(k):\n\t\t\t\t\tgrid[k] = []\n\t\t\t\tgrid[k].append(o)\n\treturn grid\n"
		out = out.replace("for h: Array in far.hand_overs(anchors, main.radio.now(), going):","var t_far654 := Time.get_ticks_usec()\n\tvar far654: Array = far.hand_overs(anchors, main.radio.now(), going)\n\t_record654(\"handFar\",Time.get_ticks_usec()-t_far654)\n\tfor h: Array in far654:")
	var s := GDScript.new()
	s.source_code = out
	if s.reload()!=OK:
		print("DIAG654 failed ",path)
		return false
	s.take_over_path(path)
	cache.append(s)
	return true

func setup654() -> void:
	await process_frame
	await process_frame
	Engine.set_meta("fleet654",{})
	var hooks = root.get_node("Hooks")
	var before := {
		342:"_record654(\"fleet\",cars.size())",
		1060:"var bands654 := {}\n\tvar grid654 := {}",
		1090:"var t_think654 := Time.get_ticks_usec()",
		1091:"_record654(\"deferred\", Time.get_ticks_usec()-t_think654)",
		1092:"_record654(\"eligible\", Time.get_ticks_usec()-t_think654)",
		1193:"var find654 := Time.get_ticks_usec()",
		1200:"_record654(\"leader\", Time.get_ticks_usec()-find654)"}
	var after := {
		505:"_record654(\"gone\",Time.get_ticks_usec()-part_began)",
		576:"_record654(\"roads\",Time.get_ticks_usec()-part_began)",
		669:"node.set_meta(\"fleet654\",true)",
		2666:"node.set_meta(\"fleet654\",true)",
		1120:"var tb654 := Time.get_ticks_usec()\n\t\t\t\t\tbands654 = _wreck_bands(obstacles)\n\t\t\t\t\t_record654(\"build\",Time.get_ticks_usec()-tb654)\n\t\t\t\t\tvar tg654 := Time.get_ticks_usec()\n\t\t\t\t\tgrid654 = _cells654(obstacles)\n\t\t\t\t\t_record654(\"cellBuild\",Time.get_ticks_usec()-tg654)",
		1122:"var tq654 := Time.get_ticks_usec()\n\t\t\t\tvar nearby654: Array = bands654.get(floori(v.global_position.x / (WRECK_LOOK + 7.0)), [])\n\t\t\t\tvar paired654 := _blocker(c,v,from,dir,done,span.length(),nearby654,city)\n\t\t\t\t_record654(\"paired\",Time.get_ticks_usec()-tq654)\n\t\t\t\t_record654(\"fullN\",obstacles.size())\n\t\t\t\t_record654(\"smallN\",nearby654.size())\n\t\t\t\tif not block.is_empty(): _record654(\"hits\",1)\n\t\t\t\tif block != paired654: _record654(\"mismatch\",1)\n\t\t\t\tvar tc654 := Time.get_ticks_usec()\n\t\t\t\tvar cells654: Array = grid654.get(_cell654(v.global_position),[])\n\t\t\t\tvar check654 := _blocker(c,v,from,dir,done,span.length(),cells654,city)\n\t\t\t\t_record654(\"cells\",Time.get_ticks_usec()-tc654)\n\t\t\t\t_record654(\"cellN\",cells654.size())\n\t\t\t\tif block != check654: _record654(\"cellMismatch\",1)",
		675:"_record654(\"put\",Time.get_ticks_usec()-part_began)"}
	var timed := {342:"drive",343:"ghost",503:"retire",527:"retire",539:"retire",542:"road_segments",560:"retire",572:"retire",579:"handoff",650:"spawn",2645:"road_at",2659:"handoff_spawn",1120:"stopped",1122:"blocker",1184:"ahead",1302:"walker"}
	if not install("res://mods/base/scripts/ambient.gd",before,after,timed) or not install("res://core/vehicle.gd",{},{},{}):
		quit(2)
		return
	if not install("res://core/far_crowd.gd",{},{},{696:"look654",702:"place654"}):
		quit(6)
		return
	if not install("res://tools/heli_frames.gd",{512:"_d654.clear()",526:"print(\"DIAG654 \",name,\" \",JSON.stringify(_d654))"},{},{}):
		quit(3)
		return
	hooks.restart()
	await process_frame
	await process_frame
	if hooks.get_node("base_ambient").get_script()!=cache[0]:
		quit(4)
		return
	print("DIAG654 INSTALLED")
	if change_scene_to_file("res://core/main.tscn") != OK:
		quit(5)
		return
	await scene_changed
	print("DIAG654 vehicle ", current_scene.get_script().get_script_constant_map().get("Vehicle")==cache[1]," far ", current_scene.get_script().get_script_constant_map().get("FarCrowd")==cache[2])
```

### .test/cellFixture654.gd

```gdscript
extends SceneTree
class Street:
	extends Node
	const LANE := 0.0
	func way_of(_a,_b):
		return null
class Body:
	extends Node3D
	var wrecked := true
	var def_id := "fixture"
const WRECK_LOOK := 70.0
func _wreck_bands(obstacles: Array) -> Dictionary:
	var bands := {}
	for o in obstacles:
		if not is_instance_valid(o):
			continue
		var ix := floori(o.global_position.x / (WRECK_LOOK + 7.0))
		for k in range(ix - 1, ix + 2):
			if not bands.has(k):
				bands[k] = []
			bands[k].append(o)
	return bands

func _cell654(at: Vector3) -> Vector2i:
	return Vector2i(floori(at.x / (WRECK_LOOK+7.0)),floori(at.z / (WRECK_LOOK+7.0)))

func _cells654(obstacles: Array) -> Dictionary:
	var grid := {}
	for o in obstacles:
		if not is_instance_valid(o):
			continue
		var src := _cell654(o.global_position)
		for ix in range(src.x-1,src.x+2):
			for iz in range(src.y-1,src.y+2):
				var k := Vector2i(ix,iz)
				if not grid.has(k):
					grid[k] = []
				grid[k].append(o)
	return grid

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var traffic = root.get_node("Hooks/base_ambient")
	var city = Street.new()
	var v = Body.new()
	var a = Body.new()
	var b = Body.new()
	for node in [city,v,a,b]:
		root.add_child(node)
	var c := {"a":Vector2i.ZERO,"b":Vector2i.RIGHT,"lane":0}
	var positives := 0
	var mismatches := 0
	var wrong := 0
	var n := 0
	var broken := 0
	for x in [-154.01,-154.0,-77.01,-77.0,-0.01,0.0,76.99,77.0,153.99,154.0]:
		for dir in [Vector3.RIGHT,Vector3.LEFT,Vector3.FORWARD,Vector3.BACK,Vector3(1,0,1).normalized(),Vector3(-1,0,-1).normalized()]:
			v.position = Vector3(x,0,x)
			for test in [[20.0,0.0,0.0,20.0,a],[20.0,0.0,0.0,10.0,b],[20.0,4.0,0.0,90.0,a],[20.0,4.1,0.0,90.0,null],[20.0,0.0,7.0,90.0,null],[69.0,0.0,0.0,160.0,a],[76.01,0.0,0.0,160.0,null],[-10.0,0.0,0.0,160.0,null]]:
				a.position = v.position + dir*test[0] + Vector3(-dir.z*test[2],test[1],dir.x*test[2])
				b.position = v.position + dir*test[3]
				var obstacles := [a,b]
				var bands := _cells654(obstacles)
				var ix := _cell654(v.global_position)
				var lhs = traffic._blocker(c,v,v.position,dir,0.0,200.0,obstacles,city)
				var rhs = traffic._blocker(c,v,v.position,dir,0.0,200.0,bands.get(ix,[]),city)
				if lhs != rhs: mismatches+=1
				if lhs.get("node") != test[4]: wrong+=1
				if not lhs.is_empty(): positives+=1
				if not lhs.is_empty() and _cell654(lhs.node.position) != ix: broken+=1
				n+=1
	print("CELLS654 cases=",n," hits=",positives," mismatches=",mismatches," wrong=",wrong," hits missed if neighbors omitted=",broken)
	quit(1 if mismatches or wrong or broken==0 else 0)
```
