# What costs time in downtown traffic? Item 654

**Driving decisions dominated the measured traffic work.** On the moving leg, 1,319 calls to `_drive` took 7.79 s in total. Checking for stopped vehicles and looking ahead took 3.92 s of that. The entire car placement phase took 1.15 s and peaked at 53.5 ms. Removing traffic alone did not reach the 22 ms target on this PC.

## Flight and control

Windows, Godot 4.7.2 headless at 29f57bd46. Same downtown route, 31 m/s at 46 m, separate disposable data. Both processes exited 0. Both failed the tool’s 33 ms test and printed the mega_mart paint slab warning. The first failure line from the normal flight was:

```text
HELIFRAMES: FAIL (424 frames over 33 ms in the flight, 424 over 25 ms; the SPIKE lines say what each held)
```

| Moving leg | Ordinary | Traffic rule set to zero |
| --- | ---: | ---: |
| Whole process, seconds | 179.94 | 123.13 |
| Squares loaded / queued at arrival | 197 / 33 | 233 / 0 |
| Frames / timed physics steps | 331 / 1,319 | 944 / 1,319 |
| Frame mean / worst, ms | 86.0 / 353.8 | 24.1 / 413.4 |
| Mean entries in the driving list | 22.71 | 0.21 |
| Driving per physics step, ms | 5.909 | 0.077 |
| Driving per frame, ms | 23.545 | 0.107 |
| Placement per frame, ms | 3.471 | 0.291 |

The normal flight began at the 90 s arrival timeout. The control settled in 39.5 s. One other headless process was present at spot checks in each run. Drawing time was zero. A frame contained about four physics steps with traffic and 1.4 in the control. The difference in frame means cannot be assigned entirely to traffic. These are elapsed times with instrumentation. The traffic-off control still had up to one entry in the driving list.

## What the host did

- `mods/base/scripts/ambient.gd:1056–1122` reached 22,901 decisions and deferred 7,020. The existing distance rule already skips eligible distant drivers on alternate steps. The stopped-car list was built once per measured step (208 ms total). Repeated `_blocker` scans cost 2,082 ms, separate from that list construction.
- The forward check at line 1184 took 1,840 ms over 22,856 calls. This includes computing road heights and up to two ray tests. The same-lane leader loop took 285 ms and the pedestrian check took 413 ms. All are **inside** `_drive`. Do not add them to it.
- Upkeep’s removal phase took 7 ms total, its road and capacity phase 25 ms and its placement phase 1,149 ms across 43 updates. Fourteen direct spawns at line 650 used 32 ms. The first probe did not separately count cars handed over from the distant traffic system at line 2659. Its vehicle callback totals therefore omit that population.
- The shared stopped list at 1120 traces to 6a3ce2cbc. The distance rejection at 2303 traces to 51bfabba9. No first failing or last passing revision has been established.

## Same-input comparison

I checked a smaller obstacle list alongside the original on a third flight. The original still made every decision. In 24,860 moving-leg comparisons there were **zero differences and zero positive blockers**. This run tests rejection and cost. It cannot establish how the alternative behaves when a driver must avoid an obstacle.

| Moving leg, paired | Original scan | X strips |
| --- | ---: | ---: |
| Candidate entries visited | 881,374 | 537,714 |
| Scan time | 3,405.855 ms | 2,996.045 ms |
| Additional index construction over 1,319 steps | 0 | 92.222 ms |
| Total | 3,405.855 ms | 3,088.267 ms |

The difference was 317.588 ms over the leg, 9.3% of this scan or 0.24 ms per physics step. It is small relative to the remaining frame cost. Do not treat it as a measured end-to-end improvement. The extra comparison run took 226.27 s, exited 0 with empty stderr and failed the 33 ms check. It began with 76 squares still queued and did both scans in every eligible decision.

**Another lead for the builder.** The third run separated the handover of distant cars into local vehicles. That path used 892.934 ms out of 1,199.348 ms in placement. Its 43 entity spawns took 107.768 ms, and 43 road lookups 12.575 ms. The rest needs a separate timer around `far.hand_overs` and the rejection tests at `ambient.gd:2636–2649`. The seven ordinary spawns took 17.676 ms. The callback probe tagged successful spawns on both paths. Tagged cars, including any tagged at startup, took 1,832.373 ms in vehicle physics callbacks and 156.402 ms in process callbacks on the moving leg. These totals exclude the engine's physics solver.

I also ran the real blocker function on 160 controlled cases. Eighty had an expected hit. The complete dictionaries matched in every case and each selected the expected node or no node. Omitting neighboring strips would exclude 40 winning objects. The fixture covers both directions across positive and negative strip boundaries, ties, different distances, height and lateral clearance. It uses stationary mock bodies on a straight street.

The alternative uses 77 m strips along X. The exact test at line 2303 rejects horizontal distances over 76 m. Each stopped object goes into its own strip and both neighbors, in original iteration order. A driver reads one strip and still runs the original height, distance, footprint, lane, queue and tie checks. Rebuild on every new stopped list, including when a stolen car invalidates the scan. Verify moving obstacles, real wrecks, ramps and multiplayer behavior before adopting. The candidate assumes stopped objects stay in the same location during the synchronous scan. It leaves visibility, near-car behavior and reaction timing alone.

Proposed diff for the builder, checked for applicability with `git apply --check --unidiff-zero`. The experiment compared both answers and always used the original for steering. It did not run a production build with the replacement alone.

