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

## Proved

Tested at `1838e5e0` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. A counter diagnostic alone cannot supply valid single-step measurements. Check the eligible frame count alongside the mean. Do not treat infinity as measured CPU time or remove the p99 gate.

**candidate · FAIL · 118.77 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walkabout=crowd --crowd-steps=top ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --walkabout=guest
WALK FAIL: the rule's top, 300, holds the budget: 294 spawned, the processor 15.2 ms mean and 26.6 ms worst 1 in 100, 47 kB/s a guest (1 guest(s))
CROWD_CAP: FAIL
WALKABOUT: FAIL (1)
```

**negative control · FAIL · 161.89 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walkabout=crowd --crowd-steps=top --crowd-top=450 ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --walkabout=guest
WALK FAIL: no single-step frames among 94 frames and 376 steps
WALK FAIL: the rule's top, 450, holds the budget: 442 spawned, the processor 22.9 ms mean and inf ms worst 1 in 100, 9 kB/s a guest (1 guest(s))
CROWD_CAP: FAIL
WALKABOUT: FAIL (2)
```

Trial diff

```diff
--- a/tools/walkabout.gd
+++ b/tools/walkabout.gd
@@ -636,2 +636,4 @@
         frames.sort()
+        if cpu.is_empty():
+            _say(false, "no single-step frames among %d frames and %d steps" % [counted, steps_seen])
         cpu.sort()
```

Next — red_firsthints.md.
