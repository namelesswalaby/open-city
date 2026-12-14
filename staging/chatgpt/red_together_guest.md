# together_guest | Is guest replication enough to explain the separation?

## Sweep evidence · 48416465

Expected `^TOGETHER_GUEST: PASS` (sweep pattern). First failure or timeout below. Recorded duration 132 s.

```text
TOGETHER FAIL: kept together: 60 of 1370 looks more than 2.5 m from the leader (3% at most), the farthest 20.0 m; far and: { "walking": 33, "aside": 27 }
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=together_guest --no-rerun
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

The host at tools/together.gd:149 already fails. 60 of 1370 far, 41 in lanes. 27 far observations during avoidance suggest stale side clearance. Trial single file while avoiding at core/npc.gd:1299, preserving both gates.

## Builder proposal

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@
-        _in_file = _no_room_beside(lead, side)
+        _in_file = _aside_left > 0.0 or _no_room_beside(lead, side)
```

Hypothesis. Overlap of lane and avoidance samples unmeasured.

Next — red_trylist.md.
