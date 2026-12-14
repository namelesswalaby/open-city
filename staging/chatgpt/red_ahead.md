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

Next — red_arrive.md.
