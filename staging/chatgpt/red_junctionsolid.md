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

Next — red_kerbs.md.
