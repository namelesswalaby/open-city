# Do sleeping parked cars explain the cost at Elm Corner? Item 681

**Turning off 54 sleeping parked vehicles’ script steps reduced the vehicle band by about 1.07 ms per step. The overall median stayed inside the two normal readings.** Driving was the larger repeatable cost at 4.61–4.72 ms per step. Keep gameplay unchanged and measure the two driver checks from [the downtown flight](traffic_cost_654.md) here before changing parked cars.

## Standing on the highway strip

Windows headless, Godot 4.7.2, 439dacb8a. One host, on foot, separate user and bake directories. Each window ran 20 seconds after 60 consecutive clear frames and another eight seconds of street fill. The player finished each Elm sample at (−6400, 31.56, 7680). All four windows began and ended with zero pending build, wake and height jobs. The separate background bake was still checking stamps.

| Milliseconds per physics step | Downtown | Elm normal | Elm parked steps off | Elm restored |
| --- | ---: | ---: | ---: | ---: |
| Steps counted | 1,093 | 1,183 | 1,192 | 1,174 |
| Median scripts | 12.72 | 12.49 | 12.74 | 12.80 |
| Mean scripts | 13.84 | 12.88 | 13.19 | 13.87 |
| 90th percentile | 17.66 | 17.39 | 17.48 | 17.88 |
| Worst scripts | 44.6 | 37.2 | 37.4 | 43.1 |
| Ambient band, mean | 4.61 | 4.49 | 4.98 | 4.94 |
| Vehicle band, mean | 2.24 | 2.58 | 1.63 | 2.82 |
| City band, mean | 0.78 | 1.10 | 2.01 | 1.56 |
| Trains band, mean | 2.58 | 0.72 | 1.91 | 1.87 |
| NPC band, mean | 1.61 | 1.26 | 1.32 | 1.35 |
| Driving and ghost cars, internal timer | 4.17 | 4.61 | 4.72 | 4.68 |
| Population upkeep, internal timer | 0.44 | 0.27 | 0.25 | 0.25 |

The normal Elm mean vehicle bands were 2,583 and 2,816 μs versus 1,630 μs during the intervention. All 54 selected cars still had their script steps disabled at the end of that window, then resumed. The vehicle band listed 70, 15 and 70 nodes. Band membership is sampled, so use the direct counter for the intervention size. There were 15 traffic entries and 21 walkers at each Elm boundary. The worst first Elm step attributed 20.04 ms to ambient. The worst restored step attributed 13.97 ms to city.

`tools/step_systems.gd` groups nodes by script and can charge newly seen nodes to “(new)” until its next scan. That band averaged 1.51 ms in the first Elm window. The internal driving and upkeep clocks at `mods/base/scripts/ambient.gd:338–345` overlap the ambient band. They are independent measurements and should not be added to it.

`--stepsplit` gave mean script times of 15.57, 14.51, 14.12 and 14.77 ms per step respectively. The intervals from the last step’s end to process start averaged 0.92, 0.65, 0.68 and 0.65 ms per frame. These are different timing boundaries. I excluded the first partial reporting interval and weighted by reported steps and frames. This does not isolate Jolt or measure GPU work, drawing, player FPS, the mall drive or a remote guest. I could not verify the ticket’s historical 9.54 ms in `docs/perf_overnight.md` at this revision. That report gives 9.06 ms for downtown’s split script time. Compare against the same-run downtown sample above.

## Verdict and next change

```text
STEPCOST: FAIL (the trains' step at downtown 2.58 ms, over 1.50; the idle bake's stamps did not run out in the tour: its slowest piece is not tested; downtown's median step of scripts 12.72 ms, not under 6.5)
```

The existing check expects downtown below 6.5 ms, trains at most 1.5 ms and a completed idle bake within its piece limit. It exited 0 despite the verdict. The last bake report was at 2,179 of 5,697 stamps. There was also a warning about more than 40 paint slabs at mega_mart. The Elm cost did not show a large penalty over downtown. This test cannot rule out a rendering problem at the reported camera angle. No historical last pass or first regression was established.

**Suggested next measurement.** Add the stop below. Run the item 654 forward-ray and obstacle timers at Elm with the same fleet counts and a settled queue. Check a windowed build from the reported view separately for draw and GPU times. The present evidence does not justify a production sleep switch. This one-window experiment did not exercise collision, damage, driver entry or wake recovery. A parked vehicle has other work above the early return in `core/vehicle.gd:2188–2203`.

```diff
--- a/tools/step_cost.gd
+++ b/tools/step_cost.gd
@@ -17,1 +17,2 @@
 const PLACES := {
+	"elm": Vector2(-6400, 7680),
```

## Repeat in an isolated import

