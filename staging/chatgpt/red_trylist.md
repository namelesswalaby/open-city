# trylist | How far is South Ditch from the new start?

## Sweep evidence · 48416465

Expected `^TRYLIST: PASS` (sweep pattern). First failure or timeout below. Recorded duration 61 s.

```text
TRYLIST FAIL: F item 1: the walk from the start to South Ditch, in metres (100 either way) is 9681.68 (the list: 600.0)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24945 --host --trylist --map=base:region
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. tools/try_list.gd:229 measures a straight line of 9681.68 m. Change NOW item 1 and the expected distance together. Keep 100 m tolerance.

## Builder proposal

```diff
--- a/tools/try_list.gd
+++ b/tools/try_list.gd
@@
-    _number(1, "the walk from the start to South Ditch, in metres (100 either way)", Vector2(sd.x - start.x, sd.z - start.z).length(), 600.0, 100.0)
+    _number(1, "straight-line distance to South Ditch in metres", Vector2(sd.x - start.x, sd.z - start.z).length(), 9700.0, 100.0)
--- a/NOW.md
+++ b/NOW.md
@@
- some 600 m from the start
+ about 9.7 km southwest of the start in a straight line
```

Word-level NOW edit. Walkable route unmeasured.

Next — red_walkabout.md.
