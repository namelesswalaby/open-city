# landsolid | Which surface accounts for the largest unsupported patch?

## Sweep evidence · 48416465

Expected `^LAND_SOLID: PASS` (sweep pattern). First failure or timeout below. Recorded duration 77 s.

```text
LAND_SOLID: FAIL (9 places, 704 m2 not solid, over 937 squares; biggest: base:prison_b1 at (-7961, 35))
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24883 --host --landsolid --map=base:region
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for mods/base/blocks/prison_b1.tscn.

## Diagnosis

Shown. tools/land_solid.gd:497–510 reports 73 low samples, 292 m² at prison_b1 CarPark2. Ground is solid below the drawn parking deck. mods/base/blocks/prison_b1.tscn:24–26 disables pad generation. Trial a matching pad only if the mesh footprint matches, jointly with squarejoins.

## Builder proposal

```diff
--- a/mods/base/blocks/prison_b1.tscn
+++ b/mods/base/blocks/prison_b1.tscn
@@
 [node name="CarPark2" parent="Buildings" instance=ExtResource("car_park")]
 transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 8.0, 0.0, 22.0)
-metadata/pad = false
+metadata/pad = "works"
```

Hypothesis. Pad height, pavement seams and eight other patches unverified. Keep the placement unchanged.

Next — red_lines.md.
