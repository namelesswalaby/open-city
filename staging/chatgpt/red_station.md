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

Next — red_weathers_bolt.md.
