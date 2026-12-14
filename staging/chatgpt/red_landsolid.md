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

## Proved

Tested at `26520b42` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. A single pad cannot fix the other sites. Compare the prison_b1 area with the original 292 m². The shared parking model also appears in the seam check. Align the parking surface with the support across its footprint before testing any blanket pad rule.

**candidate · FAIL · 77.33 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --landsolid --map=base:region
LAND_SOLID by block (m2 not solid): { "base:prison_b1": 73, "base:mrmc_i4": 44, "base:prison_b4": 30, "base:prison_b3": 12, "station yards": 7, "base:megacorp_tower": 6, "base:quarry_crusher": 2, "base:quarry_bench": 2 }
LAND_SOLID bad: base:prison_b1 at square (-80, 0): 292 m2 { "low": 73 }, middle (-7960.6, 35.3) at y 22.8, drawn by CarPark2/pharma_car_park, the solid met: Ground (normal y 1.00, 0.63 m under)
LAND_SOLID: FAIL (9 places, 704 m2 not solid, over 937 squares; biggest: base:prison_b1 at (-7961, 35))
```

**original · FAIL · 59.53 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --landsolid --map=base:region
LAND_SOLID by block (m2 not solid): { "base:prison_b1": 73, "base:mrmc_i4": 44, "base:prison_b4": 30, "base:prison_b3": 12, "station yards": 7, "base:megacorp_tower": 6, "base:quarry_crusher": 2, "base:quarry_bench": 2 }
LAND_SOLID bad: base:prison_b1 at square (-80, 0): 292 m2 { "low": 73 }, middle (-7960.6, 35.3) at y 22.8, drawn by CarPark2/pharma_car_park, the solid met: Ground (normal y 1.00, 0.63 m under)
LAND_SOLID: FAIL (9 places, 704 m2 not solid, over 937 squares; biggest: base:prison_b1 at (-7961, 35))
```

Trial diff

```diff
--- a/mods/base/blocks/prison_b1.tscn
+++ b/mods/base/blocks/prison_b1.tscn
@@ -25,3 +25,3 @@
 transform = Transform3D(1.0, 0, 0.0, 0, 1, 0, -0.0, 0, 1.0, 8.0, 0.0, 22.0)
-metadata/pad = false
+metadata/pad = "works"
```

Next — red_lines.md.
