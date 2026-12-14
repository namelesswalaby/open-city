# junctionsolid | Where does the junction surface lose support?

## Sweep evidence · 48416465

Expected `^JSOLID: PASS` (sweep pattern). First failure or timeout below. Recorded duration 83 s.

```text
JSOLID live: every junction's surface and corners solid: FAILED (1 of 12309 rays at 1084 junctions found no solid where one is drawn)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24865 --host --junctionsolid --map=base:region
```

Last earlier green sweep c60e32b8, first red 6df2c086.

Changes to tools/junction_solid.gd in that interval — none.

## Diagnosis

Shown. Both live and file tests miss the same corner at (−359.0, −455.5) in megacorp_tower, square (−4, −5). Drawn 7.08 m. File ray hits StairLeft at 5.02 m. Investigate the stair cut and street footprint together with station_lanes. tools/junction_solid.gd:416 counts one failure.

## Builder proposal

```diff
--- a/tools/junction_solid.gd
+++ b/tools/junction_solid.gd
@@
                 var hit := space.intersect_ray(q)
+                if at.distance_to(Vector2(-359.0, -455.5)) < 0.1:
+                    for offset in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
+                        var near := PhysicsRayQueryParameters3D.create(q.from + offset * 0.05, q.to + offset * 0.05)
+                        print("JSOLID corner ", offset, " ", space.intersect_ray(near).get("position"))
```

Probe after tools/junction_solid.gd:380. Check orthogonal offsets on both sides before moving the mouth. No geometry repair proven.

## Proved

Tested at `59692849` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Probe positions offset by 5 cm isolate shared edges. Compare missing neighbors with the station footprint and retain the original ray. A probe cannot repair a collision cut.

**candidate · FAIL · 82.44 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --junctionsolid --map=base:region
JSOLID corner (1.0, 0.0, 0.0) <null>
JSOLID corner (-1.0, 0.0, 0.0) <null>
JSOLID corner (0.0, 0.0, -1.0) <null>
JSOLID corner (0.0, 0.0, 1.0) <null>
JSOLID file: every junction's surface and corners solid: FAILED (1 of 12309 rays at 1084 junctions found no solid where one is drawn)
JSOLID file: the same solids as built live: FAILED (1187 of 1621 squares' solids differ)
JSOLID: FAIL (3 of 4): live: every junction's surface and corners solid; file: every junction's surface and corners solid; file: the same solids as built live
```

**negative control · FAIL · 84.39 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --junctionsolid --map=base:region --junctionsolid-fault
JSOLID live: every junction's surface and corners solid: FAILED (1 of 12309 rays at 1084 junctions found no solid where one is drawn)
JSOLID file: every junction's surface and corners solid: FAILED (1 of 12309 rays at 1084 junctions found no solid where one is drawn)
JSOLID file: the same solids as built live: FAILED (1187 of 1621 squares' solids differ)
JSOLID: FAIL (3 of 4): live: every junction's surface and corners solid; file: every junction's surface and corners solid; file: the same solids as built live
```

Trial diff

```diff
--- a/tools/junction_solid.gd
+++ b/tools/junction_solid.gd
@@ -380,2 +380,6 @@
                 var hit := space.intersect_ray(q)
+                if at.distance_to(Vector2(-359.0, -455.5)) < 0.1:
+                    for offset in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK]:
+                        var near := PhysicsRayQueryParameters3D.create(q.from + offset * 0.05, q.to + offset * 0.05)
+                        print("JSOLID corner ", offset, " ", space.intersect_ray(near).get("position"))
                 var got_y: float = (hit["position"] as Vector3).y if not hit.is_empty() else NAN
```

Next — red_kerbs.md.
