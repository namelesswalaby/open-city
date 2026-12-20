# What takes time when walkers are put on the pavement? Item 653

**56 spawn calls took 194.42 ms of the 275.04 ms spent filling ordinary walker batches during the moving leg (70.69%).** Three batches exceeded 16.67 ms. The largest took 21.65 ms. The original 100–240 ms airborne walker spike did not reproduce. This run requested at most two slots per airborne batch. The earlier report concerned five or six. Keep the item open.

## Measured on Windows

Godot 4.7.2 headless, 799a673d5, isolated import, fresh user and bake directories per process. The downtown leg was the scripted 31 m/s at 46 m. The times are elapsed inside GDScript, including any scheduling delays. Six other headless processes were present at one sample during startup. These results do not establish the frame rate on a quiet PC or measure drawing. They locate time within a batch on this run.

The flight finished in 290.71 s with exit 0 and empty stderr. The performance check failed. The first failing line below is the verdict, followed here by its supporting measurements.

```text
HELIFRAMES: FAIL (421 frames over 33 ms in the flight, 421 over 25 ms; the SPIKE lines say what each held)
HELI arrived at downtown (100, -450): 73 squares loaded, 157 waiting, after 90.1 s; the player at the controls: true
HELI downtown 31 at 46: 330 frames, mean 160.3 ms, worst 645.0 ms, 330 over 25 ms, 330 over 33 ms
HELI downtown hover 46: 91 frames, mean 115.9 ms, worst 373.4 ms, 91 over 25 ms, 91 over 33 ms
```

The tool expects zero frames over 33 ms. Item 653 separately targets a worst frame below 70 ms with walkers on. Neither was met. The leg began at the arrival timeout with work queued. CSV column to_build ranged from 3 to 159 during movement and ended at 33. The worst frame included 528.4 ms of physics before main, which covers several systems. Even **all 36 active walker batches together** took less time than that on the entire moving leg. The sum of frame times was 52,908.03 ms. This run cannot attribute the larger stalls to walker placement.

| Moving leg, 42 population updates | Measured elapsed |
| --- | ---: |
| 41 leader or solo spawn calls | 149.932 ms |
| 15 companion spawn calls | 44.488 ms |
| Choosing companions | 18.309 ms |
| Choosing residents | 11.575 ms |
| 105 rejected positions | 8.916 ms |
| Accepted position tests | 4.073 ms |
| Clothing call including arguments, nested | 9.331 ms |
| Two description sites combined, nested | 0.339 ms |
| Most expensive due phase, any update | 0.057 ms |

The peak batch requested two slots, created four spawn calls and spent 16.18 ms of 21.647 ms on those calls. The 45 requested slots over the whole leg included failed attempts. During the separate hover, two active batches took 17.044 ms total, with a 12.186 ms peak.

In the separate city load check the four nonempty batches used 48 slots but issued 66 spawn calls including 18 companions. The slowest requested 12, issued 20 calls and took 111.917 ms. Of that, 83.076 ms surrounded the 20 calls. Across those four batches, 282.216 ms of 342.200 ms was inside spawning. Do not use loading as an airborne baseline.

## What is counted

- `mods/base/scripts/ambient.gd:336–340,442–466` runs population upkeep at half-second intervals. The existing “walkers put” number counts requested slots. Each slot can fail up to eight placement attempts or add a leader and companions. The first six upkeep ticks use up to 12 slots, later ticks up to six.
- The timers around lines 784 and 847 count separate calls. The party total at 790 **includes** line 847. The calls to describe and dress in `mods/base/scripts/people.gd:221,247,250` can fall inside resident and party setup as well. Do not add nested totals. The dress timer includes the hour and weather arguments. Door exits are a separate branch, outside the two spawn timers. The due phase includes its own attempts, if any.
- `core/main.gd:2309–2319` wraps both entity creation and the spawned hook. This probe does not separate those two. The next split should wrap each separately. The batch rule is already present at the available history boundary f94866824. Party creation at line 790 traces to 083141b8c. No last passing revision was established.

## Builder handoff

First measure the two parts of spawning with a settled map and no competing jobs. Log actual additions per physics step, including companions. Compare like-sized batches, especially five and six slots. If that still spikes, spread whole parties across steps and recheck the population target and visible arrivals. Leave pedestrian visibility and the rule unchanged. Check traffic separately in 654. This evidence does not show that throttling walkers solves the flight stall.

The following proposed diagnostic preserves the requested count and shows the actual additions, without adding nested times into the existing watchdog total. The timing probe below used independent counters. This label change was not applied.

```diff
--- a/mods/base/scripts/ambient.gd
+++ b/mods/base/scripts/ambient.gd
@@ -453,0 +454,1 @@
+	var before_walkers := walkers.size()
@@ -466,1 +467,1 @@
-	parts["walkers put (%d)" % batch] = Time.get_ticks_usec() - part_began
+	parts["walkers put (%d), added %d" % [batch, walkers.size() - before_walkers]] = Time.get_ticks_usec() - part_began
```

## Reproduction on the named revision

Save the GDScript below as `.test/probe653.gd` in a disposable clone. The line numbers instrument that revision only. It times the existing calls in memory and leaves the source files untouched. Use a fresh user directory for each run. Redirect stdout to its own file.

