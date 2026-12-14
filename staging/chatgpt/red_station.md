# station | Why did the station node and both signs disappear together?

## Flaky · 48416465

Expected `^STATION: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 35 s.

```text
STATION stood: FAILED. scene res://mods/base/blocks/station_under.tscn; the node NOT THERE, 0 solid shapes, NOT turned to the line; at (-50.0, 0.5, 30.0), drop 7.40 m, the land at the mouth 7.50 m over the rails
STATION: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24741 --host --station --map=base:region
```

Last earlier green sweep 4329f534, first mixed result 48416465.

7f5d1f08 moved the regional start. Other regional edits 247f6670 and 507d89c7. No change to tools/station.gd.

## Diagnosis

tools/station.gd:89–101 explicitly loads distant cells and polls the root every 30 ticks. The player is explicitly positioned at the station in the later walking test. With the Damhead start the ordinary loader may evict South Ditch before assembly. Anchor the player at the existing test start before loading.

## Builder proposal

```diff
--- a/tools/station.gd
+++ b/tools/station.gd
@@
     var start: Vector3 = xf * Vector3(8.7, drop + 0.4, 26.0 + zs)
+    var visitor := main.local_player() as Node3D
+    if visitor != null:
+        visitor.global_position = start
+        visitor.set("velocity", Vector3.ZERO)
```

Hypothesis. No unload event captured. Guard against a fall before ground readiness. Preserve all geometry and sign tests.

## Proved

Tested at `cea1c010` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The anchor trial passed and the fit mutation failed. The old test was intermittent, so one pair does not establish that anchoring removes all missing-node runs.

**candidate · PASS · 189.71 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --station --map=base:region
STATION stood: ok. scene res://mods/base/blocks/station_under.tscn; the node there, 12 solid shapes, turned to the line; at (-50.0, 0.5, 30.0), drop 7.40 m, the land at the mouth 7.50 m over the rails
STATION: PASS
```

**negative control · FAIL · 35.35 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --station --map=base:region --station-break=fit
STATION stood: FAILED. stand-in (the scene is for a drop of 7.40 m, the land at its mouth gives 8.50); the node NOT THERE, 0 solid shapes, NOT turned to the line; at (-50.0, 0.5, 30.0), drop 8.50 m, the land at the mouth 7.50 m over the rails
STATION signs: FAILED. want "South Ditch"; the right stair's top: NO SIGN; the left stair's top: NO SIGN
STATION: FAIL: stood; signs
```

Trial diff

```diff
--- a/tools/station.gd
+++ b/tools/station.gd
@@ -88,2 +88,6 @@
     var start: Vector3 = xf * Vector3(8.7, drop + 0.4, 26.0 + zs)
+    var visitor := main.local_player() as Node3D
+    if visitor != null:
+        visitor.global_position = start
+        visitor.set("velocity", Vector3.ZERO)
     for c: Vector2i in [k, city.cell_of(xf * Vector3(8.7, 0, 14.4 + zs)), city.cell_of(start), city.cell_of(xf * Vector3(-8.7, 0, -14.4 - zs)), city.cell_of(xf * Vector3(-8.7, 0, -26.0 - zs)), city.cell_of(xf * Vector3(0, 0, -40)), city.cell_of(xf * Vector3(0, 0, 40))]:
```

## Sweep update at c7717c3c

## Sweep evidence · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^STATION: PASS`. First run 27 s, repeat 19 s.

```text
STATION stood: FAILED. scene res://mods/base/blocks/station_under.tscn; the node there, 12 solid shapes, NOT turned to the line; at (-50.0, 0.5, 30.0), drop 7.40 m, the land at the mouth 7.50 m over the rails
STATION stood: FAILED. scene res://mods/base/blocks/station_under.tscn; the node there, 12 solid shapes, NOT turned to the line; at (-50.0, 0.5, 30.0), drop 7.40 m, the land at the mouth 7.50 m over the rails
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --station --map=base:region
```

## Diagnosis

Shown in the first log immediately before the orientation verdict at tools/station.gd:122 and again at line 145.

```text
ERROR: Condition "!is_inside_tree()" is true. Returning: Transform3D()
```

Twelve shapes survived on the detached node. Its global transform cannot establish orientation. Lines 98–101 keep a reference across 30 physics frames without checking membership again. The signs and orientation share that invalid observation. Loss of streaming residency is likely, but which callback detached the node was not measured.

The visitor placement tested above at cea1c010 already postdates this sweep. Keep that trial and add this untested guard to distinguish unloading from bad geometry. Do not convert an unload to a pass.

## Builder proposal

```diff
--- a/tools/station.gd
+++ b/tools/station.gd
@@
+    if not is_instance_valid(node) or not node.is_inside_tree():
+        push_error("STATION: FAIL detached before orientation check")
+        get_tree().quit(1)
+        return
     if node != null:
         ticket = node.get_meta("ticket", {})
```

Next item is `churn`.
