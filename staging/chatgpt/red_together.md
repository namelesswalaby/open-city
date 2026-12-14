# together | Why are followers giving up?

## Sweep evidence · 48416465

Expected `^TOGETHER: PASS` (sweep pattern). First failure or timeout below. Recorded duration 125 s.

```text
TOGETHER FAIL: lost their leader over the 60 s (the party over for them): 2 of 18 (10% at most)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24785 --host --together
```

Last earlier green sweep b214a9a0, first red 212704ae.

Changes to core/npc.gd in that interval — none.

## Diagnosis

Two of 18 lost the leader. Of 194 far samples, 155 were walking and just one classified stuck. core/npc.gd:1300–1335 accumulates lost time by distance and detects a stalled follower by scalar speed. Sideways motion can therefore count as progress. Trial forward progress toward the slot instead.

## Builder proposal

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@
-        _party_stuck = _party_stuck + delta if flat.length() < walk_speed * 0.3 else 0.0
+        var progress := flat.dot(to.normalized())
+        _party_stuck = _party_stuck + delta if progress < walk_speed * 0.3 else 0.0
```

Hypothesis. Direction and obstacle contacts unmeasured. Preserve five-second loss and both local and guest checks.

## Proved

Tested at `62117c58` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Unproved.** Both runs passed. Directional progress alone does not establish group cohesion. Capture the leader path and the slot distance at each first divergence instead of increasing lost time or the distance gate.

**candidate · PASS · 124.44 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --together
TOGETHER ok: lost their leader over the 60 s (the party over for them): 0 of 17 (10% at most)
TOGETHER ok: kept together: 24 of 2441 looks more than 2.5 m from the leader (3% at most), the farthest 9.6 m; far and: { "walking": 16, "aside": 8 }
TOGETHER: PASS
```

**original · PASS · 124.89 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --together
TOGETHER ok: lost their leader over the 60 s (the party over for them): 0 of 23 (10% at most)
TOGETHER ok: kept together: 60 of 3490 looks more than 2.5 m from the leader (3% at most), the farthest 10.9 m; far and: { "walking": 52, "aside": 8 }
TOGETHER: PASS
```

Trial diff

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -1328,3 +1328,4 @@
         # Fallen behind: round what is in the way, as a walker does (a lamp post, a bench, a car).
-        _party_stuck = _party_stuck + delta if flat.length() < walk_speed * 0.3 else 0.0
+        var progress := flat.dot(to.normalized())
+        _party_stuck = _party_stuck + delta if progress < walk_speed * 0.3 else 0.0
         var way := v.normalized()
```

Next — red_twocopy.md.
