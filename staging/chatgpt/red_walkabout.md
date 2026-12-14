# walkabout | Are the eight stuck walkers still in the denominator?

## Sweep evidence · 48416465

Expected `^WALKABOUT: PASS` (sweep pattern). First failure or timeout below. Recorded duration 115 s.

```text
WALK FAIL: on a walk: people keep walking (8 stuck of 61)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24817 --host --walkabout
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

At tools/walkabout.gd:452–462 and 363 failures accumulate while marks can lose members. Eight exceeds six allowed. Two-point circuits appear at (13, −42) and (79, −57). Test for a cohort mismatch before changing movement.

## Builder proposal

```diff
--- a/tools/walkabout.gd
+++ b/tools/walkabout.gd
@@
+    print("WALK departed stuck ", stuck_ones.keys().filter(func(w): return not marks.has(w)).size())
```

Diagnostic before line 363. Departures unmeasured. No proven movement fix.

Next — red_walknet_region.md.