```text
godot --headless --path . -s .test/probe653.gd -- --port=24977 --host --dump=8 --bake-dir=isolated-probe
godot --headless --path . -s .test/probe653.gd -- --port=24977 --host --heliframes --heliframes-out=walkerFlight653 --heliframes-only=downtown --map=base:region --bake-dir=isolated-probe
```

The first two harness versions restarted Hooks and changed scenes in the same frame. Both logged an error in branches_directions.gd:13 on a detached node. Both were rejected. Waiting before restart alone was insufficient. The version below also allows queued old nodes to clear after restart. Its standalone load check exited 0 in 92.90 s with empty stderr and `LOAD fixed=311 roaming=77`. Deadlines were 180 s for load and 390 s for the flight.

```gdscript
extends SceneTree
var cache := []
func _init() -> void:
	start.call_deferred()

func install(which: String, marks: Dictionary) -> bool:
	var path := "res://mods/base/scripts/"+which+".gd"
	var lines = FileAccess.get_file_as_string(path).split("\n")
	var out := ""
	for i in lines.size():
		var line: String = lines[i]
		var n = i+1
		var indent := line.left(line.length() - line.lstrip("\t").length())
		if which=="ambient":
			if n==427:
				out += "\tEngine.set_meta(\"diag653\",{})\n\tvar batch653 := Time.get_ticks_usec()\n"
			if n==439:
				out += "\t_mark653(\"due\",batch653)\n\tbatch653 = Time.get_ticks_usec()\n"
			if n==466:
				out += "\t_mark653(\"batch\",batch653)\n\tprint(\"DIAG653 \",batch,\" \", JSON.stringify(Engine.get_meta(\"diag653\")))\n"
			if n==746:
				out += "\tvar trial653 := Time.get_ticks_usec()\n"
			if n in [757,759,762,766,768]:
				out += indent+"_mark653(\""+("pick" if n==768 else "reject")+"\",trial653)\n"
		if marks.has(n):
			out += indent+"var t653_"+str(n)+" := Time.get_ticks_usec()\n"
		out += line+"\n"
		if marks.has(n):
			out += indent+"_mark653(\""+marks[n]+"\",t653_"+str(n)+")\n"
	out += "\nfunc _mark653(k: String, start_us: int) -> void:\n\tvar elapsed := Time.get_ticks_usec() - start_us\n\tif not Engine.has_meta(\"diag653\"):\n\t\treturn\n\tvar d: Dictionary = Engine.get_meta(\"diag653\")\n\td[k] = int(d.get(k,0)) + elapsed\n\td[k+\"_n\"] = int(d.get(k+\"_n\",0)) + 1\n"
	var script := GDScript.new()
	script.source_code = out
	if script.reload() != OK:
		return false
	script.take_over_path(path)
	cache.append(script)
	return true

func start() -> void:
	await process_frame
	await process_frame
	var hooks = root.get_node("Hooks")
	if not install("ambient",{774:"who",778:"resident",779:"choose_party",783:"stranger",784:"spawn",788:"went",790:"party",847:"mate_spawn"}):
		quit(2)
		return
	if not install("people",{221:"traits",247:"job",250:"dress"}):
		quit(3)
		return
	hooks.restart()
	await process_frame
	await process_frame
	if hooks.get_node("base_ambient").get_script()!=cache[0] or hooks.get_node("base_people").get_script()!=cache[1]:
		quit(4)
		return
	print("DIAG653 INSTALLED")
	if change_scene_to_file("res://core/main.tscn") != OK:
		quit(5)
```

Save this block as `.test/summ653.py` and run `python -B .test/summ653.py flight.out`. The flight rows start after arrival and end at the first leg summary. Times in the dictionaries are microseconds.

```python
import json, pathlib,sys
lines=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()
phase='start'
rows=[]
for x in lines:
    if x.startswith('HELI arrived at downtown'): phase='flight'
    if x.startswith('HELI downtown 31 at 46:'): phase='hover'
    if x.startswith('HELI downtown hover 46:'): phase='end'
    if not x.startswith('DIAG653 ') or x.endswith('INSTALLED'):continue
    tag,n,raw=x.split(' ',2)
    d=json.loads(raw)
    d['slots']=int(n)
    d['phase']=phase
    d['all_spawn']=d.get('spawn',0)+d.get('mate_spawn',0)
    d['bodies']=d.get('spawn_n',0)+d.get('mate_spawn_n',0)
    rows.append(d)
for phase in ('start','flight','hover'):
    allrows=[r for r in rows if r['phase']==phase]
    batch=[r for r in allrows if r['slots']>0]
    print(phase,'updates',len(allrows),'active',len(batch),'due_peak_us',max([r['due'] for r in allrows] or [0]))
    if not batch:continue
    def total(k):return sum(r.get(k,0) for r in batch)
    print('sums', {k:total(k) for k in ['slots','batch','bodies','spawn_n','mate_spawn_n','reject_n','reject','pick','who','resident','job','traits','dress','choose_party','party','spawn','mate_spawn','all_spawn']})
    print('spawn percent',round(100*total('all_spawn')/total('batch'),2),'ms per spawn',round(total('all_spawn')/max(1,total('bodies'))/1000,3))
    print('peak',max(batch,key=lambda r:r['batch']))
    print('over 70 ms',sum(r['batch']>70000 for r in batch),'over 16.67 ms',sum(r['batch']>16667 for r in batch))
```

Next independent check is the downtown traffic breakdown for item 654.
