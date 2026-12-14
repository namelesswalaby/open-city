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

Next — red_weathers_bolt.md.