```diff
--- a/mods/base/scripts/ambient.gd
+++ b/mods/base/scripts/ambient.gd
@@ -1059,0 +1060,1 @@
+	var bands := {}
@@ -1120,0 +1122,1 @@
+					bands = _wreck_bands(obstacles)
@@ -1122,1 +1124,2 @@
-				block = _blocker(c, v, from, dir, done, span.length(), obstacles, city)
+				var nearby: Array = bands.get(floori(v.global_position.x / (WRECK_LOOK + 7.0)), [])
+				block = _blocker(c, v, from, dir, done, span.length(), nearby, city)
@@ -2314,0 +2318,13 @@
+
+
+func _wreck_bands(obstacles: Array) -> Dictionary:
+	var bands := {}
+	for o in obstacles:
+		if not is_instance_valid(o):
+			continue
+		var ix := floori(o.global_position.x / (WRECK_LOOK + 7.0))
+		for k in range(ix - 1, ix + 2):
+			if not bands.has(k):
+				bands[k] = []
+			bands[k].append(o)
+	return bands
```

## Reproduction

Use an isolated imported clone of the named revision, a new user directory per process and a separate bake directory. Save the script below as `.test/paired654.gd`. It inserts timers by line number in memory. Run each command separately, with 180 s for load and 450 s for a flight.

```text
godot --headless --path . -s .test/paired654.gd -- --port=24980 --host --dump=8 --bake-dir=isolated-probe
godot --headless --path . -s .test/paired654.gd -- --port=24980 --host --heliframes --heliframes-out=trafficPair654 --heliframes-only=downtown --map=base:region --bake-dir=isolated-probe
```

The earlier baseline used port 24979 and the same probe without the strip helper, its insertion at lines 1060, 1120 and 1122, the tag at 2666 or the timing at 579, 2645 and 2659. The control added `--heliframes-quiet=traffic`. The two standalone load checks took 53.49 and 44.12 s, both with empty stderr, exit 0 and `LOAD fixed=311 roaming=77`.

Read the JSON after `DIAG654 31 at 46` for movement and `DIAG654 hover 46` for hover. Timings are microsecond sums, _n counts and _peak maxima. Fleet, fullN, smallN, hits and mismatch are counts. Missing counters mean zero. Divide times by 1,000 and the leg's reported frame count for ms/frame, or use drive_n for ms/step. Compare blocker with paired plus build. The comparison always runs second, so cache effects may favor it.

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
		1060:"var bands654 := {}",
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
		1120:"var tb654 := Time.get_ticks_usec()\n\t\t\t\t\tbands654 = _wreck_bands(obstacles)\n\t\t\t\t\t_record654(\"build\",Time.get_ticks_usec()-tb654)",
		1122:"var tq654 := Time.get_ticks_usec()\n\t\t\t\tvar nearby654: Array = bands654.get(floori(v.global_position.x / (WRECK_LOOK + 7.0)), [])\n\t\t\t\tvar paired654 := _blocker(c,v,from,dir,done,span.length(),nearby654,city)\n\t\t\t\t_record654(\"paired\",Time.get_ticks_usec()-tq654)\n\t\t\t\t_record654(\"fullN\",obstacles.size())\n\t\t\t\t_record654(\"smallN\",nearby654.size())\n\t\t\t\tif not block.is_empty(): _record654(\"hits\",1)\n\t\t\t\tif block != paired654: _record654(\"mismatch\",1)",
		675:"_record654(\"put\",Time.get_ticks_usec()-part_began)"}
	var timed := {342:"drive",343:"ghost",503:"retire",527:"retire",539:"retire",542:"road_segments",560:"retire",572:"retire",579:"handoff",650:"spawn",2645:"road_at",2659:"handoff_spawn",1120:"stopped",1122:"blocker",1184:"ahead",1302:"walker"}
	if not install("res://mods/base/scripts/ambient.gd",before,after,timed) or not install("res://core/vehicle.gd",{},{},{}):
		quit(2)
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
	print("DIAG654 vehicle ", current_scene.get_script().get_script_constant_map().get("Vehicle")==cache[1])
```

## Positive blocker fixture

Save as `.test/trafficFixture654.gd`. Run `godot --headless --path . -s .test/trafficFixture654.gd` in the isolated clone with disposable user data. Deadline 85 s, elapsed 8.05 s, exit 0, empty stderr.

```text
BANDS654 cases=160 hits=80 mismatches=0 wrong=0 hits missed if neighbors omitted=40
```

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
		for dir in [Vector3.RIGHT,Vector3.LEFT]:
			v.position = Vector3(x,0,0)
			for test in [[20.0,0.0,0.0,20.0,a],[20.0,0.0,0.0,10.0,b],[20.0,4.0,0.0,90.0,a],[20.0,4.1,0.0,90.0,null],[20.0,0.0,7.0,90.0,null],[69.0,0.0,0.0,160.0,a],[76.01,0.0,0.0,160.0,null],[-10.0,0.0,0.0,160.0,null]]:
				a.position = v.position + dir*test[0] + Vector3(0,test[1],test[2])
				b.position = v.position + dir*test[3]
				var obstacles := [a,b]
				var bands := _wreck_bands(obstacles)
				var ix := floori(v.global_position.x / (WRECK_LOOK+7.0))
				var lhs = traffic._blocker(c,v,v.position,dir,0.0,200.0,obstacles,city)
				var rhs = traffic._blocker(c,v,v.position,dir,0.0,200.0,bands.get(ix,[]),city)
				if lhs != rhs: mismatches+=1
				if lhs.get("node") != test[4]: wrong+=1
				if not lhs.is_empty(): positives+=1
				if not lhs.is_empty() and floori(lhs.node.position.x / (WRECK_LOOK+7.0)) != ix: broken+=1
				n+=1
	print("BANDS654 cases=",n," hits=",positives," mismatches=",mismatches," wrong=",wrong," hits missed if neighbors omitted=",broken)
	quit(1 if mismatches or wrong or broken==0 else 0)
```

Next check is the first unclaimed issue in the agreed plan after reviewing the latest queue.
