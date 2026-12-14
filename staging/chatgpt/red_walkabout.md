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

## Proved

Tested at `d6835b73` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. The cohort print is diagnostic. The cumulative numerator at tools/walkabout.gd:452 survives removal from marks. Record every walker that enters the denominator in the same observation window. Test both a valid walk and a forced wait before changing the scoring rule.

Untested follow-up sketch

```diff
--- a/tools/walkabout.gd
+++ b/tools/walkabout.gd
@@
+var observed_walkers := {}
@@
 func _reset_marks() -> void:
+    observed_walkers.clear()
@@
         if not marks.has(n):
+            observed_walkers[n.get_instance_id()] = true
```

**candidate · FAIL · 141.24 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walkabout
WALK stuck: pedestrian15 at -18,-1 (32.0 m from the road's middle), on an errand, point 3 of 16, 6.4 m from it, at a crossing: waited 0.0 s, , speed 0.0 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction ''
WALK stuck: pedestrian16 at -18,-1 (31.7 m from the road's middle), round their block, point 2 of 4, 51.9 m from it, speed 0.0 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction ''
WALK stuck: pedestrian9 at 81,-58 (8.5 m from the road's middle), round their block, point 1 of 2, 0.8 m from it, speed 1.6 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction ''
WALK stuck: pedestrian at 58,73 (8.2 m from the road's middle), on an errand, point 5 of 21, 3.7 m from it, speed 0.0 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction ''
WALK stuck: pedestrian16 at -42,40 (7.8 m from the road's middle), round their block, point 2 of 4, 86.5 m from it, speed 0.0 m/s, sitting false, watching 0.0 s, breaking '', back to <null>, stopped 0.0 s, reaction ''
WALK cohort departed stuck 0
WALKABOUT: FAIL (2)
```

**negative control · FAIL · 83 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --walkabout --rule=base:pedestrians=0
WALK FAIL: somebody to frighten
WALK FAIL: somebody to run down
WALK FAIL: somebody to kill quietly with others near
WALKABOUT: FAIL (3)
```

Trial diff

```diff
--- a/tools/walkabout.gd
+++ b/tools/walkabout.gd
@@ -362,2 +362,3 @@
         when, counts["looks"], marks.size(), counts["stuck"], _names(stuck_ones), counts["through_wall"], _names(wall_ones), counts["in_road"], _names(road_ones), counts["fell"], counts["overlap"], counts["appeared"], counts["popped"], SEEN_POP])
+    print("WALK cohort departed stuck ", stuck_ones.keys().filter(func(w): return not marks.has(w)).size())
     _say(counts["stuck"] <= maxi(1, int(marks.size() * 0.1)), "%s: people keep walking (%d stuck of %d)" % [when, counts["stuck"], marks.size()])
```

Next — red_walknet_region.md.
