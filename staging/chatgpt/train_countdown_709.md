# Is the train countdown running fast? Item 709

**The test can reject a correct board after a stall.** A nominal one-second wait took 1.704 s in the controlled case. The departure countdown fell 1.704 s, the train clock agreed and both displayed labels passed. Compare the fall with independent elapsed time. Comparing with the train clock itself missed a deliberately introduced half-second jump.

## What failed

Windows 586 at ae1b990c9 reported “the next train out in 7.64 s, a second later 6.16 s (it fell 1.48 s)”. That log gives no independent elapsed time. The check expects a fall strictly between 0.8 and 1.2 s plus the changed text and both countdown checks. The mechanism below reproduces the discrepancy. The cause of that particular historical run remains unconfirmed.

The DEVLOG records a passing board with a 1.00 s fall at cb1f1b28c. The comparison dates to ac75ff6d4. Neither `tools/trains.gd` nor `core/trains.gd` changed between ae1b990c9 and fa857a8df, where the normal board passed in both runs below. No first bad revision established.

## Windows host and guest

Godot 4.7.2, fa857a8df, headless loopback with 150 ms simulated lag. In the first pair I took two extra board readings after the original verdict. One delayed the host for 600 ms during the timer. The other added 0.50 s to the host's test clock offset after the first sample and restored it after the second. The extra readings only print comparisons. The original nine checks still decide the suite verdict.

```text
TRACE709 normal wall=0.9983 clock=0.9983 fall=0.9982 labels=true original=true wall_ok=true train_ok=true
TRACE709 stall wall=1.7039 clock=1.7039 fall=1.7039 labels=true original=false wall_ok=true train_ok=true
TRACE709 jump wall=0.9936 clock=1.4936 fall=1.4935 labels=true original=false wall_ok=false train_ok=true
TRAINS: PASS
```

`tools/trains.gd:245–252,379–380` uses a scene timer and assumes exactly one second passed. The train calculation uses `Time.get_ticks_usec()` plus clock offsets (`core/trains.gd:153–161,538–559`). A timer firing late can change the observed interval. Measuring with `trains.now()` would copy an offset change into the expected result. Measure ticks independently of those offsets. Keep the existing 0.2 s tolerance and text checks. Reject a sample that spans departure.

The second pair used the original guest-only clock fault, without the two extra samples. The board passed with a 1.0206 s fall in 1.0206 s. The guest failed as required.

```text
CHECK FAIL: trains speed: 2716 looks at 20 m/s or more, the worst 22.211 m from the host's (0.5); the guest's clock 27 answers, round trip 170 ms; 5510 of all looks were the guest's cars
TRAINS: FAIL (speed, stopping, joined)
```

## Proposed test-only diff

The probe evaluated the candidate predicate beside the original. The diff was checked with `git apply --check --unidiff-zero`. The builder still needs to run the edited check on both Windows and Mac, including the made fault. No game clock change. The board refreshes every 0.25 s at `core/trains.gd:678–683`. A stale label near a rounding boundary would be a separate failure. None occurred here.

```diff
--- a/tools/trains.gd
+++ b/tools/trains.gd
@@ -244,0 +245,1 @@
+	var start_us := Time.get_ticks_usec()
@@ -250,0 +252,1 @@
+	var elapsed := (Time.get_ticks_usec() - start_us) / 1000000.0
@@ -251,2 +253,2 @@
-	var ok: bool = falls > 0.8 and falls < 1.2 and later.contains(trains.countdown(then)) and later.contains(trains.countdown(trains.next_at(NAME, STATION, "back")).left(2)) and shown_text != later
-	_verdict("board", ok, "the next train out in %.2f s, a second later %.2f s (it fell %.2f s); the board reads %s" % [first, then, falls, later.replace("\n", " | ")])
+	var ok: bool = elapsed >= 0.8 and elapsed < first and absf(falls - elapsed) < 0.2 and later.contains(trains.countdown(then)) and later.contains(trains.countdown(trains.next_at(NAME, STATION, "back")).left(2)) and shown_text != later
+	_verdict("board", ok, "the next train out in %.2f s, %.2f s later %.2f s (it fell %.2f s); the board reads %s" % [first, elapsed, then, falls, later.replace("\n", " | ")])
```

