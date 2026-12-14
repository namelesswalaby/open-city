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

## Proved

Tested at `5d82d63b` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted.** The avoidance-only change still leaves 6.83% of observations outside the 2.5 m radius, above the 3% limit. Walking accounts for 89 of those 99. Even eliminating every aside sample leaves 6.14%. Both lane checks pass. Different sample sizes rule out interpreting these runs as a controlled speed comparison.

The recovery branch at core/npc.gd:1329 watches speed even if motion makes no progress toward the slot. Test the directional condition below independently in together. This replacement has not passed the guest check.

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@
-        _party_stuck = _party_stuck + delta if flat.length() < walk_speed * 0.3 else 0.0
+        var progress := flat.dot(to.normalized())
+        _party_stuck = _party_stuck + delta if progress < walk_speed * 0.3 else 0.0
```

**candidate · FAIL · 131.17 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --together=guest
TOGETHER FAIL: kept together: 99 of 1449 looks more than 2.5 m from the leader (3% at most), the farthest 13.1 m; far and: { "walking": 89, "aside": 10 }
TOGETHER ok: out of the lanes: 22 of 1449 looks in them with the leader not (2% at most)
TOGETHER_GUEST: FAIL (1)
```

**original · FAIL · 130.76 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --together=guest
TOGETHER FAIL: lost their leader over the 60 s (the party over for them): 2 of 16 (10% at most)
TOGETHER FAIL: kept together: 102 of 2135 looks more than 2.5 m from the leader (3% at most), the farthest 22.5 m; far and: { "walking": 88, "aside": 14 }
TOGETHER ok: out of the lanes: 22 of 2135 looks in them with the leader not (2% at most)
TOGETHER_GUEST: FAIL (2)
```

Trial diff

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -1298,3 +1298,3 @@
         _file_look = 0.3
-        _in_file = _no_room_beside(lead, side)
+        _in_file = _aside_left > 0.0 or _no_room_beside(lead, side)
     var place: Vector3 = lead.global_position + (-ahead * PARTY_FILE * maxi(1, party_slot) if _in_file else side)
```

Next — red_trylist.md.
