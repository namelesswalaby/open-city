# squarejoins | Which edge produces the measured step?

## Sweep evidence · 48416465

Expected `^SQJOINS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 74 s.

```text
SQJOIN 10 FAIL step 0.18 m at (-6650.0, 144.6), 28 m along; (-67, 1) base:mrmc_h2 | (-66, 1) base:mrmc_i2; street; hit mrmc_h2:Ground/@MeshInstance3D@112690 17.50 / mrmc_i2:CarPark1/pharma_car_park 17.69
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24897 --host --squarejoins --map=base:region
```

Last earlier green sweep 40600cbf, first red 5861e096.

Changes to mods/base/blocks/mrmc_i2.tscn in that interval — none.

## Diagnosis

Shown. tools/square_joins.gd:164 reports Ground at 17.50 against CarPark1 at 17.69. The parking model in mrmc_i2 reaches the west seam at x −6650. Trial a small eastward inset, then require continuous support across the seam and the interior edge.

## Builder proposal

```diff
--- a/mods/base/blocks/mrmc_i2.tscn
+++ b/mods/base/blocks/mrmc_i2.tscn
@@
-transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -30.0, 0.0, 0.0)
+transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -29.0, 0.0, 0.0)
```

One metre is a trial, not a surveyed clearance. Do not accept an interior step merely relocated away from the sample. See landsolid.

## Proved

Tested at `4ee31c8f` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The one-metre translation removes the detected external seam in this trial. Check the new interior edge before accepting a placement.

**candidate · PASS · 69.29 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --squarejoins --map=base:region
SQJOINS: PASS
```

**original · FAIL · 54.67 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --squarejoins --map=base:region
SQJOIN 10 FAIL step 0.18 m at (-6650.0, 144.6), 28 m along; (-67, 1) base:mrmc_h2 | (-66, 1) base:mrmc_i2; street; hit mrmc_h2:Ground/@MeshInstance3D@112748 17.50 / mrmc_i2:CarPark1/pharma_car_park 17.69
SQJOINS: FAIL (1)
```

Trial diff

```diff
--- a/mods/base/blocks/mrmc_i2.tscn
+++ b/mods/base/blocks/mrmc_i2.tscn
@@ -30,3 +30,3 @@
 [node name="CarPark1" parent="Buildings" instance=ExtResource("car_park")]
-transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -30.0, 0.0, 0.0)
+transform = Transform3D(0.0, 0, 1.0, 0, 1, 0, -1.0, 0, 0.0, -29.0, 0.0, 0.0)
 metadata/pad = false
```

Next — red_station_lanes.md.
