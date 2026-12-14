# quarry_station | Why did all six platform rays and all lamps disappear together?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^QUARRY_STATION: PASS`. First run 75 s, repeat 30 s. Neither run isolates a particular commit.

```text
QUARRY_STATION town_platforms: FAILED. 0 of 6 rays met a platform's top at 59.40 m; (5.7, -25): nothing; (5.7, 0): nothing; (5.7, 25): nothing
QUARRY_STATION: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --quarrystation --map=base:region
```

## Diagnosis

Town registration saw four solid shapes and two platform markers. The six rays then hit nothing, while town_lit found zero lamps for 24 walk points. tools/quarry_station.gd:363–375 waits 60 physics ticks after finding the node. The shape census tolerates a detached node, but the lamp scan at line 414 requires tree membership. A streaming unload is plausible. Record membership before the rays to distinguish that from a stale transform or missing collisions. The archive does not prove an unload.

Proposed diagnostic only. Source anchor verified at 5dd46a6c. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/quarry_station.gd
+++ b/tools/quarry_station.gd
@@ 388 @@
     _verdict("town_level", absf(land - xf.origin.y) < 0.3, "the land at the station %.2f m, the rail's floor %.2f m" % [land, xf.origin.y])
+    print("QUARRY_STATION town attached before rays ", is_instance_valid(node) and node.is_inside_tree())
```

Next item is `radio_guest`.
