# crowd_cap | Is infinity a measured CPU percentile?

## Sweep evidence · 48416465

Expected `^CROWD_CAP: PASS` (sweep pattern). First failure or timeout below. Recorded duration 120 s.

```text
WALK FAIL: the rule's top, 300, holds the budget: 294 spawned, the processor 17.6 ms mean and inf ms worst 1 in 100, 29 kB/s a guest (1 guest(s))
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=crowd_cap --no-rerun
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for tools/walkabout.gd.

## Diagnosis

Shown. tools/walkabout.gd:630–646 appends only one-step frames. Empty samples yield INF. Mean 17.6 ms, 294 spawned, 29 kB/s. Separate sampling failure from performance failure and keep the budget intact.

## Builder proposal

```diff
--- a/tools/walkabout.gd
+++ b/tools/walkabout.gd
@@
+        if cpu.is_empty():
+            _say(false, "no single-step frames among %d frames and %d steps" % [counted, steps_seen])
         cpu.sort()
```

No valid p99. Single-step starvation versus recorder malfunction unresolved.

Next — red_firsthints.md.