Save the probe as `.test/elm681.gd`. It registers the stop and two repeat windows in memory, raises the local settling timeout from 90 to 240 s, and does not change any pass threshold. Downtown took 103.1 s to settle, Elm took 54.2 s initially. No tracked game file is edited. Use a fresh user directory and isolated bake directory per process. The standalone load took 41.11 s, exit 0, empty stderr and `LOAD fixed=311 roaming=77`. The tour took 324.56 s. Deadlines were 180 and 1,400 s.

```text
godot --headless --path . -s .test/elm681.gd -- --host --port=24983 --dump=8 --bake-dir=isolated-probe
godot --headless --path . -s .test/elm681.gd -- --host --port=24984 --stepcost --stepsplit --stepcost-at=downtown,elm,elm_skip,elm_after --map=base:region --bake-dir=isolated-probe
```

Only the middle Elm window suppresses callbacks. It selects sleeping, unfrozen land vehicles with no driver, autopilot, fire, flood or wreck. A sleep-state change, damage call or entry request resumes the callback. The test restores every remaining suppressed callback at the window’s end. The test leaves physics bodies in the world.

```gdscript
extends SceneTree
var installed := []
func _init() -> void:
	start.call_deferred()

func add_probe(path: String, code: String) -> bool:
	var g := GDScript.new()
	g.source_code = code
	if g.reload() != OK:
		return false
	g.take_over_path(path)
	installed.append(g)
	return true

func start() -> void:
	await process_frame
	var vehicle := "res://core/vehicle.gd"
	var v := FileAccess.get_file_as_string(vehicle)
	v = v.replace("func hurt(amount: float, by: int, info: Dictionary) -> void:\n","func hurt(amount: float, by: int, info: Dictionary) -> void:\n\t_resume681()\n")
	v = v.replace("func request_enter() -> void:\n","func request_enter() -> void:\n\t_resume681()\n")
	v += """
var _off681 := false
func _resume681() -> void:
	if _off681:
		_off681 = false
		set_physics_process(true)

func _pause681() -> void:
	if not sleeping_state_changed.is_connected(_resume681):
		sleeping_state_changed.connect(_resume681)
	_off681 = true
	set_physics_process(false)
"""
	if not add_probe(vehicle,v):
		quit(2)
		return
	var path := "res://tools/step_cost.gd"
	var s := FileAccess.get_file_as_string(path)
	s = s.replace("const PLACES := {","const PLACES := {\n\t\"elm\":Vector2(-6400,7680), \"elm_skip\":Vector2(-6400,7680), \"elm_after\":Vector2(-6400,7680),")
	s = s.replace("const WAIT_CAP_MS := 90000","const WAIT_CAP_MS := 240000")
	s = s.replace("\tsys.reset()\n","""
	var parked681 := []
	var total681 := 0
	for car in get_tree().get_nodes_in_group("vehicles"):
		if not car.has_method("_pause681"):
			continue
		total681 += 1
		if not car.sleeping or car.freeze or car.driver_id != 0 or car.autopilot or car.wrecked or car.flooded or car.fire != 0 or not car.fly.is_empty() or not car.boat.is_empty() or not car.is_physics_processing():
			continue
		parked681.append(car)
		if place == "elm_skip" and multiplayer.is_server():
			car._pause681()
	var amb681 = get_tree().root.get_node("Hooks/base_ambient")
	var old681 = amb681.stats.duplicate()
	print("ELM681 START ",place," vehicles=",total681," parked=",parked681.size()," queue=",_waiting()," calm=",calm," cars=",amb681.cars.size()," walkers=",amb681.walkers.size())
	sys._look()
	sys.reset()
""")
	s = s.replace("\tvar s: Array = sys.step_ms.duplicate()","""
	var off681 := 0
	for car in parked681:
		if is_instance_valid(car) and car._off681:
			off681 += 1
			car._resume681()
	var diff681 := {}
	for k in ["drive_ms","drive_steps","keep_ms","walkers_usec","cars_sent"]:
		diff681[k] = float(amb681.stats.get(k,0))-float(old681.get(k,0))
	print("ELM681 END ",place," still_off=",off681," queue=",_waiting()," cars=",amb681.cars.size()," walkers=",amb681.walkers.size()," at=",me.global_position," stats=",JSON.stringify(diff681))
	var s: Array = sys.step_ms.duplicate()""")
	if not add_probe(path,s):
		quit(3)
		return
	if change_scene_to_file("res://core/main.tscn")!=OK:
		quit(4)
		return
	await scene_changed
	print("ELM681 installed vehicle=",current_scene.get_script().get_script_constant_map().get("Vehicle")==installed[0])
```

For each window divide the printed drive_ms and keep_ms differences by its STEPCOST step count. Read individual bands in μs from the same window. Look for the printed verdict and inspect stderr.

Next independent measurement is item 684, separating vehicle network volume from guest frame cost, subject to the current claims.