## Reproduce

Use an imported isolated clone, fresh user and bake directories per process and the following script as `.test/probe709.gd`. Start the guest four seconds after the host. Use 180 s for load and 240 s per pair. Load took 24.26 s with `LOAD fixed=311 roaming=77`, the first pair 55.74 s and the fault pair 56.97 s. All five processes exited zero with empty stderr. Read the printed verdict even on exit zero. Another builder's headless ramp test was seen before the load. CPU contention during the samples was not measured.

```text
godot --headless --path . -s .test/probe709.gd -- --port=24970 --host --dump=8 --bake-dir=isolated-host
godot --headless --path . -s .test/probe709.gd -- --port=24971 --host --compare709 --trains --lag=150 --bake-dir=isolated-host
godot --headless --path . -s .test/probe709.gd -- --port=24971 --join=127.0.0.1 --trains --lag=150 --bake-dir=isolated-guest
godot --headless --path . -s .test/probe709.gd -- --port=24972 --host --trains --lag=150 --bake-dir=isolated-host
godot --headless --path . -s .test/probe709.gd -- --port=24972 --join=127.0.0.1 --trains-break=clock --trains --lag=150 --bake-dir=isolated-guest
```

```gdscript
extends SceneTree
var probe := GDScript.new()

func _init() -> void:
	launch.call_deferred()

func launch() -> void:
	await process_frame
	var path := "res://tools/trains.gd"
	var s := FileAccess.get_file_as_string(path)
	s = s.replace("var first: float = trains.next_at", """var wall709 := Time.get_ticks_usec()
	var clock709: float = trains.now()
	var first: float = trains.next_at""")
	s = s.replace("var shown_text: String = (b[0] as Label3D).text", """var shown_text: String = (b[0] as Label3D).text
	if mode709 == "stall":
		get_tree().create_timer(0.15).timeout.connect(func(): OS.delay_msec(600))
	if mode709 == "jump":
		trains.break_clock += 0.50""")
	s = s.replace("var falls := first - then", """var falls := first - then
	var dt709 := (Time.get_ticks_usec() - wall709) / 1000000.0
	var sim709: float = trains.now() - clock709""")
	s = s.replace("\t_verdict(\"board\", ok,", """	var labels709: bool = later.contains(trains.countdown(then)) and later.contains(trains.countdown(trains.next_at(NAME, STATION, "back")).left(2)) and shown_text != later
	var wall_ok709 := dt709 >= 0.8 and dt709 < first and absf(falls - dt709) < 0.2 and labels709
	var train_ok709 := sim709 >= 0.8 and sim709 < first and absf(falls - sim709) < 0.2 and labels709
	print("TRACE709 %s wall=%.4f clock=%.4f fall=%.4f labels=%s original=%s wall_ok=%s train_ok=%s" % [mode709,dt709,sim709,falls,labels709,ok,wall_ok709,train_ok709])
	if mode709=="jump":
		trains.break_clock -= 0.50
	if mode709!="normal":
		return
	_verdict("board", ok,""")
	s = s.replace("\tawait _board()", """	await _board()
	if OS.get_cmdline_user_args().has("--compare709"):
		mode709 = "stall"
		await _board()
		mode709 = "jump"
		await _board()
		mode709 = "normal" """)
	probe.source_code = s+"\nvar mode709 := \"normal\"\n"
	if probe.reload()!=OK:
		quit(2)
		return
	probe.take_over_path(path)
	if change_scene_to_file("res://core/main.tscn")!=OK:
		quit(3)
```
