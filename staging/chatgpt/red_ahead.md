# ahead | Which loader pieces exceed 12 ms?

## Sweep evidence · 48416465

Expected `^AHEAD: PASS` (sweep pattern). First failure or timeout below. Recorded duration 843 s.

```text
AHEAD city 31 @60 A7 cost: FAILED. slowest frame of block work 13.5 ms (12 or under); 1 of 2400 frames over 12 ms; the slowest was: heights 13 (base:bungalows)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24791 --host --ahead --map=base:region
```

Last earlier green sweep d0ed0867, first red f79cf0db.

Changes to core/city.gd in that interval — none.

## Diagnosis

Shown at tools/ahead.gd:333,449. One bungalow height frame reached 13.5 ms. At 60 m/s open ground alone took 15 ms of 17.5. A smaller overall budget cannot preempt a single long piece. Measure worker launch and consumption separately before splitting the slower phase.

## Builder proposal

```diff
--- a/core/city.gd
+++ b/core/city.gd
@@
     # _heights_start, before the snapshot
+    var submitted_at := Time.get_ticks_usec()
     var job := _heights_snap(k)
@@
     stats["heights_jobs"] = int(stats.get("heights_jobs", 0)) + 1
+    print("HEIGHT submit us ", k, " ", Time.get_ticks_usec() - submitted_at)
@@
+    var taken_at := Time.get_ticks_usec()
     _heights_reap(k, true)
+    print("HEIGHT consume us ", k, " ", Time.get_ticks_usec() - taken_at)
```

Timing probe sketch only. No separated worker trace or post-change A7.

## Proved

Tested at `18609773` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Inconclusive.** The candidate hit the time limit. The probe logs submission and consumption only above 12 ms. A full archived run took 843 s, beyond the allowed 300 s. Split the benchmark by route for a bounded diagnosis. Keep all A7 limits and require all routes for a full pass.

**candidate · TIMEOUT · 299.05 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --ahead --map=base:region
HEIGHT consume us (-30, -6) 38283
HEIGHT consume us (-37, -1) 16118
AHEAD city 31 @60 A7 cost: FAILED. slowest frame of block work 12.8 ms (12 or under); 1 of 2400 frames over 12 ms; the slowest was: street 1, street things 0, buildings 0, trees 0, trees 12 (open country)
AHEAD city 50 @60 A7 cost: FAILED. slowest frame of block work 14.6 ms (12 or under); 2 of 2399 frames over 12 ms; the slowest was: trees 0, trees 14 (base:clerks_rows)
AHEAD country 50 @60: start with 362 squares built (made at once in 85 ms), ahead 850, to the side 900; reach 800, lead 100
AHEAD country 50 @60:   10 s,   500 m gone: ahead  950 m, to the side  900 m, 382 built, 2 waiting; measured supply 34.3 squares a second over 82 s of work, feed 30.9 (the measure alone 30.9; shipped 10.7), reach at 50 m/s 800 m
AHEAD country 50 @60:   20 s,  1000 m gone: ahead  950 m, to the side  900 m, 380 built, 0 waiting; measured supply 42.1 squares a second over 82 s of work, feed 37.9 (the measure alone 37.9; shipped 10.7), reach at 50 m/s 800 m
```

**original · TIMEOUT · 299.04 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --ahead --map=base:region
AHEAD city 31 @60 A7 cost: ok. slowest frame of block work 8.2 ms (12 or under); 0 of 2400 frames over 12 ms; the slowest was: street 1, street things 0, buildings 0, trees 0, lines 0, heights 7 (base:houses)
AHEAD city 50 @60 A7 cost: ok. slowest frame of block work 9.9 ms (12 or under); 0 of 2401 frames over 12 ms; the slowest was: street 0, street things 0, buildings 10 (base:police_station)
AHEAD city 60 @60 A7 cost: FAILED. slowest frame of block work 30.1 ms (12 or under); 2 of 2397 frames over 12 ms; the slowest was: ground 30 (open country)
AHEAD city 95 @60 A7 cost: FAILED. slowest frame of block work 17.9 ms (12 or under); 2 of 2400 frames over 12 ms; the slowest was: ground 18 (open country)
AHEAD country 50 @60: start with 362 squares built (made at once in 83 ms), ahead 850, to the side 900; reach 800, lead 100
AHEAD country 50 @60:   10 s,   500 m gone: ahead  950 m, to the side  900 m, 382 built, 2 waiting; measured supply 40.7 squares a second over 62 s of work, feed 36.6 (the measure alone 36.6; shipped 10.7), reach at 50 m/s 800 m
AHEAD country 50 @60:   20 s,  1000 m gone: ahead  950 m, to the side  900 m, 380 built, 0 waiting; measured supply 48.3 squares a second over 62 s of work, feed 40.0 (the measure alone 40.0; shipped 10.7), reach at 50 m/s 800 m
```

Trial diff

```diff
--- a/core/city.gd
+++ b/core/city.gd
@@ -3246,2 +3246,3 @@
         return
+    var submitted_at := Time.get_ticks_usec()
     var job := _heights_snap(k)
@@ -3249,2 +3250,4 @@
     stats["heights_jobs"] = int(stats.get("heights_jobs", 0)) + 1
+    if Time.get_ticks_usec() - submitted_at > 12000:
+        print("HEIGHT submit us ", k, " ", Time.get_ticks_usec() - submitted_at)

@@ -3258,3 +3261,6 @@
         return
+    var taken_at := Time.get_ticks_usec()
     _heights_reap(k, true)
+    if Time.get_ticks_usec() - taken_at > 12000:
+        print("HEIGHT consume us ", k, " ", Time.get_ticks_usec() - taken_at)
     if not cell.has("heights"):
```

Next — red_arrive.md.
